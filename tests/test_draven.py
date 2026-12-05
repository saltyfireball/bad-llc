"""BAD-1497: revealing Draven must not grow or cover the footer.

Set DRAVEN_SCREENSHOTS to a directory to save the three requested viewport images.
"""
import functools
import http.server
import json
import os
from pathlib import Path
import unittest
import threading

from test_mobile_layout import PUBLIC, sync_playwright


def serve(folder):
    class QuietHandler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    handler = functools.partial(QuietHandler, directory=str(folder))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server

MEASURE = """() => {
  const raven = document.querySelector('.perch');
  const r = raven.getBoundingClientRect();
  const intersects = b => r.left < b.right && r.right > b.left &&
    r.top < b.bottom && r.bottom > b.top;
  const covered = [];
  for (const e of document.querySelectorAll('footer a, footer p, button.nope')) {
    let boxes;
    if (e.tagName === 'P') {
      const range = document.createRange();
      range.selectNodeContents(e);
      boxes = [...range.getClientRects()];
    } else boxes = [e.getBoundingClientRect()];
    if (boxes.some(intersects)) covered.push(e.textContent);
  }
  const footer = document.querySelector('footer').getBoundingClientRect();
  return {height: document.documentElement.scrollHeight,
    width: document.documentElement.scrollWidth, covered,
    inside: r.left >= 0 && r.right <= innerWidth && r.top >= 0 && r.bottom <= innerHeight,
    inFooter: r.left >= footer.left && r.right <= footer.right &&
      r.top >= footer.top && r.bottom <= footer.bottom,
    raven: {x: r.x, y: r.y, width: r.width, height: r.height}};
}"""


@unittest.skipIf(sync_playwright is None, 'playwright is not installed')
class DravenTest(unittest.TestCase):
    def test_footer_perch(self):
        server = serve(PUBLIC)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch()
                try:
                    for motion in ('no-preference', 'reduce'):
                        for width, height in ((1440, 900), (1500, 900), (390, 844)):
                            with self.subTest(motion=motion, width=width):
                                page = browser.new_page(viewport={'width': width, 'height': height},
                                                        reduced_motion=motion)
                                page.goto(f'http://127.0.0.1:{server.server_address[1]}/')
                                page.evaluate('document.fonts.ready')
                                # Keep measurements deterministic while retaining the raven animation.
                                page.add_style_tag(content='html { scroll-behavior: auto !important; }')
                                page.locator('button.nope').scroll_into_view_if_needed()
                                before = page.evaluate('document.documentElement.scrollHeight')
                                for click in range(1, 6):
                                    page.locator('button.nope').click()
                                    if click < 3:
                                        continue
                                    page.locator('.perch').evaluate('(e) => e.decode()')
                                    page.wait_for_timeout(550)
                                    page.evaluate('window.scrollTo(0, document.documentElement.scrollHeight)')
                                    result = page.evaluate(MEASURE)
                                    self.assertEqual(before, result['height'], result)
                                    self.assertEqual(width, result['width'], result)
                                    self.assertTrue(result['inside'], result)
                                    self.assertTrue(result['inFooter'], result)
                                    self.assertEqual([], result['covered'], result)
                                    if click == 3:
                                        print(json.dumps(dict(viewport=f'{width}x{height}', motion=motion,
                                                              before=before, **result)))
                                        folder = os.environ.get('DRAVEN_SCREENSHOTS')
                                        if folder and motion == 'no-preference':
                                            Path(folder).mkdir(parents=True, exist_ok=True)
                                            page.screenshot(path=str(Path(folder) / f'draven-{width}x{height}.png'))
                                page.close()
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server.server_close()
