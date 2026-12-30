"""Him at the end of Home, filmed by our own clock: homefilm.py NAME light|dark SECONDS -> frames/NAME/*.jpg"""
import json, pathlib, shutil, sys
from playwright.sync_api import sync_playwright
SP = pathlib.Path('/tmp/claude-0/s/651654901693/scratchpad'); NAME, TH, SECS = sys.argv[1], sys.argv[2], float(sys.argv[3]); FPS = 30
BASE = json.load(open(SP / 'site2/site.json'))['base']; ST = json.load(open(SP / 'site2/STATE.json')); OUT = SP / 'leap/frames' / NAME; shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(color_scheme=TH, viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=2)
    ctx.add_cookies([{k: v for k, v in c.items() if k in ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite')} for c in ST['people']['juno']['cookies']])
    pg = ctx.new_page(); pg.add_init_script(open(SP / 'leap/clock.js').read()); pg.goto(BASE + '/'); pg.wait_for_timeout(900)
    for _ in range(8):
        if pg.locator('.fo-caught').count(): break
        m = pg.locator('[data-feed-next]:not([hidden])')
        if m.count(): m.click()
        pg.wait_for_timeout(700)
    pg.evaluate("() => { const c = document.querySelector('.fo-caught'); window.scrollTo(0, c.getBoundingClientRect().top + scrollY - innerHeight * 1.3); }"); pg.wait_for_timeout(1500)
    pg.evaluate("() => CLOCK.hold()"); Y0, Y1 = pg.evaluate("() => { const c = document.querySelector('.fo-caught'); return [scrollY, c.getBoundingClientRect().top + scrollY - innerHeight * .46]; }"); n = 0
    while n < SECS * FPS:
        q = min(1, n / (1.1 * FPS)); e = 1 - (1 - q) ** 3
        pg.evaluate("([y, ms]) => { window.scrollTo(0, y); CLOCK.step(ms); }", [Y0 + (Y1 - Y0) * e, 1000 / FPS]); pg.wait_for_timeout(12); n += 1
        (OUT / f'{n:04d}.jpg').write_bytes(pg.screenshot(type='jpeg', quality=93, animations='allow'))
    print(NAME, n); b.close()
