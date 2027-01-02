"""A stand-in Blooby with the ten on it. Import it: POSTS {key: (post, skribl)}, See, BASE..."""
import json, os, sys, time, base64, io, math, struct, wave
SKRIBL = os.environ.get("SKRIBL_TREE", "/home/user/skribl-live-demo"); sys.path[:0] = [SKRIBL + "/harness", SKRIBL]; Q = "/tmp/claude-0/s/369627140072/scratchpad/q/"; os.chdir(SKRIBL)
from namesite import *      # noqa: F403
from namesite import Asks, Pen, See, BASE, PHONE, juno, owner, sync_playwright, url, TALL
from PIL import Image, ImageDraw
NAMES = {"curly": "Curly", "cat": "Is that tuna?", "bounce": "Bounce", "skull": "Old Tom", "flower": "For Nana", "sun": "Too bright", "pears": "Two pears", "sea": "Out past the buoy", "pug": "Gus", "bloob": "The door"}
POEM = "Turn left where the moss begins.\nThe door is never locked.\nShe hears you on the path."
def tune(secs=10.4, rate=11025):      # a slow little waltz, plucked
    N = int(secs * rate); out = [0.0] * N; f = lambda n: 440 * 2 ** ((n - 69) / 12)      # noqa: E731
    for k, n in enumerate([57, 64, 69, 62, 69, 74, 55, 62, 71, 60, 67, 72, 57, 64, 72, 62, 69, 77, 55, 64, 71, 60, 64, 72]):
        a = int(k * .43 * rate)
        for i in range(min(N - a, int(1.6 * rate))): t = i / rate; out[a + i] += math.exp(-3.1 * t) * (math.sin(6.283 * f(n) * t) + .35 * math.sin(6.283 * 2 * f(n) * t)) * min(1, t * 200)
    b = io.BytesIO(); w = wave.open(b, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); m = max(map(abs, out)); w.writeframes(b"".join(struct.pack("<h", int(15000 * v / m)) for v in out)); w.close(); return "data:audio/wav;base64," + base64.b64encode(b.getvalue()).decode()
def rest(d):      # what a post rests on: the drawing, finished
    w, h = d["canvasSize"]["cssWidth"], d["canvasSize"]["cssHeight"]; k = 2.0; f = d["frames"][0]; im = Image.new("RGB", (round(w * k), round(h * k)), d["background"]["color"]); ph = f.get("photo")
    if ph: im = Image.open(io.BytesIO(base64.b64decode(ph["data"].split(",")[1]))).convert("RGB").resize(im.size)
    g = ImageDraw.Draw(im); last = None
    for p in f["strokes"]:
        x, y, r = p["x"] * k, p["y"] * k, max(.5, p["size"] * k / 2)
        if last and not p.get("start"): g.line([last[0], last[1], x, y], fill=p["color"], width=max(1, round(r + last[2])))
        g.ellipse([x - r, y - r, x + r, y + r], fill=p["color"]); last = (x, y, r)
    card = Image.new("RGB", (1200, 630), "#ffffff"); s = min(1092 / im.width, 492 / im.height); m = im.resize((round(im.width * s), round(im.height * s))); card.paste(m, (round((1200 - m.width) / 2), round((546 - m.height) / 2))); return {"thumbnail": url(card), "thumbnailLarge": url(im)}
TEN = json.load(open(Q + "ten.json")); POSTS = {}
def put(keys, bloob=None):
    for k in keys:
        p = bloob if k == "bloob" else TEN[k]; p = {**p, **(rest(p) if k != "bloob" else {})}
        if k == "sea": p["frames"][0]["music"] = p["music"] = {"data": tune(), "name": "Low tide.wav", "start": 0, "end": 10.4, "duration": 10.4}
        for _ in range(5):
            a = Asks(juno).post("/posts", {"words": NAMES[k], "payload": p})
            if (a or {}).get("error") != "resting": break
            time.sleep(.4)
        assert a and a.get("ok"), (k, str(a)[:300]); POSTS[k] = a["post"]
    return POSTS
