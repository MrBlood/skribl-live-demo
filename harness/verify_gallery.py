"""The public gallery is opt-in, and /gallery shows exactly what was opted in.

THE CHOICE IS ONE CHECKBOX, and the suite drives it rather than the API.
`POST /api/skribls` has defaulted to `unlisted` since the listing was written;
the two editors never sent a visibility at all until v304, when each post sheet
grew "Show in the public gallery". The claim is three-sided and each side is a
pin here:

  1. UNTICKED, THE KEY IS OMITTED. Not sent as "unlisted" — left out, so the
     server's default is the one statement of what an unmarked post is. Read
     from the request body the browser actually sent, on both surfaces.
  2. TICKED, THE KEY IS "public", and the post is in GET /api/skribls.
  3. IN COMPOSE MODE THERE IS NO BOX unless the host asks the author. The
     host's composer decides; a control here would be a second answer. The
     MECHANISM is the element's absence, never a search for the words
     (WORKING-AGREEMENTS.md: match the mechanism). A host with its own feed
     asks with ?gallery=1 (the owner's pick A, FUTURE 6ah): then the box is
     there, off, a gallery caption glides open under it once it is ticked,
     and the payload handed back carries "public" and the caption only with
     the tick.

THE PAGE IS THE HOST'S RECIPE WITHOUT A COMPOSER (feed.js): clone the in-post
macro per item, mount, page by the listing's own cursor. So the page's pins
are about what a host would get wrong: the poster URL with the placeholder
still in it, a Load more that re-sends page one, a retry that doubles rows,
an empty state that does not say what puts something there.

Fixtures are UNIQUE PER RUN (a token in every title), because run_harness.sh
gives every suite one server and one database, and the gallery lists what
every other suite posted publicly too.
"""
import gzip
import json
import pathlib
import os
import re
import sys
import time
import urllib.request
from assertions import make_check
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))          # the theme section reads skribl.core.THEME_GROUND

try:
    from playwright.sync_api import sync_playwright, TimeoutError as PWTimeout
except Exception as exc:                                   # pragma: no cover
    print(f"SUITE-SKIPPED: playwright unavailable ({exc})")
    print("No assertions were executed. This is NOT evidence the gallery works.")
    raise SystemExit(77)

results = []
check = make_check(results)
TAG = "gal" + os.urandom(4).hex()


def _until(pg, fn, cond, timeout=7000, arg=None):
    """Sample `fn` (a JS function source) the first frame `cond` holds for its
    value `v`, or once more at the deadline so the check can report what was
    there. For STATES that a fixed wait used to stand in for: a timer's recede,
    a lazy fetch finishing. The deadline is generous on purpose -- the defects
    these rows pin are permanent (a bar that never recedes), not late."""
    src = (f"(arg) => {{ const v = ({fn})(arg); return ({cond}) ? v : null; }}")
    try:
        return pg.wait_for_function(src, arg=arg, timeout=timeout).json_value()
    except PWTimeout:
        return pg.evaluate(fn, arg) if arg is not None else pg.evaluate(fn)


def api(path):
    with urllib.request.urlopen(BASE + path, timeout=20) as r:
        return json.loads(r.read().decode())


def listed_ids(limit=100):
    """Every id the public listing returns, following the cursor to the end."""
    out, cursor = [], None
    for _ in range(50):
        body = api(f"/api/skribls?limit={limit}" + (f"&cursor={cursor}" if cursor else ""))
        out += [i["id"] for i in body.get("items", [])]
        cursor = body.get("next_cursor")
        if not cursor:
            break
    return out


def post_public_api(title):
    """A hand-built public post, for the paging fixtures only — the CHOICE is
    driven through the sheets below, never through this."""
    pts = [{"x": 120 + i * 40, "y": 140 + (i % 3) * 30, "color": "#ff48b0",
            "size": 12, "t": i * 120} for i in range(12)]
    body = {"title": title, "version": 2, "schemaVersion": 2, "visibility": "public",
            "playbackMode": "replay", "frames": [{"strokes": pts, "strokeGroups": [len(pts)]}],
            "canvasSize": {"cssWidth": 816, "cssHeight": 612}}
    req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())["id"]


def two_pen_post(title, thin=10, thick=26, seconds=14):
    """One public replay drawn with two pens, so the nib's law can be read off
    a single card.

    THE SIZES ARE CHOSEN SO NEITHER CLAMPS. The bead has a floor -- a hairline
    on an 84px thumb renders under two pixels and a two-pixel dot is dirt on
    the screen -- and a fixture that trips it measures the floor rather than
    the rule. At the width this suite's cards come out, 10 and 26 render about
    4.4px and 11.5px, which is clear of it at both ends.
    """
    n, half = 240, 120
    pts = [{"x": 60 + i * 5.5, "y": 200, "color": "#ff48b0", "size": thin,
            "t": i * (seconds * 1000 / n)} for i in range(half)]
    pts += [{"x": 60 + i * 5.5, "y": 430, "color": "#5ac8ff", "size": thick,
             "t": (half + i) * (seconds * 1000 / n)} for i in range(half)]
    body = {"title": title, "version": 2, "schemaVersion": 2, "visibility": "public",
            "playbackMode": "replay",
            "frames": [{"strokes": pts, "strokeGroups": [half, half]}],
            "canvasSize": {"cssWidth": 816, "cssHeight": 612}}
    req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())["id"]


def slow_pad_post(title, seconds=6):
    """A public replay long enough to watch the pen move.

    The paging fixture above is twelve points over 1.3 s, which on a fast
    machine is done before a screenshot; the nib is only drawn WHILE a replay
    is running (`setNib(null)` the moment it finishes), so a short drawing
    gives a probe nothing to measure. This one is a diagonal across the whole
    canvas, so every axis of the mapping is exercised rather than a band in
    the middle.
    """
    n = 160
    pts = [{"x": 20 + i * (776 / (n - 1)), "y": 20 + i * (572 / (n - 1)),
            "color": "#ffffff", "size": 10, "t": i * (seconds * 1000 / (n - 1))}
           for i in range(n)]
    body = {"title": title, "version": 2, "schemaVersion": 2, "visibility": "public",
            "playbackMode": "replay",
            "frames": [{"strokes": pts, "strokeGroups": [len(pts)]}],
            "canvasSize": {"cssWidth": 816, "cssHeight": 612}}
    req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())["id"]


def draw(pg, sel):
    box = pg.locator(sel).bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx - 100, cy)
    pg.mouse.down()
    for i in range(30):
        pg.mouse.move(cx - 100 + i * 7, cy + (i % 5) * 6)
        pg.wait_for_timeout(15)
    pg.mouse.up()
    pg.wait_for_timeout(400)


def capture_post(pg):
    """The next POST /api/skribls this page makes: (request body, response json)."""
    seen = {}

    def on_req(r):
        if r.method == "POST" and re.search(r"/api/skribls$", r.url.split("?")[0]):
            # The Pad packs the body (skriblPackBody, gzip where the browser
            # can): read the bytes, not the text, and unpack them below.
            seen["body"] = r.post_data_buffer

    def on_res(r):
        if r.request.method == "POST" and re.search(r"/api/skribls$", r.url.split("?")[0]):
            try:
                seen["json"] = r.json()
            except Exception:
                seen["json"] = None
    pg.on("request", on_req)
    pg.on("response", on_res)
    return seen


def wait_post(pg, seen, ms=15000):
    for _ in range(ms // 100):
        if "json" in seen:
            break
        pg.wait_for_timeout(100)
    return seen


def body_json(seen):
    """The body as JSON, whether it went as JSON or through skriblPackBody."""
    raw = seen.get("body")
    if raw is None:
        return None
    if isinstance(raw, str):
        raw = raw.encode("utf-8", "replace")
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    try:
        return json.loads(raw.decode("utf-8"))
    except Exception:
        return None


def pad_post(b, title, tick):
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(pg, BASE, "/skribl-pad")
    pg.evaluate("() => localStorage.clear()")
    pg.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); }")
    draw(pg, "#canvas")
    pg.click("#recordBtn")
    pg.wait_for_timeout(400)
    pg.click("#postBtn")
    pg.wait_for_timeout(500)
    pg.fill("#postTitleInput", title)
    present = pg.evaluate("() => !!document.getElementById('postPublicInput')")
    if tick:
        pg.click(".post-check")
    checked = pg.evaluate("() => { const e = document.getElementById('postPublicInput'); return e ? e.checked : null; }")
    seen = capture_post(pg)
    pg.click("#postSubmitBtn")
    wait_post(pg, seen)
    pg.wait_for_timeout(300)
    pg.close()
    return present, checked, body_json(seen), (seen.get("json") or {})


def flip_post(b, title, tick):
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(pg, BASE, "/flip")
    pg.evaluate("() => localStorage.clear()")
    pg.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); }")
    draw(pg, "#pad")
    pg.click("#postBtn")
    pg.wait_for_timeout(500)
    pg.fill("#postTitleInput", title)
    present = pg.evaluate("() => !!document.getElementById('postPublicInput')")
    if tick:
        pg.click("#postSheet .post-check")
    checked = pg.evaluate("() => { const e = document.getElementById('postPublicInput'); return e ? e.checked : null; }")
    seen = capture_post(pg)
    pg.click("#postSubmitBtn")
    wait_post(pg, seen)
    pg.wait_for_timeout(300)
    pg.close()
    return present, checked, body_json(seen), (seen.get("json") or {})


with sync_playwright() as sp:
    b = sp.chromium.launch()

    # ------------------------------------------------------------ section 1
    print("\nGALLERY 1 — the Pad's sheet: the box at its default omits the key; ticked sends public")
    present, checked, body, res = pad_post(b, TAG + " pad plain", tick=False)
    pad_plain = res.get("id")
    check("Pad: the box is on the sheet and starts unticked", present and checked is False,
          f"present={present} checked={checked}")
    check("Pad, unticked: the body the browser sent carries NO visibility key",
          body is not None and "visibility" not in body,
          "no body captured" if body is None else f"keys: {sorted(body)[:12]}")
    check("Pad, unticked: the post was created", bool(pad_plain), str(res)[:120])
    if pad_plain:
        # UNLISTED, by its two halves: reachable by its link (a private post
        # 404s to an anonymous reader) and absent from the listing (section 3).
        try:
            st = urllib.request.urlopen(BASE + f"/api/skribls/{pad_plain}", timeout=20).status
        except Exception as exc:
            st = getattr(exc, "code", str(exc))
        check("Pad, unticked: the post is reachable by its link", st == 200, str(st))

    present, checked, body, res = pad_post(b, TAG + " pad public", tick=True)
    pad_public = res.get("id")
    check("Pad, ticked: the box reads checked", checked is True, str(checked))
    check("Pad, ticked: the body the browser sent says visibility 'public'",
          body is not None and body.get("visibility") == "public",
          "no body captured" if body is None else str(body.get("visibility")))
    check("Pad, ticked: the post was created", bool(pad_public), str(res)[:120])

    # ------------------------------------------------------------ section 2
    print("\nGALLERY 2 — Flip's sheet: the same row, the same rule")
    present, checked, body, res = flip_post(b, TAG + " flip plain", tick=False)
    flip_plain = res.get("id")
    check("Flip: the box is on the sheet and starts unticked", present and checked is False,
          f"present={present} checked={checked}")
    check("Flip, unticked: the body the browser sent carries NO visibility key",
          body is not None and "visibility" not in body,
          "no body captured" if body is None else f"keys: {sorted(body)[:12]}")
    check("Flip, unticked: the post was created", bool(flip_plain), str(res)[:120])

    present, checked, body, res = flip_post(b, TAG + " flip public", tick=True)
    flip_public = res.get("id")
    check("Flip, ticked: the body the browser sent says visibility 'public'",
          body is not None and body.get("visibility") == "public",
          "no body captured" if body is None else str(body.get("visibility")))
    check("Flip, ticked: the post was created", bool(flip_public), str(res)[:120])

    # ------------------------------------------------------------ section 3
    print("\nGALLERY 3 — the listing agrees with the sheets")
    ids = set(listed_ids())
    check("both ticked posts are in GET /api/skribls",
          bool(pad_public) and bool(flip_public) and {pad_public, flip_public} <= ids,
          f"pad={pad_public in ids} flip={flip_public in ids}")
    check("neither unticked post is",
          bool(pad_plain) and bool(flip_plain) and not ({pad_plain, flip_plain} & ids),
          f"pad={pad_plain in ids} flip={flip_plain in ids}")

    # ------------------------------------------------------------ section 4
    print("\nGALLERY 4 — compose mode: the host decides, unless it asks the author (?gallery=1)")
    # The sheet opened over a drawing, in a page whose hand-back is caught: the
    # editors call window.SkriblCompose.deliver(payload) when Add is pressed.
    LAID = "(id) => { const e = document.getElementById(id); return !!(e && e.getClientRects().length); }"
    CATCH = """() => { window.__got = []; const C = window.SkriblCompose, d = C.deliver;
        C.deliver = function (p) { window.__got.push(p); return d.apply(this, arguments); }; }"""

    def compose_sheet(route, flip, reduce=False):
        ctx = b.new_context(viewport={"width": 1280, "height": 900},
                            reduced_motion="reduce" if reduce else "no-preference")
        pg = ctx.new_page()
        browsing.goto(pg, BASE, route)
        pg.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); }")
        pg.evaluate(CATCH)
        draw(pg, "#pad" if flip else "#canvas")
        if not flip:
            pg.click("#recordBtn")
            pg.wait_for_timeout(400)
        pg.click("#postBtn")
        pg.wait_for_function("() => { const o = document.getElementById('postOverlay'); return o && !o.hidden; }",
                             timeout=5000)
        pg.wait_for_timeout(500)
        return ctx, pg

    def add(pg):
        """Press Add; the payload the editor handed back to the host."""
        n = pg.evaluate("() => window.__got.length")
        pg.click("#postSubmitBtn")
        try:
            pg.wait_for_function("(n) => window.__got.length > n", arg=n, timeout=15000)
        except PWTimeout:
            return None
        return pg.evaluate("() => { const p = window.__got[window.__got.length - 1];"
                           " return { visibility: p.visibility === undefined ? null : p.visibility,"
                           " has: 'visibility' in p, caption: p.caption }; }")

    # The tick pressed from the page, and the gallery caption's height read on
    # every frame after it (verify_glide's way), each with its time: a glide
    # climbs through heights and is whole only after its time has passed; a
    # snap is whole on the first frame. Judged by time, because a busy machine
    # draws fewer, longer frames of the same glide and its steps grow with them
    # (73px of 126 in one frame here, beside three other suites).
    UNFOLD = """() => new Promise(res => {
        const f = document.getElementById('postCaptionField'), hs = [];
        const t0 = document.timeline.currentTime;      // (the frame's own clock, not when this check's turn came)
        document.querySelector('#postSheet .post-check').click();
        (function tick(now) { const t = now - t0;
          hs.push([Math.round(t), f.hidden ? 0 : Math.round(f.getBoundingClientRect().height * 10) / 10]);
          if (t < 600) requestAnimationFrame(tick); else res(hs); })(t0);
      })"""

    def glide(hs):
        """(heights on the way, ms until whole, the largest step, whole height, how many heights a glide shows here). Three,
        where frames are of ordinary length; one, where this box drew a frame a tenth of a second long on the way (main red after
        #1555, "2 heights on the way" of a runner's four frames): a jump has none at any length."""
        full = max(h for _, h in hs) if hs else 0
        mid = [h for _, h in hs if 0 < h < full - 1]
        whole = next((t for t, h in hs if h >= full - 0.5), None)
        step = max((abs(b2[1] - a2[1]) for a2, b2 in zip(hs, hs[1:])), default=0)
        way = [b2[0] - a2[0] for a2, b2 in zip(hs, hs[1:]) if b2[1] > 0 and a2[1] < full - 0.5]
        return len(mid), whole, step, full, 3 if max(way, default=0) <= 40 else 1
    PAINTED = """() => { const t = document.getElementById('postCaptionInput'); if (!t || !t.getClientRects().length) return false;
        const r = t.getBoundingClientRect(), hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return hit === t; }"""

    for name, route, flip, other in (("Pad", "/skribl-pad", False, "flipBtn"), ("Flip", "/flip", True, "padBtn")):
        # Without the host's question: Skribl's own /feed composer, which
        # keeps the feed and sets visibility itself.
        ctx, pg = compose_sheet(route + "?compose=1", flip)
        has = pg.evaluate("""() => ({ box: !!document.getElementById('postPublicInput'),
                                     title: !!document.getElementById('postTitleInput'),
                                     mode: window.SKRIBL_MODE })""")
        check(f"{name}, compose: the sheet rendered (its title field is in the page)", has["title"], str(has))
        check(f"{name}, compose without the host's gallery=1: there is no gallery box in the document",
              not has["box"], str(has))
        laid = {k: pg.evaluate(LAID, k) for k in ("postTitleInput", "postCaptionInput", "postChoice-speed")}
        check(f"{name}, compose: no title or caption field is laid out (the host's post has the words)",
              not laid["postTitleInput"] and not laid["postCaptionInput"], str(laid))
        if not flip:
            check("Pad, compose: where a viewer starts shows (it hid with the fields until the gallery choice)",
                  laid["postChoice-speed"], str(laid))
        got = add(pg)
        check(f"{name}, compose without gallery=1: the payload carries no visibility and no caption",
              got is not None and not got["has"] and not got["caption"], str(got))
        ctx.close()

        # With it: the example host and skribls.net, which keep their own feed.
        ctx, pg = compose_sheet(route + "?compose=1&gallery=1", flip)
        box = pg.evaluate("() => { const e = document.getElementById('postPublicInput'); return e ? e.checked : null; }")
        check(f"{name}, compose with gallery=1: the box is there and starts unticked", box is False, str(box))
        if box is None:
            ctx.close()   # nothing below can be asked of a box that is not there
            continue
        check(f"{name}, gallery=1, unticked: the gallery caption is folded away",
              not pg.evaluate(LAID, "postCaptionInput"))
        href = pg.evaluate(f"() => {{ const a = document.getElementById('{other}'); return a ? a.getAttribute('href') : null; }}")
        check(f"{name}, gallery=1: the switch to the other editor keeps it (compose=1 and gallery=1)",
              bool(href) and "compose=1" in href and "gallery=1" in href, str(href))
        hs = pg.evaluate(UNFOLD)
        mid, whole, step, full, due = glide(hs)
        opened = full > 40 and pg.evaluate(PAINTED)
        check(f"{name}, ticked: the gallery caption opens, painted (the point at its middle is the box)",
              opened, f"heights {hs[-1:]}")
        if not opened:
            ctx.close()   # no box to type in, so nothing below can be asked
            continue
        check(f"{name}, it opens in a glide, not a jump: whole after {whole}ms, {mid} heights on the way"
              f" (the largest step {round(step)} of {round(full)}px)",
              mid >= due and whole is not None and whole >= 200, str(hs))
        pg.fill("#postCaptionInput", TAG + " words kept while folded")
        pg.click("#postSheet .post-check")
        pg.wait_for_timeout(500)
        check(f"{name}, unticked again: it folds away", not pg.evaluate(LAID, "postCaptionInput"))
        got = add(pg)
        check(f"{name}, gallery=1 unticked: the payload carries no visibility, and not the folded caption",
              got is not None and not got["has"] and not got["caption"], str(got))
        pg.click("#postBtn")
        pg.wait_for_function("() => { const o = document.getElementById('postOverlay'); return o && !o.hidden; }",
                             timeout=5000)
        pg.wait_for_timeout(400)
        pg.click("#postSheet .post-check")
        pg.wait_for_timeout(500)
        pg.fill("#postCaptionInput", TAG + " for the gallery")
        got = add(pg)
        check(f"{name}, gallery=1 ticked: the payload says 'public' and carries the gallery caption",
              got is not None and got["visibility"] == "public" and got["caption"] == TAG + " for the gallery",
              str(got))
        ctx.close()

    # Reduce Motion keeps things still: the caption is whole on the first frame.
    ctx, pg = compose_sheet("/skribl-pad?compose=1&gallery=1", False, reduce=True)
    hs = pg.evaluate(UNFOLD) if pg.evaluate("() => !!document.getElementById('postPublicInput')") else []
    check("Pad, Reduce Motion: ticked, the gallery caption is there at once, no glide",
          bool(hs) and hs[0][1] > 40 and max(h for _, h in hs) - hs[0][1] < 1, str(hs[:6]))
    ctx.close()

    # ------------------------------------------------------------ section 5
    print("\nGALLERY 5 — /gallery shows the listing on the in-post player, through the macro")
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/gallery")
    pg.wait_for_timeout(600)
    shown = pg.evaluate("() => [...document.querySelectorAll('#galleryList .tile')].map(t => t.getAttribute('data-id'))")
    check("no page errors", not errs, "; ".join(errs[:2]))
    check("both ticked posts are on the page", {pad_public, flip_public} <= set(shown),
          f"{len(shown)} tiles; pad={pad_public in shown} flip={flip_public in shown}")
    check("neither unticked post is", not ({pad_plain, flip_plain} & set(shown)),
          f"pad={pad_plain in shown} flip={flip_plain in shown}")
    macro = pg.evaluate("""() => {
        const boxes = [...document.querySelectorAll('#galleryList [data-skribl-inline]')];
        const posters = boxes.map(b => b.querySelector('.skribl-inline-poster'));
        return { boxes: boxes.length,
                 tiles: document.querySelectorAll('#galleryList .tile').length,
                 placeholder: posters.filter(p => p && /__ID__/.test(p.getAttribute('src'))).length,
                 idInPoster: posters.filter((p, i) => p && p.getAttribute('src').includes(
                     encodeURIComponent(boxes[i].getAttribute('data-skribl-id')))).length,
                 mounted: boxes.filter(b => b.classList.contains('is-mounted')
                                          || b.getAttribute('data-skribl-mounted') != null
                                          || !!b.__skriblInline).length };
    }""")
    check("one macro block per tile", macro["boxes"] == macro["tiles"] and macro["tiles"] > 0, str(macro))
    check("no poster still carries the template placeholder", macro["placeholder"] == 0, str(macro))
    check("every poster URL carries its own post's id", macro["idInPoster"] == macro["boxes"], str(macro))

    # The tile plays: the real player, mounted, on the real payload.
    # ASKED UNTIL IT IS TRUE, not sampled once after a fixed 1.5s. A Pad
    # drawing replays at its recorded pace, so what is on the canvas at 1.5s
    # is a function of how fast the machine is: the v313 release run failed
    # here once with a partial drawing, and a loaded box reproduced it three
    # times in three (85, 198, 142 pixels) while an idle one passed three in
    # three. That is the "fixed wait standing in for a load" shape the v312
    # entry named. The deadline is a backstop and stays out of the verdict; a
    # player that plays and never draws still fails, at the deadline.
    pg.click(f'[data-skribl-id="{pad_public}"]')
    _ink_js = """(id) => { const el = document.querySelector('[data-skribl-id="' + id + '"]');
        const c = el.querySelector('.skribl-inline-canvas');
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        let n = 0; for (let i = 0; i < d.length; i += 4)
          if (Math.abs(d[i]-d[0]) + Math.abs(d[i+1]-d[1]) + Math.abs(d[i+2]-d[2]) > 24) n++;
        return { playing: el.classList.contains('is-playing') || el.classList.contains('is-paused'), ink: n }; }"""
    _t0 = time.monotonic()
    while True:
        st = pg.evaluate(_ink_js, pad_public)
        if st["ink"] > 200 or time.monotonic() - _t0 > 20:
            break
        pg.wait_for_timeout(150)
    _waited = time.monotonic() - _t0
    check("tapping a tile plays it on the in-post player", st["playing"], str(st))
    check("...and the drawing is on its canvas", st["ink"] > 200,
          f"{st['ink']} pixels after {_waited:.1f}s")

    # THE THEME: a Skribl page, so the ground follows the app's theme, and the
    # browser chrome (the theme-color meta) follows the page into each theme.
    # THE PAD'S GROUND (the owner, Nov 15, "all yes"): the page stood on
    # Skribl's identity ground, a breath lighter in light and darker in dark
    # than the Pad it opens from; it stands on the editors' own now, as the
    # Library does since #922. The browser's bar keeps that identity ground
    # (core.THEME_GROUND, as every Skribl page's, verify_identity), as the
    # Pad's does. The Pad's ground is read off the Pad itself, as it resolves
    # --surface-raised, never typed here.
    from skribl.core import THEME_GROUND as _TG  # noqa: E402 (ROOT is on the path above)
    _pad_ground = {}
    for theme in ("dark", "light"):
        pg.goto(BASE + "/skribl-pad?theme=" + theme, wait_until="load")
        _pad_ground[theme] = pg.evaluate(
            "() => getComputedStyle(document.documentElement).getPropertyValue('--surface-raised').trim().toLowerCase()")
    for theme in ("dark", "light"):
        pg.goto(BASE + "/gallery?theme=" + theme, wait_until="load")
        pg.wait_for_timeout(500)
        t = pg.evaluate("""() => { const m = document.querySelector('meta[name=theme-color]');
            const hex = c => { const r = c.match(/\\d+/g).slice(0, 3).map(Number);
                return '#' + r.map(v => v.toString(16).padStart(2, '0')).join(''); };
            return { meta: m.content.toLowerCase(), body: hex(getComputedStyle(document.body).backgroundColor),
                     attr: document.documentElement.getAttribute('data-theme') }; }""")
        check(f"{theme}: the Gallery's ground is the Pad's, the editors' own (--surface-raised as the Pad resolves it)",
              t["attr"] == theme and bool(_pad_ground.get(theme)) and t["body"] == _pad_ground[theme],
              f"{t} vs the Pad's {_pad_ground.get(theme)}")
        check(f"{theme}: ...and the browser's bar follows into the theme in Skribl's own ground, as on the Pad",
              t["meta"] == _TG[theme], f"meta {t['meta']} vs {_TG[theme]}")
    pg.close()

    # ------------------------------------------------------------ section 6
    print("\nGALLERY 6 — paging, retry and the empty state")
    # Enough public posts that the first page is full and there is a second.
    extra = [post_public_api(f"{TAG} page {i}") for i in range(26)]
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(pg, BASE, "/gallery")
    pg.wait_for_timeout(600)
    first = pg.evaluate("() => [...document.querySelectorAll('#galleryList .tile')].map(t => t.getAttribute('data-id'))")
    more_vis = pg.is_visible("#galleryMore")
    check("the first page is one page of the listing, and Load more is offered",
          len(first) == 24 and more_vis, f"{len(first)} tiles, more visible={more_vis}")
    pg.click("#galleryMore")
    pg.wait_for_timeout(1200)
    second = pg.evaluate("() => [...document.querySelectorAll('#galleryList .tile')].map(t => t.getAttribute('data-id'))")
    check("Load more appends the NEXT page — no id twice", len(second) > len(first)
          and len(set(second)) == len(second), f"{len(first)} -> {len(second)}, unique={len(set(second))}")
    check("...and the new rows are ones the first page did not have",
          set(second[:len(first)]) == set(first) and not (set(second[len(first):]) & set(first)),
          f"overlap={len(set(second[len(first):]) & set(first))}")

    # RETRY FROM A CLEAN LIST: fail the listing, see the error state, lift the
    # failure, retry — one row per post, not two.
    pg.route(re.compile(r"/api/skribls(\?|$)"), lambda route: route.abort())
    pg.click("#galleryRetry") if pg.is_visible("#galleryRetry") else None
    pg.evaluate("() => document.getElementById('galleryRetry').click()")
    pg.wait_for_timeout(800)
    err_vis = pg.is_visible("#galleryError")
    check("a failed listing shows the error state with Retry", err_vis and pg.is_visible("#galleryRetry"),
          f"error visible={err_vis}")
    pg.unroute(re.compile(r"/api/skribls(\?|$)"))
    pg.click("#galleryRetry")
    pg.wait_for_timeout(1200)
    after = pg.evaluate("() => [...document.querySelectorAll('#galleryList .tile')].map(t => t.getAttribute('data-id'))")
    check("Retry rebuilds the grid from a clean list — no row doubled",
          len(after) == 24 and len(set(after)) == 24 and not pg.is_visible("#galleryError"),
          f"{len(after)} tiles, unique={len(set(after))}")

    # THE EMPTY STATE, driven by an empty listing, says what puts something here.
    pg.route(re.compile(r"/api/skribls(\?|$)"),
             lambda route: route.fulfill(status=200, content_type="application/json",
                                         body=json.dumps({"items": [], "next_cursor": None})))
    pg.click("#galleryRetry") if pg.is_visible("#galleryRetry") else pg.evaluate("() => document.getElementById('galleryRetry').click()")
    pg.wait_for_timeout(800)
    empty = pg.evaluate("""() => { const e = document.getElementById('galleryEmpty');
        return { shown: !e.hidden && getComputedStyle(e).display !== 'none',
                 tiles: document.querySelectorAll('#galleryList .tile').length,
                 more: !document.getElementById('galleryMore').hidden,
                 names: [...e.querySelectorAll('b')].map(b => b.textContent.trim()) }; }""")
    check("an empty listing shows the empty state, no tiles, no Load more",
          empty["shown"] and empty["tiles"] == 0 and not empty["more"], str(empty))
    pg.unroute(re.compile(r"/api/skribls(\?|$)"))
    pg.close()

    # ------------------------------------------------------------ section 7
    print("\nGALLERY 7 — the words on the box are the words in the empty state, and the links resolve")
    # The empty state tells a person which box to tick. Read the label off each
    # sheet and the name out of the empty state, and hold them equal — so the
    # sentence cannot drift from the control it names.
    pg = b.new_page(viewport={"width": 1280, "height": 900})
    browsing.goto(pg, BASE, "/skribl-pad")
    pad_label = pg.evaluate("() => document.querySelector('.post-check-text').firstChild.textContent.trim()")
    pad_href = pg.evaluate("() => document.getElementById('galleryItem').getAttribute('href')")
    # YOUR SKRIBLS IS THE PROFILE PAGE (v304): the menu row beside this one
    # is a link there, on both editors.
    pad_mine = pg.evaluate("() => { const a = document.getElementById('postedItem'); return [a.tagName, a.getAttribute('href')]; }")
    check("the Pad's Your Skribls row is a link to the profile",
          pad_mine[0] == "A" and (pad_mine[1] or "").endswith("/library"), str(pad_mine))
    browsing.goto(pg, BASE, "/flip")
    flip_label = pg.evaluate("() => document.querySelector('#postSheet .post-check .post-check-text').firstChild.textContent.trim()")
    flip_href = pg.evaluate("() => document.getElementById('miGallery').getAttribute('href')")
    flip_mine = pg.evaluate("() => { const a = document.getElementById('miPosted'); return [a.tagName, a.getAttribute('href')]; }")
    check("Flip's Your Skribls row is a link to the profile",
          flip_mine[0] == "A" and (flip_mine[1] or "").endswith("/library"), str(flip_mine))
    check("Pad and Flip label the box with the same words", pad_label == flip_label and bool(pad_label),
          f"{pad_label!r} vs {flip_label!r}")
    check("the empty state names that box by those words", pad_label in empty["names"],
          f"{empty['names']} vs {pad_label!r}")
    pg.goto(BASE + pad_href, wait_until="load")
    check("the Pad's menu row opens the gallery", pg.url.split("?")[0].endswith("/gallery"), pg.url)
    pg.goto(BASE + flip_href, wait_until="load")
    check("Flip's menu row opens the gallery", pg.url.split("?")[0].endswith("/gallery"), pg.url)
    make = pg.evaluate("() => document.getElementById('galleryMake').getAttribute('href')")
    pg.goto(BASE + make, wait_until="load")
    check("the gallery's Make one opens the Pad",
          pg.evaluate("() => !!document.getElementById('canvas') && window.SKRIBL_MODE !== 'compose'"), pg.url)
    pg.goto(BASE + f"/s/{pad_public}", wait_until="load")
    pg.wait_for_timeout(500)
    pl = pg.evaluate("() => { const a = document.getElementById('playerGalleryLink'); return a ? a.getAttribute('href') : null; }")
    check("the player links to the gallery", bool(pl) and pl.endswith("/gallery"), str(pl))
    pg.close()

    b.close()


