#!/bin/bash
R=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# serve.sh TREE SITE_FOLDER PORT : the tree over that practice site's database
cd "$1"; eval "$(python3 - "$2" <<'PY'
import json,sys,shlex
for k,v in json.load(open(sys.argv[1]+"/site.json"))["env"].items(): print(f"export {k}={shlex.quote(v)}")
PY
)"; exec /tmp/skribl-venv/bin/python3 -m flask --app app run --port $3 --no-reload
