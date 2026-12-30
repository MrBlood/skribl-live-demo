/* HIS LIGHT, AND HIS SHOES: what the note on the first round asked for, one at a time, each of them moving, with a Yes and a No under it. An answer is kept the moment it is given. */
{
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)], rest = (ms) => new Promise((ok) => setTimeout(ok, ms)), N = IDEAS.length, by = (id) => IDEAS.findIndex((x) => x.id === id);
const card = $('#card'); let at = -1, live = null, busy = 0, dark = false;

/* ---- What has been said, kept as it is said: in the page's own store, where Cal can read it, and on this phone beside it ---- */
const KEY = 'blooby-turns-up-2', said = {}, touched = new Set(), keep = { note: '', db: null, state: 'wait', chain: {}, left: 0 };
const local = { read() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }, write() { try { localStorage.setItem(KEY, JSON.stringify({ said, note: keep.note })); } catch (e) {} } };
const count = (v) => IDEAS.filter((x) => said[x.id] === v).length, left = () => N - count('yes') - count('no');
function tell() { const t = keep.state === 'lost' ? 'Kept on this phone' : keep.state === 'wait' ? '' : keep.left ? 'Saving…' : touched.size || Object.keys(said).length ? 'Saved' : ''; $$('.kept_').forEach((e) => { e.textContent = t; }); $$('.lost').forEach((e) => { e.hidden = keep.state !== 'lost'; }); }
function send(path, data) {      // one write at a time to each, and only the last thing said
  if (!keep.db) return; const c = keep.chain[path] = keep.chain[path] || { next: null, on: false }; c.next = data; if (c.on) return; c.on = true; keep.left++; tell();
  (async () => { while (c.next) { const d = c.next; c.next = null; let ok = false; for (let i = 0; i < 3 && !ok; i++) try { await keep.db.doc(path).set(d); ok = true; } catch (e) { if (e && (e.code === 'revoked' || e.code === 'not_granted' || e.code === 'invalid_argument')) break; await rest(700 + Math.random() * 600); } if (ok) { if (keep.state === 'lost') keep.state = 'on'; } else { keep.state = 'lost'; setTimeout(() => { if (!c.next && !c.on) send(path, d); }, 8000); } } c.on = false; keep.left--; tell(); })();
}
const put = (id) => { const x = IDEAS[by(id)]; send('answers/' + id, { say: said[id] || '', idea: x.name, number: by(id) + 1, at: new Date().toISOString() }); };
function say(id, v) { said[id] = said[id] === v ? '' : v; touched.add(id); local.write(); put(id); marks(); tell(); }
async function open_() {
  const was = local.read(); Object.assign(said, was.said || {}); keep.note = was.note || '';
  const lost = () => { if (!keep.db) { keep.state = 'lost'; tell(); } }, wait = setTimeout(lost, 12000);
  try { for (let i = 0; i < 40 && !(window.claude && window.claude.use); i++) await rest(250); const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (!db) { clearTimeout(wait); return lost(); } keep.db = db; clearTimeout(wait); keep.state = 'on';
    const mine = { ...said }; db.collection('answers').onSnapshot((snap) => { let news = false; const there = new Set(); snap.docs.forEach((d) => { const v = d.data(); there.add(d.id); if (by(d.id) < 0 || touched.has(d.id) || (said[d.id] || '') === (v.say || '')) return; said[d.id] = v.say || ''; news = true; }); if (!snap.metadata.fromCache && !keep.met) { keep.met = true; for (const id in mine) if (mine[id] && !there.has(id) && by(id) >= 0) put(id); touched.forEach((id) => { if (!keep.chain['answers/' + id]) put(id); }); } if (news) { local.write(); marks(); const b = $('#start'); if (b) b.textContent = begin(); } tell(); }, () => { keep.state = 'lost'; tell(); });
    db.doc('notes/all').onSnapshot((d) => { const t = d.exists && d.data().text || ''; if (t && !keep.typed && t !== keep.note) { keep.note = t; const e = $('#note'); if (e && document.activeElement !== e) e.value = t; } }, () => {});
  } catch (e) { clearTimeout(wait); lost(); } tell();
}
const answers = () => ['yes', 'no', ''].map((v) => { const l = IDEAS.filter((x) => (said[x.id] || '') === v).map((x) => x.name); return l.length ? { yes: 'Yes: ', no: 'No: ', '': 'Not yet: ' }[v] + l.join(', ') : ''; }).filter(Boolean).join('\n') + (keep.note ? '\nAnd: ' + keep.note : '');

