"""A first open stays inside its speed budget (FUTURE.md 6af, the plan's step 1: the owner's "all yes", Nov 8).

Every newcomer waits through an editor's first open, and nothing held its
size: from Nov 8 to Dec 20 the Pad went from 122 files to 135 and a slow
phone's wait from about 4.5 to 5.0 seconds (harness/tools/firstopen.py, the
local server), with nobody choosing it. This suite is the budget the plan
asked for: a check that fails when a first open grows past it.

WHAT IT HOLDS, AND WHY NOT SECONDS. For the Pad, Flip and the Pad in a post
box, opened with an empty cache on a phone, it counts what the page has asked
for by the moment it can be drawn on (its __skriblBoot mark): the files, and
their bytes as they came over the wire (encodedBodySize, compressed). Both
are the same on every run of a tree (the page's tokens move its bytes by a
few, Dec 20: 494,201 to 494,206 for the Pad), where a time on CI is the
runner's mood. The seconds are harness/tools/firstopen.py's, by hand.

THE BUDGET IS A CEILING WITH ROOM, NOT A RATCHET AT TODAY'S BYTE. Every
change to an editor moves its bytes, so a budget at today's byte would be red
on nearly every editor pull request and teach everyone to raise it without
looking. So each has about 5% of room over Dec 20 (files: five), and the run
says how much is left. Past it, either the growth is chosen (raise the line
here, with a ledger line naming what it bought) or something moves out of
the first open (drawing first, FUTURE.md 6af's step 3).

WHAT MOVED OUT. Skribl's ears (lib/musicears.js, Dec 22): a whole song
brought about 3 KB with it, past the Pad's line, and nothing is there to hear
before a song is added, so they come once the page is up. Each open is held to
that: not among its files, and there by themselves after. AND HOW IT WORKS' OWN
SCRIPTS (Dec 23, FUTURE.md 18b's first piece): the search, the examples, Ask,
the little book and Draw along, five files and about 15 KB over the wire, for
a drawer nobody opens before they can draw; held the same way. AND ITS PAGES
(Dec 26, the next piece): two fifths of the page itself, 23 to 29 KB of what
each open waited for, the first and every one after.

IN BLOOBY'S OWN DRESS (Dec 23; the owner, docs/THREE-DAYS.md: "Hold the budget
in Blooby's own dress, the way blooby.app serves it ... Never raise a line or
move the ready mark to earn a pass"). The budget was held on the runner's
shared server, which wears Skribl's own dress; at blooby.app the Pad's page
says the site's words and asks for two more scripts (posttarget.js,
handoff.js), and on Dec 22 it stood 412 B over the line this suite was green
under. So the suite boots a server of its own at an address
SKRIBL_SOCIAL_HOME_HOSTS names, the lock off (the pages its owner is sent),
and counts there. No line moved.

THE INSTRUMENT IS SHOWN ABLE TO SEE. A count of nothing passes any ceiling,
so each open must have counted the editor's own big files (app.js and
styles.css on the Pad, flip.js on Flip) and at least a hundred files; and
the same count is made of the Pad given one more script at the end of its page
(40 KB of a comment that will not compress, served by the route), which must
come out one file and its bytes heavier, so a measure that missed a late
script would show it here.
"""
import atexit
import base64
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from assertions import make_check
import browsing  # noqa: F401  -- the harness's own way to a browser, as every suite's
import owndb

ROOT = Path(__file__).resolve().parents[1]


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- a server of its own, in Blooby's own dress, the lock off ------------------
TMP = tempfile.mkdtemp(prefix="firstopen-")
OWN = owndb.fresh(os.path.join(TMP, "site.db"))
PORT = free_port()
BASE = f"http://localhost:{PORT}"
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-firstopen-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_STAND_IN="0", SKRIBL_TRUSTED_PROXIES="1",
           SKRIBL_SOCIAL_HOME_HOSTS="localhost", BLOOBY_LOCK="0")
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
          "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS"):
    ENV.pop(k, None)
subprocess.run([sys.executable, "-c", "from app import app, db; app.app_context().push(); db.create_all()"],
               cwd=ROOT, env=ENV, check=True, capture_output=True, timeout=120)
_log = open(os.path.join(TMP, "server.log"), "w")
SERVER = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(PORT), "--no-reload"],
                          cwd=ROOT, env=ENV, stdout=_log, stderr=subprocess.STDOUT)


def _stop():
    SERVER.terminate()
    try:
        SERVER.wait(10)
    except subprocess.TimeoutExpired:
        SERVER.kill()


atexit.register(_stop)
for _ in range(120):
    try:
        with urllib.request.urlopen(BASE + "/healthz", timeout=2) as r:
            if r.status == 200:
                break
    except Exception:  # noqa: BLE001 -- not up yet
        time.sleep(0.25)
else:
    print(f"server on {PORT} did not answer; {open(os.path.join(TMP, 'server.log')).read()[-800:]}")
    raise SystemExit(1)

try:
    from playwright.sync_api import sync_playwright
except ImportError:
    print("SKIP: playwright is not installed")
    sys.exit(0)

