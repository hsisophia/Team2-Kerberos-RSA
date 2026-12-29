# Team 2｜Kerberos V4 與 RSA 共同開發契約

**版本 1.0.0 · 2026-12-28 · 專案根目錄唯一版本 `contract.md`**

本文件給四位組員及協助開發的 AI 共用。先讀第 1～4 節，再讀自己的工作區及第 8～11 節。全文的「必須」是組內整合規格。老師明訂的要求另列於第 1 節。

## 1. 第一次開工

1. D 先將本檔放進 GitHub 根目錄，建立第 2 節的共用檔，直接複製第 3 節的 `shared.py`。四人從同一個 commit 開分支。
2. A 優先交付 AES、設定與可建立測試 TGT 的函式。B 可先用第 9 節的測試替身。C 可獨立開發。D 先用範例事件排版。
3. 每人複製第 11 節的指令，把整份契約和已有共用檔給 AI。分次完成「介面 → 成功流程 → 失敗流程 → 測試」，每次保留提示詞。
4. 第一個整合目標是讓第 9 節的測試直接呼叫 A、B、C，不經 UI 也能通過。第二個目標才是從介面逐步重現相同結果。

**作業依據**　`final_project_2026.pdf` 第 1、4 頁。介紹課本 P.510–524，依 P.516 模擬 V4，以 AES 做對稱加密，實作 RSA 加密與簽章並搭配適當雜湊，簡易介面展示所有傳輸，不必建網路。完整測試，至少 20 分鐘、投影片式報告至少 10 頁，引用至少一個相關書籍章節、期刊或國際研討會論文，文末列參考資料。保留 AI 全部提示詞與完整操作過程。2027-01-05（二）上傳影片及 PDF。

**組內選擇與待核對事項**　Python、Streamlit、PyCryptodome、可信公鑰目錄及下列參數為組內方案。未附課本 P.516，A、B 須對照原圖核對六個訊息欄位及加密範圍，C 確認老師對套件及公鑰分配方式有無額外規定。若有差異，先按第 10 節更新契約。這是單機教學模擬，沒有正式 KDC、網路、CA 或真實帳密。RSA 為獨立展示，不插入 Kerberos 六步。

## 2. 檔案所有權與交付

所有路徑相對於專案根目錄，大小寫、底線、副檔名必須完全一致。下列是正式檔案清單。不得另交 `app_v2.py`、`final.py` 或自己的共用工具副本。新增跨模組檔先協調。

| 人員與分支 | 必交程式與測試路徑 | 完成順序與交接 |
|---|---|---|
| A · `feature/kerberos-as` | `config.py`、`kerberos/aes_utils.py`、`kerberos/kerberos_as.py`、`tests/test_a.py` | 先給 B 加解密工具與測試帳號，再給 D 步驟 1、2，負責背景、SSO、AS |
| B · `feature/kerberos-tgs` | `kerberos/kerberos_client.py`、`kerberos/kerberos_tgs.py`、`kerberos/kerberos_server.py`、`tests/test_b.py` | 先驗票與時間，再接 A 的 TGT，交 D 步驟 3～6 與流程圖 |
| C · `feature/rsa` | `rsa_module/key_distribution.py`、`rsa_module/rsa_utils.py`、`rsa_module/rsa_signature.py`、`tests/test_c.py` | 先建立目錄與金鑰，再加解密、簽驗章，交 D 全部 RSA 事件 |
| D · `feature/ui` | `app.py`、`ui/kerberos_page.py`、`ui/rsa_page.py`、`ui/signature_page.py`、`tests/test_contract.py`、`tests/test_ui.py` | 共用骨架、三頁操作、整合、乾淨環境重跑、報告與影片彙整 |

D 另負責 `contract.md`、`shared.py`、`requirements.txt`、`README.md`、`.gitignore` 及四個空檔 `kerberos/__init__.py`、`rsa_module/__init__.py`、`ui/__init__.py`、`tests/__init__.py`。使用根目錄絕對匯入，例如 `from kerberos.aes_utils import aes_decrypt`。A/B/C 禁止匯入 Streamlit 或 UI。共用層不反向匯入業務模組。

每人另交下表四項，`X` 僅替換為大寫 A、B、C、D。例如 B 交 `AI_Logs/AI_Log_B.md`。

| 路徑 | 內容 |
|---|---|
| `AI_Logs/AI_Log_X.md` | 日期、工具、每次完整原始提示詞、輸入素材、產出、操作、錯誤、人工修改及實測結果。從第一次請 AI 規劃開始保留 |
| `docs/X.md` | 約五頁投影片逐頁內容、講稿、引文及頁碼、Demo 順序，預計 5～6 分鐘 |
| `evidence/X.md` | 測試編號、環境、執行指令、預期、實際、通過與否、對應截圖。未跑寫「未執行」 |
| `evidence/X_01.png`、`evidence/X_02.png` | 至少一張成功及一張失敗案例，後續依序編號，不含密碼或私鑰 |

