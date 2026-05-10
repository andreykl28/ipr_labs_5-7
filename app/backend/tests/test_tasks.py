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

os.environ.setdefault("FRONTEND_ORIGIN", "http://localhost:3000")
os.environ.setdefault("JWT_SECRET_KEY", "test-secret")
os.environ.setdefault("JWT_ALGORITHM", "HS256")
os.environ.setdefault(
    "URL_DATABASE", "postgresql+asyncpg://user:pass@localhost:5432/db"
)

# Map absolute imports used in code to backend package modules
import backend.schemas as backend_schemas  # type: ignore
sys.modules["schemas"] = backend_schemas

tasks = importlib.import_module("backend.routes.tasks")
tasks = importlib.reload(tasks)


def test_run_python_passes_all_tests():
    code = """
def sum_even(*numbers):
    # runner передает список как набор аргументов, поэтому поддерживаем оба варианта
    if len(numbers) == 1 and isinstance(numbers[0], (list, tuple)):
        numbers = numbers[0]
    return sum(n for n in numbers if n % 2 == 0)
"""
    tests = [
        {"input": [1, 2, 3, 4], "output": 6},
        {"input": [0, 0, 1], "output": 0},
    ]
    results = tasks._run_python(code, "sum_even", tests)
    assert results
    assert all(item["passed"] for item in results)


def test_run_python_entry_not_found():
    code = "def another():\n    return 0\n"
    tests = [{"input": [1], "output": 1}]
    results = tasks._run_python(code, "missing_fn", tests)
    assert results[0]["error"] == "EntryNotFound"
    assert results[0]["passed"] is False


def test_run_python_runtime_error():
    code = """
def boom(x):
    raise ValueError("fail")
"""
    tests = [{"input": [1], "output": 1}]
    results = tasks._run_python(code, "boom", tests)
    assert results[0]["error"] == "RuntimeError"
    assert results[0]["passed"] is False


def test_exec_python_script_success():
    result = tasks._exec_python_script("print('hello')")
    assert result["success"] is True
    assert "hello" in result["stdout"]


def test_exec_python_script_failure():
    result = tasks._exec_python_script("raise RuntimeError('boom')")
    assert result["success"] is False
    assert "RuntimeError" in result["stderr"]


def test_run_python_compile_error():
    code = "def broken(:\n    pass"
    tests = [{"input": [1], "output": 1}]
    results = tasks._run_python(code, "broken", tests)
    assert results
    assert all(r.get("error") == "CompileError" for r in results)
