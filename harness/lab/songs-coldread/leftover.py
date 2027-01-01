"""The changed drawing that a delete missed: may a stranger still open it? And is it on its maker's page?"""
from lab import *
import logging; logging.disable(logging.CRITICAL)
n = 0
while n < 60:
    n += 1; raw = wav(f"lo {n}", 300_000); pid = with_song(raw); go = threading.Barrier(2); out = {}; late = random.Random(n).uniform(-.06, .06); d = drawing(lines=MINE); d["frames"][0]["music"] = tune(raw)
    def act(k):
        c = Asks(juno); go.wait(); time.sleep(max(0, late if k else -late)); out[k] = c.ask(f"/p/{pid}/" + ("delete" if k else "edit"), {} if k else {"payload": d}).status_code
    ts = [threading.Thread(target=act, args=(k,)) for k in (0, 1)]; [t.start() for t in ts]; [t.join() for t in ts]
    loose = [r[0] for r in rows("select public_id from skribl_posts where replaced_by is null") if not one("select 1 from social_posts where skribl_id = ?", r[0])]
    if out[1] == 200 and loose:
        s = loose[0]; c = Asks(None).c
        print(TREE.rsplit("/", 1)[-1], "after", n, "goes: the post says", out, "; what is left, asked for by somebody signed out:", c.get(f"/api/skribls/{s}", base_url=BASE).status_code, "its page", c.get(f"/s/{s}", base_url=BASE).status_code, "/b/", c.get(f"/b/{s}", base_url=BASE).status_code, "| song held:", one("select count(*) from skribl_post_media")[0] if SkriblSong else "-", "| visibility", one("select visibility from skribl_posts where public_id = ?", s)[0]); break
N.SRV.shutdown()
