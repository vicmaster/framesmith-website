# framesmith-website

## What this is

- This repo is the marketing site for framesmith, at framesmith.dev. framesmith itself lives in github.com/vicmaster/framesmith.

## Design

- Design every page with the framesmith MCP tools, and no other design tool, before writing any code for it.
- Don't code a page until its canvas is `READY` and Victor has approved it in the viewer.
- The canvases in `.framesmith/` are the source of truth for the design: make a visual change in the canvas first, then in the code.
- The bar is designers saying wow: flat colours, no gradients, no purple or indigo, no glows.

## Content

- Check every number or claim on the site against the framesmith repo before using it.
- Never name competing design tools in committed files.

## Workflow

- Specs live in `docs/specs/`.
- Never commit to master: work on a branch and open a PR.
- After Victor says a PR is merged, check out master, pull, and delete the branch.
- Write PR descriptions in plain language, about the change only, with no "after merge" steps.
