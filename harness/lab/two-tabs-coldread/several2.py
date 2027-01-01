"""One post of Juno's that several people hang things on: Kit quoted it and then drew back on it (twice), Zoe and Ben the same. Juno deletes it, or sends it back, as one of them leaves, or they all change theirs, or take theirs back. Nothing held."""
from kit import *
from collections import Counter
import social.accounts as acc
WHY = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,60})", t); WHY[(m.group(1) if m else type(sys.exc_info()[1]).__name__, w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); no = 0; G = int(os.environ.get("GOES", "10")); W = .04
q = lambda who, path, body: Asks(who).ask(path, body).status_code
def made(edited):
    global no; no += 1; clear(); ps = [person(f"se{no}{c}", c.upper() * 2) for c in "jkzb"]; j = ps[0]; a = new(who=j); hung = []
    for who in ps[1:]:
        hung.append((who, Asks(who).post("/posts", {"words": "Look", "quote": a})["post"])); hung.append((who, Asks(who).post("/posts", {"words": "M", "draw_back": a, "payload": DR})["post"])); hung.append((who, Asks(who).post("/posts", {"words": "Again", "draw_back": a, "payload": DR})["post"]))
    if edited:      # (some of them changed since, so in the table they are not in the order they were made)
        for who, b in (hung[0], hung[1], hung[4]): q(who, f"/p/{b}/edit", {"words": "Changed once"})
    return ps, a, hung
words = lambda who, b: q(who, f"/p/{b}/edit", {"words": f"W{random.random():.3f}"})
CASES = {"Kit leaves": lambda ps, a, h: [lambda: leaves(ps[1])], "Kit and Zoe leave": lambda ps, a, h: [lambda: leaves(ps[1]), lambda: leaves(ps[2])],
         "all of them change the words of theirs": lambda ps, a, h: [(lambda w, b: lambda: words(w, b))(w, b) for w, b in h[:6]], "all of them take theirs back": lambda ps, a, h: [(lambda w, b: lambda: delete(b, w))(w, b) for w, b in h[:6]],
         "two more draw back and one quotes": lambda ps, a, h: [lambda: q(ps[1], "/posts", {"words": "", "draw_back": a, "payload": DR}), lambda: q(ps[2], "/posts", {"words": "", "draw_back": a, "payload": DR}), lambda: q(ps[3], "/posts", {"words": "L", "quote": a, "payload": DR})]}
for does in filter(None, os.environ.get("DOES", "Delete,Studio,her account").split(",")):
    out = []
    for name_, mk in CASES.items():
        if os.environ.get("CASE") and name_ not in os.environ["CASE"].split(","): continue
        bad, left_ = Counter(), 0
        for g in range(G):
            ps, a, h = made(g % 2); first = {"Delete": lambda: delete(a, ps[0]), "Studio": lambda: studio(a, ps[0]), "her account": lambda: leaves(ps[0])}[does]
            s = free([first, *mk(ps, a, h)], W, g)
            if any(str(v)[:1] == "5" or str(v).startswith("Dead") for v in s): bad[" ".join(sorted(str(v) for v in s if str(v)[:1] == "5" or str(v).startswith("Dead"))) + (" (hers)" if str(s[0])[:1] == "5" or str(s[0]).startswith("Dead") else "")] += 1
            named = {r[0] for r in rows("select skribl_id from social_posts union select skribl_id from social_comments union select drawn_on_skribl_id from social_posts")}; left_ += any(u["id"] not in named and not u["newer"] for u in up())
        out.append(f"{name_}: {sum(bad.values())}" + (f" {dict(bad)}" if bad else "") + (f" LEFT UP {left_}" if left_ else ""))
    print(f"{NAME:12} {does}, goes with somebody refused, of {G}: " + "; ".join(out), flush=True)
print("    ", dict(WHY)); bye()
