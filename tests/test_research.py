"""The public paper index and site chrome, with synthetic public copies only (BAD-1438)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import research
import site_chrome


class Research(unittest.TestCase):
    def test_empty_index_is_built_and_linked(self):
        pages = research.build(ROOT)
        index = pages[ROOT / 'public/research/index.html']
        self.assertIn('<h1>Bad Research</h1>', index)
        self.assertIn('href="/research/"', site_chrome.nav())
        self.assertIn('href="/research/"', site_chrome.foot_nav())
        self.assertNotIn('reports.slrm.dev', index)

    def test_research_uses_external_styles_under_production_csp(self):
        page = research.build(ROOT)[ROOT / 'public/research/index.html']
        self.assertIn('class="research-page"', page)
        self.assertIn('href="/style.css"', page)
        self.assertNotIn('<style>', page)
        self.assertIn("style-src 'self'", (ROOT / 'public/_headers').read_text())

    def test_reviewed_table_and_mistune_footnotes_are_unchanged(self):
        content = (
            '<h2>3. Results</h2><table><thead><tr><th>Minutes</th>'
            '<th>Temperature (C)</th><th>Intent</th></tr></thead><tbody>'
            '<tr><td>0</td><td>88</td><td>Letting it cool</td></tr>'
            '<tr><td>120</td><td>22</td><td>Oh no</td></tr></tbody></table>'
            '<p>Late.<sup class="footnote-ref" id="fnref-1"><a href="#fn-1">1</a></sup></p>'
            '<section class="footnotes"><ol><li id="fn-1"><p>Consumed anyway.'
            '<a href="#fnref-1" class="footnote">Back</a></p></li></ol></section>'
            '<p><a href="paper.pdf" download>Download PDF</a></p>'
        )
        rendered = research.article_html(content)
        self.assertEqual(content, rendered)

    def test_legacy_reviewed_footnotes_are_unchanged(self):
        content = ('<p>Late<sup><a href="#note-1">[1]</a></sup> again'
                   '<sup><a href="#note-1">[1]</a></sup></p>'
                   '<section><div id="note-1"><p>[1]</p><p>Consumed anyway.</p></div></section>')
        rendered = research.article_html(content)
        self.assertEqual(content, rendered)

    def test_built_article_preserves_reviewed_html_verbatim(self):
        content = (
            '<article class="research"><h1>Reviewed paper</h1>\n'
            '<table><thead><tr><th>Minutes</th><th>Temperature</th></tr></thead>\n'
            '<tbody><tr><td>120</td><td>22</td></tr></tbody></table>\n'
            '<p>Late.<sup class="footnote-ref" id="fnref-1"><a href="#fn-1">1</a></sup></p>\n'
            '<section class="footnotes"><ol><li id="fn-1"><p>Consumed anyway.'
            '<a href="#fnref-1" class="footnote">Back</a></p></li></ol></section>\n'
            '<span class="redacted" style="width:2.4em"></span></article>'
        )
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'tools/research').mkdir(parents=True)
            folder = root / 'public/research/reviewed-paper'
            folder.mkdir(parents=True)
            (folder / 'paper.pdf').write_bytes(b'%PDF-synthetic')
            paper = dict(slug='reviewed-paper', headline='Reviewed paper', published='2026-12-05',
                         abstract='Abstract', tags=['study'], content_html=content)
            (root / 'tools/research/reviewed-paper.json').write_text(json.dumps(paper))
            built = research.build(root)[folder / 'index.html']
            self.assertIn(content.encode('utf-8'), built.encode('utf-8'))
            self.assertEqual(built.split(content), [
                site_chrome.head('Reviewed paper | Bad Research', 'Abstract',
                                 '/research/reviewed-paper/', '/img/eye.svg', scripts=(),
                                 current='/research/', body_class='research-site', division='research') +
                '<main id="main" class="research-page">',
                '</main>' + site_chrome.foot('Bad Research. Published by Bad Omen.'),
            ])

    def test_newest_first_metadata_paper_and_pdf_required(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / 'tools/research').mkdir(parents=True)
            for i, date in enumerate(['2026-12-01', '2026-12-03', '2026-12-02']):
                slug = f'paper-{i}'
                folder = root / 'public/research' / slug
                folder.mkdir(parents=True)
                (folder / 'paper.pdf').write_bytes(b'%PDF-synthetic')
                paper = dict(slug=slug, headline=f'Paper {i}', published=date, abstract=f'Abstract {i}',
                             tags=['systems', 'study'], content_html='<article><h1>Paper</h1><pre>code</pre><span class="redacted" aria-label="redacted"></span></article>')
                (root / 'tools/research' / f'0{i}-{slug}.json').write_text(json.dumps(paper))
            pages = research.build(root)
            index = pages[root / 'public/research/index.html']
            self.assertLess(index.index('Paper 1'), index.index('Paper 2'))
            self.assertLess(index.index('Paper 2'), index.index('Paper 0'))
            for i in range(3):
                self.assertIn(f'Abstract {i}', index)
            self.assertIn('systems, study', index)
            self.assertIn('2026-12-03', index)
            self.assertIn('<pre>code</pre>', pages[root / 'public/research/paper-0/index.html'])
            (root / 'public/research/paper-0/paper.pdf').unlink()
            with self.assertRaises(ValueError):
                research.build(root)


if __name__ == '__main__':
    unittest.main()
