"""The first line's own cost, and what a drawing carries: two servers in turns. python3 probe_blank.py URL_A URL_B [runs]"""
import json, statistics, sys
from playwright.sync_api import sync_playwright
U, N = sys.argv[1:3], int(sys.argv[3]) if len(sys.argv) > 3 else 5
SHAPES = {"phone": dict(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True),
          "desk": dict(viewport={"width": 1440, "height": 900}, device_scale_factor=2)}
JS = """() => { window.__cost = []; const sd = window.beginRecording; }"""
with sync_playwright() as p:
    b = p.chromium.launch()
    out = {}
    for turn in range(N):
        for u in U:
            for shape, kw in SHAPES.items():
                c = b.new_context(**kw); pg = c.new_page(); cdp = c.new_cdp_session(pg)
                pg.goto(u + "/skribl-pad"); pg.wait_for_function("() => window.__skriblBoot && window.__skriblBoot.pad && typeof strokes !== 'undefined'")
                pg.wait_for_timeout(1500)
                pg.evaluate("() => window.SkriblHints && window.SkriblHints.hide && window.SkriblHints.hide()")
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
                r = pg.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
                pg.evaluate("""() => { const el = document.getElementById('canvas'); let t; window.__d = null;
                    window.addEventListener('pointerdown', () => { t = performance.now(); }, true);
                    window.addEventListener('pointerdown', () => { if (window.__d === null) window.__d = performance.now() - t; }); }""")
                at = lambda k: (r[0] + r[2] * (.25 + .5 * k), r[1] + r[3] * .4)
                if shape == "phone":
                    f = lambda t, k: cdp.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if t == "touchEnd" else [{"x": at(k)[0], "y": at(k)[1]}]})
                    f("touchStart", 0)
                    for k in range(1, 20): f("touchMove", k / 20); pg.wait_for_timeout(8)
                    f("touchEnd", 1)
                else:
                    pg.mouse.move(*at(0)); pg.mouse.down()
                    for k in range(1, 20): pg.mouse.move(*at(k / 20)); pg.wait_for_timeout(8)
                    pg.mouse.up()
                pg.wait_for_timeout(300)
                d = pg.evaluate("() => ({ down: Math.round(window.__d * 10) / 10, save: JSON.stringify(serializeAutosave()).length, file: JSON.stringify(serializeSkribl()).length, base: (preRecordSnapshot || '').length, n: strokes.length, t0: strokes[0] && strokes[0].t, px: [canvas.width, canvas.height] })")
                out.setdefault((u, shape), []).append(d); c.close()
    for (u, shape), v in sorted(out.items(), key=lambda x: (x[0][1], x[0][0])):
        m = lambda k: statistics.median(x[k] for x in v)
        print(f"{shape:6} {u}: pressing costs {m('down')} ms (4x slower; {sorted(x['down'] for x in v)}); a save {m('save')} characters, a file or a post {m('file')}, of it the picture {m('base')}; {v[0]['n']} points, canvas {v[0]['px']}")
    b.close()
