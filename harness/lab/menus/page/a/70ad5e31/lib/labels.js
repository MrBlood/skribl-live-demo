
(function (global) {
'use strict';
var doc = global.document;
var SEL = 'button, a.make, [role="button"], [role="tab"]';
var cs = function (el) { return global.getComputedStyle(el); };
function wordsOnly(el) {
return el.tagName === 'SPAN' && !el.querySelector('svg, img') && /\S/.test(el.textContent)
&& !/absolute|fixed/.test(cs(el).position);
}
function plan(el) {
if (!el || el.nodeType !== 1 || !el.matches(SEL)) return null;
var texts = [], words = [];
for (var n = el.firstChild; n; n = n.nextSibling) {
if (n.nodeType === 3 && /\S/.test(n.nodeValue)) texts.push(n);
else if (n.nodeType === 1 && !/^(svg|img)$/i.test(n.tagName) && /\S/.test(n.textContent)) words.push(n);
}
if (texts.length + words.length !== 1) return null;
if (words.length && words[0].classList.contains('lbl')) return null;
var st = cs(el);
if (/flex/.test(st.display) && /column/.test(st.flexDirection) && !el.hasAttribute('data-bold')) return null;
if (st.textBoxTrim === 'trim-both') return null;
if (texts.length) return function () {
var s = doc.createElement('span');
s.className = 'lbl';
el.insertBefore(s, texts[0]);
s.appendChild(texts[0]);
};
if (wordsOnly(words[0]) && !words[0].classList.contains('lbl-own')
&& cs(words[0]).textBoxTrim !== 'trim-both') return function () {
words[0].classList.add('lbl-own');
};
return null;
}
function wrapAll(els) {
var todo = [];
els.forEach(function (el) { var w = plan(el); if (w) todo.push(w); });
todo.forEach(function (w) { w(); });
}
function under(root, els) {
if (root.nodeType !== 1) return;
if (root.matches(SEL)) els.add(root);
root.querySelectorAll(SEL).forEach(function (el) { els.add(el); });
}
var scope = doc.currentScript && doc.currentScript.getAttribute('data-skribl-scope');
function start() {
var roots = scope ? [].slice.call(doc.querySelectorAll(scope)) : [doc.body];
roots.forEach(function (root) {
var first = new Set();
under(root, first);
wrapAll(first);
new MutationObserver(function (list) {
var els = new Set();
for (var i = 0; i < list.length; i++) {
var m = list[i], t = m.target;
if (t.nodeType === 1 && t.matches(SEL)) els.add(t);
for (var j = 0; j < m.addedNodes.length; j++) under(m.addedNodes[j], els);
}
wrapAll(els);
}).observe(root, { childList: true, subtree: true });
});
}
if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', start); else start();
})(window);
