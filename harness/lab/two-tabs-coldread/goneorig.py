"""Kit has a draw-back on something of Juno's that is gone already (or a post that quotes a comment of hers), and Juno has hearted and commented on it. She deletes her account as he deletes that post. Two people, a press each."""
from kit import *
from collections import Counter
import social.accounts as acc
why = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,80})", t); why[("Kit's", m.group(1) if m else type(sys.exc_info()[1]).__name__, w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); n = 0
def made(kind):
    global n; n += 1; clear(); w = person(f"go{n}", "Go")
    if kind == "a draw-back on what is gone":
        a = new(who=w); b = Asks(kit).post("/posts", {"words": "", "draw_back": a, "payload": DR})["post"]; assert delete(a, w) == 200
    else:
        z = new(who=zoe); c = Asks(w).post(f"/p/{z}/comments", {"words": "Lovely"}); b = Asks(kit).post("/posts", {"words": "She is right", "quote_comment": c["comment"], "payload": DR})["post"]
    assert Asks(w).ask(f"/p/{b}/like", {"liked": True}).status_code == 200; Asks(w).ask(f"/p/{b}/comments", {"words": "Oh!"})
    return w, b
for kind in ("a draw-back on what is gone", "a quote of a comment of hers"):
    said, slow = Counter(), []
    for k in range(int(os.environ.get("GOES", "24"))):
        w, b = made(kind); a = time.time(); s = free([lambda: leaves(w), lambda: delete(b, kit)], .06, k); slow.append(time.time() - a); said[(f"her account {s[0]}", f"his Delete {s[1]}")] += 1
    tally(f"{kind}: NOTHING HELD, within 60 ms (longest {max(slow):.1f} s)", said)
print("      ", dict(why)); bye()