D 統整成 `Team2_Final_Report.pdf`、`Team2_Demo.mp4`，這是組內命名。大型影片放共用資料夾即可。老師列出的上傳項目為 PDF 和影片，原始碼保留備查。

## 3. 共用環境及可直接採用的 shared.py

統一 Python 3.11、UTF-8、pytest。D 的 `requirements.txt` 初始內容如下。首次全通後 D 用乾淨環境記錄實測版本並統一鎖版，其他人不得各自換套件。

```text
pycryptodome>=3.20,<4
streamlit>=1.36,<2
pytest>=8,<9
```

Windows PowerShell 在根目錄執行，無須調整腳本執行權限。

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m streamlit run app.py
```

以下程式區塊是 `shared.py` 的完整初始內容。所有人引用同一份型別、編碼、時間及事件建構器。

```python
from __future__ import annotations
import base64
import json
import time
from typing import Any, TypedDict

VERSION = "1.0.0"

class Box(TypedDict):
    nonce: str
    ciphertext: str
    tag: str

class Event(TypedDict):
    version: str
    event: str
    step: int
    sender: str
    receiver: str
    method: str
    message: str
    ciphertext: str
    success: bool
    code: str
    description: str
    details: dict[str, str]

class Result(TypedDict):
    success: bool
    code: str
    data: dict[str, Any]
    events: list[Event]

class ContractError(Exception):
    def __init__(self, code: str):
        self.code = code
        super().__init__(code)

def b64(raw: bytes) -> str:
    return base64.b64encode(raw).decode("ascii")

def unb64(value: str) -> bytes:
    try:
        return base64.b64decode(value, validate=True)
    except (TypeError, ValueError) as exc:
        raise ContractError("BAD_FORMAT") from exc

def pack(obj: dict) -> bytes:
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False).encode("utf-8")

def clock(now: int | None = None) -> int:
    return int(time.time()) if now is None else now

def result(event: str, step: int, sender: str, receiver: str,
           method: str, message: str, description: str, *,
           code: str = "OK", data: dict | None = None,
           ciphertext: str = "", details: dict[str, str] | None = None) -> Result:
    ok = code == "OK"
    item: Event = dict(version=VERSION, event=event, step=step,
                       sender=sender, receiver=receiver, method=method,
                       message=message, ciphertext=ciphertext, success=ok,
                       code=code, description=description, details=details or {})
    return Result(success=ok, code=code, data=(data or {}) if ok else {},
                  events=[item])
