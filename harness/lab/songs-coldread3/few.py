"""A FEW drawings and everybody at them: twelve older ones with their song inside (four songs between them), four makers with two tabs each, strangers who play, somebody who draws back, the songs' button, the room asked for over and over (three at once, from the top each time), and, with OLD=1, the version that is live now on the same database beside it.
Every answer of every play is opened: a drawing that says it has music has a sound in it, and one its maker gave it. At the end every drawing is what its maker last saved, its song byte for byte; nothing held by nobody, nothing named and not there.
SECS=35 SEED=1 python3 few.py"""
from lib import *
import hashlib
SECS, SEED, port = float(os.environ.get("SECS", 35)), os.environ.get("SEED", "1"), int(os.environ.get("PORT", 7250))
url = newdb("few"); migrate(CHANGE, url); P = people(CHANGE, url, ["boss", "juno", "ana", "ben", "cleo", "dot"], admin=["boss"]); boss = P["boss"]
a = serve(LIVE, url, port, SKRIBL_TRUSTED_PROXIES=1)
SONGS = [wav(f"few {i}", 400_000) for i in range(4)]; sha = lambda b: hashlib.sha256(b).hexdigest(); KNOWN = {sha(x): i for i, x in enumerate(SONGS)}
makers = ["juno", "ana", "ben", "cleo"]; POSTS = []
for i in range(12):
    w = makers[i % 4]; pid = newpost(a, P[w], drawing(f"first {i}", 150, music=tune(SONGS[i % 4]), photo=jpeg(f"ph {i}", 120) if i % 3 == 0 else None), f"few {i}"); POSTS.append([pid, w, i])
# room to give from the first: some made and taken back
for i in range(14): x = newpost(a, P["dot"], drawing(i, 120, photo=jpeg(f"gone {i}", 1500)), "gone"); P["dot"].post(a, f"/p/{x}/delete", {})
print("made", sizes(url), flush=True)
old = a if os.environ.get("OLD") else None
if not old: a.stop()
b = serve(CHANGE, url, port + 1, SKRIBL_TRUSTED_PROXIES=1)
STOP, CODES, BAD, LOCK = threading.Event(), collections.Counter(), [], threading.Lock()
SAVED = {p[0]: ("first %d" % p[2], p[2] % 4) for p in POSTS}      # pid -> (seed of its lines, its song) as last answered "saved"; every save of one is by one of its maker's two tabs, one at a time answered
ORDER = {p[0]: threading.Lock() for p in POSTS}; EVER = {p[0]: {p[2] % 4} for p in POSTS}; SIDS = {}
def note(what, s, d=None):
    with LOCK:
        CODES[what, s] += 1
        if s not in (200, 302): BAD.append((what, s, str(d)[:200]))
def heard(d, what, sid):
    j = json.loads(d)["skribl"]; m = (j.get("frames") or [{}])[0].get("music") or j.get("music") or {}; has = json.loads(d)["hasAudio"]
    if not has: return
    v = m.get("data") or ""
    if not v.startswith("data:audio"): BAD.append((what, "SILENT: says it has music and is handed", v[:90] or "nothing", sid)); return
    k = sha(base64.b64decode(v.partition(",")[2]))
    if k not in KNOWN: BAD.append((what, "A SOUND NOBODY GAVE IT", k, sid))
srv = lambda rnd: old if old and rnd.random() < .5 else b
def maker(w, n):
    rnd = random.Random(f"{SEED} {w} {n}"); mine = [p for p in POSTS if p[1] == w]; k = 0
    while not STOP.is_set():
        p = rnd.choice(mine); k += 1; seed, song = f"{w} {n} {k}", rnd.choice([None, 0, 1, 2, 3])
        # (two tabs: whichever is answered last is the last; so each pair of save and note is one thing for this bookkeeping, and the race is with everybody else. Where HARD, not even that: then only that it is one of the two)
        with ORDER[p[0]]:
            s, j = P[w].post(srv(rnd), f"/p/{p[0]}/edit", {"payload": drawing(seed, 150, music=tune(SONGS[song]) if song is not None else None)}); note("change", s, j)
            if s == 200: SAVED[p[0]] = (seed, song); EVER[p[0]].add(song)
            elif s >= 500: BAD.append(("change refused", s, str(j)[:200]))
        time.sleep(rnd.uniform(0, .12))
