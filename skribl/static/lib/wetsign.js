/* THE PAINT IS STILL MOVING: the drop, and Let it dry (the owner's "All yes",
 * Dec 16, to the alive-canvas mock). One module, the Pad and Flip.
 *
 * THE DROP. A small drop in the water's blue, the recording dot's sibling: it
 * BREATHES while the paint moves (spreading, bleeding, pooling, its rim
 * forming), is an OUTLINE while the paper is only damp (nothing moves, but
 * paint laid on it still bleeds), and is GONE when it is dry. No countdown:
 * drying is no one timer (lib/watercolor.js moving(), busy()). A tap opens
 * the drawer on Let it dry: the Brush tile, with the paper's row shown under
 * any brush until the drawer closes (lib/brushes.js showPaper). The breath is
 * the recording dot's (editor_bar.js): the halo, the drop's ::before, swells
 * and settles every 2.4s, by Web Animations, transform and opacity only,
 * never CSS keyframes, which would ship to the player's stylesheet. Under
 * Reduce Motion, or where a browser cannot animate a ::before, the halo holds
 * still.
 *
 * ONE TIP, ONCE EVER: "Wet paint keeps moving until it dries.", hung under
 * the drop when a line is lifted (or the paper soaked) with the paint wet
 * (lib/hints.js). Never over another tip: the take's says so first, and this
 * one waits for a lift with none showing.
 *
 * LET IT DRY lies in the drawer's paper row, lit while the paint is wet or
 * damp. It dries the paper out, rims and all, as Done does (a moment the
 * drawing keeps, so every replay dries it there), and plays that drying as a
 * one-second time-lapse (lapse, below).
 *
 *   var sign = SkriblWetSign.create({ button, letDry, panel, open })
 *   sign.update('moving' | 'damp' | '', room)   as the water's tick reads it
 *   sign.tip()                            a line lifted, the paper soaked
 *   var lapse = SkriblWetSign.lapse(wc)   lapse.run(until): dry yet?
 *   SkriblWetSign.tile(el, state, label)  a Flip page's tile
 */
