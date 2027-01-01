/* The site's sheets: MAKE'S (social/templates/social/_make.html), the ☰'S
 * on a phone's Home and Gallery (_menu.html, below), and every other sheet
 * the site raises the same way (Your face, on your own profile: profile.js,
 * through window.SocialSheet below).
 *
 * Make is a choice, not a page: a small sheet with two doors, Draw (Skribl's
 * Pad) and Flip (Skribl's Flip), raised by the bar's Make on a phone, the
 * rail's on a desk, and Home's "Make a skribl". The owner's yes, Nov 10.
 * That was Make for somebody signed out until Dec 9 (the cohesion review's
 * third decision: signed out, Make is the member's Make, compose.js, and
 * Home says "Make a drawing"); it is Make on a site without accounts now;
 * signed in, Make is the composer since Nov 14 (compose.js, _compose.html),
 * which is this same sheet made tall, and its two doors are its tools.
 *
 * KIND, NEVER JUMPY. The sheet glides up from the bottom of a phone and back
 * down when it goes (social.css; a desk's card rises a little and fades);
 * under Reduce Motion it fades where it sits. Nothing here sets a position
 * on a timer: the stylesheet moves it, this only says open or closed, and
 * hides the sheet once the last of it has faded (the scrim, the slowest).
 *
 * IT GOES AWAY EASILY: a door picked (the door's own link then opens its
 * editor), Cancel where a sheet has one (Make's; a ⋯'s has none), a tap
 * outside it, a tap on its grip, Esc, and on a phone a
 * swipe down from anywhere on it, which follows the finger (the owner, v317:
 * "menus should always go down or away easily"). Nothing behind it scrolls
 * meanwhile: the stylesheet gives it touch-action: none, which also stops a
 * pull to refresh, so no touch handler here needs to cancel anything. A part
 * of a sheet with a gesture of its own (a list that scrolls, a drawing to
 * drag) is named to it (`ownTouch`) and keeps its gesture.
 *
 * FOCUS, AS A DIALOG'S. Opening moves focus to the first door and makes the
 * page behind it inert; Tab stays inside; closing gives focus back to the
 * button that opened it. The words are all in the template: nothing here
 * says anything (docs/SOCIAL-SITE.md, words in one place per page).
 *
 * AND THE EDITOR OVER THE PAGE (window.SocialPadOverlay, below): the Pad or
 * Flip in compose mode for your face (profile.js) and for a post (posts.js).
 * AND A PHONE'S KEYBOARD (window.SocialKeyboard, below): a sheet whose words
 * take one rides above it (the composer, a comment's sheet).
 *
 * ONE CONTROLLER, EVERY SHEET: window.SocialSheet(wrap, options) gives a
 * `.make`-shaped sheet these moving parts and returns { open, close, isOpen }.
 * Options: openers (marked aria-expanded), first (what takes focus on open),
 * doorCloses (a .make-door closes the sheet, as Make's links do; Your face's
 * doors lead on inside it), ownTouch (a selector for the parts above),
 * onOpen (called as it begins to rise), onSettled (called once it has gone).
 */
