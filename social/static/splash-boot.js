/* THE BLOOBY APP'S SPLASH, DECIDED BEFORE THE FIRST PAINT (the owner, Nov 15,
 * with Bluesky's splash: "make a splash screen load first and show blooby",
 * on the dark ground "with no stars"). A file, not inline: the site's pages
 * carry one inline script, Skribl's theme boot (base.html), and this one runs
 * right after it, in the head, before the body paints, so a page that will
 * not show the splash is never seen covered, and one that will never shows
 * its own page first.
 *
 * ONLY THE APP, ONCE A LAUNCH. Opened from the Home Screen (navigator
 * .standalone, or the standalone display the site's manifest asks for) and
 * not yet this launch (sessionStorage, which the app keeps from page to page
 * and loses when it is closed): <html> gets is-splashing, which shows the
 * splash (social.css, THE SPLASH), and is-splash-first the first time ever
 * (localStorage), when the word writes itself in the dark and the period
 * winks; after that the word is there and the period blinks. Storage that
 * throws shows nothing.
 *
 * AND A PERSON'S FIRST VISIT ON A DESK (the owner, Dec 11: "It should show
 * blooby with spotlight on first visit on desktop"): a browser's tab with a
 * mouse (hover and a fine pointer: a desk, not a phone), on Home (data-home
 * on this script's tag, so a shared link to a drawing never waits behind
 * it), the first time this browser has been there (no blooby.splash.v1, which
 * the show sets as it goes): the first-time show, once; a click or a key
 * skips it (splash.js). Otherwise a browser's tab never shows it.
 *
 * THE REPLAY LINK (the owner's "Sure", Dec 5, as the Pad's and Flip's hello
 * has ?hello=again): an address with ?splash=again plays the first-time show
 * on that load, the word writing itself in the dark and the period's wink,
 * whether or not it has been seen or shown this launch, in the app or in any
 * browser's tab, on a phone or a desk; every load that carries it plays it,
 * so a reload plays it again, and a page without it is as before. A tab is
 * not the app, so it is not marked is-app there. It counts as asking, as
 * window.__bloobySplashForce does: automation that does not ask still never
 * meets it.
 *
 * THE BROWSER'S BAR in the splash's ground while it shows: both theme-color
 * metas say it, and so do the grounds they carry for the theme to stamp
 * (data-light, data-dark), so Skribl's lib/theme.js, which stamps them as
 * the page loads, says it too; the grounds are kept (data-splash-light,
 * data-splash-dark) and splash.js puts them back as it goes. And never longer
 * than LONGEST, whatever becomes of splash.js: its first show is about 6 s
 * from when its pictures are here (splash.js, THE DARK OPENING), so 9 s
 * leaves room for them to come.
 *
 * THE SHOW'S TWO PICTURES, asked for here for a splash alone (the word's
 * drawing and Blooby's strip, named on this script's tag), so they are on
 * their way while the page is still parsed; splash.js asks for the same
 * addresses and the browser hands them over.
 *
 * THE APP, EVERY PAGE OF IT, says so too, splash or none: <html> gets
 * is-app, which keeps iOS 26's glass off the app's top edge (social.css,
 * THE APP'S TOP EDGE).
 *
 * Automation asks for it (window.__bloobySplashForce, before the page loads),
 * as Skribl's hello is asked for: every suite's browser is a tab, and a desk's
 * with a mouse, so it never meets the first visit's show either unless it asks
 * for that one (window.__bloobySplashDesk) or says it is a person (no
 * navigator.webdriver).
 *
 * THE SITE, LOCKED (the owner, Dec 18; social/lock.py, locked.html): there
 * the splash is the page, and the page's own <html> says so (is-splashing,
 * is-splash-first and is-splash-rest, so a browser that runs no script still
 * shows the night). Every load plays the first time's show, nothing is kept
 * of it, and nothing lets it go (no LONGEST): splash.js rests on its last
 * frame (THE REST). While it plays, the line under it waits
 * (is-splash-playing). And in the Home Screen app, and only there, the page
 * says is-app (the owner's "Yes", Dec 18, to the mock's C there): its Sign
 * in shows (social.css, THE SITE, LOCKED), as the app has no address bar to
 * reach the sign-in page by. */
(function () {
  'use strict';
  var LONGEST = 9000;
  var me = document.currentScript;
  var root = document.documentElement, nav = window.navigator;
  function ask(href, as) {
    if (!href) return;
    var l = document.createElement('link');
    l.rel = 'preload'; l.as = as; l.href = href;
    if (as === 'fetch') l.crossOrigin = 'anonymous';
    document.head.appendChild(l);
  }
  function pictures() {
    if (me) { ask(me.getAttribute('data-word'), 'fetch'); ask(me.getAttribute('data-jump'), 'image'); }
  }
  var installed = nav.standalone === true;
  try { installed = installed || window.matchMedia('(display-mode: standalone)').matches; } catch (e) { /* none */ }
  if (root.classList.contains('is-splash-rest')) {
    if (installed) root.classList.add('is-app');
    root.classList.add('is-splash-playing');
    pictures();
    return;
  }
  var app = installed || window.__bloobySplashForce === true;
  var again = false;
  try { again = /[?&]splash=again(&|$)/.test(window.location.search); } catch (e) { /* none, then */ }
  var desk = false;
  if (!app && !again && me && me.hasAttribute('data-home') && (!nav.webdriver || window.__bloobySplashDesk === true)) {
    try {
      desk = window.matchMedia('(hover: hover) and (pointer: fine)').matches
        && !window.localStorage.getItem('blooby.splash.v1');
    } catch (e) { desk = false; }
  }
  if (!app && !again && !desk) return;
  if (app) root.classList.add('is-app');
  try {
    var launched = window.sessionStorage.getItem('blooby.splash.launch');
    window.sessionStorage.setItem('blooby.splash.launch', '1');
    if (launched && !again) return;
  } catch (e) { if (!again) return; }
  var first = true;
  if (!again) {
    try { first = !window.localStorage.getItem('blooby.splash.v1'); } catch (e) { /* first, then */ }
  }
  root.classList.add('is-splashing');
  if (first) root.classList.add('is-splash-first');
  pictures();
  var NIGHT = '#0f1218';
  var metas = document.querySelectorAll('meta[name="theme-color"]');
  for (var i = 0; i < metas.length; i++) {
    metas[i].setAttribute('data-splash-light', metas[i].getAttribute('data-light') || '');
    metas[i].setAttribute('data-splash-dark', metas[i].getAttribute('data-dark') || '');
    metas[i].setAttribute('data-light', NIGHT);
    metas[i].setAttribute('data-dark', NIGHT);
    metas[i].setAttribute('content', NIGHT);
  }
  window.setTimeout(function () {
    if (window.BloobySplash) window.BloobySplash.leave();
    else root.classList.remove('is-splashing', 'is-splash-first');
  }, LONGEST);
})();
