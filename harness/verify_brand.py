"""THE NAMES (the owner's naming brief, Dec 16): Blooby is the product's name
and the mascot's, each its own value in one place (social/brand.py), and
everything the site says of them is made from it.

1. ONE SOURCE. No page, script or module of the site types either name where
   a person reads it: the templates (comments aside), the site's Python
   strings (docstrings aside) and its scripts' strings say them through
   social/brand.py. The scan matches the name as a word, so an internal name
   that holds it (the `blooby` handle, `window.BloobySplash`, a file name)
   is left alone, as the brief asks.
2. THE HOMEPAGE AS SENT. The page a link's preview reads, at a home address
   ("/", the page itself since Dec 21): one title, "Blooby — Draw,
   Animate & Share"; one meta description; its Open Graph and Twitter card
   tags from the same values, og:url the public website; the visible
   headline, "Drawings that draw themselves". Then the pages' tabs: "Gallery
   — Blooby", "Sign in — Blooby", and the Home Screen app's name.
3. EITHER NAME ALONE. The product's name changed alone: the homepage's
   title, description and previews, every tab, the sign-in page, the Home
   Screen app and Skribl's own Pad at the site's address say the new one,
   while the mascot (Blooby drawing his card) stays Blooby. The mascot's
   changed alone: he is the new one, and the product stays Blooby. Both put
   back.
4. NOTHING PRIVATE IN A PREVIEW. A drawing kept private, asked for by
   somebody else: not there, and nothing of it in the page; a drawing shared
   by its link whose title holds the former name ("My old Skribl cat") keeps
   its title, in the tab and in the preview: what people wrote is theirs.
5. THE NAME ON TRIAL, ONLY BEHIND ITS SWITCH (the owner's developer notes
   v3, Dec 16: "Only one label is being tested"), AND ITS WAY IN AT THE TOP
   (the owner's "All yes", Dec 19, to the top-bar mock). The full-screen
   feed's way in (the mark at the top of Home, the Gallery and Search, and
   the rail's tab), its tip's words, the viewer's name at its top, its tab
   and its heading say Flows, with its play, while the app's
   BLOOBTOOB_PREVIEW is absent, and BloobToob, with its TV and "bloobtoob."
   in Blooby's hand, only while it is a Python True; nothing else turns it
   on. The Gallery's way in opens Everyone, the others your pick. No chip is
   left in Home's row or by the Gallery's title, either way. Signed out,
   there is no way in and no tip and the viewer sends you Home, either way;
   the addresses, old and new, do not change; and taken off again, every
   word is Flows. LIVE SINCE DEC 16 (the owner: "I want bloobtoob live"): the
   app as app.py makes it has the switch on.
6. IT FITS. With the switch on: the top of a phone, 320 to 402px wide, the
   ☰ and the TV 18px apart as Letters and the bell are, the two sides
   mirroring each other, blooby. in the middle with the same room either
   side, the rail's tab not drawn (and on a desk, drawn under the Gallery);
   Home's row the pill alone, each word whole with 8px or more a side
   (verify_socialfollow 16's rule); the viewer's top on a phone, 360 to
   402px, in this box's face and in CI's DejaVu Sans, the way back, the name
   and one chip on one line for each of the three, the chip 44px and inside
   the screen; where there is room for all three (640px and a desk), the
   pill on the middle of the screen, over the drawing's; and bloobtoob.'s
   ink on the way back's line, as painted.
7. IN USE. The TV's tip, the first time on a phone: up a moment on, its
   words, kept on the phone, a tap going through it; gone at a touch, never
   again on a reload or the Gallery, gone by itself, never on a desk. The
   chip: a tap opens the three, the one you are on marked and ticked, a tap
   elsewhere closes them and goes nowhere; a keyboard's ↓ opens them on the
   one you are on and moves, Esc goes back to the chip; picking one goes
   there.

No server of the harness's: the app in-process, on a fresh SQLite file
brought up by both chains as a deploy brings it up, asked through Flask's
test client; for sections 6 and 7, the same app served on a port of its own
and read by Chromium.
"""
import ast
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402

results = []
check = make_check(results)

_tmp = tempfile.mkdtemp(prefix="skribl-brand-")
DB = os.path.join(_tmp, "brand.db")
HOME = "localhost"
ENV = dict(os.environ, DATABASE_URL=f"sqlite:///{DB}", SECRET_KEY="harness-brand-suite",
           SKRIBL_SOCIAL="1", SKRIBL_SOCIAL_HOME_HOSTS=HOME,
           # The site as it is, unlocked: the lock is verify_lock's (app.py, _site_lock).
           BLOOBY_LOCK="0",
           SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
TITLE = "Blooby — Draw, Animate & Share"
DESCRIPTION = "Draw on Blooby, watch each stroke play back, and make flipbooks to share with friends."
HEADLINE = "Drawings that draw themselves"


# ---------------------------------------------------------------------- 1
print("\n1 — ONE SOURCE: no page, script or module of the site types either name where a person reads it")
# The product's and the mascot's name, and the full-screen feed's two (notes
# v3): each said from social/brand.py alone.
NAME = re.compile(r"(?<![A-Za-z0-9_])(?:Blooby|Flows|BloobToob)(?![A-Za-z0-9_])")


def template_names(path):
    """Each Blooby a template says outside its comments (Jinja's, and CSS's
    in a style block)."""
    s = path.read_text(encoding="utf-8")
    s = re.sub(r"\{#.*?#\}", lambda m: "\n" * m.group(0).count("\n"), s, flags=re.S)
    s = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), s, flags=re.S)
    return [f"{path.name}:{s.count(chr(10), 0, m.start()) + 1}" for m in NAME.finditer(s)]


def python_names(path):
    """Each Blooby a module's strings say, its docstrings aside."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    docs = {id(n.body[0].value) for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef))
            and n.body and isinstance(n.body[0], ast.Expr) and isinstance(n.body[0].value, ast.Constant)}
    return [f"{path.name}:{n.lineno}" for n in ast.walk(tree)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and id(n) not in docs and NAME.search(n.value)]


def script_names(path):
    """Each Blooby a script's strings say, its comments aside."""
    s = path.read_text(encoding="utf-8")
    s = re.sub(r"/\*.*?\*/", lambda m: "\n" * m.group(0).count("\n"), s, flags=re.S)
    s = re.sub(r"//[^\n]*", "", s)
    out = []
    for m in re.finditer(r"'(?:[^'\\\n]|\\.)*'|\"(?:[^\"\\\n]|\\.)*\"", s):
        if NAME.search(m.group(0)):
            out.append(f"{path.name}:{s.count(chr(10), 0, m.start()) + 1}")
    return out


