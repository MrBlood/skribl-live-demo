"""Sites the size of live's own (75 drawings whose 2.9 MB song has just moved out, in among 230 that have none and hold about 105 MB), with a few drawings that carry a large photo (one photo may be 8 MB, which is 10.7 kept), nobody else there. The button, as the page asks it, pressed twice.
likelive.py GOES [seed]   LARGE=5,10.7 (MB each) MANY=1,4 (how many of them)"""
from common import *
seed0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1; port = int(os.environ.get("PORT", 7280)); url = newdb("like"); migrate(CHANGE, url); P = people(CHANGE, url, ["boss"], admin=["boss"]); boss = P["boss"]; b = serve(CHANGE, url, port)
M = 1_000_000; lo, hi = map(float, os.environ.get("LARGE", "5,10.7").split(",")); m0, m1 = map(int, os.environ.get("MANY", "1,4").split(",")); rest = float(os.environ.get("REST", 1))
for go in range(int(sys.argv[1])):
    rnd = random.Random(f"{seed0} {go}"); q(url, "truncate skribl_posts cascade")
    big = [int(rnd.uniform(lo, hi) * M) for _ in range(rnd.randint(m0, m1))]; mid = [int(rnd.uniform(.3, 3) * M * rest) for _ in range(rnd.randint(25, 45))]; small = [int(rnd.uniform(.3, 120) * 1000) for _ in range(190)]; songs = [int(2.9 * M) for _ in range(75)]
    all_ = [(n, False) for n in big + mid + small] + [(n, True) for n in songs]; rnd.shuffle(all_)
    ids = put(url, [n for n, _ in all_]); where = [i for i, (n, d) in zip(ids, all_) if n > 4 * M and not d]
    q(url, "update skribl_posts set payload_json = json_build_object('frames', json_build_array(json_build_object('strokes', json_build_array(), 'x', left(payload_json::text, 20000)))) where id = any(%s)", [i for i, (_, d) in zip(ids, all_) if d])
    was, z0 = letters(url), sizes(url); told_ = []
    for press_ in range(int(os.environ.get("PRESSES", 2))):
        before, goes, wrote, asks = None, 0, 0, 0
        while True:
            s, j = boss.post(b, "/running/songs", {"tidy": True, "before": before}, timeout=600); assert s == 200, (s, j); asks += 1; wrote += j["written"]; before = j["before"]
            if j["more"]: continue
            goes += 1
            if j["still"] and not j["waits"] and goes < 3: before = None; continue
            break
        told_.append((f"{goes} passes", asks, wrote, "waits" if j["waits"] else "", "still", round(j["still"] / 1e6, 1), "table", sizes(url)["table"]))
    same = letters(url) == was
    print(f"{go + 1}: {len(big)} large {[round(x / 1e6, 1) for x in big]} at {where} of {len(ids)}, holds {z0['held']}: {z0['table']} ->", *told_, "" if same else "  <-- NOT THE SAME", "  <-- SAYS IN USE, NOBODY THERE" if told_[-1][5] else "", "  <-- waits, NOBODY THERE" if told_[0][3] else "", flush=True)
b.stop()
