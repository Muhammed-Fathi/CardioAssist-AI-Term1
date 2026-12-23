"""Portable SAFE_SCOPE developer runtime for CardioAssist AI Term 1.

Uses ONLY existing repository security, migration, bootstrap and FastAPI
mechanisms. Does NOT modify backend code, database schema, triggers, AI worker
admission, or historical delivery/term1-shell artifacts.

Key isolation guarantees:
- Creates a NEW unique run root OUTSIDE the repository working tree by default
  (never uses shared temp ``cardioassist-demo-docs``; never resets or deletes
  existing data).
- Refuses accidental inherited ``CARDIOASSIST_*`` environment variables and
  builds every child process environment from an explicit OS/Python allowlist.
- Refuses existing run root, existing database, existing document root, any
  symlink / NTFS junction / reparse point along the path hierarchy, and any
  non-loopback bind address (``127.0.0.1`` only).
- Generates fresh local cryptographic secrets and a fresh synthetic admin
  account per instance, stored with exclusive create and strict user-only
  permissions (POSIX ``0600`` / Windows NTFS protected ``D:PAI``). Never prints
  passwords, tokens, bootstrap secrets, or raw key material.
- Pins Alembic head (``20261202_10``), verifies ``tr_result_insert_forbidden``,
  ``a3_activation_state == DISABLED``, zero ``inference_result`` rows, and
  SQLite integrity/FK checks.
- Starts single-worker uvicorn on loopback ``127.0.0.1:<free port>`` and stops
  ONLY the exact process started for that run (verifying PID + command line).
"""

from __future__ import annotations

import argparse
import base64
import ctypes
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time
from typing import Any
from urllib.error import URLError
from urllib.request import urlopen

SCRIPT_DIR = Path(__file__).resolve().parent
TEAM_DEV_DIR = SCRIPT_DIR.parent
REPO_ROOT = TEAM_DEV_DIR.parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import importlib.util as _importlib_util


