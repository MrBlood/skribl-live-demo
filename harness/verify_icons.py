"""The tool tray's icons, measured as RENDERED rather than as authored.

THE REPORT was four words: "Fill is a weak icon." It was, and the reason was
measurable. Rendered and thresholded, Fill's ink filled 15x16 of its 24 box
where every other tool sat near 19x18 — the smallest thing in the tray — and the
bucket was a hollow diamond whose handle was a 3px stub. At tray size that reads
as a tilted square with a dot beside it.

WHAT THIS SUITE MEASURES, and why it is not the SVG source. A path's coordinates
say nothing about how much of the box the drawing occupies: stroke width, caps,
joins and fills all add ink outside the geometry, and two icons with identical
viewBoxes can differ by a third in apparent size. So each icon is rasterised
exactly as the browser paints it and the INK BOUNDING BOX is measured off the
alpha channel. That is the number a person's eye is actually responding to when
they say an icon looks weak.

WHAT IT DELIBERATELY DOES NOT ASSERT: ink COVERAGE, the share of the box that is
painted. It was measured throughout and it is a bad proxy for visual weight,
which the work proved twice. Stamps was 'fixed' from 24.3% to 19.7% coverage and
came out visibly worse, because the weight had been moved out of a solid base
bar that was holding the icon together. Two icons at the same coverage look
nothing alike when one is a thin outline over a wide area and the other is a
small solid mass. EXTENT correlated with the complaint; coverage did not.

THE LIQUIFY EXEMPTION IS THE MOST IMPORTANT THING IN THIS FILE. Liquify is the
flattest icon here by a wide margin — 13.5 tall against a ~18 norm — and that is
CORRECT. It is a smear, and a smear is wide and low. It was redrawn once to fill
the box's height, the number improved, and the result read as a caret with a
detached curl. The band below exempts it BY NAME so that the next person to run
this suite finds the reasoning instead of a failing assertion inviting them to
repeat the mistake.
"""
import io
import json
import re
import os
import sys
import urllib.request

from PIL import Image
from assertions import make_check
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")

try:
    from playwright.sync_api import sync_playwright
except ImportError:                                    # pragma: no cover
    print("SKIP: playwright is not installed")
    sys.exit(0)

results = []


check = make_check(results)


# THE BAND, in viewBox units of the 24x24 box.
#
# THIS IS THE SECOND VERSION OF THIS RULE, and the first one is worth knowing
# about because it was wrong in an instructive way. It was a per-AXIS band --
# width in 17.5-22.5, height in 17.0-21.0 -- derived from ten roughly square
# glyphs. Then three icons in a row turned out to be legitimately non-square and
# each needed a named exemption to pass:
#
#   Liquify  20.0 x 13.5   a warp is wide and low
#   Stamps   16.5 x 20.0   a rubber stamp is tall and narrow
#   Fill     16.0 x 21.5   a drop is a point over a round body
#
# Two exemptions were already flagged in DECISIONS v292 as the shape of a guard
# being dismantled. The third one is the answer: the per-axis floors were never
# the rule, they were a PROXY for it. What the band actually means is "occupies a
# comparable amount of the box to everything else", and none of those three is
# out of line on that -- their areas are 270, 330 and 344 against a set running
# 324 to 429.
#
# So the rule now says what it means. Area does the work, both ways; the per-axis
# limits are reduced to what they can honestly police, which is collapse in one
# dimension and overflow of the box. All three exemptions are GONE, and a rule
# that needs no special cases is a better rule than one carrying two.
MIN_AREA, MAX_AREA = 260, 450
# Collapse and overflow only. An icon may be any proportion between these.
MIN_AXIS, MAX_AXIS = 13.0, 22.5
CENTRE_TOL = 2.0

MEASURE = """async () => {
  const out = [];
  for (const c of document.querySelectorAll('#toolTray .tool-tray-btn')) {
    const svg = c.querySelector('svg');
    if (!svg) continue;
    const clone = svg.cloneNode(true);
    clone.setAttribute('width', '96'); clone.setAttribute('height', '96');
    const src = new XMLSerializer().serializeToString(clone).replace(/currentColor/g, '#fff');
    const img = new Image();
    await new Promise(r => { img.onload = r; img.onerror = r;
      img.src = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(src); });
    const cv = document.createElement('canvas'); cv.width = 96; cv.height = 96;
    const g = cv.getContext('2d'); g.drawImage(img, 0, 0, 96, 96);
    const d = g.getImageData(0, 0, 96, 96).data;
    let x0 = 96, y0 = 96, x1 = -1, y1 = -1, sum = 0;
    for (let y = 0; y < 96; y++) for (let x = 0; x < 96; x++) {
      const a = d[(y * 96 + x) * 4 + 3];
      // A threshold, not `> 0`: anti-aliasing puts a faint halo a pixel or two
      // beyond every edge, and counting it inflates every measurement equally
      // — which hides exactly the differences this is here to find.
      if (a > 10) { sum += a;
        if (x < x0) x0 = x; if (x > x1) x1 = x;
        if (y < y0) y0 = y; if (y > y1) y1 = y; }
    }
    out.push({ tool: c.getAttribute('data-tool'),
               label: c.querySelector('span').textContent,
               w: (x1 - x0 + 1) / 4, h: (y1 - y0 + 1) / 4,
               cx: ((x0 + x1) / 2) / 4, cy: ((y0 + y1) / 2) / 4,
               cov: (sum / 255) / 9216 * 100 });
  }
  return out;
}"""

