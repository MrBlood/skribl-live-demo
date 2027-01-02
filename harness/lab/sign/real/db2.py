"""A draw-back with two hands, and a two-sided paper, on the whole screen."""
import sys
from site_ import *      # noqa: F403
from namesite import post, TALL
sys.path.insert(0, SKRIBL + "/harness/tools"); import ownphone      # noqa: E402
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(); put(["skull"]); pid = POSTS["skull"]; sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]
    base = json.loads(json.dumps(TEN["skull"])); T = base["frames"][0]["strokes"][-1]["t"]; n = len(base["frames"][0]["strokes"]); mine = [{"x": 120 + 90 * math.cos(i / 9), "y": 190 + 60 * math.sin(i / 9), "t": T + 900 + i * 14, "color": "#ffb020", "size": 6, **({"start": True} if not i else {})} for i in range(160)]
    base["frames"][0]["strokes"] += mine; base["frames"][0]["strokeGroups"].append(160)
    for body in ({"draw_back": pid},):
        a = Asks(owner).post("/posts", {"words": "A star for Tom", "payload": {**base, **rest(base)}, **body}); print(body, str(a)[:160])
        if a and a.get("ok") and OWN.connect().execute("select count(*) from social_posts").fetchone()[0] > 1: break
    s = See(b, juno, **ownphone.SCREEN); pg = s.pg; ownphone.dress(s.ctx); ownphone.frame(pg); pg.goto(BASE + "/p/" + a["post"]); pg.wait_for_timeout(1500)
    xy = pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b.scrollIntoView({block:'center'}); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); pg.touchscreen.tap(*xy); pg.wait_for_timeout(1300)
    pg.evaluate("() => { const P = document.querySelector('.own-ink [data-skribl-inline]')._skriblInline; P.pause(); P.seek(P.state().totalMs * .97); }"); pg.wait_for_timeout(500); pg.evaluate("() => document.querySelector('.own-ink').dispatchEvent(new PointerEvent('pointermove', { bubbles: true, pointerType: 'mouse', clientX: 90, clientY: 210 }))"); pg.wait_for_timeout(600); pg.screenshot(path=OUT + "/back.png"); print(pg.evaluate("() => { const f = document.querySelector('.own-foot'); return [f.className, f.querySelector('.own-at').textContent, f.querySelector('.own-words').textContent]; }")); b.close()
print("ERRS", [str(e)[:200] for e in ERRS[:5]])
