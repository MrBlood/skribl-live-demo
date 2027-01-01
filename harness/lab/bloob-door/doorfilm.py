# The third door, filmed a frame at a time by the page's own clock: doorfilm.py light|dark  -> film/door-TH.mp4
import json, pathlib, shutil, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness/tools", "/home/user/skribl-live-demo/harness"]
import clockfilm, ownphone
from playwright.sync_api import sync_playwright
S = "/tmp/claude-0/s/423820022039/scratchpad"; TH = sys.argv[1]; FPS = 30; TEXT = "The hill remembers\neveryone who sat on it."
# ...in the frame too, held from its first moment; a keyboard stood in, as an iPhone has it (the page's visual viewport is shorter); and where a finger comes down.
MORE = """(() => { if (window !== window.top) { CLOCK.hold(); return; }
  const v = window.visualViewport, h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; window.KB = 0; Object.defineProperty(v, 'height', { get: () => h.call(v) - window.KB });
  window.keysUp = (n) => { window.KB = n; v.dispatchEvent(new Event('resize')); };
  const rows = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'], dark = %s, kb = () => { const k = document.createElement('div'); k.id = 'KEYS'; const bg = dark ? '#1f1f24' : '#d6d7de', key = dark ? '#5a5a62' : '#fff', alt = dark ? '#3a3a42' : '#b6b9c4', ink = dark ? '#fff' : '#111';
      k.style.cssText = 'position:fixed;left:0;right:0;bottom:0;height:403px;z-index:99999;background:' + bg + ';transform:translateY(100%%);transition:transform .36s cubic-bezier(.2,.85,.25,1);font:400 23px/42px system-ui;color:' + ink + ';text-align:center;border-radius:22px 22px 0 0';
      const K = (t, w, c) => '<span style="flex:' + (w || 1) + ';margin:0 3px;height:43px;border-radius:8px;background:' + (c || key) + '">' + t + '</span>', R = (s, p) => '<div style="display:flex;padding:0 ' + (p || 3) + 'px;margin-bottom:11px">' + s + '</div>';
      k.innerHTML = '<div style="height:67px"></div>' + R([...rows[0]].map(x => K(x)).join('')) + R([...rows[1]].map(x => K(x)).join(''), 22) + R(K('⇧', 1.3, alt) + [...rows[2]].map(x => K(x)).join('') + K('⌫', 1.3, alt)) + R(K('123', 2.4, alt).replace('<span', '<span class=s') + K('', 5) + K('return', 2.4, alt)); k.querySelectorAll('div:last-child span').forEach(e => { e.style.fontSize = '16px'; }); document.body.appendChild(k); return k; };
  window.keyboard = (on) => { const k = document.getElementById('KEYS') || kb(); void k.offsetHeight; k.style.transform = on ? 'none' : 'translateY(100%%)'; keysUp(on ? 403 : 0); };
  window.DOT = (x, y) => { const d = document.createElement('i'); d.style.cssText = 'position:fixed;z-index:999999;left:' + (x - 24) + 'px;top:' + (y - 24) + 'px;width:48px;height:48px;border-radius:50%%;background:rgba(124,92,255,.38);box-shadow:0 0 0 2px rgba(255,255,255,.75);pointer-events:none'; document.body.appendChild(d);
      d.animate([{ transform: 'scale(.5)', opacity: 0 }, { transform: 'none', opacity: 1, offset: .25 }, { transform: 'none', opacity: 1, offset: .6 }, { transform: 'scale(1.25)', opacity: 0 }], { duration: 620, easing: 'ease-out' }).onfinish = () => d.remove(); };
})()""" % ("true" if TH == "dark" else "false")
with sync_playwright() as p:
    b = p.chromium.launch(); pg, base = clockfilm.somebody(b, S + "/site", "mira", color_scheme=TH, service_workers="block", **clockfilm.PHONE)
    ownphone.dress(pg.context); pg.add_init_script(MORE); pg.add_init_script("try { localStorage.setItem('skribl_hints', 'off'); } catch (e) {}"); ownphone.frame(pg)
    errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto(base + "/"); pg.wait_for_timeout(1800); ownphone.home_bar(pg); to = pathlib.Path(S + "/film/frames-" + TH); shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True)
    pg.evaluate("() => CLOCK.hold()"); n = [0]; fr = [None]
    def snap():
        n[0] += 1; (to / f"{n[0]:04d}.jpg").write_bytes(pg.screenshot(type="jpeg", quality=93, animations="allow"))
    def step(k=1, take=True):
        for _ in range(k):
            pg.evaluate("(ms) => CLOCK.step(ms)", 1000 / FPS)
            if fr[0]:
                try: fr[0].evaluate("(ms) => CLOCK.step(ms)", 1000 / FPS)
                except Exception: pass
            pg.wait_for_timeout(6)
            if take: snap()
    def sec(s): step(round(s * FPS))
    def mid(sel, f=None):
        r = (f or pg).evaluate("(s) => { const e = [...document.querySelectorAll(s)].filter(x => x.getClientRects().length)[0], r = e.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }", sel)
        if f: o = pg.evaluate("() => { const r = document.querySelector('#composePad iframe').getBoundingClientRect(); return [r.left, r.top]; }"); r = [r[0] + o[0], r[1] + o[1]]
        return r
    def tap(at): pg.evaluate("([x, y]) => DOT(x, y)", at); sec(.18); pg.touchscreen.tap(*at)
    sec(.5); tap(mid("[data-make]")); sec(1.5)
    tap(mid("[data-compose-open=bloob]"))
    for _ in range(400):      # (its page on its way: the film waits, as nobody's own time does here)
        f = next((x for x in pg.frames if "side=bloob" in x.url), None)
        if f:
            try:
                fr[0] = f
                if f.evaluate("() => document.readyState !== 'loading' && !!window.SkriblSides && !!(window.__skriblBoot && window.__skriblBoot.pad)"): break
                f.evaluate("() => CLOCK.step(5)")
            except Exception: pass
        pg.wait_for_timeout(25)
    sec(5.3)
    at = mid("#bloobPaper", fr[0]); tap([at[0], at[1] + 10]); pg.evaluate("() => keyboard(true)"); sec(.8)
    for ch in TEXT:
        pg.keyboard.type(ch) if ch != "\n" else pg.keyboard.press("Enter")
        step(2 if ch != "\n" else 5)
    sec(.9); tap(mid("#playBtn", fr[0])); pg.evaluate("() => keyboard(false)"); ms = fr[0].evaluate("() => SkriblSides.words.length()"); print("writes for", ms, flush=True); sec(min(12, ms / 1000 + 1.3))
    print(TH, n[0], "frames", errs[:3]); b.close()
clockfilm.mp4(to, f"{S}/film/door-{TH}.mp4")
