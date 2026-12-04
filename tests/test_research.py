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