with sync_playwright() as p:
    br = p.chromium.launch()
    try:
        page = br.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=2)
        errs = []
        page.on("pageerror", lambda e: errs.append(str(e)))
        browsing.goto(page, BASE, "/flip")
        page.evaluate("() => SkriblFlipTools.buildTray()")
        page.wait_for_timeout(300)
        icons = page.evaluate(MEASURE)

        print("\nEVERY REGISTERED TOOL IS IN THE TRAY AND HAS A GLYPH")
        roster = page.evaluate("() => SkriblFlipTools.list()")
        check("every tool in the registry drew an icon",
              [i["tool"] for i in icons] == roster,
              f"{[i['tool'] for i in icons]} vs {roster} — a tool whose glyph "
              "fails to render leaves a cell with a label and nothing above it")

        print("\nHOW MUCH OF THE BOX IT OCCUPIES — the number the eye responds to")
        for i in icons:
            area = i["w"] * i["h"]
            check(f"{i['label']}: occupies its box like the rest of the set",
                  MIN_AREA <= area <= MAX_AREA,
                  f"ink {i['w']:.1f}x{i['h']:.1f}, area {area:.0f} against "
                  f"{MIN_AREA}-{MAX_AREA} — Fill shipped at 15.0x16.3 (245) and was "
                  "reported as weak; raw unscaled Lucide lands at 488 and reads "
                  "15% larger than its neighbours. Both ends are real")

        print("\nAND IS NOT COLLAPSED OR SPILLING OUT OF IT")
        for i in icons:
            check(f"{i['label']}: neither collapsed nor overflowing",
                  MIN_AXIS <= i["w"] <= MAX_AXIS and MIN_AXIS <= i["h"] <= MAX_AXIS,
                  f"{i['w']:.1f}x{i['h']:.1f} against {MIN_AXIS}-{MAX_AXIS} per axis "
                  "— area alone would pass a 13x22 splinter, and nothing may run "
                  "past the edge of a 24 box")

        print("\nOPTICALLY CENTRED — an icon adrift reads as the wrong size")
        for i in icons:
            check(f"{i['label']}: sits in the middle of its cell",
                  abs(i["cx"] - 12) <= CENTRE_TOL and abs(i["cy"] - 12) <= CENTRE_TOL + 0.6,
                  f"centre {i['cx']:.1f},{i['cy']:.1f} — a glyph pushed to one "
                  "side of a labelled cell reads as smaller than it is")

        # THE ONE THAT NAMES THE ORIGINAL REPORT. Kept separate from the band so
        # that relaxing the band later cannot quietly re-admit the exact icon
        # that prompted all of this.
        fill = next((i for i in icons if i["tool"] == "fill"), None)
        check("Fill is not the smallest icon in the tray any more",
              fill is not None and fill["w"] * fill["h"] >= MIN_AREA,
              f"{fill['w']:.1f}x{fill['h']:.1f} = {fill['w'] * fill['h']:.0f} — it "
              "shipped at 15.0x16.3 (245), the smallest here, as a hollow diamond "
              "with a 3px stub for a handle")
        smallest = min(icons, key=lambda i: i["w"] * i["h"])
        check("...and nothing else has taken its place",
              smallest["w"] * smallest["h"] >= MIN_AREA,
              f"{smallest['label']} at {smallest['w']:.1f}x{smallest['h']:.1f} "
              f"= {smallest['w'] * smallest['h']:.0f} is now the smallest here")

        print("\nCOVERAGE IS REPORTED, NOT ASSERTED — see the note at the top")
        cov = ", ".join(f"{i['label']} {i['cov']:.1f}%" for i in icons)
        check("the spread is recorded so a future change can be compared",
              True, cov)

        # TWO BUTTONS SIDE BY SIDE MUST NOT LOOK THE SAME, and this one is
        # measured the way the rest of this file is: rendered, not read off the
        # path data. The owner asked "you have motion smear and in-between have
        # the same icon?" and he was right -- they were built from the SAME two
        # full-strength outer bars, differing only by one extra middle mark at
        # 30-55% opacity. At 16px that mark is not there. The pair scored 29%
        # of their ink differing; redrawn so the smear is a pose with a trail
        # BEHIND it rather than a third bar BETWEEN two, they score 71%.
        #
        # Ink is whatever departs from the corner's background, so this reads
        # the same in either theme rather than assuming dark-on-light.
        # TWEEN AND SMEAR WAIT FOR A SECOND PAGE on a desk (FUTURE 6z item 9:
        # with one page they do nothing, so they are folded away), and an
        # element screenshot of a folded button waits for it to show and times
        # out. They are photographed as a person meets them: with two pages,
        # once they have glided in.
        page.evaluate("() => addFrame()")
        page.wait_for_timeout(700)
        _shots = {}
        for _bid in ("addinbetween", "addtween"):
            _el = page.query_selector("#" + _bid + " .addbtn-ic")
            if not _el:
                break
            _shots[_bid] = Image.open(io.BytesIO(_el.screenshot())).convert("L")
        check("both add buttons carry an icon to compare",
              len(_shots) == 2,
              f"found {len(_shots)} of 2 — this check is not comparing anything")
        if len(_shots) == 2:
            _a, _b = _shots["addinbetween"], _shots["addtween"]
            if _a.size != _b.size:
                _b = _b.resize(_a.size)
            _pa, _pb = _a.load(), _b.load()
            _W, _H = _a.size
            _bg = _pa[0, 0]
            _lit = _diff = 0
            for _y in range(_H):
                for _x in range(_W):
                    _va, _vb = _pa[_x, _y], _pb[_x, _y]
                    if abs(_va - _bg) > 25 or abs(_vb - _bg) > 25: _lit += 1
                    if abs(_va - _vb) > 40: _diff += 1
            _pct = 100.0 * _diff / max(_lit, 1)
            check("In-between and Motion Smear do not look like the same button",
                  _lit > 100 and _pct >= 50,
                  f"{_pct:.0f}% of the two icons' ink differs over {_lit} lit "
                  f"pixels — under half means they share their silhouette, which "
                  f"is what the shipped pair did at 29%")

        check("no page error through any of it", not errs, "; ".join(errs[:2]))
    finally:
        br.close()

# ---------------------------------------------------------------------------
# ONE BIN (owner, v318: "the trash cans are not the same ... I like the one
# with the ribbing"). Three bins were drawn: the ribbed one on the draft rows,
# a rounded one without ribs on Clear and on the photo and music file rows, and
# a slimmer third on a posted Skribl's Delete. Matched on PATH DATA, the thing
# that is drawn, never on a comment or a label: no retired bin shape may be
# drawn anywhere, and every bin site draws the ribbed one, body and ribs.
print("\nONE BIN — every trash can is the ribbed one")
import pathlib as _pl, re as _re
_ROOT = _pl.Path(__file__).resolve().parent.parent / "skribl"
_SRC = {p: p.read_text(encoding="utf-8") for p in
        list((_ROOT / "templates").rglob("*.html")) + list((_ROOT / "static").rglob("*.js"))
        if "vendor" not in p.parts and not p.name.endswith(".min.js")}
_RETIRED = ["3 6 5 6 21 6",                                         # the rounded bin's rim
            "M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6",        # ...its body
            "M8 6V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2",               # ...its lid
            "M6 7l1 13a1 1 0 0 0 1 1h8a1 1 0 0 0 1-1l1-13",          # the slim bin's body
            "M9 7V5a1 1 0 0 1 1-1h4a1 1 0 0 1 1 1v2"]               # ...its lid
_drawn = lambda txt: set(_re.findall(r'(?:\bd|points)="([^"]+)"', txt))
_left = sorted(f"{p.relative_to(_ROOT)}: {d}" for p, t in _SRC.items() for d in _drawn(t) if d in _RETIRED)
check("no retired bin shape is drawn anywhere (templates and scripts)", not _left, "; ".join(_left[:4]))
_BIN = ['M3 6h18', 'M8 6V4h8v2', 'M19 6l-1 14H6L5 6', 'M10 11v6M14 11v6']
# Every draft row draws its bin through lib/savedrafts.js rowEnd (D3), the
# Library's and the editors' sheet's: one there, none in library.js.
_SITES = {"static/lib/savedrafts.js": 1, "static/lib/postedui.js": 1,
          "templates/skribl/_skribl_draw_drawer.html": 2,
          "templates/skribl/_skribl_image_drawer.html": 1, "templates/skribl/_skribl_music_drawer.html": 1}
_short = []
for _rel, _n in _SITES.items():
    _t = _SRC.get(_ROOT / _rel, "")
    _have = min(len(_re.findall(r'(?:\bd|points)="' + _re.escape(d) + '"', _t)) for d in _BIN)
    if _have < _n:
        _short.append(f"{_rel}: {_have} of {_n}")
check("every bin site draws the ribbed bin, body and ribs", not _short, "; ".join(_short))

# ONE RELOAD (owner, after v324: "The reload icon looks wrong"). It was a
# circle whose arrowhead sat ON the rim with its tail run into the middle, so
# it read as a G or an e. Every reload (the installed app's menu row, the new
# version's note, Learn's and the Library's Try again) draws the circle-arrow,
# its head outside the rim: path data, as the bin. And as PAINT: drawn at
# 96px, the middle of the circle holds no ink, which the old drawing's tail
# crossed.
print("\nONE RELOAD — every reload is the circle-arrow, its middle empty")
_RELOAD_OLD = ["M20 11a8 8 0 1 0-2.3 5.7", "M20 4v7h-7"]
_RELOAD = ["M21 12a9 9 0 1 1-9-9c2.52 0 4.93 1 6.74 2.74L21 8", "M21 3v5h-5"]
_left = sorted(f"{p.relative_to(_ROOT)}: {d}" for p, t in _SRC.items() for d in _drawn(t) if d in _RELOAD_OLD)
check("no retired reload shape is drawn anywhere (templates and scripts)", not _left, "; ".join(_left[:4]))
_RSITES = ["templates/skribl/_skribl_homescreen.html", "static/lib/offline.js",
           "templates/skribl/_skribl_help.html", "templates/skribl/skribl_library.html"]
_short = [r for r in _RSITES if not all(('d="' + d + '"') in _SRC.get(_ROOT / r, "") for d in _RELOAD)]
check("every reload site draws the circle-arrow", not _short, "; ".join(_short))
with sync_playwright() as _rp:
    _rb = _rp.chromium.launch()
    _rq = _rb.new_page(viewport={"width": 96, "height": 96})
    _rq.set_content('<body style="margin:0;background:#fff"><svg width="96" height="96" viewBox="0 0 24 24" fill="none" stroke="#000" '
                    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
                    + "".join(f'<path d="{d}"/>' for d in _RELOAD) + '</svg></body>')
    _im = Image.open(io.BytesIO(_rq.screenshot())).convert("L")
    _rb.close()
