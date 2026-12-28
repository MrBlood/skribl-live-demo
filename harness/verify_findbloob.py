#!/usr/bin/env python3
"""Search finds what a Bloob says (FUTURE.md 6az, step 5; skribl/bloobs.py search_bloobs and bloob_line, social/gallery.py found_bloobs): the server's part.

In process with Flask's test client, people signed in with the site's own cookie and token, on a database of its own: no browser, no server. How it looks
and what a finger does with it is verify_socialbloobs.py's.

NEVER ONE THAT IS JUST FOR ITS MAKER, EXCEPT TO ITS MAKER is what the first part is for: to anybody else, every address that searches answers for words
that somebody has kept to themselves exactly as it does for words nobody ever wrote.

  1. who is found, by whom: words that go with their drawing by anybody, words just for their maker by her alone, and nothing anywhere that there are any.
  2. every rule Search has for a drawing: nothing taken down, hidden from the Gallery or deleted, nobody a block hides either way, nobody muted; a drawing
     outside a post where it is public, and never one that is link-only or private.
  3. read as somebody remembers them: any case, without the commas, the line ends or the apostrophes; what a search's own signs mean elsewhere means nothing.
  4. the line that was found, and where in the words it stands, counted as a browser counts; long ones, two lines, and what a page would read as more.
  5. changed, taken back and let go: found by what they say now.
  6. the section, See all and Load more: two, then every one once, newest first; a name finds no Bloob; what is said where nothing is found.
  7. the post a row opens: told which letters, for whoever may read them and nobody else.
  8. a host's own search (skribl.search_bloobs), a site without the table, and the same few reads however many are found.

FINDBLOOB_ONLY=<n>[,<m>] runs those rows (calibration).
"""
import hashlib
import hmac
import html
import json
import os
import pathlib
import re
import sys
import tempfile
import urllib.parse

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402
import owndb  # noqa: E402

OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-findbloob-"), "words.db"))
# (With Skribl's token asked for, as blooby.app asks: only then is Skribl told who is signed in.)
os.environ.update({"DATABASE_URL": OWN.url, "SECRET_KEY": "harness-findbloob-suite", "SKRIBL_SOCIAL": "1", "SKRIBL_CSRF_PROTECT": "1",
                   "SKRIBL_RATE_MAX_POSTS": "1000000", "SKRIBL_RATE_MAX_ATTEMPTS": "1000000"})

import sqlalchemy as sa  # noqa: E402
from app import app, db  # noqa: E402
import skribl  # noqa: E402
import skribl.bloobs as bloobs  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Block, Mute, Person, Post, new_person_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
with app.app_context():
    db.create_all()

ONLY = set(filter(None, os.environ.get("FINDBLOOB_ONLY", "").split(",")))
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
            check(f"part {n} came to its end", False, traceback.format_exc()[-900:] or repr(e))
    return run


def bloob(text, who="all"):
    return {"v": 1, "text": text, "look": {"style": "print"}, "for": who}


def pad(**more):
    return {"frames": [{"strokes": [{"x": 40, "y": 40, "t": 0, "p": 0.5, "start": True}, {"x": 90, "y": 80, "t": 140, "p": 0.5}], "strokeGroups": [2], "background": {"color": "#f6f2ea"}}],
            "canvasSize": {"cssWidth": 300, "cssHeight": 200}, "playbackMode": "replay", **more}


