"""The in-post player: does it play a REAL Skribl, and does it agree with /s/<id>?

A Skribl inside somebody else's feed is a second playback implementation
(skribl/static/inlineplayer.js — its header says why it is not the sealed
player). verify_sharedrules.py already names the shape of the risk this creates:

    "the EDITOR and the PLAYER disagreeing is uniquely expensive, because
     nothing an author can see reveals it. The preview is not the product."

A FEED player that disagrees is the same defect one surface further out — the
author opens the share link, it looks right, and every viewer scrolling past
sees something else. So this suite is built the way that one is: what it asserts
is not shared code but that the two cannot disagree about the ANSWER. Both play
the same posted drawing, from the same clock, and are compared to each other.

The fixture is a real recording posted through the API, for the reason
verify_player_isolation.py records learning the hard way: a hand-built payload
rendered nothing and looked exactly like a broken player. Everything here goes
through /skribl-pad, #postBtn, and GET /api/skribls.

WHAT IS DELIBERATELY NOT ASSERTED. The wet/dry stroke compositor is not
implemented in the in-post player, so a translucent stroke beads there and does
not on /s/<id>. The comparison fixture below draws OPAQUE, which keeps the pixel
assertion meaningful rather than quietly tolerant of a gap it cannot see; the
gap itself is named in inlineplayer.js. If the compositor is ever ported, widen
the fixture here rather than loosening the tolerance.
"""
import json
import math
import os
import struct
import wave
import pathlib
import re
import sys
import urllib.request
from assertions import make_check
import source
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = pathlib.Path(__file__).resolve().parents[1]

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    print("No assertions were executed. This is NOT evidence the feed player works.")
    raise SystemExit(77)

