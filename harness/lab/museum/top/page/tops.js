/* WHAT STANDS OVER THE PAPER IN AN EDITOR: which of its two sides you are on, and the way to the other. Four ways, one size of word (--s), each on the paper's top edge.
   two: two small words, and the pen's own stroke under the one you are on.   one: the paper's own tab, which slides to the word you touch.
   pill: a small switch, as the bar over it has.   tabs: the two folder tabs, as they are now (their word is 14 and stays so). */
const LOOKS = {
  two: { name: 'Two small words', what: 'Nothing around them, just the pen’s own stroke. The lightest, but the stroke is all that says which side you’re on.' },
  one: { name: 'One tab', what: 'The paper reaches up to the word you’re on, and slides over when you touch the other. It’s your folder tab, with half as much there.' },
  pill: { name: 'A small switch', what: 'The same shape as the switches in the Pad’s own menus. It says “choose” the plainest, and it’s one more thing in a box.' },
  tabs: { name: 'Today’s tabs', what: 'What’s in the Pad now.' }
};
class Tops {
  constructor(look, names) {
    this.look = look; this.names = names; this.side = 0; const e = this.el = document.createElement('div'); e.className = 'tops is-' + look; e.setAttribute('role', 'group'); e.setAttribute('aria-label', 'The drawing or its words');
    if (look === 'tabs') { e.innerHTML = tabs(names, 0); return; }
    e.innerHTML = `<div class="tops-in">${look === 'one' ? '<i class="own"><svg aria-hidden="true"><path class="pt-body"/><path class="pt-ln"/></svg></i>' : look === 'pill' ? '<i class="thumb"></i>' : ''}${names.map((n, i) => `<button type="button" data-side="${i}" aria-pressed="${!i}"${i ? '' : ' class="is-on"'}><span>${n}</span>${look === 'two' ? '<canvas class="pen_"></canvas>' : ''}</button>`).join('')}</div>`;
  }
  /* Cut to the words as this face draws them; asked again whenever their size changes. */
  fit() {
    const e = this.el; if (!e.isConnected) return; if (this.look === 'tabs') { cutTabs(e); e.querySelectorAll('.pt-tab').forEach((t) => { const w = parseFloat(t.style.width), h = t.offsetHeight, d = tabShape(w, h + .25), p = (q) => t.querySelector(q); p('.pt-body').setAttribute('d', d + `V${h + 1.2}H0Z`); p('.pt-ln').setAttribute('d', d); p('.pt-foot').setAttribute('d', `M0 ${h + .25}H${w}`); }); return; }      // (on this page's paper, whose line is within its edge)
    const both = [...e.querySelectorAll('button')], s = parseFloat(getComputedStyle(both[0]).fontSize);
    if (this.look === 'two') both.forEach((b) => { const c = b.lastChild, w = Math.round(b.firstChild.getBoundingClientRect().width / this.zoom()), k = s / 17 * .29; c.width = Math.round((w + 6) * DPR); c.height = Math.round(10 * DPR); c.style.width = w + 6 + 'px'; const x = c.getContext('2d'); x.scale(DPR, DPR); x.translate((w + 6) / 2, 4.6); x.rotate(.045); x.scale(k, k); x.lineCap = 'round'; x.strokeStyle = dark ? '#9d86ff' : '#7c5cff'; penLine(x, 0, -53, w / k, 1); });
    else {
      both.forEach((b) => { b.style.width = ''; }); const w = Math.ceil(Math.max(...both.map((b) => b.offsetWidth))); both.forEach((b) => { b.style.width = w + 'px'; }); e.style.setProperty('--w', w + 'px');
      if (this.look === 'one') { const h = both[0].offsetHeight, v = e.querySelector('svg'), d = tabShape(w, h + .25); v.setAttribute('viewBox', `0 0 ${w} ${h}`); v.setAttribute('width', w); v.setAttribute('height', h); v.querySelector('.pt-body').setAttribute('d', d + `V${h + 1.2}H0Z`);      // (over the paper's own line: they are one sheet)
      v.querySelector('.pt-ln').setAttribute('d', d); }
    }
  }
  zoom() { const r = this.el.getBoundingClientRect(); return r.width && this.el.offsetWidth ? r.width / this.el.offsetWidth : 1; }
  go(side) { this.side = side; this.el.classList.toggle('over', side === 1); if (this.look === 'tabs') return tabOn(this.el, side); this.el.querySelectorAll('button').forEach((b, i) => { b.classList.toggle('is-on', i === side); b.setAttribute('aria-pressed', i === side); }); }
}