```

## 4. 所有人共用的事件與回傳規格

本專案透過 Python 函式同步呼叫。一次按鈕動作可按順序呼叫多個函式，每個業務函式只產生一筆事件。沒有訊息佇列、網路 API 或背景執行緒。D 將每次 `r["events"]` 用 `extend` 依序追加，不可整包 `append` 或重複追加。

| 層級 | 約束 |
|---|---|
| `Result` | 僅四鍵，順序無關。`success` 為布林，成功必為 `code="OK"`，失敗必為 `data={}`。`events` 固定長度 1，成功與失敗都要發事件 |
| `data` | 私有運算資料，只供下一個函式或指定欄位顯示。成功鍵名見各函式表，不得自行多包一層 `payload`。禁止整包寫入畫面或日誌 |
| `Event` | 固定 12 鍵，全部必填，與 Result 的 success、code 一致。`step` 是流程內固定整數，不是歷史序號。名稱、方向、method 必須按表 |
| 顯示欄位 | `message` 是簡短動作名稱，`description` 是繁中說明或修正提示。`ciphertext` 放主要密文的標準 Base64，沒有則空字串。`details` 只放字串鍵值，不可放巢狀 dict、bytes 或密鑰物件 |
| 例外 | 表列業務函式要把可預期錯誤轉成失敗 Result，保留原事件名稱與步驟，停止後續呼叫。底層工具可拋 ContractError。程式缺陷應讓測試失敗，不得用廣泛捕捉回傳成功 |

**成功示例**　Client 剛提出登入請求，尚未取得任何票證。以下可直接作為 D 的 UI 測試資料。

```json
{
  "success": true, "code": "OK",
  "data": {"request": {"client_id": "alice", "tgs_id": "tgs", "ts1": 1800000000}},
  "events": [{
    "version": "1.0.0", "event": "KRB.AS_REQ", "step": 1,
    "sender": "Client", "receiver": "AS", "method": "NONE",
    "message": "Request TGT", "ciphertext": "", "success": true, "code": "OK",
    "description": "使用者向 AS 申請登入票證。",
    "details": {"client_id": "alice", "tgs_id": "tgs", "ts1": "1800000000"}
  }]
}
```

**失敗示例**　錯誤密碼在 Client 解開 AS 回覆時才被發現。不可顯示輸入值。

```json
{
  "success": false, "code": "AUTH_FAILED", "data": {},
  "events": [{
    "version": "1.0.0", "event": "KRB.AS_REP", "step": 2,
    "sender": "AS", "receiver": "Client", "method": "AES-GCM",
    "message": "Receive TGT", "ciphertext": "", "success": false,
    "code": "AUTH_FAILED", "description": "無法驗證登入回覆，請重新登入。",
    "details": {}
  }]
}
```

## 5. A、B 共用的 Kerberos 規格

### 5.1 設定與底層工具（A）

`config.py` 匯出以下名稱，固定測試資料只用於本機示範。

| 名稱 | 型別與值 |
|---|---|
| `USERS` | `dict[str,str]`，內容 `{"alice":"DemoOnly!2","bob":"DemoOnly!3"}`，僅限虛構帳密 |
| `TGS_ID`、`SERVICE_ID`、`CLIENT_ADDR` | 依序為 `"tgs"`、`"files"`、`"127.0.0.1"` |
| `TGT_TTL`、`SERVICE_TTL`、`MAX_SKEW` | 整數秒，依序為 300、120、60 |
| `TGS_KEY`、`SERVICE_KEY` | 各自獨立隨機 32 bytes，於 config 模組首次載入建立，所有人 import 同一份。重新啟動即作廢 |

`kerberos/aes_utils.py` 僅提供三個跨檔工具，不發事件。

```python
def derive_client_key(client_id: str, password: str) -> bytes: ...
def aes_encrypt(key: bytes, payload: dict) -> Box: ...
def aes_decrypt(key: bytes, box: Box) -> dict: ...
```

- A 以 `hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), ("Team2/v1/"+client_id).encode("utf-8"), 600000, dklen=32)` 建立示範登入金鑰。固定示範鹽只為重現課堂流程。AS 用 USERS 內資料，Client 用實際輸入，密碼不傳給 AS。
- AES-256-GCM，金鑰固定 32 bytes，每次加密重新隨機取 12 bytes nonce，16 bytes tag，不加 AAD。使用 `pack(payload)`，回傳 `Box` 三欄各自 `b64`。先驗證 tag 通過才解析 UTF-8 JSON 物件。格式錯誤拋 `ContractError("BAD_FORMAT")`，驗證不通過拋 `ContractError("INVALID_BOX")`。
- 私有資料也用標準 Base64 字串表示臨時金鑰。放進票證前只編一次，傳入 AES 前 `unb64` 一次。`Box` 作為 JSON 子物件直接嵌入。時間一律 UTC Unix 整數秒，由 `clock(now)` 取得，每次函式只取一次。每把 session key 獨立隨機 32 bytes。
- 表中的 `dict` 只含列出的鍵，`ts1`～`ts5`、`issued_at`、`expires_at`、`ts5_plus_1` 為 int，`verified` 為 bool，`tgt`、`ticket`、`auth`、`proof` 為 Box，其餘葉節點為 str。`now` 僅作本機測試注入，不從傳入訊息讀取。

### 5.2 六個公開函式與檔名

以下簽名完整固定。`*` 後只能用關鍵字傳參。`login`、`grant` 等參數一律傳前一步的 **data**，不傳整包 Result。除步驟 1 的 `request` 外，未特別標出取鍵者均傳完整 data。所有函式不得修改輸入。

```python
# A · kerberos/kerberos_as.py
def make_as_request(client_id: str, *, now: int | None = None) -> Result: ...
def request_tgt(request: dict, password: str, *, now: int | None = None) -> Result: ...

# B · kerberos/kerberos_client.py
def make_tgs_request(login: dict, service_id: str, *, now: int | None = None) -> Result: ...
def make_service_request(grant: dict, *, now: int | None = None) -> Result: ...

# B · kerberos/kerberos_tgs.py
def request_service_ticket(tgs_request: dict, *, now: int | None = None) -> Result: ...

# B · kerberos/kerberos_server.py
def access_service(service_request: dict, *, now: int | None = None) -> Result: ...

