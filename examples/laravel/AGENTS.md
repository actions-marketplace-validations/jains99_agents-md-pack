<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole repository. This file covers the Laravel application; `vendor/` and `node_modules/` are out of scope.

## Project

Laravel 12 application on PHP 8.3 serving the customer portal and its JSON API. Dependencies are managed with Composer, frontend assets with Vite. Tests run on Pest and code style is enforced by Pint. Configuration lives in `config/` and is read from the environment, never hardcoded in application code.

## Setup

```bash
composer install
cp .env.example .env
php artisan key:generate
php artisan migrate --seed
npm install
npm run build        # compile frontend assets once; or run `npm run dev` in a second terminal while editing views
php artisan serve    # http://127.0.0.1:8000
```

Local development uses SQLite unless `.env` points at MySQL or Postgres. Migrations must run on all three.

## Commands

```bash
php artisan test                          # full Pest suite
php artisan test --filter=OrderTest        # one test class
php artisan test --filter=it_rejects_partial_refund
./vendor/bin/pint                         # format every PHP file
./vendor/bin/pint --dirty                  # format only files changed against git
./vendor/bin/pint --test                   # check style without writing
php artisan migrate:fresh --seed           # rebuild the local database
php artisan route:list --path=api          # inspect registered routes
php artisan make:test OrderTest --pest     # new Pest test in tests/Feature
```

Run Pint on the files you touched before every commit. Never run `migrate:fresh` outside a local database.

## Layout

- `app/Http/Controllers/` controllers only. Thin actions, no business logic and no direct Eloquent chains longer than a simple find.
- `app/Http/Requests/` FormRequest classes for validation and authorization.
- `app/Models/` Eloquent models, relationships and scopes.
- `app/Services/` business logic, called by controllers, jobs and commands.
- `app/Policies/` authorization rules, one policy per model.
- `database/migrations/` schema changes, `database/factories/` test factories, `database/seeders/` seed data.
- `resources/views/` Blade templates, `resources/js/` and `resources/css/` Vite entrypoints.
- `routes/web.php` browser routes, `routes/api.php` JSON API routes.
- `tests/Feature/` HTTP and database tests, `tests/Unit/` pure unit tests.

## Patterns

- Controllers validate through a FormRequest, authorize through a policy, call a service and return a resource or view. A controller action longer than 15 lines means logic belongs in a service.
- Models declare `$fillable` or `$guarded`. Never use `$guarded = []`; mass assignment is a bug.
- Multi-write operations run inside `DB::transaction()`. No partial writes on failure.
- Eager load relationships with `with()` or `$with` on the query. A loop issuing queries is an N+1 bug, not a style issue.
- Money is stored as integer cents in the database and formatted at the edge. Never float.
- Use `config()` in application code. `env()` is allowed only inside `config/*.php`.
- Queued work goes through jobs (`php artisan queue:work`); do not do slow work inline in a request.

## Testing

- Pest feature tests cover every endpoint: happy path, validation (422), authorization (403), not found (404).
- Use `RefreshDatabase` and model factories. No manual inserts in tests.
- Fake external systems: `Queue::fake()`, `Mail::fake()`, `Http::fake()`, `Storage::fake()`.
- A bug fix needs a regression test that fails before the fix.
- Unit tests for services and value objects, feature tests for anything that touches routes or the database.

## Boundaries

- Never edit files in `vendor/` or `node_modules/`; change the dependency in `composer.json` or `package.json` instead.
- Never edit an already-applied migration in `database/migrations/`. Add a new one.
- Migrations are reversible: every `up()` needs a real `down()` that restores the previous schema and data.
- Never commit `.env`, `storage/*.key`, database dumps or anything under `storage/logs/`.
- Do not run destructive artisan commands (`migrate:fresh`, `db:wipe`) against a shared or production database.
- Do not hand-edit `composer.lock`; use `composer update <package>` and commit the lockfile.
- Do not add a package without checking that it supports PHP 8.3 and Laravel 12.

## Code Review Rules

- Controllers validate through a FormRequest and delegate business logic to a service; action bodies stay under 15 lines.
- Models never use `$guarded = []`; mass assignment is a bug.
- An applied migration is never edited, and every migration has a working `down()`.

## Done means

1. `php artisan test` passes.
2. `./vendor/bin/pint --test` reports no style issues.
3. `php artisan migrate` and `php artisan migrate:rollback` both run cleanly on a scratch database.
4. The changed endpoint has feature tests for the failure paths above.
5. `php artisan route:list` shows only the intended route changes.
6. No new errors in `storage/logs/laravel.log` after exercising the change.
