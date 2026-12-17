# framesmith-website

The marketing site for [framesmith](https://github.com/vicmaster/framesmith), at [framesmith.dev](https://framesmith.dev). It is designed in framesmith, and the canvases are in this repo.

## Open the canvases

1. Clone this repo and go into it.
2. Run `npx -p framesmith framesmith-viewer`.

Open the address it prints to see the designs in your browser. The canvas files are in [`.framesmith/site/`](.framesmith/site/).

## Work on the site

You need the Node version in [`.nvmrc`](.nvmrc).

```bash
npm ci
npm run dev
```

| Command | What it does |
|---|---|
| `npm run check` | Checks types, and that the colours, type and spacing match the canvases |
| `npm run check:approvals` | Checks that every canvas is still the approved version |
| `npm test` | Builds the site and tests it in a browser. Run `npx playwright install chromium` once first |
| `npm run metrics` | Prints last week's row for [`docs/metrics.md`](docs/metrics.md) |
| `npm run tokens` | Rewrites `src/styles/tokens.css` after the design system changes |

A visual change starts in the canvas, then goes into the code. The spec is in [`docs/specs/SITE-SPEC.md`](docs/specs/SITE-SPEC.md).

## Licence

The code and the canvases are under the [MIT licence](LICENSE). The framesmith name and logo are not included.

The fonts, Saira Condensed and Hanken Grotesk, are under the SIL Open Font License. Their licences are next to the files, in [`src/assets/fonts/`](src/assets/fonts/).
