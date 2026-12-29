
(function () {
'use strict';
function eventPoint(e) {
if (!e) return e;
var list = (e.targetTouches && e.targetTouches.length) ? e.targetTouches
: (e.changedTouches && e.changedTouches.length) ? e.changedTouches
: (e.touches && e.touches.length) ? e.touches
: null;
return list ? list[0] : e;
}
var api = { at: eventPoint };
if (typeof window !== 'undefined') window.SkriblEventPoint = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
