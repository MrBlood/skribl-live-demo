from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch()
    for port in (5001, 5011):
        c=b.new_context(viewport={"width":402,"height":812},device_scale_factor=2,is_mobile=True,has_touch=True); pg=c.new_page(); pg.goto(f"http://127.0.0.1:{port}/skribl-pad"); pg.wait_for_timeout(1200)
        print(port, pg.evaluate("""() => new Promise((ok) => { const g = document.getElementById('mirrorSeg'), out = [g.className, g.outerHTML.slice(0, 300)]; const on = g.querySelector('.on, .active'); on.classList.remove('on'); let n = 0; (function f() { out.push([g.hasAttribute('data-pill'), [...g.querySelectorAll('button')].map((b) => b.className + '/' + b.getAttribute('aria-pressed'))]); if (++n < 4) requestAnimationFrame(f); else ok(out); })(); })""")); c.close()
    b.close()
