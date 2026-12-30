#!/usr/bin/env python3
"""Every word on every sheet, read against what is painted behind it.

The owner, after the menu's paper and the How it works mock (after v323): "I
think we are drifting. We need to check contrasts and consistency on all our
changes, and future changes."

A11Y 6 measures tokens and a list of rules; A11Y 6d the pages with their own
sheets. Neither opened the editors' sheets one by one and read every word on
the colour actually under it, so a new paper could pass both while a line on
it did not. This suite does, on Pad and Flip, light and dark, a phone and a
desk, for each surface a person can open:

  the menu (main, New, Settings), Your drafts, Export, Your video, Report a problem,
  Post, How it works (Ask's home, its answers, an answer; lib/ask.js), the
  little book and Draw along (lib/book.js, lib/drawalong.js), Tune (and
  Flip's with Beat as the speed, its round's choices open), the shape picker, Text's drawer (and its Speed), the dock's drawers, a button's card, a Show me step and the
  name tags (lib/learncard.js).

THE GROUND IS READ FROM PIXELS, NOT STYLES: the surface is photographed once
with every word made transparent, and each word's ground is the colour
painted inside its own box there (the worst of nine points, inset a pixel).
Glass, scrims, tints and shadows are all in that photograph; no chain of
computed backgrounds is guessed at. The ink is the computed colour, its alpha
and its ancestors' opacity laid over that ground.

WCAG AA: 4.5:1, or 3:1 for large text (24px, or 18.66px at 700). A disabled
control is exempt (WCAG 1.4.3). Each surface also reports its own colours
(the sheet and its cards) under CONSISTENCY, for reading side by side.

THE DRAWERS' TYPE: every word in the dock's drawers, Tune and the shape
picker is 12 to 16px, a size nearer the menu's 16 over 14 (the owner, of the
type mock's B), none is cut off at a side, and none is left alone on the last
line of words that wrap; the shape picker's knobs hold their words a size up.

ONE CARD (the owner's "B, equal lines", Nov 14): a list of choices on the
editors' sheets (the menu's own list, Export's formats, Your drafts and As a
file, Ask's People often ask) is one card as the menu's list draws it, its
rows on it with nothing of their own, touching, the menu's rule between two;
the card's white read off the screen in each row's margin; a key's ring on a
row drawn inside it. Shown red by a break of each part and green as built:
DECISIONS.md, "One card for a list of choices, and the menu's equal lines".

TWO HALVES (Dec 5): this file reads the light theme, and verify_contrastdark.py
runs it again with CONTRAST_SCHEME=dark. Whole, it took 1,670 s on CI's sqlite
shard and ran past its 1,800 s on the postgresql one (main after #1216, every
row it had read green), and its limit had already been raised twice. Split by
theme, every comparison it makes still has both of its sides in one run: Pad
beside Flip, phone beside desk, a sheet beside the menu's paper, all within a
theme. The rows that add up both themes ("light and dark") say the theme they
read. CONTRAST_SCHEME="light dark" reads both in one run, as it was.
"""
import io
import json
import math
import os
import struct
import sys
import wave

from assertions import make_check
import waits  # noqa: E402
import browsing

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
results = []
check = make_check(results, detail_on_pass=False)

try:
    from playwright.sync_api import sync_playwright
    from PIL import Image
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1333, "height": 906}, device_scale_factor=1)
ONLY = [s for s in os.environ.get("CONTRAST_ONLY", "").split("|") if s]   # labels, "|" between
# The theme this run reads: light, or dark for verify_contrastdark.py (TWO HALVES, above).
SCHEMES = tuple(t for t in ("light", "dark") if t in os.environ.get("CONTRAST_SCHEME", "light").split())
if not SCHEMES:
    sys.exit('CONTRAST_SCHEME names no theme: "light", "dark" or "light dark"')
THEMES = " and ".join(SCHEMES)
print(f"THEMES: {THEMES}")
# The theme each page read was painted in (lib/theme.js marks light on the
# root, anything else is dark), for THE HALF READS ITS OWN THEME at the end.
PAINTED_THEME = "() => document.documentElement.getAttribute('data-theme') === 'light' ? 'light' : 'dark'"
painted = []

# (editor, route, menu button, canvas, ids that differ by editor)
EDITORS = (
    ("Pad", "/skribl-pad", "menuBtn", "#canvas",
     dict(menu="menuSheet", help="helpItem", export="exportItem", report="reportItem", photo="#photoInput")),
    ("Flip", "/flip", "moreBtn", "#pad",
     dict(menu="moreMenu", help="miInfo", export="miExport", report="miReport", photo="#imageInput")),
)

# The dock's drawers, and the sheets the menu opens (CONSISTENCY, and the
# drawers' type).
DRAWERS = ("Tune", "Tune, with Beat", "The shape picker", "The draw drawer", "The draw drawer, Size", "The draw drawer, Feel", "The draw drawer, Eraser",
           "Photo, empty", "Photo, with a picture", "Music, empty", "Music", "Music, with a beat",
           "Music, Length", "Music, Beat", "Music, Restart", "Music, Exact times",
           "The stamp shelf", "The stamp shelf, with stamps")
SHELF = ("The stamp shelf", "The stamp shelf, with stamps")       # the Pad has no stamps,
FLIP_ONLY = SHELF + ("Tune, with Beat",)                          # nor pages to put on a song's beat
DESK_ONLY = ("A loop",)   # Flip's page bar is a desk's: a touch phone's compact layout has none
PAPER = ("the menu", "New", "Settings", "Your drafts", "Export", "Report a problem", "Post",
         "Post, posted", "Post, the reason", "Ask", "Ask, its answers", "Ask, an answer", "The little book",
         "Your drafts, three saved", "Your video")
# The sheets whose lists of choices are one card (the owner's "B, equal
# lines", Nov 14), read by ONE CARD below.
ONECARD = ("the menu", "Export", "Your drafts, three saved", "Ask")

# A picture and a song to load into the photo and music drawers.
_im = Image.new("RGB", (300, 300), (243, 240, 255))
_pb = io.BytesIO(); _im.save(_pb, "PNG"); PNG = _pb.getvalue()
_wb = io.BytesIO()
with wave.open(_wb, "wb") as _w:
    _w.setnchannels(1); _w.setsampwidth(2); _w.setframerate(22050)
    _w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(i / 8))) for i in range(22050 * 4)))
WAV = _wb.getvalue()
# And three stamps for Flip's stamp shelf, which lives in its own storage
# (lib/stamps.js), none of them armed, so each cell wears its resting edge.
STAMPS = """() => { const S = window.SkriblStamps;
  const run = (pts, c) => pts.map(([x, y], i) => ({ x, y, color: c, size: 7, start: i === 0 }));
  const one = (pts, c) => S.fromRuns([run(pts, c)], { at: Date.now() });
  S.store(null, [one([[10,40],[30,10],[50,40],[30,70],[10,40]], '#7c5cff'), one([[0,0],[25,30],[50,0],[75,30],[100,0]], '#ff7a59'),
                 one([[20,20],[80,20],[80,80],[20,80],[20,20]], '#22303f')]);
  loadStampShelf(); stampArmed = -1; syncStampPop(); return stampShelf.length; }"""

HIDE_TEXT = """* { color: transparent !important; -webkit-text-fill-color: transparent !important;
  text-shadow: none !important; caret-color: transparent !important; }
::placeholder { color: transparent !important; }"""

# What is painted at a point, every layer down, pointer-events or not (a hit
# test skips what takes no touch, and a guide or a toast can take none).
STACK = r"""([x, y]) => { const s = document.createElement('style');
  s.textContent = '* { pointer-events: auto !important; }'; document.head.appendChild(s);
  const name = n => (n.id ? '#' + n.id : n.tagName.toLowerCase() + (typeof n.className === 'string' && n.className.trim()
    ? '.' + n.className.trim().split(/\s+/).slice(0, 2).join('.') : '') + '("' + n.textContent.trim().slice(0, 12) + '")');
  const out = document.elementsFromPoint(x, y).slice(0, 5).map(name); s.remove(); return out.join(' > '); }"""

# Every visible element holding words, inside the open surface: its box (the
# union of its text nodes' rects), its ink with alpha and inherited opacity,
# and the size WCAG reads.
WORDS = r"""(root) => {
  const R = document.querySelector(root); if (!R) return null;
  const rgb = (s) => { const m = s.match(/[\d.]+/g); if (!m) return [0,0,0,0];
    const n = m.map(Number); if (s.startsWith('color(')) return [n[0]*255, n[1]*255, n[2]*255, n.length > 3 ? n[3] : 1];
    return [n[0], n[1], n[2], n.length > 3 ? n[3] : 1]; };
  // A sheet's edge fade (How it works' sticky ::after) paints over words on
  // their way out of view; those are not being read, so its band is skipped.
  const fa = getComputedStyle(R, '::after');
  const fade = fa.content !== 'none' && fa.position === 'sticky' ? parseFloat(fa.height) || 0 : 0;
  const floor = Math.min(innerHeight, R.getBoundingClientRect().bottom) - fade;
  // WORDS ON THE BRAND PURPLE. White on --accent-fill is 5.3:1 and the purple
  // stays the brand's (owner, after v324), so those words are held to AA and
  // every other word to 7:1 (verify_contrast, TWO INKS).
  const pr = document.createElement('i'); pr.style.color = 'var(--accent-fill)'; document.body.appendChild(pr);
  const purple = getComputedStyle(pr).color; pr.remove();
  const onFill = (el) => { for (let a = el; a && a.nodeType === 1; a = a.parentElement) {
      const b = getComputedStyle(a); if (b.backgroundImage !== 'none') return false;
      if (rgb(b.backgroundColor)[3] > 0) return b.backgroundColor === purple; } return false; };
  // WORDS SAID ONLY TO A SCREEN READER are clipped to nothing (a 1px box, or
  // a clip or clip-path that keeps none of it). Their lines are laid out at
  // full width all the same, and the box round them found the sentence they
  // sit in, so they were read as words: the stamp shelf's "the stamp button".
  const unseen = (el) => { for (let a = el; a && a !== R.parentElement; a = a.parentElement) {
      const s = getComputedStyle(a), b = a.getBoundingClientRect();
      if (s.clipPath === 'inset(50%)' || /^rect\(0px,? 0px,? 0px,? 0px\)$/.test(s.clip)
          || (s.overflow === 'hidden' && b.width <= 1 && b.height <= 1)) return true; }
    return false; };
  // PAINTED THERE: what is on top at the point is the word's element, inside
  // it, or a box that holds it (a word whose element takes no pointer events
  // hits what it sits in). A box that holds it counts only where every box
  // between them that clips leaves the point inside: a sheet scrolled to its
  // end cuts its top line off at its own edge, and there the box on top is
  // whatever lies behind the sheet. Main's CI, after #1215: the Pad's Post
  // sheet on a desk scrolled 58px in CI's face, its first line ran 16px above
  // the sheet's edge, and the dim veil behind the sheet, which holds it, was
  // read as that line's ground (3.04, light; in dark it passed by luck).
  const paints = (el, x, y) => { const h = document.elementFromPoint(x, y);
    if (!h) return false;
    if (el === h || el.contains(h)) return true;
    if (!h.contains(el)) return false;
    for (let a = el; a && a !== h; a = a.parentElement) {
      const s = getComputedStyle(a);
      if (s.overflowX === 'visible' && s.overflowY === 'visible') continue;
      const b = a.getBoundingClientRect(), x0 = b.left + a.clientLeft, y0 = b.top + a.clientTop;
      if (x < x0 || x >= x0 + a.clientWidth || y < y0 || y >= y0 + a.clientHeight) return false; }
    return true; };
  const out = [];
  for (const el of R.querySelectorAll('*')) {
    const texts = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
    if (!texts.length) continue;
    if (el.closest('[hidden], [aria-hidden="true"], :disabled, [aria-disabled="true"], svg') || unseen(el)) continue;
    // A DISABLED CONTROL'S OWN LABEL is the control too (WCAG 1.4.3's
    // inactive component): the Post sheet's gallery tick, dimmed with its box
    // while a post kept on this device waits for Try again.
    const lab = el.closest('label');
    if (lab && lab.control && lab.control.disabled) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility !== 'visible') continue;
    // EACH LINE OF EACH TEXT ITS OWN BOX. One box round all of an element's
    // text took in what sat between its lines: main's CI (wider fonts than
    // this box) wrapped an entry Ask had found, and the box round its first
    // line and its last reached the lit "loop" between them, so grey words
    // were read against the lilac of a word they were not on (4.20).
    let op = 1; for (let a = el; a && a.nodeType === 1; a = a.parentElement) op *= parseFloat(getComputedStyle(a).opacity);
    const c = rgb(cs.color);
    if (c[3] * op < 0.01) continue;   // not painted: a bubble shown only while dragging
    const name = el.id ? '#' + el.id : el.tagName.toLowerCase() + (el.classList.length ? '.' + [...el.classList].slice(0, 2).join('.') : '');
    for (const t of texts) { const r = document.createRange(); r.selectNodeContents(t);
      for (const q of r.getClientRects()) { if (!q.width || !q.height) continue;
        const box = {l: q.left, t: q.top, r: q.right, b: q.bottom};
        if (box.r <= 0 || box.b <= 0 || box.l >= innerWidth || box.t >= innerHeight || box.b > floor) continue;
        // painted, not merely laid out: the word is painted at its box's centre (paints)
        if (!paints(el, (box.l + box.r) / 2, (box.t + box.b) / 2)) continue;
        // ...AND AT EVERY POINT THE WORD IS READ AT, the same question. The
        // grid below reads nine points across the box; a word half under a
        // menu was read where the menu lay over it (Your drafts with a row's
        // menu open: the "Save as a file" line's last third, under the menu,
        // read on the menu's divider at 5.87 when a font change moved both
        // by a few pixels; on the menu's plain paper before, it passed by
        // luck). Nobody reads the part of a word that something lies over.
        // The points are the grid's own (_measure), in the page's pixels.
        const L = Math.max(0, box.l) + 1, T = Math.max(0, box.t) + 1, Rr = Math.min(box.r, innerWidth) - 1, B = Math.min(box.b, innerHeight) - 1;
        const vis = [0, 1, 2].map(i => [0, 1, 2].map(j => paints(el, L + (Rr - L) * (i + .5) / 3, T + (B - T) * (j + .5) / 3)));
        out.push({ name, text: t.textContent.trim().slice(0, 28), box, vis, fill: onFill(el),
                   ink: [c[0], c[1], c[2], c[3] * op], px: parseFloat(cs.fontSize), w: parseInt(cs.fontWeight, 10) });
      } }
  }
  return out;
}"""

