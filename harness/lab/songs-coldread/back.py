"""Gone back two: the version before both steps, started the way a start is, over a database the second step has put songs in."""
from lab import *
import subprocess, urllib.request, urllib.error, socket
import logging; logging.disable(logging.CRITICAL)
env = dict(os.environ, DATABASE_URL=OWN.url); env.pop("SKRIBL_SONGS_ONCE", None)
def alembic(tree, *a):
    r = subprocess.run([sys.executable, "-B", "-m", "alembic", *a], cwd=tree, env=env, capture_output=True, text=True, timeout=60); return r.returncode, (r.stdout + r.stderr).strip().splitlines()[-1:]
print("stamp, as the second step leaves it:", alembic(TREE, "stamp", "head"))
a = wav("kept"); pid = with_song(a); sid = sid_of(pid)
base = os.environ["OTHER"]
print("the version before, `alembic upgrade head`:", alembic(base, "upgrade", "head"))
with socket.socket() as s: s.bind(("127.0.0.1", 0)); PORT = s.getsockname()[1]
child = subprocess.Popen([sys.executable, "serve.py", base, str(PORT)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def ask(path, body=None, who=juno):
    h = {"Content-Type": "application/json", "Cookie": f"{N.security.COOKIE}={N.cookie(who)}", **Asks(who).h}
    req = urllib.request.Request(f"http://localhost:{PORT}{path}", data=json.dumps(body).encode() if body is not None else None, headers=h)
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()
try:
    for _ in range(100):
        try: urllib.request.urlopen(f"http://localhost:{PORT}/healthz", timeout=2); break
        except Exception: time.sleep(.2)
    st, b = ask(f"/api/skribls/{sid}?for=edit"); m = json.loads(b)["skribl"]["frames"][0]["music"]; print("its song there:", st, m["data"][:40], "| asked for by that address:", ask(m["data"])[0])
    d = drawing(lines=MINE); d["frames"][0]["music"] = m
    print("its maker changes a line, the song sent back as it was handed:", ask(f"/p/{pid}/edit", {"payload": d})[0], "| without it:", ask(f"/p/{pid}/edit", {"payload": drawing(lines=MINE)})[0])
    print("songs held by nobody after that:", len(orphans()))
finally:
    child.terminate(); child.wait(10); N.SRV.shutdown()
