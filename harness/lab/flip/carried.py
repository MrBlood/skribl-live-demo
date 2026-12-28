"""The drawer opened and shut beside the paper, twenty times, read on every frame at a sixty-fourth of a pixel: is it ever carried back? argv: port tag"""
import sys, json
from playwright.sync_api import sync_playwright
port,tag=sys.argv[1:3]
GO="""(open) => new Promise((ok) => { const f=document.querySelector('.canvas-wrap'), out=[], sets=[]; const mo=new MutationObserver(()=>sets.push([+performance.now().toFixed(0), f.style.left])); mo.observe(f,{attributes:true,attributeFilter:['style']});
  const t0=performance.now(); _padDrawerCtl.open(open ? 'draw' : null); const go=()=>{ out.push(f.getBoundingClientRect().left); if (performance.now()-t0<760) requestAnimationFrame(go); else { mo.disconnect(); ok([out, sets.map(s=>[Math.round(s[0]-t0), s[1]])]); } }; requestAnimationFrame(go); })"""
with sync_playwright() as p:
    b=p.chromium.launch(); bad=0; worst=0; mid=0
    for w in (1366,1365,1281,1440,1200):
        c=b.new_context(viewport={"width":w,"height":860}); c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {}"); pg=c.new_page(); pg.goto(f"http://127.0.0.1:{port}/skribl-pad"); pg.wait_for_function("() => window.__skriblBoot && !document.getElementById('modeTab').hidden"); pg.wait_for_timeout(700)
        for k in range(4):
            for way in (True, False):
                xs,sets=pg.evaluate(GO,way); s=-1 if way else 1
                back=max([ (a-c_)*s for a,c_ in zip(xs,xs[1:]) ]+[0]); worst=max(worst,back); bad+=back>.05; mid+=sum(1 for t,_ in sets if 20<t<285)
        c.close()
    print(tag, "glides that went back:", bad, "of 40; the furthest", round(worst,3), "px; the paper nudged while it was carried", mid, "times"); b.close()