# A REAL LOOP, because "the music stops when the drawing stops" is a claim about
# SOUND and cannot be checked by looking at the DOM. Same 220 Hz tone and the
# same analyser tap verify_player_isolation.py uses — a second way of measuring
# audio would be a second thing to drift.
WAV = "/tmp/inline_loop.wav"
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
window.__an = null;
(function () {
  const Orig = window.AudioContext || window.webkitAudioContext;
  function Tapped() {
    const ctx = new Orig();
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


def scribble(pg, box, n=110):
    """Draw over about three seconds of WALL CLOCK.

    Same reason verify_player_isolation.py's version says so: strokes carry
    timestamps, and a drawing made as fast as the mouse moves replays in under a
    second — over before anything can be sampled mid-flight. Everything below
    that compares the two players at a shared moment depends on there being a
    moment to share.
    """
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx, cy)
    pg.mouse.down()
    for i in range(n):
        a = (i / n) * math.pi * 4
        r = 20 + (i / n) * 110
        pg.mouse.move(cx + math.cos(a) * r, cy + math.sin(a) * r * 0.7)
        if i % 5 == 0:
            pg.wait_for_timeout(120)
    pg.mouse.up()


# POSTED PUBLIC, THROUGH THE PAGE, AND WHY IT IS NOT #postSubmitBtn.
#
# `POST /api/skribls` defaults to visibility "unlisted" (skribl/routes.py: "that
# is exactly what a link-sharing product should default to") and the Pad's
# composer sends "public" only when its "Show in the public gallery" box is
# ticked (v304; verify_gallery.py drives that box), so a post the composer
# makes with the box at its default is invisible to GET /api/skribls. A
# fixture built by clicking #postSubmitBtn therefore produced a feed page with
# nothing on it, and this suite was asserting against an empty list — which
# is how it first ran.
#
# So the recording is real — a genuine take in Pad, with real per-point
# timestamps, which is the whole reason the two players can be compared on
# timing at all — and only the ENVELOPE is built here: serializeSkribl() is the
# same function the composer serialises, and the request carries the page's own
# CSRF header through skriblPostHeaders(). What is not exercised is the
# composer's post-time work (the share-card thumbnail and the mono audio bake),
# so these fixtures' posters fall back to the generic branded card — a path the
# in-post player has to survive anyway, and one this suite asserts.
POST_PUBLIC = """async (title) => {
  const p = serializeSkribl();
  p.title = title;
  p.visibility = 'public';
  const r = await fetch(window.SKRIBL_API_BASE, {
    method: 'POST', headers: skriblPostHeaders(), body: JSON.stringify(p) });
  if (!r.ok) return { error: r.status + ' ' + (await r.text()).slice(0, 200) };
  return await r.json();
}"""


def post_one(b, title, music=False):
    """Record a drawing in Pad and post it PUBLICLY. Returns its public id."""
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/skribl-pad")
    pg.evaluate("() => localStorage.clear()")
    # On the dark canvas, picked: a new drawing starts on the theme's ground,
    # which is Paper in this browser's light scheme (lib/canvasground.js), and
    # the comparisons below were measured with ink standing ABOVE its ground's
    # brightness (grid_diff, ink_mass). A light ground turns that over.
    pg.evaluate("() => document.querySelector('.bg-swatch[data-bg=\"#0d0f14\"]').click()")
    scribble(pg, pg.locator("#canvas").bounding_box())
    pg.wait_for_timeout(600)
    pg.click("#recordBtn")
    pg.wait_for_timeout(400)
    if music:
        # TRIMMED, not merely attached: an untrimmed upload can be posted
        # without ever building a loop, which would leave the thing under test
        # unexercised. Same reasoning as verify_player_isolation.py's fixture.
        pg.set_input_files("#musicInput", WAV)
        pg.wait_for_timeout(4000)
        pg.evaluate("() => { trimStart = 1.0; trimEnd = 3.0; loopCrossfadeMs = 120; "
                    "if (typeof updateTrimUI === 'function') updateTrimUI(); }")
        pg.wait_for_timeout(1200)
    res = pg.evaluate(POST_PUBLIC, title)
    pg.close()
    if not isinstance(res, dict) or not res.get("id"):
        errs.append(str(res))
        return None, errs
    return res["id"], errs


# A 96x96 grayscale reduction of a canvas. Comparing the two players' canvases
# directly is not possible — the sealed player fits the drawing to its column
# and the in-post player renders at the payload's own logical size, so the
# bitmaps differ in both dimensions and in device-pixel ratio. Downscaling both
# to the same small grid compares WHAT IS DRAWN rather than how many pixels it
# happens to occupy, which is the only comparison that means anything across two
# different fits.
GRID = """(sel) => {
  const c = document.querySelector(sel);
  if (!c || !c.width || !c.height) return null;
  const g = document.createElement('canvas'); g.width = 96; g.height = 96;
  const gx = g.getContext('2d');
  gx.fillStyle = '#000'; gx.fillRect(0, 0, 96, 96);
  gx.drawImage(c, 0, 0, 96, 96);
  const d = gx.getImageData(0, 0, 96, 96).data;
  const out = [];
  for (let i = 0; i < d.length; i += 4)
    out.push(Math.round(0.299 * d[i] + 0.587 * d[i + 1] + 0.114 * d[i + 2]));
  return out;
}"""


def grid_diff(a, b, tol=18):
    """Cells whose ink differs by more than `tol`, each grid read against its
    OWN ground.

    The subtraction is not a fudge, it is the only correct comparison here: the
    two surfaces put the drawing's background in different places. The in-post
    player paints the payload's background colour onto the canvas itself; the
    sealed player leaves the canvas transparent and paints the ground on
    .canvas-wrap behind it. Compared absolutely, every one of the 2,304 cells
    differs by the background level and the assertion is about paint order
    rather than about the drawing. Floor-subtracted, it is about the ink.
    """
    fa, fb = min(a), min(b)
    return sum(1 for x, y in zip(a, b) if abs((x - fa) - (y - fb)) > tol)


with sync_playwright() as sp:
    b = sp.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])

    # ---- fixture: two real posts -------------------------------------------
    id_a, errs_a = post_one(b, "Harness fixture A")
    id_b, errs_b = post_one(b, "Harness fixture B")
    id_m, errs_m = post_one(b, "Harness fixture with sound", music=True)
    if not (id_a and id_b and id_m):
        check("three drawings posted through the API, one with a loop (fixture)", False,
              f"got {id_a!r}, {id_b!r}, {id_m!r}; "
              f"errors: {(errs_a + errs_b + errs_m)[:2]}")
        print("\n" + "=" * 62 + "\n0/1 passed")
        sys.exit(1)
    check("three drawings posted through the API, one with a loop (fixture)",
          True, f"{id_a}, {id_b}, {id_m}")

    # ---- the macro's server-rendered markup --------------------------------
    # Before any script runs, a post must already be something. This is the
    # reason _skribl_inline_player.html renders markup instead of letting
    # inlineplayer.js create it: a host page with the script blocked, or simply
    # not arrived yet, shows the drawing's card and a play affordance rather
    # than an empty rectangle where a post should be.
    feed_html = urllib.request.urlopen(BASE + "/feed", timeout=20).read().decode()
    check("the feed page server-renders the poster before any script runs",
          "skribl-inline-poster" in feed_html and "/poster" in feed_html)
    check("the feed page server-renders the play affordance",
          "skribl-inline-play" in feed_html)
    check("the in-post markup carries the listing endpoint from url_for, "
          "not a literal path",
          'data-skribl-api="/api/skribls"' in feed_html,
          "a hardcoded path breaks every host that mounts under a url_prefix")

    # THE POINT OF A SEPARATE PLAYER. If the feed page pulls app.js in anyway,
    # every one of the reasons inlineplayer.js exists has evaporated and the
    # honest move would be to delete it and iframe /s/<id>.
    for heavy in ("app.js", "flip.js", "styles.css", "player.css"):
        check(f"the feed page does not load {heavy}",
              not re.search(r'src="[^"]*/' + re.escape(heavy) + r'[?"]', feed_html)
              and not re.search(r'href="[^"]*/' + re.escape(heavy) + r'[?"]', feed_html))

    # ---- the feed itself ---------------------------------------------------
    pg = b.new_page(viewport={"width": 620, "height": 900})
    errs = []
    payload_reqs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("request", lambda r: payload_reqs.append(r.url)
          if re.search(r"/api/skribls/[A-Za-z0-9_-]+$", r.url) else None)
    pg.add_init_script(TAP)     # before any page script constructs a context
    browsing.goto(pg, BASE, "/feed")

    mounted = pg.evaluate("() => window.SkriblInline ? window.SkriblInline.players().length : -1")
    check("the feed mounts one in-post player per listed Skribl",
          mounted >= 3, f"{mounted} mounted")
    check("no page errors on the feed", not errs, "; ".join(errs[:2]))

    # THE FEED PAGE IS NOT A REQUEST LOG. Its header read "GET /api/skribls"
    # and an anonymous post's byline read "Someone". The mechanism pinned: no
    # HTTP-method-plus-path token anywhere in the page's visible text (a
    # method name followed by a slash is how a route is written, never how a
    # sentence is), and a post with no user_id renders no byline at all —
    # counted against the listing the page itself rendered from. Red on v287.
    _visible = pg.evaluate("() => document.body.innerText")
    check("the feed's visible text names no endpoint",
          not re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\s+/", _visible),
          (re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\s+/\S*", _visible) or [""])[0]
          if re.search(r"\b(GET|POST|PUT|PATCH|DELETE)\s+/", _visible) else "")
    # IT FOLLOWS THE HOST'S THEME (inlineplayer.js header): every chrome colour
    # is var(--token, fallback), with the token NAMES a feed already has. So a
    # host that sets --bg-elev on its root recolours the box, and one that sets
    # nothing gets the fallback. Asserted by setting the token on the page and
    # reading the computed background — a literal in the sheet would ignore it.
    _host_bg = pg.evaluate("""() => {
      document.documentElement.style.setProperty('--bg-elev', '#f6f8fa');
      const el = document.querySelector('.skribl-inline');
      return el ? getComputedStyle(el).backgroundColor : null; }""")
    check("the in-post box takes its ground from the host's --bg-elev",
          _host_bg == "rgb(246, 248, 250)", repr(_host_bg))
    pg.evaluate("() => document.documentElement.style.removeProperty('--bg-elev')")
    _listing = json.loads(urllib.request.urlopen(BASE + "/api/skribls", timeout=20).read())
    _items = _listing.get("items", _listing) if isinstance(_listing, dict) else _listing
    _named = sum(1 for it in _items if it.get("user_id") is not None)
    _bylines = pg.evaluate("() => document.querySelectorAll('.phead .dn').length")
    _heads = pg.evaluate("() => document.querySelectorAll('.phead').length")
    check("a post with no user_id renders no byline",
          _heads >= 3 and _bylines == _named,
          f"{_bylines} byline(s) for {_named} attributed post(s) of {_heads}")

    # NOTHING FETCHES UNTIL SOMEBODY ASKS. GET /api/skribls/<id> returns the
    # WHOLE payload including base64 audio; a feed that prefetched a screenful
    # of those would move tens of megabytes to render thumbnails. This is the
    # assertion that stops a well-meaning "preload the visible ones" change.
    check("an idle post has fetched no payload",
          not payload_reqs, f"{len(payload_reqs)} payload request(s) before any play")
    st = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_a)
    check("an idle post reports itself unloaded and idle",
          st and st["state"] == "idle" and st["loaded"] is False, json.dumps(st))

    # ---- play --------------------------------------------------------------
    pg.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", id_a)
    # MID-REPLAY, deliberately. The fixture runs about 2.6 seconds and the
    # in-post player loops, so sampling near the end reads a progress bar that
    # is either ~97% or has just wrapped to ~2% — and an assertion that accepts
    # both is an assertion that accepts anything.
    # MID-REPLAY IS A STATE, NOT A DELAY: the first play also waits on the lazy
    # payload fetch, so a fixed 1200ms sampled a player still loading whenever
    # the fetch was slow. Wait until it is playing and between 40% and 85% of
    # the way through (it loops, so the window comes round again), then sample
    # everything below at once.
    try:
        pg.wait_for_function("""(id) => {
            const p = window.SkriblInline.find(id); const s = p && p.state();
            return !!(s && s.state === 'playing' && s.loaded && s.totalMs
                      && s.elapsedMs >= 0.4 * s.totalMs && s.elapsedMs <= 0.85 * s.totalMs); }""",
            arg=id_a, timeout=8000)
    except PWTimeout:
        pass
    st = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_a)
    check("tapping a post loads its payload and plays it",
          st and st["state"] == "playing" and st["loaded"] is True, json.dumps(st))
    check("the payload was fetched exactly once, for the post that was tapped",
          len(payload_reqs) == 1 and payload_reqs[0].endswith(id_a),
          str(payload_reqs))
    check("the replay has a real duration taken from the payload's own timeline",
          st and st["totalMs"] > 500, f"totalMs={st and st['totalMs']}")

    # Counting non-transparent pixels would pass on a canvas holding nothing but
    # the drawing's background colour — which is exactly what an empty replay
    # paints. Count pixels that differ from the corner instead, so this measures
    # STROKES and not a flood fill.
    ink = pg.evaluate("""(id) => {
        const c = document.querySelector('[data-skribl-id="' + id + '"] .skribl-inline-canvas');
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        const br = d[0], bg = d[1], bb = d[2], ba = d[3];
        let n = 0;
        for (let i = 0; i < d.length; i += 4)
          if (Math.abs(d[i] - br) + Math.abs(d[i+1] - bg)
              + Math.abs(d[i+2] - bb) + Math.abs(d[i+3] - ba) > 24) n++;
        return n; }""", id_a)
    check("the drawing itself is on the canvas, not just a ground colour",
          ink > 500, f"{ink} pixels differ from the background")

    chrome = pg.evaluate("""(id) => {
        const el = document.querySelector('[data-skribl-id="' + id + '"]');
        const prog = el.querySelector('.skribl-inline-prog');
        const nib = el.querySelector('.skribl-inline-nib');
        return { playing: el.classList.contains('is-playing'),
                 progPct: parseFloat(prog.style.width) || 0,
                 nib: parseFloat(getComputedStyle(nib).opacity) }; }""", id_a)
    check("the progress hairline advances during playback",
          0 < chrome["progPct"] < 100, f"{chrome['progPct']}%")
    check("the nib is visible at the drawing head during playback",
          chrome["nib"] > 0.5, str(chrome["nib"]))
    check("the box is in its playing state, so the poster and veil are gone",
          chrome["playing"] is True)

    # ---- one at a time -----------------------------------------------------
    # A feed that can play two loops at once is a feed nobody scrolls twice.
    pg.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", id_b)
    # B's first play waits on its own fetch; wait for the state, not a delay.
    try:
        pg.wait_for_function("""([a, b]) => window.SkriblInline.find(a).state().state === 'idle'
                                && window.SkriblInline.find(b).state().state === 'playing'""",
                             arg=[id_a, id_b], timeout=8000)
    except PWTimeout:
        pass
    a_after = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_a)
    b_after = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_b)
    check("starting one Skribl settles every other one on the page",
          a_after["state"] == "idle" and b_after["state"] == "playing",
          f"a={a_after['state']} b={b_after['state']}")
    # Settled, not paused: a displaced post goes back to being a post rather
    # than sitting frozen mid-stroke behind a play button.
    check("a displaced post returns to zero rather than freezing mid-stroke",
          a_after["elapsedMs"] == 0, str(a_after["elapsedMs"]))

    # ---- sound -------------------------------------------------------------
    check("sound is off by default", b_after["muted"] is True)
    pg.evaluate("() => window.SkriblInline.setSoundOn(true)")
    pg.wait_for_timeout(200)
    both = pg.evaluate("() => window.SkriblInline.players().map(p => p.state().muted)")
    check("unmuting is a page-wide choice, not a per-post one",
          both and not any(both), str(both))
    persisted = pg.evaluate("() => sessionStorage.getItem('skribl.inline.sound')")
    check("the sound choice is remembered for the SESSION, not forever",
          persisted == "1" and pg.evaluate("() => localStorage.getItem('skribl.inline.sound')") is None,
          f"session={persisted!r}")

    # ---- THE TRANSLUCENT FIXTURE, which used to be impossible --------------
    # THE COMPARISON ABOVE DRAWS OPAQUE ON PURPOSE, and this file's own note
    # said why: the wet/dry compositor was not implemented here, so a
    # sub-100%-opacity stroke beaded at its overlaps and any pixel assertion
    # over one would have been "quietly tolerant of a gap it cannot see". It
    # also said that if the in-post player ever got the compositor, "that
    # fixture is where to widen the proof". It has, so this is that.
    #
    # WHAT THIS CAN AND CANNOT ASSERT. The two surfaces fit the drawing to
    # DIFFERENT boxes — the sealed player to its column, this one to the
    # payload's logical size — so their ink masses are not comparable in
    # absolute terms even when both are right. An opaque control proved that
    # the hard way while this was being built: it scored WORSE than the
    # translucent case on a cross-surface grid diff, which is how a confounded
    # instrument announces itself. So the assertion here is the SHAPE property
    # the compositor exists for, measured on this player alone: a stroke drawn
    # as accumulating translucent stamps has far less ink than the same stroke
    # composited once, because the overlaps eat it.
    #
    # BOTH ARMS ARE MEASURED IN THIS RUN, and the constant that used to sit
    # here is gone. It read STAMPED_INK_MAX = 160_000, with 145,014 stamped
    # against 177,246 composited — and the composited figure was inflated by a
    # bug this suite could not see. inlineplayer.js derived the compositor's
    # scale as backing/clientWidth, true only while the canvas's CSS width was
    # pinned to the drawing's logical size; max-width was already clamping that
    # width, so the offscreen layers were scaled ~1.94x and every composited
    # stroke was painted about twice its size. That is what carried the number
    # over the floor. Fixing the letterbox (v305) made the scale honest and the
    # figure fell to 82,443 — under a floor that had been calibrated on the
    # defect.
    #
    # The direction was wrong too. Translucent light strokes on a dark ground
    # STACK when stamped, so stamping is the BRIGHTER render: measured here,
    # 141,649 stamped against 82,443 composited. The compositor exists to stop
    # that stacking, so it must produce LESS ink, not more. The old sentence
    # said the opposite and the old gate asserted the opposite, and both passed
    # because the scale bug pushed the number the way the gate wanted.
    #
    # So: render the same drawing twice, once with the compositor disabled at
    # source, and compare the two. No constant to rot, and the comparison is
    # the mutation.

    tl_pts = []
    for _i in range(240):
        _a = (_i / 240) * math.pi * 8
        _r = 40 + (_i / 240) * 120
        tl_pts.append({"x": 260 + math.cos(_a) * _r, "y": 260 + math.sin(_a) * _r,
                       "color": "rgba(233,236,245,0.5)", "size": 26,
                       "t": _i * 12, "start": _i == 0, "erase": False})
    _tl_body = {"frames": [{"strokes": tl_pts, "strokeGroups": [len(tl_pts)],
                            "background": {"color": "#101418"}}],
                "title": "translucent", "visibility": "public"}
    _tl_req = urllib.request.Request(
        BASE + "/api/skribls", method="POST",
        data=json.dumps(_tl_body).encode(),
        headers={"Content-Type": "application/json"})
    id_tl = json.loads(urllib.request.urlopen(_tl_req, timeout=20).read())["id"]

    def _tl_ink(disable_compositor):
        """Play the translucent fixture in the feed and return its ink.

        `disable_compositor` patches the SERVED inlineplayer.js so
        makeCompositor returns null — the drawing, the colours and the
        geometry are identical in both arms, so the compositor is the only
        variable. Changing the alpha instead would change the picture, which
        is the confounded control this suite's note above warns about."""
        pg = b.new_page(viewport={"width": 620, "height": 900})
        if disable_compositor:
            def _kill(route):
                r = route.fetch()
                src, n = re.subn(r"if \(!any\)\s*return null;",
                                 "if (true) return null;", r.text())
                # A mutation that silently fails to apply reads as a pass.
                assert n == 1, f"compositor kill anchor matched {n}x"
                route.fulfill(response=r, body=src)
            pg.route(re.compile(r"inlineplayer\.js"), _kill)
        browsing.goto(pg, BASE, "/feed")
        pg.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", id_tl)
        pg.wait_for_function("(id) => window.SkriblInline.find(id).state().state === 'playing'",
                             arg=id_tl, timeout=15000)
        # Long enough for the whole 2.9s replay plus the final bake.
        pg.wait_for_timeout(5000)
        g = pg.evaluate(GRID, f'[data-skribl-id="{id_tl}"] .skribl-inline-canvas')
        pg.close()
        if not g:
            return None, None
        _floor = min(g)
        return sum(v - _floor for v in g), g

    tl_ink, tl_grid = _tl_ink(False)
    stamped_ink, _ = _tl_ink(True)

    check("a translucent drawing renders at all in the feed", bool(tl_grid))
    if tl_ink is not None and stamped_ink is not None:
        # The drawing is still THERE. "Less ink" must not be reachable by
        # rendering nothing, which is the other way this could go green.
        check("the composited drawing is actually painted",
              tl_ink > stamped_ink * 0.25,
              f"composited ink {tl_ink} against {stamped_ink} stamped — a near-"
              "empty canvas would also have 'less ink' than the stamped one")
        check("a 50%-opacity stroke is composited, not stamped",
              tl_ink < stamped_ink * 0.8,
              f"composited ink {tl_ink} is not materially below the {stamped_ink} "
              "the same drawing scores with the compositor disabled — the "
              "overlaps are stacking, which is the scalloped, banded rendering "
              "the wet/dry compositor exists to prevent")

    # ---- LOOP, AND THE MUSIC THAT MUST STOP WITH THE DRAWING ---------------
    #
    # A post has exactly two viewer controls, and this is the second. It is PER
    # POST rather than page-wide (mute is page-wide) because repeating is a
    # property of the drawing in front of you; the asymmetry is deliberate and
    # asserted here so it cannot be quietly unified.
    # IN THE LINE UNDER THE DRAWING since v322 ("the loop button comes off
    # the drawing"); a box without the line keeps it inside.
    _LOOP_BTN = """(id) => { const el = document.querySelector('[data-skribl-id="' + id + '"]');
        return el.querySelector('.skribl-inline-loop')
          || (el.nextElementSibling && el.nextElementSibling.querySelector('.skribl-inline-loop')); }"""
    loop_state = pg.evaluate("""(id) => {
        const el = document.querySelector('[data-skribl-id="' + id + '"]');
        const ln = el.nextElementSibling;
        const btn = el.querySelector('.skribl-inline-loop')
          || (ln && ln.querySelector('.skribl-inline-loop'));
        return { present: !!btn, pressed: btn && btn.getAttribute('aria-pressed'),
                 noloop: el.classList.contains('is-noloop') }; }""", id_m)
    check("a post carries a loop control", loop_state["present"], json.dumps(loop_state))
    check("and it starts OFF (the owner, Nov 15: \"Start with it off by default\"): the replay plays once",
          loop_state["pressed"] == "false" and loop_state["noloop"] is True,
          json.dumps(loop_state))
    _LOOP_READ = """(id) => {
        const el = document.querySelector('[data-skribl-id="' + id + '"]');
        return { noloop: el.classList.contains('is-noloop'),
                 pressed: (""" + _LOOP_BTN + """)(id).getAttribute('aria-pressed') }; }"""
    # ONE PRESS TURNS IT ON, and the control says so at once.
    pg.evaluate("(id) => (" + _LOOP_BTN + ")(id).click()", id_m)
    lit_click = pg.evaluate(_LOOP_READ, id_m)
    check("one press turns it on, and the control reports the state it just changed to",
          lit_click["noloop"] is False and lit_click["pressed"] == "true",
          json.dumps(lit_click))
    # LIT LOOP KEEPS ITS ICON ON A HOST THAT NAMES ITS OWN ACCENT. The chip
    # once took its ink and edge from --accent over a see-through ground;
    # skribls.net defines --accent, and on its light page the chip read as a
    # violet square with no icon. In the line (v322) it is lit the way the
    # speed beside it is -- the page's own text on an accent tint -- so the
    # question is asked of what the eye gets: the icon's ink against its
    # ground laid over the page, with the host's accent set, on a dark page
    # and then, AFTER LOAD, a light one (an accent mixed toward currentColor
    # stayed the dark page's colour there: 2.43, the first run of this check;
    # Chrome never recomputes such a mix when the page's colour changes).
    # 3:1 is the floor for a control's graphics (WCAG 1.4.11).
    host_look = pg.evaluate("""(id) => {
        const el = document.querySelector('[data-skribl-id="' + id + '"]');
        const b = el.querySelector('.skribl-inline-loop')
          || el.nextElementSibling.querySelector('.skribl-inline-loop');
        const cx = document.createElement('canvas').getContext('2d', { willReadFrequently: true });
        cx.canvas.width = cx.canvas.height = 1;
        const px = (...layers) => { cx.clearRect(0, 0, 1, 1);
          for (const c of layers) { cx.fillStyle = c; cx.fillRect(0, 0, 1, 1); }
          return Array.from(cx.getImageData(0, 0, 1, 1).data).slice(0, 3); };
        const lum = (c) => { const v = c.map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
          return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
        const out = {};
        b.style.setProperty('--accent', '#6d4cf0');
        /* The button fades its colour over 0.15s, so a read straight after
           the switch is the fade's first frame; the settled colour is the
           question, so the fade is held off while it is asked. */
        b.style.transition = 'none';
        for (const [name, page, ink] of [['dark', '#0b0d12', '#e8eaef'], ['light', '#ffffff', '#1d1a2b']]) {
          document.body.style.setProperty('background', page, 'important');
          document.body.style.setProperty('color', ink, 'important');
          const c = getComputedStyle(b);
          const ground = px(page, c.backgroundColor), icon = px(page, c.backgroundColor, c.color);
          const L1 = lum(icon), L2 = lum(ground);
          out[name] = { ground: ground, icon: icon,
                        ratio: Math.round((Math.max(L1, L2) + 0.05) / (Math.min(L1, L2) + 0.05) * 100) / 100 };
        }
        b.style.removeProperty('--accent'); b.style.removeProperty('transition');
        document.body.style.removeProperty('background'); document.body.style.removeProperty('color');
        return out; }""", id_m)
    check("lit Loop's icon stands out from its ground on a dark host and a light one, "
          "whatever the host calls --accent",
          host_look["dark"]["ratio"] >= 3 and host_look["light"]["ratio"] >= 3,
          json.dumps(host_look))

    # A SECOND PRESS PUTS IT BACK OFF, as it starts, for the replay below.
    pg.evaluate("(id) => (" + _LOOP_BTN + ")(id).click()", id_m)
    after_click = pg.evaluate(_LOOP_READ, id_m)
    check("the control reports the state it just changed to",
          after_click["noloop"] is True and after_click["pressed"] == "false",
          json.dumps(after_click))

    # The audio fixture, played and unmuted, so there is something to stop.
    pg.evaluate("() => window.SkriblInline.setSoundOn(true)")
    pg.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", id_m)
    pg.wait_for_timeout(1500)
    m_state = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_m)
    check("the Skribl with a loop reports its audio", m_state["hasAudio"] is True,
          json.dumps(m_state))
    playing_peak = max(pg.evaluate(PEAK) for _ in range(6))
    check("its music is actually audible while it plays",
          playing_peak > 4,
          f"analyser peak {playing_peak} — measured on the audio graph, not "
          f"inferred from a node existing")

    # THE LOOP LEFT OFF, as it starts: the replay runs past its end. (_LOOP_BTN
    # finds it in the line under a post, or in a box without one.)
    try:
        pg.wait_for_function(
            "(id) => window.SkriblInline.find(id).state().state !== 'playing'",
            arg=id_m, timeout=20000)
    except PWTimeout:
        pass   # still going round: the row below says so
    ended = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_m)
    check("with the loop off the replay stops instead of going round",
          ended["state"] != "playing"
          and ended["elapsedMs"] >= ended["totalMs"] - 80,
          json.dumps(ended))

    # THE ASSERTION THIS BLOCK EXISTS FOR. A finished drawing with a loop still
    # playing under it is a post that will not shut up. Measured on the audio
    # graph after the replay has ended, not asserted from the DOM.
    pg.wait_for_timeout(400)
    stopped_peak = max(pg.evaluate(PEAK) for _ in range(6))
    check("AND THE MUSIC STOPS WITH IT",
          stopped_peak <= 1,
          f"analyser peak {stopped_peak} after the drawing finished (it was "
          f"{playing_peak} while playing)")

    # Turning it back on restarts a replay sitting at its end, rather than
    # appearing to do nothing until the next tap.
    pg.evaluate("(id) => (" + _LOOP_BTN + ")(id).click()", id_m)
    try:
        pg.wait_for_function("(id) => window.SkriblInline.find(id).state().state === 'playing'",
                             arg=id_m, timeout=5000)
    except PWTimeout:
        pass
    resumed = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_m)
    check("turning it back on starts it again rather than doing nothing",
          resumed["state"] == "playing", json.dumps(resumed))

    # THE SONG AT SPEED (the owner, after the desk test: at a high speed a
    # post's song "just sounds like a weird constant noise"). lib/replayline.js
    # songRate, the Pad's rule: the song keeps up between half and double,
    # pitched with the drawing, and plays at its own speed past them, from
    # where it would be had it played from the start at that speed. Read off
    # each song as it starts: its rate, and where in the clip it starts, from
    # 1.2s into the drawing. IN THE ARTIST'S STRETCH OF IT (this post's is 1 to
    # 3 seconds of its 6), as a link plays it: the feed played the whole file
    # from its beginning, whatever it was trimmed to, until a whole song kept
    # small gave it somewhere to begin (Dec 22). A song the editors post is cut
    # to its stretch already, so this is one posted another way.
    song_at = pg.evaluate("""async (id) => {
        const p = window.SkriblInline.find(id), seen = [], real = AudioBufferSourceNode.prototype.start;
        AudioBufferSourceNode.prototype.start = function (when, off) {
          if (this.loop) seen.push({ rate: this.playbackRate.value, off: off || 0, dur: this.buffer ? this.buffer.duration : 0, from: this.loopStart, to: this.loopEnd });
          return real.apply(this, arguments); };
        const out = { rule: [0.25, 0.5, 1, 2, 4, 8, 16, 94].map((r) => window.SkriblReplayLine.songRate(r)) };
        try {
          for (const r of [2, 8, 0.25, 1]) {
            p.seek(1200); p.setRate(r); seen.length = 0; p.play();
            await new Promise((z) => setTimeout(z, 200));
            out['x' + r] = seen.length ? seen[0] : null;
          }
        } finally { AudioBufferSourceNode.prototype.start = real; }
        return out; }""", id_m)

    def _song_ok(r):
        s, sr = song_at.get("x" + str(r)), (r if 0.5 <= r <= 2 else 1)
        if not s or not s["dur"]:
            return False
        want = s["from"] + (1200 / r * sr / 1000 + 0.03 * sr) % (s["to"] - s["from"])
        return s["rate"] == sr and abs(s["off"] - want) < 0.02 and (s["from"], s["to"]) == (1, 3)
    check("the rule: a song keeps up between half and double, and keeps its own speed outside them",
          song_at["rule"] == [1, 0.5, 1, 2, 1, 1, 1, 1], json.dumps(song_at["rule"]))
    check("a post's song at 2x is pitched with the drawing, from where the drawing is",
          _song_ok(2) and _song_ok(1), json.dumps({k: song_at.get(k) for k in ("x2", "x1")}))
    check("...and at 8x and at 1/4x it plays at its own speed, from where it would be had it played "
          "from the start at that speed: no noise",
          _song_ok(8) and _song_ok(0.25), json.dumps({k: song_at.get(k) for k in ("x8", "x0.25")}))
    pg.evaluate("() => window.SkriblInline.stopAll()")
    pg.evaluate("() => window.SkriblInline.setSoundOn(false)")
    pg.wait_for_timeout(200)

    # ---- scrolling away ----------------------------------------------------
    # PLAYING FIRST. This read 'idle' after stopAll() above whatever scrolling
    # did, so it could not fail; the post is in view and playing, looped so
    # it is still playing when it is scrolled past.
    pg.evaluate("""(id) => { document.querySelector('[data-skribl-id="' + id + '"]').scrollIntoView({block: 'center'});
        const p = window.SkriblInline.find(id); p.setLoop(true); p.play(); }""", id_b)
    try:
        pg.wait_for_function("(id) => window.SkriblInline.find(id).state().state === 'playing' && window.SkriblInline.find(id).state().elapsedMs > 50",
                             arg=id_b, timeout=8000)
    except PWTimeout:
        pass
    # (Asked before it is scrolled, and not after: on a busy machine it had paused, as it should, by the time it was asked whether it had been playing.)
    _was = pg.evaluate("(id) => window.SkriblInline.find(id).state().state", id_b)
    pg.evaluate("""() => {
        const spacer = document.createElement('div');
        spacer.style.height = '250vh';
        document.body.appendChild(spacer);
        window.scrollTo(0, document.body.scrollHeight); }""")
    # The IntersectionObserver's callback is the state; wait for it, not 1200ms.
    # PAUSED, NOT SETTLED (the owner, after v324: "It goes away even if it's
    # playing and I scroll it out of view"): it waits where it was, and
    # carries on when it is back in view.
    try:
        pg.wait_for_function("(id) => window.SkriblInline.find(id).state().state !== 'playing'",
                             arg=id_b, timeout=5000)
    except PWTimeout:
        pass
    scrolled = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_b)
    check("scrolling a playing post out of view pauses it where it was",
          _was == "playing" and scrolled["state"] == "paused" and scrolled["elapsedMs"] > 0,
          f"{_was} -> {scrolled['state']} at {scrolled['elapsedMs']} ms — a feed that keeps "
          f"drawing off-screen burns battery for nobody, and one that resets it loses the drawing")
    pg.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').scrollIntoView({block: 'center'})", id_b)
    try:
        pg.wait_for_function("(id) => window.SkriblInline.find(id).state().state === 'playing'",
                             arg=id_b, timeout=5000)
    except PWTimeout:
        pass
    back = pg.evaluate("(id) => window.SkriblInline.find(id).state()", id_b)
    check("...and back in view, it carries on from there",
          back["state"] == "playing" and back["elapsedMs"] >= scrolled["elapsedMs"],
          f"{back['state']} at {back['elapsedMs']} ms")
    pg.evaluate("() => window.SkriblInline.stopAll()")
    pg.evaluate("() => window.scrollTo(0, document.body.scrollHeight)")
    pg.wait_for_timeout(300)

    # ---- a post that cannot load ------------------------------------------
    bad = pg.evaluate("""() => {
        const el = document.querySelector('[data-skribl-inline]').cloneNode(true);
        el.setAttribute('data-skribl-id', 'zzzznotreal');
        el.id = 'badbox';
        document.body.appendChild(el);
        window.SkriblInline.mount(document.body);
        el.click();
        return true; }""")
    pg.wait_for_timeout(2500)
    bad_state = pg.evaluate("""() => {
        const el = document.getElementById('badbox');
        const err = el.querySelector('.skribl-inline-err');
        return { hidden: err.hidden, text: err.textContent }; }""")
    check("a Skribl that will not load says so instead of sitting dead",
          bad_state["hidden"] is False and bad_state["text"].strip() != "",
          json.dumps(bad_state))
    pg.close()

    # ---- THE PAGE SAYS WHAT IT IS, AND ITS STATES SPEAK THE PAGE'S LANGUAGE --
    # SK-AUD-012 (acquisition audit of v302) reviewed /feed as a consumer feed
    # and found its empty state teaching POST routes and JSON fields, and its
    # error state a dead end with nothing to press. The page IS a developer
    # demo; it now says so on the page, its two states carry no <code>, the
    # technical explanation lives under a "For developers" heading, and the
    # error state has a Retry that fetches the listing again. Mechanism, not
    # words: the label is an element, the states are counted for <code>
    # children, and Retry is driven with the listing failing and then not.
    dp = b.new_page(viewport={"width": 620, "height": 900})
    derrs = []
    dp.on("pageerror", lambda e: derrs.append(str(e)))
    browsing.goto(dp, BASE, "/feed")
    _tag = dp.evaluate("""() => {
      const t = document.querySelector('.fhead .demo-tag');
      return t ? t.textContent.trim() : null; }""")
    check("the feed page labels itself a developer demo, in its header",
          _tag is not None and "demo" in _tag.lower(), repr(_tag))
    _dev = dp.evaluate("""() => {
      const h = document.querySelector('.note h2');
      return h ? h.textContent.trim() : null; }""")
    check("...and the technical notes sit under a 'For developers' heading",
          _dev is not None and "developer" in _dev.lower(), repr(_dev))
    _codes = dp.evaluate(
        "() => document.querySelectorAll('#feedEmpty code, #feedError code').length")
    check("the empty and error states carry no <code> element",
          _codes == 0, f"{_codes} code element(s) in the two consumer states")
    dp.close()

    # NOTHING UNDER THE HEADER SHOWS THROUGH IT (the owner's phone, after
    # #786): its ground was 82% solid, so with the page scrolled a little the
    # composer's "What's happening?" was written under "Latest Skribls". Asked
    # of the paint: the header photographed with the placeholder under it and
    # again with the placeholder gone has to be the same picture.
    hp = b.new_page(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    browsing.goto(hp, BASE, "/feed")
    hp.evaluate("() => window.scrollTo(0, 40)")
    hp.wait_for_timeout(300)
    _hh = hp.evaluate("""() => { const h = document.querySelector('.fhead').getBoundingClientRect(),
        t = document.getElementById('composerText').getBoundingClientRect();
        return { head: Math.round(h.bottom), text: Math.round(t.top), y: scrollY }; }""")
    _clip = {"x": 0, "y": 0, "width": 402, "height": max(1, _hh["head"])}
    _with = hp.screenshot(clip=_clip)
    hp.evaluate("() => { document.getElementById('composerText').placeholder = ''; }")
    hp.wait_for_timeout(150)
    _without = hp.screenshot(clip=_clip)
    check("with the page scrolled, the composer's words under the feed's header do not show through it",
          _hh["text"] < _hh["head"] and _with == _without,
          f"header ends at {_hh['head']}px, the composer starts at {_hh['text']}px (scrolled {_hh['y']}); "
          f"the header {'is' if _with == _without else 'is NOT'} the same picture with and without the words under it")
    hp.close()

    # THE ERROR STATE, WITH A WAY OUT. The listing fails on the wire, the page
    # says so with a Retry; the wire recovers, Retry is pressed, the feed loads.
    ep = b.new_page(viewport={"width": 620, "height": 900})
    eerrs = []
    ep.on("pageerror", lambda e: eerrs.append(str(e)))
    ep.route(re.compile(r"/api/skribls\?limit="), lambda route: route.abort())
    browsing.goto(ep, BASE, "/feed")
    ep.wait_for_timeout(600)
    _err = ep.evaluate("""() => {
      const e = document.getElementById('feedError'), r = document.getElementById('feedRetry');
      return { shown: !!e && !e.hidden, retry: !!r && r.offsetParent !== null,
               text: e ? e.textContent.trim() : '' }; }""")
    check("when the listing cannot be fetched the page says so",
          _err["shown"], json.dumps(_err))
    check("...and offers a Retry, not a dead end",
          _err["shown"] and _err["retry"], json.dumps(_err))
    ep.unroute(re.compile(r"/api/skribls\?limit="))
    if _err["retry"]:
        ep.click("#feedRetry")
        ep.wait_for_timeout(1500)
    _after = ep.evaluate("""() => ({
      err: !document.getElementById('feedError').hidden,
      empty: !document.getElementById('feedEmpty').hidden,
      mounted: window.SkriblInline ? window.SkriblInline.players().length : -1 })""")
    check("Retry fetches the listing again and the feed loads",
          _err["retry"] and not _after["err"] and (_after["mounted"] >= 1 or _after["empty"]),
          json.dumps(_after))
    check("no page errors through the failure and the retry", not eerrs, "; ".join(eerrs[:2]))
    ep.close()

    # ---- AGREEMENT WITH THE SEALED PLAYER ----------------------------------
    # The whole reason this suite exists. Both surfaces play the same posted
    # drawing from a standing start; sampled at the same elapsed wall-clock
    # time, they must be at the same point in the replay and must have drawn
    # the same thing. Disagreement here means the timeline logic retyped in
    # inlineplayer.js has drifted from app.js's buildPlaybackTimeline — which
    # is precisely the failure nothing an author can see would reveal.
    SAMPLE_MS = 1500

    p1 = b.new_page(viewport={"width": 1280, "height": 900})
    p1.goto(BASE + "/s/" + id_a, wait_until="load")
    p1.wait_for_timeout(3500)
    p1.click("#playerPlayBtn")
    p1.wait_for_timeout(SAMPLE_MS)
    player_grid = p1.evaluate(GRID, "#canvas")
    player_frac = p1.evaluate("""() => {
        const f = document.getElementById('playerProgressFill');
        return f ? (parseFloat(f.style.width) || 0) / 100 : null; }""")
    p1.close()

    p2 = b.new_page(viewport={"width": 620, "height": 900})
    browsing.goto(p2, BASE, "/feed")
    p2.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", id_a)
    # The tap issues a fetch before the first frame; wait for the payload to
    # land, then time the sample from the moment playback actually begins.
    p2.wait_for_function("(id) => window.SkriblInline.find(id).state().state === 'playing'",
                         arg=id_a, timeout=15000)
    # Restart from a standing start: wait_for_function polls, so by the time it
    # returns the replay is already some hundreds of milliseconds in, and
    # sampling from there would compare two different points.
    p2.evaluate("(id) => { window.SkriblInline.find(id).settle(); "
                "document.querySelector('[data-skribl-id=\"' + id + '\"]').click(); }", id_a)
    p2.wait_for_timeout(SAMPLE_MS)
    inline_state = p2.evaluate("(id) => window.SkriblInline.find(id).state()", id_a)
    # SELECTED BY ID, not by class. `.skribl-inline-canvas` matches the FIRST
    # post in the feed, which is not necessarily the one being played — and an
    # idle post's canvas is blank, so the comparison silently ran against an
    # empty bitmap and passed. Found by mutation: replaying at a deliberately
    # wrong gap cap left this assertion green.
    inline_grid = p2.evaluate(GRID, f'[data-skribl-id="{id_a}"] .skribl-inline-canvas')
    p2.close()

    inline_frac = (inline_state["elapsedMs"] / inline_state["totalMs"]
                   if inline_state["totalMs"] else None)
    def _pct(v):
        return "unreadable" if v is None else f"{v:.3f}"

    check("both players report the same point in the replay at the same moment",
          player_frac is not None and inline_frac is not None
          and abs(player_frac - inline_frac) < 0.12,
          f"/s/<id> {_pct(player_frac)} vs in-post {_pct(inline_frac)} — a gap "
          f"here means the capped-gap timeline has drifted from app.js's")

    def ink_mass(g):
        """How much of the drawing is on the canvas, scale-free.

        The cell-by-cell diff below answers "is it the same picture"; this
        answers "is the same AMOUNT of it drawn yet", which is the question a
        timing drift actually changes. A drawing that is 34% replayed and one
        that is 58% replayed are the same picture as far as a downscaled grid is
        concerned — thin lines average back toward the ground — but they carry
        visibly different ink, and that is what caught the deliberately-wrong
        gap cap this fixture was mutation-tested with.
        """
        floor = min(g)
        return sum(v - floor for v in g)

    if player_grid and inline_grid:
        diff = grid_diff(player_grid, inline_grid)
        mp, mi = ink_mass(player_grid), ink_mass(inline_grid)
        ratio = (min(mp, mi) / max(mp, mi)) if max(mp, mi) else 0
        check("both players have drawn the same AMOUNT of the drawing",
              ratio >= 0.80,
              f"ink {mp} vs {mi} (ratio {ratio:.2f}) — a low ratio means one "
              f"player is further through the replay than the other")
        # 9,216 cells, brightness tolerance 18, budget 24. EVERY ONE OF THOSE
        # NUMBERS WAS MEASURED BY MUTATION, because the first set was not and
        # was worthless:
        #
        #   32x32 @ tol 48, budget 140   passed with the in-post player reading
        #                                a BLANK canvas (the selector matched the
        #                                first post, not the one playing) and
        #                                passed again with the gap cap set to
        #                                500 ms — the two players 0.58 and 0.34
        #                                through the same drawing.
        #   96x96 @ tol 18               displacing every stroke by 30 px (3.7%
        #                                of the canvas) moves 75 cells; an
        #                                unmutated run moves 1.
        #
        # 24 sits between those two figures. What it has to absorb is the two
        # different fits — the sealed player scales the drawing to its column,
        # the in-post player renders at the payload's logical size — and a few
        # milliseconds of jitter between two independently clocked replays.
        check("both players have drawn the same thing at that moment",
              diff <= 24, f"{diff}/9216 cells differ beyond tolerance")
    else:
        check("both players have drawn the same thing at that moment", False,
              "a canvas could not be read")

    # ---- FLIP, AND THE THING lib/holdtiming.js EXISTS TO PROTECT -----------
    #
    # Loading holdtiming.js proves nothing on its own: a surface can load a
    # module and still answer the question itself, which is how flip.js and
    # app.js came to disagree about which page is on screen at time t. So this
    # posts a flip document whose pages have DIFFERENT HOLDS and asserts the
    # in-post player shows the page the module says it should — the drawing must
    # not change inside a hold, and must change at the boundary.
    #
    # 6 fps, holds 2/4/2 — 8 units of 166.7 ms:
    #     page 0   0 - 333 ms      page 1   333 - 1000 ms   page 2  1000 - 1333 ms
    # A player that ignored holds would give each page a third of the run and
    # put page 1 at 500 ms boundaries that are nowhere near these.
    def post_flip(title):
        pts = [{"x": 120 + i * 40, "y": 140, "color": "#ffffff", "size": 14,
                "t": i * 4, "erase": False, "start": i == 0} for i in range(8)]

        def frame(dy, hold):
            return {"strokes": [dict(q, y=q["y"] + dy) for q in pts],
                    "strokeGroups": [len(pts)], "hold": hold}

        body = {"title": title, "visibility": "public", "version": 2,
                "schemaVersion": 2, "playbackMode": "flip", "fps": 6,
                "frames": [frame(0, 2), frame(180, 4), frame(360, 2)],
                "canvasSize": {"cssWidth": 816, "cssHeight": 612}}
        req = urllib.request.Request(BASE + "/api/skribls",
                                     data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode())

    flip_id = None
    try:
        flip_id = post_flip("Harness flip fixture")["id"]
    except Exception as exc:
        check("a flip document was posted (fixture)", False, f"{type(exc).__name__}: {exc}")
    if flip_id:
        check("a flip document was posted (fixture)", True, flip_id)
        fp = b.new_page(viewport={"width": 620, "height": 900})
        browsing.goto(fp, BASE, "/feed")
        fp.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", flip_id)
        fp.wait_for_function("(id) => window.SkriblInline.find(id).state().loaded",
                             arg=flip_id, timeout=15000)
        fst = fp.evaluate("(id) => window.SkriblInline.find(id).state()", flip_id)
        check("a flip document is recognised as a flip, not replayed as strokes",
              fst["kind"] == "flip", json.dumps(fst))

        # ms table, not the slot table: holdtiming.js now denominates a page in
        # milliseconds because a drawing page is exempt from fps. Same answer
        # for a document with no `draw`, which this one is.
        expected = fp.evaluate("() => { const H = window.SkriblHold;"
                               " return H.plan("
                               "[{hold:2},{hold:4},{hold:2}], 6).cycle; }")
        check("the flip's duration is the one lib/holdtiming.js computes",
              abs(fst["totalMs"] - expected) < 1,
              f"player {fst['totalMs']} vs module {expected}")

        def at(ms):
            fp.evaluate("([id, t]) => window.SkriblInline.find(id).seek(t)", [flip_id, ms])
            fp.wait_for_timeout(120)
            return fp.evaluate(GRID, f'[data-skribl-id="{flip_id}"] .skribl-inline-canvas')

        g_early, g_late_p0 = at(80), at(280)
        g_p1, g_p2 = at(600), at(1150)
        check("the page does not change inside its own hold",
              grid_diff(g_early, g_late_p0) == 0,
              "80 ms and 280 ms are both inside page 0's two-unit hold")
        check("the page changes at the hold boundary",
              grid_diff(g_late_p0, g_p1) > 20,
              "280 ms is page 0 and 600 ms is page 1")
        check("a later hold boundary advances again",
              grid_diff(g_p1, g_p2) > 20,
              "600 ms is page 1 and 1150 ms is page 2")
        fp.close()

    # ---- WHERE THE PLAYHEAD IS (a host's seam: docs/INTEGRATION.md) -----------
    # player.playhead() answers { ms, playing }: ms on the drawing's OWN clock
    # (0 to its length, the same at any speed it is watched), and whether that
    # clock runs. Read on the page as a host reads it, through the player
    # SkriblInline.mount() hands back. Asked a hundred times between two reads,
    # it must move nothing; read every millisecond across a dozen loops at 16x,
    # it must never say a moment past the drawing's end (between two frames the
    # running clock does, until the loop wraps it).
    print("\nIN-POST — where the playhead is: the drawing's own clock, read-only")
    HEAD = """async ([id, rate, wait]) => {
      const p = SkriblInline.mount(document.querySelector('[data-skribl-id="' + id + '"]').parentNode)
                .find(q => q.state().id === id);
      p.setRate(rate); p.seek(80); p.play();
      await new Promise(r => setTimeout(r, 60));
      const a = p.playhead(), t0 = performance.now(), st0 = p.state().state;
      for (let i = 0; i < 100; i++) p.playhead();
      await new Promise(r => setTimeout(r, wait));
      const b = p.playhead(), wall = performance.now() - t0;
      p.pause();
      const c = p.playhead(); await new Promise(r => setTimeout(r, 250)); const d = p.playhead();
      return { a, b, c, d, wall, rate, st0, total: p.state().totalMs }; }"""
    hp = b.new_page(viewport={"width": 620, "height": 900})
    hp_reqs = []
    hp.on("request", lambda r: hp_reqs.append(r.url) if re.search(r"/api/skribls/[A-Za-z0-9_-]+$", r.url) else None)
    browsing.goto(hp, BASE, "/feed")
    _rest = hp.evaluate("""(id) => { const p = SkriblInline.mount(document).find(q => q.state().id === id);
      for (let i = 0; i < 100; i++) p.playhead();
      return { h: p.playhead(), s: p.state().state, loaded: p.state().loaded }; }""", id_b)
    check("at rest, before anybody taps, the playhead is at 0 and not playing, and asking fetches nothing",
          _rest["h"] == {"ms": 0, "playing": False} and _rest["s"] == "idle" and not _rest["loaded"]
          and not hp_reqs, f"{_rest}; fetched {len(hp_reqs)}")
    hp.evaluate("(id) => SkriblInline.find(id).play()", id_b)
    hp.wait_for_function("(id) => SkriblInline.find(id).state().loaded", arg=id_b, timeout=15000)
    _one = hp.evaluate(HEAD, [id_b, 1, 400])
    _four = hp.evaluate(HEAD, [id_b, 4, 150])
    _went = lambda h: (h["b"]["ms"] - h["a"]["ms"]) / max(1, h["wall"])  # noqa: E731
    check("playing, it says so, and its ms runs on the drawing's own clock: at 1x as fast as the wall's, at 4x"
          " four times as fast (a moment in the drawing, never in the viewer's time)",
          _one["a"]["playing"] and _one["b"]["playing"] and 0.75 <= _went(_one) <= 1.25
          and _four["a"]["playing"] and 3.0 <= _went(_four) <= 5.0 and _one["st0"] == "playing"
          and 0 <= _four["b"]["ms"] <= _four["total"],
          f"1x: {_one['a']} -> {_one['b']} over {_one['wall']:.0f} ms ({_went(_one):.2f}x); "
          f"4x: {_four['a']} -> {_four['b']} over {_four['wall']:.0f} ms ({_went(_four):.2f}x)")
    check("paused, it says not playing and stays where it stopped; asking a hundred times moves nothing",
          not _one["c"]["playing"] and _one["c"] == _one["d"] and abs(_one["c"]["ms"] - _one["b"]["ms"]) < 120,
          f"paused {_one['c']} -> {_one['d']}; was {_one['b']}")
    _edge = hp.evaluate("""async (id) => { const p = SkriblInline.find(id); p.setLoop(true); p.setRate(16); p.seek(0); p.play();
      let most = 0, n = 0; const t0 = performance.now();
      await new Promise(r => { const iv = setInterval(() => { const h = p.playhead(); most = Math.max(most, h.ms); n++;
        if (performance.now() - t0 > 2000) { clearInterval(iv); r(); } }, 1); });
      p.pause(); p.setRate(1); return { most, n, total: p.state().totalMs }; }""", id_b)
    check("never past the drawing's end: read every millisecond across a dozen loops at 16x",
          _edge["n"] > 200 and _edge["most"] <= _edge["total"] and _edge["most"] > _edge["total"] * 0.8,
          json.dumps(_edge))
    if flip_id:
        _flip = hp.evaluate(HEAD, [flip_id, 1, 300])
        check("a Flip answers the same: playing, its ms on its pages' clock, within one pass",
              _flip["a"]["playing"] and _flip["b"]["playing"] and 0.75 <= _went(_flip) <= 1.25
              and 0 <= _flip["b"]["ms"] <= _flip["total"] and not _flip["c"]["playing"],
              f"{_flip['a']} -> {_flip['b']} over {_flip['wall']:.0f} ms; paused {_flip['c']}")
    hp.close()

    # ---- DRAW-ON, AT ITS THREE BOUNDARIES, ON THIS SURFACE SPECIFICALLY ----
    #
    # One semantic timeline, four renderers. The editor, /s/ and the exporter
    # each turned progress into a stroke count themselves, and so did this
    # player — which tested `progress > 0` to decide whether a page draws.
    # The clock's progress is 0 for a still page AND for a drawing page at the
    # instant it starts, so on the feed, and ONLY on the feed, a drawing page
    # appeared finished for its first frame and then wiped and redrew.
    #
    # It is asserted here rather than at the module because the module was
    # never wrong: dueCount() is one function and this suite is the only place
    # that watches the feed's actual canvas. The three classes are the whole
    # contract — nothing at the start, some of it partway, all of it at the end
    # — and the comparison is against the SAME page posted without `draw`, so
    # "all of it" means a measured full render and not this player's own idea
    # of one.
    def post_draw_pair():
        # 26 points spread over 1,150 ms and across the canvas, so the ink a
        # prefix carries rises with the prefix. Points bunched in one corner
        # would grid down to nearly the same mass at every progress and the
        # measure would not be able to tell the classes apart.
        pts = [{"x": 90 + i * 24, "y": 300, "color": "#ffffff", "size": 16,
                "t": i * 46, "erase": False, "start": i == 0} for i in range(26)]
        page = {"strokes": pts, "strokeGroups": [len(pts)]}
        edge = [{"strokes": [dict(q, y=60) for q in pts[:4]],
                 "strokeGroups": [4], "hold": 1}]

        # THE DRAWING PAGE IS FIRST, and that is the whole point of the
        # fixture. The clock's progress is exactly 0 only when the clock is AT a
        # page's start, and the one moment a viewer reliably lands there is
        # elapsed 0 — every load of the post, and every time the loop comes
        # round. Put the drawing page second and probe a millisecond after the
        # boundary and progress is already 0.0009, the broken branch is not
        # taken, and the assertion passes on the defect: measured, it did.
        def body(title, first):
            return {"title": title, "visibility": "public", "version": 2,
                    "schemaVersion": 2, "playbackMode": "flip", "fps": 6,
                    "frames": [first] + edge + edge,
                    "canvasSize": {"cssWidth": 816, "cssHeight": 612}}

        out = []
        for title, mid in (("Harness draw-on page", dict(page, draw=True)),
                           ("Harness still page", dict(page, hold=1))):
            req = urllib.request.Request(
                BASE + "/api/skribls", data=json.dumps(body(title, mid)).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                out.append(json.loads(r.read().decode())["id"])
        return out

    draw_id = still_id = None
    try:
        draw_id, still_id = post_draw_pair()
    except Exception as exc:
        check("a Draw-on flip and its still twin were posted (fixture)", False,
              f"{type(exc).__name__}: {exc}")
    if draw_id and still_id:
        check("a Draw-on flip and its still twin were posted (fixture)", True,
              f"{draw_id} / {still_id}")
        dp = b.new_page(viewport={"width": 620, "height": 900})
        derrs = []
        dp.on("pageerror", lambda e: derrs.append(str(e)))
        browsing.goto(dp, BASE, "/feed")

        def ink_at(sid, ms):
            dp.evaluate("(id) => document.querySelector("
                        "'[data-skribl-id=\"' + id + '\"]').click()", sid)
            dp.wait_for_function("(id) => window.SkriblInline.find(id)"
                                 " && window.SkriblInline.find(id).state().loaded",
                                 arg=sid, timeout=15000)
            dp.evaluate("([id, t]) => window.SkriblInline.find(id).seek(t)", [sid, ms])
            dp.wait_for_timeout(120)
            g = dp.evaluate(GRID, f'[data-skribl-id="{sid}"] .skribl-inline-canvas')
            return ink_mass(g) if g else None

        # 6 fps, drawing page first: exempt from fps, it runs its own 1,150 ms
        # span from 0. seek() pauses, so each of these is read at exactly the
        # time named — and 0 is read at exactly 0, which is the case that was
        # broken. The still twin's first page is an ordinary one-unit page, so
        # 40 ms is safely inside it and reads the page rendered whole.
        full = ink_at(still_id, 40)
        start = ink_at(draw_id, 0)
        mid = ink_at(draw_id, 575)
        end = ink_at(draw_id, 1145)
        check("the Draw-on probe read a canvas at all",
              None not in (full, start, mid, end),
              f"full={full} start={start} mid={mid} end={end}")
        if None not in (full, start, mid, end) and full:
            check("a Draw-on page opens EMPTY on the feed, not finished",
                  start < full * 0.25,
                  f"ink {start} against a full page's {full} — at elapsed 0, "
                  f"which is every load and every loop, the feed was painting "
                  f"the completed drawing and then wiping it to redraw. The "
                  f"editor and /s/ open this page blank")
            check("...reveals a PREFIX partway through",
                  full * 0.25 < mid < full * 0.85,
                  f"ink {mid} against a full page's {full} — partway through, "
                  f"a reveal is neither blank nor finished")
            check("...and is COMPLETE by the end of its own span",
                  end > full * 0.90,
                  f"ink {end} against the same page posted still: {full} — a "
                  f"reveal that never finishes drops its last strokes")
            check("the three classes are strictly ordered",
                  start < mid < end, f"{start} / {mid} / {end}")
        check("no JS errors while a Draw-on page reveals on the feed",
              not derrs, "; ".join(derrs[:2]))
        dp.close()

    # ---- AND IT MUST REACH THE END BEFORE THE PAGE TURNS -------------------
    #
    # dueCount() releases the last point at progress 1, and the clock owns a
    # page over [start, end) — so the live clock climbs toward 1 and the page
    # is taken away before it arrives. Both contracts were individually right
    # and together could never show a drawing page finished: on a 1,150ms page
    # of 26 points the 26th was never due while that page was up. Fixed by
    # displayAt(), which holds an unfinished drawing page for one more frame.
    #
    # SEEKING CANNOT TEST THIS. seek() is a jump and deliberately bypasses the
    # guard, so this drives real playback and samples the canvas on every
    # animation frame — which sees every state the player actually painted,
    # including one that lasts a single frame.
    #
    # The last point is a BIG ISOLATED MARK in a corner, its own stroke, far
    # from the rest of the drawing. A missing endpoint hides easily inside a
    # whole-canvas ink tolerance; it cannot hide when the assertion is "did
    # that corner ever get painted at all".
    def post_endpoint_pair():
        body = [{"x": 60 + i * 20, "y": 300, "color": "#ffffff", "size": 14,
                 "t": i * 46, "erase": False, "start": i == 0} for i in range(25)]
        tail = {"x": 740, "y": 60, "color": "#ffffff", "size": 44,
                "t": 1150, "erase": False, "start": True}
        page = {"strokes": body + [tail], "strokeGroups": [25, 1]}
        rest = {"strokes": [dict(q, y=520) for q in body[:5]],
                "strokeGroups": [5], "hold": 1}

        def mk(title, first):
            return {"title": title, "visibility": "public", "version": 2,
                    "schemaVersion": 2, "playbackMode": "flip", "fps": 6,
                    "frames": [first, rest],
                    "canvasSize": {"cssWidth": 816, "cssHeight": 612}}

        out = []
        for title, first in (("Harness endpoint draw", dict(page, draw=True)),
                             ("Harness endpoint still", dict(page, hold=1))):
            req = urllib.request.Request(
                BASE + "/api/skribls", data=json.dumps(mk(title, first)).encode(),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                out.append(json.loads(r.read().decode())["id"])
        return out

    # Every painted frame, as (corner ink, body ink). Registered before play,
    # re-arming itself each frame, so nothing the player draws goes unseen.
    SAMPLER = """(sel) => {
      window.__f = [];
      var c = document.querySelector(sel);
      if (!c) return false;
      var g = document.createElement('canvas'); g.width = 96; g.height = 96;
      var gx = g.getContext('2d');
      var tick = function () {
        gx.clearRect(0, 0, 96, 96);
        gx.drawImage(c, 0, 0, 96, 96);
        var d = gx.getImageData(0, 0, 96, 96).data, corner = 0, body = 0;
        for (var y = 0; y < 96; y++) for (var x = 0; x < 96; x++) {
          var i = (y * 96 + x) * 4;
          var v = (0.299 * d[i] + 0.587 * d[i+1] + 0.114 * d[i+2]) * (d[i+3] / 255);
          if (x >= 80 && y <= 16) corner += v; else body += v;
        }
        window.__f.push([Math.round(corner), Math.round(body)]);
        window.requestAnimationFrame(tick);
      };
      window.requestAnimationFrame(tick);
      return true; }"""

    draw2 = still2 = None
    try:
        draw2, still2 = post_endpoint_pair()
    except Exception as exc:
        check("an endpoint fixture pair was posted", False, f"{type(exc).__name__}: {exc}")
    if draw2 and still2:
        check("an endpoint fixture pair was posted", True, f"{draw2} / {still2}")

        def watch(sid, ms):
            """Play `sid` for `ms` and return every frame the player painted."""
            wp = b.new_page(viewport={"width": 620, "height": 900})
            browsing.goto(wp, BASE, "/feed")
            sel = '[data-skribl-id="%s"] .skribl-inline-canvas' % sid
            wp.evaluate("(id) => document.querySelector("
                        "'[data-skribl-id=\"' + id + '\"]').click()", sid)
            wp.wait_for_function("(id) => window.SkriblInline.find(id)"
                                 " && window.SkriblInline.find(id).state().loaded",
                                 arg=sid, timeout=15000)
            armed = wp.evaluate(SAMPLER, sel)
            wp.evaluate("(id) => window.SkriblInline.find(id).play()", sid)
            wp.wait_for_timeout(ms)
            frames = wp.evaluate("() => window.__f") if armed else None
            wp.close()
            return frames

        # One and a bit cycles: the drawing page is 1,150ms (fps-exempt) and the
        # still page one 6fps unit, so ~1,317ms round trip.
        seen = watch(draw2, 2100)
        ref = watch(still2, 900)
        check("the endpoint sampler recorded frames on both fixtures",
              bool(seen) and bool(ref), f"{len(seen or [])} / {len(ref or [])}")
        if seen and ref:
            corner_full = max(f[0] for f in ref)
            corner_max = max(f[0] for f in seen)
            check("the still twin proves the corner mark is visible at all "
                  "(fixture calibration)", corner_full > 200, str(corner_full))
            check("a Draw-on page REACHES its last stroke before the page turns",
                  corner_max > corner_full * 0.5,
                  f"the corner mark peaked at {corner_max} against the same page "
                  f"rendered whole: {corner_full}. The last recorded point is "
                  f"only due at progress 1, and the live clock leaves the page "
                  f"before progress 1 — so it never painted at all")
            # ...and it was a REVEAL, not the page simply appearing finished:
            # some painted frame carried the body without the endpoint.
            body_full = max(f[1] for f in ref)
            prefix = [f for f in seen
                      if f[0] <= corner_full * 0.1 and 0 < f[1] < body_full * 0.8]
            check("...having first shown a PREFIX, so it revealed rather than "
                  "arriving whole", bool(prefix),
                  f"no painted frame carried part of the body without the "
                  f"endpoint (body full {body_full})")

    # ---- the rules that must not be retyped --------------------------------
    # lib/holdtiming.js exists so the Flip editor and the player cannot disagree
    # about which page is on screen at time t (see its header). A third surface
    # that re-derives that from frames and fps would be the same bug a third
    # time, and it would be invisible until somebody posted a flip with a hold.
    # Code only: these are absence checks, and a comment explaining why a thing
    # is absent must not read as the thing being present.
    src = source.read_js(ROOT / "skribl" / "static" / "inlineplayer.js")
    check("the in-post player reads per-page holds from lib/holdtiming.js",
          "SkriblHold" in src,
          "the rule lives in lib/, and this is the third surface to read it")
    check("the in-post player does not define its own hold clamp",
          "MAX_HOLD" not in src,
          "a second clamp is how flip.js and app.js disagreed in the first place")
    check("the in-post player reads the default canvas size from "
          "lib/canvassizes.js",
          "SkriblCanvasSizes" in src)
    assets = (ROOT / "skribl" / "templates" / "skribl"
              / "_skribl_inline_player.html").read_text(encoding="utf-8")
    for lib in ("lib/holdtiming.js", "lib/canvassizes.js"):
        check(f"the embed macro actually loads {lib}", lib in assets,
              "reading a global nothing loads is a silent fallback, not a shared rule")

    # ---- THE POSTER CROP, MEASURED AGAINST THE MODULE THAT DEFINES IT ------
    #
    # The idle poster is /s/<id>/card.png with its brand strip cropped off, and
    # the crop lives in inlineplayer.css as two percentages. A stylesheet cannot
    # read a JavaScript module, so those two numbers are the one place this
    # design can silently drift from the card editor_post.js actually
    # composites. Rather than regex the CSS, measure what the browser RENDERED
    # and compare it to lib/sharecard.js's own arithmetic: if the card's layout
    # moves and only one side is updated, this fails.
    cp = b.new_page(viewport={"width": 620, "height": 900})
    browsing.goto(cp, BASE, "/feed")
    # INJECTED, NOT SHIPPED. The comparison below needs sharecard.js's
    # arithmetic in THIS page to check the CSS literals against it — and until
    # v281 the macro loaded it for every host to get it here, 5,210 B of a
    # 32,000 B budget for a module the page never calls. The check is the same
    # check; only who pays for it changed.
    #
    # evaluate(), NOT add_script_tag(). The latter inlines the source, and this
    # page's CSP is `script-src 'self' 'nonce-...'`, so Chromium refuses it —
    # which is verify_csp.py's subject matter arriving as a side effect and is
    # the right answer. evaluate() runs through the debugger protocol and is
    # not a page script, so the module's IIFE installs window.SkriblShareCard
    # without the page ever being allowed to load one.
    # WHAT THE POSTER LANDS ON. These fixtures carry no thumbnail (see the note
    # at POST_PUBLIC), so the bytes behind every poster here are the server's
    # fallback — which used to be the branded 1200x630 share card, cropped by
    # the rule below into a fragment of a wordmark (v287 audit SK-BUG-006).
    # fetch() reports the URL a redirect landed on; the <img> cannot.
    _landed = cp.evaluate("""async () => {
        const img = document.querySelector('.feed .skribl-inline-poster, .skribl-inline-poster');
        const r = await fetch(img.getAttribute('src'));
        return r.url; }""")
    check("a post with no thumbnail does NOT land its poster on the branded card",
          "og-card" not in _landed, f"landed on {_landed}")
    cp.evaluate((ROOT / "skribl" / "static" / "lib" / "sharecard.js")
                .read_text(encoding="utf-8"))
    # A BOX WITH NO SIZE. Every fixture here carries its canvas size, so every
    # post in this feed takes its drawing's shape (v322) and shows its poster
    # by fitPoster(); the band crop below is what a post WITHOUT a size shows
    # -- a row from before the column, a host that does not pass it -- so it
    # is measured on one: the page's own template, cloned as feed.js clones
    # it, with no size written in.
    cp.evaluate("""(id) => {
        const t = document.getElementById('skriblPostTpl').content.cloneNode(true);
        const box = t.querySelector('[data-skribl-inline]');
        box.setAttribute('data-skribl-id', id); box.id = 'bandBox';
        const img = box.querySelector('.skribl-inline-poster');
        img.setAttribute('src', img.getAttribute('src').replace('__ID__', id));
        const holder = document.createElement('article');
        holder.appendChild(t);
        document.getElementById('feedList').appendChild(holder);
        window.SkriblInline.mount(holder); }""", id_a)
    geom = cp.evaluate("""() => {
        const el = document.getElementById('bandBox');
        const img = el.querySelector('.skribl-inline-poster');
        const box = el.getBoundingClientRect(), pr = img.getBoundingClientRect();
        // The poster's percentage height and top resolve against the PADDING
        // box, not the border box — the box carries a 1px border, which is
        // enough to put a ratio 0.9% out and read as a drift that is not there.
        const h = el.clientHeight, w = el.clientWidth;
        const band = window.SkriblShareCard.band();
        return { boxAspect: box.width / box.height,
                 wantAspect: band.aspect,
                 scale: pr.height / h, wantScale: band.scale,
                 offset: (box.top - pr.top) / h,
                 wantOffset: band.offset }; }""")
    # THE BOX MUST NOT BE NARROWER THAN THE WIDEST CANVAS A DRAWING CAN HAVE.
    # The side crop is symmetric and the drawing is centred in the card, so it
    # can only ever remove the card's dark ground — UNTIL the box is narrower
    # than the drawing, at which point it starts cutting the picture. Nothing
    # about that failure is loud: a wide drawing simply loses its edges in the
    # feed and looks fine in the player. Asserted against lib/canvassizes.js, so
    # adding a wider preset fails here rather than there.
    widest = cp.evaluate("""() => {
        const S = window.SkriblCanvasSizes.SIZES;
        return Math.max.apply(null, S.map(s => s.w / s.h)); }""")
    check("the in-post box is at least as wide as the widest canvas preset, so "
          "the side crop can never cut a drawing",
          geom["boxAspect"] >= widest - 0.005,
          f"box {geom['boxAspect']:.4f} vs widest preset {widest:.4f}")
    check("and no wider than the card's band, so it is not showing dead ground",
          geom["boxAspect"] <= geom["wantAspect"] + 0.005,
          f"box {geom['boxAspect']:.4f} vs band {geom['wantAspect']:.4f}")
    check("the poster is scaled by exactly what lib/sharecard.js says",
          abs(geom["scale"] - geom["wantScale"]) < 0.01,
          f"{geom['scale']:.4f} vs {geom['wantScale']:.4f}")
    check("the poster is offset by exactly what lib/sharecard.js says, so the "
          "brand strip lands outside the box",
          abs(geom["offset"] - geom["wantOffset"]) < 0.01,
          f"{geom['offset']:.4f} vs {geom['wantOffset']:.4f}")

    # THE PLAYER'S OWN COPY OF THE CARD'S ARITHMETIC (v309). fitPoster() frames
    # the idle poster onto the drawing's rect, which needs drawingRect()'s
    # constants and the plate's radius and hairline -- and it inlines them
    # rather than loading lib/sharecard.js, for the reason the macro's note
    # gives: a page that only DISPLAYS Skribls is not charged for the module
    # that COMPOSES one. That is the right trade and it is also how two files
    # drift apart, so the literals are read out of the player and compared to
    # the module evaluated above.
    #
    # READ FROM THE STRIPPED SOURCE, NOT THE FILE. A regex over the raw file
    # would happily match a number inside a comment explaining the number --
    # which is the "check the mechanism, not the word" failure this tree has
    # hit three times. jsstrip removes every comment first, so what is matched
    # is a declaration.
    sys.path.insert(0, str(ROOT))
    from skribl.jsstrip import strip_bytes as _strip                # noqa: E402
    _ipsrc = _strip((ROOT / "skribl" / "static" / "inlineplayer.js").read_bytes()).decode()
    _lits = {k: int(v) for k, v in re.findall(
        r"\b(CARD_W|CARD_H|AREA_W|AREA_H|FOOT|PLATE_R|PLATE_IN)\s*=\s*(\d+)\b", _ipsrc)}
    _mod = cp.evaluate("""() => { const S = window.SkriblShareCard;
        return { CARD_W: S.CARD_W, CARD_H: S.CARD_H, AREA_W: S.AREA_W,
                 AREA_H: S.AREA_H, FOOT: S.FOOTER,
                 PLATE_R: S.PLATE_R, PLATE_IN: S.PLATE_LW }; }""")
    check("the in-post player's inlined card constants are all seven of them",
          set(_lits) == set(_mod),
          f"found {sorted(_lits)} against {sorted(_mod)} \u2014 a constant that "
          f"stopped being a declaration stops being compared, silently")
    check("...and every one equals lib/sharecard.js",
          _lits == _mod,
          f"{_lits} against {_mod} \u2014 the player inlines these to save a host "
          f"the module; this row is what stops the copy drifting from it")

    # AND THE SAME NUMBERS ON THE OTHER SIDE. The card is composited from this
    # module's geometry too — by lib/postedcard.js, which the EDITORS load and a
    # feed does not (it has no drawing to composite; see that file's header). If
    # the compositor stopped reading sharecard.js, the crop above would be
    # measuring a rectangle nothing puts the drawing in.
    pc = (ROOT / "skribl" / "static" / "lib" / "postedcard.js").read_text(encoding="utf-8")
    check("the card compositor places the drawing using lib/sharecard.js",
          "SkriblShareCard" in pc and "drawingRect" in pc,
          "otherwise the two sides derive the same rectangle independently")
    for tpl, label in ((["skribl_editor.html"], "Pad"), (["skribl_flip.html"], "Flip")):
        body = (ROOT / "skribl" / "templates" / "skribl" / tpl[0]).read_text(encoding="utf-8")
        check(f"{label} loads lib/sharecard.js, so the composite uses it",
              "lib/sharecard.js" in body)
    cp.close()

    # ---- what a host downloads --------------------------------------------
    # A RATCHET, in the same spirit as verify_player_isolation.py's: the number
    # is the floor this landed on, not a target, and the next kilobyte has to
    # argue for itself. The in-post player's entire reason for existing is that
    # it is small; a version of it that grows toward app.js should fail here
    # rather than be discovered on somebody's feed.
    #
    # MEASURED AT THE URLs THE PAGE ACTUALLY REQUESTS, bust and all. Fetching
    # /static/skribl/inlineplayer.js bare measures the wrong thing:
    # skribl/jsstrip.py removes comments from the RESPONSE only for the file's
    # real content bust (verify_assetcache.py explains why a fabricated one buys
    # no work), and this file is mostly comments. Bare it reads 28,739 B; what a
    # host downloads is a third of that. A ratchet on the unstripped number
    # would price every explanatory comment as if it shipped.
    #
    # THE CSS IS STRIPPED TOO, since v315 (SK312-004 in security.py: the same
    # cache and the same busted-only rule), so a comment in inlineplayer.css
    # costs a host nothing, and moving prose out of it no longer pays for a
    # raise (this said otherwise until the post box preview's raise found it
    # out). Product reasoning still belongs in inlineplayer.js's header, where
    # one reader finds it; the stylesheet keeps the numbers and a pointer.
    #
    # THE RULES, which are what survives of the per-raise history git holds:
    #
    #   PIN JUST ABOVE THE MEASURED FLOOR, every time.
    #
    #   SPEND AGAINST A RAISE BEFORE ASKING FOR IT -- compact the module,
    #   delete what the new code replaces.
    #
    #   SAY WHICH CALLER PAYS. The transport on the player handle is used by
    #   /library, not by a feed, so a feed pays for something it never runs:
    #   that is the honest cost of three surfaces that cannot disagree about how
    #   a drawing replays, and carving it out would put a second request on the
    #   profile to save a third of a kilobyte on the feed. The loop control, by
    #   contrast, is paid for by the caller that wants it.
    #
    #   A NUMBER IN PROSE IS NOT CHECKED. Two ratchets in this tree once stated
    #   contradictory sizes for lib/audiosession.js, each looking corroborated
    #   by the other, and the stale one was quietly holding 500 B of slack open.
    #   An outside review caught it; no gate could.
    #
    #   MEASURE A FEATURE ON ONE SURFACE WITH IT ABSENT. The obvious
    #   cross-surface comparison is confounded -- an opaque control scores worse,
    #   because the two players fit the drawing to different boxes.
    # v315: 37,200 -> 36,800. The title line cost ~340 B of CSS and was paid
    # for by moving ~740 B of the stylesheet's header, which was reasoning
    # rather than values, into inlineplayer.js's (stripped) header. Measured
    # after both: 36,763 B.
    # RAISED (Blooby's card, owner: the card drawn once and kept under the
    #   waving pages), for one named cost: +1,014 B, the page underneath --
    #   lib/holdtiming.js underOf() (+457) and this player painting it once,
    #   offscreen, and drawing it under each page in its range (+684). Spent
    #   first: the round before it (the looped stretch) had already retired the
    #   old clock and moved the export's slot order out of the lib; nothing in
    #   these paths was left to delete. 37,814 B measured.
    # RAISED (owner: "squeeze the long pauses" ... "raise limits"), for one
    #   named cost: +81 B, lib/holdtiming.js's squeezed clock (playTimes), which
    #   spanMs and dueCount now read so a drawing page's pauses play as a beat.
    #   Spent first: the clock was compacted, spanMs lost a check the fallback
    #   made dead, dueCount a Math.max the clock made dead. 37,931 B measured.
    # RAISED (the owner's replay picks: "the author picks the default speed"),
    #   for one named cost: +289 B, the author's start -- a post's `playSpeed`
    #   read in adopt() by lib/replayline.js fromPost()'s rule, written out
    #   here rather than loading that module (7.8 KB a host would pay), and a
    #   Flip resetting it. Spent first: nothing in adopt() was dead; the rule
    #   is one loop and one expression. 38,239 B measured.
    # RAISED (the in-post player, owner: "bring Pad's watching experience into
    #   the post ... it's critical"; "all yes"), for four named costs, every
    #   one paid by every page that shows a post, because the line is there at
    #   rest:
    #     lib/replayline.js  +8,347  the Pad's own line and scrubber -- the
    #                                module, not a copy, so a post cannot say
    #                                or offer speeds differently from the Pad
    #                                and /s/<id> (this ratchet once paid 289 B
    #                                to keep it out; the line is the reason to
    #                                pay for it now)
    #     lib/scrubkeys.js   +1,604  the keyboard half every scrubber here has
    #     inlineplayer.css   +4,433  the line, the shaped box, the v4 button
    #     inlineplayer.js    +5,646  the line at rest from the listing, a
    #                                Flip's pages painted in the scrubber (here,
    #                                through the module's `draw` hook, so the
    #                                Pad and /s/<id> do not carry them), the
    #                                stored shape read, scrub, speed
    #   Spent first: the sheet's new rules carry no prose (their reasoning is
    #   in the script's header) and are one line each; the old wash behind the
    #   play button and its shadow are gone. 58,227 B measured; then +42 B
    #   when the words row stopped taking taps (A11Y 10 found the scrubber's
    #   and loop's 44px reach covered where they meet it): 58,292 B measured.
    # RAISED (the Pad plan, step 3, for this player: a long post scrubs from the
    #   nearest copy of its ink, not from zero), for one named cost, after
    #   spending: +3,831 B --
    #     lib/seekcache.js  +2,810  the copies -- the module the Pad's preview
    #                               and /s/<id> already use -- with the source
    #                               and put hooks this player needs, because its
    #                               photo is a layer of its own that an eraser
    #                               reveals, so it copies its ink and not its
    #                               canvas
    #     inlineplayer.js   +1,021  the compositor's ink layer and seed, the
    #                               repaint that starts from a copy, and the
    #                               suite's readout of where a seek started
    #   Spent first (-458 in inlineplayer.js): the copies are taken from inside
    #   replayTo's own loop (the module's tap) rather than by a second draw loop
    #   of its own. 62,123 B measured.
    # RAISED (the first far jump races there, owner: "yes, A" from the mock),
    #   for one named cost, after spending: +1,416 B, paid by every page that
    #   shows a post, because a scrub is there at rest --
    #     lib/seekcache.js  +790  far() and race(): when a jump races, and its
    #                             slices a frame -- the module /s/<id> and the
    #                             Pad use, so the three cannot race differently
    #     inlineplayer.js   +626  the race in render(), Play waiting for the
    #                             landing (and a tap, a key or a drag taking it
    #                             back), and the suite's readout of a race
    #   Spent first (-204 in inlineplayer.js, -74 in lib/seekcache.js): the
    #   tap and the key go through toggle() rather than each carrying it, the
    #   playing and paused looks are one helper, and the module dropped what no
    #   caller read. 63,539 B measured.
    # RAISED (a drawing that can't be shown says so kindly, the owner's pick
    #   from the skribls.net mock), for one named cost: +1,432 B, paid by every
    #   page that shows a post, because the words have to be there before
    #   anything fails --
    #     inlineplayer.js   +1,017  the two answers (gone, and worth another
    #                               try), their words, the box's name, the
    #                               retry, and the pencil mark
    #     inlineplayer.css    +415  the page's ground and type, the rest of the
    #                               box hidden and the line stepping away; the
    #                               old dark error pill's rule is gone
    #   64,971 B measured.
    # RAISED (a Flip's link opens on the page its card shows, the owner's pick
    #   A from the Blooby mock), for one named cost: +296 B, lib/holdtiming.js
    #   posterOf, the poster page as one rule for Flip's card and the /s/
    #   player. WHICH CALLER PAYS: every page that shows a post, for a function
    #   only the /s/ player and Flip run -- this player rests on the card
    #   itself. Carving it into a module of its own would put a request on both
    #   of those to save a host less than a third of a kilobyte, the trade the
    #   rules above already declined once. Spent first: posterOf was written as
    #   two findIndex calls rather than loops (-22). 65,267 B measured.
    # RAISED (the Gallery's cards take their drawing's shape one to a row and
    #   stay 16:9 two to a row, the owner's pick C from the Gallery mock), for
    #   one named cost: +119 B in inlineplayer.js, me.shape(on), the box's
    #   shape switched either way after it is attached, with the poster framed
    #   again for the new box. WHICH CALLER PAYS: every page that shows a post,
    #   for a switch only the Gallery throws today; it is the same few lines
    #   that shape a post at attach, made callable, so a host pays for the
    #   wrapper and not for a second copy. Spent first: its note is one line
    #   (fitPoster's own says why the poster must follow the box). 65,386 B
    #   measured.
    # RAISED (a bug fix, owner's iPhone: "Why is it jumpy ... It does it at 1x
    #   too"), for one named cost: +485 B -- lib/holdtiming.js untie(), which
    #   spreads a bundle of points that arrived together over the moment
    #   before it, and inlineplayer.js's line applying it to the timeline.
    #   WHICH CALLER PAYS: every page that shows a post, and every post it
    #   shows plays smoothly for it. Spent first: one line per caller, untie()
    #   taking the timeline as it is (-137 here). 65,871 B measured.
    # RAISED (a Gallery card says how it was drawn, "drawn in 15 sec", in the
    #   drawing's corner, the owner's pick A after v324), for one named cost:
    #   +722 B -- inlineplayer.js reading the post's line where there is no
    #   line to put it in, and writing the drawing's corner where fitPoster
    #   already knows it; inlineplayer.css the pill (.is-says), three rules.
    #   WHICH CALLER PAYS: every page that shows a post, for a look only a
    #   line-less box takes (the Gallery's cards); a host with the line
    #   already says it there. Spent first: the CSS is three dense rules and
    #   one line of pointer. 66,593 B measured.
    # RAISED (a bug fix, owner's iPhone after #516: "It goes away when scrolled
    #   out of sight then come back and blank screen"; "It goes away even if
    #   it's playing and I scroll it out of view"), for one named cost:
    #   +280 B -- the observer pausing a post that leaves the screen and
    #   carrying it on when it comes back, where it settled it to the start;
    #   settle() putting the card back on top (the canvas at time zero was
    #   left over it: a blank page) and look() bringing the canvas back on a
    #   play; inlineplayer.css the pill's spinner where its arrow was. WHICH
    #   CALLER PAYS: every page that shows a post, and every post scrolled
    #   past keeps its place for it. 66,873 B measured.
    # RAISED (the Gallery card's pill is glass, light over a light drawing and
    #   dark over a dark one, the owner's pick D after v324), for one named
    #   cost: +1,387 B -- inlineplayer.css the glass, its dark tone and its
    #   hover (dense rules, one line of pointer); inlineplayer.js tone(),
    #   reading the card's lower-left off the card already on screen, over
    #   white so a see-through card reads as it shows. WHICH CALLER PAYS:
    #   every page that shows a post, for a look only a line-less box takes
    #   (the Gallery's cards). 68,260 B measured.
    # RAISED (the owner's P5, pick A: the scrubber's clock rides over the
    #   finger), for one named cost: +394 B -- lib/replayline.js placing the
    #   bubble over a finger or a pen and keeping it on screen (+305), and
    #   inlineplayer.css fading the words under the line while it shows
    #   (+89). WHICH CALLER PAYS: every page that shows a post, because the
    #   scrubber is there at rest; it is the Pad's module, so a post cannot
    #   place the clock differently from the Pad and /s/<id>. 68,654 B measured.
    # RAISED (the Gallery card's fade takes its colours from the drawing, the
    #   owner's pick A after v326: "Smart fade is good"), for one named cost:
    #   +229 B -- inlineplayer.js tone()'s read of the card image becomes
    #   readCard(), handed to lib/fullbar.js with the card's frame (its width,
    #   the plate's round and inset), so the pill's glass and the card's fade
    #   read one drawing one way. The fade's own arithmetic, its read of the
    #   canvas and where the drawing is all live in lib/fullbar.js, which a
    #   host never loads (they were 1,912 B here in the first build). WHICH
    #   CALLER PAYS: every page that shows a post, for a look only the
    #   Gallery's cards take. 68,883 B measured.
    # RAISED (one full screen: the Gallery's and the Library's is the link
    #   page's, the owner's "why can't the gallery player look like the
    #   others? with the same scrubber and all?", then "All yes"), for one
    #   named cost: +449 B -- inlineplayer.js handing the line a post wears
    #   under it to a host's band (me.band), the clock it shows (me.clock: the
    #   artist's time, as the link page's) and the drawing's ground
    #   (me.ground), the wiring that was the line's own made one function
    #   (+431); inlineplayer.css the box in full screen as the whole frame, no
    #   border, round or ground of its own, so the drawing's reaches the
    #   screen's edges (+18). WHICH CALLER PAYS: every page that shows a post,
    #   for a band only the Gallery and the Library build; the scrubber and
    #   the speeds are the line's, so a host pays for the handle and not for
    #   a second copy. 69,332 B measured.
    # RAISED (the Gallery card's pill centred on the drawing's foot and always
    #   inside it, the owner's pick A after v326, and its glass picking by
    #   what reads, a "yes" from the same mock), for one named cost: +928 B --
    #   inlineplayer.js fitSays(), the words kept to the time on a drawing too
    #   narrow for them, measured on the real pill and again on a resize; the
    #   box's name carrying "drawn in ..."; tone() reading under the pill's
    #   new place and the contrast of both glasses' words there, with lum()
    #   (+890); inlineplayer.css the veil spanning the drawing and the words
    #   on one line (+38). WHICH CALLER PAYS: every page that shows a post,
    #   for a look only a line-less box takes (the Gallery's cards). 70,260 B
    #   measured.
    # RAISED (the in-post box's name says what a tap on it does next, after
    #   v326, the viewing pages' review: it said "Play this Skribl" while it
    #   played), for one named cost: +99 B -- inlineplayer.js look() naming
    #   the box "Pause this Skribl" while it plays and its own name again when
    #   it stops. WHICH CALLER PAYS: every page that shows a post, for a name
    #   a screen reader reads on every post. 70,359 B measured.
    # LOWERED (Blooby's first hello, as C): -9 B, attach()'s maxDpr, the
    #   hello's alone, becoming `dpr`, the name the player already gives that
    #   number. 70,350 B measured.
    # RAISED (a Flip's end, after v327: one that played once with Loop off,
    #   was taken to its end or sat at rest with no card showed its first
    #   page again, blank where that page draws itself), for one named cost:
    #   +131 B -- inlineplayer.js render() painting a Flip's last page whole
    #   at its end, as the editor's own replay does. Spent first: the rule is
    #   one test and one object, and the hello's workaround for the old end is
    #   gone (lib/hello.js, outside this sum). WHICH CALLER PAYS: every page
    #   that shows a post, for every Flip that reaches its end. 70,481 B
    #   measured.
    # RAISED (the owner's pick R2 of the recolour mock: a replay shows a
    #   line's new colour when it was given), for one named cost: +1,735 B,
    #   all inlineplayer.js -- the post's moments placed in its timeline, a
    #   moment painted into the compositor's ink layer or onto the canvas,
    #   the run ticked with the replay and kept through a scrub, and the
    #   fetch of lib/recolorplay.js (10,114 B) ONLY for a post that has
    #   recolours, which is why the module is not in this sum: the macro
    #   names it on inlineplayer.js's tag and nothing loads it otherwise.
    #   WHICH CALLER PAYS: every page that shows a post, for the hooks; a
    #   page showing a recoloured post, for the module, once. 72,216 B
    #   measured.
    # RAISED (the owner's yes to B after the desktop checks: a dot of the new
    #   colour on the scrubber where each line changed it), for a named cost:
    #   +1,758 B, all lib/replayline.js -- the moments found in the timeline
    #   the scrubber reads, and each dot's contrast against what is under the
    #   bar, ringed where it would not read. WHICH CALLER PAYS: every page that
    #   shows a post; the dots draw only for a post with recolours, once its
    #   drawing is there. 73,974 B measured.
    # RAISED (the owner's C, after v328: the glowing dot on a Flip page that
    #   draws itself, everywhere), for one named cost: +106 B, all
    #   inlineplayer.js -- render() handing the last revealed point of a
    #   drawing page to setNib while it plays, where it always passed null.
    #   WHICH CALLER PAYS: every page that shows a post, for every Flip with
    #   a Draw on page. 74,085 B measured.
    # RAISED (a bug fix, found building Match the beat: a post's box slid off
    #   its song about 12ms a second and started the song from its top after a
    #   pause), for one named cost: +226 B, all inlineplayer.js -- each pass
    #   carrying on from what its frame came late by, the passes' time kept
    #   (`lap`), and the song started where the drawing is. WHICH CALLER PAYS:
    #   every page that shows a post, for every post with music. Spent first:
    #   `lap` joins the clock's own line. 74,311 B measured.
    # RAISED (a bug fix, the owner's yes: a posted song that stalls keeps the
    #   pages with it, as the editor's Flip does), for one named cost: +1,267 B,
    #   lib/holdtiming.js and inlineplayer.js -- songClock, the song's time as
    #   heard (its context's from where the source began, less the speaker's
    #   delay), the drawing at the wall's pace waiting for it and easing onto
    #   it, never stepping back and waiting a second at most, begun where the
    #   box starts its song and ended where it stops, the frame taking its time
    #   from it. WHICH CALLER PAYS: every page that shows a post, for every post
    #   with music. Spent first: one guard where there were two, and the
    #   clock's flag left unset rather than set false. 75,578 B measured.
    # RAISED (a bug fix, the owner's "All yes": no click where the sound
    #   starts or stops), for one named cost: +762 B, all inlineplayer.js --
    #   its own copy of lib/audioloop.js glide, fadeIn and fadeOut, word for
    #   word (it loads neither that nor app.js): the box's play, pause and
    #   sound switch each over 5ms. WHICH CALLER PAYS: every page that shows a
    #   post, for every post with music. Spent first: the stop's fallbacks for
    #   a source with no gain of its own, which cannot happen, and a try
    #   around a disconnect, which cannot throw. 76,340 B measured.
    # RAISED (the owner's "all yes" after the desk test: a post's song past
    #   2x "just sounds like a weird constant noise"), for one named cost:
    #   +147 B -- lib/replayline.js songRate, the one rule the Pad and a link
    #   keep too, and inlineplayer.js asking it: the song pitched with the
    #   drawing between half and double and at its own speed past them, from
    #   where it would be, the song's clock kept only while they share a pace.
    #   WHICH CALLER PAYS: every page that shows a post, for every post with
    #   music. Spent first: nothing to spend; the rule is one comparison.
    #   76,487 B measured.
    # RAISED (the owner's "all yes" to A of "Text, Song and Drafts": "maybe
    #   should have the option of music replay speed too?"), for one named
    #   cost: +1,268 B -- the Song choice with the speeds: lib/replayline.js
    #   +626 (its pill, the rule with the viewer's pick, what is lit),
    #   inlineplayer.js +169 (the post's three hooks), inlineplayer.css +473
    #   (its place 14px over the speeds, its quiet label, its two choices on
    #   one line, a narrow phone's room and words). WHICH CALLER PAYS: every
    #   page that shows a post. Spent first: the choice shares the speeds' tap
    #   and lit loop (-175 B), and its restart is applyRate's (-47 B).
    #   77,755 B measured.
    # RAISED (a bug fix: main red after #776, a choice spilling out of the
    #   Song pill at 320 in DejaVu Sans, the face CI draws a post in), for one
    #   named cost: +51 B -- inlineplayer.css wraps a whole choice to a second
    #   row where a face cannot hold it on one. 77,806 B measured.
    # RAISED (the owner's "Yes" to B of the post box preview mock: the drawing
    #   in a post box takes its own shape, kept short), for one named cost:
    #   +218 B -- inlineplayer.css +115 (the preview's cap at min(45vh, 360px)
    #   and its left edge), inlineplayer.js +103 (adopt() shaping an
    #   is-preview box from the payload, and shape() taking the size it is
    #   given). WHICH CALLER PAYS: every page that shows a post, for a box only
    #   a composer has; a stylesheet of the composer's own would be a tenth
    #   asset to save a tenth of a kilobyte. Spent first: shape() reads the
    #   size it is given without a second test (-13 B); the stylesheet's
    #   comments are stripped from the response now, so moving prose out of
    #   it buys nothing. 78,024 B measured.
    # RAISED (the owner's pick A for a Skribls page on a host's site: two
    #   across on a phone, each tile's line trimmed to its time), for one named
    #   cost: +164 B, all inlineplayer.css -- the line a container, and under
    #   240px of its own width the speeds and the words before them hidden,
    #   "Drawn in 15 sec" (a Flip's "10 pages") kept. WHICH CALLER PAYS: every
    #   page that shows a post, for a look only a narrow tile takes; a post's
    #   own width keeps the whole line (258px on a 320px phone). Spent first:
    #   one selector for the words after the time, not one for each kind
    #   (-11 B). 78,188 B measured.
    # RAISED (the owner's yes, Nov 12: a card with no picture keeps its dark
    #   fade), for one named cost: +175 B, all inlineplayer.js -- readCard
    #   answers null when nothing is painted in the box it reads (the blank
    #   stand-in), and puts the white behind the card after that test, not
    #   before it. WHICH CALLER PAYS: every page that shows a post. Spent
    #   first: the scan is the loop's own test (-7 B); testing one pixel would
    #   cost 72 B less and call a card empty wherever its first sample is
    #   clear, a guess this reader does not make. 78,363 B measured.
    # RAISED (a bug fix: main red after #873, Chrome's console warning that
    #   a canvas was read back twice without saying it would be), for one
    #   named cost: +30 B, all inlineplayer.js -- the card reader's canvas made
    #   with willReadFrequently. WHICH CALLER PAYS: every page that shows a
    #   post. Spent first: nothing to spend; it is one option. 78,393 B measured.
    # RAISED (the owner's D on the likes mock, Nov 13: a like keeps where the
    #   drawing was when it was tapped, from day one), for one named cost:
    #   +100 B, all inlineplayer.js -- playhead(), the read-only seam any host
    #   asks where the playhead is on the drawing's own clock and whether it
    #   runs (docs/INTEGRATION.md; the site reads it, Skribl never knows why).
    #   WHICH CALLER PAYS: every page that shows a post, for a line any host
    #   may call. Spent first: it reads the clock the player already keeps
    #   (curMs) rather than a second one, and returns the two answers and no
    #   more; state() could not be documented instead, its fields being the
    #   suite's. 78,493 B measured.
    # RAISED (the owner's "Yes" to way 3 on the likes mock, Nov 13: the
    #   site's heart on the drawing's own line, at its start, "a heart you
    #   can't miss"), for one named cost: +448 B, all inlineplayer.css -- the
    #   line's lead, a GENERAL seam: one control of any host's before the
    #   scrubber, in the loop button's dress (32px, its ground and ink, hover
    #   and focus ring), a 44px tap area, the scrubber giving it the room
    #   (docs/INTEGRATION.md, "A control at the line's start"). Skribl never
    #   knows what it is. WHICH CALLER PAYS: every page that shows a post, for
    #   a slot only a host that passes `lead=` fills; a stylesheet of its own
    #   would be a tenth asset to save under half a kilobyte. Spent first: the
    #   dress joins the loop's own rules for its ground and ink, its hover and
    #   its focus ring instead of repeating them, the tap highlight is the
    #   line's own (inherited), its selector names no element (`>*`), and the
    #   slot needs no display of its own: 570 B down to 448 with the focus
    #   ring added. 78,941 B measured.
    # RAISED (the owner's D on the likes mock, Nov 13, "Just put a smaller dot
    #   (same color as blooby blush) wherever someone likes it. If it doubles
    #   someone it gets redder.", then "All yes, b": the site's dots on the
    #   line and the hearts that rise from them), for one named cost: +2,300 B
    #   -- the line's MARKS, a GENERAL seam (docs/INTEGRATION.md, "Marks on the
    #   line"): a host's moments read from the box or given by marks(list)
    #   (+266), a 5px dot each where the line puts the moment by the
    #   playhead's own mapping, before the drawing comes as after it, dots
    #   that would overlap made one standing for all, each dot kept while it
    #   stands for the same moment so a change is one dot's, one that goes
    #   fading out (+1,141), and skribl:mark when the playhead reaches one in
    #   normal play, never on a scrub, a seek or a jump (+424), all
    #   inlineplayer.js (+1,831); inlineplayer.css the layer over the
    #   scrubber that takes no taps, the 5px dot in the host's --mark tokens
    #   by how many it stands for, its fade in (+469). Skribl never knows what
    #   a mark is; the site draws the hearts (likes.js). WHICH CALLER PAYS:
    #   every page that shows a post, for dots only a host that gives marks
    #   shows; a module of its own would be a tenth asset fetched by every
    #   page the site shows a post on, to save two kilobytes on a host's that
    #   gives none. Spent first: the merge one pass left to right (a joined
    #   dot never moves left, so it never needs a second), a dot's fade in by
    #   @starting-style with no script, its colours by one custom property
    #   each level falls back to, the playhead's frac() made the mapping both
    #   use rather than a second copy, no aria-hidden on a layer of empty
    #   elements, and no test for a Flip before its pages come (its line has
    #   no length to put a moment on): 2,807 B down to 2,300. 81,241 B
    #   measured.
    # RAISED (the owner's "Yes on everything", Nov 13: the calm card, the
    #   quick-patterns mock's B), for one named cost: +543 B -- a line that
    #   WAITS (skribl_inline line_waits=True; docs/INTEGRATION.md, "A line
    #   that waits"), a GENERAL seam: no room and nothing shown until the
    #   first play, the play button saying what the line would (the pill the
    #   Gallery's cards already wear), the first play opening it, gliding to
    #   its own height read off the line, and under Reduce Motion the room put
    #   there unseen (inlineplayer.js: openLine, the pill kept at rest;
    #   inlineplayer.css: the waiting and opening rules, and Reduce Motion's).
    #   WHICH CALLER PAYS: every page that shows a post, for an option only a
    #   host that asks for it uses (the site's cards). Spent first: the line's
    #   LEAD is retired, its slot, dress, focus ring and hover (the site's
    #   heart, its only user, is in the site's own row now); openLine written
    #   in one pass, one handler for both endings; the transitions' default
    #   timing left out. 81,784 B measured, against 81,241 before it.
    # RAISED (the owner's "yes to A and all your picks", Nov 16: full screen
    #   on a post, from a button at the end of its line), for one named cost:
    #   +256 B -- a post's own line LENT to the full screen's band and GIVEN
    #   BACK (inlineplayer.js: band() keeps the line's scrubber and words
    #   instead of refusing a player that has a line, unband() restores them
    #   wired as before, and the line's marks are left where they are while
    #   it is lent, +222), and the button hidden wherever the full screen is
    #   not loaded (inlineplayer.css, +34), so a host that does not pass
    #   full= or load skribl_full_assets() never shows a button that does
    #   nothing. The full screen itself (lib/postfull.js, postfull.css, the
    #   band's sheets and modules) is NOT here: skribl_full_assets() loads it
    #   apart, for the hosts that ask. WHICH CALLER PAYS: every page that
    #   shows a post, for the hand-back any host's full screen needs. Spent
    #   first: the band keeps the line's four parts as they were rather than
    #   building them again (which would lay a second strip in the scrubber),
    #   and the button's dress lives in postfull.css, not here. 82,041 B
    #   measured, against 81,785 before it.
    # LOWERED (a bug fix: main red after #961, CI's DejaVu Sans wrapping a
    #   comment's line under its buttons, where the speed chip's reach took
    #   the bottom of the full-screen button's 44px): -3 B, all
    #   inlineplayer.css -- Mute and Repeat at z-index 1 over the words' row
    #   (+10; Full screen's is in postfull.css, outside this sum), paid for by
    #   the line's controls repeating the base rule's display:flex (-13).
    #   82,038 B measured, against 82,041 before it.
    # RAISED (the owner's "All yes", Nov 19, to the Draw back mock: Draw back
    #   rising when a replay ends, its choice 2), for one named cost: +81 B,
    #   all inlineplayer.js -- the box sends `skribl:ended`, bubbling, once a
    #   replay that does not repeat comes to its end (docs/INTEGRATION.md, beside
    #   `skribl:mark`). What rises (the pills, their placing and words) is the
    #   site's own (social/static/posts.js, social.css), outside this sum.
    #   WHICH CALLER PAYS: every page that shows a post, for an event any host
    #   can answer. Spent first: the line written without spaces. 82,119 B
    #   measured, against 82,038 before it.
    # RAISED (the owner's "all yes", Nov 19, to the walkthrough's mocks, choice
    #   6: what a draw-back says), for one named cost: +393 B, all
    #   inlineplayer.js -- a host's own numbers for a drawing of several hands
    #   (docs/INTEGRATION.md, "A drawing of several hands"): `parts`, `people`
    #   and `by` in the line it hands over, said by the line ("Drawn in 15 sec +
    #   5 sec") and the play button ("Ana + Theo · 20 sec"), the button's words
    #   written as text now that a host's words can be in them. Whose hands,
    #   and whose names are said to whom, are the site's own (social/posts.py),
    #   outside this sum; lib/replayline.js is not touched (the line's lead
    #   carries the words). WHICH CALLER PAYS: every page that shows a post,
    #   for words any host that joins drawings can use. 82,512 B measured,
    #   against 82,119 before it.
    # RAISED (the owner's "All yes", Nov 20, to the crisp mock's B, its choice
    #   "the play pill on a drawing keeps its glass and takes a close shadow,
    #   wherever Skribl's player is"), for one named cost: +59 B, all
    #   inlineplayer.css -- the pill's shadow is a hairline (0 0 0 .5px) and
    #   1px/2px where it was 3px/12px, in each of its two tones. WHICH CALLER
    #   PAYS: every page that shows a post, for a pill with no soft shadow on
    #   any host's page. Spent first: nothing was there to spend; the two
    #   values are the whole of it. 82,571 B measured, against 82,512 before
    #   it.
    # RAISED (a bug fix: the colour audit of Nov 21, fix B, four keyboard stops
    #   that showed nothing), for one named cost: +18 B, all inlineplayer.css
    #   -- a line that waits says visibility: hidden, so its scrub, Repeat,
    #   Full screen and speed are not stops for the Tab key or a screen reader
    #   while nobody can see them. WHICH CALLER PAYS: every page that shows a
    #   post, for a host whose cards wait (line_waits=). Spent first: the one
    #   declaration is the whole of it; putting it in overflow's place would
    #   leave the line's unseen controls spilling past a box with no height.
    #   82,589 B measured, against 82,571 before it.
    # RAISED (Wrap, step 3, third part, the owner's "Keep going with the next
    #   step after", Dec 4: "Wrap, mocked", answer 7, "On a card, the tag does
    #   what Play does today"), for one named cost: +842 B, all inlineplayer.js
    #   -- a box the macro wrapped (data-skribl-wrap, docs/INTEGRATION.md)
    #   fetches lib/wrapopen.js once and opens at its first Play or scrub
    #   (unwrap: the picture that wears the paper goes, the box is called Play,
    #   and the drawing waits the lead the opening answers); where the module
    #   does not come it opens as any box plays; and the replay's own pieces
    #   lent to lib/paperdraws.js (SkriblInline.engine), so a paper that draws
    #   itself on a card is drawn by this player's renderer, never a third. The
    #   module, its sheet and the paper that draws itself are NOT here: only a
    #   page with a wrapped post fetches them (verify_jsstrip pins each). WHICH
    #   CALLER PAYS: every page that shows a post, for the box any host's
    #   wrapped drawing needs. Spent first: one loader for the two modules this
    #   player fetches for some posts alone, the recolours' and the paper's
    #   (-37 B), and the module's address read off this script's own tag, as
    #   the recolours' is. 83,431 B measured, against 82,589 before it.
    # RAISED (Wrap, step 4, the gift's music: "Wrap, mocked", answers 9 and
    #   10, both A), for one named cost: +1,389 B, all inlineplayer.js -- a
    #   box whose paper plays a tune asks lib/gifttune.js for its bytes once
    #   it is in view, as its tap fetches the drawing, and when its sound is
    #   switched on, only with the box's sound on (asked for in the tap, a
    #   phone's connection brought them after the hand over and the tune did
    #   not play), and plays it from the tap that opens it; the drawing's music
    #   waits for it and rises as it falls; a pause, the sound switch, Watch
    #   again and a card scrolled past once its drawing is over each answer
    #   for it, and the drawing's end does not stop it (the tune is the
    #   wrap's, not the drawing's music). The module is NOT here: only a page
    #   with such a box fetches it (verify_jsstrip pins it). WHICH CALLER
    #   PAYS: every page that shows a post, for the box any host's gift with a
    #   tune needs. Spent first: nothing new to spend; its loader is the one
    #   the recolours' and the paper's already share. 84,820 B measured,
    #   against 83,431 before it.
    # RAISED (the artist's Fade: the owner's B, Dec 5, a Fade row on the Wrap
    #   card), for one named cost: +75 B, all inlineplayer.js -- the box hands
    #   its paper's `fade` to lib/gifttune.js (its own pin, in verify_jsstrip),
    #   so a card's tune hands over and ends as its artist chose. WHICH CALLER
    #   PAYS: every page that shows a post, for a box whose paper plays a tune.
    #   Spent first: nothing to spend; it is one property read. 84,895 B
    #   measured, against 84,820 before it.
    # LOWERED (the photo's blur in the drawing's own pixels: the owner's "Yes
    #   on the blur", Dec 10), -14 B, all inlineplayer.js: a post whose photo
    #   is softened waits for lib/photoblur.js (NOT here: fetched for such a
    #   post only, verify_jsstrip pins it) and paints it in the drawing's own
    #   pixels with no rim; paid for in this file, the four modules it fetches
    #   for some posts now sharing one loader (need), the document it already
    #   named (doc) where it spelled it out, and the warning when
    #   lib/photofit.js is missing said in fewer words. 84,881 B measured;
    #   the ratchet follows it down.
    # RAISED (the Studio's sittings, the owner's "All yes" to round two,
    #   Dec 12: "over 3 weeks" in the chip): a drawing made across days says
    #   so after its time, on the pill and in the line under it, +551 B served
    #   (lib/replayline.js +373, madeOver() and the line's madeMs; inlineplayer.js
    #   +178, the pill's words and the line's option), 85,432 B.
    # RAISED (watching the sittings, round four's A, the owner's "Yes", Dec
    #   13): each sitting a chapter of the strip under a post, and which one
    #   is under your finger in the bubble, +1,348 B served (lib/replayline.js
    #   +1,207: the chapters, "sitting 4 of 9", and color-mix()'s colour read
    #   for the track; inlineplayer.js +141, its line's places handed to the
    #   strip), 86,780 B.
    # RAISED (the sharp one: the owner, Dec 13, of a drawing at rest in the
    #   feed, "The resolution on the feed images is poor compared to what they
    #   actually look like. Can that be fixed?", then "Yes"), for one named
    #   cost: +171 B served (inlineplayer.css +95, the .is-whole rule that
    #   lays the sharp picture on the box; inlineplayer.js +76, fitPoster
    #   leaving it unframed and naming the drawing's rectangle on it, for the
    #   pill's glass and the card's fade). The picture itself is the post's
    #   (/s/<id>/poster?w=l), fetched in the card's place, never beside it.
    #   WHICH CALLER PAYS: every page that shows a post, for the box any
    #   host's drawing posted since rests on (skribl_inline sharp=...). Spent
    #   first: the rule and the script's line written without spaces, the
    #   why in the script's comments (stripped). 86,945 B measured, against
    #   86,774 before it.
    # RAISED (the papers, A: the owner's "All yes", Dec 14, with leave to
    #   grow the player about 5 KB for them), for one named cost: +591 B
    #   served (inlineplayer.js: a post's paper read with its colour, the
    #   grain painted with the ground, its shadow laid over the canvas, and
    #   lib/grain.js named on the script's tag and fetched for a post on a
    #   paper alone, as the recolours' and the blur's modules are). The paper
    #   itself, 6,558 B, comes only with such a post (verify_jsstrip pins it).
    #   87,536 B measured, against 86,945 before it.
    # RAISED (the pens on the papers, B: the owner's "Yes to all", Dec 15,
    #   knowing "the player grows"), for one named cost: +1,564 B served
    #   (inlineplayer.js: a line's pen passed to its painters, each canvas
    #   carrying its own paper, a Pencil's see-through layer shown and laid
    #   through the paper's tooth, and a Pencil's whole line laid in its own
    #   box). Spent first: the tooth's layer work went to lib/grain.js, which
    #   only a post on a paper fetches (inlineplayer.js was +2,013 B before).
    #   89,100 B measured, against 87,536 before it.
    # RAISED (scratch to watch: the owner's "All yes", Dec 16, "everywhere a
    #   drawing plays"), for one named cost, a tenth asset: +3,398 B served.
    #   lib/tappause.js (3,646 B: the gesture every player shares, a
    #   sideways drag at the finger's speed and a hold that runs on fast,
    #   told apart from a tap in one place), so a post's drawing is a record
    #   under the finger as the link page's and the Pad's are; inlineplayer.js
    #   +48 B (the drawing handed to it), inlineplayer.css (its touch-action).
    #   Spent first: lib/replayline.js's own drawing drag went to the shared
    #   gesture (-361 B, the clock still riding over a finger). 92,498 B
    #   measured, against 89,100 before it.
    # RAISED (watercolor, step 1: the owner's "All yes", Dec 16), +1,621 B:
    #   inlineplayer.js's hooks for a post's water (the module fetched only
    #   for a drawing that has some, its water drawn between the ground and
    #   the ink, followed as it replays and dried at its end); the water's own
    #   code is lib/watercolor.js's, not counted here (-286 B went there
    #   first). 94,119 B measured.
    # RAISED (watercolor, step 2: Flip and the files), +1,248 B: a Flip's
    #   pages' paint in a post (each page's water under its ink, the page
    #   underneath's, a page that draws itself growing and drying its, the
    #   pages' pictures worked out ahead before its first frame, Play waiting
    #   for them). Spent first: the work-ahead's loop went into
    #   lib/watercolor.js (ahead), one for both players and Flip (-285 B).
    #   95,367 B measured.
    # RAISED (Let it dry in every replay, W1: the owner's "All yes", Dec 19),
    #   +175 B: inlineplayer.js's letDry and LET_DRY_MS, the cap on each gap
    #   of a post's replay, a Let it dry's kept up to a second, as app.js and
    #   the server's line keep it. Nothing to spend first: lib/watercolor.js
    #   arrives after the timeline is built. 95,542 B measured.
    # RAISED (Watching, your own replay settings, N4: the owner's "All yes,
    #   build it", Dec 19), +675 B: inlineplayer.js reads the viewer's own
    #   way of watching off <html> (hostWatch; docs/INTEGRATION.md): the
    #   start over the artist's pick (viewerStart, a Flip exempt), sound On
    #   with the tab's mute the latest word (soundOn), and the first tap's
    #   claim of the iPhone's audio session when sound starts on. Spent
    #   first: its comments, which the served file does not carry (-19 B of
    #   the code they sat in). 96,217 B measured.
    # RAISED (Plays, once or on a loop: the owner's "All yes", Dec 20), +82 B:
    #   inlineplayer.js starts a drawing its artist put on a loop with its
    #   loop pressed (adopt reads `playLoop`), unless a page or the viewer has
    #   set it on that player (loopSet). Spent first: a flag left undefined
    #   for false, the pick read as the boolean the server keeps (+101 B
    #   before). 96,299 B measured.
    # RAISED (X3, watercolor at 16x: the owner's "Yes to cal's picks", Dec
    #   21), +387 B: inlineplayer.js asks its drawing's water of a helper
    #   thread (adopt, the speed read as the helper starts), holds its clock
    #   where the paint is unless the drawing's song keeps it (frame, `led`),
    #   and lets the helper go when the post settles. Spent first: a guard
    #   the module makes needless, and the speed asked as the helper starts
    #   in place of a call for it (+501 B before). 96,686 B measured.
    # RAISED (Follow the music, a drawing fitted to its song: the owner's
    #   "Music yes to your picks", Dec 22), +1,740 B: its lines laid
    #   where its song has them (lib/holdtiming.js lay(), over half of it), the
    #   line saying it is in time (lib/replayline.js, and before it is
    #   fetched), and its song ended on its last beat as the drawing is done
    #   (frame, fadeOut's `by`). 98,426 B measured.
    # RAISED (a whole song, the owner's "All yes", Dec 22), +1,227 B: its song
    #   found behind its mark (lib/holdtiming.js songAt, and lay()'s rest under
    #   it, +575), and here (+652) the stretch of its file that plays, a Flip's
    #   pages going round until it is over, its own end, no dot on a finished
    #   drawing, and a long song let go when its post goes back to rest (80 MB
    #   of a phone's memory for three and a half minutes). 99,653 B measured.
    # RAISED (a short drawing draws itself again under a whole song, the same
    #   "All yes"), +1,263 B: its list laid that many times (lib/holdtiming.js,
    #   +913), the artist's own clock starting over with each
    #   (lib/replayline.js, +30), and here (+320) its ink taken off and faded
    #   over its own ground. 100,916 B measured.
    # RAISED (a post's page on a desk, the owner's "I guess E on the spacing",
    #   Dec 22), +101 B: a drawing shown larger than it was drawn is painted
    #   that much larger, so it fills the frame its card did (adopt). 101,017 B
    #   measured.
    # RAISED (what nobody can see yet waits its turn, the owner's speed session,
    #   "yes fix Home next", Dec 26), +537 B, all inlineplayer.js: where every
    #   player on the page stands, read together (mount); the ones more than a
    #   screen away finished one at a time as the page goes idle (later, turn);
    #   and a line that waits not painted while it does. It buys a Home that
    #   answers a finger sooner. 101,554 B measured.
    # RAISED (a drawing's words read where it is watched, FUTURE.md 6az step 4,
    #   the owner's "Yes to all" to it drawn, Dec 27), +566 B, all
    #   inlineplayer.js: what turns a paper over is named and fetched for a box
    #   that has the two tabs, and for no other (lib/twosides.js and what it
    #   reads, 0 B here); its words are played by this same player, which
    #   says "Written in" of them, leaves a finger on them to choose and to
    #   push, and copies no tall paper until somebody jumps; and a line open on
    #   one side of the paper is open on the other, neither side another post
    #   to the other. 102,120 B measured.
    # RAISED (a maker's name in place of the two tabs, the signature, Dec 28), +586 B, all inlineplayer.js: the name's own files named, and
    #   fetched for a box that has one and for no other (lib/signedname.js, lib/inklift.js, 0 B here); its drawing brought and not played
    #   (`load`), and what there is of it to be seen (`parts`). Spent first: what is made of that is the name's (+963 B before). 102,706 B
    #   measured.
    # RAISED (what a drawing shows, for somebody who can't see it, Dec 30: the
    #   owner's Yes to "Describe a drawing"), +437 B served (inlineplayer.js):
    #   the player's name says what is on the drawing before what a press
    #   does, playing or not (name()); a wrapped one only once it is open; and
    #   a host that lets its maker describe it on the page has the box say the
    #   new words at once (skribl:told), a wrapped one still to be opened; and
    #   one of several hands goes on saying whose they are, and their time.
    #   103,143 B measured.
    # RAISED BY A MEND (Dec 30), +30 B: a drawing's own photo says it has come, to whoever stands on it (a maker's name, which
    #   chose its ink for the bare paper before that and kept it). 103,173 B measured.
    # RAISED (a drawing's words in front of it, or posted on their own, Jan 1;
    #   FUTURE.md 6az: the owner's "a bloob should post without art behind it.
    #   Also, you should be able to post bloob first"), +1,380 B, all
    #   inlineplayer.js: a box that rests on its words says "writes itself",
    #   and is asked to play before what writes them has come, so the press is
    #   kept for them and the drawing under them never stirs; once they are
    #   here its picture is the drawing's own and its button says what the
    #   drawing's does, in the glass of its own ground, and not before it is
    #   out of sight; words that did not come are asked for by a tap, as a
    #   drawing's data is; and a drawing not posted yet with its words in front
    #   plays as it will be met. What lays them, and turns the paper, is not
    #   here (lib/twosides.js, for such a box alone). 104,553 B measured.
    # RAISED BY A MEND (Jan 1), +128 B: a drawing a host hands over before a
    #   part it needs has come (a watercolor's, a grained paper's) is waited
    #   for, where its composer had "This Skribl is not wired up." in the
    #   drawing's place for good. 104,681 B measured.
    EMBED_RATCHET = 104_681
    # THE RATCHET MEASURES DISPLAY, NOT COMPOSE, and the two are separate costs
    # paid by separate pages. Excluded here and measured on its own below:
    #   feed.js          the PREVIEW PAGE's own script (fetch the listing, clone
    #                    the macro) — a host writes that loop themselves.
    #   lib/composehost  the pad button's lifecycle. A host page that only shows
    #                    Skribls in a feed never composes one, so charging every
    #                    such page for it would price a cost nobody on that page
    #                    pays — the same reader-is-not-the-writer split that put
    #                    the card compositor in lib/postedcard.js.
    _compose_only = ("feed.js", "composehost.js")
    _all_urls = sorted(set(re.findall(
        r'(?:src|href)="([^"]*/static/skribl/[^"]+)"', feed_html)))
    embed_urls = [u for u in _all_urls
                  if not any(n in u for n in _compose_only)]
    total = 0
    served = {}
    for u in embed_urls:
        raw = urllib.request.urlopen(BASE + u if u.startswith("/") else u,
                                     timeout=20).read()
        served[u.split("/static/skribl/")[-1].split("?")[0]] = len(raw)
        total += len(raw)
    # The count is pinned so a new asset cannot join the embed unnoticed; the
    # loop above is what proves each one is actually served, because urlopen
    # raises on a 404. Named for the count it checks — it used to be called
    # "every asset the embed macro names is one the server serves", which is
    # the loop's job and not this line's.
    check("the embed macro names exactly the ten assets a host pays for (the tenth, lib/tappause.js, scratch to"
          " watch: Dec 16)",
          len(embed_urls) == 10 and any("/lib/tappause.js" in u for u in embed_urls), str(embed_urls))
    _embed_margin = EMBED_RATCHET - total
    check(f"the in-post player costs a host no more than {EMBED_RATCHET:,} bytes "
          f"of CSS and JavaScript",
          total <= EMBED_RATCHET,
          f"{total:,} B served ("
          + (f"{_embed_margin:,} B of margin left" if _embed_margin >= 0
             else f"OVER by {-_embed_margin:,} B") + "): "
          + ", ".join(f"{k} {v:,}" for k, v in served.items()))

    # THE COMPOSE COST, on its own ratchet. A host's composer page pays this and
    # a host's feed does not, so blurring the two into one number would hide
    # whichever grew. lib/composehost.js is the whole of Skribl's contribution
    # to the host side of compose mode — feed.js is this preview page's, not a
    # host's, and is excluded from both.
    # RAISED (Post as art, the Skribl site's art posts, step 2b: round six's
    #   A, its owner's "all yes", Dec 8), for one named cost: +342 B, all
    #   lib/composehost.js -- a host may offer art in the editor's own Post
    #   sheet (art(o), said again on every ready), take the art to its own
    #   onArt with its overlay still up, and say a refusal into the sheet
    #   (refuse(words)). WHICH CALLER PAYS: a host's composer page, for the
    #   offer any host that posts art needs. Spent first: the offer passed on
    #   as the host gives it (the editor checks every word of it), and refuse
    #   written in place (-287 B). 4,120 B measured, against 3,778 before it.
    # KEPT, AND PAID FOR (signed out, Make is Make: the cohesion review's third
    #   decision, Dec 9): kept() (+41 B, the host saying the art was kept, not
    #   posted, so the editor's sheet goes away) paid by destroy() clearing
    #   through clear(), the same lines (-133 B). 4,028 B measured.
    # LINES, AND PAID FOR (Draw back, Done, Post: the owner's 2A, Dec 11):
    #   underlay's `lines` and onDone's fourth argument (+35 B, which took main
    #   red after #1298: 4,063 B served), paid by create()'s refusal saying its
    #   reason in a comment, stripped before serving, and its few words in the
    #   error (-80 B). 3,983 B measured.
    # RAISED (kept while it is drawn, Dec 21: a drawing being made over a page
    #   went when that page did, and nothing somebody is making is lost),
    #   for one named cost: +1,381 B, all lib/composehost.js -- keep(key), what
    #   the editor is about to be opened for, under which it keeps the drawing as
    #   it is made (lib/composekeep.js, the editor's own page's to pay for);
    #   forget(key), once it is posted or taken out; one door's drawing never
    #   shown at another; the overlay held until what was kept is laid in, and
    #   the frame told its shape so nothing jumps. WHICH CALLER PAYS: a host's
    #   composer page, for a drawing that outlives the page. 5,364 B measured.
    # KEPT, AND PAID FOR (two tabs lose nothing, Dec 23: forget lets go of this
    #   page's drawing alone, never another tab's). The first cut put the whole
    #   rule in the host's file: 6,119 B, red here. The rule is the editor's
    #   side's now (lib/composekeep.js forget and gone, the editor's own page's
    #   to pay for); the host keeps one call into its frame, one test of one
    #   note and one word left for the next editor (+220 B: 5,584 measured
    #   before anything was paid), paid by one statement for the handle's
    #   state, one function where three places said "the editor is up", two
    #   constants used once said where they are used, and the refusal's reason
    #   in its comment (-222 B). 5,362 B measured.
    # RAISED (a drawing's own words go with it, FUTURE.md 6az step 3, Dec 27),
    #   +130 B: one option, `bloob`, said to the editor in its address, and not
    #   where the drawing answers another. 5,494 B measured.
    # RAISED (the pen is there as soon as the paper is, FUTURE.md 6bo 5, Dec 31),
    #   +62 B: what the box is for is said on its frame, so a line drawn before the
    #   editor's files have come is kept for it if the page goes first; and a
    #   draw-back's paper is their shape from the first frame. 5,556 B measured.
    # A DOOR ONTO THE WORDS, AND PAID FOR (a Bloob's own door in Make, FUTURE.md 6az, Dec 31):
    #   side(to), which side of the paper it comes up on, said for the one opening that asks
    #   (+255 B), paid by what a host says being checked once, by the editor that reads it, and
    #   no longer here as well (say, underlay, refuse), and by two notes on the frame written
    #   plainly (-270 B). 5,541 B measured, and the ratchet comes down to it.
    COMPOSE_RATCHET = 5_541
    _ch = [u for u in _all_urls if "composehost.js" in u]
    check("the feed page loads lib/composehost.js exactly once",
          len(_ch) == 1, str(_ch))
    if _ch:
        _ch_bytes = len(urllib.request.urlopen(
            BASE + _ch[0] if _ch[0].startswith("/") else _ch[0], timeout=20).read())
        check(f"the compose lifecycle costs a host no more than "
              f"{COMPOSE_RATCHET:,} bytes",
              _ch_bytes <= COMPOSE_RATCHET, f"{_ch_bytes:,} B served")

    # ---- THE DRAWING KEEPS ITS SHAPE (v305) --------------------------------
    #
    # The box is 16:9 because that is the widest canvas a drawing can have, so
    # every other shape has to letterbox inside it. It did not: the canvas was
    # given a definite CSS width AND height, which max-width/max-height then
    # clamped one axis at a time, so a 9:16 drawing was painted 386x217 rather
    # than 122x217 -- stretched 216%. Wrong since the file was written, on the
    # feed and in every host's embed, and caught by the owner on the profile's
    # stage, where it is large enough to see.
    #
    # MEASURED ON THE RENDER, not on the CSS: the aspect the eye gets is the
    # canvas's own bounding box, and it must equal the aspect of the bitmap
    # that was drawn. Three shapes, because the error's size depends on how far
    # the drawing is from 16:9 and one landscape fixture would have shown a
    # third of it. Two widths, because the box is fluid.
    print("\nIN-POST — a drawing keeps its own aspect in its box")
    for _label, _cw, _chh in (("9:16", 450, 800), ("4:3", 816, 612), ("1:1", 700, 700)):
        _pts = [{"x": 30 + i * 8, "y": 30 + i * 14, "color": "#e9ecf5", "size": 8,
                 "t": i * 30, "start": i == 0, "erase": False} for i in range(40)]
        _sid = json.loads(urllib.request.urlopen(urllib.request.Request(
            BASE + "/api/skribls", method="POST",
            data=json.dumps({"frames": [{"strokes": _pts, "strokeGroups": [len(_pts)]}],
                             "canvasSize": {"cssWidth": _cw, "cssHeight": _chh},
                             "title": f"aspect {_label}", "visibility": "public"}).encode(),
            headers={"Content-Type": "application/json"}), timeout=20).read())["id"]
        for _vw in (1280, 390):
            _ap = b.new_page(viewport={"width": _vw, "height": 900})
            browsing.goto(_ap, BASE, "/feed")
            _ap.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", _sid)
            _ap.wait_for_function("(id) => window.SkriblInline.find(id).state().state === 'playing'",
                                  arg=_sid, timeout=15000)
            _ap.wait_for_timeout(1200)
            _m = _ap.evaluate("""(id) => {
                const c = document.querySelector('[data-skribl-id="' + id + '"] .skribl-inline-canvas');
                if (!c) return null;
                const r = c.getBoundingClientRect();
                const box = c.closest('.skribl-inline').getBoundingClientRect();
                return { drawn: c.width / c.height, shown: r.width / r.height,
                         w: Math.round(r.width), h: Math.round(r.height),
                         bw: Math.round(box.width), bh: Math.round(box.height) }; }""", _sid)
            _ap.close()
            check(f"{_label} at {_vw}px: the drawing is shown at its own aspect, not the box's",
                  _m and abs(_m["shown"] - _m["drawn"]) < 0.02,
                  f"drawn {_m['drawn']:.3f}, shown {_m['shown']:.3f} "
                  f"({_m['w']}x{_m['h']} in a {_m['bw']}x{_m['bh']} box)" if _m else "no canvas")
            # ...AND IT STILL FITS. A letterbox that overflows the box is a
            # different defect with the same cause, and a check on the aspect
            # alone would pass straight through it.
            check(f"{_label} at {_vw}px: ...and it fits inside the box",
                  _m and _m["w"] <= _m["bw"] + 1 and _m["h"] <= _m["bh"] + 1,
                  f"{_m['w']}x{_m['h']} in {_m['bw']}x{_m['bh']}" if _m else "no canvas")

    # ---------------------------------------------------------------------------
    # THE AUTHORED PHOTO FIT REACHES THE FEED BOX.
    #
    # The in-post player hard-coded a centred cover and discarded photo.fit, so a
    # photo composed with Fit was letterboxed in the editor and on /s/<id> and
    # CROPPED here. Owner, from the profile stage: "the pug in the background FIT
    # the screen on the editor and the original player. now he is cut off."
    #
    # ASSERTED ON PIXELS, NOT ON THE ARGUMENT PASSED TO drawImage. A spy on the
    # call would pass just as happily if the module returned nonsense, and a
    # substring search for "SkriblPhotoFit" in the source would pass on this very
    # comment. The fixture is a SOLID-COLOUR photo four times wider than it is
    # tall on a 4:3 canvas, so the two modes are not subtly different pictures:
    # contain paints a band and leaves the top and bottom showing the background,
    # cover paints every pixel. Sampling three rows tells them apart with no
    # appeal to how the code is written.
    print("\nPHOTO FIT — a feed box shows the shape the author composed")
    import base64 as _b64, io as _io                                    # noqa: E402

    def _solid_photo(w, h, rgb):
        try:
            from PIL import Image                                       # noqa: E402
        except ImportError:
            return None
        _buf = _io.BytesIO()
        Image.new("RGB", (w, h), rgb).save(_buf, format="PNG")
        return "data:image/png;base64," + _b64.b64encode(_buf.getvalue()).decode()


    def _split_photo(w, h, left, right):
        """Two flat halves with ONE hard vertical edge down the middle.

        A solid colour is useless for a blur probe: blurring it returns itself,
        so an assertion built on one would pass whether or not the blur ran.
        An edge is the only thing a blur can be seen in."""
        try:
            from PIL import Image                                       # noqa: E402
        except ImportError:
            return None
        _im = Image.new("RGB", (w, h), left)
        _im.paste(Image.new("RGB", (w // 2, h), right), (w // 2, 0))
        _buf = _io.BytesIO()
        _im.save(_buf, format="PNG")
        return "data:image/png;base64," + _b64.b64encode(_buf.getvalue()).decode()


    _PHOTO = _solid_photo(1000, 250, (0, 200, 120))
    _EDGE = _split_photo(800, 600, (0, 200, 120), (255, 72, 176))
    if _PHOTO is None:
        print("  (Pillow missing: the photo-fit pins cannot build a fixture)")
    else:
        def _post_photo(pg, photo, **ph):
            """Post one Skribl whose only variable is the photo's own state."""
            _spec = dict(fit="cover", offset={"x": 0.5, "y": 0.5}, zoom=1,
                         opacity=1, blur=0)
            _spec.update(ph)
            _spec["data"] = photo
            return pg.evaluate("""async ([spec]) => {
                const r = await fetch('/api/skribls', {
                    method: 'POST', headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        title: 'photo state', visibility: 'public',
                        playbackMode: 'replay',
                        canvasSize: {cssWidth: 800, cssHeight: 600},
                        frames: [{
                            strokes: [{x: 100, y: 100, color: '#ff48b0', size: 8, t: 0, start: true},
                                      {x: 700, y: 500, color: '#ff48b0', size: 8, t: 200}],
                            strokeGroups: [2],
                            background: {color: '#101418'},
                            photo: spec}]})});
                return (await r.json()).id; }""", [_spec])

        def _post_with_fit(pg, fit):
            return pg.evaluate("""async ([photo, fit]) => {
                const r = await fetch('/api/skribls', {
                    method: 'POST', headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        title: 'fit ' + fit, visibility: 'public',
                        playbackMode: 'replay',
                        canvasSize: {cssWidth: 800, cssHeight: 600},
                        frames: [{
                            strokes: [{x: 100, y: 100, color: '#ff48b0', size: 8, t: 0, start: true},
                                      {x: 700, y: 500, color: '#ff48b0', size: 8, t: 200}],
                            strokeGroups: [2],
                            background: {color: '#101418'},
                            photo: {data: photo, fit: fit, offset: {x: 0.5, y: 0.5},
                                    zoom: 1, opacity: 1, blur: 0}}]})});
                return (await r.json()).id; }""", [_PHOTO, fit])

        _fp = b.new_page(viewport={"width": 1280, "height": 900})
        browsing.goto(_fp, BASE, "/skribl-pad")
        _id_contain = _post_with_fit(_fp, "contain")
        _id_cover = _post_with_fit(_fp, "cover")
        _id_faded = _post_photo(_fp, _PHOTO, opacity=0.4)
        _id_sharp = _post_photo(_fp, _EDGE, blur=0) if _EDGE else None
        _id_blurred = _post_photo(_fp, _EDGE, blur=12) if _EDGE else None
        _fp.close()

        _rp = b.new_page(viewport={"width": 1280, "height": 900})
        browsing.goto(_rp, BASE, "/feed")

        def _painted(sid):
            """Play the box, then wait until it has ADOPTED its payload and
            painted a centre that differs from its corner -- a state that
            includes the lazy fetch and the photo decode, which a fixed 1200ms
            stood in for. On a timeout, carry on so the probe row reports."""
            _rp.evaluate("(id) => { const p = window.SkriblInline.find(id);"
                         " if (p) p.play(); }", sid)
            try:
                _rp.wait_for_function("""(id) => {
                    const p = window.SkriblInline.find(id);
                    const c = document.querySelector('[data-skribl-id="' + id + '"] .skribl-inline-canvas');
                    if (!p || !p.state().loaded || !c || c.width <= 300) return false;
                    const x = c.getContext('2d');
                    const a = x.getImageData(1, 1, 1, 1).data;
                    const m = x.getImageData(Math.round(c.width / 2), Math.round(c.height / 2), 1, 1).data;
                    return Math.abs(a[0] - m[0]) + Math.abs(a[1] - m[1]) + Math.abs(a[2] - m[2]) > 30; }""",
                    arg=sid, timeout=8000)
            except PWTimeout:
                pass

        def _rows(sid):
            """Play the box through the module's own API, then sample it."""
            _painted(sid)
            return _rp.evaluate("""(id) => {
                const c = document.querySelector('[data-skribl-id="' + id + '"] .skribl-inline-canvas');
                if (!c || c.width <= 300) return null;
                const x = c.getContext('2d');
                /* A quarter across, clear of the fixture's one stroke: it runs
                   corner to corner through the centre, and a replay that rests
                   on its finished drawing (repeat off to start, Nov 15) leaves
                   it there, where a repeating one was mostly between passes. */
                const at = (fy) => { const d = x.getImageData(Math.round(c.width * 0.25),
                                                              Math.round(c.height * fy), 1, 1).data;
                                     return [d[0], d[1], d[2]]; };
                return {size: [c.width, c.height], top: at(0.06), mid: at(0.5), bot: at(0.94)};
            }""", sid)

        def _is_photo(px):
            return px and abs(px[0]) < 60 and abs(px[1] - 200) < 60 and abs(px[2] - 120) < 60

        _c = _rows(_id_contain)
        check("the probe is real: the contain box adopted a payload and painted",
              _c is not None and _c["size"][0] > 300 and _is_photo(_c["mid"]),
              f"{_c} — without the photo on screen at all, the rows below say nothing")
        if _c:
            check("a photo authored CONTAIN is letterboxed in the feed box, not cropped",
                  not _is_photo(_c["top"]) and _is_photo(_c["mid"]) and not _is_photo(_c["bot"]),
                  f"top={_c['top']} mid={_c['mid']} bot={_c['bot']} — photo at every "
                  f"row is cover, which is the authored fit being discarded")

        _v = _rows(_id_cover)
        check("the probe is real: the cover box adopted a payload and painted",
              _v is not None and _v["size"][0] > 300, str(_v))
        if _v:
            # THE OTHER ARM, so the assertion above cannot be satisfied by a player
            # that simply letterboxes everything it is given.
            check("...and a photo authored COVER still fills it",
                  _is_photo(_v["top"]) and _is_photo(_v["mid"]) and _is_photo(_v["bot"]),
                  f"top={_v['top']} mid={_v['mid']} bot={_v['bot']}")
        # ---- OPACITY AND BLUR, the last known fidelity gap ------------------
        #
        # THE HEADER OF inlineplayer.js DECLARED THIS ONE OPEN, which is the
        # honest half; the other half is that a photo authored at 40% painted
        # opaque in every feed box and in every host embed, while the editor
        # and /s/<id> both faded it. Those two use a real <img> behind the
        # canvas and let CSS do it; a feed box has one canvas and nothing else,
        # so the same choice has to be made with globalAlpha and ctx.filter.
        #
        # TWO PROPERTIES, TWO ASSERTIONS, never one. A single "the photo looks
        # different" row passes while one of the pair is still discarded, which
        # is the same trap as pinning one arm of a two-state control: an
        # opacity row is green on a tree that drops the blur, and a blur row is
        # green on a tree that drops the opacity. Each is measured by the thing
        # only it can change.
        def _mid(sid):
            _painted(sid)
            return _rp.evaluate('''(id) => {
                const c = document.querySelector('[data-skribl-id="' + id + '"] .skribl-inline-canvas');
                if (!c || c.width <= 300) return null;
                const x = c.getContext('2d');
                const px = (fx, fy) => { const d = x.getImageData(Math.round(c.width * fx),
                                                                 Math.round(c.height * fy), 1, 1).data;
                                         return [d[0], d[1], d[2]]; };
                /* Columns 4px either side of the photo's own hard edge, on an
                   800px-wide drawing. The first version sampled at 48% and
                   52% -- 16px out -- where CSS blur(12px) (stdDev 6px, so
                   2.7 sigma) has almost entirely resolved: it read 128 sharp
                   against 106 blurred and called a working blur missing. The
                   blur has to be measured where it acts. */
                return {mid: px(0.5, 0.5), lo: px(0.495, 0.5), hi: px(0.505, 0.5)}; }''', sid)

        _f = _mid(_id_faded)
        check("the probe is real: the faded box adopted a payload and painted",
              _f is not None, str(_f))
        if _f:
            # rgb(0,200,120) at 40% over the authored ground rgb(16,20,24) is
            # about (6, 92, 62). Full strength is (0, 200, 120). The green
            # channel is the discriminator and it is not close.
            _g = _f["mid"][1]
            check("a photo authored at 40% is FADED in the feed box, not opaque",
                  60 < _g < 130,
                  f"mid={_f['mid']} — green {_g}; ~92 is the authored 40% over "
                  f"the background, ~200 is the opacity being discarded")

        if _id_sharp and _id_blurred:
            _s2, _b2 = _mid(_id_sharp), _mid(_id_blurred)
            check("the probe is real: both edge boxes adopted a payload and painted",
                  _s2 is not None and _b2 is not None, f"sharp={_s2} blurred={_b2}")
            if _s2 and _b2:
                # ANTI-VACUITY FIRST: the unblurred fixture must actually show a
                # step, or "the blurred one is smoother" compares two smooth
                # things and means nothing.
                _step = abs(_s2["lo"][1] - _s2["hi"][1])
                check("the unblurred fixture really does carry a hard edge",
                      _step > 100,
                      f"lo={_s2['lo']} hi={_s2['hi']} — a {_step}-point step; "
                      f"without one there is nothing for a blur to soften")
                _soft = abs(_b2["lo"][1] - _b2["hi"][1])
                check("...and a photo authored BLURRED is soft across that edge",
                      _step > 100 and _soft < _step * 0.6,
                      f"the step is {_step} sharp against {_soft} blurred — a "
                      f"blurred photo that keeps its edge is the blur being "
                      f"discarded, which is what a feed box used to do")
        _rp.close()

    # ---------------------------------------------------------------------------
    # THE POST (v322, the owner's pick for the in-post player: "bring Pad's
    # watching experience into the post ... it's critical"; "all yes").
    #
    # The box takes the drawing's shape; under it, always, the Pad's line --
    # the scrubber in the drawing's shape and "Drawn in 15 sec · watching at
    # 1×", the speed in it a button -- with mute and loop beside the scrubber,
    # off the drawing; the play button is white with a thin purple edge. All of
    # it at rest, from the listing, because NOTHING FETCHES UNTIL SOMEBODY
    # ASKS: so each check below that is about rest also proves no payload was
    # fetched. Measured at a phone's width with touch, where the 44px targets
    # matter, on fresh pages so no earlier check's state leaks in.
    print("\nTHE POST — shaped to its drawing, the line under it, before anybody asks")
    # ITS OWN POSTS, made here: by now this suite has posted enough that its
    # first fixtures have left the top of the feed. Real recordings through
    # the Pad (post_one), one with sound, and the three-page Flip with holds.
    id_a, _e1 = post_one(b, "The post fixture")
    id_b, _e2 = post_one(b, "The post fixture, unplayed")
    id_m, _e3 = post_one(b, "The post fixture with sound", music=True)
    try:
        flip_id = post_flip("The post flip fixture")["id"]
    except Exception:
        flip_id = None
    check("the post's own fixtures were posted (fixture)", bool(id_a and id_b and id_m and flip_id),
          f"{id_a}, {id_b}, {id_m}, {flip_id}; {(_e1 + _e2 + _e3)[:2]}")
    _listing = json.loads(urllib.request.urlopen(BASE + "/api/skribls?limit=100", timeout=20).read())
    _items = _listing.get("items", _listing) if isinstance(_listing, dict) else _listing
    _by = {i["id"]: i for i in _items}
    _la, _lm = (_by.get(id_a) or {}).get("line") or {}, (_by.get(id_m) or {}).get("line") or {}
    _lf = (_by.get(flip_id) or {}).get("line") or {} if flip_id else {}
    check("the listing carries each post's line: the drawing's time, its replay's, the author's "
          "speed and the scrubber's shape",
          isinstance(_la.get("drawn"), int) and _la["drawn"] > 0 and isinstance(_la.get("play"), int)
          and "speed" in _la and re.fullmatch(r"[0-9a-z]{128}", _la.get("shape") or "") is not None
          and set(_la.get("shape") or "0") != {"0"}, json.dumps(_la)[:240])
    check("...and whether it has sound, so mute holds its place from the first paint",
          _la.get("sound") is False and _lm.get("sound") is True,
          f"{_la.get('sound')!r} / {_lm.get('sound')!r}")
    if flip_id:
        check("...and a Flip's line is its page count, not a drawing time",
              _lf.get("pages") == 3 and "drawn" not in _lf, json.dumps(_lf))

    _pp = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    _pg2 = _pp.new_page()
    _perrs, _preqs = [], []
    _pg2.on("pageerror", lambda e: _perrs.append(str(e)))
    _pg2.on("request", lambda r: _preqs.append(r.url)
            if re.search(r"/api/skribls/[A-Za-z0-9_-]+$", r.url) else None)
    browsing.goto(_pg2, BASE, "/feed")
    _pg2.wait_for_timeout(600)
    _POST = """(id) => {
      const el = document.querySelector('[data-skribl-id="' + id + '"]');
      const ln = el.nextElementSibling, r = el.getBoundingClientRect();
      const strip = ln && ln.querySelector('.rl-strip');
      let ink = 0; const tall = new Set();
      if (strip && strip.width) { const W = strip.width, H = strip.height, d = strip.getContext('2d').getImageData(0, 0, W, H).data;
        for (let i = 3; i < d.length; i += 4) if (d[i] > 0) ink++;
        /* THE SHAPE, NOT JUST INK: how tall each painted column is. An even
           placeholder track (no shape known) paints every column the same
           height, so it has one distinct height; a drawing has many. */
        for (let x = 0; x < W; x++) { let h = 0; for (let y = 0; y < H; y++) if (d[(y * W + x) * 4 + 3] > 0) h++; if (h) tall.add(h); } }
      return { aspect: r.width / r.height, w: +el.getAttribute('data-skribl-w'), h: +el.getAttribute('data-skribl-h'),
               line: !!ln && ln.classList.contains('skribl-inline-line'), on: !!ln && ln.classList.contains('is-on'),
               text: ln && ln.querySelector('.rl-text') ? ln.querySelector('.rl-text').innerText.replace(/\\s+/g, ' ').trim() : null,
               strip: strip ? strip.toDataURL() : null, ink: ink, heights: tall.size,
               height: Math.round((el.closest('article') || el).getBoundingClientRect().height * 10) / 10,
               fit: !!(ln && ln.querySelector('[data-r="fit"]') && !ln.querySelector('[data-r="fit"]').hidden) }; }"""
    _rest = _pg2.evaluate(_POST, id_a)
    _words = _pg2.evaluate("(ms) => window.SkriblReplayLine ? window.SkriblReplayLine.words(ms) : '?'", _la.get("drawn") or 0)
    # "long pauses skipped" joins the words when the replay skips a tenth or
    # more of the drawing's time (lib/replayline.js), which a hand's pauses
    # often do -- so the whole sentence is worked out from the listing too.
    _d, _p = _la.get("drawn") or 0, _la.get("play") or 0
    _said = f"Drawn in {_words} · watching at 1×" + (
        " long pauses skipped" if _d - _p >= _d / 10 and _d - _p >= 1000 else "")
    check("a post takes its drawing's shape: no bars beside it",
          _rest["w"] > 0 and abs(_rest["aspect"] - _rest["w"] / _rest["h"]) < 0.01,
          f"box {_rest['aspect']:.3f} vs drawing {_rest['w']}x{_rest['h']}")
    check("the line is under the drawing at rest, saying what it is, before any payload",
          _rest["line"] and _rest["on"] and _rest["text"] == _said
          and not _preqs, f"{_rest['text']!r} (expected {_said!r}); payload requests {len(_preqs)}")
    check("...over the drawing's shape, painted from the listing alone",
          _rest["ink"] > 200 and _rest["heights"] >= 4 and not _preqs,
          f"{_rest['ink']} painted pixels, {_rest['heights']} different column heights")
    if flip_id:
        _frest = _pg2.evaluate(_POST, flip_id)
        check("a Flip's line counts its pages and offers no Fit, before any payload",
              _frest["text"] == "3 pages · watching at 1×" and not _frest["fit"] and not _preqs,
              f"{_frest['text']!r}, Fit shown {_frest['fit']}")

    # THE FEED NEVER JUMPS, AND PRESSING PLAY CHANGES NOTHING UNDER THE DRAWING:
    # the same post height at rest, playing and paused, and the scrubber's
    # bars the same pixels before the drawing arrived and after it settled.
    _pg2.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", id_a)
    _pg2.wait_for_function("(id) => window.SkriblInline.find(id).state().state === 'playing'", arg=id_a, timeout=15000)
    _pg2.wait_for_timeout(900)
    _playing = _pg2.evaluate(_POST, id_a)
    _head = _pg2.evaluate("""(id) => { const ln = document.querySelector('[data-skribl-id="' + id + '"]').nextElementSibling;
        const h = ln && ln.querySelector('.rl-head'); return h ? parseFloat(h.style.left) || 0 : -1; }""", id_a)
    _pg2.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').click()", id_a)
    _pg2.wait_for_timeout(300)
    _paused = _pg2.evaluate(_POST, id_a)
    _pst = _pg2.evaluate("(id) => window.SkriblInline.find(id).state().state", id_a)
    check("a tap on the drawing pauses it, with the play button showing",
          _pst == "paused" and _pg2.evaluate("""(id) => getComputedStyle(document.querySelector('[data-skribl-id="' + id + '"] .skribl-inline-veil')).opacity""", id_a) == "1",
          _pst)
    check("the post is the same height at rest, playing and paused",
          _rest["height"] == _playing["height"] == _paused["height"],
          f"{_rest['height']} / {_playing['height']} / {_paused['height']}")
    check("the scrubber's playhead moves while it plays", 0 < _head < 100, f"{_head}%")
    _pg2.evaluate("() => window.SkriblInline.stopAll()")
    _pg2.wait_for_timeout(200)
    _settled = _pg2.evaluate(_POST, id_a)
    check("pressing play changes nothing under the drawing: the same bars before and after",
          _settled["strip"] == _rest["strip"] and _rest["strip"] is not None,
          "the strip repainted differently once the drawing arrived")
    check("...and the words stay the post's own", bool(_rest["text"]) and _settled["text"] == _rest["text"],
          repr(_settled["text"]))

    # THE PLAYER'S NUMBERS ARE THE LISTING'S: the server ported the clock, so
    # the line at rest and the drawing playing cannot disagree.
    _par = _pg2.evaluate("""async (id) => {
        const p = window.SkriblInline.find(id).state();
        const r = await fetch(document.querySelector('[data-skribl-id="' + id + '"]').getAttribute('data-skribl-api') + '/' + id);
        const j = await r.json(); const f = (j.skribl || j).frames;
        return { total: p.totalMs, drawn: window.SkriblReplayLine ? window.SkriblReplayLine.drawnMs(f[0].strokes) : -1 }; }""", id_a)
    check("the line's numbers are the player's: the replay's length and the drawing's time",
          abs(_par["total"] - _la.get("play", -9)) <= 1 and abs(_par["drawn"] - _la.get("drawn", -9)) <= 1,
          f"player {_par} vs listing play {_la.get('play')}, drawn {_la.get('drawn')}")

    # DRAG THE SCRUBBER OF A POST NOBODY HAS PLAYED: it fetches, and shows the
    # place it was dragged to, paused there with the poster gone.
    _SCRUB_AT = """(id) => { const ln = document.querySelector('[data-skribl-id="' + id + '"]').nextElementSibling;
        const b = ln && ln.querySelector('.skribl-inline-scrub'); if (!b) return null; b.scrollIntoView({block: 'center'});
        const r = b.getBoundingClientRect(); return [r.left, r.top + r.height / 2, r.width]; }"""
    _bar = _pg2.evaluate(_SCRUB_AT, id_b)
    if _bar:
        _pg2.mouse.move(_bar[0] + 4, _bar[1]); _pg2.mouse.down()
        for _k in range(1, 11):
            _pg2.mouse.move(_bar[0] + 4 + (_bar[2] * 0.5 - 4) * _k / 10, _bar[1]); _pg2.wait_for_timeout(30)
        _pg2.mouse.up()
        try:
            _pg2.wait_for_function("(id) => window.SkriblInline.find(id).state().loaded", arg=id_b, timeout=15000)
        except PWTimeout:
            pass
        _pg2.wait_for_timeout(300)
    _ds = _pg2.evaluate("""(id) => { const s = window.SkriblInline.find(id).state();
        return { state: s.state, frac: s.elapsedMs / s.totalMs,
                 poster: getComputedStyle(document.querySelector('[data-skribl-id="' + id + '"] .skribl-inline-poster')).opacity }; }""", id_b)
    check("dragging the scrubber of an unplayed post shows the place it was dragged to",
          _ds["state"] == "paused" and abs(_ds["frac"] - 0.5) < 0.06 and _ds["poster"] == "0", json.dumps(_ds))

    # THE SPEED IN THE LINE IS THE BUTTON. One tap opens the speeds over the
    # scrubber, one picks and closes, and the clock runs at it.
    _IN_LINE = """([id, sel]) => { const ln = document.querySelector('[data-skribl-id="' + id + '"]').nextElementSibling;
        return ln && ln.querySelector(sel); }"""
    _pg2.evaluate("(a) => { const n = (" + _IN_LINE + ")(a); if (n) n.click(); }", [id_b, ".rl-speed"])
    _pg2.wait_for_timeout(250)
    _open = _pg2.evaluate("(a) => { const n = (" + _IN_LINE + ")(a); return !!n && !n.hidden; }", [id_b, ".rl-chips"])
    _pg2.evaluate("(a) => { const n = (" + _IN_LINE + ")(a); if (n) n.click(); }", [id_b, '.rl-chips [data-r="2"]'])
    _pg2.wait_for_timeout(200)
    _sp = _pg2.evaluate("""(id) => { const ln = document.querySelector('[data-skribl-id="' + id + '"]').nextElementSibling;
        const ch = ln && ln.querySelector('.rl-chips'), tx = ln && ln.querySelector('.rl-text');
        return { rate: window.SkriblInline.find(id).rate(), closed: !!ch && ch.hidden,
                 text: tx ? tx.innerText.replace(/\\s+/g, ' ').trim() : '' }; }""", id_b)
    check("the speed in the line opens the speeds, and a pick plays at it and closes them",
          _open and _sp["rate"] == 2 and _sp["closed"] and "watching at 2×" in _sp["text"], json.dumps(_sp))

    # ...AND STILL WHEN THE SOUND LETS GO ON THE WAY. It was reported twice
    # that "the 1x speed does not change when clicked", of the Gallery's full
    # screen, and never reproduced; what can produce it is a throw after the
    # rate is set and before the words are. A pick sets the rate, then
    # rebuilds the sound on an AudioContext the browser may take away, and the
    # line repaints after the pick returns -- so a throw from the sound would
    # leave the player at 2x and the line at 1x, a control that looks dead
    # while working. applyRate catches it. The Gallery's and the Library's
    # band are this line (me.band), moved here from verify_gallery with the
    # control, because only a drawing WITH sound reaches the sound: this
    # suite's post with sound, playing.
    #
    # DRIVEN BY MAKING THE THROW HAPPEN: every AudioContext's `state` throws
    # for the length of one press, and the probe counts that it was read, so
    # a row that never reached the sound says so instead of passing.
    _pg2.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').scrollIntoView({ block: 'center' })", id_m)
    _pg2.wait_for_timeout(300)
    _pg2.evaluate("(id) => { const p = window.SkriblInline.find(id); p.setRate(1); p.play(); }", id_m)
    try:
        _pg2.wait_for_function("(id) => { const s = window.SkriblInline.find(id).state(); return s.loaded && s.state === 'playing'; }",
                               arg=id_m, timeout=15000)
    except PWTimeout:
        pass
    _lg = _pg2.evaluate("""(id) => {
        const p = window.SkriblInline.find(id);
        const ln = document.querySelector('[data-skribl-id="' + id + '"]').nextElementSibling;
        const btn = ln && ln.querySelector('.rl-speed');
        const B = window.BaseAudioContext && BaseAudioContext.prototype;
        const real = B && Object.getOwnPropertyDescriptor(B, 'state');
        if (!p || !btn || !real) return { missing: true };
        const out = { playing: p.state().state === 'playing', reads: 0 };
        Object.defineProperty(B, 'state', { configurable: true,
            get: function () { out.reads++; throw new Error('probe: the sound let go'); } });
        try {
            btn.click();
            const chip = ln.querySelector('.rl-chips [data-r="2"]');
            if (chip) chip.click();
        } finally { Object.defineProperty(B, 'state', real); }
        const tx = ln.querySelector('.rl-text');
        out.rate = p.rate();
        out.text = tx ? tx.innerText.replace(/\\s+/g, ' ').trim() : '';
        out.closed = ln.querySelector('.rl-chips').hidden;
        p.pause(); p.setRate(1);
        return out; }""", id_m)
    check("...and when the sound lets go on the way, the pick still plays at it and the line says so",
          not _lg.get("missing") and _lg["playing"] and _lg["reads"] > 0
          and _lg["rate"] == 2 and "watching at 2×" in _lg["text"] and _lg["closed"],
          json.dumps(_lg) + " — reads 0 is a probe that never reached the sound; "
          "2 with the line at 1× is the control that looks dead while working")

    # A FLIP'S SCRUBBER IS ITS PAGES, one equal segment each, not its clock.
    # Pages of 333, 667 and 333 ms: a quarter of the way along is three
    # quarters into page 1 (250 ms) where the clock would say page 2 (333),
    # and 70% is just into page 3 (1,033 ms) where the clock says page 2
    # (933). Halfway would not tell them apart -- both read 667.
    if flip_id:
        _fb = _pg2.evaluate(_SCRUB_AT, flip_id)
        _ftimes = []
        for _f in ((0.25, 0.7) if _fb else ()):
            _pg2.mouse.click(_fb[0] + _fb[2] * _f, _fb[1])
            try:
                _pg2.wait_for_function("(id) => window.SkriblInline.find(id).state().loaded", arg=flip_id, timeout=15000)
            except PWTimeout:
                pass
            _pg2.wait_for_timeout(250)
            _ftimes.append(_pg2.evaluate("(id) => window.SkriblInline.find(id).state().elapsedMs", flip_id))
        check("a Flip's scrubber is one segment a page, not its clock: a quarter lands in page 1, 70% in page 3",
              len(_ftimes) == 2 and abs(_ftimes[0] - 250) < 40 and 1000 <= _ftimes[1] < 1334, f"{_ftimes} ms")

    # THE PLAY BUTTON (the owner's v4): white, a thin purple edge, no shadow,
    # and no wash behind it.
    _pb = _pg2.evaluate("""(id) => { const el = document.querySelector('[data-skribl-id="' + id + '"]');
        const c = getComputedStyle(el.querySelector('.skribl-inline-play'));
        return { bg: c.backgroundColor, edge: c.borderTopWidth + ' ' + c.borderTopColor, shadow: c.boxShadow,
                 veil: getComputedStyle(el.querySelector('.skribl-inline-veil')).backgroundImage,
                 tri: getComputedStyle(el.querySelector('.skribl-inline-play svg')).fill }; }""", id_m)
    check("the play button is white with a thin purple edge, no shadow and no wash behind it",
          _pb["bg"] == "rgb(255, 255, 255)" and _pb["edge"].startswith("2px rgba(124, 92, 255")
          and _pb["shadow"] == "none" and _pb["veil"] == "none" and _pb["tri"] == "rgb(124, 92, 255)",
          json.dumps(_pb))

    # OFF THE DRAWING, AND 44px TO A FINGER. Mute and loop live in the line
    # now, and the speed, the scrubber and loop each answer a finger over 44px
    # -- asked of what is painted there (elementFromPoint), not of a rect.
    _tg = _pg2.evaluate("""(id) => { const el = document.querySelector('[data-skribl-id="' + id + '"]'), ln = el.nextElementSibling;
        if (!ln || !ln.classList.contains('skribl-inline-line')) return { inBox: !!el.querySelector('.skribl-inline-loop'), inLine: false,
          muteShown: false, speed: 0, scrub: 0, loop: 0 };
        ln.scrollIntoView({block: 'center'});
        const tall = (n) => { const b = n.getBoundingClientRect(), x = b.left + b.width / 2, y = b.top + b.height / 2;
          const own = (t) => !!t && (t === n || n.contains(t)); let up = 0, dn = 0;
          while (up < 40 && own(document.elementFromPoint(x, y - up - 1))) up++;
          while (dn < 40 && own(document.elementFromPoint(x, y + dn + 1))) dn++; return up + dn + 1; };
        return { inBox: !!el.querySelector('.skribl-inline-loop, .skribl-inline-mute'),
                 inLine: !!ln.querySelector('.skribl-inline-loop') && !!ln.querySelector('.skribl-inline-mute'),
                 muteShown: getComputedStyle(ln.querySelector('.skribl-inline-mute')).display !== 'none',
                 speed: tall(ln.querySelector('.rl-speed')), scrub: tall(ln.querySelector('.skribl-inline-scrub')),
                 loop: tall(ln.querySelector('.skribl-inline-loop')) }; }""", id_m)
    check("mute and loop are off the drawing, in the line under it",
          not _tg["inBox"] and _tg["inLine"], json.dumps(_tg))
    check("...and a post with sound shows mute there before it is played", _tg["muteShown"], json.dumps(_tg))
    check("the speed, the scrubber and loop are each 44px to a finger",
          min(_tg["speed"], _tg["scrub"], _tg["loop"]) >= 44, json.dumps(_tg))

    # A HOST THAT SWITCHES THEME AFTER LOAD. The line takes the host's text;
    # its quiet words were once a colour mixed from it, and Chrome left that
    # mix stale when the page's colour changed (the light page showed the
    # dark page's words, white on white). They are quiet by opacity now.
    _th = _pg2.evaluate("""(id) => { const ln = document.querySelector('[data-skribl-id="' + id + '"]').nextElementSibling;
        const q = ln && ln.querySelector('.rl-m'); if (!q) return { color: null, opacity: '1' };
        document.body.style.setProperty('color', 'rgb(29, 26, 43)', 'important');
        const c = getComputedStyle(q);
        const out = { color: c.color, opacity: c.opacity };
        document.body.style.removeProperty('color'); return out; }""", id_a)
    check("after the host switches theme, the line's quiet words take its new colour",
          _th["color"] == "rgb(29, 26, 43)" and float(_th["opacity"]) < 0.8, json.dumps(_th))
    check("no page errors on the post", not _perrs, "; ".join(_perrs[:2]))
    _pp.close()

    # A LINE THAT WAITS (docs/INTEGRATION.md, "A line that waits"; Nov 13, the
    # Skribl site's calm card, the owner's B). skribl_inline(...,
    # line_waits=True) keeps the line out of sight and out of the layout until
    # the drawing is first played: at rest the play button says what the line
    # would; the first play opens the line, gliding from nothing to its own
    # height, and it stays. Rendered by the macro itself, in-process, as a
    # host's view renders it; put into the feed beside the same post rendered
    # without it, mounted as a host mounts a post it adds, and read on every
    # frame on a touch phone, for a Pad drawing and a Flip, which share the
    # line. It took the place of the line's lead (the site's heart, now in the
    # site's own row). verify_seam.py holds the source; this is what it does.
    print("\nTHE POST — a line that waits until the drawing is first played (line_waits=)")
    sys.path.insert(0, str(ROOT))
    from flask import render_template_string as _rts_l      # noqa: E402
    from app import app as _app_l                           # noqa: E402

    def _api_post(body):
        _rq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(_rq, timeout=20) as _r:
            return json.loads(_r.read().decode())["id"]
    _wait_pad = _api_post({"title": "Waiting line fixture", "version": 2, "schemaVersion": 2, "visibility": "public",
                           "canvasSize": {"cssWidth": 800, "cssHeight": 600},
                           "frames": [{"strokes": [{"x": 60 + i * 15, "y": 100 + (i % 7) * 50, "color": "#222222",
                                                    "size": 8, "t": i * 90, "erase": False, "start": i == 0}
                                                   for i in range(44)], "strokeGroups": [44]}]})
    _wait_flip = post_flip("Waiting line flip fixture")["id"]
    _litems = json.loads(urllib.request.urlopen(BASE + "/api/skribls?limit=100", timeout=20).read())
    _litems = {i["id"]: i for i in (_litems.get("items", _litems) if isinstance(_litems, dict) else _litems)}
    _LT = ("{% from 'skribl/_skribl_inline_player.html' import skribl_inline %}"
           "{{ skribl_inline(i, canvas_w=w, canvas_h=h, line_info=li, line_waits=wt, line=line) }}")

    def _render(i, waits=False, line=True):
        _it = _litems.get(i) or {}
        with _app_l.test_request_context():
            return _rts_l(_LT, i=i, w=_it.get("canvas_w"), h=_it.get("canvas_h"), li=_it.get("line"), wt=waits,
                          line=line)
    _pw_, _pwo = _render(_wait_pad, True), _render(_wait_pad)
    _fw_, _fwo = _render(_wait_flip, True), _render(_wait_flip)
    _same = lambda a, b: re.sub(r"\s+", "", a) == re.sub(r"\s+", "", b)  # noqa: E731
    check("the macro marks a waiting line is-waiting, only when asked; without it the markup is exactly what it was"
          " (a drawing and a Flip alike)",
          bool(_litems.get(_wait_pad, {}).get("line")) and _pw_.count(" is-waiting") == 1 and _fw_.count(" is-waiting") == 1
          and "is-waiting" not in _pwo and _same(_pw_.replace(" is-waiting", ""), _pwo)
          and _same(_fw_.replace(" is-waiting", ""), _fwo),
          _pw_[_pw_.find("skribl-inline-line"):][:120] + f"; listing line {bool(_litems.get(_wait_pad, {}).get('line'))}")
    _nl = _render(_wait_pad, True, line=False)
    check("line=False has no line, so nothing waits", "skribl-inline-line" not in _nl and "is-waiting" not in _nl,
          _nl[-160:])

    def _waiting_page(reduced=False):
        _c = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True,
                           reduced_motion="reduce" if reduced else "no-preference")
        _p = _c.new_page()
        _errs = []
        _p.on("pageerror", lambda e: _errs.append(str(e)))
        browsing.goto(_p, BASE, "/feed")
        _p.wait_for_timeout(600)
        # Each drawing twice at the top of the feed, waiting and not, each its
        # own post, mounted as docs/INTEGRATION.md tells a host to.
        _p.evaluate("""(posts) => {
            const feed = document.querySelector('.skribl-inline').parentElement.parentElement;
            for (const [key, html] of posts.reverse()) {
              const a = document.createElement('article'); a.id = key; a.className = 'wait-probe'; a.style.padding = '0 16px 12px';
              a.innerHTML = html; feed.prepend(a); SkriblInline.mount(a); } }""",
                    [["padWait", _pw_], ["padBare", _pwo], ["flipWait", _fw_], ["flipBare", _fwo]])
        _p.wait_for_timeout(500)
        return _c, _p, _errs
    # A post at rest, read where it is painted: its line's room and whether
    # anything of it shows, the drawing's foot against the post's, and what
    # the play button and the drawing's name say.
    _REST = """(id) => {
      const a = document.getElementById(id), box = a.querySelector('.skribl-inline'), line = a.querySelector('.skribl-inline-line');
      const play = box.querySelector('.skribl-inline-play'), R = e => e.getBoundingClientRect(), rd = v => Math.round(v * 100) / 100;
      const L = R(line), ls = getComputedStyle(line), mid = [(L.left + L.right) / 2, L.top + 2];
      const hit = document.elementFromPoint(mid[0], mid[1]);
      return { h: rd(L.height), mt: parseFloat(ls.marginTop), op: +ls.opacity, on: line.classList.contains('is-on'),
               seen: !!hit && line.contains(hit), foot: rd(R(a).bottom - parseFloat(getComputedStyle(a).paddingBottom) - R(box).bottom),
               says: box.classList.contains('is-says'), words: play.textContent.trim(), name: box.getAttribute('aria-label') }; }"""
    _lc, _lp, _lerrs = _waiting_page()
    _rest = {k: _lp.evaluate(_REST, k) for k in ("padWait", "padBare", "flipWait", "flipBare")}
    _bare_h = _rest["padBare"]["h"]

    def _at_rest(w, words):
        return (w["h"] == 0 and w["mt"] == 0 and w["op"] == 0 and not w["seen"] and abs(w["foot"]) < 0.6 and w["says"]
                and w["words"] == words and w["name"].endswith(", " + words))
    _pad_words = "drawn in " + _lp.evaluate("(ms) => window.SkriblReplayLine ? SkriblReplayLine.words(ms) : null",
                                            (_litems.get(_wait_pad, {}).get("line") or {}).get("drawn", 0))
    _flip_words = f"{(_litems.get(_wait_flip, {}).get('line') or {}).get('pages', 0)} pages"
    check("at rest a waiting line takes no room and shows nothing: the post ends at the drawing's foot, and the play"
          " button says what the line would (a drawing \"drawn in …\", a Flip its pages), as its name does; the same"
          " post without it keeps its line",
          _at_rest(_rest["padWait"], _pad_words) and _at_rest(_rest["flipWait"], _flip_words)
          and _bare_h > 40 and _rest["padBare"]["on"] and not _rest["padBare"]["says"] and _rest["flipBare"]["h"] > 40,
          json.dumps(_rest)[:900])

    # NOBODY'S UNTIL IT OPENS. A line with no room and no opacity was still
    # the keyboard's and a screen reader's: Tab from the play button stopped on
    # the scrub, Repeat, Full screen and the speed, each focused with nothing
    # on the screen to show it (the colour audit of Nov 21, fix B: 24 of the
    # 26 keyboard stops that showed nothing were these four, on every waiting
    # drawing of a page). Read both ways: what takes focus when a script asks
    # it to, and where a real Tab from the drawing's box lands. THE SAME POST
    # WITHOUT THE WAIT is read beside it, so a probe that sees no stops
    # anywhere cannot pass this.
    _STOPS = """(id) => { const a = document.getElementById(id), line = a.querySelector('.skribl-inline-line');
      const ctl = [...line.querySelectorAll('button, [tabindex], a[href], input, select, textarea')]
        .filter(e => e.tabIndex >= 0 && !e.disabled && !e.closest('[hidden]') && getComputedStyle(e).display !== 'none');
      const took = ctl.filter(e => { e.focus({ preventScroll: true }); const t = document.activeElement === e; if (t) e.blur(); return t; })
        .map(e => e.getAttribute('aria-label') || e.className.toString().split(' ')[0]);
      return { there: ctl.length, took, shown: line.checkVisibility ? line.checkVisibility({ visibilityProperty: true }) : null }; }"""

    def _tab_from_play(page, key):
        # The drawing's box is the keyboard's Play (the play button inside it is the eye's); its line follows it.
        was = page.evaluate(f"""() => {{ const box = document.querySelector('#{key} .skribl-inline'); box.focus({{ preventScroll: true }});
            return document.activeElement === box; }}""")
        page.keyboard.press("Tab")
        page.wait_for_timeout(120)
        return page.evaluate(f"""(was) => {{ const e = document.activeElement, line = document.querySelector('#{key} .skribl-inline-line');
            return {{ from: was, inLine: !!e && line.contains(e), on: e ? (e.getAttribute('aria-label') || e.className.toString().split(' ')[0] || e.tagName) : null }}; }}""", was)
    _stops = {k: _lp.evaluate(_STOPS, k) for k in ("padWait", "padBare", "flipWait", "flipBare")}
    _tabs = {k: _tab_from_play(_lp, k) for k in ("padWait", "padBare", "flipWait", "flipBare")}
    _lp.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }")
    check("...and at rest a waiting line is nobody's: none of its controls takes focus, a Tab from the play button"
          " lands outside it, and it is not there for a screen reader; the same post without the wait keeps its"
          " stops (three or more take focus, and Tab lands on one)",
          all(_stops[k]["there"] >= 3 and not _stops[k]["took"] and _stops[k]["shown"] is False
              and _tabs[k]["from"] and not _tabs[k]["inLine"] for k in ("padWait", "flipWait"))
          and all(len(_stops[k]["took"]) >= 3 and _stops[k]["shown"] and _tabs[k]["from"] and _tabs[k]["inLine"]
                  for k in ("padBare", "flipBare")),
          json.dumps({"stops": {k: (v["there"], v["took"][:4], v["shown"]) for k, v in _stops.items()}, "tab": _tabs})[:900])

    # The first play, read on every frame: the line's room, its top margin,
    # whether anything of it shows, and where the post under it is.
    _FRAMES = """([id, ms]) => new Promise(done => {
      const a = document.getElementById(id), line = a.querySelector('.skribl-inline-line'), nxt = a.nextElementSibling;
      const fr = [], t0 = performance.now();
      (function tick() {
        const ls = getComputedStyle(line);
        fr.push({ t: performance.now() - t0, h: line.getBoundingClientRect().height, mt: parseFloat(ls.marginTop),
                  op: +ls.opacity, next: nxt ? nxt.getBoundingClientRect().top + scrollY : null });
        if (performance.now() - t0 < ms) requestAnimationFrame(tick); else done(fr);
      })(); })"""

    def _open(page, key):
        page.evaluate(f"document.getElementById('{key}').scrollIntoView({{ block: 'start' }})")
        page.wait_for_timeout(250)
        page.evaluate("window.__fr = null")
        page.evaluate(f"(a) => {{ window.__frp = ({_FRAMES})(a); }}", [key, 1600])
        _bx = page.evaluate(f"""() => {{ const r = document.querySelector('#{key} .skribl-inline').getBoundingClientRect();
            return [r.left + r.width / 2, r.top + r.height / 3]; }}""")
        page.touchscreen.tap(_bx[0], _bx[1])
        fr = page.evaluate("window.__frp")
        page.wait_for_timeout(300)
        end = page.evaluate(f"""() => {{ const a = document.getElementById('{key}'), line = a.querySelector('.skribl-inline-line'),
            box = a.querySelector('.skribl-inline');
            return {{ h: line.getBoundingClientRect().height, styled: line.style.height, cls: line.className,
                      says: box.classList.contains('is-says'), words: box.querySelector('.skribl-inline-play').textContent.trim(),
                      name: box.getAttribute('aria-label'), state: SkriblInline.mount(a)[0].state().state }}; }}""")
        return fr, end

    def _glides(fr, final):
        hs = [f["h"] for f in fr]
        steps = [round(q - p, 3) for p, q in zip(hs, hs[1:])]
        moving = [x for x in steps if abs(x) > 0.01]
        nx = [f["next"] for f in fr if f["next"] is not None]
        nsteps = [round(q - p, 3) for p, q in zip(nx, nx[1:])]
        nmoving = [x for x in nsteps if abs(x) > 0.01]
        total = (nx[-1] - nx[0]) if nx else 0
        ok = (hs[0] < 0.5 and abs(hs[-1] - final) < 0.6 and len(moving) >= 8 and min(steps) >= -0.01
              and max(moving) <= 0.3 * final + 0.5 and len(nmoving) >= 8 and min(nsteps) >= -0.01
              and abs(total - (final + 10)) < 1 and max(nmoving) <= 0.3 * total + 0.5)
        return ok, {"frames": len(fr), "moving": len(moving), "biggest": max(moving or [0]), "back": min(steps or [0]),
                    "last": round(hs[-1], 2), "final": final, "next": round(total, 2), "nextBiggest": max(nmoving or [0])}
    _pfr, _pend = _open(_lp, "padWait")
    # Paused at once, while it is in view: the line stays open.
    _bx = _lp.evaluate("""() => { const r = document.querySelector('#padWait .skribl-inline').getBoundingClientRect();
        return [r.left + r.width / 2, r.top + r.height / 3]; }""")
    _lp.touchscreen.tap(_bx[0], _bx[1])
    _lp.wait_for_timeout(500)
    _paused = _lp.evaluate("""() => { const a = document.getElementById('padWait'), line = a.querySelector('.skribl-inline-line');
        const r = line.getBoundingClientRect(), hit = document.elementFromPoint((r.left + r.right) / 2, r.top + 4);
        return { state: SkriblInline.mount(a)[0].state().state, h: r.height, seen: !!hit && line.contains(hit) }; }""")
    _ffr, _fend = _open(_lp, "flipWait")
    _pg, _pgw = _glides(_pfr, _bare_h)
    _fg, _fgw = _glides(_ffr, _rest["flipBare"]["h"])
    check("the first play opens it: its room glides from nothing to its own height (eight frames or more, none more"
          " than 30% of the way, never back) and the post under it glides down with it, a drawing and a Flip alike",
          _pg and _fg, json.dumps({"pad": _pgw, "flip": _fgw}))
    check("...and then the line's height is its own again (nothing left on it), it is no longer waiting or opening,"
          " and the play button's words are gone, from its name too: the line says them now",
          all(e["styled"] == "" and "is-waiting" not in e["cls"] and "is-opening" not in e["cls"] and not e["says"]
              and e["words"] == "" and not e["name"].endswith(w) for e, w in ((_pend, _pad_words), (_fend, _flip_words))),
          json.dumps({"pad": _pend, "flip": _fend}))
    check("paused, it stays open: the line keeps its height and shows",
          _paused["state"] == "paused" and abs(_paused["h"] - _bare_h) < 0.6 and _paused["seen"], json.dumps(_paused))
    _opened = {k: _lp.evaluate(_STOPS, k) for k in ("padWait", "flipWait")}
    check("...and once it has opened its controls are the keyboard's again (three or more take focus, a drawing"
          " and a Flip alike)",
          all(len(v["took"]) >= 3 and v["shown"] for v in _opened.values()),
          json.dumps({k: (v["there"], v["took"][:4], v["shown"]) for k, v in _opened.items()}))
    check("no page errors with a waiting line", not _lerrs, "; ".join(_lerrs[:2]))
    _lc.close()

    # Under Reduce Motion nothing glides: the room is put there while nothing
    # in it can be seen, and then the line fades in.
    _rc, _rp, _rerrs = _waiting_page(reduced=True)
    _rfr, _rend = _open(_rp, "padWait")
    _jumps = [(f["op"], round(f["h"] - p["h"], 2)) for p, f in zip(_rfr, _rfr[1:]) if abs(f["h"] - p["h"]) > 0.01]
    _ops = [f["op"] for f in _rfr]
    check("under Reduce Motion the room is put there while nothing in it can be seen (opacity 0.05 or less), then"
          " the line fades in, to the same height",
          bool(_jumps) and all(o <= 0.05 for o, _ in _jumps) and _ops[-1] == 1 and abs(_rend["h"] - _bare_h) < 0.6
          and _rend["styled"] == "",
          json.dumps({"jumps": _jumps[:6], "lastOpacity": _ops[-1], "end": _rend}))
    check("no page errors with a waiting line under Reduce Motion", not _rerrs, "; ".join(_rerrs[:2]))
    _rc.close()

    # A PAGE OF MANY DRAWINGS (Dec 26, the speed work; the owner, "yes fix Home next"). Home, opened again on a slow
    # phone, was seen at half a second and deaf to a finger until 1.2: every player on it was finished to the last
    # detail in one go as the page was read. Counted here, never timed: whose picture is unpacked as the players are
    # set up (to choose its pill's glass), when the others' are, and how often the page is laid out for it.
    print("\nTHE POST — a page of many drawings: what nobody can see yet waits its turn")
    import base64 as _b64m
    import io as _iom
    from PIL import Image as _Imm

    def _flat_card(rgb):
        _o = _iom.BytesIO()
        _Imm.new("RGB", (1200, 630), rgb).save(_o, "JPEG", quality=80)
        return "data:image/jpeg;base64," + _b64m.b64encode(_o.getvalue()).decode()
    _strokes = [{"x": 60 + i * 15, "y": 100 + (i % 7) * 50, "color": "#7c5cff", "size": 8, "t": i * 90, "erase": False,
                 "start": i == 0} for i in range(44)]
    _of = {}
    for _kind, _rgb in (("dark", (18, 20, 28)), ("light", (246, 242, 234))):
        _of[_kind] = _api_post({"title": f"Many, {_kind}", "version": 2, "schemaVersion": 2, "visibility": "public",
                                "canvasSize": {"cssWidth": 800, "cssHeight": 600}, "thumbnail": _flat_card(_rgb),
                                "frames": [{"strokes": _strokes, "strokeGroups": [44]}]})
    _litems = json.loads(urllib.request.urlopen(BASE + "/api/skribls?limit=100", timeout=20).read())
    _litems = {i["id"]: i for i in (_litems.get("items", _litems) if isinstance(_litems, dict) else _litems)}
    _many = []
    for _i in range(18):
        _kind = "dark" if _i % 2 else "light"
        _many.append([f"m{_i}-{_kind}", _render(_of[_kind], True), 150 if _i in (2, 13) else 402])
    _mc = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    _mc.add_init_script("""(() => { const W = window.__many = { turn: 0, reads: [], mounting: 0 }, ric = window.requestIdleCallback;
        window.requestIdleCallback = (f, o) => ric.call(window, (d) => { W.turn++; f(d); W.turn++; }, o);
        const di = CanvasRenderingContext2D.prototype.drawImage;
        CanvasRenderingContext2D.prototype.drawImage = function (im) {
          if (im instanceof HTMLImageElement && im.classList.contains('skribl-inline-poster') && im.closest('#many'))
            W.reads.push([im.closest('article').id, W.mounting, W.turn]);
          return di.apply(this, arguments); }; })()""")
    _mp = _mc.new_page()
    _merrs = []
    _mp.on("pageerror", lambda e: _merrs.append(str(e)))
    browsing.goto(_mp, BASE, "/feed")
    _mp.wait_for_timeout(600)
    _near = _mp.evaluate("""async (posts) => { const box = document.createElement('div'); box.id = 'many';
        box.innerHTML = posts.map(([id, html, w]) => `<article id="${id}" style="box-sizing:border-box;padding:0 16px 40px;width:${w}px">${html}</article>`).join('');
        document.body.prepend(box); const im = [...box.querySelectorAll('.skribl-inline-poster')]; im.forEach(i => { i.loading = 'eager'; });
        await Promise.all(im.map(i => i.decode())); window.scrollTo(0, 0);
        return [...box.children].filter(a => { const r = a.querySelector('.skribl-inline').getBoundingClientRect();
          return r.top <= 2 * innerHeight && r.bottom >= -innerHeight; }).map(a => a.id); }""", _many)
    _mcdp = _mc.new_cdp_session(_mp)
    _mcdp.send("Performance.enable")

    def _layouts():
        return {m["name"]: m["value"] for m in _mcdp.send("Performance.getMetrics")["metrics"]}["LayoutCount"]
    _was_l = _layouts()
    _mp.evaluate("() => { const W = window.__many; W.mounting = 1; SkriblInline.mount(document.getElementById('many')); W.mounting = 0; }")
    _mp.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
    _laid = _layouts() - _was_l
    try:
        _mp.wait_for_function("(n) => new Set(window.__many.reads.map(r => r[0])).size >= n", arg=len(_many), timeout=20000)
    except Exception:  # noqa: BLE001 -- the rows below say which were never read
        pass
    _reads = _mp.evaluate("() => window.__many.reads")
    _at_once, _after = [r[0] for r in _reads if r[1]], [r for r in _reads if not r[1]]
    check("as a page of 18 drawings is set up, only the ones on the screen or a screen away have their pictures unpacked at once",
          0 < len(_near) < 10 and sorted(_at_once) == sorted(_near), f"near {_near}; unpacked at once {_at_once}")
    check("...and every other after, once each, one at a time, each in an idle moment of its own",
          sorted(r[0] for r in _after) == sorted(m[0] for m in _many if m[0] not in _near)
          and len({r[2] for r in _after}) == len(_after) and all(r[2] % 2 for r in _after), str(_after))
    check("...the page laid out a handful of times for all of them, not once or more a drawing", _laid <= 6, f"{_laid} layouts for {len(_many)}")
    _ends = _mp.evaluate("""() => [...document.querySelectorAll('#many > article')].map(a => { const b = a.querySelector('.skribl-inline'), p = b.querySelector('.skribl-inline-play');
        return { id: a.id, dark: b.classList.contains('is-says-dark'), words: p.textContent.trim(), fits: p.offsetWidth <= p.parentNode.clientWidth - 24,
                 strip: a.querySelector('.rl-strip') ? a.querySelector('.rl-strip').width : null }; })""")
    _full, _brief = _ends[0]["words"], _ends[2]["words"]
    check("...and each ends as it always did: the pill's glass its drawing's, the words whole, or the time alone where they do not fit",
          all(e["dark"] == e["id"].endswith("dark") and e["fits"] for e in _ends) and _full == "drawn in " + _brief
          and all(e["words"] == (_brief if e["id"].split("-")[0] in ("m2", "m13") else _full) for e in _ends), json.dumps(_ends)[:700])
    _b0 = _mp.evaluate("() => { const r = document.querySelector('#many .skribl-inline').getBoundingClientRect(); return [r.left + r.width / 2, r.top + r.height / 3]; }")
    _mp.touchscreen.tap(_b0[0], _b0[1])
    try:
        _mp.wait_for_function("() => !document.querySelector('#many .skribl-inline-line').classList.contains('is-waiting')", timeout=8000)
    except Exception:  # noqa: BLE001 -- it never opened: the row says so
        pass
    _strip = _mp.evaluate("""() => { const c = document.querySelector('#many .rl-strip'), bar = c.closest('.skribl-inline-scrub'); const x = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let ink = 0; for (let i = 3; i < x.length; i += 4) if (x[i]) ink++; return { strip: c.width, bar: Math.round(bar.clientWidth * Math.min(2, devicePixelRatio)), ink }; }""")
    check("a line that waits is not painted while nobody can see it, and is whole as it opens",
          all(e["strip"] == 300 for e in _ends) and _strip["strip"] == _strip["bar"] and _strip["ink"] > 200,
          f"at rest {sorted({e['strip'] for e in _ends})} (300 is a canvas nobody has painted); opened {_strip}")
    check("no page errors on a page of many drawings", not _merrs, "; ".join(_merrs[:2]))
    _mc.close()

    # A DRAWING OF SEVERAL HANDS (docs/INTEGRATION.md, "A drawing of several
    # hands"; Nov 19, the Skribl site's draw-backs, the walkthrough's mocks,
    # choice 6). A host that joins drawings hands over each part's own drawing
    # time in the same line_info: `parts` (ms, in the order they play), `drawn`
    # their sum, `people` how many people, `by` who. The line says the parts,
    # the play button who and the whole. `by` is a host's words: text, never
    # markup. Without `parts`, everything as it was.
    print("\nTHE POST — a drawing of several hands (line_info's parts, people and by)")
    _HT = ("{% from 'skribl/_skribl_inline_player.html' import skribl_inline %}"
           "{{ skribl_inline(i, canvas_w=w, canvas_h=h, line_info=li, line_waits=wt) }}")
    _hline = dict(_litems.get(_wait_pad, {}).get("line") or {})

    def _hands(li, waits):
        _it = _litems.get(_wait_pad) or {}
        with _app_l.test_request_context():
            return _rts_l(_HT, i=_wait_pad, w=_it.get("canvas_w"), h=_it.get("canvas_h"), li=li, wt=waits)
    _two = dict(_hline, drawn=20000, parts=[15000, 5000], people=2, by="Ana + Theo")
    _five = dict(_hline, drawn=185000, parts=[60000, 45000, 30000, 30000, 20000], people=5, by="Ana + 4 others")
    # ITS WORDS ARE SHORT ON PURPOSE. The pill keeps the time alone where the
    # names do not fit, measured on the real pill, so it follows the fonts
    # (fitSays): "<b>Ana</b> + <i>Theo</i>" fitted this box's Inter and not
    # DejaVu Sans, the face CI draws a post in, where the pill said "20 sec"
    # and the row below went red on main (the run on the tree after #996, the
    # first to run it there) with no element made and nothing wrong. Shown
    # here with the pill drawn in DejaVu Sans: the old words, red, the run's
    # own reading; these, 197 of the 308 it has. One tag is all the row needs.
    _tag = dict(_hline, drawn=20000, parts=[15000, 5000], people=2, by="<b>A</b>")
    _long = dict(_hline, drawn=20000, parts=[15000, 5000], people=2,
                 by="Bartholomew the Elder + Maximiliana of the Very Long Name")
    _hc2 = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    _hp = _hc2.new_page()
    _herrs = []
    _hp.on("pageerror", lambda e: _herrs.append(str(e)))
    browsing.goto(_hp, BASE, "/feed")
    _hp.wait_for_timeout(600)
    # WATCHED FROM BEFORE THE PLAYERS MOUNT: any <b> or <i> that is ever made
    # or taken away under a play button. Reading the button afterwards cannot
    # tell: the player fits its words a moment later and writes them as text
    # then, so words put in as markup look the same by the time anybody
    # looks (this row's first version passed with the names put in as markup).
    _hp.evaluate("""(posts) => {
        window.__made = [];
        new MutationObserver(rs => { for (const r of rs) for (const n of [...r.addedNodes, ...r.removedNodes]) {
          if (n.nodeType !== 1 || !(r.target.closest && r.target.closest('.skribl-inline-play'))) continue;
          if (/^(B|I)$/.test(n.tagName)) window.__made.push(n.tagName);
          for (const k of n.querySelectorAll('b, i')) window.__made.push(k.tagName); } })
          .observe(document.body, { childList: true, subtree: true });
        const feed = document.querySelector('.skribl-inline').parentElement.parentElement;
        for (const [key, html] of posts.reverse()) {
          const a = document.createElement('article'); a.id = key; a.className = 'hands-probe'; a.style.padding = '0 16px 12px';
          a.innerHTML = html; feed.prepend(a); SkriblInline.mount(a); } }""",
                 [["twoWait", _hands(_two, True)], ["twoLine", _hands(_two, False)], ["fiveLine", _hands(_five, False)],
                  ["tagWait", _hands(_tag, True)], ["longWait", _hands(_long, True)], ["bareLine", _hands(_hline, False)]])
    _hp.wait_for_timeout(600)
    _HREAD = """(id) => { const a = document.getElementById(id), box = a.querySelector('.skribl-inline'), line = a.querySelector('.skribl-inline-line');
      const play = box.querySelector('.skribl-inline-play'), sp = play.querySelector('span'), d = line.querySelector('.rl-drawn'), sk = line.querySelector('.rl-skip');
      const pr = play.getBoundingClientRect(), br = box.getBoundingClientRect();
      return { words: play.textContent.trim(), kids: sp ? sp.children.length : null, name: box.getAttribute('aria-label'),
               pill: Math.round(pr.width), room: box.clientWidth - 24, face: getComputedStyle(play).fontFamily.split(',')[0],
               inside: pr.left >= br.left && pr.right <= br.right, drawn: d ? d.textContent.replace(/\\s+/g, ' ').trim() : null,
               skip: sk ? !sk.hidden && sk.getClientRects().length > 0 : null }; }"""
    _hr = {k: _hp.evaluate(_HREAD, k) for k in ("twoWait", "twoLine", "fiveLine", "tagWait", "longWait", "bareLine")}
    _bare_words = _hp.evaluate("(ms) => SkriblReplayLine.words(ms)", _hline.get("drawn", 0))
    check("the play button of a line that waits says who and the whole (\"Ana + Theo · 20 sec\"), in its name too; a"
          " drawing too narrow for the names keeps the time alone, inside the drawing",
          _hr["twoWait"]["words"] == "Ana + Theo · 20 sec" and _hr["twoWait"]["name"].endswith(", Ana + Theo · 20 sec")
          and _hr["longWait"]["words"] == "20 sec" and _hr["longWait"]["inside"] and _hr["twoWait"]["inside"],
          json.dumps({k: _hr[k] for k in ("twoWait", "longWait")}))
    _made = _hp.evaluate("() => window.__made")
    check("who drew it is a host's words, written as text: markup in it is shown as it was typed, on the button and in"
          " its name, and no element of it is ever made, not for a moment",
          _hr["tagWait"]["kids"] == 0 and _hr["tagWait"]["words"] == "<b>A</b> · 20 sec"
          and _hr["tagWait"]["name"].endswith(", <b>A</b> · 20 sec") and _made == [],
          json.dumps({"read": _hr["tagWait"], "made": _made}))
    check("the line says each hand's own time (\"Drawn in 15 sec + 5 sec\"), and past three parts the whole and how many"
          " people (\"Drawn in 3 min by 5 people\"); it never says long pauses were skipped; a drawing with no parts says"
          " its own time, as before",
          _hr["twoLine"]["drawn"] == "Drawn in 15 sec + 5 sec ·" and _hr["twoLine"]["skip"] is False
          and _hr["fiveLine"]["drawn"] == "Drawn in 3 min by 5 people ·" and _hr["fiveLine"]["skip"] is False
          and _hr["bareLine"]["drawn"] == f"Drawn in {_bare_words} ·",
          json.dumps({k: [_hr[k]["drawn"], _hr[k]["skip"]] for k in ("twoLine", "fiveLine", "bareLine")}))
    # Played: the drawing arrives with its own numbers, and the line still says the hands'.
    _hp.evaluate("document.getElementById('twoWait').scrollIntoView({ block: 'start' })")
    _hp.wait_for_timeout(250)
    _hb = _hp.evaluate("""() => { const r = document.querySelector('#twoWait .skribl-inline').getBoundingClientRect();
        return [r.left + r.width / 2, r.top + r.height / 3]; }""")
    _hp.touchscreen.tap(_hb[0], _hb[1])
    _hp.wait_for_timeout(1800)
    _played = _hp.evaluate(_HREAD, "twoWait")
    _hstate = _hp.evaluate("() => { const s = SkriblInline.mount(document.getElementById('twoWait'))[0].state(); return [s.loaded, s.state]; }")
    check("played, its line opens saying the hands' times still (the drawing's own number never takes their place), and"
          " the play button's words are gone",
          _hstate[0] and _played["drawn"] == "Drawn in 15 sec + 5 sec ·" and _played["skip"] is False and _played["words"] == "",
          json.dumps({"state": _hstate, "read": _played}))
    check("no page errors with a drawing of several hands", not _herrs, "; ".join(_herrs[:2]))
    _hc2.close()

    # NO STICKY HOVER. iOS keeps :hover on the last thing tapped, so a hover
    # outside (hover: hover) stays lit on a phone. Asked of the sheet's rules,
    # every one: a :hover selector must sit inside a (hover: hover) block.
    _hv = _pg2 = None
    _hc = b.new_page(viewport={"width": 620, "height": 900})
    browsing.goto(_hc, BASE, "/feed")
    _hv = _hc.evaluate("""() => { const bad = [];
        for (const sh of document.styleSheets) { if (!/inlineplayer\\.css/.test(sh.href || '')) continue;
          const walk = (rules, guarded) => { for (const r of rules) {
            if (r.media && r.cssRules) walk(r.cssRules, guarded || /hover:\\s*hover/.test(r.media.mediaText));
            else if (r.selectorText && /:hover/.test(r.selectorText) && !guarded) bad.push(r.selectorText); } };
          walk(sh.cssRules, false); }
        return bad; }""")
    _hc.close()
    check("every hover in the post's stylesheet waits for a real hover, so a tap leaves nothing lit",
          _hv == [], "; ".join(_hv))

    # THE BLOOBY CARD'S POSTER SHOWS BLOOBY. A page kept underneath is the
    # stage, not the picture: the poster is the first inked page drawn on it,
    # with it painted beneath (flip.js posterPage). The card's own page 1 is
    # the empty card. Asked of the editor that builds the card, on the demo.
    _fl = b.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(_fl, BASE, "/flip")
    _fl.wait_for_timeout(800)
    _demo = json.loads((ROOT / "skribl" / "static" / "help" / "demos" / "flip-blooby-card.json").read_text(encoding="utf-8"))
    _poster = _fl.evaluate("""(d) => { applyPayload(d);
        if (typeof posterPage !== 'function') return { missing: true };
        const withUnder = frames.indexOf(posterPage());
        const keep = docUnder; docUnder = null; const without = frames.indexOf(posterPage()); docUnder = keep;
        return { withUnder: withUnder, without: without }; }""", _demo)
    _fl.close()
    check("the Blooby card's poster is Blooby on the card, not the empty card",
          _poster.get("withUnder") == 1 and _poster.get("without") == 0, json.dumps(_poster))

    b.close()

# ---------------------------------------------------------------------------
# MARKS ON THE LINE (docs/INTEGRATION.md, "Marks on the line"; after v330, the
# Skribl site's likes, each a dot where it was given, the owner's D).
# skribl_inline(..., marks=[{ms, n}]) and player.marks(list) give the player a
# host's moments on the drawing's own clock; it draws a 5px dot over the
# scrubber for each, WHERE ITS LINE PUTS THAT MOMENT (the playhead's own
# mapping: a replay's clock over its length, a Flip's pages in equal
# segments), one dot standing for those that would overlap (data-n 1, 2, or 3
# for three or more), and says when the playhead reaches a dot in normal play
# (skribl:mark, from the dot). Rendered by the macro in-process, as a host's
# view renders it, put into the feed and mounted as a host mounts a post it
# adds, on a touch phone. verify_seam.py holds the source; this is what it
# does. Its own browser, so a trimmed copy runs it alone.
print("\nTHE POST — marks on the line (marks=, player.marks(), skribl:mark)")
sys.path.insert(0, str(ROOT))
from flask import render_template_string as _rts_m      # noqa: E402
from app import app as _app_m                           # noqa: E402


def _mk_post(body):
    _rq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_rq, timeout=20) as _r:
        return json.loads(_r.read().decode())["id"]


# A PIECE WITH A LONG PAUSE, SQUEEZED: forty points 30ms apart, five seconds
# away from the page, forty more. Played Tight (the payload names no
# pauseMode), the pause passes in 50ms: 2.39s of replay for 7.34s of drawing,
# so a moment placed by the artist's clock would sit 30% further along the
# line than the playhead ever is at it.
_mpts = [{"x": 80 + (i % 40) * 16, "y": 120 + (i // 40) * 300 + (i % 5) * 20, "color": "#222222", "size": 8,
          "t": i * 30 + (5000 if i >= 40 else 0), "erase": False, "start": i in (0, 40)} for i in range(80)]
_m_pad = _mk_post({"title": "Marks fixture", "version": 2, "schemaVersion": 2, "visibility": "public",
                   "canvasSize": {"cssWidth": 800, "cssHeight": 600},
                   "frames": [{"strokes": _mpts, "strokeGroups": [40, 40]}]})
# A Flip whose pages last 333, 667 and 333ms (holds 2, 4, 2 at 6fps): its line
# gives each page a third, so its moments are not where a clock over its
# length would put them.
_fpts = [{"x": 120 + i * 40, "y": 140, "color": "#ffffff", "size": 14, "t": i * 4, "erase": False,
          "start": i == 0} for i in range(8)]
_m_flip = _mk_post({"title": "Marks flip fixture", "visibility": "public", "version": 2, "schemaVersion": 2,
                    "playbackMode": "flip", "fps": 6, "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                    "frames": [{"strokes": [dict(q, y=q["y"] + dy) for q in _fpts], "strokeGroups": [8], "hold": h}
                               for dy, h in ((0, 2), (180, 4), (360, 2))]})
_mitems = json.loads(urllib.request.urlopen(BASE + "/api/skribls?limit=100", timeout=20).read())
_mitems = {i["id"]: i for i in (_mitems.get("items", _mitems) if isinstance(_mitems, dict) else _mitems)}
_MT = ("{% from 'skribl/_skribl_inline_player.html' import skribl_inline %}"
       "{{ skribl_inline(i, canvas_w=w, canvas_h=h, line_info=li, marks=marks, line=line) }}")


def _mrender(i, marks=None, line=True):
    _it = _mitems.get(i) or {}
    with _app_m.test_request_context():
        return _rts_m(_MT, i=i, w=_it.get("canvas_w"), h=_it.get("canvas_h"), li=_it.get("line"), marks=marks,
                      line=line)


_PLAY = (_mitems.get(_m_pad) or {}).get("line", {}).get("play") or 0
_DRAWN = (_mitems.get(_m_pad) or {}).get("line", {}).get("drawn") or 0
_PMARKS = [{"ms": 300, "n": 1}, {"ms": 1300}, {"ms": 1900, "n": 2}]
_FMARKS = [{"ms": 200}, {"ms": 500}, {"ms": 1200, "n": 3}]
_mw, _mwo = _mrender(_m_pad, _PMARKS), _mrender(_m_pad)
_mfl = _mrender(_m_flip, _FMARKS)
_attr = "data-skribl-marks='" + json.dumps(_PMARKS) + "'"
check("the macro writes a host's marks onto the box as given, only with a line: with none, or no line, nothing,"
      " and otherwise the same markup",
      _attr in _mw and "data-skribl-marks" not in _mwo and "data-skribl-marks" not in _mrender(_m_pad, _PMARKS, line=False)
      and re.sub(r"\s+", "", _mw.replace(_attr, "")) == re.sub(r"\s+", "", _mwo),
      _mw[_mw.find("data-skribl-marks"):][:120])
check("the fixture's long pause is squeezed: its replay much shorter than its drawing",
      _PLAY and _DRAWN and _DRAWN - _PLAY > 4000, f"play {_PLAY}, drawn {_DRAWN}")

# Where every dot and the playhead are, in the scrubber's own pixels, read
# where they are painted, left to right (a dot that splits off on a resize is
# a new element, last in the layer); and whether a press at a dot lands on
# the scrubber.
_DOTS = """(id) => { const a = document.getElementById(id), bar = a.querySelector('.skribl-inline-scrub');
  const br = bar.getBoundingClientRect(), head = bar.querySelector('.rl-head');
  return { w: br.width, head: head ? head.getBoundingClientRect().left + 1 - br.left : null,
    dots: [...a.querySelectorAll('.skribl-inline-marks i')].map(e => { const r = e.getBoundingClientRect(),
      cx = r.left + r.width / 2, cy = r.top + r.height / 2, at = document.elementFromPoint(cx, cy);
      return { x: Math.round((cx - br.left) * 100) / 100, y: Math.round((br.top - cy) * 100) / 100, w: r.width, h: r.height,
               n: e.dataset.n, op: +getComputedStyle(e).opacity, taps: !!at && (at === e || e.contains(at)),
               bar: at === bar }; }).sort((p, q) => p.x - q.x) }; }"""

_mp = sync_playwright().start()
try:
    _mb = _mp.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    _mctx = _mb.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    _mg = _mctx.new_page()
    _merrs, _mreqs = [], []
    _mg.on("pageerror", lambda e: _merrs.append(str(e)))
    _mg.on("request", lambda r: _mreqs.append(r.url) if re.search(r"/api/skribls/[A-Za-z0-9_-]+$", r.url) else None)
    browsing.goto(_mg, BASE, "/feed")
    _mg.wait_for_timeout(600)
    _mg.evaluate("""(posts) => {
        const feed = document.querySelector('.skribl-inline').parentElement.parentElement;
        for (const [key, html] of posts.reverse()) {
          const a = document.createElement('article'); a.id = key; a.style.padding = '0 16px'; a.innerHTML = html;
          feed.prepend(a); SkriblInline.mount(a); }
        window.__mk = []; document.addEventListener('skribl:mark', (e) => { const a = e.target.closest('article');
          window.__mk.push({ id: a && a.id, ms: e.detail.ms, n: e.detail.n, t: performance.now(),
                             at: SkriblInline.mount(a)[0].playhead().ms, dot: e.target.tagName }); });
      }""", [["mkPad", _mw], ["mkBare", _mwo], ["mkFlip", _mfl]])
    _mg.wait_for_timeout(500)
    _mg.evaluate("() => document.getElementById('mkPad').querySelector('.skribl-inline-line').scrollIntoView({ block: 'center' })")
    _mg.wait_for_timeout(300)
    _rest = _mg.evaluate(_DOTS, "mkPad")
    _want = [round(m["ms"] / _PLAY * _rest["w"], 2) for m in _PMARKS]
    check("at rest, before anybody taps, each mark is a 5px dot where the line puts its moment (its listing's"
          " length): in the middle of the 17px between the drawing and the scrubber, nothing fetched",
          len(_rest["dots"]) == 3 and all(abs(d["x"] - x) < 0.6 for d, x in zip(_rest["dots"], _want))
          and all(d["w"] == 5 and d["h"] == 5 and abs(d["y"] - 8.5) < 0.6 for d in _rest["dots"])
          and [d["n"] for d in _rest["dots"]] == ["1", "1", "2"] and not _mreqs,
          json.dumps({"dots": _rest["dots"], "want": _want, "fetched": len(_mreqs)}))
    check("a dot takes no tap: a press where it is painted lands on the scrubber under it",
          _rest["dots"] and all(d["bar"] and not d["taps"] for d in _rest["dots"]), json.dumps(_rest["dots"]))
    # The playhead's own place at each moment, once the drawing is here.
    _mg.evaluate("(id) => { const p = SkriblInline.mount(document.getElementById(id))[0]; p.play(); }", "mkPad")
    _mg.wait_for_function("(id) => SkriblInline.mount(document.getElementById(id))[0].state().loaded", arg="mkPad",
                          timeout=15000)
    _heads = []
    for _m in _PMARKS:
        _mg.evaluate("([id, ms]) => SkriblInline.mount(document.getElementById(id))[0].seek(ms)", ["mkPad", _m["ms"]])
        _mg.wait_for_timeout(80)
        _heads.append(_mg.evaluate(_DOTS, "mkPad")["head"])
    _now = _mg.evaluate(_DOTS, "mkPad")
    _artist = [round(min(1, (m["ms"] + (5000 - 50 if m["ms"] > 1170 else 0)) / _DRAWN) * _now["w"], 2) for m in _PMARKS]
    check("...and once it is here, each dot is where the playhead is at that moment: the pause squeezed, its dots"
          " line up with the playhead, never where the artist's clock would put them (30% on)",
          len(_now["dots"]) == 3 and all(h is not None and abs(d["x"] - h) < 0.6 for d, h in zip(_now["dots"], _heads))
          and all(abs(d["x"] - x) < 0.6 for d, x in zip(_now["dots"], [d["x"] for d in _rest["dots"]]))
          and abs(_now["dots"][1]["x"] - _artist[1]) > 40,
          json.dumps({"dots": [d["x"] for d in _now["dots"]], "heads": _heads, "artist": _artist}))
    # REACHED, IN NORMAL PLAY: from the start at 1x, each dot once, in order,
    # as the playhead reaches it (the clock at it or a frame past it).
    _mg.evaluate("(id) => { window.__mk = []; const p = SkriblInline.mount(document.getElementById(id))[0];"
                 " p.setLoop(false); p.seek(0); p.setRate(1); p.play(); }", "mkPad")
    _mg.wait_for_timeout(int(_PLAY) + 500)
    _ev = [e for e in _mg.evaluate("() => window.__mk") if e["id"] == "mkPad"]
    check("playing, it tells the host as the playhead reaches each dot: once each, in order, from the dot, with its"
          " moment and how many it stands for, the clock at it or within a frame past it",
          [(e["ms"], e["n"]) for e in _ev] == [(300, 1), (1300, 1), (1900, 2)] and all(e["dot"] == "I" for e in _ev)
          and all(0 <= e["at"] - e["ms"] <= 60 for e in _ev),
          json.dumps(_ev))
    # A LOOP COMING ROUND: from just before the end at 4x, round to its start:
    # the first dots again.
    _mg.evaluate("(id) => { window.__mk = []; const p = SkriblInline.mount(document.getElementById(id))[0];"
                 " p.setLoop(true); p.seek(2200); p.setRate(4); p.play(); }", "mkPad")
    _mg.wait_for_timeout(600)
    _mg.evaluate("(id) => SkriblInline.mount(document.getElementById(id))[0].pause()", "mkPad")
    _loop = [e["ms"] for e in _mg.evaluate("() => window.__mk") if e["id"] == "mkPad"]
    check("a loop coming round goes on from its start: the dots it reaches again tell again (once a pass)",
          _loop[:2] == [300, 1300], json.dumps(_loop))
    # NO BURST: a drag across every dot while it plays, a seek past them all,
    # and a frame that comes after a long gap (the page put away and back).
    _mg.evaluate("(id) => { window.__mk = []; const p = SkriblInline.mount(document.getElementById(id))[0];"
                 " p.setLoop(true); p.setRate(1); p.seek(0); p.play(); }", "mkPad")
    _bb = _mg.evaluate("""(id) => { const r = document.getElementById(id).querySelector('.skribl-inline-scrub').getBoundingClientRect();
        return [r.left, r.top + r.height / 2, r.width]; }""", "mkPad")
    _mg.mouse.move(_bb[0] + 1, _bb[1])
    _mg.mouse.down()
    for _k in range(24):
        _mg.mouse.move(_bb[0] + 1 + (_bb[2] - 2) * _k / 23, _bb[1])
        _mg.wait_for_timeout(16)
    _drag = [e["ms"] for e in _mg.evaluate("() => window.__mk") if e["id"] == "mkPad"]
    _mg.mouse.up()
    _mg.wait_for_timeout(200)
    _mg.evaluate("(id) => { window.__mk = []; const p = SkriblInline.mount(document.getElementById(id))[0];"
                 " p.seek(100); p.seek(2300); p.play(); }", "mkPad")
    _mg.wait_for_timeout(60)
    _seek = [e["ms"] for e in _mg.evaluate("() => window.__mk") if e["id"] == "mkPad"]
    _mg.evaluate("""(id) => { window.__mk = []; const p = SkriblInline.mount(document.getElementById(id))[0];
        p.pause(); p.setLoop(false); p.seek(100); const raf = window.requestAnimationFrame;
        p.play(); window.requestAnimationFrame = (f) => { window.__held = f; return 0; };
        setTimeout(() => { window.requestAnimationFrame = raf; raf(window.__held);
          setTimeout(() => p.pause(), 120); }, 1500); }""", "mkPad")
    _mg.wait_for_timeout(1900)
    _gap = [e["ms"] for e in _mg.evaluate("() => window.__mk") if e["id"] == "mkPad"]
    _gst = _mg.evaluate("(id) => SkriblInline.mount(document.getElementById(id))[0].playhead()", "mkPad")
    check("a scrub, a seek or a jump tells nothing: a drag across every dot while it plays, a seek past them all, and"
          " a frame that comes 1.5 seconds after the last (the clock passing two dots meanwhile)",
          _drag == [] and _seek == [] and _gap == [] and 1300 < _gst["ms"] < 1900,
          json.dumps({"drag": _drag, "seek": _seek, "gap": _gap, "then": _gst}))
    _mg.evaluate("(id) => SkriblInline.mount(document.getElementById(id))[0].pause()", "mkPad")
    # MERGING, by the line's own width: dots closer than their size are one,
    # at their middle, standing for all of them. Marks set for this line's
    # pixels: a pair 4px apart, three within 4px, five within 4px, a chain 4px
    # apart (the first two join; the third is 6px from their middle), and one
    # alone. A line a third wider or more keeps the pair apart.
    _w = _mg.evaluate(_DOTS, "mkPad")["w"]
    _px = lambda x: x / _w * _PLAY  # noqa: E731
    _MM = ([{"ms": _px(20)}, {"ms": _px(24)}] + [{"ms": _px(60 + k * 2)} for k in range(3)]
           + [{"ms": _px(100 + k)} for k in range(5)] + [{"ms": _px(140)}, {"ms": _px(144)}, {"ms": _px(148)}]
           + [{"ms": _px(200)}])
    _mg.evaluate("([id, m]) => SkriblInline.mount(document.getElementById(id))[0].marks(m)", ["mkPad", _MM])
    _mg.wait_for_timeout(400)
    _mm = _mg.evaluate(_DOTS, "mkPad")["dots"]
    _got = [(round(d["x"], 1), d["n"]) for d in _mm]
    check("dots that would overlap are one, at their middle, standing for them all: two a step (data-n 2), three or"
          " more the next (3, never higher); never bigger than 5px, never a number; a chain joins only what"
          " overlaps",
          _got == [(22.0, "2"), (62.0, "3"), (102.0, "3"), (142.0, "2"), (148.0, "1"), (200.0, "1")]
          and all(d["w"] == 5 and d["h"] == 5 for d in _mm)
          and _mg.evaluate("(id) => [...document.getElementById(id).querySelectorAll('.skribl-inline-marks i')]"
                           ".every(e => !e.textContent && !e.children.length)", "mkPad"),
          json.dumps(_got))
    _mg.set_viewport_size({"width": 1200, "height": 874})
    _mg.wait_for_timeout(500)
    _wide = _mg.evaluate(_DOTS, "mkPad")
    _mg.set_viewport_size({"width": 402, "height": 874})
    _mg.wait_for_timeout(400)
    check("...by the line's own width: a wider line keeps apart the pair a phone's line doubles",
          _wide["w"] / _w > 1.3 and [d["n"] for d in _wide["dots"]][:2] == ["1", "1"],
          json.dumps({"w": [_w, _wide["w"]], "n": [d["n"] for d in _wide["dots"]]}))
    # marks(list) changes them: one added fades in where its moment is, one
    # taken away fades out, and a dot whose count changes keeps its element
    # and its place, its colour gliding.
    _mg.evaluate("([id, m]) => SkriblInline.mount(document.getElementById(id))[0].marks(m)", ["mkPad", _PMARKS])
    _mg.wait_for_timeout(400)
    _ch = _mg.evaluate("""async (id) => { const a = document.getElementById(id), p = SkriblInline.mount(a)[0];
        const els = () => [...a.querySelectorAll('.skribl-inline-marks i')];
        const before = els(), second = before[1];
        p.marks([{ ms: 300 }, { ms: 1300, n: 2 }, { ms: 1900, n: 2 }, { ms: 900 }]);
        const op = [], gone = [];
        for (let k = 0; k < 14; k++) { await new Promise(r => requestAnimationFrame(r));
          const add = els().find(e => !before.includes(e)); op.push(add ? +getComputedStyle(add).opacity : null); }
        const after = els(), kept = after.includes(second), bg = second.dataset.n;
        p.marks([{ ms: 300 }, { ms: 1300, n: 2 }, { ms: 900 }]);
        const last = before[2];
        for (let k = 0; k < 20; k++) { await new Promise(r => requestAnimationFrame(r));
          gone.push(last.isConnected ? +getComputedStyle(last).opacity : -1); }
        return { op, kept, n: bg, left: [second.style.left], fade: gone, returned: p.marks(), mine: p.marks() !== p.marks() }; }""",
                       "mkPad")
    check("player.marks(list) changes them: a moment added is a dot that fades in where its moment is; one whose"
          " count changes keeps its dot (the same element, in its place); one taken away fades out and is gone; it"
          " answers the list it holds (a copy)",
          _ch["op"] and _ch["op"][0] is not None and _ch["op"][0] < 0.5 and _ch["op"][-1] == 1 and len([o for o in _ch["op"] if o and 0.03 < o < 0.97]) >= 3
          and _ch["kept"] and _ch["n"] == "2" and len([o for o in _ch["fade"] if 0.03 < o < 0.97]) >= 3
          and _ch["fade"][-1] == -1 and _ch["returned"] == [{"ms": 300}, {"ms": 1300, "n": 2}, {"ms": 900}] and _ch["mine"],
          json.dumps(_ch))
    # NOTHING ELSE MOVES: the same post with marks and without.
    _LINE = """(id) => { const a = document.getElementById(id), R = e => { const r = e.getBoundingClientRect();
        return [Math.round(r.left * 100) / 100, Math.round(r.top * 100) / 100, Math.round(r.width * 100) / 100, Math.round(r.height * 100) / 100]; };
      const line = a.querySelector('.skribl-inline-line'), box = a.querySelector('.skribl-inline'), t = R(box)[1];
      return [box, line, line.querySelector('.skribl-inline-scrub'), line.querySelector('.skribl-inline-controls'),
              line.querySelector('.skribl-inline-say')].map(e => { const r = R(e); r[1] = Math.round((r[1] - t) * 100) / 100; return r; }); }"""
    check("nothing else moves: with marks the drawing, the line, the scrubber, mute and loop and the words are where"
          " they are without",
          _mg.evaluate(_LINE, "mkPad") == _mg.evaluate(_LINE, "mkBare"),
          json.dumps([_mg.evaluate(_LINE, "mkPad"), _mg.evaluate(_LINE, "mkBare")]))
    # A FLIP: none at rest (its pages say where a moment is, and they come
    # with the drawing); then each where its pages put it, fading in; and its
    # dots tell as the playhead reaches them, as a drawing's do.
    _mg.evaluate("() => document.getElementById('mkFlip').querySelector('.skribl-inline-line').scrollIntoView({ block: 'center' })")
    _mg.wait_for_timeout(300)
    _f0 = _mg.evaluate(_DOTS, "mkFlip")
    _mg.evaluate("(id) => { window.__mk = []; const p = SkriblInline.mount(document.getElementById(id))[0];"
                 " p.setLoop(false); p.play(); }", "mkFlip")
    _mg.wait_for_function("(id) => SkriblInline.mount(document.getElementById(id))[0].state().loaded", arg="mkFlip",
                          timeout=15000)
    _fop = _mg.evaluate("""async (id) => { const a = document.getElementById(id), out = [];
        for (let k = 0; k < 6; k++) { await new Promise(r => requestAnimationFrame(r));
          out.push([...a.querySelectorAll('.skribl-inline-marks i')].map(e => +getComputedStyle(e).opacity)); }
        return out; }""", "mkFlip")
    _mg.wait_for_timeout(1600)
    _fev = [(e["ms"], e["n"]) for e in _mg.evaluate("() => window.__mk") if e["id"] == "mkFlip"]
    _fh = []
    for _m in _FMARKS:
        _mg.evaluate("([id, ms]) => SkriblInline.mount(document.getElementById(id))[0].seek(ms)", ["mkFlip", _m["ms"]])
        _mg.wait_for_timeout(80)
        _fh.append(_mg.evaluate(_DOTS, "mkFlip")["head"])
    _f1 = _mg.evaluate(_DOTS, "mkFlip")
    _flin = [round(m["ms"] / 1333.33 * _f1["w"], 2) for m in _FMARKS]
    check("a Flip's marks wait for its pages: none at rest; once its drawing comes, each where the playhead is at"
          " that moment (a page a third of the line, whatever its length), not where its clock's share would be;"
          " they fade in",
          _f0["dots"] == [] and len(_f1["dots"]) == 3
          and all(h is not None and abs(d["x"] - h) < 0.6 for d, h in zip(_f1["dots"], _fh))
          and abs(_f1["dots"][1]["x"] - _flin[1]) > 8 and _fop and min(_fop[0] or [1]) < 0.9,
          json.dumps({"rest": _f0["dots"], "dots": [d["x"] for d in _f1["dots"]], "heads": _fh, "linear": _flin,
                      "fading": _fop[:2]}))
    check("...and they tell as the playhead reaches them, as a drawing's do",
          _fev == [(200, 1), (500, 1), (1200, 3)], json.dumps(_fev))
    check("no page errors with marks on the line", not _merrs, "; ".join(_merrs[:2]))
    _mctx.close()
    _mb.close()
finally:
    _mp.stop()

# ---------------------------------------------------------------------------
# THE PLAYER'S INSIDES ARE WRITTEN ONCE.
#
# skribl_feed.html used to hand-copy twenty-odd lines of the macro's internals
# for its draft box — the canvas, the veil, the mute and loop buttons — because
# a DRAFT has no id and the macro required one. That is the arrangement where
# the macro grows an element and the copy does not, and it was found only by
# building examples/host_app, whose author had no macro to call and would have
# copied the same block a third time.
#
# There is a skribl_inline_draft() macro now and both callers use it. This gate
# is on the SHAPE that made the copy possible: no template outside the macro
# file may write the player's internal class names itself.
_INTERNALS = ("skribl-inline-canvas", "skribl-inline-veil",
              "skribl-inline-mute", "skribl-inline-loop",
              "skribl-inline-prog", "skribl-inline-poster")
_macro_file = "_skribl_inline_player.html"
_offenders = []
for _tpl in sorted((ROOT / "skribl" / "templates").rglob("*.html")):
    if _tpl.name == _macro_file:
        continue
    _txt = _tpl.read_text(encoding="utf-8")
    _hits = [c for c in _INTERNALS if c in _txt]
    if _hits:
        _offenders.append(f"{_tpl.name}: {', '.join(_hits)}")
for _tpl in sorted((ROOT / "examples").rglob("*.html")) if (ROOT / "examples").exists() else []:
    _txt = _tpl.read_text(encoding="utf-8")
    _hits = [c for c in _INTERNALS if c in _txt]
    if _hits:
        _offenders.append(f"examples/{_tpl.name}: {', '.join(_hits)}")
check("no template hand-writes the in-post player's internals — they are the "
      "macro's, once",
      not _offenders, "; ".join(_offenders))
check("and there IS a draft macro, so a host previewing one need not copy them",
      "macro skribl_inline_draft" in
      (ROOT / "skribl" / "templates" / "skribl" / _macro_file).read_text(encoding="utf-8"))


print("\nINLINE — the title line under the player (v315)")
# The owner picked it from a mock: the drawing's name under the player, the
# way a caption follows a photo. OPT-IN through the macro, so a host that
# prints the title in its own layout, and every template written before this,
# renders exactly what it did. Rendered in-process here because the question is
# what the MACRO emits; the feed below is the browser half.
sys.path.insert(0, str(ROOT))
from flask import render_template_string as _rts
from app import app as _app
_T = ("{% from 'skribl/_skribl_inline_player.html' import skribl_inline %}"
      "{{ skribl_inline('abc123', title=t) }}")
with _app.test_request_context():
    _with = _rts(_T, t='Flower <i>for</i> you & me')
    _without = _rts(_T, t=None)
check("with a title, the macro puts one title line AFTER the player, not inside it",
      _with.count('class="skribl-inline-title"') == 1
      and _with.index('class="skribl-inline-title"') > _with.rindex("</div>"),
      _with[-200:])
check("...the title is escaped, never markup",
      "Flower &lt;i&gt;for&lt;/i&gt; you &amp; me" in _with and "<i>for</i>" not in _with,
      _with[-160:])
check("without one, nothing is rendered -- an existing host's template is unchanged",
      "skribl-inline-title" not in _without, _without[-120:])

try:
    from playwright.sync_api import sync_playwright as _spw
except Exception:
    _spw = None
if _spw:
    _tb = {"title": "Title line fixture", "version": 2, "schemaVersion": 2, "visibility": "public",
           "canvasSize": {"cssWidth": 800, "cssHeight": 600},
           "frames": [{"strokes": [{"x": 10, "y": 10, "color": "#fff", "size": 6, "t": 0},
                                   {"x": 300, "y": 200, "color": "#fff", "size": 6, "t": 99}],
                       "strokeGroups": [2]}]}
    _rq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_tb).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_rq, timeout=20) as _r:
        _tid = json.loads(_r.read().decode())["id"]
    with _spw() as _pw:
        _b = _pw.chromium.launch()
        _pg = _b.new_page(viewport={"width": 390, "height": 844})
        browsing.goto(_pg, BASE, "/feed")
        _pg.wait_for_timeout(1500)
        _tl = _pg.evaluate("""(id) => {
            const box = document.querySelector('.skribl-inline[data-skribl-id="' + id + '"]');
            if (!box) return null;
            const post = box.parentElement;
            const line = post.querySelector('.skribl-inline-title');
            const bodies = [...post.querySelectorAll('.pbody')].map(e => e.textContent);
            if (!line) return { line: null, bodies };
            const lr = line.getBoundingClientRect(), br = box.getBoundingClientRect();
            return { name: line.querySelector('b').textContent, kind: line.querySelector('span').textContent,
                     below: lr.top >= br.bottom - 1, h: lr.height, bodies }; }""", _tid)
        check("the feed shows a post's title on a line under its player, marked Skribl",
              bool(_tl) and _tl.get("name") == "Title line fixture" and _tl.get("kind") == "Skribl"
              and _tl.get("below") and _tl.get("h", 0) > 0, str(_tl))
        check("...and a post with no caption does not print its title twice",
              bool(_tl) and "Title line fixture" not in _tl.get("bodies", []), str(_tl))

        # PLACEMENT (v315): where the marker is, the drawing is. And the title
        # line is the drawing's NAME: never the default, never a copy of the
        # post's own opening words (the demo composer derives one from the
        # other when the drawing has no name).
        def _mk(title, caption):
            _bd = dict(_tb, title=title, caption=caption)
            _rq2 = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_bd).encode(),
                                          headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(_rq2, timeout=20) as _r2:
                return json.loads(_r2.read().decode())["id"]
        _placed = _mk("Named drawing", "Above the drawing.\n[skribl]\nBelow the drawing.")
        _plain = _mk("Plain named", "Just words, no marker.")
        _derived = _mk("Morning sketch on the bus", "Morning sketch on the bus")
        _untitled = _mk("Untitled Skribl", "Words only.")
        browsing.goto(_pg, BASE, "/feed")
        _pg.wait_for_timeout(1500)
        _SHAPE = """(id) => { const box = document.querySelector('.skribl-inline[data-skribl-id="' + id + '"]');
            if (!box) return null;
            return [...box.parentElement.children].map(e => e === box ? 'PLAYER'
              : e.classList.contains('pbody') ? 'TEXT:' + e.textContent
              : e.classList.contains('skribl-inline-title') ? 'TITLE:' + e.querySelector('b').textContent
              : '-').filter(x => x !== '-'); }"""
        _s = _pg.evaluate(_SHAPE, _placed)
        check("a marker puts the drawing between the words: text, player, title, text",
              _s == ["TEXT:Above the drawing.", "PLAYER", "TITLE:Named drawing", "TEXT:Below the drawing."],
              str(_s))
        _s = _pg.evaluate(_SHAPE, _plain)
        check("...no marker keeps the old order: text, then the player",
              _s == ["TEXT:Just words, no marker.", "PLAYER", "TITLE:Plain named"], str(_s))
        _s = _pg.evaluate(_SHAPE, _derived)
        check("...a title that is only the post's opening words gets no title line",
              _s == ["TEXT:Morning sketch on the bus", "PLAYER"], str(_s))
        _s = _pg.evaluate(_SHAPE, _untitled)
        check("...and neither does the Untitled Skribl default",
              _s == ["TEXT:Words only.", "PLAYER"], str(_s))

        # A TAP ON THE PLAYER IS THE PLAYER'S (v316). skribls.net makes a
        # whole post a link: article[data-href] navigates on any click whose
        # target is not inside a, button, label, .actions, video, audio or
        # .video-embed. The player's box is a div, so on the real profile page
        # a tap started playback and then left for /post/<n>. The host's rule
        # is copied here onto the post the player sits in, and a real click
        # (not a scripted one) goes to the box's centre.
        print("\nIN-POST — a tap plays in place under a host that makes the whole post a link")
        _pg.evaluate("""(id) => { const box = document.querySelector('.skribl-inline[data-skribl-id="' + id + '"]');
            const card = box.parentElement; window.__cardNav = 0;
            card.addEventListener('click', (e) => {
              if (e.target.closest('a, button, label, .actions, video, audio, .video-embed')) return;
              window.__cardNav++; }); }""", _plain)
        _pb = _pg.locator('.skribl-inline[data-skribl-id="' + _plain + '"]').first
        _pb.scroll_into_view_if_needed()
        _bb = _pb.bounding_box()
        _pg.mouse.click(_bb["x"] + _bb["width"] / 2, _bb["y"] + _bb["height"] / 2)
        _pg.wait_for_timeout(900)
        # STARTED, read from the player: playing, loading, or (repeat off to
        # start since Nov 15) already played through to its end and resting.
        _tap = _pg.evaluate("""(id) => { const box = document.querySelector('.skribl-inline[data-skribl-id="' + id + '"]');
            const p = box._skriblInline, s = p && p.state();
            return { nav: window.__cardNav, cls: box.className,
                     played: !!s && s.elapsedMs > 0, state: s && s.state }; }""", _plain)
        check("the tap starts the drawing and never reaches the post's own link",
              _tap["nav"] == 0 and ("is-playing" in _tap["cls"] or "is-loading" in _tap["cls"] or _tap["played"]),
              str(_tap))

        # POSTS ADDED AFTER LOAD (v316). skribls.net's infinite scroll appends
        # server-rendered posts to the feed; the player mounts once, at load, so
        # a Skribl on page two showed its poster and did nothing when tapped.
        # docs/INTEGRATION.md now tells a host to call SkriblInline.mount() after
        # inserting; this does what that host does: clone a posted box as fresh
        # markup, insert it, mount, tap it for real. And mount() again over the
        # whole page must not give any box a second player.
        print("\nIN-POST — a post added after the page loaded plays once mounted, and re-mounting is safe")
        _before = _pg.evaluate("() => SkriblInline.players().length")
        _pg.evaluate("""(id) => { const src = document.querySelector('.skribl-inline[data-skribl-id="' + id + '"]');
            const tmp = document.createElement('div'); tmp.innerHTML = src.outerHTML;
            const box = tmp.firstElementChild; box.classList.remove('is-playing', 'is-paused', 'is-loading');
            box.id = 'lateSkribl'; const host = document.createElement('article');
            host.appendChild(box); src.parentElement.parentElement.appendChild(host); }""", _derived)
        _unmounted = _pg.evaluate("() => SkriblInline.players().length")
        _pg.evaluate("() => { SkriblInline.mount(document); SkriblInline.mount(document); }")
        _after = _pg.evaluate("() => SkriblInline.players().length")
        _lb = _pg.locator("#lateSkribl")
        _lb.scroll_into_view_if_needed()
        _lbb = _lb.bounding_box()
        _pg.mouse.click(_lbb["x"] + _lbb["width"] / 2, _lbb["y"] + _lbb["height"] / 2)
        _pg.wait_for_timeout(900)
        _late = _pg.evaluate("""() => { const box = document.getElementById('lateSkribl'),
            p = box._skriblInline, s = p && p.state();
            return { cls: box.className, played: !!s && s.elapsedMs > 0 }; }""")
        _lcls = _late["cls"]
        check("mount() picks up the new box once, and calling it twice adds nothing more",
              _unmounted == _before and _after == _before + 1, f"before {_before}, inserted {_unmounted}, after two mounts {_after}")
        check("...and the late post plays when tapped",
              "is-playing" in _lcls or "is-loading" in _lcls or _late["played"], str(_late))
        _b.close()


