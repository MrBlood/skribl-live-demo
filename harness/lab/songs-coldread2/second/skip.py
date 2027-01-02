"""The room given back while people only PLAY (a play takes its drawing's row to count itself): one that is being played in the moment its turn comes is left where it is, and if it stands far back it holds all the room under it. Goes on copies of one moved site.
GOES, PLAYERS, TREE=mut2 for the mend"""
from lib import *
from ends import owners
P, MADE = load(); boss = P["boss"]; port = int(os.environ.get("PORT", 7280)); tree = MINE + "/" + os.environ["TREE"] if os.environ.get("TREE") else CHANGE; res = []
for go in range(int(os.environ.get("GOES", 8))):
    url = copydb("cold2_moved"); b = serve(tree, url, port, SKRIBL_TRUSTED_PROXIES=1); get(b, "/"); STOP, N, LAT = threading.Event(), [0], []; sids = [r[0] for r in q(url, "select public_id from skribl_posts where not has_audio")]; was = letters(url); pays = dict(q(url, "select id, md5(payload_json::text) from skribl_posts"))
    def plays(n):
        rnd = random.Random(f"{go} {n}")
        while not STOP.is_set(): t = time.monotonic(); s = NOBODY.get(b, f"/api/skribls/{rnd.choice(sids)}", far())[0]; N[0] += s == 200; LAT.append(time.monotonic() - t); time.sleep(float(os.environ.get("REST", 0)))
    T = [threading.Thread(target=plays, args=(n,)) for n in range(int(os.environ.get("PLAYERS", 3)))]; [t.start() for t in T]; time.sleep(.3); t = time.monotonic(); o = press(b, boss, songs=False); took = time.monotonic() - t; STOP.set(); [t.join() for t in T]; z = sizes(url); res.append(z["table"]); off = "Room to give back" in card(b, boss)
    print(f"go {go + 1}: {N[0]} plays in {took:.1f} s (the longest {max(LAT):.2f} s); 309 -> {z['table']} MB; at its end {owners(url, 1)[0]}; offered again {off}; the same to the letter {dict(q(url, 'select id, md5(payload_json::text) from skribl_posts')) == pays}", flush=True); b.stop(); dropdb(url)
print("the table after:", sorted(res))
