"""Posting a Bloob, filmed a frame at a time by the page's own clock.  film.py alone|front|desk light|dark   -> film/<what>-<th>.mp4 and .png (eight of its moments)"""
import json, pathlib, shutil, sys, math, os
ROOT = os.environ.get("TREE", "/home/user/skribl-live-demo")
sys.path[:0] = [ROOT + "/harness/tools", ROOT + "/harness"]
import clockfilm, ownphone
from playwright.sync_api import sync_playwright
from PIL import Image
S = "/tmp/claude-0/s/008126436390/scratchpad"; SITE = os.environ.get("SITE", S + "/filmsite"); WHAT, TH = sys.argv[1:3]; FPS = 30; DESK = WHAT == "desk"; DARK = TH == "dark"
TEXT = "The hill remembers\neveryone who sat on it\nand watched the moon."
MORE = """(() => { if (window !== window.top) return; if (/^\\/p\\//.test(location.pathname)) CLOCK.hold();
  const v = window.visualViewport, h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; window.KB = 0; Object.defineProperty(v, 'height', { get: () => h.call(v) - window.KB });
  window.keysUp = (n) => { window.KB = n; v.dispatchEvent(new Event('resize')); };
  const rows = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'], dark = %s, kb = () => { const k = document.createElement('div'); k.id = 'KEYS'; const bg = dark ? '#1f1f24' : '#d6d7de', key = dark ? '#5a5a62' : '#fff', alt = dark ? '#3a3a42' : '#b6b9c4', ink = dark ? '#fff' : '#111';
      k.style.cssText = 'position:fixed;left:0;right:0;bottom:0;height:403px;z-index:99999;background:' + bg + ';transform:translateY(100%%);transition:transform .36s cubic-bezier(.2,.85,.25,1);font:400 23px/42px system-ui;color:' + ink + ';text-align:center;border-radius:22px 22px 0 0';
      const K = (t, w, c) => '<span style="flex:' + (w || 1) + ';margin:0 3px;height:43px;border-radius:8px;background:' + (c || key) + '">' + t + '</span>', R = (s, p) => '<div style="display:flex;padding:0 ' + (p || 3) + 'px;margin-bottom:11px">' + s + '</div>';
      k.innerHTML = '<div style="height:67px"></div>' + R([...rows[0]].map(x => K(x)).join('')) + R([...rows[1]].map(x => K(x)).join(''), 22) + R(K('\\u21e7', 1.3, alt) + [...rows[2]].map(x => K(x)).join('') + K('\\u232b', 1.3, alt)) + R(K('123', 2.4, alt) + K('', 5) + K('return', 2.4, alt)); k.querySelectorAll('div:last-child span').forEach(e => { e.style.fontSize = '16px'; }); document.body.appendChild(k); return k; };
  window.keyboard = (on, now) => { const k = document.getElementById('KEYS') || kb(); if (now) k.style.transition = 'none'; void k.offsetHeight; k.style.transform = on ? 'none' : 'translateY(100%%)'; void k.offsetHeight; k.style.transition = 'transform .36s cubic-bezier(.2,.85,.25,1)'; keysUp(on ? 403 : 0); };
  window.DOT = (x, y) => { const d = document.createElement('i'); d.style.cssText = 'position:fixed;z-index:999999;left:' + (x - 24) + 'px;top:' + (y - 24) + 'px;width:48px;height:48px;border-radius:50%%;background:rgba(124,92,255,.38);box-shadow:0 0 0 2px rgba(255,255,255,.75);pointer-events:none'; document.documentElement.appendChild(d);
      d.animate([{ transform: 'scale(.5)', opacity: 0 }, { transform: 'none', opacity: 1, offset: .25 }, { transform: 'none', opacity: 1, offset: .6 }, { transform: 'scale(1.25)', opacity: 0 }], { duration: 620, easing: 'ease-out' }).onfinish = () => d.remove(); };
  window.HAND = (x, y) => { let d = document.getElementById('HAND'); if (x == null) return d && d.remove(); if (!d) { d = document.createElement('i'); d.id = 'HAND'; d.style.cssText = 'position:fixed;z-index:999999;width:44px;height:44px;border-radius:50%%;background:rgba(124,92,255,.28);box-shadow:0 0 0 2px rgba(255,255,255,.7);pointer-events:none'; document.documentElement.appendChild(d); } d.style.left = (x - 22) + 'px'; d.style.top = (y - 22) + 'px'; };
})()""" % ("true" if DARK else "false")
with sync_playwright() as p:
    b = p.chromium.launch(); who = {"alone": "mira", "front": "juno", "desk": "theo"}[WHAT]
    pg, base = clockfilm.somebody(b, SITE, who, color_scheme=TH, service_workers="block", **(dict(viewport={"width": 1280, "height": 760}, device_scale_factor=1.5) if DESK else clockfilm.PHONE))
    if not DESK: ownphone.dress(pg.context); ownphone.frame(pg)
    pg.add_init_script(MORE); pg.add_init_script("try { localStorage.setItem('skribl_hints', 'off'); } catch (e) {}")
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    to = pathlib.Path(f"{S}/film/frames-{WHAT}-{TH}"); shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True); n = [0]; fr = [None]
    def snap(): n[0] += 1; (to / f"{n[0]:04d}.jpg").write_bytes(pg.screenshot(type="jpeg", quality=92, animations="allow"))
    def step(k=1, take=True, ms=1000 / FPS, wait=7):
        for _ in range(k):
            pg.evaluate("(ms) => CLOCK.step(ms)", ms)
            if fr[0]:
                try: fr[0].evaluate("(ms) => CLOCK.step(ms)", ms)
                except Exception: pass
            pg.wait_for_timeout(wait)
            if take: snap()
    def sec(s): step(round(s * FPS))
    def off():
        o = pg.evaluate("() => { const r = document.querySelector('#composePad iframe').getBoundingClientRect(); return [r.left, r.top]; }"); return o
    def mid(sel, f=None, at=(.5, .5)):
        r = (f or pg).evaluate("([s, x, y]) => { const e = [...document.querySelectorAll(s)].filter(x => x.getClientRects().length)[0], r = e.getBoundingClientRect(); return [r.left + r.width * x, r.top + r.height * y]; }", [sel, *at])
        if f: o = off(); r = [r[0] + o[0], r[1] + o[1]]
        return r
    def tap(at): pg.evaluate("([x, y]) => DOT(x, y)", at); sec(.18); (pg.mouse.click if DESK else pg.touchscreen.tap)(*at)
    pg.goto(base + "/"); pg.wait_for_timeout(700)
    pg.evaluate("() => [...document.querySelectorAll('[data-make]')].find(e => e.getClientRects().length).click()"); pg.wait_for_timeout(600)
    pg.evaluate("() => [...document.querySelectorAll('[data-compose-open=bloob]')].find(e => e.getClientRects().length).click()")
    f = pg.wait_for_selector("#composePad iframe", state="attached").content_frame(); f.wait_for_function("() => window.SkriblSides && window.__skriblBoot && window.__skriblBoot.pad"); pg.wait_for_timeout(900); fr[0] = f
    last = TEXT[:-9] if not DESK else TEXT
    f.evaluate("() => document.querySelector('.bl-field').focus()"); pg.keyboard.type(last, delay=4)
    if not DESK: pg.evaluate("() => keyboard(true, true)"); ownphone.home_bar(pg)
    pg.wait_for_timeout(900); pg.evaluate("() => CLOCK.hold()"); f.evaluate("() => CLOCK.hold()"); step(3, False)
    sec(.5)
    for ch in TEXT[len(last):]: pg.keyboard.type(ch); step(3)
    sec(.6)
    at = lambda x, y: (r[0] + o[0] + x * r[2], r[1] + o[1] + y * r[3])      # noqa: E731
    if WHAT != "alone":
        if not DESK: pg.evaluate("() => keyboard(false)")
        f.evaluate("() => document.activeElement.blur()"); tap(mid("#sidePill [data-side=skribl]", f)); sec(1.1)
        r = f.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); o = off()
        def stroke(P, k=1):
            pg.mouse.move(*at(*P[0])); pg.evaluate("([x, y]) => HAND(x, y)", at(*P[0])); pg.mouse.down()
            for i, q in enumerate(P[1:]):
                pg.mouse.move(*at(*q), steps=3); pg.evaluate("([x, y]) => HAND(x, y)", at(*q))
                if i % k == 0: step()
            pg.mouse.up(); pg.evaluate("() => HAND()"); step(3)
        ease = lambda t: t * t * (3 - 2 * t)      # noqa: E731
        stroke([(.05 + .9 * ease(i / 44), .8 - .2 * math.sin(ease(i / 44) * math.pi) ** 1.4 - .012 * math.sin(i / 3.1)) for i in range(45)], 2)
        stroke([(.79 + .075 * math.cos(-1.9 + a / 30 * 6.6) * (r[3] / r[2]) * 1.15, .25 + .075 * 1.15 * math.sin(-1.9 + a / 30 * 6.6)) for a in range(31)], 2)
        stroke([(.33, .625), (.334, .585), (.345, .56), (.352, .59), (.354, .625)])
        sec(.25); f.evaluate("() => { const d = document.getElementById('recordBtn'); if (d && document.body.classList.contains('recording')) d.click(); }"); sec(.5)
    else:
        pg.evaluate("() => keyboard(false)"); f.evaluate("() => document.activeElement.blur()"); sec(.45)
    tap(mid("#postBtn", f)); pg.wait_for_timeout(250); step(4, False); pg.wait_for_timeout(200)
    sec(1.9 if WHAT == "alone" else 1.7)
    if WHAT != "alone":
        tap(mid("#postOver", f, (.5, .3))); sec(1.5); tap(mid("#postOver", f, (.5, .3))); sec(1.5)
    tap(mid("#postTitleInput", f)); f.evaluate("() => document.getElementById('postTitleInput').focus()")
    for ch in "The hill": pg.keyboard.type(ch); step(2)
    f.evaluate("() => document.activeElement.blur()"); sec(.5)
    tap(mid("#postSubmitBtn", f)); step(6)
    for _ in range(200):      # (the post on its way, and its page: the film waits, as nobody's own time does here)
        if "/p/" in pg.url: break
        try: step(1, False, wait=25)
        except Exception: pg.wait_for_timeout(30)
    fr[0] = None; pg.wait_for_url("**/p/**"); pg.wait_for_load_state("load"); pid = pg.url.split("/p/")[1].split("?")[0].split("#")[0]
    if not DESK: ownphone.home_bar(pg)
    for _ in range(300):
        if pg.evaluate("() => { const w = document.querySelector('.post-art .is-words'); return !!w && !!w._skriblInline && w._skriblInline.state().state === 'playing'; }"): break
        step(1, False, ms=16, wait=15)
    sec(3.2 if WHAT == "alone" else 2.2)
    # ...and then Home, where it is at rest; and a tap.
    pg.goto(base + "/"); q = f'.post-card[data-post="{pid}"]'; pg.wait_for_selector(q); pg.wait_for_timeout(1100)
    if not DESK: ownphone.home_bar(pg)
    pg.evaluate("() => CLOCK.hold()"); step(2, False); sec(1.6)
    tap(mid(q + " .skribl-inline-play"))
    for _ in range(200):
        if pg.evaluate("(q) => { const w = document.querySelector(q + ' .is-words'); return !!w && !!w._skriblInline && w._skriblInline.state().state === 'playing'; }", q): break
        step(1, False, ms=8, wait=15)
    if WHAT == "alone": sec(6)
    else:
        sec(3); pg.evaluate("(q) => { const P = document.querySelector(q + ' .is-words')._skriblInline; P.seek(P.state().totalMs - 1900); P.play(); }", q); pg.wait_for_timeout(60); sec(3.6)
        tap(mid(q + " [data-skribl-name]")); pg.wait_for_timeout(250); sec(4)
    print(WHAT, TH, n[0], "frames", round(n[0] / FPS, 1), "s", errs[:3]); b.close()
out = f"{S}/film/{WHAT}-{TH}.mp4"; clockfilm.mp4(to, out)
all_ = sorted(to.glob("*.jpg")); few = [Image.open(all_[round(i * (len(all_) - 1) / 15)]) for i in range(16)]; w = 300 if not DESK else 480; few = [i.resize((w, round(i.height * w / i.width))) for i in few]
sh = Image.new("RGB", (8 * w, 2 * few[0].height)); [sh.paste(m, (i % 8 * w, i // 8 * m.height)) for i, m in enumerate(few)]; sh.save(out[:-4] + ".png")
