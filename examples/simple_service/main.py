from scottzach1.pif import providers, wiring


class ApiClient:
    """
    An API client that takes a domain and token.
    """

    def __init__(self, domain: str, token: str) -> None:
        assert domain and token

    def do_stuff(self) -> None: ...


# Define some providers to use for injection.
ApiDomainProvider = providers.Blank[str]()
ApiTokenProvider = providers.Blank[str]()
ApiClientProvider = providers.Singleton(ApiClient, domain=ApiDomainProvider, token=ApiTokenProvider)


@wiring.inject
def main(client: ApiClient = ApiClientProvider.injected) -> None:
    """
    Your application logic.
    """
    client.do_stuff()


if __name__ == "__main__":
    ApiDomainProvider.override_existing("example.domain.com")
    ApiTokenProvider.override_existing("*****")

    main()