# ---------------------------------------------------------------------------
_FS_GEOM = "() => { const t = document.querySelector('.tileStage');\n        const box = t.querySelector('.skribl-inline');\n        const c = t.querySelector('.skribl-inline-canvas');\n        const p = t.querySelector('.skribl-inline-poster');\n        const r = e => { const b = e.getBoundingClientRect();\n          return { l: Math.round(b.left), t: Math.round(b.top),\n                   w: Math.round(b.width), h: Math.round(b.height) }; };\n        const pl = box._skriblInline;\n        const band = Math.round(parseFloat(getComputedStyle(t).paddingBottom) || 0);\n        return { vw: innerWidth, vh: innerHeight, band: band,\n                 usable: innerHeight - band, box: r(box), canvas: r(c),\n                 fit: getComputedStyle(c).objectFit,\n                 poster: r(p), st: pl ? pl.state() : null }; }"
_POSTER_BACK = "() => document.querySelector('.tileStage .skribl-inline-poster').getBoundingClientRect().width > 0"
print("\nGALLERY — a drawing can be watched full size")
# THE GAP : the profile's stage has a fullscreen control and /s/<id> has
# one; the page where the drawings actually ARE had none, and its transport
# stays on screen while a Skribl plays, so there was no way to see one big.
#
# THE WRAPPER IS FULLSCREENED, NOT THE COMPONENT. This page's standing rule is
# that no rule of its own touches .skribl-inline, so gallery.js wraps each
# player in .tileStage and that takes the display.
with sync_playwright() as _spg:
    _bg = _spg.chromium.launch()
    _cg = _bg.new_context()
    _pg2 = _cg.new_page()
    _pg2.set_viewport_size({"width": 900, "height": 900})
    post_public_api("fullscreen fixture")
    browsing.goto(_pg2, BASE, "/gallery")
    _pg2.wait_for_timeout(1800)
    _n = _pg2.evaluate("() => document.querySelectorAll('.tile').length")
    check("there are tiles to measure", _n > 0,
          f"{_n} tiles — an empty gallery cannot fail any row below")
    # ONE CONTROL PER THING A PERSON CAN DO, and this is counted rather than
    # merely found because the defect was a SECOND one, not a missing one. The
    # card's head carried `.tileFull` from before direction B and the footer
    # carries `.skfull-full` since; both shipped, on all 24 tiles, same glyph
    # eight pixels apart. "A full-screen control exists" was green on that.
    #
    # So the count is per tile and it is an equality: a tile with two fails
    # here exactly as a tile with none does. Anything that can enter or leave
    # full size is counted -- the footer's button, a head button if one comes
    # back, and any other control whose label says "full screen" -- so the row
    # cannot be satisfied by renaming the duplicate.
    _g = _pg2.evaluate("""() => {
        const tiles = [...document.querySelectorAll('.tile')];
        const fulls = t => [...t.querySelectorAll('button')].filter(b =>
            /full screen/i.test((b.getAttribute('aria-label') || '') + ' '
                                + (b.title || '')) && b.offsetParent !== null);
        const all = tiles.flatMap(fulls);
        return {
          tiles: tiles.length,
          stages: document.querySelectorAll('.tileStage').length,
          buttons: all.length,
          perTile: [...new Set(tiles.map(t => fulls(t).length))].sort(),
          inFooter: all.filter(b => b.closest('.skfull-card')).length,
          wrapped: document.querySelectorAll('.tileStage .skribl-inline').length,
          named: all.every(b => (b.getAttribute('aria-label') || '').length > 10),
          square: all.map(b => { const r = b.getBoundingClientRect();
                  return Math.round(Math.min(r.width, r.height)); }) }; } """)
    check("every tile carries a full-screen control — exactly one",
          _g["tiles"] > 0 and _g["perTile"] == [1],
          f"{_g['buttons']} controls on {_g['tiles']} tiles, counts per tile "
          f"{_g['perTile']} — two is the defect this row exists for")
    # NO STRAIGHT RULE ACROSS A ROUNDED JOIN. The footer had `border-top: 1px`
    # and it ran the full width of the card, straight under a stage whose own
    # border is rounded, so the two met at the radius and the corner read as a
    # mistake ("doesn't look good with the canvas border touching it
    # because it has the rounded sides"). Asserted as the pairing rather than
    # as a bare zero: a rule under a SQUARE stage would be a design choice, and
    # what was wrong here is a straight line meeting a curve.
    _rule = _pg2.evaluate("() => {\n        const f = document.querySelector('.tile .skfull-card');\n        const st = document.querySelector('.tile .tileStage');\n        if (!f || !st) return { ok: false };\n        const cs = getComputedStyle(f);\n        const sb = getComputedStyle(st.querySelector('.skribl-inline') || st);\n        return { ok: true,\n                 topRule: parseFloat(cs.borderTopWidth) || 0,\n                 radius: parseFloat(sb.borderTopLeftRadius) || 0 }; }")
    check("the card's footer draws no rule across the stage's rounded corner",
          _rule.get("ok") and _rule["topRule"] == 0 and _rule["radius"] > 0,
          f"{_rule} \u2014 border-top {_rule.get('topRule')}px under a "
          f"{_rule.get('radius')}px corner radius; the padding does the separating")

    check("...and it is the footer's, from the shared bar",
          _g["buttons"] > 0 and _g["inFooter"] == _g["buttons"],
          f"{_g['inFooter']} of {_g['buttons']} inside .skfull-card — a control "
          f"built by the page again is the divergence lib/fullbar.js ended")
    check("...and every player is inside the wrapper that takes the display",
          _g["wrapped"] == _g["tiles"],
          f"{_g['wrapped']} of {_g['tiles']} players wrapped — a player outside "
          f".tileStage has nothing to fullscreen")

    # THE SAME CENSUS FOR LOOP, AND IT HAS TO SURVIVE A ROUND TRIP. The card's
    # footer carries loop; so does the COMPONENT's own cluster, which `is-bare`
    # suppresses. The card set that class at build and `onFs` then toggled it
    # with full screen -- so LEAVING full size stripped it and the second loop
    # button came back for good ("when you hover on the card the button
    # in bottom right (recycle/loop) shows and it's redundant").
    #
    # COUNTED AFTER A ROUND TRIP, not at rest, because at rest the broken tree
    # passes: the class is correct until something removes it. A census taken
    # on a freshly painted grid would have shipped this twice.
    # A RECT IS NOT A PAINT, and this census needed two goes to say so properly.
    #
    # `offsetParent !== null` was the first try and it is a BOX test: the
    # FULL-SCREEN bar lives inside the tile and is hidden by opacity, so it
    # keeps its box and loses only its pixels, and the row reported two loop
    # controls per tile on a tree that was correct.
    #
    # `elementFromPoint` was the second and it is viewport-bound: it answers
    # null for anything scrolled out of view, so the twenty tiles below the fold
    # reported ZERO and the counts came back [0, 1]. Right question, instrument
    # that can only be asked about one screenful.
    #
    # `checkVisibility` is the one that fits: it is paint semantics (opacity and
    # visibility on the element AND its ancestors, which is exactly the bar's
    # hiding mechanism) and it does not care where the element is scrolled to.
    def _loops(tag):
        return _pg2.evaluate("""() => {
            const painted = b => !!b && b.checkVisibility &&
                b.checkVisibility({ opacityProperty: true, visibilityProperty: true,
                                    contentVisibilityAuto: true });
            const isLoop = b => /repeat|loop|plays once/i.test(
                (b.getAttribute('aria-label') || '') + ' ' + (b.title || ''));
            const tiles = [...document.querySelectorAll('.tile')];
            const per = tiles.map(t =>
                [...t.querySelectorAll('button')].filter(b => isLoop(b) && painted(b)).length);
            return { perTile: [...new Set(per)].sort(),
                     clusters: [...document.querySelectorAll('.skribl-inline-controls')]
                                 .filter(painted).length,
                     bare: document.querySelectorAll('.tileStage .skribl-inline.is-bare').length,
                     tiles: tiles.length }; }""")

    _l0 = _loops("at rest")
    browsing.full_ready(_pg2)
    _pg2.evaluate("() => document.querySelector('.tile .skfull-card .skfull-full').click()")
    _pg2.wait_for_timeout(900)
    _l1 = _loops("in full screen")

    # ---- FULL SCREEN, WHERE THE DRAWING IS THE WHOLE SCREEN ---------------
    #
    # THE BAR STEPS BACK WHILE IT PLAYS, SO NOTHING IS KEPT UNDER THE
    # DRAWING FOR IT. The owner, of a pug whose feet were behind the controls:
    # "fullscreen where the controls cover the bottom of the canvas?" -- and
    # the host reserved the bar's measured height under the drawing for it.
    # The owner's picks for every full screen answer it the other way: the
    # controls go away a moment after the drawing starts (lib/chromefade.js;
    # verify_fullfade walks it), so the drawing has the whole screen and the
    # bar lies over its foot only while someone is using it. A band would make
    # the drawing stop short of the screen.
    _band = _pg2.evaluate("""() => {
        const st = document.querySelector('.tileStage');
        const bar = st && st.querySelector(':scope > .player-bar');
        /* the drawing's, by name: the band's scrubber is a canvas too */
        const cv = st && st.querySelector('.skribl-inline-canvas');
        if (!st || !bar || !cv) return { missing: true };
        const b = bar.getBoundingClientRect(), c = cv.getBoundingClientRect();
        return { host: st.classList.contains('skfull-host'),
                 band: Math.round(parseFloat(getComputedStyle(st).paddingBottom) || 0),
                 barH: Math.round(b.height),
                 canvas: [Math.round(c.width), Math.round(c.height)],
                 overlap: Math.round(Math.max(0, c.bottom - b.top)) }; }""")
    check("in full screen the bar lies over the drawing's foot, with no band kept under the drawing for it",
          not _band.get("missing") and _band["host"] and _band["barH"] > 20
          and _band["band"] == 0 and _band["overlap"] > 0,
          f"{_band} \u2014 a band is the reservation the fade replaced; the bar "
          f"has to be there, over the drawing's box, for this to mean anything")

    # THE LABEL IS A REPORT ON THE PLAYER AND MUST NEVER BE THE CASUALTY OF
    # THE PLAYER HAVING A BAD MOMENT.
    #
    # It has been reported "the 1x speed does not change when clicked" twice
    # and it has not reproduced here. The speed is the line's now: the band
    # is the link page's (the owner: "why can't the gallery player look like
    # the others? with the same scrubber and all?"), so "watching at 1× ▾"
    # opens the speeds and one picks. This row is the ordinary case: a pick
    # plays at it and the line says so.
    #
    # THE BAD MOMENT MOVED WITH THE CONTROL, to verify_inline.py. The old bar's
    # button called setRate and repainted after it, and a throw on the way was
    # driven here by wrapping setRate. The line calls the player's own pick,
    # where the only step after the rate is set is the sound's (setRate's
    # audio graph, on an AudioContext the browser may take away), and a
    # drawing without sound never reaches it. The Gallery's first card has
    # none, so the row that makes the sound throw is verify_inline's, on its
    # post with sound: the same line, wired by the same code.
    _rate = _pg2.evaluate("""() => {
        const st = document.querySelector('.tileStage');
        const box = st && st.querySelector('[data-skribl-inline]');
        const bar = st && st.querySelector(':scope > .player-bar');
        const btn = bar && bar.querySelector('.rl-speed');
        const pl = box && box._skriblInline;
        if (!pl || !btn) return { missing: true };
        const label = () => (btn.textContent || '').replace(/\\s+/g, '').trim();
        pl.setRate(1);
        btn.click();
        const open = !bar.querySelector('.rl-chips').hidden;
        const chip = bar.querySelector('.rl-chips [data-r="2"]');
        if (chip) chip.click();
        const out = { open: open, rate: pl.rate(), label: label(),
                      closed: bar.querySelector('.rl-chips').hidden };
        pl.setRate(1);
        /* The line hands focus back to its speed, as it should for a
           keyboard, and a probe with no pointer reads as one: the card keeps
           its controls up for focus in the stage (gallery.js, peek). Put the
           focus back; the card then takes its ordinary 2.6s peek, waited out
           below so the round trip reads the way out and not the peek. */
        if (st.contains(document.activeElement)) document.activeElement.blur();
        return out; }""")
    _pg2.wait_for_timeout(2800)
    check("pressing a speed in the line changes the speed and says so",
          not _rate.get("missing") and _rate["open"] and _rate["rate"] == 2
          and _rate["label"] == "2×" and _rate["closed"],
          f"{_rate} — the ordinary case, the link page's speeds: one tap "
          f"opens them, one picks, the player runs at it and the line says so")

    # OUT BY THE BUTTON, NOT BY ESCAPE. Under the real Fullscreen API Escape
    # works; in the FALLBACK -- which is what a headless Chromium gets without a
    # user gesture, and what an iPhone gets -- the page is still the page and
    # the x is the only way out. This suite's own full-screen section says
    # so in as many words. Pressing Escape left the probe INSIDE full screen, so
    # the "back out" census was the "in full screen" one measured twice and the
    # row reported a defect that a browser says is not there: painted loop
    # controls on one tile go 1 at rest, 2 in full screen (the card's, plus the
    # full-screen bar's own, which is correct), 1 again after the exit.
    _pg2.evaluate("() => { const b = document.querySelector('.tile .tileStage > .player-btn.full-exit') || document.querySelector('.tile .skfull-card .skfull-full'); if (b) b.click(); }")
    _pg2.wait_for_timeout(900)
    _l2 = _loops("back out")
    check("the full-screen round trip actually came back out",
          _l1["perTile"] != _l2["perTile"],
          f"full {_l1['perTile']} vs back {_l2['perTile']} \u2014 identical counts "
          f"mean the exit never fired, and the row below is then asserting "
          f"about full screen while claiming to be about the way out")

    # ZERO AT REST IS THE ASSERTION NOW. This read "exactly one" and pinned a
    # permanently visible footer; the transport is contextual since v310, so a
    # resting card offers one affordance -- play -- and nothing else. That is
    # the honest count rather than a withholding: at 0:00 there is nothing to
    # scrub, nothing to mute (nothing is making a sound) and the loop has not
    # come round.
    #
    # What the old row was really protecting -- that the component's own
    # cluster never appears alongside the page's -- is the `bare` half, and it
    # is kept exactly as it was.
    check("a resting card paints NO transport control, and stays bare",
          _l0["perTile"] == [0] and _l0["clusters"] == 0
          and _l0["bare"] == _l0["tiles"],
          f"counts per tile {_l0['perTile']}, {_l0['clusters']} component "
          f"clusters painted, {_l0['bare']} of {_l0['tiles']} players bare — at "
          f"rest the card offers play and nothing else")
    # IN full screen the bar's own loop IS painted and the card's is behind it,
    # which is correct and not what this row is about -- `_l1` is recorded for
    # the detail line only. What must hold is the state on the way BACK.
    check("...and STILL none after a full-screen round trip",
          _l2["perTile"] == [0] and _l2["clusters"] == 0
          and _l2["bare"] == _l2["tiles"],
          f"at rest {_l0['perTile']} / full {_l1['perTile']} / back {_l2['perTile']}; "
          f"{_l2['clusters']} component clusters visible, {_l2['bare']} of "
          f"{_l2['tiles']} still bare — `is-bare` is permanent on a card, and a "
          f"toggle keyed to full screen is what un-set it on the way out")
    # 36 DRAWN, 44 TO A FINGER. The footer's buttons are the bar's, so they are
    # the bar's shape too: a 36px disc with a ::before band out to 44. The 44 is
    # therefore not in this rect and is not asserted from it -- verify_a11y
    # measures the band where it can be measured, by walking elementFromPoint
    # over the real element. What belongs here is the VISIBLE floor.
    check("...and each one is drawn at the visible floor and carries a name",
          _g["named"] and _g["square"] and min(_g["square"]) >= 34,
          f"smallest {min(_g['square']) if _g['square'] else 0}px drawn, "
          f"named={_g['named']} — the 44px reach is verify_a11y's row")
    # WHERE THE FULL-SIZE RULES LIVE, which is the division this page got wrong
    # once and had caught on main. The gallery owns its WRAPPER; the component
    # owns everything about itself. The first cut styled the player's poster and
    # canvas from this page's sheet -- a page hand-writing the component's
    # internals, which verify_inline forbids outright.
    #
    # Asserted as two halves rather than one, because either alone passes on the
    # broken arrangement: the page could carry a correct wrapper rule AND the
    # copies, and the component could carry the immersive rules while the page
    # still duplicated them.
    _sheet = (pathlib.Path(__file__).resolve().parent.parent
              / "skribl" / "templates" / "skribl" / "skribl_gallery.html").read_text()
    # The selector picks up whatever else shares the rule -- `:fullscreen` got
    # `.is-immersive-page` beside it when the iPhone fallback landed, and a
    # pattern that insisted on `:fullscreen {` alone went red on a correct
    # tree. What is under test is the rule BODY, so match up to the brace
    # rather than spelling out a selector list that is expected to grow.
    _wrap = re.search(r"\.tileStage:fullscreen[^{]*\{([^}]*)\}", _sheet)
    check("the gallery styles its own wrapper, and names no aspect ratio doing it",
          bool(_wrap) and not re.search(r"\d+\s*/\s*\d+", _wrap.group(1)),
          f"rule body {(_wrap.group(1).strip() if _wrap else 'MISSING')!r} — a "
          f"second copy of 16/9 here is a pair nothing gates")
    _comp = (pathlib.Path(__file__).resolve().parent.parent
             / "skribl" / "static" / "inlineplayer.css").read_text()
    check("...and the component owns what immersive MEANS for its own parts",
          ".skribl-inline.is-immersive" in _comp
          and "object-fit: contain" in _comp,
          "the immersive rules are not in inlineplayer.css — if they moved back "
          "into a page, that page is hand-writing the player's internals again")

    # WHAT FULL SIZE ACTUALLY SHOWS (from the deployed gallery: "full
    # page image cuts off, then on play it doesn't go all the way to edge on
    # left"). Both halves measured, because both were wrong:
    #
    #   the box   `height: 100%` never resolved against an auto grid area, so
    #             it fell back to content size: 800x450 at the BOTTOM of a
    #             1400x900 screen.
    #   the card  the poster is the 1200x630 share card, cropped by
    #             inlineplayer.css to keep its wordmark out of frame. Right at
    #             tile size; at screen size it just cuts the picture off --
    #             measured running 151->1249 across a box of 300->1100.
    _pg2.evaluate("() => document.querySelector('.tileStage').requestFullscreen()")
    _pg2.wait_for_timeout(1800)
    _fs = _pg2.evaluate(_FS_GEOM)
    # `usable` IS THE DISPLAY LESS ANY BAND KEPT UNDER THE DRAWING. From v310
    # the full-screen bar reserved its own height there; the owner's picks put
    # the controls away while it plays instead, so the band is 0 and the box
    # fills the whole display (an earlier row asks that no band is kept).
    check("full screen: the box fills the display, top-left to bottom-right",
          _fs["box"]["w"] == _fs["vw"] and _fs["box"]["h"] == _fs["usable"]
          and _fs["box"]["l"] == 0 and _fs["box"]["t"] == 0,
          f"{_fs['box']} in {_fs['vw']}x{_fs['vh']} less a {_fs['band']}px bar "
          f"band — the first draft measured 800x450 at the bottom of the screen")
    check("...and the drawing is painted on the canvas, not left as a cropped card",
          _fs["poster"]["w"] == 0 and _fs["canvas"]["w"] > 0,
          f"poster {_fs['poster']}, canvas {_fs['canvas']}")
    check("...which means the payload got loaded, because a tile has none until asked",
          bool(_fs["st"]) and _fs["st"]["loaded"],
          f"{_fs['st']} — hiding the card without loading it would have traded a "
          f"cropped picture for a black screen")
    # AND IT USES THE WHOLE DISPLAY. The box is 16:9 so a feed's tiles are all
    # one shape; holding that ratio on a screen letterboxes the drawing TWICE.
    # These fixtures are 4:3, so on a wider display the canvas should be as tall
    # as the screen and narrower than it -- never shorter than it.
    check("...and the drawing SCALES UP to the display rather than sitting at its own size",
          _fs["canvas"]["w"] == _fs["vw"] and _fs["canvas"]["h"] == _fs["usable"]
          and _fs["band"] == 0 and _fs["fit"] == "contain",
          f"canvas {_fs['canvas']} object-fit={_fs['fit']!r} in "
          f"{_fs['vw']}x{_fs['vh']} — `max-width: 100%` only ever shrinks, so an "
          f"816x612 drawing measured 816x612 on a 900x900 screen. contain is "
          f"what fits it both ways and keeps its ratio.")
    _pg2.evaluate("() => document.exitFullscreen()")
    _pg2.wait_for_timeout(600)
    check("...and leaving puts the tile back, card and all",
          _pg2.evaluate(_POSTER_BACK),
          "the tile is still showing the drawing where its poster belongs")
    _pg2.close()
    _bg.close()


# ---------------------------------------------------------------------------
print("\nGALLERY — a tile says WHAT it is, and the listing can say so without a payload")
# THE GAP : "on public gallery it doesn't show a pen, book - no way to
# tell which". The listing defers `payload_json` on purpose (9.75 ms against
# 1.04 ms), so a tile could not look; v307 puts `kind` and `pages` on the post,
# written at post time by the SAME test the players use to decide it.
#
# DRIVEN THROUGH REAL POSTS of each shape, including the one with no explicit
# playbackMode, because that is the branch a second implementation would get
# wrong: more than one frame means flip, and a one-page Flip document is a
# replay, which is what every player already says about it.
_SHAPES = (("a replay", "replay", 1, "pad", 1),
           ("a flip", "flip", 6, "flip", 6),
           ("no mode, one frame", None, 1, "pad", 1),
           ("no mode, three frames", None, 3, "flip", 3))
