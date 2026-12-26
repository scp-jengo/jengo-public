"""End-to-end tests for jengo.py (stdlib unittest): python -m unittest discover -s tests"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
IGNORE = shutil.ignore_patterns(".git", "base", "starter", "tools", "docs", "__pycache__", "tests")


def jengo(root: Path, *args):
    return subprocess.run([sys.executable, str(root / "jengo-public" / "jengo.py"), *args], capture_output=True, text=True)


class InstallerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="jengo-test-"))
        shutil.copytree(REPO, self.tmp / "jengo-public", ignore=IGNORE)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_install_creates_working_layout_and_doctor_is_healthy(self):
        r = jengo(self.tmp, "install", "--tenant", "acme", "--name", "Acme", "--type", "organization", "--agent", "both")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        t = self.tmp / "jengo-acme-private"
        for f in ("CORE_IDENTITY.md", "inheritance-chain.yaml", "state/consciousness-startup.json", "logs/reflection.log.md", ".gitignore"):
            self.assertTrue((t / f).exists(), f)
        self.assertTrue((self.tmp / "CLAUDE.md").exists() and (self.tmp / "AGENTS.md").exists())
        self.assertTrue((t / ".git" / "hooks" / "pre-commit").exists())
        meta = json.loads((self.tmp / ".jengo" / "install.json").read_text(encoding="utf-8"))
        self.assertEqual(meta["tenant"], "acme")
        self.assertNotIn("FAIL", jengo(self.tmp, "doctor").stdout)

    def test_install_is_idempotent_and_keeps_user_edits(self):
        jengo(self.tmp, "install", "--tenant", "acme", "--agent", "claude")
        ci = self.tmp / "jengo-acme-private" / "CORE_IDENTITY.md"
        ci.write_text("MY OWN IDENTITY\n", encoding="utf-8")
        r = jengo(self.tmp, "install", "--tenant", "acme", "--agent", "claude")
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(ci.read_text(encoding="utf-8"), "MY OWN IDENTITY\n")

    def test_bad_tenant_name_rejected(self):
        r = jengo(self.tmp, "install", "--tenant", "Bad-Name")
        self.assertNotEqual(r.returncode, 0)

    def test_doctor_detects_broken_entry_file(self):
        jengo(self.tmp, "install", "--tenant", "acme", "--agent", "claude")
        (self.tmp / "jengo-public" / "system-public" / "rules" / "GIT_SAFETY.md").unlink()
        out = jengo(self.tmp, "doctor")
        self.assertEqual(out.returncode, 1)
        self.assertIn("FAIL", out.stdout)

    def test_scan_flags_secret_and_respects_allow_marker_and_placeholders(self):
        d = self.tmp / "scan"
        d.mkdir()
        (d / "bad.py").write_text('API_KEY = "sk-' + "a" * 30 + '"\n', encoding="utf-8")
        self.assertEqual(jengo(self.tmp, "scan", str(d)).returncode, 1)
        (d / "bad.py").write_text('API_KEY = "sk-' + "a" * 30 + '"  # jengo-allow-secret\n', encoding="utf-8")
        (d / "ok.js").write_text("apiKey: 'YOUR_API_KEY_HERE_123',\n", encoding="utf-8")
        self.assertEqual(jengo(self.tmp, "scan", str(d)).returncode, 0)
        (d / ".env").write_text("X=1\n", encoding="utf-8")
        self.assertEqual(jengo(self.tmp, "scan", str(d)).returncode, 1)


if __name__ == "__main__":
    unittest.main()