def _load_filesystem_security():
    """Load pure-stdlib ai/filesystem_security.py without triggering ai/__init__ (which imports numpy)."""
    spec = _importlib_util.spec_from_file_location(
        "cai_filesystem_security",
        REPO_ROOT / "ai" / "filesystem_security.py",
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load ai/filesystem_security.py")
    module = _importlib_util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


_fs_sec = _load_filesystem_security()
create_or_verify_private_directory = _fs_sec.create_or_verify_private_directory
is_reparse_or_symlink = _fs_sec.is_reparse_or_symlink
is_strictly_within_directory = _fs_sec.is_strictly_within_directory
is_windows_runtime = _fs_sec.is_windows_runtime
paths_equal_platform = _fs_sec.paths_equal_platform
verify_access_control = _fs_sec.verify_access_control
write_new_private_file = _fs_sec.write_new_private_file

EXPECTED_MIGRATION_HEAD = "20261202_10"
EXPECTED_OPENAPI_OPS = 47
EXPECTED_OPENAPI_PATHS = 45
SHARED_DEMO_DOC_NAME = "cardioassist-demo-docs"
ALLOWED_BIND_HOST = "127.0.0.1"
RUN_ID_RE = re.compile(r"^[a-zA-Z0-9][a-zA-Z0-9_-]{3,47}$")

# Variables forbidden in the inherited environment before setup/start/up.
FORBIDDEN_ENV_PREFIX = "CARDIOASSIST_"

# Minimal OS/Python execution allowlist passed to child processes.
_POSIX_ALLOW_ENV = (
    "PATH",
    "HOME",
    "TMPDIR",
    "TEMP",
    "TMP",
    "LANG",
    "LC_ALL",
    "LC_CTYPE",
    "PYTHONNOUSERSITE",
    "PYTHONDONTWRITEBYTECODE",
    "PYTHONUTF8",
    "VIRTUAL_ENV",
    "LD_LIBRARY_PATH",
)
_WINDOWS_ALLOW_ENV = (
    "SYSTEMROOT",
    "WINDIR",
    "COMSPEC",
    "PATHEXT",
    "PATH",
    "SYSTEMDRIVE",
    "APPDATA",
    "LOCALAPPDATA",
    "USERPROFILE",
    "HOMEDRIVE",
    "HOMEPATH",
    "TEMP",
    "TMP",
    "NUMBER_OF_PROCESSORS",
    "PROCESSOR_ARCHITECTURE",
    "OS",
    "USERNAME",
    "USERDOMAIN",
    "PYTHONNOUSERSITE",
    "PYTHONDONTWRITEBYTECODE",
    "PYTHONUTF8",
    "VIRTUAL_ENV",
)

SECRET_VARS = (
    "CARDIOASSIST_IDENTITY_MATCH_KEY",
    "CARDIOASSIST_SUBJECT_KEY",
    "CARDIOASSIST_PEPPER",
)
BOOTSTRAP_SECRET_VAR = "CARDIOASSIST_ADMIN_BOOTSTRAP_SECRET"
FORBIDDEN_ACTIVATION_VARS = (
    "CARDIOASSIST_EDUCATIONAL_WORKER_URL",
    "CARDIOASSIST_EDUCATIONAL_WORKER_TOKEN",
    "CARDIOASSIST_LOCAL_BUNDLE_DIR",
    "CARDIOASSIST_LOCAL_HMAC_KEY_PATH",
    "CARDIOASSIST_LOCAL_TRUSTED_ROOT",
    "CARDIOASSIST_WEB_ROOT",
    "CARDIOASSIST_TESSERACT_CMD",
    "CARDIOASSIST_OCR_FIXTURE_MANIFEST",
)


class IsolationError(RuntimeError):
    """Fail-closed isolation or runtime safety refusal."""


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _new_run_id() -> str:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{secrets.token_hex(4)}"


def _validate_run_id(run_id: str) -> str:
    if not RUN_ID_RE.match(run_id):
        raise IsolationError(
            "Invalid run-id format; use 4-48 ASCII letters, digits, '_' or '-'."
        )
    return run_id


def _default_base_dir() -> Path:
    if is_windows_runtime():
        local_app_data = os.environ.get("LOCALAPPDATA")
        if local_app_data:
            return Path(local_app_data) / "CardioAssist-Term1-TeamDev" / "runs"
    else:
        xdg = os.environ.get("XDG_STATE_HOME")
        if xdg:
            return Path(xdg) / "cardioassist-team-dev" / "runs"
    return Path(tempfile.gettempdir()) / "cardioassist-team-dev-runs"


def _reject_inherited_cardioassist_env(environ: dict[str, str] | None = None) -> None:
    source = os.environ if environ is None else environ
    found = sorted(
        key for key in source if key.upper().startswith(FORBIDDEN_ENV_PREFIX)
    )
    if found:
        raise IsolationError(
            "Refusing to proceed with inherited CardioAssist environment variable(s): "
            + ", ".join(found)
            + ". Unset them before running the isolated team-dev runtime "
            "(values are deliberately withheld)."
        )


def _base_child_env(environ: dict[str, str] | None = None) -> dict[str, str]:
    source = os.environ if environ is None else environ
    allow = _WINDOWS_ALLOW_ENV if is_windows_runtime() else _POSIX_ALLOW_ENV
    out: dict[str, str] = {}
    for key in allow:
        val = source.get(key)
        if val is not None:
            out[key] = val
    out["PYTHONDONTWRITEBYTECODE"] = "1"
    out["PYTHONUTF8"] = "1"
    return out


def _assert_no_activation_vars(env: dict[str, str]) -> None:
    present = sorted(
        k for k in env if k.upper() in FORBIDDEN_ACTIVATION_VARS
    )
    if present:
        raise IsolationError(
            "Refusing to pass forbidden AI/activation/bundle variable(s): "
            + ", ".join(present)
        )


def _assert_no_reparse_ancestors(target: Path) -> None:
    """Reject any symlink/junction/reparse point on target or any ancestor."""
    for candidate in (target, *target.parents):
        if is_reparse_or_symlink(candidate):
            raise IsolationError(
                f"Refusing path with symlink/junction/reparse component: '{candidate}'."
            )


def _assert_outside_repo(target: Path, *, label: str) -> None:
    repo_resolved = REPO_ROOT.resolve()
    target_abs = Path(os.path.abspath(target))
    _assert_no_reparse_ancestors(target_abs)
    resolved = target_abs.resolve()
    if (
        paths_equal_platform(resolved, repo_resolved)
        or is_strictly_within_directory(resolved, repo_resolved)
        or is_strictly_within_directory(repo_resolved, resolved)
    ):
        raise IsolationError(
            f"{label} must be strictly outside and disjoint from the repository working tree: '{target_abs}'."
        )


def _assert_not_shared_demo_docs(doc_root: Path) -> None:
    if SHARED_DEMO_DOC_NAME in {part.lower() for part in doc_root.parts}:
        raise IsolationError(
            f"Refusing to use shared historical demo document directory '{SHARED_DEMO_DOC_NAME}'."
        )


def _assert_loopback_host(host: str) -> str:
    if host != ALLOWED_BIND_HOST:
        raise IsolationError(
            f"Refusing non-loopback bind host '{host}'. "
            f"Only '{ALLOWED_BIND_HOST}' is permitted for the team-dev runtime."
        )
    return host


def _is_port_listening(host: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.settimeout(0.25)
        return sock.connect_ex((host, port)) == 0


def _pick_free_port(host: str = ALLOWED_BIND_HOST) -> int:
    _assert_loopback_host(host)
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind((host, 0))
        return int(sock.getsockname()[1])


def _ensure_free_port(host: str, port: int) -> int:
    _assert_loopback_host(host)
    if port == 0:
        return _pick_free_port(host)
    if not (1 <= port <= 65535):
        raise IsolationError(f"Port out of range: {port}.")
    if _is_port_listening(host, port):
        raise IsolationError(
            f"Port {host}:{port} is already occupied. Refusing to start and refusing to terminate the existing listener."
        )
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind((host, port))
        except OSError as exc:
            raise IsolationError(
                f"Cannot bind {host}:{port}: {exc}. Refusing to terminate any existing process."
            ) from exc
    return port


def _b64_key() -> str:
    return base64.b64encode(secrets.token_bytes(32)).decode("ascii")


def _bootstrap_secret_hex() -> str:
    text = "team-dev-bootstrap-" + secrets.token_hex(16)
    return text.encode("ascii").hex()


def _read_kv_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or "=" not in stripped:
            continue
        k, _, v = stripped.partition("=")
        values[k.strip()] = v.strip()
    return values


def _git_output(*args: str) -> str:
    try:
        res = subprocess.run(
            ["git", *args],
            cwd=REPO_ROOT,
            capture_output=True,
            text=True,
            check=True,
            timeout=10,
        )
        return res.stdout.strip()
    except Exception:
        return "unknown"


def _expected_alembic_heads() -> tuple[str, ...]:
    from alembic.config import Config
    from alembic.script import ScriptDirectory

    cfg = Config(str(REPO_ROOT / "alembic.ini"))
    return tuple(sorted(ScriptDirectory.from_config(cfg).get_heads()))


def _paths(run_root: Path) -> dict[str, Path]:
    return {
        "root": run_root,
        "db_dir": run_root / "db",
        "db_file": run_root / "db" / "cardioassist_team_dev.sqlite3",
        "doc_root": run_root / "docs",
        "logs_dir": run_root / "logs",
        "backend_log": run_root / "logs" / "backend.log",
        "env_file": run_root / "runtime.env",
        "creds_file": run_root / "credentials.json",
        "manifest_file": run_root / "run_manifest.json",
        "pid_file": run_root / "backend.pid.json",
    }


def _sqlite_url(db_file: Path) -> str:
    return f"sqlite:///{db_file.resolve().as_posix()}"


def _verify_db_safe_scope(db_file: Path) -> dict[str, Any]:
    """Read-only verification of Alembic head, trigger barrier, dormant A1 row, and zero results."""
    from backend.app.storage.database import Database

    if not db_file.is_file() or is_reparse_or_symlink(db_file):
        raise IsolationError(f"Database file missing or is a symlink/reparse point: '{db_file}'.")

    db_url = _sqlite_url(db_file)
    db = Database(db_url)
    try:
        db.verify_schema(allow_prepared_stage=False)
    finally:
        db.dispose()

    uri = f"file:{db_file.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        heads = [r[0] for r in conn.execute("SELECT version_num FROM alembic_version").fetchall()]
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        fk_violations = conn.execute("PRAGMA foreign_key_check").fetchall()
        barrier = conn.execute(
            "SELECT name FROM sqlite_master WHERE type='trigger' AND name='tr_result_insert_forbidden'"
        ).fetchone()
        activation = conn.execute(
            "SELECT singleton, state, grant_id, revocation_epoch FROM a3_activation_state"
        ).fetchall()
        result_count = conn.execute("SELECT COUNT(*) FROM inference_result").fetchone()[0]
        assessment_count = conn.execute("SELECT COUNT(*) FROM assessment").fetchone()[0]
        user_count = conn.execute("SELECT COUNT(*) FROM user_account").fetchone()[0]
        tables = sorted(
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
            ).fetchall()
        )
        triggers = sorted(
            r[0]
            for r in conn.execute(
                "SELECT name FROM sqlite_master WHERE type='trigger'"
            ).fetchall()
        )
    finally:
        conn.close()

    if heads != [EXPECTED_MIGRATION_HEAD]:
        raise IsolationError(f"Unexpected Alembic head(s): {heads} (expected [{EXPECTED_MIGRATION_HEAD}]).")
    if integrity != "ok" or fk_violations:
        raise IsolationError(f"SQLite integrity/FK check failed: integrity={integrity}, fk={fk_violations}.")
    if barrier is None:
        raise IsolationError("Missing unconditional barrier trigger tr_result_insert_forbidden.")
    if len(activation) != 1 or activation[0][0] != 1 or activation[0][1] != "DISABLED" or activation[0][2] is not None:
        raise IsolationError(f"a3_activation_state is not dormant DISABLED: {activation}.")
    if result_count != 0:
        raise IsolationError(f"SAFE_SCOPE violation: inference_result has {result_count} row(s); expected 0.")

    return {
        "alembic_heads": heads,
        "integrity_check": integrity,
        "foreign_key_violations": len(fk_violations),
        "barrier_trigger_present": True,
        "a3_activation_state": activation[0][1],
        "table_count": len(tables),
        "trigger_count": len(triggers),
        "inference_result_rows": int(result_count),
        "assessment_rows": int(assessment_count),
        "user_account_rows": int(user_count),
    }


def _verify_private_file(path: Path) -> None:
    check = verify_access_control(path, expect_directory=False, strict_private=True)
    if not check.ok:
        raise IsolationError(f"Private file ACL/mode check failed for '{path}': {check.detail}")


def _verify_private_dir(path: Path, *, strict_private: bool = True) -> None:
    check = verify_access_control(path, expect_directory=True, strict_private=strict_private)
    if not check.ok:
        raise IsolationError(f"Private directory ACL/mode check failed for '{path}': {check.detail}")


def _verify_doc_dir_policy(doc_root: Path) -> None:
    """Verify doc_root with PrivateDocStore policy (allows 0700 or 0750 on POSIX; strict DACL on Windows)."""
    from backend.app.term1_c2_documents.storage import PrivateDocStore

    _assert_no_reparse_ancestors(doc_root)
    _assert_outside_repo(doc_root, label="Private document root")
    _assert_not_shared_demo_docs(doc_root)
    store = PrivateDocStore(doc_root, read_only=True)
    store.verify_access_policy()


def _process_cmdline(pid: int) -> str | None:
    if pid <= 0:
        return None
    if not is_windows_runtime():
        proc_cmd = Path(f"/proc/{pid}/cmdline")
        if proc_cmd.exists():
            try:
                raw = proc_cmd.read_bytes()
                return raw.replace(b"\x00", b" ").decode("utf-8", errors="replace").strip()
            except OSError:
                return None
        try:
            res = subprocess.run(
                ["ps", "-p", str(pid), "-o", "command="],
                capture_output=True,
                text=True,
                timeout=5,
            )
            return res.stdout.strip() or None
        except Exception:
            return None
    # Windows: inspect via CIM (read-only)
    try:
        ps_cmd = (
            f"(Get-CimInstance Win32_Process -Filter \"ProcessId={int(pid)}\").CommandLine"
        )
        res = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            timeout=10,
        )
        return res.stdout.strip() or None
    except Exception:
        return None


