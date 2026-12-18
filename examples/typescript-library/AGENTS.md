<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: whole repository. This is a published npm package; its public API is what `src/index.ts` exports.

## Project

TypeScript library for typed feature flags, published to npm as `@acme/flags`. Ships ESM and CommonJS builds with type declarations. Node 20+ and modern browsers. Managed with pnpm; built with tsup; tested with Vitest.

## Setup

```bash
corepack enable                 # uses the pnpm version pinned in package.json
pnpm install
```

## Commands

```bash
pnpm lint                       # eslint, must end clean
pnpm typecheck                  # tsc --noEmit
pnpm test                       # vitest run
pnpm vitest run src/evaluate.test.ts -t "falls back to default"
pnpm build                      # tsup into dist/
pnpm attw --pack .              # checks the published types resolve for ESM and CJS
pnpm changeset                  # describe a user-visible change
```

## Layout

- `src/index.ts` the only public entry. Anything not exported here is private.
- `src/core/` evaluation logic, no IO, no globals.
- `src/adapters/` optional integrations (React, Node HTTP). Each is a separate subpath export in `package.json`.
- Tests sit next to code as `*.test.ts`. Type-level tests are `*.test-d.ts`.
- `.changeset/` pending release notes, one file per change.

## Patterns

- `strict: true` in `tsconfig.json`. No `any`; use `unknown` and narrow.
- No default exports. Named exports only, so ESM and CJS consumers see the same names.
- Zero runtime dependencies. Adapters declare their framework as a `peerDependency`.
- Errors thrown to users are `FlagError` with a stable `code` string.

## Testing

- Every exported function has unit tests in its `*.test.ts`; every bug fix starts with a failing test.
- Public types are tested with `expectTypeOf` in `*.test-d.ts`, run by `pnpm test`.
- Tests are deterministic: no real timers, no network. Use `vi.useFakeTimers()`.

## Boundaries

- Never edit `dist/`; it is build output and is not committed.
- Never change or remove a public export without a changeset marked `major`.
- Do not add a runtime dependency. Dev tools go in `devDependencies`.
- Do not bump `version` in `package.json` by hand; changesets does it at release.
- Never use npm or yarn here; they would create a second lockfile next to `pnpm-lock.yaml`.

## Code Review Rules

- Never change or remove a public export without a `major` changeset.
- No `any` in exported types; narrow `unknown` instead, and keep the ESM and CJS type checks passing.
- No runtime dependency is added, and the only lockfile stays `pnpm-lock.yaml`.

## Done means

1. `pnpm lint`, `pnpm typecheck` and `pnpm test` pass.
2. `pnpm build` succeeds and `pnpm attw --pack .` reports no problems.
3. A user-visible change has a changeset from `pnpm changeset`.
4. New public API has a test and a TSDoc comment with an example.
