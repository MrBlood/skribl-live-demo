#!/usr/bin/env python3
"""OUT OF THE STUDIO, AND BLOOBY PULLS THE CLOTH OFF.

The owner, Dec 30, a Yes to "Out of the Studio" on the page "Where Blooby turns up": "You've worked on a piece for days, and you release it. He pulls the cloth
off." social/static/cloth.js, him.js (cloth, curtain); posts.py leaps(); brand/cloth-*.webp (harness/tools/blooby.py cloth).

  1. WHEN. A piece released from the Studio, by the Studio's own button, comes up covered, once: the address loses its note, and read again it is a page as any
     other. Posted any other way he leaps, as ever; so does somebody's very first, wherever it is from. Nobody else is shown it, nor its maker once it is not new.
  2. COVERED, WHATEVER ITS SHAPE. On a phone and a desk, by day and in the dark, from before the page is first shown until he pulls, not a dot of the drawing is to
     be seen: not at an edge, not behind him, not while the cloth is still on its way.
  3. HE LOOKS OVER IT. Over the drawing's top edge on a phone, his hands on it and nothing else of him under it, the words at its head in front of his light; on a
     desk he is between the cloth and the bare paper, and comes down with it. And the page is no wider for any of it, and its bar stays where it is.
  4. IN ORDER, AND A GLIDE. He looks over, takes hold, looks down at it, and pulls; it swings away with no hop; the piece is there whole for about a second; then it
     draws itself. One to be signed is asked for after that.
  5. NOBODY WAITS WHO WOULD RATHER NOT. A touch on the cloth, or a key, and it is off at once. Its picture or his never coming, or its script, the piece is there
     soon all the same. With no motion wanted he holds it, still, and they fade.

A practice site of its own (harness/namesite.py). CLOTH_ONLY=<n>[,<m>] runs those parts alone.
"""
import io
import json
import pathlib
import sys
from datetime import timedelta

from namesite import BASE, DESK, HOUSE, PHONE, SQUARE, TALL, WIDE, Asks, Post, Rows, See, app, contrast, db, drawing, line, owner, person, sa, sync_playwright, utcnow
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness/tools"))
from clockfilm import CLOCK  # noqa: E402

R = Rows("CLOTH", __file__)
check = R.check
NOTE = "?note=released"
RED = "#e00000"
# A DRAWING THAT IS EVERYWHERE: red lines across all of it, to its very edges, so that any of it that shows is seen.
GRID = [line(RED, (.01, y / 12), (.99, y / 12), size=14) for y in range(1, 12)] + [line(RED, (x / 12, .01), (x / 12, .99), size=14) for x in range(1, 12)] + \
       [line(RED, (.004, .004), (.996, .004), size=10), line(RED, (.996, .004), (.996, .996), size=10), line(RED, (.996, .996), (.004, .996), size=10), line(RED, (.004, .996), (.004, .004), size=10)]
BOX = "(q) => { const e = document.querySelector(q), r = e && e.getBoundingClientRect(); return r && [r.left, r.top, r.width, r.height]; }"
N = [0]


def maker():
    """Somebody with a drawing of theirs up already (so the next is not their very first)."""
    N[0] += 1
    who = person(f"ines{N[0]}", "Ines Calder")
    put(who)
    return who


def put(who, **more):
    a = Asks(who).post("/posts", {"words": "", "art": True, "title": "A long piece", "payload": {**drawing(**more.pop("in_it", {}))}, **more})
    assert a and a.get("ok"), a
    return a


def released(who, flip=False, **kw):
    """A piece of hers kept as a draft, then released: the whole answer. `flip`: a Flip, three pages of it."""
    from skribl.drafts import save_draft
    whole = drawing(**kw)
    if flip:
        whole.update(playbackMode="flip", fps=4, frames=whole["frames"] * 3)
    with app.app_context():
        d = save_draft(who[1], whole, kind="flip" if flip else "pad", title="A long piece")
        db.session.commit()
        d = d["id"] if isinstance(d, dict) else getattr(d, "public_id", d)
    return put(who, draft=d, payload=whole), d


def reds(im, box=None):
    """How much of `im` is the drawing's own red."""
    im = im.crop(box) if box else im
    r, g, b = im.split()
    return sum(1 for p in zip(r.getdata(), g.getdata(), b.getdata()) if p[0] > 150 and p[1] < 70 and p[2] < 70)


