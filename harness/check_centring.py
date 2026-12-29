"""Every control's mark sits in the middle of what you see: the centring census.

The owner: "Some buttons with regular ascii or Unicode doesn't get centered",
and then: build the checker into the harness, so it catches new buttons on its
own. (Later, on demand rather than in every battery: see ON DEMAND below.)

1. FIND EVERYTHING, THEN PROVE IT WAS REACHED. The population is read from
   the source (harness/centring_inventory.py: every <button>, role="button",
   and button a script builds, on every page). The suite then drives each page
   into every state where controls show -- drawers, sheets, menus, trays,
   popovers, dialogs, overlays, the replay, the Post sheet in each state -- and
   FAILS if a control in the inventory was never reached. A deliberate
   exception is named in UNREACHABLE with its reason.

2. MEASURE WHAT THE EYE SEES. Every reached control whose face is a symbol, an
   icon or a label of three characters or fewer, and the badges and chips, is
   photographed three times: as it is, with its mark hidden, and with the whole
   control hidden. The first two differ by the INK; the last two differ by the
   control's PAINTED SHAPE (its background and border), which is what the eye
   centres the mark in -- not its layout box, which can be wider than what is
   drawn. Optical centre = midpoint of the ink box's centre and the ink's
   centre of mass (the method of verify_icons.py's CENTRING section). A
   control with nothing painted is centred in its box. Measured at 402x874,
   390x664 and 1280x800, at 3x, in light and dark; anything off by more than a
   third of a CSS pixel (one screen pixel on an iPhone) is flagged. A label
   made of text is measured in every installed face, because where text sits
   depends on the font.

3. NO TYPED SYMBOLS. A mark typed as a character (+ - x ... arrows) sits at a
   different height in every font, and the owner's iPhone (SF) and Windows
   (Segoe UI) fonts are not in this container, so it can never be verified for
   them. The suite fails on any control whose visible face is nothing but a
   Unicode symbol (read from the DOM's own text nodes); a label with a symbol
   in it ("16×", "Loop ×2") is text, and is measured as text.

ON DEMAND, NOT IN THE BATTERY (owner: "The centering script/harness should be
used whenever checking buttons in the future. We don't need to run it every
seal, but we should use it whenever we need it"). Named check_*, not verify_*,
so neither a bare run_harness.sh nor a seal picks it up. Run it directly, with
a server up (harness/bootstrap.sh):

    python3 harness/check_centring.py               the everyday run, about two minutes
    CENTRING_FULL=1 python3 harness/check_centring.py   the full sweep, about 17 minutes
    CENTRING_COMBOS=phone-light CENTRING_SCENARIOS=0 python3 harness/check_centring.py   one screen, one page

TWO MINUTES, NOT SEVENTEEN (owner: "make the centring check take a couple
minutes at most. I can visually tell when things look off if need be."). The
full sweep measures six screens in three faces, and 84% of its 5,582
measurements were text, photographed once for each face. The everyday run
measures two screens -- a phone in dark and a desk in light, so both sizes
and both themes are seen -- with text in one face, on the two editors and the
link player, which hold about 170 of the inventory's 232 controls. The
Library, Gallery and feed, the error and signed-in states, and the reach of
every control in the inventory are the full sweep's. And the everyday run
fails only on a NEW finding: whether a listed one has since been fixed is
housekeeping for the full sweep, because a near-threshold finding wobbles
across that line from run to run and a gate that cries wolf gets ignored.

KNOWN FINDINGS SHRINK, NEW ONES FAIL. harness/centring_baseline.json lists what
the first full run found (off-centre marks, typed symbols). A finding not on the
list fails; in the full sweep a listed one that no longer reproduces fails too,
so the list only gets shorter -- take it off with CENTRING_WRITE_BASELINE=1,
which rewrites the entries this run measured and keeps the rest.

THREE PHOTOGRAPHS WOBBLE between full sweeps, and only those: the Gallery's
report-sheet Cancel (a dark pill a shade off its backdrop), the other-tab
bar's "Keep for later" (the bar's shadow inside the patch) and the draw
drawer's "High" (in DejaVu). Each sits centred in its crop, and which screen
reads one as off changes from run to run. Two full sweeps on one day, the
first waiting on fixed sleeps and the second settling, agreed within a quarter
pixel on 2,251 of the 2,254 entries both listed. The three that moved were
these, and so were five of the nine that only one of them listed; the other
four are the Library's end-of-list icons at 0.52px, just over the line. A
full sweep that differs only there wants its list rewritten, not a fix.

Writes a report to $CENTRING_OUT (default /tmp/centring-out): report.json and a
3x crop of each flagged control with crosshairs (green: the painted shape's
centre; magenta: the mark's optical centre).
"""
import io
import json
import math
import os
import pathlib
import re
import struct
import sys
import time
import urllib.request

from assertions import make_check
import browsing
import centring_inventory
import waits

try:
    from playwright.sync_api import sync_playwright
    from PIL import Image, ImageChops, ImageDraw
except ImportError:
    print("SKIP: playwright or Pillow is not installed")
    sys.exit(0)

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
OUT = pathlib.Path(os.environ.get("CENTRING_OUT", "/tmp/centring-out"))
OUT.mkdir(parents=True, exist_ok=True)
results = []
check = make_check(results, with_detail=True)

TOL = 1 / 3          # CSS px: one screen pixel at 3x
DPR = 3
ALL_FACES = ("Liberation Sans", "DejaVu Sans", "FreeSans")
COMBOS = [("phone", {"width": 402, "height": 874}, True), ("short", {"width": 390, "height": 664}, True),
          ("desk", {"width": 1280, "height": 800}, False)]
THEMES = ("light", "dark")
FULL_SWEEP = bool(os.environ.get("CENTRING_FULL"))
FAST_COMBOS = ("phone-dark", "desk-light")
FAST_SCENARIOS = (0, 1, 12)      # scenarios() below: the Pad, Flip and the link player
FACES = (tuple(filter(None, os.environ.get("CENTRING_FACES", "").split(",")))
         or (ALL_FACES if FULL_SWEEP else ALL_FACES[:1]))
ONLY = (set(filter(None, os.environ.get("CENTRING_COMBOS", "").split(",")))
        or (set() if FULL_SWEEP else set(FAST_COMBOS)))
ONLY_SCEN = (set(filter(None, os.environ.get("CENTRING_SCENARIOS", "").split(",")))   # indexes into scenarios()
             or (set() if FULL_SWEEP else {str(i) for i in FAST_SCENARIOS}))
# What a scenario costs, in the measurements one screen of it makes (a full
# sweep, October 2026), so the processes below can be handed equal shares.
SCEN_WEIGHT = {0: 160, 1: 150, 2: 10, 3: 10, 4: 20, 5: 15, 6: 15, 7: 60, 8: 30, 9: 5,
               10: 12, 11: 5, 12: 20, 13: 5, 14: 5, 15: 10, 16: 5, 17: 10, 18: 5}
# SIDE BY SIDE. Screens and pages share nothing but the server, so the work is
# handed to CENTRING_JOBS processes (default 4, one a core): each this file with
# CENTRING_COMBOS and CENTRING_SCENARIOS naming its share and CENTRING_PART the
# file it writes what it measured into; this one merges the parts and gives the
# verdicts. CENTRING_JOBS=1 runs everything in this process.
JOBS = max(1, int(os.environ.get("CENTRING_JOBS", "4") or 1))
PART = os.environ.get("CENTRING_PART")
CROP_PREFIX = os.environ.get("CENTRING_CROP_PREFIX", "")

# Controls the suite does not reach, each with its reason. Kept short: an
# entry here is a control nobody checks.
UNREACHABLE = {
    # The music trim nudges appear only once a track has decoded and a range
    # is set; this headless pass loads no audio. verify_ux and verify_parity drive them.
    ".nudge-btn": "music trim, needs a decoded track",
}

# Badges and chips that are not buttons but carry a mark the eye centres.
EXTRA = ".holdbadge, .loopchip, .rl-speed, .tool-badge, .tab-dot-badge"