class Who:
    """Somebody, signed in or not, and what they are answered."""
    def __init__(self, handle=None, name=None, **kw):
        self.c, self.h, self.id, self.pid = app.test_client(), {}, None, None
        if handle:
            with app.app_context():
                p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name, user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), **kw)
                db.session.add(p)
                db.session.commit()
                self.id, self.pid = p.id, p.public_id
            sid = "finds-" + self.pid[-12:]
            with app.test_request_context("/"):
                site = security.site()
                cookie = site.serializer.dumps({"s": sid, "p": self.pid, "g": 1})
                self.h = {security.CSRF_HEADER: security._b64(hmac.new(site.key, ("csrf|" + sid).encode(), hashlib.sha256).digest())}
            self.c.set_cookie(security.COOKIE, cookie)

    def get(self, path):
        return self.c.get(path)

    def send(self, how, path, body):
        headers = dict(self.h)
        if path.startswith("/api/"):      # (Skribl's own token, from its own cookie)
            if self.c.get_cookie("skribl_csrf") is None:
                self.c.get("/api/skribls?limit=1")
            headers["X-Skribl-CSRF"] = self.c.get_cookie("skribl_csrf").value
        return getattr(self.c, how)(path, data=json.dumps(body), content_type="application/json", headers=headers)

    def share(self, text=None, who="all", words="", **more):
        """A post of theirs, its drawing with `text` on its back: (its address, its drawing's id)."""
        body = {"words": words, "payload": pad(**({"bloob": bloob(text, who)} if text else {})), **more}
        a = self.send("post", "/posts", body).get_json(silent=True) or {}
        assert a.get("ok") and (not text or a.get("bloob") == who), a
        return a["post"], sid_of(a["post"])

    def more(self, q, **kw):
        return self.get("/search/more?" + urllib.parse.urlencode({"q": q, **kw})).get_json()

    def finds(self, q):
        """What Search's section shows them for `q`, and its See all: [(where the row goes, what it is called), ...]."""
        page, asked, every = self.get("/search?" + urllib.parse.urlencode({"q": q})).get_data(as_text=True), self.more(q)["people"], self.more(q, who="bloobs")["html"]
        there = [rows(page), rows(asked), rows(every)[:2]]
        assert there[0] == there[1] == there[2], there
        return rows(every)


ROW = re.compile(r'<a class="fb-go" href="([^"]+)" aria-label="([^"]*)">')


def rows(page):
    return [(html.unescape(a), html.unescape(b)) for a, b in ROW.findall(page)]


def lines(page):
    """Each row's line as it is written on the page: [(before, lit, after), ...]"""
    out = []
    for one in re.findall(r'<span class="fb-line">(.*?)</span>', page, re.S):
        m = re.fullmatch(r"(.*?)(?:<mark>(.*?)</mark>)?((?:(?!<mark>).)*)", one, re.S)
        out.append(tuple(html.unescape(x or "") for x in m.groups()))
    return out


def sid_of(pid):
    row = OWN.connect().execute("select skribl_id from social_posts where public_id = ?", (pid,)).fetchone()
    return row and row[0]


def at(pid):
    """Where a row of a post goes, whatever letters it names."""
    return re.compile(re.escape(f"/p/{pid}?bloob=") + r"\d+-\d+$")


def shows(found, *pids):
    return len(found) == len(pids) and all(at(p).match(f[0]) for p, f in zip(pids, found))


mira, juno, ada, zed = Who("mira", "Mira"), Who("juno", "Juno"), Who("ada", "Ada", is_admin=True), Who("zed", "Zed")
nobody = Who()


