<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: repository root. `apps/*` and `packages/*` may have their own AGENTS.md; the nearest file wins.

## Project

TypeScript monorepo managed with pnpm workspaces and Turborepo. Two applications (`apps/web`, `apps/admin`) share packages (`packages/ui`, `packages/config`, `packages/sdk`). Builds are cached by Turborepo; do not bypass the cache.

## Setup

```bash
pnpm install
pnpm build          # prime the turbo cache once
pnpm dev
```

## Commands

```bash
pnpm turbo run lint typecheck --filter=...[HEAD^1]
pnpm turbo run test --filter=web
pnpm turbo run build --filter=@acme/ui
pnpm changeset      # when a package's public API changes
```

Use `--filter` for everything. Running a task across the whole repo without a filter wastes minutes and hides what you changed.

## Dependency direction

- `apps/*` may import `packages/*`. The reverse is forbidden.
- `packages/ui` may not import `packages/sdk` or anything app-specific.
- `packages/config` is dev-tooling only; runtime code must not import it.
- If a change seems to need a new edge between packages, stop and describe the plan before implementing.

## Code conventions

- Shared types live in `packages/sdk/src/types`. Do not redeclare a shared type inside an app.
- UI components take design tokens from `packages/config/tailwind`; no one-off colours in apps.
- Environment variables are read through each app's `env.ts` (validated with zod). Direct `process.env` access outside that file is a review block.
- Imports are absolute within a package (`@/...`), never `../../` beyond one level.

## Testing

- Unit tests colocated, run by the package that owns them.
- A change in `packages/*` requires tests there plus the affected app's tests: `pnpm turbo run test --filter=...[HEAD^1]`.
- Snapshot updates need a one-line justification in the PR.

## Changesets

- Any change to a package's public API needs `pnpm changeset` with a semver bump and a plain-language note.
- Internal-only changes do not need a changeset.

## Boundaries

- Never edit lockfile by hand; run `pnpm install`.
- Never commit `dist/`, `.turbo/` or `node_modules`.
- Do not add a workspace-wide script without asking; it will run in CI for everyone.
- Do not "fix" unrelated type errors that appear during a run; report them instead.

## Code Review Rules

- No app imports another app's source; shared code belongs in a package.
- A change stays inside the target package and its dependents; unrelated type errors are reported, not fixed.
- Lockfile and `dist/` changes come from the package manager and the build, never from hand edits.

## Done means

- `pnpm turbo run lint typecheck test --filter=...[HEAD^1]` passes for everything you touched.
- The affected app builds: `pnpm turbo run build --filter=web`.
- Bundle size check passes for `apps/web` when a client component changed.
- Changeset added when a public API changed.
