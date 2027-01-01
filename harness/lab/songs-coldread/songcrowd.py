"""One song, several people, in one moment: the last drawing with it taken back (or sent to the Studio, or changed to have another), as others post it, draw back on it, change theirs to it, play it and ask for it by name. Afterwards: has every drawing and every draft the song its maker gave it, could everybody who was handed one hear it, and is any song nobody's?"""
from kit import *
from collections import Counter
import base64 as b64
kit, zoe = person("kit", "Kit Vale"), person("zoe", "Zoe Lind"); bad, codes, t0, n = Counter(), Counter(), time.time(), 0
def sung(d, raw): d["frames"][0]["music"] = tune(raw); return d
def q(who, path, body): return Asks(who).ask(path, body).status_code
while time.time() - t0 < float(os.environ.get("SEC", "40")):
    n += 1; clear(); raw, two_ = wav(f"sc {n}", 120_000), wav(f"other {n}", 90_000); a = with_song(raw); sid = sid_of(a); other = Asks(kit).post("/posts", {"words": "k", "payload": sung(drawing(), two_)})["post"]; rnd = random.Random(n); heard = []
    def plays_():
        r = app.test_client().get(f"/api/skribls/{sid}", base_url=BASE, environ_base=addr()); j = r.get_json(silent=True) or {}; m = ((((j.get("skribl") or {}).get("frames") or [{}])[0].get("music") or {}).get("data")); r.status_code == 200 and heard.append(m == url(raw)); return r.status_code
    goes = rnd.choice(("delete", "studio", "another song")); G_ = {"delete": lambda: delete(a), "studio": lambda: studio(a), "another song": lambda: q(juno, f"/p/{a}/edit", {"payload": sung(drawing(lines=CHANGED), two_)})}[goes]
    O = {"posts it": lambda: q(zoe, "/posts", {"words": "z", "payload": sung(drawing(), raw)}), "draws back": lambda: q(zoe, "/posts", {"words": "", "draw_back": a, "payload": drawing(lines=[line("#e00000", (.2, .2), (.8, .2))])}), "changes theirs to it": lambda: q(kit, f"/p/{other}/edit", {"payload": sung(drawing(lines=CHANGED), raw)}), "plays": plays_, "a post that is refused": lambda: q(zoe, "/posts", {"words": "x" * 9000, "payload": sung(drawing(), raw)})}
    some = rnd.sample(list(O), 3); s = free([G_, *(O[k] for k in some)], .02, n)
    for k, r in zip([goes, *some], s): codes[(k, r)] += 1; str(r)[:1] == "5" and bad.update([f"{k}: {r}"])
    heard.count(False) and bad.update(["handed a drawing with no song in it to hear"])
    for pid, k in rows("select public_id, cast(payload_json as text) from skribl_posts where replaced_by is null"):
        m = ((json.loads(k).get("frames") or [{}])[0].get("music") or {}).get("data")
        if m and m.startswith("/media/") and not one("select 1 from skribl_songs where key = ?", m.rsplit("/", 1)[1]): bad.update(["A DRAWING WHOSE SONG IS GONE"])
    for (k,) in rows("select cast(payload_json as text) from skribl_drafts"):
        m = ((json.loads(k).get("frames") or [{}])[0].get("music") or {}).get("data"); m not in (url(raw), url(two_)) and bad.update(["a draft without its song"])
    {k for k, _ in orphans()} & {name(raw), name(two_)} and bad.update(["a song nobody holds"])
print(f"{NAME:10} {n} goes: " + (str(dict(bad)) if bad else "nothing wrong") + " | " + ", ".join(f"{a} {b}: {c}" for (a, b), c in sorted(codes.items(), key=str))); bye()
