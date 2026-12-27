import inspect


class PifException(Exception):
    """
    Any custom exception thrown by the Python Injection Framework (PIF).
    """

    msg: str

    def __init__(self, msg: str | None = None, *args: object) -> None:
        super().__init__(*args)
        self.msg = msg or inspect.cleandoc(self.__doc__ or "")

    def __str__(self) -> str:
        return self.msg

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.msg!r})"


class BlankProviderException(PifException):
    """
    Attempted to evaluate a BlankProvider. Make sure to override this first!
    """
