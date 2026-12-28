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