def shot(s):
    return Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")


with sync_playwright() as pw:
    b = getattr(pw, R.engine).launch()

    def held(who, pid, note=NOTE, **kw):
        """Its page as its maker comes to it, his picture kept back and the page's clock ours: what is there before anything has moved. s.go() lets him come."""
        s, wait = See(b, who, before=lambda s: s.ctx.add_init_script(CLOCK), **kw), []
        s.pg.route("**/him.webp*", lambda r: wait.append(r))
        s.pg.goto(f"{BASE}/p/{pid}{note}", wait_until="domcontentloaded")
        for _ in range(200):
            if wait:
                break
            s.pg.wait_for_timeout(20)
        s.pg.evaluate("() => CLOCK.hold()")

        def go():
            for r in wait:
                r.continue_()
            for _ in range(300):
                if s.pg.evaluate("() => !!document.querySelector('.cloth canvas.him')"):
                    return s
                s.pg.wait_for_timeout(50)
            raise AssertionError("he never came to the cloth")
        s.go = go
        return s

    # WHAT IS GOING ON, a step of the clock at a time: him over the edge, his hands, the cloth, whether the piece is still covered, how far it has played.
    LOOK = """async ([ms, steps]) => { const out = []; for (let n = 0; n < steps; n++) { CLOCK.step(ms); for (let i = 0; i < 6; i++) await null; const h = document.querySelector('.cloth-him'), c = h && h.querySelector('canvas.him'), m = document.querySelector('.cloth-mover'), p = document.querySelector('.post-page [data-skribl-inline]'); let up = 0, low = 0;
      if (c) { const g = c.getContext('2d', { willReadFrequently: true }), W = c.width, H = c.height, k = W / c.getBoundingClientRect().width, r = c.getBoundingClientRect(), edge = Math.round((h.getBoundingClientRect().bottom - r.top) * k), d = g.getImageData(0, 0, W, H).data; let top = -1; const xs = new Set();
        for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (d[(y * W + x) * 4 + 3] > 40) { if (y < edge - 6 * k) { if (top < 0) top = y; } else if (y > edge + 5 * k) xs.add(Math.round(x / k / 4)); }
        up = top < 0 ? 0 : (edge - top) / k; const s = [...xs].sort((a, b) => a - b); low = s.filter((x, i) => !i || x - s[i - 1] > 1).length; }
      const t = m ? new DOMMatrix(getComputedStyle(m).transform) : null;
      out.push({ t: Math.round((n + 1) * ms), up: +up.toFixed(1), hands: low, y: t ? +t.f.toFixed(1) : null, covered: document.querySelector('.post-page').classList.contains('is-covered'), cloth: !!m, played: p && p._skriblInline ? p._skriblInline.state().elapsedMs : 0 }); } return out; }"""

    def watch(s, ms, steps):
        """LOOK, a few steps at a time, so that what comes from outside the page (the drawing it plays) has a moment to come in."""
        out = []
        while len(out) < steps:
            out += [{**x, "t": x["t"] + len(out) * ms} for x in s.pg.evaluate(LOOK, [ms, min(10, steps - len(out))])]
            s.pg.wait_for_timeout(12)
            # (About to play, it is asked for, and it comes in its own time and not the page's: waited for by name, the page's clock standing.)
            bare = next((x["t"] for x in out if not x["cloth"]), None)
            if bare is not None and not out[-1]["played"] and out[-1]["t"] - bare >= 1000:
                for _ in range(250):
                    if s.pg.evaluate("() => { const p = document.querySelector('.post-page [data-skribl-inline]'); return !p || !p._skriblInline || p._skriblInline.state().loaded; }"):
                        break
                    s.pg.wait_for_timeout(40)
        return out

    @R.part(1)
    def when():
        a = maker()
        up, d = released(a)
        plain = put(a)["go"]
        stranger = maker()
        from skribl.drafts import save_draft
        with app.app_context():
            theirs = save_draft(stranger[1], drawing(), kind="pad", title="Theirs")
            db.session.commit()
            theirs = theirs["id"] if isinstance(theirs, dict) else getattr(theirs, "public_id", theirs)
        forged = put(a, draft=theirs)["go"]
        new = person("newest", "Nia Moss")
        first, _ = released(new)
        check("a piece out of the Studio says so to its page; one posted, or with somebody else's draft named, is one posted", up["go"].endswith(NOTE) and plain.endswith("?note=posted") and forged.endswith("?note=posted") and first["go"].endswith(NOTE), json.dumps([up["go"], plain, forged, first["go"]]))

        def has(who, go):
            t = Asks(who).page(go)
            return [w for w in ("data-cloth", "data-leap", "data-leap data-first", "cloth.js", "leap.js", "is-covered") if w in t]
        # (Each asked with nothing of the last one about: a page keeps who is asking for as long as it is asked.)
        seen = {"its maker": has(a, up["go"]), "a friend": has(owner, up["go"]), "nobody": has(None, up["go"]), "without the note": has(a, "/p/" + up["post"]), "the very first": has(new, first["go"])}
        with app.app_context():
            db.session.execute(sa.update(Post).where(Post.public_id == up["post"]).values(created_at=utcnow() - timedelta(minutes=11)))
            db.session.commit()
        seen["its maker, later"] = has(a, up["go"])
        check("the cloth is its maker's alone, and only while it is new; the very first of somebody's own has the big leap wherever it is from",
              seen["its maker"] == ["data-cloth", "cloth.js", "is-covered"] and seen["the very first"] == ["data-leap", "data-leap data-first", "leap.js"] and not any(seen[k] for k in ("a friend", "nobody", "without the note", "its maker, later")), json.dumps(seen))
        # ...by the Studio's own button, to the end.
        c = maker()
        with app.app_context():
            save_draft(c[1], drawing(), kind="pad", title="Weeks of it")
            db.session.commit()
        s = See(b, c, **PHONE)
        s.pg.goto(BASE + "/studio")
        s.pg.locator("[data-studio-release]").first.click()
        s.pg.wait_for_selector("#postSubmitBtn", timeout=30000)
        s.pg.wait_for_timeout(900)
        s.pg.locator("#postSubmitBtn").click()
        s.pg.wait_for_url("**/p/**", timeout=30000)
        s.pg.wait_for_function("() => document.querySelector('.cloth canvas.him')", polling=40)
        at = s.pg.evaluate("() => location.pathname + location.search")
        s.pg.wait_for_function("() => { const p = document.querySelector('.post-page [data-skribl-inline]'); return !document.querySelector('.cloth') && p._skriblInline.state().elapsedMs > 0; }", timeout=15000)
        s.pg.reload()
        again = s.pg.evaluate("() => [document.querySelectorAll('.cloth, [data-leap]').length, document.querySelector('.post-page').className]")
        check("released from the Studio by its own button: he pulls the cloth off it, it draws itself, and read again it is a page as any other", "note" not in at and again[0] == 0 and "is-covered" not in again[1], json.dumps([at, again]))
        s.close()

    @R.part(2)
    def covered():
        for screen, kw, k in (("a phone", PHONE, 2), ("a desk", DESK, 1)):
            for name, size, theme in (("wide", WIDE, "light"), ("tall", TALL, "dark"), ("square", SQUARE, "light"), ("16:9", (944, 531), "dark")):
                a = maker()
                go, _ = released(a, lines=GRID, size=size)
                s = held(a, go["post"], color_scheme=theme, **kw)
                before = reds(shot(s)) if R.engine == "chromium" else 0      # (the cloth is on, or on its way, and he is not; the iPhone's engine takes no picture of a page that is waiting for one)
                s.go()
                worst, seen = before, 0
                for _ in range(16):
                    a_ = s.pg.evaluate(LOOK, [20, 10])
                    if not a_[-1]["covered"]:
                        break
                    worst, seen = max(worst, reds(shot(s))), seen + 1
                last = a_[-1]
                while last["cloth"]:
                    last = s.pg.evaluate(LOOK, [20, 2])[-1]
                paper = s.pg.evaluate(BOX, ".post-page [data-skribl-inline]")
                end = reds(shot(s), tuple(round(v * k) for v in (paper[0], paper[1], paper[0] + paper[2], min(paper[1] + paper[3], 812 if k == 2 else 860))))
                check(f"{screen}, {name}, {theme}: not a dot of it to be seen until he pulls, and then all of it", worst == 0 and seen >= 15 and not last["cloth"] and end > 3000, json.dumps({"before he came": before, "seen while covered": worst, "looks": seen, "after": end}))
                s.close()

    @R.part(3)
    def over_it():
        for theme in ("light", "dark"):
            a = maker()
            go, _ = released(a)
            s = held(a, go["post"], color_scheme=theme, **PHONE)
            s.go()
            f = next(x for _ in range(40) for x in [s.pg.evaluate(LOOK, [20, 10])[-1]] if x["hands"] == 2 and x["up"] > 80)
            s.pg.evaluate("() => { document.querySelector('.him-light').getAnimations().forEach((x) => x.finish()); }")
            paper, him = s.pg.evaluate(BOX, ".post-page [data-skribl-inline]"), s.pg.evaluate(BOX, ".cloth-him")
            on = s.pg.evaluate("([x, y]) => { const e = document.elementFromPoint(x, y); return e && [e.className, !!e.closest('.cloth')]; }", [him[0], paper[1] + 60])
            lit = s.pg.evaluate("() => +getComputedStyle(document.querySelector('.him-light')).opacity")
            s.pg.evaluate("() => { document.querySelector('.cloth canvas.him').style.visibility = 'hidden'; }")
            behind = shot(s)
            around = {q: round(contrast((31, 27, 46), behind.getpixel((round((him[0] + x) * 2), round((paper[1] + y) * 2)))), 1) for q, (x, y) in {"over his head": (0, -90), "at his left": (-55, -40), "at his right": (55, -40)}.items()}
            check(f"a phone, {theme}: he looks over the top of the drawing, his hands on it, " + ("a light behind him that shows his line all the way round" if theme == "dark" else "no light but the page's"),
                  abs(him[1] - paper[1]) <= 1.5 and paper[0] < him[0] < paper[0] + paper[2] and f["up"] > 80 and lit == (1 if theme == "dark" else 0) and min(around.values()) >= 3 and on[1], json.dumps({"him": him, "paper": paper, "round him": around, "light": lit}))
            s.close()
        for screen, kw in (("a phone", PHONE), ("a desk", DESK)):
            a = maker()
            go, _ = released(a)
            s = held(a, go["post"], color_scheme="dark", **kw)
            s.go()
            wide = {tuple(s.pg.evaluate("() => { const n = [...document.querySelectorAll('.nav')].find((e) => e.getClientRects().length); return [document.documentElement.scrollWidth - document.documentElement.clientWidth, innerWidth, Math.round(n.getBoundingClientRect().top)]; }")) for _ in range(24) if s.pg.evaluate(LOOK, [20, 10])}
            check(f"{screen}: the page is as wide as the screen all along, and its bar stays where it is", len(wide) == 1 and next(iter(wide))[0] == 0 and next(iter(wide))[1] == kw["viewport"]["width"], json.dumps(sorted(wide)))
            s.close()
        a = maker()
        go, _ = released(a, lines=GRID)
        s = held(a, go["post"], **DESK)
        s.go()
        f = next(x for _ in range(60) for x in [s.pg.evaluate(LOOK, [20, 10])[-1]] if x["hands"] == 2 and x["up"] > 130)
        paper, cloth = s.pg.evaluate(BOX, ".post-page [data-skribl-inline]"), s.pg.evaluate(BOX, ".cloth-mover")
        im = shot(s)
        behind_him = [im.getpixel((round(paper[0] + paper[2] * x), round(paper[1] + 40))) for x in (.1, .3, .5)]
        check("a desk: he is between the cloth and the paper, which is bare behind him, and looks over it as it hangs a little lower", 140 < cloth[1] - paper[1] < 160 and all(sum(p) > 690 and max(p) - min(p) < 20 for p in behind_him) and f["up"] < cloth[1] - paper[1] + 8, json.dumps({"down": cloth[1] - paper[1], "he": f["up"], "paper": behind_him}))
        s.close()

    @R.part(4)
    def in_order():
        for screen, kw, flip in (("a phone", PHONE, False), ("a desk", DESK, False), ("a phone, a Flip", PHONE, True)):
            a = maker()
            go, _ = released(a, flip=flip)
            s = held(a, go["post"], **kw)
            s.go()
            f = watch(s, 20, 330)
            peek = next(x["t"] for x in f if x["up"] > 20)
            hold = next(x["t"] for x in f if x["hands"] == 2)
            pull = next(x["t"] for x in f if not x["covered"])
            gone = next(x["t"] for x in f if not x["cloth"])
            plays = next((x["t"] for x in f if x["played"] > 0), None)
            ys = [x["y"] for x in f if x["y"] is not None and x["t"] >= pull]
            step = [abs(q - p) for p, q in zip(ys, ys[1:])]
            far = abs(ys[-1] - ys[0])
            check(f"{screen}: he looks over it, takes hold, and pulls, in under four seconds; it is there whole about a second, and then draws itself", 300 < peek < hold < pull < 4000 and 600 <= gone - pull <= 800 and plays and 900 <= plays - gone <= 1600, json.dumps({"looks over at": peek, "takes hold": hold, "pulls": pull, "gone": gone, "draws itself": plays}))
            check(f"{screen}: ...and away it goes as one thing, with no hop", len(ys) > 25 and far > 250 and max(abs(q - p) for p, q in zip(step, step[1:])) < far * .035, json.dumps({"way": round(far), "furthest step": round(max(step), 1), "from one to the next": round(max(abs(q - p) for p, q in zip(step, step[1:])), 1), "steps": len(ys)}))
            s.close()

    @R.part(5)
    def no_waiting():
        for how in ("a touch on the cloth", "a key"):
            a = maker()
            go, _ = released(a)
            s = held(a, go["post"], **PHONE)
            s.go()
            s.pg.evaluate(LOOK, [20, 70])
            paper = s.pg.evaluate(BOX, ".post-page [data-skribl-inline]")
            if how == "a key":
                s.pg.keyboard.press("Enter")
            else:
                s.pg.touchscreen.tap(paper[0] + 90, paper[1] + 120)
            f = watch(s, 20, 130)
            check(f"{how}, and it is off at once", not f[0]["covered"] and next(x["t"] for x in f if not x["cloth"]) <= 760 and next(x["t"] for x in f if x["played"] > 0) < 2500, json.dumps({"gone": next((x["t"] for x in f if not x["cloth"]), None)}))
            s.close()
        for what, url, most in (("its picture", "**/cloth-*.webp*", 2600), ("his picture", "**/him.webp*", 2600), ("its script", "**/cloth.js*", 4200)):
            for late in (False, True):
                if late and what == "its script":
                    continue
                a = maker()
                go, _ = released(a, lines=GRID)
                s = See(b, a, before=lambda s, u=url, w=late: s.ctx.route(u, (lambda r: None) if w else (lambda r: r.abort())), **PHONE)
                s.pg.goto(f"{BASE}/p/{go['post']}{NOTE}", wait_until="domcontentloaded")
                s.pg.wait_for_timeout(most)
                paper = s.pg.evaluate(BOX, ".post-page [data-skribl-inline]")
                got = s.pg.evaluate("() => { const p = document.querySelector('.post-page [data-skribl-inline]'); return [document.querySelectorAll('.cloth-window').length, p._skriblInline.state().elapsedMs, getComputedStyle(p.firstElementChild).visibility]; }")
                check(f"{what} {'only ever on its way' if late else 'never coming'}: the piece is there all the same, and draws itself", got[0] == 0 and got[1] > 0 and got[2] == "visible", json.dumps([got, paper]))
                s.ctx.unroute_all(behavior="ignoreErrors")
                s.close()
        a = maker()
        go, _ = released(a)
        s = held(a, go["post"], **PHONE, reduced_motion="reduce")
        s.go()
        f = watch(s, 20, 120)[1:]
        ups = {x["up"] for x in f if x["cloth"] and x["covered"]}
        check("with no motion wanted he holds it, still, and they go as a fade", len(ups) == 1 and min(ups) > 60 and all(x["y"] == 0 for x in f if x["cloth"]) and 1000 < next(x["t"] for x in f if not x["cloth"]) < 2100, json.dumps({"up": sorted(ups), "gone": next((x["t"] for x in f if not x["cloth"]), None)}))
        s.close()

    b.close()

R.end(6)
