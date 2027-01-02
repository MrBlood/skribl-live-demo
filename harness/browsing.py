#!/usr/bin/env python3
"""Shared page-opening for the harness.

WHY. The declutter review aimed Phase 6 at the 133 browser-launch sites. The
measurement says the launches are not the cost: together they take about 78
seconds, while fixed `wait_for_timeout()` sleeps take most of the battery's
time (a census in October 2026, loops included: 65 of its 102 suite-minutes).
Many of those sleeps sat directly after a `goto()` — waiting for the app to
boot by guessing how long booting takes.

THERE IS A REAL SIGNAL, so the guess is unnecessary. app.js and flip.js each
set `window.__skriblBoot` on their last executed line:

    window.__skriblBoot = Object.assign(window.__skriblBoot || {}, { pad: true });
    window.__skriblBoot = Object.assign(window.__skriblBoot || {}, { flip: true });

Waiting for that is FASTER on a fast machine and SAFER on a slow one — a fixed
1200 ms sleep is simultaneously too long for CI and too short for a loaded
laptop, which is how a suite becomes intermittently red. Four suites already
read the marker; this makes it the default way in.

A SMALL SETTLE REMAINS ON PURPOSE. Booted is not the same as laid out: some
assertions measure geometry that a resize observer or a font swap can still
move. So `goto` and the drawer helpers end with `waits.settle`: on a page
whose browser went through `waits.instrument()` it ends as soon as the page
has nothing left due inside the old sleep, and on any other page it IS the
old sleep.
"""
import re
import time

import waits

# "/" IS THE PAD ONLY WHERE SKRIBL STANDS ALONE (SKRIBL_SOCIAL=0, or a host that
# asks for index_route); on the harness's servers it is Blooby's Home since Dec
# 21, and the Pad is asked for by its own address, /skribl-pad. The marker stays
# listed so that a suite asking "/" for the Pad stops here, by name.
BOOT_MARKER = {
    "/": "pad", "/skribl-pad": "pad", "/flip": "flip",
    "/library": "library", "/feed": "feed", "/gallery": "gallery",
}

# The PLAYER runs app.js, so it raises the same flag Pad does — verified in a
# browser rather than assumed, because "which script backs this surface" is
# exactly the kind of thing that reads obvious and is wrong. /s/<id> is a
# prefix rather than a fixed path, so it cannot live in the table above.
PLAYER_PREFIX = "/s/"

# THE LINK PAGE'S SPEED, ONCE A PERSON CAN PRESS IT. The page lays its box out
# before the drawing comes (app.js playerPre), with a stand-in line from the
# post's own numbers, unseen in the hidden transport (body.player-pending),
# and makes the line again once the drawing is in. A wait for the button only
# to exist found the stand-in on a busy box, and a script's click on it went
# with it (verify_replayspeed's 320px row, main red after #688).
SPEED_READY = ("() => { const s = document.querySelector('#playerLine .rl-speed');"
               " return !!s && s.checkVisibility({ checkVisibilityCSS: true }); }")


def boot_key(path):
    """Which __skriblBoot flag a path should wait for, or None if unknown.

    Every Skribl surface raises one as of v282; library.js and feed.js gained
    theirs here. None still happens legitimately — verify_example points BASE
    at a HOST application whose root is not a Skribl surface at all.
    """
    p = path.split("?")[0]
    if p.startswith(PLAYER_PREFIX):
        return "pad"
    return BOOT_MARKER.get(p)


def open_page(target, base, path, *, viewport=None, settle=150,
              boot_timeout=5000, require_boot=None):
    """goto `base+path` and return a page that has actually finished booting.

    `target` is anything with .new_page() — a Browser or a BrowserContext.
    """
    page = target.new_page(viewport=viewport) if viewport else target.new_page()
    goto(page, base, path, settle=settle, boot_timeout=boot_timeout,
         require_boot=require_boot)
    return page


class BootFailure(RuntimeError):
    """A surface that should have booted did not, within boot_timeout."""


