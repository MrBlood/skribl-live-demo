/* A post's full screen: the button at the end of a post's line opens the link page's full screen around the post's own player.
 *
 * The owner, Nov 16: "yes to A and all your picks", to the mock of full
 * screen on the site's posts. A post played in the in-post player had no full
 * screen and no Restart, where its link page has both, and every link on the
 * site opens the post. So the full-screen button sits at the end of the
 * post's line, after Repeat, and opens the link page's own full screen:
 * lib/fullbar.js band(), the one Skribl's Gallery and the Library wear. Its
 * band (the scrubber in the drawing's shape and the words with every speed,
 * lent by the post's line; Restart, Play, Loop, Mute and Leave), the x, and
 * who drew it in the corner (the host's words for it, `data-skribl-full`).
 *
 * ONE PLAYER, ONE CLOCK. The drawing carries on from where it was, playing
 * or paused (one never loaded is played, the one call that loads and
 * shows), and leaving puts the post back as it was: the line given back
 * (inlineplayer.js unband), the button given the focus back. Opening takes
 * the focus into the full screen, onto the band's Play.
 *
 * A HOST OPTS IN: skribl_inline(full=...) draws the button
 * (_skribl_inline_player.html), and skribl_full_assets() loads this with
 * the sheets and modules it needs. The button shows only once this has run
 * (html.skribl-postfull, postfull.css), so a page without it shows none.
 *
 * THE STAGE. The post's box is put, once, into a block of its own, which is
 * what goes full screen (lib/immersive.js: the real API, or on an iPhone the
 * stand-in pinned over the page), as the Gallery's tile does; the line stays
 * where it is, under the stage, and the player found it when it mounted.
 */
