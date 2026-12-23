"""Real HTTP positive & negative smoke + restart-persistence test (stdlib only).

Runs ONLY against a freshly provisioned isolated team-dev backend over loopback
127.0.0.1. Requires NO extra packages beyond ``backend/requirements.txt`` (uses
Python stdlib ``urllib``). NEVER prints or writes passwords, session tokens,
access codes, temp secrets, or operator keys into stdout or JSON reports.

Phases:
- ``--phase full``         complete positive + negative journey on a fresh run.
- ``--phase post-restart`` verifies persisted state after stop/start on the SAME run.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
import os
from pathlib import Path
import random
import sqlite3
import sys
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request
import uuid

SCRIPT_DIR = Path(__file__).resolve().parent
TEAM_DEV_DIR = SCRIPT_DIR.parent
REPO_ROOT = TEAM_DEV_DIR.parents[1]
EXPECTED_OPS = 47
EXPECTED_PATHS = 45
METHODS = ("get", "post", "put", "patch", "delete")


def _load_runtime_module():
    spec = importlib.util.spec_from_file_location(
        "cai_team_dev_runtime",
        SCRIPT_DIR / "team_dev_runtime.py",
    )
    if spec is None or spec.loader is None:
        raise RuntimeError("Cannot load team_dev_runtime.py")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod
    spec.loader.exec_module(mod)
    return mod


_rt = _load_runtime_module()
IsolationError = _rt.IsolationError
create_or_verify_private_directory = _rt.create_or_verify_private_directory
is_reparse_or_symlink = _rt.is_reparse_or_symlink
is_strictly_within_directory = _rt.is_strictly_within_directory
write_new_private_file = _rt.write_new_private_file
_assert_no_reparse_ancestors = _rt._assert_no_reparse_ancestors
_assert_outside_repo = _rt._assert_outside_repo
_load_manifest = _rt._load_manifest
_load_pid_file = _rt._load_pid_file
_loopback_opener = _rt._loopback_opener
_validate_loopback_base_url = _rt._validate_loopback_base_url
_verify_pid_ownership = _rt._verify_pid_ownership
_verify_private_dir = _rt._verify_private_dir
_verify_private_file = _rt._verify_private_file

SENSITIVE_KEYS = frozenset({
    "password", "current_password", "new_password", "admin_password",
    "session_token", "temp_secret", "temporary_password", "access_code",
    "authorization", "token", "bootstrap_secret",
})


def _write_private_json_atomic(target: Path, payload: dict[str, Any]) -> None:
    """Write credential-bearing JSON atomically with user-only permissions (no chmod race)."""
    parent = target.parent
    _assert_no_reparse_ancestors(parent)
    if is_reparse_or_symlink(target):
        raise IsolationError(f"Refusing symlink/reparse target: '{target}'.")
    tmp_path = parent / f".{target.name}.{uuid.uuid4().hex}.tmp"
    raw = (json.dumps(payload, indent=2) + "\n").encode("utf-8")
    try:
        write_new_private_file(tmp_path, raw)
        os.replace(tmp_path, target)
        _verify_private_file(target)
    except Exception:
        try:
            tmp_path.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def _validate_active_run_target(
    run_root: Path,
    base_url: str,
) -> tuple[dict[str, Path], dict[str, Any], dict[str, Any], str]:
    """Fail-closed validation of loopback URL, proxy/redirect safety, and active run identity."""
    _, target_port, canonical_url = _validate_loopback_base_url(base_url, label="--base-url")
    p, manifest = _load_manifest(run_root)
    _verify_private_dir(p["root"], strict_private=True)
    _verify_private_file(p["manifest_file"])
    _verify_private_file(p["creds_file"])

    if not p["pid_file"].is_file() or is_reparse_or_symlink(p["pid_file"]):
        raise IsolationError(
            f"Active backend PID file missing or symlink/reparse: '{p['pid_file']}'. "
            "Start the backend for this run root before running smoke."
        )
    pid_info = _load_pid_file(p["pid_file"])
    alive, owned, reason = _verify_pid_ownership(pid_info, expected_run_id=manifest["run_id"])
    if not alive or not owned:
        raise IsolationError(
            f"Active backend identity check failed for run_id={manifest['run_id']} (alive={alive}, reason={reason})."
        )
    if pid_info.get("base_url") != canonical_url or int(pid_info.get("port", -1)) != target_port:
        raise IsolationError(
            f"--base-url '{canonical_url}' does not match active run backend URL '{pid_info.get('base_url')}'."
        )
    return p, manifest, pid_info, canonical_url


def _redact(obj: Any) -> Any:
    if isinstance(obj, dict):
        out: dict[str, Any] = {}
        for k, v in obj.items():
            if k.lower() in SENSITIVE_KEYS:
                out[k] = "<REDACTED>" if v is not None else None
            else:
                out[k] = _redact(v)
        return out
    if isinstance(obj, list):
        return [_redact(i) for i in obj]
    return obj


def _http(
    base_url: str,
    method: str,
    path: str,
    *,
    body: dict[str, Any] | bytes | None = None,
    headers: dict[str, str] | None = None,
    content_type: str | None = "application/json",
    timeout: float = 15.0,
) -> tuple[int, dict[str, str], Any]:
    _, _, canonical_base = _validate_loopback_base_url(base_url, label="HTTP base_url")
    if not path.startswith("/") or path.startswith("//"):
        raise IsolationError(f"Refusing non-relative request path: '{path}'.")
    url = canonical_base + path
    hdrs: dict[str, str] = {}
    if content_type is not None and body is not None:
        hdrs["Content-Type"] = content_type
    if headers:
        hdrs.update(headers)
    data: bytes | None = None
    if isinstance(body, bytes):
        data = body
    elif body is not None:
        data = json.dumps(body).encode("utf-8")
    req = Request(url, data=data, headers=hdrs, method=method.upper())
    opener = _loopback_opener()
    try:
        with opener.open(req, timeout=timeout) as resp:  # noqa: S310 - strictly loopback 127.0.0.1, no proxy/redirects
            raw = resp.read()
            resp_hdrs = {k.lower(): v for k, v in resp.headers.items()}
            try:
                parsed = json.loads(raw.decode("utf-8")) if raw else None
            except ValueError:
                parsed = {"raw_length": len(raw)}
            return resp.status, resp_hdrs, parsed
    except HTTPError as err:
        raw = err.read()
        resp_hdrs = {k.lower(): v for k, v in err.headers.items()}
        try:
            parsed = json.loads(raw.decode("utf-8")) if raw else None
        except ValueError:
            parsed = {"raw_length": len(raw)}
        return err.code, resp_hdrs, parsed
    except URLError as err:
        raise RuntimeError(f"HTTP connection failed for {method} {path}: {err}") from err


def _err_code(body: Any) -> str:
    if isinstance(body, dict):
        err = body.get("error")
        if isinstance(err, dict):
            return str(err.get("code") or "")
        if isinstance(err, str):
            return err
    return ""


def _auth(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def _multipart_demo_upload(*, allowlisted_fixture: bool = False) -> tuple[bytes, str]:
    boundary = f"----cai-{uuid.uuid4().hex}"
    fields = [
        ("contract_version", "v1"),
        ("document_kind", "RESTING_CARDIAC_DEMO_REPORT"),
        ("fixture_template_id", "CAI-DEMO-RESTING-CARDIAC-REPORT-V1"),
    ]
    parts: list[bytes] = []
    for name, value in fields:
        parts.append(
            (
                f"--{boundary}\r\n"
                f'Content-Disposition: form-data; name="{name}"\r\n\r\n'
                f"{value}\r\n"
            ).encode("utf-8")
        )
    if allowlisted_fixture:
        fixture_path = REPO_ROOT / "backend" / "app" / "term1_c2_documents" / "fixtures" / "resting_text.pdf"
        file_bytes = fixture_path.read_bytes()
        filename, ctype = "resting_text.pdf", "application/pdf"
    else:
        file_bytes = b"%PDF-1.4\n% unlisted synthetic placeholder\n%%EOF\n"
        filename, ctype = "unlisted.pdf", "application/pdf"
    parts.append(
        (
            f"--{boundary}\r\n"
            f'Content-Disposition: form-data; name="file"; filename="{filename}"\r\n'
            f"Content-Type: {ctype}\r\n\r\n"
        ).encode("utf-8")
        + file_bytes
        + f"\r\n--{boundary}--\r\n".encode("utf-8")
    )
    return b"".join(parts), f"multipart/form-data; boundary={boundary}"


def _db_provenance(db_file: Path) -> dict[str, Any]:
    uri = f"file:{db_file.resolve().as_posix()}?mode=ro"
    conn = sqlite3.connect(uri, uri=True)
    try:
        heads = [r[0] for r in conn.execute("SELECT version_num FROM alembic_version").fetchall()]
        integrity = conn.execute("PRAGMA integrity_check").fetchone()[0]
        fk_violations = conn.execute("PRAGMA foreign_key_check").fetchall()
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
        row_counts: dict[str, int] = {}
        for t in tables:
            row_counts[t] = int(conn.execute(f'SELECT COUNT(*) FROM "{t}"').fetchone()[0])
        activation = conn.execute(
            "SELECT singleton, state, grant_id, revocation_epoch FROM a3_activation_state"
        ).fetchone()
    finally:
        conn.close()

    return {
        "schema": "cardioassist.term1.team_dev_db_provenance/v1",
        "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "alembic_heads": heads,
        "integrity_check": integrity,
        "foreign_key_violations": len(fk_violations),
        "table_count": len(tables),
        "trigger_count": len(triggers),
        "barrier_trigger_present": "tr_result_insert_forbidden" in triggers,
        "a3_activation_state": {
            "singleton": activation[0] if activation else None,
            "state": activation[1] if activation else None,
            "grant_id": activation[2] if activation else None,
            "revocation_epoch": activation[3] if activation else None,
        },
        "inference_result_rows": row_counts.get("inference_result", -1),
        "assessment_rows": row_counts.get("assessment", 0),
        "row_counts_nonzero": {k: v for k, v in row_counts.items() if v > 0},
    }


def _check_log_for_leaks(log_file: Path, secrets_to_check: list[str]) -> bool:
    if not log_file.is_file():
        return False
    text = log_file.read_text(encoding="utf-8", errors="replace")
    return any(s and len(s) >= 8 and s in text for s in secrets_to_check)


def _run_full(
    base_url: str,
    run_root: Path,
    state_out: Path,
    report_out: Path,
    db_prov_out: Path,
    examples_out: Path,
) -> int:
    p, manifest, _pid_info, canonical_url = _validate_active_run_target(run_root, base_url)
    base_url = canonical_url
    creds = json.loads(p["creds_file"].read_text(encoding="utf-8"))
    admin_email = creds["admin_email"]
    admin_password = creds["admin_password"]
    db_file = p["db_file"]
    log_file = p["backend_log"]

    secrets_seen: list[str] = [admin_password]
    checks: list[dict[str, Any]] = []
    examples: dict[str, Any] = {}

    def record(step: str, passed: bool, detail: str = "", status_code: int | None = None) -> None:
        checks.append({
            "step": step,
            "outcome": "PASS" if passed else "FAIL",
            "status_code": status_code,
            "detail": detail,
        })
        print(f"  {'PASS' if passed else 'FAIL'}  {step}" + (f"  ::  {detail}" if detail else ""))

    suffix = uuid.uuid4().hex[:8]
    subject = f"DEMO-ID-{random.SystemRandom().randrange(10000, 99999)}"

    # 1. OpenAPI exact inventory check
    st, hdrs, oa = _http(base_url, "GET", "/openapi.json")
    ops = set()
    if isinstance(oa, dict):
        for p, item in oa.get("paths", {}).items():
            for m, o in item.items():
                if m.lower() in METHODS:
                    ops.add((m.upper(), p, o.get("operationId")))
    record(
        "GET /openapi.json (47 ops / 45 paths)",
        st == 200 and len(ops) == EXPECTED_OPS and len(oa.get("paths", {})) == EXPECTED_PATHS,
        f"HTTP {st}, ops={len(ops)}, paths={len(oa.get('paths', {}))}, cors={hdrs.get('access-control-allow-origin', 'none')}",
        st,
    )

    # 1b. No CORS header emitted by backend
    st_cors, hdrs_cors, _ = _http(
        base_url, "GET", "/openapi.json", headers={"Origin": "http://localhost:5173"}
    )
    record(
        "no permissive CORS header emitted",
        st_cors == 200 and "access-control-allow-origin" not in hdrs_cors,
        f"HTTP {st_cors}, allow-origin={hdrs_cors.get('access-control-allow-origin', 'absent')}",
        st_cors,
    )

    # 2. Anonymous auth refusals
    st, _, body = _http(base_url, "GET", "/v1/auth/me")
    record("anonymous GET /v1/auth/me refused", st == 401 and _err_code(body) == "authentication_required", f"HTTP {st} {_err_code(body)}", st)
    examples["auth_missing_header_401"] = {"status": st, "body": _redact(body)}

    st, _, body = _http(base_url, "GET", "/v1/auth/me", headers=_auth("not-a-real-session-token"))
    record("bogus token GET /v1/auth/me refused", st == 401 and _err_code(body) == "invalid_session", f"HTTP {st} {_err_code(body)}", st)

    # 3. Admin login + me + NO clinical data
    st, _, body = _http(base_url, "POST", "/v1/auth/login", body={"email": admin_email, "password": admin_password})
    if st != 200:
        record("POST /v1/auth/login (admin)", False, f"HTTP {st} {_err_code(body)}", st)
        return 1
    admin_token = body["session_token"]
    secrets_seen.append(admin_token)
    record("POST /v1/auth/login (admin)", body.get("role") == "admin", f"HTTP {st} role={body.get('role')}", st)
    examples["admin_login_200"] = {"status": st, "body": _redact(body)}

    st, _, body = _http(base_url, "GET", "/v1/auth/me", headers=_auth(admin_token))
    record("GET /v1/auth/me (admin)", st == 200 and body.get("role") == "admin", f"HTTP {st} role={body.get('role')}", st)
    examples["auth_me_admin_200"] = {"status": st, "body": _redact(body)}

    # Admin sees NO clinical data
    for path in ("/v1/me/health-profile", "/v1/me/assessments", "/v1/me/documents", "/v1/doctor/patients"):
        st, _, body = _http(base_url, "GET", path, headers=_auth(admin_token))
        record(f"admin forbidden clinical read {path}", st == 403, f"HTTP {st} {_err_code(body)}", st)

    # 4. Provision synthetic doctor (+ idempotency replay)
    doc_email = f"dev.doctor.{suffix}@cardioassist.local"
    doc_idem = f"doc-{suffix}"
    doc_req = {
        "email": doc_email,
        "display_name": f"Dev Doctor {suffix}",
        "temp_password_policy": "one_time_secret",
    }
    st, _, doc_body = _http(
        base_url, "POST", "/v1/admin/doctors",
        headers={**_auth(admin_token), "Idempotency-Key": doc_idem},
        body=doc_req,
    )
    if st != 201:
        record("POST /v1/admin/doctors", False, f"HTTP {st} {_err_code(doc_body)}", st)
        return 1
    doc_temp_secret = doc_body["temp_secret"]
    doc_id = doc_body["doctor_id"]
    secrets_seen.append(doc_temp_secret)
    record("POST /v1/admin/doctors", True, f"HTTP {st} password_change_required=true", st)
    examples["admin_create_doctor_201"] = {"request": doc_req, "status": st, "body": _redact(doc_body)}

    st_rep, _, rep_body = _http(
        base_url, "POST", "/v1/admin/doctors",
        headers={**_auth(admin_token), "Idempotency-Key": doc_idem},
        body=doc_req,
    )
    record(
        "idempotency replay POST /v1/admin/doctors refuses secret redisclosure",
        st_rep == 409 and _err_code(rep_body) == "secret_not_redisclosable",
        f"HTTP {st_rep} {_err_code(rep_body)}",
        st_rep,
    )

    # Doctor one-time password login + forced rotation
    st, _, body = _http(base_url, "POST", "/v1/auth/login", body={"email": doc_email, "password": doc_temp_secret})
    doc_temp_token = body["session_token"]
    secrets_seen.append(doc_temp_token)
    record(
        "doctor temp-password login requires change",
        st == 200 and body.get("password_change_required") is True,
        f"HTTP {st} password_change_required={body.get('password_change_required')}",
        st,
    )
    # Before changing temp password, clinical route must refuse with 403 password_change_required
    st, _, body = _http(base_url, "GET", "/v1/doctor/patients", headers=_auth(doc_temp_token))
    record(
        "doctor clinical call refused before password change",
        st == 403 and _err_code(body) == "password_change_required",
        f"HTTP {st} {_err_code(body)}",
        st,
    )

    doc_new_password = f"TD-Doc-{uuid.uuid4().hex}"
    secrets_seen.append(doc_new_password)
    st, _, body = _http(
        base_url, "POST", "/v1/me/password",
        headers=_auth(doc_temp_token),
        body={"current_password": doc_temp_secret, "new_password": doc_new_password},
    )
    record(
        "POST /v1/me/password (doctor rotates one-time password)",
        st == 200 and body.get("password_change_required") is False,
        f"HTTP {st} password_change_required={body.get('password_change_required')}",
        st,
    )

    st, _, body = _http(base_url, "POST", "/v1/auth/login", body={"email": doc_email, "password": doc_new_password})
    doc_token = body["session_token"]
    secrets_seen.append(doc_token)
    record("doctor login with rotated password", st == 200 and body.get("password_change_required") is False, f"HTTP {st}", st)

    # Also create a second doctor for cross-account refusal checks
    doc2_email = f"dev.doctor2.{suffix}@cardioassist.local"
    st2, _, doc2_body = _http(
        base_url, "POST", "/v1/admin/doctors",
        headers={**_auth(admin_token), "Idempotency-Key": f"doc2-{suffix}"},
        body={"email": doc2_email, "display_name": f"Dev Doctor2 {suffix}", "temp_password_policy": "one_time_secret"},
    )
    doc2_secret = doc2_body["temp_secret"]
    secrets_seen.append(doc2_secret)
    st2l, _, d2l = _http(base_url, "POST", "/v1/auth/login", body={"email": doc2_email, "password": doc2_secret})
    doc2_pw = f"TD-Doc2-{uuid.uuid4().hex}"
    secrets_seen.append(doc2_pw)
    _http(base_url, "POST", "/v1/me/password", headers=_auth(d2l["session_token"]), body={"current_password": doc2_secret, "new_password": doc2_pw})
    secrets_seen.append(d2l["session_token"])
    _, _, d2_login = _http(base_url, "POST", "/v1/auth/login", body={"email": doc2_email, "password": doc2_pw})
    doc2_token = d2_login["session_token"]
    secrets_seen.append(doc2_token)

    # 5. Verified visit (+ idempotency replay) + invitation
    visit_idem = f"visit-{suffix}"
    visit_req = {
        "visit_ref": f"VISIT-{suffix}",
        "subject_identifier": subject,
        "asserted_visit_at": "2026-11-25T10:00:00Z",
        "attestation_code": "PRIOR_IN_PERSON_VISIT_DEMO",
    }
    st, _, vbody = _http(
        base_url, "POST", "/v1/doctor/verified-visits",
        headers={**_auth(doc_token), "Idempotency-Key": visit_idem},
        body=visit_req,
    )
    visit_id = vbody["visit_id"]
    record("POST /v1/doctor/verified-visits", st == 201, f"HTTP {st} subject_label={vbody.get('subject_label')}", st)
    examples["verified_visit_201"] = {"request": visit_req, "status": st, "body": _redact(vbody)}

    st_r, _, vrbody = _http(
        base_url, "POST", "/v1/doctor/verified-visits",
        headers={**_auth(doc_token), "Idempotency-Key": visit_idem},
        body=visit_req,
    )
    record(
        "idempotency replay POST /v1/doctor/verified-visits",
        st_r in (200, 201) and vrbody.get("visit_id") == visit_id,
        f"HTTP {st_r} same_visit_id={vrbody.get('visit_id') == visit_id}",
        st_r,
    )

    # Cross-account visit read refused
    st_xv, _, xvbody = _http(base_url, "GET", f"/v1/doctor/verified-visits/{visit_id}", headers=_auth(doc2_token))
    record("cross-account doctor visit read refused", st_xv in (403, 404), f"HTTP {st_xv} {_err_code(xvbody)}", st_xv)

    st, _, ibody = _http(
        base_url, "POST", f"/v1/doctor/verified-visits/{visit_id}/invitations",
        headers={**_auth(doc_token), "Idempotency-Key": f"inv-{suffix}"},
        body={"subject_identifier": subject},
    )
    access_code = ibody["access_code"]
    invitation_id = ibody["invitation_id"]
    secrets_seen.append(access_code)
    record("POST /v1/doctor/verified-visits/{id}/invitations", st == 201, f"HTTP {st} status={ibody.get('status')}", st)
    examples["invitation_201"] = {"status": st, "body": _redact(ibody)}

    # 6. Mismatched identifier registration refused (1 failure, safely below 5/15m limit)
    wrong_pat_email = f"dev.wrong.{suffix}@cardioassist.local"
    st_bad, _, bad_body = _http(
        base_url, "POST", "/v1/patients/register",
        headers={"Idempotency-Key": f"reg-bad-{suffix}"},
        body={
            "access_code": access_code,
            "identifier": "DEMO-ID-999999",
            "email": wrong_pat_email,
            "password": f"TD-Wrong-{uuid.uuid4().hex}",
            "consent_ack": True,
        },
    )
    record(
        "mismatched identifier registration refused",
        st_bad == 401 and _err_code(bad_body) == "invalid_invitation",
        f"HTTP {st_bad} {_err_code(bad_body)}",
        st_bad,
    )

    # Exact matching synthetic registration
    pat_email = f"dev.patient.{suffix}@cardioassist.local"
    pat_password = f"TD-Pat-{uuid.uuid4().hex}"
    secrets_seen.append(pat_password)
    reg_idem = f"reg-{suffix}"
    reg_req = {
        "access_code": access_code,
        "identifier": subject,
        "email": pat_email,
        "password": pat_password,
        "consent_ack": True,
    }
    st, _, reg_body = _http(
        base_url, "POST", "/v1/patients/register",
        headers={"Idempotency-Key": reg_idem},
        body=reg_req,
    )
    if st != 201:
        record("POST /v1/patients/register", False, f"HTTP {st} {_err_code(reg_body)}", st)
        return 1
    assignment_id = reg_body["assignment_id"]
    reg_token = reg_body["session_token"]
    secrets_seen.append(reg_token)
    record("POST /v1/patients/register (exact match)", True, f"HTTP {st} assignment={assignment_id}", st)
    examples["patient_register_201"] = {"request": _redact(reg_req), "status": st, "body": _redact(reg_body)}

    # Patient login
    st, _, pl_body = _http(base_url, "POST", "/v1/auth/login", body={"email": pat_email, "password": pat_password})
    pat_token = pl_body["session_token"]
    secrets_seen.append(pat_token)
    record("POST /v1/auth/login (patient)", st == 200 and pl_body.get("role") == "patient", f"HTTP {st}", st)

    # Consumed invitation replay refused via /v1/patients/link
    st, _, body = _http(
        base_url, "POST", "/v1/patients/link",
        headers={**_auth(pat_token), "Idempotency-Key": f"link-replay-{suffix}"},
        body={"contract_version": "v1", "access_code": access_code, "identifier": subject, "accept_linking": True},
    )
    record("consumed invitation replay refused", st == 401 and _err_code(body) == "invalid_invitation", f"HTTP {st} {_err_code(body)}", st)

    # Assignments
    st, _, body = _http(base_url, "GET", "/v1/me/assignments", headers=_auth(pat_token))
    items = body.get("assignments") or body.get("items") or []
    record("GET /v1/me/assignments", st == 200 and len(items) == 1 and items[0]["assignment_id"] == assignment_id, f"HTTP {st} count={len(items)}", st)

    # Unauthorized role refusals
    st, _, body = _http(base_url, "GET", "/v1/doctor/patients", headers=_auth(pat_token))
    record("role guard: patient -> /v1/doctor/patients refused", st == 403, f"HTTP {st} {_err_code(body)}", st)
    st, _, body = _http(base_url, "POST", "/v1/admin/doctors", headers={**_auth(pat_token), "Idempotency-Key": f"x-{suffix}"}, body=doc_req)
    record("role guard: patient -> /v1/admin/doctors refused", st == 403, f"HTTP {st} {_err_code(body)}", st)
    st, _, body = _http(base_url, "GET", "/v1/me/health-profile", headers=_auth(doc_token))
    record("role guard: doctor -> /v1/me/health-profile refused", st == 403, f"HTTP {st} {_err_code(body)}", st)
    st, _, body = _http(base_url, "POST", "/v1/admin/doctors", headers={**_auth(doc_token), "Idempotency-Key": f"x2-{suffix}"}, body=doc_req)
    record("role guard: doctor -> /v1/admin/doctors refused", st == 403, f"HTTP {st} {_err_code(body)}", st)

    # 7. Patient empty profile + manual input profile + assessment
    st, _, body = _http(base_url, "GET", "/v1/me/health-profile", headers=_auth(pat_token))
    record("GET /v1/me/health-profile (empty state)", st == 404 and _err_code(body) == "health_profile_not_found", f"HTTP {st} {_err_code(body)}", st)
    examples["health_profile_empty_404"] = {"status": st, "body": _redact(body)}

    panel_inputs = {"age": 58, "sex": 1, "cp": 4, "trestbps": 140, "restecg": 1}
    panel_units = {"age": "years", "trestbps": "mmHg"}
    profile_req = {
        "contract_version": "v1",
        "panel_id": "da_a2_resting_v1",
        "panel_version": "1.0.0",
        "inputs": panel_inputs,
        "units": panel_units,
        "missing_reasons": {},
    }
    st, _, prof_body = _http(
        base_url, "PATCH", "/v1/me/health-profile",
        headers={**_auth(pat_token), "Idempotency-Key": f"prof-{suffix}"},
        body=profile_req,
    )
    profile_id = prof_body["health_profile_id"]
    record("PATCH /v1/me/health-profile (manual COMPLETE)", st == 200 and prof_body.get("status") == "COMPLETE", f"HTTP {st} v={prof_body.get('version_number')}", st)
    examples["health_profile_patch_200"] = {"request": profile_req, "status": st, "body": _redact(prof_body)}

    # Prohibited clinical field rejected
    st_proh, _, proh_body = _http(
        base_url, "PATCH", "/v1/me/health-profile",
        headers={**_auth(pat_token), "Idempotency-Key": f"prof-bad-{suffix}"},
        body={
            "contract_version": "v1", "panel_id": "da_a2_resting_v1", "panel_version": "1.0.0",
            "inputs": {"chol": 240}, "units": {}, "missing_reasons": {},
        },
    )
    record("prohibited clinical field refused", st_proh == 422 and _err_code(proh_body) == "prohibited_clinical_field", f"HTTP {st_proh} {_err_code(proh_body)}", st_proh)

    # Assessment submission (SAFE_SCOPE -> 201 INFERENCE_UNAVAILABLE + real_ai_not_authorized)
    assess_req = {
        "contract_version": "v1",
        "assignment_id": assignment_id,
        "health_profile_id": profile_id,
        "panel_id": "da_a2_resting_v1",
        "panel_version": "1.0.0",
        "input_mode": "manual",
        "panel_input": {"inputs": panel_inputs, "units": panel_units, "missing_reasons": {}},
    }
    st, _, abody = _http(
        base_url, "POST", "/v1/assessments",
        headers={**_auth(pat_token), "Idempotency-Key": f"assess-{suffix}"},
        body=assess_req,
    )
    assessment_id = abody["assessment_id"]
    record(
        "POST /v1/assessments (SAFE_SCOPE persisted, no result)",
        st == 201 and abody.get("status") == "INFERENCE_UNAVAILABLE" and abody.get("reason_code") == "real_ai_not_authorized",
        f"HTTP {st} status={abody.get('status')} reason={abody.get('reason_code')}",
        st,
    )
    examples["assessment_create_201"] = {"request": assess_req, "status": st, "body": _redact(abody)}

    # ocr_confirmed assessment refused fail-closed
    st_ocr, _, ocr_abody = _http(
        base_url, "POST", "/v1/assessments",
        headers={**_auth(pat_token), "Idempotency-Key": f"assess-ocr-{suffix}"},
        body={
            "contract_version": "v1", "assignment_id": assignment_id, "health_profile_id": profile_id,
            "panel_id": "da_a2_resting_v1", "panel_version": "1.0.0", "input_mode": "ocr_confirmed",
            "ocr_source": {"document_id": str(uuid.uuid4()), "extraction_id": str(uuid.uuid4()), "extraction_version": 1},
        },
    )
    record("ocr_confirmed assessment refused", st_ocr == 403 and _err_code(ocr_abody) == "ocr_inference_not_authorized", f"HTTP {st_ocr} {_err_code(ocr_abody)}", st_ocr)

    # Patient status detail & list
    st, _, pdet = _http(base_url, "GET", f"/v1/assessments/{assessment_id}", headers=_auth(pat_token))
    record(
        "GET /v1/assessments/{id} (patient status-only)",
        st == 200 and pdet.get("research_output") is None and "inputs" not in pdet,
        f"HTTP {st} status={pdet.get('status')} research_output={pdet.get('research_output')}",
        st,
    )
    examples["assessment_detail_patient_200"] = {"status": st, "body": _redact(pdet)}

    st, _, plist = _http(base_url, "GET", "/v1/me/assessments", headers=_auth(pat_token))
    record("GET /v1/me/assessments", st == 200 and len(plist.get("items", [])) == 1, f"HTTP {st} count={len(plist.get('items', []))}", st)

    # Cross-account doctor2 cannot read doc1's patient assessment
    st_xa, _, xabody = _http(base_url, "GET", f"/v1/assessments/{assessment_id}", headers=_auth(doc2_token))
    record("cross-account doctor2 assessment detail refused", st_xa in (403, 404), f"HTTP {st_xa} {_err_code(xabody)}", st_xa)

    # Doctor reads assigned patient / assessment / history
    st, _, dpat = _http(base_url, "GET", "/v1/doctor/patients", headers=_auth(doc_token))
    record("GET /v1/doctor/patients", st == 200 and len(dpat.get("items", [])) == 1, f"HTTP {st} count={len(dpat.get('items', []))}", st)
    examples["doctor_patients_200"] = {"status": st, "body": _redact(dpat)}

    st, _, dass = _http(base_url, "GET", f"/v1/doctor/assignments/{assignment_id}/assessments", headers=_auth(doc_token))
    record("GET /v1/doctor/assignments/{id}/assessments", st == 200, f"HTTP {st} count={len(dass.get('items', []))}", st)

    st, _, ddet = _http(base_url, "GET", f"/v1/assessments/{assessment_id}", headers=_auth(doc_token))
    record("GET /v1/assessments/{id} (doctor snapshot, null score)", st == 200 and ddet.get("research_output") is None and "inputs" in ddet, f"HTTP {st} status={ddet.get('status')}", st)
    examples["assessment_detail_doctor_200"] = {"status": st, "body": _redact(ddet)}

    st, _, dhist = _http(base_url, "GET", f"/v1/doctor/assignments/{assignment_id}/history", headers=_auth(doc_token))
    record("GET /v1/doctor/assignments/{id}/history", st == 200 and len(dhist.get("items", [])) >= 1, f"HTTP {st} count={len(dhist.get('items', []))}", st)

    # Doctor review refusal without durable eligible result
    st, _, rev_body = _http(
        base_url, "POST", f"/v1/assessments/{assessment_id}/reviews",
        headers={**_auth(doc_token), "Idempotency-Key": f"rev-{suffix}"},
        body={
            "contract_version": "v1", "expected_review_state": "NOT_REVIEWED",
            "expected_review_version": 0, "decision": "ACCEPTED",
            "reason_code": "REVIEW_COMPLETE", "rationale": "Expected refusal without durable result.",
        },
    )
    record("POST /v1/assessments/{id}/reviews refused (no result)", st == 409 and _err_code(rev_body) == "review_transition_conflict", f"HTTP {st} {_err_code(rev_body)}", st)
    examples["review_refusal_no_result_409"] = {"status": st, "body": _redact(rev_body)}

    # 8. Patient history / messages / notifications / documents (OCR unavailable)
    for path in ("/v1/me/history", "/v1/me/messages", "/v1/me/notifications", "/v1/me/documents"):
        st, _, body = _http(base_url, "GET", path, headers=_auth(pat_token))
        record(f"GET {path}", st == 200, f"HTTP {st} items={len(body.get('items', []))}", st)

    # Unlisted PDF rejected by server-owned SHA-256 fixture allowlist before reaching OCR worker
    mp_bad, mp_bad_ct = _multipart_demo_upload(allowlisted_fixture=False)
    st_badpdf, _, badpdf_body = _http(
        base_url, "POST", "/v1/me/documents",
        headers={**_auth(pat_token), "Idempotency-Key": f"docbad-{suffix}"},
        body=mp_bad, content_type=mp_bad_ct,
    )
    record(
        "POST /v1/me/documents (unlisted PDF rejected by allowlist)",
        st_badpdf == 422 and _err_code(badpdf_body) == "invalid_document_content",
        f"HTTP {st_badpdf} {_err_code(badpdf_body)}",
        st_badpdf,
    )

    # Allowlisted fixture PDF passes SHA-256 admission and fails closed with 503 worker_unavailable (no OCR worker running)
    mp_body, mp_ct = _multipart_demo_upload(allowlisted_fixture=True)
    st_up, _, up_body = _http(
        base_url, "POST", "/v1/me/documents",
        headers={**_auth(pat_token), "Idempotency-Key": f"docup-{suffix}"},
        body=mp_body, content_type=mp_ct,
    )
    record(
        "POST /v1/me/documents (allowlisted fixture hits OCR boundary: worker_unavailable)",
        st_up == 503 and _err_code(up_body) == "worker_unavailable",
        f"HTTP {st_up} {_err_code(up_body)}",
        st_up,
    )
    examples["document_upload_ocr_unavailable_503"] = {"status": st_up, "body": _redact(up_body)}

    # 9. Scientific-read routes (truthful no-result behavior)
    st_psr, _, psr_body = _http(base_url, "GET", f"/v1/me/assessments/{assessment_id}/scientific-read", headers=_auth(pat_token))
    arm_a_ok = (
        st_psr == 200
        and isinstance(psr_body, dict)
        and psr_body.get("schema_version") == "cardioassist.term1.explanation_presentation/v1"
        and psr_body.get("patient_display_state") == "STATUS_ONLY"
        and "research_output" not in psr_body
    )
    record(
        "patient scientific-read default (Arm A STATUS_ONLY)",
        arm_a_ok,
        f"HTTP {st_psr} schema_version={psr_body.get('schema_version') if isinstance(psr_body, dict) else '?'} state={psr_body.get('patient_display_state') if isinstance(psr_body, dict) else '?'}",
        st_psr,
    )
    examples["patient_scientific_read_arm_a_200"] = {"status": st_psr, "body": _redact(psr_body)}

    st_psr_ar, _, psr_ar = _http(base_url, "GET", f"/v1/me/assessments/{assessment_id}/scientific-read?language=ar-EG", headers=_auth(pat_token))
    record("patient scientific-read ar-EG (Arm A)", st_psr_ar == 200 and psr_ar.get("patient_display_state") == "STATUS_ONLY", f"HTTP {st_psr_ar}", st_psr_ar)

    st_psr_bad, _, psr_bad = _http(base_url, "GET", f"/v1/me/assessments/{assessment_id}/scientific-read?language=fr", headers=_auth(pat_token))
    record("patient scientific-read invalid language refused", st_psr_bad == 422, f"HTTP {st_psr_bad} {_err_code(psr_bad)}", st_psr_bad)

    st_psr_doc, _, psr_doc = _http(base_url, "GET", f"/v1/me/assessments/{assessment_id}/scientific-read", headers=_auth(doc_token))
    record("patient scientific-read refuses doctor role", st_psr_doc in (403, 404), f"HTTP {st_psr_doc} {_err_code(psr_doc)}", st_psr_doc)

    st_psr_x, _, psr_x = _http(base_url, "GET", f"/v1/me/assessments/{uuid.uuid4()}/scientific-read", headers=_auth(pat_token))
    record("patient scientific-read nonexistent assessment 404", st_psr_x == 404, f"HTTP {st_psr_x} {_err_code(psr_x)}", st_psr_x)

    st_dsr, _, dsr_body = _http(base_url, "GET", f"/v1/doctor/assessments/{assessment_id}/scientific-read", headers=_auth(doc_token))
    dsr_ok = (
        st_dsr == 200
        and isinstance(dsr_body, dict)
        and dsr_body.get("scientific_presentation") == "WITHHELD_NO_RESULT"
    ) or st_dsr in (403, 404, 409)
    record(
        "doctor scientific-read truthful no-result behavior",
        dsr_ok,
        f"HTTP {st_dsr} scientific_presentation={dsr_body.get('scientific_presentation') if isinstance(dsr_body, dict) else '?'} err={_err_code(dsr_body)}",
        st_dsr,
    )
    examples["doctor_scientific_read_no_result"] = {"status": st_dsr, "body": _redact(dsr_body)}

    st_dsr_x, _, dsr_x = _http(base_url, "GET", f"/v1/doctor/assessments/{assessment_id}/scientific-read", headers=_auth(doc2_token))
    record("doctor scientific-read cross-account refused", st_dsr_x in (403, 404), f"HTTP {st_dsr_x} {_err_code(dsr_x)}", st_dsr_x)

    st_dsr_p, _, dsr_p = _http(base_url, "GET", f"/v1/doctor/assessments/{assessment_id}/scientific-read", headers=_auth(pat_token))
    record("doctor scientific-read refuses patient role", st_dsr_p in (403, 404), f"HTTP {st_dsr_p} {_err_code(dsr_p)}", st_dsr_p)

    # 10. Session management: list, cross-account delete, refresh rotation, logout
    st_s1, _, sess_doc = _http(base_url, "GET", "/v1/me/sessions", headers=_auth(doc_token))
    doc_session_id = sess_doc["sessions"][0]["session_id"] if isinstance(sess_doc, dict) and sess_doc.get("sessions") else None
    record("GET /v1/me/sessions (doctor)", st_s1 == 200 and bool(doc_session_id), f"HTTP {st_s1} count={len(sess_doc.get('sessions', []))}", st_s1)

    if doc_session_id:
        st_delx, _, delx = _http(base_url, "DELETE", f"/v1/me/sessions/{doc_session_id}", headers=_auth(pat_token))
        record("cross-account session revoke refused (404)", st_delx == 404, f"HTTP {st_delx} {_err_code(delx)}", st_delx)

    st_ref, _, ref_body = _http(base_url, "POST", "/v1/auth/refresh", headers=_auth(pat_token), body={})
    new_pat_token = ref_body.get("session_token", "") if isinstance(ref_body, dict) else ""
    if new_pat_token:
        secrets_seen.append(new_pat_token)
    record("POST /v1/auth/refresh rotates session", st_ref == 200 and bool(new_pat_token) and new_pat_token != pat_token, f"HTTP {st_ref}", st_ref)

    st_old, _, old_body = _http(base_url, "GET", "/v1/auth/me", headers=_auth(pat_token))
    record("old session token refused after refresh", st_old == 401 and _err_code(old_body) == "invalid_session", f"HTTP {st_old} {_err_code(old_body)}", st_old)

    st_new, _, _ = _http(base_url, "GET", "/v1/auth/me", headers=_auth(new_pat_token))
    record("new session token works after refresh", st_new == 200, f"HTTP {st_new}", st_new)

    st_out, _, _ = _http(base_url, "POST", "/v1/auth/logout", headers=_auth(new_pat_token), body={})
    record("POST /v1/auth/logout", st_out in (200, 204), f"HTTP {st_out}", st_out)

    st_after, _, after_body = _http(base_url, "GET", "/v1/auth/me", headers=_auth(new_pat_token))
    record("revoked session refused after logout", st_after == 401 and _err_code(after_body) == "invalid_session", f"HTTP {st_after} {_err_code(after_body)}", st_after)

    # DB provenance check (zero inference_result rows!)
    db_prov = _db_provenance(db_file)
    record(
        "DB provenance: head=20261202_10, DISABLED, 0 inference_result rows",
        db_prov["alembic_heads"] == ["20261202_10"]
        and db_prov["integrity_check"] == "ok"
        and db_prov["foreign_key_violations"] == 0
        and db_prov["barrier_trigger_present"] is True
        and db_prov["a3_activation_state"]["state"] == "DISABLED"
        and db_prov["inference_result_rows"] == 0,
        f"head={db_prov['alembic_heads']}, results={db_prov['inference_result_rows']}, assessments={db_prov['assessment_rows']}",
    )

    # Log secret leak check
    leaked = _check_log_for_leaks(log_file, secrets_seen)
    record("backend log contains zero leaked passwords/tokens/codes", not leaked, f"secret_found={leaked}")

    # Persist restart state atomically with user-only ACL/mode inside private run_root (NEVER in repo!)
    restart_state = {
        "schema": "cardioassist.term1.team_dev_restart_state/v1",
        "run_id": manifest["run_id"],
        "assessment_id": assessment_id,
        "assignment_id": assignment_id,
        "health_profile_id": profile_id,
        "doctor_email": doc_email,
        "patient_email": pat_email,
        "doctor_password": doc_new_password,
        "patient_password": pat_password,
    }
    _write_private_json_atomic(state_out, restart_state)

    passed = sum(1 for c in checks if c["outcome"] == "PASS")
    failed = sum(1 for c in checks if c["outcome"] == "FAIL")
    report = {
        "schema": "cardioassist.term1.team_dev_http_smoke/v1",
        "phase": "full",
        "executed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_url": base_url,
        "run_id": manifest["run_id"],
        "status": "PASS" if failed == 0 else "FAIL",
        "passed": passed,
        "failed": failed,
        "checks": checks,
        "sanitized_examples": examples,
    }
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    db_prov_out.parent.mkdir(parents=True, exist_ok=True)
    db_prov_out.write_text(json.dumps(db_prov, indent=2) + "\n", encoding="utf-8")

    # Save sanitized examples to the requested path (private run_root by default, never tracked repo).
    examples_out.parent.mkdir(parents=True, exist_ok=True)
    examples_out.write_text(json.dumps({
        "schema": "cardioassist.term1.synthetic_examples/v1",
        "note": "Captured from real isolated SAFE_SCOPE loopback HTTP execution. All credentials/tokens/codes redacted. Synthetic data only.",
        "run_id": manifest["run_id"],
        "examples": examples,
    }, indent=2) + "\n", encoding="utf-8")

    print(f"[smoke:full] {report['status']} passed={passed} failed={failed}")
    print(f"[smoke:full] report={report_out}")
    return 0 if failed == 0 else 1


def _run_post_restart(base_url: str, run_root: Path, state_in: Path, report_out: Path) -> int:
    p, manifest, _pid_info, canonical_url = _validate_active_run_target(run_root, base_url)
    base_url = canonical_url
    _assert_no_reparse_ancestors(state_in)
    if not state_in.is_file() or is_reparse_or_symlink(state_in):
        raise IsolationError(f"Restart state file missing or symlink/reparse: '{state_in}'.")
    if not is_strictly_within_directory(state_in.resolve(), p["root"].resolve()):
        raise IsolationError(f"Restart state file must reside inside run_root: '{state_in}'.")
    _verify_private_file(state_in)
    st_data = json.loads(state_in.read_text(encoding="utf-8"))
    if not isinstance(st_data, dict) or st_data.get("run_id") != manifest["run_id"]:
        raise IsolationError(
            f"Restart state run_id mismatch ({st_data.get('run_id')!r} != {manifest['run_id']!r})."
        )
    db_file = p["db_file"]
    checks: list[dict[str, Any]] = []

    def record(step: str, passed: bool, detail: str = "", status_code: int | None = None) -> None:
        checks.append({"step": step, "outcome": "PASS" if passed else "FAIL", "status_code": status_code, "detail": detail})
        print(f"  {'PASS' if passed else 'FAIL'}  {step}" + (f"  ::  {detail}" if detail else ""))

    st, _, p_login = _http(base_url, "POST", "/v1/auth/login", body={"email": st_data["patient_email"], "password": st_data["patient_password"]})
    pat_token = p_login.get("session_token", "")
    record("post-restart patient login", st == 200 and bool(pat_token), f"HTTP {st}", st)

    st, _, prof = _http(base_url, "GET", "/v1/me/health-profile", headers=_auth(pat_token))
    record("post-restart health profile persisted", st == 200 and prof.get("health_profile_id") == st_data["health_profile_id"], f"HTTP {st}", st)

    st, _, det = _http(base_url, "GET", f"/v1/assessments/{st_data['assessment_id']}", headers=_auth(pat_token))
    record("post-restart assessment persisted (INFERENCE_UNAVAILABLE)", st == 200 and det.get("status") == "INFERENCE_UNAVAILABLE" and det.get("research_output") is None, f"HTTP {st} status={det.get('status')}", st)

    st, _, hist = _http(base_url, "GET", "/v1/me/history", headers=_auth(pat_token))
    record("post-restart history persisted", st == 200 and len(hist.get("items", [])) >= 1, f"HTTP {st} count={len(hist.get('items', []))}", st)

    st, _, d_login = _http(base_url, "POST", "/v1/auth/login", body={"email": st_data["doctor_email"], "password": st_data["doctor_password"]})
    doc_token = d_login.get("session_token", "")
    st_dh, _, dh = _http(base_url, "GET", f"/v1/doctor/assignments/{st_data['assignment_id']}/history", headers=_auth(doc_token))
    st_dd, _, dd = _http(base_url, "GET", f"/v1/assessments/{st_data['assessment_id']}", headers=_auth(doc_token))
    st_da, _, da = _http(base_url, "GET", f"/v1/doctor/assignments/{st_data['assignment_id']}/assessments", headers=_auth(doc_token))
    record(
        "post-restart doctor history, assessment detail & empty review queue persisted",
        st_dh == 200 and len(dh.get("items", [])) >= 1
        and st_dd == 200 and dd.get("status") == "INFERENCE_UNAVAILABLE"
        and st_da == 200 and len(da.get("items", [])) == 0,
        f"history={len(dh.get('items', []))}, review_queue={len(da.get('items', []))}, detail_status={dd.get('status')}",
        st_dh,
    )

    # Logout both temporary post-restart verification sessions
    _http(base_url, "POST", "/v1/auth/logout", headers=_auth(pat_token), body={})
    _http(base_url, "POST", "/v1/auth/logout", headers=_auth(doc_token), body={})

    db_prov = _db_provenance(db_file)
    record(
        "post-restart DB still SAFE_SCOPE (0 result rows, DISABLED)",
        db_prov["inference_result_rows"] == 0 and db_prov["a3_activation_state"]["state"] == "DISABLED" and db_prov["integrity_check"] == "ok",
        f"results={db_prov['inference_result_rows']}, assessments={db_prov['assessment_rows']}",
    )

    passed = sum(1 for c in checks if c["outcome"] == "PASS")
    failed = sum(1 for c in checks if c["outcome"] == "FAIL")
    report = {
        "schema": "cardioassist.term1.team_dev_http_restart_persistence/v1",
        "phase": "post-restart",
        "executed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "base_url": base_url,
        "run_id": manifest["run_id"],
        "status": "PASS" if failed == 0 else "FAIL",
        "passed": passed,
        "failed": failed,
        "checks": checks,
    }
    report_out.parent.mkdir(parents=True, exist_ok=True)
    report_out.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"[smoke:post-restart] {report['status']} passed={passed} failed={failed}")
    print(f"[smoke:post-restart] report={report_out}")
    return 0 if failed == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--run-root", required=True)
    parser.add_argument("--base-url", required=True)
    parser.add_argument("--phase", choices=("full", "post-restart"), default="full")
    parser.add_argument(
        "--report-dir",
        default=None,
        help="Optional directory for generated smoke/provenance reports (defaults to <run-root>/smoke_reports to keep Git clean).",
    )
    parser.add_argument(
        "--examples-out",
        default=None,
        help="Optional path for sanitized examples JSON (defaults to <report-dir>/synthetic_request_examples.json).",
    )
    args = parser.parse_args(argv)

    try:
        run_root = Path(os.path.abspath(args.run_root))
        _assert_no_reparse_ancestors(run_root)
        _assert_outside_repo(run_root, label="Run root")
        # Validate loopback target + active run identity before creating any output directories.
        _validate_active_run_target(run_root, args.base_url)

        if args.report_dir:
            report_dir = Path(os.path.abspath(args.report_dir))
            report_dir.mkdir(parents=True, exist_ok=True)
        else:
            report_dir = run_root / "smoke_reports"
            create_or_verify_private_directory(report_dir, strict_private=True)

        examples_out = (
            Path(os.path.abspath(args.examples_out))
            if args.examples_out
            else report_dir / "synthetic_request_examples.json"
        )
        state_file = run_root / "smoke_restart_state.json"

        if args.phase == "full":
            return _run_full(
                args.base_url,
                run_root,
                state_file,
                report_dir / "http_smoke_report.json",
                report_dir / "db_provenance_report.json",
                examples_out,
            )
        return _run_post_restart(
            args.base_url,
            run_root,
            state_file,
            report_dir / "http_restart_persistence_report.json",
        )
    except IsolationError as exc:
        print(f"[REFUSED] {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