HIDE_CSS = (".__ctr_ink, .__ctr_ink * { color: transparent !important; -webkit-text-fill-color: transparent !important;"
            " text-shadow: none !important; }"
            " .__ctr_ink svg, .__ctr_ink img, .__ctr_ink::before, .__ctr_ink::after { visibility: hidden !important; }"
            " .__ctr_gone { visibility: hidden !important; }"
            # A status dot or count on a control is its own mark: hidden in all
            # three shots, so it moves neither the face nor the shape.
            " .__ctr_ink .tab-dot, .__ctr_meas .tab-dot, .__ctr_meas .tab-dot-badge, .__ctr_meas .tool-badge { visibility: hidden !important; }"
            " *, *::before, *::after { transition: none !important; animation: none !important; caret-color: transparent !important; }")

SCAN = r"""(extra) => {
  const out = [], vw = innerWidth, vh = innerHeight;
  const els = new Set([...document.querySelectorAll('button, [role=button], ' + extra)]);
  let n = window.__ctrN || 0;
  for (const el of els) {
    const r = el.getBoundingClientRect();
    if (r.width < 4 || r.height < 4) continue;
    if (r.right <= 0 || r.bottom <= 0 || r.left >= vw || r.top >= vh) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === 'hidden' || +cs.opacity < 0.05) continue;
    const cx = Math.min(vw - 1, Math.max(0, r.left + r.width / 2)), cy = Math.min(vh - 1, Math.max(0, r.top + r.height / 2));
    const hit = document.elementFromPoint(cx, cy);
    if (!hit || !(hit === el || el.contains(hit) || hit.contains(el))) continue;   // painted, not merely laid out
    // ...and painted WHOLE: a control half under a sheet's edge or scrolled
    // out of its list has a rect but not a face to measure.
    const ins = Math.min(3, r.width / 4, r.height / 4);
    const whole = [[r.left + ins, r.top + ins], [r.right - ins, r.top + ins], [r.left + ins, r.bottom - ins], [r.right - ins, r.bottom - ins]]
      .every(([x, y]) => { if (x < 0 || y < 0 || x >= vw || y >= vh) return false; const h = document.elementFromPoint(x, y);
        return !!h && (h === el || el.contains(h) || h.contains(el)); });
    if (!el.dataset.ctr) el.dataset.ctr = String(++n);
    const keys = [];
    if (el.id) keys.push('#' + el.id);
    for (const c of el.classList) keys.push('.' + c);
    for (const a of el.getAttributeNames()) if (a.startsWith('data-') && a !== 'data-ctr') keys.push('[' + a + ']');
    // The visible face: text nodes a person sees, and whether an icon is drawn.
    let text = '';
    const walk = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let t; (t = walk.nextNode());) {
      const p = t.parentElement, ps = p && getComputedStyle(p);
      if (!p || ps.display === 'none' || ps.visibility === 'hidden' || p.closest('[hidden]')) continue;
      const pr = p.getBoundingClientRect(); if (pr.width < 1 || pr.height < 1) continue;
      text += t.nodeValue;
    }
    text = text.replace(/\s+/g, ' ').trim();
    // A WORD LABEL is measured by its first capital (a lowercase start has no
    // cap band to read), and only when the words sit on one line: a menu row's
    // title over its note is a block of text, aligned by the row.
    let cap = null, lines = 0;
    { const w2 = document.createTreeWalker(el, NodeFilter.SHOW_TEXT); const tops = new Set();
      for (let t; (t = w2.nextNode());) {
        const p = t.parentElement; if (!p || p.closest('[hidden]') || getComputedStyle(p).display === 'none') continue;
        const rg = document.createRange(); rg.selectNodeContents(t);
        for (const q of rg.getClientRects()) if (q.width > 1 && q.height > 1) tops.add(Math.round(q.top / 4));
        if (!cap) { const i = t.nodeValue.search(/\S/);
          if (i >= 0 && /[A-Z]/.test(t.nodeValue[i])) { const r1 = document.createRange(); r1.setStart(t, i); r1.setEnd(t, i + 1);
            const q = r1.getBoundingClientRect(); if (q.width > 1) cap = [q.left, q.width]; } } }
      lines = tops.size; }
    // An icon ABOVE the words (a tool tile) is a stack, not a one-line label.
    // The words' boxes are the TEXT's alone. A range over the whole control
    // returns the icon's own box among them, and an icon is never above
    // itself, so no tile read as a stack: each was measured as a one-line
    // label, its name 13px below the middle of a tile it sits low in by design.
    let stack = false;
    { const ic = [...el.querySelectorAll('svg, img')].map(e => e.getBoundingClientRect()).find(b => b.width > 2 && b.height > 2);
      const tb = [], w3 = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
      for (let t; (t = w3.nextNode());) {
        const p = t.parentElement;
        if (!t.nodeValue.trim() || !p || p.closest('[hidden]') || getComputedStyle(p).display === 'none') continue;
        const r3 = document.createRange(); r3.selectNodeContents(t);
        for (const q of r3.getClientRects()) if (q.width > 1 && q.height > 1) tb.push(q); }
      if (ic && tb.length) { const top = Math.min(...tb.map(q => q.top)), bot = Math.max(...tb.map(q => q.bottom));
        stack = ic.bottom <= top + 1 || ic.top >= bot - 1; } }
    const svg = [...el.querySelectorAll('svg, img, canvas')].some(s => { const b = s.getBoundingClientRect(); return b.width > 2 && b.height > 2 && getComputedStyle(s).visibility !== 'hidden'; });
    // A symbol that IS the face (+, −, ✕, →), not one inside a label ("16×",
    // "Loop ×2"): a label is text, set by its row like any word.
    const typed = text.replace(/[\p{S}\p{Pd}\s]/gu, '') ? '' : (text.match(/[\p{S}\p{Pd}]/gu) || []).join('');
    out.push({ id: el.dataset.ctr, keys, text, svg, typed, cap, lines, stack, name: el.getAttribute('aria-label') || text.slice(0, 40),
               rect: [r.left, r.top, r.width, r.height], whole, extra: el.matches(extra), tag: el.tagName.toLowerCase() });
  }
  window.__ctrN = n;
  return out;
}"""


def _diff(a, b):
    d = ImageChops.difference(a, b).convert("L")
    return d.point(lambda v: v if v > 24 else 0)


def _centroid(w):
    W, H = w.size
    cols = list(w.resize((W, 1), Image.BOX).tobytes())
    rows = list(w.resize((1, H), Image.BOX).tobytes())
    sx, sy = sum(cols), sum(rows)
    if not sx or not sy:
        return None
    return sum(i * v for i, v in enumerate(cols)) / sx + 0.5, sum(i * v for i, v in enumerate(rows)) / sy + 0.5


def where(pg):
    """The page a note is about: its address after the server's."""
    return pg.url.removeprefix(BASE)[:30] or "/skribl-pad"


MOVING = []   # controls whose own patch kept changing with nothing hidden


def steady(pg, shot, sel):
    """The control's patch as it is, if it holds still; None if it will not.

    Three photographs make a measurement -- as it is, mark hidden, control
    hidden -- and the ink is what changed between the first two. A neighbour
    that repaints in the meantime (a waveform still drawing, a playhead) was
    counted as ink: the music card's bin read 9px off in one run, from a
    photograph without the bin in it. Its boxes never move, so the stillness
    wait cannot see it; two photographs with nothing hidden can."""
    for _ in range(4):
        a = shot()
        if not _diff(a, shot()).getbbox():
            return a
        pg.wait_for_timeout(250)
    MOVING.append(f"{where(pg)} {sel}")
    return None


