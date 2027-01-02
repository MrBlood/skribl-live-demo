"""Sites of other shapes: what the button does to the file, where it is offered and where it is asked anyway (Skribl's own call, as a host makes it). Made in the database by hand: each a drawing as the Pad stores one, its photo noise.
one       one drawing of 8 MB, nothing empty
few       six drawings of 11 MB (an 8 MB photo each) and 30 small ones, and 25 MB empty (songs moved)
fewer     three of 11 MB and 24 MB empty at the front
newest    a small site whose newest drawing is the large one
tiny      30,000 drawings of a kilobyte, 30 MB empty"""
from lib import *
import base64 as b64
SHAPES = sys.argv[1].split(","); port = int(os.environ.get("PORT", 7120))
noise = lambda n: b64.b64encode(os.urandom(int(n * 3 / 4))).decode()
def put(url, sizes_):
    """Drawings of so many bytes each, in this order, each committed by itself."""
    with psycopg.connect(url, autocommit=True) as c:
        ids = []
        for n in sizes_:
            p = json.dumps({"frames": [{"strokes": [], "strokeGroups": [], "background": {"color": "#f6f2ea"}, "photo": {"data": "data:image/jpeg;base64," + noise(n)}}], "schemaVersion": 2, "version": 2})
            ids.append(c.execute("insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total) values (%s, '', %s, false, %s, now(), 'public', 0) returning id", (uuid.uuid4().hex[:12], p, "x" * 64)).fetchone()[0])
        return ids
def gone(url, ids):
    """Drawings taken back: room that is nobody's."""
    with psycopg.connect(url, autocommit=True) as c: c.execute("delete from skribl_posts where id = any(%s)", (ids,)); c.execute("vacuum (index_cleanup on, truncate off) skribl_posts")
for shape in SHAPES:
    url = newdb(shape); migrate(CHANGE, url); P = people(CHANGE, url, ["boss"], admin=["boss"]); boss = P["boss"]
    M = 1_000_000
    if shape == "one": put(url, [11 * M])
    if shape == "few": g = put(url, [2 * M + M // 2] * 10); put(url, [11 * M] * 6 + [60_000] * 30); gone(url, g)
    if shape == "fewer": g = put(url, [6 * M] * 4); put(url, [11 * M] * 3); gone(url, g)
    if shape == "newest": g = put(url, [5 * M] * 5); put(url, [100_000] * 50 + [11 * M]); gone(url, g)
    if shape == "tiny":
        g = put(url, [5 * M] * 6)
        q(url, "insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total) select 't' || n, '', json_build_object('frames', json_build_array(json_build_object('strokes', json_build_array(), 'x', md5(n::text) || md5((n + 1)::text) || repeat(md5(random()::text), 1) ))), false, repeat('x', 64), now(), 'public', 0 from generate_series(1, %s) n", int(os.environ.get("TINY", 30000)))
        gone(url, g)
    b = serve(CHANGE, url, port); was = letters(url); s0 = sizes(url); print(f"== {shape}: before", s0, [c for c in card(b, boss) if "iv" in str(c) or "mpty" in str(c)], flush=True)
    for go in range(int(os.environ.get("GOES", 3))):
        t = time.monotonic(); o = press(b, boss, songs=False); print(f"   pressed ({go + 1}):", told(o), f"{time.monotonic() - t:.1f} s;", sizes(url), [c for c in card(b, boss) if "iv" in str(c) or "mpty" in str(c)], flush=True)
    # ...and Skribl's own call, as a host who asks it whenever it likes
    code = """
import json, os, sys, time
sys.path.insert(0, os.getcwd())
from app import app, db
from skribl import give_room_back
with app.test_request_context():
    at, n, w, t = None, 0, 0, time.monotonic()
    while True:
        g = give_room_back(before=at, commit=db.session.commit); at = g["before"]; n += 1; w += g["written"]
        if not g["more"]: break
print("@@", n, "askings,", w, "written,", round(time.monotonic() - t, 1), "s", g)
"""
    for go in range(2):
        r = subprocess.run([PY, "-c", code], cwd=CHANGE, env=env_for(url), capture_output=True, text=True); print("   asked by a host:", r.stdout.split("@@")[-1].strip() or r.stderr[-500:], sizes(url), flush=True)
    now = letters(url); print("   every row the same to the letter:", now == was); b.stop(); dropdb(url)
