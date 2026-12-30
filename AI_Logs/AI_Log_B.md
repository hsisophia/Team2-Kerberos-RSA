# Team 2｜B 的 AI 使用紀錄

**日期**　2026-12-30（台灣）

**工具**　ChatGPT／Codex、GitHub 連接工具、Git、Windows PowerShell、Python、pytest。

**範圍**　從本次對話的開發請求到 Step 9 文件更新，共 10 則使用者提示。第 01～04 節記錄 AI 在 Linux 開發與初測的過程，第 05～07 節記錄 B 在 Windows 上的操作、實測與人工替換。

## 01　提示詞 01｜依契約實作 B 的程式與測試

```text
我的角色為B，請用繁體中文協助我完成 Team 2 的工作。\
請先完整閱讀附上的 contract.md，回覆你讀到的版本、我的檔案清單、相依函式、輸入輸出及測試計畫。\
接著依契約實作我負責的全部程式與測試。按完整相對路徑逐檔提供可直接儲存的內容，若能操作專案則直接修改我名下檔案。\
嚴格沿用簽名、參數位置、欄位、資料型別、事件、錯誤碼、大小寫、編碼和目錄。使用共用 shared.py，勿在其他檔重建共用型別。\
不修改別人的檔案、不新增套件、不把私有運算資料整包印出。若相依模組未交付，只在我的測試檔建立必要的替身並標明限制。\
若文件與現有程式衝突，列出具體差異與受影響的呼叫，先完成不衝突的部分，不要自行更改共同介面。\
每一階段提供 Windows PowerShell 操作、測試指令、預期結果與失敗排查。能執行就實測，不能執行就標明未執行。\
最後逐項對照我的驗收條件，提供交接訊息、講稿重點與本次 AI 使用紀錄草稿，不虛構執行結果或尚未提供的課本內容。
提供教材，以及組員已搭建好的github儲存庫：[https://github.com/hsisophia/Team2-Kerberos-RSA](https://github.com/hsisophia/Team2-Kerberos-RSA)\
```

## 02　輸入素材與核對

