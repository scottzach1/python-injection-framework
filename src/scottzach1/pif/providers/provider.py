#                  _   _                 _     _
#    ___  ___ ___ | |_| |_ ______ _  ___| |__ / |
#   / __|/ __/ _ \| __| __|_  / _` |/ __| '_ \| |
#   \__ \ (_| (_) | |_| |_ / / (_| | (__| | | | |
#   |___/\___\___/ \__|\__/___\__,_|\___|_| |_|_|
#
#        Zac Scott (github.com/scottzach1)
#
#  https://github.com/scottzach1/python-injection-framework

from __future__ import annotations

import abc
from types import TracebackType
from typing import Any, Generic, TypeVar, cast

__all__ = ("Provider", "Override")

T = TypeVar("T")
U = TypeVar("U")


class Provider(abc.ABC, Generic[T]):
    """
    Signposts something that can be injected.
    """

    _override: Provider[Any] | None = None

    def __call__(self, *args: Any, **kwargs: Any) -> T:
        """
        Evaluate the provider, will select override if present.
        """
        if self._override is not None:
            return cast(T, self._override())

        return self._evaluate()

    @property
    def injected(self) -> T:
        """
        This provider, as the default of an argument to inject.

        Type checkers see the type that is provided, so `client: Client = ClientProvider.injected` is correct to
        them. It is still the provider, so call the provider itself to get a value.
        """
        return cast(T, self)

    @abc.abstractmethod
    def _evaluate(self) -> T:
        """
        Define the behavior to evaluate the provided value.
        """
        return self()

    def override(self, provider: Provider[U] | None) -> Override[Provider[U] | None]:
        """
        Override the current providers value with another provider.
        """
        return Override(self, provider)

    def override_existing(self, value: U) -> Override[Provider[U] | None]:
        """
        Override the current provider with an existing singleton.
        """
        from scottzach1.pif.providers.existing_singleton import ExistingSingleton

        return self.override(ExistingSingleton(value))


class Override(Generic[T]):
    """
    A context manager to implement overrides for providers.
    """

    __slots__ = ("_base", "_override", "_before")

    def __init__(self, base: Provider[Any], override: T | None = None) -> None:
        # noinspection PyProtectedMember
        self._before = base._override
        self._base = base
        self._override = override
        base._override = cast("Provider[Any] | None", override)

    def __enter__(self) -> Override[T]:
        return self

    def disable(self) -> None:
        """
        Disable the currently active override.
        """
        self._base._override = self._before

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        self.disable()
