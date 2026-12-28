/* YES OR NO. Every idea so far, one at a time, each of them working, with a Yes and a No under it. An answer is kept the moment it is given. */
let dark = false;
const DOCS = {}; SEVEN.forEach((d) => { DOCS[d.id] = { drawn: d.drawn }; });
const ME = { name: { s: SIGN.name.map((s) => s.map(([x, y]) => [x + 118, y - 30])), wide: 237 }, drawn: null, place: null, low: 66 };      // (the drawing stands high on the paper here, where it can be seen under the words)
const IDEAS = [
  { id: 'pill', pic: 'pill', name: 'The pill', go: 'Push it across, or touch a word.', what: 'The wood’s gone. It’s the purple glass of your Home Screen icon now.' },
  { id: 'sheet', pic: 'sheet', name: 'The sheet behind', go: 'Touch Bloob, on the sheet behind.', what: 'Two sheets of paper. The one at the back is the other side, and it comes to the front when you touch it.', but: 'While you’re drawing, nothing says “Pad”.' },
  { id: 'folder', pic: 'folder', name: 'A real folder', go: 'Touch Bloob.', what: 'Your folder tab, made more like a folder. It stands at the corner, one with the paper’s edge, and you can see the other half behind it.', but: 'It’s the closest to what you have.' },
  { id: 'fold', pic: 'fold', name: 'The turned corner', go: 'Touch the corner.', what: 'A corner of the paper is folded over, with Bloob on its back. Touch it, and the whole sheet peels away. Nothing stands above the paper, so the paper’s a little bigger.', but: 'It sits in a corner of your drawing, so it would lie flat while your pen’s down.' },
  { id: 'cord', pic: 'cord', name: 'The lamp cord', go: 'Touch the tag, or pull it down.', what: 'A light comes on behind the paper and your drawing goes faint, so you can write right over it. Pull again, and it’s off.' },
  { id: 'hold', pic: 'hold', name: 'Pick up the letters', go: 'Touch Aa, beside the pen, down in the tools.', what: 'Nothing at all above the paper. What you’re holding says where you are: the pen draws, the letters write. And the paper’s a little bigger.', but: 'Shape already has a Text tool, for words inside the drawing, so there’d be two kinds of letters.' },
  { id: 'word', pic: 'word', name: 'One word that changes', go: 'Touch the word above the paper.', what: 'It says where you are, in handwriting. Touch it, and its own lines become the other word, the way your name works on a drawing.', but: 'You don’t see “Bloob” until you’ve touched it.' },
  { id: 'tabs', pic: 'tabs', name: 'Today’s folder tabs', go: 'Touch Bloob.', what: 'What’s in the Pad now.' }
];
{
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)], nap = (ms) => new Promise((ok) => setTimeout(ok, still ? Math.min(ms, 40) : ms)), N = IDEAS.length, by = (id) => IDEAS.findIndex((x) => x.id === id);
const card = $('#card'); let at = -1, live = null, on = 'house', busy = 0;

