"""His leap, filmed a frame at a time by a clock of our own (clock.js). film.py NAME WHO phone|desk light|dark SECONDS [glow]: posts the cat as WHO, and films the post's own page. -> frames/NAME/*.jpg, NAME.mp4"""
import base64, io, json, pathlib, shutil, subprocess, sys, time
from playwright.sync_api import sync_playwright
SP = pathlib.Path('/tmp/claude-0/s/651654901693/scratchpad'); NAME, WHO, WHERE, TH = sys.argv[1:5]; SECS = float(sys.argv[5]); FPS = 60 if '60' in sys.argv[6:] else 30
BASE = json.load(open(SP / 'site2/site.json'))['base']; ST = json.load(open(SP / 'site2/STATE.json'))
OUT = SP / 'leap/frames' / NAME; shutil.rmtree(OUT, ignore_errors=True); OUT.mkdir(parents=True)
size = dict(viewport={'width': 402, 'height': 812}, is_mobile=True, has_touch=True, device_scale_factor=2) if WHERE == 'phone' else dict(viewport={'width': 1504, 'height': 744}, device_scale_factor=1.25)
KEEP = ('name', 'value', 'domain', 'path', 'httpOnly', 'secure', 'sameSite'); CAT, CAT_POST = 'lcKdB6TZEPE', 'WLaUlmJd0GI'
with sync_playwright() as p:
    b = p.chromium.launch(); ctx = b.new_context(color_scheme=TH, **size)
    ctx.add_cookies([{k: v for k, v in c.items() if k in KEEP} for c in ST['people'][WHO]['cookies']])
    pg = ctx.new_page(); pic = SP / 'leap/cat.txt'
    if not pic.exists():      # (what the drawing rests on: itself, finished)
        pg.goto(BASE + '/p/' + CAT_POST); pg.wait_for_timeout(1500)
        pg.evaluate("async () => { const s = document.querySelector('.post-page [data-skribl-inline]')._skriblInline; await s.load(); s.seek(1e9); }"); pg.wait_for_timeout(700)
        pic.write_text(pg.evaluate("() => { const c = document.querySelector('.post-page [data-skribl-inline] canvas'), o = document.createElement('canvas'); o.width = 1600; o.height = 1200; o.getContext('2d').drawImage(c, 0, 0, 1600, 1200); return o.toDataURL('image/png'); }"))
    pg.goto(BASE + '/')
    r = pg.evaluate("""async ([cat, pic]) => { const T = document.querySelector('meta[name="social-csrf"]').content, u = document.querySelector('[data-post-new]').getAttribute('data-post-new');
      const d = await (await fetch('/api/skribls/' + cat)).json(), p = { thumbnail: pic, thumbnailLarge: pic }; for (const k of ['frames', 'canvasSize', 'fps', 'pauseMode', 'playSpeed', 'playbackMode', 'schemaVersion', 'version', 'background']) if (d.skribl[k] !== undefined) p[k] = d.skribl[k];
      const r = await fetch(u, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': T }, body: JSON.stringify({ words: '', payload: p }) }); return [r.status, await r.json()]; }""", [CAT, pic.read_text()])
    if r[0] != 200: raise SystemExit(str(r)[:300])
    held = []; ctx.route('**/blooby-splash-jump.webp*', lambda rt: held.append(rt))
    pg.add_init_script("(() => { const T = window.setTimeout; window.setTimeout = (f, ms, ...r) => T(f, f && f.name === 'end' && ms === 1500 ? 1e9 : ms, ...r); })();\n" + open(SP / 'leap/clock.js').read())
    if 'glow' in sys.argv: pg.add_init_script(open(SP / 'leap/glow.js').read() + "\nObject.defineProperty(window, 'BloobyLight', { configurable: true, get: () => window.BloobyGlow, set: () => {} });")
    pg.goto(BASE + r[1]['go'], wait_until='domcontentloaded'); pg.wait_for_timeout(2200)
    pg.evaluate("() => CLOCK.hold()")
    for rt in held: rt.continue_()
    pg.wait_for_timeout(500); n, t0 = 0, time.time()
    while n < SECS * FPS:
        pg.evaluate("(ms) => CLOCK.step(ms)", 1000 / FPS); n += 1
        (OUT / f'{n:04d}.jpg').write_bytes(pg.screenshot(type='jpeg', quality=93, animations='allow'))
    print(NAME, n, 'frames in', round(time.time() - t0), 's'); b.close()
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', str(OUT / '%04d.jpg'), '-vf', 'pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p', '-c:v', 'libx264', '-crf', '19', '-movflags', '+faststart', str(SP / 'leap' / (NAME + '.mp4'))], check=True)
