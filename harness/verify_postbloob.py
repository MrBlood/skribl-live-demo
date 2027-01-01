#!/usr/bin/env python3
"""A post keeps its drawing's own words, its Bloob (FUTURE.md 6az, step 3; skribl/bloobs.py): for everybody, or just for its maker.

In process with Flask's test client, people signed in with the site's own cookie and token, on a database of its own: no browser, no server.

"JUST FOR ME" IS NEVER SENT TO ANYBODY ELSE is what most of these rows are for, asked of every page and every answer somebody else can get; and
NOTHING ANYBODY WROTE IS LOST: a change that says nothing of the words leaves them, and an answer never says they were kept where they were not.

  1. taken, by both of its doors (the site's and Skribl's own): kept as they came, said to be kept, handed out at an address of their own, and in
     nothing that is stored or answered of the drawing.
  2. just for their maker: every page and answer of the post, asked as a friend, as an admin and signed out, says nothing of them, and their address
     answers as it does for a post with none, to the letter.
  3. bounded and checked: too long, not words, or for somebody unheard of is refused, and no post is made; how they were written, unsound, is left
     out and the words stay; what no database keeps is made plain where it stands.
  4. changed: said, unsaid and none; from everybody to just me; the version a draw-back keeps has none; an old address goes on to the newest.
  5. let go: with the post, with the account, and by an admin's taking down (its maker has them still).
  6. read by whoever answers a report, whole, and by nobody else; never one just for its maker.
  7. back to the Studio, and posted again, they are its maker's with the drawing.
  8. what makes something else of a drawing (a comment, a letter, a face, a draw-back) takes none, even handed some.
  9. a site whose revision has not run: the post is made, and nothing says its words were kept.

POSTBLOOB_ONLY=<n>[,<m>] runs those rows (calibration).
"""
import copy
import hashlib
import hmac
import io
import json
import os
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402
import owndb  # noqa: E402

OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-postbloob-"), "words.db"))
# (With Skribl's token asked for, as blooby.app asks: only then is Skribl told who is signed in.)
os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-postbloob-suite", "SKRIBL_SOCIAL": "1", "SKRIBL_CSRF_PROTECT": "1",
                   "SKRIBL_RATE_MAX_POSTS": "1000000", "SKRIBL_RATE_MAX_ATTEMPTS": "1000000"})

import sqlalchemy as sa  # noqa: E402
from app import app, db  # noqa: E402
import skribl  # noqa: E402
import skribl.bloobs as bloobs  # noqa: E402
import skribl.takedown as takedown  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Follow, Person, new_person_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
with app.app_context():
    db.create_all()

ONLY = set(filter(None, os.environ.get("POSTBLOOB_ONLY", "").split(",")))
results = []
check = make_check(results, with_detail=True)


def part(n):
    def run(f):
        if ONLY and str(n) not in ONLY:
            return
        print(f"\n{n}")
        try:
            f()
        except Exception as e:  # noqa: BLE001 -- said as a row
            import traceback
            check(f"part {n} came to its end", False, traceback.format_exc()[-700:] or repr(e))
    return run


HERON = "Nobody asked the heron"      # (words that are nowhere else)
TEXT = HERON + "\nshe came with the river"
PEN = [[0, 0, 0, 0, 100, 120, 700, 90, 5], [0, 300, 10, 200, 100, 40, 0, 60, 0]]
#: As the editor makes one (lib/bloob.js writing), small.
AS = {"page": [300, 200], "cap": 21.5, "pace": 4, "pens": [["#1f1b2e", 4, 0], ["#ff48b0", 4, 8]], "letters": [PEN, PEN[:1]],
      "lines": [{"at": [0, 22], "x": 24, "y": 60.25, "put": [0, 0, 0, 1, 640, 360], "over": [0, 100]},
                {"at": [23, 46], "x": 24, "y": 108, "put": [], "type": [["river", 200, 900]]}]}
LOOK = {"style": "yours", "size": 0.06, "weight": 4, "speed": 8, "ink": None, "align": "center", "his": {"line": None, "edge": None}, "rim": {"line": 4, "edge": "#ff48b0"}}


def bloob(text=TEXT, who=None, **more):
    return {"v": 1, "at": 1798000000000, "text": text, "look": copy.deepcopy(LOOK), "as": copy.deepcopy(AS), **({"for": who} if who else {}), **more}