/* ---- What has been said, kept as it is said: in the page's own store, where Cal can read it, and on this phone beside it ---- */
const KEY = 'blooby-over', said = {}, touched = new Set(), keep = { note: '', db: null, state: 'wait', chain: {}, left: 0 };
const local = { read() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }, write() { try { localStorage.setItem(KEY, JSON.stringify({ said, note: keep.note, name: ME.own || null })); } catch (e) {} } };
const count = (v) => IDEAS.filter((x) => said[x.id] === v).length, left = () => N - count('yes') - count('no');
function tell() { const t = keep.state === 'lost' ? 'Kept on this phone' : keep.state === 'wait' ? '' : keep.left ? 'Saving…' : touched.size || Object.keys(said).length ? 'Saved' : ''; $$('.kept_').forEach((e) => { e.textContent = t; }); $$('.lost').forEach((e) => { e.hidden = keep.state !== 'lost'; }); }
function send(path, data) {      // one write at a time to each, and only the last thing said
  if (!keep.db) return; const c = keep.chain[path] = keep.chain[path] || { next: null, on: false }; c.next = data; if (c.on) return; c.on = true; keep.left++; tell();
  (async () => { while (c.next) { const d = c.next; c.next = null; let ok = false; for (let i = 0; i < 3 && !ok; i++) try { await keep.db.doc(path).set(d); ok = true; } catch (e) { if (e && (e.code === 'revoked' || e.code === 'not_granted' || e.code === 'invalid_argument')) break; await nap(700 + Math.random() * 600); } if (ok) { if (keep.state === 'lost') keep.state = 'on'; } else { keep.state = 'lost'; setTimeout(() => { if (!c.next && !c.on) send(path, d); }, 8000); } } c.on = false; keep.left--; tell(); })();
}
const put = (id) => { const x = IDEAS[by(id)]; send('answers/' + id, { say: said[id] || '', idea: x.name, number: x.n || '', ...(id === 'pill' ? { of: PILL.of, len: PILL.len } : {}), at: new Date().toISOString() }); };
function say(id, v) { said[id] = said[id] === v ? '' : v; touched.add(id); local.write(); put(id); marks(); tell(); }
async function open_() {
  const was = local.read(); Object.assign(said, was.said || {}); keep.note = was.note || '';
  const lost = () => { if (!keep.db) { keep.state = 'lost'; tell(); } }, wait = setTimeout(lost, 12000);
  try { for (let i = 0; i < 40 && !(window.claude && window.claude.use); i++) await nap(250); const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (!db) { clearTimeout(wait); return lost(); } keep.db = db; clearTimeout(wait); keep.state = 'on';
    const mine = { ...said }; db.collection('answers').onSnapshot((snap) => { let news = false; const there = new Set(); snap.docs.forEach((d) => { const v = d.data(); there.add(d.id); if (by(d.id) < 0 || touched.has(d.id) || (said[d.id] || '') === (v.say || '')) return; said[d.id] = v.say || ''; news = true; }); if (!snap.metadata.fromCache && !keep.met) { keep.met = true; for (const id in mine) if (mine[id] && !there.has(id) && by(id) >= 0) put(id); touched.forEach((id) => { if (!keep.chain['answers/' + id]) put(id); }); } if (news) { local.write(); marks(); const b = $('#start'); if (b) b.textContent = begin(); } tell(); }, () => { keep.state = 'lost'; tell(); });
    db.doc('notes/all').onSnapshot((d) => { const t = d.exists && d.data().text || ''; if (t && !keep.typed && t !== keep.note) { keep.note = t; const e = $('#note'); if (e && document.activeElement !== e) e.value = t; } }, () => {});
  } catch (e) { clearTimeout(wait); lost(); } tell();
}
const answers = () => ['yes', 'no', ''].map((v) => { const l = IDEAS.filter((x) => (said[x.id] || '') === v).map((x) => (x.n ? x.n + ' ' : '') + x.name); return l.length ? { yes: 'Yes: ', no: 'No: ', '': 'Not yet: ' }[v] + l.join(', ') : ''; }).filter(Boolean).join('\n') + (keep.note ? '\nAnd: ' + keep.note : '');

/* ---- The bar over it all ---- */
function marks() {
  const bar = $('#prog'); if (!bar.children.length) bar.innerHTML = IDEAS.map(() => '<i></i>').join(''); [...bar.children].forEach((e, i) => { e.className = (said[IDEAS[i].id] || '') + (i === at ? ' here' : ''); });
  $('#nth').textContent = at < 0 ? `${N} ideas` : at >= N ? `${N - left()} of ${N} answered` : `${at + 1} of ${N}`; $('#back').style.visibility = at < 0 ? 'hidden' : ''; $('#all').textContent = at >= N ? 'Close' : 'See all'; $('#all').style.visibility = at < 0 && left() === N ? 'hidden' : '';
  const x = IDEAS[at]; if (x) $$('#card [data-say]').forEach((b) => b.setAttribute('aria-pressed', said[x.id] === b.dataset.say)); $$('.row [data-say]').forEach((b) => b.setAttribute('aria-pressed', said[b.closest('.row').dataset.id] === b.dataset.say)); const s = $('#sum'); if (s) s.textContent = sums();
}
const sums = () => `${count('yes')} yes, ${count('no')} no` + (left() ? `, ${left()} to go.` : '.');
function turnTo(html, dir) { live = null; card.innerHTML = html; if (!still && dir) { card.style.animation = 'none'; void card.offsetWidth; card.style.animation = `${dir > 0 ? 'on' : 'off'} .24s ease`; } if (dir != null) scrollTo({ top: 0 }); }

