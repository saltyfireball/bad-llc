"""Exercise deploy staging and credential selection without network access (BAD-1421)."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parent.parent


class DeployTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.bin = self.root / "bin"
        self.bin.mkdir()
        # Isolate PATH so each hash implementation can be exercised independently.
        for name in ("bash", "dirname", "mktemp", "mkdir", "cp", "sed", "rm", "cut"):
            (self.bin / name).symlink_to(shutil.which(name))
        (self.bin / "python3").symlink_to(sys.executable)
        self.hash_tool = next(name for name in ("shasum", "sha256sum") if shutil.which(name))
        (self.bin / self.hash_tool).symlink_to(shutil.which(self.hash_tool))
        shutil.copy(ROOT / "deploy.sh", self.root / "deploy.sh")
        (self.root / "tools").mkdir()
        for name in ("works.py", "sections.py"):
            (self.root / "tools" / name).write_text("pass\n")
        shutil.copy(ROOT / "tools/withdrawn.py", self.root / "tools/withdrawn.py")
        (self.root / "tools/withdrawn.json").write_text('["/research/withdrawn-test/"]\n')
        (self.root / "tools/stamp_duet.py").write_text(
            "import pathlib, sys\n"
            "(pathlib.Path(sys.argv[1]) / 'stamped.txt').write_text('stamped')\n"
        )
        self.public = self.root / "public"
        self.public.mkdir()
        self.html = '<link href="/style.css"><script src="nav.js"></script>\n'
        (self.public / "index.html").write_text(self.html)
        for section in ("work", "projects", "news"):
            folder = self.public / section / "example"
            folder.mkdir(parents=True)
            (folder / "index.html").write_text(self.html)
            (folder.parent / "index.html").write_text(self.html)
        (self.public / "style.css").write_text("body { color: red; }\n")
        (self.public / "nav.js").write_text("// Navigation\n")
        self.env = os.environ.copy()
        for name in ("CLOUDFLARE_API_TOKEN", "SECRETS_PROJECT", "CASSANDRA_SECRETS_PROJECT", "DEPLOY_DRY_RUN"):
            self.env.pop(name, None)
        self.env.update(PATH=str(self.bin), TEST_ROOT=str(self.root))
        self.stub("secret", "import json\n(root / 'secret-args.json').write_text(json.dumps(sys.argv[1:]))\nprint('test-token')\n")
        self.stub("curl", "(root / 'curl-called').touch()\nprint('{}')\n")
        self.stub("jq", "sys.stdin.read()\nprint('test-account')\n")
        self.stub("npx", "import shutil\n"
                  "assert os.environ['CLOUDFLARE_API_TOKEN'] == 'test-token'\n"
                  "assert os.environ['CLOUDFLARE_ACCOUNT_ID'] == 'test-account'\n"
                  "assert sys.argv[1:5] == ['--yes', 'wrangler@4', 'pages', 'deploy']\n"
                  "assert sys.argv[5] == './public'\n"
                  "assert sys.argv[6:] == ['--project-name', 'bad-llc', '--branch', os.environ['TEST_BRANCH']]\n"
                  "middleware = Path('functions/_middleware.js').read_text()\n"
                  "assert '/research/withdrawn-test/' in middleware\n"
                  "assert not Path('public/functions').exists()\n"
                  "(root / 'uploaded-middleware.js').write_text(middleware)\n"
                  "shutil.copytree(sys.argv[5], root / 'uploaded')\n")

    def stub(self, name, body):
        path = self.bin / name
        path.write_text(f"#!{sys.executable}\nimport os, sys\nfrom pathlib import Path\n"
                        "root = Path(os.environ['TEST_ROOT'])\n" + body)
        path.chmod(0o755)

    def run_deploy(self, branch="main", **env):
        result = subprocess.run([str(self.bin / "bash"), str(self.root / "deploy.sh"), branch],
                                env=dict(self.env, TEST_BRANCH=branch, **env), text=True, capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("test-token", result.stdout + result.stderr)
        return result

    def test_dry_run_skips_credentials_and_network_and_cleans_stage(self):
        result = self.run_deploy(DEPLOY_DRY_RUN="1")
        self.assertIn("Dry run: staged 11 files in ", result.stdout)
        stage = result.stdout.strip().split(" files in ")[-1]
        self.assertFalse(Path(stage).exists())
        for name in ("secret-args.json", "curl-called", "uploaded"):
            self.assertFalse((self.root / name).exists(), name)

    def test_environment_token_bypasses_secret(self):
        self.run_deploy(CLOUDFLARE_API_TOKEN="test-token", SECRETS_PROJECT="ignored")
        self.assertFalse((self.root / "secret-args.json").exists())

    def test_preview_upload_finds_generated_functions(self):
        self.run_deploy(branch="preview", CLOUDFLARE_API_TOKEN="test-token")
        self.assertIn("export function onRequest", (self.root / "uploaded-middleware.js").read_text())

    def test_invalid_withdrawal_stops_before_credentials_or_upload(self):
        (self.root / "tools/withdrawn.json").write_text('["/work/wrong-section/"]')
        result = subprocess.run([str(self.bin / "bash"), str(self.root / "deploy.sh")],
                                env=self.env, text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("invalid withdrawn prefix", result.stderr)
        for name in ("secret-args.json", "curl-called", "uploaded"):
            self.assertFalse((self.root / name).exists(), name)

    def test_secret_project_precedence(self):
        cases = (({}, []),
                 ({"CASSANDRA_SECRETS_PROJECT": "cassandra-member"}, ["--project", "cassandra-member"]),
                 ({"SECRETS_PROJECT": "selected", "CASSANDRA_SECRETS_PROJECT": "ignored"}, ["--project", "selected"]))
        for env, project_args in cases:
            with self.subTest(env=env):
                shutil.rmtree(self.root / "uploaded", ignore_errors=True)
                self.run_deploy(**env)
                self.assertEqual(json.loads((self.root / "secret-args.json").read_text()),
                                 ["get", "CF_PAGES_TOKEN"] + project_args)

    def test_hash_tools_produce_identical_stage_without_backups(self):
        for tool in ("shasum", "sha256sum"):
            if not shutil.which(tool):
                continue
            with self.subTest(tool=tool):
                (self.bin / self.hash_tool).unlink()
                (self.bin / tool).symlink_to(shutil.which(tool))
                self.hash_tool = tool
                shutil.rmtree(self.root / "uploaded", ignore_errors=True)
                self.run_deploy(CLOUDFLARE_API_TOKEN="test-token")
                stage = self.root / "uploaded"
                expected = self.html
                for asset in ("style.css", "nav.js"):
                    digest = hashlib.sha256((self.public / asset).read_bytes()).hexdigest()[:12]
                    expected = expected.replace(asset + '"', f'{asset}?v={digest}"')
                for page in stage.rglob("*.html"):
                    self.assertEqual(page.read_text(), expected)
                self.assertEqual(list(stage.rglob("*.bak")), [])
                self.assertTrue((stage / "stamped.txt").is_file())
                self.assertEqual((self.public / "index.html").read_text(), self.html)
