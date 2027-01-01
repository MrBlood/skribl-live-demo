#!/usr/bin/env bash
# A copy of the practice site as it stands, served by this tree on a port of its own.  mine.sh FOLDER PORT [TREE]
set -e
S=$S; TO=$S/$1; PORT=$2; TREE=${3:-/home/user/skribl-live-demo}
mkdir -p $TO
if [ ! -f $TO/site.db ]; then
  python3 - "$S/site" "$TO" "$PORT" <<'PY'
import json, sqlite3, sys
a, b, port = sys.argv[1:]
src, dst = sqlite3.connect(a + "/site.db"), sqlite3.connect(b + "/site.db"); src.backup(dst); dst.close()
s = json.load(open(a + "/site.json")); s["base"] = "http://localhost:" + port; s["env"]["DATABASE_URL"] = "sqlite:///" + b + "/site.db"
json.dump(s, open(b + "/site.json", "w")); json.dump(json.load(open(a + "/STATE.json")), open(b + "/STATE.json", "w"))
PY
fi
fuser -k $PORT/tcp 2>/dev/null || true; sleep .4
cd $TREE
eval "$(python3 -c "import json,shlex;e=json.load(open('$TO/site.json'))['env'];print(' '.join('export %s=%s;' % (k, shlex.quote(v)) for k, v in e.items()))")"
exec /tmp/skribl-venv/bin/python3 -m flask --app app run --no-reload --with-threads --port $PORT > $TO/server.log 2>&1