def stranger(n):
    rnd = random.Random(f"{SEED} s {n}")
    while not STOP.is_set():
        p = rnd.choice(POSTS); sid = q(url, "select skribl_id from social_posts where public_id = %s", p[0])[0][0]; s, h, d = NOBODY.get(srv(rnd), f"/api/skribls/{sid}", far())
        if s == 302: s, h, d = NOBODY.get(b, h["Location"].replace(b.base, "") if h["Location"].startswith("http") else h["Location"], far())
        note("play", s, d); s == 200 and heard(d, "play", sid); time.sleep(rnd.uniform(0, .03))
def answers(n):
    rnd = random.Random(f"{SEED} a {n}"); mine = []
    while not STOP.is_set():
        p = rnd.choice(POSTS); s, j = P["dot"].post(srv(rnd), "/posts", {"words": "", "draw_back": p[0], "payload": drawing(f"back {n} {rnd.random()}", 60)}); note("draw back", s, j)
        if s == 200: mine.append(j["post"])
        if len(mine) > 3: s, j = P["dot"].post(srv(rnd), f"/p/{mine.pop(0)}/delete", {}); note("take back an answer", s, j)
        time.sleep(rnd.uniform(.05, .3))
def button():
    while not STOP.is_set():
        for what, s, j, secs in press(b, boss, songs=True, room=False, stop=STOP): note("the songs' button", s, j)
        time.sleep(.05)
def room(n):
    while not STOP.is_set(): s, j = boss.post(b, "/running/songs", {"tidy": True, "before": 2 ** 31 - 1}, timeout=600); note("the room", s, j)
T = [threading.Thread(target=maker, args=(w, n)) for w in makers for n in range(2)] + [threading.Thread(target=stranger, args=(n,)) for n in range(4)] + [threading.Thread(target=answers, args=(0,)), threading.Thread(target=button)] + [threading.Thread(target=room, args=(n,)) for n in range(3)]
[t.start() for t in T]; time.sleep(SECS); STOP.set(); [t.join(90) for t in T]
print({f"{x} {s}": n for (x, s), n in sorted(CODES.items(), key=str)}); print("wrong:", len(BAD), collections.Counter((x[0], x[1], x[2][:80]) for x in BAD).most_common(6))
wrong = []
for pid, w, i in POSTS:
    sid = q(url, "select skribl_id from social_posts where public_id = %s", pid)[0][0]; s, h, d = NOBODY.get(b, f"/api/skribls/{sid}", far())
    seed, song = SAVED[pid]; exp = drawing(seed, 150)["frames"][0]["strokes"]; j = json.loads(d)["skribl"]; m = (j["frames"][0].get("music") or {}).get("data")
    got = None if not m else KNOWN.get(sha(base64.b64decode(m.partition(",")[2])), "unknown")
    if j["frames"][0]["strokes"] != exp or got != song: wrong.append((pid, sid, "lines the same" if j["frames"][0]["strokes"] == exp else "OTHER LINES", "song", got, "last saved with", song))
print("not as last saved:", wrong)
print("rows", q(url, "select count(*), count(*) filter (where replaced_by is null), count(*) filter (where has_audio) from skribl_posts"), "; songs", q(url, "select count(*) from skribl_songs"), "; held by nobody", len(orphans(url)), "; named and not there", len(dangling(url)), "; inside", q(url, "select count(*) from skribl_posts where position('data:audio' in payload_json::text) > 0"), sizes(url))
# every version that is kept and says it has music: its song is there, asked as whoever may see it
kept_ = [r[0] for r in q(url, "select public_id from skribl_posts where has_audio")]; quiet = 0
for sid in kept_:
    s, h, d = NOBODY.get(b, f"/api/skribls/{sid}", far()); n0 = len(BAD); s == 200 and heard(d, "at the end", sid); quiet += len(BAD) > n0
print("kept with music", len(kept_), "; of them silent", quiet, "; deadlocks", q(url, "select deadlocks from pg_stat_database where datname = current_database()"), "; log:", open(b.log.name).read()[-1200:])
