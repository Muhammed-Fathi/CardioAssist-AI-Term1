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
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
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
SMOKE_SCRIPT = SCRIPT_DIR / "http_smoke_and_regression.py"
POSTMAN_FILE = TEAM_DEV_DIR / "POSTMAN_COLLECTION.json"


def _load_mod(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"Cannot load {path}")
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def _run_script(script: Path, args: list[str], *, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("CARDIOASSIST_")}
    if env_extra:
        env.update(env_extra)
    return subprocess.run(
        [sys.executable, str(script), *args],
        cwd=REPO_ROOT,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def _run(args: list[str], *, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    return _run_script(RUNTIME_SCRIPT, args, env_extra=env_extra)


def _start_trap_server(handler_cls: type[BaseHTTPRequestHandler]) -> tuple[HTTPServer, int, threading.Thread]:
    srv = HTTPServer(("127.0.0.1", 0), handler_cls)
    port = int(srv.server_address[1])
    thr = threading.Thread(target=srv.serve_forever, daemon=True)
    thr.start()
    return srv, port, thr


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--report",
        default=None,
        help="Optional report output path (defaults to a temp file outside the repo so Git stays clean).",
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
                        "schema": "cardioassist.term1.team_dev_pid/v1",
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

            # 7d. Stop refuses stale/reused PID (wrong start token even with matching run_id).
            valid_manifest = json.loads((valid_run / "run_manifest.json").read_text(encoding="utf-8"))
            pid_file.write_text(
                json.dumps(
                    {
                        "schema": "cardioassist.term1.team_dev_pid/v1",
                        "run_id": valid_manifest["run_id"],
                        "pid": unrelated.pid,
                        "host": "127.0.0.1",
                        "port": 59999,
                        "base_url": "http://127.0.0.1:59999",
                        "process_start_token": "linux-starttime:999999999999",
                    }
                ),
                encoding="utf-8",
            )
            os.chmod(pid_file, 0o600)
            r7d = _run(["stop", "--run-root", str(valid_run)])
            alive_after_d = unrelated.poll() is None
            record(
                "stop_refuses_reused_pid_start_token_mismatch",
                r7d.returncode != 0 and alive_after_d and "start_token" in r7d.stderr,
                f"rc={r7d.returncode}, alive={alive_after_d}",
            )
            pid_file.unlink(missing_ok=True)
        finally:
            unrelated.terminate()
            unrelated.wait(timeout=5)

        # 7e. Stop handles dead stale PID file gracefully.
        dead_pid = unrelated.pid
        pid_file = valid_run / "backend.pid.json"
        pid_file.write_text(
            json.dumps(
                {
                    "schema": "cardioassist.term1.team_dev_pid/v1",
                    "run_id": valid_manifest["run_id"],
                    "pid": dead_pid,
                    "host": "127.0.0.1",
                    "port": 59999,
                    "base_url": "http://127.0.0.1:59999",
                    "process_start_token": "linux-starttime:1",
                }
            ),
            encoding="utf-8",
        )
        os.chmod(pid_file, 0o600)
        r7e = _run(["stop", "--run-root", str(valid_run)])
        record(
            "stop_cleans_dead_stale_pid_file",
            r7e.returncode == 0 and not pid_file.exists(),
            f"rc={r7e.returncode}, pid_file_removed={not pid_file.exists()}",
        )

        # 8. Exact argv token match rejects --port prefix spoof (801 vs 8011).
        rt_mod = _load_mod("cai_neg_rt", RUNTIME_SCRIPT)
        spoof_ok = not rt_mod._argv_matches_backend(
            ["python3.11", "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8011", "--workers", "1"],
            host="127.0.0.1",
            port=801,
        )
        exact_ok = rt_mod._argv_matches_backend(
            ["python3.11", "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", "8011", "--workers", "1"],
            host="127.0.0.1",
            port=8011,
        )
        record(
            "argv_matcher_rejects_port_prefix_spoof",
            spoof_ok and exact_ok,
            f"reject_prefix={spoof_ok}, accept_exact={exact_ok}",
        )

        # 9. Smoke rejects non-loopback URLs (host, scheme, userinfo, path/query).
        bad_urls = [
            "http://example.com:8000",
            "http://localhost:8000",
            "https://127.0.0.1:8000",
            "http://0.0.0.0:8000",
            "http://user:pass@127.0.0.1:8000",
            "http://127.0.0.1:8000/extra",
        ]
        bad_results = []
        for u in bad_urls:
            rr = _run_script(SMOKE_SCRIPT, ["--run-root", str(valid_run), "--base-url", u])
            bad_results.append(rr.returncode == 2)
        record(
            "smoke_rejects_non_loopback_base_urls",
            all(bad_results),
            f"rejected={sum(bad_results)}/{len(bad_urls)}",
        )

        # 10. Smoke refuses foreign loopback URL not matching active run (0 requests sent).
        foreign_hits: list[str] = []

        class _ForeignHandler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                foreign_hits.append(self.path)
                self.send_response(200)
                self.end_headers()

            def log_message(self, format, *args):  # noqa: A002
                pass

        f_srv, f_port, _ = _start_trap_server(_ForeignHandler)
        try:
            r10 = _run_script(SMOKE_SCRIPT, ["--run-root", str(valid_run), "--base-url", f"http://127.0.0.1:{f_port}"])
            record(
                "smoke_rejects_inactive_or_foreign_run_url",
                r10.returncode == 2 and len(foreign_hits) == 0,
                f"rc={r10.returncode}, foreign_hits={len(foreign_hits)}",
            )
        finally:
            f_srv.shutdown()
            f_srv.server_close()

        # 11. Smoke HTTP client ignores HTTP_PROXY and refuses HTTP 302 redirects.
        smoke_mod = _load_mod("cai_neg_smoke", SMOKE_SCRIPT)
        proxy_hits: list[str] = []
        target_hits: list[str] = []

        class _ProxyTrap(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                proxy_hits.append(self.path)
                self.send_response(200)
                self.end_headers()

            def log_message(self, format, *args):  # noqa: A002
                pass

        class _TargetTrap(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                target_hits.append(self.path)
                self.send_response(200)
                self.end_headers()

            def log_message(self, format, *args):  # noqa: A002
                pass

        p_srv, p_port, _ = _start_trap_server(_ProxyTrap)
        t_srv, t_port, _ = _start_trap_server(_TargetTrap)

        class _RedirectHandler(BaseHTTPRequestHandler):
            def do_GET(self):  # noqa: N802
                self.send_response(302)
                self.send_header("Location", f"http://127.0.0.1:{t_port}/escaped")
                self.end_headers()

            def log_message(self, format, *args):  # noqa: A002
                pass

        rd_srv, rd_port, _ = _start_trap_server(_RedirectHandler)
        old_proxy = os.environ.get("HTTP_PROXY")
        try:
            os.environ["HTTP_PROXY"] = f"http://127.0.0.1:{p_port}"
            redirect_refused = False
            try:
                smoke_mod._http(f"http://127.0.0.1:{rd_port}", "GET", "/start")
            except Exception as exc:
                redirect_refused = "redirect" in str(exc).lower()
            record(
                "smoke_http_ignores_proxy_and_refuses_redirects",
                redirect_refused and len(proxy_hits) == 0 and len(target_hits) == 0,
                f"redirect_refused={redirect_refused}, proxy_hits={len(proxy_hits)}, target_hits={len(target_hits)}",
            )
        finally:
            if old_proxy is None:
                os.environ.pop("HTTP_PROXY", None)
            else:
                os.environ["HTTP_PROXY"] = old_proxy
            rd_srv.shutdown()
            rd_srv.server_close()
            t_srv.shutdown()
            t_srv.server_close()
            p_srv.shutdown()
            p_srv.server_close()

        # 12. Postman collection prerequest JS loopback guard enforced.
        pm_doc = json.loads(POSTMAN_FILE.read_text(encoding="utf-8"))
        prereq = next(
            ("\n".join(e["script"]["exec"]) for e in pm_doc.get("event", []) if e.get("listen") == "prerequest"),
            "",
        )
        node_bin = shutil.which("node")
        if node_bin and prereq:
            test_js = (
                "const cases = [\n"
                "  ['http://127.0.0.1:8000', true],\n"
                "  ['http://127.0.0.1:57731', true],\n"
                "  ['http://localhost:8000', false],\n"
                "  ['https://127.0.0.1:8000', false],\n"
                "  ['http://0.0.0.0:8000', false],\n"
                "  ['http://example.com:8000', false],\n"
                "  ['http://user:pass@127.0.0.1:8000', false],\n"
                "  ['http://127.0.0.1:8000/v1', false],\n"
                "  ['http://127.0.0.1:99999', false],\n"
                "];\n"
                "let ok = 0;\n"
                "for (const [val, shouldPass] of cases) {\n"
                "  const store = { baseUrl: val };\n"
                "  const pm = {\n"
                "    variables: { replaceIn: (x) => x },\n"
                "    collectionVariables: { get: (k) => store[k], set: (k, v) => { store[k] = v; } },\n"
                "    environment: { get: () => '' },\n"
                "  };\n"
                "  let passed = false;\n"
                "  try { (new Function('pm', " + json.dumps(prereq) + "))(pm); passed = true; } catch (e) { passed = false; }\n"
                "  if (passed === shouldPass) ok++; else console.error('FAIL', val, passed, shouldPass);\n"
                "}\n"
                "console.log(ok + '/' + cases.length);\n"
                "process.exit(ok === cases.length ? 0 : 1);\n"
            )
            nr = subprocess.run([node_bin, "-e", test_js], capture_output=True, text=True, timeout=15)
            record(
                "postman_loopback_guard_enforced_in_js",
                nr.returncode == 0,
                f"node_rc={nr.returncode}, result={nr.stdout.strip()}",
            )
        else:
            record(
                "postman_loopback_guard_enforced_in_js",
                "LOOPBACK_GUARD_REFUSED" in prereq and "127\\\\.0\\\\.0\\\\.1" in prereq,
                "node_unavailable_static_check",
            )

        # 13. Tampered manifest guards (db_path, doc_root, env_file, symlink manifest).
        tamper_dir = tmp_base / "tamper_run"
        shutil.copytree(valid_run, tamper_dir)
        orig_manifest_text = (tamper_dir / "run_manifest.json").read_text(encoding="utf-8")
        orig_manifest = json.loads(orig_manifest_text)
        orig_manifest_mode = oct((tamper_dir / "run_manifest.json").stat().st_mode & 0o777)

        def _write_tampered_manifest(data: dict[str, Any]) -> None:
            mf = tamper_dir / "run_manifest.json"
            mf.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
            os.chmod(mf, 0o600)

        m_db = dict(orig_manifest)
        m_db["db_path"] = str(tmp_base / "other.sqlite3")
        _write_tampered_manifest(m_db)
        rm_db = _run(["verify-isolation", "--run-root", str(tamper_dir)])
        record("manifest_rejects_tampered_db_path", rm_db.returncode == 2, f"rc={rm_db.returncode}")

        m_doc = dict(orig_manifest)
        m_doc["doc_root"] = str(tmp_base / "cardioassist-demo-docs")
        _write_tampered_manifest(m_doc)
        rm_doc = _run(["verify-isolation", "--run-root", str(tamper_dir)])
        record("manifest_rejects_tampered_shared_doc_root", rm_doc.returncode == 2, f"rc={rm_doc.returncode}")

        m_env = dict(orig_manifest)
        m_env["env_file"] = str(tmp_base / "other.env")
        _write_tampered_manifest(m_env)
        rm_env = _run(["verify-isolation", "--run-root", str(tamper_dir)])
        record("manifest_rejects_tampered_env_file_redirect", rm_env.returncode == 2, f"rc={rm_env.returncode}")

        mf_path = tamper_dir / "run_manifest.json"
        mf_backup = tmp_base / "manifest_backup.json"
        mf_backup.write_text(orig_manifest_text, encoding="utf-8")
        mf_path.unlink()
        os.symlink(mf_backup, mf_path)
        rm_sym = _run(["verify-isolation", "--run-root", str(tamper_dir)])
        mf_path.unlink()
        mf_path.write_text(orig_manifest_text, encoding="utf-8")
        os.chmod(mf_path, int(orig_manifest_mode, 8))
        record("manifest_rejects_symlink_manifest", rm_sym.returncode == 2, f"rc={rm_sym.returncode}")

        # 14. Tampered runtime.env guards (activation var without leak, non-loopback OCR URL, symlink).
        env_path = tamper_dir / "runtime.env"
        orig_env = env_path.read_text(encoding="utf-8")
        env_sentinel = "ENV_SENTINEL_DO_NOT_LEAK_7744"
        env_path.write_text(orig_env + f"CARDIOASSIST_EDUCATIONAL_WORKER_TOKEN={env_sentinel}\n", encoding="utf-8")
        os.chmod(env_path, 0o600)
        re_act = _run(["verify-isolation", "--run-root", str(tamper_dir)])
        record(
            "runtime_env_rejects_activation_var_without_leak",
            re_act.returncode == 2 and env_sentinel not in (re_act.stdout + re_act.stderr),
            f"rc={re_act.returncode}, sentinel_leaked={env_sentinel in (re_act.stdout + re_act.stderr)}",
        )

        bad_ocr_env = "\n".join(
            "CARDIOASSIST_OCR_WORKER_URL=http://example.com:9999" if ln.startswith("CARDIOASSIST_OCR_WORKER_URL=") else ln
            for ln in orig_env.splitlines()
        ) + "\n"
        env_path.write_text(bad_ocr_env, encoding="utf-8")
        os.chmod(env_path, 0o600)
        re_ocr = _run(["verify-isolation", "--run-root", str(tamper_dir)])
        record("runtime_env_rejects_non_loopback_ocr_url", re_ocr.returncode == 2, f"rc={re_ocr.returncode}")

        env_backup = tmp_base / "env_backup"
        env_backup.write_text(orig_env, encoding="utf-8")
        env_path.unlink()
        os.symlink(env_backup, env_path)
        re_sym = _run(["verify-isolation", "--run-root", str(tamper_dir)])
        record("runtime_env_rejects_symlink", re_sym.returncode == 2, f"rc={re_sym.returncode}")

        # 15. Atomic private restart state protection (0600) & zip exclusion.
        rs_file = valid_run / "smoke_restart_state.json"
        smoke_mod._write_private_json_atomic(rs_file, {"run_id": valid_manifest["run_id"], "note": "synthetic"})
        rs_mode = oct(rs_file.stat().st_mode & 0o777)
        zip_mod = _load_mod("cai_neg_zip", SCRIPT_DIR / "build_review_zip.py")
        zip_blocked = zip_mod._is_forbidden(Path("smoke_restart_state.json")) is not None
        record(
            "restart_state_atomic_0600_and_zip_excluded",
            rs_mode == "0o600" and zip_blocked,
            f"mode={rs_mode}, zip_blocked={zip_blocked}",
        )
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
    if args.report:
        report_path = Path(args.report)
    else:
        report_path = Path(tempfile.gettempdir()) / f"cai-negative-isolation-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(f"[negative-tests] {report['status']} passed={passed} failed={failed} report={report_path}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
