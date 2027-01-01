"""One person, two tabs: a change is saved as the same post is sent Back to the Studio. Is the change anywhere afterwards? Nothing held."""
from lab import *
import collections, logging; logging.disable(logging.CRITICAL)
said = collections.Counter(); t00 = time.time(); n = 0; SPREAD = float(os.environ.get("SPREAD", ".05")); BIG = [line(VIOLET, (.1, .1 + i / 60), (.9, .2 + i / 60)) for i in range(40)]
mark = "#12ab34"; BIG_SONG = tune(wav("st", 3_000_000))
while time.time() - t00 < float(os.environ.get("SEC", "24")):
    n += 1; pid = Asks(juno).post("/posts", {"words": "w", "payload": drawing(lines=BIG)})["post"]; d = drawing(lines=[line(mark, (.1, .5), (.9, .5))] + BIG)
    d["frames"][0]["music"] = BIG_SONG; go = threading.Barrier(2); out = {}; late = random.Random(n).uniform(-SPREAD, SPREAD)
    def save(): c = Asks(juno); go.wait(); out["save"] = c.ask(f"/p/{pid}/edit", {"payload": d}).status_code
    def back(): c = Asks(juno); go.wait(); time.sleep(.03 + abs(late)); out["studio"] = c.ask(f"/p/{pid}/studio", {}).status_code
    ts = [threading.Thread(target=f) for f in (save, back)]; [t.start() for t in ts]; [t.join() for t in ts]
    drafts = [mark in r[0] for r in rows("select cast(payload_json as text) from skribl_drafts")]; kept = [mark in r[0] for r in rows("select cast(payload_json as text) from skribl_posts")]
    post = one("select 1 from social_posts where public_id = ?", pid)
    said[(f"save {out['save']}", f"studio {out['studio']}", "post " + ("there" if post else "gone"), f"the change is in the draft: {any(drafts)}", f"in a drawing: {any(kept)}", "" if out["save"] != 200 or any(drafts) or any(kept) else "*** THE SAVED CHANGE IS NOWHERE")] += 1
    with OWN.connect() as c: c.execute("delete from social_posts"); c.execute("delete from skribl_posts"); c.execute("delete from skribl_drafts")
print(TREE.rsplit("/", 1)[-1], n, "goes"); [print("  ", v, k) for k, v in said.most_common()]; N.SRV.shutdown()
