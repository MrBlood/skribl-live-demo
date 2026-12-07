"""Drag-to-reorder, and per-page hold (the first payload-format change).

`hold` is the first new payload field since the frame format itself, so the whole
suite is built around one rule: **it must be additive in both directions.**

  - A page with no `hold` reads as 1, so every Skribl posted before v109 plays
    exactly as it always did.
  - `hold` is written ONLY when it is greater than 1, so an animation with no
    holds serialises to the same bytes as before — asserted below by comparing a
    real payload against the pre-v109 shape.
  - A v109 payload opened by an older player degrades to uniform timing rather
    than breaking, because an unknown field is simply ignored.

Timing is verified off the GIF byte stream: per-frame delays are readable there,
which makes the exported file the oracle for what "hold" actually means. A state
check would prove nothing about the encoders.

The length beside Flip's Play is one pass as it plays (lib/holdtiming.js plan:
a page that draws itself as long as its strokes took), and while playing it is
read off the page on screen, every frame: forward but where the pages go round,
from the page Play starts on, through a pause, a new speed and a scrub, waiting
at a page's end for a late one (it counted pages over fps, and with a drawing
page it flickered). The page before a drawing page is up for its own time.
"""
from playwright.sync_api import sync_playwright

import os
from assertions import make_check
from playerready import await_player
import browsing
BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

results = []
check = make_check(results)


def gif_delays(b):
    """Per-frame delay (centiseconds) in order, straight out of the file."""
    flags = b[10]
    pos = 13
    if flags & 0x80:
        pos += 3 * 2 ** ((flags & 7) + 1)
    delays, pending = [], None
    while pos < len(b):
        blk = b[pos]
        if blk == 0x21:
            label = b[pos + 1]
            pos += 2
            size = b[pos]
            data = b[pos + 1:pos + 1 + size]
            pos += 1 + size
            while b[pos]:
                pos += 1 + b[pos]
            pos += 1
            if label == 0xF9:
                pending = data[1] | (data[2] << 8)
        elif blk == 0x2C:
            lf = b[pos + 9]
            pos += 10
            if lf & 0x80:
                pos += 3 * 2 ** ((lf & 7) + 1)
            pos += 1
            while b[pos]:
                pos += 1 + b[pos]
            pos += 1
            delays.append(pending)
            pending = None
        else:
            break
    return delays


def draw(pg, x0, n=10):
    b = pg.locator("#pad").bounding_box()
    pg.mouse.move(b["x"] + x0, b["y"] + 90)
    pg.mouse.down()
    for i in range(n):
        pg.mouse.move(b["x"] + x0 + i * 7, b["y"] + 95)
    pg.mouse.up()
    pg.wait_for_timeout(80)