# B · kerberos/kerberos_client.py，純本地檢查，不新增第七個傳輸事件
def verify_server(grant: dict, service_request: dict, proof: Box) -> bool: ...
```

| 步驟、事件與方向 | D 依序呼叫，`dN` 表示第 N 步成功的 data | 完整成功 data 鍵 |
|---|---|---|
| 1 · `KRB.AS_REQ` · Client → AS | `make_as_request("alice")` | `request`，內含 `client_id,tgs_id,ts1` |
| 2 · `KRB.AS_REP` · AS → Client | `request_tgt(d1["request"], password)` | `client_id,tgs_id,tgt,k_ctgs,issued_at,expires_at` |
| 3 · `KRB.TGS_REQ` · Client → TGS | `make_tgs_request(d2, "files")` | `service_id,tgt,auth` |
| 4 · `KRB.TGS_REP` · TGS → Client | `request_service_ticket(d3)` | `client_id,service_id,ticket,k_cv,issued_at,expires_at` |
| 5 · `KRB.AP_REQ` · Client → Server | `make_service_request(d4)` | `ticket,auth,ts5`，ts5 是 Client 本地留存欄位 |
| 6 · `KRB.AP_REP` · Server → Client | `access_service(d5)` | `proof`。D 必須再執行 `verify_server(d4,d5,d6["proof"])` 才顯示完成 |

步驟 1 的 method 為 `NONE`，其餘為 `AES-GCM`。成功事件的 `ciphertext` 依步驟放空字串、AS 外層回覆密文、auth 密文、TGS 外層回覆密文、auth 密文、proof 密文。取 Box 的 `ciphertext` 欄。步驟 3、5 的 `details` 另放 `ticket_ciphertext` 顯示同時傳送的票證密文。可另列 ID、時間及金鑰**名稱**，不得列金鑰值。

### 5.3 訊息內容與驗證順序

1. **A 發送請求**　建立 request，只有 client_id、tgs_id、ts1。帳號大小寫敏感，不傳密碼。空白帳號回 INVALID_INPUT。
2. **A 核發 TGT**　檢查 tgs_id、時間與帳號，查無帳號回 UNKNOWN_USER。隨機產生 k_ctgs。用 TGS_KEY 封裝 `{client_id,addr,tgs_id,k_ctgs,issued_at,expires_at}` 成 tgt。addr 固定 CLIENT_ADDR。issued_at 為現在，expires_at 為現在加 TGT_TTL。用 AS 端登入金鑰加密 `{tgs_id,k_ctgs,issued_at,expires_at,tgt}`，Client 以輸入密碼衍生金鑰實際解開後補上 client_id 得 d2。解不開回 AUTH_FAILED。Client 不得解開 tgt。
3. **B 申請服務票**　將 d2.k_ctgs 還原為 bytes，封裝 `{client_id,addr,ts3}` 成 auth，連同目標 service_id、原封不動的 tgt 傳出。票證有效期由接收端檢查。
4. **B 核發服務票**　用 TGS_KEY 解 tgt，檢查 tgs_id、票效、service_id，再由票內 k_ctgs 解 auth，核對身分、位址與 ts3。產生新 k_cv。以 SERVICE_KEY 封裝 `{client_id,addr,service_id,k_cv,issued_at,expires_at}` 成 ticket。期限為 `min(現在 + SERVICE_TTL, TGT 到期時間)`。用 k_ctgs 加密 `{service_id,k_cv,issued_at,expires_at,ticket}`。單機函式內以同把 k_ctgs 模擬 Client 解開回覆，核對目標後補 client_id 得 d4。Client 不解 ticket。
5. **B 申請存取**　以 d4.k_cv 封裝 `{client_id,addr,ts5}` 成新 auth。只傳 ticket、auth。d5.ts5 是 Client 本地保留的比對值，Server 不得拿它生成回覆。
6. **B 雙向驗證**　以 SERVICE_KEY 解 ticket，檢查服務及票效，再用票內 k_cv 解 auth，驗證身分、位址與 ts5。以 k_cv 封裝 `{ts5_plus_1: 已驗證的 ts5 + 1}` 成 proof。Client 的 verify_server 用 d4.k_cv 解 proof，比對 d5.ts5 + 1，格式或驗證錯誤均回 False。D 在追加第 6 筆事件**之前**，若本地驗證為 False，用 `result("KRB.AP_REP",6,"Server","Client","AES-GCM","Verify server","伺服器回覆不符",code="PROOF_INVALID")` 取代第 6 步結果，清除 d6，禁止顯示登入完成。

票證有效條件為 `issued_at <= now < expires_at`，等於到期秒即失效。時間戳有效條件為 `abs(now-ts) <= MAX_SKEW`。檢查票證後才檢查 auth。身分及 addr 必須互相相符，addr 必須等於 CLIENT_ADDR。此版本只檢查時間窗，不宣稱能拒絕時間窗內所有重複請求。

## 6. C 的 RSA 公鑰目錄、加解密及簽章

用 `"alice"`、`"bob"` 表示身分。D 每次新展示建立一個空的 `directory: dict[str,str]`。假設本機管理員已確認公鑰歸屬，目錄只放公鑰，不宣稱實作憑證或 CA。每位使用者一對示範用 RSA-2048 金鑰，e=65537。PEM 一律 ASCII str，公鑰 SubjectPublicKeyInfo，私鑰 PKCS#8，僅存當次工作階段。

```python
# C · rsa_module/rsa_utils.py
def generate_rsa_keys(owner: str) -> Result: ...
def rsa_encrypt(message: str, public_pem: str) -> Result: ...
def rsa_decrypt(ciphertext: str, private_pem: str) -> Result: ...

# C · rsa_module/key_distribution.py
def register_public_key(directory: dict[str, str], owner: str, public_pem: str) -> Result: ...
def get_public_key(directory: dict[str, str], owner: str) -> Result: ...