def goto(page, base, path, *, settle=150, boot_timeout=5000, require_boot=None):
    """Navigate an existing page and wait for the surface to be ready.

    A known Skribl surface must raise its boot marker; a missing marker is a
    BootFailure naming the path, the marker and what `window.__skriblBoot`
    actually held. It fails closed so a dead script reports itself rather than
    surfacing three screens later as "no editor" — `verify_boot.py` asserts
    both directions, including that this helper can go red.

    `require_boot` resolves three ways:

      None (default)  require the marker when boot_key() knows one for `path`,
                      and skip the wait when it does not.
      False           never wait, never raise. Documented cases below ONLY;
                      each call site must say which, and why.
      True            require, and raise if no marker is known for the path —
                      that combination is a programming error, not a slow page.

    TWO OPT-OUT CASES EXIST AND THEY ARE NOT THE SAME:

      1. NOT A SKRIBL SURFACE. verify_example.py points BASE at the example
         HOST app, whose "/" raises no marker.
      2. A SKRIBL SURFACE DELIBERATELY PREVENTED FROM BOOTING. verify_visual.py
         aborts app.js on purpose, to assert the editor is not blank while it
         downloads. The page can never set the marker; that IS the assertion.

    Blocking ONE script is not case 2: verify_gifenc.py aborts gifenc.min.js and
    Flip still boots, which it asserts on the next line, so it requires the
    marker like everything else.

    A growing count of require_boot=False call sites is itself the warning.
    """
    page.goto(base + path, wait_until="load")
    key = boot_key(path)

    if require_boot is True and key is None:
        raise BootFailure(
            f"require_boot=True for {path!r}, but no boot marker is known for "
            f"that path. Add it to BOOT_MARKER, or the caller means "
            f"require_boot=False.")

    if key and require_boot is not False:
        try:
            page.wait_for_function(
                "k => !!(window.__skriblBoot && window.__skriblBoot[k])",
                arg=key, timeout=boot_timeout)
        except Exception:
            # Report what DID boot. An empty/absent object means the script
            # never reached its last line; a populated one missing this key
            # means the wrong surface answered.
            try:
                seen = page.evaluate("() => window.__skriblBoot || null")
            except Exception:
                seen = "<unreadable>"
            raise BootFailure(
                f"{path!r} did not raise __skriblBoot.{key} within "
                f"{boot_timeout} ms — the script backing this surface threw "
                f"before its last line, or never ran.\n"
                f"  window.__skriblBoot = {seen!r}\n"
                f"  If this page legitimately cannot boot, pass "
                f"require_boot=False AND say why at the call site.") from None

    if settle:
        waits.settle(page, settle)
    return page


def fill_caption(page, text):
    """Type a caption on the Post sheet as a person does.

    THE CAPTION FOLDS (the owner's B, Dec 5, so Post stays on the screen):
    "Add a caption" until it is tapped or has words, the field not laid out
    (verify_sheetfit). A person taps it first, so a suite does too; Playwright
    would wait out its whole timeout on a field it cannot see. A post added to
    a host's gallery (compose) has no fold. `page` is a page or a frame."""
    add = page.locator("#postCaptionAdd")
    if add.count() and add.is_visible():
        add.click()
    page.fill("#postCaptionInput", text)


def submit_post(page, *, timeout_ms=20000, step_ms=200):
    """Press the Pad's Post button and wait for the sheet to say what happened.

    Returns {"url": <the share link or None>, "status": <the POST's HTTP status
    or None>, "label": <the sheet's status text>, "console": [...warnings]}.

    THREE FIXTURES USED TO CLICK, SLEEP A FIXED SPAN AND GREP THE DOM FOR '/s/'
    (verify_player_photo, verify_sharecard, verify_visual). Every push to main
    from v304's first gallery merge failed exactly those three, in both CI
    jobs, with "no /s/ URL found" and nothing else. Instrumented, the failure
    read: POST 201, the sheet says "Posted!". The post was fine. What the
    scrape had been finding was the Your Skribls DRAWER, which the editor
    included and re-rendered after a post -- a row whose href is the share
    link -- and v304 moved that drawer to the profile page (#186), so the
    editor's DOM no longer carries the link at all. Three fixtures depended on
    a surface they never named, and the merge that moved it ran the suites it
    knew about. So: read the URL from the POST's own response, which is the
    server's answer and the thing post_one() in verify_library reads; poll
    for the result row rather than sleeping; and when neither comes, carry
    the status and the sheet's words out through the check, which is the
    channel the runner reads. A fixture that fails should say why.
    """
    seen = {"status": None, "url": None}
    console = []

    def _on_response(r):
        try:
            if r.request.method == "POST" and r.url.split("?")[0].endswith("/api/skribls"):
                seen["status"] = r.status
                if r.ok:
                    body = r.json()
                    u = body.get("url") if isinstance(body, dict) else None
                    if u:
                        seen["url"] = u if u.startswith("http") else (r.url.split("/api/")[0] + u)
        except Exception:
            pass

    def _on_console(m):
        try:
            if m.type in ("warning", "error"):
                console.append(m.text[:160])
        except Exception:
            pass

    page.on("response", _on_response)
    page.on("console", _on_console)
    page.click("#postSubmitBtn")
    url = None
    waited = 0
    while waited < timeout_ms:
        page.wait_for_timeout(step_ms)
        waited += step_ms
        state = page.evaluate("""() => {
            const row = document.getElementById('postResult');
            const shown = !!row && !row.hidden;
            const v = [...document.querySelectorAll('*')].map(e => e.value || e.href || '')
              .find(v => typeof v === 'string' && v.includes('/s/'));
            const label = (document.getElementById('postStatusLabel') || {}).textContent || '';
            const btn = document.getElementById('postSubmitBtn');
            return { shown, url: v || null, label, idle: !!btn && !btn.disabled };
        }""")
        if state["shown"] and (seen["url"] or state["url"]):
            url = seen["url"] or state["url"]
            break
        # The sheet has settled without a result: an error state re-enables
        # the button ("Try again"); do not sit out the whole timeout for it.
        if seen["status"] is not None and state["idle"] and waited >= 1500:
            break
    try:
        page.remove_listener("response", _on_response)
        page.remove_listener("console", _on_console)
    except Exception:
        pass
    return {"url": url, "status": seen["status"], "label": (state or {}).get("label", ""),
            "console": console[:3]}


