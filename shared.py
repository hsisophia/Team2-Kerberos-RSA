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
