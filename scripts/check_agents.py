#!/usr/bin/env python3
"""Score an AGENTS.md file on the things an agent can actually act on.

Usage:
    python3 scripts/check_agents.py AGENTS.md
    python3 scripts/check_agents.py examples/*/AGENTS.md
    python3 scripts/check_agents.py --all --min 80

The rubric rewards essentials, not one template: context, real commands,
test instructions, boundaries and a way to verify done. Structure checks are
deliberately loose because good files are written in many shapes.
"""
from __future__ import annotations

import argparse
import fnmatch
import json
import os
import re
import shlex
import sys
from pathlib import Path

# Version of the example templates. scripts/stamp_examples.py writes it into each example's first line.
PACK_VERSION = "2026.12"
STAMP_RE = re.compile(r"<!--\s*agents-md-pack template v(\d{4}\.\d{2})")
STAMP = (f"<!-- agents-md-pack template v{PACK_VERSION}. Score and update it: https://jains99.github.io/agents-md-pack/ "
         "Keep this line to learn about newer versions; it contains no tracking. -->")

HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")
NEVER_RE = re.compile(r"(?i)\b(never|do not|don't|must not|must never)\b")

IDENTITY = ("project", "overview", "about", "repo guidance", "repository guidance",
            "instructions", "introduction", "what this is", "context")
TESTING = ("test", "testing")
VERIFY = ("done", "definition of done", "done means", "success criteria", "acceptance",
          "verify", "verification", "validation", "checks", "checklist")

# Rules an agent cannot act on. Matched case-insensitively outside code fences.
VAGUE = (
    "best practices",
    "clean code",
    "follow standards",
    "be careful",
    "common sense",
    "high quality",
    "good quality",
    "write good",
)


def normalize(text: str) -> str:
    return re.sub(r"[`*_]", "", text).strip().lower()


def headings(lines: list[str]) -> list[tuple[int, int, str]]:
    out = []
    for i, line in enumerate(lines):
        m = HEADING_RE.match(line)
        if m:
            out.append((i, len(m.group(1)), normalize(m.group(2))))
    return out


def fenced_command_lines(lines: list[str]) -> int:
    fenced = False
    count = 0
    for line in lines:
        s = line.strip()
        if s.startswith("```"):
            fenced = not fenced
            continue
        if fenced and s and not s.startswith("#"):
            count += 1
    return count


# How to fix each failed check, in one line an author can act on.
FIX = {
    "identity": "Add a `## Project` section with one or two sentences on what this repo is, its language and its main framework.",
    "commands": "Add a fenced ```bash block with the exact install, build and test commands, one per line.",
    "more_commands": "List at least four commands: install, lint, test, and how to run a single test.",
    "testing": "Add a `## Testing` section naming the test command, where tests live and what must pass before a change is done.",
    "boundaries": "Add at least two hard rules that start with Never or Do not, e.g. never edit generated code, never commit secrets.",
    "verify": "Add a `## Done means` section: a numbered list of checks the agent runs before it calls the task finished.",
    "structure": "Split the file into at least three `##` sections so an agent can find commands, tests and rules quickly.",
    "scope": "Add a line like `Scope: whole repository` or `Scope: packages/api only` so the agent knows where the rules apply.",
    "too_long": "Cut it under 180 lines. Move background prose to docs and link to it; keep commands and rules here.",
    "too_short": "Expand to at least 20 lines: what the project is, the commands, how to test, two hard rules and a done check.",
    "vague": "Replace the phrase with a rule an agent can check, e.g. \"run `pnpm lint` and fix every error\" instead of \"follow best practices\".",
}

Note = tuple[str, str, str]