# AN ERASER STROKE REVEALS THE DRAWING'S BACKGROUND, NOT THE BOX. The player
# paints the background into the same canvas as the ink, and an erase is
# destination-out, so on the direct path it cut through the background too and
# showed the box's own dark ground: a light drawing with an eraser stroke
# replayed with black lines in every feed, library and embed (the owner saw it
# on How it works' Eraser card). The fixture is that card's example -- a real
# recording, drawn through Pad with the eraser -- posted and played in a feed
# box, sampled along the eraser's own recorded path.
print("\nIN-POST — an eraser stroke reveals the drawing's background, not the box behind it")
with sync_playwright() as _ep:
    _eb = _ep.chromium.launch()
    _ex = json.loads((ROOT / "skribl" / "static" / "help" / "demos" / "eraser.json").read_text())
    _ex["title"] = "Eraser probe"
    _req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_ex).encode(),
                                  headers={"Content-Type": "application/json"})
    _esid = json.loads(urllib.request.urlopen(_req).read())["id"]
    _path = [s for s in _ex["frames"][0]["strokes"] if s.get("erase")]
    _ground = _ex["frames"][0]["background"]["color"]
    _epg = _eb.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(_epg, BASE, "/feed")
    _epg.evaluate("""(id) => { const src = document.querySelector('.skribl-inline[data-skribl-id]');
        const tmp = document.createElement('div'); tmp.innerHTML = src.outerHTML;
        const box = tmp.firstElementChild; box.classList.remove('is-playing', 'is-paused', 'is-loading');
        box.setAttribute('data-skribl-id', id); box.id = 'eraserProbe';
        box.querySelectorAll('img').forEach(i => i.remove());
        const host = document.createElement('article'); host.appendChild(box);
        src.parentElement.parentElement.prepend(host); SkriblInline.mount(document); }""", _esid)
    _epg.locator("#eraserProbe").scroll_into_view_if_needed()
    # Once through and stop: a feed box loops, and a sample taken mid-loop can
    # land before the eraser stroke and see nothing to find (it did).
    _epg.evaluate("(id) => { const p = SkriblInline.find(id); p.setLoop(false); p.play(); }", _esid)
    try:
        _epg.wait_for_function("(id) => { const p = SkriblInline.find(id); return p && p.state().loaded"
                               " && p.state().state !== 'playing' && p.state().state !== 'loading'; }",
                               arg=_esid, timeout=20000)
    except PWTimeout:
        pass
    _epg.wait_for_timeout(300)
    _er = _epg.evaluate("""([pts, w]) => {
        const c = document.querySelector('#eraserProbe .skribl-inline-canvas');
        if (!c || !c.width) return null;
        const x = c.getContext('2d'), k = c.width / w; let dark = 0, n = 0;
        for (let i = 0; i < pts.length; i += 4) {
          const d = x.getImageData(Math.round(pts[i].x * k), Math.round(pts[i].y * k), 1, 1).data;
          n++; if (d[3] < 200 || d[0] + d[1] + d[2] < 150) dark++; }
        return { n, dark, ground: (() => { const d = x.getImageData(4, 4, 1, 1).data; return [d[0], d[1], d[2], d[3]]; })() }; }""",
        [_path, _ex["canvasSize"]["cssWidth"]])
    _done = _epg.evaluate("(id) => { const s = SkriblInline.find(id).state(); return [s.state, s.loaded]; }", _esid)
    check("the probe is real: the eraser example played through in a feed box, over its own paper",
          _er is not None and _er["n"] > 10 and _er["ground"][0] > 200 and _done[0] != "playing",
          f"{_er}, ground {_ground}, player {_done}")
    check("along the eraser's path the drawing's paper shows, never the box's dark ground",
          _er is not None and _er["dark"] == 0,
          f"{_er} — dark or see-through samples on the eraser's path are the erase cutting through "
          f"the background to the box behind it")
    _eb.close()