def measure(pg, ctr, rect, keep=False):
    """(dx, dy) of the mark's optical centre from the painted shape's centre, in CSS px, or None."""
    pad = 3
    # Where it is NOW: a drawer still settling or a list that scrolled since
    # the scan would put the photograph beside the control.
    sel0 = f'[data-ctr="{ctr}"]'
    fresh = pg.evaluate("(s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect();"
                        " return [r.left, r.top, r.width, r.height]; }", sel0)
    if not fresh or fresh[2] < 4 or fresh[3] < 4:
        return None
    rect = fresh
    x, y, w, h = rect
    clip = {"x": max(0, x - pad), "y": max(0, y - pad), "width": w + 2 * pad, "height": h + 2 * pad}
    sel = f'[data-ctr="{ctr}"]'
    shot = lambda: Image.open(io.BytesIO(pg.screenshot(clip=clip, animations="disabled"))).convert("RGB")
    pg.evaluate("(s) => document.querySelector(s).classList.add('__ctr_meas')", sel)
    full = steady(pg, shot, sel)
    if full is None:
        pg.evaluate("(s) => document.querySelector(s).classList.remove('__ctr_meas')", sel)
        return None
    pg.evaluate("(s) => document.querySelector(s).classList.add('__ctr_ink')", sel)
    plate = shot()
    pg.evaluate("(s) => document.querySelector(s).classList.add('__ctr_gone')", sel)
    behind = shot()
    pg.evaluate("(s) => { const e = document.querySelector(s); e.classList.remove('__ctr_ink'); e.classList.remove('__ctr_gone'); e.classList.remove('__ctr_meas'); }", sel)
    ink, shape = _diff(full, plate), _diff(plate, behind)
    ib = ink.getbbox()
    if not ib:
        return None
    c = _centroid(ink)
    ox, oy = ((ib[0] + ib[2]) / 2 + c[0]) / 2, ((ib[1] + ib[3]) / 2 + c[1]) / 2
    sb = shape.getbbox()
    S = full.size[0] / clip["width"]
    if sb and (sb[2] - sb[0]) > 4 * S and (sb[3] - sb[1]) > 4 * S:
        sx, sy, painted = (sb[0] + sb[2]) / 2, (sb[1] + sb[3]) / 2, True
    else:
        sx, sy, painted = (x - clip["x"] + w / 2) * S, (y - clip["y"] + h / 2) * S, False
    dx, dy = (ox - sx) / S, (oy - sy) / S
    crop = None
    if keep:
        im = full.copy(); dr = ImageDraw.Draw(im)
        for (px, py, col) in ((sx, sy, (20, 200, 90)), (ox, oy, (230, 40, 200))):
            dr.line([(px, 0), (px, im.size[1])], fill=col, width=1)
            dr.line([(0, py), (im.size[0], py)], fill=col, width=1)
        crop = im
    return round(dx, 2), round(dy, 2), painted, crop


def measure_words(pg, ctr, cap, keep=False):
    """dy of a word label's first capital from the painted shape's middle, in CSS px, or None.
    The capital's own ink -- top of the letter to the baseline -- is what the
    eye centres in a pill; a label's whole ink box would let a descender (the y
    of "your") pull the reading down."""
    pad = 3
    sel = f'[data-ctr="{ctr}"]'
    fresh = pg.evaluate("(s) => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect();"
                        " return [r.left, r.top, r.width, r.height]; }", sel)
    if not fresh or fresh[2] < 4 or fresh[3] < 4:
        return None
    x, y, w, h = fresh
    # The capital where it is NOW, in the face this pass forced.
    cap = pg.evaluate("""(s) => { const e = document.querySelector(s), w = document.createTreeWalker(e, NodeFilter.SHOW_TEXT);
        for (let t; (t = w.nextNode());) { const i = t.nodeValue.search(/\\S/); if (i < 0) continue;
          const r = document.createRange(); r.setStart(t, i); r.setEnd(t, i + 1); const q = r.getBoundingClientRect();
          if (q.width > 1) return [q.left, q.width]; } return null; }""", sel) or cap
    clip = {"x": max(0, x - pad), "y": max(0, y - pad), "width": w + 2 * pad, "height": h + 2 * pad}
    shot = lambda: Image.open(io.BytesIO(pg.screenshot(clip=clip, animations="disabled"))).convert("RGB")
    pg.evaluate("(s) => document.querySelector(s).classList.add('__ctr_meas')", sel)
    full = steady(pg, shot, sel)
    if full is None:
        pg.evaluate("(s) => document.querySelector(s).classList.remove('__ctr_meas')", sel)
        return None
    pg.evaluate("(s) => document.querySelector(s).classList.add('__ctr_ink')", sel)
    plate = shot()
    pg.evaluate("(s) => document.querySelector(s).classList.add('__ctr_gone')", sel)
    behind = shot()
    pg.evaluate("(s) => { const e = document.querySelector(s); e.classList.remove('__ctr_ink'); e.classList.remove('__ctr_gone'); e.classList.remove('__ctr_meas'); }", sel)
    ink, shape = _diff(full, plate), _diff(plate, behind)
    S = full.size[0] / clip["width"]
    x0 = int((cap[0] - clip["x"]) * S); x1 = int((cap[0] + cap[1] - clip["x"]) * S)
    letter = ink.crop((max(0, x0), 0, min(ink.size[0], x1), ink.size[1]))
    lb = letter.getbbox()
    if not lb:
        return None
    sb = shape.getbbox()
    if sb and (sb[2] - sb[0]) > 4 * S and (sb[3] - sb[1]) > 4 * S:
        sy, painted = (sb[1] + sb[3]) / 2, True
    else:
        sy, painted = (y - clip["y"] + h / 2) * S, False
    dy = ((lb[1] + lb[3]) / 2 - sy) / S
    crop = None
    if keep:
        im = full.copy(); dr = ImageDraw.Draw(im)
        dr.line([(0, sy), (im.size[0], sy)], fill=(20, 200, 90), width=1)
        dr.line([(0, (lb[1] + lb[3]) / 2), (im.size[0], (lb[1] + lb[3]) / 2)], fill=(230, 40, 200), width=1)
        crop = im
    return 0.0, round(dy, 2), painted, crop


# ------------------------------------------------------------------ states
def wav_bytes(seconds, rate=22050):
    n = int(seconds * rate)
    body = b"".join(struct.pack("<h", int(9000 * math.sin(2 * math.pi * 440 * i / rate))) for i in range(n))
    return (b"RIFF" + struct.pack("<I", 36 + len(body)) + b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, rate, rate * 2, 2, 16)
            + b"data" + struct.pack("<I", len(body)) + body)


def png_bytes(w=120, h=90):
    im = Image.new("RGB", (w, h), (120, 160, 220)); b = io.BytesIO(); im.save(b, "PNG"); return b.getvalue()


AUD, PNG = wav_bytes(2.5), png_bytes()


def js(pg, code, arg=None):
    try:
        return pg.evaluate(code, arg) if arg is not None else pg.evaluate(code)
    except Exception as e:
        return f"ERR {e}"[:120]


MISSES = []

# A NAME THAT CARRIES A TIME is a different string on every run: a draft's
# delete button says "Delete Skribl · Oct 12 1:47 AM". Keyed as it read, each
# run listed every such button as one finding fixed and another new.
WHEN = re.compile(r"\b(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec) \d{1,2}(?:, \d{4})? \d{1,2}:\d{2}(?:\s?[AP]M)?")


def stable(name):
    return WHEN.sub("<when>", name) if name else name


# STILL BEFORE IT IS PHOTOGRAPHED. A sheet that slides in, a card that grows as
# its track decodes, a drawer that glides the page: read mid-way, a control is
# photographed where it was going. A fixed wait after each step was usually
# long enough, and the runs that disagreed with each other were the ones where
# it was not (the Gallery report's Cancel read 0.2px off in one run and 4.8px
# in the next). So each state waits until every control's box and the scroll have
# held for three frames and no finite animation is running, up to two seconds.
STILL = """(limit) => new Promise(done => {
  const sig = () => { let s = scrollX + ',' + scrollY;
    for (const el of document.querySelectorAll('button, [role=button]')) { const r = el.getBoundingClientRect();
      if (r.width && r.height) s += '|' + r.left.toFixed(1) + ',' + r.top.toFixed(1) + ',' + r.width.toFixed(1) + ',' + r.height.toFixed(1); }
    return s; };
  const moving = () => document.getAnimations().some(a => a.playState === 'running'
    && a.effect && a.effect.getComputedTiming().endTime !== Infinity);
  let last = sig(), still = 0; const t0 = performance.now();
  (function tick() { const now = sig(); still = (now === last && !moving()) ? still + 1 : 0; last = now;
    if (still >= 3 || performance.now() - t0 > limit) done(still >= 3); else requestAnimationFrame(tick); })(); })"""


def media(pg, name):
    """Photo's or Music's drawer opened the way this window has it (browsing.way_in), or, with None, put away."""
    try:
        browsing.pad_drawer(pg, name) if name else browsing.pad_drawer_close(pg)
    except Exception:
        pass


