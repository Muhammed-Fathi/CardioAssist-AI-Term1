# API Documentation — served operation inventory

Backend `4e48a92e402982f4337ccb7ef3a8b816851d93f3`. Live OpenAPI inventory collected 8 December 2026: **47 operations / 45 paths**.

Base URL for local demo: `http://127.0.0.1:8000`. Live specification: `/openapi.json`. The collected evidence includes method, path, summary, tags, operation ID and response codes, not request/response schemas or security schemes. Use the live specification for exact bodies and authentication; do not infer undocumented parameters. A listed route is not evidence that every branch of it has been exercised.

The status-only assessment description documents SAFE_SCOPE. It does not contradict prior bounded real-model executions under separately granted authorization.

## term1-c1

| Method | Path | Summary | Documented responses |
|---|---|---|---|
| PATCH | `/v1/admin/accounts/{user_id}/status` | Patch account status; last-administrator protection applies. | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| POST | `/v1/admin/doctors` | Provision a doctor account; issues a one-time temp_secret. | 201, 400, 401, 403, 409, 422, 500, 503 |
| POST | `/v1/auth/login` | Authenticate with email and password; issue a one-time session token. | 200, 400, 401, 422, 429, 409, 500, 503 |
| POST | `/v1/auth/logout` | Revoke the presented session; empty or absent body accepted. | 200, 400, 401, 500, 503 |
| GET | `/v1/auth/me` | Return the caller's profile; never a token, verifier or hash. | 200, 401, 500, 503 |
| POST | `/v1/auth/refresh` | Rotate the current session atomically: revoke the presented session and return exactly one new session. | 200, 400, 401, 403, 500, 503 |
| POST | `/v1/doctor/assignments/{assignment_id}/revoke` | Doctor revokes an assignment it owns; affects only that doctor-patient pair. | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/doctor/invitations/{invitation_id}` | Retrieve an invitation; owner doctor only. | 200, 401, 403, 404, 500, 503 |
| POST | `/v1/doctor/invitations/{invitation_id}/revoke` | Revoke an invitation owned by the calling doctor. | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| POST | `/v1/doctor/verified-visits` | Create a verified visit for the doctor's own patient. | 201, 400, 401, 403, 409, 422, 500, 503 |
| GET | `/v1/doctor/verified-visits/{visit_id}` | Retrieve a verified visit; owner doctor only. | 200, 401, 403, 404, 500, 503 |
| POST | `/v1/doctor/verified-visits/{visit_id}/invitations` | Issue an invitation (access_code emitted once). One live invitation per visit. | 201, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/me/assignments` | List the caller's own active assignments (PATIENT only). | 200, 401, 403, 500, 503 |
| POST | `/v1/me/assignments/{assignment_id}/revoke` | Patient revokes a single assignment it owns. | 200, 400, 401, 403, 404, 409, 422, 429, 500, 503 |
| POST | `/v1/me/consent/synthetic-demo/revoke` | Withdraw the patient-wide synthetic-demo consent (checked again at inference completion). | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| POST | `/v1/me/password` | Change password; revoke every other session of the account. | 200, 400, 401, 403, 422, 429, 500, 503 |
| GET | `/v1/me/sessions` | Return only the caller's own sessions. | 200, 401, 403, 500, 503 |
| DELETE | `/v1/me/sessions/{session_id}` | Revoke one own session; cross-account session id → 404 not_found (identical to nonexistent id). | 200, 401, 403, 404, 500, 503 |
| POST | `/v1/patients/link` | Attach an existing patient to the inviting doctor; creates one ACTIVE assignment. | 200, 400, 401, 403, 409, 422, 429, 500, 503 |
| POST | `/v1/patients/register` | Anonymous atomic patient registration against a live invitation. | 201, 400, 401, 403, 409, 422, 429, 500, 503 |

## term1-c2

