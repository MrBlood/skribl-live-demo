/* First-use hints — one short toast the first time a control is used.
 *
 * WHY THESE AND NOT MORE TOOLTIPS. A tooltip answers "what is this button".
 * Some things need "and here is how you drive it", which is too long to hover
 * over and is only wanted once. Magnify is the example that prompted this: the
 * button zooms, but zooming to a PARTICULAR spot needs scroll or space-drag,
 * and that was documented only in the help drawer under a separate heading —
 * findable only if you already knew to look.
 *
 * SHOWN ONCE, EVER, PER HINT. A hint that reappears is an interruption. Seen
 * hints persist in localStorage, and the whole system has an off switch,
 * because someone who knows the app should not be taught it again.
 *
 * FAILS QUIET. If localStorage is unavailable — Safari private mode throws on
 * access, not just on write — hints simply show every time rather than the
 * editor breaking. A teaching aid must never be load-bearing.
 */
(function (global) {
  'use strict';

  var SEEN_KEY = 'skribl_hints_seen_v1';
  var OFF_KEY = 'skribl_hints_off_v1';
  var DURATION = 6200;    // long enough to read two clauses, not long enough to nag

  var el = null, timer = null;

  function read(key) {
    try { return global.localStorage.getItem(key); } catch (e) { return null; }
  }
  function write(key, val) {
    try { global.localStorage.setItem(key, val); return true; } catch (e) { return false; }
  }

  function seen() {
    var raw = read(SEEN_KEY);
    if (!raw) return {};
    try {
      var o = JSON.parse(raw);
      return (o && typeof o === 'object') ? o : {};
    } catch (e) { return {}; }
  }

  function isEnabled() { return read(OFF_KEY) !== '1'; }

  function setEnabled(on) {
    write(OFF_KEY, on ? '0' : '1');
    if (!on) hide();
    return on;
  }

  /* Forgetting what has been seen is what makes the toggle useful twice: turn
   * hints back on and you actually get them again, rather than a setting that
   * silently does nothing because every hint is already marked seen. */
  function reset() {
    write(SEEN_KEY, '{}');
    write(OFF_KEY, '0');
  }

  function ensure() {
    if (el) return el;
    el = document.createElement('div');
    el.className = 'skribl-hint';
    el.setAttribute('role', 'status');
    el.hidden = true;
    document.body.appendChild(el);
    return el;
  }

  /* Run when THIS hint goes away, whichever way it goes -- timer, tap, or a
     later hint replacing it. It exists so a caller can tie something visual to
     the toast's lifetime without duplicating the dwell arithmetic: the stamp
     spotlight used a hard-coded 6000 while an action hint dwells DURATION * 2,
     so the ring went out six seconds before the sentence explaining it did. */
  var onHide = null;
  var currentKey = null;
  /* hide(key): put the toast away only if it is THAT hint. A canvas press
     dismisses the intro ("New here?") because the person has answered it by
     drawing — but the same press must not kill a hint that is about the
     canvas, such as the page-move or selection hints. The key says which. */
  function hide(key) {
    if (key && key !== currentKey) return;
    currentKey = null;
    clearTimeout(timer);
    var cb = onHide; onHide = null;
    if (cb) { try { cb(); } catch (e) {} }
    if (el) { el.classList.remove('in'); }
    // Wait out the fade before hiding, or it vanishes instead of fading.
    setTimeout(function () { if (el && !el.classList.contains('in')) el.hidden = true; }, 220);
  }

  /* key  - stable id; the hint shows once per key, forever
   * text - one or two clauses. Longer than that belongs in the help drawer.
   * opts - optional { action: { label, onClick } }. An ACTION hint is a normal
   *        auto-dismissing toast that also carries a tappable link (e.g.
   *        "How it works ->") for anyone who wants the full explanation. It
   *        replaces the v205 "panel" variant, which was a large non-dismissing
   *        pointer-events:none box: the pointer vanished behind it, and its
   *        size/z-index made it easy to leave a dead zone over the toolbar.
   *        Small, timed, tap-to-dismiss, with an optional deeper link. */
  /* opts.onHide - called when this toast goes away, for anything that has to
   *        live exactly as long as it does.
   * opts.icon - raw SVG markup shown before the text, aria-hidden. Lift it from
   *        the control being described rather than drawing it again.
   * opts.under - an element: the toast hangs just below it with its caret on
   *        the element's middle (styles.css .skribl-hint--under).
   * opts.into - the open sheet that element is in: the toast is put in it, so
   *        it is over what the sheet holds. One of the page's own stays under
   *        every sheet (styles.css .skribl-hint), and would be said to nobody. */
  function show(key, text, opts) {
    if (!key || !text || !isEnabled()) return false;
    var s = seen();
    if (s[key]) return false;
    s[key] = 1;
    write(SEEN_KEY, JSON.stringify(s));

    var action = opts && opts.action;
    onHide = (opts && typeof opts.onHide === 'function') ? opts.onHide : null;
    var node = ensure(), home = (opts && opts.into) || document.body;
    if (node.parentNode !== home) home.appendChild(node);
    node.classList.remove('skribl-hint-panel');   // v205 variant, retired
    // Anchored hints hang under the header's right edge (the ⋯ / info cluster
    // they point at) instead of floating over the canvas. Toggled per show()
    // because the node is reused by every hint.
    var anchored = !!(opts && opts.anchor === 'top-right');
    node.classList.toggle('skribl-hint--anchored', anchored);
    /* opts.under: an element the hint is about. The toast hangs below it, its
       caret on the element's middle (Pad's first take: "Tap Done" pointing
       at Done). Placed once it is laid out, below. */
    var under = (opts && opts.under && opts.under.getBoundingClientRect) ? opts.under : null;
    node.classList.toggle('skribl-hint--under', !!under);
    node.style.left = ''; node.style.top = '';
    node.style.removeProperty('--hint-caret-x');
    /* Anchored means under the header's right edge — the HEADER's, not the
       browser window's. The app is a 720px column centred with margin auto, so
       on a wide window `right: 14px` hung the toast in the gutter beside the
       column it was pointing at (v287 audit SK-BUG-008). Read the header's
       rect at show time; the stylesheet's 14px is the fallback for a surface
       without one. */
    node.style.right = '';
    if (anchored) {
      var hdr = document.querySelector('.header');
      if (hdr) {
        var hr = hdr.getBoundingClientRect();
        if (hr.width) node.style.right = Math.max(14, Math.round(global.innerWidth - hr.right + 14)) + 'px';
      }
    }
    currentKey = key;
    clearTimeout(timer);
    node.textContent = '';
    /* An optional glyph, shown BEFORE the text. It exists because a hint that
       says "the highlighted button" is describing something the reader still has
       to find: the ring narrows it down, and the picture settles it. Raw SVG
       markup, aria-hidden, so the sentence still reads correctly in speech --
       the caller lifts it from the real control rather than drawing a second
       copy, which is what keeps the two from ever disagreeing. */
    if (opts && opts.icon) {
      var ic = document.createElement('span');
      ic.className = 'skribl-hint-ic';
      ic.setAttribute('aria-hidden', 'true');
      ic.innerHTML = opts.icon;
      node.appendChild(ic);
    }
    var span = document.createElement('span');
    span.className = 'skribl-hint-text';
    span.textContent = text;
    node.appendChild(span);
    if (action && action.label && typeof action.onClick === 'function') {
      var a = document.createElement('button');
      a.type = 'button';
      a.className = 'skribl-hint-action';
      a.textContent = action.label;
      a.onclick = function (e) { e.stopPropagation(); hide(); action.onClick(); };
      node.appendChild(a);
    }
    node.onclick = function () { hide(); };   // tap anywhere on the toast to dismiss
    node.hidden = false;
    // Under its element: 12px below, inside the screen's 16px margins, the
    // caret on the element's middle wherever the margins put the toast.
    if (under) {
      // Measured at the containing block's own left edge: parked at the
      // default 50% the toast shrink-wraps into half the screen and reads two
      // lines narrower. And that edge is not always the screen's: on a desk
      // with classic scrollbars, styles.css's `scrollbar-gutter: stable
      // both-edges` starts it a gutter in (10px here), so a fixed `left` is
      // read back from where 0 lands (less any slide still running).
      node.style.left = '0px'; node.style.top = '0px';
      var r0 = node.getBoundingClientRect(), tf = global.getComputedStyle(node).transform;
      var m = (tf && tf !== 'none' && global.DOMMatrix) ? new global.DOMMatrix(tf) : { m41: 0, m42: 0 };
      var ox = r0.left - m.m41, oy = r0.top - m.m42;
      var u = under.getBoundingClientRect(), w = node.offsetWidth, mid = u.left + u.width / 2;
      var left = Math.round(Math.max(16, Math.min(global.innerWidth - 16 - w, mid - w / 2)));
      node.style.left = (left - ox) + 'px';
      node.style.top = Math.round(u.bottom + 12 - oy) + 'px';
      node.style.setProperty('--hint-caret-x', Math.round(mid - left) + 'px');
    }
    // Only if it is still this hint. One put away before its first frame (a
    // drawer opening just after it, below) would otherwise fade in with its
    // timer already cleared, and stay until someone tapped it.
    global.requestAnimationFrame(function () { if (currentKey === key) node.classList.add('in'); });
    justShown = true;
    setTimeout(function () { justShown = false; }, 0);
    // Longer dwell when there is an action to read + tap; still auto-dismisses.
    timer = setTimeout(hide, action ? DURATION * 2 : DURATION);
    return true;
  }

  /* Two tabs, one setting. The store is already shared between Pad and Flip —
   * a single key, not one per surface — so turning tips off in one place turns
   * them off everywhere. Without this listener the OTHER tab keeps showing the
   * old position until it is reopened, which looks like the switch not working.
   */
  global.addEventListener('storage', function (e) {
    if (e && (e.key === OFF_KEY || e.key === SEEN_KEY)) {
      if (typeof global._skriblSyncHintToggle === 'function') global._skriblSyncHintToggle();
    }
  });

  /* A TIP STEPS ASIDE WHEN SOMETHING OPENS OVER THE PAGE. Flip's intro ("New
   * here?") hangs under the header for twelve seconds on a first visit, and
   * Tune opens in the page rather than as a modal, so opening Tune in that
   * time put the toast ON TOP of its Speed buttons: on a phone a tap on 6, 12
   * or 24 opened the help instead (polish list item 3, read with
   * elementFromPoint). Whatever just opened is what the person is looking at,
   * and they have found their way in. So the tip that was already up when a
   * drawer, sheet or menu opens goes, and a tip shown while one is open stays,
   * because it is about that surface. lib/opensurfaces.js says when something
   * opens, as classes on <html>; without it nothing here changes.
   * A tip shown in the same moment as a drawer opening is about that drawer
   * too, in either order: <html> hears of the drawer a moment later, in
   * opensurfaces.js's observer, and that must not read as the drawer opening
   * over the tip. Every change made in one task is heard before the next
   * task runs, so a timeout of 0 closes that moment. */
  var root = document.documentElement;
  function opened() {
    return root.classList.contains('skribl-covered') || root.classList.contains('skribl-sheet');
  }
  var wasOpen = opened();
  var justShown = false;
  if (global.MutationObserver) {
    new MutationObserver(function () {
      var now = opened();
      if (now && !wasOpen && currentKey && !justShown) hide(currentKey);
      wasOpen = now;
    }).observe(root, { attributes: true, attributeFilter: ['class'] });
  }

  global.SkriblHints = {
    show: show, hide: hide, reset: reset,
    isEnabled: isEnabled, setEnabled: setEnabled,
    // The tip up now, if any: a tip that can wait its turn asks (lib/wetsign.js).
    showing: function () { return currentKey; }
  };
})(window);
