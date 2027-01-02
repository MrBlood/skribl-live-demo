from playwright.sync_api import sync_playwright
O="/tmp/claude-0/s/828744287579/scratchpad/halo/"
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,kw,th in (("phone-light",dict(viewport={"width":402,"height":812},device_scale_factor=2,is_mobile=True,has_touch=True),"light"),("phone-dark",dict(viewport={"width":402,"height":812},device_scale_factor=1,is_mobile=True,has_touch=True),"dark"),("desk",dict(viewport={"width":1100,"height":800}),"light")):
        c=b.new_context(color_scheme=th,**kw); q=c.new_page(); q.goto("file://"+O+(__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "page") + "/index.html"); q.evaluate("() => { document.body.style.webkitTextSizeAdjust='124%'; }"); q.wait_for_timeout(300)
        print(n, q.evaluate("() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight, [...document.images].every((i) => i.naturalWidth > 0)]")); q.screenshot(path=O+f"{(__import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "page")}-{n}.png", full_page=True); c.close()
    b.close()
