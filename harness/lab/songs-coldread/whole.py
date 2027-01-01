"""Six people, each changing only what is theirs, others playing from addresses of their own, the button pressed, songs now and then left inside (a drawing from before): at the end, has every drawing the song its maker last gave it?"""
from lab import *
import collections, re, logging; logging.disable(logging.CRITICAL)
import social.accounts as acc
why = collections.Counter(); _r = acc._resting
def resting(j):
    from flask import request
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,64})", t)
    why[(request.path.rsplit("/", 1)[-1], m.group(1) if m else type(sys.exc_info()[1]).__name__ + " " + t[:90], w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
SEC = float(os.environ.get("SEC", "34")); SIZE = int(os.environ.get("SIZE", "500000"))
RAWS = [wav(f"q{i}", SIZE) for i in range(4)]; URLS = [url(r) for r in RAWS]
WHO = [juno, owner] + [person(h, h.title()) for h in ("ana", "ben", "cleo", "dot")]
want, lock, stat, stop = {}, threading.Lock(), collections.Counter(), time.time() + SEC
mine = {w[1]: [] for w in WHO}
def payload(k):
    d = drawing(lines=MINE)
    if k is not None: d["frames"][0]["music"] = tune(RAWS[k])
    return d
with inside():
    for i in range(36):
        w = WHO[i % 6]; pid = with_song(RAWS[i % 4], who=w, words=f"o{i}"); mine[w[1]].append(pid); want[pid] = i % 4
def maker(w):
    rnd = random.Random(w[1]); c = Asks(w)
    while time.time() < stop:
        op = rnd.choice(["post", "edit", "edit", "edit", "delete", "wrap", "studio"]); k = rnd.choice([0, 1, 2, 3, None]); pool = mine[w[1]]
        if op == "post" and len(pool) < 9:
            r = c.ask("/posts", {"words": "n", "payload": payload(k)})
            if r.status_code == 200: pid = r.get_json()["post"]; pool.append(pid); want[pid] = k
        elif op == "edit" and pool:
            pid = rnd.choice(pool); r = c.ask(f"/p/{pid}/edit", {"payload": payload(k)})
            if r.status_code == 200: want[pid] = k
        elif op == "delete" and len(pool) > 4:
            pid = rnd.choice(pool); r = c.ask(f"/p/{pid}/delete", {})
            if r.status_code == 200: pool.remove(pid); want.pop(pid, None)
        else: continue
        stat[(op, r.status_code)] += 1; time.sleep(rnd.uniform(0, .1))
def watcher(n):
    rnd = random.Random(n); c = app.test_client(); k = 0
    while time.time() < stop:
        k += 1; pids = list(want)
        got = one("select skribl_id from social_posts where public_id = ?", rnd.choice(pids)) if pids else None
        if not got: continue
        r = c.get(f"/api/skribls/{got[0]}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.{n}.{k % 250}.{k // 250 + 1}"}); stat[("play", r.status_code)] += 1
def presser():
    while time.time() < stop: stat[("button", Asks(owner).ask("/running/songs", {"after": 0}).status_code)] += 1; time.sleep(.5)
def before():
    rnd = random.Random(3)
    while time.time() < stop:
        with inside(): time.sleep(.25)
        time.sleep(rnd.uniform(.2, .8))
ts = [threading.Thread(target=maker, args=(w,)) for w in WHO] + [threading.Thread(target=watcher, args=(n,)) for n in range(1, 5)] + [*([] if SkriblSong is None else [threading.Thread(target=presser), threading.Thread(target=before)])]
[t.start() for t in ts]; [t.join() for t in ts]
print(dict(sorted(stat.items())))
for k, v in why.most_common(): print("   ", v, k)
if SkriblSong is None: N.SRV.shutdown(); raise SystemExit
wrong = []
for pid, k in want.items():
    sid = one("select skribl_id from social_posts where public_id = ?", pid); j = Asks(None).c.get(f"/api/skribls/{sid[0]}", base_url=BASE).get_json(silent=True) if sid else None
    m = (((j or {}).get("skribl") or {}).get("frames") or [{}])[0].get("music") or {}
    if (m.get("data") or None) != (URLS[k] if k is not None else None): wrong.append((pid, k, str(m.get("data"))[:30]))
print(len(want), "drawings at the end, with another song than their maker last gave them:", wrong); print("songs held by nobody:", len(orphans()))
bad = [pub for i, pub, pj in rows("select id, public_id, cast(payload_json as text) from skribl_posts") if not set(re.findall(r"/media/([0-9a-f]{64}\.\w+)", pj)) <= {k for (k,) in rows("select media_key from skribl_post_media m join skribl_songs s on s.key = m.media_key where post_id = ?", i)}]
print("naming a song that isn't there or isn't theirs:", bad); N.SRV.shutdown()
