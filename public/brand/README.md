# Bad Omen brand tokens

`tokens.json` is the one source of the Bad Omen design tokens: the parent brand (Bad Omen, bad.llc)
and its divisions (Bad Research live; Bad News and the Bad ___ hub as slots). Everything else is
generated from it by `tools/brand.py` in the bad-llc repo:

| File | What it is |
| --- | --- |
| `tokens.json` | The tokens. Edit this one |
| `tokens.css` | Every token as a `--bo-*` custom property, with `@font-face` for every font. Generated |
| `brand.css` | The kit page's sample classes. Generated |
| `index.html` | The kit page, https://bad.llc/brand/. Generated |
| `logo/` | The mark, the wordmark and the lockups as SVG (from `tools/brand_logos.py`) |
| `fonts/` | Recursive Sans, the Bad Research text face (OFL; license beside it) |

Served at https://bad.llc/brand/tokens.json and https://bad.llc/brand/tokens.css.

## Schema (version 1)

```
{
  "version": "1.0.0",            MAJOR.MINOR.PATCH; see Versions
  "prefix": "bo",                CSS names start with --bo-
  "fonts": { KEY: {family, fallback[], src, weight, license} },
  "parent": BRAND,
  "divisions": { NAME: DIVISION },
  "contrast": [ {fg, bg, min, enforce?, note?} ]
}

BRAND = {
  "name", "domain",
  "color":  { NAME: {value: "#rrggbb", use: "what it is for"} },
  "role":   { ROLE: COLOR-NAME },                   semantic names: bg, surface, rule, heading, text,
                                                    text-body, text-muted, decor, link, accent,
                                                    subhead, signal, mark
  "type":   { "family":  { display|sans|mono|serif: FONT-KEY },
              "size":    { label|small|body|lede|h3|h2|hero: CSS length },
              "weight":  { light|regular|heading|strong: "300".."800" },
              "leading": { hero|display|heading|body: number },
              "track":   { label: CSS length } },
  "space":  { "1".."7": CSS length, "section": CSS length },
  "size":   { wrap|measure|gut|tap: CSS length },
  "radius": { none|hair|card|round: CSS length },
  "logo":   { KEY: {file, min_px, clear_space, use} }   clear_space is a fraction of the logo's
                                                        height, kept clear on every side
}

DIVISION = { "name", "path", "status": "live"|"slot", "line",
             and any of the BRAND groups, holding only what differs from the parent }
```

Resolving a division: for each group (and each `type` subgroup), take the division's key if it has
one, else the parent's. A role names a color; look the color up in the resolved colors. A `slot`
division has empty groups, so it resolves to the parent.

`contrast` lists the text and background pairs to check, by role or color name, in every brand.
`min` is the WCAG 2 AA ratio (4.5 for text, 3 for large text and graphics). A pair with
`"enforce": false` is shown on the kit page with its `note` but not required.

## CSS names

| tokens.json | tokens.css |
| --- | --- |
| `color.NAME` | `--bo-NAME` |
| `role.ROLE` | `--bo-role-ROLE: var(--bo-COLOR)` |
| `type.family.K` | `--bo-K` (a full font stack) |
| `type.size.K` | `--bo-text-K` |
| `type.weight.K`, `type.leading.K`, `type.track.K` | `--bo-weight-K`, `--bo-leading-K`, `--bo-track-K` |
| `space.N`, `space.section` | `--bo-space-N`, `--bo-section` |
| `size.K` | `--bo-K` |
| `radius.K` | `--bo-radius-K` |

The parent is on `:root`. Each division is a `[data-division="NAME"]` block holding its overrides and
every role again, so the same names carry the division's values inside it. On bad.llc the attribute
sits on `<html>` of a division's pages. The parent's names and values match the Bad Omen kit
(`/kit/v1/tokens.css`), except `--bo-section`, which is the site's tighter gap.

## Versions

Bump `version` with every change: PATCH for a value fix, MINOR for a new token or division, MAJOR
for a renamed or removed token or a schema change. A consumer that vendors a pinned copy (the
reports renderer does) checks the MAJOR it was written for.
