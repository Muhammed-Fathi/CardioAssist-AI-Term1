#!/usr/bin/env bash
# CardioAssist AI Term 1 — Team Dev Portable Wrapper (Linux/macOS)
# Usage:
#   bash delivery/term1-team-dev/scripts/team_dev.sh install
#   bash delivery/term1-team-dev/scripts/team_dev.sh up [--port 0]
#   bash delivery/term1-team-dev/scripts/team_dev.sh stop --run-root <path>
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/../../.." && pwd)"
VENV_DIR="${CARDIOASSIST_DEV_VENV:-${REPO_ROOT}/.venv-backend-dev}"

if [[ $# -lt 1 ]]; then
  echo "Usage: $0 {install|setup|start|up|stop|status|verify-isolation|smoke|negative-tests} [args...]" >&2
  exit 2
fi

ACTION="$1"
shift

cd "${REPO_ROOT}"

if [[ "${ACTION}" == "install" ]]; then
  if [[ ! -d "${VENV_DIR}" ]]; then
    if command -v python3.11 >/dev/null 2>&1; then
      python3.11 -m venv "${VENV_DIR}"
    else
      python3 -m venv "${VENV_DIR}"
    fi
  fi
  "${VENV_DIR}/bin/python" -m pip install --upgrade pip
  "${VENV_DIR}/bin/python" -m pip install -r backend/requirements.txt
  "${VENV_DIR}/bin/python" -m pip check
  echo "[install] OK (exact runtime pins installed, no model/OCR bundles)."
  exit 0
fi

PY="${VENV_DIR}/bin/python"
if [[ ! -x "${PY}" ]]; then
  echo "Virtual environment Python not found at ${PY}. Run '$0 install' first." >&2
  exit 2
fi

case "${ACTION}" in
  setup|start|up|stop|status|verify-isolation)
    exec "${PY}" delivery/term1-team-dev/scripts/team_dev_runtime.py "${ACTION}" "$@"
    ;;
  smoke)
    exec "${PY}" delivery/term1-team-dev/scripts/http_smoke_and_regression.py "$@"
    ;;
  negative-tests)
    exec "${PY}" delivery/term1-team-dev/scripts/negative_isolation_tests.py "$@"
    ;;
  *)
    echo "Unknown action: ${ACTION}" >&2
    exit 2
    ;;
esac
