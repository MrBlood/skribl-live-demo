#!/usr/bin/env python3
"""A local Blooby with people in it, for looking and for measuring (Dec 22).

A fresh local site is one member on an empty Home, and the live one is locked to
its owner, so a session that wants to see Blooby as a member does (a full Home,
faces, a thread, a draw-back to answer) had to build one by hand each time.
This builds it: the app on a database of its own, with what the site's people
need (as the site's suites start theirs), an owner in on the first invite, Rook
and Pip on invites of the owner's, and then harness/tools/demo_people.py's own
plan: Mira, Juno and Theo, every face drawn in the face sheet's Pad, every post
drawn in the composer's Pad or Flip with a real pen, and the follows, likes,
comments, reposts, quotes and bookmarks through the site's own endpoints.

    python3 harness/tools/practice_site.py FOLDER [PORT]      (PORT: 5002)
    DEMO_FAST=1 ...       two drawn posts, a Flip and no faces: three or four minutes
    ... --dressed         as blooby.app serves it (IN BLOOBY'S OWN DRESS, below)
    ... --stop            stop the server FOLDER's site.json names

IN BLOOBY'S OWN DRESS. The Pad and Flip on their own pages (the Studio's Draw,
the Home Screen app) are Skribl's own unless the address is one the site calls
home (SKRIBL_SOCIAL_HOME_HOSTS, app.py): at blooby.app they wear Blooby's mark,
have the way back, the Studio on their menu, and post on the site. Without it
a walk from the Studio lands in an editor nobody at blooby.app sees: no arrow,
Skribl's Library on the menu (Dec 24: the first walk of the three days read
that as a person stranded). --dressed names this site's own address as home
and leaves it unlocked (BLOOBY_LOCK=0). The pages over which an editor opens
(Make's Draw, a draw-back) are the same either way, but for the mark. A site
already up keeps the dress it started in: --stop it, then start it again.

FOLDER is a scratch folder OUTSIDE the repository: it gets the database
(site.db), the server's log, site.json (the address, the server's pid and its
settings) and STATE.json, which holds each person's passkey and cookies and is a
key to their accounts here. Run again on the same folder it goes on where it
stopped (what is made is noted as it is made), starting the server again if it
is down. About twelve minutes whole: the drawings are drawn at a hand's pace.

TO LOOK AS ONE OF THEM, give a browser their cookies:

    state = json.load(open(FOLDER + "/STATE.json"))
    ctx = browser.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
    ctx.add_cookies(state["people"]["owner"]["cookies"])      # or mira, juno, theo, rook_test, pip_test
    ctx.new_page().goto(json.load(open(FOLDER + "/site.json"))["base"] + "/")

WHAT IT IS NOT. Not a suite and not a fixture for one: a suite makes what it
needs. Its drawings are How it works' own and a few plain ones, so a mock that
needs a particular drawing draws it. The server it leaves is yours to stop.
"""
import json
import os
import pathlib
import secrets
import signal
import subprocess
import sys
import time
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[2]
TOOLS = pathlib.Path(__file__).resolve().parent
args = [a for a in sys.argv[1:] if not a.startswith("--")]
if not args:
    sys.exit(__doc__)
HERE = pathlib.Path(args[0]).resolve()
if ROOT == HERE or ROOT in HERE.parents:
    sys.exit("FOLDER is inside the repository: its STATE.json is a key to accounts. Name a scratch folder.")
HERE.mkdir(parents=True, exist_ok=True)
SITE = HERE / "site.json"

if "--stop" in sys.argv:
    try:
        os.kill(json.load(open(SITE))["pid"], signal.SIGTERM)
        print("stopped")
    except (OSError, ValueError, KeyError) as exc:
        print("nothing to stop:", exc)
    sys.exit(0)

PORT = int(args[1]) if len(args) > 1 else 5002
PY = sys.executable
OWNER = "owner"


