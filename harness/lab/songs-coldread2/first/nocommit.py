"""A host that keeps nothing of a GET (docs/INTEGRATION.md: 'a host that does not commit on GET simply does not count plays'): an older drawing of 2.2 MB played ten times on it, and what the database has grown by."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/cold/work")
from rig import *
url = newdb("noc"); migrate(LIVE, url); a = serve(LIVE, url, 7260); P = people(LIVE, url, ["juno"]); pid = newpost(a, P["juno"], drawing(1, music=tune(wav("n", 2_200_000)))); sid = sid_of(url, pid); a.stop()
os.environ.update(env_for(url)); sys.path.insert(0, CHANGE); os.chdir(CHANGE); sys.dont_write_bytecode = True
from flask import request
from app import app, db
fs = app.after_request_funcs[None]; i = next(i for i, f in enumerate(fs) if f.__name__ == "_commit_request_transaction"); was = fs[i]; fs[i] = lambda r: r if request.method in ("GET", "HEAD") else was(r)
size = lambda: q(url, "select pg_total_relation_size('skribl_songs') >> 10, (select count(*) from skribl_songs), pg_database_size(current_database()) >> 10")[0]
print("before", size()); ts = []
for n in range(10): t = time.monotonic(); r = app.test_client().get(f"/api/skribls/{sid}", base_url="http://localhost"); ts.append(round(time.monotonic() - t, 2)); assert r.status_code == 200
print("after ten plays: the songs' table", size()[0] >> 10, "MB, songs in it", size()[1], "; each play", ts)
