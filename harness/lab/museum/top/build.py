"""Above the paper: the page's own files are here; the phone, the ink and the letters come from the page before (yes/page)."""
import shutil
from PIL import Image
Y, P = "yes/page/", "top/page/"
for n in "fonts textwrite seven wave juno paper ink hand tabs leaf ways phone".split(): shutil.copy(Y + n + ".js", P + n + ".js")
shutil.copy(Y + "pad.css", P + "pad.css")
for n in "bar bg dock0 dock1 strip flipdock keys".split():
    for t in ("light", "dark"): shutil.copy(f"{Y}img/{n}-{t}.webp", f"{P}img/{n}-{t}.webp")
for t in ("light", "dark"): Image.open(f"top/desk-{t}.png").convert("RGB").crop((880, 0, 2000, 500)).save(f"{P}img/desk-{t}.webp", quality=90, method=6)      # (440 to 1000 across, 250 down)
s = open(P + "phone.js").read()
def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:110]); s = s.replace(a, b)
sub("""`<div class="board">${this.look === 'two' ? said(this.names) : ''}""", """`<div class="board"><div class="tops-at" style="top:${g.y}px"></div>""")
i = s.index("    const T = q('.two');"); j = s.index("    if (this.look === 'corner') {", i); s = s[:i] + "    this.tops = new Tops(this.look, this.names); q('.tops-at').append(this.tops.el); this.tops.fit();\n" + s[j:]
i = s.index("    e.querySelectorAll('.two button')"); j = s.index("    if (this.cornered)", i); s = s[:i] + "    this.tops.go(this.side);\n" + s[j:]
open(P + "phone.js", "w").write(s); print("built")
