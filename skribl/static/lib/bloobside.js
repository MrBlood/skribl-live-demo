/* THE PAPER'S BACK, IN AN EDITOR (FUTURE.md 6az; the owner's idea, Dec 19 and 26, and "Yes to all" to it drawn, Dec 27).
 *
 * A drawing is on one side of its paper and its words, its Bloob, on the other: the same paper, the same shape, the same
 * place. The pill in the bar says which side is up and is the way to the other (lib/sidepill.js): a word of it pressed, or its
 * card pushed, and the paper goes as far as it has been pushed. Turned over, the tools are the words' own. The typing itself is
 * lib/bloob.js; this is what stands round it: the tools and their drawers, Play, the keys and the keyboard. One file for the
 * Pad and Flip; what only an editor knows it hands over (`ed`, below). It comes after the page (_skribl_sides.html).
 *
 * NOTHING LEAVES THE PAPER (the owner's pick of Dec 28, seen working). The words come over the drawing, and the drawing stays under
 * them, pale: one fade, of the words' own paper, which has the drawing on it as it shows through (pale, below). The ground is the
 * same on both, so only the ink is seen to change. (Until then the drawing slid away and the words slid in.)
 *
 * THE DRAWING IS LEFT AS IT IS: its layer stands aside, unseen and out of reach, and nothing here writes a line of it. What
 * is typed is told to the editor (ed.changed), which keeps it with the drawing.
 *
 *   SkriblBloobSide(ed) -> { turn(to), push(to), side(), moving(), put(bloob), words, trail() }
 *     push(to)          a finger has the pill's card: { at(x), go(), back() }, the paper x of the way there, then on, or back as it was; null where it cannot be turned now
 *     ed.frame, layer, bar, stage, dock   the paper's frame, what is drawn on it, and what moves for a keyboard
 *     ed.along          what belongs to the drawing outside its frame (Flip's pages, under it): it fades as the drawing does, and its place stays empty
 *     ed.drawers        the editor's drawers (lib/drawers.js): the words' own three join them;  ed.after  what they stand after
 *     ed.play           { wrap, button, face(on) }  the bar's Play, and how it is made to say Stop;  ed.rate(ms)  how fast to watch
 *     ed.size(), paper(), grain()   the drawing's size, its paper's colour, and its paper's grain (lib/grain.js), or ''
 *     ed.tall()         { least, most, as } while the paper is the words' alone and its height is theirs (lib/bloob.js tallest), or null;  ed.grow(h, smooth, then)  makes it that tall;
 *     ed.pull(h)        ...while a finger has its edge;  ed.grows(as)  which kind of height it is;  ed.sizing()  its edge is on its way;  ed.begins(b, anew)  words come to it
 *     ed.may(to)        whether it can be turned to 'bloob' or 'skribl' now (never from under a line being drawn); a replay ends here, so the drawing is whole
 *     ed.leaves(to)     it is about to go;  ed.turning(to)  it is going, and what the bar shows of a side is the other's from here;  ed.turned(to)  it has landed
 *     ed.ink(c), photo(c)   the drawing's lines and paint, and its photo, on a canvas in the drawing's own units
 *     ed.changed(b)     { v, at, text, look }, or null when there are no words;  ed.rests()  the writing has stopped
 *     ed.full(n)        the paper holds n letters, and what was typed or pasted fills it
 *     ed.hand(back)     Make yours and Edit your hand: go there, to come back to the words; true where it opened over this page (a post's
 *                       editor, which keeps nothing for the trip), and `back` once it has gone
 *     ed.free(target)   a key pressed there is a control's own (a button reached by Tab keeps Space)
 *     ed.places()       the drawing's own tools, first to last: on a phone the words' stand where they do
 *     ed.mist           where lib/inkmist.js is, for the words of an empty one
 * On a paper that opens on its words (_skribl_words_first.html) that side is up already, and is from here on as if it had been turned to.
 */
