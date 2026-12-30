/* DESCRIBE IT: the one small place where somebody says what their drawing shows, for somebody who can't see it (skribl/telling.py; FUTURE.md B07; the
   owner's Yes to A of "Describe a drawing", Dec 30). Both editors, from the Post sheet's Words row (lib/postsheet.js).

     SkriblDescribe.open({ picture, ground, ratio, text, most, opener, wrote(words), done() })
     SkriblDescribe.hears({ name, kind, frames, drawn, pages, over })     "Theo’s drawing, in black, pink and purple, drawn in 32 seconds."

   THE PLACE: the whole drawing, a box right under it, and Done; over a phone's keyboard, or a card in the middle of a desk. It is the size it is with
   the keyboard up from the start, and rides up on it, so the drawing never changes size under somebody's eyes. A PHONE'S KEYBOARD IS MORE THAN ITS KEYS:
   an iPhone lays a bar of its own over them (an arrow up, one down and a tick), and the two together leave 409 of the owner's 812px (Apple's own iPhone 17,
   Dec 30). The drawing has what is left once the box, its line and Done have theirs; where a keyboard is taller still it gives that back, once, and
   has that size from then on.
   THERE IS NO CANCEL AND NOTHING TO LOSE: what is typed is the drawing's as it is typed (wrote), so Done, the grip, a swipe, the dim around it and
   Escape are all the same, and a phone that puts the app away in the middle of a sentence has the half that was written.

   WHAT IS HEARD WHERE NOTHING IS WRITTEN is the server's to say (telling.py), and this is the same rule, line for line, so that the sheet can say it
   while there is no post yet: inkName, inksOf, saidInks, spoken. verify_told holds the two together. CHANGE ONE, CHANGE BOTH.

   It comes as the Post sheet opens, and its look with it (describe.css), never in a first open: nobody describes a drawing before there is one. */
