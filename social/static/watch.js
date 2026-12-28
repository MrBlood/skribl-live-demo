/* WATCH (the owner's "all yes", Nov 28, to the Watch mock's B; watch.py,
 * watch.html): drawings full screen, one after another, each drawing itself.
 *
 * ONE AT A TIME, SWIPED: the page is a column of slides, each the height of
 * the screen, snapped (social.css, WATCH), so a swipe up is the next drawing
 * and a swipe down the one before; on a desk ↑ and ↓ (buttons, and the arrow
 * keys) do the same, and Space pauses. The slide that is in view plays, from
 * its start; the one left behind pauses. NOTHING MOVES ON BY ITSELF: at the
 * end the drawing's own Watch again and Draw back rise over it (posts.js, as on
 * a post's page), and "Swipe up for the next" waits.
 *
 * QUIET: two seconds into playing, everything but the line steps back (the
 * way back, its name, the chip or the pill, whose it is, the words, the
 * heart, comments, Draw back and the ⋯), never while the chip's three are
 * open; a tap on the drawing pauses it and brings them back, with the
 * player's own play or pause; a mouse that moves brings them back too. Under
 * Reduce Motion nothing steps back by itself.
 *
 * THE SPEED: the artist's pick to start (the player's own rule); a drawing
 * over a minute with no pick plays at Fit; a speed the viewer picks stays
 * for the rest of this Watch, carried to each drawing as it comes. "Over a
 * minute" is how long it plays (the line's `play`: long pauses skipped).
 *
 * HOME'S TAPS (the owner's "all yes", Nov 29, to the way-in mock's A: "There's
 * no way to click to post view. Intuitively I click the empty space below
 * the drawing"): the drawing pauses and plays; anywhere else that is not a
 * link or a button opens the post, as a card's ground does on Home (posts.js,
 * EASY TO OPEN, which does the opening here too). MID-PLAY, ONCE IT HAS GONE
 * QUIET, the first tap off the drawing only brings everything back: what was
 * there to tap could not be seen. Each slide is the post's own card
 * (posts.js runs its heart, comments, Draw back's pen and ⋯ as on Home).
 * More come as the end nears.
 *
 * THE ADDRESS SAYS WHICH DRAWING (?start=, watch.py's own way in), written
 * as each one comes into view: whatever way out is taken (the post, a face,
 * the comments), Back, or a reload, opens Flows on the same drawing.
 */
