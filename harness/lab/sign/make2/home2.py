"""home2.py KEY light|dark: a real post's own page on the owner's phone, its line under it; and where the four corners are."""
import sys
from site_ import *      # noqa: F403
sys.path.insert(0, SKRIBL + "/harness/tools"); import ownphone      # noqa: E402
K, TH = sys.argv[1], sys.argv[2]; os.makedirs(Q + "now2", exist_ok=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(); put([K]); s = See(b, owner, color_scheme=TH, **ownphone.SCREEN); pg = s.pg; ownphone.dress(s.ctx); ownphone.frame(pg); pg.goto(BASE + "/p/" + POSTS[K]); pg.wait_for_timeout(1200)
    pg.evaluate("async () => { const p = document.querySelector('.post-page [data-skribl-inline]')._skriblInline; p.setLoop(false); p.pause(); p.seek(p.state().totalMs * .999); await new Promise((ok) => setTimeout(ok, 200)); p.pause(); }"); pg.wait_for_timeout(700); ownphone.home_bar(pg)
    print(TH, pg.evaluate("() => ['.skribl-inline-full', '.post-page [data-skribl-inline]'].map((q) => { const r = document.querySelector(q).getBoundingClientRect(); return [q, r.left, r.top, r.width, r.height].join(' '); })")); pg.screenshot(path=Q + f"now2/post_{K}_{TH}.png"); s.close(); b.close()
