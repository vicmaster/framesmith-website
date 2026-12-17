# Site spec: framesmith.dev

> Spec-driven breakdown: **Specify → Clarify → Plan → Tasks → Analyze**.
> This is a planning artifact, not code.
> Sources:
> 1. The framesmith repo at commit a362f10 (version 2.9.0): README.md, docs/GALLERY.md, docs/INSTALL.md, docs/VIEWER.md, docs/REFERENCE.md.
> 2. Victor's answers to the product questions, 2026-12-15.
> 3. Cloudflare's and Umami's documentation, read 2026-12-15.
> 4. npm's daily download counts and release dates for `framesmith`, through 2026-12-14.

---

## 1. SPECIFY

### Problem

framesmith is easy to install now, but the only place that explains it is a GitHub README. A developer who hears about it lands on a repository page, between a file list and a badge row, and has to read to find out what it does and whether the results are any good. There is no page whose job is to get them to run one command.

### Who it is for

1. **Developers who build with coding agents** (Claude Code, Codex, Cursor and others). They install framesmith, so the headline, the command and the first screen are for them.
2. **The product people they work with**, who review the design in the browser and comment before code is written. They get one section.

It is not aimed at designers looking for a drawing tool. The page says clearly that the agent designs and people review.

### What a visitor must do

Copy and run `npx framesmith install`.

Second, and smaller on the page: the one-click buttons for Cursor and VS Code, and the GitHub link for people who want to check the code first. There is no sign-up, newsletter or demo booking.

### Goals

- A developer knows what framesmith does and has the install command copied without scrolling.
- The page proves the claim with real screens made in framesmith, including the page itself.
- Every number and claim on the page can be traced to the framesmith repo.
- A designer who sees it says wow.

### User stories

- **US1:** I use Claude Code. I open framesmith.dev, read one line, copy the command, and know what to ask my agent after the restart.
- **US2:** I use Cursor. I click "Add to Cursor" and it's set up.
- **US3:** I don't trust screenshots. I follow the link to this page's own canvas and to the code on GitHub.
- **US4:** I'm a product manager. A developer sent me the link, and in one section I see what I would do: look at the design, click on it, comment.
- **US5:** I followed an old link. The 404 page tells me so and takes me home.
- **US6:** I block trackers. Everything on the page still works.

### Pages

Two pages at launch: the home page and a 404.

**Home, in this order.** The copy below is the real copy. The design may break lines differently, but a wording change is made here first.

#### 1. First screen

| Element | Copy |
|---|---|
| Headline | See the design before your agent writes the code. |
| Supporting line | framesmith gives your coding agent a canvas, a design direction and a quality bar. The agent designs the screen, you review it in your browser, and the code comes after you approve. |
| Command, with a copy button | `npx framesmith install` |
| Copy button | Copy / Copied / Press Ctrl+C (Press ⌘C on a Mac) |
| What happens next | Restart your client, then ask: |
| First prompt | Use framesmith to design the home screen of my app. |
| Smaller links | Add to Cursor · Add to VS Code · Read the code on GitHub |
| Note | Free and open source. No sign-up, no tracking cookies. |
| The design | Tandem's home screen, captioned "Tandem, a shared grocery list. Designed by an agent in framesmith." |

Top navigation: the framesmith mark and name, then How it works, Screens, For teams, and GitHub.

#### 2. The problem

- **Heading:** Agents write UI fast. It tends to look the same.
- **Body:** We asked one model for landing pages, with no design tool. Six of eight came back with cream paper and a serif headline. And you only see it once the code exists, when the design is already a pull request.

#### 3. How it works

**Heading:** Five steps before any code

