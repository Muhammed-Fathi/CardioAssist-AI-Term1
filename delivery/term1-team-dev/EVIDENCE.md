# CP01 Verification Evidence — `delivery/term1-team-dev`

**Evaluation status:** `CP01 TEAM_RUNTIME_CANDIDATE`  
**Platform executed:** Linux (Python `3.11.2`, isolated `.venv-backend-dev` with `backend/requirements.txt` only — no `numpy`/ML/OCR installed)  
**Executed date (UTC):** `2026-12-23`

> **Truthfulness note:** `LIMIT` / `SKIP` / `UNVERIFIED` items are **never** counted as `PASS`. See Section 6 for pending Windows, Flutter, OCR worker, and real-AI qualifications.

## 1. Source Lock & Integrity

- Remote: `origin` (`https://github.com/Muhammed-Fathi/CardioAssist-AI-Term1.git`)
- Base (`main`): `c8bec405b71f1377f7e356def9036d9dcf7e992b`
- Base tree: `dacebe2d2ade686760beb4b0ab8ec4cfc858673`
- Working branch: `arena/d627c949-cardioassist-ai-term1` (active branch from exact base above)
- Backend / schema / authorization / AI / Streamlit / frozen `delivery/term1-shell/` changes: **NONE** (all CP01 additions live strictly inside `delivery/term1-team-dev/`).
- Protected installations: original CardioAssist-AI & owner F6-08 operational DB/keys/credentials/model bundle were never touched, copied, queried, or read.

## 2. Live OpenAPI Contract & Artifact Hashes

Source: `evidence/api_inventory_diff.json` — **`PASS`** (`exact_set_match_with_app_route_table: true`, `dangling_local_refs_in_resolved: []`, `removed_operations_vs_historical_shell: []`).

- Current live contract: **47 operations / 45 paths**
- Frozen historical shell contract: **45 operations / 43 paths** (untouched)
- Added operations (exact 2):
  - `GET /v1/doctor/assessments/{assessment_id}/scientific-read` (`get_v1_doctor_assessments_assessment_id_scientific-read`)
  - `GET /v1/me/assessments/{assessment_id}/scientific-read` (`get_v1_me_assessments_assessment_id_scientific-read`)

| Artifact | SHA-256 |
| --- | --- |
| Live `GET /openapi.json` wire bytes | `4081f63a87143090b2dccfbb0163a74cd457c518296d2b3a93cec781b6ee8f93` |
| `openapi.current.json` | `a717ff68c545ffeafef7ff8918c0d1fb1c9e6957717f131d3060960ab5a0481d` |
| `openapi.current.resolved.json` | `71a9e5a2d1c3bec75341a390e0a68c24749217a4ba0604e9bdbbd708142c39de` |
| Frozen `delivery/term1-shell/openapi.json` | `f4b16e3584c59c946b0b830d72781ab15e07b4e19dd67975f8322a875e418c3c` |
| `API_ENDPOINT_MATRIX.md` (CP01-R1 regenerated) | `a22862917e45eb1ca99074bb0c2bf9998d948c4d60b94caf307ef59f8b45b7ee` |
| `POSTMAN_COLLECTION.json` (25 requests, CP01-R1 loopback guard) | `92bda2f18098ad82e5404640c2a9df4f4974062ab80b7f62880c93d8adaafd40` |
| `SYNTHETIC_REQUEST_EXAMPLES.json` (preserved CP01 snapshot) | `6eb62aa7e0140e1c44e8408105f95344d3a553f863f191f09b643df1c486257a` |

Documented served OpenAPI quirks (backend untouched; original CP01 `evidence/api_inventory_diff.json` preserved byte-for-byte):
1. `GET /v1/me/assessments/{assessment_id}/scientific-read` declares `term1_error.schema.json` placeholder for `200`; live body is the two-arm IBEE union (Arm A default `STATUS_ONLY`).
2. `GET /v1/doctor/assessments/{assessment_id}/scientific-read` omits `Authorization` header and optional `language` (`en | ar-EG`) query param in OpenAPI despite enforcing/reading them at runtime.
3. Several `integrate_c3_candidate` routes omit `Authorization` in OpenAPI; every `/v1` route except `POST /v1/auth/login`, `POST /v1/patients/register`, `POST /v1/predictions/cad-tabular`, and `POST /v1/monitoring/observations` requires Bearer auth.

## 3. Isolated Runtime, HTTP Smoke, Persistence & DB Provenance

