/* YES OR NO. Every idea so far, one at a time, each of them working, with a Yes and a No under it. An answer is kept the moment it is given. */
let dark = false;
const DOCS = {}; SEVEN.forEach((d) => { DOCS[d.id] = { id: d.id, title: d.title, who: d.who, W: d.W, H: d.H, ground: PAPER, drawn: d.drawn, words: d.words, ink: d.ink, text: d.rows.join(' '), base: d.base, wide: d.wide, cap: d.cap, pitch: d.base.length > 1 ? d.base[1] - d.base[0] : d.cap * 1.7, left: 66, name: { s: d.name, wide: d.nameWide, slant: { Theo: -.05, Sam: -.1, Leo: -.07 }[d.who] }, way: 'ink' }; });
DOCS.house = { id: 'house', title: 'A house on a hill, a tree and a small sun', who: 'You', W: 816, H: 612, ground: PAPER, drawn: DRAWN, words: WRITTEN, ink: '#1f1b2e', text: 'Turn left where the moss begins. The door is never locked. She hears you on the path and puts the kettle on.', base: LINES.map((l) => l.y), wide: LINES.map((l) => l.wide), cap: 37, pitch: LINES[1].y - LINES[0].y, left: LINES[0].x, way: 'ink', night: { '#ff6f91': [251, 244, 255] } };
{ const t = "Hello. I've been waving since Tuesday. Wave back?", w = HAND.write(t, { rows: ['Hello.', "I've been waving", 'since Tuesday.', 'Wave back?'], hand: 'skribl', cap: 38, pitch: 1.75, weight: 4.6, ink: '#1f1b2e', left: 66, top: 210, W: 816 }); DOCS.blooby = { id: 'blooby', title: 'Blooby, waving', who: 'You', W: 816, H: 612, ground: PAPER, drawn: WAVE[0], pages: WAVE, fps: 10, ...w, text: t, ink: '#1f1b2e', way: 'ink' }; }
const JUNO = { s: SIGN.name.map((s) => s.map(([x, y]) => [x + 118, y - 30])), wide: 237 }, ME = { name: JUNO, drawn: null, place: null };