@part(1)
def _():
    pid, sid = mira.share("The heron stood\nin the slow water", words="First thing")
    line = f"/p/{pid}?bloob=4-9", "\u201cThe heron stood\u201d, on the back of Mira\u2019s drawing"
    check("words that go with their drawing are found by what they say: by a friend, by an admin, signed out, and by their maker, the same row on the page, as it is typed and in See all",
          all(w.finds("heron") == [line] for w in (juno, ada, nobody, mira)), str([w.finds("heron") for w in (juno, nobody, mira)]))
    page = juno.get("/search?q=heron").get_data(as_text=True)
    check("...the line that was found, those letters lit, and whose drawing it is under it", lines(page) == [("The ", "heron", " stood")] and '<span class="fb-by"><span>Mira</span></span>' in page, str(lines(page)))
    art, _s = mira.share("A bittern in the reeds", art=True, title="Reeds")
    page = juno.get("/search?q=bittern").get_data(as_text=True)
    check("...of art, its title and its artist", rows(page) == [(f"/p/{art}?bloob=2-9", "\u201cA bittern in the reeds\u201d, on the back of Reeds, art by Mira")] and '<span class="fb-by"><i>Reeds</i><span class="fb-mid">·</span><span>Mira</span></span>' in page, str(rows(page)))

    # Just for its maker.
    pid, sid = mira.share("Nobody knows about the cormorant", "me", words="A quiet one")
    hers = mira.finds("cormorant")
    page = mira.get("/search?q=cormorant").get_data(as_text=True)
    check("words just for their maker are found by their maker, and the row says that they are just for her", shows(hers, pid) and hers[0][1].endswith(". Just for you") and re.search(r'<span class="fb-mine">.*?Just for you</span>', page, re.S) is not None, str(hers))

    def answer(w, path, q):
        """What an address says of `q`, with the word itself and what is new in every answer put aside."""
        r = w.get(path.format(q))
        t = r.get_data(as_text=True).replace(q, "WORD").replace(q.capitalize(), "WORD")
        return r.status_code, re.sub(r'nonce="[^"]*"|nonce-[\w+/=-]+|content="[\w=.+/-]{20,}"|value="[\w=.+/-]{20,}"|data-csrf="[^"]*"', "", t)
    asked = ["/search?q={}", "/search/more?q={}", "/search?q={}&who=bloobs", "/search/more?q={}&who=bloobs", "/search?q={}&who=posts", "/search/more?q={}&who=posts", "/search?q={}&who=people",
             "/explore?q={}", "/explore/more?q={}", "/explore/more?q={}&sort=hot", "/explore?q={}&who=bloobs"]
    unlike = [(n, p) for w, n in ((juno, "a friend"), (ada, "an admin"), (nobody, "signed out")) for p in asked if answer(w, p, "cormorant") != answer(w, p, "razorbill")]
    check("...and to a friend, an admin and somebody signed out, every address that searches answers for them, to the letter, as for a word nobody ever wrote", unlike == [], str(unlike))
    reached = [answer(juno, p, "heron")[1] != answer(juno, p, "razorbill")[1] for p in asked[:4]]
    check("...(and the same comparison tells a word somebody did write)", reached == [True] * 4, str(reached))
    said = [w.get("/api/skribls?q=cormorant").get_data(as_text=True) for w in (juno, nobody)] + [w.get("/studio?q=cormorant", ).get_data(as_text=True) for w in (juno,)]
    check("...nor does any other search there is", not any("about the" in s or sid in s for s in said))
    with app.app_context():
        db.session.execute(sa.text("update skribl_post_bloobs set who = 'friends' where post_id = (select id from skribl_posts where public_id = :s)"), {"s": sid})
        db.session.commit()
    check("...and for somebody this code has not heard of, they are its maker's still", shows(mira.finds("cormorant"), pid) and mira.finds("cormorant")[0][1].endswith("Just for you") and [w.finds("cormorant") for w in (juno, ada, nobody)] == [[], [], []])


