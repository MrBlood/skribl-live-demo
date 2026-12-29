"""The Post sheet's choices, five buttons (skribl/static/lib/postchoices.js, both editors; the owner, Dec 29: "Some of the menus are huge, can they be more
manageable?", and "I like your pick of 5 buttons"; docs/SOCIAL-SITE.md section 167): a button for each choice, its row under them one at a time.

  1. WHAT IS THERE: on the Pad and in Flip, with words behind the drawing and without: the buttons in their order, each with its name and what is picked;
     the first one's row up and no other; and every control the sheet had, still in it.
  2. EACH PRESSED, on a phone and at three windows of a desk: its row alone, its button lit and nobody else's, the whole of the row over the foot with
     nothing to scroll; and nothing over the rows moves, read on every frame.
  3. WHAT A BUTTON SAYS is what its row has picked, as it is picked: whose words, how they come, the moment or the paper, the speed, how it plays.
  4. KINDLY: on a desk the card grows and shrinks at its foot over many frames as a taller row comes up, and at once under Reduce Motion (a phone's sheet
     holds one height: 2). And a wrap done again has the Wrap row alone, no buttons.
  5. THE KEYBOARD: one stop for Tab, the arrows, Home and End between them, each row named by its button; forced colours leave the lit one an edge.

POSTCHOICES_ONLY=<n>[,<m>] runs those parts only (namesite.py).
"""
import json
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent / "tools")]

from namesite import BASE, OWN, PHONE, POEM, Pen, Rows, See, drawing, juno, sync_playwright, waits  # noqa: E402
import browsing  # noqa: E402
import ownphone  # noqa: E402

rows = Rows("POSTCHOICES", __file__)
part, check = rows.part, rows.check
OWNERS = dict(ownphone.SCREEN)      # the page the owner's phone gives the app, its home bar's 34px kept at the foot (sheet() frames it)
TOLD = lambda s: s.ctx.add_init_script("try { localStorage.setItem('skribl_hints_off_v1', '1'); } catch (e) {}")  # noqa: E731

# What the sheet shows: its buttons (those that are there), the row that is up, and where things stand.
READ = """() => { const s = document.getElementById('postSheet'), vis = (e) => !!e && e.getClientRects().length > 0, foot = document.getElementById('postFoot').getBoundingClientRect();
  const row = document.getElementById('postChoices'), up = [...document.querySelectorAll('.post-room')].filter(vis);
  return { shown: vis(row), buttons: !vis(row) ? [] : [...row.children].filter((b) => !b.hidden).map((b) => [b.querySelector('b').textContent, b.querySelector('.post-choice-says').textContent]),
    lit: [...row.children].filter((b) => b.getAttribute('aria-selected') === 'true').map((b) => b.dataset.postChoice), up: up.map((r) => r.id.slice(9)),
    fits: up.length ? Math.round(foot.top - up[0].getBoundingClientRect().bottom) : null, over: s.scrollHeight - s.clientHeight, side: s.scrollWidth - s.clientWidth,
    cut: [...row.querySelectorAll('.post-choice:not([hidden]) > b, .post-choice:not([hidden]) > .post-choice-says')].filter((e) => e.scrollWidth > e.clientWidth + 1).map((e) => e.textContent),
    tall: [...row.children].filter((b) => !b.hidden).map((b) => Math.round(b.getBoundingClientRect().height)), titled: vis(document.getElementById('postTitleInput')) }; }"""
# Every frame, from now for `ms`: where the drawing, the title and the buttons stand, and how wide each button is.
FILM = """(ms) => { const at = (e) => e && e.getClientRects().length ? Math.round(e.getBoundingClientRect().top * 10) / 10 : null, t = document.getElementById('postTitleInput');
  window.__film = []; const t0 = performance.now(); (function f() { window.__film.push([at(document.getElementById('postPreview')), at(t), at(document.getElementById('postChoices')),
    [...document.querySelectorAll('.post-choice')].map((b) => Math.round(b.getBoundingClientRect().width * 10) / 10)]); if (performance.now() - t0 < ms) requestAnimationFrame(f); })(); }"""

