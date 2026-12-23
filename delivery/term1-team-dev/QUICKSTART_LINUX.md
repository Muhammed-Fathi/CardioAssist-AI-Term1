# Quickstart — Linux / macOS (Verified on Linux)

All commands run from the repository root. The runtime creates a **disposable, isolated run root outside the repo** with a fresh SQLite database migrated to `20261202_10`, a unique private document root (never `cardioassist-demo-docs`), newly generated local secrets (`0700`/`0600`), and a newly generated synthetic admin account.

## Prerequisites

- Python **3.11** (verified with Python `3.11.2`)
- Clean shell without inherited `CARDIOASSIST_*` variables (the runtime explicitly rejects inherited operational values)
- Outbound pip access only during `install`

## 1. Install Exact Runtime Pins (No ML/OCR Bundles)

Creates `.venv-backend-dev` (git-ignored) and installs **only** `backend/requirements.txt`:

```bash
bash delivery/term1-team-dev/scripts/team_dev.sh install
```

Expected: `pip check` prints `No broken requirements found.` and `[install] OK (exact runtime pins installed, no model/OCR bundles).` (Note: `numpy` is not installed in `.venv-backend-dev`; `team_dev_runtime.py` loads pure-stdlib `ai/filesystem_security.py` directly via `importlib`.)

## 2. Start Isolated SAFE_SCOPE Backend (One Command)

```bash
bash delivery/term1-team-dev/scripts/team_dev.sh up --port 0
```

- `--port 0` binds a free ephemeral port on `127.0.0.1` only (pass e.g. `--port 8011` if you want a fixed free loopback port; occupied ports are refused without killing the listener).
- The command prints JSON/summary metadata including `run_root`, `base_url` (`http://127.0.0.1:<port>`), and `credentials_file` (path only — **no passwords or tokens are printed**).
- Read the generated local synthetic admin credentials **locally** from `<run_root>/credentials.json` (mode `0600`). Do not commit, paste into chat, or attach that file.

## 3. Inspect Status & Verify Isolation

```bash
RUN_ROOT="<path printed by up>"
bash delivery/term1-team-dev/scripts/team_dev.sh status --run-root "$RUN_ROOT"
bash delivery/term1-team-dev/scripts/team_dev.sh verify-isolation --run-root "$RUN_ROOT"
```

## 4. Optional Verification Against Your Running Instance

```bash
BASE_URL="http://127.0.0.1:<port printed by up>"

# Full HTTP smoke & regression (65 checks)
bash delivery/term1-team-dev/scripts/team_dev.sh smoke \
  --run-root "$RUN_ROOT" --base-url "$BASE_URL" --phase full

# Restart persistence check (6 checks)
bash delivery/term1-team-dev/scripts/team_dev.sh stop --run-root "$RUN_ROOT"
bash delivery/term1-team-dev/scripts/team_dev.sh start --run-root "$RUN_ROOT" --port 0
# Update BASE_URL to the newly printed loopback port, then:
bash delivery/term1-team-dev/scripts/team_dev.sh smoke \
  --run-root "$RUN_ROOT" --base-url "$NEW_BASE_URL" --phase post-restart

# Negative isolation suite (12 checks, uses its own temp directories)
bash delivery/term1-team-dev/scripts/team_dev.sh negative-tests
```

## 5. Graceful Stop

Stops **only** the backend process recorded by that run root (refuses unrelated PIDs):

```bash
bash delivery/term1-team-dev/scripts/team_dev.sh stop --run-root "$RUN_ROOT"
```

To discard a finished disposable run after stopping, manually remove only your own `<run_root>` directory outside the repo. The runtime itself never performs recursive deletion of existing data.

## Notes

- Run live OpenAPI export separately if needed: `.venv-backend-dev/bin/python delivery/term1-team-dev/scripts/export_live_contract.py --base-url "$BASE_URL"`.
- Run `tests/` suites in a **separate** dev virtualenv containing `backend/requirements-dev.txt` so `.venv-backend-dev` stays pure runtime.
- `GET /docs` and `GET /redoc` are intentionally disabled in `backend/app/main.py`; inspect `openapi.current.json` or `API_ENDPOINT_MATRIX.md` instead.
- `http_smoke_and_regression.py` enforces loopback `http://127.0.0.1:<port>` matching the active run's `backend.pid.json` (no proxies, no redirects) and writes reports + private `smoke_restart_state.json` strictly under `<run_root>/` by default — leaving your Git working tree clean.
- `negative_isolation_tests.py` writes its report to a temp file outside the repo by default (pass `--report <path>` only when intentionally capturing release evidence).
- `POST /v1/predictions/cad-tabular` (deterministic `MOCK_SYNTHETIC`) and `POST /v1/monitoring/observations` (separate legacy Track-B monitoring write) are legacy endpoints and must **not** be treated as real assessment results.
