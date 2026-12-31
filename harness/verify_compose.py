"""Compose mode: the Pad opened from a host's composer, and the rule it obeys.

skribls.net's composer has a row of attachment buttons and one of them is a
Skribl. Pressing it opens the editor over the feed; you draw; "Add to post"
puts the drawing in the draft; pressing the button again reopens the editor
with it; the host's Post publishes the lot. That flow is driven end to end
here, on the real /feed page, through the real iframe, with a real recording.

THE RULE THIS SUITE EXISTS TO PIN: COMPOSE MODE PUBLISHES NOTHING.

An attachment is not a post. The alternative — publish on "Add to post", and
republish on every edit — is not merely untidy, it is broken twice over, and
both failures are silent:

  * POST /api/skribls is CREATE-ONLY (routes.py registers one POST and two
    GETs). Every edit would orphan the previous skribl and spend another slot
    of the author's posting quota on a drawing nobody will see.
  * An abandoned draft would leave a published, shareable skribl behind that
    the host has no way to withdraw.

So the assertions below count POSTs. Not "does it work" — how many times it
talked to the server, and when.

The second thing asserted is that what compose hands back is what Pad would
have posted: same serialisation, same share-card thumbnail, same mono audio
bake. editor_post.js has one buildPostPayload() and both endings call it, and
this suite checks the RESULT rather than the arrangement — a composed skribl
and a Pad-posted one, from the same drawing, must agree.
"""
import json
import math
import os
import pathlib
import re
import sys
import urllib.request
from assertions import make_check
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = pathlib.Path(__file__).resolve().parents[1]

try:
    from playwright.sync_api import sync_playwright
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    print("No assertions were executed. This is NOT evidence compose mode works.")
    raise SystemExit(77)

results = []


check = make_check(results)


def draw(pg, box, turns=4, n=70):
    """A real recording, over real wall clock — see verify_inline.py's note."""
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx, cy)
    pg.mouse.down()
    for i in range(n):
        t = i / n
        pg.mouse.move(cx + math.cos(t * math.pi * turns) * (25 + t * 140),
                      cy + math.sin(t * math.pi * turns) * (25 + t * 110))
        if i % 5 == 0:
            pg.wait_for_timeout(90)
    pg.mouse.up()


INK = """(sel) => {
  const c = document.querySelector(sel);
  if (!c || !c.width) return -1;
  const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
  const r = d[0], g = d[1], b = d[2], a = d[3];
  let n = 0;
  for (let i = 0; i < d.length; i += 4)
    if (Math.abs(d[i]-r) + Math.abs(d[i+1]-g) + Math.abs(d[i+2]-b)
        + Math.abs(d[i+3]-a) > 24) n++;
  return n;
}"""

EDITOR_INK = """() => {
  const c = document.getElementById('padFrame').contentDocument
              .getElementById('canvas');
  const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
  let n = 0;
  for (let i = 3; i < d.length; i += 4) if (d[i] > 0) n++;
  return n;
}"""


def frame_booted(page, key, timeout=30000):
    """Wait until the editor in #padFrame is ready to be drawn on: its boot
    mark is up (app.js raises __skriblBoot.pad on its last line, flip.js
    __skriblBoot.flip) AND its DOMContentLoaded has run to its end, which is
    after every deferred script. Fixed waits of 3-4 s stood in for this, and
    in the v323 seal's second release run a stroke drawn after one landed
    before the Pad was listening: no stroke, so Record stayed hidden through
    the click's whole 30 s. A frame that has just switched editors is waited
    on by the new one's key, which the old document never carried.

    THE BOOT MARK IS NOT THE CANVAS LISTENING (main after #1288 and #1289,
    Dec 10: the same 30 s, on sqlite 7/8 and then on postgresql 7/8). The
    mark proves app.js reached its end; the canvas's pen handlers are
    editor_draw.js's, a later deferred script, so a stroke made 300 ms after
    the mark found no listener whenever a script after app.js came late from
    a busy server. Shown here: editor_draw.js held back 1.5 s and nothing
    else, the mark and 300 ms drew too soon and Record never showed (2 of 2);
    waiting for DOMContentLoaded's end, it did (2 of 2). A slower CPU alone
    did not lose a stroke here (6, 10 and 14 times slower, 3 of 3 each), and
    what made CI's scripts come late is not known."""
    page.wait_for_function("""k => { const f = document.getElementById('padFrame');
        const w = f && f.contentWindow;
        if (!(w && w.__skriblBoot && w.__skriblBoot[k])) return false;
        const nav = w.performance.getEntriesByType('navigation')[0];
        return !!(nav && nav.domContentLoadedEventEnd > 0); }""", arg=key, timeout=timeout)
    page.wait_for_timeout(300)


