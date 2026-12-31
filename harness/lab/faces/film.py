"""Juno's own page on the practice Blooby, filmed a frame at a time by a clock of its own, sixty a second: now, and the three ways.
   film.py WAY light|dark [phone|desk] [person]     into frames/<way>_<scheme>_<screen>_<person>"""
import json, pathlib, sys, shutil, io
HERE = pathlib.Path(__file__).resolve().parent; SITE = HERE.parent/'site'; sys.path.insert(0, '/home/user/skribl-live-demo/harness/tools')
import clockfilm, ownphone
from playwright.sync_api import sync_playwright
way, scheme = sys.argv[1:3]; screen = sys.argv[3] if len(sys.argv) > 3 else 'phone'; who = sys.argv[4] if len(sys.argv) > 4 else 'juno'; NAME = {'juno': 'juno', 'pip_test': 'pug', 'theo': 'cat', 'mira': 'snail'}[who]
FPS = 60; SECS = float(sys.argv[5]) if len(sys.argv) > 5 else 9.0; HOLD = json.loads(sys.argv[6]) if len(sys.argv) > 6 else None      # a finger: [down, up] in seconds
LIVE = """([way, name]) => { const f = document.querySelector('.prof-face .skribl-face'), F = FACES[name]; if (name === 'juno') F.gone = Alive.under(F.base, F.over);
  const c = document.createElement('canvas'); c.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;z-index:2;background:#f6f2ea;border-radius:50%;visibility:hidden'; f.append(c);
  let r = 11; Math.random = () => (r = (r * 16807) % 2147483647) / 2147483647;
  const a = window.__a = Alive(c, F, { size: f.offsetWidth, dpr: devicePixelRatio, way }); window.__live = () => { if (way === 'now') return; c.style.visibility = 'visible'; a.live(); }; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg, base = clockfilm.somebody(b, SITE, 'owner', color_scheme=scheme, **(dict(clockfilm.PHONE) if screen == 'phone' else dict(viewport={'width': 1504, 'height': 744}, device_scale_factor=2)))
    ownphone.dress(pg.context) if screen == 'phone' else None
    fid = {}; pg.route('**/api/skribls/*', lambda r: fid.setdefault('held', r) if 'go' not in fid and '?' not in r.request.url else r.continue_())
    pg.goto(base + '/@' + who); pg.wait_for_timeout(1500)
    [pg.evaluate('() => {' + (HERE/'page'/x).read_text() + '}') for x in ('faces.js', 'alive.js')]; pg.evaluate(LIVE, [way, NAME])
    fid['go'] = 1; h = pg.locator('.prof-face').bounding_box(); w = 201 if screen == 'phone' else 402; clip = dict(x=h['x'] + h['width'] / 2 - w / 2, y=h['y'] - 14, width=w, height=212 if screen == 'phone' else 220)
    if screen == 'desk': clip['x'] = h['x'] - 26
    pg.evaluate("() => CLOCK.hold()"); fid['held'].continue_()
    pg.wait_for_function("() => { const f = document.querySelector('.prof-face .skribl-face'); return !!f._skriblPlayer; }", timeout=20000) if False else pg.wait_for_timeout(600)
    to = HERE/'frames'/f'{way}_{scheme}_{screen}_{who}'; shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True); lived = 0
    for n in range(round(SECS * FPS)):
        pg.evaluate("(ms) => CLOCK.step(ms)", 1000 / FPS)
        if not lived and pg.evaluate("() => { const p = document.querySelector('.prof-face .skribl-face')._skriblPlayer; if (!p) return false; const s = p.state(); return s.totalMs > 0 && s.state !== 'playing' && s.elapsedMs >= s.totalMs; }"): lived = n; pg.evaluate("() => __live()")
        if HOLD and lived:
            t = (n - lived) / FPS
            if abs(t - HOLD[0]) < .5 / FPS: pg.evaluate("() => __a.press()")
            if abs(t - HOLD[1]) < .5 / FPS: pg.evaluate("() => __a.release()")
        (to/f'{n + 1:04d}.jpg').write_bytes(pg.screenshot(type='jpeg', quality=94, animations='allow', clip=clip))
    print(way, scheme, screen, who, 'drawn at', lived / FPS, 's', pg.evaluate("() => { const s = document.querySelector('.prof-face .skribl-face')._skriblPlayer; return s ? JSON.stringify(s.state()).slice(0, 300) : 'no player'; }")); b.close()
