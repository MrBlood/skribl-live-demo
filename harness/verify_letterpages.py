#!/usr/bin/env python3
"""LETTERS, EVERY LETTER IN REACH, A PAGE AT A TIME (an outside review's
deeper pass, Nov 29: BUG-012 and BUG-013; the owner, Dec 6: "measure, then
fix"). In process with Flask's test client, people signed in with the site's
own cookie and token, on a temp SQLite file: no server, no browser.

BUG-012. Letters' rows read the newest 200 letters and only then left out what
is not shown (deleted from your side, taken down, across a block) and what is
inside a written-back sheet, showing up to 100: so letters past that window
dropped out of reach while fewer than 100 rows showed, and past 100 sheets no
row could reach the rest at all.

BUG-013. The two of you read every letter between two people and drew every
one of them on the page, and the envelope's dot, asked on every page, read
every unopened letter to count them.

  1. EVERY SHEET IN REACH: what is not shown never takes a place. Ana's 60
     letters with Mira, then 150 with Theo, the newest 120 with Theo deleted
     from her side, then 40 with Kip, whom she blocks: Letters shows the 90
     she has, no more and none missing.
  2. A WRITTEN-BACK SHEET IS ONE ROW: a letter written back on twice shows
     once, as its newest, and the two inside it take no place either.
  3. A PAGE AT A TIME: past 100 sheets Letters says Load more, and its next
     page holds the rest, none twice and none missed; a letter deleted
     between two pages moves nothing.
  4. THE TWO OF YOU, A PAGE AT A TIME: 20 sheets and Load more; reading a
     page loads about two letters a sheet (its read, one more than it shows,
     and each drawing's own check), never the whole conversation; its pages
     walk every sheet between the two, newest first, none twice and none
     missed.
  5. THE ENVELOPE'S DOT LOADS NO LETTER: it counts in the database, and
     leaves out what is deleted, taken down or across a block, as before.
  6. THE NUDGE AND THE NUMBER (push.py): a new letter is the nudge, and the
     number on the icon counts every letter waiting, the newest read alone.
"""
import hashlib
import hmac
import json
import os
import pathlib
import re
import sys
import tempfile
from contextlib import contextmanager
from datetime import timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402
import owndb  # noqa: E402

# A database of its own, on the engine the job runs on (harness/owndb.py).
OWN = owndb.fresh(os.path.join(tempfile.mkdtemp(prefix="skribl-letterpages-"), "letters.db"))
os.environ.update({"DATABASE_URL": OWN.url,
                   "SECRET_KEY": "harness-letterpages-suite", "SKRIBL_SOCIAL": "1",
                   "SKRIBL_RATE_MAX_POSTS": "1000000", "SKRIBL_RATE_MAX_ATTEMPTS": "1000000"})

import sqlalchemy as sa  # noqa: E402
from app import app, db  # noqa: E402
import social.letters as letters  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Block, Follow, Letter, Person, new_person_id, new_public_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
with app.app_context():
    db.create_all()

results = []
check = make_check(results, with_detail=True)
PAD = {"frames": [{"strokes": [{"x": 40, "y": 40, "t": 0, "p": 0.5}, {"x": 90, "y": 80, "t": 140, "p": 0.5}],
                   "strokeGroups": [2], "background": {"color": "#101418"}}],
       "canvasSize": {"cssWidth": 300, "cssHeight": 200}}
BACK = {"frames": [{"strokes": [{"x": 200, "y": 60, "t": 0, "p": 0.5}, {"x": 240, "y": 150, "t": 120, "p": 0.5}],
                    "strokeGroups": [2], "background": {"color": "#101418"}}],
        "canvasSize": {"cssWidth": 300, "cssHeight": 200}}


def person(handle, name):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name,
                   user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow())
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


