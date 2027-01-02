"""What each unnoticed line is for, made to happen on the tree as it is and on the tree without it: a play holding the last drawing in the file for HELD seconds as its turn comes (a play is some hundredths), nobody else there. How large the table is after one asking.
kept_out_mid.py"""
from common import *
import shutil
CODE4 = """
import json, os, sys, time, threading
sys.path.insert(0, os.getcwd())
from app import app, db
from skribl import give_room_back
import sqlalchemy as sa, psycopg
URL, LAST, HELD = os.environ["DATABASE_URL"], int(os.environ["LAST"]), float(os.environ["HELD"])
c = psycopg.connect(URL); c.execute("select id from skribl_posts where id = %s for no key update", (LAST,)).fetchall(); came = threading.Event()
def turn(conn, cur, sql, params, *_):
    if "SKIP LOCKED" in sql and LAST in (params.values() if isinstance(params, dict) else params) and not came.is_set():
        came.set(); threading.Timer(HELD, lambda: (c.rollback(), c.close())).start()
with app.test_request_context():
    sa.event.listen(db.engine, "after_cursor_execute", turn)
    g = give_room_back(seconds=60, commit=db.session.commit)
    print("@@" + json.dumps([g, db.session.execute(sa.text("select pg_total_relation_size('skribl_posts')")).scalar()]))
"""
trees = {"as it is": [], "no rest between the tries": [("            time.sleep(.05)\n", "")], "one try": [("for _ in range(8):", "for _ in range(1):")], "before the sweep": [("        if passed and not waits:", "        if False:")]}
for name, l in trees.items():
    at = COLD + "/mut/k-" + re.sub(r"\W+", "-", name); shutil.rmtree(at, ignore_errors=True); shutil.copytree(CHANGE, at, ignore=shutil.ignore_patterns(".git", "node_modules", "__pycache__")); t = open(at + "/skribl/room.py").read()
    for x, y in l: assert t.count(x) == 1; t = t.replace(x, y)
    open(at + "/skribl/room.py", "w").write(t); res = []
    for held in (.03, .15, .15, .3):
        url = newdb("kept"); migrate(CHANGE, url); g = put(url, [700_000] * 14); put(url, [300_000] * 20); last = put(url, [700_000])[0]; gone(url, g, sweep=False)
        r = subprocess.run([PY, "-c", CODE4], cwd=at, env=env_for(url, LAST=last, HELD=held), capture_output=True, text=True); o = json.loads(r.stdout.split("@@")[-1]) if "@@" in r.stdout else r.stderr[-400:]; res.append((held, round(o[1] / 1e6, 1) if isinstance(o, list) else o)); dropdb(url)
    print(f"{name}: (held for, MB after) {res}   (holds 6.7, was 17.3 or so)", flush=True); shutil.rmtree(at, ignore_errors=True)
