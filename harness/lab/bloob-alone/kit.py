"""The pictures of a Bloob on its own: real letters on paper of any size, and the real screens with them on. kit.py words"""
import io, json, os, sys
from PIL import Image
sys.path.insert(0, "/home/user/skribl-live-demo/harness"); sys.path.insert(0, "/home/user/skribl-live-demo/harness/tools")
import bloobpage, ownphone
S = "/tmp/claude-0/s/812149439735/scratchpad"; OUT = S + "/bl"; B = "http://localhost:5002"
PEOPLE = json.load(open(S + "/site/STATE.json"))["people"]
GO = """(o) => { window.skriblLoadVendor = () => new Promise((ok, no) => { if (window.SkriblTextLook) return ok(); const s = document.createElement('script'); s.src = '/static/skribl/lib/textlook.js'; s.onload = ok; s.onerror = no; document.head.appendChild(s); });
  document.documentElement.style.background = document.body.style.background = 'transparent'; const p = document.getElementById('paper'), st = document.getElementById('stage'); document.getElementById('bar').remove(); document.getElementById('dock').remove();
  st.style.cssText = 'position:absolute;left:0;top:0;width:' + o.w + 'px'; p.style.cssText = 'position:relative;aspect-ratio:auto;width:' + o.w + 'px;height:' + o.w * o.H / o.W + 'px;border-radius:0;background:' + (o.clear ? 'transparent' : o.paper) + ';overflow:hidden';
  window.B = SkriblBloob.mount(p, { size: () => ({ width: o.W, height: o.H }), paper: () => o.paper, changed: () => {} }); B.fit(); return B.put({ v: 1, text: o.text, look: o.look }).then(() => true); }"""
def paper(b, name, text, W=816, H=612, w=314, look=None, ground="#f6f2ea", clear=False, dsf=3):
    """A paper `W` by `H` with these words on it, drawn `w` px wide: bl/words-NAME.png, and how far down the words reach (a share of its height)."""
    c = b.new_context(viewport={"width": max(420, w + 20), "height": int(w * H / W) + 20}, device_scale_factor=dsf); pg = c.new_page()
    pg.route("**/a-bloob", lambda r: r.fulfill(body=bloobpage.PAGE % {"s": bloobpage.S, "cls": ""}, content_type="text/html")); pg.goto(B + "/a-bloob")
    full = {"style": "skribl", "size": 0.062, "weight": 5, "speed": 4, "ink": None, "align": "center", **(look or {})}
    pg.evaluate(GO, {"W": W, "H": H, "w": w, "text": text, "look": full, "paper": ground, "clear": clear}); pg.wait_for_function("() => B.now().rows.length > 0"); pg.wait_for_timeout(350)
    pg.add_style_tag(content=".bl-caret,.bl-quiet,.bl-field,.bl-mirror{visibility:hidden!important}")
    n = pg.evaluate("() => { const n = B.now(); return { rows: n.rows.length, cap: n.cap, tall: n.tall, k: n.k, ms: B.length ? B.length() : 0 }; }"); pg.wait_for_timeout(120)
    pg.locator("#paper").screenshot(path=f"{OUT}/words-{name}.png", omit_background=clear); c.close(); return n
if __name__ == "__main__" and sys.argv[1:] == ["words"]:
    from playwright.sync_api import sync_playwright
    HILL = "The hill remembers\neveryone who sat on it\nand watched the moon."
    with sync_playwright() as p:
        b = p.chromium.launch()
        print("hill 4:3", paper(b, "hill-43", HILL)); print("hill square", paper(b, "hill-sq", HILL, 816, 816)); print("hill tall", paper(b, "hill-tall", HILL, 531, 944, look={"size": .075}))
        b.close()
    ims = [Image.open(f"{OUT}/words-{n}.png").convert("RGB") for n in ("hill-43", "hill-sq", "hill-tall")]; h = 560; out = [i.resize((i.width * h // i.height, h)) for i in ims]; pic = Image.new("RGB", (sum(i.width for i in out) + 40, h), (120, 110, 160)); x = 0
    for i in out: pic.paste(i, (x, 0)); x += i.width + 20
    pic.save(OUT + "/look.png"); print(pic.size)