(function () {
  'use strict';
  var doc = document;

  /* THE APP SCROLLS IN ITS OWN FRAME (the owner, Nov 27: "Yes on the bottom
     bar"; DECISIONS, "The Home Screen app's page scrolls in its own frame").
     An iPhone left thinking its keyboard is up stops moving what is pinned to
     the screen as the page scrolls (THE BAR STAYS AT THE SCREEN'S FOOT,
     below): the bar stays where the screen's foot was with the page at its
     top, and rides. In the Home Screen app (html.is-app, splash-boot.js) the
     page itself never scrolls; the body does, a frame the screen's size
     (social.css, THE APP'S FRAME), so where the screen's foot was with the
     page at its top is where it is. Everything that reads or moves the page's
     scroll asks this: the body's in the app, the window's in a browser tab,
     where nothing changes. */
  var inFrame = doc.documentElement.classList.contains('is-app');
  function scroller() { return inFrame ? doc.body : window; }
  window.SocialScroll = {
    frame: inFrame,
    y: function () { return inFrame ? doc.body.scrollTop : (window.scrollY || window.pageYOffset || 0); },
    to: function (y, how) {
      try { scroller().scrollTo({ top: y, behavior: how || 'auto' }); }
      catch (e) { if (inFrame) doc.body.scrollTop = y; else window.scrollTo(0, y); }
    },
    by: function (dy, how) {
      try { scroller().scrollBy({ top: dy, behavior: how || 'auto' }); }
      catch (e) { if (inFrame) doc.body.scrollTop += dy; else window.scrollBy(0, dy); }
    },
    on: function (fn) { scroller().addEventListener('scroll', fn, { passive: true }); },
    height: function () { return inFrame ? doc.body.scrollHeight : doc.documentElement.scrollHeight; },
    view: function () { return inFrame ? doc.body.clientHeight : window.innerHeight; }
  };
  /* THE PULL TO REFRESH (Skribl's lib/pullrefresh.js; social.css, THE PULL TO
     REFRESH), the app's alone: asked for here, at the address the page's
     mark carries (base.html), so a browser's tab never fetches it. A PAGE
     THAT CANNOT COME BACK IS NOT LEFT FOR: the app has no reload button, and
     a reload that fails leaves the phone's own error page. The pull asks the
     site first (the mark's data-pull-ask, the health check); with no signal,
     no answer in five seconds or a no, it glides shut and says skribl:pull-no,
     and the toast says so in the site's own words, which the mark carries. */
  (function pull() {
    if (!inFrame) return;
    var at = doc.querySelector('[data-pull][data-pull-src]');
    if (!at) return;
    at.addEventListener('skribl:pull-no', function () {
      var said = at.getAttribute('data-pull-nosignal');
      if (said && window.SocialToast) window.SocialToast.rise(said, { plain: true });
    });
    var s = doc.createElement('script');
    s.src = at.getAttribute('data-pull-src');
    doc.head.appendChild(s);
  })();
  /* IN THE APP, BACK STILL PUTS YOU WHERE YOU WERE. A browser keeps the
     window's place for Back by itself, never a frame's: the frame's place is
     kept for each address as it scrolls and as the page goes, and put back
     when Back (or Forward) comes to it, once the page is tall enough to hold
     it (its pictures may still be coming), a second at the most. A page kept
     whole for Back (the browser's own memory of it) is still where it was. */
  (function keepPlace() {
    if (!inFrame) return;
    var key = 'blooby.place:' + window.location.pathname + window.location.search, t = 0;
    function save() { try { window.sessionStorage.setItem(key, String(Math.round(doc.body.scrollTop))); } catch (e) { /* not kept */ } }
    window.SocialScroll.on(function () { clearTimeout(t); t = setTimeout(save, 120); });
    window.addEventListener('pagehide', save);
    var how = '';
    try { how = (window.performance.getEntriesByType('navigation')[0] || {}).type || ''; } catch (e) { /* none */ }
    if (how !== 'back_forward') return;
    var y = 0;
    try { y = +window.sessionStorage.getItem(key) || 0; } catch (e) { /* none */ }
    if (!y) return;
    var tries = 0;
    (function put() {
      if (doc.body.scrollHeight - doc.body.clientHeight >= y || ++tries > 20) doc.body.scrollTop = y;
      else setTimeout(put, 50);
    })();
  })();
  /* IN THE APP, HOME TAPPED ON HOME GOES TO THE TOP (the owner's yes, with
     the frame): a tap on an iPhone's clock goes to the top of a page that
     scrolls itself, never of a frame, so the bar's Home does it there,
     gliding (put there under Reduce Motion), and goes nowhere else. */
  (function homeToTop() {
    doc.addEventListener('click', function (e) {
      var a = e.target.closest && e.target.closest('a[data-tab-home][aria-current="page"]');
      if (!a || e.defaultPrevented || e.button > 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      /* HOME TAPPED ON HOME, AT THE TOP, LOOKS FOR NEW DRAWINGS (the
         owner's "All yes", Nov 28, to the mock; follows.js): in the app,
         and in a browser tab too, where it reloaded the whole page. Off
         Home's feed a tab's link is a link, as it was. */
      var feed = doc.querySelector('[data-feed]');
      if (!inFrame && !(feed && window.SocialHomeNew)) return;
      e.preventDefault();
      if (window.SocialScroll.y() <= 2 && window.SocialHomeNew) { window.SocialHomeNew.look(); return; }
      var still = false;
      try { still = window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (err) { /* moving */ }
      window.SocialScroll.to(0, still ? 'auto' : 'smooth');
    });
  })();
  /* A BUTTON THAT COPIED SAYS SO ITSELF (the owner's pick, B, Dec 25: "When
     you click copy link or copy drawing link it should say copied
     somewhere"): its own name becomes `said` ("Copied") in the small violet
     ink, its menu staying where it is, and is itself again after two
     seconds, as Settings' Copy link always was (you.js). One at a time: the
     one that says it is the one on the clipboard, so a second one pressed
     puts the first right at once; and a menu raised for something else finds
     its rows as they were (SocialCopied.back). A screen reader is told in
     the sheet it is reading (`spoken`, "Drawing link copied."). */
  (function siteCopied() {
    var btn = null, name = '', timer = 0;
    function words(b) { return b.querySelector('.mu-words b') || b.querySelector('span') || b; }
    function back() {
      if (!btn) return;
      clearTimeout(timer);
      words(btn).textContent = name;
      btn.classList.remove('is-copied');
      btn = null;
    }
    window.SocialCopied = function (b, said, spoken) {
      back();
      btn = b;
      name = words(b).textContent;
      words(b).textContent = said;
      b.classList.add('is-copied');
      timer = setTimeout(back, 2000);
      var room = b.closest('[role=dialog]') || doc.body, line = room.querySelector('[data-copied-spoken]');
      if (!line) {
        line = doc.createElement('p');
        line.className = 'sr';
        line.setAttribute('role', 'status');
        line.setAttribute('data-copied-spoken', '');
        room.appendChild(line);
      }
      line.textContent = '';
      setTimeout(function () { line.textContent = spoken || said; }, 60);
    };
    window.SocialCopied.back = back;
  })();
  /* THE SITE'S TOAST (window.SocialToast), on every page of the site
     (base.html draws it once): what was done, in a few words, and Undo where
     it can be undone, for seven seconds, the Pad's own time for an Undo;
     above the bar on a phone, at the foot of the page on a desk. It lived in
     mutes.js until the Bluesky diagnostic (Nov 28) found pages that used it
     without that file (a post's See all, Activity, a letter sent from Make
     on the Gallery), where it never rose. */
  (function siteToast() {
    var UNDO_MS = 7000, SAY_MS = 2800;
    var box = doc.querySelector('[data-site-toasts]');
    var toast = box ? box.querySelector('.mu-toast') : null;
    var said = toast ? toast.querySelector('[data-mute-said]') : null;
    var undo = toast ? toast.querySelector('[data-mute-undo]') : null;
    var holdT = 0, goneT = 0, againT = 0, onUndo = null, clearOf = null;
    var LIFT_GAP = 12;

    /* KEPT CLEAR OF WHAT IS PRESSED FAST: the top of the highest of `sel`
       (painted, in view) inside the band from `top` to `bottom` across `left`
       to `right`, or null when none is. */
    function under(sel, top, bottom, left, right) {
      var hi = null;
      Array.prototype.forEach.call(doc.querySelectorAll(sel), function (el) {
        if (!el.getClientRects().length) return;
        var r = el.getBoundingClientRect();
        if (r.bottom <= 0 || r.top >= window.innerHeight) return;
        if (r.bottom <= top || r.top >= bottom || r.right <= left || r.left >= right) return;
        if (hi === null || r.top < hi) hi = r.top;
      });
      return hi;
    }
    /* Its place: its own (12px above the bar on a phone, the foot of the page
       on a desk), or, when one of `sel` would be under it there, just above the
       highest of them (LIFT_GAP clear), so the next press lands on what it was
       meant for. Set while it can't be seen, so it never moves in sight. */
    function place(sel) {
      box.style.setProperty('--mu-lift', '0px');
      if (!sel) return;
      var b = box.getBoundingClientRect(), t = toast.getBoundingClientRect(), lift = 0;
      for (var i = 0; i < 6; i++) {
        var hi = under(sel, b.top - lift - LIFT_GAP, b.bottom - lift + LIFT_GAP, t.left, t.right);
        if (hi === null) break;
        lift = b.bottom - hi + LIFT_GAP;
      }
      box.style.setProperty('--mu-lift', Math.round(lift) + 'px');
    }
    /* Up, and a scroll (or a turn of the screen) brings one of them under it:
       it goes, its words said; what it offered stays on the page (the eye
       itself undoes). Read once a frame. */
    var watchT = 0;
    function watch() {
      if (watchT) return;
      watchT = requestAnimationFrame(function () {
        watchT = 0;
        if (!clearOf || toast.hidden || !toast.classList.contains('is-up')) return;
        var r = toast.getBoundingClientRect();
        if (under(clearOf, r.top, r.bottom, r.left, r.right) !== null) fall();
      });
    }
    window.SocialScroll.on(watch);
    window.addEventListener('resize', watch);

    /* `text`, with Undo when `then` is given, rising `wait` ms from now (the
       rest of the sheet's going down). One already up keeps its place and
       takes the new words, unless its place would now cover one of `o.clear`:
       then it goes, and rises again clear of them. `o.plain`: no eye beside
       the words (a delete's); `o.icon` 'mark': the ribbon in its place (a
       bookmark's). */
    function rise(text, then, wait, o) {
      if (!toast) return;
      o = o || {};
      clearTimeout(holdT);
      clearTimeout(goneT);
      clearTimeout(againT);
      wait = Math.max(0, wait || 0);
      var up = !toast.hidden && toast.classList.contains('is-up');
      if (up && o.clear) {
        var r = toast.getBoundingClientRect();
        if (under(o.clear, r.top, r.bottom, r.left, r.right) !== null) {
          fall();
          againT = setTimeout(function () { rise(text, then, 0, o); }, 280);
          return;
        }
      }
      onUndo = then || null;
      clearOf = o.clear || null;
      toast.classList.toggle('is-plain', !!o.plain);
      toast.classList.toggle('is-mark', o.icon === 'mark');
      toast.classList.remove('is-going');
      if (!up) {
        toast.classList.remove('is-up');
        toast.style.setProperty('--mu-wait', (wait / 1000).toFixed(3) + 's');
        toast.hidden = false;
      }
      said.textContent = text;
      undo.hidden = !then;
      if (!up) {
        void toast.offsetHeight;          // laid out where it starts: lower, unseen
        place(clearOf);                   // its width is its words' (a desk's)
      }
      toast.classList.add('is-up');
      /* Undo takes focus where the press that made it held focus (a mute from
         a sheet), so a keyboard can undo at once (o.focusUndo). */
      if (then && o.focusUndo) undo.focus({ preventScroll: true });
      holdT = setTimeout(fall, (then ? UNDO_MS : SAY_MS) + (up ? 0 : wait));
    }
    function fall() {
      if (!toast || toast.hidden) return;
      clearTimeout(holdT);
      onUndo = null;
      clearOf = null;
      var had = doc.activeElement === undo;
      toast.classList.add('is-going');
      toast.classList.remove('is-up');
      goneT = setTimeout(function () {
        toast.hidden = true;
        toast.classList.remove('is-going');
        if (had && doc.activeElement === undo) undo.blur();
      }, 260);
    }
    if (undo) {
      undo.addEventListener('click', function () {
        var then = onUndo;
        onUndo = null;
        if (then) then();
      });
    }
    /* rise(text, { undo, wait, clear, plain, icon, focusUndo }) and fall(). */
    window.SocialToast = {
      rise: function (text, o) { o = o || {}; rise(text, o.undo || null, o.wait || 0, o); },
      fall: fall
    };

    /* WHAT DID NOT GO IS SAID WHERE THE PERSON IS LOOKING (walked Dec 24, a
       heart tapped halfway down Home with no signal: it sprang back and
       nothing was said, the words written to the page's own line, which is
       at the feet of the feed, 5,000px below). window.SocialSay(line, text,
       near): a feature's words for the page's line (.say, role=status).
       WITH THE LINE IN VIEW, the line says them, as it always did. OUT OF
       VIEW, the toast says them and the line stays empty, so they are said
       once, to the eye and to a screen reader alike. IN VIEW IS ASKED OF THE
       PAINT, not of where the line's box is: what is painted at its first
       and last rows is the line itself (a bar, a sheet or the screen's edge
       over either, and it is not).
       `near`: a selector for what was pressed (every heart), which the
       toast keeps clear of, as it does of the menus. No words: the line is
       emptied. */
    window.SocialSay = function (line, text, near) {
      if (!line) return;
      if (!text) { line.textContent = ''; line.hidden = true; return; }
      line.textContent = text;
      line.hidden = false;
      var r = line.getBoundingClientRect(), x = r.left + r.width / 2;
      var painted = function (y) { var at = doc.elementFromPoint(x, y); return !!at && (at === line || line.contains(at)); };
      var seen = r.height > 4 && painted(r.top + 2) && painted(r.bottom - 2);
      if (seen || !toast) return;
      line.textContent = '';
      line.hidden = true;
      rise(text, null, 0, { plain: true, clear: near || null });
    };

    /* A TOAST THAT ARRIVES WITH THE PAGE ([data-toast-now]: Home's
       "Welcome to Blooby." at the end of the first steps, first.py):
       said once, and the address loses the note that asked for it, so a
       reload or a Back to it doesn't say it again. */
    var now = document.querySelector('[data-toast-now]');
    if (now && now.textContent.trim()) {
      window.SocialToast.rise(now.textContent.trim());
      try {
        var u = new URL(window.location.href);
        if (u.searchParams.has('note')) {
          u.searchParams.delete('note');
          window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash);
        }
      } catch (e) { /* the address stays: the toast was said */ }
    }


  })();

  var desk = window.matchMedia ? window.matchMedia('(min-width: 900px)') : null;
  /* Longer than the slowest fade (the scrim's), in case its transitionend
     never comes: a tab put in the background mid-glide, say. */
  var SETTLE_MS = 450;

  function shown(el) { return !!el && el.getClientRects().length > 0; }

  /* THE RING the page you are on stands in (the owner's picture, Nov 29, and
     "B tapered ring, draws itself, yes on desk"; social.css THE RING). The
     page draws it whole and even (_icons.html ring); this fits it to the icon
     it marks. Its back is hidden wherever the icon, grown by a 2px gap,
     stands in front of it, asked of the icon's own shapes, so the house,
     Blooby, the magnifier and a face each hide their own part of it. The rest
     is one stroke from its left end, round the front, to its right end,
     clipped to the ring's own shape, whose ends taper to a fifth of its width
     over their last 30%, like a pen lifting as it goes behind. In the ring's
     own pixels (its box); fitted again when the screen crosses a desk's width
     or the colours change, since Blooby lit on the dark bar is drawn a size
     bigger. */
  var RING = { phone: { rx: 20.5, ry: 4, drop: 2, gap: 2, w: 2.1 },
               desk: { rx: 16.5, ry: 3.3, drop: 1.6, gap: 1.6, w: 1.7 } };
  var SVGNS = 'http://www.w3.org/2000/svg';
  var ringN = 0;
  function ringFit(svg) {
    if (!shown(svg)) return;                 // Search's other copy (the rail's on a phone, the bar's on a desk)
    var ic = svg.parentNode, icon = null, i;
    for (i = 0; i < ic.children.length; i++) if (ic.children[i] !== svg) { icon = ic.children[i]; break; }
    if (!icon) return;
    var C = desk && desk.matches ? RING.desk : RING.phone;
    var R = svg.getBoundingClientRect(), r = icon.getBoundingClientRect();
    var ix = r.left - R.left, iy = r.top - R.top, inkL, inkR, inkB, covered, probe = null;
    if (icon.tagName.toLowerCase() === 'svg') {
      var vb = icon.viewBox.baseVal, s = r.width / vb.width, grow = (C.gap + C.w / 2) / s;
      var mine = icon.querySelectorAll('*'), minX = Infinity, maxX = -Infinity, maxY = -Infinity;
      probe = icon.cloneNode(true);
      probe.removeAttribute('class');
      probe.setAttribute('style', 'position:absolute;left:-9999px;top:0;visibility:hidden;width:' + r.width + 'px;height:' + r.height + 'px');
      var copies = probe.querySelectorAll('*');
      for (i = 0; i < mine.length; i++) {
        var cs = getComputedStyle(mine[i]), off = cs.display === 'none' || cs.visibility === 'hidden';
        var sw = cs.stroke !== 'none' ? (parseFloat(cs.strokeWidth) || 0) : 0;
        copies[i].removeAttribute('class');
        copies[i].setAttribute('style', off ? 'display:none' : 'fill:#000;stroke:#000;stroke-linejoin:round;stroke-linecap:round;stroke-width:' + (sw + 2 * grow));
        if (!off && mine[i].getBBox && !/^(g|defs|title|desc)$/i.test(mine[i].tagName)) {
          try {
            var bb = mine[i].getBBox();
            if (bb.width || bb.height) {
              minX = Math.min(minX, bb.x - sw / 2); maxX = Math.max(maxX, bb.x + bb.width + sw / 2);
              maxY = Math.max(maxY, bb.y + bb.height + sw / 2);
            }
          } catch (e) { /* not drawn */ }
        }
      }
      if (!isFinite(maxY)) return;
      doc.body.appendChild(probe);
      inkL = ix + (minX - vb.x) * s; inkR = ix + (maxX - vb.x) * s; inkB = iy + (maxY - vb.y) * s;
      var shapes = [];
      copies = probe.querySelectorAll('*');
      for (i = 0; i < copies.length; i++) {
        if (typeof copies[i].isPointInFill === 'function' && copies[i].getAttribute('style') !== 'display:none') shapes.push(copies[i]);
      }
      covered = function (x, y) {
        var p = probe.createSVGPoint();
        p.x = vb.x + (x - ix) / s; p.y = vb.y + (y - iy) / s;
        for (var k = 0; k < shapes.length; k++) if (shapes[k].isPointInFill(p) || shapes[k].isPointInStroke(p)) return true;
        return false;
      };
    } else {                                 // a face: its circle
      var fr = r.width / 2, fcx = ix + fr, fcy = iy + r.height / 2;
      inkL = ix; inkR = ix + r.width; inkB = iy + r.height;
      covered = function (x, y) { return Math.hypot(x - fcx, y - fcy) < fr + C.gap + C.w / 2; };
    }
    var cx = (inkL + inkR) / 2, cy = inkB + C.drop, rx = C.rx, ry = C.ry;
    function at(f) { return [cx + rx * Math.cos(f), cy + ry * Math.sin(f)]; }
    // the back runs from the left (pi) over the top (3pi/2) to the right (2pi): what the icon hides of it
    var N = 360, f1 = null, f2 = null, n;
    for (n = 1; n < N; n++) {
      var f = Math.PI + Math.PI * n / N, q = at(f);
      if (covered(q[0], q[1])) { if (f1 === null) f1 = f; f2 = f; }
    }
    if (probe) probe.remove();
    var a0 = f1 === null ? Math.PI : f1 - Math.PI / N, a1 = f1 === null ? -Math.PI : f2 + Math.PI / N - 2 * Math.PI;
    var M = 160, line = [], outer = [], inner = [];
    function smooth(x) { var t = Math.max(0, Math.min(1, x / 0.3)); return t * t * (3 - 2 * t); }
    for (n = 0; n <= M; n++) {
      var u = n / M, ph = a0 + (a1 - a0) * u, p2 = at(ph);
      var nx = Math.cos(ph) / rx, ny = Math.sin(ph) / ry, nl = Math.hypot(nx, ny);
      var h = (C.w / 2) * (0.2 + 0.8 * smooth(u) * smooth(1 - u));
      line.push(p2[0].toFixed(2) + ' ' + p2[1].toFixed(2));
      outer.push((p2[0] + h * nx / nl).toFixed(2) + ' ' + (p2[1] + h * ny / nl).toFixed(2));
      inner.push((p2[0] - h * nx / nl).toFixed(2) + ' ' + (p2[1] - h * ny / nl).toFixed(2));
    }
    var id = svg.getAttribute('data-ring-cut') || ('ring-cut-' + (++ringN));
    var cut = doc.getElementById(id);
    if (!cut) {
      var defs = doc.createElementNS(SVGNS, 'defs');
      cut = doc.createElementNS(SVGNS, 'clipPath');
      cut.setAttribute('id', id);
      cut.appendChild(doc.createElementNS(SVGNS, 'path'));
      defs.appendChild(cut);
      svg.insertBefore(defs, svg.firstChild);
      svg.setAttribute('data-ring-cut', id);
    }
    cut.firstChild.setAttribute('d', 'M' + outer.join('L') + 'L' + inner.reverse().join('L') + 'Z');
    svg.setAttribute('viewBox', '0 0 ' + R.width + ' ' + R.height);
    var pen = svg.querySelector('.ring-pen');
    pen.setAttribute('d', 'M' + line.join('L'));
    pen.setAttribute('clip-path', 'url(#' + id + ')');
    svg.classList.add('is-fit');
  }
  function rings() {
    var all = doc.querySelectorAll('.nav .ring');
    for (var i = 0; i < all.length; i++) ringFit(all[i]);
  }
  rings();
  [desk, window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)') : null].forEach(function (q) {
    if (q && q.addEventListener) q.addEventListener('change', rings);
  });
  if (window.MutationObserver) new MutationObserver(rings).observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme'] });

  /* BACK GOES WHERE YOU WERE (the owner, Nov 20: "there's no back button on
     so many screens. You end up stranded a lot"). A screen's arrow
     (a.top-back) is the browser's own Back while the page you came from is
     this site's: the Gallery, a profile, Activity, Home at the place you had
     scrolled to. Come from anywhere else (a link somebody sent, a new tab,
     the app's first page) it is its own address, the screen this one belongs
     to. A comment's own page did this by itself (comments.js, since Nov 18);
     a post's and Activity's went to Home whatever you had come from, which
     on a phone's Home Screen app, with no browser Back, lost your place.
     One rule now, here, for every arrow. A click with a key held is the
     browser's (a new tab), as any link's. AND NEVER ROUND AND ROUND (Dec 29,
     a cold read of Settings' places): an arrow that is its own address takes
     the place of the page it leaves, so the screen it opens has no way back
     into it.
     A SCREEN WITH PLACES IN IT (Settings: data-within, the list's address, on
     the list's arrow and on each place's). A place's arrow is the list,
     however the place was come to: Back where the list is the page before it,
     and else (a form came back to it; a nudge opened it) the list in its
     stead. The list's own arrow never leads into one of its places: come to
     from one, it goes where Settings itself was come to from (OUT, this
     tab's). */
  var ROOMS = doc.querySelector('a.top-back[data-within]'), OUT = 'blooby.within.from';
  var WITHIN = ROOMS ? ROOMS.getAttribute('data-within') : null;
  function ours(u) { return u.indexOf(window.location.origin + '/') === 0 ? u.slice(window.location.origin.length).split(/[?#]/)[0] : null; }
  function inIt(p) { return !!p && (p === WITHIN || p.indexOf(WITHIN + '/') === 0); }
  if (ROOMS && !inIt(ours(doc.referrer || ''))) {
    try { window.sessionStorage.setItem(OUT, ours(doc.referrer || '') ? doc.referrer : ''); } catch (e) { /* its own address, then */ }
  }
  doc.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a.top-back') : null;
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var from = ours(doc.referrer || ''), out = null;
    e.preventDefault();
    if (a === ROOMS && window.location.pathname !== WITHIN) {
      if (from === WITHIN && window.history.length > 1) window.history.back(); else window.location.replace(a.href);
      return;
    }
    if (a === ROOMS && inIt(from)) {
      try { out = window.sessionStorage.getItem(OUT); } catch (x) { /* none kept */ }
      window.location.href = out || a.href;
      return;
    }
    if (!from || window.history.length < 2) { window.location.replace(a.href); return; }
    window.history.back();
  });

  /* ONE SHEET OVER ANOTHER (the owner's "A", Nov 15: "Unfollow Theo?" over
     your follows sheet): the sheets open, in the order they rose. Esc and Tab
     are the top one's alone, and the page behind stays out of reach until
     the last one has gone. */
  var OPEN = [];

  function sheetFor(wrap, o) {
    o = o || {};
    var sheet = wrap.querySelector('.make-sheet');
    var scrim = wrap.querySelector('.make-scrim');
    var openers = o.openers || [];
    var behind = [doc.querySelector('body > .top'), doc.querySelector('body > .nav'), doc.getElementById('main')];
    var isOpen = false, from = null, timer = 0, drag = null;
    var self = {};

    function mark(on) {
      for (var i = 0; i < openers.length; i++) {
        if (openers[i].tagName !== 'SPAN') openers[i].setAttribute('aria-expanded', on ? 'true' : 'false');
      }
      for (var j = 0; j < behind.length; j++) {
        if (!behind[j]) continue;
        if (on) behind[j].setAttribute('inert', ''); else if (!OPEN.length) behind[j].removeAttribute('inert');
      }
    }

    function open(opener) {
      if (isOpen) return;
      isOpen = true;
      OPEN.push(self);
      from = opener || null;
      clearTimeout(timer);
      wrap.classList.remove('is-closing', 'is-dragging');
      sheet.style.transform = '';
      wrap.hidden = false;
      /* Read a size, so the glide starts from where the sheet rests closed
         (below the screen) rather than appearing where it ends. */
      void sheet.offsetHeight;
      wrap.classList.add('is-open');
      mark(true);
      if (o.onOpen) o.onOpen();
      var first = o.first ? o.first() : sheet.querySelector('.make-door');
      if (first) first.focus({ preventScroll: true });
    }

    function settle() {
      if (isOpen) return;
      clearTimeout(timer);
      var was = !wrap.hidden;
      wrap.hidden = true;
      wrap.classList.remove('is-closing', 'is-dragging');
      sheet.style.transform = '';
      if (was && o.onSettled) o.onSettled();
    }

    /* `quiet`: something else takes focus next (a door that opens the Pad
       over the page), so focus is not handed back here. */
    function close(quiet) {
      if (!isOpen) return;
      isOpen = false;
      if (OPEN.indexOf(self) >= 0) OPEN.splice(OPEN.indexOf(self), 1);
      drag = null;
      wrap.classList.add('is-closing');
      wrap.classList.remove('is-open', 'is-dragging');
      sheet.style.transform = '';
      mark(false);
      var back = !quiet && shown(from) ? from : null;
      from = null;
      if (back) back.focus({ preventScroll: true });
      clearTimeout(timer);
      timer = setTimeout(settle, SETTLE_MS);
    }

    scrim.addEventListener('transitionend', function (e) {
      if (e.target === scrim && !isOpen) settle();
    });

    wrap.addEventListener('click', function (e) {
      if (e.target.closest('[data-make-close]')) { close(); return; }
      /* A door: its link opens the editor; the sheet goes down as it does, so
         the page the back button returns to has it closed. */
      if (o.doorCloses !== false && e.target.closest('.make-door')) close();
    });

    doc.addEventListener('keydown', function (e) {
      /* The top sheet's key alone, and once: a key it has used (Esc closing
         it) is not the next sheet's, now on top, to use again. */
      if (!isOpen || e.defaultPrevented || OPEN[OPEN.length - 1] !== self) return;
      if (e.key === 'Escape') { e.preventDefault(); close(); return; }
      if (e.key !== 'Tab') return;
      var stops = Array.prototype.filter.call(
        sheet.querySelectorAll('a[href], button:not([disabled]), input:not([disabled]):not([type=hidden]), textarea:not([disabled]), select:not([disabled]), [tabindex="0"]'), shown);
      if (!stops.length) return;
      var first = stops[0], last = stops[stops.length - 1], at = doc.activeElement;
      if (e.shiftKey && (at === first || !sheet.contains(at))) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && (at === last || !sheet.contains(at))) { e.preventDefault(); first.focus(); }
    });

    /* A page the back button brings back whole (the bfcache) comes back as it
       was left: if a door was picked, closed. */
    window.addEventListener('pageshow', function (e) { if (e.persisted && !isOpen) settle(); });

    /* THE SWIPE DOWN, a phone's bottom sheet only (a desk's card has no
       bottom to go to). It follows the finger once it has moved a little, so a
       tap on a door stays a tap, and lets go past a quarter of the sheet or on
       a quick flick; less, and it glides back up. A sheet taller than the
       window scrolls within itself (social.css, A MENU NEVER RUNS PAST THE
       WINDOW): scrolled down, a finger going down scrolls it back up, and the
       swipe is its top's alone. */
    sheet.addEventListener('touchstart', function (e) {
      if (!isOpen || (desk && desk.matches) || e.touches.length !== 1 || sheet.scrollTop > 0 ||
          (o.ownTouch && e.target.closest && e.target.closest(o.ownTouch))) { drag = null; return; }
      drag = { y: e.touches[0].clientY, t: e.timeStamp, dy: 0, h: sheet.offsetHeight, on: false };
    }, { passive: true });
    sheet.addEventListener('touchmove', function (e) {
      if (!drag) return;
      var dy = e.touches[0].clientY - drag.y;
      if (!drag.on && dy < 6) return;
      if (!drag.on) { drag.on = true; drag.y += 6; dy -= 6; wrap.classList.add('is-dragging'); }
      drag.dy = Math.max(0, dy);
      sheet.style.transform = 'translateY(' + drag.dy + 'px)';
    }, { passive: true });
    function letGo(e, cancelled) {
      var d = drag;
      drag = null;
      if (!d || !d.on) return;
      var flick = d.dy > 24 && e.timeStamp - d.t < 250;
      if (!cancelled && (d.dy > d.h / 4 || flick)) { close(); return; }
      wrap.classList.remove('is-dragging');
      sheet.style.transform = '';
    }
    sheet.addEventListener('touchend', function (e) { letGo(e, false); });
    sheet.addEventListener('touchcancel', function (e) { letGo(e, true); });

    self.open = open;
    self.close = close;
    self.isOpen = function () { return isOpen; };
    self.sheet = sheet;
    return self;
  }

  window.SocialSheet = sheetFor;

  /* A PHONE'S KEYBOARD (window.SocialKeyboard): a sheet whose words take a
   * keyboard rides above it, the composer (compose.js) and a comment's sheet
   * (comments.js) alike. The keyboard is what the visual viewport lost at
   * the bottom of the layout viewport the sheet is fixed to (iPhone's Safari
   * shrinks only the visual one), less any way the visual viewport has been
   * moved down; a pinch's zoom is not a keyboard, so only at a scale of 1.
   *
   * READ AGAIN UNTIL IT RESTS (the owner's iPhone, Nov 14: the composer
   * opened with its foot halfway up the screen and its words drawn over
   * Home, until a touch put it right). While a keyboard comes or goes, a
   * phone can report a size it is only passing through, then say nothing
   * more once it rests. So whenever anything could move it (the visual or
   * the layout viewport changing, a field in the sheet taking or losing
   * focus, the sheet opening), the keyboard is read on every frame for the
   * next second and a half, and by timers in case frames are held meanwhile,
   * and the sheet rides above what it rests at. NOT SEEN HERE: this box has
   * no phone keyboard; the suites stand one in for the visual viewport, and
   * a keyboard that says nothing once it rests is among them.
   *
   * When the page itself changes size with the keyboard (Chrome on an
   * iPhone), the sheet takes the new reading at once rather than gliding
   * to it, so it never hops above the keyboard on the way.
   *
   * SocialKeyboard(wrap, name, isOpen) keeps --<name> on wrap (the
   * keyboard, in px; none without one) and returns { watch, read }. */
  var REREAD_MS = 1500;
  function keyboardFor(wrap, name, isOpen) {
    var vv = window.visualViewport, raf = 0, until = 0, said = -1, late = [], page = window.innerHeight;
    function read() {
      var kb = 0, now = window.innerHeight, moved = now !== page;
      page = now;
      if (vv && isOpen() && Math.abs((vv.scale || 1) - 1) < 0.01) {
        kb = Math.max(0, Math.round(now - vv.height - vv.offsetTop));
      }
      if (kb === said) return;
      said = kb;
      /* THE PAGE ITSELF CHANGED SIZE (Chrome on an iPhone shrinks it for the
         keyboard): the sheet's fixed box has moved with it already, so the
         new reading is taken at once (.kb-now), not glided to, or the sheet
         would hop up above the keyboard and back down to it. Over a page
         that keeps its size, the sheet glides with the keyboard (social.css). */
      if (moved) wrap.classList.add('kb-now');
      if (kb) wrap.style.setProperty('--' + name, kb + 'px');
      else wrap.style.removeProperty('--' + name);
      if (moved) {
        void wrap.offsetHeight;
        var done = function () { wrap.classList.remove('kb-now'); };
        requestAnimationFrame(done);
        setTimeout(done, 100);
      }
    }
    function frame() {
      raf = 0;
      read();
      if (Date.now() < until) raf = requestAnimationFrame(frame);
    }
    function watch() {
      read();
      until = Date.now() + REREAD_MS;
      if (!raf) raf = requestAnimationFrame(frame);
      while (late.length) clearTimeout(late.pop());
      [250, 700, REREAD_MS + 500].forEach(function (ms) { late.push(setTimeout(read, ms)); });
    }
    if (vv) {
      vv.addEventListener('resize', watch);
      vv.addEventListener('scroll', watch);
    }
    window.addEventListener('resize', watch);
    wrap.addEventListener('focusin', watch);
    wrap.addEventListener('focusout', watch);
    return { watch: watch, read: read };
  }

  window.SocialKeyboard = keyboardFor;

  /* KEPT ON THIS DEVICE WHILE IT IS BEING MADE (window.SocialKept). What Make
   * holds has been since Nov 28 (the Bluesky diagnostic's first fix, the
   * owner's "yes"); since Dec 21 everything (the owner, of the drawings the Pad
   * was losing over a page: "You are finding so many things, maybe look
   * harder?"). What the site's own pages are holding is put here as it changes,
   * each under its own name: Make's post, a draw-back on one post, a comment on
   * one page, the words of a post being edited, your profile's. For this person
   * alone (`data-keep`, their public id: two people who sign in on one browser
   * never see each other's), in IndexedDB, since a drawing with a photo or
   * music is more than localStorage holds; for a fortnight. Where storage is
   * refused (a private window) everything works as it did, and nothing is kept.
   *
   *   SocialKept.put(what, record)     SocialKept.drop(what)
   *   SocialKept.get(what) -> the record, or null
   *   `what` '' is Make's own post; get and drop take another person's key
   *   next ('~out', what was made signed out, taken in once: compose.js).
   *
   * A STORE THAT DOES NOT ANSWER NEVER HOLDS A DOOR SHUT: an iPhone's has gone
   * quiet for a page's whole life, with no error. get says null after a second
   * and a half, and hands what comes later than that to `late`, its last word.
   *
   * THE STORE IS OPENED AS THE PAGE STARTS, not as it goes: the last words are
   * written while the page is being taken away, and a store opened then never
   * answered in time. The drawing in an editor is its own to keep (Skribl's
   * lib/composekeep.js; keep, below).
   *
   * TWO TABS, ONE SHELF, NOTHING LOST (Dec 23). Each name held one record, and
   * the last tab to write it won: Make open in two tabs, a line typed in each,
   * and the first was gone with nothing said. Now a page signs what it puts
   * (a line in localStorage, which a page can read as it goes) and puts over a
   * record only where it is its own or one it was given by get. Where it is
   * another tab's that this page never showed, this page's goes beside it
   * (`<name>~<page>`) and the other is left whole. get gives them back as one:
   * the name's own record, and under its words the words that waited beside
   * it, each once (a drawing or a quote of theirs only where the first has
   * none); what waited is let go when this page next puts or drops what it
   * was given. drop lets go of this page's own alone. Only what has words is
   * kept beside (a post, a comment, an edit); your profile's fields are one
   * record still, the last typed in.
   *
   * THE LAST WORDS ARE IN THE NOTE TOO (Dec 23). A put goes to a store that
   * answers later, and a page that is going does not wait for it: one try in
   * forty here, a line typed in Make and the page left at once (Back, inside
   * the wait every letter restarts) was in neither place: its note signed, its
   * record never written. A drawing in an editor was never at risk (Skribl's
   * keeper writes it into its own note as its page goes); the site's words
   * were. So what a put says goes into its note as well, at once: whole where
   * it is small, without its drawing where it is not (`~left` names what the
   * store alone holds), and get gives the note's where the store has nothing
   * newer. ONLY WHERE THE STORE ANSWERS: a page it never answered is given
   * nothing, as before, so no page owns (puts over, or lets go of) a record
   * it was not shown whole. What such a page had typed is in its note all the
   * same, and the next page the store answers is given it.
   *
   * WHERE THE PHONE CAN KEEP NOTHING, THE PAGE'S OWN HISTORY ENTRY DOES (Dec 23,
   * the grid's square "a post being written x storage full": a phone that is
   * full refuses every write, to the store and to the note alike; a line
   * typed in Make was gone with the page, and nothing was said). A page's
   * place in the tab's history can hold a little, and needs no storage: so
   * what a put says (as its note would say it: its words, never a drawing)
   * goes there when, and only when, both the store and the note refused it.
   * It is there after a reload and after Back to this page, for as long as
   * the tab lives; not after the app is closed. ONLY THEN: a record the store
   * or the note took is theirs alone, so nothing posted or let go elsewhere
   * ever comes back out of an entry; a put they take again lets the entry's
   * go, and so does drop. `SocialKept.held(state)` gives a page that writes
   * its own entry (a profile's tabs) the same state with what is held here.
   *
   *   SocialKept.once(kept, typed) -> what a box shows when kept words come
   *   back to it over words already there: EACH ONCE. What is there may be the
   *   kept words themselves: a browser puts a field's words back as it comes
   *   Back to a page, the kept ones were put over them, and one line stood
   *   twice (Make put away, a post looked at, Back: since Dec 21). */
  window.SocialKept = (function () {
    var DAYS = 14, WAIT = 1500, made = doc.getElementById('composeSheet'), who = (made && made.getAttribute('data-keep')) || '';
    var db = null;
    /* TWO TABS (above): this page among them; who signed each record; the
       record this page was last given or put, by its signature; what waited
       beside it that this page was given too; and where this page has a
       record of its own beside one. */
    var me = Math.random().toString(36).slice(2) + Date.now().toString(36);
    var SIGN = 'blooby_kept:', seen = {}, took = {}, beside = {};
    function signed(k) { try { return JSON.parse(window.localStorage.getItem(SIGN + k) || 'null'); } catch (e) { return null; } }
    /* What a put says, for its note: each part that is small; a drawing, or
       anything else too big for a note, is the store's alone and is named. */
    var NOTE_MAX = 16000;
    function noted(rec) {
      var out = {}, left = [];
      Object.keys(rec).forEach(function (f) {
        var j;
        try { j = JSON.stringify(rec[f]); } catch (e) { j = null; }
        if (j === undefined) return;
        if (j !== null && j.length <= NOTE_MAX) out[f] = rec[f]; else left.push(f);
      });
      if (left.length) out['~left'] = left;
      return out;
    }
    function sign(k, at, rec) {
      var bare = JSON.stringify({ tab: me, at: at }), full = bare;
      if (rec) {
        try {
          var j = JSON.stringify({ tab: me, at: at, last: noted(rec) });
          if (j.length <= 2 * NOTE_MAX) full = j;
        } catch (e) { /* its signature alone */ }
      }
      try { window.localStorage.setItem(SIGN + k, full); return true; } catch (e) {
        /* No room for the words: its signature alone, as it was; no storage: one record, as it was. */
        try { if (full !== bare) { window.localStorage.setItem(SIGN + k, bare); return false; } } catch (e2) { /* none */ }
      }
      return false;
    }
    /* THE PAGE'S OWN HISTORY ENTRY (above): what it holds for a name, and
       putting it there or letting it go, every other thing the entry's state
       says left as it is. */
    var ENTRY = 'bloobyKept';
    function entry(k) {
      try { var st = window.history.state; return (st && st[ENTRY] && st[ENTRY][k]) || null; } catch (e) { return null; }
    }
    function held(state) {
      var out = {}, st = null;
      try { st = window.history.state; } catch (e) { st = null; }
      if (state && typeof state === 'object') Object.keys(state).forEach(function (f) { out[f] = state[f]; });
      if (st && st[ENTRY] && !out[ENTRY]) out[ENTRY] = st[ENTRY];
      return out;
    }
    function toEntry(k, val) {
      try {
        if (!val && !entry(k)) return;
        var out = held(window.history.state), all = {};
        Object.keys(out[ENTRY] || {}).forEach(function (f) { all[f] = out[ENTRY][f]; });
        if (val) all[k] = val; else delete all[k];
        if (Object.keys(all).length) out[ENTRY] = all; else delete out[ENTRY];
        window.history.replaceState(out, '');
      } catch (e) { /* an entry that takes nothing: not kept, as before */ }
    }
    function fromEntry(k) {
      var e = entry(k), out = {};
      if (!e || !e.last || !(e.at > Date.now() - DAYS * 864e5)) return null;
      Object.keys(e.last).forEach(function (f) { if (f !== '~left') out[f] = e.last[f]; });
      (e.last['~left'] || []).forEach(function (f) { out[f] = null; });
      out.at = e.at;
      return out;
    }
    /* The store's record, or its note's where the store never had that put
       (THE LAST WORDS, above): what the note left to the store is the store's
       still, where it has any. */
    function newest(rec, n) {
      if (!n || !n.last || (rec && rec.at >= n.at)) return rec;
      var out = {}, left = n.last['~left'] || [];
      Object.keys(n.last).forEach(function (f) { if (f !== '~left') out[f] = n.last[f]; });
      left.forEach(function (f) { out[f] = rec && rec[f] !== undefined ? rec[f] : null; });
      out.at = n.at;
      return out;
    }
    function unsign(k) { try { window.localStorage.removeItem(SIGN + k); } catch (e) { /* none */ } }
    function mine(k) { var n = signed(k); return !n || n.tab === me || seen[k] === n.tab + '/' + n.at; }
    function waiting(k) {
      var out = [], pre = SIGN + k + '~';
      try {
        for (var i = 0; i < window.localStorage.length; i++) {
          var x = window.localStorage.key(i);
          if (x && x.indexOf(pre) === 0 && x !== pre + me) out.push(x.slice(SIGN.length));
        }
      } catch (e) { /* no storage: nothing waits */ }
      return out;
    }
    /* The name's own record with what waited beside it: their words under its
       own, each once; their drawing or quote only where it has none. */
    function join(base, others) {
      others.forEach(function (o) {
        if (!base) { base = o; return; }
        var a = base.words || '', b = o.words || '';
        if (b.trim() && a.indexOf(b) < 0) base.words = a + (a.trim() ? '\n' : '') + b;
        ['att', 'drawing', 'quoted'].forEach(function (f) { if (!base[f] && o[f]) base[f] = o[f]; });
      });
      return base;
    }
    function shelf(go, none) {
      function on(d) {
        var os;
        try { os = d.transaction('kept', 'readwrite').objectStore('kept'); } catch (e) { return false; }
        go(os);
        return true;
      }
      if (!who || !window.indexedDB) { none(); return; }
      if (db && on(db)) return;
      db = null;
      try {
        var r = window.indexedDB.open('blooby-compose', 1);
        r.onupgradeneeded = function () { r.result.createObjectStore('kept'); };
        r.onsuccess = function () {
          var d = db = r.result;
          d.onversionchange = function () { d.close(); if (db === d) db = null; };
          d.onclose = function () { if (db === d) db = null; };
          if (!on(d)) none();
        };
        r.onerror = none;
      } catch (e) { none(); }
    }
    function nothing() { /* refused: it works as it did */ }
    function key(what, as) { return (as || who) + (what ? '/' + what : ''); }
    /* Asked for now, not once the page has had time to answer. */
    function now(os) { try { if (os.transaction.commit) os.transaction.commit(); } catch (e) { /* it commits by itself */ } }
    shelf(nothing, nothing);
    return {
      put: function (what, rec) {
        rec.at = Date.now();
        var k = key(what), own = k + '~' + me, at = rec.at;
        /* Over the name's own record where it is this page's; else beside it. */
        var to = typeof rec.words !== 'string' || mine(k) ? k : own;
        var let_ = to === k ? (took[k] || []).concat(beside[k] ? [own] : []) : [];
        /* Refused by the store (it cannot be opened, or its write is thrown
           out: a phone that is full) AND by the note: the entry (above). */
        var noteTook = false, storeRefused = false;
        function refused() { storeRefused = true; if (!noteTook) toEntry(to, { at: at, last: noted(rec) }); }
        shelf(function (os) {
          var tx = os.transaction;
          try {
            os.put(rec, to);
            let_.forEach(function (x) { os.delete(x); });
          } catch (e) { refused(); return; }
          tx.addEventListener('abort', refused);
          tx.addEventListener('complete', function () { toEntry(to, null); });
          now(os);
        }, refused);
        noteTook = sign(to, at, rec);
        if (noteTook) toEntry(to, null);
        else if (storeRefused) toEntry(to, { at: at, last: noted(rec) });
        if (to === k) {
          seen[k] = me + '/' + at;
          let_.forEach(unsign);
          took[k] = [];
          beside[k] = false;
        } else beside[k] = true;
      },
      /* `as`: another person's key (what was made signed out), taken in once. */
      drop: function (what, as) {
        var k = key(what, as), own = k + '~' + me, all = !!as || mine(k);
        var let_ = (all ? [k].concat(took[k] || []) : []).concat([own]);
        shelf(function (os) { let_.forEach(function (x) { os.delete(x); }); now(os); }, nothing);
        let_.forEach(unsign);
        let_.forEach(function (x) { toEntry(x, null); });
        if (all) { took[k] = []; delete seen[k]; }
        beside[k] = false;
      },
      get: function (what, as, late) {
        return new Promise(function (ok) {
          var k = key(what, as), gone = false, t = setTimeout(function () { gone = true; ok(fromEntry(k)); }, WAIT);
          /* Nothing in the store or its note: what this page's own entry
             holds, where they had refused it (above). */
          function say(rec) {
            clearTimeout(t);
            if (!rec && !gone) rec = fromEntry(k);
            if (!gone) ok(rec);
            else if (rec && late) late(rec);
          }
          function fresh(rec) { return !!rec && rec.at > Date.now() - DAYS * 864e5; }
          shelf(function (os) {
            var g = os.get(k);
            g.onsuccess = function () {
              var n = signed(k), rec = newest(g.result || null, n), names = waiting(k), left = names.length, found = [];
              if (rec && !fresh(rec)) { os.delete(k); unsign(k); rec = null; }
              seen[k] = n ? n.tab + '/' + n.at : '';       // given to this page: its own to put over
              took[k] = [];
              if (!left) { say(rec); return; }
              names.forEach(function (x) {
                var a = os.get(x);
                a.onsuccess = a.onerror = function (e) {
                  if (e && e.type === 'error') e.preventDefault();   // one that cannot be read never undoes the rest
                  var r = newest(e && e.type === 'error' ? null : a.result || null, signed(x));
                  if (fresh(r) && typeof r.words === 'string') found.push({ k: x, rec: r });
                  else { os.delete(x); unsign(x); }          // nothing there to give
                  if (--left) return;
                  found.sort(function (p, q) { return p.rec.at - q.rec.at; });
                  took[k] = found.map(function (f) { return f.k; });
                  say(join(rec, found.map(function (f) { return f.rec; })));
                };
              });
            };
            g.onerror = function () { say(null); };
          }, function () { say(null); });
        });
      },
      held: held,
      /* Kept words coming back to a box that holds words already: each once
         (above). There already: the kept ones; typed on from them: what is
         typed; else both, the kept ones first. */
      once: function (kept, typed) {
        kept = kept || '';
        typed = typed || '';
        var k = kept.trim(), t = typed.trim();
        if (!t) return kept;
        if (!k) return typed;
        if (k.indexOf(t) >= 0) return kept;         // there already (as two tabs' same words are, join above)
        if (t.indexOf(k) === 0) return typed;       // typed on from it
        return kept + '\n' + typed;
      }
    };
  })();

  /* THE EDITOR, OVER THE PAGE: Skribl's Pad or Flip in compose mode, in a
   * frame over the page, for your face (profile.js) and for a post (posts.js).
   * Skribl's lib/composehost.js is the editor's side of it (the frame's
   * address set on the first open and never in the page, a drawing reopened
   * the one it handed back, messages checked by origin both ways); this is the
   * page's: it glides up over the page and back down (a desk's card rises a
   * little as it fades in), under Reduce Motion it fades where it sits
   * (social.css, .facepad), and nothing here sets a position on a timer.
   * While it is up the page behind is inert and still, and closing gives
   * focus back to where the person was. The editor brings its own ×; a tap
   * beside a desk's card puts it away, the drawing kept in it.
   *
   *   var over = SocialPadOverlay(wrap, { editor, openers, onDone, onReady, onAway, onLost });
   *                            // editor: 'flip' for Flip's; the Pad when not said
   *   over.open(back, side)    // back: what takes focus when it goes; side:
   *                            // 'bloob', its words' side up, ready to write,
   *                            // or 'skribl', the drawing's (composehost side)
   *   over.guide(file, back)   // a face's photo to trace (composehost guide)
   *   over.openDraft(id, back) // a saved draft on its canvas (the composer's
   *                            // Yours; composehost openDraft)
   *   over.underlay(o, back)   // draw back: a drawing faint under the pen
   *                            // ({payload, first}; composehost underlay)
   *   over.help(back)          // the editor with its own How it works
   *                            // showing (the site's How it works page)
   *   over.art(o)              // post as art, offered in the editor's Post
   *                            // sheet (composehost art; o null takes it back)
   *   over.refuse(words)       // the art could not be posted: its sheet says why
   *   over.keep(what)          // what it is about to be opened for ('post', a
   *                            // comment on this page): kept as it is drawn, for
   *                            // this person, and back when it is opened for
   *                            // that again (composehost keep). Said first
   *   over.forget(what, made)  // posted, sent or taken out: what that editor
   *                            // ('pad', 'flip'; neither said, both) made of
   *                            // it is kept no more
   *   over.sheet(back, on)     // the editor with its own Post sheet open on
   *                            // its drawing (Wrap it again, a Change), at
   *                            // the row `on` says: 'speed', 'wrap', 'words',
   *                            // or 'paper', the Wrap row on its papers (a
   *                            // drawing's "Wrapping paper" line)
   *
   * `onDone(payload, preview, hasAudio, lines)`: a drawing handed back, with
   * where a viewer starts and what shows before Play in a few words
   * (composehost's `lines`; compose.js says them under a draw-back).
   * `onArt(payload, preview, title, made)`: art chosen where it was offered,
   * and which editor made it; the
   * overlay stays up while the composer posts it (compose.js).
   *
   * `wrap` is the overlay (.facepad: its scrim, its sheet, its frame, and the
   * editor's address in data-compose); `openers` are marked aria-expanded.
   * `onAway` is called when it is put away WITHOUT a drawing handed back: the
   * editor's own × (composehost's cancel) or a tap beside a desk's card. The
   * composer closes its sheet with it when a draft's tile on the page opened
   * the two together (compose.js). */
  function padOver(wrap, o) {
    o = o || {};
    if (!wrap || !window.SkriblComposeHost) return null;
    var frame = wrap.querySelector('.facepad-frame');
    var scrim = wrap.querySelector('.facepad-scrim');
    var openers = o.openers || [];
    var behind = [doc.querySelector('body > .top'), doc.querySelector('body > .nav'), doc.getElementById('main')];
    var from = null, timer = 0, open = false, was = [];
    /* HOW IT WORKS, ASKED FOR (help, below): the editor is asked for its own
       help once it can hear. `heard`: the editor in the frame has said ready
       since the frame last took an address, so it can be asked at once;
       otherwise the asking waits for that ready. */
    var heard = false, wantHelp = false, wantSheet = false, sheetOn = null;
    /* THE PHONE'S OWN STOPWATCH, FOR AN EDITOR OVER THE PAGE (THE PHONE'S OWN
       STOPWATCH, below: window.SocialPace, there on a screen a finger works
       and nowhere else). The longest wait on the site is this one, and no
       page is opened by it, so the page that is left counts it: from the tap
       that asked for the editor until the editor said it was ready, with
       the two moments between read off the frame's own record (it is this
       site's own address): when it was asked for, and when its first byte
       came. A NEW EDITOR ALONE: one already in the frame comes up at once,
       and that is no wait. Not counted if the page was out of sight at any
       moment of it. The kind is the editor's name, pad or flip; nothing of
       what it was opened for. */
    var paceAt = 0, paceSeen = true;
    function paceFrom() {
      var P = window.SocialPace;
      paceAt = 0;
      if (!P) return;
      var now = P.clock(), tap = P.tap();
      paceAt = tap && now - tap >= 0 && now - tap < 1500 ? tap : now;
      paceSeen = doc.visibilityState === 'visible';
    }
    doc.addEventListener('visibilitychange', function () { if (doc.visibilityState !== 'visible') paceSeen = false; });
    function paceCount() {
      var P = window.SocialPace, from = paceAt, p = null, nav = null;
      paceAt = 0;
      if (!P || !from || !paceSeen) return;
      try { p = frame.contentWindow.performance; nav = p.getEntriesByType('navigation')[0]; } catch (e) { return; }
      if (!nav || nav.type !== 'navigate' || !p.timeOrigin) return;
      P.send(o.editor === 'flip' ? 'flip' : 'pad', p.timeOrigin - from, nav.responseStart, p.now());
    }
    function askHelp() {
      wantHelp = false;
      /* One message, to this page's own origin, as composehost's are. */
      try { frame.contentWindow.postMessage({ type: 'skribl:compose:help' }, window.location.origin); }
      catch (e) { /* the frame is gone: nothing to ask */ }
    }
    /* THE EDITOR'S OWN POST SHEET, ASKED FOR (sheet, below): after its
       drawing is laid in (composehost sends `load` first, on ready and on a
       reopen alike), so the sheet opens on it. */
    function askSheet() {
      wantSheet = false;
      try { frame.contentWindow.postMessage({ type: 'skribl:compose:sheet', on: sheetOn }, window.location.origin); }
      catch (e) { /* the frame is gone: nothing to ask */ }
    }
    /* Whatever `go` does to the frame: a new editor has not said ready yet
       (composehost open says whether it is one: another address, or opened for
       something else), and its veil is over it until it has. */
    function moved(go) {
      var was = pad.fresh();
      go();
      /* ...and it is watched for from here (THE EDITOR THAT DID NOT COME,
         below): the overlay came up inside go(), while the editor before
         this one still counted as heard, so its own watch did not start. */
      if (pad.fresh() !== was) { heard = false; wrap.classList.remove('is-ready'); paceFrom(); if (open) watch(); }
    }
    /* WHOSE IT IS goes with what it is for: the person's public id, or nobody's
       ('~out'), as Make keeps what it holds (compose.js KEPT). */
    function forWhom(what) {
      var made = doc.getElementById('composeSheet'), who = made ? made.getAttribute('data-keep') : '';
      return who && what ? who + '/' + what : '';
    }

    /* The page behind goes inert while it is up, and comes back as it was:
       opened from a sheet (a phone's comment box), the page stays inert
       behind the sheet once the editor goes. */
    function mark(on) {
      for (var i = 0; i < openers.length; i++) {
        /* (Two doors to one editor, Make's Draw and its Bloob: the one that was pressed.) */
        if (openers[i].hasAttribute('aria-expanded')) openers[i].setAttribute('aria-expanded', on && !(o.apart && from && from !== openers[i]) ? 'true' : 'false');
      }
      for (var j = 0; j < behind.length; j++) {
        if (!behind[j]) continue;
        if (on) { was[j] = behind[j].hasAttribute('inert'); behind[j].setAttribute('inert', ''); }
        else if (!was[j]) behind[j].removeAttribute('inert');
      }
    }

    /* The page behind holds where it stands while the editor is up (social.css
       body.facepad-open: fixed at its own scroll, which a phone cannot move to
       show what is typed), and is put back at that scroll once it has gone. */
    /* IN THE APP'S FRAME the body is the page that scrolls: it is held by
       overflow alone (social.css), which keeps its place, and is put back
       there should anything have moved it. */
    var held = null;
    function hold() {
      if (held !== null) return;
      held = window.SocialScroll.y();
      if (!window.SocialScroll.frame) doc.body.style.setProperty('--facepad-held', (-held) + 'px');
      doc.body.classList.add('facepad-open');
    }
    function letGo() {
      doc.body.classList.remove('facepad-open');
      doc.body.style.removeProperty('--facepad-held');
      if (held === null) return;
      var y = held;
      held = null;
      if (window.SocialScroll.frame) { if (Math.abs(doc.body.scrollTop - y) > 1) doc.body.scrollTop = y; return; }
      try { window.scrollTo({ top: y, behavior: 'instant' }); } catch (e) { window.scrollTo(0, y); }
    }

    function settle() {
      if (open) return;
      clearTimeout(timer);
      wrap.hidden = true;
      wrap.classList.remove('is-closing');
      letGo();
    }

    /* THE EDITOR THAT DID NOT COME (walked Dec 24, Make with no signal: a tap
       on Draw left "Opening the Pad…" over the whole screen with nothing to
       press, and in the Home Screen app, which has no Back, the one way out
       was to close the app). The overlay had no way out of its own: the
       editor's × is the way, and it was the editor that had not come.

       WHAT IS IN THE FRAME CAN BE ASKED, the frame being this site's own
       address. inside() says: 'none', nothing has come yet (the frame still
       holds the blank it started with); 'coming', an editor's page (it says
       so as it is read, window.SKRIBL_COMPOSE), or a page still on its way;
       'other', a page that has come whole and is no editor (a page saying
       there is no signal, or that the site is busy); 'lost', the browser's
       own error page, which a script may not read at all.

       1. THE FRAME HAS LOADED AND NO EDITOR IS IN IT ('other', 'lost'):
          nothing is going to say ready. The overlay is put away as a tap
          beside it would, the host says why in its own line (`onLost`: Make
          and the comment box are sheets, and stand over the toast) or else
          the toast does, in the site's one sentence for it (the overlay's
          data-lost: site_words.network), and the frame is
          emptied, so the next tap asks for the editor afresh (composehost
          loads again whenever the frame is not at the address it set). ONLY
          THE FRAME: what the host and the editor each keep of a drawing (the
          module's own copy, the editor's note of what is being drawn) is not
          touched, so a drawing opened to be changed is on the canvas the
          next time the editor comes.
       2. THE WAIT GOES ON: nothing has come after LATE_MS (a signal too weak
          to load or to fail; a browser that says nothing of a frame that
          failed), or an editor's page has come and has not said ready after
          SLOW_MS (its page arrived and one of its files did not, so it will
          never say so; twice the longest open measured on a slow phone).
          The veil offers Back, above the frame, which puts it away the same
          and says nothing: the person chose. It goes again if the editor
          says ready after all.
       Looked at again every two seconds while it is up and unheard. */
    var LATE_MS = 6000, SLOW_MS = 12000, AGAIN_MS = 2000, late = 0, back = null, since = 0;
    /* An editor at another site's address could not be asked anything (a
       script may read its own site's pages alone), and every page in the
       frame would read as lost: there, only the long wait's Back. */
    var ours = false;
    try { ours = new URL(wrap.getAttribute('data-compose') || '', window.location.href).origin === window.location.origin; }
    catch (e) { /* no address to read: not ours to ask */ }
    function inside() {
      var w;
      try {
        w = frame.contentWindow;
        if (!w || !w.location || w.location.href === 'about:blank') return 'none';
        if (w.SKRIBL_COMPOSE || w.document.readyState !== 'complete') return 'coming';
        return 'other';
      } catch (e) { return ours ? 'lost' : 'coming'; }
    }
    function unwatch() {
      clearTimeout(late);
      late = 0;
      wrap.classList.remove('is-late');
    }
    function away(say) {
      var words = wrap.getAttribute('data-lost');
      unwatch();
      if (!open) return;
      pad.close();
      try { frame.setAttribute('src', 'about:blank'); } catch (e) { /* nothing to empty */ }
      if (o.onAway) o.onAway();
      if (!say || !words) return;
      /* SAID WHERE IT CAN BE SEEN: a host that is itself a sheet (Make, a
         phone's comment box) stands over the toast, so it says the words in
         its own line (`onLost`); anywhere else, the toast. */
      if (o.onLost) o.onLost(words);
      else if (window.SocialToast) window.SocialToast.rise(words, { plain: true });
    }
    function look(loaded) {
      var is;
      if (!open || heard) { unwatch(); return; }
      is = inside();
      if (is === 'lost' || is === 'other') { away(true); return; }
      /* Only the long wait shows Back: a look made because the frame loaded
         (the blank it is cleared to loads too) changes nothing here. */
      if (!loaded) {
        wrap.classList.toggle('is-late', is === 'none' || Date.now() - since >= SLOW_MS);
        late = setTimeout(look, AGAIN_MS);
      }
    }
    function watch() {
      unwatch();
      if (heard) return;
      since = Date.now();
      late = setTimeout(look, LATE_MS);
    }
    frame.addEventListener('load', function () { look(true); });
    (function () {
      var sheet = wrap.querySelector('.facepad-sheet'), word = wrap.getAttribute('data-back');
      if (!sheet || !word) return;
      back = doc.createElement('button');
      back.type = 'button';
      back.className = 'btn facepad-back';
      back.textContent = word;
      back.addEventListener('click', function () { away(false); });
      sheet.appendChild(back);
    })();

    /* What it is called, and what its veil says while it comes, by which side of the paper it opens on (data-name-bloob, data-wait-bloob). */
    var sheetEl = wrap.querySelector('.facepad-sheet'), waitEl = wrap.querySelector('.facepad-wait'), named = sheetEl && sheetEl.getAttribute('aria-label'), waits = waitEl && waitEl.textContent;
    function saysFor(side) {
      if (sheetEl && named) sheetEl.setAttribute('aria-label', wrap.getAttribute('data-name-' + side) || named);
      if (waitEl) waitEl.textContent = wrap.getAttribute('data-wait-' + side) || waits;
    }

    var pad = window.SkriblComposeHost.create({
      editor: o.editor,
      bloob: wrap.hasAttribute('data-bloob'),      // (its posts take a drawing's own words: _compose.html)
      frame: frame,
      src: wrap.getAttribute('data-compose'),
      onOpen: function () {
        if (open) return;
        open = true;
        clearTimeout(timer);
        wrap.classList.remove('is-closing');
        wrap.hidden = false;
        hold();
        /* Read a size, so the glide starts from where the sheet rests closed. */
        void wrap.offsetHeight;
        wrap.classList.add('is-open');
        mark(true);
        try { frame.focus({ preventScroll: true }); } catch (e) { /* not focusable yet */ }
        watch();
      },
      onClose: function () {
        if (!open) return;
        open = false;
        unwatch();
        wrap.classList.add('is-closing');
        wrap.classList.remove('is-open');
        mark(false);
        if (from && from.getClientRects().length && from.focus) from.focus({ preventScroll: true });
        from = null;
        clearTimeout(timer);
        timer = setTimeout(settle, SETTLE_MS);
      },
      onReady: function () {
        heard = true;
        unwatch();
        wrap.classList.add('is-ready');
        paceCount();
        if (wantHelp) askHelp();
        if (wantSheet) askSheet();
        if (o.onReady) o.onReady();
      },
      onDone: function (payload, preview, hasAudio, lines) { if (o.onDone) o.onDone(payload, preview, hasAudio, lines); },
      onArt: o.onArt ? function (payload, preview, title, made) { o.onArt(payload, preview, title, made); } : null,
      onCancel: function () { if (o.onAway) o.onAway(); }
    });

    if (scrim) {
      scrim.addEventListener('transitionend', function (e) { if (e.target === scrim && !open) settle(); });
      scrim.addEventListener('click', function () {
        var up = open;
        pad.close();
        if (up && o.onAway) o.onAway();
      });
    }

    /* One opening of it: what takes the focus after, no help asked for, and the side of the paper it is for, if it is for one. */
    function begins(back, side) { from = back || null; wantHelp = false; pad.side(side); saysFor(side); }

    return {
      pad: pad,
      open: function (back, side) {
        begins(back, side);
        moved(function () { pad.open(); });
      },
      guide: function (file, back) { begins(back); moved(function () { pad.guide(file); }); },
      openDraft: function (id, back) {
        begins(back); heard = false;
        wrap.classList.remove('is-ready');
        paceFrom();
        pad.openDraft(id);
      },
      underlay: function (o, back) {
        begins(back); heard = false;
        wrap.classList.remove('is-ready');
        paceFrom();
        pad.underlay(o);
      },
      /* The editor, with its own How it works showing: asked at once when
         the editor in the frame can hear already, else at its ready. */
      help: function (back) {
        begins(back);
        wantHelp = true;
        moved(function () { pad.open(); });
        if (heard) askHelp();
      },
      /* WRAP IT AGAIN, inside an edit (compose.js EDITING), and a Change
         under a draw-back (compose.js WHAT IT SHOWS): the editor with its
         own Post sheet open on the drawing, the Wrap row first. */
      sheet: function (back, on) {
        begins(back);
        wantSheet = true;
        /* `on`: 'paper' opens it on its papers (a drawing's "Wrapping paper"
           line, the owner's C, Dec 12), 'words' at who its words are for
           (Make's line for them, Dec 29); anything else, as it opens. */
        sheetOn = /^(speed|wrap|paper|words)$/.test(on) ? on : null;
        moved(function () { pad.open(); });
        if (heard) askSheet();
      },
      art: function (x) { pad.art(x); },
      refuse: function (words) { pad.refuse(words); },
      keep: function (what) { pad.keep(forWhom(what)); },
      forget: function (what, made) { var k = forWhom(what); if (k) pad.forget(k, made); },
      /* Art kept, not posted (compose.js SIGNED OUT): the editor's sheet goes
         away, then the editor, as the scrim puts it away. */
      kept: function () { pad.kept(); },
      close: function () { pad.close(); },
      isOpen: function () { return open; }
    };
  }

  window.SocialPadOverlay = padOver;

  /* THE ONE PILL (window.SocialPill): the tint under the chosen option of
   * every .fo-seg on the site (Home's Following | Everyone, the Gallery's two,
   * your lists' Followers | Following, the composer's Drafts | Drawings).
   * Here since the composer, whose picker carries one on every page; it was
   * follows.js's, which reads it from here now, as explore.js and compose.js
   * do. Placed from the rendered boxes, to the hundredth of a pixel (as
   * Skribl's lib/segslider.js places the Gallery's): the first time, and
   * `now`, put there; after that it glides (social.css), and is put there
   * under Reduce Motion. Until it is placed, the chosen option wears the tint
   * itself. choose() presses an option and glides the tint to it. */
  function place(seg, now) {
    var pill = seg.querySelector('.fo-slider'), btn = seg.querySelector('button[aria-pressed="true"]');
    var g = seg.getBoundingClientRect(), b = btn ? btn.getBoundingClientRect() : null;
    if (!pill || !b || !b.width || !g.width) { seg.removeAttribute('data-pill'); return; }
    var x = Math.round((b.left - g.left - seg.clientLeft - (parseFloat(getComputedStyle(pill).left) || 0)) * 100) / 100;
    var w = Math.round(b.width * 100) / 100;
    var first = now || !seg.hasAttribute('data-pill');
    if (first) pill.style.transition = 'none';
    pill.style.transform = 'translateX(' + x + 'px)';
    pill.style.width = w + 'px';
    if (first) {
      seg.setAttribute('data-pill', '');
      void pill.offsetWidth;
      pill.style.transition = '';
    }
  }
  function choose(seg, btn) {
    Array.prototype.forEach.call(seg.querySelectorAll('button'), function (b) {
      b.setAttribute('aria-pressed', b === btn ? 'true' : 'false');
    });
    place(seg, false);
  }
  window.SocialPill = { choose: choose, place: place };
  /* Watched, so a pill in a sheet that ships hidden, a late font or a turned
     phone still has its tint where its option is. */
  Array.prototype.forEach.call(doc.querySelectorAll('.fo-seg'), function (seg) {
    var wide = 0;
    function again() {
      var w = seg.getBoundingClientRect().width;
      place(seg, !wide || !w);
      wide = w;
    }
    if (window.ResizeObserver) new ResizeObserver(again).observe(seg);
    again();
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(again);
  });

  /* SETTINGS' PILL, WHERE A SHEET HOLDS ONE (window.SocialSwitch): the tint
   * under the pressed choice of a .theme-switch outside Settings: "Who can
   * draw back", in the composer and in your own post's ⋯ (_who.html; the
   * owner's "All yes to everything", Nov 20). Settings' own two place theirs
   * as they always have (you.js, push.js); this is their place(), word for
   * word, so the three move alike: from the rendered boxes, to the hundredth
   * of a pixel; the first time it fades in where it belongs and never
   * slides in; after that it slides (social.css, 0.26s), and under Reduce
   * Motion it is put there. press() presses a choice and moves the tint;
   * says() writes the line under it from the words that line carries. */
  function swPlace(sw, first) {
    var pill = sw.querySelector('.theme-pill');
    var on = sw.querySelector('button[aria-pressed="true"]');
    var g = sw.getBoundingClientRect(), b = on ? on.getBoundingClientRect() : null;
    if (!pill || !b || !b.width || !g.width) { sw.removeAttribute('data-pill'); return; }
    var x = Math.round((b.left - g.left - sw.clientLeft - (parseFloat(getComputedStyle(pill).left) || 0)) * 100) / 100;
    if (first) pill.style.transition = 'opacity 0.18s ease';
    pill.style.transform = 'translateX(' + x + 'px)';
    pill.style.width = (Math.round(b.width * 100) / 100) + 'px';
    if (first) {
      sw.setAttribute('data-pill', '');
      void pill.offsetWidth;
      pill.style.transition = '';
    }
  }
  function swPress(sw, choice, first) {
    Array.prototype.forEach.call(sw.querySelectorAll('button[data-choice]'), function (b) {
      b.setAttribute('aria-pressed', b.getAttribute('data-choice') === choice ? 'true' : 'false');
    });
    swPlace(sw, first || !sw.hasAttribute('data-pill'));
  }
  function swSays(line, choice) {
    if (line) line.textContent = line.getAttribute('data-says-' + choice) || '';
  }
  /* Watched, so a late font or a turned phone still has its tint where its
     choice is (put there, never slid: nothing was chosen). */
  function swWatch(sw) {
    if (!window.ResizeObserver) return;
    var wide = 0;
    new ResizeObserver(function () {
      var w = sw.getBoundingClientRect().width;
      if (w && (sw.hasAttribute('data-pill') ? wide && w !== wide : true)) swPlace(sw, true);      // (or its tint for the first time: it was not on the screen)
      wide = w;
    }).observe(sw);
  }
  window.SocialSwitch = { place: swPlace, press: swPress, says: swSays, watch: swWatch };

  /* ---- a drawing's own ground, where the page was not told it --------------
   * A DRAWING'S BOX IS ITS OWN PAPER TO ITS EDGE (A of "The Drawing's Edge", the
   * owner, Nov 21): a post's card and its page are told the drawing's ground
   * by the site (--plate-ground, _post.html). A draft in Make or in the
   * comment box, and How it works' examples, are drawings handed to the
   * player as they are: the page was never told, and their box kept the
   * waiting lilac round the picture. The player knows the ground it paints
   * (ground(), inlineplayer.js), so the box's wrapper takes it from there:
   * the one spelling a page may use (#rgb or #rrggbb, validation._ground's
   * rule: a drawing's own words never reach the page's CSS as anything but a
   * colour), and nothing when there is none to say or no drawing any more. */
  window.SocialGround = function (wrap, player) {
    if (!wrap) return;
    var g = player && typeof player.ground === 'function' ? player.ground() : null;
    if (typeof g === 'string' && /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/i.test(g)) wrap.style.setProperty('--plate-ground', g.toLowerCase());
    else wrap.style.removeProperty('--plate-ground');
  };

  /* TIMES, IN THE PERSON'S OWN (window.SocialWhen): every <time data-when>
   * under `root` said as the site says a time: "now", "35m", "2h", "3d", then
   * the day ("Nov 3"); data-when="at", the day and the hour ("Nov 10 at 8:20
   * PM"). Here, not in posts.js, so any page can say them (follows: your
   * own page's lists, where Skribl's Gallery leaves no room for posts.js).
   * The words are the page's ([data-word="now"], [data-word="at"]). */
  function word(key) {
    var w = doc.querySelector('[data-word="' + key + '"]');
    return w ? w.textContent : '';
  }
  /* A day or an hour in the person's own way, its writer made once and kept:
     asked of the date itself (toLocaleDateString), the browser makes a new
     one for every time on the page. And a day only where one is said. */
  var WRITERS = {};
  function said_(kind, o, d) { return (WRITERS[kind] = WRITERS[kind] || new Intl.DateTimeFormat(undefined, o)).format(d); }
  window.SocialWhen = function (root) {
    var now = Date.now(), year = new Date(now).getFullYear();
    function day(d) {
      return d.getFullYear() === year ? said_('day', { month: 'short', day: 'numeric' }, d)
        : said_('year', { month: 'short', day: 'numeric', year: 'numeric' }, d);
    }
    Array.prototype.forEach.call((root || doc).querySelectorAll('time[data-when]'), function (t) {
      var d = new Date(t.getAttribute('datetime'));
      if (isNaN(d)) return;
      if (t.getAttribute('data-when') === 'at') {
        t.textContent = word('at').split('{day}').join(day(d))
          .split('{time}').join(said_('time', { hour: 'numeric', minute: '2-digit' }, d));
        return;
      }
      var mins = Math.floor((now - d) / 60000);
      t.textContent = mins < 1 ? word('now') : mins < 60 ? mins + 'm' : mins < 1440 ? Math.floor(mins / 60) + 'h'
        : mins < 10080 ? Math.floor(mins / 1440) + 'd' : day(d);
    });
  };

  /* THE THEME, ON A PAGE THE BACK BUTTON BRINGS BACK WHOLE (the bfcache):
     a choice made while it was away (Settings, the Pad's or Flip's own menu,
     another tab) never reached it, so it takes the one chosen now, through
     Skribl's own theme code (lib/theme.js), as the page comes back. */
  window.addEventListener('pageshow', function (e) {
    var T = window.SkriblTheme;
    if (e.persisted && T) T.apply(T.get());
  });

  /* THE BAR STAYS AT THE SCREEN'S FOOT (the owner, Nov 21, from the Home
     Screen app, with two pictures of Home: "When I scroll the bottom menu
     scrolls too?", then "That's a big bug and messes up other stuff like
     full screen play"). In both pictures the bar sat where the first
     screenful ends, to the pixel, and rode the page; the strip at the app's
     top edge had gone with it. That morning both were in place, and nothing
     merged between touches either.

     IT IS AN IPHONE'S OWN FAULT (WebKit 297779 and 300523; Apple's forum
     thread 800125; iOS 26, and reported back in iOS 27's betas): after its
     keyboard has been up, the phone can go on taking the foot of the screen
     for covered. The visual viewport then stays shorter than the window, or
     offset in it, with no keyboard there, and everything pinned to the
     screen (the bar, a post's answer bar, a sheet, a post's full screen) is
     laid out that far from its edge and rides the page, until the app is
     closed and opened again. No rule of the stylesheet can undo it.

     SO THE PAGE WATCHES FOR IT AND ASKS THE PHONE TO MEASURE AGAIN: one
     pixel of scroll and back, which one person reports puts it right in a
     Home Screen app on an iPhone. NOT SEEN HERE: this box has no iPhone
     engine, so what is checked is that the page does this, and only then;
     the owner's phone says whether the phone listens.
       - only where a finger works the screen (a desk's scrollbar makes the
         same numbers honestly), and only on a page that scrolls (on one that
         does not, nothing can ride);
       - never while words are being typed (the keyboard is really there
         then), nor with the page pinched larger;
       - never with a finger down, and only once the page has been at rest a
         moment (a scroll from here would stop a glide);
       - three times at the most for one stuck spell, so a phone this does
         not cure is left alone. A new spell: a keyboard going, the page
         shown again, and the phone stuck DIFFERENTLY (short or offset by
         another amount, as it is from one place in the page to the next:
         the report that this works asks once for each such shift).
     On a healthy page nothing happens at all.

     AND THE KEYBOARD IS PUT AWAY BEFORE THE APP CHANGES PAGE: a form that
     really goes (Edit profile's Save), the page going away, and the
     composer's Post (compose.js, through SocialViewport.drop). Changing
     page with it still up is one way a phone is reported left like this. */
  var STUCK_REST_MS = 150, STUCK_TRIES = 3, STUCK_BACK_MS = 50;
  function typing(el) {
    if (!el || el === doc.body || el === doc.documentElement) return false;
    var tag = el.tagName;
    if (tag === 'TEXTAREA' || tag === 'IFRAME' || el.isContentEditable) return true;
    return tag === 'INPUT' && !/^(?:button|checkbox|color|file|hidden|image|radio|range|reset|submit)$/i.test(el.type || '');
  }
  function viewportStuck() {
    var vv = window.visualViewport;
    if (!vv || Math.abs((vv.scale || 1) - 1) > 0.01) return false;
    return vv.offsetTop > 0.5 || window.innerHeight - vv.height > 1;
  }
  function dropKeyboard() {
    var a = doc.activeElement;
    if (a && a.tagName !== 'IFRAME' && typing(a) && a.blur) a.blur();
  }
  (function watchViewport() {
    var rest = 0, back = 0, tries = 0, fingers = 0, how = '';
    function settle() {
      rest = 0;
      var byFinger = false;
      try { byFinger = window.matchMedia('(pointer: coarse)').matches; } catch (e) { /* a desk, then */ }
      if (!byFinger) return;
      if (!viewportStuck()) { tries = 0; how = ''; return; }
      var vv = window.visualViewport;
      var now = Math.round(vv.offsetTop) + '/' + Math.round(window.innerHeight - vv.height);
      if (now !== how) { how = now; tries = 0; }
      if (tries >= STUCK_TRIES || fingers || typing(doc.activeElement)) return;
      var page = doc.scrollingElement || doc.documentElement;
      if (page.scrollHeight - window.innerHeight < 2) return;
      tries++;
      var step = window.scrollY > 0 ? -1 : 1;
      window.scrollBy(0, step);
      clearTimeout(back);
      back = setTimeout(function () { window.scrollBy(0, -step); }, STUCK_BACK_MS);
    }
    function wait() { clearTimeout(rest); rest = setTimeout(settle, STUCK_REST_MS); }
    function anew() { tries = 0; wait(); }
    function touched(e) { fingers = e.touches ? e.touches.length : 0; wait(); }
    var vv = window.visualViewport, quiet = { passive: true, capture: true };
    if (vv) {
      vv.addEventListener('resize', wait);
      vv.addEventListener('scroll', wait);
    }
    window.addEventListener('scroll', wait, { passive: true });
    window.addEventListener('pageshow', anew);
    doc.addEventListener('visibilitychange', anew);
    doc.addEventListener('focusout', anew, true);
    doc.addEventListener('touchstart', touched, quiet);
    doc.addEventListener('touchend', touched, quiet);
    doc.addEventListener('touchcancel', touched, quiet);
    wait();
  })();
  /* A PRESS THAT SHOWS (social.css): iOS applies :active on a touch only on a page that
     listens for touchstart. The viewport's watch above listens too; this one says why. */
  doc.addEventListener('touchstart', function () {}, { passive: true });
  doc.addEventListener('submit', function (e) { if (!e.defaultPrevented) dropKeyboard(); });
  window.addEventListener('pagehide', dropKeyboard);
  window.SocialViewport = { stuck: viewportStuck, drop: dropKeyboard };

  /* ACTIVITY'S DOT GOES AS YOU LOOK (notifications): a tap on the bell (a
     phone's top) or the rail's Activity lets the dot fade while Activity
     opens (social.css, .is-seen), so a page the back button brings back
     whole has it gone too. Opening Activity is what marks it seen. */
  doc.addEventListener('click', function (e) {
    var a = e.target && e.target.closest ? e.target.closest('a[data-activity]') : null;
    if (a) a.classList.add('is-seen');
  });

  /* THE ☰ ON A PHONE (the quick-patterns mock; the owner's "Yes on
     everything", Nov 13): the site's own sheet (_menu.html), the ⋯'s, rising
     from the bottom, focus on its first row. A row picked (a link, or Sign
     out's form) goes, and the sheet goes down as it does, so the page the
     back button brings back has it closed. Esc, a tap outside it, its grip
     and a swipe down close it, giving the ☰ its focus back; it has no
     Cancel (the owner's "B, equal lines", Nov 14), as the Pad's menu has
     none. */
  var siteMenu = doc.getElementById('siteMenu');
  var menuBtn = doc.querySelector('[data-site-menu]');
  if (siteMenu && menuBtn) {
    var menuApi = sheetFor(siteMenu, {
      openers: [menuBtn], doorCloses: false,
      first: function () { return siteMenu.querySelector('.post-act'); }
    });
    menuBtn.addEventListener('click', function (e) {
      e.preventDefault();
      menuApi.open(menuBtn);
    });
    siteMenu.addEventListener('click', function (e) {
      if (e.target.closest('a.post-act, button.post-act[type="submit"]')) menuApi.close(true);
    });
    homeScreen(siteMenu, menuApi, menuBtn);
  }

  /* BLOOBY ON THE HOME SCREEN (the owner, Nov 15: "Let's do the home icon so
     I can get full screen on my iPhone"). The ☰'s two rows start hidden
     (_menu.html), and this says which one this phone gets, if either
     (Blooby's icon only since Dec 13: round nine's Skribl row and its card
     went, item 14 of "totally integrated"):
       - opened from the Home Screen (navigator.standalone, or the standalone
         display the site's manifest asks for): Reload, as there is no browser
         bar to reload with;
       - an iPhone or an iPad in a browser tab (iPadOS says it is a Mac, so a
         Mac with a touch screen counts): Add to Home Screen, which lets the ☰
         go down and the steps rise (_homescreen.html), giving the ☰ its
         focus back when they close;
       - anywhere Chrome offers its own install (beforeinstallprompt, as on
         Android): Add to Home Screen, which asks Chrome; gone once installed;
       - a desk, or a browser that offers nothing: neither. */
  function homeScreen(menu, menuApi, menuBtn) {
    var add = doc.getElementById('siteAddHome');
    var reload = doc.getElementById('siteReload');
    var steps = doc.getElementById('homeSteps');
    if (!add || !reload) return;
    var nav = window.navigator;
    var installed = nav.standalone === true;
    try { installed = installed || window.matchMedia('(display-mode: standalone)').matches; } catch (e) { /* none */ }
    var apple = /iP(hone|od|ad)/.test(nav.userAgent || '') || (nav.platform === 'MacIntel' && nav.maxTouchPoints > 1);
    if (installed) {
      reload.hidden = false;
      reload.addEventListener('click', function () {
        menuApi.close(true);
        window.location.reload();
      });
      return;
    }
    if (apple && steps) {
      var stepsApi = sheetFor(steps, { first: function () { return steps.querySelector('.btn-primary'); } });
      add.hidden = false;
      add.addEventListener('click', function () {
        menuApi.close(true);
        var icon = steps.querySelector('img');
        if (icon) icon.loading = 'eager';
        stepsApi.open(menuBtn);
      });
      return;
    }
    var offer = null;
    window.addEventListener('beforeinstallprompt', function (e) {
      e.preventDefault();
      offer = e;
      add.hidden = false;
    });
    window.addEventListener('appinstalled', function () { offer = null; add.hidden = true; });
    add.addEventListener('click', function () {
      if (!offer) return;
      menuApi.close(true);
      offer.prompt();
      offer = null;
      add.hidden = true;
    });
  }

  var make = doc.getElementById('makeSheet');
  if (!make) return;
  var openers = doc.querySelectorAll('[data-make]');
  var api = sheetFor(make, { openers: openers });
  for (var i = 0; i < openers.length; i++) {
    openers[i].addEventListener('click', function (e) {
      e.preventDefault();
      api.open(e.currentTarget);
    });
  }
})();

