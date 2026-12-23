"""Generate API_ENDPOINT_MATRIX.md and sanitized POSTMAN_COLLECTION.json for Term 1 team-dev.

Derived strictly from the exported LIVE ``delivery/term1-team-dev/openapi.current.json``
(47 operations / 45 paths). Fails closed if any served operation is unclassified
or any classified entry is missing from the served document.

Never modifies ``delivery/term1-shell/``.
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
TEAM_DEV_DIR = SCRIPT_DIR.parent
OPENAPI_CURRENT = TEAM_DEV_DIR / "openapi.current.json"
MATRIX_OUT = TEAM_DEV_DIR / "API_ENDPOINT_MATRIX.md"
POSTMAN_OUT = TEAM_DEV_DIR / "POSTMAN_COLLECTION.json"

METHODS = ("get", "post", "put", "patch", "delete")

SPEC: dict[tuple[str, str], dict[str, str]] = {
    ("post", "/v1/auth/login"): {"role": "public", "availability": "LIVE", "purpose": "Email + password login; issues opaque bearer session token.", "transitions": "session created"},
    ("post", "/v1/auth/logout"): {"role": "authenticated", "availability": "LIVE", "purpose": "Revoke the presented session.", "transitions": "session -> revoked"},
    ("get", "/v1/auth/me"): {"role": "authenticated", "availability": "LIVE", "purpose": "Caller profile (no token/hash/verifier).", "transitions": "none"},
    ("post", "/v1/auth/refresh"): {"role": "authenticated", "availability": "LIVE", "purpose": "Atomically rotate current session token.", "transitions": "old session revoked; new session created"},
    ("post", "/v1/me/password"): {"role": "authenticated", "availability": "LIVE", "purpose": "Change password; clears temp flag; revokes other sessions.", "transitions": "password_change_required -> false"},
    ("get", "/v1/me/sessions"): {"role": "authenticated", "availability": "LIVE", "purpose": "List caller's own sessions.", "transitions": "none"},
    ("delete", "/v1/me/sessions/{session_id}"): {"role": "authenticated", "availability": "LIVE", "purpose": "Revoke one own session (cross-account id -> 404).", "transitions": "session -> revoked"},
    ("post", "/v1/admin/doctors"): {"role": "admin", "availability": "LIVE", "purpose": "Provision synthetic doctor; returns one-time temp_secret.", "transitions": "doctor created; password_change_required=true"},
    ("patch", "/v1/admin/accounts/{user_id}/status"): {"role": "admin", "availability": "LIVE", "purpose": "Enable/suspend/disable account; last-admin protection.", "transitions": "account status updated"},
    ("post", "/v1/doctor/verified-visits"): {"role": "doctor", "availability": "LIVE", "purpose": "Attest prior in-person visit for synthetic DEMO-ID.", "transitions": "visit created"},
    ("get", "/v1/doctor/verified-visits/{visit_id}"): {"role": "doctor (owner)", "availability": "LIVE", "purpose": "Read owned verified visit (cross-account -> 404).", "transitions": "none"},
    ("post", "/v1/doctor/verified-visits/{visit_id}/invitations"): {"role": "doctor (owner)", "availability": "LIVE", "purpose": "Issue single-use invitation; access_code returned once.", "transitions": "invitation -> ACTIVE"},
    ("get", "/v1/doctor/invitations/{invitation_id}"): {"role": "doctor (owner)", "availability": "LIVE", "purpose": "Read invitation metadata (never re-shows access_code).", "transitions": "none"},
    ("post", "/v1/doctor/invitations/{invitation_id}/revoke"): {"role": "doctor (owner)", "availability": "LIVE", "purpose": "Revoke owned invitation.", "transitions": "invitation -> REVOKED"},
    ("post", "/v1/patients/register"): {"role": "public (invitation code)", "availability": "LIVE", "purpose": "Atomic patient registration against live invitation.", "transitions": "invitation -> CONSUMED; patient + assignment created"},
    ("post", "/v1/patients/link"): {"role": "patient", "availability": "LIVE", "purpose": "Link existing patient to another inviting doctor.", "transitions": "assignment created"},
    ("get", "/v1/me/assignments"): {"role": "patient", "availability": "LIVE", "purpose": "List caller's active doctor assignments.", "transitions": "none"},
    ("post", "/v1/doctor/assignments/{assignment_id}/revoke"): {"role": "doctor (owner)", "availability": "LIVE", "purpose": "Doctor revokes owned assignment.", "transitions": "assignment -> revoked"},
    ("post", "/v1/me/assignments/{assignment_id}/revoke"): {"role": "patient", "availability": "LIVE", "purpose": "Patient revokes own assignment.", "transitions": "assignment -> revoked"},
    ("post", "/v1/me/consent/synthetic-demo/revoke"): {"role": "patient", "availability": "LIVE", "purpose": "Withdraw patient-wide synthetic-demo consent.", "transitions": "consent -> revoked"},
    ("get", "/v1/me/health-profile"): {"role": "patient", "availability": "LIVE-EMPTY", "purpose": "Read active immutable profile version (empty -> 404 health_profile_not_found).", "transitions": "none"},
    ("patch", "/v1/me/health-profile"): {"role": "patient", "availability": "LIVE", "purpose": "Manual-only merge into immutable da_a2_resting_v1 profile.", "transitions": "version n -> n+1 (DRAFT/COMPLETE)"},
    ("post", "/v1/assessments"): {"role": "patient", "availability": "LIVE-NO-SCORE", "purpose": "Submit immutable snapshot. SAFE_SCOPE persists 201 INFERENCE_UNAVAILABLE (real_ai_not_authorized); ocr_confirmed -> 403.", "transitions": "assessment persisted -> INFERENCE_UNAVAILABLE"},
    ("get", "/v1/me/assessments"): {"role": "patient", "availability": "LIVE-EMPTY", "purpose": "Cursor-paginated status-only list of own assessments.", "transitions": "none"},
    ("get", "/v1/assessments/{assessment_id}"): {"role": "patient (own) / doctor (assigned)", "availability": "LIVE", "purpose": "Role-projected detail (patient status-only; doctor includes snapshot, research_output=null).", "transitions": "none"},
    ("get", "/v1/me/assessments/{assessment_id}/scientific-read"): {"role": "patient (own)", "availability": "LIVE-ARM-A-DEFAULT", "purpose": "Two-arm IBEE union: Arm A STATUS_ONLY default; Arm B requires exact-bound Patient Display B grant + verified durable D4 result. Query: ?language=en|ar-EG.", "transitions": "none"},
    ("get", "/v1/doctor/assessments/{assessment_id}/scientific-read"): {"role": "doctor (assigned)", "availability": "GATED-NO-RESULT", "purpose": "Authorized doctor scientific read with bilingual explanations; returns WITHHELD_NO_RESULT / refusal without durable verified result. Query: ?language=en|ar-EG (not declared in OpenAPI).", "transitions": "none"},
    ("post", "/v1/assessments/{assessment_id}/reviews"): {"role": "doctor (assigned)", "availability": "BLOCKED-AI", "purpose": "Record review decision (CAS). Refused 409 review_transition_conflict without durable eligible result.", "transitions": "NOT_REVIEWED -> ACCEPTED/REJECTED/REASSESSMENT_REQUESTED (gated)"},
    ("post", "/v1/assessments/{assessment_id}/follow-up"): {"role": "doctor (assigned)", "availability": "BLOCKED-AI", "purpose": "Create educational follow-up linked to a review.", "transitions": "follow-up recorded (requires review_id)"},
    ("get", "/v1/doctor/patients"): {"role": "doctor", "availability": "LIVE", "purpose": "List active assigned patients (paginated).", "transitions": "none"},
    ("get", "/v1/doctor/assignments/{assignment_id}/assessments"): {"role": "doctor (assigned)", "availability": "LIVE", "purpose": "List assessments for one active assignment.", "transitions": "none"},
    ("get", "/v1/doctor/assignments/{assignment_id}/history"): {"role": "doctor (assigned)", "availability": "LIVE", "purpose": "Longitudinal history for one active assignment.", "transitions": "none"},
    ("post", "/v1/doctor/assignments/{assignment_id}/assessments/{assessment_id}/documents/{document_id}/acknowledge"): {"role": "doctor (assigned)", "availability": "BLOCKED-OP", "purpose": "Acknowledge bound document (needs OCR worker & bound doc).", "transitions": "document -> acknowledged"},
    ("get", "/v1/doctor/assignments/{assignment_id}/documents/{document_id}/content"): {"role": "doctor (assigned)", "availability": "BLOCKED-OP", "purpose": "Download authorized bound document bytes.", "transitions": "none"},
    ("get", "/v1/me/history"): {"role": "patient", "availability": "LIVE-EMPTY", "purpose": "Own longitudinal history.", "transitions": "none"},
    ("get", "/v1/me/notifications"): {"role": "patient", "availability": "LIVE-EMPTY", "purpose": "Own notifications.", "transitions": "none"},
    ("post", "/v1/me/notifications/{notification_id}/read"): {"role": "patient", "availability": "BLOCKED-AI", "purpose": "Mark notification read with version CAS (none exist pre-review).", "transitions": "unread -> read"},
    ("get", "/v1/me/messages"): {"role": "patient", "availability": "LIVE-EMPTY", "purpose": "Own messages from assigned doctors.", "transitions": "none"},
    ("get", "/v1/me/documents"): {"role": "patient", "availability": "LIVE-EMPTY", "purpose": "List own stored documents (works without OCR worker).", "transitions": "none"},
    ("post", "/v1/me/documents"): {"role": "patient", "availability": "BLOCKED-OP", "purpose": "Upload fabricated demo PDF/image (multipart). Returns 503 worker_unavailable without OCR worker.", "transitions": "document -> PENDING_SCAN"},
    ("get", "/v1/me/documents/{document_id}"): {"role": "patient", "availability": "BLOCKED-OP", "purpose": "Read owned document metadata.", "transitions": "none"},
    ("post", "/v1/me/documents/{document_id}/extract"): {"role": "patient", "availability": "BLOCKED-OP", "purpose": "Run local OCR extraction into new version.", "transitions": "PENDING_SCAN -> EXTRACTED"},
    ("get", "/v1/me/documents/{document_id}/extraction"): {"role": "patient", "availability": "BLOCKED-OP", "purpose": "Read latest extraction version.", "transitions": "none"},
    ("post", "/v1/me/documents/{document_id}/confirm"): {"role": "patient", "availability": "BLOCKED-OP", "purpose": "Patient confirms extracted values (NOT clinician verification).", "transitions": "EXTRACTED -> CONFIRMED"},
    ("get", "/v1/me/documents/{document_id}/content"): {"role": "patient", "availability": "BLOCKED-OP", "purpose": "Download verified document bytes.", "transitions": "none"},
    ("post", "/v1/monitoring/observations"): {"role": "public (legacy)", "availability": "LEGACY", "purpose": "Legacy Track-B monitoring write (separate from Term 1 patient history).", "transitions": "monitoring observation stored"},
    ("post", "/v1/predictions/cad-tabular"): {"role": "public (legacy)", "availability": "LEGACY-MOCK-NOT-ASSESSMENT", "purpose": "Legacy MOCK_SYNTHETIC CAD route. NOT a substitute for real assessment results.", "transitions": "none"},
}

AVAIL_DESC = {
    "LIVE": "Works end to end against isolated SAFE_SCOPE team-dev runtime.",
    "LIVE-EMPTY": "Works; documented empty state on fresh database.",
    "LIVE-NO-SCORE": "Persists immutable snapshot (HTTP 201), terminates INFERENCE_UNAVAILABLE (real_ai_not_authorized), zero result rows.",
    "LIVE-ARM-A-DEFAULT": "Returns IBEE Arm A STATUS_ONLY by default; Arm B requires exact-bound Patient Display B grant + verified durable D4 result.",
    "GATED-NO-RESULT": "Served and authorized; returns honest withheld/refusal state without durable verified result.",
    "BLOCKED-AI": "Reaches real guard; requires authorized durable result row (unavailable in CP01 SAFE_SCOPE).",
    "BLOCKED-OP": "Requires separate restricted OCR worker deployment (503 worker_unavailable in CP01 default).",
    "LEGACY": "Unchanged legacy Track-B endpoint.",
    "LEGACY-MOCK-NOT-ASSESSMENT": "Legacy deterministic MOCK_SYNTHETIC endpoint — NEVER use as a substitute for Term 1 assessment results.",
}


def _body_summary(op: dict[str, Any]) -> str:
    content = op.get("requestBody", {}).get("content", {})
    if not content:
        return "-"
    parts = []
    for media, spec in content.items():
        schema = spec.get("schema", {})
        ref = schema.get("$ref", "")
        name = ref.split("/")[-1] if ref else "inline-object"
        parts.append(f"`{media}`: `{name}`")
    return "<br>".join(parts)


def _resp_summary(op: dict[str, Any]) -> str:
    parts = []
    for code in sorted(op.get("responses", {})):
        entry = op["responses"][code]
        codes = entry.get("x-error-codes") or []
        parts.append(f"{code} ({', '.join(codes)})" if codes else str(code))
    return "<br>".join(parts)


def build_matrix(doc: dict[str, Any]) -> str:
    served = [
        (m, p)
        for p, item in doc["paths"].items()
        for m in item
        if m in METHODS
    ]
    unclassified = [x for x in served if x not in SPEC]
    stale = [x for x in SPEC if x not in served]
    if unclassified or stale:
        raise SystemExit(f"Matrix classification mismatch! unclassified={unclassified} stale={stale}")

    ordered = sorted(served, key=lambda x: (x[1], x[0]))
    lines = [
        "# API Endpoint Matrix — Term 1 Team Dev (CP01)",
        "",
        "Generated directly from the **live** served `openapi.current.json`",
        "(`delivery/term1-team-dev/scripts/generate_team_artifacts.py`).",
        "The historical frozen shell matrix (`delivery/term1-shell/API_ENDPOINT_MATRIX.md`, 45/43) is preserved untouched.",
        "",
        f"- Operations: **{len(ordered)}**",
        f"- Paths: **{len(doc['paths'])}**",
        "- Additive vs historical shell (45/43): `GET /v1/doctor/assessments/{assessment_id}/scientific-read`, `GET /v1/me/assessments/{assessment_id}/scientific-read`",
        "- Migration head: `20261202_10`",
        "",
        "## Availability legend",
        "",
        "| Tag | Meaning |",
        "| --- | --- |",
        *[f"| `{k}` | {v} |" for k, v in AVAIL_DESC.items()],
        "",
        "## Important OpenAPI quirks (from live served document)",
        "",
        "1. **`GET /v1/me/assessments/{assessment_id}/scientific-read`**: OpenAPI `200` schema references `term1_error.schema.json` as a placeholder; actual `200` response is the exact IBEE document (Arm A `cardioassist.term1.explanation_presentation/v1` by default, or Arm B `cardioassist.term1.explanation_patient_b/v2` only with operator grant + verified durable D4 result). Neither arm includes `scientific_read_arm`.",
        "2. **`GET /v1/doctor/assessments/{assessment_id}/scientific-read`**: requires `Authorization: Bearer <token>` and accepts optional `?language=en|ar-EG`, although the served OpenAPI omits those two parameters.",
        "3. **C3 wrapper routes**: several `term1-c3-candidate` routes omit `Authorization` in OpenAPI `parameters`. Rule for clients: **send `Authorization: Bearer <token>` on every `/v1` route except `POST /v1/auth/login`, `POST /v1/patients/register`, `POST /v1/predictions/cad-tabular`, and `POST /v1/monitoring/observations`.**",
        "4. **Legacy routes (NOT assessment substitutes)**: `POST /v1/predictions/cad-tabular` (`createCadTabularPrediction`, deterministic `MOCK_SYNTHETIC`) and `POST /v1/monitoring/observations` (`createMonitoringObservation`, separate legacy Track-B monitoring write) MUST NOT be used as substitutes for real Term 1 assessment results.",
        "",
        "## Operations inventory (47 / 45)",
        "",
        "| # | Method | Path | Operation ID | Role | Headers | Query | Availability | Purpose |",
        "| - | --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for i, (m, p) in enumerate(ordered, start=1):
        op = doc["paths"][p][m]
        spec = SPEC[(m, p)]
        hdrs = ", ".join(f"`{x['name']}`" for x in op.get("parameters", []) if x.get("in") == "header") or "-"
        qry = ", ".join(f"`{x['name']}`" for x in op.get("parameters", []) if x.get("in") == "query") or "-"
        lines.append(
            f"| {i} | `{m.upper()}` | `{p}` | `{op.get('operationId', '')}` | {spec['role']} | {hdrs} | {qry} | `{spec['availability']}` | {spec['purpose']} |"
        )

    lines += [
        "",
        "## Bodies, responses and transitions",
        "",
        "| Method | Path | Request body | Responses (status / x-error-codes) | Transitions |",
        "| --- | --- | --- | --- | --- |",
    ]
    for m, p in ordered:
        op = doc["paths"][p][m]
        spec = SPEC[(m, p)]
        lines.append(
            f"| `{m.upper()}` | `{p}` | {_body_summary(op)} | {_resp_summary(op)} | {spec['transitions']} |"
        )
    lines.append("")
    return "\n".join(lines)


def _pm_req(
    name: str,
    method: str,
    path: str,
    *,
    body: dict[str, Any] | None = None,
    auth_var: str | None = None,
    idem: bool = False,
    idem_var: str | None = None,
    query: list[tuple[str, str]] | None = None,
    description: str = "",
    expect: int | None = None,
    tests: list[str] | None = None,
    prerequest: list[str] | None = None,
) -> dict[str, Any]:
    headers: list[dict[str, str]] = []
    if body is not None:
        headers.append({"key": "Content-Type", "value": "application/json"})
    if auth_var:
        headers.append({"key": "Authorization", "value": f"Bearer {{{{{auth_var}}}}}"})
    if idem_var:
        headers.append({"key": "Idempotency-Key", "value": f"{{{{{idem_var}}}}}"})
    elif idem:
        headers.append({"key": "Idempotency-Key", "value": "{{$guid}}"})

    url_obj: dict[str, Any] = {
        "raw": "{{baseUrl}}" + path + (("?" + "&".join(f"{k}={v}" for k, v in query)) if query else ""),
        "host": ["{{baseUrl}}"],
        "path": path.strip("/").split("/"),
    }
    if query:
        url_obj["query"] = [{"key": k, "value": v} for k, v in query]

    item: dict[str, Any] = {
        "name": name,
        "request": {"method": method, "header": headers, "url": url_obj, "description": description},
    }
    if body is not None:
        item["request"]["body"] = {
            "mode": "raw",
            "raw": json.dumps(body, indent=2),
            "options": {"raw": {"language": "json"}},
        }
    events = []
    if prerequest:
        events.append({"listen": "prerequest", "script": {"type": "text/javascript", "exec": prerequest}})
    t_lines = []
    if expect is not None:
        t_lines.append(f"pm.test('status {expect}', () => pm.response.to.have.status({expect}));")
    t_lines.extend(tests or [])
    if t_lines:
        events.append({"listen": "test", "script": {"type": "text/javascript", "exec": t_lines}})
    if events:
        item["event"] = events
    return item


def build_postman() -> dict[str, Any]:
    return {
        "info": {
            "_postman_id": str(uuid.uuid4()),
            "name": "CardioAssist AI Term 1 — Team Dev CP01 (47/45, sanitized)",
            "description": (
                "Sanitized synthetic collection for the CP01 isolated team-dev runtime. "
                "NO passwords, tokens, or access codes are embedded. Supply {{baseUrl}}, "
                "{{adminEmail}}, and {{adminPassword}} from your private local run "
                "credentials.json at runtime (never commit filled environments). "
                "LOOPBACK GUARD: collection prerequest refuses any {{baseUrl}} other than "
                "http://127.0.0.1:<port> (1..65535, no userinfo/path/query/fragment). "
                "In Postman Settings, disable 'Automatically follow redirects' and system/global proxies. "
                "Legacy routes POST /v1/predictions/cad-tabular and POST /v1/monitoring/observations "
                "are NOT included and do NOT substitute for Term 1 assessment results."
            ),
            "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json",
        },
        "event": [{
            "listen": "prerequest",
            "script": {
                "type": "text/javascript",
                "exec": [
                    "const rawBase = String(pm.variables.replaceIn(pm.collectionVariables.get('baseUrl') || pm.environment.get('baseUrl') || '')).trim();",
                    "const m = /^http:\\/\\/127\\.0\\.0\\.1:([0-9]{1,5})$/.exec(rawBase);",
                    "const port = m ? Number(m[1]) : 0;",
                    "if (!m || port < 1 || port > 65535) {",
                    "  throw new Error('LOOPBACK_GUARD_REFUSED: baseUrl must be strictly http://127.0.0.1:<port> (1..65535) with no userinfo, path, query, or fragment. Got: ' + rawBase);",
                    "}",
                    "if (!pm.collectionVariables.get('runSuffix')) {",
                    "  pm.collectionVariables.set('runSuffix', Math.random().toString(36).slice(2, 10));",
                    "  pm.collectionVariables.set('subjectId', 'DEMO-ID-' + String(Math.floor(10000 + Math.random() * 89999)));",
                    "}",
                ],
            },
        }],
        "item": [
            {"name": "0 · Inventory & Auth Guards", "item": [
                _pm_req("GET /openapi.json (expect 47/45)", "GET", "/openapi.json", expect=200, tests=[
                    "const d = pm.response.json();",
                    "const ops = Object.values(d.paths).reduce((n,i)=>n+Object.keys(i).filter(m=>['get','post','put','patch','delete'].includes(m)).length,0);",
                    "pm.test('exact 47 ops / 45 paths', () => { pm.expect(ops).to.eql(47); pm.expect(Object.keys(d.paths).length).to.eql(45); });",
                ]),
                _pm_req("Anonymous /v1/auth/me (expect 401)", "GET", "/v1/auth/me", expect=401),
            ]},
            {"name": "1 · Admin & Doctor Setup", "item": [
                _pm_req("Admin login", "POST", "/v1/auth/login", body={"email": "{{adminEmail}}", "password": "{{adminPassword}}"}, expect=200, tests=[
                    "pm.collectionVariables.set('adminToken', pm.response.json().session_token);",
                ]),
                _pm_req("Admin /v1/auth/me", "GET", "/v1/auth/me", auth_var="adminToken", expect=200),
                _pm_req("Admin forbidden clinical read", "GET", "/v1/me/health-profile", auth_var="adminToken", expect=403),
                _pm_req("Provision synthetic doctor", "POST", "/v1/admin/doctors", auth_var="adminToken", idem=True, body={
                    "email": "dev.doctor.{{runSuffix}}@cardioassist.local",
                    "display_name": "Dev Doctor {{runSuffix}}",
                    "temp_password_policy": "one_time_secret",
                }, expect=201, tests=[
                    "const b = pm.response.json();",
                    "pm.collectionVariables.set('doctorTempSecret', b.temp_secret);",
                    "pm.collectionVariables.set('doctorEmail', 'dev.doctor.' + pm.collectionVariables.get('runSuffix') + '@cardioassist.local');",
                ]),
                _pm_req("Doctor temp login", "POST", "/v1/auth/login", body={"email": "{{doctorEmail}}", "password": "{{doctorTempSecret}}"}, expect=200, tests=[
                    "pm.collectionVariables.set('doctorTempToken', pm.response.json().session_token);",
                    "pm.collectionVariables.set('doctorPassword', 'TD-Doc-' + pm.collectionVariables.get('runSuffix') + '-synthetic');",
                ]),
                _pm_req("Doctor rotates password", "POST", "/v1/me/password", auth_var="doctorTempToken", body={"current_password": "{{doctorTempSecret}}", "new_password": "{{doctorPassword}}"}, expect=200),
                _pm_req("Doctor login", "POST", "/v1/auth/login", body={"email": "{{doctorEmail}}", "password": "{{doctorPassword}}"}, expect=200, tests=[
                    "pm.collectionVariables.set('doctorToken', pm.response.json().session_token);",
                ]),
                _pm_req("Verified visit (save idempotency key)", "POST", "/v1/doctor/verified-visits", auth_var="doctorToken", idem_var="visitIdemKey", prerequest=[
                    "if (!pm.collectionVariables.get('visitIdemKey')) pm.collectionVariables.set('visitIdemKey', pm.variables.replaceIn('{{$guid}}'));",
                ], body={
                    "visit_ref": "VISIT-{{runSuffix}}",
                    "subject_identifier": "{{subjectId}}",
                    "asserted_visit_at": "2026-11-25T10:00:00Z",
                    "attestation_code": "PRIOR_IN_PERSON_VISIT_DEMO",
                }, expect=201, tests=[
                    "pm.collectionVariables.set('visitId', pm.response.json().visit_id);",
                ]),
                _pm_req("Issue invitation (access_code once)", "POST", "/v1/doctor/verified-visits/{{visitId}}/invitations", auth_var="doctorToken", idem=True, body={"subject_identifier": "{{subjectId}}"}, expect=201, tests=[
                    "pm.collectionVariables.set('accessCode', pm.response.json().access_code);",
                ]),
            ]},
            {"name": "2 · Patient Intake & SAFE_SCOPE Assessment", "item": [
                _pm_req("Register synthetic patient", "POST", "/v1/patients/register", idem=True, prerequest=[
                    "pm.collectionVariables.set('patientEmail', 'dev.patient.' + pm.collectionVariables.get('runSuffix') + '@cardioassist.local');",
                    "pm.collectionVariables.set('patientPassword', 'TD-Pat-' + pm.collectionVariables.get('runSuffix') + '-synthetic');",
                ], body={
                    "access_code": "{{accessCode}}", "identifier": "{{subjectId}}",
                    "email": "{{patientEmail}}", "password": "{{patientPassword}}", "consent_ack": True,
                }, expect=201, tests=[
                    "const b = pm.response.json();",
                    "pm.collectionVariables.set('patientToken', b.session_token);",
                    "pm.collectionVariables.set('assignmentId', b.assignment_id);",
                ]),
                _pm_req("Empty health profile (404)", "GET", "/v1/me/health-profile", auth_var="patientToken", expect=404),
                _pm_req("PATCH manual resting panel", "PATCH", "/v1/me/health-profile", auth_var="patientToken", idem=True, body={
                    "contract_version": "v1", "panel_id": "da_a2_resting_v1", "panel_version": "1.0.0",
                    "inputs": {"age": 58, "sex": 1, "cp": 4, "trestbps": 140, "restecg": 1},
                    "units": {"age": "years", "trestbps": "mmHg"}, "missing_reasons": {},
                }, expect=200, tests=[
                    "pm.collectionVariables.set('healthProfileId', pm.response.json().health_profile_id);",
                ]),
                _pm_req("Submit manual assessment (INFERENCE_UNAVAILABLE)", "POST", "/v1/assessments", auth_var="patientToken", idem=True, body={
                    "contract_version": "v1", "assignment_id": "{{assignmentId}}", "health_profile_id": "{{healthProfileId}}",
                    "panel_id": "da_a2_resting_v1", "panel_version": "1.0.0", "input_mode": "manual",
                    "panel_input": {"inputs": {"age": 58, "sex": 1, "cp": 4, "trestbps": 140, "restecg": 1}, "units": {"age": "years", "trestbps": "mmHg"}, "missing_reasons": {}},
                }, expect=201, tests=[
                    "const b = pm.response.json();",
                    "pm.collectionVariables.set('assessmentId', b.assessment_id);",
                    "pm.expect(b.status).to.eql('INFERENCE_UNAVAILABLE');",
                    "pm.expect(b.reason_code).to.eql('real_ai_not_authorized');",
                ]),
                _pm_req("Patient assessment detail (status-only)", "GET", "/v1/assessments/{{assessmentId}}", auth_var="patientToken", expect=200),
                _pm_req("Patient scientific-read (Arm A STATUS_ONLY)", "GET", "/v1/me/assessments/{{assessmentId}}/scientific-read", auth_var="patientToken", query=[("language", "en")], expect=200, tests=[
                    "pm.expect(pm.response.json().patient_display_state).to.eql('STATUS_ONLY');",
                ]),
                _pm_req("Patient scientific-read ar-EG (Arm A)", "GET", "/v1/me/assessments/{{assessmentId}}/scientific-read", auth_var="patientToken", query=[("language", "ar-EG")], expect=200),
            ]},
            {"name": "3 · Doctor Read, Review Gate & Scientific Read", "item": [
                _pm_req("Doctor patients list", "GET", "/v1/doctor/patients", auth_var="doctorToken", expect=200),
                _pm_req("Doctor assignment assessments", "GET", "/v1/doctor/assignments/{{assignmentId}}/assessments", auth_var="doctorToken", expect=200),
                _pm_req("Doctor scientific-read (no result)", "GET", "/v1/doctor/assessments/{{assessmentId}}/scientific-read", auth_var="doctorToken", query=[("language", "en")], description="Truthful withheld/refusal state without durable verified result."),
                _pm_req("Doctor review refused without result (409)", "POST", "/v1/assessments/{{assessmentId}}/reviews", auth_var="doctorToken", idem=True, body={
                    "contract_version": "v1", "expected_review_state": "NOT_REVIEWED", "expected_review_version": 0,
                    "decision": "ACCEPTED", "reason_code": "REVIEW_COMPLETE", "rationale": "Expected refusal in SAFE_SCOPE.",
                }, expect=409),
                _pm_req("Patient documents list (empty)", "GET", "/v1/me/documents", auth_var="patientToken", expect=200),
                _pm_req("Refresh patient session", "POST", "/v1/auth/refresh", auth_var="patientToken", body={}, expect=200, tests=[
                    "pm.collectionVariables.set('patientToken', pm.response.json().session_token);",
                ]),
                _pm_req("Logout patient session", "POST", "/v1/auth/logout", auth_var="patientToken", body={}, expect=200),
            ]},
        ],
        "variable": [
            {"key": k, "value": ("http://127.0.0.1:8000" if k == "baseUrl" else "")}
            for k in (
                "baseUrl", "adminEmail", "adminPassword", "runSuffix", "subjectId",
                "adminToken", "doctorTempSecret", "doctorTempToken", "doctorEmail",
                "doctorPassword", "doctorToken", "visitIdemKey", "visitId",
                "accessCode", "patientEmail", "patientPassword", "patientToken",
                "assignmentId", "healthProfileId", "assessmentId",
            )
        ],
    }


def main() -> int:
    if not OPENAPI_CURRENT.is_file():
        raise SystemExit(f"{OPENAPI_CURRENT} not found; run export_live_contract.py first.")
    doc = json.loads(OPENAPI_CURRENT.read_text(encoding="utf-8"))
    matrix = build_matrix(doc)
    MATRIX_OUT.write_text(matrix, encoding="utf-8")
    collection = build_postman()
    POSTMAN_OUT.write_text(json.dumps(collection, indent=2) + "\n", encoding="utf-8")
    req_count = sum(len(f["item"]) for f in collection["item"])
    print(f"[artifacts] wrote {MATRIX_OUT.name} (47 ops / 45 paths) and {POSTMAN_OUT.name} ({req_count} requests)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
