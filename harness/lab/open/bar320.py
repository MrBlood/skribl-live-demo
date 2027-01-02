from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for path in ('/skribl-pad','/flip'):
        c=b.new_context(viewport={"width":320,"height":640},device_scale_factor=2,is_mobile=True,has_touch=True); pg=c.new_page(); pg.goto(f"http://127.0.0.1:5011{path}"); pg.wait_for_timeout(1200)
        print(path, pg.evaluate("() => { const bar = document.getElementById('toolBar') || document.querySelector('.flip-tools'); return [...bar.querySelectorAll('button')].filter((b) => b.getClientRects().length).map((b) => [b.id || b.className, Math.round(b.getBoundingClientRect().left)]); }")); c.close()
    b.close()
