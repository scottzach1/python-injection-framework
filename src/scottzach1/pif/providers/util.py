import functools
from collections.abc import Callable
from typing import Any, TypeVar

from scottzach1.pif.providers.provider import Provider

T = TypeVar("T")


def intercept_args(func: Callable[..., T]) -> Callable[..., T]:
    """
    Intercepts the args and kwargs at runtime evaluating any Provider values.

    Kept separate to wiring.py to avoid circular imports.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T:
        return func(
            *(a() if isinstance(a, Provider) else a for a in args),
            **{k: v() if isinstance(v, Provider) else v for k, v in kwargs.items()},
        )

    return wrapper