def signed_in(public_id):
    sid = "pages-" + public_id[-12:]
    with app.test_request_context("/"):
        site = security.site()
        cookie = site.serializer.dumps({"s": sid, "p": public_id, "g": 1})
        token = security._b64(hmac.new(site.key, ("csrf|" + sid).encode(), hashlib.sha256).digest())
    c = app.test_client()
    c.set_cookie(security.COOKIE, cookie)
    return c, {security.CSRF_HEADER: token}


def follow_both(a, b):
    with app.app_context():
        db.session.add_all([Follow(follower_id=a, followed_id=b), Follow(follower_id=b, followed_id=a)])
        db.session.commit()


def send(frm, body):
    c, h = frm
    r = c.post("/letters", data=json.dumps(body), content_type="application/json", headers=h)
    return (r.get_json(silent=True) or {}).get("letter")


START = utcnow() - timedelta(days=400)
_clock = [0]


def many(frm, to, n):
    """`n` letters from one (id, public id) to the other, a minute apart and
    later than any before, each with a drawing of its own as a letter's is
    (Skribl's create_post, in process: the routes' own work, without the
    request around it): their addresses, oldest first."""
    from skribl import create_post
    rows = []
    with app.test_request_context("/"):
        for _ in range(n):
            _clock[0] += 1
            made = create_post(dict(PAD, visibility=letters.LETTER, title=letters.TITLE), author_id=frm[1])
            rows.append(Letter(public_id=new_public_id(8), sender_id=frm[0], recipient_id=to[0],
                               skribl_id=made.public_id, created_at=START + timedelta(minutes=_clock[0])))
        db.session.add_all(rows)
        db.session.commit()
        return [r.public_id for r in rows]


def mark(public_ids, **cols):
    with app.app_context():
        db.session.execute(sa.update(Letter).where(Letter.public_id.in_(public_ids)).values(**cols))
        db.session.commit()


@contextmanager
def counting():
    """How many letters the ORM loads while the block runs."""
    seen = [0]

    def on_load(target, context):
        seen[0] += 1
    sa.event.listen(Letter, "load", on_load)
    try:
        yield seen
    finally:
        sa.event.remove(Letter, "load", on_load)


ROW = re.compile(r'<a class="act-row lt-row[^"]*" href="[^"#]*#l-([A-Za-z0-9_-]+)"')
SHEET = re.compile(r'<article class="lt-sheet" id="l-([A-Za-z0-9_-]+)"')
NEXT = re.compile(r'data-lt-next="([^"]*)"')


def page(who, url):
    c, _ = who
    r = c.get(url)
    return r.status_code, r.get_data(as_text=True)


def more(who, url):
    c, _ = who
    r = c.get(url)
    j = r.get_json(silent=True) or {}
    return r.status_code, j.get("html") or "", j.get("next")


def walk(who, first_url, more_url, pattern):
    """Every page, first then Load more's, until there is no next: the
    addresses shown in order, how many pages, and the most letters any one
    read loaded."""
    st, html = page(who, first_url)
    got = pattern.findall(html)
    nxt = (NEXT.search(html) or [None, None])[1] or None
    pages, most = 1, 0
    while nxt and pages < 200:
        with counting() as n:
            st2, frag, nxt = more(who, more_url + "?before=" + nxt)
        most = max(most, n[0])
        got += pattern.findall(frag)
        pages += 1
    return got, pages, most


ana_id, ana_pub = person("ana", "Ana Ruiz")
theo_id, theo_pub = person("theo", "Theo Park")
mira_id, mira_pub = person("mira", "Mira Sol")
kip_id, kip_pub = person("kip", "Kip Lane")
for other in (theo_id, mira_id, kip_id):
    follow_both(ana_id, other)
ANA, THEO, MIRA, KIP = signed_in(ana_pub), signed_in(theo_pub), signed_in(mira_pub), signed_in(kip_pub)
A, T, M, K = (ana_id, ana_pub), (theo_id, theo_pub), (mira_id, mira_pub), (kip_id, kip_pub)

