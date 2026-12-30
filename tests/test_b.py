"""B 個人驗收。缺件時僅在此檔的 fixture 內提供 config／AES，絕不替代整合測試。"""

import json
import sys
from copy import deepcopy
from importlib import import_module
from importlib.util import find_spec
from inspect import Parameter, signature
from secrets import token_bytes
from types import ModuleType, SimpleNamespace

import pytest
from Crypto.Cipher import AES

from shared import Box, ContractError, Event, Result, VERSION, b64, pack, unb64

T = 1_800_000_000
EVENTS = {
    3: ("KRB.TGS_REQ", "Client", "TGS", {"service_id", "tgt", "auth"}),
    4: ("KRB.TGS_REP", "TGS", "Client",
        {"client_id", "service_id", "ticket", "k_cv", "issued_at", "expires_at"}),
    5: ("KRB.AP_REQ", "Client", "Server", {"ticket", "auth", "ts5"}),
    6: ("KRB.AP_REP", "Server", "Client", {"proof"}),
}


def _test_config():
    cfg = ModuleType("config")
    cfg.CLIENT_ADDR, cfg.TGS_ID, cfg.SERVICE_ID = "127.0.0.1", "tgs", "files"
    cfg.TGT_TTL, cfg.SERVICE_TTL, cfg.MAX_SKEW = 300, 120, 60
    cfg.TGS_KEY, cfg.SERVICE_KEY = token_bytes(32), token_bytes(32)
    return cfg


def _test_aes():
    """僅代替 A 的兩個 AES 函式。實際計算 GCM，不模擬 AS 或密碼衍生。"""
    module = ModuleType("kerberos.aes_utils")

    def aes_encrypt(key: bytes, payload: dict) -> Box:
        nonce = token_bytes(12)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        ct, tag = cipher.encrypt_and_digest(pack(payload))
        return Box(nonce=b64(nonce), ciphertext=b64(ct), tag=b64(tag))

    def aes_decrypt(key: bytes, box: Box) -> dict:
        nonce, ct, tag = (unb64(box[k]) for k in ("nonce", "ciphertext", "tag"))
        if len(key) != 32 or len(nonce) != 12 or len(tag) != 16:
            raise ContractError("BAD_FORMAT")
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        try:
            raw = cipher.decrypt_and_verify(ct, tag)
        except ValueError as exc:
            raise ContractError("INVALID_BOX") from exc
        try:
            obj = json.loads(raw.decode("utf-8"))
        except ValueError as exc:
            raise ContractError("BAD_FORMAT") from exc
        if not isinstance(obj, dict):
            raise ContractError("BAD_FORMAT")
        return obj

    module.aes_encrypt, module.aes_decrypt = aes_encrypt, aes_decrypt
    return module


@pytest.fixture(scope="module")
def api():
    import kerberos

    fallback = []
    names = ["kerberos_client", "kerberos_tgs", "kerberos_server"]
    with pytest.MonkeyPatch.context() as patch:
        for path, factory in (("config", _test_config), ("kerberos.aes_utils", _test_aes)):
            if find_spec(path) is None:
                fallback.append(path)
                patch.setitem(sys.modules, path, factory())
        if fallback:
            print("B-only fixtures:", ", ".join(fallback))
        # A 的程式若已存在但匯入失敗，直接讓測試報錯，不掩蓋介面問題。
        fresh = [n for n in names if "kerberos." + n not in sys.modules]
        try:
            client, tgs, server = (import_module("kerberos." + n) for n in names)
            yield SimpleNamespace(cfg=import_module("config"),
                                  aes=import_module("kerberos.aes_utils"),
                                  client=client, tgs=tgs, server=server)
        finally:
            if fallback:
                for name in fresh:
                    sys.modules.pop("kerberos." + name, None)
                    if hasattr(kerberos, name):
                        delattr(kerberos, name)