# The middle: a disc of 4 units (16px) round the circle's centre (12,12), well
# inside the 9-unit circle and clear of the arrowhead, which ends at (16,8).
_ink = sum(1 for x in range(96) for y in range(96) if (x - 48) ** 2 + (y - 48) ** 2 <= 16 ** 2 and _im.getpixel((x, y)) < 200)
check("the reload's circle is empty in the middle, as a circle-arrow is (no tail crossing it)",
      _ink == 0, f"{_ink} inked pixels within 16px of the centre, at 96px")

# ONE SET OF PLAYER ICONS (owner: "are all the icons consistent across all the
# players?"). They were not: two restarts, two loops, three speakers, three
# links, each player drawing its own. Same rule as the bin, same instrument --
# path data, never a comment or a label. The Pad and Flip HEADER play keeps its
# own wider triangle: it is drawn to match the Record dot and Stop square beside
# it, so it belongs to the header's set, not the players'.
print("\nONE SET OF PLAYER ICONS — every player draws the same restart, loop, sound, link and play")
_RETIRED_P = ["M1 4v6h6", "M3.51 15a9 9 0 1 0 2.13-9.36L1 10",            # the second restart
              "M3 11v-1a4 4 0 0 1 4-4h14", "M21 13v1a4 4 0 0 1-4 4H3",       # the flatter loop
              "M11 5L6 9H2v6h4l5 4V5z", "M15.54 8.46a5 5 0 0 1 0 7.07",      # the second speaker
              "M19.07 4.93a10 10 0 0 1 0 14.14",
              "M11 5 6 9H3v6h3l5 4z", "M16.5 8.5a5 5 0 0 1 0 7",             # the third
              "M19.5 5.5a9 9 0 0 1 0 13", "M22 9l-6 6", "M16 9l6 6",
              "M10 13a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1",                 # the rounded links
              "M14 11a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1",
              "M10 13a5 5 0 0 0 7.5.5l3-3a5 5 0 0 0-7-7l-1.7 1.7",
              "M14 11a5 5 0 0 0-7.5-.5l-3 3a5 5 0 0 0 7 7l1.7-1.7"]
_left = sorted(f"{p.relative_to(_ROOT)}: {d}" for p, t in _SRC.items() for d in _drawn(t) if d in _RETIRED_P)
_left += sorted(f"{p.relative_to(_ROOT)}: the line-drawn mute cross" for p, t in _SRC.items()
                if 'x1="23" y1="9"' in t)
check("no retired player icon is drawn anywhere (templates and scripts)", not _left, "; ".join(_left[:4]))
_ICON = {"restart": ["M3 12a9 9 0 1 0 3-6.7L3 8", "M3 3v5h5"],
         # LOOP IS THE INFINITY SIGN (the walkthrough's mocks, choice 7, the owner's
         # "all yes", Nov 19). It was two arrows in a ring, which on the site sat
         # 38px above repost's two arrows in a ring: one picture, two meanings.
         "loop": ["M12 12c-2-2.67-4-4-6-4a4 4 0 1 0 0 8c2 0 4-1.33 6-4Zm0 0c2 2.67 4 4 6 4a4 4 0 0 0 0-8c-2 0-4 1.33-6 4Z"],
         "sound": ["M11 5 6 9H2v6h4l5 4z", "M15.5 8.5a5 5 0 0 1 0 7", "M19 5a9 9 0 0 1 0 14"],
         "muted": ["M11 5 6 9H2v6h4l5 4z", "m16 9 5 6", "m21 9-5 6"],
         "link": ["M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71",
                  "M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"],
         "play": ["M8 5v14l11-7z"]}
_PSITES = {"templates/skribl/_skribl_player_controls.html": ["restart", "loop", "sound", "link", "play"],
           "templates/skribl/skribl_library.html": ["restart", "loop", "sound", "link", "play"],
           "templates/skribl/_skribl_inline_player.html": ["loop", "sound", "muted", "play"],
           "static/lib/fullbar.js": ["restart", "loop", "sound", "muted", "play"],
           "static/app.js": ["sound", "muted", "play"],
           "static/lib/postedui.js": ["sound", "link"],
           "static/gallery.js": ["link"],
           # The Post sheet's Copy link: in the Pad's own template until #364,
           # in the sheet both editors include since.
           "templates/skribl/_skribl_post.html": ["link"],
           "templates/skribl/_skribl_export.html": ["loop"]}
_short = []
for _rel, _roles in _PSITES.items():
    _have = _drawn(_SRC.get(_ROOT / _rel, ""))
    _short += [f"{_rel}: {r}" for r in _roles if not set(_ICON[r]) <= _have]
check("every player draws the one restart, loop, sound, muted, link and play", not _short, "; ".join(_short))
# ...AND NONE OF THEM STILL DRAWS THE ARROWS FOR IT. The two arrows in a ring
# stay where they mean something else, outside these files: Flip's "Loop this
# page" (a page repeated twice, three times, for some seconds) and the music
# drawer's loop preview. The Pad's Repeat is the players' loop, so it is held
# to the same picture.
_ARROWS = "M17 2l4 4-4 4"
_loops = [r for r, roles in _PSITES.items() if "loop" in roles] + ["static/editor_draw.js"]
_still = [r for r in _loops if _ARROWS in _drawn(_SRC.get(_ROOT / r, ""))]
_lacks = [r for r in _loops if not set(_ICON["loop"]) <= _drawn(_SRC.get(_ROOT / r, ""))]
check("no player's loop (nor the Pad's Repeat, nor Export's looping GIF) still draws the two arrows in a ring; each"
      " draws the infinity sign", not _still and not _lacks, f"still the arrows: {_still}; no infinity sign: {_lacks}")

print("\nCENTRING — the marks that read off-centre sit in the middle by their ink")
# The owner: "Some buttons with regular ascii or Unicode doesn't get centered".
# The centring machine (ink = the control photographed with its mark minus
# without; optical centre = midpoint of the ink box's centre and its centre of
# mass) found two clear misses: Flip's "×1" hold badge, 1.5px high in two of
# this box's three faces, and the eraser, 1.4px low, its ground line pulling
# its weight down. Measured in each installed face for the typed one, since
# that is the whole problem with typed marks.
_HIDE = (".__ctr_hide, .__ctr_hide * { color: transparent !important; -webkit-text-fill-color: transparent !important; }"
         " .__ctr_hide svg { visibility: hidden !important; }"
         " *, *::before, *::after { transition: none !important; animation: none !important; }")
def _optical(pg, sel, face=None, disc=False):
    """Where a mark's ink is in its button, waited for: one a busy machine has not painted yet, or not yet taken away, is asked for again."""
    for _k in range(8):
        r = _optical_now(pg, sel, face, disc)
        if r is not None:
            break
        pg.wait_for_timeout(250)
    return r


def _optical_now(pg, sel, face=None, disc=False):
    """`disc`: a round control's mark is read inside its disc only, so a
    drawing playing behind the corners of its box is not taken for ink."""
    if face:
        pg.evaluate("([s, f]) => { document.querySelector(s).style.fontFamily = '\"' + f + '\"'; }", [sel, face])
    r = pg.evaluate("(s) => { const b = document.querySelector(s).getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; }", sel)
    clip = {"x": r[0], "y": r[1], "width": r[2], "height": r[3]}
    on = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB")
    pg.evaluate("(s) => document.querySelector(s).classList.add('__ctr_hide')", sel)
    off = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB")
    pg.evaluate("(s) => document.querySelector(s).classList.remove('__ctr_hide')", sel)
    W, H = on.size; po, pf = on.load(), off.load()
    xs = ys = tot = 0; x0, y0, x1, y1 = W, H, -1, -1
    rim = (min(W, H) / 2 - 2) ** 2
    for y in range(H):
        for x in range(W):
            if disc and (x + 0.5 - W / 2) ** 2 + (y + 0.5 - H / 2) ** 2 > rim:
                continue
            v = sum(abs(a - b) for a, b in zip(po[x, y], pf[x, y])) / 3
            if v > 24:
                # A PIXEL'S MASS IS AT ITS MIDDLE. Weighted at its left edge,
                # every mark read half a device pixel's mass to the left and
                # up (0.08 CSS px at 3x, in the optical centre): the ink box
                # below already counts pixels by their extent.
                tot += v; xs += (x + 0.5) * v; ys += (y + 0.5) * v
                x0, y0, x1, y1 = min(x0, x), min(y0, y), max(x1, x), max(y1, y)
    if not tot:
        return None
    S = W / r[2]
    ox = ((x0 + x1 + 1) / 2 + xs / tot) / 2; oy = ((y0 + y1 + 1) / 2 + ys / tot) / 2
    return round((ox - W / 2) / S, 2), round((oy - H / 2) / S, 2)