(function () {
  'use strict';
  var T = window.SkriblText, B = window.SkriblBloob, doc = document;
  var P = window.SkriblSidePill;
  if (!T || !B || !P) return;
  var LOOK = 'skribl.bloob.look', HAND = 'skribl.bloob.hand';

  function el(tag, cls, into, html) { var e = doc.createElement(tag); if (cls) e.className = cls; if (html) e.innerHTML = html; if (into) into.appendChild(e); return e; }
  function icon(d, more) { return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + d + (more || '') + '</svg>'; }
  // (The two letters are Print's own strokes.)
  var AA = '<path d="M1.8 15.4 6.2 3.400 10.400 15.400M3.500 10.950H8.800M13.300 7.900 14.500 7.200 15.600 6.900 16.700 6.800 17.550 7.150 18.250 7.800 18.700 8.700 18.800 10V15.400M18.700 13.900 17.100 15 16.150 15.300 15.100 15.400 14.200 15.150 13.500 14.650 12.950 13.900V12.750L13.350 11.900 14.300 11.150 15.250 10.800 16.400 10.450 17.450 10.250 18.700 10.200"/>';
  var SIZES = '<path d="M1.700 18.200 4.780 9.870 7.660 18.200M2.900 15.120H6.550M10.100 18.200 15.400 3.800 20.400 18.200M12.150 12.860H18.460"/>';
  var LINES = { left: 'M4 6h16M4 10.670h10M4 15.330h16M4 20h10', center: 'M4 6h16M7 10.670h10M4 15.330h16M7 20h10', right: 'M4 6h16M10 10.670h10M4 15.330h16M10 20h10' };
  var SIDES = { left: 'on the left', center: 'in the middle', right: 'on the right' };
  var UNDO = icon('<path d="M9 14L4 9l5-5"/><path d="M4 9h10a6 6 0 0 1 0 12h-1"/>'), REDO = icon('<path d="M15 14l5-5-5-5"/><path d="M20 9H10a6 6 0 0 0 0 12h1"/>');
  // A paper of the words' own: as tall as they are, or one of the shapes the Pad has, each a share of its width.
  var SHAPES = [['As you write', 0], ['16:9', 9 / 16, 32, 18], ['4:3', 3 / 4, 30, 22.5], ['1:1', 1, 26, 26], ['9:16', 16 / 9, 18, 32]];
  var WRITES = '<svg aria-hidden="true" viewBox="0 0 34 34" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 20V9a4 4 0 0 1 4-4h14a4 4 0 0 1 4 4v11M11 12h12M11 17h8M6 24.500h22M17 26v5.500M14.500 29.200 17 31.700l2.500-2.500"/></svg>';
  var GRIP = function (name) { return '<div class="drawer-detent-handle" role="button" tabindex="0" aria-label="Close ' + name + '"><div class="drawer-detent-pill"></div></div>'; };
  function dial(id, name, min, max, hint) {
    return '<div class="tx-dials"><div class="tx-row"><span class="tx-k tx-k2"><label for="' + id + '">' + name + '</label>' + (hint ? '<span class="tx-hint" id="' + id + 'Hint">' + hint + '</span>' : '') + '</span>' +
      '<span class="tx-ctl"><input type="range" class="slider" id="' + id + '" min="' + min + '" max="' + max + '" step="1"' + (hint ? ' aria-describedby="' + id + 'Hint"' : '') + '></span><output class="tx-val" id="' + id + 'Out" for="' + id + '"></output></div></div>';
  }
  function tile(k, name, id) {
    return '<button type="button" class="dp-tile" data-dp="' + k + '" aria-expanded="false" aria-controls="' + id + 'Panel"><canvas class="dp-art tx-art" data-art="' + k + '" aria-hidden="true"></canvas><span class="dp-k">' + name + '</span> <span class="dp-v" id="' + id + 'Tile"></span></button>';
  }

  window.SkriblBloobSide = function (ed) {
    var side = 0, want = 0, busy = false, body = doc.body, still = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
    var small = window.matchMedia('(max-width: 640px)'), hands = window.matchMedia('(hover: none)');
    function $(id) { return doc.getElementById(id); }

    /* ---- The paper ----
     * A PAPER THAT OPENS ON ITS WORDS has all it starts with in the page (_skribl_words_first.html), and this takes it up as it is (`first`). */
    var paper = $('bloobPaper'), first = !!paper;
    if (!first) { paper = el('div', 'bl-paper'); paper.id = 'bloobPaper'; paper.hidden = true; }
    var grain = paper.querySelector('.bl-grain') || el('canvas', 'bl-grain', paper), under = paper.querySelector('.bl-under-ink') || el('canvas', 'bl-under-ink', paper);
    [grain, under].forEach(function (c) { c.setAttribute('aria-hidden', 'true'); });
    if (!first) ed.frame.appendChild(paper);
    // What is pressed here is the words': the frame's own handlers (the eraser's ring, a pinch) never hear of it.
    ['pointerdown', 'pointermove', 'pointerup', 'pointercancel', 'mousedown', 'mousemove', 'mouseup', 'touchstart', 'touchmove', 'touchend', 'touchcancel', 'click', 'dblclick', 'wheel'].forEach(function (k) {
      paper.addEventListener(k, function (e) { e.stopPropagation(); }, { passive: true });
    });

    /* ---- The tools: in the bar's place, under their names where there is room ---- */
    var dock = $('bloobDock') || el('div', 'bl-dock', null,
      '<button type="button" class="bl-tool" id="blStyleBtn" aria-label="Style" title="Style, thickness and speed">' + icon(AA, '<path class="bl-wave" d="M2.500 20c2.200-1.900 4.400-1.900 6.600 0s4.400 1.900 6.600 0 2.700-1.500 3.800-1.200"/>') + '<span class="tool-btn-label">Style</span></button>' +
      '<button type="button" class="bl-tool" id="blSizeBtn" aria-label="Size" title="How big the words are">' + icon(SIZES) + '<span class="tool-btn-label">Size</span></button>' +
      '<button type="button" class="bl-tool" id="blLineBtn" title="Which side the lines stand on">' + icon('<path id="blLines"/>') + '<span class="tool-btn-label">Line up</span></button>' +
      '<button type="button" class="bl-tool undo-btn bl-do" id="blUndoBtn" aria-label="Undo" title="Undo">' + UNDO + '</button><button type="button" class="bl-tool undo-btn" id="blRedoBtn" aria-label="Redo" title="Redo">' + REDO + '</button>' +
      '<button type="button" class="bl-tool bl-do" id="blInkBtn" aria-label="Ink" title="The color of the words"><svg aria-hidden="true" viewBox="0 0 24 24"><path class="bl-drop" d="M12 2.800C12 2.800 5.300 10.700 5.300 15A6.700 6.700 0 0 0 18.700 15C18.700 10.700 12 2.800 12 2.800Z"/></svg></button>');
    dock.id = 'bloobDock'; dock.setAttribute('role', 'group'); dock.setAttribute('aria-label', 'Tools for your words');
    if (!first) { dock.inert = true; ed.dock.appendChild(dock); }
    function drawer(id, name, html) {
      var d = el('div', 'tab-panel tx-drawer bl-drawer', null, GRIP(name) + html);
      d.id = id; d.setAttribute('role', 'region'); d.setAttribute('aria-label', name + ' of your words'); d.hidden = true;
      (ed.after || ed.dock).parentNode.insertBefore(d, (ed.after || ed.dock).nextSibling);
      return d;
    }
    var inkBox = drawer('blInk', 'Ink', '<div class="tx-row"><span class="tx-k" id="blInkLabel">Ink</span><button type="button" class="tx-auto" id="blInkAuto">Auto</button></div>' +
      '<div class="color-group tx-inks" id="blInks" role="group" aria-labelledby="blInkLabel"><span class="color-custom-wrap" title="Custom color"><span class="color-dot color-custom" id="blInkDot"></span><input type="color" id="blInkPick" value="#1f1b2e" aria-label="Custom ink"></span></div>');
    var sizeBox = drawer('blSize', 'Size', dial('blSizeBar', 'Size', 25, 200) + (ed.tall ? '<div class="bl-sizes" id="blSizes" hidden><span class="tx-k" id="blSizesLabel">Paper</span><div class="bl-shapes" role="group" aria-labelledby="blSizesLabel">' +
      SHAPES.map(function (q) { return '<button type="button" class="bl-shape" data-tall="' + q[1] + '" aria-pressed="false">' + (q[1] ? '<i style="width:' + q[2] + 'px;height:' + q[3] + 'px"></i>' : WRITES) + '<span>' + q[0] + '</span></button>'; }).join('') + '</div></div>' : ''));
    var styleBox = drawer('blStyle', 'Style', '<span class="tx-k" id="blStyleLabel">Style</span><div class="tx-styles" id="blStyles" role="group" aria-labelledby="blStyleLabel">' +
      ['yours', 'skribl', 'blooby', 'print', 'script'].map(function (s) { return '<button type="button" class="tx-style" data-style="' + s + '">' + s.charAt(0).toUpperCase() + s.slice(1) + '</button>'; }).join('') + '</div>' +
      '<div class="tx-under" id="blUnder" hidden><span class="tx-note" id="blNote"></span><button type="button" class="tx-link" id="blEdit">Edit your hand</button></div>' +
      '<div class="dp tx-tiles bl-tiles" id="blTiles"><div class="dp-tiles" role="group" aria-label="Thickness and speed">' + tile('weight', 'Thickness', 'blWeight') + tile('speed', 'Speed', 'blSpeed') + '</div>' +
      '<div class="dp-panel" id="blWeightPanel" data-dp="weight" hidden>' + dial('blWeight', 'Thickness', T.WEIGHT_RANGE[0], T.WEIGHT_RANGE[1]) + '</div>' +
      '<div class="dp-panel" id="blSpeedPanel" data-dp="speed" hidden>' + dial('blSpeed', 'Speed', 0, T.SPEEDS.length - 1, '1× is your own speed') + '</div></div>');
    var boxes = { blstyle: [styleBox, 'blStyleBtn'], blsize: [sizeBox, 'blSizeBtn'], blink: [inkBox, 'blInkBtn'] };
    var time = el('span', 'duration-badge bl-time', ed.play.wrap);

    /* ---- The words ---- */
    var born = 0, trail = [], began = performance.now();
    function note(w) {      // what the keyboard and the paper did, for Report a problem: never the words
      if (trail.length && trail[trail.length - 1].replace(/^\+\d+ms /, '') === w) return;
      trail.push('+' + Math.round(performance.now() - began) + 'ms ' + w);
      if (trail.length > 60) trail.shift();
    }
    function changed(why) {
      var b = words.get(), any = !!b.text.trim();
      if (any) born = born || Date.now();
      b.look.size = said(b.look.size, 1);
      ed.changed(any ? { v: 1, at: born, text: b.text, look: b.look } : null);
      if (why === 'look') keepLook();
      sync();
    }
    // (A letter's size is a share of the paper's shorter side wherever it is kept. Where that is a height that moves, it is held here by the width's own measure: ed.size share.)
    function said(size, out) { var s = ed.size(), by = s.share ? s.share / Math.min(s.width, s.height) : 1; return out ? +(size * by).toFixed(6) : size / by; }
    var words = B.mount(paper, {
      size: ed.size, tall: ed.tall, grow: function (h, smooth) { ed.grow(h, smooth, lay); taller(); }, sized: ed.tall && function (to) { return to ? resize(to.h, to.as) : { h: ed.size().height, as: ed.grows() }; }, paper: ed.paper, load: load, rim: function () { return look.rim(); }, changed: changed, mist: ed.mist,
      full: function (n) { if (ed.full) ed.full(n); },
      played: function (on) { ed.play.face(on); body.classList.toggle('bl-playing', on); }
    });
    var field = words.field;
    /* A NEW ONE BEGINS AS THE LAST ONE LOOKED, its ink and its side apart: those are chosen for a paper and for words. */
    function keepLook() {
      var l = words.look();
      try { localStorage.setItem(LOOK, JSON.stringify({ style: l.style, size: l.size, weight: l.weight, speed: l.speed, his: l.his, rim: l.rim })); } catch (e) { /* the next one begins plain */ }
    }
    function newLook() {
      var l = null;
      try { l = JSON.parse(localStorage.getItem(LOOK)); } catch (e) { /* plain */ }
      // (Four times the hand's own pace: a verse in a quarter of a minute, as it was agreed drawn. At the hand's own a song would take a quarter of an hour.)
      l = l && typeof l === 'object' ? l : { style: T.handCount() ? 'yours' : 'skribl', speed: 8 };
      return sound(l);
    }
    // A look from a file, a draft or this browser is held to what the drawers can say, so nothing in one can stop the paper.
    function sound(l) {
      var o = Object.assign({}, l), hex = /^#[0-9a-f]{6}$/i, S = T.SPEEDS.length;
      if (T.STYLES.indexOf(o.style) < 0) o.style = 'skribl';
      o.size = +o.size > 0 ? T.shareOf(+o.size) : 0.05;
      o.weight = T.weightOf(+o.weight || 4);
      o.speed = o.speed >= 0 && o.speed < S ? o.speed | 0 : 4;
      o.ink = hex.test(o.ink) ? o.ink : null;
      if (!LINES[o.align]) o.align = 'left';
      ['his', 'rim'].forEach(function (k) { var q = o[k] || {}; o[k] = { line: q.line > 0 ? Math.min(60, +q.line) : null, edge: hex.test(q.edge) ? q.edge : null }; });
      return o;
    }
    function put(b, anew) {
      if (ed.begins) ed.begins(b, anew);
      var soon = window.SkriblEarlyWords ? window.SkriblEarlyWords() : '', done;      // (typed before this was here: it is theirs, and is kept from now on)
      born = b && +b.at || 0;
      done = words.put(b ? { text: String(b.text) + (soon && '\n' + soon), look: sound(Object.assign({}, b.look, { size: said(b.look && b.look.size || .05) })) } : { text: soon, look: newLook() }).then(sync);
      if (soon) changed('words');
      return done;
    }

    /* ---- What the drawers say of them ---- */
    // Blooby's letters are the words' own copy, since his outline is theirs and not Text's.
    var files = {}, his = null;
    function load(st) {
      if (files[st]) return Promise.resolve(files[st]);
      if (st !== 'blooby') return T.load(st).then(function (f) { if (f && st !== 'yours') files[st] = f; return f; });
      his = his || fetch(T.urlOf(st)).then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); }).then(function (d) { return (files[st] = look.font(d)); });
      return his.catch(function () { his = null; return null; });
    }
    function styleNow() { var s = words.look().style; return s === 'yours' && !T.handCount() ? 'skribl' : s; }
    function own() { var f = files[styleNow()]; return f && f.weight ? f : null; }
    function thickness() { var f = own(); return f ? f.weight() : words.look().weight; }
    var tiles = T.tileSet(function () { return { tiles: $('blTiles'), sheet: styleBox }; });
    var ELS = { tiles: $('blTiles'), styles: $('blStyles'), sheet: styleBox, place: { hidden: true, style: {} }, under: $('blUnder'), note: $('blNote'), hint: $('blSpeedHint') };
    var look = window.SkriblTextLook({ id: 'blo', state: words.look(), files: files, els: function () { return ELS; },
      editor: function () { return { pen: function () { return { color: words.ink(), size: thickness() }; }, paper: ed.paper, logical: ed.size, dock: function () { return ed.dock; } }; },
      styleNow: styleNow, readHand: T.readHand, thickness: thickness, makePlan: T.makePlan, undelta: T.undelta, printed: T.printed, weightOf: T.weightOf,
      keepPrefs: function () { words.touched('outline'); }, refresh: function () {}, still: function () { return still.matches; }, tile: tiles.now,
      SIZE_MIN: T.SIZE_RANGE[0], SIZE_MAX: T.SIZE_RANGE[1], SPEEDS: T.SPEEDS });

    function sync() {
      var l = words.look(), can = words.can(), any = !!field.value.trim(), s = ed.size(), px = Math.round(l.size * (s.share || Math.min(s.width, s.height))), w = thickness();
      $('blUndoBtn').disabled = !can.undo; $('blRedoBtn').disabled = !can.redo;
      $('blLines').setAttribute('d', LINES[l.align]);
      $('blLineBtn').setAttribute('aria-label', 'Line up, ' + SIDES[l.align]);
      dock.style.setProperty('--bl-ink', words.ink());
      body.classList.toggle('bl-words', any);
      clearTimeout(sync.t);
      sync.t = setTimeout(function () { var t = Math.round(words.length() / 1000); time.textContent = Math.floor(t / 60) + ':' + ('0' + t % 60).slice(-2); }, any ? 260 : 0);
      if (!styleBox.hidden) {
        T.hands(ELS, T.chips(ELS.styles, styleNow(), files), styleNow());
        var f = own(), bar = $('blWeight');
        bar.max = String(f ? f.most() : T.WEIGHT_RANGE[1]); bar.value = String(w); bar.setAttribute('aria-valuetext', w + ' pixels');
        $('blWeightOut').textContent = $('blWeightTile').textContent = w + 'px';
        $('blSpeed').value = String(l.speed); $('blSpeed').setAttribute('aria-valuetext', T.SPEED_TEXT[l.speed]);
        $('blSpeedTile').textContent = T.SPEED_TEXT[l.speed];
        $('blSpeedOut').textContent = T.SPEED_TEXT[l.speed] + (any ? ' · ' + T.seconds(words.length()) : '');
        look.sync(); look.paint();
      }
      tallNow();
      if (!sizeBox.hidden) { $('blSizeBar').value = String(Math.round(l.size * 1000)); $('blSizeBar').setAttribute('aria-valuetext', px + ' pixels tall'); $('blSizeBarOut').textContent = px + 'px'; }
      if (!inkBox.hidden) {
        var ink = (l.ink || '').toLowerCase(), known = false;
        $('blInkAuto').setAttribute('aria-pressed', String(!ink));
        [].forEach.call(inkBox.querySelectorAll('.color-dot[data-color]'), function (b) { var on = b.dataset.color.toLowerCase() === ink; known = known || on; b.classList.toggle('active', on); b.setAttribute('aria-pressed', String(on)); });
        $('blInkDot').classList.toggle('active', !!ink && !known);
        $('blInkPick').value = ink || words.ink();
      }
    }
    // Everything a drawer changes goes through here: the words are written again as they are, on the paper.
    function wear(more, run) { words.look(more, run).then(sync); }

    /* ---- What a press does ---- */
    function open(name) { if (small.matches && doc.activeElement === field) field.blur(); ed.drawers.open(ed.drawers.isOpen(name) ? null : name); }
    var press = {
      blStyleBtn: function () { open('blstyle'); }, blSizeBtn: function () { open('blsize'); }, blInkBtn: function () { open('blink'); },
      // One press, the next way: the button shows which, and the lines go there.
      blLineBtn: function () { var a = words.look().align; wear({ align: a === 'left' ? 'center' : a === 'center' ? 'right' : 'left' }); },
      blUndoBtn: function () { words.undo(); sync(); }, blRedoBtn: function () { words.redo(); sync(); },
      blInkAuto: function () { wear({ ink: null }); }, blEdit: toHand
    };
    // Back from Your hand: in Yours, once there is one, since that is what was just being made (as Text does).
    function fromHand() {
      var back = '';
      try { back = sessionStorage.getItem(HAND); if (back === 'back') sessionStorage.removeItem(HAND); } catch (e) { return; }
      if (back === 'back' && T.handCount() && words.look().style !== 'yours') wear({ style: 'yours' });
    }
    function toHand() {
      ed.drawers.open(null);
      try { sessionStorage.setItem(HAND, '1'); } catch (e) { /* it comes back to the drawing */ }
      if (!ed.hand(function () { if (T.handCount()) wear({ style: 'yours' }); else sync(); })) return;
      try { sessionStorage.removeItem(HAND); } catch (e) { /* nothing was left */ }
    }
    [dock, styleBox, sizeBox, inkBox].forEach(function (box) {
      // A press on a tool keeps the caret, and so a phone's keyboard, where they are.
      box.addEventListener('mousedown', function (e) { if (doc.activeElement === field && !/^(INPUT|SELECT)$/.test(e.target.tagName)) e.preventDefault(); });
      box.addEventListener('click', function (e) {
        var b = e.target.closest('button');
        if (!b) return;
        if (press[b.id]) return press[b.id]();
        if (b.classList.contains('dp-tile')) { tiles.show(b.getAttribute('data-dp')); return look.paint(); }
        if (b.hasAttribute('data-tall')) return shape(+b.getAttribute('data-tall'));
        if (b.hasAttribute('data-style')) { var st = b.getAttribute('data-style'); if (st === 'yours' && !T.handCount()) toHand(); else wear({ style: st }); }
      });
    });
    $('blSizeBar').addEventListener('input', function () { wear({ size: T.shareOf(+this.value / 1000) }, 'size'); });
    $('blWeight').addEventListener('input', function () { var f = own(), w = T.weightOf(+this.value); if (f) { f.weight(w); words.touched('weight').then(sync); } else wear({ weight: w }, 'weight'); });
    $('blSpeed').addEventListener('input', function () { wear({ speed: +this.value | 0 }, 'speed'); });
    $('blInkPick').addEventListener('input', function () { wear({ ink: this.value }, 'ink'); });
    if (window.SkriblFlower) window.SkriblFlower.dress(inkBox.parentNode);      // (its rainbow opens as the pen's does; not here yet, that file sees to it as it comes)
    if (window.addSliderNudgers) [['blSizeBar', 5], ['blWeight', 1], ['blSpeed', 1]].forEach(function (q) { window.addSliderNudgers($(q[0]), { step: q[1] }); });
    if (window.SkriblPalette) window.SkriblPalette.mount($('blInks'), { onPick: function (hex) { wear({ ink: hex }); } });

    /* ---- THE PAPER'S SIZE ---- (the owner's "canvas size should be pickable or expandable too", and their yes to how it was drawn, Dec 31; FUTURE.md 6az)
     * While the paper is the words' alone (ed.tall) its lower edge has the grip the drawers have: pulled down it has more room, even while somebody writes, and it rests a
     * moment at each shape the Pad has, whose name stands over the finger. The same shapes are in Size, with the paper that is as tall as its words, which is how it
     * begins. Never pulled shorter than what is written on it. A height of no name is the least it is from then on, and it goes on growing; a shape is that shape, and
     * more words than it holds scroll. Each is a step of Undo. */
    var grip = null, name = null;
    function resize(h, as) { ed.grows(as); ed.grow(h, true, lay); taller(); }
    // (A phone's tools and its keys, or a drawer in their place, stand by how tall the paper is: asked again once the words are laid out on it.)
    function taller() { Promise.resolve().then(function () { if (room) room.go('taller'); }); }
    function shapeOf(h, w) { return SHAPES.filter(function (q) { return q[1] && Math.abs(Math.round(w * q[1]) - h) < 2; })[0]; }
    // (As a step of its own, the paper before it and the paper after.)
    function shape(by) { var w = ed.size().width; words.sized(function () { if (by) resize(Math.round(w * by), 0); else ed.grows(1); }).then(sync); }
    function tallNow() {
      var t = ed.tall && ed.tall(), s = ed.size(), at = t && ed.grows() !== 1 ? shapeOf(s.height, s.width) : null;
      if (!ed.tall) return;
      if (!grip && (t || paper.querySelector('.bl-edge'))) make();
      if (grip) grip.hidden = !t;
      $('blSizes').hidden = !t;
      sizeBox.querySelector('label').textContent = t ? 'Letters' : 'Size';
      if (!t) return;
      [].forEach.call(sizeBox.querySelectorAll('.bl-shape'), function (b) { var on = b.getAttribute('data-tall') === '0' ? ed.grows() === 1 : !!at && +b.getAttribute('data-tall') === at[1]; b.setAttribute('aria-pressed', String(on)); });
      grip.setAttribute('aria-valuemin', Math.round(100 * words.needs() / s.width)); grip.setAttribute('aria-valuemax', Math.round(100 * t.most / s.width)); grip.setAttribute('aria-valuenow', Math.round(100 * s.height / s.width));
      grip.setAttribute('aria-valuetext', ed.grows() === 1 ? 'As tall as your words' : at ? at[0] : 'Taller than your words');
    }
    function make() {
      var had = null, held = null;
      // (In the page already, on a paper that opened on its words.)
      grip = paper.querySelector('.bl-edge') || el('div', 'bl-edge', paper);
      [['role', 'slider'], ['tabindex', '0'], ['aria-label', 'How tall the paper is'], ['aria-orientation', 'vertical']].forEach(function (a) { grip.setAttribute(a[0], a[1]); });
      name = paper.querySelector('.bl-says') || el('span', 'bl-says', paper); name.setAttribute('aria-hidden', 'true');
      grip.addEventListener('pointerdown', function (e) {
        var t = ed.tall(), s = ed.size();
        if (!t || !e.isPrimary || e.button) return;
        e.preventDefault();
        try { grip.setPointerCapture(e.pointerId); } catch (x) { /* it is followed all the same while it is on the edge */ }
        // (A phone's keys go: what is pulled out is under them, and the paper stands where it did. With keys of its own somebody goes on writing.)
        if (hands.matches) field.blur();
        ed.drawers.open(null);
        had = words.state(); held = { y: e.clientY, h: s.height, w: s.width, k: ed.frame.clientWidth / s.width, least: Math.min(words.needs(), t.most), most: t.most, to: s.height, at: null };
        grip.classList.add('on');
      });
      grip.addEventListener('pointermove', function (e) {
        if (!held || !e.isPrimary) return;
        var h = Math.max(held.least, Math.min(held.most, held.h + (e.clientY - held.y) / held.k)), at = null;
        SHAPES.forEach(function (q) { var to = Math.round(held.w * q[1]); if (q[1] && to >= held.least && to - held.most < 8 && Math.abs(to - h) * held.k < 10) at = q; });
        held.at = at; held.to = at ? Math.round(held.w * at[1]) : Math.round(h);
        ed.pull(held.to); words.fit();
        if (at) name.textContent = at[0];
        name.classList.toggle('on', !!at);
      });
      function done(e) {
        if (!held) return;
        var was = held; held = null;
        grip.classList.remove('on'); name.classList.remove('on');
        if (e.type === 'pointercancel' || was.to === was.h) { ed.grow(was.h, false, lay); return sync(); }
        words.sized(function () { ed.grows(was.at ? 0 : was.to); ed.grow(was.to, false, lay); }, had).then(sync);
      }
      ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (k) { grip.addEventListener(k, done); });
      // By its own keys: a step, a longer one, as tall as the words, and as tall as it goes.
      grip.addEventListener('keydown', function (e) {
        var t = ed.tall(), s = ed.size(), by = { ArrowDown: 12, ArrowUp: -12, PageDown: 80, PageUp: -80 }[e.key], h;
        if (!t || !by && e.key !== 'Home' && e.key !== 'End') return;
        e.preventDefault(); e.stopPropagation();
        if (e.key === 'Home') return shape(0);
        h = Math.min(t.most, Math.max(words.needs(), by ? s.height + by : t.most));
        words.sized(function () { resize(Math.round(h), shapeOf(Math.round(h), s.width) ? 0 : Math.round(h)); }, null, 'paper').then(sync);
      });
    }

    /* ---- The drawers: among the editor's own, one open at a time. On a phone, in the keyboard's place ---- */
    var room = null;
    function tray() {      // a phone's open drawer of the words', or null
      if (!small.matches || side !== 1) return null;
      for (var k in boxes) if (!boxes[k][0].hidden) return boxes[k][0];
      return null;
    }
    Object.keys(boxes).forEach(function (k) {
      var d = boxes[k][0];
      ed.drawers.add(k, { panel: d, button: $(boxes[k][1]), openClass: 'on', aria: true,
        onOpen: function () { d.classList.add('open'); tiles.show(null, true); ['skribl', 'print', 'script', 'blooby'].forEach(function (st) { load(st).then(function () { if (!styleBox.hidden) sync(); }); }); sync(); moved(d, true); },
        onClose: function () { d.classList.remove('open'); moved(d, false); } });
      if (window.SkriblDrawerDetent) window.SkriblDrawerDetent.attach(d, { close: function () { ed.drawers.open(null); }, dock: ed.dock });
      if (window.ResizeObserver) new ResizeObserver(function () { if (room && tray() === d) room.go('drawer'); }).observe(d);
    });
    // On a phone it rises where the keyboard does, and goes as it goes. ONE FOR ANOTHER CHANGES WHERE IT STANDS: the tools and the card stay, and what is on it comes in.
    var up = null, left = null;
    function moved(d, on) {
      if (!small.matches || side !== 1) return;
      var other = on && left;      // (the machine shuts one before it opens the next)
      up = on ? d : null; left = on ? null : d;
      Promise.resolve().then(function () {
        if (on ? up !== d : up) return;
        left = null;
        if (room) room.go('drawer');
        if (still.matches || !d.animate) return;
        if (other) return void [].forEach.call(d.children, function (c) { c.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 180, easing: 'ease-out' }); });
        var way = [{ transform: 'translateY(calc(100% + 60px))' }, { transform: 'none' }];
        if (!on) { way.reverse(); d.classList.add('bl-going'); d.inert = true; }
        var a = d.animate(way, { duration: 360, easing: 'cubic-bezier(.2, .85, .25, 1)' });
        if (!on) a.onfinish = a.oncancel = function () { d.classList.remove('bl-going'); d.inert = false; };
      });
    }

    /* ---- Watched, on the bar's own Play ---- */
    ed.play.wrap.addEventListener('click', function (e) {
      if (side !== 1 || !ed.play.button.contains(e.target)) return;
      e.preventDefault(); e.stopPropagation();
      if (words.isPlaying()) return words.stop();
      ed.drawers.open(null);
      words.play(ed.rate ? ed.rate(words.length()) : 1);
    }, true);

    /* ---- The keys ----
     * On this side a key is the words' or nobody's: never a tool of the drawing, which nobody can see. */
    window.addEventListener('keydown', function (e) {
      if (side !== 1 || e.defaultPrevented) return;
      var t = e.target, here = t === field, typing = here || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName || '') || t.isContentEditable, cmd = e.ctrlKey || e.metaKey, k = e.key, turns = cmd && !e.altKey && /^[zy]$/i.test(k);
      function mine() { e.preventDefault(); e.stopImmediatePropagation(); }
      // (A sheet over them has keys of its own, and Undo there is nobody's: left alone, the drawing took back a line of it, or the browser a word of theirs.)
      if (t.closest && t.closest('[role="dialog"], .menu-overlay')) { if (turns && !typing) mine(); return; }
      // (A slider just moved still has the keyboard, and what is wanted back is what it did.)
      if (turns && (!typing || here || t.type === 'range')) { mine(); if (/y/i.test(k) || e.shiftKey) words.redo(); else words.undo(); return sync(); }
      if (k === 'Escape') { if (window.SkriblFlower && window.SkriblFlower.up()) return; if (words.isPlaying()) { mine(); words.stop(); } else if (ed.drawers.current() && boxes[ed.drawers.current()]) { mine(); ed.drawers.open(null); } else if (here) field.blur(); return; }
      if (typing || cmd || e.altKey) return;
      if (k === ' ') { if (ed.free && ed.free(t)) return; mine(); if (!e.repeat && field.value.trim()) ed.play.button.click(); return; }
      if (k && k.length === 1 && k !== '?') e.stopImmediatePropagation();
    }, true);
    // Writing ends a watching, and puts a phone's drawer away: the keyboard stands where it was.
    field.addEventListener('focus', function () { if (words.isPlaying()) words.stop(); if (tray()) ed.drawers.open(null); });
    if (ed.rests) field.addEventListener('blur', ed.rests);
    ['beforeinput', 'compositionstart', 'compositionend', 'paste', 'cut', 'blur'].forEach(function (k) { field.addEventListener(k, function (e) { note(k + (e.inputType ? ' ' + e.inputType : '')); }); });

    /* ---- The paper has another size on the screen ---- */
    // On a phone each tool stands exactly where one of the drawing's does, so one set gives way to the other on the spot.
    function stand() {
      var mine = [].slice.call(dock.querySelectorAll('.bl-tool')), at = dock.getBoundingClientRect();
      var its = (ed.places ? ed.places() : []).map(function (e) { return e.getBoundingClientRect(); }).filter(function (r) { return r.width; });
      var row = small.matches && its.length === mine.length && its.every(function (r) { return r.right <= at.right + 1 && Math.abs(r.top + r.height / 2 - its[0].top - its[0].height / 2) < 2; });
      dock.classList.toggle('bl-set', row);
      mine.forEach(function (b, i) { b.style.left = row ? (its[i].left + its[i].width / 2 - at.left - b.offsetWidth / 2).toFixed(1) + 'px' : ''; });
    }
    // The paper's own grain on its back too, under the words.
    function ground(c) {
      var key = ed.grain && window.SkriblGrain ? ed.grain() : '', s = ed.size(), d = Math.min(3, window.devicePixelRatio || 1), w = Math.round(ed.frame.clientWidth * d), h = Math.round(ed.frame.clientHeight * d);
      c.hidden = !key;
      if (!key || !w) return;
      c.width = w; c.height = h;
      var x = c.getContext('2d');
      x.scale(w / s.width, h / s.height);
      window.SkriblGrain.draw(x, key, 'under', s.width, s.height, ed.paper());
      window.SkriblGrain.draw(x, key, 'over', s.width, s.height, ed.paper());
    }
    /* THE DRAWING, AS IT SHOWS FROM UNDER THE WORDS: each line in its own place and its own colour, a sixth of it; a dark one is violet, since a pale black is
       grey, and grey is dingy. On dark paper all of it is a light violet. A photo is fainter still. Made once, as the paper is turned, and again where the paper
       or the drawing changes under the words. */
    function rgb(h) { var m = /^#?([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})/i.exec(h || ''); return m ? [1, 2, 3].map(function (i) { return parseInt(m[i], 16); }) : [246, 242, 234]; }
    function light(r, g, b) { return (2 * r + 5 * g + b) / 8; }
    function pale() {
      var s = ed.size(), d = Math.min(2, window.devicePixelRatio || 1), w = Math.round(ed.frame.clientWidth * d), h = Math.round(ed.frame.clientHeight * d);
      if (!w || !h) return;
      var g = rgb(ed.paper()), dark = light(g[0], g[1], g[2]) < 110, x = under.getContext('2d', { willReadFrequently: true });
      under.width = w; under.height = h;
      x.setTransform(w / s.width, 0, 0, h / s.height, 0, 0);
      ed.ink(x);
      x.setTransform(1, 0, 0, 1, 0, 0);
      var all = x.getImageData(0, 0, w, h), p = all.data, i, k;
      for (i = 3; i < p.length; i += 4) {
        if (!p[i]) continue;
        if (dark) { p[i - 3] = 150; p[i - 2] = 128; p[i - 1] = 255; p[i] *= .24; continue; }
        k = light(p[i - 3], p[i - 2], p[i - 1]); k = k <= 60 ? 1 : k >= 110 ? 0 : (110 - k) / 50;
        p[i - 3] += (124 - p[i - 3]) * k; p[i - 2] += (92 - p[i - 2]) * k; p[i - 1] += (255 - p[i - 1]) * k; p[i] *= .17 - .055 * k;
      }
      x.putImageData(all, 0, 0);
      x.globalCompositeOperation = 'destination-over'; x.globalAlpha = 1;
      if (ed.photo) { x.setTransform(w / s.width, 0, 0, h / s.height, 0, 0); ed.photo(x, .1); }
      under.lie = [w, h].join();
    }
    function lay() {
      if (paper.hidden) return;
      if (ed.sizing && ed.sizing()) return;      // (its edge alone is on its way: what is on it is where it will be, and this is asked again once it is there)
      stand();
      words.fit();
      paper.style.backgroundColor = ed.paper();
      ground(grain);
      var d = Math.min(2, window.devicePixelRatio || 1);
      if (under.lie !== [Math.round(ed.frame.clientWidth * d), Math.round(ed.frame.clientHeight * d)].join()) pale();
    }
    if (window.ResizeObserver) new ResizeObserver(lay).observe(paper);
    // (Its frame says when its colour is another; and when it is another size, which is lay's.)
    var wore = '';
    function worn() { return [ed.paper(), ed.grain ? ed.grain() : '', ed.frame.className].join('|'); }
    if (window.MutationObserver) new MutationObserver(function () { if (side !== 1 || worn() === wore) return; wore = worn(); words.refresh('paper').then(sync); paper.style.backgroundColor = ed.paper(); ground(grain); pale(); }).observe(ed.frame, { attributes: true, attributeFilter: ['class', 'style'] });

    /* ---- Turned over ---- */
    var NAME = ['skribl', 'bloob'], aside = [ed.layer].concat(ed.along || []);      // the drawing's own, in its frame and out of it
    var landing = null, held = null;
    function reach(on) {      // what can be got at, on this side and on the other
      [].forEach.call(ed.dock.children, function (c) { if (c !== dock) c.inert = on; });
      aside.forEach(function (c) { c.inert = on; }); dock.inert = !on;
      body.classList.toggle('on-bloob', on);
    }
    // A third of the way across, a third gone: but off slowly and in slowly, so a finger that only rests on the card changes nothing to be seen.
    function soft(x) { return x * x * (3 - 2 * x); }
    function show(q) {      // how much of the words' paper is there, 0 to 1
      paper.style.opacity = q;
      aside.slice(1).forEach(function (c) { c.style.opacity = 1 - q; });
    }
    // Both sides are there, one over the other, and nothing has been turned yet: a promise of the words, or null where it cannot be turned now.
    function begin(k) {
      if (ed.may && ed.may(NAME[k]) === false) return null;
      busy = true;
      if (words.isPlaying()) words.stop();
      body.classList.add('bl-turning');
      aside.forEach(function (c) { c.style.visibility = ''; });
      if (!k) return Promise.resolve();
      paper.hidden = false; show(0);
      under.lie = ''; lay();
      return Promise.resolve(words.refresh('turn'));
    }
    // It goes, from as far as it has been pushed. (`here`: it is there already, and nothing is seen to go.)
    function commit(k, x, here) {
      if (ed.leaves) ed.leaves(NAME[k]);
      ed.drawers.open(null);
      note('to ' + NAME[k]);
      if (k) {
        [ed.bar, ed.stage, ed.dock].forEach(function (e) { if (e) e.classList.add('bl-moves'); });
        room = room || B.room({ bar: ed.bar, stage: ed.stage, dock: ed.dock, bloob: words, tray: tray, note: note });
      } else field.blur();
      side = k;
      reach(!!k); sync();
      if (ed.turning) ed.turning(NAME[k]);
      P.to(k);
      var from = k ? soft(x) : 1 - soft(x), runs = [], ms = P.MS * (.35 + .65 * (1 - x));
      function there(e) { return from + (k - from) * e; }
      if (!still.matches && !here && paper.animate) {
        runs = [P.glide(paper, ms, function (e) { return { opacity: there(e).toFixed(4) }; })].concat(aside.slice(1).map(function (c) { return P.glide(c, ms, function (e) { return { opacity: (1 - there(e)).toFixed(4) }; }); }));
      }
      var ended = false, late = 0;
      landing = function () {
        if (ended) return;
        ended = true; landing = null; clearTimeout(late);
        land(k);
        runs.forEach(function (a) { a.cancel(); });
        busy = false;
        if (ed.turned) ed.turned(NAME[k]);
        if (k) fromHand();
        if (want !== side) return turn(NAME[want]);
        // With a keyboard of its own (a desk) the caret is there to write at; a phone's comes with a tap on the paper.
        if (k && !hands.matches && doc.activeElement !== field) words.start();
      };
      if (!runs.length) return landing();
      runs[0].onfinish = landing;
      late = setTimeout(landing, ms + 500);      // (a page put away in the middle hears of no end)
    }
    // As it lies with side k up.
    function land(k) {
      body.classList.remove('bl-turning');
      paper.style.opacity = '';
      aside.forEach(function (c) { c.style.opacity = ''; c.style.visibility = k ? 'hidden' : ''; });
      if (k) return;
      paper.hidden = true;
      [ed.bar, ed.stage, ed.dock].forEach(function (e) { if (e) e.classList.remove('bl-moves'); });
    }
    function turn(to) {
      want = to === 'bloob' ? 1 : 0;
      if (busy || held || want === side) { if (!busy && !held) P.to(side); return; }
      var k = want, ready = begin(k);
      if (!ready) { want = side; P.to(side); return; }
      // (Its words are there before it moves, where that is no wait: a lettering still on its way comes as it can.)
      if (!k) return commit(k, 0);
      Promise.race([ready, new Promise(function (ok) { setTimeout(ok, 160); })]).then(function () { commit(k, 0); });
    }
    /* A FINGER HAS THE CARD: the paper is as far as it has been pushed. Let go early, it goes back as it was, and nothing has happened: no drawer has shut, no
     * clock has stopped, and the keyboard is where it was. */
    function push(to) {
      var k = to === 'bloob' ? 1 : 0;
      if (busy || held || k === side || !begin(k)) return null;
      want = k;
      var x = 0, seen = 0, raf = 0;
      function tick() {      // (a finger's steps are uneven, and the paper may have come late: it follows, never jumps)
        seen += (x - seen) * (still.matches ? 1 : .45);
        if (Math.abs(x - seen) < .004) seen = x;
        show(k ? soft(seen) : 1 - soft(seen));
        raf = seen === x ? 0 : requestAnimationFrame(tick);
      }
      held = { at: function (to) { x = to; if (!raf) raf = requestAnimationFrame(tick); },
        go: function () { cancelAnimationFrame(raf); held = null; commit(k, seen); },
        back: function () {
          cancelAnimationFrame(raf); held = null; want = side;
          var from = k ? soft(seen) : 1 - soft(seen), rest = 1 - k, all = still.matches || !paper.animate ? [] : [paper].concat(aside.slice(1)).map(function (c, i) {
            return P.glide(c, P.MS * .5, function (e) { var q = from + (rest - from) * e; return { opacity: (i ? 1 - q : q).toFixed(4) }; });
          });
          function done() { land(1 - k); all.forEach(function (a) { a.cancel(); }); busy = false; if (want !== side) turn(NAME[want]); }
          if (all.length) all[0].onfinish = done; else done();
        } };
      return held;
    }
    /* A PEN PUT DOWN AS THE DRAWING COMES BACK DRAWS. A quick hand taps Pad and is drawing before the paper has landed: the press fell on the
     * words going by, and the first line was lost. So a press on the paper ends the glide where it was going, and is the drawing's. */
    ed.frame.addEventListener('pointerdown', function (e) {
      if (!landing || side !== 0) return;
      e.stopPropagation(); e.preventDefault();
      landing();
      var c = ed.layer.querySelector('canvas');
      if (c) c.dispatchEvent(new PointerEvent('pointerdown', { bubbles: true, cancelable: true, composed: true, pointerId: e.pointerId, pointerType: e.pointerType, isPrimary: e.isPrimary, pressure: e.pressure, width: e.width, height: e.height,
        button: e.button, buttons: e.buttons, clientX: e.clientX, clientY: e.clientY, screenX: e.screenX, screenY: e.screenY, ctrlKey: e.ctrlKey, shiftKey: e.shiftKey, altKey: e.altKey, metaKey: e.metaKey }));
    }, true);
    /* HOW THE WORDS ARE WRITTEN, for a post (lib/bloob.js writing): a promise of it. Where a line breaks is the page's to say, so a side that is not up
     * is laid out first, where nobody sees it. */
    function writing() {
      var was = paper.hidden;
      if (was) { paper.style.visibility = 'hidden'; paper.hidden = false; }
      function back() { if (was && !side && !busy) { paper.hidden = true; paper.style.visibility = ''; } }
      words.fit();
      return words.refresh('post').then(function () { var w = words.writing(); back(); return w; }, function (e) { back(); throw e; });
    }

    // This side as it is posted, w px wide: its paper, its grain and the first of its words; null until they are laid out.
    function picture(w) {
      if (!words.now().rows.length) return null;
      var o = ed.size(), c = document.createElement('canvas'), key = ed.grain && window.SkriblGrain ? ed.grain() : '', x = c.getContext('2d'), P = [o.width, words.posted().tall];
      c.width = w; c.height = Math.round(w * P[1] / o.width);
      x.fillStyle = ed.paper(); x.fillRect(0, 0, c.width, c.height);
      if (key) ['under', 'over'].forEach(function (k) { x.save(); x.scale(w / o.width, w / o.width); window.SkriblGrain.draw(x, key, k, o.width, c.height * o.width / w, ed.paper()); x.restore(); });
      // (A page opened before an update may have the one file from before it: its words all the same, for a copy is being kept.)
      if (window.SkriblBloobWatch.picture) x.drawImage(window.SkriblBloobWatch.picture(P, w, words.picture), 0, 0); else { x.scale(w / o.width, w / o.width); words.picture(x); }
      return c;
    }

    if (!first) put(null);
    else { want = 1; if (begin(1)) commit(1, 1, true); else want = 0; }
    return { turn: turn, push: push, picture: picture, writing: writing, side: function () { return side ? 'bloob' : 'skribl'; }, moving: function () { return busy; }, put: put, words: words, drawers: Object.keys(boxes), trail: function () { return trail.join('\n'); } };
  };
})();
