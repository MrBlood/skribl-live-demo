"""The page's still pictures. rest.py make | shots | now"""
import os, sys, json
S = "/tmp/claude-0/s/008126436390/scratchpad"; os.environ["SITE"] = S + "/filmsite"; sys.path[:0] = [S]
from kit import *
what = sys.argv[1]
ids = json.load(open(S + "/film/ids.json")) if os.path.exists(S + "/film/ids.json") else {}
LONG = ["The hill remembers", "everyone who sat on it", "and watched the moon.", "And then it slept,", "its grass still warm", "where we had been,", "and the dark came down", "like somebody's coat", "laid over our knees,", "and nobody said", "that it was late,", "or cold, or time.", "We could hear the road", "a long way under us,", "and the one dog", "who always answers,", "and then not even him.", "So we stayed a while", "and were a hill too."]
def still(pg, sel, name, room=(14, 14)):
    r = pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", sel)
    im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB"); k = im.width / pg.evaluate("() => innerWidth")
    im.crop((0, max(0, round((r[1] - room[0]) * k)), im.width, min(im.height, round((r[1] + r[3] + room[1]) * k)))).save(f"{S}/film/page/{name}.jpg", quality=92); print(name, im.size)
with sync_playwright() as p:
    b = p.chromium.launch()
    if what == "make":
        for n, who, lines, way, drawn in (("evening", "juno", 3, "evening", True), ("long", "theo", 19, None, False)):
            pg = phone(b, who=who, scale=1); fr = make(pg, "bloob"); pg.wait_for_timeout(500); write(pg, fr, "\n".join(LONG[:lines]), 1)
            if drawn:
                fr.evaluate("() => { document.activeElement.blur(); return skriblSide('skribl'); }"); pg.wait_for_timeout(1200)
                x, y, w, h = fr.evaluate("() => { const r = document.getElementById('canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"); o = pg.evaluate("() => { const r = document.querySelector('#composePad iframe').getBoundingClientRect(); return [r.left, r.top]; }"); x += o[0]; y += o[1]
                import math
                for P in ([(.05 + .9 * i / 44, .8 - .2 * math.sin(i / 44 * math.pi) ** 1.4) for i in range(45)], [(.79 + .075 * math.cos(-1.9 + a / 30 * 6.6) * h / w * 1.15, .25 + .086 * math.sin(-1.9 + a / 30 * 6.6)) for a in range(31)]):
                    pg.mouse.move(x + P[0][0] * w, y + P[0][1] * h); pg.mouse.down()
                    for q in P[1:]: pg.mouse.move(x + q[0] * w, y + q[1] * h, steps=2); pg.wait_for_timeout(14)
                    pg.mouse.up(); pg.wait_for_timeout(200)
                fr.evaluate("() => { const d = document.getElementById('recordBtn'); if (d && document.body.classList.contains('recording')) d.click(); }"); pg.wait_for_timeout(400)
            fr.evaluate("() => { document.activeElement && document.activeElement.blur(); document.getElementById('postBtn').click(); }"); pg.wait_for_timeout(1200)
            fr.evaluate("(t) => { const i = document.getElementById('postTitleInput'); i.value = t; i.dispatchEvent(new Event('input', { bubbles: true })); }", "The hill at night" if n == "evening" else "Up there, late")
            if way: fr.evaluate("(w) => { document.getElementById('postChoice-comes').click(); const all = [...document.querySelectorAll('[data-comes]')]; (all.find((e) => e.dataset.comes === w) || all[1]).click(); return all.map((e) => e.dataset.comes); }", way); pg.wait_for_timeout(2600)
            print(n, fr.evaluate("() => [...document.querySelectorAll('[data-comes]')].map((e) => [e.dataset.comes, e.textContent.trim(), e.getAttribute('aria-pressed')])"))
            fr.evaluate("() => document.getElementById('postSubmitBtn').click()"); pg.wait_for_url("**/p/**", timeout=12000); ids[n] = pg.url.split("/p/")[1].split("?")[0].split("#")[0]; pg.context.close()
        json.dump(ids, open(S + "/film/ids.json", "w")); print(ids, ERR[:3])
    if what == "shots":
        for dark in (False, True):
            for n in ("evening", "long", "back"):
                pg = phone(b, who="mira", dark=dark, scale=2); pg.goto(BASE + "/?feed=everyone"); q = f'.post-card[data-post="{ids[n]}"]'; pg.wait_for_selector(q)
                pg.evaluate("(q) => { const e = document.querySelector(q); e.style.scrollMarginTop = '90px'; e.scrollIntoView({ block: 'start' }); }", q); pg.wait_for_timeout(1500)
                pg.evaluate("() => { [...document.querySelectorAll('body *')].filter((e) => getComputedStyle(e).position === 'fixed').forEach((e) => { e.style.visibility = 'hidden'; }); }")
                still(pg, q, f"rest-{n}-{'dark' if dark else 'light'}"); pg.context.close()
        print(ERR[:3])
    b.close()
