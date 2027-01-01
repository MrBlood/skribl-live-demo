"""Somebody who had answered Zoe with a drawing in N conversations deletes their account; meanwhile Ben answers Zoe in the first of those, in the last, and in one they never spoke in. How long does each wait?"""
from kit import *
import statistics
kit, zoe, ben = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"), person("ben", "Ben"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); N = int(os.environ.get("N_", "60")); med = lambda x: f"{statistics.median(x):.2f} (longest {max(x):.2f})"
T, W, said = [], {k: [] for k in ("the first", "the last", "one they never spoke in")}, collections.Counter()
for g in range(3):
    clear(); p = new(who=kit); w = person(f"sa{g}", "Sa"); say = lambda who, t, to=None, d=False: Asks(who).post(f"/p/{p}/comments", {"words": t, **({"answer_to": to} if to else {}), **({"payload": DR} if d else {})})["comment"]
    tops = [say(zoe, str(i)) for i in range(N + 1)]; [say(w, "and", c, True) for c in tops[:N]]
    def ans(name_, c):
        def f(): time.sleep(.06); a = time.time(); r = Asks(ben).ask(f"/p/{p}/comments", {"words": "Oh", "answer_to": c}).status_code; W[name_].append(time.time() - a); return r
        return f
    def go(): a = time.time(); r = leaves(w); T.append(time.time() - a); return r
    s = free([go, ans("the first", tops[0]), ans("the last", tops[N - 1]), ans("one they never spoke in", tops[N])], .002, g); said[tuple(map(str, s))] += 1
print(f"{NAME:12} {N} conversations answered in, drawn: the account takes {med(T)} s; an answer to Zoe meanwhile, in " + "; ".join(f"{k} {med(v)}" for k, v in W.items()) + f" | {dict(said)}"); bye()
