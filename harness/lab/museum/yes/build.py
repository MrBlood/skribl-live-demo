"""One page with every idea on it: the eleven that open from a name (ways.js, leaf.js), and the nine that open their own way, each set just as it was shown, in a scope and a stylesheet of its own."""
import re, shutil
E, S, M, O, W = "ed/page/", "sig/page/", "museum/harness/lab/museum/page/", "more/page/", "own/page/"; P = "yes/page/"
for n in ("fonts", "textwrite", "seven", "wave", "juno", "paper", "ink", "hand", "tabs", "phone"): shutil.copy(E + n + ".js", P + n + ".js")
shutil.copy(O + "data.js", P + "data.js"); shutil.copy("yes/ways.js", P + "ways.js")
for n in ("bar", "bg", "dock0", "dock1", "strip", "flipdock", "keys", "home"):
    for t in ("light", "dark"): shutil.copy(f"{E}img/{n}-{t}.webp", f"{P}img/{n}-{t}.webp")
shutil.copy(E + "img/jelly.webp", P + "img/jelly.webp")
for n in "lamp scroll panel label leaf violet opera seal note panels words sign door pen walk wash".split(): shutil.copy(f"{S}img/kept-{n}.webp", f"{P}img/kept-{n}.webp")
for n in "night water tide flip wind".split(): shutil.copy(f"{E}img/way-{n}.webp", f"{P}img/kept-{n}.webp")

def piece(path, stop):      # the class that ran them, and what it leans on
    s = open(path).read(); i = s.index("\n{\n") + 3; s = s[i:s.index(stop)]; return s.replace("let dark = false;\n", "")
one = open(M + "ways.js").read(); two = open(O + "more.js").read(); three = open(W + "own.js").read()
tabs = "const PAPER = '#f6f2ea';\n"
js = "/* THE NINE THAT OPEN THEIR OWN WAY, as they were first shown (Dec 28): each set in a scope of its own, on the house. */\n"
js += "const ONE = (() => {\n" + tabs + one + piece(M + "page.js", "/* ---- Each way, at full size ---- */") + "\nreturn { WAYS, Piece };\n})();\n"
js += "const TWO = (() => {\n" + tabs + two + piece(O + "page.js", "/* ---- Each way, at full size: made") + "\nreturn { WAYS, Piece };\n})();\n"
js += "const THREE = (() => {\n" + three + piece(W + "page.js", "/* ---- Each way, at full size ---- */") + "\nreturn { WAYS, Piece };\n})();\n"
open(P + "old.js", "w").write(js)

def scoped(css, pre):
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S); out, i = [], 0
    while i < len(css):
        j = css.find("{", i)
        if j < 0: break
        head = css[i:j].strip(); d, k = 1, j + 1
        while d: d += {"{": 1, "}": -1}.get(css[k], 0); k += 1
        body = css[j + 1:k - 1]
        if head.startswith("@media"): out.append(head + "{" + scoped(body, pre) + "}")
        elif head.startswith("@"): out.append(head + "{" + body + "}")
        else:
            sel, depth, cur = [], 0, ""
            for ch in head:
                depth += {"(": 1, ")": -1}.get(ch, 0)
                if ch == "," and not depth: sel.append(cur); cur = ""
                else: cur += ch
            sel.append(cur); out.append(",".join(pre + " " + x.strip() for x in sel) + "{" + body.strip() + "}")
        i = k
    return "\n".join(out)
css = "/* the nine, each set's own styles */\n" + "\n".join(scoped(open(p).read(), pre) for p, pre in ((M + "ways.css", ".o1"), (O + "more.css", ".o2"), (W + "own.css", ".o3")))
open(P + "old.css", "w").write(css + "\n")

pad = open(E + "pad.css").read(); open(P + "pad.css", "w").write(pad + ".beyond{position:absolute;pointer-events:none;display:block;z-index:1}\n")
L = open(E + "leaf.js").read()
def sub(a, b):
    global L
    assert L.count(a) == 1, (L.count(a), a[:100]); L = L.replace(a, b)
