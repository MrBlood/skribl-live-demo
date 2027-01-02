"""The largest drawing there can be (a Flip of photos, 24 MB, none of it packs) given back room: what the one backend that writes it again holds, how long its row is held, on a small server."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
from common import noise
url = rig.PG + "/c4_day"
def anon(pid):
    try: d = open(f"/proc/{pid}/status").read(); return int(re.search(r"RssAnon:\s+(\d+)", d).group(1)) // 1024
    except (OSError, AttributeError): return 0
ids = []
for mb in (3, 10, 24):
    with psycopg.connect(url, autocommit=True) as c:
        p = json.dumps({"frames": [{"strokes": [], "strokeGroups": [], "background": {"color": "#f6f2ea"}, "photo": {"data": "data:image/jpeg;base64," + noise(mb * 1_000_000 // 3)}} for _ in range(3)], "schemaVersion": 2, "version": 2})
        i = c.execute("insert into skribl_posts (public_id, title, payload_json, has_audio, delete_token_hash, created_at, visibility, views_total) values (%s, '', %s, false, %s, now(), 'public', 0) returning id", (uuid.uuid4().hex[:12], p, "x" * 64)).fetchone()[0]
    sys.path.insert(0, CHANGE)
    from skribl.room import _again
    import sqlalchemy as sa
    e = sa.create_engine(url.replace("postgresql://", "postgresql+psycopg://"))
    with e.connect() as k:
        pid = k.execute(sa.text("select pg_backend_pid()")).scalar(); k.commit(); most, stop = [anon(pid)], threading.Event()
        def look():
            while not stop.is_set(): most.append(anon(pid)); time.sleep(.005)
        t_ = threading.Thread(target=look); t_.start(); t = time.monotonic(); ok = _again(k, i); k.commit(); took = time.monotonic() - t; stop.set(); t_.join()
        print(f"{mb} MB: written again {ok}, its row held {took:.2f} s; the backend held {most[0]} -> {max(most)} MB at the most, {anon(pid)} after", flush=True)
    e.dispose()