/* A ROW'S ARROWS, WITH A MOUSE (the owner's "yes", Nov 30, to "the drawbacks
 * scroll with finger, but no way on with a mouse?"; post.html, social.css
 * .row-arrows). A row that scrolls sideways has its back and on on its title's
 * line ([data-row-arrows] names the row): each is shown only where there is
 * more that way, read as the row scrolls and as the window changes, so a
 * finger's swipe and the keyboard's own scroll keep them true too. A click
 * glides the row on by the tiles that are whole on the screen, the snap
 * settling it on a tile's start; under Reduce Motion it is put there. The
 * arrow that has gone with its way's end hands its focus to the other, so the
 * keyboard is never left on nothing. A finger keeps the swipe: the arrows are
 * shown only with a mouse (social.css), and a page without one has nothing
 * here to do. */
(function () {
  'use strict';
  var doc = document;
  function still() {
    try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (err) { return false; }
  }
  Array.prototype.forEach.call(doc.querySelectorAll('[data-row-arrows]'), function (pair) {
    var row = doc.getElementById(pair.getAttribute('data-row-arrows'));
    var back = pair.querySelector('[data-row-prev]'), on = pair.querySelector('[data-row-next]');
    if (!row || !back || !on) return;
    function off(btn, gone) {
      if (gone === btn.hasAttribute('data-off')) return;
      if (gone) {
        btn.setAttribute('data-off', '');
        var other = btn === back ? on : back;
        if (doc.activeElement === btn && !other.hasAttribute('data-off')) other.focus();
      } else {
        btn.removeAttribute('data-off');
      }
    }
    function read() {
      var end = row.scrollWidth - row.clientWidth;
      off(back, row.scrollLeft <= 1);
      off(on, row.scrollLeft >= end - 1);
    }
    function step(dir) {
      var first = row.firstElementChild;
      var gap = parseFloat(getComputedStyle(row).columnGap) || 0;
      var each = first ? first.getBoundingClientRect().width + gap : row.clientWidth;
      var by = Math.max(each, Math.floor((row.clientWidth - each / 2) / each) * each);
      row.scrollBy({ left: dir * by, behavior: still() ? 'auto' : 'smooth' });
    }
    back.addEventListener('click', function () { step(-1); });
    on.addEventListener('click', function () { step(1); });
    row.addEventListener('scroll', read, { passive: true });
    window.addEventListener('resize', read);
    read();
  });
})();

