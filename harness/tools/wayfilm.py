#!/usr/bin/env python3
"""A FILM OF HOW A DRAWING'S WORDS COME, in the owner's phone's own frame (402 by 812), for looking at and for sending before a way goes in (Dec 29, still water).

    python3 harness/tools/wayfilm.py FOLDER POST OUT.mp4 [--full] [--dark] [--as mira]

FOLDER is a practice Blooby's (harness/tools/practice_site.py, started from the tree that has the way); POST the id of a drawing there whose words come that
way: post one as a person does, on /skribl-pad, the way picked on the Post sheet. A finger touches the name, the words come, are read, and the drawing comes
back; with --full it has the whole screen, and the words stay. Beside OUT.mp4 is OUT.png, twelve of its moments in a row: look at that first.

THIRTY FRAMES A SECOND, AND EACH IS HELD: the page's own frames are given to it a sixtieth of a second at a time and painted, so a film is as smooth as the
way is, whatever this machine is doing. It is Chromium's: it says how a way looks, and nothing of an iPhone. Needs ffmpeg.
"""
import io
import json
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image
from playwright.sync_api import sync_playwright

HELD = """(() => { const R = window.requestAnimationFrame.bind(window), C = window.cancelAnimationFrame.bind(window), q = new Map(); let n = 1e9, now = 0; window.HOLD = false;
  window.requestAnimationFrame = (f) => window.HOLD ? (q.set(++n, f), n) : R(f); window.cancelAnimationFrame = (i) => { if (!q.delete(i)) C(i); };
  window.frame = (ms) => { now = (now || performance.now()) + ms; const all = [...q.values()]; q.clear(); all.forEach((f) => f(now)); return q.size; };
  window.letGo = () => { window.HOLD = false; const all = [...q.values()]; q.clear(); all.forEach((f) => R(f)); now = 0; }; })();
  try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"""
FINGER = """([x, y, k]) => { let f = document.getElementById('finger'); if (!f) { f = document.createElement('div'); f.id = 'finger';
  f.style.cssText = 'position:fixed;z-index:2147483647;width:46px;height:46px;margin:-23px 0 0 -23px;border-radius:50%;pointer-events:none;box-sizing:border-box;border:2px solid rgba(255,255,255,.9);background:rgba(60,40,140,.28);box-shadow:0 0 0 1px rgba(60,40,140,.35)';
  const st = document.querySelector('.is-immersive'); ((st && st.closest('.skribl-post-stage')) || document.documentElement).appendChild(f); }
  f.style.left = x + 'px'; f.style.top = y + 'px'; f.style.opacity = k; f.style.transform = `scale(${1.5 - .5 * k})`; }"""
NAME = "[data-skribl-name]"


def main(folder, post, out, *how):
    whole, who = "--full" in how, how[how.index("--as") + 1] if "--as" in how else "mira"
    state, base = json.loads((pathlib.Path(folder) / "STATE.json").read_text()), json.loads((pathlib.Path(folder) / "site.json").read_text())["base"]
    at, shots = pathlib.Path(tempfile.mkdtemp(prefix="wayfilm-")), []
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2, color_scheme="dark" if "--dark" in how else "light")
        ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly", "secure", "sameSite")} for c in state["people"][who]["cookies"]])
        ctx.add_init_script(HELD)
        pg = ctx.new_page()
        pg.goto(f"{base}/p/{post}")
        pg.wait_for_selector(NAME)
        pg.evaluate("(n) => { const L = document.querySelector(n).nextElementSibling._skriblInline; return L.load().then(() => L.seek(1e9)); }", NAME)
        pg.wait_for_timeout(3200)      # (signed, and its ink has stirred)
        if whole:
            pg.locator(".post-page [aria-label*='ull screen']").first.tap()
            pg.wait_for_timeout(900)
            pg.evaluate("() => document.querySelector('.skribl-post-stage').classList.add('chrome-asleep')")
            pg.wait_for_timeout(700)

        def shot(times=1):
            shots.extend([pg.screenshot(type="jpeg", quality=93)] * times)

        x, y = pg.evaluate("(n) => { const q = document.querySelector(n + ' svg').getBoundingClientRect(); return [q.left + q.width / 2, q.top + q.height / 2]; }", NAME)

        def flight(before):
            shot(before)
            for k in range(1, 8):
                pg.evaluate(FINGER, [x, y + 26 * (1 - k / 7) ** 2, k / 7])
                shot()
            shot(3)
            pg.evaluate("() => { HOLD = true; }")
            pg.locator(NAME).first.tap()
            pg.wait_for_function("() => !!document.querySelector('.skribl-lift')", polling=40)
            for k in range(1, 200):
                pg.evaluate("() => { frame(16.67); frame(16.67); }")
                if k <= 7:
                    pg.evaluate(FINGER, [x, y, 1 - k / 7])
                shot()
                if not pg.evaluate("() => !!document.querySelector('.skribl-lift')"):
                    break
            pg.evaluate("() => letGo()")
            pg.wait_for_function("() => !document.querySelector('.skribl-lift')")
            pg.wait_for_timeout(260)

        flight(24)
        if whole:
            shot(50)
        else:
            flight(42)
            shot(20)
        b.close()
    for n, im in enumerate(shots):
        (at / f"{n:04d}.jpg").write_bytes(im)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-framerate", "30", "-i", str(at / "%04d.jpg"), "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "19", "-movflags", "+faststart", out], check=True)
    row = Image.new("RGB", (12 * 206, 404), (120, 120, 120))
    for n in range(12):
        row.paste(Image.open(io.BytesIO(shots[round(n * (len(shots) - 1) / 11)])).resize((200, 404), Image.LANCZOS), (n * 206, 0))
    row.save(str(pathlib.Path(out).with_suffix(".png")))
    print(f"{out}: {len(shots) / 30:.1f} s, {len(shots)} frames")


if __name__ == "__main__":
    if len(sys.argv) < 4:
        raise SystemExit(__doc__)
    main(*sys.argv[1:])
