/* A POST'S PAPER, TURNED OVER TO ITS WORDS (FUTURE.md 6az, step 4; the owner's "Yes to all" to it drawn, Dec 27).
 *
 * A post whose drawing has words on its back, its Bloob, has the paper's own two tabs on its box (_skribl_inline_player.html, `bloob`), and this
 * is what a press on one does. inlineplayer.js fetches it, with lib/papertabs.js and lib/bloobwatch.js, only for a page that has such a post.
 *
 * THE WORDS COME FROM AN ADDRESS OF THEIR OWN that asks who is asking (/s/<id>/bloob.json; skribl/bloobs.py), and never with the drawing: on a
 * card as a finger comes down on their tab, and where the drawing is being watched ahead of that, so a press is answered at once.
 *
 * WHAT THE DRAWING WAS DOING, THE WORDS DO. One that waits for a tap, on Home, has them there whole, to be read in passing, with nothing on top
 * of them, and a tap writes them out. One that is being watched, or has been, has them write themselves as they come. Turned back, a side
 * goes on from where it was left.
 *
 * Written words are lines with a time each, as a drawing is, so THE SAME PLAYER PLAYS THEM, a second one laid inside the drawing's box: its
 * scrubber, its speeds, its repeat, one playing at a time on a page. "Written in 16 sec". What it has not got is here: more words than the paper
 * holds go on under its foot, to be scrolled to, and the paper moves up as they are written.
 *
 * AND THEY STAY WORDS: over the ink lies the same text, unseen, each line where its ink is, to be chosen and copied, as it was typed, line breaks
 * and all; and once more, whole, for whoever hears a page. A character no lettering has is seen there, in the phone's own face.
 *
 * OPENED ON ITS WORDS (skribl_inline's `bloob_at`, on the tabs as `data-at`: a search found a line of them): the drawing is there first, as ever, and
 * the paper turns over as they come. They are there whole, and those that were looked for are lit until they are written out. One in its wrapping
 * paper is opened first.
 *
 * WHERE HOW THEY WERE WRITTEN IS NOT KEPT (`as`), they are there to read in plain letters, and there is nothing to play.
 *
 *   SkriblTwoSides.card(el, me, tabs, line, o)   `el` the drawing's box, `me` its player, `tabs` its two tabs, just before it, `line` its line, after.
 *       o.need() a promise of what else is wanted before words can be played (the link page: lib/linksides.js), o.stays what in the box is not the
 *       drawing's, o.inside the paper's line is within it
 *   me.up()                                   the player of the side that is up; null where that is words in plain letters
 *   `skribl:turned` from the box, { side }    it has been turned over, "bloob" or "skribl", and what plays there has begun
 */