| Method | Path | Summary | Documented responses |
|---|---|---|---|
| POST | `/v1/assessments` | Submit an immutable assessment snapshot; SAFE_SCOPE always terminates INFERENCE_UNAVAILABLE (real_ai_not_authorized) with a status-only 201 and zero result rows. | 201, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/assessments/{assessment_id}` | Role-projected assessment detail: patient is status-only pre-B; assigned active doctor sees status plus snapshot (never scores pre-A3). | 200, 401, 403, 404, 409, 500, 503 |
| GET | `/v1/me/assessments` | Cursor-paginated status-only list of the caller's own assessments (never scores or explanations). | 200, 400, 401, 403, 409, 500, 503 |
| GET | `/v1/me/assessments/{assessment_id}/scientific-read` | The owning patient's scientific read. A documented two-arm union: Arm A is IBEE's existing status-only patient presentation and is served by default; Arm B is the IBEE R2 patient_b.schema.json scientific research presentation and requires a separately granted, exact-bound Patient Display B scope plus verified durable D4 evidence for this exact result. No request input can move a caller to Arm B. | 200, 401, 403, 404, 500, 422 |
| GET | `/v1/me/documents` | List the caller's stored documents (cursor pagination). | 200, 400, 401, 403, 409, 422, 500, 503 |
| POST | `/v1/me/documents` | Upload a fabricated demo document; durable PENDING_SCAN quota reservation, bounded isolated-worker validation, atomic STORED promotion. | 201, 400, 401, 403, 409, 413, 415, 422, 500, 503 |
| GET | `/v1/me/documents/{document_id}` | Read one owned document's metadata. | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| POST | `/v1/me/documents/{document_id}/confirm` | Explicit patient confirmation (with optional edits) of one extraction version. Patient confirmation is NOT clinician verification and NOT assessment submission. | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/me/documents/{document_id}/content` | Download the verified document bytes. The complete bounded buffer is SHA-256 verified BEFORE any HTTP status/headers/body are sent. | 200, 404, 409, 401, 403, 500 |
| POST | `/v1/me/documents/{document_id}/extract` | Run genuine local extraction (PDF text / raster OCR) into a new immutable extraction version. Never dispatches inference. | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/me/documents/{document_id}/extraction` | Read the latest extraction version for an owned document. | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/me/health-profile` | Read the caller's current active immutable health_profile version (self-read allowed after consent withdrawal; ADMIN forbidden). | 200, 401, 403, 404, 409, 500, 503 |
| PATCH | `/v1/me/health-profile` | Manual-only merge into the active profile version; supersedes the old row and inserts the next immutable version (never triggers inference). | 200, 400, 401, 403, 409, 422, 500, 503 |

## term1-c3-candidate

