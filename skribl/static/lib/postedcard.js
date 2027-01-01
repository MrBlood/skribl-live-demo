/* Compositing /s/<id>/card.png — the post-time half of lib/sharecard.js.
 *
 * The share card is a 1200x630 Open Graph canvas with the drawing contained
 * inside it, a margin around it and a strip at the bottom for the brand mark.
 * It is what a shared link unfurls with, and (cropped back to the drawing) what
 * an idle post shows in a feed and what a tile shows on the profile.
 *
 * EDITORS ONLY, and that is the whole reason this is not in lib/sharecard.js.
 * Same rule as lib/postedaudio.js: the player never posts, and neither does a
 * host's feed. A page embedding the in-post player has no drawing to
 * composite, and since v281 does not load sharecard.js either — its poster
 * crop is literals in inlineplayer.css, checked against band() by
 * verify_inline.py rather than computed in the page. Merging the two put this
 * canvas work on every feed page and blew verify_inline.py's embed ratchet,
 * which is what that ratchet is for.
 *
 * IT LIVED IN editor_post.js, WHICH IS PAD-ONLY, AND THAT WAS A REAL DEFECT.
 * flip.js has its own post path and never built a card — grep it before this
 * change and there is no payload.thumbnail anywhere in that file — so EVERY
 * Flip post fell back to the static branded og-card: on its /s/<id> unfurl, as
 * the in-post player's idle poster, and as its tile in the profile's Skribls
 * tab. Three surfaces showing an advert instead of the drawing. Same shape as
 * the bug verify_flipmeta.py records ("a whole control surface that was never
 * built on one of the two editors"), and invisible for the same reason: the
 * author who posted it never looks at their own unfurl.
 *
 * Each editor supplies its own FLAT CANVAS — the Pad flattens its live canvas
 * over the photo, Flip composites a page through drawFrameTo() — because
 * flattening is the part that genuinely differs between a recording and an
 * animation. Everything after that is one implementation.
 */
