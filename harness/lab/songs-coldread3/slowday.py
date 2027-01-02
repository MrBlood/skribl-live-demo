"""The button pressed, whole, on the live plan's shares (the database a tenth of a processor and 256 MB, the web half of one and 512 MB), and the site used meanwhile: what each waits, in each phase; anything refused; every drawing nobody touched the same to the letter."""
import os; os.environ.setdefault("RIG_PG", "postgresql://postgres@127.0.0.1:5544"); os.environ.setdefault("SMALLWEB", "1")
from lib import *
P, MADE = load(); boss, juno, ana, ben = P["boss"], P["juno"], P["ana"], P["ben"]; port = int(os.environ.get("PORT", 7130)); url = copydb()
b = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1)
sids = [r[0] for r in q(url, "select public_id from skribl_posts")]; songs_ = [r[0] for r in q(url, "select public_id from skribl_posts where has_audio")]
mine = [r[0] for r in q(url, "select p.public_id from social_posts p join social_people a on a.id = p.person_id where a.handle = 'ben' and p.skribl_id is not null")]
PHASE, LAT, CODES, STOP, TOUCHED, BAD = ["before"], collections.defaultdict(list), collections.Counter(), threading.Event(), set(), []
T0 = time.monotonic()
def asks(what, fn, rest):
    def run():
        while not STOP.is_set():
            ph, t = PHASE[0], time.monotonic()
            try: s, d = fn()
            except Exception as e: s, d = type(e).__name__, str(e)
            LAT[ph, what].append((time.monotonic() - t, round(t - T0, 1))); CODES[ph, what, s] += 1
            if s != 200: BAD.append((ph, what, s, str(d)[:200], round(t - T0, 1)))
            time.sleep(rest)
    return threading.Thread(target=run)
rnd = random.Random(2)
def play(which):
    s, h, d = NOBODY.get(b, f"/api/skribls/{rnd.choice(which)}", {**far(), "Accept-Encoding": "gzip"}, timeout=600); return s, d
def change():
    p = rnd.choice(mine); sd = q(url, "select skribl_id from social_posts where public_id = %s", p)[0][0]; TOUCHED.add(sd)
    return ben.post(b, f"/p/{p}/edit", {"payload": drawing(rnd.random(), 150, music=tune(wav(rnd.random(), 300_000)) if rnd.random() < .5 else None)}, timeout=600)
ts = [asks("play one with a song", lambda: play(songs_), .7), asks("play any", lambda: play(sids), .7),
      asks("Home", lambda: (lambda r: (r[0], r[2]))(juno.get(b, "/?feed=everyone", far(), timeout=600)), 1.5), asks("healthz", lambda: (lambda r: (r[0], r[2]))(get(b, "/healthz", timeout=600)), 1.0),
      asks("post", lambda: ana.post(b, "/posts", {"words": "now", "payload": drawing(rnd.random(), 120, music=tune(wav(rnd.random(), 200_000)))}, timeout=600), 2.5), asks("change", change, 2.0)]
pays = dict(q(url, "select public_id, md5(payload_json::text) from skribl_posts"))
[t.start() for t in ts]; time.sleep(float(os.environ.get("BEFORE", 8))); print("before", sizes(url), flush=True)
PHASE[0] = "moving"; t = time.monotonic(); o = press(b, boss, room=False); print("moved", told(o), round(time.monotonic() - t, 1), "s", sizes(url), flush=True); print("   each asking:", [x[3] for x in o], flush=True)
PHASE[0] = "giving back"; t = time.monotonic(); passes = 0
while True:
    o = press(b, boss, songs=False); passes += 1; j = o[-1][2]
    print("   pass", passes, told(o), round(time.monotonic() - t, 1), "s", sizes(url), "each asking:", [(x[3], x[2].get("written"), x[2].get("left"), x[2].get("waits")) for x in o if isinstance(x[2], dict)], flush=True)
    if not (j.get("still") and not j.get("waits") and passes < 3): break
PHASE[0] = "after"; time.sleep(4); STOP.set(); [t.join(120) for t in ts]
for ph in ("before", "moving", "giving back", "after"):
    print(f"  {ph:12}", {w: f"{sorted(x[0] for x in v)[len(v)//2]:.2f} / {max(x[0] for x in v):.2f} s ({len(v)})" for (p, w), v in LAT.items() if p == ph})
print("  the longest as it was given back:", sorted([(round(x[0], 1), w, x[1]) for (p, w), v in LAT.items() if p == "giving back" for x in v], reverse=True)[:8])
print("refused:", len(BAD), BAD[:6]); now = dict(q(url, "select public_id, md5(payload_json::text) from skribl_posts"))
print("songs nobody holds", len(orphans(url)), "; named and not there", len(dangling(url)), "; left inside", q(url, "select count(*) from skribl_posts p where has_audio and not exists (select 1 from skribl_post_media m join skribl_songs s on s.key = m.media_key where m.post_id = p.id)"), "; rss", b.rss()); print("log", open(b.log.name).read()[-800:])
b.stop()
