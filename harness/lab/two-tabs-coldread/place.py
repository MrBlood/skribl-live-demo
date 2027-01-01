"""1: Ana's comment is a place already (taken back, with Zoe's answer under it, the only one). Zoe takes hers back as Ben answers it. Two people, a press each.
2: Somebody took back a comment that Zoe had answered, and had hearted that answer. They delete their account as Zoe takes the answer back. Nothing held."""
from kit import *
from collections import Counter
import social.accounts as acc
WHY = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,60})", t); WHY[(m.group(1) if m else type(sys.exc_info()[1]).__name__, w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
kit, zoe, ben = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"), person("ben", "Ben"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); no = 0; G = int(os.environ.get("GOES", "40"))
def made(drawn):
    global no; no += 1; clear(); w = person(f"pl{no}", "Pl"); p = new(who=kit); say = lambda who, t, to=None, d=False: Asks(who).post(f"/p/{p}/comments", {"words": t, **({"answer_to": to} if to else {}), **({"payload": DR} if d else {})})["comment"]
    c1 = say(w, "one"); c2 = say(zoe, "two", c1, drawn); return w, p, c1, c2
back = lambda who, c: Asks(who).ask(f"/c/{c}/delete", {}).status_code
for drawn in (False, True):
    said, slow = Counter(), []
    for g in range(G):
        w, p, c1, c2 = made(drawn); assert back(w, c1) == 200; t = time.time()
        s = free([lambda: back(zoe, c2), lambda: Asks(ben).ask(f"/p/{p}/comments", {"words": "Oh", "answer_to": c2}).status_code], .025, g); slow.append(time.time() - t); said[f"Zoe {s[0]}, Ben's answer {s[1]}"] += 1
    print(f"{NAME:12} 1. the last answer under an empty place{' (drawn)' if drawn else ''}, taken back as it is answered: refused {sum(v for k, v in said.items() if '503' in k)} of {G} {dict(said)} longest {max(slow):.1f} s", flush=True)
said, slow = Counter(), []
for g in range(G):
    w, p, c1, c2 = made(False); Asks(w).ask(f"/c/{c2}/like", {"liked": True}); assert back(w, c1) == 200; t = time.time()
    s = free([lambda: leaves(w), lambda: back(zoe, c2)], .05, g); slow.append(time.time() - t); said[f"account {s[0]}, Zoe {s[1]}"] += 1
print(f"{NAME:12} 2. an answer they had hearted, to a comment of theirs that is gone, taken back as they leave: refused {sum(v for k, v in said.items() if '503' in k)} of {G} {dict(said)} longest {max(slow):.1f} s")
print("    ", dict(WHY)); bye()
