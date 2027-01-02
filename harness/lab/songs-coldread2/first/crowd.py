"""A crowd on real servers: makers changing, wrapping, hiding, deleting and sending back to the Studio what is theirs; people playing from addresses of their own; draw-backs; sung comments; the button in two tabs and the room given
back meanwhile; people leaving; an admin taking down. SERVERS=change | live,change (both on one database at once) ; SECS, SONG (bytes), TIDY=1. Then: what was refused, what is silent, what is not what its maker saved last,
songs nobody holds, and songs named that are not there."""
import collections, hashlib, sys
from rig import *
SECS, SONG, TIDY, WHICH = float(os.environ.get("SECS", 20)), int(os.environ.get("SONG", 300_000)), os.environ.get("TIDY", "1") == "1", os.environ.get("SERVERS", "change").split(",")
SEED, PORT = int(os.environ.get("SEED", 1)), int(os.environ.get("PORT", 7120))
url = newdb("crowd"); migrate(LIVE, url)
maker_srv = serve(LIVE, url, PORT, SKRIBL_TRUSTED_PROXIES=1)      # (what is there from before is made on what is live)
S = [serve(CHANGE if w == "change" else LIVE, url, PORT + 1 + i, SKRIBL_TRUSTED_PROXIES=1) for i, w in enumerate(WHICH)]
CH = next(s for s, w in zip(S, WHICH) if w == "change")
names = ["ana", "ben", "cleo", "dot", "eve", "fay"]; gone = [f"gone{i}" for i in range(8)]
P = people(CHANGE, url, ["boss"] + names + gone, admin=["boss"]); boss = P["boss"]
RAWS = [wav(f"crowd {SEED} {i}", SONG) for i in range(4)]; HASH = {hashlib.sha256(r).hexdigest(): i for i, r in enumerate(RAWS)}
COUNT = iter(range(1, 10 ** 6)); WANT, MINE, LOCK = {}, collections.defaultdict(list), threading.Lock()
SAID, TIMES, BAD = collections.Counter(), collections.defaultdict(list), []
def made(k, mark, pages=1):
    f = [page(mark, 60, **({"music": tune(RAWS[k])} if k is not None else {}))] + [page(mark + i, 30, **({"music": tune(RAWS[(k + i) % 4])} if k is not None and i % 2 else {})) for i in range(1, pages)]
    for p in f[0]["strokes"]: p["color"] = "#%06x" % mark
    return drawing(pages=f) if pages > 1 else drawing() | {"frames": f}
def heard(d):
    """(which song on its first page or None, its mark, whether every song in it can be heard)"""
    sk = d["skribl"] if "skribl" in d else d; f = sk["frames"][0]; m = (f.get("music") or {}).get("data")
    def k(v):
        if not v: return None
        if not v.startswith("data:"): return "AN ADDRESS"
        return HASH.get(hashlib.sha256(base64.b64decode(v.partition(",")[2])).hexdigest(), "ANOTHER SOUND")
    every = [k((x.get("music") or {}).get("data")) for x in sk["frames"]]
    return k(m), int(f["strokes"][0]["color"][1:], 16), [e for e in every if isinstance(e, str)]
def note(what, code, t): SAID[what, code] += 1; TIMES[what].append(time.monotonic() - t)
rnd0 = random.Random(SEED)
for i in range(30):
    w = P[names[i % 6]]; k, mark = i % 4, next(COUNT); pg = 3 if i % 7 == 0 else 1
    pid = newpost(maker_srv, w, made(k, mark, pg), f"w{i}"); MINE[w.handle].append(pid); WANT[pid] = (k, mark)
for i, g in enumerate(gone):
    for j in range(3): newpost(maker_srv, P[g], made((i + j) % 4, next(COUNT)), "going")
