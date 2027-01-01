"""Somebody deletes their account beside each thing somebody else may be doing to what hangs from theirs (they had hearted it and said something on it), the original there, or gone already."""
from kit import *
from collections import Counter
import social.accounts as acc
WHY = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); WHY[m.group(1) if m else type(sys.exc_info()[1]).__name__] += 1; return _r(j)
acc._resting = resting
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); no = 0
def q(who, path, body): return Asks(who).ask(path, body).status_code
ACTS = {"deletes his draw-back": lambda b, z: delete(b, kit), "changes its words": lambda b, z: q(kit, f"/p/{b}/edit", {"words": "W"}), "hides it from the Gallery": lambda b, z: q(kit, f"/p/{b}/gallery", {"gallery": False}), "describes it": lambda b, z: q(kit, f"/p/{b}/told", {"told": "B"}),
        "has it taken down": lambda b, z: {"down": 200}.get(takes_down(b), 404), "Zoe hearts it": lambda b, z: q(zoe, f"/p/{b}/like", {"liked": True}), "Zoe answers hers on it": lambda b, z: q(zoe, f"/p/{b}/comments", {"words": "Yes", "answer_to": z, "payload": DR}), "names her in a new post": lambda b, z: q(kit, "/posts", {"words": "Thanks @" + H[0], "payload": DR}), "follows her": lambda b, z: q(kit, f"/@{H[0]}/follow", {"following": True})}
H = [None]; bad, tot = Counter(), Counter(); t0 = time.time(); k = 0
while time.time() - t0 < float(os.environ.get("SEC", "55")):
    for gone in (True, False):
        for name_, act in ACTS.items():
            k += 1; no += 1; clear(); H[0] = f"sw{no}"; w = person(H[0], "Sw"); a = new(who=w); b = Asks(kit).post("/posts", {"words": "M", "draw_back": a, "payload": DR})["post"]
            q(w, f"/p/{b}/like", {"liked": True}); c = Asks(w).post(f"/p/{b}/comments", {"words": "Oh!"})["comment"]
            if gone: delete(a, w)
            s = free([lambda: leaves(w), lambda: act(b, c)], .04, k); key = (name_, "the original gone" if gone else "the original there"); tot[key] += 1
            if str(s[0]) != "gone" or str(s[1])[:1] == "5": bad[key + (f"{s[0]} / {s[1]}",)] += 1
print(f"{NAME:12} {sum(tot.values())} goes, {min(tot.values())} to {max(tot.values())} of each: " + "; ".join(f"{a}, {b}: {c} x{v}" for (a, b, c), v in bad.most_common(12)) + f" | {dict(WHY)}"); bye()
