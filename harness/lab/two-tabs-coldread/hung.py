"""Two posts that hang together (Zoe's quote of Juno's post, with a drawing; or Kit's draw-back on it, or a quote whose original is gone): everything done to the one beside everything done to the other. Who is refused?"""
from kit import *
from collections import Counter
import social.accounts as acc
WHY = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); WHY[m.group(1) if m else type(sys.exc_info()[1]).__name__] += 1; return _r(j)
acc._resting = resting
kit, zoe, ben = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"), person("ben", "Ben"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); CH = drawing(lines=CHANGED)
def q(path, body): return lambda who, p: Asks(who).ask(path.replace("$", p), {k: (p if v == "$" else v) for k, v in body.items()}).status_code
ON_A = {"Delete": lambda a: delete(a), "Studio": lambda a: studio(a), "save words": lambda a: q("/p/$/edit", {"words": "W"})(juno, a), "save": lambda a: save(a), "take down": lambda a: {"down": 200}.get(takes_down(a), 404), "describe": lambda a: q("/p/$/told", {"told": "A house"})(juno, a), "who can": lambda a: q("/p/$/quote-by", {"by": "nobody"})(juno, a)}
def on_b(who, own): return {"Delete": lambda b: delete(b, who), **({"Studio": lambda b: studio(b, who), "save": lambda b: save(b, who)} if own else {}), "save words": lambda b: q("/p/$/edit", {"words": "W2"})(who, b), "describe": lambda b: q("/p/$/told", {"told": "B"})(who, b), "eye": lambda b: q("/p/$/gallery", {"gallery": False})(who, b), "take down": lambda b: {"down": 200}.get(takes_down(b), 404),
                 "Juno hearts it": lambda b: q("/p/$/like", {"liked": True})(juno, b), "Juno comments": lambda b: q("/p/$/comments", {"words": "Oh"})(juno, b), "Ben quotes it": lambda b: q("/posts", {"words": "L", "quote": "$"})(ben, b), ("Juno takes hers out" if own else "Juno hides it"): (lambda b: q("/p/$/detach", {"out": True})(juno, b)) if own else (lambda b: q("/p/$/shown", {"shown": False})(juno, b))}
bad, all_, n, t0 = Counter(), Counter(), 0, time.time(); rnd = random.Random(int(os.environ.get("SEED", "3")))
B1, B2 = on_b(zoe, True), on_b(kit, False)
combos = [("a quote", a, b) for a in ON_A for b in B1] + [("a draw-back", a, b) for a in ON_A for b in B2]
while time.time() - t0 < float(os.environ.get("SEC", "55")):
    for kind, x, y in combos:
        if time.time() - t0 > float(os.environ.get("SEC", "55")): break
        n += 1; clear(); a = new(); b = Asks(zoe).post("/posts", {"words": "Look", "quote": a, "payload": DR})["post"] if kind == "a quote" else Asks(kit).post("/posts", {"words": "M", "draw_back": a, "payload": DR})["post"]
        s = free([lambda: ON_A[x](a), lambda: (B1 if kind == "a quote" else B2)[y](b)], .02, n); all_[(kind, x, y)] += 1
        if any(str(v)[:1] == "5" or not str(v).isdigit() for v in s): bad[(f"Juno: {x}", f"{kind}: {y}")] += 1
print(f"{NAME:12} {n} goes over {len(combos)} pairs; refused in {sum(bad.values())}, of {len(bad)} pairs: " + "; ".join(f"{a} x {b}: {v}" for (a, b), v in bad.most_common(14)) + f" | {dict(WHY)}"); bye()
