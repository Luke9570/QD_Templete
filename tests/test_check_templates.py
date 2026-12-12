"""Offline regression tests using synthetic templates and temporary files."""

import json
import tempfile
import unittest
from pathlib import Path

from tools.check_templates import check_repository


class TemplateChecks(unittest.TestCase):
    def setUp(self):
        self.workspace = tempfile.TemporaryDirectory()
        self.addCleanup(self.workspace.cleanup)
        self.root = Path(self.workspace.name)
        (self.root / "templates").mkdir()
        self.index = {"version": "20261212", "har": {}}

    def write_json(self, name, value):
        (self.root / name).write_text(
            json.dumps(value, ensure_ascii=False, indent=4), encoding="utf-8"
        )

    def add_template(self):
        self.write_json("templates/demo.har", [{
            "request": {"method": "POST", "url": "api://util/unicode"},
            "rule": {},
        }])
        self.index["har"]["測試站點"] = {
            "name": "測試站點",
            "filename": "templates/demo.har",
            "version": "20261212",
            "date": "2026-12-12 12:00:00",
        }

    def check(self):
        self.write_json("tpls_history.json", self.index)
        return check_repository(self.root)

    def test_empty_repository_is_valid(self):
        self.assertEqual(self.check(), ([], 0))

    def test_qd_internal_url_and_unicode_name_are_valid(self):
        self.add_template()
        self.assertEqual(self.check(), ([], 1))

    def test_browser_har_needs_conversion(self):
        self.add_template()
        self.write_json("templates/demo.har", {"log": {"entries": []}})
        errors, _ = self.check()
        self.assertTrue(any("QD request list" in error for error in errors))

    def test_missing_request_url_is_reported(self):
        self.add_template()
        self.write_json("templates/demo.har", [{"request": {"method": "GET"}}])
        errors, _ = self.check()
        self.assertTrue(any("request.url" in error for error in errors))

    def test_unindexed_and_missing_templates_are_reported(self):
        self.add_template()
        self.index["har"]["測試站點"]["filename"] = "templates/missing.har"
        errors, _ = self.check()
        self.assertTrue(any("does not exist" in error for error in errors))
        self.assertTrue(any("missing index entry" in error for error in errors))

    def test_index_cannot_reference_private_files(self):
        self.add_template()
        entry = self.index["har"]["測試站點"]
        for filename in ("local/private.har", "templates/../local/private.har"):
            with self.subTest(filename=filename):
                entry["filename"] = filename
                errors, _ = self.check()
                self.assertTrue(any("inside templates/" in error for error in errors))

    def test_malformed_json_reports_location_without_contents(self):
        self.add_template()
        (self.root / "templates/demo.har").write_text(
            '[{"private": "synthetic-private-value",}]', encoding="utf-8"
        )
        errors, _ = self.check()
        self.assertTrue(any("invalid JSON at line" in error for error in errors))
        self.assertNotIn("synthetic-private-value", "\n".join(errors))

    def test_invalid_versions_and_stale_inline_content_are_reported(self):
        self.add_template()
        self.index["version"] = "20260230"
        self.index["har"]["測試站點"]["content"] = "stale-encoded-content"
        errors, _ = self.check()
        self.assertTrue(any("valid yyyymmdd" in error for error in errors))
        self.assertTrue(any("omit inline content" in error for error in errors))

    def test_duplicate_keys_and_non_finite_values_are_rejected(self):
        self.add_template()
        for text in ('[{"request": {}, "request": {}}]', '[NaN]'):
            with self.subTest(text=text):
                (self.root / "templates/demo.har").write_text(text, encoding="utf-8")
                errors, _ = self.check()
                self.assertTrue(any("duplicate keys or non-finite" in e for e in errors))


if __name__ == "__main__":
    unittest.main()