with sync_playwright() as sp:
    b = sp.chromium.launch()
    # THE DARK THEME, EXPLICITLY (v292): the literals below are the dark ramp's amber. Since
    # v292 a bare page follows the OS and headless Chromium says light, on which amber is
    # rgb(138, 91, 0). The pin is the semantics (amber, not green, not red); measured on the
    # ramp it was written for.
    pg = b.new_page(viewport={"width": 1240, "height": 980}, color_scheme="dark")

    errs = []
    posts = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    # EVERY WRITE TO THE API, counted. This list is the suite's main instrument.
    pg.on("request", lambda r: posts.append(r.url)
          if r.method == "POST" and "/api/skribls" in r.url else None)

    browsing.goto(pg, BASE, "/feed")

    # ---- the button is there, and it is the only real one ------------------
    check("the host composer offers a Skribl alongside its own attachments",
          pg.locator("#padBtn").count() == 1)
    check("nothing is attached and nothing can be posted yet",
          pg.evaluate("() => document.getElementById('postBtn').disabled") is True)

    # ---- open the editor ---------------------------------------------------
    # Captured BEFORE the click, because the assertion below is about what the
    # page had NOT done yet.
    src_before = pg.evaluate(
        "() => document.getElementById('padFrame').getAttribute('src')")
    pg.click("#padBtn")
    # Ready when the Pad says so (frame_booted). SKRIBL_MODE below is no sign
    # of it: the template sets that before any script runs.
    frame_booted(pg, "pad")
    mode = pg.evaluate("() => document.getElementById('padFrame').contentWindow.SKRIBL_MODE")
    check("the pad icon opens the editor in compose mode",
          mode == "compose", f"SKRIBL_MODE={mode!r}")
    check("the overlay is open over the feed",
          pg.evaluate("() => !document.getElementById('padOverlay').hidden"))

    fr = pg.frame_locator("#padFrame")
    label = fr.locator("#postSubmitLabel").inner_text()
    check("the editor's button says it is attaching, not publishing",
          label.strip() == "Add to post", f"reads {label.strip()!r}")

    # THE EDITOR IS NOT LOADED UNTIL IT IS ASKED FOR (lib/composehost.js rule 1).
    # A composer that put the pad's ~500 KB in an iframe on every feed view
    # would charge every visitor for a drawing tool they never opened.
    #
    # This assertion used to be check(..., True, "src is set on open"), which
    # asserts the literal True and cannot fail — it would have stayed green
    # through any regression it names. It reads the attribute now.
    check("the editor was not loaded until the pad icon was pressed",
          not src_before or src_before in ("", "about:blank"),
          f"src before the click was {src_before!r}")
    src_after = pg.evaluate(
        "() => document.getElementById('padFrame').getAttribute('src')")
    check("...and pressing it is what set the src",
          bool(src_after) and src_after not in ("", "about:blank"),
          f"src after the click was {src_after!r}")

    # ---- draw and attach ---------------------------------------------------
    draw(pg, fr.locator("#canvas").bounding_box())
    pg.wait_for_timeout(400)
    fr.locator("#recordBtn").click()
    pg.wait_for_timeout(400)
    fr.locator("#postBtn").click()
    pg.wait_for_timeout(1000)
    fr.locator("#postSubmitBtn").click()
    pg.wait_for_timeout(4000)

    check("attaching closes the overlay",
          pg.evaluate("() => document.getElementById('padOverlay').hidden") is True)
    check("the drawing is attached to the draft",
          pg.evaluate("() => !document.getElementById('composerAttach').hidden") is True)

    # THE ASSERTION THIS SUITE IS FOR.
    check("attaching a drawing PUBLISHES NOTHING",
          not posts,
          f"{len(posts)} POST(s) to /api/skribls before the host posted: {posts}")

    ink = pg.evaluate(INK, "#composerSkribl .skribl-inline-canvas")
    check("the draft shows the real in-post player with the real drawing in it",
          ink > 500,
          f"{ink} pixels of ink — a composer that previews a thumbnail is "
          f"previewing something other than what it will publish")
    st = pg.evaluate("""() => {
        const el = document.getElementById('composerSkribl');
        const p = window.SkriblInline.players().filter(x => x.el === el)[0];
        return p ? p.state() : null; }""")
    check("the draft's player has no id, because there is nothing to have one",
          st and st["id"] is None and st["loaded"] is True, json.dumps(st))
    check("the draft is at rest, not showing a finished progress bar",
          pg.evaluate("""() => parseFloat(document.querySelector(
             '#composerSkribl .skribl-inline-prog').style.width) || 0""") == 0)

    # ---- re-edit -----------------------------------------------------------
    # COUNT THE LOAD MESSAGE, not just the ink. The ink assertion below passes
    # even with lib/composehost.js's re-edit push disabled, because the editor
    # iframe is still loaded and still holding the drawing from the previous
    # open — so it measures the editor's retained state, not the handshake.
    # Rule 2 is the guarantee that the editor shows the DRAFT's payload rather
    # than whatever it happens to have kept, which is what makes it correct
    # when the host sets a payload the editor has never seen (setPayload).
    # Mutation-tested: disabling the push takes this to 0 and leaves the ink
    # assertion green.
    pg.evaluate("""() => {
        var w = document.getElementById('padFrame').contentWindow;
        w.__skriblLoads = 0;
        w.__skriblToasts = [];
        var said = w.showToast;
        w.showToast = function (m) { w.__skriblToasts.push(String(m)); return said.apply(this, arguments); };
        w.addEventListener('message', function (e) {
          if (e.data && e.data.type === 'skribl:compose:load') w.__skriblLoads++;
        });
    }""")
    pg.click("#editSkriblBtn")
    pg.wait_for_timeout(3500)
    loads = pg.evaluate(
        "() => document.getElementById('padFrame').contentWindow.__skriblLoads")
    check("re-opening pushes the draft's payload into the loaded editor",
          loads == 1,
          f"{loads} skribl:compose:load message(s) — without this the editor "
          f"shows whatever it kept, not what the draft holds")
    restored = pg.evaluate(EDITOR_INK)
    check("re-opening the editor brings the drawing back",
          restored > 500,
          f"{restored} inked pixels in the editor — without this, 'change it' "
          f"means 'draw it again'")
    # SAYS NOTHING INSIDE A POST (the owner's pick, Dec 11): the host laying its
    # drawing in again is not a draft being loaded, so no "Draft loaded".
    toasts = pg.evaluate("() => document.getElementById('padFrame').contentWindow.__skriblToasts")
    check("re-opening says nothing: the host laying its drawing in again is not a draft loaded, so no \"Draft loaded\"",
          loads == 1 and "Draft loaded" not in toasts, f"toasts on the way back: {toasts}")

    draw(pg, fr.locator("#canvas").bounding_box(), turns=2)
    pg.wait_for_timeout(400)
    fr.locator("#postBtn").click()
    pg.wait_for_timeout(1000)
    fr.locator("#postSubmitBtn").click()
    pg.wait_for_timeout(4000)
    check("editing an attached drawing still publishes nothing",
          not posts,
          f"{len(posts)} POST(s) after an edit — this is the orphan-per-edit "
          f"failure the design exists to avoid")

    # ---- post --------------------------------------------------------------
    pg.fill("#composerText", "drew this in the composer")
    pg.click("#postBtn")
    pg.wait_for_timeout(6000)
    check("the host's Post makes exactly one skribl",
          len(posts) == 1, f"{len(posts)} POST(s): {posts}")
    status = pg.inner_text("#composerStatus")
    check("the composer reports the post landed", "Posted" in status, status)
    check("the new post is in the feed, playing through the in-post player",
          pg.evaluate("() => document.getElementById('feedList').children.length") >= 1)
    check("the composer is empty again and cannot post a second time by accident",
          pg.evaluate("""() => document.getElementById('composerAttach').hidden
                            && document.getElementById('postBtn').disabled""") is True)
    # lib/composehost.js rule 3: clearing drops the EDITOR too, not just the
    # payload. Without it the next pad press reopens the drawing that was just
    # posted, and the author's next Skribl starts as a copy of their last one.
    check("clearing reset the editor frame, so the next pad press starts blank",
          pg.evaluate("() => document.getElementById('padFrame').getAttribute('src')")
          == "about:blank",
          pg.evaluate("() => document.getElementById('padFrame').getAttribute('src')"))
    check("no page errors through the whole flow", not errs, "; ".join(errs[:2]))

    posted_id = pg.evaluate("""() => {
        const el = document.querySelector('#feedList [data-skribl-id]');
        return el ? el.getAttribute('data-skribl-id') : null; }""")
    check("the posted skribl has an id the host can store on its own row",
          bool(posted_id), str(posted_id))

    # THE POST JUST MADE IS IN ITS DRAWING'S SHAPE AT ONCE (the owner's phone,
    # after #786). It was put in with its id alone, so it sat in the 16:9 box
    # with the share card's ground at its sides and a line that said only
    # "watching at 1x", until a reload. Read now, and read again in a fresh
    # page from the listing: the two have to be the same post.
    _SEEN = """(id) => { const b = document.querySelector('#feedList [data-skribl-id="' + id + '"]');
        if (!b) return null; const r = b.getBoundingClientRect(), say = b.parentNode.querySelector('.skribl-inline-say');
        let line = null; try { line = JSON.parse(b.getAttribute('data-skribl-line')); } catch (e) {}
        return { w: +b.getAttribute('data-skribl-w') || 0, h: +b.getAttribute('data-skribl-h') || 0,
                 shaped: b.classList.contains('is-shaped'), ar: +(r.width / r.height).toFixed(3),
                 line: line, say: say ? say.textContent.replace(/\\s+/g, ' ').trim() : null }; }"""
    _now = pg.evaluate(_SEEN, posted_id)
    check("the post just made is in its drawing's shape at once, and its line says how long it was drawn",
          bool(_now) and _now["shaped"] and _now["w"] > 0 and _now["h"] > 0
          and abs(_now["ar"] - _now["w"] / _now["h"]) < 0.02
          and bool(_now["line"]) and "drawn" in (_now["say"] or "").lower(), json.dumps(_now))
    _pg2 = b.new_page(viewport={"width": 1240, "height": 980}, color_scheme="dark")
    browsing.goto(_pg2, BASE, "/feed")
    _pg2.wait_for_function("""(id) => { const b = document.querySelector('#feedList [data-skribl-id="' + id + '"]');
        const s = b && b.parentNode.querySelector('.skribl-inline-say');
        return !!(s && s.textContent.trim()); }""", arg=posted_id, timeout=15000)
    _then = _pg2.evaluate(_SEEN, posted_id)
    check("...the same as the listing shows it after a reload: shape, size and line",
          bool(_now) and bool(_then) and all(_now[k] == _then[k] for k in ("w", "h", "shaped", "line", "say"))
          and abs(_now["ar"] - _then["ar"]) < 0.01,
          f"now {json.dumps(_now)}; after a reload {json.dumps(_then)}")
    _pg2.close()
    pg.close()

    # ---- WHAT WAS PUBLISHED IS WHAT PAD WOULD HAVE PUBLISHED ---------------
    # buildPostPayload() is shared by both endings, so the composed skribl must
    # carry the post-time work: the share-card thumbnail that becomes the idle
    # poster, and a visibility the host chose rather than the API default.
    with urllib.request.urlopen(BASE + "/api/skribls/" + posted_id, timeout=20) as r:
        env = json.loads(r.read().decode())
    sk = env.get("skribl") or {}
    check("the composed skribl carries a real drawing",
          bool((sk.get("frames") or [{}])[0].get("strokes")),
          "frames[0].strokes is where a Pad recording lives")
    # The GET envelope drops the thumbnail deliberately (routes.py), so the
    # card route is where to see whether one was stored: a real card is served
    # inline, a missing one redirects to the static branded image.
    req = urllib.request.Request(BASE + "/s/" + posted_id + "/card.png")
    with urllib.request.urlopen(req, timeout=20) as r:
        card_url = r.geturl()
    check("the composed skribl has its own share card, so the feed poster is "
          "its drawing and not the generic one",
          "og-card" not in card_url,
          f"card resolved to {card_url}; the generic og-card here would mean "
          f"buildPostPayload()'s thumbnail step did not run on this path")
    # The HOST decided this, not Skribl. POST /api/skribls defaults to
    # "unlisted" — a link-sharing product's correct default — and a feed's
    # composer is exactly the caller that means otherwise. It rides in the body
    # the composer sent, which is why it comes back in the stored payload.
    check("the host's composer chose the visibility rather than taking the "
          "API's link-sharing default",
          sk.get("visibility") == "public",
          f"payload carried visibility={sk.get('visibility')!r}")
    with urllib.request.urlopen(BASE + "/api/skribls?limit=50", timeout=20) as r:
        listed = json.loads(r.read().decode())
    check("the composed skribl appears in GET /api/skribls",
          any(i["id"] == posted_id for i in listed.get("items", [])),
          "the composer sent visibility=public; the API's own default is "
          "unlisted, which would keep it out of every feed")

    # ---- the carve ---------------------------------------------------------
    # editor_compose.js is an editor_*.js file, so verify_player_isolation.py's
    # glob enrols it automatically and fails if the player ever loads it. What
    # that glob cannot say is that the ordinary Pad does not load it either: it
    # is compose-only, and a Pad that loaded it would answer postMessages from
    # whatever framed it.
    plain = urllib.request.urlopen(BASE + "/skribl-pad", timeout=20).read().decode()
    composed = urllib.request.urlopen(BASE + "/skribl-pad?compose=1", timeout=20).read().decode()
    check("the ordinary Pad does not load editor_compose.js",
          "editor_compose.js" not in plain)
    check("the compose Pad does", "editor_compose.js" in composed)
    check("the ordinary Pad still says it is publishing",
          "Post to Skribl" in plain and "Add to post" not in plain)

    # The handshake targets an origin, never '*'. A wildcard would post the
    # author's drawing to whatever page happened to be framing the editor.
    src = (ROOT / "skribl" / "static" / "editor_compose.js").read_text(encoding="utf-8")
    check("the compose handshake never posts a drawing to a wildcard origin",
          "'*'" not in src and '"*"' not in src,
          "postMessage(msg, '*') would hand the drawing to any framing page")
    check("and it ignores messages from any other origin",
          "e.origin !== HOST_ORIGIN" in src)

    # ---- the post sheet's sound marker -------------------------------------
    # The toolbar's music mark, repeated on the sheet at the moment of posting.
    # It exists for the AMBER case: a loop is remembered, its file is gone, and
    # without this the author posts silence believing otherwise.
    #
    # "The same glyph as the toolbar" is asserted as RENDERED, not as source. A
    # copy of the path data would satisfy any grep written against the template
    # and drift the first time one of the two is redrawn — which is exactly how
    # the in-post player's markup ended up written three times.
    # The macro has its own file since the tab strip became a partial both
    # editors include (the dock redesign): the sheet's callers are in the post
    # sheet's own partial (_skribl_post.html, on both editors since Flip posts
    # through it): its sound line and, since Wrap step 4, the Opening music
    # line's Add a tune and its chosen tune's tile; the Music tab's in
    # _skribl_media_tabs.html.
    _T = ROOT / "skribl" / "templates" / "skribl"
    _glyph = (_T / "_skribl_music_glyph.html").read_text(encoding="utf-8")
    tmpl = (_T / "_skribl_post.html").read_text(encoding="utf-8")
    _tabs = (_T / "_skribl_media_tabs.html").read_text(encoding="utf-8")
    _copies = sum(t.count('d="M9 18V5l12-2v13"') for t in (_glyph, tmpl, _tabs))
    check("the music glyph's path data is written ONCE, in its macro",
          _copies == 1 and _glyph.count('d="M9 18V5l12-2v13"') == 1,
          f"{_copies} copies — a second one is a redraw waiting to disagree "
          f"with the first")
    _calls = tmpl.count("{{ music_glyph() }}") + _tabs.count("{{ music_glyph() }}")
    check("...and every caller reaches it through the macro (the sheet's sound line, its Opening music line's Add a"
          " tune and its tune's tile, the Music tab)",
          _calls == 4 and tmpl.count("{{ music_glyph() }}") == 3,
          f"{_calls} call(s)")
    # The music drawer draws the note three times (the empty drop area, the
    # loaded row's tile, the re-add card) and held two raw copies of its path
    # before the drawer redesign. Every one goes through the macro now.
    _drawer = (_T / "_skribl_music_drawer.html").read_text(encoding="utf-8")
    _raw, _via = _drawer.count('d="M9 18V5l12-2v13"'), _drawer.count("{{ music_glyph() }}")
    check("the music drawer reaches the glyph through the macro, never a copy",
          _raw == 0 and _via >= 3 and "import music_glyph" in _drawer,
          f"{_raw} raw copies, {_via} macro calls")

    pad = b.new_page(viewport={"width": 1180, "height": 900}, color_scheme="dark")
    perrs = []
    pad.on("pageerror", lambda e: perrs.append(str(e)))
    browsing.goto(pad, BASE, "/skribl-pad")
    draw(pad, pad.locator("#canvas").bounding_box(), turns=2)
    pad.wait_for_timeout(300)
    pad.locator("#recordBtn").click()
    pad.wait_for_timeout(600)

    # SILENT: nothing renders at all, so the sheet is exactly as it was.
    pad.locator("#postBtn").click()
    pad.wait_for_timeout(900)
    check("a Skribl with no music shows no sound marker",
          pad.evaluate("() => document.getElementById('postSound').hidden") is True)

    # THE GLYPHS ARE THE SAME, as rendered. Compares the DOM the browser
    # actually built from both macro calls.
    same = pad.evaluate(
        "() => { var a = document.querySelector('#mediaTabMusic svg');"
        "        var b = document.querySelector('#postSound svg');"
        "        return (a && b) ? (a.outerHTML === b.outerHTML) : null; }")
    check("the sheet's glyph is byte-identical to the Media drawer's Music tab, as rendered",
          same is True, f"outerHTML comparison returned {same!r}")

    # GREEN: a loop is loaded. Driven by the toolbar's own dot, which is the
    # app's existing statement about the track — a second opinion computed here
    # could disagree with it, and then one mark would say two things.
    pad.evaluate("() => { var d = document.getElementById('musicTabDot');"
                 "        d.hidden = false; d.classList.remove('pending'); }")
    pad.keyboard.press("Escape")
    pad.wait_for_timeout(500)
    pad.locator("#postBtn").click()
    pad.wait_for_timeout(900)
    st = pad.evaluate(
        "() => { var m = document.getElementById('postSound');"
        "        var d = document.getElementById('postSoundDot');"
        "        return { hidden: m.hidden, pending: d.classList.contains('pending'),"
        "                 bg: getComputedStyle(d).backgroundColor,"
        # WHEREVER THE WORDS ARE, `title` FIRST. editor_post.js writes this
        # marker's words to `title` after load, and on a fine pointer
        # lib/tooltip.js moves every title to `data-tip` and removes it --
        # including the ones written after load, since v310. For the tick
        # that wrote it the new words are still in `title`, so freshest
        # first and the empty string a removed title leaves falls through.
        "                 title: (m.getAttribute('title')"
        "                         || m.getAttribute('data-tip')),"
        "                 sr: document.getElementById('postSoundText').textContent,"
        "                 tag: m.tagName }; }")
    check("a loaded loop shows the marker", st["hidden"] is False, json.dumps(st))
    # Read from the token rather than typed, so lifting --good does not have to
    # be chased through the suites. The point of the assertion is that the sheet
    # marker and the toolbar dot are THE SAME green, not which green it is.
    # `pad`, not `pg`: this section drives its own page and pg was closed long
    # before. Using the wrong one crashed the suite outright, which is at least
    # the loud kind of wrong.
    _good = pad.evaluate(
        "() => getComputedStyle(document.documentElement)"
        ".getPropertyValue('--good').trim()")
    _toolbar = pad.evaluate(
        "() => getComputedStyle(document.getElementById('musicTabDot'))"
        ".backgroundColor")
    check("...in --good green, the same colour the toolbar dot uses",
          st["bg"] == _toolbar and bool(_good),
          f"sheet {st['bg']} vs toolbar {_toolbar} (--good: {_good})")
    check("...and it says so in text, not only in colour",
          "has sound" in (st["sr"] or "") and st["sr"] == st["title"],
          json.dumps({"sr": st["sr"], "title": st["title"]}))
    # On the toolbar this mark is a button that opens the music drawer. Here
    # there is nothing to open, so it must not invite a tap.
    check("the marker is not a button — nothing to tap and be disappointed by",
          st["tag"] == "SPAN", st["tag"])
    check("and it has no pointer cursor",
          pad.evaluate("() => getComputedStyle("
                       "document.getElementById('postSound')).cursor") != "pointer")

    # AMBER: remembered, file gone. THE STATE THAT EARNS THE FEATURE.
    pad.evaluate("() => document.getElementById('musicTabDot')"
                 ".classList.add('pending')")
    pad.keyboard.press("Escape")
    pad.wait_for_timeout(500)
    pad.locator("#postBtn").click()
    pad.wait_for_timeout(900)
    st2 = pad.evaluate(
        "() => { var d = document.getElementById('postSoundDot');"
        "        return { pending: d.classList.contains('pending'),"
        "                 bg: getComputedStyle(d).backgroundColor,"
        "                 sr: document.getElementById('postSoundText').textContent }; }")
    check("a remembered loop whose file is gone goes amber, not green",
          st2["pending"] is True and st2["bg"] == "rgb(255, 210, 63)",
          json.dumps(st2))
    check("...and says the post will have no sound, which is the whole point",
          "missing" in (st2["sr"] or "") and "without sound" in (st2["sr"] or ""),
          st2["sr"])
    check("no page errors from the marker", not perrs, "; ".join(perrs[:2]))
    pad.close()

    # ADD IS NEVER GREYED OUT IN COMPOSE MODE (owner, mock A2). It was dimmed
    # until there was a take, looked broken to someone who had come to add a
    # drawing, and could not say why. Both editors: before anything is drawn
    # the button is painted at full strength, a REAL click at its centre lands
    # on it, says what is missing in the editor's status region and opens
    # nothing; once there is something to add, the same click opens the sheet.
    print("\nCOMPOSE — Add is always ready, and says why when it cannot add")
    _A2 = (("Pad", "/skribl-pad?compose=1", "#canvas", "#toast",
            "() => { const o = document.getElementById('postOverlay'); return !!o && !o.hidden; }"),
           ("Flip", "/flip?compose=1", "#pad", "#flipChip",
            "() => { const o = document.getElementById('postOverlay'); return !!o && !o.hidden; }"))
    for _name, _path, _cv, _say, _opened in _A2:
        _ac = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        _ap = _ac.new_page()
        _aerr = []
        _ap.on("pageerror", lambda e: _aerr.append(str(e)))
        browsing.goto(_ap, BASE, _path)
        _ap.wait_for_timeout(600)
        _ap.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _st = _ap.evaluate("""() => { const p = document.getElementById('postBtn'), r = p.getBoundingClientRect();
            const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
            return { attr: p.hasAttribute('disabled'), aria: p.getAttribute('aria-disabled'),
                     op: getComputedStyle(p).opacity, onIt: !!(hit && p.contains(hit)) }; }""")
        check(f"{_name}: before anything is drawn, Add is painted ready and takes the tap",
              not _st["attr"] and _st["aria"] is None and _st["op"] == "1" and _st["onIt"], json.dumps(_st))
        _bb = _ap.locator("#postBtn").bounding_box()
        _ap.mouse.click(_bb["x"] + _bb["width"] / 2, _bb["y"] + _bb["height"] / 2)
        _ap.wait_for_timeout(400)
        _msg = _ap.evaluate(f"() => document.querySelector('{_say}').textContent")
        check(f"{_name}: ...and a press says what is missing, in the status region",
              "Draw something first, then Add" in (_msg or "")
              and _ap.evaluate(f"() => document.querySelector('{_say}').getAttribute('role')") == "status",
              repr(_msg))
        check(f"{_name}: ...and opens nothing", _ap.evaluate(_opened) is False)
        draw(_ap, _ap.locator(_cv).bounding_box(), turns=2, n=40)
        _ap.evaluate("() => { if (typeof recording !== 'undefined' && recording) document.getElementById('recordBtn').click(); }")
        _ap.wait_for_timeout(700)
        _ap.mouse.click(_bb["x"] + _bb["width"] / 2, _bb["y"] + _bb["height"] / 2)
        _ap.wait_for_timeout(900)
        check(f"{_name}: once there is a drawing, the same press opens Add to post",
              _ap.evaluate(_opened) is True)
        check(f"{_name}: no page errors", not _aerr, "; ".join(_aerr[:2]))
        _ac.close()

    # ---- the drawing goes after the words ------------------------------------
    # v315 put it where the cursor was, through a [skribl] marker typed into
    # the text; the owner chose mock M2 over it, so the composer types nothing
    # and the drawing follows the words like a photo. The caret is still put
    # mid-text below, so a marker written "at the cursor" would be caught.
    # Driven through the real iframe, because the composer's half of this runs
    # in onDone, which only the editor's "Add to post" reaches.
    print("\nCOMPOSE — the drawing goes after the words")
    ictx = b.new_context(viewport={"width": 1240, "height": 980}, color_scheme="dark")
    pi = ictx.new_page()
    ierrs = []
    pi.on("pageerror", lambda e: ierrs.append(str(e)))
    # The author has a Pad draft of their own in this browser before they ever
    # compose a post: a real one, drawn on the ordinary Pad and autosaved.
    _SLOT = "() => localStorage.getItem('skribl_autosave_v1')"
    own = ictx.new_page()
    browsing.goto(own, BASE, "/skribl-pad")
    own.wait_for_timeout(1500)
    draw(own, own.locator("#canvas").bounding_box(), turns=3, n=40)
    own.wait_for_function("() => !!localStorage.getItem('skribl_autosave_v1')", timeout=10000)
    own.close()   # its pagehide flush rewrites the slot, so read it after
    browsing.goto(pi, BASE, "/feed")
    OWN_DRAFT = pi.evaluate(_SLOT)
    TOP, BOTTOM = "Made this on the bus.", "Loop it to see where I stopped."
    _caret = """([top, bottom]) => { const t = document.getElementById('composerText');
        t.value = top + '\\n' + bottom; t.focus();
        t.selectionStart = t.selectionEnd = top.length + 1; }"""

    # COMPOSE KEEPS NO PAD DRAFT (v315). It used to share the Pad's autosave
    # slot, which is how this section first went red: the removed drawing was
    # restored on the next open as a finished take, and nothing could be drawn.
    # Asserted AS THE PAD OPENS, because a restored take then blocks drawing and
    # the rest of the flow crashes before a later check could name the cause.
    def attach_one(blank_claim):
        pi.click("#padBtn")
        frame_booted(pi, "pad")
        _ink = pi.evaluate(EDITOR_INK)
        check(blank_claim, _ink == 0, f"{_ink} inked pixels as the Pad opened")
        fi = pi.frame_locator("#padFrame")
        draw(pi, fi.locator("#canvas").bounding_box(), turns=2, n=40)
        pi.wait_for_timeout(300)
        fi.locator("#recordBtn").click()
        pi.wait_for_timeout(300)
        fi.locator("#postBtn").click()
        pi.wait_for_timeout(900)
        fi.locator("#postSubmitBtn").click()
        pi.wait_for_timeout(3000)

    pi.evaluate(_caret, [TOP, BOTTOM])
    attach_one("the composer's Pad opens blank, not on the author's own Pad draft")
    _txt = pi.evaluate("() => document.getElementById('composerText').value")
    # THE DRAWING GOES AFTER THE WORDS, like a photo (owner, mock M2). The
    # composer used to type a [skribl] marker at the caret; it was the most
    # confusing thing on the page and one backspace from gone. Attaching now
    # leaves the text exactly as typed.
    check("attaching leaves the author's words exactly as typed (no marker)",
          _txt == TOP + "\n" + BOTTOM, repr(_txt))
    pi.click("#removeSkriblBtn")
    pi.wait_for_timeout(300)
    _txt = pi.evaluate("() => document.getElementById('composerText').value")
    check("...and removing the drawing leaves them alone too",
          _txt == TOP + "\n" + BOTTOM, repr(_txt))
    pi.evaluate(_caret, [TOP, BOTTOM])
    attach_one("...and a drawing removed from the post does not come back on the next open")
    check("attaching to a post leaves the author's own Pad draft exactly as it was",
          bool(OWN_DRAFT) and pi.evaluate(_SLOT) == OWN_DRAFT,
          "the slot changed" if pi.evaluate(_SLOT) != OWN_DRAFT else "unchanged")
    # YOUR OWN DRAWING, NOT A POSTER (owner, mock P1). The draft tile showed
    # the feed's dim wash and big Play, which hid which drawing was attached.
    # Idle on the finished drawing is the draft player's own rule
    # (verify_inline); what the host page adds is that nothing covers it.
    _tile = pi.evaluate("""() => {
        const el = document.getElementById('composerSkribl');
        const play = el.querySelector('.skribl-inline-play');
        const veil = el.querySelector('.skribl-inline-veil');
        const dur = el.querySelector('.skribl-inline-dur');
        return { playShown: !!(play && play.offsetParent),
                 wash: veil ? getComputedStyle(veil).backgroundImage : 'none',
                 dur: dur && !dur.hidden ? dur.textContent.trim() : null,
                 mark: dur ? getComputedStyle(dur, '::before').borderLeftWidth : null }; }""")
    check("the attached drawing shows plain: no big Play over it, no wash",
          not _tile["playShown"] and _tile["wash"] == "none", json.dumps(_tile))
    check("...and its length chip carries the play mark and the length",
          bool(_tile["dur"]) and ":" in _tile["dur"] and _tile["mark"] not in (None, "0px"),
          json.dumps(_tile))
    pi.click("#postBtn")
    pi.wait_for_timeout(5000)
    _order = pi.evaluate("""() => {
        const post = document.querySelector('#feedList .post');
        if (!post) return null;
        return [...post.children].map(e => e.matches('[data-skribl-inline], .skribl-inline') ? 'PLAYER'
               : e.classList.contains('pbody') ? 'TEXT:' + e.textContent
               : e.classList.contains('skribl-inline-title') ? 'TITLE' : e.className); }""")
    _texts = [x for x in (_order or []) if isinstance(x, str) and x.startswith("TEXT:")]
    check("the posted feed shows the words, then the drawing",
          bool(_order) and "PLAYER" in _order and len(_texts) == 1
          and _texts[0] == "TEXT:" + TOP + "\n" + BOTTOM
          and _order.index(_texts[0]) < _order.index("PLAYER"),
          str(_order))
    check("...and no title line, because the title the composer derived IS those words",
          bool(_order) and "TITLE" not in _order, str(_order))
    check("...and no marker is ever shown",
          all("[skribl]" not in x for x in _texts), str(_texts))
    check("no page errors placing the drawing", not ierrs, "; ".join(ierrs[:2]))
    ictx.close()

    # THE HEADER IN COMPOSE MODE (owner, v316: option B of the mock). A host's
    # floating close sat on the Pad's ⋯ on a phone, and the header called the
    # attach "Post". Compose mode now leads with the editor's own × beside the
    # skribl wordmark, and the button says Add. The × is driven with a REAL
    # click at its centre in the overlay, which is also the painted check: a
    # covered × would not close anything.
    print("\nCOMPOSE — the header: × beside the wordmark, Add, nothing on the ⋯")
    for _vp in ({"width": 360, "height": 740}, {"width": 1280, "height": 900}):
        _hc = b.new_context(viewport=_vp, is_mobile=_vp["width"] < 700, has_touch=_vp["width"] < 700)
        _hp = _hc.new_page()
        browsing.goto(_hp, BASE, "/feed")
        check(f"@{_vp['width']}: the feed floats no close of its own over the editor",
              _hp.locator("#padCloseBtn").count() == 0)
        _hp.click("#padBtn")
        # The Pad's own word that it is listening, not 3.5 s: this was the
        # suite's last fixed wait before a stroke, and on a busy box (main's
        # CI after #682, 1 shard of 2) the stroke went in first and was never
        # drawn, so the reopen row below asked for a drawing there was none
        # of. With the Pad's script held 4 s the fixed wait drew nothing, 2
        # of 2, and this wait drew the stroke, 2 of 2.
        frame_booted(_hp, "pad")
        _hf = [x for x in _hp.frames if "compose=1" in x.url][0]
        _hf.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _hfr = _hp.frame_locator("#padFrame")
        draw(_hp, _hfr.locator("#canvas").bounding_box(), n=40)
        _drawn = _hf.evaluate("() => ({ hasContent, strokes: strokes.length })")
        _hf.evaluate("() => { if (recording) document.getElementById('recordBtn').click(); }")
        _hp.wait_for_timeout(600)
        _g = _hf.evaluate("""() => { if (!document.getElementById('composeCloseBtn')) return null;
            const b = (id) => document.getElementById(id).getBoundingClientRect();
            const x = b('composeCloseBtn'), m = b('menuBtn'), br = document.querySelector('.brand').getBoundingClientRect();
            const lab = document.querySelector('#postBtn .btn-label');
            return { xRight: Math.round(x.right), brandLeft: Math.round(br.left), brandW: Math.round(br.width),
                     menuLeft: Math.round(m.left), label: lab.innerText.trim(),
                     labelShown: getComputedStyle(lab).display !== 'none' && lab.getBoundingClientRect().width > 0 }; }""")
        _want = "Add" if _vp["width"] < 700 else "Add to post"
        check(f"@{_vp['width']}: × first, then the skribl wordmark, and the ⋯ well clear of both",
              bool(_g) and _g["xRight"] <= _g["brandLeft"] + 1 and _g["brandW"] > 20
              and _g["menuLeft"] > _g["xRight"] + 100, str(_g))
        _lab = _hf.evaluate("() => document.querySelector('#postBtn .btn-label').innerText.trim()")
        check(f"@{_vp['width']}: the attach button says {_want!r}, in words",
              _lab == _want and (not _g or _g["labelShown"]), repr(_lab))
        if _g:
            _xb = _hfr.locator("#composeCloseBtn").bounding_box()
            _hp.mouse.click(_xb["x"] + _xb["width"] / 2, _xb["y"] + _xb["height"] / 2)
            _hp.wait_for_timeout(600)
        check(f"@{_vp['width']}: a real tap on × closes the overlay",
              bool(_g) and _hp.evaluate("() => document.getElementById('padOverlay').hidden") is True)
        if _g:
            _hp.click("#padBtn")
            _hp.wait_for_timeout(1200)
        _back = _hf.evaluate("() => ({ hasContent, strokes: strokes.length })")
        check(f"@{_vp['width']}: ...and the drawing is still there when the Skribl button reopens it",
              bool(_g) and _back["hasContent"] is True, f"drawn {_drawn}; reopened {_back}")
        _hc.close()
    # FLIP, FROM THE SAME BUTTON (owner, v316: "couldn't you just select flip
    # from the menu once you've opened the editor?"). The host has ONE Skribl
    # button; the Pad's ⋯ "Flip Mode" row, while composing, opens Flip in the
    # SAME frame in compose mode, and Flip's "Skribl Pad" row comes back. The
    # frame then holds either editor, so the handshake names the editor and a
    # drawing is handed back only to the one that made it.
    print("\nCOMPOSE — Flip from the Pad's ⋯, and back")
    def _cur(pg):
        return [x for x in pg.frames if x.parent_frame is not None][0]
    _fc = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
    _fp = _fc.new_page()
    _ferrs = []
    _fp.on("pageerror", lambda e: _ferrs.append(str(e)))
    _fposts = []
    _fp.on("request", lambda r: _fposts.append(r.url) if r.method == "POST" and "/api/skribls" in r.url else None)
    browsing.goto(_fp, BASE, "/feed")
    _fp.click("#padBtn")
    frame_booted(_fp, "pad")
    _ff = _cur(_fp)
    _ff.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    _ff.evaluate("() => { localStorage.removeItem('skribl_flip_autosave_v1'); document.getElementById('menuBtn').click(); }")
    _fp.wait_for_timeout(400)
    _ff.evaluate("() => document.getElementById('flipBtn').click()")
    frame_booted(_fp, "flip")
    _ff = _cur(_fp)
    _ff.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
    _hdr = _ff.evaluate("""() => ({ path: location.pathname + location.search, x: !!document.getElementById('composeCloseBtn'),
        label: document.querySelector('#postBtn .btn-label').innerText.trim(),
        submit: document.getElementById('postSubmitBtn').textContent.trim() })""")
    check("the Pad's Flip Mode row opens Flip in the composer, with × and Add",
          _hdr["path"].endswith("/flip?compose=1") and _hdr["x"] and _hdr["label"] == "Add"
          and _hdr["submit"] == "Add to post", str(_hdr))
    _ffr = _fp.frame_locator("#padFrame")
    for _dy in (0, 30):
        _bx = _ffr.locator("#pad").bounding_box()
        _cx, _cy = _bx["x"] + _bx["width"] / 2, _bx["y"] + _bx["height"] / 2 + _dy
        _fp.mouse.move(_cx - 50, _cy); _fp.mouse.down()
        for _i in range(30):
            _fp.mouse.move(_cx - 50 + _i * 3, _cy + math.sin(_i / 5) * 25); _fp.wait_for_timeout(15)
        _fp.mouse.up()
        if _dy == 0:
            _ff.evaluate("() => addFrame()")
    _fp.wait_for_timeout(1200)
    check("composing, Flip writes no draft of its own",
          _ff.evaluate("() => localStorage.getItem('skribl_flip_autosave_v1') === null"))
    _ff.evaluate("() => document.getElementById('postBtn').click()")
    _fp.wait_for_timeout(600)
    _ff.evaluate("() => document.getElementById('postSubmitBtn').click()")
    _fp.wait_for_timeout(2500)
    check("Add to post closes the overlay and attaches the animation, publishing nothing",
          _fp.evaluate("() => document.getElementById('padOverlay').hidden") is True and not _fposts,
          f"POSTs: {_fposts}")
    _fp.click("#padBtn")
    _fp.wait_for_timeout(1500)
    _ff = _cur(_fp)
    _re = _ff.evaluate("() => ({ path: location.pathname + location.search, pages: frames.length })")
    check("reopening brings back Flip, holding both pages",
          _re["path"].endswith("/flip?compose=1") and _re["pages"] == 2, str(_re))
    # The Pad's lesson, now Flip's too since it posts through the same sheet: a
    # sheet left open after Add sits over the canvas the author came back to
    # draw on ("the second edit could not draw").
    check("...with the post sheet put away, not left over the canvas",
          _ff.evaluate("() => { const o = document.getElementById('postOverlay'); return !o || o.hidden; }") is True)
    _ff.evaluate("() => document.getElementById('moreBtn').click()")
    _fp.wait_for_timeout(400)
    _ff.evaluate("() => document.getElementById('padBtn').click()")
    _fp.wait_for_timeout(700)
    _sh = _ff.evaluate("""() => ({ shown: !document.getElementById('leaveSheet').hidden,
        title: document.getElementById('leaveSheetTitle').textContent, go: document.getElementById('leaveGo').textContent })""")
    check("switching back with an animation on the canvas asks first, in the composer's words",
          _sh["shown"] and _sh["title"] == "Switch to Skribl Pad?" and _sh["go"] == "Switch", str(_sh))
    _ff.evaluate("() => document.getElementById('leaveGo').click()")
    frame_booted(_fp, "pad")
    _ff = _cur(_fp)
    _pb = _ff.evaluate("() => ({ path: location.pathname + location.search, blank: !hasContent })")
    check("...and the Pad opens in the composer, blank: Flip's animation is not pushed into it",
          _pb["path"].endswith("/skribl-pad?compose=1") and _pb["blank"], str(_pb))
    check("no page errors across the switch", not _ferrs, "; ".join(_ferrs[:2]))
    _fc.close()

    # NO LINK IN THE ⋯ MENU LEAVES A POST WITHOUT ASKING (the walkthrough's
    # mocks, choice 1, the owner's "all yes", Nov 19). Compose keeps no draft
    # (v315), so a link that takes the frame somewhere else takes the drawing
    # with it. The switch to the other editor has asked first since v316; the
    # menu's Library and Public gallery were plain links and did not: a
    # drawing, Library, and the canvas was empty when the browser's Back
    # brought the post up again, the page in between with no way back to it.
    # Inside a post those two are not in the menu now. The check follows EVERY
    # painted link the menu holds, whatever it is called, with a drawing on
    # the canvas: the frame is still the composing editor afterwards and the
    # drawing still on it, or the editor asked and "Keep drawing" kept both.
    print("\nCOMPOSE — no link in the ⋯ menu leaves the post without asking")
    _LINKS = """() => { const s = document.getElementById('menuSheet') || document.getElementById('moreMenu');
        return [...s.querySelectorAll('a[href]')].filter(a => { if (!a.getClientRects().length || a.closest('[hidden]')) return false;
            const r = a.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
            return !!at && (at === a || a.contains(at)); })
          .map(a => ({ id: a.id, says: a.textContent.replace(/\\s+/g, ' ').trim().slice(0, 24) })); }"""
    for _ed, _mbtn, _cv in (("Pad", "menuBtn", "#canvas"), ("Flip", "moreBtn", "#pad")):
        _mc = b.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True)
        _mp = _mc.new_page()
        browsing.goto(_mp, BASE, "/feed")
        _mp.click("#padBtn")
        frame_booted(_mp, "pad")
        _mf = _cur(_mp)
        _mf.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        if _ed == "Flip":
            _mf.evaluate("() => { localStorage.removeItem('skribl_flip_autosave_v1'); document.getElementById('menuBtn').click(); }")
            _mp.wait_for_timeout(400)
            _mf.evaluate("() => document.getElementById('flipBtn').click()")
            frame_booted(_mp, "flip")
            _mf = _cur(_mp)
            _mf.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _mbx = _mp.frame_locator("#padFrame").locator(_cv).bounding_box()
        _mx, _my = _mbx["x"] + _mbx["width"] / 2, _mbx["y"] + _mbx["height"] / 2
        _mp.mouse.move(_mx - 60, _my); _mp.mouse.down()
        for _i in range(30):
            _mp.mouse.move(_mx - 60 + _i * 4, _my + math.sin(_i / 5) * 30); _mp.wait_for_timeout(15)
        _mp.mouse.up()
        _mp.wait_for_timeout(500)
        if _ed == "Pad":
            _mf.evaluate("() => { if (recording) document.getElementById('recordBtn').click(); }")
            _mp.wait_for_timeout(500)
        _home = _mf.evaluate("() => location.pathname + location.search")
        _ink0 = _mf.evaluate(INK, _cv)
        _mf.evaluate(f"() => document.getElementById('{_mbtn}').click()")
        _mp.wait_for_timeout(700)
        _links = _mf.evaluate(_LINKS)
        # THE TILES FILL THEIR ROW, three of them here (Library is not one):
        # the row was four fixed columns, which would leave the fourth empty.
        _tiles = _mf.evaluate("""() => { const s = document.getElementById('menuSheet') || document.getElementById('moreMenu');
            const row = s.querySelector('.menu-tiles').getBoundingClientRect(), list = s.querySelector('.menu-list').getBoundingClientRect();
            const t = [...s.querySelectorAll('.menu-tiles > .menu-tile')].map(e => e.getBoundingClientRect());
            return { n: t.length, widths: t.map(r => Math.round(r.width)), left: Math.round(t[0].left - list.left),
                     right: Math.round(list.right - t[t.length - 1].right), gaps: t.slice(1).map((r, i) => Math.round(r.left - t[i].right)),
                     tall: t.map(r => Math.round(r.height)) }; }""")
        check(f"{_ed}, composing: the menu's three tiles (New, Save, Export) share the row equally, edge to edge with the"
              " list under them, 8px apart, none under 44px",
              _tiles["n"] == 3 and max(_tiles["widths"]) - min(_tiles["widths"]) <= 1 and abs(_tiles["left"]) <= 1
              and abs(_tiles["right"]) <= 1 and _tiles["gaps"] == [8, 8] and min(_tiles["tall"]) >= 44, str(_tiles))
        _left, _asked = [], []
        for _l in _links:
            _mf = _cur(_mp)
            if not _mf.evaluate(f"() => {{ const m = document.getElementById('menuSheet') || document.getElementById('moreMenu'); return !!m && !m.hidden && m.getClientRects().length > 0; }}"):
                _mf.evaluate(f"() => document.getElementById('{_mbtn}').click()")
                _mp.wait_for_timeout(700)
            _mp.frame_locator("#padFrame").locator("#" + _l["id"]).click()
            _mp.wait_for_timeout(1500)
            _mf = _cur(_mp)
            _now = _mf.evaluate("() => location.pathname + location.search")
            if _now != _home:
                _left.append(f"{_l['says']} -> {_now}")
                break
            if _mf.evaluate("() => { const s = document.getElementById('leaveSheet'); return !!s && !s.hidden; }"):
                _asked.append(_l["says"])
                _mf.evaluate("() => document.getElementById('leaveCancel').click()")
                _mp.wait_for_timeout(500)
        _mf = _cur(_mp)
        _end = _mf.evaluate("() => location.pathname + location.search")
        _ink1 = _mf.evaluate(INK, _cv) if _end == _home else -1
        check(f"{_ed}, composing with a drawing on the canvas: every link in the ⋯ menu was followed, and the frame is"
              " still the composing editor with the drawing on it (a link that leaves asks first, and Keep drawing keeps it)",
              bool(_links) and not _left and _end == _home and _ink0 > 200 and _ink1 >= _ink0 * 0.9,
              f"links {[_l['says'] for _l in _links]}; left by {_left}; asked {_asked}; ink {_ink0} -> {_ink1}")
        _mc.close()
    # And on their own, the editors keep both doors: verify_gallery (the
    # menus' hrefs) and verify_posted (the Library tile) pin them there.
    _sf = b.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(_sf, BASE, "/flip")
    check("the standalone Flip has no × and still says Post",
          _sf.locator("#composeCloseBtn").count() == 0
          and _sf.evaluate("() => document.querySelector('#postBtn .btn-label').textContent.replace(/\\s+/g, ' ').trim()") == "Post to Skribl")      # (not to be seen until there is something to post: verify_start)
    _sf.close()

    _sp = b.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(_sp, BASE, "/skribl-pad")
    check("the standalone Pad has no × and still says Post",
          _sp.locator("#composeCloseBtn").count() == 0
          and _sp.evaluate("() => document.querySelector('#postBtn .btn-label').textContent.replace(/\\s+/g, ' ').trim()") == "Post to Skribl")      # (not to be seen until there is something to post: verify_start)
    _sp.close()

    # AN EDITOR PUT AWAY IN FULL SCREEN TAKES ITS FULL SCREEN WITH IT (the owner, Dec 10: "see
    # what happens if you go to full screen on draw and try to post from the full screen. it
    # seems like I remember that causing a problem"). Draw in full screen (lib/drawfull.js),
    # inside a host's composer, makes the host's frame its page's full screen; handed back
    # (Add to post) or put away (×), the frame was hidden and kept it, and the host's page
    # stood in a full-screen window with Esc its only way out (editor_compose.js leaveFull).
    # On a desk with a mouse, where the button is; every press a person's.
    print("\nCOMPOSE — Add and × in full screen take the full screen with them")
    FULL = """() => { const f = document.fullscreenElement || document.webkitFullscreenElement;
      return f ? (f.id || f.tagName) : null; }"""
    HOSTED = """() => ({ overlay: document.getElementById('padOverlay').hidden,
      attached: !document.getElementById('postBtn').disabled })"""
    _fserrs = []

    def _desk_feed():
        c = b.new_context(viewport={"width": 1366, "height": 760})
        p = c.new_page()
        p.on("pageerror", lambda e: _fserrs.append(str(e)))
        browsing.goto(p, BASE, "/feed")
        p.click("#padBtn")
        frame_booted(p, "pad")
        _cur(p).evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        return c, p

    def _go_full(p):
        """The editor's own Draw in full screen, pressed: what the host's page holds full screen."""
        p.frame_locator("#padFrame").locator("#drawFullBtn").click()
        p.wait_for_timeout(700)
        return p.evaluate(FULL)

    def _line_on(p, sel):
        bx = p.frame_locator("#padFrame").locator(sel).bounding_box()
        cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
        p.mouse.move(cx - 60, cy)
        p.mouse.down()
        for i in range(30):
            p.mouse.move(cx - 60 + i * 4, cy + math.sin(i / 5) * 20)
            p.wait_for_timeout(15)
        p.mouse.up()
        p.wait_for_timeout(400)

    def _add(p):
        fr = p.frame_locator("#padFrame")
        done = fr.get_by_role("button", name=re.compile(r"^\s*Done\s*$"))
        if done.count() and done.first.is_visible():
            done.first.click()
            p.wait_for_timeout(700)
        fr.locator("#postBtn").click()
        p.wait_for_timeout(700)
        fr.locator("#postSubmitBtn").click()
        p.wait_for_timeout(1500)

    # Each editor's case runs to its end or says where it stopped, as a red row: with the full
    # screen left behind, the host's page takes no press at all ("<html> intercepts pointer
    # events"), so the step after a failure cannot go on.
    try:
        _dc, _dp = _desk_feed()
        _was = _go_full(_dp)
        _line_on(_dp, "#canvas")
        _add(_dp)
        _now, _host = _dp.evaluate(FULL), _dp.evaluate(HOSTED)
        try:   # the host's page takes a press again: its own Skribl button, as a person presses it
            _dp.click("#padBtn", timeout=4000)
            _press = True
        except Exception:  # noqa: BLE001 -- held by a full screen nobody can see
            _press = False
        check("the Pad in a host's composer, in full screen: Add to post hands the drawing back and leaves full"
              " screen with the editor (the host's page no longer full screen, its overlay away, the drawing"
              " attached), and the host's page takes a press again",
              _was == "padFrame" and _now is None and _host["overlay"] is True and _host["attached"] is True
              and _press, f"full screen {_was} -> {_now}; host {_host}; pressed again {_press}")
        _dp.wait_for_timeout(1500)
        _was2 = _go_full(_dp)
        _dp.frame_locator("#padFrame").locator("#composeCloseBtn").click()
        _dp.wait_for_timeout(1200)
        _now2, _host2 = _dp.evaluate(FULL), _dp.evaluate(HOSTED)
        check("...and put away with its × in full screen, it leaves full screen with the editor too, the drawing"
              " still attached",
              _was2 == "padFrame" and _now2 is None and _host2["overlay"] is True and _host2["attached"] is True,
              f"full screen {_was2} -> {_now2}; host {_host2}")
        _dc.close()
    except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
        check("the Pad in a host's composer, in full screen: Add to post, then its ×, could go on to the end",
              False, str(exc).splitlines()[0][:200])

    try:
        _dc, _dp = _desk_feed()
        _df = _cur(_dp)
        _df.evaluate("() => { localStorage.removeItem('skribl_flip_autosave_v1'); document.getElementById('menuBtn').click(); }")
        _dp.wait_for_timeout(400)
        _df.evaluate("() => document.getElementById('flipBtn').click()")
        frame_booted(_dp, "flip")
        _cur(_dp).evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
        _was3 = _go_full(_dp)
        _line_on(_dp, "#pad")
        _add(_dp)
        _now3, _host3 = _dp.evaluate(FULL), _dp.evaluate(HOSTED)
        check("Flip in a host's composer, in full screen: Add to post leaves full screen with the editor, the"
              " animation attached; no page errors on the way, Pad or Flip",
              _was3 == "padFrame" and _now3 is None and _host3["overlay"] is True and _host3["attached"] is True
              and not _fserrs, f"full screen {_was3} -> {_now3}; host {_host3}; errors {_fserrs[:3]}")
        _dc.close()
    except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
        check("Flip in a host's composer, in full screen: Add to post could go on to the end",
              False, str(exc).splitlines()[0][:200])

    # ...AND A DRAFT OR A FILE OPENED IN THE PAD STILL SAYS SO (the owner's
    # pick was quiet inside a post only): the Pad's own load, as Your drafts
    # opens one, says "Draft loaded"; the host's way in says nothing.
    try:
        _qp = b.new_page()
        _qp.goto(BASE + "/skribl-pad")
        _qp.wait_for_function("() => typeof loadSkribl === 'function' && typeof serializeSkribl === 'function'", timeout=20000)
        _said = _qp.evaluate("""() => { const out = [], was = window.showToast;
            window.showToast = function (m) { out.push(String(m)); return was.apply(this, arguments); };
            const d = serializeSkribl(); loadSkribl(d); const first = out.slice(); loadSkribl(d, false);
            return { own: first, host: out.slice(first.length) }; }""")
        check("a draft opened in the Pad still says \"Draft loaded\"; the host's way in (said false) says nothing",
              "Draft loaded" in _said["own"] and "Draft loaded" not in _said["host"], json.dumps(_said))
        _qp.close()
    except Exception as exc:  # noqa: BLE001 -- a red row, never a stop
        check("a draft opened in the Pad still says \"Draft loaded\"", False, str(exc).splitlines()[0][:200])

    b.close()

passed = sum(1 for ok, _ in results if ok)
bad = [name for ok, name in results if not ok]
print("\n" + "=" * 62)
print(f"{passed}/{len(results)} passed" + ("" if not bad else "\nFAILURES:\n  - " + "\n  - ".join(bad)))
sys.exit(1 if bad else 0)
