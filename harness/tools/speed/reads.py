"""What a page of Blooby asks the database, counted: python reads.py TREE SITE_FOLDER [who] path..."""
import json, os, re, shutil, sys, tempfile, time, collections
TREE, SITE, WHO = sys.argv[1], sys.argv[2], sys.argv[3]
paths = sys.argv[4:]
site = json.load(open(SITE + "/site.json")); state = json.load(open(SITE + "/STATE.json"))
tmp = tempfile.mkdtemp(); shutil.copy(SITE + "/site.db", tmp + "/site.db")
for ext in ("-wal", "-shm"):
    if os.path.exists(SITE + "/site.db" + ext): shutil.copy(SITE + "/site.db" + ext, tmp + "/site.db" + ext)
os.environ.update(site["env"]); os.environ["DATABASE_URL"] = f"sqlite:///{tmp}/site.db"
os.chdir(TREE); sys.path.insert(0, TREE)
from app import app, db
import sqlalchemy as sa
seen = []
@sa.event.listens_for(sa.engine.Engine, "before_cursor_execute")
def _b(conn, cur, stmt, params, ctx, many): ctx._t0 = time.perf_counter()
@sa.event.listens_for(sa.engine.Engine, "after_cursor_execute")
def _a(conn, cur, stmt, params, ctx, many): seen.append((stmt, (time.perf_counter() - ctx._t0) * 1000, params))
c = app.test_client()
if WHO != "nobody":
    for k in state["people"][WHO]["cookies"]: c.set_cookie(k["name"], k["value"], domain="localhost", path=k.get("path", "/"))
for path in paths:
    c.get(path, base_url="http://localhost:5002")
    seen.clear(); t = time.perf_counter(); r = c.get(path, base_url="http://localhost:5002"); ms = (time.perf_counter() - t) * 1000
    q = [s for s in seen if not s[0].lstrip().upper().startswith(("PRAGMA", "SAVEPOINT", "RELEASE", "BEGIN"))]
    shape = collections.Counter(re.sub(r"\s+", " ", re.sub(r"\([?, ]+\)", "(…)", s[0])) for s in q)
    print(f"\n== {WHO} {path} -> {r.status_code}, {len(r.get_data()):,} B, {ms:.0f} ms, {len(q)} reads taking {sum(s[1] for s in q):.1f} ms in the database")
    for s, n in shape.most_common():
        ms_ = sum(x[1] for x in q if re.sub(r"\s+", " ", re.sub(r"\([?, ]+\)", "(…)", x[0])) == s)
        froms = re.findall(r"\bFROM (\w+)|\bJOIN (\w+)", s); print(f"  x{n} {ms_:5.2f} ms  {s[:7]} {len(s):5} chars  from {','.join(dict.fromkeys(a or b for a, b in froms))}")