def _is_pid_alive(pid: int) -> bool:
    if pid <= 0:
        return False
    if not is_windows_runtime():
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False
    # Windows: OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION)
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
    STILL_ACTIVE = 259
    handle = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, int(pid))
    if not handle:
        return False
    try:
        code = ctypes.c_ulong(0)
        if kernel32.GetExitCodeProcess(handle, ctypes.byref(code)):
            return int(code.value) == STILL_ACTIVE
        return False
    finally:
        kernel32.CloseHandle(handle)


def _cmdline_matches_backend(cmdline: str | None, *, host: str, port: int) -> bool:
    if not cmdline:
        return False
    return (
        "uvicorn" in cmdline
        and "backend.app.main:app" in cmdline
        and f"--host {host}" in cmdline
        and f"--port {port}" in cmdline
    )


def _fetch_openapi(host: str, port: int, timeout: float = 2.0) -> dict[str, Any]:
    url = f"http://{host}:{port}/openapi.json"
    with urlopen(url, timeout=timeout) as resp:  # noqa: S310 - strictly loopback 127.0.0.1
        if resp.status != 200:
            raise RuntimeError(f"GET /openapi.json returned HTTP {resp.status}")
        return json.loads(resp.read().decode("utf-8"))


def _count_openapi(doc: dict[str, Any]) -> tuple[int, int]:
    paths = doc.get("paths", {})
    ops = sum(
        1
        for item in paths.values()
        for method in item
        if method.lower() in {"get", "post", "put", "patch", "delete"}
    )
    return ops, len(paths)


