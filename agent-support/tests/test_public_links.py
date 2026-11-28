import importlib.util
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location(
    "aimlquant_public_links_validator", ROOT / "agent-support/scripts/validate-site.py"
)
validator = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = validator
SPEC.loader.exec_module(validator)


class PublicLinksTest(unittest.TestCase):
    def test_private_services_are_rejected_in_html_and_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = Path(tmp)
            (site / "assets").mkdir()
            (site / ".nojekyll").touch()
            (site / "assets/site.css").touch()
            (site / "index.html").write_text(
                '<a href="https://paper&#46;restful3.store/viewer/">자료</a>', encoding="utf-8"
            )
            (site / "catalog.json").write_text(
                '{"link": "https://workspace.example.ts.net/"}', encoding="utf-8"
            )
            errors = []
            validator.validate_files(site, errors)
            self.assertEqual(len(errors), 2)
            self.assertTrue(all("private service reference" in error for error in errors))

    def test_internal_navigation_is_rejected(self):
        errors = []
        validator.validate_reference(
            Path("index.html"), Path("."), "a", "href", "https://localhost:9999/", errors, []
        )
        self.assertEqual(len(errors), 1)
        self.assertIn("internal link", errors[0])
