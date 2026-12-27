# Contributing

Bug reports and pull requests are welcome. For a larger change, please open an
[issue](https://github.com/scottzach1/python-injection-framework/issues) first.

## Setting up

You need [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/scottzach1/python-injection-framework.git
cd python-injection-framework
uv sync
uv run pre-commit install
```

## Checking your change

```sh
uv run pytest
uv run ty check
uv run pre-commit run --all-files
```

The tests also run every Python example in the README, so each has to be a whole program.
`tests/typed.py` is not run, but checked by ty.
Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/).

`dev/banner.sh` draws the banner. It needs Chrome and ffmpeg.

## Releasing

1. Set the version with `uv version`, and add the date to its section in `CHANGELOG.md`.
2. Once that is on `main`, push a signed tag such as `v1.2.0`.

GitHub Actions then runs all checks and uploads the package to PyPI.
