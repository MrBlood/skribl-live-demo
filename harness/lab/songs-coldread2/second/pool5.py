"""A host with N connections and no more (POOL1), eight threads: the first plays after a start, K at once, each of a drawing whose song has moved; then K more. How long each waits, and whether its song is in what it is handed."""
from lib import *
P, MADE = load(); boss, juno = P["boss"], P["juno"]; tree = MINE + "/" + os.environ["TREE"] if os.environ.get("TREE") else CHANGE
for n, k in [tuple(map(int, x.split("x"))) for x in os.environ.get("WHAT", "1x1,5x8,15x8").split(",")]:
    url = copydb("cold2_moved"); b = serve(tree, url, int(os.environ.get("PORT", 7310)), PYTHONPATH=MINE + "/site1", POOL1=n, SKRIBL_TRUSTED_PROXIES=1); sids = [r[0] for r in q(url, "select public_id from skribl_posts where has_audio limit 24")]; print(f"{n} connections, {k} plays at once:", flush=True)
    for turn in range(3):
        out = []; gate = threading.Barrier(k)
        def one(i):
            gate.wait(); t = time.monotonic(); s, h, d = NOBODY.get(b, f"/api/skribls/{sids[(turn * k + i) % 24]}", far(), timeout=300)
            try: m = json.loads(d)["skribl"]["frames"][0]["music"]["data"]; has = "its song in it" if m.startswith("data:") else "AN ADDRESS: " + m[:40]
            except Exception: has = "?"
            out.append((round(time.monotonic() - t, 1), s, has))
        T = [threading.Thread(target=one, args=(i,)) for i in range(k)]; [t.start() for t in T]; [t.join() for t in T]; print("   turn", turn + 1, sorted(out), flush=True)
    b.stop(); dropdb(url)
