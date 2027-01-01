"""A comment of Kit's on Juno's post that carries something (a heart, a drawing, a name, a bookmark, a repost, a quote of it, an answer), taken back, as the post goes by Delete or Back to the Studio, or Kit's own account does, or Juno's. Nothing held."""
from kit import *
from collections import Counter
import social.accounts as acc
WHY = Counter(); _r = acc._resting
def resting(j):
    t = str(sys.exc_info()[1]).replace("\n", " "); m = re.search(r"\(psycopg\.errors\.(\w+)\)", t); w = re.search(r"\[SQL: (.{0,60})", t); WHY[(m.group(1) if m else type(sys.exc_info()[1]).__name__, w.group(1) if w else "")] += 1; return _r(j)
acc._resting = resting
zoe = person("zoe", "Zoe Lind"); DR = drawing(lines=[line("#e00000", (.2, .2), (.8, .2))]); no = 0
q = lambda who, path, body: Asks(who).ask(path, body).status_code
CARRIES = {"nothing": ({"words": "Oh!"}, lambda c: None), "a heart": ({"words": "Oh!"}, lambda c: q(zoe, f"/c/{c}/like", {"liked": True})), "a drawing": ({"words": "Oh!", "payload": DR}, lambda c: None),
           "a name": ({"words": "Oh @zoe"}, lambda c: None), "a bookmark": ({"words": "Oh!"}, lambda c: q(zoe, f"/c/{c}/bookmark", {"bookmarked": True})), "a repost": ({"words": "Oh!"}, lambda c: q(zoe, f"/c/{c}/repost", {"reposted": True})),
           "a quote of it": ({"words": "Oh!"}, lambda c: q(zoe, "/posts", {"words": "Yes", "quote_comment": c})), "an answer with a drawing": ({"words": "Oh!"}, lambda c: q(zoe, f"/p/{A[0]}/comments", {"words": "Yes", "answer_to": c, "payload": DR}))}
A = [None]; G = int(os.environ.get("GOES", "12")); W = float(os.environ.get("WITHIN", ".03")); only = set(filter(None, os.environ.get("ONLY", "").split(",")))
GOES = {"Delete": lambda a, j, k: delete(a, j), "Studio": lambda a, j, k: studio(a, j), "Juno's account": lambda a, j, k: leaves(j), "another of his, taken back": None}
for how in (only or ("Delete", "Studio", "Juno's account")):
    out = []
    for name_, (body, more) in CARRIES.items():
        bad, lost = Counter(), 0
        for g in range(G):
            clear(); no += 1; j, k = person(f"ca{no}j", "Ju"), person(f"ca{no}k", "Ki"); a = A[0] = new(who=j); c = Asks(k).post(f"/p/{a}/comments", body)["comment"]; more(c)
            s = free([lambda: GOES[how](a, j, k), lambda: q(k, f"/c/{c}/delete", {})], W, g)
            if any(str(v)[:1] == "5" or str(v).startswith(("Dead", "500")) for v in s): bad[" / ".join(map(str, s))] += 1
            named = {r[0] for r in rows("select skribl_id from social_posts union select skribl_id from social_comments union select drawn_on_skribl_id from social_posts")}; lost += any(u["id"] not in named and not u["newer"] for u in up())
        out.append(f"{name_}: {sum(bad.values())}" + (f" {dict(bad)}" if bad else "") + (f" LEFT UP {lost}" if lost else ""))
    print(f"{NAME:12} his comment taken back as it goes by {how}, refused of {G}: " + "; ".join(out), flush=True)
print("    ", dict(WHY)); bye()
