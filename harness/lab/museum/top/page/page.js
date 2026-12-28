/* Above the paper: four ways side by side, one size for the words, the whole Pad with the one that is picked, and a computer. */
let dark = false;
const DOCS = {}; SEVEN.forEach((d) => { DOCS[d.id] = { drawn: d.drawn }; });
const ME = { name: { s: SIGN.name.map((s) => s.map(([x, y]) => [x + 118, y - 30])), wide: 237 }, drawn: null, place: null };
{
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)], S = { look: 'one', size: 14, kind: 'tall', said: '' }, cuts = []; let phone = null, desk = null;

/* ---- The pick, kept in the page's store ---- */
const keep = { db: null, on: false, next: null };
async function send() { if (!keep.db || keep.on) return; keep.on = true; while (keep.next) { const d = keep.next; keep.next = null; let ok = false; for (let i = 0; i < 3 && !ok; i++) try { await keep.db.doc('top/pick').set(d); ok = true; } catch (e) { await new Promise((r) => setTimeout(r, 800)); } S.said = ok ? 'Saved' : 'Not saved yet. Tell me in the chat which one.'; } keep.on = false; marks(); }
function pick(look) { S.look = look; keep.next = { look, name: LOOKS[look].name, size: look === 'tabs' ? 14 : S.size, at: new Date().toISOString() }; S.said = keep.db ? 'Saving…' : 'Tell me in the chat which one.'; send(); marks(); use(); }
(async () => { try { for (let i = 0; i < 40 && !(window.claude && window.claude.use); i++) await new Promise((r) => setTimeout(r, 250)); const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (!db) return; keep.db = db; const d = await db.doc('top/pick').get(); if (d.exists && !keep.next && !S.said) { const v = d.data(); if (LOOKS[v.look]) { S.look = v.look; S.size = v.size || 14; S.said = 'Saved'; $('#size').value = S.size; size(); marks(); use(); } } send(); } catch (e) {} })();

/* ---- Side by side ---- */
$('#four').innerHTML = Object.entries(LOOKS).map(([k, l]) => `<section><div class="head_"><h3>${l.name}</h3>${k === 'one' ? '<span class="tag_">My pick</span>' : k === 'tabs' ? '<span class="tag_">Now</span>' : ''}<button type="button" class="this" data-pick="${k}">This one</button></div><div class="cut"><div class="in" data-look="${k}"></div></div><p class="small">${l.what}</p></section>`).join('');
function lay() {
  const th = dark ? 'dark' : 'light'; cuts.length = 0; $$('.in').forEach((e) => { e.innerHTML = `<div class="slab glow" style="top:0;height:95px;background-image:url(img/bg-${th}.webp)"></div><div class="slab head" style="top:0;height:70px;background-image:url(img/bar-${th}.webp)"></div><div class="leafy"></div><div class="tops-at" style="top:98px"></div>`; const t = new Tops(e.dataset.look, ['Pad', 'Bloob']); $('.tops-at', e).append(t.el); t.fit(); cuts.push(t); t.el.addEventListener('click', (v) => { const b = v.target.closest('[data-side]'); if (b) t.go(+b.dataset.side); }); });
}
/* ---- One size for the words ---- */
function size() { document.documentElement.style.setProperty('--s', S.size + 'px'); $('#sizenow').textContent = S.size; [...cuts, desk, phone && phone.tops].forEach((t) => t && t.fit()); if (S.said && S.look !== 'tabs') S.stale = true; nums(); }
let late = 0; $('#size').addEventListener('input', (e) => { S.size = +e.target.value; size(); if (S.said) { clearTimeout(late); late = setTimeout(() => pick(S.look), 700); } });

