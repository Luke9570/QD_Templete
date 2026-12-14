"""Cover NodeLoc 3 state and authentication responses."""
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class NodeLoc(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads((ROOT / "templates/nodeloc.com.har").read_text(encoding="utf-8"))

    def accepts(self, row, content, status=200):
        response = {"content": content, "status": str(status)}
        rule = row["rule"]
        return any(re.search(r["re"], response[r["from"]]) for r in rule["success_asserts"]) and not any(
            re.search(r["re"], response[r["from"]]) for r in rule["failed_asserts"])

    def test_state_retains_false_and_zero_values(self):
        body = json.dumps({"checked_in_today": False, "days": ["2024-01-01"], "streak": 0, "today_points": 1, "total": 42})
        self.assertTrue(self.accepts(self.rows[0], body))
        values = {r["name"]: re.search(r["re"], body)[1] for r in self.rows[0]["rule"]["extract_variables"]}
        self.assertEqual(values, {"was_checked_in_today": "false"})
        values = {r["name"]: re.search(r["re"], body)[1] for r in self.rows[4]["rule"]["extract_variables"]}
        self.assertEqual(values, {"checked_in_today": "false", "streak": "0", "today_points": "1", "total": "42"})
        self.assertFalse(self.accepts(self.rows[4], body))

    def test_final_state_requires_checked_today(self):
        body = '{"checked_in_today":true,"streak":1,"today_points":1,"total":43}'
        self.assertTrue(self.accepts(self.rows[4], body))
        for status in (302, 401, 403, 429, 500):
            self.assertFalse(self.accepts(self.rows[4], body, status))

    def test_post_requires_a_reward_and_rejects_reauthentication(self):
        self.assertTrue(self.accepts(self.rows[2], '{"points":1,"balance":1234}'))
        for body in ('{"error":{"code":"reauth_required"}}', '<html>Log in</html>', '{"success":false}'):
            self.assertFalse(self.accepts(self.rows[2], body))

    def test_cookies_are_only_sent_to_nodeloc(self):
        for row in self.rows:
            if any(h["name"].lower() == "cookie" for h in row["request"]["headers"]):
                self.assertEqual(row["request"]["url"], "https://www.nodeloc.com/api/v1/checkin")
        self.assertFalse(self.accepts(self.rows[0], '<title>Just a moment...</title>'))


if __name__ == "__main__":
    unittest.main()