def click(pg, sel, wait=350):
    try:
        el = pg.locator(sel).first
        if el.count() and el.is_visible():
            el.click(timeout=3000)
            # The page settled, not a guessed 350ms; every state is still
            # held still for three frames before it is photographed (STILL).
            waits.settle(pg, wait)
            return True
    except Exception as e:
        MISSES.append(f"{where(pg)} {sel}: {str(e).replace(chr(10), ' | ')[-260:]}")
        return False
    MISSES.append(f"{where(pg)} {sel}: not visible")
    return False


def hover(pg, sel, wait=300):
    try:
        el = pg.locator(sel + ":visible").first
        if el.count():
            el.hover(timeout=3000); waits.settle(pg, wait)
    except Exception:
        pass


FOCUS_TOP = """() => { const open = [...document.querySelectorAll('[aria-modal="true"]')].filter(d => {
    if (d.hidden || d.closest('[hidden]')) return false; const cs = getComputedStyle(d), r = d.getBoundingClientRect();
    return cs.display !== 'none' && cs.visibility !== 'hidden' && r.width > 0 && r.height > 0; });
  const top = open[open.length - 1]; if (top && !top.contains(document.activeElement)) top.focus(); return open.length; }"""


def esc(pg, wait=350):
    # Escape goes to the focused dialog, as a person's keyboard would. A
    # measurement can leave focus on the page behind it, so put it back in
    # the topmost open dialog first.
    js(pg, FOCUS_TOP)
    pg.keyboard.press("Escape"); waits.settle(pg, wait)


def draw(pg, sel="#canvas", n=40):
    box = pg.locator(sel).bounding_box()
    if not box:
        return
    cx, cy = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
    pg.mouse.move(cx - 80, cy); pg.mouse.down()
    for i in range(n):
        pg.mouse.move(cx - 80 + i * 4, cy + math.sin(i / 6) * 40)
    pg.mouse.up(); waits.settle(pg, 250)


def post_fixture():
    pts = [{"x": 100 + i * 8, "y": 200 + math.sin(i / 5) * 60, "color": "#7c5cff", "size": 8, "t": i * 30, "start": i == 0} for i in range(40)]
    p = {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "pauseMode": "tight", "fps": None,
         "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "title": "Centring", "visibility": "public",
         "caption": "A caption, for the gallery's caption button.",
         "frames": [{"strokes": pts, "strokeGroups": [40], "background": {"color": "#f6f2ea"},
                     "music": {"data": "data:audio/wav;base64," + __import__("base64").b64encode(AUD).decode(),
                               "name": "t.wav", "trimStart": 0, "trimEnd": 2.5}}]}
    r = urllib.request.urlopen(urllib.request.Request(BASE + "/api/skribls", data=json.dumps(p).encode(),
                                                      headers={"Content-Type": "application/json"}), timeout=20)
    return json.loads(r.read())


IPHONE_UA = ("Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 "
             "(KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1")
SEED_POSTED = """(p) => { try { localStorage.setItem('skribl_posted_v1', JSON.stringify([
  { id: p.id, url: p.url, title: 'Centring', kind: 'pad', pages: 1, visibility: 'public', tok: p.tok, local: false, has_audio: true, at: Date.now() },
  { id: 'localonly1', url: null, title: 'On this device', kind: 'pad', pages: 1, visibility: null, tok: null, local: true, has_audio: false, at: Date.now() - 5000 } ]));
  localStorage.setItem('skribl_recent_colors', '["#123456", "#ff6f91"]'); } catch (e) {} }"""
SHARE_STUB = "() => { navigator.share = () => Promise.resolve(); navigator.canShare = () => true; }"
SEED_DRAFT = """async () => { if (!window.SkriblDraftStore) return 'no store';
  await SkriblDraftStore.put('saved:d1', { id: 'd1', kind: 'pad', title: 'A draft', payload: { version: 2, schemaVersion: 2, frames: [] }, thumbnail: null, savedAt: new Date().toISOString() }); return 'ok'; }"""


def editor_common(pg, menu, export_item, canvas):
    """What both editors share: the draw drawer and its parts, the menu, its
    sheets, Media, How it works."""
    click(pg, "#penToolBtn"); yield "draw drawer"
    click(pg, ".dp-tile[data-dp=brush]"); yield "draw drawer, Brush"
    click(pg, ".dp-tile[data-dp=feel]"); yield "draw drawer, Feel"
    click(pg, "#paintTargetSeg [data-target=background]"); yield "draw drawer, background"
    click(pg, "#paintTargetSeg [data-target=ink], #paintTargetSeg [data-target=pen], #paintTargetSeg button")
    click(pg, "#eyedropperBtn"); yield "eyedropper"; esc(pg)
    click(pg, "#penToolBtn")
    click(pg, menu); yield "menu"
    # Its two pages (after v323): New Skribl and Settings.
    click(pg, "#menuNewTile", 500); yield "menu, new skribl"; esc(pg)
    click(pg, "#menuSettingsItem", 500); yield "menu, settings"; esc(pg); esc(pg)
    waits.tune(pg); click(pg, "#gridBtn"); yield "settings, grid"; click(pg, "#gridBtn"); waits.tune(pg)
    js(pg, "() => { if (window.SkriblRecoveryKey) SkriblRecoveryKey.present({ key: 'skrb_centring_key' }); }"); pg.wait_for_timeout(400)
    yield "recovery key"
    js(pg, "() => window.SkriblRecoveryKey && SkriblRecoveryKey.close()")
    js(pg, "() => showToast('Cleared', null, { label: 'Undo', onClick() {} })"); pg.wait_for_timeout(200); yield "toast with undo"
    draw(pg, canvas)   # the notice speaks only when this tab has work to lose
    # ANOTHER TAB'S DRAWING IS WAITING (lib/othertab.js, T1): the bar the
    # editor offers when the slot has a copy no open tab answers for. One is
    # put beside the slot and the editor's own slot asked to offer it, after
    # its roll call, as a visit would.
    js(pg, """() => { localStorage.setItem(AUTOSAVE_KEY + ':waiting:centring',
                JSON.stringify({ w: 'centring', at: Date.now() - 60000, data: '{}' }));
              const slot = typeof padSlot !== 'undefined' ? padSlot : typeof flipSlot !== 'undefined' ? flipSlot : null;
              if (slot) slot.offer({}); }""")
    pg.wait_for_timeout(600); yield "another tab's drawing waiting"
    click(pg, ".othertab-x")
    media(pg, "photo"); yield "media card, no photo"; media(pg, None)
    js(pg, "() => { if (typeof pendingPhotoMeta !== 'undefined') { pendingPhotoMeta = { name: 'p.jpg' }; } if (typeof pendingMusicMeta !== 'undefined') { pendingMusicMeta = { name: 'song.mp3', trimStart: 0, trimEnd: 4 }; } if (typeof refreshPendingCards === 'function') refreshPendingCards(); }")
    js(pg, "() => typeof showAutosaveStatus === 'function' && showAutosaveStatus('saved-no-media')"); pg.wait_for_timeout(300)
    yield "media missing"
    media(pg, "photo"); yield "media card, photo to re-add"
    media(pg, "music"); yield "media card, song to re-add"
    js(pg, "() => { pendingPhotoMeta = null; pendingMusicMeta = null; if (typeof refreshPendingCards === 'function') refreshPendingCards(); }")
    yield "media card, no song"
    try:
        pg.set_input_files("#musicInput", {"name": "t.wav", "mimeType": "audio/wav", "buffer": AUD})
        pg.wait_for_function("() => document.getElementById('musicUploadBtn').classList.contains('loaded')", timeout=15000)
        # ...and DECODED: the card's controls and its waveform change as the
        # decode lands, which is after "loaded". Two runs of the same tree
        # disagreed only here, until this waited for it.
        pg.wait_for_function("() => !window._skriblDecodePending && typeof currentAudioBuffer !== 'undefined'"
                             " && !!currentAudioBuffer", timeout=15000)
        pg.wait_for_timeout(300)
    except Exception:
        pass
    yield "media card, song"
    for door in ("length", "beat", "restart", "exact"):
        click(pg, f'#musicDoors .dp-tile[data-dp="{door}"]'); yield f"media card, song ({door} door open)"
    media(pg, "photo")
    try:
        pg.set_input_files("#photoInput, #imageInput", {"name": "p.png", "mimeType": "image/png", "buffer": PNG}); pg.wait_for_timeout(1200)
    except Exception:
        pass
    yield "media card, photo"
    media(pg, None); esc(pg)
    click(pg, menu); click(pg, "#saveCloudDraftItem", 900); esc(pg)
    click(pg, menu); click(pg, "#openCloudDraftItem, #miOpenDraft", 900); yield "drafts sheet"
    click(pg, ".sdrafts-row .draft-more", 300); yield "drafts sheet, a row's menu"
    click(pg, ".sdrafts-row.more-open .draft-del", 400); yield "drafts sheet, delete asked"; esc(pg)
    click(pg, menu); click(pg, "#reportItem, #miReport", 700); yield "report"; esc(pg)
    click(pg, menu); click(pg, "#openCloudDraftItem", 900); click(pg, "#nameItem", 500); yield "name"; esc(pg)
    click(pg, menu); click(pg, "#helpItem, #miInfo", 900); yield "how it works"
    click(pg, "#askOften [data-answer]", 700); yield "how it works, an answer"
    click(pg, "#askBack", 500); click(pg, "#askBrowse", 700); yield "how it works, everything"
    if FULL_SWEEP:
        # A demo replaying: every photograph of it repaints, so each control
        # is shot again and again (steady). Ten seconds a screen; the sweep's.
        click(pg, "#askLookBack", 700)
        click(pg, "#helpWatch .learn-card .learn-stage", 900); yield "example viewer"
    esc(pg); esc(pg); esc(pg)


