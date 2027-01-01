"""crowdleave.py again, and for each deadlock: what every request was in the middle of, with what it had last done before."""
from kit import *
from collections import Counter, defaultdict
NOW, DONE, LAB = {}, defaultdict(list), threading.local()
short = lambda q, p: re.sub(r"\s+", " ", re.sub(r"%\((\w+)\)s(::\w+)?", r":\1", q))[:110] + " " + str({k: v for k, v in (p or {}).items() if isinstance(v, (int,))} if isinstance(p, dict) else "")[:70]
def before(conn, cur, q, p, *_): NOW[getattr(LAB, "n", "?")] = short(q, p)
def after(conn, cur, q, p, *_): n = getattr(LAB, "n", "?"); NOW.pop(n, None); (q[:6] in ("UPDATE", "INSERT", "DELETE") or " FOR " in q[-60:]) and DONE[n].append(short(q, p))
sa.event.listen(ENGINE, "before_cursor_execute", before); sa.event.listen(ENGINE, "after_cursor_execute", after)
RINGS = Counter(); EG = {}
@sa.event.listens_for(ENGINE, "handle_error")
def err(ctx):
    if type(ctx.original_exception).__name__ == "DeadlockDetected":
        me = getattr(LAB, "n", "?"); k = (me, re.sub(r"\d+", "N", short(ctx.statement, {})), tuple(sorted((a, re.sub(r"\d+", "N", b.split(" {")[0])) for a, b in NOW.items() if a != me and a != "?"))); RINGS[k] += 1; EG.setdefault(k, {a: list(DONE[a])[-4:] for a in [me, *[x[0] for x in k[2]]]})
P = [person(h, h.title()) for h in ("kit", "zoe", "ben")]; DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])
codes, t0, n = Counter(), time.time(), 0
ONLY = set(filter(None, os.environ.get("ONLY", "").split(",")))
while time.time() - t0 < float(os.environ.get("SEC", "40")):
    n += 1; clear(); w = person(f"cl{n}", "Cl"); ps = [new(who=w, words=f"p{i}") for i in range(4)]
    mine = [Asks(P[0]).post("/posts", {"words": "", "draw_back": ps[0], "payload": DR})["post"], Asks(P[1]).post("/posts", {"words": "q", "quote": ps[3], "payload": DR})["post"]]
    rnd = random.Random(n); x = lambda: rnd.choice(ps); a, b, c = x(), x(), x()
    acts = {"account": lambda: leaves(w), "draw back": lambda: Asks(P[2]).ask("/posts", {"words": "", "draw_back": a, "payload": DR}).status_code, "quote": lambda: Asks(P[2]).ask("/posts", {"words": "Look", "quote": b}).status_code,
            "drawn comment": lambda: Asks(P[1]).ask(f"/p/{c}/comments", {"words": "Oh!", "payload": DR}).status_code, "delete my draw-back": lambda: delete(mine[0], P[0]), "save my quote": lambda: save(mine[1], P[1])}
    k = [i for i in acts if not ONLY or i in ONLY]
    def named(i):
        def f(): LAB.n = i; DONE[i].clear(); return acts[i]()
        return f
    s = free([named(i) for i in k], .05, n)
    for i, r in zip(k, s): codes[(i, r)] += 1
print(f"{NAME:12} {n} goes:", ", ".join(f"{a} {r}: {v}" for (a, r), v in sorted(codes.items(), key=str)))
for (me, q, others), v in RINGS.most_common(4):
    print(f"   {v}x  {me} was turned down at: {q}"); [print(f"        while {a} waited at: {b}") for a, b in others]; [print(f"        {a} had last done: " + " | ".join(z)) for a, z in EG[(me, q, others)].items()]
bye()