sub("this.sigs = [...e.querySelectorAll('.sig')];", "this.sigs = [...e.querySelectorAll('.sig')]; if (this.way().margin) { const m = this.way().margin; this.over = document.createElement('canvas'); this.over.className = 'beyond'; this.over.width = this.over.height = 1; this.over.style.cssText = `left:${-m}px;top:${-m}px;width:${this.w + 2 * m}px;height:${this.h + 2 * m}px`; e.insertBefore(this.over, this.btn); }")
sub("  ctx(e) {", "  /* A way that reaches past the paper's edge has a canvas of its own, with room around it. */\n  wideCtx() { const m = this.way().margin * DPR, c = this.over.getContext('2d'), k = this.cw / this.d.W; if (this.over.width < 9) { this.over.width = this.cw + 2 * m; this.over.height = this.ch + 2 * m; } c.setTransform(1, 0, 0, 1, 0, 0); c.globalAlpha = 1; c.clearRect(0, 0, this.over.width, this.over.height); c.setTransform(k, 0, 0, k, m, m); this.v.edge = m; return c; }\n  ctx(e) {")
sub("this.base.style.opacity = 1; this.fly.width = this.fly.height = 1;", "this.base.style.opacity = 1; if (this.over) this.over.width = this.over.height = 1; if (this.v) this.v.edge = 0; this.fly.width = this.fly.height = 1;")
sub("back: this.side === 1 }; washRows(v); const b = this.btn, k = this.w / d.W;", "back: this.side === 1, px: d.W / this.w, night: d.night }; washRows(v); const b = this.btn, k = this.w / d.W; v.touch = b.hidden ? [d.W - 40, d.H - 30] : [(b.offsetLeft + b.offsetWidth / 2) / k, (b.offsetTop + b.offsetHeight / 2) / k];")
sub("A.draw(this.ctx(this.fly), this.v, s);", "A.draw(A.margin ? this.wideCtx() : this.ctx(this.fly), this.v, s);")
sub("let id = null, x0 = 0, s0 = 0, far = 0, last = 0, v = 0, went = false; e.addEventListener('pointerdown', (p) => { if (this.moving) return;", "let id = null, x0 = 0, s0 = 0, far = 0, last = 0, v = 0, went = false; if (this.way().beam) this.carried(); e.addEventListener('pointerdown', (p) => { if (this.moving || this.way().beam && p.target.closest('.signed')) return;")
sub("  hint() {", """  /* The violet light, taken from the name and moved over the drawing; let go, it goes home. */
  carried() {
    const b = this.btn, A = this.way(); let id = null, x0 = 0, y0 = 0, far = 0, at = null; b.style.touchAction = 'none'; const spot = (p) => { const r = this.stage.getBoundingClientRect(), k = this.d.W / r.width; return [(p.clientX - r.left) * k, (p.clientY - r.top) * k]; }, show = (x, y, r) => A.beam(this.ctx(this.fly), this.v, x, y, r, true);
    b.addEventListener('pointerdown', (p) => { if (this.moving || this.side) return; id = p.pointerId; [x0, y0] = spot(p); far = 0; at = null; try { b.setPointerCapture(id); } catch (x) {} });
    b.addEventListener('pointermove', (p) => { if (p.pointerId !== id) return; const [x, y] = spot(p), u = this.d.W / this.w; far = Math.max(far, Math.hypot(x - x0, y - y0)); if (far < 9 * u) return; if (!at) { this.quiet(); this.hinted = true; this.v = this.view(); this.fly.width = this.cw; this.fly.height = this.ch; } at = [x, y - (p.pointerType === 'mouse' ? 0 : 44 * u), Math.min(58 * u, 30 * u + far)]; show(...at); });
    const up = (p) => { if (p.pointerId !== id) return; id = null; if (!at) return; this.held = true; setTimeout(() => { this.held = false; }, 0); this.moving = true; let t0 = 0; const [x, y, r] = at, h = this.v.touch, go = (t) => { t0 = t0 || t; const q = still ? 1 : clamp((t - t0) / 320), k = smooth(q); show(mix(x, h[0], k), mix(y, h[1], k), mix(r, 0, k)); if (q < 1 && this.stage.isConnected) requestAnimationFrame(go); else { this.moving = false; this.rest(); } }; requestAnimationFrame(go); }; b.addEventListener('pointerup', up); b.addEventListener('pointercancel', up);
  }
  hint() {""")
# (named() writes the button's whole style: a held light keeps the finger)
sub("this.sigs.forEach((e, i) => { if (e.width !== w * DPR)", "if (this.way().beam && !this.pad) b.style.touchAction = 'none'; this.sigs.forEach((e, i) => { if (e.width !== w * DPR)")
open(P + "leaf.js", "w").write(L)
w = open(P + "ways.js").read(); a = "lines(c, v.drawn, v.at, (col) => m[col] || (m[col] = shade(rgb(col), dusk(col), q)));"; assert w.count(a) == 1; open(P + "ways.js", "w").write(w.replace(a, "lines(c, v.drawn, v.at, (col) => m[col] || (m[col] = shade(rgb(col), v.night && v.night[col] || dusk(col), q)));"))
print("built")
