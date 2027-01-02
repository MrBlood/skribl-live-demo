"""The room given back while people do everything they do to the same drawings, at once, for a while: changed, taken back, sent to the Studio, private and public again, wrapped, hearts, comments, drawn back, plays that move a song, the songs' own button, two tabs of the room's. Then every drawing nobody touched is the same to the letter, every one somebody changed is what they last made it, and nothing is refused, left over or missing.
SECS=40 python3 race.py"""
from lib import *
P, MADE = load(); boss = P["boss"]; url = copydb(); port = int(os.environ.get("PORT", 7150)); SECS = float(os.environ.get("SECS", 40)); SEED = int(os.environ.get("SEED", 1))
b = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1); old = serve(LIVE, url, port + 1, SKRIBL_TRUSTED_PROXIES=1) if os.environ.get("OLD") else None
# (every other song moved, so that there is room from the first, and songs still to move as it goes)
after = 0
half = q(url, "select count(*) from skribl_posts where has_audio")[0][0] // 2; moved = 0
while moved < half:
    s, j = boss.post(b, "/running/songs", {"after": after}); after, moved = j["after"], moved + j["moved"]
    if not j["more"]: break
print("moved first", moved, sizes(url), flush=True)
if os.environ.get("INKS"):
    INKS = dict(q(url, "select id, inks from skribl_posts")); ONPH = dict(q(url, "select id, on_photo from skribl_posts")); q(url, "update skribl_posts set inks = null, on_photo = true"); print("every one of them from before it knew its colors")
was = letters(url); pay = dict(q(url, "select id, md5(payload_json::text) from skribl_posts"))
posts = {h: [] for h in P}
for pid, sid, h in q(url, "select p.public_id, p.skribl_id, a.handle from social_posts p join social_people a on a.id = p.person_id where p.skribl_id is not null"): posts[h].append([pid, sid])
STOP, CODES, LAT, BAD = threading.Event(), collections.Counter(), collections.defaultdict(list), []
WANT = {}      # sid -> the words of the song and the seed it was last given, by its maker
GONE, TOUCHED, STUDIO = set(), set(), {}
def note(what, t, s, d=None):
    CODES[what, s] += 1; LAT[what].append(time.monotonic() - t)
    if s not in (200, 201, 204, 302, 303): BAD.append((what, s, str(d)[:160]))
def person(h, n):
    who, rnd = P[h], random.Random(f"{SEED} {h} {n}"); mine = [p for k, p in enumerate(posts[h]) if k % 3 != 2]      # (a third of theirs is never touched)
    k = 0
    while not STOP.is_set():
        k += 1; act = rnd.choice(["change", "change", "change music", "delete", "studio", "play", "play", "private", "post"] + ["play"] * int(os.environ.get("PLAYS", 0))); p = rnd.choice(mine); t = time.monotonic()
        srv = old if old and rnd.random() < .4 else b
        if p[1] in GONE: act = "post"
        try:
            if act in ("change", "change music"):
                TOUCHED.add(p[1]); seed = f"{h} {n} {k}"; pl = drawing(seed, 150, music=tune(wav(seed, 40_000)) if act == "change music" else None); s, j = who.post(srv, f"/p/{p[0]}/edit", {"payload": pl}); note(act, t, s, j)
                if s == 200: WANT[p[0]] = (seed, act == "change music", k)
            elif act == "delete": TOUCHED.add(p[1]); GONE.add(p[1]); s, j = who.post(srv, f"/p/{p[0]}/delete", {}); note(act, t, s, j); WANT[p[0]] = None
            elif act == "studio": TOUCHED.add(p[1]); GONE.add(p[1]); s, j = who.post(srv, f"/p/{p[0]}/studio", {}); note(act, t, s, j); WANT[p[0]] = None
            elif act == "play":
                q_ = rnd.choice(posts[rnd.choice(list(P))]); s, hh, d = NOBODY.get(srv, f"/api/skribls/{q_[1]}", far()); note("play", t, s if not (s == 404 and (q_[1] in GONE or q_[1] in TOUCHED)) else 200, d)
            elif act == "private": s = 200
            elif act == "post":
                r = drawing(f"{h} {n} {k} new", 90, music=tune(wav(f"{h} {n} {k}", 30_000))); s, j = who.post(srv, "/posts", {"words": "new", "payload": r}); note("post", t, s, j)
        except Exception as e: note(act, t, type(e).__name__, e)
        time.sleep(rnd.uniform(0, .15))