def sample_login(t: int) -> dict:
    from config import CLIENT_ADDR, TGS_ID, TGS_KEY, TGT_TTL
    from kerberos.aes_utils import aes_encrypt

    fields = dict(client_id="alice", tgs_id=TGS_ID, k_ctgs=b64(bytes(range(32))),
                  issued_at=t, expires_at=t + TGT_TTL)
    return {**fields, "tgt": aes_encrypt(TGS_KEY, {**fields, "addr": CLIENT_ADDR})}


def check(r, step, code="OK"):
    event, sender, receiver, keys = EVENTS[step]
    assert set(r) == set(Result.__annotations__)
    assert type(r["events"]) is list and len(r["events"]) == 1
    e = r["events"][0]
    assert set(e) == set(Event.__annotations__)
    assert (e["version"], e["event"], e["step"]) == (VERSION, event, step)
    assert (e["sender"], e["receiver"], e["method"]) == (sender, receiver, "AES-GCM")
    assert e["code"] == r["code"] == code
    assert e["success"] is r["success"] is (code == "OK")
    assert type(e["step"]) is int and e["message"] and e["description"]
    assert type(e["details"]) is dict
    assert all(type(k) is type(v) is str for k, v in e["details"].items())
    public = json.dumps(e, allow_nan=False)
    assert "PRIVATE KEY" not in public and "DemoOnly!" not in public
    d = r["data"]
    assert type(d) is dict
    if code == "OK":
        assert set(d) == keys and unb64(e["ciphertext"])
        if step in (3, 5):
            assert e["ciphertext"] == d["auth"]["ciphertext"]
            assert e["details"]["ticket_ciphertext"] == d["tgt" if step == 3 else "ticket"]["ciphertext"]
        elif step == 6:
            assert e["ciphertext"] == d["proof"]["ciphertext"]
    else:
        assert d == {} and e["ciphertext"] == ""
    return d


def _flow(api, login):
    d2 = login
    events = []

    def call(fn, step, *args):
        snapshot = deepcopy(args)
        r = fn(*args, now=T + step - 2)
        assert bool(snapshot == args)
        events.extend(r["events"])
        return check(r, step)

    d3 = call(api.client.make_tgs_request, 3, d2, "files")
    d4 = call(api.tgs.request_service_ticket, 4, d3)
    d5 = call(api.client.make_service_request, 5, d4)
    d6 = call(api.server.access_service, 6, d5)
    assert api.client.verify_server(d4, d5, d6["proof"]) is True
    assert [e["step"] for e in events] == [3, 4, 5, 6]
    for key in [d2["k_ctgs"], d4["k_cv"], b64(api.cfg.TGS_KEY), b64(api.cfg.SERVICE_KEY)]:
        assert bool(key not in json.dumps(events))
    return d2, d3, d4, d5, d6


def test_sample_login(api):
    d2, d3, d4, d5, d6 = _flow(api, sample_login(T))
    decrypt = api.aes.aes_decrypt
    key, cv = unb64(d2["k_ctgs"]), unb64(d4["k_cv"])
    assert len(cv) == 32 and bool(key != cv)
    assert d3["tgt"] == d2["tgt"] and d3["service_id"] == "files"
    assert d4["issued_at"] == T + 2 and d4["expires_at"] == T + 122
    assert d4["client_id"] == "alice" and d4["service_id"] == "files"
    assert d5["ticket"] == d4["ticket"] and d5["ts5"] == T + 3
    identity = dict(client_id="alice", addr=api.cfg.CLIENT_ADDR)
    assert decrypt(key, d3["auth"]) == {**identity, "ts3": T + 1}
    assert decrypt(cv, d5["auth"]) == {**identity, "ts5": T + 3}
    assert decrypt(cv, d6["proof"]) == {"ts5_plus_1": T + 4}
    ticket = decrypt(api.cfg.SERVICE_KEY, d4["ticket"])
    assert bool(ticket == {**identity, "service_id": "files", "k_cv": d4["k_cv"],
                           "issued_at": T + 2, "expires_at": T + 122})
    print("3 TGS_REQ OK | 4 TGS_REP OK | 5 AP_REQ OK | 6 AP_REP OK")
    print("verify_server = True")


