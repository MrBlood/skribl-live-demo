"""Posts for the signature's page, on the practice Blooby: each drawing with its words, its picture and its maker."""
import base64, hashlib, hmac, io, json, math, os, pathlib, random, sys
S = pathlib.Path("/tmp/claude-0/s/690668761740/scratchpad"); ROOT = pathlib.Path("/home/user/skribl-live-demo"); SITE = json.load(open(S / "site/site.json"))
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_SOCIAL_HOSTS"): os.environ.pop(k, None)
os.environ.update(SITE["env"]); sys.path[:0] = [str(ROOT), str(ROOT / "harness"), str(S / "art")]
from playwright.sync_api import sync_playwright
from app import app, db
import social.security as security
from social.models import Follow, Person, new_person_id, utcnow
import bloobpage
BASE = SITE["base"]; DEMO = ROOT / "skribl/static/help/demos"; INK = "#1f1b2e"
for b in list(security.LIMITS): security.LIMITS[b] = (10 ** 9, security.LIMITS[b][1])

def person(handle, name):
    with app.app_context():
        p = db.session.query(Person).filter_by(handle=handle).first()
        if p is None:
            p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow()); db.session.add(p); db.session.flush()
            me = db.session.query(Person).filter_by(handle="owner").first(); db.session.add(Follow(follower_id=me.id, followed_id=p.id)); db.session.commit()
        return p.id, p.public_id, p.session_gen
def cookie(w):
    with app.test_request_context("/"): return security.site().serializer.dumps({"s": "scenes-" + w[1][-12:], "p": w[1], "g": w[2]})
def send(w, path, body):
    c = app.test_client(); sid = "scenes-" + w[1][-12:]
    with app.test_request_context("/"): h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
    c.set_cookie(security.COOKIE, cookie(w), domain="localhost"); r = c.post(path, json=body, headers=h, base_url=BASE); return r.status_code, r.get_json()

# ---- drawings
def payload(strokes, w=816, h=612, ground="#f6f2ea", photo=None, **more):
    """`strokes`: [color, [(x, y, w, t)]]"""
    pts, groups = [], []
    for col, P in strokes:
        groups.append(len(P)); pts += [{"x": round(x, 1), "y": round(y, 1), "t": round(t), "color": col, "size": round(s, 2), **({"start": True} if not i else {})} for i, (x, y, s, t) in enumerate(P)]
    under = {"background": {"color": ground}}; f = {"strokes": pts, "strokeGroups": groups, **under}
    if photo: f["photo"] = photo
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "pauseMode": "tight", "frames": [f], **under, "canvasSize": {"cssWidth": w, "cssHeight": h}, **more}
def timed(lines, speed=420, gap=(120, 420), seed=1):
    """A hand's time for each line: its length at a pace, and a pause before the next."""
    r = random.Random(seed); t, out = 0, []
    for col, P, *_ in lines:
        Q, last = [], None
        for x, y, w in P:
            if last: t += max(4, math.dist(last, (x, y)) / speed * 1000)
            Q.append((x, y, w, t)); last = (x, y)
        out.append([col, Q]); t += r.uniform(*gap)
    return out
def lab(name):
    """One of the morning's drawings, as [colour, [x, y, w, t, ...]]."""
    src = (S / "lab/harness/lab/museum/page/data.js").read_text(); a = src.index("const DRAWN=") + 12; dec = json.JSONDecoder(); D, _ = dec.raw_decode(src[a:]); return [[c, [(p[i], p[i + 1], p[i + 2], p[i + 3]) for i in range(0, len(p), 4)]] for c, p in D]
def demo(name): return json.load(open(DEMO / f"{name}.json"))

def boat():
    from kite import cat
    CR, ROSE = "#fff4e3", "#ff5d8f"; L = []
    def line(P, w, col=CR, taper=(.12, .2), lo=.35):
        q = cat(P, 2.4); n = len(q); L.append([col, [(x, y, w * (lo + (1 - lo) * math.sin(math.pi / 2 * min(1, i / (n - 1) / taper[0])) * math.sin(math.pi / 2 * min(1, (1 - i / (n - 1)) / taper[1])))) for i, (x, y) in enumerate(q)]])
    line([(338, 226), (352, 246), (384, 254), (418, 248), (438, 226), (400, 233), (364, 232), (338, 226)], 6.5, taper=(.05, .06), lo=.7); line([(352, 236), (372, 243), (398, 244), (424, 236)], 7, lo=.6)
    line([(388, 232), (387, 196), (389, 160)], 5, lo=.6)
    line([(394, 168), (414, 190), (426, 218), (396, 220), (394, 168)], 5, taper=(.05, .08), lo=.7); line([(400, 184), (404, 214), (408, 194), (412, 214), (415, 202), (419, 214)], 5.5, lo=.7); line([(381, 178), (366, 200), (356, 218), (381, 220), (381, 178)], 5, taper=(.05, .08), lo=.7)
    line([(389, 160), (404, 154), (412, 160), (402, 166), (390, 168)], 5, ROSE, (.05, .1), .7)
    for a in ([(300, 238), (312, 232), (324, 238)], [(446, 246), (458, 240), (470, 245)], [(330, 268), (344, 262), (356, 268), (368, 263)], [(412, 272), (426, 266), (438, 271)]): line(a, 3.6, lo=.3)
    line([(300, 150), (318, 122), (296, 96), (312, 66), (298, 38), (306, 14)], 7.5, taper=(.2, .4), lo=.15); line([(392, 136), (410, 104), (388, 78), (406, 48), (394, 20), (400, 6)], 8, taper=(.2, .4), lo=.15); line([(478, 156), (494, 126), (474, 100), (492, 70), (480, 42), (486, 18)], 7, taper=(.2, .4), lo=.15)
    return L

