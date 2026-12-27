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
import threading
from collections.abc import Callable
from typing import Any, TypeVar, cast

from scottzach1.pif.providers.provider import Provider
from scottzach1.pif.providers.util import intercept_args

__all__ = ("Singleton",)

T = TypeVar("T")
UNSET = object()


class Singleton(Provider[T]):
    """
    Provide a singleton instance, created on first use and only once, even with several threads.

    Note that overriding any provider arguments will not cause the singleton to reevaluate.
    """

    __slots__ = ("_func", "_lock", "_result")

    def __init__(self, func: Callable[..., T], *args: Any, **kwargs: Any) -> None:
        self._func = functools.partial(intercept_args(func), *args, **kwargs)
        # Reentrant, in case creating the instance leads back to this provider.
        self._lock = threading.RLock()
        self._result: Any = UNSET

    def _evaluate(self) -> T:
        if self._result is UNSET:
            with self._lock:
                if self._result is UNSET:
                    self._result = self._func()
        return cast(T, self._result)
