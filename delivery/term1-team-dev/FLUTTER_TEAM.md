# Flutter Team Integration Guide (Patient App — Term 1 SAFE_SCOPE)

This guide covers **only the already implemented Term 1 patient contract** (`openapi.current.json`, **47 ops / 45 paths**). Do not invent endpoints, mock clinical scores, or bypass status-only rules.

## 1. Local / Emulator Connectivity (`UNVERIFIED` in Arena)

> **Qualification status:** Android emulator, iOS simulator, and physical-device connectivity were **not** executed inside this Linux Arena sandbox. Mark network reachability `UNVERIFIED` until tested locally.

The SAFE_SCOPE backend binds **only to `127.0.0.1:<port>`** on your dev machine. Do **not** bind `0.0.0.0` or add broad firewall rules:

- **Flutter desktop / web (same host):** `http://127.0.0.1:<port>` (inject via `--dart-define=CAI_API_BASE_URL=http://127.0.0.1:<port>`).
- **Android emulator:** use `adb reverse tcp:<port> tcp:<port>` so the emulator reaches `http://127.0.0.1:<port>` on the host while keeping the backend strictly on loopback. Enable cleartext HTTP **only in debug** (`android/app/src/debug/AndroidManifest.xml` or debug `network_security_config.xml` limited to `127.0.0.1`) — never in release builds.
- **iOS simulator:** shares the host loopback (`http://127.0.0.1:<port>`). Restrict ATS local-networking exceptions to **debug builds only**.
- **Physical device:** prefer USB `adb reverse` (Android) or local debug tunneling; do not expose the dev backend on LAN/public Wi-Fi.

## 2. Registration, Auth & Profile

1. **Registration (`POST /v1/patients/register`):**
   - Requires exact matching `access_code` (from doctor invitation), `identifier`, `email`, `password`, and `consent_ack: true`.
   - Returns `session_token`, `assignment_id`, `patient_id`, `subject_label`. Consumed/replayed invitations fail closed.
2. **Auth:**
   - Send `Authorization: Bearer <session_token>` on all `/v1/me/...` and `/v1/assessments/...` routes.
   - Support `POST /v1/auth/login`, `GET /v1/auth/me`, `POST /v1/auth/refresh`, `POST /v1/auth/logout`, and `POST /v1/auth/password/change`.
   - Remember `GET /docs` and `GET /redoc` are intentionally disabled; use `openapi.current.json` and `API_ENDPOINT_MATRIX.md`.
3. **Health profile (`GET` / `PATCH /v1/me/health-profile`):**
   - Initial empty profile returns **`404 health_profile_not_found`** — treat as an empty-state onboarding screen, not a crash.
   - Supported manual input panel tested live: `panel_id: "da_a2_resting_v1"`, `panel_version: "1.0.0"`, `inputs: { age, sex, cp, trestbps, restecg }`, `units`, `missing_reasons`.

## 3. Assessments & SAFE_SCOPE Status-Only Presentation

- **Create assessment (`POST /v1/assessments`):**
  - Pass `assignment_id`, `health_profile_id`, `panel_id`, `panel_version`, `input_mode: "manual"`, and `panel_input`.
  - Under SAFE_SCOPE, backend persists the assessment and returns **HTTP `201`** with `status: "INFERENCE_UNAVAILABLE"`, `reason_code: "real_ai_not_authorized"`, `review_state: "NOT_REVIEWED"`. Render this truthfully — **never** show a fabricated risk score or call legacy `POST /v1/predictions/cad-tabular` or `POST /v1/monitoring/observations`.
- **Detail & history:**
  - `GET /v1/assessments/{assessment_id}` → patient-scoped view (`research_output: null`).
  - `GET /v1/me/assessments` (or history route per `API_ENDPOINT_MATRIX.md`) → persisted list across restarts.
- **Patient scientific-read route (new vs. frozen 45-op shell):**
  - `GET /v1/me/assessments/{assessment_id}/scientific-read` (optional `?language=en` or `?language=ar-EG`, supports RTL via returned `direction: "rtl"` for `ar-EG`).
  - **OpenAPI quirk:** The served OpenAPI `200` schema references `term1_error.schema.json` as a placeholder. Treat the real body as the **two-arm IBEE union**:
    - **Arm A default (current SAFE_SCOPE):** `schema_version: "cardioassist.term1.explanation_presentation/v1"`, `patient_display_state: "STATUS_ONLY"`, `presentation_status: "PATIENT_DISPLAY_UNAUTHORIZED"`, `feature_explanations: []`, `overall_explanation: null`, `scientific: null`, `result_binding: null`, plus bilingual `notices[]`, `content_review_notice`, and `fixture_notice`.
    - **Arm B (`cardioassist.term1.explanation_patient_b/v2`):** **Gated / NOT active** in Term 1 SAFE_SCOPE. Do not enable Arm B UI assumptions or patient score overrides.

## 4. Documents & Conditional OCR

- `POST /v1/me/documents` enforces a **server-owned SHA-256 synthetic fixture allowlist** before calling the OCR worker:
  - Arbitrary/unlisted PDFs or images fail closed with **`422 invalid_document_content`**.
  - Allowlisted synthetic fixtures (e.g., `resting_text.pdf`) pass admission and return **`503 worker_unavailable`** when no isolated OCR worker is running.
- Render both states gracefully as unavailable/conditional features; never fake OCR extraction results.

## 5. Messages & Notifications

- Use the exact read/list routes listed in `API_ENDPOINT_MATRIX.md` (polling/pull-to-refresh only — no realtime WebSocket/push).

## 6. Strictly Out of Scope (Do Not Build)

- Patient risk-score display/override, Arm B activation, or real AI claims
- Legacy routes `POST /v1/predictions/cad-tabular` (`MOCK_SYNTHETIC`) or `POST /v1/monitoring/observations` as assessment results
- Future appointments, medications, clinical alerts, wearable/device integrations
- Realtime chat, push notifications, account deletion, or new backend endpoints