/* ---- The bar over it all ---- */
function marks() {
  const bar = $('#prog'); if (!bar.children.length) bar.innerHTML = IDEAS.map(() => '<i></i>').join(''); [...bar.children].forEach((e, i) => { e.className = (said[IDEAS[i].id] || '') + (i === at ? ' here' : ''); });
  $('#nth').textContent = at < 0 ? `${N} to look at` : at >= N ? `${N - left()} of ${N} answered` : `${at + 1} of ${N}`; $('#back').style.visibility = at < 0 ? 'hidden' : ''; $('#all').textContent = at >= N ? 'Close' : 'See all'; $('#all').style.visibility = at < 0 && left() === N ? 'hidden' : '';
  const x = IDEAS[at]; if (x) $$('#card [data-say]').forEach((b) => b.setAttribute('aria-pressed', said[x.id] === b.dataset.say)); $$('.row [data-say]').forEach((b) => b.setAttribute('aria-pressed', said[b.closest('.row').dataset.id] === b.dataset.say)); const s = $('#sum'); if (s) s.textContent = sums();
}
const sums = () => `${count('yes')} yes, ${count('no')} no` + (left() ? `, ${left()} to go.` : '.');
function off() { if (live) { live.end(); live = null; } }
function turnTo(html, dir) { off(); card.innerHTML = html; if (!still && dir) { card.style.animation = 'none'; void card.offsetWidth; card.style.animation = `${dir > 0 ? 'on' : 'off'} .24s ease`; } if (dir != null) scrollTo({ top: 0 }); }

/* ---- The first page, and the list ---- */
const begin = () => left() === N ? 'Start' : left() ? 'Go on' : 'See your answers';
function intro(same) {
  at = -1; turnTo(`<h1>His light, and his shoes</h1><p class="lead">You said yes to six. These are the changes from your note: his shoes as he was first drawn, a light behind him in the dark, no legs, no shake, and a happy blink.</p>
    <div class="bench full" id="hello"></div><p>Three lights first. Say yes to the one you like, and no to the others. Then the two that changed.</p>
    <div class="row_"><button type="button" class="big" id="start">${begin()}</button></div>`, same ? null : -1);
  live = scene($('#hello'), HELLO); $('#start').onclick = () => { const i = IDEAS.findIndex((x) => !said[x.id]); show(i < 0 ? N : i, 1); }; marks();
}
function list(same) {
  const back = at < N ? at : list.from; list.from = back; at = N; const done = !left();
  turnTo(`<h1>${done ? 'That’s all five' : 'All five'}</h1><p class="lead" id="sum"></p>${done ? '<p>Tell me in the chat that you’re done, and I’ll read them.</p>' : '<div class="row_"><button type="button" class="big" id="goon">Go on</button></div>'}
    ${IDEAS.map((x) => `<div class="row" data-id="${x.id}"><button type="button" class="open"><img src="kept/${x.id}.webp" width="72" height="72" alt=""><span>${x.name}</span></button><button type="button" class="yn" data-say="yes" aria-label="${x.name}: yes">Yes</button><button type="button" class="yn" data-say="no" aria-label="${x.name}: no">No</button></div>`).join('')}
    <h2>Anything to add?</h2><textarea id="note" rows="3" aria-label="Anything to add?" placeholder="Something to change"></textarea><p class="small"><span class="kept_"></span></p>
    <p class="small lost" hidden>The page can’t reach its store right now, so your answers are only on this phone. Copy them and paste them in the chat.</p><div class="row_ lost" hidden><button type="button" class="quiet" id="copy">Copy my answers</button></div><textarea id="copied" rows="6" readonly hidden aria-label="Your answers"></textarea>`, same ? null : 1);
  $('#sum').textContent = sums(); const n = $('#note'); n.value = keep.note; let t = 0; n.addEventListener('input', () => { keep.typed = true; keep.note = n.value; local.write(); clearTimeout(t); t = setTimeout(() => send('notes/all', { text: keep.note, at: new Date().toISOString() }), 700); }); if ($('#goon')) $('#goon').onclick = () => show(IDEAS.findIndex((x) => !said[x.id]), 1);
  $('#copy').onclick = async () => { let ok = false; try { await navigator.clipboard.writeText(answers()); ok = true; } catch (e) {} if (ok) $('#copy').textContent = 'Copied'; else { const e = $('#copied'); e.hidden = false; e.value = answers(); e.focus(); e.select(); } }; marks(); tell();
}

