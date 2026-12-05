"""Withdrawal list validation and generated Pages middleware behavior (BAD-1496)."""
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent
SPEC = importlib.util.spec_from_file_location("withdrawn", ROOT / "tools/withdrawn.py")
withdrawn = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(withdrawn)


class WithdrawnTest(unittest.TestCase):
    def test_list_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "withdrawn.json"
            for prefixes in ([], ["/research/example/", "/news/example/"]):
                source.write_text(json.dumps(prefixes))
                self.assertEqual(withdrawn.load(source), prefixes)
            for prefixes in ({}, None, "/research/example/", [1], [None],
                             ["/work/example/"], ["research/example/"],
                             ["/research/example"], ["/research/../example/"],
                             ["/news/caf\u00e9/"], ["/news/bad\n/"],
                             ["/news/example/?x/"], ["/news/example/#x/"],
                             ["/news/%2e%2e/"], ["/news/back\\slash/"]):
                with self.subTest(prefixes=prefixes):
                    source.write_text(json.dumps(prefixes))
                    with self.assertRaises(ValueError):
                        withdrawn.load(source)
            source.write_text("not json")
            with self.assertRaises(ValueError):
                withdrawn.load(source)

    def test_generated_middleware(self):
        with tempfile.TemporaryDirectory() as tmp:
            stage = Path(tmp)
            source = stage / "withdrawn.json"
            source.write_text('["/research/example/", "/news/old-story/"]')
            withdrawn.build(stage, source)
            generated = stage / "functions/_middleware.js"
            text = generated.read_text(encoding="ascii")
            self.assertIn("This item was withdrawn.", text)
            self.assertNotIn("<script", text)
            self.assertIn('"Cache-Control": "no-store"', text)
            if not shutil.which("node"):
                self.assertIn('path === prefix.slice(0, -1) || path.startsWith(prefix)', text)
                self.assertIn("return next();", text)
                return
            module = stage / "middleware.mjs"
            module.write_text(text)
            empty = stage / "empty.mjs"
            empty.write_text(withdrawn.middleware([]))
            script = r"""
import assert from 'node:assert/strict';
const { onRequest } = await import(process.argv[2]);
const { onRequest: emptyList } = await import(process.argv[3]);
for (const path of ['/research/example/', '/news/old-story/paper.pdf', '/']) {
  const downstream = new Response('unchanged');
  assert.equal(emptyList({ request: new Request('https://example.com' + path),
    next() { return downstream; } }), downstream);
}
for (const prefix of ['/research/example/', '/news/old-story/']) {
  for (const suffix of ['', 'index.html', 'paper.pdf', 'art.svg', 'nested/art.svg', '?v=old']) {
    for (const method of ['GET', 'HEAD', 'POST']) {
      const response = onRequest({
        request: new Request('https://example.com' + prefix + suffix, { method }),
        next() { assert.fail('Withdrawn request reached static assets'); }
      });
      assert.equal(response.status, 410);
      assert.equal(response.statusText, 'Gone');
      assert.equal(response.headers.get('Cache-Control'), 'no-store');
      assert.equal(response.headers.get('Content-Type'), 'text/html; charset=utf-8');
      const body = await response.text();
      if (method === 'HEAD') assert.equal(body, '');
      else assert.match(body, /This item was withdrawn\./);
    }
  }
  assert.equal(onRequest({ request: new Request('https://example.com' + prefix.slice(0, -1)),
    next() { assert.fail('Slashless page reached static assets'); } }).status, 410);
}
for (const path of ['/', '/research/', '/news/', '/work/example/', '/research/example-other/',
                    '/news/old-story-other/', '/research/other/paper.pdf', '/style.css']) {
  const request = new Request('https://example.com' + path);
  const downstream = Promise.resolve(new Response('unchanged', { status: 201 }));
  let calls = 0;
  assert.equal(onRequest({ request, next() { calls++; return downstream; } }), downstream);
  assert.equal(calls, 1);
}
"""
            result = subprocess.run(["node", "--input-type=module", "-", module.as_uri(), empty.as_uri()],
                                    input=script, capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
