"""Regression coverage for the PTTime account header and latest attendance row."""
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


class PTTimeStatistics(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = json.loads((ROOT / "templates/pttime.org.har").read_text(encoding="utf-8"))
        cls.rules = cls.rows[-2]["rule"]["extract_variables"]

    def extract(self, body):
        values = {}
        for rule in self.rules:
            match = re.search(rule["re"], body)
            if match:
                values[rule["name"]] = match[1]
        return values

    def page(self, colon="：", ratio="1.50", uploaded="3.25TB", downloaded="2.17TB"):
        return f"""
            <td id="info_block"><a href="userdetails.php?id=42" class='EliteUser_Name'><b>Example</b></a>
            <span><font class="fwb">分享率{colon}</font>{ratio}</span>
            <span><font class='fwb'>上传{colon}</font>{uploaded}</span>
            <span><font class='fwb'> 下载{colon}</font>{downloaded}</span>
            <span><font class="fwb">魔力值(0魔力/小时)</font>
            [<a href="mybonus.php" class="fcb">使用&说明</a>]{colon}123456.7[<a href="attendance.php?type=list">签到详情</a>]</span></td>
            <h2>签到记录</h2><span>时间{colon}2026-12-14 01:02:03</span>
            <span>获得魔力值{colon}<b>600</b></span><span>连续天数{colon}<b>305</b>天</span><br>
            <span>时间{colon}2026-12-13 01:02:03</span><span>获得魔力值{colon}<b>500</b></span>
            <span>连续天数{colon}<b>304</b>天</span>
        """

    def test_current_header_extracts_all_fields(self):
        self.assertEqual(self.extract(self.page()), {
            "_name": "Example", "moli": "123456.7", "fxl": "1.50",
            "sc": "3.25TB", "xz": "2.17TB", "qd_time": "2026-12-14 01:02:03",
            "qd_moli": "600", "qd_lx_days": "305",
        })

    def test_ascii_colons_nested_markup_and_binary_units(self):
        body = self.page(colon=":", uploaded="12.5 GiB", downloaded="512 MiB")
        body = body.replace("</font>12.5", "</font>\n<b>12.5").replace(" GiB</span>", " GiB</b></span>")
        values = self.extract(body)
        self.assertEqual((values["sc"], values["xz"], values["moli"]), ("12.5 GiB", "512 MiB", "123456.7"))

    def test_zero_and_infinite_ratios(self):
        for ratio in ("0", "∞", "Inf", "无限", "&infin;"):
            with self.subTest(ratio=ratio):
                self.assertEqual(self.extract(self.page(ratio=ratio))["fxl"], ratio)

    def test_missing_latest_reward_does_not_use_previous_day(self):
        body = self.page().replace("获得魔力值：<b>600</b>", "记录待更新")
        self.assertNotIn("qd_moli", self.extract(body))
        self.assertEqual(self.extract(body)["qd_time"], "2026-12-14 01:02:03")

    def test_missing_stats_and_login_page_are_not_accepted_as_empty_logs(self):
        self.assertEqual(self.extract('<form action="takelogin.php">Login</form>'), {})
        log_url = self.rows[-1]["request"]["url"]
        for name in ("_name", "moli", "fxl", "sc", "xz", "qd_time", "qd_moli", "qd_lx_days"):
            self.assertIn("{{" + name + "|mandatory|urlencode}}", log_url)
        self.assertEqual(self.rows[-2]["rule"]["failed_asserts"], [{"from": "status", "re": "^(?!200$)"}])


if __name__ == "__main__":
    unittest.main()
