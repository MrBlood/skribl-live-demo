/* TOUCH IT: four posts that do something while a finger is kept on them, two ways; and a blank paper to make one on. */
{
const $ = (q) => document.querySelector(q), R = document.documentElement;
const POSTS = [{ id: 'boat', of: 'A small boat, by Juno' }, { id: 'dandelion', of: 'A dandelion, by Mira' }, { id: 'cat', of: 'A cat, by Theo' }, { id: 'night', of: 'A house at night, by Juno' }];
let at = 'boat', way = 'goes', dark = false, live = null, turn = 0;
window.HEARD = [];
try { const k = JSON.parse(localStorage.getItem('blooby-touch')) || {}; dark = k.dark === undefined ? matchMedia('(prefers-color-scheme: dark)').matches : !!k.dark; } catch (e) { dark = matchMedia('(prefers-color-scheme: dark)').matches; }
const ASK = new URLSearchParams(location.search); if (/^(goes|turns)$/.test(ASK.get('way'))) way = ASK.get('way'); if (ASK.get('at') === 'yours' || POSTS.some((p) => p.id === ASK.get('at'))) at = ASK.get('at'); if (ASK.get('day')) dark = ASK.get('day') === 'dark';
if (+ASK.get('text')) document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = +ASK.get('text') + '%';
const keep = () => { try { localStorage.setItem('blooby-touch', JSON.stringify({ dark })); } catch (e) { /* (nowhere to keep it) */ } };
$('#pics').innerHTML = POSTS.map((p) => `<button type="button" class="pic" data-at="${p.id}" aria-label="${p.of}"><img src="pic-${p.id}.webp" width="38" height="38" alt=""></button>`).join('')
  + '<button type="button" class="pic own" data-at="yours" aria-label="Make one yourself"><span><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20c2.500-.5 4-2 6-4.500"/><path d="M14.500 5.500l4 4L10 18l-4.500.5.5-4.500z"/><path d="M13 7l4 4"/></svg></span></button>';
function phone() {
  const p = POSTS.find((q) => q.id === at), n = ++turn, f = document.createElement('iframe');
  f.title = (p ? p.of : 'A blank paper') + ', on a phone'; f.name = JSON.stringify({ dark: dark ? 1 : 0, how: way, still: +ASK.get('still') || 0 }); f.src = at + '.html'; live = f; HEARD = []; $('#phone').append(f);
  const up = () => { if (n !== turn) return f.remove(); f.classList.add('up'); $('#wait').textContent = ''; document.querySelectorAll('#phone iframe').forEach((e) => { if (e !== f) setTimeout(() => e.remove(), 240); }); };
  f.addEventListener('load', () => setTimeout(up, 60));
  setTimeout(() => { if (n === turn && !f.classList.contains('up')) $('#wait').textContent = 'This one is slow to come. Close the page and open it again, or tell Cal.'; }, 15000);
}
function show() {
  R.classList.toggle('dark', dark);
  document.querySelectorAll('.pic').forEach((b) => b.setAttribute('aria-pressed', b.dataset.at === at));
  document.querySelectorAll('#ways button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.way === way));
  document.querySelectorAll('#say > div').forEach((d) => d.classList.toggle('on', d.dataset.of === (at === 'yours' ? 'yours' : way)));
  $('#day').setAttribute('aria-label', dark ? 'Show it in light' : 'Show it in dark');
}
document.addEventListener('click', (e) => {
  const b = e.target.closest('button'); if (!b) return;
  // (On a paper of their own the way is told to it, and nothing they drew is lost for it.)
  if (b.dataset.way) { way = b.dataset.way; show(); if (at === 'yours') live.contentWindow.postMessage({ how: way }, '*'); else phone(); }
  else if (b.dataset.at) { if (b.dataset.at === 'yours' && at === 'yours') return; at = b.dataset.at; show(); phone(); }
  else if (b.id === 'day') { dark = !dark; keep(); show(); if (at === 'yours') live.contentWindow.postMessage({ dark: dark ? 1 : 0 }, '*'); else phone(); }
});
addEventListener('message', (e) => { if (!live || e.source !== live.contentWindow || !e.data || typeof e.data !== 'object') return; HEARD.push(e.data); if (e.data.error) (window.WRONG = window.WRONG || []).push(e.data.error); if (e.data.ready && +ASK.get('touch')) setTimeout(() => live.contentWindow.postMessage({ do: 'hold' }, '*'), +ASK.get('touch')); });
const fit = () => R.style.setProperty('--fit', Math.min(1, innerWidth / 402).toFixed(4)); addEventListener('resize', fit); fit();
show(); phone();
}