# C · rsa_module/rsa_signature.py
def sign_message(message: str, private_pem: str) -> Result: ...
def verify_signature(message: str, signature: str, public_pem: str) -> Result: ...
```

| step / event | 方向與 method | 成功 data 鍵及型別 |
|---|---|---|
| 1 · `RSA.KEYGEN` | owner → owner · `RSA-2048` | `owner,public_pem,private_pem` 均 str |
| 2 · `RSA.REGISTER` | owner → Directory · `PUBLIC-KEY` | `owner,fingerprint` 均 str |
| 3 · `RSA.LOOKUP` | Directory → Requester · `PUBLIC-KEY` | `owner,public_pem,fingerprint` 均 str |
| 4 · `RSA.ENCRYPT` | Sender → Receiver · `RSA-OAEP-SHA256` | `ciphertext` 為 Base64 str，同步放入事件 ciphertext |
| 5 · `RSA.DECRYPT` | Receiver → Receiver · `RSA-OAEP-SHA256` | `message` 為 UTF-8 解碼後 str |
| 6 · `RSA.SIGN` | Signer → Verifier · `RSA-PSS-SHA256` | `signature` 為 Base64 str、`digest` 為 hex str |
| 7 · `RSA.VERIFY` | Verifier → Verifier · `RSA-PSS-SHA256` | `verified=True`、`digest` 為當前訊息的 hex str |

- `owner` 換成實際小寫 ID，其餘角色字串依表保留。D 顯示時另註明 Sender 等對應身分。查詢事件 details 要列 `owner` 與 `fingerprint`，同時說明查詢及回覆。fingerprint 為公鑰 DER 的 SHA-256 小寫 64 位 hex。登記函式是唯一可修改傳入字典的業務函式，相同值再次登記成功，異值回 KEY_CONFLICT，原值保留。拒收私鑰作為公開金鑰。
- OAEP 明確指定 SHA-256、MGF1-SHA256、空 label。只加密非空 UTF-8 短訊息，最多 190 **bytes**，超長回 MESSAGE_TOO_LONG，不截斷。簽章用 PSS、SHA-256、MGF1-SHA256、32 bytes salt。用原始 UTF-8 位元組計算一次 SHA-256，傳雜湊物件給套件，勿再雜湊 hex 字串。簽章沒有 190 bytes 限制。
- 保留原始空格、換行和大小寫，禁止自動 strip 或 Unicode 正規化。簽章、密文及 Box 採標準 Base64，保留 padding，不插換行。有效格式但驗章不符回 `success=False, code="SIGNATURE_INVALID", data={}`。D 直接依 success 判定，失敗不可讀取 verified。
- D 先依序為 alice、bob 各自執行產生和登記。加密前查收件者公鑰，解密用收件者私鑰。簽章用簽署者私鑰，驗章前查簽署者公鑰。更改待驗訊息必須保留原簽章，不得在按驗章時重新簽章。兩個頁面共享目錄，重建時整批清空舊金鑰、結果和目錄。

## 7. 統一錯誤碼

各模組均使用下表字串，不自行翻譯或變更大小寫。失敗 details 可為空，ciphertext 留空，不回傳半成品。D 以 description 呈現中文原因。

| code | 觸發條件 | UI 下一步 |
|---|---|---|
| `OK` | 成功 | 允許下一步 |
| `INVALID_INPUT` | 空帳號、空密碼、空訊息、不支援的 RSA 登記身分 | 修正輸入 |
| `BAD_FORMAT` | 缺鍵、型別錯誤、Base64 不合法、Box 長度不符 | 檢查資料來源並重建 |
| `UNKNOWN_USER`、`AUTH_FAILED` | AS 查無使用者、密碼無法解開回覆 | 重新登入 |
| `INVALID_BOX` | 底層 GCM 驗證失敗，僅工具內使用 | 轉為對應業務碼 |
| `TICKET_INVALID`、`TICKET_EXPIRED` | 票證驗證失敗或尚未生效、已到期 | 重新登入 |
| `AUTH_INVALID`、`IDENTITY_MISMATCH` | auth 驗證失敗、帳號或位址不符 | 重新登入 |
| `CLOCK_SKEW`、`SERVICE_UNKNOWN` | 時差超過限制、tgs_id 或服務不符 | 重設時間或目標 |
| `PROOF_INVALID` | Client 無法驗證 Server | 結束本輪 |
| `KEY_NOT_FOUND`、`KEY_CONFLICT` | 查無公鑰、登記衝突 | 檢查目錄 |
| `INVALID_KEY` | PEM 不合法、金鑰種類或規格不符 | 重建金鑰 |
| `MESSAGE_TOO_LONG` | OAEP 明文超過 190 bytes | 縮短訊息 |
| `DECRYPT_FAILED` | 合法私鑰無法解開密文 | 確認收件者 |
| `SIGNATURE_INVALID` | 簽章與訊息或公鑰不符 | 顯示驗章失敗，保留原簽章 |

優先順序為缺欄與型別、空值、編碼、金鑰、密碼運算、內容核對。`get_public_key` 查無任何非空 ID 一律 KEY_NOT_FOUND。格式正確的錯誤私鑰屬 DECRYPT_FAILED。合法 Base64 但內容不符的簽章屬 SIGNATURE_INVALID。

## 8. D 的 UI 與狀態管理

```python
# app.py
def main() -> None: ...
# ui/kerberos_page.py
def show_kerberos() -> None: ...
# ui/rsa_page.py
def show_rsa() -> None: ...
# ui/signature_page.py
def show_signature() -> None: ...
```

`app.py` 以 `if __name__ == "__main__": main()` 啟動。側欄選單用 `st.radio`，選項固定為「Kerberos 驗證」「RSA 加解密」「RSA 數位簽章」。頁面只讀寫當前 `st.session_state`，不使用全域使用者狀態，不用快取保存私鑰。

| session_state 鍵 | 初值 | 更新規則 |
|---|---|---|
| `krb_status` | `"IDLE"` | IDLE → RUNNING → SUCCESS 或 FAILED。終態只能重設 |
| `krb_steps` | `{}` | 以整數 1～6 作鍵存成功 data。下一步為 len + 1。失敗即清除私有步驟，保留事件 |
| `krb_events`、`rsa_events` | 各自 `[]` | 僅在按鈕觸發時追加，重繪、切頁不重跑 |
| `rsa_keys` | `{}` | owner → generate_rsa_keys 的 data |
| `rsa_directory` | `{}` | owner → public_pem，交 C 的 register 函式修改 |
| `rsa_cipher` | `{}` | 成功後保存 sender、receiver、ciphertext 三個字串 |
| `rsa_signed` | `{}` | 成功後保存 signer、message、signature、digest 四個字串 |

- Kerberos「開始」只跑第 1 步。「下一步」執行一個步驟。「全部執行」從下一個未完成步驟跑到結束，遇錯即停。密碼用遮罩元件，只在第 2 步讀取，步驟完成後以換 widget key 或回呼清除。完成第 1 步後鎖定帳號。重設只清 Kerberos。切頁後若密碼元件消失，提示重新輸入。
- 每筆事件列出步驟、雙方、方法、說明、結果與可展開的密文。正常流程必須剛好六筆。RSA 頁可展示公鑰、示範明文、雜湊、密文與簽章。不可直接 `st.write(st.session_state)`。不得將真實密碼、私鑰、session key 放進 AI 對話、Git、截圖、日誌或共享快取。
- 尚未產生金鑰時停用 RSA 操作。重新產生先重設兩頁的狀態、歷史與舊 widget 值。切換輸入後清掉舊的成功提示。驗章頁分成「原訊息」和「待驗訊息」，簽章後複製一次，後續可獨立編輯。解密失敗清除上一次明文結果。
- Demo 可以用測試注入時間重現到期，例如步驟 4 用 `now=d2["expires_at"]`。畫面清楚標記「模擬到期」，不改真實系統時間，不在正式流程假造成功。

## 9. 可直接複製的整合測試與個人驗收

**平行開發方式**　A 尚未交付 AS 時，B 先使用 A 已完成的 config 和 AES 工具，於 `tests/test_b.py` 內以固定時間建 d2。不可把替身放進正式模組。若 AES 還未交付，先寫呼叫介面及預期結果，整合驗收一定要換回真實函式。

```python
# tests/test_b.py 的測試輔助函式
from config import CLIENT_ADDR, TGS_ID, TGS_KEY, TGT_TTL
from kerberos.aes_utils import aes_encrypt
from shared import b64