def _cmd_setup(args: argparse.Namespace) -> int:
    _reject_inherited_cardioassist_env()
    run_id = _validate_run_id(args.run_id) if args.run_id else _new_run_id()
    if args.run_root:
        run_root = Path(os.path.abspath(args.run_root))
    else:
        base_dir = Path(os.path.abspath(args.base_dir)) if args.base_dir else _default_base_dir()
        run_root = base_dir / f"cardioassist-team-dev-{run_id}"

    _assert_no_reparse_ancestors(run_root)
    _assert_outside_repo(run_root, label="Run root")

    p = _paths(run_root)
    if args.doc_root:
        doc_root = Path(os.path.abspath(args.doc_root))
        _assert_no_reparse_ancestors(doc_root)
        _assert_outside_repo(doc_root, label="Private document root")
        _assert_not_shared_demo_docs(doc_root)
        p["doc_root"] = doc_root
    else:
        _assert_not_shared_demo_docs(p["doc_root"])

    # Never overwrite, reuse, or reset an existing run root, DB, or doc root.
    for label, path in (
        ("Run root", p["root"]),
        ("Database file", p["db_file"]),
        ("Private document root", p["doc_root"]),
    ):
        if path.exists() or is_reparse_or_symlink(path):
            raise IsolationError(
                f"{label} already exists or is a symlink/reparse point: '{path}'. "
                "Refusing to overwrite or reset existing data. Choose a new --run-id / --run-root."
            )

    heads = _expected_alembic_heads()
    if heads != (EXPECTED_MIGRATION_HEAD,):
        raise IsolationError(
            f"Unexpected repository Alembic head(s): {heads} (expected ({EXPECTED_MIGRATION_HEAD!r},))."
        )

    # Ensure base parent directories exist safely, then create strict private dirs.
    create_or_verify_private_directory(p["root"], strict_private=True)
    create_or_verify_private_directory(p["db_dir"], strict_private=True)
    create_or_verify_private_directory(p["doc_root"], strict_private=True)
    create_or_verify_private_directory(p["logs_dir"], strict_private=True)

    # Pick a loopback port that is currently NOT listening for OCR worker placeholder
    # so document metadata works and upload/extract truthfully fail closed with 503 worker_unavailable.
    ocr_port = _pick_free_port(ALLOWED_BIND_HOST)
    ocr_url = f"http://{ALLOWED_BIND_HOST}:{ocr_port}"

    env_values = {
        "CARDIOASSIST_DATABASE_URL": _sqlite_url(p["db_file"]),
        "CARDIOASSIST_IDENTITY_MATCH_KEY": _b64_key(),
        "CARDIOASSIST_SUBJECT_KEY": _b64_key(),
        "CARDIOASSIST_PEPPER": _b64_key(),
        BOOTSTRAP_SECRET_VAR: _bootstrap_secret_hex(),
        "CARDIOASSIST_IDENTITY_KEY_ID": f"team-dev-{run_id[:16]}",
        "CARDIOASSIST_PRIVATE_DOC_DIR": str(p["doc_root"].resolve()),
        "CARDIOASSIST_OCR_WORKER_URL": ocr_url,
        "CARDIOASSIST_OCR_IPC_TOKEN": secrets.token_hex(24),
    }

    env_lines = [
        "# LOCAL ISOLATED TEAM-DEV SECRETS — DO NOT COMMIT OR SHARE",
        f"# run_id={run_id}",
        f"# created_at={_utc_now_iso()}",
        *[f"{k}={v}" for k, v in env_values.items()],
    ]
    write_new_private_file(p["env_file"], ("\n".join(env_lines) + "\n").encode("utf-8"))

    # Run real Alembic migrations with explicit sanitized environment.
    mig_env = _base_child_env()
    mig_env["CARDIOASSIST_DATABASE_URL"] = env_values["CARDIOASSIST_DATABASE_URL"]
    _assert_no_activation_vars(mig_env)

    print(f"[setup] run_id={run_id}")
    print(f"[setup] running alembic upgrade head (pinned {EXPECTED_MIGRATION_HEAD}) ...")
    mig = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", EXPECTED_MIGRATION_HEAD],
        cwd=REPO_ROOT,
        env=mig_env,
        capture_output=True,
        text=True,
        timeout=120,
    )
    if mig.returncode != 0:
        raise IsolationError(
            f"Alembic upgrade failed (rc={mig.returncode}).\nSTDOUT:\n{mig.stdout}\nSTDERR:\n{mig.stderr}"
        )

    # Verify DB schema and SAFE_SCOPE invariants immediately after migration.
    db_info = _verify_db_safe_scope(p["db_file"])

    # Bootstrap a freshly generated local synthetic admin account (never hardcoded password).
    admin_email = f"dev.admin.{run_id.lower()}@cardioassist.local"
    admin_password = f"TD-{secrets.token_urlsafe(24)}"

    from backend.app.storage.database import Database
    from backend.app.term1.accounts import bootstrap_administrator, bootstrap_status
    from backend.app.term1.settings import load_settings
    from backend.app.term1.timeutil import Clock
    from backend.app.term1.tx import read_transaction, write_transaction

    settings_env = {k: v for k, v in env_values.items()}
    t1_settings = load_settings(settings_env)
    database = Database(env_values["CARDIOASSIST_DATABASE_URL"])
    try:
        with read_transaction(database) as session:
            if bootstrap_status(session)["administrator_exists"]:
                raise IsolationError("Fresh database unexpectedly already has an administrator.")
        with write_transaction(database) as session:
            boot_res = bootstrap_administrator(
                session,
                clock=Clock(),
                settings=t1_settings,
                bootstrap_secret=t1_settings.require_admin_bootstrap_secret().decode("ascii"),
                email=admin_email,
                password=admin_password,
            )
    finally:
        database.dispose()

    # Write local-only credentials file with strict ACL/mode. NEVER print password.
    creds = {
        "note": "LOCAL SYNTHETIC TEAM-DEV ADMIN ONLY — DO NOT COMMIT, SHARE, OR PRINT",
        "run_id": run_id,
        "admin_user_id": boot_res["user_id"],
        "admin_email": boot_res["email_norm"],
        "admin_password": admin_password,
    }
    write_new_private_file(
        p["creds_file"], (json.dumps(creds, indent=2) + "\n").encode("utf-8")
    )

    manifest = {
        "schema": "cardioassist.term1.team_dev_run/v1",
        "run_id": run_id,
        "created_at": _utc_now_iso(),
        "repo_root": str(REPO_ROOT),
        "source_commit": _git_output("rev-parse", "HEAD"),
        "source_tree": _git_output("rev-parse", "HEAD^{tree}"),
        "migration_head": EXPECTED_MIGRATION_HEAD,
        "db_path": str(p["db_file"].resolve()),
        "db_url": env_values["CARDIOASSIST_DATABASE_URL"],
        "doc_root": str(p["doc_root"].resolve()),
        "env_file": str(p["env_file"].resolve()),
        "credentials_file": str(p["creds_file"].resolve()),
        "log_file": str(p["backend_log"].resolve()),
        "pid_file": str(p["pid_file"].resolve()),
        "ocr_mode": "CONDITIONAL_UNAVAILABLE_NO_WORKER",
        "ocr_worker_placeholder_url": ocr_url,
        "ai_mode": "SAFE_SCOPE_DISABLED_NO_MODEL_BUNDLE",
        "bind_host_policy": ALLOWED_BIND_HOST,
        "admin_email": boot_res["email_norm"],
        "admin_user_id": boot_res["user_id"],
        "initial_db_verification": db_info,
    }
    write_new_private_file(
        p["manifest_file"], (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    )

    print(f"[setup] OK run_root={p['root']}")
    print(f"[setup] DB migrated & verified: head={db_info['alembic_heads'][0]}, "
          f"tables={db_info['table_count']}, triggers={db_info['trigger_count']}, "
          f"a3_activation_state={db_info['a3_activation_state']}, "
          f"inference_result_rows={db_info['inference_result_rows']}")
    print(f"[setup] private doc root verified: {p['doc_root']}")
    print(f"[setup] credentials stored privately (NOT printed): {p['creds_file']}")
    return 0


def _load_manifest(run_root: Path) -> tuple[dict[str, Path], dict[str, Any]]:
    _assert_no_reparse_ancestors(run_root)
    _assert_outside_repo(run_root, label="Run root")
    p = _paths(run_root)
    if not p["manifest_file"].is_file() or is_reparse_or_symlink(p["manifest_file"]):
        raise IsolationError(f"Run manifest missing or symlink/reparse: '{p['manifest_file']}'.")
    manifest = json.loads(p["manifest_file"].read_text(encoding="utf-8"))
    p["doc_root"] = Path(manifest["doc_root"])
    p["db_file"] = Path(manifest["db_path"])
    return p, manifest


def _cmd_start(args: argparse.Namespace) -> int:
    _reject_inherited_cardioassist_env()
    host = _assert_loopback_host(args.host)
    run_root = Path(os.path.abspath(args.run_root))
    p, manifest = _load_manifest(run_root)

    # Check if already running for THIS run root.
    if p["pid_file"].is_file():
        pid_data = json.loads(p["pid_file"].read_text(encoding="utf-8"))
        existing_pid = int(pid_data.get("pid", -1))
        if _is_pid_alive(existing_pid) and _cmdline_matches_backend(
            _process_cmdline(existing_pid),
            host=pid_data.get("host", ALLOWED_BIND_HOST),
            port=int(pid_data.get("port", -1)),
        ):
            raise IsolationError(
                f"Backend for run_id={manifest['run_id']} is already running "
                f"(pid={existing_pid}, http://{pid_data['host']}:{pid_data['port']})."
            )

    _verify_private_dir(p["root"], strict_private=True)
    _verify_private_file(p["env_file"])
    _verify_private_file(p["creds_file"])
    _verify_doc_dir_policy(p["doc_root"])
    _verify_db_safe_scope(p["db_file"])

    port = _ensure_free_port(host, int(args.port))

    env_values = _read_kv_file(p["env_file"])
    # Do NOT pass admin bootstrap secret to the running HTTP server.
    child_env = _base_child_env()
    for key in (
        "CARDIOASSIST_DATABASE_URL",
        "CARDIOASSIST_IDENTITY_MATCH_KEY",
        "CARDIOASSIST_SUBJECT_KEY",
        "CARDIOASSIST_PEPPER",
        "CARDIOASSIST_IDENTITY_KEY_ID",
        "CARDIOASSIST_PRIVATE_DOC_DIR",
        "CARDIOASSIST_OCR_WORKER_URL",
        "CARDIOASSIST_OCR_IPC_TOKEN",
    ):
        val = env_values.get(key)
        if not val:
            raise IsolationError(f"runtime.env is missing required key '{key}'.")
        child_env[key] = val

    # Confirm pinned DB URL matches manifest exactly.
    expected_db_url = _sqlite_url(p["db_file"])
    if child_env["CARDIOASSIST_DATABASE_URL"] != expected_db_url:
        raise IsolationError("runtime.env CARDIOASSIST_DATABASE_URL does not match manifest DB path.")
    _assert_no_activation_vars(child_env)

    # Open log file with exclusive/private permissions (append if restarting same run).
    flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND | getattr(os, "O_BINARY", 0)
    log_fd = os.open(p["backend_log"], flags, 0o600)
    if not is_windows_runtime():
        os.fchmod(log_fd, 0o600)

    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "backend.app.main:app",
        "--host",
        host,
        "--port",
        str(port),
        "--workers",
        "1",
    ]
    creationflags = 0
    start_new_session = False
    if is_windows_runtime():
        creationflags = getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0)
    else:
        start_new_session = True

    with os.fdopen(log_fd, "ab") as log_handle:
        marker = f"\n--- [team-dev start] run_id={manifest['run_id']} at={_utc_now_iso()} url=http://{host}:{port} ---\n"
        log_handle.write(marker.encode("utf-8"))
        log_handle.flush()
        proc = subprocess.Popen(
            cmd,
            cwd=REPO_ROOT,
            env=child_env,
            stdin=subprocess.DEVNULL,
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            creationflags=creationflags,
            start_new_session=start_new_session,
        )

    # Wait for live HTTP OpenAPI readiness.
    deadline = time.monotonic() + float(args.wait_seconds)
    last_err = ""
    openapi_doc: dict[str, Any] | None = None
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            raise IsolationError(
                f"Backend exited prematurely (rc={proc.returncode}). Inspect log: {p['backend_log']}"
            )
        try:
            openapi_doc = _fetch_openapi(host, port, timeout=5.0)
            break
        except (URLError, OSError, ValueError, RuntimeError) as exc:
            last_err = str(exc)
            time.sleep(0.2)

    if openapi_doc is None:
        _terminate_exact_pid(proc.pid, host=host, port=port, timeout=5.0)
        raise IsolationError(
            f"Backend failed readiness check within {args.wait_seconds}s ({last_err}). "
            f"Inspect log: {p['backend_log']}"
        )

    ops, path_count = _count_openapi(openapi_doc)
    pid_info = {
        "run_id": manifest["run_id"],
        "pid": proc.pid,
        "host": host,
        "port": port,
        "base_url": f"http://{host}:{port}",
        "started_at": _utc_now_iso(),
        "openapi_operations": ops,
        "openapi_paths": path_count,
    }
    if p["pid_file"].exists():
        p["pid_file"].unlink()
    write_new_private_file(p["pid_file"], (json.dumps(pid_info, indent=2) + "\n").encode("utf-8"))

    print(f"[start] OK run_id={manifest['run_id']}")
    print(f"[start] pid={proc.pid} base_url=http://{host}:{port}")
    print(f"[start] openapi={ops} ops / {path_count} paths (expected {EXPECTED_OPENAPI_OPS}/{EXPECTED_OPENAPI_PATHS})")
    print(f"[start] log={p['backend_log']}")
    return 0


