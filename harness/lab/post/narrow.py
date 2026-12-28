import json, sqlite3, sys
from playwright.sync_api import sync_playwright
F="/tmp/claude-0/s/863979594509/scratchpad/practice"; OUT="/tmp/claude-0/s/863979594509/scratchpad/narrow/"; import os; os.makedirs(OUT,exist_ok=True)
base=json.load(open(F+"/site.json"))["base"]; st=json.load(open(F+"/STATE.json")); N=json.load(open("/tmp/claude-0/s/863979594509/scratchpad/look/nice.json"))["mira"]
sid=sqlite3.connect(F+"/site.db").execute("select skribl_id from social_posts where public_id=?",(N,)).fetchone()[0]
ASK="() => [...document.querySelectorAll('[data-skribl-two]')].filter((t) => t.getClientRects().length).slice(0,3).map((t) => { const e = t.nextElementSibling, r = e.getBoundingClientRect(), q = t.getBoundingClientRect(); return { paper: [r.width, r.height].map(Math.round), radius: getComputedStyle(e).borderTopLeftRadius, tabs: Math.round(q.width), room: +((r.width - q.width) / 2).toFixed(1) }; })"
with sync_playwright() as p:
    b=p.chromium.launch()
    for name,vp in (("side",(874,402)),("small",(320,568)),("own",(402,812)),("desk",(1280,800)),("lowdesk",(1024,500))):
        phone=name in ("side","small","own")
        c=b.new_context(viewport={"width":vp[0],"height":vp[1]},device_scale_factor=2,is_mobile=phone,has_touch=phone,color_scheme="dark"); c.add_cookies(st["people"]["juno"]["cookies"]); g=c.new_page(); g.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
        for place,url in (("link","/s/"+sid),("post","/p/"+N),("home","/?feed=everyone"),("toob","/watch?show=everyone&start="+N)):
            g.goto(base+url); g.wait_for_timeout(1500)
            if place=="home": g.evaluate("(id) => { const e = document.querySelector('.post-card[data-post=\"' + id + '\"]'); if (e) e.scrollIntoView({ block: 'center' }); }", N); g.wait_for_timeout(300)
            if place=="post" and name=="side": pass
            print(name,place,json.dumps(g.evaluate(ASK))); g.screenshot(path=OUT+f"{name}-{place}.png")
            if place in ("post","toob"):
                f=g.query_selector(".post-art .skribl-inline-line:not([hidden]) .skribl-inline-full, .wt-slide .skribl-inline-full")
                if f:
                    try:
                        g.evaluate("() => { const f = [...document.querySelectorAll('.skribl-inline-full')].filter((e) => e.getClientRects().length)[0]; f && f.click(); }"); g.wait_for_timeout(900); print(name,place,"full",json.dumps(g.evaluate(ASK))); g.screenshot(path=OUT+f"{name}-{place}-full.png")
                    except Exception as e: print("full",str(e)[:80])
        c.close()
    b.close()