typed = []
for p in sorted((ROOT / "social" / "templates" / "social").glob("*.html")):
    typed += template_names(p)
for p in sorted((ROOT / "social").glob("*.py")):
    if p.name != "brand.py":
        typed += python_names(p)
typed += python_names(ROOT / "app.py")
for p in sorted((ROOT / "social" / "static").glob("*.js")):
    typed += script_names(p)
check("the site's templates, its Python and its scripts type neither name where a person reads it, nor the"
      " full-screen feed's (Flows, BloobToob): each is said from social/brand.py (comments, docstrings and internal"
      " names such as window.BloobySplash aside)",
      not typed, ", ".join(typed[:8]))
_brand = (ROOT / "social" / "brand.py").read_text(encoding="utf-8")
check("social/brand.py holds the five values, each its own: app_name, mascot_name, public_website, tagline and"
      " title_suffix; and the feed's two names, flows_name and flows_preview_name, and its address under each",
      all(re.search(rf"^\s+{k}: str = ", _brand, re.M)
          for k in ("app_name", "mascot_name", "public_website", "tagline", "title_suffix",
                    "flows_name", "flows_preview_name", "flows_address", "flows_preview_address")), _brand[:120])
_typo = [m.group(0) for p in (ROOT / "social" / "templates" / "social").glob("*.html")
         for m in re.finditer(r"brand\.([a-z_]+)", p.read_text(encoding="utf-8"))
         if m.group(1) not in ("app_name", "mascot_name", "public_website", "tagline", "title_suffix",
                               "page_title", "on", "home_title", "home_description", "tagline_parts", "py")]
check("...and every template asks it for one of those, by name (a misspelt one would say nothing)", not _typo,
      ", ".join(sorted(set(_typo))[:6]))


# ---------------------------------------------------------------------- 2
print("\n2 — THE HOMEPAGE AS SENT, AND THE PAGES' TABS")


def alembic(*args, site=True):
    cmd = [sys.executable, "-m", "alembic"] + (["-c", "social/alembic.ini"] if site else []) + list(args)
    done = subprocess.run(cmd, cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=180)
    return done.returncode, ((done.stderr or "") + (done.stdout or "")).strip().splitlines()[-1:] or [""]


rc_skribl, said_skribl = alembic("upgrade", "head", site=False)
rc_site, said_site = alembic("upgrade", "head")
check("the instrument: both chains ran on a fresh database, as a deploy runs them", rc_skribl == 0 and rc_site == 0,
      f"Skribl's exited {rc_skribl}, the site's {rc_site}: {said_skribl[0][:160]} | {said_site[0][:160]}")
if rc_skribl or rc_site:
    raise SystemExit(1)

os.environ.update({k: ENV[k] for k in ("DATABASE_URL", "SECRET_KEY", "SKRIBL_SOCIAL", "SKRIBL_SOCIAL_HOME_HOSTS",
                                       "BLOOBY_LOCK", "SKRIBL_RATE_MAX_POSTS", "SKRIBL_RATE_MAX_ATTEMPTS")})
from app import app  # noqa: E402
import social.brand as brand  # noqa: E402

client = app.test_client()


class Head(HTMLParser):
    """What a link's preview reads: the titles, the metas, and the visible
    headline (h1#helloTitle) and the elements carrying a mascot's label."""

    def __init__(self):
        super().__init__()
        self.titles, self.metas, self.h1, self.labels = [], [], "", []
        self._in, self._h1 = None, False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "title":
            self._in = "title"
            self.titles.append("")
        elif tag == "meta":
            self.metas.append(a)
        elif tag == "h1" and a.get("id") == "helloTitle":
            self._h1 = True
        if "data-hello-label" in a:
            self.labels.append(a["data-hello-label"])

    def handle_endtag(self, tag):
        if tag == "title":
            self._in = None
        elif tag == "h1":
            self._h1 = False

    def handle_data(self, data):
        if self._in == "title":
            self.titles[-1] += data
        if self._h1:
            self.h1 += data


def read(path, host=HOME):
    r = client.get(path, base_url=f"http://{host}", follow_redirects=True)
    h = Head()
    h.feed(r.get_data(as_text=True))
    meta = {}
    for m in h.metas:
        key = m.get("name") or m.get("property")
        if key:
            meta.setdefault(key, []).append(m.get("content"))
    return {"status": r.status_code, "titles": [t.strip() for t in h.titles], "meta": meta,
            "h1": " ".join(h.h1.split()), "labels": h.labels, "html": r.get_data(as_text=True)}


def one(page, key):
    got = page["meta"].get(key) or []
    return got[0] if len(got) == 1 else got


def homepage_ok(page, title=TITLE, description=DESCRIPTION, name="Blooby"):
    return (page["status"] == 200 and page["titles"] == [title] and one(page, "description") == description
            and one(page, "og:title") == title and one(page, "og:description") == description
            and one(page, "og:site_name") == name and one(page, "og:url") == "https://blooby.app"
            and one(page, "og:type") == "website" and one(page, "twitter:card") == "summary"
            and one(page, "twitter:title") == title and one(page, "twitter:description") == description)


hop = client.get("/", base_url=f"http://{HOME}")
root, was = read("/"), client.get("/social/", base_url=f"http://{HOME}")
check("the homepage as blooby.app sends it (\"/\" at a home address, the page itself, nothing to follow on the way;"
      " its old address goes on to it): one title, \"Blooby — Draw, Animate & Share\"; one meta description, the brief's; Open Graph and"
      " Twitter card tags from the same title and description, og:site_name Blooby and og:url the public website",
      hop.status_code == 200 and was.status_code == 302 and was.headers.get("Location") == "/" and homepage_ok(root),
      f"/ {hop.status_code}; /social/ {was.status_code} -> {was.headers.get('Location')}; "
      + json.dumps({k: root[k] for k in ("status", "titles", "meta")})[:500])
check("...the visible headline, \"Drawings that draw themselves\" (its last two words under the hand's flourish)",
      root["h1"] == HEADLINE and 'class="hand-words">draw themselves<' in root["html"], repr(root["h1"]))
gallery, signin = read("/explore"), read("/signin")
manifest = client.get("/social/manifest.webmanifest", base_url=f"http://{HOME}").get_json() or {}
check("the pages' tabs say \"<page> — Blooby\": \"Gallery — Blooby\" (the brief's example), \"Sign in — Blooby\"; and"
      " no page but Home carries Home's description or previews",
      gallery["titles"] == ["Gallery — Blooby"] and signin["titles"] == ["Sign in — Blooby"]
      and "description" not in gallery["meta"] and "og:title" not in gallery["meta"] and "og:title" not in signin["meta"],
      f"{gallery['titles']} {signin['titles']} {sorted(gallery['meta'])}")
