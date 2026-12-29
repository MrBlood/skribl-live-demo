"""Comments on the Skribl site (phase 2, comments; docs/SOCIAL-SITE.md "Built:
phase 2, comments"), through the demo's own server, with Chromium's virtual
authenticator for the site's people.

  1. THE SECTION: a post nobody has commented on has no heading over
     nothing; the answer bar's line, "Say something…", opens the box (folded
     away until asked for: a phone's sheet, "Say something to Juno": their
     face, "Say something, or draw it…", Draw, Flip, Post); signed out, the
     comments are readable under their small label ("1 comment") and the
     line raises "Say something?"; Post with nothing written or drawn says
     so and sends nothing.
  2. COMMENTING, NEWEST FIRST: the box sends the words (tidied, as a post's);
     the new comment fades in at the top, the count with it; its time is
     short ("now", "40m"); its row names the post and the person.
  3. REPLIES: Reply opens the box for the comment (a phone's sheet, "Reply
     to Theo"; a desk's fold under the conversation, "Reply to Theo…"), the
     comment keeping its place on the screen; replies sit under it oldest
     first; a reply to a reply sits under that reply (the comment thread,
     step 1); on a desk, Reply again and Esc fold it away, and under a long
     thread the page glides to it.
  4. THE ⋯ SHEET, "This comment" (the post's own choices): Copy link and
     Share…, then Delete comment on your own; somebody else's on your own
     post Remove from my post and Report this comment; anybody else's, and
     signed out, Report this comment.
  5. DELETE AND REMOVE: your own comment with replies under it keeps its
     place ("This comment was deleted", nobody's) and theirs stay, its room
     gliding to the place's line; on your own post anybody's is removed the
     same way ("removed"); one without replies goes; nobody else can; a
     place goes with the last reply under it.
  6. WHO MAY COMMENT: the token, signed in, not taken down, no block either
     way with the post's author (or, answering, the comment's), words tidied
     and checked as a post's, the flood limit.
  7. HIDDEN: a block either way, or a person taken down: their comments, and
     the answers under them, neither shown nor counted, on the post's page
     and on Home's card.
  8. REPORTED AND TAKEN DOWN: Report this comment, a post's reasons, into the
     site's queue; Your Reports' comment card (its words, whose, a link to
     it); Take it down hides it from everybody but its author, who sees the
     note; Keep it hides nothing.
  9. DELETING A POST OR AN ACCOUNT takes its comments; an account's own with
     somebody's reply under them keep their places, in code (shown with the
     database's cascade off).
 10. LOAD MORE: twenty comments a page, the next in place, none twice.
 11. HOME'S CARD: how many comments beside the plays, "N comments", a way to
     them; at none the icon alone, "Comment" (the owner's yes, Nov 12).
 12. ON A DESK: the answer bar beside the drawing, 18px under the time-and-
     plays line, the comments 30px under it, the faint pen line between (Dec 3; no Make your own between,
     since Nov 14; no strip where nothing is drawn back, since Nov 20); the
     box opening in the bar's own place.
 13. THE NEW SCREENS: every word at 4.5:1 on what is painted behind it, every
     target 44px, every text field 16px: phone and desk, light and dark.
 14. A DRAWING ANSWER, IN THE BOX: Draw and Flip open Skribl's editor over
     the post in compose mode, no gallery tick; Add hands the drawing back
     into the box's own in-post player, Edit drawing reopens it, Remove takes
     it away.
 15. A DRAWING ANSWER, POSTED: unlisted through create_post, its id on the
     comment; alone, or as an answer; still (not even fetched) until tapped
     while the post's own drawing plays by itself; listed nowhere.
 16. A DRAWING GOES WITH ITS COMMENT: deleted, removed, its post deleted, its
     person's account deleted (Skribl's delete_post, as its author); a reply
     under a place keeps its own.
 17. A DRAWING ANSWER REPORTED AND TAKEN DOWN: its picture on Your Reports'
     card, what Skribl's own link page reported of it on the same card;
     withheld in Skribl with it.
 18. THE BOX WITH A DRAWING: words at 4.5:1, targets 44px; phone and desk,
     light and dark.
 19. NO PAGE ERRORS, NO CONSOLE ERRORS AND NO CSP VIOLATIONS (run last, after
     20 to 28).

COMMENTS ON EVERY DRAWING (the owner's yes, Nov 12): a drawing shown outside
a post (made in the Pad, shown in the gallery: /b/<id>) has them too.
 20. ITS PAGE HAS THE SECTION: the box, a comment on the drawing (its row on
     the drawing, whose it is kept), signed out readable, Load more.
 21. ANSWERS AND DRAWING ANSWERS on a drawing: one level deep; the real Pad
     over its page; unlisted through create_post.
 22. THE ⋯, DELETE AND REMOVE: by its author, and by the drawing's owner.
 23. BLOCKS AND TAKEDOWNS: a block between commenters, or either way with the
     drawing's maker; a person, the drawing, or its maker taken down.
 24. THE DRAWING DELETED: through the site its comments go, in code; in the
     Library its page goes, and its comments with it, and its tile in More
     from its maker.
 25. THE ACCOUNT DELETED: every comment on its drawings, and its words on
     others' (a comment of theirs with a reply under it its place), in code
     (shown with the database's cascade off).
 26. REPORTED AND TAKEN DOWN on a drawing; the row under it on its own page
     counts its comments (Home's card did until the map's step 3: Home is
     posts only).
 27. THE CHAIN on a populated database: on a post or a drawing, exactly one;
     and back down.
 28. THE NEW SCREENS on a drawing's page: words at 4.5:1, targets 44px, text
     fields 16px; phone and desk, light and dark.

THE COMMENT BOX IS NOT A CARD SITTING THERE (the owner, Nov 13: "The comment
needs to be an icon not a card. It takes up too much room sitting there"),
AND ONE LINE OPENS IT: THE ANSWER BAR (the Calm Post Page; the owner's "All
yes to everything. Make it smart and beautiful", Nov 20, of a page that
"seems busy and disorganized" with nothing under it):
 29. THE ANSWER BAR: a line that looks like a field and is a button, "Say
     something…", 44px, its words 16px and 4.5:1 off the pixels, Draw back
     beside it, nothing of the old way on the page; a phone: fixed on the
     bottom bar, 60px, your face; a desk: in the column, 18px under the
     date, and THE LINE BECOMES THE BOX (the bar unseen and out of reach
     under it, back on Esc); the box folded away (no room, unseen, nothing
     focusable); nobody who may not comment offered it.
 30. A PHONE: the box rises on Make's sheet, ready (read on every frame, the
     page under it still and inert); the dimmed page, a drag down or Esc puts
     it away, keeping the words; on a keyboard (stood in) it rides above it;
     Draw opens the Pad over it, and the page stays inert behind it after.
 31. A DESK: the box glides open in the line's own place (read on every
     frame: what is under it moves by the box's room less the line's 44px,
     the line fading away under it); Esc or a press elsewhere folds it away,
     keeping the words, the line back; the Pad over the page is not
     "elsewhere" (a press on it, and its ×, leave the box open).
 32. REPLY: a phone's sheet, "Reply to Theo" and Theo's words in a line; a
     desk's fold under the conversation, folding first from the bar's
     place, Reply again folding it; the page glides to it under a long thread.
 33. POSTED: the box goes as the comment comes, glowing in the landing's tint
     that fades; on a desk in step; "Posting…" on Post, no line growing the
     box; the box emptied once it has gone.
 34. SIGNED OUT, "Say something?" and Sign in back with the box open (#say,
     nothing posted, the address cleaned); NOTHING AT NONE (no heading, no
     "Say the first thing", no room taken) and the row's talk cloud opening
     the box then; the label coming with the first comment and going with
     the last.
 35. REDUCE MOTION: the sheet fades where it sits; a desk's box is put in
     place and fades; a posted comment too.
 36. A DRAWING'S OWN PAGE: the same.
 37. THE NEW SCREENS: every word at 4.5:1, targets 44px, fields 16px; phone
     and desk, light and dark.

THE COMMENT THREAD, step 1 (the owner's yes, Nov 17, to the Read More Replies
mock; docs/SOCIAL-SITE.md section 18):
 38. THE LOOK: every comment's words on the page, nothing drawn round them
     (ROWS, DRAWN APART, the owner's A, Dec 10), the name 15px in 600 and
     the time 14px, 12px from the face, an initial in a face not drawn yet,
     the count plain in its small label, the row under the words (Reply
     spelled out on a desk only, 44px), 20px before a new conversation
     (every other one on a band), 12px before a reply: read against their tokens, phone and
     desk, light and dark.
 39. THE LIST (the owner, Nov 17; Bluesky's way since Nov 18): a reply
     keeps the reply it answers; a list shows the direct replies, each with
     the count by its talk cloud (every reply under it the viewer may see)
     and its conversation followed down (47), a comment's room, the line
     straight; a tap on one opens its own page; a block hides a reply and
     everything under it, counted the same way.
 40. A COMMENT'S OWN PAGE: the way to it, it as big as a post, its answer
     bar ("Reply to Elio…") and its label ("2 replies to Elio");
     back where you were; signed out readable; hidden on the way is 404.
 41. REPLYING FROM A LIST: where that one's tree is closed, the count by
     its talk cloud takes the reply and glows; on a comment's own page the
     box replies to it and the reply lands last.
 42. COPY LINK gives the comment's own page; Delete on its own page goes to
     what it answered.
 43. DELETING A REPLY with replies under it keeps its place: they stay at
     every depth, their drawings with them.
 44. ACTIVITY lands where a reply shows (the page of what it answers); a
     reply under a hidden reply is nobody's row.
 45. DRAWINGS IN THE THREAD (the owner's B, Nov 17): a drawn comment's drawing
     under its name or its words, the whole row (the words' column) in every
     list, nothing drawn round it (the owner's A, Dec 10), still until
     tapped, a tap on it playing it, never opening its page; a drawn reply's
     own page, its drawing as big as a post's and playing by itself; a
     drawing on the way to it its still, 48px tall.
 46. A PLACE (the owner's yes, Nov 17, "the place stays"): a comment deleted
     with replies under it keeps its place, nobody's (its ring, "This reply
     was deleted", no bubble, no row); on the way, and as its own page,
     taking no reply; hidden with what hangs under it, never counted; the
     chain refuses to go down while one is there.

Bluesky's way with our look (the owner's yes, Nov 18, after the tree was
built, tried and set aside; docs/SOCIAL-SITE.md section 18):
 47. EACH CONVERSATION FOLLOWED DOWN: under each comment its first reply,
     the first reply to that, ten deep, in one column (every face the
     comment's), then "Read N more replies" to the tenth's own page; the
     line centred under the faces, no curve anywhere; the words' room at every depth; the
     count by each talk cloud (a second reply only counted); a tap opens a
     comment's own page, which lists its replies the same way; signed out
     the count alone; a reply to the last of a conversation continues it,
     to one whose first reply shows only counts, glowing; deleting counts
     down.
 48. THE COMMENT YOU OPENED (the owner's "Yes to c", Nov 18): on its own
     page the highlight's lilac behind it, from over its face to under its
     time, the page round it, the way's line stopping at its top edge (the
     owner: "just to purple square edge above"); the violet ring 3px round its face, 3:1 on
     the band as painted; every word on the band 4.5:1, its marks 3:1;
     "Replies to Elio" under it (a place's says Replies; a post's page
     Comments, no band, no ring); nothing moved: the parts in the page's
     order, a desk's words' column packed and a drawing in its own column.

 50. NOTHING THE KEYBOARD REACHES IS UNDER A BAR (the colour audit of Nov
     21, fix E): a post's page on a phone, where the answer bar stands on
     the bar, walked with Tab from its top to its foot; every stop read at
     nine points of it, and not one of them covered by either bar.

 51. ROWS, DRAWN APART (the owner's A, Dec 10; it took back THE BALLOON,
     DRAWN BY HAND of Nov 28 and the Pen Loop of Dec 3), EVERY OTHER
     CONVERSATION ON A BAND (the owner's D, Dec 10): no balloon, nothing
     round a comment's words, 12px from its face; a drawing the whole row,
     before and after it plays; the first conversation on the band, then
     every other one, its replies with it, the Gallery tiles' colour, 1.03 to
     1.15:1 from the page as painted, no pen line; the thread's line 4px
     under a face and 4px above the next, centred under them, its run drawn
     by hand and swaying a third of a pixel as painted (0.15 to 0.5px),
     never kinking, the piece into a face straight; the same with no script;
     a landing's glow on the band's shape and a quiet line inside it; High
     Contrast the line in the mode's ink.
 54. THREE TAPS FOR A DRAWING IN A COMMENT (the owner's yes, Dec 12): Draw,
     Done, Post; the sheet's choices lines under the drawing, each a Change
     opening the sheet, which says comment; Flip's Add the same.
 55. ITS WRAPPING PAPER, A LINE OF ITS OWN (the owner's "C for the wrapper",
     Dec 12): "Wrapping paper: none · Add" under Before Play, opening the
     sheet already on its papers; Kraft picked, the line names it and Before
     Play steps aside; posted, the comment's drawing carries the paper.
 56. WHO CAN COMMENT (B06: the owner's "Yes to all", Dec 18, to its mock's
     B): her pill in her own post's ⋯, between who can draw back and who can
     quote, and in Settings' New posts start as; the site refuses a comment,
     a reply or a drawing from whom she doesn't let (403, comment_by), hers
     always; the comments it has stay; where Say something was, a quiet line
     ("People Wren follows can comment.", "Comments on this post are off.",
     signed out too), no face, no Reply; on her own page one quiet line with
     Change while it is not Everyone; never on an art post.
 57. A POST'S PAGE ON A DESK (the owner's "I guess E on the spacing", Dec 22,
     to five ways): the drawing in the middle of what the panel leaves, the
     same room either side to half a pixel at three windows, as large as 76%
     of the window or its room allows, never cut; the panel at the page's
     right edge on the menu's own ground, down to the window's foot; the
     drawing stays put while the comments are read; full screen fills the
     screen; as many dots as the screen has; a quote's original in the
     middle; a page with nothing to show, and a phone, as they were; what the
     page says when something fails in the window, under the drawing.

SOCIALCOMMENTS_PART=<n>[,<m>] runs those sections only (calibration); a
section makes the people it needs. Every row was shown red by breaking one
part and green as built: DECISIONS.md, "Comments at /social", "Comments on
every drawing" and "The comment box is an icon".
"""
import base64
import json
import math
import os
import re
import secrets
import socket
import sqlite3
import owndb
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from http.cookiejar import CookieJar
from pathlib import Path

from assertions import make_check

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "harness"))
sys.path.insert(0, str(ROOT / "harness" / "tools"))
PART = os.environ.get("SOCIALCOMMENTS_PART", "")
results = []
check = make_check(results, with_detail=True)


def part(n, label):
    if PART and str(n) not in PART.split(","):
        return False
    print(f"\nSOCIALCOMMENTS {n} — {label}")
    return True


def steps(fn):
    """A row's steps: (what they gave, None), or ({}, what stopped them), so a
    control that is not there fails its own row and the next row still runs."""
    try:
        return fn(), None
    except Exception as exc:  # noqa: BLE001
        return {}, (str(exc).splitlines() or [repr(exc)])[0][:160]


def stopped(n, exc):
    """A section whose steps could not go on (a control not there, a sheet
    that never rose) says so as a red row, and the run goes on to the next."""
    check(f"section {n} ran to its end", False, str(exc).splitlines()[0][:200] if str(exc) else repr(exc))


try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence comments work.")
    raise SystemExit(77)
try:
    import webauthn  # noqa: F401  -- the site's own dependency (constraints.txt)
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc} (pip install -r constraints.txt --require-hashes)")
    raise SystemExit(77)


import artdraw  # noqa: E402  -- a real pen in the real Pad (harness/tools)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


# ---- the demo's own server, with what the site's people need -------------------
TMP = tempfile.mkdtemp(prefix="socialcomments-")
DB = os.path.join(TMP, "site.db")
OWN = owndb.fresh(DB)
LOG = os.path.join(TMP, "server.log")
PORT = free_port()
BASE = f"http://localhost:{PORT}"
FIRST = "first-" + secrets.token_urlsafe(18)
ENV = dict(os.environ, DATABASE_URL=OWN.url, SECRET_KEY="verify-socialcomments-" + secrets.token_hex(8),
           SKRIBL_CSRF_PROTECT="1", SKRIBL_SOCIAL_FIRST_INVITE=FIRST, SKRIBL_STAND_IN="0",
           SKRIBL_TRUSTED_PROXIES="1", SKRIBL_RATE_MAX_POSTS="100000", SKRIBL_RATE_MAX_ATTEMPTS="100000")
for k in ("SKRIBL_SOCIAL", "SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_DEMO_IDENTITY",
          "SKRIBL_DEMO_LOGIN_KEY", "SKRIBL_SOCIAL_HOSTS", "SKRIBL_SQLITE_FOREIGN_KEYS"):
    ENV.pop(k, None)
subprocess.run([sys.executable, "-c", "from app import app, db; app.app_context().push(); db.create_all()"],
               cwd=ROOT, env=ENV, check=True, capture_output=True, timeout=120)
_logf = open(LOG, "w")
SERVER = subprocess.Popen([sys.executable, "-m", "flask", "--app", "app", "run", "--port", str(PORT), "--no-reload"],
                          cwd=ROOT, env=ENV, stdout=_logf, stderr=subprocess.STDOUT)


def _stop():
    SERVER.terminate()
    try:
        SERVER.wait(10)
    except subprocess.TimeoutExpired:
        SERVER.kill()


import atexit  # noqa: E402
atexit.register(_stop)
for _ in range(120):
    try:
        with urllib.request.urlopen(BASE + "/api/skribls?limit=1", timeout=2) as r:
            if r.status == 200:
                break
    except Exception:
        time.sleep(0.25)
else:
    print(f"server on {PORT} did not answer; {open(LOG).read()[-800:]}")
    raise SystemExit(1)

PHONE = dict(viewport={"width": 402, "height": 874}, device_scale_factor=1, is_mobile=True, has_touch=True)
DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
ERRS = []
WATCH = ("document.addEventListener('securitypolicyviolation', e => "
         "(window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));")
_addr = [0]


def address():
    _addr[0] += 1
    return f"10.{80 + _addr[0] // 250}.{_addr[0] % 250}.9"


def db(sql, args=()):
    con = OWN.connect()
    try:
        return con.execute(sql, args).fetchall()
    finally:
        con.close()


def db_write(sql, args=()):
    con = OWN.connect()
    try:
        con.execute(sql, args)
        con.commit()
    finally:
        con.close()


def cli(*args):
    out = subprocess.run([sys.executable, "-m", "flask", "--app", "app", "social", *args, "--base", BASE],
                         cwd=ROOT, env=ENV, capture_output=True, text=True, timeout=120)
    return out.stdout.strip().splitlines()[-1] if out.returncode == 0 else None


def drawing(n=40, seed=0, size=(816, 612)):
    """A small drawing, as the Pad's Add hands one back."""
    pts = [{"x": round(408 + math.cos((i + seed) / 9) * (30 + i * 3), 1),
            "y": round(306 + math.sin((i + seed) / 9) * (30 + i * 3), 1),
            "color": "#7c5cff", "size": 6 + (i % 4), "t": i * 30, "start": i == 0} for i in range(n)]
    return {"version": 2, "schemaVersion": 2, "playbackMode": "replay",
            "canvasSize": {"cssWidth": size[0], "cssHeight": size[1]},
            "frames": [{"strokes": pts, "strokeGroups": [len(pts)], "background": {"color": "#f6f2ea"}}]}


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **kw):
        return None


class Client:
    """The site's own requests, without a browser, as a signed-in person."""

    def __init__(self, cookies=None, xff=None, origin=BASE):
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()), _NoRedirect())
        self.xff = xff or address()
        self.origin = origin
        self.token = None
        self.cookie_header = "; ".join(f"{c['name']}={c['value']}" for c in (cookies or []))

    def _req(self, method, path, body=None, headers=None, raw=None):
        h = {"X-Forwarded-For": self.xff}
        if self.cookie_header:
            h["Cookie"] = self.cookie_header
        data = None
        if body is not None:
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        if raw is not None:
            data = raw
            h["Content-Type"] = "application/json"
        if method == "POST" and self.origin:
            h["Origin"] = self.origin
        h.update(headers or {})
        req = urllib.request.Request(BASE + path, data=data, method=method, headers=h)
        try:
            with self.op.open(req, timeout=60) as r:
                return r.status, r.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8", "replace")

    def get(self, path):
        st, text = self._req("GET", path)
        m = re.search(r'<meta name="social-csrf" content="([^"]+)"', text)
        if m:
            self.token = m.group(1)
        return st, text

    def get_json(self, path):
        st, text = self._req("GET", path)
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text

    def post_json(self, path, body, token=True, raw=None):
        h = {"X-Social-CSRF": self.token} if token is True else ({"X-Social-CSRF": token} if token else {})
        st, text = self._req("POST", path, body=body, headers=h, raw=raw)
        try:
            return st, json.loads(text)
        except ValueError:
            return st, text


class Person:
    """One browser with its own passkey, from an address of its own."""

    def __init__(self, b, screen="phone", scheme="light", reduced=False):
        self.xff = address()
        kw = {"reduced_motion": "reduce"} if reduced else {}
        self.ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": self.xff},
                                 **(PHONE if screen == "phone" else DESK), **kw)
        self.ctx.add_init_script(WATCH)
        self.pg = self.ctx.new_page()
        tag = f"{screen}/{scheme}"
        self.pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e} @ {self.pg.url}"))
        self.pg.on("console", lambda m: ERRS.append(f"{tag} console {m.type}: {m.text[:160]}")
                   if m.type == "error" and "Failed to load resource" not in m.text else None)
        cdp = self.ctx.new_cdp_session(self.pg)
        cdp.send("WebAuthn.enable")
        cdp.send("WebAuthn.addVirtualAuthenticator", {"options": {
            "protocol": "ctap2", "transport": "internal", "hasResidentKey": True, "hasUserVerification": True,
            "isUserVerified": True, "automaticPresenceSimulation": True}})
        self.handle = None

    def client(self):
        return Client(cookies=self.ctx.cookies(BASE), xff=self.xff)

    def csp(self):
        try:
            return self.pg.evaluate("() => window.__csp || []")
        except Exception:
            return []


def browser_as(b, who, screen="phone", scheme="light", reduced=False, scale=1):
    kw = {"reduced_motion": "reduce"} if reduced else {}
    shape = dict(PHONE if screen == "phone" else DESK, device_scale_factor=scale)
    ctx = b.new_context(color_scheme=scheme, extra_http_headers={"X-Forwarded-For": who.xff if who else address()},
                        **shape, **kw)
    ctx.add_init_script(WATCH)
    if who:
        ctx.add_cookies([{k: v for k, v in c.items() if k in ("name", "value", "domain", "path", "httpOnly",
                                                             "sameSite", "secure", "expires")}
                         for c in who.ctx.cookies(BASE)])
    pg = ctx.new_page()
    tag = f"{screen}/{scheme}{' reduced' if reduced else ''} as {who.handle if who else 'nobody'}"
    pg.on("pageerror", lambda e: ERRS.append(f"{tag} pageerror: {e} @ {pg.url}"))
    pg.on("console", lambda m: ERRS.append(f"{tag} console {m.type}: {m.text[:160]}")
          if m.type == "error" and "Failed to load resource" not in m.text else None)
    return ctx, pg


def close_ctx(ctx, pg):
    try:
        ERRS.extend(f"csp: {v}" for v in pg.evaluate("() => window.__csp || []"))
    except Exception:
        pass
    ctx.close()


_people = {}


def member(b, handle, name, **kw):
    """Somebody who joined through an invite (the first through the first
    invite code), signed in, in a browser of their own."""
    p = Person(b, **kw)
    link = (BASE + "/join#" + FIRST) if not db("select id from social_people limit 1") else cli("invite")
    pg = p.pg
    pg.goto(link)
    pg.wait_for_function("() => { const c = document.querySelector('[data-link]'); return !!c && !c.classList.contains('is-checking'); }",
                         timeout=15000)
    pg.fill("#joinName", name)
    pg.fill("#joinHandle", handle)
    pg.check("#joinAge")
    with pg.expect_navigation(timeout=20000):
        pg.click("form[data-passkey] button[type=submit]")
    p.handle = handle
    _people[handle] = p
    return p


def someone(b, handle, name, **kw):
    return _people.get(handle) or member(b, handle, name, **kw)


def admin(b):
    """The run's admin: the first person it made (the site makes its first
    person its admin), or Juno when it has made nobody yet."""
    got = db("select handle from social_people where is_admin order by id limit 1")
    if got:
        return _people[got[0][0]]
    return someone(b, "juno", "Juno Park")


def make_post(who, words, seed=0):
    """A post as Home's composer sends one: its public id, or None."""
    c = who.client()
    c.get("/")
    st, j = c.post_json("/posts", {"words": words, "payload": drawing(seed=seed)})
    return j.get("post") if st == 200 and isinstance(j, dict) else None


def say(who, post, words, answer_to=None):
    """A comment (or an answer) as the box sends one: (status, answer)."""
    c = who.client()
    c.get(f"/p/{post}")
    body = {"words": words}
    if answer_to:
        body["answer_to"] = answer_to
    return c.post_json(f"/p/{post}/comments", body)


def said(who, post, words, answer_to=None):
    st, j = say(who, post, words, answer_to)
    return j.get("comment") if st == 200 and isinstance(j, dict) else None


def pid_of(handle):
    got = db("select id, public_id from social_people where handle_key = ?", (handle.lower(),))
    return got[0] if got else (None, None)


def post_id(public_id):
    got = db("select id from social_posts where public_id = ?", (public_id,))
    return got[0][0] if got else None


def status(pg, path):
    r = pg.goto(BASE + path)
    pg.wait_for_timeout(300)
    return r.status if r else None


def ready(pg):
    pg.wait_for_function("() => !!window.SocialSheet && !!window.SocialWhen && document.readyState === 'complete'",
                         timeout=15000)


def open_post(pg, post):
    pg.goto(BASE + f"/p/{post}")
    ready(pg)
    pg.wait_for_timeout(300)


# ---- a drawing shown outside a post (sections 20 to 28) --------------------------
# A drawing posted from the Pad on its own page (Make's Draw), as the Pad posts
# it: Skribl's API, as the person signed in, its own token from its own cookie
# (verify_socialposts section 9's).
PAD = """async ([title, vis, seed]) => {
  await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
  const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
  const pts = Array.from({ length: 30 }, (_, i) => ({ x: 300 + i * 6, y: 300 + Math.sin((i + seed) / 3) * 60,
    color: '#7c5cff', size: 8, t: i * 30, start: i === 0 }));
  const r = await fetch('/api/skribls', { method: 'POST', credentials: 'same-origin',
    headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': decodeURIComponent(tok) },
    body: JSON.stringify({ title, visibility: vis, version: 2, schemaVersion: 2, playbackMode: 'replay',
      canvasSize: { cssWidth: 816, cssHeight: 612 }, frames: [{ strokes: pts, strokeGroups: [pts.length] }] }) });
  const j = await r.json().catch(() => ({})); return [r.status, j.id || null]; }"""
# Deleted in the Library, as its author: Skribl's own DELETE, not the site's.
LIBRARY_DELETE = """async (id) => {
  await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
  const tok = (document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '';
  const r = await fetch('/api/skribls/' + id, { method: 'DELETE', credentials: 'same-origin',
    headers: { 'X-Skribl-CSRF': decodeURIComponent(tok) } });
  return r.status; }"""


def make_drawing(who, title, seed=0, vis="public"):
    """A drawing from the Pad, shown in the gallery: its skribl's public id, or None."""
    who.pg.goto(BASE + "/")
    st, sid = who.pg.evaluate(PAD, [title, vis, seed])
    return sid if st == 201 else None


def say_on(who, sid, words, answer_to=None, payload=None):
    """A comment on a drawing (or an answer, or a drawing answer) as the box
    sends one: (status, answer)."""
    c = who.client()
    c.get(f"/b/{sid}")
    body = {"words": words}
    if answer_to:
        body["answer_to"] = answer_to
    if payload is not None:
        body["payload"] = payload
    return c.post_json(f"/b/{sid}/comments", body)


def said_on(who, sid, words, answer_to=None, payload=None):
    st, j = say_on(who, sid, words, answer_to, payload)
    return j.get("comment") if st == 200 and isinstance(j, dict) else None


def open_drawing(pg, sid):
    pg.goto(BASE + f"/b/{sid}")
    ready(pg)
    pg.wait_for_timeout(300)


def on_row(cid):
    """What a comment's row says it is on: (post_id, drawing_id, owner's handle, parent's public id)."""
    got = db("select c.post_id, c.drawing_id, o.handle, p.public_id from social_comments c"
             " join social_people o on o.id = c.owner_id left join social_comments p on p.id = c.parent_id"
             " where c.public_id = ?", (cid or "",))
    return got[0] if got else None


def skribl_there(*sids):
    return [bool(db("select 1 from skribl_posts where public_id = ?", (s or "",))) for s in sids]


# The row under a drawing on its own page, as the page shows it: its talk
# cloud (the count, by posts.cards: what Home's card for it said until the
# map's step 3, when Home became posts only), or None. SINCE THE CLOUD ANSWERS
# (Nov 21) it is a button there for whoever may say something, with no address
# of its own; a link down to the comments only where nothing can be said.
ROW_COUNT = """(sid) => { const c = document.querySelector('.post-page[data-skribl="' + sid + '"]');
  if (!c) return null; const n = c.querySelector(':scope > .post-row .post-count'); if (!n) return { none: true };
  const r = n.getBoundingClientRect();
  return { label: n.getAttribute('aria-label'), text: n.textContent.trim(), icon: !!n.querySelector('svg'), is: n.tagName.toLowerCase(),
           says: n.hasAttribute('data-cm-new'), href: n.tagName === 'A' ? new URL(n.href).pathname + new URL(n.href).hash : null,
           w: r.width, h: r.height }; }"""


def row_count(pg, sid):
    """The row under a drawing on its own page, as `pg` sees it (ROW_COUNT)."""
    open_drawing(pg, sid)
    return pg.evaluate(ROW_COUNT, sid)


# The section as the page shows it: each comment, and the answers under it.
SECTION = """() => { const one = li => ({ id: li.dataset.comment, name: (li.querySelector(':scope > .cm-main .cm-name') || {}).textContent || null,
    when: (li.querySelector(':scope > .cm-main .cm-when') || {}).textContent || null,
    gone: (li.querySelector(':scope > .cm-main .cm-gone') || {}).textContent || null,
    words: (li.querySelector(':scope > .cm-main .cm-words') || {}).textContent || '',
    down: (li.querySelector(':scope > .cm-main .cm-down') || {}).textContent || null,
    answer: !!li.querySelector(':scope > .cm-main [data-cm-answer]'),
    more: li.getAttribute('data-replies'),
    answers: [...li.querySelectorAll(':scope > .cm-chain > .cm')].map(one) });
  return { count: (() => { const c = document.querySelector('[data-cm-count]'), l = document.querySelector('[data-cm-head]');
                           return c && l && !l.hidden ? c.textContent : null; })(),
    list: [...document.querySelectorAll('[data-cm-list] > .cm')].map(one) }; }"""
# The small label over the comments, as shown: "7 comments", or None at none.
LABEL = """() => { const l = document.querySelector('[data-cm-head]');
  return l && !l.hidden && l.getClientRects().length ? l.innerText.replace(/\\s+/g, ' ').trim() : null; }"""
OPEN = "(id) => document.getElementById(id).classList.contains('is-open')"
ACTS = ("(s) => [...document.querySelectorAll(s + ' .post-act')].filter(b => !b.hidden)"
        ".map(b => (b.querySelector('.mu-words b') || b).textContent.trim())")
REASONS = "(s) => [...document.querySelectorAll(s + ' input[name=reason]')].map(i => [i.value, i.closest('label').textContent.trim()])"
POST_REASONS = [["spam", "Spam or misleading"], ["abuse", "Abusive or hateful"],
                ["copyright", "Copies someone else’s work"], ["child_safety", "A child’s safety"],
                ["other", "Something else"]]
THANKS = "Thanks. The people who run this site will look at it."
NOTE = "Taken down: it broke the rules. Only you can see it."

# Post through the box, and read the new comment's opacity on every frame from
# the press until it has been shown a while: (its id, the opacities).
POST_AND_WATCH = """async () => {
  const before = new Set([...document.querySelectorAll('.cm')].map(e => e.dataset.comment));
  document.querySelector('[data-cm-post]').click();
  const t0 = performance.now(), ops = []; let li = null;
  await new Promise(res => { const step = () => {
    li = li || [...document.querySelectorAll('.cm')].find(e => !before.has(e.dataset.comment));
    if (li) ops.push(Math.round(+getComputedStyle(li).opacity * 100) / 100);
    if ((li && ops.length >= 30) || performance.now() - t0 > 10000) res(); else requestAnimationFrame(step); };
    requestAnimationFrame(step); });
  return { id: li ? li.dataset.comment : null, ops }; }"""

# A comment's ⋯, then Delete comment or Remove from my post (act); then, on
# every frame until it has gone, or has become its place and rested (the
# owner's yes, Nov 17, "the place stays"): its own part's opacity (the
# comment's, then the place's line's) and its own room's height; and after,
# whether it went or stayed as a place, what the place says, and the replies
# still under it.
DELETE_AND_WATCH = """async ([id, act]) => {
  const li = document.getElementById('c-' + id);
  li.querySelector(':scope > .cm-main [data-cm-menu]').click();
  await new Promise(r => setTimeout(r, 450));
  document.querySelector('#commentSheet [data-cm-act=' + act + ']').click();
  const t0 = performance.now(), ops = [], hs = []; let rested = 0;
  await new Promise(res => { const step = () => {
    if (li.isConnected) { const m = li.querySelector(':scope > .cm-main'), g = m.querySelector('.cm-gone');
      ops.push(Math.round(+getComputedStyle(li).opacity * +getComputedStyle(m).opacity * (g ? +getComputedStyle(g).opacity : 1) * 100) / 100);
      hs.push(Math.round(m.getBoundingClientRect().height * 10) / 10);
      if (li.classList.contains('is-gone') && !m.style.height && (!g || +getComputedStyle(g).opacity === 1)) rested++; }
    if (!li.isConnected || rested > 10 || performance.now() - t0 > 8000) res(); else requestAnimationFrame(step); };
    requestAnimationFrame(step); });
  const g = li.querySelector(':scope > .cm-main .cm-gone');
  return { gone: !li.isConnected, place: li.isConnected && li.classList.contains('is-gone'), words: g ? g.textContent : null,
           ops, hs, count: (document.querySelector('[data-cm-count]') || {}).textContent,
           under: [...li.querySelectorAll(':scope > .cm-answers > .cm')].map(x => x.dataset.comment),
           more: li.getAttribute('data-replies') }; }"""

# ---- THE COMMENT BOX IS NOT A CARD SITTING THERE (the owner, Nov 13: "The comment
# needs to be an icon not a card"), AND ONE LINE OPENS IT (the Calm Post Page; the
# owner's "All yes to everything", Nov 20): the answer bar's "Say something…",
# where a round icon at a heading's end did until then. A phone opens the box on
# Make's own sheet, a desk in the line's own place (the fold). These open it as a
# person does, and read where it is.
BOX = """() => { const b = document.querySelector('[data-cm-box]'); if (!b) return null;
  const w = b.querySelector('[data-cm-words]'), fold = document.querySelector('[data-cm-fold]');
  const sheet = document.getElementById('commentBoxSheet'), inSheet = !!sheet && sheet.contains(b);
  const at = fold && fold.parentElement.classList.contains('cm') ? fold.parentElement.dataset.comment : null;
  const open = inSheet ? (sheet.classList.contains('is-open') ? 'sheet' : null)
                       : (fold && fold.classList.contains('is-open') ? (at ? 'under' : 'home') : null);
  const q = sheet && sheet.querySelector('[data-cm-quote]'), i = document.querySelector('.cm-say');
  return { placeholder: w.placeholder, label: b.querySelector('[data-cm-label]').textContent,
    under: at, home: !at, open, inSheet, title: sheet ? sheet.querySelector('[data-cm-sheet-title]').textContent : null,
    quote: q && !q.hidden ? q.textContent : null, focus: document.activeElement === w,
    face: !!b.querySelector('.face-ring'), post: (b.querySelector('[data-cm-post]') || {}).textContent || null,
    chips: [...b.querySelectorAll('.chip')].filter(c => c.getClientRects().length).map(c => c.textContent.trim()),
    font: parseFloat(getComputedStyle(w).fontSize), words: w.value, icon: i ? i.getAttribute('aria-expanded') : null }; }"""
# Open and at rest: a phone's sheet risen (or faded in) all the way, or a desk's fold open and still.
BOX_STILL = """() => { const s = document.getElementById('commentBoxSheet'), f = document.querySelector('[data-cm-fold]');
  const m = s && s.querySelector('.make-sheet'), cs = m && getComputedStyle(m);
  return !!((s && !s.hidden && s.classList.contains('is-open') && cs.transform === 'none' && +cs.opacity === 1)
            || (f && f.classList.contains('is-still'))); }"""
# AND WHERE THE PAGE TAKES IT: a desk's fold that opens below what the screen
# shows is glided to once it is open (comments.js reveal()), so "open and still"
# is not yet "there". This waits for what the page decides, whatever the time:
# the box wholly on the screen (or a page that can go no further, or a box the
# screen cannot hold), and then standing still for a quarter second and eight
# frames. Five seconds at the longest, and it never raises: a box that never
# comes into view is the red of the row that reads it, said by that row.
# MAIN'S RUN AFTER #1023 (Nov 20): section 13 read a desk's answering box 100 ms
# after `is-still`, while the page was still on its way, and Post, the last
# thing in the box, was not on the screen yet: 345 words read, none under
# 4.5:1, "not read: Post". Green on the other database's shard, and here.
BOX_REST = """async () => { const b = document.querySelector('[data-cm-box]'); if (!b) return null;
  const sheet = document.getElementById('commentBoxSheet'), inSheet = !!sheet && sheet.contains(b);
  const top = () => Math.round(b.getBoundingClientRect().top * 100) / 100;
  const there = () => { const r = b.getBoundingClientRect(), d = document.documentElement;
    return inSheet || r.bottom <= innerHeight || r.height >= innerHeight - 24 || scrollY + innerHeight >= d.scrollHeight - 1; };
  const t0 = performance.now(); let last = top(), since = t0, frames = 0, came = null;
  await new Promise(res => { const step = () => { const now = performance.now(), t = top();
    if (t !== last) { last = t; since = now; frames = 0; } else frames++;
    if (came === null && there()) came = Math.round(now - t0);
    if ((came !== null && now - since >= 250 && frames >= 8) || now - t0 > 5000) res(); else requestAnimationFrame(step); };
    requestAnimationFrame(step); });
  return { there: came, ms: Math.round(performance.now() - t0), y: Math.round(scrollY) }; }"""
# Post's place in the box: its left edge, and how far below the first chip it
# sits (the same line, or the next), so a counter that moved it shows.
POST_AT = """() => { const p = document.querySelector('[data-cm-post]').getBoundingClientRect();
  const boxEl = document.querySelector('[data-cm-box]'), box = boxEl.getBoundingClientRect(), cs = getComputedStyle(boxEl);
  const c = document.querySelector('[data-cm-box] .composer-acts .chip').getBoundingClientRect();
  const post = document.querySelector('[data-cm-post]'), was = post.textContent, w1 = p.width;
  const w = document.querySelector('[data-word="c_posting"]'), word = w ? w.textContent : '';
  post.textContent = word;
  const busy = post.getBoundingClientRect(), said = post.textContent;
  post.textContent = was;
  // Held by comments.js as its least width (in any font: it measures the word
  // in the font it is drawn in); this box's font fits both words in 96px
  // anyway, so the hold is asked of directly too.
  const w3 = parseFloat(post.style.minWidth) || 0, w4 = Math.ceil(busy.width) <= w3 ? w3 : -1;
  return { x: Math.round(p.left), dy: Math.round(p.top - c.top),
           edge: Math.round(box.right - parseFloat(cs.paddingRight) - p.right),
           foot: Math.round(box.bottom - parseFloat(cs.paddingBottom) - p.bottom),
           posting: said, held: Math.abs(busy.width - w1) < 0.5 && Math.abs(busy.top - p.top) < 0.5 && Math.abs(w4 - w3) < 0.5,
           sides: getComputedStyle(post).paddingLeft + ' ' + getComputedStyle(post).paddingRight }; }"""
# When what is in the box is wider than its line, whatever the font: the chips'
# words spread (as a wider font or larger text would make them), then something
# far wider than the column put in the box. The box keeps to its column, the
# chips and Post keep inside it, and Post keeps to its right edge. Restored
# after; set through the style object, which the page's policy allows.
TOO_WIDE = """() => { const boxEl = document.querySelector('[data-cm-box]'), sec = document.getElementById('comments');
  const words = [...boxEl.querySelectorAll('.composer-acts .chip span')];
  words.forEach(w => { w.style.letterSpacing = '6px'; });
  const cs = getComputedStyle(boxEl), inner = boxEl.getBoundingClientRect().right - parseFloat(cs.paddingRight);
  const box = boxEl.getBoundingClientRect(), post = boxEl.querySelector('[data-cm-post]').getBoundingClientRect();
  const chips = [...boxEl.querySelectorAll('.composer-acts .chip')].map(c => c.getBoundingClientRect().right);
  const spread = { box: Math.round(box.width), col: Math.round(sec.getBoundingClientRect().width),
                   edge: Math.round(inner - post.right), chipsIn: chips.every(r => r <= inner + 0.5) };
  words.forEach(w => { w.style.letterSpacing = ''; });
  const wide = document.createElement('div');
  wide.style.width = '600px'; wide.style.height = '1px';
  boxEl.appendChild(wide);
  const withWide = Math.round(boxEl.getBoundingClientRect().width);
  wide.remove();
  return Object.assign(spread, { withWide: withWide }); }"""
# Near the limit: the box against what holds it (the comments' column, or the
# comment it answers), Post's place, and the counter, asked of what is painted.
NEAR_LIMIT = """() => { const q = s => document.querySelector(s);
  const boxEl = q('[data-cm-box]'), left = q('[data-cm-left]');
  left.scrollIntoView({ block: 'center' });
  const holder = (boxEl.closest('.cm') || document.getElementById('comments')).getBoundingClientRect();
  const box = boxEl.getBoundingClientRect(), post = q('[data-cm-post]').getBoundingClientRect(), lr = left.getBoundingClientRect();
  const chip = q('[data-cm-box] .composer-acts .chip').getBoundingClientRect();
  const hit = document.elementFromPoint(lr.left + lr.width / 2, lr.top + lr.height / 2);
  return { text: left.textContent.trim(), painted: !!hit && (hit === left || left.contains(hit)),
           box: Math.round(box.width), holder: Math.round(holder.width), right: Math.round(box.right),
           holderRight: Math.round(holder.right), x: Math.round(post.left), dy: Math.round(post.top - chip.top),
           under: Math.round(lr.top - post.bottom), edge: Math.round(post.right - lr.right) }; }"""
GONE = """() => { const s = document.getElementById('commentBoxSheet'), f = document.querySelector('[data-cm-fold]');
  return (!s || s.hidden) && (!f || (!f.classList.contains('is-open') && f.parentElement.classList.contains('ans'))); }"""
# THE ANSWER BAR'S LINE (.cm-say, the name it had as an icon), the bar it is in
# and the box folded away in the same room: what it says and is, where the bar
# stands (a phone: fixed, on the bottom bar; a desk: in the column under the
# date), whether a tap lands on it across its width, and that nothing else on
# the page offers the box for something new.
SAYLINE = """() => { const b = document.querySelector('.ans-bar .cm-say'); if (!b) return null;
  const bar = b.closest('.ans-bar'), page = document.querySelector('.post-page'), meta = page.querySelector(':scope > .post-meta');
  const r = b.getBoundingClientRect(), br = bar.getBoundingClientRect(), cs = getComputedStyle(b), bs = getComputedStyle(bar);
  const nav = document.querySelector('nav.nav').getBoundingClientRect();
  const cx = r.left + r.width / 2, cy = r.top + r.height / 2;
  const lands = [[cx, cy], [r.left + 14, cy], [r.right - 14, cy], [cx, r.top + 4], [cx, r.bottom - 4]].map(([x, y]) => {
    const e = document.elementFromPoint(x, y); return !!e && (e === b || b.contains(e)); });
  const fold = document.querySelector('[data-cm-fold]'), inner = fold && fold.querySelector('.cm-fold-in');
  const face = bar.querySelector('.ans-face .face-ring'), draw = bar.querySelector('.ans-draw');
  const one = n => Math.round(n * 10) / 10;
  return { name: b.textContent.trim(), tag: b.tagName, w: one(r.width), h: one(r.height), font: cs.fontSize, weight: cs.fontWeight,
    lands: lands.every(Boolean), fixed: bs.position === 'fixed', bar: [one(br.width), one(br.height)], onNav: one(nav.top - br.bottom),
    underDate: meta ? one(br.top - meta.getBoundingClientRect().bottom) : null,
    face: face && face.getClientRects().length ? one(face.getBoundingClientRect().width) : null,
    draw: draw ? one(draw.getBoundingClientRect().width) : null,
    seen: bs.visibility === 'visible' && +bs.opacity === 1,
    expanded: b.getAttribute('aria-expanded'), popup: b.getAttribute('aria-haspopup'), controls: b.getAttribute('aria-controls'),
    // What stood here until Nov 20, and must not come back beside the bar: a
    // heading's row with its round icon, "Say the first thing".
    old: document.querySelectorAll('.comments-head, .comments .icon-btn.cm-say, [data-cm-first], .cm-first-fold').length,
    // what opens the box for something new: the bar's line, and since Nov 21 the row's talk cloud
    openers: document.querySelectorAll('[data-cm-new]').length,
    fold: fold ? { h: one(fold.getBoundingClientRect().height), seen: getComputedStyle(inner).visibility,
                   laid: fold.querySelector('[data-cm-words]').getClientRects().length > 0,
                   home: fold.parentElement === bar.parentElement,
                   // the room the bar and the folded box take together (a desk: one cell)
                   cell: one(bar.parentElement.getBoundingClientRect().height) } : null }; }"""
# What the signed-out sheet says, and where its Sign in goes.
OUT_SHEET = """() => { const w = document.getElementById('commentOutSheet'); if (!w) return null; const a = w.querySelector('a.btn');
  return { open: w.classList.contains('is-open') && !w.hidden, title: w.querySelector('.make-title').textContent,
    lede: w.querySelector('.post-lede').textContent, acts: [...w.querySelectorAll('.post-sheet-acts .btn')].map(e => e.textContent.trim()),
    next: a ? new URL(a.href).searchParams.get('next') : null, path: a ? new URL(a.href).pathname : null,
    focus: document.activeElement ? document.activeElement.textContent.trim() : null,
    old: !!document.querySelector('.cm-signin') }; }"""


def open_box(pg, by=".cm-say"):
    """The box, opened as a person opens it (the answer bar's line, or `by`), once it is at rest
    and where the page takes it (BOX_REST)."""
    pg.click(by, timeout=8000)
    pg.wait_for_function(BOX_STILL, timeout=8000)
    pg.evaluate(BOX_REST)


def box_room(pg):
    """The room the open box takes, as the mock drew it: 136px, with Draw, Flip and
    Post on one line. In a font too wide for that line (GitHub's DejaVu Sans), Post
    keeps to the right on the next: one line more, its 44px and the 6px between.
    Read off the open box, so no row holds this box's font as everybody's."""
    two = pg.evaluate("""() => { const b = document.querySelector('[data-cm-box]');
      const p = b && b.querySelector('[data-cm-post]'), c = b && b.querySelector('.composer-acts .chip');
      return !!(p && c) && Math.abs(p.getBoundingClientRect().top - c.getBoundingClientRect().top) >= 1; }""")
    return 136 + (50 if two else 0)


def answer_box(pg, cid):
    """Reply on comment `cid`: the box open for it, at rest and where the page takes it (BOX_REST)."""
    pg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", cid)
    pg.wait_for_timeout(150)
    pg.click(f"#c-{cid} > .cm-main [data-cm-answer]", timeout=8000)
    pg.wait_for_function(BOX_STILL, timeout=8000)
    pg.evaluate(BOX_REST)


# KIND, NEVER JUMPY, READ ON EVERY FRAME: run `act` (a function's body), then
# read where `sels` are on the screen (each one's top, null while it is not
# painted) and the opacity of `fades`, on every animation frame for `ms`.
FRAMES = """async ([act, sels, fades, ms, rest]) => {
  const q = s => document.querySelector(s);
  const top = s => { const e = q(s); return e && e.getClientRects().length ? Math.round(e.getBoundingClientRect().top * 100) / 100 : null; };
  const op = s => { const e = q(s); return e && e.getClientRects().length ? Math.round(+getComputedStyle(e).opacity * 100) / 100 : null; };
  const read = () => ({ tops: sels.map(top), ops: fades.map(op), y: Math.round(scrollY * 100) / 100 });
  const frames = [read()];
  (new Function(act))();
  frames.push(read());
  const t0 = performance.now();
  // `rest`: WATCH UNTIL IT HAS COME TO REST, not for a set time: past `ms`, go on until the first thing watched has
  // stood still for `rest` ms (four seconds more at the longest). SEEN ONCE, Nov 20: a desk's list still 6px from
  // home when a 600 ms watch ended, beside four other suites on a busy machine, and green alone. It could not be
  // made to happen again (a page stalled, and a processor slowed tenfold, both read the whole way). What is shown
  // is that the set time no longer decides: a 150 ms watch reads 28 of the 92px the old way and all 92 this way.
  let last = null, since = t0;
  await new Promise(res => { const step = () => { const f = read(), now = performance.now(); frames.push(f);
    if (f.tops[0] !== last) { last = f.tops[0]; since = now; }
    if (now - t0 < ms || (rest && now - since < rest && now - t0 < ms + 4000)) requestAnimationFrame(step); else res(); };
    requestAnimationFrame(step); });
  return frames; }"""


def track(frames, k):
    return [f["tops"][k] for f in frames if f["tops"][k] is not None]


def fades_of(frames, k):
    return [f["ops"][k] for f in frames if f["ops"][k] is not None]


def glided(xs, want=None):
    """A glide: three frames or more carry the move, none more than three
    quarters of it (a snap, or a late jump, carries all of it in one), nothing
    goes back against it, and, given `want`, it went that far. The rule the
    comments' own checks have used since they were built."""
    xs = [x for x in xs if x is not None]
    steps = [y - x for x, y in zip(xs, xs[1:])]
    way = xs[-1] - xs[0] if xs else 0
    moving = [s for s in steps if abs(s) > 0.3]
    back = [round(s, 2) for s in steps if way and s * way < -0.5]
    big = max((abs(s) for s in steps), default=0)
    ok = abs(way) > 0.5 and len(moving) >= 3 and big <= 0.75 * abs(way) and not back
    if want is not None:
        ok = ok and abs(abs(way) - want) <= 1.5
    return {"ok": ok, "way": round(way, 2), "frames": len(moving), "step": round(big, 2), "back": back}


def kind(frames, k=0):
    """A glide as the page lays it out AND as the screen shows it (the tree,
    two deep): where `sels[k]` is on the page (its top plus the scroll) glides
    (glided()), and no frame moves it on the screen, nor scrolls the page,
    more than three quarters of the way at once. A page scrolled to its end
    follows a fold up, so the screen can hold still while the page moves;
    neither may jump (a fold whose page length stayed until it went scrolled
    the page 907px in one frame at its end)."""
    ys = [(f["tops"][k], f["y"]) for f in frames if f["tops"][k] is not None]
    g = glided([t + y for t, y in ys])
    seen = moved_by([t for t, _ in ys]) + moved_by([y for _, y in ys])
    g["seen"] = max((abs(s) for s in seen), default=0)
    g["ok"] = g["ok"] and g["seen"] <= 0.75 * abs(g["way"])
    return g


def still_(xs):
    xs = [x for x in xs if x is not None]
    return bool(xs) and max(xs) - min(xs) <= 0.5


def in_step(xs):
    """What is under a comment that arrives while the box folds away above it. It may hardly move at all (a comment
    the size of the box lands where the box was), so the glide's own rule is asked only of a move big enough to be
    one (over 6px). WHATEVER ITS SIZE IT NEVER GOES WHERE IT DOES NOT END UP: `out` is how far it strayed beyond
    where it started and where it came to rest, and more than half a pixel of that is a hop (main's run on the calm
    post page read 35px of it: up, and back)."""
    g = glided(xs)
    xs = [x for x in xs if x is not None]
    if not xs:
        return dict(g, ok=False, out=None)
    lo, hi = min(xs[0], xs[-1]), max(xs[0], xs[-1])
    out = round(max(0.0, lo - min(xs), max(xs) - hi), 2)
    return dict(g, ok=out <= 0.5 and (abs(g["way"]) <= 6 or g["ok"]), out=out)


def moved_by(xs):
    """The frames something moved on, and by how much each time."""
    xs = [x for x in xs if x is not None]
    return [round(y - x, 2) for x, y in zip(xs, xs[1:]) if abs(y - x) > 0.3]


def one_step(xs):
    """Put in place: it moved on one frame at most (Reduce Motion), never a glide."""
    return len(moved_by(xs)) <= 1


def lum(c):
    v = [x / 255 for x in c[:3]]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def contrast(a, b):
    x, y = lum(a), lum(b)
    return (max(x, y) + 0.05) / (min(x, y) + 0.05)


def line_words(pg):
    """The answer bar's line: its words against its own ground, read off the
    painted pixels (not the stylesheet: the comment mock found a reader that
    misread a colour form): the most contrasting pixel inside the words' own
    box, and the line's ground 6px in from its left edge at its middle (the
    words start 16px in)."""
    import io
    from PIL import Image
    r = pg.evaluate("""() => { const b = document.querySelector('.ans-bar .cm-say'), g = document.createRange();
      g.selectNodeContents(b);
      const s = g.getBoundingClientRect(), o = b.getBoundingClientRect(); return { sx: s.left, sy: s.top, sw: s.width, sh: s.height,
      ox: o.left, oy: o.top, oh: o.height, dpr: devicePixelRatio }; }""")
    shot = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
    k = r["dpr"]
    ground = shot.getpixel((int((r["ox"] + 6) * k), int((r["oy"] + r["oh"] / 2) * k)))
    best, ink = 0.0, None
    for x in range(int(r["sx"] * k), int((r["sx"] + r["sw"]) * k)):
        for y in range(int(r["sy"] * k), int((r["sy"] + r["sh"]) * k)):
            px = shot.getpixel((x, y))
            c = contrast(px, ground)
            if c > best:
                best, ink = c, px
    return {"ink": ink, "ground": ground, "k": round(best, 2)}


# A swipe down on the box's sheet, as a finger makes one (verify_social's, for this sheet).
SWIPE = """([dys, every]) => new Promise(res => { const s = document.querySelector('#commentBoxSheet .make-sheet'), r = s.getBoundingClientRect();
  const x = r.left + r.width / 2, y = r.top + 12;
  const fire = (type, yy) => { const t = new Touch({ identifier: 9, target: s, clientX: x, clientY: yy });
    const end = type === 'touchend';
    s.dispatchEvent(new TouchEvent(type, { touches: end ? [] : [t], targetTouches: end ? [] : [t], changedTouches: [t],
                                           bubbles: true, cancelable: true, view: window })); };
  fire('touchstart', y);
  let i = 0;
  (function step() { if (i < dys.length) { fire('touchmove', y + dys[i++]); setTimeout(step, every); }
                     else { fire('touchend', y + dys[dys.length - 1]); setTimeout(res, 700); } })(); })"""

# A PHONE'S KEYBOARD, STOOD IN: this box has none, so the visual viewport is
# stood in for (before the page's own scripts run), and a keyboard of `px`
# reported the way iPhone's Safari reports one: the visual viewport shorter,
# the layout viewport the sheet is fixed to unchanged. Not a phone.
KEYBOARD = """(() => { const t = new EventTarget(); let h = null, off = 0, scale = 1;
  const vv = { get width() { return innerWidth; }, get height() { return h === null ? innerHeight : h; },
    get offsetTop() { return off; }, get offsetLeft() { return 0; }, get scale() { return scale; },
    addEventListener: (...a) => t.addEventListener(...a), removeEventListener: (...a) => t.removeEventListener(...a) };
  Object.defineProperty(window, 'visualViewport', { configurable: true, get: () => vv });
  window.__keyboard = (px, zoom) => { scale = zoom || 1; h = innerHeight - px; off = 0; t.dispatchEvent(new Event('resize')); };
  window.__keyboardQuiet = (px) => { h = innerHeight - px; }; })();"""

# Press Post in the open box and read on every frame, until `ms` AFTER THE
# COMMENT ARRIVES: the old first comment's name (painted), the new comment's
# top, opacity and glow (the landing's tint on it, and that tint's own fade), a
# phone's sheet, and the box's height while it is seen (it must not change on
# its way out: emptied once gone); what Post says meanwhile, and whether a line
# was shown in the box.
# THE CLOCK STARTS AT THE ARRIVAL, NOT AT THE PRESS. It ran from the press, and
# what it watches (the glow's 900ms, then a fade of a second and a half) only
# begins once the site has answered: on main after #993 a shard's answer took
# about 700ms longer than here, the 1800ms ran out 100ms into the fade, and the
# row said "fading 6 frames" of a tint that was fading as it should (the same
# row green on the other database in that run, and here ten times of ten). A
# comment that never arrives ends the watch eight seconds after the press.
POSTED = """async ([ms]) => {
  const q = s => document.querySelector(s);
  const oldName = q('[data-cm-list] > .cm > .cm-main .cm-name');
  const before = new Set([...document.querySelectorAll('.cm')].map(e => e.id));
  const box = q('[data-cm-box]'), say = box.querySelector('[data-cm-say]'), post = q('[data-cm-post]'), sheet = q('#commentBoxSheet .make-sheet');
  const top = e => e && e.isConnected && e.getClientRects().length ? Math.round(e.getBoundingClientRect().top * 100) / 100 : null;
  const seen = e => { if (!e.getClientRects().length) return false;
    for (let n = e; n; n = n.parentElement) { const c = getComputedStyle(n); if (c.visibility === 'hidden' || c.display === 'none') return false; }
    return true; };
  const out = { old: [], new: [], ops: [], sheet: [], glow: [], tints: [], heights: [], line: false, tint: null };
  const fold = q('[data-cm-fold]'), room = fold ? Math.round(fold.getBoundingClientRect().height * 100) / 100 : 0;
  post.click();
  out.label = post.textContent.trim();
  let li = null, t1 = null; const t0 = performance.now();
  await new Promise(res => { const step = () => {
    li = li || [...document.querySelectorAll('.cm')].find(e => !before.has(e.id));
    if (li && t1 === null) t1 = performance.now();
    if (oldName) out.old.push(top(oldName));
    if (li) { out.new.push(top(li)); out.ops.push(Math.round(+getComputedStyle(li).opacity * 100) / 100);
              out.glow.push(li.classList.contains('is-landed'));
              const b = getComputedStyle(li, '::before');
              if (out.tint === null && li.classList.contains('is-landed')) out.tint = b.backgroundColor;
              out.tints.push(li.classList.contains('is-landed') ? Math.round(+b.opacity * 100) / 100 : 0); }
    if (sheet) { const t = top(sheet); if (t !== null) out.sheet.push(t); }
    if (seen(box)) out.heights.push(Math.round(box.getBoundingClientRect().height * 100) / 100);
    if (!say.hidden && !say.classList.contains('sr')) out.line = true;
    const now = performance.now();
    if (t1 === null ? now - t0 < 8000 : now - t1 < ms) requestAnimationFrame(step); else res(); }; requestAnimationFrame(step); });
  // The comments' small label: the list starts 10px under it.
  const head = q('#commentsTitle').getBoundingClientRect(), hs = out.heights;
  return { id: li ? li.id : null, room, waited: t1 === null ? null : Math.round(t1 - t0),
           old: out.old, new: out.new, ops: out.ops, sheet: out.sheet, glow: out.glow,
           tint: out.tint, fade: out.tints.filter(o => o > 0.03 && o < 0.97).length,
           step: hs.some((h, i) => i && Math.abs(h - hs[i - 1]) > 0.5), label: out.label, line: out.line,
           focus: document.activeElement ? document.activeElement.className : null,
           first: (q('[data-cm-list] > .cm') || {}).id || null, under_head: Math.round((head.bottom + 10) * 100) / 100 }; }"""

# The landing's tint (Activity's): what a posted comment glows in.
TINT = {"light": "rgb(231, 224, 255)", "dark": "rgb(51, 42, 88)"}   # --tint, solid since No dinge's leftovers (Nov 17)

# Press a comment's Answer, and read on every frame where the comment is on the
# screen (against where it was), the box's opacity and a phone's sheet: did
# anything jump? At the end, whether the box is in view (above a phone's bar,
# unless it rides the sheet over it).
ANSWER_AND_WATCH = """async (id) => {
  const li = document.getElementById('c-' + id), box = document.querySelector('[data-cm-box]');
  const sheet = document.querySelector('#commentBoxSheet .make-sheet');
  const btn = li.querySelector(':scope > .cm-main [data-cm-answer]');
  const top0 = li.getBoundingClientRect().top, y0 = scrollY;
  btn.click();
  const now = li.getBoundingClientRect().top - top0;
  const t0 = performance.now(), frames = [];
  await new Promise(res => { const step = () => {
    frames.push({ dy: Math.round((li.getBoundingClientRect().top - top0) * 10) / 10,
                  op: Math.round(+getComputedStyle(box).opacity * 100) / 100,
                  sheet: sheet && sheet.getClientRects().length ? Math.round(sheet.getBoundingClientRect().top * 10) / 10 : null });
    if (performance.now() - t0 < 1500) requestAnimationFrame(step); else res(); };
    requestAnimationFrame(step); });
  const bar = document.querySelector('body > .nav').getBoundingClientRect(), riding = !!sheet && sheet.contains(box);
  const floor = !riding && bar.top > innerHeight / 2 ? bar.top : innerHeight, br = box.getBoundingClientRect();
  return { now: Math.round(now * 10) / 10, frames, scrolled: Math.round(scrollY - y0),
           focus: document.activeElement === box.querySelector('[data-cm-words]'),
           pressed: btn.getAttribute('aria-expanded'), seen: br.top >= 0 && br.bottom <= floor + 0.5 }; }"""


def faded(ops):
    """Frames shown part-way between nothing and whole."""
    return len([o for o in ops if 0.02 < o < 0.98])


def glide(watch):
    """How the page went to the box: the frames it moved on, its largest
    step, and the whole way (a snap goes the whole way in one frame)."""
    dys = [watch["now"]] + [f["dy"] for f in watch["frames"]]
    steps = [abs(b - a) for a, b in zip(dys, dys[1:])]
    return {"frames": len([x for x in steps if x > 0.5]), "step": max(steps or [0]),
            "way": abs(dys[-1] - dys[0])}


def steady(watch):
    """Nothing jumped: the comment did not move as the box did (the move
    itself), and whatever the page did after was stillness or a glide (over
    three frames or more, no one of them carrying three quarters of the way:
    a snap carries all of it in one), ending with the box in view."""
    g = glide(watch)
    return abs(watch["now"]) <= 1 and watch["seen"] and (g["way"] <= 1 or (g["frames"] >= 3 and g["step"] <= 0.75 * g["way"]))


def menu_of(pg, cid):
    """A comment's ⋯ sheet: its title and the rows it shows."""
    pg.click(f"#c-{cid} > .cm-main [data-cm-menu]")
    pg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
    got = {"title": pg.evaluate("() => document.getElementById('commentSheetTitle').textContent"),
           "acts": pg.evaluate(ACTS, "#commentSheet")}
    pg.keyboard.press("Escape")
    pg.wait_for_function("(id) => !document.getElementById(id).classList.contains('is-open')", arg="commentSheet",
                         timeout=10000)
    pg.wait_for_timeout(450)
    return got


class InFrame:
    """artdraw's page, for an editor in an iframe: the pen goes in at the top
    page's own coordinates, the editor's state is the frame's
    (verify_socialposts' own)."""

    def __init__(self, page, frame):
        self.page, self.frame = page, frame
        outer = page.context

        class _Ctx:
            def new_cdp_session(_self, _p):
                return outer.new_cdp_session(page)
        self.context = _Ctx()

    def locator(self, sel):
        return self.frame.locator(sel)

    def evaluate(self, js, arg=None):
        return self.frame.evaluate(js, arg) if arg is not None else self.frame.evaluate(js)


def editor_frame(pg, needle, timeout=30):
    """The editor (needle: its address) over the page, once it can be drawn on."""
    end = time.time() + timeout
    while time.time() < end:
        fr = next((f for f in pg.frames if needle in (f.url or "") and "compose=1" in (f.url or "")), None)
        if fr:
            try:
                fr.wait_for_function("() => !!(window.__skriblBoot && (window.__skriblBoot.pad || window.__skriblBoot.flip))",
                                     timeout=1000)
                return fr
            except Exception:
                pass
        pg.wait_for_timeout(200)
    return None


S = artdraw.Stroke
CAT = [S([(354 + 150 * math.cos(a / 10), 300 + 130 * math.sin(a / 10)) for a in range(0, 64)], "gesture",
         artdraw.INK, size=16),
       S([(300, 280), (312, 292)], "detail", artdraw.PURPLE, size=14),
       S([(400, 280), (412, 292)], "detail", artdraw.PURPLE, size=14)]


# What the box says of a drawing waiting in it: the lines under it that show, in their words.
CM_LINES = """() => { const sh = document.querySelector('[data-cm-shows]'); if (!sh || sh.hidden) return [];
  return [...sh.querySelectorAll('[data-cm-show]')].filter(b => !b.hidden).map(b => b.textContent.replace(/\\s+/g, ' ').trim()); }"""
# The Post sheet in the editor's frame, watched: whether it was ever shown.
SHEET_WATCH = """() => { window.__sheetSeen = false; const o = document.getElementById('postOverlay'); if (!o) return;
  new MutationObserver(() => { if (!o.hidden) window.__sheetSeen = true; }).observe(o, { attributes: true, attributeFilter: ['hidden'] }); }"""
# An editor's overlay over the page, put away (its id). Not GONE: that one is the comment box's sheet (above).
EDITOR_GONE = """(id) => { const o = document.getElementById(id); return o.hidden || !o.classList.contains('is-open'); }"""


def add_from_pad(pg, fr):
    """Draw with a pen and press Done: THREE TAPS (the owner's yes, Dec 12, to a drawing in a comment: Draw, Done,
    Post). The drawing comes straight back into the box, without the Post sheet; what was seen on the way."""
    fr.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); setTool('pen');"
                " if (window.SkriblPressure) SkriblPressure.setEnabled(true); }")
    artdraw.draw(InFrame(pg, fr), CAT, tempo=2.5, pause_tempo=3)
    pg.wait_for_timeout(400)
    fr.evaluate(SHEET_WATCH)
    if fr.evaluate("() => typeof recording !== 'undefined' && !!recording"):
        fr.click("#recordBtn")
    pg.wait_for_function(EDITOR_GONE, arg="commentPad", timeout=10000)
    pg.wait_for_timeout(900)
    return {"straight": not fr.evaluate("() => !!window.__sheetSeen"), "lines": pg.evaluate(CM_LINES)}


# ...AND ITS BOX'S GROUND (A of the drawing's edge, the owner, Nov 21; social.js SocialGround): what the box's
# wrapper holds as --plate-ground, what its player says it paints on, what the box wears, and the waiting colour.
DRAFT = """() => { const d = document.querySelector('[data-cm-draft]'); const box = d && d.querySelector('.skribl-inline');
  const probe = document.createElement('i'); probe.style.cssText = 'position:fixed;left:-99px;top:0;width:1px;height:1px;background:var(--draw-wait)';
  document.body.appendChild(probe); const wait = getComputedStyle(probe).backgroundColor; probe.remove();
  const pl = box && box._skriblInline;
  return { shown: !!d && !d.hidden, attached: !!pl,
           ground: { token: d ? d.style.getPropertyValue('--plate-ground') : null, says: pl && pl.ground ? pl.ground() : null,
                     box: box ? getComputedStyle(box).backgroundColor : null, wait },
           chips: [...document.querySelectorAll('[data-cm-open]')].map(c => c.hidden),
           overlay: document.getElementById('commentPad').hidden,
           focus: document.activeElement ? document.activeElement.textContent.trim() : null }; }"""
ART = """(id) => { const li = document.getElementById('c-' + id);
  const a = li && li.querySelector(':scope > .cm-main .cm-art [data-skribl-inline]');
  return a ? a.getAttribute('data-skribl-id') : null; }"""
# A drawn comment's drawing in its thread: its box, the post's own drawing,
# its bubble and its room, its line and its play button (section 15).
REST15 = """(id) => { const r1 = x => Math.round(x * 10) / 10;
  const li = document.getElementById('c-' + id), art = li.querySelector(':scope > .cm-main .cm-art');
  const boxEl = art.querySelector('.skribl-inline'), box = boxEl.getBoundingClientRect(), line = art.querySelector('.skribl-inline-line');
  const post = document.querySelector('.post-page > .post-art .skribl-inline').getBoundingClientRect();
  const bub = li.querySelector(':scope > .cm-main > .cm-bubble').getBoundingClientRect(), room = li.querySelector(':scope > .cm-main').getBoundingClientRect();
  const ab = art.getBoundingClientRect(), linked = art.parentElement === li.querySelector(':scope > .cm-main');
  const play = art.querySelector('.skribl-inline-play'), pr = play.getBoundingClientRect();
  // The play button takes no taps of its own (the whole drawing is the tap), so the point under it answers
  // with the drawing: painted means it is shown, and nothing else of the page lies over that spot.
  const at = document.elementFromPoint(pr.left + pr.width / 2, pr.top + pr.height / 2), ps = getComputedStyle(play);
  return { w: r1(box.width), h: r1(box.height), postW: r1(post.width), postH: r1(post.height), ar: +art.style.getPropertyValue('--ar') || 0,
           line: line ? [line.classList.contains('is-waiting'), r1(line.getBoundingClientRect().height)] : null,
           bubble: r1(bub.width), room: r1(room.width), says: play.textContent.trim(),
           linked, artBox: r1(ab.width), gap: r1(ab.top - bub.bottom),
           playPainted: !!at && boxEl.contains(at) && ps.visibility === 'visible' && ps.display !== 'none' && +ps.opacity > 0.5 && pr.width > 20,
           playInside: pr.left >= box.left - 0.5 && pr.right <= box.right + 0.5 && pr.bottom <= box.bottom + 0.5, playFoot: r1(box.bottom - pr.bottom) }; }"""
# A tap on it, and on every frame after: its drawing's width, its bubble's, its top on the screen.
# THE WATCH ENDS WHEN THE DRAWING HAS PLAYED AND COME TO REST, NOT AFTER A SET
# TIME (main's run after #1010, sqlite 6/7 alone: the width had not moved in
# the 900 ms watched, "way 0.0, frames 0", and stood in its room when it was
# read 600 ms later; green beside it on postgresql). A comment's drawing is
# not even fetched until it is tapped, so on a busy machine the tap, the
# fetch and the first stroke can outlast any set time, and the glide begins
# after the watch has stopped looking. It runs until the line has opened
# (the play began) and the width has then held still for 400 ms, `most` at
# the longest. AND THE GLIDE'S OWN CLOCK: each transition of its width that
# the box (.cm-art) finishes, in ms as the browser reports it (transitionend),
# so the glide is read from that and not from how many frames this page's
# script was shown (verify_socialprofile 20 learned it the same morning).
GROW15 = """async ([id, most]) => { const li = document.getElementById('c-' + id), art = li.querySelector(':scope > .cm-main .cm-art'), box = art.querySelector('.skribl-inline');
  const line = art.querySelector('.skribl-inline-line'), clock = [];
  art.addEventListener('transitionend', (e) => { if (e.target === art) clock.push([e.propertyName, Math.round(e.elapsedTime * 1000)]); });
  const read = () => { const r = box.getBoundingClientRect(), b = li.querySelector(':scope > .cm-main > .cm-bubble').getBoundingClientRect(), a = art.getBoundingClientRect();
                       return [Math.round(r.width * 100) / 100, Math.round(b.width * 100) / 100, Math.round(r.top * 100) / 100,
                               Math.round(a.width * 100) / 100, Math.round((a.top - b.bottom) * 100) / 100]; };
  const frames = [read()];
  const r0 = box.getBoundingClientRect(), o = { bubbles: true, cancelable: true, clientX: r0.left + r0.width / 2, clientY: r0.top + r0.height / 2, view: window };
  const at = document.elementFromPoint(o.clientX, o.clientY) || box;
  at.dispatchEvent(new PointerEvent('pointerdown', o)); at.dispatchEvent(new PointerEvent('pointerup', o)); at.dispatchEvent(new MouseEvent('click', o));
  frames.push(read());
  const t0 = performance.now(); let opened = null, still = null, last = frames[1][0];
  await new Promise(res => { const step = () => { const f = read(), now = performance.now(); frames.push(f);
    if (opened === null && line && !line.classList.contains('is-waiting')) opened = now;
    if (Math.abs(f[0] - last) > 0.05) { last = f[0]; still = null; } else if (still === null) still = now;
    if (now - t0 > most || (opened !== null && still !== null && now - Math.max(opened, still) >= 400)) res(); else requestAnimationFrame(step); };
    requestAnimationFrame(step); });
  return { frames, clock, opened: opened === null ? null : Math.round(opened - t0), ms: Math.round(performance.now() - t0) }; }"""


# A LINKED COMMENT'S NECK AND ITS TAIL, AS PAINTED (a rect is not a paint): its
# words' box and its drawing's, for plain_paint to read the shot at.
LINKED15 = """(id) => { const li = document.getElementById('c-' + id); if (!li) return null;
  li.scrollIntoView({ block: 'center' });
  const bub = li.querySelector(':scope > .cm-main > .cm-bubble'), art = li.querySelector(':scope > .cm-main > .cm-art');
  if (!bub || !art) return { why: 'not linked' };
  const b = bub.getBoundingClientRect(), a = art.getBoundingClientRect();
  const face = li.querySelector(':scope > .face-ring').getBoundingClientRect();
  return { vw: innerWidth, b: [b.left, b.top, b.right, b.bottom], a: [a.left, a.top, a.right, a.bottom],
           faceY: face.top + face.height / 2, faceR: face.right }; }"""


def plain_paint(pg, cid):
    """A drawing with words, ROWS DRAWN APART AS PAINTED (the owner's A, Dec 10;
    a rect is not a paint), read off a screenshot at named points (CSS px,
    scaled to the shot) against the page as painted at the screen's left edge
    level with the drawing: behind the words (at the right of their box, past
    the name and the time), in the strip between the words and the drawing, and
    in the room beside the drawing toward the face. Each must be the page,
    read in the comment's own room (the 12px between its face and its words,
    level with the face's middle; a desk's screen edge is another ground):
    nothing drawn round the words or the drawing (a balloon's card or line)."""
    from PIL import Image
    import io
    g = pg.evaluate(LINKED15, cid)
    if not g or g.get("why"):
        return {"why": (g or {}).get("why", "no comment")}
    pg.wait_for_timeout(450)
    g = pg.evaluate(LINKED15, cid)
    im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
    k = im.size[0] / g["vw"]
    _bl, bt, br_, bb = g["b"]
    al, at_, _ar, ab = g["a"]

    def px(x, y):
        return im.getpixel((min(max(round(x * k), 0), im.size[0] - 1), min(max(round(y * k), 0), im.size[1] - 1)))
    side = (at_ + ab) / 2
    page = px(g["faceR"] + 6, g["faceY"])
    want = {"behind the words, at the right of their box": (br_ - 4, bt + 4),
            "the strip between the words and the drawing": (al + 60, (bb + at_) / 2),
            "the room beside the drawing, toward the face": (al - 6, side)}
    wrong = {name: [px(x, y), page] for name, (x, y) in want.items() if max(abs(p - q) for p, q in zip(px(x, y), page)) > 4}
    return {"ok": not wrong, "wrong": wrong, "page": page, "scale": round(k, 2)}


def grew15(got, want):
    """A drawn comment growing to its room as it plays, from what GROW15 saw:
    its width went `want` px, never back; the box's own transition of its
    width ran its 0.3 s (a jump has none to report, however many frames there
    are: those are told, not asked); its top held still on the screen."""
    ws = [f[0] for f in got["frames"]]
    steps = [y - x for x, y in zip(ws, ws[1:])]
    ran = max([ms for what, ms in got["clock"] if what == "width"] or [0])
    way = ws[-1] - ws[0]
    back = [round(x, 2) for x in steps if x < -0.5]
    return {"ok": abs(way - want) <= 1.5 and way > 20 and ran >= 250 and not back and still_([f[2] for f in got["frames"]]),
            "way": round(way, 2), "want": round(want, 2), "ran": ran, "frames": len([x for x in steps if abs(x) > 0.3]),
            "back": back, "opened": got["opened"], "watched": got["ms"]}


STATES = """() => (window.SkriblInline ? SkriblInline.players() : []).map(p => { const s = p.state();
  return [s.id, { state: s.state, loaded: s.loaded, ms: Math.round(s.elapsedMs || 0) }]; })"""


READ = """(sel) => {
  const rgba = s => { const m = (s.match(/[\\d.]+/g) || []).map(Number); return m.length >= 3 ? [m[0], m[1], m[2], m.length > 3 ? m[3] : 1] : null; };
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                     return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const over = (c, g) => c[3] >= 1 ? c : [0, 1, 2].map(k => c[k] * c[3] + g[k] * (1 - c[3]));
  const ratio = (a, b) => { const x = lum(a), y = lum(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); };
  const ground = e => { const layers = [];
    for (let n = e; n; n = n.parentElement) { const b = rgba(getComputedStyle(n).backgroundColor);
      if (b && b[3] > 0) { layers.push(b); if (b[3] >= 1) break; } }
    let g = [255, 255, 255];
    for (let i = layers.length - 1; i >= 0; i--) { const l = layers[i]; g = [0, 1, 2].map(k => l[k] * l[3] + g[k] * (1 - l[3])); }
    return g; };
  const SKRIBLS = '.skribl-inline, .skribl-inline-line, #skriblGallery, .skribl-face';
  const out = { read: 0, low: [], small: [], fields: [], lowest: 99, words: [] };
  const roots = [...document.querySelectorAll(sel || 'main, header.top, nav.nav')];
  roots.forEach(root => root.querySelectorAll('*').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    const own = [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (!own) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight || r.right < 0 || r.left > innerWidth) return;
    const c = document.elementFromPoint(Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2)));
    if (!c || !(c === e || e.contains(c) || c.contains(e))) return;
    // FAINT BY OPACITY TOO: a word's own colour, and every opacity over it up the page (the census read the
    // colour alone, and a word faded with opacity read as full).
    let op = 1; for (let n = e; n && n !== document.documentElement; n = n.parentElement) op *= +getComputedStyle(n).opacity;
    const fg = rgba(getComputedStyle(e).color); fg[3] *= op;
    const g = ground(e), col = over(fg, g), k = ratio(col, g);
    out.read++;
    out.words.push(e.textContent.trim().slice(0, 24));
    if (k < out.lowest) out.lowest = Math.round(k * 100) / 100;
    if (k < 4.5) out.low.push((e.className || e.tagName) + ' "' + e.textContent.trim().slice(0, 30) + '" ' + k.toFixed(2));
  }));
  document.querySelectorAll('a[href], button, input, textarea, select, [role=button]').forEach(e => {
    if (!e.getClientRects().length || e.closest('[hidden], .words, .sr, ' + SKRIBLS)) return;
    if (sel && !e.closest(sel)) return;
    if (e.matches('input[type=radio]')) return;
    const r = e.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) return;
    if (r.width < 44 || r.height < 44) out.small.push((e.className || e.tagName) + ' "' + (e.textContent || e.value || '').trim().slice(0, 20) + '" ' + Math.round(r.width) + 'x' + Math.round(r.height));
  });
  document.querySelectorAll('input[type=text], input:not([type]), input[type=search], textarea, select').forEach(e => {
    if (!e.getClientRects().length) return;
    const fs = parseFloat(getComputedStyle(e).fontSize); if (fs < 16) out.fields.push((e.id || e.name) + ' ' + fs + 'px');
  });
  return out; }"""

# A copy of the database, and the site's two deletions run on it with the
# database's own cascade OFF (SKRIBL_SQLITE_FOREIGN_KEYS=0, the documented
# opt-out): what is gone then is gone because the code said so.
# ---- THE COMMENT THREAD, step 1 (sections 38 to 44) -----------------------------
# A token as the page paints it where `at` sits: a colour (`color`), a shadow
# (`boxShadow`) or a length (`width`), read off a probe put there and taken away.
TOKEN_JS = """const tok = (at, prop, val) => { const d = document.createElement('span'); d.style.position = 'absolute';
    d.style[prop] = val; at.appendChild(d); const v = getComputedStyle(d)[prop]; d.remove(); return v; };
  const rgb = s => (s.match(/[\\d.]+/g) || []).map(Number);
  const lum = c => { const v = c.slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
  const ratio = (a, b) => { const x = lum(rgb(a)), y = lum(rgb(b)); return Math.round((Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05) * 100) / 100; };"""

# THE LOOK: [a long comment, a short reply under it] read against their tokens:
# nothing drawn round its words (ROWS, DRAWN APART: the owner's A, Dec 10), the
# name and time's type, 12px from its face, no ruled line on a comment; a face
# not drawn yet with its initial; the count's pill; the row under its words, its
# word on a desk only.
LOOK = """([cid, rid]) => { """ + TOKEN_JS + """
  const sec = document.getElementById('comments'), bad = [];
  // ROWS, DRAWN APART (the owner's A, Dec 10): every comment's name, time and words in their box (.cm-bubble) on
  // the page, nothing drawn round them: no balloon's line (comments.js draws none), no tail, no card, no ring or
  // shadow; the name 15px in 600, the time 14px; 12px from the face.
  const one = (id) => { const li = document.getElementById('c-' + id), b = li && li.querySelector(':scope > .cm-main > .cm-bubble');
    if (!b) { bad.push(id + ': no box for its words'); return; }
    const cs = getComputedStyle(b), main = b.parentElement;
    if (main.querySelector(':scope > svg.cm-hand') || b.querySelector('.cm-tail') || main.classList.contains('is-hand'))
      bad.push(id + ' a balloon drawn round it');
    if (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' || cs.boxShadow !== 'none' || cs.borderTopStyle !== 'none' || cs.outlineStyle !== 'none')
      bad.push(id + ' something round its words: ' + [cs.backgroundColor, cs.boxShadow, cs.borderTopStyle, cs.outlineStyle].join(' '));
    if (!b.querySelector('.cm-name') || !b.querySelector('.cm-when') || !b.querySelector('.cm-words')) bad.push(id + ': name, when or words outside');
    const nm = getComputedStyle(b.querySelector('.cm-name')), wh = getComputedStyle(b.querySelector('.cm-when'));
    if (nm.fontSize !== '15px' || nm.fontWeight !== '600' || wh.fontSize !== '14px') bad.push(id + ' type ' + [nm.fontSize, nm.fontWeight, wh.fontSize].join(' '));
    const f = li.querySelector(':scope > .face-ring').getBoundingClientRect(), m = main.getBoundingClientRect();
    if (Math.abs(m.left - f.right - 12) > 0.5) bad.push(id + ' ' + Math.round(m.left - f.right) + 'px from its face');
    const lc = getComputedStyle(li);
    if (lc.borderTopWidth !== '0px' || lc.boxShadow !== 'none') bad.push(id + ' a ruled line: ' + lc.borderTopWidth + ' ' + lc.boxShadow); };
  one(cid); one(rid);
  const blank = document.querySelector('#c-' + cid + ' > .face-ring .face-blank'), name = document.querySelector('#c-' + cid + ' .cm-name');
  const count = document.querySelector('[data-cm-count]'), tint = tok(sec, 'color', 'var(--tint)'), ink = tok(sec, 'color', 'var(--accent-ink)');
  const fb = blank ? getComputedStyle(blank) : null, cc = count ? getComputedStyle(count) : null;
  const faces = { letter: blank ? blank.textContent.trim() : null, want: name ? name.textContent.trim()[0] : null,
    ground: fb && fb.backgroundColor === tint, ink: fb && fb.color === ink, ratio: fb ? ratio(fb.color, fb.backgroundColor) : 0,
    // The count is the small label's own number, plain: its second ink and no
    // pill (a lilac pill beside a bold "Comments" until the Calm Post Page).
    plain: !!cc && cc.backgroundColor === 'rgba(0, 0, 0, 0)' && cc.color === tok(sec, 'color', 'var(--ink-2)')
           && cc.fontSize === '15px' && cc.fontWeight === '600' };
  faces.ok = faces.letter === faces.want && faces.ground && faces.ink && faces.ratio >= 4.5 && faces.plain;
  const li = document.getElementById('c-' + cid), acts = li.querySelector(':scope > .cm-main > .cm-acts');
  const reply = acts && acts.querySelector('[data-cm-answer]'), dots = acts && acts.querySelector('[data-cm-menu]');
  const word = reply && reply.querySelector('.cm-word'), ink2 = tok(sec, 'color', 'var(--ink-2)');
  const big = e => { const r = e.getBoundingClientRect(); return r.width >= 44 && r.height >= 44; };
  const wr = word ? word.getBoundingClientRect() : null;
  const row = { under: !!acts && !li.querySelector('.cm-bubble').contains(acts), reply: !!reply && big(reply), dots: !!dots && big(dots),
    ink: !!reply && getComputedStyle(reply).color === ink2 && getComputedStyle(dots).color === ink2,
    word: !wr ? 'none' : wr.width > 10 && wr.height > 10 ? 'shown' : 'unseen', said: word ? word.textContent : null };
  row.ok = row.under && row.reply && row.dots && row.ink && row.said === 'Reply';
  return { bad, faces, row, read: true }; }"""

# THE LINE under comment `cid`, every branch: the parent's line down from its
# face, each reply's curve from its face, a line on past each reply but the last
# in its branch, all 2px of --card-edge; and "Read more" hanging from it.
LINE = """(cid) => { """ + TOKEN_JS + """
  const top = document.getElementById('c-' + cid), edge = tok(top, 'color', 'var(--card-edge)'), out = { bad: [] };
  const drawn = (e, pseudo, side) => { const cs = getComputedStyle(e, pseudo);
    return cs.content !== 'none' && cs['border' + side + 'Color'] === edge && cs['border' + side + 'Width'] === '2px'; };
  const branch = li => { const ans = li.querySelector(':scope > .cm-answers'); if (!ans) return;
    if (!drawn(li.querySelector(':scope > .cm-main'), '::before', 'Left')) out.bad.push(li.dataset.comment + ': no line down');
    const kids = [...ans.children];
    kids.forEach((k, i) => { const curve = k.classList.contains('cm-rm') ? drawn(k, '::before', 'Bottom') : drawn(k.querySelector(':scope > .face-ring'), '::before', 'Bottom');
      if (!curve) out.bad.push((k.dataset.comment || 'read more') + ': no curve');
      const on = getComputedStyle(k, '::after').content !== 'none';
      if (on !== (i < kids.length - 1)) out.bad.push((k.dataset.comment || 'read more') + (on ? ': a line past the last' : ': no line on'));
      if (k.classList.contains('cm')) branch(k); }); };
  branch(top);
  const a = top.querySelector('.cm-rm .rm-link');
  out.rm = a ? { h: Math.round(a.getBoundingClientRect().height), href: a.getAttribute('href'),
                 ratio: ratio(getComputedStyle(a).color, getComputedStyle(document.body).backgroundColor) } : null;
  out.ok = !out.bad.length && !!out.rm;
  return out; }"""

# One at rest: whether its column draws the line down, and whether anything
# hangs under it (section 39: at rest, nothing does).
BARE = """(id) => { const li = document.getElementById('c-' + id); if (!li) return { line: null, more: null };
  const cs = getComputedStyle(li.querySelector(':scope > .cm-main'), '::before');
  return { line: cs.content !== 'none' && (cs.borderLeftStyle !== 'none' || cs.backgroundColor !== 'rgba(0, 0, 0, 0)'),
           more: !!li.querySelector(':scope > .cm-answers .cm-rm') }; }"""

# The words' room: each one's column beside its face.
# THE ROOM IS THE COMMENT'S COLUMN (the grid's second track), not its .cm-main:
# since the Pen Loop (Dec 3) a drawing's comment could be as wide as its words,
# its .cm-main fitted to them.
ROOM = """(ids) => ids.map(id => { const li = document.getElementById('c-' + id);
  return li ? Math.round(parseFloat(getComputedStyle(li).gridTemplateColumns.split(' ')[1])) : null; })"""

# A comment's time, the way to its own page: its tap's height, where it goes,
# its ink on the page.
WHEN_LINK = """(id) => { """ + TOKEN_JS + """
  const a = document.querySelector('#c-' + id + ' > .cm-main .cm-when'), r = a.getBoundingClientRect();
  return { h: Math.round(r.height), href: a.getAttribute('href'),
           ratio: ratio(getComputedStyle(a).color, getComputedStyle(document.body).backgroundColor) }; }"""

# BLUESKY'S WAY (section 47): the conversation followed down under comment
# `id`, as the page shows it: each reply's id and its count by the talk cloud,
# every face's centre (one column: all the same), and "Read N more replies"
# after it (its words, where it goes, its height, its circled plus's centre).
CHAIN = """(id) => { const li = document.getElementById('c-' + id); if (!li) return null;
  const ch = li.querySelector(':scope > .cm-chain'), items = ch ? [...ch.querySelectorAll(':scope > .cm')] : [];
  const n = x => (x.querySelector(':scope > .cm-main .cm-acts .cm-n') || {}).textContent || null;
  const face = x => { const f = x.querySelector(':scope > .face-ring, :scope > .cm-gone-face'); if (!f) return null;
    const r = f.getBoundingClientRect(); return Math.round((r.left + r.width / 2) * 100) / 100; };
  const rm = ch && ch.querySelector(':scope > .cm-rm'), a = rm && rm.querySelector('.rm-link'), ic = a && a.querySelector('.ic');
  return { n: n(li), chain: items.map(x => [x.dataset.comment, n(x)]), faces: [li, ...items].map(face),
           more: a ? { words: a.textContent.trim(), href: a.getAttribute('href'), h: Math.round(a.getBoundingClientRect().height),
                       mid: Math.round((ic.getBoundingClientRect().left + ic.getBoundingClientRect().width / 2) * 100) / 100 } : null }; }"""
# The line down the conversation under comment `id`: from the comment's face
# down, into each reply's face and on from it but the last (or on into "Read
# more"), each piece the sheets' violet at 70% (THE THREAD'S LINE: the owner's
# A, Dec 10), centred under the faces (never stepping in), the run down from a
# face drawn by hand (a mask) and the piece into the next face straight (none);
# and no curve anywhere in the list (no line of the thread with a bottom edge).
STRAIGHT = """(id) => { """ + TOKEN_JS + """
  const li = document.getElementById('c-' + id), ink = tok(li, 'color', 'var(--sheet-line)'), bad = [];
  const ch = li.querySelector(':scope > .cm-chain'); if (!ch) return { ok: false, bad: ['no conversation'] };
  const items = [...ch.querySelectorAll(':scope > .cm')], rm = ch.querySelector(':scope > .cm-rm');
  const mask = cs => cs.webkitMaskImage || cs.maskImage || 'none';
  const piece = cs => cs.content !== 'none' && cs.backgroundColor === ink && cs.opacity === '0.7' && cs.borderBottomStyle === 'none';
  const faceX = x => { const f = x.querySelector(':scope > .face-ring, :scope > .cm-gone-face').getBoundingClientRect(); return f.left + f.width / 2; };
  const midX = (e, cs) => e.getBoundingClientRect().left + parseFloat(cs.left) + parseFloat(cs.width) / 2;
  const down = x => { const m = x.querySelector(':scope > .cm-main'), cs = getComputedStyle(m, '::before');
    if (!piece(cs)) return false;
    if (!mask(cs).startsWith('url(')) bad.push((x.dataset.comment || '') + ': its run is not drawn by hand');
    if (Math.abs(midX(m, cs) - faceX(x)) > 0.5) bad.push((x.dataset.comment || '') + ': its run steps in');
    return true; };
  const into = x => { const f = x.querySelector(':scope > .face-ring, :scope > .cm-gone-face'), cs = getComputedStyle(f, '::before');
    if (!piece(cs)) return false;
    if (mask(cs) !== 'none') bad.push(x.dataset.comment + ': the piece into its face is not straight');
    if (Math.abs(midX(f, cs) - faceX(x)) > 0.5) bad.push(x.dataset.comment + ': the piece into its face steps in');
    return true; };
  if (!down(li)) bad.push('no line down from the comment');
  items.forEach((x, i) => { if (!into(x)) bad.push(x.dataset.comment + ': no line into its face');
    const last = i === items.length - 1 && !rm;
    if (down(x) === last) bad.push(x.dataset.comment + (last ? ': a line past the last' : ': no line on')); });
  if (rm && !piece(getComputedStyle(rm, '::before'))) bad.push('no line into Read more');
  document.querySelectorAll('[data-cm-list] :is(.cm, .cm > .cm-main, .cm > .face-ring, .cm > .cm-gone-face, .cm-rm)').forEach(e =>
    ['::before', '::after'].forEach(p => { const cs = getComputedStyle(e, p);
      if (cs.content !== 'none' && cs.borderBottomStyle !== 'none' && cs.borderBottomWidth !== '0px') bad.push('a curve: ' + e.className); }));
  return { ok: !bad.length, bad: bad.slice(0, 6) }; }"""
# ROWS, DRAWN APART (section 51; the owner's A, Dec 10), each comment `ids`
# as laid out: anything of a balloon (the drawn line, the tail, the class), its
# words' box's ground, ring, border and outline, the room between the face and
# the words, and a drawing's width against the words' column.
ROWS51 = """(ids) => ids.map(id => { const li = document.getElementById('c-' + id); if (!li) return null;
  const main = li.querySelector(':scope > .cm-main'), b = main.querySelector(':scope > .cm-bubble'), cs = getComputedStyle(b);
  const f = li.querySelector(':scope > .face-ring').getBoundingClientRect(), m = main.getBoundingClientRect(), art = main.querySelector('.cm-art');
  return { balloon: !!main.querySelector('svg.cm-hand, .cm-tail') || main.classList.contains('is-hand'),
           ground: cs.backgroundColor, ring: cs.boxShadow, border: cs.borderTopStyle, outline: cs.outlineStyle,
           room: Math.round((m.left - f.right) * 100) / 100,
           art: art ? Math.round((art.getBoundingClientRect().width - m.width) * 100) / 100 : null }; })"""
# EVERY CONVERSATION LIT, A GROOVE UNDER EACH (section 51): each conversation
# in the list, its class (is-band: which of the two drawn grooves it takes),
# its ground (none) and its light (its background image), its round, its
# padding, its margins, the room above it, and its groove (its ::after: where
# it lies and what it paints); each reply's ground and light (none); the
# light's token, the purple the page wears at its top (body's), and the two
# grooves' tokens, each read as the page resolves it.
BANDS51 = """() => { const list = document.querySelector('[data-cm-list]');
  const tops = [...list.children].filter(e => e.classList.contains('cm'));
  const probe = (prop, v) => { const t = document.createElement('span'); t.style[prop] = v; list.appendChild(t);
    const c = getComputedStyle(t)[prop]; t.remove(); return c; };
  const page = (getComputedStyle(document.body).backgroundImage.match(/rgba?\\([^)]*\\)/) || [''])[0];
  const one = li => { const cs = getComputedStyle(li), a = getComputedStyle(li, '::after');
    return { cls: li.classList.contains('is-band'), ground: cs.backgroundColor, light: cs.backgroundImage, round: cs.borderTopLeftRadius,
             pad: [cs.paddingTop, cs.paddingRight, cs.paddingBottom, cs.paddingLeft].join(' '), side: [cs.marginLeft, cs.marginRight].join(' '),
             above: cs.marginTop, after: a.content, groove: [a.left, a.right, a.bottom, a.height].join(' '), gpaint: a.backgroundImage }; };
  return { glow: probe('color', 'var(--cm-glow)'), page, a: probe('backgroundImage', 'var(--cm-groove-a)'),
           b: probe('backgroundImage', 'var(--cm-groove-b)'), tops: tops.map(one),
           replies: [...list.querySelectorAll('.cm-chain > .cm')].map(li => [getComputedStyle(li).backgroundColor, getComputedStyle(li).backgroundImage]) }; }"""


def glow_paint51(pg):
    """THE LIGHT AND THE GROOVE AS PAINTED (section 51; a rect is not a paint),
    in the first two conversations, whole pixels of the screen's own, each spot
    brought to the middle of the screen before it is read (a conversation may
    be a tall drawing): the light at the middle of each one's floor (8px over
    its foot) against the page (the second's top, where its light has gone),
    and the first's at its side (4px in) and its top (4px down); and each
    one's groove, at twelve points across it (6% to 94%); and, at each one's
    middle a third of the way up (`reach`), whether any light is left there
    (the owner's F3, Dec 12: it stays down at the line); its strongest pixel
    against the light just over it, and where its dark line meets the glint
    under it (the strip's sharpest rise), whose sway says it is drawn by hand
    (a straight one keeps one row) and whose largest step from one point to
    the next says it never kinks."""
    from PIL import Image
    import io
    boxes = pg.evaluate("""() => [...document.querySelector('[data-cm-list]').children].filter(e => e.classList.contains('cm'))
      .slice(0, 2).map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top + scrollY, r.width, r.height]; })""")

    def shot(doc_y):
        top = pg.evaluate("(y) => { window.scrollTo(0, Math.max(0, y - innerHeight / 2)); return scrollY; }", doc_y)
        pg.wait_for_timeout(200)
        im = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
        k = im.size[0] / pg.evaluate("() => innerWidth")
        top = pg.evaluate("() => scrollY")

        def px(x, y):
            return im.getpixel((min(max(int(x * k), 0), im.size[0] - 1), min(max(int((y - top) * k), 0), im.size[1] - 1)))
        return im, k, top, px
    (ax, ay, aw, ah), (bx, by, bw, bh) = boxes
    _im, _k, _t, px = shot(by + 4)
    page = px(bx + bw / 2, by + 4)
    _im, _k, _t, px = shot(ay + 4)
    out = {"floor": [], "side": None, "top": round(contrast(px(ax + aw / 2, ay + 4), page), 3), "strong": [], "sway": [], "step": [],
           "reach": []}
    for n, (x, y, w, h) in enumerate(boxes):
        foot = y + h
        im, k, top, px = shot(foot)
        out["floor"].append(round(contrast(px(x + w / 2, foot - 8), page), 3))
        if n == 0:
            out["side"] = round(contrast(px(x + 4, foot - 8), page), 3)
        edges, strong = [], 1.0
        for i in range(12):
            xx = int((x + w * (0.06 + 0.88 * i / 11)) * k)
            ref = im.getpixel((xx, int((foot - 5 - top) * k)))
            ys = list(range(int((foot - 3.5 - top) * k), int((foot + 3.5 - top) * k)))
            ls = [lum(im.getpixel((xx, yy))) for yy in ys]
            j = max(range(len(ls) - 1), key=lambda q: ls[q + 1] - ls[q])
            edges.append((ys[j] + 1) / k + top - foot)
            strong = max(strong, max(contrast(im.getpixel((xx, yy)), ref) for yy in ys))
        out["strong"].append(round(strong, 3))
        out["sway"].append(round(max(edges) - min(edges), 2))
        out["step"].append(round(max(abs(b_ - a_) for a_, b_ in zip(edges, edges[1:])), 2))
    # The reach: a third of the way up, with each conversation's own contents hidden (they keep their room),
    # so what is read is the light alone, never a word or a drawing that happens to sit there.
    HIDE = """(on) => { for (const c of [...document.querySelector('[data-cm-list]').children].filter(e => e.classList.contains('cm')).slice(0, 2))
      for (const k of c.children) k.style.visibility = on ? 'hidden' : ''; }"""
    pg.evaluate(HIDE, True)
    for (x, y, w, h) in boxes:
        im, k, top, px = shot(y + h - h / 3)
        out["reach"].append(round(contrast(px(x + w / 2, y + h - h / 3), page), 3))
    pg.evaluate(HIDE, False)
    return out


# THE THREAD'S LINE UNDER COMMENT `id` (section 51), as laid out: where its run
# down from the face starts and ends, where the straight piece into the reply's
# face starts and ends, against the two faces; their middles against the faces'
# middle; their masks. On the screen (the comment brought to its middle), for
# the paint to be read where it is.
THREAD51 = """(id) => { const li = document.getElementById('c-' + id); if (!li) return null;
  li.scrollIntoView({ block: 'center' });
  const face = li.querySelector(':scope > .face-ring').getBoundingClientRect(), main = li.querySelector(':scope > .cm-main');
  const m = main.getBoundingClientRect(), mb = getComputedStyle(main, '::before');
  const rf = li.querySelector(':scope > .cm-chain > .cm > .face-ring'); if (!rf) return null;
  const rr = rf.getBoundingClientRect(), rb = getComputedStyle(rf, '::before');
  const runTop = m.top + parseFloat(mb.top), runBottom = m.bottom - parseFloat(mb.bottom);
  const inTop = rr.top + parseFloat(rb.top), inBottom = inTop + parseFloat(rb.height);
  const cx = face.left + face.width / 2, r2 = x => Math.round(x * 100) / 100;
  return { under: r2(runTop - face.bottom), above: r2(rr.top - inBottom), meet: r2(inTop - runBottom),
           runX: r2(m.left + parseFloat(mb.left) + parseFloat(mb.width) / 2 - cx), inX: r2(rr.left + parseFloat(rb.left) + parseFloat(rb.width) / 2 - cx),
           runMask: (mb.webkitMaskImage || mb.maskImage || 'none').slice(0, 26), inMask: rb.webkitMaskImage || rb.maskImage || 'none',
           cx: r2(cx), runTop: r2(runTop), runBottom: r2(runBottom) }; }"""


def thread_paint51(pg, cid, scale):
    """THE THREAD'S LINE AS PAINTED (section 51; a rect is not a paint): down
    its run (2px clear of each end), the line's middle on each row of the
    screen's own pixels, weighed by how far each pixel is from the page, in CSS
    px from the face's middle. Its sway (the most and least) says it is drawn
    by hand and never far; its largest step from one row to the next says it
    never kinks (a squiggle)."""
    from PIL import Image
    import io
    g = pg.evaluate(THREAD51, cid)
    if not g:
        return None
    pg.wait_for_timeout(250)
    g = pg.evaluate(THREAD51, cid)
    h = g["runBottom"] - g["runTop"] - 4
    im = Image.open(io.BytesIO(pg.screenshot(clip={"x": g["cx"] - 6, "y": g["runTop"] + 2, "width": 12, "height": h}))).convert("RGB")
    page = im.getpixel((0, im.height // 2))
    mids = []
    for y in range(im.height):
        ws = [(x, abs(lum(im.getpixel((x, y))) - lum(page))) for x in range(im.width)]
        tot = sum(w for _, w in ws)
        if tot > 0.02:
            mids.append(sum(x * w for x, w in ws) / tot / scale - 6)
    if len(mids) < 10:
        return {"rows": len(mids)}
    return {"rows": len(mids), "of": im.height, "sway": round(max(mids) - min(mids), 2),
            "most": round(max(abs(x) for x in mids), 2),
            "step": round(max(abs(b_ - a_) for a_, b_ in zip(mids, mids[1:])), 3)}


# The count by each talk cloud, for each of `ids`: what it says, Reply's name,
# the word (shown, or clipped for a screen reader), whether it is the count
# alone (signed out), and its ink on the page.
COUNTS = """(ids) => { """ + TOKEN_JS + """
  const ground = getComputedStyle(document.body).backgroundColor;
  return ids.map(id => { const li = document.getElementById('c-' + id), b = li.querySelector(':scope > .cm-main [data-cm-answer]'),
    t = li.querySelector(':scope > .cm-main .cm-tally'), n = (b || t) && (b || t).querySelector('.cm-n'), w = b && b.querySelector('.cm-word');
    return { n: n ? n.textContent : null, label: b ? b.getAttribute('aria-label') : null, tally: !!t,
             word: w ? getComputedStyle(w).clipPath === 'none' && w.getBoundingClientRect().width > 2 : null,
             ink: n ? ratio(getComputedStyle(n).color, ground) : null }; }); }"""
# Press Post in the open box and watch for 2.5s: the new comment if it shows
# (and whether it took the landing's tint), and whether a count glowed.
POST_WATCH = """async () => {
  const before = new Set([...document.querySelectorAll('.cm')].map(e => e.dataset.comment));
  let glow = false;
  const mo = new MutationObserver(ms => ms.forEach(m => { if (m.target.classList && m.target.classList.contains('is-glow')) glow = true; }));
  mo.observe(document.getElementById('comments'), { attributes: true, attributeFilter: ['class'], subtree: true });
  document.querySelector('[data-cm-post]').click();
  const t0 = performance.now(); let li = null, landed = false;
  await new Promise(res => { const step = () => {
    li = li || [...document.querySelectorAll('.cm')].find(e => !before.has(e.dataset.comment)) || null;
    if (li && li.classList.contains('is-landed')) landed = true;
    if (performance.now() - t0 > 2500 && !document.querySelector('[data-cm-post]').disabled) res(); else requestAnimationFrame(step); };
    requestAnimationFrame(step); });
  mo.disconnect();
  return { shown: li ? li.dataset.comment : null, landed, glow }; }"""

# A comment's own page, as it reads: its address and header, the way to it,
# it (its words and its face's size), "Replies" and how many, its row's count,
# and its replies with theirs.
# Where the way's line ends against the face it runs into (section 40): for
# each way item, its line's foot less that circle's edge at the line's middle
# (the next face on the way, then the comment's own), in px: 0 is a join, more
# paints across the face.
JOIN = r"""() => {
  const items = [...document.querySelectorAll('.cm-way > .cm-way-item')];
  const head = document.querySelector('.cm-page > .post-head .face-ring, .cm-page > .cm-gone-head .cm-gone-face');
  // The comment you opened sits on a band (the page's ::before): the last line stops at its top edge (the owner,
  // Nov 18), which lies the band's own margin under where the head's row begins.
  const page = document.querySelector('.cm-page'), bs = page ? getComputedStyle(page, '::before') : null;
  const hd = document.querySelector('.cm-page > .post-head');
  const bandTop = bs && bs.content !== 'none' && hd
    ? hd.getBoundingClientRect().top - parseFloat(getComputedStyle(hd).marginTop) + parseFloat(bs.marginTop) : null;
  const out = [];
  items.forEach((it, i) => {
    const cs = getComputedStyle(it, '::before');
    if (cs.content === 'none') return;
    const r = it.getBoundingClientRect();
    const x = r.left + parseFloat(cs.left) + parseFloat(cs.borderLeftWidth) / 2;
    const foot = r.bottom - parseFloat(cs.bottom);
    if (i + 1 === items.length && bandTop !== null) { out.push(Math.round((foot - bandTop) * 100) / 100); return; }
    const next = i + 1 < items.length ? items[i + 1].querySelector(':scope > .cm-way-link > :first-child') : head;
    if (!next) return;
    const f = next.getBoundingClientRect(), rad = f.width / 2, cx = f.left + rad;
    const edge = f.top + rad - Math.sqrt(Math.max(0, rad * rad - (x - cx) * (x - cx)));
    out.push(Math.round((foot - edge) * 100) / 100);
  });
  return out; }"""

PAGE_OF = """() => { const s = document.querySelector('[data-cm-subject]'), c = document.querySelector('[data-cm-count]');
  const f = s ? s.querySelector(':scope > .post-head .face-ring') : null;
  return { path: location.pathname, title: (document.querySelector('.top-title') || {}).textContent || null,
    way: [...document.querySelectorAll('.cm-way-item')].map(li => [li.querySelector('.cm-way-head b').textContent, li.querySelector('a').getAttribute('href')]),
    words: s ? (s.querySelector(':scope > .post-words') || {}).textContent || null : null,
    face: f ? Math.round(f.getBoundingClientRect().width) : null,
    heading: (() => { const l = document.querySelector('[data-cm-head]'); return l && !l.hidden ? l.innerText.replace(/\\s+/g, ' ').trim() : null; })(),
    count: (() => { const l = document.querySelector('[data-cm-head]'); return c && l && !l.hidden ? c.textContent : null; })(),
    row: s ? (s.querySelector(':scope > .cm-row .post-count span') || {}).textContent || null : null,
    list: [...document.querySelectorAll('[data-cm-list] > .cm')].map(li => [li.dataset.comment,
      [...li.querySelectorAll(':scope > .cm-answers > .cm')].map(x => x.dataset.comment)]) }; }"""

# Post a reply to `id` and watch the count by its talk cloud on every frame:
# what it says before and after, how many replies came into the list (one
# continuing a conversation followed down: Bluesky's way), and its glow (the
# landing's tint on its Reply, then gone).
PAST_AND_WATCH = """async (id) => { """ + TOKEN_JS + """
  const li = document.getElementById('c-' + id), tint = tok(li, 'backgroundColor', 'var(--tint)');
  const btn = () => li.querySelector(':scope > .cm-main .cm-acts [data-cm-answer]');
  const words = () => ((btn() || li).querySelector('.cm-n') || {}).textContent || null;
  const all = () => document.querySelectorAll('[data-cm-list] .cm').length, before = words(), kids0 = all();
  document.querySelector('[data-cm-post]').click();
  const t0 = performance.now(); let glow = false, onTint = false, faded = false;
  await new Promise(res => { const step = () => { const a = btn();
    if (a && a.classList.contains('is-glow')) { glow = true; if (getComputedStyle(a).backgroundColor === tint) onTint = true; }
    if (glow && a && !a.classList.contains('is-glow')) faded = true;
    if (performance.now() - t0 > 4000) res(); else requestAnimationFrame(step); }; requestAnimationFrame(step); });
  return { more: [before, words()], new: all() - kids0, glow, tint: onTint, faded,
           count: (document.querySelector('[data-cm-count]') || {}).textContent }; }"""


# Each drawn comment's drawing: how wide, where it sits (alone in the one
# balloon under its name, or in its own balloon linked under the words': the
# owner's "All yes (my row)", Nov 27), whether the balloon that holds it is it
# and its 7px each side within its room, and whether it waits still.
ARTS = """(ids) => ids.map(id => { const li = document.getElementById('c-' + id), a = li && li.querySelector(':scope > .cm-main .cm-art');
  if (!a) return { w: null, where: null, fits: false, still: false, plain: false };
  const main = li.querySelector(':scope > .cm-main'), bub = main.querySelector(':scope > .cm-bubble');
  const room = parseFloat(getComputedStyle(li).gridTemplateColumns.split(' ')[1]);
  const box = a.querySelector('.skribl-inline'), w = box ? box.getBoundingClientRect().width : 0;
  const where = a.parentElement === bub ? (bub.classList.contains('is-pic') && !bub.querySelector('.cm-words') ? 'alone' : 'in the words')
              : a.parentElement === main && a.previousElementSibling === bub ? 'linked' : 'elsewhere';
  const st = window.SkriblInline && box ? (SkriblInline.players().find(p => p.el === box) || null) : null;
  // THE DRAWING IS THE WHOLE ROW (the owner, Dec 3; ROWS, DRAWN APART since the owner's A, Dec 10): under its
  // name or under its words, it is the words' column, the comment's room; and nothing is drawn round it or its
  // words (no balloon, no card, no line).
  const mw = main.getBoundingClientRect().width, bc = getComputedStyle(bub);
  const plain = !main.querySelector('svg.cm-hand, .cm-tail') && bc.backgroundColor === 'rgba(0, 0, 0, 0)' && bc.boxShadow === 'none'
                && getComputedStyle(a).boxShadow === 'none' && getComputedStyle(a).backgroundColor === 'rgba(0, 0, 0, 0)';
  return { w: Math.round(w), where, room: Math.round(room), plain,
           fits: Math.abs(w - room) <= 1 && Math.abs(mw - room) <= 0.5,
           still: !st || (st.state().state !== 'playing' && !st.state().loaded) }; })"""

# A drawn reply's own page: its drawing's box against the page's column, which
# side it is on, whether it plays, and the way's stills.
DRAWN_PAGE = """() => { const art = document.querySelector('[data-cm-subject] > .post-art'), page = document.querySelector('[data-cm-subject]');
  const way = document.querySelector('.cm-way'), box = art && art.querySelector('.skribl-inline');
  const ar = art ? art.getBoundingClientRect() : null, pr = page.getBoundingClientRect(), wr = way.getBoundingClientRect();
  const players = window.SkriblInline ? SkriblInline.players() : [];
  const me = box ? players.find(p => p.el === box) : null;
  return { art: ar ? { full: Math.abs(ar.width - pr.width) <= 1, side: ar.right <= wr.left + 1 && ar.width > wr.width } : null,
           playing: !!me && (me.state().state === 'playing' || me.state().elapsedMs > 0),
           stills: [...document.querySelectorAll('.cm-way-item')].map(li => { const p = li.querySelector('.cm-way-pic');
             return [!!p, p ? Math.round(p.getBoundingClientRect().height) : null]; }) }; }"""

# A PLACE, read against its tokens: its ring (1.5px of the card's edge,
# inset), its words in the row's second ink on the page, nothing of a
# comment's own (no bubble, name, face or row), and what hangs under it.
PLACE_LOOK = """(id) => { """ + TOKEN_JS + """
  const li = document.getElementById('c-' + id); if (!li) return { ok: false, why: 'no place' };
  const ring = li.querySelector(':scope > .cm-gone-face'), line = li.querySelector(':scope > .cm-main > .cm-gone');
  const edge = tok(li, 'color', 'var(--card-edge)'), ink2 = tok(li, 'color', 'var(--ink-2)'), rs = ring ? getComputedStyle(ring) : null;
  const out = { ring: !!rs && rs.boxShadow.includes(edge) && rs.boxShadow.includes('1.5px') && rs.boxShadow.includes('inset'),
    words: line ? line.textContent : null, ink: !!line && getComputedStyle(line).color === ink2,
    ratio: line ? ratio(getComputedStyle(line).color, getComputedStyle(document.body).backgroundColor) : 0,
    bare: !li.querySelector(':scope > .cm-main .cm-bubble, :scope > .cm-main .cm-acts, :scope > .face-ring, :scope > .cm-main .cm-name'),
    more: li.getAttribute('data-replies') };
  out.ok = out.ring && out.words === 'This reply was deleted' && out.ink && out.ratio >= 4.5 && out.bare && out.more === '1';
  return out; }"""

# A place's own page: its head, the header, its small label ("1 reply": a
# place has nobody's name to say) and what hangs under it, and that nothing
# there takes a reply: no answer bar, no line, no box, no row.
PLACE_PAGE = """() => ({ head: (document.querySelector('[data-cm-subject] > .cm-gone-head .cm-gone') || {}).textContent || null,
  ring: !!document.querySelector('[data-cm-subject] > .cm-gone-head .cm-gone-face'),
  title: (document.querySelector('.top-title') || {}).textContent || null,
  heading: (() => { const l = document.querySelector('[data-cm-head]'); return l && !l.hidden ? l.innerText.replace(/\\s+/g, ' ').trim() : null; })(),
  list: [...document.querySelectorAll('[data-cm-list] > .cm')].map(li => li.dataset.comment),
  bar: !!document.querySelector('.ans-bar, .ans'), line: !!document.querySelector('.cm-say, [data-cm-new]'), box: !!document.querySelector('[data-cm-box]'),
  row: !!document.querySelector('[data-cm-subject] > .cm-row') })"""

# THE COMMENT YOU OPENED (section 48; the owner's "Yes to c", Nov 18), its own
# page as laid out: the boxes of its head and face (the head spans the words'
# column), its time and drawing and the page; the band (the page's ::before)
# and the ring round its face as computed; the colour of every word on the band
# and of each of the row's marks; the heading's words; whether the parts run
# top to bottom in the page's order (a part dropped into an empty row comes out
# of it); each part's width (none squeezed beside the band: on a phone a part
# placed by its row alone once took a column of its own and left the rest a
# sliver, in order and inside the screen); on a desk, the gaps down the words'
# column from the head to the time; and how wide the page is. Section 48 reads
# the paint itself off pixels.
FOCUS = """() => { """ + TOKEN_JS + """
  const s = document.querySelector('[data-cm-subject]'); if (!s) return null;
  const box = el => { if (!el || !el.getClientRects().length) return null; const r = el.getBoundingClientRect();
    return { l: r.left, t: r.top, r: r.right, b: r.bottom }; };
  const head = s.querySelector(':scope > .post-head'), face = head && head.querySelector('.face-ring, .cm-gone-face');
  const desk = innerWidth >= 900, band = getComputedStyle(s, '::before'), fs = face ? getComputedStyle(face) : null;
  const flow = [...s.children].filter(e => e.getClientRects().length && !(desk && e.matches('.post-art')));
  const order = flow.every((e, i) => i === 0 || e.getBoundingClientRect().top >= flow[i - 1].getBoundingClientRect().bottom - 1);
  // The band's rows: the answer bar's room is under the band, not one of them.
  const parts = flow.filter(e => !e.matches('.cm-way, .comments, .post-art, .ans'));
  const ans = s.querySelector(':scope > .ans'), barEl = s.querySelector('.ans-bar'), metaEl = s.querySelector(':scope > .post-meta');
  const fixed = !!barEl && getComputedStyle(barEl).position === 'fixed';
  const gaps = parts.slice(1).map((e, i) => Math.round(e.getBoundingClientRect().top - parts[i].getBoundingClientRect().bottom));
  const widths = flow.map(e => [e.tagName.toLowerCase() + '.' + (e.className || '').split(' ')[0], Math.round(e.getBoundingClientRect().width)]);
  const texts = [], named = e => e.tagName.toLowerCase() + (typeof e.className === 'string' && e.className ? '.' + e.className.split(' ')[0] : '');
  parts.forEach(p => [p, ...p.querySelectorAll('*')].forEach(e => {
    if ([...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim()) && e.getClientRects().length)
      texts.push([named(e), e.textContent.trim().slice(0, 20), getComputedStyle(e).color]); }));
  const marks = [...s.querySelectorAll(':scope > .cm-row .ic')].filter(e => e.getClientRects().length).map(e => getComputedStyle(e).color);
  const last = [...s.querySelectorAll('.cm-way > .cm-way-item')].pop(), ls = last ? getComputedStyle(last, '::before') : null;
  const line = last && ls.content !== 'none' && band.content !== 'none' && head ? {
    x: last.getBoundingClientRect().left + parseFloat(ls.left) + parseFloat(ls.borderLeftWidth) / 2,
    top: head.getBoundingClientRect().top - parseFloat(getComputedStyle(head).marginTop) + parseFloat(band.marginTop) } : null;
  return { head: box(head), face: box(face), line, meta: box(s.querySelector(':scope > .post-meta')), art: box(s.querySelector(':scope > .post-art')),
    page: box(s), band: band.content !== 'none' ? band.backgroundColor : null,
    tint: tok(s, 'backgroundColor', 'color-mix(in srgb, var(--tint) 70%, transparent)'),
    ring: fs ? { style: fs.outlineStyle, width: fs.outlineWidth, offset: fs.outlineOffset, color: fs.outlineColor,
                 ink: tok(s, 'color', 'var(--accent-ink)') } : null,
    texts, marks, order, gaps, widths, desk,
    // The answer bar: where a phone's stands on the screen (the paint under it
    // is not the page's), how far under the time a desk's is, and what its line says.
    bar: barEl ? { fixed, top: barEl.getBoundingClientRect().top,
                   gap: ans && metaEl ? Math.round(ans.getBoundingClientRect().top - metaEl.getBoundingClientRect().bottom) : null,
                   line: (barEl.querySelector('.cm-say') || {}).textContent || null } : null,
    heading: (() => { const l = document.querySelector('[data-cm-head]'); return l && !l.hidden ? l.innerText.replace(/\\s+/g, ' ').trim() : null; })(),
    wide: document.scrollingElement.scrollWidth, vw: innerWidth }; }"""

PROBE = r"""
import json, sys
from app import create_app, db
import sqlalchemy as sa
app = create_app()
with app.app_context():
    from social.models import Comment, Person, Post
    from social.posts import drop_post
    from social.accounts import delete_person
    from social.comments import retire
    fk = db.session.execute(sa.text("PRAGMA foreign_keys")).scalar()
    post_pub, handle, one = sys.argv[1], sys.argv[2], sys.argv[3]
    top = db.session.execute(sa.select(Comment).where(Comment.public_id == one)).scalar_one()
    top_id = top.id
    retire([top_id], "deleted")
    db.session.flush()
    left_answers = db.session.execute(sa.select(sa.func.count()).select_from(Comment).where(Comment.parent_id == top_id)).scalar()
    place = list(db.session.execute(sa.select(Comment.person_id, Comment.gone, Comment.words).where(Comment.id == top_id)).first() or [])
    post = db.session.execute(sa.select(Post).where(Post.public_id == post_pub)).scalar_one()
    author = db.session.get(Person, post.person_id)
    drop_post(author.public_id, post)
    db.session.flush()
    left_post = db.session.execute(sa.select(sa.func.count()).select_from(Comment).where(Comment.post_id == post.id)).scalar()
    who = db.session.execute(sa.select(Person).where(Person.handle_key == handle)).scalar_one()
    mine = [r[0] for r in db.session.execute(sa.select(Comment.id).where(Comment.person_id == who.id, Comment.parent_id.is_(None)))]
    delete_person(db.session, who.id)
    db.session.commit()
    left_person = db.session.execute(sa.select(sa.func.count()).select_from(Comment).where(Comment.person_id == who.id)).scalar()
    left_under = db.session.execute(sa.select(sa.func.count()).select_from(Comment).where(Comment.parent_id.in_(mine or [-1]))).scalar()
    places = db.session.execute(sa.select(sa.func.count()).select_from(Comment).where(Comment.id.in_(mine or [-1]), Comment.gone.isnot(None))).scalar()
    print(json.dumps({"fk": fk, "answers": left_answers, "place": place, "post": left_post, "person": left_person,
                      "under": left_under, "places": places}))
"""

# The same for a drawing's comments (section 25): delete_person for the
# drawing's owner, on a copy, the cascade off. With it on, owner_id's ON DELETE
# CASCADE would take them whether or not the code said so.
PROBE_DRAWING = r"""
import json, sys
from app import create_app, db
import sqlalchemy as sa
app = create_app()
with app.app_context():
    from social.models import Comment, Person
    from social.accounts import delete_person
    fk = db.session.execute(sa.text("PRAGMA foreign_keys")).scalar()
    handle, sid = sys.argv[1], sys.argv[2]
    who = db.session.execute(sa.select(Person).where(Person.handle_key == handle)).scalar_one()
    on = lambda: db.session.execute(sa.select(sa.func.count()).select_from(Comment).where(Comment.drawing_id == sid)).scalar()
    before = on()
    delete_person(db.session, who.id)
    db.session.commit()
    owned = db.session.execute(sa.select(sa.func.count()).select_from(Comment).where(Comment.owner_id == who.id)).scalar()
    print(json.dumps({"fk": fk, "before": before, "left": on(), "owned": owned}))
"""


with sync_playwright() as p:
    b = p.chromium.launch()

    # ------------------------------------------------------------------ 1
    if part(1, "the section: how many in a small label and none at none, the box behind the bar's line, signed out readable"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 1, a snail", seed=11)
            pg = theo.pg
            sent = []
            pg.on("request", lambda r: sent.append(r.url) if r.method == "POST" and "/comments" in r.url else None)
            open_post(pg, post)
            empty = pg.evaluate(SECTION)
            folded = pg.evaluate(BOX)
            line = pg.evaluate(SAYLINE)
            soon = pg.evaluate("() => !!document.querySelector('.comments-soon')")
            label = pg.evaluate(LABEL)
            box, err = steps(lambda: (open_box(pg), pg.evaluate(BOX))[1])
            nothing = blank = None
            def nothing_sent():         # a box that cannot be used is this row's red, never a stop
                pg.click("[data-cm-post]", timeout=8000)
                pg.wait_for_timeout(300)
                said_ = pg.evaluate("() => document.querySelector('[data-cm-say]').textContent")
                pg.fill("[data-cm-words]", "   \n  ", timeout=8000)
                pg.click("[data-cm-post]", timeout=8000)
                pg.wait_for_timeout(300)
                again_ = pg.evaluate("() => document.querySelector('[data-cm-say]').textContent")
                pg.keyboard.press("Escape")
                pg.wait_for_function(GONE, timeout=8000)
                return said_, again_

            if box:                     # no box is the first row's red, never a stop
                got_, _ = steps(nothing_sent)
                nothing, blank = got_ or (None, None)
            check("a post nobody has commented on has no heading over nothing (no label, no number, nothing saying Comments),"
                  " and the answer bar's line, \"Say something…\", the box folded away behind it; the line and the row's"
                  " talk cloud offer it and nothing else does; a tap opens it on a phone's sheet, \"Say something to Juno\":"
                  " their face, the words' field (17px,"
                  " focused), \"Say something, or draw it…\", Draw, Flip and Post; no \"Comments open soon\"",
                  empty == {"count": None, "list": []} and label is None and not soon
                  and line is not None and line["name"] == "Say something…" and line["old"] == 0 and line["openers"] == 2
                  and folded is not None and folded["open"] is None
                  and box is not None and box["open"] == "sheet" and box["title"] == "Say something to Juno" and box["face"]
                  and box["focus"] and box["placeholder"] == "Say something, or draw it…" and box["chips"] == ["Draw", "Flip"]
                  and box["post"] == "Post" and box["font"] >= 16,
                  f"section {empty}; label {label!r}; open soon {soon}; line {line and [line['name'], line['old'], line['openers']]};"
                  f" folded {folded and folded['open']}; opened {box}; stopped {err}")
            check("Post with nothing written or drawn (or only spaces) says so and sends nothing",
                  nothing == "Say something or draw something first, then Post." and blank == nothing and not sent,
                  f"said {nothing!r} / {blank!r}; sent {len(sent)}")
            said(theo, post, "Read by somebody signed out")
            nctx, npg = browser_as(b, None)
            open_post(npg, post)
            out = {"section": npg.evaluate(SECTION), "box": npg.evaluate(BOX), "line": npg.evaluate(SAYLINE), "label": npg.evaluate(LABEL)}
            sheet, err2 = steps(lambda: (npg.click(".cm-say", timeout=8000),
                                         npg.wait_for_function(OPEN, arg="commentOutSheet", timeout=8000),
                                         npg.wait_for_timeout(450), npg.evaluate(OUT_SHEET))[-1])
            close_ctx(nctx, npg)
            check("signed out, the comments are readable under their small label (\"1 comment\"), with no box and no Answer;"
                  " the answer bar's line is there all the same, and a tap raises \"Say something?\", its Sign in back to the"
                  " post with the box open; no \"Sign in to answer\"",
                  out["box"] is None and out["section"]["count"] == "1" and out["label"] == "1 comment"
                  and [(c["name"], c["words"], c["answer"]) for c in out["section"]["list"]]
                  == [("Theo Lind", "Read by somebody signed out", False)]
                  and out["line"] is not None and out["line"]["name"] == "Say something…" and sheet and sheet["open"]
                  and sheet["title"] == "Say something?" and sheet["next"] == f"/p/{post}#say" and not sheet["old"],
                  f"{out['section']}; label {out['label']!r}; box {out['box']}; line {out['line'] and out['line']['name']};"
                  f" sheet {sheet}; stopped {err2}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(1, exc)

    # ------------------------------------------------------------------ 2
    if part(2, "commenting: the box sends the words; newest first, the count with it"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 2, a snail for a slow Sunday", seed=21)
            pg = theo.pg
            open_post(pg, post)
            open_box(pg)
            pg.fill("[data-cm-words]", "  That shell spiral   is so good.\n\n\n\nWatching it go round is the best part.  ")
            theo_said = pg.evaluate(POST_AND_WATCH)
            pg.wait_for_function(GONE, timeout=8000)
            pg.wait_for_timeout(300)
            after1 = pg.evaluate(SECTION)
            cleared = pg.evaluate("() => document.querySelector('[data-cm-words]').value")
            row = db("select c.words, c.parent_id, pe.handle, c.post_id from social_comments c join social_people pe"
                     " on pe.id = c.person_id where c.public_id = ?", (theo_said["id"] or "",))
            check("the box sends the words, tidied as a post's (spaces run together, blank lines to one); the comment"
                  " fades in at the top, said \"now\", the count 1, the box gone and emptied; its row names the post and the person",
                  theo_said["id"] and faded(theo_said["ops"]) >= 2 and theo_said["ops"][-1] == 1
                  and row == [("That shell spiral is so good.\n\nWatching it go round is the best part.", None, "theo",
                               post_id(post))]
                  and after1["count"] == "1" and [c["when"] for c in after1["list"]] == ["now"] and cleared == "",
                  f"{theo_said}; row {row}; section {after1}; box {cleared!r}")
            mira_id = said(mira, post, "My cat would never be this patient")
            db_write("update social_comments set created_at = datetime('now', '-40 minutes') where public_id = ?", (mira_id,))
            db_write("update social_comments set created_at = datetime('now', '-2 hours') where public_id = ?",
                     (theo_said["id"] or "",))
            open_post(pg, post)
            open_box(pg)
            pg.fill("[data-cm-words]", "And the colour!")
            third = pg.evaluate(POST_AND_WATCH)
            listed = pg.evaluate(SECTION)
            open_post(pg, post)
            again = pg.evaluate(SECTION)
            check("newest first, on the page and after a reload, each said short (\"now\", \"40m\", \"2h\"), the count"
                  " with them",
                  [(c["name"], c["when"]) for c in listed["list"]] == [("Theo Lind", "now"), ("Mira Okafor", "40m"),
                                                                         ("Theo Lind", "2h")]
                  and listed["count"] == "3" and [c["id"] for c in again["list"]] == [c["id"] for c in listed["list"]]
                  and again["count"] == "3" and third["id"] == listed["list"][0]["id"],
                  f"{[(c['name'], c['when'], c['words'][:20]) for c in listed['list']]}; count {listed['count']};"
                  f" after a reload {[c['id'] for c in again['list']]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(2, exc)

    # ------------------------------------------------------------------ 3
    if part(3, "replies: Reply opens the box for the comment, nothing jumps; a reply counts by its talk cloud"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 3, a snail", seed=31)
            theo_c = said(theo, post, "That shell spiral is so good. Watching it go round is the best part.")
            juno_a = said(juno, post, "Thank you! It took me two tries to get the spiral right.", answer_to=theo_c)
            for k in range(3):
                said(juno, post, f"Section 3, filler {k}: so the page scrolls")
            pg = mira.pg
            open_post(pg, post)
            pg.evaluate("(id) => { const r = document.getElementById('c-' + id).getBoundingClientRect();"
                        " window.scrollBy(0, r.top - innerHeight / 2); }", theo_c)
            pg.wait_for_timeout(300)
            went = pg.evaluate(ANSWER_AND_WATCH, theo_c)
            there = pg.evaluate(BOX)
            rise = glided([f["sheet"] for f in went["frames"]])
            check("Reply on a phone raises the box on Make's sheet for that comment: \"Reply to Theo\", the field saying"
                  " \"Reply to Theo…\" (its label too) and focused, Reply pressed; the comment stays where it is on the screen"
                  " and the sheet glides up (read on every frame)",
                  there["open"] == "sheet" and there["title"] == "Reply to Theo" and there["placeholder"] == "Reply to Theo…"
                  and there["label"] == "Reply to Theo" and went["focus"] and went["pressed"] == "true" and steady(went)
                  and all(abs(f["dy"]) <= 0.5 for f in went["frames"]) and rise["ok"],
                  f"box {there}; the comment {went['now']}px then {glide(went)}; the sheet {rise}; focus {went['focus']}")
            pg.fill("[data-cm-words]", "Same! I watched it three times.")
            mine_w = pg.evaluate(PAST_AND_WATCH, theo_c)
            pg.wait_for_function(GONE, timeout=8000)
            pg.wait_for_timeout(300)
            mine_id = (db("select public_id from social_comments where words = 'Same! I watched it three times.'")
                       or [(None,)])[0][0]
            open_box(pg)
            back = pg.evaluate(BOX)
            pg.keyboard.press("Escape")
            pg.wait_for_function(GONE, timeout=8000)
            # ...and as the server renders them, which the page's own counting cannot show.
            open_post(pg, post)
            again = next((c for c in pg.evaluate(SECTION)["list"] if c["id"] == theo_c), {"more": None})
            pg.goto(BASE + f"/c/{theo_c}")
            ready(pg)
            pg.wait_for_timeout(300)
            on_page = [c["words"] for c in pg.evaluate(SECTION)["list"]]
            want = ["Thank you! It took me two tries to get the spiral right.", "Same! I watched it three times."]
            check("the reply goes under Theo's comment, its tree closed (the tree, two deep): the count by his talk cloud"
                  " says it (2, from 1), glowing, and nothing comes into the list, after a reload the same; on his page the"
                  " replies oldest first, hers after Juno's; the box goes, and the icon opens it as \"Say something, or draw"
                  " it…\" again",
                  mine_w["more"] == ["1", "2"] and mine_w["new"] == 0 and mine_w["glow"]
                  and again["more"] == "2" and on_page == want
                  and back["open"] == "sheet" and back["placeholder"] == "Say something, or draw it…"
                  and back["label"] == "Say something" and back["title"] == "Say something to Juno",
                  f"{mine_w}; after a reload {again.get('more')}; his page {[w[:24] for w in on_page]}; box {back}")
            # A REPLY TO A REPLY: on Theo's comment's page, Juno replies to Mira's.
            jpg = juno.pg
            jpg.goto(BASE + f"/c/{theo_c}")
            ready(jpg)
            jpg.wait_for_timeout(300)
            jpg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", mine_id)
            jpg.wait_for_timeout(200)
            jwent = jpg.evaluate(ANSWER_AND_WATCH, mine_id)
            jbox = jpg.evaluate(BOX)
            jpg.fill("[data-cm-words]", "Three times! Thank you, Mira.")
            jw = jpg.evaluate(PAST_AND_WATCH, mine_id)
            jpg.wait_for_function(GONE, timeout=8000)
            rows = db("select c.public_id, p.public_id, a.public_id from social_comments c"
                      " left join social_comments p on p.id = c.parent_id left join social_comments a on a.id = c.answers_id"
                      " where c.words like 'Three times!%'")
            jpg.goto(BASE + f"/c/{mine_id}")
            ready(jpg)
            jpg.wait_for_timeout(300)
            deeper = [c["words"] for c in jpg.evaluate(SECTION)["list"]]
            check("a reply to a reply (the comment thread, step 1): on Theo's comment's page the box replies to Mira (\"Reply"
                  " to Mira…\"), Mira's reply keeping its place; the new one, her first, continues her conversation"
                  " right under hers (Bluesky's way), her count by the talk cloud saying 1; its row keeps the reply it"
                  " answers, and the comment its conversation hangs under",
                  jbox["title"] == "Reply to Mira" and jbox["placeholder"] == "Reply to Mira…" and steady(jwent)
                  and rows == [(rows[0][0] if rows else None, theo_c, mine_id)]
                  and jw["more"] == [None, "1"] and jw["new"] == 1 and deeper == ["Three times! Thank you, Mira."],
                  f"box {jbox}; rows {rows}; {jw}; on her reply's page {deeper}; the move {jwent['now']}px, then {glide(jwent)}")
            # A desk: Reply opens it under the conversation; Reply again, or Esc, folds it away.
            dctx, dpg = browser_as(b, mira, "desk")
            open_post(dpg, post)

            def toggles():             # a box that never goes is this row's red, never a stop
                answer_box(dpg, theo_c)
                t_in = dpg.evaluate(BOX)
                dpg.click(f"#c-{theo_c} > .cm-main [data-cm-answer]")
                dpg.wait_for_function(GONE, timeout=8000)
                t_out = dpg.evaluate(BOX)
                answer_box(dpg, theo_c)
                dpg.keyboard.press("Escape")
                dpg.wait_for_function(GONE, timeout=8000)
                return t_in, t_out, dpg.evaluate(BOX)

            got_, err = steps(toggles)
            toggled_in, toggled_out, escaped = got_ if err is None else ({}, {}, {})
            check("on a desk, Reply opens the box under the comment (\"Reply to Theo…\"); Reply again folds it away, and so"
                  " does Esc, home under the heading",
                  err is None and toggled_in["open"] == "under" and toggled_in["under"] == theo_c
                  and toggled_in["placeholder"] == "Reply to Theo…"
                  and toggled_out["open"] is None and toggled_out["home"] and escaped["open"] is None and escaped["home"],
                  f"in {toggled_in}; again {toggled_out}; Esc {escaped}; stopped {err}")
            long_c = said(theo, post, "Section 3, a long thread")
            for k in range(7):
                said(juno if k % 2 else mira, post, f"Section 3, answer {k} in a long thread, long enough to take two lines",
                     answer_to=long_c)
            for k in range(8):         # newer ones over it (newest first), so it sits low on the page
                said(juno, post, f"Section 3, newer {k}, so the comment sits low")
            open_post(dpg, post)
            # Its foot at the screen's: the box opens below what the screen shows.
            dpg.evaluate("(id) => { const r = document.getElementById('c-' + id).getBoundingClientRect();"
                         " window.scrollBy(0, r.bottom - innerHeight + 24); }", long_c)
            dpg.wait_for_timeout(300)
            far = dpg.evaluate(ANSWER_AND_WATCH, long_c)
            g = glide(far)
            close_ctx(dctx, dpg)
            check("under a comment at the screen's foot, where the box opens below what the screen shows, the page glides"
                  " down to it (over several frames, none carrying three quarters of the way) and leaves it in view; the"
                  " comment does not jump as the box opens",
                  steady(far) and g["way"] > 60,
                  f"the move {far['now']}px; then {g}; in view {far['seen']}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(3, exc)

    # ------------------------------------------------------------------ 4
    if part(4, "a comment's ⋯: yours, somebody else's on your own post, anybody else's, signed out"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 4, a snail", seed=41)
            theo_c = said(theo, post, "Section 4, Theo's")
            mira_c = said(mira, post, "Section 4, Mira's")
            juno_c = said(juno, post, "Section 4, Juno's own")
            open_post(juno.pg, post)
            on_mine = {"own": menu_of(juno.pg, juno_c), "theo's": menu_of(juno.pg, theo_c)}
            open_post(mira.pg, post)
            elsewhere = {"own": menu_of(mira.pg, mira_c), "theo's": menu_of(mira.pg, theo_c)}
            nctx, npg = browser_as(b, None)
            open_post(npg, post)
            nobody = menu_of(npg, theo_c)
            close_ctx(nctx, npg)
            share = ["Bookmark", "Copy link", "Share…"]
            check("on your own post (the post's own choices, the comment thread): every comment's ⋯ is \"This comment\":"
                  " Bookmark (step 3), Copy link and Share…, then on your own Delete comment, on somebody else's Hide from"
                  " my post (Talking, Nov 28; section 52), then Remove from my post and Report this comment",
                  on_mine == {"own": {"title": "This comment", "acts": share + ["Delete comment"]},
                              "theo's": {"title": "This comment", "acts": share + ["Hide from my post", "Remove from my post",
                                                                                   "Report this comment"]}},
                  f"{on_mine}")
            check("on somebody else's post: your own is Bookmark, Copy link, Share… and Delete comment; anybody else's"
                  " Bookmark, Copy link, Share… and Report this comment; signed out the same (its Bookmark the sheet that"
                  " says how)",
                  elsewhere == {"own": {"title": "This comment", "acts": share + ["Delete comment"]},
                                "theo's": {"title": "This comment", "acts": share + ["Report this comment"]}}
                  and nobody == {"title": "This comment", "acts": share + ["Report this comment"]},
                  f"{elsewhere}; signed out {nobody}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(4, exc)

    # ------------------------------------------------------------------ 5
    if part(5, "delete and remove: a comment with replies keeps its place and theirs stay; one without goes; nobody else can"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 5, a snail", seed=51)
            theo_c = said(theo, post, "Section 5, Theo's, to be deleted")
            under_theo = [said(mira, post, "Section 5, Mira under Theo", answer_to=theo_c),
                          said(juno, post, "Section 5, Juno under Theo", answer_to=theo_c)]
            mira_c = said(mira, post, "Section 5, Mira's, to be removed")
            under_mira = said(theo, post, "Section 5, Theo under Mira", answer_to=mira_c)
            keep_c = said(mira, post, "Section 5, Mira's, kept")
            lone = said(theo, post, "Section 5, an answer alone", answer_to=keep_c)
            tpg = theo.pg
            open_post(tpg, post)
            t_del = tpg.evaluate(DELETE_AND_WATCH, [theo_c, "delete"])
            place = db("select words, person_id, gone, skribl_id from social_comments where public_id = ?", (theo_c,))
            kept = sorted(r[0] for r in db("select public_id from social_comments where public_id in (?, ?)", tuple(under_theo)))
            hs = glided(t_del["hs"])
            check("Delete comment on your own comment with replies under it (the owner's yes, Nov 17, \"the place stays\"):"
                  " it fades and keeps its place, \"This comment was deleted\", nobody's, its words gone, and the replies"
                  " under it (anybody's) stay, the 2 under it with them (a tap on the place opens them); its room glides to"
                  " the place's line (read on every frame); the count drops by it alone",
                  t_del["place"] and t_del["words"] == "This comment was deleted" and t_del["more"] == "2"
                  and place == [("", None, "deleted", None)] and kept == sorted(under_theo)
                  and faded(t_del["ops"]) >= 2 and hs["ok"] and hs["way"] < 0 and t_del["count"] == "6",
                  f"{ {k: t_del[k] for k in ('place', 'words', 'more', 'count')} }; the row {place}; kept {kept};"
                  f" faded {faded(t_del['ops'])}; its room {hs}")
            jpg = juno.pg
            open_post(jpg, post)
            j_rm = jpg.evaluate(DELETE_AND_WATCH, [mira_c, "remove"])
            rm_place = db("select person_id, gone from social_comments where public_id = ?", (mira_c,))
            rm_kept = db("select public_id from social_comments where public_id = ?", (under_mira,))
            check("on your own post, Remove from my post does the same with somebody else's comment: its place says"
                  " \"This comment was removed\", and the reply under it stays (1 under it)",
                  j_rm["place"] and j_rm["words"] == "This comment was removed" and rm_place == [(None, "removed")]
                  and rm_kept == [(under_mira,)] and j_rm["count"] == "5" and j_rm["more"] == "1",
                  f"{ {k: j_rm[k] for k in ('place', 'words', 'more', 'count')} }; the row {rm_place}; kept {rm_kept}")
            tc = theo.client()
            tc.get(f"/p/{post}")
            other = tc.post_json(f"/c/{keep_c}/delete", {})
            alone = tc.post_json(f"/c/{lone}/delete", {})
            left = db("select public_id from social_comments where public_id in (?, ?)", (keep_c, lone))
            check("nobody else can (somebody else's comment on somebody else's post is gone to them, 404); a reply with"
                  " nothing under it goes, wholly, the comment it was under staying",
                  other[0] == 404 and alone[0] == 200 and alone[1].get("place") is False and left == [(keep_c,)],
                  f"other {other}; alone {alone}; left {left}")
            # A PLACE WITH NOTHING LEFT UNDER IT GOES: the replies under Theo's place deleted, one, then the last.
            mc, jc2 = mira.client(), juno.client()
            mc.get(f"/p/{post}")
            jc2.get(f"/p/{post}")
            first = mc.post_json(f"/c/{under_theo[0]}/delete", {})
            still_there = db("select gone from social_comments where public_id = ?", (theo_c,))
            last = jc2.post_json(f"/c/{under_theo[1]}/delete", {})
            after_last = db("select 1 from social_comments where public_id = ?", (theo_c,))
            check("a place stays while anything hangs under it, and goes with the last reply under it, which says so",
                  first[0] == 200 and still_there == [("deleted",)] and first[1].get("dropped") == []
                  and last[0] == 200 and last[1].get("dropped") == [theo_c] and after_last == [],
                  f"first {first}; the place then {still_there}; the last {last}; after {after_last}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(5, exc)

    # ------------------------------------------------------------------ 6
    if part(6, "who may comment: the token, signed in, not taken down, no block; the words; the limit"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            kai = someone(b, "kai", "Kai Ferro")
            lou = someone(b, "lou", "Lou Amari")
            post = make_post(juno, "Section 6, a snail", seed=61)
            theo_c = said(theo, post, "Section 6, Theo's")
            c = theo.client()
            c.get(f"/p/{post}")
            nc = Client()
            nc.get(f"/p/{post}")
            path = f"/p/{post}/comments"
            ans = {
                "no token": c.post_json(path, {"words": "hi"}, token=False)[0],
                "another site": Client(cookies=theo.ctx.cookies(BASE), xff=theo.xff, origin="https://elsewhere.example")
                .post_json(path, {"words": "hi"}, token=c.token)[0],
                "signed out": nc.post_json(path, {"words": "hi"})[0],
                "too long": c.post_json(path, {"words": "x" * 501})[1],
                "a hidden character": c.post_json(path, {"words": "hello‮world"})[1],
                "no words": c.post_json(path, {"words": " \n "})[1],
                "not words": c.post_json(path, {"words": ["hi"]})[1],
                "a post not there": c.post_json("/p/nothinghere/comments", {"words": "hi"})[0],
                "an answer to nothing": c.post_json(path, {"words": "hi", "answer_to": "nothinghere"})[0],
            }
            n = db("select count(*) from social_comments where post_id = ?", (post_id(post),))[0][0]
            check("a comment is refused kindly without the page's token or from another site (403), signed out (401),"
                  " with too many words, a hidden character, no words or not words (400, each its own), on a post or"
                  " under a comment not there (404); nothing is written",
                  ans == {"no token": 403, "another site": 403, "signed out": 401, "too long": {"error": "words_long"},
                          "a hidden character": {"error": "words_chars"}, "no words": {"error": "empty"},
                          "not words": {"error": "empty"}, "a post not there": 404, "an answer to nothing": 404}
                  and n == 1, f"{ans}; rows {n}")
            kc = kai.client()
            kc.get("/")
            kc.post_json("/@juno/block", {})          # Kai blocks the post's author
            lc = lou.client()
            lc.get(f"/p/{post}")
            tc2 = theo.client()
            tc2.get("/")
            tc2.post_json("/@lou/block", {})          # Theo blocks Lou: Lou may not answer Theo
            juc = juno.client()
            juc.get("/")
            blocked = {"kai, who blocked the author": kc.post_json(path, {"words": "hi"}),
                       "lou, answering theo who blocked lou": lc.post_json(path, {"words": "hi", "answer_to": theo_c})}
            lou_top = lc.post_json(path, {"words": "Section 6, Lou's, on the post itself"})
            juc.post_json("/@kai/unblock", {})
            kc.post_json("/@juno/unblock", {})
            jc = juno.client()
            jc.get("/")
            jc.post_json("/@lou/block", {})           # the author blocks Lou: Lou may say nothing there
            lc2 = lou.client()
            lc2.get("/")
            by_author = lc2.post_json(path, {"words": "hi"})
            lou_page = status(lou.pg, f"/p/{post}")
            check("no block either way with the post's author (gone to them, 404, as its page is), nor, answering, with the"
                  " comment's author (404); with neither, a comment on the post itself is taken",
                  blocked["kai, who blocked the author"] == (404, {"error": "gone"})
                  and blocked["lou, answering theo who blocked lou"] == (404, {"error": "gone"})
                  and lou_top[0] == 200 and by_author == (404, {"error": "gone"}) and lou_page == 404,
                  f"{blocked}; lou on the post {lou_top[0]}; after the author blocks lou {by_author}, its page {lou_page}")
            zed = someone(b, "zed", "Zed Okoro")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'zed'")
            zc = zed.client()
            zc.get(f"/p/{post}")
            down = zc.post_json(path, {"words": "hi"})
            zpg = zed.pg
            open_post(zpg, post)
            zbox = zpg.evaluate(BOX)
            zword = zpg.evaluate("() => (document.querySelector('[data-word=c_taken_down]') || {}).textContent")
            check("somebody taken down shares nothing new: refused kindly, in its own words, and no box is shown to them",
                  down == (403, {"error": "taken_down"}) and zbox is None
                  and zword == "Your account was taken down, so nothing new can be shared from it.",
                  f"{down}; box {zbox}; words {zword!r}")
            ivy = someone(b, "ivy", "Ivy Novak")
            ic = ivy.client()
            ic.get(f"/p/{post}")
            got = [ic.post_json(path, {"words": f"Section 6, flood {k}"})[0] for k in range(61)]
            check("comments are limited per person (60 an hour): the 61st is refused kindly (429), the 60 before it taken",
                  got[:60] == [200] * 60 and got[60] == 429, f"{got.count(200)} taken, then {got[60:]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(6, exc)

    # ------------------------------------------------------------------ 7
    if part(7, "hidden: a block either way, or a person taken down, neither shown nor counted"):
        try:
            ada = someone(b, "ada", "Ada Quist")
            ben = someone(b, "ben", "Ben Reyes")
            cyd = someone(b, "cyd", "Cyd Mbeki")
            dee = someone(b, "dee", "Dee Varga")
            post = make_post(ada, "Section 7, a post", seed=71)
            ben_c = said(ben, post, "Section 7, Ben's")
            cyd_c = said(cyd, post, "Section 7, Cyd's")
            ben_under_cyd = said(ben, post, "Section 7, Ben under Cyd", answer_to=cyd_c)
            cyd_under_ben = said(cyd, post, "Section 7, Cyd under Ben", answer_to=ben_c)

            def seen_by(who):
                open_post(who.pg, post)
                sec = who.pg.evaluate(SECTION)
                shown = [c["words"] for c in sec["list"]]
                for c in sec["list"]:          # each one's replies, on its own page (one level, everywhere)
                    if c["more"]:
                        who.pg.goto(BASE + f"/c/{c['id']}")
                        ready(who.pg)
                        who.pg.wait_for_timeout(200)
                        shown += [a["words"] for a in who.pg.evaluate(SECTION)["list"]]
                who.pg.goto(BASE + "/")
                who.pg.wait_for_timeout(500)
                card = who.pg.evaluate("(id) => { const c = document.querySelector('.post-card[data-post=\"' + id + '\"] .post-count');"
                                       " return c ? c.getAttribute('aria-label') : null; }", post)
                return {"count": sec["count"], "card": card, "shown": sorted(shown)}

            before = seen_by(dee)
            dc = dee.client()
            dc.get("/")
            dc.post_json("/@cyd/block", {})
            dee_blocked = seen_by(dee)
            cyd_sees = seen_by(cyd)
            dc.post_json("/@cyd/unblock", {})
            cc = cyd.client()
            cc.get("/")
            cc.post_json("/@dee/block", {})
            dee_by_cyd = seen_by(dee)
            cc.post_json("/@dee/unblock", {})
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'cyd'")
            ben_after = seen_by(ben)
            cyd_own = seen_by(cyd)
            db_write("update social_people set taken_down_at = null where handle_key = 'cyd'")
            all4 = sorted(["Section 7, Ben's", "Section 7, Cyd's", "Section 7, Ben under Cyd", "Section 7, Cyd under Ben"])
            without_cyd = ["Section 7, Ben's"]
            check("a block, either way, hides the other's comments and every answer under them: neither shown nor counted,"
                  " on the post's page and on Home's card (the one who blocked, and the one blocked, alike)",
                  before == {"count": "4", "card": "4 comments", "shown": all4}
                  and dee_blocked == {"count": "1", "card": "1 comment", "shown": without_cyd}
                  and dee_by_cyd == dee_blocked and cyd_sees["count"] == "4",
                  f"before {before}; dee blocked cyd {dee_blocked}; cyd blocked dee {dee_by_cyd}; cyd {cyd_sees['count']}")
            check("a person taken down: their comments, and the answers under them, neither shown nor counted for anybody"
                  " else; they still see their own",
                  ben_after == {"count": "1", "card": "1 comment", "shown": without_cyd} and cyd_own["count"] == "4",
                  f"ben {ben_after}; cyd {cyd_own}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(7, exc)

    # ------------------------------------------------------------------ 8
    if part(8, "reported, and taken down: Report this comment, Your Reports' card, the note"):
        try:
            juno = admin(b)
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            kim = someone(b, "kim", "Kim Ito")
            db_write("update social_reports set state = 'kept' where state = 'open'")
            db_write("update skribl_reports set state = 'closed' where state = 'open'")
            post = make_post(mira, "Section 8, Mira's post", seed=81)
            theo_c = said(theo, post, "Section 8, a mean thing\nand a second line")
            kept_c = said(theo, post, "Section 8, kept")
            pg = kim.pg
            open_post(pg, post)
            pg.click(f"#c-{theo_c} > .cm-main [data-cm-menu]")
            pg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
            pg.click("#commentSheet [data-cm-act=report]")
            pg.wait_for_function(OPEN, arg="commentReportSheet", timeout=10000)
            title = pg.evaluate("() => document.getElementById('commentReportTitle').textContent")
            reasons = pg.evaluate(REASONS, "#commentReportSheet")
            # Nothing is picked for them (the Bluesky diagnostic, Nov 28).
            cm_picked = pg.evaluate("() => !!document.querySelector('#commentReportSheet input[name=reason]:checked')")
            pg.click("#commentReportSheet [data-cm-report-send]")
            pg.wait_for_timeout(500)
            cm_unpicked = pg.evaluate("() => document.querySelector('#commentReportSheet [data-cm-report-say]').textContent")
            cm_unpicked_rows = len(db("select id from social_reports where target = ?", (theo_c,)))
            pg.check("#commentReportSheet input[value=abuse]")
            pg.fill("#commentReportNote", "Not kind")
            pg.evaluate("() => document.querySelector('#commentReportSheet [data-cm-report-send]').click()")   # see verify_socialsafety 1
            pg.wait_for_function("() => { const t = (document.querySelector('#commentReportSheet [data-cm-report-say]') || {}).textContent || '';"
                                 " return t.length > 12 && t !== 'Pick a reason first.' && t !== 'Sending…'; }", timeout=10000)
            thanks = pg.evaluate("() => document.querySelector('#commentReportSheet [data-cm-report-say]').textContent")
            tid, _ = pid_of("theo")
            kid, _ = pid_of("kim")
            rows = db("select kind, target, about_id, reason, note, reporter_id, state from social_reports where target = ?", (theo_c,))
            kc = kim.client()
            kc.get(f"/p/{post}")
            kc.post_json("/report", {"kind": "comment", "target": kept_c, "reason": "spam"})
            tc = theo.client()
            tc.get(f"/p/{post}")
            own = tc.post_json("/report", {"kind": "comment", "target": theo_c, "reason": "spam"})[0]
            check("Report this comment rises as its sheet with a post's reasons, in order, into the site's own queue"
                  " (kind comment, the comment, whose it is, the reason, the note, who sent it), and says thanks; your own"
                  " is not yours to report (404); none picked for them, an empty Send says \"Pick a reason first.\" and files nothing",
                  title == "Report this comment" and reasons == POST_REASONS and thanks == THANKS
                  and not cm_picked and cm_unpicked == "Pick a reason first." and cm_unpicked_rows == 0
                  and rows == [("comment", theo_c, tid, "abuse", "Not kind", kid, "open")] and own == 404,
                  f"title {title!r}; reasons {reasons}; said {thanks!r}; rows {rows}; own {own}")
            apg = juno.pg
            apg.goto(BASE + "/reports")
            apg.wait_for_timeout(700)
            card = apg.evaluate("""(t) => { const c = document.querySelector('[data-rep][data-target="' + t + '"]'); if (!c) return null;
              const a = c.querySelector('.rep-open'); return { kind: c.dataset.kind, who: c.querySelector('.rep-who').innerText,
              words: [...c.querySelectorAll('.rep-words')].map(e => e.textContent), face: !!c.querySelector('.rep-face .face-ring'),
              why: [...c.querySelectorAll('.rep-why')].map(e => e.textContent),
              link: a ? new URL(a.href).pathname + new URL(a.href).hash : null }; }""", theo_c)
            check("Your Reports shows a comment's card: whose it is (\"Theo Lind @theo · a comment\"), its face, its words,"
                  " the reason, and a link to it on its post's page",
                  card == {"kind": "comment", "who": "Theo Lind @theo · a comment", "words": ["“Section 8, a mean thing”"],
                           "face": True, "why": ["Abusive or hateful"], "link": f"/p/{post}#c-{theo_c}"},
                  f"{card}")
            with apg.expect_navigation(timeout=15000):
                apg.click(f"[data-rep][data-target='{theo_c}'] form[action$=down] button")
            down_note = apg.evaluate("() => (document.querySelector('.note') || {}).textContent")
            with apg.expect_navigation(timeout=15000):
                apg.click(f"[data-rep][data-target='{kept_c}'] form[action$=keep] button")
            states = dict(db("select target, state from social_reports where target in (?, ?)", (theo_c, kept_c)))
            open_post(mira.pg, post)
            others = mira.pg.evaluate(SECTION)
            open_post(theo.pg, post)
            his = theo.pg.evaluate(SECTION)
            kept = db("select taken_down_at is not null from social_comments where public_id = ?", (kept_c,))
            mine = next((c for c in his["list"] if c["id"] == theo_c), {})
            check("Take it down hides the comment from everybody else at once (neither shown nor counted), keeps it, and"
                  " closes its reports; its author sees it with the note; Keep it closes the other and hides nothing",
                  down_note and down_note.startswith("Taken down.") and states == {theo_c: "taken_down", kept_c: "kept"}
                  and [c["id"] for c in others["list"]] == [kept_c] and others["count"] == "1"
                  and mine.get("down") == NOTE and his["count"] == "2" and kept == [(0,)]
                  and db("select count(*) from social_comments where public_id = ?", (theo_c,))[0][0] == 1,
                  f"note {down_note!r}; states {states}; mira sees {[c['id'] for c in others['list']]} ({others['count']});"
                  f" theo's own {mine.get('down')!r} ({his['count']})")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(8, exc)

    # ------------------------------------------------------------------ 9
    if part(9, "deleting a post or an account takes its comments, in code"):
        try:
            nia = someone(b, "nia", "Nia Holm")
            oz = someone(b, "ozan", "Oz Brandt")
            pia = someone(b, "pia", "Pia Laine")
            post = make_post(nia, "Section 9, Nia's post", seed=91)
            said(oz, post, "Section 9, Oz on Nia's")
            on_nia = said(pia, post, "Section 9, Pia on Nia's")
            said(oz, post, "Section 9, Oz under Pia", answer_to=on_nia)
            nc = nia.client()
            nc.get(f"/p/{post}")
            gone = nc.post_json(f"/p/{post}/delete", {})
            left_post = db("select count(*) from social_comments where words like 'Section 9, % on Nia''s' or words = 'Section 9, Oz under Pia'")[0][0]
            other = make_post(oz, "Section 9, Oz's post", seed=92)
            pia_top = said(pia, other, "Section 9, Pia on Oz's")
            oz_under_pia = said(oz, other, "Section 9, Oz under Pia's", answer_to=pia_top)
            pia_under_oz_top = said(pia, other, "Section 9, Pia under Oz's", answer_to=said(oz, other, "Section 9, Oz's own"))
            pia_post = make_post(pia, "Section 9, Pia's post", seed=93)
            oz_on_pia = said(oz, pia_post, "Section 9, Oz on Pia's")
            ppg = pia.pg
            ppg.goto(BASE + "/you/delete")
            ppg.wait_for_timeout(400)
            ppg.fill("input[name=confirm]", "pia")
            with ppg.expect_navigation(timeout=15000):
                ppg.click("form button[type=submit].btn-danger, form button[type=submit]")
            pia_id = pid_of("pia")[0]
            left = {"pia's": db("select count(*) from social_comments where words like 'Section 9, Pia%'")[0][0],
                    "under hers": db("select count(*) from social_comments where public_id = ?", (oz_under_pia or "",))[0][0],
                    "on her post": db("select count(*) from social_comments where public_id = ?", (oz_on_pia or "",))[0][0],
                    "oz's own": db("select count(*) from social_comments where words = 'Section 9, Oz''s own'")[0][0]}
            pia_place = db("select person_id, gone from social_comments where public_id = ?", (pia_top or "",))
            check("through the site: deleting a post takes every comment and reply on it; deleting an account takes the"
                  " person's words everywhere and every comment on their posts; one of theirs with somebody else's reply"
                  " under it keeps its place, nobody's, and that reply stays (the place stays)",
                  gone[0] == 200 and left_post == 0 and pia_id is None and pia_under_oz_top
                  and left == {"pia's": 0, "under hers": 1, "on her post": 0, "oz's own": 1}
                  and pia_place == [(None, "deleted")],
                  f"post delete {gone[0]}, comments left {left_post}; account gone {pia_id is None}; left {left};"
                  f" her comment {pia_place}")
            # IN CODE, NOT BY THE CASCADE: the demo's SQLite enforces the schema's
            # ON DELETE CASCADE (Skribl's pragma hook), so the rows above would go
            # either way. A copy of the database, the two deletions run on it with
            # the cascade off: what goes then, the code took.
            qua = someone(b, "qua", "Qua Imre")
            rho = someone(b, "rho", "Rho Ngata")
            qpost = make_post(qua, "Section 9, Qua's post", seed=94)
            said(rho, qpost, "Section 9, Rho on Qua's")
            said(qua, qpost, "Section 9, Qua under Rho", answer_to=said(rho, qpost, "Section 9, Rho again"))
            rpost = make_post(qua, "Section 9, Qua's second", seed=95)
            rho_top = said(rho, rpost, "Section 9, Rho's, to go with her")
            said(qua, rpost, "Section 9, Qua under Rho's", answer_to=rho_top)
            one = said(qua, rpost, "Section 9, Qua's, deleted with its answers")
            said(rho, rpost, "Section 9, Rho under Qua's", answer_to=one)
            said(qua, rpost, "Section 9, Qua under her own", answer_to=one)
            copy = os.path.join(TMP, "probe.db")
            src = OWN.connect()
            dst = sqlite3.connect(copy)
            src.backup(dst)
            src.close()
            dst.close()
            probe = subprocess.run([sys.executable, "-c", PROBE, qpost, "rho", one], cwd=ROOT, capture_output=True, text=True,
                                   timeout=180, env=dict(ENV, DATABASE_URL=f"sqlite:///{copy}", SKRIBL_SQLITE_FOREIGN_KEYS="0"))
            try:
                out = json.loads(probe.stdout.strip().splitlines()[-1])
            except Exception:  # noqa: BLE001
                out = {"err": (probe.stderr or probe.stdout)[-400:]}
            check("in code, not by the database's cascade: with SQLite's foreign keys off (SKRIBL_SQLITE_FOREIGN_KEYS=0),"
                  " a comment deleted with replies under it keeps its place (nobody's, its words gone) and they stay;"
                  " drop_post leaves no comment on the post; delete_person leaves nothing of the person's, a comment of"
                  " theirs with somebody else's reply under it its place, that reply kept",
                  out == {"fk": 0, "answers": 2, "place": [None, "deleted", ""], "post": 0, "person": 0, "under": 1,
                          "places": 1}, f"{out}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(9, exc)

    # ------------------------------------------------------------------ 10
    if part(10, "Load more: twenty comments a page, the next in place, none twice"):
        try:
            juno = someone(b, "juno", "Juno Park")
            sam = someone(b, "sam", "Sam Okafor")
            post = make_post(juno, "Section 10, a busy post", seed=101)
            made = [said(sam, post, f"Section 10, comment {k:02d}") for k in range(23)]
            pg = sam.pg
            open_post(pg, post)
            first = [c["id"] for c in pg.evaluate(SECTION)["list"]]
            btn = pg.evaluate("() => { const b = document.querySelector('[data-cm-next]'); return b && !b.hidden ? b.textContent : null; }")
            cur0 = pg.evaluate("() => document.querySelector('[data-cm-next]').getAttribute('data-cm-next')") or ""
            # The cursor says which part it carries on (the artist's conversations first: comments._parts; Sam's own
            # are everybody else's, "e"), then where, as a page's cursor does: a time and the last one's address.
            part0, _, raw0 = cur0.partition(".")
            try:
                named = base64.urlsafe_b64decode(raw0 + "=" * (-len(raw0) % 4)).decode().split(".", 1)
            except Exception:  # noqa: BLE001
                named = None
            named = named if part0 == "e" else None
            if btn:                     # no Load more is the row's red, never a stop
                pg.click("[data-cm-next]")
                pg.wait_for_function("() => document.querySelectorAll('[data-cm-list] > .cm').length > 20", timeout=10000)
                pg.wait_for_timeout(300)
            allc = [c["id"] for c in pg.evaluate(SECTION)["list"]]
            gone = pg.evaluate("() => document.querySelector('[data-cm-next]').hidden")
            cursor = pg.evaluate("() => document.querySelector('[data-cm-next]').getAttribute('data-cm-next')")
            check("twenty comments a page, newest first; Load more brings the rest in place, in order, none twice and none"
                  " missed, then goes; its cursor names no internal id",
                  first == list(reversed(made))[:20] and btn == "Load more" and allc == list(reversed(made)) and gone
                  and len(set(allc)) == 23 and cursor == "" and named is not None and named[1] == first[-1]
                  and named[0].isdigit(),
                  f"first page {len(first)}; button {btn!r}; after {len(allc)} ({len(set(allc))} different); hidden {gone};"
                  f" the cursor says {named}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(10, exc)

    # ------------------------------------------------------------------ 11
    if part(11, "Home's card: how many comments, first in its row, a way to them"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 11, counted", seed=111)
            bare = make_post(juno, "Section 11, nothing yet", seed=112)
            one = said(theo, post, "Section 11, one")
            said(theo, post, "Section 11, two", answer_to=one)
            said(juno, post, "Section 11, three")
            pg = theo.pg
            pg.goto(BASE + "/")
            pg.wait_for_timeout(600)
            CARD = """(id) => { const c = document.querySelector('.post-card[data-post="' + id + '"]'); if (!c) return null;
              const n = c.querySelector('.post-count'), row = c.querySelector('.post-row'), pl = n && n.nextElementSibling;
              if (!n || !pl) return { none: true };
              const r = n.getBoundingClientRect(), p = pl.getBoundingClientRect();
              return { label: n.getAttribute('aria-label'), text: n.textContent.trim(), icon: !!n.querySelector('svg'),
                       href: new URL(n.href).pathname + new URL(n.href).hash, first: row.firstElementChild === n,
                       next: pl.classList.contains('rp-btn'), beside: Math.round(p.left - r.right),
                       middle: Math.abs((r.top + r.height / 2) - (p.top + p.height / 2)) < 1, w: r.width, h: r.height }; }"""
            got = pg.evaluate(CARD, post)
            none = pg.evaluate(CARD, bare) or {}
            # EVEN AT NONE (the owner's yes, Nov 12: "the 💬 shows even at zero"):
            # the icon alone, named Comment, the same way in, where the number goes.
            # (Since the reposts mock, Nov 14, the repost comes next, where the heart was.)
            check("Home's card says how many comments first in the row under the drawing (the comment icon and the"
                  " number, \"3 comments\"), 6px or more before the repost (the row spread across its column since"
                  " Bluesky's columns, Nov 28) and on its middle, a way to the post with its answer box"
                  " open (#say: the cloud answers, the owner's yes, Nov 21; it went to the comments), 44px; a post with"
                  " none shows the icon alone, no number, named \"Comment\", the same way in at the same place",
                  got is not None and got.get("label") == "3 comments" and got.get("text") == "3" and got.get("icon")
                  and got.get("first") and got.get("next")
                  and got.get("href") == f"/p/{post}#say" and got.get("beside", 0) >= 6
                  and got.get("middle") and got.get("w", 0) >= 44 and got.get("h", 0) >= 44
                  and none.get("label") == "Comment" and none.get("text") == "" and none.get("icon")
                  and none.get("href") == f"/p/{bare}#say" and none.get("beside", 0) >= 6
                  and none.get("middle") and none.get("w", 0) >= 44 and none.get("h", 0) >= 44,
                  f"{got}; with none {none}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(11, exc)

    # ------------------------------------------------------------------ 12
    if part(12, "on a desk: the answer bar under the time-and-plays line, the comments under it, beside the drawing"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 12, a snail", seed=121)
            cid = said(theo, post, "Section 12, beside the drawing")
            dctx, dpg = browser_as(b, juno, "desk", "light")
            open_post(dpg, post)
            # WHAT IS RIGHT ABOVE THEM: the answer bar, 18px under the time-and-plays
            # line (the Calm Post Page, Nov 20), and where the post has draw-backs
            # their strip between the two. Her own drawing with nothing drawn back
            # has no strip (until Nov 20 its line stood from the start, "No
            # draw-backs yet": a heading over nothing).
            WHERE = """() => { const r = s => document.querySelector(s).getBoundingClientRect();
              const art = r('.post-art'), meta = r('.post-page > .post-meta'), ans = r('.post-page > .ans'), sec = r('#comments');
              const boxEl = document.querySelector('[data-cm-box]'), box = boxEl ? boxEl.getBoundingClientRect() : null, line = r('.cm-say');
              return { strip: !!document.querySelector('.post-page > .db-strip'), right: Math.round(sec.left - art.right),
                       bar: Math.round(ans.top - meta.bottom), under: Math.round(sec.top - ans.bottom),
                       left: Math.round(sec.left - meta.left), width: Math.round(sec.width), box: box ? Math.round(box.width) : null,
                       boxTop: box ? Math.round(box.top - ans.top) : null, line: Math.round(line.left - sec.left),
                       onscreen: line.bottom < innerHeight }; }"""
            where = dpg.evaluate(WHERE)
            _, err = steps(lambda: open_box(dpg))
            opened = dpg.evaluate(WHERE)
            octx, opg = browser_as(b, None, "desk", "light")
            open_post(opg, post)
            out12 = opg.evaluate(WHERE)
            close_ctx(octx, opg)
            # TYPING TO THE LAST HUNDRED (the counter, "5 left"), in the box and in
            # an answer's: the box keeps to its column (main's run after #883 read it
            # 350 in a 340 column in GitHub's wider font, and here the counter pushed
            # it to 360), Post stays where it was, and the counter reads on its own
            # line under Post, at its right edge.
            before = dpg.evaluate(POST_AT)
            named = dpg.locator("[data-cm-box]").get_by_role("button", name="Post", exact=True).count()
            spread = dpg.evaluate(TOO_WIDE)
            dpg.fill("#cmWords", "word " * 99)
            dpg.wait_for_timeout(200)
            near = dpg.evaluate(NEAR_LIMIT)
            _, err2 = steps(lambda: answer_box(dpg, cid))
            dpg.fill("#cmWords", "word " * 99)
            dpg.wait_for_timeout(200)
            answering = dpg.evaluate(NEAR_LIMIT)
            close_ctx(dctx, dpg)
            check("on a desk the answer bar sits beside the drawing, 18px under the time-and-plays line, its line starting"
                  " where the column does and within reach, and the comments 30px under it in the same column, the faint pen"
                  " line between (the owner, Dec 3: \"yes, build it A, faint like B\"; her own drawing with nothing drawn"
                  " back has no strip between them; signed out the same); the box opens in the bar's own place, as wide as"
                  " the column, the comments still 30px under it",
                  where["strip"] is False and where["right"] >= 24 and where["bar"] == 18 and where["under"] == 30 and where["left"] == 0
                  and where["width"] >= 300 and where["line"] == 0 and where["onscreen"] and err is None
                  and opened["box"] == opened["width"] and opened["boxTop"] == 0 and opened["under"] == 30
                  and {k: out12[k] for k in ("strip", "bar", "under", "left", "line")} == {"strip": False, "bar": 18, "under": 30, "left": 0, "line": 0},
                  f"{where}; opened {opened}; signed out {out12}; stopped {err}")
            check("the box keeps to its column whatever is in it (a wider font, larger words, something far too wide):"
                  " Post at its right edge, nothing past it, no gap under Post, and as wide saying \"Posting…\" (named"
                  " Post all the same); typing to the last hundred characters,"
                  " the counter (\"5 left\") reads on its own line under Post, at its right edge, and Post stays where"
                  " it was; the same in an answer's box",
                  abs(before["edge"]) <= 1 and abs(before["foot"]) <= 1
                  and before["posting"] == "Posting…" and before["held"] and before["sides"] == "12px 12px" and named == 1
                  and spread["box"] == spread["col"] and spread["chipsIn"] and abs(spread["edge"]) <= 1
                  and spread["withWide"] == spread["col"]
                  and near["text"] == "5 left" and near["painted"] and near["box"] == near["holder"]
                  and near["right"] <= near["holderRight"] and near["x"] == before["x"] and near["dy"] == before["dy"]
                  and near["under"] >= 0 and abs(near["edge"]) <= 1
                  and err2 is None and answering["text"] == "5 left" and answering["painted"]
                  and answering["box"] <= answering["holder"] and answering["right"] <= answering["holderRight"]
                  and answering["under"] >= 0 and abs(answering["edge"]) <= 1,
                  f"before {before}; named Post {named}; too wide {spread}; near {near}; answering {answering};"
                  f" stopped {err2}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(12, exc)

    # ------------------------------------------------------------------ 13
    if part(13, "the new screens: words at 4.5:1, targets 44px, text fields 16px; phone and desk, light and dark"):
        try:
            juno = admin(b)
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 13, a snail", seed=131)
            t13 = said(theo, post, "That shell spiral is so good.")
            said(juno, post, "Thank you!", answer_to=t13)
            m13 = said(mira, post, "My cat would never be this patient")
            down13 = said(mira, post, "Section 13, taken down")
            db_write("update social_comments set taken_down_at = datetime('now') where public_id = ?", (down13,))
            kc = mira.client()
            kc.get(f"/p/{post}")
            kc.post_json("/report", {"kind": "comment", "target": t13, "reason": "spam"})
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, mira, screen=screen, scheme=scheme)
                    open_post(cpg, post)
                    cpg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'start' })")
                    cpg.wait_for_timeout(300)
                    seen[(screen, scheme, "comments")] = cpg.evaluate(READ, "#comments")
                    # The answer bar: on a phone it stands at the foot wherever the
                    # page is; on a desk it is in the column, under the date.
                    cpg.evaluate("() => document.querySelector('.post-page > .post-meta').scrollIntoView({ block: 'center' })")
                    cpg.wait_for_timeout(300)
                    seen[(screen, scheme, "the bar")] = cpg.evaluate(READ, ".ans-bar")
                    cpg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", m13)
                    answer_box(cpg, t13)
                    seen[(screen, scheme, "answering")] = cpg.evaluate(READ, "#comments, #commentBoxSheet")
                    cpg.keyboard.press("Escape")
                    cpg.wait_for_function(GONE, timeout=8000)
                    cpg.wait_for_timeout(200)
                    cpg.click(f"#c-{t13} > .cm-main [data-cm-menu]")
                    cpg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
                    cpg.wait_for_timeout(450)
                    seen[(screen, scheme, "⋯")] = cpg.evaluate(READ, "#commentSheet")
                    cpg.click("#commentSheet [data-cm-act=report]")
                    cpg.wait_for_function(OPEN, arg="commentReportSheet", timeout=10000)
                    cpg.wait_for_timeout(450)
                    seen[(screen, scheme, "report")] = cpg.evaluate(READ, "#commentReportSheet")
                    cpg.goto(BASE + "/")
                    cpg.wait_for_timeout(600)
                    cpg.evaluate("(id) => { const c = document.querySelector('.post-card[data-post=\"' + id + '\"] .post-row');"
                                 " c && c.scrollIntoView({ block: 'center' }); }", post)
                    cpg.wait_for_timeout(300)
                    seen[(screen, scheme, "home's card")] = cpg.evaluate(READ, f".post-card[data-post='{post}'] .post-row")
                    close_ctx(cctx, cpg)
                    nctx, npg = browser_as(b, None, screen=screen, scheme=scheme)
                    open_post(npg, post)
                    npg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'start' })")
                    npg.wait_for_timeout(300)
                    seen[(screen, scheme, "signed out")] = npg.evaluate(READ, "#comments")
                    npg.evaluate("() => document.querySelector('.post-page > .post-meta').scrollIntoView({ block: 'center' })")
                    npg.wait_for_timeout(300)
                    seen[(screen, scheme, "the bar, signed out")] = npg.evaluate(READ, ".ans-bar")
                    npg.click(".cm-say")
                    npg.wait_for_function(OPEN, arg="commentOutSheet", timeout=8000)
                    npg.wait_for_timeout(450)
                    seen[(screen, scheme, "say something?")] = npg.evaluate(READ, "#commentOutSheet")
                    close_ctx(nctx, npg)
                    actx, apg = browser_as(b, juno, screen=screen, scheme=scheme)
                    apg.goto(BASE + "/reports")
                    apg.wait_for_timeout(600)
                    apg.evaluate("(t) => { const c = document.querySelector('[data-rep][data-target=\"' + t + '\"]'); c && c.scrollIntoView({ block: 'center' }); }", t13)
                    apg.wait_for_timeout(300)
                    seen[(screen, scheme, "your reports")] = apg.evaluate(READ, f"[data-rep][data-target='{t13}']")
                    close_ctx(actx, apg)
            low = [(k, v["low"]) for k, v in seen.items() if v["low"]]
            small = [(k, v["small"]) for k, v in seen.items() if v["small"]]
            fields = [(k, v["fields"]) for k, v in seen.items() if v["fields"]]
            lowest = min((v["lowest"], " ".join(k)) for k, v in seen.items())
            musts = {"comments": ("comments", "Mira Okafor", "My cat would never be this patient", "Reply", NOTE[:24]),
                     # Mira sees her own comment taken down, so four, said alone.
                     "answering": ("Post",), "signed out": ("comments", "Theo Lind"),
                     "the bar": ("Say something…", "Draw back"), "the bar, signed out": ("Say something…",),
                     "say something?": ("Say something?", "Sign in, and you can reply to", "Not now", "Sign in"),
                     "home's card": ("4",), "⋯": ("Copy link", "Report this comment"), "your reports": ("Theo Lind",)}
            # "Reply" is spelled out on a desk; a phone shows its icon alone (the comment thread, step 1).
            missing = [(" ".join(k), w) for k, v in seen.items() for w in musts.get(k[2], ())
                       if not (w == "Reply" and k[0] == "phone")
                       and not any(x == w or (len(w) > 3 and x.startswith(w[:24])) for x in v["words"])]
            check("every word on the comments (their small label, a comment, a reply, the box replying, Reply, a taken-down note,"
                  " \"Say something?\" signed out), the answer bar (\"Say something…\", Draw back), a comment's ⋯ and its report, Home's card's count and Your Reports' comment card reads at 4.5:1"
                  " or more on what is painted behind it, every control is 44px or more each way, every text field 16px:"
                  " phone and desk, light and dark",
                  not low and not small and not fields and not missing and all(v["read"] >= 1 for v in seen.values()),
                  f"{sum(v['read'] for v in seen.values())} read, the lowest {lowest}; under 4.5: {low[:3]}; small: {small[:3]};"
                  f" fields: {fields[:3]}; not read: {missing[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(13, exc)

    # ------------------------------------------------------------------ 14
    if part(14, "a drawing answer, in the box: Draw and Flip open Skribl's editor over the post; it waits there until Post"):
        try:
            juno = someone(b, "juno", "Juno Park")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 14, a snail", seed=151)
            pg = mira.pg
            open_post(pg, post)

            def draw():
                open_box(pg)
                pg.click("[data-cm-open=pad]", timeout=8000)
                fr = editor_frame(pg, "skribl-pad")
                src = pg.evaluate("() => document.querySelector('#commentPad iframe').getAttribute('src')")
                sheet = add_from_pad(pg, fr) if fr else {}
                return {"fr": bool(fr), "src": src, "sheet": sheet, "drafted": pg.evaluate(DRAFT)}

            got, err = steps(draw)
            src, sheet, drafted = got.get("src") or "", got.get("sheet") or {}, got.get("drafted") or {}
            check("Draw opens Skribl's Pad over the post in compose mode, without the gallery tick (a drawing answer is"
                  " unlisted); Done hands the drawing straight back into the box's own in-post player (three taps:"
                  " section 54), Draw and Flip step aside, and focus lands on Edit drawing",
                  err is None and got["fr"] and "compose=1" in src and "gallery=1" not in src
                  and sheet.get("straight") and drafted.get("shown") and drafted.get("attached")
                  and drafted.get("chips") == [True, True] and drafted.get("overlay") and drafted.get("focus") == "Edit drawing",
                  f"src {src}; on the way {sheet}; drafted {drafted}; stopped {err}")

            def edit_and_remove():
                pg.evaluate("""() => { window.__loads = 0; const f = document.querySelector('#commentPad iframe');
                  f.contentWindow.addEventListener('message', e => { if (e.data && e.data.type === 'skribl:compose:load') window.__loads++; }); }""")
                pg.click("[data-cm-edit]", timeout=8000)
                pg.wait_for_timeout(900)
                reopened = pg.evaluate("() => ({ open: !document.getElementById('commentPad').hidden, loads: window.__loads })")
                if reopened["open"]:
                    fr2 = editor_frame(pg, "skribl-pad")
                    if fr2:
                        fr2.click("#composeCloseBtn", timeout=8000)
                        pg.wait_for_timeout(700)
                kept = pg.evaluate(DRAFT)
                pg.click("[data-cm-remove]", timeout=8000)
                pg.wait_for_timeout(400)
                return {"reopened": reopened, "kept": kept, "removed": pg.evaluate(DRAFT),
                        "frame": pg.evaluate("() => document.querySelector('#commentPad iframe').getAttribute('src')")}

            got, err = steps(edit_and_remove)
            reopened, kept, removed = got.get("reopened") or {}, got.get("kept") or {}, got.get("removed") or {}
            check("Edit drawing reopens the Pad with the drawing put back in it (a load message), and closing it keeps the"
                  " drawing waiting; Remove takes it away, Draw and Flip come back, and the frame is let go (about:blank)",
                  err is None and reopened.get("open") and reopened.get("loads", 0) >= 1 and kept.get("shown")
                  and kept.get("attached") and not removed.get("shown") and removed.get("chips") == [False, False]
                  and got.get("frame") == "about:blank",
                  f"reopened {reopened}; kept {kept}; removed {removed}; frame {got.get('frame')}; stopped {err}")

            # THE DRAFT'S BOX IS THE DRAWING'S OWN PAPER TO ITS EDGE (A of "The Drawing's Edge", the owner, Nov 21).
            # A draft is handed to the player as it is, so the page was never told its ground and the box kept
            # the waiting lilac round the picture; the wrapper takes it from the player now.
            g_in, g_out = (drafted.get("ground") or {}), (removed.get("ground") or {})
            rgb = lambda h: "rgb(%d, %d, %d)" % tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))  # noqa: E731
            check("the draft's box is the drawing's own paper to its edge: with a drawing waiting, its wrapper holds the"
                  " ground the player says it paints (the one colour a page may use) and the box wears it, not the waiting"
                  " colour; removed, the wrapper holds none and the box waits again",
                  bool(re.fullmatch(r"#[0-9a-f]{6}", g_in.get("token") or "")) and g_in["token"] == g_in.get("says")
                  and g_in.get("box") == rgb(g_in["token"]) and g_in["box"] != g_in.get("wait")
                  and g_out.get("token") == "" and g_out.get("box") == g_out.get("wait"),
                  f"waiting {g_in}; removed {g_out}")

            def flip():
                pg.click("[data-cm-open=flip]", timeout=8000)
                ffr = editor_frame(pg, "/flip?", timeout=20)
                out = {"frame": bool(ffr),
                       "src": pg.evaluate("() => document.querySelector('#commentFlip iframe').getAttribute('src')"),
                       "open": pg.evaluate("() => !document.getElementById('commentFlip').hidden")}
                if ffr:
                    ffr.click("#composeCloseBtn", timeout=8000)
                    pg.wait_for_timeout(700)
                out["closed"] = pg.evaluate("() => document.getElementById('commentFlip').hidden")
                return out

            got, err = steps(flip)
            fsrc = got.get("src") or ""
            check("Flip opens Skribl's Flip over the post the same way (compose=1, no gallery tick), and its × puts it away",
                  err is None and got.get("frame") and got.get("open") and "compose=1" in fsrc
                  and "gallery=1" not in fsrc and got.get("closed"),
                  f"{got}; stopped {err}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(14, exc)

    # ------------------------------------------------------------------ 15
    if part(15, "a drawing answer, posted: unlisted through create_post, still until tapped"):
        try:
            juno = someone(b, "juno", "Juno Park")
            mira = someone(b, "mira", "Mira Okafor")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 15, a snail", seed=161)
            theo_c = said(theo, post, "Section 15, Theo's")
            pg = mira.pg
            open_post(pg, post)

            def drawn_and_posted():    # a box that cannot be used is this row's red, never a stop
                open_box(pg)
                pg.click("[data-cm-open=pad]", timeout=8000)
                fr = editor_frame(pg, "skribl-pad")
                if fr:
                    add_from_pad(pg, fr)
                pg.fill("[data-cm-words]", "My cat would never be this patient", timeout=8000)
                g = pg.evaluate(POST_AND_WATCH)
                pg.wait_for_function(GONE, timeout=8000)
                pg.wait_for_timeout(300)
                return g, pg.evaluate(DRAFT)

            got_, err15 = steps(drawn_and_posted)
            got, after = got_ or ({"id": None, "ops": []}, {"shown": True, "chips": []})
            row = db("select skribl_id, words from social_comments where public_id = ?", (got["id"] or "",))
            sid = row[0][0] if row else None
            sk = db("select visibility, user_id, title, caption from skribl_posts where public_id = ?", (sid or "",))
            shown = pg.evaluate(ART, got["id"] or "")
            # Whose drawing it is, to a screen reader (the Bluesky diagnostic, Nov 28): its play button says so.
            cm_label = pg.evaluate("(id) => { const a = document.querySelector('#c-' + id + ' > .cm-main .cm-art [data-skribl-inline]');"
                                   " return a ? a.getAttribute('aria-label') : null; }", got["id"] or "")
            check("a comment's drawing tells a screen reader whose it is: its play button says \"Play Mira’s drawing\"",
                  bool(re.match(r"(Play|Pause) Mira’s drawing($|,)", cm_label or "")), repr(cm_label))
            check("Post sends the words and the drawing as one comment: its drawing through create_post, unlisted, the"
                  " person its author, titled by the words; the comment's row keeps the drawing's id; it arrives with its"
                  " drawing in Skribl's in-post player; the box is ready again (no drawing, Draw and Flip back)",
                  row and row[0][1] == "My cat would never be this patient" and sid
                  and sk and sk[0][:3] == ("unlisted", pid_of("mira")[1], "My cat would never be this patient")
                  and not sk[0][3]
                  and shown == sid and not after["shown"] and after["chips"] == [False, False],
                  f"row {row}; skribl {sk}; on the page {shown}; box {after}; stopped {err15}")
            # A drawing answer, alone, and under a comment.
            open_post(pg, post)
            answer_box(pg, theo_c)
            pg.click("[data-cm-open=pad]")
            fr = editor_frame(pg, "skribl-pad")
            if fr:
                add_from_pad(pg, fr)
            went_d = pg.evaluate(PAST_AND_WATCH, theo_c)
            arow = db("select c.words, c.skribl_id is not null, p.public_id, c.public_id from social_comments c"
                      " left join social_comments p on p.id = c.parent_id join social_comments a on a.id = c.answers_id"
                      " where a.public_id = ? and c.skribl_id is not null", (theo_c,))
            alone_id = arow[0][3] if arow else ""
            # It is on Theo's comment's own page, in its list (one level, everywhere).
            pg.goto(BASE + f"/c/{theo_c}")
            ready(pg)
            pg.wait_for_timeout(400)
            check("a drawing alone is a comment too, and a reply can be one: the comment's first, it continues its"
                  " conversation under it (Bluesky's way), its count saying 1, and on the comment's own page it is in"
                  " the list, its drawing in the player, no words",
                  [r[:3] for r in arow] == [("", 1, theo_c)] and went_d["new"] == 1 and went_d["more"] == [None, "1"]
                  and pg.evaluate(ART, alone_id) is not None,
                  f"row {arow}; {went_d}")
            # STILL UNTIL TAPPED: on the post's own page only the post's drawing plays by itself.
            open_post(pg, post)
            pg.wait_for_timeout(1500)
            states = dict(pg.evaluate(STATES))
            post_sid = db("select skribl_id from social_posts where public_id = ?", (post,))[0][0]
            mine = states.get(sid) or {}
            pg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", got["id"])
            # Read at rest, then on every frame as a tap plays it (its size, its
            # words' box's, its top; nothing round them, below).
            rest15 = pg.evaluate(REST15, got["id"])
            grow15 = pg.evaluate(GROW15, [got["id"], 10000])
            pg.wait_for_timeout(300)
            tapped = dict(pg.evaluate(STATES)).get(sid) or {}
            after15 = pg.evaluate(REST15, got["id"])
            own = states.get(post_sid) or {}
            check("on the post's page the post's own drawing plays by itself, and a comment's drawing waits, still and not"
                  " even fetched, until it is tapped; tapped, it plays",
                  own.get("loaded") and own.get("ms", 0) > 0 and mine.get("state") == "idle" and not mine.get("loaded")
                  and tapped.get("loaded") and tapped.get("ms", 0) > 0,
                  f"post {own}; comment's before {mine}, tapped {tapped}")
            # THE DRAWING IS THE WHOLE ROW (the owner, Dec 3: "the comment container can be small while the image
            # container is larger"), at its own shape, whatever the words, 10px under them; so it no longer waits
            # smaller than the post's drawing and grows as it plays (the walkthrough's choice 4, Nov 19): it plays
            # where it sits, nothing moving. ROWS, DRAWN APART (the owner's A, Dec 10): the row is the words' column
            # itself, no balloon round either.
            check("at rest a drawing with words sits under them, the whole row (the words' column: the owner's A,"
                  " Dec 10), in its own shape, 10px under the words; its line waits (no room for it yet), and its play"
                  " button says how long it took, painted inside the drawing at its foot",
                  rest15["linked"] and abs(rest15["w"] - rest15["room"]) <= 1 and abs(rest15["w"] - rest15["h"] * rest15["ar"]) <= 1
                  and abs(rest15["artBox"] - rest15["w"]) <= 0.5 and abs(rest15["gap"] - 10) <= 0.5
                  and rest15["bubble"] <= rest15["room"] + 0.5 and rest15["line"] == [True, 0]
                  and rest15["says"].endswith("sec") and rest15["playPainted"] and rest15["playInside"] and rest15["playFoot"] >= 11,
                  json.dumps(rest15))
            ws15 = [f[0] for f in grow15["frames"]]
            check("a tap plays it where it sits: its width and its top the same on every frame from the tap until it has"
                  " played and come to rest; then its line is open under it",
                  len(ws15) > 3 and still_(ws15) and still_([f[2] for f in grow15["frames"]]) and grow15["opened"] is not None
                  and abs(after15["w"] - rest15["w"]) <= 0.5
                  and after15["line"] and after15["line"][0] is False and after15["line"][1] > 20,
                  f"width {min(ws15)} to {max(ws15)}; top {min(f[2] for f in grow15['frames'])} to"
                  f" {max(f[2] for f in grow15['frames'])}; opened {grow15['opened']}; after {after15}")
            bws = [f[1] for f in grow15["frames"]]
            gaps = [f[4] for f in grow15["frames"]]
            check("as it plays the words and the strip under them hold: the words' box's width and the 10px between it"
                  " and the drawing the same on every frame",
                  len(bws) > 3 and still_(bws) and all(abs(x - 10) <= 0.5 for x in gaps),
                  f"balloon {min(bws)} to {max(bws)}; strip {min(gaps)} to {max(gaps)}")
            # ONE DRAWN WIDE is in its room from the start, as before; and under
            # Reduce Motion nothing grows: it plays where it sits.
            wc = mira.client()
            wc.get(f"/p/{post}")
            st_w, j_w = wc.post_json(f"/p/{post}/comments", {"words": "", "payload": drawing(n=40, seed=165)})
            wide_id = j_w.get("comment") if st_w == 200 and isinstance(j_w, dict) else None
            open_post(pg, post)
            pg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", wide_id)
            wide15 = pg.evaluate(REST15, wide_id)
            rctx, rpg = browser_as(b, mira, reduced=True)
            open_post(rpg, post)
            rpg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", got["id"])
            r_rest = rpg.evaluate(REST15, got["id"])
            r_grow = rpg.evaluate(GROW15, [got["id"], 10000])
            rpg.wait_for_timeout(300)
            r_after = rpg.evaluate(REST15, got["id"])
            r_state = dict(rpg.evaluate(STATES)).get(sid) or {}
            close_ctx(rctx, rpg)
            check("a comment drawn wide is in its room from the start (the whole row, the words' column, shorter than the"
                  " post's drawing); under Reduce Motion a tall one plays where it sits: its width the same on every frame,"
                  " its line there once it plays",
                  bool(wide_id) and abs(wide15["w"] - wide15["room"]) <= 1 and wide15["h"] <= wide15["postH"] + 0.5
                  and r_grow["opened"] is not None and still_([f[0] for f in r_grow["frames"]]) and r_grow["clock"] == []
                  and abs(r_after["w"] - r_rest["w"]) <= 0.5 and r_after["line"][0] is False
                  and r_state.get("loaded"),
                  f"wide {wide15}; reduced: rest {r_rest['w']}, frames {min(f[0] for f in r_grow['frames'])} to"
                  f" {max(f[0] for f in r_grow['frames'])} (the line open at {r_grow['opened']} ms, no transition: {r_grow['clock']}),"
                  f" after {r_after}")
            dctx, dpg = browser_as(b, mira, screen="desk")
            open_post(dpg, post)
            desk15 = dpg.evaluate(REST15, got["id"])
            close_ctx(dctx, dpg)
            check("on a desk too the drawing is the whole row, the words' column, in its own shape, its line waiting",
                  abs(desk15["w"] - desk15["room"]) <= 1 and abs(desk15["w"] - desk15["h"] * desk15["ar"]) <= 1
                  and desk15["line"] == [True, 0], json.dumps(desk15))
            # NOTHING ROUND IT, AS PAINTED, at a phone's three pixels to one and a
            # desk's two, light and dark: a rect is not a paint, so the shot is read.
            paint15 = {}
            for screen15, scale15 in (("phone", 3), ("desk", 2)):
                for scheme15 in ("light", "dark"):
                    pctx, ppg = browser_as(b, mira, screen=screen15, scheme=scheme15, scale=scale15)
                    open_post(ppg, post)
                    paint15[f"{screen15} {scheme15}"] = plain_paint(ppg, got["id"])
                    close_ctx(pctx, ppg)
            bad15 = {k: v for k, v in paint15.items() if not v.get("ok")}
            check("ROWS, DRAWN APART, AS PAINTED (the owner's A, Dec 10): behind the words, in the strip between them and"
                  " the drawing, and beside the drawing toward the face, the page itself, nothing drawn round any of it;"
                  " on a phone (3 to 1) and a desk (2 to 1), light and dark",
                  len(paint15) == 4 and not bad15, json.dumps(bad15)[:900])
            listed = [i["id"] for i in json.loads(urllib.request.urlopen(BASE + "/api/skribls?limit=100", timeout=20)
                                                  .read().decode())["items"]]
            pg.goto(BASE + "/")
            pg.wait_for_timeout(600)
            on_home = pg.evaluate("(id) => !!document.querySelector('[data-skribl=\"' + id + '\"], [data-skribl-id=\"' + id + '\"]')", sid)
            check("a drawing answer is unlisted: Skribl's listing does not show it, nor Home",
                  sid not in listed and not on_home, f"listed {sid in listed}; on Home {on_home}")
            # AS BIG AS A POST'S: a long drawing is past the site's 64 KiB for every other request.
            big = drawing(n=2000, seed=163)
            weight = len(json.dumps({"words": "", "payload": big}).encode())
            bc = mira.client()
            bc.get(f"/p/{post}")
            st_big = bc.post_json(f"/p/{post}/comments", {"words": "", "payload": big})[0]
            check("a drawing answer may weigh what a post's drawing does: a long one, past the 64 KiB every other request"
                  " to the site stops at, is taken",
                  weight > 64 * 1024 and st_big == 200, f"{weight // 1024} KiB: {st_big}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(15, exc)

    # ------------------------------------------------------------------ 16
    if part(16, "a drawing goes with its comment: deleted, removed, its post deleted, its person's account deleted"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            ute = someone(b, "ute", "Ute Brandt")
            post = make_post(juno, "Section 16, a snail", seed=171)

            def drawn(who, on, words, seed, answer_to=None):
                c = who.client()
                c.get(f"/p/{on}")
                body = {"words": words, "payload": drawing(seed=seed)}
                if answer_to:
                    body["answer_to"] = answer_to
                st, j = c.post_json(f"/p/{on}/comments", body)
                cid = j.get("comment") if st == 200 and isinstance(j, dict) else None
                sid = db("select skribl_id from social_comments where public_id = ?", (cid or "",))
                return cid, (sid[0][0] if sid else None)

            def there(*sids):
                return [bool(db("select 1 from skribl_posts where public_id = ?", (s or "",))) for s in sids]

            own_c, own_s = drawn(theo, post, "Section 16, Theo's, deleted", 172)
            under_s = drawn(mira, post, "Section 16, Mira under Theo's", 173, answer_to=own_c)[1]
            tc = theo.client()
            tc.get(f"/p/{post}")
            before = there(own_s, under_s)
            tc.post_json(f"/c/{own_c}/delete", {})
            rm_c, rm_s = drawn(mira, post, "Section 16, Mira's, removed", 174)
            jc = juno.client()
            jc.get(f"/p/{post}")
            jc.post_json(f"/c/{rm_c}/delete", {})
            check("a comment deleted takes its drawing with it (its place keeps none), and the reply under it keeps its own;"
                  " a comment removed from your post takes the commenter's drawing too (Skribl's delete_post, as its author)",
                  before == [True, True] and there(own_s, under_s, rm_s) == [False, True, False] and own_s and rm_s,
                  f"before {before}; after {there(own_s, under_s, rm_s)}")
            gone_post = make_post(juno, "Section 16, to be deleted", seed=175)
            on_c, on_s = drawn(mira, gone_post, "Section 16, on the post", 176)
            ans_s = drawn(theo, gone_post, "Section 16, under it", 177, answer_to=on_c)[1]
            jc.get(f"/p/{gone_post}")
            jc.post_json(f"/p/{gone_post}/delete", {})
            other = make_post(theo, "Section 16, Theo's post", seed=178)
            ute_c, ute_s = drawn(ute, other, "Section 16, Ute's", 179)
            ute_under = drawn(theo, other, "Section 16, Theo under Ute's", 180, answer_to=ute_c)[1]
            theo_own = drawn(theo, other, "Section 16, Theo's own", 181)[1]
            upg = ute.pg
            upg.goto(BASE + "/you/delete")
            upg.wait_for_timeout(400)
            upg.fill("input[name=confirm]", "ute")
            with upg.expect_navigation(timeout=15000):
                upg.click("form button[type=submit].btn-danger, form button[type=submit]")
            check("a post deleted takes its comments' drawings, replies' too; an account deleted takes the drawings of its"
                  " comments, and leaves anybody else's, the reply under one of theirs too (under its place)",
                  there(on_s, ans_s) == [False, False] and there(ute_s, ute_under, theo_own) == [False, True, True],
                  f"post's {there(on_s, ans_s)}; account's {there(ute_s, ute_under, theo_own)}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(16, exc)

    # ------------------------------------------------------------------ 17
    if part(17, "a drawing answer reported and taken down: its picture on the card, withheld in Skribl"):
        try:
            juno = admin(b)
            theo = someone(b, "theo", "Theo Lind")
            kim = someone(b, "kim", "Kim Ito")
            db_write("update social_reports set state = 'kept' where state = 'open'")
            db_write("update skribl_reports set state = 'closed' where state = 'open'")
            post = make_post(kim, "Section 17, Kim's post", seed=181)
            c = theo.client()
            c.get(f"/p/{post}")
            st, j = c.post_json(f"/p/{post}/comments", {"words": "", "payload": drawing(seed=182)})
            cid = j.get("comment") if st == 200 else None
            sid = db("select skribl_id from social_comments where public_id = ?", (cid or "",))[0][0]
            kc = kim.client()
            kc.get(f"/p/{post}")
            kc.post_json("/report", {"kind": "comment", "target": cid, "reason": "spam"})
            nctx, npg = browser_as(b, None)
            npg.goto(BASE + f"/s/{sid}")
            npg.wait_for_timeout(500)
            on_link = npg.evaluate("""async (id) => { await fetch('/api/skribls?limit=1', { credentials: 'same-origin' });
              const tok = decodeURIComponent((document.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || '');
              const r = await fetch('/api/skribls/' + id + '/report', { method: 'POST', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': tok }, body: JSON.stringify({ reason: 'abuse' }) });
              return r.status; }""", sid)
            close_ctx(nctx, npg)
            apg = juno.pg
            apg.goto(BASE + "/reports")
            apg.wait_for_timeout(700)
            card = apg.evaluate("""(t) => { const cs = [...document.querySelectorAll('[data-rep][data-target="' + t + '"]')];
              if (cs.length !== 1) return { cards: cs.length }; const c = cs[0], p = c.querySelector('.rep-pic');
              return { cards: 1, kind: c.dataset.kind, pic: p ? getComputedStyle(p).backgroundImage.includes('/s/') : false,
                       words: [...c.querySelectorAll('.rep-words')].map(e => e.textContent),
                       why: [...c.querySelectorAll('.rep-why')].map(e => e.textContent).sort(),
                       by: c.querySelector('.rep-by').innerText }; }""", cid)
            others = apg.evaluate("(s) => !!document.querySelector('[data-rep][data-target=\"' + s + '\"]')", sid)
            check("a drawing answer's card on Your Reports shows its picture (\"A drawing\" for no words), and what was"
                  " reported of its drawing on Skribl's own link page lands on the same card",
                  st == 200 and on_link == 202 and not others
                  and card == {"cards": 1, "kind": "comment", "pic": True, "words": ["A drawing"],
                               "why": ["Abusive or hateful", "Spam or misleading"],
                               "by": "Reported by Kim Ito, somebody through Skribl's own report"},
                  f"posted {st}; link page report {on_link}; card {card}; a drawing card too {others}")
            with apg.expect_navigation(timeout=15000):
                apg.click(f"[data-rep][data-target='{cid}'] form[action$=down] button")
            vis = db("select visibility from skribl_posts where public_id = ?", (sid,))
            sk_open = db("select count(*) from skribl_reports r join skribl_posts p on p.id = r.post_id"
                         " where p.public_id = ? and r.state = 'open'", (sid,))[0][0]
            nctx, npg = browser_as(b, None)
            link = status(npg, f"/s/{sid}")
            close_ctx(nctx, npg)
            check("Take it down withholds its drawing in Skribl too (its link page gone for everybody else) and closes"
                  " Skribl's reports of it with the site's",
                  vis == [("withheld",)] and sk_open == 0 and link == 404, f"visibility {vis}; open {sk_open}; link page {link}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(17, exc)

    # ------------------------------------------------------------------ 18
    if part(18, "the box with a drawing: words at 4.5:1, targets 44px; phone and desk, light and dark"):
        try:
            juno = someone(b, "juno", "Juno Park")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 18, a snail", seed=191)
            c = mira.client()
            c.get(f"/p/{post}")
            c.post_json(f"/p/{post}/comments", {"words": "Section 18, drawn", "payload": drawing(seed=192)})
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, mira, screen=screen, scheme=scheme)
                    open_post(cpg, post)
                    cpg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'start' })")
                    cpg.wait_for_timeout(300)
                    def read_box():    # a box that cannot be used is this row's red, never a stop
                        open_box(cpg)
                        seen[(screen, scheme, "the box")] = cpg.evaluate(READ, "[data-cm-box]")
                        cpg.click("[data-cm-open=pad]", timeout=8000)
                        fr = editor_frame(cpg, "skribl-pad")
                        if fr:
                            add_from_pad(cpg, fr)
                        cpg.evaluate("() => document.querySelector('[data-cm-box]').scrollIntoView({ block: 'center' })")
                        cpg.wait_for_timeout(400)
                        seen[(screen, scheme, "a drawing waiting")] = cpg.evaluate(READ, "[data-cm-box]")

                    _, err = steps(read_box)
                    for k in ("the box", "a drawing waiting"):
                        seen.setdefault((screen, scheme, k), {"read": 0, "low": [], "small": [], "fields": [], "lowest": 99,
                                                              "words": [], "stopped": err})
                    close_ctx(cctx, cpg)
            low = [(k, v["low"]) for k, v in seen.items() if v["low"]]
            small = [(k, v["small"]) for k, v in seen.items() if v["small"]]
            fields = [(k, v["fields"]) for k, v in seen.items() if v["fields"]]
            lowest = min((v["lowest"], " ".join(k)) for k, v in seen.items())
            musts = {"the box": ("Draw", "Flip", "Post"), "a drawing waiting": ("Edit drawing", "Remove", "Post")}
            missing = [(" ".join(k), w) for k, v in seen.items() for w in musts.get(k[2], ())
                       if not any(x == w for x in v["words"])]
            check("every word in the box (Draw, Flip, Post; with a drawing waiting, Edit drawing and Remove) reads at 4.5:1"
                  " or more on what is painted behind it, every control is 44px or more each way, the words' field"
                  " 16px or more: phone and desk, light and dark",
                  not low and not small and not fields and not missing,
                  f"{sum(v['read'] for v in seen.values())} read, the lowest {lowest}; under 4.5: {low[:3]};"
                  f" small: {small[:3]}; fields: {fields[:3]}; not read: {missing[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(18, exc)

    # ------------------------------------------------------------------ 20
    # COMMENTS ON EVERY DRAWING (the owner's yes, Nov 12): a drawing shown
    # outside a post, made in the Pad and shown in the gallery, has a post's
    # comments on its own page (/b/<id>), by the rules of that page.
    if part(20, "a drawing's own page has the comments: the section, the box, signed out, Load more"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            sid = make_drawing(juno, "Section 20, a wave from the Pad", seed=201)
            pg = theo.pg
            open_drawing(pg, sid)
            empty = pg.evaluate(SECTION)
            label = pg.evaluate(LABEL)
            line20 = pg.evaluate(SAYLINE)
            box, err = steps(lambda: (open_box(pg), pg.evaluate(BOX))[1])
            got = {}
            if box:                     # no box is the row's red, never a stop
                got = steps(lambda: (pg.fill("[data-cm-words]", "  That wave!   Hello to you too.  ", timeout=8000),
                                     pg.evaluate(POST_AND_WATCH))[1])[0]
            pg.wait_for_timeout(400)    # the label fades in as the first one comes
            after = pg.evaluate(SECTION)
            label_after = pg.evaluate(LABEL)
            words = db("select words from social_comments where public_id = ?", (got.get("id") or "",))
            check("a drawing shown outside a post (/b/<id>, made in the Pad) has a post's comments: no heading over"
                  " nothing at none, the box behind the answer bar's line (a face, \"Say something, or draw it…\", Draw, Flip,"
                  " Post, \"Say something to Juno\"); the box sends the words, tidied, and the comment fades in at the top,"
                  " said \"now\", its small label with it (\"1 comment\"); its row is on the drawing (its skribl's id, no"
                  " post) and keeps whose the drawing is",
                  bool(sid) and empty == {"count": None, "list": []} and label is None and label_after == "1 comment"
                  and line20 is not None and line20["name"] == "Say something…" and line20["old"] == 0 and box is not None
                  and box["open"] == "sheet" and box["title"] == "Say something to Juno"
                  and box["face"] and box["placeholder"] == "Say something, or draw it…"
                  and box["chips"] == ["Draw", "Flip"] and box["post"] == "Post" and box["font"] >= 16
                  and bool(got.get("id")) and faded(got.get("ops", [])) >= 2 and got["ops"][-1] == 1
                  and words == [("That wave! Hello to you too.",)] and on_row(got["id"]) == (None, sid, "juno", None)
                  and after["count"] == "1" and [c["when"] for c in after["list"]] == ["now"],
                  f"drawing {sid}; before {empty}; label {label!r} then {label_after!r}; box {box}; posted {got.get('id')} (faded"
                  f" {faded(got.get('ops', []))}); words {words}; row {on_row(got.get('id'))}; after {after}")
            nctx, npg = browser_as(b, None)
            open_drawing(npg, sid)
            out = {"section": npg.evaluate(SECTION), "box": npg.evaluate(BOX)}
            sheet, err2 = steps(lambda: (npg.click(".cm-say", timeout=8000),
                                         npg.wait_for_function(OPEN, arg="commentOutSheet", timeout=8000),
                                         npg.wait_for_timeout(450), npg.evaluate(OUT_SHEET))[-1])
            close_ctx(nctx, npg)
            check("signed out, a drawing's comments are readable, with no box and no Answer: the answer bar's line raises"
                  " \"Say something?\", its Sign in back to the drawing's page with the box open",
                  out["box"] is None and out["section"]["count"] == "1"
                  and [(c["name"], c["answer"]) for c in out["section"]["list"]] == [("Theo Lind", False)]
                  and sheet and sheet["path"] == "/signin" and sheet["next"] == f"/b/{sid}#say",
                  f"{out}; sheet {sheet}; stopped {err2}")
            # LOAD MORE on a drawing reads the drawing's own comments, by its own route.
            sam = someone(b, "sam", "Sam Okafor")
            busy = make_drawing(juno, "Section 20, a busy drawing", seed=202)
            made = [said_on(sam, busy, f"Section 20, comment {k:02d}") for k in range(22)]
            spg = sam.pg
            open_drawing(spg, busy)
            first = [c["id"] for c in spg.evaluate(SECTION)["list"]]
            btn = spg.evaluate("() => { const b = document.querySelector('[data-cm-next]'); return b && !b.hidden ? b.textContent : null; }")

            def more():
                spg.click("[data-cm-next]")
                spg.wait_for_function("() => document.querySelectorAll('[data-cm-list] > .cm').length > 20", timeout=10000)
                spg.wait_for_timeout(300)

            # No Load more, or one that never brings anything, is the row's red, never a stop.
            _, stuck = steps(more) if btn else ({}, None)
            allc = [c["id"] for c in spg.evaluate(SECTION)["list"]]
            check("on a drawing too, twenty comments a page, newest first; Load more brings the rest in place, the"
                  " drawing's own, in order, none twice and none missed",
                  all(made) and first == list(reversed(made))[:20] and btn == "Load more" and stuck is None
                  and allc == list(reversed(made)),
                  f"made {sum(1 for m in made if m)}; first page {len(first)}; button {btn!r}; after {len(allc)}"
                  f" ({len(set(allc))} different); stopped {stuck}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(20, exc)

    # ------------------------------------------------------------------ 21
    if part(21, "answers and drawing answers on a drawing: one level deep, the real Pad over its page"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            sid = make_drawing(juno, "Section 21, a drawing", seed=211)
            theo_c = said_on(theo, sid, "Section 21, Theo's")
            for k in range(3):
                said_on(juno, sid, f"Section 21, filler {k}: so the page scrolls")
            pg = mira.pg
            open_drawing(pg, sid)
            pg.evaluate("(id) => { const r = document.getElementById('c-' + id).getBoundingClientRect();"
                        " window.scrollBy(0, r.top - innerHeight / 2); }", theo_c)
            pg.wait_for_timeout(300)
            went = pg.evaluate(ANSWER_AND_WATCH, theo_c)
            there = pg.evaluate(BOX)
            joined = steps(lambda: (pg.fill("[data-cm-words]", "Section 21, Mira under Theo's", timeout=8000),
                                    pg.evaluate(PAST_AND_WATCH, theo_c))[1])[0] or {"more": None}
            mine = {"id": (db("select public_id from social_comments where words = 'Section 21, Mira under Theo''s'")
                           or [(None,)])[0][0]}
            deep = said_on(juno, sid, "Section 21, Juno answering Mira", answer_to=mine["id"])
            open_drawing(pg, sid)
            theo_li = next((c for c in pg.evaluate(SECTION)["list"] if c["id"] == theo_c), {"more": None})

            def listed(cid):           # a comment's own page lists its direct replies (one level, everywhere)
                pg.goto(BASE + f"/c/{cid}")
                ready(pg)
                pg.wait_for_timeout(300)
                return [(c["words"], c["more"]) for c in pg.evaluate(SECTION)["list"]]
            under, nested = listed(theo_c), listed(mine["id"])
            rows = [on_row(mine["id"]), on_row(deep)]
            # An answer is on what its comment is on: never from another drawing, nor from a post.
            elsewhere = make_drawing(juno, "Section 21, another drawing", seed=212)
            a_post = make_post(juno, "Section 21, a post", seed=213)
            crossed = [say_on(mira, elsewhere, "Section 21, crossing over", answer_to=theo_c)[0],
                       say(mira, a_post, "Section 21, crossing from a post", answer_to=theo_c)[0]]
            check("on a drawing, Reply opens the box for the comment (\"Reply to Theo\", \"Reply to Theo…\"), the comment keeping its"
                  " place; the reply, its first, continues its conversation under it (Bluesky's way), its count saying 1,"
                  " and it is in the list on Theo's comment's own page,"
                  " a reply to that reply on Mira's in turn (the comment thread: one level, everywhere), each on the drawing,"
                  " whose the drawing is kept; a reply to it from another drawing, or from a post, is refused (404)",
                  there["open"] == "sheet" and there["title"] == "Reply to Theo" and there["placeholder"] == "Reply to Theo…"
                  and steady(went) and joined["more"] == [None, "1"] and joined["new"] == 1
                  and theo_li["more"] == "2"
                  and under == [("Section 21, Mira under Theo's", "1")]
                  and nested == [("Section 21, Juno answering Mira", None)]
                  and rows == [(None, sid, "juno", theo_c)] * 2 and crossed == [404, 404],
                  f"box {there}; the move {went['now']}px, then {glide(went)}; joined {joined}; on the drawing {theo_li['more']};"
                  f" Theo's page {under}, Mira's {nested}; rows {rows}; crossing over {crossed}")

            def drawn():
                open_drawing(pg, sid)
                open_box(pg)
                pg.click("[data-cm-open=pad]", timeout=8000)
                fr = editor_frame(pg, "skribl-pad")
                src = pg.evaluate("() => document.querySelector('#commentPad iframe').getAttribute('src')")
                sheet = add_from_pad(pg, fr) if fr else {}
                pg.fill("[data-cm-words]", "Section 21, a drawing back")
                return {"fr": bool(fr), "src": src or "", "sheet": sheet, "got": pg.evaluate(POST_AND_WATCH)}

            got, err = steps(drawn)
            cid = (got.get("got") or {}).get("id")
            row = db("select skribl_id from social_comments where public_id = ?", (cid or "",))
            skr = row[0][0] if row else None
            sk = db("select visibility, user_id, title from skribl_posts where public_id = ?", (skr or "",))
            shown = pg.evaluate(ART, cid or "") if cid else None
            sheet_said = {k: v for k, v in got.items() if k != "got"}   # not `said`: that is the module's helper
            check("a drawing answer on a drawing: Draw opens the real Pad over the drawing's page in compose mode, no"
                  " gallery tick, Done handing it straight back; Post sends it with the words through create_post, unlisted, the person its author,"
                  " titled by the words; its comment is on the drawing; it arrives in Skribl's in-post player",
                  err is None and got.get("fr") and "compose=1" in got.get("src", "")
                  and "gallery=1" not in got.get("src", "") and (got.get("sheet") or {}).get("straight")
                  and bool(skr) and on_row(cid) == (None, sid, "juno", None)
                  and sk == [("unlisted", pid_of("mira")[1], "Section 21, a drawing back")] and shown == skr,
                  f"{sheet_said}; comment {cid}, row {on_row(cid)}; skribl {sk}; on the page {shown}; stopped {err}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(21, exc)

    # ------------------------------------------------------------------ 22
    if part(22, "a comment's ⋯ on a drawing; delete and remove, by its author and by the drawing's owner"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            kim = someone(b, "kim", "Kim Ito")
            sid = make_drawing(juno, "Section 22, a drawing", seed=221)
            theo_c = said_on(theo, sid, "Section 22, Theo's, to be deleted")
            under = said_on(mira, sid, "Section 22, Mira's drawing under Theo's", answer_to=theo_c,
                            payload=drawing(seed=222))
            under_s = (db("select skribl_id from social_comments where public_id = ?", (under or "",)) or [(None,)])[0][0]
            mira_c = said_on(mira, sid, "Section 22, Mira's, to be removed")
            juno_c = said_on(juno, sid, "Section 22, Juno's own, kept")
            open_drawing(juno.pg, sid)
            on_mine = {"own": menu_of(juno.pg, juno_c), "theo's": menu_of(juno.pg, theo_c)}
            open_drawing(mira.pg, sid)
            elsewhere = menu_of(mira.pg, theo_c)
            share = ["Bookmark", "Copy link", "Share…"]
            check("on a drawing the ⋯ is a post's, \"This comment\": Bookmark, Copy link and Share…, then on your own drawing your own"
                  " comment's Delete comment, somebody else's Hide from my post (section 52), Remove from my post and Report"
                  " this comment; on somebody else's drawing, Report this comment",
                  on_mine == {"own": {"title": "This comment", "acts": share + ["Delete comment"]},
                              "theo's": {"title": "This comment", "acts": share + ["Hide from my post", "Remove from my post",
                                                                                   "Report this comment"]}}
                  and elsewhere == {"title": "This comment", "acts": share + ["Report this comment"]},
                  f"{on_mine}; on somebody else's {elsewhere}")
            before = skribl_there(under_s)
            open_drawing(theo.pg, sid)
            t_del = theo.pg.evaluate(DELETE_AND_WATCH, [theo_c, "delete"])
            left = sorted(db("select public_id, gone from social_comments where public_id in (?, ?)", (theo_c, under or "")))
            check("on a drawing, Delete comment on your own comment with a drawn reply under it keeps its place (\"This"
                  " comment was deleted\") and the reply stays, its drawing with it; the count drops by it alone",
                  t_del["place"] and t_del["words"] == "This comment was deleted" and faded(t_del["ops"]) >= 2
                  and t_del["count"] == "3" and left == sorted([(theo_c, "deleted"), (under, None)])
                  and bool(under_s) and before == [True] and skribl_there(under_s) == [True],
                  f"{ {k: t_del[k] for k in ('place', 'words', 'count')} }; rows {left}; the reply's drawing {before},"
                  f" then {skribl_there(under_s)}")
            open_drawing(juno.pg, sid)
            j_rm = juno.pg.evaluate(DELETE_AND_WATCH, [mira_c, "remove"])
            kc = kim.client()
            kc.get(f"/b/{sid}")
            other = kc.post_json(f"/c/{juno_c}/delete", {})
            kept = db("select public_id from social_comments where public_id in (?, ?)", (mira_c, juno_c))
            check("the drawing's owner removes anybody's comment from it the same way (Remove from my post); nobody else"
                  " can (somebody else's, on somebody else's drawing, is gone to them: 404), and it stays",
                  j_rm["gone"] and faded(j_rm["ops"]) >= 2 and j_rm["count"] == "2" and other[0] == 404
                  and kept == [(juno_c,)],
                  f"{j_rm}; somebody else's {other}; rows {kept}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(22, exc)

    # ------------------------------------------------------------------ 23
    if part(23, "on a drawing: blocks either way, people taken down, the drawing taken down"):
        try:
            ada = someone(b, "ada", "Ada Quist")
            ben = someone(b, "ben", "Ben Reyes")
            cyd = someone(b, "cyd", "Cyd Mbeki")
            dee = someone(b, "dee", "Dee Varga")
            sid = make_drawing(ada, "Section 23, Ada's drawing", seed=231)
            ben_c = said_on(ben, sid, "Section 23, Ben's")
            cyd_c = said_on(cyd, sid, "Section 23, Cyd's")
            said_on(ben, sid, "Section 23, Ben under Cyd", answer_to=cyd_c)
            said_on(cyd, sid, "Section 23, Cyd under Ben", answer_to=ben_c)

            def seen_by(who):
                open_drawing(who.pg, sid)
                sec = who.pg.evaluate(SECTION)
                card = who.pg.evaluate(ROW_COUNT, sid)
                shown = [c["words"] for c in sec["list"]]
                for c in sec["list"]:          # each one's replies, on its own page (one level, everywhere)
                    if c["more"]:
                        who.pg.goto(BASE + f"/c/{c['id']}")
                        ready(who.pg)
                        who.pg.wait_for_timeout(200)
                        shown += [a["words"] for a in who.pg.evaluate(SECTION)["list"]]
                return {"count": sec["count"], "card": (card or {}).get("label"), "shown": sorted(shown)}

            before = seen_by(dee)
            dc = dee.client()
            dc.get("/")
            dc.post_json("/@cyd/block", {})
            dee_blocked = seen_by(dee)
            dc.post_json("/@cyd/unblock", {})
            cc = cyd.client()
            cc.get("/")
            cc.post_json("/@dee/block", {})
            dee_by_cyd = seen_by(dee)
            cc.post_json("/@dee/unblock", {})
            all4 = sorted(["Section 23, Ben's", "Section 23, Cyd's", "Section 23, Ben under Cyd", "Section 23, Cyd under Ben"])
            bens = {"count": "1", "card": "1 comment · Say something", "shown": ["Section 23, Ben's"]}
            check("on a drawing, a block either way hides the other's comments and every answer under them: neither shown"
                  " nor counted, on the drawing's page, its section and the row under it (its card on Home until the"
                  " map's step 3)",
                  before == {"count": "4", "card": "4 comments · Say something", "shown": all4} and dee_blocked == bens
                  and dee_by_cyd == bens,
                  f"before {before}; dee blocked cyd {dee_blocked}; cyd blocked dee {dee_by_cyd}")

            # A BLOCK EITHER WAY WITH THE DRAWING'S MAKER: its page is gone to them,
            # and everything its comments' routes would answer.
            def asks(who, on_sid, a_comment):
                c = who.client()
                c.get("/")
                return {"page": status(who.pg, f"/b/{on_sid}"),
                        "comment": c.post_json(f"/b/{on_sid}/comments", {"words": "hi"}),
                        "answer": c.post_json(f"/b/{on_sid}/comments", {"words": "hi", "answer_to": a_comment}),
                        "more": c.get_json(f"/b/{on_sid}/comments")[0],
                        "report": c.post_json("/report", {"kind": "comment", "target": a_comment, "reason": "spam"})[0]}

            gone = {"page": 404, "comment": (404, {"error": "gone"}), "answer": (404, {"error": "gone"}), "more": 404,
                    "report": 404}
            eli = someone(b, "eli", "Eli Sato")
            fay = someone(b, "fay", "Fay Lund")
            ec = eli.client()
            ec.get("/")
            ec.post_json("/@ada/block", {})            # Eli blocks the drawing's maker
            ac = ada.client()
            ac.get("/")
            ac.post_json("/@fay/block", {})            # the drawing's maker blocks Fay
            eli_asks, fay_asks = asks(eli, sid, ben_c), asks(fay, sid, ben_c)
            n_rows = db("select count(*) from social_comments where drawing_id = ?", (sid,))[0][0]
            ec.post_json("/@ada/unblock", {})
            ac.post_json("/@fay/unblock", {})
            check("a block either way with the drawing's maker: its page is gone to them (a kind 404), and its comments"
                  " with it: none read (Load more), said, answered or reported, nothing written",
                  eli_asks == gone and fay_asks == gone and n_rows == 4,
                  f"eli, who blocked ada {eli_asks}; fay, whom ada blocked {fay_asks}; rows {n_rows}")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'cyd'")
            ben_after = seen_by(ben)
            cyd_own = seen_by(cyd)
            db_write("update social_people set taken_down_at = null where handle_key = 'cyd'")
            check("on a drawing, a person taken down: their comments, and the answers under them, neither shown nor"
                  " counted for anybody else; they still see their own",
                  ben_after == bens and cyd_own["count"] == "4", f"ben {ben_after}; cyd {cyd_own}")

            # THE DRAWING TAKEN DOWN (Your Reports' Take it down: withheld in Skribl):
            # its comments go from everybody else with its page; its maker keeps them.
            juno = admin(b)
            jc = juno.client()
            jc.get("/reports")
            down = jc._req("POST", "/reports/down", raw=urllib.parse.urlencode({"kind": "drawing", "target": sid}).encode(),
                           headers={"Content-Type": "application/x-www-form-urlencoded", "X-Social-CSRF": jc.token})[0]
            vis = db("select visibility from skribl_posts where public_id = ?", (sid,))
            ben_asks = asks(ben, sid, ben_c)
            own = status(ada.pg, f"/b/{sid}")
            own_sec, own_box = ada.pg.evaluate(SECTION), ada.pg.evaluate(BOX)
            own_note = ada.pg.evaluate("() => (document.querySelector('.post-page > .post-down') || {}).textContent || null")
            check("the drawing taken down by an admin (withheld in Skribl) takes its comments from everybody else with its"
                  " page: none read, said, answered or reported; its maker still sees them all on its page, with the note,"
                  " and no box",
                  down == 303 and vis == [("withheld",)] and ben_asks == gone and own == 200
                  and own_sec["count"] == "4" and own_box is None and own_note == NOTE,
                  f"take it down {down}, visibility {vis}; ben {ben_asks}; ada: page {own}, count {own_sec['count']},"
                  f" box {own_box}, note {own_note!r}")
            # Its maker taken down: the same for every drawing they made.
            other = make_drawing(ada, "Section 23, another of Ada's", seed=232)
            on_other = said_on(ben, other, "Section 23, Ben on the other")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'ada'")
            maker_down = asks(ben, other, on_other)
            db_write("update social_people set taken_down_at = null where handle_key = 'ada'")
            check("a drawing whose maker was taken down: its page and its comments are gone to everybody else the same way",
                  bool(on_other) and maker_down == gone, f"{maker_down}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(23, exc)

    # ------------------------------------------------------------------ 24
    if part(24, "a drawing deleted takes its comments: through the site, in code; in the Library, with its page"):
        try:
            nia = someone(b, "nia", "Nia Holm")
            oz = someone(b, "ozan", "Oz Brandt")
            # Somebody no earlier section deletes (section 9 deletes Pia's account).
            vee = someone(b, "vee", "Vee Laine")
            sid = make_drawing(nia, "Section 24, deleted on the site", seed=241)
            oz_c = said_on(oz, sid, "Section 24, Oz's")
            pia_a = said_on(vee, sid, "Section 24, Vee's drawing under it", answer_to=oz_c, payload=drawing(seed=242))
            pia_s = (db("select skribl_id from social_comments where public_id = ?", (pia_a or "",)) or [(None,)])[0][0]
            kept = make_drawing(nia, "Section 24, kept", seed=243)
            said_on(oz, kept, "Section 24, on the one kept")
            oc = oz.client()
            oc.get(f"/b/{kept}")
            not_hers = oc.post_json(f"/b/{kept}/delete", {})[0]
            before = skribl_there(pia_s)
            nc = nia.client()
            nc.get(f"/b/{sid}")
            gone = nc.post_json(f"/b/{sid}/delete", {})[0]
            left = db("select count(*) from social_comments where drawing_id = ?", (sid,))[0][0]
            still = db("select count(*) from social_comments where drawing_id = ?", (kept,))[0][0]
            check("a drawing deleted through the site (its ⋯, Delete post) takes every comment and answer on it, their"
                  " drawings too (Skribl's delete_post, as their authors); somebody else's try deletes nothing, its"
                  " comments kept",
                  gone == 200 and left == 0 and bool(pia_s) and before == [True] and skribl_there(pia_s) == [False]
                  and not_hers == 404 and still == 1 and skribl_there(kept) == [True],
                  f"deleted {gone}, comments left {left}; the answer's drawing {before}, then {skribl_there(pia_s)};"
                  f" somebody else's try {not_hers}, kept {still}")
            lib = make_drawing(nia, "Section 24, deleted in the Library", seed=244)
            lib_c = said_on(oz, lib, "Section 24, on it")
            # HER PAGE'S GALLERY (the site's own listing of her drawings) lists it
            # before, and never after. More from her, on her other drawing's page,
            # was where this was asked until the Calm Post Page took More from off
            # the page (Nov 20); `kept` is still what makes hers a list of two.
            listed_before = (f'href="/b/{lib}"' in oz.client().get("/@nia/gallery")[1]
                             and f'href="/b/{kept}"' in oz.client().get("/@nia/gallery")[1])
            nia.pg.goto(BASE + "/")
            st = nia.pg.evaluate(LIBRARY_DELETE, lib)
            asked = {"page, oz": status(oz.pg, f"/b/{lib}"), "page, nia": status(nia.pg, f"/b/{lib}")}
            c = oz.client()
            c.get("/")
            asked["more"] = c.get_json(f"/b/{lib}/comments")[0]
            asked["comment"] = c.post_json(f"/b/{lib}/comments", {"words": "hi"})[0]
            asked["answer"] = c.post_json(f"/b/{lib}/comments", {"words": "hi", "answer_to": lib_c})[0]
            asked["report"] = c.post_json("/report", {"kind": "comment", "target": lib_c, "reason": "spam"})[0]
            after_ = oz.client().get("/@nia/gallery")[1]
            asked["her gallery"] = [f'href="/b/{lib}"' in after_, f'href="/b/{kept}"' in after_]
            check("a drawing deleted in the Library, outside the site: its page is a kind 404 for everybody, its maker too,"
                  " and its comments go with it: none read (Load more), said, answered or reported; and her page's"
                  " Gallery lists it before and not after, her other drawing staying",
                  bool(lib_c) and st == 204 and listed_before
                  and asked == {"page, oz": 404, "page, nia": 404, "more": 404, "comment": 404, "answer": 404,
                                "report": 404, "her gallery": [False, True]},
                  f"Library delete {st}; listed before {listed_before}; {asked}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(24, exc)

    # ------------------------------------------------------------------ 25
    if part(25, "an account deleted takes every comment on its drawings, and its own on others', in code"):
        try:
            qua = someone(b, "qua", "Qua Imre")
            rho = someone(b, "rho", "Rho Ngata")
            sol = someone(b, "sol", "Sol Berg")
            sid = make_drawing(qua, "Section 25, Qua's drawing", seed=251)
            rho_c = said_on(rho, sid, "Section 25, Rho on Qua's drawing")
            sol_a = said_on(sol, sid, "Section 25, Sol's drawing under Rho's", answer_to=rho_c, payload=drawing(seed=252))
            sol_s = (db("select skribl_id from social_comments where public_id = ?", (sol_a or "",)) or [(None,)])[0][0]
            rho_d = make_drawing(rho, "Section 25, Rho's drawing", seed=253)
            qua_c = said_on(qua, rho_d, "Section 25, Qua on Rho's drawing")
            rho_under = said_on(rho, rho_d, "Section 25, Rho under Qua's", answer_to=qua_c)
            rho_own = said_on(rho, rho_d, "Section 25, Rho's own")
            qpg = qua.pg
            qpg.goto(BASE + "/you/delete")
            qpg.wait_for_timeout(400)
            qpg.fill("input[name=confirm]", "qua")
            with qpg.expect_navigation(timeout=15000):
                qpg.click("form button[type=submit].btn-danger, form button[type=submit]")
            n = lambda cid: db("select count(*) from social_comments where public_id = ?", (cid or "",))[0][0]  # noqa: E731
            left = {"on her drawing": db("select count(*) from social_comments where drawing_id = ?", (sid,))[0][0],
                    "the drawing under it": skribl_there(sol_s)[0], "hers on rho's": n(qua_c),
                    "under hers": n(rho_under), "rho's own": n(rho_own)}
            q_place = db("select person_id, gone, words from social_comments where public_id = ?", (qua_c or "",))
            check("through the site: deleting an account takes every comment and reply on its drawings (their drawings"
                  " too) and its words on other people's; its comment there with somebody's reply under it keeps its"
                  " place, nobody's, and that reply stays (the place stays); anybody else's stay",
                  pid_of("qua")[0] is None and bool(sol_s) and bool(rho_own)
                  and left == {"on her drawing": 0, "the drawing under it": False, "hers on rho's": 1, "under hers": 1,
                               "rho's own": 1} and q_place == [(None, "deleted", "")],
                  f"account gone {pid_of('qua')[0] is None}; left {left}; her comment {q_place}")
            # IN CODE, NOT BY THE CASCADE: owner_id's ON DELETE CASCADE takes these
            # with SQLite's foreign keys on, so a copy runs delete_person with them off.
            tia = someone(b, "tia", "Tia Moss")
            uma = someone(b, "uma", "Uma Roy")
            tsid = make_drawing(tia, "Section 25, Tia's drawing", seed=254)
            u1 = said_on(uma, tsid, "Section 25, Uma on Tia's")
            said_on(tia, tsid, "Section 25, Tia under Uma's", answer_to=u1)
            said_on(uma, tsid, "Section 25, Uma again")
            copy = os.path.join(TMP, "probe-drawing.db")
            src = OWN.connect()
            dst = sqlite3.connect(copy)
            src.backup(dst)
            src.close()
            dst.close()
            probe = subprocess.run([sys.executable, "-c", PROBE_DRAWING, "tia", tsid or ""], cwd=ROOT, capture_output=True,
                                   text=True, timeout=180,
                                   env=dict(ENV, DATABASE_URL=f"sqlite:///{copy}", SKRIBL_SQLITE_FOREIGN_KEYS="0"))
            try:
                out = json.loads(probe.stdout.strip().splitlines()[-1])
            except Exception:  # noqa: BLE001
                out = {"err": (probe.stderr or probe.stdout)[-400:]}
            check("in code, not by the database's cascade: with SQLite's foreign keys off, delete_person for a drawing's"
                  " maker leaves no comment or answer on the drawing, nor any on anything they owned",
                  out == {"fk": 0, "before": 3, "left": 0, "owned": 0}, f"{out}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(25, exc)

    # ------------------------------------------------------------------ 26
    if part(26, "on a drawing: Report this comment, Your Reports' card and its link, Take it down; Home's count"):
        try:
            juno = admin(b)
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            kim = someone(b, "kim", "Kim Ito")
            db_write("update social_reports set state = 'kept' where state = 'open'")
            db_write("update skribl_reports set state = 'closed' where state = 'open'")
            sid = make_drawing(mira, "Section 26, Mira's drawing", seed=261)
            bare = make_drawing(mira, "Section 26, nothing said yet", seed=262)
            theo_c = said_on(theo, sid, "Section 26, a mean thing")
            kept_c = said_on(theo, sid, "Section 26, kept")
            said_on(kim, sid, "Section 26, Kim under it", answer_to=kept_c)
            pg = kim.pg
            open_drawing(pg, sid)

            def report():
                pg.click(f"#c-{theo_c} > .cm-main [data-cm-menu]", timeout=8000)
                pg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
                pg.click("#commentSheet [data-cm-act=report]")
                pg.wait_for_function(OPEN, arg="commentReportSheet", timeout=10000)
                pg.check("#commentReportSheet input[value=abuse]")
                pg.click("#commentReportSheet [data-cm-report-send]")
                pg.wait_for_function("() => (document.querySelector('#commentReportSheet [data-cm-report-say]') || {})"
                                     ".textContent.length > 12", timeout=10000)
                return pg.evaluate("() => document.querySelector('#commentReportSheet [data-cm-report-say]').textContent")

            thanks, err = steps(report)
            rows = db("select kind, target, about_id, reason from social_reports where target = ?", (theo_c or "",))
            apg = juno.pg
            apg.goto(BASE + "/reports")
            apg.wait_for_timeout(700)
            card = apg.evaluate("""(t) => { const c = document.querySelector('[data-rep][data-target="' + t + '"]'); if (!c) return null;
              const a = c.querySelector('.rep-open'); return { kind: c.dataset.kind, who: c.querySelector('.rep-who').innerText,
              words: [...c.querySelectorAll('.rep-words')].map(e => e.textContent),
              link: a ? new URL(a.href).pathname + new URL(a.href).hash : null }; }""", theo_c)
            check("on a drawing, Report this comment sends it into the site's own queue and says thanks; Your Reports' card"
                  " says whose it is and its words, with a link to it on the drawing's page",
                  err is None and thanks == THANKS and rows == [("comment", theo_c, pid_of("theo")[0], "abuse")]
                  and card == {"kind": "comment", "who": "Theo Lind @theo · a comment",
                               "words": ["“Section 26, a mean thing”"], "link": f"/b/{sid}#c-{theo_c}"},
                  f"said {thanks!r}; rows {rows}; card {card}; stopped {err}")
            if card:
                with apg.expect_navigation(timeout=15000):
                    apg.click(f"[data-rep][data-target='{theo_c}'] form[action$=down] button")
            open_drawing(mira.pg, sid)
            others = mira.pg.evaluate(SECTION)
            open_drawing(theo.pg, sid)
            his = theo.pg.evaluate(SECTION)
            mine = next((c for c in his["list"] if c["id"] == theo_c), {})
            state = db("select state from social_reports where target = ?", (theo_c or "",))
            check("Take it down hides a drawing's comment from everybody else at once (neither shown nor counted), keeps"
                  " it and closes its reports; its author sees it, with the note",
                  [c["id"] for c in others["list"]] == [kept_c] and others["count"] == "2" and mine.get("down") == NOTE
                  and his["count"] == "3" and state == [("taken_down",)]
                  and db("select count(*) from social_comments where public_id = ?", (theo_c or "",))[0][0] == 1,
                  f"mira sees {[c['id'] for c in others['list']]} ({others['count']}); theo's own {mine.get('down')!r}"
                  f" ({his['count']}); reports {state}")
            home = row_count(mira.pg, sid) or {}
            none = row_count(mira.pg, bare) or {}
            check("the row under a drawing on its own page counts its comments as its section does (the one taken down"
                  " not counted): the icon and the number, named \"2 comments · Say something\", a button that opens the"
                  " box (the talk cloud answers, as under a post), 44px; a drawing with none, the icon alone, named \"Say"
                  " something\"",
                  home.get("label") == "2 comments · Say something" and home.get("text") == "2" and home.get("icon")
                  and home.get("is") == "button" and home.get("says") and home.get("href") is None
                  and home.get("w", 0) >= 44 and home.get("h", 0) >= 44
                  and none.get("label") == "Say something" and none.get("text") == "" and none.get("icon")
                  and none.get("is") == "button" and none.get("says") and none.get("w", 0) >= 44
                  and none.get("h", 0) >= 44,
                  f"{home}; with none {none}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(26, exc)

    # ------------------------------------------------------------------ 27
    if part(27, "the site's chain on a populated database: a comment is on a post or a drawing, exactly one"):
        try:
            mdb = os.path.join(TMP, "chain-comments.db")
            # The chain's head before comments on drawings (that migration's down_revision).
            BEFORE = "b7d4e2f9a618"

            def chain(*args):
                return subprocess.run([sys.executable, "-m", "alembic", "-c", "social/alembic.ini", *args], cwd=ROOT,
                                      env=dict(os.environ, DATABASE_URL=f"sqlite:///{mdb}"), capture_output=True,
                                      text=True, timeout=180)

            def at(sql, args=()):
                con = sqlite3.connect(mdb)
                try:
                    return con.execute(sql, args).fetchall()
                finally:
                    con.close()

            up1 = chain("upgrade", BEFORE)
            con = sqlite3.connect(mdb)
            then = "2026-11-12 10:00:00"
            for i, h in ((1, "ann"), (2, "bob")):
                con.execute("insert into social_people (id, public_id, handle, handle_key, display_name, user_handle,"
                            " is_admin, session_gen, age_confirmed_at, created_at) values (?, ?, ?, ?, ?, ?, 0, 1, ?, ?)",
                            (i, "site:" + h, h, h, h.title(), bytes([i]) * 32, then, then))
            con.execute("insert into social_posts (id, public_id, person_id, words, skribl_id, created_at)"
                        " values (10, 'P1', 1, 'hi', 'S1', ?)", (then,))
            for row in ((100, "C1", 10, 2, None), (101, "C2", 10, 1, 100), (102, "C3", 99, 2, None)):
                con.execute("insert into social_comments (id, public_id, post_id, person_id, parent_id, words, created_at)"
                            " values (?, ?, ?, ?, ?, 'x', ?)", row + (then,))
            con.commit()
            con.close()
            up2 = chain("upgrade", "head")
            filled = at("select public_id, post_id, drawing_id, owner_id from social_comments order by id")
            # THE COMMENT THREAD (step 1): no data work going up (v309's lesson); a reply from before it keeps an
            # empty answers_id, which the code reads as answering its comment, the first level, as then.
            answered_ = at("select public_id, parent_id, answers_id from social_comments order by id")
            con = sqlite3.connect(mdb)
            took = {}
            for name, post, drawing_id in (("both", 10, "D1"), ("neither", None, None), ("a drawing", None, "D1")):
                try:
                    con.execute("insert into social_comments (public_id, post_id, drawing_id, owner_id, person_id, words,"
                                " created_at) values (?, ?, ?, 1, 2, 'x', ?)", ("N-" + name, post, drawing_id, then))
                    took[name] = True
                except owndb.IntegrityError:
                    took[name] = False
            con.commit()
            con.close()
            check("the site's chain on a database with comments in it: each stays on its post and keeps whose the post is"
                  " (owner_id, from its author); one whose post is not there goes; the database takes a comment on a"
                  " post or on a drawing, never both or neither",
                  up1.returncode == 0 and up2.returncode == 0
                  and filled == [("C1", 10, None, 1), ("C2", 10, None, 1)]
                  and answered_ == [("C1", None, None), ("C2", 100, None)]
                  and took == {"both": False, "neither": False, "a drawing": True},
                  f"up {up1.returncode}/{up2.returncode} {up2.stderr.strip().splitlines()[-1:] if up2.returncode else ''};"
                  f" rows {filled}; answering {answered_}; taken {took}")
            down = chain("downgrade", BEFORE)
            kept = at("select public_id from social_comments order by id")
            notnull = {r[1]: r[3] for r in at("pragma table_info(social_comments)")}
            check("taken back down, the chain deletes the comments on drawings (there is no post for them to be on) and"
                  " keeps every comment on a post, post_id NOT NULL again",
                  down.returncode == 0 and kept == [("C1",), ("C2",)] and notnull.get("post_id") == 1
                  and "drawing_id" not in notnull and "owner_id" not in notnull,
                  f"down {down.returncode} {down.stderr.strip().splitlines()[-1:] if down.returncode else ''};"
                  f" kept {kept}; columns {notnull}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(27, exc)

    # ------------------------------------------------------------------ 28
    if part(28, "a drawing's comments: words at 4.5:1, targets 44px, text fields 16px; phone and desk, light and dark"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            sid = make_drawing(juno, "Section 28, a drawing", seed=281)
            t28 = said_on(theo, sid, "That wave is so good.")
            said_on(juno, sid, "Thank you!", answer_to=t28)
            said_on(mira, sid, "My cat would wave like that")
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, mira, screen=screen, scheme=scheme)
                    open_drawing(cpg, sid)
                    cpg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'start' })")
                    cpg.wait_for_timeout(300)
                    seen[(screen, scheme, "comments")] = cpg.evaluate(READ, "#comments")
                    answer_box(cpg, t28)
                    seen[(screen, scheme, "answering")] = cpg.evaluate(READ, "#comments, #commentBoxSheet")
                    cpg.keyboard.press("Escape")
                    cpg.wait_for_function(GONE, timeout=8000)
                    cpg.wait_for_timeout(200)
                    cpg.click(f"#c-{t28} > .cm-main [data-cm-menu]")
                    cpg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
                    cpg.wait_for_timeout(450)
                    seen[(screen, scheme, "⋯")] = cpg.evaluate(READ, "#commentSheet")
                    cpg.click("#commentSheet [data-cm-act=report]")
                    cpg.wait_for_function(OPEN, arg="commentReportSheet", timeout=10000)
                    cpg.wait_for_timeout(450)
                    seen[(screen, scheme, "report")] = cpg.evaluate(READ, "#commentReportSheet")
                    close_ctx(cctx, cpg)
                    nctx, npg = browser_as(b, None, screen=screen, scheme=scheme)
                    open_drawing(npg, sid)
                    npg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'start' })")
                    npg.wait_for_timeout(300)
                    seen[(screen, scheme, "signed out")] = npg.evaluate(READ, "#comments")
                    npg.click(".cm-say")
                    npg.wait_for_function(OPEN, arg="commentOutSheet", timeout=8000)
                    npg.wait_for_timeout(450)
                    seen[(screen, scheme, "say something?")] = npg.evaluate(READ, "#commentOutSheet")
                    close_ctx(nctx, npg)
            low = [(k, v["low"]) for k, v in seen.items() if v["low"]]
            small = [(k, v["small"]) for k, v in seen.items() if v["small"]]
            fields = [(k, v["fields"]) for k, v in seen.items() if v["fields"]]
            lowest = min((v["lowest"], " ".join(k)) for k, v in seen.items())
            musts = {"comments": ("comments", "Theo Lind", "That wave is so good.", "Reply"), "answering": ("Post",),
                     "signed out": ("comments", "Theo Lind"), "say something?": ("Say something?", "Not now", "Sign in"),
                     "⋯": ("Copy link", "Report this comment"), "report": ("Report this comment",)}
            # "Reply" is spelled out on a desk; a phone shows its icon alone (the comment thread, step 1).
            missing = [(" ".join(k), w) for k, v in seen.items() for w in musts.get(k[2], ())
                       if not (w == "Reply" and k[0] == "phone")
                       and not any(x == w or (len(w) > 3 and x.startswith(w[:24])) for x in v["words"])]
            check("every word in a drawing's comments (their small label, a comment, a reply, the box replying, Reply, \"Say something?\"),"
                  " a comment's ⋯ and its report reads at 4.5:1 or more on what is painted behind it, every control is"
                  " 44px or more each way, every text field 16px: phone and desk, light and dark",
                  not low and not small and not fields and not missing and all(v["read"] >= 1 for v in seen.values()),
                  f"{sum(v['read'] for v in seen.values())} read, the lowest {lowest}; under 4.5: {low[:3]};"
                  f" small: {small[:3]}; fields: {fields[:3]}; not read: {missing[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(28, exc)

    # ------------------------------------------------------------------ 29
    # THE COMMENT BOX IS AN ICON (the owner, Nov 13: "The comment needs to be an
    # icon not a card. It takes up too much room sitting there", "Yes to all").
    if part(29, "the answer bar: its line, where it stands, the box folded away behind it; who is offered it"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 29, a snail", seed=291)
            said(theo, post, "Section 29, so there is a list")
            # What is painted where the line stands, and whether the bar can be
            # reached at all (a desk, the box open over it).
            UNDER = """() => { const a = document.querySelector('.post-page > .ans').getBoundingClientRect(), b = document.querySelector('.ans-bar');
              const e = document.elementFromPoint(a.left + 60, a.top + 22), cs = getComputedStyle(b);
              return { box: !!e && !!e.closest('[data-cm-box]'), bar: !!e && b.contains(e), seen: cs.visibility, solid: +cs.opacity,
                       tabs: [...b.querySelectorAll('button')].filter(x => getComputedStyle(x).visibility === 'visible').length }; }"""
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, theo, screen=screen, scheme=scheme, reduced=True)
                    open_post(cpg, post)
                    cpg.evaluate("() => document.querySelector('.post-page > .post-meta').scrollIntoView({ block: 'center' })")
                    cpg.wait_for_timeout(300)
                    got = {"line": cpg.evaluate(SAYLINE), "box": cpg.evaluate(BOX)}
                    got["focusable"] = cpg.evaluate("""() => { const w = document.querySelector('[data-cm-words]'); w.focus();
                      const f = document.activeElement === w; w.blur(); return f; }""")
                    got["words"] = line_words(cpg)
                    got["read"] = cpg.evaluate(READ, ".ans-bar")
                    if screen == "desk":            # the line becomes the box: the bar unseen under it
                        _, err = steps(lambda: open_box(cpg))
                        cpg.wait_for_timeout(250)
                        got["open"] = dict(cpg.evaluate(UNDER), expanded=(cpg.evaluate(SAYLINE) or {}).get("expanded"), stopped=err)
                        cpg.keyboard.press("Escape")
                        cpg.wait_for_function(GONE, timeout=8000)
                        cpg.wait_for_timeout(350)
                        got["back"] = dict(cpg.evaluate(UNDER), focus=cpg.evaluate("() => document.activeElement.className"))
                    seen[(screen, scheme)] = got
                    close_ctx(cctx, cpg)

            def placed(k, v):
                ln = v["line"]
                if not ln or not (ln["name"] == "Say something…" and ln["tag"] == "BUTTON" and ln["h"] == 44 and ln["font"] == "16px"
                                  and ln["weight"] == "400" and ln["lands"] and ln["seen"] and ln["old"] == 0 and ln["openers"] == 2
                                  and ln["draw"] and ln["draw"] >= 100):
                    return False
                if k[0] == "phone":
                    return ln["fixed"] and abs(ln["onNav"]) <= 0.6 and ln["bar"] == [402, 60] and ln["face"] == 32
                return ln["fixed"] is False and abs(ln["underDate"] - 18) <= 0.6 and ln["bar"][1] == 44 and ln["face"] is None
            check("THE ANSWER BAR, the one place an answer is made: a line that looks like a field and is a button, \"Say"
                  " something…\", 44px tall, its words 16px, every tap point across it landing on it, Draw back beside it,"
                  " and nothing of the old way on the page (no heading's row, no round icon, no \"Say the first thing\"; the"
                  " row's talk cloud the one other thing that opens the same box). A phone: fixed,"
                  " standing on the bottom bar, the screen's width and 60px tall, your face (32px) at its start. A desk: in"
                  " the column, 18px under the date, no face. Light and dark",
                  all(placed(k, v) for k, v in seen.items()),
                  "; ".join(f"{' '.join(k)}: {v['line']}" for k, v in seen.items())[:1200])
            # A phone's fold has no height at all (its bar stands on the bottom bar). A desk's lies in the line's
            # own cell at the line's own height, so that it closes evenly all the way (section 33, "in step
            # whatever their sizes"): it adds no room there, and the line under it still takes every press
            # (`lands`, the row above).
            ok_fold = all(v["box"] and v["box"]["open"] is None and v["line"]["fold"]["home"]
                          and (v["line"]["fold"]["h"] == 0 if k[0] == "phone"
                               else v["line"]["fold"]["h"] == v["line"]["bar"][1] == v["line"]["fold"]["cell"] == 44)
                          and v["line"]["fold"]["seen"] == "hidden" and not v["line"]["fold"]["laid"] and not v["focusable"]
                          and v["line"]["expanded"] == "false" for k, v in seen.items())
            check("the box is folded away until asked for, at home in the bar's own room: no room of its own (a phone: no"
                  " height; a desk: in the line's own cell at the line's own 44px, the cell no taller for it), unseen, not"
                  " laid out at all (so no reader takes its words for shown words), and nothing in it takes focus",
                  ok_fold, "; ".join(f"{' '.join(k)}: box {v['box'] and v['box']['open']}, fold {v['line']['fold']},"
                                     f" focusable {v['focusable']}" for k, v in seen.items()))
            ok_words = all(v["words"]["k"] >= 4.5 and not v["read"]["low"] and not v["read"]["small"]
                           and {"Say something…", "Draw back"} <= set(v["read"]["words"]) for v in seen.values())
            check("its words read at 4.5:1 or more on the line, off the painted pixels, and every word in the bar on what"
                  " is painted behind it; each control 44px or more each way: phone and desk, light and dark",
                  ok_words, "; ".join(f"{' '.join(k)}: {v['words']['k']}, lowest {v['read']['lowest']}, low {v['read']['low']},"
                                      f" small {v['read']['small']}" for k, v in seen.items()))
            desk29 = [v for k, v in seen.items() if k[0] == "desk"]
            check("ON A DESK THE LINE BECOMES THE BOX: open, what is painted where the line stood is the box, and the bar"
                  " under it is unseen and out of reach (not painted, no button of it to tab to), the line saying it is open;"
                  " Esc folds the box away and the bar is back, whole, the line in focus (light and dark)",
                  len(desk29) == 2 and all(v.get("open") and v["open"]["stopped"] is None and v["open"]["box"] and not v["open"]["bar"]
                                           and v["open"]["seen"] == "hidden" and v["open"]["solid"] == 0 and v["open"]["tabs"] == 0
                                           and v["open"]["expanded"] == "true"
                                           and v.get("back") and v["back"]["bar"] and not v["back"]["box"] and v["back"]["seen"] == "visible"
                                           and v["back"]["solid"] == 1 and v["back"]["tabs"] == 2
                                           and v["back"]["focus"].startswith("ans-say cm-say") for v in desk29),
                  json.dumps([{x: v.get(x) for x in ("open", "back")} for v in desk29]))
            # Who is offered it: nobody who may not comment, as the box was not shown to them.
            zed = someone(b, "zed", "Zed Okoro")
            db_write("update social_people set taken_down_at = datetime('now') where handle_key = 'zed'")
            open_post(zed.pg, post)
            zed_icon = zed.pg.evaluate("() => [!!document.querySelector('.cm-say'), !!document.querySelector('[data-cm-new]')]")
            db_write("update social_people set taken_down_at = null where handle_key = 'zed'")
            db_write("update social_posts set taken_down_at = datetime('now') where public_id = ?", (post,))
            open_post(juno.pg, post)
            maker = juno.pg.evaluate("() => [!!document.querySelector('.cm-say'), !!document.querySelector('[data-cm-box]')]")
            db_write("update social_posts set taken_down_at = null where public_id = ?", (post,))
            check("nobody who may not comment is offered it: somebody taken down, or the maker of a post taken down (they"
                  " read its comments, with the note, and no box)",
                  zed_icon == [False, False] and maker == [False, False], f"taken down {zed_icon}; maker {maker}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(29, exc)

    # ------------------------------------------------------------------ 30
    if part(30, "a phone: the box rises on Make's sheet, ready; it goes kindly and keeps the words"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 30, a snail", seed=301)
            said(theo, post, "Section 30, the page under the sheet")
            pctx, ppg = browser_as(b, theo)
            ppg.add_init_script(KEYBOARD)
            open_post(ppg, post)
            ppg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'center' })")
            ppg.wait_for_timeout(300)
            rise = ppg.evaluate(FRAMES, ["document.querySelector('.cm-say').click()",
                                         ["#commentBoxSheet .make-sheet", "[data-cm-list] > .cm .cm-name", "#commentsTitle"],
                                         ["#commentBoxSheet .make-scrim"], 700, 250])
            up = ppg.evaluate(BOX)
            inert = ppg.evaluate("() => ['body > .top', 'body > .nav', '#main'].map(s => document.querySelector(s).hasAttribute('inert'))")
            g_up = glided(track(rise, 0))
            dim = fades_of(rise, 0)
            # (Under its title, the post's own words: something new answers the post, as a reply answers a
            # comment. The talk cloud, B: the owner's yes, Nov 21. Until then a new comment's sheet had no such line.)
            check("a tap on the answer bar's line raises Make's own sheet from the bottom, the box on it: \"Say something to"
                  " Juno\", the post's own words under that in quotes, their face, the field focused and ready (17px), Draw,"
                  " Flip and Post; it glides up (read on every frame) while the page dims, the page under it holding still"
                  " and inert; the line saying it is open",
                  up and up["open"] == "sheet" and up["title"] == "Say something to Juno" and up["quote"] == "“Section 30, a snail”"
                  and up["focus"] and up["font"] == 17 and up["chips"] == ["Draw", "Flip"] and up["post"] == "Post"
                  and up["placeholder"] == "Say something, or draw it…" and up["icon"] == "true"
                  and g_up["ok"] and 150 <= abs(g_up["way"]) and len([o for o in dim if 0.02 < o < 0.98]) >= 3
                  and still_(track(rise, 1)) and still_(track(rise, 2)) and all(inert),
                  f"box {up}; the rise {g_up}; the dimming {dim[:4]}..{dim[-1:]}; the page {glided(track(rise, 1))}; inert {inert}")
            # Put away three ways, each keeping what was typed.
            kept, downs = {}, {}
            for how in ("the dimmed page", "a drag down", "Esc"):
                act = {"the dimmed page": "document.querySelector('#commentBoxSheet .make-scrim').click()",
                       "Esc": "document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))"}.get(how)

                def put_away():        # a sheet that never goes is this row's red, never a stop
                    open_post(ppg, post)
                    open_box(ppg)
                    ppg.fill("[data-cm-words]", f"Typed, then {how}")
                    if act is None:
                        ppg.evaluate(SWIPE, [[12, 40, 90, 160, 220], 60])
                        down = None
                    else:
                        down = glided(track(ppg.evaluate(FRAMES, [act, ["#commentBoxSheet .make-sheet"], [], 600, 250]), 0))
                    ppg.wait_for_function(GONE, timeout=8000)
                    ppg.wait_for_timeout(200)
                    gone = ppg.evaluate("() => ({ inert: !!document.querySelector('#main[inert]'), focus: document.activeElement.className })")
                    open_box(ppg)
                    words_ = ppg.evaluate(BOX)["words"]
                    ppg.keyboard.press("Escape")
                    ppg.wait_for_function(GONE, timeout=8000)
                    return {"words": words_, "gone": gone, "down": down}

                got_, err = steps(put_away)
                got_ = got_ or {"words": None, "gone": {"inert": True, "focus": ""}, "down": {"ok": False}}
                downs[how] = got_.pop("down")
                kept[how] = dict(got_, stopped=err)
            check("a tap on the dimmed page, a drag down or Esc puts it away (gliding down, read on every frame), focus back on"
                  " the bar's line and the page no longer inert; open it again and what was typed is there",
                  all(v["stopped"] is None and v["words"] == f"Typed, then {k}" and not v["gone"]["inert"]
                      and v["gone"]["focus"].startswith("ans-say cm-say") for k, v in kept.items())
                  and all(g is None or g["ok"] for g in downs.values()),
                  f"{kept}; going down {downs}")
            # ON A PHONE'S KEYBOARD its box rides above it and ITS PAPER RUNS DOWN BEHIND IT, as the composer's does
            # (the owner's picture of the Make sheet, Nov 20: no strip of the page under a sheet; stood in: this box
            # has no phone keyboard). Where the paper ends, where the box ends, and what is painted where the
            # keyboard is, at three heights of its band: the sheet's own paper, never the page (a rect is not a paint).
            ON_KB30 = """() => { const w = document.querySelector('#commentBoxSheet'), s = w.querySelector('.make-sheet'), r = s.getBoundingClientRect(),
              scrim = w.querySelector('.make-scrim'), kb = Math.round(innerHeight - visualViewport.height);
              const box = s.querySelector('.cm-box').getBoundingClientRect(), f = document.querySelector('[data-cm-words]').getBoundingClientRect();
              const band = kb > 20 ? [0.08, 0.5, 0.94].map(p => { const at = document.elementFromPoint(innerWidth / 2, Math.round(innerHeight - kb + kb * p));
                return at && s.contains(at) ? 'paper' : at === scrim ? 'the dimmed page' : at ? 'the page' : 'nothing'; }) : [];
              return { paper: Math.round(r.bottom), box: Math.round(box.bottom), field: Math.round(f.bottom), top: Math.round(f.top), floor: innerHeight - kb, band }; }"""
            open_post(ppg, post)
            open_box(ppg)
            before_kb = ppg.evaluate(ON_KB30)
            ppg.evaluate("() => window.__keyboard(336)")
            ppg.wait_for_timeout(500)
            on_kb = ppg.evaluate(ON_KB30)
            ppg.evaluate("() => window.__keyboard(0)")
            ppg.wait_for_timeout(500)
            off_kb = ppg.evaluate(ON_KB30)
            ppg.evaluate("() => window.__keyboard(300, 2)")
            ppg.wait_for_timeout(500)
            zoomed = ppg.evaluate(ON_KB30)
            ppg.evaluate("() => window.__keyboard(0)")
            close_ctx(pctx, ppg)
            check("ON A PHONE'S KEYBOARD THE SHEET'S PAPER RUNS DOWN BEHIND IT, as the composer's: the paper still ends at the"
                  " screen's foot, and what is painted where the keyboard is, top, middle and bottom, is the sheet's own"
                  " paper, never the page; its box rides 14px above the keyboard as it sat above the screen's foot, its"
                  " field in view; it goes back down with the keyboard; a pinch's zoom is no keyboard (a stand-in visual"
                  " viewport: this box has no phone keyboard)",
                  before_kb["paper"] == 874 and before_kb["box"] == 860
                  and on_kb["paper"] == 874 and on_kb["band"] == ["paper", "paper", "paper"]
                  and abs(on_kb["box"] - (on_kb["floor"] - 14)) <= 1 and on_kb["field"] < on_kb["floor"]
                  and off_kb["paper"] == 874 and off_kb["box"] == 860 and zoomed["box"] == 860,
                  f"before {before_kb}; on a 336px keyboard {on_kb}; after {off_kb}; zoomed {zoomed}")
            # A keyboard that passes through a size and says nothing once it rests (the owner's iPhone, Nov 14).
            qctx, qpg = browser_as(b, theo)
            qpg.add_init_script(KEYBOARD)
            open_post(qpg, post)
            open_box(qpg)
            qpg.evaluate("() => window.__keyboard(780)")
            qpg.wait_for_timeout(450)
            passing = qpg.evaluate(ON_KB30)
            qpg.evaluate("() => window.__keyboardQuiet(336)")
            qpg.wait_for_timeout(2400)
            rests = qpg.evaluate(ON_KB30)
            qpg.evaluate("() => window.__keyboard(0)")
            close_ctx(qctx, qpg)
            check("a keyboard that passes through a size and says nothing once it rests: meanwhile the sheet's own paper is"
                  " painted all the way down where the keyboard says it is, to the screen's foot (never the page); and"
                  " then, with no word from the keyboard, its box rides above where the keyboard rests (the owner's iPhone,"
                  " Nov 14; stood in)",
                  passing["paper"] == 874 and passing["band"] == ["paper", "paper", "paper"]
                  and rests["paper"] == 874 and abs(rests["box"] - (rests["floor"] - 14)) <= 1 and rests["field"] < rests["floor"]
                  and rests["band"] == ["paper", "paper", "paper"],
                  f"passing through 780px: {passing}; at rest on 336px: {rests}")
            # Chrome on an iPhone: the page itself shrinks for the keyboard after the visual viewport did, saying
            # nothing; the keyboard is not to be taken off twice (read after the second reading's timers).
            qctx, qpg = browser_as(b, theo)
            qpg.add_init_script(KEYBOARD)
            open_post(qpg, post)
            open_box(qpg)
            qpg.evaluate("() => window.__keyboard(336)")
            qpg.wait_for_timeout(2600)
            qpg.set_viewport_size({"width": 402, "height": 874 - 336})
            qpg.wait_for_timeout(700)
            chrome = qpg.evaluate("""() => { const s = document.querySelector('#commentBoxSheet .make-sheet').getBoundingClientRect(),
              w = document.querySelector('[data-cm-words]').getBoundingClientRect();
              return { bottom: Math.round(s.bottom), field: Math.round(w.bottom), top: Math.round(w.top), floor: innerHeight }; }""")
            close_ctx(qctx, qpg)
            check("Chrome on an iPhone, where the page itself shrinks for the keyboard after the visual viewport did, saying"
                  " nothing: the keyboard is taken off once, the sheet's foot on it and its field in view (the owner's"
                  " screenshots, Nov 14; stood in)",
                  abs(chrome["bottom"] - chrome["floor"]) <= 1 and 0 <= chrome["top"] and chrome["field"] < chrome["floor"],
                  f"page shrunk to {chrome['floor']}: {chrome}")
            # No hop on the way: the sheet's foot, read on every frame, never above the keyboard.
            qctx, qpg = browser_as(b, theo)
            qpg.add_init_script(KEYBOARD)
            open_post(qpg, post)
            open_box(qpg)
            qpg.wait_for_timeout(2600)
            qpg.evaluate("""() => { const s = document.querySelector('#commentBoxSheet .make-sheet'), bx = s.querySelector('.cm-box'), t0 = performance.now(); window.__feet = [];
              (function f() { window.__feet.push([Math.round(performance.now() - t0), Math.round(s.getBoundingClientRect().bottom), innerHeight, Math.round(bx.getBoundingClientRect().bottom)]);
                if (performance.now() - t0 < 1200) requestAnimationFrame(f); })(); }""")
            qpg.evaluate("() => window.__keyboard(336)")
            qpg.wait_for_timeout(60)
            qpg.set_viewport_size({"width": 402, "height": 874 - 336})
            qpg.wait_for_timeout(1300)
            feet = qpg.evaluate("() => window.__feet")
            close_ctx(qctx, qpg)
            line = 874 - 336
            above = [f for f in feet if f[1] < line - 2 or f[3] < line - 14 - 2]
            check("no hop on the way: Chrome shrinking the page a moment after the visual viewport, the sheet's paper and"
                  " its box, read on every frame, never rise above where they rest on the keyboard (the box 14px over its"
                  " line), and rest there (stood in)",
                  len(feet) >= 30 and not above and feet and abs(feet[-1][1] - line) <= 1 and abs(feet[-1][3] - (line - 14)) <= 1,
                  f"{len(feet)} frames; above the keyboard's line ({line}) or the box above {line - 14}: {above[:6]}; last {feet[-1:] if feet else None}")
            # Draw over the sheet: the Pad rises above it and goes; the page behind stays inert under the sheet.
            dctx, dpg = browser_as(b, theo)
            open_post(dpg, post)

            def pad_over():
                open_box(dpg)
                dpg.click("[data-cm-open=pad]", timeout=8000)
                fr = editor_frame(dpg, "skribl-pad")
                # ASKED OF THE PAGE, NOT OF A CLOCK: the Pad hears its × once the page over it says it is ready (a ×
                # pressed before that did nothing, and the row read the Pad still up 800 ms later: red twice in a
                # dozen runs, on this machine, Nov 20); and it has gone when the page says it is hidden. Neither
                # happening is this row's red, said as what stopped it.
                dpg.wait_for_function("() => document.getElementById('commentPad').classList.contains('is-ready')", timeout=30000)
                if fr:
                    fr.click("#composeCloseBtn", timeout=8000)
                dpg.wait_for_function("() => document.getElementById('commentPad').hidden", timeout=8000)
                dpg.wait_for_timeout(200)
                return dpg.evaluate("""() => ({ sheet: document.getElementById('commentBoxSheet').classList.contains('is-open'),
                  inert: ['body > .top', 'body > .nav', '#main'].map(s => document.querySelector(s).hasAttribute('inert')),
                  pad: document.getElementById('commentPad').hidden, focus: document.activeElement.textContent.trim() })""")

            got, err = steps(pad_over)
            close_ctx(dctx, dpg)
            check("Draw on the sheet opens the Pad over it; closed, the sheet is still there with focus back on Draw, and the page"
                  " behind it is still inert (the editor gives back only what it made inert)",
                  err is None and got.get("sheet") and got.get("inert") == [True, True, True] and got.get("pad")
                  and got.get("focus") == "Draw", f"{got}; stopped {err}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(30, exc)

    # ------------------------------------------------------------------ 31
    if part(31, "a desk: the line becomes the box, gliding open in its place; it folds away kindly and keeps the words"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 31, a snail", seed=311)
            said(theo, post, "Section 31, the comment under the box")
            dctx, dpg = browser_as(b, theo, "desk")
            open_post(dpg, post)
            # THE LINE BECOMES THE BOX (the Calm Post Page, Nov 20): the two share
            # one room, so the box glides open over the line while the line fades
            # away under it, and what is under them moves by the difference: the
            # box's room less the line's 44px.
            opened = dpg.evaluate(FRAMES, ["document.querySelector('.cm-say').click()",
                                           ["[data-cm-list] > .cm .cm-name", ".post-page > .post-meta", ".post-page > .post-art"],
                                           ["[data-cm-box]", ".ans-bar"], 700, 250])
            there = dpg.evaluate(BOX)
            g_open = glided(track(opened, 0))
            ops = fades_of(opened, 0)
            bar_ops = fades_of(opened, 1)
            room = dpg.evaluate("() => Math.round(document.querySelector('[data-cm-fold]').getBoundingClientRect().height * 100) / 100")
            want = box_room(dpg)
            check("a click on the bar's line glides the box open in the line's own place: the comments under it slide down by"
                  " the difference (read on every frame: the box's room, 136px, or a line more where a wider font puts Post"
                  " on the next, less the line's 44) while the box fades in and the line fades away under it, never coming"
                  " back; nothing above it moving; the field focused, the line saying it is open",
                  there and there["open"] == "home" and there["focus"] and there["icon"] == "true" and there["font"] == 17
                  and g_open["ok"] and abs(g_open["way"] - (room - 44)) <= 1 and room == want
                  and len([o for o in ops if 0.02 < o < 0.98]) >= 3 and ops[-1] == 1
                  and bar_ops and bar_ops[0] == 1 and bar_ops[-1] == 0 and all(y <= x for x, y in zip(bar_ops, bar_ops[1:]))
                  and still_(track(opened, 1)) and still_(track(opened, 2)),
                  f"box {there}; the room {room} (the box's {want}); the comments {g_open}; the box's fade {ops[:5]}..; the"
                  f" line's {bar_ops[:6]}..{bar_ops[-1:]}; the date {glided(track(opened, 1))}")
            folds = {}
            for how in ("Esc", "a press elsewhere"):
                act = {"Esc": "document.querySelector('[data-cm-words]').focus();"
                              " document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape', bubbles: true }))",
                       "a press elsewhere": "document.querySelector('.post-page > .post-meta').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))"}[how]

                def fold_away():       # a fold that never goes is this row's red, never a stop
                    open_post(dpg, post)
                    open_box(dpg)
                    dpg.fill("[data-cm-words]", f"Typed, then {how}")
                    room_ = box_room(dpg)
                    fr = dpg.evaluate(FRAMES, [act, ["[data-cm-list] > .cm .cm-name"], ["[data-cm-box]", ".ans-bar"], 600, 250])
                    dpg.wait_for_function(GONE, timeout=8000)
                    after_ = dpg.evaluate("""() => { const b = document.querySelector('.ans-bar'), cs = getComputedStyle(b);
                      return { icon: document.querySelector('.cm-say').getAttribute('aria-expanded'), focus: document.activeElement.className,
                               bar: cs.visibility === 'visible' && +cs.opacity === 1 }; }""")
                    open_box(dpg)
                    words_ = dpg.evaluate(BOX)["words"]
                    dpg.keyboard.press("Escape")
                    dpg.wait_for_function(GONE, timeout=8000)
                    bar_ = fades_of(fr, 1)
                    return {"g": glided(track(fr, 0)), "icon": after_["icon"], "focus": after_["focus"], "words": words_,
                            "room": room_, "bar": after_["bar"], "line": bool(bar_) and all(y >= x for x, y in zip(bar_, bar_[1:]))}

                got_, err = steps(fold_away)
                folds[how] = dict(got_ or {"g": {"ok": False, "way": 0}, "icon": None, "focus": "", "words": None, "room": 136,
                                           "bar": False, "line": False}, stopped=err)
            check("Esc (focus back on the bar's line) or a press anywhere else folds it away, the comments sliding back up by"
                  " the same difference (read on every frame) while the line fades back, never dimming again on the way, and"
                  " is whole at the end, saying it is closed; open it again and what was typed is there",
                  all(v["stopped"] is None and v["g"]["ok"] and abs(v["g"]["way"] + (v["room"] - 44)) <= 1 and v["icon"] == "false"
                      and v["bar"] and v["line"] and v["words"] == f"Typed, then {k}" for k, v in folds.items())
                  and folds["Esc"]["focus"].startswith("ans-say cm-say"),
                  f"{folds}")
            # Draw opens the Pad over the page with the box open, and the Pad is not "elsewhere": a press on it leaves the
            # box open, and its × puts the Pad away with the box still open. On a desk the Pad fills the window since Nov 26
            # (Room for the Drawer), nothing beside it, and a press inside it never reaches the page: so the page's own
            # view of a press on the Pad, its overlay pressed, is what is pressed. (It was a click at the window's edge,
            # beside the Pad's card, which lands in the editor now.)
            def pad_kept():
                open_post(dpg, post)
                open_box(dpg)
                dpg.click("[data-cm-open=pad]", timeout=8000)
                fr = editor_frame(dpg, "skribl-pad")
                dpg.evaluate("() => document.getElementById('commentPad').dispatchEvent(new PointerEvent('pointerdown', { bubbles: true }))")
                dpg.wait_for_timeout(300)
                pressed = {"box": dpg.evaluate(BOX)["open"], "pad": dpg.evaluate("() => document.getElementById('commentPad').hidden")}
                fr.click("#composeCloseBtn", timeout=8000)
                dpg.wait_for_timeout(800)
                return {"frame": bool(fr), "pressed": pressed, "box": dpg.evaluate(BOX)["open"],
                        "pad": dpg.evaluate("() => document.getElementById('commentPad').hidden")}

            got, err = steps(pad_kept)
            close_ctx(dctx, dpg)
            check("a press on the Pad (opened by Draw in the box) leaves the box open under it, and its × puts the Pad away with"
                  " the box still open: the editor over the page is not \"elsewhere\"",
                  err is None and got.get("frame") and (got.get("pressed") or {}).get("box") == "home"
                  and (got.get("pressed") or {}).get("pad") is False and got.get("box") == "home" and got.get("pad") is True,
                  f"{got}; stopped {err}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(31, exc)

    # ------------------------------------------------------------------ 32
    if part(32, "Reply opens the same box: a phone's sheet says whom and what; a desk's opens under the conversation"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 32, a snail", seed=321)
            theo_c = said(theo, post, "Ha, I counted too.\nAll three on each side.")
            other = said(mira, post, "Section 32, another conversation")
            pg = mira.pg
            open_post(pg, post)
            went = pg.evaluate(ANSWER_AND_WATCH, theo_c)
            sheet = pg.evaluate(BOX)
            check("on a phone, Reply raises the sheet titled \"Reply to Theo\", Theo's words in a line under it (in quotes, one"
                  " line), the field saying \"Reply to Theo…\" and focused; the comment replied to does not move, the sheet glides up",
                  sheet["open"] == "sheet" and sheet["title"] == "Reply to Theo" and sheet["quote"] == "“Ha, I counted too. All three on each side.”"
                  and sheet["placeholder"] == "Reply to Theo…" and sheet["label"] == "Reply to Theo" and went["focus"]
                  and went["pressed"] == "true" and sheet["icon"] == "false"
                  and all(abs(f["dy"]) <= 0.5 for f in went["frames"]) and glided([f["sheet"] for f in went["frames"]])["ok"],
                  f"{sheet}; the comment {[f['dy'] for f in went['frames']][:3]}..; the sheet {glided([f['sheet'] for f in went['frames']])}")
            quote_line = pg.evaluate("""() => { const q = document.querySelector('[data-cm-quote]'), c = getComputedStyle(q);
              return { lines: Math.round(q.getBoundingClientRect().height / parseFloat(c.lineHeight)), wrap: c.whiteSpace, cut: c.textOverflow }; }""")
            pg.keyboard.press("Escape")
            pg.wait_for_function(GONE, timeout=8000)
            open_box(pg)
            home_again = pg.evaluate(BOX)
            pg.keyboard.press("Escape")
            pg.wait_for_function(GONE, timeout=8000)
            check("its words stay one line, cut short with an ellipsis when long; the bar's line opens it as \"Say something to Juno\""
                  " again, its field back to \"Say something, or draw it…\", and what it answers the post's own words again",
                  quote_line == {"lines": 1, "wrap": "nowrap", "cut": "ellipsis"} and home_again["title"] == "Say something to Juno"
                  and home_again["quote"] == "“Section 32, a snail”" and home_again["placeholder"] == "Say something, or draw it…",
                  f"quote {quote_line}; again {home_again}")
            # A desk: under the conversation, as today; open in the bar's place first, it folds there (the comments
            # rising by the box's room less the line's 44px, the line coming back), then opens under the conversation.
            dctx, dpg = browser_as(b, mira, "desk")
            open_post(dpg, post)
            open_box(dpg)
            moved = dpg.evaluate(FRAMES, [f"document.querySelector('#c-{theo_c} > .cm-main [data-cm-answer]').click()",
                                          [f"#c-{theo_c} > .cm-main .cm-name", f"#c-{other} > .cm-main .cm-name"], ["[data-cm-box]"], 1300])
            under = dpg.evaluate(BOX)
            want = box_room(dpg)
            ops = fades_of(moved, 0)
            g_theo, g_other = glided(track(moved, 0)), glided(track(moved, 1))
            check("on a desk, Reply opens it under that conversation (\"Reply to Theo…\"); open in the bar's place first, it"
                  " folds away there and then glides open under the conversation, every move a glide (read on every frame),"
                  " the box fading out and in",
                  under["open"] == "under" and under["under"] == theo_c and under["placeholder"] == "Reply to Theo…" and under["focus"]
                  and g_theo["ok"] and abs(g_theo["way"] + (want - 44)) <= 1 and (g_other["ok"] or still_(track(moved, 1)))
                  and min(ops) == 0 and ops[-1] == 1 and len([o for o in ops if 0.02 < o < 0.98]) >= 4,
                  f"{under}; Theo's {g_theo}; the next conversation {g_other}; the box {ops[:3]}..{min(ops)}..{ops[-1]}")
            again, err = steps(lambda: (dpg.click(f"#c-{theo_c} > .cm-main [data-cm-answer]"),
                                        dpg.wait_for_function(GONE, timeout=8000), dpg.evaluate(BOX))[-1])
            check("Reply again folds it away, home and unseen",
                  err is None and again["open"] is None and again["home"], f"{again}; stopped {err}")
            if err is not None:
                open_post(dpg, post)
            long_c = said(theo, post, "Section 32, a long thread")
            for k in range(7):
                said(juno if k % 2 else mira, post, f"Section 32, answer {k} in a long thread, long enough to take two lines",
                     answer_to=long_c)
            for k in range(8):         # newer ones over it (newest first), so it sits low on the page
                said(juno, post, f"Section 32, newer {k}, so the comment sits low")
            open_post(dpg, post)
            # Its foot at the screen's: the box opens below what the screen shows.
            dpg.evaluate("(id) => { const r = document.getElementById('c-' + id).getBoundingClientRect(); window.scrollBy(0, r.bottom - innerHeight + 24); }", long_c)
            dpg.wait_for_timeout(300)
            far = dpg.evaluate(ANSWER_AND_WATCH, long_c)
            g = glide(far)
            close_ctx(dctx, dpg)
            check("on a desk, under a comment at the screen's foot (7 replies under it, its tree closed), the box opens there,"
                  " below what the screen shows, and the page glides down to it (several frames, none carrying three"
                  " quarters of the way), the comment not jumping as it opens",
                  steady(far) and g["way"] > 60, f"the move {far['now']}px; then {g}; in view {far['seen']}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(32, exc)

    # ------------------------------------------------------------------ 33
    if part(33, "posted: the box goes as the comment comes, glowing a moment; on a desk in step"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            mira = someone(b, "mira", "Mira Okafor")
            post = make_post(juno, "Section 33, a snail", seed=331)
            said(theo, post, "Section 33, the comment that was first")
            got = {}
            for screen in ("phone", "desk"):
                cctx, cpg = browser_as(b, mira, screen)
                open_post(cpg, post)
                cpg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'center' })")
                cpg.wait_for_timeout(300)
                open_box(cpg)
                cpg.fill("[data-cm-words]", f"Section 33 on a {screen}: her tail is a question mark. What is she asking?")
                w = cpg.evaluate(POSTED, [1800])
                cpg.wait_for_timeout(2200)
                got[screen] = {"w": w, "box": cpg.evaluate(BOX), "after": cpg.evaluate(SECTION),
                               "glow": cpg.evaluate("(id) => document.getElementById(id).classList.contains('is-landed')", w["id"])}
                close_ctx(cctx, cpg)
            ok, why_ = True, []
            for screen, v in got.items():
                w = v["w"]
                g_old, g_new = in_step(w["old"]), glided(w["new"])
                want = {"posted, at the top": bool(w["id"]) and w["first"] == w["id"],
                        "counted": v["after"]["count"] in ("2", "3"),
                        "glowing in the tint": bool(w["glow"]) and w["glow"][0] and w["tint"] == TINT["light"],
                        "the tint fading": w["fade"] >= 10 and not v["glow"],
                        "fading in": len([o for o in w["ops"] if 0.02 < o < 0.98]) >= 3 and w["ops"][-1] == 1,
                        "the box gone and emptied": v["box"]["open"] is None and v["box"]["words"] == "",
                        "focus on the bar's line": w["focus"] == "ans-say cm-say",
                        "what was under it, a glide": g_old["ok"],
                        "the box not changing on its way": not w["step"],
                        "Post says Posting": w["label"] == "Posting…" and not w["line"]}
                if screen == "desk":
                    # The box folds away in the bar's place, above the comments: the
                    # list rises by the box's room less the line's 44px while the new
                    # comment opens its own room at its top, and rests 10px under the label.
                    want["in step, as the box folds away"] = (g_new["ok"] and abs(g_new["way"] + (w["room"] - 44)) <= 1.5
                                                              and abs(w["new"][-1] - w["under_head"]) <= 1)
                else:
                    want["the sheet gliding down"] = glided(w["sheet"])["ok"] and still_(w["new"])
                ok = ok and all(want.values())
                why_.append(f"{screen}: not {[k for k, x in want.items() if not x]}; the old first {g_old}; the new {g_new}"
                            f" (the box's room {w['room']}); sheet {glided(w['sheet']) if w['sheet'] else None}; fade in"
                            f" {w['ops'][:4]}..{w['ops'][-1:]}; the tint {w['tint']}, fading {w['fade']} frames; Post said"
                            f" {w['label']!r}, a line {w['line']}, a step {w['step']}; box {v['box']['open']} {v['box']['words']!r};"
                            f" focus {w['focus']}; it arrived {w['waited']}ms after the press")
            check("posted, the box goes (a phone's sheet glides down; a desk's fold folds away in the bar's place, the line"
                  " back, in step with the comment opening its room at the top of the list) and the comment sits at the top,"
                  " fading in and glowing in the landing's tint, which fades; what was under it moves only as a glide (read on"
                  " every frame); Post says \"Posting…\" meanwhile and no line grows the box; the box is emptied once it has"
                  " gone; focus on the bar's line",
                  ok, " | ".join(why_))
            # IN STEP WHATEVER THEIR SIZES (main's run on the calm post page, Nov 20: red on both databases, on a
            # runner whose type made the box 50px taller than this one's). A TALL BOX AND A SHORT COMMENT, as
            # anybody makes them: blank lines typed under the words grow the box and are no part of the comment.
            # The box's room less the line's 44px is then well over the comment's own, the list ends higher than
            # it started, and it must get there without ever going past: the fold closes evenly to the line's
            # height for the whole glide, as the comment opens its room.
            cctx, cpg = browser_as(b, mira, "desk")
            open_post(cpg, post)
            cpg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'center' })")
            cpg.wait_for_timeout(300)
            open_box(cpg)
            cpg.fill("[data-cm-words]", "Section 33, short." + "\n" * 6)
            cpg.wait_for_timeout(250)
            tall = cpg.evaluate(POSTED, [1800])
            cpg.wait_for_timeout(1200)
            tall_words = db("select words from social_comments where public_id = ?", ((tall["id"] or "")[2:],))
            close_ctx(cctx, cpg)
            t_old, t_new = in_step(tall["old"]), glided(tall["new"])
            check("...and IN STEP WHATEVER THEIR SIZES, on a desk: a tall box (blank lines typed under the words, which"
                  " are no part of the comment) and the short comment it posts; the list under it ends higher than it"
                  " started and glides there, never going past where it comes to rest and never back (read on every"
                  " frame), as the new comment rises by the box's room less the line's 44px",
                  bool(tall["id"]) and tall_words == [("Section 33, short.",)] and tall["room"] >= 250
                  and t_old["ok"] and t_old["way"] <= -20 and t_old["out"] == 0 and not t_old["back"]
                  and t_new["ok"] and abs(t_new["way"] + (tall["room"] - 44)) <= 1.5,
                  f"the box's room {tall['room']}; the old first {t_old}; the new {t_new}; kept {tall_words}")
            # An answer posted on a desk: under its comment, the fold folding away there in step.
            dctx, dpg = browser_as(b, mira, "desk")
            open_post(dpg, post)
            top_c = db("select public_id from social_comments where words = 'Section 33, the comment that was first'")[0][0]
            answer_box(dpg, top_c)
            dpg.fill("[data-cm-words]", "Section 33, an answer from a desk")
            w = dpg.evaluate(PAST_AND_WATCH, top_c)
            went_home, err33 = steps(lambda: dpg.wait_for_function(GONE, timeout=8000))
            focus = dpg.evaluate("(id) => { const a = document.activeElement, ch = document.querySelector('#c-' + id + ' > .cm-chain');"
                                 " return !!a && a.hasAttribute('data-cm-answer') && !!ch && ch.contains(a); }", top_c)
            close_ctx(dctx, dpg)
            check("a reply posted on a desk to a comment with none continues its conversation, right under it (Bluesky's"
                  " way), its count saying 1; the fold folds away under the comment and goes home; focus on the new"
                  " reply's Reply",
                  w["more"] == [None, "1"] and w["new"] == 1 and err33 is None and focus,
                  f"{w}; home {err33 is None}; focus {focus}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(33, exc)

    # ------------------------------------------------------------------ 34
    if part(34, "signed out the bar's line raises Say something?; signed in it comes back open; nothing at none"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 34, a snail", seed=341)
            said(theo, post, "Section 34, readable signed out")
            nctx, npg = browser_as(b, None)
            open_post(npg, post)
            line = npg.evaluate(SAYLINE)

            def out_sheet():          # no line, or no sheet, is this row's red, never a stop
                npg.click(".cm-say", timeout=8000)
                npg.wait_for_function(OPEN, arg="commentOutSheet", timeout=8000)
                npg.wait_for_timeout(450)
                o = npg.evaluate(OUT_SHEET)
                npg.click("#commentOutSheet .post-sheet-acts [data-make-close]", timeout=8000)
                npg.wait_for_timeout(500)
                return o, npg.evaluate("() => ({ open: document.getElementById('commentOutSheet').classList.contains('is-open'), focus: document.activeElement.className })")

            got_, err34 = steps(out_sheet)
            out, shut = got_ or ({"open": False, "title": None, "lede": None, "acts": [], "path": None, "next": None,
                                  "focus": None, "old": None}, {"open": True, "focus": ""})
            close_ctx(nctx, npg)
            check("signed out, the answer bar's line is there all the same (\"Say something…\", a dialog; no face and no Draw"
                  " back beside it, so it runs the bar's width); a tap raises a small sheet like the heart's: \"Say something?\","
                  " \"Sign in, and you can reply to Juno in words or with a drawing.\", Not now and Sign in, which comes back to"
                  " this post with the box open (#say); Not now puts it away, focus back on the line; no \"Sign in to answer\""
                  " anywhere",
                  line and line["name"] == "Say something…" and line["popup"] == "dialog" and line["controls"] == "commentOutSheet"
                  and line["face"] is None and line["draw"] is None and line["w"] == 370
                  and out["open"] and out["title"] == "Say something?"
                  and out["lede"] == "Sign in, and you can reply to Juno in words or with a drawing."
                  and out["acts"] == ["Not now", "Sign in"] and out["path"] == "/signin"
                  and out["next"] == f"/p/{post}#say" and out["focus"] == "Not now" and not out["old"]
                  and not shut["open"] and shut["focus"].startswith("ans-say cm-say"),
                  f"line {line and {k: line[k] for k in ('name', 'popup', 'controls', 'face', 'draw', 'w')}}; sheet {out};"
                  f" after Not now {shut}; stopped {err34}")
            # Signed in from there: back on the post with the box open, nothing posted, the address without #say.
            before = db("select count(*) from social_comments")[0][0]
            back = {}
            for screen in ("phone", "desk"):
                cctx, cpg = browser_as(b, theo, screen)
                cpg.goto(BASE + "/signin?next=" + urllib.parse.quote(f"/p/{post}#say", safe="/"))
                cpg.wait_for_function("() => document.readyState === 'complete' && !!document.querySelector('[data-comments]')", timeout=15000)
                _, err = steps(lambda: cpg.wait_for_function(BOX_STILL, timeout=8000))
                back[screen] = {"box": cpg.evaluate(BOX), "url": cpg.evaluate("() => location.pathname + location.hash"), "stopped": err}
                close_ctx(cctx, cpg)
            check("signed in from it, the post comes back with the box open and ready (a phone's sheet, a desk's fold), its field"
                  " focused, nothing posted, and the address without its #say",
                  all(v["box"]["open"] == ("sheet" if k == "phone" else "home") and v["box"]["focus"] and v["url"] == f"/p/{post}"
                      for k, v in back.items()) and db("select count(*) from social_comments")[0][0] == before,
                  f"{back}; comments {before} -> {db('select count(*) from social_comments')[0][0]}")
            # AT NONE THERE IS NOTHING WHERE THE COMMENTS WILL BE (the Calm Post
            # Page; the owner, Nov 20, of a post nobody had answered: "It seems busy
            # and disorganized ... I don't want anything to ever look busy and
            # confusing"). Until then a bold "Comments" stood over "Say the first
            # thing": a heading over nothing, and the box offered a third time. The
            # one way in is the bar's line; and THE ROW'S TALK CLOUD ANSWERS (the
            # owner's yes to the mock's B, Nov 21, of Bluesky's reply screen beside
            # this page: "Is that what we're going for?"). Under a comment the cloud
            # meant "answer this" and under a post "go and look at the comments" (it
            # opened the box only when there were none to go down to); it means one
            # thing now. It is a button that opens what the bar's line opens, with
            # comments there or none: a phone's sheet says whom, the post's own words
            # under that, and the page under it has not moved; a desk's box opens in
            # the line's place; signed out, "Say something?".
            quiet = make_post(juno, "Section 34, nobody has said anything yet", seed=342)
            CLOUD34 = ".post-page > .post-row .post-count[data-cm-new]"
            NONE = """() => { const sec = document.getElementById('comments'), page = document.querySelector('.post-page');
              const cloud = page.querySelector(':scope > .post-row .post-count[data-cm-new]'), link = page.querySelector(':scope > .post-row a.post-count');
              return { first: document.querySelectorAll('[data-cm-first], .cm-first, .cm-first-fold').length,
                       headings: [...page.querySelectorAll('h2')].filter(e => e.getClientRects().length).map(e => e.innerText.trim()),
                       room: Math.round(sec.getBoundingClientRect().height * 10) / 10, cloud: cloud ? cloud.getAttribute('aria-label') : null,
                       n: cloud && cloud.querySelector('span') ? cloud.querySelector('span').textContent : null,
                       is: cloud ? cloud.tagName.toLowerCase() : null, opens: cloud ? cloud.getAttribute('aria-controls') : null, link: !!link }; }"""
            got = {}
            for key, who, screen, on in (("phone", theo, "phone", quiet), ("desk", theo, "desk", quiet), ("signed out", None, "phone", quiet),
                                         ("with one", theo, "phone", post)):
                cctx, cpg = browser_as(b, who, screen)
                open_post(cpg, on)
                none = cpg.evaluate(NONE)
                err = None
                try:
                    cpg.locator(CLOUD34).scroll_into_view_if_needed(timeout=8000)
                    cpg.wait_for_timeout(250)
                    y0 = cpg.evaluate("() => Math.round(scrollY)")
                    (cpg.tap if screen == "phone" else cpg.click)(CLOUD34, timeout=8000)
                    if who is not None:
                        cpg.wait_for_function(BOX_STILL, timeout=8000)
                    else:
                        cpg.wait_for_timeout(700)
                except Exception as exc:  # noqa: BLE001 -- no cloud to press, or no box, is this row's red, never a stop
                    err, y0 = str(exc).splitlines()[0][:140], None
                got[key] = {"none": none, "opened": cpg.evaluate(BOX), "at": cpg.evaluate("() => location.pathname + location.hash"),
                            "out": cpg.evaluate("() => { const w = document.getElementById('commentOutSheet'); return !!w && w.classList.contains('is-open'); }"),
                            "moved": None if y0 is None else cpg.evaluate("() => Math.round(scrollY)") - y0, "stopped": err}
                if who is not None and err is None:
                    cpg.keyboard.press("Escape")
                    cpg.wait_for_function(GONE, timeout=8000)
                    cpg.wait_for_timeout(350)
                    got[key]["focus"] = cpg.evaluate("() => document.activeElement.className")
                close_ctx(cctx, cpg)
            bare = {"first": 0, "headings": [], "room": 0, "cloud": "Say something", "n": None, "is": "button", "link": False}
            check("with nothing said yet there is nothing where the comments will be: no \"Say the first thing\", no heading, no"
                  " label, no room taken (a phone, a desk, signed out); and the row's talk cloud answers: a button named \"Say"
                  " something\" (with a comment there, \"1 comment · Say something\") that opens the box as the bar's line"
                  " does, comments or none: a phone's sheet, \"Say something to Juno\", the post's own words under that, the"
                  " page under it where it was; a desk's box in the line's place; the address as it was, and Esc giving focus"
                  " back to the cloud that was pressed; signed out it is named as opening \"Say something?\" and raises it",
                  all({x: got[k]["none"][x] for x in bare} == bare for k in ("phone", "desk", "signed out"))
                  and got["phone"]["none"]["opens"] == "commentBoxSheet" and got["signed out"]["none"]["opens"] == "commentOutSheet"
                  and all(got[k]["stopped"] is None and got[k]["at"] == f"/p/{quiet}" and got[k]["focus"].startswith("post-count")
                          for k in ("phone", "desk"))
                  and got["phone"]["opened"]["open"] == "sheet" and got["phone"]["opened"]["title"] == "Say something to Juno"
                  and got["phone"]["opened"]["quote"] == "“Section 34, nobody has said anything yet”" and got["phone"]["moved"] == 0
                  and got["phone"]["opened"]["focus"] and got["desk"]["opened"]["open"] == "home" and got["desk"]["opened"]["focus"]
                  and got["signed out"]["out"] and got["signed out"]["opened"] is None and got["signed out"]["at"] == f"/p/{quiet}"
                  and got["with one"]["none"]["cloud"] == "1 comment · Say something" and got["with one"]["none"]["n"] == "1"
                  and got["with one"]["at"] == f"/p/{post}"
                  and got["with one"]["stopped"] is None and got["with one"]["opened"]["open"] == "sheet"
                  and got["with one"]["opened"]["quote"] == "“Section 34, a snail”" and got["with one"]["moved"] == 0
                  and not got["with one"]["out"],
                  json.dumps({k: {x: (y if x != "opened" else (y and [y["open"], y["title"], y["quote"], y["focus"]])) for x, y in v.items()}
                              for k, v in got.items()})[:1500])
            # FROM A CARD the cloud goes to the post with its box open: Home's card, somebody signed in (the
            # address asks for it, #say, and loses that once it has); signed out it goes to the comments, to read.
            card34 = {}
            for key, who in (("signed in", theo), ("signed out", None)):
                cctx, cpg = browser_as(b, who, "phone")
                try:
                    cpg.goto(BASE + f"/@{juno.handle}")
                    cpg.wait_for_selector(f'.post-card[data-post="{post}"] .post-row a.post-count', timeout=10000)
                    cpg.wait_for_timeout(500)
                    href = cpg.evaluate("(id) => document.querySelector('.post-card[data-post=\"' + id + '\"] .post-row a.post-count').getAttribute('href')", post)
                    cpg.tap(f'.post-card[data-post="{post}"] .post-row a.post-count')
                    cpg.wait_for_function("() => /^\\/p\\//.test(location.pathname) && !!document.querySelector('[data-comments]')", timeout=15000)
                    if who is not None:
                        cpg.wait_for_function(BOX_STILL, timeout=8000)
                    else:
                        cpg.wait_for_timeout(900)
                    card34[key] = {"href": href, "at": cpg.evaluate("() => location.pathname + location.hash"), "box": (cpg.evaluate(BOX) or {}).get("open"),
                                   "out": cpg.evaluate("() => { const w = document.getElementById('commentOutSheet'); return !!w && w.classList.contains('is-open'); }")}
                except Exception as exc:  # noqa: BLE001 -- a card that cannot be tapped is this row's red, never a stop
                    card34[key] = {"stopped": str(exc).splitlines()[0][:140]}
                close_ctx(cctx, cpg)
            check("from a card the cloud goes to the post with its box open: signed in, its address ends #say, a tap lands on"
                  " the post with a phone's sheet up and the address without its #say; signed out it ends #comments and lands"
                  " at the comments, nothing raised",
                  card34.get("signed in") == {"href": f"/p/{post}#say", "at": f"/p/{post}", "box": "sheet", "out": False}
                  and card34.get("signed out") == {"href": f"/p/{post}#comments", "at": f"/p/{post}#comments", "box": None, "out": False},
                  json.dumps(card34))
            # THE LABEL COMES WITH THE FIRST COMMENT AND GOES WITH THE LAST, kindly:
            # it fades in as the first one arrives; as the last one goes it fades
            # with it and leaves only once that one's room has closed, so nothing
            # is moved twice. Its own class and hidden-ness, each time they change.
            HEAD = """() => { const l = document.querySelector('[data-cm-head]'), cs = getComputedStyle(l);
              return { text: l.hidden ? null : l.innerText.replace(/\\s+/g, ' ').trim(), cls: l.className.replace('pp-label comments-title', '').trim(),
                       anim: cs.animationName + ' ' + cs.animationDuration, solid: +cs.opacity }; }"""
            WATCH_HEAD = """() => { const l = document.querySelector('[data-cm-head]'); window.__head = [];
              new MutationObserver(() => window.__head.push([Math.round(performance.now()), l.className.replace('pp-label comments-title', '').trim(),
                l.hidden, document.querySelectorAll('[data-cm-list] > .cm').length, getComputedStyle(l).transitionProperty + ' ' + getComputedStyle(l).transitionDuration]))
                .observe(l, { attributes: true, attributeFilter: ['class', 'hidden'] }); }"""
            dctx, dpg = browser_as(b, theo, "desk")
            open_post(dpg, quiet)

            def first_and_last():      # a step that cannot go on is this row's red, never a stop
                dpg.click(".cm-say")
                dpg.wait_for_function(BOX_STILL, timeout=8000)
                dpg.fill("[data-cm-words]", "Section 34, the first thing")
                w = dpg.evaluate(POSTED, [900])
                came = dict(dpg.evaluate(HEAD), row=dpg.evaluate(NONE))
                dpg.evaluate(WATCH_HEAD)
                dpg.evaluate("(id) => document.querySelector('#' + id + ' > .cm-main [data-cm-menu]').click()", w["id"])
                dpg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
                dpg.wait_for_timeout(450)
                dpg.click("#commentSheet [data-cm-act=delete]")
                dpg.wait_for_function("() => document.querySelector('[data-cm-head]').hidden", timeout=8000)
                dpg.wait_for_timeout(300)
                return w, came, dpg.evaluate("() => window.__head"), dpg.evaluate(NONE)

            got_, err = steps(first_and_last)
            w, came, went, at_none = got_ if err is None else ({"id": None}, None, [], None)
            close_ctx(dctx, dpg)
            going = [h for h in went if h[1] == "is-going" and not h[2]]
            left = [h for h in went if h[2]]
            row1 = (came or {}).pop("row", None) or {}
            check("the first comment brings its small label, \"1 comment\", fading in (its own 0.24s animation) and whole at"
                  " rest, and the row's talk cloud says it too (a 1 beside it, named \"1 comment · Say something\"); the last"
                  " one deleted, the label fades with it (0.2s) and leaves only once that comment's room has"
                  " closed (0.3s and more later, the list empty by then), and the page is as it was at none, the cloud's"
                  " number gone with it",
                  err is None and w["id"] and came == {"text": "1 comment", "cls": "is-new", "anim": "pp-in 0.24s", "solid": 1}
                  and row1.get("cloud") == "1 comment · Say something" and row1.get("n") == "1"
                  and len(going) == 1 and going[0][4] == "opacity 0.2s" and len(left) == 1 and left[0][3] == 0
                  and left[0][0] - going[0][0] >= 300 and at_none is not None and {x: at_none[x] for x in bare} == bare,
                  f"posted {w['id']}; the label came {came}, the row's cloud {[row1.get('cloud'), row1.get('n')]}; then {went};"
                  f" at none {at_none}; stopped {err}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(34, exc)

    # ------------------------------------------------------------------ 35
    if part(35, "under Reduce Motion the sheet fades where it sits; a desk's box is put in place and fades"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 35, a snail", seed=351)
            said(theo, post, "Section 35, a comment")
            pctx, ppg = browser_as(b, theo, reduced=True)
            open_post(ppg, post)
            ppg.evaluate("() => document.getElementById('comments').scrollIntoView({ block: 'center' })")
            ppg.wait_for_timeout(300)
            up = ppg.evaluate(FRAMES, ["document.querySelector('.cm-say').click()", ["#commentBoxSheet .make-sheet"], ["#commentBoxSheet .make-sheet"], 600])
            ppg.wait_for_function(BOX_STILL, timeout=8000)
            ppg.fill("[data-cm-words]", "Section 35, posted under Reduce Motion")
            pw = ppg.evaluate(POSTED, [900])
            close_ctx(pctx, ppg)
            dctx, dpg = browser_as(b, theo, "desk", reduced=True)
            open_post(dpg, post)
            dn = dpg.evaluate(FRAMES, ["document.querySelector('.cm-say').click()", ["[data-cm-list] > .cm .cm-name"], ["[data-cm-box]"], 600])
            dpg.wait_for_function(BOX_STILL, timeout=8000)
            room35 = box_room(dpg)
            dpg.fill("[data-cm-words]", "Section 35, posted on a desk under Reduce Motion")
            dw = dpg.evaluate(POSTED, [900])
            close_ctx(dctx, dpg)
            sheet_tops, sheet_ops = track(up, 0), fades_of(up, 0)
            box_ops = fades_of(dn, 0)
            moves = [abs(y - x) for x, y in zip(track(dn, 0), track(dn, 0)[1:]) if abs(y - x) > 0.3]
            check("under Reduce Motion nothing glides: a phone's sheet fades in where it sits (0px moved), a desk's box is put in"
                  " the line's place (one step: its room less the line's 44px) and fades in; a posted comment is put in place"
                  " and fades in, what was under it moving in one step",
                  still_(sheet_tops) and len([o for o in sheet_ops if 0.02 < o < 0.98]) >= 2 and sheet_ops[-1] == 1
                  and len(moves) == 1 and abs(moves[0] - (room35 - 44)) <= 1 and len([o for o in box_ops if 0.02 < o < 0.98]) >= 2
                  and still_(pw["new"]) and len([o for o in pw["ops"] if 0.02 < o < 0.98]) >= 2
                  and still_(dw["new"]) and len([o for o in dw["ops"] if 0.02 < o < 0.98]) >= 2
                  and one_step(pw["old"]) and one_step(dw["old"]),
                  f"the sheet's top {sorted(set(sheet_tops))[:3]}, its fade {sheet_ops[:4]}; the desk's moves {moves}, the box's fade"
                  f" {box_ops[:4]}; posted on a phone {pw['new'][:3]} {pw['ops'][:4]}, what was under it {moved_by(pw['old'])};"
                  f" on a desk {dw['new'][:3]} {dw['ops'][:4]}, what was under it {moved_by(dw['old'])}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(35, exc)

    # ------------------------------------------------------------------ 36
    if part(36, "a drawing's own page: the same bar, sheet, fold and posting; signed out back to the drawing"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            sid = make_drawing(juno, "Section 36, a wave", seed=361)
            open_drawing(theo.pg, sid)
            first = theo.pg.evaluate("""() => ({ old: document.querySelectorAll('[data-cm-first], .cm-first, .comments-head').length,
              headings: [...document.querySelectorAll('.post-page h2')].filter(e => e.getClientRects().length).length })""")
            line36 = theo.pg.evaluate(SAYLINE)
            open_box(theo.pg)
            sheet = theo.pg.evaluate(BOX)
            theo.pg.fill("[data-cm-words]", "Section 36, on the drawing")
            pw = theo.pg.evaluate(POSTED, [900])
            label36 = theo.pg.evaluate(LABEL)
            dctx, dpg = browser_as(b, theo, "desk")
            open_drawing(dpg, sid)
            opened = dpg.evaluate(FRAMES, ["document.querySelector('.cm-say').click()", ["[data-cm-list] > .cm .cm-name"], ["[data-cm-box]"], 700, 250])
            fold = dpg.evaluate(BOX)
            close_ctx(dctx, dpg)
            nctx, npg = browser_as(b, None)
            open_drawing(npg, sid)
            npg.click(".cm-say")
            npg.wait_for_function(OPEN, arg="commentOutSheet", timeout=8000)
            out = npg.evaluate(OUT_SHEET)
            close_ctx(nctx, npg)
            check("on a drawing's own page the same: nothing at none (no heading, no \"Say the first thing\"), the answer bar's"
                  " line standing on the bottom bar (no Draw back: a drawing outside a post takes none), a phone's sheet (\"Say"
                  " something to Juno\"), posting (it glows at the top, \"1 comment\" over it), a desk's box gliding open in"
                  " the line's place; signed out, Sign in comes back to the drawing with the box open",
                  first == {"old": 0, "headings": 0} and line36 and line36["name"] == "Say something…" and line36["h"] == 44
                  and line36["fixed"] and abs(line36["onNav"]) <= 0.6 and line36["draw"] is None and sheet["open"] == "sheet"
                  and sheet["title"] == "Say something to Juno" and pw["id"] and pw["glow"][0] and label36 == "1 comment"
                  and fold["open"] == "home" and glided(track(opened, 0))["ok"]
                  and out["next"] == f"/b/{sid}#say" and out["lede"] == "Sign in, and you can reply to Juno in words or with a drawing.",
                  f"at none {first}; line {line36 and {k: line36[k] for k in ('name', 'h', 'fixed', 'onNav', 'draw')}}; sheet {sheet};"
                  f" posted {pw['id']}, label {label36!r}; fold {fold['open']} {glided(track(opened, 0))}; signed out {out}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(36, exc)

    # ------------------------------------------------------------------ 37
    if part(37, "the new screens' words and marks: the sheet, Say something?, the bar at none; 4.5:1, 44px, 16px"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            post = make_post(juno, "Section 37, a snail", seed=371)
            t37 = said(theo, post, "That shell spiral is so good, and the long words under its title are cut short nicely")
            quiet = make_post(juno, "Section 37, nothing yet", seed=372)
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, juno, screen=screen, scheme=scheme)
                    open_post(cpg, post)
                    answer_box(cpg, t37)
                    seen[(screen, scheme, "answering")] = cpg.evaluate(READ, "#comments, #commentBoxSheet")
                    cpg.keyboard.press("Escape")
                    cpg.wait_for_function(GONE, timeout=8000)
                    open_box(cpg)
                    # The box at home: a phone's sheet, or on a desk the bar's own room.
                    seen[(screen, scheme, "the box")] = cpg.evaluate(READ, "#comments, #commentBoxSheet, .post-page > .ans")
                    open_post(cpg, quiet)
                    cpg.evaluate("() => document.querySelector('.post-page > .post-meta').scrollIntoView({ block: 'center' })")
                    cpg.wait_for_timeout(300)
                    # Nothing said yet: the answer bar is all there is to read (her
                    # own drawing, so Draw back beside the line).
                    seen[(screen, scheme, "none yet")] = cpg.evaluate(READ, ".ans-bar")
                    close_ctx(cctx, cpg)
                    nctx, npg = browser_as(b, None, screen=screen, scheme=scheme)
                    open_post(npg, post)
                    npg.click(".cm-say")
                    npg.wait_for_function(OPEN, arg="commentOutSheet", timeout=8000)
                    npg.wait_for_timeout(450)
                    seen[(screen, scheme, "say something?")] = npg.evaluate(READ, "#commentOutSheet")
                    close_ctx(nctx, npg)
            low = [(k, v["low"]) for k, v in seen.items() if v["low"]]
            small = [(k, v["small"]) for k, v in seen.items() if v["small"]]
            fields = [(k, v["fields"]) for k, v in seen.items() if v["fields"]]
            lowest = min((v["lowest"], " ".join(k)) for k, v in seen.items())
            musts = {"answering": ("Post",), "the box": ("Draw", "Flip", "Post"),
                     "none yet": ("Say something…", "Draw back"),
                     "say something?": ("Say something?", "Sign in, and you can reply to", "Not now", "Sign in")}
            phone_only = {"answering": ("Reply to Theo", "“That shell spiral is so good"), "the box": ("Say something",)}
            missing = [(" ".join(k), w) for k, v in seen.items()
                       for w in musts.get(k[2], ()) + (phone_only.get(k[2], ()) if k[0] == "phone" else ())
                       if not any(x == w or (len(w) > 3 and x.startswith(w[:24])) for x in v["words"])]
            check("every word on the new screens (the sheet's title and the words it answers, the box on it and in place, the"
                  " answer bar with nothing said yet, \"Say something?\" and its words and buttons) reads at 4.5:1 or more on what is painted"
                  " behind it, every control is 44px or more each way, every text field 16px: phone and desk, light and dark",
                  not low and not small and not fields and not missing and all(v["read"] >= 1 for v in seen.values()),
                  f"{sum(v['read'] for v in seen.values())} read, the lowest {lowest}; under 4.5: {low[:3]}; small: {small[:3]};"
                  f" fields: {fields[:3]}; not read: {missing[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(37, exc)

    # ================================================================ THE COMMENT THREAD, step 1
    # The owner's yes, Nov 17, to the Read More Replies mock (docs/SOCIAL-SITE.md
    # section 18): bubbles, an initial in a face not drawn yet, the count in a
    # pill, the thread's lilac line, the post's row under every comment, "Reply",
    # every comment's own page; and ONE LEVEL, EVERYWHERE (the owner, Nov 17: "a
    # list of direct replies first. If you click the reply it opens up the tree
    # level"): each one alone in its list; since the tree, two deep (the owner's
    # yes, Nov 18), its count by its talk cloud, and a tap on it opens its
    # replies in place (section 47).

    # ------------------------------------------------------------------ 38
    if part(38, "the thread's look: rows drawn apart, initials, the count plain in its label, every other conversation on a band; phone and desk, light and dark"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            post = make_post(ben, "Section 38, a bike ride", seed=381)
            e38 = said(eli, post, "Is this the ride along the river? I think I know that bridge.")
            a38 = said(ana, post, "It is!")            # beside it in the list: one level, everywhere
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, ben, screen=screen, scheme=scheme)
                    open_post(cpg, post)
                    seen[(screen, scheme)] = cpg.evaluate(LOOK, [e38, a38])
                    close_ctx(cctx, cpg)
            bad = {" ".join(k): v["bad"] for k, v in seen.items() if v["bad"]}
            check("ROWS, DRAWN APART (the owner's A, Dec 10: \"more high end, but still with a tiny artsy sloppy skribl"
                  " style\"): every comment's name, time and words sit in their box on the page with nothing drawn round"
                  " them (no balloon's line, tail, card, ring or shadow), the name 15px in 600 and the time 14px, 12px from"
                  " the face; no ruled line on a comment: phone and desk, light and dark",
                  not bad and all(v["read"] for v in seen.values()),
                  f"{ {k: v[:3] for k, v in bad.items()} }; read {[v['read'] for v in seen.values()]}")
            faces = {" ".join(k): v["faces"] for k, v in seen.items()}
            check("a face not drawn yet shows its initial: the name's first letter, in the small violet words' ink"
                  " (--accent-ink) on the site's disc (--tint), at 4.5:1 or more; and the count is the small label's own"
                  " number, plain: the row's second ink, 15px and semibold, no pill",
                  all(f["ok"] for f in faces.values()), f"{faces}")
            rows = {" ".join(k): v["row"] for k, v in seen.items()}
            check("under each comment's words, its row (the post's own): Reply and ⋯, each a 44px tap in the row's second ink; on a"
                  " desk \"Reply\" is spelled out beside its icon, on a phone the icon alone (the word kept for a screen"
                  " reader)",
                  all(r["ok"] for r in rows.values())
                  and all(r["word"] == ("shown" if k.startswith("desk") else "unseen") for k, r in rows.items()),
                  f"{rows}")
            # MORE ROOM BEFORE A NEW CONVERSATION THAN INSIDE ONE (the
            # walkthrough's mocks, choice 5, the owner's "all yes", Nov 19): it
            # was 12px between every two, a reply under its comment or a new
            # comment. Read between what is painted: the foot of one's own
            # part (its bubble and its row) and the top of the next one's.
            r38 = said(ben, post, "The very one. Mind the cobbles.", answer_to=e38)
            said(eli, post, "Noted!", answer_to=r38)
            gaps = {}
            for screen in ("phone", "desk"):
                cctx, cpg = browser_as(b, ben, screen=screen)
                open_post(cpg, post)
                gaps[screen] = cpg.evaluate("""() => { const all = [...document.querySelectorAll('[data-cm-list] .cm')];
                  const main = e => e.querySelector(':scope > .cm-main').getBoundingClientRect();
                  return all.slice(1).map((e, i) => [e.parentElement.matches('[data-cm-list]') ? 'new' : 'same',
                                                    Math.round(main(e).top - main(all[i]).bottom)]); }""")
                close_ctx(cctx, cpg)
            # EVERY OTHER CONVERSATION ON A BAND (the owner's D, Dec 10): 20px before a new conversation, its band's
            # 4px under the last, 4px between two and the next one's 12px (section 51 reads the bands); it was 30px
            # of air while the balloons set the comments apart, then 22px across the pen line.
            check("there is more room before a new conversation than inside one: 20px between a conversation's end and the"
                  " next comment (every other one on a band), 12px between a comment and each reply followed down under"
                  " it; a phone and a desk",
                  all(sorted(set(k for k, _ in g)) == ["new", "same"] and all(abs(v - (20 if k == "new" else 12)) <= 1 for k, v in g)
                      for g in gaps.values()) and bool(r38), f"{gaps}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(38, exc)

    # ------------------------------------------------------------------ 39
    if part(39, "one level, everywhere: the data, the list, the line, the room, the count, a tap opens it"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            cyd = someone(b, "cora", "Cora Marsh")
            dee = someone(b, "dora", "Dora Park")
            # Juno's post, so nobody talking in it is its artist: an answer of the artist's is the reply followed down
            # under a comment, and their conversations come first (section 53); this section reads the thread's own order.
            post = make_post(someone(b, "juno", "Juno Park"), "Section 39, a bike ride", seed=391)
            c1 = said(eli, post, "Is this the ride along the river? I think I know that bridge, and the mill beside it too.")
            r1 = said(ana, post, "It is! I ride it on Sundays.", answer_to=c1)
            r2 = said(ben, post, "Yes, the one by the old mill. Good eye.", answer_to=c1)
            r3 = said(eli, post, "Sundays? I'll look out for you.", answer_to=r1)
            r4 = said(ana, post, "I'm the one with the red bell.", answer_to=r3)
            r5 = said(cyd, post, "I've heard that bell!", answer_to=r4)
            c2 = said(cyd, post, "Section 39, a comment with nothing under it")
            rows = {r[0]: r[1:] for r in db(
                "select c.public_id, p.public_id, a.public_id from social_comments c left join social_comments p"
                " on p.id = c.parent_id left join social_comments a on a.id = c.answers_id where c.public_id in (?, ?, ?, ?, ?, ?)",
                (c1, r1, r2, r3, r4, r5))}
            check("a reply keeps the reply it answers (answers_id), at any depth, and the comment its conversation hangs"
                  " under (parent_id); a comment has neither",
                  rows == {c1: (None, None), r1: (c1, c1), r2: (c1, c1), r3: (c1, r1), r4: (c1, r3), r5: (c1, r4)}, f"{rows}")
            # A reply from before replies kept what they answer has none: it answers its comment.
            db_write("update social_comments set answers_id = null where public_id = ?", (r2,))
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, dee, screen=screen, scheme=scheme)
                    open_post(cpg, post)
                    got = {"sec": cpg.evaluate(SECTION), "line": cpg.evaluate(LINE, c1), "room": cpg.evaluate(ROOM, [c1, c2]),
                           "bare": cpg.evaluate(BARE, c2), "straight": cpg.evaluate(STRAIGHT, c1),
                           "when": cpg.evaluate(WHEN_LINK, c1)}
                    cpg.goto(BASE + f"/c/{c1}")
                    ready(cpg)
                    cpg.wait_for_timeout(300)
                    got["page"] = cpg.evaluate(SECTION)
                    got["page_room"] = cpg.evaluate(ROOM, [r1, r2])
                    cpg.goto(BASE + f"/c/{r1}")
                    ready(cpg)
                    cpg.wait_for_timeout(300)
                    got["deeper"] = cpg.evaluate(SECTION)
                    seen[(screen, scheme)] = got
                    close_ctx(cctx, cpg)
            first = seen[("phone", "light")]

            def shape(sec):
                return [(c["id"], c["more"], [a["id"] for a in c["answers"]]) for c in sec["list"]]
            check("BLUESKY'S WAY (the owner's yes, Nov 18): a post's page lists its comments, Eli's counting 5 by its"
                  " talk cloud (every reply under it, at any depth) with its conversation followed down under it, each"
                  " the first reply to the one above (Aria's, Elio's, Aria's, Cora's), Cora's none; Eli's own page lists"
                  " his direct replies, Aria's and Bram's (oldest first; Bram's from before replies kept what they"
                  " answer), Aria's counting 3 with hers followed down; hers, Elio's reply counting 2; the counts say"
                  " seven, five and three",
                  shape(first["sec"]) == [(c2, None, []), (c1, "5", [r1, r3, r4, r5])] and first["sec"]["count"] == "7"
                  and shape(first["page"]) == [(r1, "3", [r3, r4, r5]), (r2, None, [])] and first["page"]["count"] == "5"
                  and shape(first["deeper"]) == [(r3, "2", [r4, r5])] and first["deeper"]["count"] == "3",
                  f"post {shape(first['sec'])} {first['sec']['count']}; Eli's {shape(first['page'])} {first['page']['count']};"
                  f" Aria's {shape(first['deeper'])} {first['deeper']['count']}")
            lines = {" ".join(k): (v["straight"], v["bare"]) for k, v in seen.items()}
            check("the thread's line runs down Eli's conversation, face to face, never stepping in (each piece centred"
                  " under the faces, the run drawn by hand, the piece into a face straight); Cora's, with none, has none:"
                  " phone and desk, light and dark",
                  all(st["ok"] and bare["line"] is False and bare["more"] is False for st, bare in lines.values()),
                  f"{lines}")
            rooms = {" ".join(k): (v["room"], v["page_room"]) for k, v in seen.items()}
            check("every reply in a list has a comment's room, nothing nested to take it: 322px on a phone, 292 on a desk"
                  " (12px from the face since the owner's A, Dec 10; 314 and 284 with the balloon's tail), on the post's"
                  " page and on a comment's own",
                  all(set(a + c) == ({322} if k.startswith("phone") else {292}) for k, (a, c) in rooms.items()), f"{rooms}")
            when = {" ".join(k): v["when"] for k, v in seen.items()}
            check("the way to a comment's own page is its time: a 44px tap in the row's second ink, 4.5:1 or more on the page",
                  all(v["h"] >= 44 and v["ratio"] >= 4.5 and v["href"] == f"/c/{c1}" for v in when.values()), f"{when}")
            # A TAP ON A COMMENT OPENS ITS OWN PAGE (Bluesky's way): on its words,
            # and on its time; Reply opens the box and goes nowhere.
            pg = dee.pg
            open_post(pg, post)

            def tap_words():
                with pg.expect_navigation(timeout=8000):
                    pg.click(f"#c-{c1} > .cm-main .cm-words", timeout=8000)
                return pg.evaluate("() => location.pathname")
            here, err = steps(tap_words)
            open_post(pg, post)

            def tap_when():
                with pg.expect_navigation(timeout=8000):
                    pg.click(f"#c-{c1} > .cm-main .cm-when", timeout=8000)
                return pg.evaluate("() => location.pathname")
            went, err2 = steps(tap_when)
            open_post(pg, post)
            pg.click(f"#c-{c1} > .cm-main [data-cm-answer]", timeout=8000)
            pg.wait_for_timeout(600)
            stayed = pg.evaluate("() => location.pathname")
            pg.keyboard.press("Escape")
            check("a tap on a comment in a list (its words, in its bubble) opens its own page, as a post's card opens the"
                  " post, and so does its time; Reply opens the box and goes nowhere",
                  err is None and here == f"/c/{c1}" and err2 is None and went == f"/c/{c1}"
                  and stayed == f"/p/{post}", f"here {here} {err}; went {went} {err2}; stayed {stayed}")
            # What the viewer may not see is not counted: Dee blocks Cyd, then Ana.
            dc = dee.client()
            dc.get("/")
            dc.post_json("/@cora/block", {})
            open_post(dee.pg, post)
            no_cyd = dee.pg.evaluate(SECTION)
            dc.post_json("/@cora/unblock", {})
            dc.post_json("/@aria/block", {})
            open_post(dee.pg, post)
            no_ana = dee.pg.evaluate(SECTION)
            dee.pg.goto(BASE + f"/c/{c1}")
            ready(dee.pg)
            dee.pg.wait_for_timeout(300)
            no_ana_page = dee.pg.evaluate(SECTION)
            dee.pg.goto(BASE + "/")
            dee.pg.wait_for_timeout(500)
            card = dee.pg.evaluate("(id) => { const c = document.querySelector('.post-card[data-post=\"' + id + '\"] .post-count');"
                                   " return c ? c.getAttribute('aria-label') : null; }", post)
            dc.post_json("/@aria/unblock", {})
            check("the count by the cloud counts only what the viewer may see: with Cora blocked, 4 (her comment gone too);"
                  " with Aria blocked, her replies go and everything under them at any depth, 1 (Bram's), and on"
                  " Eli's page Bram's alone; the count and Home's card alike",
                  shape(no_cyd) == [(c1, "4", [r1, r3, r4])] and no_cyd["count"] == "5"
                  and shape(no_ana) == [(c2, None, []), (c1, "1", [r2])] and no_ana["count"] == "3"
                  and shape(no_ana_page) == [(r2, None, [])] and card == "3 comments",
                  f"Cora blocked {shape(no_cyd)} {no_cyd['count']}; Aria blocked {shape(no_ana)} {no_ana['count']},"
                  f" Eli's page {shape(no_ana_page)}, card {card}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(39, exc)

    # ------------------------------------------------------------------ 40
    if part(40, "a comment's own page: the way to it, it as big as a post, its replies; back; hidden is gone"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            cyd = someone(b, "cora", "Cora Marsh")
            dee = someone(b, "dora", "Dora Park")
            post = make_post(ben, "Section 40, a bike ride", seed=401)
            c1 = said(eli, post, "Section 40, is this the ride along the river?")
            r1 = said(ana, post, "Section 40, it is!", answer_to=c1)
            r3 = said(eli, post, "Section 40, Sundays? I'll look out for you.", answer_to=r1)
            r4 = said(ana, post, "Section 40, the red bell.", answer_to=r3)
            said(cyd, post, "Section 40, I've heard it!", answer_to=r4)
            pg = dee.pg
            open_post(pg, post)

            def by_time(cid):          # its time, as a person taps it (the tree, two deep)
                pg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", cid)
                pg.wait_for_timeout(200)
                with pg.expect_navigation():
                    pg.click(f"#c-{cid} > .cm-main .cm-when")
                ready(pg)
                pg.wait_for_timeout(300)
                return pg.evaluate("() => location.pathname")
            walked = [by_time(c1), by_time(r1), by_time(r3)]
            page = pg.evaluate(PAGE_OF)
            check("each one's time opens its own page in turn, down the conversation (the post's, then Elio's"
                  " comment's, then Aria's reply's): Elio's reply's own page (/c/<id>) says Reply in its header; the"
                  " way to it above, small, each its own page's link: the post, Elio's comment, Aria's reply; then Elio's"
                  " reply as big as a post (its 48px face and its words); its small label, \"2 replies to Elio\", then its"
                  " direct replies, Aria's alone (one level: Cora's is on Aria's own page)",
                  walked == [f"/c/{c1}", f"/c/{r1}", f"/c/{r3}"]
                  and page["path"] == f"/c/{r3}" and page["title"] == "Reply"
                  and page["way"] == [["Bram Okafor", f"/p/{post}"], ["Elio Moss", f"/c/{c1}"],
                                      ["Aria Reyes", f"/c/{r1}"]]
                  and page["words"] == "Section 40, Sundays? I'll look out for you." and page["face"] == 48
                  and page["heading"] == "2 replies to Elio" and page["count"] == "2"
                  and page["list"] == [[r4, []]],
                  f"walked {walked}; {page}")
            with pg.expect_navigation():
                pg.click(".top-back")
            ready(pg)
            back_to = pg.evaluate("() => location.pathname")
            ctx2, pg2 = browser_as(b, dee)
            pg2.goto(BASE + f"/c/{r3}")
            ready(pg2)
            with pg2.expect_navigation():
                pg2.click(".top-back")
            ready(pg2)
            cold_back = pg2.evaluate("() => location.pathname")
            pg2.goto(BASE + f"/c/{c1}")
            ready(pg2)
            top_page = pg2.evaluate(PAGE_OF)
            close_ctx(ctx2, pg2)
            check("back goes where you were (Aria's reply's page you came from); come to it from elsewhere, to what it is on;"
                  " a comment's own page says \"Comment\", the way to it the post alone",
                  back_to == f"/c/{r1}" and top_page["title"] == "Comment"
                  and top_page["way"] == [["Bram Okafor", f"/p/{post}"]] and cold_back == f"/p/{post}",
                  f"back {back_to}; the comment's {top_page}; cold back {cold_back}")
            nctx, npg = browser_as(b, None)
            out = status(npg, f"/c/{r3}")
            close_ctx(nctx, npg)
            dc = dee.client()
            dc.get("/")
            dc.post_json("/@aria/block", {})
            blocked = status(pg, f"/c/{r3}"), status(pg, f"/c/{r1}")
            dc.post_json("/@aria/unblock", {})
            missing = status(pg, "/c/nothing-here")
            check("signed out it is readable; a comment hidden from the viewer, or anything on the way to it (Ana's reply,"
                  " blocked), is as gone as one not there (404)",
                  out == 200 and blocked == (404, 404) and missing == 404, f"out {out}; blocked {blocked}; missing {missing}")
            # THE NEW SCREEN, as section 13 reads the post's: every word on it at 4.5:1 or more on what is painted behind
            # it, every control 44px or more each way; phone and desk, light and dark.
            seen, joins = {}, {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, dee, screen=screen, scheme=scheme)
                    cpg.goto(BASE + f"/c/{r3}")
                    ready(cpg)
                    cpg.wait_for_timeout(300)
                    seen[(screen, scheme)] = cpg.evaluate(READ, "main, header.top")
                    joins[(screen, scheme)] = cpg.evaluate(JOIN)
                    close_ctx(cctx, cpg)
            check("the way's line meets each face at its edge, never painting across it: down to the next face on the"
                  " way, and on to the top edge of the band round the comment you opened, never across it (the owner,"
                  " Nov 18), within half a pixel each time",
                  all(len(v) == 3 and all(abs(d) <= 0.5 for d in v) for v in joins.values()),
                  f"past the edge, px: {joins}")
            low = [(k, v["low"]) for k, v in seen.items() if v["low"]]
            small = [(k, v["small"]) for k, v in seen.items() if v["small"]]
            musts = ("Reply", "Bram Okafor", "Section 40, is this the ride along the river?", "Elio Moss", "@elio",
                     "Section 40, Sundays? I'll look out for you.", "replies to Elio", "Reply to Elio…",
                     "Section 40, the red bell.")
            missing = [(" ".join(k), w) for k, v in seen.items() for w in musts
                       if not any(x == w or (len(w) > 3 and x.startswith(w[:24])) for x in v["words"])]
            check("every word on a comment's own page (the way to it, it, the answer bar's line, the small label, its"
                  " replies) reads at 4.5:1 or more on what is painted behind it, and every control is 44px or more each"
                  " way: phone and desk, light and dark",
                  not low and not small and not missing and all(v["read"] >= 8 for v in seen.values()),
                  f"{sum(v['read'] for v in seen.values())} read, the lowest {min(v['lowest'] for v in seen.values())};"
                  f" under 4.5: {low[:3]}; small: {small[:3]}; not read: {missing[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(40, exc)

    # ------------------------------------------------------------------ 41
    if part(41, "replying from a list: the count by its talk cloud takes it, glowing; on its own page it lands last"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            cyd = someone(b, "cora", "Cora Marsh")
            dee = someone(b, "dora", "Dora Park")
            post = make_post(ben, "Section 41, a bike ride", seed=411)
            c1 = said(eli, post, "Section 41, Eli's comment")
            r1 = said(ana, post, "Section 41, Ana's reply", answer_to=c1)
            r3 = said(eli, post, "Section 41, Eli's reply to Ana", answer_to=r1)
            said(ana, post, "Section 41, deeper", answer_to=r3)
            pg = dee.pg
            open_post(pg, post)
            answer_box(pg, c1)
            pg.fill("[data-cm-words]", "Section 41, Dee to Eli")
            went = pg.evaluate(PAST_AND_WATCH, c1)
            pg.wait_for_function(GONE, timeout=8000)
            rows1 = db("select a.public_id from social_comments c join social_comments a on a.id = c.answers_id"
                       " where c.words = 'Section 41, Dee to Eli'")
            open_post(pg, post)
            again = pg.evaluate(SECTION)
            check("a reply to a comment in a post's list, its tree closed (the tree, two deep): no new reply in the list,"
                  " and the count by its talk cloud takes it (4, from 3), glowing a moment in the landing's tint, which"
                  " then fades; its row answers the comment; the count goes up; after a reload the list says the same",
                  went["more"] == ["3", "4"] and went["new"] == 0 and went["glow"] and went["tint"]
                  and went["faded"] and rows1 == [(c1,)] and went["count"] == "5"
                  and [(c["id"], c["more"]) for c in again["list"]] == [(c1, "4")],
                  f"{went}; rows {rows1}; again {[(c['id'], c['more']) for c in again['list']]}")
            # On Eli's own page, a reply to Ana's (one of his replies) joins hers.
            pg.goto(BASE + f"/c/{c1}")
            ready(pg)
            pg.wait_for_timeout(300)
            answer_box(pg, r1)
            pg.fill("[data-cm-words]", "Section 41, Dee to Ana")
            went2 = pg.evaluate(PAST_AND_WATCH, r1)
            pg.wait_for_function(GONE, timeout=8000)
            rows2 = db("select a.public_id from social_comments c join social_comments a on a.id = c.answers_id"
                       " where c.words = 'Section 41, Dee to Ana'")
            p1 = pg.evaluate(PAGE_OF)
            check("...and the same on a comment's own page: a reply to one in its list goes into that one's count (3, from"
                  " 2), glowing; the page's counts, its heading's and its row's, go up with it",
                  went2["more"] == ["2", "3"] and went2["new"] == 0 and went2["glow"]
                  and rows2 == [(r1,)] and p1["count"] == "5" and p1["row"] == "5",
                  f"{went2}; rows {rows2}; page {p1}")
            # On a comment's own page its box replies to that comment, and a new reply lands at the end.
            pg.goto(BASE + f"/c/{r1}")
            ready(pg)
            pg.wait_for_timeout(300)
            open_box(pg)
            box = pg.evaluate(BOX)
            pg.fill("[data-cm-words]", "Section 41, Dee on Ana's page")
            on_page = pg.evaluate(POST_AND_WATCH)
            pg.wait_for_function(GONE, timeout=8000)
            pg.wait_for_timeout(300)
            p_sec = pg.evaluate(PAGE_OF)
            p_rows = db("select a.public_id from social_comments c join social_comments a on a.id = c.answers_id"
                        " where c.words = 'Section 41, Dee on Ana''s page'")
            check("on a comment's own page the box replies to that comment (\"Reply to Aria\"), and a new reply lands at the"
                  " end of its list (oldest first), fading in, the counts in the heading and the row with it",
                  box["title"] == "Reply to Aria" and box["placeholder"] == "Reply to Aria…" and p_rows == [(r1,)]
                  and p_sec["list"][-1][0] == on_page["id"] and faded(on_page["ops"]) >= 2
                  and p_sec["count"] == "4" and p_sec["row"] == "4",
                  f"box {box}; rows {p_rows}; page {p_sec}; faded {faded(on_page['ops'])}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(41, exc)

    # ------------------------------------------------------------------ 42
    if part(42, "the ⋯'s Copy link gives the comment's own page; on its own page Delete goes back to what it answered"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            post = make_post(ben, "Section 42, a bike ride", seed=421)
            c1 = said(eli, post, "Section 42, Eli's comment")
            r1 = said(ana, post, "Section 42, Ana's reply", answer_to=c1)
            cctx, cpg = browser_as(b, ana)
            cctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=BASE)
            cpg.goto(BASE + f"/c/{c1}")              # Aria's reply, in the list on Elio's comment's page
            ready(cpg)
            cpg.wait_for_timeout(300)
            cpg.click(f"#c-{r1} > .cm-main [data-cm-menu]")
            cpg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
            cpg.wait_for_timeout(450)
            cpg.click("#commentSheet [data-cm-act=copy]")
            cpg.wait_for_timeout(400)
            copied = cpg.evaluate("() => navigator.clipboard.readText()")
            told = cpg.evaluate("(s) => { const b = document.querySelector(s), w = b.querySelector('.mu-words b') || b.querySelector('span'), r = w.getBoundingClientRect(), at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return at && b.contains(at) ? w.textContent.trim() : 'out of sight'; }", "#commentSheet [data-cm-act=copy]")
            cpg.keyboard.press("Escape")
            cpg.wait_for_timeout(450)
            cpg.goto(BASE + f"/c/{r1}")
            ready(cpg)
            cpg.click("[data-cm-subject] > .cm-row [data-cm-menu]")
            cpg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
            cpg.wait_for_timeout(450)
            acts = cpg.evaluate(ACTS, "#commentSheet")
            with cpg.expect_navigation():
                cpg.click("#commentSheet [data-cm-act=delete]")
            ready(cpg)
            landed_at = cpg.evaluate("() => location.pathname")
            close_ctx(cctx, cpg)
            check("Copy link puts the comment's own page on the clipboard and its own row says so; on its own page its ⋯ is the same"
                  " sheet, and Delete comment takes it and goes to what it answered",
                  copied == f"{BASE}/c/{r1}" and told == "Copied"
                  and acts == ["Bookmark", "Copy link", "Share…", "Delete comment"] and landed_at == f"/c/{c1}"
                  and db("select 1 from social_comments where public_id = ?", (r1,)) == [],
                  f"copied {copied}; said {told}; acts {acts}; went to {landed_at}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(42, exc)

    # ------------------------------------------------------------------ 43
    if part(43, "deleting a reply with replies under it keeps its place: they stay at every depth, with their drawings"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            # Juno's post, so nobody talking in it is its artist: an answer of the artist's is the reply followed down
            # under a comment, and their conversations come first (section 53); this section reads the thread's own order.
            post = make_post(someone(b, "juno", "Juno Park"), "Section 43, a bike ride", seed=431)
            c1 = said(eli, post, "Section 43, Eli's comment")
            r1 = said(ana, post, "Section 43, Ana's reply", answer_to=c1)
            r2 = said(ben, post, "Section 43, Ben's reply, kept", answer_to=c1)
            r3 = said(eli, post, "Section 43, Eli to Ana", answer_to=r1)
            r4 = said(ana, post, "Section 43, Ana to Eli", answer_to=r3)
            ec = eli.client()
            ec.get(f"/p/{post}")
            drawn = ec.post_json(f"/p/{post}/comments", {"words": "Section 43, drawn, deep", "answer_to": r4,
                                                                "payload": drawing(seed=432)})
            d_id = drawn[1].get("comment") if drawn[0] == 200 and isinstance(drawn[1], dict) else None
            d_sid = (db("select skribl_id from social_comments where public_id = ?", (d_id or "",)) or [(None,)])[0][0]
            had = skribl_there(d_sid)
            # Aria's reply is in the list on Elio's comment's own page (one level, everywhere): she deletes it there.
            apg = ana.pg
            apg.goto(BASE + f"/c/{c1}")
            ready(apg)
            apg.wait_for_timeout(300)
            gone = apg.evaluate(DELETE_AND_WATCH, [r1, "delete"])
            left = sorted(r[0] for r in db("select public_id from social_comments where post_id = ?", (post_id(post),)))
            row = db("select person_id, gone, words from social_comments where public_id = ?", (r1,))
            apg.goto(BASE + f"/c/{c1}")
            ready(apg)
            apg.wait_for_timeout(300)
            again = [(c["id"], c["gone"], c["more"]) for c in apg.evaluate(SECTION)["list"]]
            # The place keeps its conversation followed down under it (Bluesky's way).
            place_chain = apg.evaluate(CHAIN, r1)
            apg.goto(BASE + f"/c/{r1}")
            ready(apg)
            apg.wait_for_timeout(300)
            its_own = [(c["id"], c["more"]) for c in apg.evaluate(SECTION)["list"]]
            check("Delete comment on a reply with replies under it keeps its place (\"This reply was deleted\", nobody's),"
                  " the 3 under it with it, and every reply under it stays, at any depth, with their drawings; after a"
                  " reload Elio's page lists the place and Bram's reply, the place with its conversation followed down"
                  " under it (Elio's reply, Aria's, the drawn one); the place's own page lists Elio's reply (counting 2);"
                  " the count drops by it alone",
                  gone["place"] and gone["words"] == "This reply was deleted" and gone["more"] == "3"
                  and left == sorted([c1, r1, r2, r3, r4, d_id]) and row == [(None, "deleted", "")]
                  and had == [True] and skribl_there(d_sid) == [True] and gone["count"] == "4"
                  and again == [(r1, "This reply was deleted", "3"), (r2, None, None)]
                  and place_chain and place_chain["chain"] == [[r3, "2"], [r4, "1"], [d_id, None]]
                  and its_own == [(r3, "2")],
                  f"{ {k: gone[k] for k in ('place', 'words', 'more', 'count')} }; left {left}; the row {row};"
                  f" the deep drawing there before {had}, after {skribl_there(d_sid)}; Elio's page {again};"
                  f" the place's conversation {place_chain}; the place's page {its_own}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(43, exc)

    # ------------------------------------------------------------------ 44
    if part(44, "Activity and Your Reports land where a reply shows; a reply under a hidden reply is nobody's row"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            cyd = someone(b, "cora", "Cora Marsh")
            post = make_post(ben, "Section 44, a bike ride", seed=441)
            c1 = said(eli, post, "Section 44, Eli's comment")
            r1 = said(ana, post, "Section 44, Ana's reply", answer_to=c1)
            r3 = said(eli, post, "Section 44, Eli to Ana", answer_to=r1)
            epg = eli.pg
            epg.goto(BASE + "/activity")        # looked: Ana's reply is Earlier now, a row of its own
            epg.wait_for_timeout(600)
            r4 = said(ana, post, "Section 44, Ana to Eli, deeper", answer_to=r3)
            epg.goto(BASE + "/activity")
            epg.wait_for_timeout(600)
            hrefs = epg.evaluate("() => [...document.querySelectorAll('a.act-row')].map(a => [a.textContent.replace(/\\s+/g, ' ').trim(), a.getAttribute('href')])")
            deep = next((h for t, h in hrefs if "Section 44, Ana to Eli" in t), None)
            near = next((h for t, h in hrefs if "Section 44, Ana's reply" in t), None)
            check("Activity: a reply links to the page of what it answers (#c-<id>), where it is one of that one's own direct"
                  " replies (one level, everywhere): Aria's to Elio's comment's page, her deeper one to Elio's reply's; the"
                  " rows say \"replied to your comment\"",
                  near == f"/c/{c1}#c-{r1}" and deep == f"/c/{r3}#c-{r4}"
                  and all("replied to your comment" in t for t, h in hrefs if "Section 44" in t),
                  f"rows {hrefs}")

            def lands():
                with epg.expect_navigation():
                    epg.click(f"a.act-row[href='{deep}']", timeout=8000)
                ready(epg)
                epg.wait_for_function("(id) => { const li = document.getElementById('c-' + id); return !!li && li.classList.contains('is-landed'); }",
                                      arg=r4, timeout=8000)
                return epg.evaluate("() => location.pathname + location.hash")
            there, err = steps(lands)
            check("...and the deeper row opens there, the reply glowing in the landing's tint",
                  err is None and there == f"/c/{r3}#c-{r4}", f"landed {there}; stopped {err}")
            # Ben (the post's) blocks Ana: Eli's reply to her, and hers under it, are nobody's row for Ben.
            bc = ben.client()
            bc.get("/")
            bc.post_json("/@aria/block", {})
            bpg = ben.pg
            bpg.goto(BASE + "/activity")
            bpg.wait_for_timeout(600)
            ben_rows = bpg.evaluate("() => [...document.querySelectorAll('a.act-row')].map(a => a.textContent.replace(/\\s+/g, ' ').trim())")
            bc.post_json("/@aria/unblock", {})
            check("a reply under one hidden from you (Ben blocked Ana: Eli's reply to her) is nobody's row in Activity, at"
                  " any depth, as its page hides it",
                  any("Section 44, Eli's comment" in t for t in ben_rows)
                  and not any("Section 44, Eli to Ana" in t for t in ben_rows),
                  f"{ben_rows}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(44, exc)

    # ------------------------------------------------------------------ 45
    if part(45, "drawings in the thread: alone under its name, or under the words; the whole row; a drawn reply's page; stills on the way"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            dee = someone(b, "dora", "Dora Park")
            post = make_post(ben, "Section 45, a ride past the cottage", seed=451)

            def drawn(who, words, answer_to, seed):
                c = who.client()
                c.get(f"/p/{post}")
                body = {"words": words, "payload": drawing(seed=seed)}
                if answer_to:
                    body["answer_to"] = answer_to
                st, j = c.post_json(f"/p/{post}/comments", body)
                return j.get("comment") if st == 200 and isinstance(j, dict) else None
            d0 = drawn(dee, "", None, 452)                       # a drawing alone, a comment
            c1 = said(eli, post, "Section 45, Eli's comment")
            d1 = drawn(ana, "Section 45, Ana's drawn reply", c1, 453)
            d2 = drawn(eli, "Section 45, Eli's drawn reply to Ana", d1, 454)
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, ben, screen=screen, scheme=scheme)
                    open_post(cpg, post)
                    got = cpg.evaluate(ARTS, [d0])
                    for page, one in ((c1, d1), (d1, d2)):
                        cpg.goto(BASE + f"/c/{page}")
                        ready(cpg)
                        cpg.wait_for_timeout(300)
                        got += cpg.evaluate(ARTS, [one])
                    seen[(screen, scheme)] = got
                    close_ctx(cctx, cpg)
            # A drawing alone: 286 and 256 until the drawing was the full row (Dec 3), 300 and 270 in its balloon
            # until the owner's A (Dec 10); the words' column since (12px from the face, no balloon round it).
            want = {"phone": 322, "desk": 292}
            widths = {" ".join(k): [a["w"] for a in v] for k, v in seen.items()}
            wheres = {" ".join(k): [a["where"] for a in v] for k, v in seen.items()}
            check("a drawn comment or reply: a drawing alone sits under its name, a drawing with words under the words,"
                  " each the whole row, the words' column (322px on a phone, 292 on a desk: the owner's A, Dec 10), in every"
                  " list (one level, everywhere: Dora's on the post's page, Aria's on Elio's comment's, Elio's on Aria's);"
                  " still until tapped, with its line",
                  all(widths[k][0] == want[k.split()[0]] for k in widths)
                  and all(w_ == ["alone", "linked", "linked"] for w_ in wheres.values())
                  and all(a["fits"] and a["still"] for v in seen.values() for a in v),
                  f"{widths}; {wheres}; {[(a['fits'], a['still'], a['w'], a['room']) for v in seen.values() for a in v][:6]}")
            check("nothing is drawn round a drawn comment or its words (ROWS, DRAWN APART: the owner's A, Dec 10): no"
                  " balloon, no card and no line round the words or the drawing, alone or under words, phone and desk,"
                  " light and dark",
                  all(a["plain"] for v in seen.values() for a in v),
                  f"{ {' '.join(k): [(a['where'], a['plain']) for a in v] for k, v in seen.items()} }")
            # A TAP ON THE DRAWING PLAYS IT: it never opens the comment's page, as a tap on its bubble does.
            pg = ben.pg
            open_post(pg, post)
            pg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", d0)
            pg.wait_for_timeout(200)
            pg.click(f"#c-{d0} > .cm-main .cm-art", timeout=8000)
            pg.wait_for_timeout(900)
            stayed = pg.evaluate("() => location.pathname")
            check("a tap on a drawn comment's drawing plays it where it sits: it does not open the comment's page",
                  stayed == f"/p/{post}", f"after the tap: {stayed}")
            pages = {}
            for screen in ("phone", "desk"):
                cctx, cpg = browser_as(b, dee, screen=screen)
                cpg.goto(BASE + f"/c/{d2}")
                ready(cpg)
                cpg.wait_for_timeout(600)
                pages[screen] = cpg.evaluate(DRAWN_PAGE)
                close_ctx(cctx, cpg)
            check("a drawn reply's own page: its drawing as big as a post's (the page's whole column on a phone, the drawing's"
                  " side on a desk, beside the way to it and its replies), playing by itself as a post's does; on the way"
                  " to it, Ana's drawn reply is her drawing's still beside her words, 48px tall in its own shape, and the"
                  " post's its own",
                  pages["phone"]["art"] and pages["phone"]["art"]["full"] and pages["desk"]["art"]
                  and pages["desk"]["art"]["side"] and all(p["playing"] for p in pages.values())
                  and all(p["stills"] == [[True, 48], [False, None], [True, 48]] for p in pages.values()),
                  f"{pages}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(45, exc)

    # ------------------------------------------------------------------ 46
    if part(46, "a place: its look, on the way and as a page, nothing to reply to, hidden with what hangs under it; the chain"):
        try:
            aria = someone(b, "aria", "Aria Reyes")
            elio = someone(b, "elio", "Elio Moss")
            bram = someone(b, "bram", "Bram Okafor")
            cora = someone(b, "cora", "Cora Marsh")
            dora = someone(b, "dora", "Dora Park")
            post = make_post(bram, "Section 46, a ride", seed=461)
            c1 = said(elio, post, "Section 46, Elio's comment")
            r1 = said(aria, post, "Section 46, Aria's reply, to be deleted", answer_to=c1)
            r3 = said(cora, post, "Section 46, Cora under Aria's", answer_to=r1)
            ac = aria.client()
            ac.get(f"/p/{post}")
            went = ac.post_json(f"/c/{r1}/delete", {})
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, dora, screen=screen, scheme=scheme)
                    cpg.goto(BASE + f"/c/{c1}")          # Aria's place is in the list on Elio's comment's page
                    ready(cpg)
                    cpg.wait_for_timeout(300)
                    seen[(screen, scheme)] = cpg.evaluate(PLACE_LOOK, r1)
                    close_ctx(cctx, cpg)
            check("a place (the owner's yes, Nov 17, \"the place stays\"): an empty ring where its face was, 1.5px of the"
                  " card's edge; \"This reply was deleted\" in the row's second ink, 4.5:1 or more on the page; no bubble,"
                  " no name, no row; Cora's 1 reply under it, opened by a tap on it: phone and desk, light and dark",
                  went[0] == 200 and went[1].get("place") is True and all(v["ok"] for v in seen.values()),
                  f"delete {went}; { {' '.join(k): v for k, v in seen.items()} }")
            pg = dora.pg
            pg.goto(BASE + f"/c/{r3}")
            ready(pg)
            way = pg.evaluate("() => [...document.querySelectorAll('.cm-way-item')].map(li =>"
                              " (li.querySelector('.cm-way-gone, .cm-way-head b') || {}).textContent)")
            pg.goto(BASE + f"/c/{r1}")
            ready(pg)
            own = pg.evaluate(PLACE_PAGE)
            dc = dora.client()
            dc.get(f"/p/{post}")
            refused = dc.post_json(f"/p/{post}/comments", {"words": "Section 46, to a place", "answer_to": r1})
            check("on the way to Cora's reply the place says \"This reply was deleted\"; its own page shows its ring and those"
                  " words, \"1 reply\" over Cora's (nobody's name to say), and takes no reply: no answer bar, no line, no box,"
                  " no row, and the route refuses one (404)",
                  way == ["Bram Okafor", "Elio Moss", "This reply was deleted"]
                  and own == {"head": "This reply was deleted", "ring": True, "title": "Reply", "heading": "1 reply",
                              "list": [r3], "bar": False, "line": False, "box": False, "row": False}
                  and refused[0] == 404,
                  f"the way {way}; its page {own}; a reply to it {refused}")
            dc.post_json("/@cora/block", {})
            open_post(pg, post)
            hidden = pg.evaluate(SECTION)
            pg.goto(BASE + f"/c/{c1}")
            ready(pg)
            pg.wait_for_timeout(300)
            hidden_page = pg.evaluate(SECTION)
            dc.post_json("/@cora/unblock", {})
            top = next((c for c in hidden["list"] if c["id"] == c1), {"more": "missing"})
            check("a place with nothing under it the viewer may see is not shown to them (Dora blocked Cora): Elio's comment"
                  " counts nothing by its talk cloud and his page lists nothing; a place is never counted",
                  top["more"] is None and hidden["count"] == "1" and hidden_page["list"] == [] and hidden_page["count"] is None,
                  f"{top}; count {hidden['count']}; Elio's page {hidden_page}")
            # THE CHAIN refuses to go down while a place is there: person_id is NOT NULL down there.
            pdb = os.path.join(TMP, "chain-places.db")

            def chain(*args):
                return subprocess.run([sys.executable, "-m", "alembic", "-c", "social/alembic.ini", *args], cwd=ROOT,
                                      env=dict(os.environ, DATABASE_URL=f"sqlite:///{pdb}"), capture_output=True,
                                      text=True, timeout=180)
            up = chain("upgrade", "head")
            con = sqlite3.connect(pdb)
            then = "2026-11-17 10:00:00"
            con.execute("insert into social_people (id, public_id, handle, handle_key, display_name, user_handle, is_admin,"
                        " session_gen, age_confirmed_at, created_at) values (1, 'site:pl', 'pl', 'pl', 'Pl', x'00', 0, 1, ?, ?)",
                        (then, then))
            con.execute("insert into social_posts (id, public_id, person_id, words, skribl_id, created_at)"
                        " values (10, 'P1', 1, 'hi', 'S1', ?)", (then,))
            con.execute("insert into social_comments (id, public_id, post_id, owner_id, person_id, gone, words, created_at)"
                        " values (100, 'G1', 10, 1, null, 'deleted', '', ?)", (then,))
            con.execute("insert into social_comments (id, public_id, post_id, owner_id, person_id, parent_id, answers_id, words,"
                        " created_at) values (101, 'R1', 10, 1, 1, 100, 100, 'kept', ?)", (then,))
            nobody = True
            try:
                con.execute("insert into social_comments (id, public_id, post_id, owner_id, person_id, words, created_at)"
                            " values (102, 'N1', 10, 1, null, 'x', ?)", (then,))
                nobody = False
            except owndb.IntegrityError:
                pass
            con.commit()
            con.close()
            blocked = chain("downgrade", "7db36bfedef0")
            con = sqlite3.connect(pdb)
            whole = (sorted(con.execute("select public_id from social_comments").fetchall()) == [("G1",), ("R1",)]
                     and not con.execute("select 1 from sqlite_master where name like '_alembic_tmp%'").fetchone())
            con.execute("delete from social_comments")
            con.commit()
            con.close()
            down = chain("downgrade", "7db36bfedef0")
            check("the chain: a comment is somebody's or a place (the database refuses nobody's that is no place); going"
                  " down refuses while a place is there, saying so before it changes anything (the table whole); without"
                  " one, it goes down",
                  up.returncode == 0 and nobody and blocked.returncode != 0 and "places" in blocked.stderr and whole
                  and down.returncode == 0,
                  f"up {up.returncode}; nobody's refused {nobody}; down with a place {blocked.returncode}"
                  f" {blocked.stderr.strip().splitlines()[-1:]}; whole {whole}; down {down.returncode}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(46, exc)

    # ------------------------------------------------------------------ 47
    if part(47, "Bluesky's way, our look: each conversation followed down in one column, ten deep, then Read more"):
        try:
            ana = someone(b, "aria", "Aria Reyes")
            eli = someone(b, "elio", "Elio Moss")
            ben = someone(b, "bram", "Bram Okafor")
            cyd = someone(b, "cora", "Cora Marsh")
            dee = someone(b, "dora", "Dora Park")
            # Juno's post, so nobody talking in it is its artist: an answer of the artist's is the reply followed down
            # under a comment, and their conversations come first (section 53); this section reads the thread's own order.
            post = make_post(someone(b, "juno", "Juno Park"), "Section 47, the cottage by the river", seed=471)
            c1 = said(eli, post, "Is that the cottage by the river? I think I know it.")
            ac = ana.client()
            ac.get(f"/p/{post}")
            st, j = ac.post_json(f"/p/{post}/comments", {"words": "It is! Our cat lives there.",
                                                               "answer_to": c1, "payload": drawing(seed=472)})
            r1 = j.get("comment") if st == 200 and isinstance(j, dict) else None
            r2 = said(ben, post, "Yes, the one by the old mill. Good eye.", answer_to=c1)
            r3 = said(eli, post, "Then she needs a friend.", answer_to=r1)
            r4 = said(ana, post, "Ha! They'd be best friends.", answer_to=r3)
            r5 = said(cyd, post, "I'd watch that cartoon every Sunday.", answer_to=r4)
            c2 = said(cyd, post, "Love the little curl of smoke from the chimney.")
            c3 = said(dee, post, "Section 47, a long talk")
            deep, up = [], c3
            for k in range(12):
                up = said((ana, eli)[k % 2], post, f"Section 47, step {k + 1}", answer_to=up)
                deep.append(up)
            out = os.environ.get("TREE_SHOTS")
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    cctx, cpg = browser_as(b, dee, screen=screen, scheme=scheme)
                    open_post(cpg, post)
                    seen[f"{screen} {scheme}"] = {
                        "c1": cpg.evaluate(CHAIN, c1), "c2": cpg.evaluate(CHAIN, c2), "c3": cpg.evaluate(CHAIN, c3),
                        "line1": cpg.evaluate(STRAIGHT, c1), "line3": cpg.evaluate(STRAIGHT, c3),
                        "room": cpg.evaluate(ROOM, [c1, r1, r3, r4, r5, deep[9]]),
                        "counts": cpg.evaluate(COUNTS, [c1, c2])}
                    if out:
                        cpg.locator("#comments").screenshot(path=f"{out}/{screen}-{scheme}-bsky.png")
                    close_ctx(cctx, cpg)
            first = seen["phone light"]
            check("BLUESKY'S WAY, OUR LOOK (the owner's yes, Nov 18): under Elio's comment its conversation followed down"
                  " in the same column, each the first reply to the one above (Aria's, Elio's, Aria's, Cora's), each with"
                  " its count by its talk cloud (3, 2, 1, none); Bram's reply, its second, not shown but counted (5);"
                  " Cora's comment, with none, nothing under it; every face in one column, nothing stepping in: phone"
                  " and desk, light and dark",
                  all(v["c1"]["n"] == "5" and v["c1"]["chain"] == [[r1, "3"], [r3, "2"], [r4, "1"], [r5, None]]
                      and v["c1"]["more"] is None and len(set(v["c1"]["faces"])) == 1
                      and v["c2"]["chain"] == [] and v["c2"]["n"] is None for v in seen.values()),
                  f"{first['c1']}; {first['c2']}")
            check("ten deep, then \"Read 2 more replies\" (Bluesky's own words) to the tenth's own page, a 44px tap, its"
                  " circled plus on the line, centred under the faces: phone and desk, light and dark",
                  all(v["c3"]["n"] == "12" and [x[0] for x in v["c3"]["chain"]] == deep[:10]
                      and [x[1] for x in v["c3"]["chain"]] == [str(n) for n in range(11, 1, -1)]
                      and v["c3"]["more"] and v["c3"]["more"]["words"] == "Read 2 more replies"
                      and v["c3"]["more"]["href"] == f"/c/{deep[9]}" and v["c3"]["more"]["h"] >= 44
                      and abs(v["c3"]["more"]["mid"] - v["c3"]["faces"][0]) <= 1 and len(set(v["c3"]["faces"])) == 1
                      for v in seen.values()), f"{first['c3']}")
            check("the thread's line runs down the conversation, face to face, centred under the faces (the run drawn by"
                  " hand, the piece into a face straight: the owner's A, Dec 10), into Read more where there is one, none"
                  " past the last, and no curve anywhere (nothing of the tree): phone and desk, light and dark",
                  all(v["line1"]["ok"] and v["line3"]["ok"] for v in seen.values()),
                  f"{ {k: (v['line1'], v['line3']) for k, v in seen.items()} }")
            check("the words keep a comment's room at every depth, the drawing its full width: 322px on a phone, 292 on a"
                  " desk",
                  all(set(v["room"]) == ({322} if k.startswith("phone") else {292}) for k, v in seen.items()),
                  f"{ {k: v['room'] for k, v in seen.items()} }")
            check("the count by the talk cloud in the row's own ink, 4.5:1 or more; Reply says it (\"Reply, 5 replies\");"
                  " on a desk in the word's place (the word clipped, still in the button), one with none saying Reply;"
                  " on a phone the icon and the count alone",
                  all(v["counts"][0]["n"] == "5" and v["counts"][0]["label"] == "Reply, 5 replies"
                      and v["counts"][0]["ink"] >= 4.5 and not v["counts"][0]["word"]
                      and v["counts"][1]["n"] is None and v["counts"][1]["word"] == k.startswith("desk")
                      for k, v in seen.items()), f"{ {k: v['counts'] for k, v in seen.items()} }")
            # A TAP ON A REPLY IN THE CONVERSATION OPENS ITS OWN PAGE.
            pg = dee.pg
            pg.set_viewport_size({"width": 1280, "height": 860})
            open_post(pg, post)

            def tap_r3():
                pg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", r3)
                with pg.expect_navigation(timeout=8000):
                    pg.click(f"#c-{r3} > .cm-main .cm-words", timeout=8000)
                return pg.evaluate("() => location.pathname")
            went, err = steps(tap_r3)
            pg.goto(BASE + f"/c/{c1}")
            ready(pg)
            pg.wait_for_timeout(300)
            listed = [(c["id"], c["more"], [a["id"] for a in c["answers"]]) for c in pg.evaluate(SECTION)["list"]]
            check("a tap on a reply in a conversation opens its own page; a comment's own page lists its replies the"
                  " same way, oldest first, each with its conversation followed down (Aria's: Elio's, Aria's, Cora's)",
                  err is None and went == f"/c/{r3}" and listed == [(r1, "3", [r3, r4, r5]), (r2, None, [])],
                  f"went {went} {err}; Elio's page {listed}")
            nctx, npg = browser_as(b, None, screen="phone")
            open_post(npg, post)
            alone = npg.evaluate(CHAIN, c1)
            tally = npg.evaluate(COUNTS, [c1])[0]
            close_ctx(nctx, npg)
            check("signed out: the same conversations, the count alone by the cloud (no Reply to offer), 4.5:1",
                  [x[0] for x in alone["chain"]] == [r1, r3, r4, r5] and tally["tally"] and tally["n"] == "5"
                  and tally["ink"] >= 4.5, f"{alone}; {tally}")
            # REPLYING (a desk): where the conversation is followed down to it, a reply continues it.
            open_post(pg, post)

            def post_reply(to, words):
                answer_box(pg, to)
                pg.fill("[data-cm-words]", words)
                got = pg.evaluate(POST_WATCH)
                found = db("select public_id from social_comments where words = ?", (words,))
                got["id"] = found[0][0] if found else None
                return got
            to_cora = post_reply(r5, "Section 47, Dora to Cora")
            after_cora = pg.evaluate(CHAIN, c1)
            to_elio = post_reply(c1, "Section 47, Dora to Elio")
            after_elio = pg.evaluate(CHAIN, c1)
            to_c2 = post_reply(c2, "Section 47, Dora to Cora's comment")
            after_c2 = pg.evaluate(CHAIN, c2)
            check("REPLYING to the last of a conversation continues it: under Cora's, glowing a moment in the landing's"
                  " tint, every count on the way up saying it (Elio's 6, Aria's 4, Elio's 3, Aria's 2, Cora's 1)",
                  to_cora["id"] and to_cora["shown"] == to_cora["id"] and to_cora["landed"]
                  and after_cora["n"] == "6" and after_cora["chain"] == [[r1, "4"], [r3, "3"], [r4, "2"], [r5, "1"],
                                                                         [to_cora["id"], None]],
                  f"{to_cora}; {after_cora}")
            check("...a reply to one whose first reply already shows (Elio's comment) doesn't show: the count by its"
                  " cloud takes it (7) and glows; and a reply to a comment with none (Cora's) starts its conversation,"
                  " under it",
                  to_elio["id"] and not to_elio["shown"] and to_elio["glow"] and after_elio["n"] == "7"
                  and to_c2["id"] and to_c2["shown"] == to_c2["id"] and after_c2["chain"] == [[to_c2["id"], None]],
                  f"{to_elio}; Elio's {after_elio['n']}; {to_c2}; Cora's {after_c2}")
            gone = pg.evaluate(DELETE_AND_WATCH, [to_cora["id"], "delete"])
            pg.wait_for_timeout(500)
            left = pg.evaluate(CHAIN, c1)
            check("deleting the last of a conversation: it goes, and every count on its way says so (Elio's 6, Cora's"
                  " none)",
                  gone["gone"] and left["n"] == "6" and left["chain"][-1] == [r5, None] and len(left["chain"]) == 4,
                  f"{gone}; {left}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(47, exc)

    if part(48, "the comment you opened: the band behind it, the ring round its face, whose replies follow"):
        # The owner, Nov 18, of a reply's own page: "it doesn't really let me
        # know that's the reply I'm seeing the replies for ... I don't want to
        # make another bubble... but something right?"; then "Yes to c": the
        # highlight's lilac behind it, the violet ring round its face, and
        # "Replies to Eli". A comment of words, a drawn reply (on a desk its
        # drawing has a column of its own) and a place; phone and desk, light
        # and dark; the paint read off pixels.
        try:
            import io as _io
            from PIL import Image as _Img
            aria = someone(b, "aria", "Aria Reyes")
            elio = someone(b, "elio", "Elio Moss")
            bram = someone(b, "bram", "Bram Okafor")
            dora = someone(b, "dora", "Dora Park")
            post = make_post(bram, "Section 48, the cottage by the river", seed=481)
            c1 = said(elio, post, "Section 48, is that the cottage by the river? I think I know it.")
            said(aria, post, "Section 48, it is! Our cat lives there.", answer_to=c1)
            ac = aria.client()
            ac.get(f"/p/{post}")
            st, j = ac.post_json(f"/p/{post}/comments", {"words": "Section 48, the cottage, drawn",
                                                                 "payload": drawing(seed=482), "answer_to": c1})
            d1 = j.get("comment") if st == 200 and isinstance(j, dict) else None
            g1 = said(aria, post, "Section 48, a reply to be deleted", answer_to=c1)
            said(elio, post, "Section 48, under the deleted one", answer_to=g1)
            went = ac.post_json(f"/c/{g1}/delete", {})

            def rgb(s):
                n = [float(x) for x in re.findall(r"[\d.]+", s or "")]
                if (s or "").startswith("color("):
                    n = [v * 255 for v in n[:3]] + n[3:]
                return n[:3] if len(n) >= 3 else [0, 0, 0]

            def rgba(s):
                n = [float(x) for x in re.findall(r"[\d.]+", s or "")]
                if (s or "").startswith("color("):
                    n = [v * 255 for v in n[:3]] + n[3:]
                return (n[:3] if len(n) >= 3 else [0, 0, 0]) + [n[3] if len(n) > 3 else 1.0]

            def judge(got, shot, kind):
                """What the paint and the boxes say for one page, each row on its own: the words, the
                marks and the ring are read against what is painted beside its face, the band or, with
                none, the page."""
                if not got or not got["head"]:
                    return {"why": "no subject"}
                px = lambda x, y: shot.getpixel((max(0, min(shot.width - 1, int(x))), max(0, min(shot.height - 1, int(y)))))  # noqa: E731
                h, m = got["head"], got["meta"] or got["head"]
                mid = (h["t"] + h["b"]) / 2
                ground = px(h["l"] - 7, mid)
                bar = got.get("bar")
                out = {"heading": got["heading"], "gaps": got["gaps"], "line_says": bar and bar["line"], "bar": bar and bar["gap"]}
                # A PHONE'S ANSWER BAR STANDS AT THE FOOT OF THE SCREEN, over whatever
                # part of a long page is there: the band's foot has to be read clear
                # of it, or the bar's own paint is taken for the band's (a drawn
                # reply's page ended right under it, and the probe read the bar).
                if bar and bar["fixed"] and m["b"] + 14 >= bar["top"]:
                    return dict(out, why="the answer bar stands over the band's foot: the page was not scrolled clear of it")
                if got["band"]:
                    # The band is see-through (the owner's pick): what it paints is it over the page beside it.
                    bc, under_it = rgba(got["band"]), px(h["l"] - 16, mid)
                    band = [bc[k] * bc[3] + under_it[k] * (1 - bc[3]) for k in range(3)]
                    off = lambda c: max(abs(a - b) for a, b in zip(c[:3], band))  # noqa: E731
                    inside = {"left": ground, "right": px(h["r"] + 7, mid), "over": px(h["l"] + 60, h["t"] - 6),
                              "under": px(h["l"] + 60, m["b"] + 2)}
                    outside = {"left": px(h["l"] - 16, mid), "right": px(h["r"] + 16, mid),
                               "above": px(h["l"] + 60, h["t"] - 16), "below": px(h["l"] + 60, m["b"] + 12)}
                    if got["desk"] and got["art"]:
                        outside["by the drawing"] = px(h["l"] - 20, mid)
                    out["band"] = got["band"] == got["tint"] and all(off(c) <= 3 for c in inside.values()) \
                        and all(off(c) >= 6 for c in outside.values())
                    out["inside"] = {k: off(c) for k, c in inside.items()}
                    out["outside"] = {k: off(c) for k, c in outside.items()}
                    ln = got["line"]
                    if ln:                     # the way's line: its ink just over the band's edge, the band just under it
                        over, under, beside = px(ln["x"], ln["top"] - 3), px(ln["x"], ln["top"] + 3), px(ln["x"] + 10, ln["top"] - 3)
                        gap = max(abs(a - b) for a, b in zip(over[:3], beside[:3]))
                        out["line"] = off(under) <= 3 and gap >= 6     # in dark the line's ink is 5 off the band: the page tells it
                        out["line_px"] = {"under, off the band": off(under), "over, off the band": off(over), "over, off the page": gap}
                    else:
                        out["line"] = False
                else:
                    out["band"], out["why"], out["line"] = False, "no band", False
                f, rg = got["face"], got["ring"]
                if kind == "place":
                    out["ring"] = rg is not None and rg["style"] == "none"
                elif f and rg:
                    fy = (f["t"] + f["b"]) / 2
                    best = max((px(f["l"] - k, fy + dy) for k in (3, 4, 5) for dy in (-1, 0, 1)), key=lambda c: contrast(c, ground))
                    out["ring_px"] = round(contrast(best, ground), 2)
                    out["ring"] = (rg["style"] == "solid" and rg["width"] == "2px" and rg["offset"] == "3px"
                                   and rg["color"] == rg["ink"] and out["ring_px"] >= 3)
                    out["outline"] = f"{rg['style']} {rg['width']} {rg['offset']}"
                else:
                    out["ring"] = False
                words = [(n, t, round(contrast(rgb(c), ground), 2)) for n, t, c in got["texts"]]
                marks = [round(contrast(rgb(c), ground), 2) for c in got["marks"]]
                out["words"] = bool(words) and all(r >= 4.5 for _, _, r in words) and all(r >= 3 for r in marks)
                out["low"] = [w for w in words if w[2] < 4.5] + [r for r in marks if r < 3]
                out["least"] = min([r for _, _, r in words] + marks) if words else None
                col = h["r"] - h["l"]
                out["squeezed"] = [w for w in got["widths"] if w[1] < col - 1]
                out["moved"] = got["order"] and got["wide"] <= got["vw"] and not out["squeezed"] \
                    and (not got["desk"] or all(g <= 16 for g in got["gaps"])) \
                    and (not got["desk"] or bar is None or bar["gap"] == 18)
                if got["desk"] and kind == "drawn":
                    a = got["art"]
                    # In the middle of what the panel leaves (57): as far from the menu as from the panel, which is 24 before the words.
                    out["moved"] = out["moved"] and a is not None and abs((a["l"] - got["page"]["l"]) - (h["l"] - 24 - a["r"])) <= 1 \
                        and a["r"] <= h["l"] - 47 and a["t"] <= h["t"] - 40
                return out

            seen, post_page = {}, {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    ctx, pg = browser_as(b, dora, screen=screen, scheme=scheme)
                    for kind, at in (("words", c1), ("drawn", d1), ("place", g1)):
                        pg.goto(BASE + f"/c/{at}")
                        ready(pg)
                        # The comment you opened, 40px under the top of the screen where the
                        # page is long enough to bring it there: its band whole in the
                        # picture and clear of a phone's answer bar at the screen's foot.
                        pg.evaluate("""() => { const h = document.querySelector('[data-cm-subject] > .post-head');
                          window.scrollTo(0, 0); if (h) window.scrollTo(0, Math.max(0, h.getBoundingClientRect().top - 40)); }""")
                        pg.wait_for_timeout(400)
                        got = pg.evaluate(FOCUS)
                        shot = _Img.open(_io.BytesIO(pg.screenshot())).convert("RGB")
                        if os.environ.get("SOCIALCOMMENTS_SHOTS"):       # the pictures, kept for a look (not a run's)
                            shot.save(Path(os.environ["SOCIALCOMMENTS_SHOTS"]) / f"{screen}-{scheme}-{kind}.png")
                        seen[(screen, scheme, kind)] = judge(got, shot, kind)
                    open_post(pg, post)
                    post_page[(screen, scheme)] = pg.evaluate("""() => { const a = document.querySelector('.post-page'),
                        f = a && a.querySelector(':scope > .post-head .face-ring');
                      const l = document.querySelector('[data-cm-head]');
                      return { band: a ? getComputedStyle(a, '::before').content : null, ring: f ? getComputedStyle(f).outlineStyle : null,
                               heading: l && !l.hidden ? l.innerText.replace(/\\s+/g, ' ').trim() : null,
                               line: (document.querySelector('.ans-bar .cm-say') || {}).textContent || null }; }""")
                    close_ctx(ctx, pg)
            # (not `say`: that is the suite's own helper, and a section after this one comments with it)
            seen48 = lambda key: {" ".join(k): {x: v.get(x) for x in key} for k, v in seen.items()}  # noqa: E731
            check("THE BAND: the highlight's lilac at 70% over the page (the owner's pick, the mock's softer one) behind the"
                  " comment you opened, from over its face to under its"
                  " time and past its column each side; the page above, below and beside it, and on a desk between its"
                  " drawing and the band: a comment, a drawn reply and a place; phone and desk, light and dark",
                  went[0] == 200 and d1 and all(v.get("band") for v in seen.values()),
                  f"delete {went[0]}; drawn {bool(d1)}; {seen48(('band', 'inside', 'outside', 'why'))}")
            check("THE LINE from the way stops at the band's top edge, never crossing it to the face (the owner, Nov 18:"
                  " \"The line should not go all the way to avatar, just to purple square edge above\"): the band's own"
                  " lilac 3px under the edge where the line runs, the line's ink 3px over it (off the page beside it)",
                  all(v.get("line") for v in seen.values()), f"{seen48(('line', 'line_px'))}")
            check("THE RING: 2px of the small violet words' ink (--accent-ink), 3px out round its face, 3:1 or more on the"
                  " band as painted; a place keeps only its own empty ring",
                  all(v.get("ring") for v in seen.values()), f"{seen48(('ring', 'ring_px', 'outline'))}")
            check("every word on the band 4.5:1 or more (its name, handle, words, counts and time; a place's words), and"
                  " the row's marks 3:1",
                  all(v.get("words") for v in seen.values()), f"{seen48(('least', 'low'))}")
            # WHOSE REPLIES FOLLOW (the owner's yes to C, Nov 18: "Replies to Eli"),
            # kept through the Calm Post Page (Nov 20) in the small label, "3
            # replies to Elio", and in the answer bar's line, "Reply to Elio…".
            # With no reply yet there is no label (nothing to label), and the
            # line alone says whose it is; a place has nobody's name and no bar.
            want48 = {"words": ("3 replies to Elio", "Reply to Elio…"), "drawn": (None, "Reply to Aria…"), "place": ("1 reply", None)}
            check("WHOSE REPLIES FOLLOW is said: \"3 replies to Elio\" over them on Elio's comment's page and \"Reply to"
                  " Elio…\" in its answer bar; Aria's drawn reply has none yet, so no label at all, and its bar says \"Reply"
                  " to Aria…\"; a place's says \"1 reply\" and has no bar; the post's own page says \"4 comments\" and"
                  " \"Say something…\", with no band and no ring",
                  all((v.get("heading"), v.get("line_says")) == want48[k[2]] for k, v in seen.items())
                  and all(v == {"band": "none", "ring": "none", "heading": "4 comments", "line": "Say something…"} for v in post_page.values()),
                  f"{seen48(('heading', 'line_says'))}; the post's {post_page}")
            check("NOTHING MOVED: the page's parts run top to bottom in its order, each as wide as its column, nothing wider"
                  " than the screen; on a"
                  " desk the words' column packed as written (no gap over 16px) however tall a drawing, the answer bar 18px"
                  " under the time, and the drawing in a column of its own from the top, beside every row",
                  all(v.get("moved") for v in seen.values()), f"{seen48(('moved', 'gaps', 'bar', 'squeezed'))}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(48, exc)

    # ------------------------------------------------------------------ 19
    # ------------------------------------------------------------------ 49
    # THE PERSON'S TAP STOPS AT THEIR NAME ON A PAGE OF THEIR OWN TOO (the owner, Nov 21, of a post's card: "Right
    # now profile tap extends past name. It should stop at name"; then yes to the last of that day's list, the
    # same on a post's own page). There the whole block is the link, the name over the @handle, and it ran on to
    # the page's far side: MEASURED 310px on a phone and 280 on a desk for a name 73px wide, so a finger that came
    # down in the empty room beside a name left the post for a profile. A post's page and a comment's own page.
    if part(49, "a page's own head: the person's link is as wide as their name and @handle, and the room beside it does nothing"):
        try:
            juno = someone(b, "juno", "Juno Park")
            al = someone(b, "al_has_a_long_handle", "Al")
            il = someone(b, "ill", "Il")
            theo = someone(b, "theo", "Theo Lind")
            pages49 = {"a post, the name the longer": (f"/p/{make_post(juno, 'Section 49, a snail', seed=491)}", "juno"),
                       "a post, the @handle the longer": (f"/p/{make_post(al, 'Section 49, two letters', seed=492)}", al.handle),
                       "a post, both short": (f"/p/{make_post(il, 'Section 49, the narrowest', seed=493)}", il.handle)}
            p49 = make_post(theo, "Section 49, something to answer", seed=494)
            pages49["a comment"] = (f"/c/{said(juno, p49, 'Section 49, a comment with a page of its own')}", "juno")
            HEAD49 = """() => { const a = document.querySelector('.post-page > .post-head a.post-who'); if (!a) return null;
              const r = a.getBoundingClientRect(), head = a.closest('.post-head').getBoundingClientRect(), g = document.createRange();
              g.selectNodeContents(a.querySelector('.post-name')); const n = g.getBoundingClientRect();
              g.selectNodeContents(a.querySelector('.post-sub')); const h = g.getBoundingClientRect();
              const r2 = v => Math.round(v * 100) / 100;
              return { link: r2(r.width), tall: r2(r.height), name: r2(n.width), at: r2(h.width), room: r2(head.right - r.right),
                       goes: a.getAttribute('href'), on: [n.left + n.width / 2, n.top + n.height / 2], beside: [r.right + 12, n.top + n.height / 2],
                       far: [head.right - 12, n.top + n.height / 2] }; }"""
            seen49 = {}
            for screen in ("phone", "desk"):
                ctx, pg = browser_as(b, theo, screen)
                press = pg.touchscreen.tap if screen == "phone" else pg.mouse.click
                for what, (path, handle) in pages49.items():
                    v = {"handle": handle}
                    try:
                        pg.goto(BASE + path)
                        pg.wait_for_function("() => document.readyState === 'complete' && !!document.querySelector('.post-page > .post-head a.post-who')", timeout=15000)
                        pg.wait_for_timeout(400)
                        v.update(pg.evaluate(HEAD49))
                        for spot in ("beside", "far"):          # the room beside the name, near it and at the page's far side
                            press(*v[spot])
                            pg.wait_for_timeout(700)
                            v[spot + " lands"] = pg.evaluate("() => location.pathname")
                        press(*v["on"])                          # the name itself
                        pg.wait_for_function("() => /^\\/@/.test(location.pathname)", timeout=8000)
                        v["on lands"] = pg.evaluate("() => location.pathname")
                    except Exception as exc:  # noqa: BLE001 -- a head that cannot be read or pressed is this row's red
                        v["stopped"] = str(exc).splitlines()[0][:140]
                    seen49[f"{screen}: {what}"] = dict(v, path=path)
                close_ctx(ctx, pg)
            check("on a post's own page and a comment's, a phone and a desk, the person's link is as wide as the longer of"
                  " their name and @handle (44px at the least) and 44px tall or more, with the head's room left beside it;"
                  " a press 12px past it, and one at the page's far side, stays on the page, and a press on the name opens"
                  " the person's page",
                  len(seen49) == 8 and all("stopped" not in v and abs(v["link"] - max(v["name"], v["at"], 44)) <= 0.5 and v["tall"] >= 44
                                           and v["room"] > 40 and v["goes"] == "/@" + v["handle"]
                                           and v["beside lands"] == v["path"] and v["far lands"] == v["path"]
                                           and v["on lands"] == "/@" + v["handle"] for v in seen49.values())
                  and seen49["phone: a post, the @handle the longer"]["at"] > seen49["phone: a post, the @handle the longer"]["name"] + 40
                  and seen49["phone: a post, the name the longer"]["name"] > seen49["phone: a post, the name the longer"]["at"]
                  and seen49["phone: a post, both short"]["link"] == 44,
                  json.dumps({k: {x: v.get(x) for x in ("link", "name", "at", "room", "beside lands", "far lands", "on lands", "stopped")}
                              for k, v in seen49.items()})[:1500])
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(49, exc)

    # NOTHING THE KEYBOARD REACHES IS UNDER A BAR (the colour audit of Nov 21,
    # fix E). A phone's bar is fixed to the foot of the screen and a post's
    # page stands its answer bar on it: 125px that a control brought into view
    # by Tab (a paired keyboard, Switch Control, a narrow window) was put
    # under, focused and unseen; five stops in a row on this page. The page's
    # scroller keeps that room clear now (social.css, scroll-padding-bottom).
    if part(50, "on a phone nothing the keyboard reaches is under the answer bar or the bar: a post's page, walked with Tab"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")
            p50 = make_post(juno, "Section 50, a page long enough to walk", seed=501)
            for i in range(10):     # ten, so the page is two screens and more in any face (CI's is wider than this box's)
                said(theo if i % 2 else juno, p50, f"Section 50, comment {i + 1}, said so the page runs on past the screen")
            # Each stop at nine points of it: its own, a bar's (which), or something else's. UNDER a bar when five
            # or more of the nine are a bar's. The bars' own buttons are their own.
            AT50 = """() => { const e = document.activeElement; if (!e || e === document.body) return null;
              const r = e.getBoundingClientRect(); let own = 0, bar = 0, n = 0; const which = {};
              for (const fx of [0.15, 0.5, 0.85]) for (const fy of [0.2, 0.5, 0.8]) { n++;
                const x = r.left + r.width * fx, y = r.top + r.height * fy;
                if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) continue;
                const t = document.elementFromPoint(x, y);
                if (t && (t === e || e.contains(t))) { own++; continue; }
                const over = t && t.closest('nav.nav, .ans-bar');
                if (over) { bar++; which[over.classList.contains('ans-bar') ? 'the answer bar' : 'the bar'] = 1; } }
              return { name: (e.getAttribute('aria-label') || e.innerText || '').replace(/\\s+/g, ' ').trim().slice(0, 30), tag: e.tagName.toLowerCase(),
                       y: Math.round(r.top + scrollY), own, bar, n, which: Object.keys(which), inBar: !!e.closest('nav.nav, .ans-bar') }; }"""
            ctx, pg = browser_as(b, theo, "phone")
            pg.goto(BASE + f"/p/{p50}")
            pg.wait_for_function("() => document.readyState === 'complete' && !!document.querySelector('.ans-bar')", timeout=15000)
            pg.wait_for_timeout(600)
            bars = pg.evaluate("""() => { const a = document.querySelector('.ans-bar').getBoundingClientRect(), n = document.querySelector('nav.nav').getBoundingClientRect();
              return { answer: [Math.round(a.top), Math.round(a.height)], bar: [Math.round(n.top), Math.round(n.height)], screen: innerHeight,
                       page: document.documentElement.scrollHeight, fixed: getComputedStyle(document.querySelector('.ans-bar')).position }; }""")
            pg.evaluate("() => { if (document.activeElement) document.activeElement.blur(); window.scrollTo(0, 0); }")
            stops50, seen50 = [], set()
            for _ in range(90):
                pg.keyboard.press("Tab")
                pg.wait_for_timeout(220)
                a = pg.evaluate(AT50)
                if not a:
                    if stops50:
                        break
                    continue
                key = (a["tag"], a["name"], a["y"])
                if key in seen50:
                    break
                seen50.add(key)
                stops50.append(a)
            close_ctx(ctx, pg)
            under50 = [s for s in stops50 if s["bar"] >= 5 and not s["inBar"]]
            own50 = [s for s in stops50 if not s["inBar"]]
            last50 = max((s["y"] for s in own50), default=0)
            check("a post's page on a phone (its answer bar fixed and standing on the bar, the page two screens or more), walked "
                  "with Tab from its top to its foot (twenty stops or more of the page's own, the last within 400px of its end): "
                  "not one of them is under the answer bar or the bar",
                  bars["fixed"] == "fixed" and bars["page"] >= 2 * bars["screen"] and len(own50) >= 20
                  and bars["page"] - last50 < 400 and not under50,
                  f"{len(stops50)} stops ({len(own50)} the page's own), the page {bars['page']}px in a screen of {bars['screen']}, "
                  f"its last stop at {last50}; the bars {bars['answer']} and {bars['bar']}; under a bar: "
                  f"{[(s['name'], s['which'], s['bar'], s['own']) for s in under50][:8]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(50, exc)

    if part(51, "rows, drawn apart: no balloon, every other conversation on a band, the thread's line the same room at both ends, a third of a waver"):
        # ROWS, DRAWN APART (the owner, Dec 10: "I'm not really happy with the way it looks now ... it just seems
        # kinda goofy. lets make it more high end, but still with a tiny artsy sloppy skribl style"; "I like A",
        # to the Comments mock; then "add the space that you have on top beneath the avatar circle to the bottom
        # above the avatar circle ... it's cool if the line is not perfectly straight, but don't put the squiggle").
        try:
            nell = someone(b, "nell", "Nell Avery")
            otto = someone(b, "otto", "Otto Brandt")
            post = make_post(nell, "Section 51, a kite over the dunes", seed=511)
            long_c = said(otto, post, "Section 51: the kite's tail curls like a question mark, and the string runs all the way"
                                      " down to the little figure on the dune.")
            reply = said(nell, post, "It does! I drew the string in one long stroke, from the kite to her hand, without"
                                     " lifting the pen.", answer_to=long_c)
            oc = otto.client()
            oc.get(f"/p/{post}")
            st_l, j_l = oc.post_json(f"/p/{post}/comments", {"words": "Section 51, mine, tall",
                                                                    "payload": drawing(n=40, seed=512, size=(612, 900))})
            linked = j_l.get("comment") if st_l == 200 and isinstance(j_l, dict) else None
            st_a, j_a = oc.post_json(f"/p/{post}/comments", {"words": "", "payload": drawing(n=40, seed=513)})
            alone = j_a.get("comment") if st_a == 200 and isinstance(j_a, dict) else None
            kinds = [long_c, reply, linked, alone]
            seen = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    scale = 3 if screen == "phone" else 2
                    cctx, cpg = browser_as(b, nell, screen=screen, scheme=scheme, scale=scale)
                    open_post(cpg, post)
                    cpg.wait_for_timeout(500)
                    seen[f"{screen} {scheme}"] = {"rows": cpg.evaluate(ROWS51, kinds), "bands": cpg.evaluate(BANDS51),
                                                  "thread": cpg.evaluate(THREAD51, long_c),
                                                  "paint": thread_paint51(cpg, long_c, scale), "glowp": glow_paint51(cpg)}
                    close_ctx(cctx, cpg)
            one = seen["phone light"]
            check("NO BALLOON (the owner's A, Dec 10): nothing of one on the page (no drawn line, no tail), each comment's"
                  " words on the page with no ground, ring, border or outline round them, 12px from its face (the tail's"
                  " 20 no longer needed): words, a reply, a drawing with words and a drawing alone, phone and desk, light"
                  " and dark",
                  all(all(r and r["balloon"] is False and r["ground"] == "rgba(0, 0, 0, 0)" and r["ring"] == "none"
                          and r["border"] == "none" and r["outline"] == "none" and abs(r["room"] - 12) <= 0.5 for r in v["rows"])
                      for v in seen.values()),
                  json.dumps(one["rows"]))
            check("A DRAWING IS THE WHOLE ROW: with words or alone, as wide as the words' column, phone and desk, light"
                  " and dark",
                  all(v["rows"][k] and v["rows"][k]["art"] is not None and abs(v["rows"][k]["art"]) <= 0.5 for v in seen.values() for k in (2, 3)),
                  json.dumps({k: [r["art"] for r in v["rows"]] for k, v in seen.items()}))
            bands = {k: v["bands"] for k, v in seen.items()}
            check("EVERY CONVERSATION LIT FROM BELOW, A GROOVE DRAWN UNDER EACH (the owner's E1, Dec 11: \"if we do everyone"
                  " the light probably should be fainter, and can line be hand drawn with groove?\", \"I like E1\", \"Yes,"
                  " build matched\"): every conversation lit from the middle of its floor by the light the page wears at its"
                  " top, its own purple (body's), fainter (--cm-glow: 3% in dark, 2% in light: the owner's F3, Dec 12, \"The"
                  " fade up shows up too much, maybe less - even fainter?\"), as wide as the conversation and half its height,"
                  " gone a quarter of the way up; no ground; square; under every one but the last, edge to edge, a groove drawn by hand"
                  " (its 6px box straddling the foot), one of two (--cm-groove-a on every other from the first, -b on the"
                  " rest) so two neighbours never match, and nothing under the last; 12px over and 4px under the"
                  " conversation, 10px past it each side, 4px between two; a reply no light or groove of its own: phone and"
                  " desk, light and dark",
                  all(len(v["tops"]) >= 3 and v["page"].startswith("rgba(124, 92, 255,")
                      and v["glow"] == ("rgba(124, 92, 255, 0.02)" if k.endswith("light") else "rgba(124, 92, 255, 0.03)")
                      and v["a"].startswith('url("data:image/svg+xml') and v["b"].startswith('url("data:image/svg+xml')
                      and v["a"] != v["b"]
                      and all(t["cls"] == (i % 2 == 0) and t["ground"] == "rgba(0, 0, 0, 0)"
                              and t["light"] == f"radial-gradient(115% 50% at 50% 106%, {v['glow']} 0%, rgba(0, 0, 0, 0) 60%)"
                              and t["round"] == "0px" and t["pad"] == "12px 10px 4px 10px" and t["side"] == "-10px -10px"
                              and ((t["after"] == '""' and t["groove"] == "0px 0px -3px 6px"
                                    and t["gpaint"] == (v["a"] if i % 2 == 0 else v["b"]))
                                   if i < len(v["tops"]) - 1 else t["after"] == "none")
                              and (i == 0 or t["above"] == "4px") for i, t in enumerate(v["tops"]))
                      and all(g == ["rgba(0, 0, 0, 0)", "none"] for g in v["replies"]) for k, v in bands.items()),
                  json.dumps({k: {x: (y[:60] if isinstance(y, str) else y) for x, y in v.items() if x in ("glow", "page")}
                              for k, v in bands.items()}) + " " + json.dumps(bands["phone light"]["tops"][:2])[:600])
            gp = {k: v["glowp"] for k, v in seen.items()}
            check("...and as painted almost imperceptible, kept down at the line: under every conversation the light at"
                  " the middle of its floor no more than 1.03 from the page (E1's was 1.04), there in light (1.008 or more;"
                  " dark's is a screen level or so), none at its side or its top, and gone a third of the way up (1.004 or"
                  " less: E1's reached past halfway); its groove 1.1 or more against the light over it, and drawn by hand:"
                  " where its line meets its glint sways 0.3 to 1.6px across the conversation (a screen row or more at any"
                  " density; a straight groove keeps one, 0) and never steps more than 1px from one point to the next, a"
                  " twelfth of the way on: phone and desk, light and dark",
                  all(g and all(1.0 <= f <= 1.03 for f in g["floor"]) and (k.endswith("dark") or all(f >= 1.008 for f in g["floor"]))
                      and g["side"] <= g["floor"][0] and g["top"] <= 1.01 and all(r <= 1.004 for r in g["reach"])
                      and all(x >= 1.1 for x in g["strong"]) and all(0.3 <= x <= 1.6 for x in g["sway"])
                      and all(x <= 1.0 for x in g["step"]) for k, g in gp.items()),
                  json.dumps(gp))
            check("LIGHT MODE MATCHED TO DARK (\"Is it me or is light theme more visible?\", then \"Yes, build matched\"): on"
                  " each screen the light at the middle of a floor reads the same in both themes, within 0.02, and the groove"
                  " within 0.1",
                  all(gp[f"{sc} light"] and gp[f"{sc} dark"]
                      and abs(gp[f"{sc} light"]["floor"][0] - gp[f"{sc} dark"]["floor"][0]) <= 0.02
                      and abs(gp[f"{sc} light"]["strong"][0] - gp[f"{sc} dark"]["strong"][0]) <= 0.1 for sc in ("phone", "desk")),
                  json.dumps({k: (v["floor"][0], v["strong"][0]) if v else None for k, v in gp.items()}))
            th = {k: v["thread"] for k, v in seen.items()}
            check("THE THREAD'S LINE, THE SAME ROOM AT BOTH ENDS (\"add the space that you have on top beneath the avatar"
                  " circle to the bottom above the avatar circle\"): it leaves the face 4px under it and meets the reply's"
                  " face 4px above it, its run and the piece into the next face meeting end to end, both centred under the"
                  " faces: phone and desk, light and dark",
                  all(t and abs(t["under"] - 4) <= 0.5 and abs(t["above"] - 4) <= 0.5 and abs(t["meet"]) <= 0.5
                      and abs(t["runX"]) <= 0.5 and abs(t["inX"]) <= 0.5 for t in th.values()),
                  json.dumps(th["phone light"]))
            paints = {k: v["paint"] for k, v in seen.items()}
            # A THIRD OF THE WAVER (the owner, Dec 10, on their phone: "The vertical line looks too wiggly"; then "a
            # third" to the mock): as painted, a third sways about 0.28px, the waver before it 0.84, a straight line 0.
            check("NOT PERFECTLY STRAIGHT, NOT WIGGLY, NEVER A SQUIGGLE (\"it's cool if the line is not perfectly"
                  " straight, but don't put the squiggle\"; then \"too wiggly\" and \"a third\"): its run is drawn by hand (a"
                  " mask) and the piece into the next face is straight (none); as painted down the run, its middle sways"
                  " 0.15 to 0.5px and never more than 0.6px from the faces' middle, moving at most a tenth of a pixel from"
                  " one of the screen's rows to the next: phone (3 to 1) and desk (2 to 1), light and dark",
                  all(t and t["runMask"].startswith('url("data:image/svg') and t["inMask"] == "none" for t in th.values())
                  and all(p and p.get("rows", 0) >= 0.8 * p.get("of", 1) and 0.15 <= p["sway"] <= 0.5 and p["most"] <= 0.6
                          and p["step"] <= 0.1 for p in paints.values()),
                  json.dumps(paints))
            # EACH KEEPS ITS BAND AS A COMMENT ARRIVES (the owner's "never jumpy"): posted through the box, a new
            # conversation comes in at the top on the band the one under it does not wear, and nothing already
            # there changes colour.
            actx, apg = browser_as(b, nell, screen="phone")
            open_post(apg, post)
            before51 = apg.evaluate("() => [...document.querySelector('[data-cm-list]').children].filter(e => e.classList.contains('cm')).map(e => [e.dataset.comment, getComputedStyle(e).backgroundImage, getComputedStyle(e, '::after').backgroundImage])")
            open_box(apg)
            apg.fill("[data-cm-words]", "Section 51, one more, posted while you watch")
            came = apg.evaluate(POST_AND_WATCH)
            apg.wait_for_function(GONE, timeout=8000)
            apg.wait_for_timeout(500)
            after51 = apg.evaluate("() => [...document.querySelector('[data-cm-list]').children].filter(e => e.classList.contains('cm')).map(e => [e.dataset.comment, getComputedStyle(e).backgroundImage, getComputedStyle(e, '::after').backgroundImage])")
            close_ctx(actx, apg)
            check("A CONVERSATION ARRIVES AND NOTHING CHANGES: posted through the box, the new one at the top in the"
                  " light every one wears and with the groove the one under it does not draw, every one already there as"
                  " it was (as styled, its light and its groove)",
                  bool(came.get("id")) and len(after51) == len(before51) + 1 and after51[0][0] == came["id"]
                  and after51[0][1] == after51[1][1] != "none" and after51[0][2] != after51[1][2] and after51[1:] == before51,
                  json.dumps({"before": before51, "after": after51}))
            # A drawing played: it keeps the words' column (nothing grows into a balloon's room now).
            gctx, gpg = browser_as(b, nell, screen="phone", scale=3)
            open_post(gpg, post)
            gpg.evaluate("(id) => document.getElementById('c-' + id).scrollIntoView({ block: 'center' })", linked)
            gpg.wait_for_timeout(300)
            gpg.click(f"#c-{linked} > .cm-main > .cm-art .skribl-inline", timeout=8000)
            gpg.wait_for_function("(id) => { const l = document.querySelector('#c-' + id + ' .skribl-inline-line');"
                                  " return !!l && !l.classList.contains('is-waiting'); }", arg=linked, timeout=20000)
            gpg.wait_for_timeout(600)
            played = gpg.evaluate(ROWS51, [linked])[0]
            close_ctx(gctx, gpg)
            check("...and once it has played it keeps the words' column, nothing grown round it",
                  bool(played) and abs(played["art"]) <= 0.5 and played["balloon"] is False, json.dumps(played))
            # NO SCRIPT: nothing of the look waits for one now.
            nctx, npg = browser_as(b, nell, screen="phone", scale=3)
            npg.route("**/comments.js*", lambda r: r.abort())
            open_post(npg, post)
            npg.wait_for_timeout(400)
            bare = npg.evaluate(ROWS51, [long_c, alone])
            nth = npg.evaluate(THREAD51, long_c)
            close_ctx(nctx, npg)
            check("WITH NO SCRIPT the comments look the same: no balloon, 12px from the face, the thread's line 4px from both"
                  " faces",
                  all(r and r["balloon"] is False and abs(r["room"] - 12) <= 0.5 for r in bare)
                  and bool(nth) and abs(nth["under"] - 4) <= 0.5 and abs(nth["above"] - 4) <= 0.5,
                  json.dumps({"rows": bare, "thread": nth}))
            # LANDING (Activity, #c-<id>) glows on the band's own shape, and a hidden comment's quiet line keeps to it.
            lctx, lpg = browser_as(b, nell, screen="phone")
            open_post(lpg, post)
            land = lpg.evaluate("""() => { const li = [...document.querySelector('[data-cm-list]').children].filter(e => e.classList.contains('cm'))[1];
              li.style.setProperty('--cm-own', '100px'); li.classList.add('is-landed'); const cs = getComputedStyle(li, '::before');
              const glow = { top: cs.top, h: cs.height, left: cs.left, right: cs.right, round: cs.borderTopLeftRadius };   // read now: a computed style is live
              const fl = document.createElement('button'); fl.className = 'cm-fold-line'; li.classList.add('is-quiet'); li.prepend(fl);
              const fs = getComputedStyle(fl), q = [fs.top, fs.left, fs.right].join(' '); fl.remove(); li.classList.remove('is-quiet', 'is-landed');
              return { glow: [glow.top, glow.h, glow.left, glow.right, glow.round].join(' '), quiet: q }; }""")
            close_ctx(lctx, lpg)
            check("a conversation you land on glows on its own shape (from its top, its own height, edge to edge, square"
                  " as it is since the owner's I), and a hidden one's quiet line keeps inside it, its eye where the face"
                  " would be",
                  land == {"glow": "0px 100px 0px 0px 0px", "quiet": "0px 10px 10px"}, json.dumps(land))
            hctx, hpg = browser_as(b, nell, screen="phone")
            hpg.emulate_media(forced_colors="active")
            open_post(hpg, post)
            hpg.wait_for_timeout(300)
            hc = hpg.evaluate("""(id) => { const li = document.getElementById('c-' + id), main = li.querySelector(':scope > .cm-main');
                const m = getComputedStyle(main, '::before');
                const t = document.createElement('span'); t.style.color = 'CanvasText'; document.body.appendChild(t);
                const ink = getComputedStyle(t).color; t.remove();
                const top = [...document.querySelector('[data-cm-list]').children].filter(e => e.classList.contains('cm'))[0];
                const g = getComputedStyle(top, '::after');
                return { run: [m.backgroundColor, m.opacity], ink, groove: [g.backgroundColor, g.height, g.backgroundImage] }; }""", long_c)
            close_ctx(hctx, hpg)
            check("Windows' High Contrast: the thread's line is drawn in the mode's own ink, whole; and the groove, whose"
                  " drawn colours it cannot set, is a 1px line in that ink",
                  hc["run"] == [hc["ink"], "1"] and hc["groove"] == [hc["ink"], "1px", "none"], json.dumps(hc))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(51, exc)

    if part(52, "hide a comment from your post: the eye in its ⋯, one quiet line for you, out of the list and the count for"
                " everybody but its author, with what hangs under it; Undo; Show on my post"):
        # HIDE A COMMENT (the owner's "all yes" to Talking, mocked, Nov 28: draw-backs' eye, for a comment; Remove
        # stays, under it). Its own people: section 6 spends "ivy"'s hour of comments on purpose.
        try:
            ivy = someone(b, "ivyh", "Ivy Sol")
            jon = someone(b, "jonh", "Jon Ash")
            kit = someone(b, "kith", "Kit Bay")
            post = make_post(ivy, "Section 52, a heron", seed=52)
            jon_c = said(jon, post, "Section 52, Jon's")
            kit_c = said(kit, post, "Section 52, Kit's")
            kit_under_jon = said(kit, post, "Section 52, Kit under Jon", answer_to=jon_c)

            def hide(who, cid, on=True):
                c = who.client()
                c.get(f"/p/{post}")
                return c.post_json(f"/c/{cid}/hide", {"hidden": on})

            def seen52(who):
                open_post(who.pg, post)
                sec = who.pg.evaluate(SECTION)
                return {"count": sec["count"], "shown": sorted(c["words"] for c in sec["list"]),
                        "answers": sorted(a["words"] for c in sec["list"] for a in c["answers"])}

            ref = {"signed out": Client().post_json(f"/c/{jon_c}/hide", {"hidden": True}, token=False)[0],
                   "not her post": hide(kit, jon_c)[0], "its author": hide(jon, jon_c)[0],
                   "not a yes or a no": hide(ivy, jon_c, "yes")[0], "not there": hide(ivy, "nothing0000")[0]}
            ivy_own = said(ivy, post, "Section 52, Ivy's own")
            own = hide(ivy, ivy_own)[0]
            check("hiding refused but to the one whose post it is, on somebody else's: signed out (no token) 403, not"
                  " her post, its author, her own, not there 404; not a yes or a no 400; nothing hidden",
                  ref == {"signed out": 403, "not her post": 404, "its author": 404, "not a yes or a no": 400,
                          "not there": 404} and own == 404
                  and db("select count(*) from social_comments where owner_hidden_at is not null")[0][0] == 0,
                  json.dumps({**ref, "her own": own}))
            # IN HER ⋯: the row, a tap, the fold, the toast.
            open_post(ivy.pg, post)
            ivy.pg.click(f"#c-{jon_c} > .cm-main [data-cm-menu]")
            ivy.pg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
            ivy.pg.wait_for_timeout(450)
            row = ivy.pg.evaluate("""() => { const r = document.querySelector('#commentSheet [data-cm-act=hide]');
              return r && !r.hidden ? [r.querySelector('[data-cm-hide-name]').textContent, r.querySelector('[data-cm-hide-say]').textContent] : null; }""")
            # The fold, read on every frame from the tap: the comment's room only shrinks, never jumps.
            ivy.pg.evaluate("""(id) => { const li = document.getElementById('c-' + id); window.__h52 = [];
              const tick = () => { window.__h52.push(Math.round(li.getBoundingClientRect().height * 10) / 10);
                if (window.__h52.length < 90) requestAnimationFrame(tick); }; requestAnimationFrame(tick); }""", jon_c)
            ivy.pg.click("#commentSheet [data-cm-act=hide]")
            ivy.pg.wait_for_timeout(1700)
            frames = ivy.pg.evaluate("() => window.__h52")
            fold = ivy.pg.evaluate("""(id) => { const li = document.getElementById('c-' + id), f = li.querySelector(':scope > .cm-fold-line');
              return { quiet: li.classList.contains('is-quiet'), hid: li.hasAttribute('data-hid'),
                       line: f ? f.innerText.replace(/\\s+/g, ' ').trim() : null }; }""", jon_c)
            toast = ivy.pg.evaluate("() => { const t = document.querySelector('[data-site-toasts]'); return t ? t.innerText.replace(/\\s+/g, ' ').trim() : null; }")
            kept = db("select owner_hidden_at is not null from social_comments where public_id = ?", (jon_c,))
            # Not `steps`: that is the suite's own helper, and a later section calls it.
            drops = [frames[i] - frames[i + 1] for i in range(len(frames) - 1)]
            moved = [d for d in drops if abs(d) > 0.05]
            span = (frames[0] - frames[-1]) if frames else 0
            check("in her ⋯ on somebody's comment, \"Hide from my post\" with its line; a tap: the sheet goes, the comment"
                  " folds to one quiet line (\"A comment you hid. Show\"), its room closing over several frames, never"
                  " back, none more than half the way; the toast says so with Undo; the site has it",
                  row == ["Hide from my post", "Only you and they will see it. Nobody is told."]
                  and fold == {"quiet": True, "hid": True, "line": "A comment you hid. Show"}
                  and toast is not None and "Hidden from your post. Nobody is told." in toast and "Undo" in toast
                  and kept == [(1,)] and span > 20 and len(moved) >= 6 and all(d >= -0.05 for d in drops)
                  and max(moved or [span]) <= span / 2,
                  json.dumps({"row": row, "fold": fold, "toast": toast, "kept": kept, "span": span, "moving": len(moved),
                              "biggest": max(moved) if moved else None, "back": [d for d in drops if d < -0.05][:3]}))
            others = {"kit (wrote under it)": seen52(kit), "jon (wrote it)": seen52(jon), "ivy": seen52(ivy)}
            nctx, npg = browser_as(b, None)
            open_post(npg, post)
            sec_n = npg.evaluate(SECTION)
            close_ctx(nctx, npg)
            page_n = Client().get(f"/c/{jon_c}")[0]
            check("hidden: out of the list and the count for everybody else, with the reply under it (Kit, who wrote that"
                  " reply, and signed out; its own page gone to them); Jon who wrote it sees it as ever; Ivy sees it, folded",
                  others["kit (wrote under it)"]["shown"] == ["Section 52, Ivy's own", "Section 52, Kit's"]
                  and others["kit (wrote under it)"]["count"] == "2"
                  and sorted(c["words"] for c in sec_n["list"]) == ["Section 52, Ivy's own", "Section 52, Kit's"]
                  and sec_n["count"] == "2" and page_n == 404
                  and "Section 52, Jon's" in others["jon (wrote it)"]["shown"] and others["jon (wrote it)"]["count"] == "4"
                  and others["ivy"]["count"] == "4",
                  json.dumps({**others, "signed out": [sec_n["count"], [c["words"] for c in sec_n["list"]]], "page": page_n}))
            # UNDO, from the toast: the comment opens again, and the site has it.
            open_post(ivy.pg, post)
            folded_again = ivy.pg.evaluate("(id) => document.getElementById('c-' + id).classList.contains('is-quiet')", jon_c)
            ivy.pg.click(f"#c-{jon_c} > .cm-fold-line")         # Show, as a muted one's: then its ⋯
            ivy.pg.wait_for_timeout(900)
            ivy.pg.click(f"#c-{jon_c} > .cm-main [data-cm-menu]")
            ivy.pg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
            ivy.pg.wait_for_timeout(450)
            row2 = ivy.pg.evaluate("() => document.querySelector('#commentSheet [data-cm-hide-name]').textContent")
            ivy.pg.keyboard.press("Escape")
            ivy.pg.wait_for_timeout(500)
            hide(ivy, kit_c)
            open_post(ivy.pg, post)
            ivy.pg.click(f"#c-{kit_c} > .cm-fold-line")
            ivy.pg.wait_for_timeout(900)
            ivy.pg.click(f"#c-{kit_c} > .cm-main [data-cm-menu]")
            ivy.pg.wait_for_function(OPEN, arg="commentSheet", timeout=10000)
            ivy.pg.wait_for_timeout(450)
            ivy.pg.click("#commentSheet [data-cm-act=hide]")       # Show on my post
            ivy.pg.wait_for_timeout(1500)
            shown_again = ivy.pg.evaluate("(id) => { const li = document.getElementById('c-' + id); return [li.classList.contains('is-quiet'), li.hasAttribute('data-hid')]; }", kit_c)
            shown_db = db("select owner_hidden_at from social_comments where public_id = ?", (kit_c,))
            ivy.pg.click("[data-site-toasts] [data-mute-undo]")
            ivy.pg.wait_for_timeout(1700)
            undone = ivy.pg.evaluate("(id) => { const li = document.getElementById('c-' + id); return [li.classList.contains('is-quiet'), li.hasAttribute('data-hid')]; }", kit_c)
            hidden_now = db("select public_id from social_comments where owner_hidden_at is not null order by public_id")
            check("after a reload it is still one quiet line, and her ⋯ says \"Show on my post\"; a tap on that opens it"
                  " again for everybody, and Undo in its toast hides it again",
                  folded_again is True and row2 == "Show on my post" and shown_again == [False, False] and shown_db == [(None,)]
                  and undone == [True, True] and sorted(r[0] for r in hidden_now) == sorted([jon_c, kit_c]),
                  json.dumps({"folded": folded_again, "row": row2, "shown": shown_again, "undone": undone,
                              "hidden": [r[0] for r in hidden_now]}))
            # ACTIVITY FOLLOWS IT: a hidden reply written to Kit, and a mention of Lou in a hidden comment, are
            # nobody's row (theirs only while shown).
            lou = someone(b, "louh", "Lou Fenn")
            hide(ivy, kit_c, False)
            to_kit = said(jon, post, "Section 52, Jon to Kit", answer_to=kit_c)
            at_lou = said(jon, post, "Section 52, hello @louh")

            def act_has(who, words):
                return words in who.client().get("/activity")[1]

            before_a = {"kit": act_has(kit, "Section 52, Jon to Kit"), "lou": act_has(lou, "Section 52, hello @louh")}
            hide(ivy, to_kit)
            hide(ivy, at_lou)
            after_a = {"kit": act_has(kit, "Section 52, Jon to Kit"), "lou": act_has(lou, "Section 52, hello @louh"),
                       "ivy": act_has(ivy, "Section 52, hello @louh")}
            check("Activity follows it: a reply to Kit and a mention of Lou are rows of theirs while shown, and nobody's"
                  " once hidden; Ivy, whose post it is, still has hers",
                  before_a == {"kit": True, "lou": True} and after_a == {"kit": False, "lou": False, "ivy": True},
                  json.dumps({"before": before_a, "after": after_a}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(52, exc)

    if part(53, "the artist's conversations first, then the people you follow, then everybody else, newest first; the"
                " artist's answer is the reply followed; \"Artist\" by their name; on their own post nothing moves"):
        # THE ARTIST'S ANSWERS FIRST (the owner's "All yes", Nov 28, to the mock's B: Bluesky's order). Its own people.
        try:
            art = someone(b, "artq", "Ari Quill")
            tea = someone(b, "teaq", "Tea Quin")
            ana = someone(b, "anaq", "Ana Quay")
            bo = someone(b, "boqq", "Bo Quell")
            xi = someone(b, "xiqq", "Xi Quarry")
            vee = someone(b, "veeq", "Vee Quest")
            post = make_post(art, "Section 53, a cat on a fence", seed=53)
            bo_c = said(bo, post, "Section 53, Bo's")
            tea_c = said(tea, post, "Section 53, Tea's")
            ana_c = said(ana, post, "Section 53, Ana's")
            xi_c = said(xi, post, "Section 53, Xi's")
            ana_r = said(ana, post, "Section 53, Ana to Tea", answer_to=tea_c)      # the older reply under Tea's
            art_r = said(art, post, "Section 53, Ari to Tea", answer_to=tea_c)      # the artist's answer, newer
            art_b = said(art, post, "Section 53, Ari to Bo", answer_to=bo_c)
            art_own = said(art, post, "Section 53, Ari's own")
            vc = vee.client()
            vc.get("/")
            fo53 = vc.post_json("/@anaq/follow", {"following": True})[0]
            READ53 = r"""() => [...document.querySelectorAll('[data-cm-list] > .cm')].map(li => ({ id: li.dataset.comment,
              artist: !!li.querySelector(':scope > .cm-main .cm-head .cm-artist'),
              chain: [...li.querySelectorAll(':scope > .cm-chain > .cm')].map(a => [a.dataset.comment,
                       !!a.querySelector(':scope > .cm-main .cm-head .cm-artist')]) }))"""

            def seen53(pg, url):
                pg.goto(BASE + url)
                ready(pg)
                pg.wait_for_timeout(300)
                return pg.evaluate(READ53)

            def order(got):
                return [c["id"] for c in got]

            def under(got, cid):
                return next((c["chain"] for c in got if c["id"] == cid), None)

            as_vee = seen53(vee.pg, f"/p/{post}")
            octx, opg = browser_as(b, None, "phone")
            as_out = seen53(opg, f"/p/{post}")
            close_ctx(octx, opg)
            as_art = seen53(art.pg, f"/p/{post}")
            artist_ids = {art_own, art_r, art_b}
            marks = {c["id"]: c["artist"] for c in as_vee} | {a: m for c in as_vee for a, m in c["chain"]}
            check("to Vee: the artist's own comment and the conversations the artist answered first (Tea's, then Bo's,"
                  " newest first), then Ana's (whom she follows), then Xi's; under Tea's the artist's answer, not Ana's older"
                  " reply; \"Artist\" by the artist's name, every time, and nobody else's",
                  None not in (bo_c, tea_c, ana_c, xi_c, ana_r, art_r, art_b, art_own) and fo53 == 200
                  and order(as_vee) == [art_own, tea_c, bo_c, ana_c, xi_c]
                  and (under(as_vee, tea_c) or [[None]])[0] == [art_r, True] and (under(as_vee, bo_c) or [[None]])[0] == [art_b, True]
                  and all(m == (cid in artist_ids) for cid, m in marks.items()),
                  json.dumps({"order": order(as_vee), "want": [art_own, tea_c, bo_c, ana_c, xi_c],
                              "under Tea's": under(as_vee, tea_c), "want under": art_r, "marks": marks}))
            check("signed out: the artist's conversations first, then everybody else, newest first (Xi's before Ana's);"
                  " under Tea's the artist's answer",
                  order(as_out) == [art_own, tea_c, bo_c, xi_c, ana_c] and (under(as_out, tea_c) or [[None]])[0][0] == art_r,
                  json.dumps({"order": order(as_out), "under Tea's": under(as_out, tea_c)}))
            check("on the artist's own post nothing moves: newest first, and under Tea's the oldest reply, Ana's, as ever",
                  order(as_art) == [art_own, xi_c, ana_c, tea_c, bo_c] and (under(as_art, tea_c) or [[None]])[0][0] == ana_r,
                  json.dumps({"order": order(as_art), "under Tea's": under(as_art, tea_c)}))
            # A COMMENT'S OWN PAGE: the artist's replies first among its replies; to the artist, oldest first.
            page_vee = seen53(vee.pg, f"/c/{tea_c}")
            page_art = seen53(art.pg, f"/c/{tea_c}")
            check("on Tea's comment's own page, the artist's reply first among its replies; to the artist, oldest first",
                  order(page_vee) == [art_r, ana_r] and order(page_art) == [ana_r, art_r],
                  json.dumps({"vee": order(page_vee), "artist": order(page_art)}))
            # THE MARK, as painted: small violet words on lilac, on the name's own line, the head no taller for it.
            MARK53 = r"""([mine, other]) => { const head = id => document.querySelector('#c-' + id + ' > .cm-main .cm-head');
              const h = head(mine), o = head(other), t = h && h.querySelector('.cm-artist'), n = h && h.querySelector('.cm-name');
              if (!t || !o || !n) return null;
              const probe = document.createElement('span'); probe.style.cssText = 'color: var(--accent-ink); background: var(--btn2-bg)';
              t.parentNode.append(probe); const want = getComputedStyle(probe); const ink = want.color, ground = want.backgroundColor; probe.remove();
              const cs = getComputedStyle(t), r = t.getBoundingClientRect(), nr = n.getBoundingClientRect();
              const at = document.elementFromPoint(r.left + 6, r.top + r.height / 2);
              const rgb = c => (c.match(/[\d.]+/g) || []).map(Number);
              const lum = c => { const v = rgb(c).slice(0, 3).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]; };
              const a = lum(cs.color), g = lum(cs.backgroundColor);
              return { ink: cs.color === ink, ground: cs.backgroundColor === ground, opaque: (rgb(cs.backgroundColor)[3] ?? 1) === 1,
                       size: cs.fontSize, weight: cs.fontWeight, painted: !!at && (at === t || t.contains(at)),
                       ratio: Math.round(((Math.max(a, g) + 0.05) / (Math.min(a, g) + 0.05)) * 100) / 100,
                       tall: Math.round(h.getBoundingClientRect().height * 10) / 10, other: Math.round(o.getBoundingClientRect().height * 10) / 10,
                       line: Math.abs((r.top + r.bottom) / 2 - (nr.top + nr.bottom) / 2) <= 3, beside: r.left >= nr.right - 0.5 }; }"""
            marks53 = {}
            for screen in ("phone", "desk"):
                for scheme in ("light", "dark"):
                    mctx, mpg = browser_as(b, vee, screen=screen, scheme=scheme)
                    mpg.goto(BASE + f"/p/{post}")
                    ready(mpg)
                    mpg.wait_for_timeout(300)
                    marks53[f"{screen} {scheme}"] = mpg.evaluate(MARK53, [art_own, xi_c])
                    close_ctx(mctx, mpg)
            check("\"Artist\", as painted: --accent-ink on --btn2-bg (an opaque lilac), 13px, 600, 4.5:1 or more, beside the"
                  " name on its line, the head no taller than one without it: phone and desk, light and dark",
                  all(m and m["ink"] and m["ground"] and m["opaque"] and m["size"] == "13px" and m["weight"] == "600"
                      and m["painted"] and m["ratio"] >= 4.5 and m["line"] and m["beside"] and abs(m["tall"] - m["other"]) <= 0.5
                      for m in marks53.values()),
                  json.dumps(marks53))
            # LOAD MORE, PART AFTER PART: three conversations the artist answered, and 21 of everybody else's.
            post2 = make_post(art, "Section 53, a long thread", seed=531)
            talked = [said(w, post2, f"Section 53, answered {i}") for i, w in enumerate((tea, bo, xi))]
            for i, cid in enumerate(talked):
                said(art, post2, f"Section 53, Ari answers {i}", answer_to=cid)
            rest = [said((xi, bo, tea)[i % 3], post2, f"Section 53, more {i}") for i in range(21)]

            def tops(html):
                out, depth = [], 0
                for m in re.finditer(r'<(/?)(li|ol)\b([^>]*)>', html):
                    close, tag, attrs = m.group(1), m.group(2), m.group(3)
                    if tag == "ol":
                        depth += -1 if close else 1
                    elif not close and depth == 0:
                        got = re.search(r'data-comment="([^"]+)"', attrs)
                        if got:
                            out.append(got.group(1))
                return out
            first = json.loads(vc.get(f"/p/{post2}/comments")[1])
            second = json.loads(vc.get(f"/p/{post2}/comments?before={urllib.parse.quote(first.get('next') or '')}")[1])
            p1, p2 = tops(first.get("html", "")), tops(second.get("html", ""))
            want = list(reversed(talked)) + list(reversed(rest))
            check("Load more carries on part after part: the artist's three conversations and 17 of everybody else's, then"
                  " the other 4; each once, none missed, in order",
                  None not in talked + rest and len(p1) == 20 and (first.get("next") or "").startswith("e.")
                  and p1 + p2 == want and not second.get("next"),
                  json.dumps({"first": len(p1), "next": (first.get("next") or "")[:2], "second": len(p2),
                              "same": p1 + p2 == want, "missing": len(set(want) - set(p1 + p2)), "twice": len(p1 + p2) - len(set(p1 + p2))}))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(53, exc)

    # ------------------------------------------------------------------ 54
    # THREE TAPS FOR A DRAWING IN A COMMENT (the owner's yes, Dec 12, to the mock: "Draw, Done, Post", as Draw back
    # goes). The box's editors ask for it (comments.py: lines=1, into=comment; Skribl's routes.py _composing_for):
    # the drawing comes straight back from Done (the Pad) and Add (Flip), and the sheet's two choices are lines
    # under it, each a Change that opens the sheet, which says the drawing goes into a comment.
    if part(54, "three taps for a drawing in a comment: Draw, Done, Post; its two choices as lines under it, each a Change"
                " opening the sheet, which says comment"):
        try:
            juno = someone(b, "juno", "Juno Park")
            mira = someone(b, "mira", "Mira Okafor")
            p54 = make_post(juno, "Section 54, a sun", seed=541)
            pg = mira.pg
            open_post(pg, p54)
            sheet_js = """() => ({ open: !!document.getElementById('postOverlay') && !document.getElementById('postOverlay').hidden,
              head: (document.querySelector('.post-head-words') || {}).textContent, sub: (document.getElementById('postSub') || {}).textContent,
              button: (document.getElementById('postSubmitLabel') || {}).textContent,
              tick: [...document.querySelectorAll('#postSheet label')].filter(l => l.getClientRects().length)
                      .map(l => l.textContent.trim()).filter(t => /gallery/i.test(t)) })"""

            def done_back():
                open_box(pg)
                pg.click("[data-cm-open=pad]", timeout=8000)
                fr = editor_frame(pg, "skribl-pad")
                src = pg.evaluate("() => document.querySelector('#commentPad iframe').getAttribute('src')")
                back = add_from_pad(pg, fr) if fr else {}
                return {"src": src or "", "back": back, "drafted": pg.evaluate(DRAFT)}

            got, err = steps(done_back)
            back, drafted = got.get("back") or {}, got.get("drafted") or {}
            check("Draw opens the Pad asking for three taps (lines=1, into=comment), and Done hands the drawing straight"
                  " back into the box, no sheet on the way, its choices as lines under it: Viewers start at Auto,"
                  " Before Play: the finished drawing, each with its Change, and its wrapping paper, none, Add",
                  err is None and "lines=1" in got.get("src", "") and "into=comment" in got.get("src", "")
                  and back.get("straight") and drafted.get("shown") and drafted.get("attached")
                  and back.get("lines") == ["Viewers start at Auto · Change", "Before Play: the finished drawing · Change",
                                            "Wrapping paper: none · Add"],
                  f"{got}; stopped {err}")

            def change_before():
                pg.click('[data-cm-show="before"]', timeout=8000)
                fr = editor_frame(pg, "skribl-pad")
                fr.wait_for_function("() => { const o = document.getElementById('postOverlay'); return !!o && !o.hidden; }",
                                     timeout=10000)
                pg.wait_for_timeout(600)
                said = fr.evaluate(sheet_js)
                fr.evaluate("() => { const r = document.getElementById('postWrapRange'); r.value = '1';"
                            " r.dispatchEvent(new Event('input', { bubbles: true })); }")
                pg.wait_for_timeout(400)
                fr.click("#postSubmitBtn")
                pg.wait_for_function(EDITOR_GONE, arg="commentPad", timeout=10000)
                pg.wait_for_timeout(700)
                return {"said": said, "lines": pg.evaluate(CM_LINES)}

            got, err = steps(change_before)
            said54, lines = got.get("said") or {}, got.get("lines") or []
            check("a Change under Before Play opens the editor's own sheet on the drawing, saying it goes into a comment"
                  " (Add to your comment; It goes in your comment, and plays there; Add to comment), no gallery tick;"
                  " the first line chosen there and Add, the line says it",
                  err is None and said54.get("open") and said54.get("head") == "Add to your comment"
                  and said54.get("sub") == "It goes in your comment, and plays there" and said54.get("button") == "Add to comment"
                  and not said54.get("tick") and len(lines) == 3 and lines[0] == "Viewers start at Auto · Change"
                  and re.fullmatch(r"Before Play: the drawing at \d+:\d\d · Change", lines[1] or "") is not None
                  and lines[2] == "Wrapping paper: none · Add",
                  f"{got}; stopped {err}")

            def change_start():
                pg.click('[data-cm-show="start"]', timeout=8000)
                fr = editor_frame(pg, "skribl-pad")
                fr.wait_for_function("() => { const o = document.getElementById('postOverlay'); return !!o && !o.hidden; }",
                                     timeout=10000)
                pg.wait_for_timeout(500)
                fr.click('#postSpeedSeg button[data-speed="fit"]')
                pg.wait_for_timeout(300)
                fr.click("#postSubmitBtn")
                pg.wait_for_function(EDITOR_GONE, arg="commentPad", timeout=10000)
                pg.wait_for_timeout(700)
                lines = pg.evaluate(CM_LINES)
                pg.fill("[data-cm-words]", "Section 54, three taps")
                posted = pg.evaluate(POST_AND_WATCH)
                return {"lines": lines, "id": posted.get("id")}

            got, err = steps(change_start)
            cid = got.get("id")
            row = db("select skribl_id from social_comments where public_id = ?", (cid or "",))
            skr = row[0][0] if row else None
            pay = db("select payload_json from skribl_posts where public_id = ?", (skr or "",))
            pj = json.loads(pay[0][0]) if pay and isinstance(pay[0][0], str) else (pay[0][0] if pay else {})
            lines = got.get("lines") or []
            check("a Change under Viewers start opens the sheet too: Fit chosen there and Add, the line says Fit; Post sends"
                  " the comment with its drawing, which carries both choices (wrap at its first line, playSpeed fit)",
                  err is None and lines[:1] == ["Viewers start at Fit · Change"] and bool(cid) and bool(skr)
                  and (pj.get("wrap") or {}).get("at", 0) > 0 and pj.get("playSpeed") == "fit",
                  f"lines {lines}; comment {cid}; skribl {skr}; wrap {(pj or {}).get('wrap')}, playSpeed {(pj or {}).get('playSpeed')};"
                  f" stopped {err}")

            def flip_back():
                open_box(pg)
                pg.click("[data-cm-open=flip]", timeout=8000)
                ffr = editor_frame(pg, "/flip?", timeout=20)
                src = pg.evaluate("() => document.querySelector('#commentFlip iframe').getAttribute('src')")
                ffr.evaluate("() => { if (window.SkriblHints) window.SkriblHints.hide(); }")
                fe = pg.locator("#commentFlip iframe").bounding_box()
                bx = ffr.evaluate("() => { const r = document.getElementById('pad').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
                x0, y0 = fe["x"] + bx[0] + bx[2] * 0.3, fe["y"] + bx[1] + bx[3] * 0.4
                pg.mouse.move(x0, y0)
                pg.mouse.down()
                for i in range(1, 14):
                    pg.mouse.move(x0 + i * bx[2] * 0.03, y0 + (i % 3) * 3)
                pg.mouse.up()
                pg.wait_for_timeout(500)
                ffr.evaluate(SHEET_WATCH)
                ffr.click("#postBtn")
                pg.wait_for_function(EDITOR_GONE, arg="commentFlip", timeout=10000)
                pg.wait_for_timeout(900)
                return {"src": src or "", "straight": not ffr.evaluate("() => !!window.__sheetSeen"),
                        "lines": pg.evaluate(CM_LINES), "shown": pg.evaluate(DRAFT).get("shown")}

            got, err = steps(flip_back)
            fl = got.get("lines") or []
            check("on Flip, Add hands the flip book straight back the same way (lines=1, into=comment), no sheet on the"
                  " way, with what Flip has: what shows before Play, and its wrapping paper (Flip has no speed row)",
                  err is None and "lines=1" in got.get("src", "") and got.get("straight") and got.get("shown")
                  and len(fl) == 2 and fl[0].startswith("Before Play: ") and fl[0].endswith(" · Change")
                  and fl[1] == "Wrapping paper: none · Add",
                  f"{got}; stopped {err}")
            # A POST OF YOUR OWN KEEPS ITS SHEET: Home's composer asks for nothing of the kind.
            pg.goto(BASE + "/", wait_until="domcontentloaded")
            mk = pg.evaluate("() => { const w = document.getElementById('composePad'); return w ? w.getAttribute('data-compose') : null; }")
            check("a post of your own keeps its sheet: Home's composer asks its Pad for no three taps (no lines=1, no"
                  " into=comment)", bool(mk) and "lines=1" not in mk and "into=" not in mk, f"composer's Pad {mk}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(54, exc)

    # ITS WRAPPING PAPER, A LINE OF ITS OWN (the owner, Dec 12: "When I draw a comment I get the new screen, but
    # wrapping paper default is not there? Should it be? It's there if I hit change on something, otherwise it's
    # hidden"; mocked beside now as B and C, claude.ai artifact HfKkTuqkn2ptJ4Q5voGsbb; "C for the wrapper"). Under
    # a drawing handed straight back, "Wrapping paper: none · Add", which opens the editor's sheet already on its
    # papers; Kraft picked and Add, the line names it and Before Play steps aside (the paper is what shows before
    # Play); posted, the comment's drawing carries the paper.
    PAPER_ON = """() => { const o = document.getElementById('postOverlay'), m = document.querySelector('#postWrapMode [data-mode="paper"]'),
      shelf = document.getElementById('postWrapPaper'), t = document.querySelector('#postWrapReady .post-wrap-tile[aria-pressed="true"]');
      return { open: !!o && !o.hidden, paper: !!m && m.classList.contains('on'), shelf: !!shelf && !shelf.hidden,
               ringed: t ? t.getAttribute('data-paper') : null, head: (document.querySelector('.post-head-words') || {}).textContent }; }"""
    if part(55, "its wrapping paper, a line of its own: none and Add, opening the sheet on its papers; a paper named,"
                " Before Play aside; posted with the drawing"):
        try:
            juno = someone(b, "juno", "Juno Park")
            mira = someone(b, "mira", "Mira Okafor")
            p55 = make_post(juno, "Section 55, a gift", seed=551)
            pg = mira.pg
            open_post(pg, p55)

            def wrapped():
                open_box(pg)
                pg.click("[data-cm-open=pad]", timeout=8000)
                fr = editor_frame(pg, "skribl-pad")
                back = add_from_pad(pg, fr) if fr else {}
                pg.click('[data-cm-show="paper"]', timeout=8000)
                fr = editor_frame(pg, "skribl-pad")
                fr.wait_for_function("() => { const o = document.getElementById('postOverlay'); return !!o && !o.hidden; }",
                                     timeout=10000)
                pg.wait_for_timeout(700)
                on = fr.evaluate(PAPER_ON)
                fr.click('#postWrapReady .post-wrap-tile[data-paper="kraft"]')
                pg.wait_for_timeout(600)
                fr.click("#postSubmitBtn")
                pg.wait_for_function(EDITOR_GONE, arg="commentPad", timeout=10000)
                pg.wait_for_timeout(700)
                after = pg.evaluate(CM_LINES)
                pg.fill("[data-cm-words]", "Section 55, wrapped")
                posted = pg.evaluate(POST_AND_WATCH)
                return {"back": back, "on": on, "after": after, "id": posted.get("id")}

            got, err = steps(wrapped)
            back, on, after = got.get("back") or {}, got.get("on") or {}, got.get("after") or []
            check("after Draw and Done, its wrapping paper is a line of its own under Before Play: \"Wrapping paper: none"
                  " · Add\"",
                  err is None and back.get("straight")
                  and back.get("lines") == ["Viewers start at Auto · Change", "Before Play: the finished drawing · Change",
                                            "Wrapping paper: none · Add"],
                  f"{back}; stopped {err}")
            check("...and Add opens the editor's sheet already on its papers: the Wrap row on Wrapping paper, the shelf"
                  " showing, a paper ringed as a tap on Wrapping paper rings one, the sheet still saying comment",
                  err is None and on.get("open") and on.get("paper") and on.get("shelf") and bool(on.get("ringed"))
                  and on.get("head") == "Add to your comment", f"{on}; stopped {err}")
            cid = got.get("id")
            row = db("select skribl_id from social_comments where public_id = ?", (cid or "",))
            skr = row[0][0] if row else None
            pay = db("select payload_json from skribl_posts where public_id = ?", (skr or "",))
            pj = json.loads(pay[0][0]) if pay and isinstance(pay[0][0], str) else (pay[0][0] if pay else {})
            wp = ((pj or {}).get("wrap") or {}).get("paper") or {}
            check("...Kraft picked and Add: the line names it, \"Wrapping paper: Kraft with string · Change\", and Before"
                  " Play steps aside (the paper is what shows before Play); posted, the comment's drawing carries the"
                  " kraft paper",
                  err is None and after == ["Viewers start at Auto · Change", "Wrapping paper: Kraft with string · Change"]
                  and bool(cid) and wp.get("ready") == "kraft",
                  f"lines {after}; comment {cid}; skribl {skr}; wrap {(pj or {}).get('wrap')}; stopped {err}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(55, exc)

    if part(56, "who can comment: her pill in her own post's ⋯ and in Settings; the site holds to it (a comment, a"
                " reply, a drawing); a quiet line where Say something was; her own page's line with Change"):
        # HER SAY, WHO CAN COMMENT (B06: the owner's "Yes to all", Dec 18, to its mock's B; DECISIONS.md, "Who can
        # comment, built"): who can quote's pill (verify_socialreposts 22), for a comment or a reply. Its own people.
        try:
            wren = someone(b, "wren", "Wren Hale")
            yara = someone(b, "yara", "Yara Bloom")
            quin = someone(b, "quin", "Quin Moss")
            post = make_post(wren, "Section 56, a kestrel", seed=56)
            # Not the suite's `said`: section 54 takes that name for a reading of its own.
            def said56(who, words):
                st, j = say(who, post, words)
                return j.get("comment") if st == 200 and isinstance(j, dict) else None

            yara_c = said56(yara, "Section 56, Yara's, before")
            quin_c = said56(quin, "Section 56, Quin's, before")

            def post56(who, path, body):
                c = who.client()
                c.get("/")
                return c.post_json(path, body)

            def by56(p):
                return db("select comment_by from social_posts where public_id = ?", (p,))

            def set56(want):
                return post56(wren, f"/p/{post}/comment-by", {"by": want})[0]

            st_a, j_a = post56(wren, "/posts", {"art": True, "title": "Section 56, art", "payload": drawing(seed=561)})
            art = j_a.get("post") if st_a == 200 and isinstance(j_a, dict) else None
            ref = {"signed out": Client().post_json(f"/p/{post}/comment-by", {"by": "nobody"}, token=False)[0],
                   "not hers": post56(yara, f"/p/{post}/comment-by", {"by": "nobody"})[0],
                   "not a choice": post56(wren, f"/p/{post}/comment-by", {"by": "friends"})[0],
                   "not there": post56(wren, "/p/nothing0000/comment-by", {"by": "nobody"})[0],
                   "her art post": post56(wren, f"/p/{art}/comment-by", {"by": "nobody"})[0]}
            check("who can comment refused, nothing changed: signed out (no token) 403; not hers, not there, and her"
                  " art post (it takes no words) 404; not a choice 400",
                  ref == {"signed out": 403, "not hers": 404, "not a choice": 400, "not there": 404, "her art post": 404}
                  and art is not None and by56(post) == [(None,)] and by56(art) == [(None,)], json.dumps({**ref, "art": art}))
            # THE SITE HOLDS TO IT: a comment, a reply and a drawing, from whom she doesn't let; hers always.
            st_set = set56("follow")
            post56(wren, "/@quin/follow", {"following": True})
            st_f = {"quin, followed": say(quin, post, "Section 56, Quin, followed")[0],
                    "quin's reply": say(quin, post, "Section 56, Quin answers Yara", answer_to=yara_c)[0],
                    "yara": say(yara, post, "Section 56, Yara, not followed"),
                    "yara's reply": say(yara, post, "Section 56, Yara answers Quin", answer_to=quin_c)[0]}
            yara_n = st_f.pop("yara")
            check("People I follow: the one she follows comments and replies; another is refused, a reply too (403,"
                  " comment_by)",
                  st_set == 200 and by56(post) == [("follow",)] and st_f == {"quin, followed": 200, "quin's reply": 200,
                                                                            "yara's reply": 403}
                  and yara_n[0] == 403 and (yara_n[1] or {}).get("error") == "comment_by",
                  json.dumps({"set": st_set, **st_f, "yara": yara_n}))
            set56("nobody")
            c_y = yara.client()
            c_y.get(f"/p/{post}")
            st_n = {"quin": say(quin, post, "Section 56, Quin, nobody")[0],
                    "yara, a drawing": c_y.post_json(f"/p/{post}/comments", {"words": "", "payload": drawing(seed=562)})[0],
                    "wren, her own": say(wren, post, "Section 56, Wren's own")[0],
                    "wren's reply": say(wren, post, "Section 56, Wren answers Yara", answer_to=yara_c)[0]}
            kept = db("select count(*) from social_comments c join social_posts p on p.id = c.post_id"
                      " where p.public_id = ? and c.gone is null", (post,))
            check("Nobody: anybody else refused (403), a drawing too; she comments and replies on her own; the comments"
                  " it has stay (2 before, 2 of Quin's while followed, 2 of hers)",
                  st_n == {"quin": 403, "yara, a drawing": 403, "wren, her own": 200, "wren's reply": 200}
                  and kept == [(6,)], json.dumps({**st_n, "comments": kept}))
            # THE ANSWER BAR: a quiet line where Say something was, about the post, never about them. Draw back stays.
            BAR = """() => { const bar = document.querySelector('[data-ans-bar]'), lim = bar && bar.querySelector('[data-cm-limited]');
              const back = bar && bar.querySelector('.ans-draw'), say = document.querySelector('[data-ans-bar] [data-cm-new]');
              const out = { line: lim ? lim.textContent.trim() : null, say: say ? say.textContent.trim() : null,
                out: say ? say.getAttribute('aria-controls') : null, face: !!(bar && bar.querySelector('.ans-face')),
                back: !!back, replies: document.querySelectorAll('[data-cm-answer]').length,
                cloud: !!document.querySelector('.post-page:not(.cm-page) > .post-row [data-cm-new], .cm-page .cm-row [data-cm-new]'),
                note: !!document.querySelector('[data-cm-who]'), told: !!document.querySelector('[data-comment-by]') };
              if (lim) { const r = lim.getBoundingClientRect(), s = getComputedStyle(lim), b = back && back.getBoundingClientRect();
                const at = document.elementFromPoint(r.left + 12, r.top + r.height / 2);
                out.look = { font: s.fontSize, tall: r.height >= 44, wraps: s.whiteSpace === 'normal',
                  painted: !!at && lim.contains(at), clear: !b || r.right <= b.left + 0.5,
                  inside: r.left >= 0 && r.right <= innerWidth,
                  fits: Math.abs(bar.getBoundingClientRect().height - Math.max(44, r.height) - 16) <= 1 }; }
              return out; }"""

            def bar56(who):
                ctx, pg = browser_as(b, who)
                open_post(pg, post)
                got = pg.evaluate(BAR)
                close_ctx(ctx, pg)
                return got

            nobody_y, nobody_out = bar56(yara), bar56(None)
            # A comment's own page holds to it too (a reply is a comment): its line, and its cloud opens nothing.
            ctx, pg = browser_as(b, None)
            pg.goto(BASE + f"/c/{quin_c}")
            ready(pg)
            pg.wait_for_timeout(300)
            nobody_cpage = pg.evaluate(BAR)
            close_ctx(ctx, pg)
            set56("follow")
            follow_y, follow_q, follow_out = bar56(yara), bar56(quin), bar56(None)
            look = {"font": "15px", "tall": True, "wraps": True, "painted": True, "clear": True, "inside": True, "fits": True}
            check("somebody she doesn't follow, on People I follow: \"People Wren follows can comment.\" where Say"
                  " something was, 15px, wrapping, at least 44px tall, painted, clear of Draw back, the bar its height"
                  " and 8px above and below; no face, no line to open, no Reply under a comment; Draw back stays;"
                  " nothing says what it is set to but the line",
                  {k: follow_y.get(k) for k in ("line", "say", "face", "back", "replies", "cloud", "note", "told")}
                  == {"line": "People Wren follows can comment.", "say": None, "face": False, "back": True, "replies": 0,
                      "cloud": False, "note": False, "told": False} and follow_y.get("look") == look,
                  json.dumps(follow_y))
            check("on Nobody, signed in or out: \"Comments on this post are off.\", nothing to open (no sign-in sheet"
                  " for what signing in can't open), the row's cloud neither; a comment's own page the same",
                  nobody_y.get("line") == "Comments on this post are off." and nobody_y.get("say") is None
                  and nobody_out.get("line") == "Comments on this post are off." and nobody_out.get("say") is None
                  and nobody_out.get("cloud") is False and nobody_out.get("look", {}).get("painted") is True
                  and nobody_cpage.get("line") == "Comments on this post are off." and nobody_cpage.get("say") is None
                  and nobody_cpage.get("cloud") is False,
                  json.dumps({"yara": nobody_y, "signed out": nobody_out, "a comment's page": nobody_cpage}))
            check("whom she follows has Say something with their face, and Reply under each comment; signed out on"
                  " People I follow, Say something opens the sign-in sheet (she may follow them)",
                  follow_q.get("say") == "Say something…" and follow_q.get("face") is True and follow_q.get("line") is None
                  and follow_q.get("replies", 0) >= 4 and follow_out.get("say") == "Say something…"
                  and follow_out.get("out") == "commentOutSheet" and follow_out.get("line") is None,
                  json.dumps({"quin": follow_q, "signed out": follow_out}))
            more = {"yara": yara.client().get_json(f"/p/{post}/comments")[1],
                    "quin": quin.client().get_json(f"/p/{post}/comments")[1]}
            more = {k: ("data-cm-answer" in v.get("html", "")) if isinstance(v, dict) else v for k, v in more.items()}
            check("Load more's cards hold to it too: no Reply for her, Reply for whom she follows",
                  more == {"yara": False, "quin": True}, json.dumps(more))
            # HER OWN PAGE: one quiet line under the comments' label while it is not Everyone, with Change; her ⋯'s
            # pill between who can draw back and who can quote. A tap is kept at once, and the line follows.
            ctx, pg = browser_as(b, wren)
            open_post(pg, post)
            NOTE = """() => { const n = document.querySelector('[data-cm-who]'); if (!n) return null;
              const ch = n.querySelector('[data-who-change]'), r = ch.getBoundingClientRect();
              return { shown: !n.hidden && n.getClientRects().length > 0, words: n.querySelector('[data-cm-who-words]').textContent.trim(),
                       change: ch.textContent.trim(), tall: r.height >= 44,
                       under: !!n.previousElementSibling && n.previousElementSibling.matches('[data-cm-head]') }; }"""
            note_f = pg.evaluate(NOTE)
            bar_w = pg.evaluate(BAR)
            pg.click("[data-cm-who] [data-who-change]")
            pg.wait_for_function(OPEN, arg="postSheet", timeout=10000)
            pg.wait_for_timeout(450)
            CARDS = """() => [...document.querySelectorAll('#postSheet .who-acts')].filter(k => !k.hidden).map(k => {
              const on = k.querySelector('[data-choice][aria-pressed="true"]');
              return [k.querySelector('.who-head').textContent.trim(), on && on.getAttribute('data-choice'),
                      k.querySelector('.who-say').textContent.trim()]; })"""
            cards = pg.evaluate(CARDS)
            pg.locator('#postSheet [data-comment-by-card] [data-choice="nobody"]').click()
            pg.wait_for_timeout(900)
            after_n = by56(post)
            note_n = pg.evaluate(NOTE)
            pg.locator('#postSheet [data-comment-by-card] [data-choice="everyone"]').click()
            pg.wait_for_timeout(900)
            after_e = by56(post)
            note_e = pg.evaluate(NOTE)
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, wren)
            open_post(pg, post)
            note_load = pg.evaluate(NOTE)
            close_ctx(ctx, pg)
            check("her own page on People I follow: \"Only people you follow can comment. Change\" under the comments'"
                  " label, Change 44px to a finger, and Say something for her as ever",
                  note_f == {"shown": True, "words": "Only people you follow can comment.", "change": "Change", "tall": True,
                             "under": True} and bar_w.get("say") == "Say something…" and bar_w.get("line") is None,
                  json.dumps({"note": note_f, "bar": {k: bar_w.get(k) for k in ("say", "line")}}))
            check("Change opens her ⋯: \"Who can comment\" between who can draw back and who can quote, People I follow"
                  " pressed, its line under it; Nobody is kept at once and her line says so; Everyone, and the line"
                  " goes (in the page, unseen, after a reload too)",
                  cards == [["Who can draw back", "everyone", "Anyone on Blooby can draw back on this."],
                            ["Who can comment", "follow", "Only people you follow can comment on this."],
                            ["Who can quote", "everyone", "Anyone on Blooby can quote this."]]
                  and after_n == [("nobody",)] and (note_n or {}).get("words") == "Nobody else can comment."
                  and (note_n or {}).get("shown") is True and after_e == [(None,)] and (note_e or {}).get("shown") is False
                  and (note_load or {}).get("shown") is False,
                  json.dumps({"cards": cards, "nobody": [after_n, note_n], "everyone": [after_e, note_e], "reload": note_load}))
            # NOBODY ELSE'S ⋯ has it, and not on an art post.
            ctx, pg = browser_as(b, yara)
            open_post(pg, post)
            pg.click(".post-page .post-more")
            pg.wait_for_function(OPEN, arg="postSheet", timeout=10000)
            theirs = pg.evaluate("() => { const k = document.querySelector('#postSheet [data-comment-by-card]'); return !!k && !k.hidden; }")
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, wren)
            open_post(pg, art)
            pg.click(".post-page .post-more")
            pg.wait_for_function(OPEN, arg="postSheet", timeout=10000)
            on_art = pg.evaluate("() => { const k = document.querySelector('#postSheet [data-comment-by-card]'); return !!k && !k.hidden; }")
            art_told = pg.evaluate("() => !!document.querySelector('[data-comment-by], [data-cm-who]')")
            close_ctx(ctx, pg)
            check("another's ⋯ on her post has no such pill; nor has hers on her art post, which takes no words",
                  theirs is False and on_art is False and art_told is False,
                  json.dumps({"theirs": theirs, "art": on_art, "art told": art_told}))
            # SETTINGS: New posts start as, the pill between the two; kept with the account; a new post starts there.
            ctx, pg = browser_as(b, wren)
            pg.goto(BASE + "/you/posts")
            pg.wait_for_function("() => document.readyState === 'complete' && !!window.SocialSwitch", timeout=15000)
            pg.wait_for_timeout(300)
            PILLS = """() => [...document.querySelectorAll('[data-new-posts] [data-np]')].map(k => {
              const on = k.querySelector('[data-choice][aria-pressed="true"]'); return [k.getAttribute('data-np'), on && on.getAttribute('data-choice')]; })"""
            pills = pg.evaluate(PILLS)
            line = pg.evaluate("() => (document.querySelector('[data-np=\"comment\"] .who-head') || {}).textContent")
            pg.locator('[data-np="comment"] [data-choice="nobody"]').click()
            pg.wait_for_timeout(900)
            said_np = pg.evaluate("() => (document.querySelector('[data-np=\"comment\"] [data-comment-say]') || {}).textContent")
            kept_np = db("select new_comment_by from social_people where handle_key = 'wren'")
            pg.goto(BASE + "/you/posts")
            pg.wait_for_function("() => document.readyState === 'complete' && !!window.SocialSwitch", timeout=15000)
            pg.wait_for_timeout(300)
            again = pg.evaluate(PILLS)
            sid = make_drawing(wren, "Section 56, an older drawing", seed=563)
            close_ctx(ctx, pg)
            made = {"words": post56(wren, "/posts", {"words": "Section 56, words alone"}),
                    "a drawing": post56(wren, "/posts", {"words": "Section 56, drawn", "payload": drawing(seed=564)}),
                    "an older drawing": post56(wren, "/posts", {"words": "Section 56, older", "skribl": sid})}
            made = {k: by56(j.get("post")) if st == 200 and isinstance(j, dict) else st for k, (st, j) in made.items()}
            bad_np = post56(wren, "/you/new-posts", {"which": "comment", "by": "friends"})[0]
            check("Settings' New posts start as: who can comment between who can draw back and who can quote, Everyone"
                  " pressed; Nobody is kept with the account, pressed after a reload, and a new post starts there (words"
                  " alone, a drawing, an older drawing); not a choice 400",
                  pills == [["drawback", "everyone"], ["comment", "everyone"], ["quote", "everyone"]]
                  and (line or "").strip() == "Who can comment"
                  and (said_np or "").strip() == "Nobody else can comment on this. The comments it has stay."
                  and kept_np == [("nobody",)] and again == [["drawback", "everyone"], ["comment", "nobody"], ["quote", "everyone"]]
                  and made == {"words": [("nobody",)], "a drawing": [("nobody",)], "an older drawing": [("nobody",)]}
                  and bad_np == 400,
                  json.dumps({"pills": pills, "line": line, "said": said_np, "kept": kept_np, "again": again,
                              "made": made, "bad": bad_np}, default=str))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(56, exc)

    if part(57, "a post's page on a desk: the drawing in the middle, the talk in a panel at the edge"):
        try:
            juno = someone(b, "juno", "Juno Park")
            theo = someone(b, "theo", "Theo Lind")

            def post57(who, words, size=(816, 612), **more):
                c = who.client()
                c.get("/")
                body = dict({"words": words}, **more) if size is None else dict({"words": words, "payload": drawing(seed=57, size=size)}, **more)
                st, j = c.post_json("/posts", body)
                return j.get("post") if st == 200 and isinstance(j, dict) else None
            kinds = {"4:3": post57(juno, "Section 57, a snail"), "tall": post57(juno, "Section 57, tall", (531, 944)),
                     "wide": post57(juno, "Section 57, wide", (944, 531))}
            quote = post57(theo, "Section 57, look at this", None, quote=kinds["4:3"])
            alone = post57(juno, "Section 57, words alone", None)
            first = said(theo, kinds["4:3"], "Section 57, the first of many")
            for i in range(9):
                said(theo, kinds["4:3"], f"Section 57, comment {i}, long enough for a second line in its column, I should think")
            AT = """() => { const r = e => { if (!e) return null; const b = e.getBoundingClientRect(); return [b.left, b.right, b.top, b.bottom]; };
              const P = document.querySelector('.post-page'), art = P.querySelector(':scope > .post-art'), box = art && art.querySelector('.skribl-inline'), nav = document.querySelector('.nav');
              const g = getComputedStyle(P, '::after'), W = document.documentElement.clientWidth, on = !P.classList.contains('cm-page') || g.content !== 'none';
              const panel = g.content !== 'none' && g.position === 'absolute' ? [r(P)[1] - parseFloat(g.width), r(P)[1], r(P)[2], r(P)[3]] : null, h = r(P.querySelector(':scope > .post-head'));
              const D = r(box || P.querySelector(':scope > .qt-card')), rail = r(nav)[1];
              return { w: innerWidth, h: innerHeight, W, on, panel, ground: panel && g.backgroundColor === getComputedStyle(nav).backgroundColor, edge: g.boxShadow !== 'none',
                       draw: D, before: D && D[0] - rail, after: D && panel && panel[0] - D[1], ink: h, page: r(P), line: r(P.querySelector('.skribl-inline-line')), art: r(art),
                       tall: document.documentElement.scrollHeight, talk: !!P.querySelector('.cm-list .cm'), wide: document.documentElement.scrollWidth - W, foot: r(P)[3] >= innerHeight - 0.5 }; }"""
            seen = {}
            for (w, h), scheme in (((1280, 720), "light"), ((1504, 819), "dark"), ((1920, 950), "light")):
                ctx, pg = browser_as(b, theo, "desk", scheme, reduced=True)
                pg.set_viewport_size({"width": w, "height": h})
                for k, post in kinds.items():
                    open_post(pg, post)
                    seen[(w, k)] = pg.evaluate(AT)
                close_ctx(ctx, pg)

            def middle(m, ar):
                tall, across = m["draw"][3] - m["draw"][2], m["draw"][1] - m["draw"][0]
                room = m["panel"][0] - 248 - 48
                return (abs(m["before"] - m["after"]) <= 0.5 and m["before"] >= 23.5 and m["wide"] == 0
                        and abs(across / tall - ar) < 0.02 and tall <= min(0.76 * m["h"], 780) + 1.5
                        and (abs(across - room) <= 1.5 or abs(tall - min(0.76 * m["h"], 780)) <= 2.5)
                        and m["line"][3] < m["h"] and (m["talk"] or m["tall"] <= m["h"]))
            check("the drawing stands in the middle of what the panel leaves, the same room to its left as to its right to half a"
                  " pixel, at three windows, whatever its shape; as tall as 76% of the window (780px at most) or as wide as its"
                  " room, whole, its line in the window under it, and with nothing said yet nothing to scroll",
                  all(middle(m, {"4:3": 4 / 3, "tall": 531 / 944, "wide": 944 / 531}[k]) for (w, k), m in seen.items()),
                  json.dumps({f"{w} {k}": [round(m["before"], 1), round(m["after"] or -1, 1), round(m["draw"][1] - m["draw"][0]), round(m["draw"][3] - m["draw"][2])]
                              for (w, k), m in seen.items()}))
            check("the panel is 388px at the page's right edge, on the menu's own ground with an edge of its own, down to the"
                  " window's foot; the words in it, 340 with 24 either side",
                  all(m["panel"] and abs(m["panel"][1] - m["W"]) < 0.5 and abs(m["panel"][1] - m["panel"][0] - 388) < 1.1 and m["ground"] and m["edge"] and m["foot"]
                      and m["panel"][2] == 0 and abs(m["ink"][0] - m["panel"][0] - 24) < 1.1 and abs(m["ink"][1] - m["ink"][0] - 340) < 0.5 for m in seen.values()),
                  json.dumps([[m["panel"], m["ground"], m["edge"], m["ink"][:2]] for m in seen.values()][:4]))
            ctx, pg = browser_as(b, theo, "desk", "light", reduced=True)
            pg.set_viewport_size({"width": 1504, "height": 819})
            open_post(pg, kinds["4:3"])
            was = pg.evaluate(AT)
            pg.evaluate("() => window.scrollTo(0, 640)")
            pg.wait_for_timeout(200)
            now = pg.evaluate(AT)
            y = pg.evaluate("() => Math.round(scrollY)")
            check("scrolled down the comments, the drawing is where it was and its line with it, and the comments have gone by",
                  y >= 500 and max(abs(a - c) for a, c in zip(was["draw"], now["draw"])) < 0.5 and now["line"][3] < now["h"] and now["ink"][3] < 0,
                  json.dumps([y, was["draw"], now["draw"], now["line"], now["ink"]]))
            # What the page says when something fails: the heart, its answer never coming.
            ctx.route("**/p/*/like", lambda route: route.abort())
            pg.evaluate("() => window.scrollTo(0, 0)")
            pg.wait_for_timeout(150)
            pg.locator(".post-page > .post-row .lk-heart").click()
            pg.wait_for_timeout(700)
            told = pg.evaluate("""() => { const s = document.querySelector('[data-page-say]'), q = s.getBoundingClientRect(), o = document.elementFromPoint(q.left + q.width / 2, q.top + q.height / 2);
              return { words: s.hidden ? null : s.textContent, at: [q.left, q.right, q.top, q.bottom].map(Math.round), seen: o === s }; }""")
            mid = (248 + now["panel"][0]) / 2
            check("a heart whose answer never comes says so in the window, in the middle under the drawing, clear of the panel",
                  bool(told["words"]) and told["seen"] and told["at"][3] <= 819 and told["at"][1] < now["panel"][0] and abs((told["at"][0] + told["at"][1]) / 2 - mid) <= 1.5,
                  json.dumps([told, mid]))
            pg.locator(".post-page > .post-art .skribl-inline-full").click()
            pg.wait_for_function("() => document.querySelector('.post-page .skribl-inline').classList.contains('is-immersive')", timeout=10000)
            pg.wait_for_timeout(600)
            full = pg.evaluate("() => { const q = document.querySelector('.post-page .skribl-inline').getBoundingClientRect(); return [q.left, q.top, q.width, q.height].map(Math.round); }")
            check("full screen is the whole screen, as it was", full == [0, 0, 1504, 819], json.dumps(full))
            close_ctx(ctx, pg)
            dots = {}
            for (w, h), dpr in (((1920, 950), 1), ((1504, 819), 1.25), ((1280, 720), 2)):
                ctx, pg = browser_as(b, theo, "desk", "light", scale=dpr)
                pg.set_viewport_size({"width": w, "height": h})
                open_post(pg, kinds["4:3"])
                pg.wait_for_function("() => { const c = document.querySelector('.post-page > .post-art canvas'); return !!c && c.width > 700; }", timeout=15000)
                pg.wait_for_timeout(200)
                dots[f"{w} at {dpr}"] = pg.evaluate("() => { const c = document.querySelector('.post-page > .post-art canvas'), q = c.getBoundingClientRect(); return [c.width, Math.round(q.width * 10) / 10, c.closest('.skribl-inline').clientWidth]; }") + [dpr]
                close_ctx(ctx, pg)
            check("playing, the drawing fills the frame its card did, with a dot for every dot of the screen, and never more than two a point",
                  all(q >= box - 2 and c >= q * d * 0.99 and c <= 2 * max(816, q) + 1 for c, q, box, d in dots.values()), json.dumps(dots))
            ctx, pg = browser_as(b, theo, "desk", "light", reduced=True)
            pg.set_viewport_size({"width": 1504, "height": 819})
            open_post(pg, quote)
            q57 = pg.evaluate(AT)
            open_post(pg, alone)
            w57 = pg.evaluate(AT)
            pg.goto(BASE + f"/c/{first}")
            ready(pg)
            c57 = pg.evaluate(AT)
            check("a quote of words alone has the original in the middle, as wide as it was, and the panel beside it; words alone and a"
                  " comment's own page have nothing to show, so no panel, and their words are where they were",
                  q57["panel"] and abs(q57["before"] - q57["after"]) <= 0.5 and abs(q57["draw"][1] - q57["draw"][0] - 664) < 1
                  and all(m["panel"] is None and m["draw"] is None and abs(m["page"][1] - m["page"][0] - 1044) < 1 and abs(m["ink"][1] - m["ink"][0] - 340) < 0.5
                          and abs(m["ink"][1] - m["page"][1]) < 0.5 for m in (w57, c57)),
                  json.dumps([[q57["before"], q57["after"], q57["draw"]], [w57["panel"], w57["page"], w57["ink"]], [c57["panel"], c57["page"], c57["ink"]]]))
            close_ctx(ctx, pg)
            ctx, pg = browser_as(b, theo, reduced=True)
            open_post(pg, kinds["4:3"])
            p57 = pg.evaluate(AT)
            pg.set_viewport_size({"width": 820, "height": 1180})
            pg.wait_for_timeout(200)
            t57 = pg.evaluate(AT)
            close_ctx(ctx, pg)
            check("a phone and a tablet on its end are as they were: one column, no panel, the drawing as wide as the page",
                  all(m["panel"] is None and m["wide"] == 0 for m in (p57, t57)) and abs(p57["draw"][1] - p57["draw"][0] - 370) < 1 and p57["ink"][3] <= p57["draw"][2],
                  json.dumps([p57["draw"], p57["ink"], t57["draw"]]))
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(57, exc)

    if part(19, "no page errors, no console errors and no CSP violations"):
        try:
            for who in list(_people.values()):
                ERRS.extend(f"csp: {v}" for v in who.csp())
            check("no page errors, no console errors and no CSP violations, in every browser the suite opened",
                  not ERRS, f"{len(ERRS)}: {ERRS[:4]}")
        except Exception as exc:  # noqa: BLE001 -- a step that cannot go on is a red row, never a stop
            stopped(19, exc)
    b.close()

bad = [(n, d) for ok, n, d in results if not ok]
print("\n" + "=" * 62)
print(f"{len(results) - len(bad)}/{len(results)} passed"
      + (("  FAILURES: " + "; ".join(n for n, _ in bad)) if bad else ""))
sys.exit(1 if bad else 0)
