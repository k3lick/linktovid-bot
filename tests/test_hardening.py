"""Hardening tests: redaction, env loading, risk scan (stdlib only)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from hardening import (load_dotenv, redact, risk_scan, utc_now,
                       write_summary)


class HardeningTests(unittest.TestCase):
    def test_redact_common_secret_shapes(self):
        text = ("Authorization: Bearer abc.def-ghi sk-1234567890 "
                "ghp_abcdefghi github_pat_abcdefghij 123456789:"
                "AAHabcdefghijklmnopqrstuvwxyz012345")
        out = redact(text)
        for secret in ("abc.def-ghi", "sk-1234567890", "ghp_abcdefghi",
                       "github_pat_abcdefghij", "AAHabcdefghijklmnop"):
            self.assertNotIn(secret, out)
        self.assertIn("[REDACTED", out)

    def test_load_dotenv_never_overrides_real_env(self):
        with tempfile.TemporaryDirectory() as d:
            env = Path(d) / ".env"
            env.write_text("LINKTOVID_KEEP=from_file\nLINKTOVID_NEW=new\n")
            os.environ["LINKTOVID_KEEP"] = "from_env"
            os.environ.pop("LINKTOVID_NEW", None)
            try:
                load_dotenv(env)
                self.assertEqual(os.environ["LINKTOVID_KEEP"], "from_env")
                self.assertEqual(os.environ["LINKTOVID_NEW"], "new")
            finally:
                os.environ.pop("LINKTOVID_NEW", None)
                os.environ.pop("LINKTOVID_KEEP", None)

    def test_risk_scan_flags_and_does_not_write(self):
        with tempfile.TemporaryDirectory() as d:
            bad = Path(d) / "bad.py"
            bad.write_text("eval('1')\nshell=True\nverify=False\n")
            before = bad.read_text()
            labels = {f["label"] for f in risk_scan(d)}
            self.assertTrue({"eval", "shell_true", "tls_verify_disabled"} <= labels)
            self.assertEqual(bad.read_text(), before)

    def test_utc_now_and_summary(self):
        self.assertIn("T", utc_now())
        with tempfile.TemporaryDirectory() as d:
            p = write_summary(Path(d) / "s.json", {"ok": True})
            self.assertEqual(json.loads(p.read_text()), {"ok": True})

    def test_risk_scan_cli(self):
        with tempfile.TemporaryDirectory() as d:
            r = subprocess.run(
                [sys.executable, "hardening.py", d],
                capture_output=True, text=True,
                cwd=str(Path(__file__).resolve().parent.parent))
            self.assertIn(r.returncode, (0, 1))
            self.assertIn("report only", r.stdout)


if __name__ == "__main__":
    unittest.main()