const NAME = 'Touch your name, or slide a finger across.', IDEAS = [
  { id: 'sign', n: 9, pic: 'sign', g: 0, name: 'The signature', way: 'ink', go: NAME, what: 'The drawing’s own lines become its words, and go back again. This is how people would read a Bloob on a post.', but: 'A photo has no lines to lift, so it would fade.' },
  { id: 'words', n: 8, pic: 'words', g: 0, name: 'Two words in the Pad', phone: true, go: 'Touch Bloob and type something. Touch the ✓, and then your name.', what: 'Pad and Bloob sit at the top in place of the tabs. Your name signs itself, and you can slide it anywhere on the paper. Flip gets the same.' },
  { id: 'first', pic: 'first', g: 0, name: 'The first time', meet: true, go: 'Just watch. It shows itself, once.', what: 'The first signed drawing anybody ever meets does this by itself, so nobody has to be told.' },
  { id: 'night', n: 14, pic: 'night', g: 1, name: 'Evening', way: 'evening', go: NAME, what: 'The sky goes through its colours, the drawing becomes a silhouette, and the words come out as stars do.', but: 'The words are always starlight, whatever ink they were in.' },
  { id: 'tide', n: 16, pic: 'tide', g: 1, name: 'The tide', way: 'tide', go: NAME, what: 'The water comes in over the drawing, and goes out from your words.' },
  { id: 'water', n: 15, pic: 'water', g: 1, name: 'Still water', way: 'water', go: NAME, what: 'Rings go out from your name. When the water’s calm again, it’s your words.' },
  { id: 'wind', n: 18, pic: 'wind', g: 1, name: 'The wind', way: 'wind', go: NAME, what: 'The lines let go, stream across, and settle as words.', but: 'It’s the signature’s own ink, moving another way.' },
  { id: 'flip', n: 17, pic: 'flip', g: 1, name: 'The flipbook', way: 'flip', go: NAME, what: 'The lines change a page at a time, each page drawn again by hand.', but: 'It’s the signature’s own idea, the way Flip would do it.' },
  { id: 'wash', n: 13, pic: 'wash', g: 1, name: 'The wash', way: 'wash', go: NAME, what: 'One brushstroke after another, and the words come up light in the paint.', but: 'The words are always white, whatever ink they were in.' },
  { id: 'pen', n: 11, pic: 'pen', g: 1, name: 'The pen', way: 'pen', go: NAME, what: 'The pen leaves your name, crosses the paper, and writes the words over the drawing.', but: 'It’s the slowest of them.' },
  { id: 'violet', n: 3, pic: 'violet', g: 1, name: 'The violet light', way: 'violet', go: 'Touch your name. Or hold it, and move the light over the drawing.', what: 'A museum’s violet lamp, which shows writing the eye can’t see.', but: 'The words glow white, whatever ink they were in.' },
  { id: 'leaf', n: 2, pic: 'leaf', g: 1, name: 'The leaf', way: 'leaf', go: NAME, what: 'A thin leaf of tissue falls over the drawing, as in fine old books, and the words are written on it.' },
  { id: 'lamp', pic: 'lamp', g: 1, name: 'The lamp', way: 'lamp', go: NAME, what: 'Light comes from behind the paper. The drawing goes faint, and the words write themselves over it.' },
  { id: 'scroll', pic: 'scroll', g: 2, name: 'The scroll', old: 'ONE', way: 'scroll', go: 'Touch Bloob, or pull the silk.', what: 'The drawing and its words are one long paper, rolled in silk.' },
  { id: 'panel', pic: 'panel', g: 2, name: 'The small picture', old: 'ONE', way: 'panel', go: 'Touch the line under the drawing. Touch the small picture to come back.', what: 'Your first line hangs under the drawing, so people meet the words before they touch anything.', but: 'A post stands a little taller.' },
  { id: 'label', n: 1, pic: 'label', g: 2, name: 'The label', old: 'TWO', way: 'label', go: 'Touch the small card.', what: 'A card under the drawing, the way a museum sets words beside a painting.', but: 'A post stands a little taller.' },
  { id: 'opera', n: 4, pic: 'opera', g: 2, name: 'The opera line', old: 'TWO', way: 'opera', go: 'Watch it draw, then touch the line.', what: 'Your words go by under the drawing while it draws itself, as they do over the stage at the opera.', but: 'A post stands a little taller.' },
  { id: 'seal', n: 5, pic: 'seal', g: 2, name: 'The seal', old: 'TWO', way: 'seal', go: 'Touch the seal in the corner.', what: 'The words are written small, in the picture’s own sky, beside your initial.', but: 'It suits short ones. On a phone the words come out small.' },
  { id: 'note', n: 6, pic: 'note', g: 2, name: 'The note', old: 'TWO', way: 'note', go: 'Touch Bloob, on the folded note.', what: 'A note tucked behind the drawing slides out and unfolds.' },
  { id: 'panels', n: 7, pic: 'panels', g: 2, name: 'Two panels', old: 'TWO', way: 'panels', go: 'Touch Bloob, or slide a finger across.', what: 'One piece with a fold in it, like a painted screen.', but: 'The drawing is 4% smaller.' },
  { id: 'door', n: 10, pic: 'door', g: 2, name: 'The door', old: 'THREE', way: 'door', go: 'Touch the door of the house. Touch anywhere to step back out.', what: 'The words live inside the drawing, wherever you hide them.', but: 'Every drawing would open in a different place, so people would have to look for it.' },
  { id: 'walk', n: 12, pic: 'walk', g: 2, name: 'The walk', old: 'THREE', way: 'walk', go: 'Touch the end of the ground, or pull the paper along.', what: 'The ground doesn’t stop at the paper’s edge. It leads you on, up into the first letter.', but: 'It needs a line that reaches the edge.' }
], GROUPS = ['The way in', 'Opens from your name', 'Opens its own way, without a name'], SETS = { ONE, TWO, THREE };

