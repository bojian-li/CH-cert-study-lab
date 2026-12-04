#!/usr/bin/env bash
# One-shot launcher: venv + deps, crawl (first run only), start the GUI.
set -euo pipefail
cd "$(dirname "$0")"
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
[ -f content/index.json ] || python3 crawler/crawl.py --follow
# vendored JS is committed; re-fetch only if it was deleted
[ -f app/static/vendor/marked.min.js ] || .venv/bin/python -c "import sys; sys.path.insert(0, 'crawler'); import crawl; crawl.vendor()"
echo "Open http://127.0.0.1:${PORT:-8765}"
exec .venv/bin/python -I app/server.py --port "${PORT:-8765}" "$@"
