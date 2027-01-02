/* A post's line, quiet: one thin line in the drawing's own ink, right under it, and one small row.
 *
 * THE OWNER, Jan 2, of the full screen's quiet player and the line a post still had: "Also the player?
 * Should it stay the same or get quiet?"; "Ok on the player"; of the big room a finger had on the old
 * one: "It's nice to have the touch area so big for dragging the bar though.  Does it stay same size?";
 * and with it in their hand on a page of ten drawings: "Player looks better calmer I think". It took
 * 78px under a drawing and takes 48, nothing of it is on the drawing, and a finger has more room on it.
 *
 * IT IS THE WHOLE SCREEN'S OWN (lib/ownink.js), worn by the line a post has (inlineplayer.js): that line
 * is read and pressed where it is, so nothing is wired twice and nothing it could do is lost, and where
 * these files never come it is there as it was (lib/immersive.js). What is added here is how it stands
 * on a page: the row, what is said at rest, and whose a finger is.
 *
 *   SkriblQuietLine.wear(player)      `player.line` is the line, `player.el` the drawing's box
 *
 * AT REST, before it is played and when it is done, the line and its marks are put by, and what is left
 * says how it was made ("Drawn in 24 sec") beside the way to the whole screen. Its room stays: somebody
 * is about to press a heart just under it, and nothing there moves by itself. With the keys in it, it
 * stays as well.
 */
