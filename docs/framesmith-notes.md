# Notes on framesmith, from designing this site

Found with framesmith 2.9.0 while designing the canvases in `.framesmith/site/`. Each one says what happened, how to see it again, and what we did here instead.

**framesmith 2.10.0 fixes all of them except number 8,** which waits for a second case. The site moved to it on 2026-12-17. What changed here:

- The canvases no longer register their fonts by hand (1) or set tracking their type role already sets (5).
- Each picture's description is in `alt`, not in its node name (10).
- On phones the copy button fills the bar, and the canvases hide the tongs on small screens as the site does (11).
- The team section describes the review file (13).
- The drift test takes the report as it is (18), and the README opens the viewer straight from a clone (17).

The rest needed no change. The colours set by hand (2), the grid (3) and the separate numerals (4) are part of the approved design. `asset:` is how framesmith stores pictures anyway (9), and the headings break where the design wants them to (14).

## Wrong

### 1. The viewer doesn't load the design system's fonts

Screenshots show the right typefaces. The viewer shows a fallback serif, so whoever reviews there sees a different design from the one the agent checked.

1. In a project, run `generate_design_system` from a direction whose faces are not installed on the machine (here: Saira Condensed and Hanken Grotesk).
2. Draw a text node with `fontSize: "$display"` and take a `screenshot`: the face is right.
3. Open the canvas in the viewer: the text is in the browser's default serif. `/canvas/<id>/html` contains no `@font-face` rule.

The screenshot path calls `ensureFontsForRender`; the viewer's render doesn't.

**Here:** `set_fonts` with `families` on every canvas. The viewer then loads them.

### 2. A dark direction gets a light design system around it

1. Roll a direction with a dark ground and a light ink (`#22292C`, `#EFF2EC`).
2. Run `generate_design_system({ projectId, personality: "technical" })`.
3. `$bg-primary` and `$text-primary` are the direction's. `$bg-surface` is white, `$border` is light and `$text-secondary` is a dark grey, which is hard to read on the dark ground.

The result's `semantics` field also reports `bg-primary` as `#FDF5F2`, which is not what was written.

**Here:** we set the surfaces, borders, secondary text, status colours and tints by hand.

### 3. A page section can be taken for a data table

1. Make a section with three horizontal rows of two children each: a heading beside a paragraph, two pictures side by side, a sentence beside a link.
2. Run `canvas_evaluate`: it asks for an empty and a loading state, and blocks.

Nothing in the message says which node it read as a table.

**Here:** one of the rows became a grid.

### 4. Numbered steps are flagged as filler copy

The heading "1. It asks about your product", in a list of five steps, is reported as "stock AI copy (a section-number eyebrow)".

**Here:** the numeral is its own text node.

### 5. `null` doesn't clear a property

`U("id", { letterSpacing: null })` on a text whose size role sets its own tracking should fall back to the role. It renders with default tracking instead.

**Here:** we wrote the value on the node.

### 6. The standalone viewer says the project has no design direction

1. Bind a repo, roll a direction for its project and design a canvas until `canvas_evaluate` says `READY` with the direction review passed.
2. Open the canvas in the standalone viewer (`npx -p framesmith framesmith-viewer`).
3. The Quality tab shows 99 instead of 100, with "Cliché · no-direction: This canvas's project has no design direction".

The direction is in the repo's `.framesmith/directions.json`. The viewer's score is documented as the same one the agent sees.

**Here:** nothing to work around. Ignore that line in the viewer.

### 7. The vision critique only sees the first screen of a long page

1. Design a page taller than its artboard (the home page here is 7,126 px tall on a 1440×900 artboard).
2. Run `canvas_evaluate` with `mode: "llm"`.
3. The critique scores the page but mentions nothing below 900 px. `renderForCritique` captures the artboard, not the full page, and neither the result nor the docs say so.

**Here:** we made temporary copies holding one to three sections each, with the artboard as tall as their content, ran the critique on those and deleted them.

## Missing

### 8. The direction review asks every page about the home page

`firstScreen` describes one screen, and the review asks whether each canvas in the project shows it. A 404 page that follows the direction can only pass by pretending to show the home page's hero.

**Here:** the 404 is a state variant of Home, which inherits Home's review. We reviewed it separately on the three questions that do apply.

### 9. No way to place a picture from disk

An image node takes a URL or a data URI. A local file has to travel through the agent as base64, which is too large for a real picture.

**Here:** we put the files in `.framesmith/assets/`, named by the start of their SHA-256 like framesmith's own, and wrote `asset:<file>` as the `src`. It renders only after the canvas is reloaded from disk.

### 10. Images can't carry alternative text

There is no `alt` on an image node and the rendered `<img>` has none, so the design can't specify it and nothing checks for it.

**Here:** each image node's name holds its alternative text.

### 11. No difference between screen sizes beyond stacking and wrapping

A node can't be hidden, resized or restyled at one breakpoint. The copy button can't fill the width on phones, for example.

**Here:** decorations sit in a clipped frame, so they fall outside it on narrow screens.

### 12. `project_set_design_system` can't set tracking or remove the dark theme

Its typography takes size, family, weight and line height, and replaces the whole role, so setting a size drops the generated `letterSpacing`. A site with one theme also can't drop the generated `dark` layer, which keeps being checked for contrast.

**Here:** we edited `.framesmith/workspace.json` by hand.

### 13. Reviews stay on one machine

The viewer answers only on the machine it runs on, so a developer can't send a product person a link. The site's team section has to say so.

## Confusing

### 14. Stress reports a heading as cut off when it isn't

A frame with a `minHeight` that exactly fits two lines of a condensed face is reported as clipped by 6 px when the text grows. The glyphs reach past their line box, but nothing is cut.

**Here:** we removed the `minHeight`.

### 15. The score and the verdict can disagree

The home page scored 100 with a clean stress run while a blind review of the same page failed two of the four direction questions. The directive does say `NOT READY`, but the score is what you see first.

### 16. The token check counts words that can't be tokens

`canvas_evaluate` warns when under 30% of values use tokens. It counts every string value, so `layout: "vertical"`, `position: "absolute"` and an image's `src` count as values that should be tokens, while `padding: ["$space-md", "$space-lg"]` doesn't count at all. On a small canvas with a few pictures, a correct design gets a blocking warning.

**Here:** we removed optional layout properties from the share image until it passed. The design itself didn't change.

### 17. The viewer doesn't show the repo you start it in

Clone a repo that has a `.framesmith/` folder, go into it and run `npx -p framesmith framesmith-viewer`. The canvases aren't there: the viewer lists only repos already in `~/.framesmith/registry.json`, and starting it inside a repo doesn't add one. Starting the MCP server in the same folder does, and then the viewer shows them.

**Here:** the README tells people to start their coding agent in the clone first.

### 18. The drift check misses text that is on the page

`check-drift` reported six sentences missing from the built home page. All six are there. The importer joins two paragraphs of the same style that sit next to each other, and splits text at a `<br>` or at a link inside a sentence, and the check then compares whole strings. To reproduce: put `<p>One.</p><p>Two.</p>` with the same style on a page, draw the same two texts on a canvas, and run the check.

**Here:** `tests/drift.spec.ts` runs the check, then looks for each "missing" sentence in the page's own text. It fails only when the sentence really isn't there.