def sample_login(t: int) -> dict:
    fields = dict(client_id="alice", tgs_id=TGS_ID, k_ctgs=b64(bytes(range(32))),
                  issued_at=t, expires_at=t + TGT_TTL)
    return {**fields, "tgt": aes_encrypt(TGS_KEY, {**fields, "addr": CLIENT_ADDR})}
```

**D 複製以下區塊到 `tests/test_contract.py`**。這是介面驗收基準，使用真實模組，不以替身取代。各組尚未合併時先指定自己的測試檔執行，避免 pytest 收集未完成的模組。

```python
import json
from shared import Event, Result, VERSION
from kerberos.kerberos_as import make_as_request, request_tgt
from kerberos.kerberos_client import make_tgs_request, make_service_request, verify_server
from kerberos.kerberos_tgs import request_service_ticket
from kerberos.kerberos_server import access_service
from rsa_module.rsa_utils import generate_rsa_keys, rsa_encrypt, rsa_decrypt
from rsa_module.key_distribution import register_public_key, get_public_key
from rsa_module.rsa_signature import sign_message, verify_signature

T = 1800000000

def check(r, name, step, code="OK"):
    assert set(r) == set(Result.__annotations__)
    assert len(r["events"]) == 1
    e = r["events"][0]
    assert set(e) == set(Event.__annotations__)
    assert (e["version"], e["event"], e["step"]) == (VERSION, name, step)
    assert e["code"] == r["code"] == code
    assert e["success"] is r["success"] is (code == "OK")
    assert isinstance(r["data"], dict)
    assert all(isinstance(k, str) and isinstance(v, str)
               for k, v in e["details"].items())
    public = json.dumps(e, allow_nan=False)
    assert "PRIVATE KEY" not in public and "DemoOnly!" not in public
    if code != "OK":
        assert r["data"] == {}
    return r["data"]