(function (global) {
  'use strict';

  function geom() {
    /* Inline fallback, as every consumer of lib/ keeps: a surface that somehow
     * loads without sharecard.js composites exactly as it always did. */
    var SC = global.SkriblShareCard;
    return SC || { CARD_W: 1200, CARD_H: 630, FOOTER: 84,
                   PLATE_R: 18, PLATE_LW: 2,
                   drawingRect: function (w, h) {
                     var aw = 1092, ah = 492;
                     var k = Math.min(aw / w, ah / h);
                     var dw = Math.round(w * k), dh = Math.round(h * k);
                     return { x: Math.round((1200 - dw) / 2),
                              y: Math.round((630 - 84 - dh) / 2), w: dw, h: dh };
                   } };
  }

  function roundRect(c, x, y, w, h, r) {
    c.beginPath();
    c.moveTo(x + r, y);
    c.arcTo(x + w, y, x + w, y + h, r);
    c.arcTo(x + w, y + h, x, y + h, r);
    c.arcTo(x, y + h, x, y, r);
    c.arcTo(x, y, x + w, y, r);
    c.closePath();
  }

  /* A HOST'S OWN MARK UNDER THE DRAWING (the owner, Dec 10, of the strip at
   * Blooby's address: 'Just "blooby." No blooby icon'). Where the page wears a
   * host's mark at the top (_skribl_brand_own.html; skribl/brand.py), the card
   * a shared drawing shows wears that mark under the drawing, in place of
   * Skribl's star and name. Skribl's own pages, its own app and any page
   * without one keep Skribl's.
   *
   * READ OFF THE PAGE, AS THE HOST GAVE IT: an <svg> drawn in paths (and
   * groups), as Blooby's "blooby." is. Any other markup (an <img>, a circle,
   * text) leaves the card Skribl's, since part of a mark is not the mark.
   * DRAWN AS PATHS, never as a picture of the SVG: an SVG drawn into a canvas
   * can taint it in some browsers, and a tainted card cannot be saved, which
   * would cost the post its picture.
   *
   * WHERE AND HOW BIG: the hand at 54px for its 30 units (_skribl_brand_mark.html),
   * so its line, 2.3 units, is 4.1px, as heavy as Skribl's name beside its
   * star; the middle of its tall letters (their tops near 3, the baseline at
   * 23.4) on the strip's middle line; the mark's own box centred across. A
   * paint given as currentColor (or one a canvas cannot take: a gradient, a
   * variable, or none at all, where SVG would fill black) is the purple that
   * reads on the card's dark ground, #8f74ff at 5.3:1; a colour the markup
   * names itself (Blooby's blush period) keeps its own. */
  var HOST_INK = '#8f74ff', HAND_PX = 1.8, HAND_MID = 13.2;

  function hostMark() {
    try {
      if (typeof document === 'undefined') return null;
      var kept = document.getElementById('ownMark');      /* (where the pill has the mark's place in the bar: _skribl_side_pill.html) */
      var svg = document.querySelector('.brand-own > svg') || (kept && kept.content.querySelector('svg'));
      var vb = svg && svg.viewBox && svg.viewBox.baseVal;
      if (!vb || !(vb.width > 0) || !(vb.height > 0)) return null;
      var all = svg.getElementsByTagName('*'), paths = [];
      for (var i = 0; i < all.length; i++) {
        var tag = all[i].localName;
        if (tag === 'path') paths.push(all[i]);
        else if (tag !== 'g' && tag !== 'title' && tag !== 'desc') return null;
      }
      var out = [];
      for (var j = 0; j < paths.length; j++) {
        var p = paths[j], d = p.getAttribute('d');
        if (!d) continue;
        var chain = [];   /* its groups' transforms and its own, outermost first */
        for (var n = p; n && n !== svg; n = n.parentNode) {
          var list = n.transform && n.transform.baseVal;
          var t = list && list.numberOfItems ? list.consolidate() : null;
          if (t) chain.unshift(t.matrix);
        }
        out.push({ d: d, chain: chain, stroke: paint(p, svg, 'stroke'), fill: paint(p, svg, 'fill'),
                   width: parseFloat(given(p, svg, 'stroke-width')) || 1,
                   cap: given(p, svg, 'stroke-linecap') || 'butt',
                   join: given(p, svg, 'stroke-linejoin') || 'miter' });
      }
      return out.length ? { vb: vb, paths: out } : null;
    } catch (e) {
      return null;
    }
  }

  /* A presentation attribute as SVG inherits it: the path's own, else its
   * nearest group's, else the svg's. */
  function given(el, svg, name) {
    for (var n = el; n; n = n === svg ? null : n.parentNode) {
      var v = n.getAttribute && n.getAttribute(name);
      if (v) return v.trim();
    }
    return null;
  }

  function paint(el, svg, name) {
    var v = given(el, svg, name);
    if (v === 'none' || (v == null && name === 'stroke')) return null;
    if (v == null || v === 'currentColor' || /^(url|var)\(/i.test(v)) return HOST_INK;
    return v;
  }

  function drawHostMark(c, mk, cardW, mid) {
    var vb = mk.vb;
    c.save();
    c.translate(cardW / 2 - (vb.x + vb.width / 2) * HAND_PX, mid - (vb.y + HAND_MID) * HAND_PX);
    c.scale(HAND_PX, HAND_PX);
    for (var i = 0; i < mk.paths.length; i++) {
      var p = mk.paths[i], path = new Path2D(p.d);
      c.save();
      for (var j = 0; j < p.chain.length; j++) {
        var m = p.chain[j];
        c.transform(m.a, m.b, m.c, m.d, m.e, m.f);
      }
      if (p.fill) { c.fillStyle = HOST_INK; c.fillStyle = p.fill; c.fill(path); }
      if (p.stroke) {
        c.lineWidth = p.width; c.lineCap = p.cap; c.lineJoin = p.join;
        c.strokeStyle = HOST_INK; c.strokeStyle = p.stroke;
        c.stroke(path);
      }
      c.restore();
    }
    c.restore();
  }

  /* Compose the card. `flat` is an already-flattened canvas of the drawing —
   * ground, photo and strokes, no chrome. Returns a data URL, or null if
   * anything throws: a missing card falls back to the branded image
   * server-side, and a post must never fail over one. With `pair`, the card
   * and its small one, { full, small } (buildPair, below). */
  function build(flat, pair) {
    try {
      if (typeof document === 'undefined') return null;
      var G = geom();
      var CARD_W = G.CARD_W, CARD_H = G.CARD_H, FOOTER = G.FOOTER;
      var PLATE_R = G.PLATE_R, PLATE_LW = G.PLATE_LW;
      var card = document.createElement('canvas');
      card.width = CARD_W; card.height = CARD_H;
      var c = card.getContext('2d');

      /* Ground + soft accent wash (echoes the static og-card). */
      c.fillStyle = '#0b0d12';
      c.fillRect(0, 0, CARD_W, CARD_H);
      var wash = c.createRadialGradient(CARD_W * 0.5, CARD_H * 0.28, 40,
                                        CARD_W * 0.5, CARD_H * 0.28, CARD_W * 0.7);
      wash.addColorStop(0, 'rgba(124,92,255,0.16)');
      wash.addColorStop(1, 'rgba(124,92,255,0)');
      c.fillStyle = wash;
      c.fillRect(0, 0, CARD_W, CARD_H);

      if (flat && flat.width && flat.height) {
        var r = G.drawingRect(flat.width, flat.height);
        c.save();
        roundRect(c, r.x, r.y, r.w, r.h, PLATE_R);
        c.clip();
        c.drawImage(flat, r.x, r.y, r.w, r.h);   /* flat is opaque: bg baked in */
        c.restore();
        c.lineWidth = PLATE_LW;
        c.strokeStyle = 'rgba(124,92,255,0.45)';
        roundRect(c, r.x, r.y, r.w, r.h, PLATE_R);
        c.stroke();
      }

      /* THE STRIP UNDER THE DRAWING: the host's own mark where the page wears
       * one (hostMark, below), else Skribl's 6-point star and its name. */
      var host = hostMark();
      if (host) {
        drawHostMark(c, host, CARD_W, CARD_H - FOOTER / 2);
      } else {
        var cy = CARD_H - FOOTER / 2 + 6;
        var label = 'Skribl Pad';
        c.font = '700 30px system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
        c.textBaseline = 'middle';
        var tw = c.measureText(label).width;
        var starR = 13, gap = 14;
        var x = (CARD_W - (starR * 2 + gap + tw)) / 2;
        c.save();
        c.translate(x + starR, cy);
        c.beginPath();
        for (var i = 0; i < 12; i++) {
          var ang = (Math.PI / 6) * i - Math.PI / 2;
          var rr = (i % 2 === 0) ? starR : starR * 0.42;
          var px = Math.cos(ang) * rr, py = Math.sin(ang) * rr;
          if (i === 0) c.moveTo(px, py); else c.lineTo(px, py);
        }
        c.closePath();
        var sg = c.createLinearGradient(-starR, -starR, starR, starR);
        sg.addColorStop(0, '#7c5cff');
        sg.addColorStop(1, '#5b8cff');
        c.fillStyle = sg;
        c.fill();
        c.restore();
        c.fillStyle = 'rgba(246,247,249,0.94)';
        c.textAlign = 'left';
        c.fillText(label, x + starR * 2 + gap, cy);
      }

      /* ENCODE BOTH AND KEEP THE SMALLER, rather than deciding by content.
       *
       * This used to branch on whether the drawing had a photo: JPEG q0.92 for
       * photo cards, PNG for line art, on the stated grounds that "PNG is both
       * SMALLER and crisp" for lines. MEASURED ON THIS CARD, that is wrong by a
       * factor of sixteen — a plain spiral encodes to 451,824 B as PNG and
       * 28,062 B as JPEG q0.92.
       *
       * The reason is the accent wash above. Chromium DITHERS a canvas gradient,
       * which puts per-pixel noise across all 1,200x630 that PNG cannot
       * compress; the rule was presumably measured before the wash existed and
       * was never re-checked. It went unnoticed because a 450 KB card is not
       * wrong, only expensive — until the in-post player made this image the
       * IDLE COST OF EVERY POST IN A FEED, at which point a screenful was
       * several megabytes to show twelve thumbnails.
       *
       * So: no rule. Encode both, return the smaller, and the question cannot
       * be got wrong again by anyone reasoning about it. q0.92 rather than
       * lower because the strokes are sharp light-on-dark edges and that is
       * where JPEG rings; the /s/<id>/card.png route serves either format, and
       * has since the photo cards. Costs one extra encode at post time.
       */
      var full = smaller(card);
      if (!pair) return full;

      /* THE CARD AND ITS SMALL ONE (the speed check, Nov 29). A face, a
       * drawn comment's still and an Activity row show the card at a few
       * dozen pixels, and every one of them downloaded all 1200x630 of it.
       * The small one is the same card at half its size, 600x315, drawn down
       * from the card itself (so the two cannot disagree) and encoded the
       * same way; the server serves it at /s/<id>/poster?w=s, and the card
       * where a drawing has none. Only it failing leaves `small` null: the
       * card still posts. */
      var small = null;
      try {
        var s = document.createElement('canvas');
        s.width = SMALL_W; s.height = SMALL_H;
        var sc = s.getContext('2d');
        sc.imageSmoothingEnabled = true;
        sc.imageSmoothingQuality = 'high';
        sc.drawImage(card, 0, 0, SMALL_W, SMALL_H);
        small = smaller(s);
      } catch (e2) {
        small = null;
      }
      return { full: full, small: small };
    } catch (e) {
      return null;
    }
  }

  var SMALL_W = 600, SMALL_H = 315;

  /* Both encodings, the smaller kept: the rule above, for the card and for
   * its small one. */
  function smaller(canvas) {
    var png = canvas.toDataURL('image/png');
    var jpeg = canvas.toDataURL('image/jpeg', 0.92);
    return (jpeg && jpeg.length < png.length) ? jpeg : png;
  }

  function buildPair(flat) {
    return build(flat, true);
  }

  /* THE TILE: WHAT ONE PERSON ADDED, CUT CLOSE (Draw-backs on Home, the
   * owner's 2 and "What each person added", Nov 29). A host's card shows the
   * newest answers to a drawing as small tiles, and a whole draw-back at a
   * tile's size is the same tiny drawing every time (the cat, three times);
   * what each person drew is what tells them apart. `flat` is their own lines
   * alone on the drawing's paper (the Pad's buildPreviewCanvas(true), Flip's
   * dbFlat(true)). THE INK IS EVERY PIXEL UNLIKE THE PAPER, the paper being
   * the colour at the corners (the commonest of the four), read every few
   * pixels; its box, with a sixth of its longer side of room round it, made
   * 4:3 and kept inside the drawing, is drawn at TILE_W x TILE_H: a 40x30
   * tile on a 3x screen with room to spare, at a few KB where the card is
   * twenty. The box is the whole drawing where the ink is everywhere (a
   * drawing on a photo, whose photo is under the lines). Null when nothing
   * is drawn or anything throws: the host shows the whole draw-back then,
   * and a post never fails over one. */
  var TILE_W = 160, TILE_H = 120;

  function tile(flat) {
    try {
      if (typeof document === 'undefined' || !flat || !flat.width || !flat.height) return null;
      var w = flat.width, h = flat.height;
      var px = flat.getContext('2d').getImageData(0, 0, w, h).data;
      /* THE PAPER IS THE COMMONEST COLOUR, read on a coarse grid across the
       * whole drawing (each colour to 5 bits a channel), its own value the
       * mean of what fell in it: one person's lines cover little of it. The
       * corners alone lie where a stroke or a rounded edge reaches them. */
      var grid = Math.max(1, Math.round(Math.min(w, h) / 60)), counts = {}, best = null, most = 0;
      for (var gy = 0; gy < h; gy += grid) {
        for (var gx = 0; gx < w; gx += grid) {
          var gi = (gy * w + gx) * 4;
          var key = (px[gi] >> 3) + ',' + (px[gi + 1] >> 3) + ',' + (px[gi + 2] >> 3);
          var e = counts[key] || (counts[key] = [0, 0, 0, 0]);
          e[0]++; e[1] += px[gi]; e[2] += px[gi + 1]; e[3] += px[gi + 2];
          if (e[0] > most) { most = e[0]; best = e; }
        }
      }
      var pr = Math.round(best[1] / best[0]), pg = Math.round(best[2] / best[0]), pb = Math.round(best[3] / best[0]);
      var step = Math.max(1, Math.round(Math.min(w, h) / 400));
      var x0 = w, y0 = h, x1 = -1, y1 = -1;
      for (var y = 0; y < h; y += step) {
        for (var x = 0; x < w; x += step) {
          var i = (y * w + x) * 4;
          if (Math.abs(px[i] - pr) + Math.abs(px[i + 1] - pg) + Math.abs(px[i + 2] - pb) > 36) {
            if (x < x0) x0 = x;
            if (x > x1) x1 = x;
            if (y < y0) y0 = y;
            if (y > y1) y1 = y;
          }
        }
      }
      if (x1 < 0) return null;
      var bw = x1 - x0 + step, bh = y1 - y0 + step;
      var room = Math.max(bw, bh) / 6;
      x0 -= room; y0 -= room; bw += 2 * room; bh += 2 * room;
      if (bw / bh > TILE_W / TILE_H) { var nh = bw * TILE_H / TILE_W; y0 -= (nh - bh) / 2; bh = nh; }
      else { var nw = bh * TILE_W / TILE_H; x0 -= (nw - bw) / 2; bw = nw; }
      var k = Math.min(1, w / bw, h / bh);
      if (k < 1) { x0 += bw * (1 - k) / 2; y0 += bh * (1 - k) / 2; bw *= k; bh *= k; }
      x0 = Math.min(Math.max(0, x0), w - bw);
      y0 = Math.min(Math.max(0, y0), h - bh);
      var t = document.createElement('canvas');
      t.width = TILE_W; t.height = TILE_H;
      var c = t.getContext('2d');
      c.imageSmoothingEnabled = true;
      c.imageSmoothingQuality = 'high';
      c.fillStyle = 'rgb(' + pr + ',' + pg + ',' + pb + ')';
      c.fillRect(0, 0, TILE_W, TILE_H);
      c.drawImage(flat, x0, y0, bw, bh, 0, 0, TILE_W, TILE_H);
      return smaller(t);
    } catch (e) {
      return null;
    }
  }


  /* THE SHARP ONE (the owner, Dec 13, of a drawing at rest in the feed: "The
   * resolution on the feed images is poor compared to what they actually
   * look like. Can that be fixed?"). At rest the feed showed the card, which
   * gives a square drawing 492 pixels where a phone shows it about 940: drawn
   * up twice its size. This is the drawing alone, from the same flat the card
   * is made from (so the two cannot disagree), at up to SHARP_MAX pixels on
   * its long side and never drawn up. The server keeps it beside the post,
   * never in the drawing (creation.py _take_sharp), and the player rests on
   * it whole (/s/<id>/poster?w=l). WebP where the browser writes it, else
   * JPEG (a browser that cannot write WebP answers a PNG, which would be
   * megabytes): lines keep their edges and a photo its grain in tens of
   * kilobytes. One over SHARP_BYTES is made again at three quarters the
   * size; one still over, or anything that throws, is null, and the post
   * rests on its card as every post did. */
  var SHARP_MAX = 1600, SHARP_BYTES = 900000, SHARP_Q = 0.86;

  function sharp(flat) {
    try {
      if (typeof document === 'undefined' || !flat || !flat.width || !flat.height) return null;
      var long = Math.max(flat.width, flat.height), side = Math.min(SHARP_MAX, long);
      for (var tries = 0; tries < 2; tries++, side = Math.round(side * 0.75)) {
        var k = side / long, c = flat;
        if (k < 1) {
          c = document.createElement('canvas');
          c.width = Math.max(1, Math.round(flat.width * k));
          c.height = Math.max(1, Math.round(flat.height * k));
          var g = c.getContext('2d');
          g.imageSmoothingEnabled = true;
          g.imageSmoothingQuality = 'high';
          g.drawImage(flat, 0, 0, c.width, c.height);
        }
        var url = c.toDataURL('image/webp', SHARP_Q);
        if (url.indexOf('data:image/webp') !== 0) url = c.toDataURL('image/jpeg', SHARP_Q);
        if (url.indexOf('data:image/') === 0 && url.length * 0.75 <= SHARP_BYTES) return url;
      }
      return null;
    } catch (e) {
      return null;
    }
  }

  /* A POST'S OWN WORDS ON THEIR PAPER, where what writes them did not come
   * (_skribl_bloob_keep.html seen): in plain letters, as whoever reads them
   * will have them, and never a picture of nothing. */
  function plain(text, w, h, ground) {
    var c = document.createElement('canvas'), x = c.getContext('2d'), px = w / 17, y = px * 2, line = '', p;
    c.plain = true;
    c.width = w; c.height = h; x.fillStyle = ground; x.fillRect(0, 0, w, h);
    p = x.getImageData(0, 0, 1, 1).data;
    x.fillStyle = p[0] * 0.3 + p[1] * 0.59 + p[2] * 0.11 < 110 ? '#f6f2ea' : '#1f1b2e'; x.font = px + 'px system-ui, sans-serif';
    function put() { x.fillText(line, w * 0.08, y); line = ''; y += px * 1.5; }
    text.split('\n').forEach(function (l) {
      l.split(' ').forEach(function (s) { if (line && x.measureText(line + ' ' + s).width > w * 0.84) put(); line += (line ? ' ' : '') + s; });
      put();
    });
    return c;
  }

  var api = { build: build, buildPair: buildPair, tile: tile, sharp: sharp, plain: plain, SMALL_W: SMALL_W, SMALL_H: SMALL_H,
              TILE_W: TILE_W, TILE_H: TILE_H, SHARP_MAX: SHARP_MAX };
  if (typeof window !== 'undefined') window.SkriblPostedCard = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);
