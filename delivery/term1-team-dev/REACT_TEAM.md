# React Team Integration Guide (Clinician & Admin — Term 1 SAFE_SCOPE)

This guide covers **only the already implemented Term 1 backend contract** (`openapi.current.json`, **47 ops / 45 paths**). Do not invent endpoints or expose unauthorized clinical/AI claims. The Streamlit reference dashboard (`delivery/term1-dashboard/`) stays unchanged.

## 1. Local Connection (No Backend CORS Changes)

The FastAPI backend intentionally disables CORS, `/docs`, and `/redoc`, and binds **only to `127.0.0.1`**. Copy the `server` block from `REACT_DEV_PROXY.vite.config.example.ts` into your Vite config and call **relative** `/v1/...` paths from browser code.

## 2. Authentication & Session Rules

- `POST /v1/auth/login` with `{ email, password }` → returns `session_token`, `user_id`, `role`, `expires_at`, `password_change_required`.
- Pass `Authorization: Bearer <session_token>` on **all** `/v1` routes except `POST /v1/auth/login`, `POST /v1/patients/register`, `POST /v1/predictions/cad-tabular`, and `POST /v1/monitoring/observations`.
- **No cookie sessions** are used; store the bearer token in memory (or session-scoped client state), never log it, and clear it on logout (`POST /v1/auth/logout`).
- **One-time temp password rotation:** Newly provisioned doctors (`POST /v1/admin/doctors`) receive a one-time `temp_secret` and `password_change_required: true`. Force immediate password change via `POST /v1/auth/password/change` before accessing clinical workflows. Replaying `POST /v1/admin/doctors` with the same `Idempotency-Key` returns **`409 secret_not_redisclosable`** by design — handle gracefully without retrying infinitely.
- Session management: `GET /v1/auth/me`, `POST /v1/auth/refresh`, `POST /v1/auth/logout`.

## 3. Admin Scope (Zero Clinical Data)

- Implemented admin actions: provision synthetic doctor (`POST /v1/admin/doctors`), list/inspect/manage doctor accounts per `API_ENDPOINT_MATRIX.md`.
- Admins **cannot** read patient profiles, assessments, documents, messages, or scientific-read payloads — treat `403` responses as expected authorization boundaries.
- Do not build admin clinical dashboards, model activation toggles, or patient account-deletion UI.

## 4. Clinician (Doctor) Core Flow

1. **Onboarding patients:**
   - Record prior verified visit (`POST /v1/doctor/visits`).
   - Issue single-use invitation (`POST /v1/doctor/invitations`) — `access_code` is returned once only.
2. **Assigned patients & history:**
   - `GET /v1/doctor/patients` → returns `items[]` with `assignment_id`, `patient_label`, `active`.
   - `GET /v1/doctor/assignments/{assignment_id}/history` → includes `INFERENCE_UNAVAILABLE` assessments (live smoke: `count=1`).
   - `GET /v1/doctor/assignments/{assignment_id}/assessments` → eligible-for-review queue (**returns `count=0` when no durable `inference_result` row exists** — do not confuse an empty review queue with missing history!).
   - `GET /v1/assessments/{assessment_id}` → full doctor-scoped detail (`inputs`, `units`, `missing_reasons`, `attached_documents`, `status`, `reason_code`, `review_state`, `research_output`).
3. **Review gate (SAFE_SCOPE):**
   - Attempting a review transition when no durable result exists returns **`409 review_transition_conflict`**. Surface a clear "No result available to review (SAFE_SCOPE)" state; never fabricate scores or auto-approve.
4. **Doctor scientific-read route (new vs. frozen 45-op shell):**
   - `GET /v1/doctor/assessments/{assessment_id}/scientific-read` (optional query param `?language=en` or `?language=ar-EG`).
   - Under SAFE_SCOPE (`0` result rows), returns HTTP `200` with `scientific_presentation: "WITHHELD_NO_RESULT"`, `presentation_evidence_class: "STATUS_ONLY"`, `research_output: null`, `explanations: null`.
5. **Other implemented doctor routes:** Refer to `API_ENDPOINT_MATRIX.md` for messaging, notifications, and document read/status endpoints.

## 5. Known Served OpenAPI Quirks (Backend Untouched)

- `GET /v1/doctor/assessments/{assessment_id}/scientific-read` omits the `Authorization` header and optional `language` (`en | ar-EG`) query param in the served OpenAPI JSON even though the live handler enforces Bearer auth and reads `request.query_params.get("language")`.
- Several routes mounted via `integrate_c3_candidate` omit `Authorization` in OpenAPI; always send Bearer auth.
- `GET /v1/me/assessments/{assessment_id}/scientific-read` is a **patient** route (doctors must use `/v1/doctor/...`).

## 6. Strictly Out of Scope (Do Not Build)

- Real AI inference / model activation / Arm B patient-display toggles
- Treating legacy routes `POST /v1/predictions/cad-tabular` (`MOCK_SYNTHETIC`) or `POST /v1/monitoring/observations` (separate legacy Track-B monitoring write) as real assessment results
- Future appointments, medications, clinical alerts, real medical device streams
- Realtime WebSocket chat, push notifications, account deletion
- Any new backend endpoints or schema changes