def test_kerberos():
    d1 = check(make_as_request("alice", now=T), "KRB.AS_REQ", 1)
    req = d1["request"]
    check(request_tgt(req, "wrong", now=T), "KRB.AS_REP", 2, "AUTH_FAILED")
    d2 = check(request_tgt(req, "DemoOnly!2", now=T), "KRB.AS_REP", 2)
    d3 = check(make_tgs_request(d2, "files", now=T+1), "KRB.TGS_REQ", 3)
    d4 = check(request_service_ticket(d3, now=T+2), "KRB.TGS_REP", 4)
    d5 = check(make_service_request(d4, now=T+3), "KRB.AP_REQ", 5)
    d6 = check(access_service(d5, now=T+4), "KRB.AP_REP", 6)
    assert verify_server(d4, d5, d6["proof"]) is True
    assert verify_server(d4, {**d5, "ts5": T+4}, d6["proof"]) is False
    check(request_service_ticket(d3, now=d2["expires_at"]),
          "KRB.TGS_REP", 4, "TICKET_EXPIRED")
    check(access_service(d5, now=d4["expires_at"]),
          "KRB.AP_REP", 6, "TICKET_EXPIRED")

def test_rsa():
    directory, keys = {}, {}
    for owner in ("alice", "bob"):
        keys[owner] = check(generate_rsa_keys(owner), "RSA.KEYGEN", 1)
        pub = keys[owner]["public_pem"]
        check(register_public_key(directory, owner, pub), "RSA.REGISTER", 2)
        assert directory[owner] == pub
    check(get_public_key(directory, "nobody"), "RSA.LOOKUP", 3, "KEY_NOT_FOUND")
    bob = check(get_public_key(directory, "bob"), "RSA.LOOKUP", 3)["public_pem"]
    msg = "Team 2 測試  "
    ct = check(rsa_encrypt(msg, bob), "RSA.ENCRYPT", 4)["ciphertext"]
    assert check(rsa_decrypt(ct, keys["bob"]["private_pem"]),
                 "RSA.DECRYPT", 5)["message"] == msg
    check(rsa_decrypt(ct, keys["alice"]["private_pem"]),
          "RSA.DECRYPT", 5, "DECRYPT_FAILED")
    check(rsa_encrypt("a"*190, bob), "RSA.ENCRYPT", 4)
    check(rsa_encrypt("a"*191, bob), "RSA.ENCRYPT", 4, "MESSAGE_TOO_LONG")
    sig = check(sign_message(msg, keys["alice"]["private_pem"]),
                "RSA.SIGN", 6)["signature"]
    alice = check(get_public_key(directory, "alice"), "RSA.LOOKUP", 3)["public_pem"]
    assert check(verify_signature(msg, sig, alice), "RSA.VERIFY", 7)["verified"] is True
    check(verify_signature(msg+"!", sig, alice), "RSA.VERIFY", 7, "SIGNATURE_INVALID")
