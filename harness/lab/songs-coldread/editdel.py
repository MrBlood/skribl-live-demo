"""One person, two tabs: a change saved and the same post taken back, in nearly the same moment. What is left of it?"""
from lab import *
import collections, logging; logging.disable(logging.CRITICAL)
SPREAD = float(os.environ.get("SPREAD", ".06")); SONG = os.environ.get("SONG", "0") == "1"; ACTS = os.environ.get("ACTS", "edit,delete").split(",")
said = collections.Counter(); t00 = time.time(); n = 0
while time.time() - t00 < float(os.environ.get("SEC", "20")):
    n += 1; raw = wav(f"ed {n}", 800_000)
    pid = with_song(raw) if SONG else Asks(juno).post("/posts", {"words": "w", "payload": drawing()})["post"]; sid = sid_of(pid)
    go = threading.Barrier(2); out = {}; late = random.Random(n).uniform(-SPREAD, SPREAD); d = drawing(lines=MINE)
    if SONG: d["frames"][0]["music"] = tune(raw)
    def act(k):
        c = Asks(juno); go.wait(); time.sleep(max(0, late if k else -late)); a = ACTS[k]
        out[k] = c.ask(f"/p/{pid}/{a}", {} if a == "delete" else {"payload": dict(d, title=f"v{k}"), **({"words": f"words {k}"} if str(k) in os.environ.get("WORDS", "") else {})}).status_code
    ts = [threading.Thread(target=act, args=(k,)) for k in (0, 1)]; [t.start() for t in ts]; [t.join() for t in ts]
    post = one("select skribl_id from social_posts where public_id = ?", pid)
    loose = [r for r in rows("select public_id, replaced_by, length(cast(payload_json as text)) from skribl_posts") if not one("select 1 from social_posts where skribl_id = ?", r[0]) and not r[1]]
    whole = [r for r in rows("select public_id, replaced_by, length(cast(payload_json as text)) from skribl_posts") if r[1] and r[2] > 10]
    dangling = bool(post and post[0] and not one("select 1 from skribl_posts where public_id = ?", post[0]))
    said[(out[0], out[1], "post " + ("there" if post else "gone"), f"drawings in no post: {len(loose)}", f"earlier ones kept whole: {len(whole)}", "POST WITH NO DRAWING" if dangling else "")] += 1
    with OWN.connect() as c: c.execute("delete from social_posts"); c.execute("delete from skribl_posts")
print(TREE.rsplit("/", 1)[-1], ACTS, n, "goes"); [print("  ", v, k) for k, v in said.most_common()]
if SkriblSong: print("   orphans", len(orphans()))
N.SRV.shutdown()
