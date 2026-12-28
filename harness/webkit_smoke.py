#!/usr/bin/env python3
"""Skribl in WebKit, on an iPhone-sized screen: the engine Safari is built on.

THE OWNER'S CALL, after v328: a WebKit check on the full run GitHub makes
after each merge, built like the Firefox one (harness/firefox_smoke.py), so a
pull request stays quiet. It costs nothing (ubuntu-latest, a public
repository). The build container has no WebKit, so its first real run is CI's.

WHAT IT IS AND IS NOT. Playwright's WebKit is the WebKit engine built for
Linux, not Safari on an iPhone: it finds what WebKit itself does differently
(a script error Chromium forgives, a feature it lacks, a request it refuses),
and not what iOS does (the ringer switch, the Home Screen app, SF, touch on
glass). The owner's phone stays the word on those (docs/DEVICE-CHECKLIST.md).
Video is not asked here: this build records through a media stack an iPhone
does not have, so its answer would describe neither.

What someone opening Skribl on an iPhone meets first, read from the thing
itself, on Playwright's "iPhone 15" (its screen, scale, touch and user agent):

  * the Pad, Flip, the Gallery, the Library and a share link load and boot;
  * a stroke on each editor leaves ink: the drawing's own data, and pixels on
    its canvas that differ from its ground; the Pad's replay plays;
  * each editor posts through its own sheet, ticked public; the Pad's link
    plays and shows ink; the Gallery shows both posts; the Library lists both;
  * a photo behind the drawing, zoomed in, stays inside the canvas's round
    corners on both editors (Safari has let a moving layer out of one), and the
    canvas's one close shadow falls on the page beside it;
  * a drawing's words, its Bloob: the field's letters under their ink; and in
    the Pad, the paper turned over and back;
  * How it works, lost on the way once: Retry brings it;
  * on every page: no script throws, nothing is logged as an error, and no
    request to Skribl fails or answers 400 or more. Warnings are printed, not
    failed. A page with any of these is saved as a full-page screenshot under
    SKRIBL_SMOKE_SHOTS (CI keeps the folder as an artifact);
  * each page's load is printed from the browser's own navigation timing:
    first byte, DOMContentLoaded and load, in ms. A baseline, not a gate.

BLOOBY'S OWN PAGES TOO (Dec 23; the three days' brief, day two, 5: "Main's
iPhone-engine check walks the Pad, Flip and Skribl's old pages. It has never
opened Home, a post, the Studio or BloobToob. Grow it to walk this story").
The story is the brief's: a line of a poem typed in Make, the page lost, the
line still there; posted; a hill drawn under the next one, in the Pad over the
page; a friend's moon, drawn back; and the first artist finding it. Then the
rooms (the Studio, the full-screen feed, a profile and its tabs, Settings),
the pull to refresh as the Home Screen app has it, and the phone's own
stopwatch. On a server of this smoke's own (a database through
harness/owndb.py, as the site's suites start theirs), with two members MADE
WITHOUT A PASSKEY: this engine has no authenticator to play one here, so each
is a row and a sign-in cookie signed with that server's own key. So joining
and signing in are not asked here: Chromium's suites and the owner's phone
ask those. A FINGER IS PLAYED BY EVENTS OF A FINGER'S SHAPE, MADE IN THE PAGE,
for the pull (this engine takes no touch from outside), which asks what the
page does with a finger, not what an iPhone does with one.

NOT A verify_ SUITE, on purpose, as firefox_smoke.py is not: a bare run or a
seal here could only skip it, and a skip proves nothing. CI's webkit job
installs WebKit, runs this through run_harness.sh, and fails when it skipped.
"""
import atexit
import io
import json
import math
import os
import re
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from urllib.parse import urlparse

from assertions import make_check
import bloobpage
import browsing

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
HOST = urlparse(BASE).netloc
ROOT = Path(__file__).resolve().parents[1]
SHOTS = os.environ.get("SKRIBL_SMOKE_SHOTS", "")
results = []
check = make_check(results, with_detail=True)

# THE ENGINE IS WEBKIT. SKRIBL_SMOKE_ENGINE=chromium runs the same steps on
# Chromium with the same phone, which is how this file is checked where there
# is no WebKit: the steps must hold on the engine the battery already trusts
# before a red here can be read as WebKit's.
ENGINE = os.environ.get("SKRIBL_SMOKE_ENGINE", "webkit")
PHONE = "iPhone 15"

# INK: as firefox_smoke.py reads it, pixels of the canvas's backing store that
# differ from its own corner (its ground), sampled every fourth pixel.
INK = """(sel) => { const c = document.querySelector(sel), x = c.getContext('2d');
  const d = x.getImageData(0, 0, c.width, c.height).data; let n = 0;
  for (let i = 0; i < d.length; i += 16)
    if (Math.abs(d[i] - d[0]) + Math.abs(d[i + 1] - d[1]) + Math.abs(d[i + 2] - d[2]) + Math.abs(d[i + 3] - d[3]) > 90) n++;
  return n; }"""

# The page's load, from the browser's own navigation timing (Level 2, which
# window.performance.timing is the old spelling of): ms from the start of the
# navigation.
TIMING = """() => { const n = performance.getEntriesByType('navigation')[0];
  return n ? { firstByte: Math.round(n.responseStart), domContentLoaded: Math.round(n.domContentLoadedEventEnd),
               load: Math.round(n.loadEventEnd), bytes: n.transferSize || 0 } : null; }"""


def draw(pg, sel):
    """One long stroke: down, sixty moves, up. The pointer is a mouse even on
    the phone, as a stylus would be; touch is the device check's."""
    box = pg.locator(sel).bounding_box()
    x0, y0 = box["x"] + box["width"] * 0.2, box["y"] + box["height"] * 0.4
    pg.mouse.move(x0, y0)
    pg.mouse.down()
    for i in range(60):
        pg.mouse.move(x0 + i * box["width"] * 0.01, y0 + math.sin(i / 6) * box["height"] * 0.12)
        pg.wait_for_timeout(16)
    pg.mouse.up()
    pg.wait_for_timeout(300)


def post(pg, title, tick):
    """The editor's own Post sheet, ticked public: the share link it answers with."""
    pg.click("#postBtn")
    pg.wait_for_selector("#postTitleInput", state="visible", timeout=5000)
    pg.fill("#postTitleInput", title)
    pg.click(tick)
    ticked = pg.evaluate("() => document.getElementById('postPublicInput').checked")
    res = browsing.submit_post(pg)
    return ticked, res