# ---------------------------------------------------------------------------
print("\nSCRUBBING A LONG POST -- a seek starts from the nearest copy and paints what a seek from zero paints")
# The v322 plan's step 3, for the in-post player. Its compositor keeps the
# photo as a layer of its own, which an eraser reveals, so its copies are of
# the ink layer and come back on a fresh compositor (lib/seekcache.js's source
# and put). THE REFERENCE is the same post on a page where lib/seekcache.js is
# refused, so that player seeks from zero as it always did; every byte of the
# canvas is hashed after each of ten seeks and the two pages must agree. The
# seeks after the first must also have started near their targets. One post
# goes through the compositor (see-through strokes and erasers), one does not.
LONGPOST = """([n, mixed]) => { let s = 11; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647;
  const pts = [], groups = []; let t = 0, gi = 0;
  while (pts.length < n) {
    const m = 20 + Math.floor(rnd() * 200); let x = 60 + rnd() * 700, y = 60 + rnd() * 480, a = rnd() * 6.283;
    const col = mixed && gi % 5 === 2 ? 'rgba(124,92,255,0.45)' : ['#1f1b2e', '#7c5cff', '#ff7a59'][gi % 3];
    const er = mixed && gi % 23 === 7; let k = 0;
    for (let i = 0; i < m && pts.length < n; i++, k++) {
      pts.push({ x: x, y: y, color: col, size: 2.5 + 6 * Math.sin(Math.PI * i / m), t: Math.round(t), start: i === 0, erase: er });
      a += (rnd() - 0.5) * 0.3; x = Math.min(800, Math.max(10, x + Math.cos(a) * 5)); y = Math.min(590, Math.max(10, y + Math.sin(a) * 5));
      t += 18; }
    groups.push(k); gi++; t += 200 + rnd() * 900; }
  return { pts: pts, groups: groups }; }"""
