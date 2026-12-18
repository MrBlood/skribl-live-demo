#!/usr/bin/env python3
"""THE PEOPLE LISTS, EVERY PERSON IN REACH, A PAGE AT A TIME (the outside
review's B04, picked by the owner Dec 17). In process with Flask's test client,
people signed in with the site's own cookie and token, on a temp SQLite file:
no server, no browser, a few seconds.

THE BUG. Followers, Following (your own page's sheet) and Liked by (the
sheet of who liked your post) read their newest 200 people and stopped: past
200 the oldest dropped off without a word, though the counts said them all.
Now each list's first page is the same 200, and Load more brings the rest
(follows.py people_page, /social/follows/more; likes.py who_page,
/social/p/<id>/likes/more), by a cursor of the moment and the person's
address that names no internal id, as Letters' pages do.

  1. FOLLOWERS AND FOLLOWING, EVERY PERSON IN REACH: Ana has 205 of each,
     eleven of them followed in the very same moment across the page's
     edge. Her sheet shows the newest 200 of each with Load more, and its
     next page holds the other 5: every one of the 205, newest first, none
     twice and none missed; nobody a block or a takedown hides, on any page.
  2. YOURS ALONE: the next page answers only with the signed-in person's own
     lists, never anybody else's; signed out it says so; a cursor or a list
     that is not ours is a bad request; somebody else's view of Ana's page
     carries none of it.
  3. NOBODY WITH FEWER SEES ANYTHING NEW: 200 exactly, no Load more; one
     more, and Load more brings that one.
  4. LIKED BY, EVERY PERSON IN REACH: Ana's post liked by 205, eleven in the
     same moment across the page's edge: the sheet shows the newest 200 with
     Load more, and its next page the other 5, newest first, none twice and
     none missed.
  5. LIKED BY IS THE MAKER'S ALONE: anybody else is told it is not there,
     signed out is told so, and a cursor that is not ours is a bad request.
  6. A LIKE REDRAWS IT WHOLE: Ana's own like on it answers with the rows and
     their Load more again, so the sheet she reads is never stale.
"""
import hashlib
import hmac
import json
import os
import pathlib
import re
import sys
import tempfile
from datetime import timedelta

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from assertions import make_check  # noqa: E402

os.environ.update({"DATABASE_URL": f"sqlite:///{tempfile.mkdtemp(prefix='skribl-peoplepages-')}/people.db",
                   "SECRET_KEY": "harness-peoplepages-suite", "SKRIBL_SOCIAL": "1",
                   "SKRIBL_RATE_MAX_POSTS": "1000000", "SKRIBL_RATE_MAX_ATTEMPTS": "1000000"})

from app import app, db  # noqa: E402
import social.security as security  # noqa: E402
from social.models import Block, Follow, Like, Person, Post, new_person_id, new_public_id, utcnow  # noqa: E402

for _bucket in list(security.LIMITS):
    security.LIMITS[_bucket] = (10 ** 9, security.LIMITS[_bucket][1])
with app.app_context():
    db.create_all()

results = []
check = make_check(results, with_detail=True)
START = utcnow() - timedelta(days=300)
N = 205          # people in each long list: a page of 200 and 5 more
TIE = range(0, 11)   # these share one moment: the page's edge falls inside them


def person(handle, name, **kw):
    with app.app_context():
        p = Person(public_id=new_person_id(), handle=handle, handle_key=handle, display_name=name,
                   user_handle=os.urandom(32), session_gen=1, age_confirmed_at=utcnow(), **kw)
        db.session.add(p)
        db.session.commit()
        return p.id, p.public_id


def signed_in(public_id):
    sid = "people-" + public_id[-12:]
    with app.test_request_context("/"):
        site = security.site()
        cookie = site.serializer.dumps({"s": sid, "p": public_id, "g": 1})
        token = security._b64(hmac.new(site.key, ("csrf|" + sid).encode(), hashlib.sha256).digest())
    c = app.test_client()
    c.set_cookie(security.COOKIE, cookie)
    return c, {security.CSRF_HEADER: token}


def moment(i):
    """Person i's moment: a minute apart, the newest last, except the TIE
    group, which shares one moment (the oldest eleven, so the first page of
    200 newest ends inside them)."""
    return START + timedelta(minutes=(0 if i in TIE else i))


def ul(html, attr):
    """The inner HTML of the list carrying `attr`, from a page."""
    m = re.search(r"<ul[^>]*" + re.escape(attr) + r"[^>]*>(.*?)</ul>", html, re.S)
    return m.group(1) if m else ""


def handles(html):
    """The people a run of rows links to, in order (each row's way to their page)."""
    return re.findall(r'class="lk-row" href="/social/@([a-z0-9_]+)"', html)


def nxt(html, attr):
    m = re.search(attr + r'="([^"]+)"', html)
    return m.group(1) if m else None