_made = {}
for _title, _mode, _n, _wantkind, _wantpages in _SHAPES:
    _frames = [{"strokes": [{"x": 10, "y": 10, "color": "#fff", "size": 6, "t": 0},
                            {"x": 200, "y": 150, "color": "#fff", "size": 6, "t": 120}],
                "strokeGroups": [2]} for _ in range(_n)]
    _body = {"title": _title, "version": 2, "schemaVersion": 2, "visibility": "public",
             "canvasSize": {"cssWidth": 800, "cssHeight": 600}, "frames": _frames}
    if _mode:
        _body["playbackMode"] = _mode
    _rq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_rq, timeout=20) as _r:
        _made[_title] = (json.loads(_r.read().decode())["id"], _wantkind, _wantpages)

_listing = api("/api/skribls?limit=60")
_by_id = {i["id"]: i for i in _listing.get("items", [])}
for _title, (_id, _wantkind, _wantpages) in _made.items():
    _item = _by_id.get(_id)
    check(f"the listing says {_title!r} is a {_wantkind} of {_wantpages} page(s)",
          bool(_item) and _item.get("kind") == _wantkind and _item.get("pages") == _wantpages,
          f"listing said kind={_item.get('kind')!r} pages={_item.get('pages')!r}"
          if _item else "the post is not in the listing at all")

# AND HOW BIG THE DRAWING IS (v309), on the same row and for the same reason:
# the tile frames its idle poster onto the drawing, and the listing is the only
# place it can learn the shape without fetching the payload it deliberately
# defers.
#
# THE ABSENCE IS THE OTHER HALF. `canvasSize` is OPTIONAL in a payload -- a
# Skribl from before Pad had a size picker simply has none -- so the honest
# answer for one is null, and the component then keeps the crop it had before
# the column. Posted here as a real payload with the key left out, because
# "the listing reports the size" is satisfied by a column that reports 816x612
# for everything.
_nosize = {"title": TAG + " no canvasSize", "version": 2, "schemaVersion": 2,
           "visibility": "public",
           "frames": [{"strokes": [{"x": 5, "y": 5, "color": "#fff", "size": 4, "t": 0},
                                   {"x": 90, "y": 70, "color": "#fff", "size": 4, "t": 90}],
                       "strokeGroups": [2]}]}
_rq2 = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_nosize).encode(),
                              headers={"Content-Type": "application/json"})
with urllib.request.urlopen(_rq2, timeout=20) as _r2:
    _nosize_id = json.loads(_r2.read().decode())["id"]

_listing2 = api("/api/skribls?limit=60")
_by_id2 = {i["id"]: i for i in _listing2.get("items", [])}
_sized = _by_id2.get(next(iter(_made.values()))[0]) or {}
_unsized = _by_id2.get(_nosize_id) or {}
check("the listing carries the drawing's size, so a tile can frame its poster",
      _sized.get("canvas_w") == 800 and _sized.get("canvas_h") == 600,
      f"canvas_w={_sized.get('canvas_w')!r} canvas_h={_sized.get('canvas_h')!r} "
      f"\u2014 posted at 800x600; without this the tile shows the share card's "
      f"own ground and plate border either side of the drawing")
check("...and answers null for a payload that never said, rather than guessing",
      _unsized.get("id") == _nosize_id
      and _unsized.get("canvas_w") is None and _unsized.get("canvas_h") is None,
      f"{ {k: _unsized.get(k) for k in ('id', 'canvas_w', 'canvas_h')} } \u2014 a "
      f"guessed 4:3 would frame the picture WRONGLY, which is worse than framing "
      f"it widely; the component keeps the band crop on a null")

with sync_playwright() as _spk:
    _bk = _spk.chromium.launch()
    _pk = _bk.new_context().new_page()
    _pk.set_viewport_size({"width": 1100, "height": 1100})
    browsing.goto(_pk, BASE, "/gallery")
    _pk.wait_for_timeout(2000)
    _marks = _pk.evaluate("""() => { const m = {};
        document.querySelectorAll('.tile').forEach(t => {
          m[t.getAttribute('data-id')] = {
            kind: !!t.querySelector('.tileKind'),
            sr: (t.querySelector('.tileSr') || {}).textContent || '' }; });
        return m; }""")
    for _title, (_id, _wantkind, _wantpages) in _made.items():
        _m = _marks.get(_id)
        _word = f"{_wantpages} pages" if _wantkind == "flip" and _wantpages > 1 else (
            "a flip" if _wantkind == "flip" else "a replay")
        check(f"...and the tile for {_title!r} carries a mark saying so",
              bool(_m) and _m["kind"] and _word in _m["sr"],
              f"mark={_m['kind'] if _m else '?'} sr={(_m or {}).get('sr')!r}, wanted {_word!r}")
    # THE MARKS ARE DECORATION AND THE WORDS ARE THE CONTENT. Two unlabelled
    # glyphs would tell a screen reader nothing, so the badges are aria-hidden
    # and .tileSr carries the sentence. Asserted because it is the half that
    # cannot be seen to be missing.
    _a11y = _pk.evaluate("""() => ({
        hidden: [...document.querySelectorAll('.tileMarks')]
                  .every(m => m.getAttribute('aria-hidden') === 'true'),
        marks: document.querySelectorAll('.tileMarks').length,
        offscreen: [...document.querySelectorAll('.tileSr')].every(s => {
                     const r = s.getBoundingClientRect(); return r.width <= 2 && r.height <= 2; }) })""")
    check("the marks are decoration (aria-hidden) and the words are text a reader gets",
          _a11y["marks"] > 0 and _a11y["hidden"] and _a11y["offscreen"],
          f"{_a11y} — a visible .tileSr would print the sentence twice, and an "
          f"unhidden glyph would announce as an empty image")
    # ...AND NEITHER MARK SITS ON A CONTROL. The kind badge was placed at
    # bottom left because that is where the profile's row puts it -- but a
    # row has nothing underneath, and a tile has the in-post player, whose
    # control cluster is at left 9 / bottom 9. So the pen or the book was
    # drawn on top of play, mute and loop on every tile (owner's
    # screenshot). Both badges moved to the top edge.
    #
    # ASSERTED AS AN INTERSECTION OF THE TWO LIVE RECTS, not as "the badge
    # is at the top": the overlap is the defect and the corner is only the
    # current fix, so a later change that moves the transport instead
    # should fail this too. The cluster is measured while it is invisible
    # (opacity 0 until hover or play), which is fine -- opacity does not
    # move a box, and a control that is one hover away from visible is one
    # hover away from being covered.
    _over = _pk.evaluate("""() => {
        const hit = (a, b) => !(a.right <= b.left || b.right <= a.left ||
                                a.bottom <= b.top || b.bottom <= a.top);
        const out = { pairs: 0, over: [] };
        document.querySelectorAll('.tile').forEach(t => {
          const c = t.querySelector('.skribl-inline-controls');
          if (!c) return;
          const cr = c.getBoundingClientRect();
          if (!cr.width || !cr.height) return;
          t.querySelectorAll('.tileMark').forEach(k => {
            const kr = k.getBoundingClientRect();
            if (!kr.width) return;
            out.pairs++;
            if (hit(kr, cr)) out.over.push(t.getAttribute('data-id') + '/' +
                                           (k.getAttribute('class') || ''));
          });
        });
        return out; }""")
    # THE PREMISE MOVED, SO THE ASSERTION DID (v308, direction B). This used to
    # measure a badge against the component's own control cluster, because the
    # cluster sat at bottom left OF THE DRAWING and the pen landed on the play
    # button. On a post-like card the transport is a FOOTER under the drawing
    # and the component's own cluster is hidden (`is-bare`), so there is no
    # pair left to overlap -- which is why this went to zero pairs rather than
    # to zero overlaps.
    #
    # Zero pairs is the old assertion passing vacuously, so it is replaced
    # rather than relaxed: what is true now, and worth keeping true, is that
    # NOTHING a viewer presses is inside the drawing. That is the stronger
    # claim -- it fails if any control moves back onto the picture, whichever
    # control it is.
    _inside = _pk.evaluate("""() => {
        const out = { tiles: 0, inArt: [] };
        document.querySelectorAll('.tile').forEach(t => {
          const st = t.querySelector('.tileStage');
          if (!st) return;
          out.tiles++;
          const sr = st.getBoundingClientRect();
          t.querySelectorAll('button, a[href]').forEach(c => {
            if (!st.contains(c)) return;
            /* the way out of full screen is allowed to be over the art: it is
               the one control with nowhere else to live */
            if (c.classList.contains('full-exit')) return;
            /* AND SO IS THE TRANSPORT, SINCE v310. It is over the drawing's
               bottom edge on purpose now -- see the row below, which asserts
               the thing that actually matters: that it is INVISIBLE at rest
               and therefore not on the picture when nobody is using it. */
            if (c.closest('.skfull, .player-bar')) return;
            const r = c.getBoundingClientRect();
            if (r.width && r.height) out.inArt.push(c.className.split(' ')[0]);
          });
        });
        return out; }""")
    check("nothing a viewer presses sits inside the drawing, transport aside",
          _inside["tiles"] > 0 and not _inside["inArt"],
          f"{_inside['tiles']} tiles measured, controls inside the art: "
          f"{sorted(set(_inside['inArt']))} \u2014 the transport earns its place "
          f"over the art by being invisible at rest; nothing else does")
    # TOOLTIPS, which this page had none of . The module is loaded and
    # started here; it moves every `title` to `data-tip` and draws its own.
    # Asserted on data-tip, not on `title`, because the module REMOVES the
    # title -- so a page that loaded the sheet and not the module would still
    # have titles and would fail this, which is the point.
    _tips = _pk.evaluate("""() => ({
        started: !!window.SkriblTooltip,
        tabs: [...document.querySelectorAll('.tab')].every(b => !!b.getAttribute('data-tip')),
        /* `.tileMore`, NOT `.report`. The Report word became a menu item in
           v310 and this row kept asking about `.report`: [].every() is TRUE,
           so the assertion went green on an empty set, and would have gone
           green with the tooltip module unloaded. COUNTED first, then
           measured -- a census of nothing is not a census. */
        mores: document.querySelectorAll('.tileMore').length,
        tipped: [...document.querySelectorAll('.tileMore')].every(b => !!b.getAttribute('data-tip')),
        leftovers: document.querySelectorAll('.tab[title], .tileMore[title]').length })""")
    check("the gallery draws tooltips: every tab and every tile menu carries one",
          _tips["started"] and _tips["tabs"] and _tips["mores"] > 0 and _tips["tipped"],
          str(_tips))
    check("...and the native title is gone, so the browser's own does not stack under it",
          _tips["leftovers"] == 0,
          f"{_tips['leftovers']} controls still carry a title attribute")

    # AND IT STAYS GONE AFTER THE MENU HAS SAID SOMETHING. Copy link answers on
    # the button it was opened from, and that answer used to be written to
    # `title` -- which the module had already removed, and whose observer
    # watches for added NODES, not changed attributes. So one copy put the
    # browser's own tooltip back under the drawn one for the life of the page,
    # and the restore wrote the literal 'More' over a name that said WHICH
    # tile's menu it was. DRIVEN, not read: the whole defect is in what the
    # handler does, and no markup census can see it.
    _name0 = _pk.evaluate("() => document.querySelector('.tileMore').getAttribute('aria-label')")
    _pk.click('.tileMore')
    _pk.wait_for_timeout(200)
    _pk.click('.cardMenu .cmItem:has-text("Copy link")')
    _pk.wait_for_timeout(300)
    _said = _pk.evaluate("""() => { const b = document.querySelector('.tileMore');
        return { title: b.hasAttribute('title'), tip: b.getAttribute('data-tip'),
                 name: b.getAttribute('aria-label') }; }""")
    check("the menu answers in the drawn tooltip, not in a native one it puts back",
          _said["title"] is False and _said["tip"] and _said["tip"] != "More",
          str(_said))
    _pk.wait_for_timeout(1800)
    _back = _pk.evaluate("""() => { const b = document.querySelector('.tileMore');
        return { title: b.hasAttribute('title'), tip: b.getAttribute('data-tip'),
                 name: b.getAttribute('aria-label') }; }""")
    check("...and it goes back to the name that says which tile it belongs to",
          _back["title"] is False and _back["name"] == _name0 and _back["tip"] == "More",
          f"{_back} vs the name it started with {_name0!r}")

    # THE TRANSPORT IS THE COMMONEST LIVE LABEL ON THIS PAGE -- lib/fullbar.js
    # rewrites Play/Pause, Repeating, the sound state and the speed on EVERY
    # sync, so one press used to hand this card back four native tooltips.
    # Driven here and not only in verify_tips because the contract row there
    # writes a label itself; this one presses the button a person presses.
    # `.skfull-card`, NOT `.tileStage .skfull-play`: every stage holds TWO
    # transports -- the card's and the full-screen one, which is display:none
    # until the stage is full size. The unqualified selector resolved to 48
    # buttons on 24 cards and picked a hidden one.
    # An untouched card's bar does not rise over its pill (the pill plays it,
    # the owner's iPhone after #515), so the drawing is started first, as a
    # person starts it; the bar follows the click.
    _pk.click(".tileStage .skribl-inline")
    _pk.wait_for_timeout(400)
    _pk.hover(".tileStage")
    _pk.wait_for_timeout(250)
    _pk.click(".tileStage .skfull-card .skfull-play")
    _pk.wait_for_timeout(500)
    _tr = _pk.evaluate("""() => { const b = document.querySelector('.tileStage .skfull-card .skfull-play');
        return { title: b.hasAttribute('title'), tip: b.getAttribute('data-tip'),
                 name: b.getAttribute('aria-label') }; }""")
    check("the card transport's live label is adopted too, not a native tooltip put back",
          _tr["title"] is False and _tr["tip"] in ("Play", "Pause")
          and _tr["tip"] == _tr["name"], str(_tr))
    _pk.close()
    _bk.close()