_HASH = """(id) => { const c = document.querySelector('[data-skribl-id="' + id + '"] .skribl-inline-canvas');
  const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let h = 2166136261;
  for (let i = 0; i < d.length; i++) { h ^= d[i]; h = Math.imul(h, 16777619); }
  let ink = 0; for (let i = 3; i < d.length; i += 4) if (d[i - 3] < 200) ink++;
  return [h >>> 0, ink]; }"""
SEQ3 = [0.9, 0.3, 0.95, 0.5, 0.52, 0.1, 1.0, 0.75, 0.76, 0.2]
with sync_playwright() as _sp3:
    _b3 = _sp3.chromium.launch()
    _ids = {}
    try:
        _gp = _b3.new_page()
        browsing.goto(_gp, BASE, "/skribl-pad")
        for _kind, _mixed in (("layered", True), ("opaque", False)):
            _gen = _gp.evaluate(LONGPOST, [19000, _mixed])
            _req = urllib.request.Request(
                BASE + "/api/skribls", headers={"Content-Type": "application/json"},
                data=json.dumps({"title": f"Harness long {_kind}", "visibility": "public", "version": 2,
                                 "schemaVersion": 2, "playbackMode": "replay", "fps": None,
                                 "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                                 "frames": [{"strokes": _gen["pts"], "strokeGroups": _gen["groups"],
                                             "background": {"color": "#f6f2ea"}}]}).encode())
            with urllib.request.urlopen(_req, timeout=30) as _r:
                _ids[_kind] = json.loads(_r.read().decode())["id"]
        _gp.close()
    except Exception as exc:                               # noqa: BLE001
        check("two long posts were made (fixture)", False, f"{type(exc).__name__}: {exc}")

    def _scrub(block):
        pg = _b3.new_page(viewport={"width": 620, "height": 900})
        if block:
            pg.route("**/lib/seekcache.js*", lambda r: r.abort())
        browsing.goto(pg, BASE, "/feed")
        out = {}
        for kind, sid in _ids.items():
            pg.evaluate("(id) => { const el = document.querySelector('[data-skribl-id=\"' + id + '\"]');"
                        " el.scrollIntoView(); el.click(); }", sid)
            pg.wait_for_function("(id) => window.SkriblInline.find(id) && window.SkriblInline.find(id).state().loaded",
                                 arg=sid, timeout=20000)
            rows = []
            for f in SEQ3:
                # Once it lands: a far first jump races there.
                st = pg.evaluate("([id, f]) => new Promise(res => { const p = window.SkriblInline.find(id);"
                                 " p.seek(f * p.state().totalMs);"
                                 " const t = () => p.state().racing ? requestAnimationFrame(t) : res(p.state()); t(); })", [sid, f])
                rows.append((f, pg.evaluate(_HASH, sid), st["copies"], st["drawnLast"], st["stretch"]))
            out[kind] = rows
        pg.close()
        return out

    if len(_ids) == 2:
        _with, _without = _scrub(False), _scrub(True)
        for _kind in ("layered", "opaque"):
            _a, _z = _with[_kind], _without[_kind]
            _diff = [f for (f, h, *_), (_f, hz, *_) in zip(_a, _z) if h[0] != hz[0]]
            check(f"[{_kind} post, 19,000 points] the reference really seeks from zero: no copies on the page that refuses the cache",
                  all(r[2] == 0 for r in _z) and all(r[1][1] > 1000 for r in _z[:1]),
                  f"copies {[r[2] for r in _z]}, ink {_z[0][1][1]}")
            check(f"[{_kind} post, 19,000 points] every seek of ten paints exactly what a seek from zero paints",
                  not _diff, f"{len(_diff)} of 10 differ: {_diff}")
            _stretch = _a[0][4]
            _after = [(f, d) for f, _h, _c, d, _s in _a[1:]]
            check(f"[{_kind} post, 19,000 points] ...it keeps copies, and every seek after the first starts near its target",
                  _a[-1][2] >= 1 and 0 < _stretch and all(0 <= d <= 2 * _stretch for _, d in _after),
                  f"copies {_a[-1][2]}, stretch {_stretch}, points drawn after the first {_after}")
    _b3.close()