{
const $ = (q, r) => (r || document).querySelector(q), $$ = (q, r) => [...(r || document).querySelectorAll(q)], nap = (ms) => new Promise((ok) => setTimeout(ok, still ? Math.min(ms, 40) : ms)), N = IDEAS.length, by = (id) => IDEAS.findIndex((x) => x.id === id);
const card = $('#card'); let at = -1, live = null, on = 'house', busy = 0;

/* ---- What has been said, kept as it is said: in the page's own store, where Cal can read it, and on this phone beside it ---- */
const KEY = 'blooby-yes-no', said = {}, touched = new Set(), keep = { note: '', db: null, state: 'wait', chain: {}, left: 0 };
const local = { read() { try { return JSON.parse(localStorage.getItem(KEY)) || {}; } catch (e) { return {}; } }, write() { try { localStorage.setItem(KEY, JSON.stringify({ said, note: keep.note, name: ME.own || null })); } catch (e) {} } };
const count = (v) => IDEAS.filter((x) => said[x.id] === v).length, left = () => N - count('yes') - count('no');
function tell() { const t = keep.state === 'lost' ? 'Kept on this phone' : keep.state === 'wait' ? '' : keep.left ? 'Saving…' : touched.size || Object.keys(said).length ? 'Saved' : ''; $$('.kept_').forEach((e) => { e.textContent = t; }); $$('.lost').forEach((e) => { e.hidden = keep.state !== 'lost'; }); }
function send(path, data) {      // one write at a time to each, and only the last thing said
  if (!keep.db) return; const c = keep.chain[path] = keep.chain[path] || { next: null, on: false }; c.next = data; if (c.on) return; c.on = true; keep.left++; tell();
  (async () => { while (c.next) { const d = c.next; c.next = null; let ok = false; for (let i = 0; i < 3 && !ok; i++) try { await keep.db.doc(path).set(d); ok = true; } catch (e) { if (e && (e.code === 'revoked' || e.code === 'not_granted' || e.code === 'invalid_argument')) break; await nap(700 + Math.random() * 600); } if (ok) { if (keep.state === 'lost') keep.state = 'on'; } else { keep.state = 'lost'; setTimeout(() => { if (!c.next && !c.on) send(path, d); }, 8000); } } c.on = false; keep.left--; tell(); })();
}
const put = (id) => { const x = IDEAS[by(id)]; send('answers/' + id, { say: said[id] || '', idea: x.name, number: x.n || '', at: new Date().toISOString() }); };
function say(id, v) { said[id] = said[id] === v ? '' : v; touched.add(id); local.write(); put(id); marks(); tell(); }
async function open_() {
  const was = local.read(); Object.assign(said, was.said || {}); keep.note = was.note || ''; if (was.name) { ME.own = was.name; ME.name = asName(was.name, 11); }
  const lost = () => { if (!keep.db) { keep.state = 'lost'; tell(); } }, wait = setTimeout(lost, 12000);
  try { for (let i = 0; i < 40 && !(window.claude && window.claude.use); i++) await nap(250); const db = window.claude && window.claude.use ? await window.claude.use('db') : null; if (!db) { clearTimeout(wait); return lost(); } keep.db = db; clearTimeout(wait); keep.state = 'on';
    const mine = { ...said }; db.collection('answers').onSnapshot((snap) => { let news = false; const there = new Set(); snap.docs.forEach((d) => { const v = d.data(); there.add(d.id); if (by(d.id) < 0 || touched.has(d.id) || (said[d.id] || '') === (v.say || '')) return; said[d.id] = v.say || ''; news = true; }); if (!snap.metadata.fromCache && !keep.met) { keep.met = true; for (const id in mine) if (mine[id] && !there.has(id) && by(id) >= 0) put(id); touched.forEach((id) => { if (!keep.chain['answers/' + id]) put(id); }); } if (news) { local.write(); marks(); const b = $('#start'); if (b) b.textContent = begin(); } tell(); }, () => { keep.state = 'lost'; tell(); });
    db.doc('notes/all').onSnapshot((d) => { const t = d.exists && d.data().text || ''; if (t && !keep.typed && t !== keep.note) { keep.note = t; const e = $('#note'); if (e && document.activeElement !== e) e.value = t; } }, () => {});
  } catch (e) { clearTimeout(wait); lost(); } tell();
}
const answers = () => ['yes', 'no', ''].map((v) => { const l = IDEAS.filter((x) => (said[x.id] || '') === v).map((x) => (x.n ? x.n + ' ' : '') + x.name); return l.length ? { yes: 'Yes: ', no: 'No: ', '': 'Not yet: ' }[v] + l.join(', ') : ''; }).filter(Boolean).join('\n') + (keep.note ? '\nAnd: ' + keep.note : '');

/* ---- A finger's own ink, and what was signed, at the size a name is ---- */
function inker(cv, W, H, o) {
  const S = o.S || []; let id = null, cur = null, x = 0, y = 0, w = 0, t = 0, far = 0; cv.width = Math.round(cv.offsetWidth * DPR); cv.height = Math.round(cv.offsetHeight * DPR); cv.base = W; const c = cv.getContext('2d'), k = cv.width / W, all = () => paintSide(cv, S.map((s, i) => [s[0], s[1].map((v, j) => j % 4 === 3 ? i + 1 : v)]), Infinity, null, 0); if (S.length) all();
  const spot = (e) => { const r = cv.getBoundingClientRect(); return [(e.clientX - r.left) / r.width * W, (e.clientY - r.top) / r.height * H]; };
  const add = (e) => { const [nx, ny] = spot(e), px = x, py = y, d = Math.hypot(nx - x, ny - y); if (d < 2.4) return; const dt = Math.max(1, e.timeStamp - t); x += (nx - x) * .62; y += (ny - y) * .62; far += Math.hypot(x - px, y - py); w += (o.w * Math.max(.56, Math.min(1.24, 1.3 - d / dt * .13)) * Math.min(1, .5 + far / 60) - w) * .3; t = e.timeStamp; cur[1].push(+x.toFixed(1), +y.toFixed(1), +w.toFixed(2), 1); c.setTransform(k, 0, 0, k, 0, 0); c.lineCap = 'round'; c.strokeStyle = cur[0]; c.lineWidth = w; c.beginPath(); c.moveTo(px, py); c.lineTo(x, y); c.stroke(); };
  cv.addEventListener('pointerdown', (e) => { if (id !== null) return; e.preventDefault(); id = e.pointerId; try { cv.setPointerCapture(id); } catch (z) {} [x, y] = spot(e); w = o.w * .62; far = 0; t = e.timeStamp; cur = [o.ink, [+x.toFixed(1), +y.toFixed(1), w, 1]]; S.push(cur); o.start(); });
  cv.addEventListener('pointermove', (e) => { if (e.pointerId === id) (e.getCoalescedEvents ? [...e.getCoalescedEvents(), e] : [e]).forEach(add); });
  const up = (e) => { if (e.pointerId !== id) return; id = null; const p = cur[1], n = p.length / 4; if (n < 2) p.push(p[0] + 3, p[1] + 1, o.w, 1); else for (let i = 0, m = Math.min(5, n - 1); i < m; i++) p[(n - 1 - i) * 4 + 2] *= .36 + .64 * i / m; all(); o.done(S); }; cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  return { S, clear() { S.length = 0; all(); } };
}
function asName(S, w0) { let x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9; for (const [, p] of S) for (let i = 0; i < p.length; i += 4) { x0 = Math.min(x0, p[i]); x1 = Math.max(x1, p[i]); y0 = Math.min(y0, p[i + 1]); y1 = Math.max(y1, p[i + 1]); } const f = Math.min(96 / Math.max(20, y1 - y0), 390 / Math.max(20, x1 - x0)), cy = (y0 + y1) / 2; return { s: S.map(([, p]) => { const q = []; for (let i = 0; i < p.length; i += 4) q.push([(p[i] - x0) * f, (p[i + 1] - cy) * f - 30, Math.max(4.6, Math.min(8.2, p[i + 2] / w0 * 6.8))]); return q; }), wide: Math.max(60, (x1 - x0) * f), slant: 0 }; }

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
  at = -1; turnTo(`<h1>Yes or no</h1><p class="lead">Every idea so far, all ${N}, and every one works. Try it, say yes or no, and the next one comes.</p><p>Yes means I’ll plan to build it. No means it’s put away, never lost.</p>
    <h2>Sign it first</h2><p class="small">It’s the name you’ll be touching. It stays on this phone.</p><div class="sheet"><canvas id="sign" aria-label="Sign your name here with a finger"></canvas><span id="signhere"${ME.own ? ' hidden' : ''}>Sign here</span></div>
    <div class="row_"><button type="button" class="big" id="start">${begin()}</button><button type="button" class="quiet" id="again"${ME.own ? '' : ' hidden'}>Sign again</button></div>`, same ? null : -1);
  const pad = inker($('#sign'), 816, 816 * 150 / 370, { w: 11, ink: '#5d3ce0', S: ME.own ? ME.own.map((s) => [s[0], s[1].slice()]) : [], start() { $('#signhere').hidden = true; $('#again').hidden = false; }, done(S) { ME.own = S.map((s) => [s[0], s[1].slice()]); ME.name = asName(ME.own, 11); local.write(); } });
  $('#again').onclick = () => { pad.clear(); ME.own = null; ME.name = JUNO; local.write(); $('#signhere').hidden = false; $('#again').hidden = true; }; $('#start').onclick = () => { const i = IDEAS.findIndex((x) => !said[x.id]); show(i < 0 ? N : i, 1); }; marks();
}
function list(same) {
  const back = at < N ? at : list.from; list.from = back; at = N; const done = !left();
  turnTo(`<h1>${done ? `That’s all ${N}` : 'Every idea'}</h1><p class="lead" id="sum"></p>${done ? '<p>Tell me in the chat that you’re done, and I’ll read them.</p>' : '<div class="row_"><button type="button" class="big" id="goon">Go on</button></div>'}
    ${GROUPS.map((g, k) => `<h2>${g}</h2>${IDEAS.map((x) => x.g !== k ? '' : `<div class="row" data-id="${x.id}"><button type="button" class="open"><img src="img/kept-${x.pic}.webp" width="72" height="54" alt=""><span>${x.name}${x.n ? `<small>${x.n}</small>` : ''}</span></button><button type="button" class="yn" data-say="yes" aria-label="${x.name}: yes">Yes</button><button type="button" class="yn" data-say="no" aria-label="${x.name}: no">No</button></div>`).join('')}`).join('')}
    <h2>Anything to add?</h2><textarea id="note" rows="3" aria-label="Anything to add?" placeholder="Something to change, or a new idea"></textarea><p class="small"><span class="kept_"></span></p>
    <p class="small lost" hidden>The page can’t reach its store right now, so your answers are only on this phone. Copy them and paste them in the chat.</p><div class="row_ lost" hidden><button type="button" class="quiet" id="copy">Copy my answers</button></div><textarea id="copied" rows="6" readonly hidden aria-label="Your answers"></textarea>`, same ? null : 1);
  $('#sum').textContent = sums(); const n = $('#note'); n.value = keep.note; let t = 0; n.addEventListener('input', () => { keep.typed = true; keep.note = n.value; local.write(); clearTimeout(t); t = setTimeout(() => send('notes/all', { text: keep.note, at: new Date().toISOString() }), 700); }); if ($('#goon')) $('#goon').onclick = () => show(IDEAS.findIndex((x) => !said[x.id]), 1);
  $('#copy').onclick = async () => { let ok = false; try { await navigator.clipboard.writeText(answers()); ok = true; } catch (e) {} if (ok) $('#copy').textContent = 'Copied'; else { const e = $('#copied'); e.hidden = false; e.value = answers(); e.focus(); e.select(); } }; marks(); tell();
}