1. **It asks about your product.** Who it is for and what the screen must do. It doesn't ask you to pick colours.
2. **It rolls a direction.** Five to seven ideas, each from an object or material in your product's world. framesmith picks one by seed, and you can choose another.
3. **It starts from a tested pattern.** 11 web pages, 6 phone screens and 6 desktop-app screens, each scoring above 95 on framesmith's own checks.
4. **It passes the quality gate.** Contrast, spacing, empty and loading states, long text, and the signs of machine-made UI. The agent fixes what fails before it shows you anything.
5. **You approve it.** Open the design in your browser, click what you'd change and leave a comment. The code starts when you say yes.

#### 4. Proof

- **Heading:** Three briefs, three different worlds
- **Intro:** An agent built each of these on its own, from a brief of about 200 words. The products are test briefs, not real companies.

| Screen | Caption |
|---|---|
| Cadence | **Cadence, a podcast editor.** Direction: the acoustic foam of a home recording closet. Everything is quiet except the voice. |
| Marrow | **Marrow, a coffee roaster's shop.** Direction: the jute sack green coffee ships in. The product page is a stencilled origin label. |
| Tandem | **Tandem, a shared grocery list.** Direction: the red hand basket. It fills as you pick things up, and its empty and loading states are designed too. |

- **Link:** See how each one was made (docs/GALLERY.md on GitHub)
- **This page:** This page was designed in framesmith. See its canvas. (the canvas file in this repo on GitHub)

#### 5. For your team

- **Heading:** Review the screen, not the pull request
- **Body:** Product people can say what's wrong while it is still a design. The developer sends you one file, and you open it in your browser. There is nothing to install and no account to make. Click the part you mean, write what you'd change and send your comments back. The agent gets each one on the part you clicked, and fixes it.
- **Picture:** the viewer with a comment pinned to a button.

#### 6. Why trust it

**Heading:** Nothing to lock you in

- **Open source.** MIT licensed. Read every line on GitHub.
- **Your designs can live in your repo.** Each one is a JSON file next to your code, and it shows up in your diffs.
- **Works with your client.** Claude Code, Codex, Cursor, Windsurf, VS Code, Claude Desktop, Gemini CLI, Zed, and any other client that runs MCP servers.

#### 7. Install again

- **Heading:** Design the next screen first
- The command with its copy button, then the same "Restart your client, then ask:" prompt.
- Add to Cursor · Add to VS Code
- **Note:** Needs Node 22.12 or newer. It backs up your config files and changes only its own entry.
- **Link:** Every other way to install (docs/INSTALL.md on GitHub)

#### Footer

GitHub · npm · Docs · Watch releases · Licence. Then: "No tracking cookies. No sign-up."

**404.** Heading: "There's no page here." Body: "The link may be old, or the address has a typo." Button: "Go to the home page". Link: "Read the docs on GitHub".

### Where each claim comes from

| Claim on the page | Source in the framesmith repo |
|---|---|
| `npx framesmith install`, the first prompt, "restart your client" | README.md, Install and The first thing to ask |
| Asks about the product, not colours | README.md, step 1 |
| Five to seven directions, picked by seed, you can choose another | docs/REFERENCE.md, `design_direction` |
| 11 web, 6 phone and 6 desktop-app patterns, each above 95 | README.md; `test/unit/test-patterns.ts` fails any pattern at 95 or below |
| What the quality gate checks | README.md, What you get; docs/REFERENCE.md, `canvas_evaluate` and `canvas_stress` |
| Six of eight runs, cream paper and a serif headline | docs/GALLERY.md, the three directions (eight runs of one model across three briefs) |
| About 200 words, unattended, and the three directions | docs/GALLERY.md, Built from a direction |
| One file to review, nothing to install, comments come back to the agent on the part you clicked | docs/VIEWER.md, Someone else's review; docs/REFERENCE.md, `share_review` / `import_feedback` (2.10.0) |
| Designs as JSON in your repo | docs/REFERENCE.md, `canvas_bind` |
| The client list | docs/INSTALL.md, What it sets up |
| Node 22.12, config backup, only its own entry | docs/INSTALL.md |
| MIT | LICENSE |

Install times are measured on one Mac, so they stay off the page.

