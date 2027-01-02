"""WHAT A PLAY IS HANDED, before the change and after: the same, whatever names whatever, gone or there, once or many times, with its photo or without."""
import sys, random, copy, json, tracemalloc
sys.path.insert(0, "/tmp/claude-0/s/369627140072/scratchplay"); sys.path.insert(0, "/tmp/claude-0/s/369627140072/scratchpad/coldread4-scripts/difftree")
import skribl.describing as new, skribl.describing_was as was
assert "made" in open(new.__file__).read() and "made = {}" not in open(was.__file__).read()
r = random.Random(4); keys = [("%064x" % r.getrandbits(256)) + e for e in (".mp3", ".wav", ".m4a", ".jpg", ".png", ".webp", ".ogg")]; there = {k: (r.randbytes(r.randrange(1, 3000)), "audio/mpeg" if k[-3:] in ("mp3", "wav", "m4a", "ogg") else "image/jpeg") for k in keys if r.random() < .75}
there[keys[0]] = (b"", "audio/mpeg")       # (a store that hands back nothing of it)
class Store:
    rides = True; n = 0
    def read(self, k): Store.n += 1; return there.get(k)
for m in (new, was): m._installed_media_store = m.installed_store = Store
def item(kind):
    c = r.random()
    if c < .15: return None
    v = r.choice(["data:audio/mpeg;base64,AAAA", "", None, 7, "/media/nothing-like-it", "/media/" + "a" * 64 + ".mp3"]) if c < .35 else r.choice(["/media/", "https://x.test/a/b/", "", "/skribl/media/"]) + r.choice(keys) + r.choice(["", "", "?v=2", "/", "?a/b"])
    return {"data": v, "name": "n"} if r.random() < .95 else "odd"
def one():
    fr = [{k: v for k, v in (("music", item("m")), ("photo", item("p")), ("baseSnapshot", item("p")), ("strokes", [])) if v is not None} for _ in range(r.randrange(0, 5))]
    p = {"frames": fr, "music": item("m"), "photo": item("p")}; return {k: v for k, v in p.items() if v is not None}
odd = n = 0
for i in range(6000):
    p = one()
    for f in (lambda m, x: m.with_songs(x), lambda m, x: (m._inline_media(x), x)[1]):
        outs = []
        for m in (was, new):
            x = copy.deepcopy(p); y = copy.deepcopy(p); Store.n = 0
            try: o = f(m, x); outs.append((json.dumps(o, sort_keys=True), json.dumps(x, sort_keys=True) == json.dumps(y, sort_keys=True), Store.n))
            except Exception as e: outs.append((type(e).__name__, str(e)[:60], 0))
        n += 1; odd += outs[0][:2] != outs[1][:2]
        if outs[0][:2] != outs[1][:2] and odd < 4: print(p, outs)
print(n, "asked of both; not the same:", odd)
