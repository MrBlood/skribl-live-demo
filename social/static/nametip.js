/* THE FIRST NAME ANYBODY MEETS SHOWS THEM (the signature, the owner's yes to "the first time", Dec 28): elsewhere a name takes you to somebody's page, and
 * nobody would guess that this one opens a drawing's words. So on Home, once, the first signed drawing in front of somebody who has stopped to look does it
 * by itself: its lines become its words, stand to be read, and go back; and a line under the name, in Home's own tip, says how.
 *
 * ONCE (localStorage, as the TV's tip): kept as it shows. NEVER IN THE WAY: it waits for a page that has been still, takes no tap, and the first touch, key or
 * scroll is theirs: the tip goes, and whatever side is up stays up. Under Reduce Motion the drawing stays as it is, and the line alone says it. */
(function () {
  'use strict';
  var doc = document, KEY = 'blooby.nameTip', WORDS = 'Touch a name to read what’s written';
  try { if (window.localStorage.getItem(KEY) === '1') return; } catch (e) { return; }
  if (!window.IntersectionObserver || !doc.querySelector('.skribl-name')) return;
  var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var on = null, tip = null, timers = [], quiet = Date.now(), over = false;
  function later(f, ms) { timers.push(setTimeout(f, ms)); }
  function stop() {
    if (over) return;
    if (!on) { quiet = Date.now(); return; }
    over = true; timers.forEach(clearTimeout);
    ['pointerdown', 'keydown', 'wheel', 'touchmove'].forEach(function (t) { window.removeEventListener(t, stop, true); });
    if (tip) { tip.classList.remove('is-up'); setTimeout(function () { tip.remove(); }, 260); }
  }
  ['pointerdown', 'keydown', 'wheel', 'touchmove'].forEach(function (t) { window.addEventListener(t, stop, { capture: true, passive: true }); });
  function say(name) {
    var a = name.getBoundingClientRect(), at = name.closest('.post-card') || name.offsetParent, b = at.getBoundingClientRect();
    tip = doc.createElement('p'); tip.className = 'name-tip'; tip.setAttribute('role', 'status'); tip.textContent = WORDS; at.appendChild(tip);
    var x = Math.max(0, Math.min(b.width - tip.offsetWidth, a.right - b.left - tip.offsetWidth + 6));
    tip.style.left = x + 'px'; tip.style.top = a.bottom - b.top + 9 + 'px'; tip.style.setProperty('--point', a.left + a.width / 2 - b.left - x + 'px');
    requestAnimationFrame(function () { requestAnimationFrame(function () { tip.classList.add('is-up'); }); });
  }
  function go(name) {
    if (on || !name._two || !name.classList.contains('is-placed')) return;
    on = name; try { window.localStorage.setItem(KEY, '1'); } catch (e) { on = null; return; }
    say(name);
    if (still) { later(stop, 6000); return; }
    later(function () {
      name.click();
      var t = setInterval(function () { if (name._two.side() !== 'bloob') return; clearInterval(t); later(function () { name.click(); later(stop, 4200); }, 3600); }, 120); timers.push(t);
    }, 700);
  }
  var seen = [], io = new IntersectionObserver(function (es) {
    es.forEach(function (e) { var i = seen.indexOf(e.target); if (e.isIntersecting && e.intersectionRatio > 0.92) { if (i < 0) seen.push(e.target); } else if (i >= 0) seen.splice(i, 1); });
  }, { threshold: [0, 0.92, 1] });
  [].forEach.call(doc.querySelectorAll('.skribl-name'), function (n) { if (n.nextElementSibling) io.observe(n.nextElementSibling); });
  var look = setInterval(function () {
    if (over || on) { clearInterval(look); return; }
    if (Date.now() - quiet < 1500 || doc.documentElement.classList.contains('is-splashing') || doc.querySelector('.make.is-open')) return;
    var el = seen.filter(function (e) { return !e.classList.contains('is-playing') && !e.classList.contains('is-wrapped'); }).sort(function (a, b) { return a.getBoundingClientRect().top - b.getBoundingClientRect().top; })[0];
    if (el) go(el.previousElementSibling);
  }, 300);
})();
