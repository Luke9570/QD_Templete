# QD Templates

適用於 [QD](https://github.com/qd-today/qd) 的簽到範本。

## 範本列表

| 範本 | 功能 | 所需變數 |
| --- | --- | --- |
| [share.cjy.me](templates/share.cjy.me.har) | 每週簽到，已簽到時自動跳過 | `cookie` |
| [HDTime](templates/hdtime.org.har) | 每日簽到與流量日誌 | `cookie` |

## 使用方法

1. 下載對應的 `.har` 檔案，在 QD「我的範本」中匯入並儲存。
2. 新增使用該範本的任務，填寫所需變數。
3. 按「測試」確認結果，再設定執行排程。

### share.cjy.me

- 登入 [share.cjy.me](https://share.cjy.me/)，從瀏覽器開發者工具的 Network 請求標頭複製完整 Cookie 值，填入任務的 `cookie` 變數；不包含 `Cookie:` 前綴。
- 範本會自動取得 CSRF token，並呼叫 `/api/checkin/` 完成簽到。本週已簽到時會跳過提交。
- 可設定每日執行一次，結果會寫入 QD 任務日誌。
- 執行環境需能存取網站並通過 Cloudflare 檢查；登入失效時需更新 Cookie。