# ------------------------------------------------------------------ the people
ana_id, ana_pid = person("ana", "Ana Ruiz")
mira_id, mira_pid = person("mira", "Mira Lopez")
crowd = [person(f"p{i:03d}", f"Person {i}") for i in range(N)]
kip_id, _ = person("kip", "Kip Blocked")
dot_id, _ = person("dot", "Dot Down", taken_down_at=utcnow())
with app.app_context():
    for i, (pid, _pub) in enumerate(crowd):
        db.session.add(Follow(follower_id=pid, followed_id=ana_id, created_at=moment(i)))
        db.session.add(Follow(follower_id=ana_id, followed_id=pid, created_at=moment(i)))
    # Hidden from Ana either way: a block (its row kept here on purpose, to
    # prove the pages ask), and an account taken down.
    for other in (kip_id, dot_id):
        db.session.add(Follow(follower_id=other, followed_id=ana_id, created_at=START + timedelta(minutes=500)))
        db.session.add(Follow(follower_id=ana_id, followed_id=other, created_at=START + timedelta(minutes=500)))
    db.session.add(Block(blocker_id=ana_id, blocked_id=kip_id))
    db.session.commit()


# The order the lists promise, and always had: newest first, and in one moment
# the newest made first (the follow's or the like's own row, as its index
# keeps them). The crowd follows, is followed and likes in the order it was
# made, a minute apart but for the eleven in one moment: so newest first is
# p204 down to p000, read from how the fixture was made, never from the code.
EXPECT = [f"p{i:03d}" for i in range(N - 1, -1, -1)]
ANA = signed_in(ana_pid)
MIRA = signed_in(mira_pid)

# ------------------------------------------------------------------------ 1
print("\n1 — FOLLOWERS AND FOLLOWING, EVERY PERSON IN REACH")
page = ANA[0].get("/social/@ana").get_data(as_text=True)
for which in ("followers", "following"):
    box = ul(page, f'data-list="{which}"')
    first = handles(box)
    cur = nxt(box, "data-fo-next")
    got = list(first)
    pages = 1
    while cur and pages < 10:
        r = ANA[0].get(f"/social/follows/more?list={which}&before={cur}")
        j = r.get_json(silent=True) or {}
        got += handles(j.get("html") or "")
        cur = j.get("next")
        pages += 1
    check(f"{which.upper()}: Ana's sheet shows the newest 200 of her 205 with Load more under them",
          len(first) == 200 and first == EXPECT[:200] and bool(nxt(box, "data-fo-next")),
          {"first page": len(first), "load more": bool(nxt(box, "data-fo-next")), "in order": first == EXPECT[:200]})
    check(f"...and Load more walks every one of the 205, newest first, none twice and none missed, eleven of them"
          f" in one moment across the page's edge ({which})",
          got == EXPECT and len(set(got)) == N and pages == 2,
          {"walked": len(got), "distinct": len(set(got)), "pages": pages,
           "missed": sorted(set(EXPECT) - set(got))[:5], "twice": len(got) - len(set(got))})
    check(f"...and nobody a block or a takedown hides is on any page ({which})",
          "kip" not in got and "dot" not in got, {"kip": "kip" in got, "dot": "dot" in got})

# ------------------------------------------------------------------------ 2
print("\n2 — YOURS ALONE")
cur = nxt(ul(page, 'data-list="followers"'), "data-fo-next")
r = MIRA[0].get(f"/social/follows/more?list=followers&before={cur}")
j = r.get_json(silent=True) or {}
check("Load more answers only with the signed-in person's own list: Mira, asking with Ana's cursor, gets her own"
      " (nobody), never Ana's",
      r.status_code == 200 and handles(j.get("html") or "") == [] and j.get("next") is None,
      {"status": r.status_code, "people": handles(j.get("html") or "")[:3]})
r = app.test_client().get(f"/social/follows/more?list=followers&before={cur}")
check("...signed out it says so (401), and sends nobody",
      r.status_code == 401 and "p0" not in r.get_data(as_text=True), {"status": r.status_code})
bad = [ANA[0].get("/social/follows/more?list=followers&before=not-a-cursor").status_code,
       ANA[0].get(f"/social/follows/more?list=likes&before={cur}").status_code,
       ANA[0].get(f"/social/follows/more?before={cur}").status_code]
check("...and a cursor or a list that is not ours is a bad request (400)", bad == [400, 400, 400], {"answers": bad})
seen = MIRA[0].get("/social/@ana").get_data(as_text=True)
check("...and somebody else's view of Ana's page carries none of it: no lists, no Load more",
      "data-fo-next" not in seen and 'data-list="followers"' not in seen and not handles(seen),
      {"load more": "data-fo-next" in seen, "lists": 'data-list="followers"' in seen})

# ------------------------------------------------------------------------ 3
print("\n3 — NOBODY WITH FEWER SEES ANYTHING NEW")
with app.app_context():
    for i, (pid, _pub) in enumerate(crowd[:200]):
        db.session.add(Follow(follower_id=pid, followed_id=mira_id, created_at=moment(i)))
    db.session.commit()
