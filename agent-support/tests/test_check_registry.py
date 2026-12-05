from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "check_registry.py"


class RegistryCheckTest(unittest.TestCase):
    def test_reports_invalid_toml_and_conflict_marker(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            registry = root / "agent-support" / "sessions.toml"
            registry.parent.mkdir()
            registry.write_text("date = 2026-12-05\nbroken = ?\n", encoding="utf-8")
            (root / "conflict.txt").write_text("intact\n<<<<<<< HEAD\n", encoding="utf-8")
            subprocess.run(["git", "init", "-q"], cwd=root, check=True)
            subprocess.run(["git", "add", "."], cwd=root, check=True)

            result = subprocess.run(
                [sys.executable, str(SCRIPT)],
                cwd=root,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("agent-support/sessions.toml:2:", result.stderr)
            self.assertIn("conflict.txt:2:<<<<<<< HEAD", result.stderr)