/* ---- The first page, and the list ---- */
const begin = () => left() === N ? 'Start' : left() ? 'Go on' : 'See your answers';      // (what comes from the store changes a word here and a mark there: nothing is drawn again under a finger)
function intro(same) {
  at = -1; turnTo(`<h1>From Pad to Bloob</h1><p class="lead">Your pill’s first, where the bar says blooby. Then six other ways, each one a different idea. Today’s tabs are last, to compare.</p><p>They all work, in the whole Pad. Touch them, write something, come back. Then say yes or no.</p><div class="row_"><button type="button" class="big" id="start">${begin()}</button></div>`, same ? null : -1); $('#start').onclick = () => { const i = IDEAS.findIndex((x) => !said[x.id]); show(i < 0 ? N : i, 1); }; marks();
}
function list(same) {
  const back = at < N ? at : list.from; list.from = back; at = N; const done = !left();
  turnTo(`<h1>${done ? `That’s all ${N}` : 'Every idea'}</h1><p class="lead" id="sum"></p>${done ? '<p>Tell me in the chat that you’re done, and I’ll read them.</p>' : '<div class="row_"><button type="button" class="big" id="goon">Go on</button></div>'}
    ${['Above the paper'].map(() => `${IDEAS.map((x) => `<div class="row" data-id="${x.id}"><button type="button" class="open"><img src="img/kept-${x.pic}.webp" width="72" height="54" alt=""><span>${x.name}</span></button><button type="button" class="yn" data-say="yes" aria-label="${x.name}: yes">Yes</button><button type="button" class="yn" data-say="no" aria-label="${x.name}: no">No</button></div>`).join('')}`).join('')}
    <h2>Anything to add?</h2><textarea id="note" rows="3" aria-label="Anything to add?" placeholder="Something to change, or a new idea"></textarea><p class="small"><span class="kept_"></span></p>
    <p class="small lost" hidden>The page can’t reach its store right now, so your answers are only on this phone. Copy them and paste them in the chat.</p><div class="row_ lost" hidden><button type="button" class="quiet" id="copy">Copy my answers</button></div><textarea id="copied" rows="6" readonly hidden aria-label="Your answers"></textarea>`, same ? null : 1);
  $('#sum').textContent = sums(); const n = $('#note'); n.value = keep.note; let t = 0; n.addEventListener('input', () => { keep.typed = true; keep.note = n.value; local.write(); clearTimeout(t); t = setTimeout(() => send('notes/all', { text: keep.note, at: new Date().toISOString() }), 700); }); if ($('#goon')) $('#goon').onclick = () => show(IDEAS.findIndex((x) => !said[x.id]), 1);
  $('#copy').onclick = async () => { let ok = false; try { await navigator.clipboard.writeText(answers()); ok = true; } catch (e) {} if (ok) $('#copy').textContent = 'Copied'; else { const e = $('#copied'); e.hidden = false; e.value = answers(); e.focus(); e.select(); } }; marks(); tell();
}

