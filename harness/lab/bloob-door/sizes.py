# The paper's size, picked and pulled, drawn on the real words' side: sizes.py light|dark phone|desk [scenes]
import json, math, pathlib, shutil, sys; TH, WHERE = sys.argv[1], sys.argv[2]; ONLY = sys.argv[3].split(",") if len(sys.argv) > 3 else []; sys.argv = ["door.py", TH, WHERE]; sys.path.insert(0, "/tmp/claude-0/s/423820022039/scratchpad")
from door import *
import clockfilm
OUT = S + "/sizes"; HILL = "The hill remembers\neveryone who sat on it\nand watched the moon."; ONE = "Leave a light on."
DARK = TH == "dark"
KIT = """() => { const A = document.querySelector('.canvas-area'), P = document.getElementById('bloobPaper'); A.style.alignItems = 'flex-start';
  const W0 = authoredW, CAP = .05 * Math.min(authoredW, authoredH) * %s, k = () => canvasWrap.clientWidth / authoredW;
  window.PAPER = (h, w) => { if (w) { canvasWrap.style.width = w + 'px'; canvas.style.width = w + 'px'; } establishEditorCanvas(authoredW, Math.round(h / k())); canvasWrap.style.height = h + 'px'; canvas.style.height = h + 'px'; SkriblSides.words.look().size = CAP / Math.min(authoredW, authoredH); SkriblSides.words.fit(); };
  const s = document.createElement('style'); s.textContent = `.gp{position:absolute;left:50%%;bottom:0;width:120px;height:30px;margin-left:-60px;z-index:20;cursor:ns-resize}.gp::before{content:'';position:absolute;left:50%%;bottom:8px;width:44px;height:5px;margin-left:-22px;border-radius:3px;background:%s}.gp.on::before{background:#7c5cff;width:56px;margin-left:-28px}
    .gw{position:absolute;left:50%%;transform:translateX(-50%%);z-index:30;padding:5px 12px;border-radius:999px;background:#6d4cf0;color:#fff;font:650 14px/1.2 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;white-space:nowrap;transition:opacity .15s}
    .pr{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:6px;margin-top:8px}.pr button{display:grid;grid-template-rows:34px auto;justify-items:center;align-items:center;gap:5px;min-height:66px;padding:7px 2px 6px;border:0;border-radius:14px;background:none;color:var(--text-tool-lit);font:600 13px/1.15 inherit;font-family:inherit;cursor:pointer}.pr button.on{background:var(--seg-on-fill);color:var(--seg-on-ink)}.pr i{display:block;border:2px solid currentColor;border-radius:4px;box-sizing:border-box}
    .pk{margin-top:14px}`; document.head.appendChild(s);
  window.GRIP = (on) => { let g = P.querySelector('.gp'); if (!g) { g = document.createElement('div'); g.className = 'gp'; P.appendChild(g); } g.classList.toggle('on', !!on); return g; };
  window.WORD = (t) => { let e = A.querySelector('.gw'); if (!e) { e = document.createElement('div'); e.className = 'gw'; A.style.position = 'relative'; A.appendChild(e); } const r = canvasWrap.getBoundingClientRect(), a = A.getBoundingClientRect(); e.style.top = (r.bottom - a.top - 70) + 'px'; if (t) e.textContent = t; e.style.opacity = t ? 1 : 0; };
  const fit = '<svg viewBox="0 0 34 34" width="34" height="34" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M6 20V9a4 4 0 0 1 4-4h14a4 4 0 0 1 4 4v11"/><path d="M11 12h12M11 17h8"/><path d="M6 24.500h22"/><path d="M17 26v5.500M14.500 29.200 17 31.700l2.500-2.500"/></svg>';
  window.SHAPES = (at) => '<div class="pr" role="group" aria-label="Paper">' + [['As you write', fit], ['16:9', [32, 18]], ['4:3', [30, 22.5]], ['1:1', [26, 26]], ['9:16', [18, 32]]].map(([n, s]) => '<button type="button" class="' + (n === at ? 'on' : '') + '">' + (typeof s === 'string' ? s : '<i style="width:' + s[0] + 'px;height:' + s[1] + 'px"></i>') + '<span>' + n + '</span></button>').join('') + '</div>';
}"""
def start(b, text="", who="mira", scale=1.0):
    pg, errs = page(b, who); make(pg); pg.click("[data-compose-open=bloob]"); f = ready(pg); pg.wait_for_timeout(600)
    f.evaluate(KIT % (scale, "rgba(255,255,255,.42)" if DARK else "rgba(20,23,29,.30)")); return pg, f
