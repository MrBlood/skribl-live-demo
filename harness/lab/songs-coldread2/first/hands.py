"""Two hands on: a draw-back played Both, and hers alone, from the site's own address, before its songs are moved, after, on live again; and after she changes hers (the one it answered is kept) and takes hers back."""
import hashlib
from rig import *
url = newdb("hands"); migrate(LIVE, url); a = serve(LIVE, url, 7240, SKRIBL_SOCIAL_TWO_HANDS=1); b = serve(CHANGE, url, 7241, SKRIBL_SOCIAL_TWO_HANDS=1); P = people(LIVE, url, ["boss", "juno", "ana"], admin=["boss"]); boss, juno, ana = P["boss"], P["juno"], P["ana"]
r = wav("hers", 300_000); pid = newpost(a, juno, drawing(1, music=tune(r)), "hers"); ans = newpost(a, ana, drawing(2), "", draw_back=pid); sid = sid_of(url, ans)
def heard(srv, view):
    s, h, d = NOBODY.get(srv, f"/hands/play/{view}/{sid}"); return s, hashlib.sha256(same_sound(d)).hexdigest()[:10], url_of(r).encode() in d, b"/media/" in d
def all_(srv): return {v: heard(srv, v) for v in ("both", "hers", "theirs", "mine")}
print("live", all_(a)); print("change", all_(b)); print("moved", boss.post(b, "/running/songs", {"after": 0})); print("change", all_(b)); print("live again", all_(a))
print("she changes hers, another song", juno.post(b, f"/p/{pid}/edit", {"payload": drawing(3, music=tune(wav("new", 50_000)))})[0]); print("change", all_(b)); print("live", all_(a)); print("held by nobody", len(orphans(url)), q(url, "select size from skribl_songs"))
print("she takes hers back", juno.post(b, f"/p/{pid}/delete", {})[0]); print("change", all_(b)); print("held by nobody", len(orphans(url)), q(url, "select size from skribl_songs"), "named and not there", len(dangling(url)))