# ---------------------------------------------------------------- Pad drawers
# THE PAD'S BAR HAS NO ONE-BUTTON-PER-DRAWER ANY MORE (owner's bottom-bar work).
# The colour ring and the Image and Music buttons became: the pen, tapped again,
# for the draw drawer; and one Media button with Photo | Music tabs. Every suite
# that opened a drawer by clicking its old button reaches it through here, with
# REAL clicks on the new controls, so the path a person takes is the path tested.
#
# Idempotent on purpose. The old buttons TOGGLED, and a suite that clicked one to
# "open" a drawer an earlier section had left open closed it instead -- a failure
# this repository has already paid for once (verify_parity's "element is not
# visible" on a button that plainly existed). open and close are separate calls.

# FLIP HAS THE SAME BAR NOW (the dock redesign): its colour ring and Image and
# Music buttons went the same way, with the same ids -- #penToolBtn,
# #mediaOpenBtn, #mediaTabPhoto, #mediaTabMusic -- so these two helpers drive
# either editor. Only the controller's and the tool's variable names differ.
_PAD_CUR = ("() => { const c = (typeof _padDrawerCtl !== 'undefined' && _padDrawerCtl)"
            " || (typeof _flipDrawerCtl !== 'undefined' && _flipDrawerCtl); return c ? c.current() : null; }")
_TOOL = "() => (typeof flipTool !== 'undefined') ? flipTool : tool"


# THE TABS DOWN A COMPUTER'S SIDE (lib/sidetabs.js, Dec 28). In a wide window Pen, Text, Photo and Music have a tab each at the window's right, and on the
# words' side Style, Size and Ink; the row under the drawing has none of those buttons then, nor the drawer its Photo | Music strip. On a phone, and in a
# window with no room for them, all of it is where it was. So a suite asks which way in this page has, and presses that one, as a person would.
_SIDE_TABS = "() => document.documentElement.classList.contains('side-tabs-on')"
_WAYS_IN = {"draw": "#penToolBtn", "photo": "#mediaOpenBtn", "music": "#mediaOpenBtn", "blstyle": "#blStyleBtn", "blsize": "#blSizeBtn", "blink": "#blInkBtn"}


def called(label, whose):
    """Whether a drawing's player names whose it is and what a press does, to a screen reader. What it shows comes first since Dec 30
    (skribl/telling.py; verify_told holds the words themselves): "Mira’s drawing, in black, drawn in 3 seconds. Play", where nobody has
    described it; its maker's own words, and then "Play Mira’s drawing, drawn in 3 seconds", where they have."""
    first, w = whose[:1].upper() + whose[1:], re.escape
    return bool(re.match(rf"{w(first)}, .*\. (Play|Pause)$", label or "") or re.search(rf"(^|[.!?…] )(Play|Pause) {w(whose)}($|,)", label or ""))


def press(label):
    """What a press of a drawing's player does, as its name tells a screen reader: "Play", "Pause" or "Open", which it begins with, or has after what it
    shows ("In purple. Pause Wren’s drawing, drawn in 1 second"); None for a name that says none of them."""
    got = re.search(r"(?:^|[.!?…] )(Play|Pause|Open)\b", label or "")
    return got[1] if got else None


