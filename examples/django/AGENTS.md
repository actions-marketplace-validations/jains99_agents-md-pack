<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole repository. This is one Django project. Generated migrations under `apps/*/migrations/` are owned by the database, not by hand edits.

## Project

Django 5 application on Python 3.12 serving a server-rendered site and a small JSON API. Data lives in PostgreSQL through the Django ORM, with Redis for the cache and Celery for background jobs. Dependencies and virtualenv are managed with uv.

## Setup

```bash
uv sync
cp .env.example .env
uv run python manage.py migrate
uv run python manage.py runserver
```

The dev server runs on http://localhost:8000. `manage.py` loads `.env` with `python-dotenv` and defaults `DJANGO_SETTINGS_MODULE` to `config.settings.local`; override it in the environment for other settings. Every environment variable the settings read is listed in `.env.example`.

## Commands

```bash
uv run ruff check .                    # lint, must be clean
uv run ruff check . --fix              # autofix the issues ruff can fix
uv run ruff format .                   # format the code base
uv run python manage.py check          # system checks, no errors
uv run python manage.py makemigrations # after changing a model
uv run python manage.py migrate        # apply to the local database
uv run python manage.py makemigrations --check --dry-run  # fails if a model has no migration
uv run pytest -q                       # full suite, no network access
uv run pytest -q apps/orders/tests.py::test_rejects_non_positive_refund
```

Read `uv run python manage.py help` before inventing a management command; the built-in ones cover most tasks. Do not run the test suite against the development database.

## Layout

- `config/settings/` split by environment: `base.py`, `local.py`, `production.py`. Only `base.py` holds shared settings.
- `config/urls.py` root URLconf. App URLconfs are included here with a namespace.
- `apps/<domain>/models.py` database models, one app per bounded context.
- `apps/<domain>/services.py` business logic and transactions. Views call these functions.
- `apps/<domain>/views.py` request handling and response rendering only.
- `apps/<domain>/migrations/` generated migrations, committed with the model change.
- `apps/<domain>/tests.py` and `tests/` shared fixtures and factories.
- `templates/` project templates; app templates live under `apps/<domain>/templates/`.
- `static/` source assets. `staticfiles/` is build output and is never edited.

## Patterns

- Keep views thin. A view parses the request, calls a service and renders the result. Queries and business rules belong in `services.py`.
- Every write that spans more than one row runs inside `transaction.atomic`. Use `select_for_update()` when two requests can change the same row.
- Query through the ORM. Raw SQL is allowed only with bound parameters and a comment explaining why the ORM cannot express it.
- Refer to the user model through `settings.AUTH_USER_MODEL` and `get_user_model()`. Never import `django.contrib.auth.models.User` directly.
- Validate all input with a Django form or a serializer before it reaches a service. Never trust `request.POST`, `request.GET` or a JSON body.
- Settings come from the environment. Secrets, database credentials and `ALLOWED_HOSTS` are read with `os.environ` and have no production default.
- Datetimes are timezone-aware with `USE_TZ = True`; call `timezone.now()`, never `datetime.now()`.
- Templates rely on autoescaping. `mark_safe` and `{% autoescape off %}` need a comment and reviewed input.

## Testing

- pytest with `pytest-django`. Settings are wired in `pyproject.toml` under `[tool.pytest.ini_options]`.
- Database tests use `@pytest.mark.django_db` and a transactional rollback per test. Never test against a persistent database.
- Every new view needs a success test, a permission-denied test (401 or 403) and an invalid-input test (400 or form errors).
- Every bug fix needs a regression test that fails before the fix and passes after it.
- Mock outbound HTTP with `responses`. Tests must not reach the network or send email; use `django.core.mail.outbox`.
- Use `reverse()` for URLs in tests. Hardcoded paths break when a URLconf changes.

## Boundaries

- Never hand-edit an applied migration in `apps/*/migrations/`. Change the model, run `makemigrations`, and commit the new revision.
- Never commit `.env`, `db.sqlite3`, `media/` or any file holding a real secret or token.
- Never hardcode `SECRET_KEY`, `DEBUG = True` or database credentials in `config/settings/`. Read them from the environment.
- Do not edit `staticfiles/` or collected vendor assets by hand; run `uv run python manage.py collectstatic`.
- Do not add a dependency without checking it supports Python 3.12 and the project license allowlist.
- Do not touch `infra/` or deployment configuration from this repository; it is managed elsewhere.

## Code Review Rules

- An applied migration is never edited; change the model and run `makemigrations`.
- Every write spanning more than one row runs inside `transaction.atomic`.
- The user model is never imported directly; use `settings.AUTH_USER_MODEL` or `get_user_model()`.

## Done means

1. `uv run python manage.py makemigrations --check --dry-run` reports no missing migrations.
2. `uv run ruff check .` and `uv run ruff format --check .` pass.
3. `uv run pytest -q` passes, including a regression test for the change.
4. `uv run python manage.py check` reports no issues.
5. Migrations apply cleanly to a fresh database with `uv run python manage.py migrate`.