check("...the sign-in page says the product (\"Sign in to Blooby\") and Blooby drawing his card is the mascot;"
      " the Home Screen app is Blooby",
      "Sign in to Blooby" in signin["html"] and signin["labels"] == ["Play Blooby drawing his card"]
      and manifest.get("name") == "Blooby" and manifest.get("short_name") == "Blooby", f"{signin['labels']} {manifest.get('name')}")
pad = read("/skribl-pad")
check("Skribl's own Pad at the site's address wears the product's name (app.py's brand resolver)",
      pad["status"] == 200 and any("Blooby" in t for t in pad["titles"]), f"{pad['status']} {pad['titles']}")


# ---------------------------------------------------------------------- 3
print("\n3 — EITHER NAME ALONE")
_kept = brand.BRAND
brand.BRAND = brand.Brand(app_name="Doodlo")
r2, sg2, gal2, pad2 = read("/"), read("/signin"), read("/explore"), read("/skribl-pad")
man2 = client.get("/social/manifest.webmanifest", base_url=f"http://{HOME}").get_json() or {}
check("the product's name changed alone (\"Doodlo\"): the homepage's title, description and previews say it",
      homepage_ok(r2, title="Doodlo — Draw, Animate & Share",
                  description="Draw on Doodlo, watch each stroke play back, and make flipbooks to share with friends.",
                  name="Doodlo"), json.dumps({k: r2[k] for k in ("titles", "meta")})[:400])
check("...so do the tabs, the sign-in page, the Home Screen app and Skribl's Pad at the site's address, and the"
      " old name is gone from them",
      gal2["titles"] == ["Gallery — Doodlo"] and sg2["titles"] == ["Sign in — Doodlo"]
      and "Sign in to Doodlo" in sg2["html"] and man2.get("name") == "Doodlo"
      and any("Doodlo" in t for t in pad2["titles"]) and not any("Blooby" in t for t in pad2["titles"]),
      f"{gal2['titles']} {sg2['titles']} {man2.get('name')} {pad2['titles']}")
check("...while the mascot stays Blooby: \"Play Blooby drawing his card\" on the homepage and on sign-in",
      r2["labels"] == ["Play Blooby drawing his card"] and sg2["labels"] == ["Play Blooby drawing his card"],
      f"{r2['labels']} {sg2['labels']}")
brand.BRAND = brand.Brand(mascot_name="Doodle")
r3, sg3 = read("/"), read("/signin")
check("the mascot's name changed alone (\"Doodle\"): he is Doodle drawing his card, on the homepage and on sign-in",
      r3["labels"] == ["Play Doodle drawing his card"] and sg3["labels"] == ["Play Doodle drawing his card"],
      f"{r3['labels']} {sg3['labels']}")
check("...while the product stays Blooby: the homepage's title and previews, and \"Sign in to Blooby\"",
      homepage_ok(r3) and "Sign in to Blooby" in sg3["html"] and sg3["titles"] == ["Sign in — Blooby"],
      json.dumps(r3["titles"]))
brand.BRAND = _kept
back = read("/")
check("...and both put back as they were", brand.BRAND == brand.Brand() and homepage_ok(back)
      and back["labels"] == ["Play Blooby drawing his card"], json.dumps(back["titles"]))


# ---------------------------------------------------------------------- 4
print("\n4 — NOTHING PRIVATE IN A PREVIEW, AND WHAT PEOPLE WROTE STAYS THEIRS")


def drawing(title, visibility):
    pts = [{"x": 100 + i * 12, "y": 200 + (i % 5) * 9, "color": "#7c5cff", "size": 6, "t": i * 30, "start": i == 0}
           for i in range(24)]
    payload = {"version": 2, "schemaVersion": 2, "playbackMode": "replay",
               "canvasSize": {"cssWidth": 816, "cssHeight": 612},
               "frames": [{"strokes": pts, "strokeGroups": [24]}], "title": title, "visibility": visibility}
    r = app.test_client().post("/api/skribls", json=payload, base_url=f"http://{HOME}")
    return r.status_code, (r.get_json() or {}).get("id")


# A private one is somebody's (nobody signed in can keep one private): made
# through Skribl's own seam as one of the site's people, as the site makes its
# people's drawings.
import skribl  # noqa: E402
from app import db  # noqa: E402
with app.app_context():
    _pts = [{"x": 100 + i * 12, "y": 200, "color": "#7c5cff", "size": 6, "t": i * 30, "start": i == 0} for i in range(24)]
    _made = skribl.create_post({"version": 2, "schemaVersion": 2, "playbackMode": "replay",
                                "canvasSize": {"cssWidth": 816, "cssHeight": 612},
                                "frames": [{"strokes": _pts, "strokeGroups": [24]}],
                                "title": "Secret old Skribl cat", "visibility": "private"},
                               author_id="site:brandsuite000000000000000")
    db.session.commit()
    st_p, secret = 201, _made.public_id
st_l, linked = drawing("My old Skribl cat", "unlisted")
seen_p = read(f"/s/{secret}") if secret else {"status": None, "html": "", "titles": [], "meta": {}}
seen_l = read(f"/s/{linked}") if linked else {"status": None, "html": "", "titles": [], "meta": {}}
check("(setup) a drawing kept private and one shared by its link, each titled with the former name",
      st_p == 201 and st_l == 201 and secret and linked, f"{st_p} {secret} {st_l} {linked}")
check("a private drawing asked for by somebody else is not there, and nothing of it is in the page: not its title,"
      " not its picture",
      seen_p["status"] == 404 and "Secret" not in seen_p["html"] and not any("Secret" in t for t in seen_p["titles"]),
      f"{seen_p['status']} {seen_p['titles']}")
check("a drawing shared by its link keeps its own title, the former name and all, in its tab and its preview (what"
      " people wrote is theirs: no rename reaches it)",
      seen_l["status"] == 200 and any("My old Skribl cat" in t for t in seen_l["titles"])
      and one(seen_l, "og:title") == "My old Skribl cat", f"{seen_l['titles']} {one(seen_l, 'og:title')}")


# ---------------------------------------------------------------------- 5
print("\n5 — THE NAME ON TRIAL, ONLY BEHIND ITS SWITCH (the owner's notes v3); ITS WAY IN AT THE TOP (Dec 19)")
import base64  # noqa: E402
import secrets  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from social.models import Person, new_person_id  # noqa: E402
from social.security import COOKIE  # noqa: E402

