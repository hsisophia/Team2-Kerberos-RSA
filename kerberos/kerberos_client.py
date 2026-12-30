"""Kerberos V4 步驟 3、5 與本地雙向驗證。Client 不解開任何票證。"""

from config import CLIENT_ADDR
from kerberos.aes_utils import aes_decrypt, aes_encrypt
from shared import Box, ContractError, Result, b64, clock, result, unb64

_TGS_REQ = ("KRB.TGS_REQ", 3, "Client", "TGS", "AES-GCM", "Request service ticket")
_AP_REQ = ("KRB.AP_REQ", 5, "Client", "Server", "AES-GCM", "Request service")

# B 三個模組共用的私有檢查，資料型別與事件一律沿用 shared。
_ERRORS = {
    "BAD_FORMAT": "欄位、型別或編碼不符，請重新建立請求。",
    "INVALID_INPUT": "帳號不可空白，請重新登入。",
    "SERVICE_UNKNOWN": "目標服務或 TGS 不符，請檢查設定。",
    "TICKET_INVALID": "票證無法驗證或尚未生效，請重新登入。",
    "TICKET_EXPIRED": "票證已到期，請重新登入。",
    "AUTH_INVALID": "無法驗證身分驗證器，請重新登入。",
    "IDENTITY_MISMATCH": "帳號或位址不符，請重新登入。",
    "CLOCK_SKEW": "時間差超出容許範圍，請校正時間。",
}


def _failure(event: tuple, exc: ContractError) -> Result:
    return result(*event, _ERRORS[exc.code], code=exc.code)


def _fields(obj: dict, **schema: type) -> None:
    # bool 是 int 的子類，時間欄位須排除 True 和 False。
    if (not isinstance(obj, dict) or obj.keys() != schema.keys()
            or any(type(obj[k]) is not kind for k, kind in schema.items())):
        raise ContractError("BAD_FORMAT")


def _now(now: int | None) -> int:
    t = clock(now)
    if type(t) is not int:
        raise ContractError("BAD_FORMAT")
    return t


def _decode(value: str, size: int | None = None) -> bytes:
    raw = unb64(value)
    if not raw or (size is not None and len(raw) != size) or b64(raw) != value:
        raise ContractError("BAD_FORMAT")
    return raw


def _box(box: Box) -> None:
    _fields(box, nonce=str, ciphertext=str, tag=str)
    _decode(box["nonce"], 12)
    _decode(box["tag"], 16)
    _decode(box["ciphertext"])


def _open(key: bytes, box: Box, invalid: str) -> dict:
    _box(box)
    try:
        return aes_decrypt(key, box)
    except ContractError as exc:
        if exc.code == "INVALID_BOX":
            raise ContractError(invalid) from exc
        raise


def _grant_key(grant: dict) -> bytes:
    _fields(grant, client_id=str, service_id=str, ticket=dict, k_cv=str,
            issued_at=int, expires_at=int)
    if not grant["client_id"].strip():
        raise ContractError("INVALID_INPUT")
    _box(grant["ticket"])
    return _decode(grant["k_cv"], 32)


def make_tgs_request(login: dict, service_id: str, *, now: int | None = None) -> Result:
    try:
        t = _now(now)
        _fields(login, client_id=str, tgs_id=str, tgt=dict, k_ctgs=str,
                issued_at=int, expires_at=int)
        if type(service_id) is not str:
            raise ContractError("BAD_FORMAT")
        if not login["client_id"].strip():
            raise ContractError("INVALID_INPUT")
        _box(login["tgt"])
        key = _decode(login["k_ctgs"], 32)
        auth = aes_encrypt(key, dict(client_id=login["client_id"], addr=CLIENT_ADDR, ts3=t))
    except ContractError as exc:
        return _failure(_TGS_REQ, exc)
    return result(*_TGS_REQ, "Client 以 TGT 和驗證器申請服務票。",
                  data=dict(service_id=service_id, tgt=login["tgt"], auth=auth),
                  ciphertext=auth["ciphertext"],
                  details={"ts3": str(t), "ticket_ciphertext": login["tgt"]["ciphertext"]})


def make_service_request(grant: dict, *, now: int | None = None) -> Result:
    try:
        t = _now(now)
        key = _grant_key(grant)
        auth = aes_encrypt(key, dict(client_id=grant["client_id"], addr=CLIENT_ADDR, ts5=t))
    except ContractError as exc:
        return _failure(_AP_REQ, exc)
    return result(*_AP_REQ, "Client 送出服務票和新的驗證器，另在本機保留時間。",
                  data=dict(ticket=grant["ticket"], auth=auth, ts5=t),
                  ciphertext=auth["ciphertext"],
                  details={"ticket_ciphertext": grant["ticket"]["ciphertext"]})


def verify_server(grant: dict, service_request: dict, proof: Box) -> bool:
    """只比對 Client 留存的時間，不發事件，也不讀取系統時鐘。"""
    try:
        key = _grant_key(grant)
        _fields(service_request, ticket=dict, auth=dict, ts5=int)
        _box(service_request["ticket"])
        _box(service_request["auth"])
        payload = _open(key, proof, "PROOF_INVALID")
        _fields(payload, ts5_plus_1=int)
        return payload["ts5_plus_1"] == service_request["ts5"] + 1
    except ContractError:
        return False
