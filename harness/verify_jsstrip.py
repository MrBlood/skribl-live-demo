"""Is the JavaScript we serve still the JavaScript we wrote?

`skribl/jsstrip.py` removes comments on the way out, so the source keeps every
word and the player parses 78,768 fewer bytes. That is a rewrite of every JS
file on the site performed by a lexer written for this project, which is a large
claim resting on a small file.

THE LEXER IS NOT THE GATE, AND IT CANNOT BE. Its own round-trip check re-lexes
its own output with its own rules, so it agrees with itself by construction —
if it misreads a `/` as division it will misread it identically both times and
the check passes. Everything here is therefore independent of it:

  1. A REAL ENGINE PARSES THE OUTPUT. Chromium compiles every stripped file. The
     failure this exists for — a regex literal read as division, so `//` inside
     it eats the rest of the line — produces a SyntaxError here even though the
     lexer was satisfied.

  2. A REAL ENGINE AGREES ABOUT WHAT IT MEANS. Parsing is not enough: a strip
     that silently changed a value would still parse. Each adversarial fixture
     is EVALUATED before and after and the results compared, in the engine, not
     in Python.

  3. THE SURFACES STILL LOAD. Pad, Flip and the player, with zero page errors,
     against the stripped assets the browser actually fetches.

WHAT THE FIXTURES ARE. Every one is a case that a regex-based stripper gets
wrong, and the first is the line from app.js that motivated the whole file:
a regex literal containing an escaped `//`.

NOT TESTED HERE, DELIBERATELY: that the stripped player renders the same pixels.
`verify_visual.py`, `verify_parity.py` and `verify_cssplit.py` screenshot these
surfaces and would fail if it did not, and duplicating that here would mean two
places to update when a scene changes.
"""
import json
import re
import pathlib
import sys
import time
import urllib.request

from playwright.sync_api import sync_playwright

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from skribl.jsstrip import strip_bytes, strip_comments, strip_css_bytes   # noqa: E402
from assertions import make_check
import waits
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
STATIC = ROOT / "skribl" / "static"

results = []


check = make_check(results)


# Each fixture is (label, source). The source must be an expression-producing
# program: it is run as a function body and its return value compared.
FIXTURES = [
    ("regex containing an escaped slash-slash",
     r"""const re = /https:\/\//g; // trailing comment
         return 'a https:// b'.replace(re, 'X');"""),
    ("division that looks like a regex opener",
     """let a = 10, b = 2, c = 5; // comment
        return a / b / c;"""),
    ("string holding a block-comment opener",
     """const s = "/* not a comment */"; /* this one is */
        return s;"""),
    ("template literal holding both comment forms",
     """const x = 1;
        return `v${x}: // not a comment, /* nor this */`;"""),
    ("nested template substitution",
     """const n = 2;
        return `a${`b${n /* gone */}c`}d`;"""),
    ("regex after a statement-head close paren",
     """let out = ''; if (true) /ab/.test('ab') && (out = 'yes'); // gone
        return out;"""),
    ("division after a grouping close paren",
     """const q = (4 + 6) / 2; // gone
        return q;"""),
    ("division after a postfix increment",
     """let i = 8; return i++ / 2;"""),
    ("regex with a slash inside a character class",
     """const re = /[/]/; // gone
        return re.test('a/b');"""),
    ("comment markers inside a regex character class",
     r"""const re = /[/*]+/g; return 'a/*b'.replace(re, '-');"""),
    ("ASI: a multi-line comment is a line terminator",
     """let v = 1
        /* this comment
           spans lines */
        v = v + 1
        return v;"""),
    ("adjacent tokens separated only by a comment",
     """const a = 4, b = 2; return a/**/-b;"""),
    ("a line comment with no trailing newline at EOF",
     """return 42; // end"""),
    ("legal banner is not a comment for this purpose",
     """/*! @license kept */
        return 1;"""),
]


def _served(path):
    with urllib.request.urlopen(BASE + path) as r:
        return r.read(), dict(r.headers)


