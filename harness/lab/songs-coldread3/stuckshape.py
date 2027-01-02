"""One shape of shapes.py again (its go number), with every drawing's place in the file as it goes: what stays at the end, and why.
stuckshape.py <go> [seed]"""
from common import *
from ends import owners
DIAG = CHANGE.replace("/coldread", "/coldread-diag")
CODE3 = """
import json, os, sys, time
sys.path.insert(0, os.getcwd())
from app import app, db
import skribl.room as room
import sqlalchemy as sa
with app.test_request_context():
    out, at = [], None
    while True:
        g = room.give_room_back(before=at, commit=db.session.commit); at = g["before"]; out.append(g)
        if not g["more"]: break
print("@@" + json.dumps([out, room.LOG]))
"""
M = 1_000_000; go = int(sys.argv[1]) - 1; seed0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1
url = newdb("stuck"); migrate(CHANGE, url)
rnd = random.Random(f"{seed0} {go}")
big = [int(rnd.uniform(4, 24) * M) for _ in range(rnd.choice([0, 1, 1, 2, 3]))]; mid = [int(rnd.uniform(.3, 3) * M) for _ in range(rnd.randint(0, 12))]; small = [int(rnd.uniform(.3, 60) * 1000) for _ in range(rnd.choice([0, 20, 150]))]; dead = [int(rnd.uniform(.5, 9) * M) for _ in range(rnd.randint(3, 9))]
all_ = [(n, False) for n in big + mid + small] + [(n, True) for n in dead]; how = rnd.choice(["mixed", "the large last", "the large first", "the dead first", "the dead last"]); rnd.shuffle(all_)
if how == "the large last": all_.sort(key=lambda x: x[0] > 4 * M and not x[1])
if how == "the large first": all_.sort(key=lambda x: not (x[0] > 4 * M and not x[1]))
if how == "the dead first": all_.sort(key=lambda x: not x[1])
if how == "the dead last": all_.sort(key=lambda x: x[1])
ids = put(url, [n for n, _ in all_]); gone(url, [i for i, (_, d) in zip(ids, all_) if d], sweep=rnd.random() < .5)
print(how, "before", sizes(url)); print("  at the end:", *owners(url, 8), sep="\n     "); size = dict(q(url, "select id, pg_column_size(payload_json) from skribl_posts"))
for p in range(int(os.environ.get("PASSES", 2))):
    r = subprocess.run([PY, "-c", CODE3], cwd=DIAG, env=env_for(url), capture_output=True, text=True)
    if "@@" not in r.stdout: print(r.stderr[-1500:]); break
    out, log = json.loads(r.stdout.split("@@")[-1])
    print(f"== pass {p + 1}:", out)
    for x in log: print("    ", f"{x[0]} drawing {x[1]} of {size.get(x[1], 0) / 1e6:.2f} MB: {x[2]}, to {x[3][1] * 8192 / 1e6:.1f}..{x[3][2] * 8192 / 1e6:.1f} MB" if x[0] == "again" else f"{x[0]}: the file {x[1] * 8192 / 1e6 if isinstance(x[1], int) else x[1]:.1f} MB; {x[2:]}")
    print("  then", sizes(url)); print("  at the end:", *owners(url, 6), sep="\n     ")