# One real letter each way gives the rows below a drawing to share.
seed_mira = send(MIRA, {"to": "ana", "payload": PAD})
seed_theo = send(THEO, {"to": "ana", "payload": PAD})
seed_kip = send(KIP, {"to": "ana", "payload": PAD})
if not (seed_mira and seed_theo and seed_kip):
    print("SETUP FAILED: the site did not send a letter")
    raise SystemExit(1)
mark([seed_mira, seed_theo, seed_kip], created_at=START, opened_at=utcnow(),
     sender_deleted_at=utcnow(), recipient_deleted_at=utcnow())

# ------------------------------------------------------------------------ 1
print("\n1 — EVERY SHEET IN REACH")
with_mira = many(M, A, 30) + many(A, M, 30)
with_theo = many(T, A, 75) + many(A, T, 75)
mark(with_mira + with_theo, opened_at=utcnow())
gone = with_theo[-120:]
mark([x for x in gone if x in with_theo[75:]], sender_deleted_at=utcnow())
mark([x for x in gone if x in with_theo[:75]], recipient_deleted_at=utcnow())
with_kip = many(K, A, 40)
mark(with_kip, opened_at=utcnow())
with app.app_context():
    db.session.add(Block(blocker_id=ana_id, blocked_id=kip_id))
    db.session.commit()
st, html = page(ANA, "/letters")
shown = ROW.findall(html)
want = list(reversed(with_mira + with_theo[:30]))
check("EVERY SHEET IN REACH: Ana's 60 with Mira, then 150 with Theo (the newest 120 deleted from her side), then"
      " 40 from Kip, whom she blocks: Letters shows the 90 she has, newest first, none missing and no Load more",
      st == 200 and shown == want and not NEXT.search(html),
      {"status": st, "shown": len(shown), "want": len(want), "Mira's shown": sum(x in with_mira for x in shown),
       "Theo's shown": sum(x in with_theo for x in shown), "Kip's shown": sum(x in with_kip for x in shown),
       "load more": bool(NEXT.search(html))})

# ------------------------------------------------------------------------ 2
print("\n2 — A WRITTEN-BACK SHEET IS ONE ROW")
first = send(THEO, {"to": "ana", "payload": PAD})
second = send(ANA, {"written_on": first, "payload": BACK})
third = send(THEO, {"written_on": second, "payload": BACK})
st, html = page(ANA, "/letters")
shown = ROW.findall(html)
check("A WRITTEN-BACK SHEET IS ONE ROW: a letter written back on twice shows once, as its newest, first; the two"
      " inside it take no place (91 rows: the 90 and the sheet)",
      bool(first and second and third) and shown[:1] == [third] and first not in shown and second not in shown
      and len(shown) == 91,
      {"sent": [first, second, third], "first rows": shown[:3], "rows": len(shown)})
mark([x for x in (first, third) if x], opened_at=utcnow())   # opened, so the dot below counts only its own

# ------------------------------------------------------------------------ 3
print("\n3 — A PAGE AT A TIME, ON LETTERS")
more_mira = many(M, A, 39)
mark(more_mira, opened_at=utcnow())
st, html = page(ANA, "/letters")
first_page = ROW.findall(html)
nxt = (NEXT.search(html) or [None, None])[1]
gone_between = first_page[50] if len(first_page) > 50 else None   # a page too short reads red below, not a crash
if gone_between:
    mark([gone_between], recipient_deleted_at=utcnow(), sender_deleted_at=utcnow())   # gone between the two pages
st2, frag, nxt2 = more(ANA, "/letters/more?before=" + (nxt or ""))
second_page = ROW.findall(frag)
want_all = [third] + list(reversed(more_mira)) + list(reversed(with_mira + with_theo[:30]))
check("A PAGE AT A TIME: 130 sheets, Letters shows 100 and Load more; its next page holds the other 30, none twice"
      " and none missed, and a letter deleted between the two pages moves nothing",
      st == 200 and len(first_page) == 100 and bool(nxt) and st2 == 200 and nxt2 is None
      and first_page + second_page == want_all and len(set(first_page + second_page)) == 130,
      {"first": len(first_page), "next": bool(nxt), "second": len(second_page), "status": st2,
       "then next": nxt2, "in order": first_page + second_page == want_all})

