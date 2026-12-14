"""Cover Enshan's current account header and space statistics."""
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class Enshan(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads((ROOT / "templates/right.com.cn.har").read_text(encoding="utf-8"))

    def extract(self, row, body):
        return {
            rule["name"]: match[1]
            for rule in row["rule"]["extract_variables"]
            if (match := re.search(rule["re"], body))
        }

    def test_current_account_header_and_group(self):
        body = """<head><script>var discuz_uid = '42';</script></head>
            <a href="space-uid-99.html">Another member</a>
            <div id="um"><strong class="vwmy"><a href="space-uid-42.html">Example</a></strong>
            <a href="home.php?ac=usergroup" id="g_upmine" class="showmenu">用户组: 初级会员</a></div>"""
        self.assertEqual(self.extract(self.rows[0], body), {
            "uid": "42", "user": "Example", "group": "初级会员",
        })

    def test_space_statistics_accept_ascii_or_fullwidth_colon(self):
        for colon in (":", "："):
            body = '<li>恩山币' + colon + ' <a href="home.php?ac=credit">1,234</a><li>好友: --</li>'
            self.assertEqual(self.extract(self.rows[1], body), {"enshan_coin": "1,234"})

    def test_guest_challenge_and_removed_plugin_are_not_successes(self):
        for row in self.rows[:2]:
            for body in ("<html>CF_APP_WAF waf-nc-h5-mask</html>", "插件不存在或已关闭", "<form>登录</form>"):
                success = any(re.search(rule["re"], body) for rule in row["rule"]["success_asserts"])
                failed = any(
                    re.search(rule["re"], body)
                    for rule in row["rule"]["failed_asserts"] if rule["from"] == "content"
                )
                self.assertFalse(success and not failed)
        self.assertNotIn("mycenter=1", self.rows[1]["request"]["url"])
        self.assertTrue(all(row["request"]["method"] == "GET" for row in self.rows))


if __name__ == "__main__":
    unittest.main()