/* ---- a name on every icon, on a desk (round eight's B): Skribl's own tip
 * (lib/tooltip.js), the Pad's and Flip's, for the whole page. It stands down
 * by itself on a phone, where there is no hover (a tip on a tap would cover
 * what was just pressed); the words are the templates' (data-tip). */
if (window.SkriblTooltip) window.SkriblTooltip.init();

/* ---- a tile's line, its plays folded under its time where it runs out of room
 * THE TILE'S LINE (the owner's L3, Dec 6; _gallery.html gallery_tile,
 * social.css .gal-line): "▸ 15 sec · 1.2k plays" under the name, nothing on
 * the drawing, with the drawing's whole count (the owner's B, Nov 30, on
 * every tab). Where the time and the plays are wider than the line leaves
 * them, the plays go under the time and the mark stays on the time's line:
 * the line's words read on one line at the line's own width, in whatever face
 * the device draws, then said as data-fold="one" or "two" (the owner's "yes
 * to both": two lines, and the whole count). Until it is read the line's
 * words are not painted (social.css), so they never jump from one shape to
 * the other. Read before a tile's first frame (a ResizeObserver's first call
 * comes before the paint), again when the tile changes width (a turned phone,
 * a wider window), for every tile a page adds (the next page, a tab, Make's
 * own drawings), and once the fonts are in. The tile is what is watched: its
 * width is the line's room, and the line's own height changes with the fold. */