def _terminate_exact_pid(pid: int, *, host: str, port: int, timeout: float = 10.0) -> bool:
    if not _is_pid_alive(pid):
        return False
    cmdline = _process_cmdline(pid)
    if not _cmdline_matches_backend(cmdline, host=host, port=port):
        raise IsolationError(
            f"Refusing to stop PID {pid}: command line does not match expected team-dev backend "
            f"(uvicorn backend.app.main:app --host {host} --port {port})."
        )
    if is_windows_runtime():
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T"],
            capture_output=True,
            timeout=10,
        )
    else:
        os.kill(pid, signal.SIGTERM)

    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        if not _is_pid_alive(pid):
            return True
        time.sleep(0.15)

    # Escalate only for the exact verified PID.
    if is_windows_runtime():
        subprocess.run(
            ["taskkill", "/PID", str(pid), "/T", "/F"],
            capture_output=True,
            timeout=10,
        )
    else:
        os.kill(pid, signal.SIGKILL)
    time.sleep(0.3)
    return not _is_pid_alive(pid)


def _cmd_stop(args: argparse.Namespace) -> int:
    run_root = Path(os.path.abspath(args.run_root))
    p, manifest = _load_manifest(run_root)
    if not p["pid_file"].is_file():
        print(f"[stop] no pid file for run_id={manifest['run_id']} (already stopped)")
        return 0
    pid_info = json.loads(p["pid_file"].read_text(encoding="utf-8"))
    pid = int(pid_info["pid"])
    host = str(pid_info["host"])
    port = int(pid_info["port"])

    stopped = _terminate_exact_pid(pid, host=host, port=port, timeout=float(args.timeout))
    p["pid_file"].unlink(missing_ok=True)
    port_busy = _is_port_listening(host, port)
    print(f"[stop] OK run_id={manifest['run_id']} pid={pid} terminated={stopped} port_still_listening={port_busy}")
    return 0 if not port_busy else 1