| Method | Path | Summary | Documented responses |
|---|---|---|---|
| POST | `/v1/assessments/{assessment_id}/follow-up` | Create one educational doctor-authored follow-up | 201, 400, 401, 403, 404, 409, 422, 500, 503 |
| POST | `/v1/assessments/{assessment_id}/reviews` | Record one authorized assessment review | 201, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/doctor/assessments/{assessment_id}/scientific-read` | Authorized doctor scientific read with bilingual explanations | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/doctor/assignments/{assignment_id}/assessments` | List eligible assessments for review | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| POST | `/v1/doctor/assignments/{assignment_id}/assessments/{assessment_id}/documents/{document_id}/acknowledge` | Acknowledge an exactly bound document | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/doctor/assignments/{assignment_id}/documents/{document_id}/content` | Download an authorized bound document | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/doctor/assignments/{assignment_id}/history` | Read history for one active assignment | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/doctor/patients` | List active assigned patients | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/me/history` | Read patient-owned longitudinal history | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/me/messages` | List the patient's own messages | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| GET | `/v1/me/notifications` | List the patient's own notifications | 200, 400, 401, 403, 404, 409, 422, 500, 503 |
| POST | `/v1/me/notifications/{notification_id}/read` | Mark an owned notification read with version CAS | 200, 400, 401, 403, 404, 409, 422, 500, 503 |

## track-a

| Method | Path | Summary | Documented responses |
|---|---|---|---|
| POST | `/v1/predictions/cad-tabular` | Cross-sectional CAD classification with a per-prediction explanation (research). | 200, 400, 409, 422, 500, 503 |

## track-b

| Method | Path | Summary | Documented responses |
|---|---|---|---|
| POST | `/v1/monitoring/observations` | Ingest a monitoring observation (patient-entered or wearable-sourced). | 201, 400, 409, 422, 500 |

## Operation identifiers

- `POST /v1/predictions/cad-tabular`: `createCadTabularPrediction`
- `POST /v1/monitoring/observations`: `createMonitoringObservation`
- `PATCH /v1/admin/accounts/{user_id}/status`: `patch_v1_admin_accounts_user_id_status`
- `POST /v1/admin/doctors`: `post_v1_admin_doctors`
- `POST /v1/auth/login`: `post_v1_auth_login`
- `POST /v1/auth/logout`: `post_v1_auth_logout`
- `GET /v1/auth/me`: `get_v1_auth_me`
- `POST /v1/auth/refresh`: `post_v1_auth_refresh`
- `POST /v1/doctor/assignments/{assignment_id}/revoke`: `post_v1_doctor_assignments_assignment_id_revoke`
- `GET /v1/doctor/invitations/{invitation_id}`: `get_v1_doctor_invitations_invitation_id`
- `POST /v1/doctor/invitations/{invitation_id}/revoke`: `post_v1_doctor_invitations_invitation_id_revoke`
- `POST /v1/doctor/verified-visits`: `post_v1_doctor_verified-visits`
- `GET /v1/doctor/verified-visits/{visit_id}`: `get_v1_doctor_verified-visits_visit_id`
- `POST /v1/doctor/verified-visits/{visit_id}/invitations`: `post_v1_doctor_verified-visits_visit_id_invitations`
- `GET /v1/me/assignments`: `get_v1_me_assignments`
- `POST /v1/me/assignments/{assignment_id}/revoke`: `post_v1_me_assignments_assignment_id_revoke`
- `POST /v1/me/consent/synthetic-demo/revoke`: `post_v1_me_consent_synthetic-demo_revoke`
- `POST /v1/me/password`: `post_v1_me_password`
- `GET /v1/me/sessions`: `get_v1_me_sessions`
- `DELETE /v1/me/sessions/{session_id}`: `delete_v1_me_sessions_session_id`
- `POST /v1/patients/link`: `post_v1_patients_link`
- `POST /v1/patients/register`: `post_v1_patients_register`
- `POST /v1/assessments`: `post_v1_assessments`
- `GET /v1/assessments/{assessment_id}`: `get_v1_assessments_assessment_id`
- `GET /v1/me/assessments`: `get_v1_me_assessments`
- `GET /v1/me/assessments/{assessment_id}/scientific-read`: `get_v1_me_assessments_assessment_id_scientific-read`
- `GET /v1/me/documents`: `get_v1_me_documents`
- `POST /v1/me/documents`: `post_v1_me_documents`
- `GET /v1/me/documents/{document_id}`: `get_v1_me_documents_document_id`
- `POST /v1/me/documents/{document_id}/confirm`: `post_v1_me_documents_document_id_confirm`
- `GET /v1/me/documents/{document_id}/content`: `get_v1_me_documents_document_id_content`
- `POST /v1/me/documents/{document_id}/extract`: `post_v1_me_documents_document_id_extract`
- `GET /v1/me/documents/{document_id}/extraction`: `get_v1_me_documents_document_id_extraction`
- `GET /v1/me/health-profile`: `get_v1_me_health-profile`
- `PATCH /v1/me/health-profile`: `patch_v1_me_health-profile`
- `GET /v1/doctor/assessments/{assessment_id}/scientific-read`: `get_v1_doctor_assessments_assessment_id_scientific-read`
- `GET /v1/doctor/patients`: `get_v1_doctor_patients`
- `GET /v1/doctor/assignments/{assignment_id}/assessments`: `get_v1_doctor_assignments_assignment_id_assessments`
- `POST /v1/assessments/{assessment_id}/reviews`: `post_v1_assessments_assessment_id_reviews`
- `POST /v1/assessments/{assessment_id}/follow-up`: `post_v1_assessments_assessment_id_follow-up`
- `GET /v1/me/messages`: `get_v1_me_messages`
- `GET /v1/me/notifications`: `get_v1_me_notifications`
- `POST /v1/me/notifications/{notification_id}/read`: `post_v1_me_notifications_notification_id_read`
- `GET /v1/me/history`: `get_v1_me_history`
- `GET /v1/doctor/assignments/{assignment_id}/history`: `get_v1_doctor_assignments_assignment_id_history`
- `GET /v1/doctor/assignments/{assignment_id}/documents/{document_id}/content`: `get_v1_doctor_assignments_assignment_id_documents_document_id_content`
- `POST /v1/doctor/assignments/{assignment_id}/assessments/{assessment_id}/documents/{document_id}/acknowledge`: `post_v1_doctor_assignments_assignment_id_assessments_assessment_id_documents_document_id_acknowledge`