(function () {
  'use strict';
  var doc = document;
  function lines(root) {
    if (root.nodeType !== 1) return [];
    var out = Array.prototype.slice.call(root.querySelectorAll('.gal-line[data-fold]'));
    if (root.matches('.gal-line[data-fold]')) out.push(root);
    return out;
  }
  if (!window.ResizeObserver || !window.MutationObserver) {
    lines(doc.body).forEach(function (l) { l.setAttribute('data-fold', 'one'); });
    return;
  }
  function fold(tiles) {
    var read = [];
    tiles.forEach(function (t) {
      var l = t.querySelector(':scope > .gal-line[data-fold]'), said = l && l.querySelector(':scope > .gal-said');
      if (said && t.clientWidth) read.push([l, said]);
    });
    // One layout for them all: each line's words on one line, read, then folded or not.
    read.forEach(function (r) { r[0].setAttribute('data-fold', ''); });
    var two = read.map(function (r) { return r[1].scrollWidth > r[1].clientWidth + 0.5; });
    read.forEach(function (r, i) { r[0].setAttribute('data-fold', two[i] ? 'two' : 'one'); });
  }
  var watch = new ResizeObserver(function (seen) {
    fold(seen.map(function (e) { return e.target; }));
  });
  lines(doc.body).forEach(function (l) { watch.observe(l.parentNode); });
  // A line added and taken away again before this reads it (a copy laid out
  // to be measured, a tab's tiles swapped twice in one go) has no tile left
  // to watch: it is passed by, never observed.
  new MutationObserver(function (changes) {
    changes.forEach(function (c) {
      Array.prototype.forEach.call(c.addedNodes, function (n) {
        lines(n).forEach(function (l) { if (l.parentNode) watch.observe(l.parentNode); });
      });
      Array.prototype.forEach.call(c.removedNodes, function (n) {
        lines(n).forEach(function (l) { if (l.parentNode) watch.unobserve(l.parentNode); });
      });
    });
  }).observe(doc.body, { childList: true, subtree: true });
  if (doc.fonts && doc.fonts.ready) {
    doc.fonts.ready.then(function () { fold(lines(doc.body).map(function (l) { return l.parentNode; })); });
  }
})();

