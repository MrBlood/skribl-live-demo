"""ways.py OUT: full screen of a post whose maker's name brings its words (its ways), of a drawing with words on its back, and of a draw-back."""
import sys
from site_ import *      # noqa: F403
from namesite import post, TALL, WIDE
sys.path.insert(0, SKRIBL + "/harness/tools"); import ownphone      # noqa: E402
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True); WHICH = sys.argv[2]
def full(pg): xy = pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b.scrollIntoView({block:'center'}); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); pg.touchscreen.tap(*xy); pg.wait_for_timeout(1300)
WAKE = "() => { const w = document.querySelector('.own-ink'); w && w.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, pointerType: 'mouse', clientX: 20 + Math.random() * 300, clientY: 200 + Math.random() * 90 })); }"
with sync_playwright() as pw:
    b = pw.chromium.launch(); pen = Pen(b); got = pen.write("Turn left where the moss begins.\nThe door is never locked.", {"style": "script"}, size=TALL, ground="#f6f2ea"); pen.close()
    for k, way in enumerate(WHICH.split(",")):
        more = {} if way in ("none", "back") else {"signed": way}
        t = {**TEN["skull" if way == "night2" else "curly"]}; t.pop("thumbnail", None); pid, _s = post("Signed " + way, bloob={**got, **({"comes": way} if way != "ink" else {})}, more={**t, **rest(t)})
        s = See(b, owner, **ownphone.SCREEN); pg = s.pg; ownphone.dress(s.ctx); ownphone.frame(pg); pg.goto(BASE + "/p/" + pid); pg.wait_for_timeout(1500); print(way, pg.evaluate("() => [!!document.querySelector('[data-skribl-name]'), !!document.querySelector('[data-skribl-two]'), (document.querySelector('[data-skribl-name]') || {}).outerHTML && document.querySelector('[data-skribl-name]').outerHTML.slice(0, 200)]"))
        full(pg); pg.evaluate("() => { const el = document.querySelector('.watch-full [data-skribl-inline]'), P = el._skriblInline; P.setLoop(false); P.seek(P.state().totalMs - 150); P.play(); }"); pg.wait_for_function("() => { const n = document.querySelector('.watch-full [data-skribl-name]'); return !n || !n.classList.contains('is-away'); }"); pg.wait_for_timeout(1900); pg.evaluate(WAKE); pg.wait_for_timeout(500); pg.screenshot(path=f"{OUT}/{way}_0.png")
        n = pg.evaluate("() => { const e = document.querySelector('.watch-full [data-skribl-name], .watch-full [data-skribl-two] button:not([aria-pressed=true]), .watch-full [data-skribl-two] [role=tab][aria-selected=false]'); if (!e) return null; const r = (e.querySelector('svg') || e).getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); print("press", n)
        if n: pg.touchscreen.tap(*n); pg.wait_for_timeout(700); pg.screenshot(path=f"{OUT}/{way}_1.png"); pg.wait_for_timeout(2600); pg.evaluate(WAKE); pg.wait_for_timeout(600); pg.screenshot(path=f"{OUT}/{way}_2.png"); print(pg.evaluate("() => { const f = document.querySelector('.own-foot'); return f && [f.querySelector('.own-at').textContent, f.querySelector('.own-words').textContent, getComputedStyle(f.querySelector('.own-words')).color, getComputedStyle(document.querySelector('.own-ink')).backgroundColor]; }"))
        s.close()
    b.close()
print("ERRS", [str(e)[:200] for e in ERRS[:5]])