# ---------------------------------------------------------------------------
print("\nTHE FIRST FAR JUMP RACES THERE -- the in-post player keeps moving, and lands on exactly today's picture")
# The owner's pick A, from the mock, in the in-post player (a feed, the
# Gallery, the Library): a first jump to a far part of a long post is drawn a
# slice a frame (lib/seekcache.js race()), not all at once. Read at 2x, where a
# stretch between copies is wider than a race's threshold. THE REFERENCE is
# the same post on a page that refuses lib/seekcache.js, so its player seeks
# from zero at once, as every seek used to; every byte is hashed on both. The
# bar for "keeps moving" is no task past 300 ms: the same jump drawn at once is
# one task of over a second here, and a frame that also takes a copy of a 2x
# canvas, drawn in software, runs to 60 ms or so, and past 200 with other
# suites sharing the machine.
_FF_WATCH = """() => { if (!window.__ff) { window.__ff = { lt: [], frames: 0 };
    new PerformanceObserver(l => { for (const e of l.getEntries()) window.__ff.lt.push(Math.round(e.duration)); }).observe({ type: 'longtask' });
    const f = () => { window.__ff.frames++; requestAnimationFrame(f); }; requestAnimationFrame(f); }
  window.__ff.lt = []; window.__ff.frames = 0; }"""