@part(2)
def _():
    pid, sid = zed.share("a curlew over the marsh")
    see = lambda: [bool(w.finds("curlew")) for w in (juno, nobody, zed)]  # noqa: E731
    check("a drawing's words are found where the drawing would be", see() == [True] * 3)

    def undone(what, change, back, want):
        change()
        got = see()
        back()
        check(what, got == want and see() == [True] * 3, str([got, see()]))

    def write(*stmts):
        with app.app_context():
            for s in stmts:
                db.session.execute(s)
            db.session.commit()
    mute = {"muter_id": juno.id, "muted_id": zed.id}
    undone("...not somebody's you muted", lambda: write(sa.insert(Mute).values(created_at=utcnow(), **mute)), lambda: write(sa.delete(Mute).where(Mute.muter_id == juno.id)), [False, True, True])
    for a, b, say in ((juno, zed, "you blocked"), (zed, juno, "who blocked you")):
        undone(f"...not somebody's {say}", lambda: write(sa.insert(Block).values(blocker_id=a.id, blocked_id=b.id, created_at=utcnow())), lambda: write(sa.delete(Block)), [False, True, True])
    undone("...not a post taken down, to its maker either", lambda: write(sa.update(Post).where(Post.public_id == pid).values(taken_down_at=utcnow())), lambda: write(sa.update(Post).where(Post.public_id == pid).values(taken_down_at=None)), [False] * 3)
    undone("...nor a person's who is", lambda: write(sa.update(Person).where(Person.id == zed.id).values(taken_down_at=utcnow())), lambda: write(sa.update(Person).where(Person.id == zed.id).values(taken_down_at=None)), [False] * 3)
    undone("...nor one its maker hid from the Gallery, as Search finds no drawing that is", lambda: zed.send("post", f"/p/{pid}/gallery", {"gallery": False}), lambda: zed.send("post", f"/p/{pid}/gallery", {"gallery": True}), [False] * 3)
    skribls = lambda vis: write(sa.text(f"update skribl_posts set visibility = '{vis}' where public_id = '{sid}'"))  # noqa: E731
    undone("...nor one whose drawing Skribl withholds", lambda: skribls("withheld"), lambda: skribls("unlisted"), [False, False, False])
    # Outside a post, as anything the Pad shared before posts did.
    made = {}
    for vis in ("public", "unlisted", "private"):
        r = zed.send("post", "/api/skribls", pad(title="Out", visibility=vis, bloob=bloob("a dunlin on the sand " + vis))).get_json()
        made[vis] = r["id"]
    got = [zed.finds("dunlin"), juno.finds("dunlin"), nobody.finds("dunlin")]
    check("a drawing shown outside a post is found by its words where it is public, and opens its own page; one that is link-only or private is in nobody's list", all(len(g) == 1 and g[0][0].startswith(f"/b/{made['public']}?bloob=2-8") for g in got), str(got))
    zed.send("post", f"/p/{pid}/delete", {})
    check("deleted, they are found no more", see() == [False] * 3)


@part(3)
def _():
    pid, sid = mira.share("Under the moss, a door.\nNobody ever knocked.\n\nI don\u2019t knock either \u2014 I sit,\nand the river says \u201cstay\u201d (again).\nCaf\u00e9 100% of us_all \U0001f33f\n\n\n \u2014 (And the end.)")
    other, _s = mira.share("A donut, and doors that knock")
    yes = ["moss", "MOSS", "Under The Moss", "under the moss a door", "a door nobody ever", "door. Nobody", "knocked i dont knock", "don't knock", "don\u2019t knock", "dont", "either I sit", "either -- i sit", "\u201cthe river says\u201d", '"the river says stay again"',
           "says 'stay'", "sit, and the", "  river   says ", "os", "caf\u00e9", "100%", "us_all", "\U0001f33f", "of us_all \U0001f33f", "us_all \U0001f33f and the end"]
    lost = [q for q in yes if not any(at(pid).match(f[0]) for f in juno.finds(q))]
    check(f"found as somebody remembers them ({len(yes)} ways): in any case, part of a word, across a line's end or an empty line, without the commas and dashes, an apostrophe curled, straight or left out, asked for in quotation marks", lost == [], str(lost))
    no = ["moss door", "door knocked", "nobody knocked", "zebra", "mos s", "10%0", "usXall", "\\", "us\\_all", "%", "100%25"]
    got = [q for q in no if any(at(pid).match(f[0]) for f in juno.finds(q))]
    check("...and not by what they do not say, whatever a sign in it means elsewhere (% and _ are letters here)", [g for g in got if g != "%"] == [] and "%" in got, str(got))
    check("...an apostrophe is put aside, never any letter: don't is not donut", not any(at(other).match(f[0]) for f in juno.finds("don't")) and any(at(other).match(f[0]) for f in juno.finds("donut")))
    empty = {q: [juno.finds(q), juno.get("/search?" + urllib.parse.urlencode({"q": q})).status_code] for q in ("?", "...", "\u2019", " - ", "\u201c\u201d")}
    check("nothing but signs asks for nothing, and finds nothing", all(v == [[], 200] for v in empty.values()), str(empty))


