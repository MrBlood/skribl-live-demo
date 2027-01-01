"""The page as the owner meets it: their phone, its words at 124%, day and night; and a computer."""
from playwright.sync_api import sync_playwright
U = "file:///tmp/claude-0/s/530479438032/scratchpad/side/page/index.html"; O = "/tmp/claude-0/s/530479438032/scratchpad/side/"
with sync_playwright() as p:
    b = p.chromium.launch()
    for nm, kw, scale in (("phone-day", dict(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, color_scheme="light"), "124%"), ("phone-night", dict(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, color_scheme="dark"), "124%"), ("desk-day", dict(viewport={"width": 1280, "height": 900}, color_scheme="light"), None)):
        c = b.new_context(device_scale_factor=1, **kw); pg = c.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e))); pg.goto(U); pg.wait_for_timeout(400)
        if scale: pg.evaluate("(s) => { document.body.style.webkitTextSizeAdjust = s; }", scale); pg.wait_for_timeout(200)
        print(nm, pg.evaluate("() => [document.documentElement.scrollWidth, innerWidth, document.documentElement.scrollHeight, [...document.images].filter((i) => i.offsetParent && !i.naturalWidth).length, document.documentElement.className]"), errs)
        pg.screenshot(path=f"{O}look-{nm}.png", full_page=True)
        if nm == "desk-day": pg.click("[data-sky=night]"); pg.wait_for_timeout(300); print(" night pressed", pg.evaluate("document.documentElement.className"))
        c.close()
    b.close()
