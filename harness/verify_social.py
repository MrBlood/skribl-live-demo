#!/usr/bin/env python3
"""The site's frame (docs/SOCIAL-SITE.md, phase 1, piece 1), at the top of
its address since Dec 21 (at /social until then).

The owner's "all yes" on phase 1's mocks (Nov 10): A, Sketchbook; a bar
along the bottom of a phone and a rail down the left of a desk; Make as a
small sheet with two doors, Draw and Flip; and a first visit where Blooby
draws his card above the newest skribls. social/ is that frame, plugged into
the demo's own app beside Skribl (one Skribl, shared), and this suite asks
what it promises, through the demo's own server:

  1. IT IS THERE, AT THE TOP, AND ONLY WHEN WANTED: "/" is the site's Home,
     at every address the app answers at; SKRIBL_SOCIAL=0 leaves it out, the
     Pad at the top as when Skribl stood alone, and a site that cannot start
     is logged and left out, the top going on to the Pad. No address is
     claimed twice: each one, the site's, Skribl's and the app's, answers for
     whoever made it. And every address the site's pages had at /social goes
     on to where that page is now, never anywhere else, whatever it is asked
     with; the site's own files, its worker and its manifest stay there.
  2. THE BAR AND THE RAIL: on a touch phone the bar holds Home, Gallery
     (Explore's place, its name since the map's step 3), Make, Search (since
     Nov 22, the owner's "Yes to all" to round two of "Blooby and Search")
     and Sign in (You once signed in, piece 2: verify_socialauth), and on a
     desk the rail holds the wordmark and the same five, Search under the
     Gallery, How it works above Sign in; the
     page you are on carries the pen's line (painted, not merely there),
     which draws itself as the page comes in (read on every frame: it waits
     while the page fades in, then draws on several frames, never faster than
     its curve; under Reduce Motion it is there whole); every target is 44px
     or more; nothing of the frame covers the page; and no id is on a page
     twice.
  3. MAKE WITH TWO DOORS, ON A SITE WITHOUT ACCOUNTS: signed out on a site
     with accounts, Make is the member's since Dec 9 (the cohesion review's
     third decision: verify_composer 1 and 13), so the sheet with two doors
     is asked where it still is, a site with no session handed to
     init_social, on a server of this part's own: its pages answer (from
     #1260 to Dec 9 every one was a 500, and nothing asked), Make the two
     doors and no composer; the sheet opens from the bar on a phone, the
     rail on a desk and Home's button; its doors are Skribl's own Pad and
     Flip (url_for's own addresses, and they open); a door picked, Esc, a
     tap outside, a tap on its grip and a swipe down close it, giving focus
     back, and Tab stays inside it meanwhile; the page the back button keeps
     comes back with it closed; it glides, read on every frame, never a
     jump, up and down; under Reduce Motion it does not move, opening or
     closing.
  4. THE FIRST VISIT: Blooby's card plays in Skribl's real player, ink
     appearing over time; under Reduce Motion it rests, finished; and under
     it "Fresh from everyone", the Gallery of everyone's newest (the owner's
     B, Nov 14: every skribl the site's people shared, so a drawing posted
     signed out through Skribl's API, by nobody on the site, is not there;
     none of Skribl's own Gallery section; with nothing shared, the
     Gallery's own words). Its tiles are verify_socialposts' 14.
  5. EXPLORE IS THE GALLERY OF EVERYONE (the map's step 3): the site's own
     page, its head saying Gallery, New | Hot and the search box (16px),
     signed out no Following | Everyone (Home has none), and none of
     Skribl's Gallery section (its tiles are verify_socialposts' 13).
  6. EVERY WORD OF THE SITE'S OWN reads at 4.5:1 or more on what is painted
     behind it: phone and desk, light and dark, Make included (the
     member's, signed out, since Dec 9).
  7. NO PAGE ERRORS AND NO CSP ERRORS on the site's pages, Make and the
     first visit's player running, and Make's Draw opening Skribl's Pad over
     the page and closing it (through a door into the Pad's own page and
     back until Dec 9).
  8. THE LAYERS: no module under skribl/ imports social; social/ imports
     from skribl only documented public names (create_post and delete_post
     with their exceptions, since piece 3's faces); its templates reach only
     the Skribl partials docs/INTEGRATION.md documents (the face player's
     among them since piece 3); and every Skribl file it names is there.
  9. THE EMPTY GALLERY'S WORDS: Explore, the site's own Gallery of posts,
     and the first visit under it (since Nov 14 its six newest, where
     Skribl's own section was, whose empty words named the Pad's tick) say
     that a post puts a drawing there, and name no tick.

SOCIAL_PART=<n> runs one section (calibration). Every row was shown red by
breaking one part of the site and green as built: DECISIONS.md, "The site's
frame at /social".
"""
import ast
import io
import json
import math
import os
import re
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

from assertions import make_check

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001").rstrip("/")
SITE = BASE
ROOT = Path(__file__).resolve().parents[1]
PART = os.environ.get("SOCIAL_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIAL {n} — {label}")
    return True


def summarise_and_exit():
    bad = [r for r in results if not r[0]]
    print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
          + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
    sys.exit(1 if bad else 0)


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence the site is mounted.")
    raise SystemExit(77)
try:
    from PIL import Image
except ImportError:      # declared in harness/requirements.txt; the row that needs it fails, saying so
    Image = None

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
TAG = "social %d" % int(time.time() * 1000)


# ---- the demo's own app, asked in a process of its own ----------------------
# The site as the demo mounts it, and Skribl's own addresses for the Pad and
# Flip, from url_for: what the doors must open. A temporary database and no
# stand-in, so nothing here touches a file the server under test uses.
APP = r"""
import json, re, sys
{prelude}
from flask import url_for
from app import app, db
# The tables every server of the demo has (bootstrap.sh and run_harness.sh
# make them; a deploy runs the site's chain): the Gallery of everyone (the
# map's step 3) reads the site's own posts, and without its tables the site
# rests (503), kindly, as each of its pages that reads them does.
with app.app_context():
    db.create_all()
c = app.test_client()
with app.test_request_context():
    pad, flip = url_for("skribl.skribl_editor"), url_for("skribl.skribl_flip")
# The top of each address, and the site there: the site's own domain
# (SKRIBL_SOCIAL_HOME_HOSTS) and the demo's name, as Render serves both.
def whose(r):
    t = r.get_data(as_text=True)
    return "Home" if "/social/static/social.css" in t and "data-hello-label" in t else \
        "the Pad" if "/static/skribl/app.js" in t and "/social/static/" not in t else None
tops = {{}}
for h in ("blooby.example", "blooby.example:8443", "skribl-live-demo.onrender.com"):
    r = c.get("/", base_url="https://" + h)
    tops[h] = [r.status_code, r.headers.get("Location"), whose(r)]
# Whoever made an address answers at it: every rule asked for by an address of
# its own, with every verb it takes, and whose page came back.
from werkzeug.routing import AnyConverter, IntegerConverter, PathConverter
stolen, asked = [], 0
at = app.url_map.bind("blooby.example")
for r in app.url_map.iter_rules():
    vals = {{}}
    for name, conv in r._converters.items():
        vals[name] = (sorted(conv.items)[0] if isinstance(conv, AnyConverter) else "zz/yy" if isinstance(conv, PathConverter)
                      else 7 if isinstance(conv, IntegerConverter) else "zz9")
    path = r.build(vals, append_unknown=False)[1]
    for m in sorted(r.methods - {{"OPTIONS"}}):
        asked += 1
        got = at.match(path, method=m)[0]
        if got != r.endpoint:
            stolen.append(f"{{m}} {{path}}: {{r.endpoint}}'s, answered by {{got}}")
# Where Skribl moved (SKRIBL_SOCIAL_MOVED_HOSTS): each page asked of a fresh
# browser at the demo's name, so Skribl's own app's cookie is never carried
# from one ask to the next; and at the site's own address.
moved = {{}}
for p_ in ("/", "/?tab=x", pad + "?draft=x", flip, "/library", "/gallery", "/s/AAAAAAAAAAA", pad + "?app=1",
           "/?app=1", pad + "?compose=1", "/api/skribls?limit=1", "/explore"):
    r = app.test_client().get(p_, base_url="https://skribl-live-demo.onrender.com")
    moved[p_] = [r.status_code, r.headers.get("Location")]
for name, p_ in (("at home", pad), ("at home, the top", "/")):
    r = app.test_client().get(p_, base_url="https://blooby.example")
    moved[name] = [r.status_code, r.headers.get("Location")]
# ...and somebody signed in to the site at the demo's name (their passkey is
# that address's): their cookie as a sign-in sets it, for a person made here.
if "social" in app.extensions:
    import base64, os
    from datetime import datetime, timezone
    from social.models import Person, new_person_id
    from social.security import COOKIE
    with app.app_context():
        s_, now_ = app.extensions["social"].session(), datetime.now(timezone.utc)
        who_ = Person(public_id=new_person_id(), handle="movedsuite", handle_key="movedsuite", display_name="Moved",
                      user_handle=os.urandom(32), is_admin=False, session_gen=1, age_confirmed_at=now_, created_at=now_)
        s_.add(who_)
        s_.commit()
        ck_ = app.extensions["social"].serializer.dumps({{"s": base64.urlsafe_b64encode(os.urandom(16)).rstrip(b"=").decode(),
                                                          "p": who_.public_id, "g": 1}})
    cm = app.test_client()
    cm.set_cookie(COOKIE, ck_, domain="skribl-live-demo.onrender.com")
    r = cm.get("/", base_url="https://skribl-live-demo.onrender.com")
    moved["signed in there"] = [r.status_code, r.headers.get("Location"), "data-make" in r.get_data(as_text=True)]
# The addresses the site's pages had at /social: (status, where it goes on to,
# what a browser may keep of it).
def goes(path, method="GET", **kw):
    r = c.open(path, method=method, **kw)
    return [r.status_code, r.headers.get("Location"), r.headers.get("Cache-Control")]
olds = {{f"{{m}} {{p_}}": goes(p_, m, **kw) for m, p_, kw in (
    ("GET", "/social", {{}}), ("GET", "/social/", {{}}), ("GET", "/social/explore?sort=hot&q=a%20b%26c", {{}}),
    ("GET", "/social/@Mira", {{}}), ("GET", "/social/p/abc_-9?x=%2Fy", {{}}), ("GET", "/social/letters/@mira", {{}}),
    ("GET", "/social/feed?before=t1&show=everyone", {{}}), ("HEAD", "/social/studio", {{}}),
    ("GET", "/social/no-such-page", {{}}), ("GET", "/social/caf%C3%A9", {{}}),
    ("POST", "/social/posts", {{"data": b"x" * 300000}}), ("POST", "/social/@mira/follow", {{}}),
    ("DELETE", "/social/anything", {{}}),
    # never another site's address: two slashes, or a slash and a backslash, open one to a browser
    ("GET", "/social//evil.example/x", {{}}), ("GET", "/social/%2F%2Fevil.example", {{}}),
    ("GET", "/social/%5Cevil.example", {{}}), ("GET", "/social/%5C%2F%5Cevil.example", {{}}),
    ("GET", "/social/x%0d%0aSet-Cookie:a=b", {{}}))}}
stays = {{p_: goes(p_)[:2] for p_ in ("/social/static/social.css", "/social/sw.js", "/social/manifest.webmanifest")}}
# The whole app under a folder of a server's own (SCRIPT_NAME); a slash too
# many; and which verbs an address says it takes.
under = goes("/social/studio?a=1", base_url="https://blooby.example/x")[:2]
# (a test client reads "//name" at the front as another host, so the path is
# handed over as a server hands it)
slashes = {{p_: goes("/", base_url="https://blooby.example", environ_overrides={{"PATH_INFO": p_.split("?")[0],
                                                                               "QUERY_STRING": p_.partition("?")[2]}})[:2]
           for p_ in ("/s//AAAAAAAAAAA?x=1", "//explore", "/@mira//gallery", "/social//studio", "//evil.example/", "///evil.example",
                      "/no//such", "/\\\\evil.example//x", "//social//evil.example")}}
verbs = {{p_: sorted(x.strip() for x in (c.open(p_, method="OPTIONS").headers.get("Allow") or "").split(",") if x.strip())
         for p_ in ("/skribl-pad", "/api/skribls/AAAAAAAAAAA/report", "/healthz")}}
print("RESULT " + json.dumps({{"social": c.get("/").status_code, "stolen": stolen, "asked": asked,
    "olds": olds, "stays": stays, "under": under, "slashes": slashes, "verbs": verbs,
    "worker": (re.search(r'data-scope="([^"]*)"', c.get(pad).get_data(as_text=True)) or [None, None])[1],
    "explore": c.get("/explore").status_code, "pad": c.get(pad).status_code,
    "flip": c.get(flip).status_code, "mounted": "social" in app.blueprints,
    "pad_url": pad, "flip_url": flip, "tops": tops, "moved": moved}}))
"""


#: How it works made to break, for part 10: once plainly, once after a write
#: the database refused. Prints its own RESULT line before the app's.
# THE KIND CARDS' BLOOBY (part 11): every small kind page drawn by the site's
# own _page in a process of its own, under an extra address on the site's
# blueprint (so its hooks and context run as for any page of its own), each
# card's picture read, and each picture fetched and looked at: its size, the
# lilac at its corners and its top middle (where a star would show), and where
# his ink is.
KIND_PRELUDE = r"""
import io as _io, json as _j, re as _re
from PIL import Image as _I
from app import app as _a, db as _db
from social.accounts import _page as _pg
_K = {"broke": ("broke.html", 500, {}), "stale": ("stale.html", 403, {"hide_nav": True}),
      "limited": ("limited.html", 429, {"hide_nav": True}), "resting": ("resting.html", 503, {"hide_nav": True}),
      "lost": ("lost.html", 404, {}), "post_gone": ("post_gone.html", 404, {}),
      "nobody": ("nobody.html", 404, {"handle": "ana"}), "deleted": ("deleted.html", 200, {})}
def _kind(name):
    f, st, kw = _K[name]
    return _pg(f, st, here=name, **kw)
_a.add_url_rule("/__kind/<name>", endpoint="social.__kind", view_func=_kind)
with _a.app_context():
    _db.create_all()
_t = _a.test_client()
def _look(src):
    r = _t.get(src)
    try:
        im = _I.open(_io.BytesIO(r.get_data())).convert("RGB")
    except Exception as e:
        return {"status": r.status_code, "error": str(e)}
    w, h = im.size
    g = im.convert("L")
    ink = g.point(lambda v: 255 if v < 70 else 0).getbbox()
    return {"status": r.status_code, "type": r.headers.get("Content-Type"), "size": [w, h],
            "corners": [im.getpixel(q) for q in ((3, 3), (w - 4, 3), (3, h - 4), (w - 4, h - 4))],
            "top": im.getpixel((w // 2, round(h * 0.035))), "ink": ink}
_out = {}
for _n in _K:
    _r = _t.get("/__kind/" + _n, headers={"Accept": "text/html"})
    _h = _r.get_data(as_text=True)
    _m = _re.findall(r'<img class="si-icon" src="([^"]+)"([^>]*)>', _h)
    _out[_n] = {"status": _r.status_code, "imgs": [[s, a] for s, a in _m],
                "look": _look(_m[0][0]) if _m else None}
_out["icon"] = _look("/social/static/blooby-icon-180.png")
print("RESULT " + _j.dumps(_out))
raise SystemExit(0)
"""


BROKE_PRELUDE = r"""
import json as _j
from app import app as _a, db as _db
import sqlalchemy as _sa
_a.testing = False
_a.config["PROPAGATE_EXCEPTIONS"] = False
def _plain():
    raise RuntimeError("made to break")
def _refused():
    try:
        _db.session.execute(_sa.text("insert into social_people (id) values (null)"))
    except Exception:
        pass
    raise RuntimeError("made to break after a refused write")
_out = {}
with _a.app_context():
    _db.create_all()
_t = _a.test_client()
for _how, _fn in (("plain", _plain), ("after a refused write", _refused)):
    _a.view_functions["social.how"] = _fn
    _r = _t.get("/how", headers={"Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
    _s = _t.get("/how", headers={"Accept": "*/*"})
    _out[_how] = {"status": _r.status_code, "page": _r.get_data(as_text=True),
                  "script": _s.status_code, "script_body": _s.get_data(as_text=True)}
print("RESULT " + _j.dumps(_out))
raise SystemExit(0)
"""


def ask_app(env=None, prelude=""):
    with tempfile.TemporaryDirectory() as tmp:
        e = dict(os.environ)
        # Unlocked (BLOOBY_LOCK=0): the site's own address as it is; the lock is verify_lock's.
        e.update({"DATABASE_URL": "sqlite:///" + os.path.join(tmp, "social.db"),
                  "SKRIBL_STAND_IN": "0", "SECRET_KEY": "verify-social-only", "SKRIBL_ALLOW_SQLITE": "1",
                  "BLOOBY_LOCK": "0"})
        e.update(env or {})
        out = subprocess.run([sys.executable, "-c", APP.format(prelude=prelude)], cwd=ROOT, env=e,
                             capture_output=True, text=True, timeout=120)
    got = next((json.loads(ln[7:]) for ln in out.stdout.splitlines() if ln.startswith("RESULT ")), None)
    return got, out.stderr


