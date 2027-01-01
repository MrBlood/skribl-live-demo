"""The other small switches, as the post goes; each by who presses it. Nothing held."""
from kit import *
from collections import Counter
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind")
def quote(): return Asks(zoe).post("/posts", {"words": "Look", "quote": A["pid"], "payload": drawing()})["post"]
A = {}
T = {"who can quote": ("/quote-by", {"by": "nobody"}), "who can comment": ("/comment-by", {"by": "nobody"})}
for name_, (path, body) in T.items():
    said = Counter()
    for k in range(25):
        clear(); pid = new(); s = free([lambda: Asks(juno).ask(f"/p/{pid}{path}", body).status_code, lambda: delete(pid)], .025, k); said[(f"the switch {s[0]}", f"Delete {s[1]}")] += 1
    tally(f"{name_}, as Juno deletes the post in another tab", said)
said = Counter()
for k in range(25):
    clear(); A["pid"] = new(); q = quote(); s = free([lambda: Asks(juno).ask(f"/p/{q}/detach", {"out": True, "detach": True, "detached": True}).status_code, lambda: delete(q, zoe)], .025, k); said[(f"Juno {s[0]}", f"Zoe's Delete {s[1]}")] += 1
tally("Juno takes her drawing out of Zoe's quote, as Zoe deletes it", said)
# somebody deletes a post while somebody else saves a big change to the post that quotes it: how long does the Delete take?
import statistics
raw = wav("qq", 6_000_000); d = drawing(lines=CHANGED); d["frames"][0]["music"] = tune(raw); took, alone, codes = [], [], Counter()
for k in range(10):
    clear(); A["pid"] = new(); q = quote(); c = Asks(zoe); t = {}
    def dels():
        time.sleep(.09); a = time.time(); r = delete(A["pid"]); took.append(time.time() - a); return r
    s = free([lambda: c.ask(f"/p/{q}/edit", {"payload": d}).status_code, dels], .001, k); codes[tuple(s)] += 1
    p2 = new(); a = time.time(); delete(p2); alone.append(time.time() - a)
print(f"{NAME:12} Juno deletes her post while Zoe saves a 6 MB change to the post that quotes it: median {statistics.median(took):.2f} s, longest {max(took):.2f} (alone {statistics.median(alone):.2f}); {dict(codes)}")
bye()
