#!/usr/bin/env python3
"""The wait a hand can feel: from a tap to the first ink that shows, measured off the screen.

    python3 harness/tools/firstink.py STATE.json [base] [runs]        (a practice site: practice_site.py)

docs/THREE-DAYS.md, "The wait a hand can feel" (Dec 23): "Time Home to Make to the first visible,
correct stroke ... A ready flag is only a step on the way: the measure is first ink." firstopen.py
stops when the Pad says it is ready. An artist stops waiting when the right colour shows under their
finger, so this one reads THE SCREEN: Chrome's own screencast of the page (the frames a phone would
show, each with the moment it was shown), with nothing asked of the page while it works. A finger
(real touch input) makes a short stroke at a new place a few times a second from the moment the
journey's last tap is made, as an impatient hand would, and the frames say:

  paper     the canvas's paper first shows where the finger will draw
  first ink ink of the pen's own colour first shows on a stroke's path: THE MEASURE
  lost      strokes made before that one that left nothing (a hand that drew and got no line)
  ready     the editor's own mark (`__skriblBoot`), for comparison: the step on the way
  shown     for a drawing that was already made (back, watch): when it first shows, once the screen where
            it will be has been seen without it

THE JOURNEYS, each from a signed-in page already open (a person is on Home, or in their Studio), the
editor's own files never fetched before (a new browser each run), at a slow phone's speed (the CPU
slowed 4x, 1.6 Mbps, 150 ms: firstopen.py's "slow"; PROFILE=mid or quick as there):

  make      Home, the pencil, Draw: the Pad over the page
  studio    the Studio, Draw: the Pad on its own page
  flip      Home, the pencil, Flip: Flip over the page
  back      the Studio, Keep drawing on a piece already there: the drawing first shown, then first ink
  watch     a post's own page: its drawing first shown (the picture), then the first frame of it playing

Medians of `runs` (3). A measuring rig: it changes nothing and is not a suite. The box must be quiet
(one workload at a time), or the numbers are the box's.
"""
import base64
import io
import json
import os
import statistics
import sys
import time

from PIL import Image
from playwright.sync_api import sync_playwright

STATE = json.load(open(sys.argv[1])) if len(sys.argv) > 1 else sys.exit(__doc__)
BASE = sys.argv[2] if len(sys.argv) > 2 else "http://localhost:5002"
RUNS = int(sys.argv[3]) if len(sys.argv) > 3 else 3
WHO = os.environ.get("WHO", "owner")
ONLY = [j for j in os.environ.get("JOURNEYS", "").split(",") if j]
PROFILES = {"slow": (150, 1.6, 4), "mid": (100, 5, 2), "quick": (40, 20, 1)}
_lat, _mbps, CPU = PROFILES[os.environ.get("PROFILE", "slow")]
NET = {"offline": False, "latency": _lat, "downloadThroughput": _mbps * 1024 * 1024 / 8, "uploadThroughput": 750 * 1024 / 8}
PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True,
             service_workers="block", color_scheme=os.environ.get("SCHEME", "light"))
PEN = (124, 92, 255)          # the pen's starting colour, Skribl purple #7c5cff


def near(px, rgb, tol=60):
    return sum(abs(a - b) for a, b in zip(px[:3], rgb)) <= tol


class Screen:
    """Chrome's screencast of one page: every frame it showed, with its moment on Chrome's own clock."""

    def __init__(self, page):
        self.cdp = page.context.new_cdp_session(page)
        self.frames = []          # (seconds on the screencast's clock, PNG bytes)
        self.cdp.on("Page.screencastFrame", self._frame)
        # A NEW PAGE STARTS THE FILM AGAIN. Chrome sends the next frame only once the last was answered,
        # and a frame of the page that is going cannot be: the film stopped there, a second after the tap,
        # with the new page never seen (Dec 23: a draft coming back read as four frames and nothing shown).
        self.cdp.send("Page.enable")
        self.nav = None           # when the page the tap asked for took the screen (its document committed)
        self.cdp.on("Page.frameNavigated", self._navigated)
        self.cdp.on("Page.frameStartedLoading", self._again)
        self._again()

    def _navigated(self, ev):
        if not ev.get("frame", {}).get("parentId"):
            self.nav = time.time()
        self._again()

    def _again(self, _ev=None):
        try:
            self.cdp.send("Page.startScreencast", {"format": "png", "everyNthFrame": 1})
        except Exception:  # noqa: BLE001 -- the page is between two documents: the next event asks again
            pass

    def _frame(self, ev):
        self.frames.append((ev["metadata"]["timestamp"], base64.b64decode(ev["data"])))
        try:
            self.cdp.send("Page.screencastFrameAck", {"sessionId": ev["sessionId"]})
        except Exception:  # noqa: BLE001 -- the page went (a new page loads): its last frame is in
            pass

    def now(self):
        """The screencast's clock, read through the page's own (wall seconds, as its frames carry)."""
        return time.time()

    def stop(self):
        try:
            self.cdp.send("Page.stopScreencast")
        except Exception:  # noqa: BLE001
            pass
        return self.frames


