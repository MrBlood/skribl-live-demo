"""While the room is given back on the live plan's share of a processor: somebody opens Home on a phone (the page, and its tiles' pictures six at a time), and the host asks /healthz every second with five seconds' patience. How long it
goes unanswered. (Render, as app.py's own words have it: fifteen seconds without an answer takes the site's traffic away, sixty starts it again.)"""
import pickle
from rig import *
from day import copydb
P, MADE = pickle.load(open(WORK + "/day.pkl", "rb")); boss = P["boss"]; url = copydb(); b = serve(CHANGE, url, 7175); at = 0
while True:
    s, j = boss.post(b, "/running/songs", {"after": at}); at = j["after"]
    if not j["more"]: break
sids = [r[0] for r in q(url, "select public_id from skribl_posts order by id desc")]; print("moved; the drawings' table", q(url, "select pg_total_relation_size('skribl_posts') >> 20, (select sum(pg_column_size(payload_json)) >> 20 from skribl_posts)"))
if os.environ.get("MORE"):      # (as large as the live one is without its songs: 105 MB)
    q(url, "insert into skribl_posts (public_id, user_id, title, caption, payload_json, has_audio, kind, pages, canvas_w, canvas_h, views_total, created_at, visibility) select 'more' || id, user_id, title, caption, payload_json, false, kind, pages, canvas_w, canvas_h, 0, created_at, visibility from skribl_posts where not has_audio limit 50"); print("made larger", q(url, "select (select sum(pg_column_size(payload_json)) >> 20 from skribl_posts)"))
SEEN, STOP, t0 = [], threading.Event(), time.monotonic()
def health():
    while not STOP.is_set():
        t = time.monotonic()
        try: s = get(b, "/healthz", timeout=5)[0]
        except Exception as e: s = type(e).__name__
        SEEN.append((round(t - t0, 1), round(time.monotonic() - t, 1), s)); time.sleep(max(0, 1 - (time.monotonic() - t)))
threading.Thread(target=health).start(); time.sleep(2); out, LOOK = {}, []
def tidy(): t = time.monotonic(); out["r"] = boss.post(b, "/running/songs", {"tidy": True}); out["took"] = round(time.monotonic() - t, 1)
def look(path): t = time.monotonic(); s = P["ana"].get(b, path, timeout=200)[0]; LOOK.append((path[:12], s, round(time.monotonic() - t, 1)))
T = threading.Thread(target=tidy); T.start(); time.sleep(1); ts = [threading.Thread(target=look, args=(p,)) for p in ["/?feed=everyone"] + [f"/s/{x}/poster?w=s" for x in sids[:int(os.environ.get("PICS", 8))]]]; [t.start() for t in ts]
T.join(); [t.join() for t in ts]; time.sleep(3); STOP.set()
bad = [x for x in SEEN if x[2] != 200]; print("given back:", out); print("the phone's page and pictures:", LOOK)
print("/healthz unanswered:", len(bad), "of", len(SEEN), "; from", bad[0][0] if bad else None, "to", bad[-1][0] + bad[-1][1] if bad else None, "s")
