/* SIGNED, ON POSTS. A screen at a time, each of them Blooby's own page at a phone's own size, working. What is signed on the first is on all of them. */
const SCENES = [
  { id: 'first', file: 'first', name: 'Signing for the first time', h: 'Signing for the first time',
    p: 'You drew this, and wrote something on its back. Touch <b>Post as art</b>, then sign with your finger. Your name goes on everything here that’s yours.', again: 'Do it again',
    q: { id: 'ask', ask: 'When does Blooby ask you to sign?', a: ['Once, the first time you post words', 'It can be skipped, and your post goes up either way.'], b: ['Never. You sign in Edit profile', 'Quieter, but most people would never find it.'] } },
  { id: 'home', file: 'home', name: 'On Home', h: 'Touch a name', p: 'The drawing’s own lines become its words. Touch it again, and they go back. Scroll for more: a photo, a cat, a jellyfish, and Blooby waving.' },
  { id: 'meet', file: 'meet', name: 'The first one you ever meet', h: 'The first one you ever meet', p: 'Don’t touch anything. The first signed drawing somebody meets shows them how, once, by itself.', again: 'Show me again' },
  { id: 'photo', file: 'photo', name: 'A photo', h: 'A photo', p: 'A photo has no lines to lift. So what was drawn on it becomes the words, and the photo steps back into pale violet. Watch it to the end first: signing is the last thing the pen does.', again: 'From the start',
    q: { id: 'last', ask: 'When is the name there?', a: ['It’s signed last, when the drawing’s done', 'Tap to pause, and it comes then too.'], b: ['It’s there the whole time', 'So you could touch it any time, but it stands on a blank page before anything’s drawn.'], show: 'always' } },
  { id: 'bare', file: 'bare', name: 'Just a photo', h: 'Just a photo', p: 'Nothing’s drawn on this one, so there’s no line to lift. Touch Ada’s name, and the words run out of it.' },
  { id: 'long', file: 'long', name: 'A very long drawing', h: 'A very long drawing', p: 'Leo’s oak is 4,785 lines, two hours of drawing. The 240 that matter most become the words, and the rest steps back.' },
  { id: 'tall', file: 'tall', name: 'A tall one', h: 'A tall one', p: 'On your phone, at its own size. The string is one long line, so watch where it goes.', again: 'From the start' },
  { id: 'toob', file: 'toob', name: 'BloobToob', h: 'BloobToob', p: 'Each one is signed as it ends, or as soon as you tap to pause. Swipe up for the next. The third is a Flip: Blooby stops where he is, says his piece, and waves on.' },
  { id: 'full', file: 'full', name: 'Full screen', h: 'Full screen', p: 'While the controls are up, the name stands on top of them. Leave it a moment and it goes back down to its corner.', again: 'From the start' },
  { id: 'wrapped', file: 'wrapped', name: 'A wrapped one', h: 'A wrapped one', p: 'Nothing gives it away while it’s wrapped. Open it, and it’s signed when it’s done.', again: 'Wrap it again' },
  { id: 'change', file: 'change', name: 'Changing your name', h: 'Changing your name', p: 'In Edit profile, beside your name. Sign it again, and if you change your mind you can put the old one back.',
    q: { id: 'every', ask: 'What happens to the ones you’ve already signed?', a: ['They all get the new name', 'One you, everywhere. If you hated how it came out, it’s gone.'], b: ['They keep the old one', 'Like a painting signed years ago. But then you couldn’t take one back.'] } },
  { id: 'unsigned', file: 'unsigned', name: 'Somebody who hasn’t signed', h: 'Somebody who hasn’t signed', p: 'Sam hasn’t signed yet, so it’s in the Skribl hand, your own letters. Scroll down for a long name, Wilhelmina’s, and one on a tall drawing.',
    q: { id: 'hand', ask: 'Whose hand, until they sign?', a: ['Skribl’s, your own letters', 'You can tell it isn’t a signature yet, and it still looks written.'], b: ['Script', 'Prettier, but it looks as if they’d signed it themselves.'], show: 'script' } },
  { id: 'link', file: 'link', name: 'A link', h: 'A link, with no account', p: 'What somebody sees who was sent it. The same name, the same touch.', again: 'From the start' },
  { id: 'end', name: 'My questions', h: 'My questions' }
];
{
const $ = (q, r) => (r || document).querySelector(q), nap = (ms) => new Promise((ok) => setTimeout(ok, ms)), N = SCENES.length, QS = SCENES.filter((s) => s.q).map((s) => ({ ...s.q, at: s.id })).concat([
  { id: 'words', ask: 'Touching the words themselves?', a: ['Writes them out again, as today', 'Only the name goes back to the drawing.'], b: ['Goes back to the drawing', 'Then there’d be no way to watch them being written.'] },
  { id: 'place', ask: 'Where does the name stand?', a: ['Bottom right, and you can slide it when you post', 'If that corner’s busy, Blooby starts it in the quietest one.'], b: ['Always bottom right', 'Simpler, but it would sit on some drawings.'] } ]);
let at = -1, dark = false, sig = null, live = null, seq = 0, said = {}; const been = new Set(), touched = new Set(), keep = { db: null, state: 'wait', chain: {}, left: 0, note: '' };
const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]);