(function (global) {
  'use strict';

  var doc = global.document;
  if (!doc || !global.SkriblFullBar || !global.SkriblImmersive) return;
  doc.documentElement.classList.add('skribl-postfull');

  function stageOf(box) {
    var st = box.parentNode;
    if (st && st.classList && st.classList.contains('skribl-post-stage')) return st;
    st = doc.createElement('div');
    st.className = 'skribl-post-stage';
    box.parentNode.insertBefore(st, box);
    // (A paper with words on its back brings its two tabs, or its maker's name: lib/twosides.js.)
    var two = st.previousElementSibling;
    if (two && two.matches('[data-skribl-two], [data-skribl-name]')) st.appendChild(two);
    st.appendChild(box);
    return st;
  }

  /* The box the button's line belongs to: the line's own sibling before
     it, or inside it once the box has its stage. */
  function boxOf(btn) {
    var line = btn.closest('.skribl-inline-line'), p = line && line.previousElementSibling;
    if (p && p.classList.contains('skribl-inline-line')) p = p.previousElementSibling;      // (the words' own line, after the drawing's)
    if (!p) return null;
    return p.matches('[data-skribl-inline]') ? p : p.querySelector('[data-skribl-inline]');
  }

  function meta(box) {
    try { return JSON.parse(box.getAttribute('data-skribl-full') || 'null') || {}; } catch (e) { return {}; }
  }

  /* OVER THE WHOLE PAGE, AS PAINTED (the owner's screenshots from Home, an
     iPhone, Dec 4: a card's full screen with the tab bar, every post's ⋯ and
     time and the next post's drawing painted over it). The stand-in pins the
     stage with a z-index, and a z-index counts only inside the nearest
     ancestor that is a layer of its own: a card's drawing is one (z-index 1,
     over its words, social.css), a comment's too (isolation). So while the
     stand-in is up, each ancestor that makes a layer stops making one
     (.skribl-unstack, postfull.css), and leaving puts every one back. The
     real API needs none of it: its element is in the top layer, over all. */
  function traps(s) {
    return s.zIndex !== 'auto' || s.isolation === 'isolate' || +s.opacity < 1 || s.transform !== 'none'
      || s.filter !== 'none' || (s.backdropFilter || s.webkitBackdropFilter || 'none') !== 'none'
      || s.willChange !== 'auto' || (s.contain || 'none') !== 'none' || s.mixBlendMode !== 'normal'
      || s.perspective !== 'none' || s.clipPath !== 'none' || (s.maskImage || s.webkitMaskImage || 'none') !== 'none'
      || (s.contentVisibility || 'visible') !== 'visible';
  }
  function lift(st, on) {
    for (var a = st.parentElement; a && a !== doc.body; a = a.parentElement) {
      if (!on) a.classList.remove('skribl-unstack');
      else if (traps(global.getComputedStyle(a))) a.classList.add('skribl-unstack');
    }
  }

  function make(st, box, pl) {
    var big = false, m = meta(box), it = {};
    // The side of its paper that is up: the drawing's player, or the words' (none, where how they were written is not kept).
    function now() { return pl.up ? pl.up() : pl; }
    /* The band sees the player only while full screen is up, so it borrows
       the post's line then, and lets it go when it ends. */
    it.bar = global.SkriblFullBar.attach(st, {
      player: function () { return big ? now() : null; },
      meta: function () { return m; },
      onExit: function () { it.imm.close(); }
    });
    /* A HOST CAN ASK IT TO LEAVE: `skribl:leavefull`, from inside the stage,
       closes it as its x does (the Skribl site's Draw back, which opens an
       editor over the page; the owner's "All yes" to W8, Dec 18). */
    st.addEventListener('skribl:leavefull', function () { if (it.imm.isOn()) it.imm.close(); });
    /* ON TO THE NEXT (a host's `next` in data-skribl-full: the Skribl site's
       Watch, from this post; the owner's "all yes", Nov 28): in the full
       screen a swipe up, a quick one mostly upward, or ↓ on a keyboard, goes
       there. Without it, nothing here changes. A press on the band (its
       scrubber, its buttons) is the band's. */
    if (typeof m.next === 'string' && /^\/(?!\/)/.test(m.next)) {
      var down = null;
      st.addEventListener('pointerdown', function (e) {
        down = big && e.isPrimary && !(e.target.closest && e.target.closest('.skfull-band, .skfull-btn, button, [role="slider"]'))
          ? { x: e.clientX, y: e.clientY, t: Date.now() } : null;
      }, { passive: true });
      st.addEventListener('pointerup', function (e) {
        var d = down; down = null;
        if (!d || !big) return;
        var dx = e.clientX - d.x, dy = e.clientY - d.y;
        if (dy <= -70 && Math.abs(dx) < Math.abs(dy) * 0.6 && Date.now() - d.t < 700) global.location.assign(m.next);
      }, { passive: true });
      doc.addEventListener('keydown', function (e) {
        if (big && e.key === 'ArrowDown' && !e.altKey && !e.ctrlKey && !e.metaKey) { e.preventDefault(); global.location.assign(m.next); }
      });
    }
    it.imm = global.SkriblImmersive.attach(st, { onChange: function (on) {
      big = !!on;
      lift(st, big && st.classList.contains('is-immersive-page'));
      box.classList.toggle('is-immersive', big);
      box.classList.toggle('is-bare', big);
      if (big) {
        if (now() === pl && !pl.state().loaded) pl.play();
        it.bar.running(true);
        /* THE FOCUS GOES WITH IT, onto the band's Play: the button that
           opened it stays under the full screen, and a keyboard's next Tab
           would land behind it. The band is shown by now (running). */
        var go = it.bar.el.querySelector('.player-btn.primary');
        if (go) { try { go.focus({ preventScroll: true }); } catch (e) {} }
        return;
      }
      it.bar.running(false);
      it.bar.sync();
      if (pl.unband) pl.unband();
      (it.at || []).forEach(function (q) { if (q[0].scrollTop !== q[1]) q[0].scrollTo({ top: q[1], behavior: 'instant' }); });
      if (it.from && it.from.isConnected) {
        try { it.from.focus({ preventScroll: true }); } catch (e) {}
      }
    } });
    return it;
  }

  /* THE PAGE IS WHERE IT WAS LEFT. The drawing leaves it to have the screen, and
     a page that is mostly that drawing is too short to be scrolled then: it
     slid to its top, unseen, and that is where you came back to (found
     Dec 28). So whatever was scrolled round it is kept as it opens, the
     host's own frame as well as the window, and put back as it is left. */
  function where(el) {
    var out = [], all = doc.scrollingElement, a;
    for (a = el; a; a = a.parentElement) if (a.scrollTop > 0) out.push([a, a.scrollTop]);
    if (all && all.scrollTop > 0 && !out.some(function (q) { return q[0] === all; })) out.push([all, all.scrollTop]);
    return out;
  }

  function open(btn) {
    var box = boxOf(btn), pl = box && box._skriblInline;
    if (!pl) return;
    var at = where(btn), st = stageOf(box);
    if (!st._skFull) st._skFull = make(st, box, pl);
    st._skFull.from = btn;
    if (!st._skFull.imm.isOn()) st._skFull.at = at;
    if (!st._skFull.imm.isOn()) st._skFull.imm.toggle();
  }

  /* CAPTURING: the line keeps its clicks from the host's page
     (inlineplayer.js stops them as they bubble, so a post that is a link
     does not open), and this must hear the press before that. */
  doc.addEventListener('click', function (e) {
    var b = e.target && e.target.closest && e.target.closest('.skribl-inline-full');
    if (!b) return;
    e.preventDefault();
    open(b);
  }, true);
})(window);
