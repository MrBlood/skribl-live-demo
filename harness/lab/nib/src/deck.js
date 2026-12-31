/* THE NIB, the one that was seen and a quieter one, on Blooby's own post pages, and ten of either in a row. Each picture is a page of its own in the phone. */
{
const $ = (q) => document.querySelector(q), R = document.documentElement;
const POSTS = [{ id: 'cat', who: 'Theo', of: 'A cat' }, { id: 'jelly', who: 'Juno', of: 'A jellyfish' }, { id: 'coffee', who: 'Mira', of: 'A cup of coffee' }, { id: 'kite', who: 'Mira', of: 'A kite' }];
const TEN = [['cat', 0], ['coffee', 3], ['jelly', 0], ['kite', 4], ['cat', 1], ['coffee', 0], ['jelly', 2], ['kite', 0], ['cat', 5], ['coffee', 6]];      // (which drawing, and which words: 0, its own)
let at = 'cat', way = 'new', dark = false, live = null, turn = 0, run = 0, next = null;
window.HEARD = [];
try { const k = JSON.parse(localStorage.getItem('blooby-the-nib')) || {}; dark = k.dark === undefined ? matchMedia('(prefers-color-scheme: dark)').matches : !!k.dark; } catch (e) { dark = matchMedia('(prefers-color-scheme: dark)').matches; }
const ASK = new URLSearchParams(location.search); if (/^(old|new)$/.test(ASK.get('way'))) way = ASK.get('way'); if (POSTS.some((p) => p.id === ASK.get('at'))) at = ASK.get('at'); if (ASK.get('day')) dark = ASK.get('day') === 'dark';
if (+ASK.get('text')) document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = +ASK.get('text') + '%';
const keep = () => { try { localStorage.setItem('blooby-the-nib', JSON.stringify({ dark })); } catch (e) { /* (nowhere to keep it) */ } };
const wait = (ms) => new Promise((ok) => setTimeout(ok, ms));

$('#pics').innerHTML = POSTS.map((p) => `<button type="button" class="pic" data-at="${p.id}" aria-label="${p.of}"><img src="pic-${p.id}.webp" width="38" height="38" alt=""></button>`).join('');

/* A post in the phone, kept out of sight until it is asked for; `ready` once its drawing is there, and `done` once its words are. */
function make(id, words) {
  const p = POSTS.find((q) => q.id === id), f = document.createElement('iframe');
  f.title = p.of + ', by ' + p.who + ', on a phone'; f._id = id;
  f.name = JSON.stringify({ dark: dark ? 1 : 0, words });
  f.ready = new Promise((ok) => { f._ready = ok; }); f.done = new Promise((ok) => { f._done = ok; });
  f.src = way + '-' + id + '.html'; $('#phone').append(f);
  return f;
}
function up(f) {
  const n = ++turn; live = f; HEARD = [];
  setTimeout(() => { if (n === turn && !f.classList.contains('up')) $('#wait').textContent = 'This one is slow to come. Close the page and open it again, or tell Cal.'; }, 15000);
  return f.ready.then(() => { if (n !== turn) return f.remove(); f.classList.add('up'); $('#wait').textContent = ''; document.querySelectorAll('#phone iframe').forEach((e) => { if (e !== f && e !== next) setTimeout(() => e.remove(), 240); }); });
}
function show() {
  R.classList.toggle('dark', dark);
  document.querySelectorAll('.pic').forEach((b) => b.setAttribute('aria-pressed', b.dataset.at === at));
  document.querySelectorAll('#ways button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === way));
  document.querySelectorAll('#say > div').forEach((d) => d.classList.toggle('on', d.dataset.of === way));
  document.querySelectorAll('.who').forEach((e) => { e.textContent = POSTS.find((p) => p.id === at).who + '\u2019s name'; });
  $('#day').setAttribute('aria-label', dark ? 'Show it in light' : 'Show it in dark');
}
function go(change) { stop(); change(); keep(); show(); up(make(at, 0)); }
function stop() { run++; if (next) { next.remove(); next = null; } $('#ten').textContent = 'Ten in a row'; }
/* TEN IN A ROW: each touched on its name, its words read for a moment, and the next, brought while this one was being written. */
async function ten() {
  stop(); const mine = run; let f = null;
  for (let i = 0; i < TEN.length; i++) {
    const [id, words] = TEN[i]; f = next || make(id, words); next = null; at = id; show(); $('#ten').textContent = 'Stop \u00b7 ' + (i + 1) + ' of 10';
    await up(f); if (mine !== run) return;
    if (TEN[i + 1]) next = make(...TEN[i + 1]);
    await wait(650); if (mine !== run) return;
    f.contentWindow.postMessage({ do: 'touch' }, '*');
    await f.done; if (mine !== run) return;
    await wait(1100); if (mine !== run) return;
  }
  $('#ten').textContent = 'Ten more'; window.TENS = (window.TENS || 0) + 1;
}
document.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.way) go(() => { way = b.dataset.way; });
  else if (b.dataset.at) go(() => { at = b.dataset.at; });
  else if (b.id === 'day') go(() => { dark = !dark; });
  else if (b.id === 'again') go(() => {});
  else if (b.id === 'ten') { if (/^Stop/.test(b.textContent)) go(() => {}); else ten(); }
});
addEventListener('message', (e) => {
  const f = [...document.querySelectorAll('#phone iframe')].find((q) => q.contentWindow === e.source);
  if (!f || !e.data || typeof e.data !== 'object') return;
  if (f === live) HEARD.push(e.data);
  if (e.data.error) (window.WRONG = window.WRONG || []).push(e.data.error);
  if (e.data.ready) { f._ready(); if (+ASK.get('touch') && f === live) setTimeout(() => f.contentWindow.postMessage({ do: 'touch' }, '*'), +ASK.get('touch')); }
  if (e.data.done) f._done();
});
const fit = () => R.style.setProperty('--fit', Math.min(1, innerWidth / 402).toFixed(4)); addEventListener('resize', fit); fit();
show(); up(make(at, 0));
}