# JUST A BORDER, THE EDITORS (the owner's "Yes to all", Nov 16, to the editors'
# mock): each role the mock named, its own fill against the ground that shows
# round it (past any wrapper its own size), the colours laid over each other as
# they paint, a one-colour gradient layer included (Keep drawing lays the tint
# over its own near-solid ground); and what could draw a line round a tip.
JUST_ROLES = r"""() => {
  const rgba = s => { if (!s) return null; const m = (s.match(/[\d.]+/g) || []).map(Number), k = /^color\(srgb/.test(s) ? 255 : 1;
    return m.length >= 3 ? [m[0] * k, m[1] * k, m[2] * k, m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  // NO DINGE: how colourful a fill is (OKLCH chroma).
  const lin = x => { x /= 255; return x <= 0.04045 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); };
  const chroma = c => { const [r, g, b] = c.slice(0, 3).map(lin);
    const l = Math.cbrt(0.4122214708*r + 0.5363325363*g + 0.0514459929*b), m = Math.cbrt(0.2119034982*r + 0.6806995451*g + 0.1073969566*b),
          q = Math.cbrt(0.0883024619*r + 0.2817188376*g + 0.6299787005*b);
    return Math.hypot(1.9779984951*l - 2.4285922050*m + 0.4505937099*q, 0.0259040371*l + 0.7827717662*m - 0.8086757660*q); };
  // A one-colour gradient layer, as Keep drawing lays its tint: the computed
  // value lists an image for every layer, so its colour layer's is ", none".
  const layerOf = cs => { const m = /^linear-gradient\(((?:rgba?|color)\([^)]*\)), \1\)(?:, none)*$/.exec(cs.backgroundImage || ''); return m ? rgba(m[1]) : null; };
  const fill = e => { const layers = [];
    for (let n = e; n; n = n.parentElement) { const cs = getComputedStyle(n), t = layerOf(cs), b = rgba(cs.backgroundColor);
      if (t && t[3] > 0) layers.push(t);
      if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } }
    let g = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) { const l = layers[i]; g = [0, 1, 2].map(k => l[k] * l[3] + g[k] * (1 - l[3])); }
    return g; };
  const ROLES = [["a tip", ".help-tip"], ["Make another", ".post-quiet"], ["Keep drawing", ".addtake-pill"], ["Tap the beat", ".mt-tap"],
    ["Hear the restart", ".loop-btn.subtle"], ["a panel button", ".panel-btn"], ["Retry", ".learn-retry"], ["Try again", ".sdrafts-retry"],
    ["Keep for later", ".othertab-later"], ["Flip's loop buttons", "#pagebar .pb"], ["Flip's speeds", ".flip-speeds .seg"],
    ["Flip's add buttons", ".addcol .addbtn"], ["Copy delete key", ".post-key-btn"],
    ["This page / After", ".mb-scope"], ["the fine-tune step", ".mt-step-seg"]];
  // The paper's own card, where the control sits: a control on the drawers'
  // paper is a white card like the menu's tiles (ONE LOOK ON THE PAPER).
  const cardOf = e => { const p = document.createElement('i'); p.style.cssText = 'position:absolute;width:0;height:0;background:var(--menu-card)';
    e.parentElement.appendChild(p); const v = getComputedStyle(p).backgroundColor; p.remove(); return v; };
  const out = {};
  for (const [role, sel] of ROLES) {
    const els = [...document.querySelectorAll(sel)].filter(e => { const r = e.getBoundingClientRect(), cs = getComputedStyle(e);
      return r.width > 0 && r.height > 0 && cs.visibility === 'visible' && !e.closest('[hidden]'); }).slice(0, 3);
    if (!els.length) continue;
    out[role] = els.map(e => { let g = e.parentElement; const r = e.getBoundingClientRect();
      while (g && g !== document.body) { const q = g.getBoundingClientRect(); if (q.width > r.width + 4 || q.height > r.height + 4) break; g = g.parentElement; }
      const cs = getComputedStyle(e), own = rgba(cs.backgroundColor), lay = layerOf(cs), f = fill(e);
      return { apart: +ratio(f, g ? fill(g) : [255, 255, 255]).toFixed(3), shadow: cs.boxShadow, border: cs.borderTopColor,
               alpha: +Math.max(own ? own[3] : 0, lay ? lay[3] : 0).toFixed(3), chroma: +chroma(f).toFixed(3),
               on: e.matches('.on, [aria-checked="true"], [aria-pressed="true"]'), card: !lay && cs.backgroundColor === cardOf(e) }; });
  }
  return out; }"""


# The surface's own colours and its cards', for the consistency table. The
# rule between two rows is a card here too: the second row's top edge (the
# menu's list and Tune's rows). And every word set in capitals, aria-hidden or
# not, since those are painted too (Tune's name is aria-hidden).
CENSUS = r"""(root) => {
  const R = document.querySelector(root); if (!R) return null;
  const thinLine = (el) => { const b = getComputedStyle(el, '::before');
    return b.content && b.content !== 'none' && b.content !== 'normal' && b.display !== 'none' ? b.backgroundColor : 'none'; };
  // An edge's colour where it is drawn: its border's where that shows, else
  // its ring's (the edges' part three: a card's line is a ring of --edge
  // outside a transparent border, so the border alone reads transparent).
  const lineOf = (cs, s) => { const w = cs['border' + s + 'Width'], t = cs['border' + s + 'Color'];
    if (w !== '0px' && t !== 'transparent' && !/^rgba\(.*,\s*0\)$/.test(t)) return t;
    const m = (cs.boxShadow || '').match(/^((?:rgba?|color)\([^)]*\)) 0px 0px 0px [\d.]+px/); return m ? m[1] : 'none'; };
  const s = (el) => { const cs = getComputedStyle(el); return { bg: cs.backgroundColor, line: thinLine(el), edge: lineOf(cs, 'Top'),
    side: lineOf(cs, 'Left'), r: cs.borderTopLeftRadius, foot: cs.borderBottomLeftRadius, blur: cs.backdropFilter }; };
  const cards = {};
  for (const sel of ['.menu-tile', '.menu-list', '.seg:not(.mt-step-seg)', '.sdrafts-row', '.sdrafts-files', '.sdrafts-this', '.learn-card', '.ask-row', '.ask-tour', '.ask-best-card',
                     '.help-tip', '.help-search', '.export-list', '.export-opt', '.sdrafts-card', '.tune-row', '.post-card', '.ask-list', '.accordion-header', '.post-preview',
                     '.bk-pic', '.ask-go', '.menu-start', '.export-nameinput', '.post-input', '.bk-back',
                     '.smooth-seg', '.media-tabs', '.photo-fit-group', '.reposition-btn', '.clear-drawer-btn', '.edge-controls',
                     '.dp-tile', '.dp-panel', '.loop-btn.subtle', '.onion-tint:not(.active)', '.post-check-box', '.mt-rv', '.dz-lead',
                     '.stamp-btn:not([aria-pressed="true"])', '.stamp-del', '.stamp-empty-go',
                     '.tune-row + .tune-row', '.menu-list > .menu-item:not([hidden]) ~ .menu-item:not([hidden])']) {
    const el = [...R.querySelectorAll(sel)].find(e => e.getClientRects().length);
    if (el) cards[sel] = s(el);
  }
  // A section's name, by its size, weight and ink: Tune's and the music drawer's.
  const labels = {};
  for (const sel of ['.tune-title']) {
    const el = [...R.querySelectorAll(sel)].find(e => e.getClientRects().length);
    if (el) { const cs = getComputedStyle(el); labels[sel] = { px: cs.fontSize, w: cs.fontWeight, ink: cs.color, tt: cs.textTransform }; }
  }
  const caps = [];
  for (const el of R.querySelectorAll('*')) {
    if (![...el.childNodes].some(n => n.nodeType === 3 && /[a-z]/i.test(n.textContent))) continue;
    if (!el.getClientRects().length || el.closest('[hidden]')) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility !== 'visible') continue;
    if (cs.textTransform === 'uppercase' || /small-caps/.test(cs.fontVariantCaps))
      caps.push((el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/)[0] : el.tagName.toLowerCase())
                + ' "' + el.textContent.trim().slice(0, 20) + '"');
  }
  // The little arrow a pop points with, when it has one: a square of the pop's
  // paper turned to a point, the paper's edge along its two lower sides (the
  // owner's "little V", Nov 21: it was a triangle, its ::after's top border
  // coloured, with no line of its own). Its fill, and its edge's two inks.
  const a = getComputedStyle(R, '::after');
  const turned = a.content !== 'none' && a.display !== 'none' && a.transform !== 'none' && parseFloat(a.width) > 0
    && parseFloat(a.borderBottomWidth) > 0 && parseFloat(a.borderRightWidth) > 0 && parseFloat(a.borderTopWidth) === 0;
  const arrow = turned ? a.backgroundColor : null;
  const arrowEdge = turned ? [a.borderBottomColor, a.borderRightColor] : null;
  // The line laid over the paper, as the page resolves it: a drawer's ring.
  const pr = document.createElement('i'); R.appendChild(pr); pr.style.color = 'var(--menu-paper-edge)';
  const paperEdge = getComputedStyle(pr).color; pr.remove();
  return { sheet: s(R), arrow, arrowEdge, cards, labels, caps, paperEdge };
}"""

# A LIST OF CHOICES IS ONE CARD (the owner's "B, equal lines", Nov 14: "Do we
# need everything to be in a pill?"). Every list in the surface: the menu's
# own (.menu-list), Export's formats (.export-list), Your drafts' (.sdrafts-card)
# and As a file (.sdrafts-files), Ask's People often ask (.ask-list): its
# colour, edge, corner and drop, its inside edges, and each row that shows:
# its own ground (How it works keeps its tint, the menu's first), the room
# between it and the row before, the line along its top, its box, and whether
# it is what is painted at its middle. And the tokens those roles wear, as the
# page resolves them (the card, its line, its rule, its drop).
LISTS = r"""(root) => {
  const R = document.querySelector(root); if (!R) return null;
  const shown = e => e.getClientRects().length > 0;
  const hit = (e, x, y) => { const at = document.elementFromPoint(x, y); return !!at && (at === e || e.contains(at)); };
  const p = document.createElement('i'); document.body.appendChild(p);
  const read = (prop, v) => { p.style.cssText = prop + ': ' + v; return getComputedStyle(p)[prop === 'color' ? 'color' : 'boxShadow']; };
  const tok = { card: read('color', 'var(--menu-card)'), line: read('color', 'var(--menu-card-line)'),
                rule: read('color', 'var(--menu-card-rule)'), drop: read('box-shadow', 'var(--menu-card-drop)'),
                edge: read('color', 'var(--menu-card-edge)') };
  p.remove();
  const lists = [...R.querySelectorAll('.menu-list, .export-list, .sdrafts-card, .sdrafts-files, .ask-list')].filter(shown).map(l => {
    const cs = getComputedStyle(l), lr = l.getBoundingClientRect();
    const second = [...l.children].filter(shown)[1];
    let rowline = null; if (second) { const pr = document.createElement('i'); second.appendChild(pr); pr.style.color = 'var(--row-line)';
      rowline = getComputedStyle(pr).color; pr.remove(); }
    let prev = null;
      const thin = (x, c) => { if (c.borderTopWidth !== '0px' && c.borderTopColor !== 'rgba(0, 0, 0, 0)') return 'border ' + c.borderTopWidth + ' ' + c.borderTopColor;
        const bb = getComputedStyle(x, '::before');
        if (!bb.content || bb.content === 'none' || bb.content === 'normal' || bb.display === 'none') return 'none';
        const m = bb.transform === 'none' ? 1 : new DOMMatrix(bb.transform).d;
        return { color: bb.backgroundColor, from: Math.round(parseFloat(bb.left) * 10) / 10, to: Math.round(parseFloat(bb.right) * 10) / 10,
                 px: Math.round(parseFloat(bb.height) * m * devicePixelRatio * 100) / 100 }; };
      const wordsAt = (x) => { const w = document.createTreeWalker(x, NodeFilter.SHOW_TEXT); let n;
        while ((n = w.nextNode())) { if (!n.textContent.trim()) continue; const g = document.createRange(); g.selectNodeContents(n);
          const b = g.getBoundingClientRect(); if (b.width) return Math.round((b.left - x.getBoundingClientRect().left) * 10) / 10; }
        return null; };
    const rows = [...l.children].filter(shown).map(x => {
      const q = x.getBoundingClientRect(), c = getComputedStyle(x);
      const o = { name: (x.id ? '#' + x.id : x.className.split(' ')[0]) + ' "' + x.textContent.trim().replace(/\s+/g, ' ').slice(0, 20) + '"',
        tinted: x.matches('.menu-feature'), own: c.backgroundColor, gap: prev ? Math.round((q.top - prev.bottom) * 10) / 10 : null,
        line: thin(x, c), words_at: wordsAt(x), end: parseFloat(getComputedStyle(x).paddingRight),
        l: q.left, r: q.right, t: q.top, b: q.bottom, painted: hit(x, q.left + q.width / 2, (q.top + q.bottom) / 2) };
      prev = q; return o; });
    return { kind: l.classList[0], rowline, bg: cs.backgroundColor, edge: cs.borderTopWidth + ' ' + cs.borderTopStyle + ' ' + cs.borderTopColor,
             r: cs.borderTopLeftRadius, foot: cs.borderBottomRightRadius, drop: cs.boxShadow,
             ring: (() => { const m = cs.boxShadow.match(/^((?:rgba?|color)\([^)]*\)) 0px 0px 0px ([\d.]+)px/);
               return m ? { color: m[1], px: Math.round(parseFloat(m[2]) * devicePixelRatio * 100) / 100 } : null; })(),
             l: lr.left + parseFloat(cs.borderLeftWidth), r_: lr.right - parseFloat(cs.borderRightWidth), rows };
  });
  return { tok, lists }; }"""

# ...and a key's ring on the first row of each list that takes focus: the
# row's own focusable (a draft row's is its open button, the ring drawn by
# the row) put in focus with the keyboard's modality, so :focus-visible holds.
RING = r"""([root, i]) => { const R = document.querySelector(root);
  const l = [...R.querySelectorAll('.menu-list, .export-list, .sdrafts-card, .sdrafts-files, .ask-list')].filter(e => e.getClientRects().length)[i];
  const rows = [...l.children].filter(e => e.getClientRects().length);
  for (const row of rows) { const f = row.matches('button, a') ? row : row.querySelector('.sdrafts-open, button.export-opt');
    if (!f || f.disabled) continue;
    f.focus({ preventScroll: true });
    const drawn = row.matches('.sdrafts-row') ? row : f, q = drawn.getBoundingClientRect(), c = getComputedStyle(drawn);
    return { name: (f.id ? '#' + f.id : f.className.split(' ')[0]), fv: f.matches(':focus-visible'), ring: c.outlineColor,
             style: c.outlineStyle, l: q.left, r: q.right, t: q.top, b: q.bottom }; }
  return null; }"""