#: Two members of the smoke's own site, made in its database with no passkey, and a sign-in cookie for each,
#: signed with that server's key (its SECRET_KEY, through the site's own serializer). Printed as one line of JSON.
MAKE_PEOPLE = """
import json, os
from app import app, db
import social.security as security
from social.models import Person, new_person_id, utcnow
ids = {}
with app.app_context():
    db.create_all()
    for handle, name in (("mira", "Mira Okafor"), ("juno", "Juno Park")):
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name,
                   user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow())
        db.session.add(p)
        db.session.commit()
        ids[handle] = p.public_id
with app.test_request_context("/"):
    site = security.site()
    print(json.dumps({"cookie": security.COOKIE,
                      "people": {h: site.serializer.dumps({"s": "smoke-" + h, "p": pid, "g": 1}) for h, pid in ids.items()}}))
"""


def blooby_server():
    """A server of the smoke's own, and its two members' cookies: (its address, the cookie's name, {handle: value}, its log)."""
    import owndb
    tmp = tempfile.mkdtemp(prefix="smoke-blooby-")
    own = owndb.fresh(os.path.join(tmp, "site.db"))
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0))
        port = sk.getsockname()[1]
    base = f"http://localhost:{port}"
    env = dict(os.environ, DATABASE_URL=own.url, SECRET_KEY="smoke-blooby-" + secrets.token_hex(8), SKRIBL_CSRF_PROTECT="1",
               SKRIBL_STAND_IN="0", SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
    for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY", "SKRIBL_DEMO_LOGIN_KEY",
              "SKRIBL_SOCIAL_HOSTS", "SKRIBL_SOCIAL_HOME_HOSTS", "BLOOBY_LOCK"):
        env.pop(k, None)
    made = subprocess.run([sys.executable, "-c", MAKE_PEOPLE], cwd=ROOT, env=env, check=True, capture_output=True, text=True, timeout=180)
    who = json.loads(made.stdout.strip().splitlines()[-1])
    log = open(os.path.join(tmp, "server.log"), "w")
    server = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(port), "--no-reload"],
                              cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)

    def stop():
        server.terminate()
        try:
            server.wait(10)
        except subprocess.TimeoutExpired:
            server.kill()
    atexit.register(stop)
    for _ in range(160):
        try:
            with urllib.request.urlopen(base + "/healthz", timeout=2) as r:
                if r.status == 200:
                    break
        except Exception:  # noqa: BLE001
            time.sleep(0.25)
    else:
        raise RuntimeError(f"the smoke's own site on {port} did not answer: {open(os.path.join(tmp, 'server.log')).read()[-400:]}")
    return base, who["cookie"], who["people"], log.name


#: One finger, played by events of a finger's shape made in the page: down at (x, y0), drawn to y1 in steps, each on
#: a frame of its own, and lifted or held. PLAIN EVENTS, WITH A FINGER'S FIELDS PUT ON THEM: this engine takes no
#: touch from outside, and will not make a Touch of its own either ("Illegal constructor", its first run on CI).
#: What listens for a finger is asked by the event's name and reads its touches, which these have.
FINGER = """([x, y0, y1, lift]) => new Promise(done => {
  const el = document.elementFromPoint(x, y0);
  const send = (type, y, on) => { const ev = new Event(type, { bubbles: true, cancelable: true, composed: true });
    const t = { identifier: 1, target: el, clientX: x, clientY: y, pageX: x, pageY: y, screenX: x, screenY: y };
    for (const [k, v] of [['touches', on ? [t] : []], ['targetTouches', on ? [t] : []], ['changedTouches', [t]]])
      Object.defineProperty(ev, k, { value: v });
    el.dispatchEvent(ev); };
  send('touchstart', y0, true);
  const n = Math.max(1, Math.round(Math.abs(y1 - y0) / 10));
  let i = 0;
  const step = () => { i++; send('touchmove', y0 + (y1 - y0) * i / n, true);
    if (i < n) requestAnimationFrame(step);
    else requestAnimationFrame(() => requestAnimationFrame(() => { if (lift) send('touchend', y1, false); done(true); })); };
  requestAnimationFrame(step);
})"""


def section(name, run, after=None):
    """Run one page's steps; a step that throws is a failed check that says
    where, so one broken page does not hide what the others found. `after`
    puts away (and photographs) a page the throw left open."""
    try:
        run()
    except Exception as e:
        check(f"{name}: every step ran", False, f"{type(e).__name__}: {str(e).splitlines()[0][:240]}")
        if after:
            after(True)


