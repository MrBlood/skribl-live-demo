#!/usr/bin/env python3
"""THE TIDE, one of the ways a drawing's words can come once its maker's name is touched (lib/tide.js; skribl/bloobs.py COMES; the owner's yes of Dec 28). What is
any way's (kept and told, a file that does not come, words written out again, more of them than their paper holds) is verify_ways.py's, and what is any name's
verify_signed.py's.

  1. on a paper: it begins as the drawing that was there, rises to the head of it, and goes out from the words, on a paper washed clean; nothing flickers as
     it lands; and the same way back, to the pixel.
  2. on any drawing: a photo, dark paper, a tall one: no thin grey on it, and the name reads all the way, its ink turning as the water passes it.
  3. touched on the way, the tide turns: from the drawing, and from the words.
  4. in full screen it is one sea, from edge to edge of the glass, with no seam at the paper; and nothing of it is left behind.
  5. no motion wanted; and its ink's first stir, a wave at the foot.
  6. the page a link opens.
  7. the Post sheet: a small picture of it, shown as it is pressed, kept, and posted.
  8. no page error.

TIDE_ONLY=<n>[,<m>] runs those parts (calibration). TIDE_ENGINE=webkit asks another engine.
"""
import io
import json
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from namesite import (AT, Asks, BASE, HOUSE, Image, NIGHT, OWN, PAPER, PHONE, POEM, Pen, Rows, See, TALL, at_scale, contrast, drawing, held, light, line,  # noqa: E402
                      on, owner, photo, post, rgb, shade, sync_playwright, unlike, waits)

rows = Rows("TIDE", __file__)
part, check = rows.part, rows.check
mine = rows.engine == "chromium"      # (another engine is only told its scale: at_scale)
DESK = dict(viewport={"width": 900, "height": 620})


def sea(im, x=0.5):
    """How far down a picture the water begins, in shares of it, in the column at `x`; 1, there is none."""
    c = im.convert("RGB")
    col = [c.getpixel((round(x * (c.width - 1)), y)) for y in range(c.height)]
    wet = [b_ - r > 90 and b_ - g > 105 for r, g, b_ in col]
    for y in range(len(wet)):
        if sum(wet[y:y + 14]) >= 13 and sum(wet[y:]) > .8 * (len(wet) - y):
            return round(y / len(wet), 3)
    return 1.0


def flat(im, ground, leave):
    """How much of a picture is anything but its bare ground, in a hundredth of it, but for what is in the boxes `leave` (shares of it)."""
    c, n, far = im.convert("RGB").resize((160, round(160 * im.height / im.width))), 0, 0
    for y in range(2, c.height - 2):
        for x in range(2, c.width - 2):
            if any(l_ <= x / c.width <= r and t <= y / c.height <= b_ for l_, t, r, b_ in leave):
                continue
            n += 1
            far += max(abs(p - q) for p, q in zip(c.getpixel((x, y)), ground)) > 14
    return round(100 * far / n, 2)


# The name's ink and the hair of ground round it, as they are painted now.
INKS = "() => { const e = T.querySelector('.edge path'); return [getComputedStyle(T).color, getComputedStyle(e).stroke]; }"

