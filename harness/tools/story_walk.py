#!/usr/bin/env python3
"""ONE SMALL STORY, WALKED ON A PRACTICE BLOOBY AND PHOTOGRAPHED (not a suite).

A newcomer joins on an invite, types a line of a poem, is interrupted, comes
back, draws one wavering line through the real Pad, and posts. A friend (Juno,
one of practice_site.py's people) watches it and draws back a tiny moon. The
first artist comes back: Home, Activity, their own post, and the draw-back
under it. Every step is a picture of a phone's screen (402 by 874), how long it
took, and anything the page complained of.

    python3 harness/tools/story_walk.py FOLDER [--scheme light|dark] [--out DIR]
                                               [--handle nell] [--name "Nell Frost"]

FOLDER is practice_site.py's own (its site.json and STATE.json), the site
running, and best `--dressed`. The pictures, steps.json (each step's name,
address, seconds and complaints) and ids.json (the post's id, "hill") go to
OUT, FOLDER/story-<scheme> unless told; people.json there holds the newcomer's
cookies, a key to that account on the practice site, so OUT is never inside the
repository. Run again with the same handle and it signs in from that file
instead of joining again; a new handle is a new newcomer, and one more hill.

Written for the walk of Dec 24 (the owner: "Does it work?  Is it beautiful?";
the three days' "one small story: a poem, a hill, a moon"), and kept because a
mock of a post's own page needs a post somebody drew back on: its last two
pictures are that scene, and ids.json says where it is. About a minute and a
half. It makes real posts on the practice site and none anywhere else.
"""
import json
import math
import os
import pathlib
import subprocess
import sys
import time

from playwright.sync_api import sync_playwright

ROOT = str(pathlib.Path(__file__).resolve().parents[2])
if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
    sys.exit(__doc__)
HERE = pathlib.Path(sys.argv[1]).resolve()
SITE = json.load(open(HERE / "site.json"))
STATE = json.load(open(HERE / "STATE.json"))
BASE = SITE["base"]
arg = lambda n, d=None: next((sys.argv[i + 1] for i, a in enumerate(sys.argv) if a == n), d)  # noqa: E731
SCHEME = arg("--scheme", "light")
HANDLE = arg("--handle", "nell")
NAME = arg("--name", "Nell Frost")
OUT = pathlib.Path(arg("--out", str(HERE / f"story-{SCHEME}"))).resolve()
if str(OUT).startswith(ROOT + os.sep):
    sys.exit("OUT is inside the repository: its people.json is a key to an account. Name a scratch folder.")
OUT.mkdir(parents=True, exist_ok=True)
PHONE = dict(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True, device_scale_factor=2)
LINE = "A hill, and the moon over it."
steps = []
n = [0]


def invite():
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", "invite", "--base", BASE],
                         cwd=ROOT, env=dict(os.environ, **SITE["env"]), capture_output=True, text=True, timeout=120)
    assert out.returncode == 0, out.stderr[-400:]
    return out.stdout.strip().splitlines()[-1]


def shot(pg, name, note="", errs=None, t=None):
    n[0] += 1
    f = OUT / f"{n[0]:02d}-{name}.png"
    pg.screenshot(path=str(f))
    steps.append({"n": n[0], "name": name, "note": note, "url": pg.url.replace(BASE, ""), "seconds": t, "errors": list(errs or [])})
    print(f"{n[0]:02d} {name:28s} {'' if t is None else str(t) + ' s':8s} {pg.url.replace(BASE, '')[:40]:40s} {note} {'ERR ' + str(errs[:2]) if errs else ''}", flush=True)
    if errs is not None:
        del errs[:]


OPEN_MAKE = "() => [...document.querySelectorAll('[data-make]')].find(m => m.getClientRects().length).click()"


def make(pg):
    pg.evaluate(OPEN_MAKE)
    pg.wait_for_function("() => document.getElementById('composeSheet').classList.contains('is-open')", timeout=8000)
    pg.wait_for_timeout(600)


def the_editor(pg, needle="skribl-pad"):
    end = time.time() + 40
    while time.time() < end:
        fr = next((f for f in pg.frames if needle in (f.url or "") and "compose=1" in (f.url or "")), None)
        if fr:
            try:
                fr.wait_for_function("() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))", timeout=1000)
                pg.wait_for_function("() => { const w = [...document.querySelectorAll('.facepad')].find(e => !e.hidden);"
                                     " return !!w && w.classList.contains('is-ready') && w.classList.contains('is-open'); }", timeout=15000)
                return fr
            except Exception:  # noqa: BLE001
                pass
        pg.wait_for_timeout(100)
    raise RuntimeError("the editor never came up over the page")


def line(pg, fr, y=0.55, bump=0.08, x0f=0.12, span=0.76, steps_n=60, wob=1.0):
    box = fr.locator("#canvas").bounding_box()
    x0, y0 = box["x"] + box["width"] * x0f, box["y"] + box["height"] * y
    pg.mouse.move(x0, y0)
    pg.mouse.down()
    for i in range(steps_n):
        pg.mouse.move(x0 + i * box["width"] * span / steps_n,
                      y0 - math.sin(i / 14) * box["height"] * bump - wob * math.sin(i / 3.1) * 1.6)
        pg.wait_for_timeout(16)
    pg.mouse.up()
    pg.wait_for_timeout(300)


