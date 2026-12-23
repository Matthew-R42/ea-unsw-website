# EA UNSW website (eaunsw.com) — working notes for agents

Static site on Cloudflare Pages. **Every push to `main` deploys to the live site.** Only push when the
user asks; otherwise work on a branch and show them first.

## Layout

| Path | What it is |
| --- | --- |
| `*.html` (root) | **Built output. Never edit by hand** — run `python3 build.py`. Committed because Pages serves the repo as-is. |
| `build.py` | Builds every page. `--check` fails if any page is out of date with `src/`. Holds the redirects for renamed pages. |
| `sitemap.xml`, `robots.txt` | For search engines. The sitemap is built by `build.py` (`UNLISTED` and the draft event pages are left out: empty it / set `LIST_EVENTS` once they are linked); `robots.txt` is by hand. Every page has a canonical link to eaunsw.com, and the home page carries the club's details as JSON-LD (`SCHEMA` in `src/page.py`). |
| `_redirects` | Cloudflare Pages short addresses: `/discord` sends people to the Discord invite (used on the club Linktree). If the invite changes, change it here as well as in the pages. |
| `src/layout.html` | `<head>`, navbar and footer (torn yellow paper, "Come say hi!" + links) shared by every page (`{{placeholders}}` filled by `src/page.py`). Asset `?v=` cache versions live here. |
| `src/page.py` | `render(meta, body)`; the metadata keys are documented at the top. Also the font sets (`FONTS`) and navbar items (`NAV`). |
| `src/pages/*.html` | Hand-written pages: a `<!--meta ... -->` block, then the `<main>` content. index, what-is-ea, events, team, code-of-conduct, 404 (shown by Cloudflare for any address that doesn't exist; its links are made absolute). |
| `src/events.py` | Term 1 2027 events table (`WEEKS`) and event-page copy (`COPY`). Builds the events timeline + week strip (`<!--build:strip-->`, `<!--build:weeks-->` in `src/pages/events.html`), the home carousel (`<!--build:home-events-->` in `src/pages/index.html`) and every `event-*.html`. |
| `src/events.py`, continued | An event has its own page only if it has words in `COPY`. `ALSO` = the "Also coming up" section (tabling, video competition). Don't name speakers or partner clubs until the club says they are confirmed. |
| `src/sponsors.py` | The sponsor list: builds the "Supported by" block on the home page (EAA and CEA big on top, the rest small). Logos in `assets/sponsors/` are the groups' own files, with no boxes round them; dark mode is explained in the file. |
| `src/syllabus.py` | EA Intro Program content: 6 sessions, dates, time. Asserts the user's rules (≤4 compulsory links, ≤8 links, ≤60 min compulsory, 1–2 videos a week). |
| `src/fellowship.py` | Builds `fellowship.html` and `fellowship-session-N.html` from the syllabus. Fellowship boxes on the events page/home come from the syllabus too (by `week`). `build.py` HOLD keeps `fellowship.html` at its committed (live, older) version until released: empty HOLD and rebuild. |
| `assets/site.css` | All styles. Colour tokens at the top; later sections override earlier ones (appended over time), so search for every rule on a selector before changing it. |
| `assets/site.js` | All behaviour, one commented block per feature (menu, theme, hero bulb dots, What-is-EA interactives, carousels, team pop-ups...). |
| `assets/events/` | Landscape posters 800x400 (`a4/` = portrait 840x1188, `past/` = past events). Made by the poster pipeline in the private vault repo (`ea-unsw-vault/posters/`, local clone `/home/deck/Vault/ea-unsw-vault`); export as WebP into these folders. Then run `tools/small_posters.sh` (phone-sized copies in `a4/small/`). |
| `assets/fellowship/` | Session item images 960x540 WebP + Twemoji `i-*.svg`. Credits are in an HTML comment on each session page. |
| `functions/api/`, `lib/mail.js` | Cloudflare Pages Functions for the sign-up / cancel emails. `mail-relay/Code.gs` = the Google Apps Script relay (not served; set-up in README). |
| `tools/` | `serve.py` (preview), `shot.sh` (headless screenshot), `css_dead.py` (find/delete CSS that can't match), `tests/` (below). |
| `assets/paper/` | The cream paper: grain, pen lines, torn sheet edges (`tools/torn_paper.py` draws those). What separates two sections is a class on the second: none = a short pen stroke in a smaller gap (same topic carrying on; `paper/stroke.svg`), `sep-line` = pen line (new topic, about one a page), `sheet` = the page's main thing on a torn white sheet. |
| `bimi.svg` | Logo for email BIMI (referenced from DNS, not from pages). Keep. |
| `deploy-pages.sh` | Manual wrangler deploy fallback; normally unused (git push deploys). |

## Everyday work

- Change words on a page: edit `src/pages/NAME.html` (or the data in `src/events.py` / `src/syllabus.py`), then `python3 build.py`.
- Change the navbar/footer/head: `src/layout.html` or `src/page.py`, then build.
- After changing `site.css` or `site.js`, bump its `?v=` in `src/layout.html` (browsers cache hard; the user's LibreWolf has shown stale CSS before).
- Announce an event's time/place: set `when=` on it in `src/events.py` WEEKS (the box) and fill the `TBA`s via `COPY`/the event page template.
- Rename a page: add the old name to `REDIRECTS` in `build.py`.
- Before committing: `python3 build.py --check` must say "nothing".

## Checking your work

- Preview: `python3 tools/serve.py` → http://127.0.0.1:4173/ (no-store caching). `?still` freezes animations, `?theme=dark|light` forces a theme.
- Screenshot: `tools/shot.sh 'index.html?still' /tmp/x.png 1200 800` (LibreWolf flatpak, headless). Then look at the PNG.
- `tools/tests/errors.html` — every page, light + dark: script errors and sideways scroll. `?only=a.html,b.html` to limit. Takes ~4 min for all: `tools/shot.sh tools/tests/errors.html /tmp/e.png 1200 1700 300`.
- `tools/tests/layout.html` — every main page at 22 widths (280 to 3440px): sideways scroll, names on the About us photo, header wrapping. Run it in Chromium AND LibreWolf (command in the file's header): on 15 Dec 2026 the team cards were broken in Chrome only. Known: what-is-ea at 280px is 7px over (clipped, harmless).
- `tools/tests/styles.html` + `compare_styles.py` — computed-style snapshot of every element; proves CSS refactors change nothing (see the file's header).
- `tools/tests/functions.html` — 21 tests of the sign-up/cancel functions (mocked relay).
- `tools/tests/contrast.html` — text below 3:1 contrast in dark mode that is fine in light mode.
- Gotchas: headless screenshots never scroll (a `#hash` still shows the top); very tall shots can show black squares behind slider thumbs (artefact). Never read pixels back from a canvas with `getImageData` in site code: LibreWolf scrambles canvas reads. Don't `pkill -f` a pattern that matches your own shell.

## Content rules (decided by the club)

- Australian English. Friendly, plain, short. No em-dash-heavy marketing voice.
- The site presents a **general** EA club: AI safety is one cause among several, never the club's identity. Don't name specific AI-safety programs (BlueDot, Kairos, Pathfinder) in how the club describes itself.
- The fellowship is "EA Intro Program", day and time TBD (23 Dec 2026), 6 sessions in two parts (Weeks 3–5, then 7–9).
- "Creative Writing Session", never "contest".
- Logo/lightbulb: always CEA's standard EA lightbulb (the `#bulb` symbol in `src/layout.html`); never a redrawn one.
- No member personal data, credentials or API keys in this repo (it is public).

## Animation speed
One version for every device (the user doesn't want a separate "simple" mode). The home bulb's dots are drawn with WebGL, or on ordinary canvases where WebGL is missing (LibreWolf): keep the two looking the same. They step at 1/60 s on every screen. Don't animate shadows or redraw hero-sized canvases every frame.
