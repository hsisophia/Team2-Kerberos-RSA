# Team 2｜A 的 AI 使用紀錄

**日期**　2027-01-02（台灣）

**工具**　Claude Code（模型 Claude Opus 5.5）、Windows 11、PowerShell／Git Bash、Git 2.56.1、Python 3.12.6、pytest 8.4.2、PyCryptodome 3.24.1、GitHub CLI 2.108.0。

**範圍**　本紀錄收錄本次對話中與 Team 2 專案相關的全部使用者提示（共 21 則），依時間順序保留原文，含錯字。對話前段與本專案無關的工具安裝問答未收錄。未提供任何真實帳密、私鑰或 session key 給 AI。

## 01　提示詞原文

### 提示詞 01｜提供契約與 repo，請 AI 規劃

```text
C:\Users\yuen_\Downloads\contract.md（附一個 Google 圖片連結，AI 無法開啟）
我是a的腳色https://github.com/hsisophia/Team2-Kerberos-RSA這是我們的github請告訴我現在我該怎麼做，我已下載到我的本地了
```

AI 操作：讀取 `contract.md` 全文、檢查本機 repo 的分支與檔案、`git fetch` 比對 B（`feature/kerberos-tgs`）與 C（`feature/rsa`）的遠端分支內容。
AI 回覆：本機 `feature/kerberos-as` 仍停在 D 的骨架 commit `f82c320`，A 的檔案尚未建立；B、C 已完成，B 的程式 import A 的 `config`、`kerberos.aes_utils`；列出 A 必交檔案與建議順序；指出本機無 Python 3.11，`.venv` 為 3.12.6。

### 提示詞 02｜提供組內流程圖

```text
[Image #1]（組內開發流程圖截圖：確認分工 → D 建立 GitHub → 全員取得契約 → A/B/C/D 各自開發 → 共同整合測試 → 修正 → Demo 與錄影）
```

AI 回覆：依流程圖標示目前進度，A 為整合測試前唯一未完成的開發項；遠端尚無 D 的 `feature/ui` 分支；提醒仍需課本 P.516 核對六個訊息欄位。

### 提示詞 03

```text
code的部份是在md黨理了嗎
```

AI 回覆：契約只給 A 的函式簽名與文字規格；完整程式碼只有 `shared.py`、B 的 `sample_login` 與 D 的 `test_contract.py`。

### 提示詞 04

```text
先給我看你要上傳甚麼，我說可以再實際動作
```

AI 產出：在對話中列出 `config.py`、`kerberos/aes_utils.py`、`kerberos/kerberos_as.py`、`tests/test_a.py` 四檔全文（標明未執行），與預定操作（建立檔案、跑 test_a、在暫時分支做整合測試、不 commit 不 push）。並列出兩個 AI 自行判斷、需人工確認的點：步驟 2 檢查 ts1 時差（依 §5.3「檢查時間」）、只有空白的帳號視為空值。

### 提示詞 05

```text
解釋這四個檔案再幹嘛
```

AI 回覆：以步驟 1、2 流程說明四檔用途——config 為共用常數、aes_utils 為 PBKDF2 與 AES-GCM 工具、kerberos_as 模擬 AS 發 TGT 及 Client 用密碼衍生金鑰解開回覆（密碼不傳送、Client 打不開 TGT）、test_a 的測試分類。

### 提示詞 06｜同意實作

```text
可以
```

AI 操作與結果：
1. 依提示詞 04 的內容建立四個檔案（內容未變更）。
2. `.\.venv\Scripts\python.exe -m pytest tests/test_a.py -q` → `21 passed in 9.24s`。
3. 以暫時 git worktree（分支 `tmp-integration`）從 main 合併 `origin/feature/kerberos-tgs`、`origin/feature/rsa`，複製 A 的四檔，並從契約 §9 擷取 `tests/test_contract.py`，執行 `pytest -q`。
   - **錯誤 1**：第一次用文字範圍擷取契約時抓錯區塊（從 shared.py 的 `import json` 開始），pytest 收集時 `SyntaxError`。改用契約第 351～417 行擷取後正常。
   - 結果：`100 passed in 20.92s`（A 21 項＋B 64 項＋C 13 項＋契約整合 2 項），步驟 1～6 以 A 的真實 d2 串接成功。
4. 刪除暫時 worktree 與分支。**錯誤 2**：`git worktree remove` 因 shell 目前目錄在該資料夾內而 `Permission denied`，改用 `git worktree prune` 後手動刪除資料夾。
5. `tests/test_contract.py` 屬 D，只存在於暫時資料夾，未留在 A 的分支。

### 提示詞 07

```text
我要到哪裏看測試結果
```

AI 回覆：結果只印在終端機，未存檔；提供 `pytest tests/test_a.py -v` 及 `Tee-Object` 存檔指令與截圖建議。

### 提示詞 08

```text
先幫我commit push上去
```

AI 操作：只 `git add` A 的四個檔案，commit `169a43c`（`feat: implement config, AES-GCM utils and Kerberos AS steps 1-2 (A)`），`git push -u origin feature/kerberos-as` 建立遠端分支。出現 LF/CRLF 換行警告，不影響程式。

### 提示詞 09

```text
我要先merge嗎，我通知bd要幹嗎
```

AI 回覆：依契約 §10，整合由 D 負責，A 不自行 merge，改開 PR 請 D 合併；說明 B（更新分支、改用真實模組重測）與 D（審核合併、接 UI 步驟 1、2）的後續工作，並依 §10 範本草擬交接訊息。

