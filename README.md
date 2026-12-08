# CardioAssist AI — Term 1

Educational cardiovascular research and follow-up prototype using synthetic inputs. **Not for clinical diagnosis, treatment, triage or production use.**

## What is included

- FastAPI backend, SQLite schema and migrations, account and doctor workflows.
- Bilingual Streamlit dashboard (patient, doctor, admin; light and dark themes).
- Research AI and SHAP/LIME explanation source, restricted worker and artifact admission code.
- Document intake and OCR worker source, shared contracts and verification tests.
- Final architecture, ERD, API, model and user documentation.

## Project layout

| Path | Purpose |
|---|---|
| `backend/` | Backend, OCR services and database migrations |
| `delivery/term1-dashboard/` | Current Streamlit frontend |
| `delivery/term1-shell/` | Demo and integration utilities |
| `ai/`, `term1_ai_worker/` | Research model and restricted execution source |
| `term1_explanations/` | Explanation presentation |
| `shared/contracts/` | API and data contracts |
| `research/`, `tests/`, `scripts/` | Research and verification utilities |
| `docs/term1-final-release/` | Final delivery documentation |

## Documentation

- [Delivery overview](docs/term1-final-release/README.md)
- [Architecture](docs/term1-final-release/Architecture.pdf)
- [Database schema and ERD](docs/term1-final-release/Database_Schema.pdf)
- [API documentation](docs/term1-final-release/API_Documentation.md)
- [AI model documentation](docs/term1-final-release/AI_Model_Documentation.md)
- [User guide](docs/term1-final-release/User_Guide.pdf)
- [Demo guide](docs/term1-final-release/Demo_Guide.md)
- [Final verification](docs/term1-final-release/Final_Verification.md)
- [Evidence and limitations](docs/term1-final-release/Evidence_and_Limitations.md)

## Running the project

This source-only candidate is derived from the reviewed Term 1 source. The previously verified integrated demo uses an already provisioned Windows workstation; its private launcher, credentials, operational database, signing keys and protected model bundle are not included. A new machine requires its own configuration, dependency installation, database setup and authorized model provisioning. See the delivery overview and component documentation. Clean-machine integrated execution is not yet verified for this candidate. Do not bypass admission or substitute mock results for real inference.

React and Flutter are future integration scope; Streamlit is the implemented frontend. The original development repository remains the provenance archive; no old Git history is included in this source export.

## Quick start: inspect the current frontend on Windows

From the repository root, using Python 3.11 and PowerShell:

```powershell
py -3.11 -m venv .venv-dashboard
.\.venv-dashboard\Scripts\python.exe -m pip install -r delivery\term1-dashboard\requirements.txt
$env:CARDIOASSIST_API_BASE_URL = "http://127.0.0.1:8000"
Push-Location delivery\term1-dashboard
try {
    ..\..\.venv-dashboard\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1 --server.port 8512
} finally {
    Pop-Location
}
```

Open http://127.0.0.1:8512. This opens the portal entry UI; signing in and using connected features requires a configured backend and valid local accounts. This is not an AI or OCR installer. The commands above are setup guidance; the clean-source portal smoke used an existing verified environment, not a fresh dependency installation.

For backend and database setup, see [backend documentation](backend/README.md), [Windows demo quickstart](delivery/term1-shell/QUICKSTART_WINDOWS.md) and [final delivery overview](docs/term1-final-release/README.md). The shell quickstart is a limited historical demo without authorized real AI or live OCR; its old clone and branch commands are not instructions for this new repository. Use the new checkout instead. The owner-local real-AI deployment remains separately provisioned and is bound to its original reviewed source identity. Do not change the authorization checks or use fabricated results as real predictions.

## Verification of this clean source snapshot

- 973 original Git blobs exported without modification; new root README supplied for delivery.
- Clean candidate portal entry smoke and migration graph smoke passed on the owner's Windows workstation.
- 51 selected API contract tests passed; all 10 final document checksums matched.
- The full original integrated workflow, including real research inference and OCR, was verified in the separate owner-local deployment. Full fresh-machine setup and real-AI reprovisioning have **not** been tested for this clean repository.
- Historical CI, screenshot captures and source-material audit inputs were deliberately omitted; some legacy audit tests and evidence references require the original archive. No claim of a full clean-repository regression is made.
- Operational databases, private signing keys, passwords, model binaries and machine-bound launcher files are not distributed here. Research data and model access remain subject to applicable rights and authorization.