# ------------------------------------------------------------------------ 4
print("\n4 — THE TWO OF YOU, A PAGE AT A TIME")
long = many(T, A, 100) + many(A, T, 100)
mark(long, opened_at=utcnow())
with counting() as n:
    st, html = page(ANA, "/letters/@theo")
sheets = SHEET.findall(html)
loaded_first = n[0]
got, pages, most = walk(ANA, "/letters/@theo", "/letters/@theo/more", SHEET)
want = [x for x in [third] + list(reversed(long)) + list(reversed(with_theo[:30])) if x != gone_between]
# A page reads one sheet more than it shows, and each drawing's own check
# (readable(), the letter's visibility) reads its letter: about two a sheet.
BOUND = 2 * getattr(letters, "SHEETS", 20) + 1 + 4
check(f"THE TWO OF YOU, A PAGE AT A TIME: with {len(want)} sheets between them, the page shows 20 and Load more,"
      f" and reading it loads at most {BOUND} letters (the page's read and each drawing's own check), never the"
      " whole conversation",
      st == 200 and len(sheets) == 20 and bool(NEXT.search(html)) and loaded_first <= BOUND,
      {"status": st, "sheets": len(sheets), "load more": bool(NEXT.search(html)), "letters loaded": loaded_first})
check("...and its pages walk every sheet between the two, newest first, none twice and none missed, each page's"
      f" read loading at most {BOUND} letters",
      got == want and len(set(got)) == len(want) and most <= BOUND,
      {"walked": len(got), "want": len(want), "pages": pages, "most loaded by a page": most,
       "in order": got == want})

# ------------------------------------------------------------------------ 5
print("\n5 — THE ENVELOPE'S DOT")
waiting = many(T, A, 100)
gone_one, down_one = waiting[-1], waiting[-2]
mark([gone_one], recipient_deleted_at=utcnow())
mark([down_one], taken_down_at=utcnow())
from_kip = many(K, A, 5)
with app.test_request_context("/"):
    with app.app_context():
        ana = db.session.get(Person, ana_id)
        with counting() as n:
            count = letters.dot(ana)
check("THE ENVELOPE'S DOT LOADS NO LETTER: 100 unopened from Theo, one deleted and one taken down, and 5 from Kip"
      " across a block: it says 98, counted in the database",
      count == 98 and n[0] == 0,
      {"dot": count, "letters loaded": n[0]})

# ------------------------------------------------------------------------ 6
print("\n6 — THE NUDGE AND THE NUMBER")
import social.push as push  # noqa: E402
from social.activity import QUIET_KINDS, listing  # noqa: E402
newest = send(THEO, {"to": "ana", "payload": PAD})
with app.test_request_context("/"):
    with app.app_context():
        ana = db.session.get(Person, ana_id)
        listed, _ = listing(ana, push._skribl_blueprint)
        activity = sum(1 for r in listed if r["kind"] not in QUIET_KINDS or r.get("mentioned"))
        with counting() as n:
            got = push.nudges_for(ana, utcnow(), {"letters"})
told = [p for p, sw, _w in got if "letters" in sw]
check("THE NUDGE AND THE NUMBER: a new letter from Theo is the nudge (\"Theo sent you a letter\"), and the number"
      " on the icon counts Activity's and the 99 letters waiting, the newest letter read alone",
      bool(newest) and len(told) == 1 and told[0].get("title") == "Theo sent you a letter"
      and told[0].get("badge") == activity + 99 and n[0] <= 1,
      {"nudges": [(p.get("title"), p.get("badge")) for p, _s, _w in got], "activity": activity,
       "letters loaded": n[0]})

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1][:60] for r in bad)))
sys.exit(1 if bad else 0)
