# AI 使用紀錄 C

- 工具：Claude（Claude Opus 5.6）
- 日期：2026-12-29
- 輸入素材：`contract.md` 1.0.0、老師講解第二題的錄音、作業第二題文字、操作過程截圖
- 提示詞照原文保留，沒有修飾。只傳截圖、沒有打字的也列出來。

| # | 時間 | 我的提示詞（原文） | AI 產出 | 操作與結果 |
|---|---|---|---|---|
| 1 | 22:26 | 我是負責C可以帶我做嗎（附 contract.md） | 說明 C 的檔案和順序、加密與簽章的差別 | 開始確認環境 |
| 2 | 22:33 | 見下方「提示詞 2 全文」（附錄音） | 錄音轉文字，把老師要求和契約逐項對照 | 確認可以直接呼叫函式庫 |
| 3 | 22:45 | 我是要去哪裡開阿 | 教怎麼開 PowerShell | 成功開啟 |
| 4 | 22:46 | （只傳截圖） | 判斷沒有 Python 3.11，給安裝指令 | 錯誤：No suitable Python runtime found |
| 5 | 22:49 | （只傳截圖） | 確認裝好 3.11.9 | 安裝成功 |
| 6 | 22:49 | 還沒 | 先在本機開工的指令 | D 還沒建 GitHub |
| 7 | 22:50 | 你說我可以自己先建gitHub嗎 | 建議先跟 D 講好再建 | 先做本機的部分 |
| 8 | 22:54 | （只傳截圖） | 發現桌面在 OneDrive，改放使用者資料夾 | 改到 `C:\Users\sophi\Team2` |
| 9 | 22:55 | （只傳截圖） | 建立虛擬環境的指令 | 執行 |
| 10 | 22:56 | （只傳截圖） | 安裝套件的指令 | 虛擬環境建立成功 |
| 11 | 22:57 | （只傳截圖） | 寫出三個 RSA 檔與 `tests/test_c.py`，並從契約複製 `shared.py`，放進資料夾 | 套件安裝成功 |
| 12 | 23:00 | （只傳截圖） | 講解 `rsa_utils.py`，給加解密示範指令 | 13 passed |
| 13 | 23:02 | （只傳截圖） | 講解公鑰目錄，給換公鑰示範指令 | 加解密示範符合預期 |
| 14 | 23:03 | （只傳截圖） | 講解簽章，給改文驗章示範指令 | 公鑰目錄示範符合預期 |
| 15 | 23:04 | （只傳截圖） | 寫出測試紀錄、投影片講稿和這份紀錄的草稿 | 簽章示範符合預期 |
| 16 | 23:09 | 我可以先處理gitHub嗎 他說我可以用 | 準備共用檔（contract.md、requirements.txt、.gitignore、README.md、`__init__.py`），給 git init 指令 | D 同意由我建 |
| 17 | 23:11 | （只傳截圖） | 挑選共用檔的指令 | git init 成功 |
| 18 | 23:11 | 我可以先檢查他是連到哪個gitHub媽 | 說明還沒連線，給檢查帳號的指令 | 發現署名是舊帳號 |
| 19 | 23:13 | 我不是要這帳號 我要換一個（附截圖） | 只改這個專案署名的指令 | 換成 hsisophia |
| 20 | 23:16 | （只傳截圖） | 再給一次挑選共用檔的指令 | 署名已更換 |
| 21 | 23:16 | （只傳截圖） | commit 指令與建立 GitHub 專案的步驟 | 9 個共用檔加入正確 |
| 22 | 23:18 | （只傳截圖） | 開新專案的步驟 | 確認登入帳號正確 |
| 23 | 23:18 | 沒看到 我覺得是我終端機 沒有連到 | 檢查資料夾，確認 commit 已成功，只是還沒連 GitHub | 不用重做 |
| 24 | 23:21 | 選 Public比較方便吧 還是不行 有規定 | 比較 Public 和 Private，建議 Private | 考慮中 |
| 25 | 23:21 | 這樣老師檢查會不會打不開 | 說明 Private 老師會打不開，以及處理方式 | 考慮中 |
| 26 | 23:22 | 所以我覺得公開比較好 | 改用 Public，提醒 commit 裡有 email | 我決定用 Public |
| 27 | 23:23 | （只傳截圖） | 確認設定，給連線指令 | 建立專案 |
| 28 | 23:23 | （只傳截圖） | 檢查 commit 的 email，說明兩種選擇 | 連線成功 |
| 29 | 23:24 | 哪個比較建議 | 建議隱藏 email | 到 GitHub 設定 |
| 30 | 23:25 | 你是怕資料外流嗎 | 說明 email 公開的影響 | 決定隱藏 |
| 31 | 23:26 | （只傳截圖） | 換成 noreply 地址的指令 | 開啟隱藏 email |
| 32 | 23:27 | （只傳截圖） | 上傳 main 的指令 | commit 已換 email |
| 33 | 23:29 | （只傳截圖） | 建立 feature/rsa 分支的指令 | main 上傳成功 |
| 34 | 23:30 | （只傳截圖） | commit 並上傳分支的指令 | 4 個檔案加入正確 |
| 35 | 23:31 | （只傳截圖） | 開 Pull Request 的步驟和說明文字 | feature/rsa 上傳成功 |
| 36 | 23:33 | （貼上 AI 寫的 PR 說明）有需要自己修改的地方嗎 | 說明可以直接用，名字可加可不加 | 準備送出 |
| 37 | 23:34 | 那我放學號 | 改好第一行 | PR 說明加上學號 |
| 38 | 23:36 | （只傳截圖） | 邀請組員的步驟、剩下的工作 | PR #1 建立成功 |
| 39 | 23:37 | 我有需要繳交AI對話紀錄嗎 | 依契約說明需要，建議對照作業原文 | 查作業說明 |
| 40 | 23:39 | （貼上作業說明「1 Requirements」原文） | 確認必須提供全部提示詞和過程，補上這份紀錄 | 補上紀錄 |
| 41 | 23:46 | 所以我C的部分都做完了嗎 | 列出已完成和還沒做的項目 | 確認剩投影片和講稿 |
| 42 | 23:54 | `docs`、`evidence`、`AI_Logs` 上傳到 GitHub 這可以現在傳嗎 | 說明可以，給上傳指令 | 考慮要傳哪些 |
| 43 | 23:55 | 講稿有需要丟嗎 | 說明講稿要給 D，建議補完再傳 | 考慮要傳哪些 |
| 44 | 12/30 00:10 | （只傳課本 P.510–524 的 PDF） | 對照 P.516 和契約的六個步驟，補上講稿的課本資料 | 紀錄更新到這裡 |