def pad_states(pg):
    yield "rest"
    waits.tune(pg); yield "canvas settings"; waits.tune(pg)
    yield from editor_common(pg, "#menuBtn", "#exportItem", "#canvas")
    click(pg, "#shapeToolBtn"); yield "shape card"; esc(pg); click(pg, "#penToolBtn")
    click(pg, "#magnifyBtn"); yield "zoom"; esc(pg)
    draw(pg); click(pg, "#recordBtn", 400); yield "take saved"
    js(pg, "() => setPauseMode('keep')")
    click(pg, "#playBtn", 500); yield "replay"
    click(pg, "#padLine .rl-speed"); yield "replay speeds"
    # FULL SCREEN WHILE IT PLAYS (lib/watchfull.js): the take from the top,
    # paused at once -- it is a second long -- so its controls stay up while
    # they are photographed; out by its x.
    js(pg, "() => { if (playing) stopPlayback(); }")
    click(pg, "#playBtn", 300)
    js(pg, "() => playing && !playPaused && pausePlayback()")
    if click(pg, "#padLine .full-btn", 600):
        yield "replay, full screen"
        click(pg, ".watch-exit", 600)
    click(pg, "#playBtn")
    click(pg, "#menuBtn"); click(pg, "#exportItem", 700); yield "export"
    click(pg, "#exportGif", 150); yield "export, rendering"; waits.settle(pg, 2500); esc(pg)
    js(pg, SHARE_STUB)
    click(pg, "#postBtn", 700); yield "post sheet, ready"
    click(pg, "#postSubmitBtn", 2500); yield "post sheet, posted"
    esc(pg)


def flip_states(pg):
    yield "rest"
    waits.tune(pg); yield "playback settings"; waits.tune(pg)
    yield from editor_common(pg, "#moreBtn", "#miExport", "#pad")
    draw(pg, "#pad"); click(pg, "#addcopy"); draw(pg, "#pad"); click(pg, "#addcopy"); yield "pages"
    click(pg, "#pbLoop"); js(pg, "() => typeof loopCycle === 'function' && !document.querySelector('.loopchip') && loopCycle()"); yield "a loop"
    click(pg, "#pbUnder"); yield "a page underneath"
    click(pg, "#pbCopy"); yield "a page copied"
    click(pg, "#strip .frame.on .pageops", 500); yield "page menu"; esc(pg)
    click(pg, "#toolMoreBtn"); yield "more tools"
    click(pg, "#toolTray .tool-tray-btn"); yield "more tools, a tool"; esc(pg)
    js(pg, "() => setTool('artmove')"); pg.wait_for_timeout(300); yield "move artwork"
    js(pg, "() => setTool('select')")
    js(pg, "() => { selSpans = [[0, frames[idx].strokes.length]]; syncSelBar(); }"); pg.wait_for_timeout(300); yield "selection"
    click(pg, "#sbStamp", 400)
    js(pg, "() => { selClipboard = frames[idx].strokes.slice(0, 2); selSpans = [[0, frames[idx].strokes.length]]; syncSelBar(); }"); yield "selection, clipboard"
    js(pg, "() => setTool('stamp')"); pg.wait_for_timeout(300); yield "stamps"
    js(pg, "() => setTool('pen')")
    click(pg, "#play", 700); yield "playing"
    # Full screen while it plays (lib/watchfull.js): paused from the band so its
    # controls stay up while they are photographed; out by its x.
    if click(pg, "#flipSpeeds .full-btn", 600):
        click(pg, ".watch-play", 300); yield "playing, full screen"
        click(pg, ".watch-exit", 600)
    click(pg, "#play")
    click(pg, "#moreBtn"); click(pg, "#miExport", 700); yield "export"
    esc(pg)   # a format chosen closes the sheet, then the progress shows
    js(pg, "() => exportShow('Exporting…')"); pg.wait_for_timeout(200); yield "export, progress"
    js(pg, "() => exportHide()"); esc(pg)
    js(pg, SHARE_STUB)
    click(pg, "#postBtn", 700); yield "post sheet, ready"; esc(pg)


def flip_stamps_empty(pg):
    js(pg, "() => setTool('stamp')"); pg.wait_for_timeout(400); yield "stamps, none saved"


def compose_states(pg, menu, other):
    yield "compose"
    draw(pg, "#canvas" if menu == "#menuBtn" else "#pad")
    click(pg, menu); click(pg, other, 600); yield "leave sheet"


def iphone_states(pg, menu):
    pg.wait_for_timeout(1400); yield "home screen card"
    click(pg, "#homeScreenBannerClose")
    click(pg, menu); yield "menu"
    click(pg, "#homeScreenItem", 600); yield "home screen steps"; esc(pg)


def standalone_states(pg, menu):
    click(pg, menu); yield "menu"


def error_states(pg):
    yield "error"


def player_states(pg):
    yield "rest"
    click(pg, "#playerPlayBtn", 600); yield "playing"
    click(pg, "#playerLine .rl-speed"); yield "speeds"; click(pg, "#playerLine .rl-speed")
    click(pg, "#playerMoreBtn"); yield "more"; esc(pg)
    click(pg, "#playerFullBtn", 800); yield "full screen"; esc(pg, 600)


# A FULL SCREEN'S CONTROLS STEP BACK while a drawing plays (lib/chromefade.js),
# and photographing them in three faces takes longer than the quiet spell. So the
# bar went to sleep part-way through: on the short screens the Library's Speed
# was photographed in one face of three or not at all, and a list rewritten from
# that run dropped findings it had simply not seen. In a full-screen state the
# pointer moves over the drawing before the census and before each photograph,
# as a hand near the bar does, and the photograph waits until the bar is all the
# way back. BAR is every part chromefade puts to sleep (styles.css and the
# sheets made from it, fullbar.css for the name in the corner).
BAR = ".full-exit, .player-bar, .fb-who"
AWAKE = ("() => !document.querySelector('.chrome-asleep') && [...document.querySelectorAll("
         + json.dumps(BAR) + ")].every(e => getComputedStyle(e).opacity === '1')")


def wake(pg):
    vp = pg.viewport_size or {"width": 800, "height": 600}
    pg.mouse.move(vp["width"] / 2, vp["height"] / 2)
    pg.mouse.move(vp["width"] / 2 + 12, vp["height"] / 2 + 12)
    try:
        pg.wait_for_function(AWAKE, timeout=3000)
    except Exception:
        pass   # judged after the photograph, where it matters (EVERY PHOTOGRAPH, below)


def leave_full(pg, exit_sel):
    """Out of a full screen the way a person gets out of one while it plays.
    Its controls step back after a quiet spell, so the x was asleep and a tap
    went to the drawing under it: the walk stayed in full screen, every state
    after it photographed the same bar, and the Library's later controls went
    unmeasured on four screens of six with nothing said. So the pointer moves
    first (wake, above), and a walk that is still in full screen afterwards
    stops with that reason (EVERY WALK, below)."""
    wake(pg)
    click(pg, exit_sel)
    esc(pg, 500)
    if js(pg, "() => !!document.fullscreenElement || !!document.querySelector('.is-immersive, .is-immersive-page')") is True:
        raise RuntimeError(f"still in full screen after {exit_sel}")