with sync_playwright() as _pc:
    _bc = _pc.chromium.launch()
    _cc = _bc.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=3, is_mobile=True, has_touch=True)
    for _path, _boot in (("/skribl-pad", "pad"), ("/flip", "flip")):
        _pg = _cc.new_page(); browsing.goto(_pg, BASE, _path)
        _pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{_boot}")
        _pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
        _pg.add_style_tag(content=_HIDE)
        _e = _optical(_pg, "#eraserToolBtn")
        check(f"{_path}: the eraser sits in the middle of its button by its ink",
              _e is not None and abs(_e[0]) <= 0.6 and abs(_e[1]) <= 0.6, f"optical offset {_e} px")
        if _boot == "flip":
            for _face in ("Liberation Sans", "DejaVu Sans", "FreeSans"):
                _pg.evaluate("() => { const b = document.querySelector('#strip .frame.on .holdbadge'); b && b.classList.add('__keep'); }")
                _h = _optical(_pg, "#strip .frame.on .holdbadge", _face)
                # 0.75: halfway to the 1.5px miss this row exists for. It was
                # 0.6 while every reading sat 0.08 up (the pixel weighting in
                # _optical, since corrected); read honestly, Liberation Sans is
                # 0.67. The centring tool, measuring against the painted pill,
                # lists this badge at 0.48-0.5 as a known finding.
                check(f"the ×1 badge sits in the middle of its pill in {_face}",
                      _h is not None and abs(_h[1]) <= 0.75, f"optical offset {_h} px")
        _pg.close()
    _bc.close()


# THE LINK PLAYER'S PLAY, BY ITS INK (the owner's pick after v322: "the same
# fix the full-screen bar's arrow already has"). The one play every player
# draws puts the triangle's box in the middle, and its middle, to the eye, is
# halfway between its box and its mass, so the arrow read 0.56-0.58px right of
# its circle on every screen (check_centring). The link player moves the same
# glyph 0.58px left with one rule matched by its path, so the one play above
# still holds and Pause, which is symmetric, stays put. Judged at the centring
# tool's own line, a third of a CSS pixel: this section's 0.6 for the eraser
# would pass the arrow before the fix.
print("\nTHE LINK PLAYER'S PLAY — the arrow sits in the middle of its circle by its ink, and Pause does not move")
_pts = [{"x": 120 + i * 6, "y": 300 + (i % 7) * 4, "color": "#1f1b2e", "size": 6, "t": i * 40,
         "erase": False, "start": i == 0} for i in range(240)]
_req = urllib.request.Request(BASE + "/api/skribls", method="POST", headers={"Content-Type": "application/json"},
                              data=json.dumps({"title": "Arrow probe", "schemaVersion": 2,
                                               "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                                               "frames": [{"strokes": _pts, "strokeGroups": [len(_pts)],
                                                           "background": {"color": "#f6f2ea"}}]}).encode())
_url = json.loads(urllib.request.urlopen(_req, timeout=20).read())["url"]
with sync_playwright() as _pp:
    _bp = _pp.chromium.launch()
    _cp = _bp.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=3, is_mobile=True, has_touch=True)
    _pg = _cp.new_page(); browsing.goto(_pg, BASE, _url)
    _pg.wait_for_selector("#playerPlayBtn svg")
    _pg.add_style_tag(content=_HIDE)
    _pl = _optical(_pg, "#playerPlayBtn")
    check("the link player's Play arrow sits in the middle of its circle by its ink, within a third of a pixel",
          _pl is not None and abs(_pl[0]) <= 1 / 3 and abs(_pl[1]) <= 1 / 3, f"optical offset {_pl} px")
    _pg.click("#playerPlayBtn")
    _pg.wait_for_function("() => document.querySelector('#playerPlayBtn').getAttribute('aria-label') === 'Pause'")
    _pg.wait_for_timeout(300)
    _pa = _optical(_pg, "#playerPlayBtn")
    check("...and its Pause stays in the middle: the nudge is the arrow's alone",
          _pa is not None and abs(_pa[0]) <= 1 / 3 and abs(_pa[1]) <= 1 / 3, f"optical offset {_pa} px")
    _bp.close()


# EVERY OTHER PLAY, BY ITS INK (the owner's yes after #466: the same arrow fix
# for the Library, the Gallery and Flip, and the Play inside a post measured).
# One glyph, so one correction: its optical middle sits 0.583 of its 24 units
# right of its box's, 2.43% of its width, and `translate` moves it back --
# matched by its path wherever a Pause shares the button. Two discs carried the
# opposite: a 2px and a 3px margin-left that put the arrow 1.4px and about 2px
# right. Two buttons drew theirs on a half pixel ((40 - 15) / 2, (48 - 19) / 2),
# which a renderer rounds one way or the other, and draw 16 and 20 now: the
# full-screen bar's Pause is the row that pins that, since a symmetric mark has
# no other reason to be off. Flip's header Play is a wider triangle whose own
# offset is 0.15px, under the line; the 0.53 the centring tool reads there is
# where this box's fonts put the button on the pixel grid, so it is left alone.
# The paused discs take no pointer events and are not controls, so the centring
# tool never reaches them; these rows do.
print("\nEVERY PLAY — each arrow sits in the middle of what is painted round it, by its ink")
_req = urllib.request.Request(BASE + "/api/skribls", method="POST", headers={"Content-Type": "application/json"},
                              data=json.dumps({"title": "Every play probe", "schemaVersion": 2, "visibility": "public",
                                               "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                                               "frames": [{"strokes": _pts, "strokeGroups": [len(_pts)],
                                                           "background": {"color": "#f6f2ea"}}]}).encode())
_fx = json.loads(urllib.request.urlopen(_req, timeout=20).read())
_seed = ("try { localStorage.setItem('skribl_posted_v1', " + json.dumps(json.dumps([{
    "id": _fx["id"], "url": _fx["url"], "title": "Every play probe", "kind": "pad", "pages": 1,
    "visibility": "public", "tok": _fx["deleteToken"], "local": False, "has_audio": False, "at": 0}])) + "); } catch (e) {}")


def _centred(who, off):
    check(f"{who}: the arrow sits in the middle by its ink, within a third of a pixel",
          off is not None and abs(off[0]) <= 1 / 3 and abs(off[1]) <= 1 / 3, f"optical offset {off} px")


# ON WHOLE PIXELS, so what is read is the control's own drawing. Where a page
# puts a control on the pixel grid depends on the drawing's shape and the
# fonts above it (the Library's Play sits at y = .5 on a 402px phone), and
# this renderer rounds a mark's box to whole CSS pixels (a phone's, to a third
# of one), so a reading there is half that and half the control. The control
# is moved by the fraction before it is photographed; a half pixel INSIDE it,
# which is the control's own, is still read.
_GRID = """(s) => { const e = document.querySelector(s), r = e.getBoundingClientRect(), cs = getComputedStyle(e);
  if (cs.position === 'static') e.style.position = 'relative';
  e.style.left = (parseFloat(cs.left) || 0) - (r.left - Math.floor(r.left)) + 'px';
  e.style.top = (parseFloat(cs.top) || 0) - (r.top - Math.floor(r.top)) + 'px'; }"""


def _read(pg, sel):
    pg.evaluate(_GRID, sel)
    pg.wait_for_timeout(60)
    return _optical(pg, sel, disc=True)


