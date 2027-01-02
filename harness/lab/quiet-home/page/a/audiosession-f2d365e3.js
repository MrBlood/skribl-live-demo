
(function (global) {
'use strict';
var el = null;
var claimed = false;
function isIOS() {
var nav = global.navigator;
if (!nav) return false;
var plat = nav.platform || '';
return /iP(hone|od|ad)/.test(plat) ||
(/Mac/.test(plat) && (nav.maxTouchPoints || 0) > 1);
}
var SILENT = 'data:audio/wav;base64,UklGRsQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YaAAAACAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICAgICA';
var API = {
claim: function () {
if (!isIOS()) return false;
if (claimed && el && !el.paused) return true;
if (!el) {
el = global.document.createElement('audio');
el.loop = true;
el.setAttribute('playsinline', '');
el.setAttribute('aria-hidden', 'true');
el.preload = 'auto';
el.src = SILENT;
el.style.display = 'none';
global.document.body.appendChild(el);
}
claimed = true;
try {
var p = el.play();
if (p && p.catch) p.catch(function () { claimed = false; });
} catch (e) { claimed = false; }
return claimed;
},
release: function () {
if (!claimed) return false;
claimed = false;
if (el) { try { el.pause(); } catch (e) {} }
return true;
},
active: function () { return claimed; },
_element: function () { return el; },
_isIOS: isIOS
};
global.SkriblAudioSession = API;
})(window);
