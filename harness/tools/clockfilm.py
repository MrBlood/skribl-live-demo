#!/usr/bin/env python3
"""A PAGE FILMED A FRAME AT A TIME, BY A CLOCK OF ITS OWN (Dec 30, Blooby's leap): for looking at a thing that moves, and for sending before it goes in.

A film taken as a page runs is as smooth as this box is quiet, and it never is. So the page's time is given to it: once CLOCK.hold() is said, its timers, its
frames, performance.now and everything that moves on it, a stylesheet's too, go on only by CLOCK.step(ms), and each step is photographed. (wayfilm.py does the
same for a drawing's words, which move by the frames alone.) It is Chromium's: it says how a thing looks, and nothing of an iPhone.

    from clockfilm import PHONE, DESK, beside, film, mp4, somebody
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg, base = somebody(b, FOLDER, "juno", color_scheme="dark", **PHONE)      # FOLDER: a practice Blooby's (practice_site.py), started from the tree with the thing
        pg.goto(base + "/"); ...                                                 # everything there that isn't the thing: loaded, still
        pg.evaluate("() => CLOCK.hold()")                                        # and then what sets it going
        film(pg, 4, "frames/dark")
    mp4("frames/dark", "dark.mp4")
    beside(["frames/light", "frames/dark"], ["By day", "In the dark"], "both.mp4")      # and both.png, eight of its moments: look at that first

WHAT COMES FROM OUTSIDE THE PAGE KEEPS ITS OWN TIME: an answer, a picture decoded, being in sight (an IntersectionObserver). So hold what sets the thing going
(page.route) until the clock is yours; and where it starts by coming into sight, `each`, called before every step, may scroll. Needs ffmpeg.
"""
import json
import pathlib
import shutil
import subprocess
import tempfile

CLOCK = """(() => {
  const now = performance.now.bind(performance), R = window.requestAnimationFrame.bind(window), CR = window.cancelAnimationFrame.bind(window), S = window.setTimeout.bind(window), CS = window.clearTimeout.bind(window);
  let on = false, T = 0, n = 1e8; const frames = new Map(), due = new Map(), seen = new WeakMap();
  performance.now = () => on ? T : now();
  window.requestAnimationFrame = (f) => on ? (frames.set(++n, f), n) : R(f); window.cancelAnimationFrame = (i) => { if (!frames.delete(i)) CR(i); };
  window.setTimeout = (f, ms, ...a) => { if (!on) return S(f, ms, ...a); due.set(++n, { at: T + (+ms || 0), f, a }); return n; }; window.clearTimeout = (i) => { if (!due.delete(i)) CS(i); };
  const moving = () => document.getAnimations().forEach((a) => { if (a.playState === 'finished') return; if (!seen.has(a)) { seen.set(a, T - (a.currentTime || 0)); a.pause(); }
    const t = T - seen.get(a), end = a.effect ? a.effect.getComputedTiming().endTime : 0; if (t >= end) { try { a.finish(); } catch (e) { a.currentTime = t; } } else a.currentTime = t; });
  window.CLOCK = { hold() { T = now(); on = true; }, step(ms) { T += ms;
    for (;;) { const next = [...due].filter(([, d]) => d.at <= T).sort((a, b) => a[1].at - b[1].at)[0]; if (!next) break; due.delete(next[0]); next[1].f(...next[1].a); }
    moving(); const all = [...frames.values()]; frames.clear(); all.forEach((f) => f(T)); moving(); } };
  try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}
})();"""
PHONE = dict(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2)      # (the owner's phone, as the app gives a page: ownphone.py)
DESK = dict(viewport={"width": 1504, "height": 744}, device_scale_factor=1.25)
FPS = 30


def somebody(b, folder, who, **kw):
    """One of a practice Blooby's people in a browser, on a page whose clock can be held; and the site's address."""
    folder = pathlib.Path(folder)
    ctx = b.new_context(**kw)
    keep = ("name", "value", "domain", "path", "httpOnly", "secure", "sameSite")
    ctx.add_cookies([{k: v for k, v in c.items() if k in keep} for c in json.loads((folder / "STATE.json").read_text())["people"][who]["cookies"]])
    pg = ctx.new_page()
    pg.add_init_script(CLOCK)
    return pg, json.loads((folder / "site.json").read_text())["base"]


def film(pg, seconds, to, each=None):
    """`seconds` of the page, from now, thirty pictures a second, into the folder `to`. The clock is held already."""
    to = pathlib.Path(to)
    shutil.rmtree(to, ignore_errors=True)
    to.mkdir(parents=True)
    for n in range(round(seconds * FPS)):
        if each:
            each(n / FPS)
        pg.evaluate("(ms) => CLOCK.step(ms)", 1000 / FPS)
        pg.wait_for_timeout(8)
        (to / f"{n + 1:04d}.jpg").write_bytes(pg.screenshot(type="jpeg", quality=93, animations="allow"))
    return to


def mp4(folder, out):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(pathlib.Path(folder) / "%04d.jpg"), "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2,format=yuv420p",
                    "-c:v", "libx264", "-crf", "19", "-preset", "slow", "-movflags", "+faststart", str(out)], check=True)
    return out


def beside(folders, words, out, wide=540, gap=24, top=84):
    """Films side by side on Blooby's dark violet, a word over each; and beside `out`, a .png of eight of its moments."""
    from PIL import Image, ImageDraw, ImageFont
    rows = [sorted(pathlib.Path(f).glob("*.jpg")) for f in folders]
    face = next((f for f in ("/usr/share/fonts/truetype/inter/Inter-SemiBold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf") if pathlib.Path(f).exists()), None)
    font = ImageFont.truetype(face, 36) if face else ImageFont.load_default(36)
    first = Image.open(rows[0][0])
    high = round(first.height * wide / first.width)
    base = Image.new("RGB", (gap + len(rows) * (wide + gap), top + high + gap), "#1b1730")
    d = ImageDraw.Draw(base)
    for i, w in enumerate(words):
        d.text((gap + i * (wide + gap) + wide / 2 - d.textlength(w, font) / 2, top - 58), w, fill="#efeaff", font=font)
    mask = Image.new("L", (wide * 2, high * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, wide * 2 - 1, high * 2 - 1), 72 if high > wide else 32, fill=255)
    mask = mask.resize((wide, high), Image.LANCZOS)
    at, all_ = pathlib.Path(tempfile.mkdtemp(prefix="clockfilm-")), []
    for k in range(min(map(len, rows))):
        o = base.copy()
        for i, r in enumerate(rows):
            o.paste(Image.open(r[k]).convert("RGB").resize((wide, high), Image.LANCZOS), (gap + i * (wide + gap), top), mask)
        all_.append(at / f"{k + 1:04d}.jpg")
        o.save(all_[-1], quality=94)
    mp4(at, out)
    few = [Image.open(all_[round(i * (len(all_) - 1) / 7)]).resize((base.width // 3, base.height // 3), Image.LANCZOS) for i in range(8)]
    sheet = Image.new("RGB", (4 * few[0].width, 2 * few[0].height))
    for i, m in enumerate(few):
        sheet.paste(m, (i % 4 * m.width, i // 4 * m.height))
    sheet.save(pathlib.Path(out).with_suffix(".png"))
    shutil.rmtree(at)
    return out
