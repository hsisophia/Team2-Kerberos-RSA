"""C 的 RSA 模組測試。"""
import json

import pytest
from Crypto.PublicKey import RSA

from rsa_module.key_distribution import get_public_key, register_public_key
from rsa_module.rsa_signature import sign_message, verify_signature
from rsa_module.rsa_utils import generate_rsa_keys, rsa_decrypt, rsa_encrypt
from shared import Event, Result


def check(r, name, step, code="OK"):
    """每個結果都要符合契約第 4 節的格式。"""
    assert set(r) == set(Result.__annotations__)
    assert len(r["events"]) == 1
    e = r["events"][0]
    assert set(e) == set(Event.__annotations__)
    assert (e["event"], e["step"]) == (name, step)
    assert e["code"] == r["code"] == code
    assert e["success"] is r["success"] is (code == "OK")
    assert all(isinstance(k, str) and isinstance(v, str)
               for k, v in e["details"].items())
    assert "PRIVATE KEY" not in json.dumps(e)
    if code != "OK":
        assert r["data"] == {} and e["ciphertext"] == ""
    return r["data"]


@pytest.fixture(scope="module")
def keys():
    return {o: check(generate_rsa_keys(o), "RSA.KEYGEN", 1) for o in ("alice", "bob")}


def test_keygen_format(keys):
    assert keys["alice"]["public_pem"] != keys["bob"]["public_pem"]
    for k in keys.values():
        assert k["public_pem"].startswith("-----BEGIN PUBLIC KEY-----")
        assert k["private_pem"].startswith("-----BEGIN PRIVATE KEY-----")
        key = RSA.import_key(k["private_pem"])
        assert (key.size_in_bits(), key.e) == (2048, 65537)


@pytest.mark.parametrize("owner,code", [("", "INVALID_INPUT"), ("eve", "INVALID_INPUT"),
                                        ("Alice", "INVALID_INPUT"), (None, "BAD_FORMAT")])
def test_keygen_bad_owner(owner, code):
    check(generate_rsa_keys(owner), "RSA.KEYGEN", 1, code)


def test_register_same_key_twice(keys):
    directory, pub = {}, keys["alice"]["public_pem"]
    first = check(register_public_key(directory, "alice", pub), "RSA.REGISTER", 2)
    again = check(register_public_key(directory, "alice", pub), "RSA.REGISTER", 2)
    assert first == again and directory == {"alice": pub}
    found = check(get_public_key(directory, "alice"), "RSA.LOOKUP", 3)
    assert found["public_pem"] == pub
    assert found["fingerprint"] == first["fingerprint"]
    assert len(found["fingerprint"]) == 64


def test_register_conflict_keeps_original(keys):
    pub = keys["alice"]["public_pem"]
    directory = {"alice": pub}
    check(register_public_key(directory, "alice", keys["bob"]["public_pem"]),
          "RSA.REGISTER", 2, "KEY_CONFLICT")
    assert directory == {"alice": pub}


def test_register_rejects_private_and_bad_key(keys):
    directory = {}
    small = RSA.generate(1024).public_key().export_key().decode()
    mixed = keys["alice"]["public_pem"] + "\n" + keys["alice"]["private_pem"]
    for bad in (keys["alice"]["private_pem"], mixed, small, "", "abc"):
        check(register_public_key(directory, "alice", bad),
              "RSA.REGISTER", 2, "INVALID_KEY")
    assert directory == {}


def test_lookup_errors():
    check(get_public_key({}, "nobody"), "RSA.LOOKUP", 3, "KEY_NOT_FOUND")
    check(get_public_key({}, ""), "RSA.LOOKUP", 3, "INVALID_INPUT")


def test_chinese_length_limit(keys):
    pub, pri = keys["bob"]["public_pem"], keys["bob"]["private_pem"]
    ct = check(rsa_encrypt("中" * 63, pub), "RSA.ENCRYPT", 4)["ciphertext"]   # 189 bytes
    assert check(rsa_decrypt(ct, pri), "RSA.DECRYPT", 5)["message"] == "中" * 63
    check(rsa_encrypt("中" * 64, pub), "RSA.ENCRYPT", 4, "MESSAGE_TOO_LONG")  # 192 bytes


def test_message_kept_exactly(keys):
    msg = "  Hello\r\n測試 \t"
    ct = check(rsa_encrypt(msg, keys["bob"]["public_pem"]), "RSA.ENCRYPT", 4)["ciphertext"]
    assert check(rsa_decrypt(ct, keys["bob"]["private_pem"]),
                 "RSA.DECRYPT", 5)["message"] == msg


def test_encrypt_decrypt_errors(keys):
    alice, bob = keys["alice"], keys["bob"]
    ct = rsa_encrypt("hi", bob["public_pem"])["data"]["ciphertext"]
    check(rsa_encrypt("", bob["public_pem"]), "RSA.ENCRYPT", 4, "INVALID_INPUT")
    check(rsa_encrypt("hi", bob["private_pem"]), "RSA.ENCRYPT", 4, "INVALID_KEY")
    check(rsa_decrypt(ct, alice["private_pem"]), "RSA.DECRYPT", 5, "DECRYPT_FAILED")
    check(rsa_decrypt(ct, bob["public_pem"]), "RSA.DECRYPT", 5, "INVALID_KEY")
    check(rsa_decrypt("不是base64", bob["private_pem"]), "RSA.DECRYPT", 5, "BAD_FORMAT")


def test_signature(keys):
    alice, bob = keys["alice"], keys["bob"]
    msg = "Team 2 測試" * 50      # 簽章沒有 190 bytes 限制
    signed = check(sign_message(msg, alice["private_pem"]), "RSA.SIGN", 6)
    sig = signed["signature"]
    ok = check(verify_signature(msg, sig, alice["public_pem"]), "RSA.VERIFY", 7)
    assert ok["verified"] is True and ok["digest"] == signed["digest"]
    # 改訊息、錯公鑰、合法 Base64 但不是簽章
    check(verify_signature(msg + "!", sig, alice["public_pem"]),
          "RSA.VERIFY", 7, "SIGNATURE_INVALID")
    check(verify_signature(msg, sig, bob["public_pem"]),
          "RSA.VERIFY", 7, "SIGNATURE_INVALID")
    check(verify_signature(msg, "AAAA", alice["public_pem"]),
          "RSA.VERIFY", 7, "SIGNATURE_INVALID")
    check(verify_signature(msg, "***", alice["public_pem"]),
          "RSA.VERIFY", 7, "BAD_FORMAT")
    check(sign_message("", alice["private_pem"]), "RSA.SIGN", 6, "INVALID_INPUT")
    check(sign_message(msg, alice["public_pem"]), "RSA.SIGN", 6, "INVALID_KEY")