with sync_playwright() as _pe:
    _be = _pe.chromium.launch()
    _phone = _be.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=3, is_mobile=True, has_touch=True)
    _phone.add_init_script(_seed)
    _desk = _be.new_context(viewport={"width": 1280, "height": 800}, device_scale_factor=3)

    _pg = _phone.new_page(); browsing.goto(_pg, BASE, "/library")
    _pg.wait_for_selector("#btnPlay svg", state="visible")
    _pg.add_style_tag(content=_HIDE)
    _centred("the Library's Play", _read(_pg, "#btnPlay"))
    browsing.full_ready(_pg)
    _pg.click("#btnFull")
    # Awake while it is measured: it steps back a moment after a drawing
    # starts (lib/chromefade.js), and Pause only shows while one plays. What is
    # there is the quiet player (lib/ownink.js), the same on every full screen:
    # marks with no disc round them, so what is asked is that they stand level.
    _pg.add_style_tag(content=".chrome-asleep :is(.player-bar, .player-btn.full-exit) "
                              "{ opacity: 1 !important; } .chrome-asleep .own-foot .own-row button { pointer-events: auto !important; }")
    _bar = ".stageCanvasWrap .own-go"
    _pg.wait_for_selector(_bar, state="visible")
    _pg.wait_for_timeout(300)
    if _pg.get_attribute(_bar, "aria-label") != "Play":
        _pg.click(_bar)
    _pg.wait_for_function("(s) => document.querySelector(s).getAttribute('aria-label') === 'Play'", arg=_bar)
    _pg.wait_for_timeout(300)
    _lv = {k: _optical(_pg, ".stageCanvasWrap " + q) for k, q in (("Restart", ".own-again"), ("Play", ".own-go"), ("Loop", ".own-loop"))}
    _pg.click(_bar)
    _pg.wait_for_function("(s) => document.querySelector(s).getAttribute('aria-label') === 'Pause'", arg=_bar)
    _pg.wait_for_timeout(300)
    _lv["Pause"] = _optical(_pg, _bar)
    check("a full screen's marks stand on one level by their ink, Restart, Play, Pause and Loop, within half a pixel of it",
          all(v is not None for v in _lv.values()) and max(v[1] for v in _lv.values()) - min(v[1] for v in _lv.values()) <= 0.5 and all(abs(v[1]) <= 0.5 for v in _lv.values()), f"each from its middle: {_lv}")
    _pg.close()

    for _ctx, _where in ((_phone, "phone"), (_desk, "desk")):
        _pg = _ctx.new_page(); browsing.goto(_pg, BASE, "/gallery")
        _tile = f'article.tile[data-id="{_fx["id"]}"]'
        _pg.wait_for_selector(_tile + " .skribl-inline-play svg", state="visible")
        _pg.add_style_tag(content=_HIDE)
        _pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", _tile)
        _pg.wait_for_timeout(300)
        if _where == "phone":
            # A Gallery card's Play is a pill that says how it was drawn (the
            # owner's pick after v324): its arrow leads the words, so it is
            # held level, not centred across the pill. The disc is read on
            # the preview feed below, where a post keeps it.
            # The words put out of the reading, so the ink read is the arrow's.
            _pg.evaluate("(s) => document.querySelector(s).style.color = 'transparent'", _tile + " .skribl-inline-play span")
            _pg.evaluate(_GRID, _tile + " .skribl-inline-play"); _pg.wait_for_timeout(60)
            _pl = _optical(_pg, _tile + " .skribl-inline-play")
            check("the Gallery card's pill: its arrow sits level in it, within a third of a pixel",
                  _pl is not None and abs(_pl[1]) <= 1 / 3, f"optical offset {_pl} px")
        _pg.evaluate("(s) => document.querySelector(s).classList.add('ctl-on')", _tile)
        _pg.wait_for_timeout(300)
        _centred(f"the Gallery card's Play, {_where}", _read(_pg, _tile + " .skfull-card .skfull-play"))
        _pg.close()
    # THE DISC, where a post keeps it: the in-post player with its line under
    # it, as every skribls.net post is drawn (the preview feed is that page).
    _pg = _phone.new_page(); browsing.goto(_pg, BASE, "/feed")
    _post = f'[data-skribl-id="{_fx["id"]}"]'
    _pg.wait_for_selector(_post + " .skribl-inline-play svg", state="visible")
    _pg.add_style_tag(content=_HIDE)
    _pg.evaluate("(s) => document.querySelector(s).scrollIntoView({ block: 'center' })", _post)
    _pg.wait_for_timeout(300)
    _centred("the Play inside a post (the in-post player: every skribls.net post)", _read(_pg, _post + " .skribl-inline-play"))
    _pg.close()

    for _path, _boot in (("/skribl-pad", "pad"), ("/flip", "flip")):
        _pg = _phone.new_page(); browsing.goto(_pg, BASE, _path)
        _pg.wait_for_function(f"() => window.__skriblBoot && window.__skriblBoot.{_boot}")
        _pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); document.body.classList.add('playback-paused'); }")
        _pg.wait_for_selector(".tap-paused-disc svg", state="visible")
        _pg.add_style_tag(content=_HIDE)
        _pg.wait_for_timeout(200)
        _centred(f"{'the Pad' if _boot == 'pad' else 'Flip'}'s paused Play (tap to pause)", _read(_pg, ".tap-paused-disc"))
        _pg.close()
    _be.close()

# ---------------------------------------------------------------------------
# THE ENDS (the owner, Nov 27, a screenshot of Make's pencil with a circle
# drawn round "a little nub that needs fixing"). Where one line of an icon ends
# on another it ends ON it: a round end that runs past the line it meets pokes
# out of it, and a phone at 3x shows the bump. The pencil's band ran 0.21 past
# its left edge; the check found fifteen more such ends in eight drawings
# (Flip's book in five places, Flip's loop arrows in two, the heart, both eyes,
# Flip's scissors). Read from the source, every icon drawing in the tree;
# harness/tools/iconends.py says how, and what it does not call a nub (an
# overhang drawn on purpose, a gap).
print("\nTHE ENDS — no line of an icon pokes out of the line it ends on")
# Names of its own: `_pl` above is a measurement by now, not pathlib.
import pathlib as _ends_pl, re as _ends_re  # noqa: E402
_ENDS_ROOT = _ends_pl.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_ENDS_ROOT / "harness" / "tools"))
import iconends as _ie  # noqa: E402
# The instrument first, on drawings whose answer is known.
_PENCIL = "M4.5 19.5l1-4.2L16.2 4.6a2.4 2.4 0 0 1 3.4 3.4L8.9 18.7z"


def _ends(ds, w=2):
    return _ie.nubs([(p, c, w, "round") for d in ds for p, c in _ie.path_polylines(d)])


_was = _ends(["M15 5.5 18.5 9", _PENCIL])
check("the instrument finds the pencil's nub as Make drew it (0.21 past its edge)",
      len(_was) == 1 and abs(_was[0]["by"] - 0.212) < 0.01, f"{_was}")
_now = _ends(["M15.15 5.65 18.55 9.05", _PENCIL])
check("...and none once the band's ends sit on the pencil's two edges", not _now, f"{_now}")
_lid = _ends(["M3 6h18", "M8 6V4h8v2", "M19 6l-1 14H6L5 6"])
check("...nor on a bin whose lid is drawn wider than it on purpose (an overhang, not a nub)", not _lid, f"{_lid}")
_t = _ends(["M4 6 L20 6", "M12 5.6 L12 18"])
check("...and a T whose stem runs 0.4 past its bar pokes out by 0.4",
      len(_t) == 1 and abs(_t[0]["by"] - 0.4) < 0.01, f"{_t}")
_site = [w for w, st in _ie.site_drawings() if st]
_macros = [m for m in _ends_re.findall(r"{%\s*macro\s+([a-z_]+)\s*\(",
                                       (_ENDS_ROOT / "social/templates/social/_icons.html").read_text(encoding="utf-8"))
           if not m.startswith("_") and m != "ring"]             # the ring a page stands in: not an icon
check("it reads every one of the site's icons (each macro, filled and lit too)",
      len({w.split(" ")[-1].split("(")[0] for w in _site}) >= len(_macros) - 1,
      f"{len(_site)} drawings for {len(_macros)} macros")
