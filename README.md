# bad-llc

The site for https://bad.llc, home of Bad Omen: static pages (home, Projects, Bad News, Our work), hosted on Cloudflare Pages.

Everything in this repo ends up public. Keep hostnames, IPs, internal URLs, secrets, private details and licensed assets out of it. Art is hand-made SVG; fonts are OFL and self-hosted, with their licenses in `public/kit/v1/fonts/`.

Epic: SLRM-1779

## The Bad Omen kit

`public/kit/v1/` is the shared kit every Bad Omen site uses: fonts, the `--bo-*`
color, type and spacing tokens, the shared footer, a starter page and the voice
guide (`VOICE.md`). bad.llc loads it like any other site would; cassie.sh and
carrie.sh copy the folder. Its own README covers using it and when a change
needs a `v2/`. Epic: SLRM-1881.

## Brand kit and tokens (BAD-1500)

`public/brand/tokens.json` is the one source of the design tokens: Bad Omen, the parent brand, and its
divisions (Bad Research live, Bad News and the Bad ___ hub as slots). `python3 tools/brand.py` writes
`public/brand/tokens.css` (every token as a `--bo-*` property; the parent on `:root`, a division on
`[data-division="NAME"]`), `public/brand/brand.css` and the kit page at https://bad.llc/brand/.
`tools/sections.py` runs it too, so deploy.sh rebuilds it; `tests/test_brand.py` fails when the files
are stale, when tokens.css and tokens.json disagree, when the parent drifts from the kit's values, or
when a text and background pair falls under WCAG AA. Schema and versioning: `public/brand/README.md`.

Every page loads `/brand/tokens.css` after the kit's `tokens.css` (fonts) and before `style.css`.
Research pages put `data-division="research"` on `<html>`, so the same names carry the lab's palette
and Recursive Sans. The logos in `public/brand/logo/` come from
`uv run --with fonttools --with brotli python tools/brand_logos.py`.

## Tests

The living portrait player has tests (`node --test`, no dependencies, Node 20 or newer). From the repo root:

    node --test tests/

They cover the state machine (clip commands, the idle seam, blink and pose grid), the manifest checks
and the 6 KB gzip budget.

Sections sit one `--bo-section` apart, set in `style.css` rather than the frozen kit: 3.5rem on a phone,
6rem on a desktop, the same on all three sites (SLRM-1953). `tests/test_spacing.py` loads the page in
headless Chromium and WebKit at 375, 390, 768, 1280 and 1440px and fails when the visible gap between
two sections passes 64px on a phone or 104px wider (the hero may add 48px). It needs Playwright, so run
`~/.venvs/claude/bin/python -m unittest discover tests`; plain `python3` skips it.

## Updating the page

1. Edit the files in `public/` directly. There is no build step. JavaScript is tiny, deferred and only for easter eggs; the page works without it.
2. To check it locally, serve `public/` with any static server.
3. Run `./deploy.sh` to publish `public/` to the preview, https://preview.bad-llc-ncd.pages.dev. `./deploy.sh main` publishes production.

Cloudflare gives `.css`, `.js`, `.mp4` and `.webp` a 4 hour browser cache whatever `_headers` says, so
`deploy.sh` uploads a staged copy where a changed file has a new URL: CSS and JS get `?v=HASH` on the
pages, and every duet clip, still and atlas is renamed `NAME.HASH.EXT` by `tools/stamp_duet.py`, which
rewrites the manifests and the page to match. Keep plain names in `public/`; the stamping happens only
at deploy.

The script runs on macOS and Linux with Bash, Python 3, sed, either `shasum` or
`sha256sum`, and (for publishing) curl, jq and Node/npm. It uses portable sed
backup files (removed before upload) and the first available SHA-256 tool, producing
the same staged files on either platform.