/* ---- THE TV'S TIP (the owner's "All yes", Dec 19, to the top-bar mock):
 * BloobToob's way in moved from a chip at the end of Home's row (and beside
 * the Gallery's title) to a TV at the top of the page, beside the ☰. Once,
 * the first time the TV shows on this phone, a tip under it says where it
 * went and what it is ("BloobToob lives here now: drawings, one after
 * another."; its words are base.html's). ONCE: kept on this phone
 * (localStorage) as it shows, so a reload never shows it again; where
 * nothing can be kept, it never shows rather than shows every time.
 * NEVER IN THE WAY: taps go through it (social.css), so a finger meant for
 * the pill under it lands there; it goes at the first touch, key or scroll,
 * or after six seconds, in a fade. Not over the splash: it waits for the
 * splash to go. A desk has no TV at its top (its rail says BloobToob), so it
 * never shows there. */
(function () {
  'use strict';
  var doc = document, tip = doc.querySelector('[data-tv-tip]');
  var tv = tip && doc.querySelector('header.top .top-tv');
  if (!tip || !tv) return;
  var KEY = 'blooby.tvTip', SHOW_MS = 6000;
  try { if (window.localStorage.getItem(KEY) === '1') return; } catch (e) { return; }
  var root = doc.documentElement, upT = 0, goneT = 0, shown = false;
  function seen() { var r = tv.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(tv).visibility !== 'hidden'; }
  function go() {
    if (!shown) return;
    shown = false;
    clearTimeout(goneT);
    ['pointerdown', 'keydown', 'scroll'].forEach(function (t) { window.removeEventListener(t, go, true); });
    tip.classList.remove('is-up');
    setTimeout(function () { tip.hidden = true; }, 260);
  }
  function show() {
    if (shown || !seen() || root.classList.contains('is-splashing')) return;
    try { window.localStorage.setItem(KEY, '1'); } catch (e) { return; }
    shown = true;
    tip.hidden = false;
    // Hidden to shown, then up on the next frame, so the fade has a start.
    requestAnimationFrame(function () { requestAnimationFrame(function () { tip.classList.add('is-up'); }); });
    ['pointerdown', 'keydown', 'scroll'].forEach(function (t) { window.addEventListener(t, go, { capture: true, passive: true }); });
    goneT = setTimeout(go, SHOW_MS);
  }
  function soon() { clearTimeout(upT); upT = setTimeout(show, 700); }
  if (root.classList.contains('is-splashing') && window.MutationObserver) {
    var mo = new MutationObserver(function () {
      if (!root.classList.contains('is-splashing')) { mo.disconnect(); soon(); }
    });
    mo.observe(root, { attributes: true, attributeFilter: ['class'] });
  } else {
    soon();
  }
})();

