# Change Log

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](http://keepachangelog.com/)
and this project adheres to [Semantic Versioning](http://semver.org/).

## [v1.2.0] - 2026-12-28

### Added

- `provider.injected`, for use as the default of an argument: `client: Client = ClientProvider.injected`. It is the
  provider itself, but type checkers see the type that it provides. A plain `ClientProvider` still works
- `Blank[str]()` says what a blank provider will provide
- The package has type information (`py.typed`). Mypy now reads it, and so reports plain providers as defaults

## [v1.1.0] - 2026-12-27

### Added

- Support for Python 3.14
- `wiring.wire()` also handles class methods

### Changed

- A function that is already injected is not wrapped again by `wiring.inject` or `wiring.wire()`
- An injected coroutine function is still recognised as one, for example by web frameworks

### Fixed

- `Singleton` could create several instances when threads used it for the first time together
- `wiring.wire()` broke static methods that are called on an instance
- `with provider.override(...) as override` gave a generator instead of the `Override`
- A missing positional-only argument was filled with a placeholder instead of raising `TypeError`

## [v1.0.0] - 2025-02-15

Move to scottzach1 vendor namespace! 📦️

### Added

### Changed

- Move to scottzach1 vendor namespace (see discussion at [#2](https://github.com/scottzach1/python-injection-framework/issues/2))

### Fixed

### Removed

## [v0.1.0] - 2025-02-15

Migrate to UV! 🌞

### Added

- CI
    - `pip-audit` job

### Changed

- Migrate to UV
    - Move to src/ layout
    - Replace poetry config with uv
    - Update pipelines

### Fixed

### Removed

- Poetry
    - `[tool.poetry]` from `pyproject.toml`
    - `poetry.lock` file

## [v0.0.2] - 2024-06-12

Add language support for 3.10! 🐍

### Added

- Language support for Python 3.10
    - Drop 3.12 generics syntax usage
    - Drop typing.Self usage
    - Add matrix testing for 3.10, 3.11, 3.12 versions

### Changed

- Publish badges only on tags pipeline

### Fixed

- Circular imports bug for wiring.intercept
- Small documentation changes

## [v0.0.1] - 2024-06-04

Evaluate transitive Providers! ↩️

### Added

- Factory/Singleton now evaluate Provider arguments at runtime

### Changed

- Renamed `BlankProvider` -> `Blank`
- Moved providers into dedicated package

### Fixed

- Broken example in examples/simple_service

### Closes

## [v0.0.0] - 2024-06-03

Pre Release! 🚀

### Added

- Wiring via `@wiring.inject` or `wiring.wire()`
- Providers for injection
    - BlankProvider
    - ExistingSingleton
    - Singleton
    - Factory
- Overriding providers with context managers
- Simple service example to examples/

### Changed

### Fixed

### Closes
