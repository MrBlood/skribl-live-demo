"""How evenly this machine's browser gives a page its frames, with nothing of ours on it: a bare page, a small canvas drawn on every frame, a mouse pressed half way.
If a bare page's frames stop for as long as a face's lid was seen to wait, the wait is the machine's."""
import json, sys
from playwright.sync_api import sync_playwright
PAGE = "<!doctype html><canvas width=336 height=336></canvas><script>const g=document.querySelector('canvas').getContext('2d');window.at=[];window.down=0;addEventListener('pointerdown',()=>{window.down=performance.now()});(function f(t){window.at.push([t||0,performance.now()]);g.fillStyle='hsl('+(at.length*9)%360+' 60% 60%)';g.fillRect(0,0,336,336);requestAnimationFrame(f)})()</script>"
with sync_playwright() as p:
    b = p.webkit.launch()
    for i in range(4):
        c = b.new_context(viewport={"width": 1280, "height": 860}); pg = c.new_page(); pg.set_content(PAGE); pg.wait_for_timeout(1500)
        pg.mouse.move(80, 80); pg.mouse.down(); pg.wait_for_timeout(1500); pg.mouse.up()
        v = pg.evaluate("() => { const a = window.at, gaps = a.slice(1).map((q, i) => [Math.round(q[1] - a[i][1]), Math.round(a[i][1])]).filter((g) => g[0] > 40), next = a.find((q) => q[1] > window.down); return { frames: a.length, ms: Math.round(a[a.length - 1][1] - a[0][1]), gaps: gaps, down: Math.round(window.down), next: next && Math.round(next[1] - window.down) }; }")
        print(json.dumps(v), flush=True); c.close()
    b.close()
