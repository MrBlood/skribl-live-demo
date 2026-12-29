"""The pill in the bar (lib/sidepill.js, sidepill.css, lib/bloobside.js), for the suites that hold it: the Pad's and Flip's (verify_padbloob.py, verify_flipbloob.py),
which ask the same things of the same module. Not a suite itself.

    look(page)            where it stands and what it says
    meets(page)           what a finger meets on it, asked of the page and not of the boxes
    room(page)            the bar at the width it has: what is over what, and whether each word is whole in its half
    painted(page)         its two words' contrast on what is painted behind them
    middle(page)          whether the slider is in the middle of its slot, dot for dot, and whether the slot's edge shows above it as it does below
    film(page, to)        a press, read on every frame by the frames' own clock: the card, the paper, and what goes with the drawing outside it
    push(page, far, ...)  a finger on the card, taken `far` of the way (1 is all of it), and what the page is then
    flick(page, far)      the same, quick and let go, timed by the events' own clock
    STATE                 where the card and the paper stand
"""
import io
import time

import waits

LOOK = """() => { const p = document.getElementById('sidePill'), h = document.querySelector('.header').getBoundingClientRect(), f = document.querySelector('.canvas-wrap, .flip-wrap').getBoundingClientRect(), r = p.getBoundingClientRect(), s = [...p.querySelectorAll('.sp-side')], b = document.getElementById('postBtn').getBoundingClientRect();
  return { words: s.map((x) => x.textContent.trim()), pressed: s.map((x) => x.getAttribute('aria-pressed')), named: s.map((x) => x.getAttribute('aria-label')), group: p.getAttribute('role') + ': ' + p.getAttribute('aria-label'), box: [r.left, r.top, r.width, r.height].map((v) => +v.toFixed(2)),
    level: +((r.top + r.bottom) / 2 - (b.top + b.bottom) / 2).toFixed(2), under: +(f.top - h.bottom).toFixed(2), whole: [f.left % 1, f.top % 1], onPaper: document.querySelectorAll('#modeTab, .mode-pair:not([data-skribl-two])').length, brand: document.querySelectorAll('.header .brand, .header .flip-word').length,
    tune: !!document.querySelector('.header #tuneBtn') }; }"""


def look(page):
    return page.evaluate(LOOK)


# Each word to the middle of the pill and no further, a whole finger tall; under the bar the paper, where a line may begin; and the bar's other buttons have their own 44.
MEETS = """() => { const at = (x, y) => { const e = document.elementFromPoint(x, y), s = e && e.closest('.sp-side'), b = e && e.closest('.header button, .header a'); return s ? s.dataset.side : b ? b.id : e && e.closest('.canvas-wrap, .flip-wrap') ? 'paper' : '-'; };
  const p = document.getElementById('sidePill').getBoundingClientRect(), m = p.left + p.width / 2, y = p.top + p.height / 2, tall = (x) => { let n = 0; for (let d = -30; d <= 30; d++) n += /^(skribl|bloob)$/.test(at(x, y + d)); return n; };
  const short = []; for (const b of document.querySelectorAll('.header button')) { const r = b.getBoundingClientRect(); if (!r.width || b.closest('.side-pill') || b.disabled) continue; const x = r.left + r.width / 2, c = (r.top + r.bottom) / 2; if ([c - 21, c, c + 21].some((v) => { const e = document.elementFromPoint(x, v); return !e || !(b.contains(e) || e.closest('.canvas-wrap, .flip-wrap')); })) short.push(b.id); }
  return { mid: [at(m - 1, y), at(m + 1, y)], ends: [at(p.left + 4, y), at(p.right - 4, y)], tall: [tall(p.left + p.width / 4), tall(p.right - p.width / 4)], short }; }"""


def meets(page):
    return page.evaluate(MEETS)


def ringed(page):
    """[the first word, the second]: whether the keyboard's ring is painted over the head of each, read off the screen."""
    from PIL import Image
    r = page.evaluate("""() => { const c = document.createElement('i'); c.style.color = 'var(--focus-ring)'; document.body.appendChild(c); const ink = getComputedStyle(c).color.match(/[\\d.]+/g).slice(0, 3).map(Number); c.remove();
      return [ink, [...document.querySelectorAll('.sp-side')].map((b) => { const q = b.getBoundingClientRect(); return { x: q.left + q.width / 2 - 2, y: q.top - 5, width: 4, height: 5 }; })]; }""")
    out = []
    for box in r[1]:
        im = Image.open(io.BytesIO(page.screenshot(clip=box))).convert("RGB")
        out.append(any(sum(abs(a - z) for a, z in zip(im.getpixel((x, y)), r[0])) < 40 for x in range(im.width) for y in range(im.height)))
    return out


