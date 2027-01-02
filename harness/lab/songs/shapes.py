"""Which shapes of an old drawing make put_away's own steps raise something, and what: as it is, those are caught and the drawing passed by; with TypeError and KeyError let through (my break S10a) the button would stop at that drawing every time."""
import sys, os, json, base64, collections, itertools, random
sys.path.insert(0, os.getcwd())
from skribl.storage import externalise_payload, _songs_inside, MediaStore, STRIPPED
from skribl.mediameta import strip_payload
from skribl.validation import _iter_media_items
class Fake(MediaStore):
    rides = True
    def takes(self, k): return k.startswith("audio/")
    def put_bytes(self, *a): pass
    def url_for_key(self, k): return "/media/" + k
U = "data:audio/wav;base64," + base64.b64encode(b"RIFF" + bytes(60)).decode(); PH = "data:image/jpeg;base64," + base64.b64encode(b"\xff\xd8\xff" + bytes(50)).decode()
odd = [None, 5, 1.5, True, "s", "", [], {}, [1], {"a": 1}, [None], {"data": None}, {"data": 5}, {"data": []}, {"data": {}}, {"data": PH}, {"data": U}]
seen = collections.Counter(); which = {}
def go(p, label):
    st = Fake()
    try:
        songs = _songs_inside(p, st)
        if not songs: return
        for v in songs: base64.b64decode(v.strip().partition(",")[2], validate=True)
        whole = p if p.get(STRIPPED) else dict(strip_payload(p), **{STRIPPED: True}); q, keys = externalise_payload(whole, st, _iter_media_items); json.dumps(q); seen["fine"] += 1
    except Exception as e: k = type(e).__name__; seen[k] += 1; which.setdefault(k, (label, str(e)[:80]))
M = {"data": U, "name": "x.wav"}
for stripped in (False, True):
    for k in ("photo", "music", "frames", "baseSnapshot", "thumbnail", "thumbnailSmall", "background", "takes", "wrap", "strokes", "version", "canvasSize"):
        for o in odd:
            p = {"music": dict(M), "frames": [{"strokes": [], "music": dict(M)}]}; p[k] = o
            if stripped: p[STRIPPED] = True
            go(p, (stripped, "top", k, o))
            p = {"frames": [{"strokes": [], "music": dict(M)}, {"music": dict(M)}]}; p["frames"][1][k] = o
            if stripped: p[STRIPPED] = True
            go(p, (stripped, "page", k, o))
    for o in odd:
        for inner in ("name", "trimStart", "fit", "peaks"):
            go({"music": dict(M, **{inner: o}), **({STRIPPED: True} if stripped else {})}, (stripped, "music", inner, o))
        go({"music": dict(M), "frames": [o, {"music": dict(M)}], **({STRIPPED: True} if stripped else {})}, (stripped, "a page is", o))
print(dict(seen)); print(which)
