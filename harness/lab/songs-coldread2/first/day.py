"""The day it is pressed: the live-sized site, four people going about it, the button pressed as its page presses it. How long each thing took before, while songs move and while the room is given back; the database's size and the
disk it writes; the server's memory; the card's numbers."""
import collections, pickle, sys
from rig import *
def copydb(src="cold_day"):
    name = f"cold_d_{uuid.uuid4().hex[:6]}"
    with psycopg.connect(PG + "/postgres", autocommit=True) as c: c.execute(f'create database "{name}" template "{src}"')
    DBS.append(name); nolimits(f"{PG}/{name}"); return f"{PG}/{name}"
if __name__ == "__main__":
    P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); boss = P["boss"]
    url = copydb(); TREE = CHANGE if os.environ.get("TREE", "change") == "change" else LIVE
    b = serve(TREE, url, int(os.environ.get("PORT", 7141)), SKRIBL_TRUSTED_PROXIES=1); base_rss = b.rss()
    def card():
        s, h, d = boss.get(b, "/running"); t = d.decode(); return re.findall(r"The database holds ([\d.]+ MB)", t) + re.findall(r"<li><b>([^<]+)</b><span>([^<]+)</span>", t) + re.findall(r'data-songs-(?:name|meta)>([^<]+)<', t)
    print("the card before:", card())
    sids = [r[0] for r in q(url, "select skribl_id from social_posts where skribl_id is not null")]
    PHASE, LAT, CODES, STOP = ["before"], collections.defaultdict(list), collections.Counter(), threading.Event()
    def note(what, t, s): LAT[PHASE[0], what].append(time.monotonic() - t); CODES[what, s] += 1
    def visitor(n):
        rnd = random.Random(n); who = P[["juno", "ana", "ben"][n % 3]]
        while not STOP.is_set():
            t = time.monotonic(); s, h, d = who.get(b, "/?feed=everyone", far()); note("Home", t, s)
            for sid in rnd.sample(sids, 3):
                t = time.monotonic(); s, h, d = NOBODY.get(b, f"/s/{sid}/poster?w=s", far()); note("a tile's picture", t, s)
            sid = rnd.choice(sids); t = time.monotonic(); s, h, d = NOBODY.get(b, f"/api/skribls/{sid}", {**far(), "Accept-Encoding": "gzip"}); note("play", t, s); time.sleep(rnd.uniform(0, .3))
    def poster():
        i = 0
        while not STOP.is_set():
            i += 1; t = time.monotonic(); s, j = P["cleo"].post(b, "/posts", {"words": "now", "payload": drawing(i, 120, music=tune(wav(f"day {i % 20}", 2_190_000)))}); note("post", t, s); time.sleep(.3)
    def health():
        while not STOP.is_set():
            t = time.monotonic(); s, h, d = get(b, "/healthz"); note("healthz", t, s); time.sleep(.25)
    DISK, RSS = [], []
    def meter():
        with psycopg.connect(PG + "/postgres", autocommit=True) as c:
            w0 = c.execute("select pg_current_wal_lsn()").fetchone()[0]
            while not STOP.is_set():
                n = url.rsplit("/", 1)[1]
                # (every file of the database, the copy being written too: pg_database_size walks the folder)
                sz, wal = c.execute("select pg_database_size(%s), pg_wal_lsn_diff(pg_current_wal_lsn(), %s)", (n, w0)).fetchone(); DISK.append((time.monotonic(), PHASE[0], sz, int(wal))); RSS.append((PHASE[0], b.rss())); time.sleep(.04)
    quiet = os.environ.get("QUIET")
    ts = [threading.Thread(target=meter), threading.Thread(target=health)] + ([] if quiet else [threading.Thread(target=visitor, args=(n,)) for n in range(3)] + [threading.Thread(target=poster)]); [t.start() for t in ts]
    time.sleep(float(os.environ.get("BEFORE", 8)))
    if TREE == CHANGE:
        PHASE[0] = "moving"; after, n, t0, steps = 0, 0, time.monotonic(), []
        while True:
            t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"after": after}); steps.append((round(time.monotonic() - t, 2), j.get("moved"), j.get("left")))
            if s != 200: print("the button:", s, j); break
            after = j["after"]
            if not j["more"]: break
        print("moved in", round(time.monotonic() - t0, 1), "s:", steps)
        print("the card between:", card())
        PHASE[0] = "giving back"; t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"tidy": True}); print("the room:", s, j, round(time.monotonic() - t, 2), "s")
        PHASE[0] = "after"; time.sleep(6)
    STOP.set(); [t.join(60) for t in ts]
    print("the card after:", card())
    for ph in ("before", "moving", "giving back", "after"):
        print(f"  {ph:12}", {w: f"{sorted(v)[len(v)//2]:.2f} / {max(v):.2f} s ({len(v)})" for (p, w), v in LAT.items() if p == ph})
        ds = [d for d in DISK if d[1] == ph]; rs = [r for p, r in RSS if p == ph]
        if ds: print(f"  {'':12} database {min(d[2] for d in ds) >> 20} to {max(d[2] for d in ds) >> 20} MB; written ahead {(ds[-1][3] - ds[0][3]) >> 20} MB; the server's memory {min(rs)} to {max(rs)} MB")
    print("the server's memory as it began", base_rss, "MB"); print({f"{a} {c}": n for (a, c), n in CODES.items()}); print("orphans", len(orphans(url)), "dangling", len(dangling(url)))
    t = open(b.log.name).read(); print(len(t.splitlines()), "log lines", t[-800:] if "rror" in t else "")
