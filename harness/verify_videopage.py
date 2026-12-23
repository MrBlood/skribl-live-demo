"""YOUR VIDEO: seen before it is made (skribl/static/lib/videopage.js; editor_video.js, the Pad's film; flip_video.js, Flip's).

The owner's "all yes", Dec 22, about 3:00 PM, to the video's mock and its four
picks (DECISIONS.md, "The video"): four shapes with the drawing's own paper round
it, the drawing sized and dragged in its frame; 1080 the short way every time, on
a phone and a desk alike; seen first, playing with its song, then made; and its
name at the start, in the artist's hand, off until turned on.

  page    Video opens its page and makes nothing; what it needs comes at that
          first tap; Back; the sheet fits a phone and keeps its height
  shapes  the frame in each, the drawing whole in the middle, its paper to the
          edges; the frame glides, and the song goes on
  size    Size, a drag, two fingers, the keys; as drawn at 100% it stays put
  song    it plays with its song, in time; the bar moves both; it ends at rest
  name    off at first; its words; it writes itself and goes; under the drawing
          in Tall; what is kept for next time
  file    the file is what the page showed, at 1080, as long; its end in Tall
  kinds   water, a paper, a photo, a Pencil, see-through ink, a recolour: the
          finished frame is the picture Skribl saves
  stop    Back or the cross stops it, and nothing is saved
  flip    the same page on Flip: each page for its own time and in its own order,
          a page that draws itself drawn to the moment; every kind of ink, its
          photo and the page under it the page Flip paints; the file; under a
          whole song, as long as it; its keys are the picture's
  crisp   drawn again at 1080, on both editors: an edge is an edge, not a slope

VIDEOPAGE_PART=<part>[,<part>] runs those alone."""
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from assertions import make_check  # noqa: E402
import browsing  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
ONLY = {x.strip() for x in os.environ.get("VIDEOPAGE_PART", "").split(",") if x.strip()}
DEMOS = ROOT / "skribl" / "static" / "help" / "demos"
results, errs = [], []
check = make_check(results)
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 900})
SIZES = {"drawn": [1440, 1080], "tall": [1080, 1920], "wide": [1920, 1080], "square": [1080, 1080]}


def part(x):
    return not ONLY or x in ONLY


if ONLY:
    print(f"VIDEOPAGE_PART={','.join(sorted(ONLY))}: part of the suite, not its run")


def demo(name):
    return json.loads((DEMOS / f"{name}.json").read_text())


def tone(secs, rate=16000):
    import array
    import io
    import math
    import wave
    out = array.array("h", (int((0.5 * math.exp(-(i / rate % 0.5) * 20) * math.sin(6.2832 * 110 * i / rate) + 0.2 * math.sin(6.2832 * (300 + 4 * i / rate) * i / rate)) * 24000) for i in range(int(secs * rate))))
    buf = io.BytesIO()
    w = wave.open(buf, "wb")
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(rate); w.writeframes(out.tobytes()); w.close()
    return buf.getvalue()


# Every source the page's sound starts, as it was asked for, and which of them are still sounding; and a stand-in encoder that steps the real frames.
WATCH = """(() => { window.__starts = []; window.__on = new Set(); const s = AudioBufferSourceNode.prototype.start, t = AudioBufferSourceNode.prototype.stop; AudioBufferSourceNode.prototype.stop = function () { __on.delete(this); return t.apply(this, arguments); };
  AudioBufferSourceNode.prototype.start = function (w, o, d) { if (this.buffer && this.buffer.duration > 1) { __on.add(this); this.addEventListener('ended', () => __on.delete(this)); } if (this.buffer && this.buffer.duration > 1) __starts.push({ at: w, from: o, dur: d, loop: this.loop, len: this.buffer.duration, on: performance.now() }); return s.apply(this, arguments); };
  window.__saved = []; const c = URL.createObjectURL; URL.createObjectURL = (b) => { if (b instanceof Blob && /video/.test(b.type)) __saved.push(b.size); return c.call(URL, b); }; })();"""
FILE = """async ([want, small]) => { const M = window.SkriblMp4, was = [M.prepare, M.aacSupported, M.encode]; M.prepare = async (w, h) => ({ w, h }); M.aacSupported = async () => true;
  const done = new Promise(ok => { M.encode = async (o) => { const n = Math.ceil(o.durationSec * 30), out = [], c = document.createElement('canvas'); c.width = small[0]; c.height = small[1]; const x = c.getContext('2d', { willReadFrequently: true });
      for (let f = 0; f < n; f++) { o.drawFrame(f, f === n - 1); if (want.includes(f)) { x.imageSmoothingQuality = 'high'; x.drawImage(o.canvas, 0, 0, c.width, c.height); out.push([...x.getImageData(0, 0, c.width, c.height).data].filter((v, i) => i % 4 < 3)); } if (f % 200 === 0) await new Promise(r => setTimeout(r)); }
      ok({ w: o.canvas.width, h: o.canvas.height, secs: o.durationSec, frames: n, song: !!o.audio, out }); return new ArrayBuffer(8); }; });
  document.getElementById('videoMake').click(); const r = await Promise.race([done, new Promise(r => setTimeout(() => r('late'), 60000))]); [M.prepare, M.aacSupported, M.encode] = was; return r; }"""
# The page's own frame at `ms`, at that size: the film put there and read.
SEEN = """async ([ms, small]) => { const q = (i) => document.getElementById(i), k = q('videoSeek'), [m, s] = q('videoAll').textContent.split(':').map(Number); k.value = 0; const all = window.__total; k.value = ms / all * 1000; for (const e of ['input', 'change']) k.dispatchEvent(new Event(e, { bubbles: true })); await new Promise(r => setTimeout(r, 260));
  const c = document.createElement('canvas'); c.width = small[0]; c.height = small[1]; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(q('videoCanvas'), 0, 0, c.width, c.height); return [...x.getImageData(0, 0, c.width, c.height).data].filter((v, i) => i % 4 < 3); }"""
AT = """() => { const q = (i) => document.getElementById(i), r = (e) => { const b = e.getBoundingClientRect(); return [b.left, b.top, b.right, b.bottom].map(v => Math.round(v * 10) / 10); }, s = q('exportSheet'), c = q('videoCanvas');
  return { open: !q('videoPage').hidden, sheet: r(s), fits: s.scrollHeight <= s.clientHeight + 1, cv: r(c), px: [c.width, c.height], stage: r(q('videoStage')), foot: q('videoFoot').textContent, now: q('videoNow').textContent, all: q('videoAll').textContent, size: q('videoSizeVal').textContent, make: r(q('videoMake')),
    list: q('exportPng').getClientRects().length, pressed: [...document.querySelectorAll('.vid-shapes [aria-pressed=true]')].map(b => b.dataset.shape), playing: q('videoPage').classList.contains('is-playing'), words: [q('videoWords').value, q('videoBy').value], name: q('videoName').getAttribute('aria-checked') }; }"""