def run_real_login():
    """獨立整合入口。缺少 A 時明確以非零狀態結束，絕不載入替身。"""
    missing = [m for m in ("config", "kerberos.aes_utils", "kerberos.kerberos_as")
               if find_spec(m) is None]
    if missing:
        raise SystemExit("A + B integration NOT RUN. Missing: " + ", ".join(missing))
    import config
    from kerberos import kerberos_client, kerberos_server, kerberos_tgs
    from kerberos.kerberos_as import make_as_request, request_tgt

    api = SimpleNamespace(cfg=config, client=kerberos_client,
                          tgs=kerberos_tgs, server=kerberos_server)
    req = make_as_request("alice", now=T)
    assert req["success"] is True
    login = request_tgt(req["data"]["request"], config.USERS["alice"], now=T)
    assert login["success"] is True
    _flow(api, login["data"])
    print("A + B integration OK")


@pytest.fixture
def path(api):
    return _flow(api, sample_login(T))


def _stage(api, path, step, at):
    d2, _, d4, _, _ = path
    if step == 4:
        req = check(api.client.make_tgs_request(d2, "files", now=at), 3)
        return api.tgs.request_service_ticket, req, d2, "tgt", "k_ctgs", "ts3"
    req = check(api.client.make_service_request(d4, now=at), 5)
    return api.server.access_service, req, d4, "ticket", "k_cv", "ts5"


@pytest.mark.parametrize("step", [4, 6])
@pytest.mark.parametrize("delta,code", [(-1, "OK"), (0, "TICKET_EXPIRED")])
def test_expiry(api, path, step, delta, code):
    end = path[0 if step == 4 else 2]["expires_at"]
    t = end + delta
    receive, req, *_ = _stage(api, path, step, t)
    r = receive(req, now=t)
    data = check(r, step, code)
    if step == 4 and delta == -1:
        assert data["expires_at"] == end
    print(f"step {step} | now = expiry {delta:+d}s | {r['code']}")


@pytest.mark.parametrize("step", [4, 6])
@pytest.mark.parametrize("delta", [-61, -60, 60, 61])
def test_skew(api, path, step, delta):
    t = T + 65
    receive, req, *_ = _stage(api, path, step, t + delta)
    r = receive(req, now=t)
    check(r, step, "OK" if abs(delta) == 60 else "CLOCK_SKEW")
    print(f"step {step} | skew = {delta:+d}s | {r['code']}")


@pytest.mark.parametrize("step", [4, 6])
def test_not_yet_valid_and_expired_before_auth(api, path, step):
    receive, req, source, *_ = _stage(api, path, step, T + 5)
    check(receive(req, now=source["issued_at"] - 1), step, "TICKET_INVALID")
    check(receive(req, now=source["issued_at"]), step)
    check(receive(req, now=source["expires_at"]), step, "TICKET_EXPIRED")


def test_wrong_service(api, path):
    req = check(api.client.make_tgs_request(path[0], "Files", now=T), 3)
    check(api.tgs.request_service_ticket(req, now=T), 4, "SERVICE_UNKNOWN")


@pytest.mark.parametrize("step", [4, 6])
@pytest.mark.parametrize("field", ["client_id", "addr", "both_addr", "target"])
def test_identity_and_target(api, path, step, field):
    receive, req, _, box, key, _ = _stage(api, path, step, T + 5)
    long_key = api.cfg.TGS_KEY if step == 4 else api.cfg.SERVICE_KEY
    ticket = api.aes.aes_decrypt(long_key, req[box])
    session = unb64(ticket[key])
    auth = api.aes.aes_decrypt(session, req["auth"])
    if field == "client_id":
        auth["client_id"] = "Alice"
    elif field == "addr":
        auth["addr"] = "127.0.0.2"
    elif field == "both_addr":
        ticket["addr"] = auth["addr"] = "127.0.0.2"
    else:
        ticket["tgs_id" if step == 4 else "service_id"] = "wrong"
    req[box] = api.aes.aes_encrypt(long_key, ticket)
    req["auth"] = api.aes.aes_encrypt(session, auth)
    code = "SERVICE_UNKNOWN" if field == "target" else "IDENTITY_MISMATCH"
    check(receive(req, now=T + 5), step, code)