def _cmd_status(args: argparse.Namespace) -> int:
    run_root = Path(os.path.abspath(args.run_root))
    p, manifest = _load_manifest(run_root)
    db_info = _verify_db_safe_scope(p["db_file"])
    pid_info = None
    alive = False
    matches = False
    openapi_summary = None
    if p["pid_file"].is_file():
        pid_info = json.loads(p["pid_file"].read_text(encoding="utf-8"))
        pid = int(pid_info["pid"])
        alive = _is_pid_alive(pid)
        if alive:
            matches = _cmdline_matches_backend(
                _process_cmdline(pid), host=pid_info["host"], port=int(pid_info["port"])
            )
            try:
                doc = _fetch_openapi(pid_info["host"], int(pid_info["port"]), timeout=5.0)
                ops, paths = _count_openapi(doc)
                openapi_summary = {"operations": ops, "paths": paths}
            except Exception as exc:
                openapi_summary = {"error": str(exc)}
    report = {
        "run_id": manifest["run_id"],
        "run_root": str(run_root),
        "running": bool(alive and matches),
        "pid": pid_info["pid"] if pid_info else None,
        "base_url": pid_info["base_url"] if pid_info else None,
        "openapi": openapi_summary,
        "db_verification": db_info,
    }
    print(json.dumps(report, indent=2))
    return 0


