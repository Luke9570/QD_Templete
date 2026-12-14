# QD Templates

適用於 [QD](https://github.com/qd-today/qd) 的簽到與論壇保號範本。

## 範本列表

| 範本 | 功能 | 必填 | 選填 |
| --- | --- | --- | --- |
| [share.cjy.me](templates/share.cjy.me.har) | 每週簽到，本週已簽到時自動跳過 | `cookie` | — |
| [CarPT](templates/carpt.net.har) | 每日簽到、魔力值與流量 | `cookie` | — |
| [HDTime](templates/hdtime.org.har) | 每日簽到與流量 | `cookie` | — |
| [NicePT](templates/nicept.net.har) | 每日簽到、補簽卡與流量 | `cookie` | — |
| [PTTime](templates/pttime.org.har) | 每日簽到、連簽天數與魔力值 | `cookie` | — |
| [海膽之家](templates/haidan.cc.har) | 每日打卡、等級積分與流量 | `cookie` | — |
| [JavBus](templates/javbus.com.har) | 訪問論壇保號並查詢里程 | `cookie` | — |
| [恩山無線論壇](templates/right.com.cn.har) | 每日登入領積分，查詢用戶組與恩山幣 | `cookie` | — |
| [NodeLoc](templates/nodeloc.com.har) | 新版每日簽到、今日能量與簽到天數 | `cookie` | — |
| [V2EX](templates/v2ex.com.har) | 領取每日銅幣並查詢連續登入天數 | `cookie` | — |
| [司機社](templates/xsijishe.com.har) | 每日簽到、車票餘額與總積分 | `cookie` | `user_agent` |
| [South Plus](templates/white-plus.net.har) | 申請及領取日常、週常任務獎勵，查詢積分 | `cookie`、`UA` | — |
| [百度貼吧](templates/tieba.baidu.com.har) | 逐頁簽到已關注的貼吧，統計簽到結果 | `cookie` | — |
| [MC百科](templates/mcmod.cn.har) | 每日簽到與知識碎片統計 | `username`、`password` | `UA` |
| [奶圈](templates/naiq.cc.har) | 登入後簽到並查詢明細 | `username`、`password` | `UA` |
| [科技玩家](templates/kejiwanjia.net.har) | 每日簽到、等級與總積分 | `username`、`password` | — |

## 使用方法

1. 點選上表的範本名稱，在 GitHub 檔案頁按「Download raw file」下載 `.har`。
2. 在 QD「我的範本」匯入檔案並儲存，再新增任務，依表格填寫變量。
3. 按「測試」並查看任務日誌，確認結果後設定排程。

## 變量與使用條件

- `cookie` 填入登入後的完整 Cookie 值。可在瀏覽器開發者工具的「網路」面板查看該站的請求標頭，複製時略去 `Cookie:` 前綴。登入失效時需重新取得。
- `UA` 或 `user_agent` 填入同一瀏覽器的 `User-Agent` 值。選填時留空會使用範本預設值。
- `username` 和 `password` 填入該站的登入帳號與密碼。

PTTime、JavBus、司機社和 MC百科會自動取得目前登入帳號的 UID，無須手動填寫。PTTime 與 JavBus 在登入失效或找不到 UID 時會停止，需更新 Cookie 或範本後再執行。

South Plus 使用 `white-plus.net` 的 Cookie，範本會從任務頁取得驗證值。奶圈只會在 `naiq.cc` 列出 `www.naiquan05.com` 時向該站登入。若入口更換網域，需更新範本。

恩山依[論壇管理員說明](https://www.right.com.cn/forum/thread-8501661-1-1.html#pid23554216)採用每日登入積分 +1。範本會自動取得 UID，無須另外提交簽到。日誌顯示當前恩山幣餘額。