PLAY = 'd="M8.5 6.5v11l9-5.5z"'                 # Flows' play (social/_icons.html, play)
TV = 'd="M 9.2,3.9 L 12.0,7.6 L 14.8,3.9"'      # the TV's antennae (social/_icons.html, tv)
HAND = 'class="brand-mark brand-bloobtoob"'      # bloobtoob. in Blooby's hand (social/_bloobtoob_mark.html)
TIP = " lives here now: drawings, one after another."


def member(handle, joined=None):
    """Somebody of the site's with nothing in their feed yet, and the cookie a
    sign-in would have set them (the site's own signer, security.sign_in's
    three fields). `joined`: when their account was made; now, left out."""
    with app.app_context():
        sess = app.extensions["social"].session()
        now = datetime.now(timezone.utc)
        row = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=handle.title(),
                     user_handle=os.urandom(32), is_admin=False, session_gen=1, age_confirmed_at=now, created_at=joined or now)
        sess.add(row)
        sess.commit()
        return app.extensions["social"].serializer.dumps(
            {"s": base64.urlsafe_b64encode(secrets.token_bytes(16)).rstrip(b"=").decode(), "p": row.public_id, "g": 1})


# The suite's person knew the chip on Home's row: they joined before it moved to
# the TV (brand.TV_MOVED), so the tip that tells of the move is theirs. One who
# joined after it reads none (the owner's yes, Dec 24).
toob_cookie = member("toobsuite", datetime(2026, 12, 1, tzinfo=timezone.utc))
late_cookie = member("toobafter", brand.TV_MOVED)


def switch(value):
    """The app's switch as given; ABSENT takes it away."""
    if value is ABSENT:
        app.config.pop(brand.PREVIEW, None)
    else:
        app.config[brand.PREVIEW] = value


ABSENT = object()


def mark(inner):
    return "tv" if TV in inner else "play" if PLAY in inner else None


def ways(html):
    """Each way into the feed a page draws: (where, address, name, mark): the
    mark at the top (its name its label) and the rail's tab (its name its
    words)."""
    out = []
    for href, name, inner in re.findall(r'<a class="icon-btn top-tv" href="([^"]*)" title="[^"]*"'
                                        r' aria-label="([^"]*)">(.*?)</a>', html, re.S):
        out.append(("top", href.replace("&amp;", "&"), name, mark(inner)))
    for href, inner in re.findall(r'<a class="tab tab-tv" href="([^"]*)">(.*?)</a>', html, re.S):
        nm = re.search(r'<span class="tab-name">([^<]*)</span>', inner)
        out.append(("rail", href.replace("&amp;", "&"), nm and nm.group(1), mark(inner)))
    return out


#: The feed's address under each name (the owner, Dec 21: "I noticed the address still says /flows not /bloobtoob").
ADDRESS = {"Flows": "/flows", "BloobToob": "/bloobtoob"}


def seen(value, signed_in=True):
    """Home, the Gallery, Search and the viewer (at the address of the name in force) as a page draws them, the
    switch as given."""
    switch(value)
    c = app.test_client()
    if signed_in:
        c.set_cookie(COOKIE, toob_cookie, domain=HOME)
    got = {k: c.get(p, base_url=f"http://{HOME}") for k, p in
           (("home", "/"), ("gallery", "/explore"), ("search", "/search"), ("view", ADDRESS["BloobToob" if value is True else "Flows"]))}
    html = {k: r.get_data(as_text=True) for k, r in got.items()}
    vh = html["view"]
    h1 = re.search(r'<h1 class="sr">([^<]*)</h1>', vh)
    title = re.search(r"<title>([^<]*)</title>", vh)
    words = re.search(r'<span class="wt-name top-title" aria-hidden="true">([^<]*)</span>', vh)
    hand = re.search(r'<span class="wt-name" aria-hidden="true">\s*' + re.escape("<svg " + HAND), vh)
    return {"status": [r.status_code for r in got.values()], "view_to": got["view"].headers.get("Location"),
            "home": ways(html["home"]), "gallery": ways(html["gallery"]), "search": ways(html["search"]),
            "tip": re.findall(r'<span class="tv-tip" data-tv-tip hidden>([^<]*)</span>', html["home"]),
            "chips": sum(h.count('class="wt-go"') + h.count("data-bloobtoob") for h in html.values()),
            # Home's row: the pill alone, nothing after it (it had BloobToob's chip until Dec 19)
            "row": bool(re.search(r'<div class="wt-row">\s*<div class="fo-seg fo-home"[^>]*>(?:(?!</div>).)*</div></div>',
                                  html["home"], re.S)),
            "name": "hand" if hand else (words.group(1).strip() if words else None),
            "title": title and title.group(1).strip(), "h1": h1 and h1.group(1).strip()}


def all_ways(name, mk):
    """The way in as it should be, named and marked as given: at the top and in the rail of Home and Search, your
    pick on Home (no show said); of the Gallery, Everyone, as its chip opened. At the address of that name."""
    at = ADDRESS[name]
    mine = [("top", at, name, mk), ("rail", at, name, mk)]
    every = [("top", at + "?show=everyone", name, mk), ("rail", at + "?show=everyone", name, mk)]
    return {"home": mine, "gallery": every, "search": mine}


# LIVE (the owner, Dec 16: "I want bloobtoob live"): the app as app.py makes
# it, before anything here touches the switch, has it on.
made = app.config.get(brand.PREVIEW)
check("LIVE: the app as app.py makes it has the switch on, a Python True, so the site says BloobToob (the owner,"
      " Dec 16: \"I want bloobtoob live\")", made is True, repr(made))
off = seen(ABSENT)
check("the switch off (no BLOOBTOOB_PREVIEW), signed in: the way in at the top of Home, the Gallery and Search and in"
      " the rail is Flows with its play (the Gallery's opening Everyone, the others your pick), its tip says"
      " \"Flows lives here now\", no chip is left on any page and Home's row is the pill alone; the viewer's name at"
      " its top is Flows in words, its tab \"Flows — Blooby\" and its heading Flows",
      off["status"] == [200, 200, 200, 200] and {k: off[k] for k in ("home", "gallery", "search")} == all_ways("Flows", "play")
      and off["tip"] == ["Flows" + TIP] and off["chips"] == 0 and off["row"] and off["name"] == "Flows"
      and off["title"] == "Flows — Blooby" and off["h1"] == "Flows", json.dumps(off)[:700])
on = seen(True)
check("the switch on (a Python True): the way in at the top and in the rail is BloobToob with its TV (the owner's"
      " \"All yes\", Dec 19: \"make bloobtoob just a tv icon in top area\"), its tip \"BloobToob lives here now:"
      " drawings, one after another.\", the chips gone from Home's row and the Gallery's title; the viewer's name at"
      " its top bloobtoob. in Blooby's hand (no words), its tab \"BloobToob — Blooby\" and its heading BloobToob",
      on["status"] == [200, 200, 200, 200] and {k: on[k] for k in ("home", "gallery", "search")} == all_ways("BloobToob", "tv")
      and on["tip"] == ["BloobToob" + TIP] and on["chips"] == 0 and on["row"] and on["name"] == "hand"
      and on["title"] == "BloobToob — Blooby" and on["h1"] == "BloobToob", json.dumps(on)[:700])
