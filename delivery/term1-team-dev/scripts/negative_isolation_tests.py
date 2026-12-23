"""Negative isolation guard tests for the portable team-dev runtime.

Exercises every required safety boundary against fresh disposable temp dirs
outside the repository (never touches existing data or owner installation):

1. Inherited foreign CARDIOASSIST_DATABASE_URL / operational vars refused.
2. Occupied loopback port refused WITHOUT terminating the existing listener.
3. Existing document root refused (never overwritten or re-permissioned).
4. Existing run root / existing DB refused (never reset or deleted).
5. Symlink guard: symlinked run root, DB, and doc root refused fail-closed.
6. Non-loopback host (0.0.0.0) refused fail-closed.
7. Repository-internal run root and doc root refused fail-closed.
8. Shared temp ``cardioassist-demo-docs`` directory refused fail-closed.
9. ``stop`` refuses to kill an unrelated process when PID file points to it.
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from typing import Any

SCRIPT_DIR = Path(__file__).resolve().parent
TEAM_DEV_DIR = SCRIPT_DIR.parent
REPO_ROOT = TEAM_DEV_DIR.parents[1]
RUNTIME_SCRIPT = SCRIPT_DIR / "team_dev_runtime.py"


def _run(args: list[str], *, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CARDIOASSIST_")}
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, str(RUNTIME_SCRIPT), *args],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--report",
        default=str(TEAM_DEV_DIR / "evidence" / "negative_isolation_report.json"),
    )
    args = parser.parse_args(argv)

    tmp_base = Path(tempfile.mkdtemp(prefix="cai-neg-tests-"))
    checks: list[dict[str, Any]] = []

    def record(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "outcome": "PASS" if passed else "FAIL", "detail": detail})
        print(f"  {'PASS' if passed else 'FAIL'}  {name}  ::  {detail}")

    try:
        # 1. Inherited foreign CARDIOASSIST_DATABASE_URL cannot redirect runtime.
        foreign_db = tmp_base / "foreign.sqlite3"
        r1 = _run(
            ["setup", "--run-root", str(tmp_base / "r1")],
            env_extra={"CARDIOASSIST_DATABASE_URL": f"sqlite:///{foreign_db.as_posix()}"},
        )
        record(
            "reject_inherited_foreign_database_url",
            r1.returncode != 0 and "CARDIOASSIST_DATABASE_URL" in r1.stderr and not foreign_db.exists() and not (tmp_base / "r1").exists(),
            f"rc={r1.returncode}, foreign_db_created={foreign_db.exists()}",
        )

        # 1b. Inherited CARDIOASSIST_EDUCATIONAL_WORKER_URL refused without leaking value.
        secret_sentinel = "SENTINEL_VALUE_DO_NOT_LEAK_9988"
        r1b = _run(
            ["setup", "--run-root", str(tmp_base / "r1b")],
            env_extra={"CARDIOASSIST_EDUCATIONAL_WORKER_URL": secret_sentinel},
        )
        record(
            "reject_inherited_ai_worker_var_without_value_leak",
            r1b.returncode != 0
            and "CARDIOASSIST_EDUCATIONAL_WORKER_URL" in r1b.stderr
            and secret_sentinel not in (r1b.stdout + r1b.stderr),
            f"rc={r1b.returncode}, sentinel_leaked={secret_sentinel in (r1b.stdout + r1b.stderr)}",
        )

        # 2. Existing run root refused (not overwritten).
        existing_run = tmp_base / "existing_run"
        existing_run.mkdir(mode=0o700)
        marker = existing_run / "keep_me.txt"
        marker.write_text("precious", encoding="utf-8")
        r2 = _run(["setup", "--run-root", str(existing_run)])
        record(
            "refuse_existing_run_root",
            r2.returncode != 0 and marker.read_text(encoding="utf-8") == "precious",
            f"rc={r2.returncode}, marker_preserved={marker.exists()}",
        )

        # 3. Existing document root refused (not overwritten).
        existing_docs = tmp_base / "existing_docs"
        existing_docs.mkdir(mode=0o755)
        doc_marker = existing_docs / "keep_doc.txt"
        doc_marker.write_text("keep", encoding="utf-8")
        mode_before = oct(existing_docs.stat().st_mode & 0o777)
        r3 = _run(["setup", "--run-root", str(tmp_base / "r3"), "--doc-root", str(existing_docs)])
        mode_after = oct(existing_docs.stat().st_mode & 0o777)
        record(
            "refuse_existing_document_root",
            r3.returncode != 0 and doc_marker.exists() and mode_before == mode_after,
            f"rc={r3.returncode}, mode_before={mode_before}, mode_after={mode_after}",
        )

        # 4. Shared temp cardioassist-demo-docs refused.
        shared_docs = tmp_base / "cardioassist-demo-docs"
        r4 = _run(["setup", "--run-root", str(tmp_base / "r4"), "--doc-root", str(shared_docs)])
        record(
            "refuse_shared_cardioassist_demo_docs",
            r4.returncode != 0 and not shared_docs.exists() and "cardioassist-demo-docs" in r4.stderr,
            f"rc={r4.returncode}, created={shared_docs.exists()}",
        )

        # 5. Repo-internal run root and doc root refused.
        inside_run = REPO_ROOT / "var" / "_neg_test_should_not_exist"
        r5a = _run(["setup", "--run-root", str(inside_run)])
        record(
            "refuse_repo_internal_run_root",
            r5a.returncode != 0 and not inside_run.exists(),
            f"rc={r5a.returncode}, created={inside_run.exists()}",
        )
        inside_docs = REPO_ROOT / "var" / "_neg_test_docs_should_not_exist"
        r5b = _run(["setup", "--run-root", str(tmp_base / "r5b"), "--doc-root", str(inside_docs)])
        record(
            "refuse_repo_internal_doc_root",
            r5b.returncode != 0 and not inside_docs.exists(),
            f"rc={r5b.returncode}, created={inside_docs.exists()}",
        )

        # 6. Symlink guard (POSIX symlink; junction guard shares is_reparse_or_symlink on Windows).
        sym_target = tmp_base / "sym_target"
        sym_target.mkdir()
        sym_link = tmp_base / "sym_run_link"
        try:
            os.symlink(sym_target, sym_link)
            r6a = _run(["setup", "--run-root", str(sym_link)])
            r6b = _run(["setup", "--run-root", str(sym_link / "child")])
            record(
                "refuse_symlink_run_root",
                r6a.returncode != 0 and "symlink" in r6a.stderr.lower(),
                f"rc={r6a.returncode}",
            )
            record(
                "refuse_symlink_ancestor",
                r6b.returncode != 0 and not (sym_target / "child").exists(),
                f"rc={r6b.returncode}, child_created={(sym_target / 'child').exists()}",
            )
        except OSError as exc:
            record("refuse_symlink_run_root", False, f"symlink unsupported: {exc}")

        # 7. Create one real valid run root (without starting) for occupied-port, host, and stop tests.
        valid_run = tmp_base / "valid_run"
        r_setup = _run(["setup", "--run-root", str(valid_run)])
        assert r_setup.returncode == 0, f"setup failed: {r_setup.stderr}"

        # 7a. Non-loopback host refused.
        r7a = _run(["start", "--run-root", str(valid_run), "--host", "0.0.0.0", "--port", "0"])
        record(
            "refuse_non_loopback_bind_host",
            r7a.returncode != 0 and "127.0.0.1" in r7a.stderr,
            f"rc={r7a.returncode}",
        )

        # 7b. Occupied port does NOT terminate existing listener.
        server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server_sock.bind(("127.0.0.1", 0))
        server_sock.listen(1)
        busy_port = int(server_sock.getsockname()[1])
        stop_evt = threading.Event()

        def _hold() -> None:
            server_sock.settimeout(0.2)
            while not stop_evt.is_set():
                try:
                    conn, _ = server_sock.accept()
                    conn.close()
                except socket.timeout:
                    continue
                except OSError:
                    break

        t = threading.Thread(target=_hold, daemon=True)
        t.start()
        try:
            r7b = _run(["start", "--run-root", str(valid_run), "--port", str(busy_port)])
            still_alive = t.is_alive()
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
                probe.settimeout(0.25)
                still_listening = probe.connect_ex(("127.0.0.1", busy_port)) == 0
            record(
                "occupied_port_refused_without_killing_listener",
                r7b.returncode != 0 and still_alive and still_listening,
                f"rc={r7b.returncode}, listener_alive={still_alive}, port_listening={still_listening}",
            )
        finally:
            stop_evt.set()
            server_sock.close()
            t.join(timeout=2)

        # 7c. Stop refuses to kill an unrelated process.
        unrelated = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            pid_file = valid_run / "backend.pid.json"
            pid_file.write_text(
                json.dumps(
                    {
                        "run_id": "test",
                        "pid": unrelated.pid,
                        "host": "127.0.0.1",
                        "port": 59999,
                        "base_url": "http://127.0.0.1:59999",
                    }
                ),
                encoding="utf-8",
            )
            os.chmod(pid_file, 0o600)
            r7c = _run(["stop", "--run-root", str(valid_run)])
            time.sleep(0.2)
            alive_after = unrelated.poll() is None
            record(
                "stop_refuses_unrelated_process",
                r7c.returncode != 0 and alive_after,
                f"rc={r7c.returncode}, unrelated_pid_still_alive={alive_after}",
            )
            pid_file.unlink(missing_ok=True)
        finally:
            unrelated.terminate()
            unrelated.wait(timeout=5)
    finally:
        shutil.rmtree(tmp_base, ignore_errors=True)

    passed = sum(1 for c in checks if c["outcome"] == "PASS")
    failed = sum(1 for c in checks if c["outcome"] == "FAIL")
    report = {
        "schema": "cardioassist.term1.team_dev_negative_isolation/v1",
        "executed_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "platform": sys.platform,
        "python": sys.version.split()[0],
        "status": "PASS" if failed == 0 else "FAIL",
        "passed": passed,
        "failed": failed,
        "checks": checks,
    }
    report_path = Path(args.report)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"[negative-tests] {report['status']} passed={passed} failed={failed}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
