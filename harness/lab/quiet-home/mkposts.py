"""The quiet player's ten, posted on the practice Blooby on 5012 by three people, oldest first."""
import json, re, io, base64, math, struct, wave, sys, urllib.request
from PIL import Image, ImageDraw
S = "/tmp/claude-0/s/687834978695/scratchpad/"; BASE = "http://localhost:5012"
t = open("/home/user/lab/harness/lab/sign/quiet2/ten.js").read(); TEN = {d["key"]: d for d in json.loads(t[t.index("["):t.rindex("]") + 1])}
STATE = json.load(open(S + "practice_q/STATE.json"))["people"]
def url(im, kind="PNG"): b = io.BytesIO(); im.save(b, kind, **({"quality": 90} if kind == "JPEG" else {})); return f"data:image/{kind.lower()};base64," + base64.b64encode(b.getvalue()).decode()
def tune(secs=10.4, rate=11025):
    N = int(secs * rate); out = [0.0] * N; f = lambda n: 440 * 2 ** ((n - 69) / 12)
    for k, n in enumerate([57, 64, 69, 62, 69, 74, 55, 62, 71, 60, 67, 72, 57, 64, 72, 62, 69, 77, 55, 64, 71, 60, 64, 72]):
        a = int(k * .43 * rate)
        for i in range(min(N - a, int(1.6 * rate))): u = i / rate; out[a + i] += math.exp(-3.1 * u) * (math.sin(6.283 * f(n) * u) + .35 * math.sin(6.283 * 2 * f(n) * u)) * min(1, u * 200)
    b = io.BytesIO(); w = wave.open(b, "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); m = max(map(abs, out)); w.writeframes(b"".join(struct.pack("<h", int(15000 * v / m)) for v in out)); w.close(); return "data:audio/wav;base64," + base64.b64encode(b.getvalue()).decode()
def frame(strokes, paper):
    pts, groups = [], []
    for s in strokes:
        p = s["p"]; groups.append(len(p) // 4)
        for i in range(0, len(p), 4): pts.append({"x": p[i], "y": p[i + 1], "size": p[i + 2], "t": p[i + 3], "color": s["c"], **({"start": True} if not i else {})})
    return {"strokes": pts, "strokeGroups": groups, "background": {"color": paper}}
def payload(k):
    d = TEN[k]; paper = d["paper"]; fr = [frame(p, paper) for p in d["pages"]] if d.get("pages") else [frame(d["strokes"], paper)]
    p = {"frames": fr, "background": {"color": paper}, "canvasSize": {"cssWidth": d["w"], "cssHeight": d["h"]}, "version": 2, "schemaVersion": 2, "playbackMode": "flip" if d.get("pages") else "replay"}
    if d.get("pages"): p["fps"] = d["fps"]
    if d.get("photo"): fr[0]["photo"] = {"data": d["photo"], "name": "dusk.jpg", "fit": "cover", "offset": {"x": .5, "y": .5}, "zoom": 1}
    if d.get("song"): fr[0]["music"] = p["music"] = {"data": tune(), "name": "Low tide.wav", "start": 0, "end": 10.4, "duration": 10.4}
    w, h, K = d["w"], d["h"], 2.0; im = Image.new("RGB", (round(w * K * 2), round(h * K * 2)), paper)
    if d.get("photo"): im = Image.open(io.BytesIO(base64.b64decode(d["photo"].split(",")[1]))).convert("RGB"); r = max(w * K * 2 / im.width, h * K * 2 / im.height); im = im.resize((round(im.width * r), round(im.height * r))); x0, y0 = (im.width - round(w * K * 2)) // 2, (im.height - round(h * K * 2)) // 2; im = im.crop((x0, y0, x0 + round(w * K * 2), y0 + round(h * K * 2)))
    g, last = ImageDraw.Draw(im), None
    for q in fr[0]["strokes"]:
        x, y, r = q["x"] * K * 2, q["y"] * K * 2, max(1, q["size"] * K)
        if last and not q.get("start"): g.line([last[0], last[1], x, y], fill=q["color"], width=max(1, round(r + last[2])))
        g.ellipse([x - r, y - r, x + r, y + r], fill=q["color"]); last = (x, y, r)
    im = im.resize((round(w * K), round(h * K)), Image.LANCZOS); card = Image.new("RGB", (1200, 630), "#ffffff"); s = min(1092 / im.width, 492 / im.height); m = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); card.paste(m, (round((1200 - m.width) / 2), round((546 - m.height) / 2)))
    p.update(thumbnail=url(card), thumbnailLarge=url(im)); return p
def ask(who, path, body=None):
    ck = "; ".join(f"{c['name']}={c['value']}" for c in STATE[who]["cookies"]); r = urllib.request.urlopen(urllib.request.Request(BASE + "/", headers={"Cookie": ck})); page = r.read().decode(); tok = re.search(r'name="social-csrf" content="([^"]+)"', page).group(1)
    more = [v.split(";")[0] for v in r.headers.get_all("Set-Cookie") or []]
    q = urllib.request.Request(BASE + path, data=json.dumps(body).encode(), headers={"Cookie": "; ".join([ck] + more), "Content-Type": "application/json", "X-Social-CSRF": tok, "Origin": BASE, "Referer": BASE + "/"})
    try: return json.loads(urllib.request.urlopen(q).read())
    except urllib.error.HTTPError as e: return {"error": e.code, "said": e.read().decode()[:300]}
WHO = [("skull", "theo", "Old Tom"), ("bounce", "juno", "Bounce"), ("flower", "mira", "For Nana"), ("sea", "theo", "Out past the buoy"), ("pug", "mira", "Gus, waiting"), ("pears", "juno", "Two pears"), ("sun", "theo", "Too bright"), ("cat", "mira", "Is that tuna?"), ("curly", "juno", "Curly")]
if __name__ == "__main__":
    out = {}
    for k, who, words in WHO:
        if len(sys.argv) > 1 and k not in sys.argv[1:]: continue
        a = ask(who, "/posts", {"words": words, "payload": payload(k)}); print(k, str(a)[:200], flush=True); out[k] = a.get("post")
    json.dump(out, open(S + "qh/posts.json", "w"))
