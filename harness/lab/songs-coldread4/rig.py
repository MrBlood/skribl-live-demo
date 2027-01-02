"""Real servers (gunicorn, one process, eight threads, as Render runs them) of either tree on a PostgreSQL database of their own, and people on them over HTTP.
  newdb(label) -> url; migrate(tree, url); serve(tree, url, port, **env) -> Server; people(tree, url, handles) -> {handle: Who}
"""
import atexit, base64, http.client, io, json, os, random, struct, subprocess, sys, threading, time, uuid
COLD = "/tmp/claude-0/s/369627140072/scratchpad/coldread4-scripts"
CHANGE, LIVE, WORK = "/tmp/claude-0/s/369627140072/scratchpad/coldread4", "/tmp/claude-0/s/369627140072/scratchpad/coldread-live", COLD
PG = os.environ.get("RIG_PG", "postgresql://postgres@127.0.0.1:5570")
PY = "/tmp/skribl-venv/bin/python3"
import psycopg
KEY = "cold-read-rig-secret"
DBS = []

def newdb(label="rig"):
    name = f"c4_{label}_{uuid.uuid4().hex[:6]}"
    with psycopg.connect(PG + "/postgres", autocommit=True) as c:
        c.execute(f'create database "{name}"')
    DBS.append(name)
    return f"{PG}/{name}"

def dropdb(url):
    name = url.rsplit("/", 1)[1]
    with psycopg.connect(PG + "/postgres", autocommit=True) as c:
        c.execute(f'drop database if exists "{name}" with (force)')
    if name in DBS: DBS.remove(name)

@atexit.register
def _bye():
    if os.environ.get("KEEP"): return
    for s in list(SERVERS): s.stop()
    for n in list(DBS):
        try: dropdb(f"{PG}/{n}")
        except Exception: pass

def env_for(url, **more):
    e = dict(os.environ, DATABASE_URL=url, SECRET_KEY=KEY, SKRIBL_CSRF_PROTECT="1", SKRIBL_RATE_MAX_POSTS="1000000", SKRIBL_RATE_MAX_ATTEMPTS="1000000",
             SKRIBL_SOCIAL_HOME_HOSTS="localhost", BLOOBY_LOCK="0", SKRIBL_STAND_IN="0", PYTHONDONTWRITEBYTECODE="1", PATH="/tmp/skribl-venv/bin:" + os.environ["PATH"])
    e.update({k: str(v) for k, v in more.items()})
    return e