/* THE PHONE'S OWN STOPWATCH (the owner's yes in the three days' brief, Dec 22:
 * "put the phone's own stopwatch beside it there (tap to painted, by page,
 * totals only ...) and chase what the phone shows"; running.py PHONE, and
 * Running Blooby's two rows for it). The server answers a page in under a
 * tenth of a second; what a tap costs is on the way to the phone and on it,
 * and only the phone can count that.
 *
 * WHAT IS COUNTED: a tap on a link of the site's, on a screen a finger works,
 * that opens another of the site's pages. The page it leaves keeps when the
 * tap was (this tab's own storage, gone with the tab). The page it opens
 * reads the browser's own record once it has been shown and the phone has
 * nothing else to do: when the page was asked for, when its first byte
 * came, when it was first painted. It sends those three numbers and the
 * KIND of page it is (the page's own word for itself: Home, a post), once.
 *
 * AND THE PAD AND FLIP, OPENED OVER A PAGE (the overlay above, padOver): no
 * page is opened, so the page that is left counts it, from the tap until
 * the editor says it is ready, as the kind `pad` or `flip`. This block
 * gives it the tap's moment and the sending (window.SocialPace); on a desk
 * there is no such thing and nothing is counted.
 *
 * WHAT IS NOT: which page, who, or where; a page reloaded, come back to, or
 * opened some other way than a tap; the app's own launch (its splash is not
 * a page shown); a page that was not in sight the whole while (its paint
 * waits for it to be looked at); a desk. A browser that does not say when
 * it first painted sends nothing. Nothing waits on it and nothing shows:
 * a count that cannot be sent is dropped. */
