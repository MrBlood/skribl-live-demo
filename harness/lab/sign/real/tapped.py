"""tapped.py OUT key:share[:drag] ...: the real one, opened with a real finger, in the owner's phone's frame."""
import sys
from site_ import *      # noqa: F403
sys.path.insert(0, SKRIBL + "/harness/tools"); import ownphone      # noqa: E402
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(); asks = [a.split(":") for a in sys.argv[2:]]; put(list(dict.fromkeys(a[0] for a in asks)))
    for a in asks:
        s = See(b, owner, **ownphone.SCREEN); pg = s.pg; ownphone.dress(s.ctx); ownphone.frame(pg); pg.goto(BASE + "/p/" + POSTS[a[0]]); pg.wait_for_timeout(900); pg.evaluate("() => SkriblImmersive.warm()"); pg.wait_for_function("() => !!window.SkriblOwnInk")
        xy = pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b.scrollIntoView({block:'center'}); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); pg.touchscreen.tap(*xy); pg.wait_for_timeout(1200)
        pg.evaluate("(f) => { const P = document.querySelector('.own-ink [data-skribl-inline]')._skriblInline; P.pause(); P.seek(P.state().totalMs * f); }", float(a[1])); pg.wait_for_timeout(400); pg.evaluate("() => document.querySelector('.own-ink').dispatchEvent(new PointerEvent('pointermove', { bubbles: true, pointerType: 'mouse', clientX: 90, clientY: 210 }))"); pg.wait_for_timeout(500)
        if len(a) > 2: pg.evaluate("(f) => { const L = document.querySelector('.own-line'), r = L.getBoundingClientRect(), ev = (t, x) => L.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 5, pointerType: 'touch', isPrimary: true, clientX: r.left + x * r.width, clientY: r.top + r.height / 2 })); ev('pointerdown', f - .05); ev('pointermove', f); }", float(a[1])); pg.wait_for_timeout(700)
        pg.screenshot(path=f"{OUT}/{a[0]}{'d' if len(a) > 2 else ''}.png"); s.close()
    b.close()
print("ERRS", [str(e)[:160] for e in ERRS[:3]])
