"""A 個人驗收：config、AES 工具、步驟 1～2。"""
import json
from copy import deepcopy

import pytest

from config import (CLIENT_ADDR, MAX_SKEW, SERVICE_ID, SERVICE_KEY, SERVICE_TTL,
                    TGS_ID, TGS_KEY, TGT_TTL, USERS)
from kerberos.aes_utils import aes_decrypt, aes_encrypt, derive_client_key
from kerberos.kerberos_as import make_as_request, request_tgt
from shared import ContractError, Event, Result, VERSION, b64, unb64

T = 1_800_000_000
KEY = bytes(range(32))


def check(r, name, step, code="OK"):
    assert set(r) == set(Result.__annotations__)
    assert len(r["events"]) == 1
    e = r["events"][0]
    assert set(e) == set(Event.__annotations__)
    assert (e["version"], e["event"], e["step"]) == (VERSION, name, step)
    assert e["code"] == r["code"] == code
    assert e["success"] is r["success"] is (code == "OK")
    assert all(isinstance(k, str) and isinstance(v, str) for k, v in e["details"].items())
    public = json.dumps(e, allow_nan=False)
    assert "PRIVATE KEY" not in public and "DemoOnly!" not in public
    if code != "OK":
        assert r["data"] == {} and e["ciphertext"] == ""
    return r["data"]


def step1(client_id="alice", now=T):
    return check(make_as_request(client_id, now=now), "KRB.AS_REQ", 1)["request"]


# ---------- config ----------
def test_config_values():
    assert USERS == {"alice": "DemoOnly!2", "bob": "DemoOnly!3"}
    assert (TGS_ID, SERVICE_ID, CLIENT_ADDR) == ("tgs", "files", "127.0.0.1")
    assert (TGT_TTL, SERVICE_TTL, MAX_SKEW) == (300, 120, 60)
    assert len(TGS_KEY) == len(SERVICE_KEY) == 32 and TGS_KEY != SERVICE_KEY


# ---------- AES 工具 ----------
def test_aes_roundtrip_chinese():
    payload = {"msg": "中文 測試\n", "n": 1, "box": {"a": "b"}}
    assert aes_decrypt(KEY, aes_encrypt(KEY, payload)) == payload


def test_aes_same_text_different_nonce():
    a, b = aes_encrypt(KEY, {"x": 1}), aes_encrypt(KEY, {"x": 1})
    assert a["nonce"] != b["nonce"] and a["ciphertext"] != b["ciphertext"]
    assert len(unb64(a["nonce"])) == 12 and len(unb64(a["tag"])) == 16


def test_aes_tampered_tag():
    box = aes_encrypt(KEY, {"x": 1})
    tag = bytearray(unb64(box["tag"]))
    tag[0] ^= 1
    with pytest.raises(ContractError) as e:
        aes_decrypt(KEY, {**box, "tag": b64(bytes(tag))})
    assert e.value.code == "INVALID_BOX"


def test_aes_wrong_key():
    with pytest.raises(ContractError) as e:
        aes_decrypt(bytes(32), aes_encrypt(KEY, {"x": 1}))
    assert e.value.code == "INVALID_BOX"


@pytest.mark.parametrize("mutate", [
    lambda b: {k: v for k, v in b.items() if k != "tag"},   # 缺鍵
    lambda b: {**b, "nonce": "@@not-base64@@"},              # Base64 不合法
    lambda b: {**b, "nonce": b64(bytes(8))},                 # nonce 長度不符
])
def test_aes_bad_format(mutate):
    with pytest.raises(ContractError) as e:
        aes_decrypt(KEY, mutate(aes_encrypt(KEY, {"x": 1})))
    assert e.value.code == "BAD_FORMAT"


def test_derive_client_key():
    k = derive_client_key("alice", "DemoOnly!2")
    assert len(k) == 32 and k == derive_client_key("alice", "DemoOnly!2")
    assert k != derive_client_key("bob", "DemoOnly!2")
    assert k != derive_client_key("alice", "wrong")


# ---------- 步驟 1、2 ----------
def test_as_success():
    req = step1()
    assert req == {"client_id": "alice", "tgs_id": "tgs", "ts1": T}
    snapshot = deepcopy(req)
    r = request_tgt(req, "DemoOnly!2", now=T)
    d2 = check(r, "KRB.AS_REP", 2)
    assert req == snapshot                                    # 不修改輸入
    assert set(d2) == {"client_id", "tgs_id", "tgt", "k_ctgs", "issued_at", "expires_at"}
    assert (d2["issued_at"], d2["expires_at"]) == (T, T + TGT_TTL)
    assert len(unb64(d2["k_ctgs"])) == 32
    assert aes_decrypt(TGS_KEY, d2["tgt"]) == {
        "client_id": "alice", "addr": CLIENT_ADDR, "tgs_id": TGS_ID,
        "k_ctgs": d2["k_ctgs"], "issued_at": T, "expires_at": T + TGT_TTL}
    e = r["events"][0]
    assert e["method"] == "AES-GCM" and e["ciphertext"]
    assert d2["k_ctgs"] not in json.dumps(e)                  # 不洩漏金鑰值


def test_client_cannot_open_tgt():
    d2 = request_tgt(step1(), "DemoOnly!2", now=T)["data"]
    with pytest.raises(ContractError):
        aes_decrypt(derive_client_key("alice", "DemoOnly!2"), d2["tgt"])


def test_session_key_fresh_each_time():
    a = request_tgt(step1(), "DemoOnly!2", now=T)["data"]["k_ctgs"]
    b = request_tgt(step1(), "DemoOnly!2", now=T)["data"]["k_ctgs"]
    assert a != b


def test_unknown_user():
    check(request_tgt(step1("carol"), "x", now=T), "KRB.AS_REP", 2, "UNKNOWN_USER")


def test_username_case_sensitive():
    check(request_tgt(step1("Alice"), "DemoOnly!2", now=T), "KRB.AS_REP", 2, "UNKNOWN_USER")


def test_wrong_password():
    check(request_tgt(step1(), "wrong", now=T), "KRB.AS_REP", 2, "AUTH_FAILED")


def test_empty_inputs():
    check(make_as_request("", now=T), "KRB.AS_REQ", 1, "INVALID_INPUT")
    check(request_tgt(step1(), "", now=T), "KRB.AS_REP", 2, "INVALID_INPUT")


@pytest.mark.parametrize("bad", [
    {"client_id": "alice", "tgs_id": "tgs"},                  # 缺鍵
    {"client_id": "alice", "tgs_id": "tgs", "ts1": str(T)},   # 型別錯
    "not a dict",
])
def test_bad_request_format(bad):
    check(request_tgt(bad, "DemoOnly!2", now=T), "KRB.AS_REP", 2, "BAD_FORMAT")


def test_wrong_tgs():
    req = {**step1(), "tgs_id": "other"}
    check(request_tgt(req, "DemoOnly!2", now=T), "KRB.AS_REP", 2, "SERVICE_UNKNOWN")


def test_clock_skew_boundary():
    check(request_tgt(step1(), "DemoOnly!2", now=T + MAX_SKEW), "KRB.AS_REP", 2)
    check(request_tgt(step1(), "DemoOnly!2", now=T + MAX_SKEW + 1),
          "KRB.AS_REP", 2, "CLOCK_SKEW")