# THE DRAWERS' TYPE (the owner, of the type mock's B: "all yes"). Every word
# laid out in the open drawer, scrolled into view or not (a size does not
# depend on being seen): its size; and whether it is CUT OFF AT A SIDE, a box
# that clips its words holding more than it shows (an ellipsis), or a line
# running past the side of a box above it that clips. Only the sides: a drawer
# taller than the screen scrolls, and what is under its fold is not cut. A
# word not painted (a bubble shown only while an end is dragged) is not cut.
# Where words wrap, their LAST LINE IS NOT A WORD LEFT ALONE: at least a third
# as wide as the line above it ("Loops under the drawing ·" over "1:11" was).
# And the shape picker's two knobs, Sides and Rounding: where each label's
# words end against its slider, where the reading's end against the row, and
# where each slider starts and ends.
TYPE = r"""(root) => {
  const R = document.querySelector(root); if (!R) return null;
  const name = (el) => el.id ? '#' + el.id : el.tagName.toLowerCase() + (el.classList.length ? '.' + [...el.classList].slice(0, 2).join('.') : '');
  const unseen = (el) => { for (let a = el; a && a !== R.parentElement; a = a.parentElement) {   // as WORDS' (a screen reader's words)
      const s = getComputedStyle(a), b = a.getBoundingClientRect();
      if (s.clipPath === 'inset(50%)' || /^rect\(0px,? 0px,? 0px,? 0px\)$/.test(s.clip)
          || (s.overflow === 'hidden' && b.width <= 1 && b.height <= 1)) return true; }
    return false; };
  const words = [], cut = [], alone = [];
  for (const el of R.querySelectorAll('*')) {
    const texts = [...el.childNodes].filter(n => n.nodeType === 3 && n.textContent.trim());
    if (!texts.length || el.closest('[hidden], svg') || unseen(el)) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility !== 'visible') continue;
    let op = 1; for (let a = el; a && a.nodeType === 1; a = a.parentElement) op *= parseFloat(getComputedStyle(a).opacity);
    const say = name(el) + ' "' + el.textContent.trim().slice(0, 24) + '"';
    let laid = false;
    for (const t of texts) { const g = document.createRange(); g.selectNodeContents(t);
      for (const q of g.getClientRects()) { if (!q.width || !q.height) continue; laid = true;
        for (let a = el.parentElement; a && op >= 0.01 && a !== R.parentElement; a = a.parentElement) {
          if (getComputedStyle(a).overflowX === 'visible') continue;
          const b = a.getBoundingClientRect();
          if (q.left < b.left - 0.5 || q.right > b.right + 0.5) { cut.push(say + ' past the side of ' + name(a)); break; }
        } } }
    if (!laid) continue;
    words.push({ name: name(el), text: el.textContent.trim().slice(0, 24), px: parseFloat(cs.fontSize) });
    if (op >= 0.01 && cs.overflowX !== 'visible' && el.scrollWidth > el.clientWidth + 1)
      cut.push(say + ' holds ' + el.scrollWidth + 'px in ' + el.clientWidth);
    // its lines, its own words' and those of the inline words inside it
    const lines = [], tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
    for (let n = tw.nextNode(); n; n = tw.nextNode()) {
      if (n.parentElement !== el && getComputedStyle(n.parentElement).display !== 'inline') continue;
      const g = document.createRange(); g.selectNodeContents(n);
      for (const q of g.getClientRects()) { if (!q.width || !q.height) continue; const mid = (q.top + q.bottom) / 2;
        const L = lines.find(l => Math.abs(l.mid - mid) < q.height / 2);
        if (L) { L.l = Math.min(L.l, q.left); L.r = Math.max(L.r, q.right); } else lines.push({ mid, l: q.left, r: q.right }); } }
    lines.sort((a, b) => a.mid - b.mid);
    if (op >= 0.01 && lines.length >= 2) { const z = lines[lines.length - 1], y = lines[lines.length - 2];
      if (z.r - z.l < (y.r - y.l) / 3) alone.push(say + ' ends on ' + Math.round(z.r - z.l) + 'px under ' + Math.round(y.r - y.l)); }
  }
  const T = e => { const g = document.createRange(); g.selectNodeContents(e); return g.getBoundingClientRect(); };
  const knobs = [...R.querySelectorAll('.shape-knob')].filter(k => k.getClientRects().length).map(k => {
    const l = k.querySelector('label'), i = k.querySelector('input'), o = k.querySelector('output');
    const ib = i.getBoundingClientRect(), kb = k.getBoundingClientRect();
    return { label: l.textContent.trim(), ends: T(l).right, slider: [ib.left, ib.right], out: o.textContent.trim(),
             outIn: T(o).left >= ib.right - 0.5 && T(o).right <= kb.right + 0.5 }; });
  return { words, cut: [...new Set(cut)], alone: [...new Set(alone)], knobs };
}"""


