"""Does the player carry the editor? Written BEFORE the split, to fail.

`app.js` serves the editor AND the public player. Measured with Chrome's
coverage profiler, the player executes about 31% of it: ~94.5 KB used, ~202.4 KB
that never runs. Everyone who opens a shared link downloads the recorder, the
GIF and MP4 encoders, autosave and the drawer wiring in order to run none of it.

This suite is the acceptance test for splitting that apart, and it has two
halves that must move in opposite directions:

  HALF A — PLAYBACK STILL WORKS. Passes NOW and must never stop passing. If the
  split breaks rendering, this is what says so. It is deliberately the first
  half: a player that is small and blank is a worse player.

  HALF B — THE EDITOR IS NOT THERE. Fails NOW, by design, and passes when the
  split lands. Every assertion names something measured on the unsplit tree.

A note on how the payload is produced. The first version of this built a payload
by hand and posted it to the API, and the player rendered nothing — 0 ink on an
unsized 300x150 canvas. That looked exactly like a broken player and was a
malformed fixture. It now records a real drawing in Pad and follows the share
link the app itself produced, which is also the path a real viewer takes.
"""
import math
import pathlib
import re
import struct
import sys
import wave

from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
from assertions import make_check
from playerready import await_player, await_player_error
import browsing
import os

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
WAV = "/tmp/player_isolation.wav"

# THE FIXTURE HAS AUDIO ON PURPOSE, and it is load-bearing for the split.
#
# The first version of this authored a SILENT drawing. Chrome's coverage
# profiler then reported every loop-building function in app.js as unused —
# buildLoopAudioBuffer, buildLoopChannels, the lot — because nothing had asked
# them to run. Reading that profile as "editor-only, safe to move" would have
# shipped a player that cannot play music, and this suite would have called it
# green, because its own fixture was silent too. A measurement taken through a
# fixture that never exercises a path proves nothing about that path.
#
# So the fixture now carries a real trimmed loop, and playback is asserted with
# an analyser tap on the audio graph — real signal, not the existence of a node.
# The tap is the same one verify_audio.py uses, deliberately: a second way of
# measuring audio is a second thing to drift.
with wave.open(WAV, "wb") as _w:
    _w.setnchannels(2)
    _w.setsampwidth(2)
    _w.setframerate(44100)
    _buf = bytearray()
    for _i in range(6 * 44100):
        _v = int(18000 * math.sin(2 * math.pi * 220 * _i / 44100))
        _buf += struct.pack("<hh", _v, _v)
    _w.writeframes(bytes(_buf))

TAP = """
window.__tapMax = 0;
(function () {
  const Orig = window.AudioContext || window.webkitAudioContext;
  function Tapped() {
    const ctx = new Orig();
    window.__ctx = ctx;
    const an = ctx.createAnalyser(); an.fftSize = 2048; an.connect(ctx.destination);
    window.__an = an;
    const orig = ctx.createBufferSource.bind(ctx);
    ctx.createBufferSource = function () {
      const n = orig();
      const oc = n.connect.bind(n);
      n.connect = function (d) { try { oc(an); } catch (e) {} return oc(d); };
      return n;
    };
    return ctx;
  }
  Tapped.prototype = Orig.prototype;
  window.AudioContext = Tapped; window.webkitAudioContext = Tapped;
})();
"""

PEAK = """() => {
  if (!window.__an) return -1;
  const buf = new Uint8Array(window.__an.frequencyBinCount);
  window.__an.getByteTimeDomainData(buf);
  let peak = 0;
  for (const v of buf) peak = Math.max(peak, Math.abs(v - 128));
  return peak;
}"""

results = []


check = make_check(results)


# Editor-only globals. Every one of these was CONFIRMED PRESENT on a real player
# page before this suite was written — a list of plausible names would prove
# nothing, since an absent-but-never-there symbol passes for free.
# MEASURED, so the next person does not have to redo the analysis to decide.
#
# All five of these are unreachable from the player's entry point -- the same
# reachability walk verify_seam.py runs puts every one of them in the
# editor-only set, and none of their app.js call sites is player-reachable
# either. The player downloads roughly 5.7 KB of source it can never execute.
# Where each is actually called:
#
#   pressureSize      editor_draw.js, twice, and nothing else. Its neighbour
#                     comment in that file claimed it stays in app.js because
#                     replayTimelineToCanvas hands drawLine/drawDot to the
#                     player -- true of those two, never of this one. Corrected
#                     there, and MOVED there by the eighth carve (Wrap step 3,
#                     for the link page's opening): gone from the player.
#   setTool           editor_draw, editor_shapes, editor_tune, lib/eyedropper,
#                     lib/toolshelf
#   saveDraft         editor_menu, editor_post
#   addRecent         lib/recentcolors
#   attachSegSlider   editor_export, editor_music, editor_shapes, editor_tools
#
# saveDraft and pressureSize have since moved, each when a feature on the link
# page needed the room (the sixth and eighth carves), each to the home named
# below; the rest stay, for the reasons below.
#
# NOT MOVED, AND THAT IS A DECISION. Every call site is inside a function --
# there is not one load-time caller, which was the thing that could have made
# the move unsafe -- so the obstacle is not correctness, it is judgement about
# where each belongs. saveDraft has an obvious home in editor_draft.js and
# pressureSize in editor_draw.js; setTool and addRecent have a defensible one;
# attachSegSlider has none, and editor_tools.js is an IIFE, so a function
# declared there would stop being the global its four callers read. A new
# editor_shared.js would take all five and would be a file whose contents are
# "things that had nowhere better to go".
#
# What the target is FOR is evidence that the player needs no separate entry
# point (see verify_jsstrip's note). Five editor-only globals on a 154 KB
# player is a 2.5% saving against a refactor of tool selection, stylus
# pressure and autosave -- core editor paths, for bytes. This tree's own
# stopping condition asks for "a specific duplicated or obsolete concept with
# concrete maintenance cost"; these are correctly-written editor code that
# happens to share a file with the player, which is a different thing. The
# measurement is here so the move can be chosen on its merits rather than
# started because a number reads 5.
EDITOR_GLOBALS = [
    "setTool",           # tool selection — the player has no tools
    "pressureSize",      # stylus capture
    "saveDraft",         # autosave
    "addRecent",         # recent colours
    "attachSegSlider",   # segmented-control wiring
    "openHelpDrawer",    # help drawer
]

# Editor-only DOM. All of these were CONFIRMED IN the player's document and
# simply not painted, so the player ships the authoring shell's markup too —
# this is not only a JavaScript problem. `exportPng` belongs here rather than in
# the globals list above: it is an element id, and the browser publishes ids as
# window properties, so `typeof window.exportPng !== 'undefined'` was true
# because of the MARKUP, not because a function of that name exists. Asserting
# it as a global would have quietly turned into a DOM assertion.
EDITOR_DOM = ["recordBtn", "helpDrawer", "exportSheet", "musicInput",
              "photoInput", "undoBtn", "postBtn", "exportPng"]


# The player fits the drawing into the COLUMN, not the viewport. playerFitScale()
# used `window.innerWidth - 40`, and .app has a max-width: on a 1023px viewport
# the column is 718px, the scale hit its 1:1 cap, the wrap was set to the
# authored 816px, and `overflow: hidden` cropped ~100px off the right of every
# shared link. It reached a user as "the image is off the edge" and was first
# misattributed to a different bug entirely, because the crop only appears when
# the viewport is WIDER than the column — which no fixture used.
FIT_GEOMETRY = """() => {
  const w = document.querySelector('.canvas-wrap'), c = document.getElementById('canvas');
  if (!w || !c) return null;
  const wr = w.getBoundingClientRect(), cr = c.getBoundingClientRect();
  return { wrapW: Math.round(wr.width), canvasW: Math.round(cr.width),
           wrapH: Math.round(wr.height), canvasH: Math.round(cr.height),
           scrolls: document.documentElement.scrollHeight > window.innerHeight + 2 };
}"""


# The drawing at its own size on both sides. The editor's canvas grows past it
# on a big window (app.js drawingPixels, the owner's B) and the player's never
# does, so the editor is read through the copy every file is made from.
INK = """() => {
  const c0 = document.getElementById('canvas');
  if (!c0) return null;
  const c = (typeof drawingPixels === 'function' && !document.body.classList.contains('player-mode'))
    ? drawingPixels() : c0;
  const r = c0.getBoundingClientRect();
  let ink = 0;
  const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
  for (let i = 3; i < d.length; i += 4) if (d[i] > 0) ink++;
  return {bitmap: [c.width, c.height],
          rect: [Math.round(r.width), Math.round(r.height)], ink};
}"""


def scribble(pg, box, n=120):
    """Draw over roughly three seconds of WALL CLOCK, deliberately.

    Strokes carry timestamps, so a drawing made as fast as the mouse can move
    replays in under a second. The first version of this waited 30ms every
    twentieth point — about 180ms of recorded time — and the replay was over
    before anything could be sampled: the progress bar read 100% on the first
    poll and the audio source had started and finished between the click and the
    measurement. The fixture has to last long enough to be observed mid-flight.
    """
    # WHITE INK, SET ON PURPOSE. The nib-on-ink probe below scores ink by its
    # darkest channel (white-ish ink reads high on the dark ground). It used to
    # get white for free as the Pad's starting pen; a fresh editor now starts on
    # Skribl purple (#7c5cff, darkest channel 92), which that probe cannot tell
    # from the ground. The fixture says what it needs rather than inheriting it.
    pg.evaluate("() => { if (typeof setPenColor === 'function') setPenColor('#ffffff'); }")
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx, cy)
    pg.mouse.down()
    for i in range(n):
        a = (i / n) * math.pi * 4
        r = 20 + (i / n) * 120
        pg.mouse.move(cx + math.cos(a) * r, cy + math.sin(a) * r * 0.7)
        if i % 5 == 0:
            pg.wait_for_timeout(120)
    pg.mouse.up()