results = []
check = make_check(results)

# THE BUDGETS (Dec 20, measured on the tree after #1418: Pad 133 files and
# 494,206 B, Flip 129 and 529,119 B, the post box 136 and 502,804 B; each
# about 5% over, rounded up to 10,000 B, and five files over). The ledger:
# a line raised says when and what it bought.
# Dec 25: no line moved. The post box's COUNT had been three files and 11,415 B
# low since the day it was made (COUNT, below, says how): it is 133 files and
# 520,933 B, so its room is 9,067 B, not the 20,482 the run had been saying.
BUDGET = {
    "the Pad": {"path": "/skribl-pad", "boot": "pad", "own": ("app.js", "styles.css"), "files": 138, "bytes": 520_000},
    "Flip": {"path": "/flip", "boot": "flip", "own": ("flip.js", "styles.css"), "files": 134, "bytes": 560_000},
    "the Pad in a post box": {"path": "/skribl-pad?compose=1", "boot": "pad", "own": ("app.js", "styles.css"),
                              "files": 141, "bytes": 530_000},
}

# What the page has asked for by the moment it can be drawn on: the document
# and every resource started before its boot mark was set (BOOT_AT, below).
#
# COUNTED ONCE EVERY ONE OF THEM HAS COME (Dec 25; main red after the
# morning's handoff, which is documents: "130 -> 132 files; the files after
# the page +52,633 B, the script 40,007 B"). The browser writes a file into
# this list as it FINISHES coming, not as it is asked for. The Pad's mark is
# set as app.js ends, and the scripts after app.js in its page (a line can be
# drawn while they come: verify_padopen) were asked for with all the others
# and may still be on their way then. The count was made as soon as this
# check saw the mark. On a quiet box the Pad's last script (editor_draft.js)
# has landed by then; on a slow runner it had not, so that open read 130
# files and 499,441 B where every other reads 131 and 12,626 B more, the
# script's own weight; and the instrument's row at the foot, whose own open
# had it, was red by exactly that file. AND THE POST BOX'S COUNT HAD BEEN LOW
# ALL ALONG: its last three (drawback.js, editor_compose.js, handover.js) had
# never landed by the count, on this box or CI's, so it read 130 files and
# 509,517 B where its first open is 133 and 520,932 B. So the count waits for
# the page to have been read to its end and every script of its own run
# (DOMContentLoaded, first_open below): each file asked for before the mark is
# in the list by then. What the page asks for by itself afterwards (the ears,
# How it works) is asked after the mark, and stays out as it did.
COUNT = """(boot) => { const n = performance.getEntriesByType('navigation')[0];
  const rs = performance.getEntriesByType('resource').filter(e => e.startTime <= boot);
  const after = rs.reduce((a, e) => a + (e.encodedBodySize || 0), 0);
  return { files: rs.length + 1, bytes: after + (n.encodedBodySize || 0), after: after,
           names: rs.map(e => e.name.split('/').pop().split('?')[0]) }; }"""


# THE MARK IS TIMED BY THE PAGE'S OWN CLOCK, AS IT IS SET (Dec 23). The count was
# made of everything started "before the boot mark was read", and it was read
# by asking the page the time once this check had seen the mark: its own turn,
# which on a busy runner came after the page had loaded, gone idle and begun to
# ask for How it works' scripts by itself. So beside two other suites Flip's
# open counted helpsearch.js among its first files (128 files, 559,948 B, 52 B
# of room) and the row for the later files went red, with nothing wrong in the
# page: the editor's own scripts set the mark before the page's load, and the
# later files are asked for after it. The page now writes down the time as the
# mark is set, each key once, and the count is made to that moment.
BOOT_AT = """(() => { let v; const at = window.__bootAt = {};
  Object.defineProperty(window, '__skriblBoot', { configurable: true, get: () => v,
    set: (x) => { v = x; if (x) for (const k of Object.keys(x)) if (x[k] && !(k in at)) at[k] = performance.now(); } }); })()"""


# What a first open no longer waits for, and asks for by itself once the page is up.
EARS = ("musicears.js",)
HELP = ("helpsearch.js", "helplearn.js", "ask.js", "drawalong.js", "book.js")
# ...and its pages, each editor's own file (Dec 26, skribl/helppages.py): two fifths of the page itself until then.
PAGES = {"the Pad": "how-pad-bloob.js", "Flip": "how-flip-bloob.js", "the Pad in a post box": "how-pad-post.js"}      # (-bloob: a post made there takes the words on its paper's back)


