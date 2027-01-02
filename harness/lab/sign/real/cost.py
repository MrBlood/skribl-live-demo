import sys
from site_ import *      # noqa: F403
with sync_playwright() as pw:
    b = pw.chromium.launch(); names = ["curly", "sun", "bounce", "sea"]; put(names); s = See(b, owner, **PHONE); pg = s.pg
    for name in names:
        pg.goto(BASE + "/p/" + POSTS[name]); pg.wait_for_timeout(1300)
        xy = pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b.scrollIntoView({block:'center'}); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); pg.touchscreen.tap(*xy); pg.wait_for_timeout(1300)
        pg.evaluate("() => { const P = document.querySelector('.own-ink [data-skribl-inline]')._skriblInline; P.pause(); P.seek(P.state().totalMs * .6); }"); pg.wait_for_timeout(500)
        cdp = s.ctx.new_cdp_session(pg); cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
        print(name, pg.evaluate("""async () => { const L = document.querySelector('.own-line'), r = L.getBoundingClientRect(); const seen = []; const po = new PerformanceObserver((l) => l.getEntries().forEach((e) => seen.push(Math.round(e.duration)))); try { po.observe({ type: 'long-animation-frame', buffered: false }); } catch (e) {}
          const FIN = (t, f) => L.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 7, isPrimary: true, pointerType: 'touch', clientX: r.left + r.width * f, clientY: r.top + r.height / 2, button: t === 'pointerdown' ? 0 : -1, buttons: 1 }));
          const t = []; FIN('pointerdown', .3); for (let i = 0; i < 12; i++) { const a = performance.now(); await new Promise(requestAnimationFrame); t.push(Math.round(performance.now() - a)); } FIN('pointerup', .3); await new Promise((k) => setTimeout(k, 300)); return [t, seen, document.querySelector('.own-ink [data-skribl-inline]')._skriblInline.state().totalMs]; }"""))
    b.close()