# How far the drawing's ink reaches in the frame, as shares of it, and the frame's corners.
INK = """(paper) => { const c = document.getElementById('videoCanvas'), x = c.getContext('2d'), d = x.getImageData(0, 0, c.width, c.height).data, W = c.width, H = c.height; let l = W, r = 0, t = H, b = 0; const p = (i) => Math.abs(d[i] - paper[0]) + Math.abs(d[i + 1] - paper[1]) + Math.abs(d[i + 2] - paper[2]);
  for (let y = 0; y < H; y += 2) for (let q = 0; q < W; q += 2) if (p((y * W + q) * 4) > 120) { l = Math.min(l, q); r = Math.max(r, q); t = Math.min(t, y); b = Math.max(b, y); }
  return { box: [l / W, r / W, t / H, b / H], corners: [p(0), p((W - 1) * 4), p((H - 1) * W * 4), p((H * W - 1) * 4)] }; }"""


def far(a, b):
    return round(sum(abs(x - y) for x, y in zip(a, b)) / max(1, len(a)), 2)


def pad(b, opts=PHONE, drawing="cat", song=0, theme="light", credit=False):
    ctx = b.new_context(color_scheme=theme, **opts)
    pg = ctx.new_page()
    pg.on("pageerror", lambda e: errs.append(e.message + " | " + " < ".join(x.strip() for x in (e.stack or "").splitlines()[1:4])))
    pg.add_init_script(WATCH)
    pg.goto(BASE + "/skribl-pad")
    pg.wait_for_function("() => typeof loadSkribl === 'function' && !!window.SkriblMusicFit")
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide(); }")
    pg.evaluate("(d) => loadSkribl(d, false)", demo(drawing) if isinstance(drawing, str) else drawing)
    pg.wait_for_function("() => strokes.length > 1")
    if credit:   # as a host gives one (skribl/brand.py `credit`): the sheet's row, whose Ending says Credit
        pg.evaluate("""() => { const d = document.createElement('div'); d.id = 'exportEnd'; d.setAttribute('data-credit-label', 'Blooby'); d.setAttribute('data-credit-who', '@ana'); d.setAttribute('data-credit-name', 'Ana Reyes'); d.setAttribute('data-credit-icon', '/static/skribl/icon-192.png');
          d.innerHTML = '<button data-end="credit" class="gif-seg-btn active" aria-pressed="true"></button>'; document.querySelector('.export-list').after(d); }""")
    if song:
        pg.set_input_files("#musicInput", {"name": "Lights_on the water.wav", "mimeType": "audio/wav", "buffer": tone(song)})
        pg.wait_for_function("() => !!currentAudioBuffer && audioDuration > 0", timeout=30000)
        pg.wait_for_timeout(900)
    return ctx, pg


def video(pg):
    pg.evaluate("() => { const o = document.getElementById('exportOverlay'); if (o.hidden || !o.classList.contains('open')) document.getElementById('exportItem').click(); }")
    pg.wait_for_timeout(450)
    pg.click("#exportVideo")
    pg.wait_for_function("() => !document.getElementById('videoPage').hidden && !!document.getElementById('videoFoot').textContent", timeout=20000)
    pg.wait_for_timeout(350)
    pg.evaluate("""() => { const [m, s] = document.getElementById('videoAll').textContent.split(':').map(Number), tl = buildPlaybackTimeline(), end = tl[tl.length - 1].playT, C = window.SkriblCredit && document.getElementById('exportEnd'); window.__total = (tl.thru ? end : end + 700) + (C ? SkriblCredit.MS : 0); }""")


SLOW = "() => { const M = window.SkriblMp4; M.prepare = async (w, h) => ({ w, h }); M.encode = async (o) => { for (let f = 0; f < 900; f++) { if (o.aborted()) { window.__stopped = (window.__stopped || 0) + 1; return null; } o.drawFrame(f % 300, false); o.progress(f / 900); await new Promise(r => setTimeout(r, 12)); } return new ArrayBuffer(8); }; }"


def once(pg, name, up, was):
    """Put away while it is made, it goes on; and come back to, it is that one still being made, never a second."""
    ONE = "() => [document.getElementById('videoPage').classList.contains('is-making'), document.getElementById('exportProgress').getClientRects().length, getComputedStyle(document.getElementById('videoMake')).visibility, window.__films || 0]"
    pg.evaluate("() => { const M = window.SkriblMp4, e = M.encode; M.encode = (o) => { window.__films = (window.__films || 0) + 1; return e(o); }; }")
    up()
    pg.click("#videoMake"); pg.wait_for_timeout(400)
    pg.evaluate("() => document.getElementById('exportOverlay').click()"); pg.wait_for_timeout(700)
    shut = pg.evaluate("() => [document.getElementById('exportOverlay').hidden, window.__stopped || 0]")
    pg.evaluate("() => (document.getElementById('exportItem') || document.getElementById('miExport')).click()"); pg.wait_for_timeout(450)
    pg.evaluate("() => document.getElementById('exportVideo').click()"); pg.wait_for_timeout(700)
    back = pg.evaluate(ONE)
    pg.evaluate("() => document.getElementById('videoMake').click()"); pg.wait_for_timeout(300)
    twice = pg.evaluate(ONE)
    pg.click("#exportCancel"); pg.wait_for_function("(n) => window.__stopped === n", arg=was + 1, timeout=5000); pg.wait_for_timeout(200)
    done = pg.evaluate(ONE)
    check(f"[{name}] put away while it is made, it goes on; come back to, it is the same one, still being made, never a second; and the cross stops it",
          shut == [True, was] and back == [True, 1, "hidden", 1] and twice == back and done == [False, 0, "visible", 1], json.dumps([shut, back, twice, done]))


def shape(pg, s):
    (pg.tap if pg.evaluate("() => navigator.maxTouchPoints > 0") else pg.click)(f"[data-shape={s}]")
    pg.wait_for_timeout(750)


