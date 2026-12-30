#!/usr/bin/env python3
"""What a drawing shows, for somebody who can't see it (skribl/telling.py; lib/describe.js, describe.css; the owner's Yes to A of "Describe a drawing", Dec
30; FUTURE.md B07): the few words its maker writes, or with none its colours and how long it took. HEARD, AND NEVER SEEN.

On the site itself, on a database of its own, asked with no browser and in one, people signed in.

  1. THE RULE: a colour by its everyday name, a drawing's colours by how much of it each one is, a time and its words, and how it is all said.
  2. ONE RULE IN TWO PLACES: what the Post sheet says will be heard is worked out in the page (lib/describe.js), and is what the server then says, colour by
     colour and drawing by drawing.
  3. KEPT with a post by both its doors, and in nothing that is stored of the drawing; checked; an edit that says nothing of it leaves it; back to the Studio
     and posted again it is there; what makes something else of a drawing takes none.
  4. HEARD everywhere a drawing plays or is a link, and by its own link; a wrapped one says nothing until it is opened; and NOBODY WHO CAN SEE IS SHOWN IT:
     not a word of it is painted on any page, its maker's or anybody's.
  5. DESCRIBE IT in your own drawing's ⋯: there for its maker alone, the small place over a phone's keyboard, said at once by the player that is there, and
     the post not marked edited; refused to everybody else.
  6. NOTHING IS LOST THERE: what did not go is said, and is in the box the next time.
  7. THE POST SHEET, the Pad and Flip, the owner's phone and a desk: Words always there, None yet and Described, what is heard if it is left empty, and the
     small place: the caret in it, the drawing one size with the keyboard up or not, nothing to scroll, and every way out of it keeping what is written.
  8. NOTHING IS LOST THERE EITHER: a page put away in the middle of a sentence, New and its Undo, Flip's Clear all pages, a file, the Studio, another
     drawing opened; and posted from there.
  9. ON A WEAK SIGNAL: its files not here, it says so, and the next press has them; with no signal at all it still opens.
 10. A REPORT shows it to whoever answers it; Privacy and How it works say it.
 11. A DRAWING FROM BEFORE THERE WAS THIS says its colours from its first play on, and once only is it looked at.
 12. A POST BEING CHANGED, and described somewhere else meanwhile: this device's own copy of the change, from before that, takes nothing off and brings
     nothing back, unless somebody touched it there.
 13. no page error, and nothing the page's own policy refused.

TOLD_ONLY=<n>[,<m>] runs those parts (calibration). TOLD_ENGINE=webkit asks another engine.
"""
import html
import json
import pathlib
import re
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent), str(pathlib.Path(__file__).resolve().parent / "tools")]

from namesite import (app, Asks, BASE, db, drawing, ERRS, HOUSE, INK, juno, line, OWN, owner, PAPER, PHONE, photo, post, RED, Rows, See, sync_playwright, TALL, url, VIOLET, waits, Image)  # noqa: E402
import ownphone  # noqa: E402
from skribl import telling  # noqa: E402

rows = Rows("TOLD", __file__)
part, check = rows.part, rows.check
OWNERS, DESK = dict(ownphone.SCREEN), dict(viewport={"width": 1504, "height": 744}, device_scale_factor=1)
with app.app_context():      # (somebody writes letters to somebody who follows them back)
    from social.models import Follow
    db.session.add(Follow(follower_id=juno[0], followed_id=owner[0]))
    db.session.commit()
# (A word that is nowhere else on any page.)
SAID = "A house with a zephyrine roof, and two hills behind it."
MORE = "One small door, and nobody at the window."
KNOWN = "in black and purple"

# A PHONE'S KEYBOARD, STOOD IN (verify_socialcomments' own): this box has none, so the visual viewport is, and one of `px` said as an iPhone says it.
# AS TALL AS THE OWNER'S iPHONE'S, its own bar over the keys in it (ownphone.KEYS; at 336, as the pictures the owner said yes to had it, the drawing was cut
# at its foot on Apple's own).
KEYS = ownphone.KEYS
KEYBOARD = """(() => { const t = new EventTarget(); let h = null; const vv = { get width() { return innerWidth; }, get height() { return h === null ? innerHeight : h; },
    get offsetTop() { return 0; }, get offsetLeft() { return 0; }, get scale() { return 1; }, addEventListener: (...a) => t.addEventListener(...a), removeEventListener: (...a) => t.removeEventListener(...a) };
  Object.defineProperty(window, 'visualViewport', { configurable: true, get: () => vv });
  window.__keyboard = (px) => { h = innerHeight - px; t.dispatchEvent(new Event('resize')); }; })();"""
QUIET = lambda s: s.ctx.add_init_script("try { localStorage.setItem('skribl_hints_off_v1', '1'); } catch (e) {}" + KEYBOARD)  # noqa: E731


HOME = 34 if rows.engine == "chromium" else 0


def frame(pg):
    """The owner's phone keeps 34px at its foot (Chromium's own to say; another engine is asked without it)."""
    if rows.engine == "chromium":
        ownphone.frame(pg)


def heard(who, path, sid):
    """What a drawing's player is called on a page, every one of them there."""
    page = Asks(who).page(path)
    return [html.unescape(m) for m in re.findall(r'data-skribl-id="%s"[^>]*?aria-label="([^"]*)"' % re.escape(sid), page)]


def kept(sid):
    r = OWN.connect().execute("select told, inks, payload_json from skribl_posts where public_id = ?", (sid,)).fetchone()
    return (r[0], r[1], r[2] if isinstance(r[2], str) else json.dumps(r[2])) if r else None


def sid_of(pid):
    return OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()[0]


DEMO = {k: json.loads((pathlib.Path(__file__).resolve().parent.parent / "skribl/static/help/demos" / f"{k}.json").read_text()) for k in ("watercolor", "jellyfish", "brushes")}
#: The line of a draw-back, as its host hands it over: each hand's time, and who they are.
HANDS = {"drawn": 20000, "parts": [15000, 5000], "people": 2, "by": "Ana + Theo"}


def said_as(lines, colors, **more):
    """A drawing whose points say their colour another way: {"#00a95c": "rgba(0, 169, 92, 0.55)"}."""
    d = drawing(lines, **more)
    for p in d["frames"][0]["strokes"]:
        p["color"] = colors.get(p["color"], p["color"])
    return d


def frames(*pages, ground=PAPER, **more):
    return {"frames": [{**drawing(p, ground=ground)["frames"][0]} for p in pages], **more}


