"""press.py PAGE OUT light|dark [settings|post|rest]: "Two big menus, made small" pressed as a person would, row by row. ENG=webkit is the iPhone's engine; PRINT=1 sends the pictures back in the log. It ends red if anything is wrong."""
import base64, glob, http.server, io, os, sys, threading
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
D, OUT, TH, WHICH = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3], (sys.argv[4] if len(sys.argv) > 4 else "all"); os.makedirs(OUT, exist_ok=True); bad, rows, ERR = [], [0], []
def ok(name, yes, more=""):
    rows[0] += 1; print(("  ok  " if yes else "  NOT ") + name + ("" if yes else "   " + str(more)[:400]), flush=True)
    if not yes: bad.append(name)
class Q(http.server.SimpleHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    def __init__(s, *a, **k): super().__init__(*a, directory=D, **k)
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Q); threading.Thread(target=srv.serve_forever, daemon=True).start()
UP = "() => { const f = [...document.querySelectorAll('.phone iframe')].filter((e) => e.style.display !== 'none')[0]; return !!f && f.style.opacity === '1'; }"
PLACES = [("Notifications", "Notifications"), ("Watching", "Watching"), ("Your posts", "Your posts"), ("Muted and blocked", "Muted and blocked"), ("Passkeys", "Passkeys"), ("Signed in", "Signed in")]
def unlike(a, b):
    d = ImageChops.difference(a, b.resize(a.size)).convert("L").resize((200, 150)); return sum(1 for v in d.tobytes() if v > 26) / 300
