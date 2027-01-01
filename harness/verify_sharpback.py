"""A DRAW-BACK RESTS AS SHARP AS A DRAWING (the owner, Dec 31, with two pictures of their own on Home, before play and after: "First looks low res?").

At rest every drawing shows a picture of itself, up to 1600 pixels on the long side (Skribl's /s/<id>/poster?w=l, since Dec 13). A draw-back of two hands rests on the site's own picture
of both, and that was its small card, 1200 by 630 with the drawing in the middle: a tall one had 277 dots for the 942 a phone gives it. Its editor had sent the sharp one all along.

   1. THE EDITORS SEND BOTH: the two together and his lines alone, sharp, from the Pad and from Flip, through the site's own pen, Add and Post.
   2. AT REST, on Home and on its own page in each of its three views, it has as many dots as the screen shows; and it is the picture the play ends on. A small picture of
      it (a quote's) is the card still.
   3. HERS GONE, his own lines rest as sharp.
   4. ONE FROM BEFORE: anybody else sees it as it was. A page of whoever posted it makes the picture, once, and everybody has it: nothing is said, no play is counted.
   5. ...NEVER ANOTHER PICTURE: one that rests on a moment of itself, or on its wrapping paper, stays on it.
   6. WHO MAY SEND ONE: its maker, once, a picture, while hers is shown to them.

A site of its own (harness/namesite.py), with the owner's two-hands switch on. SHARPBACK_ONLY=<n>[,<m>] runs those parts; SHARPBACK_ENGINE asks another engine.
"""
import base64
import io
import json

from namesite import (BASE, DESK, INK, NIGHT, PHONE, TALL, VIOLET, Asks, Image, ImageChops, OWN, Rows, See, app, db, drawing, juno, line, owner, person, post, sa, still,  # noqa: F401
                      sync_playwright)
from social.models import Block, Post, TwoHands  # noqa: E402

app.config["SKRIBL_SOCIAL_TWO_HANDS"] = "1"
R = Rows("SHARPBACK", __file__)
part, check = R.part, R.check
PHONE3 = dict(PHONE, device_scale_factor=3)
MINE = [line(VIOLET, (.2, .2), (.8, .22), (.8, .34)), line(VIOLET, (.3, .6), (.5, .4), (.7, .62))]
REST = """(q) => { const c = document.querySelector(q), i = c && c.querySelector('.skribl-inline-poster'); if (!i) return null; const b = i.closest('[data-skribl-inline]').getBoundingClientRect(), d = Math.min(3, devicePixelRatio);
  return { src: i.getAttribute('src').slice(0, 60), whole: i.classList.contains('is-whole'), has: [i.naturalWidth, i.naturalHeight], needs: [Math.round(b.width * d), Math.round(b.height * d)], mend: c.hasAttribute('data-hands-mend') }; }"""


def sharp_enough(r):
    """As many dots as the screen shows, or the most one is ever kept at (1600 on the long side)."""
    return bool(r) and r["whole"] and (max(r["has"]) >= 1590 or r["has"][0] >= .9 * r["needs"][0])


def both(hers, mine, size=TALL):
    """The two together, as the Pad paints them: `thumbnail`, `thumbnailLarge`; and his alone beside them."""
    two, own = still([*hers, *mine], size, NIGHT, None), still(mine, size, NIGHT, None)
    return {**two, "thumbnailOwn": own["thumbnail"], "thumbnailOwnLarge": own["thumbnailLarge"]}


HERS = [line("#f6f2ea", (.15, .8), (.85, .8)), line("#f6f2ea", (.3, .7), (.5, .5), (.7, .7))]


def back(who=owner, old=False, pictures=None, size=TALL):
    """A drawing of Juno's and a two-hands draw-back on it: its address, and its drawing's. `old`: posted before the site kept the sharp one."""
    pid, _sid = post("A hill", lines=HERS, size=size, ground=NIGHT)
    a = Asks(who).post("/posts", {"words": "", "draw_back": pid, "payload": {**drawing(MINE, size=size, ground=NIGHT), **(pictures or both(HERS, MINE, size))}})
    assert a and a.get("ok"), a
    sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (a["post"],)).fetchone()[0]
    if old:
        with app.app_context():
            db.session.execute(sa.update(TwoHands).where(TwoHands.post_id == sa.select(Post.id).where(Post.public_id == a["post"]).scalar_subquery()).values(large=None))
            db.session.commit()
    return pid, a["post"], sid