(function stopwatch() {
  'use strict';
  var doc = document, at = doc.querySelector('meta[name="social-pace"]');
  var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
  var perf = window.performance;
  if (!at || !tokenMeta || !perf || !perf.getEntriesByType || !window.fetch) return;
  if (!(window.matchMedia && window.matchMedia('(pointer: coarse)').matches)) return;
  var KEY = 'blooby.tap', TAP_MOST = 15000;
  var launch = doc.documentElement.classList.contains('is-splashing');
  var unseen = doc.visibilityState !== 'visible';
  doc.addEventListener('visibilitychange', function () { if (doc.visibilityState !== 'visible') unseen = true; });

  // The tap that leaves this page, kept for the page it opens. ON THE CLOCK THE
  // NEXT PAGE IS ASKED ON (where this page began, and how long it has been):
  // the day's clock and that one differ by a few thousandths of a second, and
  // a page asked for two thousandths after its tap was once counted as asked
  // for before it, which is no count.
  function clock() { return perf.timeOrigin ? perf.timeOrigin + perf.now() : Date.now(); }
  // One count, sent: a kind and three numbers that make sense, or nothing.
  function send(page, lead, first, shown) {
    if (lead < 0 && lead > -50) lead = 0;       // the two clocks' own rounding
    if (!(lead >= 0 && lead <= TAP_MOST && first >= 0 && shown > 0 && first <= shown)) return;
    try {
      window.fetch(at.getAttribute('content'), {
        method: 'POST', credentials: 'same-origin', keepalive: true,
        headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tokenMeta.getAttribute('content') },
        body: JSON.stringify({ page: page, lead: Math.round(lead), first: Math.round(first), shown: Math.round(shown) })
      }).catch(function () { /* dropped */ });
    } catch (err) { /* dropped */ }
  }
  // The last tap's own moment, whatever it was on: what a tap opens without
  // leaving the page (an editor over it) is counted from here.
  var tapped = 0;
  window.SocialPace = { clock: clock, tap: function () { return tapped; }, send: send };
  doc.addEventListener('click', function (e) {
    tapped = clock();
    var a = e.target && e.target.closest ? e.target.closest('a[href]') : null;
    if (!a || e.button > 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (a.target && a.target !== '_self') return;
    if (a.origin !== window.location.origin || a.hasAttribute('download')) return;
    try { window.sessionStorage.setItem(KEY, JSON.stringify({ t: clock(), to: a.pathname })); } catch (err) { /* not kept */ }
  }, true);

  // This page's tap, read once and spent, whatever comes of it.
  var rec = null;
  try { rec = JSON.parse(window.sessionStorage.getItem(KEY) || 'null'); window.sessionStorage.removeItem(KEY); } catch (err) { rec = null; }
  if (launch || !rec || rec.to !== window.location.pathname) return;

  function count(paint) {
    var nav = perf.getEntriesByType('navigation')[0];
    if (unseen || !nav || nav.type !== 'navigate' || !perf.timeOrigin) return;
    send(at.getAttribute('data-page'), perf.timeOrigin - rec.t, nav.responseStart, paint.startTime);
  }
  // WHEN IT WAS PAINTED IS THE BROWSER'S TO SAY, AND IT SAYS SO A MOMENT AFTER:
  // a page that is up and idle has not always been told yet (found by its own
  // check, one run in two: asked at once, nothing was there and nothing was
  // sent). So it is waited for, ten seconds at the most; then, with the phone
  // idle, the count goes: it never competes with the page it counts.
  function painted(then) {
    var got = perf.getEntriesByName ? perf.getEntriesByName('first-contentful-paint')[0] : null;
    if (got) { then(got); return; }
    if (!window.PerformanceObserver) return;
    try {
      var t = 0, po = new window.PerformanceObserver(function (list) {
        var e = list.getEntriesByName('first-contentful-paint')[0];
        if (!e) return;
        po.disconnect();
        clearTimeout(t);
        then(e);
      });
      po.observe({ type: 'paint', buffered: true });
      t = setTimeout(function () { po.disconnect(); }, 10000);
    } catch (err) { /* a browser that does not say: nothing is sent */ }
  }
  function soon() {
    painted(function (paint) {
      if (window.requestIdleCallback) window.requestIdleCallback(function () { count(paint); }, { timeout: 4000 });
      else setTimeout(function () { count(paint); }, 1200);
    });
  }
  if (doc.readyState === 'complete') soon();
  else window.addEventListener('load', function () { setTimeout(soon, 0); });
})();

/* ---- BLOOBY'S OWN NO-SIGNAL PAGE (the owner's yes, Dec 24, to D on "Blooby,
 * walked"; social/nosignal.py): with no signal, a tap on a page of Blooby's
 * landed on the phone's own grey error page. A worker behind the site's pages
 * answers a page that cannot be fetched with Blooby's own ("No signal. What
 * you made is safe."), and does nothing else. Asked for here, once the page
 * is up, by the page of somebody signed in (base.html's meta says where it
 * is and what it stands behind).
 *
 * ONLY IN THE HOME SCREEN APP, as Skribl's own is (lib/offline.js, which says
 * why): a browser's tab has the browser's own page for no signal and its own
 * way to try again, and a worker answers a page before anything else that
 * watches the page's requests can. In the app there is no browser around the
 * page, and the phone's error was the whole screen.
 *
 * NOTHING ELSE ON A PAGE MAY LEAN ON IT: the Pad's, Flip's and the Library's
 * pages have Skribl's own, nearer; a browser that will not take one is as it
 * was. */
(function () {
  'use strict';
  var at = document.querySelector('meta[name="social-no-signal"]');
  if (!at || !('serviceWorker' in navigator)) return;
  var app = navigator.standalone === true;
  try { app = app || window.matchMedia('(display-mode: standalone)').matches; } catch (e) { /* no such question: a tab */ }
  if (!app) return;
  function ask() {
    try { navigator.serviceWorker.register(at.getAttribute('content'), { scope: at.getAttribute('data-scope') || '/' }).catch(function () {}); }
    catch (e) { /* a browser that refuses: as it was */ }
  }
  if (document.readyState === 'complete') ask();
  else window.addEventListener('load', ask);
})();
