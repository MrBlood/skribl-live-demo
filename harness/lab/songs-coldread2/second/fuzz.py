"""externalise_payload now against externalise_payload before, over drawings of every shape: the same out, and what was handed in untouched, to the letter and to the object."""
import sys, os, re, random, json, copy, types
sys.path.insert(0, "/tmp/claude-0/s/828744287579/scratchpad/cold2/change"); os.environ.setdefault("SECRET_KEY", "x"); os.environ.setdefault("DATABASE_URL", "sqlite://")
import skribl.storage as new
from skribl.validation import _iter_media_items
src = open("/tmp/claude-0/s/828744287579/scratchpad/cold2/mine/storage_before.py").read(); ns = types.ModuleType("skribl.storage_before"); ns.__package__ = "skribl"; ns.__file__ = "x"; exec(compile(src, "storage_before.py", "exec"), ns.__dict__)
class Store:
    externalises = True
    def __init__(self, songs_only, rides): self.songs_only, self.rides = songs_only, rides
    def takes(self, t): return t.startswith("audio/") if self.songs_only else True
    def name_of(self, v): return str(hash(v))
    def put_data_url(self, v): k = f"{abs(hash(v)):x}"; return "/media/" + k, k
U = lambda r, kind: f"data:{kind};base64," + "".join(r.choice("ABCDEFGH") for _ in range(r.choice([4, 8]))) + "AAAA"
def part(r):
    p = {"strokes": [{"x": 1}], "strokeGroups": [1]}
    for s in ("photo", "music"):
        k = r.random()
        if k < .5: p[s] = {"data": U(r, "image/png" if s == "photo" else "audio/wav"), "name": "n", "deep": {"a": [1]}}
        elif k < .6: p[s] = None
        elif k < .7: p[s] = {"data": None}
        elif k < .8: p[s] = {"data": "/media/abc"}
    for s in ("baseSnapshot", "bakedSnapshot", "snapshot"):
        if r.random() < .3: p[s] = U(r, "image/png")
    return p
def ids(x, out):
    out.append(id(x))
    for v in (x.values() if isinstance(x, dict) else x if isinstance(x, list) else ()): ids(v, out)
    return out
bad = n = moved = 0
for seed in range(20000):
    r = random.Random(seed); p = part(r) if r.random() < .6 else {}
    if r.random() < .85:
        p["frames"] = [part(r) for _ in range(r.randint(0, 5))]
        if p["frames"] and r.random() < .15: p["frames"].append(p["frames"][0])      # (one page twice, the very same object)
    st = Store(r.random() < .5, r.random() < .5); was, objs = json.dumps(p), ids(p, [])
    try: a = new.externalise_payload(p, st, _iter_media_items)
    except Exception as e: a = type(e).__name__
    same_in = json.dumps(p) == was and ids(p, []) == objs
    try: b = ns.externalise_payload(copy.deepcopy(p), st, _iter_media_items)
    except Exception as e: b = type(e).__name__
    n += 1; ok = json.dumps(a, sort_keys=False) == json.dumps(b, sort_keys=False) and same_in; bad += not ok; moved += isinstance(a, tuple) and bool(a[1])
    if not ok and bad < 4: print(seed, same_in, str(a)[:300], "\n   ", str(b)[:300])
print(n, "drawings,", moved, "with something moved; not the same as before, or what was handed in changed:", bad)
