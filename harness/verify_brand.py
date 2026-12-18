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
   ("/", as blooby.app serves it) and at /social/: one title, "Blooby — Draw,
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
   v3, Dec 16: "Only one label is being tested"). The full-screen feed's way
   in, on Home and the Gallery, and the viewer's tab and heading say Flows
   while the app's BLOOBTOOB_PREVIEW is absent, and BloobToob, with its TV,
   only while it is a Python True; nothing else turns it on. Signed out, the
   Gallery has no way in and the viewer sends you Home, either way; the
   addresses, old and new, do not change; an empty feed keeps its way in;
   and taken off again, every word is Flows. LIVE SINCE DEC 16 (the owner:
   "I want bloobtoob live"): the app as app.py makes it has the switch on.
6. IT FITS A PHONE. With the switch on, Home's row on a 402px phone, in this
   box's face and in CI's DejaVu Sans, holds the rule verify_socialfollow 16
   holds Flows to: the page never wider than the phone, the pill and the way
   in on one line 8px apart or more, the way in whole, with its TV (the
   owner, Dec 16: "I think you can fit the tv on the bloobtoob button"), and
   44px tall, each of the pill's words whole with 8px or more a side, and
   where the pill's own width fits, nothing giving way; under 390px the way in takes the next
   line, whole, with its TV; the Gallery's keeps its TV and its size.

No server of the harness's: the app in-process, on a fresh SQLite file
brought up by both chains as a deploy brings it up, asked through Flask's
test client; for section 6 alone, the same app served on a port of its own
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
      " title_suffix; and the feed's two, flows_name and flows_preview_name",
      all(re.search(rf"^\s+{k}: str = ", _brand, re.M)
          for k in ("app_name", "mascot_name", "public_website", "tagline", "title_suffix",
                    "flows_name", "flows_preview_name")), _brand[:120])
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
root, social_home = read("/"), read("/social/")
check("the homepage as blooby.app sends it (\"/\" at a home address, which goes to /social/, as a link's preview"
      " follows it): one title, \"Blooby — Draw, Animate & Share\"; one meta description, the brief's; Open Graph and"
      " Twitter card tags from the same title and description, og:site_name Blooby and og:url the public website",
      hop.status_code == 302 and hop.headers.get("Location", "").endswith("/social/") and homepage_ok(root),
      f"/ {hop.status_code} -> {hop.headers.get('Location')}; "
      + json.dumps({k: root[k] for k in ("status", "titles", "meta")})[:500])
check("...the visible headline, \"Drawings that draw themselves\" (its last two words under the hand's flourish)",
      root["h1"] == HEADLINE and 'class="hand-words">draw themselves<' in root["html"], repr(root["h1"]))
check("...and the same at /social/, the site's own address for it", homepage_ok(social_home)
      and social_home["h1"] == HEADLINE, json.dumps({k: social_home[k] for k in ("status", "titles")}))
gallery, signin = read("/social/explore"), read("/social/signin")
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
r2, sg2, gal2, pad2 = read("/"), read("/social/signin"), read("/social/explore"), read("/skribl-pad")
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
r3, sg3 = read("/"), read("/social/signin")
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
print("\n5 — THE NAME ON TRIAL, ONLY BEHIND ITS SWITCH (the owner's notes v3)")
import base64  # noqa: E402
import secrets  # noqa: E402
from datetime import datetime, timezone  # noqa: E402
from social.models import Person, new_person_id  # noqa: E402
from social.security import COOKIE  # noqa: E402

# Flows' way in as main drew it before the notes, byte for byte: the switch
# off draws it so still.
WAS = ('<div class="wt-row">\n<div class="fo-seg fo-home"', '</div><a class="wt-go" href="/social/flows"><svg class="ic"'
       ' viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/></svg>'
       '<span>Flows</span></a></div>')
PLAY = 'd="M8 5.5v13l10.5-6.5z"'               # Flows' play
TV = 'd="M 9.2,3.9 L 12.0,7.6 L 14.8,3.9"'      # the TV's antennae (social/_icons.html, tv)


