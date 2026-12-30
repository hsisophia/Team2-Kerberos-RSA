"""步驟 4。TGS 與 Server 使用相同的驗票及驗證器檢查順序。"""

from secrets import token_bytes

from config import CLIENT_ADDR, MAX_SKEW, SERVICE_ID, SERVICE_KEY, SERVICE_TTL, TGS_ID, TGS_KEY
from kerberos.aes_utils import aes_encrypt
from kerberos.kerberos_client import _decode, _failure, _fields, _now, _open
from shared import Box, ContractError, Result, b64, result

_TGS_REP = ("KRB.TGS_REP", 4, "TGS", "Client", "AES-GCM", "Receive service ticket")


def _check_ticket(ticket: dict, target: str, expected: str, now: int) -> None:
    if ticket[target] != expected:
        raise ContractError("SERVICE_UNKNOWN")
    if now < ticket["issued_at"]:
        raise ContractError("TICKET_INVALID")
    if now >= ticket["expires_at"]:
        raise ContractError("TICKET_EXPIRED")


def _check_auth(ticket: dict, key: bytes, auth: Box, stamp: str, now: int) -> int:
    fields = _open(key, auth, "AUTH_INVALID")
    _fields(fields, client_id=str, addr=str, **{stamp: int})
    if (not ticket["client_id"].strip() or fields["client_id"] != ticket["client_id"]
            or fields["addr"] != ticket["addr"] or fields["addr"] != CLIENT_ADDR):
        raise ContractError("IDENTITY_MISMATCH")
    if abs(now - fields[stamp]) > MAX_SKEW:
        raise ContractError("CLOCK_SKEW")
    return fields[stamp]


def request_service_ticket(tgs_request: dict, *, now: int | None = None) -> Result:
    try:
        t = _now(now)
        _fields(tgs_request, service_id=str, tgt=dict, auth=dict)
        tgt = _open(TGS_KEY, tgs_request["tgt"], "TICKET_INVALID")
        _fields(tgt, client_id=str, addr=str, tgs_id=str, k_ctgs=str,
                issued_at=int, expires_at=int)
        _check_ticket(tgt, "tgs_id", TGS_ID, t)
        if tgs_request["service_id"] != SERVICE_ID:
            raise ContractError("SERVICE_UNKNOWN")
        key = _decode(tgt["k_ctgs"], 32)
        _check_auth(tgt, key, tgs_request["auth"], "ts3", t)

        expires = min(t + SERVICE_TTL, tgt["expires_at"])
        common = dict(service_id=SERVICE_ID, k_cv=b64(token_bytes(32)),
                      issued_at=t, expires_at=expires)
        ticket = aes_encrypt(SERVICE_KEY, {**common, "client_id": tgt["client_id"],
                                          "addr": tgt["addr"]})
        reply = aes_encrypt(key, {**common, "ticket": ticket})

        # 單機模擬 Client 解開外層回覆。內層 ticket 僅交給 Server。
        grant = _open(key, reply, "TICKET_INVALID")
        _fields(grant, service_id=str, k_cv=str, issued_at=int, expires_at=int, ticket=dict)
        if grant["service_id"] != tgs_request["service_id"]:
            raise ContractError("SERVICE_UNKNOWN")
    except ContractError as exc:
        return _failure(_TGS_REP, exc)
    return result(*_TGS_REP, "TGS 核發服務票，Client 已解開回覆並核對服務。",
                  data={**grant, "client_id": tgt["client_id"]},
                  ciphertext=reply["ciphertext"],
                  details={"service_id": SERVICE_ID, "issued_at": str(t),
                           "expires_at": str(expires)})
