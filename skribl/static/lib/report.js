/* "Report a problem" — the context, collected once, for both editors.
 *
 * WHY IT EXISTS. There is no error reporting anywhere in Skribl. During a test
 * you find out about problems by being told, and "it didn't work" is not
 * actionable. Every question asked of a tester this session — what version,
 * what browser, what canvas, how many pages, did a draft restore — is
 * answerable by the page itself.
 *
 * WHERE A HOST SAYS A PROBLEM GOES (skribl.set_problem_url; Dec 29), the sheet
 * asks what happened and sends it there, with these details beside it, as they
 * are shown. SKRIBL ALONE SENDS NOTHING: it has no endpoint, and nobody to
 * read one. There it puts the details on the clipboard, for somebody to paste
 * into whatever they were going to say it on, and says so: a button labelled
 * "Send" that only copies would be a lie.
 *
 * PRIVACY. Titles, captions, drawings and audio are deliberately NOT included.
 * A bug report should not quietly carry someone's unpublished work, and the
 * shape of the problem is in the counts, not the content.
 */
(function (global) {
  'use strict';

  /* Captured JS errors. THE REASON THIS EXISTS: a bug reported from a phone
   * ("share does nothing") is unreproducible without the error that caused it,
   * and there is no console on iOS Safari without a Mac and a cable. A silent
   * failure is almost always an exception thrown before a handler was bound —
   * so the exception is the single most useful thing a report can carry.
   *
   * Installed at load, before anything else runs, so it catches failures in
   * the editor scripts themselves. Bounded at 5: a loop that throws every
   * frame would otherwise fill the clipboard with one repeated line. */
  var errors = [];
  function note(kind, msg, where) {
    if (errors.length >= 5) return;
    errors.push(kind + ': ' + msg + (where ? '  @ ' + where : ''));
  }
  global.addEventListener('error', function (e) {
    var where = e.filename
      ? String(e.filename).split('/').pop() + ':' + e.lineno + ':' + e.colno
      : '';
    note('Error', (e.message || 'unknown'), where);
  });
  // console.error/warn too. A missing element or a refused share now names
  // itself through bindEl() and openShareCompose(), and those messages are
  // more useful than the exception that follows them.
  ['error', 'warn'].forEach(function (level) {
    var orig = global.console && global.console[level];
    if (!orig) return;
    global.console[level] = function () {
      try {
        var parts = [];
        for (var i = 0; i < arguments.length; i++) parts.push(String(arguments[i]));
        var msg = parts.join(' ');
        if (msg.indexOf('[skribl]') === 0 || level === 'error') note('console.' + level, msg.slice(0, 200), '');
      } catch (e) { /* logging must never itself throw */ }
      return orig.apply(global.console, arguments);
    };
  });

  global.addEventListener('unhandledrejection', function (e) {
    var r = e.reason;
    note('Unhandled promise', (r && (r.message || r)) || 'unknown', '');
  });

  function safe(fn, fallback) {
    try {
      var v = fn();
      return (v === undefined || v === null) ? fallback : v;
    } catch (e) {
      return fallback;
    }
  }

  /* Reads a top-level `let`/`const` from the editor scripts.
   *
   * `window.NAME` DOES NOT WORK for these, and worse, it silently returns the
   * wrong thing. Top-level `let` never becomes a window property, so
   * `window.CW` is undefined — while `window.frames` is the browser's built-in
   * frame collection and `window.fps` is the element with id="fps", because
   * ids become window properties. The first version of this collector reported
   * "fps: [object HTMLSpanElement]" and no page count at all.
   *
   * Classic scripts share one global lexical scope, so a BARE identifier
   * resolves to the editor's variable. Evaluated through a Function so an
   * undeclared name throws into safe() instead of aborting the collector.
   */
  function lex(name) {
    return safe(function () { return Function('return typeof ' + name +
      " === 'undefined' ? null : " + name)(); }, null);
  }

  function num(v) {
    return (typeof v === 'number' && isFinite(v)) ? v : null;
  }

  function collect() {
    var mode = safe(function () { return global.SKRIBL_MODE; }, 'unknown');
    // The version is rendered into the menu footer from SKRIBL_VERSION, not
    // injected as a global — read it back from the DOM rather than invent one.
    var version = safe(function () {
      var el = document.querySelector('.menu-version');
      return el ? el.textContent.trim() : null;
    }, null);
    var lines = [
      version || 'Skribl (unknown version)',
      'Surface: ' + mode,
      'Page: ' + safe(function () { return location.pathname; }, '?'),
      'Browser: ' + safe(function () { return navigator.userAgent; }, '?'),
      // The media store as the editor sees it (v294): "Saved without media"
      // on a phone is a store write that failed, and this line plus the
      // console.error the write leaves are the only account of why.
      'Media store: ' + safe(function () {
        return (typeof indexedDB === 'undefined' ? 'no IndexedDB; ' : '')
          + (global.skriblMediaStoreState ? global.skriblMediaStoreState() : 'n/a')
          // ...and whether the store itself is answering, and what it last
          // said when it did not (after v317: "I saved a draft and nothing").
          + (global.SkriblDraftStore && global.SkriblDraftStore.state ? '; ' + global.SkriblDraftStore.state() : '');
      }, '?'),
      'Screen: ' + safe(function () { return global.innerWidth + 'x' + global.innerHeight; }, '?')
        + ' @ ' + safe(function () { return global.devicePixelRatio || 1; }, 1) + 'x',
      // WHAT THE PHONE TAKES ITS SCREEN FOR (Nov 21: the owner's bottom bar
      // rode the page in the Home Screen app). An iPhone can go on taking the
      // foot of the screen for covered after its keyboard has gone, and
      // everything pinned to the screen is then laid out for a keyboard that
      // is not there. Nothing on the page shows the numbers that say so, and
      // a phone has no console: how much of the window the visual viewport
      // says is seen, how far down it starts, how far the page is scrolled,
      // and whether this is the Home Screen app. The window asked is the
      // outermost one (an editor opened inside a post is in a frame, and the
      // fault is the whole window's).
      'Viewport: ' + safe(function () {
        var w = safe(function () { return global.top.document ? global.top : global; }, global);
        var v = w.visualViewport;
        var seen = !v ? 'no visual viewport'
          : Math.round(v.height) + ' of ' + w.innerHeight + ' seen, offset ' + Math.round(v.offsetTop)
            + (Math.abs((v.scale || 1) - 1) > 0.01 ? ', zoom ' + Math.round(v.scale * 100) / 100 : '');
        var app = w.navigator.standalone === true
          || !!(w.matchMedia && w.matchMedia('(display-mode: standalone)').matches);
        return seen + ', scrolled ' + Math.round(w.scrollY || 0)
          + (app ? ', Home Screen app' : ', browser tab') + (w !== global ? ', in a frame' : '');
      }, '?')
    ];
    // WHAT THE KEYBOARD DID TO TEXT (the owner's iPhone, Nov 22, the Pad
    // over Make: each letter moved it, and the menu that copies this puts
    // the keyboard away): Text's own readings while its drawer was up
    // (lib/textwrite.js trail), one a line, never the words.
    var typed = safe(function () { return global.SkriblText && global.SkriblText.trail ? global.SkriblText.trail() : ''; }, '');
    if (typed) typed.split('\n').forEach(function (t) { lines.push('Text: ' + t); });
    // ...and to the words on the back of the paper (lib/bloobside.js), the same way: never the words.
    var backs = safe(function () { return global.SkriblSides ? global.SkriblSides.trail() : ''; }, '');
    if (backs) backs.split('\n').forEach(function (t) { lines.push('Bloob: ' + t); });

    // Flip and Pad expose different globals; ask for what each one has and skip
    // the rest rather than reporting a misleading zero.
    var cw = num(lex('CW')), ch = num(lex('CH'));
    if (cw && ch) lines.push('Canvas: ' + Math.round(cw) + 'x' + Math.round(ch));
    var aw = num(lex('authoredW')), ah = num(lex('authoredH'));
    if (aw && ah) lines.push('Canvas: ' + Math.round(aw) + 'x' + Math.round(ah));

    var frameList = lex('frames');
    if (frameList && typeof frameList.length === 'number' && Array.isArray(frameList)) {
      lines.push('Pages: ' + frameList.length);
    }
    var rate = num(lex('fps'));
    if (rate) lines.push('fps: ' + rate);

    // Counts only — never the strokes themselves.
    var points = safe(function () {
      if (Array.isArray(frameList)) {
        return frameList.reduce(function (n, f) {
          return n + ((f && f.strokes && f.strokes.length) || 0);
        }, 0);
      }
      var flat = lex('strokes');
      return Array.isArray(flat) ? flat.length : null;
    }, null);
    if (points !== null) lines.push('Points: ' + points);

    lines.push('Has music: ' + !!(lex('musicData') || lex('musicBuffer')));
    lines.push('Has image: ' + !!lex('bgImage'));
    lines.push('Saved Skribls: ' + safe(function () {
      return global.SkriblPosted ? global.SkriblPosted.list().length : 0;
    }, 0));

    // Last, and clearly separated: this is the part worth reading first when
    // something silently did nothing.
    if (errors.length) {
      lines.push('');
      lines.push('--- JS errors (' + errors.length + ') ---');
      for (var i = 0; i < errors.length; i++) lines.push(errors[i]);
    } else {
      lines.push('JS errors: none');
    }

    return lines.join('\n');
  }

  function init(opts) {
    opts = opts || {};
    var sheet = document.getElementById(opts.sheetId || 'reportSheet');
    var overlay = document.getElementById(opts.overlayId || 'reportOverlay');
    var body = document.getElementById('reportDetails');
    var copyBtn = document.getElementById('reportCopy');
    var closeBtn = document.getElementById('reportClose');
    var openers = [].slice.call(document.querySelectorAll('[data-skribl-report]'));
    if (!overlay || !body) return null;

    /* SENT TO THE HOST. What is sent is what is shown. Sent, the sheet says so where it was pressed; not sent, the words stay where they are, and are
       still there the next time the sheet is opened, until they have gone. */
    var form = document.getElementById('reportForm'), words = document.getElementById('reportWords'), say = document.getElementById('reportSay'),
        sendBtn = document.getElementById('reportSend'), sent = document.getElementById('reportSent'), going = false, Swipe = global.SkriblSheetSwipe;
    function overKeys() { if (form && Swipe && Swipe.overKeys) Swipe.overKeys(overlay, sheet); }
    var SAYS = { nothing: 'Tell us what happened first.', limited: 'That\u2019s a few today already. Try again tomorrow?', no: 'That didn\u2019t go. Your words are still here; try again in a moment.' };
    function tell(why) { say.textContent = SAYS[why] || SAYS.no; say.hidden = false; }
    if (form) {
      words.addEventListener('input', function () { say.hidden = true; });
      if (/Mobi/.test(navigator.userAgent)) sheet.querySelector('[data-what]').textContent = 'Your phone';
      form.addEventListener('submit', function (e) {
        e.preventDefault();
        if (going) return;
        if (!words.value.trim()) { tell('nothing'); words.focus(); return; }
        going = true; say.hidden = true; sendBtn.textContent = 'Sending\u2026';
        var stop = global.AbortController ? new AbortController() : null, late = setTimeout(function () { if (stop) stop.abort(); }, 20000);
        var done = function () { going = false; sendBtn.textContent = 'Send'; clearTimeout(late); };
        fetch(sheet.getAttribute('data-tell'), { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, signal: stop ? stop.signal : undefined,
          body: JSON.stringify({ words: words.value, details: body.textContent, place: global.SKRIBL_MODE === 'flip' ? 'flip' : 'pad' }) })
          .then(function (r) { return r.json().catch(function () { return {}; }); })
          .then(function (d) {
            done();
            if (!d.ok) return tell(d.error);
            words.value = ''; form.hidden = true; sent.hidden = false;
            var named = sent.querySelector('[data-named]'); if (named) named.hidden = !d.named;
            sent.focus();
          }, function () { done(); tell('no'); });
      });
      document.getElementById('reportDone').addEventListener('click', close);
      words.addEventListener('focus', function () { setTimeout(overKeys, 100); });
      if (global.visualViewport) ['resize', 'scroll'].forEach(function (t) { global.visualViewport.addEventListener(t, overKeys); });
    }

    function open() {
      body.textContent = collect();
      if (form) { form.hidden = false; sent.hidden = true; if (!words.value.trim()) say.hidden = true; }      // (what did not go last time still says so, over its words)
      if (sheet && window.SkriblSheetSwipe) window.SkriblSheetSwipe.cancelSlide(sheet);
      overlay.hidden = false;
      overKeys();
      overlay.classList.add('open');
      if (window.SkriblModal) window.SkriblModal.open(sheet);
      if (form) sheet.focus({ preventScroll: true });      // (calm: a phone's keyboard comes when the field is touched, not before)
    }
    function close() {
      // The dim fades as .open goes; the sheet eases down, then hides
      // (lib/sheetswipe.js).
      overlay.classList.remove('open');
      if (window.SkriblModal) window.SkriblModal.close(sheet);
      var gone = function () { overlay.hidden = true; };
      if (sheet && window.SkriblSheetSwipe) window.SkriblSheetSwipe.slideOut(sheet, { done: gone });
      else gone();
    }

    openers.forEach(function (b) {
      b.addEventListener('click', function (e) { e.preventDefault(); open(); });
    });
    if (closeBtn) closeBtn.addEventListener('click', close);
    overlay.addEventListener('click', function (e) { if (e.target === overlay) close(); });
    // A phone's bottom sheet swipes down like every other (lib/sheetswipe.js).
    if (sheet && window.SkriblSheetSwipe) window.SkriblSheetSwipe.attach(sheet, { handle: sheet.querySelector('.menu-handle'), close: close });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !overlay.hidden) close();
    });

    if (copyBtn) {
      copyBtn.addEventListener('click', function () {
        var text = body.textContent;
        var done = function () {
          copyBtn.textContent = 'Copied';
          clearTimeout(copyBtn._t);
          copyBtn._t = setTimeout(function () { copyBtn.textContent = 'Copy details'; }, 1600);
        };
        // navigator.clipboard needs a secure context and can reject; the
        // selection fallback is what makes this work on a plain-http test box.
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, function () { selectFallback(); });
        } else {
          selectFallback();
        }
        function selectFallback() {
          var r = document.createRange();
          r.selectNodeContents(body);
          var sel = global.getSelection();
          sel.removeAllRanges();
          sel.addRange(r);
          try { document.execCommand('copy'); done(); }
          catch (e) { copyBtn.textContent = 'Select and copy'; }
        }
      });
    }

    return { open: open, close: close, collect: collect };
  }

  global.SkriblReport = { init: init, collect: collect };
})(window);