# ---------------------------------------------------------------------------
# THE CARD: who made it, and the caption over the drawing (v308)
#
# WHY THE LISTING IS INTERCEPTED. Skribl has no user table, so this demo's
# every post has user_id NULL and the server can never put an author on a tile
# here -- verify_hostseams drives the API side with a real resolver. What is
# under test on THIS side is the renderer: given an author, does the card draw
# one, and given none, does it draw nothing. Rewriting the one response is the
# only way to ask that question of the real page, and it keeps the two halves
# pinned separately rather than through one end-to-end fixture that would go
# green if either half alone worked.
print("\nGALLERY — the card says who made it, and hides the words until asked")
with sync_playwright() as _spa:
    _ba = _spa.chromium.launch()
    _pa = _ba.new_context().new_page()
    _pa.set_viewport_size({"width": 1100, "height": 1000})

    _AUTHOR = {"id": "7", "display_name": "Mr. B", "username": "bigballbaron",
               "avatar_url": BASE + "/static/skribl/icon-192.png",
               "url": "https://example.test/u/bigballbaron", "verified": True}
    # A HOSTILE URL IN A HOST-SUPPLIED FIELD. `author.url` becomes an href on
    # something people click, and the resolver is the host's function reading
    # the host's database -- so it is not trusted to hold a web address.
    _EVIL = {"id": "9", "display_name": "Clicky", "username": "clicky",
             "url": "javascript:window.__pwned = 1"}

    def _inject(route):
        r = route.fetch()
        try:
            data = r.json()
        except Exception:
            route.fulfill(response=r)
            return
        items = data.get("items") or []
        for i, item in enumerate(items):
            if i == 0:
                item["author"] = dict(_AUTHOR)
                # LONG ON PURPOSE. The first fixture was one line, so the
                # clamp folded nothing and opening it changed no height -- the
                # probe could not tell a working toggle from a dead one, and
                # said so: shut 28, open 28.
                item["caption"] = ('a description long enough to need more than two lines on a card this wide, so that the clamp has something to fold and the toggle has something to unfold, which a one-line caption cannot show')
                # A PLAY COUNT, so the narrow-tier row below has something to
                # stand down. The listing's own fixtures post with 0 views and
                # gallery.js draws no count at all for those -- against which
                # "the count is hidden at 390" is green on a page that never
                # had one.
                item["views"] = 42
            elif i == 1:
                item["author"] = dict(_EVIL)
                # SHORT ON PURPOSE, and it is the other half of the toggle
                # rows below: a caption the clamp does not fold is the case
                # where the control must NOT be drawn, and without one on the
                # page "the toggle appears where it is needed" passes on a
                # grid that draws it everywhere.
                item["caption"] = "one short line"
            # every other row keeps NO author, which is the absence case
        route.fulfill(response=r, json=data)

    _pa.route("**/api/skribls?*", _inject)
    browsing.goto(_pa, BASE, "/gallery")
    _pa.wait_for_timeout(2200)

    _card = _pa.evaluate("""() => {
        const t = document.querySelectorAll('.tile');
        const a = t[0] && t[0].querySelector('.tauth');
        const img = a && a.querySelector('.tavatar img');
        return {
          tiles: t.length,
          has: !!a, tag: a ? a.tagName : null, href: a ? (a.getAttribute('href') || '') : '',
          dn: a ? (a.querySelector('.tdn') || {}).textContent : null,
          un: a ? (a.querySelector('.tun') || {}).textContent : null,
          tick: !!(a && a.querySelector('.tverified')),
          avatar: img ? img.getAttribute('src') : null,
          /* the block sits between the head and the drawing, which is where
             it was asked for ("at the top under the title") */
          inHead: !!(a && a.closest('.thead')),
          /* THE READING ORDER, NOT THE PARENT. This asked for `.tnames .tt`
             until v311, when the title became the head's own second row so it
             could have the card's width instead of the scraps left beside the
             fact run. "Who first, then what" is a position: the title is in
             the head, and it sits BELOW the name line. A parent check called
             that a regression while the card read exactly as intended. */
          titleUnderName: (() => {
            const hd = t[0].querySelector('.thead');
            const tt = hd && hd.querySelector('.tt');
            const ln = hd && hd.querySelector('.tline');
            if (!hd || !tt || !ln) return false;
            return tt.getBoundingClientRect().top
                   >= ln.getBoundingClientRect().bottom - 1;
          })(),
          aboveStage: !!(a && t[0].querySelector('.tileStage') &&
            a.getBoundingClientRect().bottom <= t[0].querySelector('.tileStage').getBoundingClientRect().top + 1),
          /* THE UNATTRIBUTED CARD, which now has a shape instead of a gap.
             `.tanon` is a `.tauth` too -- same column, so the grid keeps one
             rhythm -- and what makes it honest is what it does NOT carry. */
          anon: document.querySelectorAll('.tanon').length,
          blocks: document.querySelectorAll('.tauth').length,
          solos: document.querySelectorAll('.tsolo').length,
          anonWord: (document.querySelector('.tanon .tdn') || {}).textContent,
          /* a claim about a person would be any of these */
          anonClaims: [...document.querySelectorAll('.tanon')].some(
            x => x.tagName === 'A' || x.querySelector('.tun') ||
                 x.querySelector('.tverified') || x.querySelector('.tavatar img') ||
                 (x.querySelector('.tavatar') || {}).textContent),
          /* and it still carries the title, in the same slot a named one does */
          /* Same re-aim as titleUnderName, for the unattributed card: the
             title is the HEAD's second row now, not a child of `.tnames`, so
             ask the head it belongs to. COUNTED before it is measured --
             `[].every()` is true, and this suite has shipped a census over a
             selector that had stopped matching. */
          anonTitledN: [...document.querySelectorAll('.tanon')].length,
          anonTitled: [...document.querySelectorAll('.tanon')].length > 0 &&
            [...document.querySelectorAll('.tanon')].every(x => {
              const hd = x.closest('.thead');
              const tt = hd && hd.querySelector('.tt');
              const ln = hd && hd.querySelector('.tline');
              return !!(tt && ln && tt.getBoundingClientRect().top
                        >= ln.getBoundingClientRect().bottom - 1);
            }),
        }; }""")
    check("the fixture really produced a grid to measure",
          _card["tiles"] >= 3, f"{_card['tiles']} tiles — fewer than three and "
          f"the absence assertion below has nothing to be absent from")
    check("a described author is drawn on the card: name, @handle, avatar, tick",
          _card["has"] and _card["dn"] == "Mr. B" and _card["un"] == "@bigballbaron"
          and _card["tick"] and (_card["avatar"] or "").endswith("icon-192.png"),
          str(_card) + " \u2014 a null avatar can also mean the image 404'd: the "
          "element's own onerror swaps it for an initial, which is the fallback "
          "working and the fixture wrong")
    check("...at the top of the card, with the title under the name",
          _card["inHead"] and _card["titleUnderName"] and _card["aboveStage"],
          f"{_card} \u2014 direction B: who first, then what, the way a post head "
          f"reads; the title used to share a flex row with the time and two buttons")
    # INVERTED IN v310, AND THE INVERSION IS THE POINT. This row used to read
    # "a post with no author draws NO author block" and it guarded a gap: a
    # card with a hole where every neighbour has a face, which the owner read
    # as broken the first time they saw a grid of them. The fix is to name the
    # STATE rather than leave the slot empty, so the assertion has to guard the
    # achievement instead -- every unattributed card draws `.tanon`, and none
    # of them claims a person. An assertion that can only pass while the gap
    # survives is a TODO in a test's clothes (verify_seam's split, v281).
    check("...and a post with no author draws the ANONYMOUS block, not a gap",
          _card["anon"] == _card["tiles"] - 2 and _card["blocks"] == _card["tiles"]
          and _card["solos"] == 0 and _card["anonWord"] == "Anonymous",
          f"{_card['anon']} .tanon of {_card['tiles']} tiles, {_card['blocks']} "
          f"blocks, {_card['solos']} legacy .tsolo, word "
          f"{_card['anonWord']!r} \u2014 every card carries a block now; the "
          f"unattributed one says which kind it is")
    # THE META RUN READS AS THREE THINGS, NOT ONE STRING. "3d 2 plays Report"
    # ("looks weird because they run together"). Asserted as STRUCTURE
    # and as measured GAPS, not as a rendered string: a substring check would
    # pass on the prose in this comment, and the separator is a pseudo-element
    # that textContent cannot see anyway.
    _meta = _pa.evaluate("""() => {
        const t = document.querySelector('.tile');
        const m = t.querySelector('.tmeta');
        /* `.report` was a word in the head until v310; the action lives in
           the overflow menu now and `.tileMore` is its trigger. */
        const rep = t.querySelector('.tileMore');
        if (!m || !rep) return { ok: false };
        const sep = getComputedStyle(t.querySelector('.plays'), '::before');
        const mr = m.getBoundingClientRect(), rr = rep.getBoundingClientRect();
        return { ok: true,
                 /* age and plays live together, under one parent */
                 grouped: !!(m.querySelector('.tm') && m.querySelector('.plays')),
                 /* and Report is NOT in it: it is an action, not a fact */
                 actionOut: !m.contains(rep),
                 sep: (sep.content || '').replace(/["\']/g, ''),
                 /* the gap to the action is wider than the gap inside the facts */
                 innerGap: parseFloat(getComputedStyle(m).gap) || 0,
                 outerGap: Math.round(rr.left - mr.right) }; }""")
    check("the head's two facts are one group and Report is not in it",
          _meta.get("ok") and _meta["grouped"] and _meta["actionOut"],
          f"{_meta} \u2014 age and plays are things the post IS; Report is a "
          f"thing you DO to it, and they were three flat siblings sharing one gap")
    check("...with a separator between the facts and more air before the action",
          _meta.get("ok") and _meta["sep"] == "\u00b7"
          and _meta["outerGap"] > _meta["innerGap"],
          f"separator {_meta.get('sep')!r}, inner gap {_meta.get('innerGap')}px vs "
          f"{_meta.get('outerGap')}px before Report \u2014 if the outer gap is not "
          f"the wider one the grouping is decorative and the row still runs on")

    check("...and that block claims nothing about a person",
          not _card["anonClaims"] and _card["anonTitled"],
          f"claims={_card['anonClaims']} titled={_card['anonTitled']} \u2014 no "
          f"handle, no link, no tick, no avatar image and no INITIAL (an initial "
          f"is a letter of a name that does not exist); the title sits below "
          f"the name line exactly where a named card puts it")

    # ---- THE CARD IS ONE SHAPE, AND THE DRAWING IS ALONE ON IT (v310) ----
    # Three owner asks in one census, because they are one change: the badges
    # came off the picture and joined the head's fact run, the caption stopped
    # deciding how tall a card is, and the unattributed avatar became the
    # Skribl star.
    _card2 = _pa.evaluate("() => {\n        const t = [...document.querySelectorAll('.tile')];\n        const caps = [...document.querySelectorAll('.tile')].filter(\n            x => x.querySelector('.tcap'));\n        return {\n          tiles: t.length,\n          captioned: caps.length,\n          /* NOTHING OVER THE DRAWING but the idle affordance. */\n          marksOnStage: document.querySelectorAll('.tileStage .tileMarks').length,\n          marksInHead: document.querySelectorAll('.thead .tileMarks').length,\n          soundOnStage: document.querySelectorAll('.tileStage .tileSound').length,\n          kindOnStage: document.querySelectorAll('.tileStage .tileKind').length,\n          /* no caption mark in any head: the caption is under the drawing */\n          capMarks: document.querySelectorAll('.tileCapBtn, .thead button:not(.tileMore)').length,\n          /* every caption is there at rest, with words in it */\n          capsAtRest: caps.filter(x => x.querySelector('.tcap').getBoundingClientRect().height > 20).length,\n          /* and no card is taller than what it holds: the dead space at the\n             bottom of a stretched card is what the v310 rows were guarding */\n          deadSpace: Math.round(Math.max(0, ...t.map(x => { const kids = [...x.children].filter(c => c.getClientRects().length);\n                     const last = kids.reduce((a, c) => c.getBoundingClientRect().bottom >= a.getBoundingClientRect().bottom ? c : a);\n                     const xc = getComputedStyle(x);\n                     return x.getBoundingClientRect().bottom - last.getBoundingClientRect().bottom\n                       - parseFloat(getComputedStyle(last).marginBottom) - parseFloat(xc.paddingBottom)\n                       - parseFloat(xc.borderBottomWidth); }))),\n          /* the star, on the accent blend */\n          anonStar: [...document.querySelectorAll('.tavatar-anon')].every(\n                     x => !!x.querySelector('svg')),\n          anonBg: (() => { const a = document.querySelector('.tavatar-anon');\n                     return a ? getComputedStyle(a).backgroundImage : ''; })(),\n        }; }")
    check("the fixture has captioned AND uncaptioned cards to compare",
          _card2["tiles"] >= 3 and 0 < _card2["captioned"] < _card2["tiles"],
          f"{_card2['captioned']} captioned of {_card2['tiles']} \u2014 a grid that "
          f"is all one or all the other cannot fail the height row below")
    check("nothing is drawn over the drawing: no kind, no sound, no marks",
          _card2["marksOnStage"] == 0 and _card2["soundOnStage"] == 0
          and _card2["kindOnStage"] == 0 and _card2["marksInHead"] > 0,
          f"{_card2['marksOnStage']} mark groups on the stage, "
          f"{_card2['kindOnStage']} kind, {_card2['soundOnStage']} sound; "
          f"{_card2['marksInHead']} in the head \u2014 the ask was for the "
          f"canvas back: nothing but drawing")
    # THE CAPTION IS UNDER THE DRAWING AT REST NOW (the posting mock, after
    # v329), and this row is the v310 one inverted: it asserted that every card
    # was one height, because the caption was shut to nothing. The owner chose
    # the caption where people look, knowing two cards can then end at
    # different heights. What every version has guarded is the same: no card
    # carries space it did not ask for. verify_captions asks the rest.
    check("...each caption is there at rest, and no card has space under it it did not ask for",
          _card2["capsAtRest"] == _card2["captioned"] and _card2["deadSpace"] <= 2,
          f"{_card2['capsAtRest']} of {_card2['captioned']} captions showing at rest, "
          f"{_card2['deadSpace']}px under the last part of the emptiest card \u2014 a "
          f"stretched grid row hands the neighbour's height to a card with less in it")
    check("...and no head carries a caption mark: the \u2261 went on the posting mock",
          _card2["capMarks"] == 0,
          f"{_card2['capMarks']} caption marks \u2014 the caption is read where it is "
          f"now, under the drawing, and a card with nothing to say draws nothing")
    check("...and the anonymous avatar is the Skribl star on the accent blend",
          _card2["anonStar"] and "135deg" in _card2["anonBg"]
          and "124, 92, 255" in _card2["anonBg"],
          f"star={_card2['anonStar']} bg={_card2['anonBg'][:80]!r} \u2014 drawn as "
          f"SVG, not typed as U+1F7CD, which is tofu on most phones")

    _evil = _pa.evaluate("""() => {
        const a = [...document.querySelectorAll('.tauth')]
                    .find(x => (x.textContent || '').indexOf('clicky') >= 0);
        return { found: !!a, tag: a ? a.tagName : null,
                 href: a ? (a.getAttribute('href') || '') : '' }; }""")
    check("a javascript: author URL never becomes an href",
          _evil["found"] and _evil["tag"] == "DIV" and not _evil["href"],
          f"{_evil} — the name still renders, as plain text; only the link is refused")

    # THE CAPTION, OVER THE DRAWING. Asserted by PAINT and geometry, not by
    # the class alone: `opacity` is what hides it (the text stays in the
    # accessibility tree), so "hidden" here means a computed opacity of 0.
    # THE CAPTION IS UNDER THE DRAWING, TWO LINES AT REST (after v329). Four
    # designs have now stood here and each assertion below is the PREVIOUS one
    # inverted, which is the honest way to retire a row:
    #
    #   v307  a scrim OVER the drawing, revealed on hover. Asserted that the
    #         text stayed in the accessibility tree at all times, which is why
    #         the scrim used `opacity` and never `display`.
    #   v308  text under the title, clamped to two lines, "Show more" beneath
    #         it. Asserted the clamp was exactly two lines and that the word
    #         appeared only where the clamp actually bit.
    #   v310  closed to ZERO at rest, opened by a mark in the head, so every
    #         card was one height ("there has to be a way for the cards to be
    #         the same size with no weird space at the bottom").
    #   now   under the DRAWING, two lines at rest and a "more" beneath them
    #         where they run longer; the head's mark has gone. The owner's
    #         call on the posting mock, knowing two cards side by side can
    #         then end at different heights (no card is stretched: the census
    #         above asks that). verify_captions asks the rest: the glide, the
    #         width a caption is asked again at, Reduce Motion.
    #
    # WHAT EVERY VERSION HAS PROTECTED IS THE SAME THING, and it is the only
    # claim that carries across: the description must be reachable. A clamp
    # keeps it reachable by never hiding it, and a "more" opens the rest.
    # SETTLED, NOT SAMPLED THE INSTANT THE CLASS CHANGES: the box glides
    # between the two heights, so a read in the frame of the click sees the
    # start of the movement. A probe that depends on a jump is a probe that
    # fails the moment the jump is fixed.
    _cap = _pa.evaluate("""() => new Promise(resolve => {
        const t = [...document.querySelectorAll('.tile')];
        const one = t[0];
        const cap = one && one.querySelector('.tcap');
        const st = one && one.querySelector('.tileStage');
        const btn = one && one.querySelector('.tcapMore');
        if (!cap || !st || !btn) { resolve({ missing: true }); return; }
        const h = e => Math.round(e.getBoundingClientRect().height);
        const cs = getComputedStyle(cap);
        const lines = () => (cap.getBoundingClientRect().height - parseFloat(cs.paddingTop)
                             - parseFloat(cs.paddingBottom)) / parseFloat(cs.lineHeight);
        const restCard = h(one), restLines = lines(), moreShown = !btn.hidden;
        const restWord = (btn.textContent || '').trim();
        btn.click();
        setTimeout(() => {
          const openCard = h(one), openLines = lines();
          const expanded = btn.getAttribute('aria-expanded');
          const word = (btn.textContent || '').trim();
          const openName = btn.getAttribute('aria-label') || '';
          btn.click();
          setTimeout(() => resolve({
            text: cap.textContent,
            /* the words go BELOW the drawing, so opening does not shove the
               picture down the page under the reader */
            belowStage: cap.getBoundingClientRect().top
                        >= st.getBoundingClientRect().bottom - 1,
            belowWords: btn.getBoundingClientRect().top >= cap.getBoundingClientRect().bottom - 8,
            inHead: !!btn.closest('.thead'),
            restWord: restWord, word: word, moreShown: moreShown,
            name: openName, backName: btn.getAttribute('aria-label') || '',
            boxH: Math.round(btn.getBoundingClientRect().height),
            restCard: restCard, openCard: openCard,
            restLines: +restLines.toFixed(2), openLines: +openLines.toFixed(2),
            backLines: +lines().toFixed(2), backCard: h(one), expanded: expanded,
            backWord: (btn.textContent || '').trim() }), 450);
        }, 450);
      })""")
    check("the caption sits below the drawing at rest, and its 'more' under the words, not in the head",
          not _cap.get("missing") and _cap["belowStage"] and _cap["belowWords"] and not _cap["inHead"]
          and _cap["moreShown"],
          f"{_cap} \u2014 opening it ABOVE the picture would push the drawing "
          f"down the page under the reader's cursor")
    check("...two lines at rest; 'more' opens the rest, and 'less' puts it back as it was",
          not _cap.get("missing") and 1.9 <= _cap["restLines"] <= 2.05
          and _cap["openLines"] > 2.5 and _cap["openCard"] > _cap["restCard"]
          and _cap["backCard"] == _cap["restCard"] and _cap["backLines"] == _cap["restLines"],
          f"{_cap} \u2014 the v310 row asked for zero at rest; the caption is "
          f"where people look now, and a clamp hides lines, never the words")
    check("...and 'more' says which state it is in, and is a control to a finger",
          not _cap.get("missing") and _cap["expanded"] == "true" and _cap["word"] == "less"
          and _cap["backWord"] == "more" and "less" in _cap["name"] and "more" in _cap["backName"]
          and _cap["boxH"] >= 44,
          f"{_cap} \u2014 aria-expanded is what a screen reader reads off a "
          f"disclosure, its name holds the word it shows (read open, then shut), and its box is 44")
    check("...and it is the WORD again, under the sentence",
          not _cap.get("missing") and _cap["restWord"] == "more" and _cap["backWord"] == "more",
          f"word={_cap.get('backWord')!r} \u2014 the v310 row asserted a glyph, and "
          f"was right for a mark in a fact run beside a pen and a book; under the "
          f"sentence it opens, the word is the control, as the v308 row said")

    # THE NAME IS NEVER APPROXIMATE. A clipped handle still reads as a handle;
    # a clipped display name reads as a different person. Measured at 390,
    # which is where the head's row is genuinely full, and on the card that
    # ALSO carries a caption and its expander -- the crowded case, not the
    # roomy one.
    _pa.set_viewport_size({"width": 390, "height": 900})
    _pa.wait_for_timeout(400)
    _narrow = _pa.evaluate("""() => {
        const t = document.querySelector('.tile');
        const dn = t.querySelector('.tdn'), un = t.querySelector('.tun');
        const plays = t.querySelector('.plays');
        const head = t.querySelector('.thead');
        return { w: window.innerWidth,
                 dnCut: dn.scrollWidth > dn.clientWidth + 1,
                 dnText: dn.textContent,
                 unThere: !!un,
                 unShown: !!(un && getComputedStyle(un).display !== 'none'),
                 plays: plays ? getComputedStyle(plays).display : 'absent',
                 slack: Math.round(head.getBoundingClientRect().width)
                        - [...head.children].reduce((a, e) =>
                            a + e.getBoundingClientRect().width, 0) }; }""")
    check("at 390 the display name is not ellipsised",
          _narrow["w"] == 390 and _narrow["dnCut"] is False,
          f"{_narrow} \u2014 `margin-left: auto` on the time ate the free space "
          f"before the name could have it, and this said 'Mr\u2026'")
    # THE TIER CHANGED HANDS IN v311, AND THIS ASSERTION MOVED WITH IT rather
    # than being deleted. It used to read "...because the COUNT stood down",
    # pinning the v310 arrangement where the play count was hidden below 560
    # to buy the name its room. The count is the thing a gallery is for and it
    # is back at every width; what stands down now is the HANDLE, which is
    # redundant beside a name and an avatar. The claim is unchanged in shape --
    # the row fits because something yielded, not because it was roomy -- so
    # the assertion still goes red if the next change quietly takes the slack
    # from the name again.
    check("...because the HANDLE stood down, not because the head had room to spare",
          _narrow["plays"] != "none" and _narrow["unShown"] is False,
          f"{_narrow} \u2014 the count must be showing at 390 (it is what a "
          f"gallery is for) and the handle must not; if both fit, this tier is "
          f"not doing anything and the next long name will clip again")
    _pa.set_viewport_size({"width": 1100, "height": 1000})
    _pa.wait_for_timeout(300)

    # ---- THE CARD AS IT READS ON THE DEPLOYED SITE ------------------------
    #
    # Eight findings, and the four below are the ones a card at rest can be
    # asked about. The rate control and the full-screen band are driven in the
    # immersive section at the foot of this file, where a stage is already the
    # whole display.

    # A GLYPH WITH A viewBox AND NO SIZE FILLS WHAT CONTAINS IT, which was
    # the entire defect: `.tileMore svg` had been capped at 16px since it was
    # written and its twin in the same head never was, so the description mark
    # painted a 44px bubble beside a 16px ellipsis ("the enormous chat
    # bubble"). The two were measured against EACH OTHER. The description mark
    # has gone with the caption's move under the drawing (after v329), so the
    # pair is one now, and what is left to ask is the property itself: a small
    # glyph centred in the 44 a finger needs.
    _marks = _pa.evaluate("""() => {
        const t = document.querySelector('.tile');
        const more = t.querySelector('.tileMore');
        if (!more) return { missing: true };
        const box = e => { const r = e.getBoundingClientRect();
                           return [Math.round(r.width), Math.round(r.height)]; };
        return { moreBtn: box(more), moreGlyph: box(more.querySelector('svg')),
                 capMark: !!t.querySelector('.tileCapBtn') }; }""")
    check("the overflow mark is a 16px glyph, and the description mark beside it has gone",
          not _marks.get("missing") and _marks["moreGlyph"] == [16, 16] and not _marks["capMark"],
          f"{_marks} \u2014 an svg with a viewBox and no size draws itself at the "
          f"full size of its box")
    check("...inside a box that is still the 44 a finger needs",
          not _marks.get("missing") and _marks["moreBtn"] == [44, 44],
          f"{_marks} \u2014 capping the glyph must not cap the target: the three "
          f"touch rules are only satisfiable by a 44px box with a small glyph "
          f"centred in it")

    # OPENING ONE CARD'S DESCRIPTION MUST NOT GROW THE CARD BESIDE IT. A grid
    # row stretches every item to its tallest, so the dead space the accordion
    # was built to remove was simply handed to the neighbour ("it accordioned
    # open and it opened the card next to it"). Asked the same way of the
    # caption's "more" now: the press that opens it is the caption's own.
    #
    # ASSERTED AS THE BEHAVIOUR AND NOT AS `align-items`, because the value
    # that produces the bug is the INITIAL one: a check reading `normal` and
    # complaining would be a check nobody could have written before seeing the
    # screenshot, and a check reading `start` would pass the day somebody
    # gives the row a height some other way.
    _rowmate = _pa.evaluate("""() => new Promise(resolve => {
        const t = [...document.querySelectorAll('.tile')];
        if (t.length < 2) { resolve({ missing: true }); return; }
        const h = e => Math.round(e.getBoundingClientRect().height);
        const a = t[0], b = t[1];
        /* the two share a grid row only if they share a top edge */
        const sameRow = Math.abs(a.getBoundingClientRect().top
                               - b.getBoundingClientRect().top) < 2;
        const btn = a.querySelector('.tcapMore');
        if (!btn || btn.hidden) { resolve({ missing: true }); return; }
        const shutA = h(a), shutB = h(b);
        btn.click();
        /* SETTLED. The caption eases in both directions, so a height read in
           the same frame as the click is the height it is leaving. */
        setTimeout(() => {
          const openA = h(a), openB = h(b);
          btn.click();
          setTimeout(() => resolve({ sameRow: sameRow, shutA: shutA, shutB: shutB,
            openA: openA, openB: openB,
            grewA: openA - shutA, grewB: openB - shutB,
            backA: h(a) }), 450);
        }, 450);
      })""")
    check("opening a description grows THAT card",
          not _rowmate.get("missing") and _rowmate["sameRow"]
          and _rowmate["grewA"] > 10 and _rowmate["backA"] == _rowmate["shutA"],
          f"{_rowmate} \u2014 without this the row below is measuring an "
          f"accordion that never opened, and would pass on a dead toggle")
    check("...and leaves the card beside it exactly the height it was",
          not _rowmate.get("missing") and _rowmate["grewB"] == 0,
          f"{_rowmate} \u2014 a stretched grid row gave the neighbour the height "
          f"and none of the words, which is the empty space under the drawing "
          f"no card may carry")

    # AND THE SHUT IS AS SMOOTH AS THE OPEN. Under the v310 accordion the close
    # flipped `content-visibility` to hidden at once and an empty box eased
    # down; the first draft of this row went green on exactly that, watching
    # padding ease. The same trap stands for a clamp: put the two-line clamp
    # back at the START of the close and the words below the second line
    # vanish in one frame, while the box goes on easing with nothing in it.
    #
    # Two things are asked, and an empty box can answer neither:
    #   one frame into the close the box is still most of the way open, so it
    #     is easing and not jumping
    #   and the words are still whole in it (no clamp yet), which is the
    #     mechanism: gallery.js keeps the paragraph open while it shrinks and
    #     clamps it when it lands
    _shut = _pa.evaluate("""() => new Promise(resolve => {
        const t = document.querySelector('.tile');
        const cap = t.querySelector('.tcap');
        const btn = t.querySelector('.tcapMore');
        if (!cap || !btn || btn.hidden) { resolve({ missing: true }); return; }
        const h = () => Math.round(cap.getBoundingClientRect().height);
        const rest = h();
        btn.click();                         /* open */
        setTimeout(() => {
          const open = h();
          btn.click();                       /* and shut, watched */
          /* ON THE FRAME AFTER, not on a timer. Two rAFs because the first
             is the frame the transition starts on. */
          requestAnimationFrame(() => requestAnimationFrame(() => {
            /* asked of the clamp itself: Chromium reports a clamped box's
               display as flow-root, so a probe of the display could not go red */
            const early = h(), whole = getComputedStyle(cap).webkitLineClamp === 'none';
            setTimeout(() => resolve({ rest: rest, open: open,
              early: early, whole: whole, settled: h() }), 400);
          }));
        }, 450);
      })""")
    _pa.wait_for_timeout(900)
    check("closing a caption takes the words down with it, gradually",
          not _shut.get("missing") and _shut["open"] > _shut["rest"] + 20
          and _shut["early"] > _shut["rest"] + 10 and _shut["settled"] == _shut["rest"],
          f"{_shut} \u2014 a first frame at or near the two lines means the close "
          f"jumped there, and what follows is a box with nothing left to ease")
    check("...because the words stay whole in the box until it lands",
          not _shut.get("missing") and _shut["whole"] is True,
          f"{_shut} \u2014 clamped at the start of the close, the lines below the "
          f"second vanish in one frame and the box eases down empty")

    # THE CARD'S OTHER BUTTONS SAY NOTHING ABOUT THE DRAWING. `:focus-within`
    # on the card matched the whole card, and a button keeps focus after a
    # click -- so reading the description raised the transport, and closing it
    # could not lower it, because that peek is the sticky kind with no timer
    # behind it ("when I reclicked the bubble, it closed - but it left the
    # controls still on screen"). The bubble was the head's caption mark; the
    # caption's "more" under the drawing is asked the same now.
    #
    # OPACITY AND NOT A CLASS: the bar is in the DOM at every moment by design,
    # so what is being asked is whether it is PAINTED.
    _reveal = _pa.evaluate("""() => new Promise(resolve => {
        const t = document.querySelector('.tile');
        const bar = t.querySelector('.skfull-card');
        const cap = t.querySelector('.tcapMore');
        const more = t.querySelector('.tileMore');
        const inStage = t.querySelector('.tileStage .skfull-card .skfull-play');
        if (!bar || !cap || !more || !inStage) { resolve({ missing: true }); return; }
        /* SETTLED, and this probe had to learn it the hard way: the bar eases
           its opacity over 180ms, so reading the value in the same frame as
           the focus() returns whatever it was BEFORE -- which for the two
           head buttons is the answer the row wants, and would be the answer
           it got on a broken tree too. An instrument that cannot go red is
           not an instrument. */
        const o = () => getComputedStyle(bar).opacity;
        const seen = {};
        const step = (el, key, next) => {
          el.focus();
          setTimeout(() => { seen[key] = o(); el.blur();
                             setTimeout(next, 260); }, 260);
        };
        step(cap, 'cap', () => step(more, 'more',
             () => step(inStage, 'stage', () => resolve(seen))));
      })""")
    check("focus on the caption's more or the overflow leaves the transport where it was",
          not _reveal.get("missing") and _reveal["cap"] == "0"
          and _reveal["more"] == "0",
          f"{_reveal} \u2014 the caption's more and the overflow trigger are off "
          f"the stage; neither is a control of the drawing, and a card-wide "
          f"`:focus-within` could not tell the difference")
    check("...and focus inside the stage still summons it",
          not _reveal.get("missing") and _reveal["stage"] == "1",
          f"{_reveal} \u2014 scoping the reveal must not take the bar away from a "
          f"keyboard: a transport that cannot be tabbed to is a transport a "
          f"keyboard does not have")

    # AND THE PROBE PUTS THE CARD BACK, which is not housekeeping but the
    # assertion it looks like housekeeping for. Focusing into the stage above
    # summoned the transport on purpose; the blur that follows starts the 2.6s
    # recede rather than hiding it at once, because a bar that vanishes the
    # instant focus moves is a bar a keyboard cannot use. Waiting it out and
    # then asking is both the tidy-up and the pin -- and without the tidy-up
    # the footer census three screens down reads a card that is still lit and
    # reports a permanently visible transport that is not there. (A probe that
    # leaves state behind has broken three other sections of this suite before.)
    _recede = _until(_pa, """() => {
        const bar = document.querySelector('.tile .skfull-card');
        return bar ? getComputedStyle(bar).opacity : null; }""", "v === '0'")
    check("the transport recedes on its own once nothing is using it",
          _recede == "0",
          f"opacity {_recede!r} \u2014 the touch reveal is on a timer so the "
          f"drawing gets the card back; a reveal with no way down is a card "
          f"that is lit from its first tap to its last")

    # THE TWO PAGES WEAR THE LOCKUP THE SAME WAY. The gallery's is an <a>
    # (it is the way back to the editor) and the library's is a <div>, so an
    # unstyled anchor put a browser underline under the word GALLERY and
    # nothing under LIBRARY -- two pages of one product, differing in the one
    # element that says which product it is ("get rid of the underlined
    # GALLERY (LIBRARY is also not underlined)").
    #
    # `text-decoration-line` and not the shorthand: the shorthand resolves to
    # a string carrying the colour and style too, which move with the theme.
    # The page's word beside the mark is gone since v324 (owner: the heading
    # under it already says it); the link is still asked for its underline.
    _brand = _pa.evaluate("""() => {
        const b = document.querySelector('.brand');
        if (!b) return { missing: true };
        return { brand: getComputedStyle(b).textDecorationLine, word: !!b.querySelector('.tag') }; }""")
    check("the wordmark carries no underline, and no word beside the mark repeats the heading",
          not _brand.get("missing") and _brand["brand"] == "none" and not _brand["word"],
          f"{_brand} \u2014 an <a> with no `text-decoration` is underlined by the "
          f"browser, and the library's lockup is a <div> that never was")

    # THE CARD'S MENU IS THE MENU THIS PRODUCT ALREADY HAS. The first cut
    # invented its own -- no glyphs, 8px corners, flush text -- so somebody who
    # had met the editor's menu met a different one here ("should have icons
    # and use the same styling as all the menus. although report could be a red
    # flag").
    #
    # MEASURED AGAINST styles.css's OWN NUMBERS, which are the definition of
    # "the same styling": an 18px leading glyph, 12px between glyph and words,
    # 44px rows. This page does not load that sheet (it is the editor's, and
    # six thousand lines of it), so the values are matched rather than shared
    # and this row is what keeps the two from drifting apart silently.
    _menu = _pa.evaluate("""() => {
        const t = document.querySelector('.tile');
        const more = t && t.querySelector('.tileMore');
        if (!more) return { missing: true };
        more.click();
        const items = [...document.querySelectorAll('.cardMenu .cmItem')];
        if (!items.length) return { missing: true };
        const rep = document.querySelector('.cardMenu .cmReport');
        const plain = items.find(i => i !== rep);
        const cs = e => getComputedStyle(e);
        const out = {
          items: items.length,
          withGlyph: items.filter(i => !!i.querySelector('svg')).length,
          glyph: (() => { const g = items[0].querySelector('svg');
                   const r = g.getBoundingClientRect();
                   return [Math.round(r.width), Math.round(r.height)]; })(),
          display: cs(items[0]).display,
          gap: cs(items[0]).columnGap,
          row: Math.round(items[0].getBoundingClientRect().height),
          reportColour: rep ? cs(rep).color : null,
          plainColour: plain ? cs(plain).color : null,
          reportGlyphColour: rep && rep.querySelector('svg')
                             ? cs(rep.querySelector('svg')).color : null,
        };
        more.click();
        return out; }""")
    check("every row on the card menu carries a glyph, at the size the app uses",
          not _menu.get("missing") and _menu["items"] >= 3
          and _menu["withGlyph"] == _menu["items"] and _menu["glyph"] == [18, 18],
          f"{_menu} \u2014 18px and 12px are styles.css's `.menu-item` numbers; "
          f"matched rather than imported, because this page does not load the "
          f"editor's sheet and should not start")
    check("...laid out the way that menu lays a row out",
          not _menu.get("missing") and _menu["display"] == "flex"
          and _menu["gap"] == "12px" and _menu["row"] >= 44,
          f"{_menu} \u2014 a row under 44 is a row a finger misses, and this menu "
          f"opens on a phone")
    check("...and Report is the one row that looks like it acts on someone else",
          not _menu.get("missing")
          and _menu["reportColour"] != _menu["plainColour"]
          and _menu["reportGlyphColour"] == _menu["reportColour"],
          f"{_menu} \u2014 the glyph has to take the colour too, or the row reads "
          f"as a red word with somebody else's icon beside it")

    # THE DRAWING IS MATTED. Edge to edge is how a post carries a photograph,
    # which has no frame of its own; this component draws its own border and
    # corner, so flush put that border one pixel inside the card's on the same
    # radius -- invisible at the aspects that letterbox and not at the one that
    # fills the box ("canvas borders hit card border and it's weird looking").
    # Every tile, because the finding was about the ONE card in a grid whose
    # drawing happened to match the stage.
    _mat = _pa.evaluate("""() => {
        const out = { tiles: 0, worst: 999 };
        document.querySelectorAll('.tile').forEach(t => {
          const s = t.querySelector('.tileStage');
          if (!s) return;
          const a = t.getBoundingClientRect(), b = s.getBoundingClientRect();
          out.tiles++;
          out.worst = Math.min(out.worst, b.left - a.left, a.right - b.right,
                                          a.bottom - b.bottom);
        });
        out.worst = Math.round(out.worst);
        return out; }""")
    check("no card's drawing is flush with the card's own edge",
          _mat["tiles"] >= 2 and _mat["worst"] >= 8,
          f"{_mat} \u2014 measured on every tile and reported as the worst, "
          f"because the card that showed this was the one whose drawing "
          f"happened to fill its stage exactly")

    # ---- THE FOOTER IS THE FULL-SCREEN BAR AT CARD SIZE (v308) ------------
    # Direction B puts the transport under the drawing. Rather than write a
    # second one in gallery.js -- which would contradict lib/fullbar.js's
    # reason for existing within a day of it landing -- the card calls the
    # SAME builder with a different control list.
    #
    # ASSERTED AS "the same class of thing, configured differently": the
    # footer's controls carry the module's own `skfull-` names, so a card that
    # grew a hand-rolled transport would fail this even if it looked right.
    _foot = _pa.evaluate("""() => {
        const tiles = [...document.querySelectorAll('.tile')];
        const t = tiles[0];
        const f = t.querySelector('.skfull-card');
        if (!f) return { missing: true, withFoot: 0, tiles: tiles.length };
        const st = t.querySelector('.tileStage');
        const box = t.querySelector('.skribl-inline');
        return {
          tiles: tiles.length,
          withFoot: tiles.filter(x => x.querySelector('.skfull-card')).length,
          btns: [...f.querySelectorAll('.skfull-btn')].map(b => b.className.split(' ')[1]),
          track: !!f.querySelector('.skfull-track'),
          /* OVER the art's bottom edge, inside it, rather than under the
             whole card -- and only as far up as a control row needs. */
          overArt: !!(st && st.contains(f)
                      && f.getBoundingClientRect().bottom
                         <= st.getBoundingClientRect().bottom + 1
                      && f.getBoundingClientRect().height
                         < st.getBoundingClientRect().height * 0.5),
          restOpacity: getComputedStyle(f).opacity,
          /* present and reachable at rest even while unpainted: a bar built on
             first play cannot be tabbed to, announced, or counted */
          reachableAtRest: !!f.querySelector('.skfull-play'),
          bare: !!(box && box.classList.contains('is-bare')),
          ownDur: (() => { const d = t.querySelector('.skribl-inline-dur');
                           return d ? getComputedStyle(d).display : 'absent'; })(),
          /* the full-screen band must NOT be showing on a card */
          fullBars: [...t.querySelectorAll('.player-bar')].filter(x => x.getClientRects().length).length }; }""")
    # INVERTED IN v310, AND THE PREVIOUS FORM IS WHY. It read "under the
    # drawing" and pinned direction B's permanent footer row -- which the
    # owner's auditor asked to be rid of ("avoid showing a full media-player
    # toolbar at all times") and which then read as clutter across a
    # grid: "it reads as clutter". The bar is over the art's bottom edge now,
    # costs the card no height, and is UNPAINTED until somebody wants it.
    #
    # The claim that carries across both designs is the one kept here: every
    # card has a transport, it is the shared module's, and it is reachable.
    # What changed is where it sits and when you can see it.
    check("every card carries the transport, over the drawing's bottom edge",
          not _foot.get("missing") and _foot["withFoot"] == _foot["tiles"]
          and _foot["overArt"] and _foot["track"],
          f"{_foot} \u2014 overlaid, so the drawing gets the row's height back")
    check("...and it is invisible at rest, but present and reachable",
          not _foot.get("missing") and _foot["restOpacity"] == "0"
          and _foot["reachableAtRest"],
          f"opacity {_foot.get('restOpacity')}, play button present "
          f"{_foot.get('reachableAtRest')} \u2014 opacity and not display, because "
          f"a bar removed from the tree cannot be tabbed to or announced, and "
          f"one BUILT on first play cannot be either")
    check("...built by lib/fullbar.js, not hand-rolled beside it",
          not _foot.get("missing")
          and _foot["btns"] == ['skfull-play', 'skfull-loop', 'skfull-mute', 'skfull-full'],
          f"{_foot} \u2014 the `skfull-` names are the module's; a card that grew "
          f"its own transport would fail here even looking identical")
    check("...and the component's own chrome yields to it on a card too",
          not _foot.get("missing") and _foot["bare"]
          and _foot["ownDur"] in ("none", "absent"),
          f"{_foot} \u2014 two transports on one drawing is the defect, in a grid "
          f"as much as in full screen")

    # Counts each footer's own DOM rewrites over a window; see the rows that use it.
    PACE_JS = """(ms) => new Promise(res => {
        const foots = [...document.querySelectorAll('.tile .skfull-card')];
        const counts = foots.map(() => 0);
        const obs = foots.map((f, i) => {
          const o = new MutationObserver(recs => { counts[i] += recs.length ? 1 : 0; });
          o.observe(f, { subtree: true, childList: true,
                         attributes: true, characterData: true });
          return o; });
        setTimeout(() => {
          obs.forEach(o => o.disconnect());
          res({ tiles: foots.length,
                worst: counts.length ? Math.max.apply(null, counts) : 0,
                total: counts.reduce((a, b) => a + b, 0) }); }, ms); })"""
    # AN IDLE GRID IS NOT A RUNNING ONE, and this row is the reason the card's
    # loop paces itself. lib/fullbar.js follows the clock on a frame loop, which
    # is right for ONE bar over ONE drawing in full screen and wrong for a
    # gallery, where `running(true)` on every card meant a rAF per card
    # repainting the same 0:00 sixty times a second. The module's own comment
    # already said a hidden bar must not cost a frame; a visible-but-stopped
    # one costs the same and was not covered.
    #
    # MEASURED AS WORK DONE, not as which timer was used. Each sync() rewrites
    # the footer's glyphs, its fill width and its clock, so a MutationObserver
    # over the footers counts syncs directly and does not care whether the next
    # beat came from rAF or setTimeout — a later rewrite that keeps rAF but
    # skips the writes would still be cheap, and should still pass.
    PACE_MS = 800
    _pace = _pa.evaluate(PACE_JS, PACE_MS)
    _budget = max(2, round(PACE_MS / 250.0) + 2)
    check("a grid of stopped cards paces its bars instead of running them",
          _pace["tiles"] > 0 and _pace["worst"] <= _budget,
          f"busiest footer rewrote itself {_pace['worst']} times in {PACE_MS} ms "
          f"across {_pace['tiles']} cards (budget {_budget}) — a frame loop is "
          f"~{round(PACE_MS * 0.06)} and is what this row exists to catch")
    # NOT "it wrote something", WHICH IS THE PROXY THIS ROW USED TO TRUST.
    # It counted DOM rewrites as evidence the bar was still following the
    # clock -- and the comment above it already foresaw the flaw: "a later
    # rewrite that keeps rAF but skips the writes would still be cheap, and
    # should still pass." v311 is that rewrite. `sync()` now compares before
    # it assigns, because writing unconditionally on a frame loop was tearing
    # the buttons apart under the pointer and eating clicks. A stopped bar and
    # a bar with nothing to change look identical through a MutationObserver.
    #
    # So ask the question the row actually means: change something the bar
    # REFLECTS, and see whether it notices. Sound is the page-wide fact the
    # original note names, and the mute control is where it lands.
    _resp = _pa.evaluate("""async () => {
        const f = document.querySelector('.tile .skfull-card');
        const m = f && f.querySelector('.skfull-mute');
        const SI = window.SkriblInline;
        if (!f || !m || !SI) return { missing: true };
        const before = m.innerHTML;
        SI.setSoundOn(!SI.soundOn());
        await new Promise(r => setTimeout(r, 600));
        const after = m.innerHTML;
        SI.setSoundOn(!SI.soundOn());
        await new Promise(r => setTimeout(r, 600));
        return { changed: before !== after, restored: m.innerHTML === before };
    }""")
    check("...and they are still following it, not stopped dead",
          _resp.get("changed") is True and _resp.get("restored") is True,
          f"{_resp!r} — the bar must still notice another post claiming the "
          f"page's sound; a bar that never syncs would pass the row above "
          f"trivially, and this is the fact it would miss")

    # WHERE THE POSTER IS PAINTED, scanned rather than read off its rect --
    # `clip-path` is the one property that makes a rect a lie by construction,
    # so getBoundingClientRect() reports the whole card whatever is visible.
    # elementFromPoint answers what is actually hit, and a clipped region does
    # not hit. Walk the box's centre row and centre column for the first and
    # last point that lands on the poster.
    FRAME_JS = """() => {
        /* THE FIRST TILE THAT KNOWS ITS SIZE, not simply the first tile. The
           grid also carries posts whose payload never said -- the suite posts
           one deliberately -- and those keep the band crop by design, so
           measuring tile 0 blindly measures whichever fixture happens to be
           newest. (It did: the unsized fixture landed first and reddened these
           rows, which is the known-bad case arriving for free.) */
        const tiles = [...document.querySelectorAll('.tile')];
        const n = tiles.findIndex(x => x.querySelector('[data-skribl-w]'));
        const t = tiles[n < 0 ? 0 : n];
        const box = t.querySelector('.skribl-inline');
        const r = box.getBoundingClientRect();
        const cy = Math.round(r.top + r.height / 2);
        const cx = Math.round(r.left + r.width / 2);
        const on = (x, y) => { const e = document.elementFromPoint(x, y);
          return !!(e && e.classList.contains('skribl-inline-poster')); };
        let l = null, rr = null, tp = null, bt = null;
        for (let x = Math.ceil(r.left); x < r.right; x++) if (on(x, cy)) { l = x; break; }
        for (let x = Math.floor(r.right) - 1; x >= r.left; x--) if (on(x, cy)) { rr = x; break; }
        for (let y = Math.ceil(r.top); y < r.bottom; y++) if (on(cx, y)) { tp = y; break; }
        for (let y = Math.floor(r.bottom) - 1; y >= r.top; y--) if (on(cx, y)) { bt = y; break; }
        return { n: n, w: box.getAttribute('data-skribl-w'),
                 h: box.getAttribute('data-skribl-h'),
                 box: [Math.round(r.width), Math.round(r.height)],
                 painted: l === null ? null
                   : [l - Math.round(r.left), tp - Math.round(r.top),
                      rr - l + 1, bt - tp + 1] }; }"""

    CANVAS_JS = """(n) => {
        const t = document.querySelectorAll('.tile')[n];
        const box = t.querySelector('.skribl-inline');
        const cv = t.querySelector('.skribl-inline-canvas');
        const br = box.getBoundingClientRect(), cr = cv.getBoundingClientRect();
        return { hidden: cv.hasAttribute('hidden'),
                 rect: [Math.round(cr.left - br.left), Math.round(cr.top - br.top),
                        Math.round(cr.width), Math.round(cr.height)] }; }"""

    # The idle play cue, read three ways at once; see the rows that use it.
    CUE_JS = """() => {
        const t = document.querySelector('.tile');
        const box = t && t.querySelector('.skribl-inline');
        const veil = t && t.querySelector('.skribl-inline-veil');
        const disc = t && t.querySelector('.skribl-inline-play');
        if (!box || !veil || !disc) return { missing: true };
        const r = disc.getBoundingClientRect();
        const cx = Math.round(r.left + r.width / 2);
        const cy = Math.round(r.top + r.height / 2);
        const hit = document.elementFromPoint(cx, cy);
        return {
          shownVeil: getComputedStyle(veil).display,
          shownDisc: getComputedStyle(disc).display,
          opacity: +getComputedStyle(veil).opacity,
          w: Math.round(r.width), h: Math.round(r.height),
          playing: box.classList.contains('is-playing'),
          bare: box.classList.contains('is-bare'),
          underIt: !!(hit && box.contains(hit)) }; }"""
    # AND THE DRAWING STILL SAYS IT MOVES. `is-bare` means the host supplies
    # the TRANSPORT; it briefly meant the host supplies the idle veil too, and
    # the veil is not a control -- it is the wash and the play triangle that
    # tell a person a still picture is a recording. The first screenshot of
    # direction B was 24 black rectangles under 24 neat footers.
    #
    # NOT ASSERTED FROM THE RECT ALONE (a rect is not a paint, and this tree
    # has been fooled by one before). The veil is pointer-events: none, so
    # elementFromPoint cannot return it and cannot be the whole instrument
    # either. Three facts together: the disc is DISPLAYED, the veil is not
    # transparent, and the point it is drawn at is inside this tile's own
    # player rather than behind the footer or the next card.
    _cue = _pa.evaluate(CUE_JS)
    check("an idle card still shows the play cue over the drawing",
          not _cue.get("missing") and _cue["shownVeil"] != "none"
          and _cue["shownDisc"] != "none" and _cue["opacity"] > 0.5
          and _cue["w"] >= 40 and _cue["h"] >= 40 and _cue["underIt"],
          f"{_cue} — `is-bare` takes the buttons, never the affordance: "
          f"without it a card is a black rectangle that looks broken")
    check("...and it is the BARE card being measured, not a card without one",
          not _cue.get("missing") and _cue["bare"] and not _cue["playing"],
          f"{_cue} — a card that never went bare would pass the row above "
          f"while saying nothing about the class that hid the veil")

    # ---- THE IDLE POSTER IS THE DRAWING, NOT THE CARD AROUND IT (v309) ----
    #
    # A tile shows the share card until somebody presses play, and the card
    # CONTAINS the drawing: a 4:3 drawing sits in a 656px picture in the middle
    # of a 1200px card, so the old band crop left 110px of card ground and the
    # card's own plate border on each side. A picture inside a frame inside a
    # card, on every tile ("fix the share card bands too").
    #
    # ASSERTED AS AGREEMENT WITH THE CANVAS, not against remembered numbers.
    # The claim worth pinning is not "the poster is 284px wide", which changes
    # with the column width; it is that the poster lands where the drawing will
    # -- so the measurement is taken twice on the same tile, idle and playing,
    # and the two are compared. A band crop fails this by a mile: it paints the
    # full width of the box.
    _frame = _pa.evaluate(FRAME_JS)
    check("the tile knows the drawing's size, so there is something to frame",
          _frame["w"] and _frame["h"],
          f"{_frame} \u2014 without data-skribl-w/h the component keeps the band "
          f"crop, and every row below would be measuring the old behaviour")
    _pa.evaluate("(n) => document.querySelectorAll('.tile')[n]"
                 ".querySelector('.skfull-play').click()", _frame["n"])
    # The canvas is up once the lazy fetch lands -- a state, not 1200ms.
    _cv = _until(_pa, CANVAS_JS, "!v.hidden && v.rect[2] > 0 && v.rect[3] > 0",
                 arg=_frame["n"])
    check("...and the canvas is up, so there is something to compare it to",
          not _cv["hidden"] and _cv["rect"][2] > 0 and _cv["rect"][3] > 0,
          f"{_cv} \u2014 a hidden canvas has a zero rect and everything agrees "
          f"with nothing")
    _dev = ([abs(a - b) for a, b in zip(_frame["painted"], _cv["rect"])]
            if _frame["painted"] else None)
    # The tolerance is the PLATE: fitPoster insets the clip by PLATE_LW so the
    # card's accent hairline does not survive into the tile, which costs the
    # drawing its outermost card pixel on each edge. At tile size that is 2-3
    # device pixels, and it is the only difference there should be.
    check("the idle poster is painted where the drawing will be, not where the card is",
          _frame["painted"] and _dev and max(_dev) <= 6,
          f"poster painted {_frame['painted']} against canvas {_cv['rect']}, "
          f"worst edge off by {max(_dev) if _dev else 'n/a'}px \u2014 the band crop "
          f"paints the whole box width and fails this by ~{_frame['box'][0] - _cv['rect'][2]}px")
    # PUT THE TILE BACK. The rows above had to press play to have a canvas to
    # compare against, and the block below presses play itself and asserts the
    # result is 'playing' -- on a tile already running, that click is a pause.
    _pa.evaluate("""(n) => { const t = document.querySelectorAll('.tile')[n];
        const pl = (t.querySelector('.skribl-inline') || {})._skriblInline;
        if (pl) { pl.pause(); pl.seek(0); } }""", _frame["n"])
    _pa.wait_for_timeout(300)

    # THE CARD'S FOOTER DRIVES THE PLAYER, the same way the full-screen bar
    # does and for the same reason: a control that keeps its own state lies
    # the moment anything else moves the thing it is about.
    _pa.evaluate("() => document.querySelector('.tile .skfull-play').click()")
    _pa.wait_for_timeout(700)
    _fdrive = _pa.evaluate("""() => {
        const t = document.querySelector('.tile');
        const pl = (t.querySelector('.skribl-inline') || {})._skriblInline;
        const f = t.querySelector('.skfull-card');
        if (!pl) return { noPlayer: true };
        const st = pl.state();
        const loopBefore = pl.looping();
        const lb = f.querySelector('.skfull-loop');
        const look = () => { const c = getComputedStyle(lb); return c.backgroundColor + ' ' + c.color; };
        const lookBefore = look();
        lb.click();
        return { state: st.state, loaded: st.loaded, played: st.elapsedMs > 0,
                 loopBefore: loopBefore, loopAfter: pl.looping(),
                 lookBefore: lookBefore, lookAfter: look(),
                 lit: lb.classList.contains('on') }; }""")
    check("pressing play on a card plays THAT card's drawing",
          not _fdrive.get("noPlayer") and (_fdrive["state"] == "playing" or _fdrive.get("played"))
          and _fdrive["loaded"],
          f"{_fdrive} \u2014 the footer holds no state of its own; it asks the "
          f"player, which is what keeps it honest when a replay ends by itself")
    check("...and repeat reads what is true of the player",
          not _fdrive.get("noPlayer")
          and _fdrive["loopAfter"] != _fdrive["loopBefore"]
          and _fdrive["lit"] == _fdrive["loopAfter"], str(_fdrive))
    # ...AND LOOKS IT. The class was right all along; the PAINT was not:
    # `.skfull-loop.on` sat above `.skfull-card .skfull-btn`, tied it and lost,
    # so on every card Loop was on and drew exactly like off. Asked of the
    # computed ground and ink, which is what a person sees.
    check("...and on a card, lit Repeat LOOKS different from unlit",
          not _fdrive.get("noPlayer") and _fdrive["lookBefore"] != _fdrive["lookAfter"],
          f"{_fdrive.get('lookBefore')} lit vs {_fdrive.get('lookAfter')} unlit")

    # A CAPTION A READER CANNOT GET TO IS WORSE THAN ONE THAT TAKES A HOVER,
    # and that was the whole argument for `opacity` over `display` when this
    # was a scrim. A line clamp keeps it: the text is in the tree whole, and
    # a reader that does not paint is not affected by a limit on lines.
    _a11ycap = _pa.evaluate("""() => {
        const cap = document.querySelector('.tile .tcap');
        const cs = getComputedStyle(cap);
        return { display: cs.display, visibility: cs.visibility,
                 hidden: cap.hasAttribute('hidden'),
                 chars: (cap.textContent || '').length }; }""")
    check("the clamped caption is still the WHOLE text a screen reader reaches",
          _a11ycap["display"] != "none" and _a11ycap["visibility"] != "hidden"
          and not _a11ycap["hidden"]
          and _a11ycap["chars"] == len('a description long enough to need more than two lines on a card this wide, so that the clamp has something to fold and the toggle has something to unfold, which a one-line caption cannot show'),
          f"{_a11ycap} \u2014 a clamp hides lines, never characters; truncating the"
          f" TEXT would read as a shorter description rather than a folded one")

    _pa.close()
    _ba.close()