def pad(**more):
    return {"frames": [{"strokes": [{"x": 40, "y": 40, "t": 0, "p": 0.5, "start": True}, {"x": 90, "y": 80, "t": 140, "p": 0.5}], "strokeGroups": [2], "background": {"color": "#f6f2ea"}}],
            "canvasSize": {"cssWidth": 300, "cssHeight": 200}, "playbackMode": "replay", **more}


def person(handle, name, **kw):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), **kw)
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


class Who:
    """Somebody, signed in or not, and what they are answered."""
    def __init__(self, public_id=None):
        self.id, self.c, self.h = public_id, app.test_client(), {}
        if public_id:
            sid = "words-" + public_id[-12:]
            with app.test_request_context("/"):
                site = security.site()
                cookie = site.serializer.dumps({"s": sid, "p": public_id, "g": 1})
                self.h = {security.CSRF_HEADER: security._b64(hmac.new(site.key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
            self.c.set_cookie(security.COOKIE, cookie)

    def get(self, path, **kw):
        return self.c.get(path, **kw)

    def send(self, how, path, body, **headers):
        if path.startswith("/api/"):      # (Skribl's own token, from its own cookie)
            if self.c.get_cookie("skribl_csrf") is None:
                self.c.get("/api/skribls?limit=1")
            headers = dict(headers, **{"X-Skribl-CSRF": self.c.get_cookie("skribl_csrf").value})
        return getattr(self.c, how)(path, data=json.dumps(body), content_type="application/json", headers=dict(self.h, **headers))

    def post(self, path, body, **headers):
        return self.send("post", path, body, **headers)

    def share(self, body):
        """A post of theirs: (its address, its drawing's id, the answer)."""
        r = self.post("/posts", body)
        a = r.get_json(silent=True) or {}
        return a.get("post"), sid_of(a.get("post")), a


def sid_of(pid):
    row = pid and OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()
    return row[0] if row else None


def rows(sid=None):
    """What is kept: [(its words, whom they are for)], of one drawing or of all."""
    q = "select b.text, b.who from skribl_post_bloobs b join skribl_posts p on p.id = b.post_id"
    return [tuple(r) for r in (OWN.connect().execute(q + " where p.public_id = ?", (sid,)) if sid else OWN.connect().execute(q)).fetchall()]


mira, juno, ada, zed = (person(*x) for x in (("mira", "Mira"), ("juno", "Juno"), ("ada", "Ada"), ("zed", "Zed")))
with app.app_context():
    db.session.execute(sa.update(Person).where(Person.id == ada[0]).values(is_admin=True))
    db.session.add_all([Follow(follower_id=mira[0], followed_id=juno[0]), Follow(follower_id=juno[0], followed_id=mira[0])])      # (friends)
    db.session.commit()
MIRA, JUNO, ADA, ZED, NOBODY = Who(mira[1]), Who(juno[1]), Who(ada[1]), Who(zed[1]), Who()
ADDRESS = "/s/{}/bloob.json"


def words_of(who, sid):
    r = who.get(ADDRESS.format(sid))
    return r.status_code, r.get_json(silent=True)


@part(1)
def _():
    pid, sid, a = MIRA.share({"words": "A heron", "payload": pad(bloob=bloob())})
    st, w = words_of(NOBODY, sid)
    keeps = {"v": 1, "text": TEXT, "as": AS}
    check("a post on the site with words on its back: its answer says they are kept, and for whom; anybody may turn it over, signed in or not, and is handed the words and how they were written, just as they came",
          a.get("ok") is True and a.get("bloob") == "all" and (st, w) == (200, keeps) and words_of(JUNO, sid) == (200, keeps), json.dumps([a, st, w])[:600])
    st, mine = words_of(MIRA, sid)
    check("...its maker is handed the look it is opened again with too, whom it is for and which side is in front; nobody is told when they were written", mine == dict(keeps, look=LOOK, front="skribl", **{"for": "all"}) and "at" not in mine and "1798000000000" not in json.dumps([w, mine]), json.dumps(mine)[:500])
    r = NOBODY.get(ADDRESS.format(sid))
    check("...at an address no cache may keep", r.headers.get("Cache-Control") == "private, no-store" and "ETag" not in r.headers, dict(r.headers).__repr__()[:300])
    kept = OWN.connect().execute("select payload_json, title, caption from skribl_posts where public_id = ?", (sid,)).fetchone()
    with app.test_request_context("/"):
        built = skribl.read_payload(sid, viewer_id=mira[1])
    replay = NOBODY.get(f"/api/skribls/{sid}")
    check("...and nothing that is stored, answered or built on of the drawing itself has a word of them", HERON not in json.dumps([list(kept), built]) and "bloob" not in json.dumps([list(kept), built]) and replay.status_code == 200 and HERON not in replay.get_data(as_text=True), str(kept)[:200])
    # Skribl's own door, as the Pad's own page posts.
    r = MIRA.post("/api/skribls", pad(title="Hers", bloob=bloob(who="me")))
    a = r.get_json()
    check("Skribl's own way of posting takes them the same, and says so", r.status_code == 201 and a.get("bloob") == "me" and rows(a["id"]) == [(TEXT, "me")], json.dumps(a)[:300])
    key = {"Idempotency-Key": "a-heron-and-a-river-0001"}
    one, two = (MIRA.post("/api/skribls", pad(bloob=bloob()), **key) for _ in range(2))
    check("...one sent again because its answer was lost is told so again", (one.status_code, two.status_code) == (201, 200) and one.get_json()["id"] == two.get_json()["id"] and two.get_json().get("bloob") == "all", json.dumps([one.get_json(), two.get_json()])[:400])
    body = {"words": "Twice", "payload": pad(bloob=bloob(who="me")), "key": "press-0123456789abcdef"}
    one, two = MIRA.share(body)[2], MIRA.share(body)[2]
    check("...and on the site, pressed again", one.get("ok") and two.get("again") is True and one["post"] == two["post"] and one["bloob"] == two["bloob"] == "me", json.dumps([one, two]))
    r = NOBODY.post("/api/skribls", pad(bloob=bloob()))
    s = r.get_json()
    check("somebody with no account may share words with their drawing", r.status_code == 201 and s.get("bloob") == "all" and words_of(JUNO, s["id"])[1] == keeps, json.dumps(s)[:300])
    pid, sid, a = MIRA.share({"art": True, "title": "Heron", "payload": pad(bloob=bloob())})
    check("a drawing posted as art has its words too: they are part of the art", a.get("bloob") == "all" and words_of(JUNO, sid)[0] == 200, json.dumps(a))
    pid, sid, a = MIRA.share({"words": "Plain", "payload": pad()})
    check("a post with none says nothing of any, and its address has none", a.get("ok") and "bloob" not in a and rows(sid) == [] and words_of(MIRA, sid) == (404, {"error": "No words here."}), json.dumps(a))


@part(2)
def _():
    pid, sid, a = MIRA.share({"words": "Something of mine", "payload": pad(visibility="public", bloob=bloob(who="me"))})
    none, nsid, _a = MIRA.share({"words": "Something of mine", "payload": pad(visibility="public")})
    st, w = words_of(MIRA, sid)
    check("just for its maker: she has them, every word", a.get("bloob") == "me" and st == 200 and w["text"] == TEXT and w["for"] == "me" and w["as"] == AS and w["look"] == LOOK, json.dumps([a, st, w])[:400])

    def answer(who, s):
        r = who.get(ADDRESS.format(s))
        return r.status_code, r.get_data(as_text=True), {k: v for k, v in r.headers.items() if k not in ("Set-Cookie", "Date", "Content-Security-Policy")}      # (a nonce of its own, every time)
    same = [answer(w, sid) == answer(w, nsid) and answer(w, sid)[0] == 404 for w in (JUNO, ADA, NOBODY)]
    check("...to a friend, to an admin and to somebody signed out its address answers as a post's with no words does, to the letter", same == [True] * 3, json.dumps([same, answer(JUNO, sid), answer(JUNO, nsid)])[:600])
    asked = [f"/p/{pid}", f"/p/{pid}/draw-backs", f"/s/{sid}", f"/api/skribls/{sid}", f"/api/skribls/{sid}?for=edit", "/api/skribls?limit=50", "/api/skribls?sort=hot", "/api/skribls/meta?ids=" + sid,
             "/", "/home/more", "/gallery", "/social/", "/@mira", "/@mira/gallery", "/@mira/more", "/skribl-gallery", "/feed", "/explore?q=heron", "/explore", "/activity", "/bloobtoob", f"/p/{pid}/again", f"/p/{pid}/edit",
             f"/s/{sid}/paper.json", f"/s/{sid}/card.png", f"/b/{sid}", "/studio", "/reports", "/you", "/you/watching", "/you/passkeys", "/library"]
    said = []
    for who, name in ((JUNO, "a friend"), (ADA, "an admin"), (NOBODY, "nobody")):
        for path in asked:
            r = who.get(path, follow_redirects=True)
            t = r.get_data()
            if HERON.encode() in t or b"asked the heron" in t.lower() or b'"for": "me"' in t or b'"for":"me"' in t:
                said.append([name, path, r.status_code])
    reached = [JUNO.get(p, follow_redirects=True).status_code for p in asked[:12]]
    check("...and nothing else they can ask for has a word of them, or says there are any: the post, its replay, its link, every list, its search and an admin's own pages", not said and reached.count(200) >= 9, json.dumps([said, reached]))
    with app.test_request_context("/"):
        seam = [skribl.read_bloob(sid, viewer_id=v) for v in (None, juno[1], ada[1])], skribl.read_bloob(sid, viewer_id=mira[1])["text"], skribl.describe_posts([sid], viewer_id=juno[1])[sid]
    check("...nor does what a host is handed", seam[0] == [None] * 3 and seam[1] == TEXT and HERON not in json.dumps(seam[2], default=str), json.dumps(seam[0]))
    r = NOBODY.post("/api/skribls", pad(bloob=bloob(who="me")))
    check("just for somebody who is not signed in is refused, since nobody could ever read them again: whoever has them goes on having them", r.status_code == 400 and "signed in" in r.get_json()["error"], json.dumps(r.get_json()))
    # A word for whom they are that this code does not know (a later one's) opens nothing.
    with app.app_context():
        db.session.execute(sa.text("update skribl_post_bloobs set who = 'friends' where post_id = (select id from skribl_posts where public_id = :s)"), {"s": sid})
        db.session.commit()
        left = [r for r in bloobs.said_for_all([i for (i,) in db.session.execute(sa.text("select id from skribl_posts where public_id = :s"), {"s": sid})])]
    check("for somebody this code has not heard of, they are its maker's still", [words_of(w, sid)[0] for w in (JUNO, ADA, NOBODY, MIRA)] == [404, 404, 404, 200] and left == [], json.dumps(left))
    # A private drawing's words, for everybody who may see it: its maker.
    r = MIRA.post("/api/skribls", pad(visibility="private", bloob=bloob()))
    check("words that go with a private drawing go where it goes", words_of(MIRA, r.get_json()["id"])[0] == 200 and words_of(JUNO, r.get_json()["id"])[0] == 404 and words_of(NOBODY, r.get_json()["id"])[0] == 404)


@part(3)
def _():
    before = OWN.connect().execute("select count(*) from skribl_posts").fetchone()[0], len(rows())
    long, say = "x" * 5001, []
    for name, b in (("too long", bloob(long)), ("too long, counted as a browser counts", bloob("\U0001f642" * 2501)), ("no words but a number", bloob(5)), ("a string", "words"), ("a list", [1]), ("no text", {"look": {}}),
                    ("for friends", bloob(who="friends")), ("for true", bloob(**{"for": True})), ("for nobody said", bloob(**{"for": None}))):
        a, z = MIRA.post("/posts", {"words": "x", "payload": pad(bloob=b)}), MIRA.post("/api/skribls", pad(bloob=b))
        say.append([name, a.status_code, z.status_code, (z.get_json() or {}).get("error"), (a.get_json() or {}).get("message")])
    check("too long, no words at all, or for somebody unheard of: refused at both doors, in the same words, and no post is made of it", all(s[1] == s[2] == 400 and s[3] and s[3] == s[4] for s in say)
          and say[0][3] == "A Bloob holds 5,000 letters \u2014 this one is 5,001." and "5,002" in say[1][3] and (OWN.connect().execute("select count(*) from skribl_posts").fetchone()[0], len(rows())) == before, json.dumps(say))
    full = MIRA.share({"words": "x", "payload": pad(bloob={"text": "y" * 5000})})
    check("a full paper of 5,000 letters is taken, and one with nothing but its words", full[2].get("bloob") == "all" and words_of(NOBODY, full[1])[1] == {"v": 1, "text": "y" * 5000}, json.dumps(full[2]))
    blank = [MIRA.share({"words": "x", "payload": pad(bloob=b)})[2] for b in (None, bloob(""), bloob(" \n\t "))]
    check("none, or nothing but space, is a post with no words", all(b.get("ok") and "bloob" not in b for b in blank), json.dumps(blank))
    odd = MIRA.share({"words": "x", "payload": pad(bloob=bloob("a\x00b\x1bc\ud83d d\u2028e\tf\n\U0001f642", **{"as": None}))})
    check("what no database keeps and no screen shows (a paste's control characters, half of a character) is one plain character where it stood, so every line begins where it did",
          odd[2].get("bloob") == "all" and words_of(NOBODY, odd[1])[1]["text"] == "a b c\ufffd d\u2028e\tf\n\U0001f642", json.dumps([odd[2], words_of(NOBODY, odd[1])]))

    def but(**way):
        w = copy.deepcopy(AS)
        w.update(way)
        return w
    line = lambda **m: [dict(copy.deepcopy(AS["lines"][0]), **m)] + copy.deepcopy(AS["lines"][1:])  # noqa: E731
    bad = {"a string": "x", "no page": but(page=None), "a page of words": but(page=["a", "b"]), "a page too big": but(page=[300, 90000]), "no capital": but(cap=0), "a capital of NaN": but(cap="NaN"), "no pace": but(pace=0),
           "a colour that is more": but(pens=[["#1f1b2e;background:url(x)", 4, 0], AS["pens"][1]]), "a pen too many": but(pens=[["#1f1b2e", 4, 0]] * 2001), "no pens": but(pens=[]),
           "a letter with a word in it": but(letters=[[["x", 0, 0, 0, 0]], PEN]), "a letter cut short": but(letters=[[[0, 1, 2, 3]], PEN]), "a pen not there": but(letters=[[[7, 0, 0, 0, 100]], PEN]), "true for a number": but(letters=[[[0, True, 0, 0, 100]], PEN]),
           "a line past the end": but(lines=line(at=[0, 400])[:1]), "a line backwards": but(lines=line(at=[22, 0])), "lines out of order": but(lines=list(reversed(copy.deepcopy(AS["lines"])))), "a letter not there": but(lines=line(put=[9, 0, 0], over=[0])), "a letter and a half": but(lines=line(put=[0, 0, 0, 1], over=[0])),
           "before it began": but(lines=line(put=[0, 0, -5], over=[0])), "an outline too few": but(lines=line(over=[0])), "words it does not say": but(lines=line(type=[["shouting", 0, 10]])), "no lines": but(lines=[]), "too many letters": but(letters=[PEN] * 2001),
           "a letter that goes on for ever": but(letters=[[[0, 0, 0, 0, 100, 9_000_000, 0, 5, 0]], PEN]), "one that goes a little way for ever": but(letters=[[[0] + [900, 0, 5, 0] * 2000], PEN]),
           "a letter of ten thousand points, a thousand times": but(letters=[[[0] + [0, 0, 0, 0] * 9000], PEN], lines=line(put=[0, 0, 0] * 1000, over=[0] * 1000)),
           "too heavy": but(letters=[[[0] + [1234, -1234, 1234, 1000, -1234, 1234, 1234, 1000] * 4500 for _ in range(3)] for _ in range(4)])}
    left = {}
    for name, way in bad.items():
        _p, s, a = MIRA.share({"words": "x", "payload": pad(bloob=bloob(**{"as": way}))})
        got = words_of(NOBODY, s)[1] or {}
        if a.get("bloob") != "all" or got.get("text") != TEXT or "as" in got:
            left[name] = [a, got.get("text") == TEXT, "as" in got]
    check(f"how they were written, unsound ({len(bad)} ways: a colour with more after it, a word it does not say, a letter that is not there), is left out, and the post and its words stay", not left, json.dumps(left)[:700])
    many = but(pens=[["#1f1b2e", 4 + i / 100, 0] for i in range(300)])      # (Blooby's own letters ask for 121 on a poem: no style is too many)
    _p, s, a = MIRA.share({"words": "x", "payload": pad(bloob=bloob(**{"as": many}))})
    check("...and a style whose lines are each a width of their own (Blooby's letters: 121 pens in a poem) is kept as it was written", (words_of(NOBODY, s)[1] or {}).get("as") == many, json.dumps(a))
    more = bloob(**{"as": dict(copy.deepcopy(AS), script="<b>", lines=[dict(copy.deepcopy(AS["lines"][0]), onclick="x")] + copy.deepcopy(AS["lines"][1:]))}, extra="kept?")
    more["look"].update(style="comic", size=99, ink="red", script="<b>")
    _p, s, a = MIRA.share({"words": "x", "payload": pad(bloob=more)})
    w = words_of(MIRA, s)[1]
    check("...and nothing rides along with it: what is kept is built anew from what is known", w == {"v": 1, "text": TEXT, "as": AS, "look": {k: v for k, v in LOOK.items() if k not in ("style", "size")}, "for": "all", "front": "skribl"}, json.dumps(w)[:600])


def edit(who, pid, body):
    r = who.post(f"/p/{pid}/edit", body)
    return sid_of(pid), r.get_json(silent=True) or {}


@part(4)
def _():
    pid, sid, a = MIRA.share({"words": "First", "payload": pad(bloob=bloob())})
    s2, e = edit(MIRA, pid, {"payload": pad(bloob=bloob("Other words now"))})
    check("changed with its drawing, the post says the new words and is edited, and its answer that they are kept; the old ones are nowhere", e.get("edited") is True and e.get("bloob") == "all" and s2 != sid and words_of(NOBODY, s2)[1]["text"] == "Other words now" and rows(sid) == [] and HERON not in json.dumps(rows(s2)), json.dumps([e, rows(sid), rows(s2)]))
    r = NOBODY.get(ADDRESS.format(sid))
    check("...the address it had goes on to the newest, and that is not kept either", r.status_code == 302 and r.headers["Location"].endswith(ADDRESS.format(s2)) and r.headers["Cache-Control"] == "no-store", f"{r.status_code} {r.headers.get('Location')}")
    s3, e = edit(MIRA, pid, {"payload": pad()})
    check("a change that says nothing of them, from a page that does not know of any, leaves the post the words it has", s3 != s2 and rows(s3) == [("Other words now", "all")] and rows(s2) == [], json.dumps([rows(s3), rows(s2)]))
    s4, e = edit(MIRA, pid, {"payload": pad(bloob=bloob("Mine again", who="me"))})
    check("from everybody's to just mine: nobody else has them from then on, at the new address or any before it", rows(s4) == [("Mine again", "me")] and [words_of(JUNO, s)[0] for s in (s4, s3)] == [404, 302] and words_of(NOBODY, s4)[0] == 404 and words_of(MIRA, s4)[1]["for"] == "me", json.dumps(rows()))
    s5, e = edit(MIRA, pid, {"payload": pad()})
    check("...and words just mine are still just mine after a change that says nothing of them", rows(s5) == [("Mine again", "me")] and words_of(JUNO, s5)[0] == 404, json.dumps(rows(s5)))
    s6, e = edit(MIRA, pid, {"payload": pad(bloob=None)})
    check("a change that says there are none takes them away", rows(s6) == rows(s5) == [], json.dumps([rows(s6), rows(s5)]))
    s7, e = edit(MIRA, pid, {"payload": pad(bloob=bloob("z" * 5001))})
    check("one that is refused changes nothing", s7 == s6 and e.get("error") == "rejected" and "5,001" in e.get("message", ""), json.dumps(e))
    # A DRAW-BACK KEEPS THE DRAWING IT ANSWERED, whole, and none of its words (the site's two hands, the owner's switch).
    app.config["SKRIBL_SOCIAL_TWO_HANDS"] = "1"
    try:
        for said in (bloob("Taken back, and said better"), "nothing"):
            pid, sid, a = MIRA.share({"words": "Answer me", "payload": pad(bloob=bloob())})
            back = JUNO.share({"words": "Back", "draw_back": pid, "payload": pad(bloob=bloob())})
            s2, e = edit(MIRA, pid, {"payload": pad(**({} if said == "nothing" else {"bloob": said}))})
            there = OWN.connect().execute("select payload_json from skribl_posts where public_id = ?", (sid,)).fetchone()[0]
            check(f"the version a draw-back answered keeps its drawing and none of its words, once its maker has changed it, {'saying new ones' if said != 'nothing' else 'saying nothing of them'}",
                  back[2].get("ok") and rows(back[1]) == [] and "strokes" in str(there) and rows(sid) == [] and words_of(MIRA, s2)[1]["text"] == (TEXT if said == "nothing" else said["text"]), json.dumps([back[2], rows(sid), rows(s2)]))
    finally:
        app.config.pop("SKRIBL_SOCIAL_TWO_HANDS")
    # Skribl's own Edit, with a drawing's own key, for somebody with no account.
    made = NOBODY.post("/api/skribls", pad(bloob=bloob())).get_json()
    r = NOBODY.send("put", f"/api/skribls/{made['id']}", {"payload": pad(), "deleteToken": made["deleteToken"]})
    n = r.get_json()["id"]
    check("Skribl's own Edit, by a drawing's own key, leaves them too where it says nothing of them", r.status_code == 200 and r.get_json().get("bloob") == "all" and rows(n) == [(TEXT, "all")] and rows(made["id"]) == [], json.dumps([r.get_json(), rows(n)]))
    r = NOBODY.send("put", f"/api/skribls/{n}", {"payload": pad(bloob=bloob("Said better")), "deleteToken": made["deleteToken"]})
    check("...and takes new ones", r.status_code == 200 and rows(r.get_json()["id"]) == [("Said better", "all")] and rows(n) == [], json.dumps([r.get_json(), rows(n)]))


@part(5)
def _():
    pid, sid, a = MIRA.share({"words": "To go", "payload": pad(bloob=bloob())})
    edit(MIRA, pid, {"payload": pad(bloob=bloob("Second"))})
    s2, n, told = sid_of(pid), len(rows()), []
    with app.app_context():
        engine = db.engine
    sa.event.listen(engine, "before_cursor_execute", lambda conn, cur, statement, *a: told.append(statement))
    r = MIRA.post(f"/p/{pid}/delete", {})
    check("deleted with its post, every version of it, and by being told to, not by a database that may not be asked to (a file whose links are off)", r.status_code == 200 and rows(s2) == rows(sid) == [] and len(rows()) == n - 1 and words_of(MIRA, s2)[0] == 404
          and any(t.lstrip().upper().startswith("DELETE") and "skribl_post_bloobs" in t for t in told), json.dumps([r.status_code, rows(s2), n, len(rows())]))
    for who in ("all", "me"):
        ZED.share({"words": "Zed's", "payload": pad(bloob=bloob("Zed wrote this, for " + who, who=who))})
    ZED.post("/api/skribls", pad(bloob=bloob("Zed wrote this, and it is in no post")))
    had = [r for r in rows() if r[0].startswith("Zed")]
    with app.test_request_context("/"):
        gone = skribl.delete_author(zed[1])
        db.session.commit()
    check("gone with the account, whoever they were for and wherever they were", len(had) == 3 and not [r for r in rows() if r[0].startswith("Zed")] and gone["skribls"] == 3, json.dumps([had, gone]))
    pid, sid, a = MIRA.share({"words": "Reported", "payload": pad(bloob=bloob())})
    JUNO.post("/report", {"kind": "post", "target": pid, "reason": "other", "note": "The back of it"})
    r = ADA.c.post("/reports/down", data={"kind": "post", "target": pid, security.CSRF_FIELD: ADA.h[security.CSRF_HEADER]}, headers=ADA.h)
    check("taken down by an admin, nobody reads them any more but their maker", r.status_code in (200, 302, 303) and [words_of(w, sid)[0] for w in (JUNO, NOBODY, ADA, MIRA)] == [404, 404, 404, 200], json.dumps([r.status_code, [words_of(w, sid)[0] for w in (JUNO, NOBODY, ADA, MIRA)]]))


@part(6)
def _():
    text = "First line of it\nand a second, <b>not bold</b>\n\nand a last"
    pid, sid, a = MIRA.share({"words": "Look at the back", "payload": pad(bloob=bloob(text, **{"as": None}))})
    mine, msid, _a = MIRA.share({"words": "Nothing to see", "payload": pad(bloob=bloob("A heron nobody else is told of", who="me", **{"as": None}))})
    for p in (pid, mine):
        JUNO.post("/report", {"kind": "post", "target": p, "reason": "other", "note": ""})
    page = ADA.get("/reports").get_data(as_text=True)
    check("whoever answers a report reads every line of them, as words", "On the back of it:" in page and "First line of it" in page and "and a second, &lt;b&gt;not bold&lt;/b&gt;" in page and "and a last" in page, page[page.find("rep-list"):][:900])
    check("...and is told nothing of words just for their maker, whose post was reported for something else", "Nothing to see" in page and "nobody else is told of" not in page and page.count("On the back of it:") == 1)
    check("...and the page is an admin's alone", JUNO.get("/reports").status_code == 404 and MIRA.get("/reports").status_code == 404)
    NOBODY.post(f"/api/skribls/{sid}/report", {"reason": "other"}); NOBODY.post(f"/api/skribls/{msid}/report", {"reason": "other"})
    with app.test_request_context("/"):
        seen = {g["id"]: g["words"] for g in skribl.list_reports()}
    out = io.StringIO()
    real, takedown._load_app = takedown._load_app, lambda spec: app
    try:
        takedown.main(["--reports"], out=out)
    finally:
        takedown._load_app = real
    said = out.getvalue()
    check("Skribl's own queue and its command say them too, inert in a terminal, and never one just for its maker", seen.get(sid) == text and msid in seen and seen[msid] is None and "words : First line of it.and a second" in said and "nobody else is told of" not in said, json.dumps([seen, said[-600:]]))


@part(7)
def _():
    for who in ("all", "me"):
        pid, sid, a = MIRA.share({"words": "Back it goes", "payload": pad(bloob=bloob("Kept through it all, " + who, who=who))})
        again = MIRA.get(f"/p/{pid}/again", headers=MIRA.h).get_json()
        w = (again.get("payload") or {}).get("bloob") or {}
        check(f"posted again, its maker's copy has the words that were for {'everybody' if who == 'all' else 'her alone'}, with the look to open them and whom they were for", w.get("text") == "Kept through it all, " + who and w.get("look") == LOOK and w.get("for") == who, json.dumps(again)[:300])
        r = MIRA.post(f"/p/{pid}/studio", {})
        with app.test_request_context("/"):
            d = skribl.list_drafts(mira[1])
            newest = (d["items"] if isinstance(d, dict) else d)[0]
        kept = MIRA.get(f"/api/drafts/{newest['id']}").get_json()["payload"]
        check(f"back to the Studio, the piece has them ({who}), as a draft keeps words, who they were for and that they are its back, and the post has gone with its own", r.status_code == 200 and kept.get("bloob") == {"v": 1, "text": "Kept through it all, " + who, "look": LOOK, "for": who, "front": "skribl"} and rows(sid) == [] and sid_of(pid) is None, json.dumps([r.status_code, kept.get("bloob")])[:400])
    pid, sid, a = MIRA.share({"words": "None", "payload": pad()})
    MIRA.post(f"/p/{pid}/studio", {})
    with app.test_request_context("/"):
        d = skribl.list_drafts(mira[1])
        newest = (d["items"] if isinstance(d, dict) else d)[0]
    check("...and one with none says nothing of any", "bloob" not in MIRA.get(f"/api/drafts/{newest['id']}").get_json()["payload"])


@part(8)
def _():
    n = len(rows())
    pid, sid, a = MIRA.share({"words": "Say something", "payload": pad()})
    made = [JUNO.post(f"/p/{pid}/comments", {"words": "Drawn", "payload": pad(bloob=bloob())}), JUNO.post("/letters", {"to": "mira", "payload": pad(bloob=bloob())}),
            JUNO.post("/you/face", {"payload": pad(bloob=bloob())}), JUNO.post("/posts", {"words": "Back", "draw_back": pid, "payload": pad(bloob=bloob())})]
    everything = " ".join(str(r[0]) for r in OWN.connect().execute("select payload_json from skribl_posts").fetchall())
    check("a comment's drawing, a letter, a face and a draw-back take no words, handed some or not: none are kept, and none are in what is", [r.status_code for r in made] == [200] * 4 and len(rows()) == n and HERON not in everything, json.dumps([[r.status_code, (r.get_json() or {}).get("error")] for r in made] + [n, len(rows()), HERON in everything]))
    with app.test_request_context("/"):
        plain = skribl.create_post(pad(bloob=bloob()), author_id=mira[1])
        db.session.commit()
    check("...and so does any host's own post that does not say it takes them", plain.bloob is None and rows(plain.public_id) == [])


@part(9)
def _():
    with app.app_context():
        bloobs._ready[db.engine] = False      # (as it is asked once, before the revision has run)
        real = db.session.execute
    try:
        pid, sid, a = MIRA.share({"words": "Before its time", "payload": pad(bloob=bloob())})
        r = MIRA.post("/api/skribls", pad(bloob=bloob(who="me")))
        s2, e = edit(MIRA, pid, {"payload": pad(bloob=bloob())})
        st = [words_of(MIRA, s2)[0], MIRA.get("/reports").status_code, MIRA.post(f"/p/{pid}/delete", {}).status_code]
    finally:
        with app.app_context():
            bloobs._ready.pop(db.engine, None)
    check("on a site whose revision has not run a post is made, changed and deleted as ever, and nothing says its words were kept, so whoever has them goes on having them",
          a.get("ok") is True and "bloob" not in a and r.status_code == 201 and "bloob" not in r.get_json() and e.get("edited") is True and st == [404, 404, 200] and real, json.dumps([a, r.get_json(), e, st])[:500])


bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