@part(4)
def _():
    text = "Under the moss, a door.\nNobody ever knocked.\n\nI don\u2019t knock either;\nI sit, and the river says\nwhat it said to my mother."
    want = {"moss": ("Under the ", "moss", ", a door."), "under": ("", "Under", " the moss, a door."), "door": ("Under the moss, a ", "door", "."), "river says what it": ("I sit, and the ", "river says / what it", " said to my mother."),
            "knocked I dont": ("Nobody ever ", "knocked. / I don\u2019t", " knock either;"), "mother": ("what it said to my ", "mother", ".")}
    got = {q: bloobs.bloob_line(text, q) for q in want}
    check("the line that was found, in its own words, what was asked for apart; found across two, both, with a stroke where the first ended", all((g["before"], g["said"], g["after"]) == want[q] for q, g in got.items()), str(got))
    units = lambda s: len(s.encode("utf-16-le")) // 2  # noqa: E731
    odd = "\U0001f33f\U0001f33f moss\n\ta \U0001f642 stone"
    spans = {q: bloobs.bloob_line(t, q)["at"] for t, q in ((text, "river says what it"), (odd, "moss"), (odd, "stone"))}
    check("...and where it stands in all of them, counted as a browser counts", spans == {"river says what it": [text.index("river"), text.index("what it") + 7], "moss": [5, 9], "stone": [units(odd[:odd.index("stone")]), units(odd)]}, str(spans))
    story = "It was the summer the well went dry and my grandmother, who had never once in her life asked anybody for a thing, walked down the hill in her good shoes and asked the river for a drink, and it gave her one, and she drank it standing up, and never spoke of it again to any of us until the very end."
    got = {q: bloobs.bloob_line(story, q) for q in ("good shoes", "it was the summer", "the very end", "asked")}
    whole = {q: g["before"] + g["said"] + g["after"] for q, g in got.items()}
    check("a story with no lines to break it is shown from a few words before what was found, whole words, and no longer than a result has room for",
          whole["good shoes"].startswith("\u2026") and whole["good shoes"].endswith("\u2026") and all(len(g["before"]) <= 30 and len(whole[q]) <= 162 and whole[q].strip("\u2026") in story for q, g in got.items())
          and got["it was the summer"]["before"] == "" and not whole["the very end"].endswith("\u2026"), str(whole))
    words = set(re.findall(r"\w+", story))
    cut = {q: bloobs.bloob_line(story, q) for q in re.findall(r"\w+", story)}
    check("...from the start of a word to the end of one, wherever it is cut", all(set(re.findall(r"\w+", g["before"] + g["said"] + g["after"])) <= words for g in cut.values()), str([g for g in cut.values() if not set(re.findall(r"\w+", g["before"] + g["said"] + g["after"])) <= words][:2]))
    long = bloobs.bloob_line("x" * 400 + " moss " + "y" * 400, "moss")
    check("...a word longer than all of that is cut, and there is some of it", long["said"] == "moss" and re.fullmatch(r"\u2026x{10,28} ", long["before"]) and re.fullmatch(r" y{60,}\u2026", long["after"])
          and len("".join(bloobs.bloob_line("x" * 900, "xxx")[k] for k in ("before", "said", "after"))) <= 162, str(long))
    check("...and a line is shown without the room round it", [bloobs.bloob_line("one\n   deep moss, low   \nthree", "moss")[k] for k in ("before", "after")] == ["deep ", ", low"])
    none = bloobs.bloob_line("\n\n  Hello there\nyou", "zebra")
    check("what a database found and the words do not have (a letter the two do not hold alike) is their first line, nothing lit", none == {"before": "", "said": "", "after": "Hello there", "at": None}, str(none))
    pid, sid = mira.share("<i>a \"kestrel\" <script>alert(1)</script> & <b>\n</a>")
    page = juno.get("/search?q=kestrel").get_data(as_text=True)
    check("words that a page would read as more are words on it", lines(page) == [('<i>a "', "kestrel", '" <script>alert(1)</script> & <b>')] and "<script>alert(1)" not in page and "<i>a " not in page and shows(rows(page), pid) and "alert(1)" in rows(page)[0][1], str([lines(page), rows(page)]))


