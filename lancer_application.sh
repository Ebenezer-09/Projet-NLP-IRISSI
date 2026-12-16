#!/usr/bin/env bash
set -euo pipefail

cd -- "$(dirname -- "${BASH_SOURCE[0]}")"
export PYTHONDONTWRITEBYTECODE=1

if [[ ! -x .venv/bin/python ]]; then
    python3 -m venv .venv
fi

python_app="$PWD/.venv/bin/python"
if ! "$python_app" -c 'import fastapi, sklearn, uvicorn' >/dev/null 2>&1; then
    "$python_app" -m pip install -r requirements-react.txt
fi

if [[ ! -s frontend/dist/index.html ]]; then
    if ! command -v npm >/dev/null 2>&1; then
        printf '%s\n' 'Activez Node.js 22.12 ou plus récent, puis relancez ce script pour compiler React.' >&2
        exit 1
    fi
    npm --prefix frontend ci
    npm --prefix frontend run build
fi

printf '%s\n' 'Smart Document Explorer — http://127.0.0.1:8000/'
exec "$python_app" -m uvicorn webapp.api:app --host 127.0.0.1 --port 8000
