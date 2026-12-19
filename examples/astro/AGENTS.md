<!-- agents-md-pack template v2026.12. Score and update it: https://jains99.github.io/agents-md-pack/ Keep this line to learn about newer versions; it contains no tracking. -->
# AGENTS.md

Scope: this file applies to the whole repository. Package-level agents files, if any, take precedence for their subtree.

## Project

Astro site with TypeScript strict mode and content collections for blog posts and docs. Pages are static by default; only the search page and the newsletter form ship interactive islands. Content lives in Markdown and MDX under `src/content/`; there is no database.

## Setup

```bash
npm install
cp .env.example .env
npm run dev
```

The dev server runs on http://localhost:4321. Use Node 22 (see `.nvmrc`).

## Commands

```bash
npm run dev          # astro dev, local server with hot reload
npx astro check      # type-check .astro files and content schemas
npm run build        # astro build, writes the static site to dist/
npm run preview      # serve the production build locally
npx playwright test  # end-to-end tests against the preview server
```

Run `npx astro check` after touching a content schema; `npm run build` alone does not type-check frontmatter.

## Layout

- `src/pages/` holds routes; file names are URLs, so renaming a page changes a public link.
- `src/layouts/` holds page shells; `src/components/` holds reusable `.astro` components and framework islands.
- `src/content/config.ts` defines every collection schema with zod; entries live in `src/content/<collection>/`.
- `public/` is copied to the site root untouched; processed images belong in `src/assets/`.

## Patterns

- Ship zero JavaScript by default. Add a `client:*` directive only where a component needs state or browser APIs, and prefer `client:visible` over `client:load`.
- Fetch content with `getCollection()` in page frontmatter, never from a client island.
- Validate every frontmatter field in the collection schema; do not read untyped `Astro.props` data.
- Use the `<Image>` component from `astro:assets` for local images so widths and formats are generated at build time.
- Keep shared formatting helpers in `src/lib/`; components render, they do not format dates or slugs inline.

## Testing

- Playwright specs live in `tests/` and run against `npm run preview`, not the dev server.
- A new route needs a spec that loads it and checks the title and one heading.
- A schema change needs one valid entry and one entry the build rejects.
- Check keyboard navigation on any new island before calling it done.

## Boundaries

- Never edit `dist/`, `.astro/`, or `package-lock.json` by hand; they are generated.
- Never commit `.env` or any file containing a real key; only `PUBLIC_`-prefixed variables reach the browser.
- Content schema changes need a migration note in the PR listing every entry that had to change.
- Do not add a framework integration (React, Vue, Svelte) for a single component; ask first.
- Do not rename or delete a published slug without adding a redirect in `astro.config.mjs`.

## Code Review Rules

- A new `client:*` directive needs a sentence in the PR saying why the island must hydrate.
- Frontmatter fields are only read through the typed collection schema, never cast with `as any`.
- A content or layout change ships with a screenshot of the affected page in the pull request.

## Done means

- `npx astro check` and `npm run build` pass with no warnings about missing content fields.
- `npx playwright test` passes for the routes you touched.
- The built page ships no JavaScript bundle unless the change added an island on purpose.
- No console errors on the preview server for the pages you changed.
