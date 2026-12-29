
(function () {
'use strict';
var MAX_TOTAL_POINTS = 200000;
var MAX_FRAMES = 200;
var MAX_PAD_POINTS = MAX_TOTAL_POINTS;
var MAX_PAD_STROKES = 50000;
function totalPoints(frames) {
if (!frames || !frames.length) return 0;
var n = 0;
for (var i = 0; i < frames.length; i++) {
var f = frames[i];
if (f && f.strokes && typeof f.strokes.length === 'number') n += f.strokes.length;
}
return n;
}
function remaining(frames) {
return Math.max(0, MAX_TOTAL_POINTS - totalPoints(frames));
}
function wouldFit(frames, extra) {
return totalPoints(frames) + Math.max(0, extra || 0) <= MAX_TOTAL_POINTS;
}
function overBudget(frames) {
return totalPoints(frames) > MAX_TOTAL_POINTS;
}
function describe(frames, isGenerated) {
var total = totalPoints(frames), gen = 0, genPages = 0;
if (typeof isGenerated === 'function') {
for (var i = 0; i < (frames || []).length; i++) {
var f = frames[i];
if (f && f.strokes && isGenerated(f, i)) { gen += f.strokes.length; genPages++; }
}
}
var pages = (frames || []).length;
return { total: total, limit: MAX_TOTAL_POINTS,
pct: Math.round(total / MAX_TOTAL_POINTS * 100),
generated: gen, generatedPages: genPages,
over: total > MAX_TOTAL_POINTS,
pages: pages, pageLimit: MAX_FRAMES,
pagePct: Math.round(pages / MAX_FRAMES * 100),
overPages: pages > MAX_FRAMES };
}
function pagesLeft(frames) {
return Math.max(0, MAX_FRAMES - ((frames && frames.length) || 0));
}
function pagesWouldFit(frames, extra) {
return ((frames && frames.length) || 0) + Math.max(0, extra || 0) <= MAX_FRAMES;
}
function overPages(frames) {
return ((frames && frames.length) || 0) > MAX_FRAMES;
}
function padFits(points, strokes) {
return (points || 0) <= MAX_PAD_POINTS && (strokes || 0) <= MAX_PAD_STROKES;
}
function padShare(points, strokes) {
return Math.max((points || 0) / MAX_PAD_POINTS, (strokes || 0) / MAX_PAD_STROKES);
}
function docShare(frames) {
return Math.max(totalPoints(frames) / MAX_TOTAL_POINTS,
((frames && frames.length) || 0) / MAX_FRAMES);
}
function note() {
var said = 0;
function level(share) { return share >= 1 ? 100 : share >= 0.9 ? 90 : 0; }
return {
tell: function (share) { var lv = level(share), up = lv > said; said = lv; return up ? lv : null; },
prime: function (share) { said = level(share); }
};
}
function noteWords(lv, share, spent, unit, saved) {
if (lv === 100) return 'That\u2019s as long as a post can hold.'
+ (saved ? ' It\u2019s all still saved here.' : '');
if (!(spent > 0) || !(share > 0)) return 'It\u2019s nearly as long as a post can hold.';
var n = Math.round(Math.max(0, 1 - share) / share * spent);
if (unit === 'page') return n >= 2 ? 'About ' + n + ' more pages will fit in a post.'
: n === 1 ? 'About one more page will fit in a post.' : 'Less than a page more will fit in a post.';
return n >= 2 ? 'About ' + n + ' more minutes will fit in a post.'
: n === 1 ? 'About a minute more will fit in a post.' : 'Less than a minute more will fit in a post.';
}
var api = {
MAX_TOTAL_POINTS: MAX_TOTAL_POINTS,
MAX_FRAMES: MAX_FRAMES,
MAX_PAD_POINTS: MAX_PAD_POINTS,
MAX_PAD_STROKES: MAX_PAD_STROKES,
padFits: padFits,
padShare: padShare,
docShare: docShare,
note: note,
noteWords: noteWords,
pagesLeft: pagesLeft,
pagesWouldFit: pagesWouldFit,
overPages: overPages,
totalPoints: totalPoints,
remaining: remaining,
wouldFit: wouldFit,
overBudget: overBudget,
describe: describe
};
if (typeof window !== 'undefined') window.SkriblPointBudget = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
