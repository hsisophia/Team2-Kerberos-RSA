# Team 2｜B 的 Kerberos V4 個人測試紀錄

2026-12-30（台灣） · 契約 1.0.0 · 本機分支 `feature/kerberos-tgs` · [測試程式](../tests/test_b.py)

**Windows 實測結果為 64 項全數通過。** 第 3～6 步皆回傳 OK，Client 的 `verify_server` 回傳 True。兩種票證到期當秒均遭拒絕，錯誤的伺服器證明也未通過本地驗證。

## 1　環境與測試範圍

| 項目 | B 在 Windows 的實測環境 |
|---|---|
| 作業環境 | Windows PowerShell、Git 2.47.1.windows.1 |
| Python | 3.11.9（64 位元），直譯器為 `.\.venv\Scripts\python.exe` |
| 套件 | pip 24.0、PyCryptodome 3.24.1、pytest 8.4.2、Streamlit 1.69.0 |
| 套件檢查 | AES、Streamlit、pytest 均可匯入。`pip check` 回報 `No broken requirements found.` |
| 共同介面 | `shared.VERSION` 實測為 `1.0.0`，符合 [共同契約](../contract.md) |
| 證據來源 | B 在 Windows PowerShell 執行測試並擷取的兩張畫面 |

**測試邊界。** 兩張截圖都顯示 `B-only fixtures: config, kerberos.aes_utils`。這輪以契約 §9 的 `sample_login` 建立測試 TGT，只在測試檔內載入缺少的設定與 AES 工具替身。PyCryptodome 實際執行 AES-GCM 加解密及 tag 驗證。正式 AS 登入、A + B 串接、D 的整合測試與 Streamlit 介面仍待驗證。

## 2　實測畫面與判讀

| 執行項目 | PowerShell 實際輸出 | 判定 |
|---|---|---|
| Step 7 首次執行 B 全部測試 | `64 passed in 0.40s` | 全部通過 |
| Step 8 單獨重跑成功案例 | `1 passed in 0.06s` | 四步成功，本地驗證通過 |
| Step 8 再次執行 B 全部測試 | `64 passed in 0.21s` | 全部通過，見圖 1 |
| Step 8 篩選到期及 proof 案例 | `6 passed, 58 deselected in 0.07s` | 六項均符合預期，見圖 2 |

單獨執行的 1 項及篩選出的 6 項都包含在 64 項中。未選取的 58 項已在完整測試中執行，無須重複計數。

### 圖 1　服務票核發與雙向驗證

![B 在 Windows 上執行第 3 至 6 步，四個 OK、verify_server 為 True，完整測試 64 項通過](B_01.png)

第 3 步 Client 提出申請，第 4 步 TGS 核發服務票，第 5 步 Client 請求存取，第 6 步 Server 回傳證明。Client 另在本地核對證明，未新增第七筆事件。

### 圖 2　票證到期與伺服器證明不符

![兩種票到期當秒都回傳 TICKET_EXPIRED，修改 TS5 及錯誤 proof 都使驗證回傳 False](B_02.png)

| 案例 | 預期 | 畫面結果 |
|---|---|---|
| 第 4 步檢查 TGT | 到期前 1 秒接受，到期當秒拒絕 | `OK` → `TICKET_EXPIRED` |
| 第 6 步檢查服務票 | 到期前 1 秒接受，到期當秒拒絕 | `OK` → `TICKET_EXPIRED` |
| 只改 Client 留存的 TS5 | 原值通過，變更後比對失敗 | `True` → `False` |
| 無效的 Server proof | Client 拒絕證明 | `verify_server = False` |

票效判定採用 `issued_at <= now < expires_at`。兩個到期測試都重新建立當下有效的驗證器，以隔離票效的影響。pytest 在程式正確拒絕無效請求時判定該項通過。

## 3　驗收明細

B01～B10 的分組數量依測試程式整理，合計 64 項。圖 1 提供完整測試總數，圖 2 另顯示 B03 和 B09。B11、B12 為後續整合項目，不列入本次通過率。

