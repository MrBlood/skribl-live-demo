"""The rig itself: live server makes a drawing with a song, the change's server plays it, presses the button."""
from rig import *
t = time.time()
url = newdb("smoke"); migrate(LIVE, url); print("migrated", round(time.time() - t, 1))
a = serve(LIVE, url, 7101); b = serve(CHANGE, url, 7102); print("served", round(time.time() - t, 1))
P = people(CHANGE, url, ["boss", "juno"], admin=["boss"]); boss, juno = P["boss"], P["juno"]
pid = newpost(a, juno, drawing(music=tune(wav("x", 2_200_000))), "one"); sid = sid_of(url, pid)
print(pid, sid, q(url, "select id, length(payload_json::text), has_audio from skribl_posts"), q(url, "select count(*) from skribl_songs"))
s, h, d0 = NOBODY.get(a, f"/api/skribls/{sid}"); print("live play", s, len(d0), {k: v for k, v in h.items() if k in ("Cache-Control", "ETag", "Content-Type", "Vary")})
t = time.time(); s, h, d1 = NOBODY.get(b, f"/api/skribls/{sid}"); print("change play", s, len(d1), d0 == d1, round(time.time() - t, 3), {k: v for k, v in h.items() if k in ("Cache-Control", "ETag", "Content-Type", "Vary")})
print(q(url, "select id, length(payload_json::text), has_audio from skribl_posts"), q(url, "select key, size from skribl_songs"))
s, h, d2 = NOBODY.get(a, f"/api/skribls/{sid}"); print("live play after", s, len(d2), d2 == d0)
s, h, d = boss.get(b, "/running"); print("running", s, b"data-songs" in d)
print(boss.post(b, "/running/songs", {"after": 0})); print(boss.post(b, "/running/songs", {"tidy": True}))
