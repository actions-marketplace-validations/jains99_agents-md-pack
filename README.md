# agents-md-pack

[![ci](https://github.com/jains99/agents-md-pack/actions/workflows/ci.yml/badge.svg)](https://github.com/jains99/agents-md-pack/actions/workflows/ci.yml)
[![AGENTS.md score](https://img.shields.io/endpoint?url=https://jains99.github.io/agents-md-pack/badge/jains99/agents-md-pack.json)](https://jains99.github.io/agents-md-pack/?repo=jains99/agents-md-pack)

Battle-tested `AGENTS.md` files for real stacks, plus a linter that scores your own.

**[Score your AGENTS.md in the browser →](https://jains99.github.io/agents-md-pack/)** Paste a file or type `owner/repo`. Every failed check comes with how to fix it, and you get a badge for your README. Nothing is uploaded.

**[AGENTS.md leaderboard →](https://jains99.github.io/agents-md-pack/leaderboard.html)** The root AGENTS.md of the most-starred repos on GitHub, scored and updated weekly.

**Let your agent write it:** `npx skills add jains99/agents-md-pack` installs a skill that reads your repo, writes an AGENTS.md from the closest template, scores it and fixes it until it passes. Works in Claude Code, Codex, Cursor and other agents the [skills CLI](https://github.com/vercel-labs/skills) supports.

**Or from the site:** `npx skills add https://jains99.github.io/agents-md-pack --skill agents-md` reads the same skill from the discovery index at `docs/.well-known/agent-skills/index.json` instead of cloning the repo, and checks the archive digest before writing anything.

**Agent Plugins package:** the root `plugin.json` follows the Agent Plugins 1.0.0 spec, so any client that implements it can load the `agents-md` skill straight from `skills/`.

<img width="520" alt="The browser scorer showing 100/100 for jains99/agents-md-pack" src="docs/demo.png">

| How the big repos score ([scorecard](SCORECARD.md)) | Score |
|---|---:|
| openai/openai-python | **95** |
| NVIDIA/NeMo | **90** |
| openai/openai-agents-python | **80** |
| makenotion/notion-sdk-js | **75** |
| microsoft/vscode | **5** |

These are the flagship repos of the four companies that named AGENTS.md a standard on [interoperable-context.org](https://interoperable-context.org), scored at pinned commits on 8 December 2026.

Coding agents start every task blind: they guess your package manager, invent test commands, and copy conventions from the wrong corner of the repo. An `AGENTS.md` at the repo root fixes most of that in one file. This pack gives you a working starting point instead of a blank page.

## Use one

```bash
cp examples/nextjs-app/AGENTS.md ./AGENTS.md
```

Starting a new project? [Use this template](https://github.com/new?template_owner=jains99&template_name=agents-md-pack) to get the examples, the linter and a CI check in one click.

Then edit two things: your package manager and your test command. Everything else is a sane default you can trim.

## What's inside

| Example | Stack | What it enforces |
|---|---|---|
| `nextjs-app` | Next.js App Router, TypeScript, pnpm, Playwright | Server components by default, typed boundaries, screenshot proof for UI changes |
| `astro` | Astro, TypeScript, content collections, Playwright | Zero JS by default, islands only where interactive, schema changes need a migration note |
| `fastapi-service` | FastAPI, SQLAlchemy, Alembic, pytest, ruff, mypy | Routers stay thin, migrations are reversible, every endpoint has 4xx tests |
| `django` | Django 5, Python 3.12, uv, pytest-django, ruff | Views stay thin, settings come from the environment, migrations are never hand-edited |
| `go-service` | Go, chi, sqlc, golangci-lint | Error wrapping, context propagation, generated code is never hand-edited |
| `rust-cargo` | Rust, Cargo workspace, clippy, rustfmt, cargo test | Workspace lints, no `unsafe` without a safety comment, money in minor units, one test command per crate |
| `monorepo` | pnpm, Turborepo | Change only the target package and its dependents, no cross-app imports |
| `flutter-app` | Flutter, Riverpod, go_router | Feature folders, no build context across async gaps, widget test per screen |
| `swiftui` | SwiftUI, Xcode, Swift Package Manager, XCTest or Swift Testing, SwiftLint | Thin SwiftUI views, NavigationStack navigation, never edit `.xcodeproj` internals by hand |
| `laravel` | Laravel 12, PHP 8.3, Composer, Pest, Pint | Thin controllers, reversible migrations, never edit `vendor/` |
| `rails` | Rails 8, Ruby 3.3, Bundler, Minitest, RuboCop | Thin controllers, reversible migrations, never hand-edit `db/schema.rb` |
| `python-library` | Python library, uv, pytest, ruff, mypy, nox | Public API is frozen without a deprecation, no runtime dependencies, doctested examples |
| `typescript-library` | TypeScript npm package, pnpm, tsup, Vitest, changesets | Named exports only, ESM and CJS types checked, no hand version bumps |
| `spring-boot-service` | Spring Boot 3, Java 21, Gradle, JPA, Flyway, Testcontainers | Append-only migrations, DTOs not entities, real Postgres in integration tests |
| `dotnet` | ASP.NET Core, .NET 10, EF Core, PostgreSQL, xUnit, Testcontainers | DTOs not entities, append-only migrations, real Postgres in integration tests |

Each file is 50-90 lines. Long enough to be useful, short enough that an agent actually follows it.

The first line of each example is an HTML comment with the template version, for example `<!-- agents-md-pack template v2026.12 ... -->`. Keep it when you copy a file: the linter reads it and tells you when a newer version of the template exists. It contains no tracking and no identifier, and it does not change the score.

## Score your own

In the browser: [jains99.github.io/agents-md-pack](https://jains99.github.io/agents-md-pack/). On the command line, with nothing to install beyond Python 3.9+:

```bash
python3 scripts/check_agents.py AGENTS.md
```

```

```

Each failed check prints a `fix:` line saying what to add. `--quiet` hides them. Exit code is non-zero below the threshold (default 70).

### Check the file against the repo

A file can be well structured and still wrong: a script that was renamed, a folder that moved, `pnpm` commands in a repo locked with npm. Add `--repo .` to check that every command and path in the file exists:

```bash
python3 scripts/check_agents.py AGENTS.md --repo .
```

```
repo match: 2 references not found, worth a check
  stale line 14: `pnpm` runs script `typecheck`, but package.json has no such script
        fix: Add `typecheck` to the scripts in package.json, or change line 14 to a script that exists.
  stale line 31: `src/legacy` was not found in the repo
        fix: Update the path on line 31, or delete the rule if that code is gone.
```

It checks package.json scripts, Makefile and justfile targets, script paths, paths in backticks, and the lockfile against the package manager the file names. It skips anything it cannot be sure of: commands after `cd`, `--filter` commands, gitignored and generated paths, example names such as `foo.ts`, and bare file names in prose. It can still flag a file the agent is meant to create, so read each finding as "worth a check", not as an error. The leaderboard does not show it. Stale references are reported separately and do not change the score; add `--fail-on-stale` to fail CI on them. The browser scorer runs the same check when you score `owner/repo`.

## Run it in CI

```yaml
- uses: actions/checkout@v4
- uses: jains99/agents-md-pack@v1
  with:
    files: AGENTS.md        # space-separated, for nested files too
    min-score: 70
    check-repo: true        # report stale commands and paths (default true)
    fail-on-stale: false    # set true to fail the build on them
```

## Run it before every commit

With [pre-commit](https://pre-commit.com), add this to `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/jains99/agents-md-pack
    rev: v1.1.0
    hooks:
      - id: agents-md          # prints the score and fixes, never blocks
      # - id: agents-md-strict # blocks the commit below 70; add args: [--min, "80"] to change it
```

It runs only when an `AGENTS.md` changes, and takes a fraction of a second.

## Add the badge

Repos on the [leaderboard](https://jains99.github.io/agents-md-pack/leaderboard.html) get a badge that updates weekly. Replace `OWNER/REPO`:

```markdown
[![AGENTS.md score](https://img.shields.io/endpoint?url=https://jains99.github.io/agents-md-pack/badge/OWNER/REPO.json)](https://jains99.github.io/agents-md-pack/?repo=OWNER/REPO)
```

Not on the board? [Score your repo](https://jains99.github.io/agents-md-pack/) and the page gives you a badge for your current score.

## What the linter checks

- What the project is (15), a fenced block of real commands (15, plus 5 for four or more), how to test (15), at least two explicit never/do-not boundaries (15), a done or verification section (15), three or more level-2 headings (10) and a scope line (5).
- Vague rules that an agent cannot act on, such as "follow best practices" or "be careful", cost points.
- Length: under 20 lines or over 220 costs points, because agents skim or truncate long files.
- Reported without scoring: whether the file has a `## Code Review Rules` section, which Codex code review reads, and how many rules it holds. Every example in this repo carries one.
- The full rubric and its caveats are in [SCORECARD.md](SCORECARD.md#what-the-score-means).

## What good looks like
1. **Commands over prose.** `pnpm test -- --run` beats "make sure tests pass".
2. **Boundaries beat preferences.** "Never edit `src/generated/**`" is followed; "prefer clean architecture" is not.
3. **A definition of done** the agent can check itself: lint, typecheck, tests, one end-to-end flow.
4. **Scope notes** for the odd corners: where the legacy code lives, what not to refactor.
5. **Short.** If it takes five minutes to read, it will not be followed.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). New examples should use real commands from a real project and pass the linter at 80 or above.

## License

MIT
