"""No sheet should ever scroll sideways.

Reported from the live demo as "why does this have sliders?" — the post composer
showed a horizontal scrollbar AND a vertical one on a desktop window. Two
separate causes, both of which are the same shape: a value copied into an
override without the value it was paired with.

  HORIZONTAL. `.post-submit` had `width: calc(100% - 20px)` beside
  `margin: 2px 10px 6px`. Those two numbers have to be kept in step by hand, and
  the desktop override (`#postSheet .post-submit`) changed the margin to 12px
  and left the width alone. The button then measured 100% + 4px and the sheet
  overflowed by exactly four pixels, at EVERY desktop viewport — it was not a
  narrow-window edge case. Measured before the fix: scrollWidth 462 against
  clientWidth 458, with no child element extending past the sheet's right edge,
  which is why eyeballing the layout found nothing.

  WHY FOUR PIXELS WERE VISIBLE AT ALL. `.menu-sheet` sets `overflow-y: auto` so
  a tall sheet can scroll. Per spec, when one axis is not `visible` the other
  computes from `visible` to `auto` — so `overflow-x` became `auto` even though
  nobody wrote it anywhere in either stylesheet. A four-pixel overflow that
  would otherwise have been ignored got a scrollbar instead.

  VERTICAL. `.menu-sheet` also sets `max-height: calc(100dvh - 88px)`, where 88
  is the corner dropdown's geometry: 64px of `top` plus 24px of clearance.
  #postSheet is a CENTRED modal that sets `top: auto`, so it was reserving 64
  pixels it does not use and scrolling that much sooner than it had to.

THE ASSERTION IS THE GENERAL RULE, not the two fixes. A sheet whose content is
wider than its own scroll box is always a bug — there is nothing in any of these
dialogs a user should scroll horizontally to reach — so this checks the invariant
on every sheet it can open, at four viewports, rather than checking that one
button is 414 pixels wide. Vertical overflow is NOT asserted the same way: a
sheet taller than a short window is supposed to scroll. What is asserted there is
that the tallest sheet fits in a window it comfortably should.

  THE WRAP ROW IS THE EXCEPTION, BY DECISION. Under the picture, the Wrap row
  puts Post "one short scroll down" (DECISIONS, "Wrap, mocked", 1). This suite
  draws one line, and until Dec 4 a drawing of one line had no Wrap row, so the
  fit rows read a sheet nobody with two lines ever saw. Now every drawing has
  the row: the desk row reads the sheet with the Wrap row set aside.

POST STAYS ON THE SCREEN (the owner's B, Dec 5, of the fold mock: "Will that be
enough to keep post on page"). Wrapping paper and its settings made the sheet
far longer than a phone, and Post sat 400px and more under the screen. Now Post
is on a band of the sheet's paper pinned to its foot, and the caption folds to
"Add a caption". Read with Wrapping paper chosen, on a phone (402x874, touch)
and a short desk (1280x700), the sheet first shown to be longer than its room:
  * Post is PAINTED on the screen (elementFromPoint, never a rect) as the sheet
    opens and at every scroll down to its end.
  * The band runs edge to edge and sits on the sheet's foot, carrying the
    sheet's own room under Post (16px; 10px on a desk; the sheet's is 0).
  * One screen pixel of the paper's edge above it while anything is under it,
    and none at the sheet's end.
  * Whatever takes the focus as Tab goes through the sheet is shown above the
    band, never under it.
  * THE CAPTION FOLDS: "Add a caption", the row's width, and no field laid out
    as the sheet opens; tapped, the field glides open where the button was
    (read on every frame: several of them, none more than 40% of the way), the
    caret in it, the whole field shown above the band; under Reduce Motion it
    is simply open; opened again with words it is open, emptied it folds
    again. Added to a post (compose mode) there is no fold: the caption is
    the gallery's and opens with its tick (verify_gallery).
  * NOTHING YOU WRITE GOES UNDER THE BAND (a short desk, and again under
    Reduce Motion): written at its end, a line at a time from 30px above the
    band, the caption's foot is never under it on any frame the box grows
    (read as painted, in a ResizeObserver's turn); its grip let go 40px under
    the band, the sheet glides it back above (frames between; at once under
    Reduce Motion), painted where a press takes it again, never Post's.
  * FROM THE HOME SCREEN the band reserves the home bar (34px) under Post at
    the sheet's top and at its end; in a browser tab, only its own 16px.
"""
import math
import os
import pathlib
import socket
import subprocess
import sys
import tempfile
import time