# ---------------------------------------------------------------------------
# FULL SIZE ON A PHONE (v308)
#
# WHAT IS SIMULATED AND WHY IT HAS TO BE. iOS Safari implements the Fullscreen
# API for `<video>` and nothing else, and this page did the right thing with
# that answer -- it hid the control, on the rule that a button which cannot
# work should not be on screen. The result was the owner's "i am not seeing
# full screen on gallery or library on iphone": the device where a drawing is
# smallest was the device with no way to make it bigger.
#
# The harness browser HAS the API, so the phone's case is unreachable without
# taking it away. The init script removes exactly what lib/immersive.js probes
# -- both `*fullscreenEnabled` flags and both request methods -- before any
# page script runs. That is the real fork, not an approximation of it.
print("\nGALLERY — full size on a browser with no Fullscreen API")
with sync_playwright() as _spi:
    _bi = _spi.chromium.launch()
    _pi = _bi.new_context().new_page()
    _pi.set_viewport_size({"width": 390, "height": 844})
    # STATEMENTS, NOT A FUNCTION EXPRESSION. add_init_script takes script
    # SOURCE and runs it; `() => {...}` is source that evaluates to a function
    # nobody calls, so the first draft neutered nothing and the page kept its
    # API. It still went green on every row below -- because headless Chromium
    # REJECTS requestFullscreen without a trusted gesture, and the rejection
    # path lands in the same fallback. Two ways in, one of them tested by
    # accident; the flag check above is what caught it.
    _pi.add_init_script("""
      try { Object.defineProperty(document, 'fullscreenEnabled',
        { configurable: true, get: function () { return false; } }); } catch (e) {}
      try { Object.defineProperty(document, 'webkitFullscreenEnabled',
        { configurable: true, get: function () { return false; } }); } catch (e) {}
      try { delete Element.prototype.requestFullscreen; } catch (e) {}
      try { delete Element.prototype.webkitRequestFullscreen; } catch (e) {}
    """)
    # Newest first, so this is tile 0 and the rows below know which drawing
    # they are watching rather than taking whatever the grid happened to hold.
    _slow = slow_pad_post("a pen you can follow")
    browsing.goto(_pi, BASE, "/gallery")
    _pi.wait_for_timeout(2200)

    _has = _pi.evaluate("""() => ({
        api: !!(document.fullscreenEnabled || document.webkitFullscreenEnabled),
        tiles: document.querySelectorAll('.tile').length,
        buttons: document.querySelectorAll('.tile .skfull-card .skfull-full').length,
        exits: document.querySelectorAll('.tileStage > .player-btn.full-exit').length })""")
    check("the simulation is real: this page believes it has no Fullscreen API",
          _has["api"] is False,
          f"{_has} \u2014 with the API still present every row below would be "
          f"testing the path that already worked")
    check("...and every tile still offers full size",
          _has["tiles"] > 0 and _has["buttons"] == _has["tiles"],
          f"{_has} \u2014 this is the iPhone, where the control used to be absent")
    check("...each with a way back out inside the drawing",
          _has["exits"] == _has["tiles"],
          f"{_has} \u2014 in the fallback the page is still the page, and nothing "
          f"but this button leaves it: no Escape from the browser, no system gesture")

    browsing.full_ready(_pi)
    _pi.evaluate("() => document.querySelector('.tile .skfull-card .skfull-full').click()")
    _pi.wait_for_timeout(700)
    _big = _pi.evaluate("""() => {
        const st = document.querySelector('.tile .tileStage');
        const r = st.getBoundingClientRect();
        const box = st.querySelector('.skribl-inline');
        return { w: Math.round(r.width), h: Math.round(r.height),
                 vw: window.innerWidth, vh: window.innerHeight,
                 left: Math.round(r.left), top: Math.round(r.top),
                 pinned: getComputedStyle(st).position,
                 immersive: !!(box && box.classList.contains('is-immersive')),
                 locked: getComputedStyle(document.documentElement).overflow,
                 exitSeen: getComputedStyle(st.querySelector(':scope > .player-btn.full-exit')).display }; }""")
    # MEASURED AGAINST THE VIEWPORT, not against the class. `position: fixed`
    # is resolved against the nearest ancestor with a transform, a filter or
    # containment rather than against the viewport, so a tile inside a
    # transformed card would carry the class and sit in a 300px box. The only
    # honest question is how big it actually got.
    check("pressing it puts the drawing over the whole viewport",
          _big["pinned"] == "fixed" and _big["left"] == 0 and _big["top"] == 0
          and abs(_big["w"] - _big["vw"]) <= 1 and abs(_big["h"] - _big["vh"]) <= 2,
          f"{_big} \u2014 a transformed or contained ancestor turns `fixed` into "
          f"`absolute` and this is what catches it")
    check("...the component is told what immersive means for its own parts",
          _big["immersive"] is True,
          f"{_big} \u2014 the page says WHEN and inlineplayer.css says WHAT")
    check("...the page behind it cannot scroll",
          _big["locked"] == "hidden",
          f"{_big} \u2014 somebody else's post sliding past under a full-size "
          f"drawing is worse than no full size at all")
    check("...and the way out is on screen",
          _big["exitSeen"] == "grid", str(_big))

    # ---- THE SPEED CONTROL MOVES THE CLOCK EVERYBODY READS (v310) ---------
    # Reported: "the 1x button on full screen does nothing when pushed." It did
    # something: the DRAWING doubled. What did not move was `state().elapsedMs`,
    # which added the wall-clock segment since the last anchor to a bank of
    # SCALED time -- so the scrubber and the time readout, the only feedback a
    # viewer gets, went on reporting 1x. A control whose every visible effect
    # is invisible is a control that does nothing, and that reading was right.
    #
    # MEASURED ON THE DRAWING AND ON THE BAR, and the row needs BOTH. The first
    # probe written for this bug read `state().elapsedMs` alone and agreed with
    # the bug -- the field under test was the instrument. The drawing's own
    # progress hairline is driven by the render loop's clock, which was always
    # correct, so it is the independent witness: the assertion is that the two
    # AGREE, which is false while either one is wrong.
    def _advance(rate, ms=900):
        _pi.evaluate("""(r) => { const p = document.querySelector(
            '.tile .tileStage .skribl-inline')._skriblInline;
            p.pause(); p.seek(0); p.setRate(r); }""", rate)
        _pi.wait_for_timeout(120)
        _pi.evaluate("""() => document.querySelector(
            '.tile .tileStage .skribl-inline')._skriblInline.play()""")
        _pi.wait_for_timeout(ms)
        out = _pi.evaluate("""() => {
            const st = document.querySelector('.tile .tileStage');
            const pct = e => parseFloat((e && e.style.width || '0').replace('%','')) || 0;
            /* the line a viewer reads (lib/ownink.js), where it says it is */
            const line = st.querySelector('.own-line');
            return { draw: pct(st.querySelector('.skribl-inline-prog')),
                     bar: +(line && line.getAttribute('aria-valuenow') || 0),
                     rate: st.querySelector('.skribl-inline')._skriblInline.rate() }; }""")
        _pi.evaluate("""() => document.querySelector(
            '.tile .tileStage .skribl-inline')._skriblInline.pause()""")
        return out

    _r1 = _advance(1)
    _r2 = _advance(2)
    check("the drawing really runs at the rate it was given",
          _r1["draw"] > 2 and _r2["draw"] > 2
          and abs(_r2["draw"] / max(_r1["draw"], 0.01) - 2) < 0.35,
          f"1x {_r1['draw']:.1f}% vs 2x {_r2['draw']:.1f}% of the replay in the "
          f"same wall clock — the ratio is the assertion; the absolute "
          f"percentages move with how long the fixture's replay is")
    # PUT IT BACK. These two rows leave the player at rate 2 and mid-replay, and
    # the sections below share this page: the nib probe sampled 14 frames with
    # the replay already finished (a 2x replay ends in half the wall clock it
    # budgeted) and the bar-drives-the-player row read r0 == 2 where it asserts
    # 1. Both went red against a tree that was right. A probe that leaves global
    # state behind is an instrument that breaks the next instrument.
    # PLAYING, AND LEFT WHERE IT WAS. Entering full screen calls pl.play(), so
    # that is the state the sections below were written against, and each way
    # of getting it wrong broke a different one of them:
    #
    #   left paused      the nib does not exist while stopped -- 14 frames
    #                    sampled with it hidden -- and the bar row presses
    #                    pause and asserts PAUSED, which needs something to
    #                    pause
    #   left at rate 2   the bar row reads r0 and asserts 1
    #   left seek(0)     the ink row measured a replay one frame old and
    #                    found 85 pixels of drawing on the canvas
    #
    # So: restore the rate, restore the playing, and do NOT rewind. `_advance`
    # leaves it part-way through, which is where full screen would have it by
    # now anyway. Three rows in three sections, each red against a correct
    # tree, all from one probe tidying up after itself wrongly.
    _pi.evaluate("""() => { const p = document.querySelector(
        '.tile .tileStage .skribl-inline')._skriblInline;
        p.setRate(1); p.play(); }""")
    _pi.wait_for_timeout(250)

    check("...and the bar the viewer reads agrees with it at every rate",
          abs(_r1["bar"] - _r1["draw"]) < 1.5 and abs(_r2["bar"] - _r2["draw"]) < 1.5,
          f"1x drawing {_r1['draw']:.1f}% bar {_r1['bar']:.1f}%; "
          f"2x drawing {_r2['draw']:.1f}% bar {_r2['bar']:.1f}% — the bar reads "
          f"state().elapsedMs, which banked scaled time and then added WALL time "
          f"to it, so at 2x it showed half the truth and the control looked dead")

    # ---- THE PEN IS ON THE LINE (v308) ------------------------------------
    # Owner's screenshot, gallery full screen: the nib sat up and to the left
    # of the stroke it was drawing. setNib() mapped the point through
    # canvas.getBoundingClientRect(), which IS the drawing in a tile
    # (width/height auto under max-width 100%) and is the whole container in
    # immersive (width/height 100% + object-fit: contain, bitmap letterboxed
    # inside). So the nib was spread across the screen while the line was drawn
    # across the contained box.
    #
    # ASSERTED AGAINST THE CONTENT BOX, DERIVED FROM THE ASPECT RATIO -- which
    # is what `contain` is DEFINED to do, not a copy of what the code does. A
    # test that recomputed the implementation's formula would agree with it
    # whatever it said.
    #
    # THE PROBE PROVES ITSELF FIRST. On a 390x844 phone a 16:9 drawing is
    # letterboxed to about 219px of a 844px box, so the element box is ~625px
    # taller than the content box and the two predictions are nowhere near each
    # other. If that gap were small the rows below could not tell a fixed nib
    # from a broken one, so the gap is asserted before the nib is.
    _nib = _pi.evaluate("""async () => {
        const st = document.querySelector('.tile .tileStage');
        const cv = st.querySelector('.skribl-inline-canvas');
        const nb = st.querySelector('.skribl-inline-nib');
        if (!cv || !nb) return { missing: !cv ? 'canvas' : 'nib' };
        const ar = cv.width / cv.height;            /* the drawing's own shape */
        const sleep = (ms) => new Promise(r => setTimeout(r, ms));
        const out = { ar: Math.round(ar * 100) / 100, samples: [], outside: 0,
                      gap: 0, hidden: 0 };
        for (let i = 0; i < 14; i++) {
          await sleep(120);
          const cr = cv.getBoundingClientRect();
          const nr = nb.getBoundingClientRect();
          if (!cr.width || !cr.height) continue;
          /* the content box `contain` paints into */
          const cw = Math.min(cr.width, cr.height * ar);
          const ch = Math.min(cr.height, cr.width / ar);
          const cx = cr.left + (cr.width - cw) / 2;
          const cy = cr.top + (cr.height - ch) / 2;
          /* BEFORE the visibility gate: the probe's own validity is a fact
             about the LAYOUT and must be measurable even on a frame where the
             nib happens to be hidden. Measuring it after cost a run. */
          out.gap = Math.max(out.gap, Math.round(cr.height - ch), Math.round(cr.width - cw));
          if (getComputedStyle(nb).opacity === '0') { out.hidden++; continue; }
          const nx = nr.left + nr.width / 2, ny = nr.top + nr.height / 2;
          const ok = nx >= cx - 2 && nx <= cx + cw + 2 && ny >= cy - 2 && ny <= cy + ch + 2;
          if (!ok) out.outside++;
          out.samples.push([Math.round(nx - cx), Math.round(ny - cy),
                            Math.round(cw), Math.round(ch), ok ? 1 : 0]);
        }
        return out; }""")
    check("the probe can tell a fixed nib from a broken one",
          not _nib.get("missing") and _nib["gap"] >= 200,
          f"{_nib.get('gap')}px between the element box and the content box "
          f"\u2014 under a letterbox this thin the two mappings agree and the "
          f"row below would pass on the defect")
    check("the nib is drawn ON the drawing, not across the whole screen",
          not _nib.get("missing") and len(_nib["samples"]) >= 4
          and _nib["outside"] == 0,
          f"{_nib.get('outside')} of {len(_nib.get('samples', []))} samples "
          f"outside the drawing\u2019s content box ({_nib.get('hidden')} frames "
          f"with the nib hidden); [dx, dy, w, h, ok] = "
          f"{_nib.get('samples', [])[:6]}")

    # ---- ONE BAR, AND IT IS THE LINK PAGE'S (v308, then one full screen) --
    # Owner, holding two screenshots of the same feature: "the two full screens
    # should look identical with controls present on the bottom. all the stuff
    # should be on the bottom." They diverged because each page built its own,
    # so neither builds one now -- lib/fullbar.js does, and both call it. And
    # since "why can't the gallery player look like the others? with the same
    # scrubber and all?" what it builds is the link page's band: its scrubber,
    # its clock, its line of speeds, its buttons and its x.
    #
    # THE CONTROL SET IS SPELLED OUT rather than counted. A count passes on the
    # wrong six. verify_library asserts the SAME list against the profile's
    # stage, so a change to the module reddens both together and a change to
    # one PAGE reddens only that one, which is the distinction worth keeping.
    # Read by what each button SAYS, playing or not (Pause reads as Play), and
    # only the ones painted: Mute steps aside on a silent drawing, and this
    # one is silent.
    _bar = _pi.evaluate("""() => {
        const st = document.querySelector('.tile .tileStage');
        const bar = st.querySelector(':scope > .player-bar');
        const box = st.querySelector('.skribl-inline');
        const marks = st.querySelector('.tileMarks');
        if (!bar) return { missing: true };
        const br = bar.getBoundingClientRect(), sr = st.getBoundingClientRect();
        const seen = b => !b.hidden && b.getBoundingClientRect().width > 0;
        return {
          shown: getComputedStyle(bar).display,
          bars: st.querySelectorAll('.player-bar').length,
          old: st.querySelectorAll('.skfull:not(.skfull-card)').length,
          btns: [...st.querySelectorAll('.own-row > button, :scope > .full-exit')].filter(seen)
                  .map(b => (b.getAttribute('aria-label') || '').replace(/^Pause$/, 'Play')),
          bare: !!(box && box.classList.contains('is-bare')),
          ownControls: box ? getComputedStyle(box.querySelector('.skribl-inline-controls')).display : '?',
          ownDur: box ? getComputedStyle(box.querySelector('.skribl-inline-dur')).display : '?',
          marks: marks ? getComputedStyle(marks).display : 'no-marks',
          atBottom: Math.round(sr.bottom - br.bottom),
          scrubOwnRow: (() => {
            const t = bar.querySelector('.own-track');
            const p = bar.querySelector('.own-go');
            return !!(t && p && t.getBoundingClientRect().bottom
                      <= p.getBoundingClientRect().top + 1);
          })(),
          title: (st.querySelector(':scope > .fb-who b') || {}).textContent }; }""")
    check("full screen carries one bar, at the bottom, with the agreed controls",
          not _bar.get("missing") and _bar["shown"] == "block"
          and _bar["bars"] == 1 and _bar["old"] == 0
          and _bar["btns"] == ['Restart', 'Play', 'Loop', 'Leave full screen']
          and _bar["atBottom"] <= 1, str(_bar))
    check("...the component's own transport yields to it",
          not _bar.get("missing") and _bar["bare"]
          and _bar["ownControls"] == "none" and _bar["ownDur"] == "none",
          f"{_bar} \u2014 two transports on one drawing is the screenshot this "
          f"change is about")
    # STRENGTHENED IN v310 RATHER THAN RETIRED. It used to read `marks ==
    # "none"`: the badges were on the stage and a media query hid them in full
    # screen, so the honest question was whether that rule fired. They are not
    # on the stage at ALL now -- they moved into the head, because the owner
    # asked for the drawing to be alone on the canvas everywhere and not only
    # when it fills the display -- so the stronger claim is available and the
    # weaker one would now pass on a stage that had grown a new badge and a new
    # rule to hide it.
    check("...nothing is drawn over the art but the way out",
          not _bar.get("missing") and _bar["marks"] == "no-marks",
          f"{_bar} \u2014 'which of these is which' is a question you have in a "
          f"GRID, and a screenshot showed a pen and a speaker over a "
          f"full-screen drawing; the answer is now that no badge is ever on the "
          f"stage, so there is nothing for a media query to hide")
    check("...and the scrubber has its own row above the buttons",
          not _bar.get("missing") and _bar["scrubOwnRow"],
          f"{_bar} \u2014 squeezed between the buttons it is a 6px target on a "
          f"phone, which is not a target")

    # THE BAR DRIVES THE PLAYER, rather than keeping a state of its own. Pause
    # through the bar and the PLAYER has to be paused, not merely the icon.
    _pi.evaluate("() => document.querySelector('.tile .tileStage .own-go').click()")
    _pi.wait_for_timeout(400)
    _drive = _pi.evaluate("""async () => {
        const st = document.querySelector('.tile .tileStage');
        const pl = st.querySelector('.skribl-inline')._skriblInline;
        const bar = st.querySelector(':scope > .player-bar');
        const loopBtn = bar.querySelector('.own-loop');
        const before = pl.state().state;
        const r0 = pl.rate();
        bar.querySelector('.own-speed').click();
        bar.querySelector('.own-picks [data-r="2"]').click();
        const r1 = pl.rate();
        const label = bar.querySelector('.own-speed').textContent.replace(/\\s+/g, '');
        loopBtn.click();
        await new Promise(r => setTimeout(r, 120));
        return { paused: before, r0: r0, r1: r1, label: label,
                 loop: pl.looping(),
                 lit: loopBtn.getAttribute('aria-pressed') === 'true' }; }""")
    check("the bar drives the player: pause pauses it, speed changes its rate",
          _drive["paused"] == "paused" and _drive["r0"] == 1
          and _drive["r1"] == 2 and _drive["label"] == "2\u00d7",
          f"{_drive} \u2014 a bar that moved its own icon and left the clock alone "
          f"is the defect this could most easily have shipped with")
    check("...and repeat reads what is TRUE, not what the button would do",
          _drive["lit"] == _drive["loop"],
          f"{_drive} \u2014 lit is the resting state, the same reading the "
          f"component's own loop button uses")

    _pi.evaluate("() => document.querySelector('.tile .tileStage > .player-btn.full-exit').click()")
    _pi.wait_for_timeout(600)

    # ...AND THE SAME FORMULA IN A TILE, which is the claim the fix actually
    # makes: one mapping for both sizing models. In a tile the element box IS
    # the drawing, so the content box and the element box coincide and NO
    # mutation of setNib can be caught here -- the two mappings agree by
    # construction. Said plainly because a reader could otherwise take this row
    # for a second pin on the same defect. What it guards is the REDUCTION: if
    # the formula is ever "simplified" in a way that stops collapsing to the
    # element box when the scales match, a tile's pen goes wrong and this is
    # what notices.
    _pi.evaluate("() => { const b = document.querySelector('.tile .skribl-inline');"
                 " if (b && b._skriblInline) b._skriblInline.play(); }")
    _tile = _pi.evaluate("""async () => {
        const st = document.querySelector('.tile .tileStage');
        const cv = st.querySelector('.skribl-inline-canvas');
        const nb = st.querySelector('.skribl-inline-nib');
        if (!cv || !nb) return { missing: true };
        const ar = cv.width / cv.height;
        const sleep = (ms) => new Promise(r => setTimeout(r, ms));
        const out = { samples: 0, outside: 0, gap: 0 };
        for (let i = 0; i < 10; i++) {
          await sleep(120);
          const cr = cv.getBoundingClientRect(), nr = nb.getBoundingClientRect();
          if (!cr.width || !cr.height) continue;
          const cw = Math.min(cr.width, cr.height * ar);
          const ch = Math.min(cr.height, cr.width / ar);
          out.gap = Math.max(out.gap, Math.round(cr.height - ch), Math.round(cr.width - cw));
          if (getComputedStyle(nb).opacity === '0') continue;
          const cx = cr.left + (cr.width - cw) / 2, cy = cr.top + (cr.height - ch) / 2;
          const nx = nr.left + nr.width / 2, ny = nr.top + nr.height / 2;
          out.samples++;
          if (!(nx >= cx - 2 && nx <= cx + cw + 2 && ny >= cy - 2 && ny <= cy + ch + 2))
            out.outside++;
        }
        return out; }""")
    check("...and on a tile, where the element box IS the drawing",
          not _tile.get("missing") and _tile["samples"] >= 3
          and _tile["outside"] == 0 and _tile["gap"] <= 2,
          f"{_tile} \u2014 a gap above zero here would mean the tile has started "
          f"letterboxing too, and this row would be measuring the other case")
    _back = _pi.evaluate("""() => {
        const st = document.querySelector('.tile .tileStage');
        const box = st.querySelector('.skribl-inline');
        return { pinned: getComputedStyle(st).position,
                 locked: getComputedStyle(document.documentElement).overflow,
                 immersive: !!(box && box.classList.contains('is-immersive')),
                 w: Math.round(st.getBoundingClientRect().width) }; }""")
    check("leaving puts the tile back, the scroll back, and the component back",
          _back["pinned"] != "fixed" and _back["locked"] != "hidden"
          and _back["immersive"] is False and _back["w"] < 390,
          f"{_back} \u2014 a page left locked is a page nobody can use again")
    _pi.close()
    _bi.close()