def put(f, text, h, size=None):
    f.evaluate("([t]) => { const F = document.querySelector('.bl-field'); F.value = t; F.dispatchEvent(new InputEvent('input', { inputType: 'insertText', data: 'x' })); }", [text]); f.evaluate("(h) => PAPER(h)", h)
def keys(pg, f):
    pg.evaluate("""(dark) => { const v = visualViewport, h = Object.getOwnPropertyDescriptor(VisualViewport.prototype, 'height').get; Object.defineProperty(v, 'height', { get: () => h.call(v) - 403, configurable: true }); v.dispatchEvent(new Event('resize'));
      const rows = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm'], k = document.createElement('div'), bg = dark ? '#1f1f24' : '#d6d7de', key = dark ? '#5a5a62' : '#fff', alt = dark ? '#3a3a42' : '#b6b9c4', ink = dark ? '#fff' : '#111';
      k.style.cssText = 'position:fixed;left:0;right:0;bottom:0;height:403px;z-index:99999;background:' + bg + ';font:400 23px/42px system-ui;color:' + ink + ';text-align:center;border-radius:22px 22px 0 0'; const K = (t, w, c) => '<span style="flex:' + (w || 1) + ';margin:0 3px;height:43px;border-radius:8px;background:' + (c || key) + '">' + t + '</span>', R = (s, p) => '<div style="display:flex;padding:0 ' + (p || 3) + 'px;margin-bottom:11px">' + s + '</div>';
      k.innerHTML = '<div style="height:67px"></div>' + R([...rows[0]].map(x => K(x)).join('')) + R([...rows[1]].map(x => K(x)).join(''), 22) + R(K('⇧', 1.3, alt) + [...rows[2]].map(x => K(x)).join('') + K('⌫', 1.3, alt)) + R(K('123', 2.4, alt) + K('', 5) + K('return', 2.4, alt)); k.querySelectorAll('div:last-child span').forEach(e => { e.style.fontSize = '16px'; }); document.body.appendChild(k); }""", DARK)
def shot(pg, name):
    if PHONE: ownphone.home_bar(pg)
    pg.wait_for_timeout(250); pg.screenshot(path=f"{OUT}/{name}-{WHERE}-{TH}.png"); print(name, flush=True); pg.context.close()
