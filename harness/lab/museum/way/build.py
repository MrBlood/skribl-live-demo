"""Other ways from the drawing to its words: the phone, the ink and the letters come from the pages before; the ways (over.js), the deck and the page are here."""
import json, shutil
Y, T, P = "yes/page/", "top/page/", "way/page/"
for n in "fonts textwrite seven wave juno paper ink hand tabs leaf ways".split(): shutil.copy(Y + n + ".js", P + n + ".js")
shutil.copy(T + "phone.js", P + "phone.js"); shutil.copy(Y + "pad.css", P + "pad.css")
for n in "bar bg dock0 dock1 strip flipdock keys".split():
    for t in ("light", "dark"): shutil.copy(f"{Y}img/{n}-{t}.webp", f"{P}img/{n}-{t}.webp")
import subprocess, sys; subprocess.run([sys.executable, "way/bar.py"], check=True)
l = open(P + "leaf.js").read(); a = "let t0 = 0;\n    const go = (now) => { if (!this.stage.isConnected) return; t0 = t0 || now;"; assert l.count(a) == 1
open(P + "leaf.js", "w").write(l.replace(a, "let t0 = 0; if (glide) this.fly.style.transform = `translateX(${(to ? 1 : -1) * 104}%)`; else this.fly.style.opacity = 0;      // (its first step at once: laid down now and faded from the next frame on, both sides stood there for one frame)\n    const go = (now) => { if (!this.stage.isConnected) return; t0 = t0 || now;"))
I = json.load(open("way/icons.json")); open(P + "icons.js", "w").write("/* The Pad's own tools, as they are drawn on a phone, on both sides of the paper. */\nconst ICONS = " + json.dumps({k: [{"id": i["id"], "svg": i["svg"]} for i in v] for k, v in I.items()}, separators=(",", ":")) + ";\n")
import re
for n in ("pad", "over"):      # (--tz: show.js, fair)
    c = open(P + n + ".css").read(); c = re.sub(r"(font-size|line-height):(\d+(?:\.\d+)?)px", r"\1:calc(\2px*var(--tz,1))", c); c = re.sub(r"(font:\s*\d+ )(\d+(?:\.\d+)?)px/(\d+(?:\.\d+)?)px", r"\1calc(\2px*var(--tz,1))/calc(\3px*var(--tz,1))", c); open(P + n + ".css", "w").write(c)
s = open(P + "phone.js").read()
def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:110]); s = s.replace(a, b)
sub("    this.tops = new Tops(this.look, this.names); q('.tops-at').append(this.tops.el); this.tops.fit();\n", "")
sub("this.carry(); this.set(); this.sign();", "this.tops = new OVER[this.look](this); this.carry(); this.set(); this.sign();")
sub("if (this.look === 'corner' && this.kind === 'tall') Object.assign(g, { x: 18, y: 71, w: 366, h: 651 });", "if (['hold', 'fold', 'pill'].includes(this.look) && this.kind === 'tall') Object.assign(g, { x: 18, y: 71, w: 366, h: 651 }); if (this.look === 'sheet' && this.kind === 'tall') Object.assign(g, { y: 97 });")
sub("this.look === 'corner' ? 12 : 39", "this.look === 'pill' ? 71 : this.look === 'hold' || this.look === 'fold' ? 12 : 39", 2)
sub("${img('bar')}", "${img(this.look === 'pill' ? (PILL.len === 'long' ? 'barl' : 'barp') : 'bar')}")
sub("this.side = to; this.seeing = false; this.typing = !!to && !this.text.trim(); this.set(); L.quick(to, !!to, () => this.sign(), this.look === 'tabs'); }", "if (this.tops.pull && !still && !this.tops.from) return this.tops.pull(() => this.go(to)); this.side = to; this.seeing = false; const write = !!to && !this.text.trim(); if (!this.tops.over || still) { this.typing = write; this.set(); if (this.tops.glide && !still) this.tops.glide(to); return L.quick(to, !!to, () => this.sign(), this.look === 'tabs'); }\n    this.typing = false; const was = L.moving; L.moving = true; this.el.classList.toggle('typing', false); this.quietly = true; this.set(); L.moving = was; this.tops.over(to, () => { this.quietly = false; L.moving = false; this.tops.go(this.side); this.typing = write; this.set(); this.sign(); }); if (this.look !== 'word') L.moving = true; }      // (the paper goes over first, and the keyboard comes after)")
sub("    this.tops.go(this.side);\n", "    if (!this.quietly) this.tops.go(this.side);\n")
sub("const none = !this.text && this.side === 1 && !this.seeing;", "const none = !this.text && this.side === 1 && !this.seeing && !this.quietly;")
sub("if (!this.side || this.seeing) { this.seeing = false;", "if (!this.side) { this.go(1); await nap(300); while (on() && (this.leaf.moving || this.quietly || this.tops.moving)) await nap(60); await nap(420); } else if (this.seeing) { this.seeing = false;")
sub("i % 4 === 1 ? v * .75 + 556 : v * .75", "i % 4 === 1 ? v * .75 + (ME.low == null ? 556 : ME.low) : v * .75")
open(P + "phone.js", "w").write(s)
# the deck: what keeps the answers and lists them is the page before's, and what is shown is a phone each
d = open(Y + "deck.js").read(); i = d.index("const NAME = 'Touch your name"); j = d.index("{\nconst $ = (q, r)"); ideas = open("way/ideas.js").read(); d = d[:d.index("const DOCS = {}")] + ideas + d[j:]
def cut(a, z, new=""):
    global d
    x = d.index(a); y = d.index(z, x); d = d[:x] + new + d[y:]