from playwright.sync_api import sync_playwright
from assertions import make_check
import browsing

ROOT = pathlib.Path(__file__).resolve().parents[1]
PORT = 5016
BASE = f"http://127.0.0.1:{PORT}"

results = []


check = make_check(results)


FIT = """(id) => {
  const s = document.getElementById(id);
  if (!s) return null;
  const r = s.getBoundingClientRect();
  if (!s.offsetParent && getComputedStyle(s).position !== 'fixed') return null;
  if (r.width < 40) return null;                 // not laid out; see the gate
  // Name the widest child, so a failure says WHAT overflowed rather than only
  // that something did. Measured against the padding box, which is what
  // scrollWidth is relative to.
  const bl = parseFloat(getComputedStyle(s).borderLeftWidth) || 0;
  let worst = null;
  for (const el of s.querySelectorAll('*')) {
    const er = el.getBoundingClientRect();
    const rel = er.right - (r.left + bl);
    if (!worst || rel > worst.rel) {
      worst = {rel: Math.round(rel),
               what: el.tagName.toLowerCase() + (el.id ? '#' + el.id : '')};
    }
  }
  return {w: Math.round(r.width), h: Math.round(r.height),
          scrollW: s.scrollWidth, clientW: s.clientWidth,
          scrollH: s.scrollHeight, clientH: s.clientHeight,
          overflowX: getComputedStyle(s).overflowX, worst};
}"""

env = dict(os.environ, DATABASE_URL=f"sqlite:///{tempfile.mkdtemp()}/sheets.db",
           SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000",
           SECRET_KEY="harness-sheetfit")
subprocess.run([sys.executable, "-c",
                "from app import app, db; app.app_context().push(); db.create_all()"],
               cwd=ROOT, env=env, check=True, capture_output=True)
proc = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run",
                         "--port", str(PORT), "--no-reload"],
                        cwd=ROOT, env=env,
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
deadline = time.time() + 25
while time.time() < deadline:
    try:
        with socket.create_connection(("127.0.0.1", PORT), 0.5):
            break
    except OSError:
        time.sleep(0.3)
else:
    proc.kill()
    sys.exit("SKIP: instance did not start.")


def author(pg):
    """Draw a real take, because both sheets refuse to open without content."""
    box = pg.locator("#canvas").bounding_box()
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx, cy)
    pg.mouse.down()
    for i in range(30):
        a, r = (i / 30) * math.pi * 3, 20 + (i / 30) * 110
        pg.mouse.move(cx + math.cos(a) * r, cy + math.sin(a) * r * 0.7)
        if i % 10 == 0:
            pg.wait_for_timeout(80)
    pg.mouse.up()
    pg.wait_for_timeout(400)
    pg.click("#recordBtn")
    pg.wait_for_timeout(400)


VIEWPORTS = [(1280, 900), (1138, 1401), (1280, 700), (390, 844)]