def want(n): return not ONLY or n in ONLY
MID = lambda f: f.evaluate("() => canvasWrap.clientWidth")
with sync_playwright() as p:
    b = p.chromium.launch(); k = 1 if PHONE else 620 / 362
    if want("a-open"):
        pg, f = start(b); w = MID(f); f.evaluate("([h]) => { PAPER(h); GRIP(); }", [256 if PHONE else 320]); shot(pg, "a-open")
    if want("a-write"):
        pg, f = start(b); put(f, HILL, 256 if PHONE else 320); f.evaluate("() => { GRIP(); SkriblSides.words.start(); }"); (keys(pg, f) if PHONE else None); pg.wait_for_timeout(900); shot(pg, "a-write")
    if want("a-pick"):
        pg, f = start(b); put(f, HILL, 256 if PHONE else 320); f.evaluate("() => { GRIP(); document.activeElement.blur(); (document.querySelector('html.side-tabs-on .sd-tab[data-drawer=blsize]') || document.getElementById('blSizeBtn')).click(); }"); pg.wait_for_timeout(700)
        f.evaluate("() => { const d = document.getElementById('blSize'), r = document.createElement('div'); r.className = 'pk'; r.innerHTML = '<span class=\"tx-k\">Paper</span>' + SHAPES('As you write'); d.querySelector('.tx-dials').style.margin = '0'; d.appendChild(r); const l = d.querySelector('label'); if (l) l.textContent = 'Letters'; }"); pg.wait_for_timeout(700); shot(pg, "a-pick")
    if want("b-grip"):
        pg, f = start(b); put(f, HILL, 256 if PHONE else 320); f.evaluate("() => { GRIP(1); document.activeElement.blur(); const A = document.querySelector('.canvas-area'), c = document.createElement('div'), r = canvasWrap.getBoundingClientRect(), a = A.getBoundingClientRect(); A.style.position = 'relative'; c.style.cssText = 'position:absolute;z-index:40;left:50%;transform:translateX(-50%);top:' + (r.bottom - a.top + 10) + 'px;width:' + Math.min(r.width, 380) + 'px;padding:4px 8px 8px;border-radius:20px;background:var(--surface-raised);box-shadow:0 0 0 1px var(--hairline-strong), 0 6px 16px rgba(20,10,60,.12)'; c.innerHTML = SHAPES('As you write'); A.appendChild(c); }"); pg.wait_for_timeout(400); shot(pg, "b-grip")
    if want("t-open"):      # the tall paper from the start, and where it will be cut
        pg, f = start(b); f.evaluate("([t]) => { const F = document.querySelector('.bl-field'); F.value = t; F.dispatchEvent(new InputEvent('input', { inputType: 'insertText', data: 'x' })); document.activeElement.blur(); }", [HILL]); pg.wait_for_timeout(500)
        f.evaluate("""([dark]) => { const P = document.getElementById('bloobPaper'), H = P.clientHeight, mid = H / 2, half = 136 * (P.clientWidth > 420 ? 1.45 : 1), a = mid - half, z = mid + half; for (const [t, h, e] of [[0, a, 0], [z, H - z, 1]]) { const d = document.createElement('div'); d.style.cssText = 'position:absolute;left:0;right:0;top:' + t + 'px;height:' + h + 'px;z-index:15;background:' + (dark ? 'rgba(38,33,58,.72)' : 'rgba(236,232,246,.74)') + ';' + (e ? 'border-top' : 'border-bottom') + ':2px dashed ' + (dark ? '#9b87f8' : '#8b72f5'); P.appendChild(d); } const g = GRIP(1); g.style.bottom = (H - z) + 'px'; }""", [DARK]); shot(pg, "t-open")
    if want("pull"):      # a film: the edge pulled down, resting a moment at each shape it goes by
        pg, f = start(b); put(f, HILL, 256 if PHONE else 320); f.evaluate("() => { GRIP(); document.activeElement.blur(); }"); pg.wait_for_timeout(500)
        if PHONE: ownphone.home_bar(pg)
        to = pathlib.Path(f"{OUT}/frames-{WHERE}-{TH}"); shutil.rmtree(to, ignore_errors=True); to.mkdir(parents=True); W = MID(f); lo = 256 if PHONE else 320
        o = pg.evaluate("() => { const r = document.querySelector('#composePad iframe').getBoundingClientRect(); return [r.left, r.top]; }"); top = f.evaluate("() => canvasWrap.getBoundingClientRect().top"); left = f.evaluate("() => canvasWrap.getBoundingClientRect().left + canvasWrap.clientWidth / 2")
        pg.evaluate("() => { const d = document.createElement('i'); d.id = 'FING'; d.style.cssText = 'position:fixed;z-index:999999;width:52px;height:52px;margin:-26px 0 0 -26px;border-radius:50%;background:rgba(124,92,255,.34);box-shadow:0 0 0 2px rgba(255,255,255,.8);pointer-events:none;opacity:0'; document.body.appendChild(d); }")
        SQ, TALL = W, min(W * 16 / 9, (640 if PHONE else 610)); ease = lambda x: x * x * (3 - 2 * x); N = 0
        # (height, seconds to get there, seconds it rests, the word)
        way = [(lo, .7, .1, ""), (W * .75, 0.01, .25, "4:3"), (W * .87, .45, 0, ""), (SQ, .5, .55, "1:1"), (W * 1.22, .6, .5, ""), (W * 1.22, .9, 0, "")] if PHONE else [(lo, .7, .1, ""), (W * 9 / 16, .35, .5, "16:9"), (430, .5, .1, ""), (W * .75, .45, .8, "4:3"), (W * .75, .9, 0, "")]
        h = lo; state = []
        for i, (to_h, go, rest, word) in enumerate(way):
            for q in range(max(1, round(go * 30))): state.append((h + (to_h - h) * ease((q + 1) / max(1, round(go * 30))), "", i))
            h = to_h
            for q in range(round(rest * 30)): state.append((h, word, i))
        for j, (hh, word, i) in enumerate(state):
            on = 12 <= j < len(state) - 24
            f.evaluate("([h, on, w]) => { PAPER(h); GRIP(on); WORD(w); }", [round(hh, 1), on, word])
            a = 0 if j < 6 else min(1, (j - 6) / 6) if j < len(state) - 24 else max(0, 1 - (j - (len(state) - 24)) / 6)
            pg.evaluate("([x, y, a]) => { const d = document.getElementById('FING'); d.style.left = x + 'px'; d.style.top = y + 'px'; d.style.opacity = a; }", [o[0] + left + 6, o[1] + top + hh - 6, a]); N += 1
            (to / f"{N:04d}.jpg").write_bytes(pg.screenshot(type="jpeg", quality=93))
        clockfilm.mp4(to, f"{OUT}/pull-{WHERE}-{TH}.mp4"); print("pull", N, flush=True); pg.context.close()
    b.close()
