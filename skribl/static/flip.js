// CSRF: echo the token the server issued. Empty when the deployment is
// unauthenticated, in which case no header is sent and nothing changes.
function skriblPostHeaders(){
  const h = {'Content-Type':'application/json'};
  if (window.SKRIBL_CSRF_TOKEN) { h['X-Skribl-CSRF'] = window.SKRIBL_CSRF_TOKEN; }
  return h;
}
/* =============================================================================
   Flip Mode — now speaks the Pad's native data language.
   A frame is { strokes, strokeGroups } in the PAD's exact shape: strokes is a
   FLAT point array ({x, y, color, size, t, erase, start}) and strokeGroups holds
   per-stroke point counts — identical to app.js. The autosave payload is a real
   frame-format Skribl ({schemaVersion:2, playbackMode:'flip', fps, canvasSize,
   frames}), directly consumable by the pad's normalizeSkribl()/loadSkribl().
   That's the marriage: same data, two editors.
   ========================================================================== */
// The palette lives in lib/palette.js and is shared with Pad. It was two
// hand-synchronised lists; the fallback here is only so a missing lib
// leaves you a pen rather than a blank row.
const COLORS = (window.SkriblPalette && window.SkriblPalette.hexes) || ["#7c5cff","#ffffff","#141414"];
const DPR = Math.min(window.devicePixelRatio||1, 2);
// THE PAD'S OWN RATIO, which grows with the canvas (the owner's B, "All yes").
// DPR stays the drawing's own: what a file, a thumbnail and the fill are made
// at. RS is what the pad and the layers it is painted through are made at:
// DPR until the window gives the canvas room past 1:1, then DPR times that
// growth (fitPad), so a page is painted again at the size it shows instead of
// stretched. Never past RS_MAX, what Flip already draws at on a 2x screen: a
// smudged page pays for every pixel on every repaint.
let RS = DPR;
const RS_MAX = 2;
// A layer's side in whole pixels at a ratio (the pad's own by default):
// floored with a hair of slack, since a side that should be 558 can come out
// 557.99999, and a canvas told that is 557, a pixel short of what shows.
function layerPx(n, rs){ return Math.floor(n * (rs || RS) + 1e-6); }
let CW = 0, CH = 0;              // mutable since v110 — set from FLIP_SIZES[0] below
// Canvas presets. The payload has ALWAYS carried canvasSize and the player has
// always honoured it (app.js establishEditorCanvas), so this needed no format
// change at all — Flip was simply hardcoded to one of the sizes it could already
// describe.
// The table moved to lib/canvassizes.js so Pad can read the same one — see that
// file for why the dimensions are derived rather than typed. Kept under the old
// name here so every existing call site (and verify_canvas.py) reads unchanged.
const FLIP_SIZES = window.SkriblCanvasSizes.SIZES;
// The default was a second hardcoded 640x460 that had to agree with the first
// entry of FLIP_SIZES by hand. Once the presets were corrected it agreed with
// nothing, and currentSizeId() reported 'custom' on a fresh canvas.
CW = FLIP_SIZES[0].w; CH = FLIP_SIZES[0].h;
// ...OR THE SHAPE THE PAGE HAS ITS PAPER IN ALREADY (_skribl_fit_early.html, which says it on the paper): the Flip's that is coming back, or the one a new one is begun
// in. It was always the first of them, until Jan 2, and on a phone every canvas, the strip and the page were made in that and then all of them again in their own. What
// comes may be another shape still: applyCanvasSize is asked as it was.
const MAX_CANVAS_EDGE = 4096;
const laidIn = (document.getElementById('pad').getAttribute('data-laid') || '').split('x').map(Number);
if (laidIn.length === 2 && laidIn.every((n) => Number.isInteger(n) && n > 0 && n <= MAX_CANVAS_EDGE)) { CW = laidIn[0]; CH = laidIn[1]; }

const AUTOSAVE_KEY = 'skribl_flip_autosave_v1';
// COMPOSE MODE (v316): Flip opened inside a host's post composer, reached from
// the Pad's ⋯ "Flip Mode" row while composing. Like the Pad's (editor_draft.js
// PAD_DRAFT_OFF) it keeps NO draft of its own (what is not the host's yet is
// kept for what it was opened for: lib/composekeep.js, by the boot below):
// the host holds the animation it was handed,
// and the author's own Flip draft is neither restored into a post nor
// overwritten by one. "Add to post" hands the payload back through
// editor_compose.js and publishes nothing.
const FLIP_COMPOSE = window.SKRIBL_COMPOSE === 'flip';
// WRAP IT AGAIN (lib/rewrap.js) keeps no draft either: the Flip on the pad is
// one already posted, opened to change its wrap, and it must never take the
// place of the author's own Flip draft. FLIP_NO_DRAFT is every draft rule's
// question; FLIP_COMPOSE stays the composer's own.
const FLIP_NO_DRAFT = FLIP_COMPOSE || !!window.SKRIBL_REWRAP || !!window.SKRIBL_REEDIT;

/* Fill's two numbers, named here rather than typed into doFill.
   TOLERANCE is how far from the tapped colour still counts as the same region.
   32 of 255 per channel absorbs the anti-aliased fringe on a drawn line without
   leaking through it; the fringe is what makes a zero-tolerance fill leave a
   halo of un-filled pixels around every stroke it meets.
   There is no row-step knob any more: rows group by their real extent, so a
   flat region costs one run however tall it is and a sloping edge costs one per
   row. Cost follows the PERIMETER rather than the area, which is both cheaper
   on ordinary shapes and exact on diagonals -- a fixed band took the union of
   its rows and drew a perforated line down every slope. */
const FILL_TOLERANCE = 32;

const pad = document.getElementById('pad');
const ctx = pad.getContext('2d');
pad.width = CW*RS; pad.height = CH*RS; ctx.scale(RS,RS);

// Resize every layer that is CW x CH at DPR. Stroke coordinates are deliberately
// NOT rescaled: a drawing keeps its position and size on the page, and a smaller
// canvas simply crops the view rather than silently distorting artwork. The
// strokes themselves are never destroyed, so switching back restores the framing.
function applyCanvasSize(w, h, opts){
  // Review #8: this takes cssWidth/cssHeight straight off a payload, and the old
  // guard was only `> 0`. A crafted or corrupt draft could ask for 30000x30000
  // and we would allocate four canvases that size. Bound it, and require finite
  // numbers — NaN passes every comparison silently.
  // Whole pixels only, mirroring the server rule so an imported local draft and
  // a public payload behave identically. (Review round 4, #6)
  if(!(Number.isInteger(w) && Number.isInteger(h))) return false;
  if(!(w > 0 && h > 0 && w <= MAX_CANVAS_EDGE && h <= MAX_CANVAS_EDGE)) return false;
  if(w === CW && h === CH) return false;
  CW = w; CH = h;
  playBitmaps = null;   // captures are CW x CH composites; a resize orphans them
  const layers = [[pad, ctx], [onionCv, octx], [tmpCv, tctx], [frameCv, fctx],
                  [artCv, actx]];   // the artwork stage resizes with the rest
  for(const pair of layers){
    const cv = pair[0], c = pair[1];
    if(!cv || !c) continue;
    cv.width = layerPx(CW); cv.height = layerPx(CH);
    c.setTransform(RS, 0, 0, RS, 0, 0);        // resizing resets the transform
  }
  dropKept();   // what was kept of the pages is at the old size
  if(!opts || opts.silent !== true){
    sizeStage(); buildStrip(); render(); scheduleSave();
  }
  return true;
}
function currentSizeId(){
  const m = FLIP_SIZES.find(s => s.w === CW && s.h === CH);
  return m ? m.id : 'custom';
}
// The stage's content box — the room the canvas can actually use. The reserve
// IS the stage's CSS padding, read from computed style rather than repeated as
// literals (24/6): those went stale the moment the padding changed, in fitPad,
// in the boot best-fit pick AND in the harness mirrors of both.
function stageAvail(stage){
  const cs = getComputedStyle(stage);
  return { w: stage.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight),
           h: stage.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) };
}
// lib/watchfull.js, attached beside tap-to-pause below. Declared here, above
// fitPad, which asks it first and runs from the first layout on.
let flipFull = null;
// THE LAYERS FOLLOW THE SIZE ON SCREEN, once the page is still: the pad and
// every layer it is painted through are made again at the new ratio and the
// page painted again (render() paints from the pages, never from pixels).
// It waits while a stroke, a replay, a smudge or blur, or a colour pick is
// under way, and for the window to stop changing size, so a dragged window
// edge repaints once, at the end; the size on screen follows the window at
// once and the lines sharpen when it settles. The Pad does the same
// (app.js wantCanvasGrowth).
let _growWant = 1, _growTimer = 0, _grownOnce = false;
function layersGrownTo(g){ return layerPx(CW, DPR*g) === pad.width && layerPx(CH, DPR*g) === pad.height; }
function growLayersNow(g){
  RS = DPR * g;
  for(const [cv, c] of [[pad, ctx], [onionCv, octx], [tmpCv, tctx], [frameCv, fctx], [artCv, actx]]){
    cv.width = layerPx(CW); cv.height = layerPx(CH);
    c.setTransform(RS, 0, 0, RS, 0, 0);
  }
  playBitmaps = null; underCache = null; _liveCache = null;   // made at the old ratio
  dropKept();
  render();
  fitPad();   // and the pad takes the layers' own size (below)
}
function growWhenStill(){
  clearTimeout(_growTimer); _growTimer = 0;
  if(layersGrownTo(_growWant)) return;
  if(drawing || playing || picking || _fieldIdx >= 0 || pinching){ _growTimer = setTimeout(growWhenStill, 250); return; }
  _grownOnce = true;
  growLayersNow(_growWant);
}
// Asked by every fit; through a timer even the first time, which runs while
// this file is still loading, before the state growWhenStill() reads exists.
function wantGrow(g){
  _growWant = g;
  clearTimeout(_growTimer); _growTimer = 0;
  if(layersGrownTo(g)) return;
  _growTimer = setTimeout(growWhenStill, _grownOnce ? 150 : 0);
}
function fitPad(){
  if(flipFull && flipFull.isOn()){ flipFullFit(true); return; }
  const stage = document.querySelector('.flip-stage');
  // The stage reaches past the column on a wide window (lib/chromefit.js),
  // and that is the room measured below.
  if(window.SkriblChromeFit && window.SkriblChromeFit.span) window.SkriblChromeFit.span(stage);
  const avail = stageAvail(stage);
  const availW = avail.w, availH = avail.h;
  // Not capped at 1 any more. It was, because the backing store was CW x CH
  // x DPR and any scale above 1 stretched a fixed bitmap and softened every
  // line (at 1.10 on a 1000px window Flip's strokes were ~10% blurrier than
  // the same drawing in Pad, which clamped at 1 too). Now the layers grow
  // with the scale (above), up to RS_MAX, so past 1:1 the page is painted
  // again at the size it shows.
  const scale = Math.max(0.1, Math.min(availW/CW, availH/CH));
  // PAST 1:1 THE DRAWING SHOWS INSIDE THE PAD'S FRAME (its border), so that
  // is the room the layers grow to, the frame outside it. Grown to the
  // frame's outside, the layers were squeezed 4px into its inside and the
  // screen resampled every line: a 1px line came out two, at half.
  const fr = parseFloat(getComputedStyle(pad).borderLeftWidth) || 0;
  const inner = Math.min((availW - 2*fr)/CW, (availH - 2*fr)/CH);
  const g = Math.max(1, Math.min(inner, RS_MAX / DPR));
  wantGrow(g);
  if(g > 1){
    // The drawing's size at once as the window moves; once the layers are
    // made at it, their own size, so the screen shows them pixel for pixel
    // (up to the page's 1/64px, so a 1.25x screen gets the whole pixel too).
    const own = g === inner && layersGrownTo(g);
    const css = (px) => Math.ceil(px / DPR * 64) / 64;
    pad.style.width = ((own ? css(pad.width) : Math.round(CW*inner)) + 2*fr)+'px';
    pad.style.height = ((own ? css(pad.height) : Math.round(CH*inner)) + 2*fr)+'px';
  } else {
    pad.style.width = Math.round(CW*scale)+'px';
    pad.style.height = Math.round(CH*scale)+'px';
  }
  if(gridOn()) syncGrid();
  layGrainOver();   // the paper's shadow on the pad's new box
  if(ZoomView && ZoomView.isZoomed()) ZoomView.reclamp();
  // The dot moves with the canvas in the same frame (Play hides the strip,
  // and the canvas grows a frame later: the dot sat 10px off for that frame).
  if(flipNib && !flipNib.hidden && flipNibLast) revealNib(flipNibLast[0], flipNibLast[1]);
}
// Give the canvas stage a stable height = viewport minus the fixed chrome (header,
// toolbar, chip, strip). Drawers live in .flip-drawers (not measured here), so an
// opened drawer never changes this — the canvas stays untouched and the page scrolls.
let _drawersRestH = null;   // #flipDrawers with nothing open, as sizeStage last saw it
function sizeStage(){
  const stage = document.querySelector('.flip-stage');
  const px = sel => { const el=document.querySelector(sel); return el?el.offsetHeight:0; };
  // The settings drawer takes real height when open; without it here the stage
  // keeps its full size and pushes the strip off the bottom of the screen.
  const used = px('.header') + px('.tune-shell') + px('.flip-tools') + px('.flip-chip') + px('.strip-wrap') + 30;
  let h = Math.max(220, window.innerHeight - used);
  // THE STAGE IS THIS HEIGHT, NOT WHATEVER FLEX GIVES IT. The CSS rule is
  // `flex: 1 1 52vh` (the pre-script fallback), and a flex basis outranks
  // `height`: at rest the stage GREW into the slack under the strip, fitPad
  // sized the canvas to that, and opening a drawer took the slack away — the
  // stage dropped to 52vh with the canvas still sized for the grown box, so
  // the page-action row sat on top of the canvas (owner, iPhone). So flex is
  // switched off here and the slack is measured instead of grown into: the
  // page's in-flow extent, minus whatever an open drawer adds, against the
  // viewport. Same size at rest as before; a drawer no longer changes it.
  // The floor is the CSS basis (52vh), read before flex is switched off: it is
  // what keeps the canvas usable while the Tune panel is open on a phone, so it
  // applies THEN and only then. Applied always, it outranked the fit: on a short
  // window (a 744px-tall Windows browser, an iPhone) 52vh plus the strip and the
  // dock ran past the bottom and the dock was cut off, where the Pad's canvas
  // simply shrinks (owner, v318).
  const tuneOpen = !!document.querySelector('.tune-shell.open');
  stage.style.flex = '';
  const floor = parseFloat(getComputedStyle(stage).flexBasis) || 0;
  stage.style.flex = '0 0 auto';
  stage.style.height = h + 'px';
  const app = stage.parentElement, drawers = document.getElementById('flipDrawers');
  if(app){
    const top = app.getBoundingClientRect().top;
    let extent = 0;
    for(const el of app.children){
      const cs = getComputedStyle(el);
      if(cs.position === 'fixed' || cs.position === 'absolute' || cs.display === 'none') continue;
      extent = Math.max(extent, el.getBoundingClientRect().bottom + parseFloat(cs.marginBottom || 0) - top);
    }
    extent += parseFloat(getComputedStyle(app).paddingBottom || 0);
    if(drawers){
      // ALL OF WHAT AN OPEN DRAWER ADDS (the owner, Nov 6, of the Pad: "shrinks
      // because of open drawer, then when closed drawer - it stays small").
      // Its content was taken off, and not the 24px under a drawer's last row
      // that the container wears only while one is open (flip.css): a stage
      // sized with a drawer open came out 24px short, and closing the drawer
      // sized nothing again. What the container is with nothing open, as last
      // seen, is what the page has at rest.
      const open = !!drawers.querySelector(':scope > .tab-panel:not([hidden]), :scope > .media-card > .tab-panel:not([hidden])');
      if(!open) _drawersRestH = drawers.offsetHeight;
      const dcs = getComputedStyle(drawers);
      const rest = (open && _drawersRestH != null) ? _drawersRestH
        : parseFloat(dcs.paddingTop || 0) + parseFloat(dcs.paddingBottom || 0);
      extent -= Math.max(0, drawers.offsetHeight - rest);
    }
    // Slack both ways: grow into room under the strip, and give back what the
    // page runs past the window, so the dock ends inside it like the Pad's.
    const slack = Math.round(window.innerHeight - extent);
    h = Math.max(220, h + slack);
  }
  if(tuneOpen) h = Math.max(h, Math.round(floor));
  stage.style.height = h + 'px';
  fitPad();
}
// Pin the grid overlay to the canvas's actual rendered box (offsetWidth/Height
// include the 1px border) instead of trusting the wrapper's size, so it always
// covers the whole canvas edge-to-edge no matter how the flex wrapper sizes.
/* The grid, drawn on a canvas rather than painted with CSS gradients.
 *
 * WHY NOT GRADIENTS. Three faults, all of them visible and none of them
 * fixable in CSS:
 *
 *  1. TOP-LEFT JUSTIFIED. A gradient repeats from the origin, so a line lands
 *     on 0% but the closing edge gets none — the grid saturated the top and
 *     left borders and stopped short of the bottom and right.
 *  2. PHANTOM LINES. Percentage stops land on fractional pixels. A 1px line at
 *     x=103.6 is rendered as two dim half-lines, so parts of the grid looked
 *     doubled and parts looked faint.
 *  3. THE INSET WAS WRONG. This function subtracted a 1px border while the pad
 *     now has 2px, so the whole grid sat a pixel off centre.
 *
 * On a canvas every line is placed on an exact DEVICE pixel with fillRect, and
 * the closing edge is drawn explicitly. Nothing is fractional, so nothing is
 * phantom.
 */
// Grid overlay via the shared lib (lib/gridoverlay.js) — same maths as before,
// now shared with Pad. Lazily bound so a page without the overlay still loads.
let _gridCtl = null;
// (Asked while it is on and no other time; turned on, it is drawn first. On every open until Jan 2 a canvas the size of the page was made for it and ruled, and shown to nobody.)
const gridOn = () => { const g = document.getElementById('flipGrid'); return !!g && g.classList.contains('on'); };
function syncGrid(){
  if(!_gridCtl){
    const g = document.getElementById('flipGrid');
    if(!g || typeof skriblGrid !== 'function') return;
    _gridCtl = skriblGrid(pad, g);
  }
  _gridCtl.sync();
}

// The pills (fps, the tool shelf, Fill / Fit / Stretch, every seg) follow a
// resize themselves: lib/segslider.js watches each track.
window.addEventListener('resize', ()=>{ sizeStage(); });
// The chrome around the stage changes size without the window changing (a
// second page widens the header's play control, the strip's rows come and go,
// a zoom changed while Safari was away). lib/chromefit.js watches it, for the
// Pad too: only the chrome, never the stage, so a fit cannot feed back.
if(window.SkriblChromeFit){
  window.SkriblChromeFit.watch({
    chrome: ['.header', '.strip-wrap', '.flip-tools'].map(sel => document.querySelector(sel)),
    target: pad, fit: sizeStage
  });
}

let frames = [ newFrame() ];
let idx = 0;
/* THE SITTINGS (M4, the owner's "Yes", Dec 19: Flip keeps them as the Pad
   does). When this Flip was worked on, by the clock on the wall: each take a
   stretch of work, {at, end} in ms. Something Undo can take back (noteAction:
   a line, a fill, a stamp, words, a page made or let go, a move) more than
   half an hour after the last is a new one, the Pad's own rule (its takes,
   skribl/validation.py SITTING_GAP_MS). Opening, playing or looking is none.
   A draft keeps them; a post's server counts them and keeps only how many
   sittings and over how long, never the times. No breaks on the strip: the
   pages play in their order, which is not the order they were drawn in.
   A FLIP BEGUN BEFORE ITS TAKES WERE KEPT (lines and no takes when it is
   opened) counts that work as one sitting more, its day unknown, as the Pad
   counts the lines before its first take: {at: 0, end: 0} first, put there
   by the first thing done to it, so opening it still changes nothing. */
let flipTakes = [], flipBefore = false;
function flipSat(){
  if(flipBefore){ flipBefore = false; if(!flipTakes.length) flipTakes.push({ at: 0, end: 0 }); }
  const now = Date.now(), k = flipTakes[flipTakes.length - 1];
  if(k && now >= k.at && (now - k.end <= 18e5 || flipTakes.length >= 2000)) k.end = Math.max(k.end, now);
  else flipTakes.push({ at: now, end: now });
}
// A draft's takes as kept: whole numbers, each ending where it began or after,
// in order, and the work from before they were kept first, where there was some.
function flipTakesOf(d){
  const out = [];
  for(const k of (d && Array.isArray(d.takes) ? d.takes.slice(0, 2000) : [])){
    const at = Math.round(k && +k.at), end = Math.round(k && +k.end);
    if(at === 0 && end === 0 && !out.length){ out.push({ at, end }); continue; }
    if(!(at > 0) || !(end >= at) || (out.length && at < out[out.length - 1].end)) continue;
    out.push({ at, end });
  }
  return out;
}
/* DRAWING BACK, PAGE FOR PAGE (lib/drawback.js; the owner's "all yes", Nov
   25): her Flip's pages, her timing, her shape, paper and picture, while his
   pages answer hers, or null. Up here because the strip's tiles read it from
   the first paint (_thumbSig). The block that keeps it is "DRAWING BACK" below
   the composer's loader. */
let _db = null;
// The starting pen is Skribl purple, the first preset in lib/palette.js (Pad matches).
let color = "#7c5cff", size = 7, erasing = false, onion = true, fps = 12;
// WATERCOLOR, STEP 2: each page's water (lib/flipwater.js), and a page's own
// clock for a point's time -- the time spent on that page, so a page stays as
// wet as you left it while you are on another (the owner's yes, Dec 16).
let _flipWater = null, _flipRevealing = false, _flipWetSign = null;
// A FILE OR A PICTURE IS BEING MADE (drawFrameTo, the GIF): a page's water
// as it rests, dried, as every player shows it, never as it was left.
let _flipFile = 0;
function waterDried(){ return playing || _flipFile > 0; }
function flipNow(f){ return _flipWater ? _flipWater.now(f || strokeFrame || frame()) : performance.now(); }
/* HOW FINELY TIME IS CUT, as a multiple of the speed the artist picked.

   `fps` is the stored playback rate and, with `hold`, fully determines timing --
   no reader needs this field. It exists so the SPEED CONTROL can still show what
   the artist chose: once a document is subdivided, fps is 2x the pose rate and
   the 24 button must still light up for a 48fps document. Written only when it
   is above 1, so a document nobody subdivided posts the bytes it always did. */
let subdiv = 1;
const poseRate = () => fps / (subdiv || 1);
/* MATCH THE BEAT (owner, of the mock: "all yes"): while Beat is the speed,
   how long a round of the pages lasts, in bars of the song (BEAT_BARS); null
   when the speed is a number. Up here with fps, which it sets, because a
   draft restore reaches the speed control before the control's own code.
   A bar is the song's own, four beats or three (the music drawer's Beats in
   a bar); in three a round is one or two bars, as a quarter or half of a
   bar of three ends between its beats. */
let beatBars = null;
const BEAT_BARS = [0.25, 0.5, 1, 2];
// Onion skin depth/tint are view-only session state — deliberately NOT persisted
// or posted, so they cannot affect the payload format or the player.
let onionDepth = 1, onionTint = false;
// Motion guides: the path the drawing travels, and the SPACING between pages.
// Spacing is the whole point — even gaps read as constant speed, gaps that
// widen read as acceleration. It is the classic spacing chart, drawn for you.
// Session-only view state, like onion: never persisted, never posted, and
// never rendered into a thumbnail, an export or a shared link.
let arcGuides = false;
const ARC_WINDOW = 12;         // pages either side; bounds both cost and clutter

const ONION_ALPHAS = [0.30, 0.17, 0.10];          // nearer frame = more visible
const ONION_TINTS  = ['#ff5f6d', '#ff9f43', '#ffd76a'];   // warmer = further back
// ...and on a LIGHT ground those all but vanish past the nearest page: Paper
// read 1.37, 1.12 and 1.03:1 against 1.58, 1.34 and 1.23 on the dark canvas
// (verify_pages), and Paper is where the light theme starts a drawing. Deeper inks of
// the same three, a little stronger, give a light ground the dark canvas's
// contrast back (owner, of the mock: "Yes, use the proposed tints").
const ONION_TINTS_LIGHT  = ['#d62839', '#d9621c', '#b07d0a'];
const ONION_ALPHAS_LIGHT = [0.30, 0.26, 0.20];
/* Copied pages, for paste. An ARRAY since v226 — a single-page copy is just a
   span of one, which is why nothing downstream needed a second code path. */
let pageClip = null;
/* SPAN STATE, hoisted here for the reason spelled out above the selection's:
   flip.js is a classic script, and a `let` reached during init throws and
   silently kills every line after it. `spanAnchor` is where a range began;
   `idx` is always its other end, so a span needs exactly one extra number. */
/* _spanSweep and its 450 ms tile hold are gone — the hold now arms a
   REORDER, which is what a phone teaches and what the ask was twice.
   Selecting a range moved to "Select through here" in a page's own ⋯ popover,
   beside Move and Copy, which already speak in spans. */
let spanAnchor = null, _pdragArmTimer = null;
// The page you were on before the last move to another (go): where "Select
// through here" starts when its ⋯ is the current page's own, as on a phone.
let _lastPage = null;
// Selection tokens — see the note in app.js. Flip is more exposed than the Pad
// because it clears the input immediately, so a second pick during a slow decode
// is easy. Bumped on selection AND removal. (Review round 9, #1)
let musicSelectionSeq = 0;
let imageSelectionSeq = 0;
// The selection still being read, per kind (0 = none): Save draft waits for it,
// because the name is set before the bytes land (third review).
const flipReading = { image: 0, music: 0 };
function flipMediaBusy(){ return (flipReading.image!==0 && flipReading.image===imageSelectionSeq)
  || (flipReading.music!==0 && flipReading.music===musicSelectionSeq); }

// Export options — session-only view state, like onion. NOT persisted or posted.
// One pair of helpers feeds GIF, WebM and MP4 so the three can never disagree
// about what "Medium" or "pages 2–5" means.
const EX_SIZES = { full: 0, medium: 480, small: 320 };   // 0 = no cap (native)
let exSize = 'full';
let exFrom = 1, exTo = 0;        // exTo 0 means "through the last page"
// Loops applies to VIDEO ONLY. A GIF sets repeat=0 — one pass that loops
// forever — so repeating its frames would inflate the file for no gain. This
// was a hardcoded 2 in both video encoders with nothing in the UI saying so,
// which is why a 5.2s animation exported as a 10s MP4 while the header still
// read 5.2s. The default stays 2: a 1.5s clip posted to a feed reads as broken
// because video players do not loop the way GIFs do.
let exLoops = 2;
/* UNDER A WHOLE SONG (lib/looptrim.js long()) the video is the song's length:
   its pages go round until the song is over, as a post's do, and the round it
   ends in is finished. Loops says Song then, there only while there is one, and
   lit until a number is picked. */
let exSong = true;
function exSongSeconds(){
  const PA=window.SkriblPostedAudio, song=_loopNow();
  return musicData && musicEnabled && frames.length>1 && PA && PA.isLong(song)
    ? window.SkriblMusicDrawer.heard({ start:trimStart, end:trimEnd }, loopCrossfadeMs) : 0;
}
function exTurns(){
  const song=exSong ? exSongSeconds() : 0;
  return song ? Math.max(1, Math.ceil(song/Math.max(0.05, exLoopSeconds())-0.01)) : exLoops;
}
function exRange(){
  const n = frames.length;
  let a = Math.max(1, Math.min(parseInt(exFrom,10) || 1, n));
  let b = exTo ? Math.max(1, Math.min(parseInt(exTo,10) || n, n)) : n;
  if(b < a){ const t = a; a = b; b = t; }               // tolerate reversed input
  return { from: a, to: b, count: b - a + 1 };
}
// Seconds for ONE pass of the selected range, holds included. Shared so the
// readout and the encoders can never disagree about the length of a file.
/* One pass of the EXPORTED file, in seconds: the pages in the order the export
   walks them (exportPageOrder -- the loop's stretch repeated, a Forever loop
   run to about ten seconds) at each page's own length (pageMs -- a drawing
   page is its strokes' time, not fps slots). It used to count each page once
   at its hold, so a looped document's sheet stated a fraction of the file. */
function exLoopSeconds(){
  const r=exRange(), H=window.SkriblHold; let ms=0;
  for(const i of exportPageOrder(r.from-1, r.to-1))
    ms += H ? H.pageMs(frames[i], fps) : frameHold(frames[i]) * 1000 / (fps||12);
  return ms/1000;
}
function exLoopsLine(tot){
  if(exSong && exSongSeconds()>0){ const s=Math.round(tot); return 'As long as its song \u00b7 '+Math.floor(s/60)+':'+String(s%60).padStart(2,'0'); }
  const l=_validLoop(), r=exRange(), whole=(r.from===1 && r.to===frames.length);
  return tot.toFixed(1)+'s of video \u00b7 '
    + (l && l.forever && whole ? 'the Forever loop runs about '+Math.round(FOREVER_EXPORT_MS/1000)+' s a pass'
                               : 'GIFs loop forever');
}
function exDims(){
  const cap = EX_SIZES[exSize] || 0;
  const scale = cap ? Math.min(1, cap / Math.max(CW, CH)) : 1;
  return { w: Math.max(2, Math.round(CW * scale)),
           h: Math.max(2, Math.round(CH * scale)), scale: scale };
}
// (A video is 1080 the short way whatever Size says: lib/videopage.js sizeOf.)
function exSizeLine(){ const d=exDims(); return d.w+' \u00d7 '+d.h+' for a GIF \u00b7 a video is always 1080'; }
// A new drawing's ground from the first frame, the theme's, as the Pad's
// (lib/canvasground.js; Dec 20). start() further down still gives it.
let bgColor = window.SkriblCanvasGround ? SkriblCanvasGround.first : '#0d0f14', strokeOpacity = 1, smoothingAlpha = 1;   // Pad-parity draw settings
// THE PAPER (the papers, A; the Pad's bgGrain): the grain the Flip is on, ''
// for Plain, one for every page as its colour is, kept beside it as
// background.grain. Painted with the ground (drawBackdrop) and its shadow over
// the ink (drawGrainOver), in every picture made from a page too.
let bgGrain = '';
let smoothPt = null, lastRaw = null;                              // smoothing stabilizer runtime
let bgImage = null, bgImageObj = null, imageName = '';            // one background image per animation
let photoFit = 'cover', photoOpacity = 1, photoBlur = 0, photoZoom = 1;   // image adjustments
let photoOffX = 0.5, photoOffY = 0.5, photoEnabled = true, reposMode = false;
let musicData = null, audioEl = null;         // one music loop per animation
/* THE SONG AS A FILE, BESIDE ITS TEXT (the speed fixes, Nov 5). musicData stays
   the song as a data URL: the backup file, a saved draft and the post carry it
   so, and every "is there a song" check reads it. What PLAYS it, DECODES it and
   KEEPS it in the store is its bytes, a Blob: the file picked, or, for a song
   that came as text (a draft, a backup), made from the text once. A two-minute
   song is 28 MB of text, and at a slower phone's pace an <audio> element handed
   that text held the page 2.3 s reading it back, a decode turned it into bytes
   again on the page, and every autosave wrote all of it again (0.3 to 0.9 s).
   The Pad keeps a file the same way (editor_music.js; 'pad:music' in
   editor_draft.js). */
let musicBlob = null, musicBlobUrl = null;
// The text those bytes are, so a song changed by any other way than the ones
// below (a harness, a later path) is never played or kept as the last one.
let musicBlobFor = null;
// The photo's bytes, as the song's above: the file picked, or made once from its
// text; and the record either was picked for, where the store would not give its
// own back (lib/ownfile.js `was`).
let photoBlob = null, photoBlobFor = null, photoPickedFor = null, musicPickedFor = null;
/* Media the session has LOST — a photo or track whose bytes never landed, kept
   so the same file can be re-added with its settings intact. Declared UP HERE
   with the rest of the media state rather than beside tryRestore(), because
   showAutosaveStatus() reads them and it is defined, and reachable, well above
   that point. `typeof x !== 'undefined'` does NOT make that safe: typeof shields
   you from an UNDECLARED name, not from a `let` in its temporal dead zone, which
   throws exactly the same ReferenceError. This file has been bitten by that
   three times (see selClear, moveMode, the stamp shelf) and each time the fix
   was to move the declaration, not to add a guard that does not guard. */
let pendingMusicMeta = null, pendingPhotoMeta = null;
let musicEnabled = true, trimStart = 0, trimEnd = null, audioDuration = 0;   // trim/loop
const NEW_LOOP_SECONDS = 20;   // how long a song's loop is before anybody has chosen (lib/looptrim.js LOOP_SECONDS); the most it may be is the drawer's (updateTrimUI)
let audioCtx = null, currentAudioBuffer = null, loopCrossfadeMs = 0;         // decoded buffer for the waveform
// The song's tapped tempo, { bpm, phase } or null (Tap the beat,
// lib/musicdrawer.js): saved with the song in the drafts, never posted.
let musicTempo = null;
// Cut on silence (lib/audioloop.js cutFrames), as the Pad's: on for a new
// song, a draft's own kept, off for a draft saved before it.
let loopCutOnSilence = false;
let musicDrawer = null;     // lib/musicdrawer.js, wired with the music drawer below
// A song just chosen, not a draft's: its decode starts it on Skribl's pick.
let musicFresh = false;
let musicName = '';                                                          // track filename (shown in the dropzone)
let drawing = false, curCount = 0, playing = false, playTimer = null;
// Measured cost of painting each frame, by index, kept as a running average.
// Playback subtracts it from the wait so a frame's VISIBLE duration is its
// interval — see runPlayTimer. Declared up here with the rest of the early
// state: a `let` first reached partway down this file throws during init and
// silently kills every line after it.
let framePaintMs = [];
// A per-point cost, averaged across whatever has been drawn so far, used to
// ESTIMATE a frame nobody has painted yet. Without it the correction only
// kicks in on the second time round the loop, so the very first play-through
// -- the one you actually watch after pressing the button -- still stuttered.
let msPerPoint = 0;
let strokePointerId = null;   // the pointer that owns the stroke in progress
let ZoomView = null, pinching = false;                        // canvas magnify (pinch/pan)
let redoStack = [];   // undone strokes for the current frame ({pts,count})
/* v227 Select. These live UP HERE, with the other early state, and not beside
   the functions that use them 3000 lines below. `let` is in its temporal dead
   zone until its own line executes, and setTool() runs during init — so
   declaring them next to selClear() meant the very first setTool('pen') threw
   "Cannot access 'selSpans' before initialization", which aborted the rest of
   flip.js and took the filmstrip, the tool shelf and every later handler with
   it. A `typeof` guard cannot rescue a `let`; only the declaration order can. */
let selSpans = [], selRect = null, selOrigin = null;
let selMarqueeFrom = null, selMoveFrom = null, selDx = 0, selDy = 0;
// Mirrors `drawing`/`strokePointerId`: a second pointer (a palm, a second
// finger) must not steer a drag that a different one started.
let selecting = false, selPointerId = null;
/* Recolor (lib/recolor.js), up here for the reason above: setColor() and
   paintPenSwoosh() run during init and ask it to follow the pen's colour. */
let _recolor = null, _rcBefore = null;
/* Move mode's state, hoisted here for the same reason as the selection's above.
   It used to sit 500 lines down, next to setMoveMode() — and syncSelBar() reads
   moveMode, while setTool() calls selClear() -> syncSelBar() during init. So the
   first setTool('pen') threw "Cannot access 'moveMode' before initialization"
   and killed the rest of the file. THIRD time this file's scattered `let` state
   has done that. State that any early code path can reach belongs up here. */
let moveMode = false, moveScope = 'one', moveDx = 0, moveDy = 0;
let moveOrigin = null, moveDragging = false, moveStart = null;
/* v236 Liquify. Up here with the rest of the early state for the fifth time of
   asking: setTool() runs during init, reads the tool registry, and anything it
   can reach must already be initialised. A `let` declared beside the liquify
   functions 2500 lines below would be in its temporal dead zone at that moment
   and would take the whole file down with it. */
let liquifying = false, liquifyPointerId = null;
// The tools that reach reachFor() around the pointer, and so wear its ring
// and get the size row in the tray. Up here for the reason above: setTool()
// reads it.
const REACH_TOOLS = new Set(['liquify', 'smudge', 'blur']);
// Each one's own reach, set in that row; 0 is "never set" (see reachFor). The
// row is kept here because buildTray() empties the tray on every open, and
// setTool() repaints it.
const reachOwn = { liquify: 0, smudge: 0, blur: 0 };
const reachRow = document.getElementById('reachRow');
// What a tool never sized reaches (reachFor), and the row's range; up here
// with the rest, since setTool() repaints the row and the row reads them.
const LIQUIFY_REACH = 6;
const REACH_MIN = 12, REACH_MAX = 204;    // the brush slider's 2..34, times six
let fieldActive = false, fieldPointerId = null;   // smudge / blur
/* HOW MANY TIMES THE CHEAP PATH PAINTS ONE PIXEL (SK-AUD-007). While a field
   tool's finger is down a see-through run skips its layer (paintStatic says
   why) and is walked segment by segment, so every joint's round cap lands on
   the neighbour's: the run comes out brighter than the layer will settle it
   to, and the settle read as a flash on a phone. Measured on the mesh fixture
   in verify_smudgeblur: the live frame was 26% brighter than the settled one,
   with 29% of its lit pixels off by more than 24/255. Each segment is
   therefore painted at the alpha whose k-fold compounding equals the run's
   own -- 1 - (1 - a)^(1/k) -- and k is the overlap the smudge's subdivision
   produces, measured rather than derived: 1.6 brings the live frame to 5%
   of the settled one with 3% of pixels off. The beads stay (they are the
   walk); the brightness step is what went. Up here because paintStatic can
   run before the smudge constants below are reached. */
const SMUDGE_LIVE_OVERLAP = 1.6;
let liquifyLast = null, liquifyIdx = -1;
/* A WHOLE-FRAME snapshot, not a map of touched indices, because subdividing
   INSERTS points and every index after an insertion shifts. The index-keyed
   version was correct right up until the tool started changing the length of
   the array it was indexing into. Same shape selframe already uses for mirror,
   duplicate and cut, which change the length for the same reason. */
let liquifyBefore = null, liquifyTouched = false;

// What Cut is holding, if anything. Up here for the same reason as the rest:
// syncSelBar() reads it to decide whether Paste has a cell, and setTool()
// reaches syncSelBar() during init.
let selClipboard = null;
// The stamp shelf, up here for exactly the reason above it: setTool() reaches
// syncStampPop() during init, and a `let` read before its own line throws
// rather than reading undefined. Loaded from storage below, once the libs have
// had a chance to define themselves. (See the block near doStamp().)
let stampShelf = [];
let stampArmed = -1;          // index into stampShelf, or -1 for none armed
let stampScalePct = 100;
/* v228 transform. selMode names what the current drag is doing; selSnap holds
   the selected points' ORIGINAL x/y/size for the duration of one gesture.

   A scale or a rotation is recomputed from that snapshot on every pointer move,
   never applied on top of the last frame. Translate could get away with
   compounding deltas -- it is exact under addition -- but scale and rotation are
   not: applying a ratio to an already-scaled value, sixty times a second, walks
   the geometry away from where the finger says it should be, and a drag out and
   back does not return to where it started. */
let selMode = null, selSnap = null, selPivot = null, selRef = null;
let editIdx = 0, armedDel = -1, armedClear = false;
// The per-page reveal clock. There used to be a document-wide `drawOnMode`
// here with a SECOND playback loop behind it, which is why Draw-on could never
// be posted: it was a preview mode rather than a property of the drawing. A
// page now carries `draw` itself and ONE loop plays both kinds, so what you
// preview is what a viewer gets.
let revealRAF = null, revealStart = 0, revealFrame = null;

function newFrame(){ return { strokes: [], strokeGroups: [], hold: 1 }; }
/* Every payload leaves through here. Read defensively for the same reason
   frameHold() is: a surface that somehow loads without lib/pointwrite.js writes
   what it always wrote rather than throwing. */
function writeFrames(list){
  return (window.SkriblPointWrite ? SkriblPointWrite.frames(list) : list);
}
// Per-page hold: how many base-fps slots this page occupies. ALWAYS read through
// this — never trust f.hold to exist. Pages loaded from a pre-v109 payload have no
// hold field at all and must read as 1, which is what makes the change additive.
// Owned by lib/holdtiming.js, which both this editor and the player read, so
// the clamp cannot drift between what you preview and what a viewer gets.
// Inline fallback for a surface that somehow loads without the lib.
/* 8, NOT 4, and the 4 was a real 2x bug rather than a stale-looking number.
   This is the ceiling on the STORED unit -- frameHold() clamps to it and
   carveForInsert refuses a subdivision that would push any page past it -- and
   subdividing a document doubles every hold, so a page the artist holds x4
   stores as 8. holdtiming.js has said 8 since the carve landed and
   validation.py agrees; only this fallback and app.js's were left at the
   pre-subdivision number. On a surface that loaded without the lib, every
   x8 page clamped to 4 and the flip played at half its length.
   UI_MAX_HOLD below is the separate thing the BADGE cycles through, and that
   one really is 4. */
const MAX_HOLD = (typeof window !== 'undefined' && window.SkriblHold)
  ? window.SkriblHold.MAX_HOLD : 8;
/* What the BADGE offers, which is not what the format stores. MAX_HOLD is the
   ceiling on the stored unit and doubles when a document is subdivided; this is
   the number of steps a person cycles through, and it does not move. Reading the
   storage ceiling here made the badge cycle 1..8 the moment MAX_HOLD rose. */
const UI_MAX_HOLD = 4;
// The artist's x1..x4, out of and into the stored unit.
const artistHold = (f) => Math.max(1, Math.round(frameHold(f) / (subdiv || 1)));
function frameHold(f){
  if(typeof window !== 'undefined' && window.SkriblHold) return window.SkriblHold.holdOf(f);
  const h = Math.round(Number(f && f.hold));
  return (isFinite(h) && h >= 1) ? Math.min(h, MAX_HOLD) : 1;
}
// Per-page DRAW: this page replays its own strokes over their recorded timing
// instead of snapping in, exactly as the Pad does, and is therefore EXEMPT FROM
// fps. Read through this for the same reason frameHold() exists — a payload
// written before per-page draw has no `draw` field and every page must read as
// still, which is what makes the change additive. Owned by lib/holdtiming.js so
// the editor and the player cannot disagree about which pages draw.
// Inline fallback for a surface that somehow loads without the lib.
function frameDraw(f){
  if(typeof window !== 'undefined' && window.SkriblHold) return window.SkriblHold.drawOf(f);
  return !!(f && f.draw === true);
}
function totalHoldUnits(from, to){
  let u = 0;
  for(let i=from; i<=to; i++) u += frameHold(frames[i]);
  return u;
}
function frame(){ return frames[idx]; }

/* ---- strokes and strokeGroups must leave this file in step -----------------
 *
 * `strokes` is FLAT and `strokeGroups` counts the points in each stroke, and
 * the server refuses a payload where they disagree — the user sees a red box on
 * the share sheet and cannot share at all:
 *
 *   'frames[9].strokeGroups' accounts for 317 points, but the strokes array
 *   contains 318.
 *
 * A stroke IN FLIGHT is exactly that state and legitimately so: pointerdown
 * pushes its first point immediately, and the group count is not pushed until
 * endStroke. Every point is accounted for the instant the pen lifts. The bug is
 * never the in-flight state itself — it is COPYING that state somewhere it
 * outlives the stroke.
 *
 * That is what shipped: `scheduleSave` debounces 800 ms, so a stroke begun
 * within 800 ms of the previous one finishing — which is simply drawing — was
 * serialised half-captured into the autosave. Measured: 9 points against 7
 * accounted. Nothing was wrong in memory, `endStroke` pushed the group a moment
 * later, and the session shared fine. But the DRAFT was already broken, and the
 * next reload restored it verbatim: from then on the page was permanently
 * unshareable, on whichever page the timer happened to land.
 *
 * So anything that copies a frame out of live memory takes the accounted prefix
 * instead. The in-flight tail is not lost — it is still in `frames`, still
 * drawn, and still counted the moment the stroke ends; it is only excluded from
 * the SNAPSHOT, which is a moment the user did not choose. Below the point
 * where the arrays are already in step this is a no-op, which is every call
 * except the ones this exists for.
 */
/* A frame arriving from OUTSIDE live memory — an autosave written by a build
 * that had this bug, a .skribl file, a payload — may already be out of step.
 * Prevention does not help anyone who has one: their draft is on their disk
 * now, it restores unshareable, and no amount of redrawing fixes it because the
 * orphaned points are in every subsequent save.
 *
 * Here the tail is ADOPTED rather than dropped, which is the opposite of
 * balancedPair and deliberately so. In a snapshot the tail is a stroke still
 * being drawn and excluding it loses nothing. On load it is ink the user has
 * been looking at since the reload — a stroke that was captured, drawn, and
 * only ever missing its accounting. Giving it a group entry is what endStroke
 * would have done, keeps the drawing identical, and makes it undoable.
 */
function healFrame(f){
  /* HOLD SURVIVES THE ROUND TRIP, and until v241 it did not. serializeFlip
     writes `hold` whenever a page is held longer than one beat, and every
     return here rebuilt the frame as {strokes, strokeGroups} — so the value was
     written to the .skribl faithfully and thrown away on the way back in. Set a
     page to x2, save a draft, reopen it, and the timing is silently gone; the
     same path restores the AUTOSAVE, so it was lost on an ordinary reload too.
     Found while generating a demo file whose key poses were meant to be held.
     frameHold() rather than f.hold: it clamps to [1, MAX_HOLD], so a missing,
     absurd or hand-edited value lands somewhere sane instead of propagating. */
  const hold = frameHold(f);
  const strokes = Array.isArray(f.strokes) ? f.strokes : [];
  /* STRICTLY POSITIVE, the rule skribl/validation.py states and enforces at
     POST and this side did not. A group is a stroke's point count, and neither
     editor can emit a zero -- Flip sets curCount=1 before pushing, the Pad only
     pushes a non-empty stroke. But healFrame is the gate for the paths the
     SERVER never sees: the autosave, a restored draft, a hand-edited .skribl.
     Its only test was that the entries SUM to the point count, and [0, 10]
     sums to 10 exactly as [10] does, so a zero rode straight through.
     Downstream, tweenShapeCost reads r[0].x of the empty run it produces, and
     both the In-between and Motion Smear buttons died on an uncaught TypeError
     with no chip -- a dead button and no reason given. Reproduced on both
     before this was written.
     Rounded and filtered rather than rejected, because a frame arriving from
     an old draft should be healed into something usable, which is what every
     other line of this function does. */
  const groups = (Array.isArray(f.strokeGroups) ? f.strokeGroups : [])
    .map(c => Math.round(Number(c)))
    .filter(c => isFinite(c) && c > 0);
  /* AND SO DOES DRAW, which v285 added and this function never learned -- the
     hold's bug again, one field later. serializeFlip wrote `draw: true`, every
     return below rebuilt the page without it, and a page set to draw itself
     came back still after a reload or an Open. Reported by the owner as blur
     misbehaving on a background page, whose saved file said draw and whose
     editor no longer did. */
  const page = (s, g) => {
    const o = { strokes: s, strokeGroups: g, hold: hold };
    if(f.draw === true) o.draw = true;   // absent at the default, as serializeFlip writes it
    return o;
  };
  let n = 0;
  for(const c of groups) n += c;
  if(n === strokes.length) return page(strokes, groups);
  if(n < strokes.length){ groups.push(strokes.length - n); return page(strokes, groups); }
  while(groups.length && n > strokes.length) n -= groups.pop();
  return page(strokes.slice(0, n), groups);
}

function balancedPair(f){
  const groups = (f.strokeGroups || []).slice();
  const strokes = f.strokes || [];
  let n = 0;
  for(const c of groups) n += c;
  if(n === strokes.length) return { strokes: strokes.slice(), strokeGroups: groups };
  if(n < strokes.length) return { strokes: strokes.slice(0, n), strokeGroups: groups };
  // groups claim more than exist — a truncated or hand-built payload rather
  // than an in-flight stroke. Drop whole groups from the end until they fit,
  // so what remains is describable rather than approximately right.
  while(groups.length && n > strokes.length) n -= groups.pop();
  return { strokes: strokes.slice(0, n), strokeGroups: groups };
}

/* ---- autosave: a real frame-format Skribl ---- */
let _brushLastPt = null;
// See the note on Pad's _brushWidth: pixels per POINT, not per millisecond, and
// reset at every stroke start so a long reposition does not taper the first
// segment to a hairline.
function _brushWidth(base, pos, erase){
  if(erase || !window.SkriblBrush || SkriblBrush.name() === 'pen') return base;
  // null on a stroke's first point: the tapers read it as 0, Ink as its own start.
  const d = (_brushLastPt && pos) ? Math.hypot(pos.x-_brushLastPt.x, pos.y-_brushLastPt.y) : null;
  return SkriblBrush.shape(base, d);
}
let _mirrorPainting = false;
let _constrainActive = false;
let flipTool = 'pen';
let shapeKind = 'line';
/* The polygon's sides and the corner rounding, in CANVAS units for the radius
   so it means the same thing at every zoom. Defaults chosen so a first Poly
   drag draws something recognisable rather than a triangle nobody asked for. */
let shapeSides = 5, shapeRadius = 0;
let _shapePrev = null, _shapeAnchor = null;   // 'pen' | 'eraser' | 'shape'; `erasing` stays the fast path
let _saveT = null;
// Quiet autosave: the debounce no longer flashes "Saving…" on every stroke —
// an autosave that works shouldn't narrate itself. The pill speaks when the
// save LANDS ("Saved", 1.6s then gone) and for anything long or wrong: the
// media-spill paths still show "Saving…" while a multi-megabyte write is
// genuinely pending, and 'failed'/'saved-no-media' still persist.
var _flipDirty = false;   // an edit since the last save (scheduleSave sets it, saveNow clears it)
function scheduleSave(){ beatRefit(); _flipDirty = true; flipWrap.store();   // (a paper changed sets out at once, as the Pad's)
  if(window.SkriblKeep) window.SkriblKeep.changed(); clearTimeout(_saveT); _saveT = setTimeout(saveWhenLifted, 800);
  if (typeof updateFlipEmptyHint === 'function') updateFlipEmptyHint(); }
// media:false drops the base64 bytes but keeps photo/musicMeta, so a restore can
// rebuild everything except the files themselves and prompt the user to re-add
// them. Used only by the localStorage autosave, which has a ~5 MB quota; the
// .skribl draft download (saveDraft) still serializes the full media.
/* ---------- a generated page is a RECIPE in the draft ----------------

   WHAT THIS FIXES, reported from a phone with no media loaded at all:

       Has music: false   Has image: false
       autosave failed even without media: QuotaExceededError

   A Motion Smear page is up to 27 samples of every stroke, four passes deep,
   and the draft stored every one of those points as JSON. Measured: 722 KB for
   one smear against 12 KB for the two poses that made it, so SEVEN of them fill
   a 5 MB origin quota and autosave stops working for good. Nothing in the app
   ever collapsed them, because the page is ordinary stroke data by design and
   nothing marked it as reproducible.

   It is reproducible: the same two neighbours and the same sample plan give the
   same page. So the draft stores {k, n, passes} and three fingerprints instead
   of the points -- about 120 bytes -- and the page is rebuilt on restore.

   THE IN-MEMORY PAGE IS NEVER A RECIPE. frames[] always holds real strokes, so
   posting, export, playback, the player, undo and every suite see exactly what
   they saw before. This is a storage representation and nothing else.

   AND IT IS SELF-VERIFYING, because a flag would go stale. There is no single
   place a page is edited -- six call sites push strokes into a frame -- so
   rather than trust a mark, the save recomputes a cheap fingerprint of the page
   and of both its neighbours. All three matching means the recipe still
   describes the page; anything else means it has been drawn on, or the pages
   around it moved, and the real strokes are written instead. Wrong in the safe
   direction: the cost of a false mismatch is the bytes it was trying to save.

   NOT IN THE .skribl FILE. saveDraft() writes the format the Pad also reads and
   a person keeps on disk; a recipe there would be a schema change for every
   other reader. Recipes are opt-in per call site and only the autosave asks. */

/* THE RECIPE IS NOT A FIELD ON THE FRAME, and verify_tween is what said so:
   "the frame itself is still strokes/strokeGroups/hold" went red the moment a
   `gen` key appeared on one. That assertion sits under "no new field, so an
   older player can draw it", and it is right -- a frame is ordinary stroke data
   and every reader of the format is entitled to assume it.

   So the recipe lives beside the frame, in a WeakMap keyed by it. Which turns
   out to be the better mechanism anyway: an operation that CLONES a frame --
   duplicate, undo, anything that rebuilds the array -- does not carry the entry
   with it, so the clone is stored as strokes. Falling back to the safe
   behaviour is the default rather than something each call site has to
   remember. */
const genRecipe = new WeakMap();

// Cheap enough to run on every debounced save: length, plus the coordinates of
// every sixteenth point. An edit moves one of the two.
function genPrint(f){
  if(!f || !f.strokes) return null;
  const n = f.strokes.length;
  let sum = 0;
  for(let i = 0; i < n; i += 16) sum += f.strokes[i].x + f.strokes[i].y * 7;
  return n + ':' + Math.round(sum);
}
function genSame(a, b){ return !!a && !!b && a === b; }

// Whether the wrap's paper carries bytes a quick record leaves out.
function wrapHeavy(){ return !!(window.SkriblWrapPaper && window.SkriblWrapPaper.heavy && window.SkriblWrapPaper.heavy()); }
function serializeFlip(opts){
  const withMedia = !opts || opts.media !== false;
  // THE SLOT'S OWN COPY names its photo, its song and its paper by their keys (EACH FILE'S OWN KEY, by flipBytes);
  // a file, a draft or a post holds the bytes themselves and names nothing.
  const own = !!(opts && opts.pack && flipBytes);
  // ...and a page that cannot ask there goes on naming what the copy it opened named (flipNames).
  const names = own || !!(opts && opts.pack && flipNames);
  const named = (meta, id) => { const { id: _was, ...m } = meta; return names && id ? Object.assign(m, { id: id }) : m; };
  const kept = own ? !!(bgImage || musicData || wrapHeavy() || storeOwes()) : names && !!(_pillPending() || flipWrap.owed());
  // Opt-in: the autosave asks, saveDraft()'s .skribl file never does.
  const recipes = !!(opts && opts.recipes);
  const doc = {
    schemaVersion: 2, version: 2,
    playbackMode: 'flip', fps: fps,
    // The looped stretch, only when there is a valid one: a document without a
    // loop writes the bytes it always wrote.
    ...(_validLoop() ? { loop: docLoop } : {}),
    // The page underneath, on the same terms.
    ...(_validUnder() ? { under: docUnder } : {}),
    // ...and Plays, On a loop (the Post sheet's pick), only when picked.
    ...(docPlaysLoop ? { playLoop: true } : {}),
    // The artist's wrap, the page shown before Play (wrapFrame), and its
    // wrapping paper (lib/wrappaper.js keep(): a ready-made one by name, one
    // of yours by id, a new one whole, and the gift's tune), so a draft
    // reopens wrapped. Without media, the autosave's quick record, the
    // paper's bytes (a new one's picture and recording, the tune) are left
    // out, as a photo's and a song's are: kept in IndexedDB with them (saveNow).
    ...((w) => (w.page != null || w.paper) ? { wrap: w } : {})({
      ...(wrapRaw() || {}),
      ...(own || (opts && opts.pack && flipWrap.owed()) ? flipWrap.say() || {} : ((k) => k ? { paper: k } : {})(window.SkriblWrapPaper && window.SkriblWrapPaper.keep(withMedia ? undefined : { media: false }))) }),
    // The words typed on the Post sheet and not posted yet, in this browser's
    // own saves alone (`pack`), as the Pad's: never in a file or a post.
    ...((w) => w ? { post: w } : {})((opts && opts.pack && postUI && postUI.words()) || null),
    // ...and those in Text's box, not yet written (lib/textwrite.js words()).
    ...((w) => w ? { text: w } : {})((opts && opts.pack && window.SkriblText && window.SkriblText.words()) || null),
    // The words on the back of its paper (THE BLOOB), and, in this browser's own copy, whether they are the side that is up.
    ...bloob.said(!!(opts && opts.pack)),
    // Timing does not need this -- fps and hold decide it -- but the SPEED
    // CONTROL does, or a reopened draft lights the wrong button. Omitted at the
    // default so an unsubdivided document writes what it always wrote.
    ...(subdiv > 1 ? { subdiv: subdiv } : {}),
    // Beat as the speed: how long a round lasts, so a reopened draft keeps it.
    // Omitted when the speed is a number, so the bytes are what they were.
    ...(beatBars != null ? { beat: { bars: beatBars } } : {}),
    canvasSize: { cssWidth: CW, cssHeight: CH, dpr: 1 },
    // Its paper (the papers, A), only when it is on one: a Flip on Plain
    // writes what it always wrote.
    ...(bgGrain ? { grain: bgGrain } : {}),
    title: (window.SkriblName && window.SkriblName.get()) || 'Untitled Skribl',
    savedAt: new Date().toISOString(),
    // When it was worked on (flipTakes), only once it has been.
    ...(flipTakes.length ? { takes: flipTakes.map(k => ({ at: k.at, end: k.end })) } : {}),
    editIdx: idx,
    mediaOmitted: kept || ((!withMedia && !!(bgImage || musicData || wrapHeavy())) || !!(pendingPhotoMeta || pendingMusicMeta)) || undefined,
    ...(kept ? { mediaInIdb: true } : {}),   // (the word a copy has always had for it: the version before reads it too)
    bgImage: withMedia ? (bgImage || null) : null,
    music: withMedia ? (musicData || null) : null,
    photo: bgImage ? named({ fit:photoFit, opacity:photoOpacity, blur:photoBlur, zoom:photoZoom, offX:photoOffX, offY:photoOffY, enabled:photoEnabled, name:imageName }, flipPhoto.id())
      : pendingPhotoMeta ? named(pendingPhotoMeta, pendingPhotoMeta.id) : null,
    musicMeta: musicData ? named({ enabled:musicEnabled, trimStart:trimStart, trimEnd:trimEnd, crossfadeMs:loopCrossfadeMs, name:musicName, tempo:musicTempo, cut:loopCutOnSilence }, flipSong.id())
      : pendingMusicMeta ? named(pendingMusicMeta, pendingMusicMeta.id) : null,
    // writeFrames AFTER the map, never before: genRecipe is keyed on the live
    // frame objects, and tidying first would hand it copies it has never seen.
    frames: writeFrames(frames.map((f, i) => {
      const h = frameHold(f);
      // A generated page, still sitting between the two pages that made it,
      // still holding what they made. Any of those three untrue and it is
      // written out in full like anything else.
      const g = recipes ? genRecipe.get(f) : null;
      if(g && g.print){
        const prev = frames[i - 1], next = frames[i + 1];
        if(genSame(g.print, genPrint(f))
           && genSame(g.a, genPrint(prev)) && genSame(g.b, genPrint(next))){
          // g.aim rides along or an aimed page comes back un-aimed: the
          // rebuild calls buildTween(prev, next, gen) and gen is all it gets.
          /* EVERY FIELD THE REBUILD NEEDS, not the ones this line happened to
             know about when it was written. `lead` decides whether the page is
             a light pose-with-a-trail or the old exposure, and listing fields
             by hand dropped it -- so a saved light page came back as a 6,960
             point exposure, silently, and only on reload. Spread the recipe and
             name what is EXCLUDED instead: `print`, `a` and `b` are the
             fingerprints this function just checked, not build inputs. */
          const { print: _p, a: _ga, b: _gb, ...genOut } = g;
          const o = { gen: genOut, background: bgColor };
          if(h > 1) o.hold = h;
          if(frameDraw(f)) o.draw = true;
          return o;
        }
      }
      // NOT f.strokes.slice(): that is what wrote a half-captured stroke into
      // the autosave and made the next reload unshareable. See balancedPair.
      const b = balancedPair(f);
      const o = { strokes: b.strokes, strokeGroups: b.strokeGroups, background: bgColor };
      if(h > 1) o.hold = h;      // omitted at the default => payload unchanged
      if(frameDraw(f)) o.draw = true;   // same rule: absent at the default
      return o;
    }))
  };
  // Opt-in like recipes, and only the copies that live in localStorage ask.
  return (opts && opts.pack) ? packFrames(doc) : doc;
}
/* A LONG ANIMATION, PACKED (v322 plan, step 1, the Pad's lib/pointpack.js
   shared). The slot lives in the origin's ~5 MB of localStorage, beside the
   Pad's, and a point written by the rule is about 64 characters, so about
   78,000 points of real strokes filled it: a hundred detailed pages, or a few
   generated pages drawn on after they were made (a recipe stores none of its
   points, an edited one stores all of them). Past SkriblPointPack.FROM points every page's
   strokes are kept packed, about four characters a point, lossless against the
   rule; under it the record is the plain JSON it always was, key for key.

   ONLY THE localStorage COPIES. The slot and a drawing moved aside for another
   tab are packed. A saved draft and a .skribl file are not: other readers --
   the server, the Library, the Pad -- read those, and none of them unpacks.

   A page pack() cannot describe stays plain, and a recipe has no points to
   pack. Every reader of a packed record goes through unpackFrames(). */
function packFrames(doc){
  const P = window.SkriblPointPack;
  if(!P || !Array.isArray(doc.frames)) return doc;
  let n = 0;
  for(const f of doc.frames) if(f && Array.isArray(f.strokes)) n += f.strokes.length;
  if(!(n >= P.FROM)) return doc;
  doc.frames = doc.frames.map(f => {
    if(!f || !Array.isArray(f.strokes) || !f.strokes.length) return f;
    const pk = P.pack(f.strokes, Array.isArray(f.strokeGroups) ? f.strokeGroups : []);
    if(!pk) return f;
    const { strokes: _s, strokeGroups: _g, ...rest } = f;
    return Object.assign({ packed: pk }, rest);
  });
  return doc;
}
// Throws on a page that will not read, and when the packer did not load: a
// caller treats that as nothing to restore, never as an empty animation.
function unpackFrames(doc){
  if(!doc || !Array.isArray(doc.frames) || !doc.frames.some(f => f && f.packed)) return doc;
  const P = window.SkriblPointPack;
  if(!P) throw new Error('the animation is packed and lib/pointpack.js did not load');
  doc.frames = doc.frames.map(f => {
    if(!f || !f.packed) return f;
    const u = P.unpack(f.packed);
    const { packed: _p, ...rest } = f;
    return Object.assign({ strokes: u.points, strokeGroups: u.groups }, rest);
  });
  return doc;
}
// localStorage is capped at ~5 MB per origin. A background image and especially a
// music track are stored as base64 data URLs, which inflate the payload by 4/3 and
// blow that budget on their own — a 30s WAV is ~6.7 MB. So: try the full payload,
// and on a quota error fall back to saving everything EXCEPT the media bytes rather
// than losing the whole session. (The Pad never had this bug: its autosave stores
// media metadata only — see serializeAutosave() in app.js, "Metadata only — no bytes".)
function isQuotaError(e){
  return !!e && (e.name === 'QuotaExceededError' || e.code === 22 ||
                 e.name === 'NS_ERROR_DOM_QUOTA_REACHED' || e.code === 1014);
}
let _sessionOwnedDraft = false;   // set on the first non-empty save this session
// THE SLOT IS SHARED WITH OTHER TABS, SO IT IS WRITTEN THROUGH lib/othertab.js
// (SK-AUD-006, T1), as the Pad's is: a save never replaces another tab's
// drawing, it moves it aside, and the next visit offers it. A host's composer
// keeps no Flip draft, so no slot.
const flipSlot = (window.SkriblOtherTab && !FLIP_NO_DRAFT) ? window.SkriblOtherTab.slot(AUTOSAVE_KEY) : null;
/* EACH FILE'S OWN KEY (Dec 26; the developer audit's fifth, on Flip). A photo, a
   song and a wrapping paper are too big for the slot, so their bytes go to this
   browser's store. Until now one place there held the whole flip, its photo inside
   it as text, written again at every save, for every tab and every drawing alike:
   5 MB a line; a drawing come back over another tab's photo; and New pressed before
   a phone had handed the photo back, the flip went to the Studio without it, the
   last way known to lose something.
   Now each has a key of its own ('flip:photo:<id>'), its bytes are written once
   (lib/ownfile.js; the paper's, lib/wrapbytes.js, the Pad's rule), the slot's copy
   names them, and A SAVE IS THAT COPY ALONE. No page deletes bytes: what no copy
   names and no open page holds is the sweep's (lib/othertab.js bytes(), which says
   the rule). A COPY FROM BEFORE names no key: its bytes are read from where they
   were ('flip:draft', the whole flip as it stood; 'flip:music', a song), by name,
   or from where a sweep has moved them, and have a key of their own from the next
   save that lands. A browser with no store to write to keeps the old way: the
   whole of it in the slot, if it fits (saveNow). */
const FLIP_BASES = ['flip:photo', 'flip:music', 'flip:wrap', 'flip:draft'];
const flipBytes = (flipSlot && window.SkriblOtherTab.bytes && window.SkriblDraftStore && window.SkriblOwnFile && window.SkriblWrapBytes && typeof indexedDB !== 'undefined') ? window.SkriblOtherTab.bytes({
  name: AUTOSAVE_KEY,
  store: window.SkriblDraftStore,
  bases: FLIP_BASES,
  texts: () => flipSlot.texts(),
  live: () => flipHolds(),
  legacy: (base, texts) => texts.some((t) => {
    const d = JSON.parse(t), paper = !!(d.wrap && d.wrap.paper && d.wrap.paper.left && !d.wrap.id && !d.wrap.to);   // (a copy that will not read throws: the old key is kept)
    if (!d.mediaInIdb) return false;
    if (base === 'flip:wrap') return paper;
    const song = !!(d.musicMeta && d.musicMeta.name && !d.musicMeta.id);
    return base === 'flip:music' ? song : base === 'flip:draft' && (song || paper || !!(d.photo && d.photo.name && !d.photo.id));
  }),
  loose: ['flip:wrap'],   // a paper has no name: while a copy says one with no key, no paper is taken
  hold: (ids) => flipSlot.hold(ids),
  held: () => flipSlot.held(),
  unhold: () => flipSlot.unhold()
}) : null;
// What this page holds, written yet or not: what is on it, what the store still owes it, and what New has put away, while its Undo can bring it back.
function flipHolds(){
  const b = clearFramesBackup || {}, o = b.owed || {}, f = b.files || {}, id = (m) => (m && (m.id || m.to)) || null;
  return [...flipPhoto.ids(), ...flipSong.ids(), ...flipWrap.ids(), id(pendingPhotoMeta), id(pendingMusicMeta),
          id(o.photo), id(o.music), id(o.wrap), ...flipPhoto.ids(f.photo || null), ...flipSong.ids(f.music || null)].filter(Boolean);
}
let _sweepT = 0;
// (Room made: what the store would not take is offered it again at once.)
function flipSweepSoon(){ if(!flipBytes) return; clearTimeout(_sweepT); _sweepT = setTimeout(() => { flipBytes.sweep().then((gone) => { if(gone.length && filesState() === 'failed') scheduleSave(); }); }, 5000); }
/* A VISIT THAT CANNOT ASK THE STORE (one of the files that do it did not come, or the browser says it has none) GOES ON
   NAMING WHAT THE COPY IT OPENED NAMED, until the person changes it (the cold read of Dec 27, its second). Such a visit
   saves by itself as it opens; it said the photo and the song without their keys, and with that they were nobody's. */
let flipNames = false;
/* A key has just landed: a save names it. Not where the slot is another tab's newer
   flip by now and nothing here is new (flushFlipDraft says the same): its own copy
   is said again where it waits. */
function flipNameSoon(){
  if(!_flipDirty && flipSlot && flipSlot.wouldMove()){ try{ if(!flipSlot.frozen()) flipSlot.amend(JSON.stringify(flipCopy())); }catch(e){ console.error('[skribl] a waiting copy could not be said again:', e); } return; }
  scheduleSave();
}
const flipKeeps = (base, what) => ({ base: base, what: what, bytes: () => flipBytes, changed: () => flipKept(), name: () => flipNameSoon() });
// (lib/ownfile.js did not come: this page keeps none of its own, as one with no store does.)
const keepsNone = () => ({ hold(){}, back(){}, again(){}, there: () => [], ids: () => [], id: () => null, file: () => null, state: () => 'none' });
const flipFile = window.SkriblOwnFile ? window.SkriblOwnFile.keeper : keepsNone;
/* lib/wrapbytes.js DID NOT COME (a weak signal, the first open after an update; the cold read of Dec 27, its first): the
   editor goes on without it. What the copy said of the paper is said again as it was, its key with it, until somebody
   changes the paper; its bytes are neither asked for nor written, and the pill says so. (The Pad has the same, editor_draft.js.) */
function paperStand(cfg) {
  let w = null;
  const W = () => window.SkriblWrapPaper, now = () => (W() && W().keep({ media: false })) || null, no = () => {};
  const owed = () => !!(w && w.paper && w.paper.left && now() === w.paper);
  return { owed, store: no, seek: no, seeking: () => null, there: () => [], forget: () => { if (!owed()) w = null; },
    state: () => !owed() && W() && W().heavy && W().heavy() ? 'failed' : 'none', ids: () => (w ? [w.id || w.to] : []).filter(Boolean),
    say: () => { const p = now(); return p && Object.assign({ paper: p }, owed() && (w.id ? { id: w.id } : w.to ? { to: w.to } : null)); },
    bring: (x) => { w = x && x.paper ? x : null; if (W()) W().restore(w && w.paper); if (owed()) setTimeout(() => cfg.missed(false)); } };
}
const flipPhoto = flipFile(flipKeeps('flip:photo', 'photo'));
const flipSong = flipFile(flipKeeps('flip:music', 'song'));
const flipWrap = (window.SkriblWrapBytes ? window.SkriblWrapBytes.keeper : paperStand)(Object.assign(flipKeeps('flip:wrap', 'paper'), {
  sweep: () => flipSweepSoon(),
  note: () => flipBytes && flipBytes.note(), asked: () => {}, back: () => {},
  missed: (none) => { _storeSaid = none; showAutosaveStatus('saved-no-media'); flipMissing(); },
  // One a copy names with no key: as it stood in the whole flip the code before this kept, else among the papers kept.
  places: () => Promise.all([flipOldWhole(), flipBytes.places('flip:wrap')]).then(([old, list]) =>
    (old && old.wrap && old.wrap.paper ? [{ rec: { json: JSON.stringify(old.wrap.paper) }, id: null }] : []).concat(list))
}));
// The whole flip as the code before this kept it, or null: asked only by a copy that names no key, once for all three of
// its files (a refusal is not remembered, nor is what came: asked again, the store is asked again).
let _oldWhole = null;
function flipOldWhole(){
  return _oldWhole || (_oldWhole = flipBytes.find('flip:draft', null, null).then((f) => f && f.rec && f.rec.json ? JSON.parse(f.rec.json) : null)
    .finally(() => { _oldWhole = null; }));
}
// The slot's copy of the flip on this page. It names what is ON the page, so that is held first: a draft just opened, its
// photo not held yet, was named by the key of the flip that made way for it.
function flipCopy(){ filesOut(); return serializeFlip({ media: false, recipes: true, pack: true }); }
// THE DRAFT'S SHAPE, NOTED BESIDE IT (the calm open, part 2; lib/chromefit.js
// note, which the head loads): its size, its pages and whether there is ink,
// small enough to read before anything paints, so _skribl_fit_early.html lays
// a draft you come back to out in its own shape and keeps the words off a page
// that has a drawing coming. Kept and dropped with the draft itself, below.
const shapeNote = window.SkriblChromeFit;
function slotWrite(text){
  if(FLIP_NO_DRAFT) return;   // the last word for every writer above (FLIP_NO_DRAFT)
  if(flipSlot) flipSlot.write(text); else localStorage.setItem(AUTOSAVE_KEY, text);
  const ink = !(frames.length === 1 && (!frames[0] || !frames[0].strokes || !frames[0].strokes.length) && !bgImage);
  if (shapeNote) shapeNote.note('flip', { w: CW, h: CH, pages: frames.length, ink: ink });
}
function slotRemove(){
  if(flipSlot) flipSlot.remove(); else localStorage.removeItem(AUTOSAVE_KEY);
  if (shapeNote) shapeNote.note('flip', null);
}
/* THE WORDS FIRST (Dec 22; the Pad's rule, editor_draft.js wordsWaiting, and
   the same outside review: a line of a poem typed in Text's box on a blank
   page was gone with the tab, and came back when one line had been drawn
   first). Words typed and not yet written are a line of the page being made,
   so a Flip with only them on their way is not an empty one: it is written
   down, brought back with its paper and its shape, and kept over a page. */
function wordsWaiting(){
  return !!(window.SkriblText && window.SkriblText.words && window.SkriblText.words());
}
/* THE BLOOB: A FLIP'S OWN WORDS, ON THE BACK OF ITS PAPER (FUTURE.md 6az): one for the whole of it, never one a page. ONE KEEPER FOR
   BOTH EDITORS, in the page itself: what they are, where they go and where they do not are said there (_skribl_bloob_keep.html). Here is
   only what Flip knows. In every copy serializeFlip makes, all of them the person's own; in a post only as its maker said on the sheet
   (buildSharePayload), and in nothing else that is handed on (the sheet's `under`).
   (A page from just before may have no keeper, or an older one, its files the new ones already: what it has not is said plainly here, and what a
   copy brought is said again.) */
const bloob = ((ed, b = null) => Object.assign({ goes: false, kept: () => b, laid: (x) => { b = x || null; }, typed: (x) => { b = x; ed.save(); }, real: (x) => x || null,
  said: () => (b ? { bloob: b } : {}), always: (d) => d, small: () => null, rests() {}, side() {}, again() {}, ready: () => Promise.resolve(), shown: () => Promise.resolve(), into: (p) => p,
  told: () => '', tell() {}, over: (d) => ({ told: d.told }), front: () => 'skribl', alone: () => false, seen: () => null,
  stays() { return !!this.kept(); } }, window.SkriblBloobKeep && window.SkriblBloobKeep(ed)))({
  // (New's way back would write over them, and has no end: a line drawn ends it too.)
  save: () => { if(clearFramesBackup && clearFramesBackup.media) invalidateClearUndo(); scheduleSave(); },
  soon: () => { if(_flipDirty) saveWhenLifted(); },
  // (No line, no photo, no song, nor one still on its way back.)
  blank: () => !frames.some(f => f.strokes.length) && !flipHasMedia(),
  bare: () => !frames.some(f => f.strokes.length) && !bgImage && !pendingPhotoMeta,
  began: () => (flipTakes[0] || {}).at,
  say: (words) => chip(words)
});
// Their side is the one that is up: the pages are out of sight, so no key is theirs, and Play is not.
function bloobOn(){ return document.body.classList.contains('on-bloob'); }
function saveNow(){
  if (window.SkriblKeep) { window.SkriblKeep.save(); return; }   // over a host's page (lib/composekeep.js)
  if (FLIP_NO_DRAFT) return;   // compose keeps no draft (see FLIP_COMPOSE), nor Wrap it again
  if (flipSlot && flipSlot.frozen()) return;   // "Open it" is reloading this page (lib/othertab.js)
  _flipDirty = false;
  // Words waiting in Text's box are a page on its way (wordsWaiting, below).
  // ...and a photo or a song alone that has not come back yet is a flip all the same (storeOwes).
  const empty = frames.length === 1 && frames[0].strokes.length === 0 && !bgImage && !musicData && !wordsWaiting() && !_pillPending() && !storeOwes() && !bloob.kept();
  if (empty) {
    // Only clear the slot if THIS session put real work in it — then an empty
    // state is a deliberate clear-all. A session that never owned the slot
    // must leave it alone: flushFlipDraft() runs on visibilitychange, so an
    // idle fresh tab flushes while still empty, and without this gate that
    // flush deleted whatever draft was already in storage. (Same fence as
    // Pad's sessionOwnedDraft in editor_draft.js; found by the v222 release
    // aggregate when the flush ate verify_strokegroups' planted draft.)
    if (!_sessionOwnedDraft) return;
    try { slotRemove(); } catch (_) {}
    holdFiles();   // the draft is gone, and this page holds none of its files: they are the sweep's, once nobody does
    return;
  }
  _sessionOwnedDraft = true;
  // MEDIA BYTES NEVER GO TO localStorage. A background photo and especially a
  // music track are base64 data URLs, inflated 4/3 by the encoding; a 30s WAV
  // is ~6.7 MB on its own. Written there, a ~5 MB origin quota becomes the
  // thing standing between a user and their drawing -- and the budget is
  // SHARED, so Flip's draft sitting on 2.7 MB makes the Pad's autosave fail.
  // So each goes to the store ONCE, under a key of its own (EACH FILE'S OWN
  // KEY, above), and the slot's copy names it.
  holdFiles();
  let text;
  if (!flipBytes && (bgImage || musicData || wrapHeavy())) {
    // Private-mode browsers and disabled IndexedDB have nowhere to put the
    // bytes. Try the old way — the whole payload into localStorage — and let
    // the quota decide. This is the ONLY route that still attempts it.
    // (flipBytes asks for indexedDB itself, not only for lib/draftstore.js,
    // which loads whether or not there is one: verify_fix.py runs its whole
    // context with window.indexedDB undefined.)
    try { slotWrite(JSON.stringify(serializeFlip({ recipes: true, pack: true }))); showAutosaveStatus('saved'); return; }
    catch (e) { if (!isQuotaError(e)) { console.error('[skribl] autosave failed:', e); showAutosaveStatus('failed'); return; } }
  }
  try {
    slotWrite(text = JSON.stringify(flipCopy()));
    showAutosaveStatus(flipStands());
    filesStillThere();
    _again.now();      // ...and what the store still owes the flip
  } catch (e) {
    if (!isQuotaError(e)) { console.error('[skribl] autosave failed:', e); showAutosaveStatus('failed'); return; }
    // The pages alone will not fit: something else on the origin is hogging
    // it. Make room the same way Pad does -- sweep orphaned local-save
    // payloads first (nothing can reach those), then evict the oldest saved
    // Skribl -- and try once more before saying it failed.
    try {
      if (text && window.SkriblPosted && window.SkriblPosted.reclaim && window.SkriblPosted.reclaim(text.length)) {
        slotWrite(text);
        showAutosaveStatus(flipStands());
        return;
      }
    } catch (e3) { /* fall through to the honest failure below */ }
    console.error('[skribl] autosave failed even without media:', e);
    showAutosaveStatus('failed');
  }
}
// A file has just come to the page: its bytes set out now, not at the save (the Pad's rule), so a page put away a moment
// after a pick has them on their way.
function fileCame(){ holdFiles(); scheduleSave(); }
// The photo, the song and the paper as they stand: what is new sets out for the store, what is gone is let go.
function filesOut(){
  if (!flipBytes) return;
  flipPhoto.hold(bgImage, imageName, photoBytes, photoPickedFor);
  flipSong.hold(musicData, musicName, musicBytes, musicPickedFor);
  flipWrap.store();
}
function holdFiles(){
  if (!flipBytes) return;
  filesOut();
  flipBytes.note();
  // What this page held at the last save and does not now (a file taken away or given up, New) is nobody's, perhaps.
  const ids = flipHolds().sort().join();
  if (ids !== _heldAt) { _heldAt = ids; flipSweepSoon(); }
}
let _heldAt = '';
/* A PAGE WITH A FILE IN HAND MAY FIND ITS BYTES GONE (its own note of what it
   holds a week old, it was asleep that long, and another page's sweep; or the
   browser emptying one store and not the other). So after a save that names
   them, now and then, the store is asked, and what is not there is written
   again from what is in hand (the Pad's, editor_draft.js bytesStillThere: the
   same clock, and a store that does not answer is "could not ask", never "not
   there"). */
let _askedAt = -1e12, _asking = false;
function filesStillThere(){
  if (!flipBytes || _asking || performance.now() - _askedAt < 30000) return;
  const asks = [...flipPhoto.there(), ...flipSong.there(), ...flipWrap.there()];
  if (!asks.length) return;
  _asking = true;
  Promise.all(asks).then(() => { _askedAt = performance.now(); }, () => { /* could not ask: asked again at the next save */ }).then(() => { _asking = false; });
}
/* HOW ITS FILES STAND: 'none' (it has none), 'saving' (one is on its way to the
   store), 'durable' (all of them are there), 'failed' (one would not go: the
   pages are kept, that file is not, and the next save tries again). */
let _mediaSpillState = 'none';
function filesState(){
  const all = flipBytes ? [flipPhoto.state(), flipSong.state(), flipWrap.state()] : [];
  return _mediaSpillState = ['failed', 'saving', 'durable'].find((x) => all.includes(x)) || 'none';
}
/* What the pill says of a copy that has just been written. AMBER IS FOR WHAT IS
   TRUE: a file that would not go, or one the flip names and does not have. While
   a write is out it says so, and stays up without fading. What makes a lasting
   amber bearable is that it goes somewhere: the pill opens the drawer with the
   card that puts the file back, and carries its own x (lib/autosavepill.js). */
function flipStands(){
  const st = filesState();
  if (st === 'failed' || (!flipBytes && (bgImage || musicData || wrapHeavy()))) return 'saved-no-media';
  if (st === 'saving') return 'saving';
  return (_pillPending() || (flipWrap.owed() && !flipWrap.seeking())) ? 'saved-no-media' : 'saved';
}
// One of them has landed, or would not: the pill says it if it is still up for this save (never conjured).
function flipKept(){
  const el = document.getElementById('autosaveStatus'), says = flipStands();
  if (el && (!el.hidden || says === 'saved-no-media')) showAutosaveStatus(says);
}
// True while tryRestore() is bringing the photo, the song or the paper back from the store.
let _mediaFetchPending = false;
let _storeSaid = false;   // the store has answered that it has no such paper (and did not only refuse to say)
// Which document is on screen (third review). Opening a saved draft or a file,
// or New Skribl, starts a new one; the boot restore's late IndexedDB answer
// belongs to the document it was asked for and is dropped on any other.
let flipDocGen = 0;
// For lib/report.js: the media store as this session sees it.
window.skriblMediaStoreState = () => 'photo ' + flipPhoto.state() + ', music ' + flipSong.state() + ', paper ' + flipWrap.state();
// Never with the pen down: the Pad's rule (editor_draft.js autosaveWhenLifted,
// the owner's T1 after v326). The debounce starts at a change, so a save could
// land in the middle of the next stroke; it waits for the finger to lift.
function saveWhenLifted(){
  if(drawing){ _saveT = setTimeout(saveWhenLifted, 250); return; }
  saveNow();
}
// Flush NOW — the 800ms debounce must never be a loss window (review P0-2).
// saveNow() is synchronous for the localStorage half; a file's bytes went to
// the store when the file came, and nothing here waits on them.
function flushFlipDraft(){
  clearTimeout(_saveT);
  if (window.SkriblKeep) { window.SkriblKeep.flush(); return; }
  // Nothing new, and the slot holds another tab's newer drawing: leave it the
  // newest (lib/othertab.js, T1), as the Pad's flush does, this one waiting
  // beside it if nothing of it is there.
  if (!_flipDirty && flipSlot && flipSlot.wouldMove()) { flipSlot.aside(); return; }
  try { saveNow(); } catch(_) {}
}
window.addEventListener('pagehide', flushFlipDraft);
document.addEventListener('visibilitychange', () => {
  if (document.visibilityState === 'hidden') flushFlipDraft();
});
// Autosave status pill (ported from the Pad): "Saving…" while pending, then "Saved".
/* Is there media the session has LOST, as opposed to media it merely could not
   make durable? Only the first has anything to re-add. */
function _pillPending(){
  return (pendingMusicMeta && !musicData) || (pendingPhotoMeta && !bgImage);
}
/* WHAT THE STORE STILL OWES THIS FLIP: its read is out, or did not bring back
   everything the copy names (late, or refused once). THOSE BYTES ARE STILL ITS
   OWN (Dec 26): until they are back, or given up (the x, or the card's
   Dismiss), every copy goes on naming them, and nothing takes what a copy
   names. */
function storeOwes(){
  return _mediaFetchPending || _pillPending() || flipWrap.owed();
}

/* The pill itself — its five states, the wording, and the way out — is
   lib/autosavepill.js since v294, one owner for both editors. Flip hands it the
   three facts only Flip knows: whether media is LOST (as opposed to merely not
   durable), which drawer holds the card that puts it back, and how to give up
   on it. Dismiss does exactly what the card's own Dismiss does. */
if (window.SkriblAutosavePill) window.SkriblAutosavePill.configure({
  pending: _pillPending,
  open: function(){
    refreshPendingCards();
    // Music first only because a session can be missing both and one drawer has
    // to come up; the other card is still one tap away and its own dot marks it.
    _flipDrawerCtl.open((pendingMusicMeta && !musicData) ? 'music' : 'photo');
  },
  dismiss: function(){ pendingMusicMeta=null; pendingPhotoMeta=null; refreshPendingCards(); scheduleSave(); }
});
function showAutosaveStatus(state){
  if(window.SkriblAutosavePill) window.SkriblAutosavePill.show(state);
  if(state !== 'saving') noteLength(/^saved/.test(state));
}
/* THE NOTE NEAR THE LIMIT, the Pad's (editor_draft.js noteLength), counting
   pages: at 90% of what a Flip can hold, by its points or its pages, whichever
   runs out first, how many more pages fit at its own average; at the limit,
   that it is all still saved here. Said in the chip, where "Draft restored" is. */
// var, not const: hoisted, so a save reported before this line runs finds no note rather than throwing.
var _lengthNote = (window.SkriblPointBudget && window.SkriblPointBudget.note) ? window.SkriblPointBudget.note() : null;
function noteLength(saved){
  if(!_lengthNote) return;
  const B = window.SkriblPointBudget, share = B.docShare(frames);
  const lv = _lengthNote.tell(share);
  if(lv) chip(B.noteWords(lv, share, frames.length, 'page', saved));
}
// Export progress overlay + cancel.
let _exportAbort=false;
// THE PROGRESS OVERLAY IS A DIALOG (v320). It covers the whole editor with a
// Cancel in it, and until verify_a11y's layer sweep found it, Tab walked
// straight past Cancel into the toolbar underneath -- mid-export. The modal
// owner keeps focus on it; Escape is Cancel, as it is for every other sheet.
function exportShow(label){ _exportAbort=false; const o=document.getElementById('flipExport'); if(!o) return;
  document.getElementById('flipExportLabel').textContent=label||'Exporting…'; document.getElementById('flipExportFill').style.width='0%';
  const was=o.hidden; o.hidden=false; if(was && window.SkriblModal) window.SkriblModal.open(o); }
function exportSet(frac, label){ const f=document.getElementById('flipExportFill'); if(f) f.style.width=(Math.max(0,Math.min(1,frac))*100)+'%'; if(label){ const l=document.getElementById('flipExportLabel'); if(l) l.textContent=label; } }
function exportHide(){ const o=document.getElementById('flipExport'); if(!o || o.hidden) return;
  const inside=o.contains(document.activeElement); o.hidden=true;
  if(inside && window.SkriblModal) window.SkriblModal.close(o); }
function applyPayload(d, boot){
  actionLog.length=0; redoStack.length=0;   // a new document, no history (clearAllPages says why)
  // Adopt the loaded draft's name into the tab (blank keeps the auto-default).
  if(window.SkriblName && d && d.title && !/^Untitled Skribl$/.test(d.title)) window.SkriblName.set(d.title);
  // Restore the saved canvas size first, so frames/thumbs build at the right
  // dimensions. silent: the boot path (and the caller) renders straight after.
  if(d && d.canvasSize && d.canvasSize.cssWidth && d.canvasSize.cssHeight){
    applyCanvasSize(d.canvasSize.cssWidth, d.canvasSize.cssHeight, {silent:true});
  }
  if (!d || !Array.isArray(d.frames) || !d.frames.length) return false;
  flipTakes = flipTakesOf(d);   // when it was worked on: a draft's, none for anything else
  frames = d.frames.map(f => {
    // A RECIPE, not a page: {k, n, passes} and no strokes. Held aside here and
    // rebuilt below, once its neighbours are real frames.
    if (f && f.gen && !Array.isArray(f.strokeGroups)) {
      return { strokes: [], strokeGroups: [], hold: frameHold(f),
               __gen: f.gen, __draw: !!f.draw };
    }
    if (Array.isArray(f.strokeGroups)) {
      // current pad-format frame. Healed rather than trusted: a draft written
      // mid-stroke by an older build restores permanently unshareable, and the
      // user has no way to see why or to repair it. See healFrame.
      return healFrame(f);
    }
    // migrate the old prototype shape: [{color,size,erase,pts:[{x,y}]}]
    const flat = [], groups = [];
    (Array.isArray(f.strokes) ? f.strokes : []).forEach(st => {
      const pts = st.pts || [];
      pts.forEach((p, i) => flat.push({ x: p.x, y: p.y, color: st.color, size: st.size,
        t: 0, erase: !!st.erase, ...(i === 0 ? { start: true } : {}) }));
      if (pts.length) groups.push(pts.length);
    });
    return { strokes: flat, strokeGroups: groups, hold: frameHold(f) };
  });
  /* Rebuild the recipes. Left to right, so a page always sees real neighbours:
     a smear is inserted BETWEEN two pages and two of them are never adjacent,
     and if the pages around one ever did move, the save that noticed would have
     written its strokes out in full instead of a recipe.

     IF A REBUILD FAILS the page comes back empty rather than wrong, and that is
     the honest failure for this: the strokes are not stored, so there is nothing
     to fall back to. The save-time fingerprints are what make it unlikely --
     they refuse the recipe unless this page and both its neighbours are exactly
     what they were when it was generated. */
  for (let i = 0; i < frames.length; i++) {
    const g = frames[i] && frames[i].__gen;
    if (!g) continue;
    const prev = frames[i - 1], next = frames[i + 1];
    const hold = frames[i].hold, draw = frames[i].__draw;
    let built = null;
    if (prev && next && !prev.__gen && !next.__gen
        && prev.strokes && prev.strokes.length && next.strokes && next.strokes.length) {
      try { built = buildTween(prev, next, g); } catch (_) { built = null; }
    }
    if (built) {
      built.hold = hold;
      if (draw) built.draw = true;
      // Re-stamped so the NEXT save can store this as a recipe too, rather than
      // paying full price for it once and then for ever.
      const r2 = genRecipe.get(built);
      if (r2) { r2.print = genPrint(built); r2.a = genPrint(prev); r2.b = genPrint(next); }
      frames[i] = built;
    } else {
      delete frames[i].__gen; delete frames[i].__draw;
      if (draw) frames[i].draw = true;
    }
  }
  // Lines and no takes: begun before they were kept (flipTakes says what that counts as).
  flipBefore = !flipTakes.length && frames.some(f => f.strokes && f.strokes.length);
  idx = Math.min(d.editIdx != null ? d.editIdx : (d.idx || 0), frames.length - 1);
  const savedBg = (d.frames[0] && d.frames[0].background) || d.background;
  if (typeof savedBg === 'string' && /^#[0-9a-f]{6}$/i.test(savedBg)) bgColor = savedBg;
  // Its paper: the draft's own key, or a posted page's (background.grain); Plain without.
  {
    const g = typeof d.grain === 'string' ? d.grain : (savedBg && typeof savedBg === 'object' ? savedBg.grain : '');
    bgGrain = typeof g === 'string' ? g.slice(0, 24) : '';
    if (grainRow) grainRow.show(bgGrain);
  }
  bgImage  = (typeof d.bgImage === 'string' && d.bgImage.slice(0,10) === 'data:image') ? d.bgImage : null;
  forgetMusicBytes();   // a new document: the last song's bytes were its own
  // ...and it owes nothing of the last one's (a photo that had not come back was laid under the draft opened over it), nor
  // was anything on it picked for the last one's record. What a copy says is still to come is said after this (tryRestore).
  photoPickedFor = musicPickedFor = pendingPhotoMeta = pendingMusicMeta = null;
  musicData = (typeof d.music === 'string' && d.music.slice(0,10) === 'data:audio') ? d.music : null;
  musicFresh = false;   // a draft's loop is its own, never Skribl's pick over it
  const ph = d.photo || {};
  // Was ['cover','contain','fill'], which rejected the 'stretch' this file
  // itself posts and silently downgraded it to 'cover'.
  photoFit = localFit(ph.fit);
  photoOpacity = typeof ph.opacity==='number' ? ph.opacity : 1;
  photoBlur = typeof ph.blur==='number' ? ph.blur : 0;
  photoZoom = typeof ph.zoom==='number' ? ph.zoom : 1;
  photoOffX = typeof ph.offX==='number' ? ph.offX : 0.5;
  photoOffY = typeof ph.offY==='number' ? ph.offY : 0.5;
  photoEnabled = ph.enabled!==false; reposMode=false;
  imageName = typeof ph.name==='string' ? ph.name : '';
  const mm = d.musicMeta || {};
  musicEnabled = mm.enabled!==false;
  trimStart = typeof mm.trimStart==='number' ? mm.trimStart : 0;
  trimEnd = typeof mm.trimEnd==='number' ? mm.trimEnd : null;
  loopCrossfadeMs = typeof mm.crossfadeMs==='number' ? mm.crossfadeMs : 0;
  musicTempo = window.SkriblMusicDrawer ? window.SkriblMusicDrawer.tempoFrom(mm.tempo) : null;
  loopCutOnSilence = mm.cut === true;
  musicName = typeof mm.name==='string' ? mm.name : '';
  currentAudioBuffer = null; resetMusicView();   // whole loop, 1x: on the cells too, where Start or End stayed lit on a new track
  /* A SUBDIVIDED DOCUMENT IS A VALID DOCUMENT. This took only 6, 12 and 24 and
     silently dropped anything else, so a 48fps file loaded at whatever fps the
     editor happened to be on while its holds -- written for 48 -- survived. That
     is a document that plays at a different speed than it was saved at, with no
     error. lib/holdtiming.js's fpsOf() has always accepted any positive rate;
     only this gate did not. The seg lights by POSE rate, not by stored fps. */
  const _sd = Math.round(Number(d.subdiv));
  subdiv = (isFinite(_sd) && _sd >= 1) ? _sd : 1;
  const _f = Number(d.fps);
  if (isFinite(_f) && _f > 0) {
    fps = _f;
    syncFpsSeg();   // lights the pose rate, or says what it is when no button names it
  }
  // The loop comes back as written, and only if the lib accepts it for these
  // pages; anything else reads as no loop, as an unparseable hold reads as 1.
  docLoop = (d.loop && window.SkriblHold && window.SkriblHold.loopOf(d.loop, frames.length)) ? d.loop : null;
  docPlaysLoop = d.playLoop === true;   // ...and whether the whole of it plays on a loop (Plays)
  docUnder = (d.under && window.SkriblHold && window.SkriblHold.underOf && window.SkriblHold.underOf(d.under, frames.length)) ? d.under : null;
  wrapFrame = (d.wrap && Number.isInteger(d.wrap.page) && d.wrap.page >= 0 && d.wrap.page < frames.length) ? frames[d.wrap.page] : null;
  // ...and its wrapping paper (Wrap, step 2): a draft or a backup opens wrapped
  // as it was saved, one with none unwrapped (Wrap it again restores the
  // post's own after this, lib/rewrap.js).
  if(window.SkriblWrapPaper) window.SkriblWrapPaper.restore(d.wrap && d.wrap.paper);
  if(postUI && d.post) postUI.typed(d.post);   // ...and what was typed on the Post sheet
  if(d.text && window.SkriblText && !window.SkriblText.words()) window.SkriblText.restore(d.text);   // ...and in Text's box
  // Beat comes back with the document, the speed it was posted at refitted to
  // the pages and the beat it came with.
  beatBars = beatOf(d.beat);
  beatRefit();
  bloob.laid(d.bloob, !boot, d.told, d.toldWas);   // ...and the words on its back, or none (which side is up as Flip opens is the boot's to say), and those that say what it shows
  return frames.some(f => f.strokes.length);
}
/* WHAT A COPY NAMES, BROUGHT BACK FROM THE STORE. The pages are the slot's own
   copy, always, and are on the page already (tryRestore); this brings only what
   a copy leaves out: its photo, its song and its wrapping paper, each asked for
   by the key it names. One from before there were keys names none: its photo is
   in the whole flip kept then, by name, and its song there or beside it.
   NOTHING THE PAGE HAS ALREADY IS WRITTEN OVER. A photo or a song chosen or taken
   away meanwhile is the person's newer word on it, even before its bytes have
   landed; and another document since the asking wants none of it. (Until Dec 26
   one record held them all, and a comparison of the slot's text as it was when
   the read began refused the lot whenever a save had landed in between: every
   save rewrites savedAt, so the photo never came back from a restore that did
   nothing wrong.)
   A PLACE THAT WOULD NOT ANSWER IS NOT "NOT THERE": the flip goes on naming what
   it named, and the pill says it is missing (storeOwes). */
function bringFiles(d){
  if (!d.mediaInIdb) return;
  if (!flipBytes) {
    flipNames = true;
    if (d.wrap && d.wrap.paper && d.wrap.paper.left) flipWrap.bring(d.wrap);
    setTimeout(() => { if (storeOwes()) showAutosaveStatus('saved-no-media'); });
    return;
  }
  flipAsking();
  const gen = flipDocGen, imgSeq = imageSelectionSeq, musSeq = musicSelectionSeq;
  const under = (base, id) => window.SkriblDraftStore.get(flipBytes.key(base, id)).then((r) => r && r.blob ? r : null);
  const asText = (r) => dataURLOf(r.type && r.type !== r.blob.type ? new Blob([r.blob], { type: r.type }) : r.blob).then((text) => ({ text: text, blob: r.blob }));
  const photo = (m) => !(m && (m.id || m.name)) ? null
    : m.id ? under('flip:photo', m.id).then((r) => r && asText(r))
    : flipOldWhole().then((old) => old && old.photo && old.photo.name === m.name && old.bgImage ? { text: old.bgImage } : null);
  const song = (m) => !(m && (m.id || m.name)) ? null
    : m.id ? under('flip:music', m.id).then((r) => r && asText(r))
    : flipOldWhole().then((old) => old && old.musicMeta && old.musicMeta.name === m.name && typeof old.music === 'string' ? { text: old.music }
      : flipBytes.find('flip:music', null, m.name).then((f) => f && f.rec.blob && f.rec.name === m.name ? asText(f.rec) : null));
  // (undefined: refused, or late, and asked for again; null: the store has answered, and has none.)
  const each = (ask) => Promise.resolve().then(ask).catch((e) => { console.error('[skribl] a flip\u2019s own file could not be read:', e); });
  _mediaFetchPending = true;
  Promise.all([each(() => photo(d.photo)), each(() => song(d.musicMeta))]).then(([p, m]) => {
    if (gen !== flipDocGen) return;
    if (d.photo) _saidNone.photo = p === null;
    if (d.musicMeta) _saidNone.song = m === null;
    let touched = false;
    if (m && !musicData && musSeq === musicSelectionSeq && m.text.slice(0, 10) === 'data:audio') {
      forgetMusicBytes(); musicData = m.text;
      if (m.blob) { musicBlob = m.blob; musicBlobFor = m.text; }
      flipSong.back(m.text, d.musicMeta.name, musicBytes, d.musicMeta.id);
      pendingMusicMeta = null; touched = true;
    }
    if (p && !bgImage && imgSeq === imageSelectionSeq && p.text.slice(0, 10) === 'data:image') {
      bgImage = p.text;
      if (p.blob) { photoBlob = p.blob; photoBlobFor = p.text; }
      flipPhoto.back(p.text, d.photo.name, photoBytes, d.photo.id);
      pendingPhotoMeta = null; touched = true;
    }
    if (!touched) return;
    // Mirror the draft-FILE load tail (loadDraftFile below): restore the
    // image OBJECT and DECODE the audio — without the decode a restored
    // draft posts the whole sample instead of the cropped loop (measured
    // there: 3,528,082 B vs 588,082 B for the same 5s loop) and shows a
    // blank waveform. Then refresh the media UI, or the drawer dots and
    // re-add cards keep describing the media-less record this replaced.
    loadBgImageObj(() => { applyBg(); render(); });
    ensureAudio();
    if (musicData) decodeForWaveform();
    fitPad(); buildStrip(); render(); sizeFill(); setBg(bgColor); syncMediaUI();
  }).catch((e) => { console.error('[skribl] a flip\u2019s own files could not be laid back:', e); }).finally(() => {
    _mediaFetchPending = false;
    flipBytes.note();
    if (storeOwes() && !flipWrap.seeking()) showAutosaveStatus('saved-no-media');   // said as it opens, as the Pad says it, not at the next save
    flipMissing();
  });
  if (d.wrap && d.wrap.paper && (d.wrap.paper.left || !window.SkriblWrapPaper)) flipWrap.bring(d.wrap);
}
/* THE STORE IS ASKED AGAIN for what it still owes the flip (Dec 29; when, and when not, is both editors' one: lib/othertab.js again). Flip asked for a
   flip's photo, its song and its paper once, as it opened, and when that one answer was late or refused "Media missing" stood for the whole visit over
   bytes that were kept. Not by itself where the store has ANSWERED that it has none. */
const _saidNone = { photo: false, song: false };      // (the paper's own is _storeSaid)
// What is owed still, and might come: `sure`, somebody is looking, so it is asked whatever it said before.
function owes(sure){
  return { photo: !bgImage && (sure || !_saidNone.photo) ? pendingPhotoMeta : null, musicMeta: !musicData && (sure || !_saidNone.song) ? pendingMusicMeta : null,
           paper: flipWrap.owed() && !flipWrap.seeking() && (sure || !_storeSaid) };
}
const _again = (window.SkriblOtherTab && SkriblOtherTab.again || (() => ({ now() {}, later() {}, afresh() {} })))({
  may: () => !!flipBytes && !_mediaFetchPending,
  moved: () => !_flipDirty && flipSlot.wouldMove(),
  down: () => drawing,
  ask: (sure) => {
    const o = owes(sure);
    if(o.photo || o.musicMeta) bringFiles({ mediaInIdb: true, photo: o.photo, musicMeta: o.musicMeta });
    if(o.paper) flipWrap.seek();
  }
});
// Another flip on the pages: its own three askings.
let _askedGen = -1;
function flipAsking(){ if(_askedGen === flipDocGen) return; _askedGen = flipDocGen; _again.afresh(); _saidNone.photo = _saidNone.song = false; }
// Something of it did not come: asked for again, where it might.
function flipMissing(){ flipAsking(); const o = owes(); if(o.photo || o.musicMeta || o.paper) _again.later(); }
// The flip this browser kept, brought back as Flip opens. The settings of a
// photo or a song it names survive whatever becomes of the bytes: until those are
// back the drawers show a "Re-add" card, the Pad's.
let leftOn = '';   // the side the copy brought back was left on (THE BLOOB)
function tryRestore(){
  if (FLIP_NO_DRAFT) return false;   // compose starts blank; the host holds the work (and Wrap it again lays the post)
  try {
    const raw = localStorage.getItem(AUTOSAVE_KEY);
    if (!raw) return false;
    const d = JSON.parse(raw);
    // Before anything else is taken from it: a record that will not read
    // restores nothing, and leaves the slot alone (the session owns nothing).
    try { unpackFrames(d); }
    catch (e) {
      console.error('[skribl] the saved animation could not be read:', e);
      // (Kept, and what unpacks it did not come: said, as the Pad says it, editor_draft.js.)
      if (!window.SkriblPointPack) setTimeout(() => chip('Your last Flip is safe. It couldn\u2019t be opened just now.', { label: 'Try again', onClick: () => location.reload() }));
      return false;
    }
    // A draft of words alone, waiting in Text's box, is one brought back too
    // (wordsWaiting): owned, said, and on the paper and the shape it had.
    const ok = applyPayload(d, true) || !!(d.text && window.SkriblText) || !!bloob.kept();
    leftOn = d.side;
    if (d.mediaOmitted) {
      // (One the copy holds itself is here already: a page with no store writes what it can into the copy.)
      pendingMusicMeta = (!musicData && d.musicMeta && (d.musicMeta.name || d.musicMeta.id)) ? d.musicMeta : null;
      pendingPhotoMeta = (!bgImage && d.photo && (d.photo.name || d.photo.id)) ? d.photo : null;
      bringFiles(d);
    }
    if (!window.SkriblWrapPaper && !flipWrap.owed() && d.wrap) flipWrap.bring(d.wrap);   // (its paper is said again as it was: lib/wrapbytes.js)
    // A successful restore is taking OWNERSHIP of the slot: the session now
    // holds its content, so clearing everything and flushing empty is a
    // deliberate clear and may remove the key — even inside the first save's
    // debounce window (verify_fix TEST 5 hits exactly that window). A record
    // this function REJECTS confers nothing: the tab is still empty, still
    // doesn't own the slot, and the idle-flush fence keeps protecting it.
    if (ok || storeOwes()) { _sessionOwnedDraft = true; if (flipSlot) flipSlot.adopt(); }
    return ok;
  } catch (e) { return false; }
}
// action, when given, is { label, onClick }: a button in the chip, as the Pad's
// toast has (app.js showToast), for New Skribl's Undo and Redo (lib/newundo.js).
// The chip lets the canvas have every other touch; the button takes its own.
function chip(msg, action){
  const el = document.getElementById('flipChip');
  el.textContent = msg;
  let holdMs = 2800;   // the Pad's (app.js showToast): one bubble, one time to read it
  if(action && action.label && typeof action.onClick === 'function'){
    const btn = document.createElement('button');
    btn.type = 'button'; btn.className = 'toast-action'; btn.textContent = action.label;
    btn.addEventListener('click', ()=>{ clearTimeout(el._t); el.classList.remove('show'); action.onClick(); });
    el.appendChild(btn);
    holdMs = 7000;   // an offer to undo needs time to read and reach, as the Pad's
  }
  /* JUST UNDER THE HEADER, NEVER ON THE DOCK (owner, iPhone: "the blur undone
     toast is right on top of the undo button preventing rapid undos"). It sat
     18px off the bottom of the screen, which on a phone is the dock -- so
     "Blur undone" covered Undo, the control it was answering, at the moment
     the next press is most likely. The Pad took its toast off the controls in
     v315 (app.js showToast: A TOAST NEVER COVERS A CONTROL) and puts it just
     under the header; this is the same place, measured the same way, with the
     same fallback when the header is off screen. A drawer scrolled into has
     the dock right under the header, pinned there (lib/drawerdetent.js),
     where the chip sat on the dock again: wherever the chip just under the
     header would reach the dock, it goes under the dock. */
  const h = document.querySelector('.flip-app .header'), r = h && h.getBoundingClientRect();
  const d = document.querySelector('.flip-tools'), dr = d && d.getClientRects().length ? d.getBoundingClientRect() : null;
  let y = r && r.bottom > 0 ? r.bottom : 0;
  if (y && dr && dr.top < y + 8 + el.offsetHeight) y = Math.max(y, dr.bottom);
  el.style.top = y ? Math.round(y + 8) + 'px' : '';
  el.classList.add('show');
  clearTimeout(el._t); el._t = setTimeout(()=>el.classList.remove('show'), holdMs);
  chipFresh = true; setTimeout(()=>{ chipFresh = false; }, 0);
}
/* A CHIP THAT WAS UP STEPS ASIDE WHEN SOMETHING OPENS OVER THE PAGE, as the
   Pad's toast does (editor_menu.js, the reason there) and a tip does
   (lib/hints.js). Its Undo, if it has one, goes with it: hidden once it has
   faded (flip.css, .flip-chip:not(.show) .toast-action).
   "Draft restored" was still up when Tune opened on a phone, on its Speed
   buttons (main's verify_contrast after #782). One shown while a drawer or
   sheet is open stays, and so does one shown in the same task as it opening:
   both are about that surface. lib/opensurfaces.js says when. */
var chipFresh;   // var with no value: hoisted, so a chip said before this line keeps its mark
document.addEventListener('skribl:opened', ()=>{
  const el = document.getElementById('flipChip');
  if(chipFresh || !el || !el.classList.contains('show')) return;
  clearTimeout(el._t); el.classList.remove('show');
});
// The blank-page whisper (Pad's .canvas-empty-hint, same treatment): visible
// only while the document is genuinely empty — one page, no strokes, no photo.
// Re-evaluated on every scheduled save, and yanked on pointerdown so it is not
// sitting under the first stroke while it is being drawn.
function updateFlipEmptyHint(){
  const el = document.getElementById('flipEmptyHint'); if(!el) return;
  const empty = frames.length === 1
    && (!frames[0] || !frames[0].strokes || !frames[0].strokes.length)
    && !bgImage;
  el.classList.toggle('hidden', !empty);
}

/* ---- render primitives — the pad's exact dispatch (start-flag on flat points) ---- */
/* THE PENS ON THE PAPERS (B: the owner's "Yes to all", Dec 15; the Pad's
   penOn, app.js): a line's pen, noted on its first point, meets the Flip's
   paper, asked of lib/grain.js (pen) where a dot or a line is painted. True
   when the pen painted it (a Pencil's graphite on the paper's hills), false
   when the caller paints the line (Ink lays its feather under it first) or
   no paper changes it. */
function drawDot(c, x, y, col, s, erase, pen){
  if(!erase && pen && bgGrain && window.SkriblGrain && window.SkriblGrain.pen(c, bgGrain, CW, CH, pen, col, s, x, y)) return;
  c.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
  c.beginPath(); c.arc(x,y,s/2,0,Math.PI*2); c.fillStyle = erase ? '#000' : col; c.fill();
  c.globalCompositeOperation = 'source-over';
}
/* THE MIRROR IS LIVE FOR ONE STROKE: the one under the pen. Its reflected
   points do not exist until endStroke pushes them, so drawLine paints its
   reflections. Every FINISHED stroke already carries its reflected copies as
   strokes of its own, and reflecting those again painted each segment four
   times on both axes: see-through ink compounded to near-opaque, and a page
   drawn with the mirror off grew strokes it does not contain in the editor and
   in every GIF and video frame rendered while the mirror was on. The player
   never reflects, so the post was right and the editor was not. paintStatic
   raises this for the live stroke only; the shape preview raises it for the
   outline it draws. */
let _mirrorLiveSeg = false, _liveHead = null;
function _mirrorLive(){ return _mirrorLiveSeg && !!(window.SkriblMirror && SkriblMirror.active()); }
function drawLine(c, x1,y1,x2,y2, col, s, erase, pen){
  // Live mirror feedback — see the note in endStroke about why the POINTS are
  // generated there and not here.
  if(_mirrorLive() && !_mirrorPainting){
    _mirrorPainting = true;
    try {
      const _a = SkriblMirror.reflect({x:x1,y:y1}, CW, CH);
      const _b = SkriblMirror.reflect({x:x2,y:y2}, CW, CH);
      for(let _i=0;_i<_a.length;_i++) drawLine(c, _a[_i].x,_a[_i].y,_b[_i].x,_b[_i].y, col, s, erase, pen);
    } finally { _mirrorPainting = false; }
  }
  if(!erase && pen && bgGrain && window.SkriblGrain && window.SkriblGrain.pen(c, bgGrain, CW, CH, pen, col, s, x1, y1, x2, y2)) return;
  c.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
  c.strokeStyle = erase ? '#000' : col; c.lineWidth = s; c.lineCap='round'; c.lineJoin='round';
  c.beginPath(); c.moveTo(x1,y1); c.lineTo(x2,y2); c.stroke();
  c.globalCompositeOperation = 'source-over';
}
// Alpha helpers: opacity rides inside the per-point color as rgba(). A stroke with
// alpha < 1 is drawn SOLID onto a temp layer, then composited ONCE at that alpha, so
// overlapping dots/joints within the stroke don't stack into darker blobs (the pad's
// wet/dry idea). Fully-opaque and erase strokes draw straight through as before.
/* ANCHORED, and rgba only. Unanchored `rgba?\([^)]*,\s*([\d.]+)\s*\)` also
   matched rgb(): the greedy [^)]* let the BLUE channel land in the alpha group,
   so alphaOf('rgb(255,176,32)') returned 32. Harmless for the layering decision
   it was written for — 32 is not < 1, so the stroke read as opaque, which is
   correct — and quietly wrong everywhere else. tweenFade multiplied by it and
   clamped, so an in-between of any drawing whose colours were stored as rgb()
   came out FULLY OPAQUE: a stack of solid copies with no exposure at all. Not
   reachable through Flip's own pen, which is always hex, but strokes also
   arrive from loaded .skribl files and posted payloads, and the server does not
   validate colour strings.
   app.js's parseStrokeAlpha has always been anchored. This is the same rule. */
function alphaOf(col){
  if(typeof col !== 'string') return 1;
  const m = col.match(/^rgba\(\s*[\d.]+\s*,\s*[\d.]+\s*,\s*[\d.]+\s*,\s*([\d.]+)\s*\)$/i);
  return m ? Math.max(0, Math.min(1, parseFloat(m[1]))) : 1;
}
/* The alpha a stroke carries in ANY form the payload may hold it in, including
   the 8-digit hex the in-between itself writes. Deliberately separate from
   alphaOf(): alphaOf drives the LAYERING decision, and teaching it about
   #rrggbbaa would put every in-between back on the expensive per-stroke path
   that made playback stall. This one is for composing colours, not costing
   them. */
function strokeAlphaOf(col){
  if(typeof col !== 'string') return 1;
  const h = /^#[0-9a-f]{6}([0-9a-f]{2})$/i.exec(col.trim());
  if(h) return parseInt(h[1], 16) / 255;
  return alphaOf(col);
}
/* SOLID MEANS SOLID IN EVERY SPELLING. The layer below paints a run at full
   strength and composites it once, so anything left translucent here is
   attenuated TWICE. rgba() was the only spelling that could reach this, because
   alphaOf does not see hex-8 and so a hex-8 run was never layered -- until the
   field-tool case below started layering exactly those. Measured when it was
   missing: a run written at alpha 0.031 composited to 0 rather than 8, i.e. it
   vanished. */
function solidOf(col){
  if(typeof col==='string'){
    const m=col.match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i);
    if(m) return 'rgb('+m[1]+', '+m[2]+', '+m[3]+')';
    const h=col.trim().match(/^#([0-9a-f]{6})[0-9a-f]{2}$/i);
    if(h) return '#'+h[1];
  }
  return col;
}
/* Inline fallback for lib/strokelayers.js's uniformRun, as elsewhere in this
   file. The note beside it there is the reasoning. */
function _uniformRun(seg, alphaFn){
  if(!seg || seg.length < 2) return 0;
  const p = seg[0];
  if(p.erase) return 0;
  const a = alphaFn(p.color);
  if(!(a < 1)) return 0;
  for(let i = 1; i < seg.length; i++){
    const q = seg[i];
    if(q.erase || q.color !== p.color || q.size !== p.size) return 0;
  }
  return a;
}
/* Inline fallback for lib/strokelayers.js's uniformAlpha, as above. The note
   beside it there is the reasoning and the measurements. */
function _uniformAlpha(seg, alphaFn){
  if(!seg || seg.length < 2) return 0;
  const p = seg[0];
  if(p.erase) return 0;
  const a = alphaFn(p.color);
  if(!(a < 1)) return 0;
  for(let i = 1; i < seg.length; i++){
    const q = seg[i];
    if(q.erase || alphaFn(q.color) !== a) return 0;
  }
  return a;
}
function _uniRunFn(){
  return (typeof window !== 'undefined' && window.SkriblStrokeLayers
          && window.SkriblStrokeLayers.uniformRun)
    ? window.SkriblStrokeLayers.uniformRun : _uniformRun;
}
function _uniAlphaFn(){
  return (typeof window !== 'undefined' && window.SkriblStrokeLayers
          && window.SkriblStrokeLayers.uniformAlpha)
    ? window.SkriblStrokeLayers.uniformAlpha : _uniformAlpha;
}
function paintSeg(c, seg, solid){
  // A pen's line on a paper walks, with its pen (drawDot, drawLine).
  const pen = bgGrain && window.SkriblGrain ? seg[0].pen : null;
  /* ONE PATH when the run can take it -- see lib/strokelayers.js. Skipped when
     `solid` is set, because that is the layer already doing this job and the
     colour it hands down is opaque; and skipped while the mirror is live,
     because drawLine paints the reflections and a path that goes around it
     would drop them. */
  if(!solid && !pen && !_mirrorLive()){
    const _fn = (typeof window !== 'undefined' && window.SkriblStrokeLayers
                 && window.SkriblStrokeLayers.uniformRun)
      ? window.SkriblStrokeLayers.uniformRun : _uniformRun;
    if(_fn(seg, strokeAlphaOf)){
      const p = seg[0];
      c.strokeStyle = p.color; c.lineWidth = p.size;
      c.lineCap = 'round'; c.lineJoin = 'round';
      c.beginPath(); c.moveTo(seg[0].x, seg[0].y);
      for(let i = 1; i < seg.length; i++) c.lineTo(seg[i].x, seg[i].y);
      c.stroke();
      return;
    }
  }
  for (let i = 0; i < seg.length; i++) {
    const p = seg[i]; const col = solid ? solidOf(p.color) : p.color;
    if (i === 0) drawDot(c, p.x, p.y, col, p.size, p.erase, pen);
    else { const pv = seg[i-1]; drawLine(c, pv.x, pv.y, p.x, p.y, col, p.size, p.erase, pen); }
  }
}
/* HOW MUCH LAYERING ONE FRAME CAN AFFORD.

   Layering costs a full-canvas round trip per translucent stroke -- clear,
   redraw, composite -- so its price is per STROKE and it scales with nothing
   the user can see. Measured at 816x612: about 1.4 ms each. A frame with a
   dozen is free; a frame with 162 spends 220 ms and cannot be played, which is
   how an in-between generated before v239 behaves. Those pages are already
   saved in people's drafts, so fixing the generator was not enough on its own.

   Past the budget the whole frame paints direct. The difference that gives up
   is beading where a stroke crosses itself -- measured at a median of 3 per
   channel and +3% ink on a real exposure, against a stall you cannot miss. The
   guard is deliberately well above anything hand-drawn: a frame would need two
   dozen separate see-through strokes to reach it, and at that point the frame
   is compositing more than it is drawing. */
const LAYER_BUDGET = 24;
function layerableCount(strokeArr, anyAlphaFn){
  // Inline fallback for lib/strokelayers.js overBudget, same two predicates:
  // rgba() below 1, or a run that is one alpha without being one path.
  let n = 0, i = 0;
  while (i < strokeArr.length) {
    let j = i + 1; while (j < strokeArr.length && !strokeArr[j].start) j++;
    const p = strokeArr[i];
    if (p && !p.erase) {
      if (alphaOf(p.color) < 1) n++;
      else if (anyAlphaFn && j - i > 1) {
        const seg = strokeArr.slice(i, j);
        if (!_uniformRun(seg, anyAlphaFn) && _uniformAlpha(seg, anyAlphaFn) > 0) n++;
      }
    }
    if (n > LAYER_BUDGET) return n;      // no need to count the rest
    i = j;
  }
  return n;
}

function paintStatic(c, strokeArr, overBudget){
  // The ceiling lives in lib/strokelayers.js, beside the setting it qualifies,
  // so the player applies the same one. Inline fallback as elsewhere.
  // `overBudget` is passed only by the live-stroke cache, which paints a page
  // in two halves and must decide the page's budget once for both.
  const _overBudget = (typeof overBudget === 'boolean') ? overBudget
    : (typeof window !== 'undefined' && window.SkriblStrokeLayers
       && window.SkriblStrokeLayers.overBudget)
    ? window.SkriblStrokeLayers.overBudget(strokeArr, alphaOf, strokeAlphaOf)
    : layerableCount(strokeArr, strokeAlphaOf) > LAYER_BUDGET;
  /* strokeAlphaOf as the second predicate: a run a field tool has made
     non-uniform is about to cost the same round trip as an rgba() stroke, so
     it is counted against the SAME ceiling. v302 first gave those runs their
     own count of 24 -- which is a frame of 48 composites -- and the player no
     count at all. One count, one number, both surfaces. */
  let i = 0;
  while (i < strokeArr.length) {
    let j = i + 1; while (j < strokeArr.length && !strokeArr[j].start) j++;   // one stroke = start .. next start
    const seg = strokeArr.slice(i, j);
    // A water line is the page's water (lib/flipwater.js), not ink: a page
    // without the module draws it as a soft line of its paint's colour.
    if(seg[0].pen === 'water' && window.SkriblWatercolor && _flipWater){ i = j; continue; }
    _mirrorLiveSeg = drawing && seg[0] === _liveHead;   // see drawLine
    // Stroke layers, the same setting Pad's tune row drives. Off means paint
    // straight through, so a see-through stroke compounds at its own overlaps
    // — which is exactly what the layer exists to prevent, and now visible
    // rather than a global only a console could reach.
    const _layered = ((typeof window.SKRIBL_STROKE_LAYERS === 'undefined')
      || window.SKRIBL_STROKE_LAYERS !== false) && !_overBudget;
    /* A PENCIL'S LINE ON A PAPER is laid once, solid, in a layer its own box,
       and then meets the paper's tooth (lib/grain.js pencilRun; the Pad's
       penTooth, app.js, has the reasoning): its own box, so no budget. */
    // THE LIVE LINE WITH A MIRROR ON too, and each of its reflections laid
    // whole beside it (FUTURE.md 6ay, M3). It used to go to drawLine, which
    // paints the reflections, so the line and its copies were laid a piece at
    // a time (lib/grain.js pen) until the pen lifted and the copies became
    // lines of their own: about a tenth of their pixels changed at the lift.
    if(!seg[0].erase && seg[0].pen === 'pencil' && bgGrain && window.SkriblGrain
       && window.SkriblGrain.pencilRun(c, bgGrain, CW, CH, seg)){
      if(_mirrorLive()){
        const _copies = [];
        for(const q of seg){
          const r = SkriblMirror.reflect(q, CW, CH);
          for(let k = 0; k < r.length; k++) (_copies[k] = _copies[k] || []).push(Object.assign({}, q, { x: r[k].x, y: r[k].y }));
        }
        for(const cp of _copies) window.SkriblGrain.pencilRun(c, bgGrain, CW, CH, cp);
      }
      i = j; continue;
    }
    let a = (seg[0].erase || !_layered) ? 1 : alphaOf(seg[0].color);
    /* THE RUN A FIELD TOOL LEFT BEHIND. Additive to everything above: this can
       only lower `a` for a run that was NOT already layered and that paintSeg
       would NOT give a single path -- so an untouched ghost keeps its cheap
       one-path route and an rgba() stroke keeps the layer it already had.
       Past the ceiling it degrades to exactly today's picture rather than to a
       stall, which is the same bargain overBudget makes above. */
    /* NOT WHILE THE FINGER IS DOWN. The layer is what stops the walk
       compounding, and it costs a canvas round trip per run -- measured at
       2.44 ms each on a 816x612 DPR-1 canvas, and a smudged smear page has 17
       of them, so a repaint went 1.6 ms -> 43.1 ms and a live drag ran at 24
       fps. A phone at DPR 3 carries nine times the pixels through every one of
       those trips, which is where "it takes multiple seconds" came from.
       During the gesture the ink is moving anyway and the compounding is a
       transient; _fieldIdx clears inside fieldEnd, BEFORE endFieldDrag's
       render(), so the settled page is the correct one.
       BUT BRIGHTNESS-MATCHED (SK-AUD-007): the live walk paints at the alpha
       whose compounding lands where the layer will -- SMUDGE_LIVE_OVERLAP has
       the measurement -- so what changes at the settle is the beads, not the
       brightness. Same cost as before: no round trip, one globalAlpha. */
    let _liveGA = 1;
    if (a >= 1 && _layered && seg.length > 1
        && !seg[0].erase && !_uniRunFn()(seg, strokeAlphaOf)) {
      const _ua = _uniAlphaFn()(seg, strokeAlphaOf);
      if (_ua > 0 && _ua < 1) {
        if (_fieldIdx < 0) a = _ua;
        else _liveGA = (1 - Math.pow(1 - _ua, 1 / SMUDGE_LIVE_OVERLAP)) / _ua;
      }
    }
    if (a >= 1) {
      if (_liveGA < 1) { c.globalAlpha = _liveGA; paintSeg(c, seg, false); c.globalAlpha = 1; }
      else paintSeg(c, seg, false);
    }
    else {
      /* THE RUN'S BOX, NOT THE PAGE. Clearing and compositing the whole canvas
         for a stroke that covers a corner of it is what made this per-run price
         2.44 ms. The run cannot mark a pixel outside its own bounds padded by
         half its widest brush, so both ends of the trip can be that box. The
         source rect is in DEVICE pixels because tmpCv is CW*RS wide; the
         destination is logical, because that is the space `c` draws in. */
      let bx0 = Infinity, by0 = Infinity, bx1 = -Infinity, by1 = -Infinity, bpad = 0;
      for (let k = 0; k < seg.length; k++) {
        const q = seg[k];
        if (q.x < bx0) bx0 = q.x;
        if (q.x > bx1) bx1 = q.x;
        if (q.y < by0) by0 = q.y;
        if (q.y > by1) by1 = q.y;
        const sz = (typeof q.size === 'number') ? q.size : 0;
        if (sz > bpad) bpad = sz;
      }
      bpad = bpad / 2 + 2;                       // +2 for the round cap's antialias
      bx0 = Math.max(0, Math.floor(bx0 - bpad)); by0 = Math.max(0, Math.floor(by0 - bpad));
      bx1 = Math.min(CW, Math.ceil(bx1 + bpad)); by1 = Math.min(CH, Math.ceil(by1 + bpad));
      /* THE MIRROR PAINTS OUTSIDE THE BOX. With a mirror live paintSeg's walk
         goes through drawLine, which lays the reflections on tctx wherever
         the mode sends them -- outside this run's own bounds. A box-limited
         composite dropped them (review of v302): direct-painted runs on the
         same page kept their reflections and layered ones lost theirs. The
         whole canvas, then, which is what the trip cost before the box. */
      if (_mirrorLive()) { bx0 = 0; by0 = 0; bx1 = CW; by1 = CH; }
      const bw = bx1 - bx0, bh = by1 - by0;
      if (bw > 0 && bh > 0) {
        const t = _film ? _film.line : tctx, d = _film ? _film.k : RS;
        t.clearRect(bx0, by0, bw, bh);
        paintSeg(t, seg, true);                                     // solid on the temp layer
        c.globalAlpha = a;
        c.drawImage(t.canvas, bx0 * d, by0 * d, bw * d, bh * d, bx0, by0, bw, bh);
        c.globalAlpha = 1;
      }
    }
    i = j;
  }
  _mirrorLiveSeg = false;
}

// Offscreen layer for onion skin: the previous frame is drawn at FULL opacity here,
// then composited onto the canvas ONCE at the target alpha — so overlapping dots/joints
// don't build up into dark blobs (the pad's wet/dry compositor idea, applied to onion).
const onionCv = document.createElement('canvas');
onionCv.width = CW*RS; onionCv.height = CH*RS;
const octx = onionCv.getContext('2d'); octx.scale(RS,RS);
// Separate temp layer for per-stroke opacity compositing (kept distinct from the
// onion layer so the two never draw onto each other).
const tmpCv = document.createElement('canvas');
tmpCv.width = CW*RS; tmpCv.height = CH*RS;
const tctx = tmpCv.getContext('2d'); tctx.scale(RS,RS);
// Frame layer: a frame's strokes are drawn here (transparent), then composited over
// the backdrop — so the eraser (destination-out) reveals the background image/colour
// instead of punching a hole. Shared by the live canvas, thumbnails, and export.
const frameCv = document.createElement('canvas');
frameCv.width = CW*RS; frameCv.height = CH*RS;
const fctx = frameCv.getContext('2d'); fctx.scale(RS,RS);
// What is kept of a busy page so that an Undo need not paint it again, and what
// the frame and onion layers hold now (UNDO WITHOUT PAINTING THE PAGE AGAIN,
// above render()). Declared beside the layers: nothing that paints them can run
// before these exist.
const KEEP_MIN_POINTS = 4000;
const _flipKept = [], _ghosts = [], _thumbBack = [];
const FLOOR_EVERY = 30, _flipFloors = [];   // A FLOOR UNDER A BUSY PAGE, beside repaintPage
let _fcvTag = null, _onionTag = null, _keptClock = 0;

/* ---- ARTWORK STAGE ------------------------------------------------------
 * What the drawing IS: backdrop, background image, and the current page's
 * strokes. Nothing else is ever composited here — not onion skin, not the
 * motion path, not spacing dots, not selection bounds, not a cursor.
 *
 * The live pad is a PRESENTATION surface: artwork with editor overlays drawn
 * on top so you can work. Anything that reads a COLOUR or produces a FILE must
 * read the artwork instead, because an overlay is a temporary aid and has no
 * business in a picked colour or a published frame.
 *
 * This exists because the eyedropper read the pad. Measured before the change:
 * draw a red ring, add a page, and sample where only the onion skin shows —
 * it returned #561317, the onion's red at reduced alpha over the backdrop, a
 * colour present nowhere in the artwork. The motion guides had the same problem
 * and were patched with a suppress-and-repaint flag; that fixed one overlay and
 * would have needed repeating for the next one. This retires the class.
 */
const artCv = document.createElement('canvas');
artCv.width = CW*RS; artCv.height = CH*RS;
const actx = artCv.getContext('2d'); actx.scale(RS,RS);

// Composite the artwork as it stands. Cheap: the same two calls render() makes,
// minus every overlay. Callers ask for it on demand rather than keeping it in
// sync, so it can never drift from what is actually on the page.
function paintArtwork(){
  // Flip paints its own backdrop (drawBackdrop already composites the photo and
  // the background colour), so the shared stage is handed a finished backdrop
  // and only needs the strokes layered on. See lib/artwork.js.
  actx.setTransform(RS,0,0,RS,0,0);
  actx.clearRect(0,0,CW,CH);
  drawBackdrop(actx);
  // THE PAINT (lib/flipwater.js): the page's water, over the backdrop and
  // under the ink, as paintFrame lays it, or a pick over a wash reads the
  // paper. As it stands: nothing kicked, nothing signed.
  if(_flipWater && !_flipRevealing) _flipWater.paint(actx, frame().strokes, { dried: waterDried() });
  _fcvTag = null;
  fctx.clearRect(0,0,CW,CH);
  paintStatic(fctx, frame().strokes);
  return window.SkriblArtwork.stage({
    canvas: artCv, w: CW, h: CH, dpr: RS, bg: null, photo: null,
    strokes: frameCv, keep: true
  });
}

// Where the background image lands, honouring fit + zoom + reposition.
function photoRect(iw, ih){
  // Shared with Pad via lib/photofit.js. This used to special-
  // case only 'fill', so a 'stretch' — the value THIS FILE writes into the post
  // payload — rendered as cover with no fit button active. The lib treats
  // 'fill' as an alias of 'stretch', so both spellings land in the same place.
  return window.SkriblPhotoFit.rect(iw, ih, CW, CH,
    { fit: photoFit, offX: photoOffX, offY: photoOffY, zoom: photoZoom });
}
/* Flip stores the third fit as 'fill' and posts it as 'stretch'. Incoming
 * values may use either spelling, so they are mapped to the local one at every
 * entry point rather than at the one that happened to be noticed. */
function localFit(f){
  return window.SkriblPhotoFit.normalise(f) === 'stretch' ? 'fill'
                                                          : window.SkriblPhotoFit.normalise(f);
}
/* The ground as a post keeps it: its colour, and its paper when it is on one. */
function flipBackground(){ return bgGrain ? { color: bgColor, grain: bgGrain } : { color: bgColor }; }
/* THE PAPER'S SHADOW over a page's ink (lib/grain.js), last, in the drawing's
   own units, in every picture made from a page (drawFrameTo), as the grain
   under it is (drawBackdrop). On the pad it is a layer of its own over it
   (lib/grain.js makes it; layGrainOver), so every way the pad is painted (a
   stroke, a page turn, a cached picture of it) keeps it without painting it. */
function drawGrainOver(c){
  if(bgGrain && window.SkriblGrain) window.SkriblGrain.draw(c, bgGrain, 'over', CW, CH, bgColor);
}
function layGrainOver(){
  if(window.SkriblGrain) window.SkriblGrain.lay(pad, bgGrain, CW, CH, bgColor, { under: false });
}
function drawBackdrop(c){
  c.save();
  c.fillStyle = bgColor; c.fillRect(0,0,CW,CH);
  // The paper's grain on its colour, under the photo and the ink.
  if(bgGrain && window.SkriblGrain) window.SkriblGrain.draw(c, bgGrain, 'under', CW, CH, bgColor);
  drawPhoto(c);
  c.restore();
}
// The photo, in the drawing's own units (a video lays it by itself: flip_video.js).
function drawPhoto(c){
  if (photoEnabled && bgImageObj && bgImageObj.complete && bgImageObj.naturalWidth){
    const r = photoRect(bgImageObj.naturalWidth, bgImageObj.naturalHeight);
    c.globalAlpha = photoOpacity;
    // Softened in the drawing's own pixels (CW x CH, one unit each), with no
    // rim, the Pad's rule (lib/photoblur.js). It was this canvas's pixels:
    // Blur 6 was 0.89% of the drawing's width on a 3x phone.
    const PB = window.SkriblPhotoBlur;
    if (PB) PB.paint(c, bgImageObj, r, photoBlur, 1, CW, CH); else c.drawImage(bgImageObj, r.x, r.y, r.w, r.h);
    c.globalAlpha = 1;
  }
}
/* THROUGH THE FRAME LAYER AT THE TARGET'S OWN RESOLUTION. The pad and its
   caches are made at RS, which grows with the canvas; a file, a thumbnail and
   anything else made at the drawing's own DPR or smaller go through a layer at
   DPR, since painting them through the grown one would only spend pixels to
   throw them away (an export paints every page of the document this way). */
let _frameBaseCv = null, _frameBaseCtx = null;
/* A FILM'S OWN DOTS (flip_video.js): a page for a video is shown in more dots
   than the pad has, so while one is painted its layers are that film's own: `k`
   dots to a unit, the ink's layer and a see-through line's. */
let _film = null;
function frameLayerFor(c){
  if(_film) return _film.ink;
  if(RS === DPR) return fctx;
  const k = (c && c.getTransform) ? Math.abs(c.getTransform().a) : RS;
  if(k > DPR + 1e-6) return fctx;
  if(!_frameBaseCv){ _frameBaseCv = document.createElement('canvas'); _frameBaseCtx = _frameBaseCv.getContext('2d'); }
  if(_frameBaseCv.width !== Math.trunc(CW*DPR) || _frameBaseCv.height !== Math.trunc(CH*DPR)){
    _frameBaseCv.width = CW*DPR; _frameBaseCv.height = CH*DPR;
  }
  _frameBaseCtx.setTransform(DPR,0,0,DPR,0,0);
  return _frameBaseCtx;
}
/* A LAYER IS LAID ON PIXEL FOR PIXEL when it is the size of what it is laid
   on (the pad and every layer it is painted through are). CW x CH through
   the transform is CW*RS pixels, rarely a whole number once the canvas has
   grown, and a layer laid that way was stretched by a fraction of a pixel:
   every page softened. Anything else (a file, a thumbnail) as before. */
function layOn(c, cv){
  if(c.canvas && cv.width === c.canvas.width && cv.height === c.canvas.height){
    c.save(); c.setTransform(1,0,0,1,0,0); c.drawImage(cv, 0, 0); c.restore();
  } else c.drawImage(cv, 0, 0, CW, CH);
}
function paintFrame(c, strokes){
  const fl = frameLayerFor(c);
  if(fl === fctx) _fcvTag = null;   // the frame layer is about to hold something else (flipKeep)
  fl.clearRect(0,0,CW,CH); paintStatic(fl, strokes);
  // WATERCOLOR (lib/flipwater.js): the page's water, under its ink -- live on
  // the page being drawn, a picture everywhere else (dried as the Flip plays).
  if(_flipWater && !_flipRevealing) _flipWater.paint(c, strokes, { current: !waterDried() && c === ctx && strokes === frame().strokes, dried: waterDried() });
  // (An empty page has nothing to lay on: to lay it all the same had the browser make a whole page's picture of nothing, on every new Flip.)
  if(strokes && strokes.length) layOn(c, fl.canvas);
}
// Centre of mass of a page's ink, in canvas coordinates. Averaging the stroke
// POINTS (not their bounding box) is what makes the path track the drawing's
// weight rather than its extremes, so a wobbling outline does not throw it.
// Cheap enough to recompute per render: bounded by ARC_WINDOW pages.
function frameCentroid(f){
  const pts = f && f.strokes;
  if(!pts || !pts.length) return null;
  let sx=0, sy=0, n=0;
  for(let i=0;i<pts.length;i++){
    const p=pts[i];
    if(p && typeof p.x === 'number' && typeof p.y === 'number'){ sx+=p.x; sy+=p.y; n++; }
  }
  return n ? { x:sx/n, y:sy/n } : null;
}

function drawArcGuides(c){
  const lo = Math.max(0, idx-ARC_WINDOW), hi = Math.min(frames.length-1, idx+ARC_WINDOW);
  const pts = [];
  for(let i=lo;i<=hi;i++){
    const ct = frameCentroid(frames[i]);
    if(ct) pts.push({ i, x:ct.x, y:ct.y });
  }
  if(pts.length < 2) return;      // one page has no motion to show
  c.save();
  c.lineCap='round'; c.lineJoin='round';
  // The arc itself, drawn twice: a dark casing under a light line so it stays
  // legible on both a white page and a black one without knowing which.
  for(const pass of [{w:3.5, col:'rgba(0,0,0,0.45)'}, {w:1.5, col:'rgba(125,125,255,0.95)'}]){
    c.beginPath();
    c.moveTo(pts[0].x, pts[0].y);
    for(let k=1;k<pts.length;k++){
      // Quadratic through midpoints: a smooth arc rather than a dogleg polyline,
      // which matters because the ARC is the thing being judged.
      const a=pts[k-1], b=pts[k];
      c.quadraticCurveTo(a.x, a.y, (a.x+b.x)/2, (a.y+b.y)/2);
    }
    c.lineWidth=pass.w; c.strokeStyle=pass.col; c.stroke();
  }
  // A dot per page. The GAPS between them are the spacing chart.
  for(const p of pts){
    const here = p.i === idx;
    c.beginPath();
    c.arc(p.x, p.y, here ? 5 : 3, 0, Math.PI*2);
    c.fillStyle = here ? 'rgba(160,140,255,1)' : 'rgba(255,255,255,0.85)';
    c.strokeStyle = 'rgba(0,0,0,0.55)'; c.lineWidth = 1.5;
    c.fill(); c.stroke();
  }
  c.restore();
}

/* WHAT LIES UNDER THE PAGE'S INK: the backdrop and the onion skin. Its own
   function since v317 so the live-stroke cache below can paint it once per
   stroke instead of once per pointer move. */
function paintUnder(c){
  drawBackdrop(c);
  drawUnderPage(c, idx, !playing);
  // WHILE REVEAL IS IN HAND the page before shows faintly even with the onion
  // skin off: what cannot be seen cannot be rubbed back (the owner's yes, Dec 5).
  if((onion || flipTool === 'reveal') && !playing && idx>0){
    // Furthest frame first so nearer ones layer on top. Uses onionCv/octx, which
    // were scaffolded for exactly this in v98 and had sat unused ever since —
    // keeping frameCv free for the current frame below.
    const depth = onion ? Math.min(onionDepth, idx) : 1;
    // Tinted on a light ground, the ghosts take that ground's inks. Untinted,
    // a ghost is its own ink, as legible as the ink is on that ground.
    const lightTint = onionTint && groundIsLight() === true;
    const tints = lightTint ? ONION_TINTS_LIGHT : ONION_TINTS;
    const alphas = lightTint ? ONION_ALPHAS_LIGHT : ONION_ALPHAS;
    for(let k=depth; k>=1; k--){
      const prev = frames[idx-k]; if(!prev) continue;
      const ghost = _ghostOf(prev, onionTint ? (tints[k-1] || tints[tints.length-1]) : '', k === 1);
      c.globalAlpha = alphas[k-1] || alphas[alphas.length-1];
      layOn(c, ghost);
      c.globalAlpha = 1;
    }
  }
}
/* ONE PAGE'S GHOST: its strokes on onionCv, tinted when the tint is on. A busy
   page's ghost is not painted again while it is unchanged: on page 2 of a busy
   animation it was a third of every repaint (93 of 284 ms at this box's pace),
   and the start of every stroke paints it too. The nearest page's ghost is
   painted last, so it simply stays on onionCv (_onionTag says whose it is);
   the farther pages', when the onion shows two or three, are kept in a canvas
   each. Checked by content, as the ink's copies are (_inkSig, below). */
function _ghostOf(prev, tint, near){
  const dense = prev.strokes.length >= KEEP_MIN_POINTS;
  // ...and its paint, which its ground and paper colour (WATERCOLOR, STEP 2)
  const sig = dense ? _inkSig(prev) + '|' + tint + '|' + bgColor + '|' + (bgGrain || '') : null;
  const w = onionCv.width, h = onionCv.height, far = Math.max(0, onionDepth - 1);
  const same = (g) => !!g && g.f === prev && g.sig === sig && g.w === w && g.h === h;
  if(_ghosts.length > far) _ghosts.length = far;
  if(dense && near && same(_onionTag)) return onionCv;
  if(dense && !near){
    const g = _ghosts.find(same);
    if(g){ g.used = ++_keptClock; return g.cv; }
  }
  octx.clearRect(0,0,CW,CH);
  if(_flipWater) _flipWater.paint(octx, prev.strokes, {});   // its paint as it was left, under its ink
  paintStatic(octx, prev.strokes);
  if(tint){
    // source-in repaints the strokes' own pixels, leaving transparent areas
    // untouched — a silhouette tint, which is what onion skinning wants.
    octx.save();
    octx.globalCompositeOperation='source-in';
    octx.fillStyle = tint;
    octx.fillRect(0,0,CW,CH);
    octx.restore();
  }
  _onionTag = (dense && near) ? { f: prev, sig: sig, w: w, h: h } : null;
  if(!dense || near || !far) return onionCv;
  let g = _ghosts.length < far ? null : _ghosts.reduce((a, b) => (a.used <= b.used ? a : b));
  if(!g){ g = { cv: document.createElement('canvas') }; _ghosts.push(g); }
  if(g.cv.width !== w || g.cv.height !== h){ g.cv.width = w; g.cv.height = h; }
  const x = g.cv.getContext('2d');
  x.globalCompositeOperation = 'copy'; x.drawImage(onionCv, 0, 0);
  g.f = prev; g.sig = sig; g.w = w; g.h = h; g.used = ++_keptClock;
  return g.cv;
}

/* THE LIVE-STROKE CACHE (v317). "It draws the stroke, but it takes 3 seconds,
   then falls further behind on every stroke" -- the owner, on a phone. render()
   repainted the backdrop, the onion skin and EVERY stroke on the page for every
   pointer move, so a move cost grows with the ink already there: measured at a
   4x CPU throttle on a 1062x1888 canvas, 7 ms a move on the first stroke and
   37 ms by the twentieth, where 16 ms is all a frame has. v314 measured the
   same; this is not a regression, only a page that finally got busy.

   While a stroke is drawn nothing under it can change -- only the stroke grows.
   So at pen-down the backdrop+onion and the page's finished ink are painted
   once, into two bitmaps, and each move copies those and paints only the live
   stroke. paintStatic() paints one stroke after another onto one canvas with no
   state carried between them, so finished-ink-then-live-stroke is the same
   sequence of operations as the full repaint, not an approximation of it.

   The two inputs paintStatic DOES share across strokes are handled, not hoped
   about: the page-wide layer budget is decided once for the stroke and handed
   to both halves, and a stroke that would tip the page across that budget (the
   one case where adding it changes how everything ELSE paints) skips the cache
   and repaints in full, as before. Field tools, shapes and page changes never
   start it. Pen-up clears it, and endStroke's render() is the full repaint.

   ONE COPY A MOVE FOR A PEN, THREE FOR AN ERASER. Three full-canvas copies a
   move measured 15 ms at the same throttle, flat but on the edge of a frame.
   A pen stroke only ever paints OVER what is there, and painting over is
   associative, so the backdrop, the onion and the finished ink can be one
   bitmap with the live stroke painted straight onto the pad. The eraser cuts
   ink and must not cut the backdrop, so it keeps the ink on its own layer. The
   flattened path can differ from the full repaint by rounding alone -- a few
   units of 255 in a channel, mid-stroke, growing with the draws that land on
   one pixel, so most with the mirror on (verify_flipspeed has the readings,
   across canvas sizes) -- and pen-up repaints exactly. */
const _liveUnderCv = document.createElement('canvas');
const _liveDryCv = document.createElement('canvas');
let _liveCache = null;
function _overBudgetOf(arr){
  return (typeof window !== 'undefined' && window.SkriblStrokeLayers
          && window.SkriblStrokeLayers.overBudget)
    ? window.SkriblStrokeLayers.overBudget(arr, alphaOf, strokeAlphaOf)
    : layerableCount(arr, strokeAlphaOf) > LAYER_BUDGET;
}
function _liveReady(cv){
  const w = layerPx(CW), h = layerPx(CH);
  if(cv.width !== w || cv.height !== h){ cv.width = w; cv.height = h; }
  const c = cv.getContext('2d');
  c.setTransform(RS,0,0,RS,0,0);
  c.clearRect(0,0,CW,CH);
  return c;
}
function liveBegin(fr){
  _liveCache = null;
  if(!fr || fr !== frame() || playing || _fieldIdx >= 0) return;
  // WET PAINT MOVES UNDER THE LINE (WATERCOLOR, STEP 2): no copy of the page
  // while it is wet, so every move paints it whole and the water goes on.
  if(_flipWater && _flipWater.busy()) return;
  const pre = fr.strokes;
  const ob = _overBudgetOf(pre);
  // One more see-through stroke could tip the page over the budget: then the
  // whole page's painting changes mid-stroke, so this stroke repaints in full.
  if(!ob && _overBudgetOf(pre.concat([{x:0, y:0, size:1, color:'rgba(0,0,0,0.5)', start:true}]))) return;
  const flat = !erasing;
  const u = _liveReady(_liveUnderCv);
  paintUnder(u);
  // ...and at rest, its paint in the copy, under its ink: a line drawn over
  // the paint leaves it there (it went, until the pen lifted).
  if(_flipWater) _flipWater.paint(u, pre, { current: true });
  if(flat){
    // The finished ink composited over the backdrop, exactly as render() does
    // it; not painted again when the frame layer already holds this very page
    // at rest (tagged with its ink, and nothing under it painted through the
    // layer since: paintFrame untags it). Every stroke on a busy page began
    // with a full paint, 0.5 to 0.9 s on 20,000 points with the CPU 4x slower
    // on a phone, before its first point showed.
    const T = _fcvTag;
    const sig = (T && T.f === fr && T.w === frameCv.width && T.h === frameCv.height) ? _inkSig(fr) : null;
    if(!sig || T.sig !== sig){ fctx.clearRect(0,0,CW,CH); paintStatic(fctx, pre, ob); }
    layOn(u, frameCv);
    // ...which is the page an Undo of this stroke comes back to (flipKeep).
    _fcvTag = _tagOf(fr, sig || undefined); flipKeep(); flipFloorKeep(fr, ob);
  } else {
    paintStatic(_liveReady(_liveDryCv), pre, ob);
  }
  _liveCache = { fr: fr, start: pre.length, last: pre.length ? pre[pre.length - 1] : null, ob: ob, flat: flat };
}
function _liveUsable(){
  const L = _liveCache;
  // A pen's stroke, or a Reveal rub (its copies are pen points, painted over
  // what is there: revealDown says when the cache is safe for one).
  const owner = drawing ? strokeFrame : (_rv ? _rv.tgt : null);
  if(!L || !owner || playing || _fieldIdx >= 0) return false;
  if(_flipWater && _flipWater.drawing()) return false;   // the water moves under a water line: paint it whole
  if(L.fr !== frame() || L.fr !== owner) return false;
  const s = L.fr.strokes;
  // The finished ink must be exactly what was cached: nothing removed, nothing
  // replaced (undo, clear and a page swap all fail one of these).
  if(s.length < L.start || (L.start && s[L.start - 1] !== L.last)) return false;
  if(L.flat === erasing) return false;   // the eraser was toggled mid-stroke
  return _liveUnderCv.width === layerPx(CW) && _liveUnderCv.height === layerPx(CH);
}

/* UNDO WITHOUT PAINTING THE PAGE AGAIN (polish list item 2, Flip's half; the
   Pad's is padUndoKeep in editor_draw.js). An Undo painted the page from its
   strokes, then its thumbnail, then the onion skin's page under it: a page of
   20,000 points held 160 to 230 ms at this box's pace and 720 to 980 with the
   CPU 4x slower, about half of it the thumbnail; 60,000 points, 460 to 610.

   THE INK. Whenever the frame layer has just been painted with the page as it
   stands -- by render(), when no stroke, smudge or blur is under way
   (_settled), or by a stroke's start, which paints the ink under it -- it is
   tagged with that page's _inkSig. flipKeep() copies a tagged layer into one
   of three canvases kept for it, the one used longest ago going first, after
   a stroke, a fill, a stamp, an Undo and a Redo. An Undo or a Redo that comes back to
   ink a copy holds (the same page, and the same points by content, with the
   same stroke-layers setting, at the same layer size) lays the copy where
   render() would have painted the strokes; the backdrop, the page underneath,
   the onion skin and the guides are painted as before (_fromKept). Anything
   else paints in full, as before. The thumbnails and the onion's ghost have
   their own keeping (drawThumb, _ghostOf).

   BY CONTENT, NOT BY OBJECT. The Pad's copies know their points by identity,
   because its edits make new points; Flip's tools move, recolour and liquify
   points where they lie, so a copy here is known by every value its painting
   reads (_inkSig), taken as the layer was painted.

   ONLY WHERE IT PAYS. A page under KEEP_MIN_POINTS repaints in a few
   milliseconds, and a copy is a canvas the size of the layer (8 MB on a phone
   402 pixels wide), so a light animation keeps none. */
function _tagOf(f, sig){
  return f.strokes.length < KEEP_MIN_POINTS ? null
    : { f: f, sig: sig || _inkSig(f), w: frameCv.width, h: frameCv.height };
}
// Every value a page's ink is painted from, in order, as two 32-bit hashes of
// different kinds: points that differ anywhere do not share one. Positions and
// widths count to a 65,536th of a pixel, finer than the canvas places them.
// Written out flat because it runs on every Undo of a busy page: 5 ms for
// 20,000 points with this box's CPU 4x slower, where the first version (two
// hashes of each number's own bits) took 18.
// `n`, when given: the first n points only (a floor's prefix, below).
function _inkSig(f, n){
  const pts = f.strokes, m = n == null ? pts.length : n;
  let a = (2166136261 ^ m) | 0, b = m | 0;
  for(let i = 0; i < m; i++){
    const p = pts[i];
    const x = (p.x * 65536) | 0, y = (p.y * 65536) | 0, w = (p.size * 65536) | 0;
    const c = _colourHash(p.color), e = (p.erase ? 1 : 0) | (p.start ? 2 : 0) | (p.pen === 'ink' ? 4 : p.pen ? 8 : 0);
    a = Math.imul(a ^ x, 16777619); a = Math.imul(a ^ y, 16777619); a = Math.imul(a ^ w, 16777619);
    a = Math.imul(a ^ c, 16777619); a = Math.imul(a ^ e, 16777619);
    b = (Math.imul(b, 31) + x) | 0; b = (Math.imul(b, 31) + y) | 0; b = (Math.imul(b, 31) + w) | 0;
    b = (Math.imul(b, 31) + c) | 0; b = (Math.imul(b, 31) + e) | 0;
  }
  // ...and the paper, which a pen's line is painted on (drawDot, drawLine).
  return (a >>> 0).toString(36) + '.' + (b >>> 0).toString(36) + '|' + m + '|'
    + (window.SKRIBL_STROKE_LAYERS === false ? 0 : 1) + '|' + bgGrain;
}
// The frame layer holds the page as it is painted at rest only when no stroke
// is being drawn (its head is painted as a live segment, drawLine) and no
// smudge or blur (its runs at a live strength, paintStatic); only then is it
// tagged, and only then is a page laid from a copy.
function _settled(){ return !drawing && !fieldActive; }
function _keptFor(f, sig){
  return _flipKept.find(k => k.f === f && k.sig === sig
    && k.cv.width === frameCv.width && k.cv.height === frameCv.height) || null;
}
// A copy is known by the signature the tag took as the layer was painted, so it
// is a true copy of that ink even when the page has been edited since.
function flipKeep(){
  const f = frame(), T = _fcvTag;
  if(!T || T.f !== f || T.w !== frameCv.width || T.h !== frameCv.height) return;
  const had = _keptFor(f, T.sig);
  if(had){ had.used = ++_keptClock; return; }
  let k = _flipKept.length < 3 ? null : _flipKept.reduce((a, b) => (a.used <= b.used ? a : b));
  if(!k){ k = { cv: document.createElement('canvas') }; _flipKept.push(k); }
  if(k.cv.width !== frameCv.width || k.cv.height !== frameCv.height){ k.cv.width = frameCv.width; k.cv.height = frameCv.height; }
  const x = k.cv.getContext('2d');
  x.globalCompositeOperation = 'copy'; x.drawImage(frameCv, 0, 0);
  k.f = f; k.sig = T.sig; k.used = ++_keptClock;
}
function _fromKept(){
  if(!_settled()) return false;
  const f = frame();
  if(f.strokes.length < KEEP_MIN_POINTS) return false;
  const sig = _inkSig(f), k = _keptFor(f, sig);
  if(!k) return false;
  k.used = ++_keptClock;
  ctx.clearRect(0,0,CW,CH);
  // The page underneath is painted through the frame layer too, so the copy
  // goes in after it.
  paintUnder(ctx);
  fctx.save(); fctx.setTransform(1,0,0,1,0,0); fctx.globalCompositeOperation = 'copy';
  fctx.drawImage(k.cv, 0, 0); fctx.restore();
  _fcvTag = _tagOf(f, sig);
  layOn(ctx, frameCv);
  renderOver();
  return true;
}
/* What an Undo or a Redo calls instead of render(): the page from a copy when
   one holds it, painted in full otherwise (and then kept). */
function repaintPage(){
  if(_fromKept()) return;
  if(!_fromFloor() && !_renderTakingFloor()) render();
  flipKeep();
}

/* A FLOOR UNDER A BUSY PAGE (FUTURE 6z, after v330; the Pad's is A FLOOR UNDER
   UNDO, editor_draw.js). Past its three copies an Undo painted the whole page
   again: a page of 20,000 points held 1.0 to 1.2 s a press with the CPU 4x
   slower on a phone, 0.5 to 0.65 s once the tile was laid from the layer
   (_frameHolds). Flip's Undo has no cap: it takes a page back stroke by
   stroke to an empty one. So the floor is the page as it stood at a pen
   stroke's start, for the page being drawn on: the frame layer liveBegin has
   just painted, known by its points' content up to there (_inkSig with n) and
   by the layering it was painted with. Once the page has FLOOR_EVERY strokes
   more, a NEXT is kept too, which becomes the floor when the page is twice
   that past the floor. An Undo or a Redo no copy holds lays the highest that
   fits and paints only the strokes above it, by the whole page's layering
   (paintStatic's third argument, as the live cache paints a page in two
   halves): under 60 strokes, never the page. With none that fits (an Undo
   past the floor; a page opened and undone before it is drawn on), the page
   is painted in two parts and a floor taken between them, FLOOR_EVERY strokes
   under it, so only that press paints it all. Two copies of the frame layer,
   16 MB on a phone 402 pixels wide, for one busy page at a time. */
// `ob`: the whole page's layering, worked out once by the caller.
function _floorOk(F, f, ob){
  return F.f === f && F.n <= f.strokes.length && F.w === frameCv.width && F.h === frameCv.height
    && F.ob === ob && _inkSig(f, F.n) === F.sig;
}
// The frame layer as it is now, kept as the first n points of page f (g strokes).
function _floorTake(f, n, g, ob, cv){
  cv = cv || document.createElement('canvas');
  if(cv.width !== frameCv.width || cv.height !== frameCv.height){ cv.width = frameCv.width; cv.height = frameCv.height; }
  const x = cv.getContext('2d');
  x.globalCompositeOperation = 'copy'; x.drawImage(frameCv, 0, 0);
  _flipFloors.push({ f: f, n: n, g: g, ob: ob, sig: _inkSig(f, n), cv: cv, w: frameCv.width, h: frameCv.height });
}
function _floorDrop(F){
  _flipFloors.splice(_flipFloors.indexOf(F), 1);
  return F.cv;
}
// At a pen stroke's start (liveBegin), the layer tagged with page fr at rest.
function flipFloorKeep(fr, ob){
  if(fr.strokes.length < KEEP_MIN_POINTS){ _flipFloors.length = 0; return; }
  const T = _fcvTag;
  if(!T || T.f !== fr || T.w !== frameCv.width || T.h !== frameCv.height) return;
  let spare = null;
  for(const F of _flipFloors.slice()) if(!_floorOk(F, fr, ob)) spare = _floorDrop(F);
  _flipFloors.sort((a, b) => a.n - b.n);
  const floor = _flipFloors[0], next = _flipFloors[1], g = fr.strokeGroups.length;
  if(floor && next && g - floor.g >= 2 * FLOOR_EVERY) spare = _floorDrop(floor);
  else if(floor && (next || g - floor.g < FLOOR_EVERY)) return;
  _floorTake(fr, fr.strokes.length, g, ob, spare);
}
function _fromFloor(){
  if(!_settled()) return false;
  const f = frame();
  if(f.strokes.length < KEEP_MIN_POINTS) return false;
  const ob = _overBudgetOf(f.strokes);
  let best = null;
  for(const F of _flipFloors) if((!best || F.n > best.n) && _floorOk(F, f, ob)) best = F;
  if(!best) return false;
  ctx.clearRect(0,0,CW,CH);
  // The page underneath is painted through the frame layer too, so the floor
  // goes in after it, as a copy does (_fromKept).
  paintUnder(ctx);
  fctx.save(); fctx.setTransform(1,0,0,1,0,0); fctx.globalCompositeOperation = 'copy';
  fctx.drawImage(best.cv, 0, 0); fctx.restore();
  if(f.strokes.length > best.n) paintStatic(fctx, f.strokes.slice(best.n), ob);
  _fcvTag = _tagOf(f);
  layOn(ctx, frameCv);
  renderOver();
  return true;
}
// render()'s own painting, in two parts with a floor taken between.
function _renderTakingFloor(){
  const f = frame(), pts = f.strokes, gs = f.strokeGroups;
  if(!_settled() || pts.length < KEEP_MIN_POINTS || gs.length <= FLOOR_EVERY) return false;
  let cut = pts.length;
  for(let i = 1; i <= FLOOR_EVERY; i++) cut -= gs[gs.length - i];
  if(!(cut > 0) || !pts[cut] || !pts[cut].start) return false;
  const ob = _overBudgetOf(pts);
  ctx.clearRect(0,0,CW,CH);
  paintUnder(ctx);
  fctx.clearRect(0,0,CW,CH);
  paintStatic(fctx, pts.slice(0, cut), ob);
  let spare = null;
  while(_flipFloors.length) spare = _floorDrop(_flipFloors[0]);
  _floorTake(f, cut, gs.length - FLOOR_EVERY, ob, spare);
  paintStatic(fctx, pts.slice(cut), ob);
  _fcvTag = _tagOf(f);
  layOn(ctx, frameCv);
  renderOver();
  return true;
}
// A new size remakes every layer, and the copies were made at the old one.
// (A tile's kept pictures are known by the canvas size too, _backdropSig, so
// one from before can only ever be shown at the size it was painted at.)
function dropKept(){
  _flipKept.length = 0; _ghosts.length = 0; _flipFloors.length = 0;
  _fcvTag = null; _onionTag = null;
}

function render(){
  ctx.clearRect(0,0,CW,CH);
  if(_liveUsable()){
    _fcvTag = null;   // the eraser's live path paints the frame layer below
    const L = _liveCache, live = L.fr.strokes.length > L.start ? L.fr.strokes.slice(L.start) : null;
    layOn(ctx, _liveUnderCv);
    if(L.flat){
      if(live) paintStatic(ctx, live, L.ob);
    } else {
      fctx.save(); fctx.globalCompositeOperation = 'copy';
      layOn(fctx, _liveDryCv);
      fctx.restore();
      if(live) paintStatic(fctx, live, L.ob);
      layOn(ctx, frameCv);
    }
  } else {
    paintUnder(ctx);
    paintFrame(ctx, frame().strokes);
    // What the frame layer now holds, for a copy of it (flipKeep).
    _fcvTag = _settled() ? _tagOf(frame()) : null;
  }
  renderOver();
  // DRAWING BACK: her page under the pen is the page on screen, as it plays too.
  if(_db && window.SkriblDrawBack) window.SkriblDrawBack.page(idx);
}
function renderOver(){
  // Last, so the guides read on top of the drawing rather than under it. Only
  // ever on the live pad: thumbnails, exports and the player all render through
  // their own contexts, so nothing here can be baked into what is published.
  if(arcGuides && !playing) drawArcGuides(ctx);
  // Shape preview. Flip repaints the whole frame every time, so the provisional
  // outline is just drawn last — no canvas copy is needed here, unlike Pad,
  // which paints incrementally and has nothing to repaint from.
  if(_shapePrev && typeof SkriblShapes !== 'undefined'){
    const pts = SkriblShapes.points(shapeKind, _shapePrev.a, _shapePrev.b,
      {square:_shapePrev.sq, sides:shapeSides, radius:shapeRadius});
    const pcol = penColorFor(color);
    _mirrorLiveSeg = true;      // the outline is live: its reflections exist only here until release
    try {
      for(let i=1;i<pts.length;i++) drawLine(ctx, pts[i-1].x, pts[i-1].y, pts[i].x, pts[i].y, pcol, size, false);
    } finally { _mirrorLiveSeg = false; }
  }
}

/* Bind an event without letting a missing element take the rest of the file
 * down with it.
 *
 * WHY. This file had 26 unguarded `getElementById(id).addEventListener(...)`
 * chains. A null from any ONE of them throws a TypeError at the top level,
 * which aborts the remainder of the script — so every binding written after
 * the failure never happens. The share button is bound near the end, which is
 * exactly the shape of "share does nothing while everything else works".
 *
 * A missing element is now logged and skipped. The log matters: lib/report.js
 * captures console output into the report sheet, so a control that quietly
 * stops working on a device we cannot reproduce still names itself.
 */
/* Is the user typing? Every global key handler needs this, so it lives at top
 * level: it used to be declared inside the pan/zoom block, invisible to
 * anything outside it, and the flip-scrub handler below threw a
 * ReferenceError on every arrow press because of it. */
function typingTarget(el){
  return !!(el && (/^(INPUT|TEXTAREA|SELECT)$/.test(el.tagName || '') || el.isContentEditable));
}
// Legacy name, kept so the older handler below reads unchanged. There were
// THREE copies of this predicate in this file and they did not agree — one
// omitted SELECT — which is how a keyboard shortcut fires while you are
// choosing from a dropdown.
const _typingEl = typingTarget;

function bindEl(id, ev, fn, opts){
  const el = document.getElementById(id);
  if(!el){ console.warn('[skribl] missing element for binding:', id, ev); return null; }
  el.addEventListener(ev, fn, opts);
  return el;
}

/* ---- drawing (pad-format points, with timestamps for future replay) ---- */
/* THE DRAWING'S OWN BOX ON THE PAGE (FUTURE 6r, Speed 5 of the owner's "all
   yes"). The canvas wears a 2px frame, its border (flip.css), and since B
   (#648) the drawing fills the inside of it, pixel for pixel. Read as a share
   of the whole box, frame and all, a pen at the very edge landed up to 2px
   from where it was put (nothing at the middle, the frame's width at the
   edges), the eyedropper read the pixel beside the one under it, artwork
   dragged ran a little ahead of the pointer, and the dot that follows a
   replay sat off its ink. The box less the frame, at the scale the zoom shows
   it (the rect is the box as shown, offsetWidth the box as laid out), as
   Recolor's lens reads it (lib/recolor.js shownBox). Full screen has no frame,
   and reads 0. */
function padBox(){
  const r = pad.getBoundingClientRect(), s = pad.offsetWidth ? r.width / pad.offsetWidth : 1;
  const bx = pad.clientLeft * s, by = pad.clientTop * s;
  return { left: r.left + bx, top: r.top + by, width: r.width - 2 * bx, height: r.height - 2 * by };
}
function pos(e){ const r=padBox(); return { x:(e.clientX-r.left)*(CW/r.width), y:(e.clientY-r.top)*(CH/r.height) }; }

/* ---- stylus pressure ------------------------------------------------------
   Pressure scales the EXISTING per-point `size`. It is deliberately NOT a new
   field on the point.

   A `pressure` key would have round-tripped — the server does not shape-check
   points and POST preserves unknown fields — but the player renders posted
   Skribls from `size` alone, so a pressure-aware Flip would have looked one way
   in the editor and another to everybody who opened the link. Baking it into
   `size` at capture time means the player, the GIF/MP4/WebM exporters, the
   thumbnail renderer and every already-released client get it for free, and an
   old payload is still a valid new payload.

   Applied ONLY for pointerType 'pen'. Mouse reports a constant 0.5 while down
   and most touchscreens report 0 or 0.5, so honouring those would either halve
   every mouse stroke or make width depend on hardware that isn't measuring
   anything. A device with no stylus draws exactly as it did before.

   MIN keeps a feather-light touch visible: pressure 0 draws at 35% of the
   nominal width rather than vanishing. Erasing ignores pressure — a variable
   eraser is a way to leave streaks you cannot see. */
const PRESSURE_MIN = 0.35;
function sizeFor(e, base){
  if(erasing) return base;
  if(!e || e.pointerType !== 'pen') return base;
  const raw = typeof e.pressure === 'number' ? e.pressure : 0;
  // Chromium reports 0 on the first pen event of a stroke often enough that
  // trusting it would start every line at minimum width. Treat 0 as "no
  // reading yet" and fall through to the nominal size.
  // Shared curve/floor/toggle: lib/pressure.js. See the note in that file about
  // why the raw read stays per-surface.
  return (typeof SkriblPressure !== 'undefined' && SkriblPressure)
    ? SkriblPressure.sizeFrom(base, raw)
    : (raw > 0 ? base * (PRESSURE_MIN + (1 - PRESSURE_MIN) * Math.min(1, raw)) : base);
}
let reposActive=false, reposStart=null;
pad.addEventListener('contextmenu', e=>e.preventDefault());
const _padDown = e=>{ if(playing) return; if(pinching) return;
  // Space held = grab-pan; never a stroke (v211). Guarded HERE because Flip
  // draws on pointerdown, which fires BEFORE the mousedown the pan
  // intercept listens for — so a capture-phase mousedown was always too late.
  if(window._skriblSpaceHeld && window._skriblSpaceHeld()) return;
  // A STROKE BELONGS TO ONE POINTER. A second finger, or a palm landing beside
  // a pen, fired pointerdown while a stroke was already in progress: curCount
  // was reset to 1 and its point went into the SAME strokes array, so every
  // point captured up to that moment lost its group entry. The frame then
  // serialised with more points than strokeGroups accounts for and the server
  // refused the share:
  //   'frames[9].strokeGroups' accounts for 317 points, but the strokes array
  //   contains 318.
  // Reported from the live demo; reproduced by dispatching a second pointerdown
  // mid-stroke, which gives 22 points against 1 group. isPrimary is NOT enough
  // — each pointerType has its own primary, so a pen and a palm are both
  // primary — hence the id comparison.
  //
  // The Pad cannot reach this shape at all: it accumulates into a separate
  // `currentStroke` and concatenates it with its group count in one step
  // (app.js endDraw/commitActiveStroke), so the two can never disagree. Flip
  // pushes into the shared array and counts alongside it, which is what makes
  // the guard load-bearing here and unnecessary there.
  if(drawing && e.pointerId !== strokePointerId) return;
  e.preventDefault(); disarmAll();
  if(reposMode && bgImage && photoEnabled && photoFit==='cover'){       // pan the image, don't draw
    reposActive=true; reposStart={x:e.clientX,y:e.clientY,ox:photoOffX,oy:photoOffY};
    try{ pad.setPointerCapture(e.pointerId); }catch(_){ } return; }
  // eyedropper: this press drives the lens — a drag aims and lifting picks, a
  // touch tap moves it, a click picks (lib/eyedropper.js). The one-shot tap
  // sample stays as the fallback.
  if(picking){
    if(_eyedropper && _eyedropper.beginPick && _eyedropper.beginPick(e)) return;
    sampleColorAt(e); return;
  }
  // Recolor (lib/recolor.js): this press recolours the line under it, or each
  // line a drag crosses, and draws nothing.
  if(_recolor && _recolor.isArmed() && _recolor.press(e)) return;
  // Move mode intercepts BEFORE drawing, or dragging the artwork would lay a
  // stroke down the middle of it.
  if(moveMode){
    moveDragging = true;
    moveStart = { x:e.clientX, y:e.clientY, dx:moveDx, dy:moveDy };
    const st = document.querySelector('.flip-stage'); if(st) st.classList.add('dragging');
    pad.style.cursor = 'grabbing';
    try{ pad.setPointerCapture(e.pointerId); }catch(_){ }
    return;
  }
  // Liquify intercepts here too, and for the third instance of the same reason:
  // a tool that drags existing ink must not also lay new ink while it does it.
  if(flipTool === 'liquify'){
    try{ pad.setPointerCapture(e.pointerId); }catch(_){ }
    liquifying = true; liquifyPointerId = e.pointerId;
    redoStack.length = 0;      // a new edit invalidates the redo branch
    liquifyBegin(pos(e));
    return;
  }
  // Fill intercepts before drawing too, and for a reason the others do not
  // have: it is a TAP, not a drag. There is no stroke to lay and nothing to
  // follow the pointer, so it commits immediately and returns.
  if(flipTool === 'fill'){
    try{ pad.setPointerCapture(e.pointerId); }catch(_){ }
    doFill(pos(e));
    return;
  }
  // Stamp is a tap for the same reason and lands in the same place. The press
  // also puts the shelf away and still places, the way the shape picker steps
  // aside for the press that draws -- see stampPopDismiss.
  if(flipTool === 'stamp'){
    try{ pad.setPointerCapture(e.pointerId); }catch(_){ }
    { const _st = document.getElementById('stampPop'); if(_st) _st.hidden = true; }
    doStamp(pos(e));
    return;
  }
  // Smudge and blur intercept for Liquify's reason, stated there: a tool that
  // works on existing ink must not also lay new ink while it does it.
  if(flipTool === 'smudge' || flipTool === 'blur'){
    try{ pad.setPointerCapture(e.pointerId); }catch(_){ }
    fieldActive = true; fieldPointerId = e.pointerId;
    redoStack.length = 0;
    fieldBegin(pos(e), flipTool === 'smudge' ? 'Smudge' : 'Blur');
    if(flipTool === 'blur'){ blurMove(pos(e)); render(); }
    return;
  }
  // Reveal brings the page before's lines over where it rubs, and lays no ink
  // of its own (lib/reveal.js; revealDown below).
  if(flipTool === 'reveal'){ revealDown(e); return; }
  // Select intercepts BEFORE drawing, the same place moveMode does and for the
  // same reason: dragging a selection must not also lay a stroke through it.
  if(flipTool === 'select'){
    try{ pad.setPointerCapture(e.pointerId); }catch(_){ }
    selecting = true; selPointerId = e.pointerId;
    selDown(pos(e), e.pointerType === 'touch');
    return;
  }
  // The shape picker is tool OPTIONS, not a dialog: the press that starts
  // your shape shoves it aside and the SAME gesture draws. Twin of the Pad
  // rule in editor_draw.js — separate copies of the picker, separate copies
  // of its manners (verify_tray says so twice on purpose). Tap Shape for it
  // back. BELOW every press-swallowing guard, same as Pad and for the same
  // reason: the picker steps aside only for a press that actually draws.
  { const _sp=document.getElementById('shapePop');
    if(_sp && !_sp.hidden) _sp.hidden=true; }
  // TEXT (lib/textwrite.js, the Pad's twin in editor_draw.js): the press says
  // WHERE the words go and the typing sheet comes up. Nothing is ink, and
  // nothing goes on the page, until Write it.
  if(flipTool==='shape' && shapeKind==='text' && window.SkriblText){
    window.SkriblText.press(e, pos(e));
    return;
  }
  try{ pad.setPointerCapture(e.pointerId); }catch(_){ }
  drawing=true; strokePointerId=e.pointerId; curCount=1; redoStack.length=0; noteAction('stroke');
  document.body.classList.add('stroking');   // the chrome recedes while the pen is down (flip.css)
  // A stroke belongs to the page it STARTED on. Every later step used frame(),
  // which re-reads the current index — so changing page mid-stroke (tapping a
  // thumbnail, the pagebar, or holding an arrow to riffle) pushed the remaining
  // points and the group count onto whichever page had become current. The
  // result was one page with points and no group and another with a group and
  // no points, which the server rejects on share:
  //   'frames[0].strokeGroups' accounts for 0 points, but the strokes array
  //   contains 3.
  // Reported from the live demo on a phone; reproduced as 4 points / 0 groups.
  strokeFrame = frame();
  const p=pos(e); smoothPt={x:p.x,y:p.y}; lastRaw={x:p.x,y:p.y};
  if(flipTool==='shape'){
    // No first point and no group yet: a shape commits as one run on release,
    // so curCount stays 0 until then and endStroke pushes the real count.
    _shapeAnchor={x:p.x,y:p.y}; _shapePrev=null; curCount=0; render(); return;
  }
  _brushLastPt = null;
  const dsize = _brushWidth(sizeFor(e, _eraserSize(size, erasing)), p, erasing); const pcol = erasing ? color : penColorFor(color);
  _brushLastPt = {x:p.x, y:p.y};
  _liveHead = null;         // no stroke is live while the cache paints the finished ink
  liveBegin(strokeFrame);   // before the first point: the cache is the ink BEFORE this stroke
  _liveHead = { x:p.x, y:p.y, color: pcol, size: dsize, t: flipNow(strokeFrame), erase: erasing, start: true };
  // Which pen draws it, noted on its first point (lib/brushes.js PENS; drawDot, drawLine).
  const _pen = (!erasing && flipTool === 'pen' && window.SkriblBrush && SkriblBrush.penNote) ? SkriblBrush.penNote() : '';
  if(_pen) _liveHead.pen = _pen;
  strokeFrame.strokes.push(_liveHead);
  // WATERCOLOR (lib/flipwater.js): a water line's brush, colour and time, laid on the page's water.
  if(_pen === 'water' && !(_flipWater && _flipWater.begin(strokeFrame, _liveHead))) delete _liveHead.pen;
  // INK POOLS WHERE THE PEN RESTS (lib/inkpool.js, shared with the Pad): points at
  // the resting nib, on this stroke's page, counted and timed as a move's are.
  if(window.SkriblInkPool && !erasing && _liveHead.pen !== 'water') window.SkriblInkPool.begin({
    live: ()=>drawing && !erasing,
    last: ()=>{ const _s=(strokeFrame || frame()).strokes; return _s[_s.length-1]; },
    count: ()=>curCount,
    add: (q)=>{ curCount++; _brushLastPt={x:q.x, y:q.y};
      (strokeFrame || frame()).strokes.push({ x:q.x, y:q.y, color:q.color, size:q.size, t:flipNow(), erase:false });
      render(); }
  });
  render(); };
pad.addEventListener('pointerdown', _padDown);
// A FINGER THAT LIFTED WITHOUT THE PAGE HEARING IT (after v325, the owner's
// iPhone) kept its stroke "down" and cost the next one; lib/lostlift.js,
// shared with the Pad, ends the stuck stroke as it stands and lets the next
// finger draw.
// A rub with Reveal is a finger down too, and its lift can go missing the same
// way: it ends as it stands, keeping what it brought, and the next finger rubs.
if(window.SkriblLostLift) window.SkriblLostLift.watch(pad, {
  owner: ()=>(drawing ? strokePointerId : (_rv ? _rv.id : null)),
  end: ()=>{ if(drawing) endStroke(); else if(_rv) endRevealDrag(); },
  down: _padDown
});
// What the screen said (lib/inputlog.js, shared with the Pad): only with
// ?inputlog in the address.
if(window.SkriblInputLog) window.SkriblInputLog.watch(pad, {
  editor: 'Flip',
  state: ()=>({ d: drawing, id: strokePointerId, pin: pinching, play: playing, tool: flipTool,
                g: frames[idx] ? frames[idx].strokeGroups.length : 0 })
});
pad.addEventListener('pointermove', e=>{
  if(pinching){ return; }
  if(liquifying){
    // Guarded on pointerId like every other drag here: a palm or a second
    // finger must not steer a gesture a different pointer started.
    if(e.pointerId === liquifyPointerId){ e.preventDefault(); if(liquifyMove(pos(e))) render(); }
    return;
  }
  if(_rv){ if(e.pointerId === _rv.id){ e.preventDefault(); revealMove(e); } return; }
  if(fieldActive){
    if(e.pointerId === fieldPointerId){
      e.preventDefault();
      const moved = (flipTool === 'smudge') ? smudgeMove(pos(e)) : blurMove(pos(e));
      if(moved) render();
    }
    return;
  }
  if(selecting){ if(e.pointerId === selPointerId) selMove(pos(e)); return; }
  if(moveDragging && moveStart){
    e.preventDefault();
    // Screen pixels -> canvas units, so a drag tracks the pointer exactly at
    // any zoom or display scale. Using raw clientX would move the drawing
    // faster or slower than the finger whenever the canvas is not 1:1.
    const r = padBox();
    moveDx = moveStart.dx + (e.clientX - moveStart.x) * (CW / r.width);
    moveDy = moveStart.dy + (e.clientY - moveStart.y) * (CH / r.height);
    applyMoveOffset();
    return;
  }
  if(reposActive){ e.preventDefault(); const r=pad.getBoundingClientRect();
    photoOffX=Math.max(0,Math.min(1, reposStart.ox - (e.clientX-reposStart.x)/r.width));
    photoOffY=Math.max(0,Math.min(1, reposStart.oy - (e.clientY-reposStart.y)/r.height));
    render(); return; }
  if(!drawing) return; e.preventDefault();
  const raw=pos(e); lastRaw={x:raw.x,y:raw.y};
  // Shape reads only the CURRENT position — it is a rubber band between two
  // corners, not a trail — so it takes the last sample and returns before any
  // of the per-point work below.
  if(flipTool==='shape'){
    _constrainActive = !!(e && e.shiftKey);
    _shapePrev = {a:_shapeAnchor, b:{x:raw.x,y:raw.y}, sq:_constrainActive};
    render(); return;
  }
  // EVERY SAMPLE THE BROWSER ACTUALLY CAPTURED, not just the one per frame it
  // hands to this listener. lib/inputsamples.js explains why at length; the
  // short version is that a pointermove arrives once per animation frame while
  // the digitiser samples at 120-240Hz, so a fast circle was being recorded as
  // a ~24-sided polygon and a slow one as a smooth curve. Reported from the
  // live demo in exactly those words.
  //
  // The events are passed through whole rather than reduced to coordinates:
  // sizeFor() reads pressure off the event, and taking positions from the batch
  // while taking pressure from the last event would flatten every taper.
  const _samples = (typeof SkriblInputSamples !== 'undefined')
    ? SkriblInputSamples.extract(e) : [e];
  const _mapped = [];
  for(let _i=0;_i<_samples.length;_i++){
    const _q = pos(_samples[_i]);
    _mapped.push({ ev:_samples[_i], x:_q.x, y:_q.y });
  }
  // Thinned from the last point actually COMMITTED, so the filter carries
  // across event boundaries instead of restarting every frame.
  const _kept = (typeof SkriblInputSamples !== 'undefined')
    ? SkriblInputSamples.thin(_mapped, _brushLastPt, SkriblInputSamples.MIN_DIST)
    : _mapped;
  for(let _i=0;_i<_kept.length;_i++){
    const _s = _kept[_i];
    let px, py;
    // The stabilizer, and the fix to a bug this rewrite exposed. This was:
    //     if(smoothingAlpha>=1 || erasing){ px=raw.x; py=raw.y; }
    //     if(flipTool==='shape'){ ... return; }
    //     else { smoothPt=...; px=smoothPt.x; py=smoothPt.y; }
    // where the `else` bound to the SHAPE test, not the smoothing one. So with
    // the stabilizer on, an eraser stroke had its precise point overwritten by
    // the smoothed one, directly contradicting the comment that said "erasing
    // stays precise". It was invisible at the default (stabilizer off, where
    // the smoothed point equals the raw one), which is why it survived.
    if(smoothingAlpha>=1 || erasing){ px=_s.x; py=_s.y; }
    else { smoothPt={x: smoothPt.x+(_s.x-smoothPt.x)*smoothingAlpha,
                     y: smoothPt.y+(_s.y-smoothPt.y)*smoothingAlpha};
           px=smoothPt.x; py=smoothPt.y; }
    // Shift-to-constrain — same shared helper and same stroke-start anchor as Pad.
    _constrainActive = !!(e && e.shiftKey);
    if(_constrainActive && typeof SkriblConstrain !== 'undefined'){
      const _sf = (strokeFrame || frame()).strokes, _a = _sf.length ? _sf[_sf.length - curCount] : null;
      if(_a){ const _c = SkriblConstrain.apply(_a, {x:px,y:py}, true); px=_c.x; py=_c.y; }
    }
    curCount++;
    const dsize = _brushWidth(sizeFor(_s.ev, _eraserSize(size, erasing)), {x:px,y:py}, erasing);
    const pcol = erasing ? color : penColorFor(color);
    _brushLastPt = {x:px, y:py};
    const _pt = { x:px, y:py, color: pcol, size: dsize, t: flipNow(), erase: erasing };
    if(_flipWater && _flipWater.drawing()) _flipWater.add(strokeFrame || frame(), _pt);
    else (strokeFrame || frame()).strokes.push(_pt);
  }
  if(window.SkriblInkPool && _kept.length) window.SkriblInkPool.moved();   // the pen moved: no pool yet
  // ONE render for the whole batch, not one per sample: painting is the
  // expensive half and the frame is only shown once anyway. (And none for a
  // move with another right behind it: what was drawn before this file came is
  // given to it all at once, _skribl_early_pen.html.)
  if(!e.more) render(); });
function endStroke(){
  if(reposActive){ reposActive=false; refreshAllThumbs(); scheduleSave(); return; }
  if(!drawing) return;
  if(window.SkriblInkPool) window.SkriblInkPool.end();   // the lift: the pool stops where it is
  // New work invalidates a pending clear-undo (review #4) -- a STROKE, not any
  // lift: this runs on every pointerup on the page, so the press on "Undo
  // clear" itself spent the backup before its click arrived, and the button
  // never worked by mouse or finger (after v326, the Flip review).
  invalidateClearUndo();
  // Settle: with smoothing on, the drawn point lags the finger — walk it to the real
  // release point so the stroke actually ends where the pen lifted.
  if(smoothingAlpha<1 && !erasing && smoothPt && lastRaw){
    // Carry the last captured width into the settle points. This read `size`,
    // the nominal slider value, which was invisible at constant width but with
    // pressure would snap the final few points back to full thickness — a blob
    // on the end of every tapered stroke.
    const _pts=(strokeFrame || frame()).strokes, _last=_pts.length ? _pts[_pts.length-1] : null;
    const dsize=(_last && typeof _last.size==='number') ? _last.size : size, pcol=penColorFor(color);
    for(let k=0;k<6;k++){ smoothPt={x: smoothPt.x+(lastRaw.x-smoothPt.x)*0.5, y: smoothPt.y+(lastRaw.y-smoothPt.y)*0.5};
      curCount++; const _sp = { x:smoothPt.x, y:smoothPt.y, color:pcol, size:dsize, t:flipNow(), erase:false };
      if(_flipWater && _flipWater.drawing()) _flipWater.add(strokeFrame || frame(), _sp); else (strokeFrame || frame()).strokes.push(_sp); }
    render();
  }
  if(flipTool==='shape'){
    const tgt = strokeFrame || frame();
    const pts = (_shapeAnchor && _shapePrev && typeof SkriblShapes !== 'undefined')
      ? SkriblShapes.points(shapeKind, _shapeAnchor, _shapePrev.b,
          {square:_shapePrev.sq, sides:shapeSides, radius:shapeRadius}) : [];
    if(pts.length > 1){
      const pcol = penColorFor(color), now = flipNow(tgt);
      for(let i=0;i<pts.length;i++) tgt.strokes.push({ x:pts[i].x, y:pts[i].y, color:pcol,
        size:size, t:now + i, erase:false, ...(i===0 ? { start:true } : {}) });
      curCount = pts.length;
    }
    _shapePrev=null; _shapeAnchor=null;
  }
  // Pen-up repaints in full whenever the live-stroke cache drew the last move:
  // without smoothing nothing below renders again, and the pad kept the cached
  // picture (verify_flipspeed found it: rounding left on the page).
  const _hadLive = !!_liveCache;
  drawing=false; smoothPt=null; lastRaw=null; _liveCache=null; _liveHead=null;
  if(_hadLive) render();
  document.body.classList.remove('stroking');   // pen up: the chrome returns
  const _tgt = (strokeFrame || frame());
  // A water line's lift: a point where it lifted, when the water moved on (lib/flipwater.js),
  // and the first time ever, a tip under the drop (lib/wetsign.js).
  if(_flipWater && _flipWater.drawing()){ curCount += _flipWater.lift(_tgt); if(_flipWetSign) _flipWetSign.tip(); }
  _tgt.strokeGroups.push(curCount);
  // Mirrored copies, one GROUP each — never appended to the original, or the
  // replay joins the two halves with a line straight across the canvas. Flip
  // also validates that strokeGroups accounts for every point on share, so a
  // reflection that skipped its group entry would be refused outright.
  if(curCount > 0 && window.SkriblMirror && SkriblMirror.active()){
    const _src = _tgt.strokes.slice(_tgt.strokes.length - curCount);
    const _n = SkriblMirror.count();
    for(let r=0;r<_n;r++){
      for(let i=0;i<_src.length;i++){
        const m = SkriblMirror.reflect(_src[i], CW, CH)[r];
        _tgt.strokes.push(Object.assign({}, _src[i], {x:m.x, y:m.y}));
      }
      _tgt.strokeGroups.push(_src.length);
    }
    // ONE LINE, ONE UNDO, as on the Pad: its copies go with it, and come with it. (They took a press each, the last copy first.)
    const _at = frames.indexOf(_tgt);
    if(_at >= 0 && actionLog[actionLog.length-1] === 'stroke'){ actionLog.pop(); noteAction({ type:'fill', quiet:true, idx:_at, groups:_n + 1 }); }
    render();
  }
  curCount=0; strokeFrame=null; strokePointerId=null;
  flipKeep();   // the page with this stroke, for a Redo after its Undo
  refreshThumb(idx); updateToolState(); scheduleSave(); }
function endMoveDrag(){
  if(!moveDragging) return;
  moveDragging = false;
  const st = document.querySelector('.flip-stage'); if(st) st.classList.remove('dragging');
  if(moveMode) pad.style.cursor = 'grab';
  // Thumbs update on release, not on every pointer event: repainting 62 of
  // them per frame of a drag is what makes a move feel heavy.
  moveTargets().forEach(i=>refreshThumb(i));
}
window.addEventListener('pointerup', endMoveDrag);
window.addEventListener('pointercancel', endMoveDrag);
window.addEventListener('pointerup', endStroke);
window.addEventListener('pointercancel', endStroke);
// On window, not on the pad: releasing outside the canvas has to finish the
// drag, or the selection stays glued to the pointer. Same reason endStroke and
// endMoveDrag are bound here.
function endLiquifyDrag(e){
  if(!liquifying) return;
  if(e && e.pointerId != null && e.pointerId !== liquifyPointerId) return;
  liquifying = false; liquifyPointerId = null;
  // liquifyEnd returns the page it committed to, which is not necessarily the
  // one on screen: releasing after a page change must refresh the thumbnail of
  // the page that actually changed.
  const at = liquifyEnd();
  if(at !== false){
    render(); refreshThumb(at); updateToolState(); scheduleSave();
  }
}
window.addEventListener('pointerup', endLiquifyDrag);
window.addEventListener('pointercancel', endLiquifyDrag);
/* Smudge and blur end the same way and for the same reasons: bound to the
   WINDOW so a release outside the canvas still finishes the gesture, and
   guarded on pointerId so a second finger cannot end someone else's drag. */
function endFieldDrag(e){
  if(!fieldActive) return;
  if(e && e.pointerId != null && e.pointerId !== fieldPointerId) return;
  fieldActive = false; fieldPointerId = null;
  const at = fieldEnd();
  if(at !== false){ render(); refreshThumb(at); updateToolState(); scheduleSave(); }
}
window.addEventListener('pointerup', endFieldDrag);
window.addEventListener('pointercancel', endFieldDrag);

/* REVEAL (lib/reveal.js has the what and the why): the page before's lines
   come onto this page exactly where the rub passes, at the eraser's width.
   While the finger is down each move rebuilds this page's tail (the copies
   so far, as runs of pen points) and repaints, once a frame; the lift makes
   them one action, as a fill or a stamp is: one rub, one Undo. Bound to the
   window and guarded on pointerId, as the other drags here are. */
let _rv = null, _rvModel = null, _rvRaf = 0;
const _revealNoted = Object.create(null);
function revealNote(k, words){ if(_revealNoted[k]) return; _revealNoted[k] = true; chip(words); }
function _revealRadius(){ return _eraserSize(size, true) / 2; }
function revealDown(e){
  if(_rv) return;
  if(!window.SkriblReveal){ revealNote('none', 'Reveal is unavailable'); return; }   // as Stamps says it
  // Page 1 has no page before it (the owner's yes: it does nothing, and a
  // quiet note says so the first time).
  if(idx < 1 || !frames[idx - 1]){ revealNote('first', 'Reveal brings back the page before. Page 1 has none.'); return; }
  const src = frames[idx - 1], tgt = frame();
  if(!src.strokes.length){ revealNote('empty', 'The page before is empty, so there is nothing to bring back'); return; }
  try{ pad.setPointerCapture(e.pointerId); }catch(_){ }
  // The page before, read once and kept while its ink is the same.
  const sig = _inkSig(src);
  if(!_rvModel || _rvModel.src !== src || _rvModel.sig !== sig)
    _rvModel = { src: src, sig: sig, m: SkriblReveal.parse(src.strokes, src.strokeGroups) };
  const p = pos(e);
  _rv = { id: e.pointerId, tgt: tgt, at: idx, base: tgt.strokes.length, groups: tgt.strokeGroups.length,
          g: SkriblReveal.begin(_rvModel.m, tgt.strokes, tgt.strokeGroups), last: p, runs: [],
          seen: false, full: false };
  document.body.classList.add('stroking');   // the chrome recedes, as for a stroke
  // THE LIVE-STROKE CACHE, AS THE PEN HAS IT (liveBegin): what lies under the
  // page and its own ink painted once, at the press, and only the copies each
  // frame after. At a phone's pace (402 wide, the CPU 4x slower), a rub on a
  // page of 12,000 points over a page before of 15,000 held 233 ms a frame at
  // the 90th percentile repainting the whole page each time, and 33 with
  // this; on pages of 5,000 each, 16.7, the pen's own. Safe where painting
  // over is all a copy does: when the page before has no see-through runs,
  // every copy is opaque and the page's layer budget cannot change under the
  // rub (or it is past the budget already).
  _liveCache = null;
  if(_overBudgetOf(tgt.strokes) || layerableCount(src.strokes, strokeAlphaOf) === 0) liveBegin(tgt);
  revealRub(p, p);
}
function revealMove(e){
  const evs = (typeof SkriblInputSamples !== 'undefined') ? SkriblInputSamples.extract(e) : [e];
  for(const ev of evs){ const p = pos(ev); revealRub(_rv.last, p); _rv.last = p; }
}
// The rub from a to b, and its reflections when Mirror is on: the eraser
// mirrors, so the brush that reveals does too (each reflection uncovers the
// page before's own lines where it passes; nothing is reflected onto the page).
function revealRub(a, b){
  const r = _revealRadius(), now = performance.now();
  let any = SkriblReveal.cover(_rv.g, a, b, r, now);
  if(window.SkriblMirror && SkriblMirror.active()){
    const ra = SkriblMirror.reflect(a, CW, CH), rb = SkriblMirror.reflect(b, CW, CH);
    for(let k = 0; k < ra.length; k++) if(SkriblReveal.cover(_rv.g, ra[k], rb[k], r, now)) any = true;
  }
  if(any){ _rv.seen = true; if(!_rvRaf) _rvRaf = requestAnimationFrame(revealPaint); }
}
function revealPaint(){
  _rvRaf = 0;
  if(!_rv) return;
  const tgt = _rv.tgt;
  let runs = SkriblReveal.runs(_rv.g), pts = 0, keep = 0;
  // Within the page's room, as a stamp is (STAMP_POINT_CAP, under the server's).
  for(; keep < runs.length; keep++){
    if(_rv.base + pts + runs[keep].length > STAMP_POINT_CAP
       || _rv.groups + keep + 1 > STAMP_GROUP_CAP){ _rv.full = true; break; }
    pts += runs[keep].length;
  }
  runs = runs.slice(0, keep);
  tgt.strokes.length = _rv.base;
  for(const run of runs) for(const q of run) tgt.strokes.push(q);
  _rv.runs = runs;
  if(frame() === tgt) render();
}
function endRevealDrag(e){
  if(!_rv) return;
  if(e && e.pointerId != null && e.pointerId !== _rv.id) return;
  if(_rvRaf){ cancelAnimationFrame(_rvRaf); _rvRaf = 0; }
  revealPaint();
  const R = _rv; _rv = null; _liveCache = null;   // the lift repaints in full, as the pen's does
  document.body.classList.remove('stroking');
  if(R.full) revealNote('full', 'This page is full, so Reveal can’t bring more over');
  if(!R.runs.length){
    R.tgt.strokes.length = R.base;
    // Nothing under the rub, and nothing that was already here (R.g.met):
    // say where to rub, once.
    if(!R.seen && !R.g.met && !R.full) revealNote('miss', 'Rub over the faint lines of the page before to bring them back');
    render();
    return;
  }
  invalidateClearUndo();
  for(const run of R.runs) R.tgt.strokeGroups.push(run.length);
  redoStack.length = 0;
  noteAction({ type:'fill', label:'Reveal', idx: frames.indexOf(R.tgt), groups: R.runs.length });
  render(); flipKeep();
  const at = frames.indexOf(R.tgt);
  if(at >= 0) refreshThumb(at);
  updateToolState(); scheduleSave();
}
// A pinch takes the rub back as if it never happened: nothing it brought stays.
function abortReveal(){
  if(!_rv) return;
  if(_rvRaf){ cancelAnimationFrame(_rvRaf); _rvRaf = 0; }
  _rv.tgt.strokes.length = _rv.base; _rv = null; _liveCache = null;
  document.body.classList.remove('stroking');
  render();
}
window.addEventListener('pointerup', endRevealDrag);
window.addEventListener('pointercancel', endRevealDrag);

function endSelDrag(e){
  if(!selecting) return;
  if(e && e.pointerId != null && e.pointerId !== selPointerId) return;
  selecting = false; selPointerId = null;
  selUp(e ? pos(e) : { x:0, y:0 });
  selMode = null;
}
window.addEventListener('pointerup', endSelDrag);
window.addEventListener('pointercancel', endSelDrag);

/* Custom canvas cursors (pad-style). Eraser = a ring at the 3x footprint; pen = a
   ring at the brush footprint with a little crosshair. One handler swaps them; both
   hide while playing or while the eyedropper is active (which uses the OS crosshair). */
const eraserCursor = document.createElement('div');
eraserCursor.className = 'flip-eraser-cursor';
document.querySelector('.flip-wrap').appendChild(eraserCursor);
const brushCursor = document.createElement('div');
brushCursor.className = 'flip-brush-cursor';
document.querySelector('.flip-wrap').appendChild(brushCursor);
/* Liquify's reach is WIDER than the brush paints, so it needs its own ring or
   the tool lies about what it will catch. Dashed rather than solid to say
   "influence" instead of "footprint" — a solid ring that size would read as an
   enormous brush about to lay ink. */
const liquifyCursor = document.createElement('div');
liquifyCursor.className = 'flip-liquify-cursor';
document.querySelector('.flip-wrap').appendChild(liquifyCursor);
/* The brush/eraser ring trailed the ink on a phone, badly enough that a fast
 * scribble showed the ring lagging behind the line it was supposedly marking.
 * Three causes, all in here, all fixed:
 *
 *  1. IT RAN ON TOUCH. pointermove fires for touch too, so a DOM ring chased a
 *     finger that was already on the glass. It marks where the brush WILL land,
 *     which is information a mouse user needs and a finger user already has by
 *     looking at their hand — and being DOM, it can only ever arrive after the
 *     ink. Now mouse (and pen) only.
 *  2. left/top ON EVERY MOVE. Those are layout-and-paint properties, so the
 *     ring could not be composited independently of the canvas. transform is.
 *  3. getBoundingClientRect() ON EVERY EVENT. A forced synchronous layout read
 *     per pointermove, in the same frame as the stroke draw. The rect is now
 *     cached and invalidated on resize/scroll/zoom rather than re-measured
 *     thousands of times a stroke.
 */
let _padRect = null;
function _padRectCached(){
  if(!_padRect) _padRect = pad.getBoundingClientRect();
  return _padRect;
}
function invalidatePadRect(){ _padRect = null; }
window.addEventListener('resize', invalidatePadRect);
window.addEventListener('scroll', invalidatePadRect, true);
window.addEventListener('orientationchange', invalidatePadRect);

// Eraser width: the pen size times a shared multiplier (lib/erasersize.js).
// This 3 used to be written out seven times across the two editors, including
// in the two eraser-CURSOR sites, where a drifted copy would leave the ring
// lying about how much it erases. Fall back to the shipped 3 so a surface that
// somehow loads without the lib erases exactly as it always did.
function _eraserSize(size, erase) {
  return (typeof SkriblEraser !== 'undefined' && SkriblEraser)
    ? SkriblEraser.sizeFor(size, erase)
    : (erase ? size * 3 : size);
}

function moveEraserCursor(e){
  const r = _padRectCached();
  const sz = _eraserSize(size, true) * (r.width / CW);
  eraserCursor.style.width = sz + 'px'; eraserCursor.style.height = sz + 'px';
  eraserCursor.style.transform =
    'translate3d(' + (e.clientX - r.left) + 'px,' + (e.clientY - r.top) + 'px,0) translate(-50%,-50%)';
  eraserCursor.style.display = 'block';
}
function moveBrushCursor(e){
  const r = _padRectCached();
  const sz = Math.max(2, size * (r.width / CW));
  brushCursor.style.width = sz + 'px'; brushCursor.style.height = sz + 'px';
  brushCursor.style.transform =
    'translate3d(' + (e.clientX - r.left) + 'px,' + (e.clientY - r.top) + 'px,0) translate(-50%,-50%)';
  brushCursor.style.display = 'block';
}
function moveLiquifyCursor(e){
  clearTimeout(_reachTimer);   // the pointer's ring takes over from the size row's
  const r = _padRectCached();
  const sz = reachFor(flipTool) * 2 * (r.width / CW);
  liquifyCursor.style.width = sz + 'px'; liquifyCursor.style.height = sz + 'px';
  liquifyCursor.style.transform =
    'translate3d(' + (e.clientX - r.left) + 'px,' + (e.clientY - r.top) + 'px,0) translate(-50%,-50%)';
  liquifyCursor.style.display = 'block';
}
/* WHICH TOOL AM I HOLDING? Until now the canvas could not answer that. Liquify
   has its dashed influence ring and the eraser its circle, but Smudge, Blur,
   Fill, Select, Stamps, Shape and Artwork ALL fell through to the pen's ring --
   seven tools wearing one cursor, so the only way to know what a drag would do
   was to remember what you last tapped.
   
   The badge is the tool's OWN icon, asked of the tool registry rather than
   copied, so it cannot drift from the tray: there is one drawing of each tool
   and this is it. It rides beside the ring rather than replacing it, because
   the ring still says how big the brush is and that is a different question.
   Hidden while the pointer is down -- during a stroke you know what you picked,
   and a glyph following your hand across your own drawing is in the way. */
const toolBadge = document.createElement('div');
toolBadge.className = 'flip-tool-badge';
document.querySelector('.flip-wrap').appendChild(toolBadge);
let _badgeFor = null;
function syncToolBadge(){
  if(_badgeFor === flipTool) return;
  _badgeFor = flipTool;
  // The registry's one drawing of the tool (lib/toolshelf.js iconFor): the
  // pen's shelf button is the swoosh canvas, so lifting its svg found none.
  toolBadge.innerHTML = toolShelf ? toolShelf.iconFor(flipTool) : '';
}
function moveToolBadge(e){
  syncToolBadge();
  if(!toolBadge.innerHTML){ toolBadge.style.display='none'; return; }
  const r = pad.getBoundingClientRect();
  toolBadge.style.transform =
    'translate(' + (e.clientX - r.left + 13) + 'px,' + (e.clientY - r.top + 13) + 'px)';
  toolBadge.style.display = 'block';
}
function hideCursors(){ toolBadge.style.display='none'; eraserCursor.style.display='none'; brushCursor.style.display='none';
  liquifyCursor.style.display='none'; }
pad.addEventListener('pointermove', e=>{
  // A finger is its own cursor. Anything but a mouse or pen gets nothing.
  if(e.pointerType && e.pointerType !== 'mouse' && e.pointerType !== 'pen'){
    hideCursors(); return;
  }
  if(playing || picking || (_recolor && _recolor.isArmed())){ hideCursors(); return; }
  if(ZoomView && ZoomView.isZoomed()){ hideCursors(); return; }   // use a normal cursor while magnified
  // Blur and Smudge reach the way Liquify does (reachFor), so they wear its
  // ring: the owner asked where the blur's edge was, and the pen's ring said
  // the brush was a sixth of the size it is.
  if(REACH_TOOLS.has(flipTool)){
    moveLiquifyCursor(e); eraserCursor.style.display='none'; brushCursor.style.display='none';
  }
  else if(erasing || flipTool === 'reveal'){ moveEraserCursor(e); brushCursor.style.display='none'; liquifyCursor.style.display='none'; }
  else { moveBrushCursor(e); eraserCursor.style.display='none'; liquifyCursor.style.display='none'; }
  // The badge is orthogonal to which ring is showing: every tool gets it, and
  // it is suppressed MID-STROKE rather than mid-tool. `drawing` alone, never
  // `erasing`: that flag is set from the TOOL (line 3087, `erasing = flipTool
  // === 'eraser'`), so including it hid the eraser's badge permanently rather
  // than for the length of a stroke -- caught by the assertion that every tool
  // shows one, which is why it is written over the whole roster.
  if(drawing || _rv) toolBadge.style.display='none';
  else moveToolBadge(e);
});
pad.addEventListener('pointerleave', hideCursors);

/* ---- canvas magnify: pinch-zoom + two-finger pan + a small HUD (ported from the
   Pad). Only #zoomLayer is CSS-transformed, so pos()'s getBoundingClientRect math
   keeps mapping touches correctly. Drawing is suspended during a pinch. ---- */
function abortStrokeForPinch(){
  if(window.SkriblInkPool) window.SkriblInkPool.end();   // a pool stops with its stroke
  if(reposActive){ reposActive=false; return; }
  abortReveal();
  if(!drawing) return;
  const s=(strokeFrame || frame()).strokes;
  if(curCount>0 && s.length>=curCount) s.splice(s.length-curCount, curCount);
  drawing=false; curCount=0; smoothPt=null; lastRaw=null; strokeFrame=null; strokePointerId=null; _liveHead=null; render();
  document.body.classList.remove('stroking');   // aborted stroke: the chrome returns too
  updateFlipEmptyHint();   // ...and an empty page is an empty page, its papers in the bar (as the Pad's)
}
// The pinch (begin, move, end, the two-finger touchstart on the pad) lives in
// lib/canvaszoom.js since v315, one gesture for both editors; Flip passes its
// own half -- abortStrokeForPinch above, and when a pinch may start.

// The magnifier lives in lib/canvaszoom.js since v315 (SK312-003) -- Pad's
// implementation, shared. What Flip owns is passed in:
//  * Space has two owners here BY DESIGN and they are scoped to be mutually
//    exclusive: not zoomed -> play/stop (registered near the bottom of this
//    file); zoomed -> hold to grab-pan. So Space pans only while zoomed, and is
//    registered with KeyRegistry under that scope. The draw-suppression lives in
//    the pointerdown stroke start, which refuses while Space is held at ANY zoom.
//  * The drawing surface shows a crosshair while zoomed.
(function initCanvasZoom(){
  const flipWrap=document.querySelector('.flip-wrap');
  if(!window.SkriblCanvasZoom || !flipWrap) return;
  ZoomView = window.SkriblCanvasZoom.create({
    wrap: flipWrap,
    keyRegistry: { surface: 'flip', label: 'hold to grab-pan the magnified canvas' },
    onPaint: (z) => { pad.style.cursor = z > 1.001 ? 'crosshair' : ''; },
    pinch: { surface: pad, canStart: () => !playing && !reposMode,
             onStart: abortStrokeForPinch, set: (on) => { pinching = on; } }
  });
})();

/* ---- frame strip ---- */
const strip = document.getElementById('strip');
const DEL_SVG='<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18"/></svg>';
/* THE HOLD'S × IS DRAWN (the strip at 12px). Typed, it sat a pixel off the
   badge's centre in two of this box's faces, and differently in each; drawn,
   it is one mark in every font, as Forever's ∞ is. The badge's name still
   says the count in words. */
const HOLD_X='<svg class="holdx" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M2 2l6 6M8 2l-6 6"/></svg>';
function disarmAll(){
  // _tiles(), not children: see refreshThumb. armedDel is a PAGE index and
  // can be past the paste ghost, which would disarm a different tile's X.
  if(armedDel >= 0){ const prev=_tiles()[armedDel]; if(prev){ const pd=prev.querySelector('.del'); if(pd){ pd.classList.remove('armed'); pd.title='Delete page'; pd.setAttribute('aria-label', 'Delete page ' + (armedDel + 1)); } } armedDel=-1; }
  if(armedClear){ armedClear=false; const cb=document.getElementById('clear'); if(cb){ cb.classList.remove('armed'); cb.title='Delete all pages (keeps music and background)'; const cl=document.getElementById('clearLabel'); if(cl) cl.textContent='Clear all pages'; } }
}
/* ---- page toolbar --------------------------------------------------
   Acts on the SELECTED page. syncPagebar() is called from buildStrip(), which
   already runs after every mutation, so there is no second place to keep in
   step. Disabled during playback for the same reason the strip is inert then. */
const pagebar=document.getElementById('pagebar');
const pbWho=document.getElementById('pbWho'), pbLeft=document.getElementById('pbLeft'),
      pbRight=document.getElementById('pbRight'), pbCopy=document.getElementById('pbCopy'),
      pbDel=document.getElementById('pbDel'),
      pbDraw=document.getElementById('pbDraw'),
      pbLoop=document.getElementById('pbLoop'), pbUnder=document.getElementById('pbUnder');
// The Pad shows the recorded length beside Play; Flip can state its animation
// length exactly: one pass as it plays (lib/holdtiming.js plan, each page at
// its own length, a page that draws itself as long as its strokes took, a
// loop's stretch as many times as it runs), as the music drawer counts it.
// Same badge, same m:ss format.
const flipDurationEl=document.getElementById('flipDuration');
// the Pad counts UP in its badge while playing (editorReplayFrame ->
// formatDuration(elapsed)), then restores the total on stop. Flip showed a static
// total, so during playback there was no sense of progress. Same behaviour here,
// driven by rAF so the readout is smooth regardless of fps, and read off THE
// PAGE ON SCREEN (flipBadgeAt: where it starts in the pass, where it ends, and
// when it went up), so it keeps with the pages from the page Play starts on,
// through a scrub, a pause, a new speed or a page the song's beat skips, and
// waits at a page's end for the next. It counted a clock of its own against
// pages over fps, as if every page were one frame: with a page that draws
// itself the pass was a tenth of a second, and the badge wrapped ten times a
// second (the owner: "the time does not show accurately, it just flickers").
let flipElapsedRAF=null, flipBadgePlan=null, flipBadgeAt=null;
function fmtFlipSecs(secs){
  if(secs < 60) return (secs < 9.95 ? secs.toFixed(1) : Math.round(secs)) + 's';
  const m=Math.floor(secs/60), r=Math.round(secs%60);
  const mm=(r===60)?m+1:m, ss=(r===60)?0:r;
  return mm+':'+String(ss).padStart(2,'0');
}
function flipPassPlan(){ return window.SkriblHold ? window.SkriblHold.plan(frames, fps, docLoop) : null; }
function flipTotalSecs(){ const p=flipPassPlan(); return p ? p.cycle/1000 : totalHoldUnits(0, frames.length-1)/(fps||12); }
// Play count i's slot in one pass (as _playPage reads it): a forever loop
// goes round inside its stretch, any other pass whole.
function _passSlot(p, i){
  const n=p.slots.length;
  if(p.forever && i >= n){ const a=p.loop.from, len=p.loop.to-a+1; return a + ((i - a) % len); }
  return ((i % n) + n) % n;
}
// The page play count i puts on screen, now: the badge reads from it.
function flipBadgeFrom(i){
  const p=flipBadgePlan; if(!p || !p.slots.length) return;
  const k=_passSlot(p, i);
  // Paused (a scrub), it went up at the paused moment: a resume moves that on.
  flipBadgeAt={ ms:p.starts[k], end:p.starts[k]+p.ms[p.slots[k]], at:playPaused ? flipPausedAt : performance.now() };
  flipBadgeShow();
}
// Where the pages are in the pass, in the animation's own time: the page on
// screen's start and how long it has been up (at the watching speed), and
// no further than its end, so the badge never runs ahead of the next page.
function flipBadgeShow(){
  const b=flipBadgeAt; if(!b || !flipDurationEl) return;
  const now=playPaused ? flipPausedAt : performance.now();
  const ms=Math.min(b.end, b.ms + Math.max(0, now - b.at) * flipRate);
  flipDurationEl.dataset.ms=ms.toFixed(1);   // to the tenth of a millisecond, for the harness
  flipDurationEl.textContent=fmtFlipSecs(ms/1000);
}
function startFlipElapsed(resume){
  if(!flipDurationEl) return;
  if(!resume){ flipBadgePlan=flipPassPlan(); flipBadgeAt=null; }   // the first page sets it (playStep)
  const tick=()=>{
    if(!playing){ flipElapsedRAF=null; return; }
    flipBadgeShow();
    flipElapsedRAF=requestAnimationFrame(tick);
  };
  flipElapsedRAF=requestAnimationFrame(tick);
}
function stopFlipElapsed(){
  if(flipElapsedRAF){ cancelAnimationFrame(flipElapsedRAF); flipElapsedRAF=null; }
  flipBadgePlan=null; flipBadgeAt=null;
  if(flipDurationEl) delete flipDurationEl.dataset.ms;
  syncFlipDuration();                      // back to the total
}

function syncFlipDuration(){
  if(!flipDurationEl) return;
  if(playing) return;                      // the ticker owns the badge while playing
  // m:ss is the Pad's format because a recording runs for seconds. A flipbook
  // usually does not — 5 pages at 12fps is 0.42s, which m:ss renders as "0:00"
  // and reads as broken. Sub-minute durations show one decimal instead.
  flipDurationEl.textContent = fmtFlipSecs(flipTotalSecs());
  flipDurationEl.title=frames.length+' page'+(frames.length===1?'':'s')+' at '+(fps||12)+' fps';
  // The music drawer says what the loop is against the animation (lib/musicdrawer.js).
  if(typeof syncMusicDrawer==='function') syncMusicDrawer();
}

function syncPagebar(){
  if(!pagebar) return;
  const f=frames[idx], n=frames.length;
  // The page tools that need a second page wait for it on a desk (flip.css,
  // THE PAGE TOOLS WAIT FOR A SECOND PAGE).
  document.body.classList.toggle('one-page', n < 2);
  /* "21/43", not "Page 21 / 43". The word cost 40px in a bar that was ALREADY
     overflowing: nowrap, and at 360 its contents measured 369px inside 340,
     so the Delete button was being clipped off the end before any of tonight's
     work went near it. In a bar whose every other control is a page operation,
     sitting directly above a filmstrip of numbered pages, "Page" is a word
     spending real estate to say what the context already says.
     The ACCESSIBLE name keeps the full sentence — terse to look at, complete to
     listen to, which is the trade a visual abbreviation should always make. */
  // With a span lit, every control here means "these pages". Nothing is added
  // or hidden — the readout and the titles change, which is the whole of the
  // affordance. A control that silently changed scope would be worse than a
  // new button; one that says so is better than both.
  const sp = pageSpan();
  const cnt = sp ? SkriblPageSpan.count(sp) : 1;
  const these = sp ? 'these ' + cnt + ' pages' : 'this page';
  const say = sp ? 'Pages ' + (sp.from+1) + ' to ' + (sp.to+1) + ' of ' + n
                 : 'Page ' + (idx+1) + (n>1 ? ' of ' + n : '');
  // The canvas's accessible name carries the page too (SK-AUD-004): the
  // counter above the strip is hidden on the compact size class, and the
  // canvas is the object a screen reader lands on.
  const cv = document.getElementById('pad');
  if(cv) cv.setAttribute('aria-label', 'Drawing canvas, ' + say.charAt(0).toLowerCase() + say.slice(1));
  if(pbWho){
    pbWho.textContent = sp ? SkriblPageSpan.label(sp) + '/' + n
                           : (idx+1) + (n>1 ? '/' + n : '');
    pbWho.setAttribute('aria-label', say);
    pbWho.title = say + (sp ? ' selected — Esc to drop the range' : '');
    pbWho.classList.toggle('span', !!sp);
  }
  if(pbLeft){ pbLeft.disabled = playing || (sp ? sp.from===0 : idx===0);
    pbLeft.title = 'Move ' + these + ' left'; }
  if(pbRight){ pbRight.disabled = playing || (sp ? sp.to===n-1 : idx===n-1);
    pbRight.title = 'Move ' + these + ' right'; }
  if(pbCopy){ pbCopy.disabled = playing; pbCopy.title = 'Copy ' + these; }
  if(pbDel){ pbDel.disabled = playing || n<=1 || cnt>=n;
    pbDel.title = 'Delete ' + these; }
  // The drawer's bulk switch reads "on" only while EVERY page is on, so setting
  // one page individually has to re-read it or it lies about the document.
  if(typeof syncDrawOnBtn === 'function') syncDrawOnBtn();
  if(pbDraw){
    // The FIRST page in the span decides what the switch reads, matching what
    // spanSetDraw() will do to the whole range if it is tapped.
    const on = frameDraw(frames[sp ? sp.from : idx]);
    pbDraw.disabled = playing;
    pbDraw.setAttribute('aria-checked', on ? 'true' : 'false');
    pbDraw.classList.toggle('on', on);
    const say = (on ? 'Stop drawing ' : 'Draw ') + these + (on ? '' : ' on');
    pbDraw.title = say; pbDraw.setAttribute('aria-label', say);
  }
  // Loop: names what a tap will do to this stretch -- start it, or step it.
  if(pbLoop){
    const r = sp ? { from: sp.from, to: sp.to } : { from: idx, to: idx };
    const l = _validLoop(), here = !!(l && l.from === r.from && l.to === r.to);
    pbLoop.disabled = playing;
    pbLoop.classList.toggle('on', here);
    // A selection that is not the loop says which pages a tap will loop: tapping
    // the loop's chip steps the LOOP, and with "Loop" alone here the two looked
    // like one control acting on one stretch.
    pbLoop.querySelector('.pb-tx').textContent = here ? loopLabel(l).replace('Loop ', '')
      : sp ? 'Loop ' + (sp.from + 1) + '\u2013' + (sp.to + 1) : 'Loop';
    const say = here ? loopLabel(l) + ' \u2014 tap to change' : 'Loop ' + these;
    pbLoop.title = say; pbLoop.setAttribute('aria-label', say);
  }
  if(pbUnder){
    const u = _validUnder(), on = !!(u && u.page === idx);
    pbUnder.disabled = playing || (!on && idx >= n - 1);
    pbUnder.setAttribute('aria-checked', on ? 'true' : 'false');
    pbUnder.classList.toggle('on', on);
    const say = on ? 'Stop keeping page ' + (idx + 1) + ' under the pages after it'
                   : 'Keep page ' + (idx + 1) + ' under the pages after it';
    pbUnder.title = say; pbUnder.setAttribute('aria-label', say);
  }
  // pbHold's sync block lived here until v226. It was inert the moment the
  // button left the template — every line behind an `if(pbHold)` that could
  // never be true — and dead code that cannot run is worse than dead code that
  // can: it reads as a live feature to anyone scanning the function. The hold
  // is the tile's badge now, rebuilt by buildStrip from the frame each time.
}
if(pbLeft) pbLeft.addEventListener('click',()=>{ if(pbLeft.disabled) return;
  if(moveMode){ chip('Finish or cancel the move first'); return; } spanMove(-1); });
if(pbRight) pbRight.addEventListener('click',()=>{ if(!pbRight.disabled) spanMove(1); });
if(pbCopy) pbCopy.addEventListener('click',()=>{ if(pbCopy.disabled) return; spanCopy(); });
if(pbDraw) pbDraw.addEventListener('click',()=>{ if(pbDraw.disabled) return;
  spanSetDraw(pbDraw.getAttribute('aria-checked') !== 'true'); });
// pbHold retired in v226: the hold badge on the tile is the control now, and it
// was already drawn there showing the value the button was cycling.
if(pbLoop) pbLoop.addEventListener('click',()=>{ if(!pbLoop.disabled) loopCycle(); });
if(pbUnder) pbUnder.addEventListener('click',()=>{ if(!pbUnder.disabled) underToggle(idx); });
if(pbDel) pbDel.addEventListener('click',()=>{ if(pbDel.disabled) return;
  if(moveMode){ chip('Finish or cancel the move first'); return; } spanDelete(); });

function buildStrip(){
  // A focused loop handle keeps the focus through the rebuild (its arrow keys
  // rebuild the strip on every press).
  const _lhWas = document.activeElement && document.activeElement.classList
    && document.activeElement.classList.contains('loophandle')
    ? (document.activeElement.classList.contains('from') ? 'from' : 'to') : null;
  armedDel = -1;
  _followPages();
  strip.innerHTML='';
  const toPaint = [];
  frames.forEach((f,i)=>{
    const el=document.createElement('div'); el.className='frame'+(i===idx?' on':'');
    // A span is drawn as ONE stretch of film, not as N ticked items: the run
    // shares a single outline, rounded only at its two outer ends, and the
    // number on the leading tile becomes the range. Reading "4–7" once beats
    // reading four highlighted tiles and counting them.
    const _sp = pageSpan();
    if(_sp && SkriblPageSpan.contains(_sp, i)){
      el.classList.add('inspan');
      if(i === _sp.from) el.classList.add('span-first');
      if(i === _sp.to) el.classList.add('span-last');
    }
    const _numTxt = (_sp && i === _sp.from) ? SkriblPageSpan.label(_sp) : String(i+1);
    /* THE LOOP'S BRACKET, THE PAGE UNDERNEATH, AND THE PAGES THAT NEVER PLAY.
       The bracket is drawn over the stretch like the span's outline, and its
       first tile carries the loop as a chip that is also the control. The
       page underneath gets the blue edge and its name. Pages after a Forever
       loop dim, and say why: a page you cannot hear about is one you edit and
       then cannot find in the post. Each mark names itself, as drawmark does. */
    const _lp = _validLoop(), _un = _validUnder();
    if(_lp && i >= _lp.from && i <= _lp.to){
      el.classList.add('inloop');
      if(i === _lp.from) el.classList.add('loop-first');
      if(i === _lp.to) el.classList.add('loop-last');
    }
    if(_un && i === _un.page) el.classList.add('underpage');
    if(_neverPlays(i)) el.classList.add('noplay');
    // The bracket is an element, not a pseudo-element: .inspan already owns
    // both of the tile's, and a tile can be in the span and the loop at once.
    const _tags = ((_lp && i === _lp.from)
        ? '<button class="loopchip" title="' + loopLabel(_lp) + ' \u2014 tap to change" '
          + 'aria-label="' + loopLabel(_lp) + ' on ' + _pagesSay(_lp) + ', tap to change">'
          + loopChipText(_lp) + '</button>' : '')
      + ((_un && i === _un.page)
        ? '<span class="underlabel" role="img" aria-label="Page ' + (i + 1) + ' stays under '
          + _pagesSay(_un) + '">Under</span>' : '');
    const _marks = (el.classList.contains('inloop') ? '<span class="loopband" aria-hidden="true"></span>' : '')
      + (_tags ? '<span class="tilemarks">' + _tags + '</span>' : '')
      + (_neverPlays(i)
        ? '<span class="noplaymark" role="img" aria-label="Page ' + (i + 1)
          + ' never plays: the loop before it is Forever"></span>'
          // ...and SAYS it to the eye. Dimming the thumbnail alone was invisible
          // on thin strokes, and under a selection's frame it was nothing at all.
          + '<span class="noplaytag" aria-hidden="true">Won\u2019t play</span>' : '');
    // THE BADGE IS THE CONTROL (stage 2). It used to render only when the
    // hold was above 1, which made it a readout: there was no way to START a
    // hold from the strip, so a page-bar button existed to do it. Now it is
    // always a button — and CSS keeps a ×1 badge hidden unless the tile is the
    // active one, hovered or focused, which is exactly the rule the delete ✕
    // already follows. A page with no hold still shows nothing.
    const _h = artistHold(f);
    // THE NUMBER AND ITS HOLD SHARE ONE ROW (the strip at 12px): the badge
    // sat at a fixed left:30px, so a number from 10 up ran under it.
    el.innerHTML='<div class="tiletop"><div class="num">'+_numTxt+'</div>'
      +'<button class="holdbadge'+(_h>1?'':' idle')+'" '
        +'title="Hold this page longer — tap to cycle" '
        +'aria-label="Hold page '+(i+1)+', shown '+_h+' time'+(_h===1?'':'s')+'">'
        +HOLD_X+_h+'</button></div>'
      // On a phone the ⋯ below holds Delete, in this corner (flip.css .pageops).
      +(_compactStrip() ? '' : '<button class="del" title="Delete page" aria-label="Delete page '+(i+1)+'">'+DEL_SVG+'</button>')
      // A page that draws itself has to SAY so on the strip. The hold badge is
      // the precedent: a per-page property nobody can see is one people set by
      // accident and then cannot find. Not a button — the switch lives in the
      // page bar and the ⋯ menu, and a third route would be the clutter the
      // compact split exists to avoid.
      //
      // IT CARRIES ITS OWN NAME rather than aria-hidden. The tile is a bare
      // <div class="frame"> with no accessible name of its own — everything a
      // screen reader gets here comes from a CHILD that names itself, which is
      // what the hold badge does ("Hold page 3, currently 2 frames"). A
      // decorative mark would have made this state visible to sighted users
      // only, which is the defect verify_a11y was written after finding five of.
      + (frameDraw(f) ? '<span class="drawmark" role="img" '
          + 'aria-label="Page '+(i+1)+' draws itself">'
          + '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
          + 'stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">'
          + '<path d="M4 20l4-1 9.5-9.5a2 2 0 0 0-3-3L5 16l-1 4z"/></svg></span>' : '')
      + _marks
      + (_compactStrip() ? '<button class="pageops" aria-haspopup="menu" '
          + 'aria-expanded="false" title="Page actions" '
          + 'aria-label="Actions for page ' + (i+1) + '">'
          + '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">'
          + '<circle cx="5" cy="12" r="1.7"/><circle cx="12" cy="12" r="1.7"/>'
          + '<circle cx="19" cy="12" r="1.7"/></svg></button>' : '')
      +'<canvas></canvas>';   // per-page controls: #pagebar on regular, the ⋯ on compact
    el.addEventListener('pointerdown',ev=>{
      if(playing) return;
      // Speak here, not only in the click handler: a real drag sets
      // _pdragSuppressClick, so the click that would have explained the
      // refusal never fires. Dragging a thumbnail during a move was the
      // one page operation that failed in complete silence.
      if(moveMode){ chip('Finish or cancel the move first'); return; }
      if(frames.length<2) return;
      if(ev.target.closest('.del') || ev.target.closest('.holdbadge')
         || ev.target.closest('.pageops')) return;
      // Shift is the desktop gesture: "…through here", from wherever you are.
      if(ev.shiftKey){ ev.preventDefault(); extendSpanTo(i); return; }
      /* HOLD UNTIL IT BUMPS, THEN DRAG. A THRESHOLD CANNOT SEPARATE REORDER
         FROM SCROLL, because any scroll long enough passes any threshold. The
         rule that reads well in a vacuum -- "move within 450ms and it is a
         reorder, stay put and it becomes a sweep" -- is exactly how you scroll
         a strip that scrolls horizontally, so a flick reorders a page and a tap
         that drifts six pixels suppresses its own click.

         A HOLD separates them by construction: you cannot hold still for 400 ms
         while flicking. So the hold arms the reorder, the tile lifts and the
         device buzzes to say so, and any movement BEFORE that disarms it
         completely -- that gesture was a scroll or a tap, and neither should
         ever move a page. It is also the idiom every phone already teaches. */
      clearTimeout(_pdragArmTimer);
      _pdragArmTimer = setTimeout(()=>{
        if(!_pdrag || _pdrag.armed) return;
        // DRAWING BACK the pages stay in her order: the hold says so and lifts nothing.
        if(dbHeld('pages', _pdrag.el)){ _pdrag = null; return; }
        _pdrag.armed = true;
        _pdrag.el.classList.add('dragging');
        if(navigator.vibrate) try{ navigator.vibrate(8); }catch(_){}
      }, 400);
      // scrollLeft AT THE MOMENT THE FINGER LANDED, which is what tells a
      // reorder from a scroll further down. Captured here because by the time
      // the first pointermove arrives the strip may already have moved.
      _pdrag={ i:i, el:el, startX:ev.clientX, lastX:ev.clientX, moved:false,
               armed:false, scroll0: strip.scrollLeft, centers:stripTileCenters() };
    });
    el.addEventListener('click',ev=>{
      // moveOrigin is keyed by ARRAY INDEX, so selecting, adding, deleting or
      // reordering a page during a live move makes index i stop identifying
      // the page whose points were captured. commitMove() then recomputes its
      // targets from the CURRENT idx, so the undo record could name a
      // different page set from the one previewed — and a reorder could apply
      // one page's captured coordinates to another page's strokes, which is
      // state corruption rather than a visual glitch. A transform session
      // operates on a stable set of pages; the strip stays visible because it
      // is what makes a move judgeable, but it stops being operable.
      if(playing) return;
      if(moveMode){ chip('Finish or cancel the move first'); return; }
      if(_pdragSuppressClick) return;
      if(ev.target.closest('.holdbadge')){
        ev.stopPropagation();
        holdCycle(i);
        return;
      }
      if(ev.target.closest('.loopchip')){
        ev.stopPropagation();
        // WITH PAGES SELECTED, THE CHIP LOOPS THE SELECTION, as the page bar's
        // button does. It stepped the loop it sits on, whatever was selected,
        // and the owner, selecting 2-22 and tapping it, made page 2 loop alone
        // three times over -- the chip is the loop control people reach for.
        const l = _validLoop(), sp = pageSpan();
        if(l) loopCycle(sp && (sp.from !== l.from || sp.to !== l.to) ? { from: sp.from, to: sp.to } : { from: l.from, to: l.to });
        return;
      }
      const ops = ev.target.closest('.pageops');
      if(ops){
        ev.stopPropagation();
        // Where a span from here starts: the page you are on, or, when this ⋯
        // is that page's own (on a phone it is the only one shown), the page
        // you were on before it. Taken before go() moves you.
        const from = (i !== idx) ? idx : _lastPage;
        if(i !== idx) go(i);              // act on the page you opened it from
        openPageOps(ops, i, from);
        return;
      }
      const del = ev.target.closest('.del');
      if(del){
        // Drawing back, before it arms "Tap again to delete": the pages are hers.
        if(dbHeld('pages', del)) return;
        if(f.strokes.length && armedDel !== i){
          disarmAll();
          armedDel = i; del.classList.add('armed'); del.title='Tap again to delete';
          // Said as well as shown, as every other arm here is (SK-AUD-018): a
          // screen reader heard nothing and the name stayed "Delete page".
          del.setAttribute('aria-label', 'Tap again to delete page ' + (i + 1));
          announceConfirm('Tap again to delete page ' + (i + 1));
          return;
        }
        delFrame(i); return;
      }
      disarmAll();
      /* SELECT PAGES: while the mode is on, a tap says "…through here" instead
         of "just this one". It replaces the hold-and-sweep the strip used to
         carry, and the difference that matters is not the gesture — it is that
         a mode you turned on in a menu is one you know you are in, where a
         gesture you triggered by accident is one you are merely surprised by. */
      // A plain tap means "this page", so it retires the range rather than
      // quietly keeping one the user has visually moved past — the same rule
      // the stroke selection follows for a stray tap outside its box.
      if(!ev.shiftKey) clearSpan(true);
      go(i);
    });
    // Its picture once every tile is in place (paintTiles, beside drawThumb).
    strip.appendChild(el); toPaint.push([el.querySelector('canvas'), f, i]);
    // THE PASTE GHOST (stage 2). A button in the add column said WHAT;
    // it could not say WHERE, and "after the current page" is a rule the user
    // had to know rather than see. A dashed tile standing in the gap the pages
    // will occupy says both at once, and it disappears with the clipboard.
    if(pageClip && pageClip.length && i === idx && !playing && !moveMode){
      const n = pageClip.length;
      const g = document.createElement('button');
      g.type = 'button';
      g.className = 'frame ghost-paste';
      g.title = 'Paste ' + (n>1 ? n + ' copied pages' : 'the copied page') + ' here';
      g.setAttribute('aria-label', g.title);
      g.innerHTML = '<span class="ghost-plus" aria-hidden="true">' + (window.SkriblMarks ? SkriblMarks.html('plus', '+') : '+') + '</span>'
                  + (n>1 ? '<span class="ghost-n">'+n+'</span>' : '');
      g.addEventListener('click', ev => { ev.stopPropagation(); spanPaste(); });
      strip.appendChild(g);
    }
  });
  paintTiles(toPaint);
  _stripOf = frames.slice();   // the pages this strip was made for, in order (turnStrip)
  /* THE ADD ROW IS MADE ONCE AND KEPT (FUTURE 6z item 9). A row made again on
     every build could not glide: its Tween and Smear, waiting while there is
     one page, would just appear with the second. */
  const stripWrap = strip.parentNode;
  let col = stripWrap.querySelector(':scope > .addcol');
  // The template has it (the calm open, part 2: in the page from the first frame); wired once, here.
  if(!col || !col.dataset.wired){
  if(!col){
  col=document.createElement('div'); col.className='addcol';
  // The template has the row (since the calm open); this makes it only for a
  // page without it. lib/tooltip.js adopts late markup via a MutationObserver,
  // so a title written here is picked up like any other.
  // SVG plus, not the U+FF0B fullwidth '＋' text glyph — that character
  // renders at different weights across fonts/platforms and did not match the
  // SVG icons in the page bar beside it.
  col.innerHTML='<button class="addbtn" id="addcopy" title="Add a page that copies this one, so you can nudge and redraw"><svg class="addbtn-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg><span class="lbl">Duplicate</span></button>'
    +'<button class="addbtn mini" id="addblank" title="Add an empty page"><svg class="addbtn-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg><span class="lbl">Blank</span></button>'
    +'<button class="addbtn mini" id="addinbetween" title="Add one drawing halfway between this page and the next"><svg class="addbtn-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 6v12"/><path d="M19 6v12"/><path d="M12 8.5v7"/></svg>Tween</button>'
    +'<button class="addbtn mini" id="addtween" title="Show the movement between two drawings, the way a long exposure catches a moving puppet"><svg class="addbtn-ic" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M18 6v12"/><path d="M14 7.5v9" opacity=".5"/><path d="M10.5 9v6" opacity=".3"/><path d="M7.5 10v4" opacity=".18"/><path d="M5 11v2" opacity=".1"/></svg>Smear</button>'
    ;   // Paste is no longer here — see the ghost tile in buildStrip (v226).
  // The add controls live OUTSIDE the scrolling strip, as a row above the
  // thumbnails. Inside it they were its last child, so on a long flip they
  // scrolled away from the very page they act on; pinning them to the right
  // edge fixed the reach but still spent strip width on them at every size.
  // Out here they cannot scroll away at any width, need no scrim over the
  // thumbnails sliding under them, and give the strip its full width back.
  // buildStrip() empties `strip`, and the row sits outside it, made once.
  stripWrap.insertBefore(col, strip);
  }
  col.dataset.wired = '1';
  col.querySelector('#addcopy').addEventListener('click',()=>{ if(playing) return; if(moveMode){ chip('Finish or cancel the move first'); return; } addFrame(true); });
  col.querySelector('#addblank').addEventListener('click',()=>{ if(playing) return; if(moveMode){ chip('Finish or cancel the move first'); return; } addFrame(false); });
  col.querySelector('#addinbetween').addEventListener('click', addInbetween);
  col.querySelector('#addtween').addEventListener('click', addTween);
  }
  _loopHandles(_lhWas);
  syncPagebar();
  syncFlipDuration();
  if(typeof syncMoveLabel === 'function') syncMoveLabel();
  updateToolState();
}
/* ESCAPE DISMISSES THE TOPMOST THING, and a page range is the least topmost.
 *
 * Every other Escape claim in this file is "some surface is open", and those are
 * mutually exclusive in practice — one sheet at a time. A page range is not: it
 * can be selected while the overflow menu, the export sheet, the tune panel or
 * the help drawer is open, and without this guard one press would both close
 * the sheet AND silently drop a selection the user had not finished with.
 * KeyRegistry.collisions() exists to catch exactly that shape, and verify_keys
 * drives it.
 *
 * Read lazily, at press time: every one of these is declared further down the
 * file than this function, which is fine to REFERENCE from a body that only runs
 * after init but would throw if evaluated now.
 */
function flipOverlayOpen(){
  try{
    if(typeof moveMode !== 'undefined' && moveMode) return true;
    const menu = document.getElementById('moreMenu');
    if(menu && !menu.hidden) return true;
    const exp = document.getElementById('exportOverlay');
    if(exp && !exp.hidden) return true;
    if(typeof tuneIsOpen === 'function' && tuneIsOpen()) return true;
    // Read through the same variable the help drawer's own Escape claim reads,
    // so the two cannot drift. It is a `const` declared far below this line, and
    // `typeof` does NOT protect a const in its temporal dead zone — it throws
    // like any other access. That is what the try/catch around this body is for:
    // called at press time it is long since initialised, and called earlier
    // (which nothing does) it answers "not open" instead of taking the file down.
    if(helpDrawer && !helpDrawer.hidden) return true;
  }catch(_){ /* a surface that does not exist on this page is not open */ }
  return false;
}

/* ---- compact page actions (stage 4) ----------------------------------
 * On the compact surface the persistent page bar is gone and this menu carries
 * what it carried. The design note is explicit that this step waits on ONE
 * thing: every operation must stay reachable and announced, because a filmstrip
 * you can only operate by dragging is a filmstrip some people cannot operate.
 *
 * So it is a real <button> with aria-haspopup on a tile that is in the tab
 * order, opening a real role="menu" of real buttons. Focus moves in on open and
 * returns to the trigger on close. Nothing here is hover-only and nothing is a
 * gesture — the gestures exist alongside it for people who find them, which is
 * the whole shape of the compact/regular split.
 *
 * It is only rendered on compact. On regular the page bar is still there and a
 * second route to the same five operations would be clutter, not redundancy.
 */
function _compactStrip(){
  return !!(window.SkriblSize && SkriblSize.isCompact());
}
let _opsMenu = null, _opsTrigger = null;
function closePageOps(refocus){
  if(!_opsMenu) return;
  _opsMenu.remove(); _opsMenu = null;
  if(_opsTrigger){
    _opsTrigger.setAttribute('aria-expanded', 'false');
    if(refocus) try{ _opsTrigger.focus(); }catch(_){}
  }
  _opsTrigger = null;
}
// One line icon per row, in the same stroke as the dock's. Delete is the
// ribbed bin every other delete in the product draws (verify_icons ONE BIN).
const _OPS_ICON = {
  'Move left': '<path d="M19 12H5"/><path d="m12 19-7-7 7-7"/>',
  'Move right': '<path d="M5 12h14"/><path d="m12 5 7 7-7 7"/>',
  'Copy': '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/>',
  'Select through here': '<path d="M4 7h3v10H4"/><path d="M20 7h-3v10h3"/><path d="M10 12h4"/>',
  'Draw on': '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4Z"/>',
  'Delete': '<path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 14H6L5 6"/><path d="M10 11v6M14 11v6"/>'
};
_OPS_ICON['Stop drawing'] = _OPS_ICON['Draw on'];
_OPS_ICON['Loop'] = '<path d="M17 1.5l4 4-4 4"/><path d="M3 11V9.5a4 4 0 0 1 4-4h14"/><path d="M7 22.5l-4-4 4-4"/><path d="M21 13v1.5a4 4 0 0 1-4 4H3"/>';
['Loop \u00d72', 'Loop \u00d73', 'Loop \u00d74', 'Loop 2 s', 'Loop 4 s', 'Loop 6 s', 'Loop forever', 'Loop off']
  .forEach(k => { _OPS_ICON[k] = _OPS_ICON['Loop']; });
_OPS_ICON['Keep under'] = '<path d="M12 3l9 5-9 5-9-5 9-5z"/><path d="M3 16l9 5 9-5"/>';
_OPS_ICON['Stop keeping under'] = _OPS_ICON['Keep under'];
// Remove loop: the loop's arrows, struck through. It was the one row without one.
_OPS_ICON['Remove loop'] = _OPS_ICON['Loop'] + '<path d="M4 4l16 16"/>';
function openPageOps(trigger, i, from){
  closePageOps(false);
  // THE TRIGGER YOU TAPPED MAY BE GONE. Opening the menu on a page you are not
  // on selects that page first, which REBUILDS the strip -- so the button in
  // hand is detached, its rect is all zeros, and the menu was placed at the
  // clamp: the top-left corner, over the header, nowhere near its page (the
  // owner, from an iPhone: "This menu ... looks weird?"). Ask the strip for
  // the page's live ⋯ instead.
  if(!trigger.isConnected){
    const live = _tiles()[i] && _tiles()[i].querySelector('.pageops');   // a tile, not a child (_tiles says why)
    if(live) trigger = live;
  }
  const sp = pageSpan();
  const many = sp && SkriblPageSpan.contains(sp, i);
  const what = many ? 'these ' + SkriblPageSpan.count(sp) + ' pages' : 'this page';
  const n = frames.length;
  const items = [
    ['Move left',  'Move ' + what + ' left',  () => spanMove(-1),
     sp ? sp.from === 0 : i === 0],
    ['Move right', 'Move ' + what + ' right', () => spanMove(1),
     sp ? sp.to === n - 1 : i === n - 1],
    ['Copy',       'Copy ' + what,            () => spanCopy(),  false],
    /* WHERE SELECTING A RANGE LIVES NOW. It was a 450 ms hold on a tile and
       then a sweep; that hold arms a reorder since v295, because the sweep
       shared the strip's own scroll direction and a flick moved a page instead.
       Here it needs no mode and no gesture: this popover already speaks in
       spans -- Move and Copy above it say "these N pages" -- so "through here"
       reads as the sentence the rest of the menu is already writing. Disabled
       on the page it would start from, where it would select nothing.
       ALWAYS DISABLED ON A PHONE, until after v326 (the Flip review): the ⋯
       shows only on the current page there, and the test was "this is the
       current page". It starts from the page you were on before now. */
    ['Select through here', 'Select every page from the one you were on through this one',
     () => { setSpanAnchor(from); extendSpanTo(i); },
     from == null || from === i || from >= frames.length],
    // The ⋯ menu's half of the Draw switch. The page bar carries the other
    // half and only one of the two is ever rendered, so both must exist or the
    // control disappears at one size class — the split this whole menu exists
    // to serve. The label states the RESULT, as the other items do ("Copy",
    // not "Copy?"), and flips with the state rather than reading as a mode.
    [_drawOnHere(sp, i) ? 'Stop drawing' : 'Draw on',
     (_drawOnHere(sp, i) ? 'Stop drawing ' : 'Draw ') + what + (_drawOnHere(sp, i) ? '' : ' on'),
     () => spanSetDraw(!_drawOnHere(sp, i)), false],
    // Loop and Keep under: the ⋯ menu's halves of the page bar's two buttons.
    // Loop speaks of the stretch the menu already speaks of; on the loop
    // itself it names the step a tap makes, so the menu says what will happen.
    (() => {
      const r = many ? { from: sp.from, to: sp.to } : { from: i, to: i };
      const l = _validLoop(), here = !!(l && l.from === r.from && l.to === r.to);
      const k = here ? _loopStep(l) : -1;
      const nx = here ? (k >= 0 && k < LOOP_STEPS.length - 1 ? loopLabel(LOOP_STEPS[k + 1]) : 'Loop off') : 'Loop';
      return [here ? nx : 'Loop', here ? 'Change ' + loopLabel(l) + ' to ' + nx : 'Loop ' + what,
              () => loopCycle(r), false];
    })(),
    // The way out, named: stepping past Forever was the only one.
    ...((_validLoop() && i >= _validLoop().from && i <= _validLoop().to)
      ? [['Remove loop', 'Remove the loop on ' + _pagesSay(_validLoop()), () => loopRemove(), false]] : []),
    (() => {
      const u = _validUnder(), on = !!(u && u.page === i);
      return [on ? 'Stop keeping under' : 'Keep under',
              (on ? 'Stop keeping page ' : 'Keep page ') + (i + 1) + ' under the pages after it',
              () => underToggle(i), !on && i >= n - 1];
    })(),
    ['Delete',     'Delete ' + what,          () => spanDelete(),
     n <= 1 || (sp && SkriblPageSpan.count(sp) >= n)],
  ];
  const m = document.createElement('div');
  m.className = 'pageops-menu';
  m.setAttribute('role', 'menu');
  m.setAttribute('aria-label', 'Actions for ' + what);
  items.forEach(([label, title, run, disabled], k) => {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'pageops-item' + (label === 'Delete' ? ' danger' : '');
    // DRAWING BACK: a row that adds, moves or deletes pages, or changes how
    // they play, is dimmed with the page bar's (flip.css); its function says
    // why (dbHeld).
    const dbKind = ({ 'Move left': 'pages', 'Move right': 'pages', 'Copy': 'pages', 'Delete': 'pages' })[label]
      || (label === 'Select through here' ? null : 'timing');
    if(dbKind) b.dataset.db = dbKind;
    b.setAttribute('role', 'menuitem');
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + (_OPS_ICON[label] || '') + '</svg>';
    b.appendChild(document.createTextNode(label));
    // The visible label stays short ("Move left"); the SCOPE goes in the
    // accessible name, so a screen reader hears "Move these 3 pages left" while
    // the menu stays scannable. title as well, for the pointer tooltip — note
    // lib/tooltip.js adopts [title] into data-tip and REMOVES the attribute, so
    // aria-label is also the only one of the two that survives to be read back.
    b.title = title;
    b.setAttribute('aria-label', title);
    b.disabled = !!disabled;
    b.addEventListener('click', () => { closePageOps(false); run(); });
    m.appendChild(b);
  });
  document.body.appendChild(m);
  // Anchored to the trigger and clamped to the window, so a menu opened on the
  // last tile of a scrolled strip does not hang off the edge. It sits ABOVE
  // its page and points down at the ⋯ (the owner's pick of two mocks); with
  // no room above, below, pointing up. Placed again on the next frame,
  // because the selection that may have rebuilt the strip can also scroll it.
  const place = () => {
    const r = trigger.getBoundingClientRect(), mr = m.getBoundingClientRect();
    const left = Math.max(8, Math.min(r.left - 14, window.innerWidth - mr.width - 8));
    const above = r.top - mr.height - 12 >= 8;
    m.classList.toggle('below', !above);
    m.style.left = left + 'px';
    m.style.top = (above ? r.top - mr.height - 12 : r.bottom + 12) + 'px';
    m.style.setProperty('--caret', Math.max(14, Math.min(mr.width - 26, r.left + r.width / 2 - left - 6)) + 'px');
  };
  place();
  requestAnimationFrame(place);
  trigger.setAttribute('aria-expanded', 'true');
  _opsMenu = m; _opsTrigger = trigger;
  const first = m.querySelector('.pageops-item:not(:disabled)');
  if(first) try{ first.focus(); }catch(_){}
  // Arrow keys walk the menu, Escape returns you where you were. A menu you can
  // open with the keyboard and not leave with it is worse than no menu.
  m.addEventListener('keydown', e => {
    const btns = [...m.querySelectorAll('.pageops-item:not(:disabled)')];
    const at = btns.indexOf(document.activeElement);
    if(e.key === 'Escape'){ e.preventDefault(); closePageOps(true); return; }
    if(e.key === 'ArrowDown' || e.key === 'ArrowUp'){
      e.preventDefault();
      const nx = e.key === 'ArrowDown' ? at + 1 : at - 1;
      const t = btns[(nx + btns.length) % btns.length];
      if(t) t.focus();
    }
  });
}
document.addEventListener('pointerdown', e => {
  if(_opsMenu && !e.target.closest('.pageops-menu') && !e.target.closest('.pageops')){
    closePageOps(false);
  }
});
// The strip is rebuilt when the class flips, because the ⋯ exists on one side of
// the boundary and not the other. Without this a window resized past 640 keeps
// whichever surface it happened to load with.
document.addEventListener('skribl:size', () => { closePageOps(false); buildStrip(); });

/* Keyboard. This is where a range earns its keep on desktop: shift-arrow to
   grow one, Escape to drop it, and the copy/paste pair everyone already has in
   their fingers. None of it adds a pixel of interface, which is the only reason
   a feature this size fits the direction at all.

   Registered with KeyRegistry so the shortcut sheet lists them; the handler is
   bound separately, as every other shortcut here is. */
if(window.KeyRegistry){
  KeyRegistry.register({surface:'flip', label:'select a run of pages',
    keys:['Shift+ArrowLeft','Shift+ArrowRight'], scope:()=>frames.length>1});
  KeyRegistry.register({surface:'flip', label:'drop the page range',
    keys:['Escape'], scope:()=>pageSpan()!==null && !flipOverlayOpen()});
  KeyRegistry.register({surface:'flip', label:'copy the page or range',
    keys:['Mod+c'], scope:()=>!playing});
  KeyRegistry.register({surface:'flip', label:'paste copied pages',
    keys:['Mod+v'], scope:()=>!!(pageClip && pageClip.length)});
}
document.addEventListener('keydown', e=>{
  if(playing || moveMode || bloobOn()) return;
  // Never steal a key from a text field — the share sheet's title and caption
  // inputs live on this page, and Cmd+C in one of them must copy the TEXT.
  // typingTarget() is the existing answer to this question in this file; a
  // second copy of the same predicate is how the two drift apart.
  if(typeof typingTarget === 'function' && typingTarget(e.target)) return;
  if(e.key === 'Escape' && pageSpan() && !flipOverlayOpen()){
    e.preventDefault(); clearSpan(); render(); return;
  }
  if(e.shiftKey && (e.key === 'ArrowLeft' || e.key === 'ArrowRight')){
    if(frames.length < 2) return;
    e.preventDefault();
    extendSpanTo(idx + (e.key === 'ArrowLeft' ? -1 : 1));
    return;
  }
  const mod = e.metaKey || e.ctrlKey;
  if(mod && !e.shiftKey && !e.altKey && (e.key === 'c' || e.key === 'C')){
    e.preventDefault(); spanCopy(); return;
  }
  if(mod && !e.shiftKey && !e.altKey && (e.key === 'v' || e.key === 'V')){
    // Pages first, as before; with none copied, a cut or copied selection
    // pastes onto this page (the Select tool's Paste, by keyboard).
    if(pageClip && pageClip.length){ e.preventDefault(); spanPaste(); return; }
    if(selClipboard && selClipboard.length && !playing){ e.preventDefault(); selPaste(); return; }
    return;
  }
});

/* A PAGE'S THUMBNAIL IS REPAINTED ONLY WHEN THE PAGE CHANGES.

   buildStrip() repaints every tile, and it is called on every insert, delete,
   reorder, span change and hold tap -- so adding one page repainted all of them.
   Measured on a 31-page document: 555ms in buildStrip, of which 510ms was
   thumbnails and 2.1ms was the DOM. That is the whole of "each smear takes
   longer than the last": the cost is proportional to everything already there.

   The cache is keyed on the frame OBJECT and validated by a cheap CONTENT
   signature, not by a dirty flag. A flag would have to be set at every place
   that edits a page -- draw, erase, undo, liquify, smudge, fill, the transforms,
   applyPayload -- and the one that gets missed shows the artist a thumbnail of
   a drawing they no longer have. The signature costs one arithmetic pass over
   the points and cannot be forgotten. */
const _thumbCache = new WeakMap();
// A change anywhere in the page changes this. Cheap enough to run on every
// tile of every rebuild: arithmetic only, no canvas, no allocation.
function _thumbSig(f){
  const pts = f.strokes; let acc = pts.length * 31 + (f.strokeGroups||[]).length, col = 0;
  for(let i = 0; i < pts.length; i++){
    const p = pts[i];
    acc = (acc + p.x * 7.31 + p.y * 3.17 + (p.size || 0)) % 2147483647;
    // ...and its colour, since a line can take a new one where it lies
    // (Recolor, the Select bar's Color): the thumbnail followed only shape.
    col = (col * 33 + _colourHash(p.color)) % 2147483647;
  }
  // The backdrop is not in the strokes, and neither is the eraser flag pattern.
  // Nor her page under it, drawing back (dbTile): a tile painted before her
  // pages came is painted again once they have.
  return acc + '|' + col + '|' + pts.length + '|' + _backdropSig() + (_db ? '|db' + _db.gen : '');
}
/* EVERYTHING THE TILE IS PAINTED OVER: what drawBackdrop reads, and the canvas
   size the page is framed in. This was the ground colour and whether there was
   a photo at all, so a second photo, the photo's strength, blur or framing,
   or a new canvas size left every tile showing the old one until its page was
   drawn on again. The photo is known by the Image it was loaded into (a new
   photo is a new Image, loadBgImageObj), never by its data URL, which can be
   megabytes. `var` and made on first use, as _colourHashes below. */
var _imgIds = null, _imgIdNext = 0;
function _backdropSig(){
  const im = (photoEnabled && bgImageObj && bgImageObj.complete && bgImageObj.naturalWidth) ? bgImageObj : null;
  let photo = '';
  if(im){
    if(!_imgIds) _imgIds = new WeakMap();
    let id = _imgIds.get(im);
    if(!id){ id = ++_imgIdNext; _imgIds.set(im, id); }
    photo = '|' + id + '|' + photoFit + '|' + photoZoom + '|' + photoOffX + '|' + photoOffY
      + '|' + photoOpacity + '|' + photoBlur;
  }
  // ...and its paper (the papers, A): a tile painted on Plain is not one on Cold press.
  return (bgColor || '') + '|' + (bgGrain || '') + '|' + CW + 'x' + CH + photo;
}
// A colour's number for the signature, worked out once per colour a page uses.
// `var` and made on first use: a thumbnail can be drawn before this line runs.
var _colourHashes = null;
function _colourHash(c){
  if(!_colourHashes) _colourHashes = new Map();
  let h = _colourHashes.get(c);
  if(h === undefined){
    const t = String(c); h = 7;
    for(let i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) % 2147483647;
    _colourHashes.set(c, h);
  }
  return h;
}
/* Bounded, for the reason lib/framebitmap.js is: bitmaps are how canvases die on
   phones. 88x62 at dpr 2 is ~87KB a page, so a 200-page document would hold
   ~17MB. Past the budget a tile simply paints direct -- slower, never wrong. */
const THUMB_CACHE_BYTES = 8 * 1024 * 1024;
let _thumbBytes = 0;
/* A BUSY PAGE'S LAST FEW PICTURES. When a busy page changes, the picture it
   had is kept in _thumbBack (three, the oldest going first) rather than
   dropped, so an Undo or a Redo that brings the page back to it shows it
   again instead of painting it: on a page of 20,000 points the thumbnail was
   half of an Undo's time. The same signature decides, so a kept picture is
   only ever shown for the page it was painted from. */
// keptOnly: lay the picture only if it is kept; else leave the tile sized and
// empty and say so (false), for paintTiles to paint it in its turn.
/* A TILE FROM THE LAYER THE PAD JUST PAINTED (FUTURE 6z, after v330). A tile
   is painted through the frame layer itself while the canvas has not grown
   (frameLayerFor gives a tile fctx when RS is DPR): the page's ink painted at
   full size, then laid on the tile. So right after the pad has painted a page
   (an Undo, a Redo, a stroke's end), that layer already holds the very ink
   the tile was about to paint again: a second full paint, half of an Undo on
   a busy page (6,000 points: 0.33 to 0.50 s a press with the CPU 4x slower on
   a phone). When the layer is tagged with this page's ink at rest, the tile is
   laid from it, as paintFrame would lay it after painting the same ink. */
function _frameHolds(f, c){
  const T = _fcvTag;
  return !!T && T.f === f && T.w === frameCv.width && T.h === frameCv.height
    && frameLayerFor(c) === fctx && T.sig === _inkSig(f);
}
function drawThumb(cv,f,keptOnly){
  const painted = _drawThumb(cv, f, keptOnly);
  if(painted) wetTile(cv, f);
  return painted;
}
// THE DROP BESIDE PLAY ONLY WHERE IT FITS. Flip's header sheds nothing to
// make room (the Pad's fitBrand), and on a phone narrower than about 390 the
// drop's 37px ran Play into the wordmark (by 25px at 360, 10 at 375). So it
// shows beside Play only where the row keeps 8px clear of the wordmark with
// it in; where not, the page's tile carries it, and Let it dry is lit in the
// drawer all the same (lib/wetsign.js update's room). Since the mode's box
// (Dec 19), wider than the written "flip" by about 13px, that is a phone
// narrower than about 410, the owner's 402 among them (their pick: the box
// as picked, the drop on the tile there). THE PILL GIVES WAY FOR IT (Dec 28;
// sidepill.css), down to its shortest and no further: so what is asked is
// whether it fits beside that, and a 360 phone's drop is on its tile still.
let _wetSaid = '';
function _wetFits(){
  const pill = document.getElementById('sidePill'), word = pill || document.querySelector('.flip-word'), acts = document.getElementById('actions'), d = document.getElementById('wetDrop');
  if(!word || !acts || !d) return true;
  const gap = parseFloat(getComputedStyle(acts).columnGap) || 0, need = 16 + 12 + gap;
  const first = [...acts.children].find(e => e !== d && !e.hidden && e.getBoundingClientRect().width);
  if(!first) return true;
  // its room now, if it shows (measured when it says something new, so open or folded, not between)
  const now = d.hidden ? 0 : d.getBoundingClientRect().width + parseFloat(getComputedStyle(d).marginLeft) + parseFloat(getComputedStyle(d).marginRight) + gap;
  const left = Math.min(first.getBoundingClientRect().left, d.hidden ? Infinity : d.getBoundingClientRect().left);
  const at = word.getBoundingClientRect(), end = pill ? at.left + parseFloat(getComputedStyle(pill).minWidth) : at.right;
  return left + now - end >= need + 8;
}
// (THE MODE'S BOX was put away here where it would not fit beside Play on a
// 360 phone, found by verify_letitdry, Dec 19. It has taken no room on the bar
// since Dec 23.)
// A PAGE STILL WET says so on its tile in the strip (lib/wetsign.js tile), as
// it was left; never on a picture of a page anywhere else (the poster's).
function wetTile(cv,f){
  if(!_flipWater || !window.SkriblWetSign || !cv) return;
  const el = cv.parentElement, i = frames.indexOf(f);
  if(el && i >= 0 && el.classList.contains('frame') && el.parentElement === strip) SkriblWetSign.tile(el, _flipWater.wetOf(f), 'Page ' + (i + 1));
}
function _drawThumb(cv,f,keptOnly){
  cv.width=88*DPR; cv.height=62*DPR; cv.style.background='transparent';
  const c=cv.getContext('2d');
  const sig = _thumbSig(f);
  let hit = _thumbCache.get(f);
  if(hit && hit.sig !== sig && f.strokes.length >= KEEP_MIN_POINTS){
    const b = _thumbBack.findIndex(e => e.f === f && e.sig === sig && e.w === cv.width && e.h === cv.height);
    if(b >= 0){
      const back = _thumbBack.splice(b, 1)[0];
      _thumbBack.push({ f: f, sig: hit.sig, cv: hit.cv, w: hit.w, h: hit.h });
      hit = { sig: back.sig, cv: back.cv, w: back.w, h: back.h };
      _thumbCache.set(f, hit);
    }
  }
  if(hit && hit.sig === sig && hit.w === cv.width && hit.h === cv.height){
    c.setTransform(1,0,0,1,0,0); c.clearRect(0,0,cv.width,cv.height);
    c.drawImage(hit.cv, 0, 0);
    return true;
  }
  c.setTransform(88*DPR/CW,0,0,62*DPR/CH,0,0); c.clearRect(0,0,CW,CH);
  if(keptOnly) return false;
  drawBackdrop(c);
  // DRAWING BACK: her page faint under his, so a page is found by what is on
  // it (answer 5: his alone are mostly empty).
  dbTile(c, f);
  if(_frameHolds(f, c) && !(_flipWater && window.SkriblWatercolor && SkriblWatercolor.has(f.strokes))) layOn(c, frameCv); else paintFrame(c, f.strokes);
  const bytes = cv.width * cv.height * 4;
  if(_thumbBytes + bytes > THUMB_CACHE_BYTES) return true;   // paint direct from here on
  try {
    const off = document.createElement('canvas');
    off.width = cv.width; off.height = cv.height;
    off.getContext('2d').drawImage(cv, 0, 0);
    if(!hit) _thumbBytes += bytes;
    else if(f.strokes.length >= KEEP_MIN_POINTS){
      _thumbBack.push({ f: f, sig: hit.sig, cv: hit.cv, w: hit.w, h: hit.h });
      if(_thumbBack.length > 3) _thumbBack.shift();
    }
    _thumbCache.set(f, { sig: sig, cv: off, w: cv.width, h: cv.height });
  } catch(_){ /* canvas allocation may fail under memory pressure; direct is fine */ }
  return true;
}
/* A LONG FLIP OPENS WITHOUT A FREEZE (FUTURE.md 6y). The strip painted every
   page's picture at once: opening 60 pages of 2,400 points held the page 1.2 s
   on a desk and 1.4 s on a phone at this box's pace, 5.5 and 8.5 s with the
   CPU 4x slower, nearly all of it these pictures. So every tile takes its
   place and its ground at once (the strip its full length, nothing moves), a
   picture the cache keeps is laid then, and the rest are painted at once as
   before unless they come to more than the Pad's PAD_SLICE_FROM points
   (editor_draft.js). Past that, the page you are on is painted at once and
   the others a few a frame, the nearest to it first; a tap on a tile not yet
   painted makes it the page you are on, so it is painted at once too. A newer
   strip, or a tile gone from the page, ends the round. */
const STRIP_SLICE_FROM = 20000, STRIP_SLICE_MS = 10;
let _stripLater = null, _stripSeq = 0;
function paintTiles(list){
  const seq = ++_stripSeq, miss = [];
  let n = 0;
  _stripLater = null;
  for(const t of list) if(!drawThumb(t[0], t[1], true)){ miss.push(t); n += t[1].strokes.length; }
  if(n <= STRIP_SLICE_FROM){ for(const t of miss) drawThumb(t[0], t[1]); return; }
  const here = miss.find(t => t[2] === idx);
  if(here) drawThumb(here[0], here[1]);
  _stripLater = miss.filter(t => t !== here).sort((a, b) => Math.abs(a[2] - idx) - Math.abs(b[2] - idx));
  for(const t of _stripLater) drawBackdrop(t[0].getContext('2d'));   // the ground, scaled by drawThumb
  requestAnimationFrame(() => stripSlice(seq));
}
function stripSlice(seq){
  if(seq !== _stripSeq || !_stripLater) return;
  const t0 = performance.now();
  while(_stripLater.length){
    const t = _stripLater.shift();
    if(t[0].isConnected) drawThumb(t[0], t[1]);
    if(performance.now() - t0 >= STRIP_SLICE_MS) break;
  }
  if(_stripLater.length) requestAnimationFrame(() => stripSlice(seq));
  else _stripLater = null;
}
/* A TILE IS NOT A CHILD INDEX. The paste ghost is appended INSIDE the page loop,
   immediately after the current page, so whenever the clipboard holds pages every
   tile after `idx` sits one child further along than its page. Both of these
   indexed `strip.children` directly and so repainted the WRONG tile for any page
   after the current one -- drawing frames[i] into frames[i-1]'s thumbnail.

   It has been latent because buildStrip() repaints every tile from scratch and
   runs after most things, so a wrong refresh was overwritten before anyone saw
   it. Caching the thumbnails removes that cover: a tile painted with the wrong
   page now STAYS wrong until that page changes. Found while writing the cache's
   own test, which read a neighbouring tile for the same reason. */
const _tiles = () => strip.querySelectorAll('.frame:not(.ghost-paste)');
function refreshAllThumbs(){ paintTiles([..._tiles()].map((el,i)=>[el.querySelector('canvas'), frames[i], i]).filter(t => t[0] && t[1])); }
function refreshThumb(i){ const el=_tiles()[i]; if(el && frames[i]) drawThumb(el.querySelector('canvas'),frames[i]); }
// Reorder by one slot. Keeps `idx` pointing at the SAME page the user was on —
// moving a page must never silently switch which page you're drawing on.
function movePage(i,dir){
  if(dbHeld('pages')) return;   // drawing back, before its hint says it moved
  // Below 560px the pagebar labels are hidden, so Move is two bare arrows in a
  // row that also reads "Page 62 / 64" — they look like page navigation while
  // they actually REORDER the animation. A glyph was tried and reverted: a page
  // rectangle at 11px renders as a zero. Saying it once, at the moment it
  // happens, is what a hint is for — and it names the pages so the effect is
  // legible even if you were not watching the strip.
  if(window.SkriblHints){
    const to = i + dir + 1;
    // The hint has to name the control the user actually pressed. On the
    // compact surface there are no arrows — the move came from the tile's ⋯
    // menu (v227) — and a hint that describes a control the surface does not
    // have is worse than no hint: it sends the reader looking for it.
    const via = _compactStrip() ? 'Move left and right' : 'These arrows';
    window.SkriblHints.show('page-move',
      'Moved this page to position ' + to + '. ' + via + ' reorder pages; '
      + 'tap a page below to change which one you\u2019re on.');
  }
  movePageTo(i, i+dir);
}
// Shared by the move buttons and by drag-to-reorder. Keeps `idx` on the SAME page
// the user was on rather than the same slot — reordering must never silently
// switch which page you're drawing on.
function movePageTo(i,j){
  if(moveMode) return;
  if(dbHeld('pages')) return;              // see the note in buildStrip's click handler
  if(i===j) return;
  if(j<0 || j>=frames.length) return;
  invalidateClearUndo(); redoStack.length=0;
  const was=frames[idx];
  const moved=frames.splice(i,1)[0];
  frames.splice(j,0,moved);
  const found=frames.indexOf(was);
  if(found>=0) idx=found;
  buildStrip(); render(); scheduleSave();
}

/* ---- drag-to-reorder ------------------------------------------------------
   Pointer-based so it works with touch and pen, not just mouse. The strip is
   NOT rebuilt mid-drag: rebuilding would destroy the element under the pointer
   and drop the gesture, so the tile is translated visually and the actual
   reorder happens once on release. A small threshold keeps ordinary taps
   (select page) working. */
let _pdrag=null, _pdragSuppressClick=false;
// Pages only, never the paste ghost (_tiles): with a page copied, a drag
// between pages 3 and 4 landed after 4 (after v326, the Flip review).
function stripTileCenters(){
  return [..._tiles()].map(el=>{
    const r=el.getBoundingClientRect(); return r.left + r.width/2;
  });
}
/* THE STRIP SCROLLS THE WAY A REORDER DRAGS, so for a long time they were the
   same gesture separated by six pixels of travel. Reported from a phone: the
   thumbnails "move super easy, so if you are trying to scroll the strip you
   might move one of the slides out of order" -- and the other half of the same
   report, that tapping one to change pages often did nothing, because a tap
   that drifts six pixels sets _pdragSuppressClick and the click never lands.

   SIX PIXELS IS BELOW EVERY PLATFORM'S TOUCH SLOP. iOS treats about ten as
   still-a-tap and a finger on a moving strip travels further than a finger on a
   button, so the floor goes up -- but a threshold alone cannot fix this, since
   any scroll long enough eventually passes any threshold.

   SO THE STRIP ITSELF DECIDES. If its scrollLeft moved while the finger was
   down, the finger was scrolling, and a reorder never begins however far the
   drag goes. That is a discriminator rather than a guess: it reads what the
   gesture actually DID instead of how far it went. A reorder already in
   progress is left alone -- the tile is lifted and following the finger, and
   snatching it away mid-drag would be worse than either bug. */
// Jitter, not intent. A finger resting on glass wanders a pixel or two, and a
// hold that a tremor cancels is a hold nobody can perform.
const STRIP_JITTER = 8;
document.addEventListener('pointermove', ev=>{
  if(!_pdrag) return;
  const dx=ev.clientX-_pdrag.startX;
  if(!_pdrag.armed){
    // Before the bump, movement means this was never a reorder. The strip's own
    // scrollLeft is the second witness: it says the finger scrolled even when
    // the pointer barely travelled, which is what a flick on a momentum
    // scroller looks like.
    if(Math.abs(dx) > STRIP_JITTER || strip.scrollLeft !== _pdrag.scroll0){
      clearTimeout(_pdragArmTimer);
      _pdrag = null;
    }
    return;
  }
  if(!_pdrag.moved) _pdrag.moved = true;
  ev.preventDefault();
  _pdrag.el.style.transform='translateX('+dx+'px)';
});
document.addEventListener('pointerup', ()=>{
  clearTimeout(_pdragArmTimer);
  if(!_pdrag) return;
  const d=_pdrag; _pdrag=null;
  d.el.style.transform=''; d.el.classList.remove('dragging');
  if(!d.moved) return;
  _pdragSuppressClick=true;              // don't also "select" the tile we dropped
  setTimeout(()=>{ _pdragSuppressClick=false; }, 0);
  // Insertion index = how many tile centres sit left of the pointer. Then step
  // back one if we're inserting after our own old slot, because movePageTo
  // splices the dragged page OUT before it splices it back in.
  const centers=d.centers, x=d.lastX;
  let target=0;
  for(let k=0;k<centers.length;k++){ if(x>centers[k]) target=k+1; }
  // Dropping a tile that is part of a span moves the whole run. Anything else
  // would mean dragging one page out of a selection you just made, which is
  // never the intention — and lib/pagespan owns the index arithmetic that makes
  // a rightward move land where it looks like it should.
  const sp = pageSpan();
  if(sp && SkriblPageSpan.contains(sp, d.i)){
    let before = 0;
    for(let k=0;k<centers.length;k++){ if(x>centers[k]) before=k+1; }
    const keep = idx - sp.from, n = SkriblPageSpan.count(sp);
    const moved = SkriblPageSpan.moveSpan(frames, sp, before);
    if(moved.length === frames.length){
      frames = moved;
      const landed = before <= sp.from ? before : before - n;
      setSpanAnchor(landed); idx = landed + keep;
      buildStrip(); render(); scheduleSave(); scrollStripToActive(true);
    }
    return;
  }
  if(target>d.i) target--;
  target=Math.max(0, Math.min(frames.length-1, target));
  movePageTo(d.i, target);
});
document.addEventListener('pointermove', ev=>{ if(_pdrag) _pdrag.lastX=ev.clientX; });
document.addEventListener('pointercancel', ()=>{
  clearTimeout(_pdragArmTimer);
  if(!_pdrag) return;
  _pdrag.el.style.transform=''; _pdrag.el.classList.remove('dragging'); _pdrag=null;
});
/* The app's ONE size decision. Started here, near the top, because every
   migrated CSS rule keys off the attribute it stamps — an unclassified root
   gets the compact form of all of them, which on a desktop is the 641px cliff
   this is meant to end. */
if(window.SkriblSize) SkriblSize.observe(document.body);

/* ---- page spans ------------------------------------------------------------
 * A run of pages, selected on the strip and operated on by the controls that
 * were already there. DESIGN-DIRECTION is explicit that page management is
 * direct manipulation on the film and NOT a management cluster — "the object
 * itself is manipulable" — so this adds no button. What it adds is that Copy,
 * Delete, ×hold and the two arrows mean "these pages" instead of "this page"
 * whenever more than one is lit.
 *
 * The geometry lives in lib/pagespan.js, headless and tested there. What lives
 * HERE is only the two numbers that say which pages, and the rule that keeps
 * them honest: `idx` is always one end of the span, so moving the current page
 * moves the span with it and there is no way to have a selection that does not
 * include the page you are looking at. That rule is what makes re-scoping the
 * existing controls safe rather than surprising — every one of them already
 * acted on `idx`, and it still does.
 */
function pageSpan(){
  if(spanAnchor == null || !window.SkriblPageSpan) return null;
  const s = SkriblPageSpan.normalise(spanAnchor, idx, frames.length);
  return s && s.from !== s.to ? s : null;         // one page is not a span
}
function spanOrCurrent(){
  const s = pageSpan();
  return s || { from: idx, to: idx };
}
function setSpanAnchor(a){
  spanAnchor = (a == null) ? null : Math.max(0, Math.min(frames.length - 1, a));
}
function clearSpan(quiet){
  if(spanAnchor == null) return false;
  spanAnchor = null;
  if(!quiet){ buildStrip(); }
  return true;
}
/* Extend to `i`, anchoring at the page you are on if nothing is anchored yet.
   Shift-click reads as "…through here", which only means anything relative to
   where you already are. */
function extendSpanTo(i){
  if(playing || moveMode) return;
  if(spanAnchor == null) setSpanAnchor(idx);
  const to = Math.max(0, Math.min(frames.length - 1, i));
  if(to !== idx){ if(typeof selClear === 'function') selClear(true); idx = to; }
  buildStrip(); render(); scrollStripToActive(true);
}
/* DRAW-ON across a span, mirroring spanCopy's scope rule: with a range lit
 * every page in it takes the new state, otherwise just the current one. The
 * new state is decided by the FIRST page in the span rather than per page, so
 * one tap makes a mixed selection uniform instead of inverting it into a
 * different mixture — the same choice the hold badge makes when it cycles. */
/* Which state the Draw control should READ, in either home: the first page in
 * scope decides, so the switch and the menu item cannot disagree about a mixed
 * selection. Kept beside spanSetDraw() because the two must move together. */
function _drawOnHere(sp, i){
  return frameDraw(frames[sp ? sp.from : i]);
}
function spanSetDraw(on){
  if(playing) return;
  if(dbHeld('timing')) return;   // her timing, drawing back (lib/drawback.js)   // the page under a playback is the one flashing by (play() says why)
  const s = spanOrCurrent();
  const from = s.from, to = s.to;
  for(let i=from; i<=to; i++){
    if(on) frames[i].draw = true; else delete frames[i].draw;
  }
  buildStrip(); syncPagebar(); scheduleSave();
  const cnt = to - from + 1;
  chip(on ? (cnt>1 ? cnt + ' pages draw themselves' : 'Page draws itself')
          : (cnt>1 ? cnt + ' pages snap in' : 'Page snaps in'));
}
function spanCopy(){
  if(playing) return;
  if(dbHeld('pages')) return;   // copied pages are for Paste, which adds them
  const s = spanOrCurrent();
  pageClip = SkriblPageSpan.extract(frames, s).map(deepCopy);
  buildStrip();
  chip(pageClip.length > 1
    ? pageClip.length + ' pages copied — use ＋ Paste'
    : 'Page copied — use ＋ Paste');
}
function spanDelete(){
  if(playing) return;
  if(dbHeld('pages')) return;
  const s = pageSpan();
  if(!s) return delFrame(idx);                    // unchanged single-page path
  if(SkriblPageSpan.count(s) >= frames.length){
    // Deleting every page would leave a pageless flipbook, so it is refused
    // and points at Clear all, which empties them with an Undo. The page bar
    // disables Delete for such a span; this is the guard behind it.
    chip('That is every page — use Clear all');
    return;
  }
  invalidateClearUndo(); redoStack.length = 0;
  const n = SkriblPageSpan.count(s);
  // Logged before the remove, as the frame objects themselves (see delFrame):
  // a span can take many pages in one activation and used to autosave the loss
  // in the same tick with no way back (SK-AUD-002).
  noteDelPages(s.from, frames.slice(s.from, s.from + n), idx, false, n + ' pages');
  frames = SkriblPageSpan.remove(frames, s);
  idx = Math.max(0, Math.min(frames.length - 1, s.from));
  clearSpan(true);
  buildStrip(); render(); updateToolState(); scheduleSave(); scrollStripToActive(true);
  chip(n + ' pages deleted · Undo restores them');
}
/* Cycle the hold on ONE tile — or on the whole run, if that tile is part of a
   selected one. Scoping it to what the tile belongs to is the same rule every
   other re-scoped control follows, so tapping a badge inside a range does not
   silently break the range apart. */
function holdCycle(i){
  if(playing || moveMode) return;
  if(dbHeld('timing')) return;
  const sp = pageSpan();
  if(sp && SkriblPageSpan.contains(sp, i)) return spanHold();
  invalidateClearUndo();
  frames[i].hold = (((artistHold(frames[i]) % UI_MAX_HOLD) + 1)) * (subdiv || 1);
  buildStrip(); scheduleSave(); syncFlipDuration();
}
function spanHold(){
  if(dbHeld('timing')) return;
  // One tap sets EVERY page in the span to the same hold, cycling from the
  // first page's value. Cycling each page independently would make the second
  // tap scatter them, which is the opposite of what selecting a range is for.
  const s = spanOrCurrent();
  invalidateClearUndo();
  const next = (artistHold(frames[s.from]) % UI_MAX_HOLD) + 1;
  for(let i = s.from; i <= s.to; i++) frames[i].hold = next * (subdiv || 1);
  buildStrip(); scheduleSave();
  if(s.from !== s.to) chip('×' + next + ' on ' + (s.to - s.from + 1) + ' pages');
}
/* Nudge the span one slot. `dir` is -1 or +1. The span keeps its selection and
   `idx` keeps its page, so holding an arrow walks a run across the film. */
function spanMove(dir){
  if(playing) return;
  if(dbHeld('pages')) return;
  const s = pageSpan();
  if(!s) return movePage(idx, dir);               // unchanged single-page path
  const to = dir < 0 ? s.from - 1 : s.to + 2;     // insert before this original
  if(to < 0 || to > frames.length) return;
  const n = SkriblPageSpan.count(s), keep = idx - s.from;
  frames = SkriblPageSpan.moveSpan(frames, s, to);
  const landed = dir < 0 ? s.from - 1 : s.from + 1;
  setSpanAnchor(landed);
  idx = landed + keep;
  buildStrip(); render(); scheduleSave(); scrollStripToActive(true);
}
function spanPaste(){
  if(playing || moveMode || !pageClip || !pageClip.length) return;
  if(dbHeld('pages')) return;
  /* THE OTHER DOOR THAT ADDS PAGES, and it adds N at once. Review of v302:
     addFrame, addTween and addInbetween had all learned to refuse past the
     ceilings and this one still pasted a ten-page clip into a 195-page Skribl
     with nothing said. pointbudget.js's own rule -- a caller that adds N must
     say N. Both ceilings, pages first because it arrives first. */
  const _B = window.SkriblPointBudget;
  if(_B && _B.pagesWouldFit && !_B.pagesWouldFit(frames, pageClip.length)){
    chip('Pasting ' + pageClip.length + ' page' + (pageClip.length === 1 ? '' : 's')
         + ' would make ' + (frames.length + pageClip.length) + ', and a ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' holds '
         + _B.MAX_FRAMES + '. Delete some to make room.');
    return;
  }
  const _pts = pageClip.reduce((n, f) => n + ((f && f.strokes) ? f.strokes.length : 0), 0);
  if(_B && !_B.wouldFit(frames, _pts)){
    const d = _B.describe(frames, f => !!genRecipe.get(f));
    chip('Pasting these pages would not fit \u2014 this ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' is at ' + d.pct
         + '% of what it can hold. Delete a page to make room.');
    return;
  }
  invalidateClearUndo(); redoStack.length = 0;
  const pages = pageClip.map(deepCopy);
  frames = SkriblPageSpan.insert(frames, idx + 1, pages);
  // The pasted run lands selected. A paste you then have to re-select before
  // moving is two gestures for one intention.
  setSpanAnchor(idx + 1);
  idx = idx + pages.length;
  if(pages.length === 1) clearSpan(true);
  buildStrip(); render(); scheduleSave(); scrollStripToActive(true);
}

function deepCopy(f){ const b = balancedPair(f);
  return { strokes: b.strokes.map(p=>Object.assign({},p)), strokeGroups: b.strokeGroups, hold: frameHold(f) }; }
// buildStrip() rebuilds the strip's children, which resets its scrollLeft to 0.
// Any path that rebuilds while idx is non-zero therefore leaves the active page
// highlighted off-screen with the strip parked at page 1 — most visibly after a
// refresh, where a restored 62-page animation opened on page 62 with the strip
// showing page 1. addFrame() was the only caller that scrolled, so the fix
// existed but was never shared.
function scrollStripToActive(smooth, quiet){
  // Correct either way today -- the ghost is appended AFTER the current page, so
  // children[idx] is still idx's tile -- but page indexes go through _tiles() so
  // that stays true if the ghost ever moves.
  const el=_tiles()[idx];
  if(!el) return;
  /* QUIET, AT BOOT: THE STRIP'S OWN ROW AND NOTHING ELSE. scrollIntoView also
     moves where the Tab key starts (Chromium), so a Flip that opened by
     scrolling its strip sent the first Tab to page 1's hold badge, and its
     header came last; Pad starts at its header (polish list item 5,
     verify_a11y). Scrolling the row itself, to the same centre, leaves the
     starting point at the top of the page. */
  if(quiet){
    for(let p=el.parentElement; p && p!==document.body; p=p.parentElement){
      if(p.scrollWidth>p.clientWidth+1 && /auto|scroll/.test(getComputedStyle(p).overflowX)){
        const er=el.getBoundingClientRect(), pr=p.getBoundingClientRect();
        p.scrollLeft+=(er.left+er.width/2)-(pr.left+pr.width/2);
        return;
      }
    }
    return;
  }
  try{ el.scrollIntoView({behavior: smooth?'smooth':'auto', inline:'center', block:'nearest'}); }
  catch(_){ el.scrollIntoView(); }
}
function addFrame(copy){ if(moveMode) return; if(dbHeld('pages')) return;
  /* Duplicate and Blank reach the page ceiling too, and used to reach it
     silently -- the server refused the POST at the end of the work. Absent
     module -> no new refusal, the same rule budgetAllows states. */
  const _B = window.SkriblPointBudget;
  if(_B && _B.pagesWouldFit && !_B.pagesWouldFit(frames, 1)){
    chip('A ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' holds ' + _B.MAX_FRAMES + ' pages. Delete one to make room.');
    return;
  }
  disarmAll(); invalidateClearUndo(); redoStack.length=0; clearSpan(true); const f=copy?deepCopy(frame()):newFrame(); frames.splice(idx+1,0,f); idx++; buildStrip(); render(); scheduleSave();
  scrollStripToActive(true); }
function delFrame(i){ if(moveMode || playing) return; if(dbHeld('pages')) return; invalidateClearUndo(); redoStack.length=0;
  // A range is a pair of INDICES, so any page count change that this function
  // makes invalidates it. Dropping it here rather than trying to fix it up is
  // deliberate: the same reasoning the stroke selection uses when you change
  // page — a stale range would operate on artwork the user never picked.
  clearSpan(true);
  // DELETING A PAGE IS UNDOABLE (SK-AUD-002). Every other destructive act in
  // Flip either arms first or keeps a backup, and this one did neither once
  // reached from the page bar or the per-page menu; the tile's × arms, the
  // other two doors did not, and none of the three could be taken back. The
  // removed page is logged BY REFERENCE, like a generated page's undo entry,
  // so its recipe (a WeakMap keyed on the frame object) survives the round
  // trip. The one-page case replaces rather than removes, and says so.
  const one = frames.length===1;
  noteDelPages(one ? 0 : i, [frames[one ? 0 : i]], idx, one, 'Page');
  if(one){ frames[0]=newFrame(); idx=0; }
  else { frames.splice(i,1); if(idx>=frames.length) idx=frames.length-1; else if(i<idx) idx--; }
  buildStrip(); render(); updateToolState(); scheduleSave(); scrollStripToActive(true);
  chip('Page deleted · Undo restores it'); }

/* The undo entry for a deletion. `pages` are the frame objects themselves, not
   copies, for the reason noteGenPage gives; `replaced` marks the one-page case,
   where delFrame swaps in a blank rather than leaving a pageless flipbook. */
function noteDelPages(at, pages, idxBefore, replaced, label){
  noteAction({ type: 'delpages', at: at, pages: pages, idxBefore: idxBefore,
               replaced: !!replaced, label: label });
}
function go(i){ if(moveMode) return;
  if(_recolor) _recolor.settle();   // a colour still running belongs to the page being left
  // A selection is a set of INDEX RANGES into one page's strokes array. Carrying
  // it to another page would point those ranges at different artwork — the
  // frame would move strokes the marquee never touched, and on a shorter page
  // the ranges would run off the end.
  if(typeof selClear === 'function') selClear(true);
  if(picking) setPicking(false);     // the lens would show one page and pick another
  if(i !== idx) _lastPage = idx;
  const was = idx;
  idx=i; redoStack.length=0;
  if(!turnStrip(was)) buildStrip();
  render(); }
/* A PAGE CHANGE MOVES THE STRIP'S MARK; IT DOES NOT MAKE THE STRIP AGAIN
   (FUTURE 6y, Speed 3 of the owner's "all yes"). buildStrip makes every tile
   again, and on a long Flip (60 pages of 2,400 points) that is 60 pictures
   laid from the cache and every page's signature read: about 33 ms of a
   54 ms change on a desk at this box's pace, 250 to 280 ms with the CPU 4x
   slower. A page change moves nothing else on the strip. So when the strip
   is the one made for these pages, in this order, and nothing on it follows
   the page you are on (a range of pages, the paste ghost after it, a delete
   armed), the mark moves and what reads the page follows it: the page bar,
   the length, the tools. Else the strip is made again, as before. The page
   you leave is laid again from its ink as it is now, as making the strip
   again did (its picture read, and painted only if stale), and the page you
   come to is painted at once if its picture is still to come in slices, as
   paintTiles paints the page you are on. */
let _stripOf = null;
function turnStrip(was){
  const tiles = _tiles();
  if(!_stripOf || _stripOf.length !== frames.length || tiles.length !== frames.length || !tiles[idx]
     || spanAnchor != null || armedDel >= 0 || (pageClip && pageClip.length)
     || strip.querySelector('.inspan')) return false;
  for(let k = 0; k < frames.length; k++) if(_stripOf[k] !== frames[k]) return false;
  if(tiles[was]) tiles[was].classList.remove('on');
  tiles[idx].classList.add('on');
  if(was !== idx) refreshThumb(was);
  const k = _stripLater ? _stripLater.findIndex(t => t[2] === idx) : -1;
  if(k >= 0){ const t = _stripLater.splice(k, 1)[0]; drawThumb(t[0], t[1]); }
  syncPagebar(); syncFlipDuration();
  if(typeof syncMoveLabel === 'function') syncMoveLabel();
  updateToolState();
  return true;
}

/* ---- Instant flip scrub -------------------------------------------------
 * Hold a left/right key and the pages flip past like a thumb riffling paper.
 * This is the whole metaphor of the app, so it has to feel physical: fast,
 * continuous, and stoppable exactly where your eye says stop.
 *
 * It cannot go through go(). buildStrip() destroys and rebuilds every tile in
 * the strip, each with its own <canvas> and listeners, and redraws every
 * thumbnail — fine for a click, ruinous sixteen times a second, and it would
 * also throw away the thumbnails it just drew. goFast() moves the selection
 * and repaints the pad only; the strip is rebuilt ONCE when the key comes up.
 *
 * Browser key-repeat is not usable for this: the first repeat lags ~500ms and
 * the rate is an OS setting, so the same hold flips at different speeds on
 * different machines. The timer below is ours, so the feel is ours.
 */
const FLIP_HOLD_DELAY = 240;   // ms before a hold becomes a riffle
const FLIP_HOLD_STEP  = 62;    // ms between pages while held (~16/sec)
let _flipHoldT = null, _flipHoldDir = 0, _flipHoldMoved = false;

function markStripActive(){
  const tiles = _tiles();
  for(let i=0;i<tiles.length;i++){
    if(tiles[i].classList) tiles[i].classList.toggle('on', i===idx);
  }
  const el = tiles[idx];
  // Keep the current page in view, but never scroll the PAGE — 'nearest' on
  // both axes confines it to the strip's own overflow.
  if(el && el.scrollIntoView) el.scrollIntoView({ block:'nearest', inline:'nearest' });
}

function goFast(i){
  if(moveMode) return;
  idx = i;
  // Mirrors go(): navigating clears the redo stack there too. Diverging would
  // mean redo behaved differently depending on how you reached the page.
  redoStack.length = 0;
  markStripActive();
  render();
}

function stepFrame(dir){
  if(moveMode || playing) return false;
  disarmAll();          // leaving a page must cancel its armed delete
  const next = idx + dir;
  if(next < 0 || next > frames.length-1) return false;   // stop at the ends
  goFast(next);
  return true;
}

function startFlipHold(dir){
  if(_flipHoldDir === dir) return;
  endFlipHold(false);
  _flipHoldDir = dir;
  _flipHoldMoved = stepFrame(dir);        // one page immediately: a tap is a step
  _flipHoldT = setTimeout(function riffle(){
    if(!_flipHoldDir) return;
    if(stepFrame(_flipHoldDir)) _flipHoldMoved = true;
    _flipHoldT = setTimeout(riffle, FLIP_HOLD_STEP);
  }, FLIP_HOLD_DELAY);
}

function endFlipHold(rebuild){
  if(_flipHoldT){ clearTimeout(_flipHoldT); _flipHoldT = null; }
  _flipHoldDir = 0;
  if(rebuild !== false && _flipHoldMoved){
    _flipHoldMoved = false;
    buildStrip();      // once, at the end — restores per-tile state and thumbs
  }
}

// Unscoped on purpose: riffling is live whenever Flip is. The single-step
// versions that used to sit in the shortcut block below were unscoped too,
// which is exactly why both fired on one press.
KeyRegistry.register({surface:'flip', label:'hold to riffle pages',
  keys:['ArrowLeft','ArrowRight']});
window.addEventListener('keydown', e=>{
  // Shift joins the modifiers this declines because Shift+Arrow now EXTENDS a
  // page range (v226). Without it both handlers ran and a single press moved
  // two pages — the range grew twice as fast as the key was pressed, which
  // reads as the selection being broken rather than as two features colliding.
  if(typingTarget(e.target) || e.metaKey || e.ctrlKey || e.altKey || e.shiftKey || bloobOn()) return;
  const dir = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0;
  if(!dir) return;
  e.preventDefault();
  startFlipHold(dir);
});
window.addEventListener('keyup', e=>{
  if(e.key === 'ArrowLeft' || e.key === 'ArrowRight') endFlipHold(true);
});
// A hold must not survive the tab losing focus: keyup never arrives, and the
// riffle would keep running against a page nobody is looking at.
window.addEventListener('blur', ()=> endFlipHold(true));

/* ---- flip playback ---- */
// ONE definition of "nothing to post", read by the two share entry points
// and by the button's disabled state, so the button can never promise what
// the sheet then refuses (it did: Post was lit on an empty page and answered
// with a chip). The Pad disables its Post the same way.
function nothingToShare(){ return frames.length===1 && !frames[0].strokes.length && !bgImage && !bloob.alone(); }   // (words alone are something to: _skribl_bloob_keep.html)
const playBtn=document.getElementById('play');
// The words the desk tooltip shows over Play: Stop while it plays (anything
// that refreshes the tool state mid-playback must not put "Flip through the
// pages" back over a Stop button), otherwise what a press will do.
function playTitle(){
  if(bloobOn()) return playBtn.classList.contains('playing') ? 'Stop' : 'Play';   // (the words', on their side)
  return playing ? 'Stop' : playBtn.disabled ? 'Add a second page to flip'
    : (frames.some(frameDraw) ? 'Flip through the pages — drawing pages draw themselves'
                             : 'Flip through the pages');
}
function updateToolState(){
  playBtn.disabled = !bloobOn() && frames.length < 2 && !frames.some(frameDraw);
  playBtn.title = playTitle();
  // hide the whole control until there is something to play, matching the
  // Pad (playWrap.hidden = !recorded). Showing Play on a one-page animation
  // advertises an action that cannot run. Reuses playBtn.disabled
  // rather than restating the condition, so the two can never disagree — but
  // never hide it mid-playback, which would yank the Stop button out from under
  // the user.
  const _pw = document.getElementById('flipPlayWrap');
  if(_pw) _pw.hidden = playBtn.disabled && !playing;   // (on the words' side it is the words' to show: bloob.css)
  if(typeof syncFlipDuration==='function') syncFlipDuration();
  const undoB=document.getElementById('undo');
  undoB.disabled = frame().strokeGroups.length === 0
    && !(actionLog.length && typeof actionLog[actionLog.length-1] === 'object');
  const redoB=document.getElementById('redo');
  redoB.disabled = redoStack.length === 0;
  const postB=document.getElementById('postBtn');
  if(postB) postB.disabled = nothingToShare();
}
const flipPlayer=document.getElementById('flipPlayer'), flipProgress=document.getElementById('flipProgress'), flipProgressFill=document.getElementById('flipProgressFill');
/* WATCHING SPEED (F1, the owner's pick: Pad's line, speeds and scrubber).
   ¼× to 4×, no Fit (a Flip loops; it has no "whole" to fit). Only the
   preview's clock is scaled: pages per second is the animation itself and
   stays in Playback settings, and the music keeps its own pace. Kept in this
   browser, as the Pad keeps its own. */
const FLIP_SPEED_KEY = 'skribl_flip_rate';
let flipRate = 1;
// Five, not the Pad's seven: at 12 pages a second, 8x asks for 96 pictures a
// second from a screen that shows about 60, so it would skip pages rather than
// show them faster (the owner was asked; slow is what a Flip is checked at).
const FLIP_RATES = [0.25, 0.5, 1, 2, 4];
try{ const _v = parseFloat(localStorage.getItem(FLIP_SPEED_KEY));
  if(FLIP_RATES.indexOf(_v) >= 0) flipRate = _v; }catch(_){ }
const drawOnBtn=document.getElementById('drawOnBtn');
let scrubbingFrames=false, playI=0;
/* With Beat as the speed, while it plays: where the next page is due, in the
   plan's own time, and the plan time at which the song's loop begins
   (runPlayTimer turns the two into a wait on the song's clock). Null when the
   pages keep their own time: no Beat, a watching speed other than 1x, no song
   playing, or a scrub or a new speed since Play. */
let beatTimer=null;
/* Paused by a tap on the canvas (lib/tappause.js). Still `playing`, so every
   guard that keeps the canvas a playback surface holds while it is paused.
   playDueAt is when the page on screen gives way, so a pause keeps what is left
   of it and a resume gives exactly that back; a drawing page keeps how far its
   reveal had got, and the music where it had got to. */
let playPaused=false, playDueAt=0, playStepFn=null, pausedRemain=0, pausedRevealAt=null, pausedMusicAt=null, flipPausedAt=0;
/* A LOOPED STRETCH (lib/holdtiming.js): `docLoop` is the document's loop as
   stored ({from, to} plus times | ms | forever), or null. It is read through
   the lib's plan whenever anything plays, so the preview, the exports and
   every player walk pages in the same order. `playPlan` is that plan, fixed
   for the length of one playback. */
let docLoop = null, playPlan = null;
/* PLAYS, ONCE OR ON A LOOP (the Post sheet's pick, lib/postsheet.js): the
   whole animation again from its first page, as a post's ∞ plays it, when
   the artist picks On a loop. The document's own: written as `playLoop: true`
   and only then, so Once is what every Flip without it already is; a new
   Skribl starts at Once (clearAllPages), and Undo brings it back. A forever
   stretch (docLoop) loops whatever this says. */
let docPlaysLoop = false;
/* THE PAGE UNDERNEATH (lib/holdtiming.js underOf): `docUnder` is the
   document's, as written; _validUnder() is it checked against these pages.
   drawUnderPage() is the one place this file puts it on a canvas -- after the
   backdrop and before the page's ink, which paintFrame() keeps on its own
   layer, so the page's eraser reveals it as it reveals the photo.
   FAINT ONLY IN THE EDITING VIEW (paintUnder, not playing), where it is a
   guide behind the page being drawn. Everything else that composes a page --
   the preview, every export, the PNG, the share and library cards -- shows it
   whole, as a viewer will; keying the faintness off `exporting` instead left a
   ghost card in the PNG and the cards, which never set it.
   PAINTED ONCE between edits: every edit repaints through the editing view,
   which drops underCache, so a cached painting is never older than the page. */
let docUnder = null, underCache = null;
/* WRAP, A PAGE (DECISIONS.md, "Wrap, mocked", answer 1): the page the artist
   chose to show before Play, kept as the page itself, so moving, adding or
   deleting pages carries it along (a page deleted takes the wrap with it, and
   the poster rule answers again). null: the poster rule's page (posterOf),
   which is also what choosing that page sets, so an untouched Flip keeps
   following it. Written as `wrap: { page }` (wrapRaw). */
let wrapFrame = null;
function wrapRaw(){ const i = wrapFrame ? frames.indexOf(wrapFrame) : -1; return i >= 0 ? { page: i } : null; }
const UNDER_EDIT_ALPHA = 0.35;
function _validUnder(){
  const H = window.SkriblHold;
  return (H && H.underOf && docUnder) ? H.underOf(docUnder, frames.length) : null;
}
function drawUnderPage(c, i, faint){
  const u = _validUnder();
  if(!u || i < u.from || i > u.to || !frames[u.page]) return;
  const f = frames[u.page];
  if(faint){
    underCache = null;
    c.save(); c.globalAlpha = UNDER_EDIT_ALPHA; paintFrame(c, f.strokes); c.restore();
    return;
  }
  if(!underCache || underCache.f !== f || underCache.d !== waterDried() || underCache.cv.width !== layerPx(CW) || underCache.cv.height !== layerPx(CH)){
    const cv = document.createElement('canvas');
    cv.width = layerPx(CW); cv.height = layerPx(CH);
    const cx = cv.getContext('2d'); cx.scale(RS, RS);
    paintFrame(cx, f.strokes);
    underCache = { f, cv, d: waterDried() };   // its water dried or as left, as it was made
  }
  layOn(c, underCache.cv);
}
function _validLoop(){
  const H = window.SkriblHold;
  return (H && H.loopOf && docLoop) ? H.loopOf(docLoop, frames.length) : null;
}
function _loopPlan(){ return _validLoop() ? window.SkriblHold.plan(frames, fps, docLoop) : null; }

/* THE LOOP AND THE PAGE UNDERNEATH, AS CONTROLS (Blooby, PR 3 of 3). The
   owner's card: draw it on page 1, keep it under the pages after it, select
   the waving pages, Loop, Forever. Both live in the page bar on regular and in
   each page's ⋯ menu on compact -- the split every page control here follows.

   LOOP acts on the span, or on the page you are on. On a stretch that is not
   the loop it makes it the loop, x2; on the loop itself each tap steps
   x2 -> x3 -> x4 -> 2 s -> 4 s -> 6 s -> Forever -> off. One control, one
   direction, the way the hold badge cycles. The chip on the strip's bracket
   is the same control.

   KEEP UNDER makes the page you are on the page underneath every page after
   it, or, on the page that already is, turns it off. */
const LOOP_STEPS = [{ times: 2 }, { times: 3 }, { times: 4 },
                    { ms: 2000 }, { ms: 4000 }, { ms: 6000 }, { forever: true }];
function loopLabel(l){
  return l.forever ? 'Loop forever' : l.times ? 'Loop \u00d7' + l.times : 'Loop ' + (l.ms / 1000) + ' s';
}
/* THE CHIP NAMES ITS OWN PAGES (owner: a loop of page 2 alone, set to Forever,
   read as "2-7 loops forever" -- the chip said "Loop forever" beside the "2-7"
   that labels a SELECTION, and the two read as one). It sits on the loop's
   first page, where the selection's range label also lands, so it carries its
   own range and cannot borrow the other one. */
function loopChipText(l){
  const pages = l.from === l.to ? 'page ' + (l.from + 1) : (l.from + 1) + '\u2013' + (l.to + 1);
  /* FOREVER IS A DRAWN \u221e (owner, from a mock: the word ran under the
     selected page's \u22ef button; "B for sure, but make sure infinity is
     visible, not blurry and big enough to recognize instantly"). A typed \u221e
     at the chip's 10px is a speck, and a different one in every font; this is
     a stroked path the size of a capital pair, the same on every device. The
     chip's accessible name still says "Loop forever". */
  if(l.forever) return '<svg class="loopinf" viewBox="1 6.5 22 11" aria-hidden="true" fill="none" '
    + 'stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">'
    + '<path d="M12 12c-2-2.67-4-4-6-4a4 4 0 1 0 0 8c2 0 4-1.33 6-4Zm0 0c2 2.67 4 4 6 4a4 4 0 0 0 0-8c-2 0-4 1.33-6 4Z"/></svg>'
    + '<span class="looppages">' + pages + '</span>';
  const mode = l.times ? '\u00d7' + l.times : (l.ms / 1000) + ' s';
  return mode + ' \u00b7 ' + pages;
}

function _loopStep(l){
  return LOOP_STEPS.findIndex(st => (st.times && st.times === l.times) || (st.ms && st.ms === l.ms)
                                    || (st.forever && l.forever === true));
}
function _loopRange(){ const sp = pageSpan(); return sp ? { from: sp.from, to: sp.to } : { from: idx, to: idx }; }
function _pagesSay(r){ return r.from === r.to ? 'page ' + (r.from + 1) : 'pages ' + (r.from + 1) + '\u2013' + (r.to + 1); }
function loopCycle(r){
  if(playing || moveMode) return;
  if(dbHeld('timing')) return;   // her timing, drawing back
  r = r || _loopRange();
  const cur = _validLoop();
  let next;
  if(cur && cur.from === r.from && cur.to === r.to){
    const k = _loopStep(cur);
    next = (k >= 0 && k < LOOP_STEPS.length - 1) ? Object.assign({ from: r.from, to: r.to }, LOOP_STEPS[k + 1]) : null;
  }
  // A loop that already exists MOVES to the new stretch with its setting: the
  // owner set page 2 to Forever, selected 2-22 and tapped again, and starting
  // over at x2 meant six more taps to get back to the Forever they had chosen.
  else if(cur){
    const k = _loopStep(cur);
    next = Object.assign({ from: r.from, to: r.to }, k >= 0 ? LOOP_STEPS[k] : LOOP_STEPS[0]);
  }
  else next = Object.assign({ from: r.from, to: r.to }, LOOP_STEPS[0]);
  docLoop = next;
  buildStrip(); render(); scheduleSave(); syncFlipDuration();
  chip(next ? loopLabel(next) + ' on ' + _pagesSay(next) : 'Loop off');
}
function loopRemove(){
  if(playing || moveMode || !_validLoop()) return;
  docLoop = null;
  buildStrip(); render(); scheduleSave(); syncFlipDuration();
  chip('Loop off');
}
/* THE LOOP'S ENDS ARE HANDLES (owner: "maybe an easier way of picking the loop
   is similar to building the music loop, with the dragging tool" ... "can the
   handle be longer on the bottom?" ... then, from mocks, "A": a TRIM FRAME).
   The outline's two ends are the handles -- rounded bars with chevrons that
   curve with the frame, in room the end tiles make, so nothing sits on a page
   or hangs off it. A drag snaps to page edges and says the range; letting go
   sets it, keeping the loop's count. The arrow keys move a focused handle.
   Laid out in the strip's own coordinates (it is position:relative), so they
   scroll with the pages; near the strip's edges a drag scrolls it along. */
function _posLoopHandles(from, to){
  const tiles = _tiles();   // pages, not the paste ghost: a bracket for 3-4 sat a tile left
  const hs = strip.querySelectorAll('.loophandle'), box = strip.querySelector('.loopframe');
  const a = tiles[from], b = tiles[to];
  if(hs.length !== 2 || !a || !b) return;
  // The frame reaches 18px past the end tiles: the 16px bar plus a hairline,
  // in the 22px those tiles' margins and the strip's gap leave (flip.css).
  const l = a.offsetLeft - 18, r = b.offsetLeft + b.offsetWidth + 18;
  const top = a.offsetTop - 4, h = a.offsetHeight + 8;
  hs[0].style.left = l + 'px'; hs[1].style.left = (r - 16) + 'px';
  hs.forEach(x => { x.style.top = top + 'px'; x.style.height = h + 'px'; });
  if(box) Object.assign(box.style, { left: l + 'px', width: (r - l) + 'px', top: top + 'px', height: h + 'px' });
  hs[0].setAttribute('aria-valuenow', String(from + 1)); hs[0].setAttribute('aria-valuetext', 'page ' + (from + 1));
  hs[1].setAttribute('aria-valuenow', String(to + 1)); hs[1].setAttribute('aria-valuetext', 'page ' + (to + 1));
}
function _loopHandles(focusSide){
  strip.querySelectorAll('.loophandle, .loopframe').forEach(e => e.remove());
  strip.classList.remove('has-loop');
  const l = _validLoop();
  if(!l || playing || moveMode) return;
  strip.classList.add('has-loop');
  const box = document.createElement('div'); box.className = 'loopframe'; box.setAttribute('aria-hidden', 'true');
  strip.appendChild(box);
  for(const side of ['from', 'to']){
    const h = document.createElement('div');
    h.className = 'loophandle ' + side; h.tabIndex = 0; h.setAttribute('role', 'slider');
    h.setAttribute('aria-label', side === 'from' ? 'Loop start' : 'Loop end');
    h.setAttribute('aria-valuemin', '1'); h.setAttribute('aria-valuemax', String(frames.length));
    h.innerHTML = '<svg viewBox="0 0 10 16" aria-hidden="true"><path d="' + (side === 'from' ? 'M7 2 2 8l5 6' : 'M3 2l5 6-5 6')
      + '" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
      + '<span class="lh-bubble" aria-hidden="true"></span>';
    strip.appendChild(h);
    _wireLoopHandle(h, side);
  }
  _posLoopHandles(l.from, l.to);
  if(focusSide){ const f = strip.querySelector('.loophandle.' + focusSide); if(f) f.focus({ preventScroll: true }); }
}
function _setLoopRange(from, to){
  const l = _validLoop(); if(!l) return;
  if(l.from === from && l.to === to) return;
  docLoop = Object.assign({}, l, { from: from, to: to });
  buildStrip(); render(); scheduleSave(); syncFlipDuration();
  chip(loopLabel(docLoop) + ' on ' + _pagesSay(docLoop));
}
function _wireLoopHandle(h, side){
  let pid = null, cur = null, lastX = 0, raf = 0;
  const bubble = h.querySelector('.lh-bubble');
  const say = () => { bubble.textContent = 'Pages ' + (cur.from + 1) + '\u2013' + (cur.to + 1); };
  // The page edge nearest the finger: a start handle snaps to a page's left
  // edge, an end handle to a right edge, and neither crosses the other.
  const snap = () => {
    const tiles = _tiles();
    let best = cur[side], bd = Infinity;
    tiles.forEach((t, i) => {
      if(side === 'from' ? i > cur.to : i < cur.from) return;
      const r = t.getBoundingClientRect(), d = Math.abs((side === 'from' ? r.left : r.right) - lastX);
      if(d < bd){ bd = d; best = i; }
    });
    if(best !== cur[side]){
      cur[side] = best; _posLoopHandles(cur.from, cur.to); say();
      tiles.forEach((t, i) => t.classList.toggle('inloop', i >= cur.from && i <= cur.to));
    }
  };
  const edgeScroll = () => {
    raf = 0; if(pid == null) return;
    // Only AT the strip's edge or past it (the pointer is captured): a wider
    // zone caught the last visible page's edge and ran the drop past it.
    const r = strip.getBoundingClientRect(), zone = 10;
    const v = lastX < r.left + zone ? -10 : lastX > r.right - zone ? 10 : 0;
    if(v){ strip.scrollLeft += v; snap(); raf = requestAnimationFrame(edgeScroll); }
  };
  h.addEventListener('pointerdown', e => {
    if(playing || moveMode) return;
    const l = _validLoop(); if(!l) return;
    e.preventDefault(); e.stopPropagation();
    pid = e.pointerId; cur = { from: l.from, to: l.to }; lastX = e.clientX;
    try{ h.setPointerCapture(pid); }catch(_){}
    h.classList.add('dragging'); say();
  });
  h.addEventListener('pointermove', e => {
    if(e.pointerId !== pid) return;
    lastX = e.clientX; snap();
    if(!raf) raf = requestAnimationFrame(edgeScroll);
  });
  const end = e => {
    if(e.pointerId !== pid) return;
    pid = null; if(raf){ cancelAnimationFrame(raf); raf = 0; }
    h.classList.remove('dragging');
    const r = cur; cur = null;
    const l = _validLoop();
    if(l && (r.from !== l.from || r.to !== l.to)) _setLoopRange(r.from, r.to);
    else if(l) _posLoopHandles(l.from, l.to);
  };
  h.addEventListener('pointerup', end);
  h.addEventListener('pointercancel', end);
  // Taps and drags on a handle are the handle's: not a page selection.
  h.addEventListener('click', e => e.stopPropagation());
  h.addEventListener('keydown', e => {
    if((e.key === 'Delete' || e.key === 'Backspace') && !playing && !moveMode){ e.preventDefault(); loopRemove(); return; }
    const d = e.key === 'ArrowLeft' ? -1 : e.key === 'ArrowRight' ? 1 : 0;
    const l = _validLoop(); if(!d || !l || playing || moveMode) return;
    e.preventDefault();
    const r = { from: l.from, to: l.to };
    r[side] = Math.max(side === 'from' ? 0 : r.from, Math.min(side === 'from' ? r.to : frames.length - 1, r[side] + d));
    _setLoopRange(r.from, r.to);
  });
}
function underToggle(i){
  if(playing || moveMode) return;
  if(dbHeld('timing')) return;
  const u = _validUnder();
  if(u && u.page === i){ docUnder = null; chip('No page underneath'); }
  else if(i >= frames.length - 1){ chip('Keep under needs pages after this one'); return; }
  else {
    docUnder = { page: i, from: i + 1, to: frames.length - 1 };
    chip('Page ' + (i + 1) + ' stays under ' + _pagesSay(docUnder));
  }
  buildStrip(); render(); scheduleSave();
}
/* Pages that will never play: everything after a FOREVER loop. */
function _neverPlays(i){ const l = _validLoop(); return !!(l && l.forever && i > l.to); }

/* THE LOOP AND THE PAGE UNDERNEATH FOLLOW THEIR PAGES. Both are stored as
   page indices, and pages are added, deleted, copied and reordered by a dozen
   paths (spanMove, delFrame, addTween, undo ...) that know nothing of either.
   So instead of teaching every path, buildStrip -- which every one of them
   ends in -- re-reads where the PAGES went: the indices are pinned to the page
   objects they named, and re-derived from those objects after any change. A
   stretch keeps whichever of its pages survive (first to last); the page
   underneath goes when that page goes. Keep under means "under the pages after
   it", so a range that STARTED right after its page keeps starting right after
   it, wherever the page goes, and one that ran to the last page keeps running
   to it: a page added between the card and the waving pages, or at the end, is
   under the card too.
   A loop or under set from outside (a draft, a test) is a new pin, not a move. */
let _pinLoop = null, _pinUnder = null;
function _followPages(){
  const at = refs => refs.map(f => frames.indexOf(f)).filter(k => k >= 0);
  if(_pinLoop && docLoop === _pinLoop.obj){
    const ix = at(_pinLoop.refs);
    docLoop = ix.length ? Object.assign({}, docLoop, { from: Math.min(...ix), to: Math.max(...ix) }) : null;
  }
  if(_pinUnder && docUnder === _pinUnder.obj){
    const p = frames.indexOf(_pinUnder.page), ix = at(_pinUnder.refs);
    docUnder = (p < 0 || !ix.length) ? null
      : { page: p, from: _pinUnder.fromNext ? p + 1 : Math.min(...ix),
          to: _pinUnder.toEnd ? frames.length - 1 : Math.max(...ix) };
  }
  _pinLoop = docLoop ? { obj: docLoop, refs: frames.slice(docLoop.from, docLoop.to + 1) } : null;
  _pinUnder = docUnder ? { obj: docUnder, page: frames[docUnder.page],
                           refs: frames.slice(docUnder.from, docUnder.to + 1),
                           fromNext: docUnder.from === docUnder.page + 1,
                           toEnd: docUnder.to === frames.length - 1 } : null;
}
/* The page shown for play count i: plain modulo without a loop; with one, the
   plan's slot -- and past one pass of a FOREVER loop, round the stretch only. */
function _playPage(i){
  if(!playPlan) return ((i % frames.length) + frames.length) % frames.length;
  const n = playPlan.slots.length;
  if(playPlan.forever && i >= n){
    const a = playPlan.loop.from, len = playPlan.loop.to - a + 1;
    return playPlan.slots[a + ((i - a) % len)];
  }
  return playPlan.slots[((i % n) + n) % n];
}
function _playCountFor(page){
  if(!playPlan) return page;
  const k = playPlan.slots.indexOf(page);
  return k >= 0 ? k : 0;
}
function updatePlayProgress(){ if(flipProgressFill && frames.length) flipProgressFill.style.width=(_flipFrac(idx+1)*100)+'%';
  // The strip follows the page on screen while it plays (F1, pick C).
  if(playing && strip){ const els=_tiles();   // the paste ghost put the outline a tile off
    els.forEach((el,i)=>el.classList.toggle('now', i===idx));
    const cur=els[idx]; if(cur){ const sr=strip.getBoundingClientRect(), cr=cur.getBoundingClientRect();
      if(cr.left < sr.left || cr.right > sr.right) cur.scrollIntoView({block:'nearest', inline:'nearest'}); } }
  if(window.SkriblScrub && frames.length>1) window.SkriblScrub.sync(flipProgress, idx/(frames.length-1)); }

// --- draw-on replay: reveal each frame's strokes over their recorded timing ---
function renderPartial(f, count){ ctx.clearRect(0,0,CW,CH); drawBackdrop(ctx); drawUnderPage(ctx, idx);
  // WATERCOLOR: a page that draws itself paints its water with it (lib/flipwater.js reveal).
  if(_flipWater) _flipWater.reveal(ctx, f, count);
  _flipRevealing = true; try { paintFrame(ctx, count>=f.strokes.length ? f.strokes : f.strokes.slice(0, Math.max(0,count))); } finally { _flipRevealing = false; } }
/* drawOnParams / startDrawOnFrame / drawOnTick / advanceDrawOn lived here: a
 * SECOND playback loop, driven by a document-wide toggle, that ignored `hold`
 * entirely and could not be posted. Its reveal arithmetic survives in
 * startReveal(), scoped to one page and driven by the same timer that schedules
 * every other page — which is the point. Two loops disagreeing about timing is
 * the bug lib/holdtiming.js was extracted to end, and keeping a second one
 * alive beside the fix would have re-created it. */

/* a page is rasterised at most ONCE per playback. Repainting a generated
   in-between costs ~123ms at 4x CPU throttle (a mid-range phone) even after the
   v261 rebuild, against a 41.7ms slot at 24fps — no point budget makes
   re-rasterising the same static picture every loop fit. So the first paint of
   a heavy page is captured as a bitmap and every later visit blits it (~1ms).
   The rule — which pages earn a bitmap, the memory ceiling, the capture
   resolution — lives in lib/framebitmap.js, shared with the player, so the two
   surfaces cannot drift on it. The store lives from play() to stop() and is
   keyed by the frame OBJECT: any path that replaces a page misses safely, and
   nothing that mutates a page in place can run while playing. */
let playBitmaps = null;
/* A blit's measured cost, kept apart from framePaintMs: the moment a page is
   captured, its recorded paint cost describes a rasterisation that will never
   happen again, and feeding that stale number to the scheduler makes every
   cached loop RUSH — measured at 1.5s for a 1.92s loop, visibly fast. wait()
   asks which book the upcoming frame is in. */
let blitMs = null;
function playPaint(){
  const f = frames[idx];
  const FB = window.SkriblFrameBitmap;
  const hit = FB ? FB.get(playBitmaps, f) : null;
  if(hit){
    // Back onto the pad's own pixels, not CW x CH through the transform: grown,
    // CW*RS is not a whole number of them, and the copy came back stretched by
    // a fraction of a pixel, so a cached page was not the page painted.
    ctx.save(); ctx.setTransform(1,0,0,1,0,0);
    ctx.clearRect(0,0,pad.width,pad.height);
    ctx.drawImage(hit, 0, 0, pad.width, pad.height);
    ctx.restore();
    return true;
  }
  render();
  if(FB && f && playBitmaps){
    // Captured from the visible pad AFTER its own render, so the bitmap is the
    // exact composite this playback just showed — at the resolution it was
    // shown at, which is what bounds the memory (see the lib header). The
    // backing is the pad's real size (CW*RS rounded up past it, grown).
    const rect = pad.getBoundingClientRect();
    const sz = FB.captureSize(pad.width, pad.height, rect.width * DPR, rect.height * DPR);
    if(FB.wants(playBitmaps, f.strokes.length, sz.w, sz.h))
      FB.capture(playBitmaps, f, pad, sz.w, sz.h);
  }
  return false;
}
/* A drawing page's own span, for the inline fallback only — the lib owns the
 * real answer. Kept beside frameDraw() in spirit: same defensive read. */
function _spanOf(f){
  const p = f && f.strokes;
  if(!p || p.length < 2) return 320;
  const s = Number(p[p.length-1].t) - Number(p[0].t);
  return s > 0 ? s : 320;
}
/* THE GLOWING DOT ON A PAGE THAT DRAWS ITSELF (the owner, after v328: "on flip
 * play on a draw on slide, I don't see a glowing nib drawing the line"; "C,
 * everywhere"). The Pad's own: .player-nib, the stylesheet's bead and halo,
 * tinted to the ink by lib/nib.js, at the last point the reveal has drawn, and
 * the size the Pad's editor gives it. Over the canvas from the frame, placed
 * from the canvas's own box so a zoomed page puts it on the line too. Gone
 * once the page is whole, on a still page and when the playing stops. */
/* var, not let: fitPad() runs at boot, long before this line, and asks. */
var flipNib = null, flipNibLast = null;
function revealNib(f, n){
  flipNibLast = [f, n];
  const pts = (f && f.strokes) || [];
  const p = playing && n > 0 && n < pts.length ? pts[n - 1] : null;
  if(!p){ if(flipNib) flipNib.hidden = true; return; }
  const c = document.getElementById('pad'), wrap = c && c.closest('.flip-wrap');
  if(!wrap) return;
  if(!flipNib){ flipNib = document.createElement('div'); flipNib.className = 'player-nib'; flipNib.hidden = true; wrap.appendChild(flipNib); }
  const r = padBox(), wr = wrap.getBoundingClientRect();   // the drawing's own box (padBox)
  flipNib.style.left = (r.left - wr.left + p.x * r.width / CW) + 'px';
  flipNib.style.top = (r.top - wr.top + p.y * r.height / CH) + 'px';
  flipNib.classList.toggle('erase', !!p.erase);
  if(!p.erase && window.SkriblNib) flipNib.style.setProperty('--nib-rgb', window.SkriblNib.rgb(p.color));
  flipNib.hidden = false;
}
/* Reveal a drawing page over its own duration. This is the old drawOnTick,
 * scoped to ONE page instead of driving the whole document: the outer timer
 * still owns when to advance, so a drawing page and a still page are scheduled
 * by the same clock and cannot drift apart. */
function startReveal(f, durMs, fromMs){
  const p = f.strokes;
  revealFrame = f;
  if(!p.length){ renderPartial(f, 0); return; }
  revealStart = performance.now() - (fromMs || 0);
  /* How many points a given progress has revealed is lib/holdtiming.js's
   * answer. This loop owned a copy of it, and so did the /s/ player and the
   * inline player; the three disagreed at progress 0, which is how a page that
   * revealed here arrived on the feed already finished. */
  const H = window.SkriblHold;
  const due = prog => H ? H.dueCount(f, prog)
                        : (prog >= 1 ? p.length : 0);
  const tick = () => {
    if(!playing || scrubbingFrames || playPaused) return;
    const e = performance.now() - revealStart;
    const n = due(e / Math.max(1, durMs));
    renderPartial(f, n);
    if(e < durMs){ revealNib(f, n); revealRAF = requestAnimationFrame(tick); }
    else { renderPartial(f, p.length); revealNib(f, p.length); }
  };
  const n0 = fromMs ? due(fromMs / Math.max(1, durMs)) : 0;
  renderPartial(f, n0);
  revealNib(f, n0);
  revealRAF = requestAnimationFrame(tick);
}
function playStep(){ if(scrubbingFrames) return;
  idx=_playPage(playI);
  flipBadgeFrom(playI);
  // DRAWING BACK: her page plays with his (answer 2), a blit or a reveal.
  if(_db && window.SkriblDrawBack) window.SkriblDrawBack.page(idx);
  const _t0 = performance.now();
  // A drawing page must never blit a cached bitmap: the cache exists because a
  // still page does not change, and this one does. It also must not FILL the
  // cache from a half-drawn canvas, so it goes nowhere near playPaint().
  revealNib(null, 0);
  if(frameDraw(frames[idx])){
    if(revealRAF){ cancelAnimationFrame(revealRAF); revealRAF = null; }
    startReveal(frames[idx], _pageMsAt(idx));
    updatePlayProgress();
    playI++;
    return;
  }
  // A still page after one that drew itself: that page's reveal must not paint
  // once more over this one (its next frame was still booked; found with
  // watercolor's, whose last frame also dries the paint).
  if(revealRAF){ cancelAnimationFrame(revealRAF); revealRAF = null; }
  const _blit = playPaint();
  const _cost = performance.now() - _t0;
  if(_blit){
    // A blit REPLACES the frame's book entry rather than blending in: the EMA
    // exists to smooth noisy repaint costs, and a 215ms rasterisation blended
    // 60/40 with a 15ms blit stays wrong for three more loops.
    blitMs = blitMs == null ? _cost : blitMs * 0.6 + _cost * 0.4;
    framePaintMs[idx] = _cost;
  } else {
    framePaintMs[idx] = framePaintMs[idx] == null ? _cost
                                                  : framePaintMs[idx] * 0.6 + _cost * 0.4;
    const _pts = frames[idx] ? frames[idx].strokes.length : 0;
    if(_pts > 0){
      const _rate = _cost / _pts;
      msPerPoint = msPerPoint ? msPerPoint * 0.7 + _rate * 0.3 : _rate;
    }
  }
  updatePlayProgress();
  playI++;
}
// Was a fixed setInterval. With per-page holds each step has its own delay, so it
// re-schedules itself. playTimer holds a timeout id now — stop() clears both.
//
// The delay used to start counting from the moment a paint FINISHED, which
// means every frame stayed on screen for its own interval PLUS whatever the
// NEXT frame cost to draw. That was invisible while every page cost the same;
// a blurred in-between is ~6,000 points against a key page's 45, and measured
// at 12fps the page before each blur held 127ms against a target of 83 — half
// again as long. Watching it, that reads as the animation sticking around the
// blurred slides, which is exactly how it was reported.
//
// The clock is absolute now. Each frame is due at a running target and the wait
// is whatever is left of that target after the paint, so drawing cost comes out
// of the interval instead of being added to it.
function runPlayTimer(){
  clearInterval(playTimer); clearTimeout(playTimer);
  // A frame becomes visible when its paint COMPLETES, so its visible duration
  // is the wait plus whatever the next frame costs to draw. Scheduling a flat
  // interval therefore stretches every frame by the cost of the one after it —
  // invisible while all pages cost the same, obvious once a blurred in-between
  // (~6,000 points) sits next to a key page (45). Measured at 12fps, the page
  // before each blur held 127ms against a target of 83.
  //
  // So the wait is the interval MINUS what the upcoming paint is expected to
  // cost, and the expectation is measured rather than assumed. An earlier
  // version of this accumulated a running due-time and corrected against it,
  // which drifted: a wrong estimate was banked and the next frame inherited
  // the error. Each frame now stands on its own.
  const wait = () => {
    // playStep() has ALREADY painted and advanced playI, so the frame on screen
    // is the one before it -- and playI is never wrapped, it just grows. Both
    // of those were wrong here, in ways that hid each other:
    //   * without the -1 the delay came from the NEXT frame's hold, so a hold
    //     stretched the page BEFORE the one that declared it;
    //   * without the modulo frames[playI] is undefined from the second time
    //     round the loop, frameHold() falls back to 1, and every hold in the
    //     document is silently ignored for the whole rest of playback.
    // Measured on a 30-page flip with hold=2 on pages 12 and 23: page 11 held
    // 167.9ms and page 12 held 83.5ms on the first pass, and nothing held at
    // all on any pass after it. The shared player builds a cumulative hold
    // table and gets this right, so the editor was disagreeing with what a
    // viewer actually sees.
    const cur = _playPage(playI - 1);
    // slotMs takes the FRAME, not a hold read off it, so this cannot go back
    // to reading the hold off the wrong page — which is what it used to do.
    // pageMs, not slotMs: a drawing page is EXEMPT FROM fps and lasts as long
    // as its own strokes took, so its duration is not a whole number of slots.
    const d = _pageMsAt(cur);   // at the watching speed
    const ni = _playPage(playI);
    // An unpainted frame is estimated from its point count at the going rate,
    // so the FIRST play-through is even too — that is the one you watch after
    // pressing the button.
    // A frame with a bitmap will BLIT, whatever its book says: its recorded
    // cost may describe the rasterisation that filled the cache, and using it
    // makes every cached loop rush. First blit of a playback has no measured
    // cost yet — a small constant beats a 200ms lie.
    const cachedNext = playBitmaps && window.SkriblFrameBitmap
      && window.SkriblFrameBitmap.get(playBitmaps, frames[ni]);
    // A page that draws itself paints a few points a frame (startReveal), so
    // its first paint costs next to nothing: estimated from all its points,
    // it cut the page before it short, to nothing when Play started there.
    const est = frames[ni] && frameDraw(frames[ni]) ? 0
      : cachedNext
      ? (blitMs != null ? blitMs : 8)
      : framePaintMs[ni] != null
        ? framePaintMs[ni]
        : (frames[ni] ? frames[ni].strokes.length * msPerPoint : 0);
    // With Beat as the speed, the next page is due where the SONG says, by
    // its own clock as heard (less the speaker's delay), not after a wait of
    // its own, so the pages cannot drift off the beat. A page the song has
    // already passed is skipped rather than flashed by.
    if(beatTimer){
      beatTimer.due += d;
      const D = _waLoop.duration();
      if(flipRate === 1 && _waLoop.playing() && D > 0){
        const heard = _waLoop.elapsed() - _waLoop.latency();
        const ahead = () => { let a = ((((beatTimer.due - beatTimer.anchor) / 1000 - heard) % D) + D) % D; return a > D / 2 ? a - D : a; };
        let a = ahead();
        for(let n = 0; a < 0 && n < frames.length * 8; n++){
          const skip = _pageMsAt(_playPage(playI));
          if(a * 1000 + skip > 0) break;
          playI++; beatTimer.due += skip; a = ahead();
        }
        return Math.max(0, a * 1000 - est);
      }
    }
    return Math.max(0, d - est);
  };
  playStep();
  const step = () => { playStep(); const w = wait(); playDueAt = performance.now() + w; playTimer = setTimeout(step, w); };
  playStepFn = step;
  const w0 = wait(); playDueAt = performance.now() + w0;
  playTimer = setTimeout(step, w0);
}
/* PLAY AND STOP ARE ONE BUTTON, as on the Pad (app.js setPlayBtn): the face,
   the class, the name a screen reader announces and the title the desk tooltip
   reads change together. The name used to stay "Flip it" while the face said
   Stop (parity audit, owner: "all yes"); the resting word is the Pad's "Play"
   now too, one Play and Stop for both editors. playTitle() reads `playing`,
   so call this after `playing` has changed. */
function setPlayFace(on){
  playBtn.classList.toggle('playing', on);
  playBtn.querySelector('span').textContent = on ? 'Stop' : 'Play';
  playBtn.setAttribute('aria-label', on ? 'Stop' : 'Play');
  playBtn.title = playTitle();
}
function play(){
  if(playing) return;
  // A single page that draws itself IS worth playing — that is the whole of a
  // one-page Flip, which the help already calls "just a drawing".
  if(frames.length<2 && !frames.some(frameDraw)) return;
  if(picking) setPicking(false);     // no lens over a moving frame (Space reaches here with the drawer open)
  if(_recolor) _recolor.disarm();    // nor a recolour: a replay is no page to tap
  if(previewingLoop) stopLoopPreview();   // one sound at a time, as the Pad's Play
  disarmAll(); editIdx = idx;
  if(ZoomView && ZoomView.isZoomed()) ZoomView.fit();       // play at 100% so frames aren't cropped
  // The whole Flip in view (lib/drawerdetent.js revealTop, the Pad's too): the
  // sticky header and Space both start a Flip with the page scrolled down to
  // an open drawer, and it played with its top under the header.
  if(window.SkriblDrawerDetent) SkriblDrawerDetent.revealTop(pad);
  playing=true; document.body.classList.add('playing');
  // The page bar steps out of play with everything else (syncPagebar disables
  // it while playing): on a desk it stayed live, and its Delete took whichever
  // page was flashing by, page 3 while the person was on page 1 (after v326,
  // the Flip review). stop() rebuilds the strip, which brings it back.
  syncPagebar();
  setPlayFace(true);
  if(flipPlayer){ flipPlayer.hidden=false; requestAnimationFrame(()=>flipPlayer.classList.add('show')); }
  _loopHandles();                     // playing: the handles step away (stop() rebuilds the strip)
  // A Flip with paint starts once every page's dried paint is worked out
  // (lib/flipwater.js ready), so no page waits on its first showing; one
  // with none starts here, at once, as it always did.
  const go = () => {
    if(!playing) return;
    const _beat = beatStartAt(idx);     // with Beat, the song joins in step with this page
    startMusic(_beat ? _beat.off : 0);
    startFlipElapsed();
    playBitmaps = window.SkriblFrameBitmap ? window.SkriblFrameBitmap.store() : null;
    playPlan = _loopPlan();
    underCache = null;                  // painted afresh for this playback, then reused
    playI=_playCountFor(idx); beatTimer=_beat ? { due:_beat.due, anchor:_beat.anchor } : null; runPlayTimer();
  };
  if(_flipWater) _flipWater.ready(go); else go();
}
/* WHERE THE SONG JOINS, with Beat as the speed. A round's start is a bar of
   the song, since the song's loop starts on one, so Play from any page
   starts the song as far into its round as that page is (a stretch that
   loops forever counts its rounds from the stretch), and the pages then keep
   to the song's own clock (runPlayTimer): they cannot drift off the beat. At
   a watching speed of 1x only; slower or faster, the pages go at that speed
   and the song at its own, as they do without Beat. */
function beatStartAt(page){
  if(beatBars == null || flipRate !== 1 || !beatBpm() || !musicEnabled || !musicData || !window.SkriblHold) return null;
  const p = window.SkriblHold.plan(frames, fps, docLoop), k = Math.max(0, p.slots.indexOf(page));
  const round = beatBars * beatMeter() * 60000 / beatBpm(), at = p.starts[k] - (p.forever ? p.introMs : 0);
  const off = ((at % round) + round) % round;
  return { off: off / 1000, due: p.starts[k], anchor: p.starts[k] - off };
}
function stop(){
  playPaused = false; pausedMusicAt = null; document.body.classList.remove('playback-paused');
  playBitmaps = null;                 // playback-scoped: freed the moment it ends
  playPlan = null;
  playing=false; document.body.classList.remove('playing');
  setPlayFace(false);
  clearInterval(playTimer); playTimer=null; if(revealRAF) cancelAnimationFrame(revealRAF); revealRAF=null;
  revealNib(null, 0);
  stopMusic(); scrubbingFrames=false; beatTimer=null;
  stopFlipElapsed();
  if(flipPlayer){ flipPlayer.classList.remove('show'); flipPlayer.hidden=true; }
  idx = Math.min(editIdx, frames.length-1);
  buildStrip(); render();
}
playBtn.addEventListener('click',()=> playing?stop():play());
/* TAP TO PAUSE (lib/tappause.js): the page on screen stays, its badge reads
   paused, and the clocks stop -- the page timer, a drawing page's reveal, the
   elapsed readout and the music. Resume gives each back what it had left. A
   paused Flip still scrubs, and Stop still ends it. */
function _pageMsBase(i){
  return (typeof window !== 'undefined' && window.SkriblHold)
    ? window.SkriblHold.pageMs(frames[i], fps)
    : (frameDraw(frames[i]) ? Math.max(320, Math.min(8000, _spanOf(frames[i]))) : (1000 / fps) * frameHold(frames[i]));
}
// How long page i stays up in this preview: its time at 1×, at the watching speed.
function _pageMsAt(i){ return _pageMsBase(i) / flipRate; }
/* A new speed mid-play carries on from the same place: the elapsed readout,
   the page timer and a drawing page's reveal are each re-anchored, as the
   Pad's preview re-anchors its clock (editor_draw.js setPreviewSpeed). */
function setFlipRate(c){
  const old = flipRate, now = performance.now();
  if(!(c > 0) || c === old) return;
  flipRate = c;
  beatTimer = null;   // the song stays at its own speed: the pages go at the new one until the next Play
  try{ localStorage.setItem(FLIP_SPEED_KEY, String(c)); }catch(_){ }
  syncWatchSegs();
  if(!playing) return;
  const t0 = playPaused ? flipPausedAt : now;
  if(flipBadgeAt) flipBadgeAt.at = t0 - (t0 - flipBadgeAt.at) * old / c;
  if(playPaused){ pausedRemain = pausedRemain * old / c; if(pausedRevealAt != null) pausedRevealAt = pausedRevealAt * old / c; return; }
  const remain = Math.max(0, playDueAt - now) * old / c;
  clearTimeout(playTimer);
  playDueAt = now + remain;
  playTimer = setTimeout(playStepFn, remain);
  if(revealRAF && revealFrame === frames[idx] && frameDraw(frames[idx])){
    cancelAnimationFrame(revealRAF); revealRAF = null;
    startReveal(frames[idx], _pageMsAt(idx), (now - revealStart) * old / c);
  }
}
function pausePlay(){
  if(!playing || playPaused) return;
  playPaused = true;
  const now = performance.now();
  clearTimeout(playTimer); playTimer = null;
  pausedRemain = Math.max(0, playDueAt - now);
  pausedRevealAt = null;
  if(revealRAF){ cancelAnimationFrame(revealRAF); revealRAF = null;
    if(revealFrame === frames[idx] && frameDraw(frames[idx])) pausedRevealAt = now - revealStart; }
  if(flipElapsedRAF){ cancelAnimationFrame(flipElapsedRAF); flipElapsedRAF = null; }
  flipPausedAt = now;
  pausedMusicAt = null;
  if(_waLoop.playing()){ pausedMusicAt = { wa: _waLoop.elapsed() }; stopWebAudioLoop(); }
  else if(audioEl && !audioEl.paused){ try{ audioEl.pause(); }catch(_){} pausedMusicAt = { native: true }; }
  document.body.classList.add('playback-paused');
}
function resumePlay(){
  if(!playing || !playPaused) return;
  playPaused = false;
  document.body.classList.remove('playback-paused');
  const now = performance.now();
  if(flipBadgeAt) flipBadgeAt.at += now - flipPausedAt;
  startFlipElapsed(true);
  if(pausedRevealAt != null && frameDraw(frames[idx])) startReveal(frames[idx], _pageMsAt(idx), pausedRevealAt);
  const m = pausedMusicAt; pausedMusicAt = null;
  if(m && m.wa != null) startWebAudioLoop(null, m.wa);
  else if(m && m.native && audioEl) audioEl.play().catch(()=>{});
  playDueAt = now + pausedRemain;
  playTimer = setTimeout(playStepFn, pausedRemain);
}
if(window.SkriblTapPause){
  window.SkriblTapPause.attach({ surface: pad, host: document.querySelector('.flip-wrap'),
    playing: () => playing, paused: () => playPaused, pause: pausePlay, resume: resumePlay });
}
// FULL SCREEN WHILE IT PLAYS (lib/watchfull.js, the Pad's too; the owner's
// picks): the way in at the end of the speed row, which shows only while a
// Flip plays. In full screen the progress line and the row travel into the
// band, and the band's Play is this preview's own.
(function(){
  const row = document.getElementById('flipSpeeds'), line = document.getElementById('flipProgress');
  if(!window.SkriblWatchFull || !row || !line) return;
  const b = SkriblWatchFull.makeButton();
  row.appendChild(b);
  flipFull = SkriblWatchFull.attach({
    wrap: document.querySelector('.flip-wrap'), button: b, carry: [line, row], fit: flipFullFit,
    playing: () => playing, paused: () => playPaused,
    play: () => { if(!playing) play(); }, pause: pausePlay, resume: resumePlay,
    canvas: () => pad,   // what the whole screen's own ink is read off; its photo is in it (drawBackdrop)
    photo: () => !!(frames[idx] && frames[idx].photo),
  });
})();
// The page at the size of the screen while full screen is up; fitPad comes
// here then, so a rotation keeps it fitted. Uncapped, as the Pad's and the
// link page's are: past the size it was drawn at, lines soften a little.
function flipFullFit(on){
  const w = document.querySelector('.flip-wrap');
  w.style.backgroundColor = on ? bgColor : '';   // the ground, edge to edge
  if(!on){ fitPad(); return; }
  const s = Math.min(w.clientWidth / CW, w.clientHeight / CH);
  pad.style.width = Math.round(CW*s)+'px';
  pad.style.height = Math.round(CH*s)+'px';
  if(gridOn()) syncGrid();
  layGrainOver();
}
// The Draw drawer's switch now sets EVERY page, because per-page draw is the
// real control and a document-wide preview mode beside it would be the same
// divergence again — one state that plays and another that posts. It reads as
// on only when every page is on: a bulk setter with an honest readout rather
// than a mode with state of its own.
function _allDraw(){ return frames.length > 0 && frames.every(frameDraw); }
function syncDrawOnBtn(){
  if(!drawOnBtn) return;
  const on = _allDraw();
  drawOnBtn.classList.toggle('on', on);
  drawOnBtn.setAttribute('aria-checked', String(on));
}
drawOnBtn.addEventListener('click',()=>{
  if(dbHeld('timing', drawOnBtn)) return;
  if(playing) stop();
  const on = !_allDraw();
  for(const f of frames){ if(on) f.draw = true; else delete f.draw; }
  syncDrawOnBtn(); buildStrip(); syncPagebar(); scheduleSave(); updateToolState();
  chip(on ? 'Every page draws itself' : 'Every page snaps in');
});
// scrub through frames (drag to preview any frame)
function scrubToFrac(frac){ const n=frames.length; if(!n) return; frac=Math.max(0,Math.min(1,frac)); scrubToPage(Math.min(n-1, Math.round(frac*(n-1)))); }
function scrubToPage(i){ const n=frames.length; if(!n) return; idx=Math.max(0, Math.min(n-1, i));
  // Scrubbing shows a page WHOLE, drawing or not: a drag is for finding a page,
  // and revealing strokes under the finger would make the thumbnail you are
  // aiming at depend on how fast you moved.
  playI=_playCountFor(idx); render(); updatePlayProgress();
  if(playing) flipBadgeFrom(playI);   // the badge says where the page landed on is
  beatTimer=null;   // a scrub moves the pages, not the song: they keep their own time until the next Play
  // Paused, it stays paused: the round Play on the drawing says so. playI now
  // names the page it landed on, so the resume's first step is due at once and
  // shows that page afresh -- its whole time, and a drawing page its whole reveal.
  if(playPaused){ pausedRemain=0; pausedRevealAt=null; } }
function endFrameScrub(){ if(!scrubbingFrames) return; scrubbingFrames=false;
  // Releasing mid-play resumes the page under the finger, revealing it from the
  // start if it draws; the outer timer is still running, so this only restarts
  // the reveal.
  if(playing && !playPaused && frameDraw(frames[idx])) startReveal(frames[idx], _pageMsAt(idx));
}
/* THE PREVIEW'S CONTROLS, OFF THE DRAWING (F1, the owner's pick C: "be kind
   to the canvas"). While a Flip plays, the page strip is its timeline: the
   page on screen is outlined there, and a 3px line along the strip's top edge
   fills as it plays (a 44px band to grab; a place on it lands on the page
   holding that beat, so a page held three beats takes three beats of the
   line). The Duplicate / Blank row does nothing during playback, so the
   speeds take its place; the same speeds sit in Playback settings for when
   nothing plays. */
function _flipEdges(){ const e=[0]; for(let i=0;i<frames.length;i++) e.push(e[i] + _pageMsBase(i)); return e; }
function _flipFrac(i){ const e=_flipEdges(), T=e[e.length-1]; return T ? e[Math.max(0, Math.min(frames.length, i))] / T : 0; }
function _flipPageAt(f){ const e=_flipEdges(), t=f*e[e.length-1];
  for(let i=0;i<frames.length;i++) if(t < e[i+1]) return i;
  return frames.length-1; }
const _seekAt = (e) => { const r=flipProgress.getBoundingClientRect(); scrubToPage(_flipPageAt(Math.max(0, Math.min(1, (e.clientX-r.left)/r.width)))); };
flipProgress.addEventListener('pointerdown',e=>{ scrubbingFrames=true; try{flipProgress.setPointerCapture(e.pointerId);}catch(_){} _seekAt(e); });
flipProgress.addEventListener('pointermove',e=>{ if(scrubbingFrames) _seekAt(e); });
flipProgress.addEventListener('pointerup',endFrameScrub);
flipProgress.addEventListener('pointercancel',endFrameScrub);
/* SCRATCH TO WATCH, as the Pad's preview and every player (the owner's "All
   yes", Dec 16, to the mock's A; lib/tappause.js scratch()): while a Flip
   plays, a sideways drag on the page turns its pages at the finger's speed,
   like thumbing a flipbook's edge, back as well as on; held still, its pages
   run on fast (4x, 8x, 16x) until the finger lifts. Letting go carries on from
   the page under the finger (endFrameScrub), and a paused Flip stays paused,
   as on the strip. More than 10px sideways is a scratch; less is a tap, which
   pauses (the same module's TAP_SLOP); mostly up and down is neither, so a
   stray swipe leaves the page alone. Until Dec 16 the drawing's width was the
   whole Flip, from the page on screen. */
const flipHand = flipProgress._skHand = {
  on: () => playing,
  total: () => { const e = _flipEdges(); return e[e.length-1]; },
  frac: () => _flipFrac(idx),
  start: () => { scrubbingFrames = true; },
  seek: f => scrubToPage(_flipPageAt(f)),
  end: endFrameScrub
};
// ITS LINE, FOR A FULL SCREEN'S OWN (lib/ownink.js): what lib/replayline.js leaves on the Pad's, said here for Flip, whose line is its pages.
flipProgress._skScrub = { o: Object.assign({ points: () => [], pages: () => frames }, flipHand) };
if(window.SkriblTapPause && window.SkriblTapPause.scratch) window.SkriblTapPause.scratch(pad, flipHand);
function syncWatchSegs(){
  ['flipSpeedSeg','watchSeg'].forEach(id => { const g=document.getElementById(id); if(!g) return;
    g.querySelectorAll('button').forEach(b => b.classList.toggle('on', +b.dataset.rate === flipRate)); });
}
['flipSpeedSeg','watchSeg'].forEach(id => { const g=document.getElementById(id); if(!g) return;
  g.addEventListener('click', e => { const b=e.target.closest('button'); if(b) setFlipRate(+b.dataset.rate); });
  if(window.SkriblSegSlider) window.SkriblSegSlider.attach(g); });
syncWatchSegs();
/* The keyboard half. This div declared role="slider" with valuemin/valuemax
   and supplied no tabindex, no valuenow and no key handler, so it announced a
   control nobody could focus or move. Same scrubToFrac() the drag uses, so the
   two paths cannot diverge. See lib/scrubkeys.js. */
if(window.SkriblScrub){
  window.SkriblScrub.attach(flipProgress, {
    seek: f => scrubToFrac(f),
    frac: () => (frames.length > 1 ? idx / (frames.length - 1) : 0)
  });
}

/* ---- tools: the Pad editor's Draw menu (colors + brush), wired to Flip state ---- */
const drawPanel=document.getElementById('drawPanel');   // the shared .tab-panel drawer
const colorGroup=document.getElementById('colorGroup');
const recentRow=document.getElementById('recentRow');
const recentColorsEl=document.getElementById('recentColors');
const customWrap=colorGroup.querySelector('.color-custom-wrap');
const customInput=document.getElementById('customColorInput');
const customBtn=document.getElementById('customColorBtn');
const eyedropperBtn=document.getElementById('eyedropperBtn');
let recentColors=[], picking=false;
try{ const r=JSON.parse(localStorage.getItem('skribl_recent_colors')||'[]'); if(Array.isArray(r)) recentColors=r.filter(c=>/^#[0-9a-f]{6}$/i.test(c)).slice(0,6); }catch(_){ }

function setColor(hex){
  // Shared with Pad via lib/colorselect.js. This used to accept ANY string:
  // an invalid value became the pen colour and the canvas painted with
  // nothing, and '#FF0000' did not match the '#ff0000' swatch. The `!!` note
  // below is now inside the lib, where both editors get it.
  const sel = window.SkriblColorSelect
    && window.SkriblColorSelect.apply(colorGroup, hex);
  if(!sel) return;
  hex = sel.hex;
  color=hex;
  // A colour no preset names -- the picker, the eyedropper, a Recent swatch --
  // is the CUSTOM swatch's, as on the Pad: it wears the colour and the ring.
  // colorselect clears .active from every dot (the custom one included) and
  // nothing here gave it back, so on Flip those picks left no swatch ringed.
  if(!sel.matched && customBtn){
    customBtn.style.setProperty('--custom-color', hex);
    customBtn.classList.add('has-color', 'active');
    if(customInput) customInput.value = hex;
  }
  paintPenSwoosh();   // the pen button shows the colour now (the ring is gone)
  // !! is load-bearing. The custom swatch has no data-color, so this expression
  // was `undefined && ...` -> undefined, and classList.toggle(name, undefined)
  // is treated as NO second argument — which TOGGLES instead of forcing off. So
  // every colour change flipped the custom swatch's highlight, leaving two
  // swatches ringed at once and the wrong one appearing selected.
  setTool('pen');   // picking a colour returns you to the pen, like the Pad
}
/* ---------- the tool shelf and its overflow tray --------------------
   The mechanics live in lib/toolshelf.js and are shared with Pad — see that
   file's header for why the row needed this at all. What stays here is what is
   genuinely Flip's: which tools exist, and how a tool is applied.

   WITH THREE TOOLS NOTHING CHANGES. 3 <= SHELF_MAX, so all three keep their
   cells, the chevron stays hidden and the tray is never built. */
const SHELF_MAX = 3;
const toolMoreBtn = document.getElementById('toolMoreBtn');
const toolTray = document.getElementById('toolTray');
/*! Some tool glyphs below are Lucide icons, SCALED (paths otherwise unaltered).
 *  lucide-static 1.37.0 — ISC © 2026 Lucide Icons and Contributors
 *  https://github.com/lucide-icons/lucide  (some icons derive from Feather,
 *  MIT © 2013-2017 Cole Bemis). Currently: `paint-bucket` (Fill), `stamp`
 *  (Stamps), `waves` (Liquify), `square-dashed-mouse-pointer` (Select) and
 *  `shapes` (Shape, in the templates). Everything else here is drawn for
 *  this project.
 *
 *  WHY THEY ARE SCALED, which was not expected. This project's icon spec is
 *  Lucide's on paper — 24x24 box, 2px stroke, round caps and joins — so these
 *  should have dropped straight in. Measured, they did not: Lucide draws to the
 *  full box and both came in at 22.0-22.2 units of ink against a set that sits
 *  near 19, which is 15% larger and correspondingly heavier than the eight
 *  glyphs beside them. In a row of ten that reads as a mistake.
 *
 *  So each is scaled 0.88 about the box centre and its authored stroke raised to
 *  2.27, which lands the RENDERED stroke back on the set's 2px. The drawing is
 *  Lucide's, untouched; only its size in our box is ours. An icon is judged in
 *  the row it sits in, and consistency across the row beats fidelity to any one
 *  glyph's native scale.
 */
/* THE SHAPE PICKER OPENS HERE, and it has to, because this is the one point
   EVERY selection path passes through: the tray and the cells lib/toolshelf.js
   builds (as the shelf config's setTool below) AND the static shelf cells in
   the template (from the '#toolGroup .tool-btn' click handler). It used to live
   only on that click handler, which was complete until v227 put a tray in front
   of the shelf. After that, choosing Shape from the tray never ran that
   handler, so the picker never opened and Shape silently stayed on whatever
   kind it had: 'line', for everyone who had never had Shape on the shelf.
   Reported from the live demo as "shape is not giving a choice, just gives you
   line". The fix moved it into the shelf config -- and then the STATIC Shape
   cell (skribl_flip.html, no data-shelf-bound) called plain setTool() and lost
   it the other way: the dock's own Shape button never opened the picker, only
   the tray did. One named function, called from both, ends the pendulum.

   Toggling only when Shape was ALREADY current keeps the shelf's
   press-again-to-close feel without making the first pick a no-op. */
function shelfSetTool(id){
  const was = flipTool;
  // READ THE SHELF BEFORE setTool REDERIVES IT. setTool() sets
  // stampPop.hidden from the active tool, so a toggle written after the
  // call sees false every time and can only ever CLOSE -- the shelf would
  // shut on the second tap and never come back on the third.
  const _spWas = document.getElementById('stampPop');
  const _spWasHidden = _spWas ? _spWas.hidden : true;
  setTool(id);
  const pop = document.getElementById('shapePop');
  if (pop) pop.hidden = (id !== 'shape') ? true
                      : (was === 'shape' ? !pop.hidden : false);
  // THE STAMP SHELF IS NOT HANDLED HERE, and that is the point. setTool()
  // itself derives the shelf's visibility from which tool is active, so
  // EVERY route in opens it — shelf, tray, keyboard, a call from another
  // feature. The shape picker above is the version that did not, and
  // v237 is the bug report: the tray became a second route to Shape and
  // the picker stopped appearing for anyone who reached it that way.
  //
  // All that is left here is the deliberate override: tapping the tool
  // button while its own tool is already active TOGGLES the shelf, so it
  // can be put away without leaving the tool -- reported from the live
  // demo as "the stamp library doesn't go away until another tool is
  // chosen". Applied after setTool, against the state read before it.
  if (id === 'stamp' && was === 'stamp' && _spWas) {
    _spWas.hidden = !_spWasHidden;
    if (!_spWas.hidden) syncStampPop();
  }
}
const toolShelf = (typeof window !== 'undefined' && window.SkriblToolShelf)
  ? window.SkriblToolShelf.create({
      group: document.getElementById('toolGroup'),
      moreBtn: toolMoreBtn,
      tray: toolTray,
      shelfMax: SHELF_MAX,
      // The pen never leaves the shelf: its swoosh is the only way into colour
      // and brush now that the colour ring is gone (see lib/toolshelf.js).
      pinned: ['pen'],
      tools: [
        // The pen's bar cell is the swoosh canvas, not a glyph, so the tray cannot
        // copy its icon from the button the way it does for the others; it
        // carries its own (the pen glyph the button wore before the swoosh).
        { id: 'pen',    label: 'Pen',    btn: 'penToolBtn',
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
              + 'stroke-linecap="round" stroke-linejoin="round"><path d="M16.5 3.5a2.12 2.12 0 0 1 3 3L7 19l-4 1 1-4z"/></svg>' },
        { id: 'eraser', label: 'Eraser', btn: 'eraserToolBtn' },
        { id: 'shape',  label: 'Shape',  btn: 'shapeToolBtn' },
        // REVEAL (lib/reveal.js): rubs the page before back onto this one. The
        // eraser, smaller, over a line dotted on one side and solid on the
        // other: what was faint comes back as ink (the owner's yes, Dec 5).
        { id: 'reveal', label: 'Reveal', btn: 'revealToolBtn',
          // As filmed, drawn at 98% about its middle so its ink sits inside the
          // set's area band (verify_icons: 452 against 260-450 at full size).
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
              + 'stroke-linecap="round" stroke-linejoin="round"><g transform="translate(12 12) scale(0.98) translate(-12 -12)">'
              + '<g transform="translate(2.2 -1.2) scale(0.86)">'
              + '<path d="m7 21-4.3-4.3a2 2 0 0 1 0-2.8l9.6-9.6a2 2 0 0 1 2.8 0l5.6 5.6a2 2 0 0 1 0 2.8L13 21"/>'
              + '<path d="m5.3 11.3 8.7 8.7"/></g><path d="M2.5 21.5h1M6 21.5h1"/><path d="M13.6 21.5h7.9"/></g></svg>' },
        { id: 'select', label: 'Select', btn: 'selectToolBtn',
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              + 'stroke-width="2.27" stroke-linecap="round" stroke-linejoin="round">'
              + '<g transform="translate(12 12) scale(0.88) translate(-12 -12)">'
              + '<path d="M12.034 12.681a.498.498 0 0 1 .647-.647l9 3.5a.5.5 0 0 1-.033.943'
              + 'l-3.444 1.068a1 1 0 0 0-.66.66l-1.067 3.443a.5.5 0 0 1-.943.033z"/>'
              + '<path d="M5 3a2 2 0 0 0-2 2"/><path d="M19 3a2 2 0 0 1 2 2"/>'
              + '<path d="M5 21a2 2 0 0 1-2-2"/><path d="M9 3h1"/><path d="M9 21h2"/>'
              + '<path d="M14 3h1"/><path d="M3 9v1"/><path d="M21 9v2"/>'
              + '<path d="M3 14v1"/></g></svg>' },
        // LUCIDE `waves`. Still the flattest icon here by a distance and still
        // exempt from the height floor, for the same reason the hand-drawn smear
        // was: a warp is wide and low. Cleaner than the smear at 24px, which is
        // the size that decides.
        { id: 'liquify', label: 'Liquify', btn: 'liquifyToolBtn',
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              + 'stroke-width="2.13" stroke-linecap="round" stroke-linejoin="round">'
              + '<g transform="translate(12 12) scale(0.94) translate(-12 -12)">'
              + '<path d="M2 12q2.5 2 5 0t5 0 5 0 5 0"/>'
              + '<path d="M2 19q2.5 2 5 0t5 0 5 0 5 0"/>'
              + '<path d="M2 5q2.5 2 5 0t5 0 5 0 5 0"/></g></svg>' },
        // A THUMBPRINT -- Lucide's `fingerprint`, at the set's scale and stroke.
        //
        // THE HAND DID NOT SURVIVE 24px, AND THE PROBLEM WAS THE REFERENCE, not
        // the trace. The owner's reference is a hand with a thumb, curled
        // fingers and an extended index; it reads as a hand because it is drawn
        // large. Traced into a 24 box the strokes are wider than the gaps
        // between the fingers, so they fuse. Four versions were rendered at 86px
        // and at tray size -- faithful, one curl dropped, silhouette only, and
        // opened out at the set's weight -- and every one of them was a squiggle
        // at the size that matters. Simplifying further only made a simpler
        // squiggle. That is arithmetic, not craft, and no further attempt at it
        // is worth anyone's time.
        //
        // A thumbprint is the thing that DOES the smudging, it is one closed
        // form rather than five thin ones, and its concentric arcs are legible
        // at any size. It is also unmistakable against its neighbours: Liquify's
        // three waves run horizontally and Blur's halos are concentric CIRCLES,
        // where this is an arch open at the bottom.
        //
        // THE LESSON, since this slot has now taken four icons: test at 24px
        // BEFORE shipping, not at 4x. The hand that shipped was admired at 4x
        // and was never once looked at the size a person actually sees it.
        { id: 'smudge', label: 'Smudge', btn: 'smudgeToolBtn',
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              + 'stroke-width="2.27" stroke-linecap="round" stroke-linejoin="round">'
              + '<g transform="translate(12 12) scale(0.88) translate(-12 -12)">'
              + '<path d="M12 10a2 2 0 0 0-2 2c0 1.02-.1 2.51-.26 4"/>'
              + '<path d="M14 13.12c0 2.38 0 6.38-1 8.88"/>'
              + '<path d="M17.29 21.02c.12-.6.43-2.3.5-3.02"/>'
              + '<path d="M2 12a10 10 0 0 1 18-6"/>'
              + '<path d="M2 16h.01"/>'
              + '<path d="M21.8 16c.2-2 .131-5.354 0-6"/>'
              + '<path d="M5 19.5C5.5 18 6 15 6 12a6 6 0 0 1 .34-2"/>'
              + '<path d="M8.65 22c.21-.66.45-1.32.57-2"/>'
              + '<path d="M9 6.8a6 6 0 0 1 9 5.2v2"/></g></svg>' },
        // BLUR SHOULD LOOK BLURRY, which the concentric outlined rings it had did
        // not -- they read as a target. A filled core inside progressively larger,
        // fainter filled halos is what defocus actually looks like, and it
        // survives 24px because it has no internal edges to lose.
        //
        // The one icon in the tray that is a soft form rather than a line
        // drawing, and deliberately so: it is the only tool whose whole subject
        // is softness. Do not "tidy" it into outlined rings again.
        { id: 'blur', label: 'Blur', btn: 'blurToolBtn',
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              + 'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
              + '<circle cx="12" cy="12" r="9.2" fill="currentColor" stroke="none" opacity=".13"/>'
              + '<circle cx="12" cy="12" r="6.6" fill="currentColor" stroke="none" opacity=".22"/>'
              + '<circle cx="12" cy="12" r="4.2" fill="currentColor" stroke="none" opacity=".45"/>'
              + '<circle cx="12" cy="12" r="2.2" fill="currentColor" stroke="none"/></svg>' },
        // A TIPPED CAN POURING, WITH ONE DROP -- Lucide's `paint-bucket`, at the
        // set's scale and stroke.
        //
        // This slot took three hand-drawn versions before this one: a plain
        // drop, a squarish bucket, and a can traced from the owner's reference
        // with a wire handle. The traced one was the closest and still wrong --
        // its body read as a tilted diamond and the open arc of its handle read
        // as a break in the outline rather than as a wire.
        //
        // WHAT THE HAND-DRAWN ONES ALL MISSED is not shape, it is company. The
        // four icons in this tray that were never complained about -- Shape,
        // Select, Liquify, Stamps -- are Lucide, and an improvised icon beside a
        // professionally drawn set reads as improvised no matter how carefully
        // it is measured. Matching the SPEC (box, stroke, area band) is not the
        // same as matching the HAND.
        { id: 'fill', label: 'Fill', btn: 'fillToolBtn',
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              + 'stroke-width="2.27" stroke-linecap="round" stroke-linejoin="round">'
              + '<g transform="translate(12 12) scale(0.88) translate(-12 -12)">'
              + '<path d="M11 7 6 2"/>'
              + '<path d="M18.992 12H2.041"/>'
              + '<path d="M21.145 18.38A3.34 3.34 0 0 1 20 16.5a3.3 3.3 0 0 1-1.145 1.88'
              + 'c-.575.46-.855 1.02-.855 1.595A2 2 0 0 0 20 22a2 2 0 0 0 2-2.025'
              + 'c0-.58-.285-1.13-.855-1.595"/>'
              + '<path d="m8.5 4.5 2.148-2.148a1.205 1.205 0 0 1 1.704 0l7.296 7.296'
              + 'a1.205 1.205 0 0 1 0 1.704l-7.592 7.592a3.615 3.615 0 0 1-5.112 0'
              + 'l-3.888-3.888a3.615 3.615 0 0 1 0-5.112L5.67 7.33"/></g></svg>' },
        { id: 'stamp', label: 'Stamps', btn: 'stampToolBtn',
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              + 'stroke-width="2.27" stroke-linecap="round" stroke-linejoin="round">'
              + '<g transform="translate(12 12) scale(0.88) translate(-12 -12)">'
              + '<path d="M14 13V8.5C14 7 15 7 15 5a3 3 0 0 0-6 0c0 2 1 2 1 3.5V13"/>'
              + '<path d="M20 15.5a2.5 2.5 0 0 0-2.5-2.5h-11A2.5 2.5 0 0 0 4 15.5V17'
              + 'a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1z"/>'
              + '<path d="M5 22h14"/></g></svg>' },
        { id: 'artmove', label: 'Artwork', btn: 'artmoveToolBtn',
          icon: '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
              + 'stroke-width="2" stroke-linecap="round" stroke-linejoin="round">'
              + '<path d="M12 4v16M4 12h16M12 4l-2.5 2.5M12 4l2.5 2.5'
              + 'M12 20l-2.5-2.5M12 20l2.5-2.5M4 12l2.5-2.5M4 12l2.5 2.5'
              + 'M20 12l-2.5-2.5M20 12l-2.5 2.5"/></svg>' },
      ],
      currentTool: () => flipTool,
      slider: document.getElementById('toolSlider'),
      setTool: shelfSetTool,
      closeTray: () => { if (_flipDrawerCtl) _flipDrawerCtl.open(null); },
    })
  : null;
window.SkriblFlipTools = toolShelf;

/* Pen / eraser toggle — the Pad's segmented control with the sliding accent pill. */
function activeToolBtn(){
  // Was a three-way ternary over hard-coded ids. Reads the registry now, so a
  // registered tool gets its highlight without touching this function.
  return (toolShelf && toolShelf.btnFor(flipTool)) || document.getElementById('penToolBtn');
}
/* Delegates to lib/toolshelf.js. The body moved there because Pad computed the
   SAME thing, having independently fixed the same two bugs — a two-button
   assumption and a double subtraction of the group's offsetLeft. Kept as a named
   function because six call sites read better than six `toolShelf &&` guards. */
function positionToolSlider(){
  if (toolShelf) toolShelf.placeSlider();
}
// One call at init was not enough on a phone, where the bar is often laid out
// later; a keeper here re-placed the pill on every resize. The first
// placeSlider() hands the group to lib/segslider.js, which watches it (resize,
// orientation, fonts, the selected class) like every other pill -- as on Pad.
function setTool(t){
  // Was `(t === 'eraser' || t === 'shape') ? t : 'pen'`, which is a hard-coded
  // roster: a registered tool fell through to the pen and the tray looked
  // broken. The registry decides now, and the fallback still lands on the pen,
  // so an unknown id is a no-op rather than an undefined tool.
  const _revealWas = (flipTool === 'reveal');
  flipTool = (toolShelf && toolShelf.has(t)) ? t : 'pen';
  erasing = (flipTool === 'eraser');
  // Leaving Select drops the selection: an invisible selection that a later
  // drag would move is worse than making the user re-pick.
  if(flipTool !== 'select') selClear();
  // Artwork IS the move mode (v226). Entering and leaving it through the shelf
  // rather than through a page-bar toggle is the whole of the reclassification
  // — setMoveMode still owns what the mode does. The moveMode checks guard
  // against re-entering a mode already running, which would re-capture the
  // origin mid-drag and lose the offset the user had built up.
  if(flipTool === 'artmove'){ if(!moveMode) setMoveMode(true); }
  else if(moveMode) setMoveMode(false);
  // Records the MRU, re-syncs the shelf and repaints the tray's pressed state.
  if (toolShelf) toolShelf.noteUse(flipTool);
  const active = activeToolBtn();
  document.querySelectorAll('.tool-btn').forEach(b => b.classList.toggle('active', b === active));
  positionToolSlider();
  // moveMode owns the cursor while it is running. This line used to be an
  // unconditional 'none' for the custom brush cursor, which clobbered the grab
  // cursor setMoveMode had set moments earlier in this same function once
  // Artwork became a tool — the mode was live and the canvas did not say so.
  // Fill is a TAP, so it wants a pointer rather than the custom brush ring —
  // 'none' hides the system cursor for a brush ring that fill never draws,
  // which left the canvas with no cursor at all under this tool.
  // THE SHELF IS THE STAMP TOOL'S UI, not a popover that happens to open near
  // it. Without an armed stamp the tool does nothing at all, so "which stamp is
  // loaded" has to stay on screen for as long as the tool is selected — and
  // deriving that from flipTool here, rather than toggling it at whichever call
  // site the user came through, is what makes a fourth route impossible to
  // forget. (The shape picker is toggled at a call site and that is exactly how
  // it went missing when the tray arrived; it is left as it is because its own
  // routing is settled, not because this is the same problem twice.)
  const _sp = document.getElementById('stampPop');
  if(_sp){ _sp.hidden = (flipTool !== 'stamp'); if(!_sp.hidden) syncStampPop(); }
  // Fill and Stamp are both TAPS and neither draws a brush ring, so 'none'
  // would leave the canvas with no cursor at all under them.
  pad.style.cursor = moveMode ? 'grab'
    : ((flipTool === 'fill' || flipTool === 'stamp') ? 'crosshair' : 'none');
  if(typeof eraserCursor!=='undefined' && !erasing && flipTool !== 'reveal') eraserCursor.style.display='none';
  if(typeof brushCursor!=='undefined' && erasing) brushCursor.style.display='none';
  // Each ring belongs to one tool; leaving a tool must take its ring with it,
  // or the last one drawn hangs around over the canvas until the next move.
  if(typeof liquifyCursor!=='undefined' && !REACH_TOOLS.has(flipTool)) liquifyCursor.style.display='none';
  syncReachRow();
  if(picking) setPicking(false);
  // Reveal shows the page before while it is held (paintUnder): taking it up
  // or putting it down with the onion skin off brings the ghost or takes it.
  if(_revealWas !== (flipTool === 'reveal') && !onion && !playing && idx > 0) render();
}
// Shared with Pad via lib/recentcolors.js. A colour picked here leaves the
// drawer open, as the Pad's does (the owner's "All yes", Dec 17: the drawer
// stays open while you draw). It closed it, from when Flip's colours were a
// popover over the canvas; the drawer is beside or below the drawing now.
let _recent = null;
function _initRecent(){
  if(_recent || !window.SkriblRecentColors) return;
  _recent = window.SkriblRecentColors.create({
    wrap: recentColorsEl,
    row: recentRow,
    onPick: hex => { setColor(hex); },
    onChange: list => { recentColors = list; },
  });
}
function addRecent(hex){ _initRecent(); if(_recent) _recent.add(hex); }
function renderRecent(){ _initRecent(); if(_recent) _recent.render(); }
// preset dots — inserted before the static custom picker + eyedropper (Pad order)
if(window.SkriblPalette) window.SkriblPalette.mount(colorGroup, { before: customWrap,
  onPick:(hex)=>{ setColor(hex); } });
// custom color picker (static markup)
// --custom-color + has-color, never an inline background: the CSS keeps the
// rainbow as a ring so the swatch still reads as the picker (Pad matches).
customInput.addEventListener('input',e=>{
  customBtn.style.setProperty('--custom-color', e.target.value);
  customBtn.classList.add('has-color');
  setColor(e.target.value);
});
customInput.addEventListener('change',e=>{ addRecent(e.target.value); });

// eyedropper — click to arm (the lens lands on the drawing), then pick with it
// Shared with Pad via lib/eyedropper.js — the arming, the cursor, Escape and
// the one-shot semantics. Reading the pixel stays here: the two surfaces
// genuinely differ on context, DPR and what a transparent pixel means.
let _eyedropper = null;
function _initEyedropper(){
  if(_eyedropper || !window.SkriblEyedropper) return;
  _eyedropper = window.SkriblEyedropper.create({
    button: eyedropperBtn,
    surface: pad,
    idleCursor: 'none',
    onArm: () => hideCursors(),
    // Beyond tracking the armed flag: the draw popout covers nearly the whole
    // canvas on a phone, so while armed it is VEILED — visibility only, never
    // the drawer state machine, whose onClose hook would disarm the pick it
    // is making room for. It reappears the moment picking ends, picked or
    // not: a pick leaves the drawer open (the owner's "All yes", Dec 17).
    onChange: v => { picking = v;
                     if (window.SkriblDrawerDetent) window.SkriblDrawerDetent.veil(drawPanel, v);
                     else drawPanel.classList.toggle('eyedropper-veiled', v); },
    // Lens wiring: magnifies and reads the same composited artwork
    // sampleColorAt reads — onion skin and guides stay invisible to it.
    getPoint: ev => pos(ev),
    artwork: () => paintArtwork(),
    dpr: () => RS,                 // the artwork is made at the pad's own ratio
    bg: () => bgColor,
    current: () => color,          // the lens ring's bottom half
    focusHome: () => document.getElementById('penToolBtn'),
    onPick: hex => { setColor(hex); addRecent(hex); },
  });
}
function setPicking(v){ _initEyedropper(); if(_eyedropper){ v ? (!picking && _eyedropper.toggle()) : _eyedropper.disarm(); } }
function sampleColorAt(e){
  // Reads the ARTWORK, never the pad. The pad carries onion skin and motion
  // guides, and sampling those returned colours that exist nowhere in the
  // drawing — a ghost of the previous page, or the guide's own violet.
  try{
    const art = paintArtwork();
    const p=pos(e); const dx=Math.round(p.x*RS), dy=Math.round(p.y*RS);
    const d=art.getContext('2d').getImageData(dx,dy,1,1).data;
    const hex = d[3] < 10 ? bgColor
      : '#'+[d[0],d[1],d[2]].map(v=>v.toString(16).padStart(2,'0')).join('');
    setColor(hex); addRecent(hex);
  }catch(_){ }
  setPicking(false);   // the drawer stays open, as after the lens's pick
}
_initEyedropper();   // the lib binds the button's own click handler

/* RECOLOR (lib/recolor.js, shared with the Pad): a line already drawn takes
   the pen's colour. The lib owns the mode, the bar in the dock's row and the
   colour running along the line; what a change does to a page is Flip's: one
   step of undo a gesture, through the before/after page entry the Select
   bar's actions use (selCommitFrame), and the page let go of any recipe it was
   generated from (rcDetach). Flip has no clock inside a page, so nothing more
   is kept: the page simply shows its lines in their colours. */
if(window.SkriblRecolor){
  _recolor = window.SkriblRecolor.create({
    button: document.getElementById('recolorBtn'),
    dock: document.querySelector('.flip-tools'),
    surface: pad,
    color: () => color,
    lines: () => ({ pts: frame().strokes, groups: frame().strokeGroups }),
    point: ev => pos(ev),
    unit: () => RS,
    art: () => paintArtwork(),
    begin: () => { _rcBefore = { idx: idx, snap: selFrameSnap() }; },
    apply: (g0, g1, hex, at) => {
      const f = frame(), pts = f.strokes, groups = f.strokeGroups;
      let a = 0, changed = false;
      for(let g = 0; g < g0; g++) a += groups[g];
      for(let g = g0; g <= g1; g++){
        const z = a + groups[g];
        if(selRecolorLine(pts, a, z, hex)) changed = true;
        a = z;
      }
      if(changed) rcDetach(f);
      return changed;
    },
    repaint: () => render(),
    end: () => {
      const b = _rcBefore; _rcBefore = null;
      if(b && b.idx === idx) selCommitFrame(b.snap, 'Recolor');
    },
    undoButton: document.getElementById('undo'),
    redoButton: document.getElementById('redo'),
    openColors: () => _flipDrawerCtl.open('draw'),
    closeColors: () => closePop(),
    colorsOpen: () => _flipDrawerCtl.isOpen('draw'),
    focusHome: () => document.getElementById('penToolBtn'),
    // On: the drawer goes, a colour pick gives way and the pen is the tool
    // (Done goes back to it); the rings step aside for the system cursor.
    // Off: the pen's cursor comes back with setTool.
    onChange: on => {
      if(on){
        if(picking) setPicking(false);
        if(flipTool !== 'pen') setTool('pen');
        closePop();
        hideCursors();
      } else {
        setTool(flipTool);
      }
    },
  });
}

const photoPanel=document.getElementById('photoPanel'), musicPanel=document.getElementById('musicPanel');
const mediaOpenBtn=document.getElementById('mediaOpenBtn');
// The exclusive-open machine is lib/drawers.js (shared with Pad); Flip keeps
// its hooks — eyedropper cancel on draw close, syncMediaUI on media open, the
// two slider re-positioners — and its reveal. The old openPop/closePop/
// openPhoto/openMusic/hidePhoto/hideMusic/closeMediaDrawers octet collapses to
// wrappers so every existing call site reads unchanged.
const _flipDrawerCtl = skriblDrawers({
  panels: {
    // The pen opens the draw drawer now (tap it again), as on the Pad: the
    // colour ring is gone. Photo and Music share the one Media button, and
    // lib/mediatabs.js keeps the Photo | Music strip in step (syncMediaTabs).
    draw:  { panel: drawPanel, button: document.getElementById('penToolBtn'), openClass: 'drawer-open',
             onOpen(){},
             onClose(){ if(picking) setPicking(false); } },
    photo: { panel: photoPanel, button: mediaOpenBtn, openClass: 'open', aria: true,
             onOpen(){ syncMediaTabs('photo'); syncMediaUI(); },
             onClose(){ syncMediaTabs(null); } },
    music: { panel: musicPanel, button: mediaOpenBtn, openClass: 'open', aria: true,
             onOpen(){ syncMediaTabs('music'); syncMediaUI(); }, onClose(){ syncMediaTabs(null); } },
    // Text is a drawer too, as on the Pad (lib/textwrite.js): another drawer
    // opening closes it, and the words with it.
    text:  { panel: document.getElementById('txSheet'), onClose(){ if(window.SkriblText) window.SkriblText.closed(); } },
    // The tray joins the drawer set so it is mutually exclusive with colour,
    // photo and music — opening it closes them, and vice versa. Rebuilt on
    // every open; see toolShelf.buildTray().
    tools: { panel: toolTray, button: toolMoreBtn, openClass: 'open', aria: true,
             onOpen(){ if(toolShelf){ toolShelf.buildTray(); toolShelf.sync(); }
                       // buildTray() empties the tray: the size row goes back under the cells.
                       if(reachRow){ toolTray.appendChild(reachRow); syncReachRow(); } } }
  },
  reveal(open, name){
    // Everything closed: back to the top, as the Pad has always done. Flip
    // returned here without scrolling, so a page scrolled to show a drawer
    // stayed scrolled after it closed -- the header off the top of a phone.
    // Smooth, as the Pad's is: 'auto' jumped the whole screen in one frame
    // (motion survey). Reduced motion keeps the jump, as the Pad does.
    if(!open){
      const rm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      window.scrollTo({ top: 0, behavior: rm ? 'auto' : 'smooth' }); return;
    }
    // The tray is anchored above the toolbar, not docked below it in flow, so
    // scrolling it into view would drag the canvas off screen to reveal a panel
    // that was already fully visible.
    if(name === 'tools') return;
    // The drawer's END on screen, as the Pad's: lib/drawerdetent.js
    // revealPanelEnd, the computed scroll the Pad moved to because
    // scrollIntoView proved unreliable on the owner's iPhone. It was
    // block:'end' here ('nearest' scrolls the minimum, which on a phone left
    // the swatches and the eyedropper sliced by the bottom edge, under
    // Safari's toolbar), which took a drawer taller than the screen up under
    // the header to show its end: the music drawer with More open opened at
    // its foot. Now the tools stay under the header, and such a drawer opens
    // at its top. Reduced motion jumps, as the Pad's does. The timeline
    // paints itself once the drawer gives it a size (lib/musictimeline.js).
    const b = (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) ? 'auto' : 'smooth';
    if(window.SkriblDrawerDetent) window.SkriblDrawerDetent.revealPanelEnd(open, b, document.querySelector('.flip-tools'));
    else requestAnimationFrame(()=>{ try{ open.scrollIntoView({behavior:b, block:'end'}); }catch(_){ open.scrollIntoView(); } });
  }
});
// On a desk, a drawer beside the drawing; the stage, the page strip and the
// dock slide (lib/drawers.js side), as the Pad's stage and dock do.
// Where the drawing doesn't fit beside a drawer it gets a little smaller (the
// room off .flip-stage's padding, which fitPad takes off the room it has).
// THE PAGE STRIP STAYS UNDER THE DRAWING (the owner, Dec 10: "I would like to
// go back to the slides not being under that column", taking back Nov 26's
// strip under the drawer): it slides with the drawing and ends clear of the
// drawer's column, and the drawer beside runs the window's height, scrolling
// far less; where there is no room for that (a phone held sideways), it runs
// under the drawer as before, whole (lib/drawers.js sideFit and clearApply;
// DECISIONS.md, "Flip's page strip under the drawing again").
_flipDrawerCtl.side({ canvas: 'pad', move: '.flip-stage, .strip-wrap, .flip-tools', row: '.flip-stage',
                      glide: '.flip-wrap', over: '.tune-shell', fit: () => fitPad(), clear: '.strip-wrap' });
// ...and the tabs down a computer's side, a press each for its drawers, as the Pad's (lib/sidetabs.js).
if(window.SkriblSideTabs) window.SkriblSideTabs.attach({ ctl: _flipDrawerCtl });
// Only the wrappers with live callers survive the collapse: closePop for the
// swatch/eyedropper pick handlers, hidePhoto/hideMusic for the outside-click
// dismisser below. openPop/openPhoto/openMusic/closeMediaDrawers/refitDrawer
// had no remaining callers once the buttons went through toggle().
function closePop(){ if(_flipDrawerCtl.isOpen('draw')) _flipDrawerCtl.open(null); }
// The draw popout's half detent (phones) — twin of Pad's attach; the lib is
// shared, the close hand-off is this surface's own machine.
if (window.SkriblDrawerDetent) {
  window.SkriblDrawerDetent.attach(drawPanel, { close: () => closePop(), dock: document.querySelector('.flip-tools') });
}
// The drawer's four tiles (Brush, Size, Feel, Eraser), shared with the Pad via lib/drawtiles.js.
if (window.SkriblDrawTiles) window.SkriblDrawTiles.attach(drawPanel);
function hidePhoto(){ if(_flipDrawerCtl.isOpen('photo')) _flipDrawerCtl.open(null); }
function hideMusic(){ if(_flipDrawerCtl.isOpen('music')) _flipDrawerCtl.open(null); }
// Media and its Photo | Music tabs: lib/mediatabs.js, shared with the Pad.
// `var` so the drawer hooks above read null, not a TDZ throw, if they fire first.
var _mediaTabs = window.SkriblMediaTabs ? window.SkriblMediaTabs.attach({
  ctl: _flipDrawerCtl, button: mediaOpenBtn, strip: 'mediaTabs',
  dot: 'mediaTabDot', sources: ['photoTabDot', 'musicTabDot']
}) : null;
function syncMediaTabs(name){ if(_mediaTabs) _mediaTabs.sync(name); }
if (toolMoreBtn) toolMoreBtn.addEventListener('click',e=>{ e.stopPropagation(); _flipDrawerCtl.toggle('tools'); });
function hideToolTray(){ if(_flipDrawerCtl.isOpen('tools')) _flipDrawerCtl.open(null); }
// Where the press began, for the tap-away below.
let _pressAt=null;
document.addEventListener('pointerdown',e=>{ _pressAt=e.target; },true);
document.addEventListener('click',e=>{ const t=e.target;
  // WHERE THE PRESS BEGAN COUNTS AS WHERE IT IS. A loop's end dragged in the
  // music drawer and let go past its edge (a mouse overshoots) clicks what
  // the two share, which read as a tap away and closed the drawer under the
  // drag; the Pad's stays. Only for a click a press made (a key's or a
  // script's has no press, and its own target says where it is).
  const p=e.detail>0 && _pressAt && _pressAt.closest ? _pressAt : null;
  const at=(s)=>!!(t.closest(s) || (p && p.closest(s)));
  // The file inputs (#imageInput/#musicInput/#draftInput) live at the PAGE
  // ROOT on Flip, outside the drawer panels (the shared drawer partials omit
  // them for Flip and this template supplies its own). When the OS file dialog
  // returns, the browser can dispatch click/focus on that input — a target
  // that is neither inside the panel nor the button, so this handler read it
  // as "clicked outside" and slammed the drawer shut the instant a file was
  // chosen. Pad never hit this: its inputs sit INSIDE the drawer partial.
  // (v206) Ignore the file inputs here.
  if(at('input[type=file]')) return;
  // Nor a click on something the click itself took away: the chip's Undo
  // writes the chip again (its Redo), so the button tapped has left the page
  // by the time the click reaches here, and it closed the drawer it answered.
  if(!t.isConnected) return;
  // Nor is the chip's button (chip(), New Skribl's Undo and the music
  // drawer's when the loop's end sets the beat): it answers what was just
  // done, and Undo closed the drawer it was undoing in.
  if(at('#flipChip')) return;
  // Play and Stop are not a tap away, and nothing is while a Flip plays: an
  // open drawer RESTS then and wakes at Stop, as the Pad's does (flip.css; the
  // owner, "all yes"). Its taps pass through it to the page, which this would
  // read as a tap away and close it -- the drawer was meant to do nothing.
  if(playing || at('#play')) return;
  // A DRAWER IS NO TAP AWAY (the owner's "All yes", Dec 17, to "The drawer
  // stays open while you draw"): Pen, Photo and Music stay open until put
  // away (their buttons again, the tab beside the drawing, the grey bar on a
  // phone), as the Pad's always did. A tap on the drawing, a page, Undo or a
  // colour put the draw drawer away here, so a colour changed between lines
  // meant opening it again each time. Only the tools tray, which floats over
  // the dock, still goes on a tap away; the returns above are kept for it.
  if(toolTray && !toolTray.hidden && !at('#toolTray') && !at('#toolMoreBtn')) hideToolTray();
});
// Escape closes the tray. The drawers stay open until put away (above); the
// tray floats over the canvas, so the key that closes every other overlay
// should close it too.
document.addEventListener('keydown', e => { if(e.key === 'Escape') hideToolTray(); });

/* THE SIZE ROW, under the tools in the tray: how far Liquify, Smudge and Blur
   reach, each its own (reachFor). A card on each tool's button was mocked
   beside it; the owner took the tray, because three tools want a size: "it
   would make sense to have it in that menu if we are going to have a size
   slider for other choices too, like liquify, smudge, etc". It shows only
   while one of the three is the tool, and is named for it, so it always says
   whose size it is. The number is the ring's width on the canvas. Children
   are read off the row here, not held in consts: setTool() calls this during
   init, before a const below this line would exist. */
function syncReachRow(){
  if(!reachRow) return;
  const on = REACH_TOOLS.has(flipTool);
  reachRow.hidden = !on;
  if(!on) return;
  const name = (toolShelf && toolShelf.labelFor(flipTool)) || flipTool;
  const inp = reachRow.querySelector('input');
  reachRow.querySelector('label').textContent = name + ' size';
  inp.setAttribute('aria-label', name + ' size');
  inp.value = String(reachFor(flipTool) * 2);
  paintReachRow();
}
function paintReachRow(){
  const inp = reachRow.querySelector('input'), v = +inp.value;
  inp.style.setProperty('--slider-fill', ((v - +inp.min) / (+inp.max - +inp.min) * 100) + '%');
  reachRow.querySelector('output').textContent = v + 'px';
}
/* THE RING, WHILE THE SIZE MOVES. A finger is its own cursor, so a phone never
   shows the ring and the slider alone would ask for a size it cannot show.
   While the slider is held, and a moment after, the ring stands at its true
   size in the middle of the canvas still in view above the tray. `var`: the
   pointer's own ring (moveLiquifyCursor, far above) clears the timer. */
var _reachHeld = false, _reachTimer = 0;
function reachPreview(){
  if(!REACH_TOOLS.has(flipTool)) return;
  const w = liquifyCursor.parentNode.getBoundingClientRect(), p = pad.getBoundingClientRect();
  const floor = Math.min(w.bottom, innerHeight, (toolTray && !toolTray.hidden) ? toolTray.getBoundingClientRect().top : Infinity);
  const top = Math.max(w.top, 0);
  const cx = (Math.max(w.left, 0) + Math.min(w.right, innerWidth)) / 2;
  const cy = floor > top ? (top + floor) / 2 : (w.top + w.bottom) / 2;
  const sz = reachFor(flipTool) * 2 * (p.width / CW);
  liquifyCursor.style.width = sz + 'px'; liquifyCursor.style.height = sz + 'px';
  liquifyCursor.style.transform =
    'translate3d(' + (cx - w.left) + 'px,' + (cy - w.top) + 'px,0) translate(-50%,-50%)';
  liquifyCursor.style.display = 'block';
  clearTimeout(_reachTimer);
  if(!_reachHeld) _reachTimer = setTimeout(reachPreviewEnd, 900);
}
function reachPreviewEnd(){
  clearTimeout(_reachTimer); _reachHeld = false;
  liquifyCursor.style.display = 'none';
}
function reachPreviewLet(){
  if(!_reachHeld) return;
  _reachHeld = false;
  clearTimeout(_reachTimer); _reachTimer = setTimeout(reachPreviewEnd, 700);
}
if(reachRow){
  const inp = reachRow.querySelector('input');
  inp.addEventListener('input', ()=>{
    if(!REACH_TOOLS.has(flipTool)) return;
    reachOwn[flipTool] = (+inp.value) / 2;
    paintReachRow(); reachPreview();
  });
  inp.addEventListener('pointerdown', ()=>{ _reachHeld = true; reachPreview(); });
  window.addEventListener('pointerup', reachPreviewLet);
  window.addEventListener('pointercancel', reachPreviewLet);
}
// First paint: with three tools this only hides the chevron, which the template
// already ships hidden. It is here so the shelf is correct from the registry
// rather than from the markup happening to agree with it.
if (toolShelf) toolShelf.sync();
renderRecent(); setColor(color);
const sizeEl=document.getElementById('size'), sizeVal=document.getElementById('sizeVal'), brushDot=document.getElementById('brushSizeDot');
// The pen button is the stroke it will make (lib/penswoosh.js wire(), shared
// with the Pad): repainted on any change in the draw drawer or the bar, and
// dragged sideways it moves the size range above.
var _swooshRepaint = (window.SkriblPenSwoosh && window.SkriblPenSwoosh.wire)
  ? window.SkriblPenSwoosh.wire({ canvas:'penSwoosh', button:'penToolBtn', range:sizeEl, scope:'#drawPanel, .flip-tools',
      state:()=>({ brush: window.SkriblBrush ? window.SkriblBrush.name() : 'pen',
                   size: size, color: color, opacity: strokeOpacity, bg: bgColor }) })
  : null;
function paintPenSwoosh(){
  if(_swooshRepaint) _swooshRepaint();
  // Every pen colour change comes through here: the Recolor bar's colour and
  // the Select bar's Color glyph follow it (lib/recolor.js).
  if(_recolor) _recolor.sync();
  syncSelColor();
}
function sizeFill(){ const min=+sizeEl.min,max=+sizeEl.max; sizeEl.style.setProperty('--slider-fill', ((sizeEl.value-min)/(max-min)*100)+'%');
  sizeVal.textContent=sizeEl.value+'px';
  const d=Math.min(+sizeEl.value,26); if(brushDot){ brushDot.style.width=d+'px'; brushDot.style.height=d+'px'; } }
sizeEl.addEventListener('input',()=>{ size=+sizeEl.value; sizeFill(); });

/* ---- opacity: rides inside the per-stroke color as rgba() (Pad parity) ---- */
function penColorFor(hex){
  // Brush presets shape opacity here, exactly as on Pad, so every caller that
  // already asks for the pen colour picks the brush up.
  if(window.SkriblBrush && SkriblBrush.name() !== 'pen') return SkriblBrush.colorFor(hex, strokeOpacity);
  if(strokeOpacity>=1) return hex;                 // 100% keeps the plain hex
  const h=(hex||'#ffffff').replace('#',''); const r=parseInt(h.slice(0,2),16),g=parseInt(h.slice(2,4),16),b=parseInt(h.slice(4,6),16);
  return 'rgba('+r+', '+g+', '+b+', '+strokeOpacity+')';
}
const opacitySlider=document.getElementById('opacitySlider'), opacityVal=document.getElementById('opacityVal');
function opacityFill(){ const v=+opacitySlider.value; opacitySlider.style.setProperty('--slider-fill', ((v-10)/90*100)+'%'); opacityVal.textContent=v+'%'; }
opacitySlider.addEventListener('input',()=>{ strokeOpacity=(+opacitySlider.value)/100; opacityFill(); });
opacityFill();

/* ---- background: painted into the canvas backdrop; the eraser reveals it ---- */
const bgGroup=document.getElementById('bgGroup');
const customBgInput=document.getElementById('customBgInput'), customBgBtn=document.getElementById('customBgBtn');
function applyBg(){ pad.style.backgroundColor = bgColor; document.querySelector('.flip-wrap').style.setProperty('--paper', bgColor); pad.style.backgroundImage = 'none'; markLightGround(); render(); layGrainOver(); refreshAllThumbs(); paintPenSwoosh(); }
// The header has no card at rest; its ground returns while the drawing is
// under it (lib/headerglass.js).
if (window.SkriblHeaderGlass) window.SkriblHeaderGlass.wire(document.querySelector('.header'), pad);

// A light canvas takes dark on-canvas ink -- the empty-page hint and the grid
// (styles.css .light-bg), and the onion's tints (ONION_TINTS_LIGHT) -- by the
// Pad's own test (app.js markGround).
function groundIsLight(){
  const hex = (bgColor || '#0d0f14').replace('#', '');
  if(hex.length < 6) return null;
  const r = parseInt(hex.slice(0,2),16), g = parseInt(hex.slice(2,4),16), b = parseInt(hex.slice(4,6),16);
  return (0.2126*r + 0.7152*g + 0.0722*b) / 255 > 0.6;
}
function markLightGround(){
  const zl = document.getElementById('zoomLayer'); if(!zl) return;
  const light = groundIsLight();
  if(light === null) return;
  zl.classList.toggle('light-bg', light);
  // The pointer rings take their ink from the ground too (flip.css, .light-ground).
  const wrap = document.querySelector('.flip-wrap'); if(wrap) wrap.classList.toggle('light-ground', light);
  // The overlay's own class, not `grid`: that is declared further down, and
  // applyBg runs while the page is still loading.
  if(gridOn()) syncGrid();
}
function setBg(hex, fromCustom){
  if(!/^#[0-9a-f]{6}$/i.test(hex||'')) return;
  bgColor=hex; applyBg();
  let matched=false;
  [...bgGroup.querySelectorAll('.bg-swatch')].forEach(s=>{
    if(s.classList.contains('bg-custom')) return;
    const on = s.dataset.bg && s.dataset.bg.toLowerCase()===hex.toLowerCase();
    s.classList.toggle('active', on); if(on) matched=true;
  });
  customBgBtn.classList.toggle('active', !matched);
  if(fromCustom || !matched){
    customBgBtn.style.setProperty('--custom-color', hex);
    customBgBtn.classList.add('has-color');
  }
  scheduleSave();
}
bgGroup.addEventListener('click',e=>{ const b=e.target.closest('.bg-swatch'); if(!b||b.classList.contains('bg-custom')) return; setBg(b.dataset.bg,false); });
/* THE PAPER'S ROW (lib/grainrow.js, the Pad's): a pick is the Flip's paper,
   every page and its tile repainted on it. setGrain is a paper nobody picked
   (New Skribl, its Undo, the original's under a draw-back). */
function setGrain(id){
  bgGrain = String(id || '');
  if(grainRow) grainRow.show(bgGrain);
  render(); layGrainOver(); refreshAllThumbs();
}
var grainRow = window.SkriblGrainRow ? window.SkriblGrainRow.attach({
  ground: ()=>bgColor,
  pick: (id)=>{ bgGrain = id; render(); layGrainOver(); refreshAllThumbs(); scheduleSave(); }
}) : null;
if(grainRow) grainRow.show(bgGrain);   // a draft restored before the row was made
customBgInput.addEventListener('input',e=>{ setBg(e.target.value,true); });
// A Flip with nothing on any page follows the theme while it is still blank
// (lib/canvasground.js), as the Pad's canvas does, and is on Watercolor's Paper
// while that brush is in the hand.
if(window.SkriblCanvasGround) window.SkriblCanvasGround.follow({
  ground: ()=>bgColor,
  // ...and never while drawing back, whose paper is hers (lib/drawback.js),
  // nor over words typed and not yet written.
  blank: ()=>!_db && !bgImage && !pendingPhotoMeta && frames.every(f=>!f.strokes || !f.strokes.length)
    && !(window.SkriblText && window.SkriblText.words && window.SkriblText.words()),
  past: ()=>[...redoStack, ...actionLog],   // a clear's backup keeps its own ground (restoreClear)
  set: (hex)=>setBg(hex,false)
});
// Undo and Redo, the buttons and the keys: what comes back is on the ground it
// was on (lib/canvasground.js turned(), as the Pad's say), and a line that goes
// is seen to go, one that comes to come (lib/takeback.js, as the Pad's are).
function groundTurned(from, to, act){
  const come = from[from.length-1], felt = window.SkriblTakeBack && SkriblTakeBack(act === undoStroke ? -1 : 1);
  act();
  if(window.SkriblCanvasGround) window.SkriblCanvasGround.turned(to[to.length-1], come);
  if(felt) felt();
}

/* ---- smoothing: stabilizer strength baked into the captured points (Pad parity) ---- */
const smoothSeg=document.getElementById('smoothSeg');
// Shared with Pad via lib/smoothing.js. Its pill is lib/segslider.js's, as
// every pill is: this surface used to place it itself (positionSmoothSeg).
if(window.SkriblSmoothing){
  window.SkriblSmoothing.create({
    seg: smoothSeg,
    onChange: a => { smoothingAlpha = a; },
  });
}
// Eraser width — same shared module, same one copy of the multiplier.
if(window.SkriblEraser){
  window.SkriblEraser.create({
    seg: document.getElementById('eraserSeg'),
  });
}
if(window.SkriblMirror){ window.SkriblMirror.create({
  seg: document.getElementById('mirrorSeg'),
  onChange: () => { if(typeof render === 'function') render(); } }); }
const _flipShapeSeg = document.getElementById('shapeSeg');
if(_flipShapeSeg && window.SkriblShapes){
  _flipShapeSeg.addEventListener('click', e=>{
    const b = e.target.closest('[data-shape]'); if(!b || !_flipShapeSeg.contains(b)) return;
    const k = b.getAttribute('data-shape');
    // Text is a kind of this picker but not a shape (lib/textwrite.js).
    if(SkriblShapes.KINDS.indexOf(k) === -1 && !(k === 'text' && window.SkriblText)) return;
    shapeKind = k;
    _flipShapeSeg.querySelectorAll('[data-shape]').forEach(x=>{
      const on = x===b; x.classList.toggle('on', on); x.classList.toggle('active', on);
      x.setAttribute('aria-pressed', String(on)); });
    setTool('shape');
    syncShapeKnobs();
    /* CLOSE ON A PICK ONLY WHEN THE PICK LEFT NOTHING TO SET.
       The old rule closed the popover on every pick, so choosing Poly revealed
       Sides and Corners and hid them again in the same click, and the only way
       to reach them was to open the picker a SECOND time. Reported from the
       live demo: "when you push poly it chooses it, but you have to choose it
       again to get the menu". Line and Oval still close, because nothing was
       revealed to stay open for. */
    const pop = document.getElementById('shapePop');
    if(pop && !SkriblShapes.knobs(k).length) pop.hidden = true;
    // Text's sheet comes straight up (lib/textwrite.js start).
    if(k === 'text' && window.SkriblText) window.SkriblText.start();
  });
}

/* TEXT, FLIP'S SIDE. lib/textwrite.js is the tool, shared with the Pad (whose
   side is editor_text.js): the sheet, the lettering, the words as strokes and
   writing them in time. Here is only what Flip knows. The words go on the
   page they were placed on, each stroke its own group as a stamp's are, and
   one Undo takes them all back: the one-action entry a stamp leaves ('fill').
   Their points go into the page as they fall due, the way the pen's do, so a
   repaint mid-word keeps them; each keeps the time it was due, so a page that
   draws itself (Draw on) writes them at the pace they were written. Mirror
   leaves them alone: mirrored words read backwards. */
if(window.SkriblText){
  let _txPage = null, _txT0 = 0, _txN = 0;
  window.SkriblText.attach({
    canvas: pad,
    changed: () => scheduleSave(),
    logical: () => ({ width: CW, height: CH }),
    pen: () => ({ color: penColorFor(color), size: size }),
    paper: () => bgColor,
    begin: () => {
      _txPage = frame(); _txN = 0; _txT0 = performance.now();
      redoStack.length = 0;
      return _txT0;
    },
    draw: (pts, from, to) => {
      for(let i=from;i<=to;i++){
        const p = pts[i];
        _txPage.strokes.push({ x:p.x, y:p.y, color:p.color, size:p.size, t:_txT0 + p.t, erase:false, ...(i===0 ? { start:true } : {}) });
        if(_txPage !== frame()) continue;
        if(i === 0) drawDot(ctx, p.x, p.y, p.color, p.size, false);
        else drawLine(ctx, pts[i-1].x, pts[i-1].y, p.x, p.y, p.color, p.size, false);
      }
    },
    stroke: (pts) => { _txPage.strokeGroups.push(pts.length); _txN++; },
    end: () => {
      const at = frames.indexOf(_txPage);
      if(at >= 0 && _txN) noteAction({ type:'fill', label:'Text', idx: at, groups: _txN });
      _txPage = null;
      render(); flipKeep(); if(at >= 0) refreshThumb(at); updateToolState(); scheduleSave();
    },
    skip: () => {},
    say: (words) => chip(words),
    drawer: (open) => { if(open) _flipDrawerCtl.open('text'); else if(_flipDrawerCtl.isOpen('text')) _flipDrawerCtl.open(null); },
    dock: () => document.querySelector('.flip-tools'),
    active: () => flipTool === 'shape' && shapeKind === 'text',
  });
}

/* WHICH KNOBS APPLY TO WHICH KIND — asked of lib/shapes.js, which holds the
   only copy of that rule. Each row hides rather than greying out: a disabled
   control is still something the eye has to read and dismiss, and this popover
   is small on a phone. */
function syncShapeKnobs(){
  const sidesRow = document.getElementById('shapeSidesRow');
  const radiusRow = document.getElementById('shapeRadiusRow');
  if(sidesRow) sidesRow.hidden = !SkriblShapes.hasKnob(shapeKind, 'sides');
  if(radiusRow) radiusRow.hidden = !SkriblShapes.hasKnob(shapeKind, 'radius');
}

(function shapeKnobs(){
  const sides = document.getElementById('shapeSides');
  const sidesOut = document.getElementById('shapeSidesOut');
  const radius = document.getElementById('shapeRadius');
  const radiusOut = document.getElementById('shapeRadiusOut');
  if(sides){
    sides.value = String(shapeSides);
    if(sidesOut) sidesOut.textContent = String(shapeSides);
    sides.addEventListener('input', () => {
      shapeSides = Math.max(3, Math.min(12, parseInt(sides.value, 10) || 3));
      if(sidesOut) sidesOut.textContent = String(shapeSides);
      // A live rubber band is mid-drag geometry, so redraw it: changing a knob
      // while the rubber band is up should show the new shape, not the old one.
      render();
    });
  }
  if(radius){
    radius.value = String(shapeRadius);
    // "Sharp" at 0: the readout is the card's (lib/shapecard.js).
    const _rt = v => window.SkriblShapeCard ? SkriblShapeCard.radiusText(v) : String(v);
    if(radiusOut) radiusOut.textContent = _rt(shapeRadius);
    radius.addEventListener('input', () => {
      shapeRadius = Math.max(0, parseInt(radius.value, 10) || 0);
      if(radiusOut) radiusOut.textContent = _rt(shapeRadius);
      render();
    });
  }
  syncShapeKnobs();
})();
if(window.SkriblBrush){ window.SkriblBrush.create({ seg: document.getElementById('brushSeg') }); }
// WATERCOLOR, STEP 2 (the owner's "All yes", Dec 16, to the Flip mock): the
// paints where the colours are (lib/paintrow.js, as the Pad's), each page's
// water (lib/flipwater.js), and the paper's buttons on the page you are on.
if(window.SkriblPaintRow) window.SkriblPaintRow.mount();
(function(){
  if(!window.SkriblFlipWater || !window.SkriblWatercolor) return;
  // THE PAINT IS STILL MOVING (lib/wetsign.js; the owner's "All yes", Dec 16):
  // the drop beside Play for the page you are on, and on each wet page's tile
  // as it was left (wetTile); Let it dry in the drawer's paper row.
  _flipWetSign = window.SkriblWetSign ? SkriblWetSign.create({
    button: document.getElementById('wetDrop'), letDry: document.getElementById('wcLetDry'), panel: drawPanel,
    open: () => { if(_flipDrawerCtl.current() !== 'draw') _flipDrawerCtl.open('draw'); }
  }) : null;
  _flipWater = window.SkriblFlipWater.create({
    page: () => frame(), pages: () => frames, size: () => ({ w: CW, h: CH }), paper: () => bgGrain || '', ground: () => bgColor,
    repaint: () => render(), playing: () => playing,
    sign: (s) => { _wetSaid = s; if(_flipWetSign) _flipWetSign.update(s, _wetFits()); const el = _tiles()[idx]; if(el) wetTile(el.querySelector('canvas'), frame()); }
  });
  window.addEventListener('resize', () => { if(_flipWetSign) _flipWetSign.update(_wetSaid, _wetFits()); });
  const moment = (what, deg, lapse) => {
    if(playing || drawing) return;
    const f = frame(), q = _flipWater.moment(f, what, deg, lapse);
    if(!q) return;
    f.strokeGroups.push(1); redoStack.length = 0; invalidateClearUndo();
    render(); refreshThumb(idx); updateToolState(); scheduleSave();
    if(what === 'wet' && _flipWetSign){ _flipWater.sign(); _flipWetSign.tip(); }
  };
  const on = (id, fn) => { const b = document.getElementById(id); if(b) b.addEventListener('click', fn); };
  on('wcWet', () => moment('wet'));
  on('wcDry', () => moment('dry'));
  // LET IT DRY: while the page's paint is wet or damp (the drop says so).
  on('wcLetDry', () => { if(_flipWater.busy()) moment('done', 0, true); });
  on('wcWetness', (e) => {
    const b = e.currentTarget, v = b.getAttribute('aria-pressed') !== 'true';
    b.setAttribute('aria-pressed', String(v)); _flipWater.wetness(v);
  });
  const tilt = document.getElementById('wcTilt'), tv = document.getElementById('wcTiltVal');
  if(tilt){
    const say = () => { if(tv) tv.textContent = +tilt.value ? tilt.value + '°' : 'flat'; };
    tilt.addEventListener('input', () => { say(); tilt.style.setProperty('--slider-fill', (+tilt.value / 60 * 100) + '%'); });
    tilt.addEventListener('change', () => moment('tilt', +tilt.value));
    say(); tilt.style.setProperty('--slider-fill', (+tilt.value / 60 * 100) + '%');
  }
})();
if(window.SkriblPressure){
  window.SkriblPressure.create({ seg: document.getElementById('pressureSeg') });
}
if(window.SkriblStrokeLayers){
  // Flip composites whole strokes on repaint, so the change is invisible until
  // the frame is redrawn — unlike Pad, where the next stroke shows it.
  window.SkriblStrokeLayers.create({
    btn: document.getElementById('strokeLayersBtn'),
    onChange: () => { if(typeof render === 'function') render(); },
  });
}

/* =====================================================================
   "More" menu: background image, music loop, save/load draft, export.
   One background and one music loop per animation (both stored in the
   draft/autosave so they round-trip). Kept self-contained and lean.
   ===================================================================== */

/* Composite a full frame (backdrop + strokes) onto a CW×CH context — used by both
   PNG and WebM export. Same path as the live canvas and thumbnails. */
/* `prog` is how much of a DRAWING page has come due, 0..1. A still page is
 * always painted whole and passes undefined, which reads as 1 — so every
 * existing caller keeps its behaviour without saying anything. */
function drawFrameTo(c, f, prog){
  _flipFile++;
  try{
    drawBackdrop(c);
    drawUnderPage(c, frames.indexOf(f));
    paintRevealed(c, f, prog);
    drawGrainOver(c);
  } finally { _flipFile--; }
}
/* A PAGE FOR A VIDEO: its ink alone, over the page kept under it where there is
 * one, on `c`, bare, at `k` dots to a unit, through that film's own layers
 * ([ink, line], contexts). */
function paintFilmPage(c, f, under, prog, k, layers){
  _flipFile++; _film = { k: k, ink: layers[0], line: layers[1] };
  try{ c.clearRect(0,0,CW,CH); if(under) paintFrame(c, under.strokes); paintRevealed(c, f, prog); }
  finally { _flipFile--; _film = null; }
}
/* The page's own ink, as much as `prog` has revealed, with the dot: the part
 * of drawFrameTo a transparent GIF uses without the backdrop. */
function paintRevealed(c, f, prog){
  const pts = (f && f.strokes) || [];
  /* No prog means a still page and no module means the feature is not
   * available on this load, which by holdtiming.js's fallback rule plays a
   * drawing page as a still one. Everything else asks dueCount(), so the
   * exported file reveals exactly what the three live surfaces reveal. */
  const H = (typeof window !== 'undefined') ? window.SkriblHold : null;
  const still = prog == null || !frameDraw(f) || pts.length < 2 || !H;
  const n = still ? pts.length : H.dueCount(f, prog);
  _flipFile++;   // its paint as it rests, or as far as it has come: never as it was left
  try{
    if(still) paintFrame(c, pts);
    else {
      // ITS PAINT FOLLOWS, worked out exactly to the points shown (a file is
      // the same every time), under the ink, as on screen (renderPartial).
      if(_flipWater) _flipWater.reveal(c, f, n, true);
      _flipRevealing = true;
      try{ paintFrame(c, pts.slice(0, n)); } finally { _flipRevealing = false; }
    }
  } finally { _flipFile--; }
  if(still) return;
  /* AND THE DOT RIDES IT, as on screen (the owner, after v328), drawn by the
   * Pad's own painter (lib/nib.js): after the page, so the page never holds
   * it, and none once the page is whole. c draws in the page's own units. */
  if(n > 0 && n < pts.length && window.SkriblNib) window.SkriblNib.paint(c, pts[n - 1], 1, 1);
}

/* THE EXPORTED FILE HAS TO SHOW WHAT THE PLAYER SHOWS. Both export paths used
 * to tick in base-fps units and repeat a page index once per hold slot, which
 * is right for a still page and freezes a drawing one on its finished state —
 * the three live surfaces would draw it and the downloaded file would not.
 *
 * A unit is still one base-fps slot, so `total`, `totalSec` and the interval
 * arithmetic are all unchanged. What changes is that a drawing page expands
 * into as many units as its OWN duration needs — it is exempt from fps, so
 * that count comes from pageMs, not from a hold — and each carries how far
 * through the page it is. lib/holdtiming.js owns the duration, as everywhere
 * else, so the file and the player cannot disagree about it.
 *
 * SAMPLE THE MILLISECOND TIMELINE; DO NOT RE-DENOMINATE IT IN SLOTS. Unit k
 * is on screen from k*slot to (k+1)*slot, so the progress it carries is that
 * real time over the page's real duration. Deriving it as (k+1)/steps instead
 * stretched the reveal to fit whatever the rounded step count happened to be,
 * which put fps back into a feature defined as exempt from it: a 437ms page
 * exported as 500ms at 6fps and 417ms at 12 and 24 — the same page, three
 * durations, and at 12fps 20ms of the drawing simply never appeared.
 *
 * Whole frames cannot land on an arbitrary millisecond, so the residue is
 * ceil()'d rather than round()'d and the contract is one-sided: an exported
 * drawing page runs at least its true duration and less than one frame period
 * over, at every fps. Rounding could fall short, and a page that ends early is
 * a page whose last strokes are missing from the file. */
/* What an EXPORTED file holds. A file can only replay whole, so a forever
   loop exports the pages before it once and then the stretch repeated until
   the file runs about FOREVER_EXPORT_MS (at least once, at most
   MAX_LOOP_TIMES * 4 passes). A finite plan exports its own slots. Here and
   not in lib/holdtiming.js because only an editor exports: the players load
   that lib, and its bytes are theirs (verify_inline, verify_player_isolation). */
const FOREVER_EXPORT_MS = 10000;
function _exportSlots(p){
  if(!p.forever) return p.slots.slice();
  const out = [], lp = p.loop;
  for(let i = 0; i < lp.from; i++) out.push(i);
  const reps = Math.max(1, Math.min(window.SkriblHold.MAX_LOOP_TIMES * 4,
    Math.ceil((FOREVER_EXPORT_MS - p.introMs) / p.stretchMs)));
  for(let k = 0; k < reps; k++) for(let i = lp.from; i <= lp.to; i++) out.push(i);
  return out;
}
/* THE ORDER AN EXPORT WALKS PAGES IN: a whole-document export follows the
   loop's plan (above); a range export is a range, and ignores the loop. */
function exportPageOrder(fromI, toI){
  if(fromI === 0 && toI === frames.length - 1 && _validLoop())
    return _exportSlots(_loopPlan());
  const o = []; for(let i = fromI; i <= toI; i++) o.push(i); return o;
}
function exportUnits(fromI, toI){
  const out = [], slot = 1000 / fps;
  for(const i of exportPageOrder(fromI, toI)){
    const f = frames[i];
    if(frameDraw(f)){
      const ms = (typeof window !== 'undefined' && window.SkriblHold)
        ? window.SkriblHold.pageMs(f, fps)
        : Math.max(320, Math.min(8000, _spanOf(f)));
      const steps = Math.max(1, Math.ceil(ms / slot));
      for(let k = 0; k < steps; k++) out.push({ i: i, prog: Math.min(1, ((k + 1) * slot) / ms) });
    } else {
      for(let k = 0; k < frameHold(f); k++) out.push({ i: i, prog: 1 });
    }
  }
  return out;
}

/* ---- background image ---- */
const imageInput=document.getElementById('imageInput');
// The image-selection token has to reach THROUGH the Image load. It guarded
// validation and the FileReader, but stopped there — so once A's reader had
// passed, selecting B and having B's Image finish FIRST left bgImageObj (what
// the canvas draws) as A while bgImage and the serialized payload were B.
// Reproduced with A=40x40 and B=120x120: rendered 40, serialized B. Preview and
// posted content disagreeing is worse than either being wrong, because nothing
// on screen says so.
//
// The callback still runs on a superseded load — callers use it to re-render,
// and skipping it would strand whatever the current image is unpainted. Only
// the ASSIGNMENT is guarded.
function loadBgImageObj(cb){
  if(!bgImage){ bgImageObj=null; if(cb)cb(); return; }
  const _seq=imageSelectionSeq;
  const im=new Image();
  im.onload=()=>{ if(_seq===imageSelectionSeq) bgImageObj=im; if(cb)cb(); };
  im.onerror=()=>{ if(_seq===imageSelectionSeq) bgImageObj=null; if(cb)cb(); };
  im.src=bgImage;
}
function redrawAll(){ render(); refreshAllThumbs(); }
// `file`: the photo picked, kept as its bytes. Picked for the record of one the store would not give back, it is that one's (photoPickedFor).
const pickedFor = (m, name) => (m && m.name===name) ? { id: m.id || null } : null;
function setBgImage(dataURL, file){ bgImage=dataURL; photoEnabled=true;
  if(file){ photoBlob = file.type===dataURLType(dataURL) ? file : new Blob([file], { type:dataURLType(dataURL) }); photoBlobFor = dataURL; }
  photoPickedFor = pickedFor(pendingPhotoMeta, imageName); photoFit='cover'; photoOpacity=1; photoBlur=0; photoZoom=1; photoOffX=0.5; photoOffY=0.5; reposMode=false;
  // Re-adding a file the autosave had to drop — restore its saved framing rather
  // than the defaults above. (Keeps the newly picked filename, not the old one.)
  if(pendingPhotoMeta){ const m=pendingPhotoMeta;
    if(m.fit) photoFit=localFit(m.fit);   // accepted ANY string before
    if(typeof m.opacity==='number') photoOpacity=m.opacity;
    if(typeof m.blur==='number') photoBlur=m.blur;
    if(typeof m.zoom==='number') photoZoom=m.zoom;
    if(typeof m.offX==='number') photoOffX=m.offX;
    if(typeof m.offY==='number') photoOffY=m.offY;
    photoEnabled = m.enabled!==false;
    pendingPhotoMeta=null; }
  loadBgImageObj(()=>{ redrawAll(); }); syncMediaUI(); fileCame(); }
function removeBgImage(){ bgImage=null; bgImageObj=null; photoBlob=photoBlobFor=null; imageName=''; reposMode=false; pendingPhotoMeta=null; redrawAll(); syncMediaUI(); scheduleSave(); }
imageInput.addEventListener('change',async e=>{ const file=e.target.files&&e.target.files[0]; e.target.value='';
  const _seq=++imageSelectionSeq; if(!file) return;
  flipReading.image=_seq;
  const _de=await skriblDecodeCheckImage(file);
  if(_seq!==imageSelectionSeq) return;            // superseded or removed mid-decode
  if(_de){ flipReading.image=0; chip(_de); return; }
  imageName=file.name||'';
  // Round 10, #2: the token guard used to stop at the decode await, leaving
  // FileReader unguarded — a slower read could still overwrite a newer choice,
  // or restore an image after removal. Carried through every async stage now.
  const r=new FileReader();
  r.onload=()=>{ if(_seq!==imageSelectionSeq) return; flipReading.image=0; setBgImage(String(r.result), file); };
  r.onerror=()=>{ if(_seq!==imageSelectionSeq) return; flipReading.image=0; chip('That image could not be read.'); };
  r.readAsDataURL(file); });

/* ---- music loop (Pad's music component: waveform, trim, loop detail) ---- */
const musicInput=document.getElementById('musicInput');
function dataURLToArrayBuffer(u){ const b64=(u||'').split(',')[1]||'';
  // The browser's own reader where it has one (Safari 18.2, this box's
  // Chromium): the same bytes in about a third of the loop's time, a song's
  // 28 MB of text at once (the speed fixes, Nov 4). Not fetch(): a data URL
  // that long cost a slower phone's page more than the loop did.
  if (typeof Uint8Array.fromBase64 === 'function') { try { return Uint8Array.fromBase64(b64).buffer; } catch (_) {} }
  const bin=atob(b64); const n=bin.length; const a=new Uint8Array(n); for(let i=0;i<n;i++) a[i]=bin.charCodeAt(i); return a.buffer; }
// Media may arrive as a base64 data URL (inline storage) or as a plain URL
// (object storage). This was the ONLY place either client cracked a data URL
// open structurally, so it is the only place that had to learn the difference —
// everywhere else assigns the value to a src or fetches it, and both forms work
// there unchanged.
function mediaToArrayBuffer(u){
  if (typeof u === 'string' && u.slice(0,5) === 'data:') {
    return Promise.resolve(dataURLToArrayBuffer(u));
  }
  return fetch(u, { credentials: 'same-origin' }).then(r => {
    if (!r.ok) { throw new Error('media fetch failed: ' + r.status); }
    return r.arrayBuffer();
  });
}
// A data URL's own type ('audio/wav' from 'data:audio/wav;base64,...').
function dataURLType(u){ const c=u.indexOf(','), s=u.indexOf(';');
  return u.slice(5, s>0 && s<c ? s : c) || 'application/octet-stream'; }
// The photo's bytes: the file picked, or made once from its text and kept. `again`: they are wanted a second time, and a
// file picked may have been moved or thrown away since; what the page holds of it is its text.
function photoBytes(again){
  if(photoBlob && photoBlobFor===bgImage && !(again && photoBlob instanceof File)) return photoBlob;
  photoBlob=null;
  if(typeof bgImage!=='string' || bgImage.slice(0,5)!=='data:') return null;
  try{ photoBlob=new Blob([dataURLToArrayBuffer(bgImage)], { type:dataURLType(bgImage) }); photoBlobFor=bgImage; }catch(_){ photoBlob=null; }
  return photoBlob;
}
// The song's bytes (musicBlob, where it is declared, says why): the file
// picked, or made once from its text and kept.
function musicBytes(again){
  if(musicBlob && musicBlobFor===musicData && !(again && musicBlob instanceof File)) return musicBlob;
  if(musicBlob && musicBlobFor!==musicData) forgetMusicBytes();   // the song changed under them
  if(typeof musicData!=='string' || musicData.slice(0,5)!=='data:') return null;
  try{ musicBlob=new Blob([dataURLToArrayBuffer(musicData)], { type:dataURLType(musicData) }); musicBlobFor=musicData; }catch(_){ musicBlob=null; }
  return musicBlob;
}
// What the <audio> element plays: the bytes' own address, never the text.
function musicSrc(){
  const b=musicBytes();
  if(!b) return musicData;
  if(!musicBlobUrl){ try{ musicBlobUrl=URL.createObjectURL(b); }catch(_){ return musicData; } }
  return musicBlobUrl;
}
// A song gone or replaced: its bytes, and their address, go with it.
function forgetMusicBytes(){
  if(musicBlobUrl){ try{ URL.revokeObjectURL(musicBlobUrl); }catch(_){} }
  musicBlobUrl=null; musicBlob=null; musicBlobFor=null;
}
// A Blob's bytes as a data URL: a song picked, or back from the store, made
// text for the draft's other readers. Made off the page (lib/songtext.js, the
// speed fixes): FileReader made it here, 0.4 s and more at a slower phone's pace.
function dataURLOf(blob){
  if(window.SkriblSongText) return window.SkriblSongText.of(blob);
  return new Promise((resolve, reject)=>{ const r=new FileReader();
    r.onload=()=>resolve(String(r.result)); r.onerror=()=>reject(r.error||new Error('could not read the song')); r.readAsDataURL(blob); }); }
function decodeForWaveform(){
  // Same race as Pad's, and worse here: this writes audioDuration and the trim
  // window as well as the buffer, so a superseded decode landing last rewrote
  // the loop to the OLD track's length. Reproduced with A=3.00s and B=9.00s:
  // after B landed and then A, everything read 3.00s again.
  const _seq = musicSelectionSeq;
  if(!musicData){ currentAudioBuffer=null; return; }
  try{ if(!audioCtx) audioCtx = new (window.AudioContext||window.webkitAudioContext)(); }catch(_){ return; }
  try{
    // v211 (v210 review F2): retained so shareSkribl can await it — see Pad.
    // The bytes are read off the page (Blob.arrayBuffer), not turned back from
    // the song's text on it (musicBlob says why).
    const bytes=musicBytes();
    window._skriblDecodePending = ((bytes && typeof bytes.arrayBuffer==='function') ? bytes.arrayBuffer() : mediaToArrayBuffer(musicData))
      .then(ab => audioCtx.decodeAudioData(ab)).then(buf=>{
      if(_seq !== musicSelectionSeq) return;      // superseded while decoding
      // A whole song kept small, posted and opened again: the song alone (lib/postedaudio.js).
      const PA=window.SkriblPostedAudio;
      currentAudioBuffer=PA ? PA.opened(buf, { data:musicData, trimStart:trimStart, trimEnd:trimEnd, crossfadeMs:loopCrossfadeMs }) : buf;
      audioDuration=currentAudioBuffer.duration;
      // Default the loop to the FIRST 20s, not the whole file (matches the Pad's
      // loadedmetadata handler and the cap every drag handler enforces). Setting
      // audioDuration here was what made updateTrimUI's 20s default unreachable.
      if(trimEnd==null || trimEnd>audioDuration) trimEnd=Math.min(audioDuration, trimStart+NEW_LOOP_SECONDS);
      // A song just chosen starts on Skribl's pick (lib/musicdrawer.js); a
      // re-added one keeps the loop its autosave had, below.
      const fresh=musicFresh && !pendingMusicMeta; musicFresh=false;
      // Re-adding a track the autosave had to drop — reapply its saved loop.
      if(pendingMusicMeta){ const m=pendingMusicMeta;
        if(typeof m.trimStart==='number') trimStart=Math.max(0, Math.min(m.trimStart, audioDuration));
        if(typeof m.trimEnd==='number')   trimEnd=Math.min(m.trimEnd, audioDuration);
        trimEnd=Math.max(trimStart+0.5, Math.min(trimEnd, audioDuration));
        if(typeof m.crossfadeMs==='number') loopCrossfadeMs=m.crossfadeMs;
        if(m.tempo!==undefined && window.SkriblMusicDrawer) musicTempo=window.SkriblMusicDrawer.tempoFrom(m.tempo);
        loopCutOnSilence = m.cut===true;
        musicEnabled = m.enabled!==false;
        pendingMusicMeta=null;
        if(typeof setCrossfadeUI==='function') setCrossfadeUI(); }
      if(fresh && musicDrawer) musicDrawer.applyPick();
      updateTrimUI(); syncMusicUI(); syncMediaUI();
    // Only the CURRENT decode clears the shared flag — an older completion
    // clearing it tells shareSkribl (line ~2097 awaits this) that nothing is
    // decoding while a newer decode is still in flight.
    }).catch(()=>{}).finally(()=>{ if(_seq===musicSelectionSeq) window._skriblDecodePending=null; });
  }catch(_){}
}
function ensureAudio(){
  if(musicData && !audioEl){
    const el=audioEl=new Audio(musicSrc()); audioEl.loop=false;
    audioEl.addEventListener('loadedmetadata',()=>{ if(audioEl!==el) return;   // taken away, or another chosen, before its length came
      if(!audioDuration && isFinite(audioEl.duration)) audioDuration=audioEl.duration;
      if(trimEnd==null || trimEnd>audioDuration) trimEnd=Math.min(audioDuration, trimStart+NEW_LOOP_SECONDS); updateTrimUI(); syncMusicUI(); });
    audioEl.addEventListener('timeupdate',()=>{ const end=trimEnd!=null?trimEnd:audioDuration;
      if(end && audioEl.currentTime >= end-0.02){ audioEl.currentTime=trimStart; } });
  }
}
// `file`: the song picked, kept as its bytes (musicBlob), retyped from its
// text when the browser gave it no type.
function setMusic(dataURL, file){ if(audioEl){ try{audioEl.pause();}catch(_){}} audioEl=null;
  forgetMusicBytes(); musicData=dataURL;
  if(file){ musicBlob = file.type ? file : new Blob([file], { type:dataURLType(dataURL) }); musicBlobFor = dataURL; }
  musicPickedFor = pickedFor(pendingMusicMeta, musicName);
  musicEnabled=true; trimStart=0; trimEnd=null; audioDuration=0; loopCrossfadeMs=0; musicTempo=null; loopCutOnSilence=true; currentAudioBuffer=null; musicFresh=true;
  resetMusicView();
  ensureAudio(); decodeForWaveform(); syncMediaUI(); fileCame(); }
function removeMusic(){ musicSelectionSeq++; if(typeof stopLoopPreview==='function') stopLoopPreview(); if(audioEl){ try{audioEl.pause();}catch(_){}} audioEl=null;
  forgetMusicBytes(); musicData=null; musicName=''; currentAudioBuffer=null; loopCrossfadeMs=0; musicTempo=null; loopCutOnSilence=false; pendingMusicMeta=null; musicFresh=false;
  if(typeof setCrossfadeUI==='function') setCrossfadeUI();
  syncMediaUI(); scheduleSave(); }
function startMusicNative(offset){ ensureAudio(); if(audioEl){ try{ audioEl.currentTime=trimStart+(offset||0); audioEl.play().catch(()=>{}); }catch(_){}} }
// `offset`: seconds into the loop to begin (Beat's Play from a later page);
// none, the loop's start.
function startMusic(offset){ if(!musicEnabled) return;
  const off = typeof offset === 'number' && offset > 0 ? offset : 0;
  // The silent switch (lib/audiosession.js): Preview Loop held the iOS playback
  // session and Flip it did not, so a phone set to silent played the animation
  // without its music (owner, v315). Every caller is a tap or a key.
  if(musicData && window.SkriblAudioSession) window.SkriblAudioSession.claim();   // only when there is something to hear
  if(startWebAudioLoop(()=>startMusicNative(off), off)) return;   // gapless path; native reachable on async unlock failure
  startMusicNative(off); }
function stopMusic(){ stopWebAudioLoop(); if(audioEl){ try{ audioEl.pause(); }catch(_){}}
  if(!previewingLoop && window.SkriblAudioSession) window.SkriblAudioSession.release(); }
musicInput.addEventListener('change',async e=>{ const file=e.target.files&&e.target.files[0]; e.target.value='';
  const _seq=++musicSelectionSeq; if(!file) return;
  // The type first, as the Pad asks (lib/media_validation.js): a photo named
  // song.mp3 was only refused once a decode of it had failed.
  const _te=window.SkriblMedia.validateAudioFile(file); if(_te){ chip(_te); return; }
  flipReading.music=_seq;
  const _de=await skriblDecodeCheckAudio(file);
  if(_seq!==musicSelectionSeq) return;            // superseded or removed mid-decode
  if(_de){ flipReading.music=0; chip(_de); return; }
  musicName=file.name||'';
  dataURLOf(file).then((text)=>{ if(_seq!==musicSelectionSeq) return; flipReading.music=0; setMusic(text, file); },
    ()=>{ if(_seq!==musicSelectionSeq) return; flipReading.music=0; chip('That audio could not be read.'); }); });

/* ---- gapless + crossfaded loop engine (Web Audio, ported from the Pad) --------
   Plays the trimmed [trimStart,trimEnd] region as an AudioBufferSourceNode with
   loop=true — scheduled on the audio hardware clock, so it's sample-accurate and
   never clicks or drifts. With a crossfade set, the loop's tail is equal-power
   folded over its head so the wrap is two originally-adjacent samples (smooth). */
function buildLoopChannels(buffer, startFrame, frames, xfadeFrames) { return window.SkriblAudioLoop.buildLoopChannels(buffer, startFrame, frames, xfadeFrames); }
const _loopNow = () => ({ currentAudioBuffer: currentAudioBuffer, audioCtx: audioCtx, trimStart: trimStart, trimEnd: trimEnd, loopCrossfadeMs: loopCrossfadeMs, cut: loopCutOnSilence, file: musicData });
function buildLoopAudioBuffer() { return window.SkriblAudioLoop.buildLoopAudioBuffer(_loopNow()); }
// Crop to the loop for posting (same encoder the Pad uses). Post-only — the
// draft keeps the full sample so the loop can still be re-trimmed.
function buildTrimmedLoopWav() { return window.SkriblAudioLoop.buildTrimmedLoopWav(_loopNow()); }
// The engine -- unlock, no source before 'running', the generation counter,
// the hand-off to native <audio> -- is lib/audioloop.js's, shared with Pad and
// the player (v315). Flip's copy lacked Pad's gesture-captured unlock; Pad's
// lacked Flip's stand-down after Stop. The header there has the history.
const _waLoop=window.SkriblAudioLoop.engine({ ctx:()=>audioCtx, build:()=>window.SkriblAudioLoop.loopSource(_loopNow()) });
function stopWebAudioLoop(){ _waLoop.stop(); }
function startWebAudioLoop(onFail, offset){
  if(!audioCtx || !currentAudioBuffer) return false;
  return _waLoop.start(onFail, offset);
}
// Current playback position inside [trimStart,trimEnd], whichever engine is live.
function loopPosition(){
  if(_waLoop.playing() && _waLoop.duration()>0 && audioCtx) return trimStart+_waLoop.elapsed();
  if(audioEl) return audioEl.currentTime;
  return trimStart;
}

/* ---- save / load draft as a .skribl file (same format the Pad reads) ---- */
function saveDraft(){
  // NO RECIPES HERE. This writes the .skribl file the Pad also reads and a
  // person keeps on disk; a recipe in it would be a schema change for every
  // other reader of the format.
  const data=serializeFlip();
  // A plain download, not JSON: iPhone Safari renamed a JSON backup to
  // "name.skribl.json" and showed it instead of saving it (the Pad's saveDraft says more).
  const blob=new Blob([JSON.stringify(data)], { type:'application/octet-stream' });
  const a=document.createElement('a'); a.href=URL.createObjectURL(blob);
  a.download=(window.SkriblName ? window.SkriblName.filename(data.title)
    : 'skribl-flip-'+new Date().toISOString().slice(0,10)+'.skribl');
  document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(a.href), 4000);
  chip('Saved as a file');
}
const draftInput=document.getElementById('draftInput');
function loadDraftFile(file){
  const r=new FileReader();
  r.onload=()=>{ try{
      const d=JSON.parse(String(r.result));
      // WHAT THE FILE IS, ASKED BEFORE ANYTHING IS TOUCHED (lib/savedrafts.js
      // fileKind; the developer audit of Dec 24, its ninth: a list called
      // frames holding anything at all opened as empty pages, over the pages
      // that were there). No rule to ask: refused, never taken on trust.
      const kind = window.SkriblSavedDrafts && SkriblSavedDrafts.fileKind ? SkriblSavedDrafts.fileKind(d) : null;
      if(!d || !Array.isArray(d.frames) || !d.frames.length || kind === null){ chip('Not a valid ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl')); return; }
      // A Pad .skribl (playbackMode 'replay') shares the {frames} container but
      // is a single-canvas replay, not a flipbook; it loaded here as a lone
      // 1-page 'animation' with no error. Refuse it with directions instead.
      if(kind==='pad'){ chip((window.SKRIBL_WORDS || {}).any === 'drawing' ? 'That\u2019s a drawing \u2014 open it in ' + (window.SKRIBL_WORDS || {}).app + ' Pad' : 'That\u2019s a Pad Skribl \u2014 open it in Skribl Pad'); return; }
      // A backup file is not the saved draft that was open: Save makes a new one.
      if(window.SkriblSavedDrafts) SkriblSavedDrafts.forget();
      flipDocGen++;
      if(flipSlot) flipSlot.leave();
      // The two increments the note below describes. They had gone missing
      // while the note stayed (fix review): restored, as described.
      imageSelectionSeq++; musicSelectionSeq++;
      if(audioEl){ try{audioEl.pause();}catch(_){}} audioEl=null;
      // Same reasoning as Pad's loadSkribl generation token: a draft load is a
      // NEW document, so an image or track selected moments earlier must not
      // complete into it. Bumping both sequences invalidates anything in flight.
      //
      // UNPINNED — DEFENCE IN DEPTH, NOT DEMONSTRATED BEHAVIOUR. Removing these
      // two increments reddens nothing in verify_tools: no scenario drives a
      // selection that is still in flight when a draft file is opened. The
      // model is right and this is the second of the two guards v214 shipped
      // without evidence (the other is loadSkribl's deferred writeAutosave
      // guard in app.js). Do not read it as tested, and do not delete it
      // assuming the suite would catch it — it would not.
      // THE PAGES THAT WERE THERE ARE KEPT UNTIL THE NEW ONES ARE IN: written
      // down first, as Save as a file writes them, and laid back if the file
      // does not go in (a page that is a page and still will not read).
      let was=null; const owed=flipOwed();
      try{ was=serializeFlip(); }catch(_){ was=null; }
      // IT WENT IN UNLESS IT THREW: applyPayload's own answer is "is there
      // ink", and a flip with nothing drawn yet is a flip (its own Save as a
      // file opened again said it could not be read: the wider run's red,
      // verify_names, before this merged).
      let ok=true;
      try{ applyPayload(d); }catch(_){ ok=false; }   // sets frames/bgColor/bgImage/musicData/fps directly
      if(!ok){
        try{ if(was) applyPayload(was); }catch(_){ }
      }
      // WORDS TYPED FOR A POST ARE THE FLIP'S THEY WERE TYPED FOR (the audit's
      // twelfth): they go with the pages that made way, and only what the
      // opened file brought of its own is on the sheet (applyPayload laid
      // those in). A file that did not go in leaves them where they are.
      else if(postUI){ postUI.forget(); if(d.post) postUI.typed(d.post); }
      flipWrap.forget();   // (the paper kept for the flip that made way is not this one's)
      if(!ok) owedBack(owed);
      invalidateClearUndo();
      loadBgImageObj(()=>{ applyBg(); render(); });
      ensureAudio();
      // DECODE, or a restored draft is not the same thing as a fresh selection.
      // applyPayload() clears currentAudioBuffer, and ensureAudio() only builds
      // the <audio> element — so this path restored musicData and a trim window
      // with no decoded buffer behind them. The boot/autosave path at the
      // bottom of this file has always called decodeForWaveform(); only the
      // draft-FILE path was missing it.
      //
      // The visible half is a blank waveform. The costly half is the post:
      // buildSharePayload() crops to the loop ONLY when currentAudioBuffer
      // exists and otherwise warns and ships the whole sample. Measured on a
      // 30s track trimmed to a 5s loop — 588,082 B posted after a fresh
      // selection against 3,528,082 B after restoring the same draft, both
      // claiming the same 5s loop.
      if (musicData) decodeForWaveform();
      fitPad(); buildStrip(); render(); sizeFill(); setBg(bgColor); syncMediaUI();
      // Best-effort, and in a task of its own: on a long Flip writing it is a
      // fifth of the opening (A LONG FLIP OPENS WITHOUT A FREEZE, by paintTiles).
      if(!FLIP_NO_DRAFT) setTimeout(() => { try{ saveNow(); }catch(_){ } }, 0);
      else if(FLIP_COMPOSE) scheduleSave();
      chip(ok ? 'Opened your file' : 'Could not read file');
    }catch(err){ chip('Could not read file'); }
  };
  r.readAsText(file);
}
// ONE LOADER for a Flip draft object that is not a file: the composer's
// re-open and a saved draft (v316). The same applyPayload() a draft file uses.
function applyFlipDraftObject(d){
  if(!d || !Array.isArray(d.frames) || !d.frames.length) return;
  flipDocGen++;
  if(flipSlot) flipSlot.leave();
  if(audioEl){ try{audioEl.pause();}catch(_){}} audioEl=null;
  applyPayload(d);
  flipWrap.forget();   // the paper kept for the flip that made way is not this one's
  // DRAWING BACK: a drawing handed back to edit again lands on her pages,
  // her shape, paper and picture, as it was drawn there (dbConform).
  if(_db) dbConform();
  invalidateClearUndo();
  loadBgImageObj(()=>{ applyBg(); render(); });
  ensureAudio();
  if (musicData) decodeForWaveform();
  fitPad(); buildStrip(); render(); sizeFill(); setBg(bgColor); syncMediaUI();
  scheduleSave();
}
if(FLIP_COMPOSE) window.SkriblComposeLoad = applyFlipDraftObject;

/* WRAP IT AGAIN (lib/rewrap.js): the posted Flip laid on the pad by the same
   loader a saved draft uses, the sheet opened wrap-only; Save sends the wrap
   (wrapRaw) and the pictures a post would carry (_shareCardPair, the wrap's
   page). Started once the Post sheet is attached (postUI, below), after the
   boot has run (setTimeout), on the Flip it restored nothing into. */
async function saveFlipRewrap(){
  if(!postUI) return;
  postUI.rewrapSaving(true);
  const paper = flipPaperOut(), wrap = Object.assign({}, wrapRaw() || {}, paper ? { paper: paper.json } : {});
  const why = await SkriblRewrap.save(Object.keys(wrap).length ? wrap : null, _shareCardPair(), paper && paper.picture, paper && paper.drawing, paper && paper.tune);
  if(why){ postUI.rewrapSaving(false, why); return; }
  postUI.rewrapDone();
  chip('Wrapped. That\u2019s what everyone sees now.');
  setTimeout(SkriblRewrap.back, 900);
}

/* ---- DRAWING BACK, PAGE FOR PAGE --------------------------------------------
   The owner's "all yes", Nov 25, to the Flip Draw Back mock (five answers, A
   each; DECISIONS.md, "Flip's Draw back, mocked"). lib/drawback.js lays her
   Flip faint under his pen, the page under the pen the page he is on, and
   asks this editor, its host, to make the document his answer is drawn in:

   ONE OF HIS PAGES FOR EACH OF HERS, IN HER ORDER AND AT HER TIMING (answer
   1): her pages' holds, her pages per second and the time grid they were
   written for, on her shape. While drawing back nothing adds, moves or
   deletes a page, or changes how long one lasts: the buttons step aside,
   dimmed (lib/drawback.js ASIDE, flip.css), and every other way in (a key,
   a hold on a tile, the ⋯, the menu's shape) asks here first (dbHeld). New
   Skribl and Clear all give him empty pages again, hers still under them, and
   a drawing handed back to edit is laid on hers the same way (dbConform).

   HER PAPER AND HER PICTURE are this editor's own backdrop while drawing
   back, so its tiles, its card and Fill see them as the drawing does; they
   are never his to post (buildSharePayload leaves the picture and any song
   out: the site lays hers under both, social/drawback.py). Her song is not
   played here, as on the Pad: it plays under both once posted.

   THE ERASER IS OFF (answer 4), as on the Pad (lib/drawback.js wraps
   setTool). Her pages faint under his in the strip (answer 5, dbTile). Fill
   floods inside her lines (dbFillWalls). His post's card is the two together
   on the first page anybody drew on, and his own lines alone beside it for a
   host that keeps two hands (dbCard, thumbnailOwn). */
const DB_FAINT = 0.32;   // the Pad's faintness (lib/drawback.js FAINT): her ink at 2.0:1 on her paper
function dbHeld(kind, near){
  return !!_db && !!window.SkriblDrawBack && window.SkriblDrawBack.refuse(kind, near);
}
/* #abc as #aabbcc: her paper may be written short (lib/drawback.js groundOf),
   and setBg takes the long form. */
function dbHex(c){
  const m = /^#([0-9a-f])([0-9a-f])([0-9a-f])$/i.exec(c || '');
  return m ? '#' + m[1] + m[1] + m[2] + m[2] + m[3] + m[3] : c;
}
function dbTile(c, f){
  if(!_db || !window.SkriblDrawBack) return;
  const i = frames.indexOf(f);
  if(i >= 0) window.SkriblDrawBack.inkPage(c, i, DB_FAINT);
}
function dbFillWalls(f){
  if(!_fillCv) _fillCv = document.createElement('canvas');
  if(_fillCv.width !== Math.trunc(CW*DPR) || _fillCv.height !== Math.trunc(CH*DPR)){
    _fillCv.width = CW*DPR; _fillCv.height = CH*DPR;
    _fillCtx = _fillCv.getContext('2d');
  }
  if(!_fillCtx) _fillCtx = _fillCv.getContext('2d');
  // The photo's own path (fillSourceImage): the ground and this page's
  // strokes, at the drawing's own size; and her lines, whole.
  _fillCtx.setTransform(1, 0, 0, 1, 0, 0);
  _fillCtx.clearRect(0, 0, _fillCv.width, _fillCv.height);
  _fillCtx.setTransform(DPR, 0, 0, DPR, 0, 0);
  _fillCtx.fillStyle = bgColor;
  _fillCtx.fillRect(0, 0, CW, CH);
  if(_flipWater) _flipWater.paint(_fillCtx, f.strokes, { current: f === frame() });   // its paint, as the pad shows it
  paintStatic(_fillCtx, f.strokes);
  window.SkriblDrawBack.inkPage(_fillCtx, idx, 1);
  return _fillCtx.getImageData(0, 0, _fillCv.width, _fillCv.height);
}
/* Her picture, laid as this editor's own (setBgImage's fields, from the
   post's photo: its fit, strength, blur, framing). None, none. */
function dbPhoto(){
  const ph = _db && _db.photo;
  if(!ph || typeof ph.data !== 'string'){
    if(bgImage){ imageSelectionSeq++; bgImage = null; bgImageObj = null; redrawAll(); }
    return;
  }
  photoFit = localFit(ph.fit);
  photoOpacity = typeof ph.opacity === 'number' ? Math.max(0, Math.min(1, ph.opacity)) : 1;
  photoBlur = Number(ph.blur) > 0 ? Number(ph.blur) : 0;
  photoZoom = typeof ph.zoom === 'number' ? ph.zoom : 1;
  const off = ph.offset || {};
  photoOffX = typeof off.x === 'number' ? off.x : 0.5;
  photoOffY = typeof off.y === 'number' ? off.y : 0.5;
  photoEnabled = true; reposMode = false; imageName = '';
  if(bgImage !== ph.data){
    bgImage = ph.data; imageSelectionSeq++;
    loadBgImageObj(() => { if(_db) applyBg(); });
  }
}
/* HIS PAGES ON HERS: one of his for each of hers, at her hold (a page of his
   past hers kept only while it has ink, so nothing drawn is lost: the site
   then says it did not land on hers), her shape, her pages per second, no
   loop, nothing kept under, no beat; her paper and her picture. */
function dbConform(){
  const D = _db; if(!D) return;
  if(Number.isInteger(D.w) && Number.isInteger(D.h) && (D.w !== CW || D.h !== CH)){
    applyCanvasSize(D.w, D.h, { silent: true });
    sizeStage();
  }
  syncCanvasSeg();
  const was = frames, cur = frames[idx];
  frames = D.pages.map((p, i) => {
    const f = was[i] || newFrame();
    const h = Math.round(Number(p.hold));
    f.hold = (isFinite(h) && h >= 1) ? h : 1;
    if(p.draw) f.draw = true; else delete f.draw;
    return f;
  });
  for(let i = D.pages.length; i < was.length; i++) if(was[i] && was[i].strokes && was[i].strokes.length) frames.push(was[i]);
  const at = frames.indexOf(cur);
  idx = at >= 0 ? at : Math.max(0, Math.min(idx, frames.length - 1));
  fps = D.fps; subdiv = D.subdiv; beatBars = null; docLoop = null; docUnder = null;
  syncFpsSeg();
  const g = dbHex(D.ground);
  if(/^#[0-9a-f]{6}$/i.test(g || '') && g.toLowerCase() !== String(bgColor).toLowerCase()) setBg(g);
  if((D.grain || '') !== bgGrain) setGrain(D.grain || '');   // ...and her paper's grain
  dbPhoto();
}
/* THE PICTURE A FLIP DRAW-BACK RESTS ON (lib/postedcard.js, as every card):
   the first page anybody drew on (lib/holdtiming.js posterOf's rule on the
   two together), her page whole under his, on her paper and picture; `own`,
   his lines alone on her paper, on the first page he drew on (the second
   card, for a host that keeps two hands: the Pad's thumbnailOwn). */
/* THE SHARP ONE'S SCALE (lib/postedcard.js sharp): a page drawn at up to the
   sharp picture's size in its own units, as sharp as the stroke layer holds
   (DPR) and never under one, so it is not a small page drawn up. 1 where
   there is nothing to gain: the page as the card has it. */
function sharpScale(){
  const PC = window.SkriblPostedCard, max = (PC && PC.SHARP_MAX) || 0;
  return max ? Math.max(1, Math.min(max / Math.max(CW, CH), DPR)) : 1;
}
/* A flat canvas of the page's shape at `s` of its own units (1: the card's),
   drawn in those units. Floored, so the ground covers every pixel. */
function flatAt(s){
  const flat = document.createElement('canvas');
  flat.width = Math.floor(CW * s); flat.height = Math.floor(CH * s);
  const c = flat.getContext('2d');
  if (s !== 1) c.setTransform(s, 0, 0, s, 0, 0);
  return { flat, c };
}
function dbFlat(own, s){
  const inked = i => (frames[i] && frames[i].strokes.length) || (!own && _db && _db.pages[i] && _db.pages[i].ink);
  // ITS WRAP (the owner's 2A, Dec 11: kept on a draw-back): the page the
  // artist chose to show before Play, and its wrapping paper over it, as a
  // Flip's own card is (posterPage, _shareCardPair); his lines alone
  // (`own`) never wrapped.
  const w = !own && wrapFrame ? frames.indexOf(wrapFrame) : -1;
  let pick = w >= 0 ? w : 0;
  if(w < 0) for(let i = 0; i < frames.length; i++) if(inked(i)){ pick = i; break; }
  const { flat, c } = flatAt(s || 1);
  if(own){ c.fillStyle = bgColor; c.fillRect(0, 0, CW, CH); if(bgGrain && window.SkriblGrain) window.SkriblGrain.draw(c, bgGrain, 'under', CW, CH, bgColor); }
  else { drawBackdrop(c); if(window.SkriblDrawBack) window.SkriblDrawBack.inkPage(c, pick, 1); }
  paintFrame(c, frames[pick].strokes);
  drawGrainOver(c);   // her paper's shadow over both hands' ink
  if(!own && window.SkriblWrapPaper) window.SkriblWrapPaper.over(flat);
  return flat;
}
function dbCard(own){
  const PC = window.SkriblPostedCard;
  if(!PC || !PC.build) return null;
  try { return PC.build(dbFlat(own)); } catch(_){ return null; }
}
/* The answers line's tile: his lines alone, cut close (lib/postedcard.js
   tile), as the Pad's. Not dbTile, which paints her pages under the strip's. */
function dbAnswerTile(){
  const PC = window.SkriblPostedCard;
  if(!PC || !PC.tile) return null;
  try { return PC.tile(dbFlat(true)); } catch(_){ return null; }
}
/* The card and its small one, as the Pad's buildShareCardPair, and the
   sharp one beside them (`large`), of the two together and of his lines
   alone (`own`), which rest where hers is not shown. */
function dbCards(own){
  const PC = window.SkriblPostedCard;
  if(!PC || !PC.buildPair){ const one = dbCard(own); return one ? { full: one, small: null } : null; }
  try {
    const flat = dbFlat(own), pair = PC.buildPair(flat), k = sharpScale();
    if (pair && PC.sharp) pair.large = PC.sharp(k > 1 ? dbFlat(own, k) : flat);
    return pair;
  } catch(_){ return null; }
}
window.SkriblDrawBackHost = {
  /* A fresh answer: one empty page of his for each of hers (lib/drawback.js take). */
  lay(o){
    const p = (o && o.payload) || {}, her = Array.isArray(p.frames) && p.frames.length ? p.frames : [{}];
    if(playing) stop();
    if(moveMode) setMoveMode(false);
    if(typeof selClear === 'function') selClear(true);
    clearSpan(true); pageClip = null; disarmAll();
    const sd = Math.round(Number(p.subdiv));
    _db = {
      gen: (_db ? _db.gen : 0) + 1,
      w: Math.round(Number(o.size && o.size.w)), h: Math.round(Number(o.size && o.size.h)),
      ground: o.ground, grain: typeof o.grain === 'string' ? o.grain : '', photo: o.photo || null,
      fps: Number(p.fps) > 0 ? Number(p.fps) : 12,
      subdiv: isFinite(sd) && sd >= 1 ? sd : 1,
      pages: her.map(f => ({ hold: f && f.hold, draw: !!(f && f.draw === true), ink: !!(f && Array.isArray(f.strokes) && f.strokes.length) }))
    };
    flipDocGen++;
    invalidateClearUndo(); actionLog.length = 0; redoStack.length = 0; flipTakes = []; flipBefore = false;
    frames = _db.pages.map(() => newFrame()); idx = 0;
    // The first visit's "New here?" (its top-right corner) would sit on the
    // pill's Theirs button: he came to draw back, and How it works is in the ⋯.
    if(window.SkriblHints && window.SkriblHints.hide) window.SkriblHints.hide('flip-intro');
    dbConform();
    fitPad(); buildStrip(); render(); syncPagebar(); syncFlipDuration();
  },
  /* Her pages are known to the module now: every tile again, her page faint
     under each, and the page under the pen. */
  ready(){
    if(!_db) return;
    _db.gen++;
    buildStrip(); render();
  }
};
// Saved drafts (v316): see lib/savedrafts.js and editor_menu.js's Pad twin.
document.addEventListener('DOMContentLoaded', () => {
  if(!window.SkriblSavedDrafts) return;
  window.SkriblSavedDrafts.init({
    kind: 'flip',
    // ...with the words typed for its post, and a draft's own on the sheet as it opens, as the Pad's (editor_menu.js);
    // and what is on the back of its paper, none said as none.
    serialize: () => { const d = serializeFlip({ recipes: true }), w = postUI && postUI.words(); if(w) d.post = w; return bloob.always(d); },
    load: d => { applyFlipDraftObject(d); if(postUI){ postUI.forget(); if(d.post) postUI.typed(d.post); } },
    // Media counts, and so does media still on its way back from the store:
    // a Library link opening a draft over the autosaved photo asks first, as
    // the Pad does (third review).
    hasContent: () => !nothingToShare() || !!musicData || _mediaFetchPending
      || !!pendingPhotoMeta || !!pendingMusicMeta || !!bloob.kept(),      // (words on its back, before a line is drawn)
    busy: flipMediaBusy,
    // ...and media still on its way back (lib/savedrafts.js keepFirst waits for it).
    // (Lost, not merely unkept: a photo on the page whose bytes the store would not take is whole in a draft.)
    pending: () => _mediaFetchPending || !!flipWrap.seeking() || !!_pillPending() || flipMediaBusy(),
    gone: () => _storeSaid,   // (the store has answered, so a paper still to come is one it has not)
    paperOwed: () => flipWrap.owed(),
    unposted: () => bloob.stays(),   // its words would be in no post: released, it stays in the Studio too
    thumbnail: () => { const w=bloob.small(); if(w) return w; const c=document.createElement('canvas'); c.width=CW; c.height=CH;
      drawFrameTo(c.getContext('2d'), posterPage()); return c; },
    otherUrl: () => { const a=document.getElementById('padBtn'); return a ? a.getAttribute('href') : null; },
    closeMenu: () => closeMenu(),
    toast: (m) => chip(m)
  });
});
draftInput.addEventListener('change',e=>{ const file=e.target.files&&e.target.files[0]; e.target.value=''; if(file) loadDraftFile(file); });

/* ---- export: PNG (current frame) + WebM (the loop) ---- */
function download(blob, name, size){
  /* SAVE TO PHOTOS (the owner's "All yes", Dec 20; lib/savefile.js, the Pad's
     editor_export.js the same): on a phone or a tablet a picture, a GIF or a
     video waits in the Export sheet, up again, for Save to Photos; elsewhere
     a download, as before. The drawing's own file (.skribl) is not this. */
  if(window.SkriblSaveFile && /^(image|video)\//.test(blob.type||'')){
    const dims=/^image\/png/.test(blob.type) ? [CW, CH] : size || null;
    return window.SkriblSaveFile.deliver(blob, name, { dims, open:()=>{ if(!exportOverlay.classList.contains('open')) openExportSheet(); }, done:closeExportSheet,
        still:()=>{ try{ return document.getElementById('pad').toDataURL('image/jpeg', 0.8); }catch(e){ return null; } } });
  }
  const a=document.createElement('a'); a.href=URL.createObjectURL(blob); a.download=name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(()=>URL.revokeObjectURL(a.href), 4000);
  return 'download'; }

/* ---- Share: post the Skribl to /api/skribls (the Pad's endpoint) and open the
   real player at /s/<id> — where loop / mute / restart / progress live. The post
   body matches the Pad's frame-format (media on frame 0, one frame per page). ---- */
let sharing=false;
/* THE SONG, READY TO POST: decoded (v211, v210 review F2), and a whole one
   squeezed (lib/postedaudio.js; begun as the sheet opens). Asked before the
   payload is built. One nothing here can make small, too big as it is, throws
   with the words for the sheet (`say`). */
async function songReady(){
  await bloob.shown();      // (and how the words on its back are written, for a post that takes them, and, in front, how they are seen)
  if(window._skriblDecodePending){ try{ await window._skriblDecodePending; }catch(_){} }
  const PA=window.SkriblPostedAudio, song=_loopNow();
  if(!musicData || !musicEnabled || _db || !PA || !PA.isLong(song)) return;
  if(!(await PA.ready(song)) && !PA.small(musicData)) throw Object.assign(new Error('the song is too big to post'), { say:SkriblPostSheet.failure('song', null, 'animation') });
}
function buildSharePayload(){
  // DRAWING BACK: his pages on hers, and her picture and song stay hers: the
  // site lays them under both (social/drawback.py), and refuses an answer
  // that brings its own.
  if(_db) dbConform();
  let music0=(musicData && musicEnabled && !_db) ? { data:musicData, name:musicName||null, trimStart:trimStart, trimEnd:(trimEnd!=null?trimEnd:audioDuration), crossfadeMs:loopCrossfadeMs, cut:loopCutOnSilence } : null;
  // Crop music down to just the loop for posting, exactly as the Pad does — a
  // 42s file trimmed to an 8s loop was posting all 42s. The cropped clip IS the
  // loop, so trimStart/trimEnd become 0..loopLen and crossfadeMs is dropped (the
  // fold is already baked in; re-applying it at playback would double it).
  // Falls back to the full sample if the decoded buffer isn't ready or encoding
  // fails, so a post never breaks here.
  if (music0 && music0.data && !currentAudioBuffer) console.warn('skribl: music not decoded at post time — posting the full sample');
  if (music0 && music0.data && currentAudioBuffer) {
    const PA = window.SkriblPostedAudio, song = _loopNow();
    let secs = window.SkriblMusicDrawer.heard({ start: trimStart, end: music0.trimEnd }, loopCrossfadeMs);
    try {
      // (A whole song is squeezed by now, songReady; one that goes as the file it is keeps its stretch.)
      const cropped = PA.posted(song);
      if (cropped) { music0 = { data: cropped.dataUrl, name: music0.name, trimStart: 0, trimEnd: cropped.duration, crossfadeMs: 0 }; secs = cropped.duration; }
    } catch (e) { console.warn('skribl: loop crop failed, posting the full sample', e); }
    // UNDER A WHOLE SONG the pages go round until it is over: how long that is
    // (lib/holdtiming.js lay() reads the same of a Pad's).
    if (PA.isLong(song)) music0.follow = { ms: Math.round(secs * 1000) };
  }
  // A PHOTO SWITCHED OFF STAYS OUT OF A POST, as a track that is off does (the
  // line for it, above, has always asked musicEnabled; this one never asked
  // photoEnabled, so a photo the artist had hidden went out with the post and
  // played for everybody, over a card drawn without it. Found reading for the
  // Pad's own, Dec 24). It stays in the draft, off, as it always did.
  const photo0=(bgImage && photoEnabled && !_db) ? { data:bgImage, name:imageName||null, fit:(photoFit==='fill'?'stretch':photoFit), opacity:photoOpacity, blur:photoBlur, offset:{x:photoOffX,y:photoOffY}, zoom:photoZoom } : null;
  // PER-PAGE HOLDS HAVE NEVER TRAVELLED WITH A POST. serializeFlip() writes
  // `hold` into the draft; this function, which builds the POST body, did not
  // write it at all — so a page held for four beats previewed correctly, posted,
  // and then played at uniform timing for every viewer of the link. The author
  // is the one person who never sees that, because they watch the preview.
  //
  // Why no suite caught it: verify_hold.py posts a HAND-BUILT payload to prove
  // the API accepts `hold`, and reads timing off the exported GIF. Both pass
  // with this bug fully present. Neither drives the editor's own Share path,
  // which is the only thing that could have failed. Measuring something
  // ADJACENT to the claim, one more time.
  //
  // Written only above the default, exactly as the draft does, so a document
  // with no holds posts the bytes it always did.
  const outFrames=frames.map((f,i)=>{
    const o={ strokes:f.strokes, strokeGroups:f.strokeGroups, baseSnapshot:null, background:flipBackground(), photo:i===0?photo0:null, music:i===0?music0:null };
    const h=frameHold(f); if(h>1) o.hold=h;
    if(frameDraw(f)) o.draw=true;
    return o;
  });
  // Title/caption come from the compose sheet. This was hardcoded to
  // 'Flip animation' with no caption, so every Flip post arrived at the platform
  // with an identical, meaningless title. The server truncates at 80/300 and
  // substitutes 'Untitled Skribl' for an empty title, so sending '' is safe.
  const _t=document.getElementById('postTitleInput');
  const _c=document.getElementById('postCaptionInput');
  const _payload = { version:2, schemaVersion:2, playbackMode: frames.length>1?'flip':'replay', fps:fps, ...(subdiv > 1 ? {subdiv:subdiv} : {}), ...(beatBars != null ? {beat:{bars:beatBars}} : {}), ...(_validLoop() ? {loop:docLoop} : {}), ...(_validUnder() ? {under:docUnder} : {}), ...(docPlaysLoop ? {playLoop:true} : {}), ...(wrapRaw() ? {wrap:wrapRaw()} : {}), frames:writeFrames(outFrames), canvasSize:{cssWidth:CW,cssHeight:CH,dpr:1},
           title: (_t ? _t.value : '').trim(), caption: (_c ? _c.value : '').trim() };
  // WHEN IT WAS WORKED ON (flipTakes), as the Pad's post sends its takes: the
  // server counts the sittings, keeps how many and over how long, and lets
  // the times go (skribl/creation.py, "what a post must not carry").
  if(flipTakes.length) _payload.takes = flipTakes.map(k => ({ at: k.at, end: k.end }));
  // THE PUBLIC CHOICE (v304), the Pad's rule: the key travels only when the
  // author ticked it; unticked, it is omitted and the server's "unlisted"
  // default is the one statement of what an unmarked post is.
  const _pub=document.getElementById('postPublicInput');
  if(_pub && _pub.checked) _payload.visibility='public';
  // THE SHARE CARD. Flip never built one: this payload had no `thumbnail`, so
  // /s/<id>/card.png fell through to the static branded og-card for every Flip
  // post ever made — on its unfurl, as the in-post player's idle poster in a
  // feed, and as its tile on the profile's Skribls tab. Three surfaces showing
  // an advert where the drawing should be, and invisible to the author, who
  // does not look at their own unfurl. Same shape as the title bug
  // verify_flipmeta.py records: a control surface built on one editor only.
  //
  // lib/postedcard.js composites it, exactly as it does for the Pad. What Flip
  // supplies is the flat canvas, through drawFrameTo() — the same path the PNG
  // and WebM exports use, so the card cannot show something no export would.
  const _cards = _db ? dbCards(false) : _shareCardPair();
  if (_cards && _cards.full) _payload.thumbnail = _cards.full;
  if (_cards && _cards.full && _cards.small) _payload.thumbnailSmall = _cards.small;
  // And its sharp one, as the Pad's: kept beside the post, never in the
  // drawing, for the feed at rest (/s/<id>/poster?w=l).
  if (_cards && _cards.full && _cards.large) _payload.thumbnailLarge = _cards.large;
  /* ITS WRAPPING PAPER (Wrap, step 2), as the Pad's: how see-through in the
     wrap, the paper alone beside it (`wrapPaper`, kept beside the post), and
     the gift's tune beside it (`wrapPaperTune`, step 4). Drawing back too,
     as the Pad's always went: a draw-back's wrap is kept by the site since
     the owner's 2A (Dec 11), its Wrap a line under it in the composer, and
     its card is the wrap (dbFlat). */
  const _paper = bloob.front() === 'bloob' ? null : flipPaperOut();
  if (_paper){ _payload.wrap = Object.assign({}, _payload.wrap || {}, { paper: _paper.json }); _payload.wrapPaper = _paper.picture; }
  if (_paper && _paper.drawing) _payload.wrapPaperDrawing = _paper.drawing;
  if (_paper && _paper.tune) _payload.wrapPaperTune = _paper.tune;
  /* DRAWING BACK, the second picture: his lines alone on her paper, for a
     host that keeps a draw-back as two hands (the Pad's thumbnailOwn). */
  if (_db){ const _own = dbCards(true); if (_own && _own.full) _payload.thumbnailOwn = _own.full; if (_own && _own.full && _own.large) _payload.thumbnailOwnLarge = _own.large; }
  /* ...and the TILE: his lines cut close, as the Pad's (lib/postedcard.js tile). */
  if (_db){ const _tile = dbAnswerTile(); if (_tile) _payload.thumbnailTile = _tile; }
  /* ITS OWN WORDS (THE BLOOB), where a post made here takes them, as the Pad's. */
  return bloob.into(_payload);
}

/* WHICH PAGE THE CARD SHOWS, and why it is not simply page 0. The in-post
   player idles a flip on page 0 (lib/holdtiming.js indexAt(0)), so page 0 is
   the consistent answer — right up until page 0 is empty, which is an ordinary
   way to start an animation and would make the poster a blank rectangle. A
   poster's job is to say what the thing IS. So: the first page with ink,
   falling back to page 0 when nothing has any. A video's poster frame is
   picked the same way and for the same reason.

   A PAGE THAT STAYS UNDERNEATH IS THE STAGE, NOT THE PICTURE (v322, the
   owner's pick for the in-post player). Blooby's card draws the card on page
   1 and Blooby on the pages kept over it, so "the first page with ink" was
   the empty card -- the post's preview showed a card with nobody on it. With
   a valid `under`, the poster is the first inked page drawn ON it, and
   drawFrameTo() paints the page underneath beneath it, as every player
   does: the card with Blooby. One answer, lib/holdtiming.js posterOf, for the
   card, the Library tile, the composer, the post sheet's preview and the /s/
   player at rest, so the five cannot disagree. */
function posterPage(){
  const H = window.SkriblHold;
  const w = wrapRaw();   // the artist's wrap comes first (wrapFrame)
  if (w) return frames[w.page];
  if (H && H.posterOf) return frames[H.posterOf(frames, docUnder)];
  return frames.find(f => f && f.strokes && f.strokes.length) || frames[0];
}
/* The wrapping paper a post carries (lib/wrappaper.js): { json, picture,
   drawing } or null, as the Pad's (`drawing`: one of the artist's own papers'
   recording, when it draws itself). */
function flipPaperOut(){
  const WP = window.SkriblWrapPaper;
  if(!WP || !WP.on()) return null;
  const picture = WP.picture(CW, CH);
  // The gift's tune (step 4), its stretch alone, as the Pad's wrapPaperOut.
  const t = WP.tune ? WP.tune() : null;
  return picture ? { json: WP.json(), picture, drawing: WP.recording ? WP.recording() : null,
                     tune: t && typeof t.data === 'string' ? t.data : null } : null;
}
/* The card and its small one, { full, small } (lib/postedcard.js buildPair),
   as the Pad's buildShareCardPair: a post's `thumbnail` and `thumbnailSmall`;
   and its sharp one, `large` (lib/postedcard.js sharp), `thumbnailLarge`. */
function _shareCardPair(){
  const PC = window.SkriblPostedCard;
  if (!PC || !PC.build) return null;
  try {
    let pick = posterPage();
    if (!pick) return null;
    const page = s => {
      const words = bloob.seen(Math.round(CW * s));
      if (words) return words;      // (they are the side in front)
      const { flat, c } = flatAt(s);
      drawFrameTo(c, pick);
      if (window.SkriblWrapPaper) window.SkriblWrapPaper.over(flat);   // its wrapping paper on (lib/wrappaper.js)
      return flat;
    };
    const flat = page(1);
    if (!PC.buildPair) { const one = PC.build(flat); return one ? { full: one, small: null } : null; }
    const pair = PC.buildPair(flat), k = sharpScale();
    if (pair && PC.sharp) pair.large = PC.sharp(k > 1 ? page(k) : flat);
    return pair;
  } catch (e) {
    // A post must never fail over its own poster; the server falls back to the
    // branded card, which is exactly where this was before the change.
    console.warn('skribl: share card failed, posting without one', e);
    return null;
  }
}
/* One posting attempt's key and client-minted delete token, keyed by the body
   they were minted for; cleared on a confirmed success. See shareSkribl. */
let _shareIdem = null;
let _shareAbort = null;   // the request in flight, for the sheet's Cancel (lib/postsheet.js)
async function shareSkribl(){
  if(window.SkriblRewrap) return saveFlipRewrap();
  if(sharing) return;
  if(nothingToShare()){ chip('Draw something to post'); return; }
  /* BEFORE THE BUTTON, NOT AFTER IT. The server refuses a Skribl over
     MAX_TOTAL_POINTS and says so, and the drawing is safe either way -- but it
     said so at the END of the work, and it named the limit rather than what
     had spent it. The editor has known every page's point count all along.

     This does not replace the server's check, and must not: a client that
     decides what is postable is a client that can be wrong in the permissive
     direction. It turns a wall into a number, one step earlier. */
  const _B = window.SkriblPointBudget;
  /* The page ceiling gets its own sentence, because it is a different problem
     with a different remedy: over on points you delete a GENERATED page and
     free 27 drawings' worth, over on pages any page will do. Saying "too big"
     for both would send a person hunting for the expensive page when what they
     have is simply too many. */
  /* Both under the same first line as every failure (lib/postsheet.js),
     since the Pad plan's step 2. */
  if(_B && _B.overPages && _B.overPages(frames)){
    showShareError(SkriblPostSheet.failure('pages', 'It has ' + frames.length
      + ' pages and a post holds ' + _B.MAX_FRAMES + '; delete '
      + (frames.length - _B.MAX_FRAMES) + ' to post it.', 'animation'));
    chip('Too many pages'); return;
  }
  /* Too long: the Pad's words and its Save as a file button, and then what
     only Flip knows -- how much of the length its generated pages are. */
  if(_B && _B.overBudget(frames)){
    const d = _B.describe(frames, f => !!genRecipe.get(f));
    sheetUp();
    if(postUI) postUI.offerBackup(SkriblPostSheet.failure('long', d.generatedPages
      ? 'Its ' + d.generatedPages + ' generated page'
        + (d.generatedPages === 1 ? ' is ' : 's make up ')
        + Math.round(100 * d.generated / Math.max(1, d.total))
        + '% of it; deleting one frees far more room than deleting a drawing.'
      : null, 'animation'));
    chip('Too long to post'); return;
  }
  if(playing) stop();
  // COMPOSE: hand the animation back and publish nothing. Everything a post
  // would carry is built by the same buildSharePayload() (the loop crop, the
  // holds, the share card), so what the host attaches is what Flip would
  // have posted. The host closes its overlay on receipt.
  // WHERE A HOST'S PEOPLE POST (lib/posttarget.js, a host's post_target on
  // Flip's own page): its two ways answer for it, as a composer does, the
  // sheet staying as it is, Posting…, until it answers. Who sees it is the
  // host's post's to say, so nothing of the gallery tick goes.
  if(!FLIP_COMPOSE && window.SkriblPostTarget){
    sharing=true; if(postUI) postUI.setState('sending');
    try{
      await songReady();
      const _payload=buildSharePayload();
      delete _payload.visibility; _payload.caption='';
      const _flat=document.createElement('canvas'); _flat.width=CW; _flat.height=CH;
      drawFrameTo(_flat.getContext('2d'), posterPage());
      window.SkriblPostTarget.deliver(_payload, _flat.toDataURL('image/png'));
    }catch(err){
      console.error('[skribl] Post failed:', err);
      showShareFailure(err && err.say || 'Could not post it. Your animation is still here.');
    }
    sharing=false; return;
  }
  /* EDIT (lib/reedit.js, the Library's Edit): the Flip, built as a post is,
     goes to the place it was posted, its link kept; saved, the page goes back. */
  if(window.SkriblReedit){
    sharing=true; if(postUI) postUI.setState('sending');
    try{
      await songReady();
      const _payload=buildSharePayload();
      delete _payload.visibility;
      const why=await window.SkriblReedit.save(_payload);
      if(why){ showShareFailure(why); sharing=false; return; }
      if(postUI){ postUI.setState('idle'); closeShare(); }
      chip('Saved. Its link is the same, and shows it as it is now.');
      setTimeout(window.SkriblReedit.back, 900);
    }catch(err){
      console.error('[skribl] Save failed:', err);
      showShareFailure(err && err.say || 'Couldn’t save it. Your animation is still here.');
    }
    sharing=false; return;
  }
  if(FLIP_COMPOSE && window.SkriblCompose){
    sharing=true; if(postUI) postUI.setState('sending');
    try{
      await songReady();
      const _payload=buildSharePayload();
      // The host's composer decides, unless it asked the author (?gallery=1):
      // then "Show in the Skribls gallery" ticked sends visibility "public"
      // with the gallery caption, and unticked sends neither, as on the Pad.
      const _gal=document.getElementById('postPublicInput');
      if(!(_gal && _gal.checked)){ delete _payload.visibility; _payload.caption=''; }
      let _flat=document.createElement('canvas'); _flat.width=CW; _flat.height=CH;
      // Drawing back, the host's first look is the two together (dbFlat).
      if(_db) _flat=dbFlat(false);
      else drawFrameTo(_flat.getContext('2d'), posterPage());
      // ART (editor_compose.js, a host's offer): the host posts it and
      // answers, so the sheet stays as it is, Posting…, until it does.
      if(!window.SkriblCompose.deliver(_payload, _flat.toDataURL('image/png'))){
        if(postUI) postUI.setState('idle');
        closeShare();
      }
    }catch(err){
      console.error('[skribl] Add to post failed:', err);
      showShareFailure(err && err.say || 'Could not add it to your post. Your animation is still here.');
    }
    sharing=false; return;
  }
  sharing=true; if(postUI) postUI.setState('sending');
  try{
    // Feature-detected: compression must never be able to break posting.
    // See the note at the matching call site in editor_post.js.
    await songReady();
    const _sent=buildSharePayload();   // and the posted card plays it (lib/postsheet.js)
    const _body=JSON.stringify(_sent);
    // IDEMPOTENCY, AND THE TWO CLIENT CAPABILITIES (SK-AUD-001). Flip never
    // sent an Idempotency-Key at all, so a response lost in transit and a
    // retry was a duplicate post here as surely as on the Pad — and the Pad's
    // rules apply unchanged: one key and one client-minted delete token per
    // posting attempt of one body, held until the server confirms, so the
    // retry replays to the same post and this browser ends up holding the key
    // that deletes it. See editor_post.js's sendSkribl and lib/posted.js.
    const _h=skriblPostHeaders();
    if(window.SkriblPosted){
      if(!_shareIdem || _shareIdem.body!==_body){
        // The key is not a capability (the client id is what scopes it), so
        // it may fall back to a clock-and-random string as the Pad's does;
        // the token IS one, and is null without Web Crypto (RE-AUD-001),
        // in which case it is not sent and the server mints the key.
        _shareIdem={ body:_body,
          key:(crypto.randomUUID ? crypto.randomUUID()
               : 'k' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12)),
          tok:window.SkriblPosted.mintSecret() };
      }
      const _cid=window.SkriblPosted.clientId();
      if(_cid) _h['X-Skribl-Client']=_cid;
      _h['Idempotency-Key']=_shareIdem.key;
      if(_shareIdem.tok) _h['X-Skribl-Delete-Token']=_shareIdem.tok;
    }
    const _p=(typeof skriblPackBody==='function')
      ? await skriblPackBody(_body, _h)
      : { body:_body, headers:_h };
    // Cancel (lib/postsheet.js, after a slow wait) aborts this request; the
    // key is kept, so Try again finds a post the server may already have made.
    _shareAbort=(typeof AbortController==='function') ? new AbortController() : null;
    const res=await fetch(window.SKRIBL_API_BASE,{ method:'POST', headers:_p.headers, body:_p.body,
      signal:_shareAbort ? _shareAbort.signal : undefined });
    let data={}; try{ data=(await res.json()) || {}; }catch(_){}
    if(!res.ok){
      // 5xx is the server's fault and 4xx is usually the user's; saying which
      // is the difference between "try again" and "change something". A 500
      // here was an unreachable database, and the old transient chip made that
      // look like the button doing nothing.
      // Its draft is kept on this device as it is drawn (saveNow), so a
      // server's failure says so, as the Pad's does of the copy it keeps.
      const why = res.status >= 500 && !data.error ? SkriblPostSheet.failure('server', true, 'animation')
        : SkriblPostSheet.failure('refused', data.error || null, 'animation');
      showShareFailure(why); chip('Post failed'); sharing=false; return;
    }
    // AN ANSWER THAT IS NOT A POST IS NOT A SUCCESS (preflight PF-028). Any
    // 2xx used to read as posted: a captive portal's sign-in page (a 200 in
    // HTML) or a body cut short said "Posted!" with a link to /s/undefined, and
    // cleared the key below, so the retry a careful person makes was a second
    // post whenever the server had made the first. The Pad has always asked
    // for both fields (editor_post.js); so does Flip now, and the key is kept,
    // so Try again finds the post the server may already have made.
    if(!data.id || !data.url){
      showShareFailure(SkriblPostSheet.failure('odd', null, 'animation'));
      chip('Post failed'); sharing=false; return;
    }
    const url=location.origin + data.url;
    // The delete key the posted card offers (K1): the server's, or the one this
    // client minted for a replay. Read before _shareIdem is cleared below.
    const delKey=data.deleteToken || (_shareIdem && _shareIdem.tok) || null;
    // Record it locally. Without accounts the link is the only handle on a
    // post, and closing the tab used to lose it permanently.
    if(window.SkriblPosted){
      const _t=document.getElementById('postTitleInput');
      const _c=document.getElementById('postCaptionInput');
      const _pubBox=document.getElementById('postPublicInput');
      const kept=window.SkriblPosted.add({ id:data.id, url:data.url, kind:'flip',
        pages:frames.length, title:(_t?_t.value:'').trim(),
        caption:(_c?_c.value:'').trim(),
        visibility:(_pubBox && _pubBox.checked) ? 'public' : 'unlisted',
        // Revocation capability: the server's when the answer carried one, the
        // one this client minted when it did not (a replay) — see lib/posted.js.
        tok: data.deleteToken || (_shareIdem && _shareIdem.tok) || null,
        // The server's reading of the payload, not this client's guess.
        has_audio: typeof data.hasAudio === 'boolean' ? data.hasAudio : null });
      _shareIdem=null;   // confirmed: the next post is new work
      if(window._skriblPostedUI) window._skriblPostedUI.render();
      // Checked since v280, for the reason editor_post.js states at the same
      // point: a discarded write result meant an irrevocable post reported as
      // a successful one. Both surfaces, because both mint a key.
      if(kept && !kept.durable && kept.key && window.SkriblRecoveryKey){
        window.SkriblRecoveryKey.present({ key: kept.key, url: data.url });
      }
    }
    showShareResult(url, delKey, _sent);
  }catch(err){
    if(err && err.name==='AbortError'){
      showShareFailure(SkriblPostSheet.failure('cancelled', null, 'animation'));
      chip('Not posted'); sharing=false; return;
    }
    if(err && err.say){ showShareFailure(err.say); sharing=false; return; }   // its song (songReady): nothing was sent
    console.error('[skribl] Share failed:', err);
    // Its draft is kept on this device as it is drawn (saveNow), as above.
    showShareFailure(SkriblPostSheet.failure('offline', true, 'animation'));
    chip('Post failed');
  }
  sharing=false;
}
/* ---- the post sheet: the Pad's own (lib/postsheet.js, _skribl_post.html) ----
   Flip had a centred card of its own beside the Pad's sheet, and it drifted:
   no gap between its two fields, its title, link and buttons in the browser's
   Arial, a link field that cut the address off, and a button row that wrapped.
   The owner, looking at both: "shouldn't flip and pad look the same? flip is
   not as clean as pad". One sheet now; what stays here is what is Flip's own --
   the payload, the budgets, the network call and the posted list, in
   shareSkribl above. `var`, so shareSkribl reads null rather than throwing if
   it is ever reached before this line has run. */
var postUI = window.SkriblPostSheet ? window.SkriblPostSheet.attach({
  compose: FLIP_COMPOSE,
  opener: document.getElementById('postBtn'),
  toast: (msg) => chip(msg),
  submit: () => shareSkribl(),
  backup: () => openSaveBackup(),   // the ⋯ menu's Save as a file, below
  cancel: () => { if(_shareAbort) _shareAbort.abort(); },
  // Make another, on the posted card: the ⋯ menu's New Skribl, its Undo with it.
  another: () => { if(playing) stop(); newSkriblWithUndo(); if(window.SkriblWrapPaper) SkriblWrapPaper.none(); },
  // PLAYS, ONCE OR ON A LOOP (lib/postsheet.js syncPlays): docPlaysLoop, which
  // the payload carries as `playLoop`. A forever stretch on its pages loops
  // whatever it says, so there the sheet says so and asks nothing.
  plays: { get: () => docPlaysLoop, set: (on) => { docPlaysLoop = !!on; scheduleSave(); },
           forever: () => { const l = _validLoop(); return !!(l && l.forever); } },
  // Wrap it again: closing the sheet is the way back (lib/rewrap.js).
  rewrapClosed: () => { if(window.SkriblRewrap) SkriblRewrap.back(); },
  // The poster page, the one the share card shows (posterPage), on the
  // drawing's own ground.
  preview: () => {
    try{
      const pick = posterPage(), words = bloob.alone() ? bloob.seen(CW) : null;
      if(words) return { src: words.toDataURL('image/png'), ratio: words.width / words.height, bg: bgColor, late: words.plain };
      if(!pick) return null;
      const flat = document.createElement('canvas'); flat.width = CW; flat.height = CH;
      const c = flat.getContext('2d');
      // DRAWING BACK, her page under his lines, as the Pad's sheet shows the
      // two (editor_post.js buildPreviewCanvas) and as the host is handed
      // them (dbFlat), on the page people see first: a Change under a
      // draw-back opens this sheet (the owner's 2A), where his page alone
      // was a line on blank paper.
      if(_db && window.SkriblDrawBack){ drawBackdrop(c); window.SkriblDrawBack.inkPage(c, Math.max(0, frames.indexOf(pick)), 1); paintFrame(c, pick.strokes); }
      else drawFrameTo(c, pick);
      if (window.SkriblWrapPaper && bloob.front() !== 'bloob') window.SkriblWrapPaper.over(flat);   // its wrapping paper on
      return { src: flat.toDataURL('image/png'), ratio: CW / CH, bg: bgColor };
    }catch(_){ return null; }
  },
  // Draw on it (Wrap, step 2; lib/drawpaper.js): the page people see first,
  // faint under a wrapping paper's pen, the paper drawn in the Pad.
  under: () => {
    const d = serializeFlip({ media: false }), k = Math.max(0, frames.indexOf(posterPage()));
    delete d.bloob;   // (a page to draw a paper over: the words on its back are not that)
    if (Array.isArray(d.frames) && d.frames[k]) d.frames = [d.frames[k]];
    d.playbackMode = 'replay';
    return d;
  },
  // WRAP, A PAGE (wrapFrame): the strip of pages on the sheet, one tap each.
  // One page is wrapped too (the Pad's ONE LINE IS WRAPPED TOO, editor_post.js):
  // the row is there for its wrapping paper, the strip stepping aside.
  wrap: {
    kind: () => (frames.length >= 1 ? 'page' : null),
    steps: () => frames.length,
    at: () => Math.max(0, frames.indexOf(posterPage())),
    set: (i) => {
      const H = window.SkriblHold, plain = H && H.posterOf ? H.posterOf(frames, docUnder) : 0;
      wrapFrame = (i === plain) ? null : frames[i] || null;
    },
    say: (i) => 'Page ' + (i + 1) + ' of ' + frames.length + '.' + (frames.length > 1 ? ' Tap the page people see first.' : ''),
    // ...and in a few words, for a host's line under a draw-back (the
    // owner's 2A, lib/postsheet.js lines).
    line: (i) => (frames.length > 1 ? 'page ' + (i + 1) + ' of ' + frames.length : 'the finished drawing'),
    tile: (i, c) => { if(frames[i]) drawThumb(c, frames[i]); }
  },
  // Opened by its host (a Change under a draw-back, Wrap it again), as Add
  // opened it: nothing plays under it (openShareCompose).
  onOpen: () => { if(playing) stop();
    setTimeout(() => { songReady().catch(() => {}); }, 600); },   // a whole song, squeezed while its title is typed
  bloob: () => bloob,      // (the words on its back, and who they are for: _skribl_bloob_keep.html; and those that say what it shows)
  // ...which is said for its maker where they write none: its colours, and its pages (lib/describe.js hears). One page of it posts as a drawing.
  shows: () => {
    const k = flipTakes.filter(t => t.at > 0), one = frames.length === 1;
    return { frames: frames.map(f => ({ strokes: f.strokes, background: { color: bgColor }, photo: !!(bgImage && photoEnabled) })), pages: frames.length, kind: one ? 'drawing' : 'Flip',
             drawn: one && window.SkriblReplayLine ? SkriblReplayLine.drawnMs(frames[0].strokes) : 0,
             over: k.length ? Math.max(...k.map(t => Math.max(t.at, t.end))) - Math.min(...k.map(t => t.at)) : 0 };
  },
  // Its words, its wrap and Plays are saved as they are chosen, as the Pad's.
  changed: () => scheduleSave()
}) : null;
if(window.SkriblRewrap && postUI) setTimeout(() => SkriblRewrap.start({
  load: (d) => applyFlipDraftObject(d), open: (title) => postUI.rewrap(title), toast: (m) => chip(m) }), 0);
/* EDIT (lib/reedit.js): the posted Flip laid on the pad by the draft loader
   (each page's lines undoable, as a draft's are), the sheet a change. */
if(window.SkriblReedit && postUI) setTimeout(() => SkriblReedit.start({
  load: (d) => applyFlipDraftObject(d), ready: (title, caption) => postUI.edit({ title: title, caption: caption }),
  toast: (m) => chip(m) }), 0);
/* A refusal before anything is sent (the page and point budgets): the remedy
   is to change the drawing, so the button keeps its word. */
function showShareError(msg){ if(postUI){ sheetUp(); postUI.refuse(msg); } }
/* DRAWING BACK, NO SHEET (the owner's 2A): Add handed the animation straight
   back (lib/postsheet.js press), so the sheet opens to say why, as the Pad's
   does for a paper (editor_post.js submit). */
function sheetUp(){ if(postUI && !postUI.isOpen()) postUI.open(); }
/* A failure in the sending: the Pad's error state, which offers Try again. */
function showShareFailure(msg){
  if(!postUI) return;
  sheetUp();
  postUI.setState('error');
  postUI.el.statusLabel.textContent = msg;
}
function showShareResult(url, key, payload){
  if(!postUI) return;
  const t = document.getElementById('postTitleInput');
  if(window.SkriblOtherTab) window.SkriblOtherTab.done();   // another tab showing it need not keep it too, as on the Pad
  postUI.setState('success');
  // The sheet's Posted! band says it; the chip peeked out above the sheet.
  postUI.result(url, (t && t.value.trim()) || '', { key: key || null, payload: payload || null });
}

/* ---- opening it ------------------------------------------------------------
   The emptiness check lives HERE, before the sheet opens, so a user is not
   asked for a title and then told there is nothing to share. shareSkribl()
   keeps its own check because it is still reachable directly. ---------------*/
function openShareCompose(){
  // Never fail silently. Every early return below used to leave the user
  // tapping a button that did nothing, with no way to tell whether the app was
  // busy, refusing, or broken.
  if(sharing){ chip('Still posting…'); return; }
  if(nothingToShare()){ chip('Draw something to post'); return; }
  if(playing) stop();
  if(!postUI){
    // The sheet is missing entirely. Say so rather than appear dead, and name
    // it in the console so lib/report.js carries it off the device.
    console.error('[skribl] #postOverlay is missing — cannot open the post sheet');
    chip('Posting is unavailable — please reload');
    return;
  }
  // The sheet, or, drawing back inside a host's composer, the animation
  // straight back to the post (the owner's 2A, lib/postsheet.js press).
  postUI.press();
}
function closeShare(){ if(postUI && postUI.isOpen()) postUI.close(); }
KeyRegistry.register({surface:'flip', label:'close the post sheet',
  keys:['Escape'], scope:()=>!!postUI && postUI.isOpen()});
// Enter in the title field posts; the caption is a textarea and keeps newlines.
const _shareTitle=document.getElementById('postTitleInput');
if(_shareTitle) _shareTitle.addEventListener('keydown',e=>{ if(e.key==='Enter'){ e.preventDefault(); shareSkribl(); } });
function exportPNG(){
  const cv=document.createElement('canvas'); cv.width=CW; cv.height=CH; const c=cv.getContext('2d');
  drawFrameTo(c, frame());
  cv.toBlob(b=>{ if(b) download(b, window.SkriblName ? window.SkriblName.exportName('png', ' page '+(idx+1)) : 'skribl-page-'+(idx+1)+'.png'); }, 'image/png');
}
let exporting=false;
/* THE CREDIT AT THE END (I28: the owner's "Yes to all", Dec 18, to its mock's
   B; lib/exportcredit.js, the Pad's own): where the sheet's Ending says
   Credit, every file but a PNG ends with it. The last page holds 0.7 s, as
   the Pad holds a finished drawing, then settles smaller and the line comes
   in under it; a video's music fades out under it. */
const CREDIT_HOLD_MS = 700;
function creditFor(){
  return window.SkriblCredit ? window.SkriblCredit.ready(window.SkriblCredit.from(document)) : Promise.resolve(null);
}
function creditPicture(from, w, h){
  const pic=document.createElement('canvas'); pic.width=w; pic.height=h; pic.getContext('2d').drawImage(from,0,0); return pic;
}
async function exportGIF(){
  try{ await skriblLoadVendor('gifenc'); }
  catch(e){ chip('GIF encoder didn\u2019t load — check your connection'); return; }
  const G=window.gifenc;
  if(!(G && G.GIFEncoder && G.quantize && G.applyPalette)){ chip('GIF export needs gifenc.min.js'); return; }
  if(exporting) return; if(!frames.length){ chip('Draw something first'); return; }
  exporting=true; exportShow('Rendering GIF…');
  try{
    const ending=await creditFor();
    // Size now comes from the export sheet. Before v108 this was a hardcoded
    // 480px cap with no way out; 'full' is the new default, so a GIF is native
    // resolution unless the user asks for smaller.
    const _d=exDims(); const outW=_d.w, outH=_d.h;
    const r=exRange();
    const full=document.createElement('canvas'); full.width=CW; full.height=CH; const fc=full.getContext('2d');
    const out=document.createElement('canvas'); out.width=outW; out.height=outH; const octx=out.getContext('2d');
    const enc=G.GIFEncoder();
    // GIF stores delay in centiseconds. Rounding ms->cs per frame made a held
    // page drift (3 x 83ms = 249ms -> 25cs, not 24), so quantise to whole
    // centiseconds FIRST and multiply after. Identical output at hold 1.
    const csBase=Math.max(1, Math.round(100/fps)); const delay=csBase*10;
    // GIF background toggle (shared export sheet): 'transparent' keys out the bg
    // for crisp 1-bit-alpha line art; 'color' bakes the pad background as before.
    const transparent=(gifBgMode==='transparent');
    const fmt=transparent?'rgba4444':'rgb565';
    /* A PAGE THAT DRAWS ITSELF DRAWS ITSELF IN THE GIF TOO (after v328): it
     * painted whole, so the GIF never showed what Draw on previews, nor the
     * dot. The video's units (exportUnits): one GIF frame per tick while a
     * page draws, and a still page one frame held as long as its ticks. */
    const _order=[];
    for(const u of exportUnits(r.from-1, r.to-1)){
      const still=!frameDraw(frames[u.i]), last=_order[_order.length-1];
      if(still && last && last.still && last.i===u.i && last.n<frameHold(frames[u.i])) last.n++;
      else _order.push({ i:u.i, prog:still ? undefined : u.prog, still, n:1 });
    }
    function writeImg(img, ms, first){
      const palette=G.quantize(img.data,256,{format:fmt, oneBitAlpha:transparent});
      const index=G.applyPalette(img.data,palette,fmt);
      const opts={palette,delay:ms}; if(first) opts.repeat=0;   // loop forever
      if(transparent){ let tIdx=palette.findIndex(c=>c.length>3&&c[3]===0); if(tIdx<0) tIdx=0; opts.transparent=true; opts.transparentIndex=tIdx; opts.dispose=2; }
      enc.writeFrame(index,outW,outH,opts);
    }
    for(let k=0;k<_order.length;k++){ const i=_order[k].i, prog=_order[k].prog;
      if(_exportAbort){ exportHide(); chip('Export cancelled'); exporting=false; return; }
      // ink only (the page's and the one under it, each with its paint as it rests), on transparent
      if(transparent){ _flipFile++; try{ fc.clearRect(0,0,CW,CH); drawUnderPage(fc, i); paintRevealed(fc, frames[i], prog); } finally { _flipFile--; } }
      else { drawFrameTo(fc, frames[i], prog); }
      octx.clearRect(0,0,outW,outH); octx.drawImage(full,0,0,outW,outH);
      writeImg(octx.getImageData(0,0,outW,outH), delay*_order[k].n, k===0);
      exportSet(((k+1)/_order.length)*(ending ? 0.8 : 1));
      if((k&1)===0) await new Promise(r=>setTimeout(r,0));               // yield so the UI stays responsive
    }
    // THE CREDIT AT THE END: the last page held, then the ending, a frame
    // each 1/15 s while anything moves and the rest held in one.
    if(ending){
      const pic=creditPicture(out, outW, outH), ends=window.SkriblCredit.steps(15);
      writeImg(octx.getImageData(0,0,outW,outH), CREDIT_HOLD_MS, false);
      for(let e=0;e<ends.length;e++){
        if(_exportAbort){ exportHide(); chip('Export cancelled'); exporting=false; return; }
        window.SkriblCredit.paint(octx, outW, outH, ends[e].t, { credit:ending, picture:pic, paper:transparent ? null : bgColor, chip:bgColor });
        writeImg(octx.getImageData(0,0,outW,outH), ends[e].ms, false);
        exportSet(0.8+0.2*((e+1)/ends.length));
        if((e&3)===0) await new Promise(r=>setTimeout(r,0));
      }
    }
    enc.finish();
    const waits=download(new Blob([enc.bytes()],{type:'image/gif'}), window.SkriblName ? window.SkriblName.exportName('gif') : 'skribl-flip.gif')==='ready';
    exportSet(1,'Done!'); setTimeout(exportHide,500); if(!waits) chip('GIF exported');
  }catch(err){ console.error('GIF export failed:', err); exportHide(); chip('GIF export failed'); }
  exporting=false;
}

/* ---- the video: seen first (the owner's "all yes", Dec 22) ----
   Video opens the page the Pad's opens (lib/videopage.js), its pages turning in
   the frame with the song; that page makes the file. What paints them is
   flip_video.js, and both come at the first tap. */
// Mirrors that page's decision WITHOUT side effects, so the export sheet can
// name the format the user will actually receive. The Pad has had this since it
// shipped; Flip did not, so "Video" silently produced WebM on any browser without
// WebCodecs H.264 — the user picked one thing and got another.
// Cheap on purpose: no loop buffer is built. aacSupported() only needs the sample
// rate and channel count, which the trimmed loop inherits from currentAudioBuffer.
async function expectedVideoFormat(){
  try{
    // Label only — do NOT load the muxer here. This runs when the export sheet
    // opens; fetching 32 KB to choose between the words "MP4" and "WebM" would
    // just move the cost from every page load to every sheet open. Presence of
    // the deployed URL answers it. The video's page loads it for real.
    if(!(window.Mp4Muxer || (window.SKRIBL_VENDOR && window.SKRIBL_VENDOR.mp4muxer))) return 'WebM';
    if(typeof VideoEncoder==='undefined' || typeof VideoFrame==='undefined') return 'WebM';
    const w=CW&~1, h=CH&~1; if(w<2||h<2) return 'WebM';
    if(!(await window.SkriblMp4.pickAvcCodec(w,h))) return 'WebM';
    // Music on? MP4 needs AAC as well, or the video's page goes to WebM
    // rather than ship a silent MP4 — so the label must bail the same way.
    const hasAudio = !!musicData && musicEnabled && !!currentAudioBuffer;
    if(hasAudio && !(await window.SkriblMp4.aacSupported(currentAudioBuffer.sampleRate, currentAudioBuffer.numberOfChannels))) return 'WebM';
    return 'MP4';
  }catch(e){ return 'WebM'; }
}

let videoPage=null;
function wantsMusic(){ return !!musicData && musicEnabled && !!currentAudioBuffer; }
async function openVideo(){
  if(playing) stop();
  if(previewingLoop) stopLoopPreview();
  const b=document.getElementById('exportVideo');
  b.setAttribute('aria-busy','true');
  try{
    await Promise.all(['videopage','flipvideo','videorecord'].map(n=>skriblLoadVendor(n)));
    if(!videoPage) videoPage=window.SkriblFlipVideo({
      credit:creditFor, hold:CREDIT_HOLD_MS, song:()=>musicName, wantsMusic, loopNow:_loopNow, ctx:()=>audioCtx, unlock:()=>_waLoop.unlock(),
      loop:(song)=>(song && song(_loopNow())) || buildLoopAudioBuffer(),
      bar:()=>(wantsMusic() && musicTempo && musicTempo.bpm>0 ? 60/musicTempo.bpm*(musicTempo.bar||4) : 0),
      sheet:exportSheet, close:closeExportSheet, say:chip, handOver:(blob,name,dims)=>download(blob,name,dims)==='ready' });
  }catch(e){ chip('That didn\u2019t load. Check your connection and try again.'); return; }
  finally{ b.removeAttribute('aria-busy'); }
  if(exportOverlay.classList.contains('open')) await videoPage.open();   // unless put away while it came
}

/* ---- menu open/close + item wiring + state sync ---- */
const moreBtn=document.getElementById('moreBtn'), moreMenu=document.getElementById('moreMenu');
// Canvas size picker. Lives in the ⋯ menu because it is a document property, not
// a tool. Disabled during playback so the stage can't resize mid-animation.
const canvasSeg=document.getElementById('canvasSeg'), canvasSegNote=document.getElementById('canvasSegNote');
function syncCanvasSeg(){
  if(!canvasSeg) return;
  const id=currentSizeId();
  [...canvasSeg.querySelectorAll('button')].forEach(b=>b.classList.toggle('on', b.dataset.size===id));
  // A size no preset names lights no option, which read as broken. Say what it
  // is instead, as the Pad's note does (the pick-one census).
  if(canvasSegNote){
    canvasSegNote.hidden = id!=='custom';
    canvasSegNote.textContent = id==='custom' ? (Math.round(CW)+' \u00d7 '+Math.round(CH)+' \u00b7 custom size') : '';
  }
}
if(canvasSeg) canvasSeg.addEventListener('click', e=>{
  const b=e.target.closest('button'); if(!b || playing) return;
  if(dbHeld('shape', b)) return;   // her shape, drawing back
  const preset=FLIP_SIZES.find(x=>x.id===b.dataset.size); if(!preset) return;
  if(applyCanvasSize(preset.w, preset.h)) chip('Canvas '+preset.label+' \u00b7 drawings keep their position');
  syncCanvasSeg();
});
if(moreBtn) moreBtn.addEventListener('click', ()=>requestAnimationFrame(syncCanvasSeg));
// --- media drawer controls ---
const photoUploadBtn=document.getElementById('photoUploadBtn'), photoToggle=document.getElementById('photoToggle'), photoRemove=document.getElementById('photoRemove');
const photoDetail=document.getElementById('photoDetail');
const photoFitGroup=document.getElementById('photoFitGroup');
const repositionBtn=document.getElementById('repositionBtn'), repositionHint=document.getElementById('repositionHint');
const photoZoomRow=document.getElementById('photoZoomRow'), photoZoomEl=document.getElementById('photoZoom'), photoZoomVal=document.getElementById('photoZoomVal');
const photoOpacityEl=document.getElementById('photoOpacity'), photoOpacityVal=document.getElementById('photoOpacityVal');
const photoBlurEl=document.getElementById('photoBlur'), photoBlurVal=document.getElementById('photoBlurVal');
const resetPhotoBtn=document.getElementById('resetPhotoBtn');
function setFill(el){ const mn=+el.min,mx=+el.max; el.style.setProperty('--slider-fill', (mx>mn?((+el.value-mn)/(mx-mn)*100):0)+'%'); }

const photoTabDot=document.getElementById('photoTabDot'), musicTabDot=document.getElementById('musicTabDot');
function syncPhotoUI(){
  const hasImg=!!bgImage;
  photoUploadBtn.classList.toggle('loaded', hasImg);
  photoRemove.hidden=!hasImg; photoDetail.hidden=!hasImg;
  photoToggle.classList.toggle('on', photoEnabled); photoToggle.setAttribute('aria-checked', String(photoEnabled));
  photoTabDot.hidden = !hasImg;                                                       // green dot when an image is set
  // Compared through the shared normaliser, not by string equality: this row's
  // third button is data-fit="fill" on Flip and data-fit="stretch" on Pad, so a
  // raw === left NO button active whenever photoFit held the other spelling.
  const _pf = window.SkriblPhotoFit.normalise(photoFit);
  [...photoFitGroup.querySelectorAll('.photo-fit-btn')].forEach(b=>b.classList.toggle('active', !!(window.SkriblPhotoFit.normalise(b.dataset.fit)===_pf)));
  const isCover = photoFit==='cover';
  photoZoomRow.style.display = isCover ? '' : 'none';
  repositionBtn.style.display = isCover ? '' : 'none';
  if(!isCover){ reposMode=false; }
  repositionBtn.classList.toggle('active', reposMode); repositionBtn.setAttribute('aria-pressed', String(reposMode));
  repositionHint.hidden = !reposMode || !hasImg;
  photoZoomEl.value=Math.round(photoZoom*100); photoZoomVal.textContent=Math.round(photoZoom*100)+'%'; setFill(photoZoomEl);
  photoOpacityEl.value=Math.round(photoOpacity*100); photoOpacityVal.textContent=Math.round(photoOpacity*100)+'%'; setFill(photoOpacityEl);
  photoBlurEl.value=photoBlur; photoBlurVal.textContent=photoBlur+'px'; setFill(photoBlurEl);
  // The file row (lib/pendingcards.js, shared with the Pad): name, "Behind the
  // drawing · Fill" and the thumbnail. bgImage is the data URL setBgImage has
  // just assigned; bgImageObj loads later, so it is not the source.
  if(window.SkriblPendingCards) window.SkriblPendingCards.renderRow('photo', { name: imageName, src: bgImage, fit: photoFit, on: photoEnabled });
}
function syncMusicUI(){
  const hasMus=!!musicData;
  musicUploadBtn.classList.toggle('loaded', hasMus);
  musicRemove.hidden = !hasMus;
  musicToggle.classList.toggle('on', musicEnabled); musicToggle.setAttribute('aria-checked', String(musicEnabled));
  musicDetail.hidden = !hasMus;
  musicTabDot.hidden = !hasMus;
  if(hasMus) updateTrimUI();
  // The file row: name and "Loops under the flip · 0:08". The length only
  // once THIS track has decoded: a payload applied over another one nulls the
  // buffer but leaves the old track's audioDuration until its own decode lands.
  if(window.SkriblPendingCards) window.SkriblPendingCards.renderRow('music', { name: musicName, dur: currentAudioBuffer ? audioDuration : 0, on: musicEnabled, song: window.SkriblMusicDrawer && window.SkriblMusicDrawer.songOf({ start:trimStart, end:trimEnd, duration:audioDuration }) });
}
// updateToolState last: a background image alone is something to post, and every
// path that adds or removes one ends here (setBgImage, removeBgImage, the
// autosave spill restore), while none of them touches a stroke.
function syncMediaUI(){ syncPhotoUI(); syncMusicUI(); refreshPendingCards(); if(typeof updateToolState==='function') updateToolState(); }

// The Draw/Image/Music drawers are shared partials, so Flip already HAS the Pad's
// #musicPending / #photoPending re-add cards in its DOM — it just never drove them.
// Runs last inside syncMediaUI, because syncPhotoUI/syncMusicUI reset the tab dots.
function refreshPendingCards(){
  // Drawn by lib/pendingcards.js, shared with the Pad; Flip hands in its state.
  if(!window.SkriblPendingCards) return;
  window.SkriblPendingCards.render({
    music:{ meta: pendingMusicMeta, loaded: !!musicData, has: !!musicData },
    photo:{ meta: pendingPhotoMeta, loaded: !!bgImage, has: !!bgImage },
  });
}

// image controls
photoUploadBtn.addEventListener('click',(e)=>{ if(e.target.closest('.dropzone-remove')||e.target.closest('.layer-toggle')) return; if(!photoUploadBtn.classList.contains('loaded')) imageInput.click(); });
photoRemove.addEventListener('click',(e)=>{ e.stopPropagation(); imageSelectionSeq++; removeBgImage(); });
photoToggle.addEventListener('click',(e)=>{ e.stopPropagation(); photoEnabled=!photoEnabled; redrawAll(); syncPhotoUI(); scheduleSave(); });
photoFitGroup.addEventListener('click',e=>{ const b=e.target.closest('.photo-fit-btn'); if(!b) return; photoFit=b.dataset.fit; redrawAll(); syncPhotoUI(); scheduleSave(); });
repositionBtn.addEventListener('click',()=>{ if(photoFit!=='cover') return; reposMode=!reposMode; syncPhotoUI(); });
// A slider passes many values on its way, and every tile is painted over the
// photo (_backdropSig): the page follows each step, the tiles once it rests.
// Each step painted all of them: 66 ms on 31 pages at this box's pace, 284
// with the CPU 4x slower.
let _thumbsSoon = 0;
function thumbsSoon(){ clearTimeout(_thumbsSoon); _thumbsSoon = setTimeout(refreshAllThumbs, 150); }
photoZoomEl.addEventListener('input',()=>{ photoZoom=(+photoZoomEl.value)/100; photoZoomVal.textContent=photoZoomEl.value+'%'; setFill(photoZoomEl); render(); thumbsSoon(); scheduleSave(); });
photoOpacityEl.addEventListener('input',()=>{ photoOpacity=(+photoOpacityEl.value)/100; photoOpacityVal.textContent=photoOpacityEl.value+'%'; setFill(photoOpacityEl); render(); thumbsSoon(); scheduleSave(); });
photoBlurEl.addEventListener('input',()=>{ photoBlur=+photoBlurEl.value; photoBlurVal.textContent=photoBlur+'px'; setFill(photoBlurEl); render(); thumbsSoon(); scheduleSave(); });
resetPhotoBtn.addEventListener('click',()=>{ photoFit='cover'; photoOpacity=1; photoBlur=0; photoZoom=1; photoOffX=0.5; photoOffY=0.5; reposMode=false; photoEnabled=true; redrawAll(); syncPhotoUI(); scheduleSave(); });

// ===== music component: the drawer is lib/musicdrawer.js, shared with the Pad =====
const musicUploadBtn=document.getElementById('musicUploadBtn');
const musicDetail=document.getElementById('musicDetail'), musicToggle=document.getElementById('musicToggle'), musicRemove=document.getElementById('musicRemove');
const updateSliderFill = setFill;

// The single choke point for the loop: every path (load, draft restore,
// re-add, drag) lands here, so the longest a stretch may be (lib/looptrim.js,
// a whole song's ten minutes) can't be bypassed by any of them. The drawer paints from the clamped loop (lib/musicdrawer.js: the
// timeline, the lines and the picks).
function updateTrimUI(){
  if(!Number.isFinite(audioDuration) || audioDuration<=0) return;
  if(!Number.isFinite(trimStart)) trimStart=0;
  if(trimEnd==null || !Number.isFinite(trimEnd)) trimEnd=Math.min(audioDuration, trimStart+Math.min(NEW_LOOP_SECONDS,audioDuration));
  const minLoop=0.01;
  trimStart=Math.max(0, Math.min(trimStart, Math.max(0,audioDuration-minLoop)));
  trimEnd=Math.max(trimStart+minLoop, Math.min(trimEnd, audioDuration));
  if(trimEnd-trimStart>window.SkriblLoopTrim.MAX_LOOP_SECONDS) trimEnd=trimStart+window.SkriblLoopTrim.MAX_LOOP_SECONDS;
  if(typeof syncMusicDrawer==='function') syncMusicDrawer();
}

// The GIF pill is built by script; this hands it to lib/segslider.js, which
// gives it its one pill and keeps it placed.
function attachSegSlider(group){ if(window.SkriblSegSlider) window.SkriblSegSlider.attach(group); }

// THE DRAWER'S CONTROLS ARE lib/musicdrawer.js's, one copy shared with the Pad
// (owner: "it needs to be the same music editor on both pad and flip"): the
// one view and More, the timeline and the Restart view, the nudges, Smooth
// restart, Cut on silence, Fit my animation, the hear buttons, Tap the beat
// and the switch. Flip hands it its own state; its Play keeps its own pace
// and loops (F1).
let previewingLoop=false;   // stopMusic and openVideo read it
musicDrawer = window.SkriblMusicDrawer ? window.SkriblMusicDrawer.wire({
  trim: ()=>({ start:trimStart, end:(trimEnd!=null?trimEnd:audioDuration), duration:audioDuration }),
  setTrim: (start, end)=>{ trimStart=start; trimEnd=end; },
  crossfade: ()=>loopCrossfadeMs,
  setCrossfade: (ms)=>{ loopCrossfadeMs=ms; },
  cut: ()=>loopCutOnSilence,
  setCut: (on)=>{ loopCutOnSilence=!!on; },
  hasTrack: ()=>!!musicData && audioDuration>0,
  refresh: updateTrimUI,
  dock: ()=>document.querySelector('.flip-tools'),
  // The timeline's lane: one pass of the pages as they play (lib/holdtiming.js
  // plan: each at its own length, a loop's stretch as many times as it runs),
  // numbered, and the part that goes round again (for a forever loop, the
  // stretch; else the whole pass). Nothing drawn, no lane.
  lane: ()=>{
    if(!frames.some(f=>f.strokes.length) || !window.SkriblHold) return { seconds:0, marks:[] };
    const p=window.SkriblHold.plan(frames, fps, docLoop), c=p.cycle/1000;
    const marks=p.slots.map((pg,i)=>[p.starts[i]/1000, (p.starts[i]+p.ms[pg])/1000, pg+1]);
    return { seconds:c, marks, again: p.forever ? { from:p.introMs/1000, period:p.stretchMs/1000 } : { from:0, period:c } };
  },
  laneKey: ()=>frames.length+':'+fps+':'+JSON.stringify(docLoop||null)+':'+frames.map(f=>(f.hold||1)+(f.strokes.length?'i':'')).join(','),
  // Each page in the lane as its own little picture: the strip's thumbnail,
  // as the strip keeps it (repainted only when the page changes), or past the
  // cache's budget the strip's own tile, painted when the page last changed
  // (a lane painted every frame never paints a page itself); and the lane
  // taller for them, 34px over a box of its own height and 52px over one
  // twice as tall, growing with it (lib/musictimeline.js).
  pageArt: (n)=>{
    const f=frames[n-1]; if(!f) return null;
    const hit=_thumbCache.get(f); if(hit && hit.sig===_thumbSig(f)) return hit.cv;
    const el=_tiles()[n-1], cv=el && el.querySelector('canvas');
    return cv && cv.width ? cv : null;
  },
  laneHeight: (box, base)=>Math.round(34 + 18*Math.max(0, Math.min(1, (box-base)/base))),
  changed: scheduleSave,
  // One pass as it plays: each page at its own length (holds, drawing pages),
  // a loop's stretch as many times as it runs (lib/holdtiming.js plan). It was
  // pages over fps, as if every page were one frame. Nothing drawn, nothing to
  // match, as on the Pad.
  drawingSeconds: ()=>!frames.some(f=>f.strokes.length) ? 0
    : window.SkriblHold ? window.SkriblHold.plan(frames, fps, docLoop).cycle/1000 : frames.length/fps,
  // A new song starts on its first 20 seconds, not one turn of the
  // animation: that is a second or two, and a loop that short stutters.
  fitsByDefault: false,
  playButton: ()=>playBtn,
  audio: ()=>{ ensureAudio(); return audioEl; },
  buffer: ()=>currentAudioBuffer,
  loop: { start:startWebAudioLoop, stop:stopWebAudioLoop, playing:()=>_waLoop.playing(), elapsed:()=>_waLoop.elapsed(), duration:()=>_waLoop.duration(), latency:()=>_waLoop.latency(), ctx:()=>audioCtx },
  clip: buildTrimmedLoopWav,
  playing: ()=>playing,
  setPreviewing: (on)=>{ previewingLoop=on; },
  enabled: ()=>musicEnabled,
  setEnabled: (on)=>{ musicEnabled=on; },
  musicOn: startMusic,
  musicOff: stopMusic,
  syncRow: syncMusicUI,
  tempo: ()=>musicTempo,
  setTempo: (t)=>{ musicTempo=t; },
  // The drawer's notes, as the Pad's toast says them: the chip under the header.
  say: (words, action)=>chip(words, action),
}) : null;
function stopLoopPreview(){ if(musicDrawer) musicDrawer.stopPreview(); }
function setCrossfadeUI(){ if(musicDrawer) musicDrawer.syncCrossfade(); }
function syncMusicDrawer(){ if(musicDrawer) musicDrawer.sync(); }
function resetMusicView(){ if(musicDrawer) musicDrawer.resetView(); }

// upload / toggle / remove
musicUploadBtn.addEventListener('click',(e)=>{ if(e.target.closest('.dropzone-remove')||e.target.closest('.layer-toggle')) return; if(!musicUploadBtn.classList.contains('loaded')) musicInput.click(); });
// THE BIN'S WAY BACK, as the Pad's (editor_music.js, which says why): the
// person's own tap on the bin offers an Undo that puts the song back as it
// was, its loop and the loop's own Undo with it (lib/musicdrawer.js binned);
// the next save writes it again. New Skribl's clear calls removeMusic itself,
// and has its own Undo.
let flipBinAgain = false;
function putMusicBack(k){
  if(musicData || k.gen!==flipDocGen) return;
  musicSelectionSeq++;   // a decode still on its way belongs to another song
  forgetMusicBytes(); if(k.blob){ musicBlob=k.blob; musicBlobFor=k.data; }   // its bytes come back with it
  musicData=k.data; musicName=k.name; currentAudioBuffer=k.buffer; audioDuration=k.duration; trimStart=k.start; trimEnd=k.end;
  loopCrossfadeMs=k.ms; musicTempo=k.tempo; loopCutOnSilence=k.cut; musicEnabled=k.enabled; audioEl=null; musicFresh=false;
  setCrossfadeUI(); syncMediaUI(); fileCame();
}
function binMusicAgain(){
  flipBinAgain = true;
  try{ if(window.SkriblPendingCards && window.SkriblPendingCards.removeNow) window.SkriblPendingCards.removeNow('music'); else musicRemove.click(); }
  finally{ flipBinAgain = false; }
}
musicRemove.addEventListener('click',(e)=>{ e.stopPropagation();
  const kept = (e.isTrusted || flipBinAgain) && musicDrawer && musicData && currentAudioBuffer && audioDuration>0
    ? { data:musicData, blob:musicBlob, name:musicName, buffer:currentAudioBuffer, duration:audioDuration, start:trimStart, end:trimEnd,
        ms:loopCrossfadeMs, tempo:musicTempo, cut:loopCutOnSilence, enabled:musicEnabled, gen:flipDocGen }
    : null;
  removeMusic();
  if(kept) musicDrawer.binned({ put:()=>putMusicBack(kept), drop:binMusicAgain });
});
// Flip had no drag-and-drop at all; the empty rows now say "or drop one here".
// A drop anywhere on the media card goes to the open drawer's input once it is
// the right kind of file (lib/pendingcards.js bindDrops, shared with the Pad):
// the change handlers above do the rest, as they do for the picker.
if(window.SkriblPendingCards) window.SkriblPendingCards.bindDrops({
  card: 'mediaCard', current: ()=>_flipDrawerCtl.current(),
  inputs: { photo: 'imageInput', music: 'musicInput' }, say: (msg)=>chip(msg)
});
// A song or a photo landing grows the card past what opening it revealed; the
// shared lib brings its end back on screen (lib/drawerdetent.js followGrowth).
if(window.SkriblDrawerDetent && window.SkriblDrawerDetent.followGrowth) window.SkriblDrawerDetent.followGrowth(
  document.getElementById('mediaCard'), {
    current: ()=>{ const c=_flipDrawerCtl.current(); return c==='photo'||c==='music' ? c : null; },
    dock: document.querySelector('.flip-tools')
  });

// overflow menu (save/load/export)
const moreScrim=document.getElementById('moreScrim');
// Your Skribls is the profile page since v304 (/library); the menu row is a
// link. The post-time record and the recovery-key panel stay here.
window._skriblPostedUI = null;
function openMenu(){ if(window._skriblSyncHintToggle) window._skriblSyncHintToggle();
  if(window.SkriblMenuPages) window.SkriblMenuPages.reset();   // every opening starts on the main page
  if(window._skriblSyncThemeToggle) window._skriblSyncThemeToggle();
  if(window.SkriblSheetSwipe) window.SkriblSheetSwipe.cancelSlide(moreMenu);
  moreMenu.hidden=false; if(moreScrim) moreScrim.hidden=false; moreBtn.classList.add('on'); moreBtn.setAttribute('aria-expanded','true');
  // AFTER the unhide, or focus() lands on a hidden node. The menu declares
  // aria-modal="true" (v291) and lib/modalfocus.js is what makes that true:
  // focus moves in, Tab stays inside, and closeMenu() hands it back to #moreBtn.
  if(window.SkriblModal) window.SkriblModal.open(moreMenu, moreBtn); }
function closeMenu(){ if(moreMenu._slideT) return;   // already easing away
  if(window.SkriblModal) window.SkriblModal.close(moreMenu);
  // On a phone it eases down with its dim, then hides (lib/sheetswipe.js).
  const gone=()=>{ moreMenu.hidden=true; if(moreScrim) moreScrim.hidden=true; };
  if(window.SkriblSheetSwipe && !moreMenu.hidden) window.SkriblSheetSwipe.slideOut(moreMenu,{fade:[moreScrim],done:gone}); else gone();
  moreBtn.classList.remove('on'); moreBtn.setAttribute('aria-expanded','false'); document.dispatchEvent(new CustomEvent('skribl:menu-closed')); }
// A menu easing away is closed as far as the button is concerned: a quick
// second tap brings it back rather than being swallowed by the slide.
moreBtn.addEventListener('click',e=>{ e.stopPropagation(); ((moreMenu.hidden||moreMenu._slideT)?openMenu:closeMenu)(); });
document.addEventListener('click',e=>{ if(!moreMenu.hidden && !e.target.closest('#moreMenu') && !e.target.closest('#moreBtn')) closeMenu(); });
// Escape closes it too. Every other dismissible surface here already does this
// — the export sheet, the tune panel, the help drawer, and Pad's own menu — so
// this menu was the only one that trapped you. It mattered less before it had
// a scrim; now a full-screen dim with no keyboard exit is a dead end.
KeyRegistry.register({surface:'flip', label:'close the overflow menu',
  keys:['Escape'], scope:()=>!moreMenu.hidden});
document.addEventListener('keydown',e=>{ if(e.key==='Escape' && !moreMenu.hidden) closeMenu(); });
// And the scrim is a click target in its own right: dimming the page implies
// tapping the dim area dismisses it, which the document handler above only
// achieves incidentally.
if(moreScrim) moreScrim.addEventListener('click',()=>closeMenu());
// Tap the grabber or swipe the sheet down (lib/sheetswipe.js), as on Pad.
if (window.SkriblSheetSwipe) window.SkriblSheetSwipe.attach(moreMenu, { handle: moreMenu.querySelector('.menu-handle'), close: closeMenu });
// Bound as early as the function exists, not near the end of the file. Even
// with bindEl() guarding each lookup, a throw ANYWHERE above here would still
// have prevented this line from running — and share doing nothing is the worst
// failure in the app, because it is the whole point of it.
// Tips toggle. Turning them back ON also forgets what has been seen, or the
// switch would silently do nothing for anyone who had already dismissed them.
(function(){
  const seg=document.getElementById('hintSeg');
  if(!seg || !window.SkriblHints) return;
  function sync(){
    const on=window.SkriblHints.isEnabled();
    seg.querySelectorAll('button').forEach(b=>b.classList.toggle('on', (b.dataset.hints==='on')===on));
  }
  seg.addEventListener('click',e=>{
    const b=e.target.closest('button'); if(!b) return;
    if(b.dataset.hints==='on') window.SkriblHints.reset();
    else window.SkriblHints.setEnabled(false);
    sync();
  });
  // Re-read on every open, not once at load. The stored state can change from
  // anywhere — another tab, a reset — and a switch showing the opposite of
  // what is stored is worse than no switch.
  window._skriblSyncHintToggle = sync;
  sync();
})();

// Theme switch — the SAME stored setting as Pad's. lib/theme.js owns the key
// and the <html> attribute; this is only the control that drives it.
(function(){
  const seg=document.getElementById('themeSeg');
  if(!seg || !window.SkriblTheme) return;
  function sync(){
    const mode=window.SkriblTheme.mode();   // the CHOICE (system|dark|light), not the effective mode
    seg.querySelectorAll('button').forEach(b=>b.classList.toggle('on', b.dataset.theme===mode));
  }
  seg.addEventListener('click',e=>{
    const b=e.target.closest('button'); if(!b || !b.dataset.theme) return;
    window.SkriblTheme.set(b.dataset.theme);
  });
  // Driven by the lib, not by the click, so a change made in another tab moves
  // this switch too — the setting is per browser, not per page.
  window.SkriblTheme.onChange(sync);
  window._skriblSyncThemeToggle = sync;
  sync();
})();

bindEl('postBtn', 'click', openShareCompose);
// Name it as part of saving — the drawer's button reads "Save as a file", the
// menu's words, as on the Pad. Named, because the Post sheet offers the same
// file when an animation is too long.
function openSaveBackup(){
  if(window.SkriblName && window.SkriblName.open){ window.SkriblName.open({label:'Save as a file', onConfirm:saveDraft}); }
  else { saveDraft(); } }
bindEl('miSave', 'click',()=>{ closeMenu(); openSaveBackup(); });
bindEl('miLoad', 'click',()=>{ closeMenu(); draftInput.click(); });
/* ---- Export sheet: the Pad's shared chooser (_skribl_export.html), wired to
   Flip's existing encoders. The menu's "Export…" opens it; each format runs the
   same proven export fn (which keeps its own #flipExport progress overlay). The
   GIF background segment (Background color | Transparent) sets gifBgMode, which
   exportGIF() honours. Mirrors app.js's openExport/closeExport semantics. ---- */
let gifBgMode='color';   // 'color' | 'transparent'
let _exFmtToken=0;       // invalidates in-flight format probes when the sheet reopens
const exportOverlay=document.getElementById('exportOverlay');
const exportSheet=document.getElementById('exportSheet');
let _exCloseT=null;
function openExportSheet(){
  closeMenu();
  // Seed the file-name field from the title (lib/nametab.js).
  if(window.SkriblName && window.SkriblName.seedExport) window.SkriblName.seedExport();
  const single=frames.length<2;
  const vBtn=document.getElementById('exportVideo'), vDesc=document.getElementById('exportVideoDesc');
  const vTitle=vBtn?vBtn.querySelector('.export-opt-title'):null;
  if(vBtn){
    vBtn.disabled=single;
    const baseDesc = (musicData&&musicEnabled)?'Your animation, with music':'Your animation';
    if(vDesc) vDesc.textContent = single ? 'Add a page or two to export a video' : baseDesc;
    if(vTitle) vTitle.textContent='Video';
    if(!single && vTitle){
      // Async probe. _exFmtToken guards against a stale result landing after the
      // sheet was closed and reopened in a different state.
      const token = ++_exFmtToken;
      expectedVideoFormat().then(fmt=>{
        if(token!==_exFmtToken) return;
        // Container in the TITLE only; the description keeps the tradeoff.
        vTitle.textContent='Video ('+fmt+')';
      }).catch(()=>{});
    }
  }
  const gifBtn=document.getElementById('exportGif'), gifDesc=document.getElementById('exportGifDesc'), gifToggle=document.getElementById('exportGifToggle');
  // Availability is 'the server has the file', not 'it is already in memory':
  // gifenc is fetched on the click now. See _skribl_vendor.html.
  const gifReady=!!(window.gifenc && window.gifenc.GIFEncoder)
    || !!(window.SKRIBL_VENDOR && window.SKRIBL_VENDOR.gifenc);
  if(gifBtn){
    if(single){ gifBtn.disabled=true; if(gifDesc) gifDesc.textContent='Add a page or two to export a GIF'; if(gifToggle) gifToggle.hidden=true; }
    else if(!gifReady){ gifBtn.disabled=true; if(gifDesc) gifDesc.textContent='GIF encoder didn\u2019t load — try reloading'; if(gifToggle) gifToggle.hidden=true; }
    else { gifBtn.disabled=false; if(gifDesc) gifDesc.textContent='Your animation — loops, no sound'; if(gifToggle) gifToggle.hidden=false; }
  }
  syncExportOptions();
  clearTimeout(_exCloseT);
  exportOverlay.hidden=false;
  requestAnimationFrame(()=>{ exportOverlay.classList.add('open');
    // Focus AFTER the reveal (modalfocus skips anything with no offsetParent).
    // The sheet declares aria-modal; this is what makes it true on Flip — the
    // Pad's editor_export.js has done the same since v279 (v292, SK-AUD-002).
    if(window.SkriblModal) window.SkriblModal.open(exportSheet);
  });
}
// Export options UI. Page numbers are 1-based and clamped on every edit, so the
// inputs can never hold a range the encoders would have to defend against —
// exRange() still clamps as a backstop, since it is the shared contract.
const exSizeSeg=document.getElementById('exportSizeSeg');
const exFromEl=document.getElementById('exportFrom');
const exToEl=document.getElementById('exportTo');
const exNoteEl=document.getElementById('exportRangeNote');
const exLoopsSeg=document.getElementById('exportLoopsSeg');
const exLoopsNote=document.getElementById('exportLoopsNote');
const exDimEl=document.getElementById('exportDimNote');
// Size and Loops carry their pills like every seg: lib/segslider.js places them
// when the sheet gains layout and follows the class set below. (A one-shot
// placer here bailed inside the hidden sheet and left the pills at opacity 0;
// its fallback was shadowed by the fps placer's name, so it moved the wrong pill.)
function syncExportOptions(){
  const n=frames.length;
  if(!exToEl||!exFromEl) return;
  if(!exTo || exTo>n) exTo=n;
  const r=exRange();
  exFrom=r.from; exTo=r.to;
  exFromEl.max=n; exToEl.max=n;
  exFromEl.value=r.from; exToEl.value=r.to;
  // Two readouts, each under the control it describes. These were one combined
  // string under Pages, which put the output dimensions — the thing Size
  // changes — beneath the wrong control, and read as a fragment once it wrapped.
  if(exDimEl) exDimEl.textContent=exSizeLine();
  if(exLoopsNote){
    const one=exLoopSeconds(), tot=one*exTurns();
    // State the resulting length, because the header badge shows ONE pass and
    // the file has always contained more than that.
    exLoopsNote.textContent = (frames.length>1)
      ? exLoopsLine(tot)
      : ('Single page \u2014 nothing to loop');
  }
  const song=exSongSeconds()>0;
  if(exLoopsSeg) exLoopsSeg.querySelectorAll('button').forEach(b=>{
    if(b.dataset.loops==='song') b.hidden=!song;
    b.classList.toggle('on', song && exSong ? b.dataset.loops==='song' : +b.dataset.loops===exLoops); });
  if(exNoteEl){
    exNoteEl.textContent = (r.count===n)
      ? ('All '+n+' page'+(n===1?'':'s'))
      : (r.count+' of '+n+' page'+(n===1?'':'s'));
  }
}
function onExRangeInput(){
  exFrom=parseInt(exFromEl.value,10)||1;
  exTo=parseInt(exToEl.value,10)||frames.length;
  syncExportOptions();
}
if(exFromEl) exFromEl.addEventListener('change', onExRangeInput);
if(exToEl) exToEl.addEventListener('change', onExRangeInput);
// 'change' alone means the readouts lag until the field is blurred — you type
// a page number and the stated length still describes the old range. 'input'
// refreshes the READOUTS only: syncExportOptions() clamps and rewrites the
// field values, which mid-typing would fight the user (typing "1" toward "12"
// would be rewritten to the maximum on the first keystroke). Clamping stays on
// 'change', where the user has finished.
function refreshExReadouts(){
  const r=exRange();
  if(exDimEl) exDimEl.textContent=exSizeLine();
  if(exNoteEl){
    exNoteEl.textContent = (r.count===frames.length)
      ? ('All '+frames.length+' page'+(frames.length===1?'':'s'))
      : (r.count+' of '+frames.length+' page'+(frames.length===1?'':'s'));
  }
  if(exLoopsNote && frames.length>1){
    exLoopsNote.textContent=exLoopsLine(exLoopSeconds()*exTurns());
  }
}
function onExRangeLive(){
  exFrom=parseInt(exFromEl.value,10)||1;
  exTo=parseInt(exToEl.value,10)||frames.length;
  refreshExReadouts();
}
if(exFromEl) exFromEl.addEventListener('input', onExRangeLive);
if(exToEl) exToEl.addEventListener('input', onExRangeLive);
if(exSizeSeg) exSizeSeg.addEventListener('click', e=>{
  const b=e.target.closest('button'); if(!b) return;
  exSize=b.dataset.size;
  [...exSizeSeg.querySelectorAll('button')].forEach(x=>x.classList.remove('on'));
  b.classList.add('on');
  syncExportOptions();
});
if(exLoopsSeg) exLoopsSeg.addEventListener('click', e=>{
  const b=e.target.closest('button'); if(!b) return;
  // Clamp rather than trust the attribute: a stray data-loops would otherwise
  // reach the encoders and produce a file of arbitrary length.
  const n=parseInt(b.dataset.loops,10);
  exSong = b.dataset.loops==='song';
  if(!exSong) exLoops = (n>=1 && n<=3) ? n : 2;
  [...exLoopsSeg.querySelectorAll('button')].forEach(x=>x.classList.remove('on'));
  b.classList.add('on');
  syncExportOptions();
});

function closeExportSheet(){ exportOverlay.classList.remove('open');
  // The video's page goes with the sheet, its song at once (a file being made goes on).
  if(videoPage && videoPage.isOpen()) setTimeout(()=>{ if(!exportOverlay.classList.contains('open')) videoPage.close(); },350);
  if(videoPage) videoPage.hush();
  if(window.SkriblSaveFile) window.SkriblSaveFile.reset();   // a file waiting for Save to Photos goes with it
  // Hand focus back now, not on the 350ms timer: a keyboard user should not be
  // focus-less for a third of a second while the sheet animates out.
  if(window.SkriblModal) window.SkriblModal.close(exportSheet);
  _exCloseT=setTimeout(()=>{ exportOverlay.hidden=true; },350); }
bindEl('miExport', 'click', openExportSheet);
exportOverlay.addEventListener('click', e=>{ if(!e.target.closest('.menu-sheet')) closeExportSheet(); });
KeyRegistry.register({surface:'flip', label:'close the export sheet',
  keys:['Escape'], scope:()=>!exportOverlay.hidden});
document.addEventListener('keydown', e=>{ if(e.key==='Escape' && !exportOverlay.hidden) closeExportSheet(); });
if(exportSheet && window.SkriblSheetSwipe) window.SkriblSheetSwipe.attach(exportSheet, { handle: exportSheet.querySelector('.menu-handle'), close: closeExportSheet });
bindEl('exportPng', 'click',()=>{ closeExportSheet(); exportPNG(); });
bindEl('exportVideo', 'click',e=>{ if(!e.currentTarget.disabled) openVideo(); });
bindEl('exportGif', 'click',e=>{ if(e.currentTarget.disabled) return; closeExportSheet(); exportGIF(); });
(function(){ const gifToggle=document.getElementById('exportGifToggle'); if(!gifToggle) return;
  gifToggle.querySelectorAll('.gif-seg-btn').forEach(btn=>{ btn.addEventListener('click',()=>{ gifBgMode=btn.getAttribute('data-gif-bg')||'color'; gifToggle.querySelectorAll('.gif-seg-btn').forEach(b=>b.classList.toggle('active', b===btn)); }); });
  const gifSeg=gifToggle.querySelector('.gif-seg'); if(gifSeg) attachSegSlider(gifSeg);
})();

/* ---- move artwork ---------------------------------------------------------
 * Translating a page is exactly reversible, so undo stores the INVERSE OFFSET
 * rather than a snapshot of the strokes. A 62-page animation would otherwise
 * cost a full copy of every affected page per move; an offset costs two
 * numbers, and it cannot drift because applying -dx,-dy is the exact inverse
 * of +dx,+dy on the same points.
 *
 * actionLog records the ORDER of undoable actions so a move and a stroke can
 * interleave. Without it, undo after "draw, move" would pop the stroke and
 * leave the move — undoing something the user did not do last.
 */
let actionLog = [];          // 'stroke' | {type:'move', idxs, dx, dy}
const MOVE_UNDO_LIMIT = 60;

function translateFrames(idxs, dx, dy){
  if(!dx && !dy) return;
  for(const i of idxs){
    const f = frames[i]; if(!f) continue;
    for(const pt of f.strokes){ pt.x += dx; pt.y += dy; }
  }
}
/* ---------- Select -- marquee a subset of THIS page, then drag it ----------
   Ported from Pad's SkriblSelectTool (editor_draw.js), which still carries it
   with its button removed. The geometry is the shared lib/selection.js; what is
   Flip's is where the points live and how the operation is undone.

   WHY IT IS SAFE HERE AND WAS NOT ON PAD. Select was pulled from Pad because
   Pad records a timed performance: moving points that are already recorded
   makes replay draw a stroke at its NEW position at its OLD timestamp. Flip has
   no timeline within a page -- playback reveals strokes in index order -- so
   moving a point changes only where it is, never when.

   UNDO IS AN OPERATION, NOT A SNAPSHOT, and that is the whole reason this port
   is short. Pad has to clone the selected point objects BEFORE snapshotting or
   `strokes.slice()` aliases them and Ctrl+Z silently restores the moved
   position. Flip's actionLog stores what was done, so undoing a selection move
   is the same translation with the sign flipped -- there is nothing to alias. */

/* Translate ONLY the points the selection covers. translateFrames() moves whole
   pages; this is the same operation narrowed to index ranges, and it is what
   both the live drag and undo/redo go through so they cannot disagree. */
function translateSpans(frameIdx, spans, dx, dy){
  if(!dx && !dy) return;
  const f = frames[frameIdx]; if(!f) return;
  for(const [a, b] of spans){
    for(let i = a; i < b && i < f.strokes.length; i++){
      f.strokes[i].x += dx; f.strokes[i].y += dy;
    }
  }
}

/* Handles are sized in SCREEN pixels and drawn in canvas units, so they stay
   finger-sized whatever the canvas resolution or the zoom. pos() already uses
   this ratio to turn a client point into a canvas point. */
function selCanvasPx(px){
  const r = pad.getBoundingClientRect();
  return r.width ? px * CW / r.width : px;
}

function selHandles(){
  const b = selBounds(); if(!b) return null;
  const m = selCanvasPx(6);
  const x0 = b.x - m, y0 = b.y - m, x1 = b.x + b.w + m, y1 = b.y + b.h + m;
  return {
    box: { x:x0, y:y0, w:x1 - x0, h:y1 - y0 },
    // Corners only, and the scale they drive is UNIFORM. A point carries one
    // scalar `size`, so a non-uniform scale has no honest answer for stroke
    // weight -- widen a drawing horizontally and the strokes would have to be
    // thicker on the verticals than the horizontals, which one number per point
    // cannot express. Edge handles are left out rather than shipped lying.
    corners: [ { id:'nw', x:x0, y:y0 }, { id:'ne', x:x1, y:y0 },
               { id:'se', x:x1, y:y1 }, { id:'sw', x:x0, y:y1 } ],
    rotate: { x:(x0 + x1) / 2, y:y0 - selCanvasPx(26) },
    centre: { x:(x0 + x1) / 2, y:(y0 + y1) / 2 }
  };
}
/* THE ROTATE GRIP TAKES A FINGER (owner, iPhone: "Isn't this handle supposed to
   rotate? I can't seem to get it to rotate"). It answered only within 15px of
   the middle of its circle, which is drawn 11px across, and the stem under it,
   which reads as part of it, answered nothing at all: a finger there started a
   new marquee and dropped the selection. Measured at 390 wide with real touch
   events: on the circle it turns; 18px down the stem nothing turns and the
   selection is gone. A finger now takes it within 22px of the circle -- 44, the
   smallest target Apple draws for a finger -- and anywhere on the stem down to
   the box. The stem stops AT the box, so a finger just inside still moves the
   selection. A mouse or a pen keeps 15px: they land where they are aimed. */
function selHandleAt(pt, finger){
  const h = selHandles(); if(!h) return null;
  const r = selCanvasPx(15);           // generous: a corner square is 5px drawn
  for(const c of h.corners){
    if(Math.abs(pt.x - c.x) <= r && Math.abs(pt.y - c.y) <= r) return { kind:'scale', corner:c, h };
  }
  const g = finger ? selCanvasPx(22) : r;
  if(Math.hypot(pt.x - h.rotate.x, pt.y - h.rotate.y) <= g
     || (Math.abs(pt.x - h.rotate.x) <= g && pt.y > h.rotate.y && pt.y < h.box.y)) return { kind:'rotate', h };
  return null;
}

/* One gesture's worth of originals. Captured on pointerdown and thrown away on
   release, so nothing here has to survive a page change or a save. */
function selCapture(){
  const f = frame(); selSnap = [];
  for(const [a, b] of selSpans){
    for(let i = a; i < b && i < f.strokes.length; i++){
      const p = f.strokes[i];
      selSnap.push({ i, x:p.x, y:p.y, size:p.size });
    }
  }
}
/* Rotate about the pivot, then scale about it, writing from the snapshot. `size`
   is multiplied by the scale so a shrunk selection gets thinner strokes rather
   than the same weight on smaller artwork -- the per-point `size` field is what
   makes that possible, and it is why scale is worth having at all. */
function selApply(scale, angle){
  if(!selSnap || !selPivot) return;
  const f = frame(), cos = Math.cos(angle), sin = Math.sin(angle);
  for(const o of selSnap){
    const p = f.strokes[o.i]; if(!p) continue;
    const dx = o.x - selPivot.x, dy = o.y - selPivot.y;
    p.x = selPivot.x + (dx * cos - dy * sin) * scale;
    p.y = selPivot.y + (dx * sin + dy * cos) * scale;
    if(o.size != null) p.size = o.size * scale;
  }
}
function selSnapAfter(){
  const f = frame();
  return selSnap.map(o => { const p = f.strokes[o.i];
    return { i:o.i, x:p.x, y:p.y, size:p.size }; });
}
/* Restores exact coordinates rather than inverting the transform. A translate is
   exact under negation, which is why selmove stores dx/dy and flips the sign;
   a scale is not -- dividing by a ratio does not always land back on the
   original float, and repeated undo/redo would drift. Spans are one or two
   strokes, so the snapshot costs tens of points. */
function selRestore(pts){
  const f = frame();
  for(const o of pts){ const p = f.strokes[o.i]; if(!p) continue;
    p.x = o.x; p.y = o.y; if(o.size != null) p.size = o.size; }
}

/* ---------- MOTION SMEAR: a generated page that looks like a long exposure ---

   The identifier is `addtween` and the suite is verify_tween.py -- an internal
   name for an algorithm nobody is replacing. The BUTTON says Motion Smear
   because "in-between" is what an animator calls a single intermediate POSE and
   this has never produced one: it integrates the whole path between two pages
   into one exposure, on purpose. A real In-between, which emits ONE pose and
   therefore costs roughly a source page rather than 26 of them, is a separate
   feature and is not built yet; when it exists it takes the primary slot and
   this one moves under it.

   The reference is stop-motion: a puppet photographed while it MOVED, so one
   frame integrates the whole path between two poses. What sells it is not the
   blur -- it is that the blur is UNEVEN. The feet, which barely travelled, come
   out nearly sharp; the arms, which swung furthest, smear away to nothing.

   That gradient is the reason this can be done honestly here. Sample the motion
   between two pages at N steps and draw every step faintly: a point that hardly
   moves lays all N of its copies on top of each other and stays crisp, and a
   point that travels far spreads them along its path and goes soft. Nobody has
   to author the falloff. It is what integrating a motion MEANS, and it falls
   out of the arithmetic.

   IT IS ORDINARY STROKE DATA. No new field, no raster layer, no change the
   player has to learn -- opacity already rides inside each point's rgba() and
   the player already honours it. The generated page is a page like any other:
   editable, erasable, exportable, postable, and drawn by the replay in order.

   WHAT IT NEEDS FROM YOU is two pages whose strokes CORRESPOND -- the same
   strokes, moved. That is exactly what Duplicate then drag produces, which is
   already the way the app is used. Two freehand redraws have no correspondence
   to interpolate, and rather than guess at a pairing and produce a mess, this
   refuses and says why.

   BLURRED, AND NOT VIA ctx.filter. The sample sequence is already a smear ALONG
   the motion; that is what a long exposure is, and it was never the defect.
   What makes it read as a stack of copies rather than something moving is that
   every ghost ends in the crisp round cap of the brush that drew it: there is
   no softness ACROSS the motion. A blur is a radial falloff, and a radial
   falloff can be DRAWN -- each sample is emitted as a few concentric passes,
   widest and faintest first so the crisp core lands on top of its own halo. It
   costs points instead of a format contract, and every pass is an ordinary
   stroke, so a Skribl made this way opens in a player that predates the
   feature. A format change is the last resort, not the first design. */

/* The point budget again, and for the same reason as liquify's: the server
   refuses a frame over MAX_POINTS_PER_FRAME (20,000), so a feature that
   MULTIPLIES a page by N can make a drawing unpostable at the moment somebody
   tries to share it. N adapts to the page instead of being a constant: a light
   page gets the full 26 samples, a heavy one gets fewer and a coarser exposure,
   and a page too heavy for even a handful says so rather than producing a
   frame the server will reject. */
/* THE LIGHT SMEAR -- a pose with a trail behind it, not an exposure.

   The exposure below emits every stroke N times over M blur passes: 6,960 points
   for one ball, against 174 for the drawing it was made from. That is what makes
   the editor crawl -- buildStrip repaints a thumbnail of every page on every
   insert, and its cost tracks POINTS, not page count: 31 pages come to 599ms of
   strip rebuild with heavy pages and 93ms with light ones, so the fifteenth
   smear takes 697ms to add and the first took 302ms.

   A light page is the same motion said in a tenth of the ink: ONE crisp pose at
   the midpoint, which is the position the eye actually reads, plus a short faint
   trail behind it for the sense of travel. The trail is resampled COARSE -- a
   ghost at 9% alpha behind a moving figure carries no detail worth the drawing's
   full point count, and that is where the rest of the weight was. */
/* HOW MANY GHOSTS IS A PROPERTY OF THE BRUSH, NOT A CONSTANT.

   Six suits a 49px ball travelling 59px: the ghosts land ~5px apart, well inside
   the ball's own width, so they overlap and read as one smear. On a 3px LINE
   travelling 220px the same six land 18px apart with nothing 18px wide to bridge
   them, and the page reads as six separate lines -- the failure the exposure had,
   at a tenth of the cost.

   So the spacing is chosen, not the count: ghosts sit a fraction of a brush
   width apart, which is what makes them merge. A wide brush moving a little
   needs a handful; a hairline crossing the page needs many.

   THE ALPHA DOES NOT FALL WITH THE COUNT. Dividing a fixed ink budget among the
   ghosts is wrong: ghosts do not stack everywhere they exist, only where the
   brush covers the SAME pixel, and once the spacing is a fraction of the brush
   that coverage is a constant (1/OVERLAP of them) no matter how long the trail
   is. Budgeting by count dims a 0.20 ball to 0.109 while changing nothing about
   whether it reads as a slab. What is corrected below is COVERAGE, which only
   departs from that constant when a clamp forces it to: a barely-moving wide
   brush piles MIN ghosts on one spot, and that is the case worth thinning. */
const SMEAR_TRAIL_OVERLAP = 0.7;  // ghost spacing, as a fraction of brush width
const SMEAR_TRAIL_MIN = 4;
const SMEAR_TRAIL_MAX = 28;       // bounds the cost of a hairline crossing the page
/* 0.20, not the 0.09 this shipped with: on the owner's own drawing the trail
   at 0.09 was there in a render and invisible on a phone. Raising it also
   LENGTHENS the trail, because the faintest ghosts are dropped below the
   alpha at which a pass can carry the ink's colour and a higher cap lifts
   one of them back over it: 300 points at 0.09, 342 at 0.14 and above. */
const SMEAR_TRAIL_ALPHA = 0.20;  // the darkest of them
const SMEAR_TRAIL_FLOOR = 3 / 255;  // the faintest a pass can carry; the ramp starts here (SK-AUD-009)
const SMEAR_TRAIL_FALLOFF = 2;   // t^2: what is older is fainter, fast
const SMEAR_TRAIL_COARSE = 4;    // a ghost carries a quarter of the pose's points

/* HOW HEAVY A SMEAR LOOKS, and it is a CONTROL rather than a fix. Measured in
   the v302 spike: the shipped page at 50% shows the same moire as at 100%, just
   dimmer, because the pattern comes from the ghost-to-gap ratio and scaling
   every ghost together does not touch it. What this does buy is the thing
   artists actually asked for -- a smear that sits behind the drawing instead of
   competing with it, or one that carries a heavier blur on purpose.

   BOTH ALPHAS, not just the trail. A smear is an exposure (the samples between
   the poses) plus a trail (the ghosts reaching back from the pose). Scaling one
   and not the other does not make the effect lighter, it changes its BALANCE --
   which is a different control, and not one anybody asked for. */
const SMEAR_WEIGHT = { light: 0.55, normal: 1, strong: 1.7 };
const SMEAR_WEIGHT_KEY = 'skribl.flip.smearWeight';
let smearWeightName = 'normal';
try {
  const _w = localStorage.getItem(SMEAR_WEIGHT_KEY);
  if (_w && Object.prototype.hasOwnProperty.call(SMEAR_WEIGHT, _w)) smearWeightName = _w;
} catch (_) {}
function smearWeight(){ return SMEAR_WEIGHT[smearWeightName] || 1; }
function setSmearWeight(name){
  if(!Object.prototype.hasOwnProperty.call(SMEAR_WEIGHT, name)) return;
  smearWeightName = name;
  try { localStorage.setItem(SMEAR_WEIGHT_KEY, name); } catch (_) {}
}
const TWEEN_SAMPLES = 26;
const TWEEN_MIN_SAMPLES = 6;
const TWEEN_POINT_CAP = 14000;
/* The server also refuses a frame over MAX_GROUPS_PER_FRAME (5,000) and every
   pass of every sample is its own group, so the group count has to be budgeted
   as carefully as the point count. It was not before: a page with many short
   strokes could pass the point cap and still be unpostable. */
const TWEEN_GROUP_CAP = 4500;

/* The blur, widest and faintest FIRST -- strokes render in array order, so this
   puts the crisp core on top of its own halo. `a` scales the exposure alpha and
   `d` is a FRACTION OF THE SOFT EDGE, which is added to the brush rather than
   multiplying it.

   That distinction is the whole of v238. The first version multiplied: the
   widest pass was 3.4x the brush. On a 6px test stroke that is a 7px soft edge
   and it looked right, which is the only size it was checked at. On a 60px ball
   it is a 200px cloud -- the ball INFLATES instead of smearing, and reads as a
   lumpy blob rather than something moving fast. Motion blur does not fatten an
   object. It smears it ALONG its travel, which the sample sequence already
   does, and leaves the edge ACROSS the travel nearly sharp. So the halo has to
   be a small, near-fixed softness, and the smoothness along the path comes from
   sample COUNT, not from halo width.

   Three passes is the full falloff; a heavy page degrades to the last two, then
   to the core alone, which is exactly the unblurred exposure this feature
   started as. Degrading beats refusing. */
const TWEEN_BLUR = [ { d: 1.00, a: 0.10 }, { d: 0.66, a: 0.18 }, { d: 0.38, a: 0.32 },
                     { d: 0.17, a: 0.55 }, { d: 0.00, a: 1.00 } ];
/* How wide the soft edge is, in canvas pixels, for a given brush. Scales gently
   with the brush so a hairline does not get a disproportionate halo, and is
   bounded at both ends so a big ball gets a soft EDGE rather than a cloud. */
function tweenSoftEdge(size){ return Math.max(4, Math.min(14, size * 0.5)); }
/* How many of a page's runs are closed shapes -- see buildTween (SK-AUD-008). */
function tweenClosedRuns(f){
  let n = 0, at = 0;
  for(const cnt of f.strokeGroups){
    if(cnt >= 8){
      const p0 = f.strokes[at], p1 = f.strokes[at + cnt - 1];
      let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity, sz = 0;
      for(let k = 0; k < cnt; k++){
        const q = f.strokes[at + k];
        if(q.x < x0) x0 = q.x; if(q.x > x1) x1 = q.x;
        if(q.y < y0) y0 = q.y; if(q.y > y1) y1 = q.y;
        sz += (typeof q.size === 'number') ? q.size : 6;
      }
      const diag = Math.hypot(x1 - x0, y1 - y0), brush = sz / cnt;
      if(diag >= 20 && Math.hypot(p1.x - p0.x, p1.y - p0.y) <= Math.max(2 * brush, 0.08 * diag)) n++;
    }
    at += cnt;
  }
  return n;
}
/* Concentric passes lay more ink down than a single one, so the core is pulled
   back to keep an in-between the same weight it was before it was blurred.
   Derived by MEASURING mean ink over the lit area at two pass counts and
   solving for the denominator, not by arithmetic on the alphas: the halo
   covers more ground than the core, so the sum of the weights is not what the
   eye ends up reading. A single pass is the unblurred exposure and is left
   exactly as it was. */
/* THE HALO CANNOT CARRY A COLOUR IT HAS NO BITS FOR.

   Canvas composites through PREMULTIPLIED 8-bit alpha: a channel is stored as
   round(channel * alpha), so a blur pass at alpha 2/255 turns #ffb020's blue
   (32) into round(0.25) = 0 before any compositing happens. The blue is gone,
   and the halo around an orange ball renders RED. Measured on the canvas, not
   inferred: a plain ball reads (255,176,32) and the same ball blurred peaked at
   (240,134,2).

   Which pass survives depends on the ink, so the test has to be per-drawing:
   `channel * alpha` for the darkest channel the ink actually carries. Measured
   across three inks at nine alphas, hue holds from about 1.2 upward and is
   visibly wrong below it — and at alpha 1/255 it is wrong for EVERY ink,
   including near-white, which is worth knowing on its own.

   A zero channel is exempt: pure red has no blue to lose. */
const TWEEN_HUE_MIN = 1.2;
function darkestChannel(col){
  const m = /rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i.exec(String(col));
  let ch;
  if(m) ch = [+m[1], +m[2], +m[3]];
  else {
    const h = /^#([0-9a-f]{6})/i.exec(String(col).trim());
    if(!h) return 255;
    ch = [parseInt(h[1].slice(0,2),16), parseInt(h[1].slice(2,4),16), parseInt(h[1].slice(4,6),16)];
  }
  const lit = ch.filter(v => v > 0);
  return lit.length ? Math.min.apply(null, lit) : 255;
}
/* The darkest channel anywhere on the page, so one saturated stroke does not
   get a broken halo just because the rest of the drawing is pale. */
function frameDarkest(f){
  let d = 255;
  for(const p of f.strokes){ const v = darkestChannel(solidOf(p.color)); if(v < d) d = v; }
  return d;
}

function tweenTrim(blur){
  if(blur.length < 2) return 1;
  let weight = 0;
  for(const b of blur) weight += b.a;
  // The "+ 0.4" that used to be here was fitted when the halo was a MULTIPLE of
  // the brush and so covered far more ground than the core. With a soft edge of
  // a few pixels the halo barely spreads, and that term made the exposure come
  // out at 0.85x the weight of an unblurred one -- visibly washed out. Measured
  // again at brush 8, 30 and 60: the plain reciprocal lands within 1%.
  return 1 / weight;
}

/* Picks the sample count first and the blur second.

   That order is the whole point. The blur's real job is filling the gaps
   BETWEEN samples -- unblurred, the exposure reads as a stack of separate
   copies, and what the halo does is close the ribbing between them. So paying
   for a richer falloff with a coarser exposure is a bad trade at any budget:
   it would leave WIDER gaps for a slightly softer halo to cover. Blur is only
   allowed to spend budget the exposure itself does not need.

   Returns null when even a bare, unblurred exposure will not fit. */
const TWEEN_GOOD_SAMPLES = 16;
/* THE SECOND CEILING: an exposure has to be PAINTED, not just posted.

   TWEEN_POINT_CAP is the server's limit -- what a frame may contain. It says
   nothing about how long that frame takes to draw, and the drawing happens once
   per appearance, inside whatever slot the document's own frame rate leaves.

   Reported from a real 46-page flip at fps 24, where 22 of the pages were
   in-betweens: each was 11,826 points (27 samples of a 438-point drawing, which
   is what the server cap allows) and measured 50ms against a 41.7ms budget.
   Every other page overran and the flip dragged. The same document at 12fps
   would have been comfortable -- 83ms is plenty for 50 -- so this was never a
   property of the in-between alone, but of the in-between AND the rate it was
   asked to play at.

   Measured on those frames, by sample count:

       27 -> 50.0ms      18 -> 30.0ms
       14 -> 23.1ms       9 -> 14.8ms

   So the budget scales with the slot: at 12fps and below the server cap binds
   and nothing changes, and above it the allowance falls in proportion. 24fps
   gets half, which put that page at 16 samples and about 26ms.

   IT NEVER CAUSES A REFUSAL. A render heuristic that turned "here is a coarser
   exposure" into "this page is too heavy for an in-between" would be trading a
   feature for a frame rate. Below TWEEN_MIN_SAMPLES the render ceiling simply
   stops applying and the page is drawn at the floor. */
function tweenRenderCap(atFps){
  const f = (typeof atFps === 'number' && atFps > 0) ? atFps : 12;
  if(f <= 12) return TWEEN_POINT_CAP;
  return Math.max(1, Math.round(TWEEN_POINT_CAP * 12 / f));
}
function tweenPlan(per, groupsPer, atFps, reserve){
  const renderCap = tweenRenderCap(typeof atFps === 'number' ? atFps : fps);
  /* ROOM FOR WHAT IS NOT BEING SAMPLED. An aimed smear draws the unselected
     strokes once into the same page, and those points count against the
     server's per-frame cap exactly like the exposure's do. Planning without
     them would aim a drawing right up to the cap and then add a few thousand
     more, which is a page the server refuses -- the failure landing at POST,
     long after the button that caused it. Both caps shrink by the reserve.
     One group per still stroke, which is why the group cap moves too. */
  const keepPts = Math.max(0, (reserve && reserve.points) || 0);
  const keepGrp = Math.max(0, (reserve && reserve.groups) || 0);
  // The most samples that fit BOTH caps at a given pass count. Groups are
  // capped separately because every pass of every sample is its own group:
  // a page of many short strokes can clear the point cap and still be
  // unpostable, which nothing checked before.
  const fit = (passes, cap) => {
    // Both are "-1" because the sample loop runs s = 0..n inclusive and so
    // emits n+1 samples. Without it the plan overshot its own budget: a
    // 150-point page planned 14,250 points against a cap of 14,000.
    const byPoints = Math.floor(Math.max(0, cap - keepPts) / Math.max(1, per * passes)) - 1;
    const byGroups = Math.floor(Math.max(0, TWEEN_GROUP_CAP - keepGrp)
                                / Math.max(1, groupsPer * passes)) - 1;
    return Math.min(TWEEN_SAMPLES, byPoints, byGroups);
  };
  // The SERVER cap decides whether an exposure is possible at all; the render
  // cap only decides how fine it is.
  const postable = fit(1, TWEEN_POINT_CAP);
  if(postable < TWEEN_MIN_SAMPLES) return null;
  const bare = Math.max(TWEEN_MIN_SAMPLES, Math.min(postable, fit(1, renderCap)));
  const keep = Math.min(bare, TWEEN_GOOD_SAMPLES);
  for(let passes = TWEEN_BLUR.length; passes >= 2; passes--)
    if(fit(passes, renderCap) >= keep) return { passes: passes, n: fit(passes, renderCap) };
  return { passes: 1, n: bare };
}

/* ---------- WHICH STROKE IS WHICH ------------------------------------------

   Pairing strokes by DRAWING ORDER, and requiring the two pages to hold the
   same number of them, is wrong on real drawings in both halves: redraw a pose
   and the outline pairs with the mouth; draw the next pose freehand and the
   counts differ, so the answer is a refusal -- "this one has 5, the next has 7"
   -- with no way forward.

   The pairing is MEASURED. Every candidate was scored against nine fixtures
   whose correct pairing is stated rather than admired: same order, scrambled
   order, whole figure travelling, five against seven, seven against five, four
   same-length limbs, a limb redrawn backwards, scrambled AND travelling, and
   one stroke replaced by an unrelated one.

     measure                          fixtures solved
     stroke length alone                    8/9   <- and only by accident; the
                                                     first fixture set had five
                                                     strokes of five distinct
                                                     lengths, which is why the
                                                     same-length-limbs case is
                                                     in the set at all
     centroid / endpoints / bbox            7/9   <- all failed whenever the
                                                     whole drawing moved
     shape, page-relative                   9/9

   TRANSLATION-INVARIANCE WAS THE WHOLE DIFFERENCE. When an entire drawing
   travels, "which stroke is nearest" is answered by the wrong stroke. Each
   page is compared about its OWN centre, so a figure that walks across the
   page still pairs head to head.

   THE REJECTION IS A LENGTH GUARD:

     rejection                  kept   MISPAIRED   MOTION DROPPED
     none                      61/61       2              0
     length guard alone        61/61       1              0
     length guard + a ratio    60/61       1              1

   THE RIGHT-HAND COLUMN IS THE ONE THAT DECIDES IT. Counting every unpaired
   stroke the same makes a setting look best while it is quietly rejecting the
   swinging arm. They are not the same. A STILL stroke left unpaired is drawn
   once -- exactly what it looks like, so it costs nothing. The stroke that
   MOVED, left unpaired, means the smear leaves the motion out: the feature
   failing silently, which is worse than a visible wrong answer because nobody
   can see what to report.

   A COST CEILING IS WRONG IN PRINCIPLE, whatever its value, because big motion
   IS big distance -- so a ceiling rejects exactly the stroke somebody wants
   smeared. Measured: an arm swinging 145 degrees, dropped. Fixtures that all
   move a little cannot see it.

   A RUNNER-UP RATIO reads well and earns nothing. Accept a pair only when it
   beats that stroke's second choice -- and a stroke that moved far is barely
   closer to its own partner than to anything else, so the test rejects it.
   Measured, it cost one moving stroke and prevented no mispairing the length
   guard had not already caught.

   SO THE GUARD IS LENGTH. A stroke can travel any distance and still be the
   same stroke; what it cannot do is become four times longer. That separates a
   4px mark from a scrawl across the whole page without touching a limb that
   swings, and it is flat from 2x to 12x on the set -- 4 is the middle of a
   plateau, not a tuned edge.

   WHAT IS LEFT, STATED PLAINLY: one mispair in the set, where a stroke was
   deleted and an unrelated one drawn elsewhere. Nothing measured here
   separates "a stroke that moved a long way" from "a different stroke" in that
   case, and both guards that might have cost more than they saved. It is one
   unusual edit, the result is visible rather than silent, and undo is one
   tap. */
const TWEEN_MATCH_LENGTH = 6;
// Shorter than this and there is no length to compare: a dot, or a tap.
const TWEEN_MATCH_DOT = 2;
const TWEEN_MATCH_SAMPLES = 12;
/* HOW MUCH A LENGTH MISMATCH COSTS, as a fraction of the shape cost. The 4x
   guard below is a cliff and nothing reaches it: a body of 192px against an
   arm of 140px is 1.37x, so shape and position decided alone -- and when a
   limb swings 145 degrees it lands about where the body is, leaving two
   straight lines of similar length separated by 1.3 units out of 23. That is
   luck, not a property, and the arc-length centre was enough to flip it.
   Length is the honest discriminator and the guard already says so: a stroke
   does not change length much by moving. Graded, so it breaks near-ties
   without overruling shape; multiplicative, so it is scale-free. */
const TWEEN_MATCH_LENSKEW = 1;

/* Each page about its own centre, so a drawing that travels still pairs.

   WEIGHTED BY ARC LENGTH, NOT BY POINT COUNT -- v298's V19, open until now.
   This summed every recorded POINT and divided by how many there were, so a
   stroke taken slowly at 150 samples pulled the centre 150 times while the
   same stroke swept at 20 pulled it 20. Density is a property of pen speed
   (lib/inputsamples.js thins at MIN_DIST); it is not a property of the
   drawing. GEOMETRY DESCRIBES THE DRAWING; SAMPLING DESCRIBES HOW WE OBSERVED
   IT, and a reference centre is a question about the first.

   It shows up where shape CANNOT break the tie: three identical circles with
   the middle one moved (corpus case 19) pair [0,1,2] evenly sampled and
   [1,0,2] as a hand records them, which draws as two circles colliding on the
   left instead of the middle one travelling.

   THE MEAN OF PER-STROKE CENTROIDS IS NOT THE FIX, and was tried first: it
   weights a short stroke like a long one, so verify_inbetween's extraOnFirst
   -- a page holding a line, a hexagon and a circle against a page holding only
   the hexagon and circle -- moves the centre FURTHER than point-counting did.
   An unpaired stroke is exactly what disturbs a page centre, and the cure has
   to be no worse than the disease.

   Integrating position along the ink is both: sampling-invariant, because arc
   length is a property of the path, and proportionate, because a stroke counts
   for its length rather than for existing. A TAP has no arc length and is
   still ink, so it counts for the one length it does have -- its pen width. */
function tweenCentred(runs){
  let wx = 0, wy = 0, w = 0;
  for(const r of runs){
    if(!r.length) continue;
    let span = 0;
    for(let i = 1; i < r.length; i++){
      const d = Math.hypot(r[i].x - r[i - 1].x, r[i].y - r[i - 1].y);
      if(!(d > 0)) continue;
      wx += (r[i].x + r[i - 1].x) / 2 * d;
      wy += (r[i].y + r[i - 1].y) / 2 * d;
      w += d; span += d;
    }
    if(!(span > 0)){
      const d = (typeof r[0].size === 'number' ? r[0].size : 6);
      wx += r[0].x * d; wy += r[0].y * d; w += d;
    }
  }
  // Nothing with any extent at all: the old reading is as good as any.
  if(!(w > 0)){
    let x = 0, y = 0, n = 0;
    for(const r of runs) for(const p of r){ x += p.x; y += p.y; n++; }
    const px = x / Math.max(1, n), py = y / Math.max(1, n);
    return runs.map(r => r.map(p => ({ x: p.x - px, y: p.y - py })));
  }
  const cx = wx / w, cy = wy / w;
  return runs.map(r => r.map(p => ({ x: p.x - cx, y: p.y - cy })));
}
/* Mean distance between correspondingly sampled points, taking the better of
   forwards and backwards -- a limb redrawn from the other end is the same limb,
   and the fixture for it is in the set above. */
function tweenShapeCost(A, B){
  const n = TWEEN_MATCH_SAMPLES;
  /* ALONG THE ARC, NOT ALONG THE INDEX -- the second sampling dependency, and
     the one that survives fixing the page centre. This read `t * (r.length -
     1)`, a VERTEX fraction, so a stroke whose points bunch where the hand
     slowed had its samples bunch there too: half way through the list is not
     half way along the drawing. Measured on the fixture below, clustering
     within a stroke was the larger of the two effects. */
  const walk = (r) => {
    const d = [0];
    for(let i = 1; i < r.length; i++)
      d.push(d[i - 1] + Math.hypot(r[i].x - r[i - 1].x, r[i].y - r[i - 1].y));
    return d;
  };
  const at = (r, d, t) => {
    const total = d[d.length - 1];
    if(!(total > 0)) return { x: r[0].x, y: r[0].y };   // a tap, or a run that never moved
    const target = total * t;
    let j = 1;
    while(j < d.length - 1 && d[j] < target) j++;
    const seg = d[j] - d[j - 1], f = seg > 0 ? (target - d[j - 1]) / seg : 0;
    const p = r[j - 1], q = r[j];
    return { x: p.x + (q.x - p.x) * f, y: p.y + (q.y - p.y) * f };
  };
  const dA = walk(A), dB = walk(B);
  let fwd = 0, rev = 0;
  for(let i = 0; i < n; i++){
    const t = i / (n - 1);
    const a = at(A, dA, t);
    const bf = at(B, dB, t), br = at(B, dB, 1 - t);
    fwd += Math.hypot(a.x - bf.x, a.y - bf.y);
    rev += Math.hypot(a.x - br.x, a.y - br.y);
  }
  return { cost: Math.min(fwd, rev) / n, reversed: rev < fwd };
}
/* ---------- A STROKE THAT DID NOT MOVE IS NOT SAMPLED ----------------------

   THERE IS NO FREE SAMPLING. An exposure lays down 27 translucent copies of a
   stroke plus its halo passes, and that greys and fattens the stroke whether
   or not it moved. Measured on one 6px stroke against a copy of itself:

       displacement      ink pixels        brightness
       drawn once             1,596               254
       moved 1px             2,392  (+50%)        183   (-28%)
       moved 6px             3,231 (+102%)        185
       moved 24px            8,002 (+401%)        131

   One pixel of movement already costs 28% of the stroke's brightness and half
   again its area -- for a trail one pixel long, which nobody can see. That is
   the grey in "it looks like a grey blob": not the motion, the sampling of
   things that did not move.

   SO THE LINE IS WHERE A TRAIL BECOMES READABLE, and against the stroke's own
   pen width, because that is what a trail has to out-measure to be seen at
   all. Below its own width a stroke's exposure is the stroke, dimmer. Both
   sides of the comparison are in page units and both scale with the drawing,
   so there is no constant here to go stale on another canvas.

   IT ALSO ANSWERS THE COMPLAINT THAT AIMING WAS TOO HARD. Selection takes
   whole strokes that touch the marquee, and on a figure whose limbs cross
   there is often NO box that picks out the one you mean -- measured: a box
   drawn around the arm selected the body and the leg with it. Nobody has to
   draw that box now. Aiming by hand still works and still overrides. */
/* BOTH STROKES READ AT THE SAME PARAMETER, and over the WHOLE of it. Walking
   `i < Math.min(a.length, b.length)` while computing the parameter as
   `i / (a.length - 1)` means that when a is the denser of the two the loop runs
   out long before the parameter reaches 1, and the comparison sees only the
   LEADING FRACTION of a. Measured on an arm anchored at the origin, 100px long,
   drawn with 400 points on one page and redrawn with 4 points swung 40 degrees
   on the next -- the tip travels 68px against a 6px brush:

       tweenHeldStill(dense, sparse)   held still     (1% of the arc compared)
       tweenHeldStill(sparse, dense)   moved

   The answer depends on which page was drawn more carefully, and in the
   dropping direction: through tweenAlign the arm goes to `unpaired` and is
   drawn once, so the one stroke that moved is the one the smear leaves out.
   That is the silent failure the note above calls the worst outcome, and it
   needs no unusual drawing to reach -- one pose taken slowly and the next taken
   fast is how anybody animates.

   WALKING BOTH BY INDEX IS NOT THE FIX. Reading each stroke at the nearest
   VERTEX to a shared parameter makes the quantisation the whole answer: on a
   straight 100px line held perfectly still, four vertices against four hundred
   land up to 17px apart for no reason but the count, and the same arm that was
   wrongly called still is then wrongly called moved. GEOMETRY DESCRIBES THE
   DRAWING; SAMPLING DESCRIBES HOW WE OBSERVED IT. Displacement is a question
   about the first.

   So both runs are resampled BY ARC LENGTH to a common count -- tweenResample,
   the same walk tweenAlign performs on the pair it is about to interpolate, so
   the verdict is measured on exactly the representation that will be tweened.
   Arc length is a property of the path, so two recordings of one gesture agree
   however densely either was taken; the denser of the two sets the count, as
   it does everywhere else here, so detail is never thrown away to ask the
   question. Pen width is read from both runs for the same reason the positions
   are: nothing about this measure may depend on which page was passed first. */
function tweenHeldStill(a, b){
  if(!a.length || !b.length) return false;
  const n = Math.max(a.length, b.length);
  const pa = tweenResample(a, n), pb = tweenResample(b, n);
  const size = (p) => (typeof p.size === 'number' ? p.size : 6);
  let moved = 0, width = 0;
  for(let i = 0; i < n; i++){
    moved += Math.hypot(pa[i].x - pb[i].x, pa[i].y - pb[i].y);
    width += (size(pa[i]) + size(pb[i])) / 2;
  }
  return (moved / n) <= (width / n);
}

/* For each ink run of a, the ink run of b it pairs with -- or null, meaning
   "nothing here is decisively its partner", which the caller draws once. */
function tweenMatch(inkA, inkB){
  const ca = tweenCentred(inkA), cb = tweenCentred(inkB);
  // How far the pen travelled along a run, which is what the length guard
  // compares. Measured on the ORIGINAL runs, not the recentred copies: moving
  // a stroke does not change its length, which is the entire point.
  const runLength = (r) => {
    let t = 0;
    for(let i = 1; i < r.length; i++) t += Math.hypot(r[i].x - r[i-1].x, r[i].y - r[i-1].y);
    return t;
  };
  const lenA = inkA.map(runLength), lenB = inkB.map(runLength);
  const pairs = [];
  for(let i = 0; i < ca.length; i++)
    for(let j = 0; j < cb.length; j++){
      const r = tweenShapeCost(ca[i], cb[j]);
      /* Exempt for the same reason the hard guard is: below a pen width there
         is no length to compare, and a dot pairing with the run it becomes is
         the case v255 went out of its way to support. */
      const la = lenA[i], lb = lenB[j];
      const lo = Math.min(la, lb), hi = Math.max(la, lb);
      const skew = (lo > TWEEN_MATCH_DOT && hi > 0) ? (hi - lo) / hi : 0;
      pairs.push({ i: i, j: j, reversed: r.reversed,
                   cost: r.cost * (1 + TWEEN_MATCH_LENSKEW * skew) });
    }
  pairs.sort((p, q) => p.cost - q.cost);
  const out = new Array(ca.length).fill(null), taken = {};
  for(const c of pairs){
    if(out[c.i] || taken[c.j]) continue;
    // Decisively better than this stroke's second choice, or not at all.
    /* No stroke becomes four times longer by moving, so this is not that
       stroke however well the shapes happen to line up.

       A DOT IS EXEMPT, and deliberately: a tap has no arc length at all, so
       every partner is infinitely longer and the guard would refuse the one
       thing v255 went out of its way to support — pairing a dot against the
       run it becomes. Below a pen-width there is no length to compare, so the
       question is left to shape and to the runner-up test. */
    const la = lenA[c.i], lb = lenB[c.j], lo = Math.min(la, lb);
    if(lo > TWEEN_MATCH_DOT
       && Math.max(la, lb) > lo * TWEEN_MATCH_LENGTH) continue;
    out[c.i] = { j: c.j, reversed: c.reversed };
    taken[c.j] = true;
  }
  return out;
}

/* Two pages can be interpolated only if their strokes line up: same number of
   groups, same number of points in each. Returns null when they do not, and the
   caller turns that into a sentence rather than a shrug. */
/* ---------- making the in-between accept HAND-DRAWN poses -------------

   WHAT REFUSED, AND WHY IT WAS TOO STRICT. tweenMismatch demanded that the two
   pages be structurally identical -- the same number of strokes AND the same
   number of points in each. That is what Duplicate-then-drag produces, and for
   that workflow it is exactly right. But drawing the next pose by hand is what
   frame-by-frame animation IS, and a redraw of the same shape lands a different
   number of points every time: a ball drawn twice came out 38 and 32, so the
   feature refused the case it is most wanted for.

   A STROKE IS A PATH, NOT A LIST OF VERTICES. Walking it at even spacing along
   its own arc length and re-emitting it gives the same shape with whatever
   vertex count you ask for. Resample both poses to a common count and they
   correspond point-for-point; the exposure arithmetic below then runs
   completely unchanged. It is not a guess at a pairing -- stroke s still pairs
   with stroke s, exactly as before -- it only stops the VERTEX counts from
   being the thing that decides.

   NO FORMAT CHANGE, and that is the point. Rasterising would have bought a real
   correspondence and cost exact scaling, which is the property this app is for.
   Interpolating polylines keeps it: an in-between made this way is ordinary
   stroke data at any zoom.

   WHAT STILL REFUSES: two pages with a DIFFERENT NUMBER OF STROKES. Pairing
   three strokes against four means deciding which one has no partner, and that
   is the guess the v237 note declined to make. It is still declined here, and
   now it is the only thing that refuses rather than one of two. */

/* One run, resampled to exactly n points by arc length. */
function tweenResample(pts, n){
  if(n < 1) return [];
  // A dot, or a run that never moved: n copies of the one point. Returning the
  // run unchanged here would leave the two pages mismatched again, which is the
  // whole bug -- and a dot is a perfectly ordinary thing to have on a page.
  if(pts.length < 2) return Array.from({ length: n }, () => Object.assign({}, pts[0]));
  const d = [0];
  let total = 0;
  for(let i = 1; i < pts.length; i++){
    total += Math.hypot(pts[i].x - pts[i - 1].x, pts[i].y - pts[i - 1].y);
    d.push(total);
  }
  if(!(total > 0)) return Array.from({ length: n }, () => Object.assign({}, pts[0]));
  const out = [];
  let j = 1;
  for(let k = 0; k < n; k++){
    const target = total * (n === 1 ? 0 : k / (n - 1));
    while(j < d.length - 1 && d[j] < target) j++;
    const span = d[j] - d[j - 1];
    const t = span > 0 ? (target - d[j - 1]) / span : 0;
    const pa = pts[j - 1], pb = pts[j];
    // Object.assign from the NEARER point carries colour, erase and t; only the
    // geometry is interpolated. Blending colour along a run would invent shades
    // the drawing never had.
    const q = Object.assign({}, t < 0.5 ? pa : pb);
    q.x = pa.x + (pb.x - pa.x) * t;
    q.y = pa.y + (pb.y - pa.y) * t;
    if(typeof pa.size === 'number' && typeof pb.size === 'number')
      q.size = pa.size + (pb.size - pa.size) * t;
    if(k === 0) q.start = true; else delete q.start;
    out.push(q);
  }
  return out;
}

/* Splits a frame into its runs. */
function tweenRuns(f){
  const out = [];
  let i = 0;
  for(const n of f.strokeGroups){ out.push(f.strokes.slice(i, i + n)); i += n; }
  return out;
}

/* ---------- the smear counts what you can SEE -------------------------

   Reported with a picture: two pages, each showing two lines, the second made
   by duplicating the first, rubbing out the diagonal and drawing a new one.
   The refusal read "this one has 2, the next has 4".

   ERASING DOES NOT REMOVE A STROKE, IT ADDS ONE. The eraser is a stroke like
   any other -- points carrying erase:true, painted destination-out -- so the
   rubbed-out diagonal is still in the frame underneath it, and the rub itself
   is a third stroke on top. The page shows two lines and holds four, which is
   exactly what the message said and exactly why it made no sense to read.

   So the count the rule used was never the count the artist can see, and a
   page that has been erased on could hardly ever be smeared against a page
   that has not.

   AND WHERE THE COUNTS HAPPENED TO LINE UP IT WAS WORSE. An eraser pairs with
   whatever sits at its index on the other page and is then sampled across the
   motion exactly like ink -- measured: 1,188 eraser points inside a 3,564
   point exposure -- so the generated page carries a hole swept through the
   drawing.

   Both are one mistake: pairing read the frame STRUCTURE where it meant the
   frame APPEARANCE. It now reads what is visible.

     - an eraser is not a stroke to pair, and never something to sample;
     - an ink stroke that later erasers have completely covered is not there
       to pair either -- which is what makes the reported workflow line up,
       since the rubbed-out diagonal drops and both pages read as two;
     - the first page's erasers carry into the exposure ONCE, unsampled, so
       what you rubbed out stays rubbed out.

   A partially erased stroke still pairs as one stroke. That is not a
   concession: it is one stroke, and you can see it. */

// A point is gone when its CENTRE lies in the band an eraser swept. Centre
// rather than footprint on purpose -- the test is "does this read as still
// there", and erring toward "still there" would leave the reported workflow
// refusing on account of a stroke nobody can see.
function tweenCovered(p, erasers){
  for(const run of erasers){
    if(run.length === 1){
      const r = (run[0].size || 1) / 2;
      const dx = p.x - run[0].x, dy = p.y - run[0].y;
      if(dx * dx + dy * dy <= r * r) return true;      // a tap erases a disc
      continue;
    }
    for(let i = 1; i < run.length; i++){
      const a = run[i - 1], b = run[i];
      const r = Math.max(a.size || 1, b.size || 1) / 2;
      if(_segDist2(p.x, p.y, a.x, a.y, b.x, b.y) <= r * r) return true;
    }
  }
  return false;
}
/* The runs of f split into what you can see and what took it away. ORDER
   MATTERS: an eraser can only have removed what was drawn BEFORE it, so each
   ink run is tested against the erasers that FOLLOW it and never against all
   of them -- otherwise re-drawing over a rubbed-out area would delete the new
   stroke instead of the old one. */
function tweenVisible(f){
  const runs = tweenRuns(f);
  const ink = [], erase = [], inkSpans = [];
  let at = 0;
  for(let i = 0; i < runs.length; i++){
    const run = runs[i];
    const from = at; at += run.length;
    // AN EMPTY RUN IS NOT INK. This function already asks `run.length` before
    // reading run[0] for the eraser cases and then fell through to push the
    // empty run into `ink` anyway, where everything downstream assumes a first
    // point. healFrame now drops the zero groups that produce one; this is the
    // same rule stated where `ink` is actually built, so a frame that reaches
    // here by some other road still cannot hand the matcher a run with nothing
    // in it. Contributing 0 to `at`, it leaves inkSpans aligned either way.
    if(!run.length) continue;
    if(run[0].erase){ erase.push(run); continue; }
    const later = [];
    for(let j = i + 1; j < runs.length; j++)
      if(runs[j].length && runs[j][0].erase) later.push(runs[j]);
    if(later.length && run.length && run.every(p => tweenCovered(p, later))) continue;
    ink.push(run);
    // Where this run's points live in f.strokes, which is the space a
    // selection is expressed in (lib/selection.js hands back index ranges).
    inkSpans.push([from, at]);
  }
  return { ink: ink, erase: erase, inkSpans: inkSpans };
}

/* ---------- AIMING a smear at the part that moves ----------------------

   The effect reads as motion when ONE part of a drawing moves and the rest
   holds still, and as a grey blob when the whole figure travels. Every bad
   example this project produced was the second case, and the owner said so
   after watching them side by side: "it looks good when one part moves".

   Nothing had to be invented to aim it. Selection is BY STROKE GROUP and
   buildTween pairs BY STROKE GROUP, so a selection is already exactly the
   argument the effect wants. What aiming changes, measured on a four-stroke
   figure with the shipped planner:

       whole page   6,912 points, the still parts 27 translucent copies
       aimed        1,241 points, the still parts drawn once, as ink

   AND IT IS NOT MAINLY A SAVING. tweenPlan maximises samples against a fixed
   cap, so aiming at fewer points buys more SAMPLES rather than a smaller page:
   19 -> 27 on a simple character, 11 -> 18 on a busy one, and a very busy
   drawing that is refused outright today plans comfortably. The exposure gets
   smoother; the page costs about what it did. Aiming turns a refusal into a
   feature, which is the part that matters most.

   Selecting everything is not a special case: it aims at every stroke, which
   is what the whole page already did. */
function tweenAimFromSelection(f){
  if(!f || !selSpans || !selSpans.length) return null;
  const vis = tweenVisible(f);
  const aim = [];
  vis.inkSpans.forEach((span, i) => {
    // A run is aimed when the selection covers any of it. Whole strokes only,
    // which is the same rule the marquee itself uses -- half a stroke is not
    // something this effect could pair against the next page anyway.
    for(const [a, b] of selSpans)
      if(span[0] < b && a < span[1]){ aim.push(i); return; }
  });
  // Every stroke aimed is the whole page, which is what the button did before
  // there was a selection. Saying so costs a recipe field and a branch below.
  if(!aim.length || aim.length === vis.ink.length) return null;
  return aim;
}

/* Both pages resampled onto a shared structure. Returns {a, b} frame-shaped
   COPIES -- the user's pages are never touched, so an in-between they undo
   leaves the poses exactly as they drew them. Null when the stroke counts
   differ, which is the one case still declined. */
function tweenAlign(a, b){
  // The INK of each page, not its runs: see tweenVisible. An eraser is not a
  // pose to interpolate.
  const ra = tweenVisible(a).ink, rb = tweenVisible(b).ink;
  if(!ra.length || !rb.length) return null;
  /* PAIRED BY SHAPE, not by the order your hand happened to take, and not
     requiring the two pages to hold the same number of strokes. tweenMatch
     returns a partner for each run of a, or null where nothing is decisively
     its partner -- and a run with no partner is not a failure, it is a stroke
     that did not move, which the caller draws once. */
  const pairing = tweenMatch(ra, rb);
  /* IF NOTHING MOVED, SAMPLE EVERYTHING. Holding a stroke still is a way of
     separating the part that moves from the part that does not, and where
     nothing moves there is nothing to separate -- so the rule switches itself
     off rather than deciding, on the artist's behalf, that the button they
     pressed had nothing to do. Two nearly identical pages get exactly the
     exposure they got before this release. */
  let anyMoved = false;
  for(let s = 0; s < ra.length; s++){
    const m = pairing[s];
    if(!m) continue;
    if(!tweenHeldStill(ra[s], m.reversed ? rb[m.j].slice().reverse() : rb[m.j])){
      anyMoved = true; break;
    }
  }
  const A = { strokes: [], strokeGroups: [] };
  const B = { strokes: [], strokeGroups: [] };
  const unpaired = [];
  for(let s = 0; s < ra.length; s++){
    const m = pairing[s];
    if(!m){ unpaired.push(ra[s]); continue; }
    // Drawn once, not sampled: see tweenHeldStill. An unpaired stroke and an
    // unmoved one get the same treatment because they want the same picture.
    if(anyMoved && tweenHeldStill(ra[s], m.reversed ? rb[m.j].slice().reverse() : rb[m.j])){
      unpaired.push(ra[s]); continue;
    }
    // A limb redrawn from the other end is the same limb, and the matcher says
    // so -- but the interpolation has to see it that way too, or the stroke
    // turns itself inside out on the way across.
    const partner = m.reversed ? rb[m.j].slice().reverse() : rb[m.j];
    // The denser of the two, so the pose that was drawn more carefully is the
    // one that keeps its detail.
    const n = Math.max(ra[s].length, partner.length);
    const pa = tweenResample(ra[s], n), pb = tweenResample(partner, n);
    A.strokes.push(...pa); A.strokeGroups.push(pa.length);
    B.strokes.push(...pb); B.strokeGroups.push(pb.length);
  }
  if(!A.strokeGroups.length) return null;      // nothing paired at all
  return { a: A, b: B, unpaired: unpaired, anyMoved: anyMoved };
}

function tweenMismatch(a, b){
  if(!a || !b) return 'two pages';
  if(!a.strokes.length || !b.strokes.length) return 'two pages with drawing on them';
  /* the POINT counts are no longer part of this. They used to be, and
     that made a hand-redrawn pose refuse -- see the tweenAlign note above. The
     stroke COUNT still is: pairing three strokes against four means choosing
     which one has no partner, and that guess is still declined.

     v296: and the count is of VISIBLE INK. strokeGroups counts erasers and
     strokes that have been rubbed out; neither is on the page, and a refusal
     naming them is one nobody can act on. */
  const ia = tweenVisible(a).ink, ib = tweenVisible(b).ink;
  if(!ia.length || !ib.length) return 'two pages with drawing on them';
  /* THE COUNTS NO LONGER HAVE TO AGREE. They did until v296, and the refusal
     that enforced it -- "this one has 5, the next has 7" -- was the wall the
     owner hit every time he drew the next pose by hand instead of duplicating
     it. Strokes are paired by shape now, and one with no partner is drawn
     once rather than refused. What is left to decline is the case where NOTHING
     on the two pages resembles anything: two unrelated drawings, where every
     pairing would be a guess. */
  if(!tweenMatch(ia, ib).some(m => m))
    return 'two poses with something in common \u2014 nothing on this page '
         + 'resembles anything on the next one';
  return null;
}

/* Opacity rides INSIDE the colour, and the FORM it is written in is the whole
   difference between an exposure that plays and one that stalls.

   THE BUG THIS FIXES, reported from a phone: "it takes 2 seconds to play 3
   frames". paintStatic gives every translucent stroke its own offscreen layer
   -- clear a full canvas, redraw, composite it back -- to stop a see-through
   stroke beading at its own overlaps. That is right for a stroke somebody drew.
   An exposure is 27 samples of every limb, so a six-limb figure is 162
   translucent strokes and ~486 full-canvas operations PER FRAME. Measured: 221
   ms to render one in-between against a 12 fps budget of 83 ms, and worse on a
   denser drawing. The render blocks the timer, so the previous frame sits on
   screen while it works -- which is exactly what the pauses were.

   AND THE LAYERING IS WRONG FOR THIS CONTENT ANYWAY. It exists to stop a stroke
   compounding at its own overlaps; an exposure IS compounding overlaps. The
   density where samples pile up is the effect.

   So the fade is written as an 8-digit hex (#rrggbbaa) rather than rgba(). Both
   renderers decide whether to layer by matching the rgba() FUNCTION form --
   alphaOf here, parseStrokeAlpha in app.js, which is also the player's renderer
   -- and neither matches a hex. Canvas honours the alpha either way and
   accumulates it (verified: two passes of #ffffff21 over black give 33 then
   61). Result: 221 ms -> 5.6 ms, the same picture, and NOTHING else changes --
   no new field, no renderer edit, no contract for the player to learn.

   IT IS A DELIBERATE USE OF THE FORM, not an accident of one. Teaching alphaOf
   to understand hex would make exposures slow again -- not broken, just slow --
   so verify_tween pins the render cost, which is the assertion that would catch
   it. Anything a user draws still arrives as rgba() and still gets its layer. */
function tweenFade(col, mul){
  const solid = solidOf(col);
  // strokeAlphaOf, not alphaOf: an 8-digit hex is what an in-between writes, so
  // this is the path taken when someone makes an in-between OF an in-between.
  // Reading its alpha as 1 left those samples at their existing alpha, unfaded.
  const a = Math.max(0, Math.min(1, strokeAlphaOf(col) * mul));
  const hx = n => ('0' + Math.round(n).toString(16)).slice(-2);
  const m = /^rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i.exec(solid);
  if(m) return '#' + hx(+m[1]) + hx(+m[2]) + hx(+m[3]) + hx(a * 255);
  const h = /^#([0-9a-f]{6})(?:[0-9a-f]{2})?$/i.exec(String(col).trim());
  if(h) return '#' + h[1].toLowerCase() + hx(a * 255);
  return col;
}

/* Builds the exposure between pages A and B. Returns a frame, or null with the
   reason already chipped. */
// What the last buildTween sampled and what it carried, for the message.
let tweenLastReport = null;
function buildTween(a, b, want){
  tweenLastReport = null;
  const why = tweenMismatch(a, b);
  if(why){ chip('A motion smear needs ' + why); return null; }
  /* Everything below reads a.strokes / a.strokeGroups / b.strokes and pairs
     them index for index, so aligning HERE leaves all of it unchanged. The
     budget is computed on the aligned count, not the original: resampling
     takes the denser of the two runs, so the exposure can be built from more
     points than either page holds and budgeting on the source would let it
     past the server's cap. */
  // Captured BEFORE the reassignment below: tweenAlign returns ink-only copies,
  // so this is the last moment the page's own erasers are in hand.
  const carried = tweenVisible(a).erase;
  /* AIMED, when the artist selected the part that moves. The aim names ink run
     ordinals ON THIS PAGE ONLY. It used to name them on both, which was fair
     while the counts had to agree -- run 2 here was run 2 there -- and is
     wrong now that they need not: the matcher finds each aimed stroke's
     partner wherever it sits on the next page. The unaimed runs are not
     interpolated at all: they are drawn ONCE, from THIS page, exactly as they
     sit on it. */
  const aim = (want && Array.isArray(want.aim) && want.aim.length) ? want.aim : null;
  /* FROM THE RECIPE, not from the live setting. A page rebuilt out of a draft
     has to come back the weight it was MADE at, or changing the control would
     silently repaint every smear already in the flipbook. Absent (every draft
     written before this existed) reads as 1, which is exactly today's page. */
  const smw = (want && typeof want.alpha === 'number' && isFinite(want.alpha))
    ? Math.max(0.25, Math.min(2.5, want.alpha)) : 1;
  let still = [];
  if(aim){
    const va = tweenVisible(a);
    const f = { strokes: [], strokeGroups: [], hold: 1 };
    aim.forEach(i => { const r = va.ink[i]; if(!r) return;
      r.forEach(q => f.strokes.push(q)); f.strokeGroups.push(r.length); });
    if(!f.strokeGroups.length){ chip('A motion smear needs a stroke to aim at'); return null; }
    still = va.ink.filter((_, i) => aim.indexOf(i) < 0);
    a = f;                       // b is left whole: the matcher searches all of it
  }
  const aligned = tweenAlign(a, b);
  if(!aligned){ chip('A motion smear needs two poses with something in common'); return null; }
  // A stroke the matcher could not place is drawn once, exactly like a stroke
  // the artist chose not to aim at. Same picture, same code path.
  if(aligned.unpaired && aligned.unpaired.length) still = still.concat(aligned.unpaired);
  const anyMovedHere = !!aligned.anyMoved;
  a = aligned.a; b = aligned.b;
  const per = a.strokes.length;
  /* CLOSED SHAPES ARE COUNTED, AND SAID (SK-AUD-008; acquisition audit of
     v302). A ring swept along its axis genuinely fills a tube, and N outlines
     of it read as a wireframe -- the crochet stitch FUTURE.md 6g measured and
     the along-motion engine of v302 could not escape. That is geometry, not
     sampling: the effect's known limit, with a price nobody wants to pay. What
     CAN be done is to tell the person, at the moment they see it, that the
     band is the closed shape and not their drawing going wrong, and that
     aiming the smear at the part that moves (Select) keeps the outline sharp.
     A run is closed when its ends meet -- within two brush widths, or 8% of
     its own extent, whichever is larger -- and it is big enough to be a
     shape rather than a dot. Measured on the aligned strokes, which are
     exactly the ones about to be smeared. */
  const closedRuns = tweenClosedRuns(a);
  // A REBUILT PAGE HAS TO COME BACK THE SAME. The plan depends on the frame
  // rate through tweenRenderCap, so regenerating a stored smear at a different
  // Tune setting would quietly produce a coarser or finer page than the one the
  // artist accepted. The recipe carries the plan it was made with, and a rebuild
  // asks for exactly that (v295).
  const plan = (want && typeof want.n === 'number' && typeof want.passes === 'number')
    ? { n: want.n, passes: want.passes }
    : tweenPlan(per, a.strokeGroups.length, undefined,
                { points: still.reduce((t, r) => t + r.length, 0), groups: still.length });
  if(!plan){
    chip('This page is too heavy for a motion smear');
    return null;
  }
  const n = plan.n;
  // The blur passes actually used: the LAST `passes` of the table, so dropping
  // one drops the widest, faintest halo and keeps the core.
  let blur = TWEEN_BLUR.slice(TWEEN_BLUR.length - plan.passes);
  // Enough per sample that the exposure sums to a readable figure, capped so a
  // short sample count does not come out as a stack of hard copies. Trimmed
  // when there is a halo carrying part of the weight.
  let fade = Math.min(0.30, Math.max(0.06, 2.6 / n)) * tweenTrim(blur) * smw;
  // Shed any pass too faint to carry this drawing's colour — see
  // TWEEN_HUE_MIN. The core is always kept: it is the drawing, not the halo.
  // Coarsening the exposure instead would trade smoothness for colour on every
  // page; this costs the halo only, and only on the pages that cannot hold one.
  const dark = frameDarkest(a);
  const keep = blur.filter((p, i) => i === blur.length - 1
                                  || fade * p.a * dark >= TWEEN_HUE_MIN);
  if(keep.length !== blur.length){
    blur = keep;
    // Fewer passes lay down less ink, so the core is re-trimmed for the set
    // that actually survived.
    fade = Math.min(0.30, Math.max(0.06, 2.6 / n)) * tweenTrim(blur) * smw;
  }
  const out = { strokes: [], strokeGroups: [], hold: 1 };
  /* WHAT DID NOT MOVE, drawn once and at full strength, before the exposure so
     the trail lays over it. This is the whole visible difference between an
     aimed smear and the shipped one: the still parts stop being 27 translucent
     copies of themselves and go back to being ink. */
  for(const run of still){
    run.forEach((q, i) => {
      const c = Object.assign({}, q);
      if(i === 0) c.start = true; else delete c.start;
      out.strokes.push(c);
    });
    out.strokeGroups.push(run.length);
  }
  /* THE LIGHT PATH. Everything above -- the aim, the matcher, the strokes that
     did not move -- is shared; only what gets emitted for the strokes that DID
     move changes. `lead` rides in the recipe, so a stored page rebuilds through
     this same branch and comes back the page that was saved. */
  if(want && want.lead){
    /* THE LEAD COVERS WHAT IS BEING SMEARED, NOT THE WHOLE PAGE. Built from
       the pages AS THEY CAME IN it rebuilt every stroke -- including the ones
       the loop above just
       emitted once as `still` -- so an aimed page drew its unmoved strokes
       TWICE and came out heavier than the un-aimed one it was supposed to beat
       (94 points against 90). `a` and `b` here are post-alignment: exactly the
       strokes that paired, which is exactly what the trail samples too. What
       did not pair, and what the artist did not aim at, is in `still`. */
    const lp = buildInbetween(a, b, 0.5);
    if(lp){
      /* Measured on the strokes being smeared, not on the whole page: how far
         the ink travels, and how wide it is. `a` and `b` are post-alignment, so
         index i on one is the same piece of ink as index i on the other. Mean
         displacement rather than max, so one far-flung point does not set the
         spacing for everything. */
      let sumTravel = 0, sumSize = 0, nPair = 0;
      for(let i = 0; i < a.strokes.length; i++){
        const pa = a.strokes[i], pb = b.strokes[i];
        if(!pa || !pb) continue;
        sumTravel += Math.hypot(pb.x - pa.x, pb.y - pa.y);
        sumSize += (typeof pa.size === 'number' ? pa.size : 6);
        nPair++;
      }
      const travel = nPair ? sumTravel / nPair : 0;
      const brush = nPair ? sumSize / nPair : 6;
      // The trail spans half the travel: the pose sits at the midpoint.
      const trailLen = travel * 0.5;
      const step = Math.max(0.5, brush * SMEAR_TRAIL_OVERLAP);
      const ghosts = Math.max(SMEAR_TRAIL_MIN,
                              Math.min(SMEAR_TRAIL_MAX, Math.round(trailLen / step)));
      /* How many ghosts land on one pixel: the brush divided by the gap, never
         fewer than one and never more than there are. At the spacing above this
         is 1/OVERLAP and the alpha comes out at exactly SMEAR_TRAIL_ALPHA, so
         the ball is the ball. It rises only where a clamp piled them up. */
      const cover = Math.max(1, Math.min(ghosts, brush / (trailLen / ghosts)));
      const trailAlpha = SMEAR_TRAIL_ALPHA * smw / Math.max(1, cover * SMEAR_TRAIL_OVERLAP);
      /* THE RAMP IS RESCALED SO ITS FAINT END IS STILL VISIBLE (SK-AUD-009).
         A pass cannot carry the ink's colour below SMEAR_TRAIL_FLOOR, and the
         ramp used to run from ZERO, so every ghost under the floor was culled
         -- and those are the ones at the far end of the trail. At the shipped
         cap that cut the first quarter of the ramp (t^2 < 3/51 for t < 0.24),
         so the visible trail reached ~75% of the half-gap it was allowed and
         it was seen stop short. The ramp now runs from the floor to the
         cap: the farthest ghost is the faintest one that can be painted, and
         it sits where the object came from. The cull stays as a guard for a
         cap that is itself under the floor (a very light weight over a pile),
         where nothing at any position could be painted. */
      const floorT = trailAlpha > SMEAR_TRAIL_FLOOR
        ? Math.pow(SMEAR_TRAIL_FLOOR / trailAlpha, 1 / SMEAR_TRAIL_FALLOFF) : 1;
      for(let sIdx = 0; sIdx < ghosts; sIdx++){
        const frac = sIdx / ghosts;
        /* THE TRAIL REACHES BACK TO THE POSE, NOT PAST IT. The pose is at the
           midpoint, so the ghosts span 0 -> 0.5 of the travel; spanning the
           whole gap puts the faintest ones AHEAD of the ball, which renders as
           a trail pointing the wrong way. `frac` still runs 0..1 for the alpha
           ramp -- it is the POSITION that is halved. */
        const pos = frac * 0.5;
        const av = trailAlpha * Math.pow(floorT + (1 - floorT) * frac, SMEAR_TRAIL_FALLOFF);
        if(av * 255 < 3) continue;   // below this a pass cannot carry the ink's colour
        let at2 = 0;
        for(let g = 0; g < a.strokeGroups.length; g++){
          const count = a.strokeGroups[g];
          const run = [];
          for(let k = 0; k < count; k++){
            const pa = a.strokes[at2 + k], pb = b.strokes[at2 + k];
            const q = Object.assign({}, pa);
            q.x = pa.x + (pb.x - pa.x) * pos;
            q.y = pa.y + (pb.y - pa.y) * pos;
            if(typeof pa.size === 'number')
              q.size = pa.size + tweenSoftEdge(pa.size) * (1 - frac);
            q.color = tweenFade(pa.color, av);
            run.push(q);
          }
          const cut = tweenResample(run, Math.max(3, Math.round(count / SMEAR_TRAIL_COARSE)));
          cut.forEach((q, i) => {
            if(i === 0) q.start = true; else delete q.start;
            out.strokes.push(q);
          });
          out.strokeGroups.push(cut.length);
          at2 += count;
        }
      }
      // The pose last and at full strength: the trail is history, this is now.
      let k2 = 0;
      for(const cnt of lp.strokeGroups){
        for(let i = 0; i < cnt; i++){
          const q = Object.assign({}, lp.strokes[k2 + i]);
          if(i === 0) q.start = true; else delete q.start;
          out.strokes.push(q);
        }
        out.strokeGroups.push(cnt); k2 += cnt;
      }
      for(const run of carried){
        run.forEach((q, i) => {
          const c = Object.assign({}, q);
          if(i === 0) c.start = true; else delete c.start;
          out.strokes.push(c);
        });
        out.strokeGroups.push(run.length);
      }
      genRecipe.set(out, aim ? { k: 'smear', n: n, passes: 1, lead: 1, alpha: smw, aim: aim.slice() }
                             : { k: 'smear', n: n, passes: 1, lead: 1, alpha: smw });
      tweenLastReport = { sampled: a.strokeGroups.length, carried: still.length,
                          anyMoved: anyMovedHere, closed: closedRuns };
      return out;
    }
  }
  // What it would take to make this page again, which is all the draft needs to
  // store instead of the points below. Beside the frame, never on it.
  /* THE AIM IS PART OF THE RECIPE. applyPayload rebuilds a stored page by
     calling buildTween(prev, next, recipe), so a recipe that does not carry
     the aim rebuilds an AIMED page as a whole-page smear -- a draft that comes
     back different from the one that was saved, silently, which is worse than
     not storing it at all. */
  genRecipe.set(out, aim ? { k: 'smear', n: n, passes: blur.length, alpha: smw, aim: aim.slice() }
                         : { k: 'smear', n: n, passes: blur.length, alpha: smw });
  /* WHAT IT DID, for the caller to say out loud. Reported with a picture: a
     generated page that "is just a copy of slide 1" -- which is exactly what a
     smear looks like when nothing on the two pages moved far enough to sample,
     and the chip said "Motion smear added" either way. A person cannot tell
     "it worked and the motion is small" from "it found nothing to smear", and
     neither could I from the screenshot. The page says so now. */
  tweenLastReport = { sampled: a.strokeGroups.length, carried: still.length, closed: closedRuns,
                      anyMoved: anyMovedHere };
  for(let s = 0; s <= n; s++){
    const t = s / n;
    for(let p = 0; p < blur.length; p++){
      const pass = blur[p];
      let at = 0;
      for(let g = 0; g < a.strokeGroups.length; g++){
        const count = a.strokeGroups[g];
        for(let k = 0; k < count; k++){
          const pa = a.strokes[at + k], pb = b.strokes[at + k];
          const q = Object.assign({}, pa);
          q.x = pa.x + (pb.x - pa.x) * t;
          q.y = pa.y + (pb.y - pa.y) * t;
            if(typeof pa.size === 'number'){
            const base = (typeof pb.size === 'number')
              ? pa.size + (pb.size - pa.size) * t : pa.size;
            q.size = base + tweenSoftEdge(base) * pass.d;
          }
          q.color = tweenFade(pa.color, fade * pass.a);
          // Every sample is its own stroke, so `start` belongs on its first point
          // and nowhere else -- copying pa.start wholesale would mint a start
          // partway through a run, which is the shape the server rejects.
          if(k === 0) q.start = true; else delete q.start;
          // Timestamps march across the exposure so REPLAY draws it as a sweep
          // rather than flashing the whole thing into existence at once. All
          // passes of one sample share a timestamp: the halo and the core are
          // one ghost, and staggering them would replay as a pulsing edge.
          if(typeof pa.t === 'number') q.t = pa.t + (s * 8);
          out.strokes.push(q);
        }
        out.strokeGroups.push(count);
        at += count;
      }
    }
  }
  /* WHAT YOU RUBBED OUT STAYS RUBBED OUT. The erasers are not sampled -- an
     eraser swept across the motion is a hole dragged through the drawing, and
     that is the defect this release fixed -- but they are not dropped either,
     or the hole the artist made in the first pose would fill itself back in.
     They go on LAST because destination-out only removes what is already
     painted, and once, at the position they were drawn. */
  for(const run of carried){
    run.forEach((p, i) => {
      const q = Object.assign({}, p);
      if(i === 0) q.start = true; else delete q.start;
      out.strokes.push(q);
    });
    out.strokeGroups.push(run.length);
  }
  return out;
}

/* v261's "Rebuild in-betweens" (the ⋯ menu item and its three helpers) was
   removed in v290 at the owner's call: an in-between keeps the sample count it
   was made with, and a page that should be lighter is re-added, not rebuilt. */

/* THE INSERT TAKES ITS TIME FROM THE PAGE BEFORE IT, RATHER THAN ADDING TO IT.

   This is the defect the whole feature was built on top of. addTween() spliced a
   page in at hold 1 beside poses at hold 1, so the interval between two drawings
   went from one slot to two and THE MOTION PLAYED AT HALF SPEED. Measured through
   the button on two poses 200px apart: 83ms of travel became 125ms, and across a
   long run it approaches 2x. A file with smears on the way out and none on the
   way back came out with its two legs at 1.405 and 0.703 px/ms -- the artist drew
   both legs at the same density, and the feature put the asymmetry there.

   `hold` cannot go below 1, so a pose at hold 1 has no slot to give. It has to be
   given one first: DOUBLE the stored rate and every stored hold, which changes no
   page's duration at all, and then the pose can hand half of itself over. After
   the carve, pose + in-between occupy exactly what the pose occupied alone.

   Returns {at, hold} -- where the page goes, and how many slots were freed for
   it -- or null when the interval cannot be cut any finer. */
function carveForInsert(at){
  if(frameHold(frames[at]) < 2){
    /* SUBDIVIDING HAS TO BE BOUNDED, and the first version was not. Doubling
       whenever the page before had no slot to give compounds: inserting beside a
       page that is ITSELF an insert doubles again, and a run of fifteen poses
       walked fps to 393,216 and subdiv to 16,384 before anyone noticed, because
       every doubling makes more hold-1 pages for the next one to trip over.
       Bounded at 8x the artist's rate, which buys halves, quarters and eighths;
       past that the honest answer is that the interval is already as fine as
       this format cuts, and a page that cannot be carved for is not inserted. */
    /* The bound is the FORMAT's, read off the document, not a counter of how
       many times this session has subdivided. A counter that only grows refuses
       on a document it has never seen -- a fresh page after a Clear all, or a
       fixture that builds `frames` by hand -- and the refusal has nothing to do
       with the pages actually in front of it. Doubling multiplies every hold, so
       holds of 1 reach MAX_HOLD after three doublings and the check below is
       self-limiting: subdiv cannot exceed 8 whatever the counter says. */
    // Doubling every hold must not push one past what holdOf() will read back,
    // or the clamp silently shortens it and the document speeds up.
    for(const f of frames) if(frameHold(f) * 2 > MAX_HOLD) return null;
    // Nothing on screen changes length -- every page keeps hold/fps.
    fps *= 2; subdiv *= 2;
    for(const f of frames) f.hold = frameHold(f) * 2;
  }
  /* SPLIT THE INTERVAL, don't shave ONE SLOT off the end of it. This took a
     single slot however long the pose was held, which is right at hold 2 and 3
     and wrong at every hold above them -- and the badge offers x4 directly, so
     a hold of 4 is one tap away on a fresh document:

         pose held   was        is      at 12fps, where the midpoint lands
              2      1:1       1:1      half way        half way
              3      2:1       2:1      2/3 of the way  (3 slots cut no finer)
              4      3:1       2:2      250 of 333ms -> 167 of 333ms
              8      7:1       4:4      583 of 667ms -> 333 of 667ms

     A GENERATED PAGE IS A MIDPOINT. Its geometry is the pose half way between
     two drawings, and a midpoint that is shown for the last eighth of the
     interval is not at the middle of anything -- it reads as the first pose
     hanging and then a flicker before the second. That is the same complaint
     the doubling above was written to answer, arriving by the other road: that
     one was the interval getting LONGER, this one is it landing off centre.

     The pose keeps the odd slot, because it is a drawing somebody made and the
     other one is not. What must not change is the SUM: the pair occupies
     exactly what the pose occupied alone, so no page after this one moves. */
  const whole = frameHold(frames[at]);
  // At least 2: either it already was, or the doubling above just made it so.
  const give = Math.floor(whole / 2);
  frames[at].hold = whole - give;
  return { at: at + 1, hold: give };
}

/* ---------- undoing a generated page ----------------------------------------
   A CARVE IS NOT A STROKE, AND UNDO USED TO TREAT IT AS ONE. addTween and
   addInbetween inserted a page and cleared the redo stack but never wrote to
   actionLog, so undoStroke fell straight through to its generic tail -- which
   pops the last stroke GROUP off the current page. The current page, after
   `idx++`, is the generated one. Measured on two poses: smear added ->
   3 pages, groups 14, points 134; one Undo -> still 3 pages, groups 13, points
   104, chip still reading "Motion smear added". The 30 points it removed were
   the full-strength pose, so the page was left as a trail with nothing at its
   head, and pressing Undo again ate into the artist's own stroke history. The
   note at the head of the matcher justifies a known mispairing risk with the
   words "undo is one tap"; it was not.

   THE STATE IS RESTORED, NOT INVERTED -- the same reasoning selframe records.
   carveForInsert may multiply fps and subdiv and rewrite every page's hold, and
   inverting that means dividing, which does not round-trip once a hold has been
   clamped. Snapshotting the three values and putting them back is exact. */
function genCarveState(){
  // Holds by page, not by place, for noteAction's reason: an index list put
  // back after a Duplicate gave every later page its neighbour's hold.
  return { fps: fps, subdiv: subdiv, holds: frames.map(f => [f, f.hold]) };
}

function noteGenPage(at, was, page, label){
  // `page` is kept by reference on purpose: genRecipe is a WeakMap keyed on the
  // frame object, so holding the same object is what lets a redone page still
  // rebuild from its recipe instead of falling back to raw strokes.
  noteAction({ type: 'genpage', at: at, label: label, page: page,
               before: was, after: genCarveState() });
}

function applyCarveState(s){
  fps = s.fps; subdiv = s.subdiv;
  for(const [f, h] of s.holds) if(frames.includes(f)) f.hold = h;
}

/* Inserts the exposure between this page and the next. */
/* WOULD THIS GENERATED PAGE STILL FIT THE DOCUMENT?
 *
 * The answer the editors could not give until v301. Every per-frame cap in
 * this file -- TWEEN_POINT_CAP, TWEEN_GROUP_CAP -- is about ONE page against
 * the server's per-frame ceiling. MAX_TOTAL_POINTS is about the whole Skribl,
 * it is enforced only by the server, and it was therefore discovered at POST:
 * "Too many points overall", after the flipbook was drawn.
 *
 * The limit itself lives in lib/pointbudget.js beside the server's own value,
 * for the reason lib/holdtiming.js exists: a limit enforced in one place and
 * guessed at in another is not a limit. verify_sharedrules.py fails if the two
 * ever disagree.
 *
 * SAID WITH THE NUMBERS, because "too big" is not actionable and the share
 * error's version of this sentence was not either. A generated page costs
 * about 27x a hand-drawn one, so what a person can DO about it is delete a
 * smear -- and the message says which pages are the expensive ones.
 */
function budgetAllows(page, what){
  const B = window.SkriblPointBudget;
  // No module -> no new refusal. The server still has the last word, exactly
  // as it did before this check existed; a missing script must not take the
  // button away.
  if(!B || !page || !page.strokes) return true;
  /* THE PAGE CEILING FIRST, because it is the one that arrives first. A smear
     costs two pages -- the pose and the generated page -- so 200 pages lands
     at about 99 smears, and on every drawing weight measured that is well
     before the points run out: 201 pages at 42% of the point budget on the
     fixture this was found with. Checked for ONE page, which is what every
     caller here adds. */
  if(B.pagesWouldFit && !B.pagesWouldFit(frames, 1)){
    chip((what || 'That') + ' would make page ' + (frames.length + 1)
         + ', and a ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' holds ' + B.MAX_FRAMES
         + '. Delete a page to make room.');
    return false;
  }
  if(B.wouldFit(frames, page.strokes.length)) return true;
  const d = B.describe(frames, f => !!genRecipe.get(f));
  const over = B.totalPoints(frames) + page.strokes.length - d.limit;
  chip((what || 'That') + ' would not fit — this ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' is at '
       + d.pct + '% of what it can hold'
       + (d.generatedPages
          ? ', and ' + Math.round(100 * d.generated / Math.max(1, d.total))
            + '% of that is its ' + d.generatedPages + ' generated page'
            + (d.generatedPages === 1 ? '' : 's')
          : '')
       + '. Delete one to make room (about ' + over + ' points over).');
  return false;
}

function addTween(){
  if(playing) return;
  if(dbHeld('pages')) return;   // a page added, drawing back
  if(moveMode){ chip('Finish or cancel the move first'); return; }
  const a = frames[idx], b = frames[idx + 1];
  if(!b){ chip('A motion smear goes between two pages: add the next pose first'); return; }
  /* AIMED BY THE SELECTION, when there is one. Select the arm and the arm
     smears while the figure stays ink -- which is the picture the effect is
     named after, and what it looked like on every example that read as motion
     rather than as a grey blob. With nothing selected this is the whole page,
     exactly as before. */
  const aim = tweenAimFromSelection(a);
  const t = buildTween(a, b, aim ? { lead: 1, alpha: smearWeight(), aim: aim }
                                : { lead: 1, alpha: smearWeight() });
  if(!t) return;
  /* THE DOCUMENT HAS A BUDGET AND THIS IS WHERE IT IS SPENT. The planner
     inside buildTween budgets this PAGE against the server's per-frame caps
     and knows nothing about the other 99. MAX_TOTAL_POINTS is a whole-Skribl
     limit, a generated page costs about 27x a hand-drawn one, and so a long
     flipbook of smears hits it -- and used to hit it at POST, after the work.
     Refusing to make the page is the kinder half-second. */
  if(!budgetAllows(t, 'A motion smear')) return;
  // The three fingerprints the draft checks before it trusts the recipe: this
  // page, and the two it was made from.
  const _r = genRecipe.get(t);
  if(_r){ _r.print = genPrint(t); _r.a = genPrint(a); _r.b = genPrint(b); }
  const _was = genCarveState();
  const _c = carveForInsert(idx);
  if(!_c){ chip('These pages are already as close together as they go'); return; }
  invalidateClearUndo(); redoStack.length = 0;
  // The slots carveForInsert freed, not a hard 1: see the split note there.
  t.hold = _c.hold;
  frames.splice(_c.at, 0, t); idx++;
  noteGenPage(_c.at, _was, t, 'Motion smear');
  buildStrip(); render(); scheduleSave(); syncFlipDuration(); scrollStripToActive(true);
  // Say WHICH it was. A person who selected part of the drawing and got the
  // same six words as always cannot tell whether the selection was read.
  const rep = tweenLastReport;
  const nOf = (k) => k + (k === 1 ? ' stroke' : ' strokes');
  /* THE CASE THAT PROMPTED THIS: "the middle slide is just a copy of slide 1".
     That is what a smear looks like when nothing travelled far enough to leave
     a trail, and the old message said "Motion smear added" regardless -- so
     there was no way to tell a working smear of a small motion from a page
     with nothing to smear. Now the page says which. */
  /* A CLOSED SHAPE IS NAMED WHEN IT IS SMEARED (SK-AUD-008; see buildTween):
     the band of copies it makes is the effect's limit, not a mistake, and the
     one thing that helps -- aiming at the part that moves -- is said here,
     where the band is on screen. */
  const closedNote = (rep && rep.closed)
    ? ' \u2014 a closed shape smears as a band; Select the part that moves to aim it' : '';
  chip(!rep ? 'Motion smear added'
    : !rep.anyMoved
      ? 'These two pages look the same \u2014 nothing moved far enough to smear'
    : rep.carried === 0 ? 'Motion smear added' + closedNote
    : ('Motion smear \u2014 ' + nOf(rep.sampled) + ' moved, '
       + rep.carried + ' drawn once' + closedNote));
}

/* ---------- the in-between, for real ----------------------------------

   ONE POSE, NOT THE WHOLE PATH. Motion Smear above integrates every instant
   between two pages into a single exposure. This emits the drawing AT one
   instant, which is what an animator means by an in-between and what the old
   label promised. It is also, for free, ~26x lighter: a crisp pose is about
   one source page of points where the exposure is one per sample per blur
   pass. Measured on the bake-off fixture: 5,184 points against 64.

   THREE THINGS HAVE TO BE RIGHT AND THEY ARE INDEPENDENT. Each was measured
   before it was written, on five drawn cases (translate, rotate, limb pose,
   redrawn in another stroke order, closed path started elsewhere):

   1. DIRECTION AND PHASE. A stroke drawn left-to-right on one page and
      right-to-left on the next pairs end-to-start, and a closed path has no
      first point at all -- two circles begun at opposite sides pair every
      point with its antipode, so the midpoint is the CENTRE. Measured: a
      radius-38 circle came out radius 0.0. A dot. Aligning phase first gives
      38.0.

   2. RIGID MOTION BEFORE SHAPE. Interpolating point-for-point walks each
      vertex down a straight line, so anything rotating cuts the chord of its
      own arc and shortens. Measured: a 53.9px forearm swinging 70 degrees came
      out 44.1px, -18.1%, and the limb visibly shrinks through the middle.
      Fitting translation+rotation+scale FIRST and interpolating that transform
      holds every segment to 0.000000% across the whole range.

   3. WHAT THE TRANSFORM CANNOT EXPLAIN. Once the big motion is taken out, what
      is left is genuine shape change, and it interpolates in the pose's own
      frame where it is small. Without this the pose snaps to B's shape at the
      end instead of arriving at it.

   WHAT THIS STILL DOES NOT DO, said plainly because the Help says it too:
   strokes are paired IN THE ORDER THEY WERE DRAWN, exactly as Motion Smear
   pairs them. Redraw the next pose with the strokes in a different order and
   stroke 1 pairs with whatever you happened to draw first, which on the
   bake-off fixture is a face pairing its outline with its mouth. No amount of
   direction, phase or transform work repairs that -- it needs a real matcher,
   and that is a separate job. Until it exists the refusal below is the honest
   answer for a different NUMBER of strokes, and the Help names drawing order
   as the thing to keep. */

function ibClosed(pts){
  if(pts.length < 4) return false;
  let len = 0;
  for(let i = 1; i < pts.length; i++)
    len += Math.hypot(pts[i].x - pts[i-1].x, pts[i].y - pts[i-1].y);
  if(!(len > 0)) return false;
  return Math.hypot(pts[0].x - pts[pts.length-1].x,
                    pts[0].y - pts[pts.length-1].y) < len * 0.12;
}
/* Squared distance between correspondingly sampled points, with no fit in
   between. Used for OPEN paths only -- see ibPhase for why asking the fit which
   end of a stroke is its start gets the answer wrong. */
function ibCost(pa, pb){
  let s = 0;
  for(let i = 0; i < pa.length; i++){
    const dx = pa[i].x - pb[i].x, dy = pa[i].y - pb[i].y;
    s += dx * dx + dy * dy;
  }
  return s;
}
const ibSpin = (a, k) => a.slice(k).concat(a.slice(0, k));

/* How much a turn has to EARN before the fit is allowed to claim it, as a
   fraction of the arc a typical point would travel. See ibPhase. */
/* How many of the coarse pass's brackets get refined. One is cheaper and was
   measured failing: a local minimum 8% off the exhaustive answer on 1 of 75
   fixtures. Three matches it exactly on all 75. The coarse scores are already
   in hand, so the runners-up are free to keep. */
const IB_PHASE_BRACKETS = 3;
const IB_TURN_PENALTY = 0.15;

/* Which rotation of a closed path lines up with pose A -- SCORED AFTER THE
   SIMILARITY FIT, not before it.

   THIS USED TO SCORE BY RAW POINT DISTANCE and hand the winner to ibFit, which
   is backwards: for a shape that has TURNED, the correspondence whose points
   land nearest in page coordinates is exactly the one that explains the turn
   away. The fit then had a wrong angle to work from, and ibApply rotated by a
   wrong angle x t. Measured on the corpus at t = 0.5, an L rotated a half-turn
   was fitted at 2.8 degrees carrying 44.42px of residual when 180.00 degrees
   with 0.00px was available -- and that answer was the UNSPUN correspondence,
   so the old scorer took a perfect pairing and spun it into a melted bean. A
   square turning 51.6 degrees came out a rounded heptagon the same way.

   RESIDUAL ALONE IS NOT ENOUGH, and this is the half that is easy to miss. A
   straight line recorded end-to-start fits as a 180-degree rotation with
   EXACTLY the residual of not turning at all -- both zero -- and an eye-lid arc
   flattening to a line ties the same way. Scored on residual only, a stick
   figure's arms swing the long way round and a gently tilting line snaps
   vertical; both were measured, and neither is visible in the rotation cases
   that motivated the change. So the score carries a penalty on |angle|, scaled
   by the pose's mean radius so that it is in PIXELS, like the residual it joins.
   Among explanations that fit equally well, the smaller motion is the one the
   artist meant. Swept over 0, 0.05, 0.15, 0.30 and 0.60: at 0.15 three runs
   improve and none regress, and the plateau is wide enough that the exact
   value is not load-bearing.

   WHAT IT STILL CANNOT DO, recorded rather than left to be discovered: ibFit is
   a similarity -- rotation and UNIFORM scale. A squash is an anisotropic scale,
   which the model cannot express, so a tall ellipse becoming a wide one is
   explained as the same ellipse turned 90 degrees, at a residual of 5.85px
   against 92.32px for any uniform-scale alternative. The penalty cannot close a
   gap that size and should not try. Fixing that means fitting non-uniform
   scale, which is a different change.

   THE SEARCH IS COARSE THEN REFINED, AND SCORES AT FULL RESOLUTION THROUGHOUT.
   Scoring the coarse pass on a 24-point resample is cheaper and loses the
   optimum: measured, it misses the multi-object case by 1.3-2.6px at every
   point count from 120 up. Probing full-resolution spins at a coarse STRIDE
   instead matches an exhaustive search 25/25 at n = 120, 300 and 600, for about
   the same cost -- the refine window dominates either way -- at roughly 8ms per
   run at 600 points. */
function ibPhase(pa, pb){
  const n = pa.length;
  const cands = [pb, pb.slice().reverse()];
  let cx = 0, cy = 0;
  for(const p of pa){ cx += p.x / n; cy += p.y / n; }
  let rad = 0;
  for(const p of pa) rad += Math.hypot(p.x - cx, p.y - cy) / n;
  const score = (q) => {
    const T = ibFit(pa, q), loc = ibUnapply(q, T);
    let e = 0;
    for(let i = 0; i < n; i++) e += Math.hypot(loc[i].x - pa[i].x, loc[i].y - pa[i].y);
    return e / n + IB_TURN_PENALTY * Math.abs(T.angle) * rad;
  };
  if(!(ibClosed(pa) && ibClosed(pb))){
    /* Open path: direction only, and judged by RAW DISTANCE rather than by the
       score above. There is no phase to find -- the ends are the ends -- so the
       only question is whether the stroke was drawn backwards, and proximity
       answers it directly.

       SCORING THIS BRANCH AFTER THE FIT IS WRONG, and it was tried: a limb
       whose two poses SHARE their start point was fitted reversed, at 109
       degrees and scale 0.786, because reversing lets a similarity transform
       explain the shape more cheaply than the truth does. The in-between then
       abandoned the shared start point and came out inside-out. Fitting decides
       WHICH ROTATION of a closed loop lines up, where there is genuinely no
       canonical first point; it must not be asked which END of an open stroke
       is the start, because the drawing already says. */
    return ibCost(pa, cands[0]) <= ibCost(pa, cands[1]) ? cands[0] : cands[1];
  }
  const K = Math.min(n, 24);
  const stride = Math.max(1, Math.floor(n / K));
  /* THE REFINE WINDOW WAS THE SCALING CLIFF. The coarse pass is 48 probes
     whatever n is, but the refinement walked EVERY offset in +/- stride, and
     stride is n/24 -- so the refinement grew with the drawing while each probe
     is itself O(n). That is quadratic, and measured on a six-stroke figure it
     is what the owner's "slow" is:

         points per stroke      60    300    600   1200   2400
         ibPhase, ms          0.35   1.28   2.67   7.93   26.7
         the button, ms         19     50     84    167    353

     Four times the points from 600 to 2400 cost ten times the time.

     HALVING THE WINDOW INSTEAD, two probes a level, makes the refinement
     logarithmic: 201 probes become 12 at n = 2400. On its own that is not
     safe, and measuring said so -- the score surface is not always unimodal,
     and across 75 fixtures one landed in a local minimum 8% worse than the
     exhaustive answer.

     SO THE BEST THREE COARSE BRACKETS ARE REFINED, NOT THE BEST ONE. The
     coarse pass already computed all 48 scores; keeping the runners-up costs
     nothing and buys the robustness back. Measured over the same 75 fixtures
     -- five point counts, five phase offsets, three contour shapes -- against
     the exhaustive search it replaces:

         worst relative cost penalty    0.00%
         fixtures worse by over 1%      0 of 75
         refine probes at n = 2400      201 -> 36

     Exact agreement, not merely close, and still logarithmic. */
  const probes = [];
  let bc = Infinity, bestOrient = 0, bestK = 0;
  for(let o = 0; o < 2; o++)
    for(let k = 0; k < n; k += stride){
      const c = score(ibSpin(cands[o], k));
      probes.push({ o: o, k: k, c: c });
      if(c < bc){ bc = c; bestOrient = o; bestK = k; }
    }
  probes.sort((x, y) => x.c - y.c);
  let best = ibSpin(cands[bestOrient], bestK);
  for(const seed of probes.slice(0, IB_PHASE_BRACKETS)){
    const cand = cands[seed.o];
    let k0 = seed.k, cost = seed.c, win = stride;
    while(win > 1){
      const step = Math.max(1, Math.floor(win / 2));
      for(const d of [-step, step]){
        const k = ((k0 + d) % n + n) % n;
        const c = score(ibSpin(cand, k));
        if(c < cost){ cost = c; k0 = k; }
      }
      win = step;
    }
    if(cost < bc){ bc = cost; best = ibSpin(cand, k0); }
  }
  return best;
}

/* Similarity Procrustes: the translation, rotation and uniform scale that best
   carry pa onto pb. angle = atan2(sum of cross products, sum of dot products);
   scale = |(dot, cross)| / sum of |a|^2. Checked against a synthesised
   transform: recovers angle 0.700000 and scale 1.350000 exactly. */
function ibFit(pa, pb){
  const n = pa.length;
  let cax = 0, cay = 0, cbx = 0, cby = 0;
  for(let i = 0; i < n; i++){ cax += pa[i].x / n; cay += pa[i].y / n;
                              cbx += pb[i].x / n; cby += pb[i].y / n; }
  let num = 0, den = 0, norm = 0, normB = 0;
  for(let i = 0; i < n; i++){
    const ax = pa[i].x - cax, ay = pa[i].y - cay;
    const bx = pb[i].x - cbx, by = pb[i].y - cby;
    num += ax * by - ay * bx; den += ax * bx + ay * by;
    norm += ax * ax + ay * ay; normB += bx * bx + by * by;
  }
  /* A RUN THAT COLLAPSES TO A POINT HAS NO ROTATION AND NO SCALE TO FIND, and
     this guarded one of the two directions. `norm` is pa's spread about its own
     centroid and was tested; pb's was not, and pb is the side that gets DIVIDED
     BY -- ibUnapply carries pb back through 1 / T.scale.

     `T.scale || 1` there is a guard against exactly zero, and the value it has
     to survive is never exactly zero. A dot resampled to a run is n copies of
     one point, so its centroid comes back as 399.99999999999994 rather than
     400, every offset is float dust around 5e-14 instead of 0, and the fitted
     scale is 4.1e-31 -- small enough to be meaningless, large enough to sail
     past `|| 1`. Dividing by it put the in-between's stroke at x = 1.04e17.
     Measured, and on the shipped tree: a line on one page and a tap on the next
     produced a page whose ink was a hundred thousand million million pixels off
     canvas, which reads as a page that simply came out blank.

     THE MIRROR CASE ALREADY WORKED, which is why this went unseen: with the tap
     on the FIRST page it is `norm` that collapses, and that one was tested. Same
     two drawings, opposite order, one of them fine.

     So both extents are tested, by the same floor, and a degenerate fit returns
     the transform that is actually determined: the translation between the two
     centroids. The shape interpolation below still carries the run into the dot
     -- what is refused here is inventing a rotation and a scale out of dust. */
  if(!(norm > 1e-9) || !(normB > 1e-9))
    return { cax, cay, cbx, cby, angle: 0, scale: 1 };
  return { cax, cay, cbx, cby,
           angle: Math.atan2(num, den),
           scale: Math.hypot(den, num) / norm };
}
// The fitted transform, partway. Rotation interpolates through the SHORT arc
// because atan2 returns (-PI, PI]; a half turn is the one ambiguous case and
// either way round is equally right.
function ibApply(pts, T, t){
  const a = T.angle * t, sc = 1 + (T.scale - 1) * t;
  const c = Math.cos(a), sn = Math.sin(a);
  const cx = T.cax + (T.cbx - T.cax) * t, cy = T.cay + (T.cby - T.cay) * t;
  return pts.map(p => {
    const dx = p.x - T.cax, dy = p.y - T.cay, q = Object.assign({}, p);
    q.x = cx + (dx * c - dy * sn) * sc;
    q.y = cy + (dx * sn + dy * c) * sc;
    return q;
  });
}
// pb carried back into pa's frame, so what remains is shape change alone.
function ibUnapply(pts, T){
  const c = Math.cos(-T.angle), sn = Math.sin(-T.angle), s = 1 / (T.scale || 1);
  return pts.map(p => {
    const dx = (p.x - T.cbx) * s, dy = (p.y - T.cby) * s;
    return { x: T.cax + dx * c - dy * sn, y: T.cay + dx * sn + dy * c };
  });
}

/* WHAT YOU RUBBED OUT STAYS RUBBED OUT -- the in-between's half of a rule
   buildTween has enforced since v296 and this side never got, which is the
   same shape as v298's finding that addInbetween never got the matcher.

   buildInbetween walks tweenVisible(a).ink and nothing walks .erase, so a line
   with a rubbed-out middle came back SOLID on the generated page and the hole
   returned on the next one. Measured on corpus case 18: the generated page
   held one run with erase false, and the middle of the gap painted 8 dark
   pixels where it should paint none. A hole that heals and reappears is not a
   believable drawing, and nothing announced it.

   THE SMEAR'S ANSWER IS NOT THIS ONE, deliberately. buildTween carries the
   erasers through UNSAMPLED and at the position they were drawn, because a
   smear is many copies of a pose and an eraser swept along the motion is a
   hole dragged through the drawing. An in-between is ONE pose. If the erased
   stroke moved, its hole has to move with it or it lands where the ink no
   longer is -- so here the erasers are interpolated exactly as the ink is,
   through the same matcher and the same arc-length resampling.

   An eraser with no partner on the far page is carried as drawn, which is
   buildTween's rule and the honest one: a hole the artist made on THIS page is
   on the page you are inserting after. */
function tweenErasers(ea, eb, t){
  const copy = (r) => r.map(p => Object.assign({}, p));
  if(!ea.length) return [];
  if(!eb.length) return ea.map(copy);
  const pairing = tweenMatch(ea, eb);
  const out = [];
  for(let s = 0; s < ea.length; s++){
    const m = pairing[s];
    if(!m){ out.push(copy(ea[s])); continue; }
    const partner = m.reversed ? eb[m.j].slice().reverse() : eb[m.j];
    const n = Math.max(ea[s].length, partner.length);
    if(n < 1){ out.push(copy(ea[s])); continue; }
    const pa = tweenResample(ea[s], n), pb = tweenResample(partner, n);
    out.push(pa.map((p, i) => {
      const q = Object.assign({}, p);
      q.x = p.x + (pb[i].x - p.x) * t;
      q.y = p.y + (pb[i].y - p.y) * t;
      if(typeof p.size === 'number' && typeof pb[i].size === 'number')
        q.size = p.size + (pb[i].size - p.size) * t;
      q.erase = true;
      return q;
    }));
  }
  return out;
}

/* One page: the drawing at t. */
function buildInbetween(a, b, t){
  const why = tweenMismatch(a, b);
  if(why){ chip('An in-between needs ' + why); return null; }
  /* THE SAME RUNS tweenMismatch JUST COUNTED. This read tweenRuns while the
     guard above counted visible ink, so on an erased page the guard passed on
     2 and the loop walked 4 -- pairing the new diagonal's partner against the
     rubbed-out one, and indexing past the end of the other page when the
     erased page came first. Two readings of "the strokes of this page" in
     eleven lines is one too many. */
  const ra = tweenVisible(a).ink, rb = tweenVisible(b).ink;
  const out = newFrame();
  for(let s = 0; s < ra.length; s++){
    /* PAIRED BY INDEX HERE, which is only correct because every caller aligns
       first -- and the guard that used to make that true by force is gone.
       tweenMismatch required equal stroke counts until v296, when pairing by
       SHAPE made the requirement wrong: the owner draws the next pose by hand
       and it has a different number of strokes. buildTween got the matcher;
       this did not, and addInbetween called it on the raw pages. Adding one
       stroke to a page then shifted every pairing after it -- a line paired
       with a hexagon, a hexagon with a circle -- and where `a` had more runs
       than `b`, rb[s] was undefined and this line THREW. Both reproduced.
       addInbetween aligns now. This skip is the belt: a caller that forgets
       loses a stroke from the pose rather than crashing the editor. */
    if(!rb[s]) continue;
    const n = Math.max(ra[s].length, rb[s].length);
    /* A DOT HAS NO SHAPE, ONLY A PLACE -- and this used to `continue` on it,
       which dropped the stroke from the generated page without a word. A tap is
       ordinary drawing: it paints a filled disc of the pen's width (measured,
       482 ink pixels at size 12), the matcher goes out of its way to pair one
       against the run it becomes, and tweenResample carries a whole branch for
       it. Every part of the machinery supports a dot except the one that emits
       it. Two pages carrying [20, 1] produced an in-between carrying [20].

       WHY THE GUARD WAS THERE, AND WHAT REPLACES IT rather than removing it: a
       similarity fit needs two point pairs to have a rotation or a scale at
       all, so ibFit on a single pair is not something to hand a dot to. But a
       dot has no rotation and no scale to find -- interpolating its POSITION is
       not an approximation of what the pipeline below would do, it is the whole
       of what the pipeline below degenerates to. So the short case gets the
       short answer instead of getting dropped.

       n is exactly 1 here: it is the max of two run lengths, and tweenVisible
       does not emit an empty run (v299, and verify_inbetween pins it), so both
       runs hold their one point. */
    if(n < 2){
      const p = ra[s][0], q = rb[s][0];
      const dot = Object.assign({}, p);
      dot.x = p.x + (q.x - p.x) * t;
      dot.y = p.y + (q.y - p.y) * t;
      if(typeof p.size === 'number' && typeof q.size === 'number')
        dot.size = p.size + (q.size - p.size) * t;
      dot.start = true;
      out.strokes.push(dot);
      out.strokeGroups.push(1);
      continue;
    }
    const pa = tweenResample(ra[s], n);
    const pb = ibPhase(pa, tweenResample(rb[s], n));
    const T = ibFit(pa, pb);
    const local = ibUnapply(pb, T);
    // Shape change, in the pose's own frame, where it is small.
    const src = pa.map((p, i) => {
      const q = Object.assign({}, p);
      q.x = p.x + (local[i].x - p.x) * t;
      q.y = p.y + (local[i].y - p.y) * t;
      if(typeof p.size === 'number' && typeof pb[i].size === 'number')
        q.size = p.size + (pb[i].size - p.size) * t;
      return q;
    });
    const moved = ibApply(src, T, t);
    for(let i = 0; i < moved.length; i++){
      const q = moved[i];
      // Colour HOLDS rather than blending. A pose is one drawing; a half-way
      // colour is a third colour the artist never picked, and geometry is what
      // this feature is for.
      q.color = pa[i].color;
      if(i === 0) q.start = true; else delete q.start;
      out.strokes.push(q);
    }
    out.strokeGroups.push(moved.length);
  }
  if(!out.strokes.length){ chip('An in-between needs two pages with drawing on them'); return null; }
  return out;
}

/* Inserts one intermediate pose between this page and the next. */
function addInbetween(){
  if(playing) return;
  if(dbHeld('pages')) return;
  if(moveMode){ chip('Finish or cancel the move first'); return; }
  const a = frames[idx], b = frames[idx + 1];
  if(!b){ chip('A tween goes between two pages: add the next pose first'); return; }
  /* ALIGNED FIRST, the same way buildTween does it, because buildInbetween
     pairs index for index and the pages it is handed need not agree. Without
     this, adding a stroke to one page mis-paired everything after it or threw.
     A stroke the matcher cannot place is drawn ONCE at full strength -- the
     same answer the smear gives an unpaired stroke, and the only honest one:
     a pose has no half-way position for a stroke that exists on one page. */
  /* CAPTURED BEFORE THE ALIGNMENT, which is the last moment this page's own
     erasers are in hand: tweenAlign returns ink-only copies, so by the time
     buildInbetween sees a frame there is nothing left to carry. buildTween
     takes its erasers at the same point and for the same reason. */
  const _erA = tweenVisible(a).erase, _erB = tweenVisible(b).erase;
  const _al = tweenAlign(a, b);
  if(!_al){ chip('An in-between needs two poses with something in common'); return; }
  const t = buildInbetween(_al.a, _al.b, 0.5);
  if(!t) return;
  for(const run of (_al.unpaired || [])){
    run.forEach((q, i) => {
      const c = Object.assign({}, q);
      if(i === 0) c.start = true; else delete c.start;
      t.strokes.push(c);
    });
    t.strokeGroups.push(run.length);
  }
  /* LAST, because destination-out only removes what is already painted. The
     interpolated ink and the drawn-once strokes have to be down before the
     hole is taken out of them. */
  for(const run of tweenErasers(_erA, _erB, 0.5)){
    run.forEach((q, i) => {
      const c = Object.assign({}, q);
      if(i === 0) c.start = true; else delete c.start;
      t.strokes.push(c);
    });
    t.strokeGroups.push(run.length);
  }
  /* BUDGETED HERE, after the unpaired and eraser runs are on the page, and
     not where buildInbetween returned. Checked early it counted only the
     interpolated ink (review of v302): 40 points passed at 199,990, the two
     loops above then appended 50 more, and the server refused at POST -- the
     late refusal the check exists to prevent. The same document budget the
     smear is checked against; cheaper per page, and it still adds up. */
  if(!budgetAllows(t, 'An in-between')) return;
  const _was = genCarveState();
  const _c = carveForInsert(idx);
  if(!_c){ chip('These pages are already as close together as they go'); return; }
  invalidateClearUndo(); redoStack.length = 0;
  // The slots carveForInsert freed, not a hard 1: see the split note there.
  t.hold = _c.hold;
  frames.splice(_c.at, 0, t); idx++;
  noteGenPage(_c.at, _was, t, 'Tween');   // the button's own name, in "Tween undone" too
  buildStrip(); render(); scheduleSave(); syncFlipDuration(); scrollStripToActive(true);
  chip('Tween added');
}

/* ---------- liquify ----------------------------------------------------
   IT IS CALLED LIQUIFY BECAUSE IT IS NOT A SMUDGE, and the name was the second
   thing to get right. Built as "Smudge" first, which is what was asked for and
   what the mental slot is called — then renamed, because the word promises
   something this cannot do and no amount of good behaviour makes up for a
   control that lies about itself.

   The family this actually belongs to is Photoshop's Liquify > Forward Warp,
   Procreate's Liquify > Push, and Inkscape's Tweak tool in "push parts of
   paths" mode, which displaces path nodes by a distance-weighted delta exactly
   as this does. A real smudge — Photoshop's, Procreate's, Krita's Color Smudge
   engine — is COLOUR TRANSPORT: sample under the brush, carry it along the
   drag, blend it down. Blending two colours and softening a hard edge are what
   people reach for smudge to do, and this cannot do either. Not a weaker
   version: a different operation.

   AND COLOUR TRANSPORT IS NOT AVAILABLE HERE, which is the other half of the
   reason. Skribl has no bitmap to sample. A page is a list of points --
   {x, y, color, size, t, erase} -- rendered to a canvas that is thrown away and
   redrawn every frame, and that same list is what the player replays, what
   export walks and what the draft stores. Rasterising a page to blend it would
   invent a second kind of content that undo, export, the draft schema and the
   player would all have to learn, and it would kill replay outright: a
   flattened image has no stroke order left to animate.

   So this moves the GEOMETRY. Points inside the brush are dragged along with
   the pointer, weighted by how close to the centre they are, and the strokes
   bend. For a line document that is the better instrument anyway -- it moves
   the ink you drew rather than averaging it into mud, and it is lossless where
   a raster smudge is not.

   What it costs, stated plainly: no colour bleed. Two crossing strokes stay two
   crossing strokes; they bend towards each other but they do not mix. Nothing
   in this format can make them mix.

   WHAT IT KEEPS, which is the whole argument: replay (points keep their order
   and their `t`, so the animation still draws in sequence, just along a bent
   path), export, the player, the draft, and an undo that is exact. */

/* Reach, in canvas units: how far Liquify, Smudge and Blur reach from the
   pointer. The multiplier makes the brush reach wider than it paints, because
   a warp that only caught the line directly under the cursor would feel like
   nothing at all.

   EACH TOOL ITS OWN. All three were tied to the brush slider, so the only way
   to resize Blur was to resize the pen -- the owner: "is there a blur radius
   adjuster?" Each now keeps a size of its own, set in the size row under the
   tools in the More tools tray (syncReachRow). A tool never set reaches what
   it always did, LIQUIFY_REACH times the brush size, so nothing changes until
   its own slider moves. Not kept across a reload, as the brush size is not.
   LIQUIFY_REACH and the row's range live with the early state, at the top. */
function reachFor(tool){ return reachOwn[tool] || Math.max(8, size * LIQUIFY_REACH); }

/* THE INK HAS TO SLIP, and this is the number that makes it.

   At full strength a point in the centre of the brush moves the entire delta —
   which lands it back in the centre for the next move event, at weight 1
   again. It rides the cursor forever, and every line the brush crosses gets
   dragged to the same single point: a hard spike, not a smear. Measured on
   three parallel lines, all three converged to one vertex.

   Below 1 the centre point moves only part of the delta, so it falls behind
   the brush; being behind, it sits further from the centre; being further, its
   weight drops; and it sheds off the back on its own. The spike becomes a
   taper. That is what dragging a finger through wet ink actually does — the
   ink lags, slides to the rim of the contact patch, and lets go. */
const LIQUIFY_STRENGTH = 0.5;

/* Firm in the middle, nothing at the rim. Linear falloff was tried first and
   reads as a SHOVE -- the whole disc lurches and the edge of the brush leaves a
   visible crease across the stroke. Squaring the parabola pulls the centre
   along and lets the rim off almost untouched, which is what dragging something
   viscous actually looks like. */
function liquifyWeight(d2, r2){
  if(d2 >= r2) return 0;
  const t = 1 - d2 / r2;
  return t * t;
}

/* One gesture's worth of originals, keyed by point index so a point caught on
   several successive moves is recorded ONCE -- at the position it had before
   the gesture started, which is the only position undo cares about. Recording
   per move would snapshot a half-dragged point and undo would land there. */
function liquifyBegin(pt){
  liquifyLast = { x: pt.x, y: pt.y };
  liquifyTouched = false;
  // A liquify stroke belongs to the page it STARTED on, and is pinned here for
  // the same reason `strokeFrame` exists: the page can change mid-gesture -- a
  // thumbnail tap, the page bar, a held arrow riffling -- and everything after
  // this point works on ONE strokes array. Re-reading frame() per move would
  // apply the back half of the drag to a different page.
  liquifyIdx = idx;
  const f = frames[liquifyIdx];
  liquifyBefore = f ? { strokes: f.strokes.map(q => Object.assign({}, q)),
                        groups: f.strokeGroups.slice() } : null;
}

function liquifyFrame(){ return frames[liquifyIdx]; }

/* ---- resolution ----------------------------------------------------------
   THE DEFECT THIS FIXES, in one sentence: this tool moves VERTICES, so a
   stroke with only two vertices inside the brush can only bend into a corner.

   Measured side by side: the same pull across a line sampled at 101 points
   gives a smooth dip, and across the same line sampled at 7 points gives a
   hard angular V. Seven points is not a pathological case -- it is what
   drawing FAST produces, and drawing fast is normal drawing. So the tool was
   quietly good on careful strokes and bad on quick ones, which is exactly
   backwards from what a expressive tool should be.

   The fix is to add resolution where the brush is about to bend something:
   split any segment passing near the brush until its pieces are short relative
   to the brush radius. Inserted points sit exactly ON the segment they split --
   measured deviation from the original polyline is 0.000000 canvas units, and
   verify_liquify asserts it rather than taking my word for it.

   WHAT IT IS NOT is bit-identical on screen, and the first version of this
   comment claimed it was. paintSeg draws every segment as its own stroke()
   call, so splitting one into pieces makes the renderer lay down two
   anti-aliased rims where there had been one, and abutting coverage does not
   composite to exactly the same alpha. Measured: +0.9% lit pixels, +0.37% ink
   mass, deltas scattered along the EDGES of lines rather than at corners. A
   line gets a hair heavier and nothing moves. That is a real difference and
   worth naming, but it is a rasteriser artifact rather than a change to the
   drawing, which is why the assertion is on the geometry and only a bounded
   tolerance on the pixels.

   THE POINT BUDGET IS NOT OPTIONAL. The server refuses a frame over
   MAX_POINTS_PER_FRAME (20,000), so a tool that inserts points can make a
   drawing unpostable -- and it would do it silently, at the moment the user
   tries to share. Subdivision stops well under that ceiling and simply
   declines to add more; the result on an already-dense page is the old
   behaviour, which was never wrong, only coarse. */
const LIQUIFY_SEG = 0.30;         // target piece length, as a fraction of the radius
const LIQUIFY_SPLIT_MAX = 12;     // per segment, so one huge line cannot explode
const LIQUIFY_POINT_CAP = 16000;  // headroom under the server's 20,000

/* Squared distance from a point to a SEGMENT, not to its endpoints. A long
   line whose ends are both far from the brush can still pass straight through
   it, and testing endpoints alone would skip exactly the segment most in need
   of splitting. */
function _segDist2(px, py, ax, ay, bx, by){
  const vx = bx - ax, vy = by - ay;
  const len2 = vx * vx + vy * vy;
  let t = len2 ? ((px - ax) * vx + (py - ay) * vy) / len2 : 0;
  t = t < 0 ? 0 : (t > 1 ? 1 : t);
  const dx = px - (ax + vx * t), dy = py - (ay + vy * t);
  return dx * dx + dy * dy;
}

function liquifySubdivide(f, px, py, r){
  if(f.strokes.length >= LIQUIFY_POINT_CAP) return false;
  const target = Math.max(2, r * LIQUIFY_SEG), target2 = target * target;
  // A little wider than the brush: a segment just outside it this frame is
  // about to be inside it on the next one, and splitting it late shows up as a
  // kink that appears halfway through the drag.
  const reach = r * 1.4, reach2 = reach * reach;
  const out = [], groups = [];
  let at = 0, changed = false;
  for(let g = 0; g < f.strokeGroups.length; g++){
    const n = f.strokeGroups[g];
    let count = 0;
    for(let k = 0; k < n; k++){
      const a = f.strokes[at + k];
      out.push(a); count++;
      if(k === n - 1) break;
      const b = f.strokes[at + k + 1];
      if(_segDist2(px, py, a.x, a.y, b.x, b.y) > reach2) continue;
      const dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy;
      if(d2 <= target2) continue;
      if(out.length >= LIQUIFY_POINT_CAP) continue;
      const pieces = Math.min(LIQUIFY_SPLIT_MAX,
                              Math.ceil(Math.sqrt(d2) / target));
      for(let sIdx = 1; sIdx < pieces; sIdx++){
        const t = sIdx / pieces;
        const mid = Object.assign({}, a);
        mid.x = a.x + dx * t;
        mid.y = a.y + dy * t;
        if(typeof a.size === 'number' && typeof b.size === 'number')
          mid.size = a.size + (b.size - a.size) * t;
        // Interpolated so REPLAY still draws the stroke at the pace it was
        // drawn. Copying `a.t` would stack every inserted point at one instant
        // and the line would jump rather than travel.
        if(typeof a.t === 'number' && typeof b.t === 'number')
          mid.t = a.t + (b.t - a.t) * t;
        // Only the FIRST point of a stroke carries `start`. Object.assign
        // copied it off `a`, so splitting the opening segment of a stroke would
        // have minted a second start point inside it and broken the run.
        delete mid.start;
        out.push(mid); count++; changed = true;
      }
    }
    groups.push(count);
    at += n;
  }
  if(changed){ f.strokes = out; f.strokeGroups = groups; }
  return changed;
}

/* The warp. Called per pointermove with the CURRENT point; the displacement is
   the delta since the last move, so speed comes out of the gesture for free --
   a fast drag moves the ink further than a slow one over the same distance,
   exactly as a finger through paint would.

   Only the current page is touched. Smudging every page at once is what Move
   mode's "all pages" scope is for, and conflating the two would make an
   irreversible-looking mess out of a tool people reach for casually. */
function liquifyMove(pt){
  const f = liquifyFrame(); if(!f || !liquifyLast) return false;
  const dx = pt.x - liquifyLast.x, dy = pt.y - liquifyLast.y;
  liquifyLast = { x: pt.x, y: pt.y };
  if(!dx && !dy) return false;
  const r = reachFor('liquify'), r2 = r * r;
  // Resolution BEFORE displacement, every move: a segment only needs splitting
  // once, and after that this is a cheap no-op on it. Splitting after the warp
  // would bend the coarse line first and interpolate the kink.
  if(liquifySubdivide(f, pt.x, pt.y, r)) liquifyTouched = true;
  // Bounding-box reject before the distance test. A page can hold thousands of
  // points and this runs at the display rate; a hypot per point per frame is
  // the difference between a tool that tracks the finger and one that does not.
  const x0 = pt.x - r, x1 = pt.x + r, y0 = pt.y - r, y1 = pt.y + r;
  const pts = f.strokes;
  let touched = false;
  for(let i = 0; i < pts.length; i++){
    const p = pts[i];
    if(p.x < x0 || p.x > x1 || p.y < y0 || p.y > y1) continue;
    const ex = p.x - pt.x, ey = p.y - pt.y, d2 = ex * ex + ey * ey;
    const w = liquifyWeight(d2, r2);
    if(w <= 0) continue;
    p.x += dx * w * LIQUIFY_STRENGTH; p.y += dy * w * LIQUIFY_STRENGTH;
    touched = true;
  }
  if(touched) liquifyTouched = true;
  return touched;
}

/* Nothing caught -> NO undo entry. A tap with the liquify tool selected, or a
   drag across empty canvas, must not push a no-op onto the history: the next
   Undo would appear to do nothing and the stroke the user actually wanted back
   would be one press further away than they expect. */
/* ---- smudge and blur: the same sweep, two different verbs ------------------
 *
 * Both act on ink already on the page, both use a round brush with a falloff,
 * and both reuse Liquify's undo shape: a whole-frame before/after snapshot,
 * because these tools can change the LENGTH of the strokes array (smudge
 * subdivides) and an index-keyed diff cannot describe an insertion.
 *
 * SMUDGE IS NOT LIQUIFY WITH A NEW NAME, and it would have been easy to ship it
 * as one. Liquify displaces with a smooth shoulder at half strength: it warps a
 * whole region, like pushing a sheet of rubber. Smudge is a fingertip — a
 * sharper falloff and nearly full strength, so the ink right under the touch
 * comes with you and the ink a few pixels away barely moves. Same traversal,
 * genuinely different gesture.
 *
 * BLUR FADES AND WIDENS rather than convolving, because there is no raster
 * layer to convolve. lib/brushfield.js carries the reasoning and the honest
 * statement of what that cannot do. */
const SMUDGE_STRENGTH = 0.92;   // vs Liquify's 0.5 -- the ink comes with you
const SMUDGE_SHARP = 2.2;       // vs Liquify's 1 -- a fingertip, not a field
/* SMEARING, which is what makes this a smudge rather than a warp, and its
   absence is what the first version got wrong. Displacement alone IS Liquify;
   changing two constants gives you a sharper Liquify and the report said so in
   four words: "looks like liquefy".
   Real smudged paint THINS as it travels -- there is only so much pigment and
   dragging it spreads that pigment over more area. So the ink a smudge carries
   also fades toward the ground and widens, in proportion to how far it has been
   dragged. The result is a softening tail instead of a hard spike, which is the
   difference a user actually sees. Accrued per pixel travelled for the reason
   BLUR_RATE gives: per-event accrual makes the effect a property of the
   hardware. */
const SMUDGE_SMEAR = 0.010;     // per pixel travelled
/* NO MOMENTUM HERE, AND THAT IS A DECISION RATHER THAN AN OMISSION.

   In a vector deformation smudge, directional momentum is not equivalent to
   raster pigment momentum. Point coasting increases displacement contrast and
   produces spikes, so smear length is controlled through the spread/fade
   response below rather than through post-contact inertia.

   The reference form, v_new = lambda*v_old + (1-lambda)*delta displaced as
   p += v_new*S*W(d), is provably a no-op here: v is a convex combination of
   unit vectors, so |v| <= 1 and the result is at most the delta*S*W already
   applied. In a raster smudge the velocity carries a sampled colour RESERVOIR
   and the reservoir's inertia extends the smear; here the geometry IS the
   material, so there is no second thing to carry. Letting points coast after
   the brush passes does lengthen the smear and makes it POINTIER, because the
   points influenced most coast furthest and pull away from their neighbours.
   Built, measured and discarded; DECISIONS.md v257 has the numbers. */

/* HOW FAR THE SMEAR GOES, raised from 0.32 / 0.45 in v257 after rendering three
   gesture classes side by side at four settings: a single perpendicular pull,
   repeated back-and-forth rubbing across a line, and a tight curved scrub.

   0.55 / 0.9 was better than the old values in all three and 0.68 / 1.15 was
   worse in all three -- at that strength the dragged ink goes muddy against the
   dark ground and the rubbed patch reads as a blob rather than as pigment.

   JUDGED FROM RENDERS, deliberately. Two scalar metrics in this area have now
   rewarded the wrong artefact: the y-spread of the dragged points went UP for
   the coasting-momentum build that visibly turned smears into spikes, and the
   suite's own smear check is `smeared > 0`, which passes at every setting there
   is. The magnitude is asserted below so that this pair of numbers cannot
   quietly drift back.

   This is a response curve, not a mechanism: the deformation field is untouched
   and still rate-independent. */
const SMUDGE_FADE_MAX = 0.55;   // gentler than blur: it is a side effect, not the point
const SMUDGE_SPREAD_MAX = 0.9;
/* BLUR ACCUMULATES AGAINST THE PRE-DRAG SNAPSHOT, NOT AGAINST ITSELF, and that
   is a correctness point rather than a nicety.

   The obvious way -- fade each point a little on every pointermove -- makes the
   strength depend on HOW MANY EVENTS FIRED, which depends on the hardware. A
   240Hz phone would blur several times harder than a 60Hz laptop for the same
   gesture, and v230's coalesced sampling made that worse by design. Measured
   before this was fixed: one short swipe took #ffffff to rgb(87,89,92), most of
   the way to the background, in a single pass.

   So each touched point carries an accumulated weight that saturates at 1, the
   colour and size are recomputed from the point's ORIGINAL values every time,
   and -- the part that actually does the work -- the weight accrues PER PIXEL
   THE BRUSH TRAVELS rather than per event. Saturation alone is not enough: it
   bounds the maximum but a 4-event sweep still lands somewhere different from a
   40-event one until they cover the same distance. Distance is the physical
   quantity a brush actually deposits against, and it is the same number however
   often the OS sampled the finger.

   Going over the ink a second time still deepens it, because a new drag starts
   from a new snapshot. */
const BLUR_RATE = 0.012;        // per PIXEL TRAVELLED, not per event -- see below
/* BLUR_FADE_MAX and BLUR_SPREAD_MAX lived here and are gone with v256. They
   were how far one drag could push a point toward the ground and how much
   wider it could make it -- the two numbers of a tool that dimmed and fattened
   a line rather than softening it. The halo replaces both: BLUR_CORE_KEEP is
   how much contrast the core gives up, and BLUR_PASSES is the falloff. */

let _fieldIdx = -1, _fieldBefore = null, _fieldLast = null,
    _fieldTouched = false, _fieldLabel = '';
let _blurAcc = null;            // point index -> accumulated weight, this drag
let _blurSeen = null;           // run index -> blurSeen of that run in the snapshot, this drag
let _blurFam = null;            // run index -> the line it is the soft edge of (itself for a line), in the snapshot
let _blurAt = null;             // run index -> its first point in the snapshot
let _blurSoft = null;           // line index -> blurSoftOf that line in the snapshot, this drag
let _smear = null;              // point OBJECT -> smear state, this drag
let _fieldOverUnder = false;    // the brush crossed the page underneath's ink, this drag

function fieldBegin(pt, label){
  // Pinned to the page the gesture STARTED on, for the reason liquifyBegin
  // spells out: the page can change mid-drag and the back half of the gesture
  // would land somewhere else.
  _fieldIdx = idx; _fieldLabel = label; _fieldTouched = false; _fieldOverUnder = false;
  _fieldLast = { x: pt.x, y: pt.y };
  _blurAcc = new Map(); _blurSeen = new Map(); _blurFam = null; _blurAt = null; _blurSoft = new Map();
  _smear = new WeakMap();
  const f = frames[_fieldIdx];
  _fieldBefore = f ? { strokes: f.strokes.map(q => Object.assign({}, q)),
                       groups: f.strokeGroups.slice() } : null;
}

const _fieldPhotoNoted = Object.create(null);
function fieldPhotoNote(label){
  const k = label || 'This';
  if(_fieldPhotoNoted[k]) return;
  _fieldPhotoNoted[k] = true;
  chip(k + ' works on your strokes, not the photo');
}
/* "Nothing was under your brush" -- said once per tool per session, on the same
   budget as the photo note beside it. Once is the right number: it is a hint
   about aim, and a person who has read it does not need it on every stray drag. */
const _fieldMissNoted = Object.create(null);   // const, like _fieldPhotoNoted beside it
function fieldMissNote(label){
  const k = label || 'This';
  if(_fieldMissNoted[k]) return;
  _fieldMissNoted[k] = true;
  chip(frame() && frame().strokes.length
       ? k + ' needs to be dragged over your lines'
       : k + ' works on lines you have drawn \u2014 draw something first');
}
/* THE LINE UNDER THE BRUSH CAN BELONG TO ANOTHER PAGE. Over a page kept under
   the pages after it, the line you can see is page 1's, faint, and these tools
   only ever touch the page you are on -- so the owner swept Blur along their
   background line from a later page, nothing happened, and the chip said "Blur
   needs to be dragged over your lines" with the brush exactly on one. Asked
   only of a move that caught nothing on this page; read once per drag. */
function fieldUnderProbe(pt){
  if(_fieldOverUnder) return;
  const u = _validUnder(), f = u && frames[u.page];
  if(!f || _fieldIdx < u.from || _fieldIdx > u.to) return;
  const r = reachFor(flipTool), r2 = r * r;
  for(const q of f.strokes){
    if(q.erase) continue;
    const dx = q.x - pt.x, dy = q.y - pt.y;
    if(dx * dx + dy * dy < r2){ _fieldOverUnder = true; return; }
  }
}
function fieldEnd(){
  const at = _fieldIdx, before = _fieldBefore, f = frames[at];
  const touched = _fieldTouched, label = _fieldLabel, overUnder = _fieldOverUnder;
  _fieldOverUnder = false;
  _fieldBefore = null; _fieldLast = null; _fieldIdx = -1; _fieldTouched = false;
  _blurAcc = null; _blurSeen = null; _blurFam = null; _blurAt = null; _blurSoft = null; _smear = null;
  // Nothing caught -> NO undo entry, the same rule liquifyEnd states: a tap on
  // empty canvas must not push a no-op the user then has to press through.
  if(!touched || !before || !f){
    // ...but SILENCE IS NOT THE SAME AS NOTHING TO SAY. v240 added a note for
    // one case, a photo showing, because the report was the tool looking
    // broken. The case underneath it is commoner and was left mute: a drag that
    // simply missed the ink. You aim slightly off your line, nothing happens,
    // nothing is said, and the tool reads as broken for exactly the same reason.
    // Both are now explained, the photo case first because it is the more
    // surprising of the two.
    //
    // On a PHOTO, "nothing happened" is the tool's honest limit rather
    // than an empty canvas. These tools move
    // and recolour STROKE POINTS; a photograph is not strokes, and softening it
    // would need a raster layer the frame format does not have (the long
    // version is in lib/brushfield.js). Said once per tool per session --
    // enough to explain, not enough to nag.
    // Said every time, unlike the two notes below it: it is not a hint about
    // aim but the answer to "why did nothing happen to the line I am on".
    const u = overUnder && _validUnder();
    if(!touched){
      if(u) chip('That line is on page ' + (u.page + 1) + ', under this one — '
                 + (label || 'change').toLowerCase() + ' it there');
      else if(photoShowing()) fieldPhotoNote(label);
      else fieldMissNote(label);
    }
    return false;
  }
  noteAction({ type: 'liquify', label: label, idx: at, before: before,
               after: { strokes: f.strokes.map(q => Object.assign({}, q)),
                        groups: f.strokeGroups.slice() } });
  return at;
}

function smudgeMove(pt){
  const f = frames[_fieldIdx]; if(!f || !_fieldLast) return false;
  const dx = pt.x - _fieldLast.x, dy = pt.y - _fieldLast.y;
  _fieldLast = { x: pt.x, y: pt.y };
  if(!dx && !dy) return false;
  const travel = Math.sqrt(dx * dx + dy * dy);
  const r = reachFor('smudge');
  // Resolution BEFORE displacement, exactly as liquifyMove does it: a segment
  // with two vertices in the brush can only bend into a corner, and splitting
  // after the warp interpolates the kink instead of preventing it.
  //
  // NOTE the ordering hazard this creates for the smear below: subdividing
  // INSERTS points, so an index taken before the split refers to a different
  // point after it. The accumulator is therefore keyed off the CURRENT index
  // each pass and the original is read from the live point, not the snapshot --
  // the snapshot's indices stop matching the moment a segment is split.
  if(liquifySubdivide(f, pt.x, pt.y, r)) _fieldTouched = true;
  const hit = SkriblBrushField.each(f.strokes, pt.x, pt.y, r, SMUDGE_SHARP,
    (p, w) => {
      p.x += dx * w * SMUDGE_STRENGTH; p.y += dy * w * SMUDGE_STRENGTH;
      // The smear. Ink that has been dragged thins: it fades toward the ground
      // and spreads. Without this the tool is Liquify with different numbers.
      //
      // The accumulator lives in a WeakMap keyed by the POINT, not in a
      // property on it. Points are serialised wholesale into the payload and
      // copied by Object.assign for the undo snapshot, so a scratch field named
      // `_sm` would ride into every saved draft, every shared Skribl and the
      // server's validator. Keying off the object also survives
      // liquifySubdivide inserting points mid-drag, which an index cannot.
      let st = _smear.get(p);
      if(!st){ st = { acc: 0, color: p.color, size: p.size }; _smear.set(p, st); }
      st.acc = Math.min(1, st.acc + w * SMUDGE_SMEAR * travel);
      p.color = SkriblBrushField.mix(st.color, bgColor, st.acc * SMUDGE_FADE_MAX);
      p.size = st.size * (1 + st.acc * SMUDGE_SPREAD_MAX);
    });
  if(hit) _fieldTouched = true;
  else fieldUnderProbe(pt);
  return hit;
}

/* ---------- blur that actually softens an edge -------------------------

   WHAT SHIPPED UNTIL NOW WAS A FADE. The old blur mixed each touched point
   toward bgColor and widened it. Measured on a vertical slice through a line:
   the feathered transition band was 5 rows before the drag and 5 rows after,
   while the peak halved and the solid core doubled. Softening an edge is the
   one thing the word promises and it did none of it -- it made the line dimmer
   and fatter, with the same knife-sharp edge, because a stroke point is drawn
   as a solid round dab and nothing about recolouring it can feather anything.

   THE VECTOR-NATIVE BLUR IS EXPANDED TRANSLUCENT COPIES. Draw the same path
   several times, widest and faintest first, so the crisp core lands on top of
   its own halo; the overlap of the passes IS the falloff. It is not a
   convolution and it cannot soften a photograph underneath -- that limit is
   unchanged and lib/brushfield.js still states it -- but on line art it reads
   as defocus, which is what the tool is for.

   THE MACHINERY ALREADY EXISTED, in the in-between: TWEEN_BLUR is this exact
   stack and has been drawing halos since v238. The blur brush was the one
   thing on the surface not using it.

   THE ALPHA IS AN 8-DIGIT HEX, and that is what makes this affordable. A halo
   written as rgba() is a translucent stroke, and paintStatic gives every
   translucent stroke its own offscreen layer -- clear, redraw, composite --
   against a LAYER_BUDGET of 24. Four passes per blurred stroke would blow that
   after six strokes and flip the whole frame to direct painting, changing how
   every other stroke on it looks. alphaOf, which is the layering test, only
   recognises rgba(), so a '#rrggbbaa' pass is budgeted as opaque while the
   canvas still renders it translucent. Measured: ten strokes drawn, five hex
   and five rgba, and the layerable count was 4.

   IT REBUILDS FROM THE PRE-DRAG SNAPSHOT ON EVERY MOVE rather than editing in
   place. That keeps the accumulate-against-the-original property BLUR_RATE
   argues for, makes the operation idempotent (going over the same ink twice in
   one drag cannot compound), and means the live preview is built by the same
   code as the committed result -- so there is nothing to jump at pointer-up.
   The hit test therefore runs against the SNAPSHOT, whose indices are stable,
   not against the frame being rebuilt underneath it. */

/* Widest and faintest first; the last entry is the core and is always kept.
   `d` is a fraction of the soft edge ADDED to the brush, never a multiple of
   it -- v238 learned that the hard way: multiplying made a 60px ball into a
   200px cloud, which inflates rather than softens. */
const BLUR_PASSES = [ { d: 1.00, a: 0.13 }, { d: 0.62, a: 0.22 },
                      { d: 0.30, a: 0.38 }, { d: 0.00, a: 1.00 } ];
/* How wide the soft edge is in canvas pixels. Same shape as tweenSoftEdge: it
   scales gently with the brush and is bounded at both ends, so a hairline does
   not get a disproportionate halo and a fat brush gets a soft EDGE rather than
   a cloud. */
/* MEASURED, not guessed. Feathered rows across a mid-line slice of a 7px line,
   before -> after one blur pass, at five multipliers:

       0.55  1 -> 4     1.8  1 -> 7      3.2  1 -> 13
       1.2   1 -> 5     2.4  1 -> 10

   2.4 takes the softened band from 1 row to 10 and puts the widest pass at
   23.8px against a 7px core -- soft, and still recognisably a line. 3.2 is a
   cloud at that size.

   THE CAP IS WHAT KEEPS v238's LESSON. Above roughly an 11px brush the
   multiplier stops mattering and the soft edge is a flat 26px, so a 24px stroke
   goes to 50 and a 60px ball to 86 -- a soft EDGE either way, never the 200px
   cloud that multiplying without a bound produced. Both were measured: at 24px
   and at 60px the feather is 16 and 14 rows and the multiplier makes no
   difference, because both are already on the cap. */
function blurSoftEdge(size){ return Math.max(6, Math.min(26, size * 2.4)); }
/* How much contrast the core gives up where the brush passed. A blurred line
   loses punch; it does not vanish. */
const BLUR_CORE_KEEP = 0.42;
/* Below this the point was barely brushed and gets no halo -- otherwise every
   drag mints a halo pass over the entire stroke it grazed. */
const BLUR_EPS = 0.02;
/* The server refuses a frame over MAX_POINTS_PER_FRAME (20,000) and
   MAX_GROUPS_PER_FRAME (5,000), and this multiplies the blurred RUNS by the
   pass count. Passes are shed rather than the blur refused: the last entry is
   the core, so shedding always drops the widest, faintest halo first and the
   worst case degrades to exactly the fade this replaced. */
const BLUR_POINT_CAP = 15000, BLUR_GROUP_CAP = 4000;
/* Samples per dab width along a halo run. Five is enough that the overlap is
   uniform rather than periodic -- which is what stops the beading -- without
   spending points nobody can see. It is also the n that the alpha compensation
   below divides by, so the two numbers are the same number on purpose. */
const BLUR_OVERLAP = 5;
/* NO DAB FAINTER THAN THE SCREEN CAN COLOUR. A canvas keeps 8 bits a channel,
   and a dab of the owner's violet at 1/255 adds 0.49 of a step to red, 0.36 to
   green and 0.92 to blue: red and green round away and blue does not. Hundreds
   of those over one spot paint a BLUE line, and that is what blurring a violet
   line a second time drew -- here pure blue, on the owner's PC a dim indigo,
   because how an engine rounds is its own business. A soft pass is drawn with
   as few dabs as keep its strongest at this or above, and a pass that cannot
   reach it is not drawn at all. 6/255 moves every channel of a mid colour by at
   least one step per dab. */
const BLUR_DAB_MIN = 6 / 255;
/* GOING OVER A BLURRED LINE AGAIN DEEPENS ITS SOFT EDGE. It used to blur the
   soft edge as though it were three more lines: each pass got three passes of
   its own, so one line was 4 runs after a blur, 16 after two, 64 after three
   -- the owner's saved line was 32 runs and 10,224 points -- every one of them
   fainter than the last, until the faint ones drew in blue (BLUR_DAB_MIN).

   Softness is measured in BLUR_UNITs: how far one full blur takes the widest
   pass past the core, in soft edges (that pass's 1, less the 0.18 the core
   itself widens). Each drag adds up to a unit wherever it goes, so the line
   gets softer at the same rate each time; BLUR_DEEP_MAX units is as soft as it
   gets. Three, judged from renders of a 13px line blurred one to four times:
   softer at every step up to there, and at the cap the three passes are far
   enough apart that their edges begin to show as bands. */
const BLUR_UNIT = 1 - 0.18;
const BLUR_DEEP_MAX = 3;
function blurDeeper(m0, acc){ return Math.max(m0, Math.min(BLUR_UNIT * BLUR_DEEP_MAX, m0 + BLUR_UNIT * acc)); }
/* What the core keeps, and how much wider it is, at a softness. The first unit
   is the one blur has always done -- BLUR_CORE_KEEP and 0.18 of a soft edge --
   and each unit past it takes the core's strength down in proportion and
   widens it twice as fast, so the line itself softens with its edge rather
   than sitting crisp inside a growing glow. A deepen applies the DIFFERENCE
   between two softnesses, so the core is never faded for a unit twice. */
function blurCoreKeep(m){
  return m <= BLUR_UNIT ? 1 - (1 - BLUR_CORE_KEEP) * m / BLUR_UNIT : BLUR_CORE_KEEP * BLUR_UNIT / m;
}
function blurCoreWide(m){
  return m <= BLUR_UNIT ? 0.18 * m / BLUR_UNIT : 0.18 + 0.36 * (m - BLUR_UNIT) / BLUR_UNIT;
}
/* A softness READ BACK from the page. Every pass's width past the line as it
   was drawn grows with the softness, the widest pass's by a soft edge per
   unit, while the line widens by blurCoreWide -- so how far the widest pass
   reaches past the line AS IT IS NOW, in soft edges, is m / BLUR_UNIT less
   blurCoreWide(m). This turns that back into m. Measured against the line as it
   is now, the reading came out short by however much the line had widened,
   every drag deepened from too low a start, and BLUR_DEEP_MAX never arrived:
   the soft edge grew on every blur. */
function blurSoftFrom(past){
  let lo = 0, hi = BLUR_UNIT * BLUR_DEEP_MAX;
  if(!(past > 0)) return 0;
  if(past >= hi / BLUR_UNIT - blurCoreWide(hi)) return hi;
  for(let i = 0; i < 30; i++){
    const m = (lo + hi) / 2;
    if(m / BLUR_UNIT - blurCoreWide(m) < past) lo = m; else hi = m;
  }
  return (lo + hi) / 2;
}
function blurPasses(extraPts, extraRuns, basePts, baseRuns){
  for(let n = BLUR_PASSES.length; n > 1; n--){
    const halos = n - 1;
    if(basePts + extraPts * halos <= BLUR_POINT_CAP
       && baseRuns + extraRuns * halos <= BLUR_GROUP_CAP)
      return BLUR_PASSES.slice(BLUR_PASSES.length - n);
  }
  return BLUR_PASSES.slice(-1);
}

/* Densify a run so its dabs overlap uniformly, and pay the alpha back for the
   density. BOTH HALVES ARE REQUIRED and each one breaks without the other.

   A hex-alpha stroke is painted DIRECT -- that is the point of writing the
   alpha as hex, since the layered path is what costs LAYER_BUDGET -- and direct
   painting makes translucent ink COMPOUND where consecutive dabs overlap. A
   line of 38 points over 440px drawn at 24px wide overlaps its neighbour in a
   lens shape, and the first version of this drew a visible string of circles.
   Spacing the samples well inside the dab width makes that overlap uniform
   along the run rather than periodic, which is why the in-between's halo has
   never beaded: an exposure is dense everywhere.

   Density alone then makes it too BRIGHT -- measured, a peak of 254 and a
   ten-row core, brighter than the line it was meant to soften. n dabs of alpha
   x compositing over each other give 1 - (1-x)^n, so the per-dab alpha that
   accumulates to the intended weight is 1 - (1-T)^(1/n). Derived, not tuned,
   and n is the overlap the run ACTUALLY ended up with rather than the one it
   asked for.

   AND ONLY WHEN THE RUN WILL ACTUALLY COMPOUND. A run whose every point has
   one alpha is not walked dab by dab: paintStatic draws it as ONE path (one
   colour and size) or through its own layer (one alpha), and either way it
   paints at that alpha once, with nothing to compound. Blur the WHOLE of a
   stroke and every point saturates to the same colour and size -- so the
   payment for an overlap that never happens was still taken, and the line
   dropped to a quarter of its brightness. Measured on a 7px violet line:
   the middle at 61 of 255 when all of it was blurred, 201 when half of it
   was, which is the brightness the soft edge is meant to have.

   `paid` maps a point to the dab an earlier drag already paid for, and that
   dab goes back exactly as it was -- see blurSeen.

   AND NO CLOSER THAN KEEPS ITS STRONGEST DAB AT BLUR_DAB_MIN. A run spaced
   denser than that is thinned to it -- a pass always arrives that dense,
   being a copy of its line's points, and a line does once enough blurs have
   faded its core -- and a soft pass (`halo`) that cannot reach the floor even
   one dab deep is dropped: it returns no points. A line is never dropped. */
function blurDensify(seg, paid, halo){
  if(seg.length < 2) return seg;
  const len = blurLength(seg);
  if(!(len > 0)) return seg;
  const wide = seg.reduce((m, q) => Math.max(m, q.size || 0), 0);
  let top = 0;
  for(const q of seg){ const t = strokeAlphaOf(q.color); if(t < 1 && t > top) top = t; }
  if(halo && top < BLUR_DAB_MIN) return [];
  const most = top > 0 ? Math.max(1, Math.log(1 - top) / Math.log(1 - BLUR_DAB_MIN)) : Infinity;
  const over = Math.min(BLUR_OVERLAP, most), span = Math.max(1, wide / over);
  // Rounded up for an even overlap -- but down when the floor is what sets it,
  // or the one extra dab puts every dab just under the floor.
  const want = (over < BLUR_OVERLAP ? Math.floor(len / span) : Math.ceil(len / span)) + 1;
  if(want > seg.length) seg = tweenResample(seg, Math.min(want, seg.length * 12));
  else if(blurOverlap(wide, len, seg.length) > most) seg = tweenResample(seg, Math.max(2, want));
  const n = blurOverlap(wide, len, seg.length);
  const a0 = strokeAlphaOf(seg[0].color);
  if(seg.every(q => strokeAlphaOf(q.color) === a0)) return seg;   // painted once: nothing to pay back
  for(const q of seg){
    const was = paid ? paid.get(q) : undefined;
    if(was !== undefined){ q.color = was; continue; }
    const t = strokeAlphaOf(q.color);
    if(n > 1 && t > 0 && t < 1)
      q.color = tweenFade(q.color, (1 - Math.pow(1 - t, 1 / n)) / t);
  }
  return seg;
}
function blurLength(seg){
  let len = 0;
  for(let k = 1; k < seg.length; k++)
    len += Math.hypot(seg[k].x - seg[k-1].x, seg[k].y - seg[k-1].y);
  return len;
}
/* Dabs over any one spot of a run: its widest point over its mean spacing. One
   function, because blurDensify pays by it and blurSeen reads the payment back
   by it, and the two must not drift apart. */
function blurOverlap(wide, len, count){
  const spacing = len / Math.max(1, count - 1);
  return Math.max(1, Math.min(BLUR_OVERLAP * 2, wide / Math.max(0.001, spacing)));
}

/* WHAT A RUN LOOKS LIKE, which after a blur is not what it stores.

   blurDensify writes a walked run's alpha PER DAB -- 1-(1-T)^(1/n), so the n
   dabs over a spot add up to T -- and the next drag read those dab alphas back
   as if each one were T. It faded from them, then paid the overlap back a
   second time, on every point of every run the brush so much as grazed. The
   owner drew a line, swept Blur along all of it, barely touched it again, and
   the whole line dimmed. Measured on a 7px violet line: 211 of 255 after the
   swipe, 60 after a 10px touch in the middle -- at both ends as well as under
   the brush, and the soft edge with it.

   So a run the painter walks -- more than one alpha in it -- is read through
   the same overlap blurDensify paid, n dabs of x giving 1-(1-x)^n, and every
   fade starts from that. Returns those colours, or null for a run that is seen
   exactly as stored: one alpha throughout is painted once, and blurDensify
   pays nothing on a run with no overlap to pay for. */
function blurSeen(seg){
  if(seg.length < 2) return null;
  const a0 = strokeAlphaOf(seg[0].color);
  if(seg.every(q => strokeAlphaOf(q.color) === a0)) return null;
  const len = blurLength(seg);
  if(!(len > 0)) return null;
  const wide = seg.reduce((m, q) => Math.max(m, q.size || 0), 0);
  const n = blurOverlap(wide, len, seg.length);
  if(!(n > 1)) return null;
  return seg.map(q => {
    const t = strokeAlphaOf(q.color);
    return (t > 0 && t < 1) ? tweenFade(q.color, (1 - Math.pow(1 - t, n)) / t) : q.color;
  });
}

/* Rebuilds the frame from the snapshot plus the accumulated per-point weights:
   each original run with its core faded where the brush went, and that run's
   halo passes straight after it.

   THE HALO TRAVELS WITH ITS OWN STROKE. Until the owner blurred a background
   page, every halo went to the FRONT of the page, under everything, and array
   order is three things at once here, all of which that broke:
     - PAINT order. An eraser drawn before the line was cut the line's soft
       edge where the two crossed, because the halo now came before the
       eraser. Measured on the owner's file: a hard horizontal edge across the
       halo at the bottom of a V, exactly where an old eraser stroke stopped.
     - PLAY order, on a page that draws itself. dueCount reveals points in
       array order, so the soft edge drew on an empty page BEFORE the line it
       softens -- a faint ghost of the middle of the drawing, then the line.
     - PLAY TIME. A halo copied its points' `t`, so the page's clock read the
       passes as part of the drawing: each one replayed the stretch it softens.
       The owner's page went from 5.5 s to 8 s, the cap, most of it the ghost.
   After its own run, the halo is under everything drawn LATER and over
   everything drawn before, which is what a soft line drawn at that moment
   would be. Under or over its OWN core makes no difference to the picture:
   both are the same colour, and source-over of one colour composes the same
   in either order.
   Its points take the run's LAST `t`, so the soft edge arrives the moment its
   stroke is finished and adds no time to the page -- and that one `t` is also
   how a later drag knows the passes for what they are (blurFamilies). */
/* WHICH RUNS ARE A LINE'S OWN SOFT EDGE. A blurred line is stored as its core
   and, straight after it, the passes blurRebuild made for it, every point of a
   pass carrying the core's LAST `t` (THE HALO TRAVELS WITH ITS OWN STROKE,
   below). Nothing else writes one `t` along a whole run -- the pen, shapes,
   stamps and the in-between's ghosts all step it -- so a run of that one `t`
   after its line is that line's soft edge, and a file saved before this fix
   reads the same way: its passes of passes all carry the line's last `t` too.
   Returns, per run, the line it softens; a line maps to itself. */
function blurFamilies(strokes, groups){
  const fam = new Int32Array(groups.length);
  let at = 0, line = -1, lineT = null;
  for(let g = 0; g < groups.length; g++){
    const n = groups[g], run = strokes.slice(at, at + n); at += n;
    const t0 = run.length ? Number(run[0].t) : NaN;
    const flat = run.length > 0 && isFinite(t0) && !run[0].erase && run.every(q => Number(q.t) === t0);
    if(line >= 0 && flat && t0 === lineT){ fam[g] = line; continue; }
    fam[g] = g; line = g; lineT = null;
    for(const q of run){ const t = Number(q.t); if(isFinite(t) && (lineT === null || t > lineT)) lineT = t; }
  }
  return fam;
}
/* Where line g's soft edge already lies, read once a drag from the snapshot:
   which of its points a pass already covers (those deepen rather than gain a
   second edge), the nearest of its points to each pass point (a pass widens
   away from the line under it), and how soft it is near each point -- the
   widest pass there past the core, in soft edges. null for a line with no
   soft edge yet. */
function blurSoftOf(g){
  if(_blurSoft.has(g)) return _blurSoft.get(g);
  const orig = _fieldBefore.strokes, groups = _fieldBefore.groups;
  const halos = [];
  for(let h = g + 1; h < groups.length && _blurFam[h] === g; h++) halos.push(h);
  let res = null;
  if(halos.length){
    const ca = _blurAt[g], cn = groups[g], core = orig.slice(ca, ca + cn);
    const size = core.map(q => typeof q.size === 'number' ? q.size : 1);
    const covered = new Uint8Array(cn), deep = new Float32Array(cn), near = new Map();
    const pts = [];
    for(const h of halos){
      const ha = _blurAt[h], hn = groups[h], idx = new Int32Array(hn);
      for(let j = 0; j < hn; j++){
        const p = orig[ha + j]; let best = 0, bd = Infinity;
        for(let k = 0; k < cn; k++){
          const dx = core[k].x - p.x, dy = core[k].y - p.y, d = dx * dx + dy * dy;
          if(d < bd){ bd = d; best = k; }
        }
        idx[j] = best; pts.push(p);
        const extra = (typeof p.size === 'number' ? p.size : 0) - size[best];
        if(extra > 0) deep[best] = Math.max(deep[best], extra / blurSoftEdge(size[best]));
      }
      near.set(h, idx);
    }
    for(let k = 0; k < cn; k++){
      for(const p of pts){
        const dx = core[k].x - p.x, dy = core[k].y - p.y, tol = Math.max(2, (p.size || 0) * 0.25);
        if(dx * dx + dy * dy <= tol * tol){ covered[k] = 1; break; }
      }
    }
    // Smoothed along the line, because a pass is spaced more sparsely than
    // its line and leaves some of its points with no pass point nearest.
    const m0 = new Float32Array(cn);
    for(let k = 0; k < cn; k++){
      let m = 0; for(let i = Math.max(0, k - 6); i <= Math.min(cn - 1, k + 6); i++) m = Math.max(m, deep[i]);
      m0[k] = Math.max(0.02, blurSoftFrom(m));
    }
    res = { covered: covered, near: near, size: size, m0: m0 };
  }
  _blurSoft.set(g, res);
  return res;
}
function blurRebuild(f){
  const snap = _fieldBefore;
  if(!snap) return;
  const orig = snap.strokes, groups = snap.groups;
  if(!_blurFam){
    _blurFam = blurFamilies(orig, groups);
    _blurAt = []; for(let g = 0, a = 0; g < groups.length; g++){ _blurAt.push(a); a += groups[g]; }
  }
  const fam = _blurFam;
  // Contiguous stretches of brushed points, per run, and which runs the brush
  // reached at all. A run the brush crossed in two places gets two halos
  // rather than one spanning the gap between them.
  const runs = groups.map(() => []), touched = groups.map(() => false);
  let at = 0, extraPts = 0, extraRuns = 0;
  for(let g = 0; g < groups.length; g++){
    const count = groups[g], line = fam[g] === g;
    let s = -1, soft;
    for(let k = 0; k <= count; k++){
      const acc = k < count ? (_blurAcc.get(at + k) || 0) : 0;
      if(acc > 0 && !orig[at + k].erase) touched[g] = true;
      // New passes only for a stretch of LINE the brush reached and no pass
      // covers yet; over its own soft edge, a line deepens that edge instead.
      if(line && acc > BLUR_EPS && soft === undefined) soft = blurSoftOf(g);
      const fresh = line && k < count && acc > BLUR_EPS && !(soft && soft.covered[k]);
      if(fresh && s < 0) s = k;
      else if(!fresh && s >= 0){
        // One point either side, so the halo does not stop dead mid-line.
        const a0 = Math.max(0, s - 1), a1 = Math.min(count - 1, k);
        runs[g].push({ at: at, from: a0, to: a1 });
        extraPts += (a1 - a0 + 1); extraRuns++;
        s = -1;
      }
    }
    at += count;
  }
  const passes = blurPasses(extraPts, extraRuns, orig.length, groups.length);
  const halo = passes.slice(0, passes.length - 1);
  const out = [], outG = [];
  const haloOf = (r, pass, endT, seen) => {
    let seg = [];
    for(let k = r.from; k <= r.to; k++){
      const src = orig[r.at + k];
      // An eraser stroke has no colour to fade and punches a hole; haloing it
      // would smear the hole outward, which is not what softening a line means.
      if(src.erase) return;
      const acc = Math.min(1, _blurAcc.get(r.at + k) || 0);
      const q = Object.assign({}, src);
      const base = typeof src.size === 'number' ? src.size : 1;
      q.size = base + blurSoftEdge(base) * pass.d * acc;
      q.color = tweenFade(seen ? seen[k] : src.color, pass.a * acc);
      seg.push(q);
    }
    seg = blurDensify(seg, null, true);
    if(!seg.length) return;
    seg[0].start = true;
    for(let k = 1; k < seg.length; k++) delete seg[k].start;
    if(endT !== null) for(const q of seg) q.t = endT;
    out.push(...seg); outG.push(seg.length);
  };
  for(let g = 0, a = 0; g < groups.length; g++){
    const count = groups[g];
    // Fades start from what the run LOOKS like -- see blurSeen. A dab this drag
    // leaves alone is already paid for, and goes back exactly as it was. Read
    // once a drag: the snapshot it reads does not change under the drag, and
    // reading it on every move made a heavy page a third to a half slower per
    // move -- 7.3 to 8.4 ms against 5.4, the same page and the same swipe.
    if(touched[g] && !_blurSeen.has(g)) _blurSeen.set(g, blurSeen(orig.slice(a, a + count)));
    const seen = touched[g] ? _blurSeen.get(g) : null, paid = seen ? new Map() : null;
    const line = fam[g] === g, soft = touched[g] ? blurSoftOf(fam[g]) : null;
    const near = soft && !line ? soft.near.get(g) : null;
    let core = [];
    for(let k = 0; k < count; k++){
      const src = orig[a + k];
      const acc = Math.min(1, _blurAcc.get(a + k) || 0);
      const q = Object.assign({}, src);
      const base = typeof src.size === 'number' ? src.size : 1;
      if(acc > 0 && !src.erase && line && !(soft && soft.covered[k])){
        // The first blur here: the core gives up contrast and widens a little.
        q.size = base + blurSoftEdge(base) * 0.18 * acc;
        q.color = tweenFade(seen ? seen[k] : src.color, 1 - (1 - BLUR_CORE_KEEP) * acc);
      } else if(acc > 0 && !src.erase && near){
        // A pass the brush went over again widens away from its line, keeping
        // its strength: the soft edge reaches further without growing fainter.
        // Its width past the line AS DRAWN scales with the softness, so every
        // pass keeps its place in the falloff.
        const c = near[k], m0 = soft.m0[c];
        const drawn = soft.size[c] - blurSoftEdge(soft.size[c]) * blurCoreWide(m0);
        if(base > drawn) q.size = drawn + (base - drawn) * blurDeeper(m0, acc) / m0;
        q.color = seen ? seen[k] : src.color;
      } else if(acc > 0 && !src.erase && line && soft){
        // The line under a soft edge it already has: it softens with that edge.
        const m0 = soft.m0[k], m1 = blurDeeper(m0, acc);
        q.color = tweenFade(seen ? seen[k] : src.color, blurCoreKeep(m1) / blurCoreKeep(m0));
        q.size = base + blurSoftEdge(base) * (blurCoreWide(m1) - blurCoreWide(m0));
      } else if(seen){ q.color = seen[k]; paid.set(q, src.color); }
      core.push(q);
    }
    /* The core is translucent where the brush went, and a translucent run beads
       at its own dab spacing exactly as a halo pass does -- this was drawn as a
       string of bright circles before the same treatment was applied to it.
       Untouched runs are left ALONE: they are the user's strokes, still opaque,
       and resampling them would rewrite geometry the blur never reached. */
    if(touched[g]) core = blurDensify(core, paid, !line);
    if(!core.length){ a += count; continue; }   // a pass too faint to draw
    core[0].start = true;
    for(let k = 1; k < core.length; k++) delete core[k].start;
    out.push(...core); outG.push(core.length);
    let endT = null;
    for(const q of core){ const t = Number(q.t); if(isFinite(t) && (endT === null || t > endT)) endT = t; }
    // Passes get no passes of their own: that is how one line became 64 runs.
    if(line) for(const pass of halo) for(const r of runs[g]) haloOf(r, pass, endT, seen);
    a += count;
  }
  f.strokes = out; f.strokeGroups = outG;
}

function blurMove(pt){
  const f = frames[_fieldIdx]; if(!f) return false;
  // Distance since the last sample, BEFORE _fieldLast moves. This is what makes
  // the tool's strength independent of the sample rate; see BLUR_RATE. The
  // first event of a drag has no previous point, so it gets one nominal step
  // rather than zero -- a tap should still do something.
  const dxm = _fieldLast ? (pt.x - _fieldLast.x) : 0;
  const dym = _fieldLast ? (pt.y - _fieldLast.y) : 0;
  const travel = _fieldLast ? Math.sqrt(dxm * dxm + dym * dym) : 4;
  _fieldLast = { x: pt.x, y: pt.y };
  const r = reachFor('blur');
  // No subdivision: blur does not move anything, so a coarse segment blurs just
  // as well as a fine one and splitting it would only cost points.
  //
  // THE HIT TEST RUNS AGAINST THE SNAPSHOT, not against f.strokes. blurRebuild
  // replaces the frame's arrays on every move -- it inserts halo passes between
  // the original runs -- so an index taken from the live frame would refer
  // to a different point on the next event, and the accumulator is keyed by
  // index. The snapshot is the one array that does not move under it.
  if(!_fieldBefore) return false;
  const hit = SkriblBrushField.each(_fieldBefore.strokes, pt.x, pt.y, r, 1, (p, w, i) => {
    // Saturating accumulation against the ORIGINAL point. See the note on
    // BLUR_RATE: applying a delta per event makes the tool's strength a
    // property of the device's sample rate.
    _blurAcc.set(i, Math.min(1, (_blurAcc.get(i) || 0) + w * BLUR_RATE * travel));
  });
  if(hit){ _fieldTouched = true; blurRebuild(f); }
  else fieldUnderProbe(pt);
  return hit;
}

function liquifyEnd(){
  const at = liquifyIdx;
  const before = liquifyBefore;
  const f = frames[at];
  const touched = liquifyTouched;
  liquifyBefore = null; liquifyLast = null; liquifyIdx = -1; liquifyTouched = false;
  /* Nothing caught -> NO undo entry. A tap with the liquify tool selected, or a
     drag across empty canvas, must not push a no-op onto the history: the next
     Undo would appear to do nothing and the stroke the user actually wants back
     would be one press further away than they expect. */
  if(!touched || !before || !f) return false;
  // Whole-frame before/after, because subdivision changes the LENGTH of the
  // array -- an index-keyed diff cannot describe an insertion. selframe has
  // carried this shape since mirror/duplicate/cut for exactly the same reason.
  noteAction({ type: 'liquify', idx: at, before: before,
               after: { strokes: f.strokes.map(q => Object.assign({}, q)),
                        groups: f.strokeGroups.slice() } });
  return at;
}

/* ---------- mirror, duplicate, cut and paste -------------------------
   All four rewrite one page's strokes wholesale rather than editing in place,
   and all four share ONE undo shape: a before/after pair of that page's strokes
   and strokeGroups.

   selmove negates its dx/dy and a transform restores coordinates, because both
   leave the arrays the same length. These do not: duplicate appends groups, cut
   splices them out, and paste appends. Undoing an index-range edit whose indices
   have since moved is exactly the class of bug this codebase keeps finding, so
   the entry carries the arrays instead of the arithmetic. One page's points is
   the same order of magnitude the redo stack already holds. */
function selFrameSnap(){
  const f = frame();
  return { strokes: f.strokes.map(p => Object.assign({}, p)),
           groups: f.strokeGroups.slice() };
}
function selFrameRestore(i, snap){
  const f = frames[i]; if(!f) return;
  f.strokes = snap.strokes.map(p => Object.assign({}, p));
  f.strokeGroups = snap.groups.slice();
}
function selCommitFrame(before, label){
  redoStack.length = 0;
  noteAction({ type:'selframe', idx, before, after: selFrameSnap(), label });
  refreshThumb(idx); scheduleSave(); updateToolState();
}

/* Mirror about the selection's own centre, so the artwork flips where it sits
   rather than jumping across the page. `size` is untouched: a reflection does
   not change how thick a line is, only which way it points. */
function selMirror(axis){
  if(!selSpans.length) return;
  const b = selBounds(); if(!b) return;
  const before = selFrameSnap();
  const cx = b.x + b.w / 2, cy = b.y + b.h / 2, f = frame();
  for(const [a, z] of selSpans){
    for(let i = a; i < z && i < f.strokes.length; i++){
      const p = f.strokes[i];
      if(axis === 'h') p.x = 2 * cx - p.x; else p.y = 2 * cy - p.y;
    }
  }
  selCommitFrame(before, 'Flip');
  chip(axis === 'h' ? 'Flipped left to right' : 'Flipped top to bottom');
  selRender(null);
}

/* COLOR: every selected line takes the pen's colour, each keeping its own
   opacity (lib/recolor.js tint), as one step of undo. The colour runs along
   each from its middle, as the drawer's Recolor runs it from a finger; a
   selection that already wears the colour is left as it is. */
function selColor(){
  if(!selSpans.length || !window.SkriblRecolor) return;
  const f = frame();
  // Each span is one line (lib/selection.js spans); an eraser's is no ink.
  const lines = selSpans.filter(([a, z]) => a < f.strokes.length && !f.strokes[a].erase
    && SkriblRecolor.changes(f.strokes, a, Math.min(z, f.strokes.length), color));
  if(!lines.length){ chip('Already that color'); return; }
  const before = selFrameSnap();
  if(_recolor) _recolor.hold();
  for(const [a, z] of lines) selRecolorLine(f.strokes, a, Math.min(z, f.strokes.length), color);
  rcDetach(f);
  selCommitFrame(before, 'Color');
  selRender(null);
  if(_recolor) _recolor.ran(lines.map(([a, z]) => f.strokes.slice(a, z)));
  chip('Colored');
}
/* One line, pts[a..z), takes `hex`: as ink, each point at its own opacity
   (lib/recolor.js tint); a painted line as its paint (lib/recolor.js
   painted: the owner's yes, Dec 17, W2), its first point a new one so the
   page's water is worked out again from it (lib/flipwater.js catchUp). True
   when it changed. Select's Color and Recolor both. */
function selRecolorLine(pts, a, z, hex){
  const w = SkriblRecolor.painted ? SkriblRecolor.painted(pts[a], hex) : null;
  if(w === false) return false;
  if(w){
    pts[a] = w.q;
    for(let i = a + 1; i < z && i < pts.length; i++) pts[i].color = w.color;
    return true;
  }
  let changed = false;
  for(let i = a; i < z && i < pts.length; i++){
    const c = SkriblRecolor.tint(pts[i].color, hex);
    if(c !== pts[i].color){ pts[i].color = c; changed = true; }
  }
  return changed;
}
/* The Color button's glyph is the pen's colour (paintPenSwoosh keeps it). */
function syncSelColor(){
  const d = document.querySelector('#sbColor .sb-color-dot');
  if(d) d.style.background = color;
}
/* A GENERATED PAGE IS SAVED AS ITS RECIPE while it still holds what the pages
   either side of it made (serializeFlip), and that check reads positions,
   never colours. A recoloured page, and any page made from it, is written out
   as it now looks rather than rebuilt from a recipe that would undo it. */
function rcDetach(f){
  const i = frames.indexOf(f);
  genRecipe.delete(f);
  if(frames[i - 1]) genRecipe.delete(frames[i - 1]);
  if(frames[i + 1]) genRecipe.delete(frames[i + 1]);
}

/* The selected strokes, as whole groups, in document order. Shared by duplicate
   and cut so the two cannot disagree about what "the selection" is. */
function selExtract(){
  const f = frame(), out = [];
  for(const [a, z] of selSpans){
    const pts = [];
    for(let i = a; i < z && i < f.strokes.length; i++) pts.push(Object.assign({}, f.strokes[i]));
    if(pts.length) out.push(pts);
  }
  return out;
}
/* Where a run of appended groups lands, so the copy can be selected immediately.
   Appending keeps the runs contiguous at the end of the array, which is what
   makes these spans a simple walk. */
function selSpansForAppended(runs){
  const f = frame();
  let at = f.strokes.length - runs.reduce((n, r) => n + r.length, 0);
  return runs.map(r => { const s = [at, at + r.length]; at += r.length; return s; });
}
function selAppend(runs){
  const f = frame();
  for(const pts of runs){
    for(const p of pts) f.strokes.push(Object.assign({}, p));
    f.strokeGroups.push(pts.length);
  }
}

function selDuplicate(){
  if(!selSpans.length) return;
  const before = selFrameSnap();
  const off = selCanvasPx(12);
  const runs = selExtract().map(r => r.map(p => Object.assign({}, p, { x:p.x + off, y:p.y + off })));
  selAppend(runs);
  // Select the COPY, not the original: the next thing you do after duplicating
  // is move the new one, and leaving the original selected would move that
  // instead — silently, because the two are sitting on top of each other.
  selSpans = selSpansForAppended(runs);
  selCommitFrame(before, 'Duplicate');
  chip('Duplicated');
  selRender(null);
}

/* Cut removes AND remembers. Without the clipboard this would be Delete wearing
   the wrong name — and a flipbook's real use for cut is taking artwork off one
   page and putting it on the next, which needs somewhere for it to wait.
   (selClipboard is declared with the early state; syncSelBar() reads it and
   setTool() reaches syncSelBar() during init.) */
function selCut(){
  if(!selSpans.length) return;
  const before = selFrameSnap();
  selClipboard = selExtract();
  const f = frame();
  // Back to front: splicing a lower range first would shift every range above
  // it, and the ranges came from a walk over the array as it was.
  const spans = selSpans.slice().sort((a, b) => b[0] - a[0]);
  for(const [a, z] of spans){
    const n = z - a;
    f.strokes.splice(a, n);
    // strokeGroups is a run-length list, not indices: find the run that starts
    // at `a` by walking the cumulative count.
    let cum = 0;
    for(let g = 0; g < f.strokeGroups.length; g++){
      if(cum === a && f.strokeGroups[g] === n){ f.strokeGroups.splice(g, 1); break; }
      cum += f.strokeGroups[g];
    }
  }
  selSpans = []; selRect = null;
  selCommitFrame(before, 'Cut');
  syncSelBar();
  chip('Cut — paste it on any page');
  selRender(null);
}
function selPaste(){
  if(!selClipboard || !selClipboard.length) return;
  const before = selFrameSnap();
  selAppend(selClipboard);
  selSpans = selSpansForAppended(selClipboard);
  selCommitFrame(before, 'Paste');
  syncSelBar();   // the pasted strokes are the selection: its buttons come back
  chip('Pasted');
  selRender(null);
}

/* Shown exactly while there is a selection, and it REPLACES the page bar — the
   pattern setMoveMode() established. Five more actions do not fit on a 320px
   phone as extra chrome; they fit as a different job for the same row. */
function syncSelBar(){
  // AFTER A CUT, PASTE STAYS WITHIN REACH (after v326, the Flip review). The
  // bar showed only with a selection, so on a blank page, where Cut's chip
  // sends you ("paste it on any page"), there was nothing to select and no
  // Paste. With the Select tool held and something cut or copied, the bar
  // shows Paste and Done alone; the selection's own buttons wait for one.
  const has = selSpans.length > 0;
  const on = has || (flipTool === 'select' && !!(selClipboard && selClipboard.length));
  const pb = document.getElementById('pagebar'), sb = document.getElementById('selbar');
  // Move mode owns the row when it is active, and it is mutually exclusive with
  // Select — so never take the row from it.
  if(moveMode){ if(sb) sb.hidden = true; return; }
  if(sb) sb.hidden = !on;
  if(pb) pb.hidden = on;
  ['sbFlipH', 'sbFlipV', 'sbColor', 'sbDup', 'sbCut', 'sbStamp'].forEach(id => { const b = document.getElementById(id); if(b) b.hidden = !has; });
  const who = document.getElementById('sbWho');
  // On a phone the count is the number alone (.pb-tx shows only at the
  // regular size), so Color fits in the row beside the rest.
  if(who && on){
    if(!has) who.textContent = 'Ready to paste';
    else {
      const n = selSpans.length;
      who.textContent = String(n);
      const w = document.createElement('span');
      w.className = 'pb-tx';
      w.textContent = n === 1 ? ' stroke' : ' strokes';
      who.appendChild(w);
    }
  }
  syncSelColor();
  const paste = document.getElementById('sbPaste');
  // Paste is hidden until there is something to paste, rather than shown
  // disabled: a disabled control on a bar this tight is a cell of dead width.
  if(paste) paste.hidden = !(selClipboard && selClipboard.length);
}

function selBounds(){
  const f = frame();
  if(!selSpans.length || !window.SkriblSelect) return null;
  const pts = [];
  for(const [a, b] of selSpans){
    for(let i = a; i < b && i < f.strokes.length; i++) pts.push(f.strokes[i]);
  }
  if(!pts.length) return null;
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for(const p of pts){
    if(p.x < minX) minX = p.x; if(p.y < minY) minY = p.y;
    if(p.x > maxX) maxX = p.x; if(p.y > maxY) maxY = p.y;
  }
  return { x:minX, y:minY, w:maxX - minX, h:maxY - minY };
}

/* The dashed frame is painted straight onto the pad AFTER render(), because
   render() clears the canvas. Every path that changes the selection therefore
   goes through selRender() rather than render(), the same shape Pad's
   selRepaint() has. */
function selOutline(r, dashed){
  if(!r) return;
  ctx.save();
  ctx.setLineDash(dashed ? [6, 5] : []);
  ctx.strokeStyle = 'rgba(124,92,255,0.95)';
  ctx.lineWidth = 1.5;
  ctx.strokeRect(r.x, r.y, r.w, r.h);
  ctx.restore();
}
/* The frame, its four corner grips and the rotate grip. Painted onto the pad
   after render(), which clears the canvas — so every path that changes the
   selection goes through selRender() rather than render(). */
function selChrome(){
  const h = selHandles(); if(!h) return;
  selOutline(h.box, true);
  const s = selCanvasPx(5), lw = selCanvasPx(1.5);
  ctx.save();
  ctx.strokeStyle = 'rgba(124,92,255,0.95)';
  ctx.fillStyle = '#06070a';
  ctx.lineWidth = lw;
  for(const c of h.corners){
    ctx.beginPath(); ctx.rect(c.x - s, c.y - s, s * 2, s * 2);
    ctx.fill(); ctx.stroke();
  }
  // The rotate grip sits above the box on a short stem, so it reads as attached
  // to the selection rather than as a fifth corner floating near it.
  ctx.beginPath();
  ctx.moveTo(h.centre.x, h.box.y); ctx.lineTo(h.rotate.x, h.rotate.y + s);
  ctx.stroke();
  ctx.beginPath(); ctx.arc(h.rotate.x, h.rotate.y, s + selCanvasPx(0.5), 0, Math.PI * 2);
  ctx.fill(); ctx.stroke();
  ctx.restore();
}
function selRender(marquee){
  render();
  if(marquee){ selOutline(marquee, true); return; }
  if(selSpans.length) selChrome();
}
function selClear(quiet){
  const had = selSpans.length > 0;
  selSpans = []; selRect = null; selOrigin = null; selDx = selDy = 0;
  selMarqueeFrom = null; selMoveFrom = null;
  selMode = null; selSnap = null; selPivot = null; selRef = null;
  if(typeof syncSelBar === 'function') syncSelBar();
  // Only repaint if there was something to erase. setTool() calls this on EVERY
  // tool change, and repainting the page to remove a marquee that was never
  // there is pure cost — the same guard Pad's selClear() carries.
  if(had && !quiet) render();
}

function selDown(pt, finger){
  // Handles are tested FIRST and they sit outside the bounds box, so an
  // inside-the-box test run first would never reach them.
  const hit = selSpans.length ? selHandleAt(pt, finger) : null;
  if(hit){
    selCapture();
    if(hit.kind === 'scale'){
      selMode = 'scale';
      // Pivot is the corner diagonally opposite the one being dragged, so the
      // rest of the selection stays put and the drag reads as pulling that
      // corner rather than as the whole thing sliding.
      const opp = { nw:'se', ne:'sw', se:'nw', sw:'ne' }[hit.corner.id];
      selPivot = hit.h.corners.find(c => c.id === opp);
      selRef = Math.hypot(hit.corner.x - selPivot.x, hit.corner.y - selPivot.y) || 1;
    } else {
      selMode = 'rotate';
      selPivot = hit.h.centre;
      selRef = Math.atan2(pt.y - selPivot.y, pt.x - selPivot.x);
    }
    return;
  }
  const b = selBounds();
  // Inside the current selection: start a move. Anywhere else: start a new
  // marquee, which DISCARDS the old selection — a stray tap keeping a selection
  // the user has visually moved on from is worse than making them re-pick.
  if(b && pt.x >= b.x - 8 && pt.x <= b.x + b.w + 8 &&
          pt.y >= b.y - 8 && pt.y <= b.y + b.h + 8){
    selMode = 'move';
    selMoveFrom = { x:pt.x, y:pt.y };
    selMarqueeFrom = null;
    selDx = selDy = 0;
  } else {
    selMode = 'marquee';
    selMarqueeFrom = { x:pt.x, y:pt.y };
    selMoveFrom = null;
    selSpans = []; selRect = null; selDx = selDy = 0;
    render();
  }
}
function selMove(pt){
  if(selMode === 'scale'){
    // 0.05 rather than 0 — a selection dragged through its own pivot would
    // otherwise collapse to a point with no way back, since every subsequent
    // ratio multiplies zero.
    const d = Math.hypot(pt.x - selPivot.x, pt.y - selPivot.y);
    selApply(Math.max(0.05, d / selRef), 0);
    selRender(null);
    return;
  }
  if(selMode === 'rotate'){
    selApply(1, Math.atan2(pt.y - selPivot.y, pt.x - selPivot.x) - selRef);
    selRender(null);
    return;
  }
  if(selMarqueeFrom){
    selRender(window.SkriblSelect
      ? SkriblSelect.rect(selMarqueeFrom, pt)
      : null);
    return;
  }
  if(selMoveFrom && selSpans.length){
    // Translate by the DELTA since the last move event, so the points carry the
    // running position and nothing has to be restored from an origin copy.
    const ndx = pt.x - selMoveFrom.x, ndy = pt.y - selMoveFrom.y;
    translateSpans(idx, selSpans, ndx - selDx, ndy - selDy);
    selDx = ndx; selDy = ndy;
    selRender(null);
  }
}
function selUp(pt){
  if(selMode === 'scale' || selMode === 'rotate'){
    const before = selSnap, after = selSnapAfter();
    selMode = null; selSnap = null; selPivot = null; selRef = null;
    const changed = after.some((a, i) =>
      a.x !== before[i].x || a.y !== before[i].y || a.size !== before[i].size);
    if(changed){
      redoStack.length = 0;
      noteAction({ type:'seltransform', idx, before, after });
      refreshThumb(idx); scheduleSave(); updateToolState();
    }
    selRender(null);
    return;
  }
  if(selMarqueeFrom){
    const r = window.SkriblSelect ? SkriblSelect.rect(selMarqueeFrom, pt) : null;
    selMarqueeFrom = null;
    const f = frame();
    if(r && window.SkriblSelect){
      // groupsIn returns GROUP indices; spans turns those into [start, end)
      // ranges over `strokes`. Whole strokes, never half of one — a marquee
      // clipping a stroke in the middle would move a fragment and leave the
      // rest, which is not what a box round some artwork means.
      const groups = SkriblSelect.groupsIn(f.strokes, f.strokeGroups, r);
      selSpans = groups.length ? SkriblSelect.spans(f.strokeGroups, groups) : [];
      selRect = selSpans.length ? r : null;
    }
    syncSelBar();
    selRender(null);
    if(selSpans.length) chip(selSpans.length === 1 ? '1 stroke selected'
                                                  : selSpans.length + ' strokes selected');
    // THE ONE MOMENT THE STAMP BUTTON EXISTS AND THE SHELF IS STILL EMPTY.
    // Said here rather than on the shelf because this is when the control is
    // actually on screen to be pointed at -- the shelf's copy of this sentence
    // is read while the selection bar does not exist. Once per person: it is
    // an introduction, not a nag, and SkriblHints keeps that promise.
    if(selSpans.length && !stampShelf.length && window.SkriblHints){
      // LIGHT THE BUTTON UP, do not describe it. Below the "regular" size class
      // the selection bar is icons only (.pb-tx is display:none), so there is
      // no button labelled "Stamp" to tell anyone to press -- and the word
      // "Stamp" DOES appear in the tool tray, so a sentence naming it sends the
      // reader exactly where the owner went and got stuck. The spotlight works
      // at every size and in every language.
      // onHide rather than a timer of its own. The ring is what the sentence
      // MEANS by "the highlighted button", so it has to outlive the sentence or
      // match it -- and it used to go out at 6s while an action hint dwells
      // DURATION * 2, leaving six seconds of a toast pointing at nothing.
      // Tying it to the toast keeps them in step even if the dwell changes.
      // THE GLYPH COMES OUT OF THE BUTTON ITSELF. "The highlighted button" is
      // only useful if the highlight is noticed; showing the icon means the
      // sentence identifies its own subject even if the ring is missed, and
      // lifting it rather than redrawing it means the toast cannot end up
      // showing a picture of a button that no longer looks like that.
      const _sbIcon = document.querySelector('#sbStamp svg');
      window.SkriblHints.show('stamp-where',
        'saves this selection to your Stamps shelf.',
        { action: { label: 'Stamp it', onClick: () => stampSaveSelection() },
          onHide: () => unspotlightStamp(),
          icon: _sbIcon ? _sbIcon.outerHTML : '' })
        && spotlightStamp();
    }
    return;
  }
  if(selMoveFrom){
    selMoveFrom = null;
    if(selDx || selDy){
      redoStack.length = 0;
      noteAction({ type:'selmove', idx, spans: selSpans.map(s => s.slice()),
                   dx: selDx, dy: selDy });
      refreshThumb(idx); scheduleSave(); updateToolState();
    }
    selDx = selDy = 0;
    selRender(null);
  }
}

// PAGES BY THEMSELVES, NOT BY PLACE (after v326, the Flip review). Duplicate,
// Blank, a page move and a paste shift pages without an entry of their own, so
// a position logged before them named another page by the time it was undone:
// a selection's Flip undone after a Duplicate rewrote the page beside it, and
// an in-between's undo deleted the artist's own page. Every entry now carries
// the page it acted on, and _placeEntry() finds where that page is now.
function noteAction(entry){
  if(entry && typeof entry === 'object'){
    if(typeof entry.idx === 'number' && !entry.ref) entry.ref = frames[entry.idx];
    if(Array.isArray(entry.idxs)) entry.refs = entry.idxs.map(i => frames[i]);
    if(entry.type === 'delpages') entry.prev = entry.at > 0 ? frames[entry.at - 1] : null;   // the page they go back after
  }
  actionLog.push(entry);
  if(actionLog.length > MOVE_UNDO_LIMIT * 4) actionLog.shift();
  flipSat();   // and it is work on the Flip: its sittings (flipTakes)
}
// Where an entry's pages are now, written back into it; false when one of
// them is gone, and the entry is then dropped (nothing it describes is left).
// `redo` for the other direction: a generated page is out of the document
// then, and a deletion's pages are in it.
function _placeEntry(m, redo){
  if(!m || typeof m !== 'object' || !m.type) return true;
  if(m.ref){ const at = frames.indexOf(m.ref); if(at < 0) return false; m.idx = at; }
  if(m.refs){ const ats = m.refs.map(f => frames.indexOf(f)); if(ats.some(a => a < 0)) return false; m.idxs = ats; }
  if(m.type === 'genpage' && !redo){ const at = frames.indexOf(m.page); if(at < 0) return false; m.at = at; }
  if(m.type === 'delpages'){
    if(redo){ const at = m.pages && m.pages.length ? frames.indexOf(m.pages[0]) : -1; if(at < 0) return false; m.at = at; }
    else if(!m.replaced && 'prev' in m){ const at = m.prev ? frames.indexOf(m.prev) : -1; if(m.prev && at < 0) return false; m.at = at + 1; }
  }
  return true;
}

/* FILL — a region, expressed as strokes, because strokes are the only thing
   this format has. lib/floodfill.js carries the geometry and the reasoning; this
   is the part that has to know about canvases, colour and undo.

   IT READS WHAT IS ON SCREEN when there is no photo, and THE STROKE LAYER when
   there is. The original rule was the first half alone -- sample the composite,
   because that is what the user is pointing at, and filling "the white part" of
   a photo has to see the photo. Sound in the abstract, and it does not survive a
   real photograph.

   A photo is texture. Adjacent pixels differ by far more than FILL_TOLERANCE
   (32) almost everywhere, so a flood seeded on one stops within a few pixels and
   covers a speck. Reported from the live demo on a drawing made over a photo:
   the tool simply appeared not to work. The tolerance cannot be raised to fix it
   either -- a value loose enough to cross photo grain is loose enough to walk
   straight through a drawn line.

   So with a photo showing, the flood runs against the background colour plus
   this frame's strokes: fill the region MY INK encloses, which is what the tool
   means when you have drawn on top of something. It is identical to the old
   behaviour when there is no photo, because then the two images are the same.

   THE COST, stated because the original comment was right that there is one:
   tapping somewhere your strokes do not enclose now floods everything up to
   them, painting over the photo. That is exactly what a tap outside a shape has
   always done on a plain background, so the model is the one users already have
   -- but it is a real change, and it is reversible in one branch below.

   DEVICE PIXELS IN, CANVAS UNITS OUT. The canvas is scaled by DPR
   (pad.width = CW*DPR with ctx.scale(DPR,DPR)), so getImageData works in device
   pixels while strokes are stored in canvas units. The seed is multiplied going
   in and every run divided coming out. Getting this wrong is invisible at
   DPR 1 -- a desktop -- and doubles every coordinate on a phone.

   SOLID COLOUR, DELIBERATELY. See the note in lib/floodfill.js: rows overlap by
   design, so a translucent fill bands at every seam, and each run is its own
   stroke, so a translucent fill of a hundred runs blows LAYER_BUDGET and flips
   the whole frame to direct painting. solidOf() avoids both.

   ONE TAP IS ONE UNDO. The fill lands as many stroke groups, which is right for
   the payload -- the player replays them as a sweep and needs no new primitive
   -- but wrong for the editor, where popping fifty groups to take back one tap
   is not undo. The actionLog already carries object entries for moves; a
   'fill' entry says how many groups the tap produced and undoStroke pops them
   together. Nothing about the saved format changes. */
/* Is a photo actually on screen? Not "is one attached" -- an attached photo with
   its toggle off, or one still decoding, is not something the user is pointing
   at. Same condition drawBackdrop() paints on, deliberately: if these two ever
   disagree, fill samples an image the screen is not showing. */
function photoShowing(){
  return !!(photoEnabled && bgImageObj && bgImageObj.complete && bgImageObj.naturalWidth);
}
let _fillCv = null, _fillCtx = null;
/* The pixels the flood runs against. Without a photo this is the pad itself, so
   nothing changes and nothing is allocated. With one, it is the background
   colour plus this frame's strokes -- built here rather than kept in step with
   render(), because a cached layer that goes stale fills the shape you drew a
   moment ago. */
/* AT THE DRAWING'S OWN SIZE, however big the canvas has grown (RS): the same
   tap on the same drawing fills the same runs on any screen. Once the pad has
   grown it is read through a copy at DPR, so the flood still runs against
   what the pad shows. */
/* DRAWING BACK, her page's lines are walls too (dbFillWalls): a tap inside
   her ball fills her ball, not the page. Her lines are on a canvas of their
   own over the pad, so the pad alone would let the flood through them. */
function fillSourceImage(f){
  if(_db && window.SkriblDrawBack) return dbFillWalls(f);
  if(!photoShowing() && RS === DPR) return ctx.getImageData(0, 0, pad.width, pad.height);
  if(!_fillCv) _fillCv = document.createElement('canvas');
  if(_fillCv.width !== Math.trunc(CW*DPR) || _fillCv.height !== Math.trunc(CH*DPR)){
    _fillCv.width = CW*DPR; _fillCv.height = CH*DPR;
    _fillCtx = _fillCv.getContext('2d');
  }
  // setTransform first: the scale below is applied every call, and without the
  // reset it would compound into DPR^n on the second fill of a session.
  _fillCtx.setTransform(1, 0, 0, 1, 0, 0);
  _fillCtx.clearRect(0, 0, _fillCv.width, _fillCv.height);
  if(!photoShowing()){
    _fillCtx.imageSmoothingQuality = 'high';
    _fillCtx.drawImage(pad, 0, 0, _fillCv.width, _fillCv.height);
    return _fillCtx.getImageData(0, 0, _fillCv.width, _fillCv.height);
  }
  _fillCtx.scale(DPR, DPR);
  _fillCtx.fillStyle = bgColor;
  _fillCtx.fillRect(0, 0, CW, CH);
  // its paint too (WATERCOLOR, STEP 2), as the pad shows it: the flood's walls
  // are what is on the page, photo or not
  if(_flipWater) _flipWater.paint(_fillCtx, f.strokes, { current: f === frame() });
  paintStatic(_fillCtx, f.strokes);
  return _fillCtx.getImageData(0, 0, _fillCv.width, _fillCv.height);
}
/* Past this share of the canvas, a flood has almost certainly leaked through a
   gap rather than filled a shape. Two thirds rather than a half: filling a large
   background on purpose is common, and a note that cries wolf gets ignored. */
const FILL_ESCAPE_FRACTION = 0.66;
function doFill(p){
  if(playing) return;
  if(typeof SkriblFloodFill === 'undefined'){ chip('Fill is unavailable'); return; }
  const f = frame();
  let img;
  try { img = fillSourceImage(f); }
  catch(err){ chip('Fill cannot read this canvas'); return; }
  const res = SkriblFloodFill.runs(img, p.x * DPR, p.y * DPR,
                                   { tolerance: FILL_TOLERANCE });
  if(!res.runs.length){ chip('Nothing to fill there'); return; }
  const col = solidOf(penColorFor(color));
  const now = performance.now();
  let groups = 0, t = 0;
  for(const run of res.runs){
    // Each run is drawn at ITS OWN height — that is what stops a diagonal edge
    // coming out perforated. A flat region is one thick line; a sloping edge is
    // a stack of thin ones.
    const w = SkriblFloodFill.sizeOf(run) / DPR;
    const pts = SkriblFloodFill.points(run);
    for(let i = 0; i < pts.length; i++){
      f.strokes.push({ x: pts[i].x / DPR, y: pts[i].y / DPR, color: col, size: w,
                       t: now + (t++), erase: false, ...(i === 0 ? { start: true } : {}) });
    }
    f.strokeGroups.push(pts.length);
    groups++;
  }
  redoStack.length = 0;
  noteAction({ type:'fill', idx: idx, groups: groups });
  // A FLOOD THAT TAKES MOST OF THE CANVAS IS ALMOST ALWAYS A GAP IN THE
  // OUTLINE, not what was wanted. Measured on the audit: tapping inside an open
  // L-shape added 438 points and covered the page, silently, and the owner had
  // already reported this as "still not filling completely". The area is
  // already known here -- res.runs carries it -- so the diagnosis is free.
  //
  // It is a NOTE, not a refusal. Filling the background deliberately is a real
  // thing to want, and a tool that argues with you is worse than one that
  // explains itself. Undo is the remedy and the note says so.
  // A run is {y, x0, x1, h}, so its area is its span times its height. NOT
  // sizeOf(run) * points(run).length: points are SPACED along the run rather
  // than one per pixel, so that product silently undercounts by an order of
  // magnitude and the note never fires. Measured, not assumed.
  const _canvasPx = (img.width * img.height) || 1;   // the source's own pixels (fillSourceImage)
  let _filled = 0;
  for(const run of res.runs) _filled += Math.max(0, run.x1 - run.x0) * Math.max(1, run.h);
  chip(res.truncated ? 'Filled (area was clipped)'
       : (_filled / _canvasPx > FILL_ESCAPE_FRACTION
          ? 'Filled past your lines \u2014 the outline has a gap. Undo to go back'
          : 'Filled'));
  render(); flipKeep(); refreshThumb(idx); updateToolState(); scheduleSave();
}

/* ---- stamps -----------------------------------------------------------------
 * A stamp is the selection clipboard with the three properties an animator
 * needs and a clipboard does not have: it survives the session, there is more
 * than one of it, and it lands where you tap. lib/stamps.js holds the encoding,
 * the budget and the reasoning; this half is the wiring.
 *
 * NOTHING ENTERS THE FORMAT. A placed stamp is ordinary stroke groups, exactly
 * what selPaste() appends, so a Skribl made with stamps opens in a player that
 * predates them. That is the same choice fill and the tween made, and for the
 * same reason: a format change is the last resort.
 *
 * THE SHELF IS NOT IN THE DRAFT. It is its own localStorage key, so a stamp
 * never rides in a Skribl the user shares, and so clearing a drawing does not
 * clear the assets they built for it. It also means the shelf is subject to the
 * origin quota alongside the draft -- v231's lesson, which lib/stamps.js
 * answers with a byte budget rather than by hoping.
 */
/* Headroom under the server's MAX_POINTS_PER_FRAME (20,000) and
   MAX_GROUPS_PER_FRAME (5,000), for liquify's reason stated at length above:
   a tool that ADDS points can make a page unpostable, and it would do it
   silently, at the moment the user tries to share. */
const STAMP_POINT_CAP = 16000;
const STAMP_GROUP_CAP = 4200;

function stampsReady(){ return typeof SkriblStamps !== 'undefined'; }

function loadStampShelf(){
  stampShelf = stampsReady() ? SkriblStamps.load(null) : [];
}

/* Save the current selection into the shelf. The ONLY route in — a stamp is
   made out of a selection and there is nowhere else it could come from, which
   is why this button lives on the selection bar rather than in the shelf. */
function stampSaveSelection(){
  if(playing) return;
  if(!stampsReady()){ chip('Stamps are unavailable'); return; }
  if(!selSpans.length){ chip('Pick something first'); return; }
  const st = SkriblStamps.fromRuns(selExtract(), { at: Date.now() });
  // fromRuns returns null for an empty selection AND for one over MAX_POINTS,
  // so the two are separated here rather than reported as one vague failure.
  if(!st){ chip('That is too big for a stamp'); return; }
  const why = SkriblStamps.fits(stampShelf, st);
  if(why === 'big'){ chip('That is too big for a stamp'); return; }
  // REFUSES, does not evict. Dropping the oldest stamp to fit a new one would
  // lose work the user deliberately made, with no event they could connect it
  // to — the amber-pill failure again.
  if(why){ chip('Stamp shelf is full — delete one first'); return; }
  // Newest first: the stamp you just made is the one you are about to place.
  stampShelf.unshift(st);
  if(!SkriblStamps.store(null, stampShelf)){
    stampShelf.shift();
    chip('No room to save that stamp');
    return;
  }
  stampArmed = 0;
  syncStampPop();
  chip('Saved to stamps');
}

function stampDelete(i){
  if(i < 0 || i >= stampShelf.length) return;
  stampShelf.splice(i, 1);
  if(stampsReady()) SkriblStamps.store(null, stampShelf);
  // The armed index is a position in a list that just got shorter. Leaving it
  // alone arms whatever slid into the gap, which is a different stamp than the
  // one with the ring on it.
  if(stampArmed === i) stampArmed = -1;
  else if(stampArmed > i) stampArmed--;
  syncStampPop();
}

/* Repaint the shelf from stampShelf. The single place the list becomes markup,
   so there is no second copy of it to fall out of step. */
function syncStampPop(){
  const grid = document.getElementById('stampGrid');
  const empty = document.getElementById('stampEmpty');
  if(!grid || !stampsReady()) return;
  grid.textContent = '';
  if(empty) empty.hidden = stampShelf.length > 0;
  const ground = bgColor;
  stampShelf.forEach((st, i) => {
    const cell = document.createElement('div');
    cell.className = 'stamp-cell';
    const btn = document.createElement('button');
    btn.type = 'button';
    btn.className = 'stamp-btn';
    btn.setAttribute('aria-pressed', String(i === stampArmed));
    btn.title = 'Place this stamp — tap the page';
    btn.setAttribute('aria-label', 'Stamp ' + (i + 1) + ' of ' + stampShelf.length);
    // Backing store at 2x so the thumbnail is not soft on a retina phone, which
    // is the only device the shelf is ever really used on.
    const cvs = document.createElement('canvas');
    const box = 62, s = 2;
    cvs.width = box * s; cvs.height = box * s;
    const g = cvs.getContext('2d');
    if(g){
      g.fillStyle = ground;
      g.fillRect(0, 0, cvs.width, cvs.height);
      SkriblStamps.draw(g, st, { x:0, y:0, w:cvs.width, h:cvs.height, pad:8*s, bg:ground });
    }
    btn.appendChild(cvs);
    btn.addEventListener('click', () => {
      // Tapping the armed stamp DISARMS it, so there is a way back to "no
      // stamp loaded" without leaving the tool.
      stampArmed = (stampArmed === i) ? -1 : i;
      syncStampPop();
    });
    const del = document.createElement('button');
    del.type = 'button';
    del.className = 'stamp-del';
    if (window.SkriblMarks) SkriblMarks.into(del, 'close', '\u00d7'); else del.textContent = '\u00d7';
    del.title = 'Delete this stamp';
    del.setAttribute('aria-label', 'Delete stamp ' + (i + 1));
    del.addEventListener('click', (e) => { e.stopPropagation(); stampDelete(i); });
    cell.appendChild(btn);
    cell.appendChild(del);
    grid.appendChild(cell);
  });
}

/* Place the armed stamp centred on the tap.
   ONE TAP IS ONE UNDO, the same contract doFill() states: the placement lands
   as many stroke groups, which is right for the payload and wrong for the
   editor, so the actionLog carries one entry that knows how many groups to
   pop. */
function doStamp(p){
  if(playing) return;
  if(!stampsReady()){ chip('Stamps are unavailable'); return; }
  if(stampArmed < 0 || stampArmed >= stampShelf.length){
    chip(stampShelf.length ? 'Pick a stamp first' : 'No stamps yet. Pick something with Select, then tap the stamp button in its bar.');
    return;
  }
  const st = stampShelf[stampArmed];
  const f = frame();
  const runs = SkriblStamps.toRuns(st, p.x, p.y, stampScalePct / 100, performance.now());
  let pts = 0;
  for(const r of runs) pts += r.length;
  // Checked BEFORE anything is appended. Appending and then trimming would
  // leave a half-placed stamp on the page, which is worse than not placing it.
  if(f.strokes.length + pts > STAMP_POINT_CAP
     || f.strokeGroups.length + runs.length > STAMP_GROUP_CAP){
    chip('This page is too full for that stamp');
    return;
  }
  for(const r of runs){
    for(const q of r) f.strokes.push(q);
    f.strokeGroups.push(r.length);
  }
  redoStack.length = 0;
  noteAction({ type:'fill', label:'Stamp', idx: idx, groups: runs.length });
  chip('Stamped');
  render(); flipKeep(); refreshThumb(idx); updateToolState(); scheduleSave();
}

function undoStroke(){
  if(playing) return;
  if(_recolor) _recolor.settle();   // the page under a running colour is about to change
  while(actionLog.length && !_placeEntry(actionLog[actionLog.length - 1], false)) actionLog.pop();
  // Only an undo that undoes something spends the clear's undo: Ctrl+Z on the
  // empty page a clear leaves used to destroy the backup silently, the
  // toolbar's Undo greyed out (after v326, the Flip review). The same test as
  // the button's (updateToolState).
  if(frame().strokeGroups.length === 0 && !(actionLog.length && typeof actionLog[actionLog.length-1] === 'object')) return;
  invalidateClearUndo();
  if(picking) setPicking(false);     // the drawing under the lens is about to change
  // A FILL is one action, and this must be tested BEFORE the generic object
  // branch below — that branch pops any object entry and then assumes it is a
  // move, so a fill entry reached it, fell past every m.type check and died on
  // m.idxs.length. Order is the whole of the fix.
  if(actionLog.length && typeof actionLog[actionLog.length-1] === 'object'
     && actionLog[actionLog.length-1].type === 'fill'){
    const m = actionLog.pop();
    if(m.idx !== idx) go(m.idx);
    const tf = frame();
    const counts = tf.strokeGroups.splice(tf.strokeGroups.length - m.groups, m.groups);
    let total = 0; for(const c of counts) total += c;
    const pts = tf.strokes.splice(tf.strokes.length - total, total);
    redoStack.push({ type:'fill', label: m.label, quiet: m.quiet, idx: m.idx, pts: pts, counts: counts });
    // Same entry shape, several producers: a stamp placement is also "N groups
    // appended at the end, one action", so it reuses this branch rather than
    // adding a second copy of it that would drift. Only the wording differs;
    // a line drawn with the mirror on is a line, and says nothing (quiet).
    if(!m.quiet) chip((m.label || 'Fill') + ' undone');
    repaintPage(); refreshThumb(m.idx); updateToolState(); scheduleSave();
    return;
  }
  // A move is undone only if it was the LAST thing done. Popping strokes past
  // a move would silently leave the move in place.
  if(actionLog.length && typeof actionLog[actionLog.length-1] === 'object'){
    const m = actionLog.pop();
    // A GENERATED PAGE IS ONE ACTION: the page and the carve that made room for
    // it. Removing the page without restoring fps/subdiv/holds would leave the
    // document running at the carved rate with one page missing, which is what
    // deleting a generated page by hand still does.
    if(m.type === 'genpage'){
      frames.splice(m.at, 1);
      applyCarveState(m.before);
      // Back to the page the artist was on when they pressed the button.
      idx = Math.max(0, Math.min(m.at - 1, frames.length - 1));
      redoStack.push(m);
      chip((m.label || 'Page') + ' undone');
      buildStrip(); render(); updateToolState(); scheduleSave();
      syncFlipDuration(); scrollStripToActive(true);
      return;
    }
    // A DELETION IS ONE ACTION, however many pages it took (SK-AUD-002). The
    // pages go back where they were, by reference, and the artist lands on
    // the page they were on when they deleted.
    if(m.type === 'delpages'){
      if(m.replaced) frames.splice(0, 1, ...m.pages);
      else frames.splice(m.at, 0, ...m.pages);
      idx = Math.max(0, Math.min(m.idxBefore, frames.length - 1));
      clearSpan(true);
      redoStack.push(m);
      chip((m.label || 'Page') + ' restored');
      buildStrip(); render(); updateToolState(); scheduleSave();
      syncFlipDuration(); scrollStripToActive(true);
      return;
    }
    // A selection move touches index ranges on ONE page; a Move-mode move
    // touches whole pages. The object branch used to assume the second, so
    // undoing a selection drag would have translated the entire page.
    if(m.type === 'selmove'){
      translateSpans(m.idx, m.spans, -m.dx, -m.dy);
      redoStack.push(m);
      chip('Selection move undone');
      render(); refreshThumb(m.idx); updateToolState(); scheduleSave();
      return;
    }
    // A transform restores COORDINATES rather than inverting itself. Negating a
    // translate is exact; dividing by a scale ratio is not, and repeated
    // undo/redo would walk the artwork away from where it started.
    if(m.type === 'selframe'){
      if(m.idx !== idx) go(m.idx);
      selFrameRestore(m.idx, m.before);
      selSpans = []; selRect = null; syncSelBar();
      redoStack.push(m);
      chip((m.label || 'Edit') + ' undone');
      render(); refreshThumb(m.idx); updateToolState(); scheduleSave();
      return;
    }
    if(m.type === 'seltransform'){
      const at = idx; if(m.idx !== at) go(m.idx);
      selRestore(m.before);
      redoStack.push(m);
      chip('Transform undone');
      render(); refreshThumb(m.idx); updateToolState(); scheduleSave();
      return;
    }
    // selFrameRestore, not selRestore: liquify subdivides, so its before/after
    // is a whole page rather than a set of indexed coordinates. Restoring by
    // index cannot undo an insertion.
    if(m.type === 'liquify'){
      if(m.idx !== idx) go(m.idx);
      selFrameRestore(m.idx, m.before);
      redoStack.push(m);
      chip((m.label || 'Liquify') + ' undone');
      render(); refreshThumb(m.idx); updateToolState(); scheduleSave();
      return;
    }
    translateFrames(m.idxs, -m.dx, -m.dy);
    // A move joined the undo history, so it owes a redo. Without this the
    // button stayed stroke-only: undoing a move left redoStack holding some
    // older stroke, so pressing Redo resurrected a stroke from two operations
    // ago instead of restoring the move.
    redoStack.push(m);
    // Named because it is NOT a stroke. Undo is trusted when it is obvious what
    // it just did, and a page translation vanishing is far less legible than a
    // stroke vanishing — especially when it undoes across several pages.
    chip(m.idxs.length > 1 ? 'Move undone on ' + m.idxs.length + ' pages' : 'Move undone');
    render(); m.idxs.forEach(i=>refreshThumb(i)); updateToolState(); scheduleSave();
    return;
  }
  const f = frame(); if(!f.strokeGroups.length) return;
  if(actionLog.length) actionLog.pop();
  const n = f.strokeGroups.pop();
  const removed = f.strokes.splice(f.strokes.length - n, n);
  redoStack.push({ pts: removed, count: n });
  repaintPage(); refreshThumb(idx); updateToolState(); scheduleSave();
}
function redoStroke(){
  if(_recolor) _recolor.settle();   // as undo
  while(redoStack.length && !_placeEntry(redoStack[redoStack.length - 1], true)) redoStack.pop();
  if(playing || !redoStack.length) return;
  invalidateClearUndo();   // as undo: only when it acts
  if(picking) setPicking(false);     // the drawing under the lens is about to change
  if(typeof redoStack[redoStack.length-1] === 'object'
     && redoStack[redoStack.length-1].type === 'selframe'){
    const m = redoStack.pop();
    if(m.idx !== idx) go(m.idx);
    selFrameRestore(m.idx, m.after);
    selSpans = []; selRect = null; syncSelBar();
    actionLog.push(m);
    chip((m.label || 'Edit') + ' redone');
    render(); refreshThumb(m.idx); updateToolState(); scheduleSave();
    return;
  }
  if(typeof redoStack[redoStack.length-1] === 'object'
     && redoStack[redoStack.length-1].type === 'liquify'){
    const m = redoStack.pop();
    if(m.idx !== idx) go(m.idx);
    selFrameRestore(m.idx, m.after);
    actionLog.push(m);
    chip((m.label || 'Liquify') + ' redone');
    render(); refreshThumb(m.idx); updateToolState(); scheduleSave();
    return;
  }
  if(typeof redoStack[redoStack.length-1] === 'object'
     && redoStack[redoStack.length-1].type === 'seltransform'){
    const m = redoStack.pop();
    if(m.idx !== idx) go(m.idx);
    selRestore(m.after);
    actionLog.push(m);
    chip('Transform redone');
    render(); refreshThumb(m.idx); updateToolState(); scheduleSave();
    return;
  }
  if(typeof redoStack[redoStack.length-1] === 'object'
     && redoStack[redoStack.length-1].type === 'selmove'){
    const m = redoStack.pop();
    translateSpans(m.idx, m.spans, m.dx, m.dy);
    actionLog.push(m);
    chip('Selection move redone');
    render(); refreshThumb(m.idx); updateToolState(); scheduleSave();
    return;
  }
  if(typeof redoStack[redoStack.length-1] === 'object'
     && redoStack[redoStack.length-1].type === 'move'){
    const m = redoStack.pop();
    translateFrames(m.idxs, m.dx, m.dy);
    actionLog.push(m);            // back on the history it came off
    chip(m.idxs.length > 1 ? 'Move redone on ' + m.idxs.length + ' pages' : 'Move redone');
    render(); m.idxs.forEach(i=>refreshThumb(i)); updateToolState(); scheduleSave();
    return;
  }
  if(typeof redoStack[redoStack.length-1] === 'object'
     && redoStack[redoStack.length-1].type === 'genpage'){
    const m = redoStack.pop();
    frames.splice(m.at, 0, m.page);
    applyCarveState(m.after);
    idx = Math.min(m.at, frames.length - 1);
    actionLog.push(m);            // back on the history it came off
    chip((m.label || 'Page') + ' redone');
    buildStrip(); render(); updateToolState(); scheduleSave();
    syncFlipDuration(); scrollStripToActive(true);
    return;
  }
  if(typeof redoStack[redoStack.length-1] === 'object'
     && redoStack[redoStack.length-1].type === 'delpages'){
    const m = redoStack.pop();
    if(m.replaced) frames.splice(0, 1, newFrame());
    else frames.splice(m.at, m.pages.length);
    idx = Math.max(0, Math.min(m.at, frames.length - 1));
    clearSpan(true);
    actionLog.push(m);
    chip((m.label || 'Page') + ' deleted again');
    buildStrip(); render(); updateToolState(); scheduleSave();
    syncFlipDuration(); scrollStripToActive(true);
    return;
  }
  if(typeof redoStack[redoStack.length-1] === 'object'
     && redoStack[redoStack.length-1].type === 'fill'){
    const m = redoStack.pop();
    if(m.idx !== idx) go(m.idx);
    const tf = frame();
    for(const p of m.pts) tf.strokes.push(p);
    for(const c of m.counts) tf.strokeGroups.push(c);
    noteAction({ type:'fill', label: m.label, quiet: m.quiet, idx: m.idx, groups: m.counts.length });
    if(!m.quiet) chip((m.label || 'Fill') + ' redone');
    repaintPage(); refreshThumb(m.idx); updateToolState(); scheduleSave();
    return;
  }
  const f = frame(); const item = redoStack.pop();
  for(const p of item.pts) f.strokes.push(p);
  f.strokeGroups.push(item.count);
  repaintPage(); refreshThumb(idx); updateToolState(); scheduleSave();
}
document.querySelectorAll('#toolGroup .tool-btn').forEach(b=>b.addEventListener('click',()=>{
  if(playing) return;
  // The chevron is a .tool-btn so it inherits the pill's shape, but it is NOT a
  // tool: it carries no data-tool. Without this guard clicking it called
  // setTool(undefined), which the clamp turned into setTool('pen') — so opening
  // the tray silently switched you back to the pen.
  if(!b.dataset.tool) return;
  // lib/toolshelf.js already routes the cells IT built through the registry's
  // setTool. Running this one too fired both, and the second call re-derived
  // what the first had toggled.
  if(b.dataset.shelfBound) return;
  // The cells lib/toolshelf.js built returned above; what reaches here is a
  // STATIC cell from the template (Pen, Eraser, Shape), which toolshelf never
  // bound. It goes through shelfSetTool, the same path as the tray, so the
  // dock's own Shape button opens the shape picker (it used to call plain
  // setTool() and only the tray opened it).
  // TAP THE TOOL YOU ALREADY HOLD for its options, as on the Pad: the pen's
  // colour and brush, and the eraser's width, both live in the draw drawer.
  const again = flipTool === b.dataset.tool;
  shelfSetTool(b.dataset.tool);
  if(again && (b.dataset.tool==='pen' || b.dataset.tool==='eraser')) _flipDrawerCtl.toggle('draw');
}));
loadStampShelf();
bindEl('sbStamp', 'click', ()=>{ if(!playing) stampSaveSelection(); });
/* The empty shelf's own way forward. It switches to Select and closes itself,
   because the shelf is the wrong place to be standing: nothing can enter it
   until a selection exists, and the control that puts one there is a tool. */
bindEl('stampEmptyGo', 'click', (e)=>{ e.stopPropagation(); setTool('select'); });
/* A ring around the real control for as long as the hint is up. Removed on the
   first press as well as on the timer, so it stops the moment it is understood
   rather than continuing to shout at someone who has already acted. */
function unspotlightStamp(){
  const b = document.getElementById('sbStamp');
  if(b) b.classList.remove('pb-spot');
}
function spotlightStamp(){
  const b = document.getElementById('sbStamp');
  if(!b) return;
  b.classList.add('pb-spot');
  // No timer here: the toast owns the lifetime and calls unspotlightStamp
  // through onHide. A press still ends it early, because once the button has
  // been found the ring has done its job.
  b.addEventListener('click', unspotlightStamp, { once: true });
}
(function stampScaleKnob(){
  const sl = document.getElementById('stampScale'), out = document.getElementById('stampScaleOut');
  if(!sl) return;
  const apply = ()=>{ stampScalePct = +sl.value || 100;
                      if(out) out.textContent = stampScalePct + '%'; };
  sl.addEventListener('input', apply);
  apply();
})();
/* Escape, or a tap anywhere outside it (owner, iPhone: "Can't get the stamp
   menu to go away without selecting a diff tool. Should be able to click
   outside box and have it go away without selecting"). This was Escape and
   NOTHING ELSE, on the reasoning that the shelf is the only thing saying which
   stamp is armed, and that the tap placing one lands outside it, so a shelf
   that vanished on the first placement would have to be reopened for the
   second. Only the first half holds: the armed stamp stays armed with the shelf
   put away, every tap on the canvas keeps placing it, and Stamp brings the
   shelf back to change it.
   The canvas is handled where a press lands on it, in pointerdown: a press that
   slides before it lifts is not a click, and a finger slides. This is
   everything else. The routes INTO the tool are not outside -- the Stamp button
   toggles the shelf itself (shelfSetTool) and the tray's cell opens it -- or
   this would shut what they had just opened. Leaving the tool closes it too;
   setTool() owns that. */
(function stampPopDismiss(){
  const pop=document.getElementById('stampPop');
  if(!pop) return;
  document.addEventListener('click',e=>{
    if(pop.hidden) return;
    if(e.target.closest('#stampPop, #stampToolBtn, [data-tool="stamp"]')) return;
    pop.hidden=true;
  });
  document.addEventListener('keydown',e=>{ if(e.key==='Escape'&&!pop.hidden) pop.hidden=true; });
})();
/* Dismiss the shape picker on a tap outside it. Closing on a PICK is decided
   in the pick handler rather than here, because the decision now depends on
   whether the chosen kind revealed a knob -- which is the picker's knowledge,
   not the dismisser's. */
(function shapePopDismiss(){
  const pop=document.getElementById('shapePop');
  if(!pop) return;
  document.addEventListener('click',e=>{
    if(pop.hidden) return;
    if(e.target.closest('#shapePop')||e.target.closest('#shapeToolBtn')) return;
    pop.hidden=true;
  });
  document.addEventListener('keydown',e=>{ if(e.key==='Escape'&&!pop.hidden) pop.hidden=true; });
  // The grip that closes it, and the live shape under the knobs. Shared with
  // Pad (lib/shapecard.js).
  if(window.SkriblShapeCard) window.SkriblShapeCard.attach(pop);
})();
/* ---- move-artwork mode ----------------------------------------------------
 * Enter from the page bar, drag on the canvas, Done commits.
 *
 * The offset is applied to a WORKING COPY of the original points, not
 * accumulated onto the live ones: accumulating would round-trip the
 * coordinates on every pointer event and drift the drawing a fraction at a
 * time over a long drag. Reset is then simply "offset zero".
 */
/* Declared with the other early state; see the note there. */

function moveTargets(){
  if(moveScope === 'after'){
    const out = []; for(let i = idx; i < frames.length; i++) out.push(i); return out;
  }
  return [idx];
}
function captureMoveOrigin(){
  // EVERY page, ONCE, for the life of the session — not just the pages
  // currently in scope. The old version captured only the target set and was
  // called again whenever scope changed, which re-read points that had already
  // been translated by the live preview: the canonical original and the live
  // preview are the same array only while the offset is zero. Switching scope
  // after a +40 drag therefore captured `original + 40` as the new origin and
  // applied +40 to it, landing the current page on +80 while pages newly in
  // scope got +40 — the two no longer sharing a translation, and the readout
  // still saying 40. A session-wide snapshot cannot express that bug: there is
  // exactly one origin per page and it is never re-derived from a preview.
  moveOrigin = new Map();
  for(let i = 0; i < frames.length; i++){
    moveOrigin.set(i, frames[i].strokes.map(p => ({x:p.x, y:p.y})));
  }
}
function syncMoveLabel(){
  // Both the label and the filmstrip highlight read moveTargets(), the same
  // function the transform itself uses, so neither can drift from what is
  // actually moving. A scope preview that disagrees with the operation is
  // worse than none.
  const who = document.getElementById('mbWho');
  const t = moveMode ? moveTargets() : [];
  if(who && t.length){
    who.textContent = t.length === 1
      ? 'Page ' + (t[0] + 1)
      : 'Pages ' + (t[0] + 1) + '\u2013' + (t[t.length - 1] + 1);
  }
  // The strip shows scope far better than any label can, and costs no width in
  // a bar that is already tight at 320px.
  const set = new Set(t);
  _tiles().forEach((el, i) => {
    el.classList.toggle('in-scope', moveMode && set.has(i));
  });
}
function applyMoveOffset(){
  if(!moveOrigin) return;
  const targets = new Set(moveTargets());
  for(const [i, pts] of moveOrigin){
    const f = frames[i]; if(!f) continue;
    // Pages OUT of scope are restored to their originals rather than left
    // wherever a previous scope setting put them, so narrowing the scope is as
    // exact as widening it.
    const dx = targets.has(i) ? moveDx : 0;
    const dy = targets.has(i) ? moveDy : 0;
    for(let k = 0; k < f.strokes.length && k < pts.length; k++){
      f.strokes[k].x = pts[k].x + dx;
      f.strokes[k].y = pts[k].y + dy;
    }
  }
  const off = document.getElementById('mbOffset');
  if(off) off.textContent = Math.round(moveDx) + ', ' + Math.round(moveDy);
  syncMoveLabel();
  render();
}
function setMoveMode(on){
  if(on && playing) return;
  moveMode = on;
  moveDx = moveDy = 0; moveDragging = false;
  const stage = document.querySelector('.flip-stage');
  if(stage){ stage.classList.toggle('moving', on); stage.classList.remove('dragging'); }
  // Set inline, because setTool() sets pad.style.cursor='none' inline for the
  // custom brush cursor and an inline style beats any stylesheet rule however
  // specific. '' hands control back to the CSS when leaving.
  pad.style.cursor = on ? 'grab' : 'none';
  const pb = document.getElementById('pagebar'), mb = document.getElementById('movebar');
  if(pb) pb.hidden = on;
  if(mb) mb.hidden = !on;
  // Leaving the mode with the entry box open would strand an input over a bar
  // that is no longer there — and its blur handler would then commit into a
  // move that had already ended.
  if(typeof closeOffsetEntry === 'function') closeOffsetEntry();
  document.body.classList.toggle('move-locked', on);
  syncMoveLabel();
  if(on){
    captureMoveOrigin();
    const off = document.getElementById('mbOffset'); if(off) off.textContent = '0, 0';
    // Onion is what makes a move judgeable — you are lining this page up
    // against the one beneath. Say so rather than silently forcing it on.
    if(window.SkriblHints){
      window.SkriblHints.show('move-artwork', onion
        ? 'Drag anywhere to move this page\u2019s drawing. The faint page beneath is your reference.'
        : 'Drag anywhere to move this page\u2019s drawing. Turn on Onion skin, in Tune, to see the page beneath while you line it up.');
    }
  } else {
    moveOrigin = null;
  }
  // Done and Cancel end the mode without going through the shelf, so the shelf
  // has to be told — otherwise Artwork stays lit over a canvas that is no
  // longer in move mode. No recursion: moveMode is already false by here, so
  // setTool's own `else if(moveMode)` branch does nothing.
  if(!on && typeof flipTool !== 'undefined' && flipTool === 'artmove') setTool('pen');
  updateToolState();
}
function commitMove(){
  if(!moveMode) return;
  const dx = moveDx, dy = moveDy, idxs = moveTargets();
  if(dx || dy){
    redoStack.length = 0;
    noteAction({ type:'move', idxs, dx, dy });
    idxs.forEach(i => refreshThumb(i));
    scheduleSave();
  }
  setMoveMode(false);
}
function cancelMove(){
  if(!moveMode) return;
  moveDx = moveDy = 0; applyMoveOffset();
  setMoveMode(false);
}

// pbArt's binding is gone with the button: Artwork is a tool now, reached from
// the tool shelf like every other one. (v226, stage 1.)
bindEl('mbDone', 'click', ()=>{ commitMove(); });
bindEl('mbReset', 'click', ()=>{ moveDx = moveDy = 0; applyMoveOffset(); });
(function(){
  const seg = document.getElementById('mbScope');
  if(!seg) return;
  seg.addEventListener('click', e=>{
    const b = e.target.closest('button'); if(!b) return;
    moveScope = b.dataset.scope === 'after' ? 'after' : 'one';
    seg.querySelectorAll('button').forEach(x=>x.classList.toggle('on', x === b));
    // No re-capture. The snapshot already holds every page's original, so
    // changing scope only changes which of them receive the offset; pages
    // leaving the set are restored by applyMoveOffset itself.
    applyMoveOffset();
  });
})();
// Escape cancels rather than commits. A drag you did not mean is undone by
// leaving, which is what Escape means everywhere else in this app.
KeyRegistry.register({surface:'flip', label:'cancel Move artwork',
  keys:['Escape'], scope:()=>moveMode});
document.addEventListener('keydown', e=>{ if(e.key === 'Escape' && moveMode) cancelMove(); });
bindEl('sbFlipH', 'click', ()=>{ if(!playing) selMirror('h'); });
bindEl('sbFlipV', 'click', ()=>{ if(!playing) selMirror('v'); });
bindEl('sbColor', 'click', ()=>{ if(!playing) selColor(); });
bindEl('sbDup',   'click', ()=>{ if(!playing) selDuplicate(); });
bindEl('sbCut',   'click', ()=>{ if(!playing) selCut(); });
bindEl('sbPaste', 'click', ()=>{ if(!playing) selPaste(); });
// Done drops the selection but stays on the tool: the common next move is to
// pick something else, not to go back to the pen.
bindEl('sbDone',  'click', ()=>{ selClear(); selRender(null); });
// The bar borrows the page bar's row, so entering Move mode has to take it back
// — otherwise both would claim the row and the last one to render would win.
if(typeof setMoveMode === 'function'){
  const _setMoveMode = setMoveMode;
  setMoveMode = function(on){ if(on) selClear(); _setMoveMode(on); syncSelBar(); };
}
// The first sync happens on load, NOT here. syncSelBar() reads moveMode, whose
// `let` runs later in this file — calling it at this line threw "Cannot access
// 'moveMode' before initialization" and killed everything after it, which is the
// second time this file's scattered `let` state has done exactly that. Anything
// that touches state declared further down belongs in the load handler.


/* ---- typing an exact offset ----------------------------------------------
 * Dragging answers "about there"; typing answers "exactly 40 across". Both
 * write the same two numbers, so this needs no new state: moveDx/moveDy are
 * already absolute offsets from the captured origin, and applyMoveOffset()
 * recomputes from that origin every time. Setting them directly is therefore
 * exactly equivalent to having dragged to that position — the same Reset, the
 * same Done, and the same single inverse-offset undo entry.
 */
function closeOffsetEntry(){
  const view = document.getElementById('mbOffset');
  const input = document.getElementById('mbOffsetInput');
  if(!view || !input || input.hidden) return;
  input.hidden = true; view.hidden = false;
}
function parseOffsetEntry(text){
  // "40, -12" / "40 -12" / "40,-12". Rejects anything else rather than
  // salvaging a number out of it: a half-understood entry that silently moves
  // the drawing somewhere unintended is worse than no move at all.
  const m = String(text).match(/^\s*(-?\d+(?:\.\d+)?)\s*(?:,|\s)\s*(-?\d+(?:\.\d+)?)\s*$/);
  return m ? { x: parseFloat(m[1]), y: parseFloat(m[2]) } : null;
}
(function(){
  const view = document.getElementById('mbOffset');
  const input = document.getElementById('mbOffsetInput');
  if(!view || !input) return;

  function openEntry(){
    if(!moveMode || playing) return;
    input.value = Math.round(moveDx) + ', ' + Math.round(moveDy);
    view.hidden = true; input.hidden = false;
    input.focus(); input.select();
  }
  function commitEntry(){
    if(input.hidden) return;
    const v = parseOffsetEntry(input.value);
    if(v){
      moveDx = v.x; moveDy = v.y;
      applyMoveOffset();                      // rewrites the readout itself
    } else if(input.value.trim() !== ''){
      // Say so rather than silently keeping the old offset.
      input.classList.add('bad');
      setTimeout(()=>input.classList.remove('bad'), 700);
    }
    closeOffsetEntry();
  }

  view.addEventListener('click', openEntry);
  input.addEventListener('keydown', e=>{
    if(e.key === 'Enter'){ e.preventDefault(); commitEntry(); }
    else if(e.key === 'Escape'){
      // stopPropagation, or the document-level Escape handler above cancels the
      // whole move — abandoning a typo would throw away the drag as well.
      e.preventDefault(); e.stopPropagation();
      closeOffsetEntry();
    }
  });
  input.addEventListener('blur', commitEntry);
})();

bindEl('undo', 'click',()=>{ disarmAll(); groundTurned(actionLog, redoStack, undoStroke); });
bindEl('redo', 'click',()=>{ disarmAll(); groundTurned(redoStack, actionLog, redoStroke); });
/* Delete-all lives in the draw menu now; destructive → same two-tap arm as frame delete. */
// CLEAR SEMANTICS (review #5/#9), stated once here because the old code did
// neither thing consistently: **Clear removes PAGES ONLY.** Music, background
// image, colour, fps and all media settings are deliberately untouched, which is
// what the live editor already did — the bug was that it then DELETED the
// autosave, so a reload silently lost media that had visibly survived the clear.
// Clear now rewrites the autosave instead, so persisted state always matches what
// is on screen. The snapshot is therefore frames-only BY DESIGN, and named for
// what it holds rather than "full animation", which it never was.
let clearFramesBackup=null;
// Review #4: the backup used to survive any amount of later work, so undoing a
// clear could silently destroy a whole new animation. Every mutation that changes
// page content or order now drops it.
function invalidateClearUndo(){
  if(!clearFramesBackup) return;
  clearFramesBackup=null;
  const cu=document.getElementById('clearUndo'); if(cu) cu.disabled=true;
}
// THE ACTION, apart from either confirmation (v292; outside review of v291,
// SK-AUD-019). The drawer's button and the ⋯ menu's item each arm in their
// own way and then call this; the menu used to reach it by dispatching two
// synthetic clicks at the drawer's button, riding its armed state — one
// control's business logic coupled to another control's confirmation UI.
//
// {media:true} is the menu's New Skribl, which starts over COMPLETELY -- photo
// and music too, as the Pad's always has. It took the pages only, and both
// controls judged "empty" by strokes alone, so a page whose picture was the
// background photo could not be cleared by either: the drawer's button did
// nothing and the menu said "Already a fresh one" (after v320, from the owner's
// screen). The drawer's Clear all pages still keeps media; it says so now.
function flipHasMedia(){ return !!(bgImage || musicData || pendingPhotoMeta || pendingMusicMeta); }
function clearAllPages(opts){
  const withMedia = !!(opts && opts.media);
  // Undo has to bring the media back, so a media clear snapshots the WHOLE
  // document through serializeFlip / applyFlipDraftObject -- the pair the saved
  // drafts use -- rather than a second list of photo and track fields to keep in
  // step with the first.
  const doc = (withMedia && flipHasMedia()) ? serializeFlip() : null;
  // ...and what the store still owes these pages (storeOwes): the records of it, which that document does not bring
  // back. This page goes on holding their keys while its Undo can bring them back (flipBytes `live`), and a copy that
  // waits for the Studio names them itself.
  const owed = flipOwed();
  // ...and its files as this page keeps them: brought back by its Undo they are under the keys they had, nothing written again.
  const files = doc ? { photo: flipPhoto.file(), music: flipSong.file() } : null;
  flipDocGen++;
  if(flipSlot) flipSlot.leave();   // (these pages may still be on another tab: lib/othertab.js)
  const _draftId = window.SkriblSavedDrafts ? window.SkriblSavedDrafts.forget() : null;   // a new Skribl is a new draft
  clearFramesBackup = { media: withMedia, bloob: withMedia ? bloob.kept() : null, told: bloob.told(), doc: doc, owed: owed, files: files, frames: frames.map(deepCopy), idx: idx, fps: fps, subdiv: subdiv, beat: beatBars, draftId: _draftId,
                        bg: bgColor, grain: bgGrain, takes: flipTakes, before: flipBefore,
                        // ...and its shape, which New Skribl may change (its page in the ⋯ menu).
                        cw: CW, ch: CH,
                        // A new Skribl is a new title; Undo brings the old one back (v317).
                        name: (window.SkriblName && window.SkriblName.reset) ? window.SkriblName.reset() : null,
                        // ...and its wrapping paper: a new Skribl starts unwrapped.
                        paper: window.SkriblWrapPaper ? window.SkriblWrapPaper.keep() : null,
                        // ...and Plays: a new Skribl plays once.
                        plays: docPlaysLoop };
  if(window.SkriblWrapPaper) window.SkriblWrapPaper.none(); else flipWrap.forget();
  if(withMedia) docPlaysLoop = false;   // New Skribl; Clear all pages keeps it, as it keeps the ground
  /* THE SUBDIVISION BELONGS TO THE DOCUMENT, so it goes when the document does.
     subdiv only ever grew: a cleared page kept the finer time grid of the pages
     that are gone, which spends the insert budget on nothing and leaves the
     speed control showing a rate no page is using. Backed up with the frames
     above, because undoing the clear has to bring the timing back with them. */
  fps = poseRate(); subdiv = 1; beatBars = null;
  // A NEW DOCUMENT STARTS WITH NO HISTORY (after v326, the Flip review): the
  // undo log is keyed to pages that are gone, so an Undo after a clear pulled
  // a deleted page into the new drawing, or threw and left every later
  // stroke throwing until a reload.
  frames=[newFrame()]; idx=0; redoStack.length=0; actionLog.length=0;
  if(withMedia) bloob.laid(null);   // ...nor the words on the back of the last one's paper (Clear all pages keeps them: they are no page's)
  else bloob.tell('');   // (...but what the pages showed is gone with them, and so are the words that said it)
  flipTakes = []; flipBefore = false;   // ...and no sittings: what is drawn next is drawn new (Undo brings them back)
  // The selection counters move first, so a photo or track still being read --
  // or still on its way back from the draft store -- lands on nothing.
  if(withMedia){ imageSelectionSeq++; removeBgImage(); removeMusic();
    // ...and New Skribl is a new drawing, so it starts on the theme's ground as
    // the Pad's does (lib/canvasground.js). Clear all pages keeps the ground,
    // as it keeps the media.
    if(window.SkriblCanvasGround) setBg(window.SkriblCanvasGround.start());
    // ...with a paint in the brush, never clear water, as the Pad's (lib/brushes.js fresh).
    if(window.SkriblPaintRow) window.SkriblPaintRow.fresh();
    setGrain(''); }
  // DRAWING BACK: his pages empty again, one for each of hers, on her
  // paper and picture (dbConform), never one blank page on the theme's.
  if(_db) dbConform();
  buildStrip(); render(); updateToolState();
  scheduleSave();   // persist the cleared state instead of deleting the draft
  const cu=document.getElementById('clearUndo'); if(cu) cu.disabled=false;
  document.dispatchEvent(new CustomEvent('skribl:new'));   // (its paper says "Draw page 1" again: lib/handwords.js)
}
// An armed label is spoken as well as shown: the live region both editors
// carry for exactly this (SK-AUD-018).
function announceConfirm(text){ const st=document.getElementById('confirmStatus'); if(st){ st.textContent=''; st.textContent=text; } }
bindEl('clear', 'click',e=>{
  if(playing) return;
  const empty = frames.length===1 && frames[0].strokes.length===0;
  // Clear all pages keeps music and the photo, so a page whose only picture IS
  // the photo has nothing for it to clear -- and doing nothing looked broken.
  if(empty){ if(flipHasMedia()) chip(bgImage||pendingPhotoMeta ? 'Only the photo is left \u2014 remove it in Photo and music, or start a New ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') : 'Only the music is left \u2014 remove it in Photo and music, or start a New ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl')); return; }
  const lbl=document.getElementById('clearLabel');
  if(!armedClear){ disarmAll(); armedClear=true; e.currentTarget.classList.add('armed'); if(lbl) lbl.textContent='Tap again to clear pages'; e.currentTarget.title='Tap again to delete all pages'; announceConfirm('Tap again to clear pages'); return; }
  armedClear=false; e.currentTarget.classList.remove('armed'); if(lbl) lbl.textContent='Clear all pages'; e.currentTarget.title='Delete all pages (keeps music and background)';
  clearAllPages();
});
// What the store still owes the pages on the page: the records of it, or null; and, those pages back, named again as it was
// (the cards, the pill) and asked for again.
function flipOwed(){
  return storeOwes() ? { photo: bgImage ? null : pendingPhotoMeta, music: musicData ? null : pendingMusicMeta, wrap: flipWrap.owed() ? flipWrap.say() : null } : null;
}
function owedBack(o){
  if(!o) return;
  if(o.photo && !bgImage) pendingPhotoMeta = o.photo;
  if(o.music && !musicData) pendingMusicMeta = o.music;
  bringFiles({ mediaInIdb: true, photo: bgImage ? null : o.photo, musicMeta: musicData ? null : o.music, wrap: o.wrap });
  refreshPendingCards(); scheduleSave();
}
// The way back from a clear: the pages drawer's Undo clear, and New Skribl's
// Undo (lib/newundo.js). False when there is nothing to bring back.
function restoreClear(){
  if(!clearFramesBackup) return false;
  disarmAll();
  if(clearFramesBackup.doc){
    // New Skribl took the media too: the document comes back whole, through the
    // load the saved drafts use (which retires the backup itself).
    const b = clearFramesBackup;
    applyFlipDraftObject(b.doc);
    flipPhoto.again(b.files.photo); flipSong.again(b.files.music);
    if(b.cw && b.ch) { applyCanvasSize(b.cw, b.ch); syncCanvasSeg(); }   // the shape it was drawn on
    if(b.name && window.SkriblName) window.SkriblName.restore(b.name);
    if(window.SkriblSavedDrafts) window.SkriblSavedDrafts.resume(b.draftId);
    owedBack(b.owed);
    redoStack.length=0; updateToolState();
    return true;
  }
  frames = clearFramesBackup.frames.map(deepCopy);
  idx = Math.min(clearFramesBackup.idx, frames.length-1);
  // The pages come back with the time grid they were written for; restoring the
  // frames alone would play them at the rate of the empty document.
  if(typeof clearFramesBackup.fps === 'number') fps = clearFramesBackup.fps;
  if(typeof clearFramesBackup.subdiv === 'number') subdiv = clearFramesBackup.subdiv;
  beatBars = clearFramesBackup.beat == null ? null : clearFramesBackup.beat;
  if(clearFramesBackup.bg && clearFramesBackup.bg !== bgColor) setBg(clearFramesBackup.bg);   // New Skribl moved it
  if((clearFramesBackup.grain || '') !== bgGrain) setGrain(clearFramesBackup.grain || '');   // ...and its paper
  if(clearFramesBackup.cw && clearFramesBackup.ch) { applyCanvasSize(clearFramesBackup.cw, clearFramesBackup.ch); syncCanvasSeg(); }   // ...and maybe its shape
  if(clearFramesBackup.name && window.SkriblName) window.SkriblName.restore(clearFramesBackup.name);
  if(window.SkriblSavedDrafts) window.SkriblSavedDrafts.resume(clearFramesBackup.draftId);   // and the saved draft it was
  if(clearFramesBackup.paper && window.SkriblWrapPaper) window.SkriblWrapPaper.restore(clearFramesBackup.paper);   // and its paper
  flipTakes = clearFramesBackup.takes || []; flipBefore = !!clearFramesBackup.before;   // and its sittings
  docPlaysLoop = !!clearFramesBackup.plays;   // and whether it plays on a loop
  owedBack(clearFramesBackup.owed);
  if(clearFramesBackup.media) bloob.laid(clearFramesBackup.bloob, true, clearFramesBackup.told);   // and the words on its back, and those that say what it shows
  else if(!bloob.told()) bloob.tell(clearFramesBackup.told);   // (...unless something has been said since of what was left: the photo)
  clearFramesBackup=null; redoStack.length=0; actionLog.length=0;
  document.getElementById('clearUndo').disabled=true;
  if(_db) dbConform();   // drawing back: on her pages, as it was drawn there
  buildStrip(); render(); updateToolState(); scheduleSave();
  return true;
}
bindEl('clearUndo', 'click',()=>{ if(restoreClear()) chip('Animation restored'); });
// NEW SKRIBL WITH ITS WAY BACK, the Pad's chip from the same code (the owner's
// yes, Q4): "New Skribl" and an Undo; Undo says "Restored" and offers a Redo,
// which is this again, on the shape New Skribl picked (preset), as the Pad's.
function newSkriblWithUndo(preset){
  // ...and the words typed in Text's box, not yet written, as the Pad's New
  // takes them (lib/textwrite.js forget); its Undo brings them back.
  const words = window.SkriblText && window.SkriblText.forget ? window.SkriblText.forget() : '';
  const post = postUI ? postUI.forget() : null;   // ...and the Post sheet's title and caption
  clearAllPages({ media: true });
  if(preset && preset.id!==currentSizeId() && !_db){ applyCanvasSize(preset.w, preset.h); syncCanvasSeg(); }
  const undo = ()=>{ const ok = restoreClear(); if(words && window.SkriblText) window.SkriblText.restore(words); if(post) postUI.typed(post); return ok || !!words; };
  if(window.SkriblNewUndo) window.SkriblNewUndo.offer({ say: chip, undo: undo, redo: ()=>newSkriblWithUndo(preset) });
}

/* Smear weight — the same seg shape as grid density and mirror, because it is
   the same kind of choice and the roving-tabindex keyboard model already knows
   how to drive one. NO REPAINT on change: the setting applies to the NEXT
   smear, and every page already in the flipbook keeps the weight stored in its
   own recipe. A control that silently rewrote finished pages would be a
   different and much less welcome feature. */
(function(){
  var seg = document.getElementById('smearWeightSeg');
  if(!seg) return;
  function render(){
    var btns = seg.querySelectorAll('[data-smear]');
    for(var i = 0; i < btns.length; i++)
      btns[i].classList.toggle('on', btns[i].getAttribute('data-smear') === smearWeightName);
  }
  seg.addEventListener('click', function(e){
    var b = e.target.closest ? e.target.closest('[data-smear]') : null;
    if(!b || !seg.contains(b)) return;
    setSmearWeight(b.getAttribute('data-smear'));
    render();
  });
  render();
})();
const gridEl=document.getElementById('flipGrid'), gridBtn=document.getElementById('gridBtn');
let grid=false;
// Grid density: the seg is wired by lib/gridoverlay.js (SkriblGrid.wireDensity).
const _renderFlipGridDensity = window.SkriblGrid ? window.SkriblGrid.wireDensity(function(){ return grid; }, function(){ syncGrid(); }) : function(){};
// 'active', not 'on' (v206): the button is an .onion-tint toggle and that
// family lights on .active — motion guides and onion tint both use it. Grid
// kept its pre-tune-drawer 'on' class when it moved into the drawer (v204),
// so the overlay drew but the button never lit. gridEl (the overlay canvas)
// still uses .on — that is its own display class, unrelated to the button.
gridBtn.addEventListener('click',()=>{ grid=!grid; if(grid) syncGrid(); gridBtn.classList.toggle('active',grid); gridEl.classList.toggle('on',grid); gridBtn.setAttribute('aria-checked',String(grid)); _renderFlipGridDensity(); });
// the settings drawer. Kept deliberately dumb — it only shows/hides; every
// control inside keeps its existing handler, so behaviour is unchanged.
const tuneBtn=document.getElementById('tuneBtn'), tunePanel=document.getElementById('tunePanel');
const tuneShell=document.getElementById('tuneShell');
function tuneIsOpen(){ return !!tuneShell && tuneShell.classList.contains('open'); }
function setTune(open){
  if(!tuneBtn||!tuneShell) return;
  tuneShell.classList.toggle('open', open);
  tuneShell.setAttribute('aria-hidden', String(!open));
  tuneShell.inert = !open;   // hidden means unreachable (v292): out of the tab order too
  tuneBtn.classList.toggle('open', open);
  tuneBtn.setAttribute('aria-expanded', String(open));
  // The stage must give back the drawer's height. Resize on every frame of the
  // transition so the canvas shrinks WITH the reveal instead of snapping at the
  // end — a mid-animation jump is what makes a drawer feel cheap.
  const t0=performance.now();
  const follow=()=>{ sizeStage(); if(performance.now()-t0 < 320) requestAnimationFrame(follow); };
  requestAnimationFrame(follow);
}
// From the ⋯, which goes away as Tune comes down from the bar; and out by its own Done (_skribl_tune_head.html).
if(tuneBtn) tuneBtn.addEventListener('click',()=>{ closeMenu(); setTune(!tuneIsOpen()); });
bindEl('tuneDone','click',()=>setTune(false));
// Escape closes it, like every other transient surface here.
KeyRegistry.register({surface:'flip', label:'close the tune panel',
  keys:['Escape'], scope:()=>tuneIsOpen()});
document.addEventListener('keydown',e=>{ if(e.key==='Escape' && tuneIsOpen()) setTune(false); });

const onionEl=document.getElementById('onion');
const onionGroup=document.getElementById('onionGroup');
// Motion guides toggle. Bound through bindEl for the reason documented there:
// an unguarded getElementById().addEventListener() chain that hits a null takes
// out every binding written after it.
bindEl('arcGuideBtn','click',function(){
  arcGuides = !arcGuides;
  this.setAttribute('aria-checked', arcGuides ? 'true' : 'false');
  // 'active', not 'on': .onion-tint's lit state is styled as .active (the ◐
  // tint button beside Onion skin uses the same class). Toggling 'on' here
  // flipped a class nothing styles, so the guides drew on the canvas while
  // the switch looked permanently off.
  this.classList.toggle('active', arcGuides);
  render();
});

const onionSeg=document.getElementById('onionDepthSeg');
const onionTintBtn=document.getElementById('onionTintBtn');
if(onionSeg) onionSeg.addEventListener('click',e=>{
  const b=e.target.closest('button'); if(!b) return;
  onionDepth=+b.dataset.depth;
  [...onionSeg.querySelectorAll('button')].forEach(x=>x.classList.remove('on'));
  b.classList.add('on'); render();
});
if(onionTintBtn) onionTintBtn.addEventListener('click',()=>{
  onionTint=!onionTint;
  onionTintBtn.classList.toggle('active',onionTint);
  onionTintBtn.setAttribute('aria-checked',String(onionTint));
  render();
});
function setOnion(v){ onion=v; onionEl.classList.toggle('active',onion); onionEl.setAttribute('aria-checked',String(onion));
  // In the drawer the depth/tint controls stay put and the row dims when onion is
  // off — hiding them would make the panel jump height as you toggle.
  if(onionGroup) onionGroup.hidden=false;
  const row=document.getElementById('tuneOnionRow');
  if(row) row.classList.toggle('muted', !onion);
  render(); }
onionEl.addEventListener('click',()=>setOnion(!onion));
onionEl.addEventListener('keydown',e=>{ if(e.key==='Enter'||e.key===' '){ e.preventDefault(); setOnion(!onion); } });

/* ---- keyboard ---- */
KeyRegistry.register({surface:'flip', label:'undo', keys:['Mod+z']});
KeyRegistry.register({surface:'flip', label:'redo', keys:['Mod+y','Mod+Shift+z']});
KeyRegistry.register({surface:'flip', label:'play / stop', keys:['Space'],
  scope:()=>!(ZoomView && ZoomView.isZoomed())});
KeyRegistry.register({surface:'flip', label:'pen / eraser', keys:['p','e'],
  scope:()=>!playing && !moveMode});
KeyRegistry.register({surface:'flip', label:'brush size', keys:['[',']'],
  scope:()=>!playing && !moveMode});
KeyRegistry.register({surface:'flip', label:'grid', keys:['g'],
  scope:()=>!playing && !moveMode});
window.addEventListener('keydown', e=>{
  if(_typingEl(e.target) || bloobOn()) return;   // (Undo, Redo and Space are the words' there: lib/bloobside.js)
  if((e.ctrlKey||e.metaKey) && (e.key.toLowerCase()==='y' || (e.shiftKey && e.key.toLowerCase()==='z'))){ e.preventDefault(); groundTurned(redoStack, actionLog, redoStroke); return; }
  if((e.ctrlKey||e.metaKey) && !e.shiftKey && e.key.toLowerCase()==='z'){ e.preventDefault(); groundTurned(actionLog, redoStack, undoStroke); return; }
  // Space = play / stop (when not magnified — Space pans the zoomed canvas instead),
  // unless a control reached by keyboard owns it: then Space presses that button
  // or flips that switch, as WAI-ARIA expects (SkriblCanvasZoom.ownsSpace). Once
  // per press: a held Space repeats, and every repeat flipped it again. The Pad's
  // Space is the same (editor_tune.js).
  if((e.code==='Space' || e.key===' ') && !(window.SkriblCanvasZoom && window.SkriblCanvasZoom.ownsSpace && window.SkriblCanvasZoom.ownsSpace(e.target))
     && !(ZoomView && ZoomView.isZoomed())){ e.preventDefault(); if(!e.repeat) playing?stop():play(); return; }
  if(playing || moveMode) return;   // page identity must not shift mid-move
  // ArrowLeft/ArrowRight are handled by the flip-scrub block above, which adds
  // hold-to-riffle. Leaving the single-step versions here as well meant BOTH
  // fired on one press and the page advanced twice.
  if(e.key==='p' || e.key==='P'){ setTool('pen'); }
  if(e.key==='e' || e.key==='E'){ if(_recolor) _recolor.disarm(); setTool('eraser'); }
  // Brush size and grid, matching Pad. Dispatched as an 'input' event rather
  // than set-and-call: the value label, the fill and the autosave all hang off
  // this input's own event, and reaching past them would move the number alone.
  // With Liquify, Smudge or Blur in hand they size THAT tool, as its row does:
  // it has its own size now, and moving the pen's would leave its ring alone.
  if((e.key==='[' || e.key===']') && REACH_TOOLS.has(flipTool)){
    reachOwn[flipTool] = Math.max(REACH_MIN, Math.min(REACH_MAX, reachFor(flipTool) + (e.key===']' ? 6 : -6)));
    syncReachRow();
    if(liquifyCursor.style.display === 'block'){
      const r = _padRectCached(), sz = reachFor(flipTool) * 2 * (r.width / CW);
      liquifyCursor.style.width = sz + 'px'; liquifyCursor.style.height = sz + 'px';
    }
  }
  else if(e.key==='[' || e.key===']'){
    const r=document.getElementById('size');
    if(r){ const next=Math.max(+r.min, Math.min(+r.max, (+r.value||0) + (e.key===']'?1:-1)));
      if(next!==+r.value){ r.value=String(next); r.dispatchEvent(new Event('input',{bubbles:true})); } }
  }
  if(e.key==='g' || e.key==='G'){ if(gridBtn) gridBtn.click(); }
});
bindEl('flipExportCancel', 'click',()=>{ _exportAbort=true; });
bindEl('flipExport', 'keydown',e=>{ if(e.key==='Escape'){ e.preventDefault(); e.stopPropagation(); _exportAbort=true; } });

/* ---- fps segmented control ---- */
const fpsGroup=document.getElementById('fps');
/* The seg lights the POSE rate. A rate no button names -- a document saved at
   8 or at 30 -- lights none, because lighting a neighbour would be a lie; the
   row's hint says what the rate is instead. It used to load with nothing
   marked and nothing said, which reads as a broken control (the pick-one
   census). A declaration and a lookup by id, not the const above: a draft
   restore calls this before that line has run. */
function syncFpsSeg(){
  const g=document.getElementById('fps'); if(!g) return;
  const r=poseRate(), btns=[...g.querySelectorAll('button[data-fps]')];
  btns.forEach(b=>b.classList.toggle('on', beatBars==null && +b.dataset.fps===r));
  const row=g.closest('.tune-row'), hint=row && row.querySelector('.tune-hint');
  const said = beatBars!=null ? 'on the song\u2019s beat'
    : btns.some(b=>+b.dataset.fps===r) ? 'pages per second'
    : ('pages per second \u00b7 this one plays at '+(Math.round(r*100)/100));
  if(hint && hint.textContent !== said) hint.textContent = said;
  syncBeatRow();
}
fpsGroup.addEventListener('click',e=>{ const b=e.target.closest('button'); if(!b)return;
  if(dbHeld('timing', b)) return;   // her pages per second, drawing back
  if(b.dataset.beat){ if(beatBars!=null) return;
    const n=beatNearest(); if(n==null) return;
    beatBars=n; fps=beatFps(n);
  } else {
    // The buttons mean POSES per second. In a subdivided document the stored rate
    // is a multiple of that, so picking 24 on a halved document stores 48.
    beatBars=null; fps=(+b.dataset.fps)*(subdiv||1);
  }
  syncFpsSeg();
  scheduleSave(); syncFlipDuration(); if(playing){ stop(); play(); } });

/* MATCH THE BEAT. With a song that has a beat, heard by Skribl or tapped,
   Beat is a fourth speed: a round of the pages lasts a quarter, a half, one
   or two bars of the song (one or two in a song in three), the speed is
   whatever does that, and the line under it says what it makes ("12 pages
   in \u00bd bar \u00b7 12.4 a second").
   A ROUND is what plays before it starts again: every page, a looped stretch
   repeated, or -- a stretch that loops forever -- that stretch alone, its
   pages before playing once. Still pages share the round, each by its hold;
   a page that draws itself keeps its own time (the owner's "the replay is
   the performance"). Turned on, the round nearest the speed you had; every
   change to the pages refits the speed, so the round keeps its bars (the
   owner's picks). A round no speed from 1 to 60 a second can make for these
   pages is not offered, and if none can be, Beat steps aside and the speed
   stays where it was. */
// The round a document's `beat` names, read as the server checks it
// (validation.py _validate_beat; verify_sharedrules holds the two together):
// an object with `bars` and nothing else, one of BEAT_BARS. Anything else is
// no Beat, as a loop that does not parse is no loop.
function beatOf(raw){
  if(!raw || typeof raw !== 'object' || Array.isArray(raw) || Object.keys(raw).some(k => k !== 'bars')) return null;
  return typeof raw.bars === 'number' && BEAT_BARS.indexOf(raw.bars) >= 0 ? raw.bars : null;
}
function beatBpm(){ return musicTempo && musicTempo.bpm > 0 ? +musicTempo.bpm : 0; }
// The beats in the song's bar: three for a song in three, else four.
function beatMeter(){ return musicTempo && musicTempo.bar === 3 ? 3 : 4; }
function beatFps(bars){
  const bpm = beatBpm(), H = window.SkriblHold;
  if(!bpm || !H || !frames.length) return null;
  if(beatMeter() === 3 && bars < 1) return null;   // between a bar of three's beats
  const target = bars * beatMeter() * 60000 / bpm;
  // A stretch repeated for about some seconds repeats as often as the speed
  // allows, so the fit is found again until it holds (a few passes at most).
  let f = fps || 12;
  for(let k = 0; k < 6; k++){
    const p = H.plan(frames, f, docLoop), s0 = p.forever ? p.slots.length - (p.loop.to - p.loop.from + 1) : 0;
    let still = 0, drawn = 0;
    for(let i = s0; i < p.slots.length; i++){
      const fr = frames[p.slots[i]];
      if(frameDraw(fr)) drawn += p.ms[p.slots[i]]; else still += frameHold(fr) * 1000;
    }
    if(!(still > 0) || target - drawn <= 0) return null;
    const next = still / (target - drawn);
    if(Math.abs(next - f) < 1e-9){ f = next; break; }
    f = next;
  }
  const p = H.plan(frames, f, docLoop), got = p.forever ? p.stretchMs : p.cycle;
  return f >= 1 && f <= 60 && Math.abs(got - target) < 0.5 ? f : null;
}
// The round whose speed is nearest the one there is now (by ratio), of those
// these pages can make.
function beatNearest(){
  let best = null, gap = Infinity;
  for(const b of BEAT_BARS){
    const f = beatFps(b); if(f == null) continue;
    const g = Math.abs(Math.log(f / (fps || 12)));
    if(g < gap - 1e-9){ gap = g; best = b; }
  }
  return best;
}
// Keep the round to its bars: the pages, their holds or the beat changed.
function beatRefit(){
  if(beatBars != null){
    let f = beatBpm() ? beatFps(beatBars) : null;
    if(f == null && beatBpm()){ const b = beatNearest(); if(b != null){ beatBars = b; f = beatFps(b); } }
    if(f == null) beatBars = null;   // no beat, or no round fits: Beat steps aside and the speed stays
    else fps = f;
  }
  syncFpsSeg();   // and Beat shows only while the song has a beat these pages can follow
}
function beatWords(b){ return b === 0.25 ? '\u00bc bar' : b === 0.5 ? '\u00bd bar' : b === 1 ? '1 bar' : b + ' bars'; }
function syncBeatRow(){
  const beat = document.getElementById('fpsBeat'), more = document.getElementById('beatMore');
  if(!beat || !more) return;
  const fits = BEAT_BARS.map(b => beatBpm() ? beatFps(b) : null);
  beat.hidden = !fits.some(f => f != null);
  beat.classList.toggle('on', beatBars != null);
  const open = beatBars != null;
  more.classList.toggle('open', open);
  if(open === more.hasAttribute('inert')) more.toggleAttribute('inert', !open);   // only when it changes: this runs on every save
  // One round is always the lit one (a one-of-N row says which): while Beat
  // is off, the one it would take, so the pill is there when the row opens.
  const lit = open ? beatBars : (beatNearest() || 0.5);
  // With no round to offer (no beat yet), the choices are not there at all:
  // a closed row keeps its size, and a lit round with nothing to paint is a
  // pill missing (verify_ux SEG PILLS).
  const seg = document.getElementById('beatRoundSeg');
  if(seg && seg.hidden !== beat.hidden) seg.hidden = beat.hidden;
  more.querySelectorAll('#beatRoundSeg button[data-bars]').forEach((b, i) => {
    b.hidden = fits[i] == null; b.classList.toggle('on', +b.dataset.bars === lit); });
  const say = document.getElementById('beatSay');
  if(say && open){
    const lp = window.SkriblHold && docLoop ? window.SkriblHold.loopOf(docLoop, frames.length) : null;
    const what = !lp ? frames.length + (frames.length === 1 ? ' page' : ' pages') : lp.forever ? 'The loop' : 'A round';
    const t = what + ' in ' + beatWords(beatBars) + ' \u00b7 ' + (Math.round(poseRate() * 10) / 10) + ' a second';
    if(say.textContent !== t) say.textContent = t;
  }
}
const beatRoundSeg=document.getElementById('beatRoundSeg');
if(beatRoundSeg) beatRoundSeg.addEventListener('click',e=>{ const b=e.target.closest('button[data-bars]'); if(!b || beatBars==null) return;
  const bars=+b.dataset.bars, f=beatFps(bars); if(f==null || bars===beatBars) return;
  beatBars=bars; fps=f; syncFpsSeg();
  scheduleSave(); syncFlipDuration(); if(playing){ stop(); play(); } });


/* ---- help drawer (How Flip works) — same component as the Pad ---- */
const helpDrawer=document.getElementById('helpDrawer'), helpClose=document.getElementById('helpClose'), helpBackdrop=document.getElementById('helpBackdrop');
let helpCloseTimer=null;
// aria-modal="true" is declared on the shared template; the calls below are
// the half that makes it true on THIS editor. Until v292 only the Pad's copy
// had them (outside review of v291, SK-AUD-001): here the drawer was unhidden
// and focus stayed behind it, and close() blurred — dropping focus on <body>.
// Same markup, same owner now: lib/modalfocus.js, as editor_menu.js does it.
/* How it works' own scripts come once the page is up (_skribl_vendor.html, skriblLoadHelp; Dec 23): opened
   sooner, it opens as they arrive, and all the same where they cannot come, as the Pad's does (editor_menu.js). */
function openHelpDrawer(now){ if(now !== true && window.skriblLoadHelp && !window.SkriblHelpReady){ const open = ()=>openHelpDrawer(true); window.skriblLoadHelp().then(open, open); return; }
  clearTimeout(helpCloseTimer); document.documentElement.classList.add('help-open'); helpDrawer.hidden=false; helpDrawer.classList.remove('closing');
  requestAnimationFrame(()=>{ helpDrawer.classList.add('open'); if(window.SkriblModal) window.SkriblModal.open(helpDrawer); }); }
function closeHelpDrawer(){ clearTimeout(helpCloseTimer); if(window.SkriblModal) window.SkriblModal.close(helpDrawer); helpDrawer.classList.add('closing'); helpDrawer.classList.remove('open');
  helpCloseTimer=setTimeout(()=>{ helpDrawer.hidden=true; helpDrawer.classList.remove('closing'); document.documentElement.classList.remove('help-open'); }, 250); }
bindEl('miInfo', 'click',()=>{ closeMenu(); openHelpDrawer(); });
// Clear all from the ... menu (v206; the Pad's words since v290). Same two-tap arm as the Pad's Clear
// all: first tap arms (menu stays open for the confirm), second tap clears,
// through clearAllPages() — the same action the drawer's button calls.
// NEW SKRIBL, from its page in the ⋯ menu (owner, after v323; lib/menupages.js),
// the Pad's handler in Flip's words. The page is the question the two-tap arm
// used to ask: pick the shape, then Start. clearAllPages({media:true}) keeps
// its backup and Undo, which bring the shape back too. An empty Flip only
// takes the new shape; the pages keep their positions on it, as always.
(function(){
  const item=document.getElementById('miClearAll'); if(!item) return;
  item.addEventListener('click',e=>{ e.stopPropagation();
    if(playing) return;
    const want=window.SkriblMenuPages ? window.SkriblMenuPages.chosenSize() : null;
    const preset=want ? FLIP_SIZES.find(x=>x.id===want) : null;
    const reshape=!!(preset && preset.id!==currentSizeId());
    // Words typed in Text's box and not yet written are work too (the Pad's).
    const empty = frames.length===1 && frames[0].strokes.length===0 && !flipHasMedia()
      && !(window.SkriblText && window.SkriblText.words && window.SkriblText.words()) && !bloob.kept() && !bloob.told();
    closeMenu(); disarmAll();
    if(!empty) newSkriblWithUndo(preset);
    else if(reshape){ applyCanvasSize(preset.w, preset.h); syncCanvasSeg(); }
    if(empty && !reshape) chip('Already a fresh one');
  });
})();
helpClose.addEventListener('click', closeHelpDrawer);
helpBackdrop.addEventListener('click', closeHelpDrawer);
KeyRegistry.register({surface:'flip', label:'close the help drawer',
  keys:['Escape'], scope:()=>!helpDrawer.hidden});
window.addEventListener('keydown',e=>{ if(e.key==='Escape' && !helpDrawer.hidden) closeHelpDrawer(); });
// How it works: its sections and its search, one implementation for both
// editors in lib/helpsearch.js (the accordions moved there in v320).
// (How it works' search is started as its scripts arrive: _skribl_vendor.html, skriblLoadHelp.)

/* ---- leaving for the Pad: the guard the Pad has, for the same reason ----
   v294 audit, finding 6. Flip had no guard "because it persists its media" —
   true while the bytes went to localStorage, and not since the spill: they go
   to IndexedDB in a write that can die with the page. So: durable media leaves
   freely; a write in flight gets a moment to land; media the store could not
   hold gets the sheet. The predicate is a top-level function so a harness can
   stub it the way it stubs the Pad's flush. */
function mediaBytesAtRisk(){
  // READ THE STATE BEFORE THE FLUSH, because the flush is what changes it.
  // saveNow() re-spills the whole payload whenever media is present, so after
  // it the state is ALWAYS 'saving' and a predicate reading it afterwards said
  // "at risk" on every single tap of the Skribl Pad row — a 1.5s pause on a
  // healthy session, and the sheet whenever a put outran the wait (the spill
  // note above measures 4.2 MB on a phone). What matters is whether the bytes
  // were already durable when the tap happened: if they were, the copy in the
  // store is good and the put now in flight is a refresh of it.
  const before = _mediaSpillState;
  flushFlipDraft();
  if(!(bgImage || musicData)) return false;
  return before !== 'durable';
}
(function guardPadNavigation(){
  const padBtn=document.getElementById('padBtn'), sheet=document.getElementById('leaveSheet');
  const go=document.getElementById('leaveGo'), cancel=document.getElementById('leaveCancel'), scrim=document.getElementById('leaveScrim');
  if(!padBtn||!sheet||!go||!cancel) return;
  const GUARD_WAIT_MS=1500;
  const inFlight=()=>_mediaSpillState==='saving';
  let released=false, waiting=false;
  const open=()=>{ sheet.hidden=false; if(scrim) scrim.hidden=false;
    if(window.SkriblModal) window.SkriblModal.open(sheet, padBtn); cancel.focus(); };
  const close=()=>{ sheet.hidden=true; if(scrim) scrim.hidden=true; if(window.SkriblModal) window.SkriblModal.close(sheet); };
  const leave=()=>{ released=true; window.location.href=padBtn.getAttribute('href'); };
  // COMPOSING, the risk is the whole animation, not just media the store
  // refused: compose keeps no draft, so switching to the Pad starts it fresh.
  // Anything already added is safe with the host; what is on the canvas is not.
  if(FLIP_COMPOSE){
    const t=document.getElementById('leaveSheetTitle'), bd=sheet.querySelector('.leave-body');
    if(t) t.textContent='Switch to ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' Pad?';
    if(bd) bd.textContent='The Pad starts fresh. Anything you haven\u2019t added to your post yet will be lost.';
    go.textContent='Switch';
  }
  padBtn.addEventListener('click',(e)=>{
    if(released) return;
    // A SECOND TAP WHILE THE FIRST IS WAITING must not start a second decision:
    // the poll below can still resolve to leave(), and it would then navigate
    // out from under the sheet this tap opened.
    if(waiting){ e.preventDefault(); e.stopPropagation(); return; }
    // ...unless this page keeps it (lib/composekeep.js, the Pad's rule too):
    // it waits for Flip to come back, so nothing is asked.
    if(FLIP_COMPOSE ? nothingToShare() || (window.SkriblKeep && window.SkriblKeep.flush()) : !mediaBytesAtRisk()) return;
    e.preventDefault(); e.stopPropagation();
    closeMenu();   // the row lives in the ⋯ menu; the confirm must not stack on it
    if(inFlight() && !waiting){
      waiting=true; const started=Date.now();
      const poll=()=>{
        if(!inFlight() && _mediaSpillState==='durable'){ waiting=false; leave(); return; }
        if(!inFlight() || Date.now()-started>GUARD_WAIT_MS){ waiting=false; open(); return; }
        setTimeout(poll,50); };
      poll(); return;
    }
    open();
  });
  cancel.addEventListener('click', close);
  go.addEventListener('click', leave);
  sheet.addEventListener('keydown',(e)=>{ if(e.key==='Escape'){ e.stopPropagation(); close(); } });
})();

/* ---- kept while it is drawn, over a host's page (lib/composekeep.js) ----
   Loaded in compose mode alone, and the Pad's rule (editor_draft.js): written
   as the autosave writes it, packed past SkriblPointPack.FROM points, and laid in as a
   host lays one in (applyFlipDraftObject). While drawing back the picture and
   the song under it are hers, laid again with her pages (dbConform), so his
   are never kept as his. */
if(window.SkriblKeep) window.SkriblKeep.attach({
  editor: 'flip',
  empty: () => !frames.some(f => f.strokes && f.strokes.length) && (!!_db || (frames.length === 1 && !bgImage && !musicData)) && !wordsWaiting() && !bloob.kept(),
  busy: flipMediaBusy,
  first: () => {
    const lines = [];
    for(const f of frames){ if(lines.length > 23) break; for(const q of f.strokes) if(q.start && lines.push(q) > 23) break; }
    return { at: (flipTakes[0] || {}).at, n: frames.reduce((n, f) => n + f.strokeGroups.length, 0), lines, bloob: bloob.kept(), told: bloob.told() };
  },
  shape: () => CW + 'x' + CH + 'x' + frames.length,
  text: () => JSON.stringify(serializeFlip({ media: false, recipes: true, pack: true })),
  media: () => ({ photo: (!_db && bgImage) || null, music: (!_db && musicData) || null,
                  wrap: window.SkriblWrapPaper ? window.SkriblWrapPaper.whole() : null }),
  /* ANOTHER TAB'S, WAITING FOR THE SAME DOOR, offered as Flip's own page
     offers one (lib/composekeep.js offer; lib/othertab.js keepLater). */
  later: (text, media, at) => {
    let d; try{ d = keptAsFlip(text, media); d.toldWas = undefined; }catch(e){ console.error('[skribl] a waiting animation could not be read:', e); return false; }
    return window.SkriblOtherTab.keepLater('flip', d, at, d.text, chip);
  },
  keepShown: () => window.SkriblOtherTab.keepShown(),
  fresh: () => window.SkriblOtherTab.wordsAway(),
  note: (words) => chip(words),
  lay: (text, media) => { const d = keptAsFlip(text, media); applyFlipDraftObject(Object.assign(d, bloob.over(d))); }
});
function keptAsFlip(text, media){
  const d = unpackFrames(JSON.parse(text));
  d.bgImage = media.photo; d.music = media.music;
  if(media.wrap) d.wrap = Object.assign({}, d.wrap, { paper: JSON.parse(media.wrap) });
  return d;
}

/* ---- boot ---- */
const restored = tryRestore();
// A shape noted with no Flip to bring back (one left behind) is dropped, so the
// next open lays out a new Flip's shape. A post box keeps no draft, and leaves
// the author's note alone.
if (!restored && !FLIP_NO_DRAFT && shapeNote) shapeNote.note('flip', null);
// No draft to come back to is a new Flip: it starts on the theme's ground,
// Paper in the light theme (lib/canvasground.js), as the Pad's does. A
// restored draft brought its own, and is never moved by the theme.
if(!restored && window.SkriblCanvasGround) bgColor = window.SkriblCanvasGround.open();
onionEl.classList.toggle('active', onion); onionEl.setAttribute('aria-checked', String(onion));
if(onionGroup){ onionGroup.hidden=false; const _r=document.getElementById('tuneOnionRow'); if(_r) _r.classList.toggle('muted', !onion); }
syncCanvasSeg();
// The strip first: it is 25px tall until buildStrip() fills it, and the stage's
// height is what sizeStage() says rather than what flex hands it. The best-fit
// pick below reads the stage, so it must be the real one.
buildStrip(); sizeStage(); render(); sizeFill(); setBg(bgColor);
// The page tools glide when a page is added or the last but one taken away,
// not as Flip opens (flip.css, THE PAGE TOOLS WAIT FOR A SECOND PAGE).
requestAnimationFrame(() => requestAnimationFrame(() => document.body.classList.add('tools-glide')));
updateFlipEmptyHint();
// Yank the whisper the moment a stroke starts, so it is not sitting under it.
// Not while the eyedropper's lens is out: a press then aims the lens and draws
// nothing, and the words, stepped back for the lens (styles.css, THE LENS SEES
// THE DRAWING), come back when the pick ends, as the Pad's do. Yanked, they
// stayed gone over an empty page until something was drawn.
pad.addEventListener('pointerdown', () => {
  if (picking) return;
  const _eh = document.getElementById('flipEmptyHint');
  if (_eh) _eh.classList.add('hidden');
  // And the intro toast: a person who has started drawing has answered "New
  // here?". Key-scoped, so a hint ABOUT the canvas survives the press.
  if (window.SkriblHints) window.SkriblHints.hide('flip-intro');
}, { passive: true });
// ...and asked again as the finger lifts: Select, Smudge and the others with
// nothing to work on drew nothing, and the page is as empty as it was. (After
// the press's own listeners, which lay what it did draw.)
['pointerup', 'pointercancel'].forEach(k => window.addEventListener(k, () => setTimeout(() => {
  if (!document.body.classList.contains('stroking')) updateFlipEmptyHint();
}, 0), { passive: true }));
// A fresh document (nothing restored) starts on the preset that displays
// LARGEST in this device's stage — portrait phones get 9:16 instead of a 4:3
// letterbox floating in dead space; same rule as Pad's resizeCanvas(). Silent:
// sizing an empty page is not a draft worth claiming the autosave slot for.
// Measured AFTER sizeStage() above so the stage height is real, with the same
// 24/6px margins fitPad() reserves.
if(!restored && window.SkriblCanvasSizes && window.SkriblCanvasSizes.bestFor){
  const _st = document.querySelector('.flip-stage');
  if(_st && _st.clientWidth > 50 && _st.clientHeight > 50){
    const _avail = stageAvail(_st);
    // Against the column, not the page the stage may reach across
    // (lib/chromefit.js): a new document starts in the shape it always did.
    const _cs = getComputedStyle(_st);
    const _colW = (window.SkriblChromeFit && window.SkriblChromeFit.columnWidth)
      ? window.SkriblChromeFit.columnWidth(_st) - parseFloat(_cs.paddingLeft) - parseFloat(_cs.paddingRight) : _avail.w;
    // ...but a touch screen held upright starts square whenever the square
    // fits the whole stage, which already reaches (sizeStage, above): the
    // Pad's rule (lib/chromefit.js startShape; the owner: "do Flip on the
    // 12.9 too", where Flip started tall, 554px wide, and now fills 1000).
    // ...or, over a host's page, in the shape of the drawing on its way in
    // (lib/chromefit.js coming), as _skribl_fit_early.html has laid it out.
    const _best = (window.SkriblChromeFit && window.SkriblChromeFit.coming && FLIP_COMPOSE && window.SkriblChromeFit.coming())
      || (window.SkriblChromeFit && window.SkriblChromeFit.startShape
      && window.SkriblChromeFit.startShape(Math.min(_avail.w, _colW), _avail.w, _avail.h))
      || window.SkriblCanvasSizes.bestFor(Math.min(_avail.w, _colW), _avail.h);
    if(applyCanvasSize(_best.w, _best.h, {silent:true})){
      sizeStage(); buildStrip(); render(); syncCanvasSeg();
    }
  }
}
// A restored draft reopens on the page it was left on, so the strip must start
// there too. Not smooth: on boot an animated scroll from page 1 to page 62 is a
// second of the strip flying past for no reason. rAF because buildStrip() has
// only just inserted the tiles and their widths are not laid out yet.
requestAnimationFrame(()=>scrollStripToActive(false, true));
// Intro toast (v204) — replaces the crammed .flip-hint footer that forced the
// page to scroll on load. Shown once ever via SkriblHints (honours the Tips
// toggle, persists 'seen', fails quiet), dismissable by click.
if (window.SkriblHints) {
  // Short, timed toast + a tap-through to the full guide (v206). The long
  // v205 panel tried to explain everything inline and got in the way; this
  // says the one essential thing and offers the rest one tap away.
  // Asked for: just the link, no explanatory sentence — the guide is one tap away.
  window.SkriblHints.show('flip-intro',
    'New here?',
    { anchor: 'top-right',
      action: { label: (window.SKRIBL_WORDS || {}).how || 'How it works', onClick: function () { if (typeof openHelpDrawer === 'function') openHelpDrawer(); } } });
}
loadBgImageObj(()=>{ applyBg(); render(); });   // re-hydrate a restored background image
ensureAudio(); syncMediaUI();
if (musicData) { decodeForWaveform(); if (typeof setCrossfadeUI==='function') setCrossfadeUI(); }
// Re-add buttons reopen the same file pickers; dismiss forgets the saved settings.
// Wired here (end of script) so every element const above is initialised, and
// null-guarded so a surface without the cards can't abort the script.
{ const bind=(id,fn)=>{ const el=document.getElementById(id); if(el) el.addEventListener('click',fn); };
  bind('musicPendingBtn', ()=>musicInput.click());
  bind('photoPendingBtn', ()=>imageInput.click());
  bind('musicPendingDismiss', ()=>{ pendingMusicMeta=null; refreshPendingCards(); scheduleSave(); });
  bind('photoPendingDismiss', ()=>{ pendingPhotoMeta=null; refreshPendingCards(); scheduleSave(); }); }
refreshPendingCards();

// ANOTHER TAB'S DRAWING IS WAITING (lib/othertab.js, T1), offered as the
// Pad's is. A Flip autosave is already a Flip draft, so "Keep for later"
// files it as it is; one with a photo or a song stays waiting (`later`, below).
// "Open it" keeps the animation on screen in Drafts as Save draft would (D2),
// and "Draft restored" is the offer's to say, once no question is showing.
// A draft on its way from the Library (?draft=) says nothing of the autosave,
// as the Pad's does: the question about it may be showing (lib/savedrafts.js).
const draftAsked = /[?&]draft=/.test(location.search);
// This page's flip as a waiting copy holds it, or null with nothing on it: its photo, its song and its paper named by
// their keys, as a save names them, one the store still owes it too.
const shownNow = () => (nothingToShare() && !musicData && !bgImage && !wordsWaiting() && !storeOwes() && !bloob.kept()) ? null : flipCopy();
if(flipSlot) flipSlot.watch(shownNow);
if(flipSlot) flipSlot.offer({
  restored: restored && !draftAsked,
  note: chip,
  current: () => { const d = shownNow(); return d && JSON.stringify(d); },
  // (Not while something of it is still on its way in: it waits whole, naming what the store has: the Pad's, editor_draft.js padStillComing.)
  keep: () => storeOwes() ? false : window.SkriblOtherTab.keepShown(),
  fresh: () => window.SkriblOtherTab.wordsAway(),
  later: (text, at) => {
    let d; try{ d = unpackFrames(JSON.parse(text)); }catch(e){ console.error('[skribl] a waiting animation could not be read:', e); return false; }
    /* ITS PHOTO, ITS SONG AND ITS PAPER, OR IT STAYS WAITING (Dec 25; the Pad's
       rule since the developer audit's sixth, editor_draft.js). A waiting flip's
       copy holds no bytes: it names them, and they are read by those keys and
       filed with it. One from before there were keys names none, and whose the
       bytes in the store are nothing says; so it stays waiting, whole, and Open
       it brings it back as a reload would. So does one whose bytes are not there. */
    const stays = () => { chip('Couldn\u2019t keep it \u2014 it stays waiting'); return false; };
    const paper = d.wrap && d.wrap.paper && d.wrap.paper.left ? d.wrap : null, wants = [];
    if(d.mediaInIdb){
      if(d.photo) wants.push(['flip:photo', d.photo.id, (r) => dataURLOf(r.blob).then((t) => { d.bgImage = t; delete d.photo.id; })]);
      if(d.musicMeta) wants.push(['flip:music', d.musicMeta.id, (r) => dataURLOf(r.blob).then((t) => { d.music = t; delete d.musicMeta.id; })]);
      if(paper) wants.push(['flip:wrap', paper.id, (r) => { const whole = window.SkriblWrapBytes.whole(paper.paper, r.json); if(!whole) throw new Error('no paper'); d.wrap = Object.assign({}, paper, { paper: whole }); delete d.wrap.id; }]);
      if(!wants.length || !flipBytes || wants.some((w) => !w[1])) return stays();
    }
    if(wants.length) return Promise.all(wants.map(([base, id, lay]) => window.SkriblDraftStore.get(flipBytes.key(base, id)).then((r) => { if(!r) throw new Error('nothing under ' + base); return lay(r); })))
      .then(() => { delete d.mediaInIdb; delete d.mediaOmitted; return window.SkriblOtherTab.keepLater('flip', d, at, d.text, chip); },
            (e) => { console.error('[skribl] a waiting animation\u2019s own files could not be read:', e); return stays(); });
    return window.SkriblOtherTab.keepLater('flip', d, at, d.text, chip);
  }
});
else if (restored && !draftAsked) chip('Draft restored');
// A restored animation already near the limit was told so before the reload.
if (restored && _lengthNote) _lengthNote.prime(window.SkriblPointBudget.docShare(frames));
bloob.again(leftOn);   // left on its words, it is come back to there
window.addEventListener('load', ()=>{ sizeStage(); positionToolSlider(); syncSelBar(); });
// What no flip names and nobody holds is taken away a little after the page has opened (lib/othertab.js bytes()).
flipSweepSoon();

// Report sheet — shared via lib/report.js so the two editors collect the same
// context. Null-safe: without the lib the menu item simply does nothing.
if (window.SkriblReport) window.SkriblReport.init();

// Styled tooltips. Native `title` cannot be rounded; this swaps them out.
if (window.SkriblTooltip) window.SkriblTooltip.init();

/* ===================================================================
   v215 — parity block. Every fix in this codebase has to be made twice,
   and most bugs in the v213 session were one surface having a fix the
   other lacked. This is the Flip half.
   =================================================================== */


// The paint-target seg and the drawer's seg pills: lib/painttarget.js.



// THE PEN IS HERE: what was drawn while the page was still bringing it is given to the page now, press by press and at its own
// times (_skribl_early_pen.html, the Pad's and this one's).
if (window.SkriblEarly) window.SkriblEarly();

/* ---------- boot marker: the last statement in this file --------------------
   Its only job is to prove that this file reached its end. flip.js and app.js
   are classic scripts of several thousand lines, and a throw ANYWHERE at top
   level silently abandons every line after it — the page keeps rendering, the
   markup is all there, and some arbitrary suffix of the behaviour is simply
   missing. That failure mode cost four separate debugging rounds in one
   session, every one of them a `let` declared below a function that setTool()
   reaches during init, and every one of them presenting as several unrelated
   features breaking at once.

   verify_boot.py asserts this flag. It is the cheapest possible check for the
   most expensive possible bug, and unlike a page-error listener it also catches
   the case where something swallowed the throw. Keep it last. */
document.documentElement.classList.add('skribl-fit');   // the canvas shows, laid out early or not (_skribl_fit_boot.html)
window.__skriblBoot = Object.assign(window.__skriblBoot || {}, { flip: true });
