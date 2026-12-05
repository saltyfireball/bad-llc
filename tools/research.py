"""Public copies only: paper HTML/PDF are prepared by Cassandra before review (BAD-1438).

The site never reads reports.slrm.dev or private state. Its pinned build wraps the
reviewed article in the same chrome as Bad News and builds a newest-first index.
"""
import json
from pathlib import Path
from datetime import date
from html import escape

import site_chrome as site


def article_html(content):
    """Keep the reviewed HTML verbatim for the publisher composition check."""
    return content


def build(root):
    public = root / 'public'
    papers = [json.loads(p.read_text()) for p in sorted((root / 'tools/research').glob('[!_]*.json'))]
    for paper in papers:
        date.fromisoformat(paper['published'])
    papers.sort(key=lambda p: (p['published'], p['slug']), reverse=True)
    out = {}
    def page(title, description, path, body):
        head = site.head(title, description, path, '/img/eye.svg', scripts=(), current='/research/', body_class='research-site', division='research')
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
