"""步驟 6。Server 僅從已驗證的 authenticator 取得 TS5。"""

from config import SERVICE_ID, SERVICE_KEY
from kerberos.aes_utils import aes_encrypt
from kerberos.kerberos_client import _decode, _failure, _fields, _now, _open
from kerberos.kerberos_tgs import _check_auth, _check_ticket
from shared import ContractError, Result, result

_AP_REP = ("KRB.AP_REP", 6, "Server", "Client", "AES-GCM", "Verify server")


def access_service(service_request: dict, *, now: int | None = None) -> Result:
    try:
        t = _now(now)
        _fields(service_request, ticket=dict, auth=dict, ts5=int)
        ticket = _open(SERVICE_KEY, service_request["ticket"], "TICKET_INVALID")
        _fields(ticket, client_id=str, addr=str, service_id=str, k_cv=str,
                issued_at=int, expires_at=int)
        _check_ticket(ticket, "service_id", SERVICE_ID, t)
        key = _decode(ticket["k_cv"], 32)
        ts5 = _check_auth(ticket, key, service_request["auth"], "ts5", t)
        proof = aes_encrypt(key, {"ts5_plus_1": ts5 + 1})
    except ContractError as exc:
        return _failure(_AP_REP, exc)
    return result(*_AP_REP, "Server 已驗票並回傳證明，仍須由 Client 核對。",
                  data={"proof": proof}, ciphertext=proof["ciphertext"])