# A SITE WITHOUT ACCOUNTS (part 3): the demo's own app with no session handed
# to init_social, served by a process of this suite's own, on a port and a
# database of its own. Make there is still the sheet with two doors.
NO_ACCOUNTS = r"""
import sys
import social
_mount = social.init_social
def _without_accounts(app, **kw):
    kw["session"] = None
    return _mount(app, **kw)
social.init_social = _without_accounts
from app import app, db
with app.app_context():
    db.create_all()
app.run(host="127.0.0.1", port=int(sys.argv[1]), use_reloader=False, threaded=True)
"""
_alone = []

# THE SITE MOUNTED BY ANOTHER HOST (part 1): init_social on an app of this
# suite's own, in a folder the host gives it, and at a top the host has given
# away already. Prints its own RESULT line.
MOUNTED = r"""
import json, os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import skribl, social
def host(index, **kw):
    app = Flask("host"); app.config.update(SECRET_KEY="k" * 40, SQLALCHEMY_DATABASE_URI=os.environ["DATABASE_URL"])
    db = SQLAlchemy(); db.init_app(app)
    skribl.init_skribl(app, session=lambda: db.session, index_route=index)
    social.init_social(app, session=lambda: db.session, **kw)
    social.attach_to_metadata(db.metadata); skribl.models.attach_to_metadata(db.metadata)
    with app.app_context():
        db.create_all()
    return app
app = host(False, url_prefix="/community")
c = app.test_client()
got = {p: c.get(p).status_code for p in ("/community/", "/community/explore", "/community/static/social.css",
                                         "/community/sw.js", "/community/no-such-page", "/", "/explore", "/social/explore")}
man = c.get("/community/manifest.webmanifest").get_json() or {}
try:
    host(True)
    said = "started"
except RuntimeError as e:
    said = str(e)
print("RESULT " + json.dumps({"got": got, "id": man.get("id"), "start": man.get("start_url"), "scope": man.get("scope"), "said": said}))
"""


def mounted_elsewhere():
    with tempfile.TemporaryDirectory() as tmp:
        out = subprocess.run([sys.executable, "-c", MOUNTED], cwd=ROOT, capture_output=True, text=True, timeout=120,
                             env=dict(os.environ, DATABASE_URL="sqlite:///" + os.path.join(tmp, "h.db"), SKRIBL_ALLOW_SQLITE="1"))
    return next((json.loads(ln[7:]) for ln in out.stdout.splitlines() if ln.startswith("RESULT ")), {"error": out.stderr[-400:]})


def without_accounts():
    """The address of a site without accounts, once its server answers
    (Skribl's API, which answers whatever the site's pages do), or None."""
    if _alone:
        return _alone[0]
    with socket.socket() as s_:
        s_.bind(("127.0.0.1", 0))
        port = s_.getsockname()[1]
    tmp = tempfile.mkdtemp(prefix="social-without-accounts-")
    env = dict(os.environ, DATABASE_URL="sqlite:///" + os.path.join(tmp, "site.db"), SKRIBL_STAND_IN="0",
               SECRET_KEY="verify-social-only", SKRIBL_ALLOW_SQLITE="1")
    for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_SOCIAL_HOME_HOSTS"):
        env.pop(k, None)
    log = open(os.path.join(tmp, "server.log"), "w")
    proc = subprocess.Popen([sys.executable, "-c", NO_ACCOUNTS, str(port)], cwd=ROOT, env=env,
                            stdout=log, stderr=subprocess.STDOUT)
    import atexit
    atexit.register(lambda: (proc.terminate(), proc.wait(10)))
    base = f"http://127.0.0.1:{port}"
    for _ in range(240):
        try:
            with urllib.request.urlopen(base + "/api/skribls?limit=1", timeout=2) as r:
                if r.status == 200:
                    _alone.append(base)
                    return base
        except Exception:
            if proc.poll() is not None:
                break
            time.sleep(0.25)
    print(f"  the site without accounts did not start: {open(log.name).read()[-600:]}")
    _alone.append(None)
    return None