def _cmd_verify_isolation(args: argparse.Namespace) -> int:
    run_root = Path(os.path.abspath(args.run_root))
    p, manifest = _load_manifest(run_root)
    _verify_private_dir(p["root"], strict_private=True)
    _verify_private_dir(p["db_dir"], strict_private=True)
    _verify_private_dir(p["logs_dir"], strict_private=True)
    _verify_private_file(p["env_file"])
    _verify_private_file(p["creds_file"])
    _verify_private_file(p["manifest_file"])
    _verify_doc_dir_policy(p["doc_root"])
    db_info = _verify_db_safe_scope(p["db_file"])

    result = {
        "status": "PASS",
        "run_id": manifest["run_id"],
        "run_root_outside_repo": True,
        "no_reparse_ancestors": True,
        "not_shared_demo_docs": True,
        "private_permissions_verified": True,
        "db_verification": db_info,
    }
    print(json.dumps(result, indent=2))
    return 0


def _cmd_up(args: argparse.Namespace) -> int:
    _reject_inherited_cardioassist_env()
    run_id = _validate_run_id(args.run_id) if args.run_id else _new_run_id()
    if args.run_root:
        run_root = Path(os.path.abspath(args.run_root))
    else:
        base_dir = Path(os.path.abspath(args.base_dir)) if args.base_dir else _default_base_dir()
        run_root = base_dir / f"cardioassist-team-dev-{run_id}"

    setup_args = argparse.Namespace(
        run_id=run_id,
        run_root=str(run_root),
        base_dir=None,
        doc_root=args.doc_root,
    )
    rc = _cmd_setup(setup_args)
    if rc != 0:
        return rc
    start_args = argparse.Namespace(
        run_root=str(run_root),
        host=args.host,
        port=args.port,
        wait_seconds=args.wait_seconds,
    )
    return _cmd_start(start_args)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Portable SAFE_SCOPE isolated developer runtime for CardioAssist AI Term 1."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_setup = sub.add_parser("setup", help="Create a new unique isolated run root, migrate DB, bootstrap admin.")
    p_setup.add_argument("--run-id", default=None)
    p_setup.add_argument("--run-root", default=None)
    p_setup.add_argument("--base-dir", default=None)
    p_setup.add_argument("--doc-root", default=None)

    p_start = sub.add_parser("start", help="Start the isolated backend on 127.0.0.1:<port>.")
    p_start.add_argument("--run-root", required=True)
    p_start.add_argument("--host", default=ALLOWED_BIND_HOST)
    p_start.add_argument("--port", type=int, default=0, help="0 picks a free ephemeral loopback port.")
    p_start.add_argument("--wait-seconds", type=float, default=20.0)

    p_up = sub.add_parser("up", help="One-command setup + start into a new unique isolated run root.")
    p_up.add_argument("--run-id", default=None)
    p_up.add_argument("--run-root", default=None)
    p_up.add_argument("--base-dir", default=None)
    p_up.add_argument("--doc-root", default=None)
    p_up.add_argument("--host", default=ALLOWED_BIND_HOST)
    p_up.add_argument("--port", type=int, default=0)
    p_up.add_argument("--wait-seconds", type=float, default=20.0)

    p_stop = sub.add_parser("stop", help="Gracefully stop ONLY the backend process for this run root.")
    p_stop.add_argument("--run-root", required=True)
    p_stop.add_argument("--timeout", type=float, default=10.0)

    p_status = sub.add_parser("status", help="Inspect process and DB SAFE_SCOPE status for a run root.")
    p_status.add_argument("--run-root", required=True)

    p_verify = sub.add_parser("verify-isolation", help="Read-only isolation and SAFE_SCOPE verification.")
    p_verify.add_argument("--run-root", required=True)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    handlers = {
        "setup": _cmd_setup,
        "start": _cmd_start,
        "up": _cmd_up,
        "stop": _cmd_stop,
        "status": _cmd_status,
        "verify-isolation": _cmd_verify_isolation,
    }
    try:
        return handlers[args.command](args)
    except IsolationError as exc:
        print(f"[REFUSED] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
