"""The way back: songs put away by the second step, then the first step started in its place on the same database: every drawing's song still in the answer?  wayback.py SONGS SONGSIN"""
import base64, hashlib, json, os, random, struct, subprocess, sys, tempfile, time, urllib.request
one, two = sys.argv[1:3]; d = tempfile.mkdtemp()
sys.path[:0] = [one + "/harness"]
import owndb
own = owndb.fresh(d + "/t.db"); env = dict(os.environ, DATABASE_URL=own.url, SECRET_KEY="x", BLOOBY_LOCK="0", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000", SKRIBL_CSRF_PROTECT="0"); env.pop("SKRIBL_SONGS_ONCE", None)
def wav(seed, n=300_000):
    pcm = random.Random(seed).randbytes(n); return "data:audio/wav;base64," + base64.b64encode(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 44100, 88200, 2, 16) + b"data" + struct.pack("<I", n) + pcm).decode()
def serve(tree, port):
    subprocess.run([sys.executable, "-c", "from app import app, db\nwith app.app_context(): db.create_all()"], cwd=tree, env=env, check=True, capture_output=True)
    p = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--no-reload", "--with-threads", "--port", str(port)], cwd=tree, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(80):
        try: urllib.request.urlopen(f"http://127.0.0.1:{port}/skribl-pad", timeout=2); break
        except Exception: time.sleep(.25)
    return p
def ask(port, path, body=None):
    r = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=json.dumps(body).encode() if body is not None else None, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=20) as f: return json.loads(f.read() or b"{}")
def song(j):
    s = j["skribl"]; return hashlib.sha256((s["frames"][0].get("music") or s.get("music") or {"data": ""})["data"].encode()).hexdigest()[:12]
def draw(i): return {"version": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "visibility": "public", "frames": [{"strokes": [{"x": 10 + k, "y": 20 + k, "t": k * 16, "color": "#7c5cff", "size": 5, **({"start": True} if not k else {})} for k in range(40)], "strokeGroups": [40], "music": {"data": wav(i % 3), "name": "a.wav"}}]}
def kept(): return own.connect().execute("select count(*) from skribl_songs").fetchone()[0], own.connect().execute("select count(*) from skribl_posts where length(cast(payload_json as text)) > 300000").fetchone()[0]
want = [hashlib.sha256(wav(i % 3).encode()).hexdigest()[:12] for i in range(9)]; ids = []
p = serve(one, 5021); ids += [ask(5021, "/api/skribls", draw(i))["id"] for i in range(3)]; print("the first step: three posted; songs kept apart, drawings with one inside:", kept()); p.terminate(); p.wait()
p = serve(two, 5022); ids += [ask(5022, "/api/skribls", draw(i))["id"] for i in range(3, 6)]; got = [song(ask(5022, "/api/skribls/" + i)) for i in ids]; print("the second in its place: three more, and all six played right:", got == want[:6], kept()); p.terminate(); p.wait()
p = serve(one, 5023); got = [song(ask(5023, "/api/skribls/" + i)) for i in ids]; ids += [ask(5023, "/api/skribls", draw(i))["id"] for i in range(6, 9)]; print("back to the first: all six still have their songs:", got == want[:6], "; three more:", kept()); p.terminate(); p.wait()
p = serve(two, 5024); got = [song(ask(5024, "/api/skribls/" + i)) for i in ids]; print("and the second again: all nine:", got == want, kept()); p.terminate(); p.wait()
