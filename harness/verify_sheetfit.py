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
  the row: the desk row reads the sheet with the Wrap row set aside, and the
  Home Screen row reads Post at the sheet's end, where a thumb stops.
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
            browsing.goto(pg, BASE, "/")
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
        browsing.goto(pg, BASE, "/")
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
            browsing.goto(pg, BASE, "/")
            author(pg)
            pg.click("#postBtn"); pg.wait_for_timeout(700)
            # Read at the sheet's end, where a thumb scrolling to Post stops:
            # the Wrap row puts Post one short scroll down (above), and the
            # owner's bug was a last row that nothing scrolled clear of.
            pg.evaluate("() => { const s = document.getElementById('postSheet'); s.scrollTo({ top: s.scrollHeight, behavior: 'instant' }); }")
            pg.wait_for_timeout(150)
            m = pg.evaluate("""() => { const s = document.getElementById('postSheet'), b = document.getElementById('postSubmitBtn');
                return { pad: parseFloat(getComputedStyle(s).paddingBottom), gap: innerHeight - b.getBoundingClientRect().bottom,
                         fits: s.getBoundingClientRect().bottom <= innerHeight + 0.5,
                         end: Math.abs(s.scrollTop + s.clientHeight - s.scrollHeight) <= 1 }; }""")
            if _app:
                check("402x874 from the Home Screen: the sheet reserves the home bar (34px) under its last row, and Post sits above it",
                      m["pad"] >= 16 + 34 and m["gap"] >= 34 + 16 - 1 and m["fits"] and m["end"], str(m))
            else:
                check("...and in a browser tab it reserves only its own 16px (Safari's bar is the home bar's room there)",
                      m["pad"] < 34 and m["fits"], str(m))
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
