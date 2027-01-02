"""Two tabs of the admin's (or two admins) press the button at once, on a copy of the day's site: how it goes for each, how large the table comes out, and every drawing the same to the letter.
two.py <tabs> [moved]     moved: on a site whose songs have all been moved already (only the room to give)"""
from lib import *
P, MADE = load(); boss = P["boss"]; port = int(os.environ.get("PORT", 7200)); tabs = int(sys.argv[1]) if sys.argv[1:] and sys.argv[1].isdigit() else 2; GOES = int(os.environ.get("GOES", 1))
TPL = "c3_moved"
def template():
    with psycopg.connect(rig.PG + "/postgres", autocommit=True) as c:
        if c.execute("select 1 from pg_database where datname = %s", (TPL,)).fetchone(): return
    u = copydb(label="tpl"); s = serve(CHANGE, u, port); print("made", told(press(s, boss, room=False)), sizes(u)); s.stop(); time.sleep(1); DBS.remove(u.rsplit("/", 1)[1])
    with psycopg.connect(rig.PG + "/postgres", autocommit=True) as c: c.execute(f'alter database "{u.rsplit("/", 1)[1]}" rename to {TPL}')
def page(b, out, rnd):
    """What running.js does, whole: the songs, then the room, asked for three times at the most."""
    after, moved = 0, 0
    while True:
        s, j = boss.post(b, "/running/songs", {"after": after}, timeout=600)
        if s != 200: out.append(("songs", s, j)); return
        after = j["after"]; moved += j["moved"]; left = j["left"]
        if not j["more"]: break
    goes, wrote, asked = 0, 0, 0
    while True:
        before = None
        while True:
            t = time.monotonic(); s, j = boss.post(b, "/running/songs", {"tidy": True, "before": before}, timeout=600); asked += 1
            if s != 200: out.append(("room", s, j)); return
            wrote += j["written"]; before = j["before"]
            if not j["more"]: break
        goes += 1
        if j["still"] and not j["waits"] and goes < 3: continue
        break
    out.append(dict(moved=moved, left=left, passes=goes, askings=asked, wrote=wrote, still=j["still"], waits=j["waits"]))
if __name__ == "__main__":
    template()
    for go in range(GOES):
        url = copydb(TPL if "moved" in sys.argv else "c3_day"); b = serve(CHANGE, url, port); was = letters(url) if "moved" in sys.argv else None; z0 = sizes(url); outs = [[] for _ in range(tabs)]; rnd = random.Random(go)
        T = [threading.Thread(target=page, args=(b, o, rnd)) for o in outs]; t = time.monotonic()
        for x in T: x.start(); time.sleep(rnd.uniform(0, .5))
        [x.join() for x in T]
        print(f"go {go + 1}: {z0['table']} -> {sizes(url)} in {time.monotonic() - t:.1f} s;", *[str(o[0]) for o in outs], "; offered again:", "Room to give back" in card(b, boss), "; the same to the letter:", was is None or letters(url) == was, "; songs nobody holds", len(orphans(url)), "named and not there", len(dangling(url)), flush=True)
        b.stop(); dropdb(url)