def library_states(pg):
    yield "rest"
    click(pg, "#btnFull", 800); yield "full screen"; leave_full(pg, ".stageCanvasWrap > .player-btn.full-exit")
    pg.fill("#postedSearch", "Cen") if pg.locator("#postedSearch").count() else None
    pg.wait_for_timeout(300); yield "search"
    click(pg, "#searchClear")
    click(pg, ".posted-del"); click(pg, ".posted-del", 500); yield "undo bar"
    click(pg, "#postedUndoBtn")
    click(pg, "#postedRecover", 500); yield "recovery"; click(pg, "#recoverCancel")
    click(pg, "#postedClear", 500); yield "clear, keys"; click(pg, "#clearKeysCancel")
    click(pg, "#pageMenuBtn"); yield "page menu"; esc(pg)
    js(pg, SEED_DRAFT); click(pg, "#tabDrafts", 900); yield "drafts"


def gallery_states(pg):
    pg.wait_for_timeout(800); yield "rest"
    hover(pg, ".tileStage")
    yield "a tile"
    click(pg, ".tileMore"); yield "tile menu"
    click(pg, ".cmItem.cmReport", 600); yield "report"; esc(pg)
    click(pg, ".skfull-full", 900); yield "a tile, full screen"; leave_full(pg, ".tileStage > .player-btn.full-exit")
    click(pg, "#pageMenuBtn"); yield "page menu"; esc(pg)


def feed_states(pg):
    yield "rest"
    # A post's sound is known once its drawing loads, which a play asks for:
    # play the posts in turn until one turns out to carry music (the fixture).
    for k in range(8):
        found = js(pg, """(k) => { const all = [...document.querySelectorAll('#feedList .skribl-inline')];
            const e = all[k]; if (!e) return 'none'; e.scrollIntoView({ block: 'center' }); return 'ok'; }""", k)
        if found != "ok":
            break
        pg.wait_for_timeout(300)
        click(pg, f"#feedList .skribl-inline >> nth={k}", 1200)
        if js(pg, "(k) => !document.querySelectorAll('#feedList .skribl-inline')[k].classList.contains('is-silent')", k) is True:
            hover(pg, f"#feedList .skribl-inline >> nth={k}")
            break
    yield "a post"
    if click(pg, "#padBtn", 2500):
        # The way a person attaches one (verify_compose): draw in the Pad
        # overlay, record, Post, and the host's composer holds the drawing.
        try:
            fr = pg.frame_locator("#padFrame")
            fr.locator("#canvas").wait_for(timeout=8000)
            box = fr.locator("#canvas").bounding_box()
            pg.mouse.move(box["x"] + 60, box["y"] + 120); pg.mouse.down()
            for i in range(40):
                pg.mouse.move(box["x"] + 60 + i * 5, box["y"] + 120 + math.sin(i / 6) * 30)
            pg.mouse.up(); pg.wait_for_timeout(400)
            fr.locator("#recordBtn").click(timeout=3000); pg.wait_for_timeout(400)
            fr.locator("#postBtn").click(timeout=3000); pg.wait_for_timeout(1000)
            fr.locator("#postSubmitBtn").click(timeout=3000); pg.wait_for_timeout(3500)
        except Exception as e:
            MISSES.append(f"feed attach: {str(e)[:120]}")
    yield "attached"


def simple_states(pg):
    yield "rest"


def scenarios(fx):
    """(path, states, extra context options, init scripts, routes, combos)."""
    idp = fx["url"].rsplit("/", 1)[-1]
    seed = "(" + SEED_POSTED + ")(" + json.dumps({"id": idp, "url": fx["url"], "tok": fx.get("deleteToken")}) + ");"
    return [
        ("/skribl-pad", pad_states, {}, [seed], {}, None),
        ("/flip", flip_states, {}, [seed], {}, None),
        ("/flip", flip_stamps_empty, {}, [], {}, None),
        ("/skribl-pad?compose=1", lambda pg: compose_states(pg, "#menuBtn", "#flipBtn"), {}, [], {}, None),
        ("/flip?compose=1", lambda pg: compose_states(pg, "#moreBtn", "#padBtn"), {}, [], {}, None),
        ("/skribl-pad", lambda pg: iphone_states(pg, "#menuBtn"), {"user_agent": IPHONE_UA}, [], {}, {"phone", "short"}),
        ("/skribl-pad", lambda pg: standalone_states(pg, "#menuBtn"), {}, ["Object.defineProperty(navigator, 'standalone', { get: () => true });"], {}, None),
        ("/library", library_states, {}, [seed, "(" + SHARE_STUB + ")();"], {}, None),
        ("/gallery", gallery_states, {}, [], {}, None),
        ("/gallery", error_states, {}, [], {"**/api/skribls?*": 500}, None),
        ("/feed", feed_states, {}, [], {}, None),
        ("/feed", error_states, {}, [], {"**/api/skribls?limit=*": 500}, None),
        (fx["url"], player_states, {}, [], {}, None),
        (fx["url"], error_states, {}, [], {"**/api/skribls/" + idp: 500}, None),
        ("/skribl-pad", lambda pg: (yield from help_error(pg, "#menuBtn", "#helpItem")), {}, [], {"**/help/demos/**": 500}, None),
        ("/gallery", signed_states, {}, [], {"**/api/skribls?limit=24&sort=*": with_cursor()}, None),
        ("/library", signed_states, {}, [SIGNED_IN], {"**/api/skribls?limit=24&user_id=*": 500}, None),
        ("/library", signed_states, {}, [SIGNED_IN], {"**/api/skribls?limit=24&user_id=*": with_cursor("/api/skribls?limit=24")}, None),
        ("/skribl-pad", drafts_blocked, {}, [IDB_BLOCKED], {}, None),
    ]


# SIGNED IN, for the Library's account listing: the page reads who is signed in
# from data-skribl-me as library.js starts, so the attribute is set as <body>
# arrives. The listing it then asks for is answered by the routes below.
SIGNED_IN = """new MutationObserver((m, o) => { if (document.body) { document.body.setAttribute('data-skribl-me', 'centring'); o.disconnect(); } })
  .observe(document, { childList: true, subtree: true });"""
# Browser storage refused (a private window, blocked site data): the drafts
# sheet cannot read its list and offers Try again.
# (The store falls back past a refused indexedDB.open on its own, so the
# refusal is made where the sheet meets it: the store's read rejects.)
IDB_BLOCKED = ("addEventListener('DOMContentLoaded', () => { if (window.SkriblDraftStore) "
               "SkriblDraftStore.get = () => Promise.reject(new Error('This browser is not keeping data right now.')); });")


def with_cursor(url=None):
    """A route answer: the real listing (or the public one at `url`), with a
    next page promised, so the page shows its Load more."""
    def answer(route):
        resp = route.fetch(url=(BASE + url) if url else None)
        body = resp.json(); body["next_cursor"] = "centring"
        route.fulfill(response=resp, json=body)
    return answer


def signed_states(pg):
    pg.wait_for_timeout(900); yield "top"
    js(pg, "() => window.scrollTo(0, document.documentElement.scrollHeight)"); pg.wait_for_timeout(500); yield "end of the list"


def drafts_blocked(pg):
    click(pg, "#menuBtn"); click(pg, "#openCloudDraftItem", 900); yield "drafts, storage refused"


def help_error(pg, menu, item):
    click(pg, menu); click(pg, item, 2400); yield "examples failed"


# ------------------------------------------------------------------ run
inventory = centring_inventory.entries()
reached, typed_bad, rows, errs = set(), {}, [], []
restless = []   # states whose controls never held still for three frames in two seconds
asleep = []     # photographs in a full screen whose bar had stepped back by the end of them