with sync_playwright() as p:
    try:
        b = getattr(p, ENGINE).launch()
    except Exception as e:   # no build of it installed: CI's job installs one
        print(f"SKIP: {ENGINE} is not installed ({str(e).splitlines()[0][:120]})")
        sys.exit(0)
    device = dict(p.devices[PHONE])
    device.pop("default_browser_type", None)
    print(f"{ENGINE} {b.version}, as {PHONE}: {device['viewport']['width']}x{device['viewport']['height']} "
          f"at {device['device_scale_factor']}x")
    ctx = b.new_context(**device)
    got = {"pad": "", "flip": ""}
    timings = []
    pages_seen = []

    def watched(pg, path, host):
        """A page's listeners: what it throws, logs and fails, kept for EVERY PAGE below."""
        rec = {"path": path, "thrown": [], "errors": [], "warnings": [], "failed": [], "pg": pg}
        pg.on("pageerror", lambda e: rec["thrown"].append(str(e)[:300]))
        pg.on("console", lambda m: (rec["errors"] if m.type == "error" else rec["warnings"]).append(m.text[:300])
              if m.type in ("error", "warning") else None)
        pg.on("requestfailed", lambda r: rec["failed"].append((f"{r.method} {r.url[:160]}: {r.failure}", r))
              if urlparse(r.url).netloc == host else None)
        pg.on("response", lambda r: rec["failed"].append((f"{r.request.method} {r.url[:160]}: HTTP {r.status}", None))
              if r.status >= 400 and urlparse(r.url).netloc == host else None)
        pages_seen.append(rec)
        return rec

    def failed(rec):
        """What a page asked for and did not get. NOT WHAT WAS STILL ON ITS WAY WHEN ITS PAGE WAS PUT AWAY: a post's Pad closed as
        its drawing is added, How it works still coming behind it for whoever might ask (main red after #1578, one row)."""
        def put_away(r):
            try:
                return bool(re.search("cancel|abort", r.failure or "", re.I)) and r.frame.is_detached()
            except Exception:   # (a worker's own asking has no page)
                return False
        return [t for t, r in rec["failed"] if not (r and put_away(r))]

    def page(path):
        """Open `path` with its listeners on: what it throws, logs and fails."""
        pg = ctx.new_page()
        watched(pg, path, HOST)
        browsing.goto(pg, BASE, path)
        pg.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); }")
        t = pg.evaluate(TIMING)
        if t:
            timings.append((path, t))
        return pg

    def done(pg, broke=False):
        """Before a page closes: if it threw, logged an error, had a request
        fail or stopped a step, keep a full-page screenshot of it as it is."""
        rec = next(r for r in pages_seen if r["pg"] is pg)
        rec["closed"] = True
        if SHOTS and (broke or rec["thrown"] or rec["errors"] or failed(rec)):
            os.makedirs(SHOTS, exist_ok=True)
            name = rec["path"].strip("/").replace("/", "-") or "pad"
            try:
                pg.screenshot(path=os.path.join(SHOTS, f"{ENGINE}-{name}.png"), full_page=True)
                print(f"    (a screenshot of it: {ENGINE}-{name}.png)")
            except Exception as e:   # a page that never loaded may have nothing to show
                print(f"    (no screenshot of it: {type(e).__name__})")
        pg.close()

    def left_open(broke):
        for rec in pages_seen:
            if not rec.get("closed"):
                done(rec["pg"], broke)

    def pad():
        pg = page("/skribl-pad")
        draw(pg, "#canvas")
        pts, ink = pg.evaluate("() => strokes.length"), pg.evaluate(INK, "#canvas")
        check("the Pad boots, and a stroke is drawing data and ink on its canvas",
              pts > 10 and ink > 50, f"{pts} points, {ink} ink samples")
        pg.click("#recordBtn")
        pg.wait_for_timeout(400)
        pg.click("#playBtn")
        pg.wait_for_timeout(600)
        check("...its replay plays, with the scrubber up",
              pg.evaluate("() => playing && !document.getElementById('playScrub').hidden"))
        pg.evaluate("() => { if (playing) document.getElementById('playBtn').click(); }")
        pg.wait_for_timeout(400)
        ticked, res = post(pg, f"{ENGINE} smoke, Pad", ".post-check")
        got["pad"] = res["url"] or ""
        check("...and it posts through its own sheet, ticked public, and gets its link",
              ticked and "/s/" in got["pad"], str(res))
        # ITS SHARP ONE (lib/postedcard.js sharp; the owner, Dec 13: "The
        # resolution on the feed images is poor"): WebKit may not write a WebP
        # (it answers a PNG, megabytes), so the editor falls back to a JPEG.
        # Either is what /s/<id>/poster?w=l serves; the blank means none came.
        pid = got["pad"].rstrip("/").split("/")[-1]
        sharp = pg.evaluate("""(u) => fetch(u, { redirect: 'manual' }).then(r => ({ status: r.status,
            type: (r.headers.get('content-type') || '').split(';')[0] }), e => ({ status: 0, type: String(e) }))""",
                            f"{BASE}/s/{pid}/poster?w=l")
        check("...and its sharp one comes with it, a WebP or a JPEG (the feed rests on it)",
              sharp["status"] == 200 and sharp["type"] in ("image/webp", "image/jpeg"), str(sharp))
        done(pg)

    def flip():
        pg = page("/flip")
        draw(pg, "#pad")
        pts, ink = pg.evaluate("() => frames[0].strokes.length"), pg.evaluate(INK, "#pad")
        check("Flip boots, and a stroke is drawing data and ink on its page",
              pts > 10 and ink > 50, f"{pts} points, {ink} ink samples")
        ticked, res = post(pg, f"{ENGINE} smoke, Flip", "#postSheet .post-check")
        got["flip"] = res["url"] or ""
        check("...and it posts through its own sheet, ticked public, and gets its link",
              ticked and "/s/" in got["flip"], str(res))
        done(pg)

    def corners():
        # THE CANVAS'S ROUND CORNERS, WITH A PHOTO ZOOMED IN (Dec 21). The frame
        # is a rounded box that clips, and the layer in it moves; Safari once let
        # such a layer out of the curve, and a mask on the frame held it in. The
        # mask went, since it cuts off the close shadow outside the frame too, for
        # a layer of the frame's own (styles.css, isolation), and this is the one
        # place that engine can be asked. Read off a photograph of the screen.
        from PIL import Image
        pic = io.BytesIO()
        Image.new("RGB", (900, 1600), (230, 20, 20)).save(pic, "PNG")
        scale = device["device_scale_factor"]
        for name, path, frame, take in (("the Pad", "/skribl-pad", ".canvas-wrap", "#photoInput"), ("Flip", "/flip", ".flip-wrap", "#imageInput")):
            pg = page(path)
            pg.set_input_files(take, {"name": "red.png", "mimeType": "image/png", "buffer": pic.getvalue()})
            pg.wait_for_timeout(1200)
            for _ in range(3):
                pg.evaluate("() => document.getElementById('zoomInBtn').click()")
                pg.wait_for_timeout(250)
            pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
            pg.wait_for_timeout(500)
            x, y, w, h = pg.evaluate("(q) => { const r = document.querySelector(q).getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }", frame)
            shot = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
            at = lambda a, b: shot.getpixel((int(a * scale), int(b * scale)))
            red = lambda c: c[0] > 170 and c[1] < 100 and c[2] < 100
            out = [at(x + 1.2, y + 1.2), at(x + w - 1.6, y + 1.2), at(x + 1.2, y + h - 1.6), at(x + w - 1.6, y + h - 1.6)]
            into = [at(x + 16, y + 16), at(x + w - 16, y + 16), at(x + w / 2, y + h / 2)]
            check(f"{name}: a photo behind the drawing, zoomed in, stays inside the canvas's round corners",
                  all(red(c) for c in into) and not any(red(c) for c in out), f"inside {into}; past the curve {out}")
            near, far = at(x - 0.7, y + h * 0.4), at(x - 6, y + h * 0.4)     # its side: the photo's drawer may be over its foot
            check(f"{name}: ...and the canvas's one close shadow falls on the page beside it",
                  4 <= sum(far) / 3 - sum(near) / 3 <= 60, f"just beside it {near}, 6px off {far}")
            done(pg)

    def link():
        pid = got["pad"].rstrip("/").split("/")[-1]
        check("(the Pad's post gave a link to open)", bool(pid), repr(got["pad"]))
        if not pid:
            return
        pg = page("/s/" + pid)
        pg.click("#playerPlayBtn")
        pg.wait_for_timeout(1500)
        now = pg.evaluate("() => +document.getElementById('playerProgress').getAttribute('aria-valuenow')")
        ink = pg.evaluate(INK, "#canvas")
        check("the Pad's link boots and plays: its slider moves, and the drawing has ink",
              now > 0 and ink > 50, f"at {now}%, {ink} ink samples")
        done(pg)

    def pages():
        ids = [u.rstrip("/").split("/")[-1] for u in (got["pad"], got["flip"])]
        pg = page("/gallery")
        pg.wait_for_timeout(600)
        tiles = pg.evaluate("() => [...document.querySelectorAll('#galleryList .tile')].map(t => t.getAttribute('data-id'))")
        check("the Gallery boots and shows both posts", all(i and i in tiles for i in ids),
              f"{len(tiles)} tiles; looking for {ids}")
        done(pg)
        pg = page("/library")
        # Read when it holds both or after eight seconds (firefox_smoke.py says why: main after #1507, Dec 24).
        both = "(names) => { const l = document.getElementById('postedList'); return !!l && names.every(n => l.innerText.includes(n)); }"
        try:
            pg.wait_for_function(both, arg=[f"{ENGINE} smoke, Pad", f"{ENGINE} smoke, Flip"], timeout=8000)
        except Exception:  # noqa: BLE001 -- not there in time: the row below says what was
            pass
        listed = pg.inner_text("#postedList")
        check("the Library boots and lists both, in the browser that posted them",
              f"{ENGINE} smoke, Pad" in listed and f"{ENGINE} smoke, Flip" in listed, listed[:160])
        done(pg)

    # ---------------------------------------------------------------- BLOOBY'S OWN PAGES
    site = {"base": "", "post": "", "hill": "", "log": ""}
    LINE = "A hill, and the moon over it."
    OPEN_MAKE = "() => [...document.querySelectorAll('[data-make]')].find(m => m.getClientRects().length).click()"
    WORDS = "() => document.getElementById('composeWords').value"

    def member(handle, app=False):
        """A browser of `handle`'s own on the smoke's site; `app`: as the Home Screen app is told apart."""
        c = b.new_context(**device)
        c.add_cookies([{"name": site["cookie"], "value": site["people"][handle], "url": site["base"], "httpOnly": True, "sameSite": "Lax"}])
        if app:
            c.add_init_script("Object.defineProperty(navigator, 'standalone', { get: () => true });"
                              "try { sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}")
        return c

    def opened(c, path, settle=700):
        pg = c.new_page()
        watched(pg, "blooby " + path, urlparse(site["base"]).netloc)
        pg.goto(site["base"] + path, wait_until="load")
        pg.wait_for_timeout(settle)
        t = pg.evaluate(TIMING)
        if t:
            timings.append(("blooby " + path, t))
        return pg

    def make(pg):
        pg.evaluate(OPEN_MAKE)
        pg.wait_for_function("() => document.getElementById('composeSheet').classList.contains('is-open')", timeout=8000)
        pg.wait_for_timeout(500)

    def the_editor(pg, needle="skribl-pad"):
        """The editor over the page, once it can be drawn on."""
        end = time.time() + 40
        while time.time() < end:
            fr = next((f for f in pg.frames if needle in (f.url or "") and "compose=1" in (f.url or "")), None)
            if fr:
                try:
                    fr.wait_for_function("() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))", timeout=1000)
                    pg.wait_for_function("() => { const w = [...document.querySelectorAll('.facepad')].find(e => !e.hidden);"
                                         " return !!w && w.classList.contains('is-ready') && w.classList.contains('is-open'); }", timeout=15000)
                    pg.wait_for_timeout(500)
                    fr.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); if (typeof setTool === 'function') setTool('pen'); }")
                    return fr
                except Exception:  # noqa: BLE001
                    pass
            pg.wait_for_timeout(200)
        raise RuntimeError("the editor never came up over the page")

    def stroke(pg, fr, y=0.45, bump=0.1):
        """One line across the editor's canvas, a mouse as a stylus would be."""
        box = fr.locator("#canvas").bounding_box()
        x0, y0 = box["x"] + box["width"] * 0.2, box["y"] + box["height"] * y
        pg.mouse.move(x0, y0)
        pg.mouse.down()
        for i in range(50):
            pg.mouse.move(x0 + i * box["width"] * 0.012, y0 - math.sin(i / 16) * box["height"] * bump)
            pg.wait_for_timeout(14)
        pg.mouse.up()
        pg.wait_for_timeout(300)

    def add_to_post(pg, fr):
        """Done, then Add to a post; a draw-back's Done hands it straight back (the owner's "Draw back, Done, Post",
        Dec 11), with no Add and no sheet."""
        if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
            fr.click("#recordBtn")
            pg.wait_for_timeout(900)
        # WHICHEVER COMES: the drawing handed straight back (a draw-back), or the editor's own Post to press. Never
        # a guess after a pause of the walk's choosing: a hand-back that took longer than 0.9 s on a busy runner was
        # taken for "not a draw-back", and the walk then waited half a minute for a Post button a draw-back does not
        # show (main after #1514, the iPhone engine's lane: "Frame.click: Timeout 30000ms exceeded").
        end = time.time() + 20
        while time.time() < end:
            if pg.evaluate("() => !!window.SocialComposer.attached()"):
                pg.wait_for_timeout(500)
                return
            if fr.locator("#postBtn").is_visible():
                break
            pg.wait_for_timeout(200)
        fr.click("#postBtn")
        pg.wait_for_timeout(600)
        fr.evaluate("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=post]'); if (b && !b.classList.contains('on')) b.click(); }")
        pg.wait_for_timeout(150)
        sub = fr.query_selector("#postSubmitBtn")       # a draw-back's Add hands it back at once: there is no sheet to send
        if sub and sub.is_visible():
            sub.click()
        pg.wait_for_function("() => !!window.SocialComposer.attached()", timeout=25000)
        pg.wait_for_timeout(600)

    def send(pg):
        """Post, and the new post's own page: its id. WAITED FOR AS ANOTHER PAGE THAN THE ONE THE WALK IS ON (main
        after #1539, and not of it: "the pen's post O7m5r1eQoI4; theirs under 1; posted O7m5r1eQoI4"). A draw-back is
        made from the page of the post it answers, which is a post's page already: waiting for "a post's page"
        was over before it began, and 0.7 s on, with the draw-back still on its way to the server on a slow
        runner, the walk read the address it was standing on and called it the new post."""
        was = pg.url.split("?")[0].rstrip("/")
        pg.click("#composeSheet [data-compose-post]")
        pg.wait_for_url(lambda u: "/p/" in u and u.split("?")[0].rstrip("/") != was, timeout=20000)
        pg.wait_for_timeout(700)
        return pg.url.split("?")[0].rstrip("/").split("/")[-1]

    def blooby_poem():
        site["base"], site["cookie"], site["people"], site["log"] = blooby_server()
        print(f"    (the smoke's own site: {site['base']}, two members made without a passkey)")
        mira = member("mira")
        pg = opened(mira, "/")
        home = pg.evaluate("""() => ({ bar: !!document.querySelector('nav.nav'), make: [...document.querySelectorAll('[data-make]')].some(m => m.getClientRects().length),
            signed: !document.querySelector('a[href$="/signin"]') || !!document.querySelector('[data-make]'), path: location.pathname })""")
        check("Blooby's Home opens for a member: its bar, and Make", home["path"] == "/" and home["bar"] and home["make"], str(home))
        make(pg)
        pg.fill("#composeWords", LINE)
        pg.wait_for_timeout(1000)
        pg.reload(wait_until="load")
        pg.wait_for_timeout(1000)
        make(pg)
        kept = pg.evaluate(WORDS)
        check("a line of a poem typed in Make, the page lost and come back: the words are still theirs", kept == LINE, repr(kept))
        site["post"] = send(pg)
        said = pg.evaluate("() => document.querySelector('main').innerText")
        check("...and posted, the post's own page says it", bool(site["post"]) and LINE in said, f"{pg.url}; {said[:120]!r}")
        pg.go_back()
        pg.wait_for_timeout(1500)
        make(pg)
        again = pg.evaluate(WORDS)
        check("...and Back on the page it was posted from, Make is empty (a posted line is nobody's draft)", again == "", repr(again))
        done(pg)

        # THE HILL: the Pad over the page, one line, added to the post, posted; then watched.
        pg = opened(mira, "/")
        make(pg)
        pg.fill("#composeWords", "The edge of a hill.")
        pg.click("#composeSheet [data-compose-open=pad]")
        fr = the_editor(pg)
        stroke(pg, fr)
        pts = fr.evaluate("() => strokes.length")
        add_to_post(pg, fr)
        site["hill"] = send(pg)
        check("a line drawn under the words, in the Pad over the page, and posted with them",
              pts > 10 and bool(site["hill"]) and pg.evaluate("() => !!document.querySelector('.post-art .skribl-inline')"),
              f"{pts} points; {pg.url}")
        pg.wait_for_timeout(1200)
        pg.evaluate("() => { const p = document.querySelector('.post-art .skribl-inline'); if (p && !p.classList.contains('is-playing')) p.click(); }")
        pg.wait_for_timeout(2500)
        ink = pg.evaluate(INK, ".post-art .skribl-inline-canvas")
        check("...and on its page the drawing plays: there is ink on the player's own canvas", ink > 30, f"{ink} ink samples")
        done(pg)
        mira.close()

    def blooby_moon():
        juno = member("juno")
        pg = opened(juno, "/p/" + site["hill"])
        pen = pg.evaluate("() => { const b = [...document.querySelectorAll('[data-drawback]')].find(b => b.getClientRects().length); return b ? b.getAttribute('data-drawback') : null; }")
        pg.evaluate("() => [...document.querySelectorAll('[data-drawback]')].find(b => b.getClientRects().length).click()")
        fr = the_editor(pg)
        under = fr.evaluate("() => { const s = window.SkriblDrawBack && SkriblDrawBack.state ? SkriblDrawBack.state() : null; return s ? s.strokes : 0; }")
        stroke(pg, fr, y=0.25, bump=0.04)
        add_to_post(pg, fr)
        back = send(pg)
        check("a friend draws back on it: theirs under the pen, a line of the friend's own, and it is posted",
              pen == site["hill"] and under > 0 and bool(back) and back != site["hill"], f"the pen's post {pen}; theirs under {under}; posted {back}")
        done(pg)
        juno.close()
        mira = member("mira")
        pg = opened(mira, "/p/" + site["hill"])
        tiles = pg.evaluate("() => [...document.querySelectorAll('a.db-tile .db-by')].map(e => e.textContent.trim())")
        # THE LINE ON THE FOOT (Dec 24; verify_socialdrawback 27 holds it in Chromium): where the draw-backs' own
        # label is under the foot of the first screen, the answers line rests on the foot and the drawing ends over
        # it; where the label is in sight there is no line. Waited for by name: the line is put on by an observer
        # of the page's own, a frame or two after the page is laid out.
        try:
            pg.wait_for_function("() => { const p = document.querySelector('.pp-peek'), l = document.querySelector('#dbTitle'); if (!p || !l) return false;"
                                 " return p.classList.contains('is-on') || l.getBoundingClientRect().top < p.getBoundingClientRect().top; }", timeout=8000)
        except Exception:  # noqa: BLE001 -- the row below says what was there
            pass
        foot = pg.evaluate("""() => { const p = document.querySelector('.pp-peek'), b = document.querySelector('.post-page > .post-art .skribl-inline'), l = document.querySelector('#dbTitle');
            if (!p || !b || !l) return { line: !!p, drawing: !!b, label: !!l };
            const pr = p.getBoundingClientRect(), br = b.getBoundingClientRect(), at = document.elementFromPoint(pr.left + pr.width * 0.75, pr.top + pr.height / 2);
            return { on: p.classList.contains('is-on'), painted: !!at && p.contains(at), says: p.textContent.replace(/\\s+/g, ' ').trim(), top: Math.round(pr.top),
                     drawing: Math.round(br.bottom), label: Math.round(l.getBoundingClientRect().top), said: document.querySelector('.post-page').style.getPropertyValue('--page-tall'),
                     screen: [innerWidth, innerHeight] }; }""")
        under = isinstance(foot.get("label"), int) and isinstance(foot.get("top"), int) and foot["label"] >= foot["top"]
        check("...and on that post's own page, where the draw-backs are under the foot of the first screen, the answers line rests"
              " on the foot, painted, saying who, and the drawing ends over it (where they are in sight from the start, no line)",
              (foot.get("on") is True and foot.get("painted") is True and "Juno" in (foot.get("says") or "") and foot["drawing"] <= foot["top"])
              if under else foot.get("on") is False, str(foot))
        pg.goto(site["base"] + "/", wait_until="load")
        pg.wait_for_timeout(900)
        peek = pg.evaluate("() => { const a = document.querySelector('a.db-peek'); return a ? (a.getAttribute('aria-label') || a.textContent).trim() : null; }")
        check("...and the first artist, back on their own post, finds what the friend saw: the friend's draw-back under the drawing,"
              " by name; and on Home the answers line under it",
              any("Juno" in t for t in tiles) and bool(peek), f"on the post {tiles}; on Home {peek!r}")
        done(pg)
        mira.close()

    def blooby_rooms():
        mira = member("mira")
        for name, path, want in (("the Studio", "/studio", "main"), ("the full-screen feed", "/bloobtoob", "[data-watch]"),
                                 ("Settings", "/you", "main"), ("the Gallery", "/explore", "main"), ("Activity", "/activity", "main")):
            pg = opened(mira, path, settle=900)
            ok = pg.evaluate("(q) => !!document.querySelector(q) && document.body.innerText.trim().length > 0", want)
            check(f"{name} opens for a member", ok and urlparse(pg.url).path.rstrip("/") in (path, path.rstrip("/")), pg.url)
            done(pg)
        # A PROFILE AND ITS TABS: the tongue is under the chosen one, and a tab tapped is the address's.
        pg = opened(mira, "/@mira", settle=1200)
        mark = pg.evaluate("""() => { const p = document.querySelector('.prof-tabs .prof-pen svg.flourish'); if (!p) return null;
            const r = p.getBoundingClientRect(); return { w: Math.round(r.width), h: Math.round(r.height),
            cut: !!p.querySelector('clipPath path'), tab: p.closest('a').textContent.trim() }; }""")
        pg.evaluate("() => [...document.querySelectorAll('.prof-tabs a')].find(a => /gallery/.test(a.pathname)).click()")
        pg.wait_for_url(re.compile(r"/gallery"), timeout=10000)
        pg.wait_for_timeout(900)
        moved = pg.evaluate("() => { const p = document.querySelector('.prof-tabs .prof-pen'); return p ? p.closest('a').textContent.trim() : null; }")
        check("a profile's chosen tab wears the tongue, drawn in its box, and a tab tapped is the address's and wears it",
              bool(mark) and mark["w"] >= 40 and mark["h"] >= 10 and mark["cut"] and mark["tab"] == "Posts" and moved == "Gallery",
              f"{mark}; after the tap, under {moved!r} at {urlparse(pg.url).path}")
        done(pg)
        mira.close()

    def blooby_app():
        # THE PULL TO REFRESH, as the Home Screen app has it: the page told it is the app, a finger played by events of
        # a finger's shape (FINGER, above). Pulled part-way and held: the gap. Pulled far and let go: the site is asked,
        # and the page reloads.
        mira = member("mira", app=True)
        pg = opened(mira, "/", settle=600)
        pg.wait_for_function("() => { const m = document.querySelector('[data-pull]'); return !!(m && m.__skriblPull); }", timeout=20000)
        pg.wait_for_timeout(400)
        asked = []
        pg.on("request", lambda r: asked.append(r.method) if urlparse(r.url).path == "/healthz" else None)
        pg.evaluate(FINGER, [200, 300, 380, False])
        part = pg.evaluate("""() => { const m = document.querySelector('[data-pull]'); return { hidden: m.hidden,
            h: Math.round(m.getBoundingClientRect().height), cls: m.className, app: document.documentElement.classList.contains('is-app') }; }""")
        pg.evaluate(FINGER, [200, 380, 300, True])
        pg.wait_for_timeout(700)
        shut = pg.evaluate("() => document.querySelector('[data-pull]').hidden")
        check("the pull to refresh, in the app: a finger drawn down the page opens the gap under the top bar; pushed back up"
              " and let go, it shuts and nothing reloads",
              part["app"] and not part["hidden"] and 30 <= part["h"] <= 40 and "is-pulling" in part["cls"] and shut and not asked,
              f"part-way {part}; shut after {shut}; asked {asked}")
        pg.evaluate("() => { window.__here = 1; }")
        try:
            with pg.expect_navigation(wait_until="load", timeout=20000):
                pg.evaluate(FINGER, [200, 300, 520, True])
            went = True
        except Exception:  # noqa: BLE001
            went = False
        pg.wait_for_timeout(600)
        check("...and pulled far enough and let go, the site is asked whether it is there, and the page reloads",
              went and asked == ["HEAD"] and pg.evaluate("() => window.__here || null") is None, f"reloaded {went}; asked {asked}")
        done(pg)
        mira.close()

        # THE PHONE'S OWN STOPWATCH: a tap on Home's bar opens the Gallery, and the Gallery counts it. Whether this
        # engine says when it first painted is the question: where it does not, nothing is ever counted on it.
        mira = member("mira")
        pg = opened(mira, "/", settle=900)
        counts = []
        pg.on("request", lambda r: counts.append(r.post_data) if urlparse(r.url).path == "/pace" else None)
        coarse = pg.evaluate("() => matchMedia('(pointer: coarse)').matches")
        with pg.expect_navigation(wait_until="load", timeout=20000):
            pg.tap("nav.nav a.tab[href$='/explore']")
        end = time.time() + 12
        while not counts and time.time() < end:
            pg.wait_for_timeout(250)
        says = pg.evaluate("() => { const e = performance.getEntriesByName('first-contentful-paint')[0]; return e ? Math.round(e.startTime) : null; }")
        check("the phone's own stopwatch: a tap that opens the Gallery is counted by it, once (this engine says when it first painted)",
              coarse and len(counts) == 1 and '"page":"explore"' in (counts[0] or ""),
              f"a finger's screen {coarse}; painted at {says} ms by its own word; sent {counts}")
        done(pg)
        mira.close()

    def blooby_ahead():
        # THE PAD'S FILES WHILE THE SPLASH PLAYS (the owner's idea, Dec 26; social/static/compose.js bringPad; every other
        # row of it is verify_socialapp 24's). Asked of this engine: is the file a page fetched quietly the one the Pad
        # then finds? COUNTED AT THE SERVER, by its log. A BROWSER KEPT ON DISK, as a phone's is: this engine keeps no
        # files at all for a private one, and would say no to a question nobody asked.
        def asked(since, files):
            with open(site["log"], encoding="utf-8", errors="replace") as fh:
                fh.seek(since)
                got = [ln.split('"GET ', 1)[1].split(" ", 1)[0] for ln in fh if '"GET ' in ln]
            return [f for f in files if f in got]
        kept = getattr(p, ENGINE).launch_persistent_context(tempfile.mkdtemp(prefix="smoke-kept-"), **device)
        try:
            kept.add_cookies([{"name": site["cookie"], "value": site["people"]["mira"], "url": site["base"], "httpOnly": True, "sameSite": "Lax"}])
            kept.add_init_script("Object.defineProperty(navigator, 'standalone', { get: () => true });")
            since = os.path.getsize(site["log"])
            pg = opened(kept, "/", settle=0)
            splash = pg.evaluate("() => document.documentElement.classList.contains('is-splashing')")
            try:
                pg.wait_for_function("() => localStorage.getItem('blooby.pad')", timeout=30000)
            except Exception:  # noqa: BLE001 -- the row says nothing was noted
                pass
            files = (pg.evaluate("() => localStorage.getItem('blooby.pad')") or "").split("\n")
            came = asked(since, files)
            pg.wait_for_function("() => !document.documentElement.classList.contains('is-splashing')", timeout=15000)
            since = os.path.getsize(site["log"])
            make(pg)
            pg.tap("#composeSheet [data-compose-open=pad]")
            fr = the_editor(pg)
            again = asked(since, files)
            check("the app opened: the Pad's files come while its splash plays, and Draw then asks the server for none of them",
                  splash and len(files) > 40 and came == files and bool(fr) and not again,
                  f"splash {splash}; {len(came)} of {len(files)} came; Draw asked again for {len(again)}: {again[:3]}")
            done(pg)
        finally:
            kept.close()

    print("\nTHE PAD")
    section("the Pad", pad, left_open)
    print("\nFLIP")
    section("Flip", flip, left_open)
    print("\nTHE CANVAS'S CORNERS")
    section("the corners", corners, left_open)
    print("\nTHE LINK")
    section("the link", link, left_open)
    print("\nTHE GALLERY AND THE LIBRARY")
    section("the Gallery and the Library", pages, left_open)
    print("\nBLOOBY: A LINE OF A POEM, AND A HILL")
    section("Blooby, the poem and the hill", blooby_poem, left_open)
    if site["hill"]:
        print("\nBLOOBY: A FRIEND'S MOON")
        section("Blooby, the moon", blooby_moon, left_open)
    if site["base"]:
        print("\nBLOOBY: THE ROOMS")
        section("Blooby, the rooms", blooby_rooms, left_open)
        print("\nBLOOBY: THE APP'S PULL, AND THE PHONE'S STOPWATCH")
        section("Blooby, the app", blooby_app, left_open)
        print("\nBLOOBY: THE PAD'S FILES, WHILE THE SPLASH PLAYS")
        section("Blooby, the Pad's files", blooby_ahead, left_open)

    def typing():
        # A DRAWING'S WORDS, TYPED INTO A FIELD UNDER THEIR INK (lib/bloob.js; verify_bloob.py). This engine sets the field in the face made
        # on the spot, breaks its lines and says where its letters are by rules of its own: a line's first letter has two boxes here, and
        # until Dec 27 the ink broke a line inside a word for it. (Seen on Apple's own iPhone first: cal/lab-iphone-engine, harness/lab/iphone.)
        words = "Nobody asked her.\nShe came with the house, sat down where the sun was, and waited for it to come back, every single day of it.\n\nQuick jazzy wolves"
        for style in ("skribl", "blooby", "script"):
            pg = ctx.new_page()
            watched(pg, f"/a-bloob ({style})", HOST)
            bloobpage.mount(pg, BASE, boxes=True, bloob={"text": words, "look": {"style": style, "align": "center" if style == "script" else "left"}})
            pg.wait_for_timeout(300)
            worst, missing, seen, said = bloobpage.apart(pg)
            inside = [said["text"][r["a"] - 6:r["a"] + 6] for r in said["rows"] if r["a"] and said["text"][r["a"] - 1] not in " \n"]
            check(f"a Bloob in {style}: every letter its field holds stands where its ink does, and no line breaks inside a word",
                  worst <= 1.5 and not missing and not inside and seen > 90 and not said["bare"], f"{seen} letters, {worst}px at the worst; not matched {missing[:2]}; broken {inside[:3]}; inner {said['inner']}")
            done(pg)

    print("\nA BLOOB: ITS FIELD UNDER ITS INK")
    section("a Bloob's field", typing, left_open)

    def turned_over(first="Pad", path="/skribl-pad", frame=".canvas-wrap", say="toast"):
        # THE BLOOB IN THE PAD, AND IN FLIP (verify_padbloob.py and verify_flipbloob.py are Chromium's word on all of it). What this engine did of its
        # own, Dec 27, and would do again: a file that once did not come never came again while it was asked for through a `preload`, and Pad pressed
        # while somebody writes took the field's focus and not the press. A context of its own: a file is held back in it.
        c = b.new_context(**device)
        c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {}")
        pg = c.new_page()
        thrown = []
        pg.on("pageerror", lambda e: thrown.append(str(e)[:200]))
        stop = [True]
        pg.route("**/lib/bloob.js*", lambda r: r.abort() if stop[0] else r.continue_())
        browsing.goto(pg, BASE, path)
        pg.wait_for_function("() => document.querySelectorAll('#sidePill .sp-side').length === 2 && !!window.SkriblSidePill")
        up = "(s) => !!window.SkriblSides && SkriblSides.side() === s && !SkriblSides.moving()"
        bloob, pad = (pg.locator(f'#sidePill .sp-side[data-side="{s}"]') for s in ("bloob", "skribl"))
        bloob.tap()
        pg.wait_for_function("(id) => /Bloob/.test(document.getElementById(id).textContent)", arg=say, timeout=15000)
        stop[0] = False
        bloob.tap()
        try:
            pg.wait_for_function(up, arg="bloob", timeout=15000)
        except Exception:  # noqa: BLE001 -- the check says so
            pass
        check(f"{first}: Bloob pressed, one of its files lost: it is said, and the next press brings it", pg.evaluate(up, "bloob"),
              pg.evaluate("(id) => document.getElementById(id).textContent", say))
        pg.evaluate("() => SkriblSides.words.start()")
        pg.keyboard.type("Nobody asked her")
        # The keyboard up, as a phone says it (this one's page in Safari is 659 tall, and some 377 of it are left over an iPhone 15's keyboard and its bar);
        # then Pad, once, and the keyboard gone as it goes.
        pg.evaluate("""() => { const v = visualViewport, h = v.height; let k = 282; Object.defineProperty(v, 'height', { get: () => h - k }); window.keysGone = () => { k = 0; v.dispatchEvent(new Event('resize')); }; v.dispatchEvent(new Event('resize')); }""")
        pg.wait_for_timeout(700)
        writing = pg.evaluate("() => document.body.classList.contains('bl-typing')")
        pad.click()
        pg.evaluate("() => keysGone()")
        try:
            pg.wait_for_function(up, arg="skribl", timeout=8000)
        except Exception:  # noqa: BLE001 -- the check says so
            pass
        pg.wait_for_timeout(500)
        end = pg.evaluate("""(f) => [SkriblSides.side(), document.body.classList.contains('bl-typing'), bloob.kept() && bloob.kept().text, Math.round(document.querySelector(f).getBoundingClientRect().top - document.querySelector('.header').getBoundingClientRect().bottom),
          [...document.querySelectorAll('.strip-wrap')].map((e) => [e.inert, getComputedStyle(e).visibility, getComputedStyle(e).opacity])]""", frame)
        check(f"{first} pressed once while somebody writes: the drawing is up, the paper under the bar again, and the words are kept" + (", and the pages are there to press" if path == "/flip" else ""),
              writing and end[:3] == ["skribl", False, "Nobody asked her"] and end[3] >= 0 and end[4] == ([[False, "visible", "1"]] if path == "/flip" else []) and not thrown, f"{writing} {end} {thrown[:2]}")
        c.close()

    print("\nTHE BLOOB IN THE PAD, AND IN FLIP")
    section("the Bloob in the Pad", turned_over, left_open)
    section("the Bloob in Flip", lambda: turned_over("Flip", "/flip", ".flip-wrap", "flipChip"), left_open)

    def help_again():
        # HOW IT WORKS, LOST ONCE (verify_offline.py is Chromium's word on the rest of it). This engine keeps a `preload` that failed and hands it to
        # every later asking for that file, so Retry did nothing until the page was opened again (Dec 27). ONLY ONE THAT FAILED ONCE THE PAGE HAD BEEN
        # OPEN A WHILE: those of its first three seconds or so it lets go, and a row that looked for help at once was green on the old loader. So it
        # is looked for after a while, as anybody would. A context of its own: files are held back.
        c = b.new_context(**device)
        c.add_init_script("try { localStorage.setItem('skribl.hello.v1', '1'); } catch (e) {}")
        pg = c.new_page()
        stop, held = [True], []

        def gate(route):
            if stop[0]:
                held.append(route.request.url.split("?")[0].rsplit("/", 1)[-1])
                route.abort()
            else:
                route.continue_()
        pg.route(re.compile(r"/help/pages/|/lib/(helpsearch|helplearn|ask|drawalong|book)\.js"), gate)
        browsing.goto(pg, BASE, "/skribl-pad")
        pg.wait_for_function("() => window.__skriblBoot && __skriblBoot.pad")
        pg.wait_for_timeout(6000)
        pg.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
        pg.evaluate("() => document.getElementById('menuBtn').click()")      # (opened as verify_offline opens it; Retry is the press)
        pg.wait_for_timeout(250)
        pg.evaluate("() => document.getElementById('helpItem').click()")
        lost = pg.wait_for_function("""() => { const d = document.getElementById('helpDrawer'), r = document.getElementById('helpRetry');
            return !d.hidden && r && r.getClientRects().length ? document.getElementById('helpLost').innerText.replace(/\\s+/g, ' ').trim() : null; }""", timeout=20000).json_value()
        stop[0] = False
        pg.tap("#helpRetry")
        try:
            pg.wait_for_function("() => window.SkriblHelpReady === true", timeout=15000)
        except Exception:  # noqa: BLE001 -- the check says so
            pass
        got = pg.evaluate("""() => ({ ready: !!window.SkriblHelpReady, says: !!document.getElementById('helpLost'), tips: document.querySelectorAll('#helpDrawer .help-tip').length,
            examples: document.querySelectorAll('#helpWatch .learn-card').length, often: document.querySelectorAll('#askOften > *').length })""")
        check("How it works lost on the way: it says so, and Retry brings all of it where it stands",
              bool(held) and "couldn’t load" in lost and got["ready"] and not got["says"] and got["tips"] >= 60 and got["examples"] >= 20 and got["often"] >= 3,
              f"{sorted(set(held))} {lost!r} {got}")
        c.close()

    print("\nHOW IT WORKS, LOST ONCE")
    section("How it works, lost once", help_again, left_open)

    print("\nEVERY PAGE")
    for rec in pages_seen:
        for w in rec["warnings"][:4]:
            print(f"    {rec['path']} warned: {w}")
    check("no page threw", not any(r["thrown"] for r in pages_seen),
          "; ".join(f"{r['path']}: {t}" for r in pages_seen for t in r["thrown"][:2])[:600])
    check("no page logged an error", not any(r["errors"] for r in pages_seen),
          "; ".join(f"{r['path']}: {t}" for r in pages_seen for t in r["errors"][:2])[:600])
    check("no request to Skribl or to Blooby failed or answered 400 or more", not any(failed(r) for r in pages_seen),
          "; ".join(f"{r['path']}: {t}" for r in pages_seen for t in failed(r)[:2])[:600])

    print(f"\nLOAD TIMES ({ENGINE}, {PHONE}; ms from the start of each navigation, from its own timing)")
    for path, t in timings:
        print(f"    {path:<16} first byte {t['firstByte']:>5}   DOMContentLoaded {t['domContentLoaded']:>5}   "
              f"load {t['load']:>5}   ({t['bytes']:,} B over the wire)")
    ctx.close()
    b.close()

print("\n" + "=" * 62)
passed = sum(1 for r in results if r[0])
print(f"{passed}/{len(results)} passed" + ("" if passed == len(results) else
      "  FAILURES: " + ", ".join(r[1] for r in results if not r[0])))
sys.exit(0 if passed == len(results) else 1)