(function (global) {
  'use strict';
  const doc = global.document, FAR = 7, HOLD = 140;
  const make = (tag, cls, host) => { const e = doc.createElement(tag); e.className = cls; if (host) host.appendChild(e); return e; };
  const said = (e) => e.getAttribute('data-tip') || e.title;      // (on a desk lib/tooltip.js has taken it)
  const name = (e, v) => { if (v && said(e) !== v) { if (e.hasAttribute('data-tip')) e.setAttribute('data-tip', v); else e.title = v; } };

  function wear(me) {
    const el = me.el, line = me.line, O = global.SkriblOwnInk, q = (s) => line.querySelector(s);
    if (!O || line._quiet) return;
    const loop = q('.skribl-inline-loop'), mute = q('.skribl-inline-mute'), full = q('.skribl-inline-full'), old = q('.skribl-inline-scrub'), say = q('.skribl-inline-say');
    /* WHAT IT READS AND PRESSES, by the names a full screen's band has for them: the line's own, and a Play. */
    const bar = make('div', 'player-bar', line), play = make('button', 'player-btn primary', bar);
    play.type = 'button'; play.setAttribute('aria-label', 'Play');
    play.addEventListener('click', () => me.toggle());
    loop.classList.add('rl-repeat');
    bar.append(loop, mute, say, old);
    old.inert = true;      // (its marks are still seen: the moments somebody has hearted, on the line as it is now)
    line.classList.add('is-quiet'); el.classList.add('is-quiet');

    const on = {};
    function tell() {
      const has = (c) => el.classList.contains(c), now = has('is-playing'), s = me.state(), rest = !now && (s.state === 'idle' || s.totalMs > 0 && s.elapsedMs >= s.totalMs - 1);
      if (on.now !== now) { on.now = now; play.setAttribute('aria-label', now ? 'Pause' : 'Play'); }
      if (mute.hidden !== has('is-silent')) mute.hidden = !mute.hidden;      // (told again is a thing changed, and read again: lib/ownink.js)
      line.classList.toggle('is-idle', s.state === 'idle' && !has('is-words'));      // (a paper's words have no Play on them)
      if (on.rest !== rest) { on.rest = rest; line.classList.toggle('is-resting', rest); }
      name(go, now ? 'Pause' : 'Play'); name(again, said(loop)); name(sound, said(mute));
    }
    const ink = O.wear(line, bar, { bare: true, pages: () => me.parts().pages }), foot = bar.firstChild, at = (c) => foot.querySelector('.own-' + c);
    const go = at('go'), again = at('loop'), sound = at('sound'), made = make('span', 'own-made');
    again.setAttribute('aria-label', loop.getAttribute('aria-label') === 'Loop' ? 'Loop' : 'Repeat');
    // (In the order they stand in, which is the order the keys go through them.)
    foot.append(at('track'), go, at('at'), at('words'), at('picks'), at('more'), sound, again, made, ...(full ? [full] : []));
    at('row').remove();
    function how() { const d = say.querySelector('.rl-drawn').cloneNode(true), m = d.lastElementChild; if (m && /^\s*·\s*$/.test(m.textContent)) m.remove(); made.replaceChildren(...d.childNodes); }
    line._quiet = ink;
    how(); tell();
    new MutationObserver(how).observe(say, { childList: true, subtree: true });      // (what a page was told beforehand, and then the drawing itself, which is here once it is played)
    new MutationObserver(tell).observe(el, { attributes: true, attributeFilter: ['class'] });
    // (And where it has got to, as its line says it: pulled back from its end by a hand across the drawing, it is at rest no more, and nothing else on the box changes.)
    new MutationObserver(tell).observe(at('track'), { attributes: true, subtree: true, attributeFilter: ['aria-valuenow'] });
    new MutationObserver(tell).observe(loop, { attributes: true, attributeFilter: ['aria-pressed'] });
    new MutationObserver(tell).observe(mute, { attributes: true, attributeFilter: ['aria-label'] });
    /* AS WIDE AS THE DRAWING, which every page sizes its own way: measured, and never worked out again here. */
    const wide = () => { const w = el.offsetWidth; if (w && !el.classList.contains('is-immersive')) line.style.setProperty('--skribl-wide', w + 'px'); };
    wide(); new ResizeObserver(wide).observe(el);
    foot.addEventListener('pointerdown', (e) => aim(e, el), true);
  }

  /* WHOSE A FINGER IS. The line has 74px of room, 26 of them over the drawing's foot and the rest between its
   * marks; and a page of drawings is pushed along by a thumb that may set down anywhere. So nothing moves as it
   * comes down: one that goes up or down is the page's, one that goes sideways or stays is the line's, and a tap
   * is for what it is on, the place on the line or whatever stands at the drawing's foot. (A mouse, on the line
   * itself, has it at once.) */
  function aim(e, el) {
    const bed = e.target.closest && e.target.closest('.own-line'), x = e.clientX, y = e.clientY;
    if (!bed || e._aimed || e.button || !e.isPrimary) return;
    const over = y < el.getBoundingClientRect().bottom, id = e.pointerId;
    if (!over && e.pointerType === 'mouse') return;
    e.stopPropagation();
    const send = (type, m) => { const d = new PointerEvent(type, { bubbles: true, cancelable: true, pointerId: id, pointerType: e.pointerType, isPrimary: true, button: 0, buttons: type === 'pointerdown' ? 1 : 0, clientX: m.clientX, clientY: m.clientY }); d._aimed = true; bed.dispatchEvent(d); };
    const held = over ? 0 : setTimeout(() => { done(); send('pointerdown', e); }, HOLD);
    function done() { clearTimeout(held); for (const k of ['move', 'up', 'cancel']) global.removeEventListener('pointer' + k, on[k], true); }
    const on = {
      move: (m) => { const a = Math.abs(m.clientX - x), b = Math.abs(m.clientY - y); if (m.pointerId !== id || Math.max(a, b) < FAR) return; done(); if (a > b) send('pointerdown', m); },
      up: (m) => {
        if (m.pointerId !== id) return;
        done();
        if (!over) { send('pointerdown', m); send('pointerup', m); return; }
        bed.style.pointerEvents = 'none';
        const t = doc.elementFromPoint(x, y);
        bed.style.pointerEvents = '';
        if (t && t.click) t.click();
      },
      cancel: (m) => { if (m.pointerId === id) done(); }
    };
    for (const k of ['move', 'up', 'cancel']) global.addEventListener('pointer' + k, on[k], true);
  }

  /* LIGHT TO DARK AND BACK, by hand or by the evening (the owner, Jan 2, of the page they pressed: the line
   * "is weird when you toggle theme"): each line takes its ink again, for the page as it is now. */
  const page = () => global.getComputedStyle(doc.body).backgroundColor;
  let was = page();
  const again = () => requestAnimationFrame(() => { const now = page(); if (now !== was) { was = now; doc.querySelectorAll('.skribl-inline-line.is-quiet').forEach((l) => l._quiet.read()); } });
  new MutationObserver(again).observe(doc.documentElement, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  matchMedia('(prefers-color-scheme: dark)').addEventListener('change', again);

  global.SkriblQuietLine = { wear: wear };
})(window);
