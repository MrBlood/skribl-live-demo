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
 * WHERE A HOST GIVES THEIR MAKER'S NAME (skribl_inline's `signed`), it stands on the drawing in place of the tabs, and the drawing's own lines become
 * its words: where it stands, and how one side becomes the other, are lib/signedname.js's, and all the rest is what is here.
 *
 * ITS WORDS IN FRONT (`front`, skribl/bloobs.py; the owner, Dec 31: "Already written if bloob is in front"). Such a post rests on a picture of them, whole and there
 * to read, so nothing of them has to come for it to be met. Their side is the one that is up from the start, and the first touch brings them and lays them where
 * their picture is: a tap on the paper writes them out, and their maker's name, where a drawing is behind them, goes to it. WITH NOTHING BEHIND THEM ("alone") nobody
 * turns the paper over, so nothing stands on it to do it with: what comes before the box says only where they are (data-skribl-words).
 *
 *   SkriblTwoSides.card(el, me, tabs, line, o)   `el` the drawing's box, `me` its player, `tabs` its two tabs or its maker's name, just before it, `line` its line, after.
 *       o.need() a promise of what else is wanted before words can be played (the link page: lib/linksides.js), o.stays what in the box is not the
 *       drawing's, o.inside the paper's line is within it
 *       (with its words in front, `me` also has: load() and bare(), lost(no), ours, marks(): skribl/static/inlineplayer.js; and tabs._two.begin() lays them at once)
 *   me.up()                                   the player of the side that is up; null where that is words in plain letters
 *   `skribl:turned` from the box, { side }    it has been turned over, "bloob" or "skribl", and what plays there has begun
 *   `skribl:written` from the box, { box }    its words, in front, have written themselves to their end, in the box of their own that is named: for a host that
 *                                             offers something then, in their foot, which those leave free (words on a drawing's back end and say nothing)
 */
(function (global) {
  'use strict';
  var doc = global.document, MOST = 12e6;      // (a canvas's pixels: past some sixteen million a phone draws none of it)
  var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function make(tag, cls, into) { var e = doc.createElement(tag); if (cls) e.className = cls; into.appendChild(e); return e; }
  function rgb(c) { return /(\d+)\D+(\d+)\D+(\d+)/.exec(c); }

  // What a name is asked, where nobody's stands there: words with nothing behind them.
  function nobody(el, ground) {
    var m = /^#(..)(..)(..)$/.exec(ground), no = function () {}, now = Promise.resolve();
    return { dress: function () { return m ? [1, 2, 3].map(function (i) { return parseInt(m[i], 16); }) : (rgb(global.getComputedStyle(el).backgroundColor) || [0, 246, 242, 234]).slice(1).map(Number); },
      place: no, say: no, watch: no, laid: no, flying: no, ready: function () { return now; }, comes: function (d) { return d; }, ground: function (was) { return was; }, turn: function (k, then) { then(k); },
      put: function (k) { el.classList.toggle('is-worded', !!k); } };
  }

  function card(el, me, tabs, line, o) {
    var T = global.SkriblPaperTabs, named = tabs.hasAttribute('data-skribl-name'), alone = tabs.hasAttribute('data-skribl-words'), front = alone || tabs.hasAttribute('data-front');
    var bloob = named || alone ? tabs : tabs.querySelector('[data-side="bloob"]'), stays = o && o.stays || [];
    if (!T || !line || tabs._two || named && !global.SkriblSignedName) return;
    if (!named && !alone) tabs.classList.toggle('is-in', !!(o && o.inside));
    var up = 0, want = 0, going, B = null, coming = null, seen, ran = [], fill, ink, edge, fit = null;
    var at = /^(\d+)-(\d+)$/.exec(tabs.getAttribute('data-at'));      // (opened on its words, those of them lit: the header)
    tabs._two = { side: function () { return up ? 'bloob' : 'skribl'; }, words: function () { return B; }, begin: front && begin };
    var N = alone ? nobody(el, tabs.getAttribute('data-ground')) : named && global.SkriblSignedName.on({ el: el, me: me, name: tabs, front: front, side: function () { return up; }, busy: function () { return going; }, words: function () { return B; }, bring: function () {
      return B ? Promise.resolve(B) : ask().then(function (d) { if (!B && !d.not) lay(d); return B; });
    } });

    /* ---- Where they stand: on the paper's edge, in its middle, and in its colour ---- */
    function dress() {
      if (N) { fill = N.dress(); ink = T.ink(fill); fill = 'rgb(' + fill.join(', ') + ')'; edge = global.getComputedStyle(el).boxShadow; return; }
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
      if (N) return N.place();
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
      if (alone) return;
      if (tabs.hidden && el.classList.contains('is-wrapped')) return;
      var first = tabs.hidden;
      tabs.hidden = false;
      if (first || edge !== global.getComputedStyle(el).boxShadow) dress();
      place();
    }

    /* ---- The words ---- */
    function ask() {
      return coming || (coming = Promise.all([global.fetch(tabs.getAttribute(named ? 'data-skribl-name' : alone ? 'data-skribl-words' : 'data-skribl-two'), { credentials: 'same-origin' }), o && o.need && o.need()]).then(function (r) {
        r = r[0];
        if (r.ok) return N ? r.json().then(N.comes) : r.json();
        return r.status === 404 ? { not: 'There’s nothing on the back anymore.' } : Promise.reject();
      }).catch(function () { coming = null; return { not: 'The words didn’t reach us. Check your connection and try again.' }; }));
    }
    function lay(d) {
      var t = tabs.querySelector('template').content.cloneNode(true), box = t.querySelector('.is-words'), row = t.querySelector('.skribl-inline-line');
      var view = box.querySelector('.skribl-words-view'), page = box.querySelector('.skribl-words-page'), press = box.querySelector('.skribl-words-play'), W = global.SkriblBloobWatch;
      if (front && d.as && W) d.as = W.front(d.as);
      var L = d.as && W ? W.lay(d.as, .11) : null, own = N && N.laid(L);      // (a point every tenth of a capital: a letter is some two dozen, a frame's worth or two at a time as it is written)
      B = { box: box, row: row, view: view, not: !!d.not, player: null, laid: L, as: d.as, text: d.text };
      box.hidden = row.hidden = true;
      box.querySelector('.bw-said').textContent = d.text || d.not;
      if (N && !fill) dress();      // (met on them, before anybody has looked at the drawing)
      if (N) box.style.background = alone ? 'none' : fill;      // (their ink's own ground is clear: the drawing is under it, a breath of itself; or their own paper, and its grain)
      el.appendChild(box);
      line.parentNode.insertBefore(row, line.nextSibling);
      // A key pressed on them is theirs, and so is what they say: the drawing under them, and the page, hear none of it.
      box.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') e.stopPropagation(); });
      ['skribl:ended', 'skribl:mark'].forEach(function (k) { box.addEventListener(k, function (e) { e.stopPropagation(); }); });
      if (front) box.addEventListener('skribl:ended', function () { el.dispatchEvent(new CustomEvent('skribl:written', { bubbles: true, detail: { box: box } })); });
      if (!L) {
        page.textContent = '';
        box.classList.add('is-plain-words');      // (and its line stays unseen, in the room it has: nothing gives it its bar)
        press.hidden = true;
        make('p', 'bw-plain', page).textContent = d.text || d.not;
        page.lastChild.style.color = own || ink;
        box.addEventListener('click', function (e) { e.stopPropagation(); });
        return;
      }
      var w = L.page[0], m = alone && me.parts && me.parts().page;
      page.style.aspectRatio = w + ' / ' + L.tall;
      box.classList.toggle('is-whole', L.tall <= L.page[1] + .5);
      lines(d.text, L, page.querySelector('.skribl-words-lines'));
      box._line = row;
      box.setAttribute('data-skribl-line', JSON.stringify({ play: L.ms, drawn: L.ms, speed: 1, sound: false, wrote: true }));
      // As sharp as it is seen, up to what a phone will draw at all.
      var sharp = el.clientWidth / w * Math.min(3, global.devicePixelRatio || 1);
      box.hidden = false;
      // (Alone, the song on their paper is theirs: it plays as they are written.)
      B.player = global.SkriblInline.attach(box, W.played(L, [w, L.tall], { background: N ? null : { color: fill }, music: m && m.music || null }),
        { dpr: Math.max(.5, Math.min(Math.max(1, sharp), Math.sqrt(MOST / (w * L.tall)))) });
      box.hidden = true;
      if (B.player) { B.player.ground = me.ground; B.player.back = me; me.back = B.player; if (front) B.player.marks(marks); }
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
        if (front && N) N.watch();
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
      var L = B.laid, v = B.view, types = B.box.querySelectorAll('.skribl-words-type'), was = null;
      B.hand = false;
      if (B.player.playhead().ms < 100 * B.player.rate()) v.scrollTop = 0;      // (from the first line, on a paper wiped clean: they began within the last tenth of a second)
      if (B.follow) return;
      B.follow = true;
      global.requestAnimationFrame(function go() {
        var on = B.box.classList.contains('is-playing'), at = B.player.playhead().ms, k = v.firstElementChild.clientWidth / L.page[0], n = 0, i;
        for (i = 0; i < types.length; i++) types[i].style.visibility = on && types[i]._from > at ? 'hidden' : '';
        for (i = 0; i < L.lines.length && L.lines[i].from <= at; i++) n = i;
        var r = L.lines[n], room = v.clientHeight, foot = (r.y + Math.max(1.9 * L.cap, .77 * L.cap + L.free)) * k, top = (r.y - 1.9 * L.cap) * k, y = v.scrollTop, to = top < y ? top : foot > y + room ? foot - room : y;
        to = Math.max(0, Math.min(v.scrollHeight - room, to));
        // (Written, or held, it still comes to rest where its line is whole: a last word of one letter is done before the paper has gone up for it.)
        if (!on && (B.hand || y === was || Math.abs(to - y) < 1)) { B.follow = false; return; }
        global.requestAnimationFrame(go);
        if (B.hand) return;
        // (Sixteen times as fast, the paper goes up as much faster, or the pen would be under its foot. And a px at a time at least: less is none, on a screen, and it never came.)
        var by = (to - y) * (1 - Math.pow(.84, Math.max(1, B.player.rate()))), far = Math.abs(to - y) >= 1;
        was = far ? y : null;
        v.scrollTop = still.matches || !far ? to : y + (Math.abs(by) < 1 ? by < 0 ? -1 : 1 : by);
      });
    }

    /* ---- Its words in front ---- */
    var begun = null, marks = front && me.marks();
    function begin() {
      return begun || (begun = (me.lost(), Promise.all([ask(), me.load(), N && N.ready()])).then(function (d) {
        var has = d[1], had = doc.activeElement === el;
        if (!has || d[0].not) { begun = null; if (has) me.lost(1); return null; }
        lay(d[0]);
        me.bare();
        // (What is heard of the box is the drawing's from here on: the words say themselves.)
        var behind = el.getAttribute('data-skribl-behind');
        if (behind) el.dispatchEvent(new CustomEvent('skribl:told', { detail: JSON.parse(behind) }));
        B.box.hidden = false; B.been = true; B.view.scrollTop = 0;
        if (fit) fit();
        if (at) light(+at[1], +at[2]);
        if (N) N.put(1); else T.set(tabs, 1);
        lineTo(1); reach(1);
        if (had) B.box.querySelector('.skribl-words-play').focus({ preventScroll: true });
        return B.player;
      }));
    }
    if (front) {
      up = want = me.off = 1;
      el.classList.add('is-front');
      ['play', 'toggle'].forEach(function (k) { me[k] = function () { if (!up) return me.ours[k](); begin().then(function (p) { if (p && up) p[k](); }); }; });
      // (A heart given while they are written is given at that moment of theirs, and its dot is on their line: a host's marks.)
      (function (at, on) { me.playhead = function () { return up && B && B.player ? B.player.playhead() : at(); }; me.marks = function (list) { if (list) marks = list; return B && B.player ? B.player.marks(list) : on(list); }; })(me.playhead, me.marks);
    }

    /* ---- Turned over ---- */
    var write = false;      // (whether the side it is being turned to plays as it lands)
    function turn(k) {
      want = k;
      if (N && N.flying()) return N.turn(k, landed);      // (touched on the way, it turns round where it is)
      if (going || up === k) return;
      going = true;
      var slow = global.setTimeout(function () { bloob.setAttribute('aria-busy', 'true'); }, 200);
      Promise.all(front ? [begin()] : [k && !B ? ask() : null, k && N && N.ready()]).then(function (d) {
        d = d[0];
        global.clearTimeout(slow);
        bloob.removeAttribute('aria-busy');
        if (front && !B) { going = false; want = up; return; }      // (they did not come, and the paper says so)
        if (d && !B) lay(d);
        if (want !== k) { going = false; if (want !== up) turn(want); return; }
        var from = k ? me : B.player, to = k ? B.player : me;
        ran[1 - k] = !!from && from.state().state === 'playing';
        if (from) from.pause();
        me.off = 1;      // (from here until it is back: nothing plays under the words, whoever asks)
        // (Written for the first time where the drawing is watched: the paper comes clean, and they begin once it is there. Out of the drawing's own ink
        // they are there already, and a tap on them writes them out.)
        write = !!to && !still.matches && (k && N ? false : k && !B.been ? seen : ran[k]);
        B.box.hidden = false;
        if (k) {
          if (!B.been) { B.view.scrollTop = 0; if (write) to.seek(0); }
          if (fit) fit();
          if (!B.been && !B.not && at) light(+at[1], +at[2]);
          B.been = true;
        }
        lineTo(k);
        if (N) N.turn(k, landed);
        else T.glide({ tabs: tabs, frame: el, sides: [el.querySelector('canvas') || el.firstElementChild, B.box], still: still.matches }, up, k, function () { landed(k); });
      });
    }
    function landed(k) {
      var back = up === k;      // (turned round on the way: it is where it was, and goes on as it did)
      going = false; up = me.off = k;
      if (N) N.say(k); else T.set(tabs, k);
      if (back) { lineTo(k); write = ran[k] && !still.matches; } else reach(k);
      if (!k) {
        B.box.hidden = true;
        if (B.not) { B.box.remove(); B.row.remove(); B = fit = coming = null; }      // (asked for again the next time)
      }
      if (want !== k) { turn(want); return; }
      if (write) (k ? B.player : me).play();
      if (!back) el.dispatchEvent(new CustomEvent('skribl:turned', { bubbles: true, detail: { side: k ? 'bloob' : 'skribl' } }));
    }
    function says(l) { return l.querySelector('.skribl-inline-say') || l.querySelector('#playerLine') || l; }
    // The line under the paper is the side's that is up: one gives way to the other where it stands, and both are open once one is.
    function lineTo(k) {
      var a = k ? line : B.row, b = k ? B.row : line, to = k ? B.player : me, tall = says(a).getBoundingClientRect().height;
      if (!a.classList.contains('is-waiting')) { if (to) to.open(); else b.classList.remove('is-waiting'); }
      // (No shorter than the one it follows: a drawing's may say a second thing under the first, "long pauses skipped", and words have none, so all that is
      // under them went up by a line, and the link page's paper, which has the room that is left, came out bigger.)
      if (tall) says(b).style.minHeight = tall.toFixed(2) + 'px';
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
    me.up = function () { return up && B ? B.player : me; };      // (in front and not here yet, they are played by asking the drawing: begin)
    /* IN FULL SCREEN A PAPER WITH TWO SIDES IS STILL A PAPER, its tabs on its edge, on the page's own ground (papertabs.css); a drawing alone runs
       its own ground out to the screen's edge, and so does one with a name on it. */
    if (N) me.ground = N.ground(me.ground); else me.ground = function () { var c = global.getComputedStyle(doc.body).backgroundColor; return /, 0\)$|^transparent$/.test(c) ? null : c; };

    tabs.addEventListener('pointerdown', function (e) { if (!B && bloob.contains(e.target)) ask(); }, { passive: true });
    if (front) el.addEventListener('pointerdown', function () { if (!B) ask(); }, { passive: true });
    /* IN FULL SCREEN, ITS CONTROLS STEPPED BACK (lib/chromefade.js), a finger's first tap only brings them back. The tabs have not stepped back, so
       their press is their own; and the controls come back as the paper sets out, not under the finger: an iPhone sends no click where something else
       came into view there. */
    global.addEventListener('pointerdown', function (e) { if (tabs.contains(e.target) && tabs.closest('.chrome-asleep')) e.stopPropagation(); }, true);
    tabs.addEventListener('click', function (e) {
      if (N) return turn(want ? 0 : 1);
      var b = e.target.closest && e.target.closest('.mode-side');
      if (b) turn(b === bloob ? 1 : 0);
    });

    function watched() {
      show();
      if (N && !tabs.hidden) N.watch();
      if (seen || front || !el.classList.contains('is-playing')) return;
      seen = true;
      global.setTimeout(function () { if (!B) ask(); }, 700);      // (once its drawing is well under way)
    }
    watched();
    if (at && (alone || !tabs.hidden)) { if (front) begin(); else turn(1); }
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
