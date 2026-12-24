#!/usr/bin/env python3
"""PULL TO REFRESH, IN THE HOME SCREEN APP (the owner, Dec 23: "You should be
able to pull down to reload in case it gets stuck", then, of its mock, "I
guess build it.  Other sites just show the reloading when you pull down far
enough.  Here it is on Bluesky"; lib/pullrefresh.js, social.css and
styles.css THE PULL TO REFRESH, base.html and _skribl_pull.html for the mark).

Driven with a real finger (touches sent through the browser's own input, so
hit-testing, touch-action and the page's scroll are the browser's) on a touch
phone, 402 by 874, against the shared server: Blooby's Home as a visitor (/),
the Pad (/skribl-pad) and Flip (/flip). "The app" is a browser that says
navigator.standalone, the property an iPhone sets, as verify_offline's does.
NOT AN IPHONE: this box has no iPhone engine; what only a phone can say is in
docs/DEVICE-CHECKLIST.md.

 1. A BROWSER'S TAB HAS NONE: the script is never fetched (the site, the Pad,
    Flip), the mark stays hidden, a finger drawn down the top moves nothing
    and reloads nothing, and the page is laid out as if the mark were not
    there.
 2. BLOOBY'S PAGES, IN THE APP: at rest nothing shows and the page stands
    where a tab's stands; pulled, the gap opens under the top bar, half the
    finger's travel, the bars stay and the page comes down; a ring in the
    pen's purple draws itself in the gap, three quarters round at 64px (as
    far as it goes: an open ring), no words, no shadow;
    the gap stops at 96; pushed back up and let go nothing happened, and it
    glides (under way two frames on, then read frame by frame); far enough
    and let go the ring turns, the gap rests at 64 and the page reloads.
    WHAT NEVER STARTS ONE: a page not at its top, a finger that goes sideways
    first, a second finger, a field with the keyboard up, a sheet open, a
    thing with its own gesture under the finger, the splash, the bar along
    the bottom. A PAGE THAT CANNOT COME BACK IS NOT LEFT FOR: the pull asks
    the site first (the mark's data-pull-ask, the host's health check), the
    ring turning; with no signal (nothing asked), the site not reached, a
    503, or five seconds with no answer, nothing reloads and the toast says
    the site's own sentence. AWAY FROM THE TOP the frame's own stretch is back. REDUCE
    MOTION: nothing moves, the ring fades in under the top bar on a ground of
    its own and never turns. The ring reads on the page, light and dark, off
    the paint. Not on the full-screen feed nor the first steps (in process).
 3. THE PAD AND FLIP, IN THE APP: a pull from the top bar brings the whole
    page down as one piece and the paper is carried, never resized (its box,
    its bitmap and its pixels); the gap is the page's own ground with no line
    where it meets the page (a column of bare ground read off the paint, at
    rest and pulled); a pull that starts on the paper is a line; let go short
    it glides back; far enough it reloads and the drawing comes back; never
    with the menu open, never inside a post; the top bar starts no scroll of
    the page's own there, and still zooms; Reduce Motion keeps the page still
    and shows the ring under the bar.

THE CATCH (the owner's "A and yes", Dec 24), in 2 and 3: as the pull is far
    enough the ring gives one tiny hop, the Pad pen's own, once; again only
    when the pull has been eased back well under it; a phone that lets a page
    tick, ticks, and one that does not is asked nothing; neither under no
    signal on the site; no hop under Reduce Motion, and the tick still.
"""
import io
import json
import os
import pathlib
import sys
import tempfile
from urllib.parse import urlparse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
from PIL import Image  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001").rstrip("/")
#: Run only some sections (a calibration's trimmed run): PULL_PART="1,3".
PARTS = {p.strip() for p in os.environ.get("PULL_PART", "").split(",") if p.strip()}

results = []
check = make_check(results)

