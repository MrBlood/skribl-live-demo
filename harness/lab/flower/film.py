"""The papers' rainbow on the real Pad, filmed: the papers, Color, a slide while the whole paper turns, Done, and a line drawn on it. Thirty pictures a second, by a clock of its own.  trayfilm.py light|dark"""
import math, pathlib, shutil, sys
R = pathlib.Path(__file__).resolve().parents[3]; sys.path[:0] = [str(R / 'harness/tools'), str(R / 'harness')]
import ownphone
from clockfilm import CLOCK
from playwright.sync_api import sync_playwright
th = sys.argv[1]; HERE = pathlib.Path(__file__).resolve().parent; to = HERE / f'frames/tray-{th}'; shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True)
FINGER = "() => { const d = document.createElement('div'); d.id = 'film-finger'; d.style.cssText = 'position:fixed;z-index:2147483646;pointer-events:none;opacity:0;left:0;top:0;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(150,145,175,.32);box-shadow:inset 0 0 0 1.5px rgba(255,255,255,.55),0 0 0 1px rgba(60,50,110,.35)'; document.documentElement.append(d); }"
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(color_scheme=th, **{**ownphone.SCREEN, 'device_scale_factor': 2}); ownphone.dress(c); c.add_init_script(CLOCK); c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); localStorage.setItem('skribl.hello.v2', '1'); localStorage.setItem('blooby.hello.v1', '1'); } catch (e) {}")
    pg = c.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); ownphone.frame(pg); pg.goto((sys.argv[2] if len(sys.argv) > 2 else 'http://127.0.0.1:5001') + '/skribl-pad'); pg.wait_for_function("() => window.SkriblFlower"); pg.wait_for_timeout(3200); ownphone.home_bar(pg); pg.evaluate(FINGER); pg.evaluate("() => { document.querySelectorAll('.toast').forEach((e) => { e.style.visibility = 'hidden'; }); CLOCK.hold(); }"); n = [0]; pos = [None]; cdp = c.new_cdp_session(pg)
    def hand(k, x=0, y=0): cdp.send('Input.dispatchTouchEvent', {'type': {'s': 'touchStart', 'm': 'touchMove', 'e': 'touchEnd'}[k], 'touchPoints': [] if k == 'e' else [{'x': x, 'y': y, 'id': 1}]})
    def tap(q): x, y = at(q); hand('s', x, y); shot(2); hand('e')
    def shot(k=1):
        for _ in range(k): pg.evaluate("() => CLOCK.step(1000 / 30)"); pg.wait_for_timeout(5); n[0] += 1; (to / f'{n[0]:04d}.jpg').write_bytes(pg.screenshot(type='jpeg', quality=93, animations='allow'))
    def show(x, y, on): pos[0] = (x, y); pg.evaluate("([x, y, o]) => { const d = document.getElementById('film-finger'); d.style.transform = `translate(${x}px, ${y}px)`; d.style.opacity = o; }", [x, y, on])
    def come(x, y, k=9):
        x0, y0 = pos[0] or (x + 60, y - 120)
        for i in range(k): e = (i + 1) / k; e = e * e * (3 - 2 * e); show(x0 + (x - x0) * e, y0 + (y - y0) * e, min(1, (i + 1) / 4) if pos[0] is None else 1); shot()
    at = lambda q: pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", q)
    shot(10); come(*at('#paperBtn')); shot(2); tap('#paperBtn'); shot(14)
    come(*at('.paper-any')); shot(2); tap('.paper-any .fl-door'); shot(26)
    x, y, r = pg.evaluate("() => { const r = document.querySelector('.fl-way').getBoundingClientRect(); return [r.left + r.width / 2, r.bottom, r.width / 2]; }"); p = lambda a, d: (x + math.cos(a) * r * d, y + math.sin(a) * r * d)
    come(*p(2.6, .5)); hand('s', *p(2.6, .5)); shot(8)
    for i in range(62): e = i / 61; e = e * e * (3 - 2 * e); a, d = 2.6 + e * 4.3, .5 + .22 * math.sin(e * math.pi); show(*p(a, d), 1); hand('m', *p(a, d)); shot()
    shot(8); hand('e'); shot(4); A = r + 32; q = lambda a: (x + math.cos(a) * A, y + math.sin(a) * A); come(*q(0), 8); hand('s', *q(0)); shot(2)
    for i in range(26): e = i / 25; e = e * e * (3 - 2 * e); a = (.5 if th == 'dark' else -.36) * e; show(*q(a), 1); hand('m', *q(a)); shot()
    shot(6); hand('e'); come(*at('.fl-done')); shot(2); tap('.fl-done'); shot(16)
    if th == 'dark': pg.evaluate("() => { color = '#ffffff'; }")
    s = pg.evaluate("() => { const r = canvas.getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); W = lambda u: (s[0] + s[2] * (.16 + .68 * u), s[1] + s[3] * (.44 - .14 * math.sin(u * 7.2) * (1 - u * .35)))
    come(*W(0)); hand('s', *W(0))
    for i in range(34): u = (i + 1) / 34; show(*W(u), 1); hand('m', *W(u)); shot()
    hand('e'); [(show(*W(1), max(0, 1 - i / 5)), shot()) for i in range(6)]; shot(16); print(th, n[0], 'pictures', errs); b.close()
