
(function () {
'use strict';
function stage(cfg) {
var cv = cfg.canvas, w = cfg.w, h = cfg.h, dpr = cfg.dpr || 1;
if (cv.width !== Math.round(w * dpr) || cv.height !== Math.round(h * dpr)) {
cv.width = Math.round(w * dpr);
cv.height = Math.round(h * dpr);
}
var c = cv.getContext('2d');
c.setTransform(dpr, 0, 0, dpr, 0, 0);
if (!cfg.keep) {
c.clearRect(0, 0, w, h);
if (cfg.bg) { c.fillStyle = cfg.bg; c.fillRect(0, 0, w, h); }
}
var ph = cfg.photo;
if (ph && ph.img && ph.img.complete && ph.img.naturalWidth && window.SkriblPhotoFit) {
var r = window.SkriblPhotoFit.rect(ph.img.naturalWidth, ph.img.naturalHeight, w, h,
{ fit: ph.fit, offX: ph.offX, offY: ph.offY, zoom: ph.zoom });
c.save();
if (ph.opacity != null) c.globalAlpha = ph.opacity;
var PB = window.SkriblPhotoBlur;
try { if (PB) PB.paint(c, ph.img, r, ph.blur, 1, w, h); else c.drawImage(ph.img, r.x, r.y, r.w, r.h); } catch (e) {}
c.restore();
}
if (cfg.under) { c.save(); try { cfg.under(c); } catch (e) {} c.restore(); }
if (cfg.strokes) c.drawImage(cfg.strokes, 0, 0, w, h);
return cv;
}
window.SkriblArtwork = { stage: stage };
})();