def post_public(title, caption):
    """One public drawing through the demo's own API, signed out; a demo with
    CSRF on gets its own pair back first."""
    jar = CookieJar()
    op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))
    op.open(BASE + "/api/skribls?limit=1", timeout=20).read()
    tok = next((k.value for k in jar if k.name == "skribl_csrf"), "")
    pts = [{"x": round(408 + math.cos(i / 59 * 4 * math.pi) * (20 + i * 2.3), 1),
            "y": round(306 + math.sin(i / 59 * 4 * math.pi) * (20 + i * 2.3), 1),
            "color": "#7c5cff", "size": 6 + (i % 5), "t": i * 40, "start": i == 0} for i in range(60)]
    body = {"title": title, "caption": caption, "version": 2, "schemaVersion": 2, "visibility": "public",
            "playbackMode": "replay", "canvasSize": {"cssWidth": 816, "cssHeight": 612},
            "frames": [{"strokes": pts, "strokeGroups": [len(pts)], "background": {"color": "#101418"}}]}
    req = urllib.request.Request(BASE + "/api/skribls", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", **({"X-Skribl-CSRF": tok} if tok else {})})
    with op.open(req, timeout=20) as r:
        return json.loads(r.read().decode())["id"]


# ---- what the page paints, read in the page ----------------------------------
# PAINTED, NOT PLACED (WORKING-AGREEMENTS): an element counts as shown where
# document.elementFromPoint finds it, or something inside it.
PEN = """(sel) => { const s = [...document.querySelectorAll(sel)].find(x => x.getBoundingClientRect().width > 10); if (!s) return { painted: false, hits: 0 };
  const r = s.getBoundingClientRect(); if (!r.width || !r.height) return { painted: false, hits: 0 };
  let hits = 0;
  for (let i = 1; i < 10; i++) for (let j = 1; j < 10; j++) {
    const e = document.elementFromPoint(r.left + r.width * i / 10, r.top + r.height * j / 10);
    if (e && (e === s || s.contains(e))) { hits++; break; } }
  return { painted: hits >= 5, hits: hits }; }"""
# THE RING the page you are on stands in (since Nov 29): painted where its own stroke is, along its front (a
# third, a half and two thirds of the way round), asked of elementFromPoint with the ring let take the point for
# the asking (it takes no touches of its own).
RINGP = """(sel) => { const s = [...document.querySelectorAll(sel)].find(x => x.getClientRects().length); const p = s && s.querySelector('.ring-pen');
  if (!p) return { painted: false, hits: 0 };
  const L = p.getTotalLength(), m = p.getScreenCTM(), was = [s.style.pointerEvents, p.style.pointerEvents];
  s.style.pointerEvents = 'visiblePainted'; p.style.pointerEvents = 'visiblePainted';
  let hits = 0;
  for (const f of [0.35, 0.5, 0.65]) { const q = p.getPointAtLength(L * f);
    const e = document.elementFromPoint(m.a * q.x + m.c * q.y + m.e, m.b * q.x + m.d * q.y + m.f); if (e === p) hits++; }
  s.style.pointerEvents = was[0]; p.style.pointerEvents = was[1];
  return { painted: hits >= 2, hits: hits }; }"""
BAR = """() => [...document.querySelectorAll('nav.nav > a, nav.nav > button')].filter(e => e.getClientRects().length)
  .map(e => { const r = e.getBoundingClientRect(), c = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    return { name: (e.getAttribute('aria-label') || e.textContent).trim().replace(/\\s+/g, ' '), cls: e.className,
             current: e.getAttribute('aria-current'), w: Math.round(r.width * 10) / 10, h: Math.round(r.height * 10) / 10,
             hit: !!c && (c === e || e.contains(c)) }; })"""
# The page's own content against the frame: on a phone, Home's two buttons at
# rest and the foot of the page's column scrolled to the end, above the bar;
# on a desk, the column's left edge beside the rail.
COVER_PHONE = """() => new Promise(res => {
  const hit = (e) => { const r = e.getBoundingClientRect(), c = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
                       return !!c && (c === e || e.contains(c)); };
  const cta = [...document.querySelectorAll('.cta > *')].map(hit);
  scrollTo(0, document.documentElement.scrollHeight);
  requestAnimationFrame(() => requestAnimationFrame(() => {
    const col = document.querySelector('main .col').getBoundingClientRect(), nav = document.querySelector('nav.nav').getBoundingClientRect();
    const y = col.bottom - 4, c = document.elementFromPoint(col.left + col.width / 2, y);
    res({ cta: cta, foot: Math.round(y), barTop: Math.round(nav.top), inMain: !!c && !!c.closest('main'),
          what: c ? (c.id || c.className || c.tagName) : null }); })); })"""
# Every id the page holds, and those it holds more than once.
TWICE = """() => { const n = {}; document.querySelectorAll('[id]').forEach(e => { n[e.id] = (n[e.id] || 0) + 1; });
  return Object.keys(n).filter(k => n[k] > 1); }"""
COVER_DESK = """() => { const m = document.querySelector('main .col').getBoundingClientRect();
  return [120, 400, 700].map(y => { const c = document.elementFromPoint(m.left + 6, y);
    return { y: y, x: Math.round(m.left + 6), inMain: !!c && !!c.closest('main'), what: c ? (c.id || c.className || c.tagName) : null }; }); }"""

# THE MAKE SHEET'S PLACE ON EVERY ANIMATION FRAME, from the press that opens
# or closes it until it has long settled (verify_glide's way: read in the page,
# once a frame, never from a recording that drops frames).
GLIDE = """([sel, ms]) => new Promise(res => { const s = document.querySelector('#makeSheet .make-sheet'), out = [];
  const t0 = performance.now(); if (sel === 'Escape') document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }));
  else document.querySelector(sel).click();
  (function f() { const w = document.getElementById('makeSheet'); const r = s.getBoundingClientRect();
    out.push([Math.round(r.top * 10) / 10, +getComputedStyle(s).opacity, w.hidden]);
    if (performance.now() - t0 < ms) requestAnimationFrame(f); else res(out); })(); })"""
SHEET = """() => { const w = document.getElementById('makeSheet'), s = w.querySelector('.make-sheet'), a = document.activeElement;
  const r = s.getBoundingClientRect();
  return { open: !w.hidden && w.classList.contains('is-open'), hidden: w.hidden, role: s.getAttribute('role'),
           modal: s.getAttribute('aria-modal'), focusIn: !!a && s.contains(a), focus: a ? (a.className || a.tagName) : null,
           expanded: [...document.querySelectorAll('[data-make]')].map(b => b.getAttribute('aria-expanded')),
           inert: ['body > .top', 'body > .nav', '#main'].map(q => document.querySelector(q).hasAttribute('inert')),
           doors: [...s.querySelectorAll('a.make-door')].map(d => [d.querySelector('b').textContent, d.getAttribute('href')]),
           top: Math.round(r.top), bottom: Math.round(r.bottom), left: Math.round(r.left), right: Math.round(r.right),
           opacity: +getComputedStyle(s).opacity }; }"""
# A finger on the sheet: down 60px from its top, moved by each of `dys` in
# turn, `every` ms apart, and lifted. Slow enough to be a drag, not a flick.
TOUCH = """([dys, every]) => new Promise(res => { const s = document.querySelector('#makeSheet .make-sheet'), r = s.getBoundingClientRect();
  const x = r.left + r.width / 2, y = r.top + 60;
  const fire = (type, yy) => { const t = new Touch({ identifier: 7, target: s, clientX: x, clientY: yy });
    const end = type === 'touchend';
    s.dispatchEvent(new TouchEvent(type, { touches: end ? [] : [t], targetTouches: end ? [] : [t], changedTouches: [t],
                                           bubbles: true, cancelable: true, view: window })); };
  fire('touchstart', y);
  let i = 0;
  (function step() { if (i < dys.length) { fire('touchmove', y + dys[i++]); setTimeout(step, every); }
                     else { fire('touchend', y + dys[dys.length - 1]); setTimeout(res, 700); } })(); })"""


def glide(frames, rest, start):
    """The tops of the frames read: did it start where it rests closed, end
    where it rests open, move on many frames, one way, and never jump?"""
    tops = [f[0] for f in frames]
    travel = abs(start - rest)
    steps = [b - a for a, b in zip(tops, tops[1:])]
    big = max((abs(s) for s in steps), default=0)
    way = [s for s in steps if s != 0]
    one_way = all(s < 0 for s in way) if start > rest else all(s > 0 for s in way)
    return {"from": tops[0], "to": tops[-1], "positions": len(set(tops)), "biggest step": round(big, 1),
            "travel": round(travel, 1), "one way": one_way}


# The site's own words, and what each reads against. THE GROUND IS COMPOSITED:
# a translucent bar or button is laid over what is under it in the page, up
# to the first opaque ground (the page's, at the latest).
READ = """() => {
  const rgba = s => { const m = (s.match(/[\\d.]+/g) || []).map(Number); return m.length >= 3 ? [m[0], m[1], m[2], m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const ground = e => { const layers = [];
    for (let n = e; n; n = n.parentElement) { const b = rgba(getComputedStyle(n).backgroundColor);
      if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } }
    let g = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) { const l = layers[i]; g = [0, 1, 2].map(k => l[k] * l[3] + g[k] * (1 - l[3])); }
    return g; };
  const out = { page: Math.round(lum(ground(document.body)) * 100) / 100, read: [], low: [] };
  document.querySelectorAll('.nav .tab-name, .hello-title, .lede, .cta .btn, .fine, .sec, .page-title, .page-sub, '
                            + '.make-title, .make-words b, .make-words span, .make-cancel, '
                            + '#composeSheet [data-compose-cancel], #composeSheet .cmp-post, #composeSheet .cmp-tools .chip span, '
                            + '#composeSheet [data-compose-left]').forEach(e => {
    if (!e.getClientRects().length || !e.textContent.trim()) return;
    const r = e.getBoundingClientRect(), c = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    if (!c || !(c === e || e.contains(c) || c.contains(e))) return;          // not painted where it is
    const k = ratio(rgba(getComputedStyle(e).color), ground(e));
    out.read.push(e.textContent.trim().slice(0, 18) + ' ' + k.toFixed(2));
    if (k < 4.5) out.low.push((e.className || e.tagName) + ' "' + e.textContent.trim().slice(0, 18) + '" ' + k.toFixed(2));
  });
  return out; }"""

# The card's own ink, read off its canvas: every 4th pixel that is not the
# card's paper ground (#e6dfd1), which is the drawing's own background.
INK = """() => { const e = document.getElementById('helloCard'), p = e && e._skriblInline, c = e && e.querySelector('canvas');
  if (!p || !c || !c.width || c.hidden) return null;
  const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0, blooby = 0;
  for (let i = 0; i < d.length; i += 16) {
    if (Math.abs(d[i] - 230) + Math.abs(d[i + 1] - 223) + Math.abs(d[i + 2] - 209) > 40) n++;
    if (d[i + 2] > 180 && d[i] > 90 && d[i] < 150 && d[i + 1] < 120) blooby++;   // his own purple (#7c5cff), not the card's lilac
  }
  const s = p.state(); return { ink: n, blooby: blooby, state: s.state, at: Math.round(s.elapsedMs), kind: s.kind, loaded: s.loaded }; }"""
TRACE = """([ms, every]) => new Promise(res => { const out = [], t0 = performance.now(), read = %s;
  (function f() { out.push(read()); if (performance.now() - t0 < ms) setTimeout(f, every); else res(out); })(); })""" % INK


def painted_ink(png):
    """The card's ink as PAINTED on the screen (a photograph of the box, not
    the canvas's own bitmap): every 2nd pixel that is a colour (the card's
    lilac, its gold) or a dark line (Blooby's outline). The card's paper, the
    page and the grey a box shows before its drawing arrives are none of them."""
    im = Image.open(io.BytesIO(png)).convert("RGB")
    px = im.load()
    n = 0
    for y in range(0, im.height, 2):
        for x in range(0, im.width, 2):
            r, g, bl = px[x, y]
            if max(r, g, bl) - min(r, g, bl) > 60 or (r + g + bl) < 240:
                n += 1
    return n


def first_visit(ctx):
    """Blooby's card, read from the moment it is in the player until it has
    run a while."""
    pg = ctx.new_page()
    pg.goto(SITE + "/", wait_until="domcontentloaded")
    try:
        pg.wait_for_function("() => { const e = document.getElementById('helloCard'); return !!(e && e._skriblInline && e._skriblInline.state().loaded); }",
                             timeout=30000)
    except Exception:
        return pg, [], None, False         # the card never reached the player: every row on it says so
    trace = pg.evaluate(TRACE, [4000, 200])
    label = pg.evaluate("() => document.getElementById('helloCard').getAttribute('aria-label')")
    shown = pg.evaluate("() => { const a = document.querySelector('.hello-art'); return !a.hidden && a.classList.contains('is-ready')"
                        " && +getComputedStyle(a.querySelector('.hello-fade')).opacity > 0.99; }")
    return pg, trace, label, shown


def fresh(pg, path, site=None):
    """A page of the site (or of `site`), loaded anew: each step of a
    section starts here."""
    pg.goto((site or SITE) + path)
    pg.wait_for_timeout(400)


def press(pg, sel):
    """A button's own click, without waiting for it to be pressable: a step
    must be able to find that it is not."""
    pg.evaluate("(s) => { const e = document.querySelector(s); if (e) e.click(); }", sel)


# The Gallery's search box: do its words fit, is it under the one slider, and
# is it the column's width? (Sections 5 here, signed out, Everyone | Hot |
# Moving; verify_socialposts 13, signed in, where the slider has four.)
GAL_ROOM = """() => { const i = document.querySelector('[data-gal-q]'), cs = getComputedStyle(i), r = i.getBoundingClientRect();
  const c = document.createElement('canvas').getContext('2d'); c.font = cs.fontWeight + ' ' + cs.fontSize + ' ' + cs.fontFamily;
  const words = Math.ceil(c.measureText(i.placeholder).width);
  const room = Math.floor(i.clientWidth - parseFloat(cs.paddingLeft) - parseFloat(cs.paddingRight));
  const pills = [...document.querySelectorAll('[data-gal-pick]')].map(e => e.getBoundingClientRect());
  const col = document.querySelector('.gal-bar').getBoundingClientRect();
  return { words, room, fits: words <= room, pills: pills.map(p => [Math.round(p.left), Math.round(p.top), Math.round(p.right)]),
           oneLine: pills.every(p => Math.abs(p.top - pills[0].top) < 1), apart: pills.length > 1 ? Math.round(pills[1].left - pills[0].right) : null,
           under: pills.length > 0 && pills.every(p => r.top >= p.bottom), whole: Math.abs(r.width - col.width) <= 1,
           pageScrolls: document.documentElement.scrollWidth > innerWidth }; }"""

with sync_playwright() as p:
    b = p.chromium.launch()
    errs = []

    # ------------------------------------------------------------------ 1
    if part(1, "it is there, and only when wanted"):
        c = b.new_context(**PHONE)
        pg = c.new_page()
        resp = pg.goto(SITE)
        shape = pg.evaluate("""() => ({ at: location.pathname, title: document.title,
            nav: !!document.querySelector('nav.nav'), make: !!document.getElementById('composeSheet'),
            sheet: [...document.querySelectorAll('link[rel=stylesheet]')].map(l => new URL(l.href).pathname) })""")
        check("the top answers with the site's own page: its frame, its Make (the member's, signed out too, since"
              " Dec 9) and its own stylesheet; its tab, the homepage's title (the naming brief, Dec 16)",
              resp is not None and resp.status == 200 and shape["at"] == "/"
              and shape["title"] == "Blooby \u2014 Draw, Animate & Share"
              and shape["nav"] and shape["make"] and "/social/static/social.css" in shape["sheet"],
              f"status {resp.status if resp else None}; {json.dumps(shape)[:240]}")
        c.close()
        mounted, _ = ask_app()
        off, _ = ask_app({"SKRIBL_SOCIAL": "0"})
        broken, said = ask_app(prelude="sys.modules['social'] = None   # the package cannot be imported")
        check("the demo's own app mounts the site at the top: / and /explore 200, the Pad and Flip 200",
              bool(mounted) and mounted["mounted"] and mounted["social"] == 200 and mounted["explore"] == 200
              and mounted["pad"] == 200 and mounted["flip"] == 200,
              json.dumps({k_: v for k_, v in (mounted or {}).items() if k_ not in ("olds", "stolen")}))
        check("SKRIBL_SOCIAL=0 leaves the site out (its pages 404, its old addresses too), and the Pad and Flip answer"
              " as before",
              bool(off) and not off["mounted"] and off["explore"] == 404 and off["olds"]["GET /social/"][0] == 404
              and off["pad"] == 200 and off["flip"] == 200, json.dumps({k_: v for k_, v in (off or {}).items() if k_ != "olds"}))
        check("a site that cannot start is logged and left out: its pages 404, the demo's own pages answering",
              bool(broken) and not broken["mounted"] and broken["explore"] == 404 and broken["pad"] == 200
              and "the site did not start" in said,
              f"{json.dumps({k_: v for k_, v in (broken or {}).items() if k_ != 'olds'})}; log: {said.strip().splitlines()[0] if said.strip() else ''!r}")
        # THE TOP IS THE SITE'S HOME (the owner, Dec 21: "One house at blooby.app"), at every address the app answers
        # at: until then it was a redirect to /social/ at the site's own address and the Pad at any other.
        homed, _ = ask_app({"SKRIBL_SOCIAL_HOME_HOSTS": "Blooby.Example, "})
        homed_off, _ = ask_app({"SKRIBL_SOCIAL_HOME_HOSTS": "blooby.example", "SKRIBL_SOCIAL": "0"})
        homed_broken, _ = ask_app({"SKRIBL_SOCIAL_HOME_HOSTS": "blooby.example"},
                                  prelude="sys.modules['social'] = None   # the package cannot be imported")
        tops, plain, gone, failed = [(g or {}).get("tops") or {} for g in (homed, mounted, homed_off, homed_broken)]
        demo = "skribl-live-demo.onrender.com"
        check("the top of every address is the site's Home, the page itself with nothing to follow on the way, whether"
              " or not SKRIBL_SOCIAL_HOME_HOSTS names it (its port or none); with the site left out on purpose it is"
              " the Pad, as when Skribl stood alone; and with a site that did not start it goes on to the Pad",
              all(len(g) == 3 and all(v == [200, None, "Home"] for v in g.values()) for g in (tops, plain))
              and len(gone) == 3 and all(v == [200, None, "the Pad"] for v in gone.values())
              and len(failed) == 3 and all(v[:2] == [302, "/skribl-pad"] for v in failed.values()),
              f"named {tops}; unset {plain}; site left out {gone}; site that cannot start {failed}")
        check("no address is claimed twice: every one the site, Skribl and the app make, asked for by every verb it"
              " takes, is answered by whoever made it (at the top the first one made wins, and the other is there and"
              " never seen)", bool(mounted) and mounted["asked"] > 200 and mounted["stolen"] == [],
              f"{(mounted or {}).get('asked')} asked; {(mounted or {}).get('stolen')}")
        # EVERY OLD ADDRESS LANDS (social/addresses.py): the same page, what it was asked with kept.
        olds, stays = (mounted or {}).get("olds") or {}, (mounted or {}).get("stays") or {}
        want_olds = {"GET /social": [302, "/"], "GET /social/": [302, "/"],
                     "GET /social/explore?sort=hot&q=a%20b%26c": [302, "/explore?sort=hot&q=a%20b%26c"],
                     "GET /social/@Mira": [302, "/@Mira"], "GET /social/p/abc_-9?x=%2Fy": [302, "/p/abc_-9?x=%2Fy"],
                     "GET /social/letters/@mira": [302, "/letters/@mira"],
                     "GET /social/feed?before=t1&show=everyone": [302, "/home/more?before=t1&show=everyone"],
                     "HEAD /social/studio": [302, "/studio"], "GET /social/no-such-page": [302, "/no-such-page"],
                     "GET /social/caf%C3%A9": [302, "/caf%C3%A9"],
                     "POST /social/posts": [307, "/posts"], "POST /social/@mira/follow": [307, "/@mira/follow"],
                     "DELETE /social/anything": [307, "/anything"]}
        wrong = {k_: olds.get(k_) for k_, v in want_olds.items() if (olds.get(k_) or [])[:2] != v}
        check("an address a page of the site's had at /social goes on to where it is now, what it was asked with kept:"
              " a page 302, and what is sent 307, whole, however large (a page left open posts to the old one); Home's"
              " next page to its new name; and no browser keeps the way (no-store), so the deploy before this one can"
              " be put back", not wrong and all(v[2] == "no-store" for v in olds.values() if v[0] in (302, 307)),
              json.dumps({"wrong": wrong, "kept": {k_: v for k_, v in olds.items() if v[0] in (302, 307) and v[2] != "no-store"}}))
        off_site = {k_: v for k_, v in olds.items() if v[1] and not re.match(r"/(?![/\\\\])", v[1])}
        tricks = {k_: v[:2] for k_, v in olds.items() if "evil" in k_ or "%0d" in k_}
        check("...and never to another site, whatever is written after it: slashes and backslashes in every order, and"
              " a line of its own", not off_site and len(tricks) == 5
              and all(v[0] in (302, 308, 404) and "\n" not in (v[1] or "") and "\r" not in (v[1] or "") for v in tricks.values()),
              json.dumps(tricks))
        far_, sl, vb = (mounted or {}).get("under"), (mounted or {}).get("slashes") or {}, (mounted or {}).get("verbs") or {}
        check("...and under a folder of a server's own, where the whole app is in one, it stays in it",
              far_ == [302, "/x/studio?a=1"], str(far_))
        check("a slash too many in an address somebody answers goes on to it, Skribl's and the site's alike, as it did"
              " before the site was at the top; where nobody answers it is a wrong address, never another site's",
              sl == {"/s//AAAAAAAAAAA?x=1": [308, "/s/AAAAAAAAAAA?x=1"], "//explore": [200, None],
                     "/@mira//gallery": [308, "/@mira/gallery"], "/social//studio": [308, "/social/studio"],
                     "//evil.example/": [404, None], "///evil.example": [404, None], "/no//such": [404, None],
                     "/\\\\evil.example//x": [404, None], "//social//evil.example": [308, "/social/evil.example"]},
              json.dumps(sl))
        check("an address of Skribl's or the app's asked which verbs it takes (OPTIONS) says its own, not every verb the"
              " site's wrong address takes", vb == {"/skribl-pad": ["GET", "HEAD", "OPTIONS"], "/healthz": ["GET", "HEAD", "OPTIONS"],
                                                    "/api/skribls/AAAAAAAAAAA/report": ["OPTIONS", "POST"]}, json.dumps(vb))
        check("the site's own files, its service worker and its manifest are still where they were (/social/...): nobody"
              " types them, a device's nudges are held under the worker's folder, and the top has Skribl's own",
              stays == {p_: [200, None] for p_ in ("/social/static/social.css", "/social/sw.js",
                                                   "/social/manifest.webmanifest")}, json.dumps(stays))
        check("Skribl's own service worker stands behind Skribl's pages alone where the top is the site's, and behind the"
              " whole address where Skribl stands alone (SKRIBL_SOCIAL=0)",
              (mounted or {}).get("worker") == "/skribl-pad /flip /library" and (off or {}).get("worker") == "/",
              f"{(mounted or {}).get('worker')!r} {(off or {}).get('worker')!r}")
        # ANOTHER HOST'S MOUNT (init_social's url_prefix): in a folder, everything of the site's is in it, its files
        # too, and nothing of the top is claimed; at a top something already answers, the site does not start.
        far = mounted_elsewhere()
        check("mounted in a folder a host gives it, everything of the site's is in that folder, its own files, worker"
              " and manifest (known by the folder) among it, and it claims nothing outside; at the top of an app whose"
              " \"/\" is taken it does not start, saying so, rather than putting a Home there nobody would see",
              far.get("got") == {"/community/": 200, "/community/explore": 200, "/community/static/social.css": 200,
                                 "/community/sw.js": 200, "/community/no-such-page": 404, "/": 404, "/explore": 404,
                                 "/social/explore": 404}
              and far.get("id") == "/community/" and far.get("start") == "/community/" and far.get("scope") == "/"
              and "index_route=False" in (far.get("said") or ""), json.dumps(far))
        # WHERE SKRIBL MOVED (the owner's yes, Dec 13, to the Pad mock's table: "The demo's address points to
        # blooby.app"; "Old drawing links keep working"): at an address SKRIBL_SOCIAL_MOVED_HOSTS names, Skribl's
        # own pages send a browser on to the same page at the site's address; nothing else moves.
        moving, _ = ask_app({"SKRIBL_SOCIAL_HOME_HOSTS": "blooby.example",
                             "SKRIBL_SOCIAL_MOVED_HOSTS": "Skribl-Live-Demo.onrender.com, "})
        mv, still = (moving or {}).get("moved") or {}, (homed or {}).get("moved") or {}
        pad_, flip_ = (moving or {}).get("pad_url") or "/skribl-pad", (moving or {}).get("flip_url") or "/flip"
        sent = {p_: "https://blooby.example" + p_ for p_ in ("/", "/?tab=x", pad_ + "?draft=x", flip_, "/library",
                                                             "/gallery")}
        check("at an address SKRIBL_SOCIAL_MOVED_HOSTS names (the demo's own name, once blooby.app is the site's"
              " home), the top and Skribl's own pages send a browser on to the same page at the site's address, its"
              " path and query kept (302): the top (the site's Home since Dec 21), the Pad, Flip, the Library and the"
              " Gallery; a drawing's link, Skribl's own app (?app=1), a composer's Pad, the API and the site's other"
              " pages (somebody's passkey may still be that address's) answer there as ever, and for somebody signed in"
              " there so does Home, which at the site's address they would be signed out of; at the site's address"
              " nothing moves; unset, nothing moves anywhere",
              all(mv.get(p_) == [302, to] for p_, to in sent.items())
              and all((mv.get(p_) or [302])[0] != 302 for p_ in ("/s/AAAAAAAAAAA", pad_ + "?app=1",
                                                                  pad_ + "?compose=1", "/api/skribls?limit=1", "/explore"))
              and mv.get("/?app=1") == [302, pad_ + "?app=1"] and mv.get("signed in there") == [200, None, True]
              and mv.get("at home") == [200, None] and mv.get("at home, the top") == [200, None]
              and len(still) == 15 and all(v[0] != 302 for v in still.values()),
              json.dumps({"moving": mv, "unset": still}))
        DOORS = (mounted or {}).get("pad_url"), (mounted or {}).get("flip_url")
    else:
        got, _ = ask_app() if (not PART or "3" in PART.split(",")) else (None, "")
        DOORS = (got or {}).get("pad_url"), (got or {}).get("flip_url")

    # ------------------------------------------------------------------ 2
    if part(2, "the bar on a phone, the rail on a desk"):
        seen, twice, drawn = {}, {}, {}
        # Home drawn in our pen (the owner's "all yes" after v330), filled on
        # its own page; the Gallery's icon is Explore's, Blooby holding up a
        # bloob (the owner's pick, Nov 12; kept when the bar came to say
        # Gallery), drawn in the bar's colour away and lit up in his colours
        # on his own page: his body's paint read, and his purple against the bar.
        DRAWN = r"""() => { const rgba = s => (s.match(/[\d.]+/g) || []).map(Number);
          const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
            return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
          const n = document.querySelector('nav.nav'), page = rgba(getComputedStyle(document.body).backgroundColor),
                nb = rgba(getComputedStyle(n).backgroundColor), a = nb.length > 3 ? nb[3] : 1,
                ground = [0, 1, 2].map(k => nb[k] * a + page[k] * (1 - a));
          const ratio = (x, y) => { const p = lum(x), q = lum(y); return (Math.max(p, q) + 0.05) / (Math.min(p, q) + 0.05); };
          const probe = v => { const d = document.createElement('i'); d.style.color = v; document.body.appendChild(d);
                               const c = getComputedStyle(d).color; d.remove(); return c; };
          const root = getComputedStyle(document.documentElement);
          const brand = probe(root.getPropertyValue('--brand').trim()), ink = probe(root.getPropertyValue('--blooby-ink').trim());
          return Object.fromEntries([['Home', '/'], ['Explore', '/explore']].map(([nm, h]) => {
            const s = document.querySelector('nav.nav a[href$="' + h + '"] svg.ic');
            const out = { pen: !!s && s.classList.contains('pen-ic'), filled: !!s && !!s.querySelector('[fill="currentColor"]') };
            if (nm === 'Explore' && s) {
              const body = s.querySelector('.bl-body'), st = body && getComputedStyle(body);
              out.blooby = s.classList.contains('ic-blooby') && !!s.querySelector('.bl-card') && !!s.querySelector('.bl-squig')
                           && s.querySelectorAll('.bl-eye').length === 2 && s.querySelectorAll('.bl-hand').length === 2;
              out.lit = s.classList.contains('is-lit');
              Object.assign(out, { fill: st ? st.fill : null, stroke: st ? st.stroke : null, color: getComputedStyle(s).color,
                                   brand, ink, k: st && st.fill !== 'none' ? Math.round(ratio(rgba(st.fill), ground) * 100) / 100 : null });
            }
            return [nm, out]; })); }"""
        old_lines = {}
        for screen, ctx in (("phone", PHONE), ("desk", DESK)):
            c = b.new_context(**ctx)
            pg = c.new_page()
            for page in ("home", "explore"):
                pg.goto(SITE + ("/" if page == "home" else "/explore"))
                pg.wait_for_timeout(500)
                items = pg.evaluate(BAR)
                pens = {name: pg.evaluate(RINGP, f'nav.nav a[href$="{href}"] .ring')
                        for name, href in (("Home", "/"), ("Gallery", "/explore"))}
                old_lines[(screen, page)] = pg.evaluate("() => document.querySelectorAll('nav.nav .pen-line').length")
                top = pg.evaluate("() => { const a = document.querySelector('body > .top .brand'); if (!a || !a.getClientRects().length) return null;"
                                  " const r = a.getBoundingClientRect(); return [Math.round(r.width), Math.round(r.height)]; }")
                seen[(screen, page)] = (items, pens, top)
                twice[(screen, page)] = pg.evaluate(TWICE)
                drawn[(screen, page)] = pg.evaluate(DRAWN)
            pg.goto(SITE + "/")
            pg.wait_for_timeout(500)
            cover = pg.evaluate(COVER_PHONE if screen == "phone" else COVER_DESK)
            seen[(screen, "cover")] = cover
            c.close()
        # ...and Blooby lit up on the dark bar, where his purple is the dark wordmark's.
        c = b.new_context(color_scheme="dark", **PHONE)
        pg = c.new_page()
        for page in ("home", "explore"):
            pg.goto(SITE + ("/" if page == "home" else "/explore"))
            pg.wait_for_timeout(500)
            drawn[("phone dark", page)] = pg.evaluate(DRAWN)
        c.close()

        def names(screen, page):
            return [i["name"] for i in seen[(screen, page)][0]]
        ph, dk = names("phone", "home"), names("desk", "home")
        # Signed out, You's place says Sign in (piece 2, as the approved mock
        # has it); You itself, signed in, is verify_socialauth's to hold.
        check("on a touch phone the bar holds Home, Gallery, Make, Search and Sign in, and nothing else (You's place,"
              " before sign-in; Make in the middle, the owner's \"Yes to all\", Nov 22)",
              ph == ["Home", "Gallery", "Make", "Search", "Sign in"] and seen[("phone", "home")][2] is not None,
              f"the bar {ph}; the wordmark at the top {seen[('phone', 'home')][2]}")
        check("on a desk the rail holds the wordmark, Home, Gallery, Search (under the Gallery, Nov 22), Make, How it"
              " works (the owner's \"All yes\", Nov 19: a desk's rail alone, not in a phone's bar) and Sign in, and nothing"
              " else",
              dk == ["Blooby, home", "Home", "Gallery", "Search", "Make", "How it works", "Sign in"] and seen[("desk", "home")][2] is None,
              f"the rail {dk}; the phone's wordmark {seen[('desk', 'home')][2]}")
        # THE WORDMARK IS blooby. (the owner, Nov 12: the name, then "i
        # actually like the blooby blush period"): the word in the site's
        # purple and its period in Blooby's blush, read off each stroke's own
        # paint, the mark painted where it stands; the word 3:1 or more on its
        # ground (a mark's floor; the blush period is the owner's pick at
        # 2.58:1 on light, said in its detail); and the line where it was: the
        # mark's box (its height and its bottom margin) as tall as the
        # 30-unit mark it replaced, 32px on a phone's bar and 38px in a desk's
        # rail, the y's tail hung below it so nothing around it moves.
        MARK = r"""(sel) => { const a = document.querySelector(sel); if (!a || !a.getClientRects().length) return null;
          const svg = a.querySelector('svg.brand-mark'); if (!svg) return { label: a.getAttribute('aria-label') };
          const rgba = t => (t.match(/[\d.]+/g) || []).map(Number);
          const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
            return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
          const ratio = (x, y) => { const p = lum(x), q = lum(y); return (Math.max(p, q) + 0.05) / (Math.min(p, q) + 0.05); };
          const probe = v => { const d = document.createElement('i'); d.style.color = v; document.body.appendChild(d);
                               const c = getComputedStyle(d).color; d.remove(); return c; };
          let ground = null;
          for (let n = a; n && !ground; n = n.parentElement) { const c = rgba(getComputedStyle(n).backgroundColor); if (c.length === 3 || c[3] > 0.99) ground = c; }
          ground = ground || rgba(getComputedStyle(document.body).backgroundColor);
          const root = getComputedStyle(document.documentElement), cs = getComputedStyle(svg), r = svg.getBoundingClientRect();
          const word = svg.querySelector('path:not(.brand-period)'), dot = svg.querySelector('path.brand-period');
          const ws = word ? getComputedStyle(word).stroke : null, ds = dot ? getComputedStyle(dot).stroke : null;
          const at = document.elementFromPoint(r.left + r.width * 0.25, r.top + r.height * 0.55);
          return { label: a.getAttribute('aria-label'), blooby: svg.classList.contains('brand-blooby'), word: ws, period: ds,
                   brand: probe(root.getPropertyValue('--brand').trim()), blush: probe(root.getPropertyValue('--blooby-blush').trim()),
                   k: ws ? Math.round(ratio(rgba(ws), ground) * 100) / 100 : null, kDot: ds ? Math.round(ratio(rgba(ds), ground) * 100) / 100 : null,
                   h: Math.round(r.height * 100) / 100, box: Math.round((r.height + parseFloat(cs.marginBottom)) * 100) / 100,
                   painted: !!at && a.contains(at) }; }"""
        mark = {}
        for screen, ctx, sel, tall in (("phone", PHONE, "body > .top .brand", 32), ("desk", DESK, "nav.nav .brand", 38)):
            for scheme in ("light", "dark"):
                c = b.new_context(color_scheme=scheme, **ctx)
                pg = c.new_page()
                pg.goto(SITE + "/")
                pg.wait_for_timeout(400)
                mark[(screen, scheme)] = (pg.evaluate(MARK, sel), tall)
                c.close()

        def mark_ok(m, tall):
            return (bool(m) and m.get("label") == "Blooby, home" and m.get("blooby") and m.get("painted")
                    and m["word"] == m["brand"] and m["period"] == m["blush"] and (m["k"] or 0) >= 3
                    and abs(m["box"] - tall) <= 0.05 and abs(m["h"] - tall * 34 / 30) <= 0.05)
        check("the wordmark is blooby.: the word in the site's purple at 3:1 or more, its period in Blooby's blush,"
              " painted where it stands, on the line the old mark sat on (its box the old mark's height, the y's"
              " tail hung below): a phone's bar and a desk's rail, light and dark",
              all(mark_ok(m, tall) for m, tall in mark.values()),
              "; ".join(f"{k[0]} {k[1]}: {json.dumps(m)}" for k, (m, _) in mark.items())[:1600])
        marks = []
        for screen in ("phone", "desk"):
            for page, here in (("home", "Home"), ("explore", "Gallery")):
                items, pens, _ = seen[(screen, page)]
                cur = [i["name"] for i in items if i["current"] == "page"]
                lines = {n: v["painted"] for n, v in pens.items()}
                ok = cur == [here] and lines[here] and not any(v for n, v in lines.items() if n != here) and old_lines[(screen, page)] == 0
                marks.append((ok, f"{screen} {page}: current {cur}, ring painted {lines}, lines under words {old_lines[(screen, page)]}"))
        check("the page you are on is marked, and only it: aria-current and its ring painted at its icon's feet, a phone's"
              " bar and a desk's rail alike, and no line under any word (Home and the Gallery)", all(m[0] for m in marks),
              "; ".join(m[1] for m in marks))

        # THE BAR'S ICONS ALONE, ONE SIZE (the owner, Nov 15: "Can all icons look the same size - bigger", "show me
        # if you take the words off?", then "I like g"): on a touch phone no word painted under them (each place's
        # name its accessible name, as a screen reader says it); each icon's own paint read off the screen at twice
        # its size: the line drawings (Home, the Gallery, Sign in) at 92% of the square they first filled, reaching
        # 24.5 to 26.8px ("Home and gallery (unselected) look a little big", then "I like your 92%"), Make's purple
        # round and 31 to 33 across; lit on the dark bar, where his black line is lost to the ground (1.2:1 there,
        # which this instrument's threshold still counts as paint), Blooby drawn at 96%, his box read, 33.3px against
        # the others' 31.9 ("the black disappears and it looks smaller"); the pen's line centred under the page's
        # icon. A desk's rail keeps its words and its sizes.
        ICONS = r"""() => [...document.querySelectorAll('nav.nav > .tab')].filter(e => e.getClientRects().length).map(e => {
            const r = e.querySelector('.tab-ic').getBoundingClientRect(), nr = e.querySelector('.tab-name').getBoundingClientRect();
            const rg = e.querySelector('.tab-ic > .ring'), rp = rg && rg.getClientRects().length && rg.querySelector('.ring-pen');
            const ic = e.querySelector('.tab-ic > svg:not(.ring)');
            let ring = null;
            if (rp && ic) { const m = rp.getScreenCTM(), bb = rp.getBBox(), im = ic.getScreenCTM(), ib = ic.getBBox();
              ring = { dx: Math.round(((m.a * (bb.x + bb.width / 2) + m.e) - (im.a * (ib.x + ib.width / 2) + im.e)) * 10) / 10,
                       w: Math.round(bb.width * m.a * 10) / 10,
                       front: Math.round(((m.d * (bb.y + bb.height) + m.f) - (im.d * (ib.y + ib.height) + im.f)) * 10) / 10,
                       fit: rg.classList.contains('is-fit') }; }
            return { name: e.querySelector('.tab-name').firstChild.textContent.trim(), box: [r.x - 5, r.y, r.right + 5, r.bottom],
                     icw: ic ? Math.round(ic.getBoundingClientRect().width * 10) / 10 : null,
                     word: [Math.round(nr.width), Math.round(nr.height)], ring: ring }; })"""

        def icon_ink(png, box, k=2):
            im = Image.open(io.BytesIO(png)).convert("RGB")
            cr = im.crop(tuple(round(v * k) for v in box))
            bg, px, xs, ys = cr.getpixel((1, 1)), cr.load(), [], []
            for y in range(cr.height):
                for x in range(cr.width):
                    if sum(abs(a - c) for a, c in zip(px[x, y], bg)) > 60:
                        xs.append(x)
                        ys.append(y)
            return [round((max(xs) - min(xs) + 1) / k, 1), round((max(ys) - min(ys) + 1) / k, 1)] if xs else None
        alone, sizes, said, drawn_at = {}, {}, {}, {}
        for screen, ctx_ in (("phone", PHONE), ("desk", DESK)):
            for scheme in ("light", "dark"):
                c = b.new_context(color_scheme=scheme, **dict(ctx_, device_scale_factor=2))
                pg = c.new_page()
                for page in ("home", "explore"):
                    pg.goto(SITE + ("/" if page == "home" else "/explore"))
                    pg.wait_for_timeout(700)
                    items = pg.evaluate(ICONS)
                    # the icons' own paint, so the ring (at the icon's feet, inside its box) is not read as the icon's
                    pg.evaluate("() => document.querySelectorAll('nav.nav .ring').forEach(r => { r.style.visibility = 'hidden'; })")
                    png = pg.screenshot()
                    alone[(screen, scheme, page)] = {i["name"]: {"word": i["word"], "ring": i["ring"]} for i in items}
                    if screen == "phone":
                        sizes[(scheme, page)] = {i["name"]: icon_ink(png, i["box"]) for i in items}
                        drawn_at[(scheme, page)] = {i["name"]: i["icw"] for i in items}
                        said[(scheme, page)] = {n: pg.get_by_role(r, name=n, exact=True).count()
                                                for n, r in (("Home", "link"), ("Gallery", "link"), ("Make", "button"), ("Search", "link"),
                                                             ("Sign in", "link"))}
                c.close()
        words_ok = all(all(v["word"][0] <= 1 and v["word"][1] <= 1 for v in alone[("phone", s_, p_)].values())
                       for s_ in ("light", "dark") for p_ in ("home", "explore")) \
            and all(all(v["word"][0] >= 30 for n, v in alone[("desk", s_, p_)].items()) for s_ in ("light", "dark") for p_ in ("home", "explore")) \
            and all(all(n >= 1 for n in v.values()) for v in said.values())
        check("on a touch phone the bar is its icons alone: no word painted under them, each place's name still its"
              " accessible name (Home, Gallery, Make, Search, Sign in, as a screen reader says them); a desk's rail keeps its"
              " words",
              words_ok, json.dumps({"phone": {f"{k[1]} {k[2]}": {n: v["word"] for n, v in d.items()} for k, d in alone.items() if k[0] == "phone"},
                                    "said": {f"{k[0]} {k[1]}": v for k, v in said.items()}})[:700])
        def one_size(d):
            lines = [d.get(n) for n in ("Home", "Gallery", "Search", "Sign in")]
            return all(v and 24.5 <= max(v) <= 26.8 for v in lines) and bool(d.get("Make")) and 43 <= d["Make"][0] <= 45
        check("...and every icon looks one size, read off its paint: the line drawings (Home, the Gallery's Blooby, Search's"
              " magnifier, Sign in) at 92%, reaching 24.5 to 26.8px; and Make, the bar's one action, its purple round and 43 to 45"
              " across, 1.7 times them (the owner's B, Nov 29), light and dark, Home and the Gallery",
              len(sizes) == 4 and all(one_size(d) for d in sizes.values()),
              json.dumps({f"{k[0]} {k[1]}": v for k, v in sizes.items()}))
        # MAKE'S PEN IN THE MIDDLE OF ITS CIRCLE: the pen's drawing leans right of and above its box's middle, so
        # social.css moves it back; read off the paint at three times (the owner's phone), its white ink inside the
        # circle against the circle's own middle.
        PEN_AT = r"""() => { const r = document.querySelector('.nav .tab-make .tab-ic').getBoundingClientRect();
                             return [r.left, r.top, r.width, r.height]; }"""
        pen_off = {}
        for scheme in ("light", "dark"):
            c = b.new_context(color_scheme=scheme, **dict(PHONE, device_scale_factor=3))
            pg = c.new_page()
            pg.goto(SITE + "/")
            pg.wait_for_timeout(700)
            l_, t_, w_, h_ = pg.evaluate(PEN_AT)
            im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
            ccx, ccy, rr = l_ + w_ / 2, t_ + h_ / 2, w_ / 2 - 2.5
            xs, ys = [], []
            for y in range(int(t_ * 3), int((t_ + h_) * 3)):
                for x in range(int(l_ * 3), int((l_ + w_) * 3)):
                    if ((x + 0.5) / 3 - ccx) ** 2 + ((y + 0.5) / 3 - ccy) ** 2 < rr * rr and im.getpixel((x, y))[1] > 165:
                        xs.append(x)
                        ys.append(y)
            pen_off[scheme] = ([round((min(xs) + max(xs) + 1) / 6 - ccx, 2), round((min(ys) + max(ys) + 1) / 6 - ccy, 2),
                                round((max(xs) - min(xs) + 1) / 3, 1)] if xs else None)
            c.close()
        check("...and Make's pen sits in the middle of its circle: its ink's middle within 0.25px of the circle's, read off the"
              " paint at three times, light and dark",
              all(v and abs(v[0]) <= 0.25 and abs(v[1]) <= 0.25 and 18 <= v[2] <= 21 for v in pen_off.values()),
              json.dumps(pen_off))
        blooby_at = {f"{k[0]} {k[1]}": v.get("Gallery") for k, v in drawn_at.items()}
        check("...and Blooby lit on the dark bar, his black line lost to it, is drawn at 96% (his box 33.3px), and at 92%"
              " (31.9px) lit on the light bar and unlit on either",
              len(blooby_at) == 4 and all(v is not None and abs(v - (33.3 if k == "dark explore" else 31.9)) <= 0.15
                                          for k, v in blooby_at.items()),
              json.dumps(blooby_at))
        rings_at = {f"{k[0]} {k[1]} {k[2]}": [v["ring"] for v in d.values() if v["ring"]] for k, d in alone.items()}
        def ring_ok(k, v):
            lo, hi = (40, 42) if k.startswith("phone") else (32, 34)
            return len(v) == 1 and v[0]["fit"] and abs(v[0]["dx"]) <= 1 and lo <= v[0]["w"] <= hi and 5 <= v[0]["front"] <= 9
        check("...the ring at the page's icon: centred on it (within 1px), 40 to 42px across on a phone's bar and 32 to 34 on a"
              " desk's rail, its front 5 to 9px below the icon's foot, fitted to it, light and dark, Home and the Gallery",
              len(rings_at) == 8 and all(ring_ok(k, v) for k, v in rings_at.items()), json.dumps(rings_at))
        small = [f"{s} {i['name']} {i['w']}x{i['h']}" for s in ("phone", "desk") for pg_ in ("home", "explore")
                 for i in seen[(s, pg_)][0] if i["w"] < 44 or i["h"] < 44]
        top = seen[("phone", "home")][2]
        if top and (top[0] < 44 or top[1] < 44):
            small.append(f"phone wordmark {top}")
        unhit = [f"{s} {i['name']}" for s in ("phone", "desk") for pg_ in ("home", "explore")
                 for i in seen[(s, pg_)][0] if not i["hit"]]
        check("every target in the bar and the rail is 44px or more, and painted where it is (phone and desk)",
              not small and not unhit, f"under 44px: {small}; not on top where they sit: {unhit}")
        pc, dc = seen[("phone", "cover")], seen[("desk", "cover")]
        check("nothing of the frame covers the page: on a phone Home's buttons at rest and the column's foot"
              " above the bar at the end of the page; on a desk the column's edge beside the rail",
              all(pc["cta"]) and len(pc["cta"]) == 2 and pc["inMain"] and pc["foot"] < pc["barTop"]
              and all(d["inMain"] for d in dc), f"phone {json.dumps(pc)}; desk {json.dumps(dc)}")
        def blooby_ok(e, here):
            if here:   # lit: his purple the wordmark's, his own ink line, 3:1 or more on the bar
                return e.get("lit") and e["fill"] == e["brand"] and e["stroke"] == e["ink"] and (e["k"] or 0) >= 3
            return not e.get("lit") and e["fill"] == "none" and e["stroke"] == e["color"]   # drawn in the bar's colour
        pens_ok = [f"{s} {pg_}: {v}" for (s, pg_), v in drawn.items()
                   if not (v["Home"]["pen"] and v["Explore"]["pen"] and v["Explore"].get("blooby")
                           and v["Home"]["filled"] == (pg_ == "home") and blooby_ok(v["Explore"], pg_ == "explore"))]
        check("Home is drawn in our pen and fills on its own page; the Gallery's icon is Explore's, Blooby holding up a"
              " bloob, drawn in the bar's colour away and lit up in his colours on his own page (his purple the"
              " wordmark's, 3:1 or more on the bar): phone and desk, and the dark bar",
              len(drawn) == 6 and not pens_ok,
              f"wrong: {pens_ok}; read {json.dumps({f'{k[0]} {k[1]}': v for k, v in drawn.items()})[:300]}")
        dup = {f"{s} {pg_}": v for (s, pg_), v in twice.items() if v}
        check("no id is on a page of the site twice (the two wordmarks carry none: one stroke colour each), phone and desk",
              len(twice) == 4 and not dup, f"repeated: {dup}")

        # THE PEN'S LINE DRAWS ITSELF AS A PAGE COMES IN (the owner's "Yes to
        # both", Nov 14: "draw itself really fast instead of sliding"), read in
        # the page on every frame from its first (an init script, before the
        # page's own): how much of the line under the page's name is drawn,
        # by each frame's own time, and the line's own timing. It is not all
        # there as the page first shows; it waits while the page fades in
        # (0.15s, of the page's 0.28s), then draws on several frames, one way,
        # no frame drawing more than its curve ever does (0.17s on the pen's
        # curve, whose steepest is 2.33 times its average; 0.15 over, for
        # where in a frame it began), all of it within 0.7s of the page's
        # first frame. Under Reduce Motion it is there whole from the first.
        # A touch phone taps the bar's Gallery on Home (the page's own
        # cross-fade); a desk opens the Gallery; Reduce Motion on a phone.
        PEN_DRAWS = r"""(() => { const out = window.__penDraw = [], t0 = performance.now();
          (function f(frame) { const l = [...document.querySelectorAll('nav.nav .tab[aria-current] .ring')].find(x => x.getBoundingClientRect().width > 10), p = l && l.querySelector('.ring-pen');
            if (p) { const cs = getComputedStyle(p), a = p.getAnimations()[0];
              if (!window.__penTiming) window.__penTiming = a ? { delay: a.effect.getTiming().delay, ms: a.effect.getTiming().duration } : {};
              out.push([Math.round(((frame === undefined ? performance.now() : frame) - t0) * 10) / 10,
                        cs.strokeDasharray === 'none' ? 1 : Math.round(Math.max(0, Math.min(1, 1 - parseFloat(cs.strokeDashoffset))) * 1000) / 1000]); }
            if (performance.now() - t0 < 1500) requestAnimationFrame(f); })(); })()"""

        def drew_in(samples, timing, reduced):
            if not samples:
                return False, "no frames"
            ds = [d for _, d in samples]
            if reduced:
                return all(d >= 0.999 for d in ds) and not timing, f"drawn {sorted(set(ds))[:6]}, timing {timing}"
            steps = [(z[1] - a[1], z[0] - a[0]) for a, z in zip(samples, samples[1:])]
            pace = max((st / ((0.7 / 0.3) * max(dt, 1.0) / 170 + 0.15) for st, dt in steps), default=0)
            mids = sorted({d for d in ds if 0.02 < d < 0.98})
            whole = next((t for t, d in samples if d >= 0.999), None)
            ok = (ds[0] < 0.98 and len(mids) >= 2 and all(st >= -0.01 for st, _ in steps) and pace <= 1.0
                  and whole is not None and whole - samples[0][0] <= 700
                  and (timing or {}).get("delay", 0) >= 100 and 120 <= (timing or {}).get("ms", 0) <= 250)
            return ok, (f"first {ds[0]}, drawn {mids[:8]}, pace {pace:.2f}, whole at"
                        f" {None if whole is None else round(whole - samples[0][0])}ms, {len(ds)} frames, timing {timing}")
        pen_drawn = {}
        for name, opts, via in (("phone, from Home's bar", dict(PHONE), "tap"), ("desk", dict(DESK), "open"),
                                ("phone, Reduce Motion", dict(PHONE, reduced_motion="reduce"), "open")):
            c = b.new_context(**opts)
            c.add_init_script(PEN_DRAWS)
            pg = c.new_page()
            try:
                if via == "tap":
                    pg.goto(SITE + "/")
                    pg.wait_for_timeout(800)
                    pg.tap('nav.nav a.tab[href$="/explore"]')
                    pg.wait_for_url("**/explore", timeout=15000)
                else:
                    pg.goto(SITE + "/explore")
                pg.wait_for_timeout(1700)
                pen_drawn[name] = drew_in(pg.evaluate("() => window.__penDraw || []"),
                                          pg.evaluate("() => window.__penTiming || null"), "Reduce" in name)
            except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is the row's red
                pen_drawn[name] = (False, "stopped: " + str(exc).splitlines()[0][:160])
            c.close()
        check("the ring the page you are on stands in draws itself as the page comes in: not all there at first, it"
              " waits while the page fades in, then draws on several frames, one way, never faster than its curve,"
              " whole within 0.7s (a phone tapping the bar's Gallery on Home, a desk opening the Gallery); under"
              " Reduce Motion it is there whole from the first frame",
              all(v[0] for v in pen_drawn.values()) and len(pen_drawn) == 3,
              "; ".join(f"{k}: {v[1]}" for k, v in pen_drawn.items()))

        # THE RING'S BACK IS OPEN WHERE THE ICON STANDS, AND ITS ENDS TAPER (the owner's picture, and "B tapered
        # ring", Nov 29), read off the paint at three times: the bar bare (ring and icon hidden), the icon alone and
        # the ring alone, each against the bare bar. Nothing of the ring's paint within 1px of the icon's (the house,
        # Blooby and the magnifier each hide their own part of it), and near its two ends (4% of the way in) its
        # ink, weighed in a 2px circle across the whole line, is at most 0.6 of its front's: a pen lifting as it goes
        # behind. (Not the darkest pixel at the very tip: at three times even a line half a pixel wide fills one.) A
        # phone light and dark, and a desk's rail.
        RING_AT = r"""() => { const t = [...document.querySelectorAll('nav.nav .tab[aria-current]')].find(e => e.getClientRects().length);
          const ic = t && t.querySelector('.tab-ic'), rg = ic && ic.querySelector('.ring'), p = rg && rg.querySelector('.ring-pen');
          if (!p) return null;
          const m = p.getScreenCTM(), L = p.getTotalLength(), r = ic.getBoundingClientRect();
          const at = f => { const q = p.getPointAtLength(L * f); return [m.a * q.x + m.c * q.y + m.e, m.b * q.x + m.d * q.y + m.f]; };
          return { box: [r.left - 30, r.top - 4, r.right + 30, r.bottom + 20], ends: [at(0.04), at(0.96)], front: at(0.5) }; }"""
        HIDE = r"""([ring, icon]) => { const t = [...document.querySelectorAll('nav.nav .tab[aria-current]')].find(e => e.getClientRects().length);
          const ic = t.querySelector('.tab-ic'), rg = ic.querySelector('.ring');
          rg.style.visibility = ring ? 'hidden' : ''; [...ic.children].filter(x => x !== rg).forEach(x => { x.style.visibility = icon ? 'hidden' : ''; }); }"""

        def ink(a, b_):
            return sum(abs(x - y) for x, y in zip(a, b_))
        behind = {}
        for screen, ctx, scheme in (("phone", PHONE, "light"), ("phone", PHONE, "dark"), ("desk", DESK, "light")):
            c = b.new_context(color_scheme=scheme, **dict(ctx, device_scale_factor=3))
            pg = c.new_page()
            for page in ("/", "/explore", "/search"):
                pg.goto(SITE + page)
                pg.wait_for_timeout(900)
                info = pg.evaluate(RING_AT)
                if not info:
                    behind[f"{screen} {scheme} {page}"] = None
                    continue
                l_, t_, r_, b2 = info["box"]
                clip = {"x": l_, "y": t_, "width": r_ - l_, "height": b2 - t_}
                shots = {}
                for key, hide in (("bare", [True, True]), ("icon", [True, False]), ("ring", [False, True])):
                    pg.evaluate(HIDE, hide)
                    shots[key] = Image.open(io.BytesIO(pg.screenshot(clip=clip))).convert("RGB")
                pg.evaluate(HIDE, [False, False])
                bare, icon_, ring_ = shots["bare"], shots["icon"], shots["ring"]
                W, H = bare.size
                icon_px = {(x, y) for y in range(H) for x in range(W) if ink(icon_.getpixel((x, y)), bare.getpixel((x, y))) > 40}
                ring_px = [(x, y) for y in range(H) for x in range(W) if ink(ring_.getpixel((x, y)), bare.getpixel((x, y))) > 40]
                near = sum(1 for (x, y) in ring_px if any((x + dx, y + dy) in icon_px for dx in range(-3, 4) for dy in range(-3, 4)))

                def strength(pt):
                    cx_, cy_ = (pt[0] - l_) * 3, (pt[1] - t_) * 3
                    return round(sum(ink(ring_.getpixel((x, y)), bare.getpixel((x, y)))
                                     for x in range(int(cx_) - 7, int(cx_) + 8) for y in range(int(cy_) - 7, int(cy_) + 8)
                                     if 0 <= x < W and 0 <= y < H and (x + 0.5 - cx_) ** 2 + (y + 0.5 - cy_) ** 2 <= 36) / 100, 1)
                front = strength(info["front"])
                tips = [strength(e) for e in info["ends"]]
                behind[f"{screen} {scheme} {page}"] = {"ring px": len(ring_px), "within 1px of the icon": near, "front": front,
                                                       "ends": tips, "ends/front": round(max(tips) / front, 2) if front else None}
            c.close()
        check("...and the ring's back is open where its icon stands: nothing of its paint within 1px of the icon's (the house,"
              " Blooby, the magnifier), a phone light and dark and a desk's rail, read off the paint at three times",
              len(behind) == 9 and all(v and v["ring px"] > 60 and v["within 1px of the icon"] == 0 for v in behind.values()),
              json.dumps(behind))
        check("...and its ends taper as they go behind, a pen lifting: its ink near each end at most 0.6 of its front's",
              len(behind) == 9 and all(v and v["front"] > 20 and v["ends/front"] is not None and v["ends/front"] <= 0.6
                                       for v in behind.values()), json.dumps(behind))

    # ------------------------------------------------------------------ 3
    # Signed out on a site with accounts, Make is the member's since Dec 9
    # (verify_composer 1 and 13), so the sheet with two doors is asked where
    # it still is: a site without accounts, on a server of this part's own.
    alone = None
    if part(3, "Make with two doors, on a site without accounts"):
        alone = without_accounts()
        ALONE = alone or "http://127.0.0.1:9"
        shapes = {}
        for path in ("/", "/explore"):
            try:
                with urllib.request.urlopen(ALONE + path, timeout=30) as r:
                    st, body = r.status, r.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as exc:
                st, body = exc.code, ""
            except Exception as exc:  # noqa: BLE001
                st, body = str(exc).splitlines()[0][:60], ""
            shapes[path] = {"status": st, "two doors": 'id="makeSheet"' in body, "doors": body.count('class="make-door"'),
                            "composer": 'id="composeSheet"' in body, "sign in": "/signin" in body}
        check("a site without accounts (no session handed to init_social) answers its pages, Home and the Gallery, and"
              " its Make is the sheet with two doors: no composer, no way to sign in (from #1260 to Dec 9 every page"
              " there was a 500, and nothing asked)",
              bool(alone) and all(v["status"] == 200 and v["two doors"] and v["doors"] == 2 and not v["composer"]
                                  and not v["sign in"] for v in shapes.values()), json.dumps(shapes))
        if not alone or any(v["status"] != 200 for v in shapes.values()):
            alone = None
    if alone:
        # EACH STEP FROM A PAGE OF ITS OWN, freshly loaded: a part that fails
        # (a sheet that will not close) must show red in its own row and not
        # leave the next step pressing at a page it has made inert.
        c = b.new_context(**PHONE)
        pg = c.new_page()
        pg.on("pageerror", lambda e: errs.append(f"make: {e}"))
        fresh(pg, "/", ALONE)
        frames = pg.evaluate(GLIDE, [".nav .tab-make", 900])
        opened = pg.evaluate(SHEET)
        up = glide(frames, opened["top"], 874)
        check("on a phone the bar's Make opens the sheet: a modal dialog, focus inside it, the page behind inert",
              opened["open"] and opened["role"] == "dialog" and opened["modal"] == "true" and opened["focusIn"]
              and "true" in opened["expanded"] and all(opened["inert"]) and opened["bottom"] == 874,
              json.dumps({k: opened[k] for k in ("open", "role", "modal", "focus", "expanded", "inert", "top", "bottom")}))
        pad_url, flip_url = DOORS
        doors = opened["doors"]
        check("its two doors are Skribl's own: Draw to the Pad, Flip to Flip, at url_for's own addresses",
              bool(pad_url) and doors == [["Draw", pad_url], ["Flip", flip_url]], f"doors {doors}; url_for {DOORS}")
        check("it glides up: from below the screen to where it rests, on many frames, one way, never a jump",
              up["from"] >= 873 and abs(up["to"] - opened["top"]) <= 0.5 and up["positions"] >= 8 and up["one way"]
              and up["biggest step"] <= 0.3 * up["travel"], json.dumps(up))
        frames = pg.evaluate(GLIDE, ["Escape", 900])
        shut = pg.evaluate(SHEET)
        down = glide([f for f in frames if not f[2]], 874, opened["top"])
        check("Esc closes it, gliding down the same way, and gives focus back to the bar's Make",
              shut["hidden"] and not shut["open"] and shut["focus"] == "tab tab-make" and "true" not in shut["expanded"]
              and not any(shut["inert"]) and down["positions"] >= 6 and down["one way"]
              and down["biggest step"] <= 0.35 * down["travel"], f"{json.dumps(down)}; focus {shut['focus']}")
        # Tab stays inside, both ways round: from the first door (where opening
        # puts focus) forward past Cancel back to Draw, and backward past Draw
        # to Cancel. Nothing behind the sheet takes a turn.
        fresh(pg, "/explore", ALONE)
        press(pg, ".nav .tab-make")
        pg.wait_for_timeout(600)
        FOCUSED = """() => { const a = document.activeElement, s = document.querySelector('#makeSheet .make-sheet');
          if (!a || !s.contains(a)) return a ? a.tagName : null;
          const b = a.querySelector('b'); return (b ? b.textContent : a.textContent).trim(); }"""
        ring = []
        for key in ("Tab", "Tab", "Tab", "Tab", "Shift+Tab", "Shift+Tab"):
            pg.keyboard.press(key)
            ring.append(pg.evaluate(FOCUSED))
        check("Tab stays inside it, both ways round: Flip, Cancel, Draw, Flip, then back to Draw and Cancel",
              ring == ["Flip", "Cancel", "Draw", "Flip", "Draw", "Cancel"], f"focus went {ring}")
        closers = {}
        for how in ("outside", "grip", "swipe"):
            fresh(pg, "/explore", ALONE)
            press(pg, ".nav .tab-make")
            pg.wait_for_timeout(600)
            try:
                if how == "outside":
                    pg.mouse.click(200, 120)
                elif how == "grip":
                    pg.click("#makeSheet .make-grip", timeout=3000)
                else:
                    pg.evaluate(TOUCH, [[12, 40, 90, 160, 220], 90])
            except Exception as exc:
                closers[how + " (could not)"] = str(exc).splitlines()[0][:80]
            pg.wait_for_timeout(700)
            closers[how] = pg.evaluate(SHEET)["hidden"]
        fresh(pg, "/explore", ALONE)
        press(pg, ".nav .tab-make")
        pg.wait_for_timeout(600)
        pg.evaluate(TOUCH, [[10, 16, 20], 90])
        held = pg.evaluate(SHEET)
        check("a tap outside it, a tap on its grip and a swipe down each close it; a short drag lets it glide back up",
              all(v is True for v in closers.values()) and held["open"] and held["top"] == opened["top"],
              f"closed: {closers}; after a short drag open {held['open']} at {held['top']} (rests at {opened['top']})")
        # Home's own Make a drawing, and a door picked. The sheet goes down as
        # the door opens Skribl's Pad, so the page a phone's back button brings
        # back whole has it closed. Read twice: with the door's navigation held
        # back, the sheet as the door leaves it; and through the door and back
        # in a browser that keeps pages for the back button, as a phone's does.
        # (Playwright starts its headless shell with that cache switched off,
        # and there the page came back new, and closed, whatever the door did;
        # Chromium's own build, the cache allowed, keeps it.)
        fresh(pg, "/", ALONE)
        press(pg, ".cta [data-make]")
        pg.wait_for_timeout(600)
        from_home = pg.evaluate(SHEET)
        pg.evaluate("""() => new Promise(res => {
            const hold = e => { if (e.target.closest('.make-door')) e.preventDefault(); };
            document.addEventListener('click', hold, true);
            const d = document.querySelector('#makeSheet a.make-door'); if (d) d.click();
            setTimeout(() => { document.removeEventListener('click', hold, true); res(); }, 700); })""")
        picked = pg.evaluate(SHEET)
        c.close()
        landed, back, kept = None, None, None
        try:
            kb = p.chromium.launch(channel="chromium", ignore_default_args=["--disable-back-forward-cache"])
        except Exception as exc:
            kb, landed = None, {"no Chromium build to keep pages with": str(exc).splitlines()[0][:80]}
        if kb is not None:
            kc = kb.new_context(**PHONE)
            kc.add_init_script("addEventListener('pageshow', e => { if (e.persisted) window.__kept = true; });")
            q = kc.new_page()
            q.on("pageerror", lambda e: errs.append(f"make, the kept page: {e}"))
            try:
                fresh(q, "/", ALONE)
                press(q, ".cta [data-make]")
                q.wait_for_timeout(600)
                with q.expect_navigation(timeout=30000):
                    q.click("#makeSheet a.make-door >> nth=0", timeout=5000)
                landed = q.evaluate("() => ({ at: location.pathname,"
                                    " pad: document.title === 'Skribl Pad' && !!document.getElementById('canvas') })")
                # A page the cache gives back fires no load: wait for the commit.
                q.go_back(wait_until="commit")
                q.wait_for_timeout(1200)
                back = q.evaluate(SHEET)
                kept = q.evaluate("() => !!window.__kept")
            except Exception as exc:
                landed = {"could not": str(exc).splitlines()[0][:80]}
            kb.close()
        check("Home's Make a drawing opens it too; a door picked closes it as Draw opens Skribl's Pad, and the page"
              " the back button keeps comes back with it closed",
              from_home["open"] and picked["hidden"] and bool(landed) and landed.get("at") == pad_url
              and landed.get("pad") and bool(back) and back["hidden"] and kept,
              f"from Home {from_home['open']}; a door picked, hidden {picked['hidden']}; Draw landed {landed};"
              f" back, kept by the browser {kept}, hidden {back and back['hidden']}")
        c = b.new_context(**DESK)
        pg = c.new_page()
        pg.on("pageerror", lambda e: errs.append(f"make desk: {e}"))
        fresh(pg, "/explore", ALONE)
        press(pg, ".nav .tab-make")
        pg.wait_for_timeout(600)
        desk = pg.evaluate(SHEET)
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(600)
        desk_shut = pg.evaluate(SHEET)
        mid = (desk["left"] + desk["right"]) / 2, (desk["top"] + desk["bottom"]) / 2
        check("on a desk the rail's Make opens the same choice, a card in the middle of the screen, and Esc closes it",
              desk["open"] and desk["focusIn"] and desk["doors"] == doors and abs(mid[0] - 640) <= 2
              and abs(mid[1] - 430) <= 2 and desk_shut["hidden"] and desk_shut["focus"] == "tab tab-make",
              f"open {desk['open']}, centre {mid}, doors {desk['doors']}; after Esc hidden {desk_shut['hidden']}, focus {desk_shut['focus']}")
        flip_door = dict(desk["doors"]).get("Flip") or "/nowhere"
        flip_page = pg.request.get(alone + flip_door)
        flip_title = re.search(r"<title>([^<]*)", flip_page.text()) if flip_page.ok else None
        check("Flip's door opens Skribl's Flip", bool(flip_title) and flip_title.group(1).strip() == "Skribl · Flip",
              f"{flip_door} -> {flip_page.status}, titled {flip_title.group(1) if flip_title else None!r}")
        c.close()
        c = b.new_context(reduced_motion="reduce", **PHONE)
        pg = c.new_page()
        fresh(pg, "/", ALONE)
        frames = pg.evaluate(GLIDE, [".nav .tab-make", 700])
        still = pg.evaluate(SHEET)
        gone = pg.evaluate(GLIDE, ["Escape", 700])
        # Read on every frame, opening AND closing: where it is while it can
        # be seen at all, and how its opacity goes (a fade has many steps).
        # Opening alone could not fail: with only opacity transitioned, the
        # sheet stands where it rests from the first frame either way; it is
        # on the way out that it would drop off the bottom in one frame.
        seen_up = sorted({f[0] for f in frames})
        seen_down = [f for f in gone if not f[2] and f[1] > 0.02]
        tops_down = sorted({f[0] for f in seen_down})
        fades = (len({round(f[1], 2) for f in frames}), len({round(f[1], 2) for f in seen_down}))
        check("under Reduce Motion it does not move: it fades in where it rests, and fades out there, every frame",
              still["open"] and len(seen_up) == 1 and abs(seen_up[0] - still["top"]) <= 0.5 and frames[-1][1] >= 0.99
              and tops_down == seen_up and min(fades) >= 3,
              f"opening, its tops {seen_up[:4]}; closing, its tops while seen {tops_down[:4]}; rests at {still['top']};"
              f" opacities in the fades {fades}")
        c.close()

        # SIDE BY SIDE, AS EQUALS (the owner's "all yes" on mock C after v330):
        # Draw and Flip the same size on one line, each still saying what it
        # makes. THE NIB WITH THE WORDS BESIDE (the owner, Dec 12: "why doesn't
        # it say flip or draw next to the icon? It looks like there's room",
        # then "Yes, the nib with the words beside"): each name beside its
        # tile, on the tile's middle, the line under both; Draw's icon the
        # Pad's own nib (verify_icons THE NIB holds the drawing) in the page's
        # ink on the tint, Flip's the book. Drawn in once as the sheet rises,
        # read every frame from the bar's Make: the line draws toward the tip
        # and the nib rides at its head, as a pen draws; still under Reduce
        # Motion.
        MAKE_PEN = """(ms) => new Promise(res => { const out = [], t0 = performance.now();
          document.querySelector('.nav .tab-make').click();
          (function f() { const d = document.querySelector('#makeSheet .make-door'), l = d && d.querySelector('.nib-line'), g = d && d.querySelector('.nib-pen');
            if (l && g) { const m = new DOMMatrixReadOnly(getComputedStyle(g).transform === 'none' ? undefined : getComputedStyle(g).transform);
              out.push([parseFloat(getComputedStyle(l).strokeDashoffset) || 0, m.e]); } else out.push(null);
            if (performance.now() - t0 < ms) requestAnimationFrame(f); else res(out); })(); })"""
        MAKE_LOOK = """() => { const rgba = s => { const m = (s.match(/[\\d.]+/g) || []).map(Number); return m.length >= 3 ? [m[0], m[1], m[2], m.length > 3 ? m[3] : 1] : null; };
          const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                             return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
          const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
          const probe = document.createElement('span'); probe.style.color = 'var(--ink)'; document.body.appendChild(probe);
          const page = getComputedStyle(probe).color; probe.remove();
          return [...document.querySelectorAll('#makeSheet .make-door')].map(d => { const r = d.getBoundingClientRect();
            const t = d.querySelector('.make-ic'), svg = t && t.querySelector('svg'), said = d.querySelector('.make-words > span'), b = d.querySelector('b');
            const tr = t.getBoundingClientRect(), br = b.getBoundingClientRect(), sr = said.getBoundingClientRect();
            const tile = rgba(getComputedStyle(t).backgroundColor), row = rgba(getComputedStyle(d).backgroundColor), ink = rgba(getComputedStyle(svg).color);
            const ground = [0, 1, 2].map(k => tile[k] * tile[3] + row[k] * (1 - tile[3]));
            return { name: b.textContent, x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height),
                     kind: svg.getAttribute('class'), ink: getComputedStyle(svg).color, page, k: Math.round(ratio(ink, ground) * 100) / 100,
                     beside: Math.round(((br.top + br.bottom) / 2 - (tr.top + tr.bottom) / 2) * 10) / 10, gap: Math.round(br.left - tr.right),
                     under: Math.round(sr.top - tr.bottom), said: said && said.getClientRects().length ? said.textContent.trim() : '' }; }); }"""
        look, ride = {}, []
        for scheme in ("light", "dark"):
            for screen, opts in (("phone", PHONE), ("desk", DESK)):
                c2 = b.new_context(color_scheme=scheme, **opts)
                p2 = c2.new_page()
                p2.on("pageerror", lambda e: errs.append(f"make, side by side: {e}"))
                fresh(p2, "/", ALONE)
                if (scheme, screen) == ("light", "phone"):
                    ride = [o for o in p2.evaluate(MAKE_PEN, 1400) if o is not None]
                else:
                    press(p2, ".nav .tab-make")
                    p2.wait_for_timeout(900)
                look[(scheme, screen)] = p2.evaluate(MAKE_LOOK)
                c2.close()
        c3 = b.new_context(reduced_motion="reduce", **PHONE)
        p3 = c3.new_page()
        fresh(p3, "/", ALONE)
        stilled = [o for o in p3.evaluate(MAKE_PEN, 900) if o is not None]
        c3.close()
        bad = []
        for (scheme, screen), ds in look.items():
            dr, fl = (ds + [{}, {}])[:2]
            if [d.get("name") for d in ds] != ["Draw", "Flip"]:
                bad.append(f"{scheme} {screen}: doors {[d.get('name') for d in ds]}")
                continue
            if not (abs(dr["y"] - fl["y"]) <= 1 and dr["x"] < fl["x"] and abs(dr["w"] - fl["w"]) <= 1 and abs(dr["h"] - fl["h"]) <= 1
                    and min(dr["w"], dr["h"]) >= 44):
                bad.append(f"{scheme} {screen}: not side by side as equals {[(d['x'], d['y'], d['w'], d['h']) for d in ds]}")
            for d, kind in ((dr, "nib-ic"), (fl, "book-ic")):
                if not (d["kind"] == kind and d["ink"] == d["page"] and d["k"] >= 4.5 and d["said"]
                        and abs(d["beside"]) <= 1 and d["gap"] >= 8 and d["under"] >= 0):
                    bad.append(f"{scheme} {screen} {d['name']}: {d['kind']}, ink {d['ink']} (the page's {d['page']}), {d['k']}:1,"
                               f" its name {d['beside']}px off the tile's middle, {d['gap']}px right of it, its line {d['under']}px under it,"
                               f" says {d['said']!r}")
        offs = [o[0] for o in ride]
        steps = [z - a for a, z in zip(offs, offs[1:])]
        rides = [round(tx + 17 * off, 2) for off, tx in ride]
        check("Make's two doors sit side by side as equals (one line, the same size), each still saying what it makes; each"
              " name beside its tile on the tile's middle, its line under both (the owner's \"Yes, the nib with the words"
              " beside\"); Draw's icon the Pad's nib and Flip's the book, in the page's ink on the tint, 4.5:1 or more; Draw"
              " draws itself once as the sheet rises (read every frame), its line toward the tip with the nib riding at its"
              " head, and is there at once under Reduce Motion: light and dark, phone and desk",
              len(look) == 4 and not bad and bool(offs) and offs[0] >= 0.9 and offs[-1] <= 0.001
              and all(s_ <= 1e-6 for s_ in steps) and len({round(o, 3) for o in offs}) >= 8
              and ride[0][1] <= -15 and abs(ride[-1][1]) <= 0.01 and max(abs(r_) for r_ in rides) <= 0.6
              and bool(stilled) and all(o[0] <= 0.001 and abs(o[1]) <= 0.01 for o in stilled),
              f"wrong: {bad[:4]}; drawn in {[round(o, 2) for o in offs[:3]]}..{[round(o, 2) for o in offs[-2:]]} on"
              f" {len({round(o, 3) for o in offs})} values; the nib {[round(o[1], 1) for o in ride[:3]]}..{[round(o[1], 1) for o in ride[-2:]]},"
              f" off its line's head by at most {max((abs(r_) for r_ in rides), default=None)}; under Reduce Motion"
              f" {sorted({(round(o[0], 3), round(o[1], 2)) for o in stilled})[:3]}")

    # ------------------------------------------------------------------ 4
    if part(4, "the first visit: Blooby draws his card, the Gallery's newest under it"):
        newest = post_public(TAG + " the newest", "Posted by verify_social, to be first under Blooby.")
        c = b.new_context(**PHONE)
        pg, trace, label, shown = first_visit(c)
        pg.on("pageerror", lambda e: errs.append(f"first visit: {e}"))
        moving = [t for t in trace if t and t["state"] == "playing"]
        check("Blooby's card starts by itself in Skribl's own player: a Flip, playing from the first read on,"
              " its clock running, shown, and named for what a tap does (Pause)",
              bool(trace) and len(moving) == len(trace) and moving[0]["kind"] == "flip"
              and moving[-1]["at"] - moving[0]["at"] >= 2500 and shown and (label or "").startswith("Pause"),
              f"{len(moving)} of {len(trace)} reads playing; clock {moving[0]['at'] if moving else None} ->"
              f" {moving[-1]['at'] if moving else None} ms; shown {shown}; named {label!r}")
        # IT STARTS WHERE BLOOBY BEGINS (the owner's A, Dec 11): the Flip's first
        # page is the card's frame, eight seconds of it, so the card starts
        # drawn, at his first page's start on the player's own clock (read here
        # as the player reads it: lib/holdtiming.js plan, from the same payload),
        # and his purple comes in from there.
        begins = pg.evaluate("""async () => { const r = await fetch(document.querySelector('[data-hello]').dataset.hello);
            const p = await r.json(); const P = SkriblHold.plan(p.frames, p.fps || 12, p.loop);
            return P.starts[P.slots.indexOf(1)]; }""")
        first = next((t for t in trace if t), None)
        most = max((t["blooby"] for t in trace if t), default=0)
        check("it starts where Blooby begins (the owner's A): its first read on the clock at his first page's start,"
              " the card's frame already whole, and his purple coming in from there",
              bool(first) and isinstance(begins, (int, float)) and begins > 1000
              and begins <= first["at"] < begins + 1500
              and first["ink"] >= 0.97 * max((t["ink"] for t in trace if t), default=1)
              and most >= 3 * max(1, first["blooby"]),
              json.dumps({"his first page starts at": begins, "first read": first, "his purple at most": most}))
        # The drawing coming in, PHOTOGRAPHED, from the start of its replay
        # (put back there and played on: how soon after arriving the first
        # read happens depends on the machine; the replay's start does not).
        # At a quarter of its speed, the player's own slowest, and for four
        # seconds of the clock however long each picture takes: the card's
        # coloured strokes come in between a quarter and half a second of its
        # replay at 1x, and a slower machine takes longer over each picture,
        # so a fixed count of pictures could all fall before them.
        playing_max = max((t["ink"] for t in trace if t), default=0)
        inks = []
        if Image is not None and trace:
            pg.evaluate("() => { const p = document.getElementById('helloCard')._skriblInline; p.seek(0); p.setRate(0.25); p.play(); }")
            until = time.time() + 4.0
            while time.time() < until and len(inks) < 40:
                inks.append(painted_ink(pg.locator("#helloCard").screenshot()))
                pg.wait_for_timeout(60)
        rises = sum(1 for a, z in zip(inks, inks[1:]) if z > a)
        check("...and its ink appears over time, as painted: from its start the card comes in, picture after picture",
              len(inks) >= 6 and inks[0] < 0.1 * max(inks) and max(inks) > 4000 and rises >= 2,
              f"ink painted {inks}; rose on {rises} pictures" if inks
              else ("Pillow is not here (harness/requirements.txt)" if Image is None else "no card in the player to watch"))
        # UNDER IT, FRESH FROM EVERYONE (the owner's B, Nov 14): the Gallery of
        # everyone's newest, every skribl the site's people shared (since the
        # owner's "Yes, your picks", Nov 14), where Skribl's own Gallery section
        # was (every public skribl, anybody's). This suite shares nothing as
        # one of the site's people, and the drawing it just posted through
        # Skribl's own API signed out is nobody's on the site: so the Gallery's
        # own words for nothing there yet, and the drawing nowhere on the page.
        pg.wait_for_timeout(600)
        under = pg.evaluate("""(id) => { const h = document.querySelector('main .sec'), f = document.querySelector('main .fresh');
            const none = f && f.querySelector('.feed-none');
            return { heading: h ? h.textContent.trim() : null, fresh: !!(f && h && f.contains(h)),
                     below: !!(f && document.querySelector('.hello') && (document.querySelector('.hello').compareDocumentPosition(f) & Node.DOCUMENT_POSITION_FOLLOWING)),
                     tiles: f ? f.querySelectorAll('.gal-tile').length : null, none: none ? none.textContent.trim() : null,
                     link: !!document.querySelector('.fresh-more'), drawing: document.documentElement.innerHTML.includes(id),
                     skribls: !!document.getElementById('skriblGallery') || document.querySelectorAll('[data-skribl-gallery]').length > 0
                              || [...document.querySelectorAll('link[rel=stylesheet]')].some(l => /gallerysection[.]css/.test(l.href)) }; }""", newest)
        check("under it, \"Fresh from everyone\": the Gallery of everyone's newest, every skribl the site's people shared,"
              " so the drawing just posted signed out through Skribl's own API (nobody's on the site) is not there; none"
              " of Skribl's own Gallery section; with nothing shared yet, the Gallery's own words and no way to an"
              " empty Gallery",
              bool(newest) and under["heading"] == "Fresh from everyone" and under["fresh"] and under["below"]
              and not under["skribls"] and not under["drawing"] and under["tiles"] == 0 and not under["link"]
              and under["none"] == "No art here yet. Post a drawing as art, and it shows up here.", json.dumps(under))
        c.close()
        c = b.new_context(reduced_motion="reduce", **PHONE)
        pg = c.new_page()
        pg.goto(SITE + "/", wait_until="domcontentloaded")
        try:
            pg.wait_for_function("() => { const e = document.getElementById('helloCard'); return !!(e && e._skriblInline && e._skriblInline.state().loaded); }",
                                 timeout=30000)
        except Exception:
            pass                           # INK reads null, and the row says so
        pg.wait_for_timeout(500)
        rest = [pg.evaluate(INK)]
        pics = [painted_ink(pg.locator("#helloCard").screenshot())] if Image is not None else []
        pg.wait_for_timeout(1500)
        rest.append(pg.evaluate(INK))
        if Image is not None:
            pics.append(painted_ink(pg.locator("#helloCard").screenshot()))
        check("under Reduce Motion it does not start: it rests, finished, the card with Blooby on it,"
              " painted and still",
              all(r and r["state"] == "idle" and r["at"] == 0 for r in rest) and rest[0]["ink"] == rest[1]["ink"]
              and rest[0]["ink"] >= 0.98 * playing_max and len(pics) == 2 and pics[0] == pics[1] and pics[0] > 4000,
              f"{rest}; the playing card's most ink {playing_max}; painted {pics}")
        c.close()

        # THE FLOURISH UNDER "DRAW THEMSELVES" IS THE TONGUE (the owner's pick, Dec 23: "A"; the owner's traced
        # flourish from Nov 29, the pen's line before that): a brush stroke drawn once through the real Pad and kept
        # as recorded (harness/tools/flourish_pad.json). As wide as the phrase and a little over, centred under it,
        # just below its foot, clipped to its own shape and painted along it (asked of elementFromPoint, the
        # flourish let take the point for the asking), clear of what follows, drawing itself at the pen's own pace
        # after the page's own fade; phone and desk. Thin where it starts and full at its round tip, off the paint.
        # Its shape the Pad's own ink: the recording painted by the Pad's own drawLine, laid over the mark. And
        # its drawing is what harness/tools/make_flourish.py writes from that recording.
        TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools", "make_flourish.py")
        facts = json.loads(subprocess.run([sys.executable, TOOL, "--facts"], capture_output=True, text=True).stdout or "{}")
        hand = facts.get("hand") or {}
        FL = r"""() => { const h = document.querySelector('.hello-title .hand'), f = h && h.querySelector('svg.flourish.is-hand');
          if (!f) return null; const p = f.querySelector('.flourish-pen'), r = f.getBoundingClientRect();
          const hr = (h.querySelector('.hand-words') || h).getBoundingClientRect();     // the phrase's own words
          const L = p.getTotalLength(), m = p.getScreenCTM(); let hits = 0;
          f.style.pointerEvents = p.style.pointerEvents = 'visiblePainted';
          for (const k of [0.2, 0.5, 0.8]) { const q = p.getPointAtLength(L * k);
            if (document.elementFromPoint(m.a * q.x + m.c * q.y + m.e, m.b * q.x + m.d * q.y + m.f) === p) hits++; }
          f.style.pointerEvents = p.style.pointerEvents = '';
          const t = document.querySelector('.hello-title'), next = t.nextElementSibling, a = p.getAnimations()[0];
          return { dx: Math.round(((r.left + r.width / 2) - (hr.left + hr.width / 2)) * 10) / 10, wide: Math.round(r.width / hr.width * 1000) / 1000,
                   below: Math.round((r.top - hr.bottom) * 10) / 10, clipped: !!p.getAttribute('clip-path'), hits: hits,
                   room: next ? Math.round((next.getBoundingClientRect().top - r.bottom) * 10) / 10 : null,
                   anim: a ? { ms: a.effect.getTiming().duration, delay: a.effect.getTiming().delay, ease: getComputedStyle(p).animationTimingFunction } : null,
                   lines: document.querySelectorAll('.hello-title .pen-line').length, box: [r.left, r.top, r.width, r.height], words: hr.width,
                   cut: f.querySelector('clipPath path').getAttribute('d'), page: document.documentElement.scrollWidth - innerWidth }; }"""
        fl, paint = {}, {}
        for screen, ctx in (("phone", PHONE), ("desk", DESK)):
            c = b.new_context(**{**ctx, "device_scale_factor": 3})
            pg = c.new_page()
            pg.goto(SITE + "/")
            pg.wait_for_timeout(1900)                   # its second of drawing, and the page's fade before it
            fl[screen] = v = pg.evaluate(FL)
            if v:
                # Off the paint: how thick the ink is where it starts, a third and two thirds of the way along and
                # at nine tenths, and whether its tip is round (a column of ink a third of its thickness from the
                # very end is still most of it).
                x, y, w, h = v["box"]
                from PIL import Image as _Image
                im = _Image.open(io.BytesIO(pg.screenshot(clip={"x": x - 2, "y": y - 2, "width": w + 4, "height": h + 4}))).convert("RGB")
                ground = im.getpixel((2, im.height - 2))

                def thick(frac):
                    cx = int((2 + w * frac) * 3)
                    return sum(1 for j in range(im.height) if max(abs(im.getpixel((cx, j))[k] - ground[k]) for k in range(3)) > 40) / 3.0
                # The mark is as big as its phrase, and a wider face makes a wider phrase (CI's draws these words
                # about 15% wider than this box's): what the recording gave is said at the phrase's own size.
                grow = v["words"] / 250.0
                paint[screen] = {"start": round(thick(0.03), 1), "third": round(thick(0.33), 1), "two": round(thick(0.66), 1),
                                 "tip": round(thick(0.90), 1), "end": round(thick(1.0 - (hand.get("wide", 8) * grow / 3.0) / w), 1),
                                 "grow": round(grow, 3)}
            c.close()
        check("the welcome's \"draw themselves\" carries the tongue, not a line: centred under the phrase (within 1px), as wide"
              " as the phrase and the stroke's own bit over, 1 to 6px below its foot, clipped to its own shape and painted"
              " along it, clear of what follows and no wider than the page, drawing itself at the pen's own pace (its"
              " second, the recording's easing) after the page's own fade (phone and desk)",
              bool(hand) and len(fl) == 2
              and all(v and abs(v["dx"]) <= 1 and abs(v["wide"] - hand["of_phrase"]) <= 0.02 and 1 <= v["below"] <= 6
                      and v["clipped"] and v["hits"] >= 2 and (v["room"] is None or v["room"] >= 0) and v["page"] <= 0
                      and v["anim"] and abs(v["anim"]["ms"] - hand["ms"]) <= 50 and v["anim"]["delay"] >= 100
                      and v["anim"]["ease"] == hand["easing"] and v["lines"] == 0 for v in fl.values()),
              json.dumps({k: {q: w for q, w in v.items() if q not in ("cut", "box", "words")} for k, v in fl.items() if v})
              + f"; the stroke: {hand.get('of_phrase')} of the phrase, {hand.get('ms')} ms, {hand.get('easing')}")
        check("...a tongue, off the paint: thin where it starts and fattening all the way to its tip (where it starts"
              " at most six tenths as thick as nine tenths along, a third and two thirds along each thicker than the last, each"
              " end what the recording gave it), its end round",
              bool(hand) and len(paint) == 2
              and all(p_["start"] <= 0.6 * p_["tip"] and p_["start"] < p_["third"] < p_["two"] < p_["tip"]
                      and hand["thin"] * p_["grow"] * 0.8 <= p_["start"] <= hand["thin"] * p_["grow"] * 1.5
                      and hand["wide"] * p_["grow"] * 0.8 <= p_["tip"] <= hand["wide"] * p_["grow"] * 1.05
                      and p_["end"] >= 0.5 * p_["tip"] for p_ in paint.values()),
              f"{paint}; the recording: {hand.get('thin')}px at its thinnest, {hand.get('wide')} at its widest")

        # ITS SHAPE IS THE PAD'S OWN INK, both strokes: each recording painted by the Pad's own drawLine on the Pad's
        # own canvas, and the mark's outline (the partial's clip, back in the canvas's units) laid over it.
        partial = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "social", "templates", "social",
                                    "_flourish.html"), encoding="utf-8").read()
        cuts = dict(re.findall(r'<clipPath id="flourish-cut-(tab|hand)"><path d="([^"]+)"', partial))
        strokes_ = json.load(open(os.path.join(os.path.dirname(TOOL), "flourish_pad.json"), encoding="utf-8"))
        c = b.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=3)
        pg = c.new_page()
        pg.goto(BASE + "/skribl-pad")
        pg.wait_for_function("() => typeof drawLine === 'function' && typeof getCanvasLogicalSize === 'function' && !!window.SkriblCanvasSizes", timeout=20000)
        pg.evaluate("""() => { if (window.SkriblHints) window.SkriblHints.hide();
            const t = window.SkriblCanvasSizes, id = t.SIZES.find(s => s.label === '4:3').id;
            const b = document.querySelector(`#canvasSeg button[data-size='${id}']`); if (b) b.click(); }""")
        pg.wait_for_timeout(500)
        same = {}
        for name in ("hand", "tab"):
            same[name] = pg.evaluate("""([pts, cut, at]) => {
              const c = document.getElementById('canvas'), g = c.getContext('2d'), lg = getCanvasLogicalSize(), s = c.width / lg.width;
              g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height); g.restore();
              for (let i = 1; i < pts.length; i++) drawLine(pts[i - 1][0], pts[i - 1][1], pts[i][0], pts[i][1], '#000000', pts[i][3], false, null);
              const pad = g.getImageData(0, 0, c.width, c.height).data;
              const o = document.createElement('canvas'); o.width = c.width; o.height = c.height;
              const og = o.getContext('2d'), [k, ox, oy] = at;
              og.setTransform(s / k, 0, 0, s / k, -ox / k * s, -oy / k * s);
              og.fill(new Path2D(cut));
              const mark = og.getImageData(0, 0, c.width, c.height).data;
              let both = 0, either = 0, ink = 0;
              for (let i = 3; i < pad.length; i += 4) { const a = pad[i] > 127, m = mark[i] > 127; if (a) ink++; if (a && m) both++; if (a || m) either++; }
              g.save(); g.setTransform(1, 0, 0, 1, 0, 0); g.clearRect(0, 0, c.width, c.height); g.restore();
              return { ink, shared: either ? Math.round(both / either * 1000) / 1000 : 0, logical: [Math.round(lg.width), Math.round(lg.height)] }; }""",
                                    [strokes_[name]["points"], cuts.get(name, ""), (facts.get(name) or {}).get("on_canvas", [1, 0, 0])])
        c.close()
        check("...and its shape is the Pad's own ink, the headline's stroke and the tab's: each recording painted by the Pad's"
              " own drawLine, and the mark laid over it, share 96% and more of their ink",
              all(same[n]["ink"] > 2000 and same[n]["shared"] >= 0.96 and same[n]["logical"] == strokes_["canvas"] for n in same),
              f"{same}")
        made = subprocess.run([sys.executable, TOOL, "--check"], capture_output=True, text=True)
        check("...and the flourish's drawing (_flourish.html) is what harness/tools/make_flourish.py writes from the recording",
              made.returncode == 0, (made.stdout + made.stderr).strip()[:300])

    # ------------------------------------------------------------------ 5
    # EXPLORE IS THE GALLERY OF EVERYONE (the map's step 3; the Gallery mock's
    # B, "Your picks are great"): the site lists it itself, from its own
    # posts, so Skribl's Gallery section is no longer on it. Signed out, as
    # Home signed out, there is no Following | Everyone; New | Hot and the
    # search box are under the head as Skribl's gallery had them. Its tiles,
    # their order and a tap on one are verify_socialposts' (section 13).
    if part(5, "Explore is the Gallery of everyone: the site's own page, its head, New | Hot and the search box"):
        c = b.new_context(**PHONE)
        pg = c.new_page()
        pg.on("pageerror", lambda e: errs.append(f"explore: {e}"))
        # THE TAB, THERE AND BACK (the owner's naming brief, Dec 16): from Home,
        # Look around to the Gallery and the browser's Back, read off the tab
        # as each page lands (social/brand.py makes both).
        pg.goto(SITE + "/")
        pg.wait_for_timeout(400)
        tab_home = pg.title()
        try:
            with pg.expect_navigation(timeout=15000):
                pg.click(".hello .cta a.btn[href$='/explore']")
            tab_gallery = pg.title()
            pg.go_back(wait_until="load")
            tab_back = pg.title()
        except Exception as exc:  # noqa: BLE001 -- a page that is not there is a red row below
            tab_gallery = tab_back = f"({type(exc).__name__})"
        check("the tab, there and back: Home says \"Blooby \u2014 Draw, Animate & Share\", Look around to the Gallery says"
              " \"Gallery \u2014 Blooby\", and the browser's Back says Home's again (social/brand.py)",
              [tab_home, tab_gallery, tab_back] == ["Blooby \u2014 Draw, Animate & Share", "Gallery \u2014 Blooby",
                                                    "Blooby \u2014 Draw, Animate & Share"],
              f"{tab_home!r} -> {tab_gallery!r} -> {tab_back!r}")
        pg.goto(SITE + "/explore")
        pg.wait_for_timeout(600)
        sec = pg.evaluate("""() => { const q = document.querySelector('[data-gal-q]'), r = q && q.getBoundingClientRect();
            const pick = document.querySelector('[data-gal-pick]');
            return { title: document.title, head: (document.querySelector('.page-title') || {}).textContent,
                     sub: (document.querySelector('.page-sub') || {}).textContent,
                     skribls: !!document.getElementById('skriblGallery') || !!document.querySelector('[data-skribl-gallery]')
                              || [...document.querySelectorAll('link[rel=stylesheet]')].some(l => /gallerysection[.]css/.test(l.href)),
                     following: !!document.querySelector('[data-gal-pick] [data-pick="following"]'),
                     picks: pick ? [...pick.querySelectorAll('button')].map(b => [b.textContent.trim(), b.getAttribute('aria-pressed'), b.title]) : null,
                     box: q ? [q.type, q.getAttribute('aria-label'), q.placeholder, parseFloat(getComputedStyle(q).fontSize), Math.round(r.height)] : null,
                     grid: !!document.querySelector('[data-gal-grid]') }; }""")
        check("Explore is the Gallery of everyone, the site's own page: its head says Gallery and \"Everyone's art."
              " Tap one to watch it come alive.\" (art since Dec 8; the owner's yes to the four small fixes, Dec 11); signed out, the one slider without Following (as Home"
              " has none): Everyone | Hot | Moving, Everyone pressed, each with its tip; and the search box, saying it finds"
              " people and drawings (\"Search people and drawings\", to the eye and to a screen reader alike, since"
              " finding people), 16px or more, 44px tall; and nothing of Skribl's Gallery section on it",
              sec["title"] == "Gallery \u2014 Blooby" and sec["head"] == "Gallery"
              and sec["sub"] == "Everyone’s art. Tap one to watch it come alive."
              and not sec["skribls"] and not sec["following"] and sec["grid"]
              and sec["picks"] == [["Everyone", "true", "Newest first"], ["Hot", "false", "Most played in the last seven days"],
                                   ["Moving", "false", "Drawn back on most in the last seven days"]]
              and bool(sec["box"]) and sec["box"][:3] == ["search", "Search people and drawings", "Search people and drawings"]
              and sec["box"][3] >= 16 and sec["box"][4] >= 44, json.dumps(sec))
        # THE BOX HAS ROOM FOR ITS WORDS (the walkthrough's mocks, choice 10, the
        # owner's "all yes", Nov 19): it shared New | Hot's line, and on a phone
        # its words ended at "drawir". Now the pill has a line and the box the
        # next one, whole. The words are measured in the box's own font against
        # the room inside its padding.
        room = pg.evaluate(GAL_ROOM)
        check("on a phone the search box sits under the one slider on a line of its own, as wide as the column, with room for"
              " all of \"Search people and drawings\"; nothing makes the page scroll sideways",
              room["fits"] and room["under"] and room["whole"] and not room["pageScrolls"], json.dumps(room))
        c.close()

    # ------------------------------------------------------------------ 6
    if part(6, "every word of the site's own reads at 4.5:1"):
        looks = {}
        for screen, ctx in (("phone", PHONE), ("desk", DESK)):
            for scheme in ("light", "dark"):
                c = b.new_context(color_scheme=scheme, reduced_motion="reduce", **ctx)
                pg = c.new_page()
                pg.goto(SITE + "/")
                pg.wait_for_timeout(700)
                looks[(screen, scheme, "home")] = pg.evaluate(READ)
                pg.click(".nav .tab-make")
                pg.wait_for_timeout(500)
                looks[(screen, scheme, "make")] = pg.evaluate(READ)
                pg.keyboard.press("Escape")
                pg.goto(SITE + "/explore")
                pg.wait_for_timeout(700)
                looks[(screen, scheme, "explore")] = pg.evaluate(READ)
                c.close()
        grounds = {k: v["page"] for k, v in looks.items() if k[2] == "home"}
        check("the site follows the device: a dark page on a dark screen, a light one on a light screen",
              all((v < 0.05) if k[1] == "dark" else (v > 0.9) for k, v in grounds.items()),
              "; ".join(f"{k[0]} {k[1]} {v}" for k, v in grounds.items()))
        low = [f"{k[0]} {k[1]} {k[2]}: {x}" for k, v in looks.items() for x in v["low"]]
        reads = sum(len(v["read"]) for v in looks.values())
        lowest = min((float(x.rsplit(" ", 1)[1]), f"{k[0]} {k[1]} {k[2]} {x}") for k, v in looks.items() for x in v["read"]) \
            if reads else (0, "nothing read")
        made = {f"{k[0]} {k[1]}": [w for w in ("Cancel", "Post", "Draw", "Flip")
                                    if not any(r.startswith(w + " ") for r in v["read"])]
                for k, v in looks.items() if k[2] == "make"}
        check("every word of the site's own reads at 4.5:1 or more on what is painted behind it: phone and desk,"
              " light and dark, Home, Explore and Make (the member's, signed out too since Dec 9: its Cancel, Post,"
              " Draw and Flip read on every screen)", reads >= 60 and not low and not any(made.values()),
              f"{reads} read, the lowest {lowest[1]}; under 4.5: {low[:4]}; Make's words not read: {made}")

    # ------------------------------------------------------------------ 7
    if part(7, "no page errors, no CSP errors"):
        WATCH = "document.addEventListener('securitypolicyviolation', e => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));"
        noted = []
        for screen, ctx in (("phone", PHONE), ("desk", DESK)):
            c = b.new_context(**ctx)
            c.add_init_script(WATCH)
            pg = c.new_page()
            pg.on("pageerror", lambda e, s=screen: noted.append(f"{s} pageerror: {e}"))
            pg.on("console", lambda m, s=screen: noted.append(f"{s} console {m.type}: {m.text[:160]}")
                  if m.type in ("error", "warning") else None)
            for path in ("/", "/explore"):
                pg.goto(SITE + path)
                pg.wait_for_timeout(1500)
                pg.click(".nav .tab-make")
                pg.wait_for_timeout(500)
                pg.keyboard.press("Escape")
                pg.wait_for_timeout(500)
                v = pg.evaluate("() => window.__csp || []")
                noted += [f"{screen} {path} violation: {x}" for x in v]
            # Make's Draw: Skribl's Pad rising over the page in a frame of its
            # own, and closed (the member's Make, signed out too since Dec 9;
            # through a door into the Pad's own page and back until then): the
            # way between the site and Skribl's own pages is the site's too.
            press(pg, ".nav .tab-make")
            pg.wait_for_timeout(600)
            try:
                press(pg, '#composeSheet [data-compose-open="pad"]')
                over = None
                for _ in range(150):
                    fr = next((f for f in pg.frames if "compose=1" in (f.url or "")), None)
                    if fr:
                        try:
                            fr.wait_for_function("() => !!(window.__skriblBoot && window.__skriblBoot.pad)", timeout=1000)
                            over = fr
                            break
                        except Exception:  # noqa: BLE001
                            pass
                    pg.wait_for_timeout(200)
                if over is None:
                    noted.append(f"{screen} Make's Draw did not bring Skribl's Pad up over the page")
                else:
                    pg.wait_for_timeout(800)
                    noted += [f"{screen} the Pad over Make, violation: {x}" for x in over.evaluate("() => window.__csp || []")]
                    over.click("#composeCloseBtn", timeout=5000)
                    pg.wait_for_timeout(900)
            except Exception as exc:  # noqa: BLE001
                noted.append(f"{screen} could not open the Pad from Make and close it: {str(exc).splitlines()[0][:100]}")
            noted += [f"{screen} after the Pad, violation: {x}" for x in pg.evaluate("() => window.__csp || []")]
            heads = pg.request.get(SITE + "/").headers
            c.close()
        check("no page errors, no console errors and no CSP violations on the site's pages, phone and desk,"
              " the first visit playing, Make opened, and its Draw bringing Skribl's Pad up over the page and closing it",
              not noted, "; ".join(noted[:3]))
        # ONE INLINE SCRIPT, SKRIBL'S THEME BOOT (Settings, after v330): it must
        # run in <head> before the first paint, so the site's policy allows it
        # by the page's own nonce, new on every response, and nothing else
        # inline: never 'unsafe-inline'. The boot is the same as the Pad's
        # (one partial), and it is the page's only inline script.
        def _got(path):
            with urllib.request.urlopen(SITE + path, timeout=20) as r:
                return r.headers.get("Content-Security-Policy", ""), r.read().decode("utf-8", "replace")
        (pol, body), (pol2, _) = _got("/"), _got("/")
        with urllib.request.urlopen(BASE + "/", timeout=20) as r:
            pad_page = r.read().decode("utf-8", "replace")
        src = pol.split("script-src", 1)[1].split(";", 1)[0] if "script-src" in pol else ""
        nonces = re.findall(r"'nonce-([^']+)'", src)
        inline = re.findall(r"<script(?![^>]*\bsrc=)([^>]*)>(.*?)</script>", body, re.S)
        pad_boot = [s for s in re.findall(r"<script nonce=\"[^\"]*\">(.*?)</script>", pad_page, re.S) if "skribl_theme_v1" in s]
        check("the site's pages allow one inline script, Skribl's theme boot: script-src 'self' and the page's own"
              " nonce, new on every response, never 'unsafe-inline'; the boot, the same as the Pad's, is the page's"
              " only inline script and carries that nonce",
              src.split()[:1] == ["'self'"] and "unsafe-inline" not in src and len(nonces) == 1 and len(src.split()) == 2
              and nonces[0] not in pol2 and len(inline) == 1 and f'nonce="{nonces[0]}"' in inline[0][0]
              and bool(pad_boot) and inline[0][1] == pad_boot[0],
              f"script-src {src.strip()!r}; the next response's {pol2.split('script-src', 1)[-1].split(';', 1)[0].strip()!r};"
              f" {len(inline)} inline script(s), the first {(inline[0][0] if inline else '')!r}, the Pad's boot the same:"
              f" {bool(inline) and bool(pad_boot) and inline[0][1] == pad_boot[0]}")

    # ------------------------------------------------------------------ 8
    if part(8, "the layers: Skribl never imports the site, the site reaches only Skribl's public seams"):
        def imports(path):
            tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
            out = []
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    out += [(a.name, None) for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
                    out += [(node.module, a.name) for a in node.names]
                elif isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "skribl":
                    out.append(("skribl." + node.attr, "(attribute)"))
            return out
        skribl_py = sorted((ROOT / "skribl").rglob("*.py"))
        upward = [f"{p.relative_to(ROOT)}: {m}" for p in skribl_py for m, _ in imports(p)
                  if m == "social" or m.startswith("social.")]
        check("no module under skribl/ imports social (read from the source, not from a running app)",
              len(skribl_py) >= 20 and not upward, f"{len(skribl_py)} modules read; {upward[:3]}")
        tree = ast.parse((ROOT / "skribl" / "__init__.py").read_text(encoding="utf-8"))
        public = next((ast.literal_eval(n.value) for n in tree.body if isinstance(n, ast.Assign)
                       and any(getattr(t, "id", None) == "__all__" for t in n.targets)), [])
        guide = (ROOT / "docs" / "INTEGRATION.md").read_text(encoding="utf-8")
        documented = {n for n in public if n in guide}
        social_py = sorted((ROOT / "social").rglob("*.py"))
        reached = [(p, m, n) for p in social_py for m, n in imports(p) if m == "skribl" or m.startswith("skribl.")]
        stray = [f"{p.relative_to(ROOT)}: {m}{'.' + n if n and n != '(attribute)' else ''}" for p, m, n in reached
                 if not ((m == "skribl" and (n is None or n in documented))
                         or (m.startswith("skribl.") and n == "(attribute)" and m[7:] in documented))]
        check("social/ imports from skribl only names it documents (skribl.__all__, in docs/INTEGRATION.md)",
              len(social_py) >= 1 and not stray,
              f"{len(social_py)} modules read; it imports {sorted({m + ('.' + n if n and n != '(attribute)' else '') for _, m, n in reached}) or 'nothing from skribl'};"
              f" undocumented: {stray}")
        # THE TEMPLATES' WAY IN, the same rule: the Skribl partials the site's
        # pages import or include are the ones the guide documents for a
        # host, and each macro it imports from one is named there too.
        SEAMS = {"skribl/_skribl_inline_player.html", "skribl/_skribl_gallery_section.html",
                 "skribl/_skribl_brand_mark.html", "skribl/_skribl_face.html",
                 "skribl/_skribl_theme_boot.html", "skribl/_skribl_nib.html"}
        tpl_out, files, asked = [], set(), []
        for t in sorted((ROOT / "social" / "templates").rglob("*.html")):
            body = re.sub(r"\{#.*?#\}", "", t.read_text(encoding="utf-8"), flags=re.S)
            for kind, name, names in re.findall(r"\{%-?\s*(from|import|include)\s+['\"]([^'\"]+)['\"](?:\s+import\s+([^%]+))?", body):
                if not name.startswith("skribl/"):
                    continue
                asked.append(name)
                macros = [x.strip() for x in (names or "").split(",") if x.strip()]
                if name not in SEAMS or name not in guide or any(m not in guide for m in macros):
                    tpl_out.append(f"{t.name}: {kind} {name} {macros}")
            files |= set(re.findall(r"skribl_asset\(\s*['\"]([^'\"]+)['\"]\s*\)", body))
        missing = sorted(f for f in files if not (ROOT / "skribl" / "static" / f).is_file())
        check("the site's templates reach Skribl only through the partials docs/INTEGRATION.md documents"
              " (the player's, the Gallery section's, the signature's, the face player's, the theme's boot, Draw and"
              " Flip's icons), with"
              " documented macros",
              asked and not tpl_out, f"reached {sorted(set(asked))}; undocumented: {tpl_out}")
        check("every Skribl file the site names (skribl_asset) is there",
              files and not missing, f"{sorted(files)}; missing {missing}")

    if part(9, "the empty Gallery's words: a post puts a drawing there, no tick named"):
        # Until Nov 14 the first visit held Skribl's own Gallery section, whose
        # empty state named the Pad's Post sheet's tick ("Show in the public
        # gallery") and the Library (the macro's door='app'; verify_standin's
        # 12 holds a host's). The first visit is the Gallery of everyone's
        # newest now, every post's drawing in it ticked or not (and, since the
        # owner's "Yes, your picks", Nov 14, every drawing the site's people
        # showed outside a post): its words for nothing there are the Gallery's
        # own, and name no tick. Read from what the server sends.
        import html as _html

        def _fetch(url):
            with urllib.request.urlopen(url, timeout=20) as r:
                return r.read().decode("utf-8", "replace")

        home = _fetch(SITE + "/")
        hm = re.search(r'<section class="fresh"[^>]*>(.*?)</section>', home, re.S)
        hnone = re.search(r'<p class="feed-none">(.*?)</p>', hm.group(1), re.S) if hm else None
        htiles = len(re.findall(r'<a class="gal-tile"', hm.group(1))) if hm else None
        check("the empty first visit (the site's Home, signed out, nothing shared) says what the Gallery of everyone"
              " says, a drawing posted as art shows up there (the Gallery is art, Dec 8); and holds no Skribl section's"
              " empty state",
              bool(hnone) and htiles == 0
              and _html.unescape(hnone.group(1)).strip() == "No art here yet. Post a drawing as art, and it shows up here."
              and "galleryEmpty" not in home and "public gallery" not in home.lower(),
              f"{(hnone.group(1) if hnone else None)!r}; tiles {htiles}; Skribl's empty state {'galleryEmpty' in home}")
        # EXPLORE, THE SITE'S OWN GALLERY (the map's step 3), AND IT IS ART (part
        # three's step 3, Dec 8: gallery.py _reads): a drawing in a post with
        # words is on Home and not here, so its empty words say what does show
        # up, in Make's own words for it ("Post as art"). They said "Share one in
        # a post, and it shows up here" until Dec 24, beside a Home full of
        # drawings in posts. Shown when it holds no tile.
        page = _fetch(SITE + "/explore")
        m = re.search(r'<p class="feed-none gal-none" data-gal-none="everyone"( hidden)?>(.*?)</p>', page, re.S)
        tiles = len(re.findall(r'<a class="gal-tile"', page))
        check("the empty Gallery of everyone (Explore) says a drawing posted as art shows up there; shown"
              " when it holds no tile",
              bool(m) and _html.unescape(m.group(2)).strip() == "No art here yet. Post a drawing as art, and it shows up here."
              and "gallery" not in m.group(2).lower() and bool(m.group(1)) == (tiles > 0),
              f"{(m.group(2) if m else None)!r}; hidden {bool(m and m.group(1))}; tiles {tiles}")

    # ------------------------------------------------------------------ 10
    if part(10, "something broke: a browser gets the kind card, a script its bare 500"):
        # The Bluesky diagnostic's kind error page (the owner's "yes to
        # everything", Nov 28): a view of the site's that raises was Flask's
        # bare "Internal Server Error", with no way back. Asked in a process of
        # its own, with How it works made to break, once plainly and once after
        # a write the database refused. (The rollback the handler does first is
        # not pinned here: signed out, the page reads nothing from the database.)
        broke = ask_app(prelude=BROKE_PRELUDE)[0] or {}
        for how in ("plain", "after a refused write"):
            got = broke.get(how) or {}
            page = got.get("page") or ""
            check(f"something broke ({how}), asked by a browser: a 500 that is the kind card, its words never"
                  " blaming the person, Try again first and Back to Blooby, with the site's bar",
                  got.get("status") == 500 and 'class="si-card"' in page
                  and "Something broke on our side" in page and "on us, not you" in page
                  and re.search(r'class="btn btn-primary btn-big" href="">Try again</a>', page) is not None
                  and re.search(r'class="btn btn-big" href="[^"]*">Back to Blooby</a>', page) is not None
                  and 'data-tab-home' in page and "Internal Server Error" not in page,
                  f"{got.get('status')}; card {'si-card' in page}; {page[:160]!r}")
            check(f"something broke ({how}), asked by a script: the bare 500 it always read, not the page",
                  got.get("script") == 500 and "si-card" not in (got.get("script_body") or ""),
                  f"{got.get('script')}; {(got.get('script_body') or '')[:80]!r}")

    # ------------------------------------------------------------------ 11
    if part(11, "the kind cards' Blooby says what happened: his oops, him asleep, his question mark (N5)"):
        # N5, the owner's "All yes", Dec 19: each small kind card wears what it says in his pose, in the waving
        # icon's own frame (social/templates/social/_kind.html, brand/kind-<pose>.webp), the same 64px.
        kinds = ask_app(prelude=KIND_PRELUDE)[0] or {}
        want = {"broke": "oops", "stale": "oops", "limited": "sleep", "resting": "sleep",
                "lost": "think", "post_gone": "think", "nobody": "think", "deleted": None}
        worn = {}
        for n_, pose in want.items():
            got = kinds.get(n_) or {}
            imgs = got.get("imgs") or []
            src = imgs[0][0] if len(imgs) == 1 else None
            worn[n_] = (src or "").split("?")[0].rsplit("/", 1)[-1] or None
        check("each kind card's Blooby says what happened: something broke and a page gone stale his oops, sign-in"
              " resting and lots of tries him asleep, a page, a post and a person not there his question mark; a"
              " goodbye (Your account is deleted) still waves; one picture each, at 64px, saying nothing aloud",
              all(worn[n_] == (f"kind-{pose}.webp" if pose else "blooby-icon-180.png") for n_, pose in want.items())
              and all(len((kinds.get(n_) or {}).get("imgs") or []) == 1
                      and 'alt="" width="64" height="64"' in (kinds[n_]["imgs"][0][1]) for n_ in want),
              json.dumps(worn))
        icon = kinds.get("icon") or {}

        def near(c1, c2, tol=12):
            return c1 is not None and c2 is not None and all(abs(x - y) <= tol for x, y in zip(c1, c2))
        looks = {}
        for pose, n_ in (("oops", "broke"), ("sleep", "resting"), ("think", "lost")):
            lk = (kinds.get(n_) or {}).get("look") or {}
            ink = lk.get("ink") or [0, 0, 0, 0]
            w_, h_ = (lk.get("size") or [0, 0])
            looks[pose] = dict(lk, frame=all(near(a_, b_) for a_, b_ in zip(lk.get("corners") or [None] * 4, icon.get("corners") or []))
                               and near(lk.get("top"), icon.get("top")),
                               inside=ink[0] >= 3 and ink[1] >= 3 and ink[2] <= w_ - 3 and ink[3] <= h_ - 3,
                               tall=(ink[3] - ink[1]) / max(1, h_))
        check("...each picture his waving icon's own frame: served, 192px square, the lilac at its corners and at its"
              " top middle as the waving icon's (no star), and he is inside it, more than half its height (his oops's"
              " hands, flung wide, are fitted in)",
              all(v.get("status") == 200 and v.get("size") == [192, 192] and v.get("frame") and v.get("inside")
                  and v.get("tall", 0) > 0.5 for v in looks.values()),
              json.dumps({k: {x: v.get(x) for x in ("status", "size", "frame", "inside", "tall", "ink", "corners", "top")}
                          for k, v in looks.items()} | {"icon": {x: icon.get(x) for x in ("corners", "top")}})[:900])
        # AS PAINTED, on the page a wrong address lands on: his question mark, loaded, at 64px.
        for scheme in ("light", "dark"):
            ctx = b.new_context(color_scheme=scheme, **PHONE)
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs.append(f"kind card: {e}"))
            pg.goto(SITE + "/no-such-page-here")
            pg.wait_for_load_state("load")
            pg.wait_for_function("() => { const i = document.querySelector('.si-icon'); return i && i.complete; }", timeout=10000)
            pg.evaluate("() => { const s = document.getElementById('bloobySplash'); if (s) s.remove(); }")
            pg.wait_for_timeout(200)
            seen = pg.evaluate("""() => { const i = document.querySelector('.si-icon'), r = i.getBoundingClientRect();
              const at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
              return { src: i.getAttribute('src').split('?')[0].split('/').pop(), w: r.width, h: r.height,
                       natural: i.naturalWidth, painted: at === i, title: document.querySelector('.si-title').textContent }; }""")
            ctx.close()
            check(f"...and painted ({scheme}): a wrong address's card shows his question mark, loaded, at 64px",
                  seen["src"] == "kind-think.webp" and seen["w"] == 64 and seen["h"] == 64 and seen["natural"] == 192
                  and seen["painted"] and seen["title"] == "That page isn’t here", json.dumps(seen))

    check("no page errors on the site's pages", not errs, "; ".join(errs[:2]))
    b.close()

summarise_and_exit()