/* ---- What has been said, kept as it is said: on this phone, and in the page's own store, where Cal can read it ---- */
const KEY = 'blooby-signed', local = { read() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }, write() { try { localStorage.setItem(KEY, JSON.stringify({ said, note: keep.note, sig, dark })); } catch (e) {} } };
function tell() { const t = keep.state === 'lost' ? 'Kept on this phone. Tell Cal in the chat.' : keep.left ? 'Saving…' : Object.keys(said).length ? 'Saved' : ''; document.querySelectorAll('.kept').forEach((e) => { e.textContent = t; }); }
function send(path, data) {
  if (!keep.db) return; const c = keep.chain[path] = keep.chain[path] || { next: null, on: false }; c.next = data; if (c.on) return; c.on = true; keep.left++; tell();
  (async () => { while (c.next) { const d = c.next; c.next = null; let ok = false; for (let i = 0; i < 3 && !ok; i++) try { await keep.db.doc(path).set(d); ok = true; } catch (e) { if (e && /revoked|not_granted|invalid_argument/.test(e.code)) break; await nap(700 + Math.random() * 600); } if (ok) { if (keep.state === 'lost') keep.state = 'on'; } else { keep.state = 'lost'; setTimeout(() => { if (!c.next && !c.on) send(path, d); }, 8000); } } c.on = false; keep.left--; tell(); })();
}
const put = (id) => { const q = QS.find((x) => x.id === id); send('answers/' + id, { say: said[id] || '', asked: q.ask, means: said[id] ? q[said[id]][0] : '', at: new Date().toISOString() }); };
async function store() {
  const lost = () => { if (!keep.db) { keep.state = 'lost'; tell(); } }, wait = setTimeout(lost, 14000);
  try { for (let i = 0; i < 40 && !(window.claude && window.claude.use); i++) await nap(250); const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (!db) { clearTimeout(wait); return lost(); } keep.db = db; clearTimeout(wait); keep.state = 'on'; const mine = { ...said };
    db.collection('answers').onSnapshot((snap) => { let news = false; const there = new Set(); snap.docs.forEach((d) => { const v = d.data(); there.add(d.id); if (!QS.some((q) => q.id === d.id) || touched.has(d.id) || (said[d.id] || '') === (v.say || '')) return; said[d.id] = v.say || ''; news = true; }); if (!snap.metadata.fromCache && !keep.met) { keep.met = true; for (const id in mine) if (mine[id] && !there.has(id)) put(id); touched.forEach((id) => { if (!keep.chain['answers/' + id]) put(id); }); } if (news) { local.write(); marks(); } tell(); }, () => { keep.state = 'lost'; tell(); });
    db.doc('notes/all').onSnapshot((d) => { const t = d.exists && d.data().text || ''; if (t && !keep.typed && t !== keep.note) { keep.note = t; const e = $('#note'); if (e && document.activeElement !== e) e.value = t; } }, () => {});
  } catch (e) { clearTimeout(wait); lost(); } tell();
}