# ---------------------------------------------------------------------------
print("\nGALLERY \u2014 the nib is a size in the PEN")
# THE THIRD LAW THIS HAS HAD, and the first that makes every observation true
# at once. The bead was 8px of CSS wherever it appeared, so the same dot was a
# boulder on an 84px library thumb and a speck on a 1280px full screen. Scaling
# it by the drawing's SCALE fixed that and produced a ball in full screen.
# Damping the scale fixed the ball and made the bead smaller than the stroke it
# was leading. Each answer was right about the thing in front of it and wrong
# about the thing said next.
#
# The measure that settles it is the one stated all along: "the way it
# was before all this was fine. The nib was slightly bigger than pen size with
# a halo." A nib is the tip of a pen, so its size is the PEN's size as
# rendered -- `p.size * s` is exactly how wide the stroke comes out on this
# screen, and a little over that is a tip leading its own line.
#
# TWO PENS AND TWO SCALES, because the two wrong laws each survive one of them:
# anything keyed to the scale alone gives one bead for both pens on a card, and
# anything fixed in CSS gives one bead at both scales. Only a law that reads
# both answers all four readings.
with sync_playwright() as _spn:
    _bn = _spn.chromium.launch()
    _pn = _bn.new_context().new_page()
    _pn.set_viewport_size({"width": 1100, "height": 900})
    _PENS = {"#ff48b0": 10, "#5ac8ff": 26}
    two_pen_post("nib fixture")
    browsing.goto(_pn, BASE, "/gallery")
    _pn.wait_for_timeout(1800)
    _NIB = r"""() => {
        const t = document.querySelector(".tile");
        const n = t && t.querySelector(".skribl-inline-nib");
        /* THE DRAWING'S CANVAS BY NAME: since one full screen the stage also
           holds the band's scrubber, which is a canvas too, 30px tall, and
           the first one read as a scale of 0.049. */
        const c = t && t.querySelector(".skribl-inline-canvas");
        const b = t && t.querySelector("[data-skribl-inline]");
        if (!n || !c || !b) return { missing: true };
        const aw = +b.getAttribute("data-skribl-w") || 0;
        const ah = +b.getAttribute("data-skribl-h") || 0;
        const cr = c.getBoundingClientRect();
        /* MIN OF BOTH AXES. On a card the canvas element IS the drawing; in
           full screen it is the container and object-fit letterboxes the
           drawing inside it, so width alone overstates the scale. An earlier
           row in this file measured width and let a linearly scaled bead
           through because of it. */
        const sc = (aw && ah) ? Math.min(cr.width / aw, cr.height / ah) : 0;
        const cs = getComputedStyle(n);
        const sh = cs.boxShadow;
        const col = (sh.match(/rgba?\([^)]*\)|color\([^)]*\)/) || [""])[0];
        const lens = sh.replace(col, "").match(/-?[\d.]+px/g) || [];
        const ch = (col.match(/[\d.]+/g) || []).slice(0, 3).map(Number);
        return { nib: +n.getBoundingClientRect().width.toFixed(2),
                 scale: +sc.toFixed(4), painted: cs.opacity !== "0",
                 ink: (n.style.getPropertyValue("--nib-c") || "").trim(),
                 bg: cs.backgroundImage,
                 haloBlur: lens.length > 2 ? parseFloat(lens[2]) : 0,
                 haloCh: ch,
                 haloGrey: ch.length === 3
                   && Math.max.apply(null, ch) - Math.min.apply(null, ch) < 0.02 }; }"""

    def _read(want, tries=26):
        """The bead while the pen we asked for is the one drawing."""
        for _ in range(tries):
            d = _pn.evaluate(_NIB)
            if not d.get("missing") and d["painted"] and d["ink"] == want:
                d["pen"] = _PENS[want]
                d["onScreen"] = d["pen"] * d["scale"]
                d["ratio"] = d["nib"] / d["onScreen"] if d["onScreen"] else 0
                return d
            _pn.wait_for_timeout(500)
        return {"missing": True, "wanted": want}

    _pn.evaluate("() => document.querySelector('.tile .skfull-card .skfull-play').click()")
    _thin = _read("#ff48b0")
    _thick = _read("#5ac8ff")
    check("on one card, a fine pen and a thick one get different beads",
          not _thin.get("missing") and not _thick.get("missing")
          and _thick["nib"] > _thin["nib"] * 1.8,
          f"fine {_thin.get('nib')}px, thick {_thick.get('nib')}px \u2014 one bead "
          f"for both pens is a law keyed to the drawing's scale and blind to "
          f"the pen, which is what this replaced")
    check("...each a little wider than the stroke it is leading",
          1.2 < _thin.get("ratio", 0) < 1.7 and 1.2 < _thick.get("ratio", 0) < 1.7,
          f"fine {_thin.get('nib')}px on a {_thin.get('onScreen', 0):.1f}px stroke "
          f"({_thin.get('ratio', 0):.2f}x), thick {_thick.get('nib')}px on "
          f"{_thick.get('onScreen', 0):.1f}px ({_thick.get('ratio', 0):.2f}x) "
          f"\u2014 the owner's own measure: slightly bigger than pen size")

    browsing.full_ready(_pn)
    _pn.evaluate("() => document.querySelector('.tile .skfull-card .skfull-full').click()")
    _pn.wait_for_timeout(1500)
    _big = _read("#5ac8ff")
    check("the same pen gets a bigger bead when the drawing is bigger",
          not _big.get("missing") and _big["scale"] > _thick["scale"] * 1.5
          and _big["nib"] > _thick["nib"] * 1.5,
          f"{_thick.get('nib')}px at scale {_thick.get('scale')} against "
          f"{_big.get('nib')}px at {_big.get('scale')} \u2014 a bead fixed in CSS "
          f"is the same at both, which is the boulder on a thumb and the speck "
          f"on a screen this started from")
    check("...and it is the SAME little-wider-than-the-pen when it does",
          1.2 < _big.get("ratio", 0) < 1.7,
          f"{_big.get('nib')}px on a {_big.get('onScreen', 0):.1f}px stroke "
          f"({_big.get('ratio', 0):.2f}x) \u2014 the ratio is the law; if it moves "
          f"with the scale then the scale is still in it somewhere")

    # THE INK AND THE HALO, which are the other two things the ask was
    # and which the size has no opinion about.
    _white = ("", "#fff", "#ffffff", "white")
    check("the bead is drawn in the ink it is laying down, not in white",
          _big.get("ink", "").lower() not in _white and "rgb" in (_big.get("bg") or ""),
          f"ink {_big.get('ink')!r}, background {_big.get('bg')!r} \u2014 a bead "
          f"reporting white is a cursor hovering over somebody's drawing "
          f"rather than the pen making it")
    check("...inside a halo that is a glow and not a ring",
          (_big.get("haloBlur") or 0) > 2,
          f"blur {_big.get('haloBlur')}px \u2014 a blur of zero is a hard edge, "
          f"which is the cursor-like hairline this replaced")
    check("...and the glow is the ink's own colour, not a white one",
          _big.get("haloGrey") is False and len(_big.get("haloCh") or []) == 3,
          f"halo {_big.get('haloCh')} \u2014 equal channels are a grey, and a grey "
          f"here is the white ring the owner asked to be rid of")
    _pn.close()
    _bn.close()



print("\nGALLERY — the title has the card's width, and the bar gets out of the way")
# TWO THINGS NOTHING IN THIS SUITE COULD SEE, both found in use looking
# at a real card on a real phone.
#
# THE TITLE'S WIDTH USED TO DEPEND ON WHAT ELSE THE POST HAD. It lived inside
# `.tnames`, beside the avatar, with the fact run and the menu as siblings --
# so every glyph the head gained (a description mark, the play count) came out
# of the title. Measured at 390 on a CAPTIONED card: 49% of the title readable
# before the count was allowed on a phone, 25% with it. The suite was green
# throughout, because it asked what the head CONTAINED and never what any of
# it measured. The fixture here carried a caption for that reason -- a plain
# post had a shorter fact run and did not reach the failure. Since the caption
# moved under the drawing (after v329) the head is the same on every card, so
# the caption no longer makes the case harder; the fixture keeps it, and the
# row below now also asks that the head carries no mark for it.
#
# THE TRANSPORT USED TO SIT ON THE DRAWING FOR THE WHOLE REPLAY. A 400ms tick
# asked for the STICKY peek while playing, and a tap moved focus into the
# stage, which asked for it again -- and sticky arms no timer. Both are gone;
# what remains is: a finger raises the bar for 2.6s, a keyboard keeps it.
_CAP_TITLE = "Sideways Ball with music and background photo"
_CAP_TEXT = ("A study of a ball rolling sideways, drawn over a photo, with a "
             "loop underneath. Long enough to earn the description mark.")


def _captioned_post(title, caption, seconds=2):
    """A public post WITH a caption. Until the caption moved under the drawing
    (after v329) this put the description mark in the head, the fact run's
    floor and the case the title had to survive."""
    n = 14
    pts = [{"x": 90 + i * 46, "y": 150 + (i % 4) * 44, "color": "#5ac8ff",
            "size": 12, "t": i * (seconds * 1000 / n)} for i in range(n)]
    body = {"title": title, "caption": caption, "version": 2, "schemaVersion": 2,
            "visibility": "public", "playbackMode": "replay",
            "frames": [{"strokes": pts, "strokeGroups": [n]}],
            "canvasSize": {"cssWidth": 816, "cssHeight": 612}}
    req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())["id"]


_FIT = r"""() => {
    const t = document.querySelector(".tile");
    if (!t) return { missing: true };
    const tt = t.querySelector(".tt"), av = t.querySelector(".tavatar");
    const pl = t.querySelector(".plays"), hd = t.querySelector(".thead");
    if (!tt || !av || !hd) return { missing: true };
    /* Where the first GLYPH starts, not where the box starts: the optical
       nudge is on the box and the eye reads the glyph. */
    const rg = document.createRange(); rg.selectNodeContents(tt);
    /* A RECT IS NOT A PAINT. The count has been in the DOM and invisible
       before now, so ask what is drawn where it claims to be. */
    const seen = e => {
        if (!e) return false;
        const b = e.getBoundingClientRect();
        if (!b.width || !b.height) return false;
        const el = document.elementFromPoint(b.x + b.width / 2, b.y + b.height / 2);
        return !!el && (e === el || e.contains(el));
    };
    return {
        titleW: Math.round(tt.clientWidth), titleNeed: Math.round(tt.scrollWidth),
        /* The CONTENT box. clientWidth includes the head's 13px gutters, so
           comparing a title against it can never come out level. */
        headInner: Math.round(hd.clientWidth
                   - parseFloat(getComputedStyle(hd).paddingLeft)
                   - parseFloat(getComputedStyle(hd).paddingRight)),
        /* What the title WOULD have had beside the fact run and the menu --
           the layout this change replaces. Measured, not assumed. */
        besideFacts: Math.round(hd.clientWidth
                     - parseFloat(getComputedStyle(hd).paddingLeft)
                     - parseFloat(getComputedStyle(hd).paddingRight)
                     - (t.querySelector(".tmeta") ? t.querySelector(".tmeta").getBoundingClientRect().width : 0)
                     - (t.querySelector(".tileMore") ? t.querySelector(".tileMore").getBoundingClientRect().width : 0)
                     - (av ? av.getBoundingClientRect().width : 0)),
        offset: +(rg.getBoundingClientRect().left
                  - av.getBoundingClientRect().left).toFixed(1),
        playsPainted: seen(pl),
        captioned: !!t.querySelector(".tcap"),
        capMark: !!t.querySelector(".tileCapBtn, .thead button:not(.tileMore)"),
    };
}"""

