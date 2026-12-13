"""Check current-member UID discovery against synthetic login and guest pages."""

import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class AutomaticUID(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.templates = {
            site: json.loads((ROOT / f"templates/{site}.har").read_text(encoding="utf-8"))
            for site in ("pttime.org", "javbus.com")
        }

    def evaluate_discovery(self, site, body, status=200):
        rule = self.templates[site][0]["rule"]
        response = {"content": body, "status": str(status)}
        success = any(
            re.search(r["re"], response[r["from"]]) for r in rule["success_asserts"]
        ) and not any(
            re.search(r["re"], response[r["from"]]) for r in rule["failed_asserts"]
        )
        extracted = {}
        for r in rule["extract_variables"]:
            match = re.search(r["re"], response[r["from"]])
            if match:
                extracted[r["name"]] = match[1]
        return bool(success), extracted

    def test_pttime_uses_current_member_instead_of_community_links(self):
        body = """
            <a href="userdetails.php?id=99" class="VIP_Name">Featured member</a>
            <td class="text" id="info_block">
                <a class="User_Name" href="userdetails.php?id=42"><b>Me</b></a>
                <a href="logout.php">Logout</a>
            </td>
            <a href="userdetails.php?id=77" class="User_Name">Another member</a>
        """
        self.assertEqual(self.evaluate_discovery("pttime.org", body), (True, {"uid": "42"}))

    def test_pttime_accepts_header_attribute_order_and_relative_or_absolute_links(self):
        for href in ("userdetails.php?id=42", "/userdetails.php?id=42",
                     "https://www.pttime.org/userdetails.php?id=42&amp;foo=1"):
            with self.subTest(href=href):
                body = f"""<div id='info_block' class='text'>
                    <a href='{href}' title='Account' class='VIP_Name'><b>Me</b></a></div>"""
                self.assertEqual(self.evaluate_discovery("pttime.org", body), (True, {"uid": "42"}))

    def test_pttime_does_not_use_links_outside_the_account_header(self):
        for block in ("<div id='info_block'>Login</div>",
                      "<td id='info_block'>Login</td>",
                      "<table id='info_block'>Login</table>"):
            body = block + '<a class="User_Name" href="userdetails.php?id=99">Another user</a>'
            self.assertEqual(self.evaluate_discovery("pttime.org", body), (False, {}))

    def test_pttime_rejects_missing_login_region_or_invalid_member_ids(self):
        for body in (
            '<a class="User_Name" href="userdetails.php?id=99">Public member</a>',
            "<title>Log in</title><form action='takelogin.php'>Login</form>",
            '<title>Just a moment...</title>',
            "<td data-id='info_block'><a class='User_Name' href='userdetails.php?id=99'>Other</a></td>",
            "<td id='info_block'><a data-class='User_Name' href='userdetails.php?id=99'>Other</a></td>",
            "<td id='info_block'><a class='User_Name' data-href='userdetails.php?id=99'>Other</a></td>",
            "<td id='info_block'><a class='User_Name' href='userdetails.php?id=0'>Guest</a></td>",
            "<td id='info_block'><a class='User_Name' href='userdetails.php?id=42abc'>Invalid</a></td>",
        ):
            with self.subTest(body=body):
                self.assertEqual(self.evaluate_discovery("pttime.org", body), (False, {}))

    def test_javbus_uses_the_login_uid_instead_of_profile_links(self):
        for quote in ("'", '"'):
            body = f"""<html><head><script src="common.js"></script>
                <script type="text/javascript">var STYLEID = '1', discuz_uid = {quote}42{quote}, cookiepre = 'test_';</script>
                </head><body><a href="home.php?mod=space&amp;uid=99">Another member</a></body></html>"""
            with self.subTest(quote=quote):
                self.assertEqual(self.evaluate_discovery("javbus.com", body), (True, {"uid": "42"}))

    def test_javbus_ignores_member_content_outside_the_page_head(self):
        for head in ("<head><script>var discuz_uid = '0';</script></head>", "<head></head>"):
            body = head + """<body><script>var discuz_uid = '99';</script>
                <a href="home.php?mod=space&amp;uid=99">Public member</a></body>"""
            self.assertEqual(self.evaluate_discovery("javbus.com", body), (False, {}))

    def test_javbus_rejects_guest_challenge_and_missing_uid(self):
        for body in (
            "<head><script>var discuz_uid = '0';</script></head>",
            "<head><script>var discuz_uid = '';</script></head>",
            "<head><script>var discuz_uid = '42abc';</script></head>",
            "<head><title>Just a moment...</title></head>",
            "<head><title>Driver verification</title></head>",
            "<head></head><form action='member.php?mod=logging'>Login</form>",
        ):
            with self.subTest(body=body):
                self.assertEqual(self.evaluate_discovery("javbus.com", body), (False, {}))

    def test_non_200_status_stops_even_when_uid_is_present(self):
        bodies = {
            "pttime.org": "<td id='info_block'><a class='User_Name' href='userdetails.php?id=42'>Me</a></td>",
            "javbus.com": "<head><script>var discuz_uid = '42';</script></head>",
        }
        for site, body in bodies.items():
            for status in (302, 403, 404, 500):
                with self.subTest(site=site, status=status):
                    self.assertFalse(self.evaluate_discovery(site, body, status)[0])


if __name__ == "__main__":
    unittest.main()
