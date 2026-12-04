"""Public copies only: paper HTML/PDF are prepared by Cassandra before review (BAD-1438).

The site never reads reports.slrm.dev or private state. Its pinned build wraps the
reviewed article in the same chrome as Bad News and builds a newest-first index.
"""
import json
from pathlib import Path
from datetime import date
from html import escape

import site_chrome as site

CSS = '''.research{max-width:52rem;margin:3rem auto;padding:0 1.2rem}.research h1{font-size:2.8rem}
.research h2,.research h3{margin-top:2rem}.research p,.research li{line-height:1.7}
.research pre{overflow:auto;padding:1rem;background:#eee;color:#111}.research img{max-width:100%}
.research table{border-collapse:collapse}.research td,.research th{padding:.4rem;border:1px solid #999}
.redacted{display:inline-block;width:5em;height:1em;background:#000;vertical-align:baseline}
.research-meta{font-family:monospace}.research-abstract{border-block:1px solid;padding:1rem 0}
@media print{.topbar,.bo-foot{display:none}.research{max-width:none}}'''


def build(root):
    public = root / 'public'
    papers = [json.loads(p.read_text()) for p in sorted((root / 'tools/research').glob('[!_]*.json'))]
    for paper in papers:
        date.fromisoformat(paper['published'])
    papers.sort(key=lambda p: (p['published'], p['slug']), reverse=True)
    out = {}
    def page(title, description, path, body):
        head = site.head(title, description, path, '/img/eye.svg', scripts=(), current='/research/')
        return head.replace('</head>', '<style>' + CSS + '</style></head>') + '<main id="main">' + body + '</main>' + site.foot('Bad Research. Published by Bad Omen.')
    for p in papers:
        folder = public / 'research' / p['slug']
        if not (folder / 'paper.pdf').is_file():
            raise ValueError('A research paper needs its reviewed PDF: ' + p['slug'])
        out[folder / 'index.html'] = page(p['headline'] + ' | Bad Research', p['abstract'],
                                         '/research/' + p['slug'] + '/', p['content_html'])
    cards = []
    for p in papers:
        cards.append('<article><h2><a href="/research/' + escape(p['slug']) + '/">' +
                     escape(p['headline']).replace('BADRESEARCHREDACTED', '<span class="redacted" role="img" aria-label="redacted"></span>') +
                     '</a></h2><p class="research-meta"><time>' + escape(p['published']) + '</time> | ' +
                     escape(', '.join(p['tags'])) + '</p><p>' +
                     escape(p['abstract']).replace('BADRESEARCHREDACTED', '<span class="redacted" role="img" aria-label="redacted"></span>') + '</p></article>')
    body = '<section class="research"><p class="kicker">The lab</p><h1>Bad Research</h1><p>Papers from Bad Omen.</p>'
    body += '\n'.join(cards) if cards else '<p>The first paper is on its way.</p>'
    out[public / 'research/index.html'] = page('Bad Research | Bad Omen', 'Papers from Bad Omen.', '/research/', body + '</section>')
    return out
