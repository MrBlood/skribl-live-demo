
(function () {
'use strict';
function create(cfg) {
var group = cfg.group;
var moreBtn = cfg.moreBtn;
var tray = cfg.tray;
var shelfMax = cfg.shelfMax || 3;
var tools = (cfg.tools || []).slice();
var mru = tools.map(function (t) { return t.id; });
var pinned = (cfg.pinned || []).filter(function (id) { return !!byId(id); });
function byId(id) {
for (var i = 0; i < tools.length; i++) if (tools[i].id === id) return tools[i];
return null;
}
function btnEl(id) {
var t = byId(id);
return t && t.btn ? document.getElementById(t.btn) : null;
}
function current() { return cfg.currentTool ? cfg.currentTool() : null; }
function iconFor(id) {
var t = byId(id);
if (!t) return '';
if (t.icon) return t.icon;
var el = btnEl(id), svg = el ? el.querySelector('svg') : null;
return svg ? svg.outerHTML : '';
}
function makeShelfBtn(tool) {
var b = document.createElement('button');
b.type = 'button';
b.className = 'tool-btn';
b.id = tool.btn;
b.setAttribute('data-tool', tool.id);
b.title = tool.label;
b.innerHTML = (tool.icon || '') +
'<span class="tool-btn-label">' + tool.label + '</span>';
b.dataset.shelfBound = '1';
b.addEventListener('click', function () { cfg.setTool(tool.id); });
if (group && moreBtn) group.insertBefore(b, moreBtn);
else if (group) group.appendChild(b);
return b;
}
tools.forEach(function (t) { if (t.btn && !document.getElementById(t.btn)) makeShelfBtn(t); });
function overflowing() { return tools.length > shelfMax; }
function shelf() {
if (!overflowing()) return tools.map(function (t) { return t.id; });
var rest = mru.filter(function (id) { return pinned.indexOf(id) < 0; });
return pinned.concat(rest).slice(0, shelfMax - 1);
}
function placeSlider(activeBtn) {
var sl = cfg.slider;
if (!sl || !group) return;
var S = typeof window !== 'undefined' ? window.SkriblSegSlider : null;
if (S) { S.track(group); S.place(group); return; }
var btn = activeBtn || btnEl(current()) || document.getElementById('penToolBtn');
if (!btn || !btn.offsetWidth) { group.removeAttribute('data-pill'); return; }
var padL = parseFloat(getComputedStyle(group).paddingLeft) || 0;
sl.style.width = btn.offsetWidth + 'px';
sl.style.transform = 'translateX(' + (btn.offsetLeft - padL) + 'px)';
group.setAttribute('data-pill', '');
}
function sync() {
var shown = {};
shelf().forEach(function (id) { shown[id] = true; });
tools.forEach(function (t) {
var el = btnEl(t.id);
if (el) el.hidden = !shown[t.id];
});
if (moreBtn) {
moreBtn.hidden = !overflowing();
if (overflowing() && tray) {
var r = moreBtn.getBoundingClientRect();
var p = tray.getBoundingClientRect();
if (r.width && p.width) {
tray.style.setProperty('--tray-arrow',
Math.round(r.left + r.width / 2 - p.left) + 'px');
}
}
}
placeSlider();
}
function buildTray() {
if (!tray) return;
tray.innerHTML = '';
var active = current();
tools.forEach(function (t) {
var b = document.createElement('button');
b.type = 'button';
b.className = 'tool-tray-btn' + (t.id === active ? ' active' : '');
b.setAttribute('data-tool', t.id);
b.setAttribute('aria-pressed', String(t.id === active));
b.innerHTML = iconFor(t.id) + '<span>' + t.label + '</span>';
b.addEventListener('click', function (e) {
e.stopPropagation();
cfg.setTool(t.id);
if (cfg.closeTray) cfg.closeTray();
});
tray.appendChild(b);
});
}
function noteUse(id) {
if (!byId(id)) return;
mru = [id].concat(mru.filter(function (x) { return x !== id; }));
sync();
var cells = tray ? tray.querySelectorAll('.tool-tray-btn') : [];
for (var i = 0; i < cells.length; i++) {
var on = cells[i].getAttribute('data-tool') === id;
cells[i].classList.toggle('active', on);
cells[i].setAttribute('aria-pressed', String(on));
}
}
return {
register: function (tool) {
if (!tool || !tool.id || byId(tool.id)) return false;
var entry = { id: tool.id, label: tool.label || tool.id,
btn: tool.btn || (tool.id + 'ToolBtn'), icon: tool.icon || '' };
tools.push(entry);
mru.push(entry.id);
makeShelfBtn(entry);
sync();
return true;
},
has: function (id) { return !!byId(id); },
btnFor: btnEl,
list: function () { return tools.map(function (t) { return t.id; }); },
labelFor: function (id) { var t = byId(id); return t ? t.label : ''; },
iconFor: iconFor,
shelf: shelf,
overflowing: overflowing,
sync: sync,
placeSlider: placeSlider,
buildTray: buildTray,
noteUse: noteUse
};
}
var api = { create: create };
if (typeof window !== 'undefined') window.SkriblToolShelf = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
