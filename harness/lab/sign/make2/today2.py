"""today2.py phone|desk key,key shares: TODAY'S PLAYER, in the owner's phone's own frame (harness/tools/ownphone.py) or on a computer. now2/"""
import sys
from site_ import *      # noqa: F403
sys.path.insert(0, SKRIBL + "/harness/tools"); import ownphone      # noqa: E402
HOW, KEYS, AT = sys.argv[1], sys.argv[2].split(","), [float(x) for x in sys.argv[3].split(",")]; os.makedirs(Q + "now2", exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(); put(KEYS)
    for k in KEYS:
        s = See(b, owner, color_scheme="light", **(ownphone.SCREEN if HOW == "phone" else {"viewport": {"width": 1280, "height": 800}, "device_scale_factor": 2})); pg = s.pg
        if HOW == "phone": ownphone.dress(s.ctx); ownphone.frame(pg)
        pg.goto(BASE + "/p/" + POSTS[k]); pg.wait_for_timeout(900); pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b && b.click(); }"); pg.wait_for_timeout(1300)
        for at in AT:
            pg.evaluate("""async (f) => { const el = document.querySelector('.post-page [data-skribl-inline]'), m = el && el._skriblInline, p = m && m.up ? m.up() : m; if (f < 1) { p.pause(); p.seek(p.state().totalMs * f); await new Promise((ok) => setTimeout(ok, 120)); p.pause(); } else { p.setLoop(false); p.seek(p.state().totalMs - 300); p.play(); } }""", at)
            pg.wait_for_timeout(900 if at < 1 else 2000); pg.evaluate("() => { const h = document.querySelector('.watch-full'); h && h.dispatchEvent(new PointerEvent('pointermove', { bubbles: true, pointerType: 'mouse', clientX: 40 + Math.random() * 90, clientY: 300 })); }"); pg.wait_for_timeout(480)
            if HOW == "phone": ownphone.home_bar(pg)
            pg.screenshot(path=Q + f"now2/{HOW}_{k}_{round(at * 100)}.png"); print(HOW, k, at, flush=True)
        s.close()
    b.close()
