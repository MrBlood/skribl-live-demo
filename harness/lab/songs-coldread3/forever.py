"""The page itself, in a browser, on shapes.py's site 24 (one drawing of 20.9 MB among 170, 22 MB of room, nobody else there): pressed, and pressed again, and what it says each time. HOLD=1: on the day's site with somebody's transaction open since before, and what each press adds."""
from pagelib import *
from common import put, gone
M = 1_000_000
def shape(url, go=23, seed0=1):
    rnd = random.Random(f"{seed0} {go}")
    big = [int(rnd.uniform(4, 24) * M) for _ in range(rnd.choice([0, 1, 1, 2, 3]))]; mid = [int(rnd.uniform(.3, 3) * M) for _ in range(rnd.randint(0, 12))]; small = [int(rnd.uniform(.3, 60) * 1000) for _ in range(rnd.choice([0, 20, 150]))]; dead = [int(rnd.uniform(.5, 9) * M) for _ in range(rnd.randint(3, 9))]
    all_ = [(n, False) for n in big + mid + small] + [(n, True) for n in dead]; how = rnd.choice(["mixed", "the large last", "the large first", "the dead first", "the dead last"]); rnd.shuffle(all_)
    if how == "the dead first": all_.sort(key=lambda x: not x[1])
    ids = put(url, [n for n, _ in all_]); gone(url, [i for i, (_, d) in zip(ids, all_) if d], sweep=rnd.random() < .5)
with sync_playwright() as pw:
    br = pw.chromium.launch(); url = newdb("ever"); migrate(CHANGE, url); P2 = people(CHANGE, url, ["boss"], admin=["boss"]); shape(url); s = serve(CHANGE, url, port); pg = see(br, s, P2["boss"]); pg.goto(s.base + "/running"); print("opened:", pg.evaluate(SAID), sizes(url), flush=True)
    for go in range(3):
        n0 = q(url, "select n_tup_upd from pg_stat_user_tables where relname = 'skribl_posts'")[0][0]; r = tap(pg); time.sleep(1.2); print(f"pressed {go + 1}:", r[-1], sizes(url)["table"], "MB; drawings written again", q(url, "select n_tup_upd from pg_stat_user_tables where relname = 'skribl_posts'")[0][0] - n0, flush=True)
    pg.reload(); print("opened again:", pg.evaluate(SAID)); s.stop(); br.close()