def photo(path):
    from PIL import Image
    im = Image.open(path).convert("RGB"); im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS); b = io.BytesIO(); im.save(b, "JPEG", quality=86); return {"data": "data:image/jpeg;base64," + base64.b64encode(b.getvalue()).decode(), "name": "photo.jpg", "fit": "cover", "offset": {"x": .5, "y": .5}, "zoom": 1, "opacity": 1, "blur": 0}

def draws():
    import oak, kite
    r = random.Random(5); T = timed(oak.strokes, speed=150, gap=(300, 2500), seed=5)
    yield dict(id="oak", who="leo", title="Eleven evenings", text="Eleven evenings.\nI kept thinking it was finished\nand it kept being a tree.", look=dict(style="script", size=.064), payload=payload(T, playSpeed="auto"))
    yield dict(id="kite", who="mira", title="Hold on", text="You can let go\nof almost\nanything.\n\nNot this.", look=dict(style="skribl", size=.085), payload=payload(timed(kite.strokes, speed=520, gap=(140, 460)), 531, 944))
    yield dict(id="coffee", who="ada", title="Monday", text="Monday came in\ntoo hot to drink.\nI gave it a boat\nand waited.", look=dict(style="script", size=.085), payload=payload(timed(boat(), speed=430, gap=(160, 420)), photo=photo(S / "photos/coffee.png")))
    yield dict(id="house", who="juno", title="Come round", text="Turn left where the moss begins.\nThe door is never locked.\nShe hears you on the path\nand puts the kettle on.", look=dict(style="script", size=.058, ink="#4b2fd0"), payload=payload(lab("house")))
    import cloud
    yield dict(id="cloud", who="owner", title="Not a cloud", text="I’m not a cloud.\nI only look like one\nfrom down there.", look=dict(style="skribl", size=.07), payload=payload(timed(cloud.strokes, speed=460, gap=(150, 420))))
    for i, w, t, x, l in (("cat", "theo", "Not for me", "She isn’t waiting for you.\nShe just likes to sit here\nand face the door.", dict(style="skribl", size=.062)),
                          ("pug", "sam", "A complaint", "I would like to report\nan empty bowl.\nIt has been one minute.", dict(style="print", size=.064)),
                          ("snail", "wilhelmina", "The long way", "No rush.\nI brought my house with me.", dict(style="script", size=.072, ink="#4b2fd0")),
                          ("skull", "owner", "Dressed for it", "Dress well.\nYou never know how long\nyou’ll be staying.", dict(style="skribl", size=.064)),
                          ("footballer", "ada", "Ninety minutes", "Sorry about the knees, Mom.\nIt was a very good goal.", dict(style="script", size=.066)),
                          ("jellyfish", "wren", "Drift", "No bones,\nno plan.\nShe goes where\nthe water goes,\nand glows.", dict(style="script", size=.07, ink="#3a2690")),
                          ("mirror", "kit", "Then this", "I liked who I was.\nThen I was this.", dict(style="print", size=.078, ink="#4b2fd0")),
                          ("flip-wave", "juno", "Hi", "He’s been waving\nsince Tuesday.\nSomebody say hi.", dict(style="skribl", size=.075))):
        yield dict(id=i, who=w, title=t, text=x, look=l, payload=demo(i))

