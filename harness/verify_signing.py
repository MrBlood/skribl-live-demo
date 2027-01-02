#!/usr/bin/env python3
"""Signing your name, once, with a finger (the signature, Dec 28; social/signature.py, models.Signature, profiles.py /you/signature, _sign.html, sign.js).

How a name brings a drawing's words is verify_signed.py's; this is whose lines it is, how they are kept, and everywhere they go when they are.

  1. what is kept of one: only what is a name, as it was written, one text for one name; nothing else a browser sends gets in.
  2. what a page draws of it: on its baseline, no taller or wider than a name may be, whatever strip it was signed on.
  3. the address: who may, once, again, put back, not now, too often, too late.
  4. everywhere it goes: on every drawing of theirs with words, as it is now; off all of them; the name on their profile is another thing.
  5. an admin can take it off alone: a copy kept, nothing else of theirs touched, and they can sign another.
  6. leaving, or taking it away: no line of it stays.
  7. Edit profile, with a finger and with a mouse: the strip, starting over, keeping it, putting the old one back, and what cannot be kept.
  8. the first drawing of theirs with words: its page asks, once; signed, it goes to its corner; not now, and the drawing draws itself.
  9. the strip: its colours, its room for a finger, a narrow phone, and a swipe that signs and does not close.
 10. what a hand really does: runs off the paper, is lifted and nobody says so, slips, turns the phone, puts the sheet away while it is on its way.
 11. the first name anybody meets does it by itself, once, on Home, under a line that says how (nametip.js), and never in somebody's way.
 12. no page error, and nothing the page's own policy refused.

SIGNING_ONLY=<n>[,<m>] runs those parts (calibration). SIGNING_ENGINE=webkit asks another engine.
"""
import hashlib
import hmac
import json
import os
import pathlib
import re
import sys
import tempfile
import threading
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT), str(ROOT / "harness")]

from assertions import make_check  # noqa: E402
import waits  # noqa: E402
import owndb  # noqa: E402

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    print(f"SUITE-SKIPPED: {exc}")
    print("No assertions were executed. This is NOT evidence that somebody can sign their name.")
    raise SystemExit(77)

OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-signing-"), "names.db"))
os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-signing-suite", "SKRIBL_CSRF_PROTECT": "1", "SKRIBL_RATE_MAX_POSTS": "1000000",
                   "SKRIBL_RATE_MAX_ATTEMPTS": "1000000", "SKRIBL_SOCIAL_HOME_HOSTS": "localhost", "BLOOBY_LOCK": "0"})
for _k in ("SKRIBL_URL_PREFIX", "SKRIBL_FORCE_SECURE_COOKIES", "SKRIBL_SOCIAL_BLOOBS"):
    os.environ.pop(_k, None)

import sqlalchemy as sa  # noqa: E402
from werkzeug.serving import make_server  # noqa: E402
from app import app, db  # noqa: E402
import social.security as security  # noqa: E402
import social.signature as signature  # noqa: E402
from social.accounts import delete_person  # noqa: E402
from social.models import Person, Report, Signature, new_person_id, new_public_id, utcnow  # noqa: E402

SIGNS = security.LIMITS["signature"]
for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
with app.app_context():
    db.create_all()
SRV = make_server("127.0.0.1", 0, app, threaded=True)
threading.Thread(target=SRV.serve_forever, daemon=True).start()
BASE = f"http://localhost:{SRV.server_port}"
import logging  # noqa: E402
logging.getLogger("werkzeug").setLevel(logging.ERROR)

ONLY = set(filter(None, os.environ.get("SIGNING_ONLY", "").split(",")))
ENGINE = os.environ.get("SIGNING_ENGINE", "chromium")
results = []
check = make_check(results, with_detail=True)
ERRS = []


def part(n):
    """Run what follows, if it is asked for. What stops it is a red row of its own, and the others go on."""
    def run(f):
        if ONLY and str(n) not in ONLY:
            return
        print(f"\n{n}")
        try:
            f()
        except Exception:  # noqa: BLE001 -- said as a row
            import traceback
            at = [f"{f.lineno}: {f.line}" for f in traceback.extract_tb(sys.exc_info()[2]) if f.filename == __file__][1:]
            check(f"part {n} came to its end", False, " < ".join(reversed(at))[:700] + " | " + traceback.format_exc().strip().splitlines()[-1][:300])
    return run


def person(handle, name, admin=False):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), is_admin=admin)
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id, handle


def cookie(who):
    with app.test_request_context("/"):
        return security.site().serializer.dumps({"s": "signs-" + who[1][-12:], "p": who[1], "g": 1})