mpage = MIRA[0].get("/social/@mira").get_data(as_text=True)
box = ul(mpage, 'data-list="followers"')
check("200 exactly: all 200 and no Load more", len(handles(box)) == 200 and "data-fo-next" not in box,
      {"rows": len(handles(box)), "load more": "data-fo-next" in box})
with app.app_context():
    db.session.add(Follow(follower_id=crowd[200][0], followed_id=mira_id, created_at=START - timedelta(days=1)))
    db.session.commit()
box = ul(MIRA[0].get("/social/@mira").get_data(as_text=True), 'data-list="followers"')
cur = nxt(box, "data-fo-next")
j = (MIRA[0].get(f"/social/follows/more?list=followers&before={cur}").get_json(silent=True) or {}) if cur else {}
check("...one more, and Load more brings that one, and ends",
      len(handles(box)) == 200 and handles(j.get("html") or "") == ["p200"] and j.get("next") is None,
      {"rows": len(handles(box)), "next page": handles(j.get("html") or ""), "ends": j.get("next") is None})

# ------------------------------------------------------------------------ 4
print("\n4 — LIKED BY, EVERY PERSON IN REACH")
with app.app_context():
    post = Post(public_id=new_public_id(), person_id=ana_id, words="A post 205 people liked", created_at=START)
    db.session.add(post)
    db.session.flush()
    for i, (pid, _pub) in enumerate(crowd):
        db.session.add(Like(post_id=post.id, owner_id=ana_id, person_id=pid, created_at=moment(i)))
    db.session.add(Like(post_id=post.id, owner_id=ana_id, person_id=kip_id, created_at=START + timedelta(minutes=500)))
    db.session.commit()
    post_pid = post.public_id
ppage = ANA[0].get(f"/social/p/{post_pid}").get_data(as_text=True)
box = ul(ppage, "data-like-who")
first = handles(box)
cur = nxt(box, "data-like-next")
got, pages = list(first), 1
while cur and pages < 10:
    j = ANA[0].get(f"/social/p/{post_pid}/likes/more?before={cur}").get_json(silent=True) or {}
    got += handles(j.get("html") or "")
    cur = j.get("next")
    pages += 1
check("LIKED BY: Ana's sheet shows the newest 200 of the 205 who liked her post, with Load more under them",
      len(first) == 200 and first == EXPECT[:200] and bool(nxt(box, "data-like-next")),
      {"first page": len(first), "load more": bool(nxt(box, "data-like-next")), "in order": first == EXPECT[:200]})
check("...and Load more walks every one of the 205, newest first, none twice and none missed, eleven in one"
      " moment across the page's edge; nobody a block hides",
      got == EXPECT and len(set(got)) == N and pages == 2 and "kip" not in got,
      {"walked": len(got), "distinct": len(set(got)), "pages": pages, "kip": "kip" in got,
       "missed": sorted(set(EXPECT) - set(got))[:5]})

# ------------------------------------------------------------------------ 5
print("\n5 — LIKED BY IS THE MAKER'S ALONE")
cur = nxt(box, "data-like-next")
answers = [MIRA[0].get(f"/social/p/{post_pid}/likes/more?before={cur}").status_code,
           app.test_client().get(f"/social/p/{post_pid}/likes/more?before={cur}").status_code,
           ANA[0].get(f"/social/p/{post_pid}/likes/more?before=not-a-cursor").status_code,
           ANA[0].get(f"/social/b/{'x' * 20}/likes/more").status_code]
leak = MIRA[0].get(f"/social/p/{post_pid}/likes/more?before={cur}").get_data(as_text=True)
check("anybody else is told it is not there (404), signed out is told so (401), a cursor that is not ours is a bad"
      " request (400), and a drawing that is not there is not there (404); nobody's name is sent",
      answers == [404, 401, 400, 404] and not handles(leak), {"answers": answers})

# ------------------------------------------------------------------------ 6
print("\n6 — A LIKE REDRAWS IT WHOLE")
c, h = ANA
r = c.post(f"/social/p/{post_pid}/like", data=json.dumps({"liked": True}), content_type="application/json",
           headers=dict(h, Origin="http://localhost"))
j = r.get_json(silent=True) or {}
redrawn = j.get("who") or ""
check("Ana's own like on it answers with the rows again and their Load more: the newest 200 (hers among them now),"
      " and the next page's way",
      r.status_code == 200 and len(handles(redrawn)) == 200 and handles(redrawn)[0] == "ana"
      and bool(nxt(redrawn, "data-like-next")),
      {"status": r.status_code, "rows": len(handles(redrawn)), "first": (handles(redrawn) or [None])[0],
       "load more": bool(nxt(redrawn, "data-like-next"))})

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1][:60] for r in bad)))
sys.exit(1 if bad else 0)
