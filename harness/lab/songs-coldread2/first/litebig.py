"""A large SQLite site (forty older drawings, each with a song of 2.2 MB, thirty photos): the button pressed and the room given back as others look and play; then the server killed in the middle of giving it back, and every answer asked again."""
import collections, hashlib, sqlite3
from rig import *
F = WORK + "/litebig.db"; [os.path.exists(F + x) and os.remove(F + x) for x in ("", "-journal", "-wal")]; url = "sqlite:///" + F; L = lambda s, *a: sqlite3.connect(F, timeout=20).execute(s, a).fetchall()
def chain(tree):
    for ini in ([], ["-c", tree + "/social/alembic.ini"]):
        r = subprocess.run([PY, "-m", "alembic", *ini, "upgrade", "head"], cwd=tree, env=env_for(url), capture_output=True, text=True); assert r.returncode == 0, r.stderr[-800:]
chain(LIVE); a = serve(LIVE, url, 7270); P = people(LIVE, url, ["boss"] + [f"p{i}" for i in range(4)], admin=["boss"]); boss = P["boss"]; i = 0
for i in range(70): newpost(a, P[f"p{i % 4}"], drawing(i, 300, music=tune(wav(f"lb {i}", 2_200_000))) if i < 40 else drawing(i, 300, photo=jpeg(i, 600)), "x")
sids = [r[0] for r in L("select public_id from skribl_posts")]; ans = lambda s: {x: hashlib.sha256(same_sound(get(s, f"/api/skribls/{x}?for=wrap")[2])).hexdigest() for x in sids}; base = ans(a); a.stop(); print("the file", os.path.getsize(F) >> 20, "MB")
b = serve(CHANGE, url, 7271); STOP, LAT, CODES, PHASE = threading.Event(), collections.defaultdict(list), collections.Counter(), ["moving"]
def look(n):
    rnd = random.Random(n)
    while not STOP.is_set():
        for what, p in (("Home", "/?feed=everyone"), ("a picture", f"/s/{rnd.choice(sids)}/poster?w=s"), ("play", f"/api/skribls/{rnd.choice(sids)}")):
            t = time.monotonic(); s = P["p0"].get(b, p)[0]; LAT[PHASE[0], what].append(time.monotonic() - t); CODES[PHASE[0], what, s] += 1
ts = [threading.Thread(target=look, args=(n,)) for n in range(3)]; [t.start() for t in ts]; at, steps = 0, []
while True:
    t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"after": at}); steps.append((s, round(time.monotonic() - t, 1), j.get("moved"), j.get("left")))
    if s != 200: time.sleep(.2); continue
    at = j["after"]
    if not j["more"]: break
print("moved", steps); PHASE[0] = "giving back"; t = time.monotonic(); print("the room", boss.post(b, "/running/songs", {"tidy": True}), round(time.monotonic() - t, 1), "s; the file", os.path.getsize(F) >> 20, "MB"); STOP.set(); [t.join() for t in ts]
for ph in ("moving", "giving back"): print("  ", ph, {w: f"{max(v):.1f} s at the longest of {len(v)}" for (p, w), v in LAT.items() if p == ph}, {f"{w} {c}": n for (p, w, c), n in CODES.items() if p == ph})
print("every answer the same", ans(b) == base)
for k in range(4):
    c = sqlite3.connect(F); c.execute("create table if not exists fill (x)"); c.execute("insert into fill select randomblob(1000000) from (with recursive n(i) as (select 1 union all select i + 1 from n where i < 80) select i from n)"); c.commit(); c.execute("delete from fill"); c.commit(); c.close()
    t = threading.Thread(target=lambda: [None for _ in [0] if not _try(b)]); _try = lambda s: (lambda: boss.post(s, "/running/songs", {"tidy": True}))() if True else None
    def press():
        try: boss.post(b, "/running/songs", {"tidy": True})
        except Exception: pass
    t = threading.Thread(target=press); t.start(); time.sleep([.15, .4, .7, 1.0][k]); hot = os.path.exists(F + "-journal"); b.stop(9); t.join(); b = serve(CHANGE, url, 7271); print("killed in the middle (a journal there:", hot, "):", L("pragma integrity_check")[0][0], "; every answer the same", ans(b) == base, "; the file", os.path.getsize(F) >> 20, "MB")
b.stop(); [os.path.exists(F + x) and os.remove(F + x) for x in ("", "-journal", "-wal")]
