"""film.py OUT.png n: the line as it opens from under a finger at .62, a frame at a time as it is really drawn; and how far it goes between two frames."""
import sys, io
from playwright.sync_api import sync_playwright
from PIL import Image
n = sys.argv[2]
with sync_playwright() as p:
    b = p.chromium.launch(args=["--allow-file-access-from-files"]); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True); q = c.new_page(); q.goto(f"file:///tmp/claude-0/s/369627140072/scratchpad/q/page/bench.html?n={n}"); q.wait_for_timeout(400)
    q.evaluate("""() => { S.hold(.62, 0); S.from = .62; window.T = []; const L = document.querySelector('.line'), r = L.getBoundingClientRect(), ev = (t) => L.dispatchEvent(new PointerEvent(t, { bubbles: true, pointerId: 3, pointerType: 'touch', isPrimary: true, clientX: r.left + .62 * r.width, clientY: r.top + 32 })); window.ev = ev; }""")
    got = q.evaluate("""() => new Promise((ok) => { const o = [], cv = document.querySelector('.line canvas'), t0 = document.timeline.currentTime; ev('pointerdown'); let shut = 0; (function f() { const t = document.timeline.currentTime - t0; o.push([Math.round(t), +S.opened.toFixed(3), +getComputedStyle(document.querySelector('.say')).opacity, cv.toDataURL()]); if (t > 620 && !shut) { shut = 1; ev('pointerup'); } if (t < 1400) requestAnimationFrame(f); else ok(o); })(); })""")
    b.close()
import base64
op = [g for g in got if g[0] <= 620]; cl = [g for g in got if g[0] > 620]; print("opening", [(g[0], g[1]) for g in op[:26:2]]); print("closing", [(g[0], g[1]) for g in cl[:40:3]]); print("largest step open", round(max(b[1] - a[1] for a, b in zip(op, op[1:])), 3), "shut", round(max(a[1] - b[1] for a, b in zip(cl, cl[1:])), 3))
pick = lambda a, k: [a[min(len(a) - 1, round(i * (len(a) - 1) / (k - 1)))] for i in range(k)]      # noqa: E731
ims = [Image.open(io.BytesIO(base64.b64decode(g[3].split(",")[1]))).convert("RGBA") for g in pick(op[:20], 7) + pick(cl[:26], 5)]; h = ims[0].height; o = Image.new("RGB", (ims[0].width, (h + 2) * len(ims)), (255, 255, 255))
bg = (23, 19, 31) if n == "3" else (152, 97, 253)
for i, m in enumerate(ims): s = Image.new("RGB", m.size, bg); s.paste(m, (0, 0), m); o.paste(s, (0, i * (h + 2)))
o.save(sys.argv[1]); print(o.size)