_FF_LANDED = """(id) => new Promise(res => { const p = window.SkriblInline.find(id), t0 = performance.now();
    const t = () => { if (p.state().racing && performance.now() - t0 < 60000) return requestAnimationFrame(t);
      const fr = window.__ff ? window.__ff.frames : 0, ms = Math.round(performance.now() - t0);
      requestAnimationFrame(() => requestAnimationFrame(() => setTimeout(() =>
        res({ frames: fr, ms: ms, lt: window.__ff ? window.__ff.lt.slice() : [], racing: p.state().racing }), 60))); };
    t(); })"""
_FF_STATE = "(id) => { const s = window.SkriblInline.find(id).state(); return [s.state, s.racing, s.elapsedMs, s.totalMs]; }"
# PRESSES MID-RACE GO IN ONE TASK, a couple of frames into the race, so it
# cannot land between them: with real clicks it did on CI, the waiting Play
# started, and the second press paused real playback. `_FF_IN(body)` seeks to
# `f` of the post, waits two frames and runs `body` with `p`, `el` (the post)
# and `st()` (its state) in hand.
def _FF_IN(body):
    return ("""async ([id, f, sel]) => { const p = window.SkriblInline.find(id),
        el = document.querySelector('[data-skribl-id="' + id + '"]');
      const st = () => { const s = p.state(); return [s.state, s.racing, s.elapsedMs, s.totalMs]; };
      p.seek(f * p.state().totalMs); await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      """ + body + " }")
with sync_playwright() as _sp4:
    _b4 = _sp4.chromium.launch()
    _ffid = None
    try:
        _gp = _b4.new_page()
        browsing.goto(_gp, BASE, "/skribl-pad")
        _gen = _gp.evaluate(LONGPOST, [120000, True])
        _req = urllib.request.Request(
            BASE + "/api/skribls", headers={"Content-Type": "application/json"},
            data=json.dumps({"title": "Harness two-hour post", "visibility": "public", "version": 2,
                             "schemaVersion": 2, "playbackMode": "replay", "fps": None,
                             "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                             "frames": [{"strokes": _gen["pts"], "strokeGroups": _gen["groups"],
                                         "background": {"color": "#f6f2ea"}}]}).encode())
        with urllib.request.urlopen(_req, timeout=60) as _r:
            _ffid = json.loads(_r.read().decode())["id"]
        _gen = None
        _gp.close()
    except Exception as exc:                               # noqa: BLE001
        check("a two-hour post was made (fixture)", False, f"{type(exc).__name__}: {exc}")

    def _ffpage(block=False, play=True):
        pg = _b4.new_page(viewport={"width": 620, "height": 900}, device_scale_factor=2)
        if block:
            pg.route("**/lib/seekcache.js*", lambda r: r.abort())
        browsing.goto(pg, BASE, "/feed")
        pg.wait_for_function("(id) => !!document.querySelector('[data-skribl-id=\"' + id + '\"]')", arg=_ffid, timeout=30000)
        pg.evaluate("(id) => document.querySelector('[data-skribl-id=\"' + id + '\"]').scrollIntoView({ block: 'center' })", _ffid)
        pg.click(f'[data-skribl-id="{_ffid}"]')                # a tap: it loads and plays
        pg.wait_for_function("(id) => window.SkriblInline.find(id) && window.SkriblInline.find(id).state().loaded", arg=_ffid, timeout=30000)
        pg.wait_for_timeout(600)
        if not play:
            pg.evaluate("(id) => window.SkriblInline.find(id).pause()", _ffid)
        return pg

    if _ffid:
        _ref = _ffpage(block=True, play=False)

        def _refhash(ms):
            _ref.evaluate("([id, ms]) => window.SkriblInline.find(id).seek(ms)", [_ffid, ms])
            return _ref.evaluate(_HASH, _ffid)[0]

        _pl = _ffpage()
        _pl.evaluate(_FF_WATCH)
        _sel = f'[data-skribl-id="{_ffid}"] + .skribl-inline-line .skribl-inline-scrub'
        _bx = _pl.locator(_sel).bounding_box()
        _x = round(_bx["x"] + _bx["width"] * 0.8)
        _pl.mouse.click(_x, _bx["y"] + _bx["height"] / 2)      # a tap on the line while it plays
        _f = (_x - _bx["x"]) / _bx["width"]
        _now = _pl.evaluate("([id, sel]) => { const s = window.SkriblInline.find(id).state();"
                            " return { racing: s.racing, state: s.state, f: s.elapsedMs / s.totalMs,"
                            " now: +document.querySelector(sel).getAttribute('aria-valuenow') }; }", [_ffid, _sel])
        check("[in-post, 120,000 points, 2x] a first far jump races there: the line says where it was pointed at once, and the Play the scrub carries on with waits, saying it plays",
              _now["racing"] and _now["state"] == "playing" and abs(_now["f"] - _f) < 0.01 and _now["now"] == round(_now["f"] * 100), str(_now))
        _land = _pl.evaluate(_FF_LANDED, _ffid)
        check("[in-post] ...the page keeps moving while it does: frames are painted, and none is held up past 300 ms",
              not _land["racing"] and _land["frames"] >= 5 and max(_land["lt"] or [0]) < 300,
              f"{_land['frames']} frames in {_land['ms']} ms, long tasks {_land['lt']}")
        _s1 = _pl.evaluate(_FF_STATE, _ffid)
        _pl.wait_for_timeout(300)
        _s2 = _pl.evaluate(_FF_STATE, _ffid)
        _ms = _pl.evaluate("(id) => { const p = window.SkriblInline.find(id); p.pause(); const ms = p.state().elapsedMs; p.seek(ms); return ms; }", _ffid)
        _same = _pl.evaluate(_HASH, _ffid)[0] == _refhash(_ms)
        check("[in-post] ...it plays on from where it landed, and the picture is exactly what a seek from zero paints",
              _s1[0] == _s2[0] == "playing" and _s2[2] > _s1[2] >= _now["f"] * _s1[3] - 1 and _same,
              f"{_s1[:3]} -> {_s2[:3]}, same picture {_same}")
        _d = _pl.evaluate("""async (id) => { const p = window.SkriblInline.find(id), T = p.state().totalMs; p.seek(T);
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const mid = p.state().racing; p.seek(0.93 * T); const again = p.state().racing;
            await new Promise(res => { const t = () => p.state().racing ? requestAnimationFrame(t) : res(); t(); });
            return { mid: mid, again: again, ms: p.state().elapsedMs }; }""", _ffid)
        _same = _pl.evaluate(_HASH, _ffid)[0] == _refhash(_d["ms"])
        check("[in-post] a newer seek mid-race takes over from where the canvas stands, and lands exactly too",
              _d["mid"] and _d["again"] and _same, f"{_d}, same picture {_same}")
        _pl.close()

        # Anything that repaints stops a race: settled mid-race (scrolled past,
        # or another post started), it shows the post at rest and nothing races
        # on over it.
        _pl = _ffpage()
        _pl.evaluate("(id) => { const p = window.SkriblInline.find(id); p.seek(0.9 * p.state().totalMs); }", _ffid)
        _pl.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        _was = _pl.evaluate("(id) => window.SkriblInline.find(id).state().racing", _ffid)
        _pl.evaluate("(id) => window.SkriblInline.find(id).settle()", _ffid)
        _pl.evaluate("() => new Promise(r => { let n = 8; const t = () => --n ? requestAnimationFrame(t) : r(); requestAnimationFrame(t); })")
        _ref.evaluate("(id) => window.SkriblInline.find(id).settle()", _ffid)
        _same = _pl.evaluate(_HASH, _ffid)[0] == _ref.evaluate(_HASH, _ffid)[0]
        check("[in-post] settled while it races, it shows the post at rest, and nothing races on over it",
              _was and _same and not _pl.evaluate("(id) => window.SkriblInline.find(id).state().racing", _ffid),
              f"racing when settled {_was}, same picture {_same}")
        # Play pressed mid-race waits for the landing, and a second press takes
        # it back: by a tap on the post, and by its keys. The first from rest,
        # as the Library seeks a post nobody has played yet: taken back, it is
        # paused where it was pointed, not "at rest" with its drawing showing.
        _q1, _q2 = _pl.evaluate(_FF_IN("el.click(); const a = st(); el.click(); return [a, st()];"), [_ffid, 0.5, ""])
        _pl.evaluate(_FF_LANDED, _ffid); _pl.wait_for_timeout(300)
        _q3 = _pl.evaluate(_FF_STATE, _ffid)
        check("[in-post] Play pressed mid-race (a tap, from rest) says it plays and waits; a second tap takes it back, paused where it was pointed",
              _q1[:2] == ["playing", True] and _q2[:2] == ["paused", True] and _q3[:2] == ["paused", False]
              and abs(_q3[2] - 0.5 * _q3[3]) < 1, f"{_q1} {_q2} {_q3}")
        _k1, _k2 = _pl.evaluate(_FF_IN("""const key = () => el.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', bubbles: true, cancelable: true }));
            key(); const a = st(); key(); return [a, st()];"""), [_ffid, 0.97, ""])
        _pl.evaluate(_FF_LANDED, _ffid); _pl.wait_for_timeout(300)
        _k3 = _pl.evaluate(_FF_STATE, _ffid)
        check("[in-post] ...and so do its keys",
              _k1[:2] == ["playing", True] and _k2[:2] == ["paused", True] and _k3[:2] == ["paused", False]
              and abs(_k3[2] - 0.97 * _k3[3]) < 1, f"{_k1} {_k2} {_k3}")
        _pl.close()

        # A drag holds a Play that waits, as it holds playing: nothing starts
        # under the finger, and letting go plays.
        _pl = _ffpage()
        _HOLD = """const bar = document.querySelector(sel), r = bar.getBoundingClientRect();
            const ptr = (t) => bar.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, isPrimary: true,
              pointerId: 9, button: 0, clientX: r.left + r.width * 0.95, clientY: r.top + r.height / 2 }));"""
        _g1, _gd = _pl.evaluate(_FF_IN("el.click(); const a = st(); " + _HOLD + " ptr('pointerdown'); return [a, st()];"),
                                [_ffid, 0.5, _sel])   # a Play that waits, then the finger goes down on the line, and stays
        _pl.evaluate(_FF_LANDED, _ffid); _pl.wait_for_timeout(300)
        _g2 = _pl.evaluate(_FF_STATE, _ffid)
        _pl.wait_for_timeout(300)
        _g3 = _pl.evaluate(_FF_STATE, _ffid)
        _pl.evaluate("([id, f, sel]) => { " + _HOLD + " ptr('pointerup'); }", [_ffid, 0, _sel]); _pl.wait_for_timeout(400)
        _g4 = _pl.evaluate(_FF_STATE, _ffid)
        check("[in-post] a drag holds a Play that waits, as it holds playing: nothing starts under the finger, and letting go plays",
              _g1[:2] == ["playing", True] and _gd[:2] == ["paused", True] and _g2[0] == "paused" and _g3[0] == "paused"
              and _g2[2] == _g3[2] and _g4[0] == "playing" and _g4[2] > _g3[2], f"{_g1} {_gd} {_g2} {_g3} {_g4}")
        _pl.close()
        _ref.close()
    _b4.close()


# ---------------------------------------------------------------------------
# A DRAWING THAT CAN'T BE SHOWN SAYS SO KINDLY (the owner's pick after v322,
# from a mock on skribls.net's own Home page). It was a black box -- the blank
# poster was the dark canvas ground -- then red words in the code face and a
# Play that did nothing. Two probes, cloned from the feed's own box with their
# lines: one for a drawing that is gone (an id the API answers 404 for, which
# is also its answer for a post this viewer may no longer see) and one for a
# real post whose payload request is dropped and then let through. The host's
# ground is set light, as skribls.net's is, so the black box and the page's
# ground cannot be mistaken for each other. Every probe of what is SEEN reads
# pixels or elementFromPoint, never a rect.
print("\nIN-POST — a drawing that can't be shown says so kindly, in the page's own colours and type")
_GONE_WORDS = "This drawing isn’t here anymore."
_DROP_WORDS = ["Couldn’t load this drawing.", "Tap to try again."]
_GROUND = (246, 248, 250)          # the host's --bg-elev, set below


def _px(pg, sel, fx, fy):
    """The colour PAINTED at a fraction of an element's box (a screenshot, not a style)."""
    import io
    from PIL import Image
    r = pg.locator(sel).bounding_box()
    shot = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
    k = shot.width / pg.viewport_size["width"]
    return shot.getpixel((int((r["x"] + r["width"] * fx) * k), int((r["y"] + r["height"] * fy) * k)))


def _near(c, ref, tol=8):
    return all(abs(a - b) <= tol for a, b in zip(c, ref))


