# Team 2｜B 的 AI 使用紀錄

**日期**　2026-12-30（台灣）

**工具**　ChatGPT／Codex、GitHub 連接工具、Git、Windows PowerShell、Python、pytest。

**範圍**　本紀錄收錄本次對話的 14 則使用者提示。第 01～04 節記錄開發與 Linux 初測，第 05～07 節記錄 Windows 實測與文件替換，第 08～10 節記錄 Step 10～12 的提交、推送、遠端驗收及本次補記。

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
| 9　更新文件 | 對照原 ZIP、契約、測試程式及截圖，產生兩份更新文件 | B 在 Windows 替換兩份文件，核對 evidence/B.md 為 8,479 bytes、AI_Logs/AI_Log_B.md 為 12,821 bytes。兩張 PNG 均保留，Git 仍只列出 B 的九個檔案 |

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

Windows 的兩張畫面皆有 `B-only fixtures: config, kerberos.aes_utils`，證明本輪使用測試替身。尚未在 Windows 驗證 A 的正式 AS 與 B 的串接，也未執行 D 的跨模組測試及 UI。此時九檔仍為未追蹤狀態。後續提交及推送結果見第 09 節。

## 08　Step 10～12 的完整提示詞與輸入素材

日期為 2026-12-30（台灣）。提示詞 11～13 各附一張 Windows PowerShell 截圖，依序為文件替換結果、本機提交結果與遠端推送結果。

### 提示詞 11｜確認 Step 9，準備 Step 10

```text
我執行完 Step 9 了，這是 PowerShell 的畫面，幫我確認一下兩個檔案有沒有替換成功，沒問題的話就進入 Step 10，教我怎麼確認 Git 使用者名稱、Email 設定並執行 Git Add、Commit。
```

### 提示詞 12｜確認 Step 10，準備 Step 11

```text
我執行完 Step 10 了，這是 PowerShell 的畫面，幫我確認一下 Git Add 和 Commit 有沒有成功，沒問題的話就進入 Step 11，教我怎麼 Push 到自己的 GitHub 分支。
```

### 提示詞 13｜確認 Step 11，執行 Step 12

```text
我執行完 Step 11 了，這是 PowerShell 的畫面，幫我確認一下 Push 有沒有成功，沒問題的話就進入 Step 12，直接幫我檢查 GitHub 上的 B 分支、九個檔案及 Commit 紀錄，並整理可以直接傳給組員的交接訊息。
```

### 提示詞 14｜補記與單檔更新

```text
那先幫我把 Step 10～12 的 AI 使用紀錄補進 AI_Log_B.md，提供可以直接下載替換的檔案，並一步一步教我怎麼更新到 GitHub 的 B 分支。
```

## 09　提交、推送與遠端驗收

### Step 10｜B 在 Windows 建立首次提交

**AI 協助。** 核對替換後的文件大小、分支及九檔清單，說明如何確認 Git 作者名稱與 Email、逐檔暫存、檢查差異及建立提交。紀錄不收錄個人信箱或登入憑證。

**人工操作。** B 在 `feature/kerberos-tgs` 暫存九檔，檢查差異後建立提交。下列指令整理自操作教學與 PowerShell 畫面，僅供追溯首次提交。

```powershell
git config user.name
git config user.email
git add kerberos/kerberos_client.py
git add kerberos/kerberos_tgs.py
git add kerberos/kerberos_server.py
git add tests/test_b.py
git add docs/B.md
git add evidence/B.md
git add evidence/B_01.png
git add evidence/B_02.png
git add AI_Logs/AI_Log_B.md
git status
git diff --cached --stat
git diff --cached --check
git commit -m "feat: implement Kerberos V4 steps 3-6, mutual authentication and B acceptance tests"
git status
git log -1 --oneline
```

