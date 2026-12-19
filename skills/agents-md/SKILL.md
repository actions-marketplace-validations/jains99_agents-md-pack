---
name: agents-md
description: Write, score and fix an AGENTS.md agent-instructions file. Use when the user asks to create, improve, audit or lint an AGENTS.md (or agent instructions for Claude Code, Codex, Cursor, Copilot or Gemini CLI), pastes an AGENTS.md for scoring, or when a repo has no AGENTS.md and an agent keeps guessing its commands.
license: MIT
---

# AGENTS.md: write it, score it, fix it

Produce an `AGENTS.md` that a coding agent can act on without guessing, then prove it with the bundled linter. Target: score 90 or more, and no "not found" findings you cannot explain. Everything you need is inside this plugin folder; do not download code or templates at run time.

## If there is no repository (chat only)

Ask the user to paste the AGENTS.md text or upload the file. Save it as `AGENTS.md` in the working directory if you can, then score it (step 3). If you cannot run Python, apply the same checks by hand: scope line, real fenced commands, how to test, at least two explicit boundaries, a done/verification section, structure, and 50–150 lines. Print the score, name the weakest section, and give the exact lines to add. Offer to write a fresh file from their stack if they have none.

## 1. Read the repo before writing anything

Collect facts, not guesses. Every command you write must come from a file in this repo.

- Stack and package manager: look for the files in [references/stacks.md](references/stacks.md) and the lockfile (`pnpm-lock.yaml`, `package-lock.json`, `yarn.lock`, `bun.lockb`, `uv.lock`, `poetry.lock`).
- Real commands: `scripts` in `package.json`, targets in `Makefile` or `justfile`, `[tool.*]` and `[project.scripts]` in `pyproject.toml`, the steps in `.github/workflows/*.yml`. CI is the most reliable source of the test and lint commands.
- Layout: top-level folders, where tests live, generated code, vendored code.
- Existing guidance: `CLAUDE.md`, `.cursorrules`, `.github/copilot-instructions.md`, `CONTRIBUTING.md`. Merge what is true into AGENTS.md instead of contradicting it.

If an `AGENTS.md` already exists, score it first (step 3) and improve it in place. Keep the author's rules; fix structure and fill gaps.

## 2. Write it from the closest stack pattern

Use [references/stacks.md](references/stacks.md) to pick the pattern for the detected stack, then write the file yourself from the facts in step 1. Never keep a placeholder. Sections, in order:

1. `Scope:` line, then `## Project`: what the repo is, language, framework, in two sentences.
2. `## Setup` and `## Commands`: fenced `bash` blocks with install, dev, lint, typecheck, test and how to run one test.
3. `## Layout` and `## Patterns`: where things live and the conventions that matter.
4. `## Testing`: where tests live, what must pass, how to add one.
5. `## Boundaries`: at least two rules that start with "Never" or "Do not" (generated code, secrets, migrations, vendored folders).
6. `## Done means`: checks the agent runs before it says it is finished.

Keep it between 50 and 120 lines. Write rules an agent can check ("run `pnpm lint` and fix every error"), not wishes ("write clean code").

## 3. Score it with the bundled linter

The checker ships inside this plugin at `scripts/check_agents.py` relative to the plugin root. Run it from there; in Claude Code the plugin root is `${CLAUDE_PLUGIN_ROOT}`:

```bash
python3 ${CLAUDE_PLUGIN_ROOT}/scripts/check_agents.py AGENTS.md --repo .
```

If that variable is not set in your environment, locate `check_agents.py` inside the installed plugin folder and run it by path. If only the skill was installed and the script is not there, apply the checks listed under "If there is no repository" by hand, check each command and path against the repo yourself, and tell the user the score is an estimate. The linter needs only Python 3.9+. It prints a score out of 100, one line per check, a `fix:` line under every failed check, and a "repo match" section listing commands and paths in the file that were not found in the repo. It reads local files only and sends nothing anywhere.

## 4. Fix until it passes

- Apply each `fix:` line, then rerun step 3.
- For each "not found" finding: correct the command or path if it is wrong; leave it if it names a file the agent is meant to create, and say so to the user.
- Stop when the score is 90 or more and every remaining finding is explained. Do not pad the file to raise the score.

## 5. Report back

Tell the user, in a few lines: the final score, the weakest section, any checks still failing and why, and the commands you could not confirm from the repo (ask about those rather than inventing them).

More examples, a browser scorer and a leaderboard: https://github.com/jains99/agents-md-pack
