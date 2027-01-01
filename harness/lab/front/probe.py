"""A long Bloob in front, written and scrolled to its end, in the iPhone's engine: what is on its canvas, and what is painted. (Jan 1; its row in verify_bloobfront 6 was red there alone.)"""
import base64, io, json, os, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(ROOT / "harness")]
src = (ROOT / "harness" / "verify_bloobfront.py").read_text(); cut = src.index("    @part(1)\n")
os.environ["BLOOBFRONT_ENGINE"] = os.environ.get("ENG", "webkit")
head = src[:cut]; i = src.index("    def home(kind, **kw):"); j = src.index("    @part(4)\n"); g = {"base64": base64, "__name__": "__main__", "__file__": str(ROOT / "harness" / "verify_bloobfront.py")}
body = '''
    s = home("long")
    def say(w):
        z = ask(s, """() => { const v = W.querySelector('.skribl-words-view'), c = W.querySelector('canvas'), x = c.getContext('2d'), n = c.height, bands = []; for (let k = 0; k < 20; k++) { const d = x.getImageData(0, Math.floor(n * k / 20), c.width, Math.max(1, Math.floor(n / 20))).data; let m = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 60) m++; bands.push(m); }
          const r = c.getBoundingClientRect(), e = E.getBoundingClientRect(); return { top: v.scrollTop, high: v.scrollHeight, view: v.clientHeight, canvas: [c.width, c.height, Math.round(r.top - e.top), Math.round(r.height)], hidden: c.hidden, state: P.state(), bands, cls: W.className }; }""")
        im = paper(s); print(w, json.dumps(z), "painted", [dark(im, (0, k / 20, 1, (k + 1) / 20)) for k in range(20)], flush=True); return im
    tap(s); until(s, "P && P.state().state === 'playing'"); ask(s, "() => P.seek(1e9)"); until(s, "P.state().state !== 'playing'"); s.pg.wait_for_timeout(300); say("written")
    ask(s, "() => { const v = W.querySelector('.skribl-words-view'); v.scrollTop = v.scrollHeight; }")
    for ms in (60, 200, 600, 1500): s.pg.wait_for_timeout(ms); im = say("scrolled +%d" % ms)
    b_ = io.BytesIO(); im.convert("L").save(b_, "PNG"); print("PICTURE", base64.b64encode(b_.getvalue()).decode())
'''
exec(compile(head + src[i:j] + body, "probe", "exec"), g)