- `contract(1).md` 共 11 節，版本 1.0.0，日期 2026-12-28。與 [main 的契約](https://github.com/hsisophia/Team2-Kerberos-RSA/blob/f82c320ed23cfd2135aeddf134684a06b94cc2d5/contract.md) 逐位元組相同。
- `crypto7ed_261101_092558(1).PDF` 的封面、版權頁、§15.3、Table 15.1 及相關圖表。核對書頁 482、488–492，並查核契約提及的 516 頁。
- GitHub [main f82c320](https://github.com/hsisophia/Team2-Kerberos-RSA/commit/f82c320ed23cfd2135aeddf134684a06b94cc2d5) 的 shared.py、套件清單、README、初始化檔與忽略規則。GitHub 連線僅有讀取權限。查得的另一分支 feature/rsa 為 C 的工作，未改動。
- 沒有取得原始課程作業 PDF，未推論老師是否另有規定。沒有接收真實密碼、私鑰或使用者工作階段金鑰。

## 03　開發與修正順序

| 階段 | AI 操作 | 產出與檢查 |
|---|---|---|
| 契約及權限 | 比對 Git blob 與附件，核對 B 的路徑、簽名、傳參、事件與錯誤順序 | 共用版本相符。沒有 A 的 config、AES、AS，也沒有 D 的整合測試 |
| 教材 | 核對六步表與欄位的加密範圍 | Global Edition 的 Table 15.1 在書頁 488，PDF 489。步驟 4 外層保留組內規定的 expires_at，詳見 docs/B.md |
| 本機實作 | 以 GitHub 基準建立工作副本，只在 B 的三個程式檔建立功能 | Client 產生驗證器、TGS 驗證並發票、Server 回覆 proof、Client 本地比對。編譯通過 |
| 測試替身 | 僅在 test_b.py 使用 fixture 與 sample_login。用現有 PyCryptodome 做 AES-GCM | 第一輪單獨執行 test_sample_login 通過。初版曾把相依狀態檢查放入 pytest，已拆出，避免缺件被計成整合通過 |
| 失敗與邊界 | 增加時間、識別、格式、密文驗證、外層回覆和本地時間測試 | 擴充至 61 項通過。再補簽名、clock 次數與第二位使用者隔離，最終 64 項通過 |
| 證據 | 本機 Chromium 啟動器缺少可執行檔，改用環境原有的 Qt 離屏視窗擷取實際 pytest 標準輸出 | 原始 ZIP 的兩張 PNG 記錄 Linux 測試。B 在 Step 8 以 Windows 實測截圖取代，詳見第 06 節 |
| 文件 | 撰寫五頁投影片內容、口說、示範順序、流程圖與 PowerShell 指令 | docs/B.md、evidence/B.md、evidence/B_01.png、evidence/B_02.png 及本紀錄 |

## 04　AI 在 Linux 的初測與結果

Python 3.11.18，Linux x86_64，pytest 8.4.2，PyCryptodome 3.24.1。使用環境既有工具，未安裝新套件。下列 python 指實測用的 3.11 直譯器。

```text
python -m compileall -q kerberos/kerberos_client.py kerberos/kerberos_tgs.py kerberos/kerberos_server.py tests/test_b.py
python -m pytest tests/test_b.py::test_sample_login -q -s
python -m pytest tests/test_b.py -q -k "sample_login or signatures or clock_once or second_client"
python -m pytest tests/test_b.py -q -s -k "expiry or wrong_proof or proof_uses"
python -m pytest tests/test_b.py -q -k "skew or not_yet or identity or wrong_service"
python -m pytest tests/test_b.py -q -k "format or invalid_box or auth_time_type or outer_reply"
python -m pytest tests/test_b.py -q
python -m pytest -q
python -m tests.test_b
```

- 編譯成功，登入樣本 1 項通過。四個不重疊的篩選群組分別為 4、6、19、35 項通過，合計 64。單項重跑不重複計數。
- B 個人測試與本機整體收集各為 64 passed。其他組別尚不在此基準，無法表示全組通過。
- 真實登入入口回報 `A + B integration NOT RUN. Missing: config, kerberos.aes_utils, kerberos.kerberos_as`，退出碼 1。此輪 Linux 初測未執行真實登入、密碼衍生、跨組整合或 UI。B 後續的 Windows 實測另列於第 06 節。
- 僅產生本機交付檔。沒有建立遠端分支、推送、開 PR 或合併。實際指令、驗收表及交接訊息見 [evidence/B.md](../evidence/B.md)。

## 05　Windows 操作教學與文件更新的完整提示詞

以下依對話順序保留原文字句。各輪均在 2026-12-30（台灣）進行。第 03～09 則各附一張操作截圖，第 10 則附三張。可公開的兩張測試截圖收在 `evidence/`，其餘操作畫面用於核對步驟。

### 提示詞 02｜開始 Windows 操作教學

```text
我已經下載好你給的zip檔了，請從第一步開始詳細教我怎麼在Windows上操作、測試並上傳到自己的GitHub分支，一步一步來並教完。
```

### 提示詞 03｜檢查 Step 1

```text
我執行完了，這是 PowerShell 的畫面，幫我確認一下有沒有問題，沒問題的話就進入 Step 2。
```

### 提示詞 04｜檢查 Step 2

```text
我執行完 Step 2 了，這是 PowerShell 的畫面，幫我確認一下有沒有問題，沒問題的話就進入 Step 3 建立自己的 B 分支。
```

### 提示詞 05｜檢查 Step 3

```text
我執行完 Step 3 了，這是 PowerShell 的畫面，幫我確認一下分支有沒有建立成功，沒問題的話就進入 Step 4，教我怎麼解壓縮並將九個檔案放入專案。
```

### 提示詞 06｜檢查 Step 4

```text
我執行完 Step 4 了，這是 PowerShell 的畫面，幫我確認一下九個檔案的位置有沒有放對，有沒有修改到其他組員的檔案，沒問題的話就進入 Step 5 建立 Python 3.11 虛擬環境。
```

### 提示詞 07｜檢查 Step 5

```text
我執行完 Step 5 了，這是 PowerShell 的畫面，幫我確認一下 Python 3.11 虛擬環境有沒有建立成功，沒問題的話就進入 Step 6 安裝專案所需的套件。
```

### 提示詞 08｜檢查 Step 6

```text
我執行完 Step 6 了，這是 PowerShell 的畫面，幫我確認一下套件有沒有安裝成功，沒問題的話就進入 Step 7 執行 64 項個人測試。
```

### 提示詞 09｜檢查 Step 7

```text
我執行完 Step 7 了，這是 PowerShell 的畫面，幫我確認一下 64 項測試有沒有全部通過，沒問題的話就進入 Step 8，教我怎麼執行成功與失敗案例並截圖。
```

### 提示詞 10｜檢查 Step 8，更新 Step 9 文件

```text
我執行完 Step 8 了，這是成功、失敗案例及最後確認 Git 狀態的三張截圖，幫我確認一下有沒有問題，沒問題的話就進入 Step 9，幫我更新 evidence/B.md 和 AI_Logs/AI_Log_B.md，提供可以直接下載替換的檔案。
```

## 06　AI 提供的協助與 B 的人工操作

| 步驟 | AI 提供的協助 | B 的實際操作與核對結果 |
|---|---|---|
| 1　開發環境 | 提供 Git、Python 及提交身分檢查方式 | B 使用 PowerShell 確認 Git 2.47.1.windows.1，同時有 Python 3.13 與 3.11.9。預設版本為 3.13，專案指定 3.11。截圖未顯示 Email 查詢結果 |
| 2　取得專案 | 說明 clone、目錄、分支及遠端檢查 | B 取得 Team2-Kerberos-RSA。畫面顯示 main 與 origin/main 同步、工作樹乾淨、遠端 URL 正確 |
| 3　本機分支 | 依契約提供分支名稱與切換指令 | B 執行 `git switch -c feature/kerberos-tgs`。星號與 git status 均指向 B 的分支 |
| 4　匯入九檔 | 說明如何合併目錄、保留共用檔 | B 將 ZIP 內五個資料夾放入專案。Git 僅顯示九個 B 名下的未追蹤路徑 |
| 5　建立環境 | 提供 Python 3.11 虛擬環境與 pip 路徑檢查 | B 建立 `.venv`，確認 Python 3.11.9、pip 24.0。Git 清單未出現虛擬環境 |
| 6　安裝套件 | 依共同 requirements.txt 提供安裝、匯入和相依性檢查 | B 確認 PyCryptodome 3.24.1、pytest 8.4.2、Streamlit 1.69.0。三者匯入成功，pip check 未發現相依錯誤 |
| 7　個人測試 | 說明共用版本與 pytest 摘要判讀 | B 確認 shared.VERSION 為 1.0.0，首次完整測試為 `64 passed in 0.40s` |
| 8　核對案例 | 提供成功單例與拒絕案例的測試指令，解釋篩選結果 | B 在 Windows 重新執行測試，儲存兩張 PowerShell 截圖，取代原始 ZIP 的兩張圖。檔名、目錄與九檔清單相符 |
| 9　更新文件 | 對照原 ZIP、契約、測試程式及截圖，產生兩份更新文件 | B 提供三張截圖。文件替換與提交結果仍待在 Windows 確認 |

### 操作與檢查指令

以下整理教學過程的主要指令，省略重複的目錄切換與清除畫面。B 已完成的結果以上表及截圖為準。

```powershell
git --version
py --list
py -3.11 --version
git clone https://github.com/hsisophia/Team2-Kerberos-RSA.git
Set-Location Team2-Kerberos-RSA
git status
git branch -a
git remote -v
git switch -c feature/kerberos-tgs
git branch
git status --short --untracked-files=all
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip list | Select-String "pycryptodome|streamlit|pytest"
.\.venv\Scripts\python.exe -c "from Crypto.Cipher import AES; import streamlit; import pytest; print('All packages imported successfully!')"
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe -c "import shared; print('Contract Version:', shared.VERSION)"
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q
.\.venv\Scripts\python.exe -m pytest tests/test_b.py::test_sample_login -q -s
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q
.\.venv\Scripts\python.exe -m pytest tests/test_b.py -q -s -k "expiry or wrong_proof or proof_uses"
Get-ChildItem .\evidence
git status --short --untracked-files=all
```

### 人工核對與調整

- **環境選擇。** `python --version` 未顯示版本，B 以 `py -3.11` 指定契約版本，之後直接呼叫虛擬環境內的直譯器。pip 更新提示未影響套件匯入和檢查。
- **成功案例。** [B_01.png](../evidence/B_01.png) 顯示第 3～6 步皆為 OK，本地驗證為 True。單例 `1 passed in 0.06s`，再次完整執行 `64 passed in 0.21s`。
- **拒絕案例。** [B_02.png](../evidence/B_02.png) 顯示 TGT 與服務票在截止前一秒仍可使用，當秒回傳 `TICKET_EXPIRED`。只修改本地 TS5 時驗證由 True 變為 False，錯誤 proof 也回傳 False。結果為 `6 passed, 58 deselected in 0.07s`。這六項已計入完整的 64 項。
- **人工修改。** B 自行擷取並替換 `evidence/B_01.png` 與 `evidence/B_02.png`。兩張圖的檔案時間皆為 2026-12-30 上午 10:32。未回報對三個程式檔或測試檔另作人工修改。Step 8 的 Git 畫面僅列九個未追蹤檔案。
- **AI 更新。** Step 9 只更新 [測試證據](../evidence/B.md) 與本紀錄，保留 B 的兩張 Windows 截圖，未變更程式、測試或共同介面。

## 07　截至 Step 9 的範圍

Windows 的兩張畫面皆有 `B-only fixtures: config, kerberos.aes_utils`，證明本輪使用測試替身。尚未在 Windows 驗證 A 的正式 AS 與 B 的串接，也未執行 D 的跨模組測試及 UI。未記錄 Git 提交、遠端推送、PR 或合併成功。後續如有使用 AI，應續記原始提示、輸入資料、操作、變更及實測結果。
