"""SHAPES OF MY OWN: large ones of 20 MB and more at the end, in the middle, at the front; only large, only middling; some tiny among them; what was taken back swept or not. The page's button pressed three times. Flagged: a letter changed; the table larger after; a later press that writes and gives nothing back while the line for it still stands.
e2.py <seed> <goes>"""
from base import *
M = 1_000_000; seed, goes = int(sys.argv[1]), int(sys.argv[2]); flags = 0
for go in range(goes):
    r = random.Random(f"{seed} {go}"); kind = r.choice(["only large", "only large", "large at the end", "large in the middle", "large at the front", "large changed last", "middling", "two large"])
    L = lambda: int(r.uniform(18, 24) * M)
    small = [int(r.uniform(2, 900) * 1000) for _ in range(r.choice([5, 20, 60]))]; tiny = [r.randrange(200, 1500) for _ in range(r.choice([0, 30, 300]))]; dead = [int(r.uniform(.3, 12) * M) for _ in range(r.randint(2, 8))]
    rest_ = [(n, False) for n in small + tiny] + [(n, True) for n in dead]; r.shuffle(rest_); k = len(rest_)
    if kind == "only large": all_ = [(L(), r.random() < .4) for _ in range(r.randint(2, 6))]
    elif kind == "large at the end": all_ = rest_ + [(L(), False)]
    elif kind == "large in the middle": all_ = rest_[:k // 2] + [(L(), False)] + rest_[k // 2:]
    elif kind == "large at the front": all_ = [(L(), False)] + rest_
    elif kind == "large changed last": all_ = [(L(), False)] + rest_
    elif kind == "two large": all_ = rest_[:k // 3] + [(L(), False)] + rest_[k // 3:] + [(L(), False)]
    else: all_ = rest_
    u = fresh("sh"); ids = bulk(u, [n for n, _ in all_]); swept = r.random() < .5
    gone_ = [i for i, (_, d) in zip(ids, all_) if d]
    if gone_: gone(u, gone_, sweep=swept)
    if kind == "large changed last": q(u, "update skribl_posts set payload_json = (payload_json::text || ' ')::json where id = %s", ids[0])
    was, z = letters(u), sizes(u); x = page_press(u, PRESSES=3); now, z2 = letters(u), sizes(u); f = []
    if isinstance(x, str): f.append(x[-600:])
    else:
        ps = x[0]
        if now != was: f.append("A LETTER CHANGED")
        if z2["table"] > z["table"] + 1: f.append("LARGER")
        t = [p[-1]["table"] for p in ps]; w = [sum(y["wrote"] for y in p) for p in ps]
        if any(w[i] and t[i] >= t[i - 1] - .5 for i in (1, 2)) : f.append(f"WRITES AND GIVES NOTHING: wrote {w}, table {t}")
        if any(p[-1]["waits"] for p in ps): f.append("SAYS IN USE")
        if ps[-1][-1]["still"]: f.append("STILL THERE after three presses")
    flags += bool(f); print(f"{go + 1} {kind}{'' if swept else ', not swept'}: {z['table']} (held {z['held']}) -> {z2['table']};", "fine" if not f else "  <<<<< " + "; ".join(f) + "\n" + show(x), flush=True); dropdb(u)
print("flagged", flags)