c5 = app.test_client()
c5.set_cookie(COOKIE, toob_cookie, domain=HOME)


def hops(*paths):
    """Where each address goes on to (or None), asked signed in at the site's address."""
    got = {p: c5.get(p, base_url=f"http://{HOME}") for p in paths}
    return {p: (r.status_code, r.headers.get("Location")) for p, r in got.items()}


switch(True)
old_hop = hops("/watch?show=everyone", "/flows?show=everyone&start=abc", "/social/flows?show=everyone", "/bloobtoob")
more = {p: c5.get(p + "/more?show=everyone", base_url=f"http://{HOME}") for p in ("/bloobtoob", "/flows", "/watch")}
check("...and its address is the name's: /bloobtoob is the page (the owner, Dec 21), and /flows and /watch, its addresses"
      " before, land on it with what they asked for (the show, and the drawing to start on); a page left open at any"
      " of the three still gets its next drawings",
      old_hop == {"/watch?show=everyone": (302, "/bloobtoob?show=everyone"),
                  "/flows?show=everyone&start=abc": (302, "/bloobtoob?show=everyone&start=abc"),
                  "/social/flows?show=everyone": (302, "/flows?show=everyone"), "/bloobtoob": (200, None)}
      and all(r.status_code == 200 and "html" in (r.get_json() or {}) for r in more.values()),
      f"{json.dumps(old_hop)} {[r.status_code for r in more.values()]}")
switch(ABSENT)
back_hop = hops("/bloobtoob?show=everyone&start=abc", "/watch?show=everyone", "/flows")
check("...and the one line that takes the name back takes the address back too: /flows is the page again, and"
      " /bloobtoob lands on it with what it asked for",
      back_hop == {"/bloobtoob?show=everyone&start=abc": (302, "/flows?show=everyone&start=abc"),
                   "/watch?show=everyone": (302, "/flows?show=everyone"), "/flows": (200, None)}, json.dumps(back_hop))
almost = {repr(v): seen(v) for v in ("true", "True", 1, "1", "yes")}
check("nothing but a Python True turns it on: \"true\", \"True\", 1, \"1\" and \"yes\" all say Flows",
      all(v["home"] == off["home"] and v["gallery"] == off["gallery"] and v["name"] == "Flows" and v["h1"] == "Flows"
          for v in almost.values()), json.dumps({k: (v["home"], v["h1"]) for k, v in almost.items()})[:400])
out_on = seen(True, signed_in=False)
out_off = seen(ABSENT, signed_in=False)
check("signed out, either way: no way in at the top or in the rail of any page, no tip, and the viewer sends you Home",
      all(v["home"] == [] and v["gallery"] == [] and v["search"] == [] and v["tip"] == [] and v["status"][3] == 302
          and v["view_to"] == "/" for v in (out_on, out_off)),
      json.dumps({"on": out_on, "off": out_off})[:400])
again = seen(ABSENT)
keys5 = ("home", "gallery", "search", "tip", "chips", "row", "name", "title", "h1")
check("...and switched off again, every word is Flows, as before it was on",
      {k: again[k] for k in keys5} == {k: off[k] for k in keys5}, json.dumps(again)[:300])


# ---------------------------------------------------------------------- 6
print("\n6 — IT FITS, the switch on: the top of a phone, Home's row, and the viewer's top, in this box's face and CI's")
import threading  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402
try:
    from PIL import Image
except ImportError:      # declared in harness/requirements.txt; the row that needs it says so
    Image = None
import io  # noqa: E402

import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)   # its request log, not ours
switch(True)
srv = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE6 = f"http://{HOME}:{srv.server_port}"
DEJAVU = ("document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style');"
          " s.textContent = ':root { --font: \"DejaVu Sans\" !important; } body { font-family: \"DejaVu Sans\" !important; }';"
          " document.head.appendChild(s); });")
# The tip stays away while things are measured (section 7 is the tip's).
NO_TIP = "try { localStorage.setItem('blooby.tvTip', '1'); } catch (e) {}"
r1 = "const r1 = (n) => Math.round(n * 10) / 10;"
# THE TOP OF A PHONE: each mark's drawing (its 26px box, the ink centred in it by the icon set's rule), the wordmark's,
# and whether the rail's tab is drawn (a phone's bar keeps its five places).
BAR = "() => { " + r1 + """ const q = s => { const e = document.querySelector('header.top ' + s); if (!e) return null;
    const r = e.getBoundingClientRect(); return r.width ? [r1(r.left), r1(r.right)] : null; };
  const tab = document.querySelector('.nav .tab-tv');
  return { menu: q('.top-menu svg'), tv: q('.top-tv svg'), mark: q('.brand svg'), letters: q('.top-letters svg'),
           bell: q('.top-bell svg'), w: innerWidth, wide: document.documentElement.scrollWidth,
           tab: tab ? getComputedStyle(tab).display : null }; }"""
# Home's row: the pill alone, read off its words (a Range over each), never the pill's box (verify_socialfollow 16).
ROW = "() => { " + r1 + """ const p = document.querySelector('[data-home-pill]'), row = p && p.parentElement;
  const words = [...p.children].filter(o => o.matches('button, a')).map(o => {
    const t = [...o.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
    const rg = document.createRange(); rg.selectNodeContents(t); const w = rg.getBoundingClientRect(), b = o.getBoundingClientRect();
    return { word: t.textContent.trim(), side: r1(Math.min(w.left - b.left, b.right - w.right)) }; });
  p.style.minWidth = 'max-content'; const own = p.getBoundingClientRect().width; p.style.minWidth = '';
  return { alone: row.children.length === 1, fits: own <= row.getBoundingClientRect().width + 0.5, words,
           wide: document.documentElement.scrollWidth }; }"""
# The viewer's top: the way back, the name, the chip or the pill, as laid out.
TOP = "() => { " + r1 + """ const box = s => { const e = document.querySelector(s); if (!e) return null; const r = e.getBoundingClientRect();
    return getComputedStyle(e).display === 'none' || !r.width ? null : { l: r1(r.left), r: r1(r.right), t: r1(r.top), b: r1(r.bottom), m: r1((r.top + r.bottom) / 2), c: r1((r.left + r.right) / 2) }; };
  const chip = document.querySelector('.wt-chip');
  return { back: box('.wt-back'), name: box('.wt-name'), chip: box('.wt-chip'), pill: box('.wt-pill'),
           said: chip ? chip.innerText.trim() : null, w: innerWidth, wide: document.documentElement.scrollWidth }; }"""
