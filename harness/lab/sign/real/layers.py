import sys
from site_ import *      # noqa: F403
from namesite import post, TALL
with sync_playwright() as pw:
    b = pw.chromium.launch(); pen = Pen(b); got = pen.write("Turn left where the moss begins.", {"style": "script"}, size=TALL, ground="#f6f2ea"); pen.close(); way = sys.argv[1]
    t = {**TEN["curly"]}; pid, _s = post("S " + way, bloob={**got, **({"comes": way} if way != "ink" else {})}, more={**t, **rest(t)}); s = See(b, owner, **PHONE); pg = s.pg; pg.goto(BASE + "/p/" + pid); pg.wait_for_timeout(1500)
    xy = pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b.scrollIntoView({block:'center'}); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); pg.touchscreen.tap(*xy); pg.wait_for_timeout(1200)
    pg.evaluate("() => { const P = document.querySelector('.watch-full [data-skribl-inline]')._skriblInline; P.seek(P.state().totalMs - 150); P.play(); }"); pg.wait_for_function("() => !document.querySelector('.watch-full [data-skribl-name]').classList.contains('is-away')"); pg.wait_for_timeout(1600)
    L = "() => { const w = document.querySelector('.watch-full'), out = []; for (const e of [w, ...w.querySelectorAll('*')]) { if (e.closest('.own-foot, .player-bar, .fb-who, .full-exit, .db-end, [data-skribl-name]') || !e.getClientRects().length) continue; const c = getComputedStyle(e), r = e.getBoundingClientRect(); if (e.tagName === 'CANVAS' || e.tagName === 'IMG' || c.backgroundImage !== 'none' || !/rgba\\(0, 0, 0, 0\\)/.test(c.backgroundColor)) out.push([e.tagName, e.className.toString().slice(0, 50), [r.left, r.top, r.width, r.height].map(Math.round).join(), e.width || '', c.zIndex, c.opacity, c.objectFit, c.backgroundColor, c.backgroundImage.slice(0, 90), c.mixBlendMode].join(' | ')); } return out; }"
    print("BEFORE"); print("\n".join(pg.evaluate(L))); n = pg.evaluate("() => { const r = document.querySelector('.watch-full [data-skribl-name] svg').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); pg.touchscreen.tap(*n)
    for ms in (500, 900, 2600): pg.wait_for_timeout(ms); print("AFTER", ms, pg.evaluate("() => !!document.querySelector('.is-way')")); print("\n".join(pg.evaluate(L)) if ms != 900 else "")
    b.close()
