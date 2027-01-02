import sys
from playwright.sync_api import sync_playwright
O="/tmp/claude-0/s/828744287579/scratchpad/halo/"
with sync_playwright() as p:
    b=p.chromium.launch(); c=b.new_context(viewport={"width":402,"height":740},device_scale_factor=2,is_mobile=True,has_touch=True); q=c.new_page(); errs=[]; q.on("pageerror",lambda e: errs.append(str(e)))
    q.goto("file://"+O+"quiet/index.html"); q.wait_for_timeout(1500); s=lambda: q.evaluate("() => DEMO.state()"); print(s())
    at=lambda n,k,o=0: q.evaluate("([n,k,o]) => { const s=DEMO.all[n]; document.getElementById('all').scrollTo({top:s.el.offsetTop,behavior:'instant'}); return new Promise((ok)=>setTimeout(()=>{ s.playing=false; s.face(); s.t=s.d.T*k; s.want=o; s.open=o; s.wake(); s.show(); setTimeout(()=>ok(1),300); },250)); }",[n,k,o])
    shots=[]
    def shot(n): q.screenshot(path=O+f"q_{n}.png"); shots.append(O+f"q_{n}.png")
    at(0,.55); shot("a"); at(0,.55,1); shot("b"); at(1,.7); shot("c"); at(3,.75,1); shot("d"); at(4,.8); shot("e"); at(5,1,1); shot("f"); at(6,.9); shot("g"); at(7,1); shot("h"); at(8,.6,1); shot("i"); at(9,.5); shot("j")
    # a finger on the line: it opens, and closes when let go
    at(0,.2); q.evaluate("() => { const s=DEMO.all[0]; s.want=0; s.playing=true; s.face(); }"); d=c.new_cdp_session(q); r=q.evaluate("() => { const r=DEMO.all[0].el.querySelector('.line').getBoundingClientRect(); return [r.left,r.top,r.width,r.height]; }"); y=r[1]+33
    d.send("Input.dispatchTouchEvent",{"type":"touchStart","touchPoints":[{"x":r[0]+40,"y":y}]}); o=[]
    for i in range(20): q.wait_for_timeout(16); d.send("Input.dispatchTouchEvent",{"type":"touchMove","touchPoints":[{"x":r[0]+40+i*9,"y":y}]}); o.append(s()["open"])
    d.send("Input.dispatchTouchEvent",{"type":"touchEnd","touchPoints":[]}); z=[]
    for i in range(20): q.wait_for_timeout(30); z.append(s()["open"])
    print("opens", o[::3], "closes", z[::3], "at", round(s()["k"],3)); q.wait_for_timeout(3600); print("the controls step back:", s()); shot("k"); q.touchscreen.tap(200,300); q.wait_for_timeout(500); print("a tap on the drawing:", s())
    fps=q.evaluate("() => new Promise((ok)=>{ const s=DEMO.all[0]; s.playing=true; s.want=s.open=1; s.held=false; let n=0,t0=performance.now(); (function f(t){ n++; s.want=1; if(t-t0<1000) requestAnimationFrame(f); else ok(n); })(t0); })"); print("frames in a second, the line open:", fps, "errors", errs); b.close()
from PIL import Image
ims=[Image.open(x).convert("RGB").resize((301,555)) for x in shots]; w=Image.new("RGB",(6*311,2*565),"#888")
for i,m in enumerate(ims): w.paste(m,((i%6)*311,(i//6)*565))
w.save(O+"q_look.png")