with sync_playwright() as p:
    br = p.chromium.launch()
    ctx = br.new_context(viewport={"width": 1280, "height": 950}, accept_downloads=True)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, "/flip")
    for i in range(3):
        pg.evaluate("() => addFrame()")
        draw(pg, 70 + i * 25, 8 + i * 5)
    total = pg.evaluate("() => frames.length")

    print("\nDRAG-TO-REORDER")
    before = pg.evaluate("() => frames.map(f => f.strokes.length)")
    tiles = pg.locator("#strip .frame")
    src = tiles.nth(total - 1).bounding_box()
    dst = tiles.nth(1).bounding_box()
    pg.mouse.move(src["x"] + src["width"] / 2, src["y"] + src["height"] / 2)
    pg.mouse.down()
    # HOLD FIRST — v295. The strip scrolls the way a reorder drags, so from a
    # phone a flick along it shuffled pages and a tap that drifted six pixels
    # suppressed its own click. The reorder is armed by a ~400 ms hold now, and
    # any movement before that disarms it: a drag with no wait is a scroll, and
    # the app is meant to ignore it. This wait is the gesture, not a settle —
    # delete it and these two assertions go red because nothing moves.
    pg.wait_for_timeout(550)
    for k in range(12):
        pg.mouse.move(src["x"] + src["width"] / 2 + (dst["x"] - src["x"]) * (k + 1) / 12,
                      src["y"] + src["height"] / 2)
    pg.mouse.up()
    pg.wait_for_timeout(400)
    after = pg.evaluate("() => frames.map(f => f.strokes.length)")
    check("dragging the last page onto slot 2 moves it there",
          after[1] == before[-1] and len(after) == len(before), f"{before} -> {after}")
    check("the dragged page stays selected", pg.evaluate("() => idx") == 1,
          f"idx={pg.evaluate('() => idx')}")
    order = pg.evaluate("() => frames.map(f => f.strokes.length)")
    tiles.nth(2).click()
    pg.wait_for_timeout(250)
    check("a plain tap still selects instead of reordering",
          pg.evaluate("() => frames.map(f => f.strokes.length)") == order
          and pg.evaluate("() => idx") == 2)

    print("\nHOLD — defaults and clamping (read defensively, never trusted)")
    check("a page with no hold field reads as 1",
          pg.evaluate("() => frameHold({strokes:[],strokeGroups:[]})") == 1)
    check("hold 0 clamps up to 1", pg.evaluate("() => frameHold({hold:0})") == 1)
    check("a negative hold clamps to 1", pg.evaluate("() => frameHold({hold:-3})") == 1)
    check("garbage clamps to 1", pg.evaluate("() => frameHold({hold:'banana'})") == 1)
    check("an absurd hold clamps down to MAX_HOLD",
          pg.evaluate("() => frameHold({hold:999})") == pg.evaluate("() => MAX_HOLD"))
    check("null frame is safe", pg.evaluate("() => frameHold(null)") == 1)

    print("\nHOLD — the UI cycles and shows it")
    pg.evaluate("() => { go(0); }")
    pg.wait_for_timeout(200)
    # The page-bar Hold button retired and the BADGE on the tile is the
    # control. It was already showing the value the button cycled, on the tile
    # the value belonged to — two pieces of interface for one fact, and the
    # better-placed one was the one you could not press.
    seq = []
    for _ in range(5):
        pg.locator("#strip .frame").nth(0).locator(".holdbadge").click()
        pg.wait_for_timeout(180)
        seq.append(pg.evaluate("() => frameHold(frames[0])"))
    check("the tile's hold badge cycles 2,3,4 then wraps to 1", seq == [2, 3, 4, 1, 2], str(seq))
    check("a held page shows its badge without hovering",
          pg.evaluate("() => !!strip.children[0].querySelector('.holdbadge')")
          and pg.locator("#strip .frame").nth(0).locator(".holdbadge").is_visible())
    pg.evaluate("() => { frames[0].hold = 1; buildStrip(); }")
    pg.wait_for_timeout(150)
    # The badge still EXISTS at hold 1 — it has to, or there would be no way to
    # start a hold from the strip, which is exactly why a button used to. What
    # changes is that it is marked idle and CSS hides it unless the tile is
    # active, hovered or focused. Page 0 is the active page here, so it shows.
    check("at the default hold the badge is marked idle, not removed",
          pg.evaluate("() => strip.children[0]"
                      ".querySelector('.holdbadge').classList.contains('idle')"),
          "a badge that only appears once a hold is set cannot START one")
    check("...and an idle badge on a NON-active tile is hidden",
          not pg.locator("#strip .frame").nth(1).locator(".holdbadge").is_visible(),
          "x1 on every tile would be noise on a strip that shows drawings")

    print("\nPAYLOAD — additive in both directions")
    plain = pg.evaluate("() => JSON.stringify(serializeFlip({media:false}))")
    check("with no holds, the payload contains no 'hold' key at all",
          '"hold"' not in plain, "hold present" if '"hold"' in plain else "clean")
    pg.evaluate("() => { frames[1].hold = 3; buildStrip(); }")
    pg.wait_for_timeout(150)
    held = pg.evaluate("() => JSON.parse(JSON.stringify(serializeFlip({media:false}))).frames.map(f => f.hold)")
    check("a held page writes hold, the others stay absent",
          held[1] == 3 and held[0] is None and held[2] is None, str(held))
    check("frame shape is otherwise unchanged",
          pg.evaluate("""() => { const f=serializeFlip({media:false}).frames[0];
              return ['strokes','strokeGroups','background'].every(k => k in f); }"""))
    check("copy/paste carries the hold with the page",
          pg.evaluate("() => { const c = deepCopy(frames[1]); return frameHold(c); }") == 3)

    # THE HALF THIS SUITE WAS MISSING, and the bug that hid in it for months.
    # Everything above proves a hold is WRITTEN. Nothing asked whether it comes
    # BACK — and it did not: applyPayload rebuilt every current-format frame
    # through healFrame, which returned {strokes, strokeGroups} and dropped the
    # hold on the floor. Set a page to x3, save a draft, reopen it, and the
    # timing was silently gone. The same path restores the AUTOSAVE, so an
    # ordinary reload lost it too. Found by hand while generating a demo file
    # whose key poses were meant to be held, not by any assertion here.
    #
    # A round trip is the only shape that catches this: serialise, throw the
    # live state away, load it back, and read the hold off the RESTORED frames.
    payload = pg.evaluate("() => JSON.parse(JSON.stringify(serializeFlip({media:false})))")
    restored = pg.evaluate("""(d) => {
      frames.length = 0;
      frames.push({ strokes: [], strokeGroups: [], hold: 1 });   // wipe the state first
      applyPayload(d);
      return frames.map(f => frameHold(f));
    }""", payload)
    check("a hold SURVIVES a save and load",
          restored[1] == 3,
          f"{restored} — written faithfully and dropped on the way back in is "
          f"the shape a write-only test cannot see")
    check("...and the unheld pages come back at the default",
          restored[0] == 1 and restored[2] == 1, str(restored))

    # DRAW IS THE SAME KIND OF FIELD ON THE SAME PATH, and it had the same bug
    # from v285 on: healFrame learned `hold` in v241 and never learned `draw`,
    # so a page set to draw itself came back still after an Open or an ordinary
    # reload. The owner's background page was saved as a drawing page and
    # reopened as a still one.
    payload = pg.evaluate("""() => { frames[2].draw = true;
      return JSON.parse(JSON.stringify(serializeFlip({media:false}))); }""")
    drawn = pg.evaluate("""(d) => {
      frames.length = 0;
      frames.push({ strokes: [], strokeGroups: [], hold: 1 });
      applyPayload(d);
      const out = frames.map(f => frameDraw(f));
      frames.forEach(f => { delete f.draw; });
      return out;
    }""", payload)
    check("a page that DRAWS ITSELF survives a save and load",
          payload["frames"][2].get("draw") is True and drawn[2] is True,
          f"written {payload['frames'][2].get('draw')}, restored {drawn} — "
          f"the draft carried it and the reload dropped it, as hold's did")
    check("...and the still pages come back still",
          drawn[0] is False and drawn[1] is False, str(drawn))

    # THE THIRD LAYER, and it was empty too. This suite learned once that
    # proving a hold is WRITTEN says nothing about whether it comes BACK. The
    # same gap sat one step further out: nothing asked whether it reaches a
    # VIEWER. serializeFlip() is the draft; buildSharePayload() is the POST
    # body, and it wrote no hold at all — so a page held for four beats
    # previewed correctly, posted, and played at uniform timing for everyone
    # who opened the link. Months of Flip posts carry no holds because of it.
    #
    # Everything that existed here passed with that bug fully present: the
    # API-accepts-a-hold check posts a payload built BY HAND, and the GIF check
    # reads the EXPORT. Neither touches the editor's own Share path, which is
    # the only thing that could have failed. Adjacent to the claim, again.
    #
    # So this reads the hold off the POSTED body, from the same function the
    # Share button calls.
    posted = pg.evaluate("() => buildSharePayload().frames.map(f => f.hold)")
    check("a hold reaches the POSTED payload, not just the draft",
          posted[1] == 3,
          f"{posted} — buildSharePayload() is what a viewer gets; a hold that "
          f"lives only in serializeFlip() is one the author alone can see")
    check("...and unheld pages stay absent from the post, as in the draft",
          posted[0] is None and posted[2] is None, str(posted))

    print("\nTIMING — read out of the exported GIF, not off the state")
    fps = pg.evaluate("() => fps")
    base_cs = round(round(1000 / fps) / 10)
    pg.evaluate("() => { frames.forEach(f => f.hold = 1); frames[1].hold = 3; buildStrip(); }")
    pg.evaluate("() => openExportSheet()")
    pg.wait_for_timeout(400)
    with pg.expect_download(timeout=60000) as dl:
        pg.click("#exportGif")
    delays = gif_delays(open(dl.value.path(), "rb").read())
    check("one delay per page", len(delays) == total, f"{len(delays)} vs {total}")
    check("the held page lasts 3x the others",
          delays[1] == base_cs * 3 and delays[0] == base_cs,
          f"{delays} (base {base_cs}cs)")
    check("total GIF duration grows by exactly the extra holds",
          sum(delays) == base_cs * (total + 2), f"sum {sum(delays)}cs")

    print("\nPLAYER — a held Skribl plays; a pre-v109 one is untouched")
    # Posted through the API rather than the UI so the check is deterministic and
    # doesn't depend on the share flow's timing.
    def post(frames_payload):
        r = ctx.request.post(BASE + "/api/skribls", data={
            "title": "hold harness", "playbackMode": "flip", "fps": 12,
            "canvasSize": {"cssWidth": 640, "cssHeight": 460, "dpr": 1},
            "frames": frames_payload})
        return r.json().get("id")

    stroke = [{"x": 40, "y": 40}, {"x": 200, "y": 120}]
    held_id = post([{"strokes": stroke, "strokeGroups": [2]},
                    {"strokes": stroke, "strokeGroups": [2], "hold": 3},
                    {"strokes": stroke, "strokeGroups": [2]}])
    old_id = post([{"strokes": stroke, "strokeGroups": [2]},
                   {"strokes": stroke, "strokeGroups": [2]},
                   {"strokes": stroke, "strokeGroups": [2]}])
    check("a payload carrying hold is accepted by the API", bool(held_id), str(held_id))
    check("a pre-v109 payload (no hold anywhere) is still accepted", bool(old_id), str(old_id))

    for label, pid in (("held", held_id), ("pre-v109", old_id)):
        player = ctx.new_page()
        perrs = []
        player.on("pageerror", lambda e, _p=perrs: _p.append(str(e)))
        player.goto(f"{BASE}/s/{pid}", wait_until="load")
        # The 1800ms below is proving a NEGATIVE -- that no pageerror arrives --
        # and a window for that is legitimate. What was wrong is where it
        # started: on a slow API most of it was spent loading, so the suite
        # watched for errors in a player that had not run yet.
        await_player(player, what=f"the {label} Skribl's player")
        player.wait_for_timeout(1800)
        check(f"the {label} Skribl loads in the player with no errors",
              not perrs, "; ".join(perrs[:2]))
        check(f"the {label} Skribl renders its frames",
              player.evaluate("() => !!document.getElementById('canvas')"))
        player.close()

    # ---- THE /s/ PLAYER REACHES THE END OF A DRAWING PAGE -----------------
    #
    # The same end-boundary as verify_inline's, asserted on the OTHER live
    # surface, because one does not prove the other — that assumption is what
    # let P1-M-01 ship on the feed while the editor and /s/ were correct.
    #
    # The clock owns a page over [start, end) and dueCount() releases the
    # last point at progress 1, so the live clock could never show a drawing
    # page finished: it left the page first. displayAt() holds an unfinished
    # drawing page for one more frame. The last point here is a large isolated
    # corner mark on its own stroke, so a missing endpoint cannot hide inside
    # a whole-canvas ink tolerance.
    def post_endpoint(draw):
        body = [{"x": 50 + i * 20, "y": 240, "color": "#ffffff", "size": 12,
                 "t": i * 46, "erase": False, "start": i == 0} for i in range(25)]
        tail = {"x": 590, "y": 45, "color": "#ffffff", "size": 40,
                "t": 1150, "erase": False, "start": True}
        first = {"strokes": body + [tail], "strokeGroups": [25, 1]}
        first["draw" if draw else "hold"] = True if draw else 1
        rest = {"strokes": [dict(q, y=420) for q in body[:5]],
                "strokeGroups": [5], "hold": 1}
        r = ctx.request.post(BASE + "/api/skribls", data={
            "title": "endpoint harness", "playbackMode": "flip", "fps": 6,
            "canvasSize": {"cssWidth": 640, "cssHeight": 460, "dpr": 1},
            "frames": [first, rest]})
        return r.json().get("id")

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

    ep_draw = post_endpoint(True)
    check("the /s/ endpoint fixture was posted", bool(ep_draw), str(ep_draw))
    if ep_draw:
        def watch(pid, ms):
            """(corner ink of the page rendered WHOLE, frames painted while playing).

            The reference comes from this player's own idle state, which is the
            FINISHED drawing — same document, same page, same canvas, so the
            comparison is against a real render of the very thing that must
            appear, not against a second fixture whose timing differs.

            That idle poster is also why the record is reset after play starts:
            a sampler armed before the click records the endpoint from the
            poster and then reports success whatever playback does. Measured —
            this assertion passed against a deliberately broken player until
            the reset went in.
            """
            pg2 = ctx.new_page()
            pg2.goto(f"{BASE}/s/{pid}", wait_until="load")
            # #canvas IS SERVER-RENDERED MARKUP and waiting for it proves
            # nothing about the player -- it is in the HTML before any script
            # runs. This is the row that went red against a slow API ("the idle
            # poster shows the corner mark ... (calibration)" measured 0): the
            # poster had not been drawn, and the calibration arm read that as a
            # probe which cannot see. The 1200ms stays -- letting the poster
            # SETTLE is a real wait -- and now begins once there is one.
            await_player(pg2, what="the idle-poster fixture's player")
            pg2.wait_for_timeout(1200)          # let the idle poster settle
            armed = pg2.evaluate(SAMPLER, "#canvas")
            pg2.wait_for_timeout(120)
            idle = pg2.evaluate("() => window.__f.length ? Math.max.apply("
                                "null, window.__f.map(f => f[0])) : 0")
            # #playerPlayBtn, not #playBtn: the editor's transport is present in
            # the player's markup but hidden (play-wrap[hidden]), so clicking
            # that one waits forever on an invisible button.
            pg2.click("#playerPlayBtn")
            pg2.wait_for_timeout(250)           # a few points into a 1,150ms reveal
            pg2.evaluate("() => { window.__f = []; }")
            pg2.wait_for_timeout(ms)
            got = pg2.evaluate("() => window.__f") if armed else None
            pg2.close()
            return idle, got

        idle_c, seen_s = watch(ep_draw, 1900)
        check("the /s/ sampler recorded painted frames", bool(seen_s),
              str(len(seen_s or [])))
        check("the idle poster shows the corner mark, so the probe can see it "
              "at all (calibration)", idle_c > 200, str(idle_c))
        if seen_s and idle_c > 200:
            got_c = max(f[0] for f in seen_s)
            check("on /s/ too, a Draw-on page reaches its last stroke before "
                  "the page turns", got_c > idle_c * 0.5,
                  f"during playback the corner mark peaked at {got_c}; the same "
                  f"page rendered whole is {idle_c}. The last recorded point is "
                  f"due only at progress 1 and the clock leaves the page before "
                  f"progress 1 ever arrives")

    check("no Flip page errors across the whole feature", not errs, "; ".join(errs[:2]))

    br.close()