with sync_playwright() as sp:
    # Same flags verify_audio.py uses. Headless Chromium blocks autoplay by
    # default, so without this the analyser reads 0 and the failure looks like a
    # broken player rather than a browser policy.
    b = sp.chromium.launch(args=["--autoplay-policy=no-user-gesture-required",
                                 "--use-fake-device-for-media-stream"])

    # ---- author a real Skribl in Pad and take the share link it gives back ----
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    ed_errs = []
    pg.on("pageerror", lambda e: ed_errs.append(str(e)))
    browsing.goto(pg, BASE, "/skribl-pad")
    pg.evaluate("() => localStorage.clear()")
    # DRAWN WHERE THE CANVAS HAS NOT GROWN. At 1280x900 the editor shows the
    # drawing a little past 1:1 and makes its bitmap that size (the owner's B);
    # the ink below counts every pixel any ink touches, and a canvas shrunk to
    # the drawing's own size spreads each edge over more of them (16% more,
    # measured), so the two counts would be of two different pictures. 700 tall
    # leaves the canvas under 1:1, as the player's is; the shape was picked at
    # 900 on the first load, and stays.
    pg.set_viewport_size({"width": 1280, "height": 700})
    pg.wait_for_timeout(500)
    scribble(pg, pg.locator("#canvas").bounding_box())
    pg.wait_for_timeout(700)
    pg.click("#recordBtn")          # stop the take
    pg.wait_for_timeout(400)
    editor = pg.evaluate(INK)
    pg.set_viewport_size({"width": 1280, "height": 900})
    pg.wait_for_timeout(300)

    # Attach a real, TRIMMED loop. Trimming matters: an untrimmed upload can be
    # stored and replayed without ever building a loop buffer, which would leave
    # buildLoopChannels unexercised and put us back where we started.
    pg.set_input_files("#musicInput", WAV)
    pg.wait_for_timeout(4000)
    pg.evaluate("() => { trimStart = 1.0; trimEnd = 4.0; loopCrossfadeMs = 120; "
                "if (typeof updateTrimUI === 'function') updateTrimUI(); }")
    pg.wait_for_timeout(1200)
    has_audio = pg.evaluate("() => { const has = (typeof audioEl !== 'undefined' && audioEl && audioEl.src) || (typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer); return !!has; }")
    loop_len = pg.evaluate("() => (typeof trimEnd === 'number' && "
                           "typeof trimStart === 'number') ? +(trimEnd - trimStart).toFixed(2) : null")

    pg.click("#postBtn")
    pg.wait_for_timeout(1200)
    pg.click("#postSubmitBtn")
    pg.wait_for_timeout(8000)
    # THE RECORD, not the DOM: the drawer whose row used to carry the URL
    # left the editor in v304 (Your Skribls is the profile page), so the
    # link is read from what the product keeps, lib/posted.js's entry --
    # which is where a person finds it again too.
    link = pg.evaluate("""() => {
        const kept = (window.SkriblPosted && window.SkriblPosted.list) ? window.SkriblPosted.list() : [];
        const rec = kept.map(e => e && e.url).find(u => typeof u === 'string' && u.includes('/s/'));
        if (rec) return rec;
        const v = [...document.querySelectorAll('*')]
          .map(e => e.value || e.href || '')
          .find(v => typeof v === 'string' && v.includes('/s/'));
        return v || null; }""")
    pg.close()

    # A missing link means the FIXTURE failed, not the player. Say which, or the
    # next reader spends the session debugging a player that was never reached.
    if not link:
        check("posting produced a share link (fixture)", False,
              f"no /s/ URL in the post sheet; editor errors: {ed_errs[:2]}")
        print("\n" + "=" * 62 + "\n0/1 passed")
        sys.exit(1)
    if link.startswith("/"):            # the record keeps the server's path; the browser needs the origin
        link = BASE + link
    print(f"authored {link}")
    print(f"editor rendered {editor['ink']} inked pixels at {editor['bitmap']}, "
          f"audio attached: {has_audio}, loop {loop_len}s\n")

    # ---- load it the way a viewer does -------------------------------------
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    pg.add_init_script(TAP)      # must be in place before any page script runs
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    # Every warning and error the console gets while the post loads. The
    # player runs the editor's app.js, and for a long while every public view
    # logged "missing element for binding" for three editor-only controls the
    # player never had (the colour and background pickers, the draft-file
    # input): noise a viewer's devtools showed on every play.
    console_msgs = []
    pg.on("console", lambda m: console_msgs.append(f"{m.type}: {m.text}") if m.type in ("warning", "error") else None)
    js_bytes = {}

    html_bytes = {}

    # CSS was not collected here until now, and that omission is the same
    # mistake this file already records making with HTML — see the note above
    # the HTML ratchet. A measurement that sees part of the payload rewards
    # moving weight into the part it cannot see, and in this case it did not
    # even need moving: styles.css simply grew, from 119,844 to 123,283 bytes
    # across v194-v198, while every ratchet in this suite stayed green.
    css_bytes = {}

    # WIRE SIZE IS NOT WHAT THESE RATCHETS ARE WRITTEN AGAINST, and reading
    # content-length made every one of them inert.
    #
    # security.py gzips compressible responses when the request accepts it, and
    # Chromium always does. content-length on such a response is the COMPRESSED
    # length, so this collector was reporting app.js at 65,230 bytes against a
    # ratchet of 232,000 — roughly 160,000 bytes of headroom in a mechanism whose
    # whole purpose is to have none. Every number the ratchets were set from
    # (329,159 -> 231,106, HTML 56,716 -> 7,989, the 153,600 target) is a SOURCE
    # size, and the extraction work they measure removes source bytes, not
    # compressed ones. The measurement has to be on the same basis as the
    # constant or the comparison is meaningless.
    #
    # r.body() returns the decoded body, so this measures what the browser
    # actually parses. Wire size is reported alongside, because it is the number
    # "what a visitor downloads" should quote, and the two are not the same fact.
    wire_bytes = {}

    def _record(r):
        u = r.url.split("?")[0]
        try:
            n = len(r.body())
        except Exception:
            return
        try:
            wire_bytes[u.split("/")[-1]] = int(r.headers.get("content-length") or 0)
        except (TypeError, ValueError):
            pass
        if u.endswith(".js"):
            js_bytes[u.split("/")[-1]] = n
        elif u.endswith(".css"):
            css_bytes[u.split("/")[-1]] = n
        elif "/s/" in u and "text/html" in (r.headers.get("content-type") or ""):
            html_bytes[u.split("/")[-1]] = n

    pg.on("response", _record)
    pg.goto(link, wait_until="load")
    pg.wait_for_timeout(3500)
    player = pg.evaluate(INK)

    print("FIT — the drawing is not cropped by the column it sits in")
    # 1280 above is already wider than .app's max-width, which is the case that
    # used to crop. Check a second, much wider viewport too: the failure grows
    # with the gap between viewport and column, so a narrow fixture hides it.
    for _vw in (1280, 1600):
        pg.set_viewport_size({"width": _vw, "height": 900})
        pg.wait_for_timeout(400)
        _g = pg.evaluate(FIT_GEOMETRY)
        check(f"at {_vw}px the canvas fits inside its wrapper",
              _g and _g["canvasW"] <= _g["wrapW"] and _g["canvasH"] <= _g["wrapH"],
              f"canvas {_g and (_g['canvasW'], _g['canvasH'])} in wrap "
              f"{_g and (_g['wrapW'], _g['wrapH'])} — overflow:hidden means the "
              "difference is drawing the viewer never sees")
        check(f"and the page does not scroll at {_vw}px",
              _g and not _g["scrolls"],
              "the fit reserves vertical space for the shell; a scrollbar means "
              "it reserved too little")
    pg.set_viewport_size({"width": 1280, "height": 900})
    pg.wait_for_timeout(300)

    # ================= HALF A — playback still works ========================
    print("HALF A — playback (must keep passing through the split)")

    check("the player is in player mode",
          "player-mode" in pg.evaluate("() => document.body.className"))

    # The editors' header lost its card at rest (lib/headerglass.js); the
    # player's keeps it, scoped out by body.player-mode.
    _hd = pg.evaluate("""() => { const c = getComputedStyle(document.querySelector('.header'));
        return { bg: c.backgroundColor, shadow: c.boxShadow }; }""")
    check("the player's header keeps its card (the editors' header has none at rest)",
          _hd["bg"] not in ("rgba(0, 0, 0, 0)", "transparent") and _hd["shadow"] != "none", str(_hd))

    check("the player loads a post with nothing in the console: no warnings, no errors",
          not console_msgs, "; ".join(console_msgs[:4]))

    check("the player renders the drawing at its authored size",
          player is not None and player["bitmap"] == editor["bitmap"],
          f"player {player and player['bitmap']} vs editor {editor['bitmap']}")

    # Ink, not existence. A canvas that is present and blank passes any
    # "is there a canvas" check, which is the failure this must not miss.
    check("the player actually paints ink, not just a canvas",
          player is not None and player["ink"] > 500,
          f"{player and player['ink']} inked pixels")

    # The two surfaces replay the same strokes through the same code, so the
    # counts should agree closely. A tolerance rather than equality because
    # antialiasing at a different display scale moves the edge pixels.
    if player and editor["ink"]:
        drift = abs(player["ink"] - editor["ink"]) / editor["ink"]
        check("the player's drawing matches what the editor drew",
              drift <= 0.02,
              f"player {player['ink']} vs editor {editor['ink']} "
              f"({drift * 100:.2f}% apart)")

    # The fixture is only worth having if it really carried audio. Asserted
    # rather than assumed: a silent fixture is what made the coverage profile
    # lie, and it would fail silently again.
    check("the fixture actually carried a trimmed loop (not a silent drawing)",
          has_audio and loop_len == 3.0,
          f"audio attached: {has_audio}, loop length: {loop_len}s")

    check("the player knows the post has audio",
          pg.evaluate("() => { const has = (typeof audioEl !== 'undefined' && audioEl && audioEl.src) || (typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer); return !!has; }"),
          "the loop did not survive the round trip to the player")

    # #playerPlayBtn, NOT #playBtn. The editor's play button is present in the
    # player's document but never painted, so clicking it times out and the
    # analyser then reads 0 — which looks exactly like a player that cannot play
    # audio. The player's own transport is in _skribl_player_controls.html.
    check("the player's own transport control is painted",
          pg.evaluate("() => { const b = document.getElementById('playerPlayBtn');"
                      " return !!b && b.offsetParent !== null; }"),
          "#playerPlayBtn is what a visitor actually clicks")
    # Sample DURING the replay, from the moment it starts. The window is finite:
    # once playback ends the source is gone and the analyser reads silence again,
    # which is indistinguishable from never having played.
    pg.click("#playerPlayBtn")
    peak = 0
    for _ in range(20):
        pg.wait_for_timeout(150)
        peak = max(peak, pg.evaluate(PEAK))
        if peak > 4:
            break
    check("the player produces audible signal, not just an audio graph",
          peak > 4,
          f"analyser peak {peak} (0 = silence; the graph can exist and play nothing)")

    check("no page errors on the player", not errs, str(errs[:3]))

    # ================= HALF B — isolation ratchets ==========================
    # These three began as flat acceptance assertions and FAILED, which is how
    # the split was scoped: 7/7 editor globals reachable, 8/8 authoring controls
    # in the document, 329,159 bytes downloaded. The first cut (editor_export.js
    # and editor_post.js out of app.js) removed 56,727 of those bytes.
    #
    # They are RATCHETS now, not targets. Each asserts that the measurement does
    # not grow past where it currently stands, and each states the target it is
    # still short of. That keeps the win from silently eroding while the rest of
    # the split is done — but a green run here does NOT mean the player is
    # extracted. It means the player is not getting worse. The definition of
    # done is in START-HERE; when a cut lands, tighten the number beside it.
    print("\nMISSING — a Skribl that is not there says so, and offers no dead retry")
    # v287 audit SK-BUG-005: /s/<unknown> answered 200 with "This Skribl
    # couldn't be found. Try again" — a status that told crawlers the page had
    # content, and a button that could not succeed (a reload cannot make a
    # missing Skribl appear). The status is asserted on the wire; the panel and
    # the button on the rendered page; and the retry's OTHER case — a network
    # failure, where a reload is exactly right — is driven by aborting the fetch
    # on a real post, so the button's absence here is not its absence everywhere.
    import urllib.request as _ur, urllib.error as _ue
    try:
        with _ur.urlopen(BASE + "/s/not-a-real-id", timeout=15) as _r:
            _st, _body = _r.status, _r.read().decode()
    except _ue.HTTPError as _e:
        _st, _body = _e.code, _e.read().decode()
    check("GET /s/<unknown> answers 404", _st == 404, f"status {_st}")
    check("...and still renders the player shell, so the page can say so itself",
          'id="playerError"' in _body and 'id="playerShell"' in _body)
    # FRAME: what is PAINTED halfway between the top of the page and the panel.
    # The canvas's frame used to stay up above the words, empty, in the
    # canvas's dark ground -- a black box that never loaded, 718 x 539 here,
    # in both themes (found mocking Blooby on this page). Asked of the paint,
    # not of the frame's box: a rect says where it would be, not that it shows.
    VIS = """() => { const vis = el => !!el && !el.hidden && el.offsetParent !== null;
      const p = document.getElementById('playerError'), top = p ? p.getBoundingClientRect().top : 0;
      const at = document.elementFromPoint(innerWidth / 2, Math.max(1, top / 2));
      return { panel: vis(p),
               retry: vis(document.getElementById('playerRetryBtn')),
               msg: (document.getElementById('playerErrorMsg') || {}).textContent || '',
               frame: !!at && !!at.closest('.canvas-wrap') }; }"""
    _mp = b.new_page(viewport={"width": 1280, "height": 900})
    _mp.goto(BASE + "/s/not-a-real-id", wait_until="load")
    # THE PANEL, NOT A COUNT OF MILLISECONDS. This was wait_for_timeout(1200),
    # which is a guess about how long the 404 takes to come back; against a
    # deliberately slow /api/skribls/<id> it sampled an empty panel and read it
    # as the page failing to say anything. await_player is the WRONG wait here
    # -- this page never reaches initPlayer's end -- so the error path gets its
    # own latch. Same defect, different surface, different signal.
    await_player_error(_mp, what="/s/not-a-real-id")
    _m = _mp.evaluate(VIS)
    check("the page says the Skribl could not be found", _m["panel"] and "found" in _m["msg"], str(_m))
    check("...and offers no Try again for it", _m["retry"] is False,
          "a reload cannot make a missing Skribl appear; the button is a promise it cannot keep")
    check("...with no empty canvas frame above the words", _m["panel"] and _m["frame"] is False, str(_m))
    _mp.close()
    _np = b.new_page(viewport={"width": 1280, "height": 900})
    _np.route("**/api/skribls/**", lambda route: route.abort())
    _np.goto(link, wait_until="load")          # the /s/ URL the post sheet handed back above
    _np.wait_for_timeout(1200)
    _n = _np.evaluate(VIS)
    check("a network failure on a real post keeps Try again", _n["panel"] and _n["retry"] is True, str(_n))
    check("...and no empty canvas frame above it either", _n["panel"] and _n["frame"] is False, str(_n))
    _np.close()

    print("\nHALF B — isolation ratchets (green ≠ done; see the targets)")

    # Tightened after each cut. Loosening one of these needs a reason written
    # beside it, or the ratchet is just a number that follows the code down.
    #   329,159 / 7 globals  unsplit
    #   272,432 / 6          editor_export.js + editor_post.js
    #   261,707 / 5          editor_menu.js
    #   262,944 / 5          clampTrim split out of updateTrimUI
    #   263,451 / 5          resetMediaForLoad teardown split
    #   257,592 / 5          tab panels out; media_validation.js off the player
    #   243,428 / 5          music drawer WIRING out (editor_music.js)
    #   231,106 / 5          photo drawer wiring + eraser cursor (editor_photo.js)
    #   HTML: 56,716 -> 7,989 across the same run
    #
    # LOOSENED ONCE, DELIBERATELY: 263,000 -> 264,000. The player-mode guards in
    # loadSkribl and resetMediaForLoad are PREP for the music drawer cut.
    #
    # The first version of this note claimed they unlock "roughly 34 KB". That
    # was the size of the whole region, asserted before measuring, and it is
    # wrong. Measured: the region is 34,947 bytes, of which ~14.9 KB is
    # functions the player calls (drawWaveform, showToast, clampTrim and the
    # rest) that CANNOT move, ~6 KB is functions with no reference outside the
    # region, and ~14 KB is top-level wiring. The realistic cut is well under
    # half the region.
    #
    # THE DEBT, restated against the real number: when the drawer moves, this
    # must come back below 262,000 — the guards cost ~1.7 KB and the cut has to
    # return more than that to have been worth making. If a future session finds
    # this line at 264,000 with no drawer cut behind it, the prep was never
    # cashed in.
    # THE BYTES TARGET IS NOT REACHABLE BY EXTRACTION. Measured, not estimated
    # (harness/tools/refgraph.js, AST over app.js):
    #
    #   player downloads now                        231,106 B  (4 files)
    #   target                                      153,600 B
    #   gap                                          77,506 B
    #   ALL editor-only functions in app.js          71,633 B
    #   -> move every one, land at                  159,473 B   still 5,873 over
    #
    # And that best case assumes the ~34 KB pinned by top-level wiring is
    # unpinned first, which is the call-site restructuring, not a file move.
    # What is left over is not functions at all: roughly 88 KB of app.js is
    # top-level wiring and comments, outside every function body. Reaching
    # 153,600 means app.js stops being the player's file — a separate player
    # entry point. See docs/REFACTOR-v132.md.
    #
    # 153,600 is KEPT here deliberately, as the honest distance to a player that
    # loads only what it runs. It is not a number the next cut can hit, and a
    # session that treats it as one will repeat v132. Move it only alongside the
    # entry-point work, or when a reason is written beside it.
    #
    # GLOBALS_TARGET has the same shape: of the five remaining, four
    # (setTool, pressureSize, addRecent, attachSegSlider) are named by top-level
    # statements, so 5 -> 0 is that same restructuring in miniature, not a cut.
    # UNGUARDED EDITOR DOM. Two production outages came from this one shape:
    # app.js dereferencing an element the v190 cut removed from the player.
    #   loadSkribl:  getElementById('photoDetail').hidden = false  -> threw on
    #     every shared link with a photo, aborting the restore mid-way, which
    #     reached users as a Flip post that would not play, a Pad drawing
    #     hanging off the canvas edge, and a misplaced replay nib.
    #   startDraw:   getElementById('drawPanel').hidden -> threw on a TAP, so
    #     the link loaded fine and broke only when touched.
    # Both were found by a user, not here. The suites drove the player with
    # drawings and with music, so neither fixture entered the branch that broke.
    #
    # This asserts on the SHAPE, not on the two instances: any
    # `getElementById('x').` where x is absent from the player template and its
    # partials. That covers the ones nobody has hit yet, which is the point —
    # a reachability argument is what failed twice, and this needs none.
    # Remaining nine are pending-card and drawer-label writes on paths the
    # player is not believed to reach; "not believed to reach" is exactly the
    # claim that was wrong before, so they are counted, not excused.
    DOM_DEREF_RATCHET, DOM_DEREF_TARGET = 9, 0
    # LOWERED to the three left (setTool, addRecent, attachSegSlider) when
    # pressureSize left for editor_draw.js (the eighth carve, Wrap step 3);
    # saveDraft and openHelpDrawer had already gone. The ratchet follows.
    GLOBALS_RATCHET, GLOBALS_TARGET = 3, 0

    ROOT = pathlib.Path(__file__).resolve().parent.parent
    _player_tpl = (ROOT / "skribl" / "templates" / "skribl" /
                   "skribl_player.html").read_text(encoding="utf-8")
    _app_src = (ROOT / "skribl" / "static" / "app.js").read_text(encoding="utf-8")
    _player_ids = set(re.findall(r'id="([^"]+)"', _player_tpl))
    for _inc in re.findall(r"""include\s+['"]([^'"]+)['"]""", _player_tpl):
        _p = ROOT / "skribl" / "templates" / _inc
        if _p.is_file():
            _player_ids |= set(re.findall(r'id="([^"]+)"', _p.read_text(encoding="utf-8")))
    _deref = sorted({m.group(1) for m in re.finditer(
        r"""document\.getElementById\(\s*['"]([A-Za-z0-9_-]+)['"]\s*\)\s*\.""",
        _app_src)} - _player_ids)
    check(f"app.js dereferences at most {DOM_DEREF_RATCHET} elements the player "
          f"does not have (target {DOM_DEREF_TARGET})",
          len(_deref) <= DOM_DEREF_RATCHET,
          f"{len(_deref)}: {', '.join(_deref)} — each is a TypeError waiting for "
          "the first viewer whose skribl reaches that line")


    DOM_RATCHET, DOM_TARGET = 0, 0          # reached: the shell is out of the player
    # WHAT THIS NUMBER IS, because this project has had three byte figures in
    # play at once and an unlabelled one is a future ambiguity: len(r.body())
    # over the .js responses the player actually fetches, AFTER
    # skribl/jsstrip.py removes comments at serve time, BEFORE gzip. Not source
    # bytes and not wire bytes. Source cost is larger; the gzip figure is
    # smaller and is only ever quoted as "downloaded".
    #
    # Two consequences worth stating, because both have been got wrong here:
    # reading content-length measures the GZIPPED length and hides growth
    # entirely, and comments in these files are FREE on this ratchet -- naming
    # a pattern in place costs nothing a viewer downloads.
    #
    # THE RATCHET SITS BELOW THE TARGET, and the inversion is the point. 153,800
    # is what this file has been aiming AT since it was written; the player is
    # under it. The target stays as the record of what was aimed for, and the
    # ratchet moves to just above what was achieved, because a ratchet five
    # kilobytes above the measurement stops asking anything of the next change.
    #
    # THE RULES THIS LEDGER ESTABLISHED, which are what survives of it. The
    # per-raise arithmetic is in git; these are the parts that govern:
    #
    #   CARVE FIRST when the target is furniture the player has no use for.
    #   Building a feature in the shared file and carving afterwards has cost a
    #   ratchet raise and a second pass every time -- the shape tool (3,191 B
    #   raised, then 2,337 B carved back) against selection, built the other way
    #   round, at 195 B.
    #
    #   SPEND AGAINST A RAISE BEFORE ASKING FOR IT. Delete the code a new module
    #   replaces rather than keeping both; carry no inline fallback for a lib
    #   whose absence has a defined, weaker behaviour. Raises here have come
    #   down by a third to a half that way before the number moved.
    #
    #   PIN JUST ABOVE THE MEASUREMENT, plus the 540 B allowance the ceiling has
    #   always carried, so the next addition argues for itself.
    #
    #   A RAISE ADMITTING A CONTROL THE SURFACE WAS MISSING moves the ratchet
    #   and NOT the target. The two numbers disagreeing is the honest record.
    #
    #   BUILDING WITHOUT RUNNING DESTROYS ATTRIBUTION. One release landed as a
    #   5,025 B lump because no raise was logged as each change went in, and the
    #   per-feature accounting every other entry has is gone for good.
    #
    # WHAT IS LEFT, for whoever needs headroom next: ~1,365 lines of editor-only
    # code were still in app.js and shipped to every player, less the ~270 the
    # music preview carve moved to editor_music.js (owner: "1, carve it"; its
    # callers inside app.js reach it behind typeof guards, since loadSkribl
    # runs on the player). The Web Audio engine's wrappers (startWebAudioLoop
    # and the rest) stayed, because editor_draw.js calls them too.
    # The Pad leave guard (flipBtn/leaveSheet/leaveGo wiring) is ~4,021 B of
    # source, strictly editor-only, and may delete itself instead: it exists
    # only because localStorage cannot hold media bytes, so durable drafts
    # would remove it rather than move it.
    # v315: the canvas magnifier left app.js for lib/canvaszoom.js (editors
    # only, SK312-003), taking ~8.9 KB of served JS off every player load. The
    # ratchet follows it down so the room is not quietly spent again.
    # ...and the pinch followed it into the lib (v315, same release): 137,967.
    # ...and the zoomed loop view (lib/loopwave.js, same release): 134,328.
    # ...and the paint-target seg (lib/painttarget.js, same release): 133,197.
    # ...and the re-add cards (lib/pendingcards.js, same release): 131,384.
    # ...and the whole-track strip (lib/loopwave.js drawStrip): 130,609.
    # ...and the live loop engine moved INTO lib/audioloop.js, which the player
    #    loads (#243), with its stop-stands-down guard: 131,048 (still under).
    # RAISED, TWICE, EACH FOR A NAMED COST (v315, owner's iPhone):
    #   +176 B  Play claims the iOS playback session, claim before resume
    #           (#245, #246): Play was silent on a phone set to silent. Those
    #           two merged WITHOUT this suite being run, and main's battery
    #           read 131,224 over a 131,100 ratchet -- this raise is also that
    #           red's fix.
    #   +572 B  showToast never covers the header or the toolbar (a hidden
    #           anchor measured 0x0 and put "Take saved" over Play).
    # 131,796 measured; the ratchet sits just above it so the room is not spent.
    # RAISED AGAIN (v316 polish, owner's iPhone), for one named cost:
    #   +362 B  on a phone the replay scrubber moves into the faded toolbar's
    #           band instead of hanging off the canvas rim over an empty strip
    #           (positionScrub, app.js), plus the canvas-lock toast's wording
    #           now naming New Skribl.
    # 132,158 measured.
    # RAISED (the dock redesign, owner), for one named cost, after spending:
    #   +333 B  the drawer controller the player shares now opens the draw
    #           drawer from the pen tapped again, and Photo and Music from one
    #           Media button (app.js). The swoosh painting and the Media tab
    #           wiring -- the bulk of it -- went to editor_bar.js, which the
    #           player never loads, rather than into this count.
    # 132,533 measured.
    # RAISED (the recording header, owner: "feels punitive"), for one named
    #   cost: +184 B  the take's readout is two spans (clock, "plays") so the
    #           clock stays lit while the pen is down, and the button's
    #           tooltip follows Done / Record. startRecording lives in app.js,
    #           which the player loads whole.
    # 132,784 measured.
    # RAISED (owner's header layout B), for one named cost: +326 B, Done
    #   moving beside the readout while a take records and back after
    #   (_recordBtnHome, startRecording) -- app.js, which the player loads.
    # 133,110 measured.
    # RAISED (the lens's second pass, review), for one named cost: +26 B over
    #   the old ceiling, two `if (pickingColor) stopPicking();` lines -- a tool
    #   switch and the Pad's Play end a colour pick, as Flip's already did, so
    #   the lens never sits over an eraser or a replay. setTool and the Play
    #   handler live in app.js, which the player loads; setTool is also where
    #   the keyboard's E arrives, so an editor-side click hook would miss it.
    # 133,176 measured.
    # RAISED (Blooby's loop, owner: "keep it looping forever so he just keeps
    #   waving"), for one named cost, after spending: +690 B over the old
    #   ceiling, lib/holdtiming.js's plan -- the play order with a looped
    #   stretch, times / ms / forever, and the forever clock that wraps inside
    #   it -- plus app.js asking it. Spent first: every Flip now takes the plan
    #   (no second path beside it), so indexAtMs/progressAt/cycleMs and the old
    #   displayAt left the lib (~1.1 KB); the export's slot order went to
    #   flip.js, which the player never loads; and an unused nextSlot was
    #   deleted. The in-post player's ratchet (verify_inline) needed no raise.
    # 133,910 measured.
    # RAISED (Blooby's card), for one named cost: +1,494 B, the page
    #   underneath -- lib/holdtiming.js underOf() (+457), and app.js painting
    #   it once into an offscreen canvas and compositing it BEHIND each page's
    #   ink (destination-over), so a page's eraser reveals it as in the editor
    #   (+1,037). Spent first: nothing dead was left in these paths after the
    #   loop's round retired the old clock. 135,404 measured.
    # RAISED (owner: "squeeze the long pauses" ... "raise limits"), for one
    #   named cost: +113 B, lib/holdtiming.js's squeezed clock -- see
    #   verify_inline's note; the same bytes, spent the same way first.
    #   135,563 measured.
    # RAISED (owner: "tapping the screen while a flip/pad playing on creation
    #   canvas will pause"), for one named cost, after spending: +233 B, what a
    #   pause has to reach in the replay the player shares -- app.js's replay
    #   loop, its stop and the music's two clocks stand still while playPaused,
    #   and lib/audioloop.js's engine starts the loop part way in, so the music
    #   carries on from where it stopped. Spent first: the pause and the resume,
    #   the tap and the glyph went to editor_draw.js and lib/tappause.js, which
    #   the player never loads (1,041 B less than building them in app.js), and
    #   the music's paused state went with them. 135,796 measured.
    # RAISED (the owner's replay picks, "Skribl Pad first": ¼x to 16x and Fit,
    #   "drawn in 47 min · watching at 8x", scrubbing that feels good at any
    #   speed, the author's start, tap to pause on the link too), for named
    #   costs, after spending: +7,932 B net --
    #     lib/replayline.js 7,837: the line and its speeds (B), Fit and the
    #       author's start (D1), the artist's clock, and the scrubber -- the
    #       drawing's shape in the bar, fine scrub, a drag on the drawing (S3).
    #       One module for the Pad's preview and this player, so the two
    #       cannot offer different speeds or say them differently.
    #     lib/tappause.js 1,428: the editors' own tap to pause, loaded here
    #       rather than written a second time in app.js.
    #   Spent first (-1,270 in app.js): the player's mouse-and-touch scrub
    #   handlers and fracFromEvent, the Pad's pointer scrub handlers and the
    #   More card's speed pill all went, replaced by the lib's one drag path
    #   and the line. The editor-only halves (the Pad's line, its scrubber and
    #   its remembered speed) live in editor_draw.js and the Post sheet's row
    #   in editor_post.js, which the player never loads. 143,732 measured.
    #   A RAISE ADMITTING CONTROLS THE SURFACE WAS MISSING: the target stays.
    # FOLLOWED DOWN, late: #390 (drawn marks, one slider stepper for both
    #   editors) took 1,811 B out of app.js and the ratchet stayed where it
    #   was, so main measured 141,921 under a 143,740 ceiling. This release
    #   spends 129 B of that room, named, and pins what is left:
    #     +29  Play/Stop's name follows its face (setPlayBtn): a screen reader
    #          heard "Play" over a playing Pad's Stop, and the desk tooltip
    #          said Play too. Spent first: two writes that did nothing (a reset
    #          of a face that was already Play, a disabled=false nothing ever
    #          set true).
    #     +50  the header's fit takes its own mutation records, so it stops
    #          queuing itself every frame from page load (initBrandFit).
    #     +50  the replay's badge is written when its second changes, not every
    #          frame, so a replay no longer wakes that fit sixty times a second.
    #   All three are in app.js, which the player loads whole (initBrandFit
    #   runs on the player too).
    #   142,050 measured.
    # RAISED (the in-post player, owner: "all yes"), for one named cost:
    #   +510 B, lib/replayline.js's hooks for the line under a post -- a shape
    #   the caller already has (pooled to the bar's width), a painter and a
    #   bubble of the caller's, a lead for the words, the quiet words in their
    #   own spans, and a fresh bin when the bar changes width. THE PLAYER PAYS
    #   FOR HOOKS IT DOES NOT USE, and that is the price of one module for three
    #   surfaces; what only a post needs -- a Flip's pages painted as segments,
    #   reading the stored shape -- lives in inlineplayer.js, which the player
    #   never loads (it was 1,349 B here before it moved). 142,560 measured.
    # RAISED (owner, from a shared link on an iPhone: "why is there no full
    #   screen available on link player?"), for one named cost, after
    #   spending: +1,414 B net --
    #     lib/immersive.js 1,874: the Gallery's and the Library's own module,
    #       the real Fullscreen API where there is one and a pinned CSS state
    #       where there is not (iOS Safari has the API for <video> only).
    #   Spent first (-460 in app.js): the player's own request and exit calls,
    #   their promise catch and both change listeners, which the module does
    #   once for all three surfaces. A RAISE ADMITTING A CONTROL THE SURFACE
    #   WAS MISSING: the target stays. 143,974 measured.
    # RAISED (a shared link that would not play), for one named cost: +29 B,
    #   the mirror's re-entry guard declared in app.js beside drawLine, where
    #   paintStrokesStatic's finished-ink branch reads it. It was declared in
    #   editor_draw.js, which the player never loads, so a drawing past the
    #   layering budget threw on the player and never played (verify_beading).
    #   Nothing to spend first: the declaration moved, it did not double.
    #   144,003 measured.
    # RAISED (the Pad plan, step 3, owner: "scrubbing has to feel good at every
    #   speed" -- for an artist's two-hour piece too), for one named cost,
    #   after spending: +3,669 B net --
    #     lib/seekcache.js 2,631: copies of the canvas a seek starts from,
    #       taken at stroke boundaries as a replay passes, so a seek on a
    #       two-hour drawing draws one stretch instead of everything before it.
    #     app.js +1,038: seekDrawRange, replayStep and seekCanvas -- one seek
    #       and one replay step for the Pad's preview and this player -- and
    #       the suite's seek hook.
    #   Spent first (-1,325 in app.js): the two seeks and the two frame loops
    #   each carried their own three-branch replay call; they fold into
    #   replayStep and seekCanvas. 147,672 measured.
    # RAISED (the in-post player's half of step 3), for one named cost: +179 B,
    #   lib/seekcache.js's source and put hooks and its tap -- what the
    #   in-post player needs, because its photo is a layer of its own and its
    #   own loop draws. THE PLAYER PAYS FOR HOOKS IT DOES NOT USE, the price of
    #   one module for three surfaces (as for lib/replayline.js's hooks above).
    #   147,851 measured.
    # RAISED (the first far jump races there, owner: "yes, A" from the mock),
    #   for one named cost, after spending: +1,758 B net --
    #     lib/seekcache.js +790: far(), which says when a jump races (a long
    #       draw through a stretch with no copy yet), and race(), its slices a
    #       frame -- one module for all three players.
    #     app.js +968: seekCanvas's race path; the Pad's preview holding its
    #       clock and its loop while it races; this player's Play waiting for
    #       the landing, and a second press, a tap or a drag taking it back;
    #       and the suite's seek hook answering when it lands.
    #   Spent first (-121 in app.js, -74 in lib/seekcache.js): the Pad's
    #   keyboard seek re-anchored the clock itself, which the seek now does;
    #   the hook was compacted; and the module dropped what no caller read.
    #   149,609 measured.
    # RAISED (the editors' full screen, owner: "I like your picks"), for one
    #   named cost, after spending: +128 B, two editor-only lines in app.js,
    #   which the player loads whole -- layoutEditorCanvas asks full screen
    #   first, so every re-layout (a resize, a phone's orientationchange, a
    #   draft loading) keeps the drawing fitted, and the replay's pen dot is
    #   placed from the canvas's own corner, which is the frame's corner only
    #   on the page. Spent first (-70): the frame-border terms (the frame has
    #   none) and the hook's guard, now an optional call. The full screen itself
    #   is lib/watchfull.js and lib/chromefade.js, which the player never loads.
    #   149,737 measured.
    # RAISED (every full screen steps back, the owner's picks), for one named
    #   cost: +2,014 B -- lib/chromefade.js, which the player loads now that its
    #   own full screen puts the controls away while a drawing plays (the
    #   sentence above was true until this), and the few lines in app.js that
    #   start it, stop it and tell it the play state. The band the bar used to
    #   keep under the drawing went with it (--pbar, its set, its removal and
    #   the fit's subtraction), which is what the 16 B net in app.js is after.
    #   151,751 measured.
    # RAISED (a fix to the above), for one named cost: +16 B -- app.js wakes
    #   the controls only when the drawing stops, where it woke them on every
    #   play-icon change, and a lap no longer sets the icon, so a drawing that
    #   repeats keeps them away from lap to lap. 151,767 measured.
    # RAISED (the owner, after the full-screen A/B: a finished drawing seen
    #   whole), for one named cost: +42 B -- app.js keeps where its progress
    #   bar stands, so its fade can tell a drawing stopped at its end, whose
    #   controls step back, from one paused part-way. 151,809 measured.
    # RAISED (a bug fix: no black box above "couldn't be found"), for one
    #   named cost: +26 B -- app.js takes the canvas's empty frame down with
    #   the shell when the page says a drawing can't be shown. 151,835 measured.
    # RAISED (the owner's pick A, Blooby's link page), for one named cost:
    #   +400 B -- lib/holdtiming.js posterOf, the poster page as one rule for
    #   Flip's card and this player, and the app.js line that rests a Flip on
    #   it, so a link opens on the page its card shows. 152,235 measured.
    # RAISED (a bug fix, owner's iPhone: "Why is it jumpy ... It does it at 1x
    #   too"), for one named cost: +475 B -- lib/holdtiming.js untie(), one
    #   rule spreading a bundle of points that arrived together over the
    #   moment before it, and the app.js line that applies it to the replay's
    #   timeline. Spent first: untie() takes a timeline as it is, so each
    #   caller is one line rather than a map and a write-back (-130).
    #   152,710 measured.
    # RAISED (a bug fix: WAVE on the owner's phone read the icons as images
    #   with no alternative text), for one named cost: +171 B -- the nine icons
    #   app.js writes (Play, Stop and Record on the editor, the player's play,
    #   pause, sound and muted, the shape cursor) carry aria-hidden="true"
    #   themselves, 19 B each, as every icon in the templates now does. Nothing
    #   to spend against: the attribute is the fix. 152,881 measured.
    # RAISED (the owner's P5, pick A: the scrubber's clock rides over the
    #   finger), for one named cost: +305 B -- lib/replayline.js placing the
    #   bubble LIFT px over a finger or a pen (a mouse keeps it 10px over the
    #   bar) and keeping it on screen at both ends, which is a measure of the
    #   bubble and the bar on each move. One module for the Pad, this player
    #   and the in-post one, so the three cannot place it differently.
    #   153,186 measured.
    # RAISED (the owner's "A, smart fade and yes to all": every full screen's
    #   bar takes its colours from the drawing), for named costs: +5,479 B --
    #   lib/smartfade.js (5,003 B; 2,025 B downloaded), the one reading of a
    #   drawing's foot and the tone of each control and word over it, which
    #   the Gallery's card and full screen, the Library's, the editors' and
    #   this page's share, and the app.js lines that wire this page's band to
    #   it and read it again on a play, a pause or the end (+476). Nothing to
    #   spend against on this page: the module replaces no code the player
    #   had, and nothing stands in for it when it is absent (the scrim stays).
    #   It passes BYTES_TARGET, which stays where it is: the two numbers
    #   disagreeing is the record. 158,665 measured.
    # LOWERED (the owner, choosing how that debt is paid: "1, carve it"):
    #   Preview Loop, Test Seam and Play's music loop left app.js for
    #   editor_music.js, -6,992 B (app.js 113,584 -> 106,592 parsed), which
    #   brings the player back under BYTES_TARGET with 2,127 B to spare. The
    #   room is not spent: the ratchet follows it down. 151,673 measured.
    # LOWERED (the owner: "it needs to be the same music editor on both pad
    #   and flip"): the music drawer's controls left app.js for
    #   lib/musicdrawer.js, one copy for both editors that the player never
    #   loads -- the edges' nudges and step, Match Drawing Time, Crossfade's
    #   and Scroll's sync, the focus cells' sync, the music switch and the
    #   "Plays for" label that never showed (-3,194 B), less what the Pad's
    #   draft now says of a switched-off track and the view's reset on a load
    #   (+60). 148,536 measured; the ratchet follows it down.
    # RAISED (the owner's seven yeses, after v326), for named costs, all in
    #   app.js: +88 B -- the file's own words ("Saved as a file", and "Opened
    #   your file" handed to loadSkribl, which says what its caller tells
    #   it), and the shape row in Settings kept true once a drawing opens,
    #   one line as restoreAutosave has. verify_jsstrip's line moves with it.
    #   148,624 measured.
    # RAISED (T1, after v326: "it stops and waits to catch up"), for a named
    #   cost, all in app.js: +74 B -- the take's clock written only when its
    #   words change, where it wrote the same "0:06" five times a second while
    #   the pen was down. verify_jsstrip's line moves with it. 148,703 measured.
    # RAISED (L3, after v326: Safari's Page Zoom at 150%), for named costs,
    #   all in app.js: +376 B -- the post page's ⋯ menu kept 8px inside the
    #   window, where at 150% it ran 89px off the left (placeMenu, on open
    #   and on a resize while open), and the Pad's fit measuring with the
    #   drawing out of the way, so a shorter window can shrink it.
    #   verify_jsstrip's line moves with it. 149,079 measured.
    # RAISED (the owner's "I love the recolor too": a line already drawn
    #   takes the pen's colour), for a named cost, all in app.js: +379 B --
    #   the drawing's recolours (`recolors`), kept in its undo states, its
    #   clear and its way back, its post's frame and its load, which is the
    #   one this player needs: the moment each line changed colour, for the
    #   replay to show it then. The mode, its bar and the run along the line
    #   are lib/recolor.js and editor_tools.js, which the player never loads.
    #   verify_jsstrip's line moves with it. 149,458 on main: the line was
    #   set from 149,443, measured before the change's last 15 B (a fresh
    #   take clearing the recolours), and main went red on it.
    # RAISED (the owner's pick R2 of the recolour mock: the replay shows a
    #   line's new colour when it was given), for a named cost, all in
    #   app.js: +1,487 B -- the moments placed in the timeline, a moment's
    #   repaint and the compositor's reseed after it, the replay cores
    #   handing a moment to the timeline's player and the run ticked with
    #   the replay, and this page fetching lib/recolorplay.js (10,114 B) only
    #   for a drawing that has recolours. SPENT FIRST: the module is not a
    #   script tag here, so a drawing without recolours, which is nearly all
    #   of them, downloads none of it. verify_jsstrip's line moves with it.
    #   150,945 measured.
    # RAISED (the owner's yes to B after the desktop checks: "the scrubber
    #   shows nothing during the recolor part"), for a named cost, all in
    #   lib/replayline.js: +1,758 B -- each colour's moment found in the
    #   timeline the scrubber already reads, and its dot's contrast against
    #   what is painted under the bar, so a colour that would not read on the
    #   track is ringed in the bar's own colour. Every page with a scrubber
    #   pays it; the dots only draw where a drawing has recolours.
    #   verify_jsstrip's line moves with it. 152,703 measured.
    # RAISED (the owner's C, after v328: the glowing dot on a Flip page that
    #   draws itself, everywhere), for a named cost, all in app.js: +209 B --
    #   drawFlipFrame handing the last revealed point to the replay's own
    #   dot (showNibAt, split out of showNibAtIndex) while it plays, and
    #   nibRGB reading a Smear's #rrggbbaa as its colour, where it read white.
    #   verify_jsstrip's line moves with it. 152,917 measured.
    # RAISED (a bug fix, the owner's yes after Match the beat: a posted song
    #   that stalls keeps the pages with it), for a named cost: +1,370 B --
    #   lib/holdtiming.js songClock, the song's time as heard, the drawing at
    #   the wall's pace waiting for it and easing onto it, never stepping back
    #   and waiting a second at most (+1,026 B, shared with a post's box), and
    #   app.js's use of it here: begun where the song starts in step, ended in
    #   paStop(), the frame taking its time from it, and the song started where
    #   the drawing is when a late unlock lands (+344 B). Spent first: the
    #   clock's flag left unset rather than set false. verify_jsstrip's line
    #   moves with it. 153,354 measured.
    # RAISED (a bug fix, the owner's "All yes": no click where the sound
    #   starts or stops), for a named cost: +1,181 B -- lib/audioloop.js
    #   glide, fadeIn and fadeOut, each edge over 5ms from where the last
    #   glide has it and a moment ahead (902 B), the loop engine's use of
    #   them and their names (+130), and app.js's (+149): the link page's
    #   Play, Pause and sound switch. Spent first: the stops' fallbacks for a
    #   source with no gain of its own, which cannot happen, and a try around
    #   a disconnect, which cannot throw. It passes BYTES_TARGET, by 737 B,
    #   which stays where it is: the two numbers disagreeing is the record.
    #   verify_jsstrip's lines move with it, its target line in writing with
    #   the debt named. 154,537 measured.
    # RAISED (the owner's "all yes" on the posting mock, 2b B: a long
    #   drawing's picture at once, then sharp), for a named cost, all in
    #   app.js: +2,268 B -- playerPre, which lays the box out from the size
    #   the page was sent (and again if the phone turns while it waits), lays
    #   the track and the line at their own heights (the line in the post's
    #   own numbers) so the box does not move when the drawing comes, and
    #   shows the post's own picture cropped to the drawing
    #   (lib/sharecard.js's rectangle, the plate's edge clipped off); and
    #   paintStrokesStatic laying its runs in slices when asked, each shown,
    #   a frame's length steering the next, stopping when a play or a seek
    #   takes the canvas. Spent first: the picture's own error handler (one
    #   that fails is never shown, and goes with the rest) and the line's
    #   pick, which nothing can press while it is unseen. verify_jsstrip's
    #   lines move with it, its target line in writing with the debt named.
    #   156,801 measured (with the plain words' -4 B merged in under it).
    # RAISED (the owner's "all yes" from the phone, after a long caption made
    #   the drawing a third smaller: words never shrink the drawing; and
    #   "Make your own should be back to pad"), for named costs: +3,569 B --
    #   lib/capmore.js (2,264 B), the caption at two lines and its "more",
    #   gliding both ways, moved out of gallery.js so the gallery, the link
    #   page and the Posted! card share one copy; and app.js (+1,305): the
    #   caption asked before the box is laid out, an open caption taking no
    #   room from the drawing, and Back to Pad (Back to Flip) on a post this
    #   browser made, a step back when the editor is the page just left.
    #   verify_jsstrip's lines move with it. 160,370 measured.
    # RAISED (the posting mock's 2b, the owner's "all yes": "Opening a long
    #   drawing in Pad stops freezing too"), for a named cost, all in app.js:
    #   +223 B -- the sliced paint handing back a way to lay the rest at once
    #   (the Pad's, when a press or a key comes before the ink is whole), and
    #   loadSkribl asking the editor's own paint and growth when the page has
    #   them (editor_draft.js padPaint and growBeforePaint, which the link
    #   page does not load). Spent first: a flag of its own for the sliced
    #   paint's end, where its `whole` serves. verify_jsstrip's lines move
    #   with it. 160,593 measured.
    # RAISED (FUTURE 6z item 11, the owner's "do what needs to be done in the
    #   best way"), for a named cost, all in app.js: +120 B -- the stroke
    #   compositor marking the box each op touches and laying its layers back
    #   under a clip to it, where it laid the whole canvas back every frame
    #   (13.9 -> 41.3 frames a second, a two-hour drawing at a 3x phone's
    #   pace). Spent first: the box's clamps, which the clip holds.
    #   verify_jsstrip's lines move with it. 160,713 measured.
    # LOWERED (the tablet mock's A, "All yes", then "do Flip on the 12.9
    #   too"): a new drawing's shape left app.js for lib/chromefit.js
    #   startShape, one rule for both editors that the player never loads
    #   (resizeCanvas returns before it on the link page), -367 B with the
    #   upright tablet's square in it. verify_jsstrip's lines move with it.
    #   160,346 measured; the ratchet follows it down.
    # LOWERED (a bug fix, Speed 2 of the owner's "all yes": the Pad's own
    #   player, #skribl=, sized as the editor, painted a long drawing three
    #   times and showed it at 1 x 1 on a desk): resizeCanvas also returns on
    #   that page (+35 B), and the editor's fit asks whether it is in a
    #   player once, where the work is, where a turn of the phone and a new
    #   screen ratio each asked (-62 B). verify_jsstrip's lines move with it.
    #   160,319 measured; the ratchet follows it down.
    # RAISED (the owner's "all yes" to B, a long Flip's first look on its
    #   link, FUTURE 6x), for one named cost: +18 B -- app.js ends the first
    #   paint's slices where the page at rest is drawn (a new restoreSeq), as
    #   a Flip now has its picture and a first paint laid in slices under it:
    #   left running, they laid page 0 over the page at rest, its see-through
    #   ink twice. The rest is the server's (routes.py sends a Flip's size and
    #   line). verify_jsstrip's lines move with it. 160,337 measured.
    # LOWERED (the owner's desk test, Nov 6: a take undone to nothing, a canvas
    #   fit with a drawer open): the pinch's unwinding of a take with nothing
    #   in it moved out of app.js into editor_draw.js (unwindEmptyTake), which
    #   the Undo button calls too; app.js keeps one guarded hook each for the
    #   fit's drawers and a blank base. -276 B; verify_jsstrip's lines move
    #   with it. 160,061 measured.
    # RAISED (the owner's "all yes" after the desk test: a post's song past
    #   2x "just sounds like a weird constant noise"), for one named cost:
    #   +64 B -- lib/replayline.js songRate, the one rule the Pad, a link and
    #   every post now read for the song's speed beside the drawing's. Spent
    #   first: app.js's own copy of the rule (musicRate asks it now, -5 B).
    #   WHICH CALLER PAYS: every player page, for a drawing with a song.
    #   verify_jsstrip's lines move with it. 160,125 measured.
    # RAISED (the owner's "all yes" to A of "Text, Song and Drafts": "maybe
    #   should have the option of music replay speed too?"), for one named
    #   cost: +807 B -- the Song choice with the speeds: lib/replayline.js
    #   +626 (its pill, the rule with the viewer's pick, what is lit) and
    #   app.js +181 (the link's three hooks, and musicRate asking with the
    #   pick). Spent first: the choice shares the speeds' tap and their lit
    #   loop rather than a copy of each (-175 B). WHICH CALLER PAYS: every
    #   player page; the pill is built only where it can be used.
    #   verify_jsstrip's lines move with it. 160,932 measured.
    # LOWERED (the owner's "Yes calm", the calm open's part 2): the shape the
    #   Pad starts in left app.js for lib/chromefit.js padShape, which the
    #   player never loads; it also reads a draft's noted shape, so a draft
    #   you come back to starts in its own (a slower phone drew a frame of a
    #   new drawing's shape between app.js and editor_draft.js). -69 B;
    #   verify_jsstrip's lines move with it. 160,863 measured; the ratchet
    #   follows it down.
    # RAISED (the owner's "yes on all dinge" to No dinge, the last four, Nov
    #   18: full screen's x wears the bar's glass, toned by what lies under
    #   it), for one named cost: +346 B -- lib/smartfade.js `also` (+329: the
    #   drawing's head read by the foot's own reader, one parameter, and toned
    #   by the bar's own reader, by(); cleared with the rest when nothing can
    #   be read) and app.js passing its x (+17). Spent first: the first build
    #   sampled the x's own box with a reader of its own (+1,226 in all), which
    #   gave way to the foot's (-897 B). WHICH CALLER PAYS: every player page,
    #   for the x its full screen shows. verify_jsstrip's lines move with it.
    #   161,209 measured.
    # LOWERED (Wrap, a moment: DECISIONS.md, "Wrap, mocked", answer 1), by
    #   the sixth carve: serializeSkribl() and saveDraft(), editor-only, left
    #   app.js for editor_draft.js (-1,291 B), which paid for the link page
    #   resting on the wrap (app.js wrapAt and the rest it paints, +436 with
    #   the carve's own; lib/holdtiming.js posterOf's wrap, +101). 160,456
    #   measured; verify_jsstrip's line moves with it.
    # LOWERED (Wrap step 3, the paper comes off: DECISIONS.md, "Wrap,
    #   mocked", answers 5, 7 and 8), by the eighth carve: pressureSize() and
    #   its floor, editor-only (its only callers are in editor_draw.js), left
    #   app.js for editor_draw.js (-694 B), which paid for the opening
    #   (app.js: lib/wrapopen.js's loader, the lead Play waits while the
    #   paper comes off, the music waiting with it, +651 B). lib/wrapopen.js
    #   itself is fetched only for a wrapped drawing, as lib/recolorplay.js is
    #   for a recoloured one, and has its own pin in verify_jsstrip. 160,227
    #   measured, 43 B under where step 3 began; the ratchet follows it down,
    #   and verify_jsstrip's line with it.
    # LOWERED (Wrap step 3, Before Play: "Wrap, mocked", answer 6), by the
    #   ninth carve: beginWetStroke(), editor-only (its one caller is in
    #   editor_draw.js), left app.js for editor_draw.js (-373 B), which paid
    #   for a paper that draws itself (app.js: the paper a canvas on its
    #   ground, +133 B) and for the paper on the drawing's own box in full
    #   screen (layoutPlayerCanvas says the box, --dw and --dh, +136 B).
    #   lib/paperdraws.js itself is fetched only for such a paper and has its
    #   own pin in verify_jsstrip. 160,123 measured; verify_jsstrip's line
    #   moves with it.
    # RAISED (Wrap step 4, the gift's music: "Wrap, mocked", answers 9 and
    #   10, both A), for one named cost: +1,212 B, all app.js -- the tune's
    #   bytes asked for with the page, its sound on (asked for in the tap, a
    #   phone's connection brought them after the hand over and the tune did
    #   not play), the tune played from the tap that opens the paper
    #   (lib/gifttune.js, fetched only for a wrap that plays one, with its own
    #   pin in verify_jsstrip),
    #   the drawing's music held for it and risen as it falls, a pause, a
    #   scrub, Restart or Watch again ending it and a loop's lap not, and the
    #   sound switch and the phone's audio session knowing it. No carve paid
    #   for it this time: 161,335 measured, 210 B under verify_jsstrip's
    #   target line, and that line's ratchet moves with this one.
    # RAISED (the artist's Fade: the owner's B, Dec 5, a Fade row on the
    #   Wrap card), for one named cost: +28 B, all app.js -- the link page
    #   hands the paper's `fade` to lib/gifttune.js (its own pin, in
    #   verify_jsstrip, moves too). No carve paid for it: 161,363 measured,
    #   182 B under verify_jsstrip's target line, which moves with this one.
    # LOWERED (a drawing's link at a host's address, Dec 9): app.js reads the
    #   Pad's address off the button (data-pad) and no longer falls back to
    #   its href, -9 B; verify_jsstrip's line moves with this one (161,354).
    # RAISED (the photo's blur in the drawing's own pixels: the owner's "Yes
    #   on the blur", Dec 10), for one named cost: +165 B, all app.js -- the
    #   link page softens a photo by the drawing's pixels it shows (its own
    #   width read off the canvas, the player keeping its size to itself),
    #   and fetches lib/photoblur.js with lib/photofit.js for a softened photo
    #   only, to paint it with no rim (SKRIBL_PHOTOBLUR). Spent first: the
    #   four modules the page fetches for the drawing that needs one share one
    #   loader (fetchJs), where each wrote its own. 161,519 measured, 26 B
    #   under verify_jsstrip's target line, which moves with this one.
    # RAISED (nothing said inside a post: the owner's "Say nothing inside a
    #   post", Dec 11), for one named cost: +20 B, all app.js -- loadSkribl
    #   says nothing when a host lays its own drawing in again (`said` false,
    #   editor_compose.js). Looked for a spend first: the cheapest is one
    #   helper for app.js's twelve `document.body.classList.contains(
    #   'player-mode')` (about 400 B), too wide to ride with a one-line fix,
    #   and named here as the next spend. 161,539 measured, 6 B under
    #   verify_jsstrip's target line; its ratchet moves with this one.
    # RAISED (the Studio's sittings: the owner's "All yes" to round two, Dec
    #   12: "over 3 weeks" in the chip), for one named cost: +637 B --
    #   lib/replayline.js +373 (madeOver(), and the line's madeMs), app.js
    #   +264 (the takes beside the strokes, a take's start noted, a loaded
    #   drawing's taken, and the link page's span from its line). Spent
    #   first: the takes' cleaning went to editor_draft.js, which the link
    #   page never loads (app.js was +788 B before). verify_jsstrip moved
    #   with #1321 and this line did not (main red after #1321: its note
    #   said "in both places together"); 162,176 measured, as there.
    # RAISED (watching the sittings: round four's A, the owner's "Yes", Dec
    #   13), with verify_jsstrip's line, +1,569 B -- lib/replayline.js +1,207
    #   (each sitting a chapter of the strip, "sitting 4 of 9" in the bubble,
    #   color-mix()'s colour read for the track), app.js +362 (the link page's
    #   line's places to its strip, and the words between its clocks);
    #   163,745 measured, as there.
    # RAISED (Blooby on screen, Skribl in the code: item 15 of "totally
    #   integrated", the owner's yes, Dec 13), with verify_jsstrip's line,
    #   +163 B -- app.js (a drawing's link page in the page's words where a
    #   host names the app: its messages' word in one place, a title kept
    #   with no name left as the server wrote it, the Pad's canvas-locked
    #   toast). Spent first: the messages' word said once, not at each of six
    #   (+206 B before), and the words script only where a host names the
    #   app, so this page's HTML is as it was; 163,908 measured, as there.
    # RAISED (Ink, the owner's "All yes", Dec 14), with verify_jsstrip's
    #   line, +57 B -- app.js: a stroke's first point says it has no point
    #   before it (null, which the tapers read as 0 and Ink as its own start),
    #   and a pinch stops the pool with the stroke. Main red after #1343: the
    #   Ink pull request ran neither suite, which what the player loads runs
    #   together; 163,965 measured, as there.
    # RAISED (the papers, A: the owner's "All yes", Dec 14, with leave to grow
    #   the player about 5 KB for them), with verify_jsstrip's line, +519 B --
    #   app.js: a drawing's paper read as it loads and laid on the canvas's
    #   box at every fit, and lib/grain.js fetched for a drawing on one (the
    #   paper itself, 6,558 B, comes only then: verify_jsstrip pins it).
    #   Spent first: what only the editor does with a paper (its row, what is
    #   saved, the pictures) went to editor_draft.js, which the link page
    #   never loads (app.js was +1,173 B before); 164,484 measured, as there.
    # RAISED (the pens on the papers, B: the owner's "Yes to all", Dec 15,
    #   knowing "the player grows"), with verify_jsstrip's line, +1,925 B --
    #   app.js: a line's pen passed to every painter, the replay's layer shown
    #   and laid through the paper's tooth for a Pencil, a Pencil's whole line
    #   in its own box, and a drawing whose pens meet its paper waiting for
    #   lib/grain.js before its first ink. Spent first: the tooth's layer work
    #   went to lib/grain.js, fetched only with a paper (+2,480 B before);
    #   166,409 measured, as there.
    # RAISED (scratch to watch: the owner's "All yes", Dec 16, everywhere a
    #   drawing plays), with verify_jsstrip's line, +1,857 B -- lib/tappause.js
    #   +2,218 B: the gesture the link page, the Pad, Flip and every post's
    #   player share (a sideways drag at the finger's speed, a hold that runs
    #   on fast, the click either ends with no tap). Spent first:
    #   lib/replayline.js's own drawing drag went to it (-361 B); 168,266
    #   measured, as there.
    # RAISED (watercolor, step 1: the owner's "All yes", Dec 16), with
    #   verify_jsstrip's line, +2,052 B -- app.js's hooks for the water; its
    #   code went into lib/watercolor.js first (-1,428 B), which only a
    #   drawing with water fetches. 170,318 measured, as there.
    # RAISED (watercolor, step 2: Flip and the files), with verify_jsstrip's
    #   line, +1,117 B -- app.js's hooks for a Flip's pages' paint; the
    #   work-ahead's loop went into lib/watercolor.js first (-254 B). 171,435
    #   measured, as there.
    # LOWERED (the eyedropper reading paint and the small Pencil fixes,
    #   FUTURE.md 6ay M2 and M3: the owner's yes, Dec 17), with
    #   verify_jsstrip's line, -741 B: the tenth carve took the Pad's artwork
    #   stage and the eyedropper's pick (padArtwork, sampleColorAt) to
    #   editor_draw.js (-1,077 B), which paid for the paint's hook in the
    #   stage and the Pencil's own layer with stroke layers off (app.js
    #   strokeCompositor, +336 B before). 170,694 measured, as there.
    # RAISED (Let it dry in every replay, W1: the owner's "All yes", Dec 19),
    #   with verify_jsstrip's line, +209 B -- app.js's pauseAfter and its
    #   LET_DRY_MS: every gap of the replay's clock asks it, a Let it dry's
    #   kept up to a second. Nothing to spend first: lib/watercolor.js arrives
    #   after the clock is built, so the rule cannot live there. 170,903
    #   measured, as there.
    # RAISED (a new drawing's ground from its first frame: a bug found Dec 20
    #   filming M1's mock, the Pad coming up black in the light theme), with
    #   verify_jsstrip's line, +55 B -- app.js's bgColor reads
    #   lib/canvasground.js's first, which the editors load before it and the
    #   player never does; the read has to be where the ground is first
    #   painted. 170,958 measured, as there.
    # RAISED (Plays, once or on a loop: the owner's "All yes", Dec 20), with
    #   verify_jsstrip's line, +93 B -- app.js's link page starts its Loop lit
    #   for a drawing its artist put on a loop (`playLoop`), and loadSkribl
    #   reads the pick for the editors, as it reads the speed. Spent first:
    #   the Loop button's two writes became one function, its state written
    #   as the boolean it is (+153 B before). 171,051 measured, as there.
    # RAISED (X3, watercolor at 16x: the owner's "Yes to cal's picks", Dec
    #   21), with verify_jsstrip's line, +501 B -- app.js asks a replay's
    #   water of a helper thread (waterFor, given the replay's timeline) and
    #   holds the replay's clock where the paint is (waterHold: the link
    #   page's and the Pad's Play's), unless a song keeps the clock. Spent
    #   first: the two holds folded into one function with the anchor's move
    #   passed in, the helper reading the speed as it starts in place of a
    #   call for it (+688 B before). 171,552 measured, as there.
    # RAISED again (Dec 21, the fix after X3: a painting's link page stood
    #   blank at rest while its helper worked), +348 B, with verify_jsstrip's
    #   line: the post's picture waits for the paint's first picture as well
    #   as the ink (app.js paintIn), so it never goes over bare paper. Spent
    #   first: a Flip's test said once for both its uses (`many`), the
    #   tracks given laid() in lib/watercolor.js (+420 B before). 171,900
    #   measured.
    # RAISED (Follow the music, a drawing fitted to its song: the owner's
    #   "Music yes to your picks", Dec 22), +2,218 B, with verify_jsstrip's
    #   line: a replay's lines laid where its song has them
    #   (lib/holdtiming.js lay(), half of it), in the one place its list is
    #   made (app.js buildPlaybackTimeline); the line that says it is in time
    #   (lib/replayline.js); and its song ended on its last beat, as the
    #   drawing is done (app.js frame, lib/audioloop.js fadeOut's `by`). The
    #   engine that works out where the lines go is the Pad's alone
    #   (lib/musicfit.js). Spent first: the Pad's names asked for off the
    #   window, its settings read without a guard the page makes needless
    #   (+2,600 B before). 174,118 measured.
    # RAISED (a whole song, the owner's "All yes", Dec 22), with verify_jsstrip's
    #   line, +1,470 B: a song played from its own buffer, and a stretch of it
    #   (lib/audioloop.js loopSource, +364), found to the sample behind its mark
    #   (lib/holdtiming.js songAt, and lay()'s rest under it, +575), the longest
    #   stretch lifted (lib/looptrim.js, +165), and on the link page a Flip's
    #   pages going round until the song is over, the song's own end and no dot
    #   on a finished drawing (app.js, +373). Spent first: the three bakes' one
    #   state said once, and an engine's second way in taken out (+1,560 B
    #   before). 175,588 measured.
    # RAISED (a short drawing draws itself again under a whole song, the owner's
    #   "All yes", Dec 22), with verify_jsstrip's lines, +1,400 B: its list laid
    #   as many times as it is drawn, how much of its ink shows, and where a
    #   painter may start (lib/holdtiming.js, +913); its ink taken off and faded
    #   (app.js, +457); the artist's clock begun again (lib/replayline.js, +30).
    #   Spent first: the wipe is a recolour's own repaint with nothing in it, and
    #   the bar, the scrub and the shape needed nothing. 176,988 measured.
    # RAISED (a mend, Dec 27), +164 B, all app.js: a Flip held on its link's
    #   page, or pointed at on its bar, went back to its first page at the next
    #   Play, since what said "from the beginning" was a count of points a Flip
    #   has none of; and its bar's very end showed that page, blank where it
    #   draws itself. Its last page is said once now for both. 177,152 measured.
    BYTES_RATCHET, BYTES_TARGET = 177_152, 153_800
    # The page's own HTML. The brand is the one-stroke skribl signature INLINE
    # in the page (~1.4KB of paths, a ~0.9KB nonce'd draw-on script, and the
    # <linearGradient> defs), and inline is load-bearing rather than lazy:
    # stroke=currentColor, the dash-draw animation and a url(#) gradient stroke
    # are all impossible through an <img>. The theme boot is inline for the same
    # class of reason -- the attribute has to land before first paint or an
    # embedded frame flashes dark.
    #
    # Same discipline as the JS ratchet: pinned just above the measured floor,
    # spent against before raising, and a raise that admits a missing control
    # moves the ratchet and not the target. The full-screen EXIT control inside
    # the fullscreened subtree is not decoration -- only that subtree renders,
    # so the transport row including the button that got you there is off
    # screen, and without an exit in it the only way out is Escape, a key not
    # every device has and not every person knows. The harness found that, not
    # review: the assertion that leaves full screen timed out clicking a button
    # no longer on screen.
    #
    # The transport row carries Copy link and Gallery as 46px buttons because
    # the two full-width `.player-link` ROWS they used to be were most of what
    # sat below the drawing on a 390px phone. That feature paid on both budgets:
    # the `.player-link` rules left styles.css with them and the CSS figure went
    # DOWN.
    #
    # (The template was 56,716 B before the editor shell came out.)
    #
    # RAISED (the players' one-family pass, owner: "build everything like
    # your specs"), for two named costs: +319 B -- the clock under the track
    # (#playerAt / #playerDur) and the More button with its sheet, which
    # Speed and Gallery moved into so seven controls fit one row at 390.
    # 13,338 measured.
    # RAISED (the More card, owner: "C1 everywhere"), for named costs: +521 B
    # -- Share and Copy link as rows with their icons, and Speed as the Pad's
    # three-option pill in place of one cycling button. The icons' stroke
    # attributes moved to CSS to keep this down (the first cut was +815).
    # 13,859 measured.
    # RAISED (the posting mock's 2b B, the owner's "all yes"), for named
    # costs: +94 B -- the post's own picture (one <img> in a box, for a Pad
    # post only), what the page can lay out before its data (its size and its
    # line's three numbers, null for any other post), and the title and
    # caption the server already reads for the unfurl, said in the shell
    # rather than waiting for the payload. 13,953 measured.
    # RAISED (the owner's "all yes" from the phone: words never shrink the
    # drawing, and Back to Pad on your own post), for named costs: +184 B --
    # the caption's "more" button, the script that asks whether there is
    # more (lib/capmore.js, the gallery's own, shared), and where Flip is,
    # for a Flip's way back. 14,138 measured.
    # RAISED (Settings: the theme, one choice for Blooby, Pad and Flip; the
    # owner's "Yes to all"), for one named cost: +8 B -- the head boot says
    # dark out loud (data-theme="dark", for every host), so a host's styles
    # can tell light, dark and nothing chosen apart. 14,147 measured.
    # RAISED (the Blooby app's top edge on the link page, the owner's "all
    # yes", Nov 16: it opens inside the app, as the Pad and Flip do), for one
    # named cost: +263 B -- the app boot (_skribl_app_boot.html, one inline
    # script that marks the page an app before the first paint) and the
    # strip's element. Spent first: the boot's own guard for a browser with
    # no matchMedia, which its try already catches (-39 B, on every page that
    # carries it). 14,410 measured.
    # LOWERED (Wrap step 3, the paper comes off): the page names
    # lib/wrapopen.js for app.js to fetch for a wrapped drawing (+74 B) and
    # the sheet the module fetches with it, wrapopen.css (+75 B), and the
    # script comment beside them, which every page carried, became a
    # template comment, which no page does (-190 B, less the 5 B of the line
    # it leaves blank). 14,365 measured, 36 B under where step 3 began; the
    # ratchet follows it down.
    # RAISED (Wrap step 4, the gift's music), for one named cost: +74 B --
    # the page names lib/gifttune.js for app.js to fetch for a wrap that
    # plays a tune, its note beside the other two in the template comment
    # no page carries. 14,439 measured.
    # RAISED (a drawing's link at a host's address: the cohesion review's
    # fifth decision, Dec 9), for one named cost: +18 B -- "Make your own"
    # may go to the host's own place to make one (brand.py `make`), so the
    # Pad's own address rides on the button as data-pad, for the way back to
    # a drawing of your own (app.js "Back to Pad"), as Flip's always has.
    # Spent first: app.js reads it there and no longer falls back to the
    # button's href (-9 B of the player's script, verify_jsstrip). 14,457
    # measured.
    # RAISED (the photo's blur in the drawing's own pixels, Dec 10), for one
    # named cost: +123 B -- the page names lib/photoblur.js and
    # lib/photofit.js, in one list, for app.js to fetch for a softened photo,
    # its note beside the other three in the template comment no page
    # carries. 14,580 measured.
    # RAISED (the Studio's sittings, Dec 12), for one named cost: +14 B --
    # the drawing's line on its own page carries `over`, the span from its
    # first sitting to its last (routes.py), so the pill and the line can say
    # "over 3 weeks" from two days on; this suite's drawing, drawn in the
    # real Pad, has one sitting of a few seconds (`, "over": 9876`). The
    # spend to look at first: carry it only from two days on, where it is
    # said. 14,594 measured (main red after #1321).
    # RAISED (the papers, A, Dec 14), for one named cost: +55 B -- the page
    # names lib/grain.js beside the other modules app.js fetches only for the
    # drawing that needs one, for a drawing on a paper. 14,649 measured.
    # +78 B (watercolor, Dec 16): the water's module named for the page to
    # fetch (SKRIBL_WATERCOLOR), as the paper's is.
    # RAISED (what a drawing shows, for somebody who can't see it, Dec 30: the
    # owner's Yes to "Describe a drawing"), for one named cost: +212 B -- the
    # picture a shared link shows has words of its own (og:image:alt and
    # twitter:image:alt), and the drawing's name on its page says its colours
    # and how long it took. 14,939 measured.
    HTML_RATCHET = 14_939

    present = pg.evaluate(
        "(names) => names.filter(n => typeof window[n] !== 'undefined')",
        EDITOR_GLOBALS)
    check(f"editor globals on the player do not exceed {GLOBALS_RATCHET} "
          f"(target {GLOBALS_TARGET})",
          len(present) <= GLOBALS_RATCHET,
          f"{len(present)} reachable: " + ", ".join(present))

    in_dom = pg.evaluate("""(ids) => ids.filter(i => document.getElementById(i))""",
                         EDITOR_DOM)
    check(f"authoring controls in the player's document do not exceed "
          f"{DOM_RATCHET} (target {DOM_TARGET})",
          len(in_dom) <= DOM_RATCHET,
          f"{len(in_dom)} present, downloaded and parsed though never painted: "
          + ", ".join(in_dom))

    # HTML counts too. The template shed 31,530 bytes when the overlays and
    # authoring controls came out — markup every visitor used to download — and a
    # JS-only measurement could not see any of it, while the ~700 bytes of
    # guards that MADE the removal safe showed up as a regression. Measuring one
    # half of the payload rewards moving weight across the boundary rather than
    # removing it.
    # WHAT A FULL SCREEN WEARS is no part of a first open (the quiet player, Jan 1:
    # lib/ownink.js and its sheet): the page asks for it by itself, a second and a
    # half after it is whole (lib/immersive.js early), or as a full screen opens.
    # It has a ratchet of its own, and comes after the page's load, or it is here.
    WORN = {"ownink.js": 30_500, "ownink.css": 9_300}
    worn = {k: d.pop(k) for d in (js_bytes, css_bytes) for k in list(d) if k in WORN}
    asked = pg.evaluate("() => { const n = performance.getEntriesByType('navigation')[0], r = performance.getEntriesByType('resource').filter((e) => /ownink/.test(e.name)); return [Math.round(n.loadEventEnd), ...r.map((e) => Math.round(e.startTime))]; }")
    check("what a full screen wears comes once the page is whole, and stays under its own ratchet",
          all(v <= WORN[k] for k, v in worn.items()) and all(t > asked[0] for t in asked[1:]), f"{worn}; the page whole at {asked[0]} ms, they were asked for at {asked[1:]}")

    total_html = sum(html_bytes.values())
    check(f"the player's HTML does not grow past {HTML_RATCHET:,} bytes",
          total_html and total_html <= HTML_RATCHET,
          f"{total_html:,} bytes (was 56,716 before the editor shell came out)")

    total_js = sum(js_bytes.values())
    check(f"the player's JavaScript does not grow past {BYTES_RATCHET:,} bytes "
          f"(target {BYTES_TARGET:,})",
          total_js <= BYTES_RATCHET,
          f"{total_js:,} bytes over {len(js_bytes)} files; largest: "
          + ", ".join(f"{k} {v:,}" for k, v in
                      sorted(js_bytes.items(), key=lambda kv: -kv[1])[:3]))

    # The carve, asserted directly rather than only through the byte count. A
    # byte ratchet notices the SIZE coming back; this notices the CODE coming
    # back, which is the thing that matters and which a later raise would hide.
    _player_js = (ROOT / "skribl" / "templates" / "skribl" / "skribl_player.html").read_text(encoding="utf-8")
    # This named FOUR carves in a hardcoded tuple while NINE editor_*.js
    # files existed, so editor_draft, editor_export, editor_menu, editor_post and
    # editor_tune could each have drifted back onto the player with nothing to
    # catch it — and a tenth carve would have been unguarded on the day it landed.
    # The list is read off disk instead, so the assertion covers whatever exists.
    _carves = sorted(p.name for p in (ROOT / "skribl" / "static").glob("editor_*.js"))
    _leaked = [c for c in _carves if c in _player_js]
    check(f"the player loads none of the {len(_carves)} editor-only files "
          "(the carves stay carved)",
          not _leaked,
          ("LEAKED: " + ", ".join(_leaked)) if _leaked
          else ", ".join(c[:-3] for c in _carves) + " all absent")
    _app_js = (ROOT / "skribl" / "static" / "app.js").read_text(encoding="utf-8")
    check("...and the stroke CAPTURE path has not drifted back into app.js, "
          "which the player does load",
          "function startDraw(" not in _app_js and "function endDraw(" not in _app_js,
          "startDraw/endDraw live in editor_draw.js")

    # CSS. SUPERSEDED WORDING, kept because the ratchet below still carries its
    # numbers: this used to read "the player links the WHOLE of styles.css — the
    # editor's drawers, export sheet, help panel and page bar included", and that
    # stopped being true when player.css was generated. The player links
    # player.css alone (skribl_player.html says so at the link tag), a derived
    # strict subset produced by harness/tools/cssgraph.py. What remains true is
    # the reason the measurement is here at all: none of it was measured once,
    # and it grew unnoticed while the JS came down.
    #
    # The ratchet is set at today's value, which is the POST-regression one.
    # That is deliberate and it is not an accommodation: 123,283 is where the
    # tree is, and a ratchet's job is to stop the next 3,439 bytes, not to
    # relitigate the last. The DEBT is the number beside it — 119,844 was the
    # v194 size, and getting back under it is the first repayment. The target is
    # what a player-only stylesheet would plausibly cost; like BYTES_TARGET it
    # is the honest distance, not the next cut.
    # v315 (SK312-004, owner: "yes"): CSS is served comment-stripped like the
    # JavaScript, and the ratchet moves to the SERVED size, which is what this
    # has always measured (r.body()). Target met; the ratchet now stops growth
    # from here, with a few hundred bytes of room rather than 40 KB of slack.
    # RAISED (the dock redesign, owner), for one named cost: the header's
    # frosted card became a shared material -- --glass-fill, --glass and the
    # tint tokens in :root, both themes -- because the bar, the page strip and
    # every drawer wear it too; the player's header is the same card. 29,697
    # measured.
    # RAISED (the recording header), for one named cost: +100 B, the level
    # bars' keyframes and their reduced-motion rule. The player template
    # carries a hidden #recIndicator, and cssgraph holds @keyframes and
    # media blocks it cannot prove dead. 29,850 measured.
    # RAISED (the readout on one line in any font, and centred on a phone):
    # +163 B -- the text-box trim on the clock, "plays" and Done, and the
    # phone recording header's centring, which the hidden #recIndicator
    # keeps live in the player's graph. 30,063 measured.
    # RAISED (the one pill, owner: "a on the pill"), for one named cost: +74 B
    # -- --seg-inset and --seg-pill-r in :root, which the player's .seg-slider
    # keeps live, and the forced-colours block, which cssgraph copies whole and
    # which now marks the selection on Fill / Fit / Stretch, the tray tile and
    # the dock's pill as well. 30,137 measured.
    # RAISED (the one pill's review), for one named cost: +85 B -- the
    # forced-colours rule that moves a focused selected option's edge outside
    # it (the group's one Tab stop is that option, and its selection outline
    # painted focus over), copied whole with that block. Written as one short
    # selector for the ratchet's sake; the first draft cost +154. 30,222
    # measured.
    # RAISED (Photo | Music takes the one pill), for one named cost: +57 B --
    # the media tabs' forced-colours edge, which joins that same block's three
    # rules (a forced-colours block of their own is copied whole too, and
    # costs more). 30,292 measured.
    # RAISED (gallery and library join the family), for one named cost: +28 B
    # -- --on-glass-2, the darker secondary ink inside a light glass sheet,
    # declared in the light ramp. The ramp is copied whole; declaring the token
    # on the sheet rule instead kept this number and broke verify_surfaces
    # (every neutral lives in a :root block), and a :root block of its own
    # carried its prose along and cost more. 30,320 measured.
    # RAISED (the players' one-family pass, owner: "build everything like
    # your specs"), for named costs: +1,845 B -- the More sheet and its rows
    # (the editor menu's own .menu-item rules, reused rather than drawn a
    # second time), the clock under the track, the phone rule that keeps
    # seven controls on one line at 390, and Loop's lit look moving from
    # Play's solid violet to the one pill's tint. 32,156 measured.
    # RAISED (the More card, owner: "C1 everywhere"), for named costs:
    # +1,799 B -- the card made solid with a pointer at its button, dividers,
    # the speed row, and the Pad's .seg pill rules (its track, its options and
    # the fallback tint), which the player had never needed. 33,955 measured.
    # RAISED (the owner's replay picks), for named costs: +3,279 B -- the line
    #   under the track and its row of speeds (.replay-line, .rl-*), the
    #   scrubber's bar, playhead and bubble (.rl-scrub, .rl-strip, .rl-head,
    #   .rl-bubble), and the tap-to-pause mark (.tap-paused), which the player
    #   shows now as the editors do. The More card's speed-row rules went
    #   (-4 selectors). 37,239 measured.
    # RAISED (owner: "No transitions should be jumpy. Kind transitions
    #   right"), for one named cost: +107 B -- the cross-fade between
    #   Skribl's own pages (@view-transition and its .28s ease), which both
    #   sides must ask for, so a shared link fades into the Gallery its menu
    #   opens. 37,346 measured.
    # RAISED (owner, after v324: "more space under the controls and have
    #   made with skribl on the bottom", and the brand purple kept with large
    #   words on its big buttons), for named costs: +440 B -- the app's foot
    #   room, the mark pinned to the foot, the button's 32px gap, and the
    #   19px bold words on .player-cta and the editors' big purple buttons
    #   (one rule; the player carries its own). 37,742 measured.
    # RAISED (the owner's P5, pick A), for one named cost: +103 B -- the line
    #   under the track fading while the scrubber's bubble shows, and back when
    #   the finger lifts (.rl-scrub.dragging ~ .replay-line, and the line's
    #   0.15s fade), listed live in css_live.json because nothing at rest
    #   matches it; and the bubble a layer up, since riding above a finger it
    #   is over this page's canvas, which sits at z-index 1. 37,845 measured.
    # RAISED (the clock clears the playhead, a fix found measuring the
    #   full-screen fade), for one named cost: +114 B -- in full screen the
    #   clock under the scrubber sits 6px under its bar, as on the page, clear
    #   of the playhead's ring at a drawing's end (.rl-scrub + .player-time),
    #   listed live in css_live.json because only full screen matches it.
    #   37,959 measured.
    # RAISED (the owner's "A, smart fade and yes to all"), for named costs:
    #   +2,722 B -- the band's fade on the drawing in the drawing's own
    #   colours (.player-bar.is-smart::before), the light and dark glass with
    #   their lit and hover looks, the words' light and dark ink with a faint
    #   halo, and the four --on-canvas tokens they are written in, in :root
    #   (copied whole) because verify_surfaces and verify_theme hold every
    #   neutral and every ink to a token. Listed live in css_live.json: only
    #   full screen matches them. It passes CSS_TARGET by 681 B, and the
    #   target stays. 40,681 measured.
    # RAISED (one full screen: the Gallery's and the Library's is this band,
    #   the owner's "why can't the gallery player look like the others? with
    #   the same scrubber and all?", then "All yes"), for one named cost:
    #   +73 B -- no double-tap wait on the band's buttons and its speeds
    #   (touch-action: manipulation, one rule), which the Gallery's old bar
    #   had and this band never did; Safari held each tap about 300ms and
    #   dropped the second of two quick ones. verify_jsstrip's line moves with
    #   it. 40,754 measured.
    # RAISED (the owner's yes, Q6: no shadow on any full screen), for one
    #   named cost: +71 B -- the canvas frame's ring and vignette dropped in
    #   full screen (.canvas-wrap:is(:fullscreen, .is-immersive-page)), the
    #   link page's and the Pad's own, the same frame. Listed live in
    #   css_live.json: only full screen matches it. verify_jsstrip's line
    #   moves with it. 40,825 measured.
    # RAISED (L3, Safari's Page Zoom at 150%), for one named cost: +75 B --
    #   the ⋯ menu's card and its point follow --menu-shift, so the card stays
    #   inside the window when the ⋯ wraps to mid-screen (it ran 89px off the
    #   left), and the card is never wider than the window less 16px.
    #   verify_jsstrip's line moves with it. 40,900 measured.
    # RAISED (the owner's "all yes" on the posting mock, the link page), for
    #   one named cost: +845 B -- the way back to the site that named its home
    #   (.player-home: a pill fixed at the top left, glass, its 44px tap and
    #   its hover, and on a phone the room kept clear under it; listed live in
    #   css_live.json, since only a page whose host named its home has one)
    #   and the caption a size up in the page's ink under a title a step up.
    #   verify_jsstrip's line moves with it. 41,745 measured.
    # RAISED (the posting mock's 2b B, the owner's "all yes": a long drawing's
    #   picture at once), for one named cost: +571 B -- the post's picture
    #   over the canvas wearing the frame's ring and shade at the strength
    #   that reads as the canvas's (.player-poster, its ::after, its img and
    #   its fade), and the transport unseen while it waits and rising when
    #   the drawing can play (.player-bar, one box for its four rows). Listed
    #   live in css_live.json. Spent first: the picture's own clip (the frame
    #   clips it), the four rows named three times over, and a Reduce Motion
    #   rule the page's every-element rule already made. verify_jsstrip's
    #   line moves with it. 42,316 measured.
    # RAISED (a bug fix, from the owner's own phone: a caption of long runs
    #   of letters ran off both edges of the link page), for one named cost:
    #   +25 B -- overflow-wrap on the link page's words (.player-meta, which
    #   its title and caption inherit), so a word too long for its line
    #   breaks where it must. verify_jsstrip's line moves with it. 42,341
    #   measured.
    # RAISED (the same "all yes"), for one named cost: +677 B -- the caption
    #   at two lines and open (.player-caption, .is-open), its "more"
    #   (.player-capmore: the gallery's 14px semibold accent ink, a 44px
    #   tap, its hover), and the way back's chevron (.player-cta svg).
    #   Listed live in css_live.json. verify_jsstrip's line moves with it.
    #   43,018 measured.
    # RAISED (the owner's "all yes" to A of "Text, Song and Drafts"), for one
    #   named cost: +440 B -- the Song choice's pill on the link page (.rl-song:
    #   its quiet label, its two choices as wide as their words and on one
    #   line, 14px from the speeds, and the room and words a phone under 400px
    #   wide gives up so a 320px one holds it whole). Listed live in
    #   css_live.json. verify_jsstrip's line moves with it. 43,458 measured.
    # RAISED (a bug fix: main red after #776, a choice spilling out of its
    #   pill at 320 in DejaVu Sans, which CI draws a post in), for one named
    #   cost: +57 B -- the pill wraps a whole choice to a second row where a
    #   face cannot hold it on one (flex-wrap, centred, 10px between rows).
    #   verify_jsstrip's line moves with it. 43,515 measured.
    # RAISED (the Blooby app's top edge on the link page, the owner's "all
    #   yes", Nov 16), for one named cost: +180 B -- the strip's two rules
    #   (.app-edge, and html[data-skribl-app] .app-edge: 6px of the page's own
    #   ground, fixed at the top, in the app alone), the editors' own, listed
    #   live in css_live.json since only the app shows it. Spent first: the
    #   box written as inset (-10 B, the editors' too). verify_jsstrip's line
    #   moves with it. 43,695 measured.
    # RAISED (the owner's "all yes" to "The edges", B, Nov 15, and to its part
    #   four, Nov 16: every outline the thinnest line the screen can draw),
    #   for one named cost: +1,377 B -- the link page's lines one screen pixel:
    #   --hair and --edge on every page (they were the editors' alone), the
    #   canvas's ring, the round buttons, the More card, its point (drawn
    #   1/--hair as large and scaled back) and the line between its rows, the
    #   speed chips' card, the scrubber's bubble, the x in full screen, the
    #   way back and the column's sides, each a line of --edge in its line as
    #   it looked over what it was drawn on, made solid; a state that colours
    #   an edge steps its line aside. Spent first: the solid lines written
    #   once, each theme setting only their strength (--hl, --hls), which
    #   also lets Increase Contrast strengthen them as it does the hairlines
    #   (151 B under a pair per theme); shadows with no blur written without
    #   it. verify_jsstrip's line moves with it. 45,072 measured.
    # RAISED (the owner's "Yes to all" to "Just a Border" in the editors, Nov
    #   16: a second button and every switch's track tinted, as the site's),
    #   for one named cost: +193 B -- the second button's tint and its hover,
    #   both themes (--btn2-bg, --btn2-hover), copied with the token block
    #   whole (the player's own switches keep their grey). Spent first: How
    #   it works' well written in its one rule, not as a token (-73 B).
    #   verify_jsstrip's line moves with it. 45,265 measured.
    # RAISED (the owner's "All yes" to "No dinge", Nov 16: one lilac, solid;
    #   lilac wells, counts and placeholders; clear glass; off at full
    #   strength), for one named cost: +81 B -- the tokens those are written
    #   in, both themes, copied with the token blocks whole: --chip-glass,
    #   --chip-line and --chip-lift, --off-ink, --tip-well, --count-fill and
    #   --draw-wait (verify_surfaces and verify_theme: a neutral or an ink in
    #   the chrome is a token). Spent first: four tokens nothing read any
    #   more (--surface-well-2, --text-brightest, --text-strong-2, and the old
    #   grey glass's --line-rgb: -266 B) and the light theme's new tokens
    #   written without the column's padding (the stripper keeps it).
    #   verify_jsstrip's line moves with it. 45,346 measured.
    # RAISED (the owner's "All yes" to No dinge's last round, Nov 17: the
    #   player's round buttons the second button's lilac, a lit toggle among
    #   them the pressed look, the scrub's track the lilac on the page), for
    #   one named cost: +259 B on the line, 270 B over the 45,335 the
    #   editors' leftovers left -- the pressed look's fill and ring, both
    #   themes (--press-fill, --press-ring), copied with the token blocks
    #   whole; its ring on Loop; the round buttons' one-pixel line mixed over
    #   the lilac, not the grey, so Increase Contrast still strengthens it
    #   (verify_linkpage); and full screen's scrubber keeping its wash, where
    #   it lies over the drawing (a rule of its own, on the scrubber: on its
    #   frame's track it also took Flip's line). Spent first: the border the
    #   lit button repeated from its base. verify_jsstrip's line moves with
    #   it. 45,605 measured.
    # LOWERED (the owner's "yes on all dinge" to No dinge, the last four, Nov
    #   18): -59 B. The Play pill the second button's lilac, its grey wash and
    #   the edges round it gone, the phone's Play one rule for both editors;
    #   the dark glass violet; full screen's x joining the bar's glass rules,
    #   one more selector in each, which the lilac's shorter values paid for.
    #   verify_jsstrip's line moves with it. 45,546 measured.
    # RAISED (the owner's "All yes" to the colour audit's choices, Nov 21),
    #   for two named costs: +426 B -- a step of --hair for each density
    #   between 1x, 2x and 3x (choice 1: a 1px-scaled line one sharp screen
    #   pixel on a Windows screen at 125, 150 or 175% and on 2.625 and 2.75x
    #   phones, where it was two soft ones), copied with the body's rule; and
    #   +97 B net -- the second ink's four other names and the violet's four
    #   roles pointing at the one (choice 10: var() where a colour was written
    #   out), with the letters' thinning gone (choice 8: -35 B). Nothing to
    #   spend first: the player keeps the token blocks whole by design.
    #   verify_jsstrip's line moves with it. 45,955 measured.
    # RAISED (a bug of its own, found making the chosen-word mock, Nov 21):
    #   +58 B -- a button, a field and a choice take the page's font (the
    #   body's family does not reach them by itself, and the player's Play,
    #   Loop and More were in the browser's own button font). One rule, the
    #   selector listed live. Nothing to spend first. verify_jsstrip's line
    #   moves with it. 46,013 measured.
    # RAISED (a bug of its own, the owner's iPhone, Nov 22): +197 B -- a held
    #   finger selects no control (a finger held by Make on the site, and in
    #   the Pad's Text drawer, brought up the text-selection handles): every
    #   button, switch, tab and label takes no selection and no press-and-hold
    #   callout, the player's Play pill on a post among them. One rule, its
    #   selectors listed live already. Nothing to spend first. verify_jsstrip's
    #   line moves with it. 46,210 measured.
    # RAISED (Blooby on screen, Skribl in the code: item 15 of "totally
    #   integrated", the owner's yes, Dec 13: "made with blooby."): +209 B --
    #   a host's own mark at a drawing's foot, at the signature's scale there
    #   and hung below the line as at the top, one rule, its selector listed
    #   live. Spent first: one rule for whatever mark the host gives, not two
    #   (+281 B before). verify_jsstrip's line moves with it. 46,419 measured.
    # RAISED (the owner's pick of the header mock, Dec 19, "PAD and FLIP in a
    #   box"): +64 B -- the palest lilac of the mode's box as a token
    #   (--accent-fill-lilac, in both themes' blocks: a near-grey must be a
    #   :root token, verify_surfaces, and say its light value, verify_theme),
    #   which the player keeps with every token though it paints none of it:
    #   the token blocks are whole by design. Nothing to spend first (no :root
    #   token goes unused). verify_jsstrip's line moves with it. 46,489
    #   measured.
    # GIVEN BACK (the owner's pick of Dec 23, the mode's word on a tab on the
    #   paper): -284 B -- the box's lilac token, which nothing wears now, and
    #   the mode's old word beside the mark (.brand-tag, which the player kept
    #   and never showed). The tab's own rules are the editors' alone: its fade
    #   is written without a media block of its own, so none of it ships here.
    #   verify_jsstrip's line moves with it. 46,205 measured.
    # THE OWNER'S PHONE TURNED SIDEWAYS (Dec 23: "Turning the phone sideways then
    #   back messes it up"): +41 B -- one line that tells an iPhone the page's
    #   words are the size they were drawn (-webkit-text-size-adjust), which the
    #   site's pages always said and the editors and this player never did.
    #   verify_jsstrip's line moves with it. 46,246 measured.
    CSS_RATCHET, CSS_WAS, CSS_TARGET = 46_246, 119_844, 40_000
    total_css = sum(css_bytes.values())
    check(f"the player's CSS does not grow past {CSS_RATCHET:,} bytes "
          f"(was {CSS_WAS:,} at v194; target {CSS_TARGET:,})",
          total_css and total_css <= CSS_RATCHET,
          f"{total_css:,} bytes over {len(css_bytes)} files: "
          + ", ".join(f"{k} {v:,}" for k, v in
                      sorted(css_bytes.items(), key=lambda kv: -kv[1])))

    # The number this project quotes as "what a visitor downloads" has been
    # JS + HTML. It is short by every byte of the line above.
    _wire = sum(v for k, v in wire_bytes.items()
                if k.endswith((".js", ".css")) or "text/html" in k)
    check("the whole player payload is accounted for, not two thirds of it",
          bool(total_css and total_js and total_html),
          f"source: JS {total_js:,} + HTML {total_html:,} + CSS {total_css:,} = "
          f"{total_js + total_html + total_css:,} B; on the wire (gzip) "
          f"{_wire:,} B — quote the second only as 'downloaded', never as "
          f"'the player's JavaScript'")

    # ------------------------------------------------------------------
    # FULL SCREEN ON THE SHARED LINK, and the parity question behind it.
    #
    # Reported: "shouldn't there be a full screen on this player too? why do the
    # players not share the same functions?" The profile stage has had it since
    # v304; /s/<id>, the page somebody is actually SENT, had not.
    #
    # DRIVEN, NOT READ. The markup being present proves nothing -- the control
    # is hidden until app.js confirms the API exists, so a button that renders
    # and does nothing would satisfy any assertion about the DOM. Headless
    # Chromium does honour requestFullscreen from a click (checked before this
    # was written), so the state is asserted from document.fullscreenElement.
    _EXIT_VISIBILITY = """() => {
        const e = document.getElementById('playerFullExit');
        if (!e) return 'ABSENT';
        const r = e.getBoundingClientRect();
        return (r.width > 0 && r.height > 0) ? 'VISIBLE' : 'HIDDEN';
    }"""
    print("\nFULL SCREEN — the link people share has the control the stage has")
    _fp = b.new_page(viewport={"width": 1200, "height": 900})
    _fp.goto(link, wait_until="load")
    # Three rows below read this page -- the full-screen control, the nib on
    # its stroke, the bead through a resize -- and all three went red against a
    # slow API on the 1200ms guess that used to stand here, reporting a missing
    # button and a nib with no size as though the player had lost them. The
    # settle that follows is still a settle; it now starts from a defined zero.
    await_player(_fp, what="the shared link's player")
    _fp.wait_for_timeout(1200)

    _api = _fp.evaluate("() => !!document.fullscreenEnabled")
    check("precondition: this browser offers the Fullscreen API at all",
          _api, "without it the control is correctly hidden and the rows below "
                "would be asserting the wrong thing")
    _shown = _fp.evaluate("() => { const b = document.getElementById('playerFullBtn');"
                          " return b ? !b.hidden : 'NO BUTTON'; }")
    check("the player offers a full screen control when the API is there",
          _shown is True, str(_shown))

    # THE ARM THAT WAS MISSING, and its absence shipped. The exit control is
    # asserted VISIBLE inside full screen further down; nothing checked it is
    # INVISIBLE outside it, so `.full-exit` tying with `.player-btn` on
    # specificity -- and losing, because .player-btn comes 185 lines later in
    # the sheet -- put a close button on the player at all times. The owner saw
    # it before any assertion did. One arm of a two-state control is not a pin.
    _exit_at_rest = _fp.evaluate(_EXIT_VISIBILITY)
    check("...and the way OUT of full screen is not on screen until you are in it",
          _exit_at_rest == "HIDDEN",
          f"{_exit_at_rest} — a close control on a page with nothing to close "
          f"is what a specificity tie with .player-btn produced")
    _NIB_ON_INK_SRC = """() => {
            const c = document.querySelector('.canvas-wrap > canvas');
            const n = document.querySelector('.player-nib');
            if (!c || !n || n.hidden) return { missing: true };
            const cr = c.getBoundingClientRect(), nr = n.getBoundingClientRect();
            const cx = nr.left + nr.width / 2, cy = nr.top + nr.height / 2;
            const inside = cx >= cr.left && cx <= cr.right
                        && cy >= cr.top && cy <= cr.bottom;
            const out = { inside: inside, nib: Math.round(nr.width),
                          canvas: [Math.round(cr.width), Math.round(cr.height)] };
            if (!inside) return out;
            const bx = Math.round((cx - cr.left) / cr.width * c.width);
            const by = Math.round((cy - cr.top) / cr.height * c.height);
            const r = Math.max(4, Math.round(c.width / cr.width * 5));
            const x0 = Math.max(0, bx - r), y0 = Math.max(0, by - r);
            const w = Math.min(c.width - x0, r * 2), h = Math.min(c.height - y0, r * 2);
            let best = 0;
            try {
              const d = c.getContext('2d').getImageData(x0, y0, w, h).data;
              for (let i = 0; i < d.length; i += 4) {
                const v = Math.min(d[i], d[i + 1], d[i + 2]) * (d[i + 3] / 255);
                if (v > best) best = v;
              }
            } catch (e) { out.err = String(e); return out; }
            out.ink = Math.round(best);
            return out; }"""

    _rest = _fp.evaluate("""
        () => { const c = document.querySelector('.canvas-wrap > canvas');
                if (!c) return {w: 0, h: 0};
                const r = c.getBoundingClientRect();
                return {w: Math.round(r.width), h: Math.round(r.height)}; }""")
    _rest_w, _rest_h = _rest["w"], _rest["h"]
    check("precondition: the canvas has a measurable size in the page",
          _rest_w > 0 and _rest_h > 0,
          f"{_rest} — the growth assertion below needs a size to grow from")
    # THE NIB AT REST, AND THAT IT IS ON ITS LINE HERE TOO. Both arms of the
    # full-screen pair below need this one: the size, to say full screen's is
    # bigger, and the ink, to say the probe can tell a nib that is on its
    # stroke from one that is not. Without the second arm the row in full
    # screen could go red for a probe that never finds ink anywhere.
    _fp.evaluate("() => { const b = document.getElementById('playerPlayBtn');"
                 " if (b) b.click(); }")
    # A STATE, NOT A DELAY: the replay lasts about a second and a half (Pad
    # caps each recorded gap at 50ms), so wait for the nib to be on its stroke
    # rather than guessing when it will be; on a timeout, sample for the report.
    try:
        _NIB_REST_STATE = _fp.wait_for_function(
            f"() => {{ const s = ({_NIB_ON_INK_SRC})(); "
            f"return (s && s.inside && s.ink > 120 && s.nib > 0) ? s : null; }}",
            timeout=6000).json_value()
    except PWTimeout:
        _NIB_REST_STATE = _fp.evaluate(_NIB_ON_INK_SRC)
    _NIB_REST = _NIB_REST_STATE.get("nib") or 0
    check("the nib rides its stroke in the page, at the page's scale",
          _NIB_REST_STATE.get("inside") and _NIB_REST_STATE.get("ink", 0) > 120
          and _NIB_REST > 0,
          f"{_NIB_REST_STATE} — the known-good arm: if this cannot find ink "
          f"under a correctly placed nib, the full-screen row below is "
          f"measuring the probe and not the player")
    # ---- A SIZE IN THE PEN ------------------------------------------------
    #
    # A nib is the tip of a pen, so its size is the PEN's size as rendered:
    # `p.size * s` is how wide the stroke comes out on this screen, and a
    # little over that is a tip leading its own line. The owner's own measure,
    # after three laws that each answered the last screenshot and not the one
    # before it: "the way it was before all this was fine. The nib was
    # slightly bigger than pen size with a halo."
    #
    # ONE PEN AND TWO WIDTHS IS WHAT THIS SURFACE CAN OFFER, so the law reduces
    # here to "the bead is proportional to the rendered stroke" -- with the pen
    # held constant, that is proportional to the scale. The other half of the
    # law, that it reads the PEN and not only the scale, needs two pens on one
    # drawing and is pinned in verify_gallery, where a card can carry both.
    #
    # Measured across 390 and 1180 rather than across full screen: between the
    # page and a screen the scale moves by about a quarter, and at that range
    # rounding to whole pixels swamps the difference between one law and
    # another -- a linearly scaled bead came out at 1.24x against 1.25x once
    # and went green on a law that had just been rejected.
    _NIB_AT = """() => {
        const c = document.querySelector('.canvas-wrap > canvas');
        const n = document.querySelector('.player-nib');
        if (!c || !n || n.hidden) return { missing: true };
        return { nib: +n.getBoundingClientRect().width.toFixed(2),
                 draw: +c.getBoundingClientRect().width.toFixed(2) }; }"""
    # ONE REPLAY PER SIZE. The nib's width depends on the pen and the scale,
    # not on where in the drawing it is, so each size gets its own replay and
    # its own wait for the nib to show. Resizing twice inside ONE replay needed
    # that replay to outlast two resizes, and at ~1.5s it did not always.
    def _nib_at(width, height):
        _fp.set_viewport_size({"width": width, "height": height})
        _fp.wait_for_timeout(300)                      # let the resize land
        # Restart, not Play: Play toggles, and a replay still running from the
        # step before would be PAUSED by it rather than started.
        _fp.evaluate("() => { const b = document.getElementById('playerRestartBtn');"
                     " if (b) b.click(); }")
        try:
            return _fp.wait_for_function(
                f"() => {{ const s = ({_NIB_AT})(); return (s.missing || !s.nib) ? null : s; }}",
                timeout=6000).json_value()
        except PWTimeout:
            return _fp.evaluate(_NIB_AT)
    _small = _nib_at(390, 844)
    # 980 tall, not 900: the precondition below wants the drawing to grow by
    # half again, and on a desk the drawing gets the height the chrome leaves.
    # The replay picks added the line under the track and a taller scrubber,
    # and at 900 the drawing grew 1.47x -- the law held (the bead 1.46x) and
    # the precondition did not. The law is the assertion; the height is room.
    _big = _nib_at(1180, 980)
    _fp.evaluate("() => { const b = document.getElementById('playerPlayBtn');"
                 " if (b) b.click(); }")
    _fp.wait_for_timeout(200)
    _gn = (_big.get("nib") or 0) / (_small.get("nib") or 1)
    _gd = (_big.get("draw") or 0) / (_small.get("draw") or 1)
    check("the bead tracks the stroke as the drawing is resized",
          not _small.get("missing") and not _big.get("missing")
          and _gd > 1.5 and abs(_gn - _gd) < 0.12,
          f"the bead grew {_gn:.2f}x while the drawing grew {_gd:.2f}x "
          f"({_small.get('nib')}px to {_big.get('nib')}px) \u2014 with the pen "
          f"held constant the stroke grows exactly as the drawing does, so the "
          f"bead has to as well; at 1.00 it is pinned in CSS, and anything "
          f"between is a law that reads the scale through a filter of its own")

    _fp.evaluate("() => { const b = document.getElementById('playerPlayBtn');"
                 " if (b) b.click(); }")
    _fp.wait_for_timeout(200)
    if _shown is True:
        browsing.full_ready(_fp)
        _fp.click("#playerFullBtn")
        _fp.wait_for_timeout(700)
        _on = _fp.evaluate("""() => ({
            wrap: document.fullscreenElement === document.querySelector('.canvas-wrap'),
            pressed: document.getElementById('playerFullBtn').getAttribute('aria-pressed'),
            label: document.getElementById('playerFullBtn').getAttribute('aria-label')})""")
        check("...and pressing it puts the DRAWING full screen, not the page",
              _on["wrap"],
              f"{_on} — the canvas wrapper is the element that should fill the "
              f"screen; fullscreening the document would bring the chrome too")
        check("...and the control says so, for a screen reader too",
              _on["pressed"] == "true" and _on["label"] == "Leave full screen",
              str(_on))
        # THE EXIT IS ASSERTED BEFORE IT IS USED, because a missing one must
        # FAIL and not CRASH. Clicking it straight away made the suite die on a
        # 30s Playwright timeout with no summary at all -- a mutation that
        # removes the control could then be read as a broken harness rather
        # than as the defect it is. Asking whether it is on screen first turns
        # that into one named red line.
        _exit_seen = _fp.evaluate(_EXIT_VISIBILITY)
        check("...and a way OUT is on screen while full screen, not just Escape",
              _exit_seen == "VISIBLE",
              f"{_exit_seen} — only the fullscreened subtree renders, so the "
              f"transport row is gone; without a control inside it the only "
              f"exit is a key some devices do not have")

        # AND THE DRAWING IS ACTUALLY BIGGER, which is the entire point and is
        # the arm the first version of this block did not have. Every assertion
        # above passes on a player whose canvas stays exactly the size it had in
        # the page: the wrapper fills the screen (the UA's `:fullscreen` rule
        # sets width/height to 100% with !important), the exit control appears,
        # aria-pressed flips -- and the drawing sits at its page size in the
        # middle of a black field. layoutPlayerCanvas() measured `.app`, whose
        # max-width is 720px, and capped the scale at 1:1; it runs again on
        # fullscreenchange, so its INLINE width beat the stylesheet's
        # `.canvas-wrap:fullscreen > canvas { width: auto }` every time and that
        # rule never applied at all.
        #
        # MEASURED AGAINST THE AT-REST SIZE rather than a constant: the
        # fixture's authored shape and the viewport decide the number, and the
        # defect's signature is precisely "the same width as at rest".
        _sz = _fp.evaluate("""
            () => { const c = document.querySelector('.canvas-wrap > canvas');
                    const w = document.querySelector('.canvas-wrap');
                    if (!c || !w) return {w: 0, h: 0, vw: 0, vh: 0, ww: 0, wh: 0};
                    const r = c.getBoundingClientRect(), q = w.getBoundingClientRect();
                    const d = document.documentElement;
                    return {w: Math.round(r.width), h: Math.round(r.height),
                            ww: Math.round(q.width), wh: Math.round(q.height),
                            vw: d.clientWidth, vh: d.clientHeight,
                            iw: window.innerWidth, ih: window.innerHeight}; }""")
        # MEASURED AGAINST clientWidth/clientHeight, NOT innerWidth. The first
        # version of this row used window.innerWidth and read 1180 against
        # 1200: innerWidth counts the scrollbar of the document still laid out
        # behind the top layer, and the fullscreen element's containing block
        # does not. 20px of nothing. The same mistake was live one line below,
        # where the scale branch divided by innerWidth; it measures the
        # wrapper's own box now, which is what layoutEditorCanvas does too.
        #
        # THE WRAPPER FIRST, because it is the element that went fullscreen and
        # because the rows below are about the drawing inside it. Measured
        # rather than assumed: the Fullscreen spec's UA stylesheet sizes the
        # top-layer element with `width: 100% !important`, which outranks both
        # styles.css's `.canvas-wrap:fullscreen { width: 100vw }` and the
        # inline width layoutPlayerCanvas writes. Those declarations therefore
        # say what the UA already says; they are kept as belt and braces for an
        # engine that does not apply the spec'd rule, and this row is what
        # would notice if no layer supplied it.
        check("...and the wrapper that went full screen IS the screen",
              _sz["ww"] >= _sz["vw"] - 2 and _sz["wh"] >= _sz["vh"] - 2,
              f"wrapper {_sz['ww']}x{_sz['wh']} in a {_sz['vw']}x{_sz['vh']} "
              f"screen (innerWidth {_sz['iw']}) — the element in the top "
              f"layer has to fill it before anything inside it can")
        check("...and the drawing FILLS the screen rather than staying page-sized",
              _rest_w and _sz["w"] >= _rest_w * 1.25,
              f"full screen {_sz['w']}x{_sz['h']} in a {_sz['vw']}x{_sz['vh']} "
              f"screen, against {_rest_w}x{_rest_h} in the page — a canvas that "
              f"does not grow is a black border, not a full screen")
        check("...and it keeps the authored shape while it does",
              bool(_rest_w) and bool(_sz["h"])
              and abs((_sz["w"] / _sz["h"]) - (_rest_w / _rest_h)) < 0.02,
              f"{_sz['w']}x{_sz['h']} against the authored "
              f"{_rest_w}x{_rest_h} — filling the screen by stretching is the "
              f"v305 in-post defect reappearing on another surface")

        # ---- AND THERE IS SOMETHING TO PRESS ---------------------------
        #
        # Only the top-layer subtree renders. The transport lives in
        # .player-shell, BELOW the wrapper that goes full screen, so pressing
        # the control gave a drawing, a close button and nothing else -- which
        # is what a screenshot showed. #playerBar is moved into the wrapper
        # on the way in and back on the way out.
        #
        # ASKED AS WHAT IS PAINTED. Every one of these controls exists in the
        # document at all times and has a perfectly good rect whether or not it
        # is in the rendered subtree; `elementFromPoint` at the middle of the
        # play button is the only form of the question that a control outside
        # the top layer fails.
        _bar = _fp.evaluate("""() => {
            const w = document.querySelector('.canvas-wrap');
            const b = document.getElementById('playerBar');
            const c = document.querySelector('.canvas-wrap > canvas');
            if (!w || !b || !c) return { missing: true };
            const play = document.querySelector('.own-go') || document.getElementById('playerPlayBtn');
            const br = b.getBoundingClientRect(), cr = c.getBoundingClientRect();
            const pr = play.getBoundingClientRect();
            const hit = document.elementFromPoint(pr.left + pr.width / 2,
                                                  pr.top + pr.height / 2);
            /* BOXES, NOT `display`: the three ways off live inside the ⋯
               menu, and a child of a `display: none` parent keeps its own
               computed display -- so asking each for `none` reads the menu's
               standing down as all three still shown. */
            const boxes = id => { const e = document.getElementById(id);
                                  return e ? e.getClientRects().length : 'absent'; };
            return { inWrap: w.contains(b),
                     painted: !!(hit && play.contains(hit)),
                     barH: Math.round(br.height),
                     band: Math.round(parseFloat(getComputedStyle(w).paddingBottom) || 0),
                     overlap: Math.round(Math.max(0, cr.bottom - br.top)),
                     more: boxes('playerMoreBtn'), share: boxes('playerShareBtn'),
                     copy: boxes('playerCopyBtn'), gallery: boxes('playerGalleryLink') }; }""")
        check("...and the transport came with it, painted and pressable",
              not _bar.get("missing") and _bar["inWrap"] and _bar["painted"],
              f"{_bar} \u2014 a control outside the fullscreened subtree keeps its "
              f"rect and loses its pixels, so this asks what is under the "
              f"pointer rather than where the box is")
        # NOTHING IS KEPT UNDER THE DRAWING FOR IT. The wrapper used to reserve
        # the bar's measured height as a band (the Gallery's pug, whose feet
        # were behind the controls); the owner's picks for every full screen
        # put the controls away while a drawing plays instead, so the drawing
        # has the whole screen and the bar lies over its foot while it is up.
        # The stepping back itself is verify_fullfade's.
        check("...lying over the drawing's foot, with no band kept under the drawing for it",
              not _bar.get("missing") and _bar["barH"] > 20 and _bar["band"] == 0,
              f"{_bar} \u2014 a band under the drawing is the reservation the "
              f"fade replaced: the drawing would stop short of the screen")
        # THE \u22ef WITH THEM. Share, Copy link and Gallery moved into the \u22ef menu,
        # and the rule that stood them down still named the three, so the \u22ef
        # stayed on screen in full screen and opened an empty sliver of a menu
        # over the drawing -- a control that does nothing. This row asked for
        # the three to be `display: none` and was green the whole time.
        check("...and the ways OFF this drawing stand down while it fills the "
              "screen, the \u22ef that holds them included",
              not _bar.get("missing") and _bar["more"] == 0
              and _bar["share"] == 0 and _bar["copy"] == 0 and _bar["gallery"] == 0,
              f"{_bar} \u2014 Share, Copy link and Gallery all take a person "
              f"somewhere else, which is the one thing full screen is not for; "
              f"a \u22ef left on screen opens a menu with nothing in it")

        # ---- THE NIB RIDES ITS OWN LINE --------------------------------
        #
        # showNibAtIndex measured canvasWrap, on the premise stated above it
        # that layoutPlayerCanvas sizes the wrapper to the fitted display rect.
        # True on the page. False here: the Fullscreen UA sheet forces the
        # top-layer element to `width: 100% !important`, so the wrapper is the
        # whole screen and the canvas is centred inside it -- the bead was
        # scaled by the screen's width over the drawing's and placed from the
        # screen's corner, and rode hundreds of pixels from its own stroke.
        #
        # ASKED OF THE PIXELS UNDER IT, not of its coordinates. A rect says
        # where a box is; whether the nib is ON the line is a question only the
        # bitmap can answer, and the bitmap is what a person is looking at.
        # The fixture draws white on a dark ground, so "is there ink here" is a
        # brightness sample in a small neighbourhood -- small enough that being
        # a nib's width off still fails it.
        _fp.evaluate("() => { const b = document.getElementById('playerPlayBtn');"
                     " if (b) b.click(); }")
        _fp.wait_for_timeout(900)
        _nib_fs = _fp.evaluate(_NIB_ON_INK_SRC)
        check("...and the nib is drawn ON the stroke it is leading",
              not _nib_fs.get("missing") and _nib_fs["inside"]
              and _nib_fs.get("ink", 0) > 120,
              f"{_nib_fs} \u2014 the bead is placed from the wrapper's corner and "
              f"scaled by its width; in full screen the wrapper is the screen "
              f"and the canvas is centred in it, so both were wrong at once")

        # EXITED THROUGH THAT CONTROL, and
        # getting here took two wrong turns worth recording. Escape first:
        # that is handled by the BROWSER's fullscreen chrome, which a headless
        # run does not have, so the page never saw it. Then the transport
        # button again -- which TIMED OUT, and the timeout was the product
        # telling the truth: only the fullscreened subtree renders, so the
        # whole control row, including the button that got you here, is off
        # screen. There was no way out but a key. That is what #playerFullExit
        # is for, and this line is what would have caught its absence.
        if _exit_seen == "VISIBLE":
            _fp.click("#playerFullExit")
        else:                      # fall back so the REST of the run survives
            _fp.evaluate("() => document.exitFullscreen && document.exitFullscreen()")
        _fp.wait_for_timeout(700)
        _off = _fp.evaluate("""() => ({
            fs: !!document.fullscreenElement,
            pressed: document.getElementById('playerFullBtn').getAttribute('aria-pressed')})""")
        check("...and leaving it returns the control to its resting state",
              not _off["fs"] and _off["pressed"] == "false", str(_off))
    _fp.close()

    # ------------------------------------------------------------------
    # FULL SCREEN ON AN IPHONE, which is where it was missing.
    #
    # Owner, from a shared link on the phone: "why is there no full screen
    # available on link player?" iOS Safari has the Fullscreen API for <video>
    # and nothing else, so the control above was correctly hidden there, and
    # the phone, where a drawing is smallest, had no way to make it bigger. The
    # Gallery and the Library had the same gap and closed it with
    # lib/immersive.js; this page uses the same module, which pins the wrapper
    # over the screen as a CSS state where the API is missing or refuses.
    #
    # THE API IS TAKEN AWAY BY AN INIT SCRIPT, the only way to reach the
    # phone's path from a browser that has one (verify_library does the same).
    # There is no WebKit here, so what iPhone Safari itself makes of the page
    # is not tested; every behaviour the stand-in is responsible for is.
    print("\nFULL SCREEN ON AN IPHONE — the same link, with no Fullscreen API")
    _ictx = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True,
                          has_touch=True, device_scale_factor=3)
    _ip = _ictx.new_page()
    _ip.add_init_script("""
      try { Object.defineProperty(document, 'fullscreenEnabled',
        { configurable: true, get: function () { return false; } }); } catch (e) {}
      try { Object.defineProperty(document, 'webkitFullscreenEnabled',
        { configurable: true, get: function () { return false; } }); } catch (e) {}
      try { delete Element.prototype.requestFullscreen; } catch (e) {}
      try { delete Element.prototype.webkitRequestFullscreen; } catch (e) {}
    """)
    _ip.goto(link, wait_until="load")
    await_player(_ip, what="the shared link's player on a phone with no Fullscreen API")
    _ip.wait_for_timeout(1200)
    _i_rest = _ip.evaluate("""() => {
        const w = document.querySelector('.canvas-wrap'), r = w.getBoundingClientRect();
        const b = document.getElementById('playerFullBtn');
        return { api: !!(document.fullscreenEnabled || document.webkitFullscreenEnabled
                         || Element.prototype.requestFullscreen),
                 offered: !!(b && !b.hidden),
                 wrap: [r.left, r.top, r.width, r.height].map(Math.round) }; }""")
    check("the simulation is real: this page believes it has no Fullscreen API",
          _i_rest["api"] is False,
          f"{_i_rest} — with the API present this block tests the path the "
          f"desk block above already covers")
    check("...and the shared link still OFFERS full screen",
          _i_rest["offered"] is True,
          f"{_i_rest} — hidden here is the owner's 'why is there no full "
          f"screen available on link player?', from an iPhone")
    if _i_rest["offered"] is True:
        browsing.full_ready(_ip)
        _ip.tap("#playerFullBtn")
        _ip.wait_for_timeout(700)
        _i_on = _ip.evaluate("""() => {
            const w = document.querySelector('.canvas-wrap'), c = w.querySelector('canvas');
            const bar = document.getElementById('playerBar');
            const r = w.getBoundingClientRect(), cr = c.getBoundingClientRect(),
                  br = bar.getBoundingClientRect();
            const vw = document.documentElement.clientWidth, vh = window.innerHeight;
            /* PAINTED ON TOP, asked of whatever owns the pixel at each corner:
               a wrapper with the right rect under the page's own column would
               pass any question about coordinates. */
            const mine = (x, y) => { const e = document.elementFromPoint(x, y);
                                     return !!(e && w.contains(e)); };
            const hits = s => { const e = document.querySelector(s);
                if (!e) return false;
                const q = e.getBoundingClientRect();
                const h = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
                return !!(h && e.contains(h)); };
            const dpr = window.devicePixelRatio || 1;
            const aw = c.width / dpr, ah = c.height / dpr;
            const band = parseFloat(getComputedStyle(w).paddingBottom) || 0;
            const btn = document.getElementById('playerFullBtn');
            return { wrap: [r.left, r.top, r.width, r.height].map(Math.round), vw: vw, vh: vh,
                     corners: [mine(1, 1), mine(vw - 2, 1), mine(1, vh - 2), mine(vw - 2, vh - 2)],
                     canvas: [cr.width, cr.height].map(Math.round),
                     fit: Math.round(Math.min(vw / aw, (vh - band) / ah) * aw),
                     shape: [aw, ah], band: Math.round(band),
                     overlap: Math.round(Math.max(0, cr.bottom - br.top)),
                     inWrap: w.contains(bar), play: hits('.own-go'),      // (the quiet player's, lib/ownink.js)
                     exit: hits('#playerFullExit'),
                     more: document.getElementById('playerMoreBtn').getClientRects().length,
                     pressed: btn.getAttribute('aria-pressed'),
                     label: btn.getAttribute('aria-label') }; }""")
        check("...and pressing it lays the drawing over the whole screen, "
              "painted on top of the page",
              _i_on["wrap"][:2] == [0, 0] and abs(_i_on["wrap"][2] - _i_on["vw"]) <= 1
              and abs(_i_on["wrap"][3] - _i_on["vh"]) <= 1 and all(_i_on["corners"]),
              f"{_i_on} — the stand-in pins itself; the page writes an inline "
              f"size on this box, which the real API's UA rule overrides and a "
              f"class does not unless it says !important")
        check("...the drawing as big as the screen lets it be, in its own shape",
              abs(_i_on["canvas"][0] - _i_on["fit"]) <= 1 and _i_on["canvas"][1] > 0
              and abs(_i_on["canvas"][0] / _i_on["canvas"][1]
                      - _i_on["shape"][0] / _i_on["shape"][1]) < 0.02,
              f"{_i_on} — the fit is the smaller of the screen's width and "
              f"its height, at the authored shape")
        check("...with the transport on it, painted and pressable, and no band kept under the drawing",
              _i_on["inWrap"] and _i_on["play"] and _i_on["band"] == 0, str(_i_on))
        check("...the way out on screen, the ⋯ standing down, and the "
              "control saying where it is",
              _i_on["exit"] and _i_on["more"] == 0 and _i_on["pressed"] == "true"
              and _i_on["label"] == "Leave full screen", str(_i_on))

        # THE PAGE BEHIND DOES NOT MOVE, asked by scrolling it. This page is
        # exactly a screen tall, so a wheel would move nothing with or without
        # the lock and the row would pass for the wrong reason; a tall block
        # goes under the drawing first, so there IS a page to scroll. With the
        # lock taken off, the same wheel moved it 600px (measured while writing
        # this row).
        _ip.evaluate("() => { const d = document.createElement('div'); d.id = '__tall';"
                     " d.style.height = '2400px'; document.body.appendChild(d); }")
        _ip.mouse.move(_i_on["vw"] / 2, _i_on["vh"] / 3)
        _ip.mouse.wheel(0, 600)
        _ip.wait_for_timeout(400)
        _i_scroll = _ip.evaluate("() => { const y = Math.round(window.scrollY);"
                                 " document.getElementById('__tall').remove();"
                                 " window.scrollTo(0, 0); return y; }")
        check("...and the page behind it does not scroll",
              _i_scroll == 0,
              f"a wheel over the drawing moved the page behind it {_i_scroll}px "
              f"— somebody else's page sliding past under a full-screen drawing")

        # A MISSING ✕ MUST FAIL, NOT CRASH, for the reason the desk block
        # gives: tapping a control that is not on screen is a 30s timeout and
        # a run with no summary. Its absence is already a red row above.
        if _i_on["exit"]:
            _ip.tap("#playerFullExit")
        else:                      # fall back so the REST of the run survives
            _ip.evaluate("() => document.getElementById('playerFullExit').click()")
        _ip.wait_for_timeout(700)
        _i_off = _ip.evaluate("""() => {
            const w = document.querySelector('.canvas-wrap'), r = w.getBoundingClientRect();
            const bar = document.getElementById('playerBar');
            return { wrap: [r.left, r.top, r.width, r.height].map(Math.round),
                     pinned: w.classList.contains('is-immersive-page'),
                     locked: document.documentElement.classList.contains('skribl-immersive'),
                     home: bar.parentElement ? bar.parentElement.id : null,
                     pressed: document.getElementById('playerFullBtn').getAttribute('aria-pressed') }; }""")
        check("...and the ✕ puts everything back where it was",
              all(abs(a - b_) <= 1 for a, b_ in zip(_i_off["wrap"], _i_rest["wrap"]))
              and not _i_off["pinned"] and not _i_off["locked"]
              and _i_off["home"] == "playerShell" and _i_off["pressed"] == "false",
              f"{_i_off} against {_i_rest['wrap']} at rest")

        # AND ESCAPE, for the desk this path also serves (a frame that refuses
        # the API). A browser leaves real full screen on Escape by itself;
        # nothing leaves this one unless the module does.
        browsing.full_ready(_ip)
        _ip.tap("#playerFullBtn")
        _ip.wait_for_timeout(500)
        _ip.keyboard.press("Escape")
        _ip.wait_for_timeout(400)
        _i_esc = _ip.evaluate("() => [document.querySelector('.canvas-wrap').classList"
                              ".contains('is-immersive-page'), document.getElementById"
                              "('playerFullBtn').getAttribute('aria-pressed')]")
        check("...and Escape leaves it too", _i_esc == [False, "false"], str(_i_esc))
    _ictx.close()

    # THE EDITOR RUNS THIS PLAYER TOO, and it does not have the way out.
    #
    # _skribl_player_controls.html is included by skribl_editor.html as well as
    # by skribl_player.html — byte-identical, no `kind` branch — so the full
    # screen button added in v306 appeared on BOTH. #playerFullExit is not in
    # that partial: it has to sit inside `.canvas-wrap`, which the partial is
    # not part of, so it is written into skribl_player.html alone. The editor
    # page runs initPlayer() for the `#skribl=<id>` local fallback that
    # editor_post.js hands back when posting to the server fails, and on that
    # page full screen would have had no control inside the fullscreened
    # subtree at all — the trap #playerFullExit exists to close, re-opened on
    # the surface nobody thought to look at.
    #
    # DRIVEN ON THE EDITOR PAGE, through the fallback's own mechanism: the post
    # this suite authored is written to localStorage under the key the hash
    # player reads, and the page is loaded at that hash. Reading the template
    # for the absence would prove nothing about what the page offers.
    _hp = b.new_page(viewport={"width": 1000, "height": 800})
    browsing.goto(_hp, BASE, "/skribl-pad")
    _pid = link.rstrip("/").rsplit("/", 1)[-1]
    _stored = _hp.evaluate("""
        async (id) => {
            const r = await fetch('/api/skribls/' + encodeURIComponent(id));
            if (!r.ok) return 'HTTP ' + r.status;
            localStorage.setItem('skribl_post_' + id, JSON.stringify(await r.json()));
            return 'ok'; }""", _pid)
    check("fixture: the posted Skribl is on this device for the hash player",
          _stored == "ok",
          f"{_stored} — without it the page below is a bare editor and the "
          f"assertion would pass for the wrong reason")
    _hp.goto(BASE + "/skribl-pad#skribl=" + _pid, wait_until="load")
    _hp.reload(wait_until="load")      # a hash-only navigation re-runs nothing
    _hp.wait_for_timeout(1800)
    _hash = _hp.evaluate("""
        () => { const sh = document.getElementById('playerShell');
                const b = document.getElementById('playerFullBtn');
                return {booted: !!(sh && !sh.hidden),
                        exit: !!document.getElementById('playerFullExit'),
                        offered: !!(b && !b.hidden)}; }""")
    check("precondition: the editor page's local hash player actually booted",
          _hash["booted"],
          f"{_hash} — a player that never started offers no controls either, "
          f"which would make the row below vacuous")
    check("precondition: and that page has no exit control inside the canvas",
          _hash["booted"] and not _hash["exit"],
          f"{_hash} — if the editor ever gains #playerFullExit this row is "
          f"measuring the wrong page and the gate below should be revisited")
    check("...so it does not offer a full screen there is no way back from",
          _hash["booted"] and not _hash["offered"],
          f"{_hash} — only the fullscreened subtree renders, so with no exit "
          f"control inside it the transport row is gone and the only way out "
          f"is a key some devices do not have")
    _hp.close()

    # THE PARITY CLAIM ITSELF, keyed by (surface, control). The two players are
    # separate implementations on purpose, so nothing but a check like this
    # stops one of them quietly gaining a control the other never gets -- which
    # is exactly how full screen came to exist on the stage alone.
    _stage_html = (ROOT / "skribl" / "templates" / "skribl" / "skribl_library.html").read_text(encoding="utf-8")
    _player_html = (ROOT / "skribl" / "templates" / "skribl"
                    / "_skribl_player_controls.html").read_text(encoding="utf-8")
    _pairs = [("stage", 'id="btnFull"', _stage_html),
              ("player", 'id="playerFullBtn"', _player_html)]
    _missing = [surface for surface, token, html in _pairs if token not in html]
    check("both playback surfaces carry a full screen control",
          not _missing,
          f"missing on: {_missing or 'neither'} — the stage and the shared link "
          f"are one product to the person using them")

    # ---- THE DRAWING IS THE SHOWCASE (v308) -------------------------------
    # Reported: "it would be cool if the drawing or flip was the showcase instead
    # of all the stuff (rows) on the bottom taking up so much space". Copy link
    # and Gallery were two FULL-WIDTH rows under the transport; on a phone they
    # were most of what sat below the drawing. Both are buttons in the
    # transport row now.
    #
    # THREE ASSERTIONS, AND THE CALIBRATION SAYS WHICH ONE IS THE PIN. Putting
    # the two link rows back reddens the two STRUCTURAL rows below and leaves
    # the ratio green: chrome went 259 -> 330 against a 370px drawing, so the
    # drawing still had more room and the ratio could not tell. The ratio is
    # therefore a FLOOR on the achievement -- it goes red when the chrome grows
    # past the drawing, whatever causes that -- and not the pin on this change.
    # Both are worth having and it is worth saying which is which, because a
    # comment claiming the ratio catches this would be a claim the mutation
    # test had already contradicted.
    pg.set_viewport_size({"width": 390, "height": 844})
    pg.wait_for_timeout(400)
    _room = pg.evaluate("""() => {
        const shell = document.getElementById('playerShell');
        const row = document.querySelector('.player-controls');
        const cv = document.querySelector('.player-stage canvas, .player-canvas, canvas');
        if (!shell || !row || !cv) return { missing: !shell ? 'shell' : (!row ? 'row' : 'canvas') };
        const sr = shell.getBoundingClientRect(), cr = cv.getBoundingClientRect();
        // IN the row means a control of its own there -- not inside More's
        // card, which is itself one control in the row.
        const inRow = (id) => {
          const el = document.getElementById(id);
          return !!(el && row.contains(el) && !el.closest('#playerMenu'));
        };
        const menu = document.getElementById('playerMenu');
        const inMenu = (id) => { const el = document.getElementById(id);
                                 return !!(el && menu && menu.contains(el)); };
        return { drawing: Math.round(cr.height), chrome: Math.round(sr.height),
                 copyInRow: inRow('playerCopyBtn'),
                 galleryInRow: inRow('playerGalleryLink'),
                 rateInRow: !!row.querySelector('.rl-speed'),
                 rateInMenu: !!(menu && menu.querySelector('.rl-speed, .rl-chips')),
                 rateInLine: !!document.querySelector('#playerLine .rl-speed'),
                 galleryInMenu: inMenu('playerGalleryLink'),
                 shareInMenu: inMenu('playerShareBtn'), copyInMenu: inMenu('playerCopyBtn'),
                 menuShut: !!(menu && menu.hidden),
                 rowTops: new Set([...row.children].filter(e => e.getBoundingClientRect().width)
                   .map(e => { const r = e.getBoundingClientRect(); return Math.round(r.top + r.height / 2); })).size,
                 leftoverLinks: document.querySelectorAll('.player-link').length }; }""")
    # SHARE, COPY LINK AND GALLERY ARE BEHIND MORE (the owner's pick of three
    # mocked menus, "C1 everywhere"): the row is what you press while
    # watching, and nothing else. SPEED LEFT THE CARD for the line under the
    # track (the owner's replay pick B), where the speed is said.
    check("Share, Copy link and Gallery are behind More, shut at rest; none is in the row",
          not _room.get("missing") and _room["shareInMenu"] and _room["copyInMenu"]
          and _room["galleryInMenu"] and _room["menuShut"]
          and not (_room["copyInRow"] or _room["rateInRow"] or _room["galleryInRow"]), str(_room))
    check("...and Speed is in the line under the track, not in the card",
          not _room.get("missing") and _room["rateInLine"] and not _room["rateInMenu"], str(_room))
    check("...and at 390 the whole row is ONE line",
          not _room.get("missing") and _room["rowTops"] == 1,
          f"{_room.get('rowTops')} distinct row centres — seven controls that wrap "
          f"put More under the rest, a second line of chrome under the drawing")
    check("...and nothing is left of the two full-width rows they were",
          not _room.get("missing") and _room["leftoverLinks"] == 0,
          f"{_room} — a surviving .player-link is a row still taking the width")
    check("on a phone the drawing gets more room than the chrome under it",
          not _room.get("missing") and _room["drawing"] > _room["chrome"],
          f"drawing {_room.get('drawing')}px against {_room.get('chrome')}px of "
          f"player shell — the drawing is what the page is for")
    pg.set_viewport_size({"width": 1200, "height": 900})
    pg.wait_for_timeout(300)

    # ---- THE VIEWER'S SPEED (v308) ----------------------------------------
    # Reported: "on players (across surfaces) should there be a speed control for
    # PAD? it sometimes draws too fast or slow and I'd like to control that".
    # Since the owner's replay picks: THE SPEED IN THE LINE (lib/replayline.js),
    # which opens one row of speeds and closes on a pick. The pressed chip and
    # the button's own words must both follow the choice -- aria-pressed is
    # what a screen reader hears, the button's label is what everyone reads.
    # The speeds' own chips (data-r): this drawing has a song, so the Song
    # choice's two sit in the line too, lit by what the song does
    # (verify_replayspeed, THE SONG'S CHOICE), and read here they were a
    # second lit chip ("1×,With the drawing").
    _RATE_GET = """() => [...document.querySelectorAll('#playerLine .rl-chips button[data-r]')]
        .filter(b => b.getAttribute('aria-pressed') === 'true').map(b => b.textContent.trim()).join(',')
        + '|' + document.querySelector('#playerLine .rl-speed').textContent.trim()"""
    def _pick(rate):
        pg.evaluate("""(r) => { document.querySelector('#playerLine .rl-speed').click();
            document.querySelector('#playerLine .rl-chips button[data-r="' + r + '"]').click(); }""",
                    {"1×": "1", "2×": "2", "½×": "0.5"}[rate])
        pg.wait_for_timeout(100)
    _cycle = [pg.evaluate(_RATE_GET)]
    for r in ("2×", "½×", "1×"):
        _pick(r)
        _cycle.append(pg.evaluate(_RATE_GET))
    check("the line's speed follows the choice, chip and words: 1x, then 2x, half, 1x",
          _cycle == ["1×|1×", "2×|2×", "½×|½×", "1×|1×"],
          f"{_cycle} — a control whose light does not follow its own state "
          f"is a control nobody can read")
    _shut = pg.evaluate("() => document.querySelector('#playerLine .rl-chips').hidden")
    check("...and the speeds close again on a pick", _shut, str(_shut))

    # IT SCALES THE CLOCK, AND THAT IS MEASURED BY PLAYING. A label that
    # changes and a replay that does not is exactly the bug this is for, and
    # nothing about the button's own state can see the difference. Same wall
    # time, twice the rate, so materially more of the drawing should be done.
    # The window must leave 2x short of the END: Loop ships on, so a 2x run
    # that finishes wraps to 0% and reads as slower than 1x. At 1400 ms the
    # CI runner had 1x at 49.7%, so 2x finished and read 0.0% (main after
    # #312). 700 ms puts 2x near half-way on that runner.
    def _progress_after(rate, ms=700):
        pg.evaluate("() => { const b = document.getElementById('playerRestartBtn');"
                    " if (b) b.click(); }")
        pg.wait_for_timeout(200)
        pg.evaluate("() => { const p = document.getElementById('playerPlayBtn');"
                    " if (p && p.getAttribute('aria-label') === 'Pause') p.click(); }")
        _pick(rate)
        pg.evaluate("() => document.getElementById('playerRestartBtn').click()")
        pg.wait_for_timeout(ms)
        out = pg.evaluate(
            "() => parseFloat(document.getElementById('playerProgressFill').style.width) || 0")
        pg.evaluate("() => { const p = document.getElementById('playerPlayBtn');"
                    " if (p && p.getAttribute('aria-label') === 'Pause') p.click(); }")
        return out

    _at1 = _progress_after("1×")
    _at2 = _progress_after("2×")
    _athalf = _progress_after("½×")
    check("2x really does play the drawing faster, not just say so",
          _at1 > 1 and _at2 > _at1 * 1.5,
          f"after the same wall time: 1x reached {_at1:.1f}%, 2x reached "
          f"{_at2:.1f}% — a label that changes over an unchanged clock is "
          f"the whole defect this control could have shipped with")
    check("...and half speed really is slower",
          _at1 > 1 and _athalf < _at1 * 0.75,
          f"1x reached {_at1:.1f}%, half reached {_athalf:.1f}%")
    # Restore, so nothing downstream inherits a rate through localStorage.
    _pick("1×")

    # ---- MORE, LOOP AND THE CLOCK (the players' one-family pass) ----------
    # A fresh load, because everything above has pressed things. Loop ships
    # OFF, as on every other player of a Skribl since Nov 15 (the owner:
    # "Start with it off by default"); the clock under the track reads the
    # drawing's length before anything plays.
    pg.goto(link, wait_until="load")
    pg.wait_for_timeout(1200)
    _rest = pg.evaluate("""() => { const l = document.getElementById('playerLoopBtn');
        return { pressed: l.getAttribute('aria-pressed'), lit: l.classList.contains('active'),
                 at: document.getElementById('playerAt').textContent,
                 dur: document.getElementById('playerDur').textContent }; }""")
    # One press must turn it ON. The markup ships unlit; only the press proves
    # the player's own state agrees with it -- an unlit button over `loop =
    # true` would read "off" here and stay "off" when pressed.
    pg.click("#playerLoopBtn")
    pg.wait_for_timeout(120)
    _rest["afterPress"] = pg.evaluate("() => document.getElementById('playerLoopBtn').getAttribute('aria-pressed')")
    pg.click("#playerLoopBtn")
    check("Loop is OFF when the link opens (the owner, Nov 15), the button says so, and one press turns it on",
          _rest["pressed"] == "false" and not _rest["lit"] and _rest["afterPress"] == "true", str(_rest))
    check("the clock under the track shows 0:00 and the drawing's length at rest",
          _rest["at"] == "0:00" and _rest["dur"] not in ("", "0:00"), str(_rest))
    pg.click("#playerPlayBtn")
    pg.wait_for_timeout(1300)
    _ticked = pg.evaluate("() => document.getElementById('playerAt').textContent")
    check("...and the clock moves while it plays", _ticked != "0:00", _ticked)
    pg.click("#playerPlayBtn")

    def _menu():
        return pg.evaluate("""() => ({ open: !document.getElementById('playerMenu').hidden,
            expanded: document.getElementById('playerMoreBtn').getAttribute('aria-expanded'),
            focus: document.activeElement && document.activeElement.id })""")
    pg.click("#playerMoreBtn")
    pg.wait_for_timeout(150)
    _m1 = _menu()
    check("More opens its card, says so, and puts focus on its first row (Share)",
          _m1["open"] and _m1["expanded"] == "true" and _m1["focus"] == "playerShareBtn", str(_m1))
    _bg = pg.evaluate("() => getComputedStyle(document.getElementById('playerMenu')).backgroundColor")
    check("...and the card is SOLID, so nothing behind it reads through",
          _bg.startswith("rgb(") , f"{_bg} — at 96% the title showed through it on an iPhone")
    pg.keyboard.press("Escape")
    pg.wait_for_timeout(150)
    _m3 = _menu()
    check("...Escape shuts it and hands focus back to More",
          not _m3["open"] and _m3["expanded"] == "false" and _m3["focus"] == "playerMoreBtn", str(_m3))
    pg.click("#playerMoreBtn")
    pg.wait_for_timeout(150)
    pg.mouse.click(5, 5)
    pg.wait_for_timeout(150)
    _m4 = _menu()
    check("...and a tap anywhere else shuts it", not _m4["open"] and _m4["expanded"] == "false", str(_m4))
    # SHARE IS NEVER DEAD. This Chromium has no share sheet, which is the
    # case it falls back on: the link is copied (or the toast says why not),
    # the card closes, and focus goes back to More.
    _has_share = pg.evaluate("() => typeof navigator.share === 'function'")
    pg.click("#playerMoreBtn")
    pg.wait_for_timeout(150)
    pg.click("#playerShareBtn")
    pg.wait_for_timeout(400)
    _m5 = _menu()
    _toast = pg.evaluate("() => { const t = document.querySelector('.toast'); return t && !t.hidden ? t.textContent.trim() : ''; }")
    check("Share without a share sheet copies the link, says so, and closes the card",
          not _has_share and not _m5["open"] and "cop" in _toast.lower(),
          f"share sheet present: {_has_share}; {_m5}; toast {_toast!r}")

    # THE PLAYER'S FOOT (owner, after v324: "Shouldn't there be more space
    # under the controls and have made with skribl on the bottom?"; and the
    # brand purple kept, its button's words large: B, "All yes"). On a phone,
    # both themes: Make your own Skribl sits 28px or more under the controls,
    # "made with" sits at the foot of the screen (24px above its edge) and
    # clear of the button, and the button's words are large text (bold,
    # 18.66px and up), which WCAG's top level holds to 4.5:1 -- the purple's
    # 5.3 passes it.
    print("\nTHE PLAYER'S FOOT — room under the controls, the mark at the bottom, large words on the purple")
    for _sch in ("dark", "light"):
        _fc = b.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme=_sch)
        _fp = _fc.new_page()
        _fp.goto(link, wait_until="load"); _fp.wait_for_timeout(2500)
        _g = _fp.evaluate("""() => { const c = document.querySelector('.player-controls').getBoundingClientRect(),
            a = document.querySelector('.player-cta').getBoundingClientRect(), m = document.querySelector('.player-brand').getBoundingClientRect(),
            cs = getComputedStyle(document.querySelector('.player-cta'));
            return { gap: Math.round(a.top - c.bottom), foot: Math.round(innerHeight - m.bottom), clear: Math.round(m.top - a.bottom),
                     px: parseFloat(cs.fontSize), w: parseInt(cs.fontWeight, 10), over: document.documentElement.scrollHeight - innerHeight }; }""")
        check(f"{_sch}: Make your own Skribl sits 28px or more under the controls",
              _g["gap"] >= 28, str(_g))
        check(f"{_sch}: made with skribl sits at the foot of the screen, clear of the button, and the page does not scroll",
              abs(_g["foot"] - 24) <= 2 and _g["clear"] >= 24 and _g["over"] <= 0, str(_g))
        check(f"{_sch}: the button's words on the brand purple are large text (bold, 18.66px and up)",
              _g["px"] >= 18.66 and _g["w"] >= 700, str(_g))
        _fc.close()

    pg.close()
    b.close()

print("\n" + "=" * 62)
passed = sum(1 for ok, _ in results if ok)
print(f"{passed}/{len(results)} passed")
if passed != len(results):
    print("FAILED: " + "; ".join(n for ok, n in results if not ok))
sys.exit(0 if passed == len(results) else 1)
