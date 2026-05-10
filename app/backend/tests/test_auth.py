import importlib
import os
import sys
from pathlib import Path

# Ensure backend modules are importable
REPO_ROOT = Path(__file__).resolve().parents[2]
BACKEND_ROOT = REPO_ROOT / "backend"
for path in (REPO_ROOT, BACKEND_ROOT):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

# Minimal env so config doesn't fail on import
os.environ.setdefault("FRONTEND_ORIGIN", "http://localhost:3000")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault(
    "URL_DATABASE", "postgresql+asyncpg://user:pass@localhost:5432/db"
)

# Map absolute imports used in code to backend package modules
import backend.config as backend_config  # type: ignore
sys.modules["config"] = backend_config

auth = importlib.import_module("backend.auth")
auth = importlib.reload(auth)


def test_encode_decode_access_token_roundtrip():
    token = auth.encode_token("access_token", uid=42)
    payload = auth.decode_token(token)
    assert payload is not None
    assert payload.get("sub") == "42"


def test_encode_decode_refresh_token_roundtrip():
    token = auth.encode_token("refresh_token", uid=7)
    payload = auth.decode_token(token)
    assert payload is not None
    assert payload.get("sub") == "7"


def test_decode_invalid_token_returns_none():
    assert auth.decode_token("not-a-jwt") is None
