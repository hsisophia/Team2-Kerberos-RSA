"""A · AES-256-GCM 與登入金鑰衍生。只提供工具，不發事件。"""
import hashlib
import json
from secrets import token_bytes

from Crypto.Cipher import AES

from shared import Box, ContractError, b64, pack, unb64

KEY_LEN, NONCE_LEN, TAG_LEN = 32, 12, 16
PBKDF2_ROUNDS = 600_000
BOX_KEYS = {"nonce", "ciphertext", "tag"}


def derive_client_key(client_id: str, password: str) -> bytes:
    salt = ("Team2/v1/" + client_id).encode("utf-8")
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt,
                               PBKDF2_ROUNDS, dklen=KEY_LEN)


def _check_key(key: bytes) -> None:
    if not isinstance(key, bytes) or len(key) != KEY_LEN:
        raise ContractError("BAD_FORMAT")


def aes_encrypt(key: bytes, payload: dict) -> Box:
    _check_key(key)
    if not isinstance(payload, dict):
        raise ContractError("BAD_FORMAT")
    try:
        raw = pack(payload)
    except (TypeError, ValueError) as exc:
        raise ContractError("BAD_FORMAT") from exc
    nonce = token_bytes(NONCE_LEN)
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce, mac_len=TAG_LEN)
    ciphertext, tag = cipher.encrypt_and_digest(raw)
    return Box(nonce=b64(nonce), ciphertext=b64(ciphertext), tag=b64(tag))


def aes_decrypt(key: bytes, box: Box) -> dict:
    _check_key(key)
    if (not isinstance(box, dict) or set(box) != BOX_KEYS
            or not all(isinstance(v, str) for v in box.values())):
        raise ContractError("BAD_FORMAT")
    nonce, ciphertext, tag = unb64(box["nonce"]), unb64(box["ciphertext"]), unb64(box["tag"])
    if len(nonce) != NONCE_LEN or len(tag) != TAG_LEN:
        raise ContractError("BAD_FORMAT")
    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce, mac_len=TAG_LEN)
    try:
        raw = cipher.decrypt_and_verify(ciphertext, tag)   # 先驗 tag
    except ValueError as exc:
        raise ContractError("INVALID_BOX") from exc
    try:
        obj = json.loads(raw.decode("utf-8"))              # 再解析
    except (UnicodeDecodeError, ValueError) as exc:
        raise ContractError("BAD_FORMAT") from exc
    if not isinstance(obj, dict):
        raise ContractError("BAD_FORMAT")
    return obj