(function () {
  'use strict';
  var doc = document;
  var box = doc.querySelector('[data-watch]');
  if (!box) return;
  var hint = doc.querySelector('[data-wt-hint]');
  var touch = window.matchMedia ? window.matchMedia('(hover: none) and (pointer: coarse)') : null;
  var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function still() { return !!(reduced && reduced.matches); }
  function waits() { return still() || doc.documentElement.getAttribute('data-watch-self') === 'tap'; }
  var QUIET_MS = 2000, FIT_OVER = 60000, FIT_MS = 30000, NEAR = 3;
  var on = null, quietT = 0, viewerRate = 0, asking = false;

  function slides() { return Array.prototype.slice.call(box.querySelectorAll('.wt-slide:not([hidden])')); }
  function playerOf(s) {
    var el = s && s.querySelector('.post-art [data-skribl-inline]');
    if (!el) return null;
    if (!el._skriblInline && window.SkriblInline) window.SkriblInline.mount(s);
    /* A drawing with words on its back (Skribl's lib/twosides.js): the side
       of the paper that is up is the one that plays here. */
    var pl = el._skriblInline || null;
    return pl && pl.up ? pl.up() : pl;
  }
  function lineOf(pl) {
    try { return JSON.parse(pl.el.getAttribute('data-skribl-line') || 'null') || {}; } catch (e) { return {}; }
  }

  /* ---- quiet ------------------------------------------------------------ */
  function loud() { clearTimeout(quietT); doc.body.classList.remove('wt-quiet'); }
  function quietSoon() {
    clearTimeout(quietT);
    if (still()) return;
    quietT = setTimeout(function () {
      var pl = playerOf(on);
      if (pl && pl.state().state === 'playing' && !showsOpen()) doc.body.classList.add('wt-quiet');
    }, QUIET_MS);
  }
  /* At the end the drawing raises its own Watch again and Draw back (posts.js,
     as on a post's page); under them, what comes next, in a finger's words or
     a keyboard's. */
  function ended(show) {
    var more = on && on.nextElementSibling && !on.nextElementSibling.hasAttribute('data-wt-last');
    if (!hint) return;
    hint.textContent = hint.getAttribute(touch && touch.matches ? 'data-touch' : 'data-keys');
    hint.hidden = !(show && more);
  }

  /* ---- the one in view -------------------------------------------------- */
  /* Its post in the address, in place (no new step in the history), so Back
     from wherever it leads comes back to it. */
  function remember(s) {
    var card = s && s.querySelector('.post-card'), id = card && card.getAttribute('data-post');
    if (!id || !window.history || !window.history.replaceState) return;
    try {
      var u = new URL(window.location.href);
      if (u.searchParams.get('start') === id) return;
      u.searchParams.set('start', id);
      window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash);
    } catch (e) { /* an address it cannot write: Flows from its start, as before */ }
  }
  /* The pace somebody chose for what plays here goes on to what plays next: a
     slide, or the other side of this one's paper. */
  function paced(s, pl) { s._wtPlays = pl; s._wtRate = pl.rate(); }
  function chose() {
    var pl = on && on._wtPlays, r = pl && pl.rate();
    if (r && Math.abs(r - on._wtRate) > 1e-6) viewerRate = r;
  }
  function start(s) {
    if (on === s) return;
    var pl0 = playerOf(on);
    chose();
    if (pl0) pl0.pause();
    on = s;
    slides().forEach(function (x) { x.classList.toggle('is-on', x === s); });
    remember(s);
    ended(false);
    loud();
    // What comes next is asked for before this one plays, whether it can
    // play or not: a slide whose player never came asked for nothing, and
    // Flows stopped there (an outside review's deeper pass, Nov 29).
    if (slides().indexOf(s) >= slides().length - NEAR) more();
    var pl = playerOf(s);
    if (!pl) return;
    if (viewerRate) pl.setRate(viewerRate);
    /* The viewer's own start in Settings (Watching, N4; <html>'s
       data-watch-start, which the player has read already) is theirs: no
       Fit of this feed's own over it. */
    else if (!doc.documentElement.hasAttribute('data-watch-start')) {
      var ln = lineOf(pl);
      var plays = ln.play || ln.drawn || 0;      // how long it plays (long pauses skipped), not how long it took
      if (ln.speed == null && plays > FIT_OVER && pl.rate() === 1) pl.setRate(Math.max(1, plays / FIT_MS));
    }
    paced(s, pl);
    pl.seek(0);
    /* A drawing wrapped in paper waits for the tap that opens it (Wrap,
       step 3): its paper and Open tag, as on its link page. */
    /* IT WAITS FOR A TAP under Reduce Motion, as a post's own page and a
       new letter do, and for whoever picked "When I tap" in Settings
       (Watching, N4: the owner's "All yes", Dec 19): the drawing at its
       start, its play button on it. */
    if (!pl.el.classList.contains('is-wrapped') && !waits()) pl.play();
    quietSoon();
  }
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { if (e.isIntersecting && e.intersectionRatio >= 0.6) start(e.target); });
  }, { root: box, threshold: [0.6] });
  function watchAll() { slides().forEach(function (s) { if (!s._wtSeen) { s._wtSeen = true; io.observe(s); } }); }
  watchAll();
  // Nothing to show yet, and more behind it (a first batch of Home's pages
  // with no drawing in them): asked for now, since no slide ever will.
  if (!slides().length) more();

  /* ---- moving -------------------------------------------------------------- */
  function step(d) {
    var list = slides(), i = list.indexOf(on), t = list[Math.max(0, Math.min(list.length - 1, i + d))];
    if (d > 0 && (!t || t === on)) more();        // on past the last: ask again (one that failed, say)
    if (t && t !== on) t.scrollIntoView({ behavior: still() ? 'auto' : 'smooth', block: 'start' });
  }
  Array.prototype.forEach.call(doc.querySelectorAll('[data-wt-step]'), function (b) {
    b.addEventListener('click', function () { step(+b.getAttribute('data-wt-step')); });
  });
  doc.addEventListener('keydown', function (e) {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target, typing = t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
    if (typing || doc.querySelector('.make.is-open')) return;
    if (e.key === 'ArrowDown' || e.key === 'PageDown') { e.preventDefault(); step(1); }
    else if (e.key === 'ArrowUp' || e.key === 'PageUp') { e.preventDefault(); step(-1); }
    else if (e.key === ' ' && !(t && /^(BUTTON|A)$/.test(t.tagName))) { e.preventDefault(); toggle(); }
  });

  /* ---- THE CHIP ----------------------------------------------------------- */
  /* (The owner's "All yes", Dec 19, to the top-bar mock.) On a phone what you
     are watching is one chip at the top right (watch.html; a wider screen
     has the pill); a tap opens Following, Everyone and Moving under it, the
     one you are on ticked, and picking one goes there (each is a link). It
     closes on the chip again, a tap anywhere else (which does nothing more:
     what was under the three could not be seen as meant), Esc (back to the
     chip), or the keyboard leaving it; ↑ and ↓ move among the three, never
     to the next drawing. While it is open nothing steps back (quietSoon). */
  var chip = doc.querySelector('[data-wt-chip]'), shows = doc.querySelector('[data-wt-shows]');
  function showsOpen() { return !!(chip && chip.getAttribute('aria-expanded') === 'true'); }
  function closeShows(toChip) {
    if (!showsOpen()) return;
    chip.setAttribute('aria-expanded', 'false');
    shows.classList.remove('is-open');
    // Hidden once its fade is done, unless it opened again meanwhile.
    setTimeout(function () { if (!showsOpen()) shows.hidden = true; }, 220);
    if (toChip) chip.focus();
    quietSoon();
  }
  function openShows(toItem) {
    if (!chip || !shows || showsOpen()) return;
    loud();
    shows.hidden = false;
    chip.setAttribute('aria-expanded', 'true');
    // Shown, then open on the next frame, so the fade and the tick have a start.
    requestAnimationFrame(function () { requestAnimationFrame(function () { if (showsOpen()) shows.classList.add('is-open'); }); });
    if (toItem) {
      var cur = shows.querySelector('[aria-current]') || shows.querySelector('a');
      if (cur) cur.focus();
    }
  }
  if (chip && shows) {
    chip.addEventListener('click', function () { if (showsOpen()) closeShows(false); else openShows(false); });
    chip.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') { e.preventDefault(); openShows(true); }
      else if (e.key === 'Escape' && showsOpen()) { e.preventDefault(); closeShows(true); }
    });
    shows.addEventListener('keydown', function (e) {
      var items = Array.prototype.slice.call(shows.querySelectorAll('a')), i = items.indexOf(doc.activeElement);
      if (e.key === 'Escape') { e.preventDefault(); closeShows(true); }
      else if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        var n = items[(i + (e.key === 'ArrowDown' ? 1 : -1) + items.length) % items.length];
        if (n) n.focus();
      }
    });
    doc.addEventListener('focusin', function (e) {
      if (showsOpen() && !chip.parentNode.contains(e.target)) closeShows(false);
    });
    // Before the taps below: the window hears it first, and this one first of all.
    window.addEventListener('click', function (e) {
      if (!showsOpen() || (e.target && chip.parentNode.contains(e.target))) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      closeShows(false);
    }, true);
  }

  /* ---- a tap: the drawing pauses or plays; the rest opens the post --------- */
  function toggle() {
    var pl = playerOf(on);
    if (!pl) return;
    if (pl.state().state === 'playing') { pl.pause(); loud(); return; }
    ended(false);
    pl.play();
    loud();
    quietSoon();
  }
  /* On the WINDOW, on the way down: posts.js hears a click in a card's
     drawing on the document on the way down (to open the post), and the
     window hears it first.
     - THE DRAWING (the player's box): pause or play, and nothing else.
     - QUIET: off the drawing, the first tap brings everything back and does
       nothing more (it keeps playing; quiet again two seconds on).
     - THE CARD'S GROUND: let through, and posts.js opens the post exactly
       as on Home (a drag or a selection opens nothing; ⌘ or Ctrl, a tab).
     - BESIDE THE CARD (a desk's room either side of it): the card's own
       click, the same press, so posts.js opens it by the same rule. */
  window.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest || !box.contains(t)) return;
    if (t.closest('a, button, input, textarea, select, label, .post-row, .skribl-inline-line, [data-wt-last]')) return;
    if (t.closest('.skribl-inline')) {
      e.preventDefault();
      e.stopPropagation();
      toggle();
      return;
    }
    if (doc.body.classList.contains('wt-quiet')) {
      e.preventDefault();
      e.stopPropagation();
      loud();
      quietSoon();
      return;
    }
    if (t.closest('.post-card')) return;
    var slide = t.closest('.wt-slide'), card = slide && slide.querySelector('.post-card');
    e.preventDefault();
    e.stopPropagation();
    if (!card) return;
    card.dispatchEvent(new MouseEvent('click', {
      bubbles: true, cancelable: true, view: window, detail: e.detail, button: e.button,
      clientX: e.clientX, clientY: e.clientY, screenX: e.screenX, screenY: e.screenY,
      ctrlKey: e.ctrlKey, metaKey: e.metaKey, shiftKey: e.shiftKey, altKey: e.altKey
    }));
  }, true);
  doc.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse' || !doc.body.classList.contains('wt-quiet')) return;
    loud();
    quietSoon();
  });

  /* ---- the end ------------------------------------------------------------- */
  box.addEventListener('skribl:ended', function (e) {
    if (!on || !on.contains(e.target)) return;
    loud();
    ended(true);
  }, true);      // (on its way in: the words on a paper's back say it to nobody outside, as the drawing's own end is another thing)
  /* Watch again (the drawing's own) plays it from its start: the player's
     own button; whatever plays, the hint goes. */
  /* The paper turned over to its words, or back: what is under it now is
     not over, and is watched like any other. */
  box.addEventListener('skribl:turned', function () {
    chose();
    var pl = playerOf(on);
    if (pl) { if (viewerRate) pl.setRate(viewerRate); paced(on, pl); }
    ended(false);
    loud();
    quietSoon();
  });
  box.addEventListener('click', function (e) {
    if (!e.target.closest || !e.target.closest('.post-art button')) return;
    setTimeout(function () {
      var pl = playerOf(on);
      if (pl && pl.state().state === 'playing') { ended(false); quietSoon(); }
    }, 60);
  });

  /* ---- more ---------------------------------------------------------------- */
  function more() {
    var next = box.getAttribute('data-next');
    if (!next || asking) return;
    asking = true;
    var url = box.getAttribute('data-more') + '?show=' + encodeURIComponent(box.getAttribute('data-show') || '')
      + '&before=' + encodeURIComponent(next);
    fetch(url, { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
      .then(function (j) {
        var tmp = doc.createElement('div'), last = box.querySelector('[data-wt-last]');
        tmp.innerHTML = j.html || '';
        // EACH POST ONCE: the one Flows opened on comes first, and could come
        // again in its own place further on.
        var have = {}, added = 0, hadNone = !box.querySelector('.wt-slide .post-card[data-post]');
        Array.prototype.forEach.call(box.querySelectorAll('.wt-slide .post-card[data-post]'), function (c) {
          have[c.getAttribute('data-post')] = true;
        });
        Array.prototype.slice.call(tmp.children).forEach(function (s) {
          var card = s.querySelector && s.querySelector('.post-card[data-post]'), id = card && card.getAttribute('data-post');
          if (id && have[id]) return;
          if (id) have[id] = true;
          added++;
          box.insertBefore(s, last);
          if (window.SocialWhen) window.SocialWhen(s);
        });
        if (window.SkriblInline) window.SkriblInline.mount(box);
        box.setAttribute('data-next', j.next || '');
        var none = last && last.querySelector('.wt-none');
        if (added && none && none.getAttribute('data-end')) none.textContent = none.getAttribute('data-end');
        if (!j.next && last) last.hidden = false;
        // Drawings come to a Flows that had none: the first of them in view.
        // The browser kept its place by the end, below them all (the view's
        // scroll anchoring), so the end said "That's every drawing" over the
        // drawings it had just been given.
        if (hadNone && added) {
          var firstOne = box.querySelector('.wt-slide:not([data-wt-last])');
          if (firstOne) box.scrollTop = firstOne.offsetTop;
        }
        watchAll();
        asking = false;
        // A batch with nothing to show and more behind it (Home's pages of
        // words alone): ask on, never stop there. Only while the place moves.
        if (!added && j.next && j.next !== next) more();
      }, function () { asking = false; });
  }
})();
