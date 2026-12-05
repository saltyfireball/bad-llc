"""Public copies only: paper HTML/PDF are prepared by Cassandra before review (BAD-1438).

The site never reads reports.slrm.dev or private state. Its pinned build wraps the
reviewed article in the same chrome as Bad News and builds a newest-first index.
"""
import json
import re
from pathlib import Path
from datetime import date
from html import escape, unescape

import site_chrome as site


def article_html(content):
    """Add scroll regions and numeric alignment to reviewed HTML, without changing copy."""
    # Older reviewed copies predate mistune's footnotes markup. Keep their
    # note IDs stable while adding list semantics and links back to each citation.
    references = {}
    def reference(match):
        number = match.group(1)
        refs = references.setdefault(number, [])
        ref_id = f'note-ref-{number}-{len(refs) + 1}'
        refs.append(ref_id)
        return f'<sup class="footnote-ref" id="{ref_id}"><a href="#note-{number}">[{number}]</a></sup>'
    content = re.sub(r'<sup><a href="#note-(\d+)">\[\d+\]</a></sup>', reference, content)

    def legacy_notes(match):
        def note(item):
            number, text = item.groups()
            links = ' '.join(f'<a class="footnote-backref" href="#{ref}" aria-label="Back to reference {number}">Back</a>'
                             for ref in references.get(number, []))
            if links and text.rstrip().endswith('</p>'):
                before, after = text.rsplit('</p>', 1)
                text = before + ' ' + links + '</p>' + after
            else:
                text += links
            return f'<li id="note-{number}">{text}</li>'
        notes = re.sub(r'<div id="note-(\d+)">\s*<p>\[\d+\]</p>(.*?)</div>', note, match.group(1), flags=re.S)
        return '<section class="footnotes" aria-label="Footnotes"><ol>' + notes + '</ol></section>'
    content = re.sub(r'<section>((?:\s*<div id="note-\d+">.*?</div>)+)\s*</section>', legacy_notes, content, flags=re.S)
    # Redactions are styled externally; old inline styling is blocked by CSP.
    content = re.sub(r'(<span class="redacted"[^>]*?) style="[^"]*"', r'\1', content)

    def table(match):
        markup = match.group(0)
        rows = re.findall(r'<tr\b[^>]*>(.*?)</tr>', markup, re.S)
        cells = [re.findall(r'<td\b[^>]*>(.*?)</td>', row, re.S) for row in rows]
        cells = [row for row in cells if row]
        numeric = set()
        if cells:
            for col in range(min(map(len, cells))):
                values = [unescape(re.sub(r'<[^>]*>', '', row[col])).strip() for row in cells]
                if all(re.fullmatch(r'[+-]?[\d,.]+(?:\s*[%A-Za-z]+)?', v) for v in values):
                    numeric.add(col)
        def row_markup(row):
            col = -1
            def cell(cell_match):
                nonlocal col
                col += 1
                return cell_match.group(0).replace('>', ' data-numeric="true">', 1) if col in numeric else cell_match.group(0)
            return re.sub(r'<t[dh]\b[^>]*>', cell, row.group(0))
        markup = re.sub(r'<tr\b[^>]*>.*?</tr>', row_markup, markup, flags=re.S)
        return '<div class="research-table" role="region" aria-label="Research results table" tabindex="0">' + markup + '</div>'
    return re.sub(r'<table\b[^>]*>.*?</table>', table, content, flags=re.S)


def build(root):
    public = root / 'public'
    papers = [json.loads(p.read_text()) for p in sorted((root / 'tools/research').glob('[!_]*.json'))]
    for paper in papers:
        date.fromisoformat(paper['published'])
    papers.sort(key=lambda p: (p['published'], p['slug']), reverse=True)
    out = {}
    def page(title, description, path, body):
        head = site.head(title, description, path, '/img/eye.svg', scripts=(), current='/research/', body_class='research-site')
        return head + '<main id="main" class="research-page">' + body + '</main>' + site.foot('Bad Research. Published by Bad Omen.')
    for p in papers:
        folder = public / 'research' / p['slug']
        if not (folder / 'paper.pdf').is_file():
            raise ValueError('A research paper needs its reviewed PDF: ' + p['slug'])
        out[folder / 'index.html'] = page(p['headline'] + ' | Bad Research', p['abstract'],
                                         '/research/' + p['slug'] + '/', article_html(p['content_html']))
    cards = []
    for p in papers:
        cards.append('<article class="research-card"><h2><a href="/research/' + escape(p['slug']) + '/">' +
                     escape(p['headline']).replace('BADRESEARCHREDACTED', '<span class="redacted" role="img" aria-label="redacted"></span>') +
                     '</a></h2><p class="research-meta"><time datetime="' + escape(p['published']) + '">' + escape(p['published']) + '</time> | ' +
                     escape(', '.join(p['tags'])) + '</p><p>' +
                     escape(p['abstract']).replace('BADRESEARCHREDACTED', '<span class="redacted" role="img" aria-label="redacted"></span>') + '</p></article>')
    body = '<section class="research research-index"><p class="kicker">The lab</p><h1>Bad Research</h1><p>Papers from Bad Omen.</p>'
    body += '\n'.join(cards) if cards else '<p>The first paper is on its way.</p>'
    out[public / 'research/index.html'] = page('Bad Research | Bad Omen', 'Papers from Bad Omen.', '/research/', body + '</section>')
    return out