## 提示詞 2 全文

> 2. (Team 2) Java/C# /Python program - Kerberos Authentication and Publickey Distribution
> • Kerberos is a famous authentication service developed as part of Project Athena at
> MIT. Please introduce Kerberos in the textbook (pages 510-524)
> • Write a simulation program on Kerberos Version 4 (pp. 516) by Java (or C# or
> Python). The student should use AES as the symmetric encryption method.
> The students should write RSA encryption and signature schemes with Java/C#/Python
> (Note that you also use the proper hash functions). The students only need to write
> a simple UI to show all transmission steps and do not need to implement network
> communication channels among the three parties. 請問我們該做的都有做到嗎 他想要我們完成到什麼地步 請告訴我

## 遇到的問題

1. 電腦沒有 Python 3.11 → 用 winget 補裝 3.11.9。
2. 資料夾一開始建在 OneDrive 同步的桌面 → 改放到使用者資料夾。
3. Git 署名是舊帳號 → 只在這個專案換成 hsisophia，並改用 GitHub 的 noreply email。

## 人工修改

目前沒有改 AI 寫的程式。【之後有改再補：改了哪裡、為什麼】

## 實測結果

`tests/test_c.py` 13 項全部通過，三個手動示範都符合預期，詳見 `evidence/C.md`。

## 之後的提示詞

【12/30 00:10 之後問的繼續往下加】