def fan_out():
    """Hand the screens and pages to JOBS child processes; merge what they measured."""
    import subprocess
    import tempfile
    names = [f"{s}-{t}" for s, _vp, _m in COMBOS for t in THEMES if not ONLY or f"{s}-{t}" in ONLY]
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="centring-parts-"))
    # ONE SAMPLE POST FOR ALL OF THEM. Each child posting its own put three in
    # the Gallery and the Library, so the ends of those lists showed other
    # controls than a serial run's single post does.
    fx = post_fixture()
    shared = json.dumps(fx)
    scen = sorted(ONLY_SCEN or {str(i) for i in range(len(scenarios(fx)))}, key=int)
    if len(names) >= JOBS:
        # More screens than processes (the full sweep): whole screens each.
        shares = [(g, scen) for g in (names[k::JOBS] for k in range(JOBS)) if g]
    else:
        # Fewer (the everyday run): each screen's pages split between its
        # processes, the heaviest first, each onto the lightest share so far.
        shares = []
        for n in names:
            loads = [[0, []] for _ in range(max(1, JOBS // len(names)))]
            for s in sorted(scen, key=lambda s: -SCEN_WEIGHT.get(int(s), 10)):
                low = min(loads, key=lambda l: l[0])
                low[0] += SCEN_WEIGHT.get(int(s), 10)
                low[1].append(s)
            shares += [([n], sorted(l[1], key=int)) for l in loads if l[1]]
    procs = []
    for k, (g, sc) in enumerate(shares):
        env = dict(os.environ, CENTRING_COMBOS=",".join(g), CENTRING_SCENARIOS=",".join(sc),
                   CENTRING_FACES=",".join(FACES), CENTRING_PART=str(tmp / f"part{k}.json"), CENTRING_FIXTURE=shared,
                   CENTRING_CROP_PREFIX=f"p{k}-")
        log = open(tmp / f"part{k}.log", "w")
        procs.append((k, g, subprocess.Popen([sys.executable, __file__], env=env, stdout=log,
                                             stderr=subprocess.STDOUT), log, time.monotonic()))
    print(f"{len(procs)} processes side by side: "
          + "; ".join(",".join(g) + ("" if len(sc) == len(scenarios(fx)) else " pages " + ",".join(sc))
                      for g, sc in shares))
    failed = []
    for k, g, proc, log, t0 in procs:
        proc.wait()
        log.close()
        part = tmp / f"part{k}.json"
        print(f"  {','.join(g)}: exit {proc.returncode} after {(time.monotonic() - t0) / 60:.1f} min")
        if proc.returncode != 0 or not part.exists():
            failed.append(f"{','.join(g)} (exit {proc.returncode}): "
                          + " | ".join((tmp / f"part{k}.log").read_text(errors="replace").strip().splitlines()[-3:]))
            continue
        got = json.loads(part.read_text())
        rows.extend(got["rows"])
        reached.update(got["reached"])
        for pg_, n, v in got["typed"]:
            typed_bad.setdefault((pg_, n), v)
        errs.extend(got["errs"])
        MISSES.extend(got["misses"])
        restless.extend(got.get("restless", []))
        MOVING.extend(got.get("moving", []))
        asleep.extend(got.get("asleep", []))
    rows.sort(key=lambda r: names.index(r["combo"]))      # the serial run's order
    check(f"all {len(procs)} side-by-side processes finished and reported", not failed, "; ".join(failed)[:600])


FANNED = JOBS > 1 and not PART
if FANNED:
    fan_out()

with sync_playwright() as p:
    b = None if FANNED else p.chromium.launch()
    fx = None if FANNED else (json.loads(os.environ["CENTRING_FIXTURE"]) if os.environ.get("CENTRING_FIXTURE")
                              else post_fixture())
    for size, vp, mobile in ([] if FANNED else COMBOS):
        for theme in THEMES:
            combo = f"{size}-{theme}"
            if ONLY and combo not in ONLY:
                continue
            print(f"\n{combo}")
            for si, (path, states, extra, inits, routes, only_sizes) in enumerate(scenarios(fx)):
                if ONLY_SCEN and str(si) not in ONLY_SCEN:
                    continue
                if only_sizes and size not in only_sizes:
                    continue
                ctx = b.new_context(viewport=vp, device_scale_factor=DPR, color_scheme=theme,
                                    is_mobile=mobile, has_touch=mobile, **extra)
                waits.instrument(ctx)          # so the helpers' waits can settle
                for code in inits:
                    ctx.add_init_script(code)
                for pat, status in routes.items():
                    if callable(status):
                        ctx.route(pat, lambda r, *_a, f=status: f(r))
                    else:
                        ctx.route(pat, lambda r, *_a, st=status: r.fulfill(status=st, body="{}", content_type="application/json"))
                pg = ctx.new_page()
                pg.on("pageerror", lambda e: errs.append(str(e)[:120]))
                try:
                    browsing.goto(pg, BASE, path, require_boot=False)
                except Exception as e:
                    errs.append(f"{path}: {e}"[:120]); ctx.close(); continue
                waits.settle(pg, 700)
                js(pg, "() => { window.SkriblHints && SkriblHints.hide && SkriblHints.hide(); }")
                pg.add_style_tag(content=HIDE_CSS)
                seen = set()
                def guarded(gen, path=path):
                    try:
                        yield from gen
                    except Exception as e:
                        errs.append(f"driver {path}: {e}"[:160])
                t_state = time.monotonic()
                for state in guarded(states(pg)):
                    # Where the time goes, for whoever tunes this next: the
                    # driver reaching this state plus the last one's photos.
                    if time.monotonic() - t_state > 3:
                        print(f"  slow: {path} '{state}' {time.monotonic() - t_state:.1f}s", flush=True)
                    t_state = time.monotonic()
                    # A drawer glides the page as it opens; a photograph taken
                    # mid-glide is of where the control was (STILL, above).
                    try:
                        if not pg.evaluate(STILL, 2000):
                            restless.append(f"{combo} {path} {state}")
                    except Exception:
                        pass
                    full = "full screen" in state
                    if full:
                        wake(pg)
                    for c in pg.evaluate(SCAN, EXTRA):
                        reached.update(c["keys"])
                        if c["typed"]:
                            typed_bad.setdefault((path if not path.startswith("/s/") else "/s/<id>", stable(c["name"])), c["typed"])
                        # An icon alone, a label of three characters or fewer, or a
                        # badge or chip. A menu row with an icon AND words is a
                        # line of text, aligned by the row, and not in scope.
                        # A drawn mark AND words (the Pen pill: nib, then "Pen") is
                        # a row of two things, not one face to centre.
                        # And a control the size of a mark, not a surface: a whole
                        # drawing that plays when pressed (a Gallery tile, an
                        # example card) has no single face to centre.
                        in_scope = c["whole"] and max(c["rect"][2], c["rect"][3]) <= 96 and (
                            c["extra"] or (c["svg"] and not c["text"]) or (0 < len(c["text"]) <= 3 and not c["svg"]))
                        # WORD LABELS TOO (the owner: "How did a button sneak in that
                        # is that far off"). The Make buttons sat 1.3-1.7px high and
                        # this census never looked: it measured marks and labels of
                        # three characters. A one-line label starting with a capital,
                        # on a control no taller than a row, is measured by that
                        # capital's ink (measure_words), with or without an icon.
                        words = (c["whole"] and not in_scope and len(c["text"]) > 3 and c.get("cap")
                                 and c.get("lines") == 1 and not c.get("stack") and c["rect"][3] <= 60 and c["rect"][2] <= 420)
                        in_scope = in_scope or bool(words)
                        sig = (tuple(sorted(c["keys"])), c["text"])
                        if not in_scope or sig in seen:
                            continue
                        seen.add(sig)
                        textual = bool(c["text"]) and (not c["svg"] or bool(words))
                        for face in (FACES if textual else (None,)):
                            if face:
                                js(pg, "([s, f]) => { document.querySelector(s).style.fontFamily = '\"' + f + '\"'; }",
                                   [f'[data-ctr="{c["id"]}"]', face])
                            def read():
                                if full:
                                    wake(pg)
                                try:
                                    got = (measure_words(pg, c["id"], c["cap"], keep=True) if words
                                           else measure(pg, c["id"], c["rect"], keep=True))
                                except Exception:
                                    got = None
                                if full and js(pg, AWAKE) is not True:
                                    asleep.append(f"{combo} {path} {state} '{stable(c['name'])}' {face or 'icon'}")
                                return got
                            m = read()
                            # OVER A DRAWING THAT PLAYS, a stroke drawn behind the bar between
                            # two of a measurement's three photographs reads as ink: the
                            # Library's Repeat read 2.75px high in one run and 0.5 in the next
                            # three. In a full screen a reading counts when the next agrees.
                            if full and m:
                                for _ in range(3):
                                    again = read()
                                    if m and again and abs(again[0] - m[0]) <= 0.1 and abs(again[1] - m[1]) <= 0.1:
                                        break
                                    m = again
                                else:
                                    MOVING.append(f"{where(pg)} '{stable(c['name'])}': no two readings agreed")
                                    m = None
                            if face:
                                js(pg, "(s) => { const e = document.querySelector(s); if (e) e.style.fontFamily = ''; }",
                                   f'[data-ctr="{c["id"]}"]')
                            if not m:
                                continue
                            dx, dy, painted, crop = m
                            row = {"combo": combo, "page": path if not path.startswith("/s/") else "/s/<id>", "state": state,
                                   "control": stable(c["name"]) or c["keys"][0] if c["keys"] else c["tag"], "keys": c["keys"],
                                   "size": [round(c["rect"][2], 1), round(c["rect"][3], 1)], "face": face or ("text" if textual else "icon"),
                                   "typed": c["typed"], "text": c["text"], "extra": c["extra"], "dx": dx, "dy": dy, "painted": painted}
                            if max(abs(dx), abs(dy)) > TOL and crop is not None:
                                fn = f"{CROP_PREFIX}{len(rows):04d}.png"
                                crop.save(OUT / fn); row["crop"] = fn
                            rows.append(row)
                ctx.close()
    if b:
        b.close()

if PART:
    # A child of fan_out(): hand back what was measured; the parent judges.
    pathlib.Path(PART).write_text(json.dumps({
        "rows": rows, "reached": sorted(reached), "errs": errs, "misses": MISSES, "restless": restless, "moving": MOVING,
        "asleep": asleep, "typed": [[k[0], k[1], v] for k, v in typed_bad.items()]}))
    sys.exit(0)

# ------------------------------------------------------------------ verdicts
BASELINE = pathlib.Path(__file__).with_name("centring_baseline.json")
FULL = not ONLY and not ONLY_SCEN and set(FACES) == set(ALL_FACES)
def off_key(r):
    return f"{r['page']} | {r['control']} | {r['combo']} | {r['face']}"
inv_keys = {e["key"] for e in inventory}
unreached = sorted(k for k in inv_keys if k not in reached and k not in UNREACHABLE)
print(f"\nfound in source {len(inv_keys)} / reached live {len(inv_keys) - len(unreached) - len([k for k in UNREACHABLE if k in inv_keys])}"
      f" / named exceptions {len([k for k in UNREACHABLE if k in inv_keys])} / unreached {len(unreached)} (must be 0)")
if FULL:
    check("every control in the inventory was reached on a live page (or is a named exception)",
          not unreached, f"{len(unreached)} unreached: " + ", ".join(unreached[:40]))
else:
    print("  (whether every control is reached is the full sweep's to judge: CENTRING_FULL=1)")
check("every inventory exception still names a control that exists",
      all(k in inv_keys for k in UNREACHABLE), str([k for k in UNREACHABLE if k not in inv_keys]))
# EVERY WALK RUNS TO ITS END, on every screen. Reach is judged across the whole
# sweep, so a control photographed on two screens of six counted as reached
# while a walk stuck in full screen on the other four said nothing at all. A
# driver that raises, or finds itself where it should not be (leave_full),
# stops its walk; this is where that stop is heard.
_stopped = [e for e in errs if e.startswith("driver ")]
check("every page's walk ran to its end on every screen",
      not _stopped, f"{len(_stopped)} stopped early: " + "; ".join(_stopped[:6]))
# EVERY PHOTOGRAPH IN A FULL SCREEN IS OF ITS BAR AWAKE (wake, above). A control
# photographed asleep reads nothing, or a fading half of itself, and a list
# rewritten from that run drops what it could not see.
check("every photograph in a full screen was taken with its controls showing",
      not asleep, f"{len(asleep)} taken asleep: " + "; ".join(asleep[:6]))
off = sorted((r for r in rows if max(abs(r["dx"]), abs(r["dy"])) > TOL), key=lambda r: -max(abs(r["dx"]), abs(r["dy"])))
worst = {}
for r in rows:
    k = off_key(r)
    worst[k] = max(worst.get(k, 0), abs(r["dx"]), abs(r["dy"]))
typed_now = sorted(f"{pg_} | {n}" for (pg_, n) in typed_bad)
if os.environ.get("CENTRING_WRITE_BASELINE"):
    # The entries this run measured are rewritten; the rest (other screens,
    # faces and pages, which only the full sweep sees) are kept as they were.
    _old = json.loads(BASELINE.read_text()) if BASELINE.exists() else {"off": {}, "typed": []}
    _off = {} if FULL else {k: v for k, v in _old["off"].items() if k not in worst}
    _off.update({k: round(v, 2) for k, v in worst.items() if v > TOL})
    BASELINE.write_text(json.dumps({"off": dict(sorted(_off.items())),
                                    "typed": typed_now if FULL else sorted(set(_old["typed"]) | set(typed_now))},
                                   indent=1, ensure_ascii=False) + "\n")
    print(f"baseline written: {BASELINE}")
base = json.loads(BASELINE.read_text()) if BASELINE.exists() else {"off": {}, "typed": []}
# A finding on the list may wobble by a tenth of a pixel between runs; a
# quarter-pixel worse than listed is a new finding.
new_off = [r for r in off if off_key(r) not in base["off"]
           or max(abs(r["dx"]), abs(r["dy"])) > base["off"][off_key(r)] + 0.25]
check(f"no NEW mark sits more than a third of a CSS pixel from its control's middle "
      f"({len(rows)} measurements; {len(base['off'])} known findings listed in centring_baseline.json)",
      rows and not new_off, f"{len(new_off)} new; worst: " + "; ".join(
          f"{r['page']} {r['state']} '{r['control']}' {r['combo']} {r['face']} dx {r['dx']} dy {r['dy']}" for r in new_off[:6]))
# Fixed ones leave the list. Only judged where this run measured: a control
# not measured at all is stale only on a full run.
combos_run = {r["combo"] for r in rows}
stale_off = [k for k, v in base["off"].items()
             if (k in worst and worst[k] <= TOL) or (FULL and k not in worst)
             if k.split(" | ")[2] in combos_run or FULL]
if FULL:
    check("every listed finding still reproduces (a fixed one comes off the list)",
          not stale_off, f"{len(stale_off)} fixed or gone: " + "; ".join(stale_off[:8])
          + " -- rewrite the list with CENTRING_WRITE_BASELINE=1 after a full run")
elif stale_off:
    print(f"  ({len(stale_off)} listed finding(s) measured inside a third of a pixel this time; the full sweep judges those)")
new_typed = [t for t in typed_now if t not in base["typed"]]
check("no NEW control's visible face is a typed symbol character",
      not new_typed, f"{len(new_typed)}: " + "; ".join(f"{t} {typed_bad.get(tuple(t.split(' | ', 1)), '')}" for t in new_typed[:12]))
if FULL:
    stale_typed = [t for t in base["typed"] if t not in typed_now]
    check("every listed typed symbol is still there (a fixed one comes off the list)",
          not stale_typed, f"{len(stale_typed)} fixed: " + "; ".join(stale_typed[:8]))
(OUT / "report.json").write_text(json.dumps({"rows": rows, "off": off, "typed": [[k[0], k[1], v] for k, v in typed_bad.items()],
                                             "unreached": unreached, "misses": MISSES, "restless": restless,
                                             "moving": MOVING, "inventory": inventory, "errors": errs[:50]}, indent=1))
if restless:
    print(f"{len(restless)} state(s) never held still, so what was measured there may have been moving: "
          + "; ".join(restless[:8]))
if MOVING:
    print(f"{len(MOVING)} measurement(s) skipped because something in the control's patch kept repainting: "
          + "; ".join(MOVING[:8]))
print(f"report: {OUT / 'report.json'}")

print("\n" + "=" * 62)
passed = sum(1 for r in results if r[0])
print(f"{passed}/{len(results)} passed" + ("" if passed == len(results) else
      "  FAILURES: " + ", ".join(r[1] for r in results if not r[0])))
sys.exit(0 if passed == len(results) else 1)
