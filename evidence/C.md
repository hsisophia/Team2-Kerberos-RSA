# C 測試紀錄（RSA 模組）

- 日期：2026-12-29
- 環境：Windows、Python 3.11.9、pytest 8.4.2、pycryptodome 3.24.1
- 契約版本：1.0.0

## 自動測試

指令：`.\.venv\Scripts\python.exe -m pytest tests/test_c.py -v`
結果：13 passed（截圖 C_01.png）

| 編號 | 測試 | 預期 | 實際 | 通過 |
|---|---|---|---|---|
| C-01 | 金鑰格式 | RSA-2048、e=65537、公私鑰 PEM 格式正確 | 相符 | 是 |
| C-02 | 不支援的身分（空白、eve、Alice、None） | 前三個 INVALID_INPUT，None 為 BAD_FORMAT | 相符 | 是 |
| C-03 | 同一把公鑰重複登記 | 允許 | 相符 | 是 |
| C-04 | 登記不同的公鑰 | KEY_CONFLICT，保留原值 | 相符 | 是 |
| C-05 | 誤把私鑰拿來登記、1024 位元公鑰、亂碼 | INVALID_KEY，目錄不變 | 相符 | 是 |
| C-06 | 查詢不存在、空白的身分 | KEY_NOT_FOUND、INVALID_INPUT | 相符 | 是 |
| C-07 | 63 個「中」（189 bytes）、64 個「中」（192 bytes） | 63 個成功，64 個 MESSAGE_TOO_LONG | 相符 | 是 |
| C-08 | 含空格、換行、中文的訊息 | 解密後完全相同 | 相符 | 是 |
| C-09 | 空訊息、拿錯金鑰、密文格式錯誤 | 各回對應錯誤碼 | 相符 | 是 |
| C-10 | 簽章、改文驗章、錯公鑰驗章 | 原文成功，其他 SIGNATURE_INVALID | 相符 | 是 |

C-02 在 pytest 裡算 4 項，所以總數是 13。

## 手動示範

| 編號 | 情境 | 預期與實際 | 截圖 |
|---|---|---|---|
| D-01 | Bob 解密成功，Alice 用自己的私鑰解不開 | `Hi Bob`、`DECRYPT_FAILED` | C_02.png |
| D-02 | 想換掉 Bob 已登記的公鑰、查詢沒登記的人 | `OK`、`KEY_CONFLICT`、原值保留、`KEY_NOT_FOUND` | C_03.png |
| D-03 | 原文驗章、把 100 改成 900、用 Bob 的公鑰驗 | `OK`、`SIGNATURE_INVALID`、`SIGNATURE_INVALID` | C_04.png |

## 尚未執行

- 契約第 9 節的 `tests/test_contract.py`：本機未執行，要等 A、B 的模組。其中 `test_rsa` 的部分，AI 在自己的環境（Python 3.13）跑過並通過。
- 與 D 的 UI 整合：未執行。