/* ---- One idea ---- */
const S = { kind: 'tall' };
function show(i, dir) {
  if (i < 0) return intro(); if (i >= N) return list(); at = i; const x = IDEAS[i];
  turnTo(`<h1>${x.name}</h1><p class="lead">${x.go}</p><p>${x.what}</p>${x.but ? `<p class="small">${x.but}</p>` : ''}
    <div class="say" role="group" aria-label="${x.name}: yes or no"><button type="button" data-say="yes">Yes</button><button type="button" data-say="no">No</button></div><div class="bench full"></div>
    <div class="last"><button type="button" class="quiet" id="skip">${i === N - 1 ? 'See your answers' : 'Next'}</button><span class="small kept_"></span></div>`, dir);
  lay_(); $$('#card [data-say]').forEach((b) => { b.onclick = () => { const first = !said[x.id]; say(x.id, b.dataset.say); if (first && said[x.id]) { const id = busy = Math.random(); setTimeout(() => { if (busy === id && at === i) show(i + 1, 1); }, still ? 60 : 460); } }; }); $('#skip').onclick = () => show(i + 1, 1); marks(); tell();
}
function lay_() {
  const b = $('.bench', card); b.innerHTML = (IDEAS[at].id === 'pill' ? '<div class="bigger"><div class="alone"></div></div><div class="row_ above_"><div class="seg" id="made" role="group" aria-label="What the pill is made of"><button type="button" data-of="glass">Purple glass</button><button type="button" data-of="paper">Paper</button></div></div>' : '') + '<div class="fit"><div class="ph"></div></div><div class="row_"><div class="seg" id="kinds" role="group" aria-label="Which paper"><button type="button" data-kind="tall">Tall paper</button><button type="button" data-kind="wide">Wide paper</button><button type="button" data-kind="flip">Flip</button></div></div>' + (IDEAS[at].id === 'pill' ? '<div class="row_"><div class="seg" id="long" role="group" aria-label="How long the pill is"><button type="button" data-len="long">Long</button><button type="button" data-len="short">Short</button></div></div><p class="small under_">Long moves the settings button into the ⋯. While you’re drawing, the timer takes that side of the bar, as it does now.</p>' : '') + '<div class="row_"><button type="button" class="quiet" id="forme">Write it for me</button><button type="button" class="quiet" id="over">Start over</button></div>'; fit(); live = { tick() {} };
  const soon = still ? (f) => f() : (f) => requestAnimationFrame(() => setTimeout(f, 40)); soon(() => { if (b.isConnected && $('.ph', b)) build(b); });
}
function build(b) {
  fair($('.ph', b)); const p = new Phone($('.ph', b), { look: IDEAS[at].id, kind: S.kind }), kinds = () => $$('#kinds button').forEach((e) => e.setAttribute('aria-pressed', e.dataset.kind === S.kind)); live = { tick() {}, phone: p }; kinds();
  if ($('#made')) {
    const big = () => { const e = $('.alone'), was = e.pill && e.pill.p.side; e.innerHTML = ''; const f = e.cloneNode(false); e.replaceWith(f); const len = PILL.len; PILL.len = 'long'; f.pill = new PillAlone(f); PILL.len = len; if (was) { f.pill.p.side = 1; f.pill.q = 1; f.pill.stand(1); } }, m = () => { $$('#made button').forEach((e) => e.setAttribute('aria-pressed', e.dataset.of === PILL.of)); $$('#long button').forEach((e) => e.setAttribute('aria-pressed', e.dataset.len === PILL.len)); }, set = (k, v) => { if (PILL[k] === v) return; PILL[k] = v; if (k === 'of') big(); p.build(); m(); if (said.pill) put('pill'); };
    big(); m(); $('#made').onclick = (e) => { const k = e.target.closest('button'); if (k) set('of', k.dataset.of); }; $('#long').onclick = (e) => { const k = e.target.closest('button'); if (k) set('len', k.dataset.len); };
  }
  $('#kinds').onclick = (e) => { const k = e.target.closest('button'); if (!k) return; S.kind = p.kind = k.dataset.kind; p.text = ''; ME.place = null; p.el.classList.remove('is-hold'); p.build(); kinds(); }; $('#forme').onclick = () => { const r = $('.ph', b).getBoundingClientRect(); scrollTo({ top: r.top + scrollY - 8, behavior: still ? 'auto' : 'smooth' }); p.perform(); }; $('#over').onclick = () => { p.text = ''; ME.place = null; p.build(); };
}
const fit = () => $$('.fit').forEach((t) => t.style.setProperty('--fit', innerWidth < 760 ? Math.min(1.08, t.clientWidth / 402) : 1));