def _bad_tag(box):
    tag = unb64(box["tag"])
    return {**box, "tag": b64(bytes([tag[0] ^ 1]) + tag[1:])}


@pytest.mark.parametrize("step", [4, 6])
@pytest.mark.parametrize("part", ["ticket", "auth"])
@pytest.mark.parametrize("fault", ["tag", "length", "base64", "missing", "extra", "type"])
def test_invalid_box(api, path, step, part, fault):
    receive, req, _, ticket, *_ = _stage(api, path, step, T + 5)
    name = ticket if part == "ticket" else "auth"
    box = req[name].copy()
    code = "BAD_FORMAT"
    if fault == "tag":
        box = _bad_tag(box)
        code = "TICKET_INVALID" if part == "ticket" else "AUTH_INVALID"
    elif fault == "length":
        box["nonce"] = b64(b"short")
    elif fault == "base64":
        box["tag"] = "?"
    elif fault == "missing":
        del box["ciphertext"]
    elif fault == "extra":
        box["extra"] = ""
    else:
        box["tag"] = 1
    check(receive({**req, name: box}, now=T + 5), step, code)


@pytest.mark.parametrize("step", [4, 6])
@pytest.mark.parametrize("bad_time", [False, "123", 1.0])
def test_auth_time_type(api, path, step, bad_time):
    receive, req, source, _, key, stamp = _stage(api, path, step, T + 5)
    session = unb64(source[key])
    auth = api.aes.aes_decrypt(session, req["auth"])
    req["auth"] = api.aes.aes_encrypt(session, {**auth, stamp: bad_time})
    check(receive(req, now=T + 5), step, "BAD_FORMAT")


@pytest.mark.parametrize("step", [3, 5])
def test_client_format(api, path, step):
    source = path[0 if step == 3 else 2]
    key = "k_ctgs" if step == 3 else "k_cv"
    fn = api.client.make_tgs_request if step == 3 else api.client.make_service_request
    args = ("files",) if step == 3 else ()
    for bad in (None, {}, {"data": source}, {**source, "extra": 0},
                {**source, "issued_at": True}, {**source, key: b64(b"short")},
                {**source, key: "%"}, {**source, key: 42}):
        check(fn(bad, *args, now=T), step, "BAD_FORMAT")
    check(fn({**source, "client_id": " "}, *args, now=T), step, "INVALID_INPUT")
    check(fn(source, *args, now=False), step, "BAD_FORMAT")
    if step == 3:
        check(fn(source, None, now=T), step, "BAD_FORMAT")


@pytest.mark.parametrize("step", [4, 6])
def test_receiver_format(api, path, step):
    receive, req, *_ = _stage(api, path, step, T + 5)
    for bad in (None, {}, {**req, "auth": None}, {**req, "now": T}):
        check(receive(bad, now=T + 5), step, "BAD_FORMAT")
    check(receive(req, now=1.0), step, "BAD_FORMAT")


def test_proof_uses_authenticated_time(api, path):
    _, _, grant, req, _ = path
    changed = {**req, "ts5": req["ts5"] + 1}
    proof = check(api.server.access_service(changed, now=T + 4), 6)["proof"]
    assert api.client.verify_server(grant, req, proof) is True
    assert api.client.verify_server(grant, changed, proof) is False
    print("Original local TS5: True | Changed local TS5: False")


