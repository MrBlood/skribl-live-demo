"""Sites of every shape, made at random (one huge drawing to hundreds of small; much taken back or little; the large ones first, last or anywhere), nobody else there: the button's own asking, whole, as the page asks it. The table never comes out larger than it was; every drawing the same to the letter; and what is said is so.
shapes.py GOES [seed]"""
from common import *
seed0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1; port = int(os.environ.get("PORT", 7270)); tpl = newdb("shape"); migrate(CHANGE, tpl); P = people(CHANGE, tpl, ["boss"], admin=["boss"]); boss = P["boss"]
from lib import copydb
M = 1_000_000; worst = []
for go in range(int(sys.argv[1])):
    rnd = random.Random(f"{seed0} {go}"); url = copydb(tpl.rsplit("/", 1)[1]); b = serve(CHANGE, url, port)      # (each a table of its own: VACUUM FULL leaves the toast of what is only just dead behind for good)
    big = [int(rnd.uniform(4, 24) * M) for _ in range(rnd.choice([0, 1, 1, 2, 3]))]; mid = [int(rnd.uniform(.3, 3) * M) for _ in range(rnd.randint(0, 12))]; small = [int(rnd.uniform(.3, 60) * 1000) for _ in range(rnd.choice([0, 20, 150]))]; dead = [int(rnd.uniform(.5, 9) * M) for _ in range(rnd.randint(3, 9))]
    all_ = [(n, False) for n in big + mid + small] + [(n, True) for n in dead]; how = rnd.choice(["mixed", "the large last", "the large first", "the dead first", "the dead last"]); rnd.shuffle(all_)
    if how == "the large last": all_.sort(key=lambda x: x[0] > 4 * M and not x[1])
    if how == "the large first": all_.sort(key=lambda x: not (x[0] > 4 * M and not x[1]))
    if how == "the dead first": all_.sort(key=lambda x: not x[1])
    if how == "the dead last": all_.sort(key=lambda x: x[1])
    ids = put(url, [n for n, _ in all_]); gone(url, [i for i, (_, d) in zip(ids, all_) if d], sweep=rnd.random() < .5)
    was, z0 = letters(url), sizes(url); told_ = []
    for press_ in range(2):
        before, goes, wrote, asks = None, 0, 0, 0; top = 0
        while True:
            s, j = boss.post(b, "/running/songs", {"tidy": True, "before": before}, timeout=600); assert s == 200, (s, j); asks += 1; wrote += j["written"]; before = j["before"]; top = max(top, sizes(url)["table"])
            if j["more"]: continue
            goes += 1
            if j["still"] and not j["waits"] and goes < 3: before = None; continue
            break
        told_.append((asks, wrote, "waits" if j["waits"] else "", round(j["still"] / 1e6, 1), sizes(url)["table"], "the most", top))
    z1 = sizes(url); same = letters(url) == was; larger = told_[0][4] > z0["table"] + .3
    flag = ("  <-- LARGER" if larger else "") + ("" if same else "  <-- NOT THE SAME") + ("  <-- SAYS IT IS IN USE, AND NOBODY IS THERE" if told_[0][3] else "") + ("  <-- waits, AND NOBODY IS THERE" if told_[0][2] else "")
    print(f"{go + 1} {how}: {len(big)} large {[round(x / 1e6) for x in big]}, {len(mid)} of a few MB, {len(small)} small, {len(dead)} taken back: {z0['table']} (holds {z0['held']}) ->", told_, flag, flush=True); b.stop(); dropdb(url)