fits, tops, inks, errs6 = {}, {}, {}, []


def ink_rows(png, rect, ink, ground):
    """The painted ink's top and bottom inside rect (CSS px, at 2x): the rows holding pixels nearer the ink than the
    ground."""
    im = Image.open(io.BytesIO(png)).convert("RGB")
    x0, y0, x1, y1 = [int(round(v * 2)) for v in rect]
    rows = [y for y in range(max(0, y0), min(im.height, y1))
            if any(sum(abs(a - b) for a, b in zip(im.getpixel((x, y)), ink))
                   < sum(abs(a - b) for a, b in zip(im.getpixel((x, y)), ground)) for x in range(max(0, x0), min(im.width, x1)))]
    return (rows[0] / 2, (rows[-1] + 1) / 2) if rows else None


try:
    with sync_playwright() as pw:
        b6 = pw.chromium.launch()
        # the top of a phone: the marks are drawings, no words, so this box's face alone
        for width in (320, 360, 375, 402):
            ctx = b6.new_context(viewport={"width": width, "height": 800}, is_mobile=True, has_touch=True)
            ctx.add_init_script(NO_TIP)
            ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE6}])
            pg = ctx.new_page()
            pg.on("pageerror", lambda e: errs6.append(str(e)))
            pg.goto(BASE6 + "/")
            pg.wait_for_timeout(250)
            fits[f"bar {width}"] = pg.evaluate(BAR)
            ctx.close()
        for face in ("site", "dejavu"):
            for width in (360, 375, 402):
                ctx = b6.new_context(viewport={"width": width, "height": 874}, is_mobile=True, has_touch=True)
                ctx.add_init_script(NO_TIP)
                if face == "dejavu":
                    ctx.add_init_script(DEJAVU)
                ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE6}])
                pg = ctx.new_page()
                pg.on("pageerror", lambda e: errs6.append(str(e)))
                pg.goto(BASE6 + "/")
                pg.wait_for_timeout(250)
                fits[f"row {face} {width}"] = pg.evaluate(ROW)
                # each of the three, as the chip says it: Following is its widest word
                for show in ("following", "everyone", "moving"):
                    pg.goto(BASE6 + f"/bloobtoob?show={show}")
                    pg.wait_for_timeout(250)
                    tops[f"{face} {width} {show}"] = pg.evaluate(TOP)
                ctx.close()
            for width in (640, 1280):
                ctx = b6.new_context(viewport={"width": width, "height": 860})
                ctx.add_init_script(NO_TIP)
                if face == "dejavu":
                    ctx.add_init_script(DEJAVU)
                ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE6}])
                pg = ctx.new_page()
                pg.on("pageerror", lambda e: errs6.append(str(e)))
                pg.goto(BASE6 + "/bloobtoob?show=everyone")
                pg.wait_for_timeout(250)
                tops[f"{face} {width} everyone"] = pg.evaluate(TOP)
                if width == 1280:
                    pg.goto(BASE6 + "/")
                    pg.wait_for_timeout(200)
                    fits[f"desk tab {face}"] = pg.evaluate("() => { const t = document.querySelector('.nav .tab-tv'), g = t && t.previousElementSibling;"
                                                           " return t ? [getComputedStyle(t).display, g && g.getAttribute('href')] : null; }")
                ctx.close()
        # THE NAME ON THE ARROW'S LINE, as painted (2x, light and dark): the ink of bloobtoob. and of the way back
        for scheme in ("light", "dark"):
            ctx = b6.new_context(viewport={"width": 402, "height": 874}, device_scale_factor=2, is_mobile=True,
                                 has_touch=True, color_scheme=scheme)
            ctx.add_init_script(NO_TIP)
            ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE6}])
            pg = ctx.new_page()
            pg.goto(BASE6 + "/bloobtoob?show=everyone")
            pg.wait_for_timeout(400)
            spots = pg.evaluate("""() => { const c = (e, p) => getComputedStyle(e)[p], name = document.querySelector('.wt-name'),
                back = document.querySelector('.wt-back'), n = name.getBoundingClientRect(), k = back.querySelector('svg').getBoundingClientRect();
              return { name: [n.left, n.top - 8, n.right, n.bottom + 8], back: [k.left, k.top, k.right, k.bottom],
                       ink: c(name, 'color'), arrow: c(back, 'color'), ground: c(document.querySelector('.wt'), 'backgroundColor'),
                       card: c(back, 'backgroundColor') }; }""")
            png = pg.screenshot()
            if Image is not None:
                rgb = lambda s: tuple(int(v) for v in re.findall(r"[\d.]+", s)[:3])  # noqa: E731
                inks[scheme] = {"name": ink_rows(png, spots["name"], rgb(spots["ink"]), rgb(spots["ground"])),
                                "back": ink_rows(png, spots["back"], rgb(spots["arrow"]), rgb(spots["card"]))}
            ctx.close()
        b6.close()
finally:
    srv.shutdown()


def bar_ok(v):
    """The ☰ and the TV 18px apart, as Letters and the bell are; the two sides mirror each other; the wordmark in the
    middle with the same room either side, 40px or more; the page no wider than the phone; the rail's tab not drawn."""
    if not v or not all(v.get(k) for k in ("menu", "tv", "mark", "letters", "bell")) or v["wide"] > v["w"]:
        return False
    w = v["w"]
    left, right = v["mark"][0] - v["tv"][1], v["letters"][0] - v["mark"][1]
    return (abs((v["tv"][0] - v["menu"][1]) - 18) <= 0.5 and abs((v["bell"][0] - v["letters"][1]) - 18) <= 0.5
            and abs(v["menu"][0] - (w - v["bell"][1])) <= 0.5 and abs(v["tv"][0] - (w - v["letters"][1])) <= 0.5
            and abs(left - right) <= 1 and min(left, right) >= 40 and v["tab"] == "none")


check("THE TV AT THE TOP OF A PHONE, beside the ☰ (the owner's A, Dec 19), on phones 320, 360, 375 and 402px wide: the"
      " ☰ and the TV 18px apart, as Letters and the bell are; the two sides mirror each other; blooby. in the middle"
      " with the same room either side, 40px or more (beside Letters, on a 320px phone, the TV touched it); the page"
      " no wider than the phone; the rail's tab not drawn (a phone's bar keeps its five places)",
      all(bar_ok(fits.get(f"bar {w}")) for w in (320, 360, 375, 402)),
      json.dumps({k: v for k, v in fits.items() if k.startswith("bar")})[:700])
