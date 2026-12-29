# Team 2｜Kerberos V4 與 RSA

以 Python 模擬 Kerberos V4 驗證流程（AES），並實作 RSA 加密與數位簽章。單機教學示範，沒有實際網路連線。

開工前請先讀 [contract.md](contract.md)。

## 安裝與啟動（Windows PowerShell，Python 3.11）

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

`app.py` 由 D 完成後才能啟動介面。

## 分工

| 人員 | 分支 | 負責 |
|---|---|---|
| A | `feature/kerberos-as` | 設定、AES、AS |
| B | `feature/kerberos-tgs` | Client、TGS、Server |
| C | `feature/rsa` | RSA 加解密、公鑰目錄、簽章 |
| D | `feature/ui` | 介面、整合、報告與影片彙整 |

虛構帳密、示範方式、鎖定的套件版本、限制與課本對照結果，整合時由 D 補上。
