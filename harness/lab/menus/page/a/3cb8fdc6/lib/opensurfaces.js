
(function (global) {
'use strict';
var doc = global.document;
var root = doc.documentElement;
var STATES = [
['skribl-covered', '.tab-panel:not([hidden]), #drawPanel:not([hidden]), .menu-overlay:not([hidden]),'
+ ' #moreMenu:not([hidden]), #helpDrawer:not([hidden]), #savedDraftsSheet:not([hidden]),'
+ ' .flip-export:not([hidden]), .tune-shell.open, #txSheet:not([hidden])'],
['skribl-carded', '.lc-card:not([hidden])'],
['skribl-sheet', '.menu-overlay:not([hidden]), #moreMenu:not([hidden]), #savedDraftsSheet:not([hidden]),'
+ ' #helpDrawer:not([hidden]), #drawPanel:not([hidden]), #photoPanel:not([hidden]),'
+ ' #musicPanel:not([hidden]), .flip-export:not([hidden]), .pm-overlay:not([hidden]),'
+ ' .sheet:not([hidden]), #txSheet:not([hidden]), .bl-drawer:not([hidden])']
];
var ANY = '.tab-panel, #drawPanel, .menu-overlay, #moreMenu, #helpDrawer, #savedDraftsSheet,'
+ ' .flip-export, .tune-shell, .lc-card, #photoPanel, #musicPanel, .pm-overlay, .sheet, #txSheet';
var wasOpen = null;
function sync() {
for (var i = 0; i < STATES.length; i++) {
root.classList.toggle(STATES[i][0], !!doc.querySelector(STATES[i][1]));
}
var open = root.classList.contains('skribl-covered') || root.classList.contains('skribl-sheet');
if (open && wasOpen === false && typeof global.CustomEvent === 'function') {
doc.dispatchEvent(new global.CustomEvent('skribl:opened'));
}
wasOpen = open;
}
function holds(nodes) {
for (var i = 0; i < nodes.length; i++) {
var n = nodes[i];
if (n.nodeType === 1 && (n.matches(ANY) || n.querySelector(ANY))) return true;
}
return false;
}
function heard(records) {
for (var i = 0; i < records.length; i++) {
var r = records[i];
if (r.type === 'attributes' ? r.target.matches(ANY) : (holds(r.addedNodes) || holds(r.removedNodes))) {
sync();
return;
}
}
}
new MutationObserver(heard).observe(root, {
subtree: true, childList: true, attributes: true, attributeFilter: ['hidden', 'class']
});
sync();
})(window);
