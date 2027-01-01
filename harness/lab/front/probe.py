"""A drawing in front turned to its words in the evening, on a dark page, in the iPhone's engine: where round its edge anything light is, and what is there. (Jan 1; its row in verify_bloobfront 4 was red there alone.)"""
import base64, io, json, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / "harness")]
src = (ROOT / "harness" / "verify_bloobfront.py").read_text(); cut = src.index("    @part(1)\n")
os.environ["BLOOBFRONT_ENGINE"] = os.environ.get("ENG", "webkit")
g = {"base64": base64, "__name__": "__main__", "__file__": str(ROOT / "harness" / "verify_bloobfront.py")}
body = '''
    pen = Pen(b); pid, _sid = post("Night on the other side", {**pen.write(POEM, {"style": "skribl"}), "comes": "evening"}); pen.close()
    s = See(b, owner, **PHONE, color_scheme="dark").home(pid); until(s, "E && E.querySelector('img') && E.querySelector('img').complete && T")
    def say(w):
        im = paper(s, ".skribl-name"); W_, H_ = im.size; px = im.load(); where = {"top": {}, "left": {}, "right": {}, "foot": {}}
        for k in range(8):
            where["top"][k] = sum(1 for x in range(W_) if px[x, k] > 150); where["foot"][k] = sum(1 for x in range(W_) if px[x, H_ - 1 - k] > 150); where["left"][k] = sum(1 for y in range(H_) if px[k, y] > 150); where["right"][k] = sum(1 for y in range(H_) if px[W_ - 1 - k, y] > 150)
        print(w, im.size, json.dumps(where), flush=True)
        print("  boxes", json.dumps(ask(s, """() => { const r = (e) => { const c = e.getBoundingClientRect(); return [c.left, c.top, c.width, c.height].map((v) => +v.toFixed(3)); }, c = getComputedStyle(E); return { dpr: devicePixelRatio, E: r(E), border: [c.borderTopWidth, c.borderTopColor, c.borderRightColor, c.borderBottomColor, c.borderLeftColor], ground: c.backgroundColor, inside: [...E.querySelectorAll('*')].filter((e) => { const q = e.getBoundingClientRect(); return q.width > E.clientWidth * .8 && q.height > E.clientHeight * .8 && !e.closest('svg'); }).map((e) => [e.nodeName, String(e.className).slice(0, 50), r(e), getComputedStyle(e).backgroundColor, getComputedStyle(e).visibility, e.hidden, getComputedStyle(e).opacity]) }; }""")), flush=True)
        return im
    say("rest"); s.press("bloob"); s.pg.wait_for_timeout(700); im = say("turned"); s.pg.wait_for_timeout(1500); im = say("turned, later")
    W_, H_ = im.size
    for n, box in (("top left", (0, 0, 60, 60)), ("top right", (W_ - 60, 0, W_, 60)), ("foot right", (W_ - 60, H_ - 60, W_, H_))):
        b_ = io.BytesIO(); im.crop(box).save(b_, "PNG"); print("PICTURE", n, base64.b64encode(b_.getvalue()).decode())
'''
exec(compile(src[:cut] + body, "probe", "exec"), g)
