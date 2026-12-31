/* A background photo's blur, in the drawing's own pixels and with no rim at its edges, wherever it shows.
 *
 * (The owner's "Yes on the blur", Dec 10: option A of the Photo Blur mock;
 * FUTURE.md 6au.) Its own module, beside lib/photofit.js, whose geometry it
 * uses (rect): the editors load both; a post's player (inlineplayer.js) and
 * the link page (app.js) fetch this one only for a photo that is softened,
 * so a page of posts without one pays nothing for it (verify_inline's budget
 * counts every byte a host is served, and this is more than three times
 * photofit.js). Not there, a post's player softens the photo by the canvas
 * itself, by the same number of the drawing's pixels, and only its edges
 * differ (no carry, below).
 */
(function () {
  'use strict';

  /* THE BLUR, IN THE DRAWING'S OWN PIXELS (the owner's "Yes on the blur",
   * Dec 10: option A of the Photo Blur mock). A photo's `blur` is so many of
   * the drawing's own pixels, the ruler its pen sizes use, wherever it shows:
   * the editors on a phone or a desk, the posted picture and its card, a file,
   * a card at rest and playing, the link page. Before, each surface read the
   * number in its own pixels, and Blur 6 was 3.97% of a drawing's width in
   * the Pad on a 3x phone and 0.59% in the picture it posted (FUTURE.md 6au).
   *
   * paint(ctx, img, r, blur, u, w, h): the photo into rect r of a w x h
   * surface, in ctx's units, u of them to one of the drawing's pixels,
   * softened by `blur` of the drawing's pixels. A canvas's filter works in its
   * bitmap's pixels whatever the transform (Chromium, measured), so the
   * transform's scale is read here and the caller says only its units.
   *
   * AND NO RIM. A blur fades a picture into whatever lies under its edges, so
   * a photo that reaches the drawing's edge came out darker or paler there
   * (the dark rim of the mock). Where the photo meets or passes an edge of the
   * surface, its own last row or column is carried on past it, over the
   * blur's reach, before it is softened and laid back clipped to the surface:
   * the photo keeps its colour to the drawing's edge. An edge of the photo
   * inside the surface (a contained photo's) softens into the ground, as a
   * photo's own edge would.
   *
   * The softened photo is kept, a few per image, and laid again from what was
   * kept: a replay or Flip paints it every frame, and softening it every frame
   * would cost what keeping it saves.
   *
   * ON AN iPHONE A CANVAS HAS NO FILTER (Safari keeps it switched off, 18 to 26:
   * asked of Apple's own iPhone 17, Dec 31), and from Dec 10 until then the
   * photo was laid there as sharp as it came, whatever Blur said. Where there
   * is none it is softened by hand (byHand, below). */
  var kept = typeof WeakMap === 'function' ? new WeakMap() : null, spare = null;
  function paint(ctx, img, r, blur, u, w, h) {
    var t = ctx.getTransform ? ctx.getTransform() : null;
    var s = (t && Math.sqrt(t.a * t.a + t.b * t.b)) || 1;
    var px = (Number(blur) > 0 ? Number(blur) : 0) * (u > 0 ? u : 1) * s;
    if (!(px > 0) || typeof document === 'undefined') {
      ctx.drawImage(img, r.x, r.y, r.w, r.h);
      return;
    }
    // A photo still on its way has nothing to soften yet, and nothing is kept
    // for it: what was kept would be empty for good.
    if (img.complete === false || img.naturalWidth === 0) return;
    var bw = Math.max(1, Math.round(w * s)), bh = Math.max(1, Math.round(h * s));
    // The photo's own source is compared as itself, never written into the
    // key: a photo is a data URL of a megabyte or more.
    var key = [r.x, r.y, r.w, r.h, px, bw, bh].join('|'), src = img.src;
    var list = kept ? kept.get(img) || [] : [], got = null;
    for (var i = 0; i < list.length; i++) if (list[i].key === key && list[i].src === src) got = list[i];
    if (!got) {
      got = { key: key, src: src, cv: document.createElement('canvas') };
      soften(got.cv, img, r, px, s, bw, bh);
      list.unshift(got);
      if (list.length > 4) list.length = 4;
      if (kept) kept.set(img, list);
    }
    ctx.drawImage(got.cv, 0, 0, w, h);
  }

  // The photo carried past the surface's edges and softened, into cv at the
  // surface's own bitmap size (bw x bh, s of its pixels to a unit of r).
  function soften(cv, img, r, px, s, bw, bh) {
    var m = Math.ceil(px * 3);                       // the blur's reach, three of its lengths
    var L = spare || (spare = document.createElement('canvas'));
    L.width = bw + 2 * m; L.height = bh + 2 * m;
    var g = L.getContext('2d');
    g.imageSmoothingQuality = 'high';
    var iw = img.naturalWidth || img.width, ih = img.naturalHeight || img.height;
    var x0 = m + r.x * s, y0 = m + r.y * s, x1 = m + (r.x + r.w) * s, y1 = m + (r.y + r.h) * s;
    // Carried on where the photo reaches an edge of the surface (within half a pixel).
    var l0 = r.x * s <= 0.5 ? 0 : x0, t0 = r.y * s <= 0.5 ? 0 : y0;
    var r1 = (r.x + r.w) * s >= bw - 0.5 ? L.width : x1, b1 = (r.y + r.h) * s >= bh - 0.5 ? L.height : y1;
    g.drawImage(img, x0, y0, x1 - x0, y1 - y0);
    if (l0 < x0) g.drawImage(img, 0, 0, 1, ih, l0, y0, x0 - l0, y1 - y0);
    if (r1 > x1) g.drawImage(img, iw - 1, 0, 1, ih, x1, y0, r1 - x1, y1 - y0);
    if (t0 < y0) g.drawImage(img, 0, 0, iw, 1, x0, t0, x1 - x0, y0 - t0);
    if (b1 > y1) g.drawImage(img, 0, ih - 1, iw, 1, x0, y1, x1 - x0, b1 - y1);
    if (l0 < x0 && t0 < y0) g.drawImage(img, 0, 0, 1, 1, l0, t0, x0 - l0, y0 - t0);
    if (r1 > x1 && t0 < y0) g.drawImage(img, iw - 1, 0, 1, 1, x1, t0, r1 - x1, y0 - t0);
    if (l0 < x0 && b1 > y1) g.drawImage(img, 0, ih - 1, 1, 1, l0, y1, x0 - l0, b1 - y1);
    if (r1 > x1 && b1 > y1) g.drawImage(img, iw - 1, ih - 1, 1, 1, x1, y1, r1 - x1, b1 - y1);
    cv.width = bw; cv.height = bh;
    var o = cv.getContext('2d');
    if ('filter' in o) {
      o.filter = 'blur(' + px + 'px)';
      o.drawImage(L, -m, -m);
    } else byHand(o, L, m, px);
    L.width = L.height = 1;                          // the scratch's pixels back
  }

  /* BY HAND: the photo made small, so its softness is a few pixels; three box
   * passes each way there, which is a gaussian to within a few parts in 255
   * (the box's ends count for a part, so any softness can be had, not the odd
   * numbers alone); and laid back large. Making it small and large again
   * softens it a little too, a quarter of a small pixel squared, and that is
   * taken off. Its colours are weighed by how solid they are, or a photo that
   * ends inside the drawing would darken at its edge. */
  function byHand(o, L, m, px) {
    var f = Math.max(1, Math.min(px / 2, Math.max(L.width, L.height) / 480));
    var w = Math.ceil(L.width / f), h = Math.ceil(L.height / f), t = document.createElement('canvas');
    t.width = w; t.height = h;
    var g = t.getContext('2d', { willReadFrequently: true }), d, a, b, i, c;
    g.imageSmoothingQuality = o.imageSmoothingQuality = 'high';
    g.drawImage(L, 0, 0, w, h);
    d = g.getImageData(0, 0, w, h);
    a = new Float32Array(d.data); b = new Float32Array(a.length);
    var q = (px * px / f / f - (f > 1 ? 0.25 : 0)) / 3;                 // what each pass has to do of it
    var k = Math.floor((Math.sqrt(12 * q + 1) - 1) / 2);                // whole pixels either side,
    var e = (2 * k + 1) * (k * (k + 1) - 3 * q) / (6 * (q - (k + 1) * (k + 1)));      // and the part of the next
    function pass(from, to, len, many, step, next) {
      for (var j = 0; j < many; j++) for (c = 0; c < 4; c++) {
        var at = j * next + c, end = (len - 1) * step, s = 0, x, p;
        for (x = -k; x <= k; x++) s += from[at + Math.max(0, Math.min(end, x * step))];
        for (x = p = 0; x < len; x++, p += step) {
          var hi = from[at + Math.min(end, p + (k + 1) * step)];
          to[at + p] = (s + e * (from[at + Math.max(0, p - (k + 1) * step)] + hi)) / (2 * (k + e) + 1);
          s += hi - from[at + Math.max(0, p - k * step)];
        }
      }
    }
    for (i = 0; i < a.length; i++) if (i % 4 < 3) a[i] *= a[i | 3] / 255;
    for (i = 0; i < 3; i++) { pass(a, b, w, h, 4, w * 4); pass(b, a, h, w, w * 4, 4); }
    for (i = 0; i < a.length; i++) d.data[i] = i % 4 < 3 && a[i | 3] ? a[i] * 255 / a[i | 3] : a[i];
    g.putImageData(d, 0, 0);
    o.drawImage(t, -m, -m, L.width, L.height);
  }

  /* THE PAD'S OWN PHOTO, AND THE LINK PAGE'S, is an <img> behind the canvas,
   * fitted in CSS (object-fit, object-position, a scale for its zoom), and a
   * CSS blur fades it at the drawing's edges as a canvas's does. While it is
   * softened, a canvas laid just over it paints it instead, through paint():
   * the same photo, in the same place, its edges carried on. screen(img,
   * own, blur) is called by app.js whenever the photo's blur is set, `own` a
   * function giving the drawing's own width; from then on the canvas follows
   * the img itself (its box, its fit, place and zoom, its showing and its
   * opacity, read off the img as the editors set them), so no code that moves
   * the photo has to know it is there. A photo whose softening is taken off
   * (its CSS filter cleared, as a reset or a new photo does) is the img's
   * own again until the blur is set once more. */
  function screen(img, own, blur) {
    var cv = img._soft;
    if (!cv) {
      cv = img._soft = document.createElement('canvas');
      cv.setAttribute('aria-hidden', 'true');
      cv.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none;z-index:0;border-radius:var(--r-frame);display:none';
      img.parentNode.insertBefore(cv, img.nextSibling);
      var soon = function () {
        if (cv._q) return;
        cv._q = 1;
        requestAnimationFrame(function () { cv._q = 0; drawSoft(img, cv); });
      };
      if (window.ResizeObserver) new ResizeObserver(soon).observe(img);
      if (window.MutationObserver) new MutationObserver(soon).observe(img, { attributes: true, attributeFilter: ['style', 'src'] });
      img.addEventListener('load', soon);
    }
    cv._own = own;
    cv._blur = Number(blur) > 0 ? Number(blur) : 0;
    drawSoft(img, cv);
  }

  function drawSoft(img, cv) {
    var st = img.style, blur = cv._blur || 0;
    var on = blur > 0 && !!st.filter && st.display !== 'none' && !!img.src && img.complete && img.naturalWidth > 0;
    if (st.visibility !== (on ? 'hidden' : '')) st.visibility = on ? 'hidden' : '';
    cv.style.display = on ? '' : 'none';
    if (!on) return;
    var W = img.clientWidth, H = img.clientHeight, d = window.devicePixelRatio || 1;
    if (!(W > 0 && H > 0)) return;
    var own = (cv._own && cv._own()) || W;
    var pos = (st.objectPosition || '50% 50%').split(' '), z = /scale\(([\d.]+)/.exec(st.transform || '');
    var r = window.SkriblPhotoFit.rect(img.naturalWidth, img.naturalHeight, W, H, {
      fit: st.objectFit === 'contain' ? 'contain' : st.objectFit === 'fill' ? 'stretch' : 'cover',
      offX: parseFloat(pos[0]) / 100, offY: parseFloat(pos[1] || pos[0]) / 100, zoom: z ? parseFloat(z[1]) : 1 });
    var bw = Math.round(W * d), bh = Math.round(H * d);
    if (cv.width !== bw || cv.height !== bh) { cv.width = bw; cv.height = bh; }
    var c = cv.getContext('2d');
    c.setTransform(d, 0, 0, d, 0, 0);
    c.clearRect(0, 0, W, H);
    paint(c, img, r, blur, W / own, W, H);
    cv.style.opacity = st.opacity;
  }

  window.SkriblPhotoBlur = { paint: paint, screen: screen };
}());
