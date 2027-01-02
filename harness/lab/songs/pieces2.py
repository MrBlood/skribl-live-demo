"""As pieces.py, with the songs' table as the migration makes it (EXTERNAL: never packed), and only what the backend holds of its own (RssAnon), looked at every two milliseconds."""
import sys; sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader/mine")
from mylib import *
url = rig.PG + "/postgres"; PIECE = 1 << 19
def anon(pid):
    try: return int(re.search(r"RssAnon:\s+(\d+)", open(f"/proc/{pid}/status").read()).group(1)) / 1024
    except (OSError, AttributeError): return 0
with psycopg.connect(url, autocommit=True) as c:
    c.execute("drop table if exists pieces"); c.execute("create table pieces (key text primary key, data bytea not null, size int not null)"); c.execute("alter table pieces alter column data set storage external")
    for name, n in (("3 MB", 3_000_000), ("11 MB", 11_000_000)): c.execute("insert into pieces values (%s, %s, %s)", (name, random.Random(n).randbytes(n), n))
for name in ("3 MB", "11 MB"):
    for how in ("whole", "pieces"):
        for again in range(2):
            with psycopg.connect(url, autocommit=True) as c:
                pid = c.info.backend_pid; c.execute("select 1"); most, stop = [anon(pid)], threading.Event()
                def look():
                    while not stop.is_set(): most.append(anon(pid)); time.sleep(.002)
                t_ = threading.Thread(target=look); t_.start(); t = time.monotonic()
                if how == "whole": b = c.execute("select data from pieces where key = %s", (name,)).fetchone()[0]
                else:
                    size = c.execute("select size from pieces where key = %s", (name,)).fetchone()[0]
                    b = b"".join(bytes(c.execute("select substr(data, %s, %s) from pieces where key = %s", (at, PIECE, name)).fetchone()[0]) for at in range(1, size + 1, PIECE))
                took = time.monotonic() - t; stop.set(); t_.join(); print(f"{name} {how}: {took:.2f} s; its own memory {most[0]:.1f} -> {max(most):.1f} MB, {anon(pid):.1f} after", flush=True)
with psycopg.connect(url, autocommit=True) as c: c.execute("drop table pieces")