/* ---- The phone ---- */
function phone(s, more) {
  const box = $('#phone'), n = ++seq, old = live, f = document.createElement('iframe'); f.title = s.name + ', on a phone'; f.setAttribute('allow', 'fullscreen');
  f.name = JSON.stringify({ dark: dark ? 1 : 0, sig, ...more }); f.src = s.file + '.html'; f.style.opacity = 0; live = f; box.append(f); $('#wait').textContent = 'Bringing the phone…'; $('#wait').hidden = !!old && false;
  f.addEventListener('load', () => { if (n !== seq) return f.remove(); f.style.transition = 'opacity .2s ease'; f.style.opacity = 1; box.querySelectorAll('iframe').forEach((e) => { if (e !== f) setTimeout(() => e.remove(), 220); }); });
  setTimeout(() => { if (n === seq && f.style.opacity === '0') $('#wait').textContent = 'This one is slow to come. Close the page and open it again, or tell Cal which one it was.'; }, 15000);
}
const post = (m) => { try { live && live.contentWindow.postMessage(m, '*'); } catch (e) {} };
addEventListener('message', (e) => { const m = e.data; if (!live || e.source !== live.contentWindow || !m || typeof m !== 'object') return; if (m.sig && Array.isArray(m.sig.d)) { sig = m.sig; local.write(); } (window.HEARD = window.HEARD || []).push(m); });