def edit(who, pid, **payload):
    return who.send("post", f"/p/{pid}/edit", {"payload": pad(**payload)}).get_json(silent=True) or {}


@part(5)
def _():
    pid, sid = mira.share("a plover at the edge")
    e = edit(mira, pid, bloob=bloob("a godwit at the edge"))
    check("changed, they are found by what they say now and never by what they said", e.get("edited") is True and juno.finds("plover") == [] and shows(juno.finds("godwit"), pid), str(e))
    edit(mira, pid)
    check("...a change that says nothing of them leaves them found", shows(juno.finds("godwit"), pid))
    edit(mira, pid, bloob=bloob("a godwit at the edge", "me"))
    check("...kept to herself after, they are hers alone from then on", juno.finds("godwit") == [] and shows(mira.finds("godwit"), pid))
    edit(mira, pid, bloob=None)
    check("...taken out, they are found by nobody", juno.finds("godwit") == [] and mira.finds("godwit") == [])
    app.config["SKRIBL_SOCIAL_TWO_HANDS"] = "1"      # (a draw-back keeps the drawing it answered, whole)
    try:
        pid, sid = mira.share("a sanderling runs")
        assert (juno.send("post", "/posts", {"words": "Back", "draw_back": pid, "payload": pad()}).get_json() or {}).get("ok")
        edit(mira, pid, bloob=bloob("a turnstone runs"))
        check("...and the version a draw-back keeps is found by nothing", juno.finds("sanderling") == [] and shows(juno.finds("turnstone"), pid))
    finally:
        app.config.pop("SKRIBL_SOCIAL_TWO_HANDS")