/* ---- One idea ---- */
const room = () => Math.min(440, card.clientWidth);
function show(i, dir) {
  if (i < 0) return intro(); if (i >= N) return list(); at = i; const x = IDEAS[i];
  turnTo(`<p class="where">${GROUPS[x.g]}${x.n ? ` · ${x.n}` : ''}</p><h1>${x.name}</h1><p class="lead">${x.go}</p><div class="bench${x.phone || x.meet ? ' full' : ''}"></div>${x.g < 2 && x.way ? '<div class="which" role="group" aria-label="Which drawing"></div>' : ''}
    <div class="say" role="group" aria-label="${x.name}: yes or no"><button type="button" data-say="yes">Yes</button><button type="button" data-say="no">No</button></div><p>${x.what}</p>${x.but ? `<p class="small">${x.but}</p>` : ''}<div class="last"><button type="button" class="quiet" id="skip">${i === N - 1 ? 'See your answers' : 'Next'}</button><span class="small kept_"></span></div>`, dir);
  lay_(); $$('#card [data-say]').forEach((b) => { b.onclick = () => { const first = !said[x.id]; say(x.id, b.dataset.say); if (first && said[x.id]) { const id = busy = Math.random(); setTimeout(() => { if (busy === id && at === i) show(i + 1, 1); }, still ? 60 : 460); } }; }); $('#skip').onclick = () => show(i + 1, 1); marks(); tell();
}
function lay_() {
  const x = IDEAS[at], b = $('.bench', card); live = null; b.textContent = ''; b.style.cssText = ''; b.className = 'bench' + (x.phone || x.meet ? ' full' : '');
  if (x.phone) return thePhone(b); if (x.meet) return theFirst(b); const w = room(), h = Math.round(w * .75);
  if (x.old) { const S = SETS[x.old], W = S.WAYS[x.way], k = x.old === 'ONE' ? 1 : x.old === 'TWO' ? 2 : 3, more = typeof W.more === 'function' ? W.more(w) : W.more || 0, over = k === 1 ? W.up ? 12 : 38 : k === 2 ? W.up > 0 ? 8 : 32 : 8, foot = k === 1 ? W.up ? W.small + W.gap : 0 : k === 2 && W.up > 0 ? Math.max(0, more + 22) : 0; b.classList.add('o' + k); b.style.cssText = `width:${w}px;height:${over + h + foot + 10}px`; live = new S.Piece(b, x.way, { left: 0, top: over, w, h, r: 16, names: ['Skribl', 'Bloob'] }); return; }
  b.style.cssText = `width:${w}px;height:${h + 14}px`; const d = { ...DOCS[on], who: 'You', name: ME.name, way: x.way }; live = new Leaf(b, d, { w, top: 6 });
  const o = $(".which", card); if (o && !o.children.length) { o.innerHTML = [['house', 'The house'], ['cat', 'The cat'], ['blooby', 'Blooby, a Flip']].map(([id, n]) => `<button type="button" data-on="${id}" aria-label="${n}" aria-pressed="${id === on}"><canvas width="${56 * DPR}" height="${42 * DPR}"></canvas></button>`).join(''); $$('button', o).forEach((e) => { const q = $('canvas', e); q.base = 816; paintSide(q, DOCS[e.dataset.on].drawn, Infinity, PAPER, 0); e.onclick = () => { on = e.dataset.on; $$('button', o).forEach((z) => z.setAttribute('aria-pressed', z === e)); lay_(); }; }); }
}
function thePhone(b) {
  b.innerHTML = '<div class="row_ top"><button type="button" class="big" id="forme">Write it for me</button><button type="button" class="quiet" id="over">Start over</button><button type="button" class="quiet" id="kind">Try it in Flip</button></div><div class="fit"><div class="ph"></div></div>'; fit(); const soon = still ? (f) => f() : (f) => requestAnimationFrame(() => setTimeout(f, 40)); live = { tick() {}, moving: true }; soon(() => { if ($('.ph', b) && b.isConnected) build(b); });
}
function build(b) {
  const p = new Phone($('.ph', b)); live = { tick() {}, phone: p }; $('.ph', b).classList.add('is-in');
  $('#forme').onclick = () => { const r = $('.ph', b).getBoundingClientRect(); if (r.top < -40 || r.bottom > innerHeight + 60) scrollTo({ top: r.top + scrollY - 8, behavior: still ? 'auto' : 'smooth' }); p.perform(); }; $('#over').onclick = () => { p.text = ''; ME.place = null; p.build(); }; $('#kind').onclick = (e) => { p.kind = p.kind === 'flip' ? 'tall' : 'flip'; p.text = ''; ME.place = null; p.build(); e.target.textContent = p.kind === 'flip' ? 'Back to the Pad' : 'Try it in Flip'; };
}
const fit = () => $$('.fit').forEach((t) => t.style.setProperty('--fit', innerWidth < 760 ? Math.min(1.08, t.clientWidth / 402) : 1));

