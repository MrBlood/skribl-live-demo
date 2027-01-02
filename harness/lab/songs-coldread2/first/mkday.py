"""The site as its owner's own card said it on Jan 1: 75 drawings with music (219 MB, twenty songs between them), 105 MB of other drawings and photos; made on what is LIVE. Kept as a database to copy (cold_day)."""
import pickle
from rig import *
os.environ["KEEP"] = "1"
with psycopg.connect(PG + "/postgres", autocommit=True) as c:
    c.execute("drop database if exists cold_day with (force)"); c.execute("create database cold_day")
url = PG + "/cold_day"; migrate(LIVE, url); a = serve(LIVE, url, 7140)
P = people(LIVE, url, ["boss", "juno", "ana", "ben", "cleo", "dot"], admin=["boss"]); names = ["juno", "ana", "ben", "cleo", "dot", "boss"]
songs = [wav(f"day {i}", 2_190_000) for i in range(20)]; pics = [jpeg(i, 1300) for i in range(12)]
MADE = {}; t = time.time()
def one(i):
    w = names[i % 6]
    if i < 75: p = drawing(i, 1500, music=tune(songs[i % 20]))
    else: p = drawing(i, 1500, photo=pics[i % 12])
    MADE[i] = (newpost(a, P[w], p, f"day {i}"), w)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(3) as ex: list(ex.map(one, range(135)))
a.stop()
print("made in", round(time.time() - t), "s;", q(url, "select pg_size_pretty(pg_database_size('cold_day')), pg_size_pretty(pg_total_relation_size('skribl_posts'))"))
pickle.dump((P, MADE), open(WORK + "/day.pkl", "wb"))
