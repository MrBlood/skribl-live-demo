"""The glide held at its first moment and its last, the whole paper and its tabs against the page as it stood and as it stays: phone (the paper on half a pixel) and desk. argv: engine base"""
import io, json, sys
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
ENG, B = sys.argv[1], sys.argv[2] + (sys.argv[3] if len(sys.argv) > 3 else '/skribl-pad'); FLIP = B.endswith('/flip'); WRAP = '.flip-wrap' if FLIP else '.canvas-wrap'
UP="() => window.__skriblBoot && (__skriblBoot.pad || __skriblBoot.flip) && !document.getElementById('modeTab').hidden"
HELD="""(to) => { const later = window.setTimeout; window.setTimeout = (f, ms, ...a) => later(f, ms === 980 ? 6e4 : ms, ...a); document.querySelector('.mode-side[data-side="' + to + '"]').click(); return new Promise((ok) => { const go = () => { const m = document.querySelector('.mode-move'); if (!m) return requestAnimationFrame(go); window.setTimeout = later; window.RUNS = document.getAnimations().filter((a) => a.effect.getTiming().duration === 480 && a.effect.getKeyframes().length > 20); RUNS.forEach((a) => { a.pause(); a.currentTime = 0; }); requestAnimationFrame(() => requestAnimationFrame(() => ok(RUNS.length))); }; go(); }); }"""
KW={'phone':dict(viewport={'width':402,'height':812},device_scale_factor=3,is_mobile=True,has_touch=True),'small':dict(viewport={'width':375,'height':667},device_scale_factor=2,is_mobile=True,has_touch=True),'desk':dict(viewport={'width':1281,'height':860},device_scale_factor=1)}
with sync_playwright() as pw:
    b=getattr(pw,ENG).launch()
    for name,kw in KW.items():
        c=b.new_context(**kw); p=c.new_page(); p.set_default_navigation_timeout(60000); p.goto(B); p.wait_for_function(UP)
        r=p.locator(WRAP).bounding_box(); m=p.mouse; m.move(r['x']+r['width']*.3,r['y']+r['height']*.3); m.down()
        for i in range(14): m.move(r['x']+r['width']*(.3+.03*i),r['y']+r['height']*(.3+.02*(i%5)))
        m.up(); p.evaluate('() => addFrame(true)') if FLIP else p.click('#recordBtn'); p.wait_for_timeout(2600)
        p.click('.mode-side[data-side="bloob"]'); p.wait_for_function("() => window.SkriblSides && SkriblSides.side()==='bloob' && !SkriblSides.moving()"); p.evaluate("() => { SkriblSides.words.put({ v:1, at:1, text:'Nobody asked her\\nShe came with the house', look:{} }); }"); p.wait_for_timeout(500)
        p.evaluate("() => document.activeElement.blur()"); p.wait_for_timeout(400)
        clip={'x':0,'y':r['y']-34,'width':kw['viewport']['width'],'height':r['height']+(260 if FLIP else 40)}
        shot=lambda: Image.open(io.BytesIO(p.screenshot(clip=clip))).convert('RGB')
        for to in ('skribl','bloob'):
            rest=shot(); n=p.evaluate(HELD,to); first=shot(); p.evaluate("() => new Promise((ok) => { RUNS.forEach((a) => { a.currentTime = 479.9; }); requestAnimationFrame(() => requestAnimationFrame(ok)); })"); last=shot(); p.evaluate("() => RUNS.forEach((a) => a.play())")
            p.wait_for_function("(t) => SkriblSides.side()===t && !SkriblSides.moving() && !document.querySelector('.mode-move')", arg=to); p.evaluate("() => { if (document.activeElement) document.activeElement.blur(); }"); p.wait_for_timeout(500); end=shot()
            def far(a,z):
                d=ImageChops.difference(a,z).convert('L'); return [d.getextrema()[1], sum(1 for v in d.getdata() if v>24), d.point(lambda v:255 if v>24 else 0).getbbox()]
            print(name, 'paper at', round(r['x'],2), round(r['y'],2), 'to', to, n, 'sets out', far(rest,first), 'lands', far(last,end))
        c.close()
    b.close()
