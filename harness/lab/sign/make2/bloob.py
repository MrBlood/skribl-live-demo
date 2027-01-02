"""The Bloob of the ten: written by the Pad itself, and as the drawing a player plays. bloob.json; and today's player on it."""
from site_ import *      # noqa: F403
with sync_playwright() as pw:
    b = pw.chromium.launch(); pen = Pen(b); got = pen.write(POEM, {"style": "script"}, size=TALL, ground="#ff8f73"); pen.close(); full = {**drawing(size=TALL, ground="#ff8f73", lines=[]), "bloob": {**got, "for": "all"}}; put(["bloob"], full)
    s = See(b, owner, **PHONE); pg = s.pg; pg.goto(BASE + "/p/" + POSTS["bloob"]); pg.wait_for_timeout(1800); pg.screenshot(path=Q + "now/post_phone_bloob.png"); print("watch there", pg.evaluate("() => !!window.SkriblBloobWatch"))
    if not pg.evaluate("() => !!window.SkriblBloobWatch"): pg.add_script_tag(url=BASE + "/static/skribl/lib/bloobwatch.js")
    d = pg.evaluate("(as) => { const B = window.SkriblBloobWatch, L = B.lay(B.front(as), .11); return B.played(L, as.page, { background: { color: '#ff8f73' } }); }", got["as"]); print("played", [len(f["strokes"]) for f in d["frames"]], d.get("canvasSize"), list(d)[:12], str(d["frames"][0]["strokes"][:2])[:300]); json.dump(d, open(Q + "bloob.json", "w"))
    pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b && b.click(); }"); pg.wait_for_timeout(1500)
    print(pg.evaluate("async () => { const el = document.querySelector('.watch-full [data-skribl-inline], .post-page [data-skribl-inline]'), m = el && el._skriblInline, p = m && m.up ? m.up() : m; p.pause(); p.seek(p.state().totalMs * .6); await new Promise((ok) => setTimeout(ok, 200)); p.pause(); return [p.state().totalMs, p.state().state, document.querySelector('.player-bar') && document.querySelector('.player-bar').innerText]; }"))
    pg.wait_for_timeout(1200); pg.evaluate("() => { const h = document.querySelector('.watch-full'); h && h.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, pointerType: 'mouse', clientX: 77, clientY: 300 })); }"); pg.wait_for_timeout(500); pg.screenshot(path=Q + "now/now_phone_bloob_60.png"); s.close(); b.close()
print("ERRS", ERRS[:3])