(function (global) {
  'use strict';

  var SAY = {
    moving: 'The paint is still moving. Let it dry',
    damp: 'The paper is still damp. Let it dry'
  };
  var TIP = 'Wet paint keeps moving until it dries.';

  function create(o) {
    var btn = o.button, letDry = o.letDry, panel = o.panel, state = null, shown = null, breath = null, tipped = false;
    var still = global.matchMedia ? global.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
    var can = !!(btn && btn.animate && typeof global.KeyframeEffect !== 'undefined' && 'pseudoElement' in global.KeyframeEffect.prototype);

    function breathe() {
      var on = can && shown === 'moving' && !still.matches;
      if (on && !breath) {
        breath = btn.animate([
          { transform: 'scale(0.636)', opacity: 0.533, easing: 'ease-in-out' },
          { transform: 'scale(1)', opacity: 1, easing: 'ease-in-out' },
          { transform: 'scale(0.636)', opacity: 0.533 }
        ], { duration: 2400, iterations: Infinity, pseudoElement: '::before' });
      } else if (!on && breath) { breath.cancel(); breath = null; }
    }
    /* THE DROP'S ROOM OPENS AND CLOSES AS A GLIDE ("No transitions should be
     * jumpy"): its width, from nothing, so what sits beside it (Play, the
     * take's bars) slides over rather than hopping 26 to 37px in a frame.
     * Folded it gives back the row's gap too (--wet-gap, its own measure),
     * then is hidden once the fold is done; at rest it is as it always was,
     * there or hidden. Under Reduce Motion it is there or not, at once. */
    var fto = 0;
    function fold(s) {
      clearTimeout(fto);
      if (!s && btn.hidden) { btn.setAttribute('data-state', ''); return; }   // not there, so nothing folds (as an editor opens), and nothing is asked of the page
      var g = parseFloat(global.getComputedStyle(btn.parentElement).columnGap) || 0;
      btn.style.setProperty('--wet-gap', g + 'px');
      if (s) {
        if (btn.hidden) {
          btn.setAttribute('data-state', '');
          btn.hidden = false;
          if (!still.matches) void btn.offsetWidth;   // laid out folded, so the opening glides
        }
        btn.setAttribute('data-state', s);
        return;
      }
      btn.setAttribute('data-state', '');
      if (still.matches) { btn.hidden = true; return; }
      fto = global.setTimeout(function () { if (!shown) btn.hidden = true; }, 280);
    }
    /* room === false: no room for the drop where it sits (Flip's header on a
     * narrow phone, flip.js): it stays away, and Let it dry still says how
     * wet the paint is. */
    function update(s, room) {
      s = s === 'moving' || s === 'damp' ? s : '';
      var v = room === false ? '' : s;
      if (s === state && v === shown) return;
      state = s;
      if (letDry) letDry.disabled = !s;
      if (v !== shown) {
        shown = v;
        if (btn) { fold(v); btn.setAttribute('aria-label', SAY[v] || 'Let it dry'); }
        breathe();
        if (!v && global.SkriblHints) global.SkriblHints.hide('wet-paint');
      }
    }
    function tip() {
      var H = global.SkriblHints;
      if (tipped || !shown || !H || !btn || btn.offsetParent === null) return;
      // Automation never meets it unless it asks, as with the take's (editor_bar.js).
      if (global.navigator && global.navigator.webdriver && global.__skriblWetHintForce !== true) return;
      if (H.showing && H.showing()) return;   // another tip's turn: the next lift
      tipped = true;
      H.show('wet-paint', TIP, { under: btn });
    }
    /* The drawer, on Let it dry: the editor opens its draw drawer, then the
     * Brush tile opens (or, open already, is brought on screen again, as a
     * tile is: lib/drawerdetent.js), with the paper's row in it. A drawer
     * taller than its room opens at its top (a phone's full drawer, and the
     * column beside the drawing on a desk, each scrolling inside itself), so
     * then it glides on inside itself until Let it dry is in view; a drawer
     * under the drawing, the page does, never so far that Let it dry goes
     * under the header. */
    function toLetDry() {
      if (global.SkriblHints) global.SkriblHints.hide('wet-paint');
      if (o.open) o.open();
      var B = global.SkriblBrush, dp = letDry && letDry.closest ? letDry.closest('.dp') : null;
      if (B && B.showPaper) B.showPaper(true);
      if (dp && dp.__dp) {
        if (dp.__dp.open() !== 'brush') dp.__dp.show('brush');
        else if (panel) {
          var bp = global.document.getElementById('dpBrush');
          panel.dispatchEvent(new global.CustomEvent('drawtile', { detail: { open: 'brush', el: bp } }));
        }
      }
      if (letDry && !letDry.disabled) { try { letDry.focus({ preventScroll: true }); } catch (e) {} }
      global.requestAnimationFrame(inView);
      global.setTimeout(inView, 450);
    }
    function inView() {
      if (!letDry || !letDry.closest || !letDry.getClientRects().length) return;
      var D = global.SkriblDrawerDetent, how = still.matches ? 'auto' : 'smooth', r = letDry.getBoundingClientRect();
      var box = letDry.closest('.detent-fit') || (D && D.sideBox ? D.sideBox(letDry) : null);
      if (box) {
        var d = r.bottom + 12 - box.getBoundingClientRect().bottom;
        if (d > 1) box.scrollTo({ top: box.scrollTop + d, behavior: how });
        return;
      }
      var vh = global.visualViewport ? global.visualViewport.height : global.innerHeight;
      var go = Math.min(r.bottom + 12 - vh, r.top - (D && D.stuckBottom ? D.stuckBottom() : 0) - 8);
      if (go > 1) { if (D && D.hush) D.hush(); global.scrollBy({ top: go, behavior: how }); }
    }
    if (btn) btn.addEventListener('click', toLetDry);
    // The paper's row goes back under Watercolor alone once the drawer closes.
    if (panel && typeof global.MutationObserver !== 'undefined') {
      new global.MutationObserver(function () {
        var B = global.SkriblBrush;
        if (panel.hidden && B && B.showPaper) B.showPaper(false);
      }).observe(panel, { attributes: true, attributeFilter: ['hidden'] });
    }
    if (still.addEventListener) still.addEventListener('change', breathe);
    update('');
    return { update: update, tip: tip, state: function () { return state; }, shown: function () { return shown; } };
  }

  /* LET IT DRY, AS A TIME-LAPSE (the owner's yes, Dec 16): the drying the
   * paper would do on its own, rims and all (wc.settle), shown in about a
   * second, so you watch the rims come in. While the paint moves, the steps
   * left (about: the water standing over the little that still moves, at the
   * pace it has been falling, wc.level) are spread over what is left of the
   * second, never slower than the water's own 30 a second; past the second,
   * what is left goes at once. Once nothing moves, the damp rest, with
   * nothing to see, dries a frame's few ms at a time, as Done's does. Every
   * frame keeps to its deadline, so a slow phone shows each frame it can and
   * takes a little longer. Steps are steps however they are dealt out: the
   * paper dries exactly as every replay dries it. run(until): dry yet? */
  var HZ = 30;   // the water's own steps a second (lib/watercolor.js)
  function lapse(wc) {
    var t0 = null, last = 0, h1 = 0, s1 = 0, r = 0, owe = 0;
    return {
      run: function (until) {
        if (!wc.busy()) return true;
        if (!wc.moving()) return wc.settle(until);
        var now = global.performance.now(), h = wc.level(), s = wc.steps();
        if (t0 == null) t0 = last = now;
        else if (s > s1 && h1 > h) { var f = (h1 - h) / (s - s1); r = r ? (r + f) / 2 : f; }
        var e = now - t0, dt = now - last;
        var left = Math.max(0, h - 0.02) / Math.max(r || 0.0075, 0.002) + 1;
        owe += Math.max(left * dt / Math.max(dt, 1000 - e), HZ * dt / 1000);
        last = now; h1 = h; s1 = s;
        var n = Math.min(240, Math.floor(owe));
        if (n < 1) return false;
        wc.settle(until, n);
        owe -= wc.steps() - s;
        return !wc.busy();
      }
    };
  }

  /* A page's tile in Flip's strip: the drop as the page was left (moving or
   * damp), still, never breathing; none for a dry page. It joins the tile's
   * marks in their corner (flip.css .tilemarks), above the loop's chip and
   * Under, so none sits on another. */
  var DROP = '<svg viewBox="0 0 12 16" aria-hidden="true"><path d="M6 1.2C6 1.2 1.4 6.9 1.4 10.1A4.6 4.6 0 0 0 10.6 10.1C10.6 6.9 6 1.2 6 1.2Z"/></svg>';
  function tile(el, s, label) {
    if (!el) return;
    var box = el.querySelector(':scope > .tilemarks'), t = box ? box.querySelector(':scope > .tilewet') : null;
    if (s !== 'moving' && s !== 'damp') {
      if (t) { t.remove(); if (!box.children.length) box.remove(); }
      return;
    }
    if (!t) {
      if (!box) {
        box = global.document.createElement('span');
        box.className = 'tilemarks';
        el.insertBefore(box, el.querySelector(':scope > canvas'));
      }
      t = global.document.createElement('span');
      t.className = 'tilewet';
      t.setAttribute('role', 'img');
      t.innerHTML = DROP;
      box.appendChild(t);
    }
    if (t.getAttribute('data-state') !== s) t.setAttribute('data-state', s);
    var say = label + (s === 'moving' ? ': its paint is still wet' : ': its paper is still damp');
    if (t.getAttribute('aria-label') !== say) t.setAttribute('aria-label', say);
  }

  global.SkriblWetSign = { create: create, lapse: lapse, tile: tile, TIP: TIP };
})(window);
