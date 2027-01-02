#!/usr/bin/env python3
"""HOW A DRAWING'S WORDS COME, once its maker's name is touched, where their maker picked another way than the drawing's own ink (skribl/bloobs.py COMES;
lib/evening.js; the owner's yes to six of them, Dec 28, evening first). The ink's own way, and all that is any way's (a touch turned round, a drawing slow to
come, a wrapped one), is verify_signed.py's.

  1. what is kept: one of the ways there are, with the words, told to whoever may read them and to nobody else; kept by a draft and by a drawing changed.
  2. evening on a paper: it begins as the drawing that was there, gets dark, and ends with the words where they lie; nothing flickers as it lands; it goes
     back to the drawing to the pixel, and sooner.
  3. on any drawing: a photo, dark paper, a tall one: the words read over all of it, and what was drawn is still to be seen.
  4. touched on the way.
  5. the name on it, by day and by night.
  6. in full screen the sky goes on to the screen's edges, with no edge of its own at the paper's; and what if it is left, or taken, with the words up.
  7. no motion wanted; and a way whose file does not come.
  8. the words written out again under the stars; and more of them than their paper holds.
  9. the page a link opens.
 10. the Post sheet: their name on its picture, each way a small picture of this drawing and these words, the one that is pressed shown, kept, and posted.
 11. no page error, and nothing the page's own policy refused.

WAYS_ONLY=<n>[,<m>] runs those parts (calibration). WAYS_ENGINE=webkit asks another engine.
"""
import contextlib
import io
import json
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from namesite import (AT, Asks, BASE, HOUSE, INK, Image, NIGHT, OWN, PAPER, PHONE, POEM, Pen, RED, Rows, See, TALL, VIOLET, WIDE, at_scale, contrast, drawing,  # noqa: E402
                      held, juno, landing, light, line, on, owner, photo, post, rgb, shade, sync_playwright, unlike, waits)
import nameless  # noqa: E402
import browsing  # noqa: E402