check("...and on a desk the rail has BloobToob's tab, drawn, under the Gallery",
      all(fits.get(f"desk tab {f}") == ["flex", "/explore"] for f in ("site", "dejavu")),
      json.dumps({k: v for k, v in fits.items() if k.startswith("desk")}))


def row_ok(v):
    return (v and v["alone"] and v["wide"] <= 402 and len(v["words"]) == 3 and all(w["side"] >= 8 for w in v["words"])
            and (not v["fits"] or all(w["side"] >= 13.5 for w in v["words"])))


check("Home's row is the pill alone, on phones 360, 375 and 402px wide, in this box's face and in CI's DejaVu Sans:"
      " each word whole in its option with 8px or more a side, and where the pill's own width fits, nothing gives"
      " way (verify_socialfollow 16's rule)",
      all(row_ok(fits.get(f"row {f} {w}")) for f in ("site", "dejavu") for w in (360, 375, 402)),
      json.dumps({k: v for k, v in fits.items() if k.startswith("row")})[:700])


def chip_ok(v, show):
    """A phone: the way back, the name after it, the chip at the right on the same line, saying which; the name and
    the chip 16px apart or more; the chip 44px tall and inside the screen; no pill; the page no wider."""
    if not v or not v["back"] or not v["name"] or not v["chip"] or v["pill"] or v["wide"] > v["w"]:
        return False
    word = {"following": "Following", "everyone": "Everyone", "moving": "Moving"}[show]
    return (v["said"] == word and v["name"]["l"] >= v["back"]["r"] and v["chip"]["l"] - v["name"]["r"] >= 16
            and abs(v["chip"]["m"] - v["back"]["m"]) <= 1 and abs(v["name"]["m"] - v["back"]["m"]) <= 1
            and v["chip"]["b"] - v["chip"]["t"] >= 44 and v["chip"]["r"] <= v["w"] - 12 + 0.5)


check("THE VIEWER'S TOP ON A PHONE (the owner's \"All yes\", Dec 19): the way back, bloobtoob. after it, and one chip"
      " at the right saying what you are watching, all on one line, on phones 360, 375 and 402px wide, in both faces,"
      " for each of the three (Following the widest): the name and the chip 16px apart or more, the chip 44px tall"
      " and inside the screen, no pill, the page no wider than the phone",
      all(chip_ok(tops.get(f"{f} {w} {s}"), s) for f in ("site", "dejavu") for w in (360, 375, 402)
          for s in ("following", "everyone", "moving")),
      json.dumps({k: v for k, v in tops.items() if " 4" in k or " 3" in k})[:700])


def pill_ok(v):
    """Room for all three: the pill on the middle of the screen (over the drawing's middle), clear of the name by
    12px or more, on the way back's line; no chip."""
    return (v and v["pill"] and not v["chip"] and abs(v["pill"]["c"] - v["w"] / 2) <= 0.5
            and v["pill"]["l"] - v["name"]["r"] >= 12 and abs(v["pill"]["m"] - v["back"]["m"]) <= 1 and v["wide"] <= v["w"])


check("...where there is room for all three (640px wide and a desk's 1280), in both faces: the pill, on the middle of"
      " the screen, where the drawing's middle is (it stood 5px left of it), clear of the name by 12px or more; no"
      " chip; no page error",
      all(pill_ok(tops.get(f"{f} {w} everyone")) for f in ("site", "dejavu") for w in (640, 1280)) and not errs6,
      json.dumps({k: v for k, v in tops.items() if " 640 " in k or " 1280 " in k})[:600] + f" errors: {errs6[:2]}")
check("...and bloobtoob.'s ink stands on the way back's line, as painted, light and dark: the middle of its ink within"
      " 1px of the arrow's",
      Image is not None and all(v.get("name") and v.get("back")
                                and abs((v["name"][0] + v["name"][1]) / 2 - (v["back"][0] + v["back"][1]) / 2) <= 1
                                for v in inks.values()) and len(inks) == 2,
      "Pillow is not installed" if Image is None else json.dumps(inks))


# ---------------------------------------------------------------------- 7
print("\n7 — IN USE: the TV's tip, once, and the chip's three")
srv = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE7 = f"http://{HOME}:{srv.server_port}"
TIPW = """() => { const t = document.querySelector('[data-tv-tip]'); if (!t) return null; const r = t.getBoundingClientRect();
  const at = !t.hidden && r.width ? document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2) : null;
  let kept = null; try { kept = localStorage.getItem('blooby.tvTip'); } catch (e) {}
  return { hidden: t.hidden, up: t.classList.contains('is-up'), words: t.textContent.trim(), kept,
           through: at ? !t.contains(at) : null, opacity: +getComputedStyle(t).opacity }; }"""
CHIPW = """() => { const c = document.querySelector('[data-wt-chip]'), s = document.querySelector('[data-wt-shows]');
  return { open: c.getAttribute('aria-expanded'), hidden: s.hidden, focus: document.activeElement === c ? 'chip'
             : (document.activeElement && document.activeElement.closest('[data-wt-shows]') ? document.activeElement.textContent.trim() : 'other'),
           items: [...s.querySelectorAll('a')].map(a => [a.textContent.trim(), a.getAttribute('href'), a.hasAttribute('aria-current'),
                                                       !!a.querySelector('.fo-check')]),
           url: location.pathname + location.search, said: c.innerText.trim() }; }"""
