"""A · Kerberos V4 步驟 1（AS_REQ）與步驟 2（AS_REP）。"""
from secrets import token_bytes

from config import CLIENT_ADDR, MAX_SKEW, TGS_ID, TGS_KEY, TGT_TTL, USERS
from kerberos.aes_utils import aes_decrypt, aes_encrypt, derive_client_key
from shared import ContractError, Result, b64, clock, result

REQUEST_KEYS = {"client_id", "tgs_id", "ts1"}

FAIL_TEXT = {
    "BAD_FORMAT": "登入請求格式錯誤，請重新開始。",
    "INVALID_INPUT": "帳號或密碼不可為空。",
    "SERVICE_UNKNOWN": "TGS 名稱不符，請確認目標。",
    "CLOCK_SKEW": "請求時間與 AS 時鐘相差超過允許範圍，請重新開始。",
    "UNKNOWN_USER": "查無此帳號，請重新登入。",
    "AUTH_FAILED": "無法驗證登入回覆，請重新登入。",
}


def _fail_step1(code: str) -> Result:
    return result("KRB.AS_REQ", 1, "Client", "AS", "NONE", "Request TGT",
                  FAIL_TEXT[code], code=code)


def _fail_step2(code: str) -> Result:
    return result("KRB.AS_REP", 2, "AS", "Client", "AES-GCM", "Receive TGT",
                  FAIL_TEXT[code], code=code)


def make_as_request(client_id: str, *, now: int | None = None) -> Result:
    if not isinstance(client_id, str):
        return _fail_step1("BAD_FORMAT")
    if client_id.strip() == "":
        return _fail_step1("INVALID_INPUT")
    t = clock(now)
    request = {"client_id": client_id, "tgs_id": TGS_ID, "ts1": t}
    return result("KRB.AS_REQ", 1, "Client", "AS", "NONE", "Request TGT",
                  "使用者向 AS 申請登入票證。",
                  data={"request": request},
                  details={"client_id": client_id, "tgs_id": TGS_ID, "ts1": str(t)})


def request_tgt(request: dict, password: str, *, now: int | None = None) -> Result:
    # 1. 缺欄與型別
    if (not isinstance(request, dict) or set(request) != REQUEST_KEYS
            or not isinstance(request["client_id"], str)
            or not isinstance(request["tgs_id"], str)
            or type(request["ts1"]) is not int
            or not isinstance(password, str)):
        return _fail_step2("BAD_FORMAT")
    client_id, tgs_id, ts1 = request["client_id"], request["tgs_id"], request["ts1"]
    # 2. 空值
    if client_id.strip() == "" or password == "":
        return _fail_step2("INVALID_INPUT")
    # 3. AS 端：tgs_id、時間、帳號
    t = clock(now)
    if tgs_id != TGS_ID:
        return _fail_step2("SERVICE_UNKNOWN")
    if abs(t - ts1) > MAX_SKEW:
        return _fail_step2("CLOCK_SKEW")
    if client_id not in USERS:
        return _fail_step2("UNKNOWN_USER")

    # 4. AS 核發 TGT
    k_ctgs = b64(token_bytes(32))
    issued_at, expires_at = t, t + TGT_TTL
    tgt = aes_encrypt(TGS_KEY, {
        "client_id": client_id, "addr": CLIENT_ADDR, "tgs_id": TGS_ID,
        "k_ctgs": k_ctgs, "issued_at": issued_at, "expires_at": expires_at,
    })
    as_key = derive_client_key(client_id, USERS[client_id])
    reply = aes_encrypt(as_key, {
        "tgs_id": TGS_ID, "k_ctgs": k_ctgs,
        "issued_at": issued_at, "expires_at": expires_at, "tgt": tgt,
    })

    # 5. Client 以輸入密碼衍生金鑰，實際解開 AS 回覆（不解 tgt）
    client_key = derive_client_key(client_id, password)
    try:
        opened = aes_decrypt(client_key, reply)
    except ContractError as exc:
        return _fail_step2("AUTH_FAILED" if exc.code == "INVALID_BOX" else exc.code)

    d2 = {"client_id": client_id, **opened}
    return result("KRB.AS_REP", 2, "AS", "Client", "AES-GCM", "Receive TGT",
                  "AS 核發 TGT；Client 以密碼衍生的金鑰解開回覆，取得 k_ctgs。",
                  data=d2, ciphertext=reply["ciphertext"],
                  details={"client_id": client_id, "tgs_id": TGS_ID,
                           "issued_at": str(issued_at), "expires_at": str(expires_at),
                           "reply_key": "K_c（由密碼衍生）",
                           "tgt_key": "TGS_KEY", "session_key": "k_ctgs"})
