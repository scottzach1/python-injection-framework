#                  _   _                 _     _
#    ___  ___ ___ | |_| |_ ______ _  ___| |__ / |
#   / __|/ __/ _ \| __| __|_  / _` |/ __| '_ \| |
#   \__ \ (_| (_) | |_| |_ / / (_| | (__| | | | |
#   |___/\___\___/ \__|\__/___\__,_|\___|_| |_|_|
#
#        Zac Scott (github.com/scottzach1)
#
#  https://github.com/scottzach1/python-injection-framework

import functools
import importlib
import inspect
import itertools
import types
from collections.abc import Callable, Iterable
from typing import Any, TypeVar, cast

from scottzach1.pif.providers.provider import Provider
from scottzach1.pif.providers.util import intercept_args as intercept

__all__ = ("intercept", "patch_args", "inject", "is_patched", "patch_method", "unpatch_method", "wire", "unwire")


def patch_args(
    signature: inspect.Signature,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
) -> tuple[tuple[Any, ...], dict[str, Any]]:
    """
    Patch the args and kwargs at runtime using the signature for reference.

    :param signature: to lookup method parameters.
    :param args: provided at runtime
    :param kwargs: provided at runtime.
    :return: injected args and kwargs to pass to func.
    """
    for i, (name, value) in enumerate(signature.parameters.items()):
        if isinstance(value.default, Provider) and i >= len(args):
            if value.kind == inspect.Parameter.POSITIONAL_ONLY:
                skipped = [p.default for p in itertools.islice(signature.parameters.values(), len(args), i)]
                if inspect.Parameter.empty in skipped:
                    break  # A required argument is missing, so let Python raise its usual TypeError.
                args = (*args, *skipped, value.default())
            if (
                value.kind in (inspect.Parameter.POSITIONAL_OR_KEYWORD, inspect.Parameter.KEYWORD_ONLY)
                and name not in kwargs
            ):
                kwargs[name] = value.default()
    return args, kwargs


TCallable = TypeVar("TCallable", bound=Callable[..., Any])


def inject(func: TCallable) -> TCallable:
    """
    Get a decorated copy of `func` with patched arguments.

    :param func: to decorate.
    :return: the decorated function.
    """
    if is_patched(func):
        return func

    try:
        signature = inspect.signature(func)
    except ValueError:
        return func  # We cannot derive signature from provided callable.

    if not any(p for p in signature.parameters.values() if isinstance(p.default, Provider)):
        return func

    if inspect.iscoroutinefunction(func):
        # Stays a coroutine function, which frameworks check for.
        @functools.wraps(func)
        async def wrapper(*args: Any, **kwargs: Any) -> Any:
            args, kwargs = patch_args(signature, args, kwargs)

            return await func(*args, **kwargs)

    else:

        @functools.wraps(func)
        def wrapper(*args: Any, **kwargs: Any) -> Any:
            args, kwargs = patch_args(signature, args, kwargs)

            return func(*args, **kwargs)

    setattr(wrapper, "_patched_func", func)  # noqa: B010 (type checkers do not know this attribute)
    return cast(TCallable, wrapper)


def is_patched(func: Callable[..., Any]) -> bool:
    """
    Checks if a function has been "patched" by `inject` or `wire`.

    :param func: the function to check.
    :return: True if patched, False otherwise.
    """
    return hasattr(func, "_patched_func")


def patch_method(func: TCallable) -> TCallable:
    """
    Return a "patched" version of the method provided.

    If no values required patching, the provided function will be returned unchanged.

    :param func: to patch default values.
    :return: a "patched" version of the method provided.
    """
    if any(1 for param in inspect.signature(func).parameters.values() if isinstance(param.default, Provider)):
        return inject(func)

    return func


def unpatch_method(func: TCallable) -> TCallable:
    """
    Get an "unpatched" copy of a method.

    If the value was not patched, the provided function will be returned unchanged.

    :param func: the function to unpatch.
    :return: the unpatched provided function.
    """
    return cast(TCallable, getattr(func, "_patched_func", func))


def _replace_functions(
    modules: Iterable[types.ModuleType | str],
    replace: Callable[[Callable[..., Any]], Callable[..., Any]],
) -> None:
    """
    Replace the functions in modules, and the methods of the classes in them.

    :param modules: the modules, or their names.
    :param replace: gets a function and returns its replacement, or the same one to leave it alone.
    """
    for module in modules:
        if isinstance(module, str):
            module = importlib.import_module(module)

        for name, obj in inspect.getmembers(module):
            if inspect.isfunction(obj):
                if obj is not (replacement := replace(obj)):
                    setattr(module, name, replacement)
            elif inspect.isclass(obj):
                # The static version keeps staticmethod and classmethod, which have to be put back.
                for method_name, method in inspect.getmembers_static(obj):
                    kind = type(method) if isinstance(method, staticmethod | classmethod) else None
                    func = method.__func__ if kind else method
                    if inspect.isfunction(func) and func is not (replacement := replace(func)):
                        setattr(obj, method_name, kind(replacement) if kind else replacement)


def wire(modules: Iterable[types.ModuleType | str]) -> None:
    """
    Patch all functions and methods in the modules that have `Provider` default arguments.

    :param modules: the modules to wire, or their names.
    """
    _replace_functions(modules, patch_method)


def unwire(modules: Iterable[types.ModuleType | str]) -> None:
    """
    Undo `wire`. This also undoes `inject` for the functions in the modules.

    :param modules: the modules to unwire, or their names.
    """
    _replace_functions(modules, unpatch_method)
