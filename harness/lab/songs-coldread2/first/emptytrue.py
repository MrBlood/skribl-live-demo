"""Is the card's 'Empty' true? Tables of many drawings, just written anew (so nothing is empty), of several sizes: what the card would say is empty, and whether it would offer to give it back."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/cold/work")
from rig import *
url = newdb("empty"); migrate(CHANGE, url); os.environ.update(env_for(url)); sys.path.insert(0, CHANGE); os.chdir(CHANGE); sys.dont_write_bytecode = True
from app import app, db
from skribl import room_taken
import social.running as running
def pts(n, seed): p, g = strokes(seed, n); return json.dumps({"frames": [{"strokes": p, "strokeGroups": g, "background": {"color": "#f6f2ea"}}], "background": {"color": "#f6f2ea"}, "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "playbackMode": "replay", "version": 2, "schemaVersion": 2, "metadataStripped": True})
LINE = json.dumps({"drawn": 15000, "play": 15000, "speed": None, "shape": [0.1234] * 48}, separators=(",", ":"))
for rows, n, card in ((300, 1500, 60_000), (5_000, 300, 60_000), (20_000, 60, 0), (60_000, 30, 0), (60_000, 150, 0), (20_000, 300, 5_000)):
    q(url, "truncate skribl_posts cascade"); body = pts(n, 1)
    q(url, "insert into skribl_posts (public_id, user_id, title, caption, payload_json, has_audio, kind, pages, canvas_w, canvas_h, line_json, ground, on_photo, inks, views_total, created_at, visibility) select 'x' || g, 'site:abcdefghijkl', 'A drawing of a house', '', (left(%s, -1) || ', \"thumbnail\": \"' || coalesce((select string_agg(md5(random()::text || g || i), '') from generate_series(1, %s) i), '') || '\"}')::json, false, 'pad', 1, 816, 612, %s, '#f6f2ea', false, 'black purple', 12, now(), 'unlisted' from generate_series(1, %s) g", body, card // 32, LINE, rows)
    q(url, "vacuum full skribl_posts"); q(url, "analyze skribl_posts")
    with app.app_context():
        r = room_taken(); held, whole, idx = q(url, "select sum(pg_column_size(payload_json)), pg_total_relation_size('skribl_posts'), pg_indexes_size('skribl_posts') from skribl_posts")[0]
        e = next((p["bytes"] for p in r if p["what"] == "empty"), 0); print(f"{rows:6} drawings of {held / rows / 1000:6.1f} KB: the table {whole >> 20} MB (indexes {idx >> 20}); said to be empty {e / 1e6:.1f} MB; offered to give back: {bool(running.spare(r))}")
