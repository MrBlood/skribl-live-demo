"""On the slow database: somebody presses Play on a drawing of an 8 MB photo in the very seconds the pass is writing that one again; and somebody saves a change of theirs, or takes it back. How long each waits, beside how long the same takes with nothing at it.
Asked at the moment the pass's statement is seen at work for more than .25 s (only the large ones are)."""
import os; os.environ.setdefault("RIG_PG", "postgresql://postgres@127.0.0.1:5562")
from lib import *
P, MADE = load(); boss, juno = P["boss"], P["juno"]; url = rig.PG + "/cold2_day"; b = serve(CHANGE, url, int(os.environ.get("PORT", 7220)), SKRIBL_TRUSTED_PROXIES=1)
big = [(i, s, p) for i, s, p in q(url, "select s.id, s.public_id, p.public_id from skribl_posts s join social_posts p on p.skribl_id = s.public_id where pg_column_size(s.payload_json) > 7000000 order by s.id desc")]; print("large:", big)
def timed(fn): t = time.monotonic(); r = fn(); return round(time.monotonic() - t, 2), r
play = lambda sid: NOBODY.get(b, f"/api/skribls/{sid}", {**far(), "Accept-Encoding": "gzip"}, timeout=600)[0]
quiet = [timed(lambda: play(big[0][1])) for _ in range(5)]; print("a play of it with nothing at it:", quiet, flush=True)
quiet = [timed(lambda: juno.post(b, f"/p/{big[0][2]}/edit", {"words": "a large photo"}, timeout=600)[0]) for _ in range(2)]; print("its words changed:", quiet, flush=True)
code = """
import json, os, sys, time
sys.path.insert(0, os.getcwd())
from app import app, db
from skribl import give_room_back
with app.test_request_context():
    at = int(os.environ["AT"]) + 1
    g = give_room_back(before=at, seconds=0, commit=db.session.commit); print("@@", g)
"""
for what in os.environ.get("WHAT", "play,play,save,play").split(","):
    for i, sid, pid in big[:2]:
        pr = subprocess.Popen([PY, "-c", code], cwd=CHANGE, env=env_for(url, AT=i), stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True); seen = None
        with psycopg.connect(url, autocommit=True) as c:
            while pr.poll() is None and not seen:
                r = c.execute("select extract(epoch from clock_timestamp() - query_start) from pg_stat_activity where datname = current_database() and state = 'active' and query like 'UPDATE skribl_posts SET payload_json = CAST%'").fetchone()
                if r and r[0] > .05: seen = round(float(r[0]), 2)
                time.sleep(.02)
        if what == "play": r = timed(lambda: play(sid))
        if what == "save": r = timed(lambda: juno.post(b, f"/p/{pid}/edit", {"words": "a large photo"}, timeout=600)[0])
        out = pr.communicate()[0].split("@@")[-1].strip(); print(what, "of", i, "asked", seen, "s into it: waited", r, "; the pass:", out, flush=True)
b.stop()