### Functional requirements

**Design**

| # | Requirement | Check |
|---|---|---|
| FR-D1 | One design direction for the whole site, rolled with `design_direction` from 5 to 7 candidates and chosen by Victor. The design system comes from it. | The record in `.framesmith/directions.json`. |
| FR-D2 | Two canvases, Home and the share image (1200×630), and three state variants of Home: command copied, copy failed, and the 404. The 404 is a variant because framesmith's direction review asks every page whether it shows the home page's first screen. | `canvas_list`. |
| FR-D3 | Every canvas is `READY` in detailed mode, with its direction review passed on evidence and a full clean stress run. | `canvas_evaluate`, `canvas_stress`. |
| FR-D4 | Flat colours. No gradients, no purple or indigo, no glows. One theme, set by the direction's ground colour. | Review; `canvas_evaluate`. |
| FR-D5 | At 390×844 the first screen shows the headline, the command and its copy button without scrolling. At 1440×900 it also shows the design. | `screenshot_responsive`. |
| FR-D6 | The framesmith mark keeps its shape and its own colours (#171411, #F4EEE6, #FF5B22) in the header and as the favicon. | Review. |
| FR-D7 | When Victor approves a canvas, its `versionHash` goes in `docs/approvals.json` with the date. | `npx framesmith verify` in CI. |

**The built page**

| # | Requirement | Check |
|---|---|---|
| FR-B1 | Fully static. Colours, type, spacing and radius come from the canvases' design system through a generated file, never typed by hand. | Build; CI fails if the generated file is out of date. |
| FR-B2 | The copy button copies exactly `npx framesmith install`, says "Copied", and goes back after two seconds. If the browser refuses, it selects the command and says which keys to press. Screen readers hear both. | Browser test, allowed and refused. |
| FR-B3 | With JavaScript off, the command is selectable text and every link works. | Browser test. |
| FR-B4 | The Cursor and VS Code buttons use the same URLs as framesmith's README. | Test: each URL decodes to `npx -y framesmith`. |
| FR-B5 | Fonts and images are served from framesmith.dev. The only third-party request is the analytics script. | Browser test on the request list. |
| FR-B6 | The page sets no cookies. | Browser test before launch; checked again on the live site. |
| FR-B7 | WCAG 2.2 AA: keyboard order, visible focus, alt text on every screen, 24 px targets (44 px on phones), reduced motion respected. | Automated accessibility test plus a keyboard pass. |
| FR-B8 | On a mobile Lighthouse run, performance, accessibility and best practices score 95 or more. SEO is checked on the live site, because previews block indexing. | Lighthouse, in the PR. |
| FR-B9 | Title, description, canonical URL, share image, favicon, `sitemap.xml` and `robots.txt`. | Build test. |
| FR-B10 | The built page matches its canvas. | `npx framesmith check-drift` in CI, and `canvas_check_drift` on the live site. |

**Analytics**

| # | Requirement | Check |
|---|---|---|
| FR-A1 | Umami Cloud, free plan. It counts visits, referrers and these events: `copy-install` (with `location` set to `first-screen` or `end`), `cursor-button`, `vscode-button`, `github-link`. | The events appear in Umami from a test on the live site. |
| FR-A2 | Nothing sent identifies a person. Search parameters are left out of the page address. | Review of the requests. |
| FR-A3 | The script loads deferred. The page calls it through one function that does nothing when the script is missing, and the copy happens before the event is sent. | Browser test with the script blocked: copying and every link still work. |
| FR-A4 | Each location sends `copy-install` at most once per page load, so a double click doesn't count twice. | Browser test. |
| FR-A5 | Only framesmith.dev is counted, never previews or local builds. | Umami's `data-domains` setting; a check that a preview sends nothing. |

**Repo and release**

| # | Requirement | Check |
|---|---|---|
| FR-R1 | CI runs on every PR and on master: type check, build, the browser tests, internal links and anchors, the approval hashes and the drift check. It needs no secrets. | The workflow. |
| FR-R2 | Merging to master publishes. Every PR gets a preview link. | Cloudflare's comment on the PR. |
| FR-R3 | Until launch the site exists only on workers.dev addresses, and every one sends `X-Robots-Tag: noindex`. | `curl -I` on a preview and on the master build. |
| FR-R4 | Everything is written as if the repo were public: no secrets, private paths or email addresses in files, commit messages, PRs or comments. | The launch audit. |
| FR-R5 | `LICENSE` is MIT for the code and the canvases. The README says the framesmith name and logo are not included, and lists the fonts' own licences. | Review. |
| FR-R6 | The README explains how to open the page's canvas in framesmith. | Followed from a clean clone before launch. |

### How we know it works

**npm downloads, quiet weeks only.** A quiet week is seven days in a row with no release in them or in the two days before. Release weeks are recorded but never judged.

The baseline is about 126 a week, with a range of 59 to 177. A recount on 2026-12-15, from 2.3.0 (2026-10-23) on, gives the same range. The average is 119 over seven-day windows and 125 over single quiet days, which is close enough to leave the targets alone.

Eight weeks after launch:

| Average of the quiet weeks since launch | Verdict |
|---|---|
| 400 or more | Working well |
| 250 to 399 | Working |
| 180 to 249 | Not proven. Keep measuring for four more weeks. |
| Under 180 | Not working: still about the old range |

The verdict needs at least two quiet weeks that don't overlap. If releases leave fewer, it waits until there are two.

**On the page.** The copy rate is copies of the command, from either place, divided by visits. It is judged only after 500 visits.

| Copy rate | What to do |
|---|---|
| 5% or more | The page does its job. If visits are low, the problem is reach: promote it, don't redesign it. |
| 2% to 5% | Not proven. Keep measuring. |
| Under 2% | The first screen isn't doing its job. Redesign that first. |

All of these targets are judgement. They are reviewed after four weeks of real data.

**The record.** `docs/metrics.md` gets one row a week: visits, copies from each place, Cursor and VS Code clicks, GitHub clicks, npm downloads, whether the week was quiet, and a note on anything else that happened, such as a post or a listing. Umami's free plan keeps six months, so this file is the history.

### Non-goals

- **A docs section, blog, changelog, pricing or about page.** The docs, the reference and the releases already live on GitHub.
- **Forms, accounts, email sign-up, cookies or a cookie banner.**
- **A gallery page.** docs/GALLERY.md has the rest of the screens.
- **A live demo in the browser.** framesmith runs on the visitor's machine. A hosted version is a different product.
- **A second theme or a second language.**
- **Changes to framesmith itself.** Problems found while designing go in `docs/framesmith-notes.md` and are fixed in its own repo.

---

## 2. CLARIFY (forks: decisions)

| Fork | Decided | By |
|---|---|---|
| Who the site is for first | Developers who build with agents. Product people get one section. | Victor. |
| Main action | Copy the install command, on the first screen and at the end. | Victor. |
| Pages at launch | Home and a designed 404. | Victor. |
| What the site collects | Anonymous visit and click counts. No forms, no accounts, no cookies. | Victor. |
| Analytics | Umami Cloud, free plan. It documents custom events with properties, says it uses no cookies, and allows 100,000 events a month. Cloudflare Web Analytics is out: its documentation says it doesn't support custom events. | Victor, on evidence from both products' documentation. |
| Pages or Workers on Cloudflare | Workers with static assets. Cloudflare's Pages documentation tells new static sites to start with Workers. | Victor's rule (use what they recommend), and the documentation. |
| Keeping previews out of search | Cloudflare adds `noindex` to workers.dev preview addresses. Its documentation doesn't say the same for a Worker's main workers.dev address, so a `_headers` rule adds it for all of them. | Evidence: Cloudflare's Previews and headers documentation. |
| www | A Cloudflare redirect rule sends www to framesmith.dev. A `_redirects` file can't redirect between domains. | Evidence: Cloudflare's redirects documentation. |
| Framework | Astro, with plain CSS. It ships no JavaScript by default and turns the large PNG screens into small responsive images. victorvelazquez.dev already runs on it, so there is nothing new to learn. No CSS framework: the canvases already define the tokens. | Evidence: the gallery images are 250 to 751 KB as PNG; the existing site. |
| Where the canvases' values enter the code | A script reads the Site design system from `.framesmith/workspace.json` and writes CSS variables. | CLAUDE.md: the canvases are the source of truth. |
| Which design is on the first screen | Tandem's home screen. It is what the first prompt asks for, the home screen of an app, and a phone screen stays readable at small sizes. | Evidence: Cadence and Marrow are 1440 px wide, and their text is too small to read at half the page's width. |
| Tandem appears twice | Yes. The first screen shows its home screen; the proof section shows its empty and loading states beside it. | Follows from the row above. |
| How product people reach a design | In a review file the developer sends them, which opens in any browser (since framesmith 2.10.0). The page says file, not link: framesmith hosts nothing. | Evidence: docs/VIEWER.md, Someone else's review. |
| When CI starts | With the first code PR. Before that there is nothing to build or test. | Evidence: the repo holds only documents and canvases. |
| Public or private | Private until launch day, then public, as the last step before the domain is connected. | Victor. |
| Author email in git history | Accepted. Commits carry the same author address that is already public in framesmith's own history. The no-email rule covers files, messages, PRs and comments. | Evidence: framesmith's public history. Removing it would mean rewriting history. |
| Checking for competing tool names | Against a list kept outside the repo, because a list in the repo would itself name them. | CLAUDE.md. |

---

## 3. PLAN

**Design.** One framesmith project, Site, which already exists. Home starts from a marketing pattern, the 404 from `onboarding` (then moved into a variant of Home), and the share image is drawn from Home's parts. Figures used on the canvases are recorded with `canvas_set_facts`. The screens come from framesmith's `docs/`: `framesmith-tandem.png`, `framesmith-cadence.png`, `framesmith-marrow.png` and `framesmith-support-dashboard.png`, copied into `design/drawings/`. The scripts there trace them into the chalk drawings. The viewer picture is a real screenshot of framesmith's viewer with this page open in it.

**Code.**

- `src/pages/index.astro` and `src/pages/404.astro`, one component per section, and one shared component for the command and its copy button.
- `src/styles/tokens.css`, written by `scripts/tokens.mjs` from `.framesmith/workspace.json`.
- `src/scripts/copy.js` and `src/scripts/track.js`. They are the only JavaScript of our own.
- Fonts from the direction, self-hosted.
- `.nvmrc` pins Node 24, which meets Astro's minimum (22.23.4) and matches Cloudflare's build image.

**Hosting.** `wrangler.jsonc` describes a Worker with only static assets: `assets.directory` is `./dist` and `not_found_handling` is `404-page`. An empty `previews` block turns PR previews on. Cloudflare's Workers Builds is connected to this repo only. It runs `npm run build`, then `npx wrangler deploy` on master and `npx wrangler preview` on other branches. `public/_headers` holds the `noindex` rule for workers.dev and basic security headers. Caching is Cloudflare's default, which checks for a new version each time: a longer rule would also make browsers keep a 404 they get while a version is going live.

**CI.** `.github/workflows/ci.yml`, with framesmith pinned to 2.10.0 for `verify` and `check-drift`.

**Measuring.** `npm run metrics` reads npm's daily counts and release dates, says whether the week was quiet, and prints the row for `docs/metrics.md`. Visits and clicks are read from Umami's dashboard by hand, because its free plan has no API. A row covers Monday to Sunday.

**What only Victor can do.**

1. Create the Umami account and the framesmith.dev website in it, and share the website ID. The ID is visible on any page that uses it, so it isn't a secret.
2. Give Cloudflare's GitHub app access to this repo only.
3. Approve the canvases, then the built site.
4. Make the repo public, and change the nameservers at the registrar.

---

## 4. TASKS

Coding starts after Victor approves the design.

| Slice | PR | Contents |
|---|---|---|
| A: design | 1 | Roll the direction and wait for Victor's choice. Generate the design system. Design Home, its two copy states, the 404 and the share image. Take each one to `READY` and through the direction review, the stress test and three widths. Fix and resolve Victor's comments. `docs/framesmith-notes.md`. Commit the canvases and the approved hashes. **Stop for approval.** |
| B: skeleton | 2 | Astro, the tokens script, the Worker config, previews with `noindex`, CI, `LICENSE`, the README, and the stack, commands and public-repo rule in CLAUDE.md |
| C: the pages | 3 | Home and the 404 from their canvases, the copy button, the browser tests, the drift check |
| D: finish | 4 | Analytics and its tests, metadata, the share image, the Lighthouse report, `npm run metrics` and `docs/metrics.md` |
| E: launch | 5 | The audit, and fixes for what it finds. Then the launch steps below, in order. |

**Launch, in order.**

1. Audit the full git history, every PR and every comment for keys, tokens and private information, names of competing design tools, and notes in `docs/` that Victor wouldn't want quoted. Victor reads the result.
2. Victor approves the site on its preview link.
3. Victor makes the repo public.
4. Add framesmith.dev to Cloudflare, and Victor changes the nameservers. The registration stays where it is.
5. Connect framesmith.dev to the Worker and add the www redirect.
6. On the live site, check: HTTPS, www, the 404 status, no cookies, no `noindex`, the link to the canvas, each analytics event, and `canvas_check_drift` on both pages.
7. Write the launch date in `docs/metrics.md`.

The links from the framesmith repo to the site (its `homepage` fields, `server.json` and README) are a separate PR in that repo, after step 6.

---

## 5. ANALYZE (risks and checks)

- **The page looks like every other developer-tool page.** It would disprove its own headline. The direction comes from a roll, its review must pass on evidence, and Victor approves the canvas before any code.
- **The code drifts from the design.** The tokens are generated, CI compares the page's structure with its canvas, and an unapproved canvas change fails the hash check. The drift check doesn't compare styling, so each page PR also shows the canvas and the built page side by side.
- **A claim goes stale when framesmith changes.** The claims table names the source of each one. It is checked again in the launch audit and whenever the copy changes.
- **The team section promises too much.** It describes a file to open, not a link, because framesmith hosts nothing. Comments come back as a second file, which the developer hands to the agent.
- **Blocked analytics undercount copies.** Developers block trackers more than most people. A blocked script hides the visit and the copy together, so the rate still means something. npm downloads are the second measure and don't depend on the script.
- **Phone visits pull the copy rate down.** Nobody installs an MCP server on a phone. Before redesigning a first screen under 2%, look at the rate for computers alone in Umami.
- **There are no quiet weeks.** framesmith shipped three versions in the week of 2026-12-07. The verdict waits for two quiet weeks, and the copy rate doesn't depend on releases.
- **Downloads rise for another reason.** A post or a directory listing also moves them. Umami's referrers and the notes column in `docs/metrics.md` show what else happened that week.
- **The domain changes before the certificate is ready.** Browsers open .dev addresses only over HTTPS, so the site is unreachable until Cloudflare issues one. Nothing links to framesmith.dev before step 6.
- **Previews don't work for a Worker with no script.** Settled on 2026-12-15: they do, with a private repo. `wrangler preview` only needs a `previews` block in `wrangler.jsonc`, which can be empty.
- **Going public exposes something.** The audit covers history, PRs and comments, not only the current files. If it finds a secret, the secret is revoked first. Rewriting history needs Victor's approval.
- **The canvas link is broken before launch.** The file is private until step 3. The link check skips that one link until then, and step 6 opens it.
