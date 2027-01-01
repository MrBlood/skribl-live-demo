"""How long is a song left when the last two go together? The next let-go a minute later, and one two hours later."""
from lab import *
import datetime, logging; logging.disable(logging.CRITICAL)
kit = person("kit", "Kit Vale"); n = 0
while not orphans() and n < 80:
    n += 1; raw = wav(f"l2 {n}", 1_200_000); pids = [with_song(raw, who=w) for w in (juno, kit)]; go = threading.Barrier(2)
    def act(k): c = Asks((juno, kit)[k]); go.wait(); c.ask(f"/p/{pids[k]}/delete", {})
    ts = [threading.Thread(target=act, args=(k,)) for k in (0, 1)]; [t.start() for t in ts]; [t.join() for t in ts]
print("left after", n, "goes:", len(orphans()))
def later():
    p = with_song(wav("other")); Asks(juno).ask(f"/p/{p}/delete", {}); return len(orphans())
print("somebody lets another song go at once:", later()); q = Asks(juno).post("/posts", {"words": "w", "payload": drawing()})["post"]
with OWN.connect() as c: c.execute("update skribl_songs set kept_at = kept_at - interval '2 hours'")
Asks(juno).ask(f"/p/{q}/delete", {}); print("two hours on, a drawing with no song taken back:", len(orphans())); print("...and one with a song:", later()); N.SRV.shutdown()
