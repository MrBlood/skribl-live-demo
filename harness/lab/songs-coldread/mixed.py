"""Two versions serving one database, as for the minute of a deploy: every request of a crowd goes to one or the other by chance. Each person changes only what is theirs. What is refused, and has every drawing what its maker last gave it?"""
from lab import *
import collections, re, subprocess, urllib.request, urllib.error, socket, logging; logging.disable(logging.CRITICAL)
OTHER = os.environ["OTHER"]; SEC = float(os.environ.get("SEC", "26")); SIZE = int(os.environ.get("SIZE", "400000")); BTN = os.environ.get("BTN", "0") == "1"
with socket.socket() as s: s.bind(("127.0.0.1", 0)); PORT = s.getsockname()[1]
env = dict(os.environ, DATABASE_URL=OWN.url, SKRIBL_TRUSTED_PROXIES="1"); env.pop("SKRIBL_SONGS_ONCE", None)
if os.environ.get("OTHER_ONCE"): env["SKRIBL_SONGS_ONCE"] = os.environ["OTHER_ONCE"]
child = subprocess.Popen([sys.executable, "serve.py", OTHER, str(PORT)], env=env, stdout=subprocess.DEVNULL, stderr=open("mixed.err", "w"))
RAWS = [wav(f"mx{i}", SIZE) for i in range(4)]; URLS = [url(r) for r in RAWS]
WHO = [juno, owner] + [person(h, h.title()) for h in ("ana", "ben", "cleo", "dot")]
class R_:
    def __init__(self, code, data): self.status_code, self.data = code, data
    def json(self):
        try: return json.loads(self.data)
        except Exception: return None
def req(where, who, method, path, body=None, ip=None):
    a = Asks(who)
    if where == "here":
        kw = {"base_url": BASE, **({"environ_base": {"REMOTE_ADDR": ip}} if ip else {})}
        r = a.c.post(path, json=body, headers=a.h, **kw) if method == "POST" else a.c.get(path, **kw); return R_(r.status_code, r.get_data())
    h = {"Content-Type": "application/json", **a.h, **({"Cookie": f"{N.security.COOKIE}={N.cookie(who)}"} if who else {}), **({"X-Forwarded-For": ip} if ip else {})}
    q = urllib.request.Request(f"http://localhost:{PORT}{path}", data=json.dumps(body).encode() if body is not None else None, headers=h, method=method)
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a_, **k_): return None
    try:
        with urllib.request.build_opener(NoRedirect).open(q, timeout=30) as r: return R_(r.status, r.read())
    except urllib.error.HTTPError as e: return R_(e.code, e.read())
try:
    for _ in range(100):
        try: urllib.request.urlopen(f"http://localhost:{PORT}/healthz", timeout=2); break
        except Exception: time.sleep(.2)
    want, stat, stop = {}, collections.Counter(), time.time() + SEC; mine = {w[1]: [] for w in WHO}
    def payload(k):
        d = drawing(lines=MINE)
        if k is not None: d["frames"][0]["music"] = tune(RAWS[k])
        return d
    with inside():
        for i in range(30): w = WHO[i % 6]; pid = with_song(RAWS[i % 4], who=w, words=f"o{i}"); mine[w[1]].append(pid); want[pid] = i % 4
    def maker(w):
        rnd = random.Random(w[1] + os.environ.get("SEED", ""))
        while time.time() < stop:
            op = rnd.choice(["post", "edit", "edit", "edit", "delete"]); k = rnd.choice([0, 1, 2, 3, None]); pool = mine[w[1]]; at = rnd.choice(["here", "there"])
            if op == "post" and len(pool) < 8:
                r = req(at, w, "POST", "/posts", {"words": "n", "payload": payload(k)})
                if r.status_code == 200: pid = r.json()["post"]; pool.append(pid); want[pid] = k
            elif op == "edit" and pool:
                pid = rnd.choice(pool); r = req(at, w, "POST", f"/p/{pid}/edit", {"payload": payload(k)})
                if r.status_code == 200: want[pid] = k
            elif op == "delete" and len(pool) > 3:
                pid = rnd.choice(pool); r = req(at, w, "POST", f"/p/{pid}/delete", {})
                if r.status_code == 200: pool.remove(pid); want.pop(pid, None)
            else: continue
            stat[(op, at, r.status_code)] += 1; time.sleep(rnd.uniform(0, .1))
    def watcher(n):
        rnd = random.Random(n); k = 0
        while time.time() < stop:
            k += 1; at = rnd.choice(["here", "there"]); pids = list(want); got = one("select skribl_id from social_posts where public_id = ?", rnd.choice(pids))
            if got: stat[("play", at, req(at, None, "GET", f"/api/skribls/{got[0]}", ip=f"10.{n}.{k % 250}.{k // 250 + 1}").status_code)] += 1
    def presser():
        while time.time() < stop: stat[("button", "here", Asks(owner).ask("/running/songs", {"after": 0}).status_code)] += 1; time.sleep(.6)
    ts = [threading.Thread(target=maker, args=(w,)) for w in WHO] + [threading.Thread(target=watcher, args=(n,)) for n in range(1, 5)] + ([threading.Thread(target=presser)] if BTN else [])
    [t.start() for t in ts]; [t.join() for t in ts]
    print(TREE.rsplit("/", 1)[-1], "here,", OTHER.rsplit("/", 1)[-1], "there:", {f"{a} {b} {c}": n for (a, b, c), n in sorted(stat.items())})
    w = {op: sum(n for (a, b, c), n in stat.items() if a == op) for op in ("post", "edit", "delete")}; print("   writes", sum(w.values()), "refused", sum(n for (a, b, c), n in stat.items() if a in w and c != 200))
    for at in ("here", "there"):
        wrong = []
        for pid, k in want.items():
            sid = one("select skribl_id from social_posts where public_id = ?", pid); j = req(at, None, "GET", f"/api/skribls/{sid[0]}").json() if sid else None
            m = (((j or {}).get("skribl") or {}).get("frames") or [{}])[0].get("music") or {}
            if (m.get("data") or None) != (URLS[k] if k is not None else None): wrong.append((pid, k, str(m.get("data"))[:24]))
        print("   asked", at + ":", len(want), "drawings, wrong:", wrong)
    loose = [r[0] for r in rows("select public_id from skribl_posts where replaced_by is null") if not one("select 1 from social_posts where skribl_id = ?", r[0])]
    print("   drawings in no post:", len(loose), "| songs nobody holds:", len(orphans()))
finally:
    child.terminate(); child.wait(10); N.SRV.shutdown()
