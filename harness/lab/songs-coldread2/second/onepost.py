"""The room given back while ONE small drawing is posted, once, somewhere in the middle of it: how much is given, and what holds the rest. GOES goes, each on a copy of the same moved site; and as many with nobody posting.
Asked as the page asks. python3 onepost.py"""
from lib import *
from ends import ends
P, MADE = load(); boss, juno = P["boss"], P["juno"]; port = int(os.environ.get("PORT", 7160)); rnd = random.Random(int(os.environ.get("SEED", 1)))
TPL = "cold2_moved"
def template():
    with psycopg.connect(rig.PG + "/postgres", autocommit=True) as c:
        if c.execute("select 1 from pg_database where datname = %s", (TPL,)).fetchone(): return
    u = copydb(label="tpl"); s = serve(CHANGE, u, port); print("made", told(press(s, boss, room=False)), sizes(u)); s.stop(); time.sleep(1); DBS.remove(u.rsplit("/", 1)[1])
    with psycopg.connect(rig.PG + "/postgres", autocommit=True) as c: c.execute(f'alter database "{u.rsplit("/", 1)[1]}" rename to {TPL}')
if __name__ == "__main__":
    template(); N = int(os.environ.get("N", 1)); what = os.environ.get("WHAT", "post")
    for with_ in (what, "nobody"):
        left, held = [], []
        for go in range(int(os.environ.get("GOES", 8))):
            url = copydb(TPL); s = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1); get(s, "/"); juno.get(s, "/"); STOP = threading.Event(); codes = []
            def poster():
                for k in range(N):
                    time.sleep(rnd.uniform(.3, 4.0 / N) if N < 9 else rnd.uniform(0, .35))
                    if STOP.is_set(): return
                    if with_ == "post": codes.append(juno.post(s, "/posts", {"words": "now", "payload": drawing(f"{go} {k}", 120)})[0])
                    if with_ == "play": codes.append(NOBODY.get(s, f"/api/skribls/{rnd.choice(SIDS)}", far())[0])
            SIDS = [r[0] for r in q(url, "select public_id from skribl_posts")]
            T = threading.Thread(target=poster); (with_ != "nobody") and T.start(); o = press(s, boss, songs=False); STOP.set(); (with_ != "nobody") and T.join()
            z = sizes(url); left.append(z["table"]); e = ends(url, 3); held.append((e[0][0], e[0][1], e[1][0])); c = card(s, boss); s.stop(); dropdb(url)
            print("  ", with_, go + 1, told(o)[len("songs: 0 askings, 0 moved, left -; "):][:60], "the table", z["table"], "MB; at its end", held[-1], "; offered again:", "Room to give back" in c, codes, flush=True)
        print(with_, "- the table after:", sorted(left), flush=True)
