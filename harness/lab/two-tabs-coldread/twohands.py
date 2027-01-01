"""Kit has drawn back on Juno's post. Juno deletes her post (or sends it Back to her Studio) as Kit deletes his draw-back. Two people, one press each."""
from kit import *
from collections import Counter
import social.accounts as acc
why = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,70})", t); why[(m.group(1) if m else type(sys.exc_info()[1]).__name__, w.group(1) if w else t[:60])] += 1; return _r(j)
acc._resting = resting
kit = person("kit", "Kit Vale"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])
def both_():
    clear(); pid = new(); b = Asks(kit).post("/posts", {"words": "", "draw_back": pid, "payload": DR})["post"]; return pid, b
for title, act in (("Juno deletes her post", delete), ("Juno sends it Back to her Studio", studio)):
    for spread in ((.02, .06) if act is delete else (.06,)):
        said = Counter(); slow = []
        for k in range(int(os.environ.get("GOES", "40"))):
            pid, b = both_(); a = time.time(); s = free([lambda: act(pid), lambda: delete(b, kit)], spread, k); slow.append(time.time() - a); said[(f"Juno {s[0]}", f"Kit {s[1]}")] += 1
        tally(f"NOTHING HELD, within {spread*1000:.0f} ms: {title} as Kit deletes his draw-back on it (longest {max(slow):.1f} s)", said)
said = Counter()
for k in range(4):
    pid, b = both_()
    s = race(lambda: delete(b, kit), lambda: delete(pid), "reads", like=r"FOR NO KEY UPDATE" if NEW else r"\bFROM social_posts\b"); said[(f"Kit {s[0]}", f"Juno {s[1]}")] += 1
tally("HELD: Kit's Delete stopped as it has his draw-back's row (on live: as it has read it), Juno's let run, then both", said)
print("      the refusals:", dict(why))
bye()