def member(handle):
    """Somebody of the site's with nothing in their feed yet, and the cookie a
    sign-in would have set them (the site's own signer, security.sign_in's
    three fields)."""
    with app.app_context():
        sess = app.extensions["social"].session()
        now = datetime.now(timezone.utc)
        row = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=handle.title(),
                     user_handle=os.urandom(32), is_admin=False, session_gen=1, age_confirmed_at=now, created_at=now)
        sess.add(row)
        sess.commit()
        return app.extensions["social"].serializer.dumps(
            {"s": base64.urlsafe_b64encode(secrets.token_bytes(16)).rstrip(b"=").decode(), "p": row.public_id, "g": 1})


toob_cookie = member("toobsuite")


def switch(value):
    """The app's switch as given; ABSENT takes it away."""
    if value is ABSENT:
        app.config.pop(brand.PREVIEW, None)
    else:
        app.config[brand.PREVIEW] = value


ABSENT = object()


def ways(html):
    """Each way into the feed a page draws: (address, words, mark)."""
    out = []
    for href, inner in re.findall(r'<a class="wt-go" href="([^"]*)">(.*?)</a>', html, re.S):
        words = " ".join(re.sub(r"<[^>]+>", " ", inner).split())
        out.append((href.replace("&amp;", "&"), words, "tv" if TV in inner else "play" if PLAY in inner else None))
    return out


def seen(value, signed_in=True):
    """Home, the Gallery and the viewer as a page draws them, the switch as given."""
    switch(value)
    c = app.test_client()
    if signed_in:
        c.set_cookie(COOKIE, toob_cookie, domain=HOME)
    home = c.get("/social/", base_url=f"http://{HOME}")
    gal = c.get("/social/explore", base_url=f"http://{HOME}")
    view = c.get("/social/flows", base_url=f"http://{HOME}")
    html = home.get_data(as_text=True)
    row = re.search(r'<div class="wt-row"( data-bloobtoob)?>', html)
    vh = view.get_data(as_text=True)
    h1 = re.search(r'<h1 class="sr">([^<]*)</h1>', vh)
    title = re.search(r"<title>([^<]*)</title>", vh)
    return {"status": [home.status_code, gal.status_code, view.status_code],
            "view_to": view.headers.get("Location"), "home": ways(html), "gallery": ways(gal.get_data(as_text=True)),
            "row": None if row is None else bool(row.group(1)), "title": title and title.group(1).strip(),
            "h1": h1 and h1.group(1).strip(), "was": all(w in html for w in WAS)}



# LIVE (the owner, Dec 16: "I want bloobtoob live"): the app as app.py makes
# it, before anything here touches the switch, has it on.
made = app.config.get(brand.PREVIEW)
check("LIVE: the app as app.py makes it has the switch on, a Python True, so the site says BloobToob (the owner,"
      " Dec 16: \"I want bloobtoob live\")", made is True, repr(made))
off = seen(ABSENT)
check("the switch off (no BLOOBTOOB_PREVIEW), a person with nothing in their feed yet: Home's way in and the Gallery's"
      " say Flows with its play, Home's drawn byte for byte as before the notes, and the viewer's tab and heading say"
      " Flows (\"Flows — Blooby\")",
      off["status"] == [200, 200, 200] and off["home"] == [("/social/flows", "Flows", "play")]
      and off["gallery"] == [("/social/flows?show=everyone", "Flows", "play")] and off["row"] is False and off["was"]
      and off["title"] == "Flows — Blooby" and off["h1"] == "Flows", json.dumps(off)[:500])
on = seen(True)
check("the switch on (a Python True): both ways in say BloobToob with the TV for its play, Home's row marked for its"
      " room on a phone, their addresses as they were; the viewer's tab \"BloobToob — Blooby\" and its heading"
      " BloobToob",
      on["status"] == [200, 200, 200] and on["home"] == [("/social/flows", "BloobToob", "tv")]
      and on["gallery"] == [("/social/flows?show=everyone", "BloobToob", "tv")] and on["row"] is True
      and on["title"] == "BloobToob — Blooby" and on["h1"] == "BloobToob", json.dumps(on)[:500])