/* ---- One idea ---- */
function show(i, dir) {
  if (i < 0) return intro(); if (i >= N) return list(); at = i; const x = IDEAS[i];
  turnTo(`<h1>${x.name}${x.pick ? ' <span class="tag">My pick</span>' : ''}</h1><p class="lead">${x.what}</p><div class="bench full"></div><div class="chips" role="group" aria-label="See it somewhere else">${x.chips.map(([k, n]) => `<button type="button" data-chip="${k}">${n}</button>`).join('')}</div>
    <div class="say" role="group" aria-label="${x.name}: yes or no"><button type="button" data-say="yes">Yes</button><button type="button" data-say="no">No</button></div>${x.but ? `<p class="small">${x.but}</p>` : ''}<div class="last"><button type="button" class="quiet" id="skip">${i === N - 1 ? 'See your answers' : 'Next'}</button><span class="small kept_"></span></div>`, dir);
  const put_ = (c) => { off(); $('.bench', card).textContent = ''; live = scene($('.bench', card), x, c); $$('[data-chip]', card).forEach((b) => b.setAttribute('aria-pressed', b.dataset.chip === c)); }; $$('[data-chip]', card).forEach((b) => { b.onclick = () => put_(b.dataset.chip); }); put_(x.first ? x.first(dark) : x.chips[0][0]); $$('#card [data-say]').forEach((b) => { b.onclick = () => { const first = !said[x.id]; say(x.id, b.dataset.say); if (first && said[x.id]) { const id = busy = Math.random(); setTimeout(() => { if (busy === id && at === i) show(i + 1, 1); }, still ? 60 : 460); } }; }); $('#skip').onclick = () => show(i + 1, 1); marks(); tell();
}
function scene(host, x, c) {
  const s = new Stage(host, x.screen(c), x.dim ? x.dim(dark, c) : dark), fit = () => { const w = host.clientWidth, k = innerWidth < 760 ? w / 402 : 1; s.box.style.transform = `scale(${k})`; host.style.height = s.H * k + 'px'; host.style.setProperty('--k', k); }; s.fit = fit; fit();
  const go = x.play(s, dark, c); s.again = () => s.play(go); s.box.classList.add('can'); s.box.setAttribute('role', 'button'); s.box.tabIndex = 0; s.box.setAttribute('aria-label', 'See it again'); if (!x.own) { s.box.onclick = s.again; s.box.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); s.again(); } }; }
  Promise.all([...s.box.querySelectorAll('img')].map((i) => i.decode().catch(() => {}))).then(() => s.play(go)); return s;
}

/* ---- Getting about ---- */
$('#back').onclick = () => { if (at >= N) return show(list.from == null || list.from >= N ? N - 1 : list.from, -1); show(at - 1, -1); };
$('#all').onclick = () => { if (at >= N) { const f = list.from; return f == null || f < 0 ? intro() : show(f, -1); } list(); };
card.addEventListener('click', (e) => { const r = e.target.closest('.row'); if (!r) return; const b = e.target.closest('button'); if (!b) return; if (b.dataset.say) say(r.dataset.id, b.dataset.say); else show(by(r.dataset.id), 1); });
addEventListener('keydown', (e) => { if (e.metaKey || e.ctrlKey || e.altKey || /TEXTAREA|INPUT/.test(e.target.tagName)) return; const x = IDEAS[at], k = e.key.toLowerCase(); if (x && (k === 'y' || k === 'n')) $(`#card .say [data-say="${k === 'y' ? 'yes' : 'no'}"]`).click(); else if (e.key === 'ArrowRight' && at >= 0 && at < N) show(at + 1, 1); else if (e.key === 'ArrowLeft' && at >= 0) $('#back').click(); });
const night = () => document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
function theme() { const d = night(); if (d === dark && theme.done) return; theme.done = true; dark = d; document.documentElement.classList.toggle('dark', d); if (at >= 0 && at < N) show(at); else if (at < 0 && theme.up) intro(true); else if (at >= N) list(true); }
new MutationObserver(theme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }); matchMedia('(prefers-color-scheme: dark)').addEventListener('change', theme); addEventListener('resize', () => { if (live && live.fit) live.fit(); }); document.addEventListener('touchstart', () => {}, { passive: true });
let was = 0; requestAnimationFrame(function tick(t) { const d = Math.min(50, t - (was || t)); was = t; if (live && !document.hidden) live.tick(d); requestAnimationFrame(tick); });
theme(); open_(); const start = (d) => { theme.up = true; if (d && d.at >= 0) show(Math.min(N, d.at)); else intro(true); tell(); };
if (window.claude && window.claude.hot) { window.claude.hot.snapshot && window.claude.hot.snapshot(() => ({ at })); if (window.claude.hot.ready) window.claude.hot.ready(start); else start(window.claude.hot.data || {}); } else start({});
window.MOCK = { show, get at() { return at; }, get live() { return live; }, said, keep, IDEAS };      // (for the checks that press it)
}
