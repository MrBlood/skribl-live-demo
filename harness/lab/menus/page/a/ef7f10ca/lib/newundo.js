
(function (global) {
'use strict';
function offer(o) {
o.say('New ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl'), { label: 'Undo', onClick: function () {
var ok;
try { ok = o.undo() !== false; } catch (e) { ok = false; }
if (!ok) { o.say('Couldn’t restore that'); return; }
o.say('Restored', { label: 'Redo', onClick: o.redo });
} });
}
global.SkriblNewUndo = { offer: offer };
})(window);
