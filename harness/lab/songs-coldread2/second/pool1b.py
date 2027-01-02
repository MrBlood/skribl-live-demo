"""One connection in the pool, one person, one page at a time, on either tree: what waits for a second."""
from lib import *
P, MADE = load(); boss, juno = P["boss"], P["juno"]
for name, tree in (("live", LIVE), ("change", CHANGE)):
    url = copydb("cold2_moved"); b = serve(tree, url, int(os.environ.get("PORT", 7300)), PYTHONPATH=MINE + "/site1", POOL1=1, SAYWAIT=1); sid = q(url, "select public_id from skribl_posts where not has_audio limit 1")[0][0]; out = []
    for what, fn in (("Home", lambda: juno.get(b, "/")[0]), ("Home again", lambda: juno.get(b, "/")[0]), ("a play", lambda: NOBODY.get(b, f"/api/skribls/{sid}")[0]), ("a post", lambda: juno.post(b, "/posts", {"words": "x", "payload": drawing(1, 60)})[0])) + ((("the room", lambda: told(press(b, boss, songs=False))[40:]),) if name == "change" else ()):
        t = time.monotonic(); r = fn(); out.append((what, r, round(time.monotonic() - t, 1)))
    print(name, out); print("   ", "\n    ".join(l for l in open(b.log.name).read().splitlines() if "WAITS" in l)[:1500]); b.stop(); dropdb(url)