def lum(c):
    def lin(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * lin(c[0]) + 0.7152 * lin(c[1]) + 0.0722 * lin(c[2])


def ratio(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


# A ground still changing colour does not move a word, so the stillness read
# below cannot see it: main's CI caught an entry Ask had just opened, in a
# section still opening, at 4.20 (Pad, dark, phone) where it settles above
# 4.5. Every finite animation and transition inside the surface has finished
# before the photograph, up to 2.5s; endless ones (a spinner) are not waited on.
SETTLED = r"""(root) => new Promise(res => { const R = document.querySelector(root), t0 = performance.now();
  (function poll() {
    const busy = !!R && document.getAnimations().some(a => a.playState === 'running' && a.effect && a.effect.target
      && R.contains(a.effect.target) && isFinite(a.effect.getComputedTiming().endTime));
    if (!busy || performance.now() - t0 > 2500) res(!busy); else setTimeout(poll, 50);
  })(); })"""


SHORT7 = []   # every word under 7:1 that is not on the brand purple, per surface (cleared each read)


def measure(q, root, scale):
    """Every word of a surface against what is painted behind it.

    A WORD READ SHORT ON A GROUND THAT WAS STILL ON ITS WAY IS READ AGAIN
    (three reads at most). A short word already says what the same point is
    0.6s later, its words still hidden: the same colour, and it is painted
    there; another, and something was passing under it when the photograph
    was taken. Main's run on the tree after #996 read the Pad's "Photo" tab at
    6.86 on rgb(51, 44, 91), a pill's lilac, where 0.6s later the point was
    its own rgb(35, 30, 59): a row red for a moment that was not the surface
    (the same row green on the other database in that run). A word short on a
    ground that holds still is reported at the first read, as before."""
    for _ in range(3):
        words, low, moved = _measure(q, root, scale)
        if not moved:
            break
    return words, low


def _measure(q, root, scale):
    SHORT7.clear()
    q.evaluate(SETTLED, root)
    # A sheet still gliding (How it works scrolls smoothly) moves its words
    # between the read and the photograph; read again until they hold still.
    for _ in range(6):
        words = q.evaluate(WORDS, root)
        if words is None:
            return None, [], False
        style = q.add_style_tag(content=HIDE_TEXT)
        q.wait_for_timeout(60)
        im = Image.open(io.BytesIO(q.screenshot())).convert("RGB")
        style.evaluate("s => s.remove()")
        if [w["box"] for w in q.evaluate(WORDS, root) or []] == [w["box"] for w in words]:
            break
        q.wait_for_timeout(400)
    low, later, moved = [], None, False
    for w in words:
        b = w["box"]
        l, t, r, bt = (max(0, b["l"]) + 1) * scale, (max(0, b["t"]) + 1) * scale, (min(b["r"], im.width / scale) - 1) * scale, (min(b["b"], im.height / scale) - 1) * scale
        if r <= l or bt <= t:
            continue
        worst, under, at = None, None, None
        for i in range(3):
            for j in range(3):
                if w.get("vis") and not w["vis"][i][j]:
                    continue   # something else is painted over the word there (WORDS)
                pt = (int(l + (r - l) * (i + .5) / 3), int(t + (bt - t) * (j + .5) / 3))
                ground = im.getpixel(pt)
                a = w["ink"][3]
                ink = [w["ink"][k] * a + ground[k] * (1 - a) for k in range(3)]
                v = ratio(ink, ground)
                if worst is None or v < worst:
                    worst, under, at = v, ground, pt
        need = 3 if (w["px"] >= 24 or (w["px"] >= 18.66 and w["w"] >= 700)) else 4.5
        sharp = 4.5 if (w["px"] >= 24 or (w["px"] >= 18.66 and w["w"] >= 700)) else 7
        w["ratio"] = round(worst, 2)
        # WHAT IT WAS READ AGAINST, so a short word says why where it is read:
        # main's CI read Flip's Tune "2" at 6.85 where this box reads 9.35.
        # And, for a short word, what the same point is a moment later, the
        # words still hidden (the same: it is painted there; another: it was
        # on its way), and what is painted there, every layer down: CI's "2"
        # was read on rgb(218, 221, 224), its own ink at a fifth, where every
        # read here, in CI's face and its order of sheets, is white.
        said = f'ink rgb{tuple(round(c) for c in w["ink"][:3])} a{w["ink"][3]:.2f} on rgb{tuple(under)} at {round(b["l"])},{round(b["t"])}'
        if worst < need or (worst < sharp and not (w.get("fill") and sharp == 7)):
            if later is None:
                style = q.add_style_tag(content=HIDE_TEXT)
                q.wait_for_timeout(600)
                later = Image.open(io.BytesIO(q.screenshot())).convert("RGB")
                style.evaluate("s => s.remove()")
            # ...and the photograph under the word as rows of # (anything
            # darker than 240) and . , so its shape says what it is.
            sx, sy = max(1, int((r - l) // 16)), max(1, int((bt - t) // 10))
            shape = '/'.join(''.join('#' if sum(im.getpixel((x, y))) < 720 else '.' for x in range(int(l), int(r), sx))
                             for y in range(int(t), int(bt), sy))
            then = later.getpixel(at)
            moved = moved or sum(abs(x - y) for x, y in zip(then, under)) > 12
            said += f'; 0.6s later rgb{tuple(then)}; there: {q.evaluate(STACK, [at[0] / scale, at[1] / scale])}; under it {shape}'
        if worst < need:
            low.append(f'{w["name"]} "{w["text"]}" {worst:.2f}<{need} ({said})')
        # TWO INKS (owner, after v324: "The two inks looks sharp"): every word
        # not on the brand purple reads 7:1 (4.5 if large, WCAG's AAA).
        # On the purple only LARGE words are held to it (4.5, the big buttons'
        # 19px bold); the small pills stay at AA (owner: the purple stays).
        if worst < sharp and not (w.get("fill") and sharp == 7):
            SHORT7.append(f'{w["name"]} "{w["text"]}" {worst:.2f}<{sharp} ({said})')
    return words, low, moved


def read_cards(q, root, scale):
    """ONE CARD: the surface's lists (LISTS); the colour painted 4px in from
    each card's inside edge at every row's middle, off the screen; and a key's
    ring on each list's first row that takes focus, a pixel inside each of the
    row's four edges (Tab first, so the focus the script then moves is the
    keyboard's)."""
    got = q.evaluate(LISTS, root)
    if not got:
        return None
    im = Image.open(io.BytesIO(q.screenshot())).convert("RGB")

    def at(img, x, y):
        return img.getpixel((min(img.width - 1, max(0, int(x * scale))), min(img.height - 1, max(0, int(y * scale)))))
    for L in got["lists"]:
        L["margins"] = [at(im, L["l"] + 4, (r["t"] + r["b"]) / 2) for r in L["rows"] if not r["tinted"]]
    rings = []
    for i in range(len(got["lists"])):
        q.keyboard.press("Tab")
        fr = q.evaluate(RING, [root, i])
        if fr:
            # A focused control's title shows as a tooltip (lib/tooltip.js), which
            # can lie over the row's edge; it is not the ring, so it is not read.
            tips = q.add_style_tag(content=".skribl-tip { visibility: hidden !important; }")
            q.wait_for_timeout(120)
            im2 = Image.open(io.BytesIO(q.screenshot())).convert("RGB")
            tips.evaluate("s => s.remove()")
            my, mx = (fr["t"] + fr["b"]) / 2, (fr["l"] + fr["r"]) / 2
            # THE RING IS TWO PIXELS WIDE, so each side is read at the pixel
            # one in and the pixel two in, and the nearer the ring's colour
            # stands: one of the two is wholly ring wherever a fraction of a
            # pixel puts the band (CI's face, Nov 22: Liberation Sans laid
            # "Save as a file" from 597.84px, the band sat a quarter pixel
            # high, and the one pixel read at its foot was three quarters
            # ring). A ring the card's edge cuts, or one drawn outside the row,
            # or a veil, leaves neither.
            ring = tuple(round(float(v)) for v in fr["ring"][fr["ring"].index("(") + 1:fr["ring"].index(")")].replace(",", " ").split()[:3])

            def band(x, y, dx, dy):
                one, two = at(im2, x, y), at(im2, x + dx, y + dy)
                return min((one, two), key=lambda px: max(abs(a - b) for a, b in zip(px[:3], ring)))
            fr["sides"] = [band(fr["l"] + 1, my, 1, 0), band(fr["r"] - 1, my, -1, 0), band(mx, fr["t"] + 1, 0, 1), band(mx, fr["b"] - 1, 0, -1)]
        rings.append(fr)
    got["rings"] = rings
    return got


# What a point lands on, and what the editor held after the stroke: the Post
# opener's account of itself when Post does not come back (see post()).
UNDER = """([x, y]) => { const e = document.elementFromPoint(x, y); if (!e) return 'nothing';
  const name = n => n.id ? '#' + n.id : n.tagName.toLowerCase() + (typeof n.className === 'string' && n.className.trim()
    ? '.' + n.className.trim().split(/\\s+/).slice(0, 3).join('.') : '');
  // Where it lives, too: the nearest three of its ancestors that have an id.
  const home = []; for (let a = e.parentElement; a && a !== document.body && home.length < 3; a = a.parentElement) if (a.id) home.push('#' + a.id);
  return name(e) + (home.length ? ' in ' + home.join(' < ') : ''); }"""
HELD = """() => { const open = ['drawPanel', 'musicPanel', 'photoPanel'].filter(i => { const p = document.getElementById(i); return p && !p.hidden; });
  const card = document.querySelector('.lc-card'); if (card) open.push('a button card (' + ((card.querySelector('.lc-t') || card).textContent.trim().slice(0, 24)) + ')');
  const d = document.getElementById('recordBtn');
  return 'a take ' + (typeof recording === 'undefined' ? 'n/a' : recording ? 'on' : 'off')
    + ', ' + (typeof strokes === 'undefined' ? 'n/a' : strokes.length) + ' points'
    + ', drawer ' + (open.join(' ') || 'none') + ', Done ' + (d ? (d.hidden ? 'hidden' : 'shown') : 'absent'); }"""


def surfaces(name, ids, q, canvas, btn):
    """Each surface: (label, how to open it from a fresh page, its root)."""
    m = "#" + ids["menu"]

    def menu():
        q.evaluate(f"() => document.getElementById('{btn}').click()")
        q.wait_for_timeout(700)

    def page(go):
        def f():
            menu()
            q.click(f'{m} [data-menu-go="{go}"]')
            q.wait_for_timeout(500)
        return f

    def via(item, wait=900):
        def f():
            menu()
            q.click(f"#{item}")
            q.wait_for_timeout(wait)
        return f

    # One page deeper than Export's formats (lib/videopage.js), its name on so its two boxes are there, and still.
    def video():
        if name == "Flip":
            pages()          # a one-page Flip is a picture: its Video is off
        elif q.evaluate("() => !strokes.length"):
            stroke()         # and an empty drawing has none
        via(ids["export"])()
        q.click("#exportVideo")
        q.wait_for_function("() => !document.getElementById('videoPage').hidden && !!document.getElementById('videoFoot').textContent", timeout=15000)
        q.click("#videoName"); q.wait_for_timeout(700)
        q.evaluate("() => { if (document.getElementById('videoPage').classList.contains('is-playing')) document.getElementById('videoCanvas').dispatchEvent(new KeyboardEvent('keydown', { key: ' ' })); }")
        q.wait_for_timeout(400)

    def post():
        bx = q.locator(canvas).bounding_box()
        cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
        under = q.evaluate(UNDER, [cx - 60, cy])
        q.mouse.move(cx - 60, cy); q.mouse.down()
        for i in range(30):
            q.mouse.move(cx - 60 + i * 4, cy + math.sin(i / 4) * 40)
            q.wait_for_timeout(10)
        q.mouse.up(); q.wait_for_timeout(400)
        # Pad records from the first stroke; Done ends the take and brings Post back.
        # On a slow runner a fixed wait was not enough: Post was still disabled
        # and the click timed out (main's CI, after v324). So end the take
        # whenever it shows, and wait for Post itself.
        # WHY, WHEN IT DOES NOT. Beside other suites this wait timed out on a
        # phone now and then (the parallel runs of #540 to #543), green alone
        # every time, and a bare timeout said nothing; so it says what the
        # editor held: what the stroke's first point landed on and where that
        # lives, whether a take started, its points, an open drawer or button
        # card, and whether Done showed. Its first two reports named a button
        # card's example, which is why the pointer rests on the canvas while
        # each page loads (the loop below).
        try:
            q.wait_for_function("""() => {
              if (document.body.classList.contains('recording')) document.getElementById('recordBtn').click();
              return !document.getElementById('postBtn').disabled; }""", timeout=15000)
        except Exception:
            raise RuntimeError(f"Post stayed disabled (the stroke began on {under}; then {q.evaluate(HELD)})") from None
        q.click("#postBtn"); q.wait_for_timeout(900)

    # POST, ONE SHORT SCROLL DOWN ("Wrap, mocked", answer 1: on a phone's Pad
    # sheet the Wrap row puts the Post button one short scroll down, and a
    # drawing of one line has the row too since the owner's "Where", Dec 4).
    # So the button's words are read where they are: the sheet at its end.
    def post_end():
        post()
        q.evaluate("() => { const s = document.getElementById('postSheet'); s.scrollTo({ top: s.scrollHeight, behavior: 'instant' }); }")
        q.wait_for_timeout(300)

    # POST, WRAPPED (Wrap, steps 2 and 3): Wrapping paper chosen and a
    # ready-made paper picked, read where the paper's own rows are (the
    # shelf, See-through, Comes off). With paper the row is about 504px on a
    # phone, so Comes off is scrolled to the middle of the sheet's view.
    # Until step 3 no surface here chose a paper, so none of those words
    # was read.
    # ...AND ANOTHER OF ITS FIVE BUTTONS LIT, its row up (lib/postchoices.js): a pill and the line under it, as Speed's and the words' own.
    def post_plays():
        post()
        browsing.post_row(q, "plays")
        q.wait_for_timeout(300)

    def post_wrapped():
        post()
        q.click("#postWrapMode button[data-mode=paper]")
        q.wait_for_timeout(700)
        q.click(".post-wrap-tile[data-paper=hearts]")
        q.wait_for_timeout(600)
        q.evaluate("() => document.getElementById('postWrapOff').scrollIntoView({ block: 'center', behavior: 'instant' })")
        q.wait_for_timeout(300)

    # POSTED!, THE MOMENT (lib/postsheet.js): the band, the card, what to do
    # with it and where to go next, the site's home named so its Back is
    # read too, and the delete key's row. Read once all of it has risen in
    # and Blooby has landed.
    def posted():
        q.evaluate("() => { window.SKRIBL_HOME = { url: '/gallery', label: 'skribls.net' }; }")
        post()
        q.fill("#postTitleInput", "A drawing to read")
        browsing.fill_caption(q, "Its caption, in full on the card under the band.")
        if not q.is_checked("#postPublicInput"):
            q.locator("#postSheet .post-check").click()
        q.click("#postSubmitBtn")
        q.wait_for_selector("#postDone:not([hidden])", timeout=20000)
        q.wait_for_timeout(1400)

    # THE REASON, in its card right above Try again: a post the network
    # never took.
    def refused():
        q.route("**/api/skribls", lambda r: r.abort("internetdisconnected") if r.request.method == "POST" else r.continue_())
        post()
        q.click("#postSubmitBtn")
        q.wait_for_selector("#postStatus.error:not([hidden])", timeout=20000)
        q.wait_for_timeout(700)

    def answers():
        via(ids["help"], 1200)()
        q.fill("#helpSearch", "loop"); q.wait_for_timeout(700)

    def answer():
        via(ids["help"], 1200)()
        q.click("#askOften [data-answer]"); q.wait_for_timeout(900)

    def book():
        via(ids["help"], 1200)()
        q.click("#askTour"); q.wait_for_timeout(600)
        q.click("#bkNext"); q.wait_for_timeout(1500)       # the drawing page: Draw along shows

    def along():
        book()
        q.click("#bkAlong"); q.wait_for_timeout(1200)

    def step():
        answer()
        q.click("#askAnswer .ask-show"); q.wait_for_timeout(1500)

    def tune():
        waits.tune(q); q.wait_for_timeout(700)

    # Flip's Tune with Beat as the speed (Match the beat): its button lit and
    # the round's choices open under Speed, with the line saying what the
    # round makes. Beat shows once the song has a beat; the beat is set here
    # as Skribl's ears set it (verify_flipbeat plays a real one), since this
    # reads paint, not sound.
    def tune_beat():
        q.evaluate("() => { musicTempo = { bpm: 124, phase: 0, heard: true }; scheduleSave(); }")
        tune()
        q.click("#fpsBeat"); q.wait_for_timeout(600)

    # The shape picker: a card the dock opens above the Shape tool, on the
    # menu's paper like the drawers (its corner was 14, a drawer's is 16).
    # With the polygon picked, so its two knobs, Sides and Rounding, are read
    # too: they show only for a shape that has them, and opened on another
    # shape the census never saw the capitals they were set in.
    def shapes():
        if name == "Pad":
            q.evaluate("() => document.getElementById('shapeToolBtn').click()")
        else:
            q.evaluate("() => shelfSetTool('shape')")
        q.wait_for_selector("#shapePop:not([hidden])", timeout=3000); q.wait_for_timeout(500)
        q.click("#shapeSeg [data-shape=poly]")
        q.wait_for_selector("#shapeSidesRow:not([hidden])", timeout=3000); q.wait_for_timeout(300)

    # Text's drawer (lib/textwrite.js), the same on both editors: Text chosen
    # in the picker, a tap where the words go, and words typed, so the dashed
    # box and its Drag to move are read with it; and with a tile's slider open
    # (Speed's: its words and its hint, the same type as the other two).
    def text(tile=None):
        def f():
            # Post, earlier, left the Pad a finished take, which refuses a tap as
            # it refuses the pen: Keep drawing first, as a person would.
            q.evaluate("() => { const k = document.getElementById('addTakePill'); if (typeof finishedRecording !== 'undefined' && finishedRecording && k && !k.hidden) k.click(); }")
            q.wait_for_timeout(200)
            q.evaluate("() => document.querySelector('#shapeSeg [data-shape=\"text\"]').click()")
            q.wait_for_selector("#txSheet:not([hidden])", timeout=3000)
            q.wait_for_timeout(1300)   # the page glides to the drawer
            bx = q.locator(canvas).bounding_box()
            q.mouse.click(bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] * 0.8)
            q.evaluate("() => { const f = document.getElementById('txField'); f.value = 'Hello'; f.dispatchEvent(new Event('input', { bubbles: true })); }")
            q.wait_for_function("() => !document.getElementById('txPlace').hidden && !!document.querySelector('#txStyles [data-face=\"drawn\"]')", timeout=8000)
            if tile:
                q.click(f'#txTiles .dp-tile[data-dp="{tile}"]')
            q.wait_for_timeout(500)
        return f

    # Flip's stamp shelf, the dock's other pop (the owner, after the drawers'
    # words went a size up: "Yes", bring it into the drawers' look and type).
    # Read empty, its words and its way out, and with three stamps, its cells,
    # their × and the Size knob. Flip only: the Pad has no stamps.
    def stamps(seeded):
        def f():
            if seeded:
                q.evaluate(STAMPS)
            q.evaluate("() => shelfSetTool('stamp')")
            q.wait_for_selector("#stampPop:not([hidden])", timeout=3000); q.wait_for_timeout(500)
        return f

    # THE DOCK'S DRAWERS AS THEY ARE USED (after v324, the drawers mock): the
    # draw drawer unfolded, Photo with a picture in it, Music with a song, its
    # doors shut and each open. Opened empty, six lines too faint to read were
    # never in view to be measured.
    # The draw drawer is four tiles now (lib/drawtiles.js), each opening its
    # choices in place: every tile is read open, so every word in it is.
    def drawer(tile):
        def f():
            browsing.pad_drawer(q, "draw"); q.wait_for_timeout(500)
            q.click(f".dp-tile[data-dp='{tile}']"); q.wait_for_timeout(900)
            # Recent, under the colours, shows once colours have been used;
            # shown here as A11Y 20 shows it, so its word is read too.
            if tile == "brush":
                q.evaluate("() => { const r = document.getElementById('recentRow'); if (r) r.hidden = false; }")
                q.wait_for_timeout(200)
        return f

    # And Photo and Music as they first open, empty: the first thing anyone
    # sees in them. Read loaded only, the empty drawers' hint line kept its
    # 12.5px through the drawers' words going a size up (B).
    def empty(what):
        def f():
            browsing.pad_drawer(q, what); q.wait_for_timeout(600)
        return f

    def photo():
        browsing.pad_drawer(q, "photo"); q.wait_for_timeout(400)
        q.set_input_files(ids["photo"], {"name": "photo.png", "mimeType": "image/png", "buffer": PNG})
        q.wait_for_timeout(1500)

    # The music drawer as it opens, and with each of its four doors open
    # (lib/musicdrawer.js), one at a time: each adds words of its own (its
    # choices' and switches' names and what they say, the tap's, the
    # steppers' line), on its card.
    def music(door):
        def f():
            browsing.pad_drawer(q, "music"); q.wait_for_timeout(400)
            q.set_input_files("#musicInput", {"name": "song.wav", "mimeType": "audio/wav", "buffer": WAV})
            q.wait_for_function("() => typeof currentAudioBuffer !== 'undefined' && !!currentAudioBuffer", timeout=20000)
            q.wait_for_timeout(700)
            if door:
                q.click(f'#musicDoors .dp-tile[data-dp="{door}"]'); q.wait_for_timeout(900)
        return f

    # And once the song has a beat: Beats in the Length door, the loop's own
    # count lit on its pill and the others beside it. The beat is set here as
    # Skribl's ears set it, at 300 a minute so three counts fit this 4-second
    # song (verify_musicears hears real ones); this reads paint, not sound.
    def music_beat():
        music("length")()
        q.evaluate("() => { musicTempo = { bpm: 300, phase: 0, heard: true }; trimStart = 0; trimEnd = 1.85;"
                   " loopCrossfadeMs = 250; setCrossfadeUI(); updateTrimUI(); }")
        q.wait_for_timeout(700)

    # And the Beat door with a beat in three (songs in three): Beats in a bar
    # under Snap to the beat, its 3 lit and its words, "heard by Skribl".
    def music_three():
        music("beat")()
        q.evaluate("() => { musicTempo = { bpm: 300, phase: 0, heard: true, bar: 3 }; trimStart = 0; trimEnd = 1.85;"
                   " loopCrossfadeMs = 250; setCrossfadeUI(); updateTrimUI(); }")
        q.wait_for_timeout(900)

    # And scrolled down at Exact times, with a beat: the timeline's copy under
    # the header (lib/musicdrawer.js), its words and the way back up on the
    # card's paper, over whatever passes under it. Exact times opens under
    # the timeline, so it scrolls away only on a short screen (a small phone
    # held sideways): the screen is made 340px tall for this one, and each
    # surface starts at its form's own size again.
    def music_down():
        w_ = q.viewport_size["width"]
        q.set_viewport_size({"width": w_, "height": 340})
        waits.sized(q, w_, 340)      # (a window this short has no tabs down the side: which way in it has is asked once it has the size)
        waits.settle(q, 300)
        music("exact")()
        q.evaluate("() => { musicTempo = { bpm: 300, phase: 0, heard: true }; trimStart = 0; trimEnd = 1.85;"
                   " loopCrossfadeMs = 250; setCrossfadeUI(); updateTrimUI(); }")
        q.evaluate("() => scrollTo(0, document.documentElement.scrollHeight)")
        q.wait_for_timeout(900)

    # JUST A BORDER (the owner's "Yes to all" to the editors' mock, Nov 16):
    # How it works with its first section open, its tips the wells; and, on
    # Flip, its pages looped (the loop's buttons), playing (its speeds) and
    # moving the artwork (This page / After).
    def tips():
        via(ids["help"], 1500)()
        q.click("#askBrowse"); q.wait_for_timeout(700)
        q.locator("#helpDrawer .accordion-header").first.click(); q.wait_for_timeout(800)

    def stroke():
        bx = q.locator(canvas).bounding_box()
        cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
        q.mouse.move(cx - 60, cy); q.mouse.down()
        for i in range(24):
            q.mouse.move(cx - 60 + i * 5, cy + math.sin(i / 4) * 30)
            q.wait_for_timeout(10)
        q.mouse.up(); q.wait_for_timeout(300)

    def pages():
        for _ in range(2):
            stroke(); q.click("#addcopy"); q.wait_for_timeout(400)

    def a_loop():
        pages(); q.click("#pbLoop"); q.wait_for_timeout(400)
        q.evaluate("() => typeof loopCycle === 'function' && !document.querySelector('.loopchip') && loopCycle()")
        q.wait_for_timeout(500)

    def playing():
        pages(); q.click("#play"); q.wait_for_timeout(900)

    def moving():
        pages(); q.evaluate("() => setTool('artmove')"); q.wait_for_timeout(600)

    # The card on the button and the name tags (lib/learncard.js), which the
    # page only shows to automation that asks (see the context's init script).
    def card():
        q.evaluate("() => window.SkriblLearnCard.open('#penToolBtn')"); q.wait_for_timeout(900)

    def names():
        q.evaluate("() => window.SkriblLearnCard.tags(true)"); q.wait_for_timeout(400)

    # A draft row's ⋯ menu (D3), floated over the sheet's list, on the menu's
    # paper. A stroke first, so there is a draft to save and a row to open.
    # Last, because the stroke stays in the autosave for any state after it.
    def drafts_menu():
        bx = q.locator(canvas).bounding_box()
        cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
        q.mouse.move(cx - 40, cy); q.mouse.down()
        for i in range(20):
            q.mouse.move(cx - 40 + i * 4, cy + math.sin(i / 4) * 30)
        q.mouse.up(); q.wait_for_timeout(400)
        q.evaluate("() => { if (window.SkriblName) SkriblName.set('A row to read'); return SkriblSavedDrafts.save(); }")
        q.wait_for_timeout(600)
        via("openCloudDraftItem")()
        q.locator("#savedDraftsSheet .sdrafts-row .draft-more").first.click(timeout=5000)
        q.wait_for_timeout(300)

    # Your drafts with three of them, nothing open over the list: its rows are
    # one card (the owner's "B, equal lines", Nov 14), read as the menu's list
    # is. Each saved after forget(), so each is a draft of its own; after the
    # row's menu, so the stroke kept in the autosave changes nothing before it.
    def drafts_saved():
        bx = q.locator(canvas).bounding_box()
        cx, cy = bx["x"] + bx["width"] / 2, bx["y"] + bx["height"] / 2
        q.mouse.move(cx - 40, cy + 40); q.mouse.down()
        for i in range(20):
            q.mouse.move(cx - 40 + i * 4, cy + 40 + math.sin(i / 4) * 30)
        q.mouse.up(); q.wait_for_timeout(400)
        # THREE, AS IT SAYS: what the walk's earlier sheets saved goes first.
        # A row's menu left "A row to read" behind, so this sheet held four;
        # four fitted a desk's sheet by a few pixels, and when the buttons
        # took the page's font (7px taller) the fourth's middle went under
        # the sheet's fold, where ONE CARD read the page behind it. A list
        # too long for its sheet scrolls, as it should; this scene is three.
        q.evaluate("""async () => { try { for (const d of (await SkriblSavedDrafts.list()) || [])
            if (d && d.id) await SkriblSavedDrafts.remove(d.id); } catch (e) {}
          for (const n of ['A row to read', 'Another to read', 'A third to read']) {
          SkriblSavedDrafts.forget(); if (window.SkriblName) SkriblName.set(n); await SkriblSavedDrafts.save(); } }""")
        q.wait_for_timeout(600)
        via("openCloudDraftItem")()

    return ((("the menu", menu, m), ("New", page("new"), m), ("Settings", page("settings"), m),
             ("Your drafts", via("openCloudDraftItem"), "#savedDraftsSheet"),
             ("Export", via(ids["export"]), "#exportSheet"), ("Report a problem", via(ids["report"]), "#reportSheet"),
             ("Post", post, "#postSheet"), ("Post, at its end", post_end, "#postSheet"), ("Post, how it plays", post_plays, "#postSheet"),
             ("Post, wrapped", post_wrapped, "#postSheet"), ("Post, posted", posted, "#postSheet"),
             ("Post, the reason", refused, "#postSheet"),
             ("Ask", via(ids["help"], 1500), "#helpDrawer .help-drawer-inner"),
             ("Ask, its answers", answers, "#helpDrawer .help-drawer-inner"),
             ("Ask, an answer", answer, "#helpDrawer .help-drawer-inner"),
             ("The little book", book, "#bookRoot .bk"), ("Draw along", along, ".da-pill"),
             ("Tune", tune, "#tuneShell"), ("The shape picker", shapes, "#shapePop"),
             ("Text's drawer", text(), "#txSheet"), ("Text's drawer, Speed", text("speed"), "#txSheet"),
             ("The draw drawer", drawer("brush"), "#drawPanel"), ("The draw drawer, Size", drawer("size"), "#drawPanel"),
             ("The draw drawer, Feel", drawer("feel"), "#drawPanel"), ("The draw drawer, Eraser", drawer("eraser"), "#drawPanel"),
             ("Photo, empty", empty("photo"), "#mediaCard"), ("Photo, with a picture", photo, "#mediaCard"),
             ("Music, empty", empty("music"), "#mediaCard"), ("Music", music(None), "#mediaCard"),
             ("Music, with a beat", music_beat, "#mediaCard"),
             ("Music, Length", music("length"), "#mediaCard"), ("Music, Beat", music("beat"), "#mediaCard"),
             ("Music, Beat in three", music_three, "#mediaCard"),
             ("Music, Restart", music("restart"), "#mediaCard"), ("Music, Exact times", music("exact"), "#mediaCard"),
             ("Music, down at Exact times", music_down, "#musicFollow"))
            + (((SHELF[0], stamps(False), "#stampPop"), (SHELF[1], stamps(True), "#stampPop"),
                ("Tune, with Beat", tune_beat, "#tuneShell")) if name == "Flip" else ())
            + (("A button's card", card, ".lc-card"), ("A Show me step", step, ".lc-card"),
               ("Name every button", names, ".lc-tags"),
               ("Your drafts, a row's menu", drafts_menu, "#savedDraftsSheet"),
               ("Your drafts, three saved", drafts_saved, "#savedDraftsSheet"))
            + (("Your video", video, "#exportSheet"),)
            + (("How it works, its tips", tips, "#helpDrawer .help-drawer-inner"),)
            + ((("A loop", a_loop, "#pagebar"), ("Playing", playing, "#flipSpeeds"),
                ("Moving the artwork", moving, "#movebar")) if name == "Flip" else ()))


# CRISP, THE EDITORS (the owner's "All yes", Nov 20, to the crisp mock's B: "the
# Pad and Flip next, the same rule, both together, their buttons' text shadow
# with it"). What a surface PAINTS that is soft (a box or text shadow with more
# than 2.5px of blur, on anything on the screen), and its three tokens as the
# page resolves them: a card's lift, the glass's rim and line, what floats, the
# fill's enamel. Read on every surface this suite opens.
CRISP = r"""() => {
  const layers = v => { if (!v || v === 'none') return []; const parts = []; let depth = 0, cur = '';
    for (const ch of v) { if (ch === '(') depth++; if (ch === ')') depth--; if (ch === ',' && !depth) { parts.push(cur); cur = ''; } else cur += ch; }
    if (cur.trim()) parts.push(cur);
    return parts.map(p => { const col = (p.match(/(?:rgba?|color)\([^)]*\)/) || [''])[0];
      const nums = (col.match(/-?[\d.]+(?:e-?\d+)?/g) || []).map(Number);
      const a = /^rgba\(/.test(col) ? nums[3] : /^color\(/.test(col) ? (col.includes('/') ? nums[nums.length - 1] : 1) : 1;
      const px = (p.replace(col, '').match(/-?[\d.]+px/g) || []).map(parseFloat);
      return [/inset/.test(p) ? 'in' : 'out', px[0] || 0, px[1] || 0, px[2] || 0, px[3] || 0, a]; }).filter(l => l[5] > 0).map(l => l.slice(0, 5)); };
  const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (typeof e.className === 'string' && e.className.trim() ? '.' + e.className.trim().split(/\s+/).slice(0, 2).join('.') : '');
  const soft = [];
  document.querySelectorAll('body *').forEach(e => { const r = e.getBoundingClientRect(); if (!r.width || !r.height || e.closest('[hidden]')) return;
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    const cs = getComputedStyle(e); if (cs.visibility === 'hidden') return;
    let op = 1; for (let n = e; n && n.nodeType === 1; n = n.parentElement) op *= +getComputedStyle(n).opacity; if (op < 0.02) return;
    const vals = [['box', cs.boxShadow]];
    // a text shadow is inherited: counted where it is set, on what has words of its own
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) vals.push(['text', cs.textShadow]);
    for (const pe of ['::before', '::after']) { const ps = getComputedStyle(e, pe); if (ps.content !== 'none') vals.push(['box', ps.boxShadow]); }
    vals.forEach(([kind, v]) => { const ls = layers(v).filter(l => l[3] > 2.5); if (ls.length) soft.push({ el: name(e), kind, layers: ls.map(l => l.slice(0, 5)) }); }); });
  const probe = document.createElement('div'); probe.style.position = 'absolute'; document.body.appendChild(probe);
  const tok = t => { probe.style.boxShadow = 'var(' + t + ')'; const v = layers(getComputedStyle(probe).boxShadow); probe.style.boxShadow = ''; return v; };
  const tokens = { card: tok('--menu-card-drop'), glass: tok('--glass'), floats: tok('--chip-lift'), fill: tok('--fill-drop') };
  // a rule by its own selector, as the sheet declares it, resolved here: for a state this suite does not reach
  // (Record while recording)
  const decl = needle => { let got = null;
    const walk = rules => { for (const r of rules) { if (r.cssRules && r.cssRules.length && !r.selectorText) { walk(r.cssRules); continue; }
      if (r.selectorText && r.selectorText.split(',').some(x => x.trim() === needle) && r.style.getPropertyValue('box-shadow')) got = r.style.getPropertyValue('box-shadow'); } };
    for (const sh of document.styleSheets) { try { walk(sh.cssRules); } catch (e) { /* another origin's */ } }
    if (!got) return null; probe.style.boxShadow = got; const v = layers(getComputedStyle(probe).boxShadow); probe.style.boxShadow = ''; return v; };
  const record = decl('.btn.record.active');
  // FOUR LOOKS' 2 (the owner's "All yes", Nov 22): what each of the last soft shadows wears now, where it shows,
  // and, for those this suite never opens (Leave, Text over a keyboard, Add to Home Screen, the pen's size; Flip's export
  // card and a page's actions), off its rule
  const wear = {};
  ['.sdrafts-sheet', '.help-drawer-inner', '.bk', '.da-pill', '.lc-card', '.lc-banner', '.draft-acts', '.tx-drag', '.addtake-pill',
   '.post-jump', '.skribl-tip', '.lc-phone video', '.tab-dot'].forEach(sel => {
    const e = [...document.querySelectorAll(sel)].find(x => x.getClientRects().length && !x.closest('[hidden]'));
    if (e) wear[sel] = layers(getComputedStyle(e).boxShadow); });
  const ruled = {};
  ['.leave-sheet', '.tx-drawer.typing', '.hs-steps', '.hs-banner', '.swoosh-readout', '.flip-export-card', '.pageops-menu']
    .forEach(n => { ruled[n] = decl(n); });
  probe.remove();
  const of = sel => { const e = [...document.querySelectorAll(sel)].find(x => x.getClientRects().length && !x.closest('[hidden]')); if (!e) return null;
    const cs = getComputedStyle(e); return { box: layers(cs.boxShadow), text: cs.textShadow, off: !!e.disabled || e.getAttribute('aria-disabled') === 'true' }; };
  return { soft, tokens, record, wear, ruled, post: of('#postBtn'), submit: of('.post-submit:not(.post-watch)'), sheet: of('.menu-sheet'), strip: of('.strip-wrap'),
           card: of('.menu-list, .menu-tile') }; }"""

census = {}
crisp = {}     # (editor, scheme, device, surface): what it paints that is soft, and the three tokens
onecard = {}   # (editor, scheme, device, surface): its lists of choices (ONE CARD)
typeset = {}   # (editor, scheme, device): every drawer's words, cuts and knobs
justb = {}     # (editor, scheme, device, surface): JUST A BORDER's roles, each fill against its ground
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, route, btn, canvas, ids in EDITORS:
        print(f"\n{name.upper()}")
        for scheme in SCHEMES:
            for dev, opts in (("phone", PHONE), ("desk", DESK)):
                c = b.new_context(color_scheme=scheme, **opts)
                c.add_init_script("window.__skriblLearnForce = true;"
                                  "try { localStorage.setItem('skribl.learncard.note.v1', '1'); } catch (e) {}")
                q = c.new_page()
                for label, opener, root in surfaces(name, ids, q, canvas, btn):
                    if ONLY and label not in ONLY:
                        continue
                    if dev == "phone" and label in DESK_ONLY:
                        continue
                    where = f"{name}, {scheme}, {dev}: {label}"
                    try:
                        # THE POINTER RESTS ON THE CANVAS while the next page
                        # loads (the screen's middle is the canvas on both
                        # editors, phone and desk). The last sheet's click left
                        # it over a dock button, and a fresh page's hover there
                        # opens that button's card about a second in
                        # (lib/learncard.js rests, which this suite turns on).
                        # On a phone the card rises over the canvas, and beside
                        # other suites the Post opener's stroke landed on it.
                        q.set_viewport_size(opts["viewport"])
                        q.mouse.move(opts["viewport"]["width"] / 2, opts["viewport"]["height"] / 2)
                        browsing.goto(q, BASE, route)
                        q.wait_for_timeout(700)
                        q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
                        opener()
                        q.evaluate("() => document.activeElement && document.activeElement.blur()")
                        words, low = measure(q, root, opts.get("device_scale_factor", 1))
                        painted.append((scheme, q.evaluate(PAINTED_THEME)))
                    except Exception as e:
                        check(f"{where} opened and was read", False, repr(e)[:320])
                        continue
                    if words is None:
                        check(f"{where} opened and was read", False, f"no {root}")
                        continue
                    check(f"{where}: every word clears AA on what is painted behind it ({len(words)} read)",
                          bool(words) and not low, "; ".join(low[:6]) + (f" (+{len(low) - 6} more)" if len(low) > 6 else ""))
                    try:
                        justb[(name, scheme, dev, label)] = q.evaluate(JUST_ROLES)
                    except Exception as e:  # noqa: BLE001 -- an unread surface reads as a low row, never a stop
                        justb[(name, scheme, dev, label)] = {"(unread)": [{"apart": 0, "shadow": repr(e)[:120], "border": ""}]}
                    try:
                        crisp[(name, scheme, dev, label)] = q.evaluate(CRISP)
                    except Exception as e:  # noqa: BLE001 -- an unread surface is the row's red, never a stop
                        crisp[(name, scheme, dev, label)] = {"unread": repr(e)[:120]}
                    if label in ("New", "Your drafts", "Post, at its end"):
                        # BIG WORDS ON THE PURPLE (owner, after v324, B): the big
                        # purple buttons carry large words, 19px bold. Post's
                        # are read at the sheet's end, where the button is.
                        _fw = [w for w in words if w.get("fill")]
                        check(f"{where}: the big purple button's words are large (bold, 18.66px and up)",
                              bool(_fw) and all(w["px"] >= 18.66 and w["w"] >= 700 for w in _fw),
                              "; ".join(f'"{w["text"]}" {w["px"]}px {w["w"]}' for w in _fw[:4]) or "no words on the purple")
                    if dev == "phone":
                        _s7 = list(dict.fromkeys(SHORT7))
                        check(f"{where}: every word off the brand purple reads 7:1 (two inks)",
                              bool(words) and not _s7, "; ".join(_s7[:6]) + (f" (+{len(_s7) - 6} more)" if len(_s7) > 6 else ""))
                    if dev == "phone":
                        census[(name, scheme, label)] = q.evaluate(CENSUS, root)
                    if label in ONECARD:
                        try:
                            onecard[(name, scheme, dev, label)] = read_cards(q, root, opts.get("device_scale_factor", 1))
                        except Exception as e:
                            onecard[(name, scheme, dev, label)] = {"stopped": repr(e)[:240]}
                    if label in DRAWERS:
                        tp = q.evaluate(TYPE, root)
                        agg = typeset.setdefault((name, scheme, dev), {"read": 0, "words": [], "cut": [], "alone": [], "knobs": []})
                        agg["read"] += 1
                        agg["words"] += [dict(w, where=label) for w in tp["words"]]
                        agg["cut"] += [f"{label}: {c}" for c in tp["cut"]]
                        agg["alone"] += [f"{label}: {c}" for c in tp["alone"]]
                        agg["knobs"] += [dict(k, where=label) for k in tp["knobs"]]
                c.close()
    b.close()

# THE DRAWERS' TYPE (the owner, of the type mock's B: "all yes"): every word
# in a dock drawer, Tune and the shape picker a size nearer the menu's 16 over
# 14, the smallest 12 where it was 11, in whole pixels; nothing a size up is
# cut off at a side, on a phone or a desk (the name over the timeline and the
# line under a song's name wrap now), and what wraps is balanced, so no last
# line is a word left alone; and the shape picker's labels end
# before their sliders, which start and end together, with the reading inside
# the row.
print("\nTHE DRAWERS' TYPE")
for (name, scheme, dev), agg in sorted(typeset.items()):
    where = f"{name}, {scheme}, {dev}"
    drawn = sum(1 for d in DRAWERS if name == "Flip" or d not in FLIP_ONLY)
    off = sorted({f'{w["where"]}: {w["name"]} "{w["text"]}" {w["px"]:g}px' for w in agg["words"]
                  if not (12 <= w["px"] <= 16 and w["px"] == round(w["px"]))})
    check(f"{where}: every word in the dock's drawers, Tune and the shape picker is 12 to 16px, in whole pixels "
          f"({len(agg['words'])} read in {agg['read']})",
          len(agg["words"]) >= (1 if ONLY else 150) and not off, "; ".join(off[:8]) + (f" (+{len(off) - 8} more)" if len(off) > 8 else ""))
    check(f"{where}: and none of them is cut off at a side ({agg['read']} read)",
          agg["read"] >= (1 if ONLY else drawn) and not agg["cut"], "; ".join(agg["cut"][:6]))
    check(f"{where}: and where they wrap, no last line is a word left alone (a third of the line above, or more)",
          agg["read"] >= (1 if ONLY else drawn) and not agg["alone"], "; ".join(agg["alone"][:6]))
    said = lambda kn: "; ".join(f'{k["label"]} ends {k["ends"]:.1f}, slider {k["slider"][0]:.1f}-{k["slider"][1]:.1f}, '
                                f'"{k["out"]}" inside {k["outIn"]}' for k in kn) or "no knobs read"
    if not ONLY or "The shape picker" in ONLY:
        kn = [k for k in agg["knobs"] if k["where"] == "The shape picker"]
        check(f"{where}: the shape picker's Sides and Rounding end before their sliders, the sliders start and end together, "
              f"and each reading is inside its row",
              [k["label"] for k in kn] == ["Sides", "Rounding"] and all(k["ends"] <= k["slider"][0] + 0.5 and k["outIn"] for k in kn)
              and abs(kn[0]["slider"][0] - kn[1]["slider"][0]) <= 0.5 and abs(kn[0]["slider"][1] - kn[1]["slider"][1]) <= 0.5,
              said(kn))
    # The stamp shelf's Size is the same knob row; it shows once there are
    # stamps (Flip only).
    if name == "Flip" and (not ONLY or SHELF[1] in ONLY):
        kn = [k for k in agg["knobs"] if k["where"] in SHELF]
        check(f"{where}: the stamp shelf's Size ends before its slider, and its reading is inside its row",
              bool(kn) and all(k["label"] == "Size" and k["ends"] <= k["slider"][0] + 0.5 and k["outIn"] for k in kn), said(kn))

# THE DRAWER'S EDGE SHOWS (owner, after v324: "I can't really see the edges
# of the drawer"). The page's pixel just outside a drawer's left edge, against
# the strongest of the five columns across its box's edge there (its ring lies
# outside the box since the edges' part three, its first columns inside): the dock's glass
# measured 1.01:1 in light, no edge at all; the menu's card line is 1.53 in
# light and 1.29 in dark. At the phone's 2x, the draw drawer and the photo card.
print("\nTHE DRAWERS' EDGE")
with sync_playwright() as p:
    b = p.chromium.launch()
    for name, route, btn, canvas, ids in EDITORS:
        for scheme in SCHEMES:
            c = b.new_context(color_scheme=scheme, **PHONE)
            q = c.new_page()
            for what, root in (("draw", "#drawPanel"), ("photo", "#mediaCard")):
                if ONLY and "edge" not in ONLY:
                    continue
                browsing.goto(q, BASE, route); q.wait_for_timeout(700)
                q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
                browsing.pad_drawer(q, what); q.wait_for_timeout(700)
                r = q.evaluate("(s) => { const b = document.querySelector(s).getBoundingClientRect(); return [b.left, b.top, b.height]; }", root)
                im = Image.open(io.BytesIO(q.screenshot())).convert("RGB")
                X, Y = round(r[0] * 2), round((r[1] + min(r[2], 120) / 2) * 2)
                page = im.getpixel((X - 8, Y))
                rim = max((im.getpixel((X + k, Y)) for k in range(-2, 3)), key=lambda px: abs(lum(px) - lum(page)))
                check(f"{name}, {scheme}: the {what} drawer's edge shows against the page (1.25:1 or more)",
                      ratio(rim, page) >= 1.25, f"page {page} edge {rim} {ratio(rim, page):.2f}")
            c.close()
    b.close()

# THE SHEETS' EDGES, ONE SCREEN PIXEL (the owner's "all yes" to "The edges",
# B, Nov 15; the edges' part three). A card or a control on the menu's paper,
# and a drawer's paper on the page, is edged by the thinnest line the screen
# draws: read off the paint at a phone's 3x, across each one's left side at
# its middle, the screen pixels that stand 1.15:1 apart from both what is
# outside and what is inside are one (part two's measure, verify_socialposts
# 17). A 1px border is three. And the two inks the rings wear are the card's
# line laid over the card and over the paper, as the page resolves
# --menu-card-line and the grounds: their lilac is written twice in
# styles.css, and this holds the second to the first.
print("\nTHE SHEETS' EDGES")
EDGED = (("the menu", (".menu-list", ".menu-tile")), ("Export", (".export-list", ".export-nameinput")),
         ("Your drafts", (".sdrafts-files",)), ("The draw drawer", ("#drawPanel", ".eyedropper-btn")))
INKS = r"""() => { const p = document.createElement('i'); document.body.appendChild(p);
  const c = (v) => { p.style.color = v; return getComputedStyle(p).color; };
  const out = { line: c('var(--menu-card-line)'), card: c('var(--menu-card)'), paper: c('var(--menu-paper)'),
                cardEdge: c('var(--menu-card-edge)'), paperEdge: c('var(--menu-paper-edge)') };
  p.remove(); return out; }"""


def _rgba(v):
    inner = v[v.index("(") + 1:v.index(")")]
    if v.startswith("color("):          # color(srgb r g b [/ a]), each 0 to 1
        n = [float(x) for x in inner.split(None, 1)[1].replace("/", " ").split()]
        n = [n_ * 255 for n_ in n[:3]] + n[3:]
    else:
        n = [float(x) for x in inner.replace(",", " ").replace("/", " ").split()]
    return n[:3], (n[3] if len(n) > 3 else 1.0)


def _laid(line, ground):
    (lc, la), (gc, _) = _rgba(line), _rgba(ground)
    return [la * lc[i] + (1 - la) * gc[i] for i in range(3)]


def _band(im, pts, out, inside):
    return [im.getpixel(p_) for p_ in pts if ratio(im.getpixel(p_), out) >= 1.15 and ratio(im.getpixel(p_), inside) >= 1.15]


if not ONLY or "edges" in ONLY:
    widths, inks = {}, {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name, route, btn, canvas, ids in EDITORS:
            for scheme in SCHEMES:
                c = b.new_context(color_scheme=scheme, **dict(PHONE, device_scale_factor=3))
                c.add_init_script("try { localStorage.setItem('skribl.learncard.note.v1', '1'); } catch (e) {}")
                q = c.new_page()
                for label, opener, root in surfaces(name, ids, q, canvas, btn):
                    sels = dict(EDGED).get(label)
                    if not sels:
                        continue
                    try:
                        q.mouse.move(PHONE["viewport"]["width"] / 2, PHONE["viewport"]["height"] / 2)
                        browsing.goto(q, BASE, route); q.wait_for_timeout(700)
                        q.evaluate("() => window.SkriblHints && window.SkriblHints.hide()")
                        opener()
                        q.evaluate("() => document.activeElement && document.activeElement.blur()")
                        q.wait_for_timeout(300)
                        if label == "the menu":
                            inks[(name, scheme)] = q.evaluate(INKS)
                        im = Image.open(io.BytesIO(q.screenshot())).convert("RGB")
                        for sel in sels:
                            r = q.evaluate("(s) => { const e = [...document.querySelectorAll(s)].find(x => x.getClientRects().length);"
                                           " if (!e) return null; const b = e.getBoundingClientRect(); return [b.left, b.top, b.width, b.height]; }", sel)
                            if not r:
                                widths[(name, scheme, sel)] = None
                                continue
                            x, y = round(r[0] * 3), round((r[1] + r[3] / 2) * 3)
                            out, inside = im.getpixel((x - 9, y)), im.getpixel((x + 12, y))
                            got = _band(im, [(i, y) for i in range(x - 6, x + 8)], out, inside)
                            widths[(name, scheme, sel)] = {"n": len(got), "px": got[:3], "out": out, "in": inside}
                    except Exception as e:
                        widths[(name, scheme, label)] = {"stopped": repr(e)[:160]}
                c.close()
        b.close()
    want = len(EDITORS) * len(SCHEMES) * sum(len(v) for _, v in EDGED)
    check(f"a card's edge on the editors' sheets is one screen pixel at 3x, {THEMES}, Pad and Flip: the menu's list "
          f"and a tile, Export's formats and its name, Your drafts' As a file, the draw drawer's paper on the page and a "
          f"button on it ({len(widths)} read)",
          len(widths) == want and all(v and v.get("n") == 1 for v in widths.values()),
          "; ".join(f"{n} {s_} {sel}: {v and v.get('n', v)}" for (n, s_, sel), v in sorted(widths.items())
                    if not (v and v.get("n") == 1))[:900] or json.dumps({" ".join(k): v and v.get("n") for k, v in widths.items()})[:400])
    off = []
    for (n, s_), t in sorted(inks.items()):
        for ring, ground in (("cardEdge", "card"), ("paperEdge", "paper")):
            want_px, got_px = _laid(t["line"], t[ground]), _rgba(t[ring])[0]
            if max(abs(a - b_) for a, b_ in zip(want_px, got_px)) > 1.0:
                off.append(f"{n} {s_} {ring}: {t[ring]} where the line over the {ground} is {[round(v, 1) for v in want_px]}")
    check(f"...and its ink is the card's line laid over the card (or, for a drawer's paper, over the paper), as the page "
          f"resolves them ({len(inks) * 2} read)",
          len(inks) == len(EDITORS) * len(SCHEMES) and not off, "; ".join(off) or json.dumps({" ".join(k): v for k, v in inks.items()})[:300])

# A LIST OF CHOICES IS ONE CARD (the owner's "B, equal lines", Nov 14: "Do we
# need everything to be in a pill?"), on the editors' sheets as on the menu:
# the menu's own list, Export's formats, Your drafts and As a file, and Ask's
# People often ask. Each the menu's white card, its lilac edge and its drop,
# 16 round; its rows on it with nothing of their own behind them (How it works
# keeps its tint), as wide as the card's inside and touching, the menu's rule
# between two that show, and each what is painted at its middle; the card's
# white in every row's margin, off the screen; and a key's ring on a row drawn
# inside it, its four sides painted. Pad and Flip, phone and desk, light and dark.
print("\nONE CARD")


def _rgb(s):
    n = [float(x) for x in s[s.index("(") + 1:s.index(")")].replace(",", " ").replace("/", " ").split()][:3]
    return tuple(round(v) for v in n)


def thin_ok(row, colour):
    """The line over a row of a card, Apple's way (the owner's "Apple's thin
    line", Nov 14): its own thin line and no top border, in --row-line, from
    where the row's words start (to the pixel) to the row's own inside edge
    (its right padding; 14px for a row with none), one screen pixel tall at
    the screen's own scale."""
    line = row.get("line")
    end = row.get("end") or 14
    return (isinstance(line, dict) and line["color"] == colour and row.get("words_at") is not None
            and abs(line["from"] - row["words_at"]) <= 1 and abs(line["to"] - end) <= 0.5 and abs(line["px"] - 1) <= 0.05)


def _near(px, want, tol):
    return all(abs(a - b) <= tol for a, b in zip(px[:3], want))


if not ONLY or set(ONECARD) & set(ONLY):
    bad_card, bad_paint, bad_ring, kinds, rings_read = [], [], [], set(), 0
    for key, got in sorted(onecard.items()):
        tag = " ".join(key)
        if not got or got.get("stopped") or not got["lists"]:
            bad_card.append(f"{tag}: {got and got.get('stopped') or 'no lists'}")
            continue
        tok = got["tok"]
        for L in got["lists"]:
            kinds.add(L["kind"])
            rows = L["rows"]
            if not (L["bg"] == tok["card"] and L["edge"] == "1px solid rgba(0, 0, 0, 0)" and L["ring"]
                    and L["ring"]["color"] == tok["edge"] and abs(L["ring"]["px"] - 1) <= 0.05 and L["r"] == "16px"
                    and L["foot"] == "16px" and L["drop"].endswith(tok["drop"]) and rows
                    and all((r["tinted"] or r["own"] == "rgba(0, 0, 0, 0)") and r["painted"]
                            and abs(r["l"] - L["l"]) <= 0.5 and abs(r["r"] - L["r_"]) <= 0.5 for r in rows)
                    and rows[0]["line"] == "none"
                    and all(abs(r["gap"]) <= 0.5 and thin_ok(r, L["rowline"]) for r in rows[1:])):
                bad_card.append(f"{tag} {L['kind']}: card {L['bg']} edge {L['edge']} ring {L['ring']} {L['r']}/{L['foot']} drop {L['drop'][:40]};"
                                f" rows " + "; ".join(f"{r['name']} own {r['own']} gap {r['gap']} line {r['line']} painted {r['painted']}"
                                                      for r in rows))
            if not (L["margins"] and all(_near(px, _rgb(tok["card"]), 4) for px in L["margins"])):
                bad_paint.append(f"{tag} {L['kind']}: {L['margins']} (card {tok['card']})")
        for i, fr in enumerate(got.get("rings", [])):
            if fr is None:
                continue
            rings_read += 1
            if not (fr["fv"] and fr["style"] != "none" and len(fr.get("sides", [])) == 4
                    and all(_near(px, _rgb(fr["ring"]), 40) for px in fr["sides"])):
                bad_ring.append(f"{tag} list {i}: {fr}")
    want = len(EDITORS) * len(SCHEMES) * 2 * len([s for s in ONECARD if not ONLY or s in ONLY])
    check(f"a list of choices on the editors' sheets is ONE CARD, as the menu's own list draws it: the menu's white card,"
          f" its lilac edge (one screen pixel, the line laid over the card, outside a transparent border) and drop, 16 round; its rows on it with nothing of their own behind them (How it works keeps"
          f" its tint), as wide as the card's inside and touching, the menu's rule between two that show, each what is"
          f" painted at its middle: the menu's list, Export's formats, Your drafts and As a file, Ask's People often ask"
          f" ({len(onecard)} sheets read, Pad and Flip, phone and desk, {THEMES})",
          len(onecard) == want and not bad_card
          and (bool(ONLY) or kinds == {"menu-list", "export-list", "sdrafts-card", "sdrafts-files", "ask-list"}),
          "; ".join(bad_card)[:1500] or f"{len(onecard)} of {want} read; lists {sorted(kinds)}")
    check("and what is painted says the same: the card's own white 4px inside its edge at every row's middle, off the"
          " screen", len(onecard) == want and not bad_paint, "; ".join(bad_paint)[:1200])
    check(f"a key's ring on a row in one card is drawn inside the row, so the card's edge never cuts it: its four sides"
          f" painted in the ring's colour inside the row, in its two-pixel band ({rings_read} read)",
          rings_read >= (1 if ONLY else len(onecard)) and not bad_ring, "; ".join(bad_ring)[:1200])


# CONSISTENCY, asserted where the answer is already decided: Pad and Flip
# wear the same sheet and the same cards (one product, two editors: any
# difference is drift), and every sheet the menu opens is the menu's paper.
print("\nCONSISTENCY")
for scheme in SCHEMES:
    labels = sorted({k[2] for k in census if k[1] == scheme})
    for label in labels:
        pad, flip = census.get(("Pad", scheme, label)), census.get(("Flip", scheme, label))
        if not (pad and flip):
            continue
        diff = [f"sheet: {pad['sheet']} vs {flip['sheet']}"] if pad["sheet"] != flip["sheet"] else []
        diff += [f"{k}: {pad['cards'][k]} vs {flip['cards'][k]}" for k in pad["cards"]
                 if k in flip["cards"] and pad["cards"][k] != flip["cards"][k]]
        check(f"{scheme}: {label} looks the same on Pad and Flip", not diff, "; ".join(diff)[:300])
    grounds = {(n, label): census[(n, scheme, label)]["sheet"]["bg"] for (n, sc, label) in census
               if sc == scheme and label in PAPER and census[(n, sc, label)]}
    check(f"{scheme}: every sheet the menu opens is one paper ({len(grounds)} read)",
          len(grounds) >= (2 if ONLY else 22) and len(set(grounds.values())) == 1,
          "; ".join(f"{n} {l}: {g}" for (n, l), g in sorted(grounds.items())))

    # ONE LOOK ON THE PAPER (owner, after v324: the sheets mock, "All yes").
    # Every pick-one track on the menu's sheets (the Pad | Flip switch, New's
    # shapes, Theme, Tips, Canvas) and Export's options are the menu's white
    # card, the colour of the tiles; and each kind of thing has one corner:
    # a sheet 22, a card 16, a button or field 12. Export's options are one
    # card since the owner's "B, equal lines" (Nov 14): the card is read
    # (.export-list), its rows have nothing of their own (ONE CARD, above).
    tile = ((census.get(("Pad", scheme, "the menu")) or {}).get("cards", {}).get(".menu-tile") or {}).get("bg")
    # Post's fields and its checkbox, Tune's round buttons and Hear the
    # restart joined this list with the drawers' census (after #630): they
    # were the page's grey, or a grey fill inside the lilac edge.
    # And the stamp shelf's cells, their × and its way out (with the shelf).
    # The fine-tune step on Exact times' card is not on the paper: since Just
    # a Border (Nov 16) it wears the second button's tint, read below with the
    # roles, and so does Hear the restart on its door's card: its edge stays
    # the tiles'.
    CARDLIKE = (".seg:not(.mt-step-seg)", ".export-list", ".smooth-seg", ".media-tabs", ".photo-fit-group", ".reposition-btn",
                ".clear-drawer-btn", ".edge-controls", ".dp-tile", ".dp-panel",
                ".loop-btn.subtle", ".onion-tint:not(.active)", ".post-input", ".post-check-box",
                '.stamp-btn:not([aria-pressed="true"])', ".stamp-del", ".stamp-empty-go")
    cardlike = {(n, l, sel): census[(n, sc, l)]["cards"][sel]["bg"] for (n, sc, l) in census
                for sel in CARDLIKE if sel != ".loop-btn.subtle"
                if sc == scheme and l in ("the menu", "New", "Settings", "Export", "Post") + DRAWERS and census[(n, sc, l)]
                and sel in census[(n, sc, l)]["cards"]}
    check(f"{scheme}: every choice on the menu's sheets and in the dock's drawers, Export's options and Post's fields, "
          f"is a white card like the menu's tiles ({len(cardlike)} read)",
          bool(tile) and len(cardlike) >= (1 if ONLY else 20) and set(cardlike.values()) == {tile},
          f"tile {tile}; " + "; ".join(f"{n} {l} {sel}: {v}" for (n, l, sel), v in sorted(cardlike.items()) if v != tile))
    # AND ITS EDGE IS THE TILES' LILAC. The white alone let a control keep the
    # page's grey line (Post's fields, Tune's round buttons). Save one: the
    # gallery's tick box (owner, after v330: "The little box is almost
    # invisible until checked"; of the mock's A1, "I like your ideas"). The
    # lilac line was why, 1.40:1 against the light sheet and 1.38:1 against
    # the dark; its edge is the sheet's secondary ink, held below to 3:1 on
    # the Post sheet's paper rather than to the tiles' line.
    OWN_EDGE = (".post-check-box",)
    rim = ((census.get(("Pad", scheme, "the menu")) or {}).get("cards", {}).get(".menu-tile") or {}).get("edge")
    edged = {(n, l, sel): census[(n, sc, l)]["cards"][sel]["edge"] for (n, sc, l) in census
             for sel in CARDLIKE if sel not in OWN_EDGE
             if sc == scheme and l in ("the menu", "New", "Settings", "Export", "Post") + DRAWERS and census[(n, sc, l)]
             and sel in census[(n, sc, l)]["cards"] and census[(n, sc, l)]["cards"][sel]["edge"] != "none"}
    check(f"{scheme}: and every one with an edge wears the tiles' lilac line ({len(edged)} read)",
          bool(rim) and rim != "none" and len(edged) >= (1 if ONLY else 20) and set(edged.values()) == {rim},
          f"tile {rim}; " + "; ".join(f"{n} {l} {sel}: {v}" for (n, l, sel), v in sorted(edged.items()) if v != rim))
    # The edge laid over the paper, its alpha and all: the tiles' line is lilac
    # at 0.12, and read as its solid lilac the faint box passed.
    def _over(v, g):
        n = [float(x) for x in v[v.index("(") + 1:v.index(")")].replace(",", " ").replace("/", " ").split()]
        a = n[3] if len(n) > 3 else 1.0
        return tuple(a * n[i] + (1 - a) * g[i] for i in range(3))
    boxed = {(n, l): (census[(n, sc, l)]["cards"][".post-check-box"]["edge"], census[(n, sc, l)]["sheet"]["bg"]) for (n, sc, l) in census
             if sc == scheme and l == "Post" and census[(n, sc, l)] and ".post-check-box" in census[(n, sc, l)]["cards"]}
    boxr = {k: round(ratio(_over(e, _over(g, (255, 255, 255))), _over(g, (255, 255, 255))), 2)
            for k, (e, g) in boxed.items() if e != "none" and "(" in e and "(" in g}
    check(f"{scheme}: the gallery's tick box keeps its own edge, at least 3:1 against the Post sheet's paper ({len(boxr)} read)",
          len(boxr) >= (1 if ONLY else 2) and len(boxr) == len(boxed) and all(v >= 3 for v in boxr.values()),
          "; ".join(f"{n} {l}: {boxed[(n, l)][0]} on {boxed[(n, l)][1]} = {v}:1" for (n, l), v in sorted(boxr.items())) or str(boxed))
    # THE RULE BETWEEN ROWS IS THE MENU'S. Tune's rows are a list on the paper,
    # like the menu's own, and were parted by the page's grey hairline. Since
    # the owner's "Apple's thin line" (Nov 14) the menu's is a thin line a
    # row draws (its ::before), and Tune's is the same line.
    rule = ((census.get(("Pad", scheme, "the menu")) or {}).get("cards", {})
            .get(".menu-list > .menu-item:not([hidden]) ~ .menu-item:not([hidden])") or {}).get("line")
    tunes = {n: ((census.get((n, scheme, "Tune")) or {}).get("cards", {}).get(".tune-row + .tune-row") or {}).get("line")
             for n in ("Pad", "Flip") if census.get((n, scheme, "Tune"))}
    if not ONLY or "Tune" in ONLY:
        check(f"{scheme}: Tune's rows are parted by the menu's rule, its thin line ({len(tunes)} read)",
              bool(rule) and rule != "none" and len(tunes) == 2 and set(tunes.values()) == {rule},
              f"the menu's rule {rule}; " + "; ".join(f"{n}: {v}" for n, v in sorted(tunes.items())))
    # ONE SECTION NAME. Tune's name is a section's name in a drawer, set as
    # the music drawer's were (14px since the drawers' type B, 600), not in
    # small capitals, one style on both editors. (The music drawer's own
    # went with More: its four doors are named by their tiles.)
    sect = {(n, l, sel): census[(n, sc, l)]["labels"][sel] for (n, sc, l) in census
            for sel in (".tune-title",)
            if sc == scheme and census[(n, sc, l)] and sel in census[(n, sc, l)].get("labels", {})}
    looks = {(v["px"], v["w"], v["ink"], v["tt"]) for v in sect.values()}
    if not ONLY or "Tune" in ONLY:
        check(f"{scheme}: Tune's name is a drawer's section name, 14px and 600, not in small capitals, one style on both ({len(sect)} read)",
              {n for (n, _, _) in sect} == {e[0] for e in EDITORS} and len(looks) == 1
              and all(v["px"] == "14px" and v["w"] == "600" and v["tt"] == "none" for v in sect.values()),
              "; ".join(f"{n} {l} {sel}: {v['px']} {v['w']} {v['ink']} {v['tt']}" for (n, l, sel), v in sorted(sect.items())))
    # NO SMALL CAPITALS on the menu's sheets or in the dock's drawers: the
    # vibe question (WORKING-AGREEMENTS) named "monospace caps" as the chrome
    # that says inspected, and Tune's name was the last word set that way.
    capped = [f"{n} {l}: {w}" for (n, sc, l), cz in census.items()
              if sc == scheme and l in PAPER + DRAWERS and cz for w in cz.get("caps", [])]
    _read = sum(1 for (n, sc, l), cz in census.items() if sc == scheme and l in PAPER + DRAWERS and cz)
    check(f"{scheme}: no word on the menu's sheets or in the dock's drawers is set in capitals ({_read} read)",
          _read >= (1 if ONLY else 36) and not capped, "; ".join(capped[:8]))
    KIND = {".menu-tile": "16px", ".menu-list": "16px", ".sdrafts-this": "16px", ".sdrafts-files": "16px", ".learn-card": "16px",
            ".ask-tour": "16px", ".ask-best-card": "16px", ".ask-list": "16px", ".help-tip": "16px", ".accordion-header": "16px",
            ".export-list": "16px", ".post-preview": "16px", ".bk-pic": "16px", ".sdrafts-card": "16px",
            ".seg:not(.mt-step-seg)": "12px", ".help-search": "12px", ".ask-go": "12px", ".menu-start": "12px", ".export-nameinput": "12px",
            ".post-input": "12px", ".bk-back": "12px", ".smooth-seg": "12px", ".media-tabs": "12px", ".photo-fit-group": "12px",
            ".reposition-btn": "12px", ".clear-drawer-btn": "12px", ".edge-controls": "12px", ".dp-tile": "16px",
            ".mt-rv": "12px", ".dz-lead": "12px",
            # a stamp is a picture card, as the draw drawer's tiles are; its way out a button
            '.stamp-btn:not([aria-pressed="true"])': "16px", ".stamp-empty-go": "12px"}
    # The dock's drawers and Tune are the menu's paper too (the drawers mock, C).
    paper = (census.get(("Pad", scheme, "the menu")) or {}).get("sheet", {}).get("bg")
    drawers = {(n, l): census[(n, sc, l)]["sheet"]["bg"] for (n, sc, l) in census
               if sc == scheme and l in DRAWERS and census[(n, sc, l)]}
    check(f"{scheme}: every drawer the dock opens, and Tune, is the menu's paper ({len(drawers)} read)",
          bool(paper) and len(drawers) >= (1 if ONLY else 10) and set(drawers.values()) == {paper},
          f"paper {paper}; " + "; ".join(f"{n} {l}: {g}" for (n, l), g in sorted(drawers.items()) if g != paper))
    # AND ITS EDGE IS THE TILES' LILAC LINE, as its cards' is (Tune's top is the
    # header's, so Tune is not read here). The stamp shelf wore the dock's grey.
    # Since the edges' part three the line is a ring outside the drawer, its
    # ink the line laid over the drawer's own paper, as a tile's is laid over
    # its white (THE SHEETS' EDGES holds the two inks to the line): one ink for
    # every drawer, the paper's.
    rims = {(n, l): (census[(n, sc, l)]["sheet"]["edge"], census[(n, sc, l)].get("paperEdge")) for (n, sc, l) in census
            if sc == scheme and l in DRAWERS and not l.startswith("Tune") and census[(n, sc, l)]}
    check(f"{scheme}: and each drawer's edge is the tiles' lilac line, laid over its paper ({len(rims)} read)",
          bool(rim) and rim != "none" and len(rims) >= (1 if ONLY else 10)
          and all(g == pe and g != "none" for g, pe in rims.values()) and len({g for g, _ in rims.values()}) == 1,
          f"tile {rim}; " + "; ".join(f"{n} {l}: {g} (the line over the paper {pe})" for (n, l), (g, pe) in sorted(rims.items()) if g != pe))
    # AND THE ARROW UNDER A POP IS ITS PAPER. It points at the button the pop
    # opened from and is of a piece with it: the shape picker's kept the well's
    # grey when the picker took the paper, on both editors.
    # AND IT WEARS THE PAPER'S EDGE (the owner, Nov 21, of the tray's: "The
    # little V at the bottom disappears with no shadow or border"): the line
    # round the pop runs on round its point, the same ink. The tray's own is
    # verify_tray's, read off the paint where the owner saw it.
    arrows = {(n, l): (census[(n, sc, l)]["arrow"], census[(n, sc, l)]["sheet"]["bg"], census[(n, sc, l)].get("arrowEdge"),
                       census[(n, sc, l)].get("paperEdge"))
              for (n, sc, l) in census if sc == scheme and l in DRAWERS and census[(n, sc, l)] and census[(n, sc, l)].get("arrow")}
    if not ONLY or {"The shape picker", *SHELF} & set(ONLY):
        check(f"{scheme}: and the arrow under a pop is its paper, with the paper's edge along its two lower sides ({len(arrows)} read)",
              len(arrows) >= (1 if ONLY else 4) and all(w == g and e == [pe, pe] and pe not in (None, "none") for w, g, e, pe in arrows.values()),
              "; ".join(f"{n} {l}: arrow {w} on {g}, its edge {e} for {pe}" for (n, l), (w, g, e, pe) in sorted(arrows.items())
                        if w != g or e != [pe, pe]))
    off, seen = [], 0
    for (n, sc, l), cz in census.items():
        if sc != scheme or l not in PAPER + DRAWERS or not cz:
            continue
        seen += 1
        # A sheet is 22; a drawer is a card in the dock, 16 (Tune spans the top, square).
        want = "22px" if l in PAPER else ("0px" if l.startswith("Tune") else "16px")
        if cz["sheet"]["r"] != want:
            off.append(f"{n} {l} sheet {cz['sheet']['r']}")
        off += [f"{n} {l} {sel} {v['r']}" for sel, v in cz["cards"].items() if sel in KIND and v["r"] != KIND[sel]]
    check(f"{scheme}: one corner per kind on the menu's sheets and the dock's drawers: a sheet 22, a drawer or card 16, "
          f"a button or field 12 ({seen} read)",
          seen >= (1 if ONLY else 32) and not off, "; ".join(sorted(set(off)))[:400])
    # THE TIMELINE'S COPY IS A CARD (lib/musicdrawer.js), not a drawer: it
    # hangs from the header over the music drawer, so it wears the menu tile's
    # white and the tiles' lilac line on its sides and foot, and its foot has
    # a card's corner, 16; its top is the header's, square, as Tune's is. It
    # was read with the drawers first, whose paper it is not.
    fws = {n: census[(n, sc, l)]["sheet"] for (n, sc, l) in census
           if sc == scheme and l == "Music, down at Exact times" and census[(n, sc, l)]}
    if not ONLY or "Music, down at Exact times" in ONLY:
        check(f"{scheme}: the timeline's copy is a card: the tiles' white, their lilac line at its sides, a card's 16 at its foot, "
              f"square at the header ({len(fws)} read)",
              bool(tile) and bool(rim) and len(fws) == len(EDITORS)
              and all(f["bg"] == tile and f["side"] == rim and f["foot"] == "16px" and f["r"] == "0px" for f in fws.values()),
              f"tile {tile}, line {rim}; " + "; ".join(f"{n}: {f['bg']}, side {f['side']}, foot {f['foot']}, top {f['r']}" for n, f in sorted(fws.items())))

# JUST A BORDER, THE EDITORS (the owner's "Yes to all" to the editors' mock,
# Nov 16): every role the mock named, wherever this suite opened it, set apart
# from what it sits on by its own fill, 1.08:1 or more (the tint 1.12 to 1.19;
# a white card on the drawers' lilac paper 1.10 and up); a tip a well with no
# line. Every role this suite reaches must be seen, so it cannot pass empty.
# Flip's add buttons and Copy delete key joined after #952: the first stayed
# the grey wash (an older .addcol rule outranked the new one, and no role here
# read them); the second sat lilac on its row's lilac, 1.03:1 in light.
JUST_SEEN = ("a tip", "Make another", "Keep drawing", "Tap the beat", "Hear the restart", "a panel button",
             "Flip's add buttons", "Copy delete key",
             "Flip's loop buttons", "Flip's speeds", "This page / After", "the fine-tune step")
_jrows = [(k, role, r) for k, roles in justb.items() for role, rs in (roles or {}).items() for r in rs]
_jseen = {role for _, role, _ in _jrows}
_jlow = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {role} {r['apart']}:1" for k, role, r in _jrows if r["apart"] < 1.08})
_jline = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {r['shadow'][:40]} / {r['border']}" for k, role, r in _jrows
                 if role == "a tip" and not (r["shadow"] == "none" and r["border"] in ("rgba(0, 0, 0, 0)", "transparent"))})
check(f"just a border, the editors (the owner's \"Yes to all\", Nov 16): every tip, second button and switch the mock "
      f"named, on Pad and Flip, {THEMES}, phone and desk, set apart from what it sits on by its own fill "
      f"(1.08:1 or more), a tip a well with no line ({len(_jrows)} read, every role seen)",
      bool(_jrows) and (bool(ONLY) or set(JUST_SEEN) <= _jseen) and not _jlow and not _jline,
      f"least apart by role {json.dumps({r: min(x['apart'] for _, rr, x in _jrows if rr == r) for r in sorted(_jseen)})}; "
      f"unseen {sorted(set(JUST_SEEN) - _jseen)}; low {_jlow[:6]}; lined {_jline[:3]}")

# NO DINGE (the owner's "All yes", Nov 16): every role above wears one chosen
# colour, solid (a see-through wash took the grey of what it sat on), and reads
# as lilac: OKLCH chroma just under the chosen colours (the second button
# 0.042 light, 0.080 dark; a tip's well 0.026, 0.051) and over every wash they
# replaced (0.031 to 0.034 light, 0.030 to 0.065 dark; 0.015, 0.031). A switched-
# on button keeps its own tint over the solid fill, as a chosen pill does. A
# control on the drawers' paper painted exactly the paper's own card
# (--menu-card, where it sits: Reset adjustments in Photo) is the menu's
# tiles' white card, styles.css's ONE LOOK ON THE PAPER, which the no-dinge
# mock left as it is; anything else it wears, a wash or a grey, is read here.
# (A first version asked it for lilac: the full run opened Photo, which the
# calibration's trimmed copy had not, and called the white card dingy.)
_DFLOOR = {"a tip": (0.02, 0.045)}
_dcard = sorted({f"{role} in {k[3]}" for k, role, r in _jrows if r.get("card")})
_djb = [(k, role, r) for k, role, r in _jrows if not r.get("on") and not r.get("card") and "alpha" in r]
_dingy = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {role} alpha {r['alpha']} chroma {r['chroma']}" for k, role, r in _djb
                 if r["alpha"] < 0.99 or r["chroma"] < _DFLOOR.get(role, (0.038, 0.07))[0 if k[1] == "light" else 1]})