from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch(args=["--autoplay-policy=no-user-gesture-required"])
    CAT = [246, 242, 234]

    if part("page"):
        print("\nITS PAGE")
        for name, opts in (("a phone", PHONE), ("a desk", DESK)):
            ctx, pg = pad(b, opts)
            asked = []
            pg.on("request", lambda r: asked.append(r.url.split("/")[-1].split("?")[0]))
            before = pg.evaluate("() => [!!window.SkriblVideo, !!window.SkriblPadVideo]")
            video(pg)
            a = pg.evaluate(AT)
            check(f"[{name}] Video opens its page, one deeper in the sheet, and makes nothing: the formats step aside, what it needs came at this tap",
                  a["open"] and a["list"] == 0 and before == [False, False] and {"videopage.js", "editor_video.js", "videorecord.js"} <= set(asked) and pg.evaluate("() => __saved.length") == 0 and a["foot"] == "0:14 · 1440 × 1080",
                  json.dumps([a["open"], a["list"], before, sorted(set(asked))[:6], a["foot"]], ensure_ascii=False))
            tops = []
            for s in SIZES:
                shape(pg, s)
                m = pg.evaluate(AT)
                tops.append([m["sheet"], m["make"], m["fits"]])
            check(f"[{name}] ...it fits without scrolling, and nothing under the picture moves from one shape to the next",
                  all(t == tops[0] for t in tops) and tops[0][2] and tops[0][0][3] <= opts["viewport"]["height"] + 0.5, json.dumps(tops[:2]))
            small = pg.evaluate("() => [...document.querySelectorAll('#videoPage button:not(.layer-toggle), #videoPage input[type=text]')].filter(e => e.getClientRects().length).map(e => [e.id || e.className, Math.round(e.getBoundingClientRect().height), parseFloat(getComputedStyle(e).fontSize)]).filter(q => q[1] < 28)")
            pg.click("#videoBack"); pg.wait_for_timeout(300)
            a = pg.evaluate(AT)
            check(f"[{name}] Back goes to the formats, where Video has the focus, and every control is big enough to press",
                  not a["open"] and a["list"] > 0 and pg.evaluate("() => document.activeElement.id") == "exportVideo" and small == [], json.dumps([a["open"], a["list"], small]))
            ctx.close()

    if part("shapes"):
        print("\nFOUR SHAPES")
        for name, opts in (("a phone", PHONE), ("a desk", DESK)):
            ctx, pg = pad(b, opts)
            video(pg)
            got = {}
            for s, (W, H) in SIZES.items():
                shape(pg, s)
                m, k = pg.evaluate(AT), pg.evaluate(INK, CAT)
                got[s] = [m["pressed"], m["foot"], round((m["cv"][2] - m["cv"][0]) / (m["cv"][3] - m["cv"][1]), 3), [round(v, 3) for v in k["box"]], max(k["corners"])]
            K = {s: min(W / 816, H / 612) for s, (W, H) in SIZES.items()}
            # the cat reaches from 183 to 641 across and from 23 to 589 down, of 816 by 612 (its lines' own width with it)
            def right(s):
                W, H = SIZES[s]; q = got[s]; k = K[s]; x0, y0 = (W - 816 * k) / 2, (H - 612 * k) / 2
                want = [(x0 + 183 * k) / W, (x0 + 641 * k) / W, (y0 + 23 * k) / H, (y0 + 589 * k) / H]
                return q[0] == [s] and q[1] == f"0:14 · {W} × {H}" and abs(q[2] - W / H) < 0.01 and all(abs(a - c) < 0.02 for a, c in zip(q[3], want)) and q[4] < 12
            check(f"[{name}] As drawn, Tall, Wide and Square: each frame its own shape at 1080 the short way, the drawing whole in the middle, its paper to every corner",
                  all(right(s) for s in SIZES), json.dumps(got, ensure_ascii=False))
            ctx.close()
        ctx, pg = pad(b, PHONE, song=8)
        video(pg)
        pg.tap("#videoCanvas"); pg.wait_for_timeout(900)
        pg.evaluate("() => { window.__g = []; const c = document.getElementById('videoCanvas'); let last = null; const f = (t) => { const b = [c.offsetWidth, c.offsetHeight]; __g.push([t, ...b]); if (__g.length < 70) requestAnimationFrame(f); }; requestAnimationFrame(f); }")
        n = pg.evaluate("() => __starts.length")
        pg.tap("[data-shape=tall]"); pg.wait_for_timeout(1500)
        g = pg.evaluate("() => __g"); w = [q[1] for q in g]; w0, w1 = w[0], w[-1]
        step = max(abs(w[i] - w[i - 1]) / max(1, (g[i][0] - g[i - 1][0]) / 16.7) for i in range(1, len(w)))
        m = pg.evaluate(AT)
        check("the frame glides from one shape to the next, never a hop, and the song goes on under it", w0 > w1 + 100 and len(set(w)) > 6 and step < abs(w0 - w1) * 0.3 and m["playing"] and pg.evaluate("() => __starts.length") == n, json.dumps([w0, w1, len(set(w)), round(step, 1), m["playing"]]))
        ctx.close()

    if part("size"):
        print("\nIN ITS FRAME")
        ctx, pg = pad(b, DESK)
        video(pg)
        c = pg.evaluate(AT)["cv"]; mx, my = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
        still = pg.evaluate(INK, CAT)["box"]
        pg.mouse.move(mx, my); pg.mouse.down(); pg.mouse.move(mx + 60, my + 30, steps=4); pg.mouse.up(); pg.wait_for_timeout(200)
        same = pg.evaluate(INK, CAT)["box"]
        pg.evaluate("() => { const p = document.getElementById('videoPage'); if (p.classList.contains('is-playing')) document.getElementById('videoCanvas').click(); }")
        check("as drawn at 100% there is nowhere to go: a drag leaves it whole and in the middle", all(abs(x - y) < 0.01 for x, y in zip(still, same)), json.dumps([still, same]))
        shape(pg, "tall")
        a = pg.evaluate(INK, CAT)["box"]
        pg.evaluate("() => { const s = document.getElementById('videoSize'); s.value = 160; s.dispatchEvent(new Event('input', { bubbles: true })); }"); pg.wait_for_timeout(350)
        z = pg.evaluate(INK, CAT)["box"]
        c = pg.evaluate(AT)["cv"]; mx, my = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
        pg.mouse.move(mx, my); pg.mouse.down(); pg.mouse.move(mx, my - 50, steps=5); pg.mouse.up(); pg.wait_for_timeout(200)
        d = pg.evaluate(INK, CAT)["box"]
        ok = pg.evaluate(AT)
        check("Size makes the drawing that much bigger about the middle, a drag moves it with the hand, and neither starts it playing",
              abs((z[1] - z[0]) / (a[1] - a[0]) - 1.6) < 0.05 and abs((d[2] - z[2]) * (c[3] - c[1]) + 50) < 3 and ok["size"] == "160%" and not ok["playing"], json.dumps([a, z, d, ok["size"]]))
        pg.focus("#videoCanvas"); pg.keyboard.press("ArrowDown"); pg.wait_for_timeout(150)
        e = pg.evaluate(INK, CAT)["box"]
        pg.keyboard.press("Enter"); pg.wait_for_timeout(300); on = pg.evaluate(AT)["playing"]; pg.keyboard.press(" "); pg.wait_for_timeout(200); off = pg.evaluate(AT)["playing"]
        under = pg.evaluate("() => playing || !document.getElementById('playScrub').hidden")
        check("the keys do the same: an arrow moves it, Enter plays, Space stops, and the drawing behind the sheet stays as it was", e[2] > d[2] + 0.01 and on and not off and not under, json.dumps([d, e, on, off, under]))
        ctx.close()
        ctx, pg = pad(b, PHONE)
        video(pg); shape(pg, "square")
        c = pg.evaluate(AT)["cv"]; mx, my = (c[0] + c[2]) / 2, (c[1] + c[3]) / 2
        cdp = ctx.new_cdp_session(pg)
        touch = lambda kind, pts: cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in enumerate(pts)]})
        touch("touchStart", [(mx - 30, my)]); touch("touchStart", [(mx - 30, my), (mx + 30, my)])
        for q in (36, 42, 48, 54, 60): touch("touchMove", [(mx - q, my), (mx + q, my)]); pg.wait_for_timeout(30)
        touch("touchEnd", []); pg.wait_for_timeout(300)
        p = pg.evaluate(AT)
        check("two fingers size it, twice as far apart twice the size, the sheet still up and nothing playing", p["size"] == "200%" and p["open"] and not p["playing"] and p["sheet"] == pg.evaluate(AT)["sheet"], json.dumps([p["size"], p["open"], p["playing"]]))
        k0 = pg.evaluate(INK, CAT)["box"]; tops = []
        touch("touchStart", [(mx, my - 60)])
        for q in range(-50, 70, 15): touch("touchMove", [(mx, my + q)]); pg.wait_for_timeout(25); tops.append(pg.evaluate("() => Math.round(document.getElementById('exportSheet').getBoundingClientRect().top)"))
        touch("touchEnd", []); pg.wait_for_timeout(500)
        k1 = pg.evaluate(INK, CAT)["box"]; q = pg.evaluate(AT)
        check("one finger down the picture moves the drawing down, and the sheet does not go with it", k1[2] > k0[2] + 0.1 and len(set(tops)) == 1 and q["open"] and q["sheet"] == p["sheet"] and not q["playing"], json.dumps([k0, k1, sorted(set(tops)), q["playing"]]))
        ctx.close()

    if part("song"):
        print("\nWITH ITS SONG")
        ctx, pg = pad(b, PHONE, song=8)
        video(pg)
        a = pg.evaluate(AT)
        pg.evaluate("() => { __starts.length = 0; }")
        pg.tap("#videoCanvas"); pg.wait_for_function("() => __starts.length > 0", timeout=8000); pg.wait_for_timeout(1400)
        s = pg.evaluate("() => [__starts[__starts.length - 1], parseFloat(document.getElementById('videoSeek').value) / 1000 * __total, performance.now()]")
        gone = s[2] - s[0]["on"]
        check("a tap plays it with its song from the top, the picture where the song is", s[0]["loop"] and abs(s[0]["from"] - 0.03) < 0.05 and abs(s[1] - gone) < 140 and " · with its song" in a["foot"], json.dumps([s[0], round(s[1]), round(gone)]))
        pg.evaluate("() => { const k = document.getElementById('videoSeek'); __starts.length = 0; k.value = 5000 / __total * 1000; for (const e of ['input', 'change']) k.dispatchEvent(new Event(e, { bubbles: true })); }"); pg.wait_for_function("() => __starts.length > 0", timeout=8000); pg.wait_for_timeout(200)
        m = pg.evaluate("() => [__starts[__starts.length - 1].from, document.getElementById('videoNow').textContent, __starts[__starts.length - 1].len]")
        check("the bar moves them both: the song from there (its loop, round again), and on it goes", abs(m[0] - 5.03 % m[2]) < 0.12 and m[1] == "0:05", json.dumps(m))
        pg.evaluate("() => { const k = document.getElementById('videoSeek'); k.value = (__total - 600) / __total * 1000; for (const e of ['input', 'change']) k.dispatchEvent(new Event(e, { bubbles: true })); }"); pg.wait_for_function("() => !document.getElementById('videoPage').classList.contains('is-playing')", timeout=6000); pg.wait_for_timeout(200)
        e, k = pg.evaluate(AT), pg.evaluate(INK, CAT)["box"]
        check("at its end it rests on the finished drawing, back at the start", e["now"] == "0:00" and not e["playing"] and k[1] - k[0] > 0.5, json.dumps([e["now"], e["playing"], k]))
        pg.wait_for_timeout(150); at = [pg.evaluate("() => __on.size")]     # at its end
        pg.tap("#videoCanvas"); pg.wait_for_timeout(500); at.append(pg.evaluate("() => __on.size"))   # playing
        pg.tap("#videoCanvas"); pg.wait_for_timeout(200); at.append(pg.evaluate("() => __on.size"))   # paused
        pg.tap("#videoCanvas"); pg.wait_for_timeout(500); at.append(pg.evaluate("() => __on.size"))
        pg.evaluate("() => { document.getElementById('exportOverlay').click(); }"); pg.wait_for_timeout(120); at.append(pg.evaluate("() => __on.size")); pg.wait_for_timeout(600)   # put away
        check("its song is one song, and stops when it is over, when it is paused, and at once when the sheet is put away", at == [0, 1, 0, 1, 0] and pg.evaluate("() => document.getElementById('exportOverlay').hidden && document.getElementById('videoPage').hidden"), json.dumps(at))
        ctx.close()

    if part("name"):
        print("\nITS NAME")
        ctx, pg = pad(b, PHONE, song=8, credit=True)
        video(pg)
        a = pg.evaluate(AT)
        LOW = """() => { const c = document.getElementById('videoCanvas'), d = c.getContext('2d').getImageData(0, Math.round(c.height * .72), Math.round(c.width * .95), Math.round(c.height * .12)).data; let n = 0; for (let i = 0; i < d.length; i += 4) if (d[i] + d[i + 1] + d[i + 2] < 330) n++; return n; }"""
        shape(pg, "tall")
        none = pg.evaluate("() => { const k = document.getElementById('videoSeek'); k.value = 4000 / __total * 1000; for (const e of ['input', 'change']) k.dispatchEvent(new Event(e, { bubbles: true })); return new Promise(r => setTimeout(r, 250)); }") or pg.evaluate(LOW)
        check("off at first, and nothing is written; its words are ready: the song's, tidied, and whose it is", a["name"] == "false" and none == 0 and a["words"] == ["Lights on the water", "Ana Reyes"], json.dumps([a["name"], none, a["words"]]))
        pg.tap("#videoName"); pg.wait_for_timeout(1100)
        grew = [pg.evaluate(LOW)]
        for _ in range(3): pg.wait_for_timeout(800); grew.append(pg.evaluate(LOW))
        m = pg.evaluate(AT)
        check("turned on, it writes itself there and then, a line at a time, under the drawing in Tall", m["playing"] and grew[0] > 5 and all(y >= x for x, y in zip(grew, grew[1:])) and grew[-1] > 2 * grew[0], json.dumps(grew))
        AT_ = lambda ms: pg.evaluate("(ms) => { const p = document.getElementById('videoPage'), k = document.getElementById('videoSeek'); if (p.classList.contains('is-playing')) document.getElementById('videoCanvas').dispatchEvent(new KeyboardEvent('keydown', { key: ' ' })); k.value = ms / __total * 1000; for (const e of ['input', 'change']) k.dispatchEvent(new Event(e, { bubbles: true })); return new Promise(r => setTimeout(r, 250)); }", ms) or pg.evaluate(LOW)
        whole, after = AT_(5200), AT_(9800)
        pg.fill("#videoWords", "Hi"); pg.wait_for_timeout(300); less = AT_(5200)
        check("whole for a while, then gone before the song is far in; and it is the words that are typed", whole > 200 and after == 0 and 0 < less < whole * 0.75, json.dumps([whole, after, less]))
        pg.fill("#videoBy", "Bea"); pg.wait_for_timeout(200)
        pg.tap("#videoBack"); pg.wait_for_timeout(200); pg.tap("#exportVideo"); pg.wait_for_function("() => !!document.getElementById('videoFoot').textContent && !document.getElementById('videoPage').hidden"); pg.wait_for_timeout(300)
        r = pg.evaluate(AT)
        check("the next one starts where this left off: its shape, its name on, and your name; the song's is the song's", r["pressed"] == ["tall"] and r["name"] == "true" and r["words"] == ["Lights on the water", "Bea"], json.dumps([r["pressed"], r["name"], r["words"]]))
        ctx.close()

    if part("file"):
        print("\nTHE FILE IS WHAT THE PAGE SHOWED")
        for dpr, opts in ((2, PHONE), (1, DESK)):
            ctx, pg = pad(b, opts, song=8, credit=True)
            video(pg)
            got = {}
            for s in ("drawn", "tall", "wide", "square"):
                if s != "drawn": shape(pg, s)
                W, H = SIZES[s]; small = [W // 12, H // 12]
                pg.evaluate("() => { const n = document.getElementById('videoName'); if (n.getAttribute('aria-checked') === 'false') n.click(); }"); pg.wait_for_timeout(500)
                pg.evaluate("() => { const p = document.getElementById('videoPage'); if (p.classList.contains('is-playing')) document.getElementById('videoCanvas').dispatchEvent(new KeyboardEvent('keydown', { key: ' ' })); }")
                want = [120, 300, 435]   # its name whole; half way; the credit coming in
                see = [pg.evaluate(SEEN, [f * 1000 / 30, small]) for f in want]
                f = pg.evaluate(FILE, [want, small])
                got[s] = "late" if f == "late" else [f["w"], f["h"], round(f["secs"] - pg.evaluate("() => __total") / 1000, 2), f["song"], [far(x, y) for x, y in zip(see, f["out"])]]
                pg.wait_for_timeout(1300)   # a desk's sheet closes; a phone's waits with the file, for Save to Photos
                pg.evaluate("() => { const o = document.getElementById('exportReadyOther'); if (o && o.getClientRects().length) o.click(); }")
                pg.wait_for_timeout(200)
                if s != "square": video(pg)
            check(f"[at {dpr}x] in every shape the file is 1080 the short way, with its song, as long as the page said, and its frames are the page's: its name, half way, the credit",
                  all(v != "late" and v[:2] == SIZES[s] and v[3] and abs(v[2]) < 0.05 and max(v[4]) < 2.2 for s, v in got.items()), json.dumps(got))
            ctx.close()

    if part("kinds"):
        print("\nEVERY KIND OF INK")
        STILL = """(small) => { const px = drawingPixelSize(), c = document.createElement('canvas'); c.width = small[0]; c.height = small[1]; return new Promise(ok => { const was = HTMLCanvasElement.prototype.toBlob; HTMLCanvasElement.prototype.toBlob = function (f) { HTMLCanvasElement.prototype.toBlob = was; const x = c.getContext('2d', { willReadFrequently: true }); x.imageSmoothingQuality = 'high'; x.drawImage(this, 0, 0, c.width, c.height); ok([...x.getImageData(0, 0, c.width, c.height).data].filter((v, i) => i % 4 < 3)); }; document.getElementById('exportPng').click(); }); }"""
        import math as M
        def line(y, color, size=14, pen=None, t0=0, n=26):
            return [dict({"x": 120 + i * 22, "y": y + 40 * M.sin(i / 4), "t": t0 + i * 20, "color": color, "size": size, "start": i == 0}, **({"pen": pen} if pen and i == 0 else {})) for i in range(n)]
        def doc(lines, ground="#f6f2ea", **bg):
            pts = [p for ln in lines for p in ln]
            return {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "frames": [{"strokes": pts, "strokeGroups": [len(ln) for ln in lines], "background": dict({"color": ground}, **bg)}]}
        KINDS = {
            "plain ink, and a line rubbed out": doc([line(150, "#1f1b2e"), line(300, "#7c5cff", t0=900), [dict(p, erase=True) for p in line(300, "#000000", 9, t0=1800, n=12)]]),
            "see-through ink over itself": doc([line(200, "rgba(124,92,255,0.4)", 30), line(230, "rgba(255,127,159,0.5)", 30, t0=900)]),
            "a Pencil on a paper": doc([line(200, "#1f1b2e", 10, "pencil"), line(330, "#7c5cff", 10, "pencil", 900)], "#efe6d6", grain="cold"),
            "watercolor": demo("watercolor"),
        }
        got = {}
        for k, d in KINDS.items():
            ctx, pg = pad(b, DESK, d)
            pg.wait_for_timeout(700)
            pg.evaluate("() => document.getElementById('exportItem').click()"); pg.wait_for_timeout(450)
            still, was = pg.evaluate(STILL, [204, 153]), None
            for _ in range(20):   # the Pad lays a watercolor in as it opens: its picture once that is done
                if was is not None and far(still, was) == 0: break
                pg.wait_for_timeout(700); was, still = still, None
                pg.evaluate("() => { const o = document.getElementById('exportOverlay'); if (o.hidden || !o.classList.contains('open')) document.getElementById('exportItem').click(); }"); pg.wait_for_timeout(450)
                still = pg.evaluate(STILL, [204, 153])
            pg.wait_for_timeout(700)
            video(pg)
            tot = pg.evaluate("() => __total")
            s = pg.evaluate(SEEN, [tot - 40, [204, 153]])
            blank = far([v for _ in range(204 * 153) for v in ([0xef, 0xe6, 0xd6] if "Pencil" in k else [0xf6, 0xf2, 0xea])], still)
            got[k] = [far(still, s), blank]
            ctx.close()
        check("finished, each is the picture Skribl saves of it, to a small part of what is drawn", all(v[1] > 1.5 and v[0] < 0.22 * v[1] + 0.35 for v in got.values()), json.dumps(got))

    if part("flip"):
        print("\nFLIP'S PAGES")
        import math as M
        HUES = ["#d6303a", "#e88a1a", "#2f9e57", "#2766d9", "#7c5cff", "#c2378f"]

        def ball(i):
            return [{"x": 118 + i * 116, "y": 300, "t": 0, "color": HUES[i], "size": 90, "start": True}, {"x": 118.5 + i * 116, "y": 300, "t": 8, "color": HUES[i], "size": 90}]

        def across(n=61, ms=600, color="#1f1b2e", size=16, pen=None, y=300):
            return [dict({"x": 108 + i * 600 / (n - 1), "y": y, "t": round(i * ms / (n - 1)), "color": color, "size": size, "start": i == 0}, **(dict({"pen": pen}, **({"wc": {"p": [["cerulean", 1]], "w": 45, "b": 100, "g": 30, "e": 0}} if pen == "water" else {})) if pen and i == 0 else {})) for i in range(n)]

        def fdoc(pages, ground="#f6f2ea", fps=6, holds=(), draws=(), under=None, bg=None):
            fr = []
            for i, lines in enumerate(pages):
                f = {"strokes": [q for ln in lines for q in ln], "strokeGroups": [len(ln) for ln in lines], "background": dict({"color": ground}, **(bg or {}))}
                if dict(holds).get(i): f["hold"] = dict(holds)[i]
                if i in draws: f["draw"] = True
                fr.append(f)
            return dict({"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": fps, "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "frames": fr}, **({"under": under} if under else {}))

        def flip(opts, doc, song=0, credit=False):
            ctx = b.new_context(color_scheme="light", **opts)
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append("flip: " + e.message + " | " + " < ".join(x.strip() for x in (e.stack or "").splitlines()[1:4])))
            pg.add_init_script(WATCH)
            pg.goto(BASE + "/flip"); pg.wait_for_function("() => typeof applyFlipDraftObject === 'function' && !!window.SkriblName"); pg.wait_for_timeout(400)
            pg.evaluate("(d) => { window.SkriblHints && SkriblHints.hide(); applyFlipDraftObject(d); }", doc)
            pg.wait_for_function("(n) => frames.length === n", arg=len(doc["frames"]))
            if credit:
                pg.evaluate("""() => { const d = document.createElement('div'); d.id = 'exportEnd'; d.setAttribute('data-credit-label', 'Blooby'); d.setAttribute('data-credit-who', '@ana'); d.setAttribute('data-credit-name', 'Ana Reyes');
                  d.innerHTML = '<button data-end="credit" class="gif-seg-btn active" aria-pressed="true"></button>'; document.querySelector('.export-list').after(d); }""")
            if song:
                pg.set_input_files("#musicInput", {"name": "Lights_on the water.wav", "mimeType": "audio/wav", "buffer": tone(song)})
                pg.wait_for_function("() => !!musicData && !!currentAudioBuffer && audioDuration > 0", timeout=30000); pg.wait_for_timeout(500)
            return ctx, pg

        def open_(pg, credit=False):
            pg.evaluate("() => { if (!exportOverlay.classList.contains('open')) openExportSheet(); }"); pg.wait_for_timeout(450)
            pg.click("#exportVideo")
            pg.wait_for_function("() => !document.getElementById('videoPage').hidden && !!document.getElementById('videoFoot').textContent", timeout=20000); pg.wait_for_timeout(300)
            pg.evaluate("(c) => { const r = exRange(), n = exportUnits(r.from - 1, r.to - 1).length * exTurns() * 1000 / fps; window.__total = n + (c ? 700 + SkriblCredit.MS : 0); }", credit)

        # Where the page's ink is in the frame, and its colour, at a moment.
        THERE = """async (ms) => { const k = document.getElementById('videoSeek'); k.value = ms / __total * 1000; for (const e of ['input', 'change']) k.dispatchEvent(new Event(e, { bubbles: true })); for (let i = 0; i < 3; i++) await new Promise(r => requestAnimationFrame(r));
          const c = document.getElementById('videoCanvas'), d = c.getContext('2d').getImageData(0, Math.round(c.height * 300 / 612), c.width, 1).data; let l = 1e9, r = -1, s = [0, 0, 0], n = 0;
          for (let i = 0; i < c.width; i++) if (Math.abs(d[i * 4] - 246) + Math.abs(d[i * 4 + 1] - 242) + Math.abs(d[i * 4 + 2] - 234) > 120) { l = Math.min(l, i); r = i; n++; for (let q = 0; q < 3; q++) s[q] += d[i * 4 + q]; }
          return n ? [Math.round(l / c.width * 816), Math.round((r + 1) / c.width * 816), s.map(v => Math.round(v / n))] : null; }"""
        PAGES = [[ball(0)], [ball(1)], [ball(2)], [ball(3)], [across()], [ball(5)]]
        for name, opts in (("a phone", PHONE), ("a desk", DESK)):
            ctx, pg = flip(opts, fdoc(PAGES, holds=((2, 3),), draws=(4,)))
            asked = []
            pg.on("request", lambda q: asked.append(q.url.split("/")[-1].split("?")[0]))
            before = pg.evaluate("() => [!!window.SkriblVideo, !!window.SkriblFlipVideo, !!window.SkriblVideoRecord]")
            open_(pg)
            a = pg.evaluate(AT)
            here = pg.evaluate("() => [document.getElementById('exportOptions').getClientRects().length, __saved.length, idx]")
            # eleven beats a round (one, one, three held, one, the line's own 600 ms in four, one), twice round, six a second
            check(f"[{name}] Flip's Video opens the same page and makes nothing: the formats and their Size, Pages and Loops step aside, and what it needs came at this tap",
                  a["open"] and a["list"] == 0 and here == [0, 0, 0] and before == [False] * 3 and {"videopage.js", "flip_video.js", "videorecord.js"} <= set(asked) and "editor_video.js" not in asked and a["foot"] == "0:03 \u00b7 1440 \u00d7 1080" and a["fits"],
                  json.dumps([a["foot"], here, before, sorted(set(asked))[:5], a["fits"]], ensure_ascii=False))
            got, want = [], [0, 1, 2, 2, 2, 3, 4, 4, 4, 4, 5] * 2
            for i in range(22):
                q = pg.evaluate(THERE, (i + 0.5) * 1000 / 6)
                got.append(None if not q else 4 if sum(q[2]) < 160 else min(range(6), key=lambda j: abs((q[0] + q[1]) / 2 - 118 - 116 * j)))
            grow = [(pg.evaluate(THERE, 6000 / 6 + t) or [0, 0])[1] for t in range(30, 660, 45)]
            check(f"[{name}] each page is there for its own time and in its own order, twice round; the page that draws itself is drawn to the moment, not to the beat",
                  got == want and len(set(grow[:13])) >= 12 and all(y >= x for x, y in zip(grow, grow[1:])) and abs(grow[-1] - 716) < 6, json.dumps([got, grow]))
            if name == "a desk":
                pg.focus("#videoCanvas")
                for k in ("ArrowRight", "ArrowDown", " "): pg.keyboard.press(k); pg.wait_for_timeout(120)
                m = pg.evaluate("() => [idx, playing, document.getElementById('videoPage').classList.contains('is-playing')]")
                check("a key on the picture is the picture's: Flip's own page neither turns nor plays under it", m == [0, False, True], json.dumps(m))
                pg.evaluate(SLOW); once(pg, "Flip", lambda: None, 0)
            ctx.close()

        ctx, pg = flip(PHONE, fdoc(PAGES, holds=((2, 3),), draws=(4,)), song=8, credit=True)
        open_(pg, True)
        got = {}
        for s in ("drawn", "tall"):
            if s != "drawn": shape(pg, s)
            pg.evaluate("() => { const n = document.getElementById('videoName'); if (n.getAttribute('aria-checked') === 'false') n.click(); }"); pg.wait_for_timeout(500)
            pg.evaluate("() => { if (document.getElementById('videoPage').classList.contains('is-playing')) document.getElementById('videoCanvas').dispatchEvent(new KeyboardEvent('keydown', { key: ' ' })); }")
            W, H = SIZES[s]; small = [W // 12, H // 12]; want = [22, 47, 95, 190]   # its name coming; the line half drawn; the second round; the credit
            see = [pg.evaluate(SEEN, [f * 1000 / 30, small]) for f in want]
            f = pg.evaluate(FILE, [want, small])
            got[s] = "late" if f == "late" else [f["w"], f["h"], round(f["secs"] - pg.evaluate("() => __total") / 1000, 2), f["song"], [far(x, y) for x, y in zip(see, f["out"])]]
            pg.wait_for_timeout(1300)
            pg.evaluate("() => { const o = document.getElementById('exportReadyOther'); if (o && o.getClientRects().length) o.click(); }"); pg.wait_for_timeout(200)
            if s != "tall": open_(pg, True)
        check("the file is what the page showed: 1080 the short way, with its song, as long, and its frames the page's: its name, a line half drawn, the second round, the credit",
              all(v != "late" and v[:2] == SIZES[s] and v[3] and abs(v[2]) < 0.05 and max(v[4]) < 2.2 for s, v in got.items()), json.dumps(got))
        ctx.close()

        ctx, pg = flip(DESK, fdoc(PAGES[:4]), song=40)
        pg.wait_for_function("() => !!musicTempo", timeout=30000); pg.wait_for_timeout(300)   # Skribl's own pick is in: then the whole song (the drawer's card: verify_wholesong)
        pg.evaluate("() => { trimStart = 0; trimEnd = audioDuration; loopCrossfadeMs = 0; }")
        open_(pg)
        m = pg.evaluate("() => [document.getElementById('videoFoot').textContent, exLoopSeconds(), __total / 1000]")
        check("under a whole song it is as long as the song, its pages going round until it is over", m[0].startswith("0:40 \u00b7 1440 \u00d7 1080 \u00b7 with its song") and 40 <= m[2] < 40 + m[1], json.dumps(m, ensure_ascii=False))
        ctx.close()

        KINDS = {
            "a line rubbed out, over another": fdoc([[across(y=300, size=40, color="#2766d9"), across(y=316, size=60, color="#e88a1a"), [dict(q, erase=True) for q in across(n=30, size=26, y=310)]], [ball(1)]]),
            "see-through ink over itself": fdoc([[[dict(q, y=300 + 60 * M.sin(i / 4)) for i, q in enumerate(across(color="rgba(124,92,255,0.4)", size=44))], across(color="rgba(255,127,159,0.5)", size=50, y=330)], [ball(1)]]),
            "a Pencil on a paper": fdoc([[across(pen="pencil", size=18), across(pen="pencil", size=12, y=360, color="#7c5cff")], [ball(1)]], "#efe6d6", bg={"grain": "cold"}),
            "watercolor": fdoc([[across(pen="water", size=60, color="rgba(47,108,176,0.55)")], [ball(1)]]),
            "the page under it": fdoc([[across(size=60, color="rgba(39,102,217,0.6)", y=200)], [ball(3)], [ball(4)]], under={"page": 0, "from": 1, "to": 2}),
        }
        got = {}
        for k, d in KINDS.items():
            ctx, pg = flip(DESK, d)
            pg.wait_for_timeout(500)
            open_(pg)
            i = 1 if "under" in k else 0
            q = pg.evaluate("""async ([i, small]) => { const k = document.getElementById('videoSeek'); k.value = (i + 0.5) * 1000 / 6 / __total * 1000; for (const e of ['input', 'change']) k.dispatchEvent(new Event(e, { bubbles: true })); for (let n = 0; n < 4; n++) await new Promise(r => requestAnimationFrame(r));
              const shrink = (c) => { const o = document.createElement('canvas'); o.width = small[0]; o.height = small[1]; const x = o.getContext('2d'); x.imageSmoothingQuality = 'high'; x.drawImage(c, 0, 0, small[0], small[1]); return [...x.getImageData(0, 0, small[0], small[1]).data].filter((v, j) => j % 4 < 3); };
              const mine = shrink(document.getElementById('videoCanvas')), c = document.createElement('canvas'); c.width = 1440; c.height = 1080; const x = c.getContext('2d'); x.setTransform(1440 / CW, 0, 0, 1080 / CH, 0, 0); drawFrameTo(x, frames[i]);
              const page = shrink(c); x.setTransform(1, 0, 0, 1, 0, 0); x.fillStyle = bgColor; x.fillRect(0, 0, 1440, 1080); return [mine, page, shrink(c)]; }""", [i, [204, 153]])
            got[k] = [far(q[0], q[1]), far(q[1], q[2])]
            ctx.close()
        check("a page with a line rubbed out, see-through ink, a Pencil on a paper, watercolor, or a page kept under it, is the page Flip itself paints, to a small part of what is drawn",
              all(v[1] > 1.2 and v[0] < 0.1 * v[1] + 0.35 for v in got.values()), json.dumps(got))

    if part("crisp"):
        print("\nDRAWN AGAIN, NOT STRETCHED")
        # A thick flat line's edge, in the file at 1080 from a screen with one dot to a point: how many of the file's dots
        # it takes to go from paper to ink. Drawn at that size, one at the most; the screen's own drawing stretched, four or so.
        EDGE = """async () => { const M = window.SkriblMp4, was = [M.prepare, M.encode]; M.prepare = async (w, h) => ({ w, h });
          const done = new Promise(ok => { M.encode = async (o) => { o.drawFrame(20, false); const c = o.canvas, d = c.getContext('2d').getImageData(Math.round(c.width / 2), 0, 1, c.height).data, v = []; for (let i = 0; i < c.height; i++) v.push(d[i * 4] + d[i * 4 + 1] + d[i * 4 + 2]);
            const hi = Math.max(...v), lo = Math.min(...v); ok([c.width, c.height, v.filter(n => n > lo + (hi - lo) * 0.08 && n < hi - (hi - lo) * 0.08).length, hi - lo]); return null; }; });
          """ + browsing.MAKE_VIDEO + """; const r = await Promise.race([done, new Promise(r => setTimeout(() => r('late'), 30000))]); [M.prepare, M.encode] = was; return r; }"""
        flat = lambda c: [{"x": 108 + i * 20, "y": 300.4, "t": i * 12, "color": c, "size": 60, "start": i == 0} for i in range(31)]
        got = {}
        for k, path, d in (("the Pad", "/skribl-pad", {"version": 2, "schemaVersion": 2, "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "frames": [{"strokes": flat("#1f1b2e"), "strokeGroups": [31], "background": {"color": "#ffffff"}}]}),
                           ("Flip", "/flip", None), ("Flip, see-through", "/flip", "rgba(31,27,46,0.6)"), ("Flip, the page under", "/flip", "under")):
            ctx = b.new_context(color_scheme="light", **DESK); pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append("crisp: " + e.message))
            pg.goto(BASE + path); pg.wait_for_timeout(700)
            if path == "/flip":
                line = flat("#1f1b2e" if d in (None, "under") else d); empty = [{"x": 40, "y": 40, "t": 0, "color": "#ffffff", "size": 2, "start": True}]
                fr = [{"strokes": line if (d != "under" or i == 0) else empty, "strokeGroups": [len(line if (d != "under" or i == 0) else empty)], "background": {"color": "#ffffff"}} for i in range(3)]
                pg.evaluate("(d) => { window.SkriblHints && SkriblHints.hide(); applyFlipDraftObject(d); }", dict({"version": 2, "schemaVersion": 2, "playbackMode": "flip", "fps": 4, "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "frames": fr}, **({"under": {"page": 0, "from": 1, "to": 2}} if d == "under" else {})))
            else:
                pg.evaluate("(d) => { window.SkriblHints && SkriblHints.hide(); loadSkribl(d, false); }", d)
            pg.wait_for_timeout(700)
            got[k] = pg.evaluate(EDGE)
            ctx.close()
        check("an edge is an edge: in a file made on a screen with one dot to a point, a line goes from paper to ink in a dot, on the Pad and on Flip, see-through or on the page under",
              all(v != "late" and v[:2] == [1440, 1080] and v[3] > 200 and v[2] <= 2 for v in got.values()), json.dumps(got))

    if part("stop"):
        print("\nSTOPPED")
        ctx, pg = pad(b, DESK)
        pg.evaluate(SLOW)
        pg.evaluate("() => { window.__awake = []; navigator.wakeLock.request = async (k) => { __awake.push(k); return { release: async () => { __awake.push('let go'); } }; }; }")
        video(pg)
        was = pg.evaluate(AT)
        lit = [pg.evaluate("() => __awake.slice()")]
        pg.click("#videoMake"); pg.wait_for_timeout(500)
        mid = pg.evaluate("() => { const s = document.getElementById('exportSheet').getBoundingClientRect(), p = document.getElementById('exportProgress'); return [[s.left, s.top, s.right, s.bottom].map(v => Math.round(v * 10) / 10), p.closest('#videoPage') !== null && p.getClientRects().length, parseFloat(document.getElementById('exportProgressFill').style.width) > 0, document.getElementById('videoPage').classList.contains('is-making')]; }")
        lit.append(pg.evaluate("() => __awake.slice()"))
        pg.click("#exportCancel"); pg.wait_for_function("() => window.__stopped === 1", timeout=5000); pg.wait_for_timeout(300)
        lit.append(pg.evaluate("() => __awake.slice()"))
        check("the screen is kept on while a video is made, and only then", lit == [[], ["screen"], ["screen", "let go"]], json.dumps(lit))
        a = pg.evaluate(AT)
        check("while it is made the sheet stays still, its progress in the button's place; the cross stops it, and the page is there to try again", mid[0] == was["sheet"] and mid[1] and mid[2] and mid[3] and a["open"] and a["sheet"] == was["sheet"] and pg.evaluate("() => __saved.length === 0 && !document.getElementById('videoPage').classList.contains('is-making')"), json.dumps([was["sheet"], mid, a["open"]]))
        pg.click("#videoMake"); pg.wait_for_timeout(400); pg.click("#videoBack"); pg.wait_for_function("() => window.__stopped === 2", timeout=5000); pg.wait_for_timeout(200)
        c = pg.evaluate("() => [document.getElementById('videoPage').hidden, document.getElementById('exportVideo').disabled, document.getElementById('exportProgress').hidden, __saved.length, document.getElementById('exportProgress').parentNode.id]")
        check("Back stops it too: the formats, ready, nothing saved", c == [True, False, True, 0, "exportSheet"], json.dumps(c))
        once(pg, "the Pad", lambda: video(pg), 2)
        # Saved, the sheet goes by itself; but not from under a person who is already on to the next.
        pg.evaluate("() => { window.SkriblMp4.encode = async (o) => { o.drawFrame(0, false); return new ArrayBuffer(8); }; }")
        stay = []
        pg.click("#videoBack"); pg.wait_for_timeout(200)
        for tap in (True, False):
            video(pg)
            pg.click("#videoMake"); pg.wait_for_function("(n) => window.__saved.length === n", arg=len(stay) + 1, timeout=8000)
            if tap: pg.click("[data-shape=tall]")
            pg.wait_for_timeout(1500)
            stay.append(pg.evaluate("() => [document.getElementById('exportOverlay').hidden, document.getElementById('videoPage').hidden]"))
            if tap: pg.click("#videoBack")
        check("saved, the sheet goes by itself a moment later; not while it is being used, for another shape or the next one", stay == [[False, False], [True, True]], json.dumps(stay))
        video(pg)
        # A video that comes to nothing says so where the person is looking: an editor's own message shows behind the sheet.
        pg.evaluate("() => { window.SkriblMp4.prepare = async () => null; window.SkriblVideoRecord.recordVideo = (o) => { setTimeout(() => o.fail('empty'), 60); return true; }; }")
        pg.click("#videoMake"); pg.wait_for_timeout(500)
        w = pg.evaluate("() => { const f = document.getElementById('videoFoot'), r = f.getBoundingClientRect(), t = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return [f.textContent, t === f, document.getElementById('videoPage').classList.contains('is-making'), getComputedStyle(document.getElementById('videoMake')).visibility]; }")
        pg.click("[data-shape=square]"); pg.wait_for_timeout(500)
        check("one that comes to nothing says so on the page, over the sheet, with Make ready again; the next change puts its line back",
              w[0].startswith("The video came out empty, so nothing was saved") and w[1] and not w[2] and w[3] == "visible" and pg.evaluate("() => document.getElementById('videoFoot').textContent") == "0:14 \u00b7 1080 \u00d7 1080", json.dumps(w))
        ctx.close()

    check("no page threw", not errs, "; ".join(errs[:3]))
    b.close()

bad = [n for ok, n in ((r[0], r[1]) for r in results) if not ok]
print(f"\n{len(results) - len(bad)}/{len(results)} passed" + (("  FAILURES: " + "; ".join(bad)) if bad else ""))
sys.exit(1 if bad else 0)
