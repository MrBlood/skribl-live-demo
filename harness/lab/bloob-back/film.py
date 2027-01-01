"""Drawing back on a Bloob, filmed a frame at a time by the page's own clock.  film.py phone|desk light|dark  -> film/<what>-<th>.mp4 and .png (sixteen of its moments)"""
import json, pathlib, shutil, sys
ROOT = "/home/user/skribl-live-demo"; sys.path[:0] = [ROOT + "/harness/tools", ROOT + "/harness"]
import clockfilm, ownphone
from playwright.sync_api import sync_playwright
from PIL import Image
from art import ANSWER
S = "/tmp/claude-0/s/642407649465/scratchpad"; SITE = S + "/filmsite"; WHAT, TH = sys.argv[1:3]; FPS = 30; DESK = WHAT == "desk"; ids = json.load(open(S + "/back/ids.json"))
MORE = """(() => { if (window !== window.top) return; if (/^\\/p\\//.test(location.pathname)) CLOCK.hold();
  window.DOT = (x, y) => { const d = document.createElement('i'); d.style.cssText = 'position:fixed;z-index:999999;left:' + (x - 24) + 'px;top:' + (y - 24) + 'px;width:48px;height:48px;border-radius:50%;background:rgba(124,92,255,.38);box-shadow:0 0 0 2px rgba(255,255,255,.75);pointer-events:none'; document.documentElement.appendChild(d);
      d.animate([{ transform: 'scale(.5)', opacity: 0 }, { transform: 'none', opacity: 1, offset: .25 }, { transform: 'none', opacity: 1, offset: .6 }, { transform: 'scale(1.25)', opacity: 0 }], { duration: 620, easing: 'ease-out' }).onfinish = () => d.remove(); };
  window.HAND = (x, y) => { let d = document.getElementById('HAND'); if (x == null) return d && d.remove(); if (!d) { d = document.createElement('i'); d.id = 'HAND'; d.style.cssText = 'position:fixed;z-index:999999;width:44px;height:44px;border-radius:50%;background:rgba(124,92,255,.28);box-shadow:0 0 0 2px rgba(255,255,255,.7);pointer-events:none'; document.documentElement.appendChild(d); } d.style.left = (x - 22) + 'px'; d.style.top = (y - 22) + 'px'; };
})()"""
with sync_playwright() as p:
    b = p.chromium.launch()
    pg, base = clockfilm.somebody(b, SITE, "theo", color_scheme=TH, service_workers="block", **(dict(viewport={"width": 1280, "height": 760}, device_scale_factor=1.5) if DESK else clockfilm.PHONE))
    if not DESK: ownphone.dress(pg.context); ownphone.frame(pg)
    pg.add_init_script(MORE); pg.add_init_script("try { localStorage.setItem('skribl_hints', 'off'); } catch (e) {}")
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    to = pathlib.Path(f"{S}/back/film/frames-{WHAT}-{TH}"); shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True); n = [0]; fr = [None]
    def snap(): n[0] += 1; (to / f"{n[0]:04d}.jpg").write_bytes(pg.screenshot(type="jpeg", quality=92, animations="allow"))
    def step(k=1, take=True, ms=1000 / FPS, wait=6):
        for _ in range(k):
            pg.evaluate("(ms) => CLOCK.step(ms)", ms)
            if fr[0]:
                try: fr[0].evaluate("(ms) => CLOCK.step(ms)", ms)
                except Exception: pass
            pg.wait_for_timeout(wait)
            if take: snap()
    def sec(s): step(round(s * FPS))
    def off(): return pg.evaluate("() => { const r = document.querySelector('#composePad iframe').getBoundingClientRect(); return [r.left, r.top]; }")
    def mid(sel, f=None, at=(.5, .5)):
        r = (f or pg).evaluate("([s, x, y]) => { const e = [...document.querySelectorAll(s)].filter(x => x.getClientRects().length)[0], r = e.getBoundingClientRect(); return [r.left + r.width * x, r.top + r.height * y]; }", [sel, *at])
        if f: o = off(); r = [r[0] + o[0], r[1] + o[1]]
        return r
    def tap(at): pg.evaluate("([x, y]) => DOT(x, y)", at); sec(.18); (pg.mouse.click if DESK else pg.touchscreen.tap)(*at)
    pg.goto(base + "/?feed=everyone"); q = f'.post-card[data-post="{ids["hill"]}"]'; pg.wait_for_selector(q); pg.wait_for_timeout(1100)
    if not DESK: ownphone.home_bar(pg)
    pg.evaluate("() => CLOCK.hold()"); step(2, False); sec(1.1); tap(mid(q + " .db-pen"))
    f = pg.wait_for_selector("#composePad iframe", state="attached").content_frame()
    up = 0
    for _ in range(900):      # (the editor on its way, and laid out again as their paper's shape comes: what somebody waits for is not filmed)
        try:
            f = pg.query_selector("#composePad iframe").content_frame()
            up = up + 1 if f.evaluate("() => !!(document.getElementById('canvas') && window.__skriblBoot && window.__skriblBoot.pad && window.SkriblDrawBack && SkriblDrawBack.state())") else 0
        except Exception: up = 0
        if up > 30: break
        step(1, False, ms=10, wait=16)
    f.evaluate("() => CLOCK.hold()"); fr[0] = f; step(16, False); sec(1.3)
    r = f.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); o = off()
    at = lambda x, y: (r[0] + o[0] + x * r[2], r[1] + o[1] + y * r[3])      # noqa: E731
    for P in ANSWER:
        far = sum(((a[0] - c[0]) ** 2 + (a[1] - c[1]) ** 2) ** .5 for a, c in zip(P, P[1:])); k = max(1, round(len(P) / max(4, far * 46)))
        pg.mouse.move(*at(*P[0])); pg.evaluate("([x, y]) => HAND(x, y)", at(*P[0])); pg.mouse.down()
        for i, c in enumerate(P[1:]):
            pg.mouse.move(*at(*c), steps=2); pg.evaluate("([x, y]) => HAND(x, y)", at(*c))
            if i % k == 0: step()
        pg.mouse.up(); pg.evaluate("() => HAND()"); step(3)
    sec(.5); tap(mid("#recordBtn", f)); sec(.1)
    pg.wait_for_timeout(300)
    for _ in range(200):      # (Done hands it back to the sheet)
        if pg.evaluate("() => { const e = document.querySelector('#composeDraft'); return !!e && e.getClientRects().length > 0 && !!e._skriblInline; }"): break
        if f and pg.evaluate("() => !!document.querySelector('#composePad iframe')") and f.evaluate("() => { const b = document.getElementById('postBtn'); return !!b && !b.disabled && !document.body.classList.contains('recording') && b.getClientRects().length > 0; }"): tap(mid("#postBtn", f)); pg.wait_for_timeout(200)
        step(1, True, wait=20)
    fr[0] = None; sec(2.2); tap(mid("[data-compose-post]")); step(5)
    for _ in range(200):
        if "/p/" in pg.url: break
        try: step(1, False, wait=25)
        except Exception: pg.wait_for_timeout(30)
    pg.wait_for_url("**/p/**"); pg.wait_for_load_state("load")
    if not DESK: ownphone.home_bar(pg)
    for _ in range(300):
        if pg.evaluate("() => { const w = document.querySelector('.post-art .skribl-inline'); return !!w && !!w._skriblInline && w._skriblInline.state().state === 'playing'; }"): break
        step(1, False, ms=16, wait=15)
    for _ in range(40):
        sec(.4)
        if pg.evaluate("() => document.querySelector('.post-art .skribl-inline')._skriblInline.state().state !== 'playing'"): break
    sec(1.3); print(WHAT, TH, n[0], "frames", round(n[0] / FPS, 1), "s", pg.url.split("/p/")[1][:11], errs[:3]); b.close()
out = f"{S}/back/film/{WHAT}-{TH}.mp4"; clockfilm.mp4(to, out)
all_ = sorted(to.glob("*.jpg")); few = [Image.open(all_[round(i * (len(all_) - 1) / 15)]) for i in range(16)]; w = 300 if not DESK else 480; few = [i.resize((w, round(i.height * w / i.width))) for i in few]
sh = Image.new("RGB", (8 * w, 2 * few[0].height)); [sh.paste(m, (i % 8 * w, i // 8 * m.height)) for i, m in enumerate(few)]; sh.save(out[:-4] + ".png")
