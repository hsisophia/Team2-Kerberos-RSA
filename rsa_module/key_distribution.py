"""可信公鑰目錄：登記與查詢（契約第 6 節，step 2、3）。"""
from __future__ import annotations

from functools import partial

from rsa_module.rsa_utils import (ERROR_TEXT, OWNERS, check_text,
                                  key_fingerprint, load_public_key)
from shared import ContractError, Result, result


def _check_directory(directory: object) -> None:
    if not isinstance(directory, dict):
        raise ContractError("BAD_FORMAT")


def register_public_key(directory: dict[str, str], owner: str,
                        public_pem: str) -> Result:
    """step 2：把公鑰登記到目錄。這是唯一會修改 directory 的函式。"""
    name = owner if isinstance(owner, str) else ""
    event = partial(result, "RSA.REGISTER", 2, name, "Directory",
                    "PUBLIC-KEY", "Register public key")
    try:
        _check_directory(directory)
        check_text(owner, public_pem)
        if owner not in OWNERS:
            raise ContractError("INVALID_INPUT")
        fingerprint = key_fingerprint(load_public_key(public_pem))
        if directory.get(owner, public_pem) != public_pem:
            raise ContractError("KEY_CONFLICT")
    except ContractError as exc:
        return event(ERROR_TEXT[exc.code], code=exc.code)

    directory[owner] = public_pem
    info = {"owner": owner, "fingerprint": fingerprint}
    return event(f"{owner} 把公鑰登記到公開目錄。", data=info, details=dict(info))


def get_public_key(directory: dict[str, str], owner: str) -> Result:
    """step 3：向目錄查詢某人的公鑰。"""
    event = partial(result, "RSA.LOOKUP", 3, "Directory", "Requester",
                    "PUBLIC-KEY", "Look up public key")
    try:
        _check_directory(directory)
        check_text(owner)
        if owner == "":
            raise ContractError("INVALID_INPUT")
        if owner not in directory:
            raise ContractError("KEY_NOT_FOUND")
        public_pem = directory[owner]
        check_text(public_pem)
        fingerprint = key_fingerprint(load_public_key(public_pem))
    except ContractError as exc:
        return event(ERROR_TEXT[exc.code], code=exc.code)

    return event(f"查詢者向目錄要求 {owner} 的公鑰，目錄回覆公鑰與指紋。",
                 data={"owner": owner, "public_pem": public_pem,
                       "fingerprint": fingerprint},
                 details={"owner": owner, "fingerprint": fingerprint})