def first_open(b, path, boot, extra=None, later=()):
    """One open with an empty cache, on a phone; `extra` adds one script to the page, and `later` are
    the files it must ask for afterwards, by itself."""
    ctx = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True,
                        service_workers="block")
    ctx.add_init_script(BOOT_AT)
    pg = ctx.new_page()
    if extra:
        def page_with_one_more(route):
            resp = route.fetch()
            html = resp.text().replace("</body>", f'<script src="{extra}" defer></script></body>', 1)
            keep = {k: v for k, v in resp.headers.items() if k.lower() not in ("content-encoding", "content-length")}
            route.fulfill(status=resp.status, headers=keep, body=html)

        def the_script(route):
            route.fulfill(status=200, body=EXTRA_BODY, headers={"Content-Type": "text/javascript"})

        pg.route(lambda u: u.split("?")[0].endswith(path.split("?")[0]) and "/static/" not in u, page_with_one_more)
        pg.route("**" + extra, the_script)
    pg.goto(BASE + path, wait_until="commit")
    pg.wait_for_function(f"() => !!(window.__skriblBoot && window.__skriblBoot.{boot})", timeout=60000, polling=50)
    at = pg.evaluate("(b) => (window.__bootAt || {})[b]", boot)
    if not at:
        raise SystemExit(f"verify_firstopen: the moment {path}'s boot mark was set was not written down; the count cannot be made")
    # Every file asked for before the mark has come (COUNT says why): waited for by name, never by a pause.
    pg.wait_for_function("() => performance.getEntriesByType('navigation')[0].domContentLoadedEventStart > 0", timeout=60000, polling=50)
    got = pg.evaluate(COUNT, at)
    got["came"] = {}
    for name in later:   # what the page asks for by itself once it is idle
        try:
            pg.wait_for_function("(n) => performance.getEntriesByType('resource').some(e => e.name.split('/').pop().split('?')[0] === n)",
                                 arg=name, timeout=15000)
            got["came"][name] = True
        except Exception:  # noqa: BLE001 -- it never came: the row says which
            got["came"][name] = False
    ctx.close()
    return got


# 40 KB that will not compress, in a comment: a script that weighs and does nothing.
EXTRA_BODY = "/* " + base64.b64encode(os.urandom(30_000)).decode() + " */\n"


with sync_playwright() as p:
    b = p.chromium.launch()
    seen = {}
    # The dress the count is made in: the site's own wordmark on the Pad's page, not Skribl's.
    _ctx = b.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True, service_workers="block")
    _pg = _ctx.new_page()
    _pg.goto(BASE + "/skribl-pad", wait_until="commit")
    _pg.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad)", timeout=60000, polling=50)
    worn = _pg.evaluate("() => ({ target: !!document.querySelector('script[src*=\"posttarget.js\"]'), handoff: !!document.querySelector('script[src*=\"handoff.js\"]') })")
    _ctx.close()
    check("the count is made in Blooby's own dress, as blooby.app serves the Pad: its page asks for the two scripts only"
          " that dress has (posttarget.js, handoff.js)", worn["target"] and worn["handoff"], str(worn))
    for name, bud in BUDGET.items():
        got = first_open(b, bud["path"], bud["boot"], later=EARS + (PAGES[name],) + HELP)
        seen[name] = got
        own = all(f in got["names"] for f in bud["own"])
        check(f"{name}: the measure counted the editor's own files ({', '.join(bud['own'])}) and at least a hundred",
              own and got["files"] >= 100, f"{got['files']} files; own files counted: {own}")
        check(f"{name}: a first open asks for no more than {bud['files']} files before it can be drawn on",
              got["files"] <= bud["files"], f"{got['files']} files, {bud['files'] - got['files']} of room left")
        check(f"{name}: and downloads no more than {bud['bytes']:,} B (compressed) before it can be drawn on",
              got["bytes"] <= bud["bytes"], f"{got['bytes']:,} B, {bud['bytes'] - got['bytes']:,} B of room left")
        check(f"{name}: Skribl's ears (lib/musicears.js), which only a song needs, are not among them, and come by themselves after",
              "musicears.js" not in got["names"] and got["came"]["musicears.js"],
              f"among them: {'musicears.js' in got['names']}; came after: {got['came']['musicears.js']}")
        early = [n for n in (PAGES[name],) + HELP if n in got["names"]]
        never = [n for n in (PAGES[name],) + HELP if not got["came"][n]]
        check(f"{name}: How it works, its pages and its own scripts (its search, its examples, Ask, the little book, Draw along), is not"
              " among them, and comes by itself after, every file",
              not early and not never, f"among them: {early}; never came: {never}")
        print(f"  {name}: {got['files']} files, {got['bytes']:,} B")

    # The instrument, shown able to see a heavier first open: the same Pad with
    # one more script at the end of its page counts one file and its bytes more.
    # Read on what came after the page itself: the route serves the page
    # uncompressed, so its own bytes are not comparable.
    pad = seen["the Pad"]
    heavier = first_open(b, "/skribl-pad", "pad", extra="/static/skribl/one-more-for-verify-firstopen.js")
    grew = heavier["after"] - pad["after"]
    check("the measure sees a heavier first open: one more script is one more file and its bytes",
          heavier["files"] == pad["files"] + 1 and abs(grew - len(EXTRA_BODY)) <= 64,
          f"{pad['files']} -> {heavier['files']} files; the files after the page {grew:+,} B, the script {len(EXTRA_BODY):,} B")
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(n for _, n in bad)))
sys.exit(1 if bad else 0)
