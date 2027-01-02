"""A site as large as live's: 75 drawings with a song (2.19 MB each, twenty between them), 230 without (105 MB: most small, some with photos, four of them large). Made on LIVE, kept as c4_day to copy."""
import sys
import pickle
from rig import *
os.environ["KEEP"] = "1"
NAME = os.environ.get("NAME", "c4_day")
with psycopg.connect(PG + "/postgres", autocommit=True) as c:
    c.execute(f"drop database if exists {NAME} with (force)"); c.execute(f"create database {NAME}")
url = PG + "/" + NAME; migrate(LIVE, url); a = serve(LIVE, url, int(os.environ["MKPORT"]))
P = people(LIVE, url, ["boss", "juno", "ana", "ben", "cleo", "dot"], admin=["boss"]); names = ["juno", "ana", "ben", "cleo", "dot", "boss"]
songs = [wav(f"day {i}", 2_190_000) for i in range(int(os.environ.get("UNIQUE", 20)))]
rnd = random.Random(5); kinds = [True] * 75 + [False] * 230; rnd.shuffle(kinds)
pics = {kb: [jpeg(f"{kb} {i}", kb) for i in range(3)] for kb in (60, 200, 700, 2000)}
MADE = {}; t = time.time()
def one(i):
    w = names[i % 6]
    if kinds[i]: p = drawing(i, 1500, music=tune(songs[i % len(songs)]))
    else:
        kb = rnd.choice([0, 0, 0, 60, 60, 200, 200, 700, 700, 2000] if not os.environ.get("HEAVY") else [0, 0, 60, 200, 200, 700, 700, 700, 2000, 2000]); p = drawing(i, rnd.choice([120, 1500, 3900]), **({"photo": rnd.choice(pics[kb])} if kb else {}))
    MADE[i] = (newpost(a, P[w], p, f"day {i}"), w)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex: list(ex.map(one, range(len(kinds))))
a.stop()
print("made in", round(time.time() - t), "s;", q(url, "select pg_size_pretty(pg_database_size(current_database())), pg_size_pretty(pg_total_relation_size('skribl_posts'))"))
pickle.dump((P, MADE), open(os.environ["MKOUT"], "wb"))