_src = [w for w, st in _ie.source_drawings() if st]
check("...and the inline icons of the templates and scripts (no silent zero)", len(_src) >= 200,
      f"{len(_src)} drawings read")
_found = _ie.report()
check(f"no icon's line pokes out of the line it ends on by {_ie.NUB_MIN} units or more",
      not _found, "; ".join(f"{w} at {a} by {b}" for w, a, b in _found[:6]))

# ---------------------------------------------------------------------------
# THE BLOOBY SET (the owner's "Default to yes on all but make's pencil", Nov 27,
# to the icon check; the rule is written at the top of social/_icons.html).
# Inside one menu the icons were drawn at different sizes and lines: the ☰
# sheet's ran 15.4 to 17.6px tall, a post's ⋯ 16.1 to 17.8, the plain line at
# 2 beside the pen's 2.1, and the gear's hole sat half a unit below the middle
# of its teeth ("the circle in the gear icon looks off-center"). Read from the
# source, every site icon as its pages draw it; the top of Home, as painted, is
# verify_socialletters 15's.
print("\nTHE BLOOBY SET — one line, each icon centred, a sheet's icons one height")
_SHEET_H = 16.8 * 24 / 22          # 16.8px at a sheet's 22px, the line included


def _box(html):
    (x0, y0, x1, y1), vb, lines = _ie.ink(html)
    return max(x1 - x0, y1 - y0), (x0 + x1) / 2 - (vb[0] + vb[2] / 2), (y0 + y1) / 2 - (vb[1] + vb[3] / 2), lines


def _svg24(body, sw="2"):
    return (f'<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="{sw}" '
            f'stroke-linecap="round" stroke-linejoin="round">{body}</svg>')


def _hole_off(d, cx, cy):
    """How far a gear's hole sits from the middle of its teeth (its path's box)."""
    pts = [q for p, _ in _ie.path_polylines(d) for q in p]
    xs, ys = [q[0] for q in pts], [q[1] for q in pts]
    return cx - (min(xs) + max(xs)) / 2, cy - (min(ys) + max(ys)) / 2


# The instrument first, on the drawings as they were (main before Nov 27).
_GEAR_WAS = ("M10.3 3.5h3.4l.5 2.4 1.6.9 2.3-.8 1.7 2.9-1.8 1.6v1.9l1.8 1.6-1.7 2.9-2.3-.8-1.6.9-.5 2.4h-3.4"
             "l-.5-2.4-1.6-.9-2.3.8-1.7-2.9 1.8-1.6v-1.9L4.2 8.9l1.7-2.9 2.3.8 1.6-.9z")
_was = _hole_off(_GEAR_WAS, 12, 12)
check("the instrument: the gear as it was has its hole (12, 12) half a unit below its teeth's middle",
      abs(_was[0]) < 0.01 and abs(_was[1] - 0.55) < 0.02, f"hole off by {_was[0]:+.2f}, {_was[1]:+.2f}")
_lock_was = _box(_svg24('<path d="M 6.0,11.0 C 9.8,10.8 14.2,10.9 18.0,11.1 L 17.9,19.6 C 14.0,19.8 9.9,19.7 6.1,19.6 Z"/>'
                        '<path d="M 8.6,10.9 C 8.4,7.6 9.6,5.0 12.0,5.0 C 14.4,5.0 15.6,7.4 15.4,10.9"/>'
                        '<path d="M 12.0,14.4 L 12.0,16.2"/>', "2.1"))
check("...and the padlock as it was stands 16.8 units, short of a sheet's 18.33",
      abs(_lock_was[0] - 16.82) < 0.05, f"{_lock_was[0]:.2f}")
_flag_was = _box(_svg24('<path d="M6 21V4.5"/><path d="M6 4.5h10.5l-1.8 4 1.8 4H6"/>'))
check("...and the flag as it was sits three quarters of a unit off its box's middle, both ways",
      abs(_flag_was[1] + 0.75) < 0.02 and abs(_flag_was[2] - 0.75) < 0.02, f"{_flag_was[1]:+.2f}, {_flag_was[2]:+.2f}")

# A sheet's icons, read off the templates: every row's icon, one height, centred.
_rows = _ie.sheet_rows()
_mod = _ie._icons_module()
_names = {m for _, m, _ in _rows}
check("it reads every sheet's rows off the templates: the ☰'s, a post's, a comment's, a person's, a letter's"
      " and the repost sheet's (no silent zero)",
      len(_rows) >= 30 and {"how", "gear", "lock", "pin", "eye_closed", "quote", "drawback"} <= _names
      and ("back", (("fit", True),)) in {(m, tuple(sorted(k.items()))) for _, m, k in _rows},
      f"{len(_rows)} rows, {sorted(_names)}")
_off = []
for _t, _m, _k in _rows:
    _l, _dx, _dy, _ = _box(str(getattr(_mod, _m)(**_k)))
    if abs(_l - _SHEET_H) > 0.05 or abs(_dx) > 0.05 or abs(_dy) > 0.05:
        _off.append(f"{_t}: {_m}{_k or ''} {_l:.2f} tall, off {_dx:+.2f},{_dy:+.2f}")
check(f"every icon a sheet's rows draw stands {_SHEET_H:.2f} units at its longer side, its line included (16.8px at a"
      " sheet's 22px), its ink centred in its box", not _off, "; ".join(_off[:5]))

# One line, and each icon centred: every site icon as its pages draw it.
# Each named exception says why, and nothing else may differ.
_OWN_LINE = {"explore": 1.6, "explore(filled)": 1.6,    # Blooby in the bar: his own drawing's line
             "search(lit)": 2.9,                          # Search lit: the place you are on, heavier
             "draft": 2.4,                                # a draft's tiny chip, so at 11px it reads as a pen
             "quote": 1.7,                                # its two marks' insides stay open at 22px
             "pen": 2.0}                                  # Make's pencil: the owner's "Leave it alone"
_OWN_MIDDLE = {"play",                                    # a triangle's weight is at its back
               "face_edit",                               # the face is centred; its curl runs off to the side
               "explore", "explore(filled)",              # Blooby in the bar, as the owner chose him
               "pen",                                     # Make's pencil: "Leave it alone"
               "ring"}                                    # the ring the page you are on stands in, at its icon's feet: not an icon
_lines, _middles = [], []
for _label, _name, _kw, _html in _ie.site_macros():
    _l, _dx, _dy, _ls = _box(_html)
    _want = _OWN_LINE.get(_label, 2.1)
    if any(abs(x - _want) > 1e-6 for x in _ls):
        _lines.append(f"{_label} {sorted(_ls)}")
    if _label not in _OWN_MIDDLE and (abs(_dx) > 1 / 3 + 1e-3 or abs(_dy) > 1 / 3 + 1e-3):
        _middles.append(f"{_label} {_dx:+.2f},{_dy:+.2f}")
check("one line: every site icon is drawn in the set's 2.1, but for the six that say why", not _lines, "; ".join(_lines))
check("each site icon's ink centred in its box, within a third of a unit, but for the ones that say why",
      not _middles, "; ".join(_middles))
_g = str(_mod.gear())
_gd = _ends_re.search(r'<path d="([^"]+)"', _g).group(1)
_gc = _ends_re.search(r'<circle cx="([^"]+)" cy="([^"]+)"', _g)
_now = _hole_off(_gd, float(_gc.group(1)), float(_gc.group(2)))
check("the gear's hole sits at its teeth's middle (the owner: \"the circle in the gear icon looks off-center\")",
      abs(_now[0]) < 0.05 and abs(_now[1]) < 0.05, f"hole off by {_now[0]:+.2f}, {_now[1]:+.2f}")

# ---------------------------------------------------------------------------
# THE BELL (the owner, Dec 11, of the bell at the top of Home: "Show me some
# slightly different bells"; then "I like B, but the tongue/clapper could be
# better", and "All yes" to the clapper mock's 2). B is the bell in one line
# that closes on itself, its lip turned under at each end in a soft round
# foot, where its lip had been a second line laid across its feet; its
# clapper a solid half-moon hanging clear of the rim, where it had been an
# open smile with its ends on the rim. Read from the source by its geometry,
# not its classes: the bell is its largest part, the clapper the part that
# starts lowest, and the rim whatever is drawn above the clapper's span.
print("\nTHE BELL — one shape, its clapper solid and clear of the rim")


