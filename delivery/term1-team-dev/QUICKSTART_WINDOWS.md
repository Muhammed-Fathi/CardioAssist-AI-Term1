# Quickstart — Windows PowerShell (`UNVERIFIED` — Pending Owner-Run)

> **Qualification status:** Windows PowerShell execution and NTFS SID DACL behavior were **not** executed inside this Linux Arena sandbox. Treat this guide as **pending / `UNVERIFIED`** until the owner runs it on Windows 11 with Python 3.11 and records the outputs.

All commands run from the repository root. These instructions do **not** modify global Windows execution policy (`Set-ExecutionPolicy` is never called).

## Prerequisites

- Windows 10/11 with **Python 3.11** accessible via `py -3.11`
- A fresh PowerShell terminal with no inherited `CARDIOASSIST_*` environment variables (the runtime rejects them)

## Option A — Direct PowerShell Wrapper (Per-Process Bypass Only)

```powershell
# 1. Install exact backend/requirements.txt pins into .venv-backend-dev (no ML/OCR bundles)
powershell -NoProfile -ExecutionPolicy Bypass -File delivery\term1-team-dev\scripts\team_dev.ps1 install

# 2. Create isolated run root outside repo, migrate to 20261202_10, start on 127.0.0.1 free port
powershell -NoProfile -ExecutionPolicy Bypass -File delivery\term1-team-dev\scripts\team_dev.ps1 up -Port 0

# 3. Check status & isolation (replace <RUN_ROOT> with the printed path)
powershell -NoProfile -ExecutionPolicy Bypass -File delivery\term1-team-dev\scripts\team_dev.ps1 status -RunRoot "<RUN_ROOT>"
powershell -NoProfile -ExecutionPolicy Bypass -File delivery\term1-team-dev\scripts\team_dev.ps1 verify-isolation -RunRoot "<RUN_ROOT>"

# 4. Run full HTTP smoke against the printed BaseUrl
powershell -NoProfile -ExecutionPolicy Bypass -File delivery\term1-team-dev\scripts\team_dev.ps1 smoke -RunRoot "<RUN_ROOT>" -BaseUrl "http://127.0.0.1:<PORT>"

# 5. Run negative isolation tests
powershell -NoProfile -ExecutionPolicy Bypass -File delivery\term1-team-dev\scripts\team_dev.ps1 negative-tests

# 6. Gracefully stop only the created backend process
powershell -NoProfile -ExecutionPolicy Bypass -File delivery\term1-team-dev\scripts\team_dev.ps1 stop -RunRoot "<RUN_ROOT>"
```

## Option B — Direct Python (Zero PowerShell Script Execution)

```powershell
py -3.11 -m venv .venv-backend-dev
.\.venv-backend-dev\Scripts\python.exe -m pip install --upgrade pip
.\.venv-backend-dev\Scripts\python.exe -m pip install -r backend\requirements.txt
.\.venv-backend-dev\Scripts\python.exe -m pip check

.\.venv-backend-dev\Scripts\python.exe delivery\term1-team-dev\scripts\team_dev_runtime.py up --port 0
.\.venv-backend-dev\Scripts\python.exe delivery\term1-team-dev\scripts\team_dev_runtime.py verify-isolation --run-root "<RUN_ROOT>"
.\.venv-backend-dev\Scripts\python.exe delivery\term1-team-dev\scripts\http_smoke_and_regression.py --run-root "<RUN_ROOT>" --base-url "http://127.0.0.1:<PORT>" --phase full
.\.venv-backend-dev\Scripts\python.exe delivery\term1-team-dev\scripts\team_dev_runtime.py stop --run-root "<RUN_ROOT>"
```

## Windows Safety Checks Performed by the Runtime

- Uses `ai/filesystem_security.py` (pure stdlib) via `importlib` to verify NTFS ACLs and reject symlinks/junctions/reparse points on the run root, private doc root, and ancestor directories.
- Never uses shared `%TEMP%\cardioassist-demo-docs` and never touches any operational F6-08 installation or database.
- Generated local synthetic admin credentials are written only to `<RUN_ROOT>\credentials.json` with user-only ACL and are never printed to stdout/evidence.
- Bind is locked to `127.0.0.1` only. Do **not** bind `0.0.0.0` or add firewall rules.
- `smoke` enforces loopback `http://127.0.0.1:<port>` matching the active run (no proxies, no redirects) and writes reports + credential-bearing `smoke_restart_state.json` strictly inside `<RUN_ROOT>` (protected ACL), leaving Git clean.
- Legacy routes `POST /v1/predictions/cad-tabular` and `POST /v1/monitoring/observations` are **not** substitutes for real assessment results.

## Pending Owner Verification Checklist (Windows)

- [ ] `install` completes with `pip check` clean on Python 3.11
- [ ] `up` succeeds and writes `<RUN_ROOT>\credentials.json` with user-only NTFS DACL
- [ ] `verify-isolation` reports `PASS` including reparse/junction & DACL checks
- [ ] `smoke` passes all 65 checks and `negative-tests` passes all 12 checks
- [ ] `stop` terminates only the spawned uvicorn PID and leaves unrelated listeners running
