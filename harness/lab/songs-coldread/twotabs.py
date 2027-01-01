"""The button pressed in two tabs at once, as its page presses it, and somebody posting the same songs meanwhile."""
from lab import *
import logging; logging.disable(logging.CRITICAL)
SIZE = int(os.environ.get("SIZE", "2500000")); MANY = int(os.environ.get("MANY", "36")); SONGS = int(os.environ.get("SONGS", "4")); LATE = float(os.environ.get("LATE", ".4"))
RAWS = [wav(f"t{i}", SIZE) for i in range(SONGS)]
with inside():
    for i in range(MANY): with_song(RAWS[i % SONGS], words=f"older {i}")
said = {}; stop = threading.Event()
def tab(n, late):
    time.sleep(late); at, out = 0, []
    while True:
        t = time.time(); r = Asks(owner).ask("/running/songs", {"after": at}); j = r.get_json(silent=True) or {}
        out.append((r.status_code, j.get("moved"), j.get("after"), j.get("left"), j.get("more"), round(time.time() - t, 2)))
        if r.status_code != 200: break
        at = j["after"]
        if not j["more"]: break
    if out[-1][0] == 200 and not out[-1][3]:
        t = time.time(); r = Asks(owner).ask("/running/songs", {"tidy": True}); out.append(("tidy", (r.get_json(silent=True) or {}).get("ok"), round(time.time() - t, 2)))
    said[n] = out
posts = []
def poster():
    c = Asks(juno); k = 0
    while not stop.is_set():
        k += 1; p = drawing(); p["frames"][0]["music"] = tune(RAWS[k % SONGS]); t = time.time()
        r = c.ask("/posts", {"words": "n", "payload": p}); posts.append((r.status_code, round(time.time() - t, 2))); time.sleep(.1)
ts = [threading.Thread(target=tab, args=(1, 0)), threading.Thread(target=tab, args=(2, LATE))]; q = threading.Thread(target=poster); q.start()
[t.start() for t in ts]; [t.join() for t in ts]; stop.set(); q.join()
print("tab one", said[1]); print("tab two", said[2]); print("posts meanwhile", posts)
import re
bad = [pub for pid, pub, pj in rows("select id, public_id, cast(payload_json as text) from skribl_posts") if set(re.findall(r"/media/([0-9a-f]{64}\.\w+)", pj)) != {k for (k,) in rows("select media_key from skribl_post_media where post_id = ?", pid)} or "data:audio" in pj]
print("songs", one("select count(*) from skribl_songs")[0], "orphans", len(orphans()), "not right:", bad)
N.SRV.shutdown()
