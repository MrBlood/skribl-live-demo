"""The quiet player's page, pressed in the iPhone's engine: its line at rest, opened by a finger and closed again, its controls stepping back, ten in a row. python3 press_quiet.py [webkit|chromium]"""
import base64, io, os, sys
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); ENG = sys.argv[1] if len(sys.argv) > 1 else "webkit"
FINGER = """([n, pts]) => new Promise((ok) => { const el = DEMO.all[n].el.querySelector('.line'), r = el.getBoundingClientRect(), at = (f) => ({ clientX: r.left + f * r.width, clientY: r.top + r.height / 2 }), seen = [], ev = (t, f) => el.dispatchEvent(new PointerEvent(t, { bubbles: true, cancelable: true, pointerId: 7, pointerType: 'touch', isPrimary: true, ...at(f) }));
  ev('pointerdown', pts[0]); let i = 1; (function go() { seen.push(DEMO.state().open); if (i < pts.length) { ev('pointermove', pts[i++]); requestAnimationFrame(go); } else { const k = DEMO.state().k; ev('pointerup', pts[pts.length - 1]); setTimeout(() => ok({ open: Math.max(...seen), k, closed: DEMO.state().open }), 1100); } })(); })"""
with sync_playwright() as pw:
    b = getattr(pw, ENG).launch(); c = b.new_context(**{**pw.devices["iPhone 15"], "viewport": {"width": 402, "height": 740}}); q = c.new_page(); errs, pics = [], []
    q.on("pageerror", lambda e: errs.append(str(e)[:300])); q.goto("file://" + HERE + "/quiet/index.html"); q.wait_for_timeout(900); s = lambda: q.evaluate("() => DEMO.state()"); say = lambda w, ok, v="": print(("ok   " if ok else "NOT  ") + w, v, flush=True)
    a = s(); q.wait_for_timeout(700); z = s(); say("it plays by itself, its line plain", z["t"] > a["t"] + 300 and z["open"] == 0, (a["t"], z["t"])); pics.append(q.screenshot())
    z = q.evaluate(FINGER, [0, [.1 + .02 * i for i in range(26)]]); say("a finger on the line opens it, the drawing goes where the finger is, and let go it closes", z["open"] > .9 and abs(z["k"] - .6) < .04 and z["closed"] < .02, z)
    q.evaluate("() => { const s = DEMO.all[0]; s.playing = false; s.face(); s.want = s.open = 1; s.wake(); s.show(); }"); q.wait_for_timeout(120); pics.append(q.screenshot()); q.evaluate("() => { const s = DEMO.all[0]; s.want = 0; s.playing = true; s.face(); }")
    q.wait_for_timeout(4200); say("left alone, all of it steps back", s()["rests"]); pics.append(q.screenshot()); q.touchscreen.tap(200, 300); q.wait_for_timeout(500); z = s(); say("a tap on the drawing: it waits, and the controls are back", not z["playing"] and not z["rests"])
    for n in range(1, 10): q.evaluate("(n) => document.getElementById('all').scrollTo({ top: DEMO.all[n].el.offsetTop, behavior: 'instant' })", n); q.wait_for_timeout(420); z = s(); (say(f"number {n + 1} begins as it comes", z["n"] == n and z["playing"]) if n in (1, 5, 9) else None); (pics.append(q.screenshot()) if n in (3, 5, 9) else None)
    say("nothing wider than the phone", q.evaluate("() => document.documentElement.scrollWidth <= innerWidth")); say("no error", not errs, errs); b.close()
from PIL import Image
ims = [Image.open(io.BytesIO(p)).convert("RGB") for p in pics]; ims = [m.resize((402, round(m.height * 402 / m.width)), Image.LANCZOS) for m in ims]; o = Image.new("RGB", (412 * len(ims) - 10, ims[0].height), "#777"); [o.paste(m, (412 * k, 0)) for k, m in enumerate(ims)]
f = io.BytesIO(); o.save(f, "JPEG", quality=84); t = base64.b64encode(f.getvalue()).decode(); print("PICTURE webkit-quiet"); [print("PIC|" + t[k:k + 3000]) for k in range(0, len(t), 3000)]; print("ENDPICTURE", flush=True)