### 提示詞 10

```text
好先幫我開pr，然後再詳細告訴我b要接續我做的事做甚麼，我可以自己把這一步做完嗎
```

AI 操作：本機沒有 `gh`，無法開 PR，改提供網頁開 PR 的步驟與標題、內容。
AI 回覆：讀取 B 的 `tests/test_b.py`，確認其 fixture 只在找不到 `config`／`kerberos.aes_utils` 時才使用替身，故 B 不需改程式，只需更新分支並重跑測試；建議 A 不要代 B 提交，因契約規定只提交自己名下檔案。

### 提示詞 11

```text
你的電腦沒有安裝 GitHub CLI（gh）要怎麼裝
```

AI 回覆：`winget install --id GitHub.cli` 與 `gh auth login` 的選項說明。由使用者自行安裝與登入。

### 提示詞 12

```text
好了
```

AI 操作：確認 `gh` 2.108.0 已登入，`gh pr create` 建立 PR #2（`feature/kerberos-as` → `main`）：https://github.com/hsisophia/Team2-Kerberos-RSA/pull/2 。未指定 reviewer（AI 不知道 D 的帳號）。同時看到 C 的 PR #1 仍為 OPEN。

### 提示詞 13

```text
我為甚麼要補這些文件
```

AI 回覆：對照契約 §1 作業依據（保留 AI 提示詞、報告 ≥10 頁、影片 ≥20 分鐘、完整測試）與 §2 每人必交四項，說明各文件用途。

### 提示詞 14

```text
好幫我繼續
```

AI 操作：重跑 `pytest tests/test_a.py -v`（`21 passed in 5.67s`）與成功／失敗示範指令，撰寫本紀錄、`evidence/A.md`、`docs/A.md` 草稿。

### 提示詞 15

```text
我要怎麼截圖
```

AI 回覆：`Win + Shift + S` 操作步驟、存檔位置與檔名，並提供兩張截圖要執行的指令。

### 提示詞 16｜提供第一次截圖

```text
[Image #2] [Image #3]（pytest -v 結果截圖、錯誤密碼示範截圖）
```

AI 操作：pytest 截圖（21 passed in 5.93s）存為 `evidence/A_01.png`。
**錯誤 3**：AI 在提示詞 15 提供的示範指令會把示範密碼寫在指令列並印在輸出，導致第二張截圖含 `DemoOnly!2`，違反契約 §2「截圖不含密碼」。AI 改寫指令，改由 `config.USERS` 讀取密碼、輸出只印 `correct password`／`wrong password` 標籤，實測後請使用者重截，並同步更新 `evidence/A.md` 的指令。含密碼的舊截圖未放入 repo。

### 提示詞 17｜提供重截的截圖

```text
[Image #4]（新版示範指令截圖）
```

AI 操作：確認截圖內無密碼字串，存為 `evidence/A_02.png`，更新 `evidence/A.md` 的截圖欄位。

### 提示詞 18

```text
docs/A.md怎麼開這個檔案
```

AI 回覆：以 VS Code 開啟（`code docs\A.md`）、`Ctrl + Shift + V` 預覽 Markdown。

### 提示詞 19

```text
evidence/A.md這個的內容是甚麼
```

AI 回覆：逐段說明測試紀錄的五個部分（基本資料、自動測試、手動示範、整合測試、尚未執行）。

### 提示詞 20

```text
這幾個檔案感覺都不需要推上去啊，因為簡報跟錄音是自己做哪部分就做哪邊
```

AI 回覆：引用契約 §2（每人另交四項、由 D 統整 PDF 與影片），並指出 B、C 已推上各自文件；建議 AI 紀錄與測試證據仍須推上，`docs/A.md` 視組內分工決定。

### 提示詞 21

```text
（貼上 AI 建議表格的前兩列：AI_Log_A.md 一定要、evidence/A.md 和兩張截圖 建議要）
幫我推這兩個就好
```

AI 操作：只 commit 並 push `AI_Logs/AI_Log_A.md`、`evidence/A.md`、`evidence/A_01.png`、`evidence/A_02.png`。`docs/A.md` 依使用者決定保留在本機，未提交。

## 02　輸入素材

- `contract.md` 版本 1.0.0（2026-12-28），與 main `f82c320` 的契約相同來源。
- GitHub repo 的 main、`origin/feature/kerberos-tgs`（B）、`origin/feature/rsa`（C）。
- 組內流程圖截圖一張。
- **未提供**課本 P.510–524 與老師的 `final_project_2026.pdf`，AI 未核對課本內容，見第 04 節。

## 03　人工審核與修改

| 項目 | 內容 |
|---|---|
| 實作前審核 | 使用者要求先看完整程式碼與預定操作，並要求逐檔解釋後才同意實作（提示詞 04～06） |
| 程式修改 | 目前未人工修改 AI 產出的程式 |
| 提交範圍 | 只提交 A 名下四檔；未修改 B、C、D 的檔案 |
| 待人工確認 | 步驟 2 的 ts1 時差檢查、空白帳號視為 INVALID_INPUT，已寫進 PR 說明請 D 確認 |

## 04　限制與未執行

- 課本 P.516 六個訊息欄位與加密範圍：**未核對**，需取得課本後由 A 對照。
- 本機 Python 為 3.12.6，非契約指定的 3.11。
- 整合測試（100 passed）是在暫時分支上執行，正式 main 上的整合需待 D 合併後重跑。
- D 的 UI 整合：未執行。
