"""The last second of a Bloob, frame by frame: a long one and a short one.  (held page clock not needed: screenshots by CDP screencast)"""
from kit import *
import base64
ids = json.load(open(OUT + "/ids.json"))
with sync_playwright() as p:
    b = p.chromium.launch(); strips = []
    for key in ("long", "hill"):
        pg = phone(b, who="juno", scale=1); pg.goto(BASE + "/?feed=everyone"); q = f'.post-card[data-post="{ids[key]}"]'; pg.wait_for_selector(q)
        pg.evaluate("(q) => document.querySelector(q).scrollIntoView({ block: 'center' })", q); pg.wait_for_timeout(600)
        pg.evaluate("(q) => document.querySelector(q + ' .skribl-inline-play').click()", q); pg.wait_for_timeout(1400)
        pg.evaluate("(q) => document.querySelector(q + ' .post-art').scrollIntoView({ block: 'end' })", q); pg.wait_for_timeout(200)
        r = pg.evaluate("(q) => { const b = document.querySelector(q + ' .skribl-inline').getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom]; }", q)
        cdp = pg.context.new_cdp_session(pg); fr = []
        cdp.on("Page.screencastFrame", lambda f: (fr.append((f["metadata"]["timestamp"], f["data"])), cdp.send("Page.screencastFrameAck", {"sessionId": f["sessionId"]})))
        cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 80, "everyNthFrame": 1})
        pg.evaluate("(q) => { const P = document.querySelector(q + ' .skribl-inline')._skriblInline.up(); P.seek(P.state().totalMs - 700); P.play(); }", q); pg.wait_for_timeout(1900)
        cdp.send("Page.stopScreencast"); t0 = fr[0][0]
        ims = [(t - t0, Image.open(io.BytesIO(base64.b64decode(d))).convert("RGB")) for t, d in fr]; k = ims[0][1].width / 402
        pick = [min(ims, key=lambda x: abs(x[0] - t)) for t in (.45, .6, .7, .76, .82, .88, .94, 1.0, 1.1, 1.3)]
        h0 = max(r[1], r[3] - 190)
        strips.append([(round(t, 2), i.crop((round((r[0] - 4) * k), round(h0 * k), round((r[2] + 4) * k), round((r[3] + 6) * k)))) for t, i in pick]); print(key, len(ims), [round(t, 2) for t, _ in pick]); pg.context.close()
    b.close()
W = max(sum(i.width + 8 for _, i in s[:5]) for s in strips); o = Image.new("RGB", (W, sum((s[0][1].height + 10) * 2 for s in strips)), (120, 120, 120)); y = 0
for s in strips:
    for row in (s[:5], s[5:]):
        x = 0
        for _, i in row: o.paste(i, (x, y)); x += i.width + 8
        y += s[0][1].height + 10
o.save(OUT + "/endfilm.png"); print(o.size, ERR[:2])