print("from before:", q(url, "select count(*) from skribl_posts")[0][0], "drawings; songs kept", q(url, "select count(*) from skribl_songs")[0][0]); maker_srv.stop()
UNTIL = time.time() + SECS; STOP = lambda: time.time() > UNTIL
DRAFTS = {}
def maker(w, n):
    rnd = random.Random(f"{w.handle}{n}{SEED}"); c = lambda: rnd.choice(S)
    while not STOP():
        op = rnd.choice(["post", "edit", "edit", "edit", "edit", "delete", "studio", "wrap", "seen", "answer", "comment"]); pool = MINE[w.handle]; k = rnd.choice([0, 1, 2, 3, None]); t = time.monotonic()
        try:
            if op == "post" and len(pool) < 9:
                mark = next(COUNT); pg = rnd.choice([1, 1, 1, 3]); s, j = w.post(c(), "/posts", {"words": "n", "payload": made(k, mark, pg)})
                if s == 200: WANT[j["post"]] = (k, mark); pool.append(j["post"])
            elif op == "edit" and pool:
                pid, mark = rnd.choice(pool), next(COUNT); s, j = w.post(c(), f"/p/{pid}/edit", {"payload": made(k, mark)})
                if s == 200: WANT[pid] = (k, mark)
            elif op == "delete" and len(pool) > 3:
                pid = rnd.choice(pool); s, j = w.post(c(), f"/p/{pid}/delete", {})
                if s == 200: pool.remove(pid); WANT.pop(pid, None)
            elif op == "studio" and len(pool) > 3:
                pid = rnd.choice(pool); was = WANT[pid]; s, j = w.post(c(), f"/p/{pid}/studio", {})
                if s == 200:
                    pool.remove(pid); WANT.pop(pid, None); srv = c(); s2, h, d = w.get(srv, "/api/drafts"); ds = [x["id"] for x in json.loads(d)["items"]] if s2 == 200 else []
                    got = [heard(json.loads(w.get(srv, f"/api/drafts/{x}")[2])["payload"]) for x in ds]
                    if was not in [g[:2] for g in got] or any(g[2] for g in got): BAD.append(("the draft is not what it was", was, got))
                    for x in ds: skribl(srv, w, None, "DELETE", f"/api/drafts/{x}")
            elif op == "wrap" and pool:
                pid = rnd.choice(pool); sid = sid_of(url, pid); s, j = skribl(c(), w, {"wrap": rnd.choice([None, {"fit": "cover"}]) and None, "thumbnail": CARD}, "PUT", f"/api/skribls/{sid}/wrap")
            elif op == "seen" and pool:
                pid = rnd.choice(pool); sid = sid_of(url, pid); s, j = skribl(c(), w, {"visibility": rnd.choice(["unlisted", "public"])}, "PATCH", f"/api/skribls/{sid}")
            elif op == "answer":
                other = rnd.choice([p for h in names if h != w.handle for p in MINE[h]] or [None]); s, j = w.post(c(), "/posts", {"words": "", "draw_back": other, "payload": drawing(next(COUNT), 30)})
                if s == 200:
                    ob = j["post"]; note(op, s, t); time.sleep(rnd.uniform(0, .1)); t = time.monotonic(); op = "answer, taken back"; s, j = w.post(c(), f"/p/{ob}/delete", {})
            elif op == "comment":
                other = rnd.choice([p for h in names for p in MINE[h]] or [None]); s, j = w.post(c(), f"/p/{other}/comments", {"words": "sung", "payload": made(k, next(COUNT))})
                if s == 200:
                    cid = j["comment"]; note(op, s, t); time.sleep(rnd.uniform(0, .1)); t = time.monotonic(); op = "comment, taken back"; s, j = w.post(c(), f"/c/{cid}/delete", {})
            else: continue
            note(op, s, t)
            if s >= 500: BAD.append((op, s, str(j)[:160]))
        except Exception as e: BAD.append((op, type(e).__name__, str(e)[:200]))
        time.sleep(rnd.uniform(0, .06))
def watcher(n):
    rnd = random.Random(n * 100 + SEED)
    while not STOP():
        pid = rnd.choice(list(WANT) or [None]); got = q(url, "select skribl_id from social_posts where public_id = %s", pid)
        if not got: continue
        sid, t = got[0][0], time.monotonic(); how = rnd.choice(["", "", "", "?for=edit", "?for=wrap"]); head = rnd.random() < .1
        s, h, d = raw(rnd.choice(S), "HEAD" if head else "GET", f"/api/skribls/{sid}{how}", headers={**far(), "Accept-Encoding": "identity"})
        note("HEAD" if head else "play" + how, s, t)
        if s == 200 and not head:
            j = json.loads(d); a = heard(j)
            if a[2] or (j["hasAudio"] and a[0] is None and not any((f.get("music") or {}).get("data") for f in j["skribl"]["frames"])): BAD.append(("SILENT", sid, how, a, j["hasAudio"]))
        elif s >= 500: BAD.append(("play", s, sid))