WHO = {"leo": "Leo Marsh", "ada": "Ada Moreno", "sam": "Sam Reyes", "kit": "Kit Aldous", "wren": "Wren Okafor", "wilhelmina": "Wilhelmina Fitzgerald-Montgomery"}
PIC = """async (p) => { const d = document.createElement('div'); d.className = 'skribl-inline is-plain is-preview'; d.style.cssText = 'width:816px'; d.innerHTML = '<canvas class="skribl-inline-canvas" hidden></canvas><div class="skribl-inline-prog"></div><div class="skribl-inline-nib"></div>'; document.body.append(d);
  const pl = SkriblInline.attach(d, p, { dpr: 2, ambient: true }); const w = p.canvasSize.cssWidth, h = p.canvasSize.cssHeight, c = d.querySelector('canvas'); for (let i = 0; i < 200 && (c.hidden || !c.width); i++) await new Promise((r) => setTimeout(r, 50)); await new Promise((r) => setTimeout(r, 900)); for (let i = 0; i < 400; i++) { const q = pl.water && pl.water(); if (!q || q.ended()) break; await new Promise((r) => setTimeout(r, 60)); }
  const flip = p.playbackMode === 'flip'; if (flip) { pl.seek(0); await new Promise((r) => setTimeout(r, 300)); } const out = (W, H, q, bg) => { const e = document.createElement('canvas'); e.width = W; e.height = H; const g = e.getContext('2d'); g.imageSmoothingQuality = 'high'; if (bg) { g.fillStyle = '#0b0d12'; g.fillRect(0, 0, W, H); const k = Math.min(1092 / w, 492 / h) * W / 1200, dw = Math.round(w * k), dh = Math.round(h * k); g.drawImage(c, Math.round((W - dw) / 2), Math.round((H * 546 / 630 - dh) / 2), dw, dh); } else g.drawImage(c, 0, 0, W, H); return e.toDataURL('image/jpeg', q); };
  const k = Math.min(1600 / Math.max(w, h), 2); const r = [out(Math.round(w * k), Math.round(h * k), .9), out(1200, 630, .9, 1), out(600, 315, .85, 1)]; pl.settle(); d.remove(); return r; }"""
def main(only=None):
    made = json.load(open(S / "art/posts.json")) if (S / "art/posts.json").exists() else {}
    people = {}
    with app.app_context():
        for h in ("owner", "mira", "juno", "theo"):
            p = db.session.query(Person).filter_by(handle=h).first(); people[h] = (p.id, p.public_id, p.session_gen)
    for h, n in WHO.items(): people[h] = person(h, n)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); q = b.new_page(viewport={"width": 900, "height": 900})
        q.route("**/a-picture", lambda r: r.fulfill(body='<!doctype html><link rel="stylesheet" href="/static/skribl/inlineplayer.css"><body>' + "".join(f'<script src="/static/skribl/lib/{n}.js"></script>' for n in ("canvassizes", "photofit", "holdtiming", "audiosession", "replayline", "scrubkeys", "tappause", "seekcache", "grain", "watercolor", "recolorplay", "photoblur", "strokelayers")) + '<script src="/static/skribl/inlineplayer.js"></script>', content_type="text/html"))
        q.goto(BASE + "/a-picture")
        for d in draws():
            if only and d["id"] not in only or d["id"] in made: continue
            w, h = d["payload"]["canvasSize"]["cssWidth"], d["payload"]["canvasSize"]["cssHeight"]
            pg = b.new_page(); pg.route("**/a-bloob", lambda r: r.fulfill(body=bloobpage.PAGE % {"s": "/static/skribl/", "cls": ""}, content_type="text/html")); pg.goto(BASE + "/a-bloob")
            js = bloobpage.MOUNT.replace("o.tall ? { width: 531, height: 944 } : { width: 816, height: 612 }", "({ width: %d, height: %d })" % (w, h)); pg.evaluate(js, {"tall": False, "bloob": {"text": d["text"], "look": d["look"]}, "paper": "#f6f2ea"})
            pg.wait_for_function("() => B.now().rows.length > 0 && !B.now().bare"); pg.wait_for_timeout(200); got = pg.evaluate("() => ({ ...B.get(), as: B.writing() })"); pg.close(); assert got["as"], d["id"]
            pics = q.evaluate(PIC, d["payload"]); p = {**d["payload"], "bloob": {"v": 1, **got, "for": d.get("for", "all")}, "thumbnailLarge": pics[0], "thumbnail": pics[1], "thumbnailSmall": pics[2]}
            code, a = send(people[d["who"]], "/posts", {"payload": p, "art": True, "title": d["title"]}); print(d["id"], code, str(a)[:160], "words", len(json.dumps(got["as"])) // 1024, "KB, drawing", len(json.dumps(d["payload"])) // 1024, "KB", flush=True)
            if a and a.get("ok"): made[d["id"]] = a["post"]; json.dump(made, open(S / "art/posts.json", "w")); open(S / f"art/{d['id']}.jpg", "wb").write(base64.b64decode(pics[0].split(",")[1]))
        b.close()
if __name__ == "__main__": main(set(sys.argv[1:]) or None)
