"""Build the sanitized CP01 review ZIP and SHA256SUMS.txt.

Explicit allowlist of files under ``delivery/term1-team-dev/``. Refuses to pack
any virtualenv, database, .env, credential file, model bundle, document store,
raw log, or secret-bearing file.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import zipfile

SCRIPT_DIR = Path(__file__).resolve().parent
TEAM_DEV_DIR = SCRIPT_DIR.parent
REPO_ROOT = TEAM_DEV_DIR.parents[1]

FORBIDDEN_SUFFIXES = (".sqlite3", ".sqlite", ".db", ".env", ".pem", ".key", ".p12", ".pkl", ".joblib", ".onnx", ".pt", ".pth", ".log")
FORBIDDEN_NAMES = {
    "credentials.json",
    "runtime.env",
    "backend.pid.json",
    "demo_state.json",
    "smoke_restart_state.json",
    ".env.demo",
}
FORBIDDEN_PARTS = {".venv", ".venv-backend-dev", "__pycache__", ".pytest_cache", "cardioassist-demo-docs", "var"}

# Simple high-confidence secret pattern check (never matches redacted placeholders).
SECRET_PATTERNS = (
    ("bearer_token", re.compile(r"Bearer\s+[A-Za-z0-9_-]{35,}")),
    ("demo_admin_pw_literal", re.compile("demo admin " + "password 001")),
    ("td_generated_pw", re.compile(r"TD-[A-Za-z0-9_-]{24,}")),
    ("private_key_block", re.compile("BEGIN (?:RSA |EC |OPENSSH )?" + "PRIVATE KEY")),
    ("cardioassist_env_assignment", re.compile(r"CARDIOASSIST_(?:IDENTITY_MATCH_KEY|SUBJECT_KEY|PEPPER|ADMIN_BOOTSTRAP_SECRET|OCR_IPC_TOKEN)=[A-Za-z0-9+/=_-]{20,}")),
)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def _is_forbidden(path: Path) -> str | None:
    if path.name in FORBIDDEN_NAMES:
        return f"forbidden_name:{path.name}"
    if any(part in FORBIDDEN_PARTS for part in path.parts):
        return f"forbidden_dir:{path}"
    if path.suffix.lower() in FORBIDDEN_SUFFIXES:
        return f"forbidden_suffix:{path.suffix}"
    if "credentials" in path.name.lower() and path.suffix.lower() == ".json":
        return f"forbidden_credentials_json:{path.name}"
    return None


def _scan_secrets(path: Path) -> list[dict[str, str]]:
    if path.suffix.lower() not in {".md", ".json", ".txt", ".py", ".ps1", ".sh", ".ts", ".yaml", ".yml"}:
        return []
    text = path.read_text(encoding="utf-8", errors="replace")
    findings: list[dict[str, str]] = []
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            findings.append({"file": str(path.relative_to(TEAM_DEV_DIR)), "pattern": label})
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--out",
        default=str(TEAM_DEV_DIR / "CAI_CP01_Term1_Team_Dev_Review.zip"),
    )
    parser.add_argument(
        "--scan-report",
        default=str(TEAM_DEV_DIR / "evidence" / "secret_scan_report.json"),
        help="Path to write secret_scan_report.json (use evidence/cp01_r1/secret_scan_report.json to preserve prior CP01 evidence).",
    )
    args = parser.parse_args(argv)
    out_zip = Path(args.out).resolve()
    scan_path = Path(args.scan_report).resolve()

    candidates: list[Path] = []
    for path in sorted(TEAM_DEV_DIR.rglob("*")):
        if not path.is_file():
            continue
        if path.resolve() == out_zip or path.suffix.lower() == ".zip":
            continue
        if path.resolve() == scan_path:
            continue
        if path.name == "SHA256SUMS.txt":
            continue
        if "__pycache__" in path.parts:
            continue
        bad = _is_forbidden(path.relative_to(TEAM_DEV_DIR))
        if bad:
            raise SystemExit(f"REFUSED: forbidden file in handoff dir: {bad}")
        candidates.append(path)

    findings: list[dict[str, str]] = []
    for path in candidates:
        findings.extend(_scan_secrets(path))

    scan_report = {
        "status": "PASS" if not findings else "FAIL",
        "files_scanned": len(candidates),
        "patterns_checked": [name for name, _ in SECRET_PATTERNS],
        "findings": findings,
    }
    scan_path.parent.mkdir(parents=True, exist_ok=True)
    scan_path.write_text(json.dumps(scan_report, indent=2) + "\n", encoding="utf-8")
    if findings:
        print(json.dumps(scan_report, indent=2), file=sys.stderr)
        return 1

    if scan_path.is_relative_to(TEAM_DEV_DIR.resolve()):
        candidates.append(scan_path)
    candidates.sort(key=lambda p: p.relative_to(TEAM_DEV_DIR).as_posix())

    # Write SHA256SUMS.txt covering every packaged handoff file (plus controlled requirements pins).
    sums_lines = [
        f"{_sha256(path)}  {path.relative_to(TEAM_DEV_DIR).as_posix()}"
        for path in candidates
    ]
    req_files = [
        REPO_ROOT / "backend" / "requirements.txt",
        REPO_ROOT / "backend" / "requirements-dev.txt",
        REPO_ROOT / "backend" / "requirements-ocr-worker.txt",
        REPO_ROOT / "tests" / "contracts" / "requirements.txt",
    ]
    for req in req_files:
        if req.is_file():
            sums_lines.append(f"{_sha256(req)}  ../..//{req.relative_to(REPO_ROOT).as_posix()}".replace("//", "/"))

    sums_path = TEAM_DEV_DIR / "SHA256SUMS.txt"
    sums_path.write_text("\n".join(sums_lines) + "\n", encoding="utf-8")

    # Build deterministic-ordered review ZIP.
    with zipfile.ZipFile(out_zip, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in candidates:
            rel = path.relative_to(TEAM_DEV_DIR).as_posix()
            zf.write(path, arcname=f"term1-team-dev/{rel}")
        zf.write(sums_path, arcname="term1-team-dev/SHA256SUMS.txt")
        # Include controlled requirements files for convenience under requirements/
        for req in req_files:
            if req.is_file():
                zf.write(req, arcname=f"term1-team-dev/requirements/{req.parent.name}_{req.name}")

    zip_sha = _sha256(out_zip)
    print(f"[zip] OK path={out_zip} size={out_zip.stat().st_size} bytes files={len(candidates) + 1 + len(req_files)} sha256={zip_sha}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