_INKS = "(?:black|white|gray|red|pink|orange|brown|tan|yellow|green|blue|purple|other colors)"


def bare(label, time=False):
    """A tile's name, or a link's, without what it shows for somebody who can't see it, which it has after its own words since Dec 30 (skribl/telling.py heard_as):
    "Noa, 2 draw-backs on it, in black and pink, drawn in 20 seconds" is "Noa, 2 draw-backs on it" here, and with `time` "..., drawn in 20 sec", as the screen
    says it. verify_told holds what is taken away here."""
    said = re.sub(rf", in {_INKS}(?:(?:, | and ){_INKS})*(?=,|\.|$)", "", label or "")
    return re.sub(r"\b(?:(sec|min)(?:ond|ute)s?|hours?)\b", lambda m: m[1] or "hr", said) if time else re.sub(r", (?:drawn in \d+ \w+(?: \d+ \w+)?|\d+ pages)(?=,|\.|$)", "", said)


def way_in(page, name):
    """The control that opens drawer `name` in this window, and puts it away again."""
    return f'#sideTabs .sd-tab[data-drawer="{name}"]' if page.evaluate(_SIDE_TABS) else _WAYS_IN[name]



def post_row(page, key):
    """The Post sheet's row for `key` (words, comes, wrap, speed or plays) put up by its own button, as somebody does (lib/postchoices.js): the sheet has one
    row up at a time since Dec 29. Nothing to press where that row stands alone, or is up already. `page`: a page, or the frame an editor is in."""
    page.wait_for_function("(k) => { const r = document.getElementById('postRoom-' + k); return !!r && [...r.children].some((c) => !c.hidden); }", arg=key, timeout=15000)
    if page.evaluate("(k) => document.getElementById('postRoom-' + k).hidden", key):
        page.locator(f"#postChoice-{key}").click()
        page.wait_for_function("(k) => { const r = document.getElementById('postRooms'); return !document.getElementById('postRoom-' + k).hidden"
                               " && r.getAnimations({ subtree: true }).every((a) => a.playState !== 'running'); }", arg=key, timeout=5000)


def ears(page, timeout=20000):
    """Skribl's ears have come (lib/musicears.js): they are asked for once the
    page is idle, not in a first open (lib/musicdrawer.js), so whatever reads
    or wraps window.SkriblEars waits for them first."""
    page.wait_for_function("() => !!window.SkriblEars", timeout=timeout)


def pad_drawer(page, name, settle=350):
    """Open drawer `name` ('draw' | 'photo' | 'music') through the bar, on Pad or Flip."""
    cur = page.evaluate(_PAD_CUR)
    if cur == name:
        return
    if name == "draw":
        if page.evaluate(_TOOL) != "pen":
            page.click("#penToolBtn"); page.wait_for_timeout(120)
        if page.evaluate(_PAD_CUR) != "draw":
            page.click("#penToolBtn")
    elif page.evaluate(_SIDE_TABS):
        page.click(way_in(page, name))
    else:
        if page.evaluate(_PAD_CUR) not in ("photo", "music"):
            page.click("#mediaOpenBtn"); page.wait_for_timeout(120)
        if page.evaluate(_PAD_CUR) != name:
            page.click("#mediaTabPhoto" if name == "photo" else "#mediaTabMusic")
    waits.settle(page, settle)


def wait_scroll_still(page, limit_ms=2000):
    """Wait until the page has stopped scrolling (three still frames, or limit_ms).

    Closing the last drawer GLIDES the page home (lib/drawers.js holds its
    height while the smooth scroll runs), so a rect read right after is read
    mid-glide. On a loaded CI runner it was: verify_parity drew its stroke for
    "the top of the canvas" a few pixels low and the eyedropper missed it."""
    page.evaluate("""(limit) => new Promise(done => {
        let last = window.scrollY, still = 0; const t0 = performance.now();
        (function tick() {
          still = window.scrollY === last ? still + 1 : 0; last = window.scrollY;
          if (still >= 3 || performance.now() - t0 > limit) done(); else requestAnimationFrame(tick);
        })(); })""", limit_ms)


def pad_drawer_close(page, settle=300):
    """Close whichever drawer is open, through the control that opened it (Pad or Flip)."""
    cur = page.evaluate(_PAD_CUR)
    if cur == "draw":
        page.click("#penToolBtn")
    elif cur in ("photo", "music"):
        page.click(way_in(page, cur))
    else:
        return
    waits.settle(page, settle)
    wait_scroll_still(page)