check(f"no dinge (the owner's \"All yes\", Nov 16): every tip, second button and switch above wears one chosen colour,"
      f" solid, and reads as lilac (chroma 0.038 and up, a tip's well 0.02; 0.07 and 0.045 in dark), on Pad and Flip,"
      f" {THEMES}, phone and desk ({len(_djb)} read)",
      bool(_djb) and not _dingy, f"dingy {_dingy[:6]}; the paper's own card, not asked for lilac: {_dcard}")

# CRISP, THE EDITORS: the rows. THREE HEIGHTS, as the site wears them
# (social.css; verify_socialposts 23), value for value: a card on a sheet has
# its edge and ONE LINE under it (in dark a line of light inside its top); a
# glass panel its rim and one close line, 1px/2px; what floats (a toast, a
# chip, a hint) the one true shadow, short and close; the fill is enamel, and
# the white words on it carry no shadow. AND NOTHING THESE SURFACES PAINT IS
# SOFT but what floats, and what the owner kept. The rest (Nov 20: sheets with
# a fall of their own, floating cards, knobs and lights) was the owner's to
# say, and the owner said it (Four Looks' 2, "All yes", Nov 22): a sheet wears
# the menu sheet's rim, what floats the tray's one shadow, a light a rim; a
# knob you drag keeps its tiny shadow, a replay's pen its light. `CRISP_KEPT`
# is what keeps its own, by the thing's own class, and it only shrinks: a thing
# on it that no surface paints soft any more must come off it (the canvas's
# inner shade did, Dec 21: "Is the canvas shadow too strong?"). AND THE PILL'S GROOVE IN THE BAR (Dec 28), whose depth is the
# shade inside it: the owner's pick of eight, and "the slot is deep". (Its slider cast one too until that evening: "it's sticking out and at an angle".) (A desk's tooltip, a hover's on a timer, floats like the rest
# now, so it needs no place of its own.)
print("\nCRISP, THE EDITORS")
CRISP_KEPT = ("mt-tl-grip", "layer-toggle-knob", "mt-rv-dot", "skribl-inline-nib", "sp-groove")
FLOAT = ["out", 0, 12, 22, -12]