def score_file(path: Path) -> tuple[int, list[Note]]:
    """Return (score, notes). Each note is (status, message, fix); fix is empty for passing checks."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except OSError as exc:
        return 0, [("fail", f"cannot read file: {exc}", "")]

    heads = headings(lines)
    notes: list[Note] = []
    score = 0

    def add(points: int, ok_msg: str, fail_msg: str, ok: bool, fix: str) -> None:
        nonlocal score
        if ok:
            score += points
            notes.append(("ok", ok_msg, ""))
        else:
            notes.append(("fail", fail_msg, FIX[fix]))

    head_text = " | ".join(h for _, _, h in heads)

    has_identity = any(n in head_text for n in IDENTITY)
    add(15, "states what the project is", "no heading saying what this repo is", has_identity, "identity")

    cmd_count = fenced_command_lines(lines)
    add(15, "fenced block with real commands", "no fenced block with commands", cmd_count >= 2, "commands")
    add(5, f"{cmd_count} command lines listed", "fewer than four commands listed", cmd_count >= 4, "more_commands")

    has_testing = any(n in head_text for n in TESTING) or sum(1 for l in lines if "test" in l.lower()) >= 3
    add(15, "mentions how to test", "no testing instructions", has_testing, "testing")

    boundary_lines = sum(1 for l in lines if NEVER_RE.search(l))
    add(15, f"{boundary_lines} explicit boundary rules", "fewer than two explicit never/do-not rules", boundary_lines >= 2, "boundaries")

    has_verify = any(any(v in n for v in VERIFY) for _, _, n in heads)
    add(15, "has a verification or done check", "no done/verify/validation section", has_verify, "verify")

    h2 = sum(1 for _, level, _ in heads if level == 2)
    add(10, "structured with headings", "fewer than three level-2 headings", h2 >= 3, "structure")

    scope = any(re.match(r"(?i)^scope\s*:", l.strip()) for l in lines) or "scope" in head_text
    add(5, "states its scope", "no scope line or scope heading", scope, "scope")

    total = len(lines)
    if 20 <= total <= 180:
        score += 5
        notes.append(("ok", f"length {total} lines", ""))
    elif total > 220:
        score -= 10
        notes.append(("fail", f"too long: {total} lines (agents will skim or truncate it)", FIX["too_long"]))
    elif total < 20:
        score -= 10
        notes.append(("fail", f"very thin: {total} lines, too little for an agent to act on", FIX["too_short"]))
    else:
        notes.append(("warn", f"long: {total} lines (over 180 misses the length points)", FIX["too_long"]))

    in_fence = False
    vague_hits: list[tuple[int, str]] = []
    for i, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        low = line.lower()
        for phrase in VAGUE:
            if phrase in low:
                vague_hits.append((i, phrase))
                break

    if vague_hits:
        score -= min(20, 5 * len(vague_hits))
        for line_no, phrase in vague_hits[:4]:
            notes.append(("warn", f'vague rule: "{phrase}" (line {line_no})', FIX["vague"]))
    else:
        notes.append(("ok", "no vague filler rules", ""))

    notes.append(review_rules_note(lines))
    return max(0, min(100, score)), notes


def template_note(text: str) -> str | None:
    """One sentence when the file was copied from an older template. Never affects the score."""
    m = STAMP_RE.search("\n".join(text.splitlines()[:5]))
    if m and m.group(1) < PACK_VERSION:
        return (f"copied from agents-md-pack template v{m.group(1)}; v{PACK_VERSION} is out. "
                "See what changed: https://github.com/jains99/agents-md-pack/releases")
    return None


REVIEW_HEADING_RE = re.compile(r"^##\s+code\s+review\s+rules\s*$", re.IGNORECASE)
BULLET_RE = re.compile(r"^\s{0,3}[-*+]\s+\S")


def review_rules_note(lines: list[str]) -> Note:
    """Report whether the optional Code Review Rules section is there. Never changes the score.

    Codex code review reads a `## Code Review Rules` section from the AGENTS.md closest to the
    code under review. Other agents ignore it, so it costs nothing to leave out.
    """
    start = next((i for i, line in enumerate(lines) if REVIEW_HEADING_RE.match(line.strip())), None)
    if start is None:
        return ("note", "no `## Code Review Rules` section (optional; Codex code review reads it)",
                "Only needed if you use Codex code review. Add a `## Code Review Rules` heading to the AGENTS.md closest to the code, with two or three short rules under it.")
    count, fenced = 0, False
    for line in lines[start + 1:]:
        stripped = line.strip()
        if stripped.startswith("```"):
            fenced = not fenced
            continue
        if not fenced and re.match(r"^#{1,2}\s", stripped):
            break
        if not fenced and BULLET_RE.match(line):
            count += 1
    if count >= 2:
        return ("note", f"code review rules: {count} rules under `## Code Review Rules`", "")
    return ("note", "`## Code Review Rules` has fewer than two rules",
            "Codex code review reads this section. Add two or three bullets under `## Code Review Rules` in the AGENTS.md closest to the code they govern.")


# ---------------------------------------------------------------------------
# Repo match: do the commands and paths in the file exist in the repository?
# Reported separately from the score. Every rule here prefers silence to a
# false alarm: anything ambiguous is skipped, not flagged.
# ---------------------------------------------------------------------------

Finding = tuple[int, str, str]  # (line number, message, fix)

SKIP_DIRS = {".git", "node_modules", ".venv", "venv", "__pycache__", "dist", "build", "target", ".next",
             ".turbo", "coverage", "out", ".tox", ".mypy_cache", ".pytest_cache", ".ruff_cache", "vendor"}
# Paths that are normally absent from a checkout: build output, local env, caches.
USUALLY_ABSENT = SKIP_DIRS | {".env", ".env.local", ".env.development", ".env.production", ".DS_Store", "tmp", "logs"}
PATH_EXT = re.compile(r"\.(py|ts|tsx|js|jsx|mjs|cjs|go|rs|rb|java|kt|swift|dart|md|ya?ml|json|toml|sh|sql|css|scss|html|lock|cfg|ini|txt|proto|graphql)$")
INLINE_CODE = re.compile(r"`([^`\n]+)`")
# Example and template names that are not meant to exist: foo.ts, snake_case.py, YYYY-MM-DD-slug.md.
PLACEHOLDER = re.compile(r"(?i)(^|[/_.\-])(some|foo|bar|baz|qux|your|my|example|sample|xxx+|yyyy|mm|dd|nn|hh|slug|hash|todo|"
                         r"specific|feature-?name|component-?name|page-?name|snake_case|camel_?case|kebab-case|pascal_?case|"
                         r"[a-z]*name|description)([/_.\-]|$)")
NEGATION = re.compile(r"(?i)\b(never|don't|do not|not|instead of|avoid|rather than|no longer)\b")
JS_RUNNERS = {"npm", "pnpm", "yarn", "bun"}
# Subcommands that are built into the package manager, not package.json scripts.
JS_BUILTINS = {
    "npm": {"install", "i", "ci", "add", "uninstall", "update", "exec", "init", "publish", "pack", "audit", "outdated",
            "ls", "link", "version", "config", "cache", "dedupe", "prune", "rebuild", "x", "view", "whoami", "login"},
    "pnpm": {"install", "i", "add", "remove", "rm", "update", "up", "exec", "dlx", "create", "init", "publish", "pack",
             "audit", "outdated", "list", "ls", "why", "link", "store", "fetch", "rebuild", "patch", "import", "prune",
             "env", "setup", "deploy", "config", "licenses", "recursive", "-r", "approve-builds"},
    "yarn": {"install", "add", "remove", "up", "upgrade", "dlx", "exec", "create", "init", "workspace", "workspaces",
             "why", "info", "pack", "publish", "link", "set", "config", "cache", "plugin", "constraints", "dedupe"},
    "bun": {"install", "i", "add", "remove", "rm", "update", "x", "create", "init", "link", "pm", "build", "upgrade",
            "publish", "outdated", "test"},
}
LOCKFILES = {"npm": "package-lock.json", "pnpm": "pnpm-lock.yaml", "yarn": "yarn.lock", "bun": "bun.lockb"}
SCOPE_FLAGS = {"--filter", "-F", "-C", "--dir", "--prefix", "--cwd", "--workspace", "-w", "--workspaces", "-r",
               "--recursive", "--project", "-f", "--file", "--directory", "--manifest-path", "--justfile"}


def repo_snapshot(root: Path) -> tuple[set[str], dict[str, str]]:
    """Every file and directory path under root (relative, '/'-separated), plus root files the checks read."""
    paths: set[str] = set()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        rel = os.path.relpath(dirpath, root).replace(os.sep, "/")
        if rel != ".":
            paths.add(rel)
        for f in filenames:
            paths.add(f if rel == "." else f"{rel}/{f}")
    contents = {}
    for name in ("package.json", "Makefile", "makefile", "GNUmakefile", "justfile", "Justfile", ".gitignore"):
        f = root / name
        if f.is_file():
            contents[name] = f.read_text(encoding="utf-8", errors="replace")
    return paths, contents


def _code_lines(lines: list[str]) -> list[tuple[int, str]]:
    """(line number, command) for fenced lines and inline code spans."""
    out, fenced = [], False
    for i, line in enumerate(lines, start=1):
        s = line.strip()
        if s.startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            if s and not s.startswith("#"):
                out.append((i, s))
        else:
            out += [(i, m.strip()) for m in INLINE_CODE.findall(line)]
    return out


def _segments(cmd: str) -> list[list[str]]:
    """Split a shell line into simple commands. Stops at `cd`, since later paths are relative to it."""
    cmd = re.sub(r"\s#.*$", "", cmd).lstrip("$ ").strip()
    out = []
    for part in re.split(r"&&|\|\||;|\|", cmd):
        try:
            toks = shlex.split(part)
        except ValueError:
            return out
        while toks and re.match(r"^[A-Z_][A-Z0-9_]*=", toks[0]):  # FOO=bar cmd
            toks = toks[1:]
        if not toks:
            continue
        if toks[0] in ("cd", "pushd"):
            break
        out.append(toks)
    return out


def _ignored(path: str, gitignore: list[str]) -> bool:
    parts = path.split("/")
    if any(p in USUALLY_ABSENT or "generated" in p.lower() for p in parts) or parts[-1].startswith(".env"):
        return True
    for pat in gitignore:
        p = pat.strip("/")
        if p and (fnmatch.fnmatch(path, p) or any(fnmatch.fnmatch(x, p) for x in parts)):
            return True
    return False


def _path_candidate(tok: str, paths: set[str]) -> str | None:
    """Return a normalised repo path if tok confidently names one, else None."""
    tok = tok.strip().strip("\"'(),:;")
    if (not tok or " " in tok or "://" in tok or tok[0] in "-$~@<>{[/" or any(c in tok for c in "<>{}$%=|")
            or tok.startswith("..") or len(tok) > 200):
        return None
    tok = tok.split("#")[0]  # docs/x.md#section
    tok = re.sub(r"^\./", "", tok)
    tok = re.sub(r"/?\*.*$", "", tok)  # src/generated/** -> src/generated
    tok = re.sub(r":\d+(:\d+)?$", "", tok)  # file.py:12
    tok = tok.split("::")[0]  # tests/test_x.py::test_name
    if not tok or tok in (".", "./") or tok[-1] in "-_." or re.match(r"^\.[A-Za-z0-9]+$", tok):
        return None  # partial names such as tests/test_ or a bare .ts
    base = tok.rstrip("/").rsplit("/", 1)[-1]
    if ("..." in tok or "(" in tok or ")" in tok or PLACEHOLDER.search(tok)
            or (base.startswith(".") and base.count(".") >= 2)  # .test.ts, .d.ts: suffix patterns
            or ("/" not in tok and base.startswith("_"))  # _test.go
            or re.match(r"^[a-z0-9\-]+(\.[a-z0-9\-]+)+\.[a-z]{2,}/", tok)):  # host.example.com/path
        return None
    trailing = tok.endswith("/")
    tok = tok.rstrip("/")
    first = tok.split("/")[0]
    if "/" not in tok and not PATH_EXT.search(tok):
        return None  # a bare word, not a path
    if not (trailing or PATH_EXT.search(tok) or first in paths):
        return None  # owner/repo, origin/main and the like
    if re.match(r"^\d", tok) or tok.count(".") > 3:
        return None  # versions and hostnames
    return tok


def _make_targets(text: str) -> set[str] | None:
    """Targets defined in a Makefile or justfile, or None when includes or pattern rules make it unknowable."""
    if re.search(r"^\s*-?include\s|^\s*import\s|^\s*mod\s|^[^\s#]*%[^\s]*\s*:", text, re.M):
        return None
    targets = set()
    for m in re.finditer(r"^([A-Za-z0-9_.\-/ ]+?)\s*:(?!=)", text, re.M):
        targets.update(m.group(1).split())
    for m in re.finditer(r"^@?([A-Za-z0-9_\-]+)(?:\s+[^:=\n]*)?:(?!=)", text, re.M):  # just recipes with params
        targets.add(m.group(1))
    return targets


def _exists(cand: str, paths: set[str], names: set[str]) -> bool:
    """True if cand is in the repo at the root, or anywhere as a bare file name, or as a path inside some folder.

    Also True when the first folder of cand appears nowhere in the repo: then it is more likely an
    owner/repo name, a path in another project or an example than a stale reference."""
    if cand in paths:
        return True
    if "/" in cand and cand.split("/")[0] not in names:
        return True
    if "/" not in cand:
        return cand in names
    tail = "/" + cand
    return any(p.endswith(tail) for p in paths)


def check_repo(text: str, paths: set[str], contents: dict[str, str]) -> list[Finding]:
    """Commands and paths in an AGENTS.md that do not exist in the repository it sits in."""
    lines = text.splitlines()
    names = {p.rsplit("/", 1)[-1] for p in paths}
    nested_pkg = any(p.endswith("/package.json") for p in paths)
    nested_make = any(p.rsplit("/", 1)[-1] in ("Makefile", "makefile", "GNUmakefile") and "/" in p for p in paths)
    nested_just = any(p.rsplit("/", 1)[-1] in ("justfile", "Justfile") and "/" in p for p in paths)
    gitignore = [l.strip() for l in contents.get(".gitignore", "").splitlines() if l.strip() and not l.startswith("#")]
    findings: list[Finding] = []
    seen: set[str] = set()

    def flag(line: int, key: str, msg: str, fix: str) -> None:
        if key not in seen:
            seen.add(key)
            findings.append((line, msg, fix))

    try:
        scripts = set(json.loads(contents["package.json"]).get("scripts", {})) if "package.json" in contents else None
    except (ValueError, AttributeError):
        scripts = None
    make_text = next((contents[n] for n in ("Makefile", "makefile", "GNUmakefile") if n in contents), None)
    just_text = contents.get("justfile") or contents.get("Justfile")
    make_targets = _make_targets(make_text) if make_text else None
    just_targets = _make_targets(just_text) if just_text else None
    used_pm: dict[str, int] = {}

    for line_no, cmd in _code_lines(lines):
        for toks in _segments(cmd):
            tool, args = toks[0], toks[1:]
            scoped = any(a.split("=")[0] in SCOPE_FLAGS for a in args)
            if tool in JS_RUNNERS and not scoped:
                global_cmd = any(a in ("-g", "--global", "global", "create", "dlx", "x", "exec", "init") for a in args)
                if args and not global_cmd and not NEGATION.search(lines[line_no - 1]):
                    used_pm.setdefault(tool, line_no)
                words = [a for a in args if not a.startswith("-")]
                if words and tool in ("bun", "node") and ("/" in words[0] or PATH_EXT.search(words[0])):
                    cand = _path_candidate(words[0], paths)  # bun scripts/x.ts runs a file
                    if cand and not _exists(cand, paths, names) and not _ignored(cand, gitignore):
                        flag(line_no, f"path:{cand}", f"line {line_no}: runs `{cand}`, which was not found in the repo",
                             f"Fix the path on line {line_no}, or remove the command if the script is gone.")
                    words = []
                if words and not nested_pkg:
                    sub = words[0]
                    # Only `run X` and `npm test` name a script for sure; `pnpm X` may run a binary.
                    script = words[1] if sub in ("run", "run-script") and len(words) > 1 else None
                    if tool == "npm" and sub in ("test", "t", "tst"):
                        script = "test"
                    if script and not re.match(r"^[\w:.\-]+$", script):
                        script = None
                    if script and scripts is not None and script not in scripts and script not in ("start",):
                        flag(line_no, f"script:{script}", f"line {line_no}: `{tool}` runs script `{script}`, but package.json has no such script",
                             f"Add `{script}` to the scripts in package.json, or change line {line_no} to a script that exists.")
                    if script and scripts is None and "package.json" not in paths:
                        flag(line_no, "nopkg", f"line {line_no}: `{tool}` command, but there is no package.json at the repo root",
                             "Point the command at the package that owns it (e.g. with --filter or cd), or remove it.")
            elif tool in ("make", "just") and not scoped:
                targets = make_targets if tool == "make" else just_targets
                src = make_text if tool == "make" else just_text
                nested = nested_make if tool == "make" else nested_just
                wanted = [a for a in args if not a.startswith("-") and "=" not in a]
                if tool == "just":
                    wanted = wanted[:1]  # later words are recipe arguments
                for t in wanted:
                    if not re.match(r"^[A-Za-z][\w.\-]*$", t) or nested:
                        continue
                    if src is None:
                        flag(line_no, f"{tool}:file", f"line {line_no}: `{tool} {t}`, but the repo root has no {'Makefile' if tool == 'make' else 'justfile'}",
                             f"Add the {'Makefile' if tool == 'make' else 'justfile'} or replace the command with the one the project uses.")
                    elif targets is not None and t not in targets:
                        flag(line_no, f"{tool}:{t}", f"line {line_no}: `{tool} {t}`, but no `{t}` target is defined",
                             f"Add a `{t}` target, or change line {line_no} to a target that exists.")
            elif tool in ("python", "python3", "node", "bash", "sh", "ruby", "deno", "bun", "tsx", "ts-node") and args and not scoped:
                arg = next((a for a in args if not a.startswith("-")), None)
                if args[0] in ("-m", "-c", "-e", "-p", "--print", "--eval", "-r", "--require"):
                    arg = None
                cand = _path_candidate(arg, paths) if arg else None
                if cand and not _exists(cand, paths, names) and not _ignored(cand, gitignore):
                    flag(line_no, f"path:{cand}", f"line {line_no}: runs `{cand}`, which was not found in the repo",
                         f"Fix the path on line {line_no}, or remove the command if the script is gone.")
            elif tool.startswith("./") and not scoped:
                cand = _path_candidate(tool, paths)
                if cand and not _exists(cand, paths, names) and not _ignored(cand, gitignore):
                    flag(line_no, f"path:{cand}", f"line {line_no}: runs `{cand}`, which was not found in the repo",
                         f"Fix the path on line {line_no}, or remove the command if the script is gone.")

    # Paths named in prose, e.g. "never edit `src/generated/`".
    fenced = False
    for i, line in enumerate(lines, start=1):
        if line.strip().startswith("```"):
            fenced = not fenced
            continue
        if fenced:
            continue
        for span in INLINE_CODE.findall(line):
            if " " in span.strip() or "/" not in span:
                continue  # bare names in prose are too often files to create or examples
            cand = _path_candidate(span, paths)
            if cand and not _exists(cand, paths, names) and not _ignored(cand, gitignore):
                flag(i, f"path:{cand}", f"line {i}: `{cand}` was not found in the repo",
                     f"Update the path on line {i}, or delete the rule if that code is gone.")

    # Package manager the file names versus the lockfile the repo has.
    present = {pm for pm, lock in LOCKFILES.items() if lock in paths}
    if len(present) == 1:
        actual = next(iter(present))
        for pm, line_no in used_pm.items():
            if pm != actual:
                flag(line_no, f"pm:{pm}", f"line {line_no}: uses `{pm}`, but the repo is locked with {LOCKFILES[actual]} ({actual})",
                     f"Use `{actual}` in the commands, so the agent does not create a second lockfile.")
    if "uv.lock" not in paths and "poetry.lock" in paths and re.search(r"(^|\s)uv (run|sync|add)\b", text):
        flag(0, "pm:uv", "uses `uv`, but the repo is locked with poetry.lock", "Use `poetry run` and `poetry install` in the commands.")
    if "poetry.lock" not in paths and "uv.lock" in paths and re.search(r"(^|\s)poetry (run|install|add)\b", text):
        flag(0, "pm:poetry", "uses `poetry`, but the repo is locked with uv.lock", "Use `uv run` and `uv sync` in the commands.")
    findings.sort(key=lambda f: f[0])
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Score AGENTS.md files.")
    parser.add_argument("paths", nargs="*", help="AGENTS.md files to check")
    parser.add_argument("--all", action="store_true", help="check every examples/*/AGENTS.md")
    parser.add_argument("--min", type=int, default=70, help="minimum passing score (default 70)")
    parser.add_argument("--quiet", action="store_true", help="hide the fix hints under failed checks")
    parser.add_argument("--repo", metavar="DIR", help="also check that commands and paths in the file exist in this repo")
    parser.add_argument("--fail-on-stale", action="store_true", help="exit non-zero when --repo finds stale references")
    args = parser.parse_args()

    paths = [Path(p) for p in args.paths]
    if args.all:
        root = Path(__file__).resolve().parent.parent
        paths.extend(sorted(root.glob("examples/*/AGENTS.md")))
    if not paths:
        parser.error("give at least one path, or use --all")

    snapshot = repo_snapshot(Path(args.repo)) if args.repo else None
    failed = False
    results = []
    for path in paths:
        score, notes = score_file(path)
        stale = check_repo(path.read_text(encoding="utf-8", errors="replace"), *snapshot) if snapshot and path.is_file() else None
        results.append((path, score, notes, stale))
        if score < args.min or (stale and args.fail_on_stale):
            failed = True

    for path, score, notes, stale in results:
        print(f"score {score:3d}/100  {path}")
        for status, msg, fix in notes:
            print(f"  {status:<5} {msg}")
            if fix and not args.quiet:
                print(f"        fix: {fix}")
        note = template_note(path.read_text(encoding="utf-8", errors="replace")) if path.is_file() else None
        if note:
            print(f"  note  {note}")
        if stale is not None:
            print(f"repo match: {'ok, every command and path checked exists' if not stale else f'{len(stale)} reference' + ('s' if len(stale) > 1 else '') + ' not found, worth a check'}")
            for _, msg, fix in stale:
                print(f"  stale {msg}")
                if fix and not args.quiet:
                    print(f"        fix: {fix}")
        print()

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