ROOM = """() => { const seen = (e) => { const r = e.getBoundingClientRect(), c = getComputedStyle(e); return r.width > 1 && c.visibility !== 'hidden' && c.display !== 'none' && !e.closest('[hidden]'); };
  const l = [...document.querySelectorAll('.header #sidePill, .header #recIndicator, .header .play-wrap, .header #wetDrop, .header #postBtn, .header #menuBtn, .header #moreBtn')].filter(seen).map((e) => { const r = e.getBoundingClientRect(); return [e.id || e.className, r.left, r.right]; }).sort((a, b) => a[1] - b[1]);
  const p = document.getElementById('sidePill'), h = document.querySelector('.header').getBoundingClientRect();
  return { pill: seen(p) ? +p.getBoundingClientRect().width.toFixed(1) : null, spare: seen(p) ? [...p.querySelectorAll('.sp-side')].map((b) => +(b.getBoundingClientRect().width - b.querySelector('span > span').getBoundingClientRect().width).toFixed(1)) : [], air: l.slice(1).map((v, i) => +(v[1] - l[i][2]).toFixed(1)), foot: +(h.right - l[l.length - 1][2]).toFixed(1), wide: document.documentElement.scrollWidth - innerWidth }; }"""


def room(page):
    return page.evaluate(ROOM)


def roomy(r):
    """Nothing over anything, nothing off the edge, and each word clear of its half's ends, by 4px each side."""
    return min(r["air"] or [9]) >= 4 and r["foot"] >= 0 and r["wide"] <= 0 and min(r["spare"] or [9]) >= 8 and (r["pill"] is None or 98.9 <= r["pill"] <= 144.1)


def lum(c):
    v = [x / 255 for x in c]
    v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
    return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + .05) / (y + .05)


def painted(page):
    """[the word it is on, the other]: each word's ink against what is painted round its letters, the least of it (not under them, where a "p" has its tail)."""
    from PIL import Image
    r = page.evaluate("""() => { const p = document.getElementById('sidePill'), k = [...p.querySelectorAll('.sp-side')].findIndex((b) => b.getAttribute('aria-pressed') === 'true'), rgb = (e) => getComputedStyle(e).color.match(/[\\d.]+/g).slice(0, 3).map(Number);
      return [k, 1 - k].map((i, n) => { const b = p.querySelectorAll('.sp-side')[i], q = b.querySelector('span > span').getBoundingClientRect(); return { ink: rgb(n ? b : p.querySelector('.sp-said')), box: { x: q.left - 5, y: q.top - 3, width: q.width + 10, height: q.height + 6 } }; }); }""")
    out = []
    for w in r:
        im = Image.open(io.BytesIO(page.screenshot(clip=w["box"]))).convert("RGB")
        edge = [im.getpixel((x, 0)) for x in range(im.width)] + [im.getpixel((x, y)) for y in range(im.height) for x in (0, im.width - 1)]
        out.append(round(min(contrast(w["ink"], c) for c in edge), 2))
    return out


# The slot and the slider in two flat colors, so that how much of a dot each covers can be read.
FLAT = """*, *::before { transition: none !important; } .header, body { background: #000 !important; } .sp-groove, .sp-groove::before { background: #0f0 !important; box-shadow: none !important; } .sp-face, .sp-face::before { background: #f00 !important; box-shadow: none !important; } .sp-side, .sp-said { visibility: hidden !important; }"""


