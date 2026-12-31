/* THE PEN, four ways, on Blooby's own post pages. Each picture is a page of its own in the phone; which way it goes is told to it as it opens. */
{
const $ = (q) => document.querySelector(q), R = document.documentElement;
const POSTS = [{ id: 'cat', who: 'Theo', of: 'A cat', start: 0.66 }, { id: 'jelly', who: 'Juno', of: 'A jellyfish', start: 0.72 }, { id: 'coffee', who: 'Mira', of: 'A cup of coffee', start: 0.35 }, { id: 'kite', who: 'Mira', of: 'A kite', start: 0.62 }];
const WAYS = { now: { way: 'ink' }, dot: { way: 'pen', look: 'dot' }, nib: { way: 'pen', look: 'nib' }, goes: { way: 'pen', look: 'nib', goes: 1 } };
let at = 'cat', way = 'goes', dark = false, live = null, turn = 0;
window.HEARD = [];
try { const k = JSON.parse(localStorage.getItem('blooby-the-pen')) || {}; dark = k.dark === undefined ? matchMedia('(prefers-color-scheme: dark)').matches : !!k.dark; if (POSTS.some((p) => p.id === k.at)) at = k.at; } catch (e) { dark = matchMedia('(prefers-color-scheme: dark)').matches; }
// (Opened at one of them, for looking at it on a phone nobody is holding: ?way=nib&at=kite&day=dark&text=124)
const ASK = new URLSearchParams(location.search); if (WAYS[ASK.get('way')]) way = ASK.get('way'); if (POSTS.some((p) => p.id === ASK.get('at'))) at = ASK.get('at'); if (ASK.get('day')) dark = ASK.get('day') === 'dark';
if (+ASK.get('text')) document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = +ASK.get('text') + '%';
const keep = () => { try { localStorage.setItem('blooby-the-pen', JSON.stringify({ dark, at })); } catch (e) { /* (nowhere to keep it) */ } };

$('#pics').innerHTML = POSTS.map((p) => `<button type="button" class="pic" data-at="${p.id}" aria-label="${p.of}"><img src="pic-${p.id}.webp" width="38" height="38" alt=""></button>`).join('');

function phone() {
  const p = POSTS.find((q) => q.id === at), n = ++turn, f = document.createElement('iframe');
  f.title = p.of + ', by ' + p.who + ', on a phone';
  f.name = JSON.stringify({ dark: dark ? 1 : 0, start: +ASK.get('start') || p.start, ...WAYS[way] });
  f.src = at + '.html'; live = f; HEARD = [];
  $('#phone').append(f);
  const up = () => { if (n !== turn) return f.remove(); f.classList.add('up'); $('#wait').textContent = ''; document.querySelectorAll('#phone iframe').forEach((e) => { if (e !== f) setTimeout(() => e.remove(), 240); }); };
  f.addEventListener('load', () => setTimeout(up, 60));
  setTimeout(() => { if (n === turn && !f.classList.contains('up')) $('#wait').textContent = 'This one is slow to come. Close the page and open it again, or tell Cal.'; }, 15000);
}
function show() {
  R.classList.toggle('dark', dark);
  document.querySelectorAll('.pic').forEach((b) => b.setAttribute('aria-pressed', b.dataset.at === at));
  document.querySelectorAll('#ways button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === way));
  document.querySelectorAll('#say > div').forEach((d) => d.classList.toggle('on', d.dataset.of === way));
  document.querySelectorAll('.who').forEach((e) => { e.textContent = POSTS.find((p) => p.id === at).who + '’s name'; });
  $('#day').setAttribute('aria-label', dark ? 'Show it in light' : 'Show it in dark');
}
function go(change) { change(); keep(); show(); phone(); }
document.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  if (b.dataset.way) go(() => { way = b.dataset.way; });
  else if (b.dataset.at) go(() => { at = b.dataset.at; });
  else if (b.id === 'day') go(() => { dark = !dark; });
  else if (b.id === 'again') go(() => {});
});
addEventListener('message', (e) => { if (!live || e.source !== live.contentWindow || !e.data || typeof e.data !== 'object') return; HEARD.push(e.data); if (e.data.ready && +ASK.get('touch')) setTimeout(() => { live.contentDocument.querySelector('.post-page .skribl-name').click(); }, +ASK.get('touch')); });
const fit = () => R.style.setProperty('--fit', Math.min(1, innerWidth / 402).toFixed(4)); addEventListener('resize', fit); fit();
show(); phone();
}