def dsub(a, c):
    global d
    assert d.count(a) == 1, (d.count(a), a[:110]); d = d.replace(a, c)
cut("/* ---- A finger's own ink, and what was signed", "/* ---- The bar over it all ---- */")
dsub("KEY = 'blooby-yes-no'", "KEY = 'blooby-over'"); dsub("; if (was.name) { ME.own = was.name; ME.name = asName(was.name, 11); }", ";")
cut("function intro(same) {", "function list(same) {", """function intro(same) {
  at = -1; turnTo(`<h1>From Pad to Bloob</h1><p class="lead">Your pill’s first, where the bar says blooby. Then six other ways, each one a different idea. Today’s tabs are last, to compare.</p><p>They all work, in the whole Pad. Touch them, write something, come back. Then say yes or no.</p><div class="row_"><button type="button" class="big" id="start">${begin()}</button></div>`, same ? null : -1); $('#start').onclick = () => { const i = IDEAS.findIndex((x) => !said[x.id]); show(i < 0 ? N : i, 1); }; marks();
}
""")
cut("const room = () =>", "/* ---- Getting about ---- */", open("way/show.js").read())
dsub("if (at >= 0 && at < N) lay_(); }\nnew MutationObserver", "if (at >= 0 && at < N) lay_(); }\nnew MutationObserver"); dsub("&& !IDEAS[at].phone) lay_();", "&& Math.abs(innerWidth - wide) > 400) lay_();")
dsub("['bar', 'bg', 'dock0', 'dock1', 'keys', 'strip', 'flipdock', 'home']", "['bar', 'bg', 'dock0', 'dock1', 'keys', 'strip', 'flipdock', 'barl']"); dsub("ME, IDEAS, on: (d) => { on = d; lay_(); } };", "ME, IDEAS };")
dsub("${GROUPS.map((g, k) => `<h2>${g}</h2>${IDEAS.map((x) => x.g !== k ? '' : `", "${['Above the paper'].map(() => `${IDEAS.map((x) => `"); dsub("""alt=""><span>${x.name}${x.n ? `<small>${x.n}</small>` : ''}</span>""", """alt=""><span>${x.name}</span>""")
dsub("number: x.n || '', at:", "number: x.n || '', ...(id === 'pill' ? { of: PILL.of, len: PILL.len } : {}), at:")
open(P + "deck.js", "w").write(d); print("built")
