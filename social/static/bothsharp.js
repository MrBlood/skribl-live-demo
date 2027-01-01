/* THE DRAW-BACKS FROM BEFORE THE SHARP PICTURE (the owner, Dec 31, of their own on Home, before play and after: "First looks low res?"; posts.py hands_rest and
 * hands_mend). One posted before Jan 1 rests on its small card, drawn up to more than three times its size: the sharp picture had come with it, and was let go. A PAGE OF
 * WHOEVER POSTED IT makes that picture again, from its own lines, once; the site keeps it, and from then on everybody has it and this file is asked for no more.
 *
 * ONLY WHERE IT IS THE SAME PICTURE. What a drawing rests on is not always its end: its maker may have picked a moment of it, or wrapped it. So the one that is made is laid
 * beside the small one that is there, and where the two are not alike the card stays as it was.
 *
 * One at a time, once the page is still, and only for one that is on the screen. Nothing is said of it: the picture is sharp. Whatever is in its way (no signal, a browser
 * that saves data, a page being left) leaves the card as it was, for the next time. Its drawing is asked for as nobody's play (rest=1). Its words' card comes with this
 * file's own tag, so a page with none of them never asks for it. */
(function () {
  'use strict';
  var doc = document, AT = 'data-hands-mend', LONG = 1600, MOST = 900000, token = doc.querySelector('meta[name="social-csrf"]'), due = [], busy = false;
  if (window.SocialBothSharp || !token || !window.fetch || !window.IntersectionObserver || (navigator.connection && navigator.connection.saveData)) return;
  window.SocialBothSharp = true;
  function soon(f) { if (window.requestIdleCallback) window.requestIdleCallback(f, { timeout: 4000 }); else setTimeout(f, 400); }
  function wait(ms) { return new Promise(function (ok) { setTimeout(ok, ms); }); }
  function picture(c) {
    var url = c.toDataURL('image/webp', .86);
    if (url.indexOf('data:image/webp') !== 0) url = c.toDataURL('image/jpeg', .86);      // (an iPhone writes no WebP)
    return url.length * .75 <= MOST ? url : null;
  }
  // Its player again with no picture to rest on, out of sight: one like that rests on the drawing itself, finished (Skribl's inlineplayer.js attach).
  // Two pictures of one drawing, small and in gray: how far apart they are, as a share of how much there is to see (0: the same).
  function apart(poster, c) {
    var d = poster._d || [0, 0, 1200, 630], k = poster.naturalWidth / 1200, w = 72, h = Math.max(1, Math.round(w * c.height / c.width));
    function grays(src, x, y, sw, sh) {
      var s = doc.createElement('canvas'), g, p, out = [], i;
      s.width = w; s.height = h; g = s.getContext('2d', { willReadFrequently: true }); g.imageSmoothingQuality = 'high';
      g.drawImage(src, x, y, sw, sh, 0, 0, w, h); p = g.getImageData(0, 0, w, h).data;
      for (i = 0; i < p.length; i += 4) out.push(p[i] * .3 + p[i + 1] * .59 + p[i + 2] * .11);
      return out;
    }
    var a = grays(poster, d[0] * k, d[1] * k, d[2] * k, d[3] * k), b = grays(c, 0, 0, c.width, c.height), mid = a.slice().sort(function (x, y) { return x - y; })[a.length >> 1], off = 0, all = a.length * .5;
    a.forEach(function (v, i) { off += Math.abs(v - b[i]); all += Math.abs(v - mid); });
    return off / all;
  }
  function paint(box, drawing, poster) {
    var size = drawing.canvasSize || {}, w = size.cssWidth || 816, h = size.cssHeight || 612, copy = box.cloneNode(true), photo = ((drawing.frames || [])[0] || {}).photo || drawing.photo;
    copy.style.cssText = 'position:fixed;left:-20000px;top:0;margin:0;max-width:none;width:' + w + 'px;height:' + h + 'px;aspect-ratio:' + w + '/' + h;
    copy.setAttribute('aria-hidden', 'true'); copy.inert = true;
    doc.body.appendChild(copy);
    window.SkriblInline.attach(copy, drawing, { dpr: Math.min(LONG / Math.max(w, h), 3) });
    return wait(photo ? 1800 : 400).then(function () {
      var c = copy.querySelector('.skribl-inline-canvas'), url = c && c.width > 400 && poster.naturalWidth && apart(poster, c) < .4 ? picture(c) : null;
      copy.remove();
      return url;
    }, function (e) { copy.remove(); throw e; });
  }
  function mend(card) {
    var url = card.getAttribute(AT), box = card.querySelector('.skribl-inline'), poster = box && box.querySelector('.skribl-inline-poster');
    card.removeAttribute(AT);
    if (!url || !poster || !window.SkriblInline) return Promise.resolve();
    return fetch(box.getAttribute('data-skribl-api') + '/' + box.getAttribute('data-skribl-id') + '?rest=1', { credentials: 'same-origin' })
      .then(function (r) { if (!r.ok) throw new Error(String(r.status)); return r.json(); })
      .then(function (j) { return paint(box, j.skribl, poster); })
      .then(function (large) {
        if (!large) return;
        return fetch(url, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token.getAttribute('content') }, body: JSON.stringify({ large: large }) })
          .then(function (r) { if (!r.ok || !poster.isConnected) return; poster.style.cssText = ''; poster.classList.add('is-whole'); poster.src = large; });
      });
  }
  function next() {
    var card = !busy && due.shift();
    if (!card) return;
    busy = true;
    soon(function () {
      function on() { busy = false; next(); }
      try { mend(card).then(on, on); } catch (e) { on(); }
    });
  }
  function begin() {
    var io = new IntersectionObserver(function (all) {
      all.forEach(function (e) { if (e.isIntersecting) { io.unobserve(e.target); due.push(e.target); } });
      next();
    });
    [].forEach.call(doc.querySelectorAll('[' + AT + ']'), function (c) { io.observe(c); });
  }
  if (doc.readyState === 'complete') wait(1200).then(begin); else window.addEventListener('load', function () { wait(1200).then(begin); });
})();