c5 = app.test_client()
c5.set_cookie(COOKIE, toob_cookie, domain=HOME)
old_hop = c5.get("/social/watch?show=everyone", base_url=f"http://{HOME}")
more = c5.get("/social/flows/more?show=everyone", base_url=f"http://{HOME}")
old_more = c5.get("/social/watch/more?show=everyone", base_url=f"http://{HOME}")
check("...and the addresses do not move: the old /social/watch still lands on /social/flows with what it asked for,"
      " and both pages' next answer",
      old_hop.status_code == 302 and old_hop.headers.get("Location", "").endswith("/social/flows?show=everyone")
      and more.status_code == 200 and old_more.status_code == 200 and "html" in (more.get_json() or {}),
      f"{old_hop.status_code} {old_hop.headers.get('Location')} {more.status_code} {old_more.status_code}")
almost = {repr(v): seen(v) for v in ("true", "True", 1, "1", "yes")}
check("nothing but a Python True turns it on: \"true\", \"True\", 1, \"1\" and \"yes\" all say Flows",
      all(v["home"] == off["home"] and v["gallery"] == off["gallery"] and v["row"] is False and v["h1"] == "Flows"
          for v in almost.values()), json.dumps({k: (v["home"], v["h1"]) for k, v in almost.items()})[:400])
out_on = seen(True, signed_in=False)
out_off = seen(ABSENT, signed_in=False)
check("signed out, either way: no way in on Home or the Gallery, and the viewer sends you Home",
      all(v["home"] == [] and v["gallery"] == [] and v["status"][2] == 302
          and (v["view_to"] or "").rstrip("/").endswith("/social") for v in (out_on, out_off)),
      json.dumps({"on": out_on, "off": out_off})[:400])
again = seen(ABSENT)
check("...and switched off again, every word is Flows, as before it was on",
      {k: again[k] for k in ("home", "gallery", "row", "title", "h1", "was")}
      == {k: off[k] for k in ("home", "gallery", "row", "title", "h1", "was")}, json.dumps(again)[:300])


# ---------------------------------------------------------------------- 6
print("\n6 — IT FITS A PHONE, the switch on, in this box's face and in CI's")
import threading  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)   # its request log, not ours
switch(True)
srv = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=srv.serve_forever, daemon=True).start()
BASE6 = f"http://{HOME}:{srv.server_port}"
DEJAVU = ("document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style');"
          " s.textContent = ':root { --font: \"DejaVu Sans\" !important; } body { font-family: \"DejaVu Sans\" !important; }';"
          " document.head.appendChild(s); });")
# verify_socialfollow 16's reading of Home's row, read off the words (a Range
# over each), never the pill's box; and the way in's own height, words and TV.
FIT = """() => { const p = document.querySelector('[data-home-pill]'), g = document.querySelector('.wt-go');
  const r1 = (n) => Math.round(n * 10) / 10;
  const words = (pill) => [...pill.children].filter(o => o.matches('button, a')).map(o => {
    const t = [...o.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
    const rg = document.createRange(); rg.selectNodeContents(t); const w = rg.getBoundingClientRect(), b = o.getBoundingClientRect();
    return { word: t.textContent.trim(), side: r1(Math.min(w.left - b.left, b.right - w.right)) }; });
  const z = g.getBoundingClientRect(), tv = g.querySelector('.ic');
  const way = { text: g.innerText.trim(), h: r1(z.height), right: r1(z.right), font: getComputedStyle(g).fontSize,
                tv: !!tv && getComputedStyle(tv).display !== 'none' && tv.getBoundingClientRect().width > 0 };
  const wide = document.documentElement.scrollWidth;
  if (!p) return { wide, way };
  const a = p.getBoundingClientRect(), row = p.parentElement;
  const room = row.getBoundingClientRect(), gap = parseFloat(getComputedStyle(row).columnGap) || 0;
  p.style.minWidth = 'max-content'; const own = p.getBoundingClientRect().width; p.style.minWidth = '';
  return { wide, way, line: Math.abs(a.top - z.top) < 30, below: r1(z.top - a.bottom), gap: r1(z.left - a.right),
           flows: r1(room.right - z.right), fits: own + gap + z.width <= room.width + 0.5, words: words(p) }; }"""