/* ---- A screen ---- */
const choice = (q, k) => `<button type="button" class="pick" data-q="${q.id}" data-v="${k}" aria-pressed="${said[q.id] === k}"><i aria-hidden="true"></i><b>${esc(q[k][0])}${k === 'a' ? '<em>My pick</em>' : ''}</b><span>${esc(q[k][1])}</span></button>`, ask = (q) => `<div class="ask"><h2>${esc(q.ask)}</h2><div class="two">${choice(q, 'a')}${choice(q, 'b')}</div></div>`;
function marks() { document.querySelectorAll('.pick').forEach((b) => b.setAttribute('aria-pressed', String(said[b.dataset.q] === b.dataset.v))); }
function go(i, keepPlace) {
  i = Math.max(0, Math.min(N - 1, i)); if (i === at) return; at = i; const s = SCENES[i]; been.add(i); if (location.hash.slice(1) !== s.id) history.replaceState(null, '', '#' + s.id);
  $('#nth').textContent = s.name; $('#prog').innerHTML = SCENES.map((x, k) => `<i class="${k === i ? 'here' : been.has(k) ? 'been' : ''}"></i>`).join(''); $('#back').disabled = i === 0; $('#next').disabled = i === N - 1; $('#all').setAttribute('aria-expanded', 'false');
  const lights = `<div class="seg" role="group" aria-label="Light or dark"><button type="button" data-dark="0" aria-pressed="${!dark}">Light</button><button type="button" data-dark="1" aria-pressed="${dark}">Dark</button></div>`;
  if (s.id === 'end') {
    $('#main').classList.add('wide'); $('#lines').hidden = true; seq++; if (live) { live.remove(); live = null; }
    $('#words').innerHTML = `<h1>My questions</h1><p>Six of them. If my picks are right, just say “all yes”.</p><button type="button" class="big" id="yes">All yes</button> <span class="kept"></span>` + QS.map(ask).join('') + `<div class="ask"><h2>Anything else?</h2><textarea id="note" rows="3" placeholder="What’s off, what you’d change, or just tell Cal">${esc(keep.note)}</textarea></div><p class="small" style="margin-top:20px">Nothing here is on Blooby yet. The two tabs stay until you’ve seen the real thing and said yes. The drawings are from the practice Blooby. The coffee photo is Rachel Michetti’s, for Pikolo Espresso Bar, free to use.</p>`; $('#after').innerHTML = '';
  } else {
    $('#main').classList.remove('wide'); $('#lines').hidden = false;
    $('#words').innerHTML = `<h1>${esc(s.h)}</h1><p>${s.p}</p><div class="row">${lights}${s.again ? `<button type="button" class="quiet" id="again">${esc(s.again)}</button>` : ''}</div>`;
    $('#after').innerHTML = (s.q ? ask(s.q) + '<p class="kept" style="margin:10px 4px 0"></p>' : '') + `<div class="foot">${i ? '<button type="button" class="quiet" data-go="-1">Back</button>' : '<span></span>'}<button type="button" class="big" data-go="1">${i === N - 2 ? 'My questions' : 'Next: ' + esc(SCENES[i + 1].name)}</button></div>`;
    phone(s, options(s));
  }
  tell(); if (!keepPlace) scrollTo(0, 0);
}
const options = (s) => ({ always: s.id === 'photo' && said.last === 'b' ? 1 : 0, sam: s.id === 'unsigned' && said.hand === 'b' ? SAM.script : null });
function list() {
  const open = $('#all').getAttribute('aria-expanded') === 'true'; if (open) { const i = at; at = -1; return go(i, true); } $('#all').setAttribute('aria-expanded', 'true');
  $('#words').innerHTML = `<h1>Signed, on posts</h1><ul class="list">${SCENES.map((s, k) => `<li><button type="button" data-at="${k}" class="${k === at ? 'here' : ''}"><span>${k + 1}</span>${esc(s.name)}</button></li>`).join('')}</ul>`; $('#lines').hidden = true; $('#after').innerHTML = ''; seq++; if (live) { live.remove(); live = null; } scrollTo(0, 0);
}
function paint() { document.documentElement.classList.toggle('dark', dark); document.querySelectorAll('[data-dark]').forEach((b) => b.setAttribute('aria-pressed', String((b.dataset.dark === '1') === dark))); }
document.addEventListener('click', (e) => {
  const t = e.target.closest('button'); if (!t) return;
  if (t.id === 'back') go(at - 1); else if (t.id === 'next') go(at + 1); else if (t.id === 'all') list(); else if (t.dataset.go) go(at + +t.dataset.go); else if (t.dataset.at) { const i = +t.dataset.at; at = -1; go(i); }
  else if (t.dataset.dark) { const v = t.dataset.dark === '1'; if (v !== dark) { dark = v; paint(); local.write(); phone(SCENES[at], options(SCENES[at])); } }
  else if (t.id === 'again') phone(SCENES[at], { ...options(SCENES[at]), fresh: 1 });
  else if (t.id === 'yes') { QS.forEach((q) => { said[q.id] = 'a'; touched.add(q.id); put(q.id); }); local.write(); marks(); tell(); }
  else if (t.dataset.q) { const id = t.dataset.q, v = t.dataset.v, q = QS.find((x) => x.id === id); said[id] = said[id] === v ? '' : v; touched.add(id); local.write(); put(id); marks(); tell(); if (q.show && SCENES[at].q === SCENES.find((s) => s.q && s.q.id === id).q) phone(SCENES[at], options(SCENES[at])); }
});
document.addEventListener('input', (e) => { if (e.target.id !== 'note') return; keep.typed = true; keep.note = e.target.value; local.write(); clearTimeout(keep.t); keep.t = setTimeout(() => send('notes/all', { text: keep.note, at: new Date().toISOString() }), 700); });
document.addEventListener('keydown', (e) => { if (/^(TEXTAREA|INPUT)$/.test(e.target.tagName)) return; if (e.key === 'ArrowRight') go(at + 1); if (e.key === 'ArrowLeft') go(at - 1); });
addEventListener('hashchange', () => { const i = SCENES.findIndex((s) => s.id === location.hash.slice(1)); if (i >= 0) go(i); });
const fit = () => document.documentElement.style.setProperty('--fit', Math.min(1, innerWidth / 402).toFixed(4)); addEventListener('resize', fit); fit();
{ const was = local.read(), T = document.documentElement.getAttribute('data-theme'); said = was.said || {}; keep.note = was.note || ''; sig = was.sig || null; dark = was.dark != null ? !!was.dark : T ? T === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; paint(); }
const start = (d) => { const h = SCENES.findIndex((s) => s.id === location.hash.slice(1)); go(h >= 0 ? h : d && d.at >= 0 ? d.at : 0, true); };
if (window.claude && window.claude.hot) { window.claude.hot.snapshot && window.claude.hot.snapshot(() => ({ at })); if (window.claude.hot.ready) window.claude.hot.ready(start); else start(window.claude.hot.data || {}); } else start({});
store(); window.DECK = { go, SCENES, get at() { return at; }, get sig() { return sig; }, said };
}