def migrate(tree, url, **more):
    r = subprocess.run([PY, "-m", "alembic", "upgrade", "head"], cwd=tree, env=env_for(url, **more), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    r = subprocess.run([PY, "-m", "alembic", "-c", tree + "/social/alembic.ini", "upgrade", "head"], cwd=tree, env=env_for(url, **more), capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-2000:]
    nolimits(url)

def nolimits(url):
    """The site's own tries-per-hour are not what is asked here: each is written down as yesterday's."""
    if not url.startswith("postgresql"): return
    q(url, "create or replace function f_yesterday() returns trigger language plpgsql as $$ begin new.created_at = now() - interval '1 day'; return new; end $$")
    q(url, "drop trigger if exists t_yesterday on social_rate_events"); q(url, "create trigger t_yesterday before insert on social_rate_events for each row execute function f_yesterday()")

def _small():
    """Half a processor and 512 MB, as the live plan gives the web service (Render Starter)."""
    for g in ("cpu", "memory"):
        with open(f"/sys/fs/cgroup/{g}/cold4_web/tasks", "w") as f: f.write(str(os.getpid()))

SERVERS = []
class Server:
    def __init__(self, tree, url, port, log=None, threads=8, **more):
        self.port, self.base, self.tree, self.url = port, f"http://localhost:{port}", tree, url
        self.log = open(log or f"{WORK}/logs/server_{port}.log", "w")
        self.p = subprocess.Popen([PY, "-m", "gunicorn", "-c", WORK + "/fast.conf.py", "app:app", "-b", f"127.0.0.1:{port}", "--threads", str(threads), "--log-level", "warning"], cwd=tree, env=env_for(url, **more), stdout=self.log, stderr=self.log, start_new_session=True, preexec_fn=_small if os.environ.get("SMALLWEB") else None)
        SERVERS.append(self)
        end = time.time() + 90
        while time.time() < end:
            try:
                if get(self, "/healthz")[0] in (200, 503): return
            except OSError: time.sleep(.2)
            assert self.p.poll() is None, open(self.log.name).read()[-3000:]
        raise SystemExit("server never answered")
    def workers(self):
        out = subprocess.run(["pgrep", "-P", str(self.p.pid)], capture_output=True, text=True).stdout.split()
        return [int(x) for x in out]
    def rss(self):
        t = 0
        for w in self.workers():
            try: t += int(next(l for l in open(f"/proc/{w}/status") if l.startswith("VmRSS")).split()[1]) // 1024
            except (OSError, StopIteration): pass
        return t
    def stop(self, sig=15):
        if self in SERVERS: SERVERS.remove(self)
        if self.p.poll() is None:
            try: os.killpg(self.p.pid, sig)
            except ProcessLookupError: pass
            try: self.p.wait(20)
            except subprocess.TimeoutExpired: os.killpg(self.p.pid, 9); self.p.wait(10)

def serve(tree, url, port, **more): return Server(tree, url, port, **more)

def raw(server, method, path, body=None, headers=None, timeout=120):
    c = http.client.HTTPConnection("127.0.0.1", server.port, timeout=timeout)
    h = {"Host": f"localhost:{server.port}", **(headers or {})}
    c.request(method, path, body=body, headers=h)
    r = c.getresponse()
    d = r.read()
    c.close()
    return r.status, dict(r.getheaders()), d

def get(server, path, headers=None, **k): return raw(server, "GET", path, headers=headers, **k)

ADDR = iter(range(1, 10 ** 7))
class Who:
    """Somebody signed in (or nobody: cookie None), asked over HTTP on whichever server."""
    def __init__(self, handle, pid=None, cookie=None, header=None, token=None, rowid=None):
        self.handle, self.pid, self.cookie, self.header, self.token, self.rowid = handle, pid, cookie, header, token, rowid
    def h(self, more=None, **kw):
        h = {}
        if self.cookie: h["Cookie"] = self.cookie
        if self.header: h[self.header] = self.token
        return {**h, **(more or {})}
    def get(self, server, path, more=None, **k): return raw(server, "GET", path, headers=self.h(more), **k)
    def ask(self, server, path, body, more=None, method="POST", **k):
        return raw(server, method, path, body=json.dumps(body).encode(), headers={**self.h(more), "Content-Type": "application/json"}, **k)
    def post(self, server, path, body, **k):
        s, h, d = self.ask(server, path, body, **k)
        try: return s, json.loads(d)
        except ValueError: return s, d[:300]

def people(tree, url, handles, admin=()):
    code = """
import json, os, sys, hmac, hashlib
sys.path.insert(0, os.getcwd())
from app import app, db
import social.security as security
from social.models import Person, new_person_id, utcnow
out = {}
with app.app_context():
    for h in json.loads(os.environ["HANDLES"]):
        p = Person(public_id=new_person_id(), handle=h, handle_key=h, display_name=h.title(), user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), is_admin=h in json.loads(os.environ["ADMINS"]))
        db.session.add(p); db.session.commit()
        out[h] = [p.id, p.public_id]
with app.test_request_context("/"):
    for h, v in out.items():
        sid = "rig-" + v[1][-12:]
        v += [security.COOKIE + "=" + security.site().serializer.dumps({"s": sid, "p": v[1], "g": 1}), security.CSRF_HEADER, security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())]
print("@@" + json.dumps(out))
"""
    r = subprocess.run([PY, "-c", code], cwd=tree, env=env_for(url, HANDLES=json.dumps(list(handles)), ADMINS=json.dumps(list(admin))), capture_output=True, text=True)
    assert "@@" in r.stdout, r.stderr[-3000:]
    got = json.loads(r.stdout.split("@@", 1)[1])
    return {h: Who(h, v[1], v[2], v[3], v[4], v[0]) for h, v in got.items()}

NOBODY = Who(None)

# ---- drawings -----------------------------------------------------------------
def wav(seed, n=60_000):
    pcm = random.Random(seed).randbytes(n)
    return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 22050, 1, 8) + b"data" + struct.pack("<I", n) + pcm
def mp3(seed, n=60_000, tag=b""):
    """Frames an MP3 begins with (MPEG1 layer III, 128k, 44.1), and noise after."""
    rnd = random.Random(seed); out = bytearray(tag)
    while len(out) < n: out += b"\xff\xfb\x90\x00" + rnd.randbytes(413)
    return bytes(out)
def m4a(seed, n=60_000):
    ftyp = struct.pack(">I", 20) + b"ftypM4A " + struct.pack(">I", 0) + b"M4A "
    body = random.Random(seed).randbytes(n)
    return ftyp + struct.pack(">I", 8 + len(body)) + b"mdat" + body
def url_of(raw_, kind="audio/wav"): return f"data:{kind};base64," + base64.b64encode(raw_).decode()
def tune(raw_, kind="audio/wav", **more): return {"data": url_of(raw_, kind), "name": "a song.wav", "trimStart": 0, "trimEnd": 2, **more}
from PIL import Image
def _png(w, h, col):
    b = io.BytesIO(); Image.new("RGB", (w, h), col).save(b, "PNG"); return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()
