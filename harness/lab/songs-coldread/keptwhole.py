"""A drawing somebody has drawn back on (two hands: the draw-back names it), changed from two tabs at once: which versions are kept whole?"""
from lab import *
import collections, logging; logging.disable(logging.CRITICAL)
import social.drawback as D
said = collections.Counter(); t00 = time.time(); n = 0; kit = person("kit", "Kit Vale")
while time.time() - t00 < 18:
    n += 1; pid = Asks(juno).post("/posts", {"words": "w", "payload": drawing()})["post"]; sid = sid_of(pid)
    b = Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": drawing(lines=MINE)})["post"]; named = one("select drawn_on_skribl_id from social_posts where public_id = ?", b)[0]
    go = threading.Barrier(2); out = {}; late = random.Random(n).uniform(0, .05)
    def act(k):
        c = Asks(juno); go.wait(); time.sleep(late * k); out[k] = c.ask(f"/p/{pid}/edit", {"payload": dict(drawing(lines=MINE), title=f"v{k}")}).status_code
    ts = [threading.Thread(target=act, args=(k,)) for k in (0, 1)]; [t.start() for t in ts]; [t.join() for t in ts]
    now = sid_of(pid); whole = [r[0] for r in rows("select public_id, length(cast(payload_json as text)) from skribl_posts where replaced_by = ?", now) if r[1] > 10]
    said[(out[0], out[1], "the draw-back names the first" if named == sid else f"names {named}", f"kept whole: {len(whole)}", "of them named by nobody: %d" % sum(1 for w in whole if not one("select 1 from social_posts where drawn_on_skribl_id = ?", w)))] += 1
print(TREE.rsplit("/", 1)[-1], n); [print("  ", v, k) for k, v in said.most_common()]; N.SRV.shutdown()
