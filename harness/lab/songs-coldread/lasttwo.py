"""Two people take back, in nearly the same moment, the last two drawings that have one song (or one takes it back and the other changes theirs to have none). Nothing held."""
from lab import *
import collections, logging; logging.disable(logging.CRITICAL)
ACTS = os.environ.get("ACTS", "delete,delete").split(","); SPREAD = float(os.environ.get("SPREAD", ".02")); SIZE = int(os.environ.get("SIZE", "1500000"))
kit = person("kit", "Kit Vale"); said = collections.Counter(); t00 = time.time(); n = 0
while time.time() - t00 < float(os.environ.get("SEC", "16")):
    n += 1; raw = wav(f"lt {n}", SIZE); pids = [with_song(raw, who=w) for w in (juno, kit)]; go = threading.Barrier(2); out = {}; late = random.Random(n).uniform(0, SPREAD)
    def act(k):
        c = Asks((juno, kit)[k]); go.wait(); time.sleep(late * k); a = ACTS[k]
        out[k] = c.ask(f"/p/{pids[k]}/{a}", {} if a == "delete" else {"payload": drawing(lines=MINE)}).status_code
    ts = [threading.Thread(target=act, args=(k,)) for k in (0, 1)]; [t.start() for t in ts]; [t.join() for t in ts]
    held = one("select count(*) from skribl_post_media where media_key = ?", name(raw))[0]; there = one("select count(*) from skribl_songs where key = ?", name(raw))[0]
    said[(out[0], out[1], f"held by {held}", "SONG LEFT" if there else "gone")] += 1
print(TREE.rsplit("/", 1)[-1], ACTS, n, "goes", dict(said), "| songs nobody holds:", len(orphans()))
gone = with_song(wav("any other")); Asks(juno).ask(f"/p/{gone}/delete", {}); print("   after the next song is let go:", len(orphans()))
N.SRV.shutdown()