print("\nPAGE BAR — what it says, and where it now exists at all")
# HISTORY, because the premise of this section inverted. It was written when
# every .pb-tx label hid below 560px, which left "×1" bare and left Move as two
# unlabelled arrows in a bar that also read "Page 10 / 12" — they looked like
# page navigation while actually reordering the animation. It therefore ran at a
# PHONE viewport, where the labels were gone.
#
# v227 removed the page bar from the compact surface entirely, and compact is
# every width at or below 640 — which is every width the label-hiding rules
# applied to. So the bar is never icon-only any more, and running this section
# at 390px measured a bar inside a display:none ancestor: querySelector still
# finds hidden markup, so most of these assertions were passing VACUOUSLY and
# only the one that asked about LAYOUT noticed.
#
# ⚑ FOLLOW-UP, worth a look but not fixed here: the `.pb` label-hiding rules in
# flip.css are now unreachable for the same reason. Dead CSS, to be removed with
# the rest of the breakpoint migration rather than piecemeal.
#
# It runs at a REGULAR width now, where the bar exists — and the compact half of
# the claim is asserted first, since "the bar is gone here" is the change.
with sync_playwright() as _p:
    _b = _p.chromium.launch()
    _pgc = _b.new_page(viewport={"width": 390, "height": 844})
    _pgc.goto(f"{BASE}/flip", wait_until="load")
    _pgc.wait_for_timeout(1300)
    check("at phone width there is no page bar to be icon-only",
          _pgc.evaluate("() => getComputedStyle("
                        "document.getElementById('pagebar')).display") == "none",
          "v227: the compact surface carries these operations on the tile")
    check("...and the tile carries the operations instead",
          _pgc.evaluate("() => document.querySelectorAll('#strip .pageops').length") > 0,
          "verify_compactops.py holds that surface in full")
    _pgc.close()

    _pg = _b.new_page(viewport={"width": 900, "height": 844})
    _errs = []
    _pg.on("pageerror", lambda e: _errs.append(str(e)))
    _pg.goto(f"{BASE}/flip", wait_until="load")
    _pg.wait_for_timeout(1300)
    _pg.evaluate("() => { addFrame(false); addFrame(false); }")
    _pg.wait_for_timeout(400)

    check("the bar is here at a regular width",
          _pg.evaluate("() => getComputedStyle("
                       "document.getElementById('pagebar')).display") != "none",
          "everything below measures the bar, so it has to be laid out")
    check("its labels are visible, which is the premise that inverted",
          _pg.evaluate("() => getComputedStyle("
                       "document.querySelector('#pbCopy .pb-tx')).display") != "none",
          "the icon-only case no longer exists — see the note above")
    check("#pbCopy carries a glyph beside its label",
          _pg.evaluate("() => !!document.querySelector('#pbCopy .pb-glyph svg')"),
          "the glyphs still do work even with the words present")
    check("#pbCopy's glyph is actually rendered",
          _pg.evaluate("() => { const g = document.querySelector('#pbCopy .pb-glyph');"
                       " return g && g.offsetParent !== null"
                       " && g.getBoundingClientRect().width > 4; }"),
          "present in markup but not laid out")

    # The Move buttons carry ONLY an arrow. A page RECTANGLE was once added
    # beside the arrow and reverted — at 11px a tiny rect renders as a zero, so
    # the buttons read "◀ 0". v207 replaced the ◀/▶ TEXT arrows with SVG
    # chevrons (so the page bar is uniformly SVG, no mixed text/SVG glyphs);
    # the chevron IS the arrow, not an extra glyph. Pin the real concern: no
    # <rect> in the Move glyph, and the arrow is a single chevron path.
    for _id in ("pbLeft", "pbRight"):
        _g = _pg.evaluate(f"""() => {{ const g = document.querySelector('#{_id} .pb-glyph svg'); if (!g) return null;
            return {{ rects: g.querySelectorAll('rect').length, paths: g.querySelectorAll('path').length }}; }}""")
        check(f"#{_id} glyph is a chevron arrow, not a page rectangle that reads as a zero",
              _g is not None and _g["rects"] == 0 and _g["paths"] == 1,
              f"{_g} — a <rect> here renders as a 0 at this size")
        check(f"#{_id} still names its action for assistive tech",
              "move" in (_pg.get_attribute(f"#{_id}", "aria-label") or "").lower(),
              _pg.get_attribute(f"#{_id}", "aria-label"))

    # The original concern here was that flip.js rewrites .pb-ic's textContent on
    # every render, so a glyph placed inside it would survive the first paint
    # and vanish on the first page change. v226 moved the hold to the tile, and
    # the concern moved with it and got SHARPER: buildStrip() rebuilds every
    # badge from scratch on every render, so the value has to come from the
    # frame each time rather than from the DOM that was there before.
    _pg.evaluate("() => { idx = 0; buildStrip(); render(); }")
    _pg.wait_for_timeout(200)
    _pg.locator("#strip .frame").nth(0).locator(".holdbadge").click()
    _pg.wait_for_timeout(250)
    # pbLeft, not pbRight: two addFrame() calls leave idx on the LAST page, so
    # "move right" is correctly disabled there and Playwright waits forever.
    _pg.evaluate("() => { idx = frames.length - 1; buildStrip(); render(); }")
    _pg.click("#pbLeft")
    _pg.wait_for_timeout(250)
    _pg.evaluate("() => { idx = 0; buildStrip(); render(); }")
    _pg.wait_for_timeout(300)
    check("the hold survives re-renders and page changes",
          _pg.evaluate("() => frameHold(frames[0])") == 2,
          "buildStrip rebuilds every badge, so the value must come from the frame")
    # The × is drawn since the strip went to 12px (flip.js HOLD_X): a typed one
    # sat a pixel off centre in two faces. The count beside it is still words.
    _x = _pg.evaluate("""() => { const b = document.querySelector('#strip .frame .holdbadge');
        const x = b && b.querySelector('svg.holdx'); const r = x && x.getBoundingClientRect();
        return { drawn: !!(r && r.width >= 6 && r.height >= 6), text: b ? b.textContent.trim() : null }; }""")
    check("the hold count still reads as a multiplier: a drawn × before the count",
          _x["drawn"] and _x["text"] == "2", str(_x))
    check("aria-label still names the action for screen readers",
          "move" in (_pg.get_attribute("#pbLeft", "aria-label") or "").lower(),
          _pg.get_attribute("#pbLeft", "aria-label"))
    check("no JS errors at phone width", not _errs, "; ".join(_errs[:2]))
    _b.close()

