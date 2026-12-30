#!/usr/bin/env python3
"""THE OWNER'S PHONE, AS THE HOME SCREEN APP FRAMES A PAGE (not a suite).

A touch phone 402 by 874 is the iPhone 17's glass. It is not the page Blooby
is given on it. Opened from its Home Screen icon (DECISIONS.md, "The moving
bottom bar", measured off the owner's own pictures of Nov 21; and their
report of Nov 22, "Screen 402x812"):

  * the page begins under the phone's status bar and is 402 by 812;
  * the phone keeps 34px at the foot for its home bar
    (env(safe-area-inset-bottom)), so the bar stands 99px tall and
    everything that stands on the foot stands that much higher;
  * the page scrolls in a frame, never the window (html.is-app, said by
    social/static/splash-boot.js from navigator.standalone), so a script
    that listens to the window hears nothing there;
  * the launch splash has played.

Dec 24: a page of pictures taken at 402 by 874 told the owner a drawing
would stand 302 by 537, "12% smaller" than today. On their phone it stands
248 by 441, 22% smaller, and they had said "All yes" to the first. So a
mock, a look or a tour of a screen WITH ANYTHING ON ITS FOOT is taken in
this frame, and says so under its pictures.

    import ownphone
    ctx = browser.new_context(color_scheme="light", **ownphone.SCREEN)
    ownphone.dress(ctx)         # the app, its splash played: before any page
    page = ctx.new_page()
    ownphone.frame(page)        # the home bar's room: before the first goto
    page.goto(url)
    ownphone.read(page)         # what the page was given, read off the page
    ownphone.home_bar(page)     # for a picture: the phone's own bar, drawn
                                # on. Say so under the picture.

As a script, one picture and what the page was given:

    python3 harness/tools/ownphone.py URL OUT.png [--dark] [--cookies FILE]
                                      [--wait SELECTOR] [--whole]

    --cookies FILE   a JSON list of cookies (practice_site.py's STATE.json
                     keeps each person's; story_walk.py's people.json too)
    --wait SELECTOR  wait for this to be on the page before the picture
    --whole          the whole page, not the first screen

WHAT IT IS NOT: an iPhone. It is Chromium told the page's size, the inset
and that it is a Home Screen app. Safari in a tab gives a page another room
again (its own bars come and go), which nothing here measures. The owner's
phone is the word on both (docs/DEVICE-CHECKLIST.md).
"""
import json
import sys

# The app's page on the owner's iPhone 17: the glass (402 by 874) less the status bar's 62px.
SCREEN = dict(viewport={"width": 402, "height": 812}, is_mobile=True, has_touch=True, device_scale_factor=2)
HOME_BAR = 34  # px the phone keeps at the foot
#: What its keyboard takes of the 812 while somebody writes on a page: the keys (336) and the bar it lays over them, an arrow up, one
#: down and a tick (67). Asked of Apple's own iPhone 17 (cal/lab-iphone-engine, Dec 30). A picture with a keyboard in it, or a check of
#: one, has all of it: drawn at 336, "Describe a drawing" promised the owner a drawing half as wide again as there is room for.
KEYS = 403

_APP = """Object.defineProperty(navigator, 'standalone', { value: true, configurable: true });
try { sessionStorage.setItem('blooby.splash.launch', '1'); localStorage.setItem('blooby.splash.v1', '1'); } catch (e) { /* a page with no storage */ }"""

_READ = """() => { const probe = document.createElement('div');
  probe.style.cssText = 'position:fixed;visibility:hidden;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)';
  document.documentElement.append(probe);
  const cs = getComputedStyle(probe), top = parseFloat(cs.paddingTop) || 0, foot = parseFloat(cs.paddingBottom) || 0; probe.remove();
  const nav = document.querySelector('nav.nav'), n = nav ? nav.getBoundingClientRect() : null, app = document.documentElement.classList.contains('is-app');
  return { app: app, page: [innerWidth, innerHeight], top: top, foot: foot,
           scrolls: app && getComputedStyle(document.body).overflowY !== 'visible' ? 'frame' : 'window',
           bar: n && getComputedStyle(nav).position === 'fixed' ? [Math.round(n.top), Math.round(n.height)] : null }; }"""

_BAR = """(dark) => { if (document.getElementById('phones-own-bar')) return; const d = document.createElement('div'); d.id = 'phones-own-bar';
  d.style.cssText = 'position:fixed;z-index:2147483647;left:50%;bottom:8px;width:134px;height:5px;margin-left:-67px;border-radius:3px;pointer-events:none;background:'
    + (dark ? 'rgba(255,255,255,.92)' : 'rgba(0,0,0,.88)');
  document.documentElement.append(d); }"""


def dress(ctx):
    """Every page of this context is the Home Screen app's, its launch splash played. Before any page is made."""
    ctx.add_init_script(_APP)
    return ctx


def frame(page):
    """The room the phone keeps for its home bar, by Chromium's own emulation of env(safe-area-inset-*).
    Before the page's first goto: a page already laid out keeps the insets it had."""
    page.context.new_cdp_session(page).send("Emulation.setSafeAreaInsetsOverride",
                                            {"insets": {"top": 0, "bottom": HOME_BAR, "left": 0, "right": 0}})
    return page


def read(page):
    """What the page was given, read off the page itself: {"app", "page", "top", "foot", "scrolls", "bar"}.
    On a page of the site in this frame: app true, page [402, 812], foot 34, scrolls "frame", bar [713, 99]."""
    return page.evaluate(_READ)


def home_bar(page, dark=None):
    """Draw the phone's own home bar on the page, for a picture (it is the phone's, not the page's: say so)."""
    if dark is None:
        dark = page.evaluate("() => matchMedia('(prefers-color-scheme: dark)').matches")
    page.evaluate(_BAR, bool(dark))


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    if len(args) < 2:
        sys.exit(__doc__)

    def opt(name):
        return argv[argv.index(name) + 1] if name in argv and argv.index(name) + 1 < len(argv) else None

    cookies, wait = opt("--cookies"), opt("--wait")
    args = [a for a in args if a not in (cookies, wait)]
    url, out = args[0], args[1]
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        ctx = b.new_context(color_scheme="dark" if "--dark" in argv else "light", **SCREEN)
        dress(ctx)
        if cookies:
            ctx.add_cookies(json.load(open(cookies)))
        page = ctx.new_page()
        frame(page)
        page.goto(url, wait_until="load", timeout=30000)
        if wait:
            page.wait_for_selector(wait, timeout=30000)
        page.wait_for_timeout(700)
        got = read(page)
        home_bar(page)
        page.screenshot(path=out, full_page="--whole" in argv)
        b.close()
    print(json.dumps(got))
    return 0 if got["app"] and got["page"] == [402, 812] and got["foot"] == HOME_BAR else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