def test_wrong_proof(api, path):
    _, _, grant, req, reply = path
    proof = reply["proof"]
    key = unb64(grant["k_cv"])
    for bad in (None, {}, _bad_tag(proof), {**proof, "nonce": "?"},
                api.aes.aes_encrypt(key, {"ts5_plus_1": req["ts5"]}),
                api.aes.aes_encrypt(key, {"ts5_plus_1": True}),
                api.aes.aes_encrypt(key, {"ts5_plus_1": req["ts5"] + 1, "extra": 0}),
                api.aes.aes_encrypt(token_bytes(32), {"ts5_plus_1": req["ts5"] + 1})):
        assert api.client.verify_server(grant, req, bad) is False
    assert api.client.verify_server(grant, {}, proof) is False
    assert api.client.verify_server({**grant, "k_cv": "?"}, req, proof) is False
    print("Invalid proof rejected: verify_server = False")


def test_outer_reply(api, path, monkeypatch):
    # 記錄外層回覆，驗證回傳來自實際解密，並檢查目標不符會拒絕。
    encrypted = []
    real = api.tgs.aes_encrypt

    def capture(key, payload):
        box = real(key, payload)
        encrypted.append(box)
        return box

    monkeypatch.setattr(api.tgs, "aes_encrypt", capture)
    r = api.tgs.request_service_ticket(path[1], now=T + 2)
    grant = check(r, 4)
    assert len(encrypted) == 2
    assert r["events"][0]["ciphertext"] == encrypted[1]["ciphertext"]
    outer = api.aes.aes_decrypt(unb64(path[0]["k_ctgs"]), encrypted[1])
    assert bool({**outer, "client_id": "alice"} == grant)
    assert bool(grant["k_cv"] != path[2]["k_cv"])

    def different_target(key, payload):
        if "ticket" in payload:
            payload = {**payload, "service_id": "other"}
        return real(key, payload)

    monkeypatch.setattr(api.tgs, "aes_encrypt", different_target)
    check(api.tgs.request_service_ticket(path[1], now=T + 2), 4, "SERVICE_UNKNOWN")



def test_signatures(api):
    for fn, params in (
        (api.client.make_tgs_request, {"login": dict, "service_id": str}),
        (api.tgs.request_service_ticket, {"tgs_request": dict}),
        (api.client.make_service_request, {"grant": dict}),
        (api.server.access_service, {"service_request": dict}),
        (api.client.verify_server, {"grant": dict, "service_request": dict, "proof": Box}),
    ):
        sig = signature(fn)
        local = fn is api.client.verify_server
        assert list(sig.parameters) == list(params) + ([] if local else ["now"])
        assert sig.return_annotation is (bool if local else Result)
        for k, typ in params.items():
            param = sig.parameters[k]
            assert param.kind is Parameter.POSITIONAL_OR_KEYWORD
            assert param.annotation is typ and param.default is Parameter.empty
        if not local:
            now = sig.parameters["now"]
            assert now.kind is Parameter.KEYWORD_ONLY
            assert now.default is None and now.annotation == (int | None)


def test_clock_once_per_message(api, monkeypatch):
    calls = []

    def frozen(now=None):
        calls.append(now)
        return T

    monkeypatch.setattr(api.client, "clock", frozen)
    d3 = check(api.client.make_tgs_request(sample_login(T), "files"), 3)
    d4 = check(api.tgs.request_service_ticket(d3), 4)
    d5 = check(api.client.make_service_request(d4), 5)
    d6 = check(api.server.access_service(d5), 6)
    assert api.client.verify_server(d4, d5, d6["proof"])
    assert calls == [None] * 4


def test_second_client(api):
    login = sample_login(T)
    tgt = api.aes.aes_decrypt(api.cfg.TGS_KEY, login["tgt"])
    login["client_id"] = tgt["client_id"] = "bob"
    login["tgt"] = api.aes.aes_encrypt(api.cfg.TGS_KEY, tgt)
    _, _, grant, req, _ = _flow(api, login)
    alice_proof = _flow(api, sample_login(T))[-1]["proof"]
    assert grant["client_id"] == "bob"
    assert api.client.verify_server(grant, req, alice_proof) is False


if __name__ == "__main__":
    run_real_login()
