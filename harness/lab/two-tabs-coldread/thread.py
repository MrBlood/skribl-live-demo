"""A conversation five deep on Kit's post, by three people: some of it taken back, answered (with drawings), hearted, kept and quoted, all in one moment; now and then the post goes, or somebody's account. Who is refused, what was told it was up and isn't, what is left up in no place?"""
from kit import *
from collections import Counter
import social.accounts as acc
WHY = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,60})", t); WHY[(m.group(1) if m else type(sys.exc_info()[1]).__name__, w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); no, K = 0, int(os.environ.get("K", "4")); rnd = random.Random(int(os.environ.get("SEED", "5")))
bad, eg, t0, n, codes = Counter(), {}, time.time(), 0, Counter()
POST = os.environ.get("POST", "0") == "1"
while time.time() - t0 < float(os.environ.get("SEC", "40")):
    n += 1; no += 1; clear(); kit, zoe, ana = (person(f"th{no}{c}", c * 2) for c in "kza"); pid = new(who=kit)
    say = lambda who, words, to=None, drawn=False: Asks(who).post(f"/p/{pid}/comments", {"words": words, **({"answer_to": to} if to else {}), **({"payload": DR} if drawn else {})})
    c1 = say(ana, "one")["comment"]; c2 = say(zoe, "two", c1, True)["comment"]; c3 = say(ana, "three", c2)["comment"]; c4 = say(zoe, "four", c3, True)["comment"]; c5 = say(ana, "five", c1)["comment"]
    by = {c1: ana, c2: zoe, c3: ana, c4: zoe, c5: ana}; all_ = list(by); got = []
    def answer(who, to):
        r = Asks(who).ask(f"/p/{pid}/comments", {"words": "and", "answer_to": to, "payload": DR}); j = r.get_json() or {}; r.status_code == 200 and got.append((j["comment"], to)); return r.status_code
    ACTS = {"taken back by its author": lambda c: Asks(by[c]).ask(f"/c/{c}/delete", {}).status_code, "removed by the post's maker": lambda c: Asks(kit).ask(f"/c/{c}/delete", {}).status_code, "answered with a drawing": lambda c: answer(rnd2.choice((kit, zoe, ana)), c),
            "hearted": lambda c: Asks(kit).ask(f"/c/{c}/like", {"liked": True}).status_code, "kept": lambda c: Asks(kit).ask(f"/c/{c}/bookmark", {"bookmarked": True}).status_code, "quoted": lambda c: Asks(kit).ask("/posts", {"words": "Q", "quote_comment": c}).status_code, "hidden": lambda c: Asks(kit).ask(f"/c/{c}/hide", {"hidden": True}).status_code}
    some = [(rnd.choice(list(ACTS)[:3]) if i < 3 else rnd.choice(list(ACTS)), rnd.choice(all_)) for i in range(K)]; rnd2 = random.Random(n); acts = [(lambda a, c: lambda: ACTS[a](c))(a, c) for a, c in some]
    extra = None
    if POST: extra = rnd.choice(("the post deleted", "ana leaves", "zoe leaves")); acts.append({"the post deleted": lambda: delete(pid, kit), "ana leaves": lambda: leaves(ana), "zoe leaves": lambda: leaves(zoe)}[extra])
    s = free(acts, .03, n); here = {r[0] for r in rows("select public_id from social_comments")}; up_ = one("select 1 from social_posts where public_id = ?", pid); w = []
    for (a, c), r in zip(some, s):
        codes[(a, r)] += 1
        if str(r)[:1] == "5" or not str(r).isdigit(): w.append(f"{a}: {r}")
    if extra and str(s[-1])[:1] in "5D" and str(s[-1]) != "gone": w.append(f"{extra}: {s[-1]}")
    for c, to in got:
        if up_ and c not in here and not (extra or "").endswith("leaves"): w.append("an answer told it was up, and it isn't")
    named = {r[0] for r in rows("select skribl_id from social_posts union select skribl_id from social_comments union select drawn_on_skribl_id from social_posts")}
    loose_ = [u for u in up() if u["id"] not in named and not u["newer"]]; loose_ and w.append("a drawing left up in no place")
    orphans_ = one("select count(*) from social_comments c where c.parent_id is not null and not exists (select 1 from social_comments p where p.id = c.parent_id)")[0]; orphans_ and w.append("an answer to nothing")
    for x in set(w): bad[x] += 1; eg.setdefault(x, "; ".join(f"{a} ({all_.index(c) + 1}) {r}" for (a, c), r in zip(some, s)) + (f"; {extra} {s[-1]}" if extra else ""))
print(f"{NAME:12} {n} goes of {K}{' and the post or somebody going' if POST else ''}: " + ("nothing wrong" if not bad else ""))
for x, v in bad.most_common(): print(f"   {v:3} {x}   e.g. {eg[x]}")
print("    ", dict(WHY)); bye()
