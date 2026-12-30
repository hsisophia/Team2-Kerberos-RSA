"""RSA-PSS 數位簽章與驗章（契約第 6 節，step 6、7）。"""
from __future__ import annotations

from functools import partial

from Crypto.Hash import SHA256
from Crypto.Signature import pss

from rsa_module.rsa_utils import (ERROR_TEXT, check_text, encode_message,
                                  key_fingerprint, load_private_key,
                                  load_public_key)
from shared import ContractError, Result, b64, result, unb64

SALT_BYTES = 32


def sign_message(message: str, private_pem: str) -> Result:
    """step 6：簽署者用自己的私鑰簽章。"""
    event = partial(result, "RSA.SIGN", 6, "Signer", "Verifier",
                    "RSA-PSS-SHA256", "Sign message")
    try:
        check_text(message, private_pem)
        raw = encode_message(message)
        key = load_private_key(private_pem)
    except ContractError as exc:
        return event(ERROR_TEXT[exc.code], code=exc.code)

    digest = SHA256.new(raw)    # 只雜湊一次，直接把雜湊物件交給 PSS
    signature = b64(pss.new(key, salt_bytes=SALT_BYTES).sign(digest))
    return event("簽署者先算訊息的 SHA-256，再用自己的私鑰簽章。",
                 data={"signature": signature, "digest": digest.hexdigest()},
                 details={"digest": digest.hexdigest(), "signature": signature,
                          "key_fingerprint": key_fingerprint(key)})


def verify_signature(message: str, signature: str, public_pem: str) -> Result:
    """step 7：驗章者用簽署者的公鑰驗證。"""
    event = partial(result, "RSA.VERIFY", 7, "Verifier", "Verifier",
                    "RSA-PSS-SHA256", "Verify signature")
    try:
        check_text(message, signature, public_pem)
        raw = encode_message(message)
        signature_raw = unb64(signature)
        key = load_public_key(public_pem)
        digest = SHA256.new(raw)
        try:
            pss.new(key, salt_bytes=SALT_BYTES).verify(digest, signature_raw)
        except ValueError as exc:
            raise ContractError("SIGNATURE_INVALID") from exc
    except ContractError as exc:
        return event(ERROR_TEXT[exc.code], code=exc.code)

    return event("驗章成功，訊息沒有被修改，且確實由該公鑰的主人簽署。",
                 data={"verified": True, "digest": digest.hexdigest()},
                 details={"digest": digest.hexdigest(),
                          "key_fingerprint": key_fingerprint(key)})
