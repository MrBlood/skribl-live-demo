"""What one PostgreSQL process holds for a drawing of 200,000 points with a song of 3 MB in it: read as a play reads it, read as its text, written again; each on a connection of its own, and the two on one."""
import psycopg, re, threading, time, sys
from psycopg.types.json import set_json_loads
U = "postgresql://postgres@127.0.0.1:5570/" + (sys.argv[1] if len(sys.argv) > 1 else "c4_day")
def anon(p):
    try: return int(re.search(r"RssAnon:\s+(\d+)", open(f"/proc/{p}/status").read()).group(1)) / 1024
    except Exception: return 0
def fresh(): c = psycopg.connect(U); return c, c.execute("select pg_backend_pid()").fetchone()[0]
def weigh(name, pid, f):
    m, stop = [anon(pid)], threading.Event()
    def look():
        while not stop.is_set(): m.append(anon(pid)); time.sleep(.001)
    t = threading.Thread(target=look); t.start(); a = time.monotonic(); r = f(); took = time.monotonic() - a; stop.set(); t.join(); print(f"{name}: {m[0]:.0f} -> {max(m):.0f} MB, {anon(pid):.0f} after, {took:.2f} s, {r if not isinstance(r, (bytes, str)) else len(r)}", flush=True); return r
import os; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader"); import json
N, MB, L = int(os.environ.get("N", 199980)), float(os.environ.get("MB", 3)), 1
c, p = fresh(); c.execute("drop table if exists weigh_it; create table weigh_it (id int primary key, payload_json json)"); c.commit()
import random, base64; r = random.Random(4); x = y = 300.0; pts = []
for k in range(N): x += r.uniform(-4, 4); y += r.uniform(-4, 4); pts.append({"x": round(x, 2), "y": round(y, 2), "size": round(r.uniform(2, 9), 2), "t": k * 8, "color": "#1f1b2e", **({"start": True} if k % 60 == 0 else {})})
song = "data:audio/wav;base64," + base64.b64encode(os.urandom(int(MB * 1e6))).decode(); body = json.dumps({"frames": [{"strokes": pts, "music": {"data": song, "name": "a"}}], "version": 2}); del pts
c.execute("insert into weigh_it values (1, cast(%s as json))", (body,)); c.commit(); print("text", len(body), "kept in", c.execute("select pg_column_size(payload_json), pg_column_compression(payload_json) from weigh_it").fetchone()); c.close(); del body
def raw(c):
    with c.cursor() as k: set_json_loads(lambda b: b, k); return k.execute("select payload_json from weigh_it where id = %s", (L,)).fetchone()[0]
c, p = fresh(); t = weigh("read as it is written (a play's own)", p, lambda: raw(c)); c.rollback()
new = weigh("...and written again on the same connection", p, lambda: c.execute("update weigh_it set payload_json = cast(%s as json) where id = %s", (t.decode(), L)).rowcount); c.rollback(); c.close()
c, p = fresh(); weigh("read by way of text", p, lambda: c.execute("select payload_json::text from weigh_it where id = %s", (L,)).fetchone()[0]); c.close()
i = t.find(b'"data:audio'); j = t.find(b'"', i + 1); small = t[:i] + b'"/skribl/media/x.wav' + t[j:]; print("text", len(t), "without its song", len(small))
c, p = fresh(); weigh("written without its song, on one of its own", p, lambda: c.execute("update weigh_it set payload_json = cast(%s as json) where id = %s", (small.decode(), L)).rowcount); c.rollback(); c.close()
c, p = fresh(); weigh("in the database alone, by replace", p, lambda: c.execute("update weigh_it set payload_json = cast(overlay(payload_json::text placing '/skribl/media/x.wav' from %s for %s) as json) where id = %s", (i + 2, j - i - 1, L)).rowcount); c.rollback(); c.close()
c, p = fresh(); weigh("how long it is, by way of text", p, lambda: c.execute("select octet_length(payload_json::text) from weigh_it where id = %s", (L,)).fetchone()[0]); c.close()
c, p = fresh(); weigh("its song alone, by its path", p, lambda: c.execute("select octet_length(payload_json #>> '{frames,0,music,data}') from weigh_it where id = %s", (L,)).fetchone()); c.close()