with sync_playwright() as _spw:
    _bw = _spw.chromium.launch()
    _cw = _bw.new_context(color_scheme="dark", viewport={"width": 390, "height": 1200})
    _pw = _cw.new_page()
    _cap_id = _captioned_post(_CAP_TITLE, _CAP_TEXT)
    # A PLAY, OR THERE IS NO COUNT TO FIND. `gallery.js` renders nothing at
    # zero ("Zero says nothing rather than '0 plays'"), so a fixture that was
    # never played tests the empty case and reports it as a missing count.
    # This GET is the same fetch a real play makes; see routes._count_view.
    with urllib.request.urlopen(BASE + f"/api/skribls/{_cap_id}", timeout=20) as _cv:
        _cv.read()
    browsing.goto(_pw, BASE, "/gallery")
    _pw.wait_for_timeout(1800)
    _f = _pw.evaluate(_FIT)

    check("the fixture is a captioned card, and its head carries no mark for the caption",
          _f.get("captioned") is True and _f.get("capMark") is False,
          f"{_f!r} — the caption is under the drawing now, so the head's fact "
          f"run is the same on every card")
    # THE TITLE SPANS THE HEAD'S CONTENT BOX. Against `clientWidth` this could
    # never come out level -- that box includes the 13px gutters -- so it asks
    # for the content width the probe computes.
    #
    # AND EVERY READ BELOW NAMES A KEY THE PROBE RETURNS. A calibration run
    # caught this assertion reading a key that had been renamed: `.get(k, 0)`
    # answered 0, `89 >= 0 - 6` was true, and the check was green on the exact
    # tree it exists to catch -- 89px of title, printed in its own failure
    # message as "inside a Nonepx head". A default is a fallback for a value,
    # never for a NAME, so the presence of the keys is its own assertion now.
    check("the title-fit probe returned the fields these checks read",
          all(_f.get(k) is not None
              for k in ("titleW", "titleNeed", "headInner", "besideFacts", "offset")),
          f"{_f!r} — a missing key silently becomes the default and takes the "
          f"assertion below green with it")
    check("the title spans the head rather than sharing a line with the facts",
          _f.get("titleW", 0) >= (_f.get("headInner") or 0) - 4,
          f"title {_f.get('titleW')}px inside a {_f.get('headInner')}px head box "
          f"— a title narrower than the head's content width is back beside the "
          f"fact run, which is the layout that showed a quarter of it at 390")
    # NOT "every title fits": any title can be made longer than any card. The
    # claim is that the title gets the CARD's width rather than the scraps left
    # beside the facts, so it is a comparison against the old arrangement,
    # measured on this very card.
    check("...which is materially more room than sharing the line gave it",
          _f.get("titleW", 0) >= (_f.get("besideFacts") or 0) + 40,
          f"title {_f.get('titleW')}px against {_f.get('besideFacts')}px beside "
          f"the fact run — less than 40px of gain means the head's own contents "
          f"have grown back into the title's row")
    check("...and a title of ordinary length is readable at 390",
          _f.get("titleNeed", 1) <= _f.get("titleW", 0) + 1,
          f"needs {_f.get('titleNeed')}px, has {_f.get('titleW')}px — this "
          f"fixture's title is the length a real one runs to")
    # The nudge is an optical correction and reads as a bug without this note:
    # flush measures 0 and LOOKS wrong, because a circle meets the line at one
    # point while the text sits on it throughout.
    check("the title is optically level with the avatar, not flush with it",
          0 < _f.get("offset", -1) <= 4,
          f"offset {_f.get('offset')}px from the avatar's left edge — 0 is "
          f"mathematically flush and reads as the title poking out left; more "
          f"than 4 is an indent somebody will read as intentional")
    check("the play count is painted on a phone",
          _f.get("playsPainted") is True,
          f"{_f!r} — the count stood down under 560px until v311; if it is "
          f"back in the DOM but not painted, something is covering it")

    # THE BAR, DRIVEN. A long replay, so "while playing" is a real window --
    # a 2s fixture ends before the 2.6s fade and would prove nothing.
    _LONG = 60
    _lpts = [{"x": 60 + (i % 40) * 8, "y": 140 + (i // 40) * 60, "color": "#ff48b0",
              "size": 12, "t": i * 260} for i in range(_LONG)]
    _lbody = {"title": "long replay, for the fade", "version": 2, "schemaVersion": 2,
              "visibility": "public", "playbackMode": "replay",
              "frames": [{"strokes": _lpts, "strokeGroups": [_LONG]}],
              "canvasSize": {"cssWidth": 816, "cssHeight": 612}}
    _lreq = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(_lbody).encode(),
                                   headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(_lreq, timeout=20) as _r:
        _r.read()
    browsing.goto(_pw, BASE, "/gallery")
    _pw.wait_for_timeout(1800)
    _state = r"""() => {
        const t = document.querySelector(".tile");
        const b = t && t.querySelector(".skribl-inline");
        return { on: !!(t && t.classList.contains("ctl-on")),
                 playing: !!(b && (b.className || "").indexOf("is-playing") >= 0) };
    }"""
    _pw.click(".tile .tileStage")
    _pw.wait_for_timeout(400)
    _raised = _pw.evaluate(_state)
    check("a tap on the artwork raises the transport",
          _raised.get("on") is True, f"{_raised!r}")
    _faded = _until(_pw, _state, "v.on === false")
    check("...and it recedes while the replay is STILL PLAYING",
          _faded.get("on") is False and _faded.get("playing") is True,
          f"{_faded!r} — on=True with playing=True is the sticky peek the "
          f"400ms tick used to ask for, which parked the bar on the drawing "
          f"for the whole replay; playing=False means the fixture ended early "
          f"and this assertion proved nothing")
    _pw.click(".tile .tileStage")
    _pw.wait_for_timeout(300)
    check("...and a second tap brings it back",
          _pw.evaluate(_state).get("on") is True, "a faded bar with no way back")

    # THE KEYBOARD HALF, ON ITS OWN PAGE. The sticky peek exists so a bar
    # cannot vanish from under a tab key, and a fix that fades for a finger
    # must not take that away -- which a finger-only test cannot notice.
    _ck = _bw.new_context(color_scheme="dark", viewport={"width": 390, "height": 1200})
    _pk = _ck.new_page()
    browsing.goto(_pk, BASE, "/gallery")
    _pk.wait_for_timeout(1800)
    _inside = False
    for _ in range(40):
        _pk.keyboard.press("Tab")
        _inside = _pk.evaluate("""() => {
            const t = document.querySelector(".tile");
            return !!(t && t.querySelector(".tileStage").contains(document.activeElement));
        }""")
        if _inside:
            break
    check("a keyboard can reach the transport at all",
          _inside is True, "40 tabs never landed inside the stage")
    _pk.wait_for_timeout(3200)
    check("...and the bar it tabbed into does NOT vanish under it",
          _pk.evaluate("""() => {
              const t = document.querySelector(".tile");
              return !!(t && t.classList.contains("ctl-on"));
          }""") is True,
          "the fade took the bar away from a keyboard user, which is the "
          "regression the ':focus-visible' guard exists to prevent")
    _pk.close()
    _pw.close()
    _bw.close()


print("\nGALLERY — a discarded card stops costing anything")
# The cards within a screen of view, the ones whose rows keep time.
NEAR = """() => { const h = innerHeight; return [...document.querySelectorAll('.tile')].filter(t => {
  const r = t.getBoundingClientRect(); return r.bottom > -h && r.top < 2 * h; }).length; }"""
# THE BEAT RESCHEDULES FROM INSIDE ITSELF, so nothing outside it ever ends.
# lib/fullbar.js runs a frame while its drawing plays and a quarter second
# while it does not; the grid empties and rebuilds on every search and every
# sort change, and no caller called running(false) on the way out. Each
# discarded card therefore kept a 4Hz timer alive for the life of the PAGE,
# reading state off a subtree that had left the document and could then never
# be collected.
#
# COUNTED, NOT INSPECTED. A leak is a RATE, and no census of the DOM can see
# it: the detached cards are not in the DOM to be counted, which is the whole
# problem. So this wraps setTimeout before any page script runs and counts
# calls per visible card, which is flat when the beats belong to what is on
# screen and climbs with every grid ever built when they do not.
#
# STATEMENTS, NOT A FUNCTION EXPRESSION -- add_init_script takes script SOURCE,
# and an arrow function is source that evaluates to a function nobody calls.
# The first draft of this probe measured 0 for 24 live cards that way and read
# as a clean tree.
with sync_playwright() as _spl:
    _bl = _spl.chromium.launch()
    _cl = _bl.new_context(color_scheme="dark", viewport={"width": 1280, "height": 900})
    _pl = _cl.new_page()
    _pl.add_init_script("""
        window.__skTimers = 0;
        (function () {
          var st = window.setTimeout;
          window.setTimeout = function () {
            window.__skTimers++; return st.apply(this, arguments);
          };
        })();
    """)
    browsing.goto(_pl, BASE, "/gallery")
    _pl.wait_for_selector(".tile", timeout=15000)
    _pl.wait_for_timeout(1000)

    # PER CARD NEAR THE SCREEN: a card's row keeps time only within a screen
    # of view (gallery.js footWatch), so the cards past that are left out of
    # the count rather than diluting it.
    def _per_card(page, ms=1500):
        page.evaluate("() => { window.__skTimers = 0; }")
        page.wait_for_timeout(ms)
        n = page.evaluate(NEAR)
        return page.evaluate("() => window.__skTimers"), n

    _t0, _n0 = _per_card(_pl)
    _rate0 = _t0 / max(1, _n0)
    # The bars have to be BEATING for the rest of this to mean anything. The
    # obvious form of the fix -- stop when the host is not connected -- freezes
    # every bar instead, because attach() runs while the tile is still being
    # assembled. That tree reads 0 here.
    check("the card transports are beating at all on a fresh grid",
          _n0 > 0 and _rate0 > 3,
          f"{_t0} timer calls / 1.5s across the {_n0} cards near the screen ({_rate0:.1f} each) — "
          f"under 3 means the beat stopped before it ever ran, which is a "
          f"frozen scrubber and a frozen play icon on every tile")

    for _i in range(4):
        _pl.fill("#galleryQ", "a" if _i % 2 == 0 else "")
        _pl.wait_for_timeout(1000)
    _pl.wait_for_timeout(900)
    _t1, _n1 = _per_card(_pl)
    _rate1 = _t1 / max(1, _n1)
    check("...and four grid rebuilds later it costs the same per visible card",
          _rate1 <= _rate0 * 1.4,
          f"{_rate1:.1f} calls per visible card against {_rate0:.1f} on the "
          f"first grid — a rate that climbs with grids BUILT rather than grids "
          f"SHOWN is the discarded cards still beating, and holding their whole "
          f"subtree alive with them")
    _pl.close()
    _bl.close()


print("\nGALLERY — a card far from the screen waits, and keeps time when it comes back")
# THE CARDS NEAR THE SCREEN KEEP TIME; THE REST WAIT (gallery.js footWatch).
# A stopped card's row beats four times a second, and every card of the grid
# did: 24 at rest woke the page 96 times a second for cards nobody could see.
# Now a row runs while its card is within a screen of view. Read on a phone,
# where one card is most of a screen and the grid runs far past it: the timer
# calls are those of the cards near the screen, not of all of them, and the
# cards at the foot keep time once they are scrolled to. Counted the way the
# block above counts, setTimeout wrapped before any page script runs.
for _k in range(max(0, 14 - len(listed_ids()))):
    post_public_api(f"{TAG} far {_k}")
with sync_playwright() as _spf:
    _bf = _spf.chromium.launch()
    _cf = _bf.new_context(color_scheme="dark", viewport={"width": 402, "height": 874},
                          device_scale_factor=2, is_mobile=True, has_touch=True)
    _pf = _cf.new_page()
    _pf.add_init_script("""
        window.__skTimers = 0;
        (function () {
          var st = window.setTimeout;
          window.setTimeout = function () {
            window.__skTimers++; return st.apply(this, arguments);
          };
        })();
    """)
    browsing.goto(_pf, BASE, "/gallery")
    _pf.wait_for_selector(".tile", timeout=15000)
    _pf.wait_for_timeout(1500)

    def _near_rate(page, ms=1500):
        page.evaluate("() => { window.__skTimers = 0; }")
        page.wait_for_timeout(ms)
        return (page.evaluate("() => window.__skTimers"), page.evaluate(NEAR),
                page.evaluate("() => document.querySelectorAll('.tile').length"))

    _tf, _nearf, _allf = _near_rate(_pf)
    check("on a phone, the cards far from the screen keep no time: the calls are the near cards'",
          _allf - _nearf >= 3 and _tf <= (_nearf + 1) * 7,
          f"{_tf} timer calls / 1.5s with {_nearf} of {_allf} cards within a screen of view "
          f"(each beating card makes about 6); all {_allf} beating would be about {_allf * 6}")
    _pf.evaluate("() => window.scrollTo(0, document.documentElement.scrollHeight)")
    _pf.wait_for_timeout(1200)
    _tb, _nearb, _ = _near_rate(_pf)
    check("...and the cards at the foot keep time once they are scrolled to",
          _nearb > 0 and _tb / _nearb > 3,
          f"{_tb} timer calls / 1.5s across the {_nearb} cards now near the screen "
          f"({_tb / max(1, _nearb):.1f} each); under 3 is a frozen scrubber on the cards brought into view")
    _pf.close()
    _bf.close()


print("\nGALLERY — the bar recedes from a POINTER too, and comes back to a move")
# THE CLASS IS NOT THE PAINT, and the block above asserts the class. `.ctl-on`
# came off on its 2.6s timer exactly as pinned -- and `.tileStage:hover` put
# the bar straight back, because a hover has no clock. Measured on a playing
# card with the pointer resting on the drawing: opacity 1 at +3.2s and still 1
# at +7.2s, with `.ctl-on` already false. A person watching a loop with the
# mouse parked on it never got the drawing back.
#
# So every row here reads `elementFromPoint` at the bar's own centre. A class
# census cannot see this defect; it is the one that did not.
#
# A GRID AND A PLAYER WANT DIFFERENT THINGS, and the card is both in turn. At
# REST it is a thumbnail and hover is the affordance that says it has controls.
# While PLAYING it is a player, and a player's controls recede from the picture
# and return when the pointer moves. Four components carry that, and each row
# below is red on its own mutation:
#
#   lib/fullbar.js   publishes `.is-playing` on the host it was attached to
#   fullbar.css      scopes the hover reveal to `:not(.is-playing)`
#   gallery.js       re-arms the fade on real pointer movement in the stage
#   fullbar.css      holds a bar open under a cursor that is ON it
#
# CALIBRATED, AND ONE OF THE FIVE COULD NOT BE ISOLATED. Measured, one mutation
# at a time, each against the whole suite:
#
#   hover left unscoped (the defect)   180/182   RECEDES, and fades a second time
#   `.is-playing` not published        179/182   ...and the two rows above it
#   no pointermove re-arm              180/182   summons it again, and the row
#                                                after it, which cannot raise a
#                                                bar there is no way to raise
#   no `.skfull-card:hover`            181/182   parked ON the transport, alone
#   hover retired, not scoped          the run does not finish
#
# THE LAST ONE IS NOT A ROW GOING RED, and it is recorded that way rather than
# counted as one. The resting reveal is load-bearing for an EARLIER section:
# "a tile says WHAT it is" clicks `.tileStage .skfull-card .skfull-play` on an
# IDLE tile, so with no hover reveal that click has nothing to hit and the run
# dies there on a 30s locator timeout, hundreds of assertions before this one.
# The suite catches the mutation, loudly; what it cannot do is attribute it to
# the row below. Do not spend another pass trying -- the behaviour is pinned
# twice over, and a width-scoped or inverted mutation lands on the same click.
with sync_playwright() as _spf:
    _bf = _spf.chromium.launch()
    _cf = _bf.new_context(color_scheme="dark", viewport={"width": 1280, "height": 900})
    _pf = _cf.new_page()
    browsing.goto(_pf, BASE, "/gallery")
    _pf.wait_for_selector(".tile .tileStage", timeout=15000)
    _pf.wait_for_timeout(1200)
    # A PLAYING card is what these rows watch, for seconds at a time: repeat
    # on (it starts off since Nov 15), so a short drawing is still playing.
    _pf.evaluate("() => SkriblInline.players().forEach(p => p.setLoop && p.setLoop(true))")

    # PAINT, at the bar's own centre. A rect says where the bar WOULD be and an
    # opacity-0 ancestor does not move it, so only what is painted there can
    # answer "is this on screen".
    _PAINT = r"""() => {
        const t = document.querySelector(".tile");
        const s = t && t.querySelector(".tileStage");
        const bar = t && t.querySelector(".skfull.skfull-card");
        if (!t || !s || !bar) return { missing: true };
        const r = bar.getBoundingClientRect();
        const mid = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
        return { painted: !!(mid && bar.contains(mid)),
                 opacity: +getComputedStyle(bar).opacity,
                 ctlOn: t.classList.contains("ctl-on"),
                 isPlaying: s.classList.contains("is-playing") };
    }"""
    _sbox = _pf.locator(".tile .tileStage").first.bounding_box()
    _cx = _sbox["x"] + _sbox["width"] / 2
    _cy = _sbox["y"] + _sbox["height"] / 2

    # 1. THE GRID AFFORDANCE SURVIVES. Hover on a card at REST shows its bar and
    #    keeps showing it -- narrowing the selector to a state must not take the
    #    thumbnail's affordance away, which is the cost of retiring `:hover`
    #    outright rather than scoping it.
    _pf.mouse.move(_cx, _cy)
    _pf.wait_for_timeout(3200)
    _idle = _pf.evaluate(_PAINT)
    # AN UNTOUCHED CARD OFFERS ITS PILL, NOT ITS BAR (the owner's iPhone after
    # #515: the bar rose over the "drawn in" pill and took its click). What a
    # stopped tile offers a mouse is the pill, still painted under the hover.
    _pill = _pf.evaluate("""() => { const v = document.querySelector('.tile .skribl-inline.is-says .skribl-inline-veil');
        return v ? +getComputedStyle(v).opacity : null; }""")
    check("hovering an untouched card leaves its play pill, not the bar over it",
          _idle.get("painted") is False and _idle.get("isPlaying") is False and _pill == 1,
          f"{_idle!r}, pill opacity {_pill} — a bar painted here covers the pill a person is reaching for")

    # 2. AND A PLAYING CARD'S BAR GOES, WITH THE POINTER STILL ON THE DRAWING.
    #    This is the row the old class census could not fail.
    _pf.mouse.click(_cx, _cy)
    _pf.wait_for_timeout(500)
    _up = _pf.evaluate(_PAINT)
    check("the transport is up when the drawing starts, and knows it is playing",
          _up.get("painted") is True and _up.get("isPlaying") is True,
          f"{_up!r} — isPlaying=False is lib/fullbar.js not publishing the "
          f"state, and every row below it is then measuring the resting case")
    _gone = _until(_pf, _PAINT, "v.painted === false")
    check("...and it RECEDES while the pointer rests on the playing drawing",
          _gone.get("painted") is False and _gone.get("isPlaying") is True,
          f"{_gone!r} — painted=True with ctlOn=False is `:hover` putting the "
          f"bar back the moment the timer let go of it, which is the defect: "
          f"opacity 1 at +3.2s and still 1 at +7.2s on the tree before this")

    # 3. AND A MOVE BRINGS IT BACK. Without this the only way to a faded bar is
    #    to press the picture, which PAUSES the thing you were watching.
    _pf.mouse.move(_cx + 30, _cy + 20)
    _pf.wait_for_timeout(300)
    _back = _pf.evaluate(_PAINT)
    check("...and moving the pointer over the drawing summons it again",
          _back.get("painted") is True,
          f"{_back!r} — a bar that only a click can raise is a bar you have to "
          f"pause the drawing to reach")
    _gone2 = _until(_pf, _PAINT, "v.painted === false")
    check("...and coming to rest fades it a second time",
          _gone2.get("painted") is False,
          f"{_gone2!r} — a re-arm that does not re-arm the TIMER leaves the bar "
          f"up for good after the first twitch, which is the old bug wearing a "
          f"pointermove listener")

    # 4. IT NEVER FADES FROM UNDER THE CURSOR REACHING FOR IT. The bar cannot
    #    resurrect itself this way -- faded it is `pointer-events: none`, so
    #    there is nothing under the pointer to match -- so this only holds open
    #    a bar that is already up.
    _pf.mouse.move(_cx + 40, _cy + 25)
    _pf.wait_for_timeout(300)
    _bbox = _pf.locator(".tile .skfull.skfull-card").first.bounding_box()
    _pf.mouse.move(_bbox["x"] + 30, _bbox["y"] + _bbox["height"] / 2)
    _pf.wait_for_timeout(3200)
    _onbar = _pf.evaluate(_PAINT)
    check("a cursor parked ON the transport keeps it, timer or no timer",
          _onbar.get("painted") is True,
          f"{_onbar!r} — the controls faded out from under the pointer that "
          f"came to use them, which is worse than a bar that overstays")

    # 5. AND STOPPING HANDS IT BACK TO HOVER. The two behaviours are one
    #    property of STATE, so leaving the playing state has to restore the
    #    resting one -- a card that stops and keeps fading is the grid
    #    affordance lost by the back door.
    _pf.mouse.move(_cx, _cy)
    _pf.wait_for_timeout(250)
    _pf.mouse.click(_cx, _cy)
    _pf.wait_for_timeout(3200)
    _stopped = _pf.evaluate(_PAINT)
    check("...and a card that has STOPPED goes back to answering hover",
          _stopped.get("painted") is True and _stopped.get("isPlaying") is False,
          f"{_stopped!r} — isPlaying=True after a pause is lib/fullbar.js "
          f"publishing a state it never clears; painted=False is the resting "
          f"reveal lost to the scoping")
    _pf.close()
    _bf.close()



print("\nGALLERY — the speed pressed is the speed it plays, whatever the player says")
# REPORTED THREE TIMES, and the first two fixes were aimed at
# what could be seen from here: a throw escaping setRate, and a label painted
# before the write. Both were real. Neither was this.
#
# The old bar's one button STEPPED from `pl.rate()` (1×, 2×, ½×, round), which
# is right only while the handle answering is the one the last press wrote to.
# When it was not, the read came back at the default and every press asked for
# the same next value -- "goes to 2x and sticks", "stuck at 1/2x", and for a
# rate the list did not contain, every press asked for 1x. Three shapes, one
# cause: a control that worked out its next value from a report.
#
# THE LINE HAS NO STEP. Since one full screen the speeds are the link page's,
# one chip each, and a press asks for the chip's own speed, so there is no next
# value to work out and nothing to read first. This keeps that true: the
# handle LIES (it answers 1 whatever was written, the stale case that was the
# report), and three presses must still land on three speeds, read from the
# player's real rate and from the line's own words. A line that went back to
# stepping from the handle reddens it; so does a pick that is not applied.
_RATE_DRIVE = r"""() => {
    const st = document.querySelector('.tile .tileStage');
    const bar = st && st.querySelector(':scope > .player-bar');
    const btn = () => bar && bar.querySelector('.own-speed');
    const box = st && st.querySelector('.skribl-inline');
    const pl = box && box._skriblInline;
    if (!pl || !btn() || !btn().getClientRects().length) return { missing: true };
    const real = pl.rate.bind(pl);
    pl.rate = function () { return 1; };
    const got = [], said = [];
    ['2', '0.5', '16'].forEach(r => {
        btn().click();
        const chip = bar.querySelector('.own-picks [data-r="' + r + '"]');
        if (chip) chip.click();
        got.push(real());
        said.push(btn().textContent.replace(/\s+/g, ''));
    });
    pl.rate = real;
    pl.setRate(1);
    return { got: got, said: said };
}"""
with sync_playwright() as _spr:
    _br = _spr.chromium.launch()
    _pr = _br.new_context(viewport={"width": 390, "height": 900}).new_page()
    post_public_api("speed control fixture")
    browsing.goto(_pr, BASE, "/gallery")
    _pr.wait_for_timeout(1800)
    # Started first: an untouched card's bar does not rise over its pill.
    _pr.click(".tile .skribl-inline")
    _pr.wait_for_timeout(400)
    _pr.hover(".tile .tileStage")
    _pr.wait_for_timeout(300)
    browsing.full_ready(_pr)
    _pr.click(".tile .skfull-card .skfull-full", force=True)
    _pr.wait_for_timeout(900)

    _stuck = _pr.evaluate(_RATE_DRIVE)
    check("each speed pressed is the speed it plays, even when the player reports a stale rate",
          _stuck.get("got") == [2, 0.5, 16]
          and _stuck.get("said") == ["2×", "½×", "16×"],
          f"{_stuck} — [2, 2, 2] would be the owner's 'it goes to 2x and "
          f"stays stuck at 2x': a control working its next value out from a "
          f"handle that kept answering 1")
    _pr.close()
    _br.close()



print("\nGALLERY — the transport's controls do not wait for a second tap")
# "the button is not very responsive, it takes pushing it many times, there is
# a lag" -- the owner, on the speed control, after its cycling was fixed.
#
# WITHOUT `touch-action: manipulation` Safari holds a tap for about 300ms to
# see whether a second one is coming. Every press lands late, and a press made
# inside that window is read as the start of a double-tap zoom and dropped --
# so pressing again, which is what a person does when the first press seemed
# not to work, is the press that disappears. flip.css has carried this rule
# since Flip shipped; this shared bar never got it.
#
# COMPUTED, ON THE REAL BUTTON, and on every control rather than one: the
# property is inherited-ish in effect (a parent's `manipulation` covers a child
# that does not set it), so a rule that reaches only some of the bar would read
# as fixed from any single sample.
#
# THE CARD'S BAR AND THE FULL SCREEN'S BAND, both. The band is the link page's
# since one full screen, built from styles.css's rules, and those never had
# it: the Gallery's old full-screen bar did. So the rule went where the band's
# rules come from, and every full screen has it now. The band is measured open
# (its line is the player's, and is wired when it first shows).
_TOUCH = r"""() => {
    const t = document.querySelector('.tile');
    const st = t && t.querySelector('.tileStage');
    const band = st && st.querySelector(':scope > .player-bar');
    const out = { __card: 0, __band: 0 };
    const take = (part, name, b) => {
        if (!b) { out[name] = 'absent'; return; }
        out[part]++;
        out[name] = getComputedStyle(b).touchAction;
    };
    ['skfull-play', 'skfull-loop', 'skfull-mute', 'skfull-full'].forEach(c =>
        take('__card', c, t && t.querySelector('.skfull-card .' + c)));
    [...(band ? band.querySelectorAll('.own-row > button, .own-sound') : [])].forEach(b =>
        take('__band', 'band ' + b.getAttribute('aria-label'), b));
    const speed = band && band.querySelector('.own-speed');
    take('__band', 'band speed', speed);
    if (speed) speed.click();      /* (its speeds are made as they open) */
    take('__band', 'band speeds', band && band.querySelector('.own-picks button'));
    take('__band', 'band x', st && st.querySelector(':scope > .player-btn.full-exit'));
    return out;
}"""
with sync_playwright() as _spt:
    _bt = _spt.chromium.launch()
    _pt = _bt.new_context(viewport={"width": 390, "height": 900},
                          is_mobile=True, has_touch=True).new_page()
    post_public_api("tap latency fixture")
    browsing.goto(_pt, BASE, "/gallery")
    _pt.wait_for_timeout(1800)
    browsing.full_ready(_pt)
    _pt.evaluate("() => document.querySelector('.tile .skfull-card .skfull-full').click()")
    _pt.wait_for_timeout(900)
    _ta = _pt.evaluate(_TOUCH)
    # COUNTED BEFORE MEASURED: every control absent would make the census below
    # vacuously true, and this suite has shipped that mistake before.
    check("the bar's controls are on the page to be measured, the card's and the band's",
          _ta.get("__card") == 4 and _ta.get("__band") == 7,
          f"{_ta!r} — the card's four and the band's seven (four marks, the "
          f"speed, a speed, the x); fewer and the check below would pass by "
          f"having nothing to look at")
    _bad = {k: v for k, v in _ta.items()
            if not k.startswith("__") and v not in ("manipulation", "absent")}
    check("...and every one of them drops the double-tap wait",
          not _bad,
          f"{_bad!r} — 'auto' is the ~300ms hold before a tap becomes a "
          f"click, and the tap made inside it is swallowed as a double-tap "
          f"gesture; that is the owner's 'takes pushing it many times'")
    _pt.close()
    _bt.close()



print("\nGALLERY — the transport does not rebuild itself under the pointer")
# A BROWSER CONSOLE FOUND THIS, not the suite: pointerdown and pointerup on
# the speed button, over and over, with NO CLICK between them, and then one
# press that got through. That is what a race looks like from the outside, and
# the race was the bar against itself.
#
# `sync()` runs on a FRAME while a drawing plays and assigned every icon,
# label and title unconditionally. `innerHTML =` and `textContent =` replace a
# node's children even when the value is identical, so the bar tore its own
# buttons apart about 67 times a second. A press whose element is removed and
# re-inserted between the mousedown and the mouseup yields NO CLICK -- the node
# keeps its listeners, so the pointer events still arrive, which is exactly
# what the console showed.
#
# Measured on a playing card: 3,509 mutation records and 690 title writes in
# two seconds, against 365 and 0 once the writes were guarded.
#
# THE GUARD ITSELF HAD TWO TRAPS, and both were found by measuring again rather
# than by reading: `innerHTML` reads back RE-SERIALISED, so comparing against
# it never matched; and `lib/tooltip.js` deliberately removes `title`, so
# comparing against the DOM re-set it every frame and woke that module to strip
# it again. This asserts the OUTCOME -- no churn -- so any future guard that
# looks right and does not work is still caught.
_CHURN = r"""async (ms) => {
    const stage = document.querySelector('.tile .tileStage');
    const btn = stage && stage.querySelector(':scope > .player-bar .own-speed');
    if (!btn || !btn.getClientRects().length) return { missing: true };
    const box = stage.querySelector('.skribl-inline');
    const pl = box && box._skriblInline;
    if (!pl) return { missing: true };
    pl.setLoop && pl.setLoop(true);   // a PLAYING card, for the whole measure (repeat starts off since Nov 15)
    if (pl.state().state !== 'playing') pl.play && pl.play();
    // ...and the bar shown that once (its Repeat lit) BEFORE the measure: a
    // control redrawn for a real change is no churn; one redrawn per frame is.
    await new Promise(r => setTimeout(r, 400));
    const seen = { controls: 0, records: 0 };
    const mo = new MutationObserver(list => {
        seen.records += list.length;
        list.forEach(m => {
            if (m.type !== 'childList') return;
            const t = m.target;
            /* A CONTROL rebuilding its own contents is the defect; the clock's
               own text is not, because the clock genuinely changes. */
            if (t.nodeType === 1 && t.closest && t.closest('.skfull-btn, .player-btn, .rl-speed, .rl-chips, .own-foot button')) seen.controls++;
        });
    });
    mo.observe(stage, { subtree: true, childList: true, attributes: true });
    await new Promise(r => setTimeout(r, ms));
    mo.disconnect();
    seen.playing = pl.state().state === 'playing';
    return seen;
}"""
with sync_playwright() as _spc:
    _bc = _spc.chromium.launch()
    _pc = _bc.new_context(viewport={"width": 1280, "height": 900}).new_page()
    post_public_api("churn fixture")
    browsing.goto(_pc, BASE, "/gallery")
    _pc.wait_for_timeout(1800)
    # (by a mouse, as a person does: pressed by a script, the focus it hands on is a keyboard's, which keeps a bar up)
    _pc.evaluate("() => document.querySelector('.tile').scrollIntoView({block:'center'})")
    _pc.click(".tile .skribl-inline")      # (started first: an untouched card's bar does not rise over its pill)
    _pc.wait_for_timeout(400)
    _pc.hover(".tile .tileStage")
    _pc.wait_for_timeout(300)
    browsing.full_ready(_pc)
    _pc.click(".tile .skfull-card .skfull-full", force=True)
    _pc.wait_for_timeout(900)
    _c = _pc.evaluate(_CHURN, 1500)
    check("the churn probe found a playing drawing to measure",
          not _c.get("missing") and _c.get("playing") is True,
          f"{_c!r} — a stopped player syncs on a quarter-second beat instead of "
          f"a frame, so a stopped fixture would pass this section without "
          f"exercising the case it exists for")
    check("...and no control rebuilds its own contents while it plays",
          _c.get("controls", 1) == 0,
          f"{_c.get('controls')} rebuilds of a control's children in 1.5s "
          f"— a button replaced between a mousedown and a mouseup produces no "
          f"click, which is the owner's 'it takes pushing it many times'")
    check("...and the bar's total mutation rate stays sane",
          _c.get("records", 9999) < 600,
          f"{_c.get('records')} mutation records in 1.5s — it was ~2,600 at "
          f"that rate before the writes were guarded")
    # AND THE BAR STILL RECEDES ON A CARD THAT IS NOT PLAYING, which is the
    # case a revived 400ms tick would break. That tick was dead code -- its
    # guard read the player handle at card-build time, before the player sets
    # it -- and deleting it was right rather than waking it: its stopped
    # branch called peek(false), which CLEARS and re-arms the 2.6s fade, so a
    # 400ms beat would re-arm it forever and a stopped card's bar would never
    # fall. This row fails if anyone puts it back.
    _stopfade = _pc.evaluate("""async () => {
        const t = document.querySelector('.tile');
        const stage = t.querySelector('.tileStage');
        const box = stage.querySelector('.skribl-inline');
        const pl = box && box._skriblInline;
        if (!pl) return { missing: true };
        if (pl.pause) pl.pause();
        await new Promise(r => setTimeout(r, 200));
        /* Raise the bar the way a finger does, then leave it alone. */
        stage.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }));
        await new Promise(r => setTimeout(r, 200));
        const raised = t.classList.contains('ctl-on');
        await new Promise(r => setTimeout(r, 3200));
        return { raised, still: t.classList.contains('ctl-on'),
                 playing: pl.state().state === 'playing' };
    }""")
    check("a stopped card raises its bar on a tap",
          _stopfade.get("raised") is True, f"{_stopfade!r}")
    check("...and lets it recede again without anything else happening",
          _stopfade.get("still") is False,
          f"{_stopfade!r} — a bar still up 3.2s after the only tap means "
          f"something is re-arming the fade on a beat, which is what the dead "
          f"400ms tick did on the stopped branch it never reached")
    # A MOUSE CLICK MUST NOT PIN THE BAR, which is the CSS twin of the
    # `focusin` fix and the half the owner caught still broken: "shouldn't
    # those controls fade out? they don't." A click focuses the player element
    # (tabindex="0"), so `.tileStage:focus-within` matched for the life of the
    # page and held the footer at opacity 1 however correctly the JS timer had
    # already dropped `.ctl-on`.
    #
    # A REAL MOUSE, NOT `.focus()`. The first draft of this row focused the
    # player in script and FAILED against a fixed tree: Chromium can treat a
    # programmatic focus as a keyboard one, so `:focus-visible` matched and the
    # JS pinned the bar exactly as it should for a tab key. Only a real press
    # produces the pointer focus this row is about.
    #
    # AND WITH THE POINTER MOVED AWAY, because `:hover` legitimately holds the
    # bar while it is on the artwork -- measuring under the cursor would pass
    # on the broken tree too.
    # A PAGE OF ITS OWN. The card above is in FULL SCREEN by now, and an
    # immersive stage is `position: fixed; inset: 0` -- it covers the whole
    # viewport, so there is nowhere to move the pointer "off the card" and
    # `:hover` stays true wherever it goes. The first draft measured that and
    # read it as the bug.
    _pf = _bc.new_context(viewport={"width": 1280, "height": 900}).new_page()
    browsing.goto(_pf, BASE, "/gallery")
    _pf.wait_for_timeout(1800)
    _stg = _pf.evaluate("""() => {
        const t = document.querySelector('.tile');
        t.scrollIntoView({ block: 'center' });
        const r = t.querySelector('.tileStage').getBoundingClientRect();
        return { x: Math.round(r.x + r.width / 2), y: Math.round(r.y + r.height / 2) };
    }""")
    _pf.mouse.move(_stg["x"], _stg["y"])
    _pf.wait_for_timeout(150)
    _pf.mouse.click(_stg["x"], _stg["y"])
    _pf.wait_for_timeout(400)
    _focused = _pf.evaluate("""() => {
        const s = document.querySelector('.tile .tileStage');
        return s.contains(document.activeElement);
    }""")
    check("a real click leaves focus inside the stage, as it does in a browser",
          _focused is True,
          "focus did not land inside the stage, so this row cannot see the bug "
          "it exists for")
    _pf.mouse.move(4, 4)            # off the card: `:hover` must stop applying
    _pinned = _until(_pf, """() => {
        const t = document.querySelector('.tile');
        const f = t.querySelector('.skfull-card');
        return { ctlOn: t.classList.contains('ctl-on'),
                 opacity: getComputedStyle(f).opacity,
                 hovered: t.querySelector('.tileStage').matches(':hover') };
    }""", "v.opacity === '0' && v.hovered === false")
    check("...and the bar recedes once the pointer leaves, not pinned by that focus",
          _pinned.get("opacity") == "0" and _pinned.get("hovered") is False,
          f"{_pinned!r} — opacity 1 with the pointer away and ctl-on false is "
          f"the CSS holding the bar open on `:focus-within` after the JS has "
          f"correctly let go")
    _pf.close()
    _pc.close()
    _bc.close()


print("\nGALLERY — a drawing taken down is not on the gallery you come Back to")
# THE OWNER ASKED whether a drawing deleted in the Library should leave the
# Gallery. It does: Delete removes the post and every later listing omits it.
# But Gallery -> Library -> Delete -> Back showed it again, two ways:
#
#   * THE LISTING CAME FROM THE BROWSER'S OWN COPY. It carried no
#     Cache-Control, and a history load prefers a stored response, fresh or
#     not: the Back read GET /api/skribls from disk (fromDiskCache, measured)
#     and listed the deleted post. no-store is the one directive a history
#     load cannot reuse.
#   * A PAGE RESTORED FROM MEMORY RUNS NOTHING AGAIN. Safari and Chrome keep
#     whole pages for Back (the back-forward cache). Headless Chromium will
#     not (BackForwardCacheDisabledForDelegate), so the restore is driven with
#     the event a browser fires for one, pageshow with persisted set.
#     NOT TESTED HERE: a real restore, in WebKit or in any browser.
#
# The partial-answer rows hand the page a crafted listing, because only an
# answer that stops short can show which absences the page may believe.
def _owned_post(title):
    """A public post and the key that can take it down."""
    pts = [{"x": 120 + i * 40, "y": 140 + (i % 3) * 30, "color": "#7c5cff",
            "size": 12, "t": i * 120} for i in range(12)]
    body = {"title": title, "version": 2, "schemaVersion": 2, "visibility": "public",
            "playbackMode": "replay", "frames": [{"strokes": pts, "strokeGroups": [len(pts)]}],
            "canvasSize": {"cssWidth": 816, "cssHeight": 612}}
    req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        j = json.loads(r.read().decode())
    return {"id": j["id"], "url": j["url"], "title": title, "kind": "pad", "pages": 1,
            "visibility": "public", "tok": j["deleteToken"], "local": False,
            "has_audio": False, "at": 0}


_TILES = "() => Array.from(document.querySelectorAll('#galleryList > article.tile')).map(t => t.dataset.id)"
_SETTLED = ("() => ({ ids: Array.from(document.querySelectorAll('#galleryList > article.tile'))"
            ".map(t => t.dataset.id), idle: !document.getElementById('galleryMore').disabled })")
# What the Library's own Delete sends, sent from the page (the gallery
# carries the token the Library would, on its section's root since the
# section became one piece a host's page can hold too: after v330, B).
_TAKE_DOWN = """async ([id, tok, how]) => {
    const h = { 'Content-Type': 'application/json' }, sec = document.getElementById('skriblGallery');
    const csrf = sec.getAttribute('data-skribl-csrf');
    if (csrf) h['X-Skribl-CSRF'] = csrf;
    const body = how === 'delete' ? { deleteToken: tok } : { visibility: 'unlisted', deleteToken: tok };
    const r = await fetch(sec.getAttribute('data-skribl-api') + '/' + id,
      { method: how === 'delete' ? 'DELETE' : 'PATCH', headers: h, credentials: 'same-origin',
        body: JSON.stringify(body) });
    return r.status; }"""
_RESTORE = "() => window.dispatchEvent(new PageTransitionEvent('pageshow', { persisted: true }))"

with urllib.request.urlopen(BASE + "/api/skribls?limit=1", timeout=20) as _r:
    _cc = _r.headers.get("Cache-Control")
check("the listing is never stored: Cache-Control private, no-store",
      _cc == "private, no-store",
      f"{_cc!r} -- with no Cache-Control a Back load reuses the browser's copy "
      f"of the listing, fresh or not, and an author's own listing carries their "
      f"private posts, which no shared cache may keep (as PF-017 said of the payload)")

with sync_playwright() as _spb:
    _bb = _spb.chromium.launch()
    _cb = _bb.new_context(viewport={"width": 1280, "height": 900})
    _pb = _cb.new_page()
    _stay = _owned_post(TAG + " back stays")
    _gone = _owned_post(TAG + " back")
    _both = f"[{json.dumps(_stay['id'])}, {json.dumps(_gone['id'])}]"
    browsing.goto(_pb, BASE, "/gallery")
    _before = _until(_pb, _SETTLED, f"v.idle && {_both}.every(i => v.ids.includes(i))")
    check("the gallery lists two new public drawings (the Back row's precondition)",
          all(i in (_before or {}).get("ids", []) for i in (_stay["id"], _gone["id"])), str(_before))
    _pb.evaluate("(e) => localStorage.setItem('skribl_posted_v1', JSON.stringify(e))", [_gone])
    browsing.goto(_pb, BASE, "/library")
    _del = f'.posted-row[data-id="{_gone["id"]}"] .posted-delete'
    _pb.wait_for_selector(_del, timeout=15000)
    _pb.click(_del)
    _pb.wait_for_timeout(250)
    _pb.click(_del)
    _pb.wait_for_function("(id) => !document.querySelector('.posted-row[data-id=\"' + id + '\"]')",
                          arg=_gone["id"], timeout=15000)
    _pb.go_back()
    _pb.wait_for_function("() => location.pathname.endsWith('/gallery') && "
                          "!!(window.__skriblBoot && window.__skriblBoot.gallery)", timeout=15000)
    _back = _until(_pb, _SETTLED, f"v.idle && v.ids.includes({json.dumps(_stay['id'])})")
    check("Back from deleting it in the Library: the one that stayed is listed, the deleted one is not",
          bool(_back) and _stay["id"] in _back.get("ids", []) and _gone["id"] not in _back.get("ids", []),
          f"{_back!r} -- the deleted drawing came back with the page")

    # RESTORED FROM MEMORY: fresh drawings; one is deleted and one made link
    # only behind the page's back, then the browser's restore event. Three
    # more are posted first so the short answers below have four tiles to
    # work on even on an empty database.
    for _w in ("one", "two", "three"):
        _owned_post(TAG + " restore filler " + _w)
    _a, _b, _k = (_owned_post(TAG + " restore " + w) for w in ("gone", "linkonly", "kept"))
    browsing.goto(_pb, BASE, "/gallery")
    _until(_pb, _SETTLED, f"v.idle && [{json.dumps(_a['id'])}, {json.dumps(_k['id'])}]"
                          f".every(i => v.ids.includes(i))")
    _pb.evaluate("() => document.querySelectorAll('#galleryList > article.tile')"
                 ".forEach((t, i) => { t.__seen = i; })")
    _order = _pb.evaluate(_TILES)
    _st = [_pb.evaluate(_TAKE_DOWN, [_a["id"], _a["tok"], "delete"]),
           _pb.evaluate(_TAKE_DOWN, [_b["id"], _b["tok"], "patch"])]
    _pb.evaluate(_RESTORE)
    _after = _until(_pb, _TILES, f"!v.includes({json.dumps(_a['id'])}) && !v.includes({json.dumps(_b['id'])})")
    check("restored from memory: the deleted tile and the link-only tile come off; the rest stay",
          _st == [204, 200] and _after == [i for i in _order if i not in (_a["id"], _b["id"])],
          f"take-downs answered {_st}; before {len(_order)} tiles, after {len(_after or [])}: "
          f"gone listed {_a['id'] in (_after or [])}, link-only listed {_b['id'] in (_after or [])}")
    _same = _pb.evaluate("() => Array.from(document.querySelectorAll('#galleryList > article.tile'))"
                         ".every(t => typeof t.__seen === 'number')")
    check("...and the tiles that stay are the same tiles: nothing is rebuilt, so the place is kept",
          _same is True, "a tile without its mark was built again -- a reload of the grid, which "
                         "empties it and loses where somebody was")

    # AN ANSWER THAT STOPS SHORT. Newest first, a missing tile ABOVE one the
    # answer names is gone; one below the last it names is not known.
    _shown = _pb.evaluate(_TILES)
    check("the short answers have four tiles to work on (their precondition)",
          len(_shown) >= 4, f"{len(_shown)} tiles")
    _hole, _tail = _shown[1], _shown[-1]
    _crafted = {"items": [{"id": i} for i in _shown if i not in (_hole, _tail)], "next_cursor": "more"}
    _pb.route("**/api/skribls?*", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(_crafted)))
    _pb.evaluate(_RESTORE)
    _short = _until(_pb, _TILES, f"!v.includes({json.dumps(_hole)})")
    check("a short answer, newest first: the tile above a named one comes off, the last one stays",
          _short is not None and _hole not in _short and _tail in _short,
          f"hole listed {_hole in (_short or [])}, tail listed {_tail in (_short or [])}")
    _pb.unroute("**/api/skribls?*")
    _pb.click(".tabs .tab[data-sort='hot']")
    _hot = _until(_pb, _SETTLED, "v.idle && v.ids.length > 2")
    _hids = (_hot or {}).get("ids", [])
    _crafted = {"items": [{"id": i} for i in _hids[:1] + _hids[2:]], "next_cursor": "more"}
    _pb.route("**/api/skribls?*", lambda route: route.fulfill(
        status=200, content_type="application/json", body=json.dumps(_crafted)))
    _pb.evaluate(_RESTORE)
    _pb.wait_for_timeout(700)
    check("...and under Hot, which reorders by plays, only the whole list can say: nothing comes off",
          len(_hids) > 2 and _pb.evaluate(_TILES) == _hids,
          f"{len(_hids)} tiles; {_pb.evaluate(_TILES) == _hids}")
    _pb.unroute("**/api/skribls?*")

    _asked = []
    _pb.on("request", lambda r: _asked.append(r.url) if "/api/skribls?" in r.url else None)
    _pb.evaluate("() => window.dispatchEvent(new PageTransitionEvent('pageshow', { persisted: false }))")
    _pb.wait_for_timeout(700)
    check("an ordinary pageshow asks nothing: the first load already did",
          _asked == [], str(_asked))
    _bb.close()