/* The first signed drawing somebody meets, on a Home. */
function theFirst(b) {
  const d = DOCS.cat, w = 314, h = Math.round(w * .75), foot = 66 + h, img = `background-image:url(img/home-${dark ? 'dark' : 'light'}.webp)`; b.innerHTML = `<div class="fit"><div class="home"><article class="post" style="height:${foot + 60}px"><canvas class="face" width="${44 * DPR}" height="${44 * DPR}"></canvas><p class="line1"><b>${d.title}</b><i class="tag" style="${img}"></i></p><p class="who">Theo Lind · @theo · 6m · 2 plays</p><div class="slot" style="width:${w}px;height:${h}px"></div><i class="acts" style="top:${foot + 5}px;${img}"></i><i class="rule" style="top:${foot + 45}px;${img}"></i></article><div class="tip" role="status">Touch a name to read what’s written</div></div></div><div class="row_"><button type="button" class="big" id="meet">See it again</button></div>`; fit();
  const f = $('.face', b), c = f.getContext('2d'), k = f.width / 700; c.fillStyle = PAPER; c.fillRect(0, 0, f.width, f.height); c.setTransform(k, 0, 0, k, (f.width - 816 * k) / 2, (f.height - 612 * k) / 2); c.lineCap = 'round'; for (const [col, p] of d.drawn) { c.strokeStyle = col; c.lineWidth = Math.max(p[2 + 4 * (p.length >> 3)] || p[2], 6); c.beginPath(); c.moveTo(p[0], p[1]); for (let i = 4; i < p.length; i += 4) c.lineTo(p[i], p[i + 1]); c.stroke(); }
  const L = new Leaf($('.slot', b), d, { w, r: 14 }), tip = $('.tip', b); L.hinted = true; let id = 0; live = { tick: (t) => L.tick(t), leaf: L, get id() { return id; } }; $('.home', b).addEventListener('pointerdown', () => { if (id) { id = 0; L.named(); setTimeout(() => tip.classList.remove('is-up'), 400); } });
  const play = async () => {
    const me = id = Math.random() + 1, go = () => id === me && L.stage.isConnected; tip.classList.remove('is-up'); while (L.moving) await nap(120); if (!go()) return; if (L.side) L.put(0); L.hinted = true; L.named(1, 0); if (!still) { L.at = L.end - 2600; L.on = true; L.draw(); } while (go() && L.at < L.end) await nap(60); L.hinted = true; if (!go()) return;
    let t0 = 0; await new Promise((ok) => { const f = (t) => { t0 = t0 || t; const q = Math.min(1, (t - t0) / 380); L.named(1, q); if (q < 1 && L.stage.isConnected) requestAnimationFrame(f); else ok(); }; requestAnimationFrame(f); }); if (!L.stage.isConnected) return;
    const n = L.btn, x = 72 + n.offsetLeft + n.offsetWidth / 2, l = Math.min(402 - 208, x - 164); tip.style.left = l + 'px'; tip.style.top = 58 + n.offsetTop + n.offsetHeight + 13 + 'px'; tip.style.setProperty('--at', Math.round(196 - (x - l) - 6) + 'px'); tip.classList.add('is-up'); await nap(1500); if (!go()) return; L.turn(1); await nap(4250); if (!go()) return; L.turn(0); await nap(2250); if (!go()) return; tip.classList.remove('is-up'); id = 0;
  }; $('#meet').onclick = play; setTimeout(() => { if (L.stage.isConnected && !id) play(); }, 700);
}

