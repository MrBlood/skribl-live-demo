"""Where does this engine draw an <svg> whose box stands at a part of a px, beside a canvas laid over it by each of three rules? The words of an empty paper are the one and the mist they go to is the other."""
import io, itertools, sys
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
HTML = """<body style="margin:0;background:#f6f2ea"><div id="wrap" style="position:absolute;left:%(l)spx;top:%(t)spx"><div id="hint" style="opacity:1;transition:opacity .3s"><span id="title" style="position:relative;display:block;width:147px">
<svg id="v" viewBox="0 0 474 92" style="display:block;width:100%%;height:auto;overflow:visible" fill="none" stroke="#5f5f61" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"><path d="%(d)s"/></svg></span></div></div></body>"""
D = "M20 20L24 60L30 80M60 20L60 80M60 20L95 24L90 48L62 52M130 40L150 80L172 40M200 70L230 30L262 74M300 20L300 82M340 50L380 50L360 22L360 84M420 24L452 24L430 84"
RULES = {"as it stands": "(v, d) => v", "a dot of the screen": "(v, d) => Math.round(v * d) / d", "a whole px": "(v, d) => Math.round(v)", "a whole px, down": "(v, d) => Math.floor(v)"}
DRAW = """([d, rule]) => { const t = document.getElementById('title'), v = document.getElementById('v'), r = t.getBoundingClientRect(), D = devicePixelRatio, M = 26, f = eval(rule), k = r.width / 474, c = document.createElement('canvas'), w = r.width + 2 * M, h = 29 + 2 * M;
  c.width = Math.round(w * D); c.height = Math.round(h * D); c.style.cssText = `position:absolute;width:${w}px;height:${h}px;left:${f(r.left, D) - r.left - M}px;top:${f(r.top, D) - r.top - M}px`; const g = c.getContext('2d'); g.setTransform(D, 0, 0, D, 0, 0);
  g.translate(M, M); g.scale(k, k); g.strokeStyle = '#5f5f61'; g.lineWidth = 9; g.lineCap = g.lineJoin = 'round'; g.stroke(new Path2D(d)); t.appendChild(c); v.style.visibility = 'hidden'; }"""
with sync_playwright() as pw:
    for eng in (sys.argv[1:] or ["webkit"]):
        b = getattr(pw, eng).launch()
        for dpr in (2, 3):
            print("==", eng, "at", dpr, "dots a px: how many dots in a thousand are not the same (48 levels or more)")
            for l, t in ((100, 50), (127.5, 306.671875), (119, 382.859375), (100.25, 50.25), (100.34, 50.5), (100.75, 50.75), (86.5, 165.171875)):
                row = []
                for name, rule in RULES.items():
                    c = b.new_context(viewport={"width": 402, "height": 500}, device_scale_factor=dpr); p = c.new_page(); p.set_content(HTML % {"l": l, "t": t, "d": D}); p.wait_for_timeout(120)
                    a = Image.open(io.BytesIO(p.screenshot())).convert("RGB"); p.evaluate(DRAW, [D, rule]); p.wait_for_timeout(120)
                    z = Image.open(io.BytesIO(p.screenshot())).convert("RGB"); c.close()
                    h = ImageChops.difference(a, z).convert("L").histogram(); row.append(f"{name} {sum(h[48:]) * 1000 / (a.width * a.height):.2f}")
                print(f"   at {l}, {t}: " + " | ".join(row))
        b.close()
