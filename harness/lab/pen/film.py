"""One of the practice posts, filmed by a clock of its own. film.py POST FOLDER [--goes] [--look dot] [--now] [--dark] [--desk] [--start .86] [--secs 11] [--fps 30] [--back] [--clip x,y,w,h] [--whole]
  --goes: it plays, from `start` of its drawing, and nobody touches it. Else its name is touched, 0.6 s in; --back: and touched again once it is all written"""
import argparse, json, pathlib, shutil, sys, io
R = pathlib.Path('/home/user/skribl-live-demo'); sys.path[:0] = [str(R / 'harness/tools')]
import clockfilm, ownphone
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).parent; SITE = H.parent / 'site'
ap = argparse.ArgumentParser(); ap.add_argument('post'); ap.add_argument('to'); ap.add_argument('--goes', action='store_true'); ap.add_argument('--look', default='nib'); ap.add_argument('--now', action='store_true'); ap.add_argument('--dark', action='store_true'); ap.add_argument('--desk', action='store_true')
ap.add_argument('--start', type=float, default=.86); ap.add_argument('--secs', type=float, default=11); ap.add_argument('--fps', type=int, default=30); ap.add_argument('--back', action='store_true'); ap.add_argument('--clip', default=''); ap.add_argument('--sheet', type=int, default=0); ap.add_argument('--again', type=float, default=0); ap.add_argument('--full', action='store_true')
A = ap.parse_args(); posts = {}
for f in H.glob('posted-*.json'): posts.update(json.loads(f.read_text()))
FINGER = """([x, y, k]) => { let f = document.getElementById('finger'); if (!f) { f = document.createElement('div'); f.id = 'finger'; f.style.cssText = 'position:fixed;z-index:2147483647;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;pointer-events:none;box-sizing:border-box;border:2px solid rgba(255,255,255,.9);background:rgba(60,40,140,.28);box-shadow:0 0 0 1px rgba(60,40,140,.35)'; document.documentElement.appendChild(f); }
  f.style.left = x + 'px'; f.style.top = y + 'px'; f.style.opacity = k; f.style.transform = `scale(${1.5 - .5 * k})`; }"""
J = "const n = document.querySelector('.post-page [data-skribl-name]'), E = n.nextElementSibling, L = E._skriblInline;"
with sync_playwright() as pw:
    b = pw.chromium.launch(); kw = dict(viewport={'width': 1504, 'height': 744}, device_scale_factor=1.25) if A.desk else dict(clockfilm.PHONE)
    pg, base = clockfilm.somebody(b, SITE, 'owner', color_scheme='dark' if A.dark else 'light', **kw)
    pg.context.add_init_script("window.SKRIBL_PEN = " + json.dumps({'goes': A.goes, 'look': A.look}) + ";"); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:300]))
    if not A.desk: ownphone.dress(pg.context); ownphone.frame(pg)
    if A.now: pg.route('**/bloob.json*', lambda r: (lambda q: r.fulfill(response=q, json={k: v for k, v in q.json().items() if k != 'comes'}))(r.fetch()))
    pg.goto(base + '/p/' + posts.get(A.post, A.post)); pg.wait_for_function("() => { const n = document.querySelector('.post-page [data-skribl-name]'); return n && n._two && !n.hidden; }"); pg.wait_for_timeout(500)
    if A.goes:
        pg.evaluate("() => { " + J + " return L.load().then(() => L.play()); }"); pg.wait_for_function("() => !!document.querySelector('.post-page [data-skribl-name]')._two.words()", timeout=9000); pg.wait_for_timeout(900)
        pg.evaluate("(f) => { " + J + " L.seek(L.state().totalMs * f); }", A.start); pg.wait_for_timeout(250)
    else:
        pg.evaluate("() => { " + J + " return L.load().then(() => L.seek(1e9)); }"); pg.wait_for_timeout(3600)
        pg.evaluate("() => { document.querySelectorAll('.db-end').forEach((e) => e.remove()); }")
    if A.full: pg.locator(".post-page [aria-label*='ull screen']").first.click(); pg.wait_for_timeout(1200); pg.evaluate("() => document.querySelector('.skribl-post-stage').classList.add('chrome-asleep')"); pg.wait_for_timeout(700)
    pg.evaluate("() => CLOCK.hold()")
    if A.goes: pg.evaluate("() => { " + J + " L.play(); }")
    x, y = pg.evaluate("() => { " + J + " const r = n.querySelector('svg').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }")
    clip = dict(zip(('x', 'y', 'width', 'height'), map(float, A.clip.split(',')))) if A.clip else None
    to = pathlib.Path(A.to); shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True); touch = [.6] if not A.goes else []; done = 0; dt = 1 / A.fps
    def finger(t, at):      # it comes, touches, and goes
        k = min(1, max(0, (t - at + .3) / .22)) * min(1, max(0, (at + .26 - t) / .2)); pg.evaluate(FINGER, [x, y, k])
    for i in range(round(A.secs * A.fps)):
        t = i * dt
        for q in touch: finger(t, q) if abs(t - q) < .5 else None
        for q in list(touch):
            if t >= q and q not in getattr(finger, 'did', []): finger.did = getattr(finger, 'did', []) + [q]; pg.evaluate("() => { " + J + " n.click(); }"); pg.wait_for_timeout(120)
        steps = max(1, round(60 / A.fps))
        for _ in range(steps): pg.evaluate("(ms) => CLOCK.step(ms)", 1000 * dt / steps)
        pg.wait_for_timeout(6)
        if A.back and not A.goes and len(touch) == 1 and t > 2 and pg.evaluate("() => { " + J + " return n._two.side() === 'bloob' && !E.querySelector('.skribl-lift'); }"): touch.append(t + (A.again or 1.6))
        (to / f'{i + 1:04d}.jpg').write_bytes(pg.screenshot(type='jpeg', quality=93, animations='allow', **({'clip': clip} if clip else {})))
    print(A.post, A.to, 'side', pg.evaluate("() => { " + J + " return n._two.side(); }"), 'errors', errs[:3]); b.close()
if A.sheet:
    from PIL import Image, ImageDraw
    fs = sorted(to.glob('*.jpg'))[::A.sheet]; ims = [Image.open(f) for f in fs]; C = 8; w = 1760 // C - 6; h = round(ims[0].height * w / ims[0].width); o = Image.new('RGB', (C * (w + 6), -(-len(ims) // C) * (h + 6)), '#777'); d = ImageDraw.Draw(o)
    for i, im in enumerate(ims): o.paste(im.resize((w, h), Image.LANCZOS), (i % C * (w + 6), i // C * (h + 6))); d.text((i % C * (w + 6) + 4, i // C * (h + 6) + 3), f'{i * A.sheet / A.fps:.2f}', fill='#d00')
    o.save(str(to) + '.png'); print(o.size)
