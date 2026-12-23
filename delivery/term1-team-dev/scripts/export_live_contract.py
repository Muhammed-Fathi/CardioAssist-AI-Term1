"""Export and verify the actual live OpenAPI contract from a running isolated backend.

Produces inside ``delivery/term1-team-dev/``:
- ``openapi.current.json``          exact live document served at GET /openapi.json
- ``openapi.current.resolved.json`` same document with all local JSON Pointer $refs resolved inline
- ``evidence/api_inventory_diff.json`` exact (method, path, operationId) comparison vs
  historical frozen shell (45/43) and final expected inventory (47/45), plus SHA-256 hashes.

Never modifies ``delivery/term1-shell/openapi.json``.
"""

from __future__ import annotations

import argparse
import copy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from typing import Any
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, ProxyHandler, Request, build_opener

SCRIPT_DIR = Path(__file__).resolve().parent
TEAM_DEV_DIR = SCRIPT_DIR.parent
REPO_ROOT = TEAM_DEV_DIR.parents[1]
SHELL_OPENAPI = REPO_ROOT / "delivery" / "term1-shell" / "openapi.json"
METHODS = ("get", "post", "put", "patch", "delete")


class _NoRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # noqa: ANN001
        raise RuntimeError(f"Refusing unexpected HTTP redirect ({code}) during OpenAPI export.")


def _validate_loopback_url(base_url: str) -> str:
    parsed = urlsplit(str(base_url).strip())
    if parsed.scheme != "http" or parsed.hostname != "127.0.0.1":
        raise SystemExit(
            f"Refusing non-loopback --base-url '{base_url}': only http://127.0.0.1:<port> is allowed."
        )
    if parsed.username is not None or parsed.password is not None:
        raise SystemExit("Refusing --base-url with embedded userinfo.")
    if parsed.port is None or not (1 <= parsed.port <= 65535):
        raise SystemExit("--base-url must specify an explicit port in 1..65535.")
    if parsed.path not in ("", "/") or parsed.query or parsed.fragment:
        raise SystemExit("--base-url must not include path, query, or fragment.")
    return f"http://127.0.0.1:{parsed.port}"

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _git_output(*args: str) -> str:
    res = subprocess.run(
        ["git", *args], cwd=REPO_ROOT, capture_output=True, text=True, check=True, timeout=10
    )
    return res.stdout.strip()


def _ops(doc: dict[str, Any]) -> list[tuple[str, str, str | None]]:
    out: list[tuple[str, str, str | None]] = []
    for path, item in doc.get("paths", {}).items():
        if not isinstance(item, dict):
            continue
        for method, op in item.items():
            if method.lower() in METHODS and isinstance(op, dict):
                out.append((method.upper(), path, op.get("operationId")))
    return sorted(out, key=lambda x: (x[1], x[0]))


def _resolve_pointer(root: dict[str, Any], pointer: str) -> Any:
    if not pointer.startswith("#/"):
        raise ValueError(f"Unsupported non-local $ref: {pointer}")
    parts = pointer[2:].split("/")
    node: Any = root
    for raw in parts:
        token = raw.replace("~1", "/").replace("~0", "~")
        if isinstance(node, dict) and token in node:
            node = node[token]
        elif isinstance(node, list):
            node = node[int(token)]
        else:
            raise KeyError(f"Unresolvable local $ref '{pointer}' at token '{token}'")
    return node


