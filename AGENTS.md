# AGENTS.md

Scope: whole repository. This file covers the linter, the example files, the GitHub Action and the browser scorer in `docs/`.

## Project

agents-md-pack is a set of example `AGENTS.md` files for real stacks plus `scripts/check_agents.py`, a linter that scores an `AGENTS.md` out of 100. The same linter runs in three places: on the command line, as a GitHub Action (`action.yml`), and in the browser through Pyodide (`docs/index.html`).

## Commands

```bash
python3 scripts/check_agents.py AGENTS.md --repo .        # score this file and check its commands and paths exist
python3 scripts/check_agents.py --all --min 80             # score every example, as CI does
python3 scripts/check_agents.py AGENTS.md --all --min 80   # both at once
python3 -m py_compile scripts/check_agents.py              # syntax check
python3 scripts/stamp_examples.py --check                  # every example carries the current version line
python3 scripts/build_leaderboard.py --scan 100 --out /tmp/lb   # small leaderboard run, outside docs/
```

Preview the browser scorer locally:

```bash
python3 -m http.server 8000 -d docs                        # then open http://localhost:8000
```

The page loads `scripts/check_agents.py` from the default branch on raw.githubusercontent.com, so a local preview scores with the linter on `main`, not your working copy.

## Layout

- `scripts/check_agents.py` the linter. Standard library only, one file, no install step.
- `examples/<stack>/AGENTS.md` one example per stack, 50 to 120 lines each. Line 1 is a version stamp written by `scripts/stamp_examples.py` from `PACK_VERSION` in the linter.
- `rules/*.md` paste-in snippets, under 25 lines each.
- `action.yml` composite GitHub Action that runs the linter on a consumer repository.
- `docs/index.html` the browser scorer, served by GitHub Pages from `docs/` on `main`.
- `scripts/build_leaderboard.py` scores the root AGENTS.md of the most-starred repos. A weekly workflow runs it.
- `docs/leaderboard.html` renders `docs/leaderboard.json`. `docs/badge/<owner>/<repo>.json` are shields.io endpoint badges.
- `SCORECARD.md` scores of third-party files at pinned commits.
- `skills/agents-md/SKILL.md` an agent skill for `npx skills add`. It fetches templates and the linter from `main`; never copy them into the skill.
- `plugin.json` the Agent Plugins 1.0.0 manifest for the repository; `skills/agents-md/SKILL.md` is its one skill.
- `.pre-commit-hooks.yaml` and `pyproject.toml` make the linter a pre-commit hook and a `check-agents` command.
- `.github/ISSUE_TEMPLATE/` forms for new stack examples and leaderboard corrections.

## Testing

There is no unit test suite. The examples are the test fixtures: every one must score 80 or above, and so must this file.

- After changing the linter, run `python3 scripts/check_agents.py AGENTS.md --all --min 80` and read every line of output, not only the exit code.
- After changing `docs/index.html`, preview it locally and score one example by pasting it in. The score must match the command line.
- After changing `action.yml`, run its command by hand: `python3 scripts/check_agents.py --min 70 AGENTS.md`.

## Boundaries

- Never add a third-party import to `scripts/check_agents.py`. It must run on a bare Python 3.9+ install and inside Pyodide.
- Never keep a second copy of the linter in `docs/`. The page loads `scripts/check_agents.py` from `main` so the browser score cannot drift from the CLI.
- Do not change rubric weights without updating the rubric list in `SCORECARD.md` and the README in the same commit.
- Do not edit the numbers in `SCORECARD.md` by hand. Rerun the reproduce loop at the bottom of that file and update the pinned commits with them.
- Do not add analytics, tracking scripts or external fonts to `docs/`.
- Never write or edit the version line in an example by hand. Bump `PACK_VERSION` when a template changes and run `python3 scripts/stamp_examples.py`.
- Never hand-edit `docs/leaderboard.json` or `docs/badge/`. They are generated; change the builder and rerun it.
- Every failed check in `scripts/check_agents.py` must carry a fix hint from `FIX`, because the CLI, the page and the leaderboard all show it.
- Repo-match checks in `check_repo` must stay out of the score and must skip anything ambiguous. A false "stale" is worse than a missed one.

## Done means

1. `python3 scripts/check_agents.py AGENTS.md --all --min 80` exits 0.
2. `python3 -m py_compile scripts/check_agents.py` exits 0, and `python3 scripts/stamp_examples.py --check` exits 0.
3. If `docs/` changed, the local preview scores a pasted example the same as the CLI.
4. README examples and commands still match what the code does.
