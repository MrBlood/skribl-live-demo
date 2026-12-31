
(function (global) {
'use strict';
var I = global.SkriblInkLift && global.SkriblInkLift.own, W = global.SkriblBloobWatch;
if (!I || !W) return;
var mix = I.mix, part = I.part, WATER = [118, 87, 245];
function sine(x) { return 0.5 - 0.5 * Math.cos(Math.PI * x); }
function high(s) { return s < 0.5 ? sine(s * 2) : sine(2 - s * 2); }
function level(h, s) { return mix(h + 18, -34, high(s)); }
function sea(c, w, h, s, wet, dark) {
var up = high(s), y = level(h, s), t = s * 7, big = 1 + 2.6 * Math.sin(Math.PI * up), g, i, o;
if (up <= 0) return;
function edge(o, a, f) { return function (x) { return y + o + big * a * (Math.sin(x * 0.0232 * f + t * 0.9 + o * 2.2) + 0.55 * Math.sin(x * 0.0521 * f - t * 1.25 + o * 4.4)); }; }
function along(e, x0, x1) { for (var x = x0; x < x1 + 6; x += 6) c[x === x0 ? 'moveTo' : 'lineTo'](x, e(x)); }
function body(e, how) { c.fillStyle = how; c.beginPath(); along(e, -4, w + 4); c.lineTo(w + 12, h + 8); c.lineTo(-4, h + 8); c.closePath(); c.fill(); }
function line(e, x0, x1, wide, how) { c.lineWidth = wide; c.strokeStyle = how; c.beginPath(); along(e, x0, x1); c.stroke(); }
c.lineJoin = c.lineCap = 'round';
o = 42 * Math.min(1, (1 - up) * 3 + 0.2) * part(up, 0, 0.16) * wet;
if (o > 0.5) body(edge(-o, 1.8, 0.8), 'rgba(' + (dark ? '132,102,255,' : '222,211,255,') + ((dark ? 0.26 : 0.42) * wet).toFixed(3) + ')');
var far = edge(-7 * (1 + up), 1.55, 1), near = edge(0, 1.35, 1.15);
body(far, dark ? 'rgba(150,124,255,.72)' : 'rgba(190,172,255,.72)'); line(far, -4, w + 4, 1, 'rgba(255,255,255,.9)');
g = c.createLinearGradient(0, y, 0, y + h * 1.27);
g.addColorStop(0, 'rgba(150,125,255,.94)'); g.addColorStop(0.12, 'rgba(133,104,252,.96)'); g.addColorStop(0.42, 'rgba(105,73,238,.98)'); g.addColorStop(1, 'rgba(76,46,204,.99)');
body(near, g); line(near, -4, w + 4, 1.6, '#fff');
for (i = 0, o = 32; o < h; o += 44 + i * 16, i++) line(edge(o, 1.35 + (i % 5) * 0.45, 0.7 + (i % 5) * 0.2), -4 + (i % 3) * 0.11 * w, w * (0.62 + 0.13 * (i % 3)), 1, 'rgba(255,255,255,' + (0.34 * part(up, 0.05, 0.2)).toFixed(3) + ')');
}
function dress(o, stage, w, h) {
var wide = o.box ? o.box.clientWidth : 370, k = w / wide, G = o.glass || [0, 0, wide, h / k], z = w / o.size[0], V = o.top || 0;
var pic = I.canvas(w, h), said = I.canvas(w, h), out = I.canvas(w, h, stage), c = out.getContext('2d'), last = null, on = 1, wet = 0, dark = I.night(I.rgba(o.ground));
[pic, said].forEach(function (e) { var p = e.getContext('2d'); p.fillStyle = o.ground; p.fillRect(0, 0, w, h); if (e === pic) I.lay(p, o.picture, w, h); });
var i = said.getContext('2d');
i.setTransform(z, 0, 0, z, 0, -V * z);
W.paint(i, o.words, 0, o.wrote, V, V + o.size[1]);
return { all: [pic, said, out], empty: false,
put: function (s) {
var m = part(s, 0.44, 0.56), far = last === null ? 0 : s - last;
if (far) on = far > 0 ? 1 : -1;
wet = Math.max(0, Math.min(1, wet + ((on > 0) === (s > 0.5) ? 1 : -1) * Math.abs(far) * 12));
last = s;
c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1;
if (m < 1) c.drawImage(pic, 0, 0);
if (m > 0) { c.globalAlpha = m; c.drawImage(said, 0, 0); c.globalAlpha = 1; }
c.setTransform(k, 0, 0, k, k * G[0], k * G[1]);
sea(c, G[2], G[3], s, wet, dark);
if (o.beyond) beyond(o.beyond, o.ground, s, wet);
},
rest: function () { return null; } };
}
function beyond(host, ground, s, wet) {
var e = host._sky, a, d, c;
if (!(s > 0 && s < 1)) { if (e) { e.remove(); e.width = e.height = 0; host._sky = null; } return; }
a = host.getBoundingClientRect(); d = Math.min(2, global.devicePixelRatio || 1);
if (!e) { e = host._sky = I.canvas(1, 1); e.setAttribute('aria-hidden', 'true'); e.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none'; host.insertBefore(e, host.firstChild); }
if (e.width !== Math.round(a.width * d) || e.height !== Math.round(a.height * d)) { e.width = Math.round(a.width * d); e.height = Math.round(a.height * d); }
c = e.getContext('2d'); c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, e.width, e.height); c.setTransform(e.width / a.width, 0, 0, e.height / a.height, 0, 0);
sea(c, a.width, a.height, s, wet || 0, I.night(I.rgba(ground)));
}
global.SkriblWays = global.SkriblWays || {};
global.SkriblWays.tide = { ms: 2700, back: 1, stir: 0.115, turns: 90, ease: function (x) { return x; }, dress: dress, over: function (s, y, h) { return s > 0 && s < 1 && level(h, s) < y ? WATER : null; }, at: 0.3, beyond: beyond };
})(window);
