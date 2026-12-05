"""The brand kit (BAD-1500): public/brand/tokens.json is the one source of the design tokens.

This script checks it and writes from it:

- public/brand/tokens.css   every token as a --bo-* custom property: the parent brand on :root,
                            each division's overrides (and every role again) on [data-division="NAME"]
- public/brand/brand.css    the kit page's swatch, type and spacing classes (the CSP allows no
                            inline styles, so each sample gets a class)
- public/brand/index.html   the kit page at https://bad.llc/brand/

Run from the repo root: python3 tools/brand.py (add --check to fail when the files are stale).
sections.py runs it too, so deploy.sh rebuilds it. Stdlib only, ASCII only.
"""
import json
import re
import sys
from html import escape
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import site_chrome as site  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BRAND = ROOT / "public" / "brand"
SOURCE = BRAND / "tokens.json"

GROUPS = ("color", "role", "type", "space", "size", "radius", "logo")
TYPE_GROUPS = ("family", "size", "weight", "leading", "track")
HEX = re.compile(r"^#[0-9a-f]{6}$")
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
GENERIC = {"serif", "sans-serif", "monospace", "system-ui", "ui-monospace", "-apple-system", "cursive"}
BARE = {"Georgia", "Menlo", "Consolas"}  # the kit writes these unquoted


def e(s):
    return escape(str(s), quote=True)


def load(path=SOURCE):
    tokens = json.loads(path.read_text(encoding="utf-8"))
    validate(tokens)
    return tokens


# ------------------------------------------------------------------ resolve --
def resolve(tokens, division=None):
    """The tokens of the parent, or of one division: its overrides laid over the parent, per key."""
    p = tokens["parent"]
    out = {g: dict(p[g]) for g in GROUPS if g != "type"}
    out["type"] = {g: dict(p["type"][g]) for g in TYPE_GROUPS}
    if division:
        d = tokens["divisions"][division]
        for g in GROUPS:
            if g == "type":
                for tg, vals in d.get("type", {}).items():
                    out["type"][tg].update(vals)
            else:
                out[g].update(d.get(g, {}))
    return out


def role_hex(res, name):
    """A contrast pair names a role or a color."""
    color = res["role"].get(name, name)
    return res["color"][color]["value"]


def validate(tokens):
    def need(ok, msg):
        if not ok:
            raise ValueError("tokens.json: " + msg)

    need(SEMVER.match(tokens.get("version", "")), "version must be MAJOR.MINOR.PATCH")
    need(tokens.get("prefix") == "bo", "prefix must be bo")
    need(json.dumps(tokens).isascii(), "ASCII only")
    for key, f in tokens["fonts"].items():
        need(f["src"].startswith("/") and f["src"].endswith(".woff2"), f"font {key}: src is a site path to a woff2")
        need((ROOT / "public" / f["src"].lstrip("/")).is_file(), f"font {key}: {f['src']} is missing")
    need(set(tokens["parent"]) >= set(GROUPS), "parent needs " + ", ".join(GROUPS))
    for name, d in tokens["divisions"].items():
        need(re.match(r"^[a-z][a-z0-9-]*$", name), f"division {name}: lowercase slug")
        need(d.get("status") in ("live", "slot"), f"division {name}: status is live or slot")
        need(set(d) - {"name", "path", "status", "line"} <= set(GROUPS), f"division {name}: unknown group")
        for tg in d.get("type", {}):
            need(tg in TYPE_GROUPS, f"division {name}: unknown type group {tg}")
    for division in (None, *tokens["divisions"]):
        res = resolve(tokens, division)
        where = division or "parent"
        for c, v in res["color"].items():
            need(HEX.match(v["value"]), f"{where}: color {c} must be #rrggbb lowercase")
        for r, c in res["role"].items():
            need(c in res["color"], f"{where}: role {r} names unknown color {c}")
        for k, f in res["type"]["family"].items():
            need(f in tokens["fonts"], f"{where}: type family {k} names unknown font {f}")
        for k, lg in res["logo"].items():
            need((ROOT / "public" / lg["file"].lstrip("/")).is_file(), f"{where}: logo {k} file is missing")
        for pair in tokens["contrast"]:
            for side in ("fg", "bg"):
                n = pair[side]
                need(n in res["role"] or n in res["color"], f"{where}: contrast names unknown {n}")


