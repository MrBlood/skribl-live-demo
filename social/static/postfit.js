/* A TALL DRAWING STANDS WHOLE ABOVE THE FOOT, ON A PHONE (the owner's "All
 * yes", Dec 24, to the page "Your own post, after a friend draws back": its
 * C, and "a tall drawing nobody has answered stands whole too").
 *
 * A post's page gave its drawing seven tenths of the screen's height (the
 * player's own ceiling, inlineplayer.css .is-shaped). On a phone the page's
 * top, its head and its words stand over the drawing, and the answer bar and
 * the bar stand on the screen's foot. At 402 by 874 a drawing made on a
 * phone was 612px tall with room for 589: its last 23px, and the bottom of
 * Watch again, were under the answer bar. At 360 by 740, 63px of it and the
 * whole of Watch again.
 *
 * So the drawing takes THE ROOM THERE IS, from where it stands to the top of
 * what stands on the screen's foot: the bar, the answer bar, and the answers
 * line where friends have drawn back (.pp-peek, social.css), less 8px. It is
 * said as the page's own ceiling for a drawing (--page-tall, which the
 * page's drawing and the drawn comments under it already read: social.css),
 * on the page itself.
 *
 * MEASURED, NOT WORKED OUT. Where the drawing stands depends on words that
 * wrap (and on a draw-back's own line, a title, the app's top edge), and no
 * stylesheet can count a line. So the page's own boxes are read, once all
 * of it is here.
 *
 * BEFORE THE PAGE IS FIRST SHOWN, so a drawing is never seen at one size and
 * then at another (Kind transitions). Its tag says blocking="render", which
 * holds the first paint until this has run, in Chromium (from 105) and
 * Safari (from 18.2; looked up Dec 24). Anywhere else it is a deferred
 * script like the page's others, which run before the first paint once the
 * browser has them kept.
 *
 * ONLY WHERE IT CAN BE DONE KINDLY. A drawing that fits is left as it is.
 * One that would have to give up more than three tenths of its height
 * (words many lines long, a phone on its side) is left as it was before,
 * running under the foot. A desk has its own rule, the drawing beside the
 * talk, and is not touched.
 *
 * AGAIN WHEN THE SCREEN'S WIDTH CHANGES (a phone turned, a window dragged):
 * the words wrap again. NEVER FOR ITS HEIGHT ALONE: a phone's browser grows
 * and shrinks the screen as its own bars come and go, and a keyboard shrinks
 * it, and a drawing that changed size with them would jump.
 */
(function () {
  'use strict';
  var doc = document;
  var PHONE = '(max-width: 899.98px)';
  var LEAST = 0.7;   // of the height it had: with less room than that, left as it was
  var CLEAR = 8;     // px between the drawing's foot and what stands on the screen's foot
  var FOOT = ['.nav', '.ans-bar', '.pp-peek'];
  var wide = null;

  /* Where the things on the screen's foot begin. They are fixed there, so
     their boxes are the screen's own, wherever the page is scrolled to. One
     that is not there, not laid out, or not standing on the foot (a desk's
     answer bar is in the column) is not counted. */
  function footTop() {
    var top = window.innerHeight;
    FOOT.forEach(function (sel) {
      var el = doc.querySelector(sel);
      if (!el) return;
      var cs = window.getComputedStyle(el);
      if (cs.display === 'none' || cs.position !== 'fixed') return;
      var r = el.getBoundingClientRect();
      if (r.height > 0 && r.top < top) top = r.top;
    });
    return top;
  }

  function fit() {
    var page = doc.querySelector('.post-page');
    var box = page ? page.querySelector(':scope > .post-art .skribl-inline.is-shaped') : null;
    if (!box || box.classList.contains('is-immersive')) return;
    // Read as the stylesheet alone lays it: what a turn before this one said is taken off first.
    page.style.removeProperty('--page-tall');
    if (!window.matchMedia || !window.matchMedia(PHONE).matches) return;
    var r = box.getBoundingClientRect();
    var tall = r.height;
    // Where it stands with the page at its top: the page's own scroller says how far it is from there
    // (social.js SocialScroll: in the Home Screen app the page's frame scrolls, never the window).
    var gone = window.SocialScroll ? window.SocialScroll.y() : (window.pageYOffset || 0);
    var room = footTop() - CLEAR - (r.top + gone);
    if (!(tall > 0) || tall <= room + 0.5 || room < tall * LEAST) return;
    page.style.setProperty('--page-tall', (Math.floor(room * 10) / 10) + 'px');
  }

  function again() {
    if (window.innerWidth === wide) return;
    wide = window.innerWidth;
    fit();
  }

  wide = window.innerWidth;
  fit();
  window.addEventListener('resize', again);
  /* The page's own script asks again where what stands over the drawing, or
     on the foot, has changed under it. */
  window.SocialPostFit = fit;
})();