# A FIRST VISIT'S FADE (after #892's full run). Chrome decides whether an
# arriving page fades between pages when its parser reaches <body>, from the
# stylesheets loaded by then (ViewTransitionSupplement::WillInsertBody), and
# drops the fade, reporting it as an error on the page, when none of them
# asks. On a first visit nothing is cached, so the sheet that asks has loaded
# at <body> only when the parser waited for it: Skribl's theme boot, an inline
# script, comes after the page's stylesheets, and a parser waits at an inline
# script for the stylesheets above it. Read at that moment, through a
# MutationObserver armed before the page parses, with every stylesheet held
# back by the browser so the answer cannot ride on how fast the server is.
_FADE_AT_BODY = """(() => {
  const asks = rules => { for (const r of rules) { if (/^@view-transition\\b/.test(r.cssText)) return true;
    if (r.cssRules && asks(r.cssRules)) return true; } return false; };
  const mo = new MutationObserver(() => { if (!document.body) return; mo.disconnect();
    let ask = false, sheets = 0;
    for (const s of document.styleSheets) { sheets++; try { if (asks(s.cssRules)) ask = true; } catch (e) {} }
    window.__fadeAtBody = { ask: ask, sheets: sheets }; });
  mo.observe(document, { childList: true, subtree: true });
})();"""


def fade_at_body(browser, base, path, hold_ms=300, **context):
    """A first visit to `path` (a fresh context, nothing cached, every
    stylesheet held back `hold_ms`): whether a stylesheet that asks for the
    cross-fade (@view-transition) had loaded when <body> started, as
    {"ask": bool, "sheets": n loaded then}; None if the page never said."""
    ctx = browser.new_context(**context)
    try:
        ctx.add_init_script(_FADE_AT_BODY)

        def _hold(route):
            time.sleep(hold_ms / 1000)
            route.continue_()
        ctx.route(re.compile(r".*\.css(\?.*)?$"), _hold)
        pg = ctx.new_page()
        pg.goto(base + path, wait_until="load")
        return pg.evaluate("() => window.__fadeAtBody || null")
    finally:
        ctx.close()


# A VIDEO IS SEEN BEFORE IT IS MADE (the owner's "all yes", Dec 22), on the Pad
# and on Flip: Video opens its page, one deeper in the Export sheet
# (lib/videopage.js), and Make the video makes it. A promise in the page: the
# sheet up if it is not, Video, its page ready, Make.
MAKE_VIDEO = """(async () => { const g = (i) => document.getElementById(i), wait = (ms) => new Promise((r) => setTimeout(r, ms));
  if (g('exportOverlay').hidden || !g('exportOverlay').classList.contains('open')) { (g('exportItem') || g('miExport')).click(); await wait(300); }
  g('exportVideo').click(); for (let i = 0; i < 600 && (g('videoPage').hidden || !g('videoFoot').textContent); i++) await wait(25);
  await wait(120); g('videoMake').click(); })()"""


#: Where a quiet line's own dot is PAINTED (lib/quietline.js, lib/ownink.js), in px from the line's start: what is in `root`, read off its canvas; None while
#: it is not there. Its columns that are more than the line is thick.
LINE_HEAD = """((root) => { const cv = root && root.querySelector('.own-line .own-hand'); if (!cv || !cv.width) return null;
  const k = cv.width / cv.getBoundingClientRect().width, d = cv.getContext('2d').getImageData(0, 0, cv.width, cv.height).data; let a = null, b = null;
  for (let x = 0; x < cv.width; x++) { let n = 0; for (let y = 0; y < cv.height; y++) if (d[(y * cv.width + x) * 4 + 3] > 100) n++; if (n > 4 * k) { if (a === null) a = x; b = x; } }
  return a === null ? null : (a + b + 1) / 2 / k - 16; })"""


def full_ready(page):
    """What a full screen wears (lib/ownink.js and its sheet) is there before one is opened, as it is a second and a half after a page is whole. It
    waits one second for them, and a busy machine can take more: then the plain band stands in, which is verify_ownink's part 6 to ask about, and a
    row that presses the quiet player's marks would press nothing."""
    page.evaluate("() => { if (window.SkriblImmersive && SkriblImmersive.warm) SkriblImmersive.warm(); }")
    page.wait_for_function("() => !!window.SkriblOwnInk && [...document.styleSheets].some((s) => /ownink[^/]*\\.css/.test(s.href || ''))", timeout=20000)
