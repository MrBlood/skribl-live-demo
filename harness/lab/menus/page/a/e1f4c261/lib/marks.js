
(function (global) {
'use strict';
function get(name) {
var t = global.document.getElementById('skriblMark-' + name);
return t && t.content && t.content.firstElementChild ? t.content.firstElementChild.cloneNode(true) : null;
}
function into(el, name, typed) {
var m = get(name);
el.textContent = m ? '' : (typed || '');
if (m) el.appendChild(m);
return el;
}
function html(name, typed) {
var m = get(name);
return m ? m.outerHTML : (typed || '');
}
global.SkriblMarks = { get: get, into: into, html: html };
})(window);