def up(base):
    try:
        with urllib.request.urlopen(base + "/api/skribls?limit=1", timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


DRESS = {"SKRIBL_SOCIAL_HOME_HOSTS": "localhost", "BLOOBY_LOCK": "0"}
if SITE.exists():
    site = json.load(open(SITE))
    BASE, FIRST = site["base"], site["first"]
    ENV = dict(os.environ, **site["env"])
else:
    BASE, FIRST = f"http://localhost:{PORT}", "first-" + secrets.token_urlsafe(18)
    keep = dict(DATABASE_URL=f"sqlite:///{HERE / 'site.db'}", SECRET_KEY="practice-" + secrets.token_hex(8),
                SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
                SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
    ENV = dict(os.environ, **keep)
    site = {"base": BASE, "first": FIRST, "env": keep, "pid": 0}
# What a suite's own server takes out of its settings, so the site is itself and nothing else.
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
          "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS", "SKRIBL_SOCIAL_HOME_HOSTS", "SKRIBL_SQLITE_FOREIGN_KEYS", "BLOOBY_LOCK"):
    ENV.pop(k, None)
# ...and its dress, said once as it starts: kept in site.json, so the next start is the same site.
if "--dressed" in sys.argv:
    site["env"].update(DRESS)
ENV.update({k: v for k, v in site["env"].items() if k in DRESS})

if not up(BASE):
    subprocess.run([PY, "-c", "from app import app, db; app.app_context().push(); db.create_all()"],
                   cwd=ROOT, env=ENV, check=True, capture_output=True, timeout=180)
    server = subprocess.Popen([PY, "-m", "flask", "--app", "app", "run", "--port", BASE.rsplit(":", 1)[1], "--no-reload"],
                              cwd=ROOT, env=ENV, stdout=open(HERE / "server.log", "a"), stderr=subprocess.STDOUT,
                              start_new_session=True)
    site["pid"] = server.pid
    json.dump(site, open(SITE, "w"), indent=1)
    for _ in range(160):
        if up(BASE):
            break
        time.sleep(0.25)
    else:
        sys.exit("the server did not answer: " + open(HERE / "server.log").read()[-800:])
print("the site:", BASE, " its folder:", HERE, " in Blooby's own dress" if "SKRIBL_SOCIAL_HOME_HOSTS" in site["env"] else " (Skribl's own on the editors' pages: --dressed)", flush=True)


def invite():
    out = subprocess.run([PY, "-m", "flask", "--app", "app", "social", "invite", "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    if out.returncode != 0:
        sys.exit("no invite: " + out.stderr[-400:])
    return out.stdout.strip().splitlines()[-1]


# demo_people.py reads its address, its links and its notes as it is loaded: hand it this site's.
LINKS, STATE = HERE / "LINKS.json", HERE / "STATE.json"
if not LINKS.exists():
    json.dump({"join": [], "recover": {}, "owner": OWNER, "owner_posts": [], "old": {}}, open(LINKS, "w"))
sys.argv = ["demo_people.py", BASE, str(LINKS), str(STATE)]
sys.path.insert(0, str(TOOLS))
import demo_people as dp  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

with sync_playwright() as pw:
    b = pw.chromium.launch()
    # The owner, on the first invite; Rook and Pip, whom demo_people's plan expects to be here already.
    for handle, name, link in ((OWNER, "The Owner", lambda: BASE + "/join#" + FIRST),
                               ("rook_test", "Rook", invite), ("pip_test", "Pip", invite)):
        if handle not in dp.STATE["people"]:
            dp.say("join", handle, dp.Person(b, handle).join(link(), name))
    # Two posts of the owner's own, drawn in the composer's Pad, for the others to like, answer and quote.
    if not dp.STATE["made"].get("owner_posts"):
        me, mine = dp.Person(b, OWNER), []
        for words, strokes in (("Our cat, first try.", dp.artworks.cat), ("A snail, slowly.", dp.artworks.snail)):
            pid, j = dp.compose(me, words, strokes=strokes())
            dp.say("the owner's post", pid, "" if pid else str(j)[:160])
            if pid:
                mine.append(pid)
        dp.STATE["made"]["owner_posts"] = mine
        dp.save()
        me.keep()
    b.close()
dp.LINKS["owner_posts"] = dp.STATE["made"].get("owner_posts") or []
dp.LINKS["join"] = [invite() if h not in dp.STATE["people"] else "" for h, _ in dp.NEW]
dp.main()
print("a practice site with people in it:", BASE, " stop it with --stop", flush=True)