class Asks:
    """The site asked with no browser."""
    def __init__(self, who=None):
        self.c, self.h = app.test_client(), {}
        if who:
            sid = "signs-" + who[1][-12:]
            with app.test_request_context("/"):
                self.h = {security.CSRF_HEADER: security._b64(hmac.new(security.site().key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
            self.c.set_cookie(security.COOKIE, cookie(who), domain="localhost")

    def page(self, path):
        return self.c.get(path, base_url=BASE).get_data(as_text=True)

    def ask(self, path, body, headers=None):
        return self.c.post(path, json=body, headers={**self.h, **(headers or {})}, base_url=BASE)

    def form(self, path, **data):
        return self.c.post(path, data={**data, "csrf": self.h[security.CSRF_HEADER]}, base_url=BASE)

    def sign(self, name):
        r = self.ask("/you/signature", {"name": name})
        return r.status_code, r.get_json()


def signed(*lines, wide=358):
    """A name as a browser sends it, from its lines through points of the strip."""
    t, out = 0, []
    for pts in lines:
        at, row = [0, 0, 0, 0], []
        for x, y in [(x0 + (x1 - x0) * k / 8, y0 + (y1 - y0) * k / 8) for (x0, y0), (x1, y1) in zip(pts, pts[1:]) for k in range(8)] + [pts[-1]]:
            p = [round(x * 10), round(y * 10), 50, t]
            row += [b - a for a, b in zip(at, p)]
            at, t = p, t + 9
        out.append(row)
        t += 120
    return {"wide": wide, "lines": out}


TY = signed([(40, 60), (150, 52)], [(92, 56), (82, 110), (74, 132), (96, 118), (120, 96), (112, 124), (128, 122), (150, 96), (144, 140), (132, 160), (150, 128), (190, 66)])
JU = signed([(60, 40), (62, 120), (40, 140), (28, 118)], [(90, 90), (92, 120), (120, 118), (122, 90)])
kept_of = lambda who: OWN.connect().execute("select lines, taken_down_at from social_signatures where person_id = ? order by id", (who[0],)).fetchall()  # noqa: E731
asked_of = lambda who: OWN.connect().execute("select sign_asked_at from social_people where id = ?", (who[0],)).fetchone()[0]  # noqa: E731
name_on = lambda t: (re.search(r'<button type="button" class="skribl-name".*?</button>', t, re.S) or re.search("$", "")).group(0)  # noqa: E731
paths = lambda t: re.findall(r'<path d="([^"]+)"', t)  # noqa: E731

owner = person("mr_bloob", "Mr. Bloob", admin=True)
LINES = [((.06, .78), (.94, .78)), ((.3, .78), (.3, .5), (.46, .3), (.62, .5), (.62, .78))]
POEM = "Turn left where the moss begins."


def drawing(words=True, to="all"):
    pts, groups, t = [], [], 0
    for at in LINES:
        n = 0
        for (x0, y0), (x1, y1) in zip(at, at[1:]):
            for k in range(20):
                pts.append({"x": round((x0 + (x1 - x0) * k / 20) * 816, 1), "y": round((y0 + (y1 - y0) * k / 20) * 612, 1), "t": t, "color": "#1f1b2e", "size": 7, **({"start": True} if not n else {})})
                n, t = n + 1, t + 9
        groups.append(n)
    under = {"background": {"color": "#f6f2ea"}}
    p = {"frames": [{"strokes": pts, "strokeGroups": groups, **under}], **under, "canvasSize": {"cssWidth": 816, "cssHeight": 612}, "playbackMode": "replay", "version": 2, "schemaVersion": 2}
    return {**p, "bloob": {"v": 1, "text": POEM, "look": {"style": "print"}, "for": to}} if words else p


def post(who, **kw):
    # ONE WRITER AT A TIME, WHERE THE DATABASE IS A FILE. Beside a page that is open and counting its own play in this very moment, SQLite refuses whoever writes second, at once ("resting"): nobody's fault, and
    # nothing PostgreSQL does, which Blooby is on. So the file is asked again, and PostgreSQL never. (Main, Jan 2, once; made to happen, 14 posts refused of 60 beside a play and a page.)
    for _ in range(20):
        a = Asks(who).ask("/posts", {"words": "One of mine.", "payload": drawing(**kw)}).get_json()
        if OWN.engine != "sqlite" or (a or {}).get("error") != "resting":
            break
        time.sleep(.1)
    assert a and a.get("ok"), a
    return a


@part(1)
def _():
    good = signature.check(TY)
    check("a name as it was written is kept as it was written, one text for one name", json.loads(good) == TY and signature.check(json.loads(good)) == good and " " not in good, good[:120])
    back = signature._lines(json.loads(good))
    check("...each point where it was, how wide the pen was and when, its pace with it", back[0][0] == (40.0, 60.0, 5.0, 0) and back[1][-1][3] > back[1][0][3] > back[0][-1][3], json.dumps([back[0][0], back[1][-1]]))
    flat = lambda **k: {**TY, **k}  # noqa: E731
    far = lambda *p: {"wide": 358, "lines": [[400, 600, 50, 0, *p]]}  # noqa: E731
    # So many lines of so many points, right in everything else: there and back, a moment between two.
    many = lambda n, m: {"wide": 358, "lines": [[400 + 10 * i, 600, 50, 100 * i] + [v for k in range(1, m) for v in (0, 90 if k % 2 else -90, 0, 1)] for i in range(n)]}  # noqa: E731
    bad = {"nothing": None, "words": "Ty", "a list": [], "no lines": flat(lines=[]), "lines of nothing": flat(lines=[[]]), "not lines": flat(lines="M0 0"), "no strip": {"lines": TY["lines"]}, "a strip as wide as a wall": flat(wide=9000), "a true strip": flat(wide=True),
           "half a point": far(10, 10, 0), "a word in it": far(10, 10, 0, "9"), "a part of a number": far(900.5, 0, 0, 9), "nothing at all in it": far(None, 0, 0, 9), "yes in it": far(True, 0, 0, 9),
           "off the strip": far(99999, 0, 0, 9), "far under it": far(900, 9000, 0, 9), "a pen as wide as a hand": far(900, 0, 900, 9), "a pen of nothing": far(900, 0, -50, 9), "back in time": {"wide": 358, "lines": [[400, 600, 50, 90, 900, 0, 0, -9]]},
           "a day of it": far(900, 0, 0, 86_400_000), "a dot": far(1, 0, 0, 9), "a number past counting": far(10 ** 30, 0, 0, 9),
           "more lines than a name has": many(61, 3), "more points than a name has": many(1, 4001)}
    got = [k for k, v in bad.items() if signature.check(v) is not None]
    most = signature.check(many(60, 3)) and signature.check(many(1, 4000))
    check(f"nothing that is not a name is taken for one ({len(bad)} of them)", got == [], json.dumps(got))
    check("...and one with as many lines, or as many points, as a name may have still is", bool(most))
    more = signature.check({**TY, "html": "<script>", "d": "M0 0", "lines": TY["lines"]})
    check("...and of what is, nothing is kept that is not its lines", more == good)


@part(2)
def _():
    look = lambda n: signature._signed_mark(signature.check(n))  # noqa: E731
    m = look(TY)
    pts = [(float(x), float(y)) for d, _w in m["d"] for x, y in [re.match(r"M([-\d.]+) ([-\d.]+)l", d).groups()]]
    check("what a page draws of it is lines in a box of its own, the pen's stroke under them, light enough for a page of cards", 4 <= len(m["d"]) <= 40 and all(0 <= x <= m["wide"] and 0 <= y <= m["high"] for x, y in pts) and sum(len(d) for d, _w in m["d"]) < 4000 and set(m) == {"d", "box", "wide", "high"},
          json.dumps([len(m["d"]), m["box"], sum(len(d) for d, _w in m["d"])]))
    small, big, long_ = (signed([(150, 80), (160, 90), (170, 80)], [(174, 82), (182, 92)]), signed([(10, 10), (12, 165)], [(20, 90), (340, 88)]), signed([(4, 90)] + [(4 + 8 * i, 84 + 12 * (i % 2)) for i in range(1, 44)]))
    sizes = {k: (look(v)["wide"], look(v)["high"]) for k, v in (("small", small), ("big", big), ("long", long_), ("ty", TY))}
    check("...small or large on the strip, it is a name's size on a drawing: no wider than a name may be, no taller, and a small one not magnified past what a pen is", all(w <= signature.WIDEST + 40 and h <= signature.TALL + 60 for w, h in sizes.values()) and sizes["small"][1] < 90, json.dumps(sizes))
    rows = signature.drawn(signature.check(TY))
    ys = sorted(p[1] for r in rows for p in r)
    check("...it stands on what most of it stands on, and a tail hangs under", -signature.TALL <= ys[0] < -40 and 0 < ys[-1] < 40 and ys[int(len(ys) * .93)] == 0, json.dumps([round(ys[0]), round(ys[-1])]))
    under = lambda n: max(float(v) for v in re.findall(r"M[-\d.]+ ([-\d.]+)l", look(n)["d"][-1][0]))  # noqa: E731
    check("...with the stroke under all of it, lower where a tail hangs", under(TY) > under(signed([(40, 60), (200, 62)], [(60, 40), (62, 100)])) - 60 and under(TY) > look(TY)["high"] * .6, json.dumps([under(TY), look(TY)["high"]]))


@part(3)
def _():
    ann = person("ann", "Ann Lee")
    a = Asks(ann)
    refused = {"signed out": Asks(None).ask("/you/signature", {"name": TY}).status_code, "another site's page": a.ask("/you/signature", {"name": TY}, {"Origin": "https://elsewhere.example"}).status_code, "no token": a.c.post("/you/signature", json={"name": TY}, base_url=BASE).status_code,
               "no name": a.ask("/you/signature", {}).status_code, "not a name": a.sign({"wide": 1})[0], "not JSON": a.c.post("/you/signature", data="x", headers=a.h, base_url=BASE).status_code}
    check("a name is kept for somebody signed in, on a page of the site's, and for nobody else, and nothing that is not one", refused == {"signed out": 403, "another site's page": 403, "no token": 403, "no name": 400, "not a name": 400, "not JSON": 400}
          and kept_of(ann) == [] and asked_of(ann) is None, json.dumps(refused))
    code, first = a.sign(TY)
    check("signed, the answer is what a page will draw of it, that it is theirs, and that there was none before", code == 200 and first["ok"] and first["own"] is True and first["was"] is None and first["name"]["say"] == "Ann" and len(first["name"]["d"]) >= 4 and len(kept_of(ann)) == 1 and asked_of(ann) is not None, json.dumps([code, first["own"], first["was"]]))
    _c, second = a.sign(JU)
    check("...signed again, the new one is theirs and the one before is handed back, to be put back", second["was"] == TY and [json.loads(r[0]) for r in kept_of(ann)] == [TY, JU] and second["name"]["d"] != first["name"]["d"], json.dumps(second["was"])[:80])
    _c, twice = a.sign(JU)      # (its answer never came, and "Use this one" is pressed again)
    check("...sent again because its answer was lost on the way, nothing changes, and what can be put back is still the one before it", twice == second and [json.loads(r[0]) for r in kept_of(ann)] == [TY, JU], json.dumps(twice["was"])[:80])
    _c, third = a.sign(second["was"])
    check("...put back, it is that very one; and the last two are all that is ever kept", third["name"] == first["name"] and third["was"] == JU and [json.loads(r[0]) for r in kept_of(ann)] == [JU, TY])
    _c, none = a.sign(None)
    check("...and with none, they are in the Skribl hand again, as before they had signed", none["own"] is False and none["was"] == TY and kept_of(ann) == [] and none["name"]["d"] == signature._lettered_mark("Ann")["d"], json.dumps(none["own"]))
    cat = person("cat", "Cat Moss")
    later = Asks(cat).ask("/you/signature", {"later": True})
    check("not now is an answer: it is kept that they were asked, and nothing else", later.get_json() == {"ok": True} and asked_of(cat) is not None and kept_of(cat) == [])
    dee = person("dee", "Dee Fox")
    was_, security.LIMITS["signature"] = security.LIMITS["signature"], SIGNS
    many = [Asks(dee).sign(TY)[0] for _ in range(SIGNS[0] + 2)]
    security.LIMITS["signature"] = was_
    check("a great many in an hour are too many", many[:SIGNS[0]] == [200] * SIGNS[0] and many[-1] == 429, json.dumps([SIGNS, many[-3:]]))


@part(4)
def _():
    eve = person("eve", "Eve Ash")
    p, q = post(eve), post(eve)
    seen = lambda path, who=owner: paths(name_on(Asks(who).page(path)))  # noqa: E731
    before = seen("/p/" + p["post"])
    hand = [d for d, _w in signature._lettered_mark("Eve")["d"]]
    Asks(eve).sign(TY)
    want = [d for d, _w in signature._signed_mark(signature.check(TY))["d"]]
    sid = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (p["post"],)).fetchone()[0]
    after = {k: seen(v) for k, v in {"a post": "/p/" + p["post"], "one posted before it was signed": "/p/" + q["post"], "the page its link opens": "/s/" + sid, "their profile": "/@eve", "BloobToob": "/bloobtoob?show=everyone&start=" + p["post"]}.items()}
    check("signed, it is on every drawing of theirs that has words, wherever one is watched, the ones from before with it", before == hand and all(v == want for v in after.values()), json.dumps({k: len(v) for k, v in after.items()}))
    home = Asks(owner).page("/?feed=everyone")
    check("...on Home too, each drawing with its own maker's", home.count('data-say="Eve"') >= 2 and paths(home[home.index('data-say="Eve"'):])[:len(want)] == want)
    with app.app_context():
        db.session.get(Person, eve[0]).display_name = "Evelyn Ash"
        db.session.commit()
    t = Asks(owner).page("/p/" + p["post"])
    check("...another name on their profile changes what is said of it, and not how they sign", paths(name_on(t)) == want and "Read what Evelyn wrote" in t)
    Asks(eve).sign(None)
    check("...and taken away it is off all of them", seen("/p/" + p["post"]) == [d for d, _w in signature._lettered_mark("Evelyn")["d"]])
    n = {"q": 0}
    fay, gus = person("fay", "Fay Orr"), person("gus", "Gus Elm")
    for who in (fay, gus):
        Asks(who).sign(JU)
        [post(who) for _ in range(3)]

    def count(_c, _cur, sql, *_a):
        n["q"] += "social_signatures" in sql
    with app.app_context():
        sa.event.listen(db.engine, "before_cursor_execute", count)
    Asks(owner).page("/?feed=everyone")
    with app.app_context():
        sa.event.remove(db.engine, "before_cursor_execute", count)
    check("a page of many people's drawings asks for all their names at once", n["q"] == 1, json.dumps(n))


@part(5)
def _():
    hal = person("hal", "Hal Low")
    p = post(hal)
    Asks(hal).sign(JU)
    Asks(hal).sign(TY)      # (the one before is there too, and is not what they fall back to)
    with app.app_context():
        for kind, target in (("post", p["post"]), ("person", hal[1])):
            db.session.add(Report(public_id=new_public_id(), kind=kind, target=target, about_id=hal[0], reason="abuse", note=None, reporter_key="k" * 20 + kind, created_at=utcnow(), state="open"))
        db.session.commit()
    o = Asks(owner)
    t = o.page("/reports")
    want = [d for d, _w in signature._signed_mark(signature.check(TY))["d"]]
    check("a report about something of somebody's, or about them, shows how they sign, and a way to take it off alone", t.count("Their signature:") == 2 and t.count("Take it off") == 2 and paths(t[t.index("Their signature:"):])[:len(want)] == want)
    r = o.form("/reports/unsign", who=hal[1])
    t = o.page("/reports")
    rows = kept_of(hal)
    check("...taken off, a copy is kept, they are in the Skribl hand, and nothing else has changed: the reports wait still, the post is up", r.status_code == 303 and "note=unsigned" in r.headers["Location"] and len(rows) == 2 and all(x[1] is not None for x in rows) and "Their signature:" not in t and t.count('data-rep data-kind') >= 2
          and paths(name_on(o.page("/p/" + p["post"]))) == [d for d, _w in signature._lettered_mark("Hal")["d"]], json.dumps([r.status_code, len(rows)]))
    code, j = Asks(hal).sign(JU)
    check("...they can sign another, and the copy of the one that was taken off stays", code == 200 and j["was"] is None and [(json.loads(x[0]) == JU, x[1] is None) for x in kept_of(hal)] == [(True, False), (False, False), (True, True)], json.dumps(j["was"]))
    who = person("ian", "Ian Poe", admin=False)
    out = [Asks(who).form("/reports/unsign", who=hal[1]).status_code, o.c.post("/reports/unsign", data={"who": hal[1]}, base_url=BASE).status_code, o.form("/reports/unsign", who="site:nobody").headers["Location"].split("note=")[1]]
    check("...only an admin can, on a page of the site's, and somebody who is not there is said to be gone", out == [404, 403, "gone"] and kept_of(hal)[-1][1] is None, json.dumps(out))


@part(6)
def _():
    jan = person("jan", "Jan Bay")
    Asks(jan).sign(TY)
    Asks(owner).form("/reports/unsign", who=jan[1])
    Asks(jan).sign(JU)
    n = len(kept_of(jan))
    says = Asks(jan).page("/you/delete")
    said = []

    def heard(_c, _cur, sql, *_a):
        said.append(sql)
    with app.test_request_context("/"):
        sa.event.listen(db.engine, "before_cursor_execute", heard)
        delete_person(db.session, jan[0])
        db.session.commit()
        sa.event.remove(db.engine, "before_cursor_execute", heard)
    own = [i for i, q in enumerate(said) if q.startswith("DELETE FROM social_signatures")]
    person_ = [i for i, q in enumerate(said) if q.startswith("DELETE FROM social_people ")]
    check("somebody who leaves takes every one they signed with them, one that was taken down too; and the page says so before", n == 2 and kept_of(jan) == [] and "your signature" in says.lower(), json.dumps([n, len(kept_of(jan))]))
    check("...by the site's own hand, before they go: the database's cascade is a net under it and no more", len(own) == 1 and len(person_) == 1 and own[0] < person_[0], json.dumps([own, person_]))


DESK = dict(viewport={"width": 1280, "height": 860}, device_scale_factor=1)
PHONE = dict(viewport={"width": 402, "height": 812}, device_scale_factor=2, is_mobile=True, has_touch=True)
QUIET = "try { localStorage.setItem('skribl.hello.v1', '1'); sessionStorage.setItem('blooby.splash.launch', '1'); } catch (e) {}"
# (Before any of the page's own: while it is deaf, a finger's lift reaches nobody.)
DEAF = "['pointerup', 'pointercancel', 'touchend', 'touchcancel', 'lostpointercapture'].forEach((k) => window.addEventListener(k, (e) => { if (window.__deaf) e.stopImmediatePropagation(); }, true));"
WATCH = "document.addEventListener('securitypolicyviolation', (e) => (window.__csp = window.__csp || []).push(e.violatedDirective + ' ' + e.blockedURI));"
STROKES = [[(40, 60), (150, 52)], [(92, 56), (82, 110), (74, 132), (96, 118), (120, 96), (112, 124), (128, 122), (150, 96), (144, 140), (132, 160), (150, 128), (190, 66), (182, 122), (206, 100), (226, 112), (250, 100), (296, 104)]]


class See:
    """Somebody on the site, in a browser of their own."""
    def __init__(self, b, who, **kw):
        self.ctx = b.new_context(**{**DESK, **kw})
        self.ctx.set_default_timeout(12000)
        self.touch = bool(kw.get("has_touch"))
        self.ctx.add_init_script(QUIET + WATCH + DEAF)
        self.ctx.add_cookies([{"name": security.COOKIE, "value": cookie(who), "url": BASE}])
        self.pg = self.ctx.new_page()
        self.sent = []
        self.pg.on("request", lambda r: self.sent.append(r.post_data) if r.url.endswith("/you/signature") else None)
        self.pg.on("pageerror", lambda e: ERRS.append(f"{e} @ {self.pg.url}"[:300]))
        self.pg.on("console", lambda m: ERRS.append(f"console: {m.text[:200]} @ {self.pg.url}") if m.type == "error" and "Failed to load resource" not in m.text else None)

    def go(self, path):
        self.pg.goto(BASE + path)
        return self

    def press(self, sel):
        t = self.pg.locator(sel).first
        (t.tap if self.touch else t.click)()
        return self

    def sign(self, strokes=STROKES):
        """The name written on the strip, with a finger where there is one and a mouse where there is not."""
        r = self.pg.locator("[data-sign-strip]").bounding_box()
        cdp = self.ctx.new_cdp_session(self.pg) if self.touch and ENGINE == "chromium" else None
        for pts in strokes:
            way = [(x0 + (x1 - x0) * k / 5, y0 + (y1 - y0) * k / 5) for (x0, y0), (x1, y1) in zip(pts, pts[1:]) for k in range(5)] + [pts[-1]]
            at = [(r["x"] + x * r["width"] / 358, r["y"] + y) for x, y in way]
            if cdp:
                cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": at[0][0], "y": at[0][1]}]})
                for x, y in at[1:]:
                    cdp.send("Input.dispatchTouchEvent", {"type": "touchMove", "touchPoints": [{"x": x, "y": y}]})
                cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            else:
                self.pg.mouse.move(*at[0])
                self.pg.mouse.down()
                for x, y in at[1:]:
                    self.pg.mouse.move(x, y)
                self.pg.mouse.up()
        return self

    def finger(self, pts, lift=True):
        """One line, in the strip's own pixels, by a real touch; `lift` False: the finger goes and the page is not told."""
        r = self.pg.locator("[data-sign-strip]").bounding_box()
        cdp = self.ctx.new_cdp_session(self.pg)
        way = [(x0 + (x1 - x0) * k / 6, y0 + (y1 - y0) * k / 6) for (x0, y0), (x1, y1) in zip(pts, pts[1:]) for k in range(6)] + [pts[-1]]
        for i, (x, y) in enumerate(way):
            cdp.send("Input.dispatchTouchEvent", {"type": "touchMove" if i else "touchStart", "touchPoints": [{"x": r["x"] + x, "y": r["y"] + y}]})
        self.pg.evaluate("(on) => { window.__deaf = on; }", not lift)
        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
        if not lift:
            self.pg.wait_for_timeout(60)
            self.pg.evaluate("() => { window.__deaf = false; }")
        return self

    def up(self, on=True):
        self.pg.wait_for_function("(on) => { const e = document.getElementById('signSheet'), c = e.querySelector('.make-sheet'); return on ? !e.hidden && !c.getAnimations().length && c.getBoundingClientRect().bottom <= innerHeight + 1 : e.hidden; }", arg=on)
        if on:
            self.pg.wait_for_timeout(60)
        return self

    def soon(self, js, ms=900):
        """Whether it comes to be so, a moment at most from now."""
        try:
            self.pg.wait_for_function(js, timeout=ms)
            return True
        except Exception:  # noqa: BLE001 -- it did not
            return False

    def ink(self):
        return self.pg.evaluate("() => { const c = document.querySelector('[data-sign-strip] canvas'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data; let n = 0; for (let i = 3; i < d.length; i += 4) if (d[i] > 90) n++; return +(n * 100 / (c.width * c.height)).toFixed(2); }")

    def close(self):
        try:
            ERRS.extend("refused: " + v for v in self.pg.evaluate("() => window.__csp || []"))
        except Exception:  # noqa: BLE001 -- a page on its way somewhere
            pass
        self.ctx.close()


PANEL = """() => { const p = document.querySelector('[data-sign-panel]'), v = (s) => p.querySelector(s); return { sub: v('[data-sign-sub]').textContent, open: v('[data-sign-open]').textContent.trim(), said: v('[data-sign-said]').hidden ? null : v('[data-sign-said]').innerText.trim(), n: p.querySelectorAll('[data-sign-now] path').length, d: p.querySelector('[data-sign-now] path').getAttribute('d') }; }"""


def contrast(a, b_):
    def lum(c):
        v = [x / 255 for x in c]
        v = [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in v]
        return .2126 * v[0] + .7152 * v[1] + .0722 * v[2]
    x, y = sorted((lum(a), lum(b_)), reverse=True)
    return (x + .05) / (y + .05)


rgb = lambda s: [float(v) for v in re.findall(r"[\d.]+", s or "")[:3]]  # noqa: E731

with sync_playwright() as pw:
    b = getattr(pw, ENGINE).launch()

    @part(7)
    def _():
        for name, kw, handle in (("a finger on a phone", PHONE, "kim"), ("a mouse on a desk", DESK, "lou")):
            who = person(handle, handle.title() + " Oak")
            s = See(b, who, **kw).go("/you/edit")
            z = [s.pg.evaluate(PANEL)]
            s.press("[data-sign-open]").up()
            shut = s.pg.evaluate("() => [document.getElementById('signTitle').textContent, document.querySelector('[data-sign-keep]').disabled, document.querySelector('[data-sign-over]').hidden, document.querySelector('[data-sign-not]').textContent]")
            s.sign(STROKES[:1])
            one, able = s.ink(), s.pg.evaluate("() => [document.querySelector('[data-sign-keep]').disabled, document.querySelector('[data-sign-over]').hidden]")
            s.press("[data-sign-over]")      # (at once: the tap after a flick is one Chrome keeps for itself, unless the strip has said the touch is its own)
            at_once = s.soon("() => document.querySelector('[data-sign-over]').hidden")
            over = [at_once, s.ink(), s.pg.evaluate("() => [document.querySelector('[data-sign-keep]').disabled, document.querySelector('[data-sign-over]').hidden, getComputedStyle(document.querySelector('[data-sign-here]')).opacity]")]
            check(f"{name}: a strip of paper, and nothing to keep until there is a name on it", shut == ["Sign your name", True, True, "Not now"] and one > .2 and able == [False, False], json.dumps([shut, one, able]))
            check("...started over, at a tap straight after the stroke, it is a clean strip again", over[0] and over[1] == 0 and over[2][:2] == [True, True], json.dumps(over))
            s.press("[data-sign-not]").up(False)
            check("...not now, and nothing has changed, nor been sent", s.pg.evaluate(PANEL) == z[0] and s.sent == [] and kept_of(who) == [])
            s.press("[data-sign-open]").up().sign().press("[data-sign-keep]").up(False)
            s.pg.wait_for_function("() => !document.querySelector('[data-sign-said]').hidden")
            z.append(s.pg.evaluate(PANEL))
            got = json.loads(kept_of(who)[0][0])
            check("...kept, it is the name there now, and it says so", z[0]["open"] == "Sign it yourself" and "Skribl’s hand" in z[0]["sub"] and z[1]["open"] == "Sign it again" and z[1]["sub"] == "In the corner of every drawing you post with words." and z[1]["said"].startswith("That’s on all of them now.") and z[1]["d"] != z[0]["d"], json.dumps(z))
            pts = signature._lines(got)
            check("...every line of it as it was written, its pace with it", len(pts) == 2 and sum(map(len, pts)) > 60 and pts[1][-1][3] > pts[0][-1][3] > 0 and max(p[2] for r in pts for p in r) - min(p[2] for r in pts for p in r) > .5, json.dumps([len(pts), sum(map(len, pts)), pts[1][-1]]))
            s.press("[data-sign-open]").up()
            again = s.pg.evaluate("() => [document.getElementById('signTitle').textContent, document.querySelector('[data-sign-not]').textContent]")
            s.sign([[(60, 40), (62, 120), (40, 140)], [(90, 90), (92, 120), (120, 118)]])
            if handle == "kim":      # (kept, and the answer never comes: it says so, and is pressed again)
                s.pg.route("**/you/signature", lambda r: (r.fetch(), r.abort()))
                s.press("[data-sign-keep]")
                s.pg.wait_for_function("() => !document.querySelector('[data-sign-fail]').hidden && !document.querySelector('[data-sign-keep]').hasAttribute('aria-busy')")
                s.pg.unroute("**/you/signature")
            s.press("[data-sign-keep]").up(False)
            s.pg.wait_for_function("(d) => document.querySelector('[data-sign-now] path').getAttribute('d') !== d", arg=z[1]["d"])
            s.press("[data-sign-back]")
            s.pg.wait_for_function("(d) => document.querySelector('[data-sign-now] path').getAttribute('d') === d", arg=z[1]["d"])
            y = s.pg.evaluate(PANEL)
            check("...signed again, the old one can be put back, and is, though the first answer was lost on its way", again == ["Sign it again", "Keep the old one"] and y["said"] == "The old one’s back." and json.loads(kept_of(who)[-1][0]) == got and len(kept_of(who)) == 2, json.dumps([again, y["said"]]))
            s.pg.reload()
            check("...and it is there when they come back", s.pg.evaluate(PANEL)["d"] == z[1]["d"])
            s.close()
        # What cannot be kept is said, on the strip, and the name is still there to try again.
        who = person("max", "Max Fir")
        s = See(b, who, **PHONE).go("/you/edit")
        said = {}
        s.press("[data-sign-open]").up().sign()
        was = s.ink()
        for why, how in (("no answer", lambda r: r.abort()), ("too often", lambda r: r.fulfill(status=429, json={"error": "limited"})), ("an old page", lambda r: r.fulfill(status=403, json={"error": "stale"})), ("a page that is not an answer", lambda r: r.fulfill(status=502, body="<html>"))):
            s.pg.route("**/you/signature", how)
            s.press("[data-sign-keep]")
            s.pg.wait_for_function("() => !document.querySelector('[data-sign-fail]').hidden && !document.querySelector('[data-sign-keep]').hasAttribute('aria-busy')")
            said[why] = s.pg.locator("[data-sign-fail]").text_content()
            s.pg.unroute("**/you/signature")
        still_ = [s.ink(), s.pg.evaluate("() => !document.getElementById('signSheet').hidden")]
        s.press("[data-sign-keep]").up(False)
        s.close()
        check("a name that could not be kept is still there to try again, and it says why", len(set(said.values())) == 3 and said["no answer"] == said["a page that is not an answer"] and "signing" in said["too often"] and "Reload" in said["an old page"] and still_ == [was, True] and len(kept_of(who)) == 1, json.dumps([said, still_]))

    @part(8)
    def _():
        nia = person("nia", "Nia Elk")
        a = post(nia, words=False)
        mine = post(nia, to="me")
        c = post(nia)
        check("the first drawing of theirs with words for everybody goes to a page that asks; one with none, or just for them, does not", "#" not in a["go"] and "#" not in mine["go"] and c["go"].split("?")[0] == f"/p/{c['post']}" and c["go"].endswith("#sign"), json.dumps([a["go"], mine["go"], c["go"]]))
        s = See(b, nia, **PHONE).go(c["go"])
        s.up()
        z = s.pg.evaluate("() => [document.getElementById('signTitle').textContent, document.getElementById('signWhy').textContent, document.querySelector('[data-sign-keep]').textContent, document.querySelector('[data-sign-not]').textContent, location.hash, document.querySelector('.post-page [data-skribl-inline]')._skriblInline.state().state]")
        check("it is posted, it says so, and it asks: the drawing waits under it, finished", z[0] == "Sign it" and z[1].startswith("It’s posted.") and z[2:4] == ["Sign it", "I’ll sign later"] and z[4:] == ["", "idle"], json.dumps(z))
        s.sign().press("[data-sign-keep]")
        s.pg.wait_for_function("() => [...document.body.children].some((e) => e.nodeName === 'svg' && e.getAnimations().length)")
        s.pg.wait_for_function("() => ![...document.body.children].some((e) => e.nodeName === 'svg')")
        y = s.pg.evaluate("() => { const n = document.querySelector('.post-page [data-skribl-name]'); return [[...n.querySelectorAll('svg > path')].map((p) => p.getAttribute('d')), n.querySelectorAll('.edge > *').length, getComputedStyle(n).visibility, n.nextElementSibling._skriblInline.state().state]; }")
        want = [d for d, _w in signature._signed_mark(kept_of(nia)[0][0])["d"]]
        check("signed, it goes from the strip to its corner, and is the name on the drawing, which rests there signed", y[0] == want and y[1] == len(want) and y[2:] == ["visible", "idle"], json.dumps([len(y[0]), y[1:]]))
        s.press(".post-page [data-skribl-name]")
        s.pg.wait_for_function("() => document.querySelector('.post-page [data-skribl-name]')._two.side() === 'bloob' && !document.querySelector('.skribl-lift')")
        s.pg.reload()
        s.pg.wait_for_timeout(500)
        check("...and touched it is what brings the words", s.pg.evaluate("() => !document.getElementById('signSheet')"))
        d = post(nia)
        s.close()
        check("...asked once: the next one goes straight to its page", "#" not in d["go"], d["go"])
        oz = person("oz", "Oz Yew")
        c = post(oz)
        s = See(b, oz, **PHONE).go(c["go"])
        s.up().press("[data-sign-not]").up(False)
        s.pg.wait_for_function("() => { const p = document.querySelector('.post-page [data-skribl-inline]')._skriblInline; return p.state().state === 'playing' || p.state().elapsedMs > 0; }")
        d = post(oz)
        s.pg.goto("about:blank")      # (a page of its own again: from itself it would only go down to #sign)
        s.pg.goto(BASE + c["go"])
        s.pg.wait_for_timeout(700)
        gone = s.pg.evaluate("() => !document.getElementById('signSheet')")
        s.close()
        check("not now, and the drawing draws itself as any post's does; they are not asked again, on another or on that one", "#" not in d["go"] and gone and asked_of(oz) is not None and kept_of(oz) == [], json.dumps([d["go"], gone]))
        pat = person("pat", "Pat Reed")
        c = post(pat)
        s = See(b, pat, **PHONE).go(c["go"])
        s.up()
        s.pg.keyboard.press("Escape")
        s.up(False)
        s.pg.wait_for_timeout(300)
        s.close()
        check("...put away with a key it is the same answer", asked_of(pat) is not None)
        c = post(person("rex", "Rex Alder"))
        rex = OWN.connect().execute("select id, public_id, handle from social_people where handle = 'rex'").fetchone()
        s = See(b, rex, **PHONE).go(c["go"])
        s.up().sign(STROKES[:1])
        s.pg.touchscreen.tap(200, 60)
        s.up(False)
        s.pg.wait_for_timeout(300)
        s.close()
        d = post(rex)
        check("...but put away by a slip, a name on it, is no answer: the next one asks again", asked_of(rex) is None and d["go"].endswith("#sign"), d["go"])
        quinn = person("quinn", "Quinn Ives")
        c = post(quinn)
        who = Asks(owner).page("/p/" + c["post"])
        check("nobody else's page has the strip", "signSheet" not in who and "sign.js" not in who and "signSheet" in Asks(quinn).page("/p/" + c["post"]))
        ray = person("ray", "Ray Holt")
        c = post(ray)
        with app.app_context():      # (posted while nobody could sign)
            db.session.get(Person, ray[0]).sign_asked_at = None
            db.session.commit()
        home = Asks(ray).page("/?feed=everyone")
        d = post(ray)
        check("...and somebody who posted some before anybody could sign is asked at their next, and nowhere else until then", d["go"].endswith("#sign") and "signSheet" not in home and "signSheet" in Asks(ray).page("/p/" + d["post"]) and "data-sign-panel" in Asks(ray).page("/you/edit"), json.dumps([c["go"], d["go"]]))
        sid = post(quinn)["post"]
        t = Asks(quinn).page("/p/" + sid)
        check("...one of theirs opened as any other asks nothing: the strip is there for the post they have just made, and no script opens it without that", "signSheet" in t, "")

    @part(9)
    def _():
        who = person("sol", "Sol Ames")
        saw = {}
        for scheme in ("light", "dark"):
            s = See(b, who, color_scheme=scheme, **PHONE).go("/you/edit")
            s.press("[data-sign-open]").up()
            saw[scheme] = s.pg.evaluate("""() => { const q = (x) => document.querySelector(x), c = (e) => getComputedStyle(e), g = c(q('[data-sign-strip]')).backgroundColor; q('[data-sign-over]').hidden = false;
              const reach = (e) => { const b = e.getBoundingClientRect(), x = b.left + b.width / 2; let n = 0; for (let y = b.top - 30; y < b.bottom + 30; y++) if (document.elementFromPoint(x, y) === e) n++; return n; }, o = c(q('[data-sign-over]'));
              return { here: [c(q('[data-sign-here]')).color, g], name: [c(q('[data-sign-strip]')).color, g], over: [o.color, o.backgroundColor], tall: [q('[data-sign-keep]').getBoundingClientRect().height, reach(q('[data-sign-not]')), reach(q('[data-sign-over]'))] }; }""")
            s.close()
        reads = {f"{k} {n}": round(contrast(rgb(v[n][0]), rgb(v[n][1])), 1) for k, v in saw.items() for n in ("here", "name", "over")}
        check("the strip is a drawing's own paper in either light, and all that is on it reads, 4.5 to 1 or more", all(v >= 4.5 for v in reads.values()) and saw["light"]["name"] == saw["dark"]["name"], json.dumps(reads))
        check("...with a finger's room for each press", all(min(v["tall"]) >= 44 for v in saw.values()), json.dumps([v["tall"] for v in saw.values()]))
        fits = {}
        for name, (w, h) in (("small", (320, 568)), ("own", (402, 812)), ("side", (874, 402))):
            s = See(b, who, **{**PHONE, "viewport": {"width": w, "height": h}}).go("/you/edit")
            s.press("[data-sign-open]").up()
            z = s.pg.evaluate("() => { const c = document.querySelector('.sign-card'), s = document.querySelector('[data-sign-strip]').getBoundingClientRect(), k = document.querySelector('[data-sign-keep]'); k.scrollIntoView({ block: 'nearest' }); const b = k.getBoundingClientRect(); return [s.width, b.bottom <= innerHeight + 1, document.documentElement.scrollWidth <= innerWidth, c.scrollWidth <= c.clientWidth]; }")
            fits[name] = z
            s.close()
        check("...on a small phone, on the owner's and on one turned on its side, all of it can be reached", all(z[0] >= 200 and z[1:] == [True] * 3 for z in fits.values()), json.dumps(fits))
        s = See(b, who, **PHONE).go("/you/edit")
        s.press("[data-sign-open]").up()
        s.sign([[(180, 20), (182, 60), (184, 110), (186, 165)]])      # (a long line straight down: a sheet pulled by it would go with the finger)
        z = s.pg.evaluate("() => [document.getElementById('signSheet').hidden, document.querySelector('.sign-card').style.transform]")
        ink = s.ink()
        s.close()
        check("...and a line drawn straight down on it signs, and does not pull the sheet away", z == [False, ""] and ink > .2, json.dumps([z, ink]))

    @part(10)
    def _():
        TWO = [[(60, 40), (62, 120), (40, 140)], [(90, 90), (92, 120), (120, 118)]]
        who = person("tia", "Tia Vale")
        s = See(b, who, **PHONE).go("/you/edit")
        s.press("[data-sign-open]").up()
        w, h = s.pg.evaluate("() => [document.querySelector('[data-sign-strip]').clientWidth, document.querySelector('[data-sign-strip]').clientHeight]")
        s.finger([(60, 120), (90, 40), (120, -90), (170, -90), (190, 60), (w - 20, 90), (w + 25, 60)])
        s.press("[data-sign-keep]")
        s.soon("() => document.getElementById('signSheet').hidden", 4000)
        got = signature._lines(json.loads(kept_of(who)[0][0])) if kept_of(who) else []
        on = [(round(x), round(y)) for r in got for x, y, _w, _t in r] or [(0, 99)]
        check("a flourish that runs off the paper ends at its edge, begins there again as it comes back, and the name is kept", len(got) == 2 and all(0 <= x <= w and 0 <= y <= h for x, y in on) and on[-1][0] >= w - 4 and min(y for _x, y in on) <= 4, json.dumps([len(got), on[-1], w, min(y for _x, y in on)]))
        s.press("[data-sign-open]").up()
        s.finger(TWO[0], lift=False)
        one = s.ink()
        s.finger(TWO[1])
        two = s.ink()
        s.press("[data-sign-keep]").up(False)
        got = signature._lines(json.loads(kept_of(who)[-1][0]))
        check("a finger that has gone and nobody said so does not stop the next: it draws, a line of its own", len(got) == 2 and two > one * 1.2, json.dumps([len(got), one, two]))

        # Put away by a slip, and not.
        s.press("[data-sign-open]").up()
        s.sign(TWO)
        was = s.ink()
        s.pg.touchscreen.tap(200, 40)      # (outside it)
        s.up(False)
        s.press("[data-sign-open]").up()
        back = [s.ink(), s.pg.evaluate("() => [document.querySelector('[data-sign-keep]').disabled, document.querySelector('[data-sign-over]').hidden, document.querySelector('[data-sign-here]').classList.contains('is-gone')]")]
        s.press("[data-sign-not]").up(False)
        s.press("[data-sign-open]").up()
        clean = s.ink()
        check("put away by a slip, the name on the strip is there when it comes up again; not now, and it is clean", was > .3 and back == [was, [False, False, True]] and clean == 0, json.dumps([was, back, clean]))
        s.press("[data-sign-not]").up(False)

        # Put away while it is on its way.
        n = len(json.loads(kept_of(who)[-1][0])["lines"])
        for how in ("went", "did not"):
            held, old = [], s.pg.evaluate(PANEL)["d"]
            s.pg.route("**/you/signature", lambda r: held.append(r))      # noqa: B023 -- (this time round's)
            s.press("[data-sign-open]").up()
            s.sign(TWO + [[(200, 60), (240, 100)]] if how == "went" else TWO[:1])
            s.press("[data-sign-keep]")
            s.pg.wait_for_function("() => document.querySelector('[data-sign-keep]').hasAttribute('aria-busy')")
            s.pg.keyboard.press("Escape")
            s.up(False)
            while not held:
                s.pg.wait_for_timeout(20)
            (held[0].continue_ if how == "went" else held[0].abort)()
            if how == "went":
                new = s.soon("() => document.querySelector('[data-sign-now] path').getAttribute('d') !== " + json.dumps(old), 4000)
                z = [new, s.pg.evaluate("() => [document.querySelector('[data-sign-saying]').textContent, document.getElementById('signSheet').hidden]"), len(json.loads(kept_of(who)[-1][0])["lines"])]
                check("put away while it was on its way, it is kept, and the page has it and says so", z == [True, ["That’s on all of them now.", True], 3] and n == 2, json.dumps([z, n]))
            else:
                s.soon("() => !document.getElementById('signSheet').hidden", 4000)
                s.pg.wait_for_timeout(400)
                z = s.pg.evaluate("() => [document.querySelector('[data-sign-fail]').hidden, document.querySelector('[data-sign-keep]').disabled]")
                check("...and what did not go brings the strip up again, the name on it, and says so", z == [False, False] and s.ink() > .2 and len(json.loads(kept_of(who)[-1][0])["lines"]) == 3, json.dumps([z, s.ink()]))
            s.pg.unroute("**/you/signature")
        s.press("[data-sign-not]").up(False)
        s.close()

        # A phone turned with a name on the strip.
        s = See(b, who, **{**PHONE, "viewport": {"width": 812, "height": 402}}).go("/you/edit")
        s.press("[data-sign-open]").up()
        wide = s.pg.evaluate("() => document.querySelector('[data-sign-strip]').clientWidth")
        s.finger([(30, 60), (60, 130), (wide - 30, 60)]).finger([(wide - 90, 100), (wide - 12, 124)])
        s.pg.set_viewport_size({"width": 402, "height": 812})
        s.pg.wait_for_function("(w) => { const e = document.querySelector('[data-sign-strip]'); return e.clientWidth < w && e.querySelector('canvas').width === Math.round(e.clientWidth * 2); }", arg=wide)
        was = kept_of(who)[-1][0]
        s.press("[data-sign-keep]")
        s.soon("() => document.getElementById('signSheet').hidden", 4000)
        got = json.loads(kept_of(who)[-1][0])
        far = max(p[0] for r in signature._lines(got) for p in r) if kept_of(who)[-1][0] != was else 0
        s.close()
        check("a phone turned with a name on it: all of it is still on the paper, and is kept", wide > 402 and got["wide"] < 402 and got["wide"] - 24 < far <= got["wide"], json.dumps([wide, got["wide"], far]))

        # A long rest, and more lines than a name has.
        s = See(b, who, **PHONE).go("/you/edit")
        s.press("[data-sign-open]").up()
        s.pg.evaluate("""() => { const e = document.querySelector('[data-sign-strip]'), r = e.getBoundingClientRect(), at = (k, x, y, t) => { const v = new PointerEvent(k, { pointerId: 1, pointerType: 'mouse', isPrimary: true, bubbles: true, cancelable: true, clientX: r.left + x, clientY: r.top + y }); Object.defineProperty(v, 'timeStamp', { value: t }); e.dispatchEvent(v); };
          for (let n = 0; n < 75; n++) { const t = 1000 + n * 20 * 60000; at('pointerdown', 20 + 4 * n, 60, t); at('pointermove', 20 + 4 * n, 90, t + 30); at('pointerup', 20 + 4 * n, 90, t + 40); } }""")
        s.press("[data-sign-keep]").up(False)
        got = signature._lines(json.loads(kept_of(who)[-1][0]))
        s.close()
        check("twenty minutes between two lines, and more of them than a name may have: it is kept, all a name can be", len(got) == 60 and got[-1][-1][3] < 60 * 1600, json.dumps([len(got), got[-1][-1][3]]))

        # Where the focus goes, and what somebody is told whose name was taken off.
        s = See(b, who, **DESK).go("/you/edit")
        s.press("[data-sign-open]").up()
        z = [s.pg.evaluate("() => document.activeElement.id")]
        s.pg.keyboard.press("Escape")
        s.up(False)
        z.append(s.pg.evaluate("() => document.activeElement.hasAttribute('data-sign-open')"))
        s.close()
        check("the focus goes to the strip's sheet as it comes up, and back to the button as it goes", z == ["signTitle", True], json.dumps(z))
        with app.test_request_context("/"):
            signature.put_down(who[0])
            db.session.commit()
        t = Asks(who).page("/you/edit")
        t2 = Asks(person("uma", "Uma Dell")).page("/you/edit")
        check("one whose name was taken off is told so where they sign, and somebody who never signed is not", "The one you signed was taken off" in t and "Sign it yourself" in t and "taken off" not in t2 and "You haven’t signed yet" in t2)

    @part(11)
    def _():
        vi, wes = person("vi", "Vi Lark"), person("wes", "Wes Pine")
        for _n in range(3):
            post(vi)
        TIP = "() => { const t = document.querySelector('[data-name-tip]'), n = t.previousElementSibling && t.closest('.post-card') ? t.closest('.post-card').querySelector('.skribl-name') : null, r = t.getBoundingClientRect(), a = n && n.getBoundingClientRect(); return { up: !t.hidden && t.classList.contains('is-up'), say: t.textContent, under: !!n && r.top > a.bottom && r.top < a.bottom + 16 && r.left >= 0 && r.right <= innerWidth, side: n && n._two.side(), kept: localStorage.getItem('blooby.nameTip'), sides: [...document.querySelectorAll('.skribl-name')].filter((e) => e._two && e._two.side() === 'bloob').length }; }"
        UP = "() => document.querySelector('[data-name-tip]').classList.contains('is-up')"
        ON = "(() => { const n = [...document.querySelectorAll('.post-card .skribl-name')]; return n.length && n.every((e) => e._two); })()"

        def home(quiet=True, **kw):
            s = See(b, wes, **{**PHONE, **kw})
            s.ctx.add_init_script("try { localStorage.setItem('blooby.tvTip', '1'); } catch (e) {}")
            if quiet:      # (one drawing in sight, at rest: what plays by itself on Home is another suite's)
                s.ctx.add_init_script("try { localStorage.setItem('skribl.watch', 'off'); } catch (e) {}")
            s.go("/?feed=everyone")
            s.pg.wait_for_function("() => " + ON)
            return s

        s = home()
        z = [s.pg.evaluate(TIP)]
        s.pg.wait_for_function(UP)
        z.append(s.pg.evaluate(TIP))
        s.pg.wait_for_function("() => [...document.querySelectorAll('.skribl-name')].some((n) => n._two.side() === 'bloob')")
        z.append(s.pg.evaluate(TIP))
        s.pg.wait_for_function("() => ![...document.querySelectorAll('.skribl-name')].some((n) => n._two.side() === 'bloob')")
        z.append(s.pg.evaluate(TIP))
        s.pg.wait_for_function("() => document.querySelector('[data-name-tip]').hidden")
        check("the first name somebody meets on Home does it by itself: a line under it says how, the drawing becomes its words, and goes back",
              not z[0]["up"] and z[0]["kept"] is None and z[1]["up"] and z[1]["under"] and z[1]["say"] == "Touch a name to read what’s written" and z[1]["kept"] == "1" and z[2]["side"] == "bloob" and z[2]["up"] and z[2]["sides"] == 1 and z[3]["side"] == "skribl" and z[3]["up"], json.dumps(z))
        s.pg.reload()
        s.pg.wait_for_function("() => " + ON)
        s.pg.wait_for_timeout(2600)
        check("...once: not when they come back", not s.pg.evaluate(TIP)["up"] and s.pg.evaluate(TIP)["sides"] == 0)
        s.close()

        # Theirs from the first touch: whatever side is up stays up, and nothing more happens.
        s = home()
        s.pg.wait_for_function("() => [...document.querySelectorAll('.skribl-name')].some((n) => n._two.side() === 'bloob')")
        s.pg.touchscreen.tap(4, 420)      # (beside the cards: nothing is there)
        s.pg.wait_for_function("() => document.querySelector('[data-name-tip]').hidden")
        s.pg.wait_for_timeout(4600)
        z = s.pg.evaluate(TIP)
        s.close()
        check("the first touch is theirs: the line goes, and the words that are up stay up", not z["up"] and z["sides"] == 1, json.dumps(z))

        # A hand that has not stopped is not stopped for; and one that finds a name first is told nothing.
        s = home()
        for _k in range(8):
            s.pg.mouse.wheel(0, 3) if ENGINE == "chromium" else s.pg.evaluate("() => window.scrollBy(0, 3)")      # (WebKit has no wheel for a phone)
            s.pg.wait_for_timeout(350)
        z = [s.pg.evaluate(TIP)["up"], s.pg.evaluate(TIP)["kept"]]      # (up, and sent away again by the next move, it would have been kept as shown)
        s.press(".post-card .skribl-name")
        s.pg.wait_for_function("() => [...document.querySelectorAll('.skribl-name')].some((n) => n._two.side() === 'bloob')")
        s.pg.wait_for_timeout(2600)
        z += [s.pg.evaluate(TIP)[k] for k in ("up", "kept", "sides")]
        s.close()
        check("not while a hand is moving; and somebody who touches one first has found it, and is told nothing", z == [False, None, False, "1", 1], json.dumps(z))

        # A KEY'S PRESS, AND A SCREEN READER'S, is a click with no finger in it, and theirs as much: until Jan 1 the line came all the same, and its own press
        # took a paper that was still turning back again.
        s = home()
        s.pg.evaluate("() => document.querySelector('.post-card .skribl-name').focus({ preventScroll: true })")
        s.pg.keyboard.press("Enter")
        s.pg.wait_for_function("() => [...document.querySelectorAll('.skribl-name')].some((n) => n._two.side() === 'bloob')")
        s.pg.wait_for_timeout(5200)
        z = [s.pg.evaluate(TIP)[k] for k in ("up", "kept", "sides")]
        s.close()
        check("...nor somebody who finds one with a key: it turns, and stays", z == [False, "1", 1], json.dumps(z))

        # Nothing over it, and the TV's own tip first.
        s = home()
        s.pg.evaluate("() => { const t = document.createElement('span'); t.className = 'tv-tip is-up'; t.id = 'tv'; document.body.appendChild(t); }")
        s.pg.wait_for_timeout(2600)
        z = [s.pg.evaluate(TIP)["up"]]
        s.pg.evaluate("() => { document.getElementById('tv').remove(); }")
        z.append(s.soon(UP, 3000))
        s.close()
        check("one tip at a time: it waits for the TV's", z == [False, True], json.dumps(z))
        s = home(reduced_motion="reduce")
        s.pg.wait_for_function(UP)
        s.pg.wait_for_timeout(2500)
        z = s.pg.evaluate(TIP)
        s.close()
        check("with no motion wanted the drawing stays as it is, and the line alone says it", z["up"] and z["sides"] == 0, json.dumps(z))
        s = See(b, wes, **DESK).go("/?feed=everyone")
        s.pg.wait_for_function(UP)
        z = s.pg.evaluate(TIP)
        s.close()
        check("on a desk it says click", z["say"] == "Click a name to read what’s written" and z["under"], json.dumps(z))

    b.close()

if not ONLY or "12" in ONLY:
    print("\n12")
    check("no page error, no error on the console, and nothing the page's own policy refused", not ERRS, "; ".join(ERRS)[:900])

SRV.shutdown()
fails = [r for r in results if not r[0]]
print("\n" + "=" * 62)
print(f"{len(results) - len(fails)}/{len(results)} passed" + ("  FAILURES: " + ", ".join(r[1] for r in fails) if fails else ""))
raise SystemExit(1 if fails else 0)