def finger(cdp, x, y, dx=34, steps=6, ms=90):
    """A short stroke with a finger: real touch input, down, a few moves, up."""
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y, "id": 1, "force": 0.5}]})
    for k in range(1, steps + 1):
        time.sleep(ms / 1000 / steps)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x + dx * k / steps, "y": y, "id": 1, "force": 0.5}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def tap(cdp, x, y):
    cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y, "id": 1}]})
    cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})


def centre(page, selector, text=None):
    loc = page.locator(selector)
    if text is not None:
        loc = loc.filter(has_text=text)
    for i in range(loc.count()):
        if loc.nth(i).is_visible():
            # Brought to the middle of the screen first, as a person scrolls to it: a tile far down the
            # page, or one under the bar at the foot, is not where a finger can reach yet.
            loc.nth(i).evaluate("e => e.scrollIntoView({ block: 'center' })")
            page.wait_for_timeout(350)
            b = loc.nth(i).bounding_box()
            return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2
    raise RuntimeError(f"nothing visible for {selector!r} {text!r}")


# Where the impatient finger draws: a column of short strokes down the canvas's middle, each at a row of
# its own, so one stroke's ink is never read as another's. (The canvas fills the phone between the bars.)
SPOTS = [(120 + 60 * (k % 3), 250 + 42 * k) for k in range(11)]


def read(frames, t_tap, strokes, paper_at):
    """What the frames say: when the paper showed, when ink of the pen's colour first showed on a stroke's
    path, and which stroke it was."""
    out = {"paper": None, "ink": None, "stroke": None, "frames": len(frames)}
    for ts, png in frames:
        if ts < t_tap:
            continue
        im = Image.open(io.BytesIO(png)).convert("RGB")
        sx, sy = im.width / 402.0, im.height / 874.0
        if out["paper"] is None:
            px = im.getpixel((int(paper_at[0] * sx), int(paper_at[1] * sy)))
            if paper_at[2](px):
                out["paper"] = round(ts - t_tap, 3)
        for k, (t_made, x, y) in enumerate(strokes):
            if ts < t_made:
                continue
            hits = sum(1 for u in range(4, 31, 3)
                       for v in (-2, 0, 2)
                       if near(im.getpixel((int((x + u) * sx), int((y + v) * sy))), PEN))
            if hits >= 3:
                out["ink"], out["stroke"] = round(ts - t_tap, 3), k
                return out
    return out


def marks(im, box, skip=4):
    """Where a region is drawn on, as a set of sampled places: a pixel well darker than paper and page
    (cream, white, lilac), whatever its colour, a dark ink's among them. Light pages only: the rig's own
    (SCHEME=dark reads the other way round and is not measured here)."""
    sx, sy = im.width / 402.0, im.height / 874.0
    out = set()
    for y in range(box[1], box[3], skip):
        for x in range(box[0], box[2], skip):
            r, g, b_ = im.getpixel((int(x * sx), int(y * sy)))[:3]
            if r + g + b_ < 600:
                out.add((x, y))
    return out


def inked(im, box, skip=4):
    return len(marks(im, box, skip))


def settled(frames, t_tap, box, since, slack=0.06):
    """When what the screen ends on in `box` first shows, on the page the tap asked for (`since`): the
    first frame there that differs from the last frame in no more than `slack` of the places either
    marks. For a drawing brought back whole (a draft opened again): the editor's starter shows long before."""
    if not frames or since is None:
        return None
    last = marks(Image.open(io.BytesIO(frames[-1][1])).convert("RGB"), box)
    if len(last) < 8:
        return None
    for ts, png in frames:
        if ts < since:
            continue
        now = marks(Image.open(io.BytesIO(png)).convert("RGB"), box)
        if len(now ^ last) <= slack * max(len(now | last), 1):
            return round(ts - t_tap, 3)
    return None


def shown(frames, t_tap, box, since, least=6):
    """When a drawing that was already made first shows in `box`, on the page the tap asked for (`since`:
    when that page took the screen; the one before it shows the same drawing in a card, and may fade)."""
    if since is None:
        return None
    for ts, png in frames:
        if ts < since:
            continue
        if inked(Image.open(io.BytesIO(png)).convert("RGB"), box) >= least:
            return round(ts - t_tap, 3)
    return None


