"""The server killed (kill -9) at a random moment while the button's songs move, and while the room is given back; started again each time and gone on with. Every drawing's answer, before and after, and what is left over.
RIG_PG names the database server."""
import pickle, hashlib
from rig import *
from day import copydb
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); boss = P["boss"]; rnd = random.Random(int(os.environ.get("SEED", 1)))
url = copydb(); port = 7150
sids = [r[0] for r in q(url, "select public_id from skribl_posts order by id")]
def all_answers(srv): return {s: (lambda r: (r[0], hashlib.sha256(same_sound(r[2])).hexdigest()))(NOBODY.get(srv, f"/api/skribls/{s}?for=wrap")) for s in sids}
a = serve(LIVE, url, port); base = all_answers(a); a.stop(); assert all(v[0] == 200 for v in base.values())
inside = lambda: q(url, "select count(*) from skribl_posts p where has_audio and not exists (select 1 from skribl_post_media m where m.post_id = p.id)")[0][0]
after, kills, seen = 0, 0, []
while inside() and kills < int(os.environ.get("KILLS", 12)):
    b = serve(CHANGE, url, port); out = {}
    def press():
        at = after
        try:
            while True:
                s, j = boss.post(b, "/running/songs", {"after": at})
                if s != 200 or not j["more"]: break
                at = j["after"]
        except Exception as e: out["said"] = type(e).__name__
    t = threading.Thread(target=press); t.start(); time.sleep(rnd.uniform(.05, 1.2)); was = inside(); b.stop(9); t.join(10); kills += 1; time.sleep(.3)
    now = inside(); seen.append((was, now, out.get("said"), len(orphans(url)), len(dangling(url))))
print("killed while they moved:", kills, "times; (still inside as it was killed, and after; what the page's ask met; held by nobody; named and not there):", seen)
b = serve(CHANGE, url, port); got = all_answers(b); print("every answer the same:", got == base, "; still inside", inside())
while True:
    s, j = boss.post(b, "/running/songs", {"after": 0})
    if not j["more"]: break
print("finished:", j, "orphans", len(orphans(url)), "dangling", len(dangling(url))); size = lambda: q(url, "select pg_database_size(current_database())")[0][0] >> 20
for i in range(int(os.environ.get("TIDIES", 5))):
    q(url, "update skribl_posts set payload_json = payload_json where id %% 2 = 0") if i else None
    was = size(); out = {}
    t = threading.Thread(target=lambda: out.update(r=boss.post(b, "/running/songs", {"tidy": True}))) if False else None
    def tidy():
        try: out["r"] = boss.post(b, "/running/songs", {"tidy": True})
        except Exception as e: out["r"] = type(e).__name__
    t = threading.Thread(target=tidy); t.start(); time.sleep(rnd.uniform(.05, .6)); running = q(url, "select count(*) from pg_stat_activity where query like 'VACUUM (FULL)%%' and state = 'active' and datname = current_database()")[0][0]; b.stop(9); t.join(10)
    t0 = time.time(); b = serve(CHANGE, url, port); up = time.time() - t0; t0 = time.time(); ok = all_answers(b) == base
    print(f"killed as the room was given back (the database still at it: {running}): {was} MB, then {size()} MB; answers the same {ok}; the first of them after {time.time() - t0:.1f} s", out)
print(boss.post(b, "/running/songs", {"tidy": True}), size(), "MB; every answer the same:", all_answers(b) == base)