def _left(el):
    parts = el.replace("#", ".").split(".")
    return next((c for c in CRISP_KEPT if c in parts), None)


_cread = {k: v for k, v in crisp.items() if "unread" not in v}
_csoft = [(k, x) for k, v in _cread.items() for x in v["soft"]]
_cnew = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {x['el']} {x['kind']} {x['layers']}" for k, x in _csoft
                if not _left(x["el"]) and x["layers"] != [FLOAT]})
_cseen = {_left(x["el"]) for _, x in _csoft if _left(x["el"])}
_cgone = sorted(set(CRISP_KEPT) - _cseen)
check(f"crisp, the editors (the owner's \"All yes\", Nov 20 and Nov 22): on every surface of the Pad and Flip, {THEMES}, "
      f"phone and desk, nothing painted casts a soft shadow (over 2.5px of blur) but what floats, its one close "
      f"shadow, and what the owner kept (a knob's tiny shadow, a replay pen's light, the pill's card in its groove), a list "
      f"that only shrinks ({len(_cread)} surfaces read, {len(_csoft)} soft things, {len(_cseen & set(CRISP_KEPT))} kinds kept)",
      bool(_cread) and len(_cread) == len(crisp) and not _cnew and (bool(ONLY) or not _cgone),
      f"new {_cnew[:6]}; on the list and soft nowhere now {_cgone}; unread {[k for k, v in crisp.items() if 'unread' in v][:3]}")


