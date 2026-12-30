"""RSA 金鑰產生、加密與解密（契約第 6 節，step 1、4、5）。"""
from __future__ import annotations

from functools import partial

from Crypto.Cipher import PKCS1_OAEP
from Crypto.Hash import SHA256
from Crypto.PublicKey import RSA

from shared import ContractError, Result, b64, result, unb64

OWNERS = ("alice", "bob")   # 展示用的兩個身分
KEY_BITS = 2048
PUBLIC_E = 65537
MAX_OAEP_BYTES = 190        # 256 - 2 * 32 - 2，RSA-2048 搭配 SHA-256 的上限

# 錯誤碼對應的中文說明，三個 RSA 檔案共用
ERROR_TEXT = {
    "INVALID_INPUT": "輸入為空白，或不是支援的身分，請修正輸入。",
    "BAD_FORMAT": "資料格式錯誤，請檢查資料來源並重建。",
    "KEY_NOT_FOUND": "目錄中查無此人的公鑰，請先登記。",
    "KEY_CONFLICT": "此身分已登記不同的公鑰，保留原本的公鑰。",
    "INVALID_KEY": "金鑰不合法，或種類、規格不符，請重建金鑰。",
    "MESSAGE_TOO_LONG": "明文超過 190 bytes，請縮短訊息。",
    "DECRYPT_FAILED": "無法解開密文，請確認使用的是收件者的私鑰。",
    "SIGNATURE_INVALID": "驗章失敗，訊息可能被修改，或公鑰不是簽署者的。",
}


# ---------- 三個 RSA 檔案共用的檢查工具（不發事件，錯誤拋 ContractError） ----------

def check_text(*values: object) -> None:
    """確認每個參數都是字串。"""
    if not all(isinstance(value, str) for value in values):
        raise ContractError("BAD_FORMAT")


def encode_message(message: str) -> bytes:
    """訊息轉成 UTF-8 bytes。保留空格與換行，不做任何修改。"""
    if message == "":
        raise ContractError("INVALID_INPUT")
    try:
        return message.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ContractError("BAD_FORMAT") from exc


def _load_key(pem: str, header: str) -> RSA.RsaKey:
    if not pem.strip().startswith(header):
        raise ContractError("INVALID_KEY")
    try:
        key = RSA.import_key(pem)
    except (ValueError, IndexError, TypeError) as exc:
        raise ContractError("INVALID_KEY") from exc
    if key.size_in_bits() != KEY_BITS or key.e != PUBLIC_E:
        raise ContractError("INVALID_KEY")
    return key


def load_public_key(pem: str) -> RSA.RsaKey:
    """讀取公鑰。拿私鑰來當公鑰會被拒收。"""
    key = _load_key(pem, "-----BEGIN PUBLIC KEY-----")
    if key.has_private() or "PRIVATE KEY" in pem:
        raise ContractError("INVALID_KEY")
    return key


def load_private_key(pem: str) -> RSA.RsaKey:
    """讀取 PKCS#8 私鑰。"""
    key = _load_key(pem, "-----BEGIN PRIVATE KEY-----")
    if not key.has_private():
        raise ContractError("INVALID_KEY")
    return key


def key_fingerprint(key: RSA.RsaKey) -> str:
    """公鑰 DER 的 SHA-256，64 位小寫 hex。"""
    return SHA256.new(key.public_key().export_key(format="DER")).hexdigest()


# ---------- 對外的三個業務函式 ----------

def generate_rsa_keys(owner: str) -> Result:
    """step 1：產生一對 RSA-2048 金鑰。"""
    name = owner if isinstance(owner, str) else ""
    event = partial(result, "RSA.KEYGEN", 1, name, name,
                    "RSA-2048", "Generate key pair")
    try:
        check_text(owner)
        if owner not in OWNERS:
            raise ContractError("INVALID_INPUT")
    except ContractError as exc:
        return event(ERROR_TEXT[exc.code], code=exc.code)

    key = RSA.generate(KEY_BITS, e=PUBLIC_E)
    data = {
        "owner": owner,
        "public_pem": key.public_key().export_key(format="PEM").decode("ascii"),
        "private_pem": key.export_key(format="PEM", pkcs=8).decode("ascii"),
    }
    return event(f"{owner} 產生一對 RSA-2048 金鑰，私鑰自己保管。", data=data,
                 details={"owner": owner, "fingerprint": key_fingerprint(key)})


def rsa_encrypt(message: str, public_pem: str) -> Result:
    """step 4：用收件者的公鑰加密。"""
    event = partial(result, "RSA.ENCRYPT", 4, "Sender", "Receiver",
                    "RSA-OAEP-SHA256", "Encrypt message")
    try:
        check_text(message, public_pem)
        raw = encode_message(message)
        key = load_public_key(public_pem)
        if len(raw) > MAX_OAEP_BYTES:
            raise ContractError("MESSAGE_TOO_LONG")
    except ContractError as exc:
        return event(ERROR_TEXT[exc.code], code=exc.code)

    # hashAlgo 同時決定 OAEP 的雜湊與 MGF1 的雜湊
    cipher = PKCS1_OAEP.new(key, hashAlgo=SHA256, label=b"")
    ciphertext = b64(cipher.encrypt(raw))
    return event("傳送者用收件者的公鑰加密訊息。",
                 data={"ciphertext": ciphertext}, ciphertext=ciphertext,
                 details={"plaintext_bytes": str(len(raw)),
                          "key_fingerprint": key_fingerprint(key)})


def rsa_decrypt(ciphertext: str, private_pem: str) -> Result:
    """step 5：收件者用自己的私鑰解密。"""
    event = partial(result, "RSA.DECRYPT", 5, "Receiver", "Receiver",
                    "RSA-OAEP-SHA256", "Decrypt message")
    try:
        check_text(ciphertext, private_pem)
        raw = unb64(ciphertext)
        key = load_private_key(private_pem)
        try:
            cipher = PKCS1_OAEP.new(key, hashAlgo=SHA256, label=b"")
            message = cipher.decrypt(raw).decode("utf-8")
        except ValueError as exc:   # 金鑰不對、密文被改、不是 UTF-8
            raise ContractError("DECRYPT_FAILED") from exc
    except ContractError as exc:
        return event(ERROR_TEXT[exc.code], code=exc.code)

    return event("收件者用自己的私鑰解開密文。",
                 data={"message": message}, ciphertext=ciphertext,
                 details={"key_fingerprint": key_fingerprint(key)})