def _bell_read(html):
    """The bell as drawn: one closed line and no second line across its feet;
    its clapper closed and solid; the clapper's clearance under the rim (its
    ink's top to the lowest ink above its span, in units); the body filled."""
    els = []
    for attrs in _ends_re.findall(r"<path\b([^>]*?)/?>", html):
        a = dict(_ends_re.findall(r'([\w-]+)="([^"]*)"', attrs))
        pts = [q for p, _c in _ie.path_polylines(a["d"]) for q in p]
        els.append({"closed": a["d"].rstrip().upper().endswith("Z"), "fill": a.get("fill"), "pts": pts,
                    "x0": min(x for x, _ in pts), "x1": max(x for x, _ in pts),
                    "y0": min(y for _, y in pts), "y1": max(y for _, y in pts)})
    big = max(els, key=lambda e: (e["x1"] - e["x0"]) * (e["y1"] - e["y0"]))
    low = max(els, key=lambda e: e["y0"])
    lips = [e for e in els if e is not big and e is not low and e["x1"] - e["x0"] > (big["x1"] - big["x0"]) / 2]
    above = [y for e in els if e is not low for x, y in e["pts"] if low["x0"] <= x <= low["x1"]]
    return {"one": big["closed"] and not lips, "solid": low["closed"] and low["fill"] == "currentColor",
            "gap": round((low["y0"] - 1.05) - (max(above) + 1.05), 2), "filled": big["fill"] == "currentColor"}


# The instrument first, on the bell as it was (main before Dec 11).
_BELL_WAS = _svg24('<path d="M 6.1,16.5 C 6.9,15.3 7.0,13.8 7.0,11.6 C 7.0,8.0 9.1,5.5 12.0,5.5 C 14.9,5.5 17.0,8.0 17.0,11.6'
                   ' C 17.0,13.8 17.1,15.3 17.9,16.5"/><path d="M 4.6,16.9 C 8.6,17.6 15.4,17.6 19.4,16.9"/>'
                   '<path d="M 12.0,5.4 L 12.0,3.6"/><path d="M 10.1,19.6 C 10.6,20.6 11.3,21.0 12.0,21.0 C 12.7,21.0 13.4,20.6'
                   ' 13.9,19.6"/>', "2.1")
_was = _bell_read(_BELL_WAS)
check("the instrument: the bell as it was reads as a dome with a second line across its feet, its clapper an open smile"
      " all but on the rim (0.07 units under it, a tenth of a pixel)",
      not _was["one"] and not _was["solid"] and abs(_was["gap"] - 0.07) < 0.02, json.dumps(_was))
_bells = {"line": _bell_read(str(_mod.bell())), "filled": _bell_read(str(_mod.bell(filled=True))),
          "with its dot": _bell_read(str(_mod.bell(dot="new")))}
check("the bell is one line that closes on itself, its lip turned under in round feet, no second line across them;"
      " in its line, with its dot, and filled",
      all(v["one"] for v in _bells.values()), json.dumps(_bells))
check("its clapper is solid, and hangs clear of the rim by at least half a unit (0.74: 0.8px at the top's 26px)",
      all(v["solid"] and v["gap"] >= 0.5 for v in _bells.values()), json.dumps(_bells))
check("its body fills on Activity's own page and nowhere else", _bells["filled"]["filled"]
      and not _bells["line"]["filled"] and not _bells["with its dot"]["filled"], json.dumps(_bells))

# ---------------------------------------------------------------------------
# THE NIB (the owner, Dec 12, with a screenshot of the Pad's pen button: "if
# you want it big for the button, why not use the pen nib with purple ink
# under it like screenshot", then "Yes, the nib with the words beside"). Draw
# is the Pad's own nib, drawn as an SVG (skribl/_skribl_nib.html) everywhere
# Draw and Flip appear: Make's two cards, the composer's, a comment's Draw and
# Flip, and the switch between the editors; Flip the book beside it. Held to
# the pen button's own numbers (lib/penswoosh.js, read off the file and worked
# through by harness/tools/nibgeom.py: the 45 degree turn, the dipped tip, the
# slit, the hole, the line it leaves), so a change to either is a red until
# the other follows; and every place draws the one partial, never a copy.
print("\nTHE NIB — Draw is the Pad's own nib, one drawing everywhere Draw and Flip appear")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
import nibgeom as _ng  # noqa: E402
import jinja2 as _nj  # noqa: E402

_nibmod = _nj.Environment(loader=_nj.FileSystemLoader(os.path.join(_ng.ROOT, "skribl/templates"))) \
    .get_template("skribl/_skribl_nib.html").module


def _nib_parts(html):
    """The drawing part by part, by class: a path's d and its paint, a circle's middle and size."""
    out = {}
    for tag, attrs in _ends_re.findall(r"<(path|circle)\b([^>]*?)/?>", html):
        a = dict(_ends_re.findall(r'([\w-]+)="([^"]*)"', attrs))
        out.setdefault(a.get("class", ""), []).append(a)
    return out


def _same(d1, d2, tol=0.011):
    """Two paths of M, L, C and Z the same to a hundredth of a unit."""
    p1, p2 = _ng.parse(d1), _ng.parse(d2)
    if [c for c, _ in p1] != [c for c, _ in p2]:
        return False
    return all(len(a) == len(b) and all(abs(x1 - x2) <= tol and abs(y1 - y2) <= tol for (x1, y1), (x2, y2) in zip(a, b))
               for (_, a), (_, b) in zip(p1, p2))


def _nib_read(html):
    """Each of the nib's parts against the pen button's: True where the same."""
    want, got = _ng.drawing(), _nib_parts(html)
    one = lambda k: (got.get(k) or [{}])[0]
    vb = _ends_re.search(r'viewBox="([^"]+)"', html).group(1)
    hole = one("nib-hole")
    return {"body": _same(one("nib-body").get("d", "M 0 0"), want["body"]) and one("nib-body").get("fill") == "currentColor",
            "collar": _same(one("nib-collar").get("d", "M 0 0"), want["collar"]) and one("nib-collar").get("fill") == "currentColor",
            "dipped": _same(one("nib-dip").get("d", "M 0 0"), want["dip"]) and one("nib-dip").get("fill") == "#7c5cff",
            "slit": _same(one("nib-slit").get("d", "M 0 0"), want["slit"]) and one("nib-slit").get("stroke") == "#7c5cff"
                    and float(one("nib-slit").get("stroke-width", 0)) == want["slit_w"],
            "hole": (hole.get("cx"), hole.get("cy"), hole.get("r")) == want["hole"] and hole.get("fill") == "#7c5cff",
            "line": _same(one("nib-line").get("d", "M 0 0"), want["line"]) and one("nib-line").get("stroke") == "#7c5cff"
                    and float(one("nib-line").get("stroke-width", 0)) == want["line_w"] and one("nib-line").get("pathLength") == "1",
            "box": vb == _ng.viewbox(want)}


# The instrument first: the pen button's nib unturned, and turned but a hair off, are not it.
_want = _ng.drawing()
check("the instrument: the pen button's own body, not turned, is not the turned nib; a turned nib moved"
      " a twentieth of a unit is not it either; the turned nib is",
      not _same(_ng.swoosh()["body"], _want["body"])
      and not _same(_want["body"].replace("2.19 -7.71", "2.24 -7.71"), _want["body"]) and _same(_want["body"], _want["body"]),
      _want["body"])
_nib_html, _book_html = str(_nibmod.nib()), str(_nibmod.book())
_nr = _nib_read(_nib_html)
check("Draw's nib is the Pad's pen button's, part by part: its body and collar in the word's ink, turned as the button"
      " turns them; the tip dipped in Skribl purple where the button's clip cuts it; the slit and the hole; the line it"
      " leaves (2 wide, drawn toward the tip, one unit long to draw in); its box round its ink",
      all(_nr.values()), json.dumps(_nr))
