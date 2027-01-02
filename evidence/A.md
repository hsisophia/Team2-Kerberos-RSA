# A 測試紀錄（config、AES 工具、Kerberos 步驟 1～2）

- 日期：2027-01-02（台灣）
- 契約版本：1.0.0（`shared.VERSION` 實測為 `1.0.0`）
- 分支／commit：`feature/kerberos-as`／`169a43c`，PR #2
- 環境：Windows 11、Python 3.12.6（64 位元，契約指定 3.11，本機未安裝）、pytest 8.4.2、PyCryptodome 3.24.1、Streamlit 1.69.0、Git 2.56.1

## 自動測試

指令：`.\.venv\Scripts\python.exe -m pytest tests/test_a.py -v`
結果：**21 passed**（2027-01-02 AI 實測 5.67s；A 本人實測 5.93s，截圖 A_01.png）

| 編號 | 測試 | 預期 | 實際 | 通過 |
|---|---|---|---|---|
| A-01 | config 數值 | 帳密、ID、TTL 與契約 §5.1 相同；兩把金鑰 32 bytes 且不同 | 相符 | 是 |
| A-02 | 中文 JSON 加解密來回 | 解密後與原 dict 完全相同 | 相符 | 是 |
| A-03 | 同文兩次加密 | nonce、密文皆不同；nonce 12 bytes、tag 16 bytes | 相符 | 是 |
| A-04 | 修改 tag 1 bit | `INVALID_BOX` | 相符 | 是 |
| A-05 | 錯誤金鑰解密 | `INVALID_BOX` | 相符 | 是 |
| A-06 | Box 缺鍵、Base64 不合法、nonce 長度錯 | `BAD_FORMAT` | 相符 | 是 |
| A-07 | 密碼衍生金鑰 | 同輸入同輸出、32 bytes；換帳號或密碼即不同 | 相符 | 是 |
| A-08 | 步驟 1、2 成功 | d2 六個鍵、期限 T～T+300、k_ctgs 32 bytes、TGS_KEY 可解 TGT 且內容正確、不修改輸入、事件不含金鑰值 | 相符 | 是 |
| A-09 | Client 用自己的金鑰解 TGT | 失敗（Client 無權開 TGT） | 相符 | 是 |
| A-10 | 兩次登入的 k_ctgs | 不同（每次重新隨機） | 相符 | 是 |
| A-11 | 未知帳號 carol | `UNKNOWN_USER` | 相符 | 是 |
| A-12 | 大小寫不同 Alice | `UNKNOWN_USER` | 相符 | 是 |
| A-13 | 錯誤密碼 | `AUTH_FAILED` | 相符 | 是 |
| A-14 | 空帳號、空密碼 | 步驟 1、2 皆 `INVALID_INPUT` | 相符 | 是 |
| A-15 | request 缺鍵、ts1 型別錯、非 dict | `BAD_FORMAT` | 相符 | 是 |
| A-16 | tgs_id 不符 | `SERVICE_UNKNOWN` | 相符 | 是 |
| A-17 | 時差 60 秒／61 秒 | 60 秒通過，61 秒 `CLOCK_SKEW` | 相符 | 是 |

A-06 與 A-15 在 pytest 中各算 3 項，所以總數是 21。所有失敗案例皆確認 `data={}`、ciphertext 為空，事件不含 `DemoOnly!` 或私鑰字樣。

## 手動示範

指令（在專案根目錄）：

```powershell
.\.venv\Scripts\python.exe -c "from config import USERS; from kerberos.kerberos_as import make_as_request as m, request_tgt as g; T=1800000000; q=m('alice',now=T)['data']['request']; print('correct password ->', g(q,USERS['alice'],now=T)['code']); r=g(q,'wrong',now=T); print('wrong password   ->', r['code'], r['events'][0]['description'])"
```

> 正確密碼由 `config.USERS` 讀取，指令與輸出都不出現密碼字串（契約 §2：截圖不含密碼）。

| 編號 | 情境 | 預期 | 實際（2027-01-02 AI 實測） | 截圖 |
|---|---|---|---|---|
| M-01 | alice 以正確密碼登入 | `success=True`、`OK`、d2 含 client_id、tgs_id、tgt、k_ctgs、issued_at、expires_at | 相符 | A_02.png（correct password -> OK） |
| M-02 | alice 以錯誤密碼登入 | `success=False`、`AUTH_FAILED`、描述「無法驗證登入回覆，請重新登入。」、data 為空 | 相符 | A_02.png（wrong password -> AUTH_FAILED） |
| M-03 | 未知帳號 carol | `UNKNOWN_USER` | 相符 | — |

## 整合測試

| 項目 | 結果 |
|---|---|
| 暫時分支：main ＋ A 四檔 ＋ B、C 遠端分支 ＋ 契約 §9 `test_contract.py`，`pytest -q` | **100 passed in 20.92s**（2027-01-02，AI 實測；A 21＋B 64＋C 13＋契約 2） |
| 正式 main 上的整合測試 | 未執行（待 D 合併 PR） |
| D 的 UI 整合 | 未執行 |

## 尚未執行

- 課本 P.516 欄位核對：未執行。