(function (global) {
  'use strict';
  var doc = global.document, V = global.SKRIBL_VENDOR || {};
  var SAYS = 'It’s read aloud, not shown.', NEAR = 60;      // (letters left, where it begins to say so)

  /* ---- What a drawing knows by itself ------------------------------------------------------------------------------------------------------------- */
  function oklch(color) {
    function lin(at) { var c = parseInt(color.slice(at, at + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); }
    var r = lin(1), g = lin(3), b = lin(5);
    var q = Math.cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b);
    var m = Math.cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b);
    var s = Math.cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    var x = 1.9779984951 * q - 2.4285922050 * m + 0.4505937099 * s, y = 0.0259040371 * q + 0.7827717662 * m - 0.8086757660 * s;
    return [0.2104542553 * q + 0.7936177850 * m - 0.0040720468 * s, Math.hypot(x, y), (Math.atan2(y, x) * 180 / Math.PI + 360) % 360];
  }
  function inkName(color) {
    var o = oklch(color), light = o[0], strong = o[1], way = o[2];
    if ((light < 0.27 && strong < 0.07) || (light < 0.2 && strong < 0.09) || light < 0.13) return 'black';
    if (strong < (light > 0.3 && light < 0.9 ? 0.035 : 0.025)) return light > 0.93 ? 'white' : 'gray';
    if (way < 24 || way >= 338) {
      if (light > 0.66 || (strong > 0.1 && light > 0.55 && (way >= 338 || way < 10))) return 'pink';
      return way >= 338 && way < 352 && light < 0.5 ? 'purple' : 'red';
    }
    if (way < 45) {
      if (light > 0.76) return 'pink';
      if (strong < 0.1 || (light < 0.42 && way > 30)) return 'brown';
      return way < 36 ? 'red' : light > 0.54 ? 'orange' : 'brown';
    }
    if (way < 78) {
      if ((strong > 0.15 && light > 0.54) || (strong >= 0.105 && light > 0.66)) return 'orange';
      return light < 0.66 ? 'brown' : 'tan';
    }
    if (way < 112) {
      if (light < 0.64) return way < 104 ? 'brown' : 'green';
      return strong >= 0.095 ? 'yellow' : 'tan';
    }
    if (way < 193) return 'green';
    if (way < 278) return 'blue';
    if (way < 292) return light < 0.5 || light > 0.8 ? 'blue' : 'purple';
    if (way < 326) return 'purple';
    return light < 0.56 || (strong < 0.1 && light < 0.7) ? 'purple' : 'pink';
  }
  /* '#rrggbb' for a colour as a point says it, see-through or not; null for one that says none, or that nobody could see. */
  function ink(said) {
    var m = /^#([0-9a-f]{6})(?:[0-9a-f]{2})?$/i.exec(said);
    if (m) return '#' + m[1].toLowerCase();
    m = /^rgba?\( *([0-9]{1,3}) *, *([0-9]{1,3}) *, *([0-9]{1,3}) *(?:, *([0-9.]{1,20}) *)?\)$/i.exec(said);
    if (!m || (m[4] !== undefined && /^[0.]*$/.test(m[4]))) return null;
    return '#' + [m[1], m[2], m[3]].map(function (n) { return ('0' + Math.min(255, +n).toString(16)).slice(-2); }).join('');
  }
  /* Its colours, the most of it first: how far its lines go times how wide they are. Clear water has none. `d`: a payload, or as much of one as this
     reads. */
  function inksOf(d) {
    var pages = d && Array.isArray(d.frames) && d.frames.length ? d.frames.filter(function (f) { return f && typeof f === 'object'; }) : [d || {}];
    var photo = pages.some(function (f) { return !!f.photo; }), much = new Map(), read = new Map();
    pages.forEach(function (page) {
      var ground = !photo && page.background && typeof page.background.color === 'string' ? ink(page.background.color) : null, last = null, clear = false;
      (Array.isArray(page.strokes) ? page.strokes : []).forEach(function (p) {
        if (!p || typeof p.x !== 'number' || typeof p.y !== 'number' || typeof p.size !== 'number' || typeof p.color !== 'string') { last = null; return; }
        if (p.start || !last) clear = !!p.wc && typeof p.wc === 'object' && !(p.wc.p && p.wc.p.length);
        var go = p.start || !last ? p.size : Math.hypot(p.x - last[0], p.y - last[1]);
        last = [p.x, p.y];
        if (p.erase || clear) return;
        if (!read.has(p.color)) read.set(p.color, ink(p.color));
        var color = read.get(p.color);
        if (color && color !== ground) much.set(color, (much.get(color) || 0) + go * p.size);
      });
    });
    var named = {}, whole = 0;
    much.forEach(function (n, color) {
      if (!isFinite(n) || !(n > 0)) return;
      var name = inkName(color);
      named[name] = (named[name] || 0) + n;
      whole += n;
    });
    return Object.keys(named).sort(function (a, b) { return named[b] - named[a] || (a < b ? -1 : 1); }).filter(function (k) { return named[k] >= whole * 0.01; }).join(' ');
  }
  function saidInks(inks) {
    var names = (inks || '').split(' ').filter(Boolean);
    if (names.length > 3) names = names.slice(0, 3).concat('other colors');
    return names.length < 2 ? names.join('') : names.slice(0, -1).join(', ') + ' and ' + names[names.length - 1];
  }
  function count(n, one) { return n + ' ' + one + (n === 1 ? '' : 's'); }
  function spoken(ms) {
    var s = Math.round(ms / 1000), m = Math.round(ms / 60000);
    return s < 60 ? count(Math.max(1, s), 'second') : m < 60 ? count(m, 'minute') : count(Math.floor(m / 60), 'hour') + (m % 60 ? ' ' + count(m % 60, 'minute') : '');
  }
  function overSaid(ms) {
    var d = (+ms || 0) / 864e5;
    return d < 2 ? '' : 'over ' + (d < 14 ? count(Math.round(d), 'day') : d < 61 ? count(Math.round(d / 7), 'week') : d < 730 ? count(Math.round(d / 30.44), 'month') : count(Math.round(d / 365.25), 'year'));
  }
  function hears(o) {
    var whose = o.name + '’s ' + (o.kind || 'drawing'), inks = saidInks(inksOf(o));
    var took = o.pages > 1 ? o.pages + ' pages' : o.drawn > 0 ? 'drawn in ' + spoken(o.drawn) : '', over = took && overSaid(o.over);
    took = (took ? ', ' + took : '') + (over ? ', ' + over : '');
    return inks ? whose.charAt(0).toUpperCase() + whose.slice(1) + ', in ' + inks + took + '.' : 'Play ' + whose + took + '.';
  }

  /* ---- The place ---------------------------------------------------------------------------------------------------------------------------------- */
  var over = null, sheet, pic, box, hint, on = null, look = null, heard = null, high = 0, FIT = 'skribl.tell';
  /* Its look, asked for as this comes, and again by the next press where it did not. */
  function dressed() {
    if (look) return look;
    look = new Promise(function (ok, no) {
      var l = doc.createElement('link');
      l.rel = 'stylesheet'; l.href = V.describecss;
      l.onload = function () { look.here = true; ok(); };
      l.onerror = function () { l.remove(); look = null; no(new Error('its look did not come')); };
      doc.head.appendChild(l);
    });
    look.catch(function () { /* said by whoever presses */ });
    return look;
  }
  function make() {
    over = doc.createElement('div');
    over.className = 'tell-over';
    over.hidden = true;
    over.innerHTML = '<div class="tell" role="dialog" aria-modal="true" aria-labelledby="tellHead"><div class="tell-grip"></div>' +
      '<h2 class="tell-head" id="tellHead"><b>Describe it</b> for somebody who can’t see it</h2><span class="tell-pic"><img alt="" decoding="sync"></span>' +
      '<textarea class="post-input post-textarea" rows="4" dir="auto" aria-labelledby="tellHead" aria-describedby="tellHint" placeholder="As you’d tell a friend on the phone"></textarea>' +
      '<span class="post-speed-hint" id="tellHint"></span><button type="button" class="post-submit">Done</button></div>';
    sheet = over.firstChild; pic = sheet.querySelector('.tell-pic'); box = sheet.querySelector('textarea'); hint = sheet.querySelector('#tellHint');
    doc.body.appendChild(over);
    box.addEventListener('input', function () { left(); on.wrote(box.value); });
    sheet.querySelector('.post-submit').addEventListener('click', close);
    over.addEventListener('click', function (e) { if (e.target === over) close(); });
    if (global.SkriblSheetSwipe) global.SkriblSheetSwipe.attach(sheet, { close: close, handle: sheet.querySelector('.tell-grip') });
    /* (Its Escape is its own, before the sheet under it hears one.) */
    global.addEventListener('keydown', function (e) {
      if (!on || e.key !== 'Escape' || e.isComposing) return;
      e.preventDefault(); e.stopImmediatePropagation();
      close();
    }, true);
    global.addEventListener('pagehide', function () { hear(null); });
    ['focusin', 'focusout'].forEach(function (k) { over.addEventListener(k, rest); });
  }
  /* THE PHONE'S KEYBOARD UNDER IT. Asked of the outermost window there is: a phone takes its keyboard off that one alone, and an editor over a host's page
     is in a frame, which is told nothing of it (lib/textwrite.js outer, lib/bloob.js room). The place keeps to what can be seen, its own paper going on
     behind the keys, and gives up the room its foot has for the home bar. WHERE A PHONE LAYS ITS BAR OVER WHAT IT SAYS CAN BE SEEN and does not say so
     (the owner's iPhone, Nov 22: lib/textwrite.js over-bar) there is less taken than keys and bar come to, and the paper keeps the bar's room under Done. */
  function outer() { return global.SkriblText && global.SkriblText.outer ? global.SkriblText.outer() : { w: global, off: 0 }; }
  function keys() {
    if (!on) return;
    var out = outer(), W = out.w, v = W.visualViewport, phone = !!v && global.innerWidth <= 640 && Math.abs((v.scale || 1) - 1) < 0.01;
    var top = phone ? Math.max(0, v.offsetTop - out.off) : 0, foot = phone ? Math.min(global.innerHeight, v.offsetTop + v.height - out.off) : global.innerHeight;
    var k = phone ? W.innerHeight - v.height : 0, up = k > 120;
    over.style.top = up ? top + 'px' : '';
    over.style.bottom = up ? 'auto' : '';
    over.style.height = up ? foot - top + 'px' : '';
    sheet.style.maxHeight = up ? foot - top - 12 + 'px' : '';
    over.classList.toggle('is-keys', up);
    over.classList.toggle('is-bare', up && k < W.innerHeight * 0.43 && /iPhone/.test(global.navigator.userAgent));
    var more = up ? sheet.scrollHeight - sheet.clientHeight : 0;
    if (more > 1 && !pic.hidden) {
      high = Math.max(48, pic.offsetHeight - more);
      sheet.style.setProperty('--tell-high', high + 'px');
      try { global.localStorage.setItem(FIT, JSON.stringify({ w: global.innerWidth, h: high })); } catch (e) { /* asked again the next time */ }
    }
  }
  function hear(W) {
    if (heard) try { ['resize', 'scroll'].forEach(function (k) { heard.removeEventListener(k, keys); }); } catch (e) { /* its page has gone */ }
    heard = W && W.visualViewport || null;
    if (heard) ['resize', 'scroll'].forEach(function (k) { heard.addEventListener(k, keys); });
  }
  /* READ AGAIN UNTIL IT RESTS: coming or going, a phone can say a size it is only passing through, and then nothing more (the owner's iPhone, Nov 14:
     social/static/social.js). */
  function rest() { keys(); [120, 300, 700, 1600].forEach(function (ms) { setTimeout(keys, ms); }); }
  function left() {
    var n = on.most - box.value.length;
    hint.textContent = n > NEAR ? SAYS : SAYS + ' ' + (n > 0 ? count(n, 'letter') + ' left.' : 'That’s as long as it can be.');
  }
  function still() { return global.matchMedia('(prefers-reduced-motion: reduce)').matches; }
  function open(o) {
    if (on) return;
    if (!over) make();
    on = o;
    on.most = o.most || 500;
    box.maxLength = on.most;
    box.value = o.text || '';
    left();
    pic.hidden = !o.picture;
    if (o.picture) {
      pic.firstChild.src = o.picture;
      pic.style.background = o.ground || '';
      pic.style.setProperty('--tell-ratio', (o.ratio || 1.3333).toFixed(4));
    }
    try { var fit = JSON.parse(global.localStorage.getItem(FIT) || 'null'); if (fit && fit.w === global.innerWidth && fit.w <= 640) sheet.style.setProperty('--tell-high', fit.h + 'px'); else sheet.style.removeProperty('--tell-high'); } catch (e) { /* the size it has by itself */ }
    over.hidden = false;
    hear(outer().w);
    keys();
    /* THE BOX HAS THE CARET BEFORE THE PRESS IS OVER, or an iPhone brings no keyboard. */
    if (global.SkriblModal) global.SkriblModal.open(sheet, o.opener || null);
    box.focus({ preventScroll: true });
    box.setSelectionRange(box.value.length, box.value.length);
    if (still() || !over.animate) return;
    over.animate([{ backgroundColor: 'transparent' }, {}], { duration: 260, easing: 'ease' });
    var S = global.SkriblSheetSwipe;
    if (S && S.isBottomSheet(sheet)) S.slideIn(sheet);
    else sheet.animate([{ opacity: 0, transform: 'translate(-50%, calc(-50% + 10px)) scale(.97)' }, {}], { duration: 220, easing: 'cubic-bezier(.2, .8, .2, 1)' });
  }
  function close() {
    if (!on) return;
    var o = on, S = global.SkriblSheetSwipe;
    o.wrote(box.value);
    on = null;
    hear(null);
    function gone() { over.hidden = true; over.classList.remove('is-keys', 'is-bare'); over.style.cssText = ''; sheet.style.maxHeight = ''; pic.firstChild.removeAttribute('src'); }
    if (global.SkriblModal) global.SkriblModal.close(sheet);      // (the keyboard goes with the caret)
    if (o.done) o.done();
    if (S && S.isBottomSheet(sheet)) S.slideOut(sheet, { done: gone, fadeBg: [over] });
    else if (still() || !over.animate) gone();
    else over.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 160, easing: 'ease', fill: 'forwards' }).onfinish = function () { gone(); this.cancel(); };
  }
  dressed();
  global.SkriblDescribe = { open: open, close: close, ready: function () { return dressed(); }, isReady: function () { return !!(look && look.here); }, isOpen: function () { return !!on; },
    hears: hears, inkName: inkName, inksOf: inksOf, saidInks: saidInks, spoken: spoken };
})(window);