def _heights(tone, t):
    line = ["out", 0, 1, 0, 0] if tone == "light" else ["in", 0, 1, 0, 0]
    return (t["card"] == [line]
            and len(t["glass"]) == 2 and t["glass"][0][:4] == ["out", 0, 0, 0] and t["glass"][0][4] > 0 and t["glass"][1] == ["out", 0, 1, 2, 0]
            and t["floats"] == [line, FLOAT]
            and t["fill"] == [["in", 0, 1, 0, 0], ["in", 0, -1, 0, 0], ["out", 0, 1, 2, 0]])


_ctok = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {json.dumps(v['tokens'])}" for k, v in _cread.items() if not _heights(k[1], v["tokens"])})
_cworn = [(k, what, got, want) for k, v in _cread.items()
          for what, got, want in (("a menu's sheet", v["sheet"] if k[3] in ("the menu", "New", "Settings") else None, v["tokens"]["glass"]),
                                  ("Flip's page strip", v["strip"], v["tokens"]["glass"]),
                                  ("a menu's card", v["card"] if k[3] in ("the menu", "New", "Settings") else None, None)) if got]
_cwear = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {what} {json.dumps(got['box'])}" for k, what, got, want in _cworn
                 if (want is not None and got["box"] != want) or (want is None and got["box"][1:] != _cread[k]["tokens"]["card"])})