```

### 每人另測的最低案例

| 人員 | 必測情境 | 合格條件 |
|---|---|---|
| A | 中文 JSON 來回、同文兩次加密、改 tag、未知帳號、錯密碼 | 正確還原，nonce 不同，錯誤依序 INVALID_BOX、UNKNOWN_USER、AUTH_FAILED |
| B | 票證到期前 1 秒與到期當秒、時差 60/61 秒、錯誤服務、身分不符、錯誤 proof | 針對每案固定其他有效條件，邊界分別通過/拒絕，錯誤 proof 回 False |
| C | 公鑰重複登記、衝突、私鑰誤登、中文 63/64 個「中」、錯公鑰驗章 | 相同值允許、衝突保留原值、拒收私鑰、189 bytes 通過而 192 超限、錯公鑰驗章失敗 |
| D | Streamlit AppTest 或同等 UI 自動測試，加人工錄影走查 | 單步和一次跑完均六筆，第 2 步失敗不跑第 3 步，重設清空，切頁保留金鑰，重建後舊結果消失 |

個人測試範例為 `python -m pytest tests/test_b.py -q`，請使用虛擬環境的 Python。整合時 D 跑 `python -m pytest -q`，不允許用 skip、硬編成功結果或修改測試降低條件。隨機密文和簽章只檢驗能否解密或驗證，不比較兩次輸出是否相同。

## 10. 合併、變更與交付檢查

1. D 先交共用骨架。A 優先合併 config 及 AES。B 更新分支取得 A 的工具。C 的 RSA 可獨立合併。D 在 A、B、C 均可匯入後合併整合測試與 UI。每次只提交自己名下檔案。
2. 若發現別組函式命名或欄位不合，附上「檔名、函式、預期、實際、最短重現指令」通知原作者。不得私加別名、第二種回傳格式或偷偷用假資料補缺。
3. 若契約確實需要改，由 D 與受影響者先決定再更新 `contract.md`、`shared.VERSION`、範例及測試，同步通知所有人重新提供新版給 AI。破壞既有介面升主版，新增相容功能升次版，文字修訂升修訂版。
4. `.gitignore` 至少排除 `.venv/`、`__pycache__/`、`.pytest_cache/`、`.env`、`*.pem`、`*.key`。README 列安裝、啟動、虛構帳密、成功與失敗示範、套件版本、限制、分工及課本對照結果。
5. 建議 12/31 前個別模組完成，1/2 前通過整合，1/3 試講，1/4 錄影與輸出，1/5 前完成上傳。所有人各自修正負責模組，D 不承擔其他人的程式重寫。

**交給 D 的訊息範本**

```text
組員／契約版本／分支／commit：
已交檔案：
實測指令與結果（通過、失敗、未執行）：
成功案例與預期錯誤碼：
需要其他人配合或已知限制：
個人投影片內容、截圖與 AI 紀錄位置：
```

**錄影前全員確認**

- [ ] 從乾淨環境安裝，所有測試通過，三個頁面都能開啟。
- [ ] 六個方向、內容及密文已核對課本，能說明哪一方有權解開哪張票。
- [ ] 展示正確登入、錯誤密碼或過期票、目錄查詢、加解密、原文驗章成功及改文驗章失敗。
- [ ] 影片實際至少 20 分鐘、PDF 至少 10 頁，附完整 AI 紀錄及開發過程，最後列參考文獻。各人能解釋自己的程式。
- [ ] 檢查影片聲音、字體、資料遮罩和 PDF 頁序，確認兩個檔案已上傳。

## 11. 每位組員直接貼給 AI 的提示詞

將下方「我的角色」改成自己的字母。附上整份 contract.md、現有 shared.py、可用的相依模組及課本相關頁面。不要提供任何真實帳密。

```text
我的角色為【A / B / C / D，保留一個】，請用繁體中文協助我完成 Team 2 的工作。
請先完整閱讀附上的 contract.md，回覆你讀到的版本、我的檔案清單、相依函式、輸入輸出及測試計畫。
接著依契約實作我負責的全部程式與測試。按完整相對路徑逐檔提供可直接儲存的內容，若能操作專案則直接修改我名下檔案。
嚴格沿用簽名、參數位置、欄位、資料型別、事件、錯誤碼、大小寫、編碼和目錄。使用共用 shared.py，勿在其他檔重建共用型別。
不修改別人的檔案、不新增套件、不把私有運算資料整包印出。若相依模組未交付，只在我的測試檔建立必要的替身並標明限制。
若文件與現有程式衝突，列出具體差異與受影響的呼叫，先完成不衝突的部分，不要自行更改共同介面。
每一階段提供 Windows PowerShell 操作、測試指令、預期結果與失敗排查。能執行就實測，不能執行就標明未執行。
最後逐項對照我的驗收條件，提供交接訊息、講稿重點與本次 AI 使用紀錄草稿，不虛構執行結果或尚未提供的課本內容。
```

### 各組員可追加的一句話

- **A**　先完成 config、aes_utils 和工具測試，讓 B 可以立刻開始。解釋 AS 與 Client 各自如何取得登入金鑰。
- **B**　先使用第 9 節的 sample_login 測試步驟 3～6，再換用 A 的真實回傳，特別檢查票效與雙向驗證。
- **C**　先跑目錄和兩人金鑰測試，再做中文長度邊界及改文驗章。確認所有失敗 data 清空。
- **D**　先照第 3 節建立共用骨架並交給其他人，再用第 4 節範例設計畫面，最終切換為真實模組並跑第 9 節測試。

### 核對資料

- 課程作業 `final_project_2026.pdf` 第 1、4 頁。正式報告另補課本書名、版本、章節與 P.510–524，特別核對 P.516。
- [Kerberos V4 驗證流程補充教材](https://faculty.ksu.edu.sa/sites/default/files/chapter_15.pdf)
- [PyCryptodome AES-GCM](https://www.pycryptodome.org/src/cipher/modern)、[RSA-OAEP](https://www.pycryptodome.org/src/cipher/oaep)、[RFC 8017，RSA 加密與簽章](https://www.rfc-editor.org/rfc/rfc8017)

套件文件用來核對實作，正式簡報仍應列入老師要求的書籍章節或學術論文。
