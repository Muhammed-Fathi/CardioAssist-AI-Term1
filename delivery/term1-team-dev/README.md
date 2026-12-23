# CardioAssist AI — Term 1 Integration Handoff (CP01)

**Candidate status:** `CP01 TEAM_RUNTIME_CANDIDATE` (Linux live runtime + regression verified; Windows owner-run and Flutter emulator/physical connectivity pending / `UNVERIFIED` in Arena)

This directory is the **isolated developer-runtime and live-contract handoff** for React clinician/admin teammates and Flutter patient teammates integrating **only the already implemented Term 1 prototype**. It does **not** activate AI inference, modify backend/schema/authorization logic, replace the Streamlit reference dashboard, or alter the frozen historical shell delivery.

## Source Lock

| Field | Value |
| --- | --- |
| Remote | `origin` (`https://github.com/Muhammed-Fathi/CardioAssist-AI-Term1.git`) |
| Base (`main`) | `c8bec405b71f1377f7e356def9036d9dcf7e992b` |
| Base tree | `dacebe2d2ade686760beb4b0ab8ec4cfc858673` |
| Candidate branch | `arena/d627c949-cardioassist-ai-term1` (branched from exact base above) |
| Runtime Python | Python `3.11.2` (`.venv-backend-dev` with exact `backend/requirements.txt` pins only; no `numpy`/ML/OCR bundles) |
| Operative Alembic head | `20261202_10` (linear 10-step chain `20261017_01` → `20261202_10`; 36 tables, 42 triggers) |
| Out-of-graph candidate | `backend/migrations/candidates/20261202_11_a3_actual_integration_candidate.py` (`NOT_AUTHORIZED`, never applied) |
| Protected installations | Original CardioAssist-AI & owner F6-08 operational DB, credentials, keys, grants, model bundles, and private Windows config were **never** touched, copied, or queried |

## Frozen vs. Current Contract

- **Frozen historical shell delivery (untouched):** `delivery/term1-shell/` — **45 operations / 43 paths** (`openapi.json` SHA-256 `f4b16e3584c59c946b0b830d72781ab15e07b4e19dd67975f8322a875e418c3c`).
- **Current live contract (this directory):** `openapi.current.json` — **47 operations / 45 paths** (exact set match against FastAPI route table; 0 removed, 2 added scientific-read routes):
  - `GET /v1/doctor/assessments/{assessment_id}/scientific-read`
  - `GET /v1/me/assessments/{assessment_id}/scientific-read`

## Key Artifacts in `delivery/term1-team-dev/`

| File | Purpose |
| --- | --- |
| `QUICKSTART_LINUX.md` | Exact Linux/macOS install, one-command start, stop, smoke, and negative-isolation commands (verified on Linux) |
| `QUICKSTART_WINDOWS.md` | Windows PowerShell wrapper commands without global execution-policy changes (pending owner-run: `UNVERIFIED`) |
| `REACT_TEAM.md` | Clinician/admin integration guide, auth/lifecycle, scientific-read rules, OpenAPI quirks, and explicit out-of-scope list |
| `REACT_DEV_PROXY.vite.config.example.ts` | Same-origin Vite dev proxy template (no backend CORS changes) |
| `FLUTTER_TEAM.md` | Patient integration guide, local/emulator connectivity (`UNVERIFIED`), status-only Arm A default & gated Arm B, document rules |
| `API_ENDPOINT_MATRIX.md` | Generated 47-op / 45-path endpoint matrix with methods, roles, params, headers, media types, and response codes |
| `openapi.current.json` | Live `GET /openapi.json` captured from fresh isolated backend |
| `openapi.current.resolved.json` | Local `$ref`-resolved view of `openapi.current.json` (0 dangling local refs) |
| `POSTMAN_COLLECTION.json` | Sanitized 25-request Postman collection covering auth, admin/doctor setup, intake, SAFE_SCOPE assessment, doctor read/review gate, and scientific-read (Arm A default + doctor no-result) |
| `SYNTHETIC_REQUEST_EXAMPLES.json` | Redacted request/response snapshots captured from the live smoke run |
| `EVIDENCE.md` | Verification summary, hashes, exact pytest counts, negative-isolation matrix, and explicit `LIMIT`/`UNVERIFIED` items |
| `scripts/` | Portable runtime (`team_dev_runtime.py`, `team_dev.sh`, `team_dev.ps1`), contract export/diff, artifact generator, HTTP smoke/restart, negative isolation tests, and review ZIP builder |
| `evidence/` | Machine-readable JSON evidence (`api_inventory_diff.json`, `db_provenance_report.json`, `http_smoke_report.json`, `http_restart_persistence_report.json`, `negative_isolation_report.json`, `secret_scan_report.json`) |
| `SHA256SUMS.txt` | SHA-256 manifest for packaged handoff files and controlled requirements pins |

## Non-Negotiable Safety Boundaries

- **SAFE_SCOPE only:** `a3_activation_state` stays `DISABLED`. Manual assessments return HTTP `201` with `status: "INFERENCE_UNAVAILABLE"`, `reason_code: "real_ai_not_authorized"`, and **0** `inference_result` rows. Legacy routes (`POST /v1/predictions/cad-tabular`, deterministic `MOCK_SYNTHETIC`, and `POST /v1/monitoring/observations`, separate legacy Track-B monitoring write) are **not** substitutes for real assessment results.
- **No OCR worker bundled:** Document upload (`POST /v1/me/documents`) validates against a server-owned SHA-256 synthetic fixture allowlist before calling the loopback OCR worker; unlisted PDFs return `422 invalid_document_content`, and allowlisted synthetic files (e.g., `resting_text.pdf`) return `503 worker_unavailable` when no worker is running.
- **Loopback-only binding:** Runtime refuses non-`127.0.0.1` hosts, rejects inherited `CARDIOASSIST_*` env vars, refuses repo-internal/shared/existing/symlink paths, generates fresh local secrets (`0700`/`0600` POSIX; NTFS DACL on Windows), and stops only the PID it created.
- **Streamlit dashboard unchanged:** `delivery/term1-dashboard/` remains the bilingual Term 1 reference UI.
