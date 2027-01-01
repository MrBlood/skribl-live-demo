"""Who waits, and for how long: a long conversation that one comment is taken out of; a post quoted by many, deleted; an account with many posts that others drew back on, going."""
from kit import *
import statistics
kit, zoe, ben = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"), person("ben", "Ben"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); med = lambda x: f"{statistics.median(x):.2f} (longest {max(x):.2f})"
def timed(f, into):
    def go(): a = time.time(); r = f(); into.append(time.time() - a); return r
    return go
def after(f, s):
    def go(): time.sleep(s); return f()
    return go
N1, N2_, N3 = 150, 60, 40
p = new(who=kit); say = lambda who, t, to=None: Asks(who).post(f"/p/{p}/comments", {"words": t, **({"answer_to": to} if to else {})})["comment"]
c1 = say(ben, "one"); cs = [say(zoe if i % 2 else ben, str(i), c1) for i in range(N1)]
T, A, H = [], [], []
for g in range(8):
    z = cs[1 + 2 * g]; free([timed(lambda: Asks(zoe).ask(f"/c/{z}/delete", {}).status_code, T), after(timed(lambda: Asks(ben).ask(f"/p/{p}/comments", {"words": "Oh", "answer_to": cs[40]}).status_code, A), .005), after(timed(lambda: Asks(ben).ask(f"/c/{cs[60]}/like", {"liked": bool(g % 2)}).status_code, H), .005)], .002, g)
print(f"{NAME:12} a conversation of {N1}: taking one back {med(T)} s; answering another meanwhile {med(A)}; a heart on another {med(H)}", flush=True)
T, E = [], []
for g in range(3):
    clear(); p = new(); qs = [Asks(zoe if i % 2 else ben).post("/posts", {"words": "q", "quote": p})["post"] for i in range(N2_)]
    free([timed(lambda: delete(p), T), after(timed(lambda: Asks(ben).ask(f"/p/{qs[0]}/edit", {"words": "W"}).status_code, E), .01), after(timed(lambda: Asks(zoe).ask(f"/p/{qs[-1]}/edit", {"words": "W"}).status_code, E), .01)], .002, g)
print(f"{NAME:12} a post quoted {N2_} times: its Delete {med(T)} s; changing a quote of it meanwhile {med(E)}", flush=True)
T, E1, E2 = [], [], []
for g in range(3):
    clear(); w = person(f"lw{g}", "Lw"); ps = [new(who=w) for _ in range(N3)]; bs = [Asks(zoe if i % 2 else ben).post("/posts", {"words": "m", "draw_back": a, "payload": DR})["post"] for i, a in enumerate(ps)]
    free([timed(lambda: leaves(w), T), after(timed(lambda: Asks(ben).ask(f"/p/{bs[0]}/edit", {"words": "W"}).status_code, E1), .1), after(timed(lambda: Asks(zoe).ask(f"/p/{bs[-1]}/edit", {"words": "W"}).status_code, E2), .1)], .002, g)
print(f"{NAME:12} an account with {N3} posts, each drawn back on: it takes {med(T)} s; changing the draw-back on its first post meanwhile {med(E1)}, on its last {med(E2)}"); bye()
