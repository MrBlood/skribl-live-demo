"""Who may hear a moved song, by its own address and through its drawing: drawings open, private, hidden by a block, taken down, a taken-down person's, an earlier version kept behind a changed one, one deleted, one sent back to the Studio;
each with a song of its own, moved by the button or by a play; asked by nobody, its maker, somebody else, the one across the block, the admin. The song's address may never answer where its drawing doesn't. And whether its address is ever
said to anybody."""
from rig import *
url = newdb("who"); migrate(LIVE, url); a = serve(LIVE, url, 7380); b = serve(CHANGE, url, 7381); P = people(LIVE, url, ["boss", "juno", "ana", "kit", "bad"], admin=["boss"]); boss, juno, ana, kit, bad = (P[x] for x in ("boss", "juno", "ana", "kit", "bad"))
D = {}
def make(name, who=juno, **kw): r = wav(f"who {name}", 50_000); pid = newpost(a, who, drawing(len(D), 60, music=tune(r)), name, **kw); D[name] = [sid_of(url, pid), pid, who]; return pid
for n in ("open", "private", "taken down", "deleted", "to the studio", "changed, its first kept", "changed, its first gone"): make(n)
make("a person taken down", bad)
ana.post(a, "/posts", {"words": "", "draw_back": D["changed, its first kept"][1], "payload": drawing(3, 30)}); D["the draw-back itself"] = [q(url, "select skribl_id from social_posts where drawn_on_id is not null")[0][0], None, ana]
print("moved", boss.post(b, "/running/songs", {"after": 0})[1]); KEYS = {n: q(url, "select media_key from skribl_post_media m join skribl_posts p on p.id = m.post_id where p.public_id = %s", v[0])[0][0] for n, v in D.items()}
q(url, "update skribl_posts set visibility = 'private' where public_id = %s", D["private"][0]); raw(b, "POST", "/reports/down", f"kind=post&target={D['taken down'][1]}&csrf={boss.token}&csrf_token={boss.token}".encode(), boss.h({"Content-Type": "application/x-www-form-urlencoded"}))
juno.post(b, f"/p/{D['deleted'][1]}/delete", {}); print("studio", juno.post(b, f"/p/{D['to the studio'][1]}/studio", {})[0])
for n in ("changed, its first kept", "changed, its first gone"): print("changed", juno.post(b, f"/p/{D[n][1]}/edit", {"payload": drawing(9, 60, music=tune(wav("the new one", 30_000)))})[0])
print("block", raw(b, "POST", "/@kit/block", f"csrf={juno.token}&csrf_token={juno.token}".encode(), juno.h({"Content-Type": "application/x-www-form-urlencoded"}))[0]); s, h, d = raw(b, "POST", "/reports/down", f"kind=person&target={bad.pid}&csrf={boss.token}&csrf_token={boss.token}".encode(), boss.h({"Content-Type": "application/x-www-form-urlencoded"})); print("a person taken down", s, h.get("Location"), q(url, "select taken_down_at is not null from social_people where handle = 'bad'"))
worst = 0
for n, (sid, pid, maker) in D.items():
    row = []
    for w, who in (("nobody", NOBODY), ("its maker", maker), ("somebody", ana), ("blocked", kit), ("admin", boss)):
        m = who.get(b, "/media/" + KEYS[n])[0]; g = who.get(b, f"/api/skribls/{sid}"); dr = g[0]; holds = dr == 200 and q(url, "select 1 from skribl_post_media m join skribl_posts p on p.id = m.post_id where m.media_key = %s", KEYS[n]); row.append(f"{w}: song {m}, drawing {dr}"); leak = m == 200 and dr != 200; worst += leak; row[-1] += "  <-- LEAK" if leak else ""
        if KEYS[n].encode() in g[2]: print("ITS ADDRESS IS SAID", n, w)
    print(f"  {n:26}", "; ".join(row))
for path in ("/", "/?feed=everyone", "/@juno", "/explore", f"/p/{D['open'][1]}", f"/s/{D['open'][0]}"):
    for w in (NOBODY, ana):
        if b"/media/" in w.get(b, path)[2]: print("an address is said on", path)
print("leaks", worst, "; songs of the deleted and the Studio's still there:", [n for n in ("deleted", "to the studio", "changed, its first gone") if q(url, "select 1 from skribl_songs where key = %s", KEYS[n])])
