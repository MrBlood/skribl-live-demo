#!/bin/bash
R=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# plain.sh TREE PORT : the tree as the suites meet it (its own empty database)
cd "$1"; D=$(mktemp -d); export DATABASE_URL="sqlite:///$D/p.db" SKRIBL_RATE_MAX_POSTS=100000 SKRIBL_BASE=http://127.0.0.1:$2
exec /tmp/skribl-venv/bin/python3 -m flask --app app run --port $2 --no-reload