def moon(pg, fr):
    box = fr.locator("#canvas").bounding_box()
    cx, cy, r = box["x"] + box["width"] * 0.72, box["y"] + box["height"] * 0.24, box["width"] * 0.06
    pg.mouse.move(cx + r, cy)
    pg.mouse.down()
    for i in range(1, 44):
        a = i / 40 * 2 * math.pi
        pg.mouse.move(cx + r * math.cos(a), cy + r * math.sin(a))
        pg.wait_for_timeout(16)
    pg.mouse.up()
    pg.wait_for_timeout(300)


def add_to_post(pg, fr):
    if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
        fr.click("#recordBtn")
        pg.wait_for_timeout(900)
    end = time.time() + 20
    while time.time() < end:
        if pg.evaluate("() => !!window.SocialComposer.attached()"):
            pg.wait_for_timeout(500)
            return "handed back"
        if fr.locator("#postBtn").is_visible():
            break
        pg.wait_for_timeout(200)
    fr.click("#postBtn")
    pg.wait_for_timeout(700)
    return "post sheet"


def watch(pg, errs):
    pg.on("pageerror", lambda e: errs.append("page: " + str(e)[:160]))
    pg.on("console", lambda m: errs.append("console: " + m.text[:160]) if m.type == "error" else None)
    pg.on("response", lambda r: errs.append(f"{r.status} {r.url.replace(BASE, '')[:80]}") if r.status >= 400 else None)


