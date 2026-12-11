/* A DRAW-BACK PLAYS IN PLACE (Activity; the answered moment, the owner's A,
 * Dec 11). A draw-back's row is as calm as ever, with a play button over its
 * small picture (activity.html play_in_place): a tap opens the draw-back's
 * own card under the row, Home's player (posts.cards), gliding from the
 * row's height, and plays it, hers and then theirs. A second tap folds it,
 * and so does the row scrolled away; whatever is on the screen stays where
 * it is as it folds. Under Reduce Motion it opens and folds where it
 * stands. The rest of the row opens the draw-back's page, as ever.
 *
 * Nothing else: the player is Skribl's (SkriblInline.find), mounted with the
 * page's other players by posts.js. */
(function () {
  'use strict';
  var doc = document;
  var EASE_IN = 'cubic-bezier(0.2, 0.8, 0.2, 1)', EASE_OUT = 'cubic-bezier(0.4, 0, 1, 1)';

  function still() { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }
  function playerIn(box) {
    var el = box.querySelector('[data-skribl-id]');
    return el && window.SkriblInline && window.SkriblInline.find ? window.SkriblInline.find(el.getAttribute('data-skribl-id')) : null;
  }
  function boxOf(btn) { return doc.getElementById(btn.getAttribute('aria-controls')); }
  function scrollByY(dy) {
    if (!dy) return;
    var S = window.SocialScroll;
    if (S && S.frame) doc.body.scrollTop += dy;
    else window.scrollBy(0, dy);
  }

  /* What stays put while a box above the screen folds: the first row whose
     top is on the screen. Its top is read before and after, and the page is
     moved by the difference, so a browser that keeps its place by itself
     (scroll anchoring) and one that does not end the same. */
  function anchor() {
    var rows = doc.querySelectorAll('.act-row');
    for (var i = 0; i < rows.length; i++) {
      var r = rows[i].getBoundingClientRect();
      if (r.bottom > 0 && r.height) return rows[i];
    }
    return null;
  }

  function open(btn) {
    var box = boxOf(btn);
    if (!box || !box.hidden) return;
    box.hidden = false;
    btn.setAttribute('aria-expanded', 'true');
    btn.setAttribute('aria-label', btn.getAttribute('data-fold'));
    /* All of it on the screen once open, where it opened past its foot. */
    var shown = function () {
      box.style.overflow = '';
      if (box.getBoundingClientRect().bottom > window.innerHeight) box.scrollIntoView({ block: 'nearest', behavior: still() ? 'auto' : 'smooth' });
    };
    if (box.animate) {
      var to = box.getBoundingClientRect().height;
      box.style.overflow = 'hidden';
      var a = box.animate(still() ? [{ opacity: 0 }, { opacity: 1 }]
                                  : [{ height: '0px', opacity: 0 }, { height: to + 'px', opacity: 1 }],
                          { duration: still() ? 180 : 260, easing: EASE_IN });
      a.onfinish = a.oncancel = shown;
    } else shown();
    var p = playerIn(box);
    if (p) p.play();
    box.removeAttribute('data-seen');
    if (io) io.observe(box);
  }

  function fold(btn, away) {
    var box = boxOf(btn);
    if (!box || box.hidden) return;
    var p = playerIn(box);
    if (p) p.pause();
    btn.setAttribute('aria-expanded', 'false');
    btn.setAttribute('aria-label', btn.getAttribute('data-play'));
    if (io) io.unobserve(box);
    var done = function () {
      var keep = away ? anchor() : null, before = keep ? keep.getBoundingClientRect().top : 0;
      box.hidden = true;
      box.style.overflow = '';
      if (keep) scrollByY(keep.getBoundingClientRect().top - before);
    };
    /* Scrolled away it is out of sight: it simply goes, nothing on the
       screen moving. Tapped, it glides shut where it is. */
    if (away || !box.animate || still()) { done(); return; }
    box.style.overflow = 'hidden';
    var a = box.animate([{ height: box.getBoundingClientRect().height + 'px', opacity: 1 }, { height: '0px', opacity: 0 }],
                        { duration: 220, easing: EASE_OUT });
    a.onfinish = done;
    a.oncancel = done;
  }

  /* The row scrolled away: folded, once it has been on the screen and is
     wholly off it (an observer says where a box is the moment it starts
     watching, and a box opening at the screen's foot is not on it yet). */
  var io = window.IntersectionObserver ? new IntersectionObserver(function (seen) {
    seen.forEach(function (e) {
      if (e.isIntersecting) { e.target.setAttribute('data-seen', ''); return; }
      if (!e.target.hasAttribute('data-seen')) return;
      var btn = doc.querySelector('[data-act-play][aria-controls="' + e.target.id + '"]');
      if (btn && btn.getAttribute('aria-expanded') === 'true') fold(btn, true);
    });
  }, { threshold: 0 }) : null;

  doc.addEventListener('click', function (e) {
    var btn = e.target.closest ? e.target.closest('[data-act-play]') : null;
    if (!btn) return;
    e.preventDefault();
    if (btn.getAttribute('aria-expanded') === 'true') fold(btn, false);
    else open(btn);
  });
})();
