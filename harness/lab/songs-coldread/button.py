"""The button pressed as its page presses it, over older drawings with a few songs among them, while five people each do one ordinary thing at a time. Nothing held, nothing forced."""
from lab import *
import collections, re as _re
import social.accounts as acc
SIZE = int(os.environ.get("SIZE", "2500000")); MANY = int(os.environ.get("MANY", "40")); SONGS = int(os.environ.get("SONGS", "4"))
ACTS = os.environ.get("ACTS", "edit_same,edit_same,delete,back,play,edit_other").split(",")
errs = collections.Counter(); _r = acc._resting
def resting(j):
    e = sys.exc_info(); s = str(e[1]).replace("\n", " ")
    m = _re.search(r"\(psycopg\.errors\.(\w+)\)", s); w = _re.search(r"\[SQL: (.{0,60})", s)
    errs[(getattr(threading.current_thread(), "op", "?"), m.group(1) if m else e[0].__name__, w.group(1) if w else s[:80])] += 1
    return _r(j)
acc._resting = resting
import logging; logging.disable(logging.CRITICAL)
RAWS = [wav(f"b{i}", SIZE) for i in range(SONGS)]
WHO = [juno, person("ana", "Ana A"), person("ben", "Ben B"), person("cleo", "Cleo C"), person("dot", "Dot D")]
mine = {w[1]: [] for w in WHO}; song_of = {}
t = time.time()
with inside():
    for i in range(MANY):
        w = WHO[i % 5]; pid = with_song(RAWS[i % SONGS], who=w, words=f"older {i}"); mine[w[1]].append(pid); song_of[pid] = i % SONGS
print("made", MANY, round(time.time() - t, 1), "s")
stat, slow, done, lat = collections.Counter(), [], threading.Event(), collections.defaultdict(list)
def press():
    me = threading.current_thread(); me.op = "button"; at, said = 0, []
    while True:
        t = time.time(); r = Asks(owner).ask("/running/songs", {"after": at}); j = r.get_json(silent=True) or {}
        said.append((r.status_code, j.get("moved"), j.get("left"), j.get("more"), round(time.time() - t, 2)))
        if r.status_code != 200: break
        at = j["after"]
        if not j["more"]: break
    t = time.time(); r = Asks(owner).ask("/running/songs", {"tidy": True}); said.append(("tidy", r.get_json(silent=True), round(time.time() - t, 2)))
    press.said = said; done.set()
def live(w):
    me = threading.current_thread(); rnd = random.Random(w[1] + os.environ.get("SEED", "")); c = Asks(w)
    while not done.is_set():
        op = me.op = rnd.choice(ACTS); t = time.time(); pool = mine[w[1]]
        every = [p for x in WHO for p in mine[x[1]]]
        if op.startswith("edit"):
            pid = rnd.choice(pool); d = drawing(lines=MINE); d["frames"][0]["music"] = tune(RAWS[song_of[pid] if op == "edit_same" else rnd.randrange(SONGS)])
            r = c.ask(f"/p/{pid}/edit", {"payload": d})
        elif op == "delete":
            if len(pool) < 3: continue
            pid = rnd.choice(pool); r = c.ask(f"/p/{pid}/delete", {})
            if r.status_code == 200: pool.remove(pid)
        elif op == "back":
            r = c.ask("/posts", {"words": "", "draw_back": rnd.choice(every), "payload": drawing(lines=MINE)})
        else:
            got = one("select skribl_id from social_posts where public_id = ?", rnd.choice(every))
            if not got: continue
            r = c.c.get(f"/api/skribls/{got[0]}", base_url=BASE)
        j = r.get_json(silent=True) if r.status_code >= 400 else {}
        stat[(op, r.status_code, (j or {}).get("error", ""))] += 1; lat[op].append(round(time.time() - t, 2))
        time.sleep(rnd.uniform(0, .25))
ts = [threading.Thread(target=press)] + [threading.Thread(target=live, args=(w,)) for w in WHO]
[t.start() for t in ts]; [t.join() for t in ts]
print("the button:", press.said)
for k, v in sorted(stat.items(), key=str): print(v, k)
print("why:", *errs.items(), sep="\n  ")
print("longest wait, by what:", {k: max(v) for k, v in lat.items()})
print("orphans", orphans())
N.SRV.shutdown()
