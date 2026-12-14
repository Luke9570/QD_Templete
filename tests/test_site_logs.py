"""Regression checks for account statistics and concise reward logs."""
import json
from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]


def extract(rule, body):
    values = {}
    for item in rule["extract_variables"]:
        match = re.search(item["re"], body)
        if match:
            values[item["name"]] = match[1]
    return values


class SiteLogs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.car = json.loads((ROOT / "templates/carpt.net.har").read_text(encoding="utf-8"))
        cls.nai = json.loads((ROOT / "templates/naiq.cc.har").read_text(encoding="utf-8"))
        cls.south = json.loads((ROOT / "templates/white-plus.net.har").read_text(encoding="utf-8"))

    def test_carpt_ascii_colons_with_current_header_markup(self):
        body = """<a href="userdetails.php?id=42"><b>Example</b></a>
            <font class='color_bonus'>魔力值 </font>[<a href="mybonus.php">使用</a>]: 654,321.0 <a href="attendance.php">签到</a>
            <font class="color_ratio">分享率:</font> 2.014 <font class='color_uploaded'>上传量:</font> 766.58 GB
            <font class='color_downloaded'> 下载量:</font> 380.67 GB <font>当前活动:</font>
            <p>这是您的第 <b>303</b> 次签到，已连续签到 <b>303</b> 天，本次签到获得 <b>1000</b> 个魔力值。</p>"""
        expected = {"_name": "Example", "ml": "654,321.0", "sc": "766.58 GB", "xz": "380.67 GB", "fx": "2.014", "qd": "1000", "lxqd": "303"}
        self.assertEqual(extract(self.car[0]["rule"], body), expected)
        self.assertEqual(extract(self.car[0]["rule"], body.replace(":</font>", "：</font>")), expected)

    def test_naiquan_uses_account_summary_instead_of_the_reward_table(self):
        text = "签到领奖励Example累计签到482天 我的积分 21560 我的等级 26380经验值 每日签到奖励 10 20 今日已签到 积分 40 经验值 50 连续签到奖励已连续签到4天 10 20 第1天 20 30 第2天"
        body = json.dumps({"状态": "200", "转换后": text}, ensure_ascii=False)
        self.assertEqual(extract(self.nai[-2]["rule"], body), {
            "display_name": "Example",
            "total_days": "482", "continuous_days": "4", "points": "21560", "experience": "26380",
        })
        self.assertNotIn("__log__|striptags", self.nai[-1]["request"]["url"])
        self.assertIn("total_days|mandatory", self.nai[-1]["request"]["url"])

    def test_naiquan_first_day_can_omit_the_continuous_label(self):
        body = '累计签到1天 我的积分 15 我的等级 25经验值 每日签到奖励 今日已签到 连续签到奖励 10 20 第1天'
        values = extract(self.nai[-2]["rule"], body)
        self.assertEqual(values["total_days"], "1")
        self.assertNotIn("continuous_days", values)

    def test_carpt_missing_stats_cannot_produce_an_empty_success_log(self):
        self.assertEqual(extract(self.car[0]["rule"], '<form action="takelogin.php">Log in</form>'), {})
        for name in ("sc", "xz", "fx", "ml", "qd", "lxqd", "_name"):
            self.assertIn(name + "|mandatory", self.car[-1]["request"]["url"])

    def test_south_plus_success_and_confirmation_messages_are_logged(self):
        messages = {
            "success\t已经申请[日常]完成,请赶紧去完成任务吧!": "已经申请[日常]完成,请赶紧去完成任务吧!",
            "confirm\t拒离上次申请[周常]还没超过 158 小时": "拒离上次申请[周常]还没超过 158 小时",
            "success\t任务完成，获得 SP币 2 G": "任务完成，获得 SP币 2 G",
            "confirm\t未申请任务! 14": "未申请任务! 14",
        }
        for row, name in zip(self.south[1:5], ("apply_week", "apply_day", "finish_week", "finish_day")):
            for payload, message in messages.items():
                with self.subTest(name=name, payload=payload):
                    body = '<?xml version="1.0"?><ajax><![CDATA[' + payload + ']]></ajax>'
                    self.assertEqual(extract(row["rule"], body), {name: message})
            self.assertEqual(extract(row["rule"], '<html>Please log in</html>'), {})
            self.assertIn(name + "|mandatory", self.south[-1]["request"]["url"])


if __name__ == "__main__":
    unittest.main()
