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

      /* Brand mark: 6-point star + wordmark, centred in the footer strip. */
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


  var api = { build: build, buildPair: buildPair, SMALL_W: SMALL_W, SMALL_H: SMALL_H };
  if (typeof window !== 'undefined') window.SkriblPostedCard = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})(typeof window !== 'undefined' ? window : this);
