from sig import *
from loops import unroll, scribble, svg
from playwright.sync_api import sync_playwright
K, C = unroll(scribble()), unroll(CAT)
def one(art, f, k, name, sub, t0, t1, ink, paper, small=None, dot="#fff", done=False):
    small = small or ink; p, l = svg(f, k, ink, dot, h=64)
    return page(art + who(name, sub) + l.replace("class=foot", 'class=foot') + f'<div class=t style="left:26px;bottom:134px">{t0}</div><div class=t style="right:26px;bottom:134px;font-weight:500">{t1}</div>' + (row(ink).replace("<i></i>", f'<svg viewBox="0 0 24 24" style="position:relative;width:30px;height:30px;left:2px" fill="{paper}"><path d="M7 4.6v14.8c0 1 1.100 1.600 1.900 1L20 13c.8-.5.8-1.600 0-2.100L8.900 3.600C8.100 3 7 3.600 7 4.600z"/></svg>') if done else row(ink)), ink=small, paper=paper, bar=False, bg=f"body{{background:{paper}!important}}.b{{color:{small}}}")
pics = {
 "line": one(KITTY, K, 198 / 385, "Skribl Kitty", "Mr. Bloob · drawn in 6 min", "3:18", "6:25", "#120c2e", "#9861fd"),
 "line-paper": one(f'<svg class=bg viewBox="0 0 402 874">{cat(NPTS * .72, ink="#6a48f0")}</svg>', C, .72, "Cat", "Mr. Bloob · drawn in 2 min", "1:26", "2:00", "#6a48f0", "#f6f2ea", small="#4a2fc4"),
 "line-night": one(f'<svg class=bg viewBox="0 0 402 874">{cat(ink="#c9bcff")}</svg>', C, 1, "Cat", "Mr. Bloob · drawn in 2 min", "2:00", "2:00", "#c9bcff", "#17131f", dot="#17131f", done=True),
 "frame": TWO.replace('<img class=bar src=status.png>', ''), "moments": THREE.replace('<img class=bar src=status.png>', '')}
three = "<style>*{margin:0}body{width:402px;background:#9861fd;padding:10px 26px}svg{display:block!important;position:static!important;width:350px;height:66px}</style>" + "".join(svg(f, 1, "#120c2e", h=66, bead=False)[1] for f in (K, C, unroll(scribble(23)[2:] + CAT[18:30])))
with sync_playwright() as pw:
    b = pw.chromium.launch(); q = b.new_page(viewport={"width": W, "height": H}, device_scale_factor=3)
    for n, h in pics.items():
        open(O + f"p2_{n}.html", "w").write(h); q.goto("file://" + O + f"p2_{n}.html"); q.wait_for_timeout(200); q.screenshot(path=O + f"page2/{n}.png", clip={"x": 0, "y": 62, "width": W, "height": H - 62})
    q.set_viewport_size({"width": 402, "height": 218}); q.set_content(three); q.screenshot(path=O + "page2/three.png"); b.close()
