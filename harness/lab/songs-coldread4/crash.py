"""The database itself killed (immediate: no goodbye, its log replayed as it starts) at a moment of its own choosing while the button is pressed, some times over, people posting meanwhile; then pressed to the end. Every drawing there was is there, its lines and its song byte for byte; everything that was answered "posted" is there."""
import os; os.environ["RIG_PG"] = "postgresql://postgres@127.0.0.1:5573"
from common import *
import hashlib
port = int(os.environ.get("PORT", 7350)); url = newdb("crash"); migrate(CHANGE, url); P = people(CHANGE, url, ["boss", "juno", "ana"], admin=["boss"]); boss, juno, ana = P["boss"], P["juno"], P["ana"]; rnd = random.Random(int(os.environ.get("SEED", 1)))
a = serve(CHANGE, url, port, SKRIBL_SONGS_ONCE=0); S_ = [wav(f"crash {i}", 1_300_000) for i in range(6)]
MADE = {newpost(a, juno, drawing(f"c {i}", 300, music=tune(S_[i % 6]) if i % 2 else None, photo=jpeg(f"cp {i}", 500) if i % 3 == 0 else None), "x"): (f"c {i}", i % 6 if i % 2 else None) for i in range(44)}; a.stop()
def started():
    for _ in range(60):
        if "up on" in subprocess.run(["./pg.sh", "start", "quiet4", "5573", "-c", "max_connections=100", "-c", "shared_buffers=128MB"], capture_output=True, text=True).stdout: return
        time.sleep(.5)
b = serve(CHANGE, url, port, SKRIBL_TRUSTED_PROXIES=1); print("before", sizes(url), "inside", 22, flush=True); POSTED, STOP = {}, threading.Event()
def posts():
    k = 0
    while not STOP.is_set():
        k += 1; n = rnd.randrange(6)
        try:
            s, j = ana.post(b, "/posts", {"words": "now", "payload": drawing(f"n {k}", 90, music=tune(S_[n]))}, timeout=60)
            if s == 200: POSTED[j["post"]] = (f"n {k}", n)
        except Exception: pass
        time.sleep(.15)
T = threading.Thread(target=posts); T.start()
for go in range(int(os.environ.get("KILLS", 5))):
    out = []; U = threading.Thread(target=lambda: out.append(press(b, boss))); U.start(); time.sleep(float(os.environ["AT"]) if go == 0 and os.environ.get("AT") else rnd.uniform(.15, 1.6)); subprocess.run(["./pg.sh", "stop", "quiet4", "immediate"], capture_output=True); U.join(90); started(); time.sleep(.5)
    print("   killed", go + 1, "after", [(o[0], o[1]) for o in (out[0] if out else [])][-2:], sizes(url), "inside", q(url, "select count(*) from skribl_posts where position('data:audio' in payload_json::text) > 0")[0][0], flush=True)
STOP.set(); T.join(); o = press(b, boss); print("pressed to the end:", told(o), sizes(url)); wrong = []
for again_ in range(int(os.environ.get("AGAIN", 0))):
    o = press(b, boss, songs=False); print("   pressed again", again_ + 1, told(o)[len("songs: 0 askings, 0 moved, left -; "):], sizes(url), flush=True)
if os.environ.get("AGAIN"):
    from ends import owners; print("   at the end of the file:", *owners(url, 5), sep="\n      ")
for pid, (seed, song) in {**MADE, **POSTED}.items():
    s, h, d = NOBODY.get(b, f"/api/skribls/{sid_of(url, pid)}", far()); f = json.loads(d)["skribl"]["frames"][0]; m = (f.get("music") or {}).get("data"); n = 300 if seed[0] == "c" else 90
    if f["strokes"] != drawing(seed, n)["frames"][0]["strokes"] or (hashlib.sha256(base64.b64decode(m.partition(",")[2])).hexdigest() if m else None) != (hashlib.sha256(S_[song]).hexdigest() if song is not None else None): wrong.append((pid, seed, song, (m or "")[:40]))
print(len(MADE), "from before and", len(POSTED), "posted meanwhile; not as they were:", wrong, "; songs nobody holds", len(orphans(url)), "; named and not there", len(dangling(url))); b.stop()
