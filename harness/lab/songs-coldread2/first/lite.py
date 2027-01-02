"""On SQLite (this site's practice copies, and other hosts): an in-process site of its own, TREE=change|live. Older drawings, people changing what is theirs, others playing from addresses of their own, the button pressed and the room given
back (change only). What was refused, what is silent, what is left, and how long the longest took."""
import os, sys
TREE = os.environ.get("TREE", "change"); ROOT_ = "/tmp/claude-0/s/828744287579/scratchpad/cold/" + TREE
os.environ.pop("DATABASE_URL", None); os.environ["SKRIBL_STAND_IN"] = "0"; sys.dont_write_bytecode = True; sys.path[:0] = [ROOT_, ROOT_ + "/harness"]
import base64, collections, hashlib, json, random, struct, threading, time
from namesite import app, Asks, BASE, db, drawing, juno, line, OWN, owner, person, sa, VIOLET
import skribl.storage as storage
STORE = app.blueprints["skribl"].skribl_media_store; SONG, SECS = int(os.environ.get("SONG", 300_000)), float(os.environ.get("SECS", 15))
def wav(seed, n=SONG):
    pcm = random.Random(seed).randbytes(n); return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 22050, 1, 8) + b"data" + struct.pack("<I", n) + pcm
url = lambda r: "data:audio/wav;base64," + base64.b64encode(r).decode()
people = [juno, owner] + [person(h, h.title()) for h in ("ana", "ben")]; RAWS = [wav(f"l{i}") for i in range(4)]; HASH = {url(r): i for i, r in enumerate(RAWS)}
def sung(k):
    d = drawing(lines=[line(VIOLET, (.1, .9), (.9, .9))]); k is not None and d["frames"][0].update(music={"data": url(RAWS[k]), "name": "x", "trimStart": 0, "trimEnd": 2}); return d
def one(s, *a):
    with OWN.connect() as c: return c.execute(s, a).fetchone()
want, mine = {}, {w[1]: [] for w in people}; kinds = getattr(STORE, "_kinds", ()); STORE._kinds = ()
for i in range(24):
    w = people[i % 4]; r = Asks(w).post("/posts", {"words": "l", "payload": sung(i % 4)}); mine[w[1]].append(r["post"]); want[r["post"]] = i % 4
STORE._kinds = kinds; stat, longest, until, odd = collections.Counter(), collections.defaultdict(float), time.time() + SECS, []
def note(what, code, t): stat[what, code] += 1; longest[what] = max(longest[what], round(time.monotonic() - t, 2))
def maker(w):
    rnd, c = random.Random(w[1]), Asks(w)
    while time.time() < until:
        op, k, pool, t = rnd.choice(["post", "edit", "edit", "delete"]), rnd.choice([0, 1, 2, 3, None]), mine[w[1]], time.monotonic()
        if op == "post" and len(pool) < 9:
            r = c.ask("/posts", {"words": "n", "payload": sung(k)}); r.status_code == 200 and (pool.append(r.get_json()["post"]), want.update({pool[-1]: k}))
        elif op == "edit": p = rnd.choice(pool); r = c.ask(f"/p/{p}/edit", {"payload": sung(k)}); r.status_code == 200 and want.update({p: k})
        elif op == "delete" and len(pool) > 3: p = rnd.choice(pool); r = c.ask(f"/p/{p}/delete", {}); r.status_code == 200 and (pool.remove(p), want.pop(p))
        else: continue
        note(op, r.status_code, t); time.sleep(rnd.uniform(.05, .3))
def watcher(n):
    rnd, c, k = random.Random(n), app.test_client(), 0
    while time.time() < until:
        k += 1; got = one("select skribl_id from social_posts where public_id = ?", rnd.choice(list(want))); t = time.monotonic()
        if got:
            r = c.get(f"/api/skribls/{got[0]}", base_url=BASE, environ_base={"REMOTE_ADDR": f"10.{n}.{k % 250}.{k // 250 + 1}"}); note("play", r.status_code, t)
            if r.status_code == 200:
                m = (r.get_json()["skribl"]["frames"][0].get("music") or {}).get("data")
                if m is not None and m not in HASH: odd.append("SILENT " + m[:60])
        time.sleep(rnd.uniform(.02, .15))
def presser():
    at = 0
    while time.time() < until:
        t = time.monotonic(); r = Asks(owner).ask("/running/songs", {"after": at}); note("button", r.status_code, t); j = r.get_json() or {}; at = j.get("after", 0) if j.get("more") else 0
        if os.environ.get("TIDY", "1") == "1" and not j.get("more"): t = time.monotonic(); r = Asks(owner).ask("/running/songs", {"tidy": True}); note(f"room {(r.get_json() or {}).get('ok')}", r.status_code, t)
        time.sleep(1)
ts = [threading.Thread(target=maker, args=(w,)) for w in people] + [threading.Thread(target=watcher, args=(n,)) for n in (1, 2, 3)] + ([threading.Thread(target=presser)] if TREE == "change" else []); [t.start() for t in ts]; [t.join(SECS + 60) for t in ts]
wrong = [(p, k) for p, k in want.items() if HASH.get((json.loads(Asks(None).c.get(f"/api/skribls/{one('select skribl_id from social_posts where public_id = ?', p)[0]}?for=wrap", base_url=BASE).data)["skribl"]["frames"][0].get("music") or {}).get("data")) != k]
print(TREE, {f"{a} {b}": n for (a, b), n in sorted(stat.items(), key=str)}, "longest", dict(longest)); print("  not as saved last:", len(wrong), "of", len(want), "; odd", odd[:3], "; held by nobody", one("select count(*) from skribl_songs s where not exists (select 1 from skribl_post_media m where m.media_key = s.key)")[0], "; still inside", one("select count(*) from skribl_posts where payload_json like '%data:audio%'")[0], "; the file", os.path.getsize(OWN.path) >> 20, "MB")