# ---------------------------------------------------------------------------
print("\nGALLERY — on a phone each card takes its drawing's shape; on a desk the frames line up")
# THE OWNER'S PICK C from the Gallery mock: "A (and C)". Every tile was a 16:9
# box with the drawing letterboxed in it, the space beside it the player's
# dark ground -- a tall drawing on a phone was a stripe between two black bars.
# Now, one card to a row (the grid's own breakpoint), the box takes its
# drawing's shape, as a post does; two to a row the boxes stay 16:9 so a row's
# drawings line up, the ground beside a drawing is the card's colour and the
# frame has no line. The player does the shaping (inlineplayer.js me.shape) and
# must frame the picture before Play again for the new box, since its
# percentages are shares of the box: a shape switched without that leaves the
# share card framed for a box that is no longer there.
#
# Four canvas shapes and one post that never said its size, which keeps 16:9
# everywhere. "Where the picture shows" is the poster's box less its clip;
# "where the drawing will be" is the drawing contained in the inside of the
# box. Size and position, which coordinates can answer. Up to about 2.6 px
# apart is the card's plate hairline, scaled up; a picture still framed for
# the box it left measured 43 to 123 px off.
def _shaped_post(title, size):
    pts = [{"x": 60 + i * 30, "y": 80 + (i % 4) * 40, "color": "#7c5cff",
            "size": 10, "t": i * 90} for i in range(14)]
    body = {"title": title, "version": 2, "schemaVersion": 2, "visibility": "public",
            "playbackMode": "replay", "frames": [{"strokes": pts, "strokeGroups": [len(pts)]}]}
    if size:
        body["canvasSize"] = {"cssWidth": size[0], "cssHeight": size[1]}
    req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read().decode())["id"]


_CSIZES = [(531, 944), (816, 612), (707, 707), (944, 531)]
_cids = [_shaped_post(f"{TAG} shape {w}x{h}", (w, h)) for w, h in _CSIZES]
_cnone = _shaped_post(f"{TAG} shape unsaid", None)
_CMEASURE = r"""(ids) => ids.map(id => {
  const t = document.querySelector('#galleryList > article.tile[data-id="' + id + '"]');
  if (!t) return { id: id, missing: true };
  const box = t.querySelector('.skribl-inline'), r = box.getBoundingClientRect(), cs = getComputedStyle(box);
  const pw = +box.dataset.skriblW || 0, ph = +box.dataset.skriblH || 0;
  const b = parseFloat(cs.borderTopWidth) || 0;
  const inn = { x: r.left + b, y: r.top + b, w: r.width - 2 * b, h: r.height - 2 * b };
  let want = null;
  if (pw && ph) {
    const k = Math.min(inn.w / pw, inn.h / ph), w = pw * k, h = ph * k;
    want = { x: inn.x + (inn.w - w) / 2, y: inn.y + (inn.h - h) / 2, w: w, h: h };
  }
  const img = box.querySelector('.skribl-inline-poster'), ir = img.getBoundingClientRect();
  const m = /inset\(([^)]*?)(?:\s+round[^)]*)?\)/.exec(getComputedStyle(img).clipPath || '');
  let shown = null;
  if (m) {
    const v = m[1].trim().split(/\s+/).map(x => parseFloat(x) / 100);
    const tp = v[0], rp = v.length > 1 ? v[1] : v[0], bp = v.length > 2 ? v[2] : v[0];
    const lp = v.length > 3 ? v[3] : rp;
    shown = { x: ir.left + lp * ir.width, y: ir.top + tp * ir.height,
              w: ir.width * (1 - lp - rp), h: ir.height * (1 - tp - bp) };
  }
  const off = want && shown ? Math.max(Math.abs(shown.x - want.x), Math.abs(shown.y - want.y),
      Math.abs(shown.x + shown.w - want.x - want.w), Math.abs(shown.y + shown.h - want.y - want.h)) : null;
  const fill = want ? (want.w * want.h) / (inn.w * inn.h) : null;
  return { id: id, pw: pw, ph: ph, shaped: box.classList.contains('is-shaped'),
           ar: r.width / r.height, w: +r.width.toFixed(1), h: +r.height.toFixed(1),
           off: off === null ? null : +off.toFixed(2), fill: fill === null ? null : +fill.toFixed(4),
           ground: cs.backgroundColor, card: getComputedStyle(t).backgroundColor,
           line: cs.borderTopColor };
})"""
_CCOLS = ("() => getComputedStyle(document.getElementById('galleryList'))"
          ".gridTemplateColumns.split(' ').filter(Boolean).length")
_CREADY = """(ids) => ids.every(id => {
  const i = document.querySelector('#galleryList > article.tile[data-id="' + id + '"] img.skribl-inline-poster');
  return i && i.complete && i.naturalWidth > 0; })"""
_ALL = _cids + [_cnone]


def _alpha(c):
    m = re.match(r"rgba?\(([^)]*)\)", c or "")
    parts = [x.strip() for x in (m.group(1).split(",") if m else [])]
    return float(parts[3]) if len(parts) == 4 else (1.0 if parts else None)


def _cfacts(rows, sized):
    return "; ".join(f"{r['pw']}x{r['ph']} {r['w']}x{r['h']} shaped={r['shaped']} off={r['off']}"
                     for r in rows if (r.get("pw") > 0) == sized and not r.get("missing"))


def _gallery_at(cb, theme, **vp):
    ctx = cb.new_context(color_scheme=theme, **vp)
    pg = ctx.new_page()
    browsing.goto(pg, BASE, f"/gallery?theme={theme}", require_boot=False)
    pg.wait_for_function(_CREADY, arg=_ALL, timeout=15000)
    return ctx, pg


with sync_playwright() as _cp:
    _cb = _cp.chromium.launch()
    for _theme in ("light", "dark"):
        _ctx, _pg = _gallery_at(_cb, _theme, viewport={"width": 402, "height": 874},
                                device_scale_factor=2, is_mobile=True, has_touch=True)
        _rows, _cols = _pg.evaluate(_CMEASURE, _ALL), _pg.evaluate(_CCOLS)
        _sized = [r for r in _rows if r.get("pw")]
        _bare = [r for r in _rows if not r.get("missing") and not r.get("pw")]
        check(f"phone, {_theme}: one card to a row, and each box takes its drawing's shape",
              _cols == 1 and len(_sized) == 4 and all(
                  r["shaped"] and abs(r["ar"] / (r["pw"] / r["ph"]) - 1) < 0.01 for r in _sized),
              f"{_cols} column(s); " + _cfacts(_rows, True))
        check("...the picture before Play lands where the drawing will, and the drawing fills its box",
              len(_sized) == 4 and all(r["off"] is not None and r["off"] <= 3 and r["fill"] > 0.99
                                       for r in _sized),
              "; ".join(f"{r['pw']}x{r['ph']}: {r['off']} px off, fills {r['fill']}" for r in _sized))
        check("...a drawing that never said its size keeps the 16:9 box",
              len(_bare) == 1 and not _bare[0]["shaped"] and abs(_bare[0]["ar"] / (16 / 9) - 1) < 0.01,
              str([(r["w"], r["h"], r["shaped"]) for r in _bare]))
        check("...and the ground behind a drawing is the card's own colour, not a dark box",
              len(_rows) == 5 and all(not r.get("missing") and r["ground"] == r["card"] for r in _rows),
              str(sorted({(r.get("ground"), r.get("card")) for r in _rows})))
        _ctx.close()

    for _theme in ("light", "dark"):
        _ctx, _pg = _gallery_at(_cb, _theme, viewport={"width": 1280, "height": 800})
        _rows, _cols = _pg.evaluate(_CMEASURE, _ALL), _pg.evaluate(_CCOLS)
        _found = [r for r in _rows if not r.get("missing")]
        _sizes = {(r["w"], r["h"]) for r in _found}
        check(f"desk, {_theme}: two cards to a row, and every box is the same 16:9, so a row lines up",
              _cols == 2 and len(_found) == 5 and len(_sizes) == 1
              and all(not r["shaped"] and abs(r["ar"] / (16 / 9) - 1) < 0.005 for r in _found),
              f"{_cols} column(s); boxes {sorted(_sizes)}; shaped "
              f"{[r['shaped'] for r in _found]}")
        check("...the picture before Play lands where the drawing will inside it",
              all(r["off"] is not None and r["off"] <= 3 for r in _found if r["pw"]),
              _cfacts(_rows, True))
        check("...the ground beside each drawing is the card's colour, and the frame has no line",
              len(_found) == 5 and all(r["ground"] == r["card"] and _alpha(r["line"]) == 0
                                       for r in _found),
              str(sorted({(r["ground"], r["card"], r["line"]) for r in _found})))
        _ctx.close()

    # ACROSS THE BREAKPOINT, BOTH WAYS, ON ONE PAGE: a phone turned on its side
    # or a window narrowed. The page asks the grid's own question
    # ('(max-width: 860px)'); at 860 and 861 the grid's columns and the cards'
    # shape have to agree, which is what holds the two literals together.
    _ctx, _pg = _gallery_at(_cb, "light", viewport={"width": 1280, "height": 800})
    _walk = []
    for _w in (861, 860, 861, 860):
        _pg.set_viewport_size({"width": _w, "height": 800})
        _pg.wait_for_timeout(250)
        _rows, _cols = _pg.evaluate(_CMEASURE, _ALL), _pg.evaluate(_CCOLS)
        _walk.append((_w, _cols, [r for r in _rows if r.get("pw")]))
    _agree = all(all(r["shaped"] for r in rows) if cols == 1 else not any(r["shaped"] for r in rows)
                 for _w, cols, rows in _walk)
    check("narrowed to 860px the grid is one column and every card takes its shape; at 861 it is two "
          "and none does, both ways",
          [c for _w, c, _r in _walk] == [2, 1, 2, 1] and _agree,
          "; ".join(f"{w}px: {c} col, shaped {sum(r['shaped'] for r in rows)}/4" for w, c, rows in _walk))
    check("...and the picture is framed again at every change, so it lands where the drawing will",
          all(r["off"] is not None and r["off"] <= 3 for _w, _c, rows in _walk for r in rows),
          "; ".join(f"{w}px: " + ", ".join(str(r["off"]) for r in rows) for w, _c, rows in _walk))
    _lines = []
    for _w in (861, 860):
        _pg.set_viewport_size({"width": _w, "height": 800})
        _pg.wait_for_timeout(250)
        _lines.append((_w, _alpha(_pg.evaluate(
            "() => getComputedStyle(document.querySelector('#galleryList .skribl-inline')).borderTopColor"))))
    check("...and the frame's line follows: none two to a row, the player's own one to a row, as mocked",
          _lines[0][1] == 0 and (_lines[1][1] or 0) > 0, str(_lines))
    _ctx.close()
    _cb.close()


passed = sum(1 for r in results if r[0])
print("\n" + "=" * 62 + f"\n{passed}/{len(results)} passed")
sys.exit(0 if passed == len(results) else 1)
