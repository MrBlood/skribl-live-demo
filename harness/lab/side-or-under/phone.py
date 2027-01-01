"""The Pad on the owner's phone, as it is: the page the app is given, 402 by 812."""
import sys, math
sys.argv = ["x", "pad", sys.argv[1]]
src = open("mock.py").read().split('if __name__ == "__main__":')[0]; exec(src)
with sync_playwright() as p:
    b = p.chromium.launch(); c = b.new_context(viewport={"width": 402, "height": 812}, device_scale_factor=3, is_mobile=True, has_touch=True, color_scheme=TH, reduced_motion="reduce")
    c.add_init_script("try { localStorage.setItem('skribl.hints', 'off'); } catch (e) {}")
    pg = c.new_page(); pg.goto("http://127.0.0.1:5001/skribl-pad"); pg.wait_for_function(waits.EDITOR_UP, polling=50); pg.wait_for_timeout(1000)
    pg.evaluate("() => document.documentElement.style.setProperty('--home-bar', '34px')"); pg.wait_for_timeout(300)
    draw(pg); pg.wait_for_timeout(700); pg.screenshot(path=f"{OUT}phone-{TH}.png"); print("phone", TH); b.close()