with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()
    pen = Pen(b)
    poem = {k: v for k, v in pen.write(POEM, {"style": "script", "size": .058}).items() if k != "as"}

    def sheet(where, words=True, who=None, before=TOLD, **kw):
        """The Post sheet up over a drawing, on the Pad or in Flip."""
        s = See(b, **({"who": who, "names": False} if who else {}), before=before, **(kw or PHONE))
        if kw.get("viewport") == OWNERS["viewport"]:
            ownphone.frame(s.pg)
        s.pg.goto(BASE + ("/flip" if where == "Flip" else "/skribl-pad"))
        s.pg.wait_for_function(waits.EDITOR_UP)
        p = {**drawing(), **({"bloob": poem} if words else {})}
        if where == "Flip":
            s.pg.evaluate("(p) => { applyFlipDraftObject(p); }", {**p, "playbackMode": "flip", "fps": 4, "frames": [p["frames"][0]] * 3})
        else:
            s.pg.evaluate("(p) => { loadSkribl(p); }", p)
        if words:
            s.pg.wait_for_function("() => (window.bloob || bloob).kept()")
        s.pg.locator("#postBtn").click()
        s.pg.wait_for_function("(w) => { const o = document.getElementById('postOverlay'), n = document.getElementById(w ? 'postName' : 'postWrap'); return !o.hidden && !!n && !n.hidden; }", arg=words and not who)
        if words and not who:
            s.pg.wait_for_function("() => [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild)")
        s.pg.wait_for_timeout(700)
        return s

    @part(1)
    def _():
        W, C, X, S, P = ["Words", "With it"], ["Comes", "Ink"], ["Wrap", "Finished"], ["Speed", "Auto"], ["Plays", "Once"]
        want = {("the Pad", True): [W, C, X, S, P], ("the Pad", False): [X, S, P], ("Flip", True): [W, C, ["Wrap", "Page 1"], P], ("Flip", False): [["Wrap", "Page 1"], P]}
        got, kept = {}, {}
        for (where, words), w in want.items():
            s = sheet(where, words)
            got[(where, words)] = z = s.pg.evaluate(READ)
            kept[(where, words)] = s.pg.evaluate("""() => ['postItsBloobSeg', 'postWrapMode', 'postWrapRange', 'postWrapPaper', 'postWrapSee', 'postSpeedSeg', 'postSpeedChips', 'postPlaysSeg', 'postTitleInput', 'postSubmitBtn', 'postAs']
              .filter((i) => !document.getElementById(i) || !document.getElementById('postSheet').contains(document.getElementById(i))).concat(document.querySelectorAll('#postComes [data-comes]').length)""")
            s.close()
        s = sheet("the Pad", True, who=juno)
        two = s.pg.evaluate(READ)
        s.close()
        bad = {f"{k}": [v["buttons"], v["up"], v["lit"]] for k, v in got.items() if not (v["buttons"] == want[k] and len(v["up"]) == 1 and v["up"] == v["lit"] == [{"Words": "words", "Wrap": "wrap"}[want[k][0][0]]])}
        check("a button for each choice the drawing has, in their order, with its name and what is picked, the first one's row up and no other: on the Pad and in Flip (which"
              " has no speeds), with words behind it and without", not bad, json.dumps(bad) or f"{len(got)} sheets")
        check("...somebody whose drawings still wear the two tabs is not asked how the words come", two["buttons"] == [W, X, S, P] and two["up"] == ["words"], json.dumps(two["buttons"]))
        flip_none = ["postSpeedSeg", "postSpeedChips"]
        lost = {f"{k}": v for k, v in kept.items() if v != ([*flip_none, 3] if k[0] == "Flip" else [3])}
        check("every control the sheet had is still in it", not lost, json.dumps(lost))
        check("every button is 60px or more to a finger, and no word on one is cut", all(min(v["tall"]) >= 60 and not v["cut"] for v in got.values()), json.dumps({f"{k}": [v["tall"], v["cut"]] for k, v in got.items()}))

    @part(2)
    def _():
        out, moved, lit, room = {}, {}, {}, {}
        for where, name, kw in (("the Pad", "the owner's phone", OWNERS), ("Flip", "the owner's phone", OWNERS), ("the Pad", "their computer", dict(viewport={"width": 1504, "height": 744})),
                                ("the Pad", "a laptop", dict(viewport={"width": 1280, "height": 800})), ("Flip", "their computer", dict(viewport={"width": 1504, "height": 744}))):
            s = sheet(where, **kw)
            for key in ("words", "comes", "wrap", "speed", "plays"):
                if key == "speed" and where == "Flip":
                    continue
                s.pg.evaluate(FILM, 620)
                s.pg.locator(f"#postChoice-{key}").click()
                s.pg.wait_for_timeout(760)
                z, film = s.pg.evaluate(READ), s.pg.evaluate("() => window.__film")
                k = f"{where}, {name}: {key}"
                room[k] = [z["fits"], z["over"], z["titled"]]
                if z["up"] != [key] or z["lit"] != [key]:
                    lit[k] = [z["up"], z["lit"]]
                if z["fits"] < 0 or z["over"] > 4 or z["side"] > 0:
                    out[k] = [z["fits"], z["over"], z["side"]]
                # On a phone the sheet's top never moves; a desk's card holds its top too (holdTop), so nothing over the rows may.
                gone = max(max(abs(a - q) for a, q in zip(f[:3], film[0][:3]) if a is not None and q is not None) for f in film)
                if gone > 0.6 or len(film) < 15:
                    moved[k] = [round(gone, 1), len(film)]
            s.close()
        check("each pressed, its row is up alone and its button lit alone", not lit, json.dumps(lit))
        check("...the whole of it over the foot, nothing to scroll and nothing past the sheet's sides: the owner's phone, their computer's window, a laptop's", not out and all(v[2] for v in room.values()), json.dumps(out or room))
        check("...and the drawing, the title and the buttons never move while it changes, on any frame", not moved, json.dumps(moved))

    @part(3)
    def _():
        s = sheet("the Pad", **OWNERS)
        says = lambda key: s.pg.locator(f"#postChoice-{key} .post-choice-says").text_content()  # noqa: E731

        def pick(key, *sels):
            browsing.post_row(s.pg, key)
            for q in sels:
                s.pg.locator(q).first.tap()
                s.pg.wait_for_timeout(450)
            return says(key)
        got = [pick("comes", "#postComes [data-comes=evening]"), pick("comes", "#postComes [data-comes=tide]"), pick("speed", "#postSpeedSeg [data-speed=drawn]"), pick("speed", "#postSpeedSeg [data-speed=fit]"),
               pick("speed", "#postSpeedPick", '#postSpeedChips button >> nth=4'), pick("plays", "#postPlaysSeg [data-plays=loop]"), pick("wrap", "#postWrapBack")]
        browsing.post_row(s.pg, "wrap")
        s.pg.locator("#postWrapMode [data-mode=paper]").tap()
        s.pg.wait_for_function("() => document.querySelector('#postWrapPaper .post-wrap-tile[aria-pressed=\"true\"]')", timeout=15000)
        s.pg.wait_for_timeout(500)
        paper = s.pg.evaluate("() => document.querySelector('#postWrapPaper .post-wrap-tile[aria-pressed=\"true\"]').getAttribute('aria-label')")
        got += [says("wrap") == paper and bool(paper), pick("wrap", "#postWrapMode [data-mode=moment]") != paper, pick("words", "#postItsBloobSeg [data-who=me]")]
        cut = s.pg.evaluate(READ)["cut"]
        s.close()
        check("a button says what its row has picked, as it is picked: Evening, Tide; As drawn, Fit, one of the seven speeds; On a loop; the moment picked; the paper's own name; For you",
              got[:4] == ["Evening", "Tide", "As drawn", "Fit"] and got[4].endswith("×") and got[5] == "On a loop" and got[6].startswith("At 0:") and got[7:] == [True, True, "For you"] and not cut, json.dumps([got, paper, cut], ensure_ascii=False))
        s = sheet("Flip", **OWNERS)
        browsing.post_row(s.pg, "wrap")
        s.pg.locator("#postWrapPages button >> nth=2").tap()
        s.pg.wait_for_timeout(400)
        flip = [s.pg.locator("#postChoice-wrap .post-choice-says").text_content()]
        s.pg.locator("#postOverlay").evaluate("(e) => SkriblPostSheet.current.close ? SkriblPostSheet.current.close() : null")
        s.close()
        check("...in Flip, the page people see first", flip == ["Page 3"], json.dumps(flip))

    @part(4)
    def _():
        seen = {}
        FOOT = """(ms) => { window.__foot = []; const t0 = performance.now(), e = document.getElementById('postFoot'); requestAnimationFrame(function f(now) { window.__foot.push([now, Math.round(e.getBoundingClientRect().top * 10) / 10]);
          if (performance.now() - t0 < ms) requestAnimationFrame(f); }); }"""
        for name, kw in (("moving", {}), ("Reduce Motion", {"reduced_motion": "reduce"})):
            s = sheet("the Pad", viewport={"width": 1504, "height": 744}, **kw)
            for key in ("comes", "words"):
                s.pg.evaluate(FOOT, 700)
                s.pg.locator(f"#postChoice-{key}").click()
                s.pg.wait_for_timeout(850)
                f = s.pg.evaluate("() => window.__foot")
                way = abs(f[-1][1] - f[0][1])
                # A step is judged for a frame of ordinary length, by the frames' own clock: a box held up three frames long has three frames' travel in one.
                step = max(abs(q[1] - a[1]) / max(1, (q[0] - a[0]) / 16.7) for a, q in zip(f, f[1:]))
                seen[f"{name}, {key}"] = {"way": round(way, 1), "places": len({z[1] for z in f}), "step": round(step, 1), "frames": len(f)}
            s.close()
        on = [seen["moving, comes"], seen["moving, words"]]
        check("on a desk the card grows at its foot as a taller row comes up and shrinks as it goes, over many frames, none a jump", all(z["way"] >= 25 and z["places"] >= 6 and z["step"] <= 0.45 * z["way"] for z in on), json.dumps(seen))
        check("...and under Reduce Motion, at once", all(seen[f"Reduce Motion, {k}"]["places"] <= 2 for k in ("comes", "words")), json.dumps(seen))
        s = sheet("the Pad", **OWNERS)
        again = s.pg.evaluate("""() => { const q = document.getElementById('postSheet'); q.classList.add('is-rewrap'); return new Promise((ok) => setTimeout(() => ok([document.getElementById('postChoices').getClientRects().length,
          [...document.querySelectorAll('.post-room')].filter((r) => r.getClientRects().length).map((r) => r.id), document.getElementById('postWrap').getClientRects().length]), 120)); }""")
        s.close()
        check("a wrap done again (lib/rewrap.js) has the Wrap row alone, and no buttons", again == [0, ["postRoom-wrap"], 1], json.dumps(again))

    @part(5)
    def _():
        s = sheet("the Pad", viewport={"width": 1504, "height": 744})
        on = "() => document.activeElement && document.activeElement.id"
        s.pg.locator("#postChoice-words").focus()
        walk = [s.pg.evaluate(READ)["up"]]
        for k in ("ArrowRight", "ArrowRight", "End", "ArrowRight", "ArrowLeft", "Home"):
            s.pg.keyboard.press(k)
            s.pg.wait_for_timeout(450)
            walk.append([s.pg.evaluate(on), *s.pg.evaluate(READ)["up"]])
        s.pg.keyboard.press("Tab")
        after = s.pg.evaluate("() => !!document.activeElement.closest('#postRoom-words')")
        names = s.pg.evaluate("() => [document.getElementById('postChoices').getAttribute('role'), [...document.querySelectorAll('.post-choice')].every((x) => x.getAttribute('role') === 'tab' && x.tabIndex === (x.getAttribute('aria-selected') === 'true' ? 0 : -1)"
                              " && document.getElementById(x.getAttribute('aria-controls')).getAttribute('aria-labelledby') === x.id)]")
        s.pg.emulate_media(forced_colors="active")
        edge = s.pg.evaluate("() => [...document.querySelectorAll('.post-choice')].map((x) => { const c = getComputedStyle(x); return c.outlineStyle === 'solid' && parseFloat(c.outlineWidth) >= 3; })")
        s.close()
        want = [["words"], ["postChoice-comes", "comes"], ["postChoice-wrap", "wrap"], ["postChoice-plays", "plays"], ["postChoice-words", "words"], ["postChoice-plays", "plays"], ["postChoice-words", "words"]]
        check("the arrows, Home and End go between the buttons, round the ends too, each row up as its button is reached; Tab goes on into the row; and a screen reader hears tabs, each row named by its own",
              walk == want and after and names == ["tablist", True], json.dumps([walk, after, names]))
        check("in forced colours, where a tint cannot show, the lit one wears an edge and no other does", edge == [True, False, False, False, False], json.dumps(edge))

    pen.close()
    b.close()

rows.end(5)
