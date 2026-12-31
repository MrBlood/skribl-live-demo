"""As each way lands, its fade held at four moments: how many black dots there are in the paper's corners. corners.py POST way [way...]"""
import io, json, pathlib, sys
R = pathlib.Path('/home/user/skribl-live-demo'); sys.path[:0] = [str(R / 'harness/tools')]
import clockfilm, ownphone
from PIL import Image
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).parent; posts = {}
for f in H.glob('posted-*.json'): posts.update(json.loads(f.read_text()))
J = "const n = document.querySelector('.post-page [data-skribl-name]'), E = n.nextElementSibling, L = E._skriblInline;"
with sync_playwright() as pw:
    b = pw.chromium.launch()
    for where, kw in (('phone', clockfilm.PHONE),) if '--phone' in sys.argv else (('phone', clockfilm.PHONE), ('desk', dict(viewport={'width': 1504, 'height': 744}, device_scale_factor=1.25))):
        for way in [a for a in sys.argv[2:] if a[0] != '-']:
            pg, base = clockfilm.somebody(b, H.parent / 'site', 'owner', **kw); pg.context.add_init_script((R / 'harness/namesite.py').read_text().split('HELD = """')[1].split('"""')[0])
            pg.route('**/bloob.json*', lambda r: (lambda q: r.fulfill(response=q, json={**{k: v for k, v in q.json().items() if k != 'comes'}, **({'comes': way} if way != 'ink' else {})}))(r.fetch()))
            pg.goto(base + '/p/' + posts[sys.argv[1]]); pg.wait_for_function("() => { const n = document.querySelector('.post-page [data-skribl-name]'); return n && n._two && !n.hidden; }"); pg.evaluate("() => { " + J + " return L.load().then(() => L.seek(1e9)); }"); pg.wait_for_timeout(3300)
            pg.evaluate("() => { HOLD = true; " + J + " n.click(); }"); pg.wait_for_function("() => !!document.querySelector('.skribl-lift')", polling=40)
            r = pg.evaluate("() => { " + J + " const r = E.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); out = []
            def corners():
                im = Image.open(io.BytesIO(pg.screenshot(clip={'x': r[0], 'y': r[1], 'width': r[2], 'height': r[3]}))).convert('RGB'); w, h = im.size; k = max(6, round(w * .035)); n = 0
                for x0, y0 in ((0, 0), (w - k, 0), (0, h - k), (w - k, h - k)): n += sum(1 for x in range(x0, x0 + k) for y in range(y0, y0 + k) if max(im.getpixel((x, y))) < 40)
                return n
            mid = []
            for s in range(4): pg.evaluate("() => { for (let i = 0; i < 40; i++) frame(16); }"); pg.wait_for_timeout(40); mid.append(corners())
            pg.evaluate("() => { " + J + " for (let i = 0; i < 900 && n._two.side() !== 'bloob'; i++) frame(16); const st = E.querySelector('.skribl-lift'); if (st) st.getAnimations().forEach((a) => a.pause()); }")
            for t in (0, 30, 70, 100, 130): pg.evaluate("(t) => { const st = document.querySelector('.skribl-lift'); if (st) st.getAnimations().forEach((a) => { a.currentTime = t; }); }", t); pg.wait_for_timeout(60); out.append(corners())
            print(where, way, 'on the way', mid, 'landing', out, 'fading' if pg.evaluate("() => !!document.querySelector('.skribl-lift')") else 'gone'); pg.context.close()
    b.close()
