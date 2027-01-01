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
WHO = [juno, kit, owner, person("ana", "Ana A"), person("ben", "Ben B"), person("cleo", "Cleo C")]
mine = {w[1]: [] for w in WHO}; lock = threading.Lock(); gone = []
with inside():
    for i in range(36):
        w = WHO[i % 6]; mine[w[1]].append(with_song(RAWS[i % 3], who=w, words=f"older {i}"))
stat = collections.Counter(); slow = []; T0 = time.time(); stop = T0 + SEC
def go(rnd, ops, who):
    for _once in (1,):
        op = rnd.choice(ops); threading.current_thread().op = op
        w = rnd.choice(who); raw = rnd.choice(RAWS); c = Asks(w); t = time.time(); r = None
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

WRITES = os.environ.get("WRITES", "post,edit_same,edit_same,edit_other,edit_none,delete,back").split(",")
def own_hand(w):
    def run():
        global WHO
        rnd = random.Random(w[1]); me = threading.current_thread()
        while time.time() < stop:
            me.ops, me.who = WRITES, [w]
            go(rnd, me.ops, me.who)
            time.sleep(rnd.uniform(0, float(os.environ.get("REST", ".15"))))
    return run
def watcher(k):
    def run():
        rnd = random.Random(k)
        while time.time() < stop:
            go(rnd, ["play"], WHO)
            time.sleep(rnd.uniform(0, float(os.environ.get("REST", ".15"))))
    return run
def presser():
    rnd = random.Random(5)
    while time.time() < stop:
        go(rnd, ["button"], [owner]); time.sleep(.2)
ts = [threading.Thread(target=own_hand(w)) for w in WHO] + [threading.Thread(target=watcher(k)) for k in range(int(os.environ.get("WATCHERS", "6")))] + ([threading.Thread(target=presser)] if os.environ.get("BUTTON", "1") == "1" else [])
def unmoved():
    """Some of everybody's put back as they were before: their songs inside."""
    while time.time() < stop:
        time.sleep(1.5)
        try:
            with app.app_context():
                for p in db.session.execute(sa.select(SkriblPost).where(SkriblPost.has_audio.is_(True)).order_by(sa.func.random()).limit(4).with_for_update(skip_locked=True)).scalars().all():
                    from skribl.describing import with_songs
                    p.payload_json = with_songs(p.payload_json)
                    keys = [k for (k,) in db.session.execute(sa.select(SkriblPostMedia.media_key).where(SkriblPostMedia.post_id == p.id))]
                    db.session.execute(sa.delete(SkriblPostMedia).where(SkriblPostMedia.post_id == p.id)); db.session.flush()
                    STORE.let_go(keys)
                db.session.commit()
        except Exception as e:
            pass
if SkriblSong is not None and os.environ.get("UNMOVE", "0") == "1": ts.append(threading.Thread(target=unmoved))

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
