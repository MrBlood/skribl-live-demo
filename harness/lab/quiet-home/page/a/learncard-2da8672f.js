
(function () {
'use strict';
var HOLD = 500, MOVE = 10, REST = 2000, GRACE = 250;
var NOTE_KEY = 'skribl.learncard.note.v1';
var OFF_KEY = 'skribl.learncard.off.v1';
function cardsOn() { try { return localStorage.getItem(OFF_KEY) !== '1'; } catch (e) { return true; } }
var force = window.__skriblLearnForce === true;
var live = force || !navigator.webdriver;
var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
var touchFirst = window.matchMedia && window.matchMedia('(hover: none)').matches;
var FLIP = !!document.getElementById('strip');
function posting() {
var b = document.getElementById('postBtn'), l = b && b.querySelector('.btn-label'), site = (window.SKRIBL_WORDS || {}).site, it = FLIP ? 'plays' : 'draws itself';
var word = window.SKRIBL_COMPOSE && l ? (l.innerText || l.textContent).replace(/[<>&]/g, '').trim() : 'Post';
return !window.SKRIBL_COMPOSE ? (site ? { word: word, title: 'Post it on ' + site, line: 'Put it on ' + site + ', where it ' + it + ' for everybody.', act: 'Say where it goes, then post',
then: ['<b>Post as art</b> is your ' + (FLIP ? 'flip' : 'drawing') + ' by itself. <b>Add to a post</b> is for writing something with it.', 'Tap the big button. Its page opens, and it ' + it + ' there.'] } : { word: word })
: b && b.hasAttribute('data-waiting-words') ? { word: word, title: b.title, line: b.title + '.', act: 'Keeps it', then: [] }
: { word: word, title: 'Put it in what you\u2019re writing', line: 'Put it in what you\u2019re writing, where it ' + it + '.', act: 'See what goes with it, then add it',
then: ['Tap the big button. It goes into what you\u2019re writing, and ' + it + ' there.'] };
}
var GOES = [['Tap', 'One line'], ['Hold', 'It keeps going']];
var CARDS = [
{ sel: '#penToolBtn, .tool-tray-btn[data-tool="pen"]', name: 'Pen', tag: 'Pen', demo: 'pen',
line: 'Press harder for a thicker line.',
do: [['Tap again', 'Colour, brush and size'], ['Drag sideways', 'Size, without opening anything']], trayDo: [] },
{ sel: '#eraserToolBtn, .tool-tray-btn[data-tool="eraser"]', name: 'Eraser', tag: 'Eraser', demo: 'eraser',
line: 'Rubs out what you drew, and the replay shows it rubbing out.',
do: [['Tap again', 'Eraser size']], trayDo: [] },
{ sel: '#shapeToolBtn, .tool-tray-btn[data-tool="shape"]', name: 'Shape', tag: 'Shape', demo: 'shape', more: 'Shape',
line: 'Straight lines, rectangles, ovals, polygons, and words that write themselves.',
do: [['Tap', 'Pick line, box, oval, polygon or text']] },
{ sel: '#revealToolBtn, .tool-tray-btn[data-tool="reveal"]', name: 'Reveal', tag: 'Reveal', clip: 'reveal',
line: 'Rub the page before back onto this one, just where you rub.',
do: [['Rub', 'Its lines come back as yours'], ['Size', 'The eraser’s, in the Draw menu']] },
{ sel: '#selectToolBtn, .tool-tray-btn[data-tool="select"]', name: 'Select', tag: 'Select', clip: 'select',
line: 'Pick up part of a page to move it, flip it, copy it, or keep it as a stamp.',
do: [['Drag', 'A box round what you want'], ['Drag inside', 'Move it']] },
{ sel: '#liquifyToolBtn, .tool-tray-btn[data-tool="liquify"]', name: 'Liquify', tag: 'Liquify', clip: 'liquify',
line: 'Bend the lines you’ve drawn, like pushing wet ink.',
do: [['Hold and pull', 'The lines in the ring follow your finger']] },
{ sel: '#smudgeToolBtn, .tool-tray-btn[data-tool="smudge"]', name: 'Smudge', tag: 'Smudge', clip: 'smudge',
line: 'Smear your colours together where you drag, like a finger in wet paint.',
do: [['Drag', 'Soften an edge or blend two colours']] },
{ sel: '#blurToolBtn, .tool-tray-btn[data-tool="blur"]', name: 'Blur', tag: 'Blur', clip: 'blur',
line: 'Soften your lines without moving them.',
do: [['Brush over', 'Softer each time, up to a point']] },
{ sel: '#fillToolBtn, .tool-tray-btn[data-tool="fill"]', name: 'Fill', tag: 'Fill', clip: 'fill',
line: 'Fill a closed shape with your colour.',
do: [['Tap inside', 'Fills out to the lines'], ['Spilled?', 'Undo puts it back']] },
{ sel: '#stampToolBtn, .tool-tray-btn[data-tool="stamp"]', name: 'Stamps', tag: 'Stamps', clip: 'stamp',
line: 'Your saved bits of drawing, to place again anywhere.',
do: [['Tap', 'Opens your stamps'], ['To save one', 'Select it, then press the stamp button']] },
{ sel: '#artmoveToolBtn, .tool-tray-btn[data-tool="artmove"]', name: 'Artwork', tag: 'Artwork', clip: 'artmove',
line: 'Move this page’s whole drawing without redrawing it.',
do: [['Tap', 'This page, or it and every page after'], ['Drag', 'Slide the drawing to a new spot'],
['Tip', 'Onion skin shows the page before']] },
{ sel: '#toolMoreBtn', name: 'More tools', tag: 'More tools', more: 'Fill',
line: 'Fill, blur, smudge, select, stamp and more, for this page.',
do: [['Tap', 'Every tool, in a tray']] },
{ sel: '#paperBtn', name: 'Paper', tag: 'Paper', more: 'Background',
line: 'The paper you draw on. It stays with your ' + (FLIP ? 'flip' : 'drawing') + '.',
do: [['Tap', 'Dark, Paper, White, or any colour'], ['Then', 'Draw, and Undo is here']] },
{ sel: '#undoBtn, #undo', name: 'Undo', tag: 'Undo', goes: 1, line: 'Takes back your last stroke. Redo puts it back.', do: GOES },
{ sel: '#redoBtn, #redo', name: 'Redo', tag: 'Redo', goes: 1, more: 'Undo', line: 'Puts back what Undo took away.', do: GOES },
{ sel: '#mediaOpenBtn', name: 'Photo and music', tag: 'Photo and music', clip: 'photo', more: 'Music',
line: 'A photo under your drawing, or a song that loops while it plays.',
do: [['Tap', 'Opens Photo and Music']] },
{ sel: '#sideTabs [data-drawer="draw"]', name: 'Pen', tag: 'Pen', demo: 'pen', more: 'Pen',
line: 'Everything about your line, beside your drawing.',
do: [['Click', 'Colour, brush and size'], ['Again', 'Puts them away']] },
{ sel: '#sideTabs [data-drawer="text"]', name: 'Text', tag: 'Text', more: 'Text',
line: 'Words that write themselves in your drawing.',
do: [['Click', 'Type them, then place them'], ['Again', 'Puts it away']] },
{ sel: '#sideTabs [data-drawer="photo"]', name: 'Photo', tag: 'Photo', clip: FLIP ? 'photo-flip' : 'photo', more: 'photo',
line: 'A picture behind ' + (FLIP ? 'every page' : 'your drawing') + ', to trace or to draw over.',
do: [['Click', 'Choose one, fit it, fade it'], ['Again', 'Puts it away']] },
{ sel: '#sideTabs [data-drawer="music"]', name: 'Music', tag: 'Music', clip: 'music', more: 'Music',
line: 'A song that loops while your ' + (FLIP ? 'flip' : 'drawing') + ' plays.',
do: [['Click', 'Choose one, pick its loop'], ['Again', 'Puts it away']] },
{ sel: '#postBtn', get name() { return posting().word; }, get tag() { return posting().word; }, more: 'Post', clip: 'post',
line: posting().line || (FLIP ? 'Get a link anyone can open to watch it play.' : 'Get a link anyone can open to watch your drawing draw itself.'),
do: [['Tap', posting().act || 'A title and caption, then post']] },
{ sel: '#menuBtn, #moreBtn', name: 'Menu', tag: 'Menu', more: 'Export',
line: 'New, Save, Export, Tune, your drafts, and help.',
do: [['Tap', 'Opens the menu']] },
{ sel: '#addcopy', name: 'Duplicate', tag: 'Duplicate', demo: 'flip-wave',
line: 'A new page that starts as a copy of this one. Nudge it and redraw: that’s animation.' },
{ sel: '#addblank', name: 'Blank', tag: 'Blank', more: 'Duplicate', line: 'A new empty page after this one.' },
{ sel: '#addinbetween', name: 'Tween', tag: 'Tween', line: 'Draws one page halfway between this page and the next.' },
{ sel: '#addtween', name: 'Smear', tag: 'Smear', line: 'Shows the movement between two drawings, like a long exposure.' },
{ sel: '#strip .pageops', name: 'Page actions', tag: 'Page actions', more: 'Add pages',
line: 'Everything you can do to this page, in one list.',
do: [['Tap', 'Move, Copy, Draw on, Loop, Keep under or Delete']] },
{ sel: '#pbLeft, #pbRight', name: 'Move page', tag: 'Move', more: 'Add pages',
line: 'Moves this page one place earlier or later in your flip.',
do: [['Left', 'One place earlier'], ['Right', 'One place later']] },
{ sel: '#pbCopy', name: 'Copy page', tag: 'Copy', more: 'Add pages',
line: 'Copies this page. A dashed + then waits in the strip, after the page you’re on.',
do: [['Tap', 'Copy it'], ['Then', 'Tap the dashed + to paste']] },
{ sel: '#pbDraw', name: 'Draw on', tag: 'Draw', more: 'Draw-on',
line: 'This page draws itself, stroke by stroke, the way you drew it.',
do: [['On', 'It draws itself in, with a pencil mark in the strip'], ['Off', 'It shows all at once']] },
{ sel: '#pbLoop', name: 'Loop this page', tag: 'Loop', more: 'Loop this page',
line: 'Plays this page more than once before your flip moves on.',
do: [['Tap', '×2, ×3, ×4, then 2 s, 4 s, 6 s, Forever'], ['Again', 'Off after Forever']] },
{ sel: '#pbUnder', name: 'Keep under', tag: 'Under', more: 'Keep under',
line: 'This page stays under the pages after it, like a background you draw once.',
do: [['On', 'It shows under the pages that follow'], ['Off', 'Just its own page']] },
{ sel: '#pbDel', name: 'Delete page', tag: 'Delete', more: 'delete a page',
line: 'Takes this page out of your flip. Undo brings it back.',
do: [['Tap', 'Delete it']] },
{ sel: '#mbOffset', name: 'Where it sits', tag: 'Position', more: 'Move artwork',
line: 'How far the drawing has moved: across, then down.',
do: [['Tap', 'Type an exact spot, like 40, -12']] },
{ sel: '#mbScope', name: 'Which pages move', tag: 'Which pages', more: 'And following',
line: 'Just this page, or this page and every page after it, together.',
do: [['This page', 'Only the one you’re on'], ['And following', 'This one and all after it']] },
{ sel: '#mbReset', name: 'Reset', tag: 'Reset', more: 'Move artwork',
line: 'Puts the drawing back where it was before you moved it.',
do: [['Tap', 'Back to 0, 0']] },
{ sel: '#mbDone', name: 'Done', tag: 'Done', more: 'Move artwork',
line: 'Keeps the move. Undo can still take it back.',
do: [['Tap', 'Keep it, and the bar goes']],
deskDo: [['Click', 'Keep it, and the bar goes'], ['Esc', 'Put it back, and the bar goes']] },
{ sel: '#stampSizeRow label, #stampScaleOut', name: 'Stamp size', tag: 'Size', more: 'Stamps',
line: 'How big the next stamp lands. Its lines scale too, so a small stamp still looks drawn.',
do: [['Slide', 'From a quarter size to double'], ['Then', 'Tap the page to place it']] },
{ sel: '#strip .frame', name: 'Pages', tag: 'Pages', tagOnly: true, more: 'Add pages',
line: 'Every page of your Flip, in order.',
do: [['Tap', 'Open that page'], ['Hold, then drag', 'Move it']] },
{ sel: '.holdbadge', name: 'How long a page stays', tag: 'Page time', tagOnly: true, more: 'Hold',
line: 'How long this page stays on screen.',
do: [['Tap', '×2, ×3, ×4 as long']] },
{ sel: '.slider-nudge-btn', name: 'Slider steps', tag: 'Steps', tagOnly: true, more: 'Size',
line: 'Fine steps for the slider beside them.',
do: [['Tap', 'One step'], ['Hold', 'Keep going']] },
{ sel: '#eyedropperBtn', name: 'Eyedropper', tag: 'Eyedropper', clip: 'eyedropper',
line: 'Take a colour from your drawing to draw with.',
do: [['Tap', 'A lens lands on your drawing'], ['Drag', 'Move the lens onto a colour'], ['Let go', 'Your pen takes that colour']] },
{ sel: '#recolorBtn', name: 'Recolor', tag: 'Recolor', demo: 'recolor',
line: FLIP ? 'Give lines you’ve drawn your pen’s colour.' : 'Give lines you’ve drawn your pen’s colour. The replay shows them change.',
do: [['Tap a line', 'It takes your pen’s colour'], ['Hold', 'A lens, to aim at a thin line'], ['Drag across', 'Every line you cross'], ['Done', 'Back to the pen']],
deskDo: [['Point', 'The line under it lights up'], ['Click', 'That line takes your pen’s colour'], ['Drag across', 'Every line you cross'], ['Done', 'Back to the pen']] },
{ sel: '#drawTiles .dp-tile[data-dp="brush"]', name: 'Brush', tag: 'Brush', demo: 'brushes', more: 'Brush style',
line: 'The kind of line you draw, from a clean pen to soft air.',
do: [['Tap', 'Pen, Marker, Pencil, Air, Ink or Watercolor']] },
{ sel: '#drawTiles .dp-tile[data-dp="size"]', name: 'Size', tag: 'Size', clip: 'size', more: 'Brush size',
line: 'How thick your line is, and how strong its colour.',
do: [['Tap', 'Size and opacity'], ['Quicker', 'Drag sideways on Pen']] },
{ sel: '#drawTiles .dp-tile[data-dp="feel"]', name: 'Feel', tag: 'Feel', clip: 'feel',
line: 'Steadier lines, and lines that widen as you press with a stylus.',
do: [['Tap', FLIP ? 'Smoothing, pressure, Draw-on' : 'Smoothing and pressure']] },
{ sel: '#drawTiles .dp-tile[data-dp="eraser"]', name: 'Eraser size', tag: 'Eraser size', demo: 'eraser', more: 'Eraser',
line: 'How wide the eraser rubs. It grows and shrinks with your pen.',
do: [['Tap', '2×, 3× or 5× the pen']] },
{ sel: '#previewLoopBtn', name: 'Hear the loop', tag: 'Hear the loop', clip: 'hear', more: 'Hear the loop',
line: 'Just the music, round and round, the way it loops under your ' + (FLIP ? 'flip.' : 'drawing.'),
do: [['Tap', 'Play it, or stop'], ['Move an end', 'Heard next time round']] },
{ sel: '#musicClickBtn', name: 'Beat click', tag: 'Beat click', clip: 'click', more: 'click',
line: 'A soft tick on each beat while Hear the loop plays. It’s never in your post.',
do: [['Tap', 'On or off'], ['Grey', 'Waiting for a beat']] },
{ sel: '#musicSnap', name: 'Snap to the beat', tag: 'Snap', clip: 'snap', more: 'Snap to the beat',
line: 'Lines the loop’s ends up with the beat, so it comes round in time.',
do: [['On', 'A dragged end lands on a beat'], ['Off', 'Ends stay where you let go']] },
{ sel: '#musicDoors .dp-tile[data-dp="length"]', name: 'Length', tag: 'Length', clip: 'length', more: 'loop length',
line: 'How long the loop is. ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' starts with a part that loops well.',
do: [['Tap', ((window.SKRIBL_WORDS || {}).app || 'Skribl') + '’s pick, As long as my ' + (FLIP ? 'flip' : 'drawing') + ' or Whole song'], ['Beats', 'How many, like 8 or 16'],
['Lock', 'One end moves the other']] },
{ sel: '#musicDoors .dp-tile[data-dp="beat"]', name: 'Beat', tag: 'Beat', clip: 'beat', more: 'Tap the beat',
line: 'The song’s beat. ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' listens for it, or you tap along.',
do: [['Tap', 'Tap the beat, and beats in a bar'], ['Then', 'Snap and the click follow it']] },
{ sel: '#musicDoors .dp-tile[data-dp="restart"]', name: 'Restart', tag: 'Restart', clip: 'restart', more: 'restart',
line: 'How the loop’s end joins its start, so you don’t hear the seam.',
do: [['Smooth restart', 'A fade across the join'], ['Cut on silence', 'A cut where it’s quiet'], ['Hear the restart', 'Just the join']] },
{ sel: '#musicDoors .dp-tile[data-dp="exact"]', name: 'Exact times', tag: 'Exact times', clip: 'exact', more: 'exact',
line: 'The loop’s start and end in seconds, typed or stepped.',
do: [['Type', 'A time, like 2.125'], ['− and +', 'A step: 0.01s, 0.1s or a bar']] },
{ sel: '#photoAddBtn', name: 'Add a photo', tag: 'Add a photo', clip: FLIP ? 'photo-flip' : 'photo', more: 'photo',
line: 'A picture behind ' + (FLIP ? 'every page' : 'your drawing') + ', to trace or to draw over.',
do: [['Tap', 'Choose a photo'], ['Then', 'Fit it, fade it or soften it']],
deskDo: [['Click', 'Choose a photo'], ['Drop', 'Or drag one in here'], ['Then', 'Fit it, fade it or soften it']] },
{ sel: '#tuneFpsRow', name: 'Speed', tag: 'Speed', tagAt: '.tune-name', clip: 'fps', more: 'pages per second',
line: 'How many pages play each second, here and in your post.',
do: [['6', 'Slow and steady'], ['12', 'The usual'], ['24', 'Smooth, with more pages'], ['Beat', 'With a song, keeps its beat']] },
{ sel: '#tuneWatchRow', name: 'Watching speed', tag: 'Watching speed', tagAt: '.tune-name', clip: 'watch',
line: 'How fast your preview plays. It doesn’t change your post.',
do: [['Tap', '¼× to 4×'], ['1×', 'Just as your post plays']] },
{ sel: '#tuneGridRow', name: 'Grid', tag: 'Grid', tagAt: '.tune-name', clip: FLIP ? 'grid-flip' : 'grid-pad', more: 'Grid',
line: 'Lines to help you place things. They’re never part of your ' + (FLIP ? 'animation.' : 'drawing.'),
do: [['Tap', 'The grid on or off'], ['Then', 'Coarse, Medium or Fine']] },
{ sel: '#tuneLayersRow', name: 'Stroke layers', tag: 'Stroke layers', tagAt: '.tune-name', clip: FLIP ? 'layers-flip' : 'layers-pad',
more: 'Stroke layers',
line: 'See-through ink with no dark spots where a line crosses itself.',
do: [['On', 'Crossings stay even'], ['Off', 'Crossings build up darker']] },
{ sel: '#tuneMirrorRow', name: 'Mirror', tag: 'Mirror', tagAt: '.tune-name', demo: 'mirror', more: 'Mirror',
line: 'Draw on one side and its mirror image draws itself.',
do: [['Tap', 'Left-right, top-bottom or both'], ['Off', 'Back to one line']] },
{ sel: '#tunePauseRow', name: 'Pauses', tag: 'Pauses', tagAt: '.tune-name', clip: 'pauses', more: 'Pauses',
line: 'How the replay treats the moments you stopped to think.',
do: [['Keep', 'Every pause, as it was'], ['Trim', 'Long ones cut to ¼ second'], ['Tight', 'Squeezed right down']] },
{ sel: '#tuneSpeedRow', name: 'Watching speed', tag: 'Watching speed', tagAt: '.tune-name', clip: 'speed', more: 'Speed',
line: 'How fast Play shows your drawing. It doesn’t change your post.',
do: [['Tap', '¼× to 16×, or Fit'], ['Fit', 'All of it in about 30 seconds']] },
{ sel: '#tuneArcRow', name: 'Motion guides', tag: 'Motion guides', tagAt: '.tune-name', clip: 'guides',
line: 'The path your drawing travels from page to page. Closer dots mean slower.',
do: [['Tap', 'Guides on or off']] },
{ sel: '#tuneSmearRow', name: 'Smear weight', tag: 'Smear weight', tagAt: '.tune-name', clip: 'smear',
line: 'How strong your next Smear is. Smears you’ve made keep theirs.',
do: [['Light', 'Faint, behind the drawing'], ['Normal', 'The usual'], ['Strong', 'Longer and denser']] },
{ sel: '#tuneOnionRow', name: 'Onion skin', tag: 'Onion skin', tagAt: '.tune-name', clip: 'onion', more: 'Onion skin',
line: 'The pages before this one, faintly, to line up the next drawing.',
do: [['Tap', 'Onion skin on or off'], ['1, 2, 3', 'How many pages show'], ['Tint', 'Colours them by how far back']] }
];
var HOST = null;
(function () {
var el = document.getElementById('skriblLearnHost');
if (!el) return;
var got = null;
try { got = JSON.parse(el.content ? el.content.textContent : el.textContent); } catch (e) { return; }
if (!got || !Array.isArray(got.cards)) return;
var mine = got.cards.filter(function (c) {
return c && typeof c.sel === 'string' && c.sel && typeof c.name === 'string' && typeof c.line === 'string';
}).map(function (c) {
return { sel: c.sel, name: c.name, tag: c.name, line: c.line, demo: typeof c.demo === 'string' ? c.demo : null };
});
if (!mine.length) return;
HOST = { more: typeof got.more === 'string' && got.more.charAt(0) === '/' && got.more.charAt(1) !== '/' ? got.more : null };
CARDS = mine;
}());
function shown(el) {
if (!el || !el.getClientRects().length || el.closest('[hidden], [inert]') || getComputedStyle(el).visibility === 'hidden') return false;
var r = el.getBoundingClientRect();
if (r.bottom <= 0 || r.top >= innerHeight || r.right <= 0 || r.left >= innerWidth) return false;
var at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
return !!at && (at === el || el.contains(at) || at.closest('.lc-card, .lc-tag') !== null
|| (el.disabled && at.contains(el)));
}
function specFor(el) {
for (var i = 0; i < CARDS.length; i++) {
var hit = el.closest && el.closest(CARDS[i].sel);
if (hit) return { spec: CARDS[i], el: hit };
}
return null;
}
var watchEl = null, watch = null;
function askWatch() {
if (!HOST && window.skriblLoadHelp && !window.SkriblHelpReady) window.skriblLoadHelp().catch(function () {   });
}
function findWatch() {
if (!watch) {
watchEl = document.getElementById('helpWatch');
watch = watchEl && watchEl.content ? watchEl.content : watchEl;
}
return watch;
}
var ready = null, payloads = {};
function loadPlayer() {
if (ready) return ready;
ready = new Promise(function (done) {
if (window.SkriblInline || !watch) { done(); return; }
var css = document.createElement('link');
css.rel = 'stylesheet'; css.href = watchEl.getAttribute('data-player-css');
document.head.appendChild(css);
var js = document.createElement('script');
js.src = watchEl.getAttribute('data-player-js');
js.onload = js.onerror = function () { done(); };
document.head.appendChild(js);
});
return ready;
}
var h264 = (function () {
try { return !!document.createElement('video').canPlayType('video/mp4; codecs="avc1.640028"'); } catch (e) { return true; }
}());
function picture(spec, box) {
if (!findWatch()) return null;
var light = document.documentElement.getAttribute('data-theme') === 'light';
if (spec.clip) {
var src = watch.querySelector('.learn-clip[data-clip-name="' + spec.clip + '"]');
if (!src) return null;
var ratio = src.getAttribute('data-ratio') || '', wh = ratio.split('/');
var wide = wh.length === 2 && +wh[0] >= +wh[1];
var frame = document.createElement('div'); frame.className = wide ? 'lc-stage lc-clip' : 'lc-phone';
var v = document.createElement('video');
v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true');
if (ratio) v.style.aspectRatio = ratio;
v.poster = src.getAttribute(light ? 'data-poster-light' : 'data-poster-dark');
if (!reduce) { v.src = src.getAttribute('data-clip-' + (light ? 'light' : 'dark') + (h264 ? '' : '-webm')); v.autoplay = true; }
frame.appendChild(v); box.appendChild(frame);
return { stop: function () { v.pause(); v.removeAttribute('src'); } };
}
if (!spec.demo) return null;
var card = watch.querySelector('.learn-card[data-demo-name="' + spec.demo + '"]');
if (!card) return null;
var stage = document.createElement('div'); stage.className = 'lc-stage';
stage.innerHTML = card._learnPristine || card.querySelector('.learn-stage').innerHTML;
box.appendChild(stage);
var state = { p: null, gone: false };
var url = card.getAttribute('data-demo');
loadPlayer().then(function () {
if (payloads[url]) return payloads[url];
payloads[url] = fetch(url).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
return payloads[url];
}).then(function (payload) {
if (state.gone || !payload || !window.SkriblInline) return;
var p = window.SkriblInline.attach(stage.querySelector('.skribl-inline'), payload, { ambient: true });
if (!p) return;
var g = p.ground && p.ground();
if (g) box.style.setProperty('--pic-ground', g);
p.setLoop(true); state.p = p;
if (!reduce) p.play();
});
return { stop: function () { state.gone = true; if (state.p) state.p.pause(); } };
}
var cardEl = null, current = null, leaveTimer = null;
function more(spec) {
close(false);
if (HOST) { if (HOST.more) window.location.assign(HOST.more); return; }
if (typeof window.openHelpDrawer !== 'function') return;
function ask() {
window.openHelpDrawer();
var q = document.getElementById('helpSearch');
setTimeout(function () {
if (q) { q.value = spec.more || spec.name; q.dispatchEvent(new Event('input', { bubbles: true })); }
}, 60);
}
if (window.skriblLoadHelp && !window.SkriblHelpReady) window.skriblLoadHelp().then(ask, ask);
else ask();
}
function keep(card) {
['pointerdown', 'click'].forEach(function (t) { card.addEventListener(t, function (e) { e.stopPropagation(); }); });
}
var PIC_MIN = 120;
function shrinkPic(pic, need) {
var box = pic.firstChild, tall = box.offsetHeight, want = Math.floor(tall - need);
if (box.classList.contains('lc-phone')) {
var v = box.querySelector('video'), vh = v ? v.offsetHeight : 182;
if (want >= vh + 16 || (v && want >= PIC_MIN)) {
box.style.height = want + 'px';
if (want < vh + 16) v.style.width = Math.floor((want - 18) * v.clientWidth / v.clientHeight) + 'px';
return cardEl.offsetHeight;
}
} else if (want >= PIC_MIN) {
box.style.width = Math.floor(want * box.offsetWidth / tall) + 'px';
box.style.margin = '0 auto';
return cardEl.offsetHeight;
}
if (current && current.ex) current.ex.stop();
pic.remove();
return cardEl.offsetHeight;
}
function at(box, left, top) {
box.style.left = left + 'px'; box.style.top = top + 'px';
var off = Math.round(box.getBoundingClientRect().left - left);
if (off) box.style.left = (left - off) + 'px';
}
function place(el) {
var b = el.getBoundingClientRect();
var w = cardEl.offsetWidth, h = cardEl.offsetHeight;
var tabs = el.closest('.side-tabs');
if (tabs) {
var top = Math.max(8, Math.min(innerHeight - h - 8, b.top + b.height / 2 - 34));
cardEl.classList.add('lc-beside');
at(cardEl, Math.max(12, tabs.getBoundingClientRect().left - w - 14), top);
cardEl.style.setProperty('--lc-ay', Math.max(18, Math.min(h - 18, b.top + b.height / 2 - top)) + 'px');
return;
}
var room = Math.max(b.top - 22, innerHeight - b.bottom - 22);
var pic = cardEl.querySelector('.lc-pic');
if (h > room && pic && pic.firstChild) h = shrinkPic(pic, h - room);
var above = b.top - h - 14 >= 8 || b.bottom + h + 14 > innerHeight - 8;
var left = Math.max(12, Math.min(innerWidth - w - 12, b.left + b.width / 2 - w / 2));
at(cardEl, left, Math.max(8, above ? b.top - h - 14 : b.bottom + 14));
cardEl.classList.toggle('lc-below', !above);
cardEl.style.setProperty('--lc-ax', Math.max(18, Math.min(w - 18, b.left + b.width / 2 - left)) + 'px');
}
function open(target, how) {
var hit = typeof target === 'string' ? specFor(document.querySelector(target) || document.body) : specFor(target);
if (!hit) return false;
close(false);
var spec = hit.spec, el = hit.el;
var desk = how === 'rest';
cardEl = document.createElement('div');
cardEl.className = 'lc-card';
keep(cardEl);
cardEl.setAttribute('role', 'dialog');
cardEl.setAttribute('aria-labelledby', 'lcTitle');
var pic = document.createElement('div'); pic.className = 'lc-pic';
var body = document.createElement('div'); body.className = 'lc-body';
body.innerHTML = '<p class="lc-t" id="lcTitle"></p><p class="lc-line"></p><div class="lc-foot">'
+ '<button type="button" class="lc-more">More</button>'
+ (desk ? '<span class="lc-hint">Move away to close</span>' : '<button type="button" class="lc-ok">Got it</button>')
+ '</div>';
body.querySelector('.lc-t').textContent = spec.name;
body.querySelector('.lc-line').textContent = spec.line;
var rows = spec.trayDo && el.classList.contains('tool-tray-btn') ? spec.trayDo : spec.do;
if (!touchFirst && spec.deskDo && rows === spec.do) rows = spec.deskDo;
if (rows && rows.length) {
var dl = document.createElement('dl');
dl.className = 'lc-do';
rows.forEach(function (d) {
var row = document.createElement('div');
var dt = document.createElement('dt'); dt.textContent = d[0];
var dd = document.createElement('dd'); dd.textContent = d[1];
row.appendChild(dt); row.appendChild(dd); dl.appendChild(row);
});
body.querySelector('.lc-line').after(dl);
}
cardEl.appendChild(pic); cardEl.appendChild(body);
document.body.appendChild(cardEl);
var ex = picture(spec, pic);
if (!ex) pic.remove();
current = { spec: spec, el: el, how: how, ex: ex };
el.classList.add('lc-target');
document.body.classList.add('lc-open');
place(el);
body.querySelector('.lc-more').addEventListener('click', function () { more(spec); });
var ok = body.querySelector('.lc-ok');
if (ok) ok.addEventListener('click', function () { close(true); });
if (desk) {
cardEl.addEventListener('pointerenter', function () { clearTimeout(leaveTimer); });
cardEl.addEventListener('pointerleave', leaveSoon);
} else if (ok) {
ok.focus({ preventScroll: true });
}
return true;
}
function close(refocus) {
clearTimeout(leaveTimer);
cancelRest();
if (!cardEl) return;
if (current && current.ex) current.ex.stop();
if (current) current.el.classList.remove('lc-target');
var back = current && refocus && current.how !== 'rest' ? current.el : null;
cardEl.remove(); cardEl = null; current = null;
if (!tagLayer) document.body.classList.remove('lc-open');
if (back && shown(back)) back.focus({ preventScroll: true });
}
function leaveSoon() {
clearTimeout(leaveTimer);
leaveTimer = setTimeout(function () { if (current && current.how === 'rest') close(false); }, GRACE);
}
function steps(list, opts) {
var i = 0;
function render(tries) {
var st = list[i];
var el = st.sel ? Array.prototype.find.call(document.querySelectorAll(st.sel), shown) : null;
if (st.sel && !el && (tries || 0) < 8) { setTimeout(function () { render((tries || 0) + 1); }, 150); return; }
close(false);
var last = i === list.length - 1;
cardEl = document.createElement('div');
cardEl.className = 'lc-card lc-step' + (el ? '' : ' lc-free');
keep(cardEl);
cardEl.setAttribute('role', 'dialog');
cardEl.setAttribute('aria-labelledby', 'lcTitle');
cardEl.innerHTML = '<div class="lc-body"><div class="lc-kick"><span class="lc-k"></span><span class="lc-dots" aria-hidden="true">'
+ list.map(function (x, k) { return '<i' + (k === i ? ' class="on"' : '') + '></i>'; }).join('') + '</span></div>'
+ '<p class="lc-t" id="lcTitle"></p><p class="lc-line"></p><div class="lc-foot">'
+ '<button type="button" class="lc-more">Back to Ask</button><button type="button" class="lc-ok"></button></div></div>';
cardEl.querySelector('.lc-k').textContent = opts.title + ' \u00b7 ' + (i + 1) + ' of ' + list.length;
cardEl.querySelector('.lc-t').textContent = st.name;
cardEl.querySelector('.lc-line').innerHTML = st.html;
cardEl.querySelector('.lc-ok').textContent = last ? 'Done' : 'Next';
document.body.appendChild(cardEl);
current = { spec: { name: st.name }, el: el || document.body, how: 'step', ex: null };
document.body.classList.add('lc-open');
if (el) { el.classList.add('lc-target'); place(el); }
else {
var dock = document.getElementById('penToolBtn'), b = dock ? dock.getBoundingClientRect() : { top: innerHeight - 80 };
cardEl.style.left = Math.max(12, (innerWidth - cardEl.offsetWidth) / 2) + 'px';
cardEl.style.top = Math.max(8, b.top - cardEl.offsetHeight - 16) + 'px';
}
var go = function () { if (last) close(false); else { i++; render(0); } };
cardEl.querySelector('.lc-ok').addEventListener('click', go);
cardEl.querySelector('.lc-more').addEventListener('click', function () { close(false); if (opts.back) opts.back(); });
if (el) el.addEventListener('click', function () {
setTimeout(function () { if (current && current.how === 'step' && current.el === el) go(); }, 350);
}, { once: true });
cardEl.querySelector('.lc-ok').focus({ preventScroll: true });
}
render(0);
}
var HOLDS = CARDS.map(function (c) { return c.sel; }).join(', ');
function markIn(root) {
if (!root || root.nodeType !== 1) return;
if (root.matches(HOLDS) && !root.hasAttribute('data-lc-hold')) root.setAttribute('data-lc-hold', '');
var els = root.querySelectorAll(HOLDS);
for (var i = 0; i < els.length; i++) if (!els[i].hasAttribute('data-lc-hold')) els[i].setAttribute('data-lc-hold', '');
}
function markAll() { markIn(document.documentElement); }
if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', markAll);
else markAll();
if (typeof MutationObserver !== 'undefined') {
new MutationObserver(function (records) {
for (var i = 0; i < records.length; i++) {
var added = records[i].addedNodes;
for (var j = 0; j < added.length; j++) if (added[j].nodeType === 1) markIn(added[j]);
}
}).observe(document.documentElement, { childList: true, subtree: true });
}
var hold = null, swallowUntil = 0;
document.addEventListener('pointerdown', function (e) {
if (!live) return;
if (cardEl && !cardEl.contains(e.target) && !(current && current.el.contains(e.target))) close(false);
if (e.pointerType === 'mouse') { cancelRest(); return; }
var hit = specFor(e.target);
if (!hit || hit.spec.tagOnly || !cardsOn() || hit.spec.goes && window.SkriblTakeBack && !hit.el.disabled) return;
var x = e.clientX, y = e.clientY, id = e.pointerId;
if (hold) dropHold();
hold = { id: id, x: x, y: y, a: setTimeout(askWatch, 150), t: setTimeout(function () {
hold = null;
if (open(hit.el, 'hold')) swallowUntil = Date.now() + 1500;
}, HOLD) };
}, true);
function dropHold() { clearTimeout(hold.t); clearTimeout(hold.a); hold = null; }
document.addEventListener('pointermove', function (e) {
if (hold && e.pointerId === hold.id && Math.hypot(e.clientX - hold.x, e.clientY - hold.y) > MOVE) dropHold();
}, true);
function endHold(e) {
if (hold && e.pointerId === hold.id) dropHold();
}
document.addEventListener('pointerup', endHold, true);
document.addEventListener('pointercancel', endHold, true);
document.addEventListener('click', function (e) {
if (swallowUntil && Date.now() < swallowUntil && current && current.el.contains(e.target)) {
e.preventDefault(); e.stopImmediatePropagation(); swallowUntil = 0;
}
}, true);
var lastPointer = '';
document.addEventListener('pointerdown', function (e) { lastPointer = e.pointerType; }, true);
document.addEventListener('contextmenu', function (e) {
var hit = live && cardsOn() && specFor(e.target);
if (!hit || hit.spec.tagOnly) return;
if (HOST && lastPointer === 'mouse') return;
e.preventDefault();
}, true);
var rest = null;
function cancelRest() {
if (!rest) return;
clearTimeout(rest.t);
clearTimeout(rest.a);
rest = null;
}
document.addEventListener('pointerover', function (e) {
if (!live || e.pointerType !== 'mouse' || document.body.classList.contains('stroking') || !cardsOn()) return;
var hit = specFor(e.target);
if (!hit) return;
if (current && current.el === hit.el) { clearTimeout(leaveTimer); return; }
if (rest && rest.el === hit.el) return;
cancelRest();
rest = { el: hit.el, a: setTimeout(askWatch, 600), t: setTimeout(function () { if (rest && rest.el === hit.el) open(hit.el, 'rest'); }, REST) };
}, true);
document.addEventListener('pointerout', function (e) {
if (!rest && !(current && current.how === 'rest')) return;
var from = specFor(e.target), to = e.relatedTarget;
if (rest && from && from.el === rest.el && !(to && rest.el.contains(to))) cancelRest();
if (current && current.how === 'rest' && from && from.el === current.el && !(to && (current.el.contains(to) || (cardEl && cardEl.contains(to))))) leaveSoon();
}, true);
var tagLayer = null;
function tags(on) {
if (on === undefined) on = !tagLayer;
if (tagLayer) { tagLayer.remove(); tagLayer = null; }
if (!on) { if (!cardEl) document.body.classList.remove('lc-open'); return false; }
askWatch();
close(false);
tagLayer = document.createElement('div');
tagLayer.className = 'lc-tags';
var placed = [];
CARDS.forEach(function (spec) {
var el = Array.prototype.find.call(document.querySelectorAll(spec.sel), shown);
if (!el) return;
var t = document.createElement('button');
t.type = 'button'; t.className = 'lc-tag'; t.textContent = spec.tag;
t.setAttribute('aria-label', 'What is ' + spec.name + '?');
t.addEventListener('click', function () { tags(false); open(el, 'tag'); });
tagLayer.appendChild(t);
placed.push({ t: t, el: el, spec: spec });
});
var banner = document.createElement('div');
banner.className = 'lc-banner';
banner.innerHTML = '<div><p class="lc-t"></p><p class="lc-line"></p></div><button type="button" class="lc-ok">Done</button>';
banner.querySelector('.lc-t').textContent = 'Tap a name to learn it';
banner.querySelector('.lc-line').textContent = touchFirst ? 'Or hold any button, any time.' : 'Or rest on any button. ? shows the names.';
banner.querySelector('.lc-ok').addEventListener('click', function () { tags(false); });
tagLayer.appendChild(banner);
document.body.appendChild(tagLayer);
document.body.classList.add('lc-open');
var rects = [];
placed.forEach(function (p) {
var name = p.spec.tagAt && p.el.querySelector(p.spec.tagAt);
if (name) {
var n = name.getBoundingClientRect(), tw = p.t.offsetWidth, th = p.t.offsetHeight;
var nl = Math.max(6, Math.min(innerWidth - tw - 6, n.left - 10)), nt = n.bottom + 1 - th;
at(p.t, nl, nt);
rects.push({ l: nl, r: nl + tw, t: nt, b: nt + th });
return;
}
var b = p.el.getBoundingClientRect(), w = p.t.offsetWidth, h = p.t.offsetHeight;
var tabs = p.el.closest('.side-tabs');
if (tabs) {
var tl = tabs.getBoundingClientRect().left - w - 8, tt = Math.round(b.top + (b.height - h) / 2);
at(p.t, tl, tt); rects.push({ l: tl, r: tl + w, t: tt, b: tt + h });
return;
}
var below = b.top < innerHeight / 3;
var left = Math.max(6, Math.min(innerWidth - w - 6, b.left + b.width / 2 - w / 2));
var top = below ? b.bottom + 6 : b.top - h - 6;
for (var k = 0; k < 6; k++) {
var hitR = rects.some(function (r) { return left < r.r + 4 && left + w + 4 > r.l && top < r.b + 3 && top + h + 3 > r.t; });
if (!hitR) break;
top += below ? h + 4 : -(h + 4);
}
at(p.t, left, top);
rects.push({ l: left, r: left + w, t: top, b: top + h });
});
var hits = function () {
var r = banner.getBoundingClientRect();
return rects.filter(function (q) { return q.l < r.right && q.r > r.left && q.t < r.bottom && q.b > r.top; }).length;
};
var atTop = hits();
if (atTop) {
banner.style.top = 'auto'; banner.style.bottom = 'calc(20px + env(safe-area-inset-bottom, 0px))';
if (hits() > atTop) { banner.style.top = ''; banner.style.bottom = ''; }
}
var first = tagLayer.querySelector('.lc-tag');
if (first && !touchFirst) first.focus({ preventScroll: true });
return true;
}
function note(forceShow) {
try { if (!forceShow && localStorage.getItem(NOTE_KEY) === '1') return false; } catch (e) { return false; }
if (!forceShow && !cardsOn()) return false;
var dock = document.getElementById('penToolBtn');
if (!dock) return false;
var n = document.createElement('div');
n.className = 'lc-note'; n.setAttribute('role', 'status');
n.innerHTML = '<span class="lc-note-ic" aria-hidden="true"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="8" cy="8" r="1.5"/></svg></span><p class="lc-line"></p><button type="button" class="lc-ok">Got it</button>';
n.querySelector('.lc-line').textContent = (touchFirst ? 'Hold any button to see what it does.'
: 'Rest on any button to see what it does. Press ? to name them all.')
+ ' New here? There\u2019s a little book in ' + ((window.SKRIBL_WORDS || {}).how || 'How it works') + '.';
var done = function () { try { localStorage.setItem(NOTE_KEY, '1'); } catch (e) {} n.remove(); };
n.querySelector('.lc-ok').addEventListener('click', done);
document.body.appendChild(n);
var b = dock.getBoundingClientRect();
n.style.top = Math.max(8, b.top - n.offsetHeight - 12) + 'px';
return true;
}
document.addEventListener('keydown', function (e) {
if (!live) return;
if (e.key === 'Escape') {
if (cardEl) { close(true); e.stopPropagation(); }
else if (tagLayer) { tags(false); e.stopPropagation(); }
return;
}
if (e.key !== '?' || e.ctrlKey || e.metaKey || e.altKey) return;
if (HOST) return;
var t = e.target;
if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
var drawer = document.getElementById('helpDrawer');
if (document.querySelector('[aria-modal="true"]:not([hidden])') && drawer && !drawer.hidden) return;
e.preventDefault();
tags();
}, true);
window.addEventListener('resize', function (e) {
if (!e.isTrusted && current && current.how === 'step') return;
close(false); if (tagLayer) tags(false);
});
function setCardsOn(on) {
try { localStorage.setItem(OFF_KEY, on ? '0' : '1'); } catch (e) {}
if (!on) { close(false); cancelRest(); }
syncSwitch();
}
function syncSwitch() {
var on = cardsOn();
var seg = document.getElementById('cardSeg');
if (seg) Array.prototype.forEach.call(seg.querySelectorAll('button'), function (b) {
b.classList.toggle('on', (b.getAttribute('data-cards') === 'on') === on);
});
var gesture = document.getElementById('cardSegSub');
if (gesture) gesture.textContent = touchFirst ? 'Hold a button' : 'Rest on a button';
var sub = document.querySelector('#learnNames .learn-names-sub');
if (sub) sub.textContent = !on ? 'Help cards are off, in Settings'
: touchFirst ? 'Or hold any button to learn it' : 'Or rest on any button, or press ?';
var ask = document.getElementById('helpAskButtons');
if (ask) ask.textContent = on ? 'Or ask the buttons themselves: hold one, or rest your pointer on it.'
: 'Or turn on Help cards, in Settings, and ask the buttons themselves.';
}
window.addEventListener('storage', function (e) { if (e.key === OFF_KEY) syncSwitch(); });
document.addEventListener('skribl:help', syncSwitch);
document.addEventListener('DOMContentLoaded', function () {
var cseg = document.getElementById('cardSeg');
if (cseg) cseg.addEventListener('click', function (e) {
var b = e.target.closest('button');
if (b) setCardsOn(b.getAttribute('data-cards') === 'on');
});
syncSwitch();
document.addEventListener('click', function (e) {
if (!e.target.closest || !e.target.closest('#learnNames')) return;
if (typeof window.closeHelpDrawer === 'function') window.closeHelpDrawer();
setTimeout(function () { tags(true); }, 420);
});
if (live && !HOST && window.top === window && !/[?&]compose=1\b/.test(location.search)) {
var helloComing = !!document.getElementById('skriblHello');
var tries = 0;
var later = function () {
var hint = Array.prototype.some.call(document.querySelectorAll('.skribl-hint'), function (h) {
return !h.hidden && h.getClientRects().length && getComputedStyle(h).visibility !== 'hidden';
});
if (!hint) { note(false); return; }
if (++tries < 20) setTimeout(later, 1500);
};
if (!helloComing) setTimeout(later, 1500);
}
});
window.SkriblLearnCard = {
open: function (t) { return open(t, 'tag'); }, close: function () { close(false); },
steps: steps, picture: picture, posting: posting,
tags: tags, note: note, cards: CARDS, holds: HOLDS, host: !!HOST,
isOpen: function () { return !!cardEl; },
on: cardsOn, setOn: setCardsOn
};
}());