def kept(pub):
    with app.app_context():
        return db.session.execute(sa.select(TwoHands.large).join(Post, Post.id == TwoHands.post_id).where(Post.public_id == pub)).scalar()


def opened(url):
    return Image.open(io.BytesIO(base64.b64decode(url.split(",", 1)[1])))


with sync_playwright() as p:
    b = getattr(p, R.engine).launch(args=["--disable-lcd-text"] if R.engine == "chromium" else [])

    @part(1)
    def _():
        flip = {**drawing(HERS, size=TALL, ground=NIGHT), "playbackMode": "flip", "fps": 6}
        flip["frames"] = flip["frames"] + json.loads(json.dumps(flip["frames"]))
        for name, where in (("the Pad", None), ("Flip", flip)):
            pid, _sid = post("A hill", lines=HERS, size=TALL, ground=NIGHT, more=where)
            s = See(b, **PHONE3)
            s.home(pid, ready=False)
            s.pg.evaluate("(q) => document.querySelector(q + ' .db-pen').click()", s.q)
            box = "composeFlip" if where else "composePad"
            s.pg.wait_for_function("(i) => document.querySelector('#' + i + '.is-ready')", arg=box, timeout=40000)
            s.pg.wait_for_timeout(900)
            f = next(x for x in s.pg.frames if "compose=1" in x.url)
            c = f.evaluate("() => { const r = document.querySelector('.canvas-wrap canvas, .flip-wrap canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
            o = s.pg.evaluate("(i) => { const r = document.querySelector('#' + i + ' iframe').getBoundingClientRect(); return [r.left, r.top]; }", box)
            s.pg.mouse.move(o[0] + c[0] + c[2] * .2, o[1] + c[1] + c[3] * .3)
            s.pg.mouse.down()
            for i in range(14):
                s.pg.mouse.move(o[0] + c[0] + c[2] * (.2 + i * .04), o[1] + c[1] + c[3] * (.3 + .012 * i))
            s.pg.mouse.up()
            s.pg.wait_for_timeout(300)
            f.evaluate("(i) => document.getElementById(i).click()", "postBtn" if where else "recordBtn")      # (Done hands it back; Flip's Add)
            s.pg.wait_for_function("() => !!window.SocialComposer.attached()", timeout=20000)
            with s.pg.expect_request(lambda r: r.method == "POST" and r.url.endswith("/posts"), timeout=20000) as got:
                s.pg.evaluate("() => document.querySelector('[data-compose-post]').click()")
            sent = json.loads(got.value.post_data)["payload"]
            size = {k: opened(sent[k]).size if sent.get(k) else None for k in ("thumbnailLarge", "thumbnailOwnLarge")}
            check(f"{name} sends the two together and his lines alone, each sharp, in the drawing's own shape",
                  all(v and max(v) >= 1400 and abs(v[0] / v[1] - TALL[0] / TALL[1]) < .01 for v in size.values()) and sent["thumbnailLarge"] != sent["thumbnailOwnLarge"], json.dumps(size))
            s.ctx.close()

    @part(2)
    def _():
        _hers, pub, sid = back()
        for where, kw in (("a phone", PHONE3), ("a computer", dict(DESK, device_scale_factor=2))):
            s = See(b, who=juno, **kw)
            s.home(pub, ready=False)
            s.pg.wait_for_timeout(700)
            r = s.pg.evaluate(REST, s.q)
            check(f"{where}: on Home it rests on the picture of both, with the dots the screen shows", sharp_enough(r) and "/hands/picture/" in r["src"] and not r["mend"], json.dumps(r))
            if where == "a phone":
                clip = s.pg.evaluate("(q) => { const r = document.querySelector(q + ' .skribl-inline').getBoundingClientRect(); return { x: r.left + 6, y: r.top + 6, width: r.width - 12, height: Math.min(r.height, innerHeight - r.top - 90) - 12 }; }", s.q)
                s.pg.evaluate("() => { const t = document.createElement('style'); t.textContent = '.skribl-inline-veil, .skribl-inline-line, .db-end { visibility: hidden !important }'; document.head.append(t); }")
                shot = lambda: Image.open(io.BytesIO(s.pg.screenshot(clip=clip))).convert("L")      # noqa: E731
                rest = shot()
                s.pg.evaluate("(q) => { const L = document.querySelector(q + ' .skribl-inline')._skriblInline; return L.load().then(() => L.seek(1e9)); }", s.q)
                s.pg.wait_for_timeout(500)
                end = shot()
                d = ImageChops.difference(rest, end)
                off = sum(1 for v in d.tobytes() if v > 90) / max(1, sum(1 for v in end.tobytes() if v > 90))
                check(f"{where}: ...and it is what the play ends on, line for line", off < .12, f"{off:.3f} of its ink apart")
            s.ctx.close()
        s = See(b, who=juno, **PHONE3)
        s.pg.goto(BASE + "/p/" + pub)
        s.pg.wait_for_timeout(600)
        views = {}
        for v in ("both", "hers", "his"):
            s.pg.evaluate("(v) => document.querySelectorAll('[data-hands-view]').forEach((e) => { e.hidden = e.getAttribute('data-hands-view') !== v; })", v)
            s.pg.wait_for_timeout(500)
            views[v] = s.pg.evaluate(REST, f"[data-hands-view={v}]")
        check("on its own page each of its three views does: both, hers and his", all(sharp_enough(r) for r in views.values()), json.dumps(views))
        s.ctx.close()
        a = Asks(juno).post("/posts", {"words": "Look at this", "quote": pub})
        s = See(b, who=juno, **PHONE3)
        s.home(a["post"], ready=False)
        s.pg.wait_for_timeout(600)
        # (A small picture is framed as the card it is: the sharp one there would be shown a piece of, three times too large.)
        r = s.pg.evaluate("() => [...document.querySelectorAll('img')].filter((i) => i.src.includes('/hands/picture/') && !i.classList.contains('skribl-inline-poster')).map((i) => { const b = i.getBoundingClientRect(), f = i.closest('.gal-plate').getBoundingClientRect(); return { src: i.getAttribute('src').slice(0, 60), has: [i.naturalWidth, i.naturalHeight], shape: +(b.width / b.height).toFixed(3), in: +(f.width / f.height).toFixed(3) }; })")
        check("...and a small picture of it, in a quote, is the small card, framed as one", len(r) >= 1 and all(x["has"] == [1200, 630] and "w=l" not in x["src"] and abs(x["shape"] - 1200 / 630) < .02 for x in r), json.dumps([a.get("error"), r]))
        s.ctx.close()

    @part(3)
    def _():
        hers, pub, sid = back()
        Asks(juno).post(f"/p/{hers}/delete", {})
        s = See(b, **PHONE3)
        s.pg.goto(BASE + "/p/" + pub)
        s.pg.wait_for_timeout(700)
        r = s.pg.evaluate(REST, ".post-page, main")
        check("her drawing gone, his own lines rest as sharp, and not on the picture of both", sharp_enough(r) and r["src"].startswith("/s/"), json.dumps(r))
        code = Asks(owner).c.get("/hands/picture/" + sid + "?w=l", base_url=BASE, follow_redirects=False).status_code
        check("...and the picture of both is nobody's any more", code == 302, str(code))
        s.ctx.close()

    @part(4)
    def _():
        _hers, pub, sid = back(old=True)
        s = See(b, who=juno, **PHONE3)
        s.home(pub, ready=False)
        s.pg.wait_for_timeout(3200)
        r = s.pg.evaluate(REST, s.q)
        check("one from before, to anybody else: as it was, on its small card, and their page makes nothing", r and not r["whole"] and not r["mend"] and kept(pub) is None and not any("bothsharp" in f for f in s.files), json.dumps(r))
        s.ctx.close()
        s = See(b, **PHONE3)
        plays = lambda: Asks(owner).page("/p/" + pub).count("1 play")      # noqa: E731
        before = plays()
        s.home(pub, ready=False)
        had = s.pg.evaluate(REST, s.q)
        s.pg.wait_for_function("(q) => document.querySelector(q + ' .skribl-inline-poster').classList.contains('is-whole')", arg=s.q, timeout=20000)
        s.pg.wait_for_timeout(300)
        now, big = s.pg.evaluate(REST, s.q), kept(pub)
        left = s.pg.evaluate("() => document.querySelectorAll('body > .skribl-inline').length")
        check("on a page of whoever posted it, it is made there and then, kept, and is as sharp as any", had["mend"] and not had["whole"] and sharp_enough(now) and not now["mend"] and big and max(opened(big).size) >= 1500 and left == 0, json.dumps([had, now, left]))
        check("...and no play of it is counted for that", plays() == before == 0, str([before, plays()]))
        s.pg.reload()
        s.home(pub, ready=False)
        s.pg.wait_for_timeout(500)
        r = s.pg.evaluate(REST, s.q)
        s.ctx.close()
        t = See(b, who=juno, **PHONE3)
        t.home(pub, ready=False)
        t.pg.wait_for_timeout(500)
        other = t.pg.evaluate(REST, t.q)
        check("...once: after that it is there for everybody, and nobody's page asks again", sharp_enough(r) and not r["mend"] and sharp_enough(other) and not any("bothsharp" in f for f in t.files), json.dumps([r, other]))
        t.ctx.close()

    @part(5)
    def _():
        half, wrap = both(HERS, MINE[:1]), {**both([], [line("#ff8a3d", (.05, y / 10), (.95, y / 10), size=46) for y in range(1, 10)])}
        for what, pictures in (("a moment of itself", half), ("its wrapping paper", wrap)):
            _hers, pub, _sid = back(old=True, pictures={**both(HERS, MINE), "thumbnail": pictures["thumbnail"]})
            s = See(b, **PHONE3)
            s.home(pub, ready=False)
            s.pg.wait_for_function("(q) => !document.querySelector(q).hasAttribute('data-hands-mend')", arg=s.q, timeout=20000)
            s.pg.wait_for_timeout(1500)
            r = s.pg.evaluate(REST, s.q)
            check(f"one that rests on {what} stays on it", not r["whole"] and kept(pub) is None, json.dumps(r))
            s.ctx.close()

    @part(6)
    def _():
        _hers, pub, sid = back(old=True)
        ok, other = both(HERS, MINE)["thumbnailLarge"], both(HERS, HERS)["thumbnailLarge"]
        url = "/hands/picture/" + sid
        says = {"somebody else": Asks(juno).ask(url, {"large": ok}).status_code, "nobody": Asks(None).ask(url, {"large": ok}).status_code,
                "what is no picture": Asks(owner).ask(url, {"large": "data:image/svg+xml;base64,PHN2Zy8+"}).status_code, "nothing": Asks(owner).ask(url, {}).status_code}
        check("nobody else may send one, and nothing that is no picture is kept", says == {"somebody else": 404, "nobody": 403, "what is no picture": 400, "nothing": 400} and kept(pub) is None, json.dumps(says))
        one, two = Asks(owner).post(url, {"large": ok}), Asks(owner).post(url, {"large": other})
        check("its maker may, once: one that is there is never written over", one == {"ok": True, "kept": True} and two == {"ok": True, "kept": False} and kept(pub) == ok, json.dumps([one, two]))
        _hers, pub, sid = back(old=True)
        with app.app_context():
            db.session.add(Block(blocker_id=juno[0], blocked_id=owner[0]))
            db.session.commit()
        code = Asks(owner).ask("/hands/picture/" + sid, {"large": ok}).status_code
        with app.app_context():
            db.session.execute(sa.delete(Block))
            db.session.commit()
        check("...and not while hers is not shown to them", code == 404 and kept(pub) is None, str(code))

    R.end(7)
