"""Three (or four) at once on one post of Juno's that Kit may have drawn back on, out of everything that touches it; nothing held. What is left is read."""
from kit import *
from collections import Counter
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind")
card = drawing()["thumbnail"]
def session_(who):
    c = (Asks(who) if who else Asks()).c
    t = re.search(r"skribl_csrf=([^;]+)", " ".join(c.get("/skribl-pad", base_url=BASE).headers.getlist("Set-Cookie"))).group(1)
    return lambda verb, sid, body, path="": c.open(f"/api/skribls/{sid}{path}", method=verb, json=body, headers={"X-Skribl-CSRF": t}, base_url=BASE, environ_base=addr()).status_code
def own(who): 
    f = session_(who); return f
ACTS = {
 "save": lambda p, s: save(p),
 "save words": lambda p, s: Asks(juno).ask(f"/p/{p}/edit", {"words": "Changed"}).status_code,
 "delete": lambda p, s: delete(p),
 "studio": lambda p, s: studio(p),
 "describe": lambda p, s: Asks(juno).ask(f"/p/{p}/told", {"told": "A small house"}).status_code,
 "take down": lambda p, s: takes_down(p),
 "play": lambda p, s: play(s),
 "draw back": lambda p, s: Asks(kit).ask("/posts", {"words": "", "draw_back": p, "payload": drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])}).status_code,
 "comment": lambda p, s: Asks(zoe).ask(f"/p/{p}/comments", {"words": "Oh!"}).status_code,
 "like": lambda p, s: Asks(zoe).ask(f"/p/{p}/like", {"like": True, "on": True, "liked": True}).status_code,
 "quote": lambda p, s: Asks(zoe).ask("/posts", {"words": "Look", "quote": p}).status_code,
 "wrap": lambda p, s: own(juno)("PUT", s, {"wrap": {"at": 25}, "thumbnail": card}, "/wrap"),
 "private": lambda p, s: own(juno)("PATCH", s, {"visibility": "private"}),
 "report": lambda p, s: own(None)("POST", s, {"reason": "spam"}, "/report"),
 "eye": lambda p, s: Asks(juno).ask(f"/p/{p}/gallery", {"gallery": False}).status_code,
}
names = list(ACTS); rnd = random.Random(int(os.environ.get("SEED", "1"))); wrong, codes, n, t0 = Counter(), Counter(), 0, time.time(); eg = {}
K = int(os.environ.get("K", "3"))
while time.time() - t0 < float(os.environ.get("SEC", "50")):
    n += 1; clear(); pid = new(); sid = sid_of(pid); first = rnd.random() < .35
    if first: ACTS["draw back"](pid, sid)
    some = ["save"] if rnd.random() < .6 else []
    while len(some) < K: some.append(rnd.choice(names))
    rnd.shuffle(some)
    said = free([(lambda a: lambda: ACTS[a](pid, sid))(a) for a in some], .03, n)
    got = list(zip(some, said))
    for a, s in got: codes[(a, s)] += 1
    d = {u["id"]: u for u in up()}
    posts = [dict(zip(("id", "drawing", "down", "on", "words", "quoted"), r)) for r in rows("select public_id, skribl_id, taken_down_at is not null, drawn_on_skribl_id, words, is_quote from social_posts")]
    hers = [p for p in posts if p["id"] == pid]; drafts = rows("select cast(payload_json as text) from skribl_drafts")
    bad = []
    for a, s in got:
        if str(s)[:1] == "5" or not str(s).isdigit() and s not in ("down", "gone"): bad.append(f"{a} answered {s}")
    named = {p["drawing"] for p in posts} | {p["on"] for p in posts}
    loose_ = [k for k, v in d.items() if (not v["newer"] or v["len"] > 10) and k not in named]
    loose_ and bad.append(f"left in no post: {len(loose_)}")
    for p in posts:
        if p["drawing"] and (p["drawing"] not in d or d[p["drawing"]]["newer"]): bad.append("a post with no drawing, or an old one")
        if p["on"] and (p["on"] not in d or d[p["on"]]["len"] < 10): bad.append("what a draw-back answers is empty")
    ok = {a for a, s in got if s in (200, 202, 204, "down")}
    if "take down" in ok and hers and not (hers[0]["down"] and d.get(hers[0]["drawing"], {}).get("seen") == "withheld"): bad.append("taken down, and up")
    if "private" in ok and hers and "take down" not in ok and d.get(hers[0]["drawing"], {}).get("seen") != "private": bad.append("made private, and it is " + str(d.get(hers[0]["drawing"], {}).get("seen")))
    if "save" in ok and hers and MARK not in one("select cast(payload_json as text) from skribl_posts where public_id = ?", hers[0]["drawing"])[0]: bad.append("saved, and it is as it was")
    if "save" in ok and not hers and "delete" not in ok and not any(MARK in x[0] for x in drafts): bad.append("SAVED, AND NOWHERE")
    if ok & {"delete", "studio"} and hers: bad.append("gone, and there")
    if (len(drafts) != 1 if "studio" in ok else len(drafts)): bad.append(f"{len(drafts)} drafts")
    for b in set(bad): wrong[b] += 1; eg.setdefault(b, []).append(", ".join(f"{a} {s}" for a, s in got) + (" (drawn back on)" if first else ""))
print(f"{NAME:12} {K} at once, {n} goes; wrong: {sum(1 for _ in eg)} kinds"); [print(f"   {v:3} {k}   e.g. " + " | ".join(eg[k][:3])) for k, v in wrong.most_common()]
print("   answers:", ", ".join(f"{a} {s}: {v}" for (a, s), v in sorted(codes.items(), key=str)))
bye()
