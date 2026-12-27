import asyncio
import inspect
import types
from unittest.mock import MagicMock

import pytest

from scottzach1.pif import providers, wiring


def provide(s: str) -> providers.Singleton[str]:
    return providers.Singleton(lambda: f"{s}_injected")


def my_func(a: str = provide("a")):
    """
    Our dummy method to test wiring for the module.
    """
    return a


def test_patch_kwarg():
    """
    Test the very rudimentary wiring logic for a module.
    """
    sig_before = inspect.signature(my_func)
    doc_before = my_func.__doc__
    assert isinstance(my_func(), providers.Singleton)
    assert not wiring.is_patched(my_func)

    wiring.wire([__name__])
    sig_wired = inspect.signature(my_func)
    doc_wired = my_func.__doc__
    assert my_func() == "a_injected"
    assert sig_before == sig_wired
    assert doc_before == doc_wired
    assert wiring.is_patched(my_func)

    wiring.unwire([__name__])
    sig_unwired = inspect.signature(my_func)
    doc_unwired = my_func.__doc__
    assert isinstance(my_func(), providers.Singleton)
    assert not wiring.is_patched(my_func)
    assert sig_before == sig_unwired
    assert doc_before == doc_unwired


def test_patch_lazy():
    """
    Test that our wiring implementation lazily evaluates providers.
    """
    mock = MagicMock()
    assert not mock.call_count

    @wiring.inject
    def func(v=providers.Singleton(lambda: mock)):
        return v()

    assert not mock.call_count
    assert isinstance(func(), MagicMock)
    assert mock.call_count == 1
    assert isinstance(func(), MagicMock)
    assert mock.call_count == 2


def test_patch_positional_only():
    """
    Test patching for POSITIONAL_ONLY arguments.
    """

    @wiring.inject
    def p1(a, b=provide("b"), c="c_default", /):
        return a, b, c

    assert p1(None) == (None, "b_injected", "c_default")
    assert p1(None, None) == (None, None, "c_default")

    @wiring.inject
    def p2(a, b=None, c=provide("c"), /):
        return a, b, c

    assert p2(None) == (None, None, "c_injected")
    assert p2(None, None) == (None, None, "c_injected")
    assert p2(None, None, "c_override") == (None, None, "c_override")


def test_patch_positional():
    """
    Test patching for POSITIONAL_OR_KEYWORD arguments.
    """

    @wiring.inject
    def p1(a, b=provide("b"), c="c_default"):
        return a, b, c

    assert p1(None) == (None, "b_injected", "c_default")
    assert p1(None, None) == (None, None, "c_default")
    assert p1(a=None) == (None, "b_injected", "c_default")
    assert p1(a=None, b=None) == (None, None, "c_default")

    @wiring.inject
    def p2(a, b=None, c=provide("c")):
        return a, b, c

    assert p2(None) == (None, None, "c_injected")
    assert p2(None, None) == (None, None, "c_injected")
    assert p2(None, None, "c_override") == (None, None, "c_override")
    assert p2(a=None) == (None, None, "c_injected")
    assert p2(a=None, b=None) == (None, None, "c_injected")
    assert p2(a=None, b=None, c="c_override") == (None, None, "c_override")


def test_patch_positional_or_keyword():
    """
    Test patching for VAR_POSITIONAL argument.
    """

    @wiring.inject
    def p1(a, b=provide("b"), *c, d="d_default", e=provide("e")):
        return a, b, *c, d, e

    assert p1("a") == ("a", "b_injected", "d_default", "e_injected")
    assert p1("a", "b") == ("a", "b", "d_default", "e_injected")
    assert p1("a", "b", "c1") == ("a", "b", "c1", "d_default", "e_injected")
    assert p1("a", "b", "c1", "c2") == ("a", "b", "c1", "c2", "d_default", "e_injected")
    assert p1("a", "b", "c1", "c2", d="d") == ("a", "b", "c1", "c2", "d", "e_injected")
    assert p1("a", "b", "c1", "c2", d="d", e="e") == ("a", "b", "c1", "c2", "d", "e")


def test_missing_required_positional_only():
    """
    Test that a missing required argument is an error, and is not filled with a placeholder.
    """

    @wiring.inject
    def func(a, b=provide("b"), /):
        return a, b

    with pytest.raises(TypeError, match="missing 1 required positional argument: 'a'"):
        func()


def test_inject_async():
    """
    Test that an injected coroutine function works, and is still recognised as one.
    """

    @wiring.inject
    async def func(a=provide("a")):
        return a

    assert inspect.iscoroutinefunction(func)
    assert asyncio.run(func()) == "a_injected"


def test_inject_twice():
    """
    Test that a function is only patched once.
    """
    func = wiring.inject(my_func)

    assert wiring.inject(func) is func
    assert wiring.unpatch_method(func) is my_func


def test_wire_methods():
    """
    Test wiring for each kind of method, called on the class and on an instance.
    """

    class Service:
        def method(self, a=provide("a")):
            return self, a

        @classmethod
        def class_method(cls, a=provide("a")):
            return cls, a

        @staticmethod
        def static_method(a=provide("a")):
            return a

    module = types.ModuleType("module")
    module.Service = Service
    service = Service()

    wiring.wire([module])
    assert service.method() == (service, "a_injected")
    assert service.class_method() == Service.class_method() == (Service, "a_injected")
    assert service.static_method() == Service.static_method() == "a_injected"

    wiring.unwire([module])
    assert isinstance(service.method()[1], providers.Singleton)
    assert isinstance(service.class_method()[1], providers.Singleton)
    assert isinstance(service.static_method(), providers.Singleton)


def test_injected():
    """
    Test that `injected` is the provider itself, and follows its overrides.
    """
    provider = provide("a")
    assert provider.injected is provider

    @wiring.inject
    def func(a: str = provider.injected):
        return a

    assert func() == "a_injected"
    with provider.override_existing("override"):
        assert func() == "override"
