"""Many hands at once on a few drawings and a few songs: what is refused, and what is left behind."""
from lab import *
import collections, traceback
import social.accounts as acc
SEC = float(os.environ.get("SEC", "35")); SIZE = int(os.environ.get("SIZE", "600000")); HANDS = int(os.environ.get("HANDS", "7"))
OPS = os.environ.get("OPS", "post,edit_same,edit_other,edit_none,delete,play,play,play,back,button").split(",")
errs = collections.Counter(); first = {}
_r = acc._resting
def resting(j):
    e = sys.exc_info(); s = str(e[1]).replace("\n", " ")
    import re as _re
    m = _re.search(r"\(psycopg\.errors\.(\w+)\)", s); w = _re.search(r"\[SQL: (.{0,70})", s)
    errs[(threading.current_thread().op, m.group(1) if m else e[0].__name__, w.group(1) if w else s[:80])] += 1
    return _r(j)
acc._resting = resting
import logging; logging.disable(logging.CRITICAL)
RAWS = [wav(f"s{i}", SIZE) for i in range(3)]
kit = person("kit", "Kit Vale")
WHO = [juno, kit, owner]
mine = {w[1]: [] for w in WHO}; lock = threading.Lock(); gone = []
with inside():
    for i in range(24):
        w = WHO[i % 3]; mine[w[1]].append(with_song(RAWS[i % 3], who=w, words=f"older {i}"))
stat = collections.Counter(); slow = []; T0 = time.time(); stop = T0 + SEC
def hand(k):
    rnd = random.Random(k * 7919)
    while time.time() < stop:
        op = rnd.choice(OPS); threading.current_thread().op = op
        w = rnd.choice(WHO); raw = rnd.choice(RAWS); c = Asks(w); t = time.time(); r = None
        with lock: pool = list(mine[w[1]]); every = [(x, p) for x in WHO for p in mine[x[1]]]
        try:
            if op == "post":
                if len(every) > 40: continue
                p = drawing(); p["frames"][0]["music"] = tune(raw)
                r = c.ask("/posts", {"words": "n", "payload": p})
                if r.status_code == 200:
                    with lock: mine[w[1]].append(r.get_json()["post"])
            elif op.startswith("edit"):
                if not pool: continue
                pid = rnd.choice(pool); d = drawing(lines=MINE)
                if op != "edit_none": d["frames"][0]["music"] = tune(raw)
                r = c.ask(f"/p/{pid}/edit", {"payload": d})
            elif op == "delete":
                if len(pool) < 3: continue
                pid = rnd.choice(pool)
                r = c.ask(f"/p/{pid}/delete", {})
                if r.status_code == 200:
                    with lock:
                        if pid in mine[w[1]]: mine[w[1]].remove(pid)
            elif op == "play":
                x, pid = rnd.choice(every); got = one("select skribl_id from social_posts where public_id = ?", pid)
                if not got or not got[0]: continue
                r = c.c.get(f"/api/skribls/{got[0]}", base_url=BASE)
            elif op == "back":
                if len(every) > 40: continue
                x, pid = rnd.choice(every)
                r = c.ask("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=MINE)})
                if r.status_code == 200:
                    with lock: mine[w[1]].append(r.get_json()["post"])
            elif op == "button":
                r = Asks(owner).ask("/running/songs", {"after": 0})
            elif op == "old":
                if len(every) > 40: continue
                with lock:
                    pass
                with app.test_request_context("/", base_url=BASE):
                    pass
                continue
        except Exception as e:
            stat[(op, type(e).__name__)] += 1; first.setdefault(type(e).__name__, traceback.format_exc()); continue
        if r is not None:
            j = r.get_json(silent=True) if r.status_code >= 400 else None
            stat[(op, r.status_code, (j or {}).get("error", "") if isinstance(j, dict) else "")] += 1
            if time.time() - t > 2: slow.append((op, r.status_code, round(time.time() - t, 2)))
ts = [threading.Thread(target=hand, args=(k,)) for k in range(HANDS)]
[t.start() for t in ts]; [t.join() for t in ts]
for k, v in sorted(stat.items(), key=str): print(v, k)
print("why refused:"); [print(" ", v, k) for k, v in errs.most_common(20)]
print("slow", sorted(slow, key=lambda s: -s[2])[:8], len(slow))
for k, v in list(first.items())[:3]: print("----", k); print("\n".join(l[:200] for l in v.splitlines()[-14:]))
if SkriblSong is None: N.SRV.shutdown(); raise SystemExit
print("songs", rows("select substr(key,1,8), size from skribl_songs"), "orphans", orphans())
bad = []
for pid, pub, pj in rows("select id, public_id, cast(payload_json as text) from skribl_posts"):
    ks = {k for (k,) in rows("select media_key from skribl_post_media where post_id = ?", pid)}
    import re
    named = set(re.findall(r"/media/([0-9a-f]{64}\.\w+)", pj)); there = {k for (k,) in rows("select key from skribl_songs")}
    if not named <= there or named != ks: bad.append((pub, sorted(x[:8] for x in named), sorted(x[:8] for x in ks), "data:audio" in pj))
print("drawings whose song, its row and its name don't agree:", bad)
N.SRV.shutdown()
