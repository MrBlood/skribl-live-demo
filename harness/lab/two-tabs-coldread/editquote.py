"""Juno deletes her post (or sends it Back to her Studio) as Zoe saves a change to her post that quotes it, or Kit changes the words of his draw-back on it, or somebody takes back a comment of theirs on it. Two people, a press each, nothing held."""
from kit import *
from collections import Counter, defaultdict
import social.accounts as acc
why = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,90})", t); why[(m.group(1) if m else type(sys.exc_info()[1]).__name__, w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); CH = drawing(lines=CHANGED)
def quote(): a = new(); return a, Asks(zoe).post("/posts", {"words": "Look", "quote": a, "payload": DR})["post"]
def back(): a = new(); return a, Asks(kit).post("/posts", {"words": "Mine", "draw_back": a, "payload": DR})["post"]
def said_on(): a = new(); c = Asks(kit).post(f"/p/{a}/comments", {"words": "Oh!"})["comment"]; return a, c
def talked():
    a, c = said_on(); assert Asks(zoe).ask(f"/p/{a}/comments", {"words": "Yes!", "answer_to": c}).status_code == 200; return a, c
PAIRS = {"Zoe changes the words of her quote of it": (quote, lambda b: Asks(zoe).ask(f"/p/{b}/edit", {"words": "Look at this"}).status_code),
         "Zoe changes the words and the drawing of her quote of it": (quote, lambda b: Asks(zoe).ask(f"/p/{b}/edit", {"words": "Look at this", "payload": CH}).status_code),
         "Kit changes the words of his draw-back on it": (back, lambda b: Asks(kit).ask(f"/p/{b}/edit", {"words": "Ours"}).status_code),
         "Kit takes back his comment on it": (said_on, lambda c: Asks(kit).ask(f"/c/{c}/delete", {}).status_code),
         "Kit takes back his comment on it, which Zoe answered": (talked, lambda c: Asks(kit).ask(f"/c/{c}/delete", {}).status_code)}
G = int(os.environ.get("GOES", "24")); W = float(os.environ.get("WITHIN", ".03"))
for does, f in (("deletes her post", delete), ("sends it Back to her Studio", studio)):
    for name_, (make, act) in PAIRS.items():
        said, slow = Counter(), []
        for k in range(G):
            clear(); a, b = make(); t = time.time(); s = free([lambda: f(a), lambda: act(b)], W, k); slow.append(time.time() - t); said[f"{s[0]} and {s[1]}"] += 1
        bad = sum(v for k, v in said.items() if "503" in k or "500" in k)
        print(f"{NAME:12} Juno {does}, {name_:58} refused {bad:2} of {G} {dict(said)} longest {max(slow):.1f} s")
print("   the refusals:", dict(why)); bye()