with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    pen = Pen(b)
    poem = pen.write(POEM, {"style": "script", "size": .058})
    tide = {**poem, "comes": "tide"}
    long_ = {**pen.write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL), "comes": "tide"}      # (written on the paper it is on, as the Pad has it)
    A, a_sid = post("The tide.", tide)
    NAME, PILL = (.7, .8, 1, 1), (.36, .34, .64, .66)      # (its Play, in the middle, which steps aside)

    @part(1)
    def _():
        first, back_ = {}, {}
        for scale in (2, 3, 1.25):
            fine, own = at_scale(pw, scale, rows.engine)
            s = See(fine, **own).page(A).end()
            s.pg.wait_for_timeout(300)
            was = s.shot()
            held(s, 0)
            start = s.shot()
            first[str(scale)] = [unlike(was, start, leave=PILL), shade(was, start, leave=PILL)]
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.press("skribl")
            s.pg.wait_for_timeout(300)
            back_[str(scale)] = unlike(was, s.shot())
            s.close()
            fine.close()
        check("it begins as the drawing that was there, and goes back to it, to the pixel", all(v[0] < (.1 if mine else .3) and v[1] < .4 for v in first.values()) and max(back_.values()) < .05, json.dumps([first, back_]))
        fine, own = at_scale(pw, 2, rows.engine)
        s = See(fine, **own).page(A).end()
        s.pg.wait_for_timeout(300)
        held(s, 0)
        at = [sea(s.shot())] + [sea(on(s, 176).shot()) for _ in range(15)]
        top, rose, fell = at.index(min(at)), at[:at.index(min(at)) + 1], at[at.index(min(at)):]
        check("...the water comes in from the foot of the paper to its head, and goes out again, never a jump and never back", at[0] > .9 and min(at) < .06 and at[-1] > .97 and all(y <= x + .03 for x, y in zip(rose, rose[1:])) and all(y >= x - .03 for x, y in zip(fell, fell[1:]))
              and max(abs(x - y) for x, y in zip(at, at[1:])) < .34 and 5 <= top <= 9, json.dumps(at))
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        there = s.shot()
        lines = s.run("() => { const c = W.box.getBoundingClientRect(), p = W.view.firstElementChild.getBoundingClientRect(), L = W.laid, k = p.width / L.page[0]; let l = 1e9, t = 1e9, r = 0, b = 0; L.strokes.forEach((q) => q.pts.forEach((p_) => { l = Math.min(l, p_.x); t = Math.min(t, p_.y); r = Math.max(r, p_.x); b = Math.max(b, p_.y); })); return [(l * k + p.left - c.left) / c.width - .02, (t * k + p.top - c.top) / c.height - .03, (r * k + p.left - c.left) / c.width + .02, (b * k + p.top - c.top) / c.height + .03]; }")
        clean = [flat(there, (246, 242, 234), [lines, NAME]), s.run("() => E.querySelectorAll('.skribl-words-trace, .skribl-lift').length"), s.run("() => W.laid.strokes[0].color")]
        check("...and the words are on a paper washed clean, in their own ink", clean[0] < .3 and clean[1] == 0 and clean[2] != "#f8f3ff", json.dumps([clean, lines]))
        s.press("skribl")
        s.pg.evaluate("() => { HOLD = true; }")
        s.press()
        s.until("!!E.querySelector('.skribl-lift')")
        on(s, 2656)
        dips = [unlike(there, s.shot(), 36)]      # (the water out of sight, and it has not landed yet)
        s.pg.evaluate("() => { for (let i = 0; i < 6; i++) frame(16); }")
        for _k in range(5):
            dips.append(unlike(there, s.shot(), 36))
            s.pg.wait_for_timeout(30)
            s.pg.evaluate("() => frame(16)")
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        check("...nothing on it goes out, or lights up, as it lands", max(dips) < (.15 if mine else .6), json.dumps(dips))
        ms = []
        for to in ("skribl", "bloob"):
            t = s.pg.evaluate("() => performance.now()")
            s.press(to)
            ms.append(round(s.pg.evaluate("() => performance.now()") - t))
        s.close()
        fine.close()
        check("...in under three seconds, there and back", all(2500 < m < 3700 for m in ms), json.dumps(ms))

    @part(2)
    def _():
        saw, thin = {}, {}
        for name, kw in (("paper", {}), ("a photo", dict(photo=photo((150, 120, 96)))), ("dark paper", dict(ground=NIGHT, lines=[line("#fff4d6", (.1, .3), (.9, .3))])), ("a tall one", dict(size=TALL))):
            pid, _s = post("The tide on " + name, long_ if "size" in kw else tide, **kw)
            s = See(b, **PHONE).page(pid).end()
            s.pg.wait_for_timeout(300)
            box = s.run("() => { const n = T.querySelector('svg').getBoundingClientRect(), f = E.getBoundingClientRect(); return [(n.top - f.top) / f.height, (n.bottom - f.top) / f.height]; }")
            held(s, 0)
            least, seen, greys = 99, set(), 0
            for _k in range(17):
                on(s, 160)
                s.pg.wait_for_timeout(130)      # (its ink has turned)
                if not s.run("() => !!E.querySelector('.skribl-lift')"):
                    break
                im, (ink, hair) = s.shot(), s.run(INKS)
                level = sea(im, .3)
                least = min(least, contrast(rgb(ink), rgb(hair)))
                if level < box[0] - .06:
                    seen.add(("under", ink))
                elif level > box[1] + .06:
                    seen.add(("over", ink))
                if name == "dark paper" and _k > 8:      # (as it goes out, the drawing under it no more: a grey is light with no colour in it)
                    greys = max(greys, sum(1 for p in im.convert("RGB").resize((90, 66)).getdata() if 75 < max(p) < 205 and max(p) - min(p) < 27))
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(300)
            saw[name] = [round(least, 1), sorted(seen)]
            thin[name] = greys
            s.close()
        check("the name reads all the way, 4.5 to 1 or more against the hair of ground round it", all(v[0] >= 4.5 for v in saw.values()), json.dumps(saw))
        check("...its ink is the pale one while the water is over it, on whatever paper", all([i for w, i in v[1] if w == "under"] == ["rgb(217, 204, 255)"] for v in saw.values()), json.dumps(saw))
        check("...and on dark paper what is thin of the water is violet, never grey", thin["dark paper"] < 60, json.dumps(thin))

    @part(3)
    def _():
        s = See(b, **PHONE).page(A).end()
        s.pg.wait_for_timeout(200)
        was = s.shot()
        up = sea(held(s, 700).shot())
        s.press()
        a, c = sea(on(s, 32).shot()), sea(on(s, 320).shot())
        s.press()
        d = sea(on(s, 420).shot())
        n = s.run("() => LIFTS.length")
        s.press()
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.pg.wait_for_timeout(300)
        z = [up, a, c, d, unlike(was, s.shot()), n == s.run("() => LIFTS.length")]
        check("touched on the way the tide turns where it is, and again, one tide all along; and ends as the drawing it was", abs(a - up) < .08 and c > a + .05 and d < c - .04 and z[4] < .15 and z[5], json.dumps(z))
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        was = s.shot()
        held(s, 900)
        s.press()
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        z = [unlike(was, s.shot()), s.run("() => E.querySelectorAll('.skribl-lift').length")]
        s.press("skribl")
        s.close()
        check("...and from the words, they are the words again as they were", z[0] < .15 and z[1] == 0, json.dumps(z))

    @part(4)
    def _():
        SEAM = """() => { const st = E.closest('.skribl-post-stage'), a = st.getBoundingClientRect(), b = E.getBoundingClientRect(); return { a: [a.left, a.top, a.width, a.height], b: [b.left, b.top, b.width, b.height], sea: !!st._sky, all: [...st.querySelectorAll('canvas')].filter((c) => c.parentElement === st).length }; }"""
        for name, kw, size in (("a phone, a wide one", PHONE, None), ("a desk, a tall one", DESK, TALL)):
            pid = A if size is None else post("The tide, tall.", long_, size=size)[0]
            s = See(b, **kw).page(pid).end()
            s.pg.locator(".post-page [aria-label*='ull screen']").first.click()
            s.until("E.classList.contains('is-immersive')")
            s.run("() => { E.closest('.skribl-post-stage').classList.add('chrome-asleep'); }")
            s.pg.wait_for_timeout(500)
            held(s, 0)
            gaps, levels = [], []
            for _k in range(12):
                on(s, 200)
                z = s.run(SEAM)
                if not s.run("() => !!E.querySelector('.skribl-lift')"):
                    break
                im = Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")
                k = im.width / z["a"][2]
                at = lambda x, y: im.getpixel((min(im.width - 1, max(0, round((x - z["a"][0]) * k))), min(im.height - 1, max(0, round((y - z["a"][1]) * k)))))  # noqa: B023, E731
                l_, t, w, h = z["b"]
                # (Either side of each edge of the paper that is inside the screen, a few px apart: where the water's own line does not pass between.)
                if size is None:
                    pairs = [(at(l_ + w * f, t - 3), at(l_ + w * f, t + 3)) for f in (.12, .5, .88)] + [(at(l_ + w * f, t + h - 3), at(l_ + w * f, t + h + 3)) for f in (.12, .4)]
                else:
                    pairs = [(at(x - 3, t + h * f), at(x + 3, t + h * f)) for x in (l_, l_ + w) for f in (.1, .3, .5, .7)]
                gaps += [max(abs(p - q) for p, q in zip(*x)) for x in pairs]
                levels.append(sea(im, .03))
            s.pg.evaluate("() => letGo()")
            s.lands("bloob")
            s.pg.wait_for_timeout(300)
            left = s.run(SEAM)
            gaps.sort()
            # (A crest that is just then between the two of a pair is no seam: a few of them may.)
            check(f"in full screen it is one sea, with no seam at the paper ({name}), and nothing of it is left", len(gaps) > 40 and gaps[int(len(gaps) * .9)] <= 6 and min(levels) < .05 and levels[0] > .5 and not left["sea"] and left["all"] == 0, json.dumps([gaps[int(len(gaps) * .9)], gaps[-6:], levels, left]))
            held(s, 700)
            s.run("() => E.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }))")
            s.until("!E.classList.contains('is-immersive')")
            s.pg.evaluate("() => letGo()")
            s.lands("skribl")
            s.pg.wait_for_timeout(400)
            z = s.pg.evaluate("() => [...document.querySelectorAll('canvas')].filter((c) => c.parentElement && c.parentElement._sky === c).length")
            s.close()
            check("...left on its way, it ends on the paper alone", z == 0, json.dumps(z))

    @part(5)
    def _():
        s = See(b, reduced_motion="reduce", **PHONE).page(A)
        s.run("() => L.load().then(() => L.seek(1e9))")
        s.pg.wait_for_timeout(300)
        was = s.shot()
        s.run("() => { window.FLEW = 0; new MutationObserver((l) => l.forEach((m) => m.addedNodes.forEach((n) => { if (n.classList && n.classList.contains('skribl-lift')) FLEW++; }))).observe(E, { childList: true, subtree: true }); }")
        s.press()
        s.until("T._two.side() === 'bloob'")
        s.pg.wait_for_timeout(400)
        z = [s.run("() => E.querySelectorAll('.skribl-words-trace').length + FLEW"), sea(s.shot()), light(s.shot())]
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("where no motion is wanted there is no water: the words are there on a clean paper, and the drawing again", z[0] == 0 and z[1] == 1 and z[2] > 220 and z[3] < .1, json.dumps(z))
        s = See(b, **PHONE).page(A)
        s.pg.evaluate("() => { window.__lap = []; }")
        s.end(calm=False)
        s.until("!!E.querySelector('.skribl-lift')", timeout=6000)
        low = 1.0
        for _k in range(14):
            low = min(low, sea(s.shot(), .3))
            s.pg.wait_for_timeout(60)
        s.until("!E.querySelector('.skribl-lift')")
        s.close()
        check("as it is signed a wave laps at its foot, once, and no higher than its name", .74 < low < .97, json.dumps(low))

    @part(6)
    def _():
        s = See(b, **PHONE).link(a_sid)
        s.pg.wait_for_timeout(400)
        s.run("() => { const b_ = document.getElementById('playerPlayBtn'); if (b_.getAttribute('aria-label') === 'Pause') b_.click(); }")
        s.pg.wait_for_timeout(500)
        was = s.shot()
        held(s, 700)
        mid = sea(s.shot())
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(400)
        z = [mid, sea(s.shot()), light(s.shot())]
        s.press("skribl")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("on the page a link opens too, there and back", .1 < z[0] < .9 and z[1] == 1 and z[2] > 215 and z[3] < .3, json.dumps(z))

    @part(7)
    def _():
        payload = {k: v for k, v in drawing(HOUSE).items() if not k.startswith("thumb")}
        s = See(b, **PHONE)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        s.pg.evaluate("(p) => { loadSkribl(p); }", {**payload, "bloob": {k: v for k, v in poem.items() if k != "as"}})
        s.pg.wait_for_function("() => (window.bloob || bloob).kept()")
        s.pg.locator("#postBtn").tap()
        s.pg.wait_for_function("() => { const n = document.getElementById('postName'); return n && !n.hidden && n.getBoundingClientRect().width > 0; }")
        s.pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)")
        s.pg.wait_for_timeout(500)
        pic = lambda sel: Image.open(io.BytesIO(s.pg.locator(sel).screenshot())).convert("RGB")  # noqa: E731
        tile = sea(pic('#postComes [data-comes="tide"] .post-comes-pic'))
        says = s.pg.locator('#postComes [data-comes="tide"]').text_content().strip()
        s.pg.locator('#postComes [data-comes="tide"]').tap()
        s.pg.wait_for_function("() => !!document.querySelector('#postPreview .skribl-lift')")
        s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
        s.pg.wait_for_timeout(300)
        z = [tile, says, s.pg.evaluate("() => (window.bloob || bloob).comes()"), s.pg.evaluate("() => document.querySelector('#postComes [data-hint]').textContent"), sea(pic("#postPreview")), light(pic("#postPreview"))]
        check("the Post sheet has a small picture of it, the water half way up this drawing; pressed, it is shown, and is what is kept", .2 < z[0] < .75 and z[1] == "Tide" and z[2] == "tide" and "water" in z[3] and z[4] == 1 and z[5] > 215, json.dumps(z))
        s.pg.locator("#postSubmitBtn").tap()
        s.pg.wait_for_url("**/p/**", timeout=20000)
        pid = s.pg.url.split("/p/")[1].split("#")[0].split("?")[0]
        s.close()
        sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]
        got = (Asks(owner).c.get(f"/s/{sid}/bloob.json", base_url=BASE).get_json() or {}).get("comes")
        check("...and posted, that is how they come", got == "tide", json.dumps(got))

    pen.close()
    b.close()

rows.end(8)