with sync_playwright() as pw:
    b = getattr(pw, os.environ.get("ENG", "chromium")).launch(); c = b.new_context(viewport={"width": 402, "height": 1180}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme=TH); p = c.new_page(); p.set_default_timeout(20000); p.on("pageerror", lambda e: ERR.append(str(e)[:260]))
    def see(n): p.screenshot(path=f"{OUT}/{n}-{TH}.png")
    def frame(): return p.evaluate_handle("() => [...document.querySelectorAll('.phone iframe')].filter((e) => e.style.display !== 'none')[0]").as_element().content_frame()
    def way(n):
        p.locator(f'.seg [data-way="{n}"]').tap(); p.wait_for_function(UP, timeout=40000); p.wait_for_timeout(500); return frame()
    p.goto(f"http://127.0.0.1:{srv.server_port}/index.html" + ("?dark=1" if TH == "dark" else ""), wait_until="load"); wrong = lambda: p.evaluate("() => HEARD.filter((m) => m.error).map((m) => m.from + ': ' + m.error)")
    if WHICH in ("all", "settings"):
        print("\nSettings", TH); p.evaluate("() => DECK.go(0)"); p.wait_for_function(UP, timeout=40000)
        f = way("now"); w = f.evaluate("() => [innerWidth, innerHeight, document.documentElement.getAttribute('data-theme'), document.querySelectorAll('.acct .panel').length]"); ok("today's: the phone is 402 by 812, in the right light, eleven cards", w == [402, 812, TH, 11], w); see("set-now")
        f = way("a"); z = f.evaluate("() => { const nav = document.querySelector('nav.nav').getBoundingClientRect().top; return { rows: document.querySelectorAll('.set-list .set-row').length, cut: [...document.querySelectorAll('.set-row .how-words b, .set-row .how-words span')].filter((e) => e.scrollWidth > e.clientWidth + 1).map((e) => e.textContent), out: Math.round(document.querySelector('.set-list form').getBoundingClientRect().bottom - nav), high: [...document.querySelectorAll('.set-row')].map((e) => Math.round(e.getBoundingClientRect().height)) }; }")
        ok("A: the list is all on the screen, to Sign out; no word cut; each row a finger's height", z["rows"] == 8 and not z["cut"] and z["out"] <= 0 and min(z["high"]) >= 44, z); see("set-a")
        for name, title in PLACES:
            f.locator(".set-row", has_text=name).first.tap(); f.wait_for_function("(t) => { const e = document.querySelector('.top-title'); return document.readyState === 'complete' && e && e.textContent.trim() === t; }", arg=title); p.wait_for_timeout(450)
            z = f.evaluate("() => { const nav = document.querySelector('nav.nav').getBoundingClientRect().top, c = [...document.querySelectorAll('.set-page .panel')].filter((e) => e.getClientRects().length); return { long: Math.round(c.pop().getBoundingClientRect().bottom - nav), list: !!document.querySelector('.set-list').getClientRects().length, theme: document.documentElement.getAttribute('data-theme'), pills: [...document.querySelectorAll('.set-page .theme-switch')].filter((e) => e.getClientRects().length && !e.hasAttribute('data-pill')).length }; }")
            ok(f"{name} opens as a page of its own, about a screen at most, its pills in place", not z["list"] and z["long"] <= 131 and z["theme"] == TH and not z["pills"], z)
            if name == "Watching":
                f.locator('[data-wt-switch="start"] [data-choice="drawn"]').tap(); p.wait_for_timeout(450); z = f.evaluate("() => { const s = document.querySelector('[data-wt-switch=\"start\"]'), a = s.querySelector('.theme-pill').getBoundingClientRect(), b = s.querySelector('[aria-pressed=\"true\"]'), r = b.getBoundingClientRect(); return [b.textContent.trim(), Math.round(a.left - r.left), Math.round(a.width - r.width), s.parentNode.querySelector('[data-wt-say]').textContent.slice(0, 13)]; }"); ok("...a pill slides to what is touched, and its line says so", z[0] == "As drawn" and abs(z[1]) <= 1 and abs(z[2]) <= 1 and z[3] == "Every drawing", z); see("set-a-watching")
            if name == "Notifications": see("set-a-notifications")
            f.locator(".top-back").tap(); f.wait_for_function("() => document.readyState === 'complete' && document.querySelector('.top-title').textContent.trim() === 'Settings'"); p.wait_for_timeout(250)
        ok("...and its arrow comes back to the list, each time", f.evaluate("() => !!document.querySelector('.set-list').getClientRects().length"))
        f.locator(".set-row", has_text="Running Blooby").tap(); p.wait_for_timeout(300); ok("a row that leads out of the picture says so", "Running Blooby" in p.locator(".said.up").text_content())
        other = "dark" if TH == "light" else "light"; f.locator(f'[data-theme-switch] [data-choice="{other}"]').tap(); p.wait_for_timeout(700); ok("Theme turns the phone and the page round it", f.evaluate("() => document.documentElement.getAttribute('data-theme')") == other and p.evaluate("() => document.documentElement.classList.contains('dark')") == (other == "dark")); f.locator(f'[data-theme-switch] [data-choice="{TH}"]').tap(); p.wait_for_timeout(700); ok("...and back", f.evaluate("() => document.documentElement.getAttribute('data-theme')") == TH and p.evaluate("() => document.documentElement.classList.contains('dark')") == (TH == "dark"))
        f = way("b")
        for k in ("watching", "posts", "passkeys"):
            f.locator(f'[data-set="{k}"]').tap(); p.wait_for_timeout(900); z = f.evaluate("(k) => { const o = [...document.querySelectorAll('[data-set]')].filter((e) => e.getAttribute('aria-expanded') === 'true').map((e) => e.getAttribute('data-set')), q = document.getElementById('set-' + k); return { open: o, tall: q.offsetHeight, shown: [...document.querySelectorAll('.set-fold:not([hidden])')].length, pills: [...q.querySelectorAll('.theme-switch')].filter((e) => !e.hasAttribute('data-pill')).length }; }", k); ok(f"B: {k} opens right there, and only it", z["open"] == [k] and z["tall"] > 200 and z["shown"] == 1 and not z["pills"], z)
            if k == "watching": see("set-b-watching")
        ok("...and the page round the phone stays where it is", p.evaluate("() => scrollY") == 0, p.evaluate("() => scrollY"))
        ok("nothing went wrong inside", not wrong(), wrong())
    if WHICH in ("all", "post"):
        print("\nThe Post sheet", TH); p.evaluate("() => { HEARD.length = 0; DECK.go(1); }"); p.wait_for_function(UP, timeout=60000); p.wait_for_timeout(600)
        FITS = "() => { const s = document.getElementById('postSheet'), f = document.getElementById('postFoot').getBoundingClientRect(), v = document.getElementById('postPreview').getBoundingClientRect(), r = [...document.querySelectorAll('.post-line-room:not([hidden])')][0], q = r && r.getBoundingClientRect(); return { sheet: s.scrollHeight - s.clientHeight, picture: [Math.round(v.top), Math.round(v.width), Math.round(v.height)], room: q ? Math.round(f.top - q.bottom) : null, theme: document.documentElement.getAttribute('data-theme') }; }"
        SAYS = "() => Object.fromEntries([...document.querySelectorAll('[data-line]')].filter((e) => e.getClientRects().length).map((e) => [e.dataset.line, e.querySelector('.post-line-says').textContent]))"
        f = frame(); z = f.evaluate(FITS); ok("A: all of it is on the screen, the drawing the whole width", z["sheet"] <= 1 and z["picture"][1] == 350 and z["theme"] == TH, z); says = f.evaluate(SAYS); ok("...each line says what is picked", says == {"words": "Go with it · Ink", "wrap": "The finished drawing", "speed": "Auto", "plays": "Once"}, says); see("post-a")
        shot = lambda: (lambda r: Image.open(io.BytesIO(p.screenshot(clip={"x": r["x"] + 4, "y": r["y"] + 4, "width": r["width"] - 8, "height": r["height"] - 8}))).convert("RGB"))(f.locator("#postPreview").bounding_box())
        line = lambda k: f.locator(f'[data-line="{k}"]')
        line("words").tap(); p.wait_for_timeout(1100); z = f.evaluate(FITS); ok("Its words opens where it is, in sight, and the drawing is still whole", z["room"] is not None and z["room"] >= -2 and z["picture"][0] >= 12, z); see("post-a-words"); before = shot()
        f.locator('#postComes [data-comes="tide"]').tap(); p.wait_for_timeout(1000); mid = shot(); f.wait_for_function("() => { const w = document.querySelector('.post-words'); return w && !w.hidden && !document.querySelector('.skribl-lift'); }", timeout=30000); p.wait_for_timeout(500); after = shot(); ok("the tide, picked, is shown on the drawing, and the line says so", unlike(before, mid) > 8 and unlike(before, after) > 4 and f.evaluate(SAYS)["words"] == "Go with it · Tide", [unlike(before, mid), unlike(before, after), f.evaluate(SAYS)]); see("post-a-tide")
        f.locator("#postName").tap(); f.wait_for_function("() => { const w = document.querySelector('.post-words'); return w.hidden && !document.querySelector('.skribl-lift'); }", timeout=30000); p.wait_for_timeout(400); ok("...touched, your name brings the drawing back", unlike(before, shot()) < 1.5, unlike(before, shot()))
        f.locator('#postItsBloobSeg [data-who="me"]').tap(); p.wait_for_timeout(600); ok("Just for me, and the line says so", f.evaluate(SAYS)["words"] == "Just for you", f.evaluate(SAYS)); f.locator('#postItsBloobSeg [data-who="all"]').tap(); p.wait_for_timeout(500)
        line("wrap").tap(); p.wait_for_timeout(1100); z = f.evaluate("() => [...document.querySelectorAll('[data-line]')].filter((e) => e.getAttribute('aria-expanded') === 'true').map((e) => e.dataset.line)"); ok("Before Play opens, and Its words folds away", z == ["wrap"], z); y = f.evaluate(FITS); ok("...the drawing is whole over its slider", y["picture"][0] >= 11 and y["room"] >= -2, y); whole = shot()
        for _ in range(6): f.locator("#postWrapBack").tap()
        p.wait_for_timeout(700); ok("a step back changes the drawing, and the line says when", unlike(whole, shot()) > .2 and " of " in f.evaluate(SAYS)["wrap"], [unlike(whole, shot()), f.evaluate(SAYS)]); see("post-a-wrap")
        f.locator('#postWrapMode [data-mode="paper"]').tap(); p.wait_for_timeout(1500); ok("wrapping paper, over the drawing, by its name", unlike(whole, shot()) > 8 and "paper" in f.evaluate(SAYS)["wrap"], f.evaluate(SAYS)); see("post-a-paper"); f.locator('#postWrapMode [data-mode="moment"]').tap(); p.wait_for_timeout(700)
        line("speed").tap(); p.wait_for_timeout(1100); f.locator('#postSpeedSeg [data-speed="drawn"]').tap(); p.wait_for_timeout(600); ok("Viewers start at: As drawn, and the line says so", f.evaluate(SAYS)["speed"] == "As drawn", f.evaluate(SAYS)); z = f.evaluate(FITS); ok("...all of it in sight", z["room"] >= -2 and z["picture"][0] >= 11, z)
        line("plays").tap(); p.wait_for_timeout(1100); f.locator('#postPlaysSeg [data-plays="loop"]').tap(); p.wait_for_timeout(600); ok("Plays: On a loop, and the line says so", f.evaluate(SAYS)["plays"] == "On a loop", f.evaluate(SAYS)); z = f.evaluate(FITS); ok("...all of it in sight", z["room"] >= -2 and z["picture"][0] >= 11, z); line("plays").tap(); p.wait_for_timeout(900); z = f.evaluate(FITS); ok("touched again it folds, and all of the sheet is on the screen again", z["sheet"] <= 1, z)
        ok("nothing went wrong inside", not wrong(), wrong()); p.evaluate("() => { HEARD.length = 0; }"); f = way("b"); z = f.evaluate(FITS); p0 = z["picture"]; moved = []
        for k in ("wrap", "speed", "plays", "words"): line(k).tap(); p.wait_for_timeout(700); moved.append(f.evaluate(FITS)["picture"])
        ok("B: nothing moves from one to the next", all(m == p0 for m in moved), [p0, moved]); see("post-b"); f = way("now"); z = f.evaluate(FITS); ok("today's: some of it is out of sight", z["sheet"] > 300, z); see("post-now"); ok("nothing went wrong inside", not wrong(), wrong())
    if WHICH in ("all", "rest"):
        print("\nThe rest", TH); p.evaluate("() => DECK.go(2)"); p.wait_for_function("() => { const i = [...document.querySelectorAll('.desk img')]; return i.length === 5 && i.every((e) => e.complete && e.naturalWidth > 900); }"); p.locator(".shot").first.tap(); ok("the desk's five pictures are there, and one touched is larger", p.evaluate("() => document.querySelector('.shot img').getBoundingClientRect().height > 600")); see("desk"); p.evaluate("() => DECK.go(3)"); p.wait_for_timeout(300); ok("the last screen fits its width", p.evaluate("() => document.documentElement.scrollWidth") == 402); see("pick")
        p.evaluate("() => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = '124%'; DECK.go(0); }"); p.wait_for_function(UP, timeout=40000); H = "() => [...document.querySelectorAll('.set-row b, .theme-words h2')].map((e) => Math.round(e.getBoundingClientRect().height * 10) / 10)"; f = frame(); h = f.evaluate(H); f.evaluate("() => { document.documentElement.style.webkitTextSizeAdjust = document.body.style.webkitTextSizeAdjust = '124%'; }"); p.wait_for_timeout(400); ok("the phone's words keep their size where a phone sets a page's larger", h == f.evaluate(H), [h, f.evaluate(H)]); ok("...and the page still fits its width", p.evaluate("() => document.documentElement.scrollWidth") == 402); see("settings-124")
    ok("no error on the page", not ERR, ERR); b.close()
print(f"\n{rows[0]} rows, {len(bad)} wrong" + ("" if not bad else ": " + "; ".join(bad)))
if os.environ.get("PRINT"):
    f = sorted(glob.glob(OUT + f"/*-{TH}.png"))
    for i in range(0, len(f), 4):
        ims = [Image.open(x).convert("RGB") for x in f[i:i + 4]]; ims = [m.resize((402, round(m.height * 402 / m.width)), Image.LANCZOS) for m in ims]; s = Image.new("RGB", (410 * len(ims) - 8, max(m.height for m in ims)), "#777"); [s.paste(m, (410 * k, 0)) for k, m in enumerate(ims)]
        o = io.BytesIO(); s.save(o, "JPEG", quality=80); t = base64.b64encode(o.getvalue()).decode(); print("PICTURE " + "+".join(os.path.basename(x)[:-4] for x in f[i:i + 4])); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
sys.exit(1 if bad or not rows[0] else 0)