def journey(b, name):
    ctx = b.new_context(**PHONE)
    ctx.add_cookies(STATE["people"][WHO]["cookies"])
    page = ctx.new_page()
    cdp = ctx.new_cdp_session(page)
    start = {"make": "/", "flip": "/", "studio": "/studio", "back": "/studio", "watch": "/"}[name]
    page.goto(BASE + start, wait_until="load")
    page.wait_for_timeout(1200)
    cdp.send("Network.enable")
    cdp.send("Network.emulateNetworkConditions", NET)
    cdp.send("Emulation.setCPUThrottlingRate", {"rate": CPU})
    row = {"journey": name}
    # The canvas's own paper where the finger will draw: Paper's cream in light (#f6f2ea), the dark ground in
    # dark; never the page's white or lilac under it.
    paper = (200, 430, lambda px: near(px, (246, 242, 234), 14) or near(px, (13, 15, 20), 14))
    if name in ("make", "flip"):
        x, y = centre(page, "[data-make]:visible, .nav-make:visible, a[href$='/make']:visible")
        tap(cdp, x, y)
        page.wait_for_selector("#composeSheet:visible", timeout=20000)
        x, y = centre(page, "#composeSheet button, #composeSheet a, #composeSheet [role=button]", "Draw" if name == "make" else "Flip")
    elif name == "studio":
        x, y = centre(page, "main a, main button", "Draw")
    elif name == "back":
        x, y = centre(page, "main a, main button", "Keep drawing")
    else:
        x, y = centre(page, "article a.post-open, article .post-media a, article a[href*='/p/']")
    # Where a drawing that was already made shows: the canvas's middle on the Pad, a post's drawing on its page.
    # (On a post's page its words come first: the region starts under them, in the drawing's own box.)
    region = (60, 300, 340, 640) if name == "back" else (40, 300, 360, 740)
    screen = Screen(page)
    page.wait_for_timeout(250)
    t_tap = time.time()
    tap(cdp, x, y)
    strokes = []
    if name in ("watch", "back"):
        # Nothing is drawn: the wait is for what is already there to show. Watched for as long as a slow
        # phone takes to bring the page and its drawing. WAITED THROUGH PLAYWRIGHT, NOT time.sleep: the
        # film's frames are answered from this thread, and asleep it answers none, so Chrome sends no more
        # (Dec 23: four frames, all from before the tap). The wait asks nothing of the page.
        page.wait_for_timeout(12000 * CPU / 4)
    else:
        boot = "flip" if name == "flip" else "pad"
        t_ready = None
        for k, (sx_, sy_) in enumerate(SPOTS):
            page.wait_for_timeout(450)
            try:
                strokes.append((time.time(), sx_, sy_))
                finger(cdp, sx_, sy_)
            except Exception as exc:  # noqa: BLE001
                row["err"] = str(exc)[:120]
                break
            if t_ready is None:
                try:
                    frames_ = [page] + list(page.frames)
                    if any(f.evaluate(f"() => !!(window.__skriblBoot && window.__skriblBoot.{boot})") for f in page.frames):
                        t_ready = time.time() - t_tap
                except Exception:  # noqa: BLE001 -- a frame on its way
                    pass
        row["ready"] = round(t_ready, 2) if t_ready else None
        page.wait_for_timeout(1500)
    frames = screen.stop()
    got = read(frames, t_tap, strokes, paper)
    row.update(got)
    if name in ("watch", "back"):
        row["page"] = round(screen.nav - t_tap, 3) if screen.nav else None
        row["shown"] = (settled if name == "back" else shown)(frames, t_tap, region, screen.nav)
        row.pop("ink", None)
        row.pop("stroke", None)
        if name == "watch":
            row.pop("paper", None)
    else:
        row["lost"] = got["stroke"] if got["stroke"] is not None else len(strokes)
    ctx.close()
    return row


def main():
    names = ONLY or ["make", "studio", "flip", "back", "watch"]
    out = {}
    with sync_playwright() as p:
        b = p.chromium.launch()
        for name in names:
            rows = []
            for r in range(RUNS):
                row = journey(b, name)
                rows.append(row)
                print(name, r + 1, row, flush=True)
            med = {}
            for k in ("page", "paper", "ink", "shown", "ready", "lost"):
                vals = [x[k] for x in rows if x.get(k) is not None]
                med[k] = statistics.median(vals) if vals else None
            out[name] = med
            print("==", name, "median:", med, flush=True)
        b.close()
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