**結果。** 空白格式檢查無輸出。B 於台灣時間 2026-12-30 10:47:56 建立 [提交 8d2bc81](https://github.com/hsisophia/Team2-Kerberos-RSA/commit/8d2bc81c44d84ea15375de248cd9485160d4e49f)。Git 顯示新增 9 個檔案、1,064 行，提交後工作樹乾淨。

### Step 11｜B 首次推送至 GitHub

**AI 協助。** 查核遠端當時尚無同名分支，說明首次推送、設定追蹤關係、登入與權限錯誤排查方式。

**人工操作。** B 從 Windows PowerShell 執行推送並核對結果。

```powershell
git push -u origin feature/kerberos-tgs
git status
git branch -a
git log -1 --oneline
```

**結果。** Git 回報 `[new branch]`，本機分支開始追蹤 `origin/feature/kerberos-tgs`。本機 HEAD 與遠端追蹤分支都指向 `8d2bc81`，工作樹乾淨。畫面未顯示推送錯誤。GitHub 提供建立 Pull Request 的連結，這一步僅完成分支推送。

### Step 12｜AI 核對遠端內容並重跑 B 的個人測試

**輸入與操作。** B 提供推送後的 PowerShell 畫面。AI 透過 GitHub 讀取 [B 分支](https://github.com/hsisophia/Team2-Kerberos-RSA/tree/feature/kerberos-tgs) 與 [首次提交相對於當時 main 的差異](https://github.com/hsisophia/Team2-Kerberos-RSA/compare/f82c320ed23cfd2135aeddf134684a06b94cc2d5...8d2bc81c44d84ea15375de248cd9485160d4e49f)，並將該提交的檔案下載到獨立目錄。下表記錄的是首次推送後的驗收結果。

| 核對項目 | 實際結果 |
|---|---|
| 分支與版本 | B 的提交為 `8d2bc81`，相對當時的 main `f82c320` 領先 1 個提交、落後 0 個 |
| 九個檔案 | 3 個業務模組、1 個測試檔、3 個 Markdown 文件及 2 張 PNG 全部新增，未修改或刪除既有檔案 |
| 程式及文件 | 三個業務模組、測試檔、講稿與交付版本一致。測試證據與當時的 AI 紀錄符合 Step 9 版本。三份 Markdown 的本機相對連結均可解析 |
| 截圖 | [成功案例](../evidence/B_01.png) 72,000 bytes、[拒絕案例](../evidence/B_02.png) 52,151 bytes。兩張均可開啟，內容與 B 在 Windows 擷取的畫面相符 |
| 共同檔案 | `shared.py`、`contract.md` 與共同基準一致，未提交虛擬環境及暫存資料 |

**重跑結果。** AI 在獨立的 Linux 環境用 Python 3.11.18 執行下列指令。這是下載該提交後的本機驗證，未透過 GitHub Actions 執行。

```bash
python -m pytest -p no:cacheprovider tests/test_b.py -q -s
```

- pytest 回報 `64 passed in 0.54s`。第 3～6 步均為 OK，`verify_server = True`。
- 兩種票證在到期當秒回傳 `TICKET_EXPIRED`。時差 ±60 秒通過，±61 秒回傳 `CLOCK_SKEW`。變更本地 TS5 或使用無效 proof 時，驗證均回傳 False。
- 輸出包含 `B-only fixtures: config, kerberos.aes_utils`。這次重跑與 Windows 的 64 項為同一組個人測試。正式 A + B 登入串接及 D 的整合與 UI 驗收仍待執行。

**交接。** AI 整理給組員的交接訊息與 D 的呼叫順序，提醒 D 在追加第 6 筆事件前先核對 proof，失敗時依契約使用 `PROOF_INVALID`。本次未代為傳訊、開 PR 或合併 main。

## 10　本次補記的變更範圍

AI 以 `8d2bc81` 的 [原始 AI 使用紀錄](https://github.com/hsisophia/Team2-Kerberos-RSA/blob/8d2bc81c44d84ea15375de248cd9485160d4e49f/AI_Logs/AI_Log_B.md) 為底稿，保留前 10 則提示，補入提示詞 11～14、Step 9 文件替換結果與 Step 10～12 驗收紀錄。此次僅更新 `AI_Logs/AI_Log_B.md`，另提供 Windows 單檔提交與推送指引。上文的提交編號屬於首次九檔交付，本次補記的提交編號應以後續 Git 紀錄為準。
