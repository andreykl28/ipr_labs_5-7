import sys
from pathlib import Path

import backend.dependencies as deps  # type: ignore


def test_get_tokens_from_request():
    class DummyRequest:
        def __init__(self):
            self.cookies = {"access_token": "a", "refresh_token": "r"}

    req = DummyRequest()
    assert deps.get_access_token(req) == "a"
    assert deps.get_refresh_token(req) == "r"


def test_verify_access_token_true_false(monkeypatch):
    # monkeypatch decode_token inside dependencies module
    monkeypatch.setattr(deps, "decode_token", lambda token: {"sub": "1"} if token == "ok" else None)

    assert deps.verify_access_token("ok") is True
    assert deps.verify_access_token("bad") is False