/* ---- In use ---- */
$('#which').innerHTML = [['two', 'Small words'], ['one', 'One tab'], ['pill', 'Switch'], ['tabs', 'Today']].map(([k, n]) => `<button type="button" data-look="${k}">${n}</button>`).join('');
function marks() { $$('[data-pick]').forEach((b) => { const on = !!S.said && S.look === b.dataset.pick; b.setAttribute('aria-pressed', on); b.textContent = on ? S.said.startsWith('Tell') || S.said.startsWith('Not') ? 'This one' : S.said : 'This one'; }); $$('#which button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.look === S.look)); $$('#kinds button').forEach((b) => b.setAttribute('aria-pressed', b.dataset.kind === S.kind)); $$('#themes button').forEach((b) => b.setAttribute('aria-pressed', (b.dataset.th === 'dark') === dark)); }
function use() {
  if (!phone) phone = new Phone($('#phone'), { look: S.look, kind: S.kind }); else { const said = phone.kind === S.kind ? phone.text : ''; Object.assign(phone, { look: S.look, kind: S.kind, text: said }); phone.build(); }
  const e = $('#desk'); e.style.backgroundImage = `url(img/desk-${dark ? 'dark' : 'light'}.webp)`; desk = new Tops(S.look, ['Pad', 'Bloob']); const at = $('.tops-at', e); at.textContent = ''; at.append(desk.el); desk.fit(); desk.el.onclick = (v) => { const b = v.target.closest('[data-side]'); if (b) desk.go(+b.dataset.side); };
}
$('#four').addEventListener('click', (e) => { const b = e.target.closest('[data-pick]'); if (b) pick(b.dataset.pick); }); $('#which').addEventListener('click', (e) => { const b = e.target.closest('button'); if (!b) return; if (S.said) pick(b.dataset.look); else { S.look = b.dataset.look; marks(); use(); } }); $('#kinds').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) { S.kind = b.dataset.kind; ME.place = null; marks(); use(); } });

/* ---- Sizes and contrast, as drawn ---- */
const lum = (h) => { const v = [1, 3, 5].map((i) => parseInt(h.slice(i, i + 2), 16) / 255).map((x) => x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]; }, ratio = (a, b) => { const [x, y] = [lum(a), lum(b)].sort((p, q) => q - p); return ((x + .05) / (y + .05)).toFixed(1); };
function nums() {
  const pg = dark ? '#0e1218' : '#f8f5fb', ink = dark ? '#eef1f6' : '#14171d', go = dark ? '#c1b2ff' : '#4c31c4', track = dark ? '#231d42' : '#ebe5fc', thumb = dark ? '#44378a' : '#cfc3fb', on = dark ? '#f1edff' : '#2a1a78';
  $('#nums').innerHTML = '<thead><tr><th></th><th>Size</th><th>The one you’re on</th><th>The other</th></tr></thead><tbody>' + [['Two small words', S.size, ratio(ink, pg), ratio(go, pg)], ['One tab', S.size, ratio('#1f1b2e', '#f6f2ea'), ratio(go, pg)], ['A small switch', S.size - .5, ratio(on, thumb), ratio(go, track)], ['Today’s tabs', 14, ratio('#1f1b2e', '#f6f2ea'), ratio('#4527c4', '#e2d9ff')], ['“Post” in the bar', 13, '', '']].map((r) => `<tr><th>${r[0]}</th>${r.slice(1).map((v) => `<td class="num">${v}</td>`).join('')}</tr>`).join('') + '</tbody>';
}
function fit() { const t = $('.cut'); $$('.cut').forEach((c) => c.style.setProperty('--fit', innerWidth < 860 ? Math.min(1.08, t.clientWidth / 402) : 1)); $('.try').style.setProperty('--fit', innerWidth < 860 ? Math.min(1.08, $('.try').clientWidth / 402) : 1); $('.deskat').style.setProperty('--fitd', Math.min(1, $('.deskat').clientWidth / 560)); }
function theme(d) { dark = d; document.documentElement.classList.toggle('dark', d); fit(); lay(); marks(); use(); nums(); }
$('#themes').addEventListener('click', (e) => { const b = e.target.closest('button'); if (b) theme(b.dataset.th === 'dark'); }); addEventListener('resize', fit); document.addEventListener('touchstart', () => {}, { passive: true });
theme(document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches);
window.MOCK = { S, get phone() { return phone; }, get desk() { return desk; }, cuts, pick, theme };      // (for the checks that press it)
}
