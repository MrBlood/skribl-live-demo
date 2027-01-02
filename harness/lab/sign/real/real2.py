"""real.py OUT phone|desk key,key shares [drag]: THE REAL ONE, on real posts, in the owner's phone's frame or on a computer."""
import sys
from site_ import *      # noqa: F403
sys.path.insert(0, SKRIBL + "/harness/tools"); import ownphone      # noqa: E402
OUT, HOW, KEYS, AT = sys.argv[1], sys.argv[2], sys.argv[3].split(","), [float(x) for x in sys.argv[4].split(",")]; os.makedirs(OUT, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(); bl = None
    if "bloob" in KEYS: pen = Pen(b); bl = {**drawing(size=TALL, ground="#ff8f73", lines=[]), "bloob": {**pen.write(POEM, {"style": "script"}, size=TALL, ground="#ff8f73"), "for": "all"}}; pen.close()
    put(KEYS, bl)
    for k in KEYS:
        s = See(b, owner, color_scheme="dark" if "dark" in sys.argv else "light", **(ownphone.SCREEN if HOW == "phone" else {"viewport": {"width": 1280, "height": 800}, "device_scale_factor": 1.5})); pg = s.pg
        if HOW == "phone": ownphone.dress(s.ctx); ownphone.frame(pg)
        pg.goto(BASE + "/p/" + POSTS[k]); pg.wait_for_function('() => window.SkriblImmersive && SkriblImmersive.warm'); pg.evaluate('() => SkriblImmersive.warm()'); pg.wait_for_function('() => !!window.SkriblOwnInk'); pg.wait_for_timeout(900); pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b && b.click(); }"); pg.wait_for_timeout(1100)
        for at in AT:
            pg.evaluate("""async (f) => { const el = document.querySelector('.post-page [data-skribl-inline]'), m = el && el._skriblInline, p = m && m.up ? m.up() : m; if (f < 1) { p.pause(); p.seek(p.state().totalMs * f); await new Promise((ok) => setTimeout(ok, 120)); p.pause(); } else { p.setLoop(false); p.seek(p.state().totalMs - 300); p.play(); } }""", at)
            pg.wait_for_timeout(700 if at < 1 else 1700); pg.evaluate("() => { const h = document.querySelector('.watch-full'); h && h.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, pointerType: 'mouse', clientX: 40 + Math.random() * 90, clientY: 300 })); }"); pg.wait_for_timeout(450)
            if "drag" in sys.argv: pg.evaluate("""() => { const L = document.querySelector('.own-line'), r = L.getBoundingClientRect(), ev = (t, f) => L.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: r.left + f * r.width, clientY: r.top + r.height / 2 })); ev('pointerdown', .5); ev('pointermove', .55); ev('pointermove', .6); }"""); pg.wait_for_timeout(600)
            pg.screenshot(path=f"{OUT}/{HOW}_{k}_{round(at * 100)}{'d' if 'drag' in sys.argv else ''}.png"); print(HOW, k, at, pg.evaluate("() => { const w = document.querySelector('.own-ink'), f = document.querySelector('.own-foot'); return [!!w, f && f.className, f && [...f.querySelectorAll('button')].filter((b) => b.getClientRects().length).map((b) => b.getAttribute('aria-label') || b.textContent).join('|'), f && f.querySelector('.own-at').textContent, f && f.querySelector('.own-words').textContent]; }"), flush=True)
        s.close()
    b.close()
print("ERRS", [str(e)[:300] for e in ERRS[:6]])
