#!/usr/bin/env python3
"""THE WIND, one of the ways a drawing's words can come once its maker's name is touched (lib/wind.js; skribl/bloobs.py COMES; the owner's yes of Dec 28).
What is any way's (kept and told, a file that does not come, words written out again, more of them than their paper holds) is verify_ways.py's, and what is
any name's verify_signed.py's.

  1. on a paper: it begins as the drawing that was there, to the pixel; it leans before it goes, its head further than its foot; everything goes with the wind
     and nothing against it; it settles on the words' own paper, and nothing flickers as it lands; and back again, leaning the other way.
  2. on any drawing: a photo comes off in strands, in its own colours, and is the words' paper; dark paper, a tall one; the name reads all the way.
  3. touched on the way, and again: it turns where it is; from the drawing, and from the words.
  4. in full screen it blows across the whole glass, with no seam at the paper's edge; and nothing of it is left behind.
  5. no motion wanted; and its ink's first stir: the drawing leans in a breath of it and stands again, and never a word.
  6. the page a link opens; what is asked of the screen's chip: nothing for lines alone; for a photo what it had is given back; and with none to ask the photo
     goes all the same. A dot the pen tapped goes with the rest.
  7. the Post sheet: a small picture of it, shown as it is pressed, kept, and posted.
  8. no page error.

WIND_ONLY=<n>[,<m>] runs those parts (calibration). WIND_ENGINE=webkit asks another engine.
"""
import io
import json
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parent)]

from PIL import ImageChops  # noqa: E402

from namesite import (Asks, BASE, HOUSE, INK, Image, NIGHT, OWN, PHONE, POEM, Pen, RED, Rows, See, TALL, VIOLET, WIDE, at_scale, contrast, drawing, held, landing,  # noqa: E402
                      line, on as step, owner, photo, post, rgb, shade, sync_playwright, unlike, waits)
import browsing  # noqa: E402

rows = Rows("WIND", __file__)
part, check = rows.part, rows.check
mine = rows.engine == "chromium"      # (another engine is only told its scale: at_scale)
DESK = dict(viewport={"width": 900, "height": 620})
PILL = (.36, .34, .64, .66)      # (its Play, in the middle, which steps aside)
PAPER_RGB, NIGHT_RGB = (246, 242, 234), (23, 19, 31)
INKS = "() => { const e = T.querySelector('.edge path'); return [getComputedStyle(T).color, getComputedStyle(e).stroke]; }"
MS = 2600      # (how long it takes there)


def bare(s):
    """Nothing over its drawing but the name: its Play, which steps aside as a flight begins, is not the wind's."""
    s.run("() => E.querySelectorAll('.skribl-inline-veil').forEach((e) => e.style.setProperty('visibility', 'hidden', 'important'))")
    s.pg.wait_for_timeout(60)
    return s


def on(s, ms):
    """The flight `ms` on; and, for an engine that shows a chip's canvas a frame later than it is painted, the same moment painted once more."""
    step(s, ms)
    if not mine:
        for _ in range(2):
            s.pg.evaluate("() => frame(0)")
            s.pg.wait_for_timeout(60)
    return s


def begun(s):
    """A flight held at its first moment."""
    held(s, 0)
    s.pg.wait_for_timeout(120)
    return s


def ink(im, paper=PAPER_RGB, box=(0, 0, 1, 1), name=(.68, .8, 1, 1), by=60):
    """Every dot of a small copy of the picture that is not its paper, as shares of it: [(x, y, colour)...]; the name's corner is not asked about."""
    w = 240
    h = round(w * im.height / im.width)
    c = im.convert("RGB").resize((w, h), Image.LANCZOS).load()
    return [(x / w, y / h, c[x, y]) for x in range(round(box[0] * w) + 2, round(box[2] * w) - 2) for y in range(round(box[1] * h) + 2, round(box[3] * h) - 2)
            if not (name[0] <= x / w and name[1] <= y / h) and sum(abs(p - q) for p, q in zip(c[x, y], paper)) > by]


def middle(dots):
    """Where the middle of some ink is, across."""
    return round(sum(d[0] for d in dots) / len(dots), 3) if dots else None
