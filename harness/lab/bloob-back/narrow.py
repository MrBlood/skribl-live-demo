"""A drawing's end and a Bloob's on narrower phones, as painted."""
from kit import *
ids = json.load(open(OUT + "/ids.json"))
with sync_playwright() as p:
    b = p.chromium.launch(); ims = []
    for w, h in ((375, 667), (360, 740), (320, 568)):
        pg = phone(b, who="juno", scale=1); pg.set_viewport_size({"width": w, "height": h}); pg.goto(BASE + "/?feed=everyone"); pg.wait_for_timeout(500)
        draw = pg.evaluate("() => { const c = [...document.querySelectorAll('.post-card[data-post]')].find((e) => e.querySelector('.db-pen') && !e.querySelector('[data-skribl-name]') && e.querySelector('.skribl-inline') && !e.querySelector('.is-words') && !/writes itself/.test(e.textContent)); return c && c.dataset.post; }")
        for key in (draw, ids["hill"]):
            q = f'.post-card[data-post="{key}"]'
            if not key or not pg.locator(q).count(): print('no', key); continue
            pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(300)
            pg.evaluate("(q) => document.querySelector(q + ' .skribl-inline-play').click()", q); pg.wait_for_timeout(1300)
            pg.evaluate("""(q) => { const E = document.querySelector(q + ' .skribl-inline'), P = E._skriblInline.up ? E._skriblInline.up() : E._skriblInline; P.seek(P.state().totalMs - 300); P.play(); }""", q); pg.wait_for_timeout(1700)
            r = pg.evaluate("(q) => { const b = document.querySelector(q + ' .skribl-inline').getBoundingClientRect(); return [[b.left, b.right].map(Math.round), [...document.querySelectorAll(q + ' .db-end button, ' + q + ' .wd-end button')].map((x) => { const r = x.getBoundingClientRect(); return [x.textContent.trim(), Math.round(r.left), Math.round(r.right), Math.round(r.top), Math.round(r.bottom)]; })]; }", q)
            print(w, 'the drawing' if key == draw else 'the Bloob', r); pg.evaluate("(q) => document.querySelector(q + ' .post-art').scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(200)
            f = f"{OUT}/nw-{w}-{'d' if key == draw else 'b'}.png"; pg.screenshot(path=f); ims.append(f)
        pg.context.close()
    b.close()
from PIL import Image
a = [Image.open(f).convert("RGB") for f in ims]; H = max(i.height for i in a); o = Image.new("RGB", (sum(i.width + 12 for i in a), H), (120, 120, 120)); x = 0
for i in a: o.paste(i, (x, 0)); x += i.width + 12
o.save(OUT + "/narrow.png"); print(o.size, ERR[:3])
