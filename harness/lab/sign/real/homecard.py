import sys
from site_ import *      # noqa: F403
with sync_playwright() as pw:
    b = pw.chromium.launch(); put(["skull", "sea"]); s = See(b, owner, **PHONE); pg = s.pg; pg.goto(BASE + "/"); pg.wait_for_timeout(2500)
    q = f'article.post-card[data-post="{POSTS["sea"]}"]'; pg.evaluate("(q) => document.querySelector(q + ' [data-skribl-inline]').scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(300); pg.click(q + " [data-skribl-inline]"); pg.wait_for_timeout(700)
    pg.evaluate("(q) => { const P = document.querySelector(q + ' [data-skribl-inline]')._skriblInline; P.seek(P.state().totalMs - 200); P.play(); }", q); pg.wait_for_selector(q + " .db-end.is-up", timeout=9000); pg.wait_for_timeout(400)
    pg.evaluate("(q) => document.querySelector(q + ' .skribl-inline-full').scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(300); pg.click(q + " .skribl-inline-full"); pg.wait_for_timeout(1300)
    print(json.dumps(pg.evaluate("""(q) => { const e = document.querySelector(q + ' .db-end'), out = []; const r = e.querySelector('.db-go').getBoundingClientRect(); for (let p = e; p && p !== document.documentElement; p = p.parentElement) { const c = getComputedStyle(p), b = p.getBoundingClientRect(); out.push([p.className.toString().slice(0, 60), c.position, c.transform, c.filter, c.contain, c.containerType, c.willChange, c.contentVisibility, c.backdropFilter, c.perspective, c.translate, [b.left, b.top, b.width, b.height].map(Math.round).join()].join(' | ')); } return [[r.left, r.top, r.right, r.bottom].map(Math.round), getComputedStyle(e).inset, e.getAttribute('style'), ...out]; }""", q), indent=0))
    pg.screenshot(path="/tmp/claude-0/s/369627140072/scratchpad/q/homecard.png"); b.close()