An existing `CLOUDFLARE_API_TOKEN` is used directly without calling `secret`.
Otherwise the script reads `secret get CF_PAGES_TOKEN`, adding
`--project "$SECRETS_PROJECT"` when set. `CASSANDRA_SECRETS_PROJECT` is the fallback
project name (Cassandra's Linux members set it to `cassandra-member`); with neither
variable set, `secret` uses its default project. The token is never printed.

Run `DEPLOY_DRY_RUN=1 ./deploy.sh main` to rebuild and stage the files, print the
stage directory and file count, then exit before reading secrets, making API calls
or running wrangler. The temporary stage is removed on exit, including dry runs.
Generated pages in `public/` are still rebuilt as in a normal deploy.

To withdraw a research paper or news story, remove its data and public files and add
its path prefix to `tools/withdrawn.json`, for example `"/research/example-paper/"`.
The list starts empty. Entries must be canonical ASCII paths: `/research/` or `/news/`,
then one nonempty slug containing only lowercase `a-z`, digits `0-9` and hyphens, then `/`.
Deleting files alone is insufficient: Pages can retain earlier static assets at the edge.
`tools/withdrawn.py` validates the list and generates `functions/_middleware.js` in the
temporary deploy stage. The middleware returns a script-free 410 Gone page saying
"This item was withdrawn." with `Cache-Control: no-store` for the prefix with or without
its trailing slash and everything beneath it, including PDFs and art. Matching percent-decodes
the pathname (including encoded slashes), collapses repeated slashes and resolves dot segments
so alternate spellings cannot reach retained assets. Malformed percent escapes return 400
with `Cache-Control: no-store`. Other requests pass through unchanged. To republish, remove
the prefix from the list and restore the files.

The middleware runs on every route. Do not add an `_routes.json` limit: an encoded alias
such as `/%72esearch/example/` could skip a Function restricted to `/research/*` and reach
the asset server. Site traffic is far below the free Pages Functions quota.

For both preview and main, `deploy.sh` stages assets under `public/` beside `functions/`,
then runs `wrangler pages deploy ./public` from that stage so Wrangler discovers the
middleware. The functions source is outside the static upload directory. Changes to the
list take effect when deployed; the token lookup is unchanged.

`deploy.sh` never attaches domains or touches DNS. bad.llc carries live Proton Mail records (MX, SPF, DKIM, DMARC): leave them alone.

## The duet

Under the wordmark, Cassandra (left) and Carrie (right) share one frame and play short bits together:
one glares and the other rolls her eyes, a stare-down (one stares first, the other answers late and
holds on longer), or one gets caught watching the other. Each bit comes in both orders, and its halves
act in counterpoint, never on the same frame (SLRM-1948). A random bit plays every 10 to 25 seconds, and
hover or a tap starts one (never two at once). Between bits both blink and follow the cursor with their
eyes, each on her own clock: one looks first, and the other looks late, only half turns, or ignores it.
Without JavaScript, or under `prefers-reduced-motion`, the page shows the two stills only.

- `public/duet/` holds the baked frames: `duet.json` (the bits, which clip each side plays and how
  long) and a `cassandra/` and `carrie/` folder, each an ordinary portrait bake (manifest, H.264
  clips, WebP atlases and stills).
- `public/duet.js` is the player. It runs the kit's `portrait-core.js` on each side for blinks and
  eyes and starts both halves of a bit together once both clips are ready.
- The CSP allows `media-src 'self'` for the clips; scripts stay `'self'`.

Only rendered frames are committed: never the models, their textures, mocap or anything they come
from. `python3 -m unittest discover tests` checks that `public/duet/` stays under 2.5 MB (the duet budget, SLRM-1951), that every
file the manifests name exists, that the halves of each bit match in length, and that no model or
mocap file is anywhere in `public/`.

To rebake, in assistant-avatar run `~/.venvs/claude/bin/python portrait/duet.py` (add `--crf N` if it
is over budget; the bits live in `portrait/duet.json` and `portrait/actions/*-duet.json`), then copy
`out/portrait-duet/` over `public/duet/` without its `.cache/` and report files. Epic card: SLRM-1921.

## Text and motion

Text is readable on first paint. The studio ident is a 9-second video in the hero (`public/kit/v1/ident/`,
made from `tools/ident/`) in a box reserved before it loads, so it never blocks or moves the text. It plays once a
visit, muted, and holds its last frame; later visits show the poster with a Replay button. Its own Skip button
jumps to the end, and Sound: off restarts it with sound. Under `prefers-reduced-motion` it shows the poster and
waits for Play. Without JavaScript it is the poster with native controls; if the video cannot play, the old SVG
mark shows in its place, with its own CSS ident that skips on a click or key and is off under reduced motion.

`no-transform` in `public/_headers` is there on purpose: it stops Cloudflare adding its analytics script to the page.

## Our work

`/work/` lists our fake works as cards; each work has its own page (BAD-932). Pages are generated from
data, not written by hand: `tools/works/SLUG.json` holds one work (logline, story, facts, quotes,
reviews, cast, gallery), its media sits in `public/work/SLUG/`, and `python3 tools/works.py` writes
`public/work/index.html` and `public/work/SLUG/index.html` (commit both; `tests/test_works.py` fails
when they are stale). A new work is a new JSON file, its media, and a run of the script.

The video is one line: `"video"` in the work's JSON (a file in `public/work/SLUG/`), with `"poster"`.
Use H.264 mp4 with `-movflags +faststart` and keep each file under Cloudflare's 25 MiB limit (the
Cake-Pop Demon Hunters teaser is 720p, about 10 MB). Cloudflare caches `.mp4` and `.webp` for 4 hours,
so when swapping a video give the new file a new name (`trailer-v3.mp4`) and point `"video"` at it.

## Projects and Bad News

`/projects/` is a grid of case studies (Problem, Solution, Results as big metrics, a pull quote) and
`/news/` is Bad News, our news network: masthead, a lead story, the rest as a list and the Cat's
Weather box, with a page per story (BAD-1399). Like Our work, the pages come from data:

- `tools/projects/NN-SLUG.json` is one project, `tools/news/NN-SLUG.json` one story. The number sets
  the order of projects. Every story needs `"published"`, an ISO 8601 time with its America/New_York
  offset (`"2026-12-03T09:27:00-05:00"`; `-04:00` in summer), or the build stops (BAD-1400). An
  optional `"updated"` in the same form adds "Updated 2:14 PM" after the dateline. Stories run newest
  first and the newest leads unless one says `"lead": true`; `"desk": "weather"` fills the box and
  shows only there.
- `tools/projects/_page.json` and `tools/news/_page.json` hold each section's own copy.
- Art is `public/projects/SLUG/art.svg` or `public/news/SLUG/art.svg`. Without one the page shows the
  section's `placeholder.svg`. The current art is placeholder drawings from `tools/placeholder_art.py`;
  real art replaces a file in place.

A new project or story is one JSON file: `deploy.sh` rebuilds the pages before it publishes. Run
`python3 tools/sections.py` and commit the pages too, since `tests/test_sections.py` fails when they are
stale.

## Bad ___ hub (BAD-1455)

`/bad/` lists every Bad section, each with a one-line tagline, and the header has a "Bad ___" dropdown
with the same list. Both come from one registry, `tools/bad_sections.json`: one entry per section with
`name`, `path`, `tagline` and `live`. A new section is one new entry and a run of `python3 tools/sections.py`
(commit the pages). An entry with `"live": false` is left out of the hub, the dropdown and the footer
entirely. `public/nav.js` makes the dropdown work on a tap, Enter or Space; Escape or a tap elsewhere
closes it. Without JavaScript the list shows open under its label.

## Gated sections and Bad Decisions (BAD-1454)

A section whose registry entry is `"live": false` has no pages in `public/` at all: its builder returns
nothing, so deploy.sh cannot publish it at a guessable URL. To review one, run
`python3 tools/sections.py --drafts DIR`: it copies `public/` to DIR and builds every section in, live or
not, without touching `public/`. Going live is flipping `live` to `true`, running `python3 tools/sections.py`
and committing the pages.

`/decisions/` (Bad Decisions) is postmortems in the standard incident format: one
`tools/decisions/NN-SLUG.json` each (id, title, date, severity, status, summary, timeline, impact,
root_cause, changes), built by `tools/decisions.py`. No machine names, hosts, ports or paths in them
(`tests/test_decisions.py` checks).

`/company/` (Bad Company, BAD-1457) is the staff page: `tools/company/staff.json` (slug, name, title,
image, bio), built by `tools/company.py`. An image of `"icon"` is a generated icon from
`tools/staff_art.py`, written to `public/company/art/` only when the section is live. The animals,
Cassandra and Carrie reuse art already on the site. Cassandra's title is a placeholder until John picks one.

`/ideas/` (Bad Ideas, BAD-1458) is the projects page: one `tools/ideas/NN-SLUG.json` per idea (name, pitch,
story, problem, solution, results, quote, scene, exhibit), built by `tools/ideas.py` into a card grid and a
page per idea. Its drawings (`scene`, and a flow diagram from `exhibit`) come from `tools/ideas_art.py` and
are written beside the pages only when the section is live. Real and invented ideas sit side by side and
nothing marks which is which.

`/movies/` (Bad Movies), `/reviews/` (Bad Reviews) and `/code/` (Bad Code), BAD-1459, are three small post
sections built by `tools/posts.py`: `tools/movies`, `tools/reviews` and `tools/code` each hold `_page.json`
and one `NN-SLUG.json` per post (title, date, dek, meta, blocks). A movie post can carry a `video` and a
`link`; the first one reuses the trailer already in `public/work/cake-pop-demon-hunters/` and links to its
page, which stays at `/work/` (no move, no redirect).

`/advice/` (Bad Advice, BAD-1460) is a fourth post section on the same builder: `tools/advice/`, one post per
column, each block a reader's letter (`q`) and the desk's answer (`p`). Letters are invented and nothing marks
which answers are the good ones. (Bad Week, the other half of that card, is not built.)

## Getting around (BAD-1402)

Every page has the same header (the mark goes home, then Projects, Bad News, Our work, Staff and
Contact) and the same links again in the footer, plus the RSS feed. Both live in `tools/site_chrome.py`.
On a phone `public/nav.js` turns the header list into a Menu button (Escape closes it); without
JavaScript the links wrap under the mark.

`tools/sections.py` also writes:

- the home page's generated parts, between marker comments in the hand-made `public/index.html`:
  `site:nav` (the header), `home:news` (the lead, three more headlines, the Cat's weather),
  `home:projects` (the first six case studies) and `site:foot-nav`. Edit the rest of the page by hand;
  leave what sits between the markers to the script.
- `public/feed.xml`, RSS for Bad News from the same story files, newest first.
- `public/404.html`, with links home and to the sections.

Story and case study pages get a breadcrumb back to their section and three "More bad news" or
"More projects" links (the next three, wrapping round; never the weather). The art's own `aria-label`
is its alt text on those pages.
