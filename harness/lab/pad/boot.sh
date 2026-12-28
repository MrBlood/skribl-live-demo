#!/bin/bash
# The Pad itself, in Blooby's dress, on this machine (a Mac or a Linux box of GitHub's): boot.sh PORT. Its log: /tmp/lab-server.log
set -eu; cd "$(dirname "$0")/../../.."; PORT=${1:-5001}
[ -x /tmp/lab-venv/bin/python3 ] || { python3 -m venv /tmp/lab-venv; if [ "$(uname)" = Darwin ]; then sed -E 's/ *\\$//; /^ *--hash/d' constraints.txt > /tmp/lab-req.txt; /tmp/lab-venv/bin/python3 -m pip install -q -r /tmp/lab-req.txt; else /tmp/lab-venv/bin/python3 -m pip install -q -r constraints.txt --require-hashes; fi; }   # (the lock's hashes are Linux's; the versions are the same)
export DATABASE_URL="sqlite:////tmp/lab-$PORT.db" SECRET_KEY=lab SKRIBL_ALLOW_SQLITE=1 SKRIBL_STAND_IN=0 SKRIBL_RATE_MAX_POSTS=100000 SKRIBL_SOCIAL_HOME_HOSTS=localhost BLOOBY_LOCK=0 SKRIBL_CSRF_PROTECT=1
/tmp/lab-venv/bin/python3 -c "from app import app, db; app.app_context().push(); db.create_all()"
nohup /tmp/lab-venv/bin/python3 -m flask --app app run --port "$PORT" --no-reload > "/tmp/lab-server$([ $PORT = 5001 ] || echo -$PORT).log" 2>&1 &
for i in $(seq 80); do c=$(curl -s -o /dev/null -w '%{http_code}' "http://127.0.0.1:$PORT/skribl-pad" || true); [ "$c" = 200 ] && break; sleep 0.5; done
echo "the Pad answers $c on $PORT"; python3 harness/lab/pad/warm.py "http://127.0.0.1:$PORT" || true; [ "$c" = 200 ] || { tail -30 /tmp/lab-server.log; exit 1; }