# ------------------------------------------------------------------- contrast --
def luminance(hex_):
    def ch(c):
        c = int(c, 16) / 255
        return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (ch(hex_[i:i + 2]) for i in (1, 3, 5))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def ratio(fg, bg):
    a, b = sorted((luminance(fg), luminance(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def contrast_rows(tokens, division=None):
    """(fg name, fg hex, bg name, bg hex, ratio, min, pass, note) for every pair in tokens.json. pass is
    None for a pair marked "enforce": false (shown on the kit page with its note, not required)."""
    res = resolve(tokens, division)
    rows = []
    for pair in tokens["contrast"]:
        fg, bg = role_hex(res, pair["fg"]), role_hex(res, pair["bg"])
        r = ratio(fg, bg)
        ok = round(r, 2) >= pair["min"]
        rows.append((pair["fg"], fg, pair["bg"], bg, r, pair["min"], ok if pair.get("enforce", True) else None,
                     pair.get("note", "")))
    return rows


# ------------------------------------------------------------------- CSS --
def stack(tokens, key):
    f = tokens["fonts"][key]
    names = [f["family"], *f["fallback"]]
    return ", ".join(n if n in GENERIC or n in BARE else f'"{n}"' for n in names)


def decls(tokens, res, only=None):
    """name: value lines for a resolved brand. only= limits colors/type/etc. to a division's overrides."""
    def keep(group, key, sub=None):
        if only is None:
            return True
        if group == "type":
            return key in only.get("type", {}).get(sub, {})
        return key in only.get(group, {})

    lines = []
    for k, v in res["color"].items():
        if keep("color", k):
            lines.append((f"--bo-{k}", v["value"], v["use"]))
    for k, v in res["type"]["family"].items():
        if keep("type", k, "family"):
            lines.append((f"--bo-{k}", stack(tokens, v), None))
    for tg, pre in (("size", "text"), ("weight", "weight"), ("leading", "leading"), ("track", "track")):
        for k, v in res["type"][tg].items():
            if keep("type", k, tg):
                lines.append((f"--bo-{pre}-{k}", v, None))
    for k, v in res["space"].items():
        if keep("space", k):
            lines.append(("--bo-section" if k == "section" else f"--bo-space-{k}", v, None))
    for k, v in res["size"].items():
        if keep("size", k):
            lines.append((f"--bo-{k}", v, None))
    for k, v in res["radius"].items():
        if keep("radius", k):
            lines.append((f"--bo-radius-{k}", v, None))
    # Roles always follow, so a scope that changes a color changes every role that points at it.
    for k, v in res["role"].items():
        lines.append((f"--bo-role-{k}", f"var(--bo-{v})", None))
    return lines


def block(selector, lines):
    body = "\n".join(f"  {n}: {v};" + (f"  /* {c} */" if c else "") for n, v, c in lines)
    return f"{selector} {{\n  color-scheme: dark;\n{body}\n}}\n"


def css(tokens):
    faces = "".join(
        f'@font-face {{\n  font-family: "{f["family"]}";\n  src: url("{f["src"]}") format("woff2");\n'
        f'  font-weight: {f["weight"]};\n  font-style: normal;\n  font-display: swap;\n}}\n'
        for f in tokens["fonts"].values())
    out = [f"/* Bad Omen brand tokens v{tokens['version']}. Generated by tools/brand.py from tokens.json:\n"
           "   edit that file, not this one. The parent brand is on :root; a division's overrides apply\n"
           "   inside [data-division=\"NAME\"], usually on <html>. ASCII only. */\n", faces,
           block(":root", decls(tokens, resolve(tokens)))]
    for name, d in tokens["divisions"].items():
        out.append(f"/* {d['name']} ({d['status']}). */\n")
        out.append(block(f'[data-division="{name}"]', decls(tokens, resolve(tokens, name), only=d)))
    return "\n".join(out)


def kit_css(tokens):
    """Classes the kit page needs for its samples, one per token."""
    names = list(tokens["parent"]["color"])
    for d in tokens["divisions"].values():
        names += [c for c in d.get("color", {}) if c not in names]
    rules = [f".sw-{c} {{ background: var(--bo-{c}); }}" for c in names]
    rules += [f".fg-{c} {{ color: var(--bo-{c}); }}" for c in names]
    rules += [f".ty-{k} {{ font-size: var(--bo-text-{k}); }}" for k in tokens["parent"]["type"]["size"]]
    rules += [f".ff-{k} {{ font-family: var(--bo-{k}); }}" for k in tokens["parent"]["type"]["family"]]
    rules += [f".sp-{k} {{ width: var(--bo-space-{k}); }}" for k in tokens["parent"]["space"] if k != "section"]
    rules += [".sp-section { width: var(--bo-section); }"]
    rules += [f".rd-{k} {{ border-radius: var(--bo-radius-{k}); }}" for k in tokens["parent"]["radius"]]
    return ("/* Brand kit samples. Generated by tools/brand.py from tokens.json. ASCII only. */\n"
            + "\n".join(rules) + "\n")


# ------------------------------------------------------------------- page --
def swatches(tokens, division):
    res = resolve(tokens, division)
    own = tokens["divisions"][division]["color"] if division else res["color"]
    cards = []
    for k, v in own.items():
        cards.append(f'<li class="kit-swatch"><span class="kit-chip sw-{e(k)}"></span>'
                     f'<code>--bo-{e(k)}</code><span class="kit-hex">{e(v["value"])}</span>'
                     f'<span class="kit-use">{e(v["use"])}</span></li>')
    return '<ul class="kit-swatches">' + "".join(cards) + "</ul>"


def roles_table(tokens, division):
    res = resolve(tokens, division)
    rows = "".join(f'<tr><td><code>--bo-role-{e(k)}</code></td><td><span class="kit-dot sw-{e(v)}"></span>'
                   f'<code>--bo-{e(v)}</code></td><td class="kit-hex">{e(res["color"][v]["value"])}</td></tr>'
                   for k, v in res["role"].items())
    return ('<div class="kit-table"><table><thead><tr><th>Role</th><th>Color</th><th>Value</th></tr></thead>'
            f"<tbody>{rows}</tbody></table></div>")


def contrast_table(tokens, division):
    rows = []
    for fg, fgh, bg, bgh, r, need, ok, note in contrast_rows(tokens, division):
        kind = "text" if need >= 4.5 else "large text and graphics"
        if ok is None:
            verdict = ("kit-pass", "Pass") if round(r, 2) >= need else ("kit-info", "Not required: " + note)
        else:
            verdict = ("kit-pass", "Pass") if ok else ("kit-fail", "Fail")
        rows.append(f'<tr><td><span class="kit-pair sw-{e(resolve(tokens, division)["role"].get(bg, bg))}">'
                    f'<span class="fg-{e(resolve(tokens, division)["role"].get(fg, fg))}">Aa</span></span></td>'
                    f"<td><code>{e(fg)}</code> {e(fgh)}</td><td><code>{e(bg)}</code> {e(bgh)}</td>"
                    f"<td>{r:.2f}:1</td><td>{need:g}:1 ({kind})</td>"
                    f'<td class="{verdict[0]}">{e(verdict[1])}</td></tr>')
    return ('<div class="kit-table"><table><thead><tr><th>Sample</th><th>Foreground</th><th>Background</th>'
            '<th>Ratio</th><th>WCAG AA needs</th><th>Result</th></tr></thead><tbody>'
            + "".join(rows) + "</tbody></table></div>")


def type_section(tokens):
    p = tokens["parent"]["type"]
    fams = []
    samples = {"display": "Bad Omen", "sans": "Text is readable on first paint.",
               "mono": "BAD.LLC / EST. 2026 / NO REFUNDS", "serif": "We regret nothing, in writing."}
    for k, key in p["family"].items():
        f = tokens["fonts"][key]
        fams.append(f'<li class="kit-family"><p class="kit-label">--bo-{e(k)} &middot; {e(f["family"])} '
                    f'&middot; weight {e(f["weight"])}</p><p class="kit-specimen ff-{e(k)}">{e(samples[k])}</p></li>')
    scale = "".join(f'<tr><td><code>--bo-text-{e(k)}</code></td><td class="kit-hex">{e(v)}</td>'
                    f'<td><span class="kit-scale ty-{e(k)}{" ff-display" if k in ("h2", "hero") else ""}">'
                    f'{"Bad" if k == "hero" else "The quick omen"}</span></td></tr>'
                    for k, v in p["size"].items())
    misc = "".join(f"<tr><td><code>--bo-{pre}-{e(k)}</code></td><td>{e(v)}</td></tr>"
                   for tg, pre in (("weight", "weight"), ("leading", "leading"), ("track", "track"))
                   for k, v in p[tg].items())
    return (f'<ul class="kit-families">{"".join(fams)}</ul>'
            '<h3>Scale</h3><div class="kit-table"><table><thead><tr><th>Token</th><th>Size</th><th>Sample</th>'
            f"</tr></thead><tbody>{scale}</tbody></table></div>"
            '<h3>Weight, leading, tracking</h3><div class="kit-table"><table><thead><tr><th>Token</th>'
            f"<th>Value</th></tr></thead><tbody>{misc}</tbody></table></div>")


def space_section(tokens):
    p = tokens["parent"]
    bars = "".join(f'<li><code>{"--bo-section" if k == "section" else "--bo-space-" + e(k)}</code>'
                   f'<span class="kit-bar sp-{e(k)}"></span><span class="kit-hex">{e(v)}</span></li>'
                   for k, v in p["space"].items())
    sizes = "".join(f"<tr><td><code>--bo-{e(k)}</code></td><td>{e(v)}</td></tr>" for k, v in p["size"].items())
    radii = "".join(f'<li><span class="kit-radius rd-{e(k)}"></span><code>--bo-radius-{e(k)}</code> {e(v)}</li>'
                    for k, v in p["radius"].items())
    return (f'<ul class="kit-bars">{bars}</ul><h3>Sizes</h3><div class="kit-table"><table><thead><tr>'
            f"<th>Token</th><th>Value</th></tr></thead><tbody>{sizes}</tbody></table></div>"
            f'<h3>Radii</h3><ul class="kit-radii">{radii}</ul>')


def logo_cards(tokens):
    cards = []
    entries = [("Bad Omen", k, v) for k, v in tokens["parent"]["logo"].items()]
    for d in tokens["divisions"].values():
        entries += [(d["name"], k, v) for k, v in d.get("logo", {}).items()]
    for owner, k, v in entries:
        cards.append(f'<li class="kit-logo"><div class="kit-logo-art kit-clear-{e(v["clear_space"]).replace(".", "")}">'
                     f'<img src="{e(v["file"])}" alt="{e(owner)} {e(k)}" height="80"></div>'
                     f'<p class="kit-label">{e(owner)} &middot; {e(k)}</p><p>{e(v["use"])}</p>'
                     f'<p class="kit-meta">Min height {v["min_px"]}px. Clear space {e(v["clear_space"])} of its height on '
                     f'every side. <a href="{e(v["file"])}" download>SVG</a></p></li>')
    return '<ul class="kit-logos">' + "".join(cards) + "</ul>"


def division_panel(tokens, name):
    d = tokens["divisions"][name]
    if d["status"] == "slot":
        return (f'<section class="kit-division"><h3>{e(d["name"])}</h3><p class="kit-meta">Slot: <code>'
                f'[data-division="{e(name)}"]</code>, path <code>{e(d["path"])}</code>. {e(d["line"])}</p></section>')
    return (f'<section class="kit-division"><h3>{e(d["name"])}</h3><p>{e(d["line"])} Set <code>data-division="'
            f'{e(name)}"</code> on <code>&lt;html&gt;</code> and every <code>--bo-*</code> below switches; the red, '
            "the eye and Pirata One stay corporate.</p>"
            f'<div class="kit-demo" data-division="{e(name)}"><p class="kicker">{e(d["name"])}</p>'
            '<p class="kit-demo-h1">On the Thermal Half-Life of a Sample Heading</p>'
            '<p class="kit-demo-meta">2026-12-04 | sample, specimen</p>'
            '<p class="kit-demo-h2">1. Introduction</p><p class="kit-demo-body">Body copy sits in the lab\'s '
            'sans at a long measure, with <a href="#research-colors">a link in the lab\'s signal</a> and a '
            '<span class="redacted" role="img" aria-label="redacted"></span> bar where a word was removed.</p>'
            '<p class="kit-demo-h3">1.1 A subhead</p><p class="kit-demo-abstract">An abstract or callout sits on '
            "the raised surface with the corporate red down its side.</p></div>"
            f'<h4 id="{e(name)}-colors">Palette</h4>{swatches(tokens, name)}'
            f"<h4>Roles</h4>{roles_table(tokens, name)}"
            f"<h4>Contrast</h4>{contrast_table(tokens, name)}</section>")


PLACEMENT = (
    "The lockup signs off a page or a document: top left in a header, or centred at the foot. The eye alone goes where space is tight (favicon, avatar, the site header on a phone).",
    "Keep clear space on every side: a quarter of the logo's height for the mark and lockups, half the wordmark's height for the wordmark. Nothing else enters that box, the page edge included.",
    "Never smaller than the minimum height: the mark 24px, the lockup 32px, a division lockup 40px (below that the endorsement line stops reading).",
    "Dark grounds only: the page ink of the parent or of the division. There is no light version.",
    "A division always appears with the eye and the Bad Omen endorsement. The eye's red iris is corporate and never takes a division color.",
    "One logo per view. Do not repeat the lockup in the header and the body of the same screen.",
)
DOS = (
    "Read colors and type from tokens.css (var(--bo-...)); never paste a hex value into a page.",
    "Use the role tokens (--bo-role-text, --bo-role-link) in new components, so a division scope recolors them for free.",
    "Keep red for stamps, rules, the iris and one accent per view.",
    "Check a new text and background pair against WCAG AA (4.5:1, or 3:1 for large text and graphics) and add it to the contrast list in tokens.json.",
    "Bump the version in tokens.json with every change: patch for a fix, minor for a new token, major for a renamed or removed one.",
)
DONTS = (
    "Set body text in red, ash or the research green.",
    "Stretch, rotate, outline, recolor or add effects to the mark or lockups.",
    "Rebuild the wordmark in another typeface, or set a division name in anything but Pirata One in its lockup.",
    "Mix two divisions' palettes on one page.",
    "Edit tokens.css by hand: it is generated from tokens.json.",
)


def page(tokens):
    def lis(xs):
        return "".join(f"<li>{e(x)}</li>" for x in xs)

    divisions = "".join(division_panel(tokens, n) for n in tokens["divisions"])
    body = f"""<main id="main" class="kit">
<section class="kit-hero">
  <p class="kicker">Brand kit &middot; v{e(tokens['version'])}</p>
  <h1>The Bad Omen brand</h1>
  <p class="kit-lede">Bad Omen is the parent brand of bad.llc. Its divisions run on their own floors, and corporate signs off on each one. Everything here comes from one file of tokens.</p>
  <ul class="kit-links">
    <li><a href="/brand/tokens.json">tokens.json</a></li>
    <li><a href="/brand/tokens.css">tokens.css</a></li>
    <li><a href="/kit/v1/README.md">The Bad Omen kit v1</a></li>
  </ul>
</section>
<section class="kit-sec" id="logos">
  <h2>Logos and lockups</h2>
  {logo_cards(tokens)}
  <h3>Placement</h3>
  <ul class="kit-list">{lis(PLACEMENT)}</ul>
</section>
<section class="kit-sec" id="color">
  <h2>Color</h2>
  <p>Dark only. The parent palette is ink, bone and one red.</p>
  {swatches(tokens, None)}
  <h3>Roles</h3>
  {roles_table(tokens, None)}
  <h3>Contrast</h3>
  <p>Every text and background pair in the kit, checked against WCAG 2 AA. The ratios are computed from tokens.json when this page is built.</p>
  {contrast_table(tokens, None)}
</section>
<section class="kit-sec" id="type">
  <h2>Type</h2>
  <p>Pirata One for display only, Geist for text, Geist Mono for labels, Spectral for quotes. All OFL, all served from bad.llc.</p>
  {type_section(tokens)}
</section>
<section class="kit-sec" id="space">
  <h2>Spacing and sizes</h2>
  {space_section(tokens)}
</section>
<section class="kit-sec" id="divisions">
  <h2>Divisions</h2>
  {divisions}
</section>
<section class="kit-sec" id="rules">
  <h2>Do and don't</h2>
  <div class="kit-dodont">
    <div><h3>Do</h3><ul class="kit-list">{lis(DOS)}</ul></div>
    <div><h3>Don't</h3><ul class="kit-list">{lis(DONTS)}</ul></div>
  </div>
</section>
<section class="kit-sec" id="use">
  <h2>Using the tokens</h2>
  <p>On a page, after the kit's fonts:</p>
  <pre><code>&lt;link rel="stylesheet" href="/brand/tokens.css"&gt;
&lt;html lang="en" data-division="research"&gt;  &lt;!-- a division page --&gt;
.card {{ background: var(--bo-role-surface); color: var(--bo-role-text-body); }}</code></pre>
  <p>Elsewhere, vendor a pinned copy of <a href="/brand/tokens.json">tokens.json</a> and check its <code>version</code>. The schema is in the <a href="/brand/README.md">brand README</a>.</p>
</section>
</main>"""
    head = site.head("Brand kit | Bad Omen", "The Bad Omen brand kit: logos, color, type, spacing and the Bad Research division.",
                     "/brand/", "/img/og.png", body_class="kit-page", scripts=(), styles=("/brand/brand.css",))
    return head + body + site.foot("The brand kit. Corporate signed off on it.")


def build(root=ROOT):
    brand = root / "public" / "brand"
    tokens = load(brand / "tokens.json")
    return {
        brand / "tokens.css": css(tokens),
        brand / "brand.css": kit_css(tokens),
        brand / "index.html": page(tokens),
    }


def main():
    out = build()
    if "--check" in sys.argv:
        stale = [str(p.relative_to(ROOT)) for p, t in out.items() if not p.exists() or p.read_text(encoding="utf-8") != t]
        if stale:
            print("stale (run python3 tools/brand.py):", *stale)
            sys.exit(1)
        return
    for p, t in out.items():
        p.write_text(t, encoding="utf-8")
    print(f"wrote {len(out)} brand files")


if __name__ == "__main__":
    main()