@part(6)
def _():
    made = [zed.share(f"lapwing number {i} of the field")[0] for i in range(43)]
    made.reverse()
    page = juno.get("/search?q=lapwing").get_data(as_text=True)
    check("the section shows the newest two, and See all when there are more", shows(rows(page), *made[:2]) and page.count("who=bloobs") == juno.more("lapwing")["people"].count("who=bloobs") == 1 and re.search(r'<h2 class="fp-sec" id="fbBloobs">Bloobs</h2>', page) is not None, str(rows(page)))
    seen, before, pages = [], None, 0
    while pages < 9:
        j = juno.more("lapwing", who="bloobs", **({"before": before} if before else {}))
        seen += [f[0] for f in rows(j["html"])]
        pages, before = pages + 1, j["next"]
        if not before:
            break
    check("See all is every one of them, twenty a page, newest first, none twice and none missed", shows([(s,) for s in seen], *made) and pages == 3, str([len(seen), pages]))
    first = juno.get("/search?q=lapwing&who=bloobs").get_data(as_text=True)
    check("...on a page of its own with its name at the top and its way back", shows(rows(first), *made[:20]) and '<span class="top-title">Bloobs</span>' in first and 'href="/search?q=lapwing" aria-label="Back"' in first)
    bad = [juno.more("lapwing", who="bloobs", before=b) for b in ("x", "h.x", "?" * 300, "'")]
    check("...an address nobody gave ends the list, and never begins it again", all(b["html"].strip() == "" and b["next"] is None for b in bad), str([len(b["html"]) for b in bad]))
    two = [zed.share("a whimbrel, once")[0], zed.share("a whimbrel, twice")[0]][::-1]
    page = juno.get("/search?q=whimbrel").get_data(as_text=True)
    check("two and no more is two, with no See all", shows(rows(page), *two) and "who=bloobs" not in page)
    fen = Who("fenwick", "Fen Wick")
    fen.share("a story of the sea")
    page = juno.get("/search?q=fenwick").get_data(as_text=True)
    check("a name finds what its person drew, as ever, and no Bloob for it: they are found by what they say", rows(page) == [] and page.count('class="gal-tile"') == 1, str([rows(page), page.count('class="gal-tile"')]))
    # What is said where there is nothing.
    none, heads = "No drawings match that.", lambda p: [h for h in re.findall(r'<h2 class="fp-sec"[^>]*>([^<]+)</h2>', p) if h != "Recent"]  # noqa: E731
    hid = lambda p, k: re.search(rf'data-gal-none="{k}"( hidden)?>', p).group(1) is not None  # noqa: E731
    alone, asked = juno.get("/search?q=whimbrel").get_data(as_text=True), juno.more("whimbrel")
    check("found by their words alone, they are the drawings: nothing under them says that there are none, on the page or as it is typed", heads(alone) == ["Bloobs"] and hid(alone, "search-people") and hid(alone, "search") and "Drawings" not in heads(asked["people"]) and asked["html"].strip() == "", str(heads(alone)))
    zed.send("post", "/posts", {"words": "Whimbrel weather"})
    alone = juno.get("/search?q=whimbrel").get_data(as_text=True)
    check("...nor beside a post of words that says it too", heads(alone) == ["Posts", "Bloobs"] and hid(alone, "search-people") and hid(alone, "search"), str(heads(alone)))
    both = zed.share("a whimbrel at last", art=True, title="Whimbrel")[0]
    page = juno.get("/search?q=whimbrel").get_data(as_text=True)
    check("...with a drawing found by its title too, both parts are named, and one that says it in both is in both", heads(page) == ["Posts", "Bloobs", "Drawings"] and shows(rows(page), both, two[0]) and f'data-post="{both}"' in page and "Drawings" in heads(juno.more("whimbrel")["people"]), str(heads(page)))
    page = juno.get("/search?q=razorbill").get_data(as_text=True)
    check("...and with nothing at all the page says so, as before", heads(page) == [] and not hid(page, "search") and none in page and hid(page, "search-people"))
    page = juno.get("/search?q=razorbill&who=bloobs").get_data(as_text=True)
    check("...See all of nothing in words of its own", "No Bloob says that. Try fewer words." in page and not hid(page, "bloobs"))
    page, gal = juno.get("/explore?q=lapwing").get_data(as_text=True), juno.get("/explore/more?q=lapwing").get_json()
    check("the Gallery's own box is as it was: it is a wall of pictures, and finds them by name", rows(page) == [] and rows(gal["people"]) == [] and "Bloobs" not in page + gal["people"])


@part(7)
def _():
    pid, sid = mira.share("a wren in the wall")
    kept, _s = mira.share("a wren in my pocket", "me")
    plain, _s = mira.share(words="No words behind it")
    TABS = re.compile(r'data-skribl-two="[^"]*"(?: data-at="([^"]*)")?')
    told = lambda w, path: (lambda m: m and (m.group(1) or ""))(TABS.search(w.get(path).get_data(as_text=True)))  # noqa: E731
    row = juno.finds("wren in the")[0][0]
    check("the post a row opens is told which letters were found", row == f"/p/{pid}?bloob=2-13" and told(juno, row) == "2-13" and told(nobody, row) == "2-13", str([row, told(juno, row)]))
    check("...a post opened as any other is told none", told(juno, f"/p/{pid}") == "")
    odd = {q: told(juno, f"/p/{pid}?bloob=" + urllib.parse.quote(q)) for q in ("", "x", "2-13x", "2", "-", "2-", '2-13" onclick="x', "<b>", "123456-1", "2-13\n", "\u0662-\u0663")}
    check("...and nothing that is not two numbers is ever on the page", set(odd.values()) == {""}, str(odd))
    check("whoever may not read them is shown a post with nothing on its back, whatever the address asks for", told(juno, f"/p/{kept}?bloob=2-6") is None and told(nobody, f"/p/{kept}?bloob=2-6") is None and told(mira, f"/p/{kept}?bloob=2-6") == "2-6" and told(juno, f"/p/{plain}?bloob=2-6") is None)
    r = zed.send("post", "/api/skribls", pad(title="Out", visibility="public", bloob=bloob("a wren outside"))).get_json()
    check("...a drawing outside a post opens on its words too", told(juno, f"/b/{r['id']}?bloob=2-6") == "2-6")


