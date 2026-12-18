<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole repository. This is one Rails application. Do not edit anything outside it.

## Project

Ruby on Rails 8 application on Ruby 3.3 and PostgreSQL, with Hotwire (Turbo and Stimulus) for the frontend. Bundler manages gems, RuboCop enforces style, and tests run on Minitest.

## Setup

```bash
bundle install
bin/rails db:prepare
bin/rails server
```

## Commands

```bash
bin/rails db:migrate                          # apply pending migrations
bin/rails db:rollback STEP=1                  # undo the last migration
bin/rails test                               # Minitest unit and integration suite
bin/rubocop                                  # lint and style, must be clean
bin/rails test test/models/order_test.rb:42   # one test by file and line
bin/rails zeitwerk:check                      # autoloading check after moving files
bin/rails routes                             # confirm a route before using it
```

## Layout

- `app/models/` Active Record models, validations, scopes and domain rules.
- `app/controllers/` HTTP layer only. Thin actions, strong parameters, no business logic.
- `app/services/` service objects for multi-step operations that cross models.
- `app/views/` ERB or ViewComponent templates, one folder per controller.
- `app/javascript/` Stimulus controllers, one file per controller.
- `config/routes.rb` the single source of truth for URLs.
- `db/migrate/` migrations. `db/schema.rb` is generated from them.
- `test/` mirrors the app tree. Fixtures live in `test/fixtures/`.

## Patterns

- Controllers: set the record in a `before_action`, keep actions under 10 lines, render or redirect once. Move branching logic into a model method or service.
- Use strong parameters (`params.require(:order).permit(:status)`) and never pass raw `params` into `create` or `update`.
- Prefer scopes and query methods on the model over chaining conditions in the controller.
- Avoid N+1 queries: use `includes`, `preload` or `eager_load` when a view touches an association.
- Long-running work goes to Active Job (`app/jobs/`), not the request cycle.
- Rescue only what you can handle. Let unexpected errors reach the error reporter.

## Testing

- Minitest with fixtures. Run the test file for the area you changed before the full run.
- Model tests cover validations, scopes and edge cases. Request or controller tests cover status codes and redirects. System tests cover the user path.
- A bug fix needs a regression test that fails before the change.
- Tests must not hit the network. Stub external HTTP with WebMock or VCR.

## Boundaries

- Never edit `db/schema.rb` by hand. Change the database with a migration and run `bin/rails db:migrate`.
- Never write a migration without a working rollback. Use `change` only for reversible operations, otherwise define both `up` and `down`.
- Never edit an already-applied migration. Add a new one.
- Never commit `config/master.key`, `.env` files or secrets. Use `bin/rails credentials:edit`.
- Do not add a gem without checking it against the Ruby and Rails versions and the license allowlist.
- Do not touch `infra/` or deployment config here; those are owned by another repository.

## Code Review Rules

- Never edit `db/schema.rb` by hand; change the database with a migration and run `bin/rails db:migrate`.
- Controllers use strong parameters and keep actions under 10 lines; branching logic lives in a model method or service.
- An already-applied migration is never edited; add a new one with a working rollback.

## Done means

1. `bin/rails db:migrate` and `bin/rails db:rollback` both run cleanly on a scratch database.
2. `bin/rubocop` reports no offenses and `bin/rails test` passes.
3. New or changed behavior has a test covering the failure path, not only the happy path.
4. `git diff db/schema.rb` contains only the changes from the intended migration.
