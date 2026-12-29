
(function () {
'use strict';
const ROOM = 64e6;
window.SkriblFlipVideo = function (X) {
const V = window.SkriblVideo;
async function film(cv, W, H, look) {
const r = exRange(), units = frames.length > 1 ? exportUnits(r.from - 1, r.to - 1) : [];
if (!units.length) return null;
const credit = await X.credit(), slot = 1000 / fps, end = units.length * exTurns() * slot, pages = frames.slice(), stays = _validUnder(), w = CW, h = CH;
const under = (i) => (stays && i >= stays.from && i <= stays.to ? pages[stays.page] : null), draws = units.some((u) => frameDraw(pages[u.i]));
let first = 0;
const began = units.map((u, j) => { if (j && (u.i !== units[j - 1].i || u.prog <= units[j - 1].prog)) first = j; return first; });
const next = began.findIndex((b) => b > 0);
function at(ms) {
const beat = Math.max(0, Math.min(Math.round(end / slot) - 1, Math.floor(ms / slot + 1e-6))), j = beat % units.length, f = pages[units[j].i];
if (!frameDraw(f)) return [units[j].i, null];
const gone = Math.round((ms - (beat - j + began[j]) * slot + 1000 / 30) * 1000) / 1000;
return [units[j].i, Math.min(1, gone / window.SkriblHold.pageMs(f, fps))];
}
let k = 0, kept = new Map(), one = null, layers = null;
const sheet = () => { const c = document.createElement('canvas'); c.width = Math.max(1, Math.round(w * k)); c.height = Math.max(1, Math.round(h * k)); const x = c.getContext('2d'); x.setTransform(c.width / w, 0, 0, c.height / h, 0, 0); return x; };
const bin = (x) => { if (x) x.canvas.width = x.canvas.height = 0; };
function empty() { kept.forEach(bin); kept.clear(); bin(one); if (layers) layers.forEach(bin); one = layers = null; }
function page(i, prog) {
if (prog == null && kept.has(i)) return kept.get(i);
layers = layers || [sheet(), sheet()];
let x = null;
if (prog == null && (kept.size + 3) * w * h * k * k * 4 < ROOM) kept.set(i, x = sheet());
else x = one = one || sheet();
paintFilmPage(x, pages[i], under(i), prog, k, layers);
return x;
}
return V.film(cv, W, H, look, {
w: w, h: h, paper: bgColor, grain: bgGrain, end: end, held: credit ? X.hold : 0, credit: credit,
done: (next > 0 ? next * slot : end) - 1,
fps: draws || credit || look.name ? 0 : fps,
dots: (n) => { k = n; empty(); },
photo: drawPhoto,
paint: (x, a, ms) => { const p = at(ms); x.drawImage(page(p[0], p[1]).canvas, a.x, a.y, w * a.k, h * a.k); },
key: (ms) => at(ms).join(),
drop: empty
});
}
return V.page(Object.assign({}, X, { drawing: () => ({ width: CW, height: CH }), film: film, none: 'Add a page or two first' }));
};
})();