Executed on a fresh disposable run root (`run_id: 20261223T104143Z-f672e817`, deleted after verification) using `.venv-backend-dev` (exact `backend/requirements.txt` pins: `fastapi==0.135.4`, `uvicorn==0.54.0`, `SQLAlchemy==2.0.55`, `alembic==1.20.0`, `pydantic==2.14.1`, `starlette==1.3.1`; no `numpy`):

| Check Suite | Evidence File | Result |
| --- | --- | --- |
| Live HTTP smoke & regression (`--phase full`) | `evidence/http_smoke_report.json` | **65 PASS / 0 FAIL** |
| Restart persistence (`stop` → `start` same run → `--phase post-restart`) | `evidence/http_restart_persistence_report.json` | **6 PASS / 0 FAIL** |
| Isolation verification (`verify-isolation`) | runtime check | **PASS** (`run_root_outside_repo`, `no_reparse_ancestors`, `not_shared_demo_docs`, `private_permissions_verified` all `true`) |
| DB provenance check | `evidence/db_provenance_report.json` | **PASS** (Alembic head `["20261202_10"]`, `integrity_check: "ok"`, `foreign_key_violations: 0`, `table_count: 36`, `trigger_count: 42`, `barrier_trigger_present: true`, `a3_activation_state.state: "DISABLED"`, `inference_result_rows: 0`, `assessment_rows: 1`, `user_account_rows: 4`, `workflow_audit_event: 24`) |
| Negative isolation suite | `evidence/negative_isolation_report.json` | **12 PASS / 0 FAIL** |

Note on table count: A fresh DB migrated through the linear 10-step operative graph (`20261017_01` → `20261202_10`) contains **36 tables / 42 triggers**. The 40 tables cited in `docs/term1-final-release/README.md` reflect the owner's F6-08 operational database (36 + 4 tables from the out-of-graph `20261202_11` candidate, which is `NOT_AUTHORIZED` and not applied here).

Key runtime behaviors verified live:
- Anonymous `/v1/auth/me` refused (`401 authentication_required`).
- Admin login, doctor provisioning + `409 secret_not_redisclosable` on idempotency replay, forced temp-password rotation.
- Doctor verified visit + single-use invitation + exact matching patient registration + consumed replay refusal + cross-account/role authorization refusals.
- Patient empty profile (`404 health_profile_not_found`), supported manual profile patch (`da_a2_resting_v1`), assessment create (`201 INFERENCE_UNAVAILABLE`, `reason_code: "real_ai_not_authorized"`, `0` result rows).
- Doctor review refusal with no durable result (`409 review_transition_conflict`), empty review queue (`count=0`) vs. history (`count=1`) and detail (`INFERENCE_UNAVAILABLE`).
- Patient scientific-read Arm A default (`STATUS_ONLY`, `PATIENT_DISPLAY_UNAUTHORIZED`, `scientific: null`) + `ar-EG` RTL support; doctor scientific-read (`WITHHELD_NO_RESULT`, `research_output: null`, `explanations: null`).
- Document upload fails closed: unlisted PDF → `422 invalid_document_content`; allowlisted synthetic `resting_text.pdf` → `503 worker_unavailable`.
- Zero secret leaks in backend log; negative suite confirmed rejection of foreign `CARDIOASSIST_DATABASE_URL`, inherited AI worker env var (without value leak), existing run/doc roots, shared `cardioassist-demo-docs`, repo-internal run/doc roots, symlink root & symlink ancestor, non-loopback bind host, occupied port (listener left alive), and unrelated PID stop (PID left alive).

## 4. Existing Repository Pytest Suites (Separate Temp Dev Venv)

Installed `backend/requirements-dev.txt` into a disposable `/tmp/cai-pytest-venv` (subsequently deleted; `.venv-backend-dev` kept pure runtime). `pip check`: `No broken requirements found.`

