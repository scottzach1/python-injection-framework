"""
Checked by ty, and never run. An unused `ty: ignore` is an error, so each one here has to hide a real mistake.
"""

from typing import assert_type

from scottzach1.pif import providers, wiring


class Client:
    def __init__(self, url: str) -> None:
        self.url = url


Url = providers.Blank[str]()
ClientProvider = providers.Singleton(Client, url=Url)

assert_type(Url(), str)
assert_type(ClientProvider(), Client)
assert_type(providers.Factory(Client, "url")(), Client)
assert_type(providers.ExistingSingleton(1)(), int)


@wiring.inject
def fetch(path: str, client: Client = ClientProvider.injected, *, url: str = Url.injected) -> str:
    return f"{client.url}/{path}"


@wiring.inject
async def fetch_async(client: Client = ClientProvider.injected) -> str:
    return client.url


@wiring.inject
def wrong_provider(client: Client = Url.injected) -> None: ...  # ty: ignore[invalid-parameter-default]


async def main() -> None:
    assert_type(fetch("path"), str)
    assert_type(fetch("path", Client("url"), url="url"), str)
    assert_type(await fetch_async(), str)
    fetch()  # ty: ignore[missing-argument]
    fetch(1)  # ty: ignore[invalid-argument-type]


with ClientProvider.override_existing(Client("url")) as override:
    override.disable()