/* A word of a hundred px beside a box of a hundred: whatever still makes the pictured phone's words larger is taken off again. */
function fair(el) { const w = document.createElement('div'); w.style.cssText = 'position:absolute;visibility:hidden;left:0;top:0'; w.innerHTML = '<div style="height:100px;width:1px"></div><div style="font:100px/100px system-ui;white-space:nowrap">H</div>'; el.append(w); const [a, b] = [...w.children].map((x) => x.getBoundingClientRect().height); w.remove(); const t = b / a; document.documentElement.style.setProperty('--tz', t > .5 && Math.abs(t - 1) > .02 ? (1 / t).toFixed(4) : 1); }
/* ---- Getting about ---- */
$('#back').onclick = () => { if (at >= N) return show(list.from == null || list.from >= N ? N - 1 : list.from, -1); show(at - 1, -1); };
$('#all').onclick = () => { if (at >= N) { const f = list.from; return f == null || f < 0 ? intro() : show(f, -1); } list(); };
card.addEventListener('click', (e) => { const r = e.target.closest('.row'); if (!r) return; const b = e.target.closest('button'); if (!b) return; if (b.dataset.say) say(r.dataset.id, b.dataset.say); else show(by(r.dataset.id), 1); });
addEventListener('keydown', (e) => { if (e.metaKey || e.ctrlKey || e.altKey || /TEXTAREA|INPUT/.test(e.target.tagName) || live && live.phone && live.phone.typing && live.phone.hot) return; const x = IDEAS[at], k = e.key.toLowerCase(); if (x && (k === 'y' || k === 'n')) $(`#card .say [data-say="${k === 'y' ? 'yes' : 'no'}"]`).click(); else if (e.key === 'ArrowRight' && at >= 0 && at < N) show(at + 1, 1); else if (e.key === 'ArrowLeft' && at >= 0) $('#back').click(); });
const night = () => document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; function theme() { const d = night(); if (d === dark && theme.done) return; theme.done = true; dark = d; document.documentElement.classList.toggle('dark', d); if (at >= 0 && at < N) lay_(); }
new MutationObserver(theme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }); matchMedia('(prefers-color-scheme: dark)').addEventListener('change', theme); let wide = innerWidth; addEventListener('resize', () => { fit(); if (innerWidth !== wide) { wide = innerWidth; if (at >= 0 && at < N && Math.abs(innerWidth - wide) > 400) lay_(); } }); document.addEventListener('touchstart', () => {}, { passive: true });
let was = 0; requestAnimationFrame(function tick(t) { const d = Math.min(100, t - (was || t)); was = t; if (live && live.tick && !document.hidden) live.tick(d); requestAnimationFrame(tick); });
theme(); setTimeout(() => ['bar', 'bg', 'dock0', 'dock1', 'keys', 'strip', 'flipdock', 'barl'].forEach((n) => { new Image().src = `img/${n}-${dark ? 'dark' : 'light'}.webp`; }), 900); open_(); const start = (d) => { if (d && d.at >= 0) show(Math.min(N, d.at)); else intro(true); tell(); };
if (window.claude && window.claude.hot) { window.claude.hot.snapshot && window.claude.hot.snapshot(() => ({ at })); if (window.claude.hot.ready) window.claude.hot.ready(start); else start(window.claude.hot.data || {}); } else start({});
window.MOCK = { show, get at() { return at; }, get live() { return live; }, said, keep, ME, IDEAS };      // (for the checks that press it)
}