with sync_playwright() as sp:
    b = sp.chromium.launch()
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))

    # ---- 1 & 2: an engine parses the output and agrees what it means --------
    print("\nSTRIP — a real engine, on the cases a regex gets wrong")
    for label, src in FIXTURES:
        stripped = strip_comments(src)
        outcome = pg.evaluate(
            """([a, b]) => {
                 const run = (s) => {
                   try { return {ok: true, v: JSON.stringify(new Function(s)())}; }
                   catch (e) { return {ok: false, v: String(e)}; }
                 };
                 return [run(a), run(b)];
               }""", [src, stripped])
        before, after = outcome
        check(f"{label}: same value before and after",
              before["ok"] and after["ok"] and before["v"] == after["v"],
              f"before={before['v']!r} after={after['v']!r}"
              + ("" if after["ok"] else "  <- stripped source did not compile"))

    check("the legal banner survived the strip",
          "@license" in strip_comments(FIXTURES[-1][1]),
          "a licence notice is terms, not bytes")
    check("and an ordinary block comment did not",
          "/* this one is */" not in strip_comments(FIXTURES[2][1]))

    # ---- every real file compiles ------------------------------------------
    print("\nSTRIP — every file we serve, compiled by Chromium after stripping")
    # THE SITE'S OWN BESIDE THEM (Dec 21): Blooby's scripts go out through the
    # same strip (security.pack_static), so they are held to the same engine.
    SITE = ROOT / "social" / "static"
    files = sorted(p for p in STATIC.rglob("*.js")) + sorted(p for p in SITE.rglob("*.js"))
    bad, saved, before_total = [], 0, 0
    for p in files:
        raw = p.read_bytes()
        lean = strip_bytes(raw, p.name)
        before_total += len(raw)
        saved += len(raw) - len(lean)
        ok = pg.evaluate(
            """(s) => { try { new Function(s); return ''; }
                        catch (e) { return String(e); } }""",
            lean.decode("utf-8"))
        if ok:
            bad.append(f"{p.name}: {ok}")
    check(f"all {len(files)} JS files still compile after stripping",
          not bad, "; ".join(bad)[:400] or
          f"{before_total:,} B -> {before_total - saved:,} B "
          f"({100 * saved // max(before_total, 1)}% removed)")

    # A file that FAILED to strip is not a failure — jsstrip returns the input
    # unchanged rather than risk a corrupt asset — but it is a silence worth
    # breaking, because the whole saving would quietly evaporate.
    unchanged = [p.name for p in files
                 if strip_bytes(p.read_bytes(), p.name) == p.read_bytes()
                 and b"//" in p.read_bytes()]
    # The two vendored files are expected: each one's only comment is its
    # licence banner, which the stripper keeps (`/*!`). mp4-muxer joined gifenc
    # when its notice went in and its sourceMappingURL line came out.
    check("no file silently fell back to its unstripped form",
          unchanged == ["gifenc.min.js", "mp4-muxer.min.js"],
          f"fell back: {unchanged or 'none'} — gifenc and mp4-muxer are expected "
          f"(their only comment is the licence banner)")

    # ...AND EVERY SHEET MEANS WHAT IT MEANT: the browser's own reading of each
    # stylesheet, rule for rule (cssText: selectors, values and at-rules, which
    # hold no comments), before and after. A strip that ate a rule, or a URL with
    # two slashes in it, is a rule the browser no longer has.
    sheets = sorted(STATIC.rglob("*.css")) + sorted(SITE.rglob("*.css"))
    off, css_before, css_after = [], 0, 0
    for p in sheets:
        raw = p.read_bytes()
        lean = strip_css_bytes(raw)
        css_before += len(raw)
        css_after += len(lean)
        same = pg.evaluate("""([a, b]) => { const read = (t) => { const s = new CSSStyleSheet(); s.replaceSync(t); return [...s.cssRules].map(r => r.cssText); };
            const x = read(a), y = read(b); return x.length === y.length && x.every((r, i) => r === y[i]) ? x.length : 'rule ' + x.findIndex((r, i) => r !== y[i]) + ' of ' + x.length; }""",
                           [raw.decode("utf-8"), lean.decode("utf-8")])
        if not isinstance(same, int) or not same or len(lean) >= len(raw):
            off.append(f"{p.name}: {same}, {len(raw)} -> {len(lean)}")
    check(f"all {len(sheets)} stylesheets read the same to the browser after stripping, rule for rule, and each is lighter",
          len(sheets) > 5 and not off, "; ".join(off)[:400] or f"{css_before:,} B -> {css_after:,} B")

    # ---- 3: the surfaces load against the stripped assets -------------------
    print("\nSTRIP — the surfaces the strip is served to")
    for label, url in (("Pad", "/skribl-pad"), ("Flip", "/flip")):
        errs.clear()
        pg.goto(BASE + url, wait_until="load")
        pg.wait_for_timeout(1500)
        check(f"{label} loads with no page error against stripped JS",
              not errs, "; ".join(errs)[:300])

    # ---- what the wire actually carries ------------------------------------
    print("\nSTRIP — the response, not the function")
    pg.goto(BASE + "/skribl-pad", wait_until="load")
    busted = pg.evaluate(
        """() => Array.from(document.querySelectorAll('script[src]'))
                     .map(s => s.getAttribute('src'))
                     .find(s => s.includes('app.js'))""")
    body, headers = _served(busted)
    plain, plain_headers = _served(busted.split("?")[0])
    check("a busted app.js is served stripped",
          len(body) < len(plain),
          f"{len(plain):,} B on disk -> {len(body):,} B served")
    check("an UNbusted app.js is served whole",
          len(plain) == (STATIC / "app.js").stat().st_size,
          "no ?v= means no cache key; paying ~90 ms per request to save a "
          "transfer is the trade gzip level 1 already refuses")
    check("the two are not served under one ETag",
          headers.get("ETag") and headers.get("ETag") != plain_headers.get("ETag"),
          f"{headers.get('ETag')} vs {plain_headers.get('ETag')} — a tag that "
          f"names two byte sequences is simply wrong")
    check("Content-Length describes the body actually sent",
          int(headers.get("Content-Length", -1)) == len(body),
          f"{headers.get('Content-Length')} vs {len(body)}")
    again, _ = _served(busted)
    check("a second request is byte-identical (the cache is a cache)",
          again == body)

    # ---- the number the ratchet is about -----------------------------------
    print("\nSTRIP — what the player parses")
    # DERIVED FROM THE TEMPLATE, because the hand-maintained list this replaced
    # named a population the player does not have. It was
    # ["app.js", "lib/photofit.js", "lib/looptrim.js", "lib/audioloop.js"] —
    # four files, one of which (photofit.js) v281 removed from the player, and
    # missing five the player really loads: eventpoint, scrubkeys,
    # audiosession, holdtiming, strokelayers, framebitmap.
    #
    # It measured 144,847 B against a real 150,839 B, so the assertion below
    # was TRUE and proven with the wrong number, understating the player's JS
    # by 5,992 B and its headroom under the target by more than three times.
    # This is the same defect DECISIONS.md records for v280 — a suite asserting
    # the right thing about the wrong population — and the reason it survived
    # is that a hand list goes stale silently while the assertion stays green.
    #
    # The derived figure now agrees with verify_player_isolation.py's, which
    # reads the same template independently: two suites, one number, and a
    # disagreement between them is a real signal rather than two hand lists
    # drifting apart.
    _tpl = (ROOT / "skribl" / "templates" / "skribl" / "skribl_player.html")
    _body = re.sub(r"\{#.*?#\}", "", _tpl.read_text(encoding="utf-8"), flags=re.S)
    # THE SCRIPT TAGS, not every asset the template names: lib/recolorplay.js
    # is named in the page's config for app.js to fetch only for a drawing
    # with recolours, so it is not a download every viewer pays (counted
    # alone below), and verify_player_isolation, which counts what the page
    # really fetches, would disagree with a list that took it in.
    # (NOR WHAT ONLY A DRAWING WITH WORDS ON ITS BACK LOADS, `{% if bloob %}`: weighed by itself below.)
    # (Nor what only one with its maker's name on it does, `{% if signed %}`: the same.)
    _named = "".join(re.findall(r"\{%-?\s*if signed\s*-?%\}(<script.*?)\{%-?\s*endif\s*-?%\}", _body, re.S))
    _body = re.sub(r"\{%-?\s*if signed\s*-?%\}<script.*?\{%-?\s*endif\s*-?%\}", "", _body, flags=re.S)
    # (Nor what only one with a caption does, `{% if pre_caption %}`, since Jan 1: the same.)
    _words = "".join(re.findall(r"\{%-?\s*if pre_caption\s*-?%\}\s*(<script.*?)\{%-?\s*endif\s*-?%\}", _body, re.S))
    _body = re.sub(r"\{%-?\s*if pre_caption\s*-?%\}\s*<script.*?\{%-?\s*endif\s*-?%\}", "", _body, flags=re.S)
    _two = "".join(re.findall(r"\{%-?\s*if bloob\s*-?%\}(.*?)\{%-?\s*endif\s*-?%\}", _body, re.S))
    _body = re.sub(r"\{%-?\s*if bloob\s*-?%\}.*?\{%-?\s*endif\s*-?%\}", "", _body, flags=re.S)
    player_js = [a for a in re.findall(r"<script\b[^>]*\bsrc=\"\{\{\s*skribl_asset\('([^']+)'\)\s*\}\}\"", _body)
                 if a.endswith(".js")]
    check("the player's JS list came from the template, not a hand list",
          len(player_js) >= 5 and "app.js" in player_js,
          ", ".join(player_js) or "no script tags found — the regex or the "
          "template's asset helper changed, and an empty list measures 0 B "
          "and passes every ratchet")
    src_total = sum((STATIC / f).stat().st_size for f in player_js)
    lean_total = sum(len(strip_bytes((STATIC / f).read_bytes(), f))
                     for f in player_js)
    # 155,843 -> 150,300 at v310, measured 149,820. A RATCHET SIX KILOBYTES
    # ABOVE THE MEASUREMENT IS NOT A RATCHET: it is a number that will let the
    # next four features through without any of them having to say why, which
    # is the state this file's own notes spent two releases arguing against.
    # The carve that bought the room (four photo-drawer functions out of app.js
    # and into editor_photo.js -- see the target below) is what makes lowering
    # it honest rather than aspirational, and 480 B of margin is the same order
    # the previous pin used.
    # RAISED WITH verify_player_isolation's ledger, which names the cost: the
    # link page loads lib/chromefade.js since every full screen steps back
    # while it plays (+2,014 B, 151,751 measured, #456). The two suites read
    # the same template, and this pin was left behind when that one moved --
    # main went red on it, which is the "disagreement is a real signal" above.
    # And with it again for the lap fix (+16 B, 151,767 measured), and for a
    # finished drawing seen whole in full screen (+42 B, 151,809 measured),
    # and for the empty frame gone from "couldn't be found" (+26 B, 151,835),
    # and for a Flip's link resting on its poster page (+400 B, 152,235),
    # and for a replay that glides, lib/holdtiming.js untie() (+475 B,
    # 152,710), raised in verify_player_isolation and missed here: main went
    # red on it again, the same signal. And for the icons app.js writes,
    # aria-hidden on each since WAVE read them as images with no alternative
    # text (+171 B, 152,881 measured), raised in both places together. And
    # for the scrubber's clock riding over the finger (+305 B, 153,186
    # measured), raised in both places together again. And for the smart
    # fade on every full screen (+5,479 B: lib/smartfade.js on the link page
    # and app.js's wiring of it, 158,665 measured, #546), raised in
    # verify_player_isolation and missed here: main went red on it, the same
    # signal once more. And LOWERED by the carve that paid for it, in both
    # places together: Preview Loop, Test Seam and Play's music loop left
    # app.js for editor_music.js (-6,992 B, 151,673 measured). And LOWERED
    # again, in both places together, by one music editor: the music drawer's
    # controls (the edges' nudges, Match Drawing Time, Crossfade's and
    # Scroll's sync, the switch, the dead "Plays for" label) left app.js for
    # lib/musicdrawer.js, which the player never loads (-3,134 B, 148,536
    # measured). And RAISED, in both places together, by the owner's seven
    # yeses (+88 B, all app.js, 148,624 measured): the file's own words
    # ("Saved as a file", and "Opened your file" handed to loadSkribl, which
    # says what its caller tells it), and the shape row in Settings kept true
    # once a drawing opens, one line as restoreAutosave has. And RAISED, in both
    # places together, by T1 after v326 (+74 B, all app.js, 148,703 measured):
    # the take's clock written only when its words change, where it wrote the
    # same "0:06" five times a second while the pen was down. And RAISED, in
    # both places together, by L3 at 150% after v326 (+376 B, all app.js,
    # 149,079 measured): the post page's ⋯ menu kept inside the window, and
    # the Pad's fit measuring with the drawing out of the way. And RAISED, in
    # both places together, by Recolor (+379 B, all app.js, 149,458 on main;
    # set from 149,443, measured before its last 15 B, and main went red):
    # the drawing's recolours kept with its undo, its clear, its post and its
    # load, the moment each line changed colour, for the replay. And RAISED,
    # in both places together, by the replay showing that moment (+1,487 B,
    # all app.js, 150,945 measured); the module that plays it,
    # lib/recolorplay.js, is fetched only for a drawing that has recolours
    # and is not in this sum (its own line, below). And RAISED, in both places
    # together, by the scrubber's dots (the owner's yes to B after the desktop checks: a dot of
    # the new colour where each line changed it), +1,758 B, all
    # lib/replayline.js: the moments found in the timeline, and the dot's
    # contrast against what is painted under the bar, so a colour that would
    # not read is ringed (152,703 measured). And RAISED, in both places
    # together, by the glowing dot on a Flip page that draws itself (the
    # owner's C, after v328), +209 B, all app.js (152,917 measured). And
    # RAISED, in both places together, by a posted song that stalls keeping
    # the pages with it (a bug fix, the owner's yes), +1,370 B: lib/holdtiming.js
    # songClock and app.js's use of it (153,354 measured). And RAISED, in both
    # places together, by no click where the sound starts or stops (a bug fix,
    # the owner's "All yes"), +1,181 B: lib/audioloop.js glide, fadeIn and
    # fadeOut and their use in its engine and in app.js (154,537 measured).
    # And RAISED, in both places together, by a long drawing's first look (the
    # owner's "all yes" on the posting mock, 2b B), +2,268 B, all app.js: the
    # box laid out and the post's picture shown before the data, and the ink
    # laid in slices under it (156,801 measured). And RAISED, in both places
    # together, by the caption at two lines with a more and your own post's
    # way back (the owner's "all yes" from the phone), +3,569 B: lib/capmore.js
    # (2,264 B, the gallery's, shared) and app.js's use of it and Back to Pad
    # (160,370 measured). And RAISED, in both places together, by the Pad
    # opening a long drawing without a freeze (the posting mock's 2b), +223 B,
    # all app.js: the sliced paint's way to lay the rest at once, and
    # loadSkribl asking the editor's paint and growth (160,593 measured). And
    # RAISED, in both places together, by replays laying back only what
    # changed (FUTURE 6z item 11, the owner's "do what needs to be done in
    # the best way"), +120 B, all app.js: the stroke compositor marks the box
    # each stroke op touches and present() lays its layers back under a clip
    # to that box, 13.9 -> 41.3 frames a second for a two-hour drawing at a
    # 3x phone's pace. Spent first: the box's clamps to the canvas, which the
    # clip already holds (160,713 measured). And LOWERED, in both places
    # together, when a new drawing's shape left app.js for lib/chromefit.js
    # startShape, one rule for both editors that the player never loads (the
    # owner's A for an upright tablet, then "do Flip on the 12.9 too"),
    # -367 B (160,346 measured): the ratchet follows it down. And LOWERED,
    # in both places together, by a bug fix (Speed 2: the Pad's own player
    # sized as the editor, three paints, 1 x 1 on a desk): resizeCanvas also
    # returns on that page, and the editor's fit asks once whether it is in a
    # player, where two of its callers each asked, -27 B (160,319 measured).
    # And RAISED, in both places together, by a long Flip's first look (the
    # owner's "all yes" to B, FUTURE 6x), +18 B, all app.js: the first paint's
    # slices end where the page at rest is drawn (160,337 measured).
    # And LOWERED, in both places together, by a take undone to nothing (the
    # owner's desk test, Nov 6): the pinch's unwinding moved to editor_draw.js,
    # -276 B (160,061 measured). And RAISED, in both places together, by the
    # song's one rule (the owner's "all yes": a post's song keeps its own speed
    # past 2x), +64 B, lib/replayline.js songRate (160,125 measured). And
    # RAISED, in both places together, by the Song choice with the speeds (the
    # owner's "all yes" to A of "Text, Song and Drafts"), +807 B:
    # lib/replayline.js +626, app.js +181 (160,932 measured). And LOWERED,
    # in both places together, by the calm open's part 2 (the owner's "Yes
    # calm"): the Pad's first shape left app.js for lib/chromefit.js
    # padShape, which also reads a draft's noted shape, -69 B (160,863
    # measured). And RAISED, in both places together, by full screen's x
    # toned by what lies under it (the owner's "yes on all dinge", No dinge,
    # the last four), +346 B: lib/smartfade.js +329, the drawing's head read
    # by the foot's own reader, app.js +17 (161,209 measured). And LOWERED by
    # Wrap's sixth carve: serializeSkribl() and saveDraft() to editor_draft.js,
    # net of the link page resting on the wrap (160,456 measured). And
    # LOWERED, in both places together, by Wrap's eighth carve: pressureSize()
    # to editor_draw.js, -694 B, net of the link page's opening (the paper
    # coming off: its loader, the lead and the music waiting with it, app.js
    # +651), 160,227 measured. And LOWERED, in both places together, by
    # Wrap's ninth carve: beginWetStroke() to editor_draw.js, -373 B, net of
    # a paper that draws itself (app.js: the paper a canvas on its ground,
    # +133) and of the paper on the drawing's own box in full screen (the
    # box said once, --dw and --dh, +136), 160,123 measured. And RAISED, in
    # both places together, by the gift's music (Wrap, step 4; "Wrap,
    # mocked", answers 9 and 10, both A), +1,212 B, all app.js: the tune's
    # bytes asked for with the page (asked for in the tap, a phone's
    # connection brought them too late to play) and the tune played from the
    # tap that opens the paper, the drawing's music held
    # for it and risen as it falls, a pause, a scrub, Restart or Watch again
    # ending it (a loop's lap not), the sound switch and the phone's session
    # knowing it; lib/gifttune.js itself has its own pin below (161,335
    # measured, 210 B under the target line). And RAISED, in both places
    # together, by the artist's Fade (the owner's B, Dec 5: a Fade row on the
    # Wrap card), +28 B, all app.js: the link page hands the paper's `fade`
    # to lib/gifttune.js (161,363 measured, 182 B under the target line).
    # And LOWERED by the link page's way back to your own drawing reading the
    # Pad's address off the button (data-pad, which a host's "Make your own"
    # leaves the editors' own), -9 B, all app.js (161,354 measured). And
    # RAISED, in both places together, by the photo's blur in the drawing's
    # own pixels (the owner's "Yes on the blur", Dec 10), +165 B, all app.js:
    # the link page softens a photo by the drawing's pixels it shows, and
    # fetches lib/photoblur.js with lib/photofit.js for a softened photo
    # only, to paint it with no rim; spent first, the four modules fetched for
    # the drawing that needs one share one loader (161,519 measured, 26 B
    # under the target line). And RAISED, in both places together, by
    # nothing said inside a post (the owner's "Say nothing inside a post",
    # Dec 11), +20 B, all app.js: loadSkribl says nothing when a host lays
    # its own drawing in again (`said` false, editor_compose.js). Looked for
    # a spend first: the cheapest is one helper for app.js's twelve
    # `document.body.classList.contains('player-mode')` (about 400 B), too
    # wide to ride with a one-line fix, and named here as the next spend
    # (161,539 measured, 6 B under the target line). And RAISED, in both
    # places together, by the Studio's sittings (the owner's "All yes" to
    # round two, Dec 12: "over 3 weeks" in the chip), +637 B: lib/replayline.js
    # +373 (madeOver(), and the line's madeMs, "Drawn in 4 hr 12 min over 3
    # weeks"), app.js +264 (the takes beside the strokes, a take's start noted,
    # a loaded drawing's taken, and the link page's span from its line).
    # Spent first: the takes' cleaning and the drawing's own list moved to
    # editor_draft.js, which the link page never loads (app.js was +788 B
    # before). 162,176 measured, 6 B under the target line. And RAISED, in
    # both places together, by watching the sittings (round four's A, the
    # owner's "Yes", Dec 13), +1,569 B: lib/replayline.js +1,207 (each
    # sitting a chapter of the strip, "sitting 4 of 9" in the bubble, and
    # color-mix()'s colour read for the track), app.js +362 (the link page's
    # line's places to its strip, and the words between its clocks). 163,745
    # measured, 6 B under the target line. And RAISED, in both places
    # together, by Blooby on screen, Skribl in the code (item 15 of "totally
    # integrated", the owner's yes, Dec 13), +163 B: app.js +163 (a drawing's
    # link page says the page's words where a host names the app: its
    # messages' word in one place, showPlayerError; a title kept with no name
    # left as the server wrote it, in the page's words; and the Pad's
    # canvas-locked toast). Spent first: the messages' word said once rather
    # than at each of the six (+206 B before), and the page's words script
    # only where a host names the app, so the link page's HTML is as it was.
    # 163,908 measured, 6 B under the target line. And RAISED, in both
    # places together, by Ink (the owner's "All yes", Dec 14), +57 B: app.js
    # (a stroke's first point says it has no point before it, null, which the
    # tapers read as 0 and Ink as its own start; and a pinch stops the pool
    # with the stroke). Main red after #1343, whose pull request ran neither
    # suite. 163,965 measured, 6 B under the target line.
    # And RAISED, in both places together, by the papers (A: the owner's "All
    # yes", Dec 14, with leave to grow the player about 5 KB for them), +519
    # B: app.js (a drawing's paper read as it loads, laid on the canvas's box
    # at every fit, and lib/grain.js fetched for a drawing on one). Spent
    # first: what only the editor does with a paper went to editor_draft.js,
    # which the link page never loads (+1,173 B before), and the paper itself
    # comes only with a drawing on one (pinned below). 164,484 measured, 6 B
    # under the target line.
    # And RAISED, in both places together, by the pens on the papers (B: the
    # owner's "Yes to all", Dec 15, knowing "the player grows"), +1,925 B:
    # app.js (a line's pen passed to every painter, the replay's layer shown
    # and laid through the paper's tooth for a Pencil, a Pencil's whole line
    # laid in its own box, and a drawing whose pens meet its paper waiting
    # for lib/grain.js before its first ink). Spent first: the tooth's layer
    # work went to lib/grain.js (toothLayer), which only a drawing on a
    # paper fetches (+2,480 B before). 166,409 measured, 6 B under the
    # target line.
    # And RAISED, in both places together, by scratch to watch (the owner's
    # "All yes", Dec 16: everywhere a drawing plays), +1,857 B:
    # lib/tappause.js +2,218 (the gesture every player shares: a sideways
    # drag at the finger's speed, a hold that runs on fast, the click either
    # ends with no tap). Spent first: lib/replayline.js's own drawing drag
    # went to it (-361 B). 168,266 measured, 6 B under the target line.
    # And RAISED, in both places together, by watercolor's first step (the
    # owner's "All yes", Dec 16), +2,052 B: app.js's hooks for the water (its
    # canvas, a replay's water beside its ink, the link page's water resting
    # and drying, a water line kept off the ink). Spent first: the water's
    # own code, its canvas, its following a replay and its drying, went into
    # lib/watercolor.js, which only a drawing with water fetches (-1,428 B).
    # 170,318 measured, 6 B under the target line.
    # And RAISED, in both places together, by watercolor's second step (the
    # owner's "All yes", Dec 16: Flip and the files), +1,117 B: app.js's
    # hooks for a Flip's paint (each page's water under its ink, the page
    # underneath's, a page that draws itself growing and drying its, the
    # pages' pictures worked out ahead with Play waiting for them, no single
    # drawing's water under a Flip). Spent first: the work-ahead's loop went
    # into lib/watercolor.js (ahead), one for both players and Flip (-254 B).
    # 171,435 measured, 6 B under the target line.
    # And LOWERED, in both places together, by the tenth carve (the owner's
    # yes, Dec 17, to the eyedropper reading paint and the small Pencil fixes,
    # FUTURE.md 6ay M2 and M3), -741 B: the Pad's artwork stage and the
    # eyedropper's pick (padArtwork, sampleColorAt) went to editor_draw.js
    # (-1,077 B), which paid for the paint's hook in the stage and the
    # Pencil's own layer with stroke layers off (app.js strokeCompositor,
    # +336 B before). 170,694 measured, 6 B under the target line.
    # And RAISED, in both places together, by Let it dry in every replay (W1:
    # the owner's "All yes", Dec 19), +209 B: app.js's pauseAfter and its
    # LET_DRY_MS, the cap every gap of the replay's clock asks, a Let it dry's
    # kept up to a second. Nothing to spend first: lib/watercolor.js arrives
    # after the clock is built. 170,903 measured, 6 B under the target line.
    # And RAISED, in both places together, by a new drawing's ground from its
    # first frame (Dec 20, a bug found filming M1's mock: the Pad came up
    # black in the light theme until editor_draft.js gave it Paper), +55 B:
    # app.js's bgColor reads lib/canvasground.js's first, which the editors
    # load before it and the player never does. Nothing to spend first: the
    # one read has to be in app.js, where the ground is first painted.
    # 170,958 measured, 6 B under the target line.
    # And RAISED, in both places together, by Plays, once or on a loop (the
    # owner's "All yes", Dec 20), +93 B: app.js's link page starts its Loop
    # lit for a drawing its artist put on a loop (`playLoop`), and loadSkribl
    # reads the pick for the editors, as it reads the speed. Spent first: the
    # Loop button's two writes became one function, its state written as the
    # boolean it is (+153 B before). 171,051 measured, 6 B under the target
    # line.
    # And RAISED, in both places together, by X3, watercolor at 16x (the
    # owner's "Yes to cal's picks", Dec 21), +501 B: app.js asks a replay's
    # water of a helper thread (waterFor, given the replay's timeline) and
    # holds the replay's clock where the paint is (waterHold, the link page's
    # and the Pad's Play's) unless a song keeps the clock. Spent first: the
    # two holds folded into one function with the anchor's move passed in,
    # the helper reading the speed as it starts in place of a call for it
    # (+688 B before). 171,552 measured, 6 B under the target line.
    # And RAISED, in both places together, by a whole song (the owner's "All
    # yes", Dec 22), +1,470 B: a song played from its own buffer and found
    # behind its mark, a drawing's rest under it, a Flip's rounds, the song's
    # end (verify_player_isolation says what each file took). 175,588 measured.
    # And RAISED, in both places together, by a short drawing that draws itself
    # again under one (the same "All yes"), +1,400 B: its list laid that many
    # times, and its ink taken off and faded between. 176,988 measured.
    # And RAISED, in both places together, by a mend (Dec 27), +164 B: a Flip
    # held on its link's page, or pointed at on its bar, went back to its first
    # page at the next Play (app.js play, seekTo; verify_loop has the rows).
    # Spent first: its last page said once for its end and for its bar's
    # (+201 B before). 177,152 measured.
    # AND LOWERED, -2,264 B (Jan 1): what folds a long caption comes only with a
    # caption, where every link had it. It pays for what keeps the phone's screen
    # on while a drawing plays (lib/awake.js, beside the drawing; +55 B here, to ask for it).
    check("stripping keeps the player's JS under its ratchet",
          lean_total <= 174_888,
          f"{src_total:,} B of source -> {lean_total:,} B parsed")
    # ...AND THOSE TWO, each under its own: what a caption brings, and what has the screen stay on.
    _cw = re.findall(r"skribl_asset\([\"']([^\"']+\.js)[\"']\)", _words)
    _ck, _ak = (len(strip_bytes((STATIC / "lib" / f).read_bytes(), "lib/" + f)) for f in ("capmore.js", "awake.js"))
    check("what a caption brings, and what has the screen stay on, each stays under its own ratchet",
          _cw == ["lib/capmore.js"] and _ck <= 2_264 and _ak <= 2_255, f"{', '.join(_cw)} {_ck:,} B; lib/awake.js {_ak:,} B parsed")
    # THE MODULE ONLY A RECOLOURED DRAWING FETCHES (lib/recolorplay.js, by
    # app.js on the link page and inlineplayer.js in a post): its own pin, so
    # a download most viewers never make cannot grow unseen either.
    _rc = len(strip_bytes((STATIC / "lib" / "recolorplay.js").read_bytes(), "lib/recolorplay.js"))
    check("the recolour module a recoloured drawing fetches stays under its own ratchet",
          _rc <= 10_120, f"{_rc:,} B parsed")
    # THE MODULE ONLY A SOFTENED PHOTO FETCHES (lib/photoblur.js, by app.js on
    # the link page and inlineplayer.js in a post, to paint the photo in the
    # drawing's own pixels with no rim: the owner's "Yes on the blur", Dec
    # 10), pinned the same way. The editors load it as a tag, where it is
    # theirs to carry. 4,460 measured. RAISED Dec 31, to 5,968: an iPhone's canvas
    # has no filter, so a softened photo was sharp there; it is softened by
    # hand now (byHand).
    _pb = len(strip_bytes((STATIC / "lib" / "photoblur.js").read_bytes(), "lib/photoblur.js"))
    check("the photo module a softened photo fetches stays under its own ratchet",
          _pb <= 5_968, f"{_pb:,} B parsed")
    # THE MODULE ONLY A WRAPPED DRAWING FETCHES (lib/wrapopen.js, by app.js on
    # the link page: the paper coming off, Wrap step 3), pinned the same way,
    # and the sheet it fetches with it (wrapopen.css, its rules: CSS in a
    # script's string is CSS no audit reads, verify_surfaces). 6,296 and
    # 1,100 measured. RAISED by Before Play (Wrap step 3, "Wrap, mocked",
    # answer 6), +378 B: a paper that draws itself is a canvas, so cover()
    # fetches lib/paperdraws.js for it and open() lays its ground under what
    # is drawn, so it comes off as it stands (6,674 measured); and the sheet
    # by the paper on the drawing's own box in full screen, its Open tag in
    # the top corner there, +173 B (1,273 measured). RAISED by a card that
    # opens the same way (Wrap, step 3, third part; "Wrap, mocked", answer
    # 7), +1,636 B: card(), fetched by the in-post player for a wrapped box
    # alone, lays the paper on the box (the paper's picture, or for a solid
    # one that draws itself a canvas on its ground, fetching
    # lib/paperdraws.js once for the page), keeps it on the drawing's own box
    # while the box changes (--dw and --dh, until the paper has gone), and
    # takes the macro's own tag off with it (cover()'s `own`) (8,310
    # measured); and the sheet by the card's own rules, +307 B: no Play and
    # no controls while wrapped, the tag the box's look and not a button, in
    # the face the box's Play pill wears, and gone with the picture where the
    # module did not come (1,580 measured). RAISED by Peel by hand (W5, the
    # owner's "All yes", Dec 18), +8,032 B: byHand(), for a paper that peels
    # alone: its corner turned at rest (one canvas over the paper, the
    # drawing's ground under the fold, the fold's own data-gone), the grip a
    # finger takes it by (the whole turned corner, its clip-path), the pull
    # (the corner with the finger, the bare ground under it), letting go
    # (past a third on from where it is, the player playing; short, gliding
    # back; Reduce Motion's fade and settle), the click a drag ends kept from
    # opening it, and open() from wherever the corner is; card() lays it on a
    # card that is told it peels (16,342 measured); and the sheet by the
    # grip's own rules, +236 B (1,816 measured). RAISED by "Drawn in 47 min"
    # on the wrapping (W7, the owner's "Yes", Dec 19), +700 B: card() puts
    # what Play would say in the Open tag, the longest of it that fits beside
    # a turned corner, kept fitted as the box and the corner are sized
    # (17,042 measured); and the sheet by its quieter words, +59 B (1,875).
    # RAISED by what a drawing shows, for somebody who can't see it (Dec 30),
    # +131 B: a wrapped one says it once it is open, and not before (17,173).
    _wo = len(strip_bytes((STATIC / "lib" / "wrapopen.js").read_bytes(), "lib/wrapopen.js"))
    _woc = len(strip_css_bytes((STATIC / "wrapopen.css").read_bytes()))
    check("the module a wrapped drawing fetches to open, and its sheet, stay under their own ratchets",
          _wo <= 17_173 and _woc <= 1_875, f"{_wo:,} B parsed; its sheet {_woc:,} B")
    # THE MODULE ONLY A PAPER THAT DRAWS ITSELF FETCHES (lib/paperdraws.js,
    # by lib/wrapopen.js where the page says SKRIBL_PAPERDRAWS: Wrap step 3,
    # Before Play), pinned the same way. 4,200 measured (its photo's blur in
    # the drawing's own units, as its lines are, +4). RAISED by a card (Wrap,
    # step 3, third part; fetched there at the address the macro says, its
    # `draws`), +577 B: on a card it draws through the in-post player's own
    # pieces (SkriblInline.engine) where app.js's are not on the page, one
    # engine either way and never a third, and finds the paper at the
    # address the card gives it (its `src`) (4,777 measured). RAISED Dec 31,
    # +464 B: a softened photo under a paper that draws itself is softened by
    # lib/photoblur.js, which it fetches for that alone (its own way was the
    # canvas's filter, and an iPhone's canvas has none) (5,241 measured).
    _pd = len(strip_bytes((STATIC / "lib" / "paperdraws.js").read_bytes(), "lib/paperdraws.js"))
    check("the module a paper that draws itself fetches stays under its own ratchet",
          _pd <= 5_241, f"{_pd:,} B parsed")
    # THE MODULE ONLY A WRAP WITH A TUNE FETCHES (lib/gifttune.js, by app.js
    # on the link page and by inlineplayer.js on a card, where the paper says
    # `"tune": true`: Wrap step 4, the gift's music), pinned the same way: the
    # tune's bytes asked for once a page, before the tap, played from the Open
    # tap as the paper comes off, handed over to the drawing's own music or
    # faded at its own end; a tune that cannot be had, asked for early and
    # caught there, never an error on the page. 2,910 measured. RAISED by the
    # artist's Fade (the owner's B, Dec 5: a Fade row on the Wrap card), +132
    # B: start() takes the paper's `fade`, 0 to 4 s (as short as a fade goes
    # without a click at 0), for both the hand over and a tune's own end,
    # and a post made before it keeps 1.8 s and 1.2 s (3,042 measured).
    _gt = len(strip_bytes((STATIC / "lib" / "gifttune.js").read_bytes(), "lib/gifttune.js"))
    check("the module a wrap with a tune fetches stays under its own ratchet",
          _gt <= 3_042, f"{_gt:,} B parsed")
    # THE MODULE ONLY A DRAWING ON A PAPER FETCHES (lib/grain.js, by app.js on
    # the link page and inlineplayer.js in a post: the papers, A, the owner's
    # "All yes", Dec 14), pinned the same way: a paper's grain under the ink
    # and its shadow over it, made for the paper, its colour and the drawing's
    # size, and laid on the screen in canvases of its own. The editors load it
    # as a tag, where it is theirs to carry. 6,558 measured.
    # RAISED by the pens on the papers (B, Dec 15): how a pen meets the paper
    # (Ink's feather, the Pencil's tooth, a Pencil's line laid in its own box,
    # and the tooth's layer work, moved here from both players), fetched only
    # with a drawing on a paper, as before. 13,642 measured.
    _gr = len(strip_bytes((STATIC / "lib" / "grain.js").read_bytes(), "lib/grain.js"))
    check("the module a drawing on a paper fetches stays under its own ratchet",
          _gr <= 13_642, f"{_gr:,} B parsed")
    # A DRAWING WITH WORDS ON ITS BACK (Dec 27): its two tabs, turning over, this page's controls handed to the words, and the
    # laying out of what a post keeps. Loaded for such a drawing alone (with inlineplayer.js, a post's own player, weighed in
    # verify_inline), and by no other page's viewer. 27,141 measured; 29,421 since Dec 28, with a post opened on the words a
    # search found, lit where their ink is (twosides.js light, bloobwatch.js spot). RAISED by a maker's name (the signature, Dec
    # 28), +2,720 B, for what has to be here whichever of the two a page has: that one side can turn round on the way, which side
    # plays as it lands, one height for the two lines (a mend: the page moved as a paper was turned), and this page's own picture
    # of its drawing, for its lines to be lifted off. 32,141 measured. AND BY THE WAYS THE WORDS COME (evening, Dec 29), +235 B: a
    # paper asks its name what it wears while its words are up, and what stands on it follows. 32,376 measured.
    # AND BY A MEND (Dec 30), +136 B: the link page tells the name on it when its photo has come, as a post's player does. 32,512 measured.
    # RAISED by words in front (Jan 1; FUTURE.md 6az), +4,215 B: a post that rests on a picture of them has them come at the first touch, laid where their picture is, and its
    # Play, its full screen, its hearts and its line are theirs from then on; what a name is asked where nobody's stands (words with nothing behind them); words in front stood as high
    # as leaves their paper a foot, and a long one let go to nothing there; the same words made a drawing a player plays, which Make's preview wants too; and this page's own, which
    # has them written before anybody presses, and keeps a Play pressed before they have come. 36,888 measured.
    # RAISED by a Bloob's end (Jan 1), +508 B: words in front say that they have come to it; a long one keeps the foot of its paper free all the way up, for what a site offers
    # then; and it comes to its rest, written or held, a px at a time at least, however short its last word. 37,396 measured.
    _tw = re.findall(r"skribl_asset\([\"']([^\"']+\.js)[\"']\)", _two)
    _twb = sum(len(strip_bytes((STATIC / f).read_bytes(), f)) for f in _tw if f != "inlineplayer.js")
    check("the modules a drawing with words on its back loads stay under their own ratchet",
          sorted(_tw) == ["inlineplayer.js", "lib/bloobwatch.js", "lib/linksides.js", "lib/papertabs.js", "lib/twosides.js"] and _twb <= 37_396,
          f"{_twb:,} B parsed: {', '.join(_tw)}")
    # ...AND ONE WITH ITS MAKER'S NAME ON IT (the signature, Dec 28): where the name stands and its ink, and the drawing's own
    # lines become its words; and, +426 B, that it is another one from the moment somebody signs it, its page still up. Loaded for
    # such a drawing alone, and nobody pays for it who has the tabs. 24,233 measured. RAISED by the ways the words come (Dec 29),
    # +3,690 B: lib/inklift.js is the clock of all of them now (what a way says of itself, its time there and back, one moment of
    # it held, what stays under the words), and lib/signedname.js finds one, waits for its file and follows its night over a whole
    # screen. 27,983 measured. +27 B, the same day: a name asks whoever shows it how big its paper is, where that is not what is seen
    # (the Post sheet, on its way up; the asking is all a post carries of it). And by the tide, +543 B: what lies over a paper at each moment is a way's to say, where its name stands
    # is measured once for each, and where the screen is from the paper. 28,557 measured. And by still water, +77 B:
    # a way may say it is the drawing that a name lies on there (its water is clear), and gives back what it had of the screen's chip. 28,634 measured. AND BY A MEND (Dec 30), +55 B: only a line
    # that flies is cut out of the picture, so a dot the pen tapped, and a line worth next to no writing, no longer goes out at once. 28,689 measured. And by another, +20 B: a name hears that the photo under it has come, late or not. 28,709 measured. AND BY THE WIND (Dec 30), +326 B: the threads, and the taking of a line that
    # flies out of the picture, are handed to a way of its own that asks for them (`flock`, `cut`), and the ink's own way asks the same. 29,035 measured. (The pen, Dec 31, whose time is as long as its words are, asks 30 B more of the clock, and what was said twice there pays for it: 29,001.) RAISED by words in front (Jan 1), +766 B: a paper may begin on them, with nothing seen to go; what lies under them can be had as
    # a picture, for the one a post rests on; they are signed as they end, as a drawing is; and a name that takes them to a drawing nobody has seen says so; and in the evening the ground of its box is the sky, out to its edge and round its corners. 30,263 measured. A way itself is a file of its own, for a drawing whose words come so, each under a ceiling of its own (the evening's raised by 493 B on Jan 1: it says what its sky is as a ground).
    _nm = re.findall(r"skribl_asset\([\"']([^\"']+\.js)[\"']\)", _named)
    _nmb = sum(len(strip_bytes((STATIC / f).read_bytes(), f)) for f in _nm)
    check("the modules a maker's name brings stay under their own ratchet",
          sorted(_nm) == ["lib/inklift.js", "lib/signedname.js"] and _nmb <= 30_263,
          f"{_nmb:,} B parsed: {', '.join(_nm)}")
    _ways = {"evening": 7_990, "tide": 4_415, "still": 8_885, "wind": 12_598, "pen": 6_640, "lamp": 8_430}
    _wb = {w: len(strip_bytes((STATIC / "lib" / f"{w}.js").read_bytes(), f"lib/{w}.js")) for w in _ways}
    check("...and each way the words can come stays under its own", all(_wb[w] <= _ways[w] for w in _ways), json.dumps(_wb))
    # START-HERE concluded from a function count that reaching 153,600 needs a
    # separate player entry point, and the v199 handoff concluded from a
    # predicted 153,741 that it does not. Both were wrong in opposite
    # directions: comment stripping plus token-aware whitespace collapse
    # (_collapse_whitespace) REACHES the target with room to spare. Assert it,
    # so any regression that pushes the player back over the line is loud.
    # What keep_banner would cost, printed rather than asserted: it is the
    # number jsstrip.strip_comments's docstring cites for having the flag off
    # by default, and a figure in a docstring that nothing re-measures is how
    # the previous one (4,491 B, over a player that never had those files)
    # stayed wrong across several releases.
    _banner = 0
    for _f in player_js:
        _m = re.match(r"\s*/\*.*?\*/", (STATIC / _f).read_text(encoding="utf-8"), re.S)
        if _m:
            _banner += len(_m.group(0))
    print(f"    keeping our own leading block comments would add {_banner:,} B "
          f"across {len(player_js)} player scripts (jsstrip's keep_banner=False)")

    # WHAT THE TARGET IS FOR, so the next person does not read it as slack:
    # START-HERE concluded from a function count that reaching it needs a
    # separate player entry point, and the v199 handoff concluded it does not.
    # The number is the evidence for the second, and it is met.
    #
    # THE RULE: this target comes out of the 5 editor globals and the
    # editor-only paths verify_player_isolation still counts on the player, not
    # out of this line. A target raised once per release is a record of
    # spending, not an achievement.
    #
    # It was broken once before, deliberately and in writing, to ship the
    # viewer's speed control with 25 B of margin -- and then reversed by the
    # carve the same note had named as the debt, rather than left at the spent
    # value with a comfortable margin. That is the only way this line is
    # allowed to move: name the debt when you spend, pay it when you can.
    #
    # WHAT IS LEFT OF THE DEBT, so the next person finds a figure and not a
    # feeling: ~1,365 lines of editor-only code sat in app.js and shipped to
    # every player, less the ~270 the music preview carve moved. The photo
    # drawer was carvable because its call sites were ALL already outside
    # app.js. The music preview's were not: clearCanvas and resetMediaForLoad,
    # which the player runs through loadSkribl, and Pad's Play, whose hidden
    # button the player's page keeps. Each now calls into editor_music.js
    # behind a typeof guard. Next, the Web Audio engine's wrappers
    # (startWebAudioLoop and the rest), which editor_draw.js calls too.
    #
    # AND A CARVE CAN BREAK THE EDITOR INVISIBLY. `bindEl('resetPhotoBtn',
    # 'click', resetPhotoAdjustments)` sits at app.js's TOP LEVEL and passes
    # the handler BY REFERENCE, so the name has to exist when that line runs --
    # and a function carved into a file that loads after app.js does not. The
    # Pad threw a ReferenceError on load and abandoned every line after it.
    # verify_boot's "the script reached its last line" is the only gate that
    # caught it. A binding travels with its function.
    #
    # "-109 B under" is what this line said when it FAILED, which reads as a
    # margin and is a deficit. Over and under are named, not signed.
    #
    # BROKEN THE SECOND TIME, deliberately and in writing (after v326, #546),
    # AND PAID. The owner chose the smart fade for every full screen, the link
    # page's included, and lib/smartfade.js took the player 4,865 B over. The
    # line moved to the spent value with the debt named, the owner chose how
    # to pay it ("1, carve it"), and the music preview carve paid it: the
    # line is back at 153,800, with 2,127 B to spare.
    #
    # BROKEN THE THIRD TIME, deliberately and in writing (a bug fix, the
    # owner's "All yes" to no click where the sound starts or stops). The
    # fade is 1,181 B of the player, 902 of them the glide itself, and took
    # it 737 B over: it replaces nothing the player had but the stops it
    # rewrote, which were spent first. The line moves to the spent value and
    # 25 B, and THE DEBT IS NAMED, not yet tied to a carve. The first
    # candidate: lib/audioloop.js's WAV writers (audioBufferToWavDataURL,
    # encodeWavFromChannels, buildTrimmedLoopWav: 2,761 B served), which only
    # the editors and a post's making call, into a file the link page does
    # not load; that would move this line back to 153,800. Put to the owner,
    # whose choice it is how, or whether, to pay it.
    #
    # AND 2,268 B MORE, IN WRITING, at the owner's "all yes" on the posting
    # mock (2b B: a long drawing's picture at once, then sharp): playerPre and
    # the sliced first paint, all app.js. Spent value and 25 B again; the line
    # is now 3,001 B over 153,800, and the carve named above is still the
    # first candidate.
    #
    # AND 3,569 B MORE, IN WRITING, at the owner's "all yes" from the phone:
    # the caption at two lines with a more (lib/capmore.js, shared with the
    # gallery) and Back to Pad on your own post. The line is now 6,570 B over
    # 153,800; the carve named above is still the first candidate.
    #
    # AND 223 B MORE, IN WRITING, at the posting mock's "all yes" (2b:
    # "Opening a long drawing in Pad stops freezing too"): the sliced paint's
    # way to lay the rest at once, and loadSkribl asking the editor's own
    # paint and growth, all app.js. The line is now 6,793 B over 153,800; the
    # carve named above is still the first candidate.
    #
    # AND 120 B MORE, IN WRITING, for replays laying back only what changed
    # (FUTURE 6z item 11): the stroke compositor's box and its clipped
    # present, all app.js. The line is now 6,913 B over 153,800; the carve
    # named above is still the first candidate.
    #
    # AND 807 B MORE, IN WRITING, at the owner's "all yes" to A of "Text,
    # Song and Drafts": the Song choice with the speeds (lib/replayline.js
    # +626, app.js +181). The line is now 7,745 B over 153,800; the carve
    # named above is still the first candidate.
    #
    # AND 637 B MORE, IN WRITING, at the owner's "All yes" to round two of
    # the Studio (Dec 12): the sittings, "over 3 weeks" after the time on the
    # pill and in the line (lib/replayline.js +373, app.js +264; the takes'
    # own code went to editor_draft.js first). The carve named above is still
    # the first candidate.
    #
    # AND 1,569 B MORE, IN WRITING, at the owner's "Yes" to round four's A
    # (Dec 13): watching the sittings, each one a chapter of the strip and
    # "sitting 4 of 9" between the link page's clocks (lib/replayline.js
    # +1,207, app.js +362). The carve named above is still the first
    # candidate.
    #
    # AND 163 B MORE, IN WRITING, at the owner's yes to item 15 of "totally
    # integrated" (Dec 13): a drawing's link page in the page's words where a
    # host names the app (app.js +163; the messages' word said once, +206 B
    # before). The carve named above is still the first candidate.
    #
    # AND 57 B MORE, IN WRITING, at the owner's "All yes" to Ink (Dec 14):
    # a stroke's first point, and a pinch stopping the pool (app.js +57).
    # The carve named above is still the first candidate.
    #
    # AND 519 B MORE, IN WRITING, at the owner's "All yes" to the papers
    # (Dec 14): a drawing's paper laid on the link page (app.js +519; the
    # editor's half went to editor_draft.js first, +1,173 B before). The
    # carve named above is still the first candidate.
    #
    # AND 1,925 B MORE, IN WRITING, at the owner's "Yes to all" to the pens on
    # the papers (Dec 15, B: "the player grows"): a line's pen through every
    # painter of the link page (app.js +1,925; the tooth's layer work went to
    # lib/grain.js first, +2,480 B before). The carve named above is still
    # the first candidate.
    #
    # AND 1,857 B MORE, IN WRITING, at the owner's "All yes" to scratch to
    # watch (Dec 16): the gesture every player shares, in lib/tappause.js
    # (+2,218; the replay line's own drag went to it first, -361).
    #
    # AND 2,052 B MORE at the owner's "All yes" to watercolor (Dec 16): the
    # player's hooks for the water (its code is lib/watercolor.js's, fetched
    # only for a drawing that has some; -1,428 B went there first).
    #
    # AND 1,117 B MORE at its second step (Flip and the files): a Flip's
    # pages' paint on the link page (the work-ahead's loop went to
    # lib/watercolor.js first, -254 B).
    #
    # AND 741 B LESS at the tenth carve (Dec 17): the Pad's artwork stage and
    # the eyedropper's pick to editor_draw.js (-1,077 B), paying for the
    # paint's hook in the stage and the Pencil's own layer (+336 B).
    #
    # AND 209 B MORE at the owner's "All yes" to Let it dry in every replay
    # (W1, Dec 19): the cap every gap of the replay's clock asks (app.js
    # pauseAfter, LET_DRY_MS); lib/watercolor.js arrives too late to hold it.
    #
    # AND 55 B MORE for a new drawing's ground from its first frame (Dec 20):
    # app.js's bgColor reads lib/canvasground.js's first, so the Pad no
    # longer comes up black in the light theme.
    #
    # AND 501 B MORE for X3, watercolor at 16x (the owner's "Yes to cal's
    # picks", Dec 21): a replay's water asked of a helper thread, and the
    # replay's clock held where the paint is (app.js waterFor, waterHold),
    # spent first as verify_player_isolation's line says (+688 B before).
    #
    # AND 348 B MORE for the fix after X3 (Dec 21): a painting's post picture
    # waits for its paint as well as its ink (app.js paintIn), spent first as
    # verify_player_isolation's line says (+420 B before).
    #
    # AND 2,218 B MORE for Follow the music (the owner's "Music yes to your
    # picks", Dec 22): a drawing laid where its song has its lines, and its
    # song ended on its last beat, spent first as verify_player_isolation's
    # line says (+2,600 B before).
    #
    # AND 1,470 B MORE for a whole song (the owner's "All yes", Dec 22): a song
    # played from its own buffer, found behind its mark, and what a drawing and
    # a Flip do under it (verify_player_isolation's line says what each file
    # took), spent first (+1,560 B before).
    #
    # AND 1,400 B MORE for a short drawing that draws itself again under one
    # (the same "All yes"), spent first as verify_player_isolation's line says.
    #
    # AND 164 B MORE for a mend (Dec 27): a Flip goes on from the page it was
    # held on, or pointed at, on its link's page.
    _target = 174_894
    _margin = _target - lean_total
    check(f"REACHES the {_target:,} target (strip + whitespace collapse; 153,800 once its debt is paid)",
          lean_total <= _target,
          f"lean_total {lean_total:,} B — "
          + (f"{_margin:,} B of margin left" if _margin >= 0
             else f"OVER the target by {-_margin:,} B"))

    pg.close()

    # ---- CSS (v315, SK312-004): stripped stylesheets must style identically --
    # The player's stylesheet was 63% comments. Stripping it is only safe if
    # the page it styles is the same page, so this compares EVERY element's
    # full computed style with the stripped CSS against the same page with the
    # raw files swapped back in (the unbusted URL, which is never stripped).
    print("\nSTRIP — CSS: the stripped stylesheets style every element identically")
    _req = urllib.request.Request(BASE + "/api/skribls", method="POST",
        data=json.dumps({"frames": [{"strokes": [{"x": 10, "y": 10, "color": "#fff", "size": 4, "t": 0, "start": True},
                                                {"x": 60, "y": 40, "color": "#fff", "size": 4, "t": 40}],
                                     "strokeGroups": [2], "background": {"color": "#101418"}}],
                         "title": "CSS strip fixture", "visibility": "public"}).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_req, timeout=15) as _r:
        _pid = json.loads(_r.read())["id"]
    # The other editor's page, fetched ahead (lib/editorswitch.js), is a
    # <link> added to the head when the page is idle: in one load and not yet
    # in the other, it shifts every element after it. It carries no style.
    # NOR HAS ANYTHING ELSE THAT IS NEVER DRAWN, and their order is the
    # network's: a file that comes once the page is idle adds itself to the
    # head, and may add a sheet of its own (lib/flower.js), before or after the
    # next one does (red once, one lane of the two, after #1644: a SCRIPT and a
    # LINK the other way about, in both pairs). What is compared is what is drawn.
    SIG = """() => [...document.querySelectorAll('*')].filter(el => !el.matches('link, script, style, meta, title, base, template')).map(el => {
        const cs = getComputedStyle(el), kv = [];
        for (let i = 0; i < cs.length; i++) kv.push(cs[i] + ':' + cs.getPropertyValue(cs[i]));
        // SORTED: Chromium enumerates custom properties in a different order on
        // each load, which made every element "differ" before this -- the
        // instrument, not the strip, going red.
        // With a name for the element, so a red can say which one it was.
        const name = el.tagName + (el.id ? '#' + el.id : '') + ((el.getAttribute('class') || '').trim() ? '.' + el.getAttribute('class').trim().split(/\\s+/).join('.') : '');
        return [name, el.tagName + '|' + kv.sort().join('|')]; })"""
    GONE = """() => { const w = document.querySelector('.canvas-empty-hint.is-start .canvas-empty-hand');
        return !w || w.getAttribute('data-state') === 'gone'; }"""
    CALM = "*,*::before,*::after{transition:none!important;animation:none!important;caret-color:auto!important}"
    # ONE CLOCK FOR BOTH LOADS. The gallery prints each post's age ("now",
    # "1m"), and the fixture above is seconds old: when the minute turned
    # between the stripped load and the raw one, the age text changed width and
    # four boxes beside it "differed" -- red on main in both CI jobs, green
    # locally on a gallery too short to reach it. Different TEXT, not different
    # styling; the instrument, not the strip. Both loads now read the same time.
    FROZEN = time.time()

    def _sig(path, raw):
        ctx = b.new_context(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
        p = ctx.new_page()
        if raw:
            def _swap(route):
                u = route.request.url
                resp = route.fetch(url=u.split("?")[0])
                route.fulfill(response=resp, body=resp.body())
            p.route(re.compile(r".*\.css(\?.*)?$"), _swap)
        p.clock.set_fixed_time(FROZEN)
        p.goto(BASE + path, wait_until="load")
        p.add_style_tag(content=CALM)
        p.wait_for_timeout(1200)
        # "DRAW ANYTHING" STANDS UNTIL IT HAS BEEN READ, AND THEN GOES (lib/handwords.js): 1.17 to 1.24 s after the load
        # here, the very edge of the pause above, so one page of a pair had the words and its twin did not, twice running
        # (main red after #1637, one lane of the two). They are waited for by name. Nothing else of the page moves until
        # How it works' pages come, 2.5 s after the load.
        waits.until(p, GONE, "an empty paper's words to go")
        out = p.evaluate(SIG)
        ctx.close()
        return out

    # WHICH ELEMENT, AND WHAT ABOUT IT: the properties that differ, so a red
    # says what the strip changed (the one red on main, after #810, could only
    # say "25 differ" and the first element's opening custom properties).
    def _said(a, z, i):
        ka = dict(kv.split(":", 1) for kv in a[i][1].split("|")[1:] if ":" in kv)
        kz = dict(kv.split(":", 1) for kv in z[i][1].split("|")[1:] if ":" in kv)
        props = sorted(k for k in set(ka) | set(kz) if ka.get(k) != kz.get(k))
        return a[i][0][:60] + ": " + "; ".join(f"{k} {ka.get(k)!r} vs {kz.get(k)!r}" for k in props[:4])

    def _pair(path):
        a, z = _sig(path, False), _sig(path, True)
        return a, z, [i for i, (x, y) in enumerate(zip(a, z)) if x[1] != y[1]]

    # A STRIP CHANGES A STYLE ON EVERY LOAD; the page's own timing does not.
    # The gallery went red once on main after #810 (sqlite 2/6 only: 25 of its
    # 1,800 elements; the postgres twin and the next run green, and none in
    # thirteen loads here of a gallery filled as CI fills it, slowed to 6x):
    # something on one load still settling. So a pair that differs is loaded
    # again, stripped and raw. A stylesheet the strip changed differs in both
    # pairs and stays red; a difference the second pair does not repeat was
    # the page's own timing, and the row says so beside its pass.
    for _path in ("/skribl-pad", "/flip", "/gallery", "/s/" + _pid):
        lean_sig, raw_sig, _diff = _pair(_path)
        _first = ""
        if _diff or len(lean_sig) != len(raw_sig):
            _first = (f"; a first pair differed ({len(lean_sig)} vs {len(raw_sig)} elements, {len(_diff)} differ"
                      + (f", first {_said(lean_sig, raw_sig, _diff[0])}" if _diff else "") + ") and was loaded again")
            lean_sig, raw_sig, _diff = _pair(_path)
        check(f"{_path.split('/')[1] or _path}: every element computes the same style, stripped or raw",
              len(lean_sig) == len(raw_sig) and not _diff and len(lean_sig) > 20,
              f"{len(lean_sig)} vs {len(raw_sig)} elements; {len(_diff)} differ"
              + (f" (first: {_said(lean_sig, raw_sig, _diff[0])})" if _diff else "") + _first)

    _raw_css = (ROOT / "skribl" / "static" / "player.css").read_bytes()
    with urllib.request.urlopen(BASE + "/s/" + _pid) as _r:
        _html = _r.read().decode()
    _href = re.search(r'href="([^"]*player\.css\?v=[^"]*)"', _html)
    _served_css = _served(_href.group(1))[0] if _href else b""
    # BROKEN IN WRITING with the JavaScript's (after v326, #546): the smart
    # fade's band rules and their four --on-canvas tokens took the stylesheet
    # 681 B over 40,000. The line moves to the spent value and 25 B. THE DEBT
    # is not yet tied to a carve; the first candidate is the band's own
    # selectors, which name its controls in every rule where one class set by
    # lib/smartfade.js would do. Put to the owner with the JavaScript's.
    #
    # AND 73 B MORE, IN WRITING, at one full screen: the band's no-double-tap
    # rule (`touch-action: manipulation` on its buttons and its speeds, one
    # rule, 73 B served), which the Gallery's old full-screen bar had and the
    # link page's band never did. The Gallery and the Library wear that band
    # now, so the rule went where it comes from. Spent value and 25 B again.
    #
    # AND 71 B MORE, IN WRITING, at the owner's yes to no shadow on any full
    # screen (Q6): `.canvas-wrap:is(:fullscreen, .is-immersive-page)` drops
    # the canvas frame's ring and vignette, the link page's full screen and
    # the Pad's own (the same frame). Spent value and 25 B again.
    #
    # AND 75 B MORE, IN WRITING, at Safari's Page Zoom at 150% (L3): the ⋯
    # menu's card and its point follow --menu-shift, so the card stays inside
    # the window when the ⋯ wraps to mid-screen, and the card is never wider
    # than the window less 16px. Spent value and 25 B again.
    #
    # AND 845 B MORE, IN WRITING, at the owner's "all yes" on the posting
    # mock: the link page's way back to the site that named its home (the
    # .player-home pill, and on a phone the room kept clear under it) and its
    # caption a size up under a title a step up. Spent value and 25 B again.
    #
    # AND 571 B MORE, IN WRITING, at the posting mock's 2b B (the owner's
    # "all yes"): the post's picture over the canvas while the drawing comes,
    # and the transport waiting unseen and rising when it can play. Spent
    # value and 25 B again.
    #
    # AND 25 B MORE, IN WRITING, for a bug fix from the owner's own phone (a
    # caption of long runs of letters ran off both edges of the link page):
    # overflow-wrap on the link page's words. Spent value and 25 B again.
    #
    # AND 677 B MORE, IN WRITING, at the same "all yes": the caption at two
    # lines and its more, and the way back's chevron. Spent value and 25 B
    # again.
    #
    # AND 440 B MORE, IN WRITING, at the owner's "all yes" to A of "Text,
    # Song and Drafts": the Song choice's pill on the link page, whole on one
    # line from a 320px phone up. Spent value and 25 B again.
    #
    # AND 57 B MORE, IN WRITING, for a bug fix (main red after #776): the
    # pill wraps a whole choice to a second row in a face too wide to hold it
    # on one. Spent value and 25 B again.
    #
    # AND 180 B MORE, IN WRITING, at the owner's "all yes" to the Blooby app's
    # top edge on the link page (Nov 16): the strip's two rules, 6px of the
    # page's own ground at the top, from the Home Screen alone. Spent value
    # and 25 B again.
    #
    # AND 1,377 B MORE, IN WRITING, at the owner's "all yes" to "The edges"
    # (part four, Nov 16): the link page's lines one screen pixel. Spent
    # value and 25 B again.
    #
    # AND 193 B MORE, IN WRITING, at the owner's "Yes to all" to "Just a
    # Border" in the editors (Nov 16): the second button's tint and its
    # hover, both themes, copied with the token block. How it works' well
    # spent 73 B first, written in its one rule.
    #
    # AND 81 B MORE, IN WRITING, at the owner's "All yes" to "No dinge" (Nov
    # 16): the tokens its glass, its off words, its wells, counts and
    # placeholders are written in, both themes. Four tokens nothing read any
    # more spent 266 B first.
    #
    # AND 259 B MORE, IN WRITING, at the owner's "All yes" to No dinge's
    # last round (Nov 17): the pressed look's fill and ring, both themes,
    # its ring on Loop, the round buttons' line mixed over the lilac (so
    # Increase Contrast still strengthens it), and full screen's scrubber
    # keeping its wash. The border the lit button repeated spent 26 B first.
    #
    # AND 59 B LESS at the owner's "yes on all dinge" to No dinge, the last
    # four (Nov 18): the Play pill the lilac, its grey wash and edges gone,
    # the dark glass violet, full screen's x joining its rules. 45,546
    # measured, and 25 B again.
    #
    # AND 523 B MORE, IN WRITING, at the owner's "All yes" to the colour
    # audit's choices (Nov 21): a step of --hair for each density between
    # 1x, 2x and 3x (426 B), and the second ink's and the violet's names
    # pointing at the one where their colour was written out, with the
    # letters' thinning gone (97 B net). 45,955 measured, and 25 B again.
    #
    # AND 58 B MORE for a bug of its own (Nov 21): a button, a field and a
    # choice take the page's font, one rule. 46,013 measured, and 25 B again.
    #
    # AND 197 B MORE for another (Nov 22): a held finger selects no control,
    # one rule. 46,210 measured, and 25 B again.
    #
    # AND 209 B MORE at the owner's yes to item 15 of "totally integrated"
    # (Dec 13: "made with blooby."): a host's own mark at a drawing's foot,
    # one rule (two before, +281 B). 46,419 measured, and 25 B again.
    #
    # AND 64 B MORE at the owner's pick of the header mock (Dec 19, "PAD and
    # FLIP in a box"): the mode's box's lilac as a token, in both themes'
    # blocks, which the player keeps whole. 46,489 measured, and 25 B again.
    #
    # AND 284 B BACK at the owner's pick of Dec 23 (the mode's word on a tab on
    # the paper): the box's lilac token and the mode's old word beside the
    # mark, neither worn by anything now. 46,205 measured, and 25 B again.
    #
    # AND 41 B MORE for the owner's phone turned sideways (Dec 23: "Turning the
    # phone sideways then back messes it up"): one line that tells an iPhone
    # the page's words are the size they were drawn, which the site's pages
    # always said and the editors and this player never did. 46,246 measured,
    # and 25 B again.
    _css_target = 46_271
    check(f"the player's stylesheet is served stripped, under the {_css_target:,}-byte target (40,000 once its debt is paid)",
          _href is not None and 0 < len(_served_css) <= _css_target and len(_served_css) < len(_raw_css),
          f"{len(_served_css):,} B served of {len(_raw_css):,} B on disk")
    check("...and a legal banner in CSS survives the strip",
          b"/*! keep */" in strip_css_bytes(b"/*! keep */\np{color:red}/* gone */\nq{}"))
    b.close()

bad = [n for ok, n in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (f"  FAILURES: {', '.join(bad)}" if bad else ""))
sys.exit(1 if bad else 0)
