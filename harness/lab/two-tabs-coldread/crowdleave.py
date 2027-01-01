"""Somebody with six posts deletes their account as three others draw back on, quote, comment on and like them, and delete what they had made on them. Who is refused, what is left?"""
from kit import *
from collections import Counter
P = [person(h, h.title()) for h in ("kit", "zoe", "ben")]; DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])
codes, bad, t0, n = Counter(), Counter(), time.time(), 0
while time.time() - t0 < float(os.environ.get("SEC", "30")):
    n += 1; clear(); w = person(f"cl{n}", "Cl"); ps = [new(who=w, words=f"p{i}") for i in range(6)]
    mine = [Asks(P[0]).post("/posts", {"words": "", "draw_back": ps[0], "payload": DR})["post"], Asks(P[1]).post("/posts", {"words": "q", "quote": ps[3], "payload": DR})["post"]]
    rnd = random.Random(n); x = lambda: rnd.choice(ps); a, b, c, d_ = x(), x(), x(), x()
    acts = {"account": lambda: leaves(w), "draw back": lambda: Asks(P[2]).ask("/posts", {"words": "", "draw_back": a, "payload": DR}).status_code, "quote": lambda: Asks(P[2]).ask("/posts", {"words": "Look", "quote": b}).status_code,
            "drawn comment": lambda: Asks(P[1]).ask(f"/p/{c}/comments", {"words": "Oh!", "payload": DR}).status_code, "delete my draw-back": lambda: delete(mine[0], P[0]), "save my quote": lambda: save(mine[1], P[1])}
    k = list(acts); s = free([acts[i] for i in k], .05, n)
    for i, r in zip(k, s): codes[(i, r)] += 1
    named = {r[0] for r in rows("select skribl_id from social_posts")} | {r[0] for r in rows("select drawn_on_skribl_id from social_posts")} | {r[0] for r in rows("select skribl_id from social_comments")}
    for u in up():
        if u["id"] not in named and (not u["newer"] or u["len"] > 10): bad["left up in no place, " + ("the one who left's" if u["who"] == w[1] else "somebody else's")] += 1
    bad["a draw-back of somebody who stays, its drawing gone"] += len(rows("select 1 from social_posts p where skribl_id is not null and not exists (select 1 from skribl_posts s where s.public_id = p.skribl_id)"))
print(f"{NAME:12} {n} goes:", ", ".join(f"{a} {r}: {v}" for (a, r), v in sorted(codes.items(), key=str)), "\n     ", dict(bad))
bye()