rows = Rows("WAYS", __file__)
part, check = rows.part, rows.check
comes_of = lambda pid, who=owner: (Asks(who).c.get(f"/s/{pid}/bloob.json", base_url=BASE).get_json() or {}).get("comes")  # noqa: E731
hue = lambda c: [int(c[i:i + 2], 16) for i in (1, 3, 5)] if c.startswith("#") else rgb(c)  # noqa: E731
# (The least of it, but for one point in a hundred: a speck of a star that is nobody's.)
least = lambda ink, under: round(sorted(contrast(hue(ink), u) for u in under)[len(under) // 100], 2) if len(under) > 60 else 0  # noqa: E731
# Under each point of the words' own ink, what is painted there without it: the night, and what is drawn in it. And what a word's own ink is.
UNDER = """() => { const c = E.querySelector('.skribl-words-trace'), L = W.laid, k = c.width / L.page[0], g = c.getContext('2d'), out = [];
  L.strokes.forEach((q) => q.pts.forEach((p, i) => { if (i % 3 || p.y * k >= c.height || p.y < 0) return; out.push([...g.getImageData(Math.round(p.x * k), Math.round(p.y * k), 1, 1).data].slice(0, 3)); }));
  return [out, L.strokes[0].color, L.strokes.every((q) => q.color === L.strokes[0].color)]; }"""

# Of the lines of the writing that are in sight, how many begin at a star: on the flight (`q` its canvas) or on what is under the words.
STARS = """(q, top) => { const c = E.querySelector(q), L = LIFTS[LIFTS.length - 1].words, k = c.width / L.page[0], g = c.getContext('2d'), long = (s) => s.pts.reduce((n, p, i) => n + (i ? Math.hypot(p.x - s.pts[i - 1].x, p.y - s.pts[i - 1].y) : 0), 0);
  const all = L.strokes.filter((s) => long(s) > .16 * L.cap).map((s) => [s.pts[0].x * k, (s.pts[0].y - top) * k]).filter(([x, y]) => y > 4 && y < c.height - 4); return all.length ? all.filter(([x, y]) => Math.min(...g.getImageData(Math.round(x), Math.round(y), 1, 1).data.slice(0, 3)) > 205).length / all.length : -1; }"""

with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    pen = Pen(b)
    poem = pen.write(POEM, {"style": "script", "size": .058})
    eve = {**poem, "comes": "evening"}
    A, a_sid = post("Come round.", eve)

    @part(1)
    def _():
        I_, i_sid = post("In its own ink.", poem)
        X_, x_sid = post("Some other way.", {**poem, "comes": "../evening"})
        Y_, y_sid = post("No way at all.", {**poem, "comes": ["evening"]})
        got = {"evening": comes_of(a_sid), "ink": comes_of(i_sid), "not one of them": comes_of(x_sid), "not a word": comes_of(y_sid)}
        check("the way their maker picked is kept with the words, and nothing that is not one", got == {"evening": "evening", "ink": None, "not one of them": None, "not a word": None}, json.dumps(got))
        me = Asks(juno).post("/posts", {"words": "Mine alone.", "payload": {**drawing(), "bloob": {**eve, "for": "me"}}})
        sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (me["post"],)).fetchone()[0]
        told = {"its maker": comes_of(sid, juno), "somebody else": Asks(owner).c.get(f"/s/{sid}/bloob.json", base_url=BASE).status_code, "nobody": comes_of(a_sid, None)}
        check("...told to whoever may read them, and to nobody else", told == {"its maker": "evening", "somebody else": 404, "nobody": "evening"}, json.dumps(told))

    @part(2)
    def _():
        # (To the pixel, on a screen as fine as a phone's and on a desk's: a browser that is itself at that scale.)
        PILL, first = (.36, .34, .64, .66), {}      # (its Play, in the middle, which steps aside)
        for scale in (2, 3, 1.25):
            fine, own = at_scale(pw, scale, rows.engine)
            s = See(fine, **own).page(A).end()
            s.pg.wait_for_timeout(250)
            was = s.shot()
            held(s, 0)
            start = s.shot()
            first[scale] = unlike(was, start, leave=PILL)
            first[f"{scale}, all over"] = shade(was, start, leave=PILL) / 10      # (a shade of a shade, which no one place would show)
            s.pg.evaluate("() => letGo()")
            s.lands("bloob").press("skribl")
            s.pg.wait_for_timeout(300)
            first[f"{scale}, back"] = unlike(was, s.shot())
            s.close()
            fine.close()
        check("evening: it begins as the drawing that was there, and goes back to it, to the pixel", max(first.values()) < (.1 if rows.engine == "chromium" else .25), json.dumps(first))      # (another engine is only told its scale: at_scale)
        s = See(b, **PHONE).page(A).end()
        s.pg.wait_for_timeout(250)
        was = s.shot()
        held(s, 0)
        seen = []
        for ms in (400, 400, 400, 400, 500):
            seen.append(light(on(s, ms).shot()))
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(250)
        there = s.shot()
        at = s.run("() => { const p = [...W.laid.strokes].map((q) => q.pts[q.pts.length >> 1]); return p.map((q) => [q.x / W.laid.page[0], q.y / W.laid.page[1]]); }")
        on_ink = sum(sum(there.getpixel((min(there.width - 1, round(x * there.width)), min(there.height - 1, round(y * there.height))))) > 540 for x, y in at) / len(at)
        check("...it gets dark, a little at a time, and stays so", light(was) > 200 and all(p > q for p, q in zip([light(was) + 1, *seen], seen)) and seen[-1] < 60 and light(there) < 60, json.dumps([light(was), seen, light(there)]))
        check("...and the words are there where they lie, written in light", on_ink > .93, round(on_ink, 3))
        # As it lands: the brightest there is, at every frame from a little before to a little after.
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        back = s.shot()
        check("...going back there is no night left on it", unlike(was, back) < .15 and not s.run("() => !!E.querySelector('.skribl-words-trace, .skribl-lift')"), unlike(was, back))
        s.run("() => { LIFTS.length = 0; S.length = 0; }")
        s.press("bloob")
        went = s.run("() => [S[0][0], S[S.length - 1][0]]")
        s.run("() => { S.length = 0; }")
        s.press("skribl")
        came = s.run("() => [S[0][0], S[S.length - 1][0]]")
        ms = [went[1] - went[0], came[1] - came[0]]
        check("...in three seconds, and back in two", 2700 < ms[0] < 3900 and 1500 < ms[1] < 2500, json.dumps([round(m) for m in ms]))
        s.pg.evaluate("() => { HOLD = true; }")
        s.press()
        s.until("!!E.querySelector('.skribl-lift')")
        # ITS BOX'S GROUND KEEPS TIME WITH IT: how far its color is, at seventeen moments on the way, from the sky's at that one.
        late = []
        for _ in range(17):
            on(s, 100)
            late.append(s.run("""() => { const k = S[S.length - 1][1], num = (t) => [...t.matchAll(/rgb\\((\\d+), ?(\\d+), ?(\\d+)\\)/g)].flatMap((m) => m.slice(1).map(Number)),
              a = num(E.style.backgroundImage), b = num(SkriblWays.evening.edge(k, SkriblInkLift.own.rgba(LIFTS[LIFTS.length - 1].ground))); return [+k.toFixed(3), !b.length ? a.length : a.length !== b.length ? 255 : Math.max(...a.map((v, i) => Math.abs(v - b[i])))]; }"""))
        # (It is all but night, and not a word is written: most of the stars are out.)
        lit = s.run(STARS, ".skribl-lift canvas", 0)
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        # (Its last moment, painted by itself: the night, the words, and nothing more.)
        gone = s.run("""() => { const o = LIFTS[LIFTS.length - 1], d = document.createElement('div'), w = 736, h = 552, n = SkriblWays.evening.dress(o, d, w, h), read = (c) => c.getContext('2d').getImageData(0, 0, w, h).data;
          for (const s of [.2, .6, .8, .95, 1]) n.put(s); const a = read(d.firstElementChild), u = n.rest(), g = u.getContext('2d'); g.setTransform(w / o.size[0], 0, 0, w / o.size[0], 0, 0); SkriblBloobWatch.paint(g, o.words, 0, Infinity);
          const b = read(u); let m = 0; for (let i = 0; i < a.length; i += 4) if (Math.abs(a[i] - b[i]) > 60) m++; return m; }""")
        # ITS BOX KEEPS A PIXEL ROUND IT, which is the sky too, hour by hour (Jan 1: a light frame stood round the night): beside what is painted just inside, at its head, its side and its foot.
        edge = s.run("""() => { const o = LIFTS[LIFTS.length - 1], d = document.createElement('div'), w = 736, h = 552, n = SkriblWays.evening.dress(o, d, w, h), p = SkriblInkLift.own.rgba(o.ground), out = {};
          for (const s of [.08, .2, .3, .4, .5, .7, 1]) { n.put(s); const x = d.firstElementChild.getContext('2d'), at = (X, Y) => [...x.getImageData(X, Y, 1, 1).data].slice(0, 3), e = [...SkriblWays.evening.edge(s, p).matchAll(/rgb\\((\\d+),(\\d+),(\\d+)\\)/g)].flatMap((m) => m.slice(1).map(Number));
            out[s] = [at(w * .31, 1), at(1, h * .56), at(w * .31, h - 2)].map((c, i) => Math.max(...c.map((v, j) => Math.abs(v - e[i * 3 + j])))); }
          return out; }""")
        s.press("skribl")
        check("...and its box's own edge is the sky beside it at every hour", all(max(v) <= 12 for v in edge.values()) and s.run("() => E.style.backgroundImage + E.style.borderColor") == "", json.dumps(edge))
        check("...and keeps time with it on the way", late[-1][0] > late[0][0] + .3 and max(v for _k, v in late) <= 30, json.dumps(late))
        check("...a star comes out for each line of the writing, and goes out as it is written: none is left at the end", lit > .6 and gone < 60, json.dumps([lit, gone]))
        s.close()
        fine, own = at_scale(pw, 2, rows.engine)
        s = See(fine, **own).page(A).end().press("bloob")
        s.pg.wait_for_timeout(400)
        there = s.shot()
        s.press("skribl")
        held(s, 3060)
        dips = landing(s, there)
        s.close()
        fine.close()
        check("...nothing on it goes out, or lights up, as it lands", max(dips) < (.03 if rows.engine == "chromium" else 1.2), json.dumps(dips))

    @part(3)
    def _():
        got, shapes, seen = {}, {}, {}
        for name, kw in (("paper", {}), ("photo", dict(photo=photo((150, 120, 96), (244, 236, 226)))), ("a bright photo", dict(photo=photo((236, 226, 214)), lines=[line("#ffffff", (.2, .3), (.4, .2), (.6, .34))])), ("a photo on dark paper", dict(photo=photo((120, 96, 80), (244, 236, 226)), ground=NIGHT, lines=[line("#ffffff", (.2, .3), (.4, .2), (.6, .34))])), ("dark paper", dict(ground=NIGHT, lines=[line("#fff4d6", (.06, .3), (.94, .3), size=60), line("#8f7bff", (.1, .52), (.9, .52), size=60)])), ("pink paper", dict(ground="#ffc9d8")), ("red ink", dict(lines=[line(RED, (.05, .28), (.95, .28), size=40), line(VIOLET, (.05, .5), (.95, .5), size=40), line("#ffd400", (.05, .7), (.95, .7), size=40)]))):
            pid, _s = post(name, eve, **kw)
            s = See(b, **PHONE).page(pid).end().press("bloob")
            under, ink, one = s.run(UNDER)
            got[name] = least(ink, under)
            # What was drawn is still there: along its own lines it is not what is beside them.
            shapes[name] = s.run("""() => { const c = E.querySelector('.skribl-words-trace'), g = c.getContext('2d', { willReadFrequently: true }), o = LIFTS[LIFTS.length - 1], q = o.lines[0].pts, k = c.width / o.size[0], w = q[0].size, d = [];
              for (let i = 6; i < q.length - 6; i += 3) { const a = g.getImageData(Math.round(q[i].x * k), Math.round(q[i].y * k), 1, 1).data, b = g.getImageData(Math.round(q[i].x * k), Math.round((q[i].y + w * .5 + 9) * k), 1, 1).data; d.push(Math.abs(a[0] - b[0]) + Math.abs(a[1] - b[1]) + Math.abs(a[2] - b[2])); } d.sort((x, y) => x - y); return d[d.length >> 1]; }""")
            if "photo" in name:      # (what is in it: a light corner, and the rest of it)
                seen[name] = s.run("""() => { const c = E.querySelector('.skribl-words-trace'), g = c.getContext('2d', { willReadFrequently: true }), at = (x, y) => { const d = g.getImageData(Math.round(c.width * x), Math.round(c.height * y), 12, 12).data; let n = 0; for (let i = 0; i < d.length; i += 4) n += d[i] + d[i + 1] + d[i + 2]; return n * 4 / d.length; }; return [at(.8, .84), at(.6, .84)].map(Math.round); }""")
            s.close()
        check("a photo is still to be seen in the dark, on whatever paper it lies", all(v[0] > 40 and (k == "a bright photo" or v[0] > v[1] * 1.4) for k, v in seen.items()) and len(seen) == 3, json.dumps(seen))
        check("the words read over whatever is under them, on any drawing: 4.5 to 1 at the least of it", all(v >= 4.5 for v in got.values()), json.dumps(got))
        check("...and what was drawn is there still, to be seen in the dark", all(v >= 18 for k, v in shapes.items() if "photo" not in k), json.dumps(shapes))
        pid, _s = post("A tall one.", {**pen.write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL), "comes": "evening"}, size=TALL)
        s = See(b, **PHONE).page(pid).end()
        was = s.shot()
        s.press("bloob")
        dark = s.shot()
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        back = unlike(was, s.shot())
        s.close()
        check("a tall one too, there and back", light(dark) < 60 and back < .15, json.dumps([light(dark), back]))

    @part(4)
    def _():
        s = See(b, **PHONE).page(A).end()
        s.pg.wait_for_timeout(200)
        was = s.shot()
        held(s, 1500)
        half = light(s.shot())
        s.press()
        lifts = s.run("() => LIFTS.length")
        a = light(on(s, 32).shot())
        c = light(on(s, 400).shot())
        s.press()
        d = light(on(s, 500).shot())
        s.press()
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.pg.wait_for_timeout(300)
        back = unlike(was, s.shot())
        n = s.run("() => LIFTS.length")
        s.close()
        check("touched on the way it turns round where it is, and again, one flight all along; and ends as the drawing it was", abs(a - half) < 8 and c > a + 6 and d < c - 3 and n == lifts and back < .15, json.dumps([half, a, c, d, lifts, n, back]))
        s = See(b, **PHONE).page(A).end().press("bloob")
        s.pg.wait_for_timeout(300)
        was = s.shot()
        held(s, 900)
        s.press()
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(300)
        same = [unlike(was, s.shot()), s.run("() => E.querySelectorAll('.skribl-words-trace').length")]
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        same.append(s.run("() => E.querySelectorAll('.skribl-words-trace, .skribl-lift').length"))
        s.close()
        check("...touched to go back, and again half way: they are the words again as they were, the night under them, and they go back at the next", same[0] < .15 and same[1:] == [1, 0], json.dumps(same))

    @part(5)
    def _():
        inks, DAY = {}, {"paper": "rgb(93, 60, 224)", "photo": "rgb(217, 204, 255)", "dark": "rgb(217, 204, 255)"}
        for name, kw in (("paper", {}), ("photo", dict(photo=photo((150, 120, 96)))), ("dark", dict(ground=NIGHT, lines=[line("#fff4d6", (.1, .3), (.9, .3))]))):
            pid, _s = post("Named " + name, eve, **kw)
            s = See(b, **PHONE).page(pid).end()
            # (Waited for by name: a photo is under its drawing once it is unpacked, which on a busy machine is after the drawing is at its end.)
            with contextlib.suppress(Exception):
                s.until("getComputedStyle(T).color === '%s'" % DAY[name], timeout=8000)
            day = s.run("() => getComputedStyle(T).color")
            s.press("bloob")
            s.pg.wait_for_timeout(400)
            night = s.run("() => { const c = E.querySelector('.skribl-words-trace'), f = E.getBoundingClientRect(), r = T.querySelector('svg').getBoundingClientRect(), k = c.width / f.width, d = c.getContext('2d').getImageData((r.left - f.left) * k, (r.top - f.top) * k, r.width * k, r.height * k).data, m = [0, 0, 0]; for (let i = 0; i < d.length; i += 4) for (let j = 0; j < 3; j++) m[j] = Math.max(m[j], d[i + j]); return [getComputedStyle(T).color, m]; }")
            s.press("skribl")
            s.pg.wait_for_timeout(400)
            inks[name] = [day, night[0], round(contrast(rgb(night[0]), night[1]), 1), s.run("() => getComputedStyle(T).color")]
            s.close()
        check("the name is a light one by night, and reads on the lightest of what is under it; and by day it is as it was", all(v[1] == "rgb(217, 204, 255)" and v[2] >= 4.5 and v[3] == v[0] == DAY[k] for k, v in inks.items()), json.dumps(inks))

    @part(6)
    def _():
        # A stage as wide as the paper and taller: what is over it and under it, and the seam.
        SKY = """() => { const st = E.closest('.skribl-post-stage'), c = st._sky, b = E.getBoundingClientRect(), a = st.getBoundingClientRect(); if (!c) return null; const k = c.width / a.width, g = c.getContext('2d'), t = E.querySelector('.skribl-words-trace'), px = (x, y) => [...g.getImageData(Math.round((x - a.left) * k), Math.round((y - a.top) * k), 1, 1).data].slice(0, 3);
          const q = t && t.width / b.width, p = t && t.getContext('2d'), own = (x, y) => [...p.getImageData(Math.round((x - b.left) * q), Math.max(0, Math.min(t.height - 1, Math.round((y - b.top) * q))), 1, 1).data].slice(0, 3);
          const x = b.left + b.width * .02; return { whole: [Math.abs(c.getBoundingClientRect().width - a.width) < 1, Math.abs(c.getBoundingClientRect().height - a.height) < 1], room: [b.top - a.top, a.bottom - b.bottom], over: t && [px(x, b.top - 2), own(x, b.top + 1)], under: t && [px(x, b.bottom + 2), own(x, b.bottom - 2)], head: px(x, a.top + 3), foot: px(x, a.bottom - 3), under_it: st.firstElementChild === c }; }"""
        s = See(b, **PHONE).page(A).end()
        browsing.full_ready(s.pg)
        s.pg.locator(".post-page [aria-label*='ull screen']").first.tap()
        s.until("E.classList.contains('is-immersive')")
        s.pg.wait_for_timeout(500)
        none = s.run(SKY)
        s.press("bloob")
        s.pg.wait_for_timeout(400)
        z = s.run(SKY)
        gap = lambda p: max(abs(x - y) for x, y in zip(*p))  # noqa: E731
        check("in full screen the sky goes on over the paper's edges to the screen's, behind it, with no edge between the two", none is None and z and all(z["whole"]) and min(z["room"]) > 40 and z["under_it"] and gap(z["over"]) <= 5 and gap(z["under"]) <= 5 and sum(z["head"]) < sum(z["foot"]) < 330, json.dumps(z))
        s.pg.locator(".skribl-post-stage").tap(position={"x": 200, "y": 40})
        s.pg.wait_for_timeout(700)
        tone = s.run("() => { const st = E.closest('.skribl-post-stage'), v = (q) => { const e = st.querySelector(q); return e && getComputedStyle(e).color; }; return [getComputedStyle(st).backgroundColor, v('.own-words')]; }")
        check("...and what stands on it reads there: its words are light", contrast(rgb(tone[1]), rgb(tone[0])) >= 4.5 and sum(rgb(tone[1])) > 500, json.dumps(tone))
        s.run("() => E.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }))")
        s.until("!E.classList.contains('is-immersive')")
        s.pg.wait_for_timeout(500)
        left = [s.run("() => T._two.side()"), s.pg.evaluate("() => [...document.querySelectorAll('canvas')].filter((c) => c.parentElement && c.parentElement._sky === c).length"), light(s.shot())]
        again = s.run(UNDER)
        check("...left with the words up, the night is on the paper alone, and the words are there", left[0] == "bloob" and left[1] == 0 and left[2] < 60 and least(again[1], again[0]) >= 4.5, json.dumps(left))
        browsing.full_ready(s.pg)
        s.pg.locator(".post-page [aria-label*='ull screen']:visible").first.tap()
        s.until("E.classList.contains('is-immersive')")
        s.pg.wait_for_timeout(700)
        z = s.run(SKY)
        check("...taken again with them up, it is all night", bool(z) and gap(z["over"]) <= 5 and gap(z["under"]) <= 5, json.dumps(z))
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        gone = s.run(SKY)
        s.close()
        check("...and back to the drawing there is no sky anywhere", gone is None, json.dumps(gone))
        # GIVEN BACK ON ITS WAY, the night just coming: it ends on the paper in the page, and nothing of it is behind the post. (A patch of night stayed there, the player's own line dark on it, until Jan 2.)
        s = See(b, **PHONE).page(A).end()
        browsing.full_ready(s.pg)
        s.pg.locator(".post-page [aria-label*='ull screen']").first.tap()
        s.until("E.classList.contains('is-immersive')")
        s.pg.wait_for_timeout(500)
        held(s, 700)
        coming = s.run(SKY) is not None
        s.run("() => E.dispatchEvent(new CustomEvent('skribl:leavefull', { bubbles: true }))")
        s.until("!E.classList.contains('is-immersive')")
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.pg.wait_for_timeout(400)
        there, left = s.shot(), s.run("() => { const st = E.closest('.skribl-post-stage'); return [!!st._sky, [...st.children].filter((e) => e.nodeName === 'CANVAS').length]; }")
        s.press("skribl")
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        z = [coming, left, unlike(there, s.shot())]
        s.close()
        check("...given back while the night was coming, it is on the paper alone, as it would have come there", coming and left == [False, 0] and z[2] < .6, json.dumps(z))
        # On a computer the controls are up as it is pressed, and what lies under them is the drawing's own colours, on the drawing alone.
        T_, _t = post("Tall, in full.", {**pen.write("You can let go\nof almost\nanything.", {"style": "skribl", "size": .085}, TALL), "comes": "evening"}, size=TALL)
        s = See(b, viewport={"width": 900, "height": 620}).page(T_).end()
        browsing.full_ready(s.pg)
        s.pg.locator(".post-page [aria-label*='ull screen']").first.click()
        s.until("E.classList.contains('is-immersive') && !!document.querySelector('.player-bar.own-on')")
        s.pg.wait_for_timeout(500)
        held(s, 1500)
        s.pg.wait_for_timeout(400)
        im = Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")
        x = s.run("() => { const r = E.getBoundingClientRect(); return [r.left, r.right]; }")
        z = [max(abs(p - q) for p, q in zip(im.getpixel((round(e - 4), y)), im.getpixel((round(e + 4), y)))) for e in x for y in (400, 430, 445)]
        s.pg.evaluate("() => letGo()")
        s.lands("bloob")
        s.close()
        check("...nor is what lies under the controls a haze on it, on the way, the width of the paper", max(z) <= 6, json.dumps(z))

    @part(7)
    def _():
        s = See(b, reduced_motion="reduce", **PHONE).page(A)
        s.run("() => L.load().then(() => L.seek(1e9))")
        s.pg.wait_for_timeout(300)
        was = s.shot()
        s.press()
        s.until("T._two.side() === 'bloob'")
        s.pg.wait_for_timeout(400)
        under, ink, _one = s.run(UNDER)
        z = [s.run("() => S.length"), light(s.shot()), least(ink, under)]
        s.press()
        s.until("T._two.side() === 'skribl'")
        s.pg.wait_for_timeout(400)
        z.append(unlike(was, s.shot()))
        s.close()
        check("where no motion is wanted nothing flies: the night gives way to the day where it stands, and the words read on it", z[0] == 0 and z[1] < 60 and z[2] >= 4.5 and z[3] < .15, json.dumps(z))
        s = See(b, before=lambda s: s.pg.route("**/lib/evening.js*", lambda r: r.abort()), **PHONE).page(A).end()
        s.press("bloob")
        z = [light(s.shot()), s.run("() => W.box.querySelector('.bw-said').textContent"), s.run("() => LIFTS[LIFTS.length - 1].way")]
        s.close()
        check("a way whose file does not come loses nothing: the words come out of the ink", z[0] > 190 and z[1] == POEM and z[2] is None, json.dumps(z))
        s = See(b, **PHONE)
        s.page(post("In ink.", poem)[0]).end().press("bloob")
        z = [f for f in s.files if "evening" in f]
        s.close()
        check("...and nobody pays for one that is not there", z == [], json.dumps(z))

    @part(8)
    def _():
        s = See(b, **PHONE).page(A).end().press("bloob")
        s.pg.wait_for_timeout(300)
        there = s.shot()
        s.pg.evaluate("() => { HOLD = false; }")
        r = s.run("() => { const r = E.getBoundingClientRect(); return [r.left + r.width / 2, r.top + 14]; }")
        s.pg.touchscreen.tap(*r)
        s.until("P.state().state === 'playing'")
        s.pg.wait_for_timeout(500)
        half = s.shot()
        s.run("() => P.seek(P.state().totalMs)")
        s.pg.wait_for_timeout(400)
        end = s.shot()
        s.close()
        check("touched, they are written out again under the stars, in the same light", unlike(there, half) > .8 and light(half) < 60 and unlike(there, end) < .1, json.dumps([unlike(there, half), light(half), unlike(there, end)]))
        s = See(b, **PHONE).page(A).end().press("bloob")
        s.pg.evaluate("() => { HOLD = false; }")
        s.run("() => { P.setRate(4); P.play(); }")
        s.until("P.state().elapsedMs > P.state().totalMs * .45")
        s.run("() => P.pause()")
        s.pg.wait_for_timeout(300)
        half = s.shot()
        s.press("skribl")
        s.pg.wait_for_timeout(200)
        held(s, 3000)
        dips = landing(s, half, 60)
        s.pg.wait_for_timeout(300)
        z = [max(dips), unlike(half, s.shot())]
        s.close()
        check("...held half way through being written, they land as far as they had got, and the rest of them are never seen", z[0] < 1.2 and z[1] < .1, json.dumps(z))
        long_ = {**pen.write("\n".join(f"Star number {n} has a name nobody uses." for n in range(1, 15)), {"style": "print", "size": .07}), "comes": "evening"}
        pid, _s = post("A long one.", long_)
        fine, own = at_scale(pw, 2, rows.engine)
        s = See(fine, **own).page(pid).end().press("bloob")
        z = [s.run("() => W.view.scrollHeight - W.view.clientHeight"), s.run(STARS, ".skribl-words-trace", 0)]
        s.run("() => { W.view.scrollTop = 1e5; }")
        s.pg.wait_for_timeout(250)
        low = s.shot()
        under, ink, _one = s.run(UNDER)
        held(s, 40)
        from_ = s.shot()
        s.pg.evaluate("() => letGo()")
        s.lands("skribl")
        s.close()
        fine.close()
        check("more of them than their paper holds: the night stays where it is as they go up, with no star of theirs left in it, and it goes back from the ones that are in sight", z[0] > 60 and 0 <= z[1] < .1 and light(low) < 60 and unlike(low, from_) < (.9 if rows.engine == "chromium" else 2.6), json.dumps([z, light(low), unlike(low, from_)]))

    @part(9)
    def _():
        s = See(b, **PHONE).link(a_sid)
        s.pg.wait_for_timeout(900)
        s.run("() => { const p = document.getElementById('playerPlayBtn'); if (p.getAttribute('aria-label') === 'Pause') p.click(); }")
        s.pg.wait_for_timeout(300)
        was = s.shot()
        s.press("bloob")
        s.pg.wait_for_timeout(300)
        dark = light(s.shot())
        # Its own full screen, with the words up: the glass is the paper there.
        s.pg.evaluate("() => { [...document.querySelectorAll('button')].find((b) => /full screen/i.test(b.getAttribute('aria-label') || '') && b.getClientRects().length).click(); }")
        s.until("E.classList.contains('is-immersive-page') || document.fullscreenElement === E")
        s.pg.wait_for_timeout(900)
        im = Image.open(io.BytesIO(s.pg.screenshot())).convert("RGB")
        r = s.run("() => { const r = W.box.getBoundingClientRect(); return [r.top * devicePixelRatio, r.bottom * devicePixelRatio]; }")
        seam = [max(abs(p - q) for p, q in zip(im.getpixel((4, round(y) - 4)), im.getpixel((4, round(y) + 4)))) for y in r]
        tone = s.run("() => [getComputedStyle(E).backgroundColor, getComputedStyle(document.querySelector('#playerBar .own-words')).color]")
        check("in a link's own full screen the night goes to the edges of the glass, with no edge at the paper's, and what stands on it reads", light(im) < 70 and r[0] > 60 and max(seam) <= 6 and contrast(rgb(tone[1]), rgb(tone[0])) >= 4.5, json.dumps([light(im), r, seam, tone]))
        s.pg.evaluate("() => { const b = document.getElementById('playerFullExit'); (b && b.getClientRects().length ? b : [...document.querySelectorAll('button')].find((b) => /exit|leave|close/i.test(b.getAttribute('aria-label') || '') && b.getClientRects().length)).click(); }")
        s.until("!E.classList.contains('is-immersive-page') && !document.fullscreenElement && !T.hidden")
        s.pg.wait_for_timeout(500)
        s.press("skribl")
        s.pg.wait_for_timeout(300)
        back = unlike(was, s.shot())
        s.close()
        check("on the page a link opens too, there and back", light(was) > 150 and dark < 60 and back < .4, json.dumps([light(was), dark, back]))

    @part(10)
    def _():
        payload = {k: v for k, v in drawing(HOUSE).items() if not k.startswith("thumb")}
        kept = {k: v for k, v in poem.items() if k != "as"}
        # (What is said once has been: the tip that the name slides nudges it 22px and back, and a slow engine reads it on its way.)
        told = lambda s: s.ctx.add_init_script("try { localStorage.setItem('skribl_hints_off_v1', '1'); } catch (e) {}")  # noqa: E731
        for where, path in (("the Pad", "/skribl-pad"), ("Flip", "/flip")):
            s = See(b, before=told, **PHONE)
            s.pg.goto(BASE + path)
            s.pg.wait_for_function(waits.EDITOR_UP)
            if where == "Flip":
                s.pg.evaluate("(p) => { applyFlipDraftObject(p); }", {**payload, "playbackMode": "flip", "fps": 4, "frames": [payload["frames"][0]] * 2, "bloob": kept})
            else:
                s.pg.evaluate("(p) => { loadSkribl(p); }", {**payload, "bloob": kept})
            s.pg.wait_for_function("() => (window.bloob || bloob).kept()")
            s.pg.locator("#postBtn").tap()
            s.pg.wait_for_function("() => { const n = document.getElementById('postName'); return n && !n.hidden && n.getBoundingClientRect().width > 0; }")
            s.pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)")
            browsing.post_row(s.pg, "comes")
            s.pg.wait_for_timeout(500)
            PIC = "() => { const f = document.getElementById('postPreview').getBoundingClientRect(), n = document.querySelector('#postName svg').getBoundingClientRect(); return [f.right - n.right, f.bottom - n.bottom, n.left - f.left, n.width / f.width]; }"
            z = s.pg.evaluate(PIC)
            check(f"{where}: their own name is in the corner of the Post sheet's picture, whole, in the tabs' place", 0 <= z[0] <= 26 and 0 <= z[1] <= 22 and z[2] > 0 and s.pg.locator("#postTabs").count() == 0, json.dumps(z))

            def pic(sel):
                return Image.open(io.BytesIO(s.pg.locator(sel).screenshot())).convert("RGB")
            tiles = {k: light(pic(f'#postComes [data-comes="{k}"] .post-comes-pic')) for k in ("ink", "evening")}      # (each other way's own is its own suite's)
            on_ = s.pg.evaluate("() => [...document.querySelectorAll('#postComes [data-comes]')].map((e) => [e.dataset.comes, e.getAttribute('aria-pressed'), e.textContent.trim(), Math.round(e.getBoundingClientRect().height)])")
            check("...each way the words can come is a small picture of this drawing and these words, the ink's the one there is until another is picked", tiles["ink"] > 200 and tiles["evening"] < 90 and [x[:3] for x in on_] == [["ink", "true", "Ink"], ["evening", "false", "Evening"], ["tide", "false", "Tide"], ["still", "false", "Still water"], ["wind", "false", "Wind"], ["pen", "false", "Pen"], ["lamp", "false", "Lamp"]] and min(x[3] for x in on_) >= 44, json.dumps([tiles, on_]))
            day = light(pic("#postPreview"))
            s.pg.locator('#postComes [data-comes="evening"]').tap()
            s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
            s.pg.wait_for_timeout(300)
            z = [light(pic("#postPreview")), s.pg.evaluate("() => (window.bloob || bloob).comes()"), s.pg.evaluate("() => document.querySelector('#postComes [data-hint]').textContent"), s.pg.evaluate("() => document.getElementById('postName').getAttribute('aria-label')")]
            s.pg.locator("#postName").tap()
            s.pg.wait_for_function("() => document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift')", timeout=15000)
            s.pg.wait_for_timeout(300)
            z.append(light(pic("#postPreview")))
            check("...pressed, it is shown on the big one, and is what is kept; and their name takes it back", day > 200 and z[0] < 70 and z[1] == "evening" and "stars" in z[2] and z[3] == "Back to the drawing" and abs(z[4] - day) < 1.5, json.dumps([day, z]))
            # Another picked while one is being shown: it is what is kept at once, and is shown in its turn.
            s.pg.locator('#postComes [data-comes="evening"]').tap()
            s.pg.wait_for_function("() => !!document.querySelector('#postPreview .skribl-lift')")
            s.pg.wait_for_timeout(700)
            s.pg.locator('#postComes [data-comes="ink"]').tap()
            at_once = s.pg.evaluate("() => [(window.bloob || bloob).comes(), document.querySelector('#postComes [data-comes=\"ink\"]').getAttribute('aria-pressed')]")
            s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift') && document.getElementById('postName').getAttribute('aria-label') === 'Back to the drawing'", timeout=15000)
            s.pg.wait_for_timeout(300)
            z = [at_once, light(pic("#postPreview")), s.pg.evaluate("() => document.querySelector('.post-words').textContent.length > 0 || !!document.querySelector('.post-words canvas')")]
            check("...another picked while one is being shown is what is kept at once, and is shown in its turn", z[0] == ["ink", "true"] and z[1] > 200 and z[2], json.dumps(z))
            s.pg.locator('#postComes [data-comes="evening"]').tap()
            s.pg.wait_for_function("() => !document.querySelector('.post-words').hidden && !document.querySelector('#postPreview .skribl-lift') && (window.bloob || bloob).comes() === 'evening'", timeout=15000)
            if where == "the Pad":
                s.pg.locator("#postSubmitBtn").tap()
                s.pg.wait_for_url("**/p/**", timeout=20000)
                pid = s.pg.url.split("/p/")[1].split("#")[0].split("?")[0]
                sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]
                check("...and posted, that is how they come", comes_of(sid) == "evening", json.dumps([pid, comes_of(sid)]))
            s.close()
        s = See(b, juno, **PHONE)
        with nameless.host():
            s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        s.pg.evaluate("(p) => { loadSkribl(p); }", {**payload, "bloob": kept})
        s.pg.locator("#postBtn").tap()
        s.pg.wait_for_function("() => { const n = document.getElementById('postTabs'); return n && !n.hidden; }")
        z = [s.pg.locator(q).count() for q in ("#postTabs", "#postName", "#postComes")]
        s.close()
        check("where a host names nobody the picture has the paper's two tabs, and nothing is asked of how the words come", z == [1, 0, 0], json.dumps(z))

    pen.close()
    b.close()

rows.end(11)
