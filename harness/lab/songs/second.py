"""A Flip from before with two songs, the second in URL-safe letters: moved by the tree's code, and by it with my break N4 (only the first is asked). Is the second what it was?"""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
from base import fresh
for tree in (CHANGE, HERE + "/mine/mut/c"):
    url = fresh("second"); a = wav("first", 60_000); b = next(w for w in (wav(f"second {k}", 60_000) for k in range(200)) if sum(base64.urlsafe_b64encode(w).count(c) for c in (b"-", b"_")) % 4 == 0); odd = "data:audio/wav;base64," + base64.urlsafe_b64encode(b).decode()
    p = {"frames": [page(1, 60, music=tune(a)), page(2, 60, music={"data": odd, "name": "b"})], "version": 2, "schemaVersion": 2}
    q(url, "insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total) values ('twosongs0001', '', %s, true, %s, now(), 'public', 0)", json.dumps(p), "x" * 64)
    code = "import os, sys; sys.path.insert(0, os.getcwd())\nfrom app import app, db\nimport skribl.storage as st; st.LOG = float('inf')\nfrom skribl import put_songs_away\nwith app.test_request_context(): print(put_songs_away(commit=db.session.commit))"
    r = subprocess.run([PY, "-c", code], cwd=tree, env=env_for(url), capture_output=True, text=True); print(tree[-12:], r.stdout.strip() or r.stderr[-300:])
    d = q(url, "select payload_json -> 'frames' -> 1 -> 'music' ->> 'data' from skribl_posts where public_id = 'twosongs0001'")[0][0]
    if d.startswith("data:"): print("   the second is where it was, to the letter:", d == odd)
    else: k = q(url, "select data from skribl_songs where key = %s", d.rsplit("/", 1)[1])[0][0]; print("   the second is now", len(k), "bytes where it was", len(b), "; the same sound:", bytes(k) == b)
    dropdb(url)