@part(8)
def _():
    ids = {vis: mira.send("post", "/api/skribls", pad(title=vis, visibility=vis, bloob=bloob("the ouzel " + vis))).get_json()["id"] for vis in ("public", "unlisted", "private")}
    ids["me"] = mira.send("post", "/api/skribls", pad(title="me", visibility="public", bloob=bloob("the ouzel, mine", "me"))).get_json()["id"]

    def said(q="ouzel", **kw):
        with app.test_request_context("/"):
            t = skribl.search_bloobs(q, **kw)
            return {r.skribl_id: (r.text, r.just_me) for r in skribl.session().execute(sa.select(t.c.skribl_id, t.c.text, t.c.just_me)).all()}
    check("a host's own search: the public ones, whole, to anybody; none that only its link opens, that is private or that is just for its maker", said() == said(viewer_id=juno.pid) == {ids["public"]: ("the ouzel public", False)}, str(said()))
    check("...its maker's own, every one, and which are just hers", {k: v[1] for k, v in said(viewer_id=mira.pid).items()} == {ids["public"]: False, ids["unlisted"]: False, ids["private"]: False, ids["me"]: True}, str(said(viewer_id=mira.pid)))
    check("...and for a host that joins them to posts of its own, the ones only a link opens; still never a private one, or one just for its maker", set(said(link_only=True)) == set(said(link_only=True, viewer_id=juno.pid)) == {ids["public"], ids["unlisted"]}, str(said(link_only=True)))
    check("...nothing asked finds nothing", said("") == said(None, viewer_id=mira.pid) == said(" ,. ", viewer_id=mira.pid) == {})
    check("they are names a host may lean on, said in skribl.__all__", {"search_bloobs", "bloob_line"} <= set(skribl.__all__) and "NEVER ONE THAT IS JUST FOR ITS MAKER, EXCEPT TO ITS MAKER" in skribl.search_bloobs.__doc__ and "link_only" in skribl.search_bloobs.__doc__)
    ready, bloobs.bloobs_ready = bloobs.bloobs_ready, lambda: False
    try:
        got = said(viewer_id=mira.pid), juno.get("/search?q=ouzel").status_code, juno.more("ouzel")["people"].count("fb-row"), juno.more("ouzel", who="bloobs")["html"].strip()
    finally:
        bloobs.bloobs_ready = ready
    check("where the words' table is not there yet, Search is Search, and finds none", got == ({}, 200, 0, ""), str(got))
    # The same few reads, however many are found.
    for i in range(20):
        zed.share(f"a siskin, the {i}th")
    zed.share("a redpoll, one of them")
    n = []

    def heard(*_a):
        n.append(1)
    with app.app_context():
        engine = db.engine
    counts = {}
    for q in ("redpoll", "siskin"):
        juno.more(q, who="bloobs")
        sa.event.listen(engine, "before_cursor_execute", heard)
        n.clear()
        got = len(rows(juno.more(q, who="bloobs")["html"]))
        counts[got] = len(n)
        sa.event.remove(engine, "before_cursor_execute", heard)
    check("twenty found are as many reads of the database as one", set(counts) == {1, 20} and counts[1] == counts[20], str(counts))


bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed" + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad or not results else 0)
