import sys
from site_ import *      # noqa: F403
sys.path.insert(0, SKRIBL + "/harness/tools"); import ownphone      # noqa: E402
with sync_playwright() as pw:
    b = pw.chromium.launch(); put(["curly"])
    for w in (402, 375, 320):
        s = See(b, owner, **{**PHONE, "viewport": {"width": w, "height": 740}}); pg = s.pg; pg.goto(BASE + "/p/" + POSTS["curly"]); pg.wait_for_timeout(900); pg.evaluate("() => SkriblImmersive.warm()"); pg.wait_for_function("() => !!window.SkriblOwnInk")
        xy = pg.evaluate("() => { const b = document.querySelector('.post-page .skribl-inline-full'); b.scrollIntoView({block:'center'}); const r = b.getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 2]; }"); pg.touchscreen.tap(*xy); pg.wait_for_timeout(1000)
        for made in ("33 sec", "47 min</b><span class=\"rl-m\"> over 3 weeks</span><b>", "14 hr 52 min</b><span class=\"rl-m\"> over 11 months</span><b>"):
            r = pg.evaluate("""async (made) => { const P = document.querySelector('.own-ink [data-skribl-inline]')._skriblInline; P.pause(); const o = [...document.querySelectorAll('.own-on .rl-scrub')].find((e) => e._skScrub && !e.classList.contains('own-line'))._skScrub.o; o.map = () => (ms) => ms * 1700; P.seek(P.state().totalMs * .61); document.querySelector('.own-on .replay-line .rl-drawn').innerHTML = '<span class="rl-m">Drawn in </span><b>' + made + '</b><span class="rl-m"> · </span>'; await new Promise((k) => setTimeout(k, 500)); const q = (s) => document.querySelector('.own-foot ' + s).getBoundingClientRect(), a = q('.own-at'), w = q('.own-words'), m = q('.own-row'), l = q('.own-track'); return [document.querySelector('.own-foot').className, document.querySelector('.own-at').textContent, document.querySelector('.own-words').innerText, Math.round(w.top - a.top), Math.round(w.left - a.right), Math.round(innerWidth - w.right), Math.round(m.top - l.top)]; }""", made)
            print(w, r)
        pg.screenshot(path=f"{Q}long_{w}.png"); s.close()
    b.close()