def presser(n):
    after = 0
    while not STOP():
        t = time.monotonic(); s, j = boss.post(CH, "/running/songs", {"after": after}); note("button", s, t); after = j.get("after", 0) if s == 200 and j.get("more") else 0
        if s >= 500: BAD.append(("button", s, str(j)[:200]))
        time.sleep(.3)
def tidier():
    while not STOP():
        t = time.monotonic(); s, j = boss.post(CH, "/running/songs", {"tidy": True}); note("room " + str(j.get("ok")), s, t); time.sleep(2)
def leaver():
    code = """
import os, sys, json, time
sys.path.insert(0, os.getcwd())
from app import app, db
from social.accounts import delete_person
import sqlalchemy as sa
for pid in json.loads(os.environ["GOING"]):
    time.sleep(1.2)
    with app.test_request_context("/"):
        try: delete_person(db.session, pid); db.session.commit(); print("gone", flush=True)
        except Exception as e: db.session.rollback(); print("REFUSED", type(getattr(e, "orig", None) or e).__name__, str(e)[:200].replace(chr(10), " "), flush=True)
"""
    r = subprocess.run([PY, "-c", code], cwd=CHANGE, env=env_for(url, GOING=json.dumps([P[g].rowid for g in gone])), capture_output=True, text=True)
    for l in r.stdout.splitlines(): SAID["leaves", l.split(" ")[0]] += 1; "REFUSED" in l and BAD.append(("leaves", l))
def admin():
    """Takes one of the leavers' drawings down, or keeps it, as it is played."""
    rnd = random.Random(7)
    while not STOP():
        got = q(url, "select public_id from social_posts where words = 'going' order by random() limit 1")
        if got:
            t = time.monotonic(); s, h, d = raw(rnd.choice(S), "POST", "/reports/down", f"kind=post&target={got[0][0]}&csrf={boss.token}&csrf_token={boss.token}".encode(), boss.h({"Content-Type": "application/x-www-form-urlencoded"})); note("taken down", s, t)
        time.sleep(1.5)
ts = [threading.Thread(target=maker, args=(P[n], 0)) for n in names] + [threading.Thread(target=watcher, args=(n,)) for n in range(4)] + [threading.Thread(target=presser, args=(n,)) for n in range(2)] + [threading.Thread(target=leaver), threading.Thread(target=admin)] + ([threading.Thread(target=tidier)] if TIDY else [])
[t.start() for t in ts]; [t.join(SECS + 90) for t in ts]
print("still going:", sum(t.is_alive() for t in ts))
wrong = []
for pid, want in list(WANT.items()):
    sid = sid_of(url, pid); s, h, d = NOBODY.get(CH, f"/api/skribls/{sid}"); a = heard(json.loads(d)) if s == 200 else (s, None, [])
    if a[:2] != want or a[2]: wrong.append((pid, want, a))
print("SAID", json.dumps({f"{w} {c}": n for (w, c), n in sorted(SAID.items(), key=str)}))
print("LONGEST", json.dumps({w: [round(sorted(v)[len(v) // 2], 3), round(max(v), 3)] for w, v in sorted(TIMES.items())}))
print("BAD", len(BAD)); [print("   ", b) for b in BAD[:20]]
print("not what its maker saved last, or silent:", len(wrong), "of", len(WANT), wrong[:5])
for _ in range(20):      # (what is let go goes a moment after)
    o = orphans(url)
    if not o: break
    time.sleep(.2)
print("held by nobody:", len(o), "named and not there:", len(dangling(url)), "songs:", q(url, "select count(*) from skribl_songs")[0][0], "still inside:", q(url, "select count(*) from skribl_posts where payload_json::text like '%%data:audio%%'")[0][0])
print("button, at the end:", boss.post(CH, "/running/songs", {"after": 0}), q(url, "select count(*) from skribl_posts where payload_json::text like '%%data:audio%%'")[0][0])
for s in S:
    t = open(s.log.name).read(); print(s.port, len(t.splitlines()), "log lines", t[-1500:] if "Traceback" in t or "rror" in t else "")