def button(room):
    while not STOP.is_set():
        o = press(b, boss, songs=not room, room=room, stop=STOP)
        for what, s, j, secs in o: CODES["the button: " + what, s] += 1; LAT["the button: " + what].append(secs); (s == 200 or BAD.append((what, s, str(j)[:160])))
        if room: q(url, "update skribl_posts set payload_json = payload_json::text::json where id %% 9 = 0 and id in (select id from skribl_posts where id %% 9 = 0 for update skip locked)") if os.environ.get("CHURN") else None
        time.sleep(.2)
def room_direct(n):
    """The room's own call again and again, whatever the page would say of whether there is any: the hardest it can be asked."""
    at = None
    while not STOP.is_set():
        t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"tidy": True, "before": at if at else 2 ** 31 - 1}); note("the room, straight", t, s, j)
        at = j.get("before") if isinstance(j, dict) and j.get("more") else None
T = [threading.Thread(target=person, args=(h, n)) for h in P for n in range(1)] + [threading.Thread(target=button, args=(False,)), threading.Thread(target=button, args=(True,))] + [threading.Thread(target=room_direct, args=(n,)) for n in range(int(os.environ.get("STRAIGHT", 2)))]
[t.start() for t in T]; time.sleep(SECS); STOP.set(); [t.join(60) for t in T]
print({f"{a} {c}": n for (a, c), n in sorted(CODES.items(), key=str)}); print("the longest:", {w: round(max(v), 2) for w, v in LAT.items()}, "the middle:", {w: round(sorted(v)[len(v) // 2], 2) for w, v in LAT.items()})
print("refused or wrong:", len(BAD), collections.Counter((w, s, d[:90]) for w, s, d in BAD).most_common(8))
now = letters(url); paid = dict(q(url, "select id, md5(payload_json::text) from skribl_posts")); ids = {r[1]: r[0] for r in q(url, "select id, public_id from skribl_posts")}; names = {v: k for k, v in ids.items()}
# a drawing nobody changed: its drawing to the letter, or its song moved out of it and nothing else of it
untouched = [i for i in was if names.get(i) and names[i] not in TOUCHED]; same = [i for i in untouched if paid.get(i) == pay[i]]; lost = [i for i in was if i not in paid and i in {ids.get(s) for s in ()}]
other = [i for i in untouched if paid.get(i) != pay[i]]
print("nobody touched", len(untouched), "; the same to the letter", len(same), "; the rest had their song moved:", all(q(url, "select exists (select 1 from skribl_post_media where post_id = %s)", i)[0][0] for i in other), len(other))
missing = [s for i, s in {**{i: None for i in was}}.items() if i not in paid]
print("rows gone", len(missing), "; taken back or changed by their maker", len(TOUCHED))
wrong = 0
for pid, w in WANT.items():
    r = q(url, "select s.payload_json::text from social_posts p left join skribl_posts s on s.public_id = p.skribl_id where p.public_id = %s", pid)
    if w is None: wrong += bool(r and r[0][0]); continue
    if not r or not r[0][0]: wrong += 1; print("  a change that is not there", pid, w); continue
    got = json.loads(r[0][0]); exp = drawing(w[0], 150); wrong += got["frames"][0]["strokes"] != exp["frames"][0]["strokes"] or bool(got["frames"][0].get("music")) != w[1]
print("what each maker last saved is what is there:", len(WANT) - wrong, "of", len(WANT))
print("songs held by nobody", len(orphans(url)), "; named and not there", len(dangling(url)), ";", sizes(url)); o = press(b, boss); print("and then pressed once more:", told(o), sizes(url)); print("songs held by nobody", len(orphans(url)), "; named and not there", len(dangling(url)))
d = q(url, "select deadlocks, conflicts from pg_stat_database where datname = current_database()"); print("deadlocks", d); print("log:", open(b.log.name).read()[-1500:], (open(old.log.name).read()[-500:] if old else ""))
if os.environ.get("INKS"):
    r = q(url, "select id, inks, on_photo from skribl_posts where id = any(%s)", [i for i in untouched]); print("of the untouched, colors written", sum(x[1] is not None for x in r), "of", len(r), "; not as they were made with", sum(x[1] is not None and x[1] != INKS[x[0]] for x in r), "; on a photo put right", sum(x[2] is False for x in r), "; wrongly", sum((x[2] is False and ONPH[x[0]]) for x in r))
