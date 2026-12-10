/* Photo fit geometry and its blur — the part both editors and every player must agree on.
 *
 * (THE BLUR, below: the photo softened in the drawing's own pixels, with no
 * rim at its edges, wherever it shows.)
 *
 * WHAT IS SHARED: where a background photo lands on the canvas. Given the
 * image's natural size, the canvas size, a fit mode, a crop offset and a zoom,
 * this returns the destination rectangle. Pad drew it inline (drawPhotoFitted),
 * Flip computed it inline (photoRect), and the player used Pad's copy — three
 * call sites, two implementations, one of which could not read the vocabulary
 * the other wrote.
 *
 * THE VOCABULARY, and why normalise() exists.
 *
 * The third fit is labelled "Stretch" on both surfaces, but the shared partial
 * carried `data-fit="{{ 'fill' if kind == 'flip' else 'stretch' }}"` — the
 * markup was bent to fit two controller vocabularies rather than the
 * controllers agreeing. `stretch` is the value that travels: flip.js
 * translates 'fill' -> 'stretch' when it builds the post payload, so 'stretch'
 * is what the player and the database see, and 'fill' is a Flip-local alias.
 *
 * That translation ran in exactly ONE direction. Flip's restore whitelist was
 * ['cover','contain','fill'], so the value Flip itself posts was rejected on
 * the way back in and fell through to 'cover'; and photoRect only special-cased
 * 'fill', so a 'stretch' that did get in rendered as cover while NO fit button
 * showed as active. A surface that cannot read what it writes is the drift this
 * module exists to end.
 *
 * normalise() therefore accepts both spellings and returns the canonical one.
 * It does NOT change what either surface stores: Flip may keep saying 'fill'
 * internally, because normalising on the way in costs nothing and changing a
 * persisted vocabulary is a decision about live data, not a refactor.
 */
(function () {
  'use strict';

  var CANON = ['cover', 'contain', 'stretch'];
  // 'fill' is Flip's local spelling of 'stretch'. It is an ALIAS, not a fourth
  // mode: a fourth mode would need a fourth button.
  var ALIAS = { fill: 'stretch' };

  /* normalise(fit) -> 'cover' | 'contain' | 'stretch'
   * Anything unrecognised becomes 'cover', which is the default both surfaces
   * already fell back to, so an unknown value degrades the way it used to. */
  function normalise(fit) {
    var f = String(fit == null ? '' : fit).trim().toLowerCase();
    if (ALIAS[f]) f = ALIAS[f];
    return CANON.indexOf(f) === -1 ? 'cover' : f;
  }

  /* rect(iw, ih, cw, ch, opts) -> { x, y, w, h }
   *
   * opts: { fit, offX, offY, zoom }. Returns the destination rectangle to draw
   * the image into, in canvas units.
   *
   *   stretch  fills the canvas, ignoring aspect ratio, offset and zoom
   *   contain  fits entirely inside, CENTRED — offset and zoom do not apply,
   *            because there is nothing cropped to choose between
   *   cover    fills the canvas, crops the overflow, and is the only mode
   *            where offset and zoom mean anything
   *
   * Degenerate input returns the whole canvas rather than NaN: a zero-width
   * image is not a reason to paint nothing at coordinates the caller cannot
   * debug.
   */
  function rect(iw, ih, cw, ch, opts) {
    opts = opts || {};
    iw = Number(iw); ih = Number(ih); cw = Number(cw); ch = Number(ch);
    if (!(iw > 0) || !(ih > 0) || !(cw > 0) || !(ch > 0)) {
      return { x: 0, y: 0, w: cw > 0 ? cw : 0, h: ch > 0 ? ch : 0 };
    }
    var fit = normalise(opts.fit);
    if (fit === 'stretch') return { x: 0, y: 0, w: cw, h: ch };

    var scale;
    if (fit === 'contain') {
      scale = Math.min(cw / iw, ch / ih);
    } else {
      var z = Number(opts.zoom);
      // Zoom multiplies the cover scale. A missing or absurd zoom means 1, not
      // a collapsed image.
      if (!Number.isFinite(z) || z <= 0) z = 1;
      scale = Math.max(cw / iw, ch / ih) * z;
    }
    var w = iw * scale, h = ih * scale;

    // Only cover has anything cropped to choose between, so only cover reads
    // the offset. 0.5 is centred.
    var fx = 0.5, fy = 0.5;
    if (fit === 'cover') {
      var ox = Number(opts.offX), oy = Number(opts.offY);
      if (Number.isFinite(ox)) fx = ox;
      if (Number.isFinite(oy)) fy = oy;
    }
    return { x: (cw - w) * fx, y: (ch - h) * fy, w: w, h: h };
  }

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
   * would cost what keeping it saves. */
  var kept = typeof WeakMap === 'function' ? new WeakMap() : null, spare = null;
  function paint(ctx, img, r, blur, u, w, h) {
    var t = ctx.getTransform ? ctx.getTransform() : null;
    var s = (t && Math.sqrt(t.a * t.a + t.b * t.b)) || 1;
    var px = (Number(blur) > 0 ? Number(blur) : 0) * (u > 0 ? u : 1) * s;
    if (!(px > 0) || !('filter' in ctx) || typeof document === 'undefined') {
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
    o.filter = 'blur(' + px + 'px)';
    o.drawImage(L, -m, -m);
    L.width = L.height = 1;                          // the scratch's pixels back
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
    var r = rect(img.naturalWidth, img.naturalHeight, W, H, {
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

  window.SkriblPhotoFit = { rect: rect, normalise: normalise, FITS: CANON.slice(), paint: paint, screen: screen };
}());
