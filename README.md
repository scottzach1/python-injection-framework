<h1 align="center">
  <img src="https://raw.githubusercontent.com/scottzach1/python-injection-framework/main/docs/media/banner.webp" alt="Python Injection Framework: Simple dependency injection for Python">
</h1>

<p align="center">
  <a href="https://github.com/scottzach1/python-injection-framework/actions/workflows/pipeline.yml"><img src="https://github.com/scottzach1/python-injection-framework/actions/workflows/pipeline.yml/badge.svg?branch=main" alt="Checks"></a>
  <a href="https://pypi.org/project/python-injection-framework/"><img src="https://img.shields.io/pypi/v/python-injection-framework" alt="Latest version on PyPI"></a>
  <a href="https://github.com/scottzach1/python-injection-framework/blob/main/LICENSE"><img src="https://img.shields.io/github/license/scottzach1/python-injection-framework" alt="Licence"></a>
  <a href="https://github.com/scottzach1/python-injection-framework/blob/main/pyproject.toml"><img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python 3.11 or later"></a>
</p>

Python Injection Framework (PIF) fills in the arguments of your functions. You give an
argument a *provider* as its default value, and PIF calls the provider when the function
is called without that argument. In tests, you replace the provider instead of patching
modules.

It is small, has no dependencies, and is for people who want dependency injection without
a container or configuration files.

```python
from scottzach1.pif import providers, wiring


class Client:
    def __init__(self, url: str):
        self.url = url


ClientProvider = providers.Singleton(Client, url="https://example.com")


@wiring.inject
def fetch(path: str, client: Client = ClientProvider.injected) -> str:
    return f"{client.url}/{path}"


assert fetch("users") == "https://example.com/users"

# In a test, or anywhere else:
with ClientProvider.override_existing(Client("https://test.local")):
    assert fetch("users") == "https://test.local/users"
```

## Installing

```sh
pip install python-injection-framework
```

Or `uv add python-injection-framework`. It needs Python 3.11 or later.

## Using it

### Providers

| Provider                           | What it gives                                                       |
|:-----------------------------------|:--------------------------------------------------------------------|
| `Singleton(func, *args, **kwargs)` | The result of `func`, which is called once, on first use            |
| `Factory(func, *args, **kwargs)`   | A new result of `func` each time                                    |
| `ExistingSingleton(value)`         | A value that you already have                                       |
| `Blank[str]()`                     | Nothing: it raises `BlankProviderException` until you override it   |

The arguments of `Singleton` and `Factory` can be providers too:

```python
from scottzach1.pif import providers

Token = providers.Blank[str]()
Headers = providers.Factory(dict[str, str], authorization=Token)

Token.override_existing("secret")

assert Headers() == {"authorization": "secret"}
```

### Injecting

Give an argument `provider.injected` as its default. Type checkers then see the type that is
provided, and report it if that is not the type of the argument. At runtime it is the
provider itself, so `client: Client = ClientProvider` also works, but type checkers reject it.

`@wiring.inject` handles one function, as in the first example. It also works on `async`
functions.

`wiring.wire` handles all functions and methods in the modules you give it, so they need no
decorator. `wiring.unwire` undoes that.

```python
from scottzach1.pif import providers, wiring


Name = providers.ExistingSingleton("world")


def greet(name: str = Name.injected) -> str:
    return f"hello {name}"


wiring.wire([__name__])

assert greet() == "hello world"
assert greet("you") == "hello you"
```

### Overriding

`override` replaces a provider with another one, and `override_existing` with a value. Both
work right away. In a `with` block, they end with the block. Otherwise, call `disable()` on
what they return.

```python
from scottzach1.pif import providers

Name = providers.ExistingSingleton("original")

override = Name.override_existing("first")
assert Name() == "first"

with Name.override(providers.Factory(lambda: "second")):
    assert Name() == "second"

assert Name() == "first"

override.disable()
assert Name() == "original"
```

### Good to know

- Providers are only called when a function needs them, not when it is defined.
- A `Singleton` keeps its result. Overriding a provider that it was made from changes nothing
  afterwards, so override the `Singleton` itself.
- `wire` changes the functions in a module. Code that ran `from module import function` before
  that still has the old one.

[examples/](https://github.com/scottzach1/python-injection-framework/tree/main/examples) has a
small application with a test.

## Contributing

See [CONTRIBUTING.md](https://github.com/scottzach1/python-injection-framework/blob/main/CONTRIBUTING.md).
Changes are listed in the
[changelog](https://github.com/scottzach1/python-injection-framework/blob/main/CHANGELOG.md).

## Licence

[BSD 3-Clause](https://github.com/scottzach1/python-injection-framework/blob/main/LICENSE)