| 編號 | 檢查與預期 | 實際 | 判定／證據 |
|---|---|---|---|
| B01 | §9 的 d2 依序得到第 3～6 步、四個 OK、本地 True | 1 項符合 | 通過 · [B_01.png](B_01.png) |
| B02 | 公開簽名、關鍵字 now、每步一次 clock、兩位使用者 proof 隔離 | 3 項符合 | 通過 · 併入 B_01 總數 |
| B03 | TGT 與服務票在到期前 1 秒 OK，當秒 TICKET_EXPIRED。只剩一秒時服務票不得延長 | 4 項符合 | 通過 · [B_02.png](B_02.png) |
| B04 | 兩端驗證器在 ±60 秒 OK、±61 秒 CLOCK_SKEW | 8 項符合 | 通過 · 圖 1 總數 |
| B05 | 核發前 TICKET_INVALID、核發當秒 OK。票與驗證器同時失效時先報 TICKET_EXPIRED | 2 項符合 | 通過 |
| B06 | 服務大小寫、票內目標錯誤回 SERVICE_UNKNOWN。帳號、單邊位址、兩邊相同但非設定的位址回 IDENTITY_MISMATCH | 9 項符合 | 通過 |
| B07 | 票證和驗證器的 tag 驗證錯誤分別為 TICKET_INVALID、AUTH_INVALID。長度、編碼、欄位或型別錯誤回 BAD_FORMAT | 24 項符合 | 通過 |
| B08 | 拒絕布林、文字、浮點時間，拒絕錯誤的請求和金鑰格式，空白帳號回 INVALID_INPUT | 10 項符合 | 通過 |
| B09 | Server 只取驗證器的 TS5，改本地值、損壞 proof、錯誤金鑰或錯誤內容皆回 False | 2 項符合 | 通過 · B_02 |
| B10 | 第 4 步顯示外層密文，解開後核對目標。重新核發換新金鑰 | 1 項符合 | 通過 |
| B11 | 正式 AS 完成第 1、2 步，再串接 B 的第 3～6 步 | Windows 本輪未執行 | 待 A 的正式模組 |
| B12 | D 的整合測試、六筆 UI 事件與失敗狀態清除 | 本輪未執行 | 待整合 |

## 4　Windows PowerShell 重現方式

在專案根目錄執行。已完成環境設定時，可直接從「重現圖 1」開始。

### 建立環境與檢查套件

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip list | Select-String "pycryptodome|streamlit|pytest"
.\.venv\Scripts\python.exe -c "from Crypto.Cipher import AES; import streamlit; import pytest; print('All packages imported successfully!')"
.\.venv\Scripts\python.exe -m pip check
```

若找不到 `shared`，確認目前目錄與 `contract.md` 同層。若找不到 `Crypto`，確認安裝與執行使用同一個虛擬環境。

### 重現圖 1

```powershell
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -c "import shared; print('Contract Version:', shared.VERSION)"
.\.venv\Scripts\python.exe -m pytest tests/test_b.py::test_sample_login -q -s
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q
```

預期依序顯示 Python 3.11、契約 1.0.0、四個 OK 與 `verify_server = True`、64 passed。執行時間可不同。

### 重現圖 2

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q -s -k "expiry or wrong_proof or proof_uses"
```

預期 6 passed、58 deselected。若到期先回 `CLOCK_SKEW`，核對驗票順序。若更改本地 TS5 後仍通過，檢查 Server 是否只從驗證器取得時間。

### 補充分組指令

以下三組供日後定位問題。結果數量為預期值，未另列為 Windows 實測畫面。

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q -k "signatures or clock_once or second_client"
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q -s -k "skew or not_yet or identity or wrong_service"
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q -k "format or invalid_box or auth_time_type or outer_reply"
```

預期依序 3、19、35 項通過，另加圖 1 的成功單例與圖 2 的 6 項，共 64 項。

## 5　檔案核對與交接

Step 8 的 `dir .\evidence` 顯示 `B.md`、`B_01.png`（72,000 bytes）和 `B_02.png`（52,151 bytes）。兩張 PNG 的修改時間皆為 2026-12-30 上午 10:32。`git status --short --untracked-files=all` 顯示 B 名下九個 `??` 路徑，沒有已追蹤檔案遭修改或刪除。這是文件更新前的狀態，當時尚未提交或推送。

**開發紀錄。** 先前 AI 在 Linux x86_64、Python 3.11.18 的 [開發基準 f82c320](https://github.com/hsisophia/Team2-Kerberos-RSA/commit/f82c320ed23cfd2135aeddf134684a06b94cc2d5) 也完成 64 項個人測試。該次正式登入入口因缺少 `config`、`kerberos.aes_utils`、`kerberos.kerberos_as` 而以退出碼 1 結束。詳細過程見 [AI 使用紀錄](../AI_Logs/AI_Log_B.md)。

**交給 A 與 D。** A 的三個模組到位後，從根目錄執行以下獨立驗收。第一行只接受正式模組，應顯示 `A + B integration OK`。第二行不應再出現 `B-only fixtures`。待 D 的測試及其相依模組齊備後，再跑最後兩行。

```powershell
.\.venv\Scripts\python.exe -m tests.test_b
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q -s
.\.venv\Scripts\python.exe -m pytest tests/test_contract.py -q -k kerberos
.\.venv\Scripts\python.exe -m pytest -q
```

D 應在第 6 步成功後先執行 `verify_server(d4, d5, d6["proof"])`。若結果為 False，依契約換成 `PROOF_INVALID` 並清除私有狀態，再追加第 6 筆事件。流程圖、口說稿與教材對照見 [docs/B.md](../docs/B.md)。
