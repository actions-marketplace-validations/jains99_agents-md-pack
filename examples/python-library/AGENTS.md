<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole repository. This is a published Python library; its public API is everything exported from `src/acme_parse/__init__.py`.

## Project

Pure-Python library for parsing and validating invoice documents, published to PyPI as `acme-parse`. Python 3.10 to 3.13, typed (`py.typed` ships in the wheel), no runtime dependencies beyond `pydantic`. Managed with uv; built with hatchling.

## Setup

```bash
uv sync --all-extras            # creates .venv and installs dev tools
uv run pre-commit install
```

## Commands

```bash
uv run ruff check . --fix       # lint, must end clean
uv run ruff format .            # format
uv run mypy src                 # strict mode, configured in pyproject.toml
uv run pytest -q                # full suite
uv run pytest -q tests/test_dates.py::test_rejects_ambiguous_day
uv run nox -s tests             # every supported Python version, as CI does
uv build                        # sdist and wheel into dist/
```

## Layout

- `src/acme_parse/` the package. `src/` layout, so tests always import the installed package.
- `src/acme_parse/_internal/` private helpers. Anything here may change without notice.
- `tests/` mirrors the package layout. Shared fixtures in `tests/conftest.py`, sample documents in `tests/data/`.
- `docs/` MkDocs site; API pages are generated from docstrings.
- `CHANGELOG.md` one entry per user-visible change, under the `Unreleased` heading.

## Patterns

- Public functions have full type hints and a docstring with one example that doctest runs.
- Raise `acme_parse.ParseError` (or a subclass) for bad input. Never let `KeyError` or `IndexError` escape the public API.
- Keep import time low: no heavy imports at module level in `__init__.py`.
- Dates are `datetime.date`; amounts are `decimal.Decimal`. Never float for money.

## Testing

- Every bug fix starts with a failing test in the matching `tests/test_*.py`.
- Parsers get property-based tests with Hypothesis for round-trips (`parse(format(x)) == x`).
- Coverage must not drop: `uv run pytest --cov=acme_parse --cov-fail-under=95`.
- Doctests run as part of the suite; keep docstring examples executable.

## Boundaries

- Never change a public function signature or remove an export without a deprecation warning and a CHANGELOG entry.
- Never add a runtime dependency. Dev-only tools go in `[dependency-groups]` in `pyproject.toml`.
- Do not edit `uv.lock` by hand; change `pyproject.toml` and run `uv lock`.
- Do not bump the version in `pyproject.toml`; releases are cut by a maintainer.
- Never import from `_internal` in tests of the public API; test through the public names.

## Code Review Rules

- A public signature or export is not changed or removed without a deprecation warning and a CHANGELOG entry.
- No runtime dependency is added; the library stays on the standard library only.
- Errors raised to callers are documented exception types such as `ParseError`, never a bare `KeyError` or `IndexError`.

## Done means

1. `uv run ruff check .`, `uv run ruff format --check .` and `uv run mypy src` pass with no new ignores.
2. `uv run pytest -q` passes, and `uv run nox -s tests` passes if you touched version-specific code.
3. Public changes have a docstring example and a line in `CHANGELOG.md` under `Unreleased`.
4. `uv build` succeeds and `py.typed` is in the wheel.