(function (global) {
  'use strict';
  var doc = global.document, MOST = 12e6;      // (a canvas's pixels: past some sixteen million a phone draws none of it)
  var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function make(tag, cls, into) { var e = doc.createElement(tag); if (cls) e.className = cls; into.appendChild(e); return e; }
  function rgb(c) { return /(\d+)\D+(\d+)\D+(\d+)/.exec(c); }

  function card(el, me, tabs, line, o) {
    var T = global.SkriblPaperTabs, I = global.SkriblInkLift, name = tabs.classList.contains('skribl-name'), bloob = name ? tabs : tabs.querySelector('[data-side="bloob"]'), stays = o && o.stays || [];
    if (!T || !line || tabs._two || name && !I) return;
    if (!name) tabs.classList.toggle('is-in', !!(o && o.inside));
    var up = 0, want = 0, going = false, B = null, coming = null, seen = false, ran = [false, false], fill, ink, edge, fit = null;
    var at = /^(\d+)-(\d+)$/.exec(tabs.getAttribute('data-at'));      // (opened on its words, those of them lit: the header)
    tabs._two = { side: function () { return up ? 'bloob' : 'skribl'; }, words: function () { return B; } };

    /* ---- Where they stand: on the paper's edge, in its middle, and in its colour ---- */
    function dress() {
      if (name) return ground();
      var cs = global.getComputedStyle(el), c = rgb(cs.backgroundColor), line = /rgba?\([^)]+\)/.exec(edge = cs.boxShadow), wide = /0px 0px 0px ([\d.]+)px/.exec(edge), s = tabs.style;
      if (!s.getPropertyValue('--tab-fill') && c) s.setProperty('--tab-fill', 'rgb(' + c.slice(1).join(', ') + ')');
      c = rgb(global.getComputedStyle(tabs.querySelector('.ms-join')).fill) || [0, 246, 242, 234];
      fill = 'rgb(' + [c[1], c[2], c[3]].join(', ') + ')';
      ink = T.ink([+c[1], +c[2], +c[3]]);
      s.setProperty('--tab-ink', ink);
      s.setProperty('--tab-line', line ? line[0] : cs.borderTopColor);
      T.cut(tabs, wide ? +wide[1] : 0);      // (the one that is up lies over the paper's own line: a hair on a post, a whole pixel round light paper on the link page)
    }
    /* ON A WHOLE PIXEL (the page's own, so on any screen's): a card's paper stands where its words end, on a fraction of one. There a tab and its
       paper are each rounded their own way, and a dark hairline stood between them; and an iPhone draws a picture that moves up to a pixel from
       where it draws the same one still, so the paper hopped as it set out and again as it landed. */
    function place() {
      if (name) return stand();
      var on = tabs.offsetParent;
      el.style.top = '';
      var f = el.getBoundingClientRect(), y = f.top + global.pageYOffset, off = Math.round(y) - y;
      if (!on || !f.width) return;
      if (Math.abs(off) > .01) el.style.top = off.toFixed(3) + 'px';
      // THEY STAND ON THE STRAIGHT OF ITS EDGE: a tall drawing's paper may be hardly wider than they are (a phone on its side, a small one), and a
      // foot hung in the air past its round corner. The corner is as round as they leave it; and under ten pixels of that, they are smaller.
      var wide = tabs.offsetWidth, room = (f.width - wide) / 2;
      el.style.setProperty('--two-room', Math.max(10, Math.floor(room)) + 'px');
      el.style.setProperty('--two-wide', wide + 28 + 'px');
      tabs.style.transform = room < 10 ? 'scale(' + Math.max(.6, (f.width - 20) / wide).toFixed(3) + ')' : '';
      var h = on.getBoundingClientRect(), out = o && o.inside ? 0 : parseFloat(global.getComputedStyle(tabs.querySelector('.ms-line')).strokeWidth) || 1;
      tabs.style.left = Math.round(f.left + f.width / 2 - tabs.offsetWidth / 2) - h.left - on.clientLeft + on.scrollLeft + 'px';
      tabs.style.top = f.top + off - tabs.offsetHeight - out - h.top - on.clientTop + on.scrollTop + 'px';
    }
    // (A wrapped one shows its paper first, and nothing of what is on its back: they come once it is opened.)
    function show() {
      if ((name || tabs.hidden) && el.classList.contains('is-wrapped')) return;
      var first = tabs.hidden || name && !tabs.classList.contains('is-placed');
      tabs.hidden = false;
      if (first || edge !== global.getComputedStyle(el).boxShadow) dress();
      place();
    }

    /* ---- The words ---- */
    function ask() {
      return coming || (coming = Promise.all([global.fetch(tabs.getAttribute('data-skribl-two'), { credentials: 'same-origin' }), o && o.need && o.need()]).then(function (r) {
        r = r[0];
        if (r.ok) return r.json();
        return r.status === 404 ? { not: 'There’s nothing on the back anymore.' } : Promise.reject();
      }).catch(function () { coming = null; return { not: 'The words didn’t reach us. Check your connection and try again.' }; }));
    }
    function lay(d) {
      var t = tabs.querySelector('template').content.cloneNode(true), box = t.querySelector('.is-words'), row = t.querySelector('.skribl-inline-line');
      var view = box.querySelector('.skribl-words-view'), page = box.querySelector('.skribl-words-page'), press = box.querySelector('.skribl-words-play'), W = global.SkriblBloobWatch, L = d.as && W ? W.lay(d.as, .11) : null;      // (a point every tenth of a capital: a letter is some two dozen, a frame's worth or two at a time as it is written)
      B = { box: box, row: row, view: view, not: !!d.not, player: null, laid: L, as: d.as, text: d.text };
      box.hidden = row.hidden = true;
      box.querySelector('.bw-said').textContent = d.text || d.not;
      if (name) box.style.background = fill;
      el.appendChild(box);
      line.parentNode.insertBefore(row, line.nextSibling);
      // A key pressed on them is theirs, and so is what they say: the drawing under them, and the page, hear none of it.
      box.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') e.stopPropagation(); });
      ['skribl:ended', 'skribl:mark'].forEach(function (k) { box.addEventListener(k, function (e) { e.stopPropagation(); }); });
      if (!L) {
        page.textContent = '';
        box.classList.add('is-plain-words');      // (and its line stays unseen, in the room it has: nothing gives it its bar)
        press.hidden = true;
        make('p', 'bw-plain', page).textContent = d.text || d.not;
        page.lastChild.style.color = ink;
        box.addEventListener('click', function (e) { e.stopPropagation(); });
        return;
      }
      var w = L.page[0], S = [];
      page.style.aspectRatio = w + ' / ' + L.tall;
      box.classList.toggle('is-whole', L.tall <= L.page[1] + .5);
      lines(d.text, L, page.querySelector('.skribl-words-lines'));
      L.strokes.forEach(function (s) { s.pts.forEach(function (p, i) { S.push({ x: p.x, y: p.y, t: p.t, color: s.color, size: p.size, start: !i }); }); });
      box._line = row;
      box.setAttribute('data-skribl-line', JSON.stringify({ play: L.ms, drawn: L.ms, speed: 1, sound: false, wrote: true }));
      // As sharp as it is seen, up to what a phone will draw at all.
      var sharp = el.clientWidth / w * Math.min(3, global.devicePixelRatio || 1);
      box.hidden = false;
      B.player = global.SkriblInline.attach(box, { version: 2, playbackMode: 'replay', pauseMode: 'keep', playSpeed: 1, canvasSize: { cssWidth: w, cssHeight: L.tall }, background: name ? null : { color: fill }, frames: [{ strokes: S }] },
        { dpr: Math.max(.5, Math.min(Math.max(1, sharp), Math.sqrt(MOST / (w * L.tall)))) });
      box.hidden = true;
      if (B.player) { B.player.ground = me.ground; B.player.back = me; me.back = B.player; }
      // (A drag that has chosen some of the words is no tap on the paper; and a tap with some of them chosen lets go of them, and does no more.)
      var had = false;
      function chosen() { var s = global.getSelection(); return !s.isCollapsed && box.contains(s.anchorNode); }
      box.addEventListener('pointerdown', function () { had = chosen(); }, true);
      box.addEventListener('click', function (e) {
        if (!e.detail || !had && !chosen()) return;      // (a press that is nobody's finger is the button's own)
        e.stopPropagation(); e.preventDefault();
        if (had) global.getSelection().removeAllRanges();      // (a mouse has let go of them by itself; an iPhone keeps them)
      }, true);
      ['wheel', 'touchmove'].forEach(function (k) { view.addEventListener(k, function () { B.hand = true; }, { passive: true }); });
      new global.MutationObserver(function () {
        var on = box.classList.contains('is-playing');
        press.textContent = on ? 'Pause' : 'Write it out';
        if (on || box.classList.contains('is-paused')) dark();
        if (on) follow();
      }).observe(box, { attributes: true, attributeFilter: ['class'] });
    }

    /* The text over its ink. Copied, it is what was typed: a line that only ran out of paper is not broken there. */
    function lines(text, L, into) {
      var w = L.page[0], at = [];
      function span(cls, s, x, r, more) {
        var e = make('span', cls, into);
        e.textContent = s;
        e.style.cssText = 'left:' + x / w * 100 + '%;top:' + r.y / L.tall * 100 + '%;font-size:' + L.cap / .7 / w * 100 + 'cqw' + more;
        return e;
      }
      L.lines.forEach(function (r) {
        var e = span('skribl-words-line', text.slice(r.at[0], r.at[1]), r.x, r, '');
        e._at = r.at[0]; e._wide = r.wide;
        at.push(e);
        r.type.forEach(function (q) { span('skribl-words-type', q[0], r.x + q[1] / 1000 * L.cap, r, ';color:' + L.ink)._from = r.from; });
      });
      function where(n, o) { n = n && (n.nodeType === 3 ? n.parentNode : n); return n && n._at != null ? n._at + o : null; }
      into.addEventListener('copy', function (e) {
        var s = global.getSelection(), i = where(s.anchorNode, s.anchorOffset), j = where(s.focusNode, s.focusOffset);
        if (i == null || j == null || i === j || !e.clipboardData) return;
        e.clipboardData.setData('text/plain', text.slice(Math.min(i, j), Math.max(i, j)));
        e.preventDefault();
      });
      fit = function () {      // each as wide as its ink, in whatever face the phone has (and at any width of the paper after: a letter is a share of it)
        var k = into.clientWidth / w;
        at.forEach(function (e) { e.style.transform = ''; });
        at.map(function (e) { return e.offsetWidth; }).forEach(function (r, i) { if (r && at[i]._wide) at[i].style.transform = 'translateY(-1em) scaleX(' + (at[i]._wide * k / r).toFixed(4) + ')'; });
      };
    }

    /* WHAT A SEARCH FOUND OF THEM, lit where its ink is and in view, for as long as they are all there to be read. */
    function light(i, j) {
      var page = B.view.firstElementChild, L = B.laid, all = page.getBoundingClientRect(), at = [];
      if (L) at = global.SkriblBloobWatch.spot(B.as, B.text, i, j).map(function (q) { return [q.x - .13 * L.cap, q.y - 1.4 * L.cap, q.wide + .26 * L.cap, 1.95 * L.cap].map(function (v, k) { return v / (k % 2 ? L.tall : L.page[0]); }); });
      else {      // (in plain letters: where the page has put them)
        var r = doc.createRange(), n = page.lastChild.firstChild;
        r.setStart(n, Math.min(i, n.length)); r.setEnd(n, Math.min(j, n.length));
        at = i < j ? [].map.call(r.getClientRects(), function (c) { return [(c.left - all.left) / all.width, (c.top - all.top) / all.height, c.width / all.width, c.height / all.height]; }) : [];
      }
      at.forEach(function (q) {
        var m = make('i', 'skribl-words-lit', page);
        ['left', 'top', 'width', 'height'].forEach(function (n, k) { m.style[n] = (q[k] * 100).toFixed(3) + '%'; });
      });
      if (at[0]) B.view.scrollTop = at[0][1] * page.offsetHeight - B.view.clientHeight / 3;
    }
    function dark() { [].forEach.call(B.view.querySelectorAll('.skribl-words-lit'), function (e) { e.remove(); }); }

    /* The line being written is in view, and the paper goes up under it as one thing: a little of the way at each frame, never a hop. Moved by a
       hand on the way, it is that hand's until they are written again. */
    function follow() {
      var L = B.laid, v = B.view, types = B.box.querySelectorAll('.skribl-words-type');
      B.hand = false;
      if (B.player.playhead().ms < 100 * B.player.rate()) v.scrollTop = 0;      // (from the first line, on a paper wiped clean: they began within the last tenth of a second)
      if (B.follow) return;
      B.follow = true;
      global.requestAnimationFrame(function go() {
        var on = B.box.classList.contains('is-playing'), at = B.player.playhead().ms, k = v.firstElementChild.clientWidth / L.page[0], n = 0, i;
        for (i = 0; i < types.length; i++) types[i].style.visibility = on && types[i]._from > at ? 'hidden' : '';
        if (!on) { B.follow = false; return; }
        global.requestAnimationFrame(go);
        if (B.hand) return;
        for (i = 0; i < L.lines.length && L.lines[i].from <= at; i++) n = i;
        var r = L.lines[n], room = v.clientHeight, foot = (r.y + 1.9 * L.cap) * k, top = (r.y - 1.9 * L.cap) * k, y = v.scrollTop, to = top < y ? top : foot > y + room ? foot - room : y;
        to = Math.max(0, Math.min(v.scrollHeight - room, to));
        // (Sixteen times as fast, the paper goes up as much faster, or the pen would be under its foot.)
        v.scrollTop = still.matches || Math.abs(to - y) < 1 ? to : y + (to - y) * (1 - Math.pow(.84, Math.max(1, B.player.rate())));
      });
    }

    /* ---- Turned over ---- */
    function turn(k) {
      want = k;
      if (going || up === k) return;
      going = true;
      var slow = global.setTimeout(function () { bloob.setAttribute('aria-busy', 'true'); }, 200);
      (k && !B ? ask() : Promise.resolve()).then(function (d) { return name && k ? lines().then(function () { return d; }) : d; }).then(function (d) {
        global.clearTimeout(slow);
        bloob.removeAttribute('aria-busy');
        if (d) lay(d);
        if (want !== k) { going = false; if (want !== up) turn(want); return; }
        var from = k ? me : B.player, to = k ? B.player : me, write;
        ran[1 - k] = !!from && from.state().state === 'playing';
        if (from) from.pause();
        // (Written for the first time where the drawing is watched: the paper comes clean, and they begin once it is there. Out of the drawing's own ink they are there already.)
        write = !!to && !still.matches && (k && name ? false : k && !B.been ? seen : ran[k]);
        B.box.hidden = false;
        if (name && k) el.classList.add('is-worded');      // (what stands on the drawing alone steps aside: signed.css)
        if (k) {
          if (!B.been) { B.view.scrollTop = 0; if (write) to.seek(0); }
          if (fit) fit();
          if (!B.been && !B.not && at) light(+at[1], +at[2]);
          B.been = true;
        }
        lineTo(k);
        function done() {
          going = false; up = k;
          if (name) tabs.setAttribute('aria-label', said + (k ? '. Skribl, the drawing' : '. Bloob, its words')); else T.set(tabs, k);
          reach(k);
          if (!k) {
            el.classList.remove('is-worded');
            B.box.hidden = true;
            if (B.not) { B.box.remove(); B.row.remove(); B = fit = coming = null; }      // (asked for again the next time)
          }
          if (want !== k) { turn(want); return; }
          if (write) to.play();
          el.dispatchEvent(new CustomEvent('skribl:turned', { bubbles: true, detail: { side: k ? 'bloob' : 'skribl' } }));
        }
        if (name) raise(k, done);
        else T.glide({ tabs: tabs, frame: el, sides: [el.querySelector('canvas') || el.firstElementChild, B.box], still: still.matches }, up, k, done);
      });
    }

    /* ---- A NAME, where a post has one in place of the tabs (_skribl_inline_player.html skribl_name; the signature, the owner's pick, Dec 28) ----
       It stands on the paper where its maker put it, in the corner where they have not; touched, the drawing's own lines become its words. */
    var said = tabs.getAttribute('data-say') || '', lift = null, put = (tabs.getAttribute('data-place') || '').split(' ').map(Number), paper = null, away = false, room = 0, over = 0;
    function ground() {
      var c = tabs.style.getPropertyValue('--tab-fill') || global.getComputedStyle(el).backgroundColor;
      paper = I.rgba(c); fill = 'rgb(' + paper.slice(0, 3).join(', ') + ')'; ink = T.ink(paper.slice(0, 3)); edge = global.getComputedStyle(el).boxShadow;
      shade();
    }
    /* ITS INK, AND A HAIR OF THE PAPER ROUND IT: violet, or a pale one on what is dark, whichever is the plainer on what it stands on, and each of its lines
       lies on a wider one of its own ground, so grass or a table's grain stops short of it, as it does of a painter's. On bare paper nobody sees it. */
    function shade() {
      if (!paper) return;      // (a wrapped one's: its still can come before anybody has opened it, and ground() asks again)
      var q = over ? null : under(), g = q ? q.ground : paper, c = tabs.classList, dark = q ? q.dark : I.night(fill);
      c.toggle('on-dark', dark);
      tabs.style.setProperty('--name-edge', 'rgb(' + g.slice(0, 3).map(Math.round).join() + ')');
    }
    function lum(d, i) { return [0.2126, 0.7152, 0.0722].reduce(function (t, w, n) { var v = d[i + n] / 255; return t + w * (v <= 0.04045 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4)); }, 0); }
    function under() {
      var p = me.now && me.now().picture, f, a, e, c, d, i, l = [], W, m, k;
      if (!p) return null;
      try {
        f = el.getBoundingClientRect(); a = tabs.getBoundingClientRect(); e = doc.createElement('canvas'); e.width = 24; e.height = 12; W = p.w / f.width;
        c = e.getContext('2d', { willReadFrequently: true }); c.fillStyle = fill; c.fillRect(0, 0, 24, 12);
        c.drawImage(p.of, p.x + (a.left - f.left) * W, p.y + (a.top - f.top) * W, a.width * W, a.height * W, 0, 0, 24, 12);
        d = c.getImageData(0, 0, 24, 12).data;
        for (i = 0; i < d.length; i += 4) l.push([lum(d, i), d[i], d[i + 1], d[i + 2]]);
        l.sort(function (x, y) { return x[0] - y[0]; }); m = l[l.length >> 1];
        // (0.0929 is the violet's own light, 0.658 the pale one's.)
        k = (Math.max(m[0], 0.0929) + 0.05) / (Math.min(m[0], 0.0929) + 0.05) < (0.708) / (m[0] + 0.05);
        // What is round it goes a little further from its ink than what is there, so both read whatever it is.
        c = k ? 0.62 : 1;
        return { dark: k, ground: [1, 2, 3].map(function (n) { return k ? m[n] * c : m[n] + (paper[n - 1] - m[n]) * 0.5; }) };
      } catch (x) { return null; }
    }
    function stand() {
      var on = tabs.offsetParent, f = el.getBoundingClientRect();
      if (!on || !f.width) return;
      // (As big as its paper asks: a capital is a twentieth of the paper across, and never too small to read.)
      var cap = Math.max(14.5, Math.min(26, f.width * 0.0445)), w = tabs.getAttribute('data-wide') * cap / 73.44, h = tabs.getAttribute('data-high') * cap / 73.44, s = tabs.style;
      if (w > f.width * 0.46) { h *= f.width * 0.46 / w; w = f.width * 0.46; }
      s.width = w.toFixed(1) + 'px'; s.height = h.toFixed(1) + 'px';
      var W = tabs.offsetWidth, H = tabs.offsetHeight, x = f.width - W - 3, y = f.height - H - 2, r = on.getBoundingClientRect();
      if (put.length > 1) { x = Math.max(0, Math.min(f.width - W, put[0] * f.width - W / 2)); y = Math.max(0, Math.min(f.height - H, put[1] * f.height - H / 2)); }
      s.left = f.left + x - r.left - on.clientLeft + on.scrollLeft + 'px'; s.top = f.top + y - r.top - on.clientTop + on.scrollTop + 'px';
      // What says how long it took steps aside, to the end the name is not at.
      var low = y + H > f.height - 58, left = x + W / 2 < f.width / 2;
      el.classList.toggle('name-left', low && left);
      if (room !== (low ? W : 0)) el.style.setProperty('--name-room', (room = low ? left ? x + W - 4 : f.width - x - 4 : 0) + 'px');
      el.style.setProperty('--name-high', H + 'px');
      tabs.classList.add('is-placed');
      clear();
    }
    /* IN FULL SCREEN THE CONTROLS STAND OVER THE DRAWING'S FOOT, and so would the name under them: while they are up it stands on their heads, and as they step
       back (lib/chromefade.js) it goes down to its corner again. */
    var host = null;
    function clear() {
      var st = el.classList.contains('is-immersive') && el.closest('.skribl-post-stage'), bar = st && st.querySelector('.player-bar'), up_ = 0, a, b;
      if (st && st !== host) { host = st; new global.MutationObserver(clear).observe(st, { attributes: true, attributeFilter: ['class'] }); }
      if (bar && !st.classList.contains('chrome-asleep') && bar.getClientRects().length) {
        b = (bar.querySelector('.player-progress:not([hidden])') || bar).getBoundingClientRect(); a = el.getBoundingClientRect();
        up_ = Math.min(0, b.top - 6 - (a.bottom - 2));
        if (put.length > 1) up_ = Math.min(0, b.top - 6 - (a.top + parseFloat(tabs.style.top) - parseFloat(el.offsetTop) + tabs.offsetHeight));
      }
      tabs.style.transform = up_ ? 'translateY(' + up_.toFixed(1) + 'px)' : '';
    }
    // The drawing's lines are the drawing's: fetched for the touch where it has not been watched, and not waited for for ever.
    function lines() {
      if (!me.load) return Promise.resolve();
      return Promise.race([me.load(), new Promise(function (ok) { global.setTimeout(ok, 2600); })]);
    }
    function strokes(q) {
      var out = [], s = null, n = Math.min(q.strokes.length, q.upto), i, p;
      for (i = 0; i < n; i++) {
        p = q.strokes[i];
        if (p.start || !i) { s = p.erase || p.pen === 'water' ? null : { color: p.color, grain: !!p.pen, t0: p.t, pts: [] }; if (s) out.push(s); }
        if (s) { s.pts.push(p); s.t1 = p.t; }
      }
      return out;
    }
    // The name's own lines, where a drawing has none to give: the ink runs out of it.
    function own(size) {
      var f = el.getBoundingClientRect(), k = size[0] / f.width, out = [];
      [].forEach.call(tabs.querySelectorAll('svg > path'), function (e) {
        var m = e.getScreenCTM(), n = Math.max(2, Math.round(e.getTotalLength() / 6)), pts = [], i, p;
        for (i = 0; i <= n; i++) { p = e.getPointAtLength(e.getTotalLength() * i / n).matrixTransform(m); pts.push({ x: (p.x - f.left) * k, y: (p.y - f.top) * k, size: parseFloat(e.getAttribute('stroke-width')) * m.a * k }); }
        out.push({ color: I.night(fill) ? '#d9ccff' : '#5d3ce0', pts: pts });      // (as it is on the paper, whatever it wore on a photo)
      });
      return out;
    }
    function raise(k, done) {
      var q = me.now ? me.now() : { strokes: [], upto: 0 }, L = B.laid, size = L ? L.page : q.size, was = B.box.querySelector('.skribl-words-trace'), dpr = Math.min(3, global.devicePixelRatio || 1);
      // The drawing stays under its words, a breath of itself.
      if (k) {
        if (was) was.remove();
        if (size) { was = I.breath(q.picture, size, fill, el.clientWidth * Math.min(2, dpr)); was.className = 'skribl-words-trace'; was.style.opacity = was.alpha; B.box.insertBefore(was, B.box.firstChild); }
      }
      if (!L || still.matches || !size) return fade(k, done);
      lift = lifter(q);
      lift.to(k, function () { over = k; shade(); done(); });
    }
    // No motion wanted, or words whose writing was not kept: one gives way to the other where it stands.
    function fade(k, done) {
      over = k; shade();
      if (!B.box.animate) return done();
      B.box.animate([{ opacity: k ? 0 : 1 }, { opacity: k ? 1 : 0 }], { duration: 260, easing: 'ease' }).onfinish = done;
    }
    // Each of its lines lies on a wider one of its own ground.
    function edged() {
      var v = tabs.querySelector('svg'), g = doc.createElementNS(v.namespaceURI, 'g');
      g.setAttribute('class', 'edge');
      [].forEach.call(v.children, function (e) { e = e.cloneNode(); e.setAttribute('stroke-width', +e.getAttribute('stroke-width') + 13); g.appendChild(e); });
      v.insertBefore(g, v.firstChild);
    }
    // THE NAME IS THE LAST THING THE PEN DOES: while a drawing draws itself nobody has signed it yet, and as it ends it is signed.
    function signing() {
      var on = el.classList.contains('is-playing') && !up, s;
      if (on === away || me.state().kind === 'flip' || tabs.hasAttribute('data-always')) return;
      away = on;
      tabs.classList.toggle('is-away', on);
      if (on) return;
      s = me.state();
      shade();
      write(s.elapsedMs >= s.totalMs ? 900 : 360);
      if (s.elapsedMs >= s.totalMs) global.setTimeout(stir, 1500);
    }
    /* THAT THERE IS MORE IS SAID BY THE INK: once, when a drawing is done and signed, the first of its lines lift a little and lie down again. */
    var stirred = false;
    function stir() {
      if (stirred || over || up || going || away || still.matches || !B || !B.laid || !me.now || el.classList.contains('is-playing') || !el.isConnected) return;
      stirred = true;
      lifter(me.now()).stir();
    }
    function lifter(q) {
      var L = B.laid, size = L.page;
      return I.make({ box: el, size: size, ground: fill, picture: q.picture, lines: strokes(q), source: own(size), words: L, top: B.view.firstElementChild.clientWidth ? B.view.scrollTop / (B.view.firstElementChild.clientWidth / L.page[0]) : 0, pace: B.as.pace,
        on: function (s) { var d = s > 0.14 ? 1 : 0; if (d !== over) { over = d; shade(); } } });
    }
    function write(ms) {
      var all = [].slice.call(tabs.querySelectorAll('svg > path')), L = all.map(function (e) { return e.getTotalLength(); }), T0 = 0, sum = L.reduce(function (a, b) { return a + b; }, 0) || 1;
      if (still.matches || !tabs.animate) return;
      var g = tabs.querySelector('.edge');
      g.animate([{ opacity: 0 }, { opacity: 1 }], { duration: ms, easing: 'ease-in' });
      all.forEach(function (e, i) {
        var d = Math.max(20, ms * L[i] / sum), l = L[i] + 1;
        e.style.strokeDasharray = l + ' ' + (l + 20);
        e.animate([{ strokeDashoffset: l + 8 }, { strokeDashoffset: 0 }], { duration: d, delay: T0, fill: 'backwards', easing: 'linear' }).onfinish = function () { e.style.strokeDasharray = ''; };
        T0 += d;
      });
    }
    // The line under the paper is the side's that is up: one gives way to the other where it stands, and both are open once one is.
    function lineTo(k) {
      var a = k ? line : B.row, b = k ? B.row : line, to = k ? B.player : me;
      if (!a.classList.contains('is-waiting')) { if (to) to.open(); else b.classList.remove('is-waiting'); }
      a.hidden = true; b.hidden = false;
      if (!still.matches && b.animate) b.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 240, easing: 'ease-out' });
    }
    // The drawing's box is a button that plays it; with the words up it is the paper they are on, and what is the drawing's is out of reach.
    var kept = {};
    function reach(k) {
      [].forEach.call(el.children, function (c) { if (c !== B.box && stays.indexOf(c) < 0) c.inert = !!k; });
      ['role', 'tabindex', 'aria-label'].forEach(function (n) {
        if (k) { kept[n] = el.getAttribute(n); el.removeAttribute(n); } else if (kept[n] != null) el.setAttribute(n, kept[n]);
      });
    }
    me.up = function () { return up ? B.player : me; };
    /* IN FULL SCREEN A PAPER WITH TWO SIDES IS STILL A PAPER, its tabs on its edge, on the page's own ground (papertabs.css); a drawing alone runs
       its own ground out to the screen's edge. */
    if (!name) me.ground = function () { var c = global.getComputedStyle(doc.body).backgroundColor; return /, 0\)$|^transparent$/.test(c) ? null : c; };      // (with a name on it, it is a drawing alone, its ground out to the edge)

    tabs.addEventListener('pointerdown', function (e) { if (!B && bloob.contains(e.target)) ask(); }, { passive: true });
    /* IN FULL SCREEN, ITS CONTROLS STEPPED BACK (lib/chromefade.js), a finger's first tap only brings them back. The tabs have not stepped back, so
       their press is their own; and the controls come back as the paper sets out, not under the finger: an iPhone sends no click where something else
       came into view there. */
    global.addEventListener('pointerdown', function (e) { if (tabs.contains(e.target) && tabs.closest('.chrome-asleep')) e.stopPropagation(); }, true);
    tabs.addEventListener('click', function (e) {
      if (name) { e.stopPropagation(); return turn(want ? 0 : 1); }
      var b = e.target.closest && e.target.closest('.mode-side');
      if (b) turn(b === bloob ? 1 : 0);
    });
    if (name) {
      tabs.addEventListener('pointerdown', function () { if (me.load) me.load(); }, { passive: true });
      edged();
      // (Signed again while its page is up, it is written where the old one was.)
      tabs.addEventListener('skribl:name', function (e) {
        var m = e.detail, v = tabs.querySelector('svg');
        v.textContent = ''; v.setAttribute('viewBox', m.box);
        m.d.forEach(function (p) { var n = doc.createElementNS(v.namespaceURI, 'path'); n.setAttribute('d', p[0]); n.setAttribute('stroke-width', p[1]); v.appendChild(n); });
        tabs.setAttribute('data-wide', m.wide); tabs.setAttribute('data-high', m.high);
        edged(); stand(); shade(); if (!m.still) write(1000);
      });
      // (A still that comes late is what it stands on, all the same.)
      var pic = el.querySelector('.skribl-inline-poster');
      if (pic) pic.addEventListener('load', shade);
    }

    function watched() {
      show();
      if (name) signing();
      if (seen || !el.classList.contains('is-playing')) return;
      seen = true;
      global.setTimeout(function () { if (!B) ask(); }, 700);      // (once its drawing is well under way)
    }
    watched();
    if (at && !tabs.hidden) turn(1);
    new global.MutationObserver(watched).observe(el, { attributes: true, attributeFilter: ['class'] });
    el.addEventListener('transitionend', function (e) { if (e.target === el) show(); });      // (its line may change as its drawing comes: the link page's)
    if (global.ResizeObserver) { var ro = new global.ResizeObserver(show); ro.observe(el); ro.observe(el.parentNode); }
    function again() { if (!tabs.hidden) { dress(); place(); } }
    global.addEventListener('resize', again);
    // The page's other light: the paper's line is another.
    new global.MutationObserver(again).observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  }

  global.SkriblTwoSides = { card: card };
})(window);
