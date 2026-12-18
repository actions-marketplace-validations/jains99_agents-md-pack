<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: this file applies to the whole repository. Package-level agents files, if any, take precedence for their subtree.

## Project

Next.js 15 web app using the App Router, TypeScript strict mode, Tailwind CSS and pnpm. Content pages are server-rendered; the dashboard is the only authenticated area. The app talks to our own API at `/api`; there is no direct database access from components.

## Setup

```bash
pnpm install
cp .env.example .env.local
pnpm dev
```

The dev server runs on http://localhost:3000. Use Node 22 (see `.nvmrc`).

## Commands

```bash
pnpm lint          # eslint, must be clean
pnpm typecheck     # tsc --noEmit
pnpm test          # vitest, unit and component tests
pnpm test:e2e      # playwright, critical flows only
pnpm build         # next build, catches server/client boundary mistakes
```

Never run `pnpm test:e2e` for a single component change; use `pnpm test` and say which flows you exercised.

## Architecture rules

- Server Components are the default. Add `"use client"` only when the component uses state, effects or browser APIs, and keep the directive on the smallest possible leaf.
- Data for pages is fetched in Server Components or route handlers, never in client components.
- Mutations go through Server Actions in `src/app/**/actions.ts`. Validate input with the same zod schema the API uses.
- Shared UI primitives live in `src/components/ui`. Do not fork them for a one-off page; extend the primitive instead.
- Business logic lives in `src/lib/<domain>/`. Components call it, they do not reimplement it.

## Styling

- Tailwind utilities come from `tailwind.config.ts` tokens. No arbitrary hex values, no inline style objects unless the value is dynamic at runtime.
- Every interactive element needs hover, focus-visible and disabled states.
- Check both light and dark themes before calling a UI task done.

## Testing

- Unit and component tests with Vitest and Testing Library, colocated as `*.test.tsx`.
- New server action or route handler needs a test for the happy path and at least one failure path.
- Playwright covers sign-in, checkout and the dashboard empty state. Do not add new e2e specs without asking.

## Boundaries

- Never edit `src/generated/**`, `pnpm-lock.yaml`, or files under `.next/`.
- Never commit `.env.local` or any file containing a real key.
- Do not add a new dependency for something the platform already does. Ask first for anything over 10 kB gzipped.
- Do not change database schema files in this repo; the schema is owned by the API repo.
- Do not run `pnpm format` over the whole repo; format only touched files to keep diffs reviewable.

## Commits and PRs

- Conventional commits: `feat:`, `fix:`, `chore:`, `docs:`, `refactor:`.
- One logical change per PR. If you touched unrelated files, split the commit.
- PR description: what changed, why, how you verified it.

## Code Review Rules

- Never put a secret in a Client Component or a `NEXT_PUBLIC_` variable; server code reads it from the environment.
- Every server action validates its input with its schema before it calls the database.
- A UI change ships with a Playwright screenshot of the affected route in the pull request.

## Done means

- `pnpm lint`, `pnpm typecheck` and `pnpm test` pass.
- `pnpm build` succeeds when routes or server actions changed.
- For UI changes: a screenshot of the affected screen in both themes, pasted into the PR or saved under `artifacts/` during the run.
- No console errors in the dev server output for the page you changed.