| # | Command (with `PY=/tmp/cai-pytest-venv/bin/python`) | Passed | Skipped | Failed | Exit | Duration |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 1 | `$PY -m pytest tests/contracts -q` | 306 | 0 | 0 | 0 | 0.86s |
| 2 | `$PY -m pytest tests/backend/test_openapi_http.py tests/backend/test_security_http.py tests/backend/test_validation_http.py tests/backend/test_behavior_http.py tests/backend/test_persistence.py tests/backend/test_fixtures_http.py tests/backend/test_optional_null_http.py -q` | 332 | 0 | 0 | 0 | 104.31s |
| 3 | `$PY -m pytest tests/backend/c3/test_d5_d_api_inventory.py tests/backend/c3/test_d5_d_patient_scientific_read.py tests/backend/c3/test_d5_a_scientific_read.py tests/backend/c3/test_d5_a_r1_read_boundary.py tests/backend/c3/test_authorization.py tests/backend/c3/test_workflow.py tests/backend/c3/test_orm_migration_parity.py tests/backend/c3/test_startup_trigger_inventory.py -q` | 136 | 3 | 0 | 0 | 58.84s |
| 4 | `$PY -m pytest tests/backend/c1/test_c1_contracts.py tests/backend/c1/test_c1_auth_sessions.py tests/backend/c1/test_c1_crypto_and_password.py tests/backend/c1/test_c1_migrations.py -q` | 135 | 0 | 0 | 0 | 38.87s |
| 5 | `$PY -m pytest tests/backend/c2/test_c2_contracts.py tests/backend/c2/test_c2_scope_boundary.py tests/backend/c2/test_c2_admission_security.py tests/backend/c2/test_a1_disabled_api.py tests/backend/c2/test_c2_immutability_triggers.py -q` | 35 | 0 | 0 | 0 | 32.42s |
| **Total** | | **944** | **3** | **0** | **0** | **235.30s** |

Exact reasons for the 3 skipped tests in Suite #3 (not counted as PASS):
1. `tests/backend/c3/test_d5_a_scientific_read.py:167` — fabricated C3 seed is not activation-gated; real result path is exercised by the two-process D4-R4 harness.
2. `tests/backend/c3/test_orm_migration_parity.py:198` — standalone unjoined-tree assertion moot in the joined tree where the shared `Assessment` mapping declares the C3 pointer.
3. `tests/backend/c3/test_orm_migration_parity.py:266` — same joined-tree condition (`_shared_mapping_has_pointer()` is true).

Non-fatal warnings observed: SQLAlchemy `SAWarning` on mutually dependent FK cycle (`assessment`, `assessment_review`) during metadata sort/check, and `PytestUnknownMarkWarning: no_running_revision_pin` in `test_d5_a_r1_read_boundary.py`.

## 5. Secret Scan & Review ZIP

Prior CP01 report is preserved byte-for-byte in `evidence/secret_scan_report.json`. CP01-R1 regenerated report is written to `evidence/cp01_r1/secret_scan_report.json` alongside updated `SHA256SUMS.txt` and `CAI_CP01_Term1_Team_Dev_Review.zip` via `scripts/build_review_zip.py`. No virtualenvs, DBs, `.env`, credential JSON files, `smoke_restart_state.json`, model files, document stores, raw logs, tokens, or secrets are packaged.

## 6. Pending Qualifications (`LIMIT` / `UNVERIFIED` — Not PASS)

| Item | Status | Notes |
| --- | --- | --- |
| Windows PowerShell wrapper & NTFS SID DACL execution | `UNVERIFIED` | Arena sandbox is Linux only; pending owner-run via `QUICKSTART_WINDOWS.md` |
| Flutter Android emulator / iOS simulator / physical device connectivity | `UNVERIFIED` | No emulator/device available in Arena; debug-only loopback config documented in `FLUTTER_TEAM.md` |
| Live OCR worker runtime & extraction | `LIMIT` | Not bundled under pure `backend/requirements.txt` SAFE_SCOPE runtime; endpoints fail closed (`422`/`503`) |
| Real AI inference / model activation / Arm B patient display | `LIMIT` | `NOT_AUTHORIZED` in Term 1 (`a3_activation_state=DISABLED`, `0` result rows) |
| Legacy `POST /v1/predictions/cad-tabular` & `POST /v1/monitoring/observations` | `LIMIT` | Legacy routes (`MOCK_SYNTHETIC` CAD & separate Track-B monitoring write); neither substitutes for real Term 1 assessment results |

## 7. CP01-R1 Bounded Central Review Corrections (`2026-12-23`)

**Parent CP01 commit:** `781eadeb077aea25226dbb3560e366092c2ea076` (tree `08e0a1432420e8910caea7a7bad51c5c66e68db3`)  
**Scope:** Strictly `delivery/term1-team-dev/` only. Zero backend, AI, DB schema, auth, Streamlit, or frozen `delivery/term1-shell/` changes.

### Inherited vs. Newly Executed Evidence

