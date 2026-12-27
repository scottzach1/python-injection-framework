#                  _   _                 _     _
#    ___  ___ ___ | |_| |_ ______ _  ___| |__ / |
#   / __|/ __/ _ \| __| __|_  / _` |/ __| '_ \| |
#   \__ \ (_| (_) | |_| |_ / / (_| | (__| | | | |
#   |___/\___\___/ \__|\__/___\__,_|\___|_| |_|_|
#
#        Zac Scott (github.com/scottzach1)
#
#  https://github.com/scottzach1/python-injection-framework

from typing import NoReturn, TypeVar

from scottzach1.pif import exceptions
from scottzach1.pif.providers.provider import Provider

T = TypeVar("T")


class Blank(Provider[T]):
    """
    A placeholder for a provider. Say what it will provide with `Blank[str]()`.
    """

    __slots__ = ()

    def _evaluate(self) -> NoReturn:
        raise exceptions.BlankProviderException()
