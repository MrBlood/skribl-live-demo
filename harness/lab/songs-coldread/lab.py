"""A site of its own on a database of its own, from the tree named by TREE (default: the second step). Nothing of the tree is written."""
import base64, json, os, random, struct, sys, threading, time
TREE = os.environ.get("TREE", "/tmp/claude-0/s/642407649465/scratchpad/songsin")
sys.dont_write_bytecode = True
os.environ.setdefault("SKRIBL_STAND_IN", "0")
os.environ.setdefault("SKRIBL_SONGS_ONCE", "1")
sys.path[:0] = [TREE, TREE + "/harness"]
os.chdir("/tmp/claude-0/s/642407649465/scratchpad/coldread")
import namesite as N
from namesite import app, Asks, BASE, db, drawing, juno, line, OWN, owner, person, photo, sa, VIOLET
import skribl.storage as storage
from skribl.models import SkriblPost, SkriblPostMedia
try:
    from skribl.models import SkriblSong
except ImportError:
    SkriblSong = None
STORE = app.blueprints["skribl"].skribl_media_store
PG = OWN.url.startswith("postgres")
MINE = [line(VIOLET, (.1, .9), (.9, .9))]

def wav(seed, n=60_000):
    pcm = random.Random(seed).randbytes(n)
    return b"RIFF" + struct.pack("<I", 36 + n) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 22050, 22050, 1, 8) + b"data" + struct.pack("<I", n) + pcm

def url(raw, kind="audio/wav"):
    return f"data:{kind};base64," + base64.b64encode(raw).decode()

def tune(raw, kind="audio/wav", **more):
    return {"data": url(raw, kind), "name": "a song.wav", "trimStart": 0, "trimEnd": 2, **more}

def name(raw, kind="audio/wav"):
    return STORE.key_for(raw, kind)

def with_song(raw, kind="audio/wav", words="With a song", who=juno, **kw):
    p = drawing(**kw)
    p["frames"][0]["music"] = tune(raw, kind)
    a = Asks(who).post("/posts", {"words": words, "payload": p})
    assert a and a.get("ok"), a
    return a["post"]

class inside:
    """Songs are left in their drawings while this is open: a drawing from before."""
    def __enter__(self): self.k = getattr(STORE, '_kinds', ()); STORE._kinds = ()
    def __exit__(self, *a): STORE._kinds = self.k

def one(sql, *a):
    with OWN.connect() as c:
        return c.execute(sql, a).fetchone()

def rows(sql, *a):
    with OWN.connect() as c:
        return c.execute(sql, a).fetchall()

def sid_of(pid):
    return one("select skribl_id from social_posts where public_id = ?", pid)[0]

def orphans():
    return rows("select key, size from skribl_songs s where not exists (select 1 from skribl_post_media m where m.media_key = s.key)")