- **Preserved byte-for-byte (inherited from CP01):** `evidence/api_inventory_diff.json`, `evidence/db_provenance_report.json`, `evidence/http_smoke_report.json`, `evidence/http_restart_persistence_report.json`, `evidence/negative_isolation_report.json`, `evidence/secret_scan_report.json`, `SYNTHETIC_REQUEST_EXAMPLES.json`, and repository pytest results (**944 passed, 3 skipped, 0 failed** — not rerun in CP01-R1 because zero backend/schema/auth/test files changed).
- **Newly executed in CP01-R1 (`evidence/cp01_r1/`):**

| Check Suite | Evidence File | Result |
| --- | --- | --- |
| Live HTTP smoke (`--phase full`, default run-root output, NO `--report-dir`) | `evidence/cp01_r1/http_smoke_report.json` | **65 PASS / 0 FAIL** |
| Restart persistence (`stop` → `start` → `--phase post-restart`, default run-root output) | `evidence/cp01_r1/http_restart_persistence_report.json` | **6 PASS / 0 FAIL** |
| DB provenance check | `evidence/cp01_r1/db_provenance_report.json` | **PASS** (head `20261202_10`, 36 tables, 42 triggers, `DISABLED`, `0` result rows) |
| Isolation verification (`verify-isolation` incl. manifest & `runtime.env`) | `evidence/cp01_r1/verify_isolation_report.json` | **PASS** (`manifest_paths_canonical: true`, `runtime_env_validated: true`) |
| Negative isolation & CP01-R1 guard suite (12 inherited + 15 new) | `evidence/cp01_r1/negative_isolation_report.json` | **27 PASS / 0 FAIL** |
| Ordinary teammate Git-cleanliness & OpenAPI wire-hash proof | `evidence/cp01_r1/git_clean_proof.json` | **PASS** (`tracked_evidence_before_equals_after: true`, `restart_state_mode_posix: "0o600"`, live OpenAPI wire SHA-256 matches CP01 `4081f63a...`) |
| CP01-R1 secret scan | `evidence/cp01_r1/secret_scan_report.json` | Generated with updated review ZIP (see PR/summary) |

### Summary of CP01-R1 Fixes

1. **Loopback-only HTTP client, active-run identity, no proxy/redirects, Postman guard:** `http_smoke_and_regression.py` validates `--base-url` is strictly `http://127.0.0.1:<port>` matching active `backend.pid.json` (`run_id`, `base_url`, `port`, alive & owned), disables proxies (`ProxyHandler({})`), and refuses all HTTP redirects (`_NoRedirectHandler`). `team_dev_runtime.py:_fetch_openapi` and `export_live_contract.py` share the same no-proxy/no-redirect loopback policy. `POSTMAN_COLLECTION.json` enforces a collection-level `prerequest` JS loopback guard (verified `9/9` in Node `v22.22.3`).
2. **Teammate reports & restart state kept outside Git:** Default outputs of `http_smoke_and_regression.py` moved to `<run_root>/smoke_reports/` (`0700` private dir outside repo). Default output of `negative_isolation_tests.py` moved to temp file outside repo. Credential-bearing `smoke_restart_state.json` is written atomically at mode `0600` (via `write_new_private_file` + `os.replace`, zero `chmod` race), validated for `run_id` & private ACL before read, and added to `build_review_zip.py` `FORBIDDEN_NAMES`.
3. **Manifest/`runtime.env` path validation & PID ownership hardening:** `_load_manifest()` binds `schema`, `run_id`, `bind_host_policy`, `db_path`, `db_url`, `env_file`, `credentials_file`, `log_file`, `pid_file` canonically inside `run_root`, and checks `doc_root` and `ocr_worker_placeholder_url`. `_validate_runtime_env_file()` rejects symlinks, non-private ACLs, duplicate/malformed/disallowed keys, activation vars, mismatched DB/doc paths, and non-loopback OCR URLs. `_verify_pid_ownership()` enforces exact argv tokens (no `--port 801` vs `8011` prefix spoof), `cwd == REPO_ROOT`, `run_id`, and process start token (`linux-starttime` / Windows `FILETIME`), re-verified before both `SIGTERM` and `SIGKILL`.
4. **Legacy endpoint docs corrected:** All current docs/scripts/matrix accurately name `POST /v1/predictions/cad-tabular` (`MOCK_SYNTHETIC`) and `POST /v1/monitoring/observations` (separate legacy Track-B monitoring write) instead of nonexistent `track-a/cad-predict` / `track-b/cad-predict` paths. Original CP01 `evidence/*.json` files remain preserved byte-for-byte.
