
(function () {
'use strict';
var KEY = 'skribl_stroke_layers';
var on = true;
try { on = localStorage.getItem(KEY) !== 'off'; } catch (e) {}
function apply() {
if (typeof window !== 'undefined') window.SKRIBL_STROKE_LAYERS = on;
}
apply();
function enabled() { return on; }
function setEnabled(v) {
on = !!v;
apply();
try { localStorage.setItem(KEY, on ? 'on' : 'off'); } catch (e) {}
return on;
}
function create(opts) {
opts = opts || {};
var btn = opts.btn || null;
var onChange = typeof opts.onChange === 'function' ? opts.onChange : function () {};
if (!btn) return null;
function render() {
btn.classList.toggle('active', on);
btn.setAttribute('aria-checked', String(on));
}
btn.addEventListener('click', function () {
setEnabled(!on);
render();
onChange(on);
});
render();
return { render: render, enabled: enabled };
}
var BUDGET = 24;
function overBudget(strokeArr, alphaFn, anyAlphaFn) {
if (!strokeArr || !strokeArr.length) return false;
var n = 0, i = 0, j, p, seg;
while (i < strokeArr.length) {
j = i + 1;
while (j < strokeArr.length && !strokeArr[j].start) j++;
p = strokeArr[i];
if (p && !p.erase) {
if (alphaFn(p.color) < 1) n++;
else if (anyAlphaFn && j - i > 1) {
seg = strokeArr.slice(i, j);
if (!uniformRun(seg, anyAlphaFn) && uniformAlpha(seg, anyAlphaFn) > 0) n++;
}
}
if (n > BUDGET) return true;
i = j;
}
return false;
}
function uniformRun(seg, alphaFn) {
var p = seg[0], a, i, q;
if (seg.length < 2 || p.erase || !((a = alphaFn(p.color)) < 1)) return 0;
for (i = 1; i < seg.length; i++) { q = seg[i];
if (q.erase || q.color !== p.color || q.size !== p.size) return 0; }
return a;
}
/* ONE ALPHA, WHICH IS NOT THE SAME QUESTION AS ONE PATH. uniformRun above
   * needs one colour and one width; compositing needs only one alpha, and a
   * run can fail the first and pass the second -- which is where a smudged
   * generated page lives. A uniform alpha is the licence to draw the run solid
   * on a layer and composite it once, so the caps cannot compound. flip.js
   * paintStatic carries the reasoning and the measurements; this file is in two
   * byte budgets and that one is in none. */
function uniformAlpha(seg, alphaFn) {
var p, a, i, q;
if (!seg || seg.length < 2) return 0;
p = seg[0];
if (p.erase) return 0;
a = alphaFn(p.color);
if (!(a < 1)) return 0;
for (i = 1; i < seg.length; i++) { q = seg[i];
if (q.erase || alphaFn(q.color) !== a) return 0; }
return a;
}
var api = { enabled: enabled, setEnabled: setEnabled, create: create,
BUDGET: BUDGET, overBudget: overBudget, uniformRun: uniformRun,
uniformAlpha: uniformAlpha };
if (typeof window !== 'undefined') window.SkriblStrokeLayers = api;
if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
