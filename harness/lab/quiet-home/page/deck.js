/* HOME, THREE WAYS: today's player, a quiet one under the drawing, and the same on it. Each is the site's own page in a frame of its own, brought the first time it is asked for; going from
 * one to another stays at the same place on the page. */
{
const $ = (q) => document.querySelector(q), R = document.documentElement, ASK = new URLSearchParams(location.search), WAYS = ['now', 'under', 'on'], frames = {};
let way = WAYS.includes(ASK.get('way')) ? ASK.get('way') : 'under', dark = matchMedia('(prefers-color-scheme: dark)').matches, at = 0, turn = 0;
try { const k = JSON.parse(localStorage.getItem('blooby-quiet-home') || '{}'); if (k.dark !== undefined) dark = !!k.dark; } catch (e) { /* (nothing kept) */ }
if (ASK.get('day')) dark = ASK.get('day') === 'dark';
if (+ASK.get('text')) document.body.style.webkitTextSizeAdjust = +ASK.get('text') + '%';
function make(w) {
  const f = document.createElement('iframe'); f.title = 'Blooby’s Home, ' + { now: 'as it is', under: 'the quiet player under each drawing', on: 'the quiet player on each drawing' }[w];
  f.name = JSON.stringify({ dark: dark ? 1 : 0 }); f.ready = new Promise((ok) => { f._ready = ok; }); f.src = w + '.html'; $('#stage').append(f); return (frames[w] = f);
}
const say = (f, m) => { try { f.contentWindow.postMessage(m, '*'); } catch (e) { /* (not there yet) */ } };
function show() {
  const n = ++turn, f = frames[way] || make(way);
  R.classList.toggle('dark', dark);
  document.querySelectorAll('.ways button').forEach((b) => b.setAttribute('aria-pressed', String(b.dataset.way === way)));
  document.querySelectorAll('#say p').forEach((p) => p.classList.toggle('on', p.dataset.of === way));
  $('#day').setAttribute('aria-label', dark ? 'Show it in light' : 'Show it in dark');
  const slow = setTimeout(() => { if (n === turn) $('#wait').textContent = 'Home is slow to come. Close this page and open it again, or tell Cal.'; }, 15000);
  f.ready.then(() => {
    clearTimeout(slow);
    if (n !== turn) return;
    say(f, { dark: dark ? 1 : 0, at: at });
    setTimeout(() => { if (n !== turn) return; Object.values(frames).forEach((e) => { e.classList.toggle('up', e === f); if (e !== f) say(e, { hush: 1 }); }); $('#wait').textContent = ''; window.SHOWN = way; if (ASK.get('play')) say(f, { play: +ASK.get('play'), f: +ASK.get('f') || .5 }); }, 60);
  });
}
document.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.way) { if (b.dataset.way === way) return; const was = frames[way], to = b.dataset.way; let went = 0; const go = () => { if (went++) return; way = to; show(); }; was._at = (v) => { at = v; go(); }; say(was, { ask: 1 }); setTimeout(go, 160); }
  else if (b.id === 'day') { dark = !dark; try { localStorage.setItem('blooby-quiet-home', JSON.stringify({ dark })); } catch (e2) { /* (nowhere to keep it) */ } R.classList.toggle('dark', dark); Object.values(frames).forEach((f) => say(f, { dark: dark ? 1 : 0 })); $('#day').setAttribute('aria-label', dark ? 'Show it in light' : 'Show it in dark'); }
});
addEventListener('message', (e) => {
  const f = Object.values(frames).find((q) => q.contentWindow === e.source), m = e.data;
  if (!f || !m || typeof m !== 'object') return;
  if (m.error) (window.WRONG = window.WRONG || []).push(m.error);
  if (m.up) f._ready();
  if (m.at !== undefined && f._at) { const g = f._at; f._at = null; g(m.at); }
});
show();
}