_cwhat = {what for _, what, _, _ in _cworn}
check(f"...three heights, as the site's: a card's lift is its one line (in dark a line of light inside its top), the "
      f"glass its rim and one close line (1px/2px), what floats the one shadow (22px drawn 12px in), the fill enamel; "
      f"a menu's sheet and Flip's page strip wear the glass, and a menu's card its edge and the line "
      f"({len(_cread)} surfaces read, {len(_cworn)} things)",
      bool(_cread) and not _ctok and not _cwear and (bool(ONLY) or len(_cwhat) == 3),
      f"tokens {_ctok[:3]}; worn {_cwear[:4]}; seen {sorted(_cwhat)}; e.g. {json.dumps([[w, g['box']] for _, w, g, _ in _cworn[:3]])[:400]}")
# FOUR LOOKS' 2, THE EDITORS' LAST SOFT SHADOWS (the owner's "All yes", Nov
# 22, to the mock's "after": "one rule each"). A SHEET (one that rises from the
# foot, or opens in the middle) wears the menu sheet's own rim and one close
# line, the glass's, no fall; WHAT FLOATS OVER THE DRAWING its own edge where
# it has one and the tray's one short shadow (--chip-lift), the pops' way; a
# video inside a card its edge alone; the media dot's light a rim of its own
# colour, never a glow. Read as painted where this suite opens it, by the
# tokens the same page resolves; the five it never opens off their own rules.
_GLASS4 = (".sdrafts-sheet", ".help-drawer-inner", ".bk")
_RINGED4 = (".da-pill", ".lc-card", ".lc-banner", ".draft-acts")
_BARE4 = (".tx-drag", ".addtake-pill", ".post-jump", ".skribl-tip")
_RULED4 = {".leave-sheet": "glass", ".tx-drawer.typing": "glass", ".hs-steps": "glass", ".flip-export-card": "glass",
           ".hs-banner": "bare", ".swoosh-readout": "ringed", ".pageops-menu": "bare"}
_FLIPS4 = (".flip-export-card", ".pageops-menu")   # flip.css's own: on the Pad there is no such rule


def _ring4(l):
    return l[:4] == ["out", 0, 0, 0] and l[4] > 0


def _worn4(how, got, t):
    if got is None:
        return False
    if how == "glass":
        return got == t["glass"]
    if how == "ringed":
        return len(got) == len(t["floats"]) + 1 and _ring4(got[0]) and got[1:] == t["floats"]
    if how == "bare":
        return got == t["floats"]
    if how == "edge":
        return len(got) == 1 and _ring4(got[0])
    return any(l == ["out", 0, 0, 0, 0.75] for l in got) and not any(l[3] > 0 for l in got)   # the dot


_HOW4 = {**{x: "glass" for x in _GLASS4}, **{x: "ringed" for x in _RINGED4}, **{x: "bare" for x in _BARE4},
         ".lc-phone video": "edge", ".tab-dot": "dot"}
_w4 = [(k, sel, got) for k, v in _cread.items() for sel, got in v.get("wear", {}).items()]
_w4bad = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {sel} {json.dumps(got)}" for k, sel, got in _w4
                 if not _worn4(_HOW4[sel], got, _cread[k]["tokens"])})
_w4seen = {sel for _, sel, _ in _w4}
_r4bad = sorted({f"{k[0]} {k[1]} {k[2]}: {n} {json.dumps(v['ruled'].get(n))}" for k, v in _cread.items()
                 for n, how in _RULED4.items() if (k[0] == "Flip" or n not in _FLIPS4)
                 and not _worn4(how, v.get("ruled", {}).get(n), v["tokens"])})
_w4need = set(_HOW4) - {".skribl-tip"}   # a desk's tooltip is up or not by where the pointer rests: worn right when read
check(f"...the last soft shadows went (Four Looks' 2, the owner's \"All yes\", Nov 22): a sheet wears the glass's rim and "
      f"one close line (Your drafts, Ask, the little book; off their rules, Leave, Text over the keyboard, Add to Home "
      f"Screen's steps, Flip's export card), what floats over the drawing its edge and the tray's one short shadow (Draw "
      f"along, a button's card, Name every button, a draft's menu, Text's label, Post's pill, the posted picture, a "
      f"desk's tooltip; off their rules, the Home Screen card, the pen's size, Flip's page actions), a video in a card "
      f"its edge alone, the media dot's light a rim of its own colour ({len(_w4)} worn things read on {len(_cread)} surfaces, {len(_RULED4)} rules)",
      bool(_w4) and not _w4bad and not _r4bad and (bool(ONLY) or _w4need <= _w4seen),
      f"worn {_w4bad[:4]}; ruled {_r4bad[:3]}; never seen {sorted(_w4need - _w4seen)}")
_cpost = [(k, v["post"]) for k, v in _cread.items() if v.get("post")] + [(k, v["submit"]) for k, v in _cread.items() if v.get("submit")]
_clit = [(k, g) for k, g in _cpost if not g["off"] and g["box"]]
_cshadowed = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {g['text']}" for k, g in _cpost if g["text"] != "none"})
_cglow = sorted({f"{k[0]} {k[1]} {k[2]}, {k[3]}: {json.dumps(g['box'])}" for k, g in _clit if any(l[3] > 2.5 for l in g["box"])})
_crec = sorted({f"{k[0]} {k[1]} {k[2]}: {json.dumps(v['record'])}" for k, v in _cread.items() if v["record"] != v["tokens"]["fill"]})
check(f"...and Post: its white words carry no shadow, lit or not, and lit it is enamel with no glow, wherever it shows "
      f"({len(_cpost)} read, {len(_clit)} of them lit); Record while recording is declared the same enamel (a state "
      f"this suite does not reach, so read off its rule)",
      bool(_cpost) and (bool(ONLY) or bool(_clit)) and not _cshadowed and not _cglow and not _crec,
      f"a text shadow {_cshadowed[:4]}; a glow {_cglow[:4]}; Record {_crec[:2]}")

# THE HALF READS ITS OWN THEME (TWO HALVES, above): run as
# verify_contrastdark.py it reads dark, as verify_contrast.py light (unless
# CONTRAST_SCHEME asks for more), and every page it read was painted in the
# theme it asked for. Without this row, a dark half that lost its
# CONTRAST_SCHEME would read light again, green, and dark would go unread.
# Which file was run is read off the process's own command line: the dark
# half runs this file through runpy, which renames sys.argv[0] to this file,
# so argv[0] said verify_contrast.py in both halves and the row passed with
# the dark half's CONTRAST_SCHEME line taken out (calibrating it, Dec 5).
_ran = os.path.basename(next((a for a in getattr(sys, "orig_argv", [])[1:] if a.endswith(".py")), sys.argv[0]))
_expect = ("dark",) if _ran == "verify_contrastdark.py" else (SCHEMES if "CONTRAST_SCHEME" in os.environ else ("light",))
_off = sorted({f"asked {a}, painted {t}" for a, t in painted if a != t})
check(f"the half reads its own theme: run as {_ran}, it read {THEMES}, and every page it read was painted in the theme "
      f"it asked for ({len(painted)} read)",
      SCHEMES == _expect and bool(painted) and not _off and {a for a, _ in painted} == set(SCHEMES),
      f"expected {_expect}; read {sorted({a for a, _ in painted})}; {_off[:4]}")

print("\nEach surface's own colours, for reading side by side")
for (name, scheme, label), cz in sorted(census.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
    if not cz:
        continue
    sh = cz["sheet"]
    print(f"  {scheme:5} {label:26} {name:4}  sheet {sh['bg']} blur={sh['blur']} r={sh['r']}")
    for sel, v in cz["cards"].items():
        print(f"  {'':5} {'':26} {'':4}    {sel:15} {v['bg']} edge={v['edge']} r={v['r']}")

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed\n{'=' * 62}")
sys.exit(1 if bad else 0)
