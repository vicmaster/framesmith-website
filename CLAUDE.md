# framesmith-website

## What this is

- This repo is the marketing site for framesmith, at framesmith.dev. framesmith itself lives in github.com/vicmaster/framesmith.

## Stack

- Astro and plain CSS, built to static files. Cloudflare Workers serves them with no Worker script.
- `src/styles/tokens.css` is generated from `.framesmith/workspace.json`. Never edit it: change the value in the design system, then run `npm run tokens`.
- Pictures come straight from `.framesmith/assets/`, named in `src/pictures.ts`.
- `public/share.png` is the Share image canvas, exported at 1200×630. Export it again when that canvas changes.
- No inline styles or scripts: `public/_headers` blocks them.

## Commands

- `npm run dev`: the site on your machine.
- `npm run check`: types, and that `tokens.css` matches the canvases.
- `npm run check:approvals`: every canvas is still the version Victor approved.
- `npm test`: builds the site and tests it in Cloudflare's local runtime.

## Design

- Design every page with the framesmith MCP tools, and no other design tool, before writing any code for it.
- Don't code a page until its canvas is `READY` and Victor has approved it in the viewer.
- The canvases in `.framesmith/` are the source of truth for the design: make a visual change in the canvas first, then in the code.
- The bar is designers saying wow: flat colours, no gradients, no purple or indigo, no glows.

## Content

- Check every number or claim on the site against the framesmith repo before using it.
- Never name competing design tools in committed files.

## Workflow

- Write everything as if the repo were public: no secrets, private paths or email addresses in files, commits, PRs or comments.
- Specs live in `docs/specs/`.
- Never commit to master: work on a branch and open a PR.
- After Victor says a PR is merged, check out master, pull, and delete the branch.
- Write PR descriptions in plain language, about the change only, with no "after merge" steps.