tip7, chip7, errs7 = {}, {}, []
try:
    with sync_playwright() as pw:
        b7 = pw.chromium.launch()
        # THE TIP: a phone, the first time; then a reload; then the Gallery
        ctx = b7.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
        ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE7}])
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs7.append(str(e)))
        pg.goto(BASE7 + "/")
        pg.wait_for_timeout(150)
        tip7["early"] = pg.evaluate(TIPW)
        pg.wait_for_timeout(1300)
        tip7["up"] = pg.evaluate(TIPW)
        pg.touchscreen.tap(120, 28)     # the top's empty middle-left, between the TV and the wordmark
        pg.wait_for_timeout(500)
        tip7["tapped"] = pg.evaluate(TIPW)
        pg.goto(BASE7 + "/")
        pg.wait_for_timeout(1500)
        tip7["again"] = pg.evaluate(TIPW)
        pg.goto(BASE7 + "/explore")
        pg.wait_for_timeout(1500)
        tip7["gallery"] = pg.evaluate(TIPW)
        ctx.close()
        # ...left alone, it goes by itself
        ctx = b7.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
        ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE7}])
        pg = ctx.new_page()
        pg.goto(BASE7 + "/explore")
        pg.wait_for_timeout(1500)
        tip7["alone_up"] = pg.evaluate(TIPW)
        pg.wait_for_timeout(6500)
        tip7["alone_later"] = pg.evaluate(TIPW)
        ctx.close()
        # ...never on a desk, where the rail says BloobToob
        ctx = b7.new_context(viewport={"width": 1280, "height": 860})
        ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE7}])
        pg = ctx.new_page()
        pg.goto(BASE7 + "/")
        pg.wait_for_timeout(1500)
        tip7["desk"] = pg.evaluate(TIPW)
        ctx.close()
        # ...and never for somebody who joined after the move: the TV is there, and no tip under it
        ctx = b7.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
        ctx.add_cookies([{"name": COOKIE, "value": late_cookie, "url": BASE7}])
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs7.append(str(e)))
        LATE = """() => { const tv = document.querySelector('header.top .top-tv'), r = tv && tv.getBoundingClientRect();
          let kept = null; try { kept = localStorage.getItem('blooby.tvTip'); } catch (e) {}
          return { tv: !!(r && r.width > 0 && r.height > 0), tip: document.querySelectorAll('[data-tv-tip], .tv-tip').length, kept,
                   said: /lives here now/.test(document.body.innerText) }; }"""
        pg.goto(BASE7 + "/")
        pg.wait_for_timeout(1500)
        tip7["late_home"] = pg.evaluate(LATE)
        pg.goto(BASE7 + "/explore")
        pg.wait_for_timeout(1500)
        tip7["late_gallery"] = pg.evaluate(LATE)
        ctx.close()
        # THE CHIP: a phone, a finger, then a keyboard
        ctx = b7.new_context(viewport={"width": 402, "height": 874}, is_mobile=True, has_touch=True)
        ctx.add_init_script(NO_TIP)
        ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE7}])
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: errs7.append(str(e)))
        pg.goto(BASE7 + "/bloobtoob?show=everyone")
        pg.wait_for_timeout(400)
        chip7["at_first"] = pg.evaluate(CHIPW)
        pg.tap("[data-wt-chip]")
        pg.wait_for_timeout(450)
        chip7["opened"] = pg.evaluate(CHIPW)
        pg.touchscreen.tap(200, 600)
        pg.wait_for_timeout(450)
        chip7["outside"] = pg.evaluate(CHIPW)
        pg.focus("[data-wt-chip]")
        pg.keyboard.press("ArrowDown")
        pg.wait_for_timeout(300)
        chip7["key_open"] = pg.evaluate(CHIPW)
        pg.keyboard.press("ArrowDown")
        pg.wait_for_timeout(100)
        chip7["key_next"] = pg.evaluate(CHIPW)
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(450)
        chip7["escaped"] = pg.evaluate(CHIPW)
        pg.tap("[data-wt-chip]")
        pg.wait_for_timeout(450)
        try:
            with pg.expect_navigation(timeout=8000):
                pg.tap("[data-wt-shows] a[href$='show=moving']")
        except Exception:  # noqa: BLE001 -- not gone: the row says where it is
            pass
        pg.wait_for_timeout(400)
        chip7["picked"] = pg.evaluate(CHIPW)
        ctx.close()
        b7.close()
finally:
    srv.shutdown()
    switch(ABSENT)

T = tip7
check("THE TV'S TIP (the owner's \"All yes\", Dec 19), the first time on a phone: not at once, but a moment on it is"
      " up, saying \"BloobToob lives here now: drawings, one after another.\", kept on the phone as it shows; a tap"
      " goes through it to what is under it",
      bool(T.get("early")) and T["early"]["hidden"] and bool(T.get("up")) and T["up"]["up"] and not T["up"]["hidden"]
      and T["up"]["words"] == "BloobToob" + TIP and T["up"]["kept"] == "1" and T["up"]["through"] is True,
      json.dumps({k: T.get(k) for k in ("early", "up")}))
check("...a touch anywhere puts it away; a reload never shows it again, nor does the Gallery; left alone it goes by itself; a desk never shows it",
      bool(T.get("tapped")) and T["tapped"]["hidden"] and T.get("again", {}).get("hidden") is True
      and T.get("gallery", {}).get("hidden") is True and T.get("alone_up", {}).get("up") is True
      and T.get("alone_later", {}).get("hidden") is True and T.get("desk", {}).get("hidden") is True
      and T["desk"].get("kept") is None, json.dumps({k: T.get(k) for k in ("tapped", "again", "gallery", "alone_up", "alone_later", "desk")})[:700])
check("...AND IT IS FOR PEOPLE WHO KNEW WHERE THE FEED'S WAY IN WAS (the owner's yes, Dec 24: somebody new was told"
      " \"BloobToob lives here now\" on their first look at Home): somebody who joined once it had moved has the TV"
      " at the top of a phone's Home and Gallery, no tip in either page, nothing said of a move, and nothing kept",
      all(T.get(k) == {"tv": True, "tip": 0, "kept": None, "said": False} for k in ("late_home", "late_gallery")),
      json.dumps({k: T.get(k) for k in ("late_home", "late_gallery")}))
C = chip7
three = [["Following", "/bloobtoob?show=following", False, False], ["Everyone", "/bloobtoob?show=everyone", True, True],
         ["Moving", "/bloobtoob?show=moving", False, False]]
check("THE CHIP: closed at first; a tap opens Following, Everyone and Moving under it, each going there, the one you"
      " are on (Everyone) marked and ticked; a tap anywhere else closes them and goes nowhere",
      C.get("at_first", {}).get("open") == "false" and C["at_first"]["hidden"] is True
      and C.get("opened", {}).get("open") == "true" and C["opened"]["hidden"] is False and C["opened"]["items"] == three
      and C.get("outside", {}).get("open") == "false" and C["outside"]["url"] == "/bloobtoob?show=everyone",
      json.dumps({k: C.get(k) for k in ("at_first", "opened", "outside")})[:700])
check("...a keyboard: ↓ on the chip opens them on the one you are on, ↓ moves to the next, Esc closes them and goes"
      " back to the chip; picking Moving goes there, and the chip says Moving; no page error",
      C.get("key_open", {}).get("open") == "true" and C["key_open"]["focus"] == "Everyone"
      and C.get("key_next", {}).get("focus") == "Moving" and C.get("escaped", {}).get("open") == "false"
      and C["escaped"]["focus"] == "chip" and C.get("picked", {}).get("url") == "/bloobtoob?show=moving"
      and C["picked"]["said"] == "Moving" and not errs7,
      json.dumps({k: C.get(k) for k in ("key_open", "key_next", "escaped", "picked")})[:600] + f" errors: {errs7[:2]}")


bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + (f"  FAILURES: {', '.join(r[1] for r in bad)}" if bad else ""))
raise SystemExit(1 if bad else 0)