CARD = _png(1200, 630, "#ffffff")
def jpeg(seed, kb=300):
    """A photo of about so many kilobytes that does not compress."""
    rnd = random.Random(seed); side = int((kb * 1024 / 0.9) ** .5)
    im = Image.frombytes("RGB", (side, side), rnd.randbytes(side * side * 3)); b = io.BytesIO(); im.save(b, "JPEG", quality=50)
    return {"data": "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), "name": "t.jpg", "fit": "cover", "offset": {"x": .5, "y": .5}, "zoom": 1, "opacity": 1, "blur": 0}
def strokes(seed=0, n=120, col="#1f1b2e"):
    rnd = random.Random(seed); pts, t = [], 0
    for i in range(n):
        pts.append({"x": round(rnd.uniform(0, 816), 1), "y": round(rnd.uniform(0, 612), 1), "t": t, "color": col, "size": 7, **({"start": True} if i % 30 == 0 else {})}); t += 9
    return pts, [30] * (n // 30)
def page(seed=0, n=120, **more):
    p, g = strokes(seed, n); return {"strokes": p, "strokeGroups": g, "background": {"color": "#f6f2ea"}, **more}
def drawing(seed=0, n=120, music=None, photo=None, pages=None, **more):
    f = page(seed, n, **({"music": music} if music else {}), **({"photo": photo} if photo else {}))
    d = {"frames": [f] if pages is None else pages, "background": {"color": "#f6f2ea"}, "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "playbackMode": "replay" if pages is None else "flip", "version": 2, "schemaVersion": 2, "thumbnail": CARD}
    return {**d, **more}

def q(url, sql, *a):
    with psycopg.connect(url, autocommit=True) as c:
        r = c.execute(sql, a)
        return r.fetchall() if r.description else r.rowcount
def sid_of(url, pid): return q(url, "select skribl_id from social_posts where public_id = %s", pid)[0][0]
def newpost(server, who, payload, words="A drawing", **more):
    s, j = who.post(server, "/posts", {"words": words, "payload": payload, **more})
    assert s == 200 and isinstance(j, dict) and j.get("ok"), (s, j)
    return j["post"]
def orphans(url): return q(url, "select key, size from skribl_songs s where not exists (select 1 from skribl_post_media m where m.media_key = s.key)")
def dangling(url):
    """Drawings that name a song that is not there."""
    return q(url, "select m.post_id, m.media_key from skribl_post_media m where not exists (select 1 from skribl_songs s where s.key = m.media_key)")
def far():
    n = next(ADDR); return {"X-Forwarded-For": f"10.{n >> 16 & 255}.{n >> 8 & 255}.{n & 255}"}

import re
def skribl_token(server, who):
    """Skribl's own token for this browser: (the cookie, the header's value), as the Pad's page gives them."""
    s, h, d = who.get(server, "/skribl-pad")
    t = re.search(rb'SKRIBL_CSRF_TOKEN = "([^"]+)"', d).group(1).decode(); c = re.search(r"(skribl_csrf[^=]*=[^;]+)", h.get("Set-Cookie", "")).group(1)
    return c, t
def skribl(server, who, payload, method="POST", path="/api/skribls", **h):
    """Skribl's own routes, as the Pad asks them."""
    c, t = skribl_token(server, who)
    head = {"X-Skribl-CSRF": t, "Cookie": (who.cookie + "; " if who.cookie else "") + c, "Content-Type": "application/json", **h}
    s, h_, d = raw(server, method, path, json.dumps(payload).encode() if payload is not None else None, head)
    try: return s, json.loads(d)
    except ValueError: return s, d[:200]
def same_sound(d):
    """Every sound in an answer said the one way: its kind's own name, and what its bytes are."""
    import hashlib
    KIND = {"audio/mp3": "audio/mpeg", "audio/x-wav": "audio/wav", "audio/wave": "audio/wav", "audio/vnd.wave": "audio/wav", "audio/x-m4a": "audio/mp4", "audio/m4a": "audio/mp4"}
    def sung(m):
        v = json.loads(m.group(0)); head, _, b = v.strip().partition(","); k = head[5:].split(";")[0].lower()
        try: raw_ = base64.b64decode(b, validate=False)
        except ValueError: raw_ = b.encode()
        return json.dumps(["SOUND", KIND.get(k, k), head.count(";"), len(raw_), hashlib.sha256(raw_).hexdigest()]).encode()
    return re.sub(rb'"\\s*data:audio/[^"]*"', sung, d)
