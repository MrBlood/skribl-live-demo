"""The deploy's minute: the second step answers one request and the first step the next, on one database. Somebody plays an older drawing (second step) as its maker takes it back, or changes it (first step)."""
from lab import *
import subprocess, urllib.request, urllib.error, socket, collections
import logging; logging.disable(logging.CRITICAL)
OTHER = os.environ.get("OTHER", "/tmp/claude-0/s/642407649465/scratchpad/songs"); ACT = os.environ.get("ACT", "delete"); SIZE = int(os.environ.get("SIZE", "3000000"))
with socket.socket() as s: s.bind(("127.0.0.1", 0)); PORT = s.getsockname()[1]
env = dict(os.environ, DATABASE_URL=OWN.url); env.pop("SKRIBL_SONGS_ONCE", None)
child = subprocess.Popen([sys.executable, "serve.py", OTHER, str(PORT)], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
def other(who, path, body):
    a = Asks(who); ck = security_cookie(who)
    h = {"Content-Type": "application/json", "Cookie": f"{N.security.COOKIE}={ck}", "Host": f"localhost:{PORT}", **a.h}
    req = urllib.request.Request(f"http://localhost:{PORT}{path}", data=json.dumps(body).encode(), headers=h)
    try:
        with urllib.request.urlopen(req, timeout=20) as r: return r.status
    except urllib.error.HTTPError as e: return e.code
def security_cookie(who): return N.cookie(who)
try:
    for _ in range(100):
        try: urllib.request.urlopen(f"http://localhost:{PORT}/healthz", timeout=2); break
        except Exception: time.sleep(.2)
    said = collections.Counter(); left = 0; t00 = time.time(); n = 0
    while time.time() - t00 < float(os.environ.get("SEC", "25")):
        n += 1; a = wav(f"deploy {n}", SIZE)
        with inside(): pid = with_song(a)
        sid = sid_of(pid); out = {}; go = threading.Barrier(2); wait = float(os.environ.get("WAIT", ".6"))
        plain = {"payload": drawing(lines=MINE)}
        def play(): go.wait(); out["play"] = Asks(owner).c.get(f"/api/skribls/{sid}", base_url=BASE).status_code
        def act(): go.wait(); time.sleep(wait); out["act"] = other(juno, f"/p/{pid}/{ACT}", {} if ACT == "delete" else plain)
        ts = [threading.Thread(target=f) for f in (play, act)]; [t.start() for t in ts]; [t.join() for t in ts]
        key = name(a); song = one("select count(*) from skribl_songs where key = ?", key)[0]; held = one("select count(*) from skribl_post_media where media_key = ?", key)[0]
        row = one("select length(cast(payload_json as text)), replaced_by from skribl_posts where public_id = ?", sid)
        heard = Asks(None).c.get("/media/" + key, base_url=BASE).status_code
        said[(out["play"], out["act"], "song left" if song else "no song", f"held by {held}", "row " + (str(row[0]) if row else "gone"), f"heard at its address: {heard}")] += 1
    print(n, "goes at:", ACT, "on the first step, as it is played on the second")
    for k, v in said.most_common(): print("  ", v, k)
    print("orphans:", len(orphans()))
finally:
    child.terminate(); child.wait(10); N.SRV.shutdown()
