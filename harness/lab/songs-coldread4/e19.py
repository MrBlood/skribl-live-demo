"""OPENED AFTER THE FIRST ASKING (a backup that begins as the button is at work), on a table with a great deal of room: how much is written before it is found out, and what the table does. And the same with a slow start: it stays for three presses."""
from base import *
import base as _b
CODE = PAGE.replace("    out = []", """    out = []
    import psycopg, skribl.room as room
    was_, n_ = room._AGAIN, [0]
    give_ = give_room_back; H = []
    def give_room_back(**k):
        g = give_(**dict(k, seconds=float(os.environ.get("SECS", .6)))); n_[0] += 1
        if n_[0] == 1: c = psycopg.connect(os.environ["DATABASE_URL"]); c.execute("set transaction isolation level repeatable read"); c.execute("select count(*) from skribl_posts"); H.append(c)
        print("  asking", n_[0], g, "table", round(size() / 1e6, 1), file=sys.stderr); db.session.commit(); return g
""", 1)
u = fresh("mid"); ids = bulk(u, [500_000] * 400); gone(u, [i for n, i in enumerate(ids) if n % 5 >= 2], sweep=True); was = letters(u); print(sizes(u))
r = subprocess.run([PY, "-c", CODE], cwd=CHANGE, env=env_for(u, PRESSES=3), capture_output=True, text=True); print("\n".join(l for l in r.stderr.splitlines() if l.startswith("  asking"))[:1800]); x = json.loads(r.stdout.split("@@")[-1]) if "@@" in r.stdout else r.stderr[-900:]; print(show(x), sizes(u)["table"], "MB; the same", letters(u) == was); dropdb(u)
