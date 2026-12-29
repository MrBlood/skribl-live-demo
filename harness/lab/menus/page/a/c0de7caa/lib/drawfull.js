
(function (global) {
'use strict';
var doc = global.document;
function attach(btn) {
if (!btn || !global.SkriblImmersive) return null;
var full = global.SkriblImmersive.attach(doc.documentElement, { onChange: sync });
if (!full.isNative()) return null;
function sync(on) {
btn.classList.toggle('active', on);
btn.setAttribute('aria-pressed', on ? 'true' : 'false');
btn.setAttribute('aria-label', on ? 'Leave full screen' : 'Draw in full screen');
btn.title = on ? 'Leave full screen (Esc)' : 'Draw in full screen';
}
sync(false);
btn.hidden = false;
btn.addEventListener('click', full.toggle);
return full;
}
attach(doc.getElementById('drawFullBtn'));
})(window);
