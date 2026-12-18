# AGENTS.md scorecard: the Interoperable Context signatories

On 7 December 2026, OpenAI, Microsoft, NVIDIA and Notion published [interoperable-context.org](https://interoperable-context.org), which names **AGENTS.md** alongside MCP, Agent Skills and Agent Plugins as the standards they commit to adopting.

This page scores the `AGENTS.md` file in each company's flagship open-source repository with [`scripts/check_agents.py`](scripts/check_agents.py), pinned to the commits below.

| Repository | Lines | Score | What the file gives an agent |
|---|---:|---:|---|
| [microsoft/vscode](https://github.com/microsoft/vscode/blob/main/AGENTS.md) | 7 | **5** | Six lines pointing at `.github/copilot-instructions.md`. No commands, tests, boundaries or done criteria inside AGENTS.md itself. |
| [openai/openai-python](https://github.com/openai/openai-python/blob/main/AGENTS.md) | 59 | **95** | Ten copyable commands, a validation section, security requirements. Missing only an explicit scope line. |
| [openai/openai-agents-python](https://github.com/openai/openai-agents-python/blob/main/AGENTS.md) | 106 | **80** | Strong on review rules and boundaries (13 never/do-not lines). Commands appear in prose rather than a fenced block. |
| [NVIDIA/NeMo](https://github.com/NVIDIA/NeMo/blob/main/AGENTS.md) | 183 | **90** | 18 command lines, 12 boundary rules, test and CI instructions. No scope line, and long. |
| [makenotion/notion-sdk-js](https://github.com/makenotion/notion-sdk-js/blob/main/AGENTS.md) | 51 | **75** | Clear source-file map and generated-code warnings. No command block, no scope line. |

Snapshot: 8 December 2026.

| Repository | Commit | Repo stars |
|---|---|---:|
| microsoft/vscode | `abe19db` | 195,786 |
| openai/openai-python | `44b1555` | 32,322 |
| openai/openai-agents-python | `27c75c5` | 31,093 |
| NVIDIA/NeMo | `04349a9` | 18,825 |
| makenotion/notion-sdk-js | `ed3fbcb` | 5,691 |

## What the score means

The rubric awards points for the things a coding agent can act on without guessing:

- **States what the project is** (15): a heading that tells the agent what it is working in.
- **Fenced block with real commands** (15), plus 5 for four or more commands. Copyable beats prose.
- **Mentions how to test** (15): the command or the test layout.
- **Explicit boundaries** (15): at least two never/do-not rules, for generated files, secrets, owned folders.
- **Verification or done section** (15): how the agent knows it finished.
- **Structure** (10): at least three level-2 headings.
- **Scope** (5): a scope line or heading.
- **Length** (bonus or penalty): under 20 lines is too thin, over 220 is too long.
- **Vague rules** (penalty): "follow best practices" and friends cost points because an agent cannot act on them.

## Caveats, stated plainly

- Not scored: a `## Code Review Rules` section is reported separately because only Codex code review reads it. Every example template in this repo carries one.
- For the 200 most-starred repos with an AGENTS.md, updated weekly, see the [leaderboard](https://jains99.github.io/agents-md-pack/leaderboard.html). This page stays a pinned snapshot of the five signatory repos.
- Some files do a different job on purpose, such as telling agents a project does not accept AI contributions, or pointing to other docs. They can score low and still be the right file for that project.

- The rubric was written from the templates in this repository, so those examples score 100 by construction. Read the numbers as "how much an agent can act on from this file alone", not as the quality of each team's documentation.
- Delegating to `.github/copilot-instructions.md` is a legitimate choice for VS Code. The cost is that an agent which only reads AGENTS.md starts with nothing.
- Third-party files change. These scores are a snapshot of the pinned commits above and will drift.
- One file per company. Their other repositories may be better; this is a sample, not a verdict on the company.

## Reproduce it

```bash
git clone https://github.com/jains99/agents-md-pack
cd agents-md-pack
for repo in microsoft/vscode openai/openai-python openai/openai-agents-python NVIDIA/NeMo makenotion/notion-sdk-js; do
  curl -sL "https://raw.githubusercontent.com/$repo/HEAD/AGENTS.md" -o "/tmp/$(echo $repo | tr '/' '-').md"
  python3 scripts/check_agents.py "/tmp/$(echo $repo | tr '/' '-').md"
done
```

Scores below the default threshold of 70 exit non-zero, so the same command works as a CI gate for your own repository.