try:
    with sync_playwright() as sp:
        b = sp.chromium.launch()

        print("\nSHEET FIT — nothing is reachable only by scrolling sideways")
        measured = 0
        for vw, vh in VIEWPORTS:
            pg = b.new_page(viewport={"width": vw, "height": vh})
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            browsing.goto(pg, BASE, "/skribl-pad")
            author(pg)

            for trigger, sheet_id, label in (("#postBtn", "postSheet", "post composer"),
                                             ("#menuBtn >> then >> #exportItem",
                                              "exportSheet", "export sheet")):
                try:
                    # The export sheet has no top-level button: it opens from the
                    # overflow menu, so the trigger is two clicks. Spelled out
                    # rather than guessed — an #exportBtn that does not exist
                    # fails silently through the except below and the sheet is
                    # never measured, which is exactly what happened the first
                    # time this suite ran.
                    for step in trigger.split(" >> then >> "):
                        pg.click(step, timeout=3000)
                        pg.wait_for_timeout(350)
                except Exception:
                    continue
                pg.wait_for_timeout(700)
                m = pg.evaluate(FIT, sheet_id)
                if not m:
                    pg.keyboard.press("Escape")
                    pg.wait_for_timeout(300)
                    continue
                measured += 1
                check(f"{label} at {vw}x{vh} does not scroll sideways",
                      m["scrollW"] <= m["clientW"],
                      f"scrollWidth {m['scrollW']} vs clientWidth {m['clientW']}"
                      + (f"; widest child {m['worst']['what']} reaches "
                         f"{m['worst']['rel']}" if m["worst"] else ""))
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(400)

            check(f"no uncaught error at {vw}x{vh}", not errs, "; ".join(errs)[:160])
            pg.close()

        # GATE. Every assertion above is skipped silently if a sheet never opens
        # or never lays out, and a run of zero measurements would report a clean
        # pass. Say how many were actually taken.
        check("FIXTURE GATE: sheets were actually opened and measured",
              measured >= 2 * len(VIEWPORTS),
              f"{measured} measurements across {len(VIEWPORTS)} viewports "
              f"— expected both sheets at each")

        print("\nSHEET FIT — the composer fits a window it should fit")
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        browsing.goto(pg, BASE, "/skribl-pad")
        author(pg)
        pg.click("#postBtn")
        pg.wait_for_timeout(700)
        # Not "never scrolls vertically" — a short window SHOULD scroll. The
        # claim is that the centred modal stops reserving the corner dropdown's
        # 64px of `top`, which is what made it scroll early, and that the
        # preview's reserve (styles.css, 569) adds up for everything else.
        #
        # THE WRAP ROW IS THE ONE SHORT SCROLL. It sits under the picture on
        # every drawing (from two lines at step 1, from the first line since the
        # owner's "Where", Dec 4), and the owner took it with Post "one short
        # scroll down" (DECISIONS, "Wrap, mocked", 1). This row read 776 in 776
        # until then only because its drawing is one line and had no Wrap row.
        # So the row is set aside to read the rest, and put straight back.
        m = pg.evaluate("""() => { const s = document.getElementById('postSheet'), w = document.getElementById('postWrap');
            if (!s) return null;
            const aside = !!(w && !w.hidden), was = aside ? w.style.display : '';
            if (aside) w.style.display = 'none';
            const r = { scrollH: s.scrollHeight, clientH: s.clientHeight, aside };
            if (aside) w.style.display = was;
            return r; }""")
        check("the post composer, its Wrap row set aside, does not scroll vertically at 1280x800",
              m and m["scrollH"] <= m["clientH"],
              f"content {m and m['scrollH']} in {m and m['clientH']}"
              + (" (Wrap row set aside)" if m and m["aside"] else ""))
        pg.close()

        # POST STAYS ON THE SCREEN (the owner's B, Dec 5). Read with Wrapping paper chosen: the sheet is longer than
        # its room first (the fixture's own gate), so a Post that was not pinned would be under the screen.
        print("\nSHEET FIT — Post stays on the screen, on its band at the sheet's foot")
        BAND = """() => { const s = document.getElementById('postSheet'), f = document.getElementById('postFoot'),
            b = document.getElementById('postSubmitBtn'), r = b.getBoundingClientRect(), fr = f.getBoundingClientRect(),
            sr = s.getBoundingClientRect(), cs = getComputedStyle(s), fs = getComputedStyle(f);
          const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          // the paper's edge at one screen pixel, as the sheet computes it (the edge's colour is a color() in light)
          const want = (s) => { const t = document.createElement('div'); s.appendChild(t);
            t.style.boxShadow = 'inset 0 var(--edge) 0 var(--menu-paper-edge)'; const v = getComputedStyle(t).boxShadow; t.remove(); return v; };
          return { painted: !!hit && (hit === b || b.contains(hit)) && r.bottom <= innerHeight,
                   left: Math.round((fr.left - sr.left - parseFloat(cs.borderLeftWidth)) * 10) / 10,
                   right: Math.round((sr.right - parseFloat(cs.borderRightWidth) - fr.right) * 10) / 10,
                   bar: s.offsetWidth - s.clientWidth - parseFloat(cs.borderLeftWidth) - parseFloat(cs.borderRightWidth),
                   foot: Math.round((sr.bottom - parseFloat(cs.borderBottomWidth) - fr.bottom) * 10) / 10,
                   room: fs.paddingBottom, sheet_room: cs.paddingBottom, under: f.classList.contains('is-under'),
                   edge: fs.boxShadow, want: want(s), top: Math.round(s.scrollTop), long: s.scrollHeight - s.clientHeight }; }"""
        SCROLL = "(k) => { const s = document.getElementById('postSheet'); s.scrollTo({ top: (s.scrollHeight - s.clientHeight) * k, behavior: 'instant' }); }"
        for label, opts, room in (("a phone (402x874)", dict(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True), "16px"),
                                  ("a short desk (1280x700)", dict(viewport={"width": 1280, "height": 700}), "10px")):
            pg = b.new_page(**opts)
            browsing.goto(pg, BASE, "/skribl-pad")
            author(pg)
            pg.click("#postBtn"); pg.wait_for_timeout(700)
            pg.click("#postWrapMode button[data-mode=paper]"); pg.wait_for_timeout(900)
            at = []
            for k in (0, 1 / 3, 2 / 3, 1):
                pg.evaluate(SCROLL, k); pg.wait_for_timeout(150)
                at.append(pg.evaluate(BAND))
            check(f"FIXTURE GATE: on {label}, with Wrapping paper the sheet is longer than its room (by {at[0]['long']}px), so Post"
                  " would be under the screen without its band", at[0]["long"] >= 120, str(at[0]["long"]))
            check(f"POST STAYS ON THE SCREEN on {label}: painted (elementFromPoint) as the sheet opens and at every scroll down"
                  " to its end", all(m["painted"] for m in at), str([(m["top"], m["painted"]) for m in at]))
            # EDGE TO EDGE, OR TO THE BAR'S ROOM: since Dec 9 the sheet keeps a scrollbar's room of its own where a bar
            # takes room (verify_sheetstill.py), and the band runs to it; the room is the sheet's own paper, so the
            # band still reads edge to edge, and a bar that shows stands in it. A phone's bars take none.
            check(f"...on its band, edge to edge on the sheet's foot (to the scrollbar's room where the sheet keeps one),"
                  f" the sheet's own room under Post ({room}; the sheet's 0)",
                  all(abs(m["left"]) <= 0.5 and abs(m["right"] - m["bar"]) <= 0.5 and abs(m["foot"]) <= 0.5 and m["room"] == room
                      and m["sheet_room"] == "0px" for m in at),
                  str([{k: m[k] for k in ("left", "right", "bar", "foot", "room", "sheet_room")} for m in at]))
            check(f"...one screen pixel of the paper's edge above it while anything is under it, and none at the sheet's end ({label})",
                  all(m["under"] and m["edge"] == m["want"] and m["want"] not in ("", "none") for m in at[:3])
                  and not at[3]["under"] and at[3]["edge"] == "none",
                  str([(m["top"], m["under"], m["edge"]) for m in at]) + f"; the paper's edge: {at[0]['want']}")
            if "desk" in label:
                # Tab from the sheet's top: every stop shown above the band (scroll-padding), never under it.
                pg.evaluate(SCROLL, 0); pg.wait_for_timeout(150)
                pg.focus("#postSheet .post-wrap-mode button.on"); pg.wait_for_timeout(100)
                stops = []
                for _ in range(24):
                    pg.keyboard.press("Tab"); pg.wait_for_timeout(120)
                    stops.append(pg.evaluate("""() => { const a = document.activeElement, f = document.getElementById('postFoot');
                      if (!a || !document.getElementById('postSheet').contains(a) || f.contains(a)) return null;
                      return [a.id || a.className, Math.round(a.getBoundingClientRect().bottom - f.getBoundingClientRect().top)]; }"""))
                stops = [x for x in stops if x]
                check("whatever takes the focus as Tab goes through the sheet is shown above the band, never under it (a short desk)",
                      len(stops) >= 8 and all(o <= 0.5 for _, o in stops),
                      f"{len(stops)} stops; past the band's top: {[x for x in stops if x[1] > 0.5]}")
            pg.close()

        # THE CAPTION FOLDS (the owner's B, Dec 5): "Add a caption" until it is tapped or has words.
        print("\nSHEET FIT — the caption folds to \"Add a caption\"")
        HEIGHTS = """(ms) => new Promise(done => { const f = document.getElementById('postCaptionField'), out = [];
          document.getElementById('postCaptionAdd').click(); const t0 = performance.now();
          (function step() { out.push(f.getClientRects().length ? Math.round(f.getBoundingClientRect().height * 10) / 10 : 0);
            if (performance.now() - t0 < ms) requestAnimationFrame(step); else done(out); })(); })"""
        FOLD = """() => { const a = document.getElementById('postCaptionAdd'), f = document.getElementById('postCaptionField'),
            t = document.getElementById('postTitleInput'), foot = document.getElementById('postFoot');
          const r = a.getClientRects().length ? a.getBoundingClientRect() : null;
          const hit = r && document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
          return { add: !!r && !!hit && (hit === a || a.contains(hit)), field: !!f.getClientRects().length,
                   width: r ? Math.abs(r.width - t.getBoundingClientRect().width) : null,
                   words: a.textContent.trim(), focus: document.activeElement && document.activeElement.id,
                   below: f.getClientRects().length ? Math.round(f.getBoundingClientRect().bottom - foot.getBoundingClientRect().top) : null }; }"""
        for reduce in (False, True):
            ctx = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True,
                                reduced_motion="reduce" if reduce else "no-preference")
            pg = ctx.new_page()
            browsing.goto(pg, BASE, "/skribl-pad")
            author(pg)
            pg.click("#postBtn"); pg.wait_for_timeout(700)
            pg.click("#postWrapMode button[data-mode=paper]"); pg.wait_for_timeout(900)
            pg.evaluate("() => document.getElementById('postCaptionAdd').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(250)
            first = pg.evaluate(FOLD)
            hs = pg.evaluate(HEIGHTS, 700)
            pg.wait_for_timeout(700)
            after = pg.evaluate(FOLD)
            if not reduce:
                end = hs[-1] if hs else 0
                steps = [max(0, y - x) / ((end - hs[0]) or 1) for x, y in zip(hs, hs[1:])]
                check("as the sheet opens the caption is \"Add a caption\", painted, the row's width, and no field is laid out",
                      first["add"] and not first["field"] and first["width"] is not None and first["width"] <= 1
                      and first["words"] == "Add a caption", str(first))
                check("tapped, the field glides open where the button was (several frames, none more than 40% of the way),"
                      " the caret in it, the whole field shown above the band",
                      len(set(hs)) >= 5 and max(steps or [1]) <= 0.4 and hs[0] < end and after["field"] and not after["add"]
                      and after["focus"] == "postCaptionInput" and after["below"] is not None and after["below"] <= 0.5,
                      f"heights {hs[:24]}; after {after}")
                # Words stay: opened again it is open; emptied, it folds again.
                pg.keyboard.type("Three whiskers on each side.")
                pg.keyboard.press("Escape"); pg.wait_for_timeout(600)
                pg.click("#postBtn"); pg.wait_for_timeout(900)
                kept = pg.evaluate(FOLD)
                pg.evaluate("() => { const t = document.getElementById('postCaptionInput'); t.value = ''; t.dispatchEvent(new Event('input')); }")
                pg.keyboard.press("Escape"); pg.wait_for_timeout(600)
                pg.click("#postBtn"); pg.wait_for_timeout(900)
                # (It opens at its head since Dec 29, wherever it was scrolled to the last time: the row is gone to, as above.)
                pg.evaluate("() => document.getElementById('postCaptionAdd').scrollIntoView({ block: 'center' })"); pg.wait_for_timeout(250)
                emptied = pg.evaluate(FOLD)
                check("opened again with words the caption is open; emptied, it folds again",
                      kept["field"] and not kept["add"] and not emptied["field"] and emptied["add"],
                      f"with words {kept}; emptied {emptied}")
            else:
                check("Reduce Motion: tapped, the field is simply open, at its height from the first frame, the caret in it",
                      hs and hs[0] > 60 and len(set(hs)) == 1 and after["focus"] == "postCaptionInput", f"heights {hs[:8]}; after {after}")
            ctx.close()
        import urllib.request
        composed = urllib.request.urlopen(BASE + "/skribl-pad?compose=1", timeout=20).read().decode()
        check("added to a post (compose mode) there is no fold: the caption is the gallery's, and opens with its tick",
              'id="postCaptionAdd"' not in composed and 'id="postCaptionField"' in composed, "")

        # NOTHING YOU WRITE GOES UNDER POST'S BAND (the owner's B, Dec 5). verify_ux's grip row found it: on Flip's
        # desk the caption's grip, let go 60px lower, sat under the band, and a press to take it again was Post's.
        # And written at its end, each new line eased the box's foot under the band (up to 23px) until the next key.
        print("\nSHEET FIT — the caption's foot stays above the band, as you write and as you let go of its grip")
        OVER = "() => { const t = document.getElementById('postCaptionInput'), f = document.getElementById('postFoot'); return Math.round((t.getBoundingClientRect().bottom - f.getBoundingClientRect().top) * 10) / 10; }"
        NEAR = "(gap) => { const t = document.getElementById('postCaptionInput'), f = document.getElementById('postFoot'), s = document.getElementById('postSheet'); s.scrollTop += t.getBoundingClientRect().bottom - f.getBoundingClientRect().top + gap; }"
        # Every frame the box changes size, read after that frame's own work and its layout (a ResizeObserver's
        # turn comes just before the paint): how far the box's foot is past the band's top, as painted.
        SIZES = """() => { const t = document.getElementById('postCaptionInput'), f = document.getElementById('postFoot'); window.__seen = [];
          new ResizeObserver(() => window.__seen.push(Math.round((t.getBoundingClientRect().bottom - f.getBoundingClientRect().top) * 10) / 10)).observe(t); }"""
        # Every frame from the let-go, read after it is painted: the foot past the band's top, and the sheet's scroll.
        FRAMES = """(ms) => new Promise(done => { const t = document.getElementById('postCaptionInput'), f = document.getElementById('postFoot'),
            s = document.getElementById('postSheet'), out = [], t0 = performance.now();
          (function tick() { requestAnimationFrame(() => setTimeout(() => { out.push([Math.round((t.getBoundingClientRect().bottom - f.getBoundingClientRect().top) * 10) / 10, Math.round(s.scrollTop * 10) / 10]);
            if (performance.now() - t0 < ms) tick(); else done(out); }, 0)); })(); })"""
        GRIP = """() => { const g = document.getElementById('postCaptionGrip'), r = g.getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 2;
          const hit = document.elementFromPoint(x, y); return { x, y, painted: !!hit && (hit === g || g.contains(hit)), by: hit ? (hit.id || hit.className) : null }; }"""
        for reduce in (False, True):
            how = "Reduce Motion: " if reduce else ""
            ctx = b.new_context(viewport={"width": 1280, "height": 700}, reduced_motion="reduce" if reduce else "no-preference")
            pg = ctx.new_page()
            browsing.goto(pg, BASE, "/skribl-pad")
            author(pg)
            pg.click("#postBtn"); pg.wait_for_timeout(700)
            pg.click("#postWrapMode button[data-mode=paper]"); pg.wait_for_timeout(900)
            pg.click("#postCaptionAdd"); pg.wait_for_timeout(700)
            # Written at its end, a line at a time, from 30px above the band: the box grows down past where the band is.
            pg.evaluate(NEAR, 30); pg.wait_for_timeout(250)
            o0, h0 = pg.evaluate(OVER), pg.evaluate("() => document.getElementById('postCaptionInput').offsetHeight")
            top0 = pg.evaluate("() => document.getElementById('postSheet').scrollTop")
            pg.evaluate(SIZES)
            for i in range(6):
                pg.keyboard.type(f"Line {i + 1}, written at its end"); pg.keyboard.press("Enter"); pg.wait_for_timeout(350)
            seen = pg.evaluate("() => window.__seen")
            grew = pg.evaluate("() => document.getElementById('postCaptionInput').offsetHeight") - h0
            moved = round(pg.evaluate("() => document.getElementById('postSheet').scrollTop") - top0)
            check(f"{how}FIXTURE GATE: on a short desk (1280x700) with Wrapping paper, the caption's foot 30px above the band,"
                  f" and the lines written grow the box by more than that ({grew}px)",
                  abs(o0 + 30) <= 1 and grew > 60 and len(seen) >= 3, f"foot {o0}px past the band; grew {grew}px; {len(seen)} sizes")
            check(f"{how}WRITTEN AT ITS END, the caption's foot is never under Post's band: every frame the box grows, as painted"
                  f" (the sheet moved {moved}px with it)",
                  seen and max(seen) <= 1 and moved >= grew - 30 - 2, f"past the band's top: worst {max(seen or [0])}px; {seen[:30]}")
            # Let go under the band: the foot 20px above it, the grip dragged 60px down (40px under it), then let go.
            pg.evaluate("() => document.activeElement && document.activeElement.blur()")
            pg.evaluate(NEAR, 20); pg.wait_for_timeout(250)
            g = pg.evaluate(GRIP)
            pg.mouse.move(g["x"], g["y"]); pg.mouse.down(); pg.mouse.move(g["x"], g["y"] + 60, steps=8)
            under, s0 = pg.evaluate(OVER), pg.evaluate("() => document.getElementById('postSheet').scrollTop")
            pg.mouse.up()
            fr = pg.evaluate(FRAMES, 700)
            after = pg.evaluate(GRIP)
            end = fr[-1][1] if fr else s0
            between = sorted(set(y for _, y in fr if min(s0, end) + 0.5 < y < max(s0, end) - 0.5))
            if not reduce:
                check("LET GO UNDER THE BAND, the caption's grip glides back above it (read on every frame: frames between),"
                      " painted where a press takes it again, never Post's",
                      under >= 30 and fr and fr[-1][0] <= 0.5 and len(between) >= 1 and after["painted"],
                      f"let go {under}px under; frames {fr[:16]}; between {between}; the grip's place painted by {after['by']}")
            else:
                check("Reduce Motion: let go under the band, the grip is above it at once, painted",
                      under >= 30 and fr and fr[0][0] <= 0.5 and not between and after["painted"],
                      f"let go {under}px under; frames {fr[:8]}; the grip's place painted by {after['by']}")
            ctx.close()

        # FROM THE HOME SCREEN, THE SHEET CLEARS THE HOME BAR (owner's iPhone:
        # the Post sheet's last row sat under the home bar and nothing scrolled
        # to it). iOS reports the inset as 0 there (no viewport-fit=cover), so
        # lib/homescreen.js marks the page data-skribl-app and the sheet reserves
        # 34px itself. The class is set here as the app would set it: this
        # browser cannot be a Home Screen app.
        print("\nSHEET FIT — from the Home Screen, the Post sheet clears the home bar")
        for _app in (True, False):
            pg = b.new_page(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
            if _app:
                pg.add_init_script("document.addEventListener('DOMContentLoaded', () => document.documentElement.setAttribute('data-skribl-app', ''))")
            browsing.goto(pg, BASE, "/skribl-pad")
            author(pg)
            pg.click("#postBtn"); pg.wait_for_timeout(700)
            # Read at the sheet's top and at its end: Post is pinned to the sheet's foot on its band (POST STAYS ON THE
            # SCREEN, above), which carries the sheet's room under it, the home bar's included; the owner's bug was a
            # last row that nothing scrolled clear of.
            ms = []
            for k in (0, 1):
                pg.evaluate("(k) => { const s = document.getElementById('postSheet'); s.scrollTo({ top: s.scrollHeight * k, behavior: 'instant' }); }", k)
                pg.wait_for_timeout(150)
                ms.append(pg.evaluate("""() => { const s = document.getElementById('postSheet'), b = document.getElementById('postSubmitBtn');
                    return { pad: parseFloat(getComputedStyle(document.getElementById('postFoot')).paddingBottom),
                             gap: innerHeight - b.getBoundingClientRect().bottom,
                             fits: s.getBoundingClientRect().bottom <= innerHeight + 0.5 }; }"""))
            if _app:
                check("402x874 from the Home Screen: Post's band reserves the home bar (34px) under it, at the sheet's top and at its end",
                      all(m["pad"] >= 16 + 34 and m["gap"] >= 34 + 16 - 1 and m["fits"] for m in ms), str(ms))
            else:
                check("...and in a browser tab it reserves only its own 16px (Safari's bar is the home bar's room there)",
                      all(m["pad"] < 34 and m["fits"] for m in ms), str(ms))
            pg.close()
        b.close()
finally:
    proc.terminate()
    try:
        proc.wait(timeout=5)
    except Exception:
        proc.kill()

bad = [n for ok, n in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (f"  FAILURES: {', '.join(bad)}" if bad else ""))
sys.exit(1 if bad else 0)