READY, MAX, SLOP = 64, 96, 8
PHONE = {"viewport": {"width": 402, "height": 874}, "is_mobile": True, "has_touch": True}
STANDALONE = ("Object.defineProperty(navigator, 'standalone', { get: () => true });"
              # The splash is the app's, once a launch (splash-boot.js): this launch has had its own.
              "try { sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
WIRED = "() => { const m = document.querySelector('[data-pull]'); return !!(m && m.__skriblPull); }"

SITE = """() => {
  const m = document.querySelector('[data-pull]'), ring = m.querySelector('.pull-ring'), arc = m.querySelector('.pull-arc');
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [+b.x.toFixed(1), +b.y.toFixed(1), +b.width.toFixed(1), +b.height.toFixed(1)]; };
  const first = document.querySelector('#main > .col').firstElementChild, cs = getComputedStyle(m), rs = getComputedStyle(ring), as = getComputedStyle(arc);
  const probe = document.createElement('i'); probe.style.color = 'var(--brand)'; document.body.appendChild(probe);
  const brand = getComputedStyle(probe).color; probe.remove();
  return { hidden: m.hidden, cls: m.className.split(/\\s+/).filter(c => c !== 'pull-gap').sort().join(' '), mark: r(m), ring: r(ring),
           top: r(document.querySelector('header.top')), nav: r(document.querySelector('nav.nav')), first: r(first),
           y: document.body.scrollTop, root: document.documentElement.className, over: getComputedStyle(document.body).overscrollBehaviorY,
           flow: getComputedStyle(document.body).overflowY, dash: parseFloat(as.strokeDasharray), stroke: as.stroke, brand,
           weight: as.strokeWidth, words: m.textContent.trim(), shadow: [cs.boxShadow, rs.boxShadow], ground: [cs.backgroundColor, rs.backgroundColor],
           opacity: +cs.opacity, seen: window.__seen || null };
}"""

PAD = """() => {
  const m = document.querySelector('[data-pull]'), ring = m.querySelector('.pull-ring'), app = document.querySelector('.app');
  const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [+b.x.toFixed(1), +b.y.toFixed(1), +b.width.toFixed(1), +b.height.toFixed(1)]; };
  const c = document.getElementById('canvas') || document.getElementById('pad'), cs = getComputedStyle(m), rs = getComputedStyle(ring), as = getComputedStyle(m.querySelector('.pull-arc'));
  let ink = -1;
  try { ink = (typeof frames !== 'undefined' && frames.length) ? frames.reduce((n, f) => n + ((f && f.strokes) ? f.strokes.length : 0), 0) : strokes.length; } catch (e) { try { ink = strokes.length; } catch (e2) { ink = -1; } }
  return { hidden: m.hidden, cls: m.className.split(/\\s+/).filter(k => k !== 'pull-gap').sort().join(' '), mark: r(m), ring: r(ring), app: r(app),
           bar: r(document.querySelector('.header')), paper: r(c), bitmap: [c.width, c.height], ink,
           moved: app.style.translate, glow: app.style.backgroundPositionY, y: window.scrollY, sheet: document.documentElement.classList.contains('skribl-sheet'),
           touch: getComputedStyle(document.querySelector('.header')).touchAction, dash: parseFloat(as.strokeDasharray),
           shadow: [cs.boxShadow, rs.boxShadow], opacity: +cs.opacity, seen: window.__seen || null };
}"""

#: What the mark said, moment by moment, kept where a reload cannot take it.
WATCH = """() => {
  const m = document.querySelector('[data-pull]'), ring = m.querySelector('.pull-ring');
  try { sessionStorage.removeItem('pull.seen'); } catch (e) {}
  new MutationObserver(() => {
    const turning = ring.getAnimations().filter(a => a.playState === 'running' && a.effect && a.effect.getTiming().iterations === Infinity).length;
    const now = m.className + '@' + m.style.height + '@' + (turning ? 'turning' : 'still');
    try { sessionStorage.setItem('pull.seen', (sessionStorage.getItem('pull.seen') || '') + '|' + now); } catch (e) {}
  }).observe(m, { attributes: true, attributeFilter: ['class', 'style'] });
  window.__seen = 1;
}"""
SEEN = "() => { try { return sessionStorage.getItem('pull.seen') || ''; } catch (e) { return ''; } }"
#: What the mark says to a screen reader and a keyboard: aria-hidden on the mark and on the ring ITSELF (WAVE counts an
#: inline svg hidden only by its own word, never by a wrapper's: verify_a11ypages reads the editors' so), and no stop.
UNSAID = """() => { const m = document.querySelector('[data-pull]'), ring = m.querySelector('svg');
  return { mark: m.getAttribute('aria-hidden'), ring: ring.getAttribute('aria-hidden'), focus: ring.getAttribute('focusable'),
           tab: m.querySelectorAll('a, button, input, [tabindex]').length }; }"""

#: Two frames after now, is a glide under way? Asked in a page that reads nothing else meanwhile.
UNDER_WAY = """(sel) => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(() => {
  const e = document.querySelector(sel);
  done(e.getAnimations().filter(a => a.playState === 'running').map(a => a.transitionProperty || a.animationName || '?'));
})))"""
#: A glide read on every frame by the frame's own clock: [ms since the first frame, px].
FRAMES = """([sel, what, n]) => new Promise(done => {
  const e = document.querySelector(sel), out = []; let t0 = null;
  const read = () => what === 'height' ? e.getBoundingClientRect().height : e.getBoundingClientRect().top;
  const tick = t => { if (t0 === null) t0 = t; out.push([Math.round(t - t0), +read().toFixed(2)]); if (out.length < n) requestAnimationFrame(tick); else done(out); };
  requestAnimationFrame(tick);
})"""


#: THE CATCH. A phone that lets a page tick, played: what it was asked for is kept. And one that has no such thing.
TICKS = """(() => { window.__ticks = [];
  try { Object.defineProperty(Navigator.prototype, 'vibrate', { configurable: true, value: function (ms) { window.__ticks.push(ms); return true; } }); } catch (e) {} })()"""
NO_TICK = "(() => { try { Object.defineProperty(Navigator.prototype, 'vibrate', { configurable: true, value: undefined }); } catch (e) {} })()"
TICKED = "() => (window.__ticks || []).slice()"
#: The ring's hops under way (its turning is not one): how long, on what curve.
HOPS = """() => { const m = document.querySelector('[data-pull]'), ring = m && m.querySelector('.pull-ring');
  return !ring ? [] : ring.getAnimations().filter(a => a.effect && a.effect.getTiming().iterations !== Infinity)
    .map(a => { const t = a.effect.getTiming(); return [t.duration, t.easing, a.playState]; }); }"""
HOP_OVER = """() => { const m = document.querySelector('[data-pull]'), ring = m && m.querySelector('.pull-ring');
  return !ring || !ring.getAnimations().some(a => a.effect && a.effect.getTiming().iterations !== Infinity); }"""
#: The hop's own travel, read off the hop itself with its clock in the check's hand (no frame is waited for): how
#: far up, how far under, where it starts and ends; then it is let finish.
TRAVEL = """() => { const ring = document.querySelector('[data-pull] .pull-ring');
  const a = ring.getAnimations().find(a => a.effect && a.effect.getTiming().iterations !== Infinity);
  if (!a) return null;
  a.pause();
  const y = () => { const t = getComputedStyle(ring).translate; return !t || t === 'none' ? 0 : parseFloat(t.split(' ')[1] || '0'); };
  const ys = [];
  for (let t = 0; t <= 380; t += 2) { a.currentTime = t; ys.push(y()); }
  a.currentTime = 0; const first = y(); a.currentTime = 379.99; const last = y();
  a.finish();
  return { up: Math.min(...ys), under: Math.max(...ys), first: first, last: +last.toFixed(2), n: ys.length }; }"""
HOP_WANT = [380, "cubic-bezier(0.3, 0.7, 0.4, 1)", "running"]
#: The hop as the two files write it: the pull's is the Pad pen's own, move for move.
HOP_MOVES = "[{ translate: '0 0' }, { translate: '0 -5px', offset: 0.38 }, { translate: '0 1px', offset: 0.72 }, { translate: '0 0' }]"
HOP_PACE = "{ duration: 380, easing: 'cubic-bezier(.3,.7,.4,1)' }"


def want(part):
    return not PARTS or part in PARTS


class Finger:
    """One finger (or two), through the browser's own input."""
    def __init__(self, ctx, pg):
        self.pg, self.cdp = pg, ctx.new_cdp_session(pg)

    def send(self, kind, pts):
        self.cdp.send("Input.dispatchTouchEvent", {"type": kind, "touchPoints": [{"x": x, "y": y, "id": i} for i, (x, y) in enumerate(pts)]})

    def down(self, x, y):
        self.x, self.y = x, y
        self.send("touchStart", [(x, y)])

    def to(self, x, y, step=9, pause=12, rest=True):
        dist = max(abs(x - self.x), abs(y - self.y))
        n = max(1, int(dist // step))
        x0, y0 = self.x, self.y
        for i in range(1, n + 1):
            self.send("touchMove", [(x0 + (x - x0) * i / n, y0 + (y - y0) * i / n)])
            self.pg.wait_for_timeout(pause)
        self.x, self.y = x, y
        self.landed(rest)

    def landed(self, rest=True):
        """A browser hands a finger's moves to the page with its next frame: two frames on, the last has landed.
        (Read sooner, the page was a move behind: the Pad 31px down for 36, one run in three.)
        AND THE RING IS AT REST (`rest`): as a pull catches the ring hops for a third of a second, and a row that
        reads where the ring is means where it rests. Waited for by name (the ring has no hop under way), never by a
        pause; the catch's own rows say rest=False and read the hop."""
        self.pg.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
        if rest:
            self.pg.wait_for_function(HOP_OVER, timeout=5000)

    def up(self):
        self.send("touchEnd", [])

    def pull(self, x, y, travel, hold=False, rest=True):
        self.down(x, y)
        self.to(x, y + travel, rest=rest)
        if not hold:
            self.up()


def reloads(pg, act, timeout=20000):
    """Did the page reload when `act` was done? A page that stays is the row's red, never a stop."""
    try:
        with pg.expect_navigation(wait_until="load", timeout=timeout):
            act()
        return True
    except Exception:  # noqa: BLE001
        return False


def depth_for(travel):
    return max(0, min(MAX, round((travel - SLOP) * 0.5)))


def near(a, b, tol=0.6):
    return a is not None and b is not None and abs(a - b) <= tol


def lum(c):
    def ch(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    return 0.2126 * ch(c[0]) + 0.7152 * ch(c[1]) + 0.0722 * ch(c[2])


def contrast(a, b):
    la, lb = lum(a), lum(b)
    return (max(la, lb) + 0.05) / (min(la, lb) + 0.05)


def shot(pg, clip=None):
    return Image.open(io.BytesIO(pg.screenshot(clip=clip) if clip else pg.screenshot())).convert("RGB")


def glides(frames, start):
    """A glide to nothing: several steps on the way, each no higher than the last, none of them most of it."""
    vals = [v for _, v in frames]
    between = [v for v in vals if 0.5 < v < start - 0.5]
    falling = all(b <= a + 0.05 for a, b in zip(vals, vals[1:]))
    biggest = max([a - b for a, b in zip([start] + vals, vals)] or [0])
    return len(set(round(v) for v in between)) >= 3 and falling and biggest <= start * 0.6 and vals[-1] <= 0.5, \
        f"{len(between)} frames on the way, falling {falling}, the biggest step {biggest:.1f} of {start:.0f}px; {vals[:14]}"


def open_app(b, path, *, theme="light", still=False, tab=False, scale=1, splash=False, init=None):
    ctx = b.new_context(**PHONE, device_scale_factor=scale, color_scheme=theme, reduced_motion="reduce" if still else "no-preference")
    if init:
        ctx.add_init_script(init)
    if not tab:
        ctx.add_init_script(STANDALONE if not splash else STANDALONE.split(";")[0] + ";")
    pg = ctx.new_page()
    asked = []
    pg.on("request", lambda r: asked.append(r.url))
    pg.goto(BASE + path, wait_until="load")
    if not tab:
        pg.wait_for_function(WIRED, timeout=20000)
    else:
        pg.wait_for_timeout(1500)
    pg.wait_for_timeout(400)
    return ctx, pg, asked


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 1
    tab_first = None
    if want("1"):
        print("\n1 — A BROWSER'S TAB HAS NONE")
        for name, path, state, x, y in (("the site", "/", SITE, 201, 300), ("the Pad", "/skribl-pad", PAD, 60, 40), ("Flip", "/flip", PAD, 60, 36)):
            ctx, pg, asked = open_app(b, path, tab=True)
            f = Finger(ctx, pg)
            pg.evaluate("() => { window.__seen = 1; }")
            before = pg.evaluate(state)
            fetched = [u for u in asked if "pullrefresh" in u]
            carried = pg.evaluate("() => { const m = document.querySelector('[data-pull]'); return m ? m.getAttribute('data-pull-src') : null; }")
            check(f"{name}, in a tab: the page carries the mark and where its script lives, and never fetches it",
                  bool(carried) and "pullrefresh" in carried and not fetched, f"data-pull-src {carried!r}; fetched {fetched}")
            f.pull(x, y, 220, hold=True)
            mid = pg.evaluate(state)
            f.up()
            pg.wait_for_timeout(700)
            after = pg.evaluate(state)
            still_there = after["seen"] == 1 and mid["hidden"] and after["hidden"]
            if state is SITE:
                tab_first = before["first"]
                # A tab's page scrolls and stretches as the browser has it: nothing of the pull's is said.
                check(f"{name}, in a tab: a finger drawn down the page opens nothing and reloads nothing; the page is the browser's",
                      still_there and "pull-top" not in before["root"] and "pull-on" not in mid["root"] and before["over"] == "auto",
                      f"mark hidden {mid['hidden']}, reloaded {after['seen'] != 1}, html {before['root']!r}, overscroll {before['over']}")
            else:
                check(f"{name}, in a tab: a finger drawn down the top bar moves nothing and reloads nothing; the bar is as it was",
                      still_there and mid["app"] == before["app"] and mid["moved"] == "" and before["touch"] == "auto",
                      f"mark hidden {mid['hidden']}, the page at {mid['app'][:2]}, reloaded {after['seen'] != 1}, the bar's touch-action {before['touch']}")
            ctx.close()

    # ------------------------------------------------------------------ 2
    if want("2"):
        print("\n2 — BLOOBY'S PAGES, IN THE APP")
        ctx, pg, asked = open_app(b, "/")
        f = Finger(ctx, pg)
        pg.evaluate(WATCH)
        rest = pg.evaluate(SITE)
        check("at rest: the script is here, the mark hidden, and the page stands where a tab's stands",
              rest["hidden"] and rest["mark"] == [0, 0, 0, 0] and (tab_first is None or rest["first"] == tab_first),
              f"first thing under the top bar at {rest['first']}, a tab's {tab_first}")
        quiet_ = pg.evaluate(UNSAID)
        check("...and it is nothing to a screen reader: the mark and its ring each say so themselves (an outside checker counts"
              " a drawing hidden only by its own word), and nothing in it takes the keyboard",
              quiet_ == {"mark": "true", "ring": "true", "focus": "false", "tab": 0}, f"{quiet_}")
        check("at its top the app's frame does not stretch by itself (html.pull-top; the frame's overscroll none)",
              "pull-top" in rest["root"].split() and rest["over"] == "none", f"html {rest['root']!r}, overscroll-behavior-y {rest['over']}")

        f.pull(201, 300, 80, hold=True)
        part = pg.evaluate(SITE)
        d = depth_for(80)
        check(f"a finger 80px down: the gap is {d}px, half the travel past the first 8, and opens under the top bar",
              not part["hidden"] and near(part["mark"][3], d) and near(part["mark"][1], rest["top"][1] + rest["top"][3])
              and part["cls"] == "is-pulling", f"gap {part['mark']}, the top bar {part['top']}, says {part['cls']!r}")
        check("...the top bar and the bar along the bottom stay, and the page under the gap comes down by it",
              part["top"] == rest["top"] and part["nav"] == rest["nav"] and near(part["first"][1], rest["first"][1] + d)
              and part["first"][3] == rest["first"][3] and part["y"] == 0,
              f"top bar {rest['top']} -> {part['top']}; first thing {rest['first'][1]} -> {part['first'][1]}; scrolled {part['y']}")
        in_gap = part["ring"][1] >= part["mark"][1] - 0.6 and part["ring"][1] + part["ring"][3] <= part["mark"][1] + part["mark"][3] + 0.6
        check("...a ring in the gap, whole inside it, in the pen's own purple and weight, as far drawn as the pull is far",
              in_gap and part["stroke"] == part["brand"] and part["weight"] == "2.1px" and near(part["dash"], d / READY * 42.4, 0.4),
              f"ring {part['ring']} in gap {part['mark']}; stroke {part['stroke']} (--brand {part['brand']}) {part['weight']}; "
              f"{part['dash']:.1f}px of 42.4 drawn at {d}/{READY}")
        check("...no words, no ground of its own and no shadow: the page's ground shows in the gap",
              part["words"] == "" and part["shadow"] == ["none", "none"] and part["ground"] == ["rgba(0, 0, 0, 0)", "rgba(0, 0, 0, 0)"],
              f"words {part['words']!r}, shadows {part['shadow']}, grounds {part['ground']}")
        check("...and while it is pulled the frame scrolls nowhere by itself (html.pull-on)",
              "pull-on" in part["root"].split() and part["flow"] == "hidden", f"html {part['root']!r}, the frame's overflow-y {part['flow']}")

        f.to(201, 300 + 150)
        far = pg.evaluate(SITE)
        d = depth_for(150)
        check(f"150px down: {d}px is far enough ({READY}); the ring is drawn as far as it goes, three quarters round, and holds in the middle of a {READY}px gap",
              near(far["mark"][3], d) and far["cls"] == "is-pulling is-ready" and near(far["dash"], 42.4, 0.2)
              and near(far["ring"][1] - far["mark"][1], 20), f"gap {far['mark'][3]}, says {far['cls']!r}, ring {far['ring'][1] - far['mark'][1]:.1f}px under the gap's top, drawn {far['dash']:.1f}")
        f.to(201, 300 + 420)
        deep = pg.evaluate(SITE)
        check(f"however far the finger goes the gap stops at {MAX}px", near(deep["mark"][3], MAX), f"420px down: gap {deep['mark'][3]}")

        # Pushed back up past where it began, and let go: nothing happened.
        f.to(201, 300 + 60)
        back = pg.evaluate(SITE)
        f.to(201, 280)
        closed = pg.evaluate(SITE)
        f.up()
        pg.wait_for_timeout(700)
        after = pg.evaluate(SITE)
        check("pushed back up, the gap closes with the finger and the page does not scroll under it; let go, nothing happened",
              near(back["mark"][3], depth_for(60)) and near(closed["mark"][3], 0) and closed["y"] == 0 and after["hidden"]
              and after["first"] == rest["first"] and after["y"] == 0 and after["seen"] == 1 and "pull-on" not in after["root"].split(),
              f"at 60px {back['mark'][3]}, above the start {closed['mark'][3]} (scrolled {closed['y']}); after: hidden {after['hidden']}, "
              f"first thing {after['first']}, reloaded {after['seen'] != 1}")

        # Let go short of far enough: it glides shut. First asked without reading it (a check of motion must not help it).
        f.pull(201, 300, 100, hold=True)
        held = pg.evaluate(SITE)["mark"][3]
        f.up()
        moving = pg.evaluate(UNDER_WAY, "[data-pull]")
        pg.wait_for_timeout(700)
        check("let go short of it: the gap is gliding shut two frames later (its height, on the page's own clock)",
              "height" in moving, f"held at {held}px; running two frames after letting go: {moving}")
        f.pull(201, 300, 100, hold=True)
        f.up()
        ok, said = glides(pg.evaluate(FRAMES, ["[data-pull]", "height", 40]), held)
        pg.wait_for_timeout(300)
        end = pg.evaluate(SITE)
        check("...read on every frame it falls to nothing in steps, never in one; then the mark is hidden and the page where it stood",
              ok and end["hidden"] and end["first"] == rest["first"] and end["seen"] == 1, said)

        # WHAT NEVER STARTS ONE.
        def nothing(label, act, undo=None, reason=""):
            # A row that cannot go on is a red row, never a stop: where a pull that should not have begun reloads the
            # page, what the row put on it is gone, and the page is made ready again for the rows after it.
            act()
            mid = pg.evaluate(SITE)
            f.up()
            pg.wait_for_timeout(450)
            try:
                if undo:
                    undo()
                end = pg.evaluate(SITE)
            except Exception:  # noqa: BLE001
                end = {"hidden": None, "seen": None}
            check(f"never: {label}", mid["hidden"] and end["hidden"] and end["seen"] == 1 and "pull-on" not in mid["root"].split(),
                  f"mark hidden {mid['hidden']}, reloaded {end['seen'] != 1}{reason}")
            if end["seen"] != 1:
                pg.wait_for_load_state("load")
                pg.wait_for_function(WIRED, timeout=20000)
                pg.evaluate(WATCH)

        pg.evaluate("() => { const s = document.createElement('div'); s.id = 'tall'; s.style.height = '1600px'; document.querySelector('#main > .col').appendChild(s); document.body.scrollTop = 40; }")
        pg.wait_for_timeout(350)
        away = pg.evaluate(SITE)
        nothing("a page not at its top (40px down)", lambda: f.pull(201, 300, 200, hold=True),
                undo=lambda: (pg.evaluate("() => { document.body.scrollTop = 0; }"), pg.wait_for_timeout(350)))
        check("away from the top the frame's own stretch is back (pull-top goes once the scroll has come to rest), and returns at the top",
              "pull-top" not in away["root"].split() and away["over"] == "auto" and "pull-top" in pg.evaluate(SITE)["root"].split(),
              f"40px down: html {away['root']!r}, overscroll {away['over']}; at the top again: {pg.evaluate(SITE)['root']!r}")

        def sideways():
            # Its first move is down far enough to be a pull, and further across than down: across wins.
            f.down(120, 300)
            f.send("touchMove", [(150, 320)])
            f.x, f.y = 150, 320
            f.landed()
            f.to(150, 520)
        nothing("a finger that goes sideways first (30 across and 20 down, then straight down)", sideways)

        def two():
            f.down(201, 300)
            f.to(201, 300 + 170)
            f.send("touchStart", [(201, 470), (120, 520)])
            f.landed()
        two()
        second = pg.evaluate(SITE)
        f.up()
        pg.wait_for_timeout(700)
        end = pg.evaluate(SITE)
        check("never: a second finger; one that lands mid-pull lets it go (it glides back, and nothing reloads)",
              "is-back" in second["cls"] and "is-pulling" not in second["cls"] and end["hidden"] and end["seen"] == 1,
              f"as the second finger landed the mark said {second['cls']!r}; after: hidden {end['hidden']}, reloaded {end['seen'] != 1}")

        pg.evaluate("() => { const i = document.createElement('input'); i.id = 'typed'; i.style.cssText = 'font-size:16px;display:block'; document.querySelector('#main > .col').prepend(i); i.focus(); }")
        nothing("a field with the keyboard up", lambda: f.pull(201, 420, 200, hold=True),
                undo=lambda: pg.evaluate("() => document.getElementById('typed').remove()"))

        pg.evaluate("() => { const o = document.createElement('div'); o.id = 'own'; o.style.cssText = 'height:120px;touch-action:none'; document.querySelector('#main > .col').prepend(o); }")
        own = pg.evaluate("() => { const b = document.getElementById('own').getBoundingClientRect(); return [b.x + b.width / 2, b.y + b.height / 2]; }")
        nothing("a thing with a gesture of its own under the finger (touch-action: none, as a drawing being scrubbed)",
                lambda: f.pull(own[0], own[1], 200, hold=True), undo=lambda: pg.evaluate("() => document.getElementById('own').remove()"))

        pg.evaluate("() => document.documentElement.classList.add('is-splashing')")
        nothing("the splash (it covers the page: a finger on it is the splash's)", lambda: f.pull(201, 300, 200, hold=True),
                undo=lambda: pg.evaluate("() => document.documentElement.classList.remove('is-splashing')"))

        bar = rest["nav"]
        nothing("the bar along the bottom (a pull begins on the page or its top bar)",
                lambda: f.pull(bar[0] + bar[2] * 0.3, bar[1] + 6, 56, hold=True))

        opened = pg.evaluate("""() => { const o = document.querySelector('[data-site-menu]'); if (!o) return false; o.click(); return true; }""")
        pg.wait_for_timeout(600)
        sheet_up = pg.evaluate("() => { const s = document.getElementById('siteMenu'); return !!s && !s.hidden; }")
        f.pull(201, 200, 220, hold=True)
        mid = pg.evaluate(SITE)
        f.up()
        pg.wait_for_timeout(700)
        end = pg.evaluate(SITE)
        check("never: a sheet open (the ☰'s): a finger down it is the sheet's, and the page's mark stays hidden",
              opened and sheet_up and mid["hidden"] and end["hidden"] and end["seen"] == 1,
              f"the ☰ opened {opened}, its sheet up {sheet_up}; mark hidden {mid['hidden']}, reloaded {end['seen'] != 1}")
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
        if pg.evaluate("() => { const s = document.getElementById('siteMenu'); return !!s && !s.hidden; }"):
            pg.reload(wait_until="load")
            pg.wait_for_function(WIRED, timeout=20000)
            pg.evaluate(WATCH)

        # A PAGE THAT CANNOT COME BACK IS NOT LEFT FOR. The app has no reload button: a reload that fails leaves the
        # phone's own error page. So the pull asks the site first (the mark's data-pull-ask, the host's health
        # check), while the ring turns, and only a yes in time reloads.
        from social.words import SITE_WORDS
        ask = pg.evaluate("() => document.querySelector('[data-pull]').getAttribute('data-pull-ask')")
        check("the page's mark names where to ask whether the page can come back: the host's health check",
              ask == "/healthz", f"data-pull-ask {ask!r}")
        ask_at = ask or "/healthz"
        heard = []
        pg.on("request", lambda r: heard.append(r.method) if urlparse(r.url).path == ask_at else None)
        TOAST = "() => { const t = document.querySelector('[data-site-toasts] .mu-toast'); return t && !t.hidden ? t.querySelector('[data-mute-said]').textContent.trim() : null; }"
        NO_TOAST = "() => { const t = document.querySelector('[data-site-toasts] .mu-toast'); return !t || t.hidden; }"

        def not_left(act, settle_ms, undo=None):
            """A far pull, let go, then `settle_ms`: what the page says after, the mark's moments meanwhile, what was
            asked. `undo` puts the world back (the signal, the address) before anything else is asked of it. A page
            that left is the row's red, never a stop."""
            pg.wait_for_function(NO_TOAST, timeout=9000)
            pg.evaluate("() => { document.body.scrollTop = 0; }")
            pg.wait_for_timeout(350)
            pg.evaluate(WATCH)
            del heard[:]
            act()
            pg.wait_for_timeout(settle_ms)
            try:
                now, toast, moments = pg.evaluate(SITE), pg.evaluate(TOAST), [m.split("@") for m in pg.evaluate(SEEN).split("|") if m]
            except Exception as exc:  # noqa: BLE001
                now, toast, moments = {"seen": None, "hidden": None}, f"the page left ({type(exc).__name__})", []
            if undo:
                undo()
            if now["seen"] != 1:
                pg.goto(BASE + "/", wait_until="load")
                pg.wait_for_function(WIRED, timeout=20000)
            return now, toast, moments, list(heard)

        # WITH NO SIGNAL nothing reloads, nothing is asked, and the ring never catches.
        ctx.set_offline(True)
        pg.wait_for_function("() => navigator.onLine === false", timeout=5000)
        dark, toast, moments, asked_ = not_left(lambda: f.pull(201, 300, 220), 900, undo=lambda: ctx.set_offline(False))
        check("with no signal a far pull reloads nothing and asks nothing: the ring never catches, the gap glides shut and the toast"
              " says the site's own sentence",
              dark["seen"] == 1 and dark["hidden"] and toast == SITE_WORDS["network"] and not asked_ and not any("is-busy" in m[0] for m in moments),
              f"reloaded {dark['seen'] != 1}, mark hidden {dark['hidden']}, toast {toast!r}, asked {asked_}, caught {any('is-busy' in m[0] for m in moments)}")
        pg.wait_for_function("() => navigator.onLine !== false", timeout=5000)
        pg.wait_for_timeout(300)

        # A SIGNAL THAT CARRIES NOTHING: the phone says it is online, and the site's address cannot be reached.
        pg.route("**" + ask_at, lambda route: route.abort())
        lost, toast, moments, asked_ = not_left(lambda: f.pull(201, 300, 220), 900, undo=lambda: pg.unroute("**" + ask_at))
        caught = [m for m in moments if "is-busy" in m[0]]
        # As the gap closes after a no the ring turns on: stopped there it would snap back upright in sight.
        closing = [m for m in caught if m[1] == "0px"]
        check("with a signal that carries nothing (the site cannot be reached) a far pull asks once, the ring turning, and reloads"
              " nothing: the gap glides shut, the ring still turning as it goes, and the toast says the same sentence",
              lost["seen"] == 1 and lost["hidden"] and toast == SITE_WORDS["network"] and asked_ == ["HEAD"]
              and bool(caught) and any(m[2] == "turning" for m in caught) and bool(closing) and all(m[2] == "turning" for m in closing),
              f"reloaded {lost['seen'] != 1}, mark hidden {lost['hidden']}, toast {toast!r}, asked {asked_}, the mark while it asked {caught[:2]},"
              f" as it closed {closing[:2]}")

        # A SITE THAT IS DOWN says so (503, a deploy not ready): its page would not come back either.
        pg.route("**" + ask_at, lambda route: route.fulfill(status=503, body="not ready\n", content_type="text/plain"))
        down, toast, moments, asked_ = not_left(lambda: f.pull(201, 300, 220), 900, undo=lambda: pg.unroute("**" + ask_at))
        check("a site that answers it is not ready (503) is not left for either: nothing reloads, and the toast says so",
              down["seen"] == 1 and down["hidden"] and toast == SITE_WORDS["network"] and asked_ == ["HEAD"],
              f"reloaded {down['seen'] != 1}, mark hidden {down['hidden']}, toast {toast!r}, asked {asked_}")

        # AN ANSWER THAT NEVER COMES is waited five seconds for, the ring turning and the gap at rest, and no longer.
        held = []
        pg.route("**" + ask_at, lambda route: held.append(route))
        pg.wait_for_function(NO_TOAST, timeout=9000)
        pg.evaluate("() => { document.body.scrollTop = 0; }")
        pg.wait_for_timeout(350)
        pg.evaluate(WATCH)
        f.pull(201, 300, 220)
        pg.wait_for_timeout(2500)
        try:
            waiting = pg.evaluate(SITE)
            turning = pg.evaluate("() => document.querySelector('.pull-ring').getAnimations().filter(a => a.playState === 'running').length")
            again = pg.evaluate("() => new Promise(done => { const m = document.querySelector('[data-pull]'), t0 = performance.now();"
                                " (function look() { if (m.hidden) return done(Math.round(performance.now() - t0));"
                                " if (performance.now() - t0 > 6000) return done(null); setTimeout(look, 50); })(); })")
            end, toast = pg.evaluate(SITE), pg.evaluate(TOAST)
        except Exception as exc:  # noqa: BLE001
            waiting, turning, again = {"cls": None, "mark": [0, 0, 0, 0], "seen": None}, 0, None
            end, toast = {"seen": None, "hidden": None}, f"the page left ({type(exc).__name__})"
        pg.unroute("**" + ask_at)
        for route in held:
            try:
                route.abort()
            except Exception:  # noqa: BLE001
                pass
        check(f"an answer that never comes is waited for with the ring turning and the gap at rest at {READY}px, five seconds and no"
              " longer: then the gap glides shut, nothing has reloaded and the toast says so",
              waiting["cls"] is not None and "is-busy" in waiting["cls"] and near(waiting["mark"][3], READY) and turning >= 1
              and again is not None and 1500 <= again <= 3600 and end["seen"] == 1 and end["hidden"] and toast == SITE_WORDS["network"],
              f"2.5s after letting go the mark says {waiting['cls']!r}, {waiting['mark'][3]}px, {turning} turning; shut {again} ms after that"
              f" (the wait is 5000, the glide 420); reloaded {end['seen'] != 1}, toast {toast!r}")
        if end["seen"] != 1:
            pg.goto(BASE + "/", wait_until="load")
            pg.wait_for_function(WIRED, timeout=20000)
        pg.wait_for_function(NO_TOAST, timeout=9000)

        # FAR ENOUGH AND LET GO.
        pg.evaluate("() => { document.body.scrollTop = 0; }")
        pg.wait_for_timeout(350)
        pg.evaluate(WATCH)
        del heard[:]
        went = reloads(pg, lambda: f.pull(201, 300, 220))
        seen = pg.evaluate(SEEN)
        moments = [m.split("@") for m in seen.split("|") if m]
        busy = [m for m in moments if "is-busy" in m[0]]
        check(f"far enough and let go: the ring turns, the gap comes to rest at {READY}px, the site is asked once and says yes,"
              " and the page reloads",
              went and bool(busy) and busy[-1][1] == f"{READY}px" and busy[-1][2] == "turning" and pg.evaluate("() => window.__seen || null") is None
              and heard == ["HEAD"],
              f"the page went {went}; the mark's last word before it: {busy[-1] if busy else moments[-3:]}; asked {heard}")
        pg.wait_for_function(WIRED, timeout=20000)
        fresh = pg.evaluate(SITE)
        check("...and the page that comes back is at rest", fresh["hidden"] and fresh["first"] == rest["first"], f"{fresh['first']}")
        ctx.close()

        # THE BARE PAGE UNDER A SHORT ONE'S LAST THING IS THE PAGE TOO (Dec 24). An empty Gallery ends well above the
        # bar; a finger on the empty ground under it is on <body> itself, in nothing the page named, and a pull begun
        # there did nothing. The bar along the bottom is still no place to begin one (the row above).
        ctx, pg, asked = open_app(b, "/explore")
        f = Finger(ctx, pg)
        pg.evaluate(WATCH)
        short = pg.evaluate("""() => { const m = document.getElementById('main').getBoundingClientRect(), n = document.querySelector('nav.nav').getBoundingClientRect();
            const y = Math.round((m.bottom + n.top) / 2), e = document.elementFromPoint(201, y);
            return { main: Math.round(m.bottom), nav: Math.round(n.top), y, under: e ? e.tagName.toLowerCase() : null }; }""")
        f.pull(201, short["y"], 80, hold=True)
        bare = pg.evaluate(SITE)
        f.to(201, short["y"] - 10)
        f.up()
        pg.wait_for_timeout(700)
        shut = pg.evaluate(SITE)
        check("a short page (an empty Gallery): a finger drawn down the bare page under its last thing opens the gap as anywhere"
              " else, and pushed back up nothing happened",
              short["nav"] - short["main"] >= 80 and short["under"] == "body" and not bare["hidden"] and near(bare["mark"][3], depth_for(80))
              and bare["cls"] == "is-pulling" and shut["hidden"] and shut["seen"] == 1,
              f"the page ends at {short['main']}, the bar begins at {short['nav']}; at {short['y']} the finger is on <{short['under']}>;"
              f" pulled 80: gap {bare['mark'][3]}, says {bare['cls']!r}; after, hidden {shut['hidden']}")
        ctx.close()

        # REDUCE MOTION.
        ctx, pg, asked = open_app(b, "/", still=True)
        f = Finger(ctx, pg)
        pg.evaluate(WATCH)
        rest2 = pg.evaluate(SITE)
        f.pull(201, 300, 80, hold=True)
        part = pg.evaluate(SITE)
        f.to(201, 300 + 200)
        far = pg.evaluate(SITE)
        check("Reduce Motion: nothing moves (the page stands, the mark takes no room); the ring fades in as the pull goes",
              part["first"] == rest2["first"] and far["first"] == rest2["first"] and near(part["mark"][3], 0) and near(far["mark"][3], 0)
              and "is-still" in far["cls"] and near(part["opacity"], depth_for(80) / READY, 0.02) and far["opacity"] == 1,
              f"first thing {rest2['first'][1]} -> {part['first'][1]} -> {far['first'][1]}; opacity {part['opacity']} then {far['opacity']}; says {far['cls']!r}")
        under = far["ring"][1] >= far["top"][1] + far["top"][3] - 0.6
        check("...where it sits, under the top bar, on a round of the page's own ground with a line round it and no soft shadow",
              under and far["ground"][1] not in ("rgba(0, 0, 0, 0)", "") and "0px 0px 0px" in far["shadow"][1] and near(far["ring"][2], 40) and near(far["ring"][3], 40),
              f"ring {far['ring']} under the bar's foot {far['top'][1] + far['top'][3]}; ground {far['ground'][1]}; shadow {far['shadow'][1]}")
        f.to(201, 300 + 40)
        f.up()
        pg.wait_for_timeout(700)
        gone = pg.evaluate(SITE)
        check("...let go short of it: it goes, and nothing reloads", gone["hidden"] and gone["seen"] == 1, f"hidden {gone['hidden']}")
        pg.evaluate(WATCH)
        went = reloads(pg, lambda: f.pull(201, 300, 220))
        moments = [m.split("@") for m in pg.evaluate(SEEN).split("|") if m]
        busy = [m for m in moments if "is-busy" in m[0]]
        check("...far enough and let go it reloads, and the ring never turns",
              went and bool(busy) and all(m[2] == "still" for m in busy), f"the page went {went}; busy: {busy[-1] if busy else moments[-3:]}")
        ctx.close()

        # THE RING READS ON THE PAGE, light and dark, off the paint.
        for theme in ("light", "dark"):
            ctx, pg, asked = open_app(b, "/", theme=theme, scale=2)
            f = Finger(ctx, pg)
            f.pull(201, 300, 200, hold=True)
            st = pg.evaluate(SITE)
            x, y, w, h = st["ring"]
            im = shot(pg, {"x": x - 8, "y": y - 8, "width": w + 16, "height": h + 16})
            ground = im.getpixel((2, 2))
            ink = max((im.getpixel((i, j)) for i in range(im.width) for j in range(im.height)), key=lambda c: contrast(c, ground))
            ratio = contrast(ink, ground)
            check(f"{theme}: the ring reads on the page's ground, 3 to 1 and more, off the paint",
                  ratio >= 3.0, f"ink {ink} on {ground}: {ratio:.2f} to 1")
            f.to(201, 280)
            f.up()
            ctx.close()

        # NOT ON THE FULL-SCREEN FEED NOR THE FIRST STEPS: in process, signed in (they are a member's pages).
        _tmp = tempfile.mkdtemp(prefix="skribl-pull-")
        import owndb  # noqa: E402
        OWN = owndb.fresh(os.path.join(_tmp, "pull.db"))
        os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-pull-suite", "SKRIBL_SOCIAL": "1"})
        import hashlib
        import hmac
        from app import app, db  # noqa: E402
        import social.security as security  # noqa: E402
        from social.models import Person, new_person_id, utcnow  # noqa: E402
        with app.app_context():
            db.create_all()
            me = Person(public_id=new_person_id(), handle="ana", handle_key="ana", display_name="Ana Ruiz",
                        user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow())
            db.session.add(me)
            db.session.commit()
            public_id = me.public_id
        with app.test_request_context("/"):
            site = security.site()
            cookie = site.serializer.dumps({"s": "harness-pull", "p": public_id, "g": 1})
        client = app.test_client()
        client.set_cookie(security.COOKIE, cookie)
        got = {}
        for name, path in (("Home", "/"), ("the Gallery", "/explore"), ("Settings", "/you"), ("the full-screen feed", "/bloobtoob"), ("the first steps", "/first")):
            r = client.get(path, follow_redirects=False)
            html = r.get_data(as_text=True)
            got[name] = (r.status_code, html.count('data-pull="page"'), "class=\"watching\"" in html or "class=\"stepping\"" in html)
        check("a member's Home, Gallery and Settings carry the mark once; the full-screen feed and the first steps carry none",
              all(got[n][:2] == (200, 1) for n in ("Home", "the Gallery", "Settings"))
              and all(got[n][0] == 200 and got[n][1] == 0 and got[n][2] for n in ("the full-screen feed", "the first steps")),
              f"{got}")

    # ------------------------------------------------------------------ 3
        # THE CATCH (the owner's "A and yes", Dec 24). As the pull is far enough the ring gives one tiny hop, and a
        # phone that lets a page tick, ticks. Once a catch; again only when eased back well under it and down again.
        ctx, pg, asked = open_app(b, "/", init=TICKS)
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        f = Finger(ctx, pg)
        f.pull(201, 300, 120, hold=True, rest=False)              # 56px of gap: not yet
        before = [pg.evaluate(HOPS), pg.evaluate(TICKED)]
        f.to(201, 300 + 150, rest=False)                          # 71px: it catches
        hop, ticked = pg.evaluate(HOPS), pg.evaluate(TICKED)
        travel = pg.evaluate(TRAVEL) or {}
        check(f"as the pull catches ({READY}px) the ring gives one tiny hop: up 5px, a hair below (1px), home, in 380 ms on the"
              " pen's own curve; and a phone that lets a page tick is asked for one, 15 ms; nothing of either before the catch",
              before == [[], []] and hop == [HOP_WANT] and ticked == [15]
              and near(travel.get("up"), -5, 0.05) and near(travel.get("under"), 1, 0.05) and travel.get("first") == 0
              and near(travel.get("last"), 0, 0.05),
              f"before the catch {before}; at it, hops {hop}, ticks {ticked}; the hop's own travel {travel}")
        f.to(201, 300 + 200, rest=False)                          # further down: it has caught already
        further = [pg.evaluate(HOPS), pg.evaluate(TICKED)]
        f.to(201, 300 + 128, rest=False)                          # eased back to 60px: under the catch, not well under it
        f.to(201, 300 + 150, rest=False)
        nearly = [pg.evaluate(HOPS), pg.evaluate(TICKED)]
        f.to(201, 300 + 100, rest=False)                          # 46px: well under it (12px and more)
        f.to(201, 300 + 150, rest=False)
        again = [pg.evaluate(HOPS), pg.evaluate(TICKED)]
        check("...once a catch: pulled further, nothing more; eased back a little under it and down again, nothing more; eased back"
              " well under it (12px and more) and down again, it catches again: one hop and one tick more",
              further == [[], [15]] and nearly == [[], [15]] and again == [[HOP_WANT], [15, 15]],
              f"further {further}; nearly {nearly}; again {again}")
        f.to(201, 280)
        f.up()
        pg.wait_for_timeout(600)
        check("...and the page said nothing was wrong through it", errors == [], f"{errors}")
        ctx.close()

        # REDUCE MOTION: nothing hops. The tick is no motion on the screen, and the one sign of the catch left: given.
        ctx, pg, asked = open_app(b, "/", still=True, init=TICKS)
        f = Finger(ctx, pg)
        f.pull(201, 300, 150, hold=True, rest=False)
        still_now = [pg.evaluate(HOPS), pg.evaluate(TICKED), pg.evaluate(SITE)["cls"]]
        f.to(201, 280)
        f.up()
        pg.wait_for_timeout(500)
        check("Reduce Motion: as the pull catches the ring does not hop, and the phone's tick is given all the same",
              still_now[0] == [] and still_now[1] == [15] and "is-still" in still_now[2] and "is-ready" in still_now[2], f"{still_now}")
        ctx.close()

        # A PHONE WITH NO TICK TO GIVE (an iPhone: there is no such thing to call): asked nothing, and the hop is given.
        ctx, pg, asked = open_app(b, "/", init=NO_TICK)
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        f = Finger(ctx, pg)
        has = pg.evaluate("() => typeof navigator.vibrate")
        f.pull(201, 300, 150, hold=True, rest=False)
        bare = pg.evaluate(HOPS)
        f.to(201, 280)
        f.up()
        pg.wait_for_timeout(500)
        check("a phone with no tick to give (an iPhone) is asked for none: the hop is given, and nothing goes wrong",
              has == "undefined" and bare == [HOP_WANT] and errors == [], f"navigator.vibrate is {has}; hops {bare}; errors {errors}")
        ctx.close()

        # NO SIGNAL, on the site: that pull will not reload, so it has not caught: no hop and no tick.
        ctx, pg, asked = open_app(b, "/", init=TICKS)
        f = Finger(ctx, pg)
        asks = pg.evaluate("() => document.querySelector('[data-pull]').getAttribute('data-pull-ask')")
        ctx.set_offline(True)
        pg.wait_for_function("() => navigator.onLine === false", timeout=5000)
        f.pull(201, 300, 150, hold=True, rest=False)
        deaf = [pg.evaluate(HOPS), pg.evaluate(TICKED), pg.evaluate(SITE)["cls"]]
        f.to(201, 280)
        f.up()
        ctx.set_offline(False)
        pg.wait_for_timeout(500)
        check("with no signal the site's pull has not caught (it will not reload): the ring draws as far as it goes, and neither"
              " hops nor ticks",
              bool(asks) and deaf[0] == [] and deaf[1] == [] and "is-ready" in deaf[2], f"asks {asks!r}; {deaf}")
        ctx.close()

        # THE HOP IS THE PAD PEN'S OWN, MOVE FOR MOVE: "ready" is said one way. Read off the two files.
        pull_js = (ROOT / "skribl" / "static" / "lib" / "pullrefresh.js").read_text(encoding="utf-8")
        pen_js = (ROOT / "skribl" / "static" / "lib" / "penswoosh.js").read_text(encoding="utf-8")
        flat = lambda t: " ".join(t.split())
        check("the hop is the Pad pen's own when it is ready, move for move: both files write the same four moves, 380 ms, the same curve",
              flat(pull_js).count(HOP_MOVES) == 1 and flat(pen_js).count(HOP_MOVES) == 1
              and flat(pull_js).count(HOP_PACE) == 1 and flat(pen_js).count(HOP_PACE) == 1,
              f"the moves: the pull's {flat(pull_js).count(HOP_MOVES)}, the pen's {flat(pen_js).count(HOP_MOVES)};"
              f" the pace: {flat(pull_js).count(HOP_PACE)}, {flat(pen_js).count(HOP_PACE)}")

    if want("3"):
        print("\n3 — THE PAD AND FLIP, IN THE APP")
        for name, path, canvas, bar_y in (("the Pad", "/skribl-pad", "canvas", 40), ("Flip", "/flip", "pad", 36)):
            ctx, pg, asked = open_app(b, path)
            f = Finger(ctx, pg)
            pg.evaluate(WATCH)
            rest = pg.evaluate(PAD)
            check(f"{name}: at rest the mark is hidden and the page is one screen, at its top",
                  rest["hidden"] and rest["app"][:2] == [0, 0] and rest["moved"] == "" and rest["y"] == 0, f"page {rest['app']}")
            check(f"{name}: in the app the top bar starts no scroll of the page's own, and a pinch still zooms (touch-action)",
                  rest["touch"] == "pinch-zoom", f"touch-action {rest['touch']!r}")

            # A line first, so there is a drawing to carry and to bring back.
            px, py = rest["paper"][0] + rest["paper"][2] * 0.5, rest["paper"][1] + rest["paper"][3] * 0.45
            f.down(px - 60, py)
            f.to(px + 60, py + 30, step=6)
            f.up()
            pg.wait_for_timeout(500)
            drawn = pg.evaluate(PAD)
            pixels = pg.evaluate("(id) => document.getElementById(id).toDataURL()", canvas)

            # THE PAPER: a pull that starts on it is a line.
            f.down(px - 40, py + 60)
            f.to(px - 40, py + 60 + 220, step=8)
            mid = pg.evaluate(PAD)
            f.up()
            pg.wait_for_timeout(700)
            line = pg.evaluate(PAD)
            check(f"{name}: a finger drawn down the paper is a line, never a pull (\"a downward stroke must never reload the page\")",
                  mid["hidden"] and mid["moved"] == "" and line["ink"] > drawn["ink"] > rest["ink"] and line["seen"] == 1,
                  f"points {rest['ink']} -> {drawn['ink']} -> {line['ink']}; mark hidden {mid['hidden']}; reloaded {line['seen'] != 1}")
            pixels = pg.evaluate("(id) => document.getElementById(id).toDataURL()", canvas)

            # THE TOP BAR: the whole page comes down as one piece.
            bx = rest["bar"][0] + 54
            f.pull(bx, bar_y, 80, hold=True)
            part = pg.evaluate(PAD)
            d = depth_for(80)
            carried = pg.evaluate("(id) => document.getElementById(id).toDataURL()", canvas)
            check(f"{name}: a finger 80px down the top bar brings the whole page down {d}px as one piece, bar and all",
                  near(part["app"][1], d) and near(part["bar"][1], rest["bar"][1] + d) and near(part["mark"][3], d) and part["mark"][1] == 0
                  and part["cls"] == "is-pulling" and part["y"] == 0,
                  f"page {rest['app'][1]} -> {part['app'][1]}, bar {rest['bar'][1]} -> {part['bar'][1]}, gap {part['mark']}, says {part['cls']!r}")
            check(f"{name}: ...the paper is carried, never resized: its box, its bitmap and every pixel on it as they were",
                  near(part["paper"][1], line["paper"][1] + d) and part["paper"][2:] == line["paper"][2:] and part["bitmap"] == line["bitmap"]
                  and carried == pixels and part["ink"] == line["ink"],
                  f"paper {line['paper']} -> {part['paper']}; bitmap {line['bitmap']} -> {part['bitmap']}; pixels the same {carried == pixels}")
            in_gap = part["ring"][1] >= -0.6 and part["ring"][1] + part["ring"][3] <= part["mark"][3] + 0.6
            check(f"{name}: ...a ring in the gap, whole inside it, as far drawn as the pull is far; no shadow",
                  in_gap and near(part["dash"], d / READY * 42.4, 0.4) and part["shadow"] == ["none", "none"],
                  f"ring {part['ring']} in a {part['mark'][3]}px gap; {part['dash']:.1f}px drawn; shadows {part['shadow']}")
            f.to(bx, bar_y + 150)
            far = pg.evaluate(PAD)
            check(f"{name}: 150px down is far enough; the ring is drawn as far as it goes, three quarters round",
                  far["cls"] == "is-pulling is-ready" and near(far["mark"][3], depth_for(150)) and near(far["dash"], 42.4, 0.2),
                  f"gap {far['mark'][3]}, says {far['cls']!r}")
            f.to(bx, bar_y - 10)
            f.up()
            moving = pg.evaluate(UNDER_WAY, ".app")
            pg.wait_for_timeout(700)
            back = pg.evaluate(PAD)
            check(f"{name}: pushed back up and let go, nothing happened: the page is where it was, no button pressed, nothing reloaded",
                  back["hidden"] and back["app"] == rest["app"] and back["paper"] == line["paper"] and back["moved"] == "" and back["glow"] == ""
                  and not back["sheet"] and back["seen"] == 1 and back["ink"] == line["ink"],
                  f"page {back['app']}, paper {back['paper']}, a sheet open {back['sheet']}, reloaded {back['seen'] != 1}")

            # A PRESS AT A PULL'S END PRESSES NOTHING. An engine that sends a click as a dragged finger lifts would
            # open whatever button the bar holds there: the click is sent here as such an engine would, a moment
            # after the finger lifts; and the same click a second later, when no pull has just ended, opens the menu.
            MENU = "() => { const m = document.getElementById('menuBtn') || document.getElementById('moreBtn'); m.click(); }"
            f.pull(bx, bar_y, 100, hold=True)
            f.up()
            pg.evaluate(MENU)
            pg.wait_for_timeout(350)
            eaten = not pg.evaluate(PAD)["sheet"]
            pg.wait_for_timeout(700)
            pg.evaluate(MENU)
            pg.wait_for_timeout(600)
            opens = pg.evaluate(PAD)["sheet"]
            check(f"{name}: a click that comes as a pull ends presses nothing (the bar's buttons are under the finger); a second later the same click opens the menu",
                  eaten and opens, f"swallowed at the pull's end {eaten}; opens the menu afterwards {opens}")
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(600)
            if pg.evaluate(PAD)["sheet"]:
                pg.mouse.click(5, 5)
                pg.wait_for_timeout(600)

            f.pull(bx, bar_y, 100, hold=True)
            held = pg.evaluate(PAD)["app"][1]
            f.up()
            moving = pg.evaluate(UNDER_WAY, ".app")
            pg.wait_for_timeout(700)
            check(f"{name}: let go short of it, the page is gliding back two frames later (translate, on the page's own clock)",
                  "translate" in moving, f"held {held}px down; running two frames after letting go: {moving}")
            f.pull(bx, bar_y, 100, hold=True)
            f.up()
            ok, said = glides(pg.evaluate(FRAMES, [".app", "top", 40]), held)
            pg.wait_for_timeout(300)
            check(f"{name}: ...read on every frame it comes back in steps, never in one", ok, said)

            # ONLY THE TOP BAR: a finger that starts anywhere else in the page, off the paper too, starts nothing.
            off = pg.evaluate("""() => {
              for (let y = 60; y < innerHeight - 20; y += 6) for (let x = 3; x < innerWidth; x += 7) {
                const e = document.elementFromPoint(x, y);
                if (!e || !e.closest('.app') || e.closest('.header') || e.closest('canvas, button, a, input, [role=button]')) continue;
                let own = false;
                for (let n = e; n && n !== document.body; n = n.parentElement) { const t = getComputedStyle(n).touchAction; if (t !== 'auto' && t !== 'manipulation') own = true; }
                if (!own && y + 150 < innerHeight) return [x, y, e.className || e.tagName];
              }
              return null; }""")
            if off:
                f.pull(off[0], off[1], 140, hold=True)
                mid = pg.evaluate(PAD)
                f.up()
                pg.wait_for_timeout(500)
                end = pg.evaluate(PAD)
            check(f"{name}: only the top bar starts one: a finger drawn down from elsewhere in the page (off the bar, off the paper) starts nothing",
                  bool(off) and mid["hidden"] and mid["moved"] == "" and end["seen"] == 1,
                  f"from {off}; mark hidden {off and mid['hidden']}; reloaded {off and end['seen'] != 1}")

            # NEVER WHILE THE PAGE SAYS SOMETHING IS OPEN (html.skribl-sheet: a menu, a sheet, a drawer; lib/opensurfaces.js).
            pg.evaluate("() => document.documentElement.classList.add('skribl-sheet')")
            f.pull(bx, bar_y, 200, hold=True)
            mid = pg.evaluate(PAD)
            f.up()
            pg.wait_for_timeout(450)
            pg.evaluate("() => document.documentElement.classList.remove('skribl-sheet')")
            end = pg.evaluate(PAD)
            check(f"{name}: never while the page says a menu, a sheet or a drawer is open (html.skribl-sheet)",
                  mid["hidden"] and mid["moved"] == "" and end["seen"] == 1, f"mark hidden {mid['hidden']}; reloaded {end['seen'] != 1}")

            # NEVER WITH THE MENU OPEN.
            pg.evaluate("() => { const m = document.getElementById('menuBtn') || document.getElementById('moreBtn'); if (m) m.click(); }")
            pg.wait_for_timeout(600)
            menu = pg.evaluate(PAD)
            f.pull(bx, bar_y, 200, hold=True)
            mid = pg.evaluate(PAD)
            f.up()
            pg.wait_for_timeout(500)
            end = pg.evaluate(PAD)
            check(f"{name}: never with the menu open", menu["sheet"] and mid["hidden"] and mid["moved"] == "" and end["seen"] == 1,
                  f"the menu open {menu['sheet']}; mark hidden {mid['hidden']}; reloaded {end['seen'] != 1}")
            pg.keyboard.press("Escape")
            pg.wait_for_timeout(600)
            if pg.evaluate(PAD)["sheet"]:
                pg.mouse.click(5, 5)
                pg.wait_for_timeout(600)

            # FAR ENOUGH AND LET GO: it reloads, and the drawing comes back.
            pg.evaluate(WATCH)
            before = pg.evaluate(PAD)["ink"]
            went = reloads(pg, lambda: f.pull(bx, bar_y, 220), timeout=30000)
            moments = [m.split("@") for m in pg.evaluate(SEEN).split("|") if m]
            busy = [m for m in moments if "is-busy" in m[0]]
            if went:
                pg.wait_for_function(WIRED, timeout=20000)
                try:
                    pg.wait_for_function("() => { try { return (typeof frames !== 'undefined' && frames.length ? frames.reduce((n, f) => n + ((f && f.strokes) ? f.strokes.length : 0), 0) : strokes.length) > 0; } catch (e) { return false; } }", timeout=15000)
                except Exception:  # noqa: BLE001 -- a drawing that does not come back is the next row's red
                    pass
            again = pg.evaluate(PAD)
            check(f"{name}: far enough and let go: the ring turns, the page rests {READY}px down, and it reloads",
                  went and bool(busy) and busy[-1][1] == f"{READY}px" and busy[-1][2] == "turning" and again["seen"] is None,
                  f"the page went {went}; the mark's last word before it: {busy[-1] if busy else moments[-3:]}")
            check(f"{name}: ...and the drawing comes back, every point of it, on a page at rest",
                  again["ink"] == before and before > 0 and again["hidden"] and again["app"] == rest["app"],
                  f"points {before} before, {again['ink']} after; page {again['app']}")
            ctx.close()

            # THE GAP IS THE PAGE'S OWN GROUND, with no line where it meets the page: a column of bare ground off the paint.
            for theme in ("light", "dark"):
                ctx, pg, asked = open_app(b, path, theme=theme)
                f = Finger(ctx, pg)
                st = pg.evaluate(PAD)
                col = {"x": 150, "y": 0, "width": 1, "height": int(st["bar"][1] + 4)}
                at_rest = [shot(pg, col).getpixel((0, j)) for j in range(col["height"])]
                side = {"x": 3, "y": 0, "width": 1, "height": 600}
                side_rest = [shot(pg, side).getpixel((0, j)) for j in range(600)]
                f.pull(st["bar"][0] + 54, bar_y, 150, hold=True)
                pulled = [shot(pg, col).getpixel((0, j)) for j in range(col["height"])]
                side_pulled = [shot(pg, side).getpixel((0, j)) for j in range(600)]
                worst = max(max(abs(a[k] - c[k]) for k in range(3)) for a, c in zip(at_rest + side_rest, pulled + side_pulled))
                check(f"{name}, {theme}: the gap is the page's own ground, with no line where it meets the page (bare ground, at rest and pulled 71px, within one step)",
                      worst <= 1, f"the most any pixel differs down two columns of bare ground: {worst} of 255")
                f.to(st["bar"][0] + 54, bar_y - 10)
                f.up()
                ctx.close()

            # REDUCE MOTION.
            ctx, pg, asked = open_app(b, path, still=True)
            f = Finger(ctx, pg)
            pg.evaluate(WATCH)
            rest2 = pg.evaluate(PAD)
            f.pull(rest2["bar"][0] + 54, bar_y, 200, hold=True)
            far = pg.evaluate(PAD)
            under = far["ring"][1] >= far["bar"][1] + far["bar"][3] - 0.6
            check(f"{name}, Reduce Motion: the page stands still; the ring shows under the top bar, on a ground of its own, as strong as the pull is far",
                  far["app"] == rest2["app"] and far["paper"] == rest2["paper"] and far["moved"] == "" and "is-still" in far["cls"]
                  and far["opacity"] == 1 and under and near(far["ring"][2], 40),
                  f"page {far['app']}, ring {far['ring']} under the bar's foot {far['bar'][1] + far['bar'][3]}, opacity {far['opacity']}, says {far['cls']!r}")
            f.to(rest2["bar"][0] + 54, bar_y + 30)
            f.up()
            pg.wait_for_timeout(600)
            gone = pg.evaluate(PAD)
            check(f"{name}, Reduce Motion: let go short of it, it goes and nothing reloads", gone["hidden"] and gone["seen"] == 1, f"hidden {gone['hidden']}")
            ctx.close()

        # THE CATCH, ON THE EDITORS (one script, so the same): from the top bar, the hop and the tick as it catches;
        # and no address is asked there, so no signal changes nothing of it.
        for name, path, bar_y in (("the Pad", "/skribl-pad", 40), ("Flip", "/flip", 36)):
            ctx, pg, asked = open_app(b, path, init=TICKS)
            f = Finger(ctx, pg)
            bx = pg.evaluate(PAD)["bar"][0] + 54
            f.pull(bx, bar_y, 120, hold=True, rest=False)
            before = [pg.evaluate(HOPS), pg.evaluate(TICKED)]
            f.to(bx, bar_y + 150, rest=False)
            hop, ticked = pg.evaluate(HOPS), pg.evaluate(TICKED)
            travel = pg.evaluate(TRAVEL) or {}
            f.to(bx, bar_y + 20)
            f.up()
            pg.wait_for_timeout(600)
            ctx.set_offline(True)
            pg.wait_for_function("() => navigator.onLine === false", timeout=5000)
            f.pull(bx, bar_y, 150, hold=True, rest=False)
            offline = [pg.evaluate(HOPS), pg.evaluate(TICKED)]
            f.to(bx, bar_y + 20)
            f.up()
            ctx.set_offline(False)
            pg.wait_for_timeout(500)
            check(f"{name}: the same catch from its top bar: nothing before it; at it the ring's one hop (5px up, 1px under, home,"
                  " 380 ms) and the phone's tick; and with no signal the same again, since an editor comes back from the phone's own copy",
                  before == [[], []] and hop == [HOP_WANT] and ticked == [15] and near(travel.get("up"), -5, 0.05)
                  and near(travel.get("under"), 1, 0.05) and offline == [[HOP_WANT], [15, 15]],
                  f"before {before}; at the catch {hop}, {ticked}, travel {travel}; with no signal {offline}")
            ctx.close()

        # NEVER INSIDE A POST: there the editor is a sheet over a page, and its page carries no mark.
        import urllib.request
        inside = {}
        for name, path in (("the Pad in a post", "/skribl-pad?compose=1"), ("Flip in a post", "/flip?compose=1"), ("the Pad", "/skribl-pad"), ("Flip", "/flip")):
            html = urllib.request.urlopen(BASE + path, timeout=20).read().decode("utf-8", "replace")
            inside[name] = html.count('data-pull="app"')
        check("inside a post the editors' pages carry no mark; their own pages carry it once",
              inside == {"the Pad in a post": 0, "Flip in a post": 0, "the Pad": 1, "Flip": 1}, f"{inside}")

    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" +
      ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