fits, errs6 = {}, []
try:
    with sync_playwright() as pw:
        b6 = pw.chromium.launch()
        for face in ("site", "dejavu"):
            for width in (402, 375):
                ctx = b6.new_context(viewport={"width": width, "height": 874}, is_mobile=True, has_touch=True)
                if face == "dejavu":
                    ctx.add_init_script(DEJAVU)
                ctx.add_cookies([{"name": COOKIE, "value": toob_cookie, "url": BASE6}])
                pg = ctx.new_page()
                pg.on("pageerror", lambda e: errs6.append(str(e)))
                for path, key in (("/social/", "home"), ("/social/explore", "gallery")):
                    pg.goto(BASE6 + path)
                    pg.wait_for_timeout(300)
                    fits[f"{face} {width} {key}"] = pg.evaluate(FIT)
                ctx.close()
        b6.close()
finally:
    srv.shutdown()
    switch(ABSENT)


def home_fits(v, width):
    if not v or v["wide"] > width or len(v.get("words") or []) != 3 or any(w["side"] < 8 for w in v["words"]):
        return False
    if v["way"]["text"] != "BloobToob" or v["way"]["h"] < 44 or v["way"]["right"] > width + 0.5:
        return False
    if width >= 390:
        # ITS TV FITS (the owner, Dec 16, of the live row on a phone: "I think you can fit the tv on the
        # bloobtoob button, can't you?", then "yes"): at 402px BloobToob draws its TV, and the rule holds.
        return (v["line"] and v["gap"] >= 8 and v["flows"] >= -0.5 and v["way"]["tv"]
                and (not v["fits"] or all(w["side"] >= 13.5 for w in v["words"])))
    return not v["line"] and v["below"] >= 0 and v["way"]["tv"] and all(w["side"] >= 13.5 for w in v["words"])


check("Home's row on a 402px phone, the switch on, in this box's face and in CI's DejaVu Sans: the page no wider than"
      " the phone; the pill and BloobToob on one line, 8px apart or more, BloobToob whole, with its TV, and 44px tall; each of the"
      " pill's words whole in its option with 8px or more a side, and where the pill's own width fits, nothing gives"
      " way (verify_socialfollow 16's rule for Flows)",
      all(home_fits(fits.get(f"{f} 402 home"), 402) for f in ("site", "dejavu")),
      json.dumps({k: v for k, v in fits.items() if "402 home" in k})[:600])
check("...under 390px (a 375px phone), the pill keeps its line whole and BloobToob takes the next, whole, with its TV",
      all(home_fits(fits.get(f"{f} 375 home"), 375) for f in ("site", "dejavu")),
      json.dumps({k: v for k, v in fits.items() if "375 home" in k})[:600])
check("...and the Gallery's way in keeps its TV and its 15px, on both phones and in both faces, the page no wider"
      " than the phone; no page error",
      all((v := fits.get(k)) and v["way"]["tv"] and v["way"]["font"] == "15px" and v["way"]["h"] >= 44
          and v["wide"] <= int(k.split()[1]) for k in fits if k.endswith("gallery")) and len(fits) == 8 and not errs6,
      json.dumps({k: v["way"] for k, v in fits.items() if k.endswith("gallery")})[:400] + f" errors: {errs6[:2]}")

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + (f"  FAILURES: {', '.join(r[1] for r in bad)}" if bad else ""))
raise SystemExit(1 if bad else 0)