# ----------------------------------------------------------------------
# v237 — an expensive frame must not distort its NEIGHBOURS' timing.
#
# Everything above this proves a hold is written and read correctly. None of
# it asks whether the frames come out on screen for the length of time they
# were promised, and that is where the bug was: the scheduler waited a flat
# interval AFTER painting, so each frame stayed up for its interval plus
# whatever the NEXT frame cost to draw. With every page costing the same that
# is invisible. Put a blurred in-between (~6,000 points) next to a key page
# (45) and the key page held half again as long as it should.
#
# The suites for hold all passed throughout. A suite that only tests the
# direction a feature works passes forever while the feature is broken.
# ----------------------------------------------------------------------
print("\nPLAYBACK EVENNESS — a heavy frame must not stretch its neighbours")
with sync_playwright() as _p2:
    _b2 = _p2.chromium.launch()
    _t = _b2.new_page(viewport={"width": 1000, "height": 860})
    _terrs = []
    _t.on("pageerror", lambda e: _terrs.append(str(e)))
    browsing.goto(_t, BASE, "/flip")

    # Light poses with one genuinely expensive frame between them, built with
    # the app's own in-between so the cost is the real thing.
    made = _t.evaluate("""() => {
      const mk = (dy) => { const pts = [];
        for (let i = 0; i <= 40; i++)
          pts.push({ x: 120 + i * 6, y: 200 + dy, color: '#ffffff', size: 6,
                     t: i * 4, erase: false, start: i === 0 });
        return { strokes: pts, strokeGroups: [pts.length], hold: 1 }; };
      const a = mk(0), b = mk(140);
      const tw = buildTween(a, b);
      if (!tw) return null;
      frames = [a, tw, b, mk(70), mk(30)];
      idx = 0; buildStrip(); render();
      return { heavy: tw.strokes.length, light: a.strokes.length }; }""")
    check("a heavy frame was built to test with", made is not None, str(made))

    if made:
        # Anti-vacuity: if the "heavy" frame is not actually expensive to paint,
        # evenness is free and the assertions below prove nothing.
        #
        # THE THRESHOLD SAT EXACTLY ON THE MEASUREMENT, which is the same
        # pathology as a byte ratchet met exactly: green, and one hiccup from
        # red. This asked for 8x from four paints of each frame -- 1.2ms of
        # wall clock for the light one, close enough to performance.now()'s
        # resolution and to a scheduler hiccup that the ratio wandered between
        # 6.5x and 8.3x run to run on one idle box. It failed a full battery on
        # a tree whose every real assertion here passed, which is an instrument
        # calling a tree wrong.
        #
        # Measured properly -- 20 paints a batch, both frames warmed, the
        # minimum of three batches each, a minimum because noise only ever ADDS
        # time -- the true ratio is 7.8x to 8.2x, and it moves by 0.4x rather
        # than 1.8x. So 8 was not a margin above the real figure; it WAS the
        # real figure, chosen before anything measured it.
        #
        # 6x, because "far more expensive" means the same thing at 6x as at 8x
        # and neither number was ever derived from anything. What the check
        # exists to catch is a fixture whose heavy frame is not heavy -- a
        # ratio near 1 -- and 6x catches that with room for the machine to
        # breathe. The fixture was left alone deliberately: making the tween
        # denser would raise the ratio and also change what the pacing
        # assertions below are pacing.
        #
        # AND 40 PAINTS, THE MINIMUM OF FIVE (v329's seal). The v329 run read
        # 5.9x (light 0.28ms) on a tree that reads 7.7x to 9.5x on its own: a
        # light frame of a quarter of a millisecond still lets one hiccup in
        # three samples move the ratio by a third. Twice the paints and five
        # samples, and the minimum of each; the 6x line is where it was.
        #
        # AND 4x (v331's seal). The figure itself came down: seven runs alone
        # on an idle box (Chromium 153) read 7.0, 6.6, 6.6, 6.9, 12.6, 6.7
        # and 9.1x, the light frame anywhere from 0.14 to 0.29ms, and the
        # seal's own run read 5.2x (heavy 1.37ms, light 0.27ms) with every
        # pacing row green. The 6x line sat on the floor again, and more
        # samples cannot move a floor. What this catches is still a fixture
        # whose heavy frame is not heavy, near 1x (with the light frame put
        # in the heavy one's place it read 1.1x at v329 and 1x here, red);
        # 4x is a quarter under the lowest reading and four times that.
        cost = _t.evaluate("""
          () => {
            /* One batch: 40 paints (20 before v329), returned as a per-paint mean. 4 paints
               of a 0.3ms frame is 1.2ms of wall clock, which is close
               enough to performance.now()'s resolution and to a scheduler
               hiccup for the ratio to wander by a third between runs. */
            const batch = (i) => { idx = i; const t0 = performance.now();
              for (let k = 0; k < 40; k++) render();
              return (performance.now() - t0) / 40; };
            /* Warm both, then take the MINIMUM of three batches each.
               A minimum is the right estimator for a cost floor: noise
               only ever adds time, so the smallest observation is the one
               least contaminated by whatever else the box was doing. */
            batch(0); batch(1);
            const best = (i) => Math.min(batch(i), batch(i), batch(i), batch(i), batch(i));
            const light = best(0), heavy = best(1);
            return { heavy: +heavy.toFixed(2), light: +light.toFixed(2),
                     ratio: +(heavy / light).toFixed(1) }; }""")
        check("the heavy frame really is far more expensive to paint",
              cost["ratio"] >= 4,
              f"heavy {cost['heavy']}ms vs light {cost['light']}ms "
              f"({cost['ratio']}x, wanted 4x or more) — below that the frame "
              f"pacing assertions below are free and prove nothing")

        # Time frames as the viewer sees them: gap between successive
        # PRESENTATIONS. This used to wrap window.render, which was a proxy for
        # presentation that v262 broke honestly: a cached frame blits without
        # calling render at all, so the heavy frame vanished from the samples
        # after the first loop and its neighbour appeared to hold two slots.
        # playStep is the presentation itself — it runs once per shown frame,
        # blit or paint — so it is the thing to mark.
        rows = _t.evaluate("""() => new Promise(res => {
          const marks = [], orig = window.playStep;
          window.playStep = function(){ const r = orig.apply(this, arguments);
            marks.push({ t: performance.now(), i: idx }); return r; };
          fps = 12; play();
          setTimeout(() => { stop(); window.playStep = orig;
            const out = [];
            for (let k = 1; k < marks.length; k++)
              out.push({ i: marks[k-1].i, ms: marks[k].t - marks[k-1].t });
            res(out); }, 4000); })""")
        check("playback actually advanced through several frames",
              len(rows) >= 12, f"only {len(rows)} frame changes")

        if len(rows) >= 12:
            # Drop the first pass: an unpainted frame's cost is estimated, and
            # the estimate converges once each frame has been drawn.
            # Drop the first pass (an unpainted frame's cost is estimated, and
            # the estimate converges once each frame has been drawn) AND the
            # last sample, which straddles the stop() call and so measures
            # teardown rather than a frame. Leaving it in made this a flake:
            # it read 253ms on one run and passed on the next by timing luck.
            steady = rows[6:-1]
            target = 1000.0 / 12
            devs = sorted(abs(r["ms"] - target) for r in steady)
            # SECOND-worst, not worst. This asserts pacing EVENNESS, and a lone
            # frame can spike from CPU contention alone (a GC pause, another
            # suite sharing the core in a release batch) without any stretch in
            # the feature under test — which flaked the release once. Dropping
            # the single largest sample tolerates that one artefact; a real
            # stretch shows up as MANY frames off target, which the per-position
            # averages below catch and this still catches beyond one outlier.
            worst = devs[-2] if len(devs) >= 2 else devs[-1]
            heavy = [r["ms"] for r in steady if r["i"] == 1]
            near = [r["ms"] for r in steady if r["i"] == 0]
            check("no frame runs more than 25% off its target once warmed up "
                  "(one contention outlier allowed)",
                  worst < target * 0.25,
                  f"2nd-worst deviation {worst:.0f}ms from {target:.0f}ms target")
            check("the page BEFORE the heavy frame is not stretched by it",
                  near and abs(sum(near)/len(near) - target) < target * 0.25,
                  f"held {sum(near)/len(near):.0f}ms against a {target:.0f}ms target"
                  if near else "never sampled")
            check("and the heavy frame itself holds its own interval",
                  heavy and abs(sum(heavy)/len(heavy) - target) < target * 0.25,
                  f"held {sum(heavy)/len(heavy):.0f}ms against a {target:.0f}ms target"
                  if heavy else "never sampled")
    # ------------------------------------------------------------------
    # v239 — a hold must land on the page that DECLARES it, and must keep
    # working after the first time round the loop.
    #
    # Everything above proves a hold is written, read, and round-trips. None of
    # it watched a hold actually happen during playback, and two defects were
    # sitting on one line:
    #   * the delay was taken from frames[playI] AFTER playStep() advanced it,
    #     so a hold stretched the page BEFORE the one carrying it;
    #   * playI is never wrapped, so from the second loop on frames[playI] is
    #     undefined, frameHold() falls back to 1, and every hold in the
    #     document is silently ignored for the rest of playback.
    # The second one is why this has to measure a LATER pass, not the first.
    # ------------------------------------------------------------------
    print("\nHOLD IN PLAYBACK — on the right page, and on every pass")
    # _b2, not br: br belongs to an earlier sync_playwright() context that has
    # already exited, so using it here raises "Event loop is closed". This
    # block was verified standalone, in its own context, which is precisely
    # the arrangement that hides the mistake.
    hb = _b2.new_page(viewport={"width": 900, "height": 820})
    hb_errs = []
    hb.on("pageerror", lambda e: hb_errs.append(str(e)))
    browsing.goto(hb, BASE, "/flip")
    built = hb.evaluate("""() => {
      const mk = (dy) => { const p = [];
        for (let i = 0; i < 8; i++)
          p.push({ x: 150 + i * 20, y: 150 + dy, color: '#ffffff', size: 10,
                   t: i * 3, erase: false, start: i === 0 });
        return { strokes: p, strokeGroups: [p.length], hold: 1 }; };
      frames = [mk(0), mk(40), mk(80), mk(120), mk(160), mk(200)];
      frames[2].hold = 2;                     // one page, held double
      idx = 0; buildStrip(); render();
      return frames.map(f => f.hold); }""")
    check("a document with one held page was built", built == [1, 1, 2, 1, 1, 1],
          str(built))

    rows = hb.evaluate("""() => new Promise(res => {
      const marks = [], orig = window.render;
      window.render = function(){ const r = orig.apply(this, arguments);
        marks.push({ t: performance.now(), i: idx }); return r; };
      fps = 12; play();
      setTimeout(() => { stop(); window.render = orig;
        const out = [];
        for (let k = 1; k < marks.length; k++)
          out.push({ i: marks[k-1].i, ms: marks[k].t - marks[k-1].t });
        res(out); }, 4200); })""")

    # 7 hold-units per loop at 12fps is ~583ms, so 4.2s is several loops. Drop
    # the first pass entirely: that is the only one the pre-fix code got even
    # partly right, and measuring it would hide the wrap defect.
    later = rows[8:]
    seen = set(r["i"] for r in later)
    check("playback looped, so a pass AFTER the first was measured",
          len(rows) >= 16 and len(seen) >= 5,
          f"{len(rows)} frame changes, {len(seen)} distinct pages — the wrap "
          f"defect only shows after the first loop")

    def _med(idx_):
        v = sorted(r["ms"] for r in later if r["i"] == idx_)
        return v[len(v)//2] if v else None

    target = 1000.0 / 12
    held, before, plain = _med(2), _med(1), _med(4)
    check("the held page is on screen for TWO frame slots",
          held is not None and abs(held - target*2) < target*0.35,
          f"page 2 held {held:.0f}ms, expected {target*2:.0f}ms"
          if held else "never sampled")
    check("and the page BEFORE it is not the one being stretched",
          before is not None and abs(before - target) < target*0.35,
          f"page 1 held {before:.0f}ms, expected {target:.0f}ms — the hold "
          f"landed on the wrong page" if before else "never sampled")
    check("an ordinary page still gets exactly one slot",
          plain is not None and abs(plain - target) < target*0.35,
          f"page 4 held {plain:.0f}ms, expected {target:.0f}ms" if plain else "never sampled")
    check("no JS errors during held playback", not hb_errs, "; ".join(hb_errs[:2]))
    hb.close()

    check("no JS errors during timed playback", not _terrs, "; ".join(_terrs[:2]))

    # ------------------------------------------------------------------
    # THE LENGTH BESIDE PLAY (the owner: "when you draw on in slide 1 in flip
    # the time does not show accurately, it just flickers"). It counted pages
    # over fps, as if every page were one frame: a page that draws itself
    # lasts as long as its strokes took, so with one the pass read 0.3s and,
    # playing, the badge wrapped about four times a second. Now one pass as it
    # plays (lib/holdtiming.js plan), read off the page on screen. Page 1
    # draws itself over 1.6s, pages 2 and 3 are plain, at 12 a second.
    # ------------------------------------------------------------------
    print("\nTHE LENGTH BESIDE PLAY — one pass as it plays, with the pages")
    BADGE_PAGES = """() => { frames.length = 0;
      const f = newFrame(), pts = [];
      for (let j = 0; j <= 32; j++) pts.push({ x: CW * (0.1 + 0.025 * j), y: CH * 0.5, color: '#7c5cff', size: 12, t: j * 50, start: j === 0 });
      f.strokes.push(...pts); f.strokeGroups.push(pts.length); f.draw = true; frames.push(f);
      for (let k = 0; k < 2; k++) { const g = newFrame(), q = [];
        for (let j = 0; j <= 6; j++) q.push({ x: CW * (0.2 + 0.1 * j), y: CH * (0.3 + 0.2 * k), color: '#e5484d', size: 12, t: j * 5, start: j === 0 });
        g.strokes.push(...q); g.strokeGroups.push(q.length); frames.push(g); }
      fps = 12; idx = 0; buildStrip(); render(); updateToolState(); syncFlipDuration();
      const p = SkriblHold.plan(frames, fps, null);
      return { cycle: p.cycle, starts: p.starts, ms: p.slots.map((s) => p.ms[s]), words: document.getElementById('flipDuration').textContent }; }"""
    # Every frame for `ms`: the words, the badge's own reading where it gives
    # one (else the words, in ms), and the page on screen.
    BADGE_REC = """(ms) => new Promise((done) => { const el = document.getElementById('flipDuration'), out = [], t0 = performance.now();
      (function f() { out.push([performance.now() - t0, el.textContent, el.dataset.ms != null ? +el.dataset.ms : parseFloat(el.textContent) * 1000, idx]);
        if (performance.now() - t0 < ms) requestAnimationFrame(f); else done(out); })(); })"""

    def fmt(secs):
        return (f"{secs:.1f}" if secs < 9.95 else str(round(secs))) + "s"

    def badge_run(start_page=0, late_ms=0):
        bp = _b2.new_page(viewport={"width": 1280, "height": 900})
        errs = []
        bp.on("pageerror", lambda e: errs.append(str(e)))
        browsing.goto(bp, BASE, "/flip")
        if late_ms:
            # A page that comes late, as on a busy phone: the page timer's
            # every step fires that much after it was due.
            bp.evaluate("""(late) => { const st = window.setTimeout;
              window.setTimeout = function (fn, ms) { return st.call(window, fn, typeof fn === 'function' && fn.name === 'step' ? (ms || 0) + late : ms, ...[].slice.call(arguments, 2)); }; }""", late_ms)
        plan = bp.evaluate(BADGE_PAGES)
        bp.wait_for_timeout(300)
        if start_page:
            # on that page, and Play pressed from inside the page as the
            # recording starts: the page is up a twelfth of a second, which a
            # round trip from here can take on a busy box
            bp.evaluate("(i) => { idx = i; render(); setTimeout(() => document.getElementById('play').click(), 0); }", start_page)
        else:
            bp.click("#play")
        rec = bp.evaluate(BADGE_REC, 4000)
        bp.click("#play")
        bp.close()
        return plan, rec, errs

    plan, rec, errs = badge_run()
    check("Flip: the length beside Play is one pass as it plays, a page that draws itself as long as its strokes took (page 1 over 1.6s and two pages at 12 a second), not pages over fps",
          plan["cycle"] > 1500 and plan["words"] == fmt(plan["cycle"] / 1000),
          f"the pass {plan['cycle']:.0f}ms; the badge says {plan['words']} (pages over fps would be {fmt(3 / 12)})")
    wraps = sum(1 for a, z in zip(rec, rec[1:]) if z[2] < a[2] - plan["cycle"] / 2)
    back = [(round(a[0]), a[2], z[2]) for a, z in zip(rec, rec[1:]) if z[2] < a[2] - 0.5 and not z[2] < a[2] - plan["cycle"] / 2]
    passes = (rec[-1][0] - rec[0][0]) / plan["cycle"]
    check("Flip: playing, the badge counts up with the pages and goes back only where they go round, once a pass, never flickering",
          len(rec) > 60 and abs(wraps - passes) <= 1 and not back,
          f"{len(rec)} frames over {passes:.1f} passes: it went round {wraps} times; back otherwise {back[:4] or 'never'}")
    off = []
    for t, words, ms, i in rec:
        lo, hi = plan["starts"][i], plan["starts"][i] + plan["ms"][i]
        if not (lo - 30 <= ms <= hi + 30):
            off.append((round(t), i, ms))
    check("Flip: ...and every frame it says where the page on screen is in the pass, between that page's start and its end",
          not off, f"{len(off)} frames off their page, first {off[:4]}")
    check("Flip: no page errors as the badge counts", not errs, "; ".join(errs[:2]))

    plan, rec, errs = badge_run(start_page=2)
    first = [r for r in rec[:12] if r[3] == 2 and r[2] is not None and r[2] == r[2]]   # page 3's frames, once it is up
    check("Flip: Play from page 3 starts the badge at page 3's place in the pass, not at 0",
          len(first) >= 2 and all(plan["starts"][2] - 30 <= ms <= plan["starts"][2] + plan["ms"][2] + 30 for _, _, ms, _ in first),
          f"page 3 starts at {plan['starts'][2]:.0f}ms; its first frames {[(round(t), round(ms)) for t, _, ms, _ in first]}")

    # Play from page 3, the page just before the one that draws itself: it is
    # up for its own time on the first pass. The page timer takes off what
    # the next page's paint will cost, and from a drawing page's every point
    # (it paints a few a frame) that cut page 3 to about half.
    UPS = """() => new Promise((done) => { const out = [[0, idx]], t0 = performance.now(); let last = idx;
      (function poll() { if (idx !== last) { last = idx; out.push([performance.now() - t0, idx]); }
        if (performance.now() - t0 < 400) setTimeout(poll, 1); else done(out); })(); })"""
    ups_all = []
    for _ in range(2):
        bp = _b2.new_page(viewport={"width": 1280, "height": 900})
        browsing.goto(bp, BASE, "/flip")
        plan = bp.evaluate(BADGE_PAGES)
        bp.wait_for_timeout(300)
        bp.evaluate("() => { idx = 2; render(); }")
        bp.evaluate("() => setTimeout(() => document.getElementById('play').click(), 0)")
        ups = bp.evaluate(UPS)
        bp.click("#play")
        bp.close()
        ups_all.append(next((round(t) for t, i in ups[1:] if i != 2), None))
    check("Flip: Play from the page before one that draws itself, that page is up for its own time on the first pass (83ms at 12 a second), not cut short",
          all(u is not None and u >= plan["ms"][2] - 15 for u in ups_all), f"page 3 up {ups_all}ms from Play, its time {plan['ms'][2]:.0f}ms")

    plan, rec, errs = badge_run(late_ms=40)
    back = [(round(a[0]), a[2], z[2]) for a, z in zip(rec, rec[1:]) if z[2] < a[2] - 0.5 and not z[2] < a[2] - plan["cycle"] / 2]
    check("Flip: a page that comes late (its timer 40ms late, as on a busy phone) has the badge wait at the end of the page on screen, never stepping back",
          len(rec) > 60 and not back, f"back {len(back)} times, first {back[:4]}")

    # Half a second into the page that draws itself (1.6s long): paused and
    # resumed, a new speed, a scrub. Each read a moment after, in ms.
    OPS = """(op) => new Promise((done) => { const el = document.getElementById('flipDuration'), at = () => +el.dataset.ms;
      const later = (ms, f) => setTimeout(f, ms);
      later(500, () => { const was = at();
        if (op === 'pause') { pausePlay(); later(800, () => { resumePlay(); later(60, () => done([was, at()])); }); }
        else if (op === 'speed') {
          // THE BADGE'S OWN READING, AT THE MOMENT OF THE READ (flipBadgeShow), and the real
          // time between the reads: the painted value is only as fresh as the last frame, and
          // a runner that drew no frame for 70ms read it 70ms old (main red after #817).
          flipBadgeShow(); const w = at(), t0 = performance.now(); setFlipRate(2);
          later(100, () => { const painted = at(); flipBadgeShow(); const now = at(), dt = performance.now() - t0;
            setFlipRate(1); done([w, now, dt, painted]); }); }
        else { scrubToPage(1); requestAnimationFrame(() => done([was, at()])); } }); })"""
    ops = {}
    for op in ("pause", "speed", "scrub"):
        bp = _b2.new_page(viewport={"width": 1280, "height": 900})
        browsing.goto(bp, BASE, "/flip")
        plan = bp.evaluate(BADGE_PAGES)
        bp.wait_for_timeout(300)
        bp.click("#play")
        try:
            ops[op] = bp.evaluate(OPS, op)
        except Exception as e:      # a build without the badge's reading
            ops[op] = [None, str(e)[:80]]
        bp.close()
    was, now = ops["pause"]
    check("Flip: paused partway through a page and resumed, the badge carries on from where it stood, not from where the pause would have taken it",
          was is not None and 0 <= now - was <= 120, f"{was}ms at the pause, {now}ms 60ms after the resume (the pause was 800ms)")
    was, now, dt, painted = (list(ops["speed"]) + [None, None])[:4]
    # Twice the real time between the two reads, to within a timer's grain, whatever a
    # busy runner did to the 100ms; and the painted badge moving on too, so a badge
    # whose frames stopped at the new speed is still caught.
    check("Flip: a new watching speed mid-page carries the badge on from where it is, at the new speed",
          was is not None and dt is not None and abs((now - was) - 2 * dt) <= 15 and painted is not None and painted > was + 5,
          f"{was}ms, then {now}ms {dt if dt is None else round(dt)}ms into 2x (twice that is "
          f"{None if dt is None else round(2 * dt)} on); the painted badge at {painted}ms")
    was, now = ops["scrub"]
    check("Flip: scrubbed to page 2 while playing, the badge says page 2's place in the pass at once",
          was is not None and plan["starts"][1] - 30 <= now <= plan["starts"][1] + plan["ms"][1] + 30,
          f"{was}ms on page 1, then {now}ms (page 2 is {plan['starts'][1]:.0f}-{plan['starts'][1] + plan['ms'][1]:.0f}ms)")
    _b2.close()

ok = sum(1 for o, _ in results if o)
print("\n" + "=" * 60)
print(f"{ok}/{len(results)} passed")
for o, n in results:
    if not o:
        print(f"  FAILED: {n}")
raise SystemExit(0 if ok == len(results) else 1)
