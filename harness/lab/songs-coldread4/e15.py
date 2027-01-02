"""SQLite: the page's own answers, the room said, and the button pressed."""
from base import *
import tempfile
d = tempfile.mkdtemp(dir=COLD); u = f"sqlite:///{d}/s.db"; migrate(CHANGE, u); P = people(CHANGE, u, ["boss", "juno"], admin=["boss"]); a = serve(CHANGE, u, 7540, SKRIBL_SONGS_ONCE=0); S_ = [wav(f"s {i}", 1_500_000) for i in range(4)]; pids = [newpost(a, P["juno"], drawing(f"c {i}", 300, music=tune(S_[i % 4])), "x") for i in range(20)]; a.stop()
b = serve(CHANGE, u, 7540); size = lambda: round(os.path.getsize(f"{d}/s.db") / 1e6, 1); print("before", size(), "MB", card(b, P["boss"])); o = press(b, P["boss"]); print("pressed", told(o), size(), "MB", card(b, P["boss"]))
import sqlite3
c = sqlite3.connect(f"{d}/s.db"); sid = dict(c.execute("select public_id, skribl_id from social_posts")); bad = [p for i, p in enumerate(pids) if json.loads(NOBODY.get(b, f"/api/skribls/{sid[p]}")[2])["skribl"]["frames"][0]["music"]["data"] != url_of(S_[i % 4])]; print("not as they were:", bad); b.stop()
import shutil; shutil.rmtree(d)
