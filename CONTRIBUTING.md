# Contributing

## Set up

Install Python 3.13+ and [uv](https://docs.astral.sh/uv/), then install project and development dependencies:

```sh
uv sync --all-groups
```

## Checks

Before opening a pull request, run:

```sh
uv run ruff check .
uv run ruff format --check .
uv run ty check
uv run pytest
uv run pytest --cov=webhook_bridge --cov-report=term-missing
```

Install pre-commit hooks with `uv run pre-commit install`. The hooks run Ruff linting, Ruff formatting, and ty type checks.

## Pull requests

Keep changes focused, include tests for behavior changes, and update the documentation and changelog when appropriate. Pull requests to `main` must bump the project version in `pyproject.toml`; the CI workflow checks this against the target branch.