_nl, _ndx, _ndy, _ = _box(_nib_html)
_bl, _bdx, _bdy, _ = _box(_book_html)
_bp = _nib_parts(_book_html)
check("Flip's book beside it: two paper pages edged in the word's ink, a purple ball and the trail it came by;"
      " each drawing's ink centred in its box",
      len(_bp.get("book-page", [])) == 2 and all(p.get("fill") == "#fff" and p.get("stroke") == "currentColor" for p in _bp["book-page"])
      and len(_bp.get("book-ball", [])) == 1 and _bp["book-ball"][0].get("fill") == "#7c5cff"
      and len(_bp.get("book-trail", [])) == 1 and _bp["book-trail"][0].get("stroke") == "#7c5cff"
      and max(abs(_ndx), abs(_ndy), abs(_bdx), abs(_bdy)) <= 0.05,
      f"nib off {_ndx:+.2f},{_ndy:+.2f}; book off {_bdx:+.2f},{_bdy:+.2f}; book parts {sorted(_bp)}")
# Every place Draw and Flip appear draws the one partial; no copy of the nib anywhere else.
_NIB_AT = {"social/templates/social/_make.html": 1, "social/templates/social/_compose.html": 1,
           "social/templates/social/_comments.html": 1, "skribl/templates/skribl/_skribl_menu.html": 1}
_at = {}
for _rel in _NIB_AT:
    _t = open(os.path.join(_ng.ROOT, _rel), encoding="utf-8").read()
    _at[_rel] = ("from 'skribl/_skribl_nib.html' import nib, book" in _t, len(_ends_re.findall(r"{{\s*nib\(\)\s*}}", _t)),
                 len(_ends_re.findall(r"{{\s*book\(\)\s*}}", _t)), "make_draw" in _t or "make_flip" in _t)
_body_d = _want["body"].split(" C ")[0]
# The three modules that write their marks out as strings (a Pad drawing's mark, below) are held to the partial
# element for element by the row after next; anywhere else, the nib's drawing is a copy.
_WRITE_OUT = ("skribl/static/lib/postedui.js", "skribl/static/gallery.js", "skribl/static/lib/savedrafts.js")
_copies = []
for _pat in ("social/templates/social/*.html", "skribl/templates/skribl/*.html", "skribl/static/*.js", "skribl/static/lib/*.js",
             "social/static/*.js", "social/static/*.css", "skribl/static/*.css"):
    for _f in _ends_pl.Path(_ng.ROOT).glob(_pat):
        _rel = str(_f.relative_to(_ng.ROOT))
        if _f.name != "_skribl_nib.html" and _rel not in _WRITE_OUT and _body_d in _f.read_text(encoding="utf-8"):
            _copies.append(_rel)
check("everywhere Draw and Flip appear draws the one partial: Make's cards, the composer's, a comment's Draw and"
      " Flip, the editors' switch, each the nib and the book once; nothing still draws the old pen icons, and no"
      " copy of the nib's drawing sits anywhere else (the modules that write a Pad drawing's mark out are held to"
      " the partial below)",
      all(v[0] and v[1] == 1 and v[2] == 1 and not v[3] for v in _at.values()) and not _copies,
      json.dumps({"places": _at, "copies": _copies}))

# FLIP'S BOOK WHEREVER A FLIP IS MARKED (main red after #1310: verify_posted, "the tray's Flip icon is the same
# book that opens Flip", the switch's book changed and the Library's mark did not). "A Flip is marked with a book
# everywhere in this product" (gallery.js): the Library's rows (lib/postedui.js), the Gallery's tiles
# (gallery.js) and the drafts sheet (lib/savedrafts.js) write the book out, as they write their marks, and the
# page menu draws the partial; each the switch's book element for element, and the old line book nowhere.
_book_els = _ends_re.findall(r"<(?:path|circle)\b[^>]*?/>", _book_html)
_marks = {}
for _rel in ("skribl/static/lib/postedui.js", "skribl/static/gallery.js", "skribl/static/lib/savedrafts.js"):
    _src = re.sub(r"'\s*\+\s*'", "", open(os.path.join(_ng.ROOT, _rel), encoding="utf-8").read())
    _marks[_rel] = all(el in _src for el in _book_els)
_pm = open(os.path.join(_ng.ROOT, "skribl/templates/skribl/_skribl_page_menu.html"), encoding="utf-8").read()
_marks["skribl/templates/skribl/_skribl_page_menu.html"] = (bool(_ends_re.search(r"from 'skribl/_skribl_nib\.html' import (?:nib, )?book\b", _pm))
                                                          and "{{ book() }}<span class=\"pm-text\">Skribl Flip" in _pm)
_old_book = []
for _pat in ("social/templates/social/*.html", "skribl/templates/skribl/*.html", "skribl/static/*.js",
             "skribl/static/lib/*.js", "social/static/*.js"):
    for _f in _ends_pl.Path(_ng.ROOT).glob(_pat):
        if "M12 6.5C9.5 4.9 6.4 4.6 3 5.2v13" in _f.read_text(encoding="utf-8"):
            _old_book.append(str(_f.relative_to(_ng.ROOT)))
check("a Flip is marked with the one book everywhere: the Library's rows, the Gallery's tiles and the drafts sheet"
      " write out the switch's book element for element, the page menu draws the partial, and the old line book is"
      " nowhere",
      len(_book_els) == 4 and all(_marks.values()) and not _old_book,
      json.dumps({"marks": _marks, "old book in": _old_book}))

# THE PAD'S NIB WHEREVER A PAD DRAWING IS MARKED (the owner's "Yes", Dec 12, to the Pad's mark beside Flip's book:
# claude.ai artifact 1D5i35jmqw5a5QpYdxR4gQ). Where a Flip wears the book, a Pad drawing wears the nib: the
# Library's rows (lib/postedui.js ICON_PAD), the Gallery's tiles (gallery.js ICON_PAD) and the drafts sheet's Open
# in Pad (lib/savedrafts.js NIB) write it out, as those modules write their marks, and the page menu draws the
# partial. Read off the mechanism: the value each module gives its Pad mark, the drafts sheet's choice between its
# two, the page menu's Pad row; each the partial's drawing to the character, its class aside. The pencil stays
# the row's Edit (an action, not a kind).
def _js_str(src, name):
    m = _ends_re.search(r"var\s+" + name + r"\s*=\s*((?:'[^']*'\s*\+?\s*)+);", src)
    return "".join(_ends_re.findall(r"'([^']*)'", m.group(1))) if m else ""


def _flat(svg):
    return _ends_re.sub(r'^<svg class="[^"]*"', '<svg class="nib-ic"', _ends_re.sub(r">\s*\n\s*<", "><", svg.strip()))


_nib_flat = _flat(_nib_html)
_pad = {}
for _rel, _var in (("skribl/static/lib/postedui.js", "ICON_PAD"), ("skribl/static/gallery.js", "ICON_PAD"),
                   ("skribl/static/lib/savedrafts.js", "NIB")):
    _src = open(os.path.join(_ng.ROOT, _rel), encoding="utf-8").read()
    _pad[_rel] = _flat(_js_str(_src, _var)) == _nib_flat
_sd = open(os.path.join(_ng.ROOT, "skribl/static/lib/savedrafts.js"), encoding="utf-8").read()
_pad["savedrafts.js Open in Pad draws NIB"] = bool(_ends_re.search(r"go\.innerHTML = \(flip \? BOOK : NIB\)", _sd))
_pad["skribl/templates/skribl/_skribl_page_menu.html"] = ("from 'skribl/_skribl_nib.html' import nib, book" in _pm
                                                        and '{{ nib() }}<span class="pm-text">Skribl Pad' in _pm)
check("a Pad drawing is marked with the one nib everywhere: the Library's rows, the Gallery's tiles and the drafts"
      " sheet's Open in Pad give it the switch's nib to the character, and the page menu's Pad row draws the partial",
      _nib_flat.startswith('<svg class="nib-ic" viewBox=') and all(_pad.values()), json.dumps(_pad))

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(n for _, n in bad)))
sys.exit(1 if bad else 0)
