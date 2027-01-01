"""The chain for real, on a database of its own: the version before brings it up; this one's `alembic upgrade head`; the version before put back over it (empty, and with a song there); and this one served on a database its migration has not reached."""
import os, subprocess, sys, psycopg, json, time
PY, S = "/tmp/skribl-venv/bin/python3", "/tmp/claude-0/s/530479438032/scratchpad"; ADMIN = "postgresql://postgres@127.0.0.1:5433/postgres"; DB = f"own_coldsongs_{os.getpid()}"; URL = f"postgresql://postgres@127.0.0.1:5433/{DB}"
def adm(q):
    with psycopg.connect(ADMIN, autocommit=True) as c: c.execute(q)
def q(s):
    with psycopg.connect(URL, autocommit=True) as c: r = c.execute(s); return r.fetchall() if r.description else None
def chain(tree, *cmd):
    r = subprocess.run([PY, "-B", "-m", "alembic", *cmd], cwd=f"{S}/{tree}", env=dict(os.environ, DATABASE_URL=URL, PYTHONDONTWRITEBYTECODE="1", SECRET_KEY="x"), capture_output=True, text=True, timeout=120)
    t = (r.stdout + r.stderr).strip().splitlines(); return r.returncode, (t[-1] if t else "")[:150]
RUN = r'''
import sys, os, json, logging; sys.path.insert(0, sys.argv[1]); logging.disable(logging.CRITICAL)
import app as A, re, base64, struct
c = A.app.test_client(); B = "http://localhost"
def wav(n=9000): return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 22050, 1, 8) + b"data" + struct.pack("<I", n) + os.urandom(n)
t = re.search(r"skribl_csrf=([^;]+)", " ".join(c.get("/skribl-pad", base_url=B).headers.getlist("Set-Cookie"))); h = {"X-Skribl-CSRF": t.group(1)} if t else {}
d = "data:audio/wav;base64," + base64.b64encode(wav()).decode()
p = {"frames": [{"strokes": [{"x": 1, "y": 1, "t": 0, "color": "#111111", "size": 5, "start": True}, {"x": 9, "y": 9, "t": 9, "color": "#111111", "size": 5}], "strokeGroups": [2], "music": {"data": d, "name": "x.wav"}}], "canvasSize": {"cssWidth": 800, "cssHeight": 600}, "version": 2, "schemaVersion": 2, "visibility": "unlisted", "playbackMode": "replay"}
r = c.post("/api/skribls", json=p, headers=h, base_url=B); j = r.get_json(); out = {"healthz": c.get("/healthz", base_url=B).status_code, "posted": r.status_code}
if r.status_code == 201:
    def song(i):
        r_ = c.get("/api/skribls/" + i, base_url=B); g = ((r_.get_json(silent=True) or {}).get("skribl") or {}); m = ((g.get("frames") or [{}])[0].get("music") or g.get("music") or {}).get("data")
        return True if m == d else [r_.status_code, str(m)[:40], len(str(m)), len(d)]
    out["plays with its song"] = song(j["id"])
    k = c.put("/api/skribls/" + j["id"], json={"payload": p, "deleteToken": j["deleteToken"]}, headers=h, base_url=B); kj = k.get_json(silent=True) or {}; out["changed"] = [k.status_code, kj.get("error"), song(kj["id"]) if kj.get("id") else None]
    if sys.argv[2] == "delete": out["deleted"] = c.delete("/api/skribls/" + (kj.get("id") or j["id"]), json={"deleteToken": j["deleteToken"]}, headers=h, base_url=B).status_code
print(json.dumps(out))
'''
def serve(tree, what="delete", **env):
    r = subprocess.run([PY, "-B", "-c", RUN, f"{S}/{tree}", what], cwd=f"{S}/coldread", env=dict(os.environ, DATABASE_URL=URL, SECRET_KEY="x", SKRIBL_STAND_IN="0", SKRIBL_CSRF_PROTECT="1", PYTHONDONTWRITEBYTECODE="1", **env), capture_output=True, text=True, timeout=120)
    t = r.stdout.strip().splitlines(); return t[-1] if t and t[-1].startswith("{") else (r.stderr.strip().splitlines() or ["?"])[-1][:200]
adm(f'create database "{DB}"')
try:
    print("the version before, brought up:", chain("reader", "upgrade", "head")); print("   at", q("select version_num from alembic_version"), "the site:", chain("reader", "-c", "social/alembic.ini", "upgrade", "head")[0])
    print("this version served before its migration:", serve("first"), "| with songs asked to be put there:", serve("first", SKRIBL_SONGS_ONCE="1"))
    print("this version's upgrade:", chain("first", "upgrade", "head"), q("select version_num from alembic_version"), "songs:", q("select count(*) from skribl_songs"))
    print("the version before, beside it, and live:", serve("reader"), "|", serve("reader-base"))
    print("PUT BACK, the table empty: upgrade head by the version before:", chain("reader", "upgrade", "head"), "| by live:", chain("reader-base", "upgrade", "head"), "| served:", serve("reader"))
    print("this version again:", chain("first", "upgrade", "head"), serve("first"))
    print("with a song there (SKRIBL_SONGS_ONCE=1, left up):", serve("first", "keep", SKRIBL_SONGS_ONCE="1"), "songs:", q("select count(*) from skribl_songs"), "| this version's downgrade:", chain("first", "downgrade", "-1"), "songs still:", q("select count(*) from skribl_songs"))
    print("   this version with the switch off again, over it:", serve("first"), "songs:", q("select count(*) from skribl_songs"))
finally: adm(f'drop database "{DB}" with (force)')
