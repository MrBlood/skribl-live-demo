"""The words' side: its three at the side, and underneath as they already are in a smaller window."""
import sys
sys.path[:0] = ["/home/user/skribl-live-demo", "/home/user/skribl-live-demo/harness"]
import waits
from playwright.sync_api import sync_playwright
NOTABS = "(() => { let v; Object.defineProperty(window, 'SkriblChromeFit', { configurable: true, get: () => v, set: (x) => { v = x; if (x && x.tabs) x.tabs = () => { document.documentElement.classList.remove('side-tabs-on'); return false; }; } }); })()"
TH = sys.argv[1]; OUT = "/tmp/claude-0/s/530479438032/scratchpad/side/pics/"
with sync_playwright() as p:
    b = p.chromium.launch()
    for what in ("side", "under"):
        c = b.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2, color_scheme=TH, reduced_motion="reduce")
        c.add_init_script("try { localStorage.setItem('skribl.hints', 'off'); } catch (e) {}")
        if what != "side": c.add_init_script(NOTABS)
        pg = c.new_page(); pg.goto("http://127.0.0.1:5001/skribl-pad"); pg.wait_for_function(waits.EDITOR_UP, polling=50); pg.wait_for_timeout(1200)
        pg.get_by_text("Bloob", exact=True).first.click(); pg.wait_for_timeout(1200)
        pg.keyboard.type("The moon came up\nand nobody said a word.", delay=12); pg.wait_for_timeout(500)
        if what == "side": pg.click('#sideTabs [data-drawer="blstyle"]')
        else: pg.click("#blStyleBtn")
        pg.mouse.move(1436, 896); pg.wait_for_timeout(800); pg.screenshot(path=f"{OUT}bloob-{TH}-1440-{what}-style.png"); print("bloob", TH, what); c.close()
    b.close()