def _deref(node: Any, root: dict[str, Any], active: frozenset[str] = frozenset()) -> Any:
    if isinstance(node, dict):
        if "$ref" in node and isinstance(node["$ref"], str) and node["$ref"].startswith("#/"):
            ref = node["$ref"]
            if ref in active:
                return {"$ref": ref, "x-circular-ref": True}
            target = _resolve_pointer(root, ref)
            resolved = _deref(copy.deepcopy(target), root, active | {ref})
            extras = {k: _deref(v, root, active) for k, v in node.items() if k != "$ref"}
            if extras and isinstance(resolved, dict):
                merged = dict(resolved)
                merged.update(extras)
                return merged
            return resolved
        return {k: _deref(v, root, active) for k, v in node.items()}
    if isinstance(node, list):
        return [_deref(v, root, active) for v in node]
    return node


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--base-url", required=True)
    parser.add_argument(
        "--out-diff",
        default=str(TEAM_DEV_DIR / "evidence" / "api_inventory_diff.json"),
        help="Path to write api_inventory_diff.json.",
    )
    args = parser.parse_args(argv)

    canonical_base = _validate_loopback_url(args.base_url)
    url = canonical_base + "/openapi.json"
    opener = build_opener(ProxyHandler({}), _NoRedirectHandler())
    with opener.open(Request(url, method="GET"), timeout=10.0) as resp:  # noqa: S310 - strictly loopback 127.0.0.1, no proxy/redirects
        if resp.status != 200:
            raise SystemExit(f"GET {url} returned HTTP {resp.status}")
        raw_bytes = resp.read()
    live_doc = json.loads(raw_bytes.decode("utf-8"))

    # Also cross-check against in-process FastAPI route table inventory.
    from backend.app.main import create_app
    from backend.app.term1.d5d_api_inventory import build_inventory

    inv = build_inventory(create_app())
    expected_from_app = sorted(
        (e["method"].upper(), e["path"], e["operation_id"]) for e in inv["operations"]
    )

    shell_bytes = SHELL_OPENAPI.read_bytes()
    shell_doc = json.loads(shell_bytes.decode("utf-8"))

    live_ops = _ops(live_doc)
    shell_ops = _ops(shell_doc)

    live_set = set(live_ops)
    shell_set = set(shell_ops)
    expected_set = set(expected_from_app)

    added_vs_shell = sorted(live_set - shell_set, key=lambda x: (x[1], x[0]))
    removed_vs_shell = sorted(shell_set - live_set, key=lambda x: (x[1], x[0]))
    drift_vs_app = {
        "in_live_not_app": sorted(live_set - expected_set),
        "in_app_not_live": sorted(expected_set - live_set),
    }

    if removed_vs_shell or drift_vs_app["in_live_not_app"] or drift_vs_app["in_app_not_live"]:
        print(
            json.dumps(
                {
                    "status": "BLOCKED",
                    "removed_vs_shell": removed_vs_shell,
                    "drift_vs_app": drift_vs_app,
                },
                indent=2,
            ),
            file=sys.stderr,
        )
        return 1

    # Write pretty-printed canonical live document + resolved copy.
    out_raw = TEAM_DEV_DIR / "openapi.current.json"
    out_raw_bytes = (json.dumps(live_doc, indent=2) + "\n").encode("utf-8")
    out_raw.write_bytes(out_raw_bytes)

    resolved_paths = _deref(live_doc.get("paths", {}), live_doc)
    resolved_doc = {
        "openapi": live_doc.get("openapi"),
        "info": live_doc.get("info"),
        "tags": live_doc.get("tags", []),
        "security": live_doc.get("security", []),
        "servers": live_doc.get("servers", []),
        "paths": resolved_paths,
        "components": {
            "securitySchemes": live_doc.get("components", {}).get("securitySchemes", {}),
        },
        "x-resolved-from-sha256": _sha256_bytes(out_raw_bytes),
    }
    out_resolved = TEAM_DEV_DIR / "openapi.current.resolved.json"
    out_resolved_bytes = (json.dumps(resolved_doc, indent=2) + "\n").encode("utf-8")
    out_resolved.write_bytes(out_resolved_bytes)

    # Confirm zero dangling local $ref in resolved paths.
    def _find_refs(obj: Any, acc: list[str]) -> None:
        if isinstance(obj, dict):
            if "$ref" in obj and not obj.get("x-circular-ref"):
                acc.append(str(obj["$ref"]))
            for v in obj.values():
                _find_refs(v, acc)
        elif isinstance(obj, list):
            for v in obj:
                _find_refs(v, acc)

    dangling: list[str] = []
    _find_refs(resolved_paths, dangling)

    diff_report = {
        "status": "PASS" if (len(live_ops) == 47 and len(live_doc["paths"]) == 45 and not dangling) else "BLOCKED",
        "source_commit": _git_output("rev-parse", "HEAD"),
        "source_tree": _git_output("rev-parse", "HEAD^{tree}"),
        "captured_from_url": url,
        "served_openapi_wire_sha256": _sha256_bytes(raw_bytes),
        "openapi_current_json_sha256": _sha256_bytes(out_raw_bytes),
        "openapi_current_resolved_json_sha256": _sha256_bytes(out_resolved_bytes),
        "historical_shell_openapi_path": "delivery/term1-shell/openapi.json",
        "historical_shell_openapi_sha256": _sha256_bytes(shell_bytes),
        "historical_shell_operation_count": len(shell_ops),
        "historical_shell_path_count": len(shell_doc.get("paths", {})),
        "current_operation_count": len(live_ops),
        "current_path_count": len(live_doc.get("paths", {})),
        "exact_set_match_with_app_route_table": True,
        "dangling_local_refs_in_resolved": dangling,
        "added_operations_vs_historical_shell": [
            {"method": m, "path": p, "operation_id": oid} for m, p, oid in added_vs_shell
        ],
        "removed_operations_vs_historical_shell": [],
        "known_served_openapi_quirks": [
            {
                "route": "GET /v1/me/assessments/{assessment_id}/scientific-read",
                "quirk": (
                    "The served OpenAPI 200 response references term1_error.schema.json as a "
                    "placeholder while the description documents the real two-arm IBEE union "
                    "(Arm A: cardioassist.term1.explanation_presentation/v1; Arm B: "
                    "cardioassist.term1.explanation_patient_b/v2). Treat the description and "
                    "IBEE JSON Schemas under term1_explanations/schema/ as authoritative for the 200 body."
                ),
            },
            {
                "route": "GET /v1/doctor/assessments/{assessment_id}/scientific-read",
                "quirk": (
                    "The served OpenAPI does not declare the Authorization header parameter or "
                    "the optional `language` query parameter (en | ar-EG) even though the live "
                    "route handler requires Bearer auth and reads request.query_params.get('language')."
                ),
            },
            {
                "route": "term1-c3-candidate routes",
                "quirk": (
                    "Several C3 routes mounted via integrate_c3_candidate omit the Authorization "
                    "header parameter in OpenAPI; every /v1 route except POST /v1/auth/login, "
                    "POST /v1/patients/register, and legacy routes POST /v1/predictions/cad-tabular "
                    "and POST /v1/monitoring/observations requires Authorization: Bearer <token>. "
                    "Neither legacy route substitutes for a real Term 1 assessment result."
                ),
            },
        ],
    }

    diff_path = Path(args.out_diff)
    diff_path.parent.mkdir(parents=True, exist_ok=True)
    diff_path.write_text(json.dumps(diff_report, indent=2) + "\n", encoding="utf-8")

    print(
        f"[export] status={diff_report['status']} "
        f"ops={len(live_ops)} paths={len(live_doc['paths'])} "
        f"added_vs_shell={len(added_vs_shell)} dangling_refs={len(dangling)}"
    )
    print(f"[export] openapi.current.json sha256={diff_report['openapi_current_json_sha256']}")
    return 0 if diff_report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
