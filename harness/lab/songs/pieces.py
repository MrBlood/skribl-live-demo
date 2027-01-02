"""What a song that PostgreSQL has packed (a recording with silence in it) costs to read whole, as main's read does, and in pieces, as the change's does: seconds, and what the one backend held at its most. RIG_PG says where."""
import sys, os
sys.path.insert(0, "/tmp/claude-0/s/687834978695/scratchpad/reader"); os.chdir("/tmp/claude-0/s/687834978695/scratchpad/reader")
from lib import *
url = rig.PG + "/postgres"
PIECE = 1 << 19
def hwm(pid):
    d = open(f"/proc/{pid}/status").read(); return {k: int(re.search(k + r":\s+(\d+)", d).group(1)) // 1024 for k in ("VmHWM", "RssAnon")}
def quiet(seed, n, share):
    """A WAV: 16-bit noise-like music, `share` of it silence, in stretches of a second."""
    rnd = random.Random(seed); out = bytearray(b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 44100, 2, 16) + b"data" + struct.pack("<I", n)); out += bytes(4096)
    while len(out) < n + 44: out += bytes(44100) if rnd.random() < share else rnd.randbytes(44100)
    return bytes(out[:n + 44])
with psycopg.connect(url, autocommit=True) as c:
    c.execute("drop table if exists pieces"); c.execute("create table pieces (key text primary key, data bytea not null, size int not null)")
    for name, b in (("3 MB, packed (4 in 10 silent)", quiet(1, 3_000_000, .4)), ("3 MB, as it is", random.Random(2).randbytes(3_000_000)), ("11 MB, packed (4 in 10 silent)", quiet(3, 11_000_000, .4)), ("11 MB, as it is", random.Random(4).randbytes(11_000_000))):
        c.execute("insert into pieces values (%s, %s, %s)", (name, b, len(b)))
    print(c.execute("select key, size, pg_column_size(data), pg_column_compression(data) from pieces").fetchall(), flush=True)
for name in ("3 MB, packed (4 in 10 silent)", "3 MB, as it is", "11 MB, packed (4 in 10 silent)", "11 MB, as it is"):
    for how in ("whole", "pieces"):
        t_ = []
        for again in range(3):
            with psycopg.connect(url, autocommit=True) as c:
                pid = c.info.backend_pid; c.execute("select 1"); was = hwm(pid); t = time.monotonic()
                if how == "whole": b = c.execute("select data from pieces where key = %s", (name,)).fetchone()[0]
                else:
                    size = c.execute("select size from pieces where key = %s", (name,)).fetchone()[0]
                    b = b"".join(bytes(c.execute("select substr(data, %s, %s) from pieces where key = %s", (at, PIECE, name)).fetchone()[0]) for at in range(1, size + 1, PIECE))
                t_.append(round(time.monotonic() - t, 2)); now = hwm(pid)
        print(f"{name:32} {how:7} {t_} s; the backend's most {was['VmHWM']} -> {now['VmHWM']} MB, anon after {now['RssAnon']}", len(b), flush=True)
with psycopg.connect(url, autocommit=True) as c: c.execute("drop table pieces")