def middle(page):
    """THE SLIDER IN THE MIDDLE OF ITS SLOT, as painted (the owner, Dec 28: "It rides high in dark, and prob in light it's just less noticeable"; it was a third of a px, and in the dark the slot had no edge above it to be seen).
    [the dots of slot before the slider: from above, from below, at its own end, and at the other end once it is there; the edge's contrast with the bar, above and below; how far apart the gap's two colors are, above and below]"""
    from PIL import Image
    waits.until(page, "() => { const p = document.getElementById('sidePill'); return getComputedStyle(p).opacity === '1' && !p.getAnimations({ subtree: true }).length; }", "the pill, there and at rest")      # (it comes as the bar's other things do on a phone, a quarter of a second's fade)
    D, r = page.evaluate("() => { const r = document.getElementById('sidePill').getBoundingClientRect(); return [devicePixelRatio, [r.left, r.top, r.right, r.bottom]]; }")

    def look_(x0=None):      # (a column clear of the word, and the row through the middle, from 4px outside)
        im = Image.open(io.BytesIO(page.screenshot())).convert("RGB")
        x, y = round((r[0] + 20) * D), round((r[1] + r[3]) / 2 * D)
        return [im.getpixel((x, k)) for k in range(round((r[1] - 4) * D), round((r[3] + 4) * D))], [im.getpixel((k, y)) for k in range(round((r[0] - 4) * D), round((r[2] + 4) * D))]

    def before(line):
        n = 0
        for c in line:
            if c[0] > 235 and c[1] < 20:
                break
            n += c[1] / 255
        return round(n, 2)
    col = look_()[0]
    page.evaluate("(css) => { const s = document.createElement('style'); s.id = 'flatPill'; s.textContent = css; document.head.appendChild(s); }", FLAT)
    page.wait_for_timeout(80)
    flat, row = look_()
    page.evaluate("() => { document.querySelector('.sp-card').style.transform = 'translateX(100%)'; }")
    page.wait_for_timeout(80)
    far = look_()[1]
    page.evaluate("() => { document.querySelector('.sp-card').style.transform = ''; document.getElementById('flatPill').remove(); }")
    dots = [before(flat), before(flat[::-1]), before(row), before(far[::-1])]
    top, n = next(i for i, c in enumerate(flat) if c[1] > 128), max(1, round(dots[0] / 2))
    end = len(flat) - 1 - next(i for i, c in enumerate(flat[::-1]) if c[1] > 128)
    wall, gap = [col[top + n // 2], col[end - n // 2]], [col[top + n + n // 2], col[end - n - n // 2]]
    return dots + [round(contrast(wall[0], col[0]), 2), round(contrast(wall[1], col[-1]), 2), max(abs(a - b) for a, b in zip(*gap))]


def told(page):
    """In a page whose colors are the system's own (a contrast theme): how far the ground under the word it is on stands from the ground under the other, each word's contrast on its own, and whether the slot has an edge."""
    from PIL import Image
    waits.until(page, "() => !document.getElementById('sidePill').getAnimations({ subtree: true }).length", "the pill at rest")
    read = painted(page)
    r = page.locator("#sidePill").bounding_box()
    im = Image.open(io.BytesIO(page.screenshot(clip={"x": r["x"] - 6, "y": r["y"] - 6, "width": r["width"] + 12, "height": r["height"] + 12}))).convert("RGB")
    D = im.width / (r["width"] + 12)
    at = [im.getpixel((round((6 + r["width"] * k) * D), im.height // 2)) for k in (.09, .91)]
    down = [im.getpixel((im.width // 2, y)) for y in range(im.height // 2)]
    return [round(contrast(*at), 2)] + read + [round(max(contrast(c, down[0]) for c in down), 2)]


def level(m):
    return max(m[:4]) - min(m[:4]) <= .34 and m[0] > .9 and min(m[4:6]) >= 1.4 and max(m[4:6]) / min(m[4:6]) <= 1.4 and m[6] <= 12


# How far the card is over, how much of the words' paper is there, and which side is up.
STATE = """() => { const w = document.querySelector('.sp-well').getBoundingClientRect(), c = document.getElementById('sideCard').getBoundingClientRect(), p = document.getElementById('bloobPaper'), a = document.querySelector('.strip-wrap');
  return { card: +((c.left - w.left - 1) / c.width).toFixed(2), paper: !p || p.hidden ? 0 : +(+getComputedStyle(p).opacity).toFixed(2), pages: a ? +(+getComputedStyle(a).opacity).toFixed(2) : null, on: document.querySelector('.sp-side[aria-pressed="true"]').textContent.trim(), side: window.SkriblSides ? SkriblSides.side() : 'skribl', moving: !!window.SkriblSides && SkriblSides.moving(), body: document.body.classList.contains('on-bloob') }; }"""


def state(page):
    return page.evaluate(STATE)


# How far the paper lies from whole pixels, across and down: nothing, once it has come to rest.
PART = "() => { const r = document.querySelector('.canvas-wrap, .flip-wrap').getBoundingClientRect(); return [r.left, r.top].map((v) => +(v - Math.round(v)).toFixed(3)); }"


def resized(page, wide=1301):
    """The window made an odd number of pixels wide, which would leave a paper in its middle on half of one: where it is before, and once it rests."""
    was, tall = page.evaluate(PART), page.viewport_size["height"]
    page.set_viewport_size({"width": wide, "height": tall})
    waits.sized(page, wide, tall)
    page.wait_for_timeout(600)
    return [was, page.evaluate(PART)]


# Read by the clock of the animations themselves, frame by frame: a step is judged by the time its frame says has gone.
FILM = """(to) => new Promise((ok) => { const out = [], card = document.getElementById('sideCard'), said = document.querySelector('.sp-said');
  document.querySelector('.sp-side[data-side="' + to + '"]').click(); let n = 0, had = false;
  const go = (now) => { const w = document.querySelector('.sp-well').getBoundingClientRect(), c = card.getBoundingClientRect(), s = said.getBoundingClientRect(), p = document.getElementById('bloobPaper'), a = document.querySelector('.strip-wrap'), g = p && p.getAnimations().find((x) => x.effect.getKeyframes().length > 8), k = card.getAnimations()[0];
    had = had || !!g; out.push([now, (c.left - w.left - 1) / c.width, p && !p.hidden ? +getComputedStyle(p).opacity : 0, s.left - w.left, a ? +getComputedStyle(a).opacity : null, !!g, !!k]);
    if (n++ < 400 && (!had || g || k)) requestAnimationFrame(go); else ok(out); }; requestAnimationFrame(go); })"""


def film(page, to):
    """What a press did: how many frames, the furthest back, the longest step for a frame of ordinary length, the ends, and how far the words on the card strayed from where they stand."""
    f = page.evaluate(FILM, to)
    way = 1 if to == "bloob" else -1
    move = [x for x in f if x[6]] or f[:1]
    ink = [x for x in f if x[5]] or f[:1]

    def pace(v, i):
        return max(((b[i] - a[i]) * way * 16.7 / max(16.7, b[0] - a[0]) for a, b in zip(v, v[1:])), default=0)

    def back(v, i):
        return min(((b[i] - a[i]) * way for a, b in zip(v, v[1:])), default=0)
    return dict(frames=[len(move), len(ink)], back=[round(back(move, 1), 3), round(back(ink, 2), 3)], pace=[round(pace(move, 1), 2), round(pace(ink, 2), 2)], ends=[round(f[-1][1], 2), round(f[-1][2], 2)],
                stray=round(max(abs(x[3] - f[0][3]) for x in f), 2), pages=None if f[0][4] is None else round(max(abs(x[4] - (1 - x[2])) for x in ink), 3))


def glides(m, to):
    end = 1 if to == "bloob" else 0
    return min(m["frames"]) >= 5 and min(m["back"]) >= -.01 and max(m["pace"]) <= .36 and m["ends"] == [end, end] and m["stray"] <= .6 and (m["pages"] is None or m["pages"] <= .02)


GRIP = """() => { const c = document.getElementById('sideCard').getBoundingClientRect(), s = document.querySelector('.sp-side[data-side="bloob"]').getAttribute('aria-pressed') === 'true'; return [c.left + c.width / 2, c.top + c.height / 2, c.width, s ? -1 : 1]; }"""


def flick(page, far=.3, ms=40):
    """The card flicked: `far` of the way in `ms` and let go. HOW LONG IT TOOK IS WHAT THE EVENTS SAY, not what this box could do: on a busy one three quick steps
    of the mouse's came 60 ms apart, and a slow push is rightly no flick. (Chromium says when each was; another engine's come as quickly as they can.)"""
    try:
        cdp = page.context.new_cdp_session(page)
    except Exception:  # noqa: BLE001 -- not Chromium
        return push(page, far, steps=3, each=6, wait=0)
    x, y, wide, way = page.evaluate(GRIP)
    t, all_ = time.time(), way * (wide * far + 4)

    def say(kind, by, at, **k):
        cdp.send("Input.dispatchMouseEvent", {"type": kind, "x": x + by, "y": y, "timestamp": t + at / 1000, **k})
    say("mouseMoved", 0, 0)
    say("mousePressed", 0, 1, button="left", buttons=1, clickCount=1)
    for i in range(1, 5):
        say("mouseMoved", all_ * i / 4, 1 + ms * i / 4, button="left", buttons=1)
    say("mouseReleased", all_, 2 + ms, button="left", clickCount=1)
    cdp.detach()


def push(page, far, wait=140, steps=14, let_go=True, each=11, then=None):
    """A finger put down on the card and taken `far` of the way to the other side. Gives where things are while it is held; `then` is asked meanwhile."""
    r = page.evaluate(GRIP)
    x, y, wide, way = r
    m = page.mouse
    m.move(x, y)
    m.down()
    for i in range(1, steps + 1):
        m.move(x + way * (wide * far + (4 if far > 0 else -4)) * i / steps, y + (i % 3 - 1) * .6)
        page.wait_for_timeout(each)
    page.wait_for_timeout(wait)
    got = state(page)
    for _ in range(40 if wait else 0):      # (the paper follows the finger, softly: read once it is where the card says, or has not come in two seconds)
        if abs(got["paper"] - got["card"] ** 2 * (3 - 2 * got["card"])) <= .02:
            break
        page.wait_for_timeout(50)
        got = state(page)
    if then:
        got["then"] = page.evaluate(then)
    if let_go:
        m.up()
    return got