with sync_playwright() as pw:
    b = pw.chromium.launch()
    # ------------------------------------------------------------------ the newcomer joins
    ctx = b.new_context(color_scheme=SCHEME, **PHONE, extra_http_headers={"X-Forwarded-For": "10.77.3.9"})
    pg = ctx.new_page()
    errs = []
    watch(pg, errs)
    people = pathlib.Path(OUT / "people.json")
    had = json.load(open(people)) if people.exists() else {}
    if HANDLE in had:
        ctx.add_cookies(had[HANDLE])
    else:
        cdp = ctx.new_cdp_session(pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {"protocol": "ctap2", "transport": "internal", "hasResidentKey": True,
                 "hasUserVerification": True, "isUserVerified": True, "automaticPresenceSimulation": True}})
        link = invite()
        t0 = time.time()
        pg.goto(link)
        pg.wait_for_function("() => { const c = document.querySelector('[data-link]'); return !!c && !c.classList.contains('is-checking'); }", timeout=20000)
        pg.wait_for_timeout(500)
        shot(pg, "join-invited", "the invite link, opened", errs, round(time.time() - t0, 1))
        pg.fill("#joinName", NAME)
        pg.fill("#joinHandle", HANDLE)
        pg.check("#joinAge")
        pg.wait_for_timeout(600)
        shot(pg, "join-filled", "a name, a handle, 13 or older", errs)
        t0 = time.time()
        with pg.expect_navigation(timeout=30000):
            pg.click("form[data-passkey] button[type=submit]")
        pg.wait_for_timeout(1500)
        shot(pg, "joined", "where joining lands", errs, round(time.time() - t0, 1))
        had[HANDLE] = ctx.cookies()
        json.dump(had, open(people, "w"))
    # ------------------------------------------------------------------ Home, as somebody new
    t0 = time.time()
    pg.goto(BASE + "/", wait_until="load")
    pg.wait_for_timeout(1200)
    shot(pg, "home-new", "Home with nobody followed", errs, round(time.time() - t0, 1))
    pg.mouse.wheel(0, 700)
    pg.wait_for_timeout(900)
    shot(pg, "home-new-down", "a screen further down", errs)
    pg.evaluate("() => window.scrollTo(0, 0)")
    for tab, path in (("gallery", "/explore"), ("studio", "/studio"), ("activity", "/activity"), ("you", "/@" + HANDLE)):
        t0 = time.time()
        pg.goto(BASE + path, wait_until="load")
        pg.wait_for_timeout(1000)
        shot(pg, "new-" + tab, path + " for somebody new", errs, round(time.time() - t0, 1))
    # ------------------------------------------------------------------ the poem
    pg.goto(BASE + "/", wait_until="load")
    pg.wait_for_timeout(800)
    make(pg)
    shot(pg, "make-open", "the pencil: Make", errs)
    pg.fill("#composeWords", LINE)
    pg.wait_for_timeout(1000)
    shot(pg, "make-words", "a line of a poem, typed", errs)
    pg.reload(wait_until="load")
    pg.wait_for_timeout(1000)
    make(pg)
    kept = pg.evaluate("() => document.getElementById('composeWords').value")
    shot(pg, "make-words-back", f"interrupted (the page lost), come back: {'the words are still there' if kept == LINE else 'THE WORDS ARE GONE: ' + repr(kept)}", errs)
    # ------------------------------------------------------------------ the hill
    t0 = time.time()
    pg.click("#composeSheet [data-compose-open=pad]")
    fr = the_editor(pg)
    ready = round(time.time() - t0, 2)
    pg.wait_for_timeout(600)
    shot(pg, "pad-open", "Draw: the Pad comes up over the page", errs, ready)
    fr.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    # a blue, if the pen's colours offer one by its name
    blue = fr.evaluate("""() => { const sw = [...document.querySelectorAll('[data-color], .swatch, .color-swatch')];
        const pick = sw.find(e => /blue/i.test(e.getAttribute('aria-label') || e.title || '')) || null;
        return { n: sw.length, labels: sw.slice(0, 14).map(e => e.getAttribute('aria-label') || e.title || e.getAttribute('data-color')), has: !!pick }; }""")
    print("   colours offered:", blue, flush=True)
    line(pg, fr)
    pg.wait_for_timeout(300)
    shot(pg, "pad-line", "one wavering line", errs)
    how = add_to_post(pg, fr)
    pg.wait_for_timeout(500)
    shot(pg, "pad-done", f"Done ({how})", errs)
    if how == "post sheet":
        fr.evaluate("() => { const b = document.querySelector('#postAs:not([hidden]) button[data-as=post]'); if (b && !b.classList.contains('on')) b.click(); }")
        pg.wait_for_timeout(400)
        shot(pg, "pad-post-sheet", "the Pad's own sheet: Add to a post", errs)
        sub = fr.query_selector("#postSubmitBtn")
        if sub and sub.is_visible():
            sub.click()
        pg.wait_for_function("() => !!window.SocialComposer.attached()", timeout=25000)
        pg.wait_for_timeout(800)
    shot(pg, "make-with-drawing", "back in Make: the words and the drawing", errs)
    t0 = time.time()
    pg.click("#composeSheet [data-compose-post]")
    pg.wait_for_url(lambda u: "/p/" in u, timeout=20000)
    pg.wait_for_timeout(600)
    hill = pg.url.rstrip("/").split("/")[-1]
    shot(pg, "posted", "Post: its own page, the drawing drawing itself", errs, round(time.time() - t0, 1))
    pg.wait_for_timeout(2500)
    shot(pg, "posted-settled", "a few seconds on", errs)
    json.dump({"hill": hill}, open(OUT / "ids.json", "w"))
    # ------------------------------------------------------------------ the friend, and the moon
    fctx = b.new_context(color_scheme=SCHEME, **PHONE)
    fctx.add_cookies(STATE["people"]["juno"]["cookies"])
    fp = fctx.new_page()
    ferrs = []
    watch(fp, ferrs)
    t0 = time.time()
    fp.goto(BASE + "/p/" + hill, wait_until="load")
    fp.wait_for_timeout(1500)
    shot(fp, "friend-sees", "a friend (Juno) opens it: the words, the line drawing itself", ferrs, round(time.time() - t0, 1))
    t0 = time.time()
    fp.evaluate("() => [...document.querySelectorAll('[data-drawback]')].find(b => b.getClientRects().length).click()")
    ffr = the_editor(fp)
    fp.wait_for_timeout(600)
    shot(fp, "friend-drawback-open", "Draw back: theirs faint under the friend's pen", ferrs, round(time.time() - t0, 2))
    ffr.evaluate("() => { if (window.SkriblHints) SkriblHints.hide(); }")
    moon(fp, ffr)
    shot(fp, "friend-moon", "a tiny moon", ferrs)
    how = add_to_post(fp, ffr)
    fp.wait_for_timeout(600)
    shot(fp, "friend-done", f"Done ({how})", ferrs)
    t0 = time.time()
    fp.click("#composeSheet [data-compose-post]")
    fp.wait_for_url(lambda u: "/p/" in u and hill not in u, timeout=20000)
    fp.wait_for_timeout(2500)
    shot(fp, "friend-posted", "posted: theirs, then the friend's on top", ferrs, round(time.time() - t0, 1))
    fctx.close()
    # ------------------------------------------------------------------ the first artist comes back
    t0 = time.time()
    pg.goto(BASE + "/", wait_until="load")
    pg.wait_for_timeout(1500)
    shot(pg, "back-home", "the first artist, back on Home", errs, round(time.time() - t0, 1))
    pg.goto(BASE + "/activity", wait_until="load")
    pg.wait_for_timeout(1200)
    shot(pg, "back-activity", "Activity", errs)
    pg.goto(BASE + "/p/" + hill, wait_until="load")
    pg.wait_for_timeout(3000)
    shot(pg, "back-post", "their own post: what the friend saw", errs)
    pg.mouse.wheel(0, 500)
    pg.wait_for_timeout(1200)
    shot(pg, "back-post-down", "further down: the draw-back under it", errs)
    json.dump(steps, open(OUT / "steps.json", "w"), indent=1)
    b.close()
