
(function (global) {
'use strict';
var KEY = 'skribl_theme_v1';
var DARK = 'dark', LIGHT = 'light', SYSTEM = 'system';
function read() {
try { return global.localStorage.getItem(KEY); } catch (e) { return null; }
}
function write(v) {
try { global.localStorage.setItem(KEY, v); return true; } catch (e) { return false; }
}
function mode() {
var v = read();
return v === LIGHT || v === DARK ? v : SYSTEM;
}
function osLight() {
try { return !!(global.matchMedia && global.matchMedia('(prefers-color-scheme: light)').matches); }
catch (e) { return false; }
}
var urlTheme = null;
try {
var q = /[?&]theme=(light|dark)(?:&|$)/.exec(global.location.search || '');
urlTheme = q ? q[1] : null;
} catch (e) { urlTheme = null; }
function get() {
if (urlTheme) return urlTheme;
var m = mode();
if (m === SYSTEM) return osLight() ? LIGHT : DARK;
return m;
}
function apply(mode) {
var root = global.document && global.document.documentElement;
if (!root) return mode;
root.setAttribute('data-theme', mode === LIGHT ? LIGHT : DARK);
var metas = global.document.querySelectorAll('meta[name="theme-color"]');
for (var i = 0; i < metas.length; i++) {
var want = metas[i].getAttribute(mode === LIGHT ? 'data-light' : 'data-dark');
if (want) metas[i].setAttribute('content', want);
}
return mode;
}
var listeners = [];
function notify() {
var m = get();
for (var i = 0; i < listeners.length; i++) {
try { listeners[i](m); } catch (e) {   }
}
}
function set(choice) {
var c = (choice === LIGHT || choice === DARK) ? choice : SYSTEM;
urlTheme = null;
write(c);
apply(get());
notify();
return c;
}
try {
var mq = global.matchMedia && global.matchMedia('(prefers-color-scheme: light)');
if (mq && mq.addEventListener) mq.addEventListener('change', function () { if (mode() === SYSTEM) { apply(get()); notify(); } });
} catch (e) {   }
function onChange(fn) {
if (typeof fn === 'function') listeners.push(fn);
}
if (global.addEventListener) {
global.addEventListener('storage', function (e) {
if (!e || e.key !== KEY) return;
apply(get());
notify();
});
}
apply(get());
global.SkriblTheme = {
KEY: KEY,
DARK: DARK,
LIGHT: LIGHT,
SYSTEM: SYSTEM,
get: get,
mode: mode,
set: set,
apply: apply,
isLight: function () { return get() === LIGHT; },
onChange: onChange
};
})(window);
