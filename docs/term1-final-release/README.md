# CardioAssist AI — Term 1

Cardiovascular research and follow-up educational prototype. The current user-facing application is a bilingual Streamlit dashboard, connected to a FastAPI backend, SQLite persistence, isolated OCR and an authorization-bound research AI worker.

**Scope:** synthetic demonstration inputs only. Not for clinical diagnosis, treatment, triage or production use.

## Start the existing owner-local demo (Windows)

1. Use the approved, separately delivered `CAI_F5_03_R2_Final_Local_Launch.zip` on the provisioned owner workstation. It is a private, machine-bound operational package, not a portable installer; do not publish it.
2. Run `CHECK_SERVICES.bat` in the extracted directory. The preflight checks protected source, final frontend, baseline records and listeners.
3. Run `START_CARDIOASSIST.bat`. If all three services are already running, it opens the UI. If all are stopped, follow the OCR and backend authorization prompts in their separate consoles, entering passwords locally. Partial states refuse.
4. Open `http://127.0.0.1:8512`. Backend: `http://127.0.0.1:8000/openapi.json`; OCR: loopback port 8098. Keep consoles open.
5. Stop the services using Ctrl+C in their own consoles, in reverse order: dashboard, backend, OCR.

The AI worker (8099) is **not** launched by this package. Saved results remain available. New inference requires a fresh, explicitly authorized current-baseline execution procedure; previous one-shot scripts are not reusable by default. The launcher is pinned to the accepted six-assessment demo baseline. A new assessment can invalidate its baseline check; reconcile rather than reset the database.

## Code map

| Path | Role |
|---|---|
| `backend/app/` | API, persistence, identity and workflows |
| `backend/migrations/` | Database migration history |
| `delivery/term1-dashboard/` | Current dashboard and HTTP client |
| `term1_ai_worker/`, `ai/` | Bounded research inference and artifact handling |
| `term1_explanations/` | Explanation presentation |
| `research/` | Research experiments and evidence |
| `tests/` | Test sources |

## Verified snapshot and current status

- Backend commit `4e48a92e402982f4337ccb7ef3a8b816851d93f3`; tree `e05e776d68b74d1e819a27d22722fc2205a8874d`.
- 40 tables, 472 columns, 63 grouped foreign-key constraints; integrity `ok`, zero FK violations.
- 47 served API operations over 45 distinct paths.
- F4 previously accepted manual and OCR-backed workflow evidence, reviews, follow-ups and role isolation. F5 design and launch are owner-confirmed; preflight transcript recorded. Full cold-start log was not supplied.
- The final frontend is a separate local candidate (not represented by the backend commit alone). Final local delivery verification and the new manual demo inference passed. Publication and merge remain subject to separate owner approval.

## Documentation

- [Architecture](Architecture.pdf)
- [Database schema and ERD](Database_Schema.pdf)
- [API inventory](API_Documentation.md)
- [AI model scope](AI_Model_Documentation.md)
- [User guide](User_Guide.pdf)
- [Demo guide](Demo_Guide.md)
- [Evidence notes](Evidence_and_Limitations.md)

## Deployment and privacy

The current delivery targets an already provisioned owner Windows environment. It is not a clean-machine installation guide. Keep databases, local credentials, signing keys, grants, protected model bundles, private operational launchers and user documents out of public release material. React and Flutter integration are future scope; the current interface is Streamlit.
