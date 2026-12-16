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

No browser and no server: the app in-process, on a fresh SQLite file brought
up by both chains as a deploy brings it up, asked through Flask's test client.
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
           SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
TITLE = "Blooby — Draw, Animate & Share"
DESCRIPTION = "Draw on Blooby, watch each stroke play back, and make flipbooks to share with friends."
HEADLINE = "Drawings that draw themselves"


# ---------------------------------------------------------------------- 1
print("\n1 — ONE SOURCE: no page, script or module of the site types either name where a person reads it")
NAME = re.compile(r"(?<![A-Za-z0-9_])Blooby(?![A-Za-z0-9_])")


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
check("the site's templates, its Python and its scripts type neither name where a person reads it: each is said"
      " from social/brand.py (comments, docstrings and internal names such as window.BloobySplash aside)",
      not typed, ", ".join(typed[:8]))
_brand = (ROOT / "social" / "brand.py").read_text(encoding="utf-8")
check("social/brand.py holds the five values, each its own: app_name, mascot_name, public_website, tagline and"
      " title_suffix",
      all(re.search(rf"^\s+{k}: str = ", _brand, re.M)
          for k in ("app_name", "mascot_name", "public_website", "tagline", "title_suffix")), _brand[:120])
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
                                       "SKRIBL_RATE_MAX_POSTS", "SKRIBL_RATE_MAX_ATTEMPTS")})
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

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + (f"  FAILURES: {', '.join(r[1] for r in bad)}" if bad else ""))
raise SystemExit(1 if bad else 0)
