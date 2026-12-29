"""desk.py light|dark: Settings and the Post sheet on the owner's own window (1504 by 744), today and the new."""
import io, json, pathlib, sys
sys.path[:0] = ["/home/user/skribl-live-demo/harness"]; import waits
from PIL import Image
from playwright.sync_api import sync_playwright
S = pathlib.Path("/tmp/claude-0/s/327586703794/scratchpad"); th = sys.argv[1]; UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/143.0.0.0 Safari/537.36 Edg/143.0.0.0"
ck = json.load(open(S / "owner_ck.json"))["desk"]; art = json.load(open(S / "mk/art.json"))
def save(p, name, clip=None):
    assert "resting" not in p.title().lower(), p.title()
    clip = {"x": 380, "y": 0, "width": 992, "height": 744} if "set" in name else {"x": 380, "y": 0, "width": 744, "height": 744}
    im = Image.open(io.BytesIO(p.screenshot(clip=clip) if clip else p.screenshot())).convert("RGB"); im.save(S / f"mk/img/{name}-{th}.webp", quality=86, method=6); print(name, th, im.size, flush=True)
with sync_playwright() as pw:
    b = pw.chromium.launch(); c = b.new_context(viewport={"width": 1504, "height": 744}, device_scale_factor=1.5, color_scheme=th, user_agent=UA)
    c.add_init_script("try { localStorage.setItem('skribl_theme_v1', '%s'); localStorage.setItem('skribl.hello.v1','1'); localStorage.setItem('skribl_hints_off_v1','1'); localStorage.setItem('blooby.splash.v1','1'); sessionStorage.setItem('blooby.splash.launch','1'); } catch (e) {}" % th)
    c.add_cookies(ck + [{"name": "social_try_names", "value": "names", "url": f"http://localhost:{q}"} for q in (5002, 5003)])
    p = c.new_page(); p.set_default_timeout(15000)
    for name, url in (("desk-set-now", "http://localhost:5002/you"), ("desk-set-a", "http://localhost:5003/you/watching")):
        p.goto(url)
        for _ in range(8):
            if "resting" not in p.title().lower(): break
            p.wait_for_timeout(500); p.goto(url)
        p.wait_for_timeout(700); print("  high:", p.evaluate("() => document.documentElement.scrollHeight")); save(p, name)
    for name, url in (("desk-post-now", "http://localhost:5002/skribl-pad"), ("desk-post-a", "http://localhost:5003/skribl-pad?lines=a")):
        p.goto(url); p.wait_for_function(waits.EDITOR_UP); p.evaluate("(p) => { loadSkribl(p); }", art); p.wait_for_function("() => (window.bloob || bloob).kept()"); p.wait_for_timeout(500); p.evaluate("() => { if (window.SkriblName && SkriblName.set) SkriblName.set('Our cat, first try'); }")
        p.locator("#postBtn").click(); p.wait_for_function("() => { const n = document.getElementById('postName'); return n && !n.hidden && n.getBoundingClientRect().width > 0 && [...document.querySelectorAll('#postComes .post-comes-pic')].every((e) => e.firstElementChild); }"); p.wait_for_timeout(900)
        print("  sheet:", p.evaluate("() => { const s = document.getElementById('postSheet'); return [s.clientHeight, s.scrollHeight]; }")); save(p, name)
        if name.endswith("-a"): p.locator('[data-line="words"]').click(); p.wait_for_timeout(1300); save(p, "desk-post-a-words")
    b.close()
