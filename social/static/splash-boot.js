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
 * winks; after that the word is there and the period blinks. A browser tab
 * never shows it. Storage that throws shows nothing.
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
 * as Skribl's hello is asked for: every suite's browser is a tab. */
(function () {
  'use strict';
  var LONGEST = 9000;
  var me = document.currentScript;
  var root = document.documentElement, nav = window.navigator;
  var app = nav.standalone === true || window.__bloobySplashForce === true;
  try { app = app || window.matchMedia('(display-mode: standalone)').matches; } catch (e) { /* none */ }
  if (!app) return;
  root.classList.add('is-app');
  try {
    if (window.sessionStorage.getItem('blooby.splash.launch')) return;
    window.sessionStorage.setItem('blooby.splash.launch', '1');
  } catch (e) { return; }
  var first = true;
  try { first = !window.localStorage.getItem('blooby.splash.v1'); } catch (e) { /* first, then */ }
  root.classList.add('is-splashing');
  if (first) root.classList.add('is-splash-first');
  var ask = function (href, as) {
    if (!href) return;
    var l = document.createElement('link');
    l.rel = 'preload'; l.as = as; l.href = href;
    if (as === 'fetch') l.crossOrigin = 'anonymous';
    document.head.appendChild(l);
  };
  if (me) { ask(me.getAttribute('data-word'), 'fetch'); ask(me.getAttribute('data-jump'), 'image'); }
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