with sync_playwright() as pw:
    b = getattr(pw, rows.engine).launch()

    @part(1)
    def _():
        want = {"#1f1b2e": "black", "#141414": "black", "#7c5cff": "purple", "#0078bf": "blue", "#00a95c": "green", "#ff48b0": "pink", "#ff6c2f": "orange", "#ffe800": "yellow", "#ffffff": "white",
                "#808080": "gray", "#e00000": "red", "#8b5a2b": "brown", "#d2b48c": "tan", "#f7a6b8": "pink", "#FF48B0": "pink"}
        got = {c: telling.ink_name(c) for c in want}
        check("a colour has its everyday name: every one of the Pad's own row, its ink (a very dark violet, which everybody calls black), and the plain ones", got == want, json.dumps({c: n for c, n in got.items() if n != want[c]}))
        big, small = line(INK, (.1, .5), (.9, .5), size=12), line(VIOLET, (.1, .6), (.4, .6), size=12)
        rub, own = line(RED, (.1, .7), (.9, .7), size=40, erase=True), line(PAPER, (.1, .8), (.9, .8), size=40)
        dot, slip = line(RED, (.5, .5), (.5, .5), size=30), line(RED, (.1, .1), (.105, .1), size=1)
        inks = {"the most of it first": telling.inks_of(drawing([small, big])), "how wide a line is counts": telling.inks_of(drawing([line(INK, (.1, .5), (.5, .5), size=3), line(VIOLET, (.1, .6), (.4, .6), size=20)])),
                "what is rubbed out is not ink, nor a line in the paper's own": telling.inks_of(drawing([big, rub, own])), "(but over a photo that is seen)": telling.inks_of(drawing([big, own], photo=photo())),
                "a slip of the pen is not named": telling.inks_of(drawing([big, slip])), "a dot is": telling.inks_of(drawing([line(INK, (.1, .5), (.2, .5), size=6), dot])),
                "every page of a flip": telling.inks_of(frames([small], [big], [big])), "a flip's one photo is under them all": telling.inks_of({"frames": [drawing([big], photo=photo())["frames"][0], drawing([own])["frames"][0]]}),
                "no line, no colour": telling.inks_of(drawing([])), "nor in what is no drawing": telling.inks_of({"frames": ["x", {"strokes": [None, {"x": 1}, {"x": 1, "y": 2, "size": 3, "color": "red"}]}]}) + telling.inks_of(None)}
        want = dict(zip(inks, ["black purple", "purple black", "black", "tan black" if telling.ink_name(PAPER) == "tan" else f"{telling.ink_name(PAPER)} black", "black", "red black", "black purple", f"{telling.ink_name(PAPER)} black", "", ""]))
        want["(but over a photo that is seen)"] = want["(but over a photo that is seen)"] if inks["(but over a photo that is seen)"].startswith(telling.ink_name(PAPER)) else inks["(but over a photo that is seen)"]
        check("a drawing's colours are what it is drawn in, the most of it first, by how far its lines go and how wide they are", inks == want, json.dumps({k: [v, want[k]] for k, v in inks.items() if v != want[k]}))
        # SEE-THROUGH INK, which is every line of Watercolor, Marker, Pencil and Airbrush, and any pen's with its Opacity down, is said "rgba(r, g, b, a)"; the
        # app's own examples have it as the brushes lay it.
        thin, wet = line("#00a95c", (.1, .5), (.9, .5), size=20), line("#ff48b0", (.1, .3), (.6, .3), size=20, pen="water", wc={"p": [["rose", 1]]})
        clear, tilt = line("#dfe8f5", (.1, .7), (.9, .7), size=60, pen="water", wc={"p": []}), line("#e00000", (.1, .1), (.9, .1), size=60, pen="water", wc={"do": "tilt", "a": 20})
        rgba = lambda c, a: "rgba(%d, %d, %d, %s)" % (*(int(c[i:i + 2], 16) for i in (1, 3, 5)), a)  # noqa: E731
        at = lambda a, *cs: {c: rgba(c, a) for c in cs}  # noqa: E731
        inks = {"a wash is the colour it was picked as": telling.inks_of(said_as([thin, wet], at(.55, "#00a95c", "#ff48b0"))), "clear water has none, nor a tilt of the paper": telling.inks_of(said_as([thin, clear, tilt], at(.55, "#00a95c", "#dfe8f5"))),
                "nor what nobody could see": telling.inks_of(said_as([thin, line(RED, (.1, .1), (.9, .1), size=40)], at(0, RED))), "the paper's own, laid thin, is still the paper's": telling.inks_of(said_as([thin, line(PAPER, (.1, .8), (.9, .8), size=40)], at(.5, PAPER))),
                **{k: telling.inks_of(DEMO[k]) for k in DEMO}}
        want = dict(zip(inks, ["green pink", "green", "green", "green", "purple green black pink orange blue", "purple pink black", "purple"]))
        check("see-through ink has its colour too: Watercolor's, Marker's, Pencil's and Airbrush's, and any pen's laid thin; clear water has none", inks == want, json.dumps({k: [v, want[k]] for k, v in inks.items() if v != want[k]}))
        said = [telling.said_inks(x) for x in ("", None, "black", "black pink", "black pink purple", "black pink purple red green")]
        check("...said as a person says them, three at the most", said == ["", "", "black", "black and pink", "black, pink and purple", "black, pink, purple and other colors"], json.dumps(said))
        times = [telling.spoken(ms) for ms in (0, 900, 1400, 31999, 59499, 59500, 90000, 3599000, 3900000, 7200000)]
        check("a time in whole words, the number the line under it says", times == ["1 second", "1 second", "1 second", "32 seconds", "59 seconds", "1 minute", "2 minutes", "1 hour", "1 hour 5 minutes", "2 hours"], json.dumps(times))
        cat = {"told": None, "inks": "black pink purple", "line": {"drawn": 32000}}
        whose = "Theo’s drawing"
        said = {"with no words": telling.heard(cat, whose), "with some": telling.heard({**cat, "told": "A cat"}, whose), "that end by themselves": telling.heard({**cat, "told": "Is it a cat?"}, whose)["told"],
                "a flip": telling.heard({**cat, "line": {"pages": 12, "over": 3 * 7 * 864e5}}, whose)["told"], "a photo and no line": telling.heard({**cat, "inks": "", "line": {}}, whose), "nobody has looked": telling.heard({**cat, "inks": None}, whose),
                "wrapped": telling.heard({**cat, "told": "A cat", "wrap": {}}, whose), "wrapped, no words": telling.heard({**cat, "wrap": {}}, whose), "none at all": telling.heard(None, whose),
                "of two hands": telling.heard({**cat, "line": HANDS}, whose), "of two hands, described": telling.heard({**cat, "told": "A cat", "line": HANDS}, whose), "one letter": telling.heard({**cat, "told": "\U0001f408"}, whose)["told"]}
        want = {"with no words": {"told": "Theo’s drawing, in black, pink and purple, drawn in 32 seconds.", "label": "Play"}, "with some": {"told": "A cat.", "label": "Play Theo’s drawing, drawn in 32 seconds"}, "that end by themselves": "Is it a cat?",
                "a flip": "Theo’s drawing, in black, pink and purple, 12 pages, over 3 weeks.", "a photo and no line": {"told": None, "label": "Play Theo’s drawing"}, "nobody has looked": {"told": None, "label": "Play Theo’s drawing"},
                "wrapped": {"told": "A cat.", "label": "Play Theo’s drawing, drawn in 32 seconds"}, "wrapped, no words": {"told": "In black, pink and purple.", "label": "Play Theo’s drawing, drawn in 32 seconds"}, "none at all": {"told": None, "label": "Play Theo’s drawing"},
                "of two hands": {"told": "Theo’s drawing, in black, pink and purple.", "label": "Play"}, "of two hands, described": {"told": "A cat.", "label": "Play Theo’s drawing"}, "one letter": "\U0001f408."}
        check("a player says what it shows and then what a press does", said == want, json.dumps({k: v for k, v in said.items() if v != want[k]}, ensure_ascii=False))
        # TWO HANDS, the site's own (posts.hands_states; a quote's small card, reposts.Quoted): the picture has two people's colours in it, so it is told in its
        # maker's words alone.
        from types import SimpleNamespace
        from social import words
        from social.reposts import Quoted
        with app.test_request_context("/"):
            two = Quoted._both(SimpleNamespace(_hands={1: {"view": "both"}}, _both_lines={}), SimpleNamespace(id=1, two_hands=True, skribl_id="x"), cat, {})
        hands = [[words.heard("Theo Lin", sk)["told"], words.heard_as("Theo", sk), words.said_inks(sk)] for sk in ({**cat, "api": "/x"}, two, {**cat, "told": "A cat", "api": "/x"}, cat, {**cat, "wrap": {}})]
        check("...and one of two hands is told in its maker's words alone, on its card, on a tile and in a quote", hands == [[None, "Theo, drawn in 32 seconds", ""]] * 2 + [["A cat.", "Theo. A cat. Drawn in 32 seconds", ""], ["Theo’s drawing, in black, pink and purple, drawn in 32 seconds.", "Theo, in black, pink and purple, drawn in 32 seconds", "black, pink and purple"],
                                                                                                                                       ["In black, pink and purple.", "Theo, drawn in 32 seconds", ""]], json.dumps(hands, ensure_ascii=False))
        named = [telling.heard_as("Our cat, art by Theo", cat), telling.heard_as("Our cat, art by Theo", {**cat, "told": "A cat"}), telling.heard_as("Is it a cat?", {**cat, "told": "A cat"}), telling.heard_as("Our cat", {**cat, "told": "A cat", "wrap": {}}), telling.heard_as("Our cat", None)]
        check("...and a link with a drawing in it is named with what it shows, but for a wrapped one", named == ["Our cat, art by Theo, in black, pink and purple, drawn in 32 seconds", "Our cat, art by Theo. A cat. Drawn in 32 seconds", "Is it a cat? A cat. Drawn in 32 seconds",
              "Our cat, drawn in 32 seconds", "Our cat"], json.dumps(named, ensure_ascii=False))

    @part(2)
    def _():
        s = See(b, juno, before=QUIET)
        s.pg.goto(BASE + "/skribl-pad")
        s.pg.wait_for_function(waits.EDITOR_UP)
        s.pg.evaluate("() => skriblLoadVendor('describe').then(() => SkriblDescribe.ready())")
        ramp = range(0, 256, 17)
        cols = [f"#{r:02x}{g:02x}{u:02x}" for r in ramp for g in ramp for u in ramp]
        there = s.pg.evaluate("(l) => l.map(SkriblDescribe.inkName)", cols)
        unlike = [(c, telling.ink_name(c), n) for c, n in zip(cols, there) if telling.ink_name(c) != n]
        check(f"the page names every colour as the server does ({len(cols)} of them, all round and all through)", not unlike, json.dumps(unlike[:12]))
        draws = [drawing(), drawing([]), drawing([line(PAPER, (.1, .8), (.9, .8), size=40), line(RED, (.1, .7), (.9, .7), size=9)], photo=photo()), frames(HOUSE[:1], HOUSE[2:3], [line("#00a95c", (.2, .2), (.8, .8), size=30)]),
                 drawing([line(c, (.1, .1 * i), (.9, .1 * i), size=3 + i) for i, c in enumerate(("#ff48b0", "#00a95c", "#0078bf", "#ffe800", INK, VIOLET), 1)]),
                 {"frames": [None, "x", {"strokes": [None, {"x": 1}, {"x": 1, "y": 2, "size": 3, "color": "red"}, {"x": 5, "y": 2, "size": 3, "color": "#FF48B0AA"}]}]},
                 {"strokes": drawing()["frames"][0]["strokes"]}, {"frames": [{**drawing([line(RED, (.1, .2), (.9, .2), size=9, erase=True), line(PAPER, (.1, .8), (.9, .8))])["frames"][0]}]},
                 said_as([line(f"#0000{i:02x}", (.1, .08 * i), (.9, .08 * i), size=3 + i) for i in range(1, 12)], {f"#0000{i:02x}": c for i, c in enumerate(("rgba(255, 72, 176, 0.72)", "RGBA(0,169,92,.5)", "rgb(0, 120, 191)", "rgba(300, 0, 0, 1)", "rgba(255, 232, 0, 0.0)",
                                                                                                                            "rgba(139, 90, 43)", "rgba(1, 2, 3, 0.5.0)", "rgba(1, 2, 3, 1e-9)", "#ff6c2f80", "#abc", "hsl(1, 2%, 3%)"), 1)}),
                 said_as([line(VIOLET, (.1, .2), (.9, .2), size=9), line("#dfe8f5", (.1, .7), (.9, .7), size=60, pen="water", wc={"p": []}), line(RED, (.1, .1), (.9, .1), size=60, pen="water", wc={"do": "dry"})], {VIOLET: "rgba(124, 92, 255, 0.4)"}), *DEMO.values()]
        mine, theirs = [telling.inks_of(d) for d in draws], s.pg.evaluate("(l) => l.map(SkriblDescribe.inksOf)", draws)
        check("...and every drawing's colours, in the same order", mine == theirs, json.dumps([mine, theirs]))
        ink_sets, ms = ["", "black", "black pink", "black pink purple", "black pink purple red green"], [0, 900, 1499, 1500, 31999, 59499, 59500, 90000, 3569999, 3570000, 3599000, 3900000, 7200000, 9e7]
        both = [[telling.said_inks(x) for x in ink_sets], [telling.spoken(x) for x in ms]]
        page = s.pg.evaluate("([i, m]) => [i.map(SkriblDescribe.saidInks), m.map(SkriblDescribe.spoken)]", [ink_sets, ms])
        check("...and says them, and a time, in the same words", both == page, json.dumps([both, page]))
        items = [({"drawn": 32000}, {"drawn": 32000}), ({"pages": 12, "over": 3 * 7 * 864e5}, {"pages": 12, "over": 3 * 7 * 864e5}), ({"drawn": 3900000, "over": 864e5 * 1.9}, {"drawn": 3900000, "over": 864e5 * 1.9}), ({"drawn": 5e6, "over": 864e5 * 400}, {"drawn": 5e6, "over": 864e5 * 400}), ({}, {})]
        want = [telling.heard({"told": None, "inks": telling.inks_of(draws[0]), "line": ln}, "Juno’s drawing")["told"] for ln, _o in items] + [telling.heard({"told": None, "inks": "", "line": {}}, "Juno’s drawing")["label"] + "."]
        got = s.pg.evaluate("([d, l, none]) => l.map((o) => SkriblDescribe.hears({ name: 'Juno', kind: 'drawing', frames: d.frames, ...o })).concat(SkriblDescribe.hears({ name: 'Juno', kind: 'drawing', frames: none.frames }))", [draws[0], [o for _l, o in items], draws[1]])
        check("...and the whole of what is heard where nothing is written", want == got, json.dumps([want, got], ensure_ascii=False))
        s.close()

    @part(3)
    def _():
        J = Asks(juno)
        pid, sid = post("Come by.", more={"told": "  " + SAID.replace(" roof", "\n roof") + "\u202e "})
        t, inks, stored = kept(sid)
        check("a post keeps what its maker says it shows, as one line with its spaces tidied and nothing in it that turns a line of text around; the colours it is drawn in beside it; and nothing that is stored of the drawing has a word of it",
              t == SAID and inks == "black purple" and "zephyrine" not in stored and "told" not in json.loads(stored), json.dumps([t, inks, "zephyrine" in stored]))
        a = J.post("/posts", {"words": "Again", "key": "k" * 24, "payload": {**drawing(), "told": SAID}})
        again = J.post("/posts", {"words": "Again", "key": "k" * 24, "payload": {**drawing(), "told": SAID}})
        plain = J.post("/posts", {"words": "None", "payload": {**drawing(), "told": "   "}})
        check("...and says so, pressed again too, so whoever has the words may stop keeping them; and never where there are none", a.get("told") is True and again.get("told") is True and again.get("again") is True and plain.get("ok") and "told" not in plain and kept(sid_of(plain["post"]))[0] is None,
              json.dumps([a, again, plain]))
        n = OWN.connect().execute("select count(*) from social_posts").fetchone()[0]
        bad = [J.ask("/posts", {"words": "x", "payload": {**drawing(), "told": v}}) for v in ("é" * 501, "\U0001f408" * 251, 7, ["a"], {"a": 1})]
        fits = J.post("/posts", {"words": "Just", "payload": {**drawing(), "told": "\U0001f408" * 250}})
        check("too long, or no words at all, is refused in words for the person and nothing is posted; five hundred letters as a phone counts them is not", [r.status_code for r in bad] == [400] * 5 and "500" in bad[0].get_json()["message"] and "500" in bad[1].get_json()["message"]
              and OWN.connect().execute("select count(*) from social_posts").fetchone()[0] == n + 1 and fits.get("told") is True, json.dumps([r.get_json() for r in bad] + [fits]))
        edit = lambda p, **more: (J.post(f"/p/{p}/edit", {"payload": {**drawing([*HOUSE, line(RED, (.4, .1), (.6, .1))]), **more}}), sid_of(p))  # noqa: E731
        _r, s2 = edit(pid)
        was = [kept(s2)[:2], kept(sid) and kept(sid)[0]]
        _r, s3 = edit(pid, told=MORE)
        other = kept(s3)[0]
        _r, s4 = edit(pid, told="")
        check("an edit that says nothing of it leaves it, on the newest drawing alone, and the colours are the new drawing's; one that says others, or none, is taken at its word", was == [(SAID, "black purple red"), None] and other == MORE and kept(s4)[0] is None and len({sid, s2, s3, s4}) == 4,
              json.dumps([was, other, kept(s4) and kept(s4)[0]]))
        # DESCRIBED SOMEWHERE ELSE MEANWHILE: a change says what it was as it was fetched beside what it is, and one that never touched it takes nothing off.
        J.post(f"/p/{pid}/told", {"told": SAID})
        r5, s5 = edit(pid, told="", toldWas="")
        r6, s6 = edit(pid, told=MORE, toldWas=MORE)
        stays = [kept(s5)[0] or kept(s6)[0], kept(s6)[0]]
        r7, s7 = edit(pid, told=MORE, toldWas="")
        theirs = kept(s7)[0]
        r8, s8 = edit(pid, told="", toldWas=MORE)
        check("an edit that was opened before it was described, and never touched that, leaves what is there; one that did is taken at its word, words or none; and it says when it has them, so whoever does may stop keeping them", stays == [SAID, SAID] and theirs == MORE and kept(s8)[0] is None
              and [r.get("told") for r in (r5, r6, r7, r8)] == [True, True, True, None] and "toldWas" not in kept(s7)[2], json.dumps([stays, theirs, kept(s8)[0], r5, r8]))
        q, qs = post("Mine again.", more={"told": SAID})
        got = J.c.get(f"/p/{q}/again", headers=J.h, base_url=BASE).get_json()
        for_edit = J.c.get(f"/api/skribls/{qs}?for=edit", base_url=BASE).get_json()["skribl"]
        anybody = [Asks(w).c.get(f"/api/skribls/{qs}", base_url=BASE).get_data(as_text=True) for w in (None, owner)]
        check("posted again, or opened to be changed, it comes with the drawing; a play of the drawing has none of it", got["payload"].get("told") == SAID and "toldWas" not in got["payload"] and for_edit.get("told") == for_edit.get("toldWas") == SAID and not any("zephyrine" in x for x in anybody), json.dumps([got["payload"].get("told"), for_edit.get("told")]))
        J.ask(f"/p/{q}/studio", {})
        d = [r[0] if isinstance(r[0], str) else json.dumps(r[0]) for r in OWN.connect().execute("select payload_json from skribl_drafts").fetchall()]
        check("back in the Studio, a draft again, it has it", any(json.loads(x).get("told") == SAID for x in d), str(len(d)))
        with app.app_context():
            from skribl.drafts import get_draft, save_draft
            say = lambda p, i=None: save_draft(juno[1], {**{k: v for k, v in drawing().items() if not k.startswith("thumb")}, **p}, kind="pad", title="A draft", public_id=i)  # noqa: E731
            i = say({"told": SAID, "bloob": None})["id"]
            db.session.commit()
            seen = []
            for more in ({}, {"told": MORE, "bloob": None}, {"told": "", "bloob": None}):      # (a page from before there was this, one that knows of it, and none)
                say(more, i)
                db.session.commit()
                seen.append(get_draft(juno[1], i)["payload"].get("told"))
        check("a draft saved again by a page that never heard of it keeps it; one that says others, or none, is taken at its word", seen[:2] == [SAID, MORE] and not seen[2], json.dumps(seen))
        made = [J.ask(f"/p/{pid}/comments", {"words": "Drawn", "payload": {**drawing(), "told": SAID}}), J.ask("/letters", {"to": "mr_bloob", "payload": {**drawing(), "told": SAID}}), J.ask("/you/face", {"payload": {**drawing(), "told": SAID}})]
        rows_ = OWN.connect().execute("select count(*) from skribl_posts where told = ?", (SAID,)).fetchone()[0]
        check("a comment, a letter and a face take none, handed some: nothing on their sheets asks for it", all(r.status_code < 300 for r in made) and rows_ == 1, json.dumps([[r.status_code for r in made], rows_]))      # (the one posted twice by its key, above)

    @part(4)
    def _():
        D, d = post("With words.", more={"told": SAID})
        N, n = post("With none.")
        cloth = Image.new("RGB", (816, 612), "#c79a5b")
        X, x = post("Wrapped.", more={"told": SAID, "wrap": {"paper": {"see": 0}}, "wrapPaper": url(cloth)})
        F, f = post("A flip.", more={**frames(HOUSE, HOUSE, HOUSE), "playbackMode": "flip", "fps": 4})
        took = "drawn in 3 seconds"
        want = {d: f"{SAID} Play Juno’s drawing, {took}", n: f"Juno’s drawing, {KNOWN}, {took}. Play", x: f"Open Juno’s drawing, {took}", f: f"Juno’s Flip, {KNOWN}, 3 pages. Play"}
        places = {"Home": (owner, "/?feed=everyone"), "their page": (None, "/@juno"), "BloobToob": (owner, "/bloobtoob?show=everyone&start=" + D), "the post": (None, "/p/{}"), "to its maker": (juno, "/p/{}")}
        got, wrong = {}, {}
        for where, (who, path) in places.items():
            for pid, sid in ((D, d), (N, n), (X, x), (F, f)):
                if where == "BloobToob" and pid not in (D, N):
                    continue
                hears = heard(who, path.format(pid), sid)
                got[f"{where}: {sid}"] = hears
                if not hears or any(h != want[sid] for h in hears):
                    wrong[f"{where}: {sid}"] = [hears, want[sid]]
        check("every player of a drawing says what it shows first, and then what a press does: on Home, a page of theirs, BloobToob and the post itself; one nobody has described says its colours and how long it took, or how many pages it has; and one in its paper gives nothing away",
              not wrong and len(got) == 18, json.dumps(wrong, ensure_ascii=False)[:900])
        for title, more in (("Told", {"told": SAID}), ("Not told", {}), ("In paper", {"told": SAID, "wrap": {"paper": {"see": 0}}, "wrapPaper": url(cloth)})):
            assert Asks(juno).post("/posts", {"art": True, "title": title, "payload": {**drawing(), **more}}).get("ok")
        gal = html.unescape(Asks(owner).page("/explore"))
        tiles = [t for t in re.findall(r'aria-label="([^"]*)"', gal) if ", art by " in t]
        check("a tile of the Gallery is named with it too, and one in its paper is not", tiles[:3] == ["In paper, art by Juno Park, drawn in 3 seconds", f"Not told, art by Juno Park, {KNOWN}, drawn in 3 seconds", f"Told, art by Juno Park. {SAID} Drawn in 3 seconds"], json.dumps(tiles, ensure_ascii=False)[:600])
        link = {sid: Asks(None).page("/s/" + sid) for sid in (d, n, x)}
        pick = lambda sid, rx: html.unescape((re.findall(rx, link[sid]) or [""])[0])  # noqa: E731
        alts = {sid: pick(sid, r'<meta property="og:image:alt" content="([^"]*)"') for sid in link}
        drawn = {sid: pick(sid, r'<canvas[^>]*id="canvas"[^>]*aria-label="([^"]*)"') for sid in link}
        check("its own link says it, and so does the picture a shared link shows; a wrapped one says neither its words nor its colours", SAID in alts[d] and KNOWN in alts[n] and SAID in drawn[d] and KNOWN in drawn[n]
              and not any("zephyrine" in t or "purple" in t for t in (alts[x], drawn[x])), json.dumps([alts, drawn], ensure_ascii=False))
        # ...AND A POST'S OWN ADDRESS, which is the one Share and Copy link give.
        A = Asks(juno).post("/posts", {"art": True, "title": "Our house.", "payload": drawing()})["post"]
        W = Asks(juno).post("/posts", {"words": "Only words."})["post"]
        both = {pid: [html.unescape(t) for t in re.findall(r'<meta (?:property|name)="(?:og|twitter):image:alt" content="([^"]*)"', Asks(None).page("/p/" + pid))] for pid in (D, N, X, A, W, F)}
        its = {D: SAID, N: f"Juno’s drawing, {KNOWN}, {took}", X: f"Juno’s drawing, {took}", A: f"Our house, {KNOWN}, {took}", W: "Blooby", F: f"Juno’s Flip, {KNOWN}, 3 pages"}
        check("...and so does the picture of a post that is shared: its maker's words, or what it knows by itself after its title or whose it is; a wrapped one's how long it took, and no more; words alone, Blooby's own", all(v == [its[k]] * 2 for k, v in both.items()), json.dumps({k: [v, its[k]] for k, v in both.items() if v != [its[k]] * 2}, ensure_ascii=False))
        # A small picture of it, in a quote and among a drawing's draw-backs, says it where it stands.
        B, J = Asks(owner), Asks(juno)
        Q = B.post("/posts", {"words": "Look.", "quote": D})["post"]
        Q0 = B.post("/posts", {"words": "And this.", "quote": N})["post"]
        G = J.post("/posts", {"words": "Drawn back.", "draw_back": post("Draw on this.", who=owner)[0], "payload": drawing()})["post"]
        J.post(f"/p/{G}/told", {"told": SAID})
        ground = OWN.connect().execute("select o.public_id from social_posts p join social_posts o on o.id = p.drawn_on_id where p.public_id = ?", (G,)).fetchone()[0]
        small = {"a quote": "/p/" + Q, "a quote of one nobody described": "/p/" + Q0, "its draw-backs": f"/p/{ground}/draw-backs"}
        in_ = {k: [html.unescape(x).strip() for x in re.findall(r'<span class="sr">([^<]*)</span>', (J if k == "its draw-backs" else B).page(p)) if "zephyrine" in x or KNOWN in x.lower()] for k, p in small.items()}
        hers = [html.unescape(x) for x in re.findall(r'aria-label="([^"]*)"', B.page(small["its draw-backs"])) if "zephyrine" in x]      # (to whoever drew what they answer, each is a tile with a name of its own)
        check("a small picture of one says it where it stands: in a quote, and among the draw-backs", in_["a quote"] == [SAID] and in_["a quote of one nobody described"] == [f"I{KNOWN[1:]}."] and in_["its draw-backs"][:1] == [SAID] and len(hers) == 1 and SAID in hers[0], json.dumps([in_, hers], ensure_ascii=False))
        # NOBODY WHO CAN SEE IS SHOWN IT.
        shown = {}
        SEEN = """(w) => { const o = []; if (document.body.innerText.includes(w)) o.push('in its words: ' + document.body.innerText.split('\\n').find((l) => l.includes(w)));
          document.querySelectorAll('[title], [data-tip], [placeholder], input, textarea').forEach((e) => { if ([e.title, e.getAttribute('data-tip'), e.placeholder, e.value].some((v) => (v || '').includes(w))) o.push('in a ' + e.tagName); });
          document.querySelectorAll('.sr').forEach((e) => { const r = e.getBoundingClientRect(); if (e.textContent.includes(w) && r.width * r.height > 4) o.push('a hidden word ' + r.width + ' by ' + r.height); });
          return o; }"""
        for who, name in ((owner, "a friend"), (juno, "its maker")):
            s = See(b, who, before=QUIET, **PHONE)
            for path in ("/?feed=everyone", "/p/" + D, "/explore", "/@juno", "/bloobtoob?show=everyone&start=" + D, "/s/" + d, "/p/" + X, "/p/" + Q, f"/p/{ground}/draw-backs"):
                s.pg.goto(BASE + path)
                s.pg.wait_for_timeout(250)
                z = s.pg.evaluate(SEEN, "zephyrine")
                # (innerText leaves out what is not painted, but not what is painted a pixel big: .sr is asked by its size.)
                z = [q for q in z if not q.startswith("in its words") or not s.pg.evaluate("(w) => [...document.querySelectorAll('.sr')].some((e) => e.textContent.includes(w))", "zephyrine")]
                if z:
                    shown[f"{name}, {path}"] = z
            s.close()
        check("not a word of it is painted anywhere, for a friend or for its maker", not shown, json.dumps(shown, ensure_ascii=False)[:700])
        opens = lambda who, p: any("zephyrine" in x for x in re.findall(r'data-told="([^"]*)"', Asks(who).page(p)))  # noqa: E731
        others = [p for w in (owner, None) for p in ("/p/" + D, "/?feed=everyone" if w else "/@juno") if opens(w, p)]
        check("...and what its ⋯ would open with is on its maker's page alone", not others and opens(juno, "/p/" + D), str(others))
        # Opened, a wrapped one says it.
        s = See(b, owner, before=QUIET, **PHONE)
        s.pg.goto(BASE + "/p/" + X)
        name = lambda: s.pg.evaluate("() => document.querySelector('.post-page .skribl-inline').getAttribute('aria-label')")  # noqa: E731
        s.pg.wait_for_function("() => document.querySelector('.post-page .skribl-inline').classList.contains('is-wrapped')")
        shut = name()
        s.pg.locator(".post-page .skribl-inline.is-wrapped").first.tap()
        s.pg.wait_for_function("() => !document.querySelector('.post-page .skribl-inline').classList.contains('is-wrapped')", timeout=15000)
        s.pg.wait_for_function("(w) => document.querySelector('.post-page .skribl-inline').getAttribute('aria-label').includes(w)", arg="zephyrine", timeout=8000)
        check("a wrapped one says it once its paper is off", "zephyrine" not in shut and "purple" not in shut and name().startswith(SAID), json.dumps([shut, name()], ensure_ascii=False))
        # ...with nothing written, the colours it is drawn in.
        Y, _y = post("Wrapped too.", more={"wrap": {"paper": {"see": 0}}, "wrapPaper": url(cloth)})
        s.pg.goto(BASE + "/p/" + Y)
        s.pg.wait_for_function("() => document.querySelector('.post-page .skribl-inline').classList.contains('is-wrapped')")
        s.pg.wait_for_timeout(300)
        shut = name()
        s.pg.locator(".post-page .skribl-inline.is-wrapped").first.tap()
        s.pg.wait_for_function("() => !document.querySelector('.post-page .skribl-inline').classList.contains('is-wrapped')", timeout=15000)
        s.pg.wait_for_timeout(120)
        check("...and one nobody described says then what it is drawn in; until then whose it is and how long it took, once", shut == f"Open Juno’s drawing, {took}" and re.sub("Pause", "Play", name()) == f"I{KNOWN[1:]}. Play Juno’s drawing, {took}", json.dumps([shut, name()], ensure_ascii=False))
        link = See(b, None, before=QUIET, **PHONE)
        link.pg.goto(BASE + "/s/" + sid_of(Y))
        shut = link.pg.evaluate("() => document.getElementById('canvas').getAttribute('aria-label')")
        link.pg.locator(".wrap-open-tag, .wrap-open").first.click(force=True)
        link.pg.wait_for_function("(w) => document.getElementById('canvas').getAttribute('aria-label').startsWith(w)", arg=f"I{KNOWN[1:]}.", timeout=15000)
        check("...and so on its own link's page", "black" not in shut, shut)
        link.close()
        # A DRAW-BACK: the time is its two hands', and who they are, which its player says as it always has.
        s.pg.goto(BASE + "/@juno")
        s.pg.wait_for_function("(p) => /sec/.test((document.querySelector('[data-post=\"' + p + '\"] .skribl-inline') || { getAttribute() { return ''; } }).getAttribute('aria-label') || '')", arg=G)
        back = s.pg.evaluate("(p) => { const e = document.querySelector('[data-post=\"' + p + '\"] .skribl-inline'); return [e.getAttribute('aria-label'), e.querySelector('.skribl-inline-play').textContent.trim()]; }", G)
        check("a draw-back says whose hands it is and their time together, described or not", back[1] and " + Juno · " in back[1] and back[0] == f"{SAID} Play Juno’s drawing, {back[1]}", json.dumps(back, ensure_ascii=False))
        # ...and played there, its line says each hand's own time (which had the same name in the player's file, for an hour, as whether there are two).
        s.pg.evaluate("(p) => document.querySelector('[data-post=\"' + p + '\"] .skribl-inline').scrollIntoView({ block: 'center' })", G)
        s.pg.locator(f'[data-post="{G}"] .skribl-inline').tap()
        s.pg.wait_for_function("(p) => /Drawn in/.test(document.querySelector('[data-post=\"' + p + '\"]').innerText)", arg=G)
        s.pg.wait_for_timeout(500)
        says = s.pg.evaluate("(p) => (document.querySelector('[data-post=\"' + p + '\"]').innerText.match(/Drawn in[^\\n·]*/) || [''])[0].trim()", G)
        check("...and played, the line under it says each hand's own", re.fullmatch(r"Drawn in \d+ sec \+ \d+ sec", says), says)
        # ON A PAGE OF CARDS THE PLAYER HAS ITS OWN WORDS FOR THE TIME: said once, whoever says it.
        s.pg.goto(BASE + "/@juno")
        s.pg.wait_for_function("() => [...document.querySelectorAll('.post-card .skribl-inline')].some((e) => e.classList.contains('is-says'))")
        s.pg.wait_for_timeout(300)
        cards_ = s.pg.evaluate("(l) => l.map((id) => { const e = document.querySelector('.skribl-inline[data-skribl-id=\"' + id + '\"]'); return e && e.getAttribute('aria-label').replace('Pause', 'Play'); })", [d, n, x, f])
        check("...and on a page of cards, where the play button says the time as well, each is called what it is called everywhere: the time once", cards_ == [want[k] for k in (d, n, x, f)], json.dumps(cards_, ensure_ascii=False))
        s.pg.goto(BASE + "/p/" + D)
        s.pg.wait_for_function("() => /Pause/.test(document.querySelector('.post-page .skribl-inline').getAttribute('aria-label'))", timeout=15000)
        plays = name()
        s.pg.wait_for_function("() => !/Pause/.test(document.querySelector('.post-page .skribl-inline').getAttribute('aria-label'))", timeout=15000)
        check("...and while it plays a press is said to pause it, the words before that as they were", plays == f"{SAID} Pause Juno’s drawing, {took}" and name() == want[d], json.dumps([plays, name()], ensure_ascii=False))
        s.close()

    # What is on the page of the small place: `P` the sheet, and everything in it that has to be in sight.
    PLACE = """(q) => { const P = document.querySelector(q), r = (e) => { const c = e.getBoundingClientRect(); return [c.left, c.top, c.right, c.bottom].map((v) => Math.round(v * 10) / 10); }, vv = window.visualViewport;
      const pic = P.querySelector('.tell-pic'), box = P.querySelector('textarea'), done = P.querySelector('.post-submit, .btn'), hit = (e) => { const c = e.getBoundingClientRect(), h = document.elementFromPoint(c.left + c.width / 2, c.top + c.height / 2); return e === h || e.contains(h); };
      return { sheet: r(P), pic: r(pic.firstElementChild || pic), frame: r(pic.matches('[data-tell-pic]') ? pic.firstElementChild : pic), box: r(box), done: r(done), over: P.scrollHeight - P.clientHeight, foot: vv.height, on: [hit(box), hit(done)], caret: document.activeElement === box, size: parseFloat(getComputedStyle(box).fontSize),
        named: (document.getElementById(P.getAttribute('aria-labelledby')) || {}).textContent, modal: P.getAttribute('role') + ' ' + P.getAttribute('aria-modal') }; }"""

    # ...once it has risen: its foot on the screen's, or a desk's card in the middle of it, and nothing of it under way.
    RISEN = """(q) => { const e = document.querySelector(q), r = e.getBoundingClientRect(); return e.getAnimations().every((a) => a.playState !== 'running') && (Math.abs(r.bottom - innerHeight) < 1.5 || Math.abs((r.top + r.bottom) / 2 - innerHeight / 2) < 2); }"""

    # ...and once it has stopped moving: eight frames the same, whatever moved it (the site's sheet glides up on the keys; how long, a browser says).
    STILL = """(q) => new Promise((ok) => { const e = document.querySelector(q); let was = '', n = 0; (function f() { const r = e.getBoundingClientRect(), k = [r.top, r.bottom, e.scrollHeight].join();
      n = k === was ? n + 1 : 0; was = k; if (n > 8) ok(true); else requestAnimationFrame(f); })(); })"""

    def keys(s, k, q, page=None):
        """A keyboard of `k` px, and the place `q` where it comes to rest over it."""
        s.pg.evaluate("(k) => __keyboard(k)", k)
        s.pg.wait_for_timeout(80)
        (page or s.pg).evaluate(STILL, q)

    def stands(z, foot, least=120):
        """The place whole over whatever is at the foot of the screen: its drawing, its box and Done in sight, nothing to scroll."""
        return (z["over"] <= 0 and z["on"] == [True, True] and z["caret"] and z["size"] >= 16 and z["sheet"][1] >= 0 and z["done"][3] <= foot + .5 and z["pic"][3] <= z["box"][1] and z["box"][3] <= z["done"][1] and z["pic"][2] - z["pic"][0] >= least and z["pic"] == z["frame"]
                and z["named"] == "Describe it for somebody who can’t see it" and z["modal"] == "dialog true")

    @part(5)
    def _():
        D, d = post("Tell me.")
        s = See(b, juno, before=QUIET, **OWNERS)
        frame(s.pg)
        s.pg.goto(BASE + "/p/" + D)
        name = lambda: s.pg.evaluate("() => document.querySelector('.post-page .skribl-inline').getAttribute('aria-label').replace('Pause', 'Play')")  # noqa: E731
        menu = lambda q=s: (q.pg.locator("[data-post-menu]").first.click(), q.pg.wait_for_timeout(420))  # noqa: E731
        row = lambda q: q.pg.evaluate("() => { const e = document.querySelector('[data-act=\"describe\"]'); return !!e && e.getClientRects().length > 0; }")  # noqa: E731
        first = name()
        menu()
        acts = s.pg.evaluate("() => [...document.querySelectorAll('#postSheet [data-act]')].filter((e) => e.getClientRects().length).map((e) => e.dataset.act)")
        check("on your own drawing's ⋯ there is Describe it, right under Edit post", acts[:3] == ["edit", "describe", "bookmark"], json.dumps(acts))
        s.pg.locator('[data-act="describe"]').tap()
        s.pg.wait_for_function("() => document.getElementById('tellSheet').classList.contains('is-open')")
        s.pg.wait_for_function(RISEN, arg="#tellSheet .make-sheet")
        low = s.pg.evaluate(PLACE, "#tellSheet .make-sheet")
        keys(s, KEYS, "#tellSheet .make-sheet")
        up = s.pg.evaluate(PLACE, "#tellSheet .make-sheet")
        size = lambda z: [round(z["pic"][2] - z["pic"][0]), round(z["pic"][3] - z["pic"][1])]  # noqa: E731
        check("it opens the small place: the drawing, a box with the caret in it, and Done, whole on the owner's phone; and over its keyboard too, the drawing the size it was", stands(low, 812 - HOME) and stands(up, 812 - KEYS) and size(low) == size(up), json.dumps([low, up]))
        s.pg.keyboard.insert_text(SAID)
        s.pg.locator("#tellSheet .btn").tap()
        s.pg.wait_for_function("(w) => document.querySelector('.post-page .skribl-inline').getAttribute('aria-label').includes(w)", arg="zephyrine")
        toast = s.pg.evaluate("() => [...document.querySelectorAll('[role=status]')].map((e) => e.textContent.trim()).filter((t) => /read aloud/.test(t))")
        check("Done puts it on the drawing: the player that is there says it at once, the page says it is saved, and the post is not marked edited", name() == f"{SAID} Play Juno’s drawing, drawn in 3 seconds" and "in black and purple" in first and kept(d)[0] == SAID and any("Saved." in t for t in toast)
              and OWN.connect().execute("select edited_at from social_posts where public_id = ?", (D,)).fetchone()[0] is None and sid_of(D) == d, json.dumps([first, name(), toast], ensure_ascii=False))
        s.pg.evaluate("() => __keyboard(0)")
        s.pg.wait_for_timeout(300)
        menu()
        s.pg.locator('[data-act="describe"]').tap()
        s.pg.wait_for_timeout(500)
        there = s.pg.evaluate("() => { const t = document.querySelector('#tellSheet textarea'); return [t.value, t.selectionStart]; }")
        # BY KEYBOARD: round and round between the box and Done, and never out of the place (Tab stopped at Done, and the words could not be come back to).
        stops = []
        for key in ("Tab", "Tab", "Shift+Tab", "Shift+Tab"):
            s.pg.keyboard.press(key)
            stops.append(s.pg.evaluate("() => document.activeElement.tagName"))
        check("by keyboard the box can be come back to, and nothing outside the place is reached", stops == ["BUTTON", "TEXTAREA", "BUTTON", "TEXTAREA"], json.dumps(stops))
        s.pg.keyboard.press("Escape")
        s.pg.wait_for_timeout(500)
        same = kept(d)[0]
        menu()
        s.pg.locator('[data-act="describe"]').tap()
        s.pg.wait_for_timeout(500)
        s.pg.locator("#tellSheet textarea").fill("")
        s.pg.locator("#tellSheet .make-scrim").click(position={"x": 200, "y": 40})
        s.pg.wait_for_function("(w) => !document.querySelector('.post-page .skribl-inline').getAttribute('aria-label').includes(w)", arg="zephyrine")
        check("opened again it has the words, the caret after them; and any way out of it keeps what is there: Escape with nothing changed, and a tap on the dim with the box emptied, which takes them off", there == [SAID, len(SAID)] and same == SAID and kept(d)[0] is None and name() == first, json.dumps([there, same, kept(d)[0], name()], ensure_ascii=False))
        s.close()
        o = See(b, owner, before=QUIET, **OWNERS)
        o.pg.goto(BASE + "/p/" + D)
        menu(o)
        theirs = row(o)
        o.close()
        B = Asks(owner)
        no = {"somebody else": B.ask(f"/p/{D}/told", {"told": "x"}).status_code, "signed out": Asks(None).ask(f"/p/{D}/told", {"told": "x"}).status_code, "no words": Asks(juno).ask(f"/p/{D}/told", {"said": "x"}).status_code,
              "too long": Asks(juno).ask(f"/p/{D}/told", {"told": "é" * 501}).status_code, "a drawing in a post, by its own address": Asks(juno).ask(f"/b/{d}/told", {"told": "x"}).status_code, "none there": Asks(juno).ask("/p/P-nothere/told", {"told": "x"}).status_code,
              "somebody else's drawing": B.ask(f"/b/{d}/told", {"told": "x"}).status_code}
        bare = Asks(juno)
        bare.h = {}
        no["with no token"] = bare.ask(f"/p/{D}/told", {"told": "x"}).status_code
        check("nobody else has the row, and it is refused to anybody but its maker, or without the page's own token, and nothing is changed", not theirs and no == {"somebody else": 404, "signed out": 403, "no words": 400, "too long": 400, "a drawing in a post, by its own address": 404, "none there": 404, "somebody else's drawing": 404, "with no token": 403}
              and kept(d)[0] is None, json.dumps([theirs, no]))
        with app.app_context():
            from skribl import create_post, set_post_visibility
            made = create_post({**drawing(), "visibility": "public"}, author_id=juno[1])
            db.session.commit()
            loose = made.public_id
        # What is in a comment or a letter, and a face, take none: a report of one shows no such words to whoever answers it.
        J = Asks(juno)
        J.ask(f"/p/{post('A comment here.')[0]}/comments", {"words": "Drawn", "payload": drawing()}), J.ask("/letters", {"to": "mr_bloob", "payload": drawing()}), J.ask("/you/face", {"payload": drawing()})
        con = OWN.connect()
        others = {"a comment's": con.execute("select skribl_id from social_comments where skribl_id is not null order by id desc limit 1").fetchone()[0], "a letter's": con.execute("select skribl_id from social_letters order by id desc limit 1").fetchone()[0],
                  "a face": con.execute("select face_id from social_people where handle = 'juno'").fetchone()[0]}
        asked = {k: J.ask(f"/b/{v}/told", {"told": "Ha."}).status_code for k, v in others.items()}
        check("...and what is in a comment or a letter, or is a face, takes none by that address", asked == dict.fromkeys(others, 404) and not any(kept(v)[0] for v in others.values()), json.dumps([asked, others]))
        ok = Asks(juno).ask(f"/b/{loose}/told", {"told": MORE})
        says = heard(juno, "/b/" + loose, loose)
        others = B.ask(f"/b/{loose}/told", {"told": "x"}).status_code
        check("one of yours shown outside a post has it too, at its own address, and nobody else's words go on it", others == 404 and ok.status_code == 200 and kept(loose)[0] == MORE and says and all(q.startswith(MORE) for q in says) and "data-tell=\"/b/" in Asks(juno).page("/b/" + loose), json.dumps([ok.get_json(), says, others], ensure_ascii=False))
        with app.app_context():
            set_post_visibility(sid_of(D), "withheld", require_author=False)
            db.session.commit()
        down = Asks(juno).ask(f"/p/{D}/told", {"told": "x"})
        check("...and one that was taken down is as it was: no row, and no words put on it", down.status_code == 403 and kept(d)[0] is None and "data-tell=" not in Asks(juno).page("/p/" + D), json.dumps([down.status_code, down.get_json()]))

    @part(5)
    def _():
        # WHAT ITS PLAYER IS CALLED STRAIGHT AFTER is what it is called once the page is asked for again: one in its paper still opens, and gives nothing
        # away; a draw-back's time is its two hands'.
        cloth = Image.new("RGB", (816, 612), "#c79a5b")
        X = post("In its paper.", more={"wrap": {"paper": {"see": 0}}, "wrapPaper": url(cloth)})[0]
        G = Asks(juno).post("/posts", {"words": "Back to you.", "draw_back": post("Draw on this one.", who=owner)[0], "payload": drawing()})["post"]
        s = See(b, juno, before=QUIET, **OWNERS)
        NAME = """(p) => { const e = document.querySelector('[data-post="' + p + '"] .skribl-inline'); return e ? (e.getAttribute('aria-label') || '').replace('Pause', 'Play') : ''; }"""
        got = {}
        for k, pid in (("wrapped", X), ("a draw-back", G)):
            s.pg.goto(BASE + "/@juno")
            s.pg.wait_for_function(f"(p) => /sec/.test(({NAME})(p))", arg=pid)
            was = s.pg.evaluate(NAME, pid)
            s.pg.locator(f'[data-post="{pid}"] [data-post-menu]').first.click()
            s.pg.wait_for_timeout(420)
            s.pg.locator('[data-act="describe"]').tap()
            s.pg.wait_for_function("() => document.getElementById('tellSheet').classList.contains('is-open')")
            s.pg.keyboard.insert_text(MORE)
            s.pg.locator("#tellSheet .btn").tap()
            s.pg.wait_for_function("() => [...document.querySelectorAll('[role=status]')].some((e) => /Saved/.test(e.textContent))")
            at_once = s.pg.evaluate(NAME, pid)
            s.pg.reload()
            s.pg.wait_for_function(f"(p) => /sec/.test(({NAME})(p))", arg=pid)
            got[k] = [was, at_once, s.pg.evaluate(NAME, pid)]
        s.close()
        check("straight after, a wrapped one is still opened and gives nothing away, and a draw-back still says whose hands it is and their time, as they do when the page is asked for again",
              got["wrapped"] == ["Open Juno’s drawing, drawn in 3 seconds"] * 3 and got["a draw-back"][1] == got["a draw-back"][2] and re.fullmatch(re.escape(MORE) + r" Play Juno’s drawing, .+ \+ Juno · \d+ sec", got["a draw-back"][1]), json.dumps(got, ensure_ascii=False))

    @part(6)
    def _():
        D, d = post("On the train.")
        s = See(b, juno, before=QUIET, **OWNERS)
        s.pg.goto(BASE + "/p/" + D)
        there = lambda: s.pg.evaluate("() => document.querySelector('#tellSheet textarea').value")  # noqa: E731

        def place():
            s.pg.locator("[data-post-menu]").first.click()
            s.pg.wait_for_timeout(420)
            s.pg.locator('[data-act="describe"]').tap()
            s.pg.wait_for_function("() => document.getElementById('tellSheet').classList.contains('is-open')")
            s.pg.wait_for_timeout(120)

        place()
        s.pg.keyboard.insert_text(SAID)
        s.pg.route("**/told", lambda r: r.abort())
        s.pg.locator("#tellSheet .btn").tap()
        s.pg.wait_for_function("() => [...document.querySelectorAll('[role=status]')].some((e) => /still there/.test(e.textContent))")
        said = s.pg.evaluate("() => [...document.querySelectorAll('[role=status]')].map((e) => e.textContent.trim()).filter((t) => /still there/.test(t))[0]")
        s.pg.wait_for_timeout(200)
        s.pg.reload()
        place()
        first = there()
        s.pg.keyboard.insert_text(" Rain.")
        s.pg.goto(BASE + "/p/" + D)      # (the page left in the middle of a sentence, nothing pressed)
        place()
        half = there()
        s.pg.unroute("**/told")
        s.pg.locator("#tellSheet .btn").tap()
        s.pg.wait_for_function("(w) => document.querySelector('.post-page .skribl-inline').getAttribute('aria-label').includes(w)", arg="zephyrine")
        left = s.pg.evaluate("() => Object.keys(localStorage).filter((k) => k.indexOf('blooby.told.') === 0)")
        check("words that did not go are said not to have, and are in the box the next time; so are those of a page that was left in the middle of a sentence; once the site has them this device keeps none", "Your words are still there" in said and first == SAID and half == SAID + " Rain." and kept(d)[0] == half and not left,
              json.dumps([said, first, half, kept(d)[0], left], ensure_ascii=False))
        # HALF OF A SENTENCE ONLY LOOKED AT IS NOT SENT: what the site has is whole.
        whole = kept(d)[0]
        name = lambda: s.pg.evaluate("() => document.querySelector('.post-page .skribl-inline').getAttribute('aria-label')")  # noqa: E731
        line_ = lambda: s.pg.evaluate("() => document.getElementById('tellSays').textContent")  # noqa: E731
        shut = lambda: (s.pg.keyboard.press("Escape"), s.pg.wait_for_timeout(700))  # noqa: E731
        s.pg.wait_for_timeout(600)
        place()
        whole_says = line_()
        s.pg.locator("#tellSheet textarea").fill("A c")
        s.pg.goto(BASE + "/p/" + D)
        place()
        looked = [there(), line_()]
        shut()
        after = kept(d)[0]
        place()
        again = there()
        s.pg.locator("#tellSheet .btn").tap()
        s.pg.wait_for_function("() => document.querySelector('.post-page .skribl-inline').getAttribute('aria-label').startsWith('A c. ')")
        check("a rewrite left half done is in the box the next time, and its line says it is not saved; closed again with nothing pressed it is only looked at, and what the site has stays whole; Done sends it", whole_says == "It’s read aloud, not shown." and looked == ["A c", "Where you left off. It’s not saved yet."]
              and after == whole and again == "A c" and kept(d)[0] == "A c", json.dumps([whole_says, looked, after, again, kept(d)[0]], ensure_ascii=False))
        # ONE AT A TIME: written again while the first is on its way.
        held = []
        s.pg.route("**/told", lambda r: held.append(r))
        def write(words):
            place()
            was = there()
            s.pg.locator("#tellSheet textarea").fill(words)
            s.pg.locator("#tellSheet .btn").tap()
            s.pg.wait_for_timeout(600)
            return was
        write("First.")
        saw = write("Second.")
        one = len(held)
        held[0].continue_()
        for _i in range(40):
            if len(held) > 1:
                break
            s.pg.wait_for_timeout(50)
        held[1].abort()
        s.pg.wait_for_function("() => [...document.querySelectorAll('[role=status]')].some((e) => /still there/.test(e.textContent))")
        s.pg.wait_for_timeout(300)
        place()
        left_ = there()
        shut()
        mid = kept(d)[0]
        # ...and put back as it was while a change is on its way.
        write("Third.")
        n = len(held)
        write("First.")
        held[n - 1].continue_()
        for _i in range(40):
            if len(held) > n:
                break
            s.pg.wait_for_timeout(50)
        if len(held) > n:
            held[n].continue_()
        s.pg.wait_for_timeout(500)
        check("written again while the first is on its way they go in the order they were written, and an answer to the first takes nothing of the second from this device", one == 1 and saw == "First." and left_ == "Second." and mid == "First." and kept(d)[0] == "First.", json.dumps([one, saw, left_, mid, len(held), n, kept(d)[0]]))
        # THE POST CHANGED MEANWHILE: its drawing has another id, and the words are its post's.
        s.pg.unroute("**/told")
        s.pg.route("**/told", lambda r: r.abort())
        write("Never went.")
        Asks(juno).post(f"/p/{D}/edit", {"payload": drawing([*HOUSE, line(RED, (.4, .1), (.6, .1))])})
        s.pg.goto(BASE + "/p/" + D)
        place()
        check("...and words that did not go are still in the box once its post has been changed, whose drawing is another by then", there() == "Never went." and sid_of(D) != d and kept(sid_of(D))[0] == "First.", json.dumps([there(), kept(sid_of(D))[0]]))
        s.close()

    HINT = "() => document.getElementById('postTellHint').textContent"
    ROW = """() => { const v = (e) => !!e && e.getClientRects().length > 0, w = document.getElementById('postChoice-words'), t = document.getElementById('postTellBtn'), h = document.getElementById('postTellHint');
      return { button: v(w) && w.querySelector('.post-choice-says').textContent, up: w.getAttribute('aria-selected'), line: v(t) && t.textContent, high: Math.round(t.getBoundingClientRect().height), hint: v(h) && h.textContent, under: Math.round(document.getElementById('postFoot').getBoundingClientRect().top - document.getElementById('postTell').getBoundingClientRect().bottom),
        over: document.getElementById('postSheet').scrollHeight - document.getElementById('postSheet').clientHeight }; }"""

    def pad(where="the Pad", what=None, ctx=None, before=QUIET, **kw):
        """The Pad or Flip up, a drawing on it; `ctx`: the same browser again."""
        if ctx is None:
            s = See(b, juno, before=before, **(kw or OWNERS))
        else:
            s = ctx
            s.pg = s.ctx.new_page()
            s.pg.on("pageerror", lambda e: ERRS.append(f"{e} @ {s.pg.url}"[:300]))
        if s.pg.viewport_size == OWNERS["viewport"]:
            frame(s.pg)
        s.pg.goto(BASE + ("/flip" if where == "Flip" else "/skribl-pad"))
        s.pg.wait_for_function(waits.EDITOR_UP)
        if what is not None:
            if where == "Flip":
                s.pg.evaluate("(p) => { applyFlipDraftObject(p); }", {**what, "playbackMode": "flip", "fps": 4, "frames": [what["frames"][0]] * 3})
            else:
                s.pg.evaluate("(p) => { loadSkribl(p); }", what)
            s.pg.wait_for_timeout(200)
        return s

    def sheet(s, wait=True):
        s.pg.locator("#postBtn").click()
        s.pg.wait_for_function("() => !document.getElementById('postOverlay').hidden && document.getElementById('postOverlay').classList.contains('open')")
        if wait:
            s.pg.wait_for_function("() => !!window.SkriblDescribe && SkriblDescribe.isReady()")
        s.pg.wait_for_timeout(420)
        return s

    def place(s):
        t = s.pg.locator("#postTellBtn")
        (t.tap if s.touch else t.click)()
        s.pg.wait_for_function("() => !!window.SkriblDescribe && SkriblDescribe.isOpen()")
        s.pg.wait_for_function(RISEN, arg=".tell")

    told = lambda s: s.pg.evaluate("() => bloob.told()")  # noqa: E731
    is_open = lambda s: s.pg.evaluate("() => [SkriblDescribe.isOpen(), !document.querySelector('.tell-over').hidden, document.getElementById('postOverlay').classList.contains('open')]")  # noqa: E731

    @part(7)
    def _():
        first, wrong, out = {}, {}, {}
        for where, on, kw in (("the Pad", "the owner's phone", OWNERS), ("Flip", "the owner's phone", OWNERS), ("the Pad", "their computer", DESK), ("Flip", "their computer", DESK)):
            s = sheet(pad(where, drawing(), **kw))
            z = s.pg.evaluate(ROW)
            k = f"{where}, {on}"
            knows = "Left empty, they hear: “Juno’s " + (f"Flip, {KNOWN}, 3 pages.”" if where == "Flip" else f"drawing, {KNOWN}, drawn in 3 seconds.”")
            first[k] = z
            if [z["button"], z["up"], z["line"], z["hint"]] != ["None yet", "true", "As you’d tell a friend on the phone", knows] or z["high"] < 44 or z["under"] < 0 or z["over"] > 0:
                wrong[k] = z
            place(s)
            low = s.pg.evaluate(PLACE, ".tell")
            up = low
            if kw is OWNERS:
                keys(s, KEYS, ".tell")
                up = s.pg.evaluate(PLACE, ".tell")
            size = lambda q: [round(q["pic"][2] - q["pic"][0]), round(q["pic"][3] - q["pic"][1])]  # noqa: E731
            if not stands(low, kw["viewport"]["height"] - (HOME if kw is OWNERS else 0)) or not stands(up, 812 - KEYS if kw is OWNERS else 744) or size(low) != size(up):
                wrong[k + ", the place"] = [low, up]
            s.pg.keyboard.insert_text(SAID[:20])
            half = told(s)
            s.pg.keyboard.insert_text(SAID[20:])
            s.pg.keyboard.press("Enter")
            btn = s.pg.locator(".tell .post-submit")
            (btn.tap if s.touch else btn.click)()
            s.pg.wait_for_timeout(420)
            z = s.pg.evaluate(ROW)
            out[k] = [half, told(s), z["button"], z["line"], z["hint"], is_open(s), s.pg.evaluate("() => document.activeElement.id")]
            if out[k] != [SAID[:20].strip(), SAID, "Described", SAID, "It’s read aloud, not shown.", [False, False, True], "postTellBtn"]:
                wrong[k + ", after"] = out[k]
            s.close()
        check("Words is there for every drawing, the first row up, \"None yet\" on it: a line that looks like a field, and under it what is heard if it is left empty, on the Pad and in Flip, a phone and a desk, with nothing to scroll; a press opens the small place, whole, the caret in it,"
              " over a phone's keyboard with the drawing the size it was; what is typed is the drawing's as it is typed; and Done goes back to the line, which has the words, and the button says Described", not wrong, json.dumps(wrong or {"sheets": len(first)}, ensure_ascii=False)[:1500])
        s = sheet(pad(what={**drawing(), "bloob": {"v": 1, "at": 1798000000000, "text": "Turn left.", "look": {"style": "script", "size": .06}}, "told": SAID}))
        s.pg.wait_for_function("() => { const n = document.getElementById('postName'); return !!n && !n.hidden; }")
        z = s.pg.evaluate(ROW)
        both = s.pg.evaluate("() => [document.getElementById('postItsBloob').getBoundingClientRect().bottom < document.getElementById('postTell').getBoundingClientRect().top, !document.getElementById('postItsBloob').hidden]")
        check("with a Bloob on its back the button goes on saying who that is for, its row first and this one under it, whole over Post, its line with the words in it", [z["button"], z["line"], z["hint"]] == ["With it", SAID, False] and z["under"] >= 0 and z["over"] <= 0 and both == [True, True], json.dumps([z, both], ensure_ascii=False))
        s.close()
        # OVER WHATEVER KEYBOARD A PHONE HAS: one taller than an iPhone's, once and from the start the next time; and an iPhone that lays its bar over
        # what it says can be seen, and says nothing of it (the owner's, Nov 22: lib/textwrite.js over-bar).
        s = sheet(pad(what=drawing()))
        place(s)
        keys(s, 470, ".tell")
        tall = s.pg.evaluate(PLACE, ".tell")
        s.pg.locator(".tell .post-submit").tap()
        s.pg.evaluate("() => __keyboard(0)")
        s.pg.wait_for_timeout(300)
        place(s)
        again = s.pg.evaluate(PLACE, ".tell")
        s.close()
        s = sheet(pad(what=drawing(), **{**OWNERS, "user_agent": "Mozilla/5.0 (iPhone; CPU iPhone OS 26_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko)"}))
        place(s)
        keys(s, 336, ".tell")
        bare = s.pg.evaluate(PLACE, ".tell")
        s.close()
        size = lambda q: [round(q["pic"][2] - q["pic"][0]), round(q["pic"][3] - q["pic"][1])]  # noqa: E731
        check("over a keyboard taller still the drawing gives that much back and all of it is over the keys, and it is that size from the start the next time; and where an iPhone's own bar lies over what it says can be seen, Done is clear of it",
              stands(tall, 812 - 470, 60) and size(tall)[1] < 132 and size(again) == size(tall) and stands(bare, 812 - 336 - 60), json.dumps([size(tall), size(again), tall, bare]))
        # IN THE EDITOR OVER A POST the keyboard is the page's to say: a frame is told nothing of it.
        s = See(b, juno, before=QUIET, **OWNERS)
        frame(s.pg)
        s.pg.goto(BASE + "/explore")
        s.pg.wait_for_function("() => !!window.SocialComposer")
        s.pg.evaluate("() => SocialComposer.open(null)")
        s.pg.locator('[data-compose-open="pad"]').click()
        s.pg.wait_for_selector("#composePad.is-open.is-ready", timeout=40000)
        fr = s.pg.query_selector("#composePad .facepad-frame").content_frame()
        fr.wait_for_function(waits.EDITOR_UP)
        fr.evaluate("(p) => { loadSkribl(p); }", drawing())
        fr.evaluate("() => document.getElementById('postBtn').click()")
        fr.wait_for_function("() => !!window.SkriblDescribe && SkriblDescribe.isReady() && document.getElementById('postOverlay').classList.contains('open')")
        s.pg.wait_for_timeout(420)
        said = fr.evaluate(ROW)
        fr.locator("#postTellBtn").tap()
        s.pg.wait_for_timeout(400)
        keys(s, KEYS, ".tell", fr)
        up = fr.evaluate(PLACE, ".tell")
        s.pg.keyboard.insert_text(SAID)
        fr.locator(".tell .post-submit").tap()
        s.pg.evaluate("() => __keyboard(0)")
        s.pg.wait_for_timeout(420)
        after = fr.evaluate(ROW)
        # (As art, which is how a drawing made there goes unless it is said otherwise.)
        with s.pg.expect_navigation(url="**/p/**", timeout=20000):
            fr.locator("#postSubmitBtn").tap()
        got = kept(sid_of(s.pg.url.split("/p/")[1].split("?")[0].split("#")[0]))
        check("in the editor over a post it is over the page's keyboard, which a frame is told nothing of; and what is written goes with the post", said["button"] == "None yet" and stands(up, 812 - KEYS) and [after["button"], after["line"]] == ["Described", SAID] and got[0] == SAID, json.dumps([said, up, after, got[:2]], ensure_ascii=False))
        s.close()
        ways = {}
        s = sheet(pad(what=drawing()))
        # (A finger's drag is made of Touch, which only Chromium lets a page make.)
        for i, (way, act) in enumerate({"Escape": lambda: s.pg.keyboard.press("Escape"), "the dim round it": lambda: s.pg.touchscreen.tap(200, 40), "its grip": lambda: s.pg.locator(".tell-grip").tap(), "a swipe down": lambda: s.pg.evaluate("""() => new Promise((ok) => { const s = document.querySelector('.tell'), r = s.getBoundingClientRect();
              const x = r.left + 60, y = r.top + 40, fire = (type, yy) => { const t = new Touch({ identifier: 9, target: s, clientX: x, clientY: yy }), end = type === 'touchend'; s.dispatchEvent(new TouchEvent(type, { touches: end ? [] : [t], targetTouches: end ? [] : [t], changedTouches: [t], bubbles: true, cancelable: true })); };
              fire('touchstart', y); let d = 0; (function f() { d += 24; if (d < 200) { fire('touchmove', y + d); setTimeout(f, 16); } else { fire('touchend', y + d); setTimeout(ok, 60); } })(); })""")}.items()):
            if way == "a swipe down" and rows.engine != "chromium":
                continue
            place(s)
            s.pg.keyboard.press("Control+A")
            s.pg.keyboard.insert_text(f"{MORE} {i}")
            act()
            s.pg.wait_for_timeout(480)
            ways[way] = [told(s) == f"{MORE} {i}", is_open(s)]
        check("every way out of the small place keeps what is written, and leaves the Post sheet up: Escape, a tap on the dim, its grip and a swipe down", all(v == [True, [False, False, True]] for v in ways.values()), json.dumps(ways))
        place(s)
        s.pg.keyboard.press("Control+A")
        s.pg.keyboard.insert_text("a" * 470)
        near = s.pg.evaluate("() => document.getElementById('tellHint').textContent")
        s.pg.keyboard.type("b" * 40)
        full = s.pg.evaluate("() => [document.getElementById('tellHint').textContent, document.querySelector('.tell textarea').value.length]")
        s.pg.keyboard.press("Control+A")
        s.pg.keyboard.press("Delete")
        s.pg.locator(".tell .post-submit").tap()
        s.pg.wait_for_timeout(420)
        z = s.pg.evaluate(ROW)
        check("near the most it can be it says how many letters are left, and that is all it takes; emptied, it is None yet again and says what is heard", near == "It’s read aloud, not shown. 30 letters left." and full == ["It’s read aloud, not shown. That’s as long as it can be.", 500] and z["button"] == "None yet" and z["hint"].startswith("Left empty"), json.dumps([near, full, z], ensure_ascii=False))
        s.close()

    @part(8)
    def _():
        for where in ("the Pad", "Flip"):
            s = sheet(pad(where, drawing()))
            place(s)
            s.pg.keyboard.insert_text("Half a sen")
            s.pg.wait_for_timeout(60)
            s.pg.close()      # (the app put away, nothing pressed)
            s = pad(where, ctx=s)
            s.pg.wait_for_function("() => bloob.told() !== ''")
            back = told(s)
            data = s.pg.evaluate("() => { const d = %s; return [d.told, 'told' in d]; }" % ("serializeFlip()" if where == "Flip" else "serializeSkribl({ draft: true })"))
            post_ = s.pg.evaluate("async () => { const p = %s; return JSON.stringify(p).includes('Half a sen'); }" % ("bloob.into({})" if where == "Flip" else "bloob.into({})"))
            handed = s.pg.evaluate("() => { const p = %s; return JSON.stringify(p).includes('Half a sen'); }" % ("serializeFlip({ media: false })" if where == "Flip" else "serializeSkribl()"))
            s.pg.evaluate("() => { %s }" % ("clearAllPages({ media: true })" if where == "Flip" else "clearAllWithUndo()"))
            new = told(s)
            if where == "Flip":
                s.pg.evaluate("() => { document.getElementById('clearUndo').click(); }")
            else:
                s.pg.locator(".toast-action").click()
            s.pg.wait_for_timeout(250)
            undone = told(s)
            check(f"{where}: put away in the middle of a sentence it is there when the page comes back; a file saved of it has it, and so does a post; New starts with none, and its Undo brings it back", back == "Half a sen" and data == ["Half a sen", True] and post_ and new == "" and undone == "Half a sen",
                  json.dumps([back, data, post_, handed, new, undone]))
            # Clear drawing, and Flip's Clear all pages, with their Undo; and with something written of what was left (a photo, say) before the Undo.
            clear = "() => clearAllPages({})" if where == "Flip" else "() => { const c = document.getElementById('clearDrawerBtn'); c.click(); c.click(); }"
            undo = "() => { document.getElementById('%s').click(); }" % ("clearUndo" if where == "Flip" else "clearUndoBtn")
            seen = []
            for since in ("", MORE):
                s.pg.evaluate(clear)
                seen.append(told(s))
                if since:
                    s.pg.evaluate("(w) => bloob.tell(w)", since)
                s.pg.evaluate(undo)
                seen.append(told(s))
            check(f"{where}: Clear takes it with what was drawn, its Undo brings both back, and never over what has been written since", seen == ["", "Half a sen", "", MORE], json.dumps(seen))
            # Every line undone, and New: the last one's words are not the next one's.
            s.pg.evaluate("(p) => { %s(p); }" % ("applyFlipDraftObject" if where == "Flip" else "loadSkribl"), {**drawing([]), "told": SAID, **({"playbackMode": "flip", "fps": 4} if where == "Flip" else {})})
            was = told(s)
            s.pg.evaluate("() => document.getElementById('%s').click()" % ("miClearAll" if where == "Flip" else "clearMenuItem"))
            s.pg.wait_for_timeout(200)
            check(f"{where}: nothing left drawn, New takes the words of what was", was == SAID and told(s) == "", json.dumps([was, told(s)]))
            s.pg.evaluate("(p) => { %s(p); }" % ("applyFlipDraftObject" if where == "Flip" else "loadSkribl"), {**drawing(), **({"playbackMode": "flip", "fps": 4} if where == "Flip" else {})})
            other = told(s)
            s.pg.evaluate("(p) => { %s(p); }" % ("applyFlipDraftObject" if where == "Flip" else "loadSkribl"), {**drawing(), "told": MORE, **({"playbackMode": "flip", "fps": 4} if where == "Flip" else {})})
            check(f"{where}: another drawing opened has its own, or none, and never the last one's", other == "" and told(s) == MORE, json.dumps([other, told(s)]))
            s.close()
        # ONE DRAWING IN TWO TABS, described in one of them: the lines are the same, so only this tells the two apart (lib/othertab.js carries).
        s = pad(what=drawing())
        offered = {}
        for how, words in (("described in one", SAID), ("the same in both", "")):
            s.pg.evaluate("""(w) => { bloob.tell(''); flushPadDraft(); const K = 'skribl_autosave_v1', bare = localStorage.getItem(K); bloob.tell(w); flushPadDraft(); const has = localStorage.getItem(K); bloob.tell(''); flushPadDraft();
              Object.keys(localStorage).filter((k) => k.indexOf(K + ':waiting:') === 0).forEach((k) => localStorage.removeItem(k));
              localStorage.setItem(K + ':waiting:another', JSON.stringify({ w: 'another', at: Date.now() - 5000, let: Date.now() - 4000, data: w ? has : bare })); }""", words)
            s.pg.close()
            s = pad(ctx=s)
            s.pg.wait_for_timeout(1800)
            offered[how] = s.pg.evaluate("() => [!!document.querySelector('.othertab:not([hidden])'), Object.keys(localStorage).some((k) => k.indexOf('skribl_autosave_v1:waiting:another') === 0)]")
        check("the same drawing in two tabs, described in one of them: the copy that has the words waits and is offered, and is not judged one too many, as one the same in both is", offered == {"described in one": [True, True], "the same in both": [False, False]}, json.dumps(offered))
        s.close()
        # THE STUDIO has it as the small place is left; and a post has it, and lets it go here.
        # (Words that are in none of the rows above, whose pieces the Studio may have by now.)
        its = SAID + " And a path."
        s = sheet(pad(what=drawing()))
        # (What a page owes the Studio as it opens is sent once, behind everything: that has been and gone.)
        s.pg.wait_for_function("() => !!window.SkriblToStudio")
        s.pg.wait_for_timeout(700)
        place(s)
        s.pg.keyboard.insert_text(its)
        s.pg.locator(".tell .post-submit").tap()
        has = 0
        for _i in range(60):
            has = OWN.connect().execute("select count(*) from skribl_drafts where cast(payload_json as text) like ?", ("%And a path.%",)).fetchone()[0]
            if has:
                break
            s.pg.wait_for_timeout(100)
        s.pg.locator("#postTitleInput").fill("A house")
        with s.pg.expect_navigation(url="**/p/**", timeout=20000):
            s.pg.locator("#postSubmitBtn").tap()
        pid = s.pg.url.split("/p/")[1].split("?")[0].split("#")[0]
        s.pg.wait_for_function("(w) => (document.querySelector('.post-page .skribl-inline').getAttribute('aria-label') || '').includes(w)", arg="zephyrine")
        got = kept(sid_of(pid))
        s = pad(ctx=s)
        s.pg.wait_for_timeout(300)
        left = s.pg.evaluate("() => [bloob.told(), strokes.length > 0]")
        check("the Studio has it as soon as the small place is left; posted from the sheet, the post says it; and the Pad, gone back to, is as it was left, as after any post", has >= 1 and got[0] == its and left == [its, True], json.dumps([has, got and got[:2], left]))
        s.close()

    @part(9)
    def _():
        s = pad(what=drawing(), before=lambda q: (QUIET(q), q.ctx.route(re.compile(r"/lib/describe\.js"), lambda r: r.abort())))
        sheet(s, wait=False)
        z = s.pg.evaluate(ROW)
        s.pg.locator("#postTellBtn").tap()
        s.pg.wait_for_function("() => /reach us/.test(document.getElementById('postTellHint').textContent)")
        said = s.pg.evaluate(HINT)
        s.ctx.unroute_all()
        s.pg.locator("#postTellBtn").tap()
        s.pg.wait_for_function("() => !!window.SkriblDescribe && SkriblDescribe.isOpen()")
        s.pg.wait_for_timeout(300)
        ok = s.pg.evaluate("() => [document.activeElement.tagName, Math.round(document.querySelector('.tell').getBoundingClientRect().width)]")
        check("its files not come, the line is there all the same with what is always so; pressed, it says they did not reach us; and the next press opens it", [z["button"], z["line"], z["hint"]] == ["None yet", "As you’d tell a friend on the phone", "It’s read aloud, not shown."] and "Check your connection" in said and ok == ["TEXTAREA", 402], json.dumps([z, said, ok], ensure_ascii=False))
        ERRS[:] = [e for e in ERRS if "describe" not in e]
        s.close()
        s = pad(what=drawing(), before=lambda q: (QUIET(q), q.ctx.route(re.compile(r"/describe\.css"), lambda r: r.abort())))
        sheet(s, wait=False)
        s.pg.wait_for_function("() => !!window.SkriblDescribe")
        s.pg.locator("#postTellBtn").tap()
        s.pg.wait_for_function("() => /reach us/.test(document.getElementById('postTellHint').textContent)")
        s.ctx.unroute_all()
        s.pg.locator("#postTellBtn").tap()
        s.pg.wait_for_function("() => SkriblDescribe.isOpen()")
        s.pg.wait_for_timeout(300)
        check("...the same where only its look did not come: it is never opened bare", s.pg.evaluate("() => getComputedStyle(document.querySelector('.tell-over')).position") == "fixed")
        s.close()
        s = pad(what=drawing())
        s.pg.wait_for_function("() => performance.getEntriesByType('resource').filter((e) => /describe\\.(js|css)/.test(e.name)).length >= 2", timeout=15000)
        s.pg.wait_for_timeout(200)
        early = s.pg.evaluate("() => !!window.SkriblDescribe")
        if rows.engine == "chromium":      # (another engine told there is no signal is given nothing it has kept either)
            s.ctx.set_offline(True)
        sheet(s)
        place(s)
        s.pg.keyboard.insert_text(SAID)
        s.pg.locator(".tell .post-submit").tap()
        s.pg.wait_for_timeout(300)
        check("its files are on the phone before anybody asks for them, and not run: with no signal at all it opens, and what is written is kept", not early and told(s) == SAID and s.pg.evaluate(ROW)["button"] == "Described", json.dumps([early, told(s)]))
        s.ctx.set_offline(False)
        s.close()

    @part(10)
    def _():
        D, d = post("Look at this.", more={"told": SAID})
        B = Asks(owner)
        B.post("/report", {"kind": "post", "target": D, "reason": "other", "note": ""})
        page = html.unescape(B.page("/reports"))
        check("whoever answers a report of it reads it, whole, and is told what it is", SAID in page and "Read aloud to somebody who can’t see it:" in page, page[page.find("Look at this"):][:300])
        privacy = html.unescape(Asks(None).page("/privacy"))
        how = html.unescape(Asks(juno).page("/how"))
        check("Privacy says it is kept, and How it works says where it is", "The words you write for somebody who can’t see it" in privacy and "Describe a drawing" in how, json.dumps(["The words you write for" in privacy, "Describe a drawing" in how]))
        tips = {}
        for where, path in (("the Pad", "/skribl-pad"), ("Flip", "/flip")):
            src = re.search(r'helppages: "([^"]+)"', Asks(juno).page(path)).group(1).encode().decode("unicode_escape")
            tips[where] = html.unescape(Asks(juno).page(src))
        check("the Pad's and Flip's own How it works describe it, each in its own words", all("<span class=\"help-pill\">Describe it</span>" in t for t in tips.values()) and "how long it took" in tips["the Pad"] and "how many pages it has" in tips["Flip"], json.dumps({k: len(v) for k, v in tips.items()}))

    @part(11)
    def _():
        D, d = post("From before.")
        con = OWN.connect()
        con.execute("update skribl_posts set inks = null where public_id = ?", (d,))
        con.commit()
        before = [heard(None, "/p/" + D, d), kept(d)[1]]
        ask = [Asks(None).c.get("/api/skribls/" + d, base_url=BASE) for _i in range(2)]
        after = [heard(None, "/p/" + D, d), kept(d)[1]]
        check("a drawing from before its colours were kept says whose it is and nothing it does not know; its first play reads them, and it says them from then on", before == [["Play Juno’s drawing"], None] and [r.status_code for r in ask] == [200, 200] and after == [[f"Juno’s drawing, {KNOWN}, drawn in 3 seconds. Play"], "black purple"],
              json.dumps([before, after], ensure_ascii=False))
        s = See(b, None, before=QUIET, **PHONE)
        con.execute("update skribl_posts set inks = null where public_id = ?", (d,))
        con.commit()
        s.pg.goto(BASE + "/@juno")
        at = f'.post-card[data-post="{D}"] .skribl-inline'
        s.pg.wait_for_function("(q) => /drawn in/.test(document.querySelector(q).getAttribute('aria-label'))", arg=at)
        name = s.pg.evaluate("(q) => document.querySelector(q).getAttribute('aria-label')", at)
        check("...and meanwhile its player says how long it took, as it always has, once", name == "Play Juno’s drawing, drawn in 3 sec", name)
        s.close()

    @part(12)
    def _():
        J = Asks(juno)
        LINES = "() => (typeof frames !== 'undefined' && frames[0] && frames[0].strokeGroups ? frames[0].strokeGroups : strokeGroups).length"
        KEEPS = "() => Object.keys(localStorage).filter((k) => /^skribl_kept:.*edit:/.test(k)).length"

        def change(s, pid, box):
            s.pg.goto(BASE + "/p/" + pid)
            s.pg.wait_for_function("() => !!window.SocialComposer")
            s.pg.evaluate("async (id) => { const r = await fetch('/p/' + id + '/edit', { credentials: 'same-origin' }); SocialComposer.edit(await r.json(), null); }", pid)
            s.pg.wait_for_selector(f"#{box}.is-open.is-ready", timeout=40000)
            fr = s.pg.query_selector(f"#{box} .facepad-frame").content_frame()
            fr.wait_for_function(waits.EDITOR_UP)
            fr.wait_for_function(f"() => ({LINES})() >= {len(HOUSE)}")
            return fr

        def draws(s, fr):
            at = fr.query_selector(".canvas-wrap, .flip-wrap").bounding_box()
            s.pg.mouse.move(at["x"] + at["width"] * .3, at["y"] + at["height"] * .2)
            s.pg.mouse.down()
            for i in range(10):
                s.pg.mouse.move(at["x"] + at["width"] * (.3 + .03 * i), at["y"] + at["height"] * .2)
            s.pg.mouse.up()
            fr.wait_for_function(f"() => ({LINES})() > {len(HOUSE)}")

        for where, kind, box in (("the Pad", "pad", "composePad"), ("Flip", "flip", "composeFlip")):
            got = {}
            for how, was, there, elsewhere in (("never touched", "", None, SAID), ("with older words, never touched", MORE, None, SAID), ("written there", "", MORE, SAID), ("taken off there", MORE, "", SAID), ("still open", "", None, SAID), ("still open, and taken off", MORE, None, "")):
                pay = {**drawing(), **({"told": was} if was else {})}
                if kind == "flip":
                    pay.update(playbackMode="flip", fps=4, frames=[pay["frames"][0]] * 2)
                pid = J.post("/posts", {"art": True, "title": "A house", "payload": pay})["post"]
                s = See(b, juno, before=QUIET, **DESK)
                fr = change(s, pid, box)
                first = fr.evaluate("() => bloob.told()")
                fr.evaluate("() => { const r = document.getElementById('recordBtn'); if (r && typeof recording !== 'undefined' && !recording) r.click(); }")
                draws(s, fr)
                if there is not None:
                    fr.evaluate("(w) => bloob.tell(w)", there)
                s.pg.wait_for_function(f"() => ({KEEPS})() > 0", timeout=15000)
                s.pg.wait_for_timeout(900)
                if not how.startswith("still open"):
                    s.pg.goto(BASE + "/how")      # (the app put away, nothing saved)
                J.post(f"/p/{pid}/told", {"told": elsewhere})
                if not how.startswith("still open"):      # (else it is saved from the page it was opened on, on another device than the one it was described on)
                    fr = change(s, pid, box)
                    fr.wait_for_function(f"() => ({LINES})() > {len(HOUSE)}")
                back = fr.evaluate("() => bloob.told()")
                fr.evaluate("() => document.getElementById('postBtn').click()")
                fr.wait_for_selector("#postOverlay.open")
                s.pg.wait_for_timeout(420)
                with s.pg.expect_navigation(url="**/p/**", timeout=20000):
                    fr.evaluate("() => document.getElementById('postSubmitBtn').click()")
                got[how] = [first, back, kept(sid_of(pid))[0], s.pg.evaluate(KEEPS)]
                s.close()
            want = {"never touched": ["", SAID, SAID, 0], "with older words, never touched": [MORE, SAID, SAID, 0], "written there": ["", MORE, MORE, 0], "taken off there": [MORE, "", None, 0], "still open": ["", "", SAID, 0], "still open, and taken off": [MORE, MORE, None, 0]}
            check(f"{where}: a post changed, put away, and described from its ⋯ before it is changed again: the copy this device kept takes nothing off and brings nothing back, unless its words were changed there; and saved, the copy is let go of", got == want, json.dumps({k: [v, want[k]] for k, v in got.items() if v != want[k]}, ensure_ascii=False))

    b.close()

rows.end(13)