/* ---- Getting about ---- */
$('#back').onclick = () => { if (at >= N) return show(list.from == null || list.from >= N ? N - 1 : list.from, -1); show(at - 1, -1); };
$('#all').onclick = () => { if (at >= N) { const f = list.from; return f == null || f < 0 ? intro() : show(f, -1); } list(); };
card.addEventListener('click', (e) => { const r = e.target.closest('.row'); if (!r) return; const b = e.target.closest('button'); if (!b) return; if (b.dataset.say) say(r.dataset.id, b.dataset.say); else show(by(r.dataset.id), 1); });
addEventListener('keydown', (e) => { if (e.metaKey || e.ctrlKey || e.altKey || /TEXTAREA|INPUT/.test(e.target.tagName) || live && live.phone && live.phone.typing && live.phone.hot) return; const x = IDEAS[at], k = e.key.toLowerCase(); if (x && (k === 'y' || k === 'n')) $(`#card .say [data-say="${k === 'y' ? 'yes' : 'no'}"]`).click(); else if (e.key === 'ArrowRight' && at >= 0 && at < N) show(at + 1, 1); else if (e.key === 'ArrowLeft' && at >= 0) $('#back').click(); });
const night = () => document.documentElement.dataset.theme ? document.documentElement.dataset.theme === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches; function theme() { const d = night(); if (d === dark && theme.done) return; theme.done = true; dark = d; document.documentElement.classList.toggle('dark', d); if (at >= 0 && at < N) lay_(); }
new MutationObserver(theme).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }); matchMedia('(prefers-color-scheme: dark)').addEventListener('change', theme); let wide = innerWidth; addEventListener('resize', () => { fit(); if (innerWidth !== wide) { wide = innerWidth; if (at >= 0 && at < N && !IDEAS[at].phone) lay_(); } }); document.addEventListener('touchstart', () => {}, { passive: true });
let was = 0; requestAnimationFrame(function tick(t) { const d = Math.min(100, t - (was || t)); was = t; if (live && live.tick && !document.hidden) live.tick(d); requestAnimationFrame(tick); });
theme(); setTimeout(() => ['bar', 'bg', 'dock0', 'dock1', 'keys', 'strip', 'flipdock', 'home'].forEach((n) => { new Image().src = `img/${n}-${dark ? 'dark' : 'light'}.webp`; }), 900); open_(); const start = (d) => { if (d && d.at >= 0) show(Math.min(N, d.at)); else intro(true); tell(); };
if (window.claude && window.claude.hot) { window.claude.hot.snapshot && window.claude.hot.snapshot(() => ({ at })); if (window.claude.hot.ready) window.claude.hot.ready(start); else start(window.claude.hot.data || {}); } else start({});
window.MOCK = { show, get at() { return at; }, get live() { return live; }, said, keep, ME, IDEAS, on: (d) => { on = d; lay_(); } };      // (for the checks that press it)
}