def _purple_at_centre(pg, sel, half=30):
    """Pixels of the Play disc's purple (its arrow and its ring) painted within
    `half` CSS px of the box's centre. elementFromPoint cannot answer this: the
    veil and the disc take no pointer events, so it sees straight through them."""
    import io
    from PIL import Image
    r = pg.locator(sel).bounding_box()
    shot = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
    k = shot.width / pg.viewport_size["width"]
    cx, cy = (r["x"] + r["width"] / 2) * k, (r["y"] + r["height"] / 2) * k
    n = 0
    for x in range(int(cx - half * k), int(cx + half * k)):
        for y in range(int(cy - half * k), int(cy + half * k)):
            pr, pg_, pb = shot.getpixel((x, y))
            if pb > 200 and pb - pg_ > 70 and pr < 190:
                n += 1
    return n


with sync_playwright() as _kp:
    _kb = _kp.chromium.launch()
    _kc = json.loads((ROOT / "skribl" / "static" / "help" / "demos" / "cat.json").read_text())
    _kc["title"] = "Kind probe"
    _kreq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_kc).encode(),
                                   headers={"Content-Type": "application/json"})
    _kid = json.loads(urllib.request.urlopen(_kreq).read())["id"]
    _kpg = _kb.new_page(viewport={"width": 402, "height": 874}, device_scale_factor=2)
    _asked = []
    _kpg.on("request", lambda r: _asked.append(r.url) if "/api/skribls/" in r.url else None)
    browsing.goto(_kpg, BASE, "/feed")
    # The probes are the macro's own markup: the feed page carries it as the
    # template its script fills in, so no internals are written here by hand.
    _kpg.evaluate("""([gone, real]) => {
        const st = document.documentElement.style;
        st.setProperty('--bg-elev', '#f6f8fa'); st.setProperty('--text-dim', '#5b7083');
        const tpl = document.getElementById('skriblPostTpl').innerHTML;
        for (const [id, pid] of [[gone, 'goneProbe'], [real, 'dropProbe']]) {
          const host = document.createElement('article'); host.id = pid + 'Post';
          host.style.cssText = 'display:block; width: 360px; margin: 16px auto';
          host.innerHTML = tpl.split('__ID__').join(id);
          host.querySelector('.skribl-inline').id = pid;
          host.querySelector('.skribl-inline-line').id = pid + 'Line';
          document.body.prepend(host);
        }
        SkriblInline.mount(document); }""", ["gone0000000", _kid])
    # The blank must LOAD to be judged: an SVG that is not valid XML (a double
    # hyphen in its comment did it once, in this change) never paints, and a
    # box with nothing in it would pass the colour test for the wrong reason.
    try:
        _kpg.wait_for_function("() => { const i = document.querySelector('#goneProbe .skribl-inline-poster');"
                               " return i.complete && i.naturalWidth > 0; }", timeout=10000)
        _blank = True
    except PWTimeout:
        _blank = False
    _kpg.locator("#goneProbePost").scroll_into_view_if_needed(); _kpg.wait_for_timeout(300)
    _rest = _px(_kpg, "#goneProbe", 0.12, 0.5)
    check("at rest, a drawing with no poster of its own shows the page's ground, not a black box",
          _blank and _near(_rest, _GROUND),
          f"painted {_rest}, the page's ground {_GROUND}" + ("" if _blank else "; the blank poster never loaded"))

    _kpg.locator("#goneProbe").click()
    try:
        _kpg.wait_for_function("() => SkriblInline.find('gone0000000').state().failed", timeout=10000)
    except PWTimeout:
        pass
    _kpg.wait_for_timeout(300)
    _g = _kpg.evaluate("""() => { const b = document.querySelector('#goneProbe'), e = b.querySelector('.skribl-inline-err');
        const ln = document.querySelector('#goneProbeLine');
        return { words: e && !e.hidden ? e.innerText.replace(/\\s+/g, ' ').trim() : null,
                 font: e ? getComputedStyle(e).fontFamily : null, host: getComputedStyle(b.parentElement).fontFamily,
                 line: getComputedStyle(ln).display, label: b.getAttribute('aria-label'),
                 failed: SkriblInline.find('gone0000000').state().failed }; }""")
    _gonePx = _px(_kpg, "#goneProbe", 0.12, 0.5)
    _gonePurple = _purple_at_centre(_kpg, "#goneProbe")
    check("a drawing that is gone says so in plain words, and says 'drawing' -- on skribls.net every post is a Skribl",
          _g["words"] == _GONE_WORDS, f"{_g['words']!r}")
    check("...in the page's own type, not the code face",
          _g["font"] == _g["host"] and "monospace" not in (_g["font"] or ""), f"{_g['font']!r} vs the page's {_g['host']!r}")
    check("...on the page's ground, with nothing painted that asks for a tap: no Play where the words are",
          _gonePurple == 0 and _near(_gonePx, _GROUND),
          f"{_gonePurple} pixels of the Play disc's purple at the centre; the ground painted {_gonePx}")
    check("...and the line under it steps away: there is nothing to scrub",
          _g["line"] == "none", f"the line's display is {_g['line']!r}")
    check("...and the box's name says the same words, for a screen reader",
          _g["label"] == _GONE_WORDS, f"{_g['label']!r}")
    _before = len([u for u in _asked if "gone0000000" in u])
    _kpg.locator("#goneProbe").click(); _kpg.wait_for_timeout(700)
    _after = len([u for u in _asked if "gone0000000" in u])
    check("a second tap on a drawing that is gone asks the server nothing more",
          _before == 1 and _after == 1, f"payload requests: {_before} after the first tap, {_after} after the second")

    _kpg.route(f"**/api/skribls/{_kid}", lambda r: r.abort())
    _kpg.locator("#dropProbePost").scroll_into_view_if_needed(); _kpg.wait_for_timeout(200)
    _kpg.locator("#dropProbe").click()
    try:
        _kpg.wait_for_function(f"() => SkriblInline.find('{_kid}').state().failed", timeout=10000)
    except PWTimeout:
        pass
    _kpg.wait_for_timeout(300)
    _d = _kpg.evaluate("""() => { const e = document.querySelector('#dropProbe .skribl-inline-err');
        return e && !e.hidden ? [...e.querySelectorAll('span')].map(s => s.innerText.trim()) : (e ? [e.innerText] : null); }""")
    check("a drawing that couldn't load (a dropped connection) says so, and offers another try",
          _d == _DROP_WORDS, f"{_d}")
    _kpg.unroute(f"**/api/skribls/{_kid}")
    _kpg.locator("#dropProbe").click()
    try:
        _kpg.wait_for_function(f"() => {{ const s = SkriblInline.find('{_kid}').state(); return s.loaded && s.state === 'playing'; }}",
                               timeout=10000)
    except PWTimeout:
        pass
    _r = _kpg.evaluate(f"""() => {{ const s = SkriblInline.find('{_kid}').state(), b = document.querySelector('#dropProbe');
        return [s.state, s.loaded, !!s.failed, b.classList.contains('is-failed'), getComputedStyle(document.querySelector('#dropProbeLine')).display]; }}""")
    check("...and a tap tries again: with the connection back, the drawing plays and the line returns",
          _r[0] == "playing" and _r[1] and not _r[2] and not _r[3] and _r[4] != "none", f"{_r}")
    _kb.close()


print("\nIN-POST — a poster's corner is the card's own corner, round at every shape")
# fitPoster() clips the share card down to the drawing with the card's rounded
# plate. Its radius was worked out as a share of the DRAWING, and CSS resolves
# inset()'s radius against the IMAGE, which is the whole card: the corner came
# out stretched by the card's width over the drawing's. A tall drawing's was
# 27.7 x 8.1 px on a phone instead of 6.3 round, a long curve with the box's
# ground showing in it (found mocking the Gallery without its bars). Read from
# the computed clip and the image's own box, at every canvas shape, in a box
# with no line (a Gallery tile) and in one with it (a post, shaped to its
# drawing). The card's own corner is PLATE_R less the hairline, card pixels.
_CORNER_CARD = 16
_SHAPES = [(816, 612), (944, 531), (707, 707), (531, 944)]
with sync_playwright() as _rp:
    _rb = _rp.chromium.launch()
    _rc = json.loads((ROOT / "skribl" / "static" / "help" / "demos" / "cat.json").read_text())
    _rc["title"] = "Corner probe"
    _rid = json.loads(urllib.request.urlopen(urllib.request.Request(
        BASE + "/api/skribls", data=json.dumps(_rc).encode(),
        headers={"Content-Type": "application/json"})).read())["id"]
    _rpg = _rb.new_page(viewport={"width": 402, "height": 874}, device_scale_factor=2)
    browsing.goto(_rpg, BASE, "/feed")
    _rpg.evaluate("""([id, shapes]) => {
        const tpl = document.getElementById('skriblPostTpl').innerHTML;
        shapes.forEach(([w, h], k) => [false, true].forEach(line => {
          const host = document.createElement('article');
          host.style.cssText = 'display:block; width: 360px; margin: 16px auto';
          host.innerHTML = tpl.split('__ID__').join(id);
          const box = host.querySelector('.skribl-inline');
          box.id = 'corner' + k + (line ? 'post' : 'tile');
          box.setAttribute('data-skribl-w', w); box.setAttribute('data-skribl-h', h);
          if (!line) host.querySelector('.skribl-inline-line').remove();
          document.body.prepend(host);
        }));
        SkriblInline.mount(document); }""", [_rid, _SHAPES])
    _rpg.wait_for_function("() => [...document.querySelectorAll('[id^=corner] .skribl-inline-poster')]"
                           ".every(i => i.complete && i.naturalWidth > 0)", timeout=10000)
    _round = _rpg.evaluate("""(card) => [...document.querySelectorAll('[id^=corner]')].map(box => {
        const img = box.querySelector('.skribl-inline-poster'), r = img.getBoundingClientRect();
        const m = /round\\s+([\\d.]+)%(?:\\s*\\/\\s*([\\d.]+)%)?/.exec(getComputedStyle(img).clipPath);
        if (!m) return [box.id, null, null, null];
        const rx = parseFloat(m[1]) / 100 * r.width, ry = parseFloat(m[2] || m[1]) / 100 * r.height;
        return [box.id + ' ' + box.dataset.skriblW + 'x' + box.dataset.skriblH, +rx.toFixed(2), +ry.toFixed(2),
                +(card * r.width / 1200).toFixed(2)]; })""", _CORNER_CARD)
    _bent = [x for x in _round if x[1] is None or abs(x[1] - x[2]) > 0.1 or abs(x[1] - x[3]) > 0.1]
    check("a poster's corner is the card's own corner at every canvas shape: round, and the card's "
          "size wherever the box puts it, in a Gallery tile and in a post",
          len(_round) == 8 and not _bent,
          "; ".join(f"{n}: {rx} x {ry} px, the card's is {want}" for n, rx, ry, want in (_bent or _round)[:4]))
    _rb.close()


print("\nIN-POST — a page can put a box in its drawing's shape and back, and the picture follows")
# me.shape(on), for a page whose layout changes under its boxes: the Gallery
# shapes its cards one to a row and keeps them 16:9 two to a row (the owner's
# pick C). The box takes the drawing's shape or goes back to 16:9, and the
# picture before Play is framed again for the box it is in, because
# fitPoster's percentages are shares of the box: framed for the box it left,
# it lands tens of pixels from where the drawing will be. Driven on line-less
# boxes (a Gallery card's kind) cloned from the feed's own template, one that
# knows its drawing's size and one that does not. "Off" is the furthest edge of
# the picture's clip from the drawing contained in the box; up to about 2.6 px
# is the card's plate hairline, scaled up.
_SHAPE_READ = r"""(id) => {
  const box = document.getElementById(id), p = box && box._skriblInline;
  if (!p) return null;
  const r = box.getBoundingClientRect(), cs = getComputedStyle(box), b = parseFloat(cs.borderTopWidth) || 0;
  const inn = { x: r.left + b, y: r.top + b, w: r.width - 2 * b, h: r.height - 2 * b };
  const pw = +box.dataset.skriblW || 0, ph = +box.dataset.skriblH || 0;
  let off = null;
  if (pw && ph) {
    const k = Math.min(inn.w / pw, inn.h / ph), w = pw * k, h = ph * k;
    const want = { x: inn.x + (inn.w - w) / 2, y: inn.y + (inn.h - h) / 2, w: w, h: h };
    const img = box.querySelector('.skribl-inline-poster'), ir = img.getBoundingClientRect();
    const m = /inset\(([^)]*?)(?:\s+round[^)]*)?\)/.exec(getComputedStyle(img).clipPath || '');
    if (m) {
      const v = m[1].trim().split(/\s+/).map(x => parseFloat(x) / 100);
      const tp = v[0], rp = v.length > 1 ? v[1] : v[0], bp = v.length > 2 ? v[2] : v[0], lp = v.length > 3 ? v[3] : rp;
      const sx = ir.left + lp * ir.width, sy = ir.top + tp * ir.height;
      const sw = ir.width * (1 - lp - rp), sh = ir.height * (1 - tp - bp);
      off = +Math.max(Math.abs(sx - want.x), Math.abs(sy - want.y),
                      Math.abs(sx + sw - want.x - want.w), Math.abs(sy + sh - want.y - want.h)).toFixed(2);
    }
  }
  return { shaped: box.classList.contains('is-shaped'), ar: +(r.width / r.height).toFixed(4),
           size: [+r.width.toFixed(1), +r.height.toFixed(1)], off: off, can: typeof p.shape === 'function' };
}"""
with sync_playwright() as _sp2:
    _sb = _sp2.chromium.launch()
    _sc = json.loads((ROOT / "skribl" / "static" / "help" / "demos" / "cat.json").read_text())
    _sc["title"] = "Shape probe"
    _sid = json.loads(urllib.request.urlopen(urllib.request.Request(
        BASE + "/api/skribls", data=json.dumps(_sc).encode(),
        headers={"Content-Type": "application/json"})).read())["id"]
    _spg = _sb.new_page(viewport={"width": 402, "height": 874}, device_scale_factor=2)
    browsing.goto(_spg, BASE, "/feed")
    _spg.evaluate("""(id) => {
        const tpl = document.getElementById('skriblPostTpl').innerHTML;
        [['shapeTall', 531, 944], ['shapeUnsaid', 0, 0]].forEach(([name, w, h]) => {
          const host = document.createElement('article');
          host.style.cssText = 'display:block; width: 360px; margin: 16px auto';
          host.innerHTML = tpl.split('__ID__').join(id);
          const box = host.querySelector('.skribl-inline');
          box.id = name;
          if (w) { box.setAttribute('data-skribl-w', w); box.setAttribute('data-skribl-h', h); }
          host.querySelector('.skribl-inline-line').remove();
          document.body.prepend(host);
        });
        SkriblInline.mount(document); }""", _sid)
    _spg.wait_for_function("() => [...document.querySelectorAll('[id^=shape] .skribl-inline-poster')]"
                           ".every(i => i.complete && i.naturalWidth > 0)", timeout=10000)
    _SHAPE = "([id, on]) => { const p = document.getElementById(id)._skriblInline; if (p.shape) p.shape(on); }"
    _rest = _spg.evaluate(_SHAPE_READ, "shapeTall")
    check("a box with no line rests 16:9, its picture framed for 16:9",
          bool(_rest) and not _rest["shaped"] and abs(_rest["ar"] / (16 / 9) - 1) < 0.01
          and _rest["off"] is not None and _rest["off"] <= 3, str(_rest))
    _spg.evaluate(_SHAPE, ["shapeTall", True])
    _on = _spg.evaluate(_SHAPE_READ, "shapeTall")
    check("shape(true) gives it the drawing's shape and frames the picture again for that box",
          bool(_on) and _on["can"] and _on["shaped"] and abs(_on["ar"] / (531 / 944) - 1) < 0.01
          and _on["off"] is not None and _on["off"] <= 3, str(_on))
    _spg.evaluate(_SHAPE, ["shapeTall", False])
    _off = _spg.evaluate(_SHAPE_READ, "shapeTall")
    check("...and shape(false) puts it back to 16:9, the picture framed for 16:9 again",
          bool(_off) and _off["can"] and not _off["shaped"] and abs(_off["ar"] / (16 / 9) - 1) < 0.01
          and _off["off"] is not None and _off["off"] <= 3, str(_off))
    _spg.evaluate(_SHAPE, ["shapeUnsaid", True])
    _un = _spg.evaluate(_SHAPE_READ, "shapeUnsaid")
    check("a box that doesn't know its drawing's size stays 16:9 when asked to take its shape",
          bool(_un) and _un["can"] and not _un["shaped"] and abs(_un["ar"] / (16 / 9) - 1) < 0.01, str(_un))
    _sb.close()


print("\nIN-POST — a post box's preview takes its drawing's shape, kept short, on the words' edge (the owner's B)")
# The drawing in a host's post box before it is posted (`is-preview`,
# inlineplayer.js). It was the 16:9 box, so a 4:3 drawing sat between bars
# and a tall one was a strip. It takes the drawing's shape from the payload
# each time one is attached or changed, but stops at min(45vh, 360px) tall,
# where a post's rule (70vh) would push a tall drawing's Post off a phone,
# and it starts where Edit drawing under it starts rather than centred.
# Driven on /feed's own composer through attach() and adopt(), the two calls
# a host makes. "Bars" is the widest gap between the box and its canvas: the
# 1px border and rounding when the shapes agree.
_PV_READ = r"""() => {
  const b = document.getElementById('composerSkribl'), c = b.querySelector('.skribl-inline-canvas');
  const R = e => e.getBoundingClientRect(), br = R(b), cr = R(c);
  return { shaped: b.classList.contains('is-shaped'), w: +br.width.toFixed(1), h: +br.height.toFixed(1),
           ar: +(br.width / br.height).toFixed(4),
           bars: +Math.max(cr.left - br.left, br.right - cr.right, cr.top - br.top, br.bottom - cr.bottom).toFixed(1),
           left: +(br.left - R(document.getElementById('editSkriblBtn')).left).toFixed(1),
           cap: +Math.min(innerHeight * 0.45, 360).toFixed(1),
           post: Math.round(R(document.getElementById('postBtn')).bottom), vh: innerHeight }; }"""
_PV_PUT = r"""(p) => { document.getElementById('composerAttach').hidden = false;
  const box = document.getElementById('composerSkribl');
  if (!window.__pv) window.__pv = SkriblInline.attach(box, p); else window.__pv.adopt(p); }"""
_pv_cat = json.loads((ROOT / "skribl" / "static" / "help" / "demos" / "cat.json").read_text())


def _pv_sized(w, h):
    p = json.loads(json.dumps(_pv_cat))
    p["canvasSize"] = {"cssWidth": w, "cssHeight": h, "dpr": 1}
    return p


def _pv_open(sp, **ctx):
    pg = sp.chromium.launch().new_page(**ctx)
    browsing.goto(pg, BASE, "/feed")
    return pg


with sync_playwright() as _pvp:
    _pv = _pv_open(_pvp, viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    _pv.evaluate(_PV_PUT, _pv_cat)
    _pv.wait_for_timeout(250)
    _p43 = _pv.evaluate(_PV_READ)
    check("a 4:3 drawing in the post box shows in its own shape, no bars beside it (phone)",
          _p43["shaped"] and abs(_p43["ar"] / (4 / 3) - 1) < 0.01 and _p43["bars"] <= 2.5, json.dumps(_p43))
    _pv.evaluate(_PV_PUT, _pv_sized(531, 944))
    _pv.wait_for_timeout(250)
    _ptall = _pv.evaluate(_PV_READ)
    check("a tall drawing keeps its shape and stops at min(45vh, 360px) tall (phone)",
          _ptall["shaped"] and abs(_ptall["ar"] / (531 / 944) - 1) < 0.01 and _ptall["bars"] <= 2.5
          and _ptall["h"] <= _ptall["cap"] + 0.5, json.dumps(_ptall))
    check("...and starts where Edit drawing under it starts, not centred",
          abs(_ptall["left"]) <= 0.5, json.dumps(_ptall))
    _pv.evaluate(_PV_PUT, _pv_sized(944, 531))
    _pv.wait_for_timeout(250)
    _pwide = _pv.evaluate(_PV_READ)
    check("a changed drawing's preview takes the new drawing's shape (tall, then wide)",
          _pwide["shaped"] and abs(_pwide["ar"] / (944 / 531) - 1) < 0.01 and _pwide["bars"] <= 2.5,
          json.dumps(_pwide))
    _pv.context.browser.close()

    # POST STAYS ON THE SCREEN. On /feed Post sits just under the preview, so
    # at 874px tall even a post's 70vh box leaves it showing; with the
    # browser's bars taking 174px of the owner's phone it does not, and the
    # owner's reason for B is exactly that case.
    _pv = _pv_open(_pvp, viewport={"width": 402, "height": 700}, is_mobile=True, has_touch=True)
    _pv.evaluate(_PV_PUT, _pv_sized(531, 944))
    _pv.wait_for_timeout(250)
    _pbar = _pv.evaluate(_PV_READ)
    check("with a tall drawing attached, Post stays on the screen of a phone whose browser bars show",
          _pbar["shaped"] and _pbar["post"] <= _pbar["vh"], json.dumps(_pbar))
    _pv.context.browser.close()

    _pv = _pv_open(_pvp, viewport={"width": 1280, "height": 860})
    _pv.evaluate(_PV_PUT, _pv_cat)
    _pv.wait_for_timeout(250)
    _pdesk = _pv.evaluate(_PV_READ)
    check("on a desk, a 4:3 drawing in a post box wider than it stops at 360px tall too",
          _pdesk["shaped"] and abs(_pdesk["ar"] / (4 / 3) - 1) < 0.01 and _pdesk["h"] <= _pdesk["cap"] + 0.5
          and abs(_pdesk["left"]) <= 0.5, json.dumps(_pdesk))

    # A DRAWING THAT NEEDS A PART OF THIS PLAYER WHICH HAS NOT COME YET (a watercolor here; a grained paper, a Bloob in front), and a host that
    # asks for Play as it hands it over, as a composer does. Until Jan 1 the box said "This Skribl is not wired up.", and never played it.
    _pw = json.loads(json.dumps(_pv_cat))
    for _s in _pw["frames"][0]["strokes"]:
        if _s.get("start"):
            _s["pen"] = "water"
    _held = {"on": True, "asked": []}

    def _hold(r):
        if _held["on"]:
            _held["asked"].append(r)
        else:
            r.continue_()

    def _let():
        _held["on"] = False
        while _held["asked"]:
            _held["asked"].pop().continue_()
    _pv.context.route("**/lib/watercolor.js*", _hold)
    _PV_IS = """() => { const b = document.getElementById('composerSkribl'), s = __pv.state(); return { says: b.innerText.trim().slice(0, 50), failed: b.classList.contains('is-failed'), state: s.state, ms: s.totalMs, shape: [+b.style.getPropertyValue('--skribl-ar') || b.clientWidth / b.clientHeight].map((v) => +v.toFixed(2))[0] }; }"""
    browsing.goto(_pv, BASE, "/feed")
    _pv.evaluate("(p) => { document.getElementById('composerAttach').hidden = false; window.__pv = SkriblInline.attach(document.getElementById('composerSkribl'), p); __pv.play(); }", _pw)
    _pv.wait_for_timeout(300)
    _w0 = _pv.evaluate(_PV_IS)
    _w_asked = len(_held["asked"])
    _let()
    try:
        _pv.wait_for_function("() => __pv.state().state === 'playing'", timeout=5000)
    except Exception:  # noqa: BLE001 -- what it is instead is said below
        pass
    _w1 = _pv.evaluate(_PV_IS)
    check("a drawing handed over before a part it needs has come (a watercolor's): Play asked for at once waits for it, and nothing says it cannot be played",
          _w_asked == 1 and not _w0["failed"] and "wired" not in _w0["says"] and _w0["state"] == "idle" and _w1["state"] == "playing" and not _w1["failed"] and _w1["ms"] > 0, json.dumps([_w_asked, _w0, _w1]))
    _held["on"] = True
    browsing.goto(_pv, BASE, "/feed")
    _pn = _pv_sized(944, 531)
    _pv.evaluate("([p, n]) => { document.getElementById('composerAttach').hidden = false; window.__pv = SkriblInline.attach(document.getElementById('composerSkribl'), p); __pv.play(); __pv.adopt(n); __pv.play(); }", [_pw, _pn])
    _pv.wait_for_timeout(200)
    _n0 = _pv.evaluate(_PV_IS)
    _let()
    _pv.wait_for_timeout(700)
    _n1 = _pv.evaluate(_PV_IS)
    check("...and another handed over meanwhile is the one that plays, whenever the first one's part comes", _n0["state"] == _n1["state"] == "playing" and not _n1["failed"] and abs(_n0["shape"] - 944 / 531) < .03 and abs(_n1["shape"] - 944 / 531) < .03,
          json.dumps([_n0, _n1]))
    _pv.context.browser.close()

# THE SURFACES LAID OUT AROUND A 16:9 BOX KEEP IT (shaped=false): the
# Library's stage, the Post sheet's card, the hello and the help cards, on
# both editors. Read from the class each page renders, keyed by (route, box),
# and the composer's box shown to carry it, so the read can tell them apart.
# HOW IT WORKS' PAGES, the help cards in them, are a file of their own since Dec
# 26 (skribl/helppages.py): read where the editor's page says they are.
_pv_boxes = {}
_pv_pages = [(_r, urllib.request.urlopen(BASE + _r, timeout=20).read().decode("utf-8")) for _r in ("/feed", "/skribl-pad", "/flip", "/library")]
_pv_pages += [(_r + " help", urllib.request.urlopen(BASE + _at.group(1), timeout=20).read().decode("utf-8"))
              for _r, _html in _pv_pages for _at in [re.search(r'helppages: "([^"]+)"', _html)] if _at]
for _route, _html in _pv_pages:
    for _n, _m in enumerate(re.finditer(r"<div\b([^>]*)>", _html)):
        _cls = re.search(r'\bclass="([^"]*)"', _m.group(1))
        if not _cls or "skribl-inline" not in _cls.group(1).split():
            continue
        _id = re.search(r'\bid="([^"]*)"', _m.group(1))
        _pv_boxes[(_route, _id.group(1) if _id else f"#{_n}")] = set(_cls.group(1).split())
check("the post box's own preview carries is-preview (/feed's composer)",
      "is-preview" in _pv_boxes.get(("/feed", "composerSkribl"), set()), str(_pv_boxes.get(("/feed", "composerSkribl"))))
_pv_stages = {k: v for k, v in _pv_boxes.items() if k[0] != "/feed"}
_pv_named = {("/skribl-pad", "postCardPlayer"), ("/skribl-pad", "skriblHelloBox"), ("/flip", "postCardPlayer"),
             ("/flip", "skriblHelloBox"), ("/library", "stageBox")}
check("the Library's stage, the Post sheet's card, the hello and the help cards keep the 16:9 box",
      _pv_named <= set(_pv_stages) and {"/skribl-pad help", "/flip help"} <= {k[0] for k in _pv_stages}
      and not [k for k, v in _pv_stages.items() if "is-preview" in v],
      f"{len(_pv_stages)} boxes read; carrying is-preview: "
      f"{sorted(k for k, v in _pv_stages.items() if 'is-preview' in v)}; "
      f"missing: {sorted(_pv_named - set(_pv_stages))}")


print("\nIN-POST — the sharp one: a box told `sharp` rests on the drawing alone, whole, as the box itself")
# The owner, Dec 13, of a drawing at rest in the feed: "The resolution on the
# feed images is poor compared to what they actually look like. Can that be
# fixed?" The card gives a square drawing 492 pixels, a phone shows it about
# 940. A drawing posted since has its sharp picture (skribl/pictures.py), the
# drawing alone up to 1600 pixels; describe_posts says `sharp`, and the macro
# (sharp=...) rests the box on /s/<id>/poster?w=l with `is-whole`, in a box of
# the drawing's shape alone and never over a host's own poster. Read here:
# what the macro writes, in-process; then in a browser, a box as it writes it
# lands its picture on the box itself (no card crop, no clip), shows the
# picture's four corners and none of the card's colours, and the player reads
# the drawing's foot off it (the play pill's glass, the card's fade).
_TS = ("{% from 'skribl/_skribl_inline_player.html' import skribl_inline %}"
       "{{ skribl_inline('abc123', canvas_w=w, canvas_h=h, sharp=s, poster=p, line=l) }}")
with _app.test_request_context():
    _s_on = _rts(_TS, w=800, h=600, s=True, p=None, l=True)
    _s_cases = {"no size": _rts(_TS, w=None, h=None, s=True, p=None, l=True),
                "a host's poster": _rts(_TS, w=800, h=600, s=True, p="/own.png", l=True),
                "no line (16:9)": _rts(_TS, w=800, h=600, s=True, p=None, l=False),
                "not told": _rts(_TS, w=800, h=600, s=False, p=None, l=True)}
_img = lambda html: (re.search(r'<img class="skribl-inline-poster[^>]*>', html) or re.search("$", "")).group(0)
check("told `sharp` in a box of the drawing's shape, the macro rests it on the sharp one whole:"
      " /s/<id>/poster?w=l with is-whole",
      'class="skribl-inline-poster is-whole"' in _img(_s_on) and "/s/abc123/poster?w=l" in _img(_s_on), _img(_s_on))
check("...and nowhere else: a box with no size, one over a host's own poster, a 16:9 box with no line, and one"
      " not told rest on the card as before",
      all("is-whole" not in _img(v) and "w=l" not in _img(v) for v in _s_cases.values())
      and "/own.png" in _img(_s_cases["a host's poster"]),
      "; ".join(f"{k}: {_img(v)[:110]}" for k, v in _s_cases.items()))

try:
    from PIL import Image as _SImg, ImageDraw as _SDraw
except Exception:
    _SImg = None
_S_GROUND, _S_FOOT, _S_MARK = (255, 140, 0), (0, 170, 170), (0, 0, 255)
_C_GROUND, _C_STRIP = (255, 0, 255), (0, 255, 255)


def _s_png(size, fn):
    im = _SImg.new("RGB", size, (0, 0, 0))
    fn(_SDraw.Draw(im), *size)
    buf = io.BytesIO()
    im.save(buf, "PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _s_sharp(d, w, h):
    # The drawing alone: its ground, its foot (the bottom eighth) another
    # colour, a mark in each corner.
    d.rectangle([0, 0, w, h], fill=_S_GROUND)
    d.rectangle([0, int(h * 0.88), w, h], fill=_S_FOOT)
    for x, y in ((0, 0), (w - 120, 0), (0, h - 120), (w - 120, h - 120)):
        d.rectangle([x, y, x + 119, y + 119], fill=_S_MARK)


def _s_card(d, w, h):
    d.rectangle([0, 0, w, h], fill=_C_GROUND)
    d.rectangle([0, 546, w, h], fill=_C_STRIP)
    d.rectangle([272, 27, 927, 518], fill=_S_GROUND)     # an 800x600 drawing's plate on the card


if _spw and _SImg is not None:
    import base64, io                                          # noqa: E401,E402
    _sb_body = dict(json.loads((ROOT / "skribl" / "static" / "help" / "demos" / "cat.json").read_text()),
                    title="Sharp probe", canvasSize={"cssWidth": 800, "cssHeight": 600},
                    thumbnail=_s_png((1200, 630), _s_card), thumbnailLarge=_s_png((1600, 1200), _s_sharp))
    _sb_id = json.loads(urllib.request.urlopen(urllib.request.Request(
        BASE + "/api/skribls", data=json.dumps(_sb_body).encode(),
        headers={"Content-Type": "application/json"})).read())["id"]
    with _spw() as _sp3:
        _s3 = _sp3.chromium.launch()
        _s3pg = _s3.new_page(viewport={"width": 402, "height": 874}, device_scale_factor=2)
        browsing.goto(_s3pg, BASE, "/feed")
        _s3pg.evaluate("""(id) => {
            const tpl = document.getElementById('skriblPostTpl').innerHTML;
            const host = document.createElement('article');
            host.style.cssText = 'display:block; width: 360px; margin: 16px auto';
            host.innerHTML = tpl.split('__ID__').join(id);
            const box = host.querySelector('.skribl-inline'), img = box.querySelector('.skribl-inline-poster');
            box.id = 'sharpProbe'; box.setAttribute('data-skribl-w', 800); box.setAttribute('data-skribl-h', 600);
            img.classList.add('is-whole'); img.src = img.getAttribute('src') + '?w=l';
            document.body.prepend(host);
            SkriblInline.mount(document); }""", _sb_id)
        _s3pg.wait_for_function("() => { const i = document.querySelector('#sharpProbe .skribl-inline-poster');"
                                " return i && i.complete && i.naturalWidth > 0; }", timeout=10000)
        _s3pg.wait_for_timeout(300)
        _s_geo = _s3pg.evaluate("""() => {
            const box = document.getElementById('sharpProbe'), img = box.querySelector('.skribl-inline-poster');
            const b = box.getBoundingClientRect(), r = img.getBoundingClientRect(), cs = getComputedStyle(box);
            const bw = parseFloat(cs.borderTopWidth) || 0, p = box._skriblInline;
            const foot = p && p.read ? p.read(0.01, 0.9, 0.98, 0.08, 8, 2) : null;
            let fr = 0, fg = 0, fb = 0;
            if (foot) { for (let i = 0; i < foot.length; i += 4) { fr += foot[i]; fg += foot[i + 1]; fb += foot[i + 2]; } }
            const n = foot ? foot.length / 4 : 1;
            return { off: +Math.max(Math.abs(r.left - b.left - bw), Math.abs(r.top - b.top - bw),
                                    Math.abs(r.right - b.right + bw), Math.abs(r.bottom - b.bottom + bw)).toFixed(2),
                     clip: getComputedStyle(img).clipPath, natural: [img.naturalWidth, img.naturalHeight],
                     shown: [+(b.width * devicePixelRatio).toFixed(0), +(b.height * devicePixelRatio).toFixed(0)],
                     foot: foot ? [Math.round(fr / n), Math.round(fg / n), Math.round(fb / n)] : null }; }""")
        _s_png_box = _s3pg.locator("#sharpProbe").screenshot()
        _s3.close()
    _sim = _SImg.open(io.BytesIO(_s_png_box)).convert("RGB")
    _SW, _SH = _sim.size
    _near = lambda c, t: abs(c[0] - t[0]) + abs(c[1] - t[1]) + abs(c[2] - t[2]) < 90
    _marks, _cardpx = [0, 0, 0, 0], 0
    for _n, _c in enumerate(_sim.getdata()):
        _y, _x = divmod(_n, _SW)
        if _near(_c, _S_MARK):
            _marks[(2 if _y >= _SH / 2 else 0) + (1 if _x >= _SW / 2 else 0)] += 1
        elif _near(_c, _C_GROUND) or _near(_c, _C_STRIP):
            _cardpx += 1
    check("a box resting on its sharp one lands the picture on the box itself: no card crop, no clip, the box's own"
          " edge (within half a pixel)",
          _s_geo["off"] <= 0.5 and _s_geo["clip"] in ("none", ""), f"{_s_geo}")
    check("...painted, it is the drawing whole: a mark in each of its four corners, and none of the card's ground or"
          " strip anywhere in the box",
          min(_marks) >= 200 and _cardpx == 0, f"marks by corner {_marks}; card pixels {_cardpx}")
    check("...it has at least as many pixels as the box shows on a 2x phone (the card gave the drawing 656 x 492)",
          _s_geo["natural"][0] >= _s_geo["shown"][0] and _s_geo["natural"][1] >= _s_geo["shown"][1],
          f"picture {_s_geo['natural']}, shown {_s_geo['shown']}")
    check("...and the player reads the drawing's foot off it (the play pill's glass, the card's fade): its foot's"
          " colour, not its ground's",
          _s_geo["foot"] is not None and _near(_s_geo["foot"], _S_FOOT), f"read {_s_geo['foot']}, the foot {_S_FOOT}")
else:
    check("(the sharp one's browser rows ran: Playwright and Pillow are here)", False,
          "Playwright or Pillow is missing (harness/requirements.txt)")


passed = sum(1 for ok, _ in results if ok)
bad = [name for ok, name in results if not ok]
print("\n" + "=" * 62)
print(f"{passed}/{len(results)} passed" + ("" if not bad else "\nFAILURES:\n  - " + "\n  - ".join(bad)))
sys.exit(1 if bad else 0)
