"""The four host seams from the outside review, exercised end to end.

Findings #3, #4, #7 and #8 were all one shape of bug: the package DOCUMENTED an
extension point that the code did not actually have, or shipped a demo value as
if it were a product behaviour. Each is now a real seam, and this suite is what
stops them from becoming documentation again.

  #3  set_feed_filter      — the feed filtered on the visibility COLUMN and
                             never consulted the host's visibility policy, so a
                             post the policy denied still disclosed its title,
                             caption, author and public id through the listing.
  #4  csrf=False           — `current_user_id` without a CSRF verifier used to
                             log a warning. It now refuses, with csrf=False as
                             the explicit declaration for token-authenticated
                             hosts. (The refusal itself is asserted in
                             verify_txcontract.py; what is proved HERE is that
                             the declaration produces a working application.)
  #7  set_visibility_values— the model has no DB CHECK constraint so a host can
                             add "draft" or "moderated" without a migration, and
                             the docs said so, while the create endpoint rejected
                             every one of them.
  #8  set_author_resolver  — the API answered {"username": "demo-user"} for every
                             author in every deployment, beside the real id.

WHAT #3 DOES AND DOES NOT FIX, stated here because a suite that leaves this
implicit is how the next reader over-reads it. Skribl cannot guess a host's
authorization SQL, so the fix is a seam the host installs, not an automatic
one. Without a feed filter the feed still lists every PUBLIC post — which is
its documented behaviour and correct for the ordinary case, where a host policy
restricts private and unlisted posts that the feed already excludes. A host
whose policy can deny a PUBLIC post (a block list, a moderation queue) must
install the filter, and this suite proves the filter works and pages correctly
when it does. The assertions below say so in both directions on purpose.

In-process throwaway apps over one temp SQLite file, in the style of
verify_privacy.py. No server, no browser.
"""
import json
import os
import re
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("SECRET_KEY", "harness-hostseams")

from flask import Flask                                    # noqa: E402
from flask_sqlalchemy import SQLAlchemy                    # noqa: E402
import sqlalchemy as sa                                    # noqa: E402
import skribl                                              # noqa: E402
import skribl.models                                       # noqa: E402
from skribl.models import SkriblPost                       # noqa: E402
from assertions import make_check

results = []


check = make_check(results)


DB_URL = f"sqlite:///{tempfile.mkdtemp()}/hostseams.db"


def host_app(viewer, **seams):
    """A pretend host. Every one of these authenticates with a closure, not a
    cookie, so csrf=False is the honest declaration — which is finding #4's
    opt-out being used for real rather than merely being asserted to exist."""
    a = Flask(f"host-{viewer}-{len(seams)}")
    a.config["SQLALCHEMY_DATABASE_URI"] = DB_URL
    a.config["SECRET_KEY"] = "harness-hostseams"
    d = SQLAlchemy()
    d.init_app(a)
    skribl.init_skribl(a, session=lambda: d.session,
                       current_user_id=(lambda: viewer), csrf=False, **seams)
    skribl.models.attach_to_metadata(d.metadata)

    @a.after_request
    def _commit(resp):
        if resp.status_code < 500:
            d.session.commit()
        return resp

    return a, d


def body(title, visibility="public"):
    return {"title": title, "visibility": visibility,
            "strokes": [], "strokeGroups": []}


_boot, _bootdb = host_app(1)
with _boot.app_context():
    _bootdb.create_all()


print("\n#4 — csrf=False produces a WORKING app, not merely a quiet one")
# The refusal is asserted in verify_txcontract. The risk with a fail-closed
# change is the opposite one: an opt-out that silences the error and then
# breaks something. Every app in this suite is built through it, so if the
# declaration were inert the whole file would fail — but assert it directly
# rather than leave it as a side effect.
app_a, db_a = host_app(7)
c_a = app_a.test_client()
r = c_a.post("/api/skribls", json=body("declared-csrf-off"))
check("a csrf=False host can post", r.status_code == 201,
      f"{r.status_code} {r.get_data(as_text=True)[:100]}")
_pid = r.get_json()["id"]
with app_a.app_context():
    _owner = db_a.session.execute(
        sa.text("select user_id from skribl_posts where public_id = :p"),
        {"p": _pid}).first()[0]
# IDS ARE TEXT SINCE v279, so these compare "7" and not 7. The column was
# Integer while docs/INTEGRATION.md advertised "your user id", which locked out
# every host whose identities are UUIDs, ULIDs or an OAuth subject. The change
# is visible in the API too: `author.id` is now a JSON STRING. That is the
# honest shape for an opaque identifier, and it is called out here because a
# host comparing author.id to its own numeric id has to compare as text now.
check("…and its current_user_id still decides authorship", str(_owner) == "7",
      f"user_id={_owner}")
check("no CSRF token is issued when the host declined one",
      app_a.blueprints["skribl"].skribl_csrf is None,
      "csrf=False records a decision; it does not install a no-op validator")


print("\nSKRIBL'S OWN ANSWERS UNDER A HOST carry its baseline, and the host's own are the host's (Dec 24)")
# The blueprint's own hook (skribl/security.py _security_headers): a host is not
# the standalone app, whose every answer the app's own hook covers
# (verify_csp), so under a host this is all that says them. With the rule that
# no page of Skribl's uses the camera, the microphone or where the person is.
app_h, _db_h = host_app(7)


@app_h.route("/the-hosts-own")
def _the_hosts_own():
    return "a page of the host's"


c_h = app_h.test_client()
_mine, _theirs = c_h.get("/api/skribls"), c_h.get("/the-hosts-own")
BASELINE = {"X-Content-Type-Options": "nosniff", "Referrer-Policy": "strict-origin-when-cross-origin",
            "Permissions-Policy": "camera=(), microphone=(), geolocation=()"}
check("under a host, an answer of Skribl's own says nosniff, its referrer policy, and that the page uses no camera,"
      " no microphone and not where you are; a page of the host's own is given none of the three",
      _mine.status_code == 200 and _theirs.status_code == 200
      and all(_mine.headers.get(k) == v for k, v in BASELINE.items()) and not any(k in _theirs.headers for k in BASELINE),
      json.dumps({"Skribl's": {k: _mine.headers.get(k) for k in BASELINE}, "the host's": {k: _theirs.headers.get(k) for k in BASELINE}}))


print("\n#8 — the author block says what Skribl knows, and nothing it doesn't")
r = c_a.get(f"/api/skribls/{_pid}")
author = r.get_json()["author"]
check("the default author block carries the real id", author.get("id") == "7",
      json.dumps(author))
check("AND NO INVENTED USERNAME", "username" not in author,
      "'demo-user' was returned for every author in every deployment")

app_b, _ = host_app(7, author_resolver=lambda uid: {
    "username": f"user{uid}", "displayName": "Real Person", "avatar": None})
author = app_b.test_client().get(f"/api/skribls/{_pid}").get_json()["author"]
check("a host resolver's fields appear", author.get("username") == "user7"
      and author.get("displayName") == "Real Person", json.dumps(author))
check("…alongside the id, not instead of it", author.get("id") == "7")

app_c, _ = host_app(7, author_resolver=lambda uid: {"id": 999, "username": "x"})
author = app_c.test_client().get(f"/api/skribls/{_pid}").get_json()["author"]
check("a resolver CANNOT overwrite the id",
      author.get("id") == "7" and author.get("username") == "x",
      f"{json.dumps(author)} — the id is what the host's own policy was handed")

app_d, _ = host_app(7, author_resolver=lambda uid: None)
author = app_d.test_client().get(f"/api/skribls/{_pid}").get_json()["author"]
check("a resolver returning nothing degrades to the default, not a 500",
      author == {"id": "7"}, json.dumps(author))

# ---- #8b: the LISTING carries the author too (v308) -------------------------
# The gallery renders from GET /api/skribls and never fetches a payload until
# somebody presses play, so a grid of tiles had a user_id and no way to turn it
# into a name -- the author block existed on the single-post GET alone. The
# owner's ask ("there needs to be a place on the card where it says who created
# the skribl with their avatar") is a LISTING feature.
_calls = []


def _counting_resolver(uid):
    _calls.append(uid)
    return {"username": f"user{uid}", "display_name": "Real Person",
            "avatar_url": "https://example.test/a.png", "verified": True}


app_l, db_l = host_app(7, author_resolver=_counting_resolver)
c_l = app_l.test_client()
# Three more posts by the same author, so the memo below has something to
# collapse. Four rows, one distinct user_id.
for _i in range(3):
    assert c_l.post("/api/skribls", json=body(f"listed-{_i}")).status_code == 201
_listing = c_l.get("/api/skribls?limit=50").get_json()["items"]
_mine = [i for i in _listing if i.get("user_id") == "7"]
check("every listed post of a described author carries an author block",
      len(_mine) >= 4 and all(i.get("author", {}).get("username") == "user7"
                              for i in _mine),
      f"{len(_mine)} rows, authors "
      f"{[i.get('author', {}).get('username') for i in _mine][:6]}")
check("...with the fields a card draws: name, handle, avatar, the tick",
      all({"display_name", "username", "avatar_url", "verified"}
          <= set(i["author"]) for i in _mine),
      json.dumps(_mine[0].get("author")) if _mine else "no rows")
check("...and the id stays authoritative there as well",
      all(i["author"].get("id") == "7" for i in _mine),
      json.dumps(_mine[0].get("author")) if _mine else "no rows")
# ONE CALL PER DISTINCT AUTHOR, NOT ONE PER ROW. The resolver is the HOST'S
# function and a host's natural implementation is a SELECT, so a page of fifty
# tiles by one author would issue fifty queries for one row. Asserted by
# counting calls, which is the only way to see it: the response is identical
# either way, which is exactly why this would have shipped unnoticed.
_distinct = len(set(_calls))
check("the resolver is called once per DISTINCT author, not once per row",
      len(_calls) == _distinct and _distinct >= 1,
      f"{len(_calls)} calls for {_distinct} distinct id(s) over "
      f"{len(_mine)} rows — a per-row resolver is a query per tile")

# AN ANONYMOUS POST GETS NO AUTHOR KEY AT ALL. Not {"id": null}: the client
# renders an absent author as nothing, and "nobody is named" is the honest
# answer for a post made with no host signed in -- which is every post the
# standalone demo has ever taken.
app_anon, _ = host_app(None, author_resolver=_counting_resolver)
c_anon = app_anon.test_client()
assert c_anon.post("/api/skribls", json=body("no-author-at-all")).status_code == 201
_anon_rows = [i for i in c_anon.get("/api/skribls?limit=50").get_json()["items"]
              if i.get("user_id") is None]
check("an anonymous post carries NO author key, rather than an empty one",
      len(_anon_rows) >= 1 and all("author" not in i for i in _anon_rows),
      f"{len(_anon_rows)} anonymous rows; first = "
      f"{json.dumps(_anon_rows[0])[:160] if _anon_rows else 'none'}")
# The seam is app-local like the visibility policy. Two Skribl apps in one
# process must not share author naming — that is the bug set_visibility_policy
# was reshaped to avoid, and a new global would reintroduce it.
author = c_a.get(f"/api/skribls/{_pid}").get_json()["author"]
check("AND IT IS APP-LOCAL — the first app is unaffected", "username" not in author,
      json.dumps(author))


print("\n#6ah — set_source_resolver: where each skribl was posted, said by the host")
# "From a post" on a page of skribls (FUTURE 6ah, the owner's pick A for the
# Skribls section): Skribl knows a public id and nothing of the host's posts,
# so the host says, through a resolver handed the PAGE'S ids at once.
_src_calls = []


def _posts_of(ids):
    _src_calls.append(list(ids))
    out = {}
    for _n, _i in enumerate(ids):
        out[_i] = ["/posts/%d" % _n, "https://site.example/p/%d" % _n, "javascript:alert(1)",
                   "//elsewhere.example/x", "/\\elsewhere.example", " /posts/ x", 42, None][_n % 8]
    return out


app_s, _ = host_app(7, source_resolver=_posts_of)
c_s = app_s.test_client()
for _i in range(8):
    assert c_s.post("/api/skribls", json=body(f"sourced-{_i}")).status_code == 201
_src_calls.clear()
_page = c_s.get("/api/skribls?limit=50").get_json()["items"]
_sent = {i["id"]: i.get("source") for i in _page}
check("ONE CALL FOR THE PAGE, with every id on it, not a call per tile",
      len(_src_calls) == 1 and sorted(_src_calls[0]) == sorted(_sent),
      f"{len(_src_calls)} call(s) for {len(_sent)} tiles")
_given = _posts_of(list(_src_calls[0])) if _src_calls else {}
_kept = {i: u for i, u in _given.items() if _sent.get(i)}
check("a path on the site and an http(s) address are passed on as `source`",
      all(_sent[i] == {"url": _given[i]} for i in _kept)
      and {u.split("/")[0] for u in _kept.values()} >= {"", "https:"}, json.dumps(_kept))
check("...and a script, another site's //, a backslash path, a space, a number or nothing are not",
      all(_sent[i] is None for i, u in _given.items()
          if not (isinstance(u, str) and (u.startswith("/posts/") and " " not in u or u.startswith("https://")))),
      json.dumps({i: _given[i] for i in _given if _sent.get(i) is None}))
_one = next(iter(_kept), None)
_single = c_s.get(f"/api/skribls/{_one}").get_json() if _one else {}
check("a skribl read on its own says where it was posted, as the listing does",
      bool(_one) and _single.get("source") == {"url": _given[_one]}, json.dumps(_single.get("source")))
# Before any other app installs one: a resolver kept for every app would be
# the last one installed, and this asks the first app with that one live.
check("AND IT IS APP-LOCAL: an app without the seam carries no `source`",
      all("source" not in i for i in c_a.get("/api/skribls?limit=50").get_json()["items"])
      and "source" not in c_a.get(f"/api/skribls/{_one}").get_json())
app_s2, _ = host_app(7, source_resolver=lambda ids: ["/posts/1"])
try:
    _r2 = app_s2.test_client().get("/api/skribls?limit=50")
    _ok2, _why2 = (_r2.status_code == 200 and all("source" not in i for i in _r2.get_json()["items"]),
                   str(_r2.status_code))
except Exception as _exc:                       # a host's bug must not take the listing down
    _ok2, _why2 = False, f"{type(_exc).__name__}: {_exc}"
check("a resolver that answers with something other than a mapping says nothing, not a 500", _ok2, _why2)


print("\n#7 — a host can add a visibility state without a migration")
r = c_a.post("/api/skribls", json=body("a draft", visibility="draft"))
check("an unextended app still rejects an unknown visibility",
      r.status_code == 400, str(r.status_code))

app_e, db_e = host_app(7, visibility_values=("draft", "moderated"))
c_e = app_e.test_client()
r = c_e.post("/api/skribls", json=body("a draft", visibility="draft"))
check("an app that registered 'draft' accepts it", r.status_code == 201,
      f"{r.status_code} {r.get_data(as_text=True)[:100]}")
draft_id = r.get_json()["id"] if r.status_code == 201 else None
with app_e.app_context():
    stored = db_e.session.execute(
        sa.text("select visibility from skribl_posts where public_id = :p"),
        {"p": draft_id}).first()
check("…and stores the string it was given, not a coerced default",
      stored and stored[0] == "draft", str(stored))
for built_in in SkriblPost.VISIBILITIES:
    r = c_e.post("/api/skribls", json=body(f"still-{built_in}", visibility=built_in))
    check(f"registering extras does not displace the built-in '{built_in}'",
          r.status_code == 201, str(r.status_code))
r = c_e.post("/api/skribls", json=body("nope", visibility="wharrgarbl"))
check("and a state nobody registered is still refused", r.status_code == 400,
      "widening the set is not the same as removing the check")
check("the extras are app-local too",
      c_a.post("/api/skribls", json=body("d2", visibility="draft")).status_code == 400)
# The column is String(16). A longer value accepted here would surface as a
# database error on somebody's first post instead of at the misconfigured line.
for _bad, _why in ((("x" * 17,), "17 characters against a String(16) column"),
                   (("",), "an empty visibility string")):
    try:
        skribl.models.set_visibility_values(_bad, app=app_e)
        check(f"refused at configuration time: {_why}", False, "it was accepted")
    except ValueError as exc:
        check(f"refused at configuration time: {_why}", True, str(exc)[:90])
check("exactly 16 characters is allowed — the guard is the column, not a taste",
      skribl.models.set_visibility_values(("x" * 16,), app=app_e) is None)
skribl.models.set_visibility_values(("draft", "moderated"), app=app_e)
# The documented consequence, asserted rather than left to the reader: the
# built-in feed lists "public" only, so a custom state is invisible to it
# unless the host also installs a feed filter.
feed = c_e.get("/api/skribls").get_json()
check("a custom state does NOT appear in the built-in feed",
      all(item["id"] != draft_id for item in feed["items"]),
      "documented: the feed lists public posts; a custom state needs a filter")

# A STATE THE HOST HOLDS (set_visibility_values' `held`; the Skribl site's
# drawn letters, Nov 26): made by the host's own code alone. Skribl's own
# posting API refuses it, and an author can neither set a post into it nor
# take one out of it; create_post in the host's code and an operator can.
try:
    skribl.models.set_visibility_values(("draft",), app=app_e, held=("letter",))
    check("refused at configuration time: a held state that is not among the values", False, "it was accepted")
except ValueError as exc:
    check("refused at configuration time: a held state that is not among the values", True, str(exc)[:90])
skribl.models.set_visibility_values(("draft", "letter"), app=app_e, held=("letter",))
with app_e.test_request_context():
    _held = skribl.visibility_held()
check("skribl.visibility_held() says which states the app holds, and it is a documented name",
      _held == ("letter",) and "visibility_held" in skribl.__all__, str(_held))
r = c_e.post("/api/skribls", json=body("held", visibility="letter"))
check("Skribl's own posting API refuses a held state, as one nobody taught it",
      r.status_code == 400 and r.get_json().get("error") == "Unknown visibility.", str(r.status_code))
with app_e.test_request_context():
    _made = skribl.create_post(dict(body("by the host"), visibility="letter"), author_id="7")
    db_e.session.commit()
    _pub = skribl.create_post(body("a public one"), author_id="7")
    db_e.session.commit()
r_out = c_e.patch(f"/api/skribls/{_made.public_id}", json={"visibility": "public"})
r_in = c_e.patch(f"/api/skribls/{_pub.public_id}", json={"visibility": "letter"})
r_draft = c_e.patch(f"/api/skribls/{_pub.public_id}", json={"visibility": "draft"})
with app_e.app_context():
    _vis = dict(db_e.session.execute(sa.text("select public_id, visibility from skribl_posts where public_id in (:a, :b)"),
                                     {"a": _made.public_id, "b": _pub.public_id}).all())
check("the host's create_post makes one; its author can neither take it out (PATCH to public) nor put a post"
      " into it, while a state not held still changes",
      r_out.status_code == 400 and r_in.status_code == 400 and r_draft.status_code == 200
      and _vis == {_made.public_id: "letter", _pub.public_id: "draft"}, f"{r_out.status_code} {r_in.status_code} {r_draft.status_code} {_vis}")
with app_e.test_request_context():
    _op = skribl.set_post_visibility(_made.public_id, "withheld", require_author=False)
    db_e.session.commit()
check("an operator still can (require_author=False)", _op == "withheld", str(_op))
skribl.models.set_visibility_values(("draft", "moderated"), app=app_e)


print("\n#3 — the feed can finally be filtered in SQL by the host")
app_pub, db_pub = host_app(11)
c_pub = app_pub.test_client()
ids = []
for n in range(6):
    ids.append(c_pub.post("/api/skribls", json=body(f"public-{n}")).get_json()["id"])
listed = [i["id"] for i in c_pub.get("/api/skribls").get_json()["items"]]
check("with no filter installed, the feed lists every public post",
      set(ids) <= set(listed), f"{len(listed)} listed")
# A note, not a check. The assertion above it does the work; asserting `True`
# after it added a number to the count and proved nothing.
print("    …which is the honest starting point: this is a SEAM, not an "
      "automatic fix — a host whose policy can deny a PUBLIC post must "
      "install the filter")

# A host that hides posts by a blocked author. This is exactly the case the
# visibility COLUMN cannot express and the visibility policy could not reach.
BLOCKED = 11


def hide_blocked(q, viewer):
    return q.filter(SkriblPost.user_id != BLOCKED)


app_f, _ = host_app(12, feed_filter=hide_blocked)
c_f = app_f.test_client()
after = c_f.get("/api/skribls").get_json()
check("the installed filter removes those rows from the listing",
      all(i["id"] not in ids for i in after["items"]),
      f"{len(after['items'])} rows survive")
check("…and it removed the TITLES too, not just the payloads",
      not any(i["title"].startswith("public-") for i in after["items"]),
      "the disclosure was the listing metadata, not the drawing")

# The reason the seam is SQL and not a post-fetch drop. Page through with a
# filter that hides most rows: a correct implementation returns full pages and
# a cursor that points at a row the viewer actually saw.
mixed = []
app_g, _ = host_app(13)
c_g = app_g.test_client()
for n in range(8):
    mixed.append(c_g.post("/api/skribls", json=body(f"visible-{n}")).get_json()["id"])

app_h, _ = host_app(14, feed_filter=hide_blocked)
c_h = app_h.test_client()
page1 = c_h.get("/api/skribls?limit=3").get_json()
check("a filtered feed still returns FULL pages", len(page1["items"]) == 3,
      f"{len(page1['items'])} rows — a post-fetch drop returns short ones")
check("…and a cursor", bool(page1.get("next_cursor")), str(page1.get("next_cursor"))[:40])
seen = [i["id"] for i in page1["items"]]
cursor, guard = page1.get("next_cursor"), 0
while cursor and guard < 10:
    pg = c_h.get(f"/api/skribls?limit=3&cursor={cursor}").get_json()
    seen += [i["id"] for i in pg["items"]]
    cursor, guard = pg.get("next_cursor"), guard + 1
check("paging reaches every visible post exactly once",
      sorted(seen) == sorted(set(seen)) and set(mixed) <= set(seen),
      f"{len(seen)} rows over {guard + 1} pages, {len(set(seen))} distinct")
check("and never a hidden one", not any(i in ids for i in seen),
      "a filter that leaks on page 2 is not a filter")

# The mutation check for this section: without the filter, the same client
# would see the hidden rows. If it would not, nothing above tested the seam.
check("MUTATION — an app WITHOUT the filter does see those same rows",
      any(i["id"] in ids for i in c_g.get("/api/skribls?limit=50").get_json()["items"]),
      "otherwise the rows were absent for some other reason")

# A POLICY WITHOUT A MATCHING FILTER LEAKS NOTHING (the PRE-331 review's 3).
# The filter is how a host keeps the listing in step, in SQL; a host that
# installed only a policy listed the titles, ids and authors of posts the
# policy refuses. Under a policy each row is asked visible_to too, and a
# page that loses rows is filled from the rows after them, so pages stay
# full; a cursor names its row's time and id, so it is only ever taken
# from a row the viewer was shown. New and Hot both, a few rows a page,
# so the six refused posts fall across a page.
import base64 as _b64                                             # noqa: E402
app_p, db_p = host_app(16)
skribl.set_visibility_policy(lambda post, v: False if post.user_id == str(BLOCKED) else None, app=app_p)
try:
    with app_p.app_context():
        hidden_rows = {str(r.id) for r in db_p.session.query(SkriblPost).filter(SkriblPost.public_id.in_(ids))}
    c_p = app_p.test_client()

    def _walk(client, sort, size):
        pg = client.get(f"/api/skribls?limit={size}{sort}").get_json()
        pages, cursors = [[i["id"] for i in pg["items"]]], []
        while pg.get("next_cursor") and len(pages) < 60:
            cursors.append(pg["next_cursor"])
            pg = client.get(f"/api/skribls?limit={size}{sort}&cursor={pg['next_cursor']}").get_json()
            pages.append([i["id"] for i in pg["items"]])
        return pages, cursors
    for _sort in ("", "&sort=hot"):
        # Every post the policy allows: what an app with no policy lists, less
        # the refused. Read from the listing itself so it counts what this
        # database holds, whatever the sections above posted.
        allowed = [i for i in sum(_walk(c_g, _sort, 50)[0], []) if i not in ids]
        pages, cursors = _walk(c_p, _sort, 3)
        seen_p = sum(pages, [])
        named = {_b64.urlsafe_b64decode(c + "=" * (-len(c) % 4)).decode().rpartition("|")[2] for c in cursors}
        _name = "Hot" if _sort else "New"
        check(f"{_name}: a policy with no matching feed filter keeps the posts it refuses off every page, and lists every other post once, in order",
              seen_p == allowed and len(allowed) > len(mixed),
              f"{len(seen_p)} listed over {len(pages)} pages of {len(allowed)} allowed; refused ones listed: {sum(i in ids for i in seen_p)}")
        check(f"{_name}: ...its pages are full, and no cursor names a row it did not show",
              all(len(x) == 3 for x in pages[:-1]) and not (named & hidden_rows),
              f"page sizes {[len(x) for x in pages]}; cursors naming a refused row: {len(named & hidden_rows)}")
finally:
    skribl.set_visibility_policy(None, app=app_p)

# Raising is deliberately not caught: a broken feed filter must fail loudly
# rather than fall back to listing everything.
def explodes(q, viewer):
    raise RuntimeError("host filter is broken")


app_i, _ = host_app(15, feed_filter=explodes)
# The 500 below is the assertion, so its traceback is expected output rather
# than a problem — silence it so a real error in this suite stays visible.
import logging  # noqa: E402
app_i.logger.setLevel(logging.CRITICAL)
try:
    resp = app_i.test_client().get("/api/skribls")
    check("a raising filter does NOT fall back to an unfiltered feed",
          resp.status_code >= 500, f"HTTP {resp.status_code}")
except RuntimeError:
    check("a raising filter does NOT fall back to an unfiltered feed", True,
          "it propagated")
try:
    skribl.models.set_feed_filter("not callable", app=app_i)
    check("a non-callable filter is refused at configuration time", False)
except TypeError as exc:
    check("a non-callable filter is refused at configuration time", True, str(exc))

# WHICH LISTING IT IS (after v330, for a host's mute: the Skribl site's). A
# filter that names `author` is told the one author a listing is narrowed to
# (a profile's, ?user_id=), and None for everybody's (the gallery); one
# written for two arguments is called as before (every app above is one).
_told = []


def quiets(q, viewer, author=None):
    _told.append(author)
    return q.filter(SkriblPost.user_id != str(BLOCKED)) if author is None else q


app_m, _ = host_app(18, feed_filter=quiets)
c_m = app_m.test_client()
_everybody = [i["id"] for i in c_m.get("/api/skribls?limit=100").get_json()["items"]]
_told_all = list(_told)
_told.clear()
_theirs = [i["id"] for i in c_m.get(f"/api/skribls?limit=100&visibility=public&user_id={BLOCKED}").get_json()["items"]]
check("a filter that names `author` is told the one author a listing is narrowed to: None for everybody's (the"
      " gallery), that author for theirs (a profile's), so a host leaves somebody out of the first and keeps them"
      " on the second (a mute)",
      _told_all == [None] and _told == [str(BLOCKED)] and not set(ids) & set(_everybody) and set(ids) <= set(_theirs),
      f"told {_told_all} then {_told}; theirs in everybody's {len(set(ids) & set(_everybody))}, on their own"
      f" {len(set(ids) & set(_theirs))} of {len(ids)}")


print("\nEXT-P1-13 — the help drawer describes the ownership model in force")
# The "Your Skribls" tip (named "Your Skribl Library" since v314) described the browser-held model unconditionally:
# "everything you have posted from this browser", Delete working "because this
# browser holds the key", the list "saved in this browser only" and removed by
# clearing site data. Every clause is false once a host signs somebody in --
# the posts belong to the ACCOUNT, they are listed by author, they survive
# clearing site data, and there is no key to keep safe. Copy that confidently
# describes the wrong ownership model is a trust problem: it tells people their
# work is more fragile than it is, or less.
#
# ASSERTED ON BOTH SURFACES AND BOTH MODES. A shared include rendered under two
# identities is two instances until each has been driven -- Pad and Flip both
# include this drawer, and a fix that reached one template's copy of the
# condition would look green on a census that only visited the other.
_KEY_CLAIM = "this browser holds the key"
_ACCOUNT_CLAIM = "belong to your account"

def _whole(client, r, **kw):
    """What a page says, How it works' pages with it: it asks for those once it is up (skribl/helppages.py)."""
    import re
    html = r.get_data(as_text=True)
    m = re.search(r'helppages: "([^"]+)"', html)
    return html + (client.get(m.group(1), **kw).get_data(as_text=True) if m else "")


for _route, _surface in (("/skribl-pad", "Pad"), ("/flip", "Flip")):
    _anon_c, _in_c = host_app(None)[0].test_client(), host_app(7)[0].test_client()
    _anon_html = _whole(_anon_c, _anon_c.get(_route))
    _in_html = _whole(_in_c, _in_c.get(_route))

    # Keyed on the tip's own PILL, not the words: since v314 the name
    # ("Your Skribl Library") is also the menu row's text a few lines away.
    _PILL = '<span class="help-pill">Your Skribl Library</span>'
    check(f"the probe is real: {_surface} renders the Your Skribl Library tip at all",
          _PILL in _anon_html and _PILL in _in_html,
          "without the tip present, every assertion below passes vacuously")
    check(f"{_surface}, anonymous: the browser-held model is still described",
          _KEY_CLAIM in _anon_html and _ACCOUNT_CLAIM not in _anon_html,
          "standalone is exactly where that copy is true, and it must not "
          "have been traded away for the signed-in case")
    check(f"{_surface}, signed in: the account model is described instead",
          _ACCOUNT_CLAIM in _in_html and _KEY_CLAIM not in _in_html,
          "the key sentence surviving here is the defect: there is no browser "
          "key, and clearing site data does not remove an account's posts")

# ---------------------------------------------------------------------------
# THE DEMO'S STAND-IN IDENTITY (v308)
#
# Skribl has no user table, so this repo's demo has always posted anonymously
# and its gallery cards have no author to draw. SKRIBL_DEMO_IDENTITY makes the
# demo behave the way skribls.net will -- one signed-in user, described through
# the same set_author_resolver hook -- which is the only way to LOOK at the
# feature here. It is also a deploy-time switch on a live service, and this
# tree has already lost an afternoon to a deploy that failed on startup, so
# both paths through it are exercised rather than reasoned about.
print("\nTHE DEMO IDENTITY — off by default, fails closed, and names its own switch")
import importlib                                                    # noqa: E402
_appmod = importlib.import_module("app")
_saved = {k: os.environ.get(k) for k in
          ("SKRIBL_DEMO_IDENTITY", "SKRIBL_DEMO_IDENTITY_NAME",
           "SKRIBL_DEMO_IDENTITY_AVATAR", "SKRIBL_DEMO_IDENTITY_URL",
           "SKRIBL_DEMO_IDENTITY_VERIFIED", "SKRIBL_CSRF_PROTECT", "SKRIBL_DEMO_LOGIN_KEY",
           "DATABASE_URL", "SECRET_KEY", "SKRIBL_ALLOW_EPHEMERAL_SECRET")}


def _env(**kw):
    for k, v in kw.items():
        if v is None:
            os.environ.pop(k, None)
        else:
            os.environ[k] = v


try:
    _env(DATABASE_URL=DB_URL, SECRET_KEY="harness-demo-identity",
         SKRIBL_ALLOW_EPHEMERAL_SECRET="1")

    # OFF BY DEFAULT. Unset, nothing in that block runs and the demo is
    # exactly as anonymous as it was -- which matters because the live demo
    # is running without it right now.
    _env(SKRIBL_DEMO_IDENTITY=None, SKRIBL_CSRF_PROTECT=None)
    _off = _appmod.create_app()
    check("with no SKRIBL_DEMO_IDENTITY the demo stays anonymous",
          _off.blueprints["skribl"].skribl_current_user_id() is None,
          "an identity nobody asked for would put a name on every new post")

    # FAILS CLOSED, AND SAYS WHICH SWITCH. init_skribl refuses an id without
    # CSRF (a cookie identity with no CSRF lets any page post as the user);
    # its message cannot know about this env var, so the demo raises first in
    # its own words. A deploy that fails is fine; one that fails unreadably
    # costs an afternoon.
    _env(SKRIBL_DEMO_IDENTITY="bigballbaron", SKRIBL_CSRF_PROTECT=None)
    _msg = ""
    try:
        _appmod.create_app()
    except RuntimeError as e:
        _msg = str(e)
    check("an identity without CSRF is refused, naming SKRIBL_CSRF_PROTECT",
          "SKRIBL_CSRF_PROTECT" in _msg,
          f"raised {_msg[:140]!r} — an operator reads this in a deploy log")

    # WITHOUT A LOGIN KEY, NOBODY IS SIGNED IN (v317, security review). The
    # handle used to be EVERY visitor's identity: a stranger could delete the
    # owner's posts and read their drafts. Unkeyed, the demo fails SAFE --
    # boots, anonymous -- rather than refusing to boot a live service.
    _env(SKRIBL_DEMO_IDENTITY="bigballbaron", SKRIBL_CSRF_PROTECT="1", SKRIBL_DEMO_LOGIN_KEY=None)
    _nokey = _appmod.create_app()
    with _nokey.test_request_context("/"):
        _who = _nokey.blueprints["skribl"].skribl_current_user_id()
    check("an identity with no login key signs NOBODY in (it boots, anonymous)", _who is None, repr(_who))

    # AND ON, ONLY THE BROWSER THAT PRESENTED THE KEY IS THE USER.
    _KEY = "harness-demo-login-key-0123456789"
    _env(SKRIBL_DEMO_IDENTITY="bigballbaron", SKRIBL_CSRF_PROTECT="1",
         SKRIBL_DEMO_LOGIN_KEY=_KEY,
         SKRIBL_DEMO_IDENTITY_NAME="Mr. B",
         SKRIBL_DEMO_IDENTITY_AVATAR="https://media.example.test/skull.png",
         SKRIBL_DEMO_IDENTITY_URL="https://example.test/u/bigballbaron",
         SKRIBL_DEMO_IDENTITY_VERIFIED="1")
    _on = _appmod.create_app()
    # Over https: the session cookie is Secure, and a test client over http
    # would neither send it back nor show whether the flag is set.
    class _Https:
        def __init__(self, c): self.c = c
        def get(self, url): return self.c.get(url, base_url="https://localhost")
        def post(self, url, **kw): return self.c.post(url, base_url="https://localhost", **kw)
    _stranger = _Https(_on.test_client())
    _owner = _Https(_on.test_client())
    with _on.test_request_context("/"):
        from flask import url_for as _u
        _drafts_url = _u("skribl.list_saved_drafts")
        _pad_url = _u("skribl.skribl_editor")
    check("a stranger is not the owner: their drafts list is refused",
          _stranger.get(_drafts_url).status_code == 401, _drafts_url)
    # THE KEY IS POSTED FROM A FORM, NEVER READ FROM THE ADDRESS (the
    # PRE-331 review's 5; the owner, Nov 3: "all yes"). /demo-login?key=
    # put it in history, proxy logs and referrers; an old bookmark now
    # lands on the page and signs nobody in.
    _page = _stranger.get("/demo-login?key=" + _KEY)
    check("a key in the address signs nobody in: an old bookmark shows the sign-in page",
          _page.status_code == 200 and b'name="key"' in _page.data and b'method="post"' in _page.data
          and _stranger.get(_drafts_url).status_code == 401, f"{_page.status_code}")
    # A TEXT CONTROL UNDER 16px MAKES iOS MAGNIFY THE PAGE (WORKING-AGREEMENTS).
    # This page is not in verify_a11y's census (it exists only with a demo
    # identity), so its one field is read here, from the rule that sizes it.
    import re as _re
    _sized = _re.search(r"input\{[^}]*font-size:(\d+(?:\.\d+)?)px", _page.data.decode())
    check("the key field is at least 16px, so iPhone does not magnify the page",
          bool(_sized) and float(_sized.group(1)) >= 16, _sized.group(0)[-24:] if _sized else "no size")
    _wrong = _stranger.post("/demo-login", data={"key": "wrong-key-wrong-key"})
    check("a wrong key is refused on the page (403), kindly, and signs nobody in",
          _wrong.status_code == 403 and "didn\u2019t match".encode() in _wrong.data
          and _stranger.get(_drafts_url).status_code == 401, f"{_wrong.status_code}")
    _login = _owner.post("/demo-login", data={"key": _KEY})
    check("the right key, posted, signs THAT browser in (and only it), and the address it lands on carries no key",
          _login.status_code == 303 and _KEY not in (_login.headers.get("Location") or "")
          and _owner.get(_drafts_url).status_code == 200
          and _stranger.get(_drafts_url).status_code == 401, f"login {_login.status_code} -> {_login.headers.get('Location')}")
    _signed_page = _owner.get("/demo-login")
    check("...and the page says who is signed in, with Sign out as a button that posts",
          b"signed in as Mr. B" in _signed_page.data and b'action="/demo-logout"' in _signed_page.data
          and b'<form method="post" action="/demo-logout">' in _signed_page.data, "")
    _ck = _login.headers.get("Set-Cookie", "")
    check("...with a cookie scripts cannot read, other sites cannot send, and plain http never carries",
          "HttpOnly" in _ck and "SameSite=Lax" in _ck and "Secure" in _ck, _ck[-120:])
    with _owner.c.session_transaction(base_url="https://localhost") as _st:
        _mark = _st.get("skribl_demo")
    from flask import session as _sess
    with _on.test_request_context("/"):
        _sess["skribl_demo"] = _mark
        _signed = _on.blueprints["skribl"].skribl_current_user_id()
    check("with it set, the signed-in browser is one user",
          _signed == "bigballbaron", "this id is what goes on a new post's user_id")
    # THE COOKIE CARRIES A MARK OF THE KEY, NOT THE NAME (third review). A
    # cookie saying only the handle outlived the key: rotating a leaked key
    # signed nobody out. Both halves are pinned -- a session holding the bare
    # handle (what every pre-fix cookie held) is nobody, and the SAME cookie
    # presented to an app with a rotated key and the same SECRET_KEY is nobody.
    with _on.test_request_context("/"):
        _sess["skribl_demo"] = "bigballbaron"
        _bare = _on.blueprints["skribl"].skribl_current_user_id()
    check("a session holding just the handle signs nobody in",
          _bare is None and _mark and _mark != "bigballbaron", repr(_bare))
    _env(SKRIBL_DEMO_LOGIN_KEY=_KEY + "-rotated")
    _rot = _appmod.create_app()
    _env(SKRIBL_DEMO_LOGIN_KEY=_KEY)
    with _rot.test_request_context("/"):
        _sess["skribl_demo"] = _mark
        _after = _rot.blueprints["skribl"].skribl_current_user_id()
    check("rotating SKRIBL_DEMO_LOGIN_KEY signs out every browser the old key signed in",
          _after is None, repr(_after))
    # THE BINDING, THROUGH THE WIRING THE DEMO ACTUALLY RUNS (third review).
    # verify_csrf drives the signed triple with a binder it installs itself;
    # this is init_skribl's own `_binder(current_user_id)`. Without it every
    # token is bound to nobody, and one minted for a signed-out page passes
    # for the signed-in owner.
    def _csrf_of(client):
        client.c.get(_pad_url, base_url="https://localhost")
        ck = client.c.get_cookie("skribl_csrf", domain="localhost")
        return ck.value if ck else ""

    # Sent from a client with NO cookie jar, carrying exactly the owner's
    # session and the token under test: a jar would add its own skribl_csrf
    # beside the one in the header, and the check would measure the jar.
    _bare_client = _on.test_client(use_cookies=False)

    def _draft_with(client, tok, addr="198.51.100.20"):
        sess = client.c.get_cookie("session", domain="localhost")
        return _bare_client.post(_drafts_url, base_url="https://localhost", json={"kind": "pad", "payload": {}},
                                 headers={"X-Skribl-CSRF": tok,
                                          "Cookie": f"session={sess.value}; skribl_csrf={tok}"},
                                 environ_base={"REMOTE_ADDR": addr}).status_code
    _anon_tok = _csrf_of(_Https(_on.test_client()))
    _own_tok = _csrf_of(_owner)
    _borrowed = _draft_with(_owner, _anon_tok)
    _own = _draft_with(_owner, _own_tok)
    check("a CSRF token minted for a signed-out page is refused for the signed-in owner (init_skribl binds it)",
          _anon_tok and _borrowed == 403 and _own not in (403, 401), f"borrowed {_borrowed}, own {_own}, anon token {bool(_anon_tok)}")
    # FORGED REQUESTS SPEND NOTHING (third review). The attempts charge came
    # before the CSRF check, so another site's auto-submitting forms could
    # use up the owner's hourly budget and lock them out of saving.
    _on.config["SKRIBL_RATE_MAX_ATTEMPTS"] = 3
    _forged = [_draft_with(_owner, "forged", addr="198.51.100.21") for _ in range(4)]
    _after_forged = _draft_with(_owner, _own_tok, addr="198.51.100.21")
    _on.config.pop("SKRIBL_RATE_MAX_ATTEMPTS", None)
    check("forged writes are refused before they are charged: the owner's budget is intact after them",
          _forged == [403] * 4 and _after_forged not in (403, 429), f"forged {_forged}, then {_after_forged}")
    # ...AND A FORGED GZIPPED BODY IS NOT INFLATED (the PRE-331 review's 4):
    # it is left compressed for its route's 403, which reads no body. A body
    # that inflating refuses tells them apart: 403, not the inflate's 400.
    _sck = _owner.c.get_cookie("session", domain="localhost")
    _forged_gz = _bare_client.post(_drafts_url, base_url="https://localhost", data=b"not gzip",
                                   content_type="application/json",
                                   headers={"X-Skribl-CSRF": "forged", "Content-Encoding": "gzip",
                                            "Cookie": f"session={_sck.value}; skribl_csrf=forged"},
                                   environ_base={"REMOTE_ADDR": "198.51.100.22"}).status_code
    check("a forged gzipped write is refused without being inflated (403, not the inflate's 400)",
          _forged_gz == 403, str(_forged_gz))
    # SIGNING OUT IS A BUTTON (the review's 14): a link, which another site
    # can make a browser follow, signs nobody out; the posted button does.
    _owner.get("/demo-logout")
    _still = _owner.get(_drafts_url).status_code
    _out = _owner.post("/demo-logout")
    check("a link to /demo-logout signs nobody out; the Sign out button (a POST) does",
          _still == 200 and _out.status_code == 303 and _owner.get(_drafts_url).status_code == 401,
          f"after the link {_still}; the button {_out.status_code}")
    # Guesses at the key spend the attempts budget: at the cap, even the right
    # key is turned away, so it cannot be tried at request speed.
    _on.config["SKRIBL_RATE_MAX_ATTEMPTS"] = 3
    _guesser = _on.test_client()
    _from = {"REMOTE_ADDR": "203.0.113.77"}     # a fresh bucket, not this run's
    _codes = [_guesser.post("/demo-login", data={"key": f"guess-{i:02d}-guess-guess"}, base_url="https://localhost",
                            environ_base=_from).status_code for i in range(3)]
    _codes.append(_guesser.post("/demo-login", data={"key": _KEY}, base_url="https://localhost",
                                environ_base=_from).status_code)
    check("guessing the key is rate limited (429 once the attempts budget is spent)",
          _codes == [403, 403, 403, 429], str(_codes))
    with _on.app_context():
        _me = skribl.models.author_dict("bigballbaron")
        _other = skribl.models.author_dict("somebody-else")
    check("...and describes them with the fields a card draws",
          _me.get("display_name") == "Mr. B" and _me.get("username") == "bigballbaron"
          and _me.get("avatar_url", "").endswith("skull.png")
          and _me.get("verified") is True and _me.get("id") == "bigballbaron",
          json.dumps(_me))
    # ONE ID, ONE ANSWER. A resolver that returned this name for every user_id
    # would be a lie the moment a second author existed -- and `author_dict`
    # puts the REAL id back over anything the resolver returns, so the answer
    # would carry somebody else's id beside this name.
    check("...and nobody else is described as them",
          _other == {"id": "somebody-else"}, json.dumps(_other))
finally:
    for _k, _v in _saved.items():
        _env(**{_k: _v})

# ---------------------------------------------------------------------------
print("\nDRAFTS ON THE SERVER — a byte budget per author, and a list that reads no drawings (v317)")
# The count cap alone let one account hold 25 full payloads (~625 MB); and the
# list, which returns no payloads, loaded every one of them to discard it.
import sqlalchemy as _sa                                          # noqa: E402
_saved2 = {k: os.environ.get(k) for k in ("SKRIBL_MAX_DRAFT_BYTES", "DATABASE_URL", "SECRET_KEY",
                                          "SKRIBL_ALLOW_EPHEMERAL_SECRET", "SKRIBL_DEMO_IDENTITY")}
try:
    _env(DATABASE_URL=DB_URL, SECRET_KEY="harness-drafts-budget", SKRIBL_ALLOW_EPHEMERAL_SECRET="1",
         SKRIBL_DEMO_IDENTITY=None, SKRIBL_MAX_DRAFT_BYTES=str(64 * 1024))
    _da = _appmod.create_app()
    _pl = {"version": 1, "strokeGroups": [900],
           "strokes": [{"x": i % 500, "y": i % 400, "t": i, "color": "#ffffff", "size": 4} for i in range(900)]}
    with _da.app_context():
        _appmod.db.create_all()
        from skribl import drafts as _drafts
        _one = _drafts.save_draft("budget-user", _pl, kind="pad", title="one")
        _refused = None
        try:
            _drafts.save_draft("budget-user", _pl, kind="pad", title="two")
        except _drafts.DraftRejected as e:
            _refused = (e.status if hasattr(e, "status") else None, str(e))
        check("a draft past the author's byte budget is refused (409, with words to act on)",
              _refused is not None and _refused[0] == 409 and "Delete one" in _refused[1], repr(_refused))
        _over = _drafts.save_draft("budget-user", _pl, kind="pad", title="one again", public_id=_one["id"])
        check("...while overwriting a draft already inside it still works", _over["title"] == "one again", "")
        _other = _drafts.save_draft("someone-else", _pl, kind="pad", title="theirs")
        check("...and the budget is per author", bool(_other.get("id")), "")
        # THE THUMBNAIL COUNTS (the PRE-331 review's 10): stored beside the
        # payload, up to 200,000 characters a draft, it was outside the budget.
        # A drawing that fits alone, with a whole PNG that does not.
        import base64 as _b64, json as _json, struct as _st, zlib as _zl  # noqa: E401
        def _png_url(n):
            def chunk(t, d):
                return _st.pack(">I", len(d)) + t + d + _st.pack(">I", _zl.crc32(t + d) & 0xffffffff)
            rows = b"".join(b"\x00" + os.urandom(n * 3) for _ in range(n))
            raw = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", _st.pack(">IIBBBBB", n, n, 8, 2, 0, 0, 0))
                   + chunk(b"IDAT", _zl.compress(rows)) + chunk(b"IEND", b""))
            return "data:image/png;base64," + _b64.b64encode(raw).decode()
        _pl_chars = len(_json.dumps(_pl, separators=(",", ":")))
        _n = 16
        while len(_png_url(_n)) < 64 * 1024 - _pl_chars + 2048:
            _n += 8
        _pic = _png_url(_n)
        _tref = None
        try:
            _drafts.save_draft("pictured-user", _pl, kind="pad", title="with its picture", thumbnail=_pic)
        except _drafts.DraftRejected as e:
            _tref = (e.status, str(e))
        check("a thumbnail counts toward the byte budget: a drawing that fits alone, with a picture that does not, is refused (409)",
              _tref is not None and _tref[0] == 409,
              f"the drawing {_pl_chars} chars, the picture {len(_pic)}, the budget {64 * 1024}: {_tref!r}")
        _alone = _drafts.save_draft("pictured-user", _pl, kind="pad", title="without it")
        check("...while the same drawing without the picture saves", bool(_alone.get("id")), "")
        _stmts = []
        _eng = _appmod.db.engine
        def _grab(conn, cursor, statement, *a):
            _stmts.append(statement)
        _sa.event.listen(_eng, "before_cursor_execute", _grab)
        try:
            _appmod.db.session.expire_all()
            _items = _drafts.list_drafts("budget-user")
        finally:
            _sa.event.remove(_eng, "before_cursor_execute", _grab)
        _read = [x for x in _stmts if "skribl_drafts" in x]
        check("the drafts list reads no payloads from the database",
              _items and _read and not any("payload_json" in x for x in _read), " | ".join(_read)[:200])
        # The unauthenticated metadata route loaded up to 50 whole drawings.
        _stmts.clear()
        _sa.event.listen(_eng, "before_cursor_execute", _grab)
        try:
            with _da.test_request_context("/"):
                from flask import url_for as _u2
                _meta_url = _u2("skribl.get_skribl_meta", ids="abcdefghijk,bcdefghijkl")
            _mr = _da.test_client().get(_meta_url)
        finally:
            _sa.event.remove(_eng, "before_cursor_execute", _grab)
        _mread = [x for x in _stmts if "skribl_posts" in x]
        check("the posts-by-id metadata route reads no drawings either",
              _mr.status_code == 200 and _mread and not any("payload_json" in x for x in _mread),
              f"{_mr.status_code} " + " | ".join(_mread)[:160])
    # Draft writes spend the attempts budget posts do. Two allowed, the third
    # refused -- before any sign-in or CSRF is even looked at.
    _da.config["SKRIBL_RATE_MAX_ATTEMPTS"] = 2
    _dc = _da.test_client()
    with _da.test_request_context("/"):
        from flask import url_for as _u3
        _durl = _u3("skribl.create_saved_draft")
    _codes = [_dc.post(_durl, json={}, environ_base={"REMOTE_ADDR": "192.0.2.77"}).status_code for _ in range(3)]
    check("draft writes are rate limited like posts (the third inside the window is 429)",
          _codes[2] == 429 and 429 not in _codes[:2], str(_codes))
    # TAKE-DOWNS AND VISIBILITY CHANGES SPEND IT TOO (the PRE-331 review's 7):
    # each is a lookup and a key check, and nothing bounded how many one
    # connection could ask for. An id nobody has, so the first two are the
    # ordinary 404; a fresh address each, so neither row spends the other's.
    with _da.test_request_context("/"):
        _takeurl = _u3("skribl.delete_skribl", public_id="nobody-has-this-id")
    _del = [_dc.delete(_takeurl, environ_base={"REMOTE_ADDR": "192.0.2.78"}).status_code for _ in range(3)]
    _vis = [_dc.patch(_takeurl, json={"visibility": "public"},
                      environ_base={"REMOTE_ADDR": "192.0.2.79"}).status_code for _ in range(3)]
    check("take-downs and visibility changes are rate limited like other writes (the third is 429)",
          _del == [404, 404, 429] and _vis == [404, 404, 429], f"DELETE {_del}, PATCH {_vis}")
    # Rate limits key IPv6 by its /64: one subscriber holds the whole block.
    from skribl.ratelimit import _subject as _subj
    check("rate limits count an IPv6 /64 as one client, and an IPv4-mapped address as its IPv4",
          _subj("2001:db8:1:2::1") == _subj("2001:db8:1:2:ffff::9") != _subj("2001:db8:1:3::1")
          and _subj("::ffff:203.0.113.9") == "203.0.113.9" and _subj("198.51.100.7") == "198.51.100.7",
          f"{_subj('2001:db8:1:2::1')} {_subj('::ffff:203.0.113.9')}")
finally:
    for _k, _v in _saved2.items():
        _env(**{_k: _v})

# ---------------------------------------------------------------------------
print("\nNO DATABASE IN PRODUCTION — a refusal, not a SQLite file (v321 preflight, PF-022)")
# Unset, DATABASE_URL fell back to a SQLite file on a host whose disk most
# platforms rebuild on every deploy: every post gone at the next push, nothing
# in any log. Render is the marker used, because Render is where this runs.
_saved3 = {k: os.environ.get(k) for k in ("DATABASE_URL", "SECRET_KEY", "RENDER",
                                          "SKRIBL_ALLOW_SQLITE", "SKRIBL_ALLOW_EPHEMERAL_SECRET")}
try:
    _env(DATABASE_URL=None, SECRET_KEY="harness-no-database-" + "x" * 24, RENDER="1",
         SKRIBL_ALLOW_SQLITE=None, SKRIBL_ALLOW_EPHEMERAL_SECRET=None)
    try:
        _appmod.create_app()
        _refused = ""
    except RuntimeError as _e:
        _refused = str(_e)
    check("in production with no DATABASE_URL the app refuses to boot, and says which setting",
          "DATABASE_URL" in _refused and "SKRIBL_ALLOW_SQLITE" in _refused, _refused[:120] or "it booted")
    _env(SKRIBL_ALLOW_SQLITE="1")
    try:
        _appmod.create_app()
        _booted = True
    except RuntimeError:
        _booted = False
    check("...unless the deployment says a local file is what it means", _booted)
    _env(RENDER=None, SKRIBL_ALLOW_SQLITE=None)
    try:
        _appmod.create_app()
        _dev = True
    except RuntimeError:
        _dev = False
    check("...and a laptop with no DATABASE_URL still boots on SQLite", _dev)
finally:
    for _k, _v in _saved3.items():
        _env(**{_k: _v})

# ---------------------------------------------------------------------------
print("\nA READ-ONLY DATABASE — a post is still served, its play not counted (the PRE-331 review's 15)")
# A post read counts a play by writing, and a database that would not take
# the write (read only, a replica) made the read a 500 while the listing
# beside it served. The count is best effort now: the reader gets the post.
_saved4 = {k: os.environ.get(k) for k in ("DATABASE_URL", "SECRET_KEY", "SKRIBL_ALLOW_EPHEMERAL_SECRET")}
try:
    _ro_file = f"{tempfile.mkdtemp()}/readonly.db"
    _env(DATABASE_URL=f"sqlite:///{_ro_file}", SECRET_KEY="harness-read-only-" + "x" * 24)
    _rw = _appmod.create_app()
    with _rw.app_context():
        _appmod.db.create_all()
    _rwc = _rw.test_client()
    _pid = _rwc.post("/api/skribls", json=body("read only")).get_json()["id"]
    _env(DATABASE_URL=f"sqlite:///file:{_ro_file}?mode=ro&uri=true")
    _ro = _appmod.create_app()
    _ro.logger.setLevel(logging.CRITICAL)    # its one warning is expected here
    _reads = [_ro.test_client().get(f"/api/skribls/{_pid}", environ_base={"REMOTE_ADDR": f"198.51.100.{50 + _i}"})
              for _i in range(2)]

    def _plays():
        return next((i.get("views") for i in _rwc.get("/api/skribls?limit=80").get_json()["items"]
                     if i["id"] == _pid), None)
    _after_ro = _plays()
    _rwc.get(f"/api/skribls/{_pid}", environ_base={"REMOTE_ADDR": "198.51.100.60"})
    _after_rw = _plays()
    check("on a database that will not take a write, a post is still served, twice; its plays are not counted",
          [r.status_code for r in _reads] == [200, 200]
          and all((r.get_json() or {}).get("id") == _pid for r in _reads) and _after_ro == 0,
          f"{[r.status_code for r in _reads]}; plays after: {_after_ro}")
    check("...and the same read where the write is taken counts one, so the zero above measures something",
          _after_rw == 1, f"plays {_after_rw}")
finally:
    for _k, _v in _saved4.items():
        _env(**{_k: _v})

# ---------------------------------------------------------------------------
print("\nTHE HOST'S BRAND — its mark, label and hello on Skribl's editors, per request (brand_resolver)")
# The owner's yes (Nov 12): at the site's own address the Pad and Flip say
# the site's name, at the top and in the first-open hello; everywhere else
# they say skribl. Skribl cannot know a host's address or its mark, so it is
# a seam (skribl/brand.py, docs/INTEGRATION.md "Your brand on Skribl's
# editors"): the host answers per request, and an answer of nothing is
# Skribl as it is, BYTE FOR BYTE. Read from what the server sends, through
# throwaway hosts in this process. The site's own wiring and what is painted
# are verify_hello's (its site section).
import re as _re                                                    # noqa: E402
from flask import request as _request                              # noqa: E402

_HM = ('<svg class="host-mark" aria-hidden="true" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 50 34" '
       'fill="none" stroke="currentColor" stroke-width="2.3"><g transform="skewX(-8)">'
       '<path d="M 4,23.4 C 10,8 20,8 26,23.4 C 32,8 42,8 46,23.4 C 45,28 43,31 41,33"/>'
       '<path class="host-dot" stroke="#ff6f91" d="M 48.0,23.0 C 48.4,22.5 48.9,22.8 48.6,23.3"/></g></svg>')
_BRAND = {"mark": _HM, "label": "Example", "hello": "/static/example/hello.json?v=1", "hello_key": "example.hello.v1"}
_tmpl = tempfile.mkdtemp()
with open(os.path.join(_tmpl, "hostmark.html"), "w", encoding="utf-8") as _fh:
    _fh.write('<svg class="host-tmpl" viewBox="0 0 40 30" stroke="currentColor"><path d="M 2,23 L 38,23"/></svg>'
              '<!-- rendered in {{ request.host }} -->')


def _brand_host(resolver=None, **kw):
    """A throwaway host as host_app's, with templates of its own, and the
    brand seam given at init (or, with `later`, set afterwards)."""
    later = kw.pop("later", None)
    a = Flask(f"host-brand-{len(results)}", template_folder=_tmpl)
    a.config["SQLALCHEMY_DATABASE_URI"] = DB_URL
    a.config["SECRET_KEY"] = "harness-hostseams"
    a.testing = True                          # so a wrong answer raises here, where the suite sees it
    d = SQLAlchemy()
    d.init_app(a)
    skribl.init_skribl(a, session=lambda: d.session, csrf=False,
                       **({"brand_resolver": resolver} if resolver is not None else {}))
    if later is not None:
        skribl.set_brand_resolver(later, app=a)
    return a


def _page(app, route, host="brand.example", whole=True):
    """The page as sent, How it works' pages with it (`whole`), its nonce taken out; a page that raised says what."""
    try:
        c_ = app.test_client()
        r = c_.get(route, base_url="http://" + host)
        said = _whole(c_, r, base_url="http://" + host) if whole else r.get_data(as_text=True)
    except Exception as exc:  # noqa: BLE001 (a red row, not a stopped suite)
        return 500, f"raised {exc!r}"
    return r.status_code, _re.sub(r'nonce="[^"]*"', 'nonce="N"', said)


def _for_host(answer, host="brand.example"):
    return lambda: answer if _request.host == host else None


_plain = _brand_host()
_quiet = _brand_host(lambda: None)
_empty = _brand_host(lambda: {})
_brand = _brand_host(_for_host(_BRAND))
_later = _brand_host(later=_for_host(_BRAND))
_tpl = _brand_host(_for_host({"mark_template": "hostmark.html", "label": "Example"}))
_mark_only = _brand_host(_for_host({"mark": _HM, "label": "Example"}))
_hello_only = _brand_host(_for_host({"label": "Example", "hello": "/static/example/hello.json",
                                     "hello_key": "example.hello.v1"}))
_EDITORS = (("/skribl-pad", "Pad", "101"), ("/flip", "Flip", "95"))
_plainp = {r: _page(_plain, r) for r, _, _ in _EDITORS}
# WHERE THE MARK STANDS, since Dec 28: in the bar of the pages that draw something for something else (a post box, below); on the Pad's and Flip's own the
# pill that turns the paper over has its place (_skribl_side_pill.html), and the page's heading, its title and its words say whose it is.
_BOX = "?compose=1"
_boxed = {r: _page(_plain, r + _BOX) for r, _, _ in _EDITORS}
_plain_sent = {r: _page(_plain, r, whole=False) for r, _, _ in _EDITORS}     # ...the page alone, as sent
check("(setup) the Pad and Flip render in a throwaway host, with Skribl's own hello, the pill in their bar and no mark, and Skribl's own mark in a post box's",
      all(st == 200 and 'id="sidePill"' in h and f'id="skink-m{sw}"' not in h and "getItem('skribl.hello.v2')" in h and "brand-own" not in h
          and sb == 200 and f'id="skink-m{sw}"' in hb and 'id="sidePill"' not in hb and "brand-own" not in hb
          for r, _, sw in _EDITORS for st, h in [_plainp[r]] for sb, hb in [_boxed[r]]),
      "; ".join(f"{r}: {_plainp[r][0]}" for r, _, _ in _EDITORS))
_same = {name: all(_page(app, r + q, host) == _page(_plain, r + q, host) for r, _, _ in _EDITORS for q in ("", _BOX))
         for name, app, host in (("answering None", _quiet, "brand.example"),
                                 ("answering an empty mapping", _empty, "brand.example"),
                                 ("answering for another address", _brand, "other.example"))}
check("no brand, an answer of None, an empty answer, or an answer for another address: the Pad and Flip "
      "are Skribl's, byte for byte", all(_same.values()), str(_same))
for _route, _mode, _sw in _EDITORS:
    _st, _h = _page(_brand, _route)
    _sb, _hb = _page(_brand, _route + _BOX)
    _slot = _re.search(r'<span class="brand-own" style="--brand-own-units: ([\d.]+)">(.*?)</span>', _hb, _re.S)
    check(f"{_mode} in a post box, at the host's address: its mark stands where the signature stood, its markup as given, "
          "the box's height in the hand's units read from its viewBox (34), in the header before its controls; the signature "
          "is not in the header, and no mode stands beside the mark (it is on a tab on the paper)",
          _sb == 200 and _slot is not None and _slot.group(1) == "34" and _slot.group(2) == _HM
          and f'id="skink-m{_sw}"' not in _hb and _hb.find('<div class="header">') < _slot.start() < _hb.find('id="actions"')
          and "brand-tag" not in _hb,
          f"{_sb}; slot {_slot.group(1) if _slot else None}; Skribl's signature in the page: {f'skink-m{_sw}' in _hb}")
    # The lockup and the heading name it; so, since the owner's "all yes"
    # (Nov 12), do the page's other words that name the app you are in (the
    # next row). The drawing tool's own words stay Skribl's.
    _heads = [_re.findall(r'<h1[^>]*>([^<]*)</h1>', x) for x in (_h, _hb)]
    check(f"{_mode}: the lockup in a post box and each page's one heading name it: 'Example {_mode}'; on its own page, where the pill has the mark's place, "
          "no lockup is there to say anybody else's",
          f'aria-label="Example {_mode}" title="Example {_mode}"' in _hb and _heads == [[f"Example {_mode}"]] * 2
          and not any(f'aria-label="Skribl {_mode}" title=' in x for x in (_h, _hb))
          and 'id="sidePill"' in _h and "brand-own-units" not in _h.split('<div class="header">', 1)[-1].split('id="actions"', 1)[0],
          f"headings {_heads}")
    # THE WORDS THAT NAME THE APP YOU ARE IN follow it too (the owner's "all
    # yes", Nov 12: "Post to Skribl", the tab's title, How it works): the
    # tab, Post's long words, the post sheet's line and button, How it works'
    # title and its Home Screen and new-version lines, the menu's names for
    # the two editors, and the Pad's empty canvas. The drawing tool's own
    # words stay Skribl's: its menu's version line, a Skribl, Your Skribl
    # Library, Skribl's pick.
    _title = "<title>Example Pad</title>" if _mode == "Pad" else "<title>Example · Flip</title>"
    _named = {"tab": _title in _h, "Post": '<span class="post-long"> to Example</span>' in _h,
              "sheet line": "Add a title and share it to Example" in _h,
              "sheet button": 'id="postSubmitLabel">Post to Example<' in _h,
              "How it works": f"This is Example {_mode}</h2>" in _h,
              "Home Screen": "keep Example on your Home Screen" in _h,
              "new version": "Example tells you when a new version is ready" in _h,
              "menu": ('aria-label="Back to Example Pad: ' in _h or 'aria-label="Example Flip: ' in _h)
                      and 'aria-label="Back to Skribl Pad' not in _h and 'aria-label="Skribl Flip:' not in _h,
              # (A new drawing's canvas says two words and then nothing, Dec 30; a face's still says who records it.)
              "a face's canvas": _mode != "Pad" or "Example records as you go" in _page(_brand, "/skribl-pad?compose=1&face=1")[1]}
    # ...AND SINCE ITEM 15 (the owner's yes, Dec 13: the host's name on screen, Skribl in the code), the tool's
    # own words too: its menu's version line and its library say the host's name (the page's words, below).
    _named.update({"version line": f'class="menu-version">Example {_mode} ' in _h,
                   "library": "Your Example Library" in _h and "Your Skribl Library" not in _h})
    check(f"{_mode}: the words that name the app you are in say 'Example' (the tab, Post, the post sheet, How it "
          "works, the menu's editors and its version line, a face's canvas, the library)",
          all(_named.values()),
          f"not naming it: {[k for k, v in _named.items() if not v] or 'none'}")
    check(f"{_mode}: its hello: the head reads the host's key, not Skribl's; the hello's drawing is the "
          "host's, its key handed to lib/hello.js, and it is named 'Example's signature'",
          "getItem('example.hello.v1')" in _h and "skribl.hello.v2" not in _h
          and 'data-hello="/static/example/hello.json?v=1" data-hello-key="example.hello.v1"' in _h
          and 'aria-label="Example\'s signature"' in _h,
          f"head {_re.findall(r'getItem[(]([^)]*)[)]', _h)[:3]}; hello {_re.findall(r'data-hello(?:-key)?=\"[^\"]*\"', _h)}")
    check(f"{_mode}: set afterwards (set_brand_resolver(fn, app=app)), the same page as given at init",
          _page(_later, _route) == (_st, _h))
_pad = _page(_brand, "/skribl-pad")[1]
# "MADE WITH" WEARS THE HOST'S MARK TOO (item 15, the owner's yes, Dec 13: "made with blooby."): under the Pad's
# player, as on a drawing's link page (below), the host's own mark, named, in place of Skribl's signature.
check("'made with' under the Pad's player wears the host's mark, named, in place of Skribl's signature",
      '<span class="brand-own-foot" role="img" aria-label="Example" style="--brand-own-units: 34">' + _HM in _pad
      and 'id="skink-m65"' not in _pad,
      "the foot's mark: " + ("the host's" if 'class="brand-own-foot"' in _pad else "Skribl's"))
_tp, _town = _page(_tpl, "/flip" + _BOX)[1], _page(_tpl, "/flip")[1]
check("a mark by a template the host names: rendered in the request, in the slot, at the hand's height when "
      "its box is the hand's (30)",
      '<span class="brand-own" style="--brand-own-units: 30"><svg class="host-tmpl"' in _tp
      and "<!-- rendered in brand.example -->" in _tp and 'aria-label="Example Flip"' in _tp
      and "getItem('skribl.hello.v2')" in _town, "a brand with no hello keeps Skribl's")
_mo, _ho = _page(_mark_only, "/skribl-pad")[1], _page(_hello_only, "/skribl-pad")[1]
_mob, _hob = _page(_mark_only, "/skribl-pad" + _BOX)[1], _page(_hello_only, "/skribl-pad" + _BOX)[1]
check("a brand of a mark alone keeps Skribl's hello and key; of a hello alone, Skribl's mark and name",
      "brand-own" in _mob and "getItem('skribl.hello.v2')" in _mo and "brand/hello.json" in _mo
      and "data-hello-key" not in _mo
      and "brand-own" not in _hob and 'id="skink-m101"' in _hob and 'aria-label="Skribl Pad"' in _hob
      and "getItem('example.hello.v1')" in _ho and 'aria-label="Example\'s signature"' in _ho)

# A HOST'S OWN PLACES (brand.py `back`, `library` and `gallery`; the
# cohesion review's second decision, the owner's "All yes", Dec 9: at the
# site's own address the Pad's and Flip's own pages lead with a way back, and
# the ☰'s Library and Public gallery are the site's). The rows here read what
# is sent; where the ‹ stands, when it shows and where it goes are
# verify_socialart's 11, in a browser.
_PLACES = {"back": True,
           "library": {"href": "/people/me", "label": "Your page", "name": "Your page on Example"},
           "gallery": {"href": "/art?all=1", "label": "Gallery", "sub": "Everyone\u2019s art on Example"}}
_placed = _brand_host(_for_host(dict(_BRAND, **_PLACES)))
_places_only = _brand_host(_for_host(_PLACES))
_PERSON = '<circle cx="12" cy="8" r="4"/><path d="M4.5 20c1.4-3.6 4.2-5.6 7.5-5.6s6.1 2 7.5 5.6"/>'
_wayback, _rows = {}, {}
for _route, _mode, _sw in _EDITORS:
    _h = _page(_placed, _route)[1]
    _c = _page(_placed, _route + "?compose=1")[1]
    _wayback[_mode] = {"lead": '<div class="compose-lead editor-lead">' in _h,
                       "back": _h.count('id="editorBackBtn"') == 1 and 'aria-label="Back"' in _h,
                       "boot": "setAttribute('data-skribl-back'" in _h,
                       "not in a composer": "editorBackBtn" not in _c and "data-skribl-back" not in _c
                                            and 'id="composeCloseBtn"' in _c}
    _lid, _gid = ("postedItem", "galleryItem") if _mode == "Pad" else ("miPosted", "miGallery")
    _rows[_mode] = {"tile": f'<a href="/people/me" class="menu-tile" id="{_lid}" aria-label="Your page on Example">' in _h
                            and _PERSON in _h and "<span>Your page</span>" in _h and 'aria-label="Your Skribl Library"' not in _h,
                    "row": f'<a href="/art?all=1" id="{_gid}" class="menu-item">' in _h
                           and 'Gallery<span class="menu-item-sub">Everyone\u2019s art on Example</span>' in _h
                           and '<span class="menu-item-text">Public gallery<' not in _h}
check("a host's places: `back` puts a way back on the Pad's and Flip's own pages, in the lead their composer's"
      " close has, decided in the head (_skribl_back_boot.html); never in a composer, where the close is",
      all(all(v.values()) for v in _wayback.values()), json.dumps(_wayback))
check("...`library` and `gallery` are the ☰'s Library tile and Public gallery row: the host's address and words,"
      " a person for the tile's icon; the ids each editor's menu gives them kept",
      all(all(v.values()) for v in _rows.values()), json.dumps(_rows))
_sent = {}
for _route in ("/library", "/gallery"):
    _r = _placed.test_client().get(_route, base_url="http://brand.example")
    _own = _placed.test_client().get(_route + "?app=1", base_url="http://brand.example")
    _else = _placed.test_client().get(_route, base_url="http://other.example")
    _sent[_route] = [_r.status_code, _r.headers.get("Location"), _own.status_code, _else.status_code]
check("...and Skribl's own Library and Gallery send people to them (302) at the host's address; in Skribl's own"
      " app, and at any other address, they are Skribl's own pages",
      _sent == {"/library": [302, "/people/me", 200, 200], "/gallery": [302, "/art?all=1", 200, 200]},
      json.dumps(_sent))
# A DRAWING'S LINK (brand.py `home`, `make`; the cohesion review's fifth
# decision, Dec 9): the way home to the host, its own place to make one, and
# the ⋯'s gallery as the ☰ names it; Skribl's own in Skribl's own app.
_LINK = dict(_PLACES, home={"href": "/home", "label": "Example"},
             make={"href": "/make?new=1", "label": "Make one too"})
_linked = _brand_host(_for_host(_LINK))
_lp = _page(_linked, "/s/AAAAAAAAAAA")[1]
_lp_own = _page(_linked, "/s/AAAAAAAAAAA?app=1")[1]
_lp_plain = _page(_plain, "/s/AAAAAAAAAAA")[1]
_link_said = {
    "home": '<body class="player-mode has-home">' in _lp
            and '<a class="player-home" href="/home" target="_top" aria-label="Back to Example">' in _lp,
    "make": '<a href="/make?new=1" data-pad="/skribl-pad" data-flip="/flip" class="player-cta">' in _lp
            and '<a href="/make?new=1" class="player-error-btn">Make one too</a>' in _lp
            and "Make your own Skribl" not in _lp,
    "gallery": '<a href="/art?all=1" class="menu-item" id="playerGalleryLink">' in _lp
               and "</svg>Gallery</a>" in _lp,
    "Skribl's own app": "player-home" not in _lp_own.split("</head>", 1)[-1].split("<script", 1)[0]
                        and "Make your own Skribl" in _lp_own and "has-home" not in _lp_own,
    "no answer": "has-home" not in _lp_plain and "Make your own Skribl" in _lp_plain}
check("a drawing's link: `home` leads it with the way home to the host, `make` sends its Make your own to the host's"
      " own place in the host's words (the editors' own kept for the way back to yours), and `gallery` names its ⋯'s"
      " gallery; in Skribl's own app, and with no answer, Skribl's own",
      all(_link_said.values()), json.dumps(_link_said))
_po, _pob = _page(_places_only, "/skribl-pad")[1], _page(_places_only, "/skribl-pad" + _BOX)[1]
check("...places alone need no label: the mark, the name and the hello stay Skribl's, the way back and the rows the host's",
      'id="skink-m101"' in _pob and 'aria-label="Skribl Pad"' in _pob and "getItem('skribl.hello.v2')" in _po
      and 'id="editorBackBtn"' in _po and "<span>Your page</span>" in _po, "")

# A WRONG ANSWER FAILS LOUDLY, on the first page that asks, naming what is
# wrong: never half a brand, and never a key or an address written into the
# page that could break out of where it is written.
_WRONG = {
    "a hello without its key": {"label": "X", "hello": "/h.json"},
    "a key without its hello": {"label": "X", "mark": _HM, "hello_key": "x.v1"},
    "Skribl's own key": dict(_BRAND, hello_key="skribl.hello.v2"),
    "a key with a quote in it": dict(_BRAND, hello_key="x');alert(1);('"),
    "a hello on another site": dict(_BRAND, hello="https://elsewhere.example/hello.json"),
    "a hello at //host": dict(_BRAND, hello="//elsewhere.example/hello.json"),
    "a hello with a quote in it": dict(_BRAND, hello='/h.json" onload="x'),
    "an unknown key": dict(_BRAND, colour="#fff"),
    "a mark and a template": dict(_BRAND, mark_template="hostmark.html"),
    "no label": {"mark": _HM},
    "a label alone": {"label": "X"},
    "a label of 41 characters": dict(_BRAND, label="x" * 41),
    "a mark drawn at another scale": dict(_BRAND, mark=_HM.replace('viewBox="0 0 50 34"', 'viewBox="0 0 300 150"')),
    "an answer that is not a mapping": ["mark"],
    "a way back that is not True or False": dict(_BRAND, back="yes"),
    "a place missing a word": dict(_BRAND, library={"href": "/x", "label": "X"}),
    "a place with a word too many": dict(_BRAND, gallery={"href": "/x", "label": "X", "sub": "y", "icon": "z"}),
    "a place on another site": dict(_BRAND, gallery={"href": "https://elsewhere.example/", "label": "X", "sub": "y"}),
    "a place with a quote in its address": dict(_BRAND, library={"href": '/x" onclick="y', "label": "X", "name": "n"}),
    "a place's word of 25 characters": dict(_BRAND, library={"href": "/x", "label": "x" * 25, "name": "n"}),
    "a place that is not a mapping": dict(_BRAND, library="/x"),
    "a way home on another site": dict(_BRAND, home={"href": "https://elsewhere.example/", "label": "X"}),
    "a way home without its label": dict(_BRAND, home={"href": "/"}),
    "a Make of 41 characters": dict(_BRAND, make={"href": "/m", "label": "m" * 41}),
}
_loud = {}
for _why, _ans in _WRONG.items():
    try:
        _brand_host(lambda _a=_ans: _a).test_client().get("/skribl-pad")
        _loud[_why] = "rendered"
    except Exception as exc:  # noqa: BLE001 -- any other error is this row's red (unnamed), never a stop
        _loud[_why] = (None if isinstance(exc, (ValueError, TypeError)) and "brand" in str(exc)
                       else f"raised, unnamed: {exc!r}")
check("a wrong answer fails loudly on the first page that asks, saying what is wrong: "
      + ", ".join(_WRONG), not any(_loud.values()), str({k: v for k, v in _loud.items() if v}))
try:
    skribl.set_brand_resolver("not callable", app=_plain)
    check("a resolver that is not callable is refused when it is set", False)
except TypeError as exc:
    check("a resolver that is not callable is refused when it is set", True, str(exc))
check("it is a documented name: set_brand_resolver in skribl.__all__, and init_skribl takes brand_resolver",
      "set_brand_resolver" in skribl.__all__ and callable(getattr(skribl, "set_brand_resolver", None)))
# SKRIBL'S OWN APP IS SKRIBL'S, UNLESS THE HOST SAYS `own_app` (skribl/brand.py
# in_own_app; the Skribl site's step 4, round nine: "skribl pad" when opened
# from Skribl's own icon; turned round for a host that asks, Dec 13: the
# owner's yes to "Blooby's Pad, the same everywhere"). Skribl's manifest opens
# the Pad with ?app=1 (verify_identity), and the visit keeps it in a cookie:
# the Pad and Flip on their own pages are Skribl's, the host's answer, asked,
# not counting without `own_app`; a host's composer is the host's, cookie and
# all.
_asked = []


def _counted():
    _asked.append(1)
    return _BRAND


_own = _brand_host(_counted)
_own_cl = _own.test_client()


def _strip(r):
    return r.status_code, _re.sub(r'nonce="[^"]*"', 'nonce="N"', r.get_data(as_text=True))


_own_first = _strip(_own_cl.get("/skribl-pad?app=1", base_url="http://brand.example"))
_own_asked_first = len(_asked)
_own_flip = _strip(_own_cl.get("/flip", base_url="http://brand.example"))
_own_pad = _strip(_own_cl.get("/skribl-pad", base_url="http://brand.example"))
_own_asked_after = len(_asked)
_own_make = _strip(_own_cl.get("/skribl-pad?compose=1", base_url="http://brand.example"))
_own_make_flip = _strip(_own_cl.get("/flip?compose=1", base_url="http://brand.example"))
_own_asked_make = len(_asked) - _own_asked_after
_plain_pad = _page(_plain, "/skribl-pad", whole=False)
_plain_flip = _page(_plain, "/flip", whole=False)
check("Skribl's own app (its manifest's start address, ?app=1): the Pad is Skribl's own, byte for byte as with no"
      " brand at all: the host's answer, asked, does not count there without `own_app`",
      _own_first == _plain_pad and _own_asked_first == 1,
      f"same: {_own_first == _plain_pad}; asked {_own_asked_first}")
_set = [h for h in _own_cl.get("/skribl-pad?app=1", base_url="http://brand.example").headers.get_all("Set-Cookie")
        if h.startswith("skribl_app=")]
_fresh_set = [h for h in _own.test_client().get("/skribl-pad?app=1", base_url="http://brand.example")
              .headers.get_all("Set-Cookie") if h.startswith("skribl_app=")]
check("...the visit keeps it, in a cookie of Skribl's own (server-read, SameSite=Lax, on Skribl's path, for the visit"
      " alone), set once: Flip and the Pad after it are Skribl's own too, the answer not counting",
      _own_flip == _plain_flip and _own_pad == _plain_pad and _own_asked_after == 3 and not _set
      and len(_fresh_set) == 1 and "HttpOnly" in _fresh_set[0] and "SameSite=Lax" in _fresh_set[0]
      and "Path=/" in _fresh_set[0] and "Expires" not in _fresh_set[0] and "Max-Age" not in _fresh_set[0],
      f"flip same {_own_flip == _plain_flip}, pad same {_own_pad == _plain_pad}, asked {_own_asked_after};"
      f" set again {_set}; first {_fresh_set}")
check("...but a host's composer is the host's, cookie and all: the Pad and Flip in it (compose=1) wear the host's"
      " mark and name, the resolver asked for each",
      _own_make[0] == 200 and "Example Pad" in _own_make[1] and _own_make_flip[0] == 200
      and "Example Flip" in _own_make_flip[1] and _own_asked_make == 2,
      f"{_own_make[0]} {_own_make_flip[0]}; asked {_own_asked_make}")
_n = len(_asked)
_other = _strip(_own.test_client().get("/skribl-pad", base_url="http://brand.example"))
check("...and a browser that did not open it so (no ?app=1, no cookie) is the host's, as ever",
      _other[0] == 200 and "Example Pad" in _other[1] and len(_asked) - _n == 1, f"asked {len(_asked) - _n}")
# `own_app` AND ITS `door` (the owner's yes, Dec 13, to the Pad mock's A: the
# Pad is the site's in Skribl's own icon too, with "a Blooby row, since an
# icon's first screen has no ‹ to go back with"). A host that says so dresses
# Skribl's own app as it does a browser, and its door stands in the ☰ of both
# editors before Settings, in that app alone.
_DOOR = {"href": "/home", "label": "Example", "sub": "Home and your friends", "icon": "/static/example/icon.png?v=2"}
_app_brand = dict(_BRAND, own_app=True, door=_DOOR,
                  gallery={"href": "/explore", "label": "Gallery", "sub": "Everyone's art here"})
_dressed = _brand_host(lambda: _app_brand)
_d_cl = _dressed.test_client()
_d_pad = _strip(_d_cl.get("/skribl-pad?app=1", base_url="http://brand.example"))
_d_flip = _strip(_d_cl.get("/flip", base_url="http://brand.example"))
_d_gal = _d_cl.get("/gallery", base_url="http://brand.example")
_d_browser = _strip(_dressed.test_client().get("/skribl-pad", base_url="http://brand.example"))


def _door_of(html, did):
    m = _re.search(r'<a href="([^"]*)" class="menu-item menu-door" id="' + did + r'"><img src="([^"]*)"[^>]*>'
                   r'<span class="menu-item-text">([^<]*)<span class="menu-item-sub">([^<]*)</span></span>', html)
    return list(m.groups()) if m else None


def _door_before_settings(html, did):
    i, j = html.find('id="' + did + '"'), html.find('id="menuSettingsItem"')
    return 0 <= i < j


_want_door = ["/home", "/static/example/icon.png?v=2", "Example", "Home and your friends"]
check("`own_app`: in Skribl's own app the host's brand counts as in a browser: the Pad and Flip wear its mark and"
      " name, and Skribl's Gallery sends people to the host's",
      _d_pad[0] == 200 and "Example Pad" in _d_pad[1] and _d_flip[0] == 200 and "Example Flip" in _d_flip[1]
      and _d_gal.status_code in (301, 302, 303, 307, 308) and _d_gal.headers.get("Location", "").endswith("/explore"),
      json.dumps({"pad": _d_pad[0], "flip": _d_flip[0], "gallery": [_d_gal.status_code, _d_gal.headers.get("Location")]}))
check("...and its `door` stands in the ☰ of both editors, before Settings: the host's icon, its words and its"
      " address (doorItem, miDoor); in a browser, none (it has its own way back)",
      _door_of(_d_pad[1], "doorItem") == _want_door and _door_before_settings(_d_pad[1], "doorItem")
      and _door_of(_d_flip[1], "miDoor") == _want_door and "menu-door" not in _d_browser[1]
      and "Example Pad" in _d_browser[1],
      json.dumps({"pad": _door_of(_d_pad[1], "doorItem"), "flip": _door_of(_d_flip[1], "miDoor"),
                  "browser": "menu-door" in _d_browser[1]}))
_door_refused = []
for _what, _ans in (("a door without own_app", dict(_BRAND, door=_DOOR)),
                    ("a door whose icon is not a path on this site", dict(_BRAND, own_app=True, door=dict(_DOOR, icon="https://elsewhere.example/i.png"))),
                    ("a door's label past 24", dict(_BRAND, own_app=True, door=dict(_DOOR, label="x" * 25))),
                    ("a door missing its icon", dict(_BRAND, own_app=True, door={k: v for k, v in _DOOR.items() if k != "icon"})),
                    ("own_app that is not True or False", dict(_BRAND, own_app="yes")),
                    ("an app whose manifest is not a path on this site", dict(_BRAND, app={"manifest": "https://x.example/m.json", "name": "Example", "icon": "/i.png"})),
                    ("an app's name past 24", dict(_BRAND, app={"manifest": "/m.json", "name": "x" * 25, "icon": "/i.png"})),
                    ("an app missing its icon", dict(_BRAND, app={"manifest": "/m.json", "name": "Example"}))):
    _st, _body = _page(_brand_host(lambda a=_ans: a), "/skribl-pad?app=1")
    if not (_st == 500 and _body.startswith("raised")):
        _door_refused.append(f"{_what}: {_st}")
check("...and a wrong answer is refused at once: a door without `own_app`, its icon not a path on this site, its"
      " label past 24, a door missing a word, `own_app` not True or False; an app whose manifest is not a path on this"
      " site, its name past 24, an app missing its icon",
      not _door_refused, "; ".join(_door_refused))
# A HOST'S OWN APP (brand.py `app`; the owner's yes, Dec 13: "Blooby's icon only", and "I'd pick adding Blooby"):
# at its address the Pad and Flip link the host's manifest and icon, and their Add to Home Screen row, card and
# steps say its name with its icon, so what a phone adds there is the host's; without it, Skribl's own.
_APP = {"manifest": "/site/manifest.webmanifest", "name": "Example", "icon": "/static/example/icon-180.png?v=3"}
_apped = _brand_host(lambda: dict(_BRAND, app=_APP))
_ap_pad = _page(_apped, "/skribl-pad")[1]
_ap_flip = _page(_apped, "/flip")[1]
_ap_plain = _page(_brand_host(lambda: _BRAND), "/skribl-pad")[1]


def _app_of(html):
    def one(rx):
        m = _re.search(rx, html, _re.S)
        return m.group(1) if m else None
    return [one(r'<link rel="manifest" href="([^"]+)"'), one(r'<link rel="apple-touch-icon"[^>]*href="([^"]+)"'),
            one(r'id="homeScreenItem".*?<span class="menu-item-sub">([^<]+)</span>'),
            one(r'<h2 id="homeScreenTitle">([^<]+)</h2>'), one(r'<div class="hs-steps-head">\s*<img src="([^"]+)"')]


_want_app = ["/site/manifest.webmanifest", "/static/example/icon-180.png?v=3", "Open Example like an app",
             "Add Example to your Home Screen", "/static/example/icon-180.png?v=3"]
check("`app`: at the host's address the Pad and Flip link the host's own manifest and icon in place of Skribl's, and"
      " their Add to Home Screen row and steps say its name with its icon (the Pad's card too); without it, Skribl's own",
      _app_of(_ap_pad) == _want_app and _app_of(_ap_flip) == _want_app and "Keep Example on your Home Screen" in _ap_pad
      and _app_of(_ap_plain)[2] == "Open Skribl like an app" and _app_of(_ap_plain)[0].endswith("/manifest.webmanifest")
      and not _app_of(_ap_plain)[0].startswith("/site/"),
      json.dumps({"pad": _app_of(_ap_pad), "flip": _app_of(_ap_flip), "without": _app_of(_ap_plain)}))
# THE PAGE'S WORDS (brand.py page_words; the owner's yes, Dec 13, item 15 of "totally integrated": the host's
# name on screen, Skribl in the code, and "drawing", "flip" in Flip, for what you make). Where a host's brand names
# the app, the Pad and Flip say its name where they name the app and call what you make a drawing (a flip in Flip),
# in the page and in what the page's scripts read (window.SKRIBL_WORDS); Skribl alone keeps every word.
def _words_of(html):
    m = _re.search(r"window\.SKRIBL_WORDS = (\{[^<]*?\});</script>", html)
    try:
        return json.loads(m.group(1)) if m else None
    except ValueError:
        return None


def _says(html, *bits):
    return [b for b in bits if b not in html]


_wd_host = _brand_host(_for_host(_BRAND))
_wd_pad = _page(_wd_host, "/skribl-pad")[1]
_wd_flip = _page(_wd_host, "/flip")[1]
_wd_alone = _page(_wd_host, "/skribl-pad", host="other.example")[1]
_wd_alone_flip = _page(_wd_host, "/flip", host="other.example")[1]
_wd_missing = {
    "pad": _says(_wd_pad, 'class="menu-version">Example Pad · ', '<h2 class="menu-page-title">New drawing</h2>',
                 '<span class="new-label">Start a new drawing</span>', 'Post your drawing',
                 '<div class="export-head">Export your drawing</div>', 'placeholder="Untitled drawing"',
                 'aria-label="Name your drawing"', 'starts in Example purple', 'Example&#39;s pick',
                 'aria-label="How the Pad works"', '<span class="menu-item-text">How the Pad works<'),
    "flip": _says(_wd_flip, 'class="menu-version">Example Flip · ', '<h2 class="menu-page-title">New flip</h2>',
                  '<div class="export-head">Export your flip</div>', 'placeholder="Untitled flip"',
                  'aria-label="How Flip works"'),
    "alone": _says(_wd_alone, 'class="menu-version">Skribl Pad · ', '<h2 class="menu-page-title">New Skribl</h2>',
                   '<span class="new-label">Start a new Skribl</span>', 'Post your Skribl',
                   '<div class="export-head">Export your Skribl</div>', 'placeholder="Untitled Skribl"',
                   'aria-label="Name your skribl"', 'starts in Skribl purple', 'Skribl&#39;s pick',
                   'aria-label="How it works"', '<span class="menu-item-text">How it works<'),
    "alone flip": _says(_wd_alone_flip, 'class="menu-version">Skribl Flip · ', '<h2 class="menu-page-title">New Skribl</h2>',
                        '<div class="export-head">Export your Skribl</div>'),
}
# (Nobody posts ON this host: it gave no `gallery` of its own, so posting is a link of Skribl's, as it is where Skribl stands alone. One that did: verify_bloobyhelp.)
_wd_nowhere = {"gallery": "Public gallery", "site": None}
_wd_want = {
    "pad": {"app": "Example", "piece": "drawing", "Piece": "Drawing", "pieces": "drawings", "any": "drawing",
            "untitled": "Untitled drawing", "library": "Your Example Library", "how": "How the Pad works", **_wd_nowhere},
    "flip": {"app": "Example", "piece": "flip", "Piece": "Flip", "pieces": "flips", "any": "drawing",
             "untitled": "Untitled flip", "library": "Your Example Library", "how": "How Flip works", **_wd_nowhere},
    "alone": {"app": "Skribl", "piece": "Skribl", "Piece": "Skribl", "pieces": "Skribls", "any": "Skribl",
              "untitled": "Untitled Skribl", "library": "Your Skribl Library", "how": "How it works", **_wd_nowhere},
}
_wd_got = {"pad": _words_of(_wd_pad), "flip": _words_of(_wd_flip), "alone": _words_of(_wd_alone),
           "alone flip": _words_of(_wd_alone_flip)}
check("the page's words (item 15): at the host's address the Pad and Flip say its name where they name the app and"
      " \"drawing\" (\"flip\" in Flip) for what you make, in the page (the ☰'s foot and New page, Post, Export, the name,"
      " How it works) and in what its scripts read (window.SKRIBL_WORDS); elsewhere every word is Skribl's, as it was,"
      " and no words script at all",
      not any(_wd_missing.values()) and _wd_got["pad"] == _wd_want["pad"] and _wd_got["flip"] == _wd_want["flip"]
      and _wd_got["alone"] is None and _wd_got["alone flip"] is None and "SKRIBL_WORDS" not in _wd_alone,
      json.dumps({"missing": _wd_missing, "got": _wd_got}, ensure_ascii=False)[:900])
# ...and on a drawing's link page: a drawing kept with no name (the engine's "Untitled Skribl", data, kept as it is)
# says the page's words for one, in the title, the preview and the canvas's name; the tab and the preview name the
# host's Pad; and "made with" at the foot wears the host's own mark, named. Elsewhere, Skribl's own.
_wd_c = host_app("words-poster")[0].test_client()     # a host that commits; the brand's host reads the same database
_wd_r = _wd_c.post("/api/skribls", json=body(""))
_wd_pid = (_wd_r.get_json(silent=True) or {}).get("id")
_wd_stored = (_wd_c.get(f"/api/skribls/{_wd_pid}").get_json(silent=True) or {}).get("title") if _wd_pid else None


def _link_of(html):
    def one(rx):
        m = _re.search(rx, html, _re.S)
        return m.group(1).strip() if m else None
    return {"title": one(r"<title>([^<]*)</title>"), "og": one(r'property="og:title" content="([^"]*)"'),
            "site": one(r'property="og:site_name" content="([^"]*)"'), "shown": one(r'id="playerTitle">([^<]*)<'),
            "canvas": one(r'<canvas id="canvas" role="img" aria-label="([^"]*)"'),
            "foot": one(r'<div class="player-brand">made with\s*(<span class="brand-own-foot"[^>]*>|<svg class="brand-mark"[^>]*>)')}


_wd_link = _link_of(_page(_wd_host, f"/s/{_wd_pid}")[1])
_wd_link_alone = _link_of(_page(_wd_host, f"/s/{_wd_pid}", host="other.example")[1])
check("...on a drawing's link page: one kept with no name (the engine's \"Untitled Skribl\", kept as it is) says"
      " \"Untitled drawing\" in its title, its preview and its canvas's name; the tab and the preview name the host's"
      " Pad; and \"made with\" wears the host's mark, named; elsewhere every word and the signature are Skribl's",
      _wd_stored == "Untitled Skribl"
      and _wd_link["title"] == "Untitled drawing · Example Pad" and _wd_link["og"] == "Untitled drawing"
      and _wd_link["site"] == "Example Pad" and _wd_link["shown"] == "Untitled drawing"
      and _wd_link["canvas"] == "Untitled drawing — a drawing, playing back"
      and (_wd_link["foot"] or "").startswith('<span class="brand-own-foot" role="img" aria-label="Example"')
      and _wd_link_alone["title"] == "Untitled Skribl · Skribl Pad" and _wd_link_alone["site"] == "Skribl Pad"
      and _wd_link_alone["shown"] == "Untitled Skribl" and _wd_link_alone["canvas"] == "Untitled Skribl — a Skribl, playing back"
      and (_wd_link_alone["foot"] or "").startswith('<svg class="brand-mark" role="img" aria-label="Skribl"'),
      json.dumps({"posted": [_wd_r.status_code, _wd_r.get_data(as_text=True)[:120]], "stored": _wd_stored,
                  "host": _wd_link, "alone": _wd_link_alone}, ensure_ascii=False))
# HOW IT WORKS, BOTH WAYS (brand.py `how`; item 16, the owner's yes, Dec 13): where a host has a How it works of its
# own, the Pad's and Flip's first screen ends with a line to it, in its words; without one, no line; a wrong one is
# refused at once.
_HOW = {"href": "/site/how", "label": "How Example works"}
_hw_host = _brand_host(_for_host(dict(_BRAND, how=_HOW)))
_hw_line = r'<a class="ask-row ask-browse ask-out" href="([^"]+)"><span class="ask-row-t">([^<]+)</span>'
_hw_got = {k: _re.findall(_hw_line, _page(_hw_host, r)[1]) for k, r in (("pad", "/skribl-pad"), ("flip", "/flip"))}
_hw_none = {"no how": _re.findall(_hw_line, _wd_pad), "alone": _re.findall(_hw_line, _page(_hw_host, "/skribl-pad", host="other.example")[1])}
_hw_refused = []
for _what, _ans in (("an address that is not a path on this site", dict(_BRAND, how={"href": "https://x.example/how", "label": "How"})),
                    ("a label past 40", dict(_BRAND, how={"href": "/how", "label": "x" * 41})),
                    ("no label", dict(_BRAND, how={"href": "/how"}))):
    _code, _html = _page(_brand_host(_for_host(_ans)), "/skribl-pad")
    if _code != 500:
        _hw_refused.append(_what)
check("`how` (item 16): where the host has a How it works of its own, the Pad's and Flip's first screen ends with a"
      " line to it in its words; without one, and at any other address, no line; an address off this site, a label"
      " past 40 or none is refused",
      _hw_got == {"pad": [("/site/how", "How Example works")], "flip": [("/site/how", "How Example works")]}
      and _hw_none == {"no how": [], "alone": []} and not _hw_refused,
      json.dumps({"got": _hw_got, "none": _hw_none, "taken": _hw_refused}))
# A CREDIT AT THE END (brand.py `credit`; I28, the owner's "Yes to all", Dec 18, to its mock's B): where the host
# gives one, both editors' Export sheet holds Ending, Credit first, its line saying the credit's words, and the row
# carries them for the files (lib/exportcredit.js; what the files hold is verify_credit's); without one, and at any
# other address, none of it; a wrong one is refused at once.
_CR = {"label": "Example", "icon": "/static/example/icon.png", "who": "@sam", "name": "Sam Lee"}
_cr_host = _brand_host(_for_host(dict(_BRAND, credit=_CR)))
_cr_out = _brand_host(_for_host(dict(_BRAND, credit={"label": "Example", "icon": "/static/example/icon.png"})))
_cr_row = (r'<div class="export-gif-toggle export-end" id="exportEnd" data-credit-label="([^"]*)"\s+'
           r'data-credit-who="([^"]*)" data-credit-name="([^"]*)" data-credit-icon="([^"]*)">')
_cr_say = r'id="exportEndNote"><span data-end-says="credit">(.*?)</span>'
_cr_got = {k: _re.findall(_cr_row, _page(_cr_host, r)[1]) for k, r in (("pad", "/skribl-pad"), ("flip", "/flip"))}
_cr_words = {"signed in": _re.findall(_cr_say, _page(_cr_host, "/skribl-pad")[1]),
             "signed out": _re.findall(_cr_say, _page(_cr_out, "/skribl-pad")[1])}
_cr_none = {"no credit": "exportEnd" in _page(_brand, "/skribl-pad")[1],
            "alone": "exportEnd" in _page(_cr_host, "/skribl-pad", host="other.example")[1],
            "no brand": "exportEnd" in _page(_plain, "/skribl-pad")[1]}
_cr_refused = []
for _what, _ans in (("not a mapping", "Example"), ("no icon", {"label": "Example"}),
                    ("an icon off this site", {"label": "Example", "icon": "https://x.example/i.png"}),
                    ("a label past 40", {"label": "x" * 41, "icon": "/i.png"}),
                    ("a who on two lines", {"label": "Example", "icon": "/i.png", "who": "@sam\n@eve"}),
                    ("a name past 40", {"label": "Example", "icon": "/i.png", "who": "@sam", "name": "x" * 41}),
                    ("a key it does not take", {"label": "Example", "icon": "/i.png", "href": "/x"})):
    _code, _html = _page(_brand_host(_for_host(dict(_BRAND, credit=_ans))), "/skribl-pad")
    if _code != 500:
        _cr_refused.append(_what)
check("`credit` (I28): where the host gives one, the Pad's and Flip's Export hold Ending with its words (\"drawn on"
      " Example · @sam\", or \"drawn on Example\" for nobody signed in) and the row carries them for the files,"
      " with the name a video's opening writes;"
      " without one, at any other address, and with no brand, none of it; not a mapping, no icon, an icon off this"
      " site, a label or a name past 40, a who on two lines or a key it does not take is refused",
      _cr_got == {"pad": [("Example", "@sam", "Sam Lee", "/static/example/icon.png")],
                  "flip": [("Example", "@sam", "Sam Lee", "/static/example/icon.png")]}
      and _cr_words == {"signed in": ["Video and GIF end with <b>drawn on Example · @sam</b>, after the drawing."],
                        "signed out": ["Video and GIF end with <b>drawn on Example</b>, after the drawing."]}
      and _cr_none == {"no credit": False, "alone": False, "no brand": False} and not _cr_refused,
      json.dumps({"got": _cr_got, "words": _cr_words, "none": _cr_none, "taken": _cr_refused}, ensure_ascii=False))
# SKRIBL NAMES NO HOST. The seam's own code and markup name nobody, and
# nothing under skribl/ names the site's address, mark, hello or blush: the
# site reaches Skribl through the seam, never the other way (verify_social
# section 8 holds the imports).
_seam_files = [os.path.join(ROOT, "skribl", "brand.py"),
               os.path.join(ROOT, "skribl", "templates", "skribl", "_skribl_brand_own.html")]
_named = [f for f in _seam_files if "blooby" in open(f, encoding="utf-8").read().lower()]
_site_words = _re.compile(r"blooby\.app|blooby-hello|blooby\.hello|_blooby_mark|brand-blooby|blooby-blush", _re.I)
_leaks = []
for _dir, _subs, _files in os.walk(os.path.join(ROOT, "skribl")):
    _subs[:] = [x for x in _subs if x != "__pycache__"]
    for _f in _files:
        if _f.endswith((".py", ".html", ".js", ".css")):
            _fp = os.path.join(_dir, _f)
            if _site_words.search(open(_fp, encoding="utf-8", errors="ignore").read()):
                _leaks.append(os.path.relpath(_fp, ROOT))
check("Skribl names no host: the seam's code and markup name nobody, and nothing under skribl/ names the "
      "site's address, mark, hello or blush", not _named and not _leaks, f"named in {_named}; {_leaks}")


print("\nWHERE A CARD OPENS — the host's address for the Gallery's cards, per request (card_url)")
# The owner's "I thought on card?" (Nov 13): on the Skribl site a card of
# Skribl's own Gallery opens the drawing's page there. Skribl knows no host's
# pages, so it is a seam (skribl/models.py set_card_url, docs/INTEGRATION.md
# "Where a Gallery card opens"): the host answers per request with an address
# holding __ID__, and an answer of nothing is the Gallery as it was, byte for
# byte. Read from what the server sends for /gallery, which holds the section,
# through throwaway hosts in this process. What gallery.js does with it is
# verify_socialposts section 12's (tapped, on the site).


def _cards_host(fn=None, later=None):
    a = Flask(f"host-cards-{len(results)}")
    a.config["SQLALCHEMY_DATABASE_URI"] = DB_URL
    a.config["SECRET_KEY"] = "harness-hostseams"
    a.testing = True                          # so a wrong answer raises here, where the suite sees it
    d = SQLAlchemy()
    d.init_app(a)
    skribl.init_skribl(a, session=lambda: d.session, csrf=False, **({"card_url": fn} if fn is not None else {}))
    if later is not None:
        skribl.set_card_url(later, app=a)
    return a


def _gallery(app, host="cards.example"):
    """/gallery as sent, its token and nonce taken out (they differ per page); a page that raised says what."""
    try:
        r = app.test_client().get("/gallery", base_url="http://" + host)
    except Exception as exc:  # noqa: BLE001 (a red row, not a stopped suite)
        return 500, f"raised {exc!r}"
    h = _re.sub(r'nonce="[^"]*"', 'nonce="N"', r.get_data(as_text=True))
    return r.status_code, _re.sub(r'data-skribl-csrf="[^"]*"', 'data-skribl-csrf="T"', h)


def _open_of(page):
    m = _re.search(r'<div class="skribl-gallery" id="skriblGallery"[^>]*>', page[1])
    if not m:
        return "no section"
    a = _re.search(r'data-skribl-open="([^"]*)"', m.group(0))
    return a.group(1) if a else None


_cplain = _gallery(_cards_host())
check("(setup) /gallery renders in a throwaway host, its section saying nothing of where a card opens",
      _cplain[0] == 200 and _open_of(_cplain) is None, f"{_cplain[0]}; {_open_of(_cplain)}")
_csame = {name: _gallery(app) == _cplain for name, app in (("answering None", _cards_host(lambda: None)),
                                                          ("answering nothing", _cards_host(lambda: "")))}
check("no card_url, an answer of None or of nothing: the Gallery is Skribl's own, byte for byte",
      all(_csame.values()), str(_csame))
_cpath = _gallery(_cards_host(lambda: "/drawings/__ID__"))
_cabs = _gallery(_cards_host(lambda: "https://site.example/d/__ID__?from=gallery"))
check("an address answered is on the section's root as given, a path on the site or an http(s) address, and"
      " nothing else in the page changes",
      _open_of(_cpath) == "/drawings/__ID__" and _open_of(_cabs) == "https://site.example/d/__ID__?from=gallery"
      and _cpath[1].replace(' data-skribl-open="/drawings/__ID__"', "", 1) == _cplain[1],
      f"{_open_of(_cpath)}; {_open_of(_cabs)}")
_cper = _cards_host(lambda: "/d/__ID__" if _request.host == "cards.example" else None)
_clater = _cards_host(later=lambda: "/d/__ID__")
check("asked per request (an answer for one address only: another gets none), set later with"
      " skribl.set_card_url(fn, app=app), and app-local (an app without one carries none)",
      _open_of(_gallery(_cper)) == "/d/__ID__" and _open_of(_gallery(_cper, "other.example")) is None
      and _open_of(_gallery(_clater)) == "/d/__ID__" and _open_of(_gallery(_cards_host())) is None,
      f"{_open_of(_gallery(_cper))}, {_open_of(_gallery(_cper, 'other.example'))}, {_open_of(_gallery(_clater))}")
_CWRONG = {"no __ID__": "/drawings/", "a script": "javascript:alert('__ID__')", "another site's //": "//elsewhere.example/__ID__",
           "a backslash": "/\\elsewhere.example/__ID__", "a space": "/d/ __ID__", "space around it": " /d/__ID__",
           "a number": 42, "a mapping": {"url": "/d/__ID__"}}
_cloud = {}
for _why, _ans in _CWRONG.items():
    _st, _h = _gallery(_cards_host(lambda _a=_ans: _a))
    _cloud[_why] = None if (_st == 500 and "card url" in _h) else f"{_st}: {_h[:80]}"
check("a wrong answer fails loudly on the first page that asks, saying what is wrong: " + ", ".join(_CWRONG),
      not any(_cloud.values()), str({k: v for k, v in _cloud.items() if v}))
try:
    skribl.set_card_url("/d/__ID__", app=_cards_host())
    check("a card_url that is not callable is refused when it is set", False)
except TypeError as exc:
    check("a card_url that is not callable is refused when it is set", True, str(exc))
check("it is a documented name: set_card_url in skribl.__all__, and init_skribl takes card_url",
      "set_card_url" in skribl.__all__ and callable(getattr(skribl, "set_card_url", None)))

print("\nWHAT IS PLAYED MOST — recent_plays(): the gallery's Hot, for a host's own list (recent_plays)")
# The Skribl site's Gallery (the map's step 3, Nov 14) lists the site's OWN
# posts, ranked Hot by plays in the last seven days: the gallery's Hot, which
# Skribl counts in skribl_views. A host may not query Skribl's tables, so
# Skribl hands the count over as a subquery the host joins to its own rows
# (skribl/describing.py, docs/INTEGRATION.md "What is played most, among your
# own posts"). Asked here as a host asks it: a table of the host's own, one
# query joining the two, against plays put in the views table at known times.
from datetime import datetime as _dt, timedelta as _td, timezone as _tz  # noqa: E402
from skribl.models import SkriblView  # noqa: E402

_hp_app, _hp_db = host_app("plays-host")
_hp = _hp_app.test_client()
_hids = [(_hp.post("/api/skribls", json=body(f"played-{k}")).get_json() or {}).get("id") for k in range(5)]
with _hp_app.app_context():
    _s = _hp_db.session
    _rowid = {p: _s.execute(sa.select(SkriblPost.id).where(SkriblPost.public_id == p)).scalar() for p in _hids}
    _now = _dt.now(_tz.utc)

    def _played(p, days_ago, n):
        """n plays of skribl p, `days_ago` days ago, each a client of its own."""
        for k in range(n):
            at = _now - _td(days=days_ago, minutes=k)
            _s.add(SkriblView(post_id=_rowid[p], viewer_hash=f"{p}-{days_ago}-{k}", day=at.strftime("%Y-%m-%d"), created_at=at))
    _played(_hids[0], 1, 3)          # three plays this week
    _played(_hids[1], 2, 1)          # one this week ...
    _played(_hids[1], 8, 5)          # ... and five eight days ago, outside the window
    _played(_hids[2], 6, 2)          # two, six days ago: inside it
    _s.commit()                      # _hids[3] and _hids[4]: never played
    _host = sa.Table("host_feed_rows", sa.MetaData(), sa.Column("id", sa.Integer, primary_key=True),
                     sa.Column("skribl_id", sa.String(32)), sa.Column("made", sa.Integer))
    _host.create(bind=_s.get_bind(), checkfirst=True)
    # The host's own rows: every skribl but _hids[4], which this host never posted.
    _s.execute(_host.insert(), [{"skribl_id": p, "made": k} for k, p in enumerate(_hids[:4])])
    _s.commit()
    _views_before = _s.execute(sa.select(sa.func.count(SkriblView.id))).scalar()

    def _ranked(as_of=None):
        plays = skribl.recent_plays(as_of=as_of) if as_of else skribl.recent_plays()
        hot = sa.func.coalesce(plays.c.plays, 0)
        return [tuple(r) for r in _s.execute(sa.select(_host.c.skribl_id, hot).outerjoin(plays, plays.c.skribl_id == _host.c.skribl_id)
                                             .order_by(hot.desc(), _host.c.made.desc())).all()]
    _now_rank = _ranked()
    _then_rank = _ranked(_now - _td(days=7, hours=12))
    _plain = skribl.recent_plays()
    _all = {r[0]: r[1] for r in _s.execute(sa.select(_plain.c.skribl_id, _plain.c.plays)).all()}
    _quiet = not (_s.new or _s.dirty or _s.deleted)
    _views_after = _s.execute(sa.select(sa.func.count(SkriblView.id))).scalar()
_listed = {i["id"]: i.get("views_recent") for i in (_hp.get("/api/skribls?sort=hot&limit=50").get_json() or {}).get("items", [])}
check("(setup) five skribls in a throwaway host, plays put in the views table at known times, and a table of the"
      " host's own naming four of them", all(_hids) and len(set(_hids)) == 5, str(_hids))
check("recent_plays() is a subquery a host joins to its own rows: plays in the last seven days, most first (three, two,"
      " one), five eight days ago counting for nothing, a skribl nobody played 0 (joined outer), the host's own"
      " order breaking a tie",
      _now_rank == [(_hids[0], 3), (_hids[2], 2), (_hids[1], 1), (_hids[3], 0)], f"{_now_rank}")
check("...counted as the gallery's own Hot counts them (GET /api/skribls?sort=hot's views_recent), skribl for skribl",
      all(_listed.get(p) == n for p, n in ((_hids[0], 3), (_hids[1], 1), (_hids[2], 2), (_hids[3], 0))),
      f"the gallery {[_listed.get(p) for p in _hids]}")
check("as_of holds the window's end where a host puts it (a scroll-through's moment): seven and a half days ago, the"
      " five plays of eight days ago are the window's, and this week's are not",
      _then_rank[0] == (_hids[1], 5) and all(n == 0 for _, n in _then_rank[1:]), f"{_then_rank}")
_mine = {p: n for p, n in _all.items() if p in _hids}      # the suite's other sections share the database
check("it lists only what was played (a row per skribl that has a play in the window, never a 0), and a skribl the"
      " host holds no row for never comes into the host's list",
      _mine == {_hids[0]: 3, _hids[1]: 1, _hids[2]: 2} and min(_all.values() or [0]) >= 1
      and _hids[4] not in [p for p, _ in _now_rank], f"{_mine}; every row {sorted(_all.values())}")
check("it reads only: nothing added, changed or deleted in the session, the views table as it was",
      _quiet and _views_before == _views_after, f"quiet {_quiet}; views {_views_before} -> {_views_after}")
check("it is a documented name: recent_plays in skribl.__all__, its docstring naming as_of",
      "recent_plays" in skribl.__all__ and "as_of" in (skribl.recent_plays.__doc__ or ""))

print("\nA PLAY A HOST SERVES — count_play(): counted as Skribl's own player's fetch counts one (count_play)")
# Blooby's two-hands draw-back plays Both from the site's own route, through
# the player's `api` seam, which Skribl's route never sees: its plays went
# uncounted (DECISIONS.md, "Draw back, two hands"). count_play is the one count
# Skribl's own fetch uses (skribl/views.py count_view), for a host's play.
# Asked here as a host asks it, inside its own request, and committed by it.
with _hp_app.test_request_context("/", environ_base={"REMOTE_ADDR": "203.0.113.41"}):
    _s = _hp_db.session
    _total = lambda p: int(_s.execute(sa.select(SkriblPost.views_total).where(SkriblPost.public_id == p)).scalar() or 0)
    _cp0 = _total(_hids[4])
    _cp1 = skribl.count_play(_hids[4])
    _cp2 = skribl.count_play(_hids[4])
    _s.commit()
    _cp_after = _total(_hids[4])
with _hp_app.test_request_context("/", environ_base={"REMOTE_ADDR": "203.0.113.42"}):
    _cp3 = skribl.count_play(_hids[4])
    _cp_none = skribl.count_play("NoSuchSkribl"), skribl.count_play(None)
    _hp_db.session.commit()
    _cp_other = _total(_hids[4])
    _rows_today = _hp_db.session.execute(sa.select(sa.func.count(SkriblView.id)).where(SkriblView.post_id == _rowid[_hids[4]])).scalar()
check("count_play counts a play of a post a host serves: a new client's is counted and moves its total, the same"
      " client again the same day is not, another client's is; a post there is none of counts nothing",
      _cp1 is True and _cp2 is False and _cp3 is True and _cp_none == (False, False)
      and _cp_after == _cp0 + 1 and _cp_other == _cp0 + 2 and _rows_today == 2,
      f"counted {[_cp1, _cp2, _cp3]}, none {_cp_none}; total {_cp0} -> {_cp_after} -> {_cp_other}; views today {_rows_today}")
check("it is a documented name: count_play in skribl.__all__, its docstring naming the player's api seam and viewer_id",
      "count_play" in skribl.__all__ and "`api`" in (skribl.count_play.__doc__ or "") and "viewer_id" in (skribl.count_play.__doc__ or ""))

print("\nA PERSON'S DRAFTS — list_drafts(): their saved drafts, for a host's page that is theirs alone (list_drafts)")
# The Skribl site's profile (its Drafts tab, the map's step 4, Nov 14) lists a
# person's drafts on a page of its own, each opening in the editor that made
# it. A host may not query Skribl's tables, so Skribl hands the list over, the
# one its editors' Your drafts shows (skribl/drafts.py, docs/INTEGRATION.md "A
# person's drafts on your own page"). Asked here as a host asks it: drafts
# saved through the editors' own API by two people of a throwaway host, the
# list read for one, and one opened at the editor's address with ?draft=<id>.
import base64 as _b64d, struct as _std, zlib as _zld  # noqa: E401,E402


def _thumb_png():
    """A whole PNG, as an editor's canvas makes its draft's small picture."""
    def chunk(t, d):
        return _std.pack(">I", len(d)) + t + d + _std.pack(">I", _zld.crc32(t + d) & 0xffffffff)
    rows = b"".join(b"\x00" + bytes([246, 242, 234]) * 8 for _ in range(6))
    raw = (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", _std.pack(">IIBBBBB", 8, 6, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", _zld.compress(rows)) + chunk(b"IEND", b""))
    return "data:image/png;base64," + _b64d.b64encode(raw).decode()


def _dpay(k):
    return {"version": 1, "strokeGroups": [3],
            "strokes": [{"x": 10 + i * 9 + k, "y": 20, "t": i * 30, "color": "#7c5cff", "size": 4} for i in range(3)]}


_dann, _dann_db = host_app("drafts-ann")
_dben, _ = host_app("drafts-ben")
_ca, _cb = _dann.test_client(), _dben.test_client()
_ip = {"REMOTE_ADDR": "192.0.2.91"}
_thumb = _thumb_png()
_first = (_ca.post("/api/drafts", json={"kind": "pad", "title": "Ann's snail", "payload": _dpay(0), "thumbnail": _thumb},
                   environ_base=_ip).get_json() or {}).get("id")
_flip = (_ca.post("/api/drafts", json={"kind": "flip", "title": "Ann's bike", "payload": _dpay(1), "thumbnail": _thumb},
                  environ_base=_ip).get_json() or {}).get("id")
_again = (_ca.put(f"/api/drafts/{_first}", json={"kind": "pad", "title": "Ann's snail", "payload": _dpay(2),
                                                  "thumbnail": _thumb}, environ_base=_ip).get_json() or {}).get("id")
_bens = (_cb.post("/api/drafts", json={"kind": "pad", "title": "Ben's own", "payload": _dpay(3)},
                  environ_base=_ip).get_json() or {}).get("id")
_dstmts = []


def _dgrab(conn, cursor, statement, *a):
    _dstmts.append(statement)


with _dann.app_context():
    _ds = _dann_db.session
    _ds.expire_all()
    sa.event.listen(_dann_db.engine, "before_cursor_execute", _dgrab)
    try:
        _listed = skribl.list_drafts("drafts-ann")
    finally:
        sa.event.remove(_dann_db.engine, "before_cursor_execute", _dgrab)
    _dquiet = not (_ds.new or _ds.dirty or _ds.deleted)
    try:
        skribl.list_drafts(None)
        _nobody = "listed"
    except Exception as exc:  # noqa: BLE001 -- the refusal is the answer
        _nobody = f"{type(exc).__name__} {getattr(exc, 'status', None)}"
with _dann.test_request_context("/"):
    from flask import url_for as _ud
    _open_at = _ud("skribl.skribl_editor", draft=_first)
    _flip_at = _ud("skribl.skribl_flip", draft=_flip)
_page = _ca.get(_open_at)
_page_text = _page.get_data(as_text=True)
_own = _ca.get(f"/api/drafts/{_first}")
_theirs = _cb.get(f"/api/drafts/{_first}")
check("(setup) Ann's two drafts and Ben's one, saved through the editors' own API, Ann's first saved again after her"
      " second", all((_first, _flip, _bens)) and _again == _first, f"{_first} {_flip} {_again} {_bens}")
check("list_drafts() is a person's own drafts, newest saved first (the one saved again first), each its id, kind,"
      " title, small picture, times and line (how long it took, read when it was saved: the Studio's, Dec 12), never"
      " its payload; nobody else's",
      [(d["id"], d["kind"], d["title"]) for d in _listed] == [(_first, "pad", "Ann's snail"), (_flip, "flip", "Ann's bike")]
      and all(set(d) == {"id", "kind", "title", "thumbnail", "sizeBytes", "createdAt", "updatedAt", "line"} for d in _listed)
      and [d["line"] for d in _listed] == [{"drawn": 60}, {"drawn": 60}]
      and all(d["thumbnail"] == _thumb for d in _listed) and _bens not in [d["id"] for d in _listed],
      json.dumps([{k: v for k, v in d.items() if k != "thumbnail"} for d in _listed]))
_dread = [x for x in _dstmts if "skribl_drafts" in x]
check("...and it reads only: one read of the drafts, their payloads never selected, nothing written, the session as"
      " it was",
      len(_dread) == 1 and "payload_json" not in _dread[0] and _dquiet
      and not any(x.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE")) for x in _dstmts),
      " | ".join(_dstmts)[:300])
check("...and asked for nobody it refuses, as the route answers 401: a page of drafts is somebody's own",
      _nobody == "DraftRejected 401", _nobody)
check("a draft opens at the editor that made it with ?draft=<id> (the editors' own hand-off): the Pad's address"
      " answers with the account's drafts on and the module that opens it, the draft is its author's to load, and"
      " anybody else's 404, the same as a missing one",
      _open_at == f"/skribl-pad?draft={_first}" and _flip_at == f"/flip?draft={_flip}" and _page.status_code == 200
      and "lib/savedrafts.js" in _page_text and "signedIn: true" in _page_text
      and _own.status_code == 200 and (_own.get_json() or {}).get("payload") == _dpay(2) and _theirs.status_code == 404,
      f"{_open_at} {_flip_at}; the Pad {_page.status_code}; Ann's {_own.status_code}, Ben asking {_theirs.status_code}")
check("it is a documented name: list_drafts in skribl.__all__, its docstring naming ?draft=<id> and the host's page",
      "list_drafts" in skribl.__all__ and "?draft=<id>" in (skribl.list_drafts.__doc__ or "")
      and "host" in (skribl.list_drafts.__doc__ or ""))

# ...AND HOW MANY ONE PERSON MAY KEEP (M4, Dec 19: the Skribl site's Studio says
# "92 of 100 drafts" from ten short of it): max_drafts(), the setting as a host's
# app has it, the default and one the site sets.
_md_was = os.environ.pop("SKRIBL_MAX_DRAFTS", None)
try:
    _md_default = skribl.max_drafts()
    os.environ["SKRIBL_MAX_DRAFTS"] = "12"
    _md_set = skribl.max_drafts()
finally:
    os.environ.pop("SKRIBL_MAX_DRAFTS", None)
    if _md_was is not None:
        os.environ["SKRIBL_MAX_DRAFTS"] = _md_was
check("max_drafts() is how many drafts one person may keep: 100, or what the site sets (SKRIBL_MAX_DRAFTS, 12 here)",
      _md_default == 100 and _md_set == 12, f"{_md_default} {_md_set}")
check("it is a documented name: max_drafts in skribl.__all__, its docstring naming the setting and a host's page",
      "max_drafts" in skribl.__all__ and "SKRIBL_MAX_DRAFTS" in (skribl.max_drafts.__doc__ or "")
      and "host" in (skribl.max_drafts.__doc__ or "").lower())

# ...AND ONE LET GO ONCE IT IS A POST (the Skribl site's Studio, its Release,
# Dec 12): drop_draft() in the host's own transaction, the person's own draft
# only. Asked as a host asks it, in its request's session: Ann's Flip let go,
# Ben's draft and one that is not there asked for too, then the session rolled
# back (the seam flushes; the host commits).
with _dann.app_context():
    _ds = _dann_db.session
    _gone = skribl.drop_draft("drafts-ann", _flip)
    _not_hers = skribl.drop_draft("drafts-ann", _bens)
    _no_such = skribl.drop_draft("drafts-ann", "no-such-draft")
    _after = [d["id"] for d in skribl.list_drafts("drafts-ann")]
    _ben_after = [d["id"] for d in skribl.list_drafts("drafts-ben")]
    _ds.rollback()
    _rolled = [d["id"] for d in skribl.list_drafts("drafts-ann")]
check("drop_draft() lets one of the person's own drafts go once it has become a post: True, and it is gone from"
      " their list; somebody else's draft or one not there, False, and nothing changes (Ben's stays)",
      _gone is True and _not_hers is False and _no_such is False and _flip not in _after and _first in _after
      and _bens in _ben_after, f"{_gone} {_not_hers} {_no_such}; Ann's {_after}; Ben's {_ben_after}")
check("...in the host's own transaction: it flushes and never commits (rolled back, the draft is there again)",
      _flip in _rolled and _first in _rolled, f"after the rollback {_rolled}")
check("it is a documented name: drop_draft in skribl.__all__, its docstring naming the host's transaction and a post",
      "drop_draft" in skribl.__all__ and "transaction" in (skribl.drop_draft.__doc__ or "")
      and "post" in (skribl.drop_draft.__doc__ or ""))

print("\nA PERSON WHO LEAVES — author_skribls() and delete_author(): everything of one author's")
# The Skribl site's delete page (Dec 16, B: the owner's "All yes"): every
# skribl Ann made, at every visibility, counted before anything goes; then all
# of it taken away with her drafts and her kept paper, in the host's own
# transaction. Ben's stay. Asked as a host asks them, then rolled back (the
# seam flushes; the host commits).
_lv = {v: (_ca.post("/api/skribls", json=dict(_dpay(5), title=f"Ann's {v}", visibility=v),
                     environ_base=_ip).get_json() or {}).get("id") for v in ("public", "unlisted", "private")}
_lv_ben = (_cb.post("/api/skribls", json=dict(_dpay(6), title="Ben's own", visibility="public"),
                    environ_base=_ip).get_json() or {}).get("id")
with _dann.app_context():
    _ds = _dann_db.session
    # Ann changes her public one, its version before kept whole (a draw-back
    # answered it): an earlier version is hers too, and goes with the newest.
    _lv_changed = skribl.replace_post(_lv["public"], dict(_dpay(7), title="Ann's public"), author_id="drafts-ann",
                                      keep_previous=True)
    _lv_newest, _lv_before = _lv_changed.public_id, _lv_changed.previous_id
    from skribl.yourpapers import save_paper as _keep_paper
    _lv_paper = _keep_paper("drafts-ann", _thumb, thumbnail=_thumb)["id"]
    _ds.commit()

    def _lv_count(table, who):
        return _ds.execute(sa.text(f"select count(*) from {table} where user_id = :u"), {"u": who}).scalar()
    _mine = skribl.author_skribls("drafts-ann")
    _listed_lv = {r[0]: r[1] for r in _ds.execute(sa.select(_mine.c.skribl_id, _mine.c.visibility)).all()}
    _ann_before = {t: _lv_count(t, "drafts-ann") for t in ("skribl_posts", "skribl_drafts", "skribl_papers")}
    _lv_gone = skribl.delete_author("drafts-ann")
    _ann_after = {t: _lv_count(t, "drafts-ann") for t in ("skribl_posts", "skribl_drafts", "skribl_papers")}
    _ben_after = {t: _lv_count(t, "drafts-ben") for t in ("skribl_posts", "skribl_drafts")}
    _ds.rollback()
    _ann_back = {t: _lv_count(t, "drafts-ann") for t in ("skribl_posts", "skribl_drafts", "skribl_papers")}
    _lv_refused = []
    for _fn in (skribl.author_skribls, skribl.delete_author):
        try:
            _fn(None)
            _lv_refused.append("taken")
        except ValueError:
            _lv_refused.append("ValueError")
check("(setup) Ann's three drawings (public, link-only, private), the public one changed with its version before kept,"
      " her paper, and Ben's own drawing", all(_lv.values()) and bool(_lv_ben) and bool(_lv_paper),
      f"{_lv} {_lv_ben} {_lv_paper}")
check("author_skribls() is every drawing one author made, at every visibility, the newest version of each (the one"
      " before a change is not a drawing of its own), nobody else's",
      _listed_lv == {_lv_newest: "public", _lv["unlisted"]: "unlisted", _lv["private"]: "private"}
      and _lv_before == _lv["public"] and _lv_before not in _listed_lv and _lv_ben not in _listed_lv,
      f"{json.dumps(_listed_lv)}; the version before {_lv_before}")
check("delete_author() takes all of it: her drawings (the version before the change too), her drafts and her kept"
      " paper, and answers how many; Ben's drawing and draft stay",
      _ann_before == {"skribl_posts": 4, "skribl_drafts": 2, "skribl_papers": 1}
      and _lv_gone == {"skribls": 3, "drafts": 2, "papers": 1}
      and _ann_after == {"skribl_posts": 0, "skribl_drafts": 0, "skribl_papers": 0}
      and _ben_after == {"skribl_posts": 1, "skribl_drafts": 1},
      f"before {_ann_before}; answered {_lv_gone}; after {_ann_after}; Ben's {_ben_after}")
check("...in the host's own transaction: it flushes and never commits (rolled back, all of hers is there again); and"
      " both refuse nobody (ValueError), never taking or listing everybody's",
      _ann_back == _ann_before and _lv_refused == ["ValueError", "ValueError"], f"{_ann_back}; {_lv_refused}")
check("they are documented names: author_skribls and delete_author in skribl.__all__, their docstrings naming every"
      " visibility, a page that is theirs alone, the drafts and papers, and the host's transaction",
      {"author_skribls", "delete_author"} <= set(skribl.__all__)
      and "every visibility" in (skribl.author_skribls.__doc__ or "") and "alone" in (skribl.author_skribls.__doc__ or "")
      and "draft" in (skribl.delete_author.__doc__ or "") and "paper" in (skribl.delete_author.__doc__ or "")
      and "never commits" in (skribl.delete_author.__doc__ or ""))

print("\nWHAT PEOPLE SHARED — shared_skribls(): everything a host's people shared, beside its own posts (shared_skribls)")
# The Skribl site's Gallery (Nov 14, the owner's "I thought gallery was only
# skribls (pad or flip)?") lists every drawing its people shared, in a post or
# not, in one order. A host may not query Skribl's tables, so Skribl hands the
# shared ones over as a subquery the host reads beside its own rows
# (skribl/describing.py, docs/INTEGRATION.md "Your people's drawings beside
# your own posts"). Asked here as a host asks it: skribls of three authors of
# a throwaway host, two sharing its people's prefix, in every visibility; a
# table of the host's own posts holding one of them; one order of both.
_sa_ids = {}
for _who, _rows in (("host:ann", (("ann-public-1", "public"), ("ann-link", "unlisted"), ("ann-private", "private"))),
                    ("host:bob", (("bob-waves", "public"), ("bob-withheld", "public"))),
                    ("host:ann", (("ann-public-2", "public"),)),
                    ("other:cy", (("cy-public", "public"),))):
    _app, _ = host_app(_who)
    _cl = _app.test_client()
    for _title, _vis in _rows:
        _sa_ids[_title] = (_cl.post("/api/skribls", json=body(_title, visibility=_vis)).get_json() or {}).get("id")
_sa_app, _sa_db = host_app("host:ann")
_sa_stmts = []


def _sa_grab(conn, cursor, statement, *a):
    _sa_stmts.append(statement)


with _sa_app.app_context():
    _s = _sa_db.session
    skribl.set_post_visibility(_sa_ids["bob-withheld"], "withheld", require_author=False)
    _s.commit()
    _sa_host = sa.Table("host_shared_posts", sa.MetaData(), sa.Column("id", sa.Integer, primary_key=True),
                        sa.Column("skribl_id", sa.String(32)), sa.Column("made_at", sa.DateTime(timezone=True)))
    _sa_host.create(bind=_s.get_bind(), checkfirst=True)
    # The host's own post holds ann-public-2, made when the skribl was.
    _a2 = skribl.describe_posts([_sa_ids["ann-public-2"]])[_sa_ids["ann-public-2"]]
    _s.execute(_sa_host.insert(), [{"skribl_id": _sa_ids["ann-public-2"],
                                    "made_at": _dt.fromisoformat(_a2["created_at"])}])
    _s.commit()
    _s.expire_all()
    sa.event.listen(_sa_db.engine, "before_cursor_execute", _sa_grab)
    try:
        def _rows(sub, *where):
            return [tuple(r) for r in _s.execute(sa.select(sub.c.skribl_id, sub.c.user_id, sub.c.title, sub.c.visibility)
                                                 .where(*where).order_by(sub.c.created_at)).all()]
        _everyone = skribl.shared_skribls()
        _cols = [c.name for c in _everyone.c]
        _all = _rows(_everyone, _everyone.c.skribl_id.in_([v for v in _sa_ids.values() if v]))
        _pre = skribl.shared_skribls(author_prefix="host:")
        _prefixed = _rows(_pre, _pre.c.skribl_id.in_([v for v in _sa_ids.values() if v]))
        _one = skribl.shared_skribls(author="host:bob")
        _bobs = _rows(_one, _one.c.skribl_id.in_([v for v in _sa_ids.values() if v]))
        _own = skribl.shared_skribls(author="host:ann", link_only=True)
        _anns = _rows(_own, _own.c.skribl_id.in_([v for v in _sa_ids.values() if v]))
        _found = _rows(_pre, _pre.c.title.ilike("%waves%"))
        # ONE ORDER: the host's own posts and the shared skribls no post of its
        # own holds, newest first, by time.
        _merged = [r[0] for r in _s.execute(sa.union_all(
            sa.select(_pre.c.skribl_id, _pre.c.created_at.label("at"))
            .where(_pre.c.skribl_id.notin_(sa.select(_sa_host.c.skribl_id)),
                   _pre.c.skribl_id.in_([v for v in _sa_ids.values() if v])),
            sa.select(_sa_host.c.skribl_id, _sa_host.c.made_at.label("at"))).order_by(sa.desc("at"))).all()]
        _sa_quiet = not (_s.new or _s.dirty or _s.deleted)
    finally:
        sa.event.remove(_sa_db.engine, "before_cursor_execute", _sa_grab)
    try:
        skribl.shared_skribls(link_only=True)
        _sa_nobody = "listed"
    except ValueError as exc:
        _sa_nobody = f"ValueError {exc}"
_I = _sa_ids
check("(setup) seven skribls in a throwaway host by three authors, two of them its people's (host:), in every"
      " visibility, one withheld by an operator; a table of the host's own posts holding one of them",
      all(_I.values()) and len(set(_I.values())) == 7, json.dumps(_I))
check("shared_skribls() is a subquery a host reads beside its own rows: its columns skribl_id, user_id, title,"
      " created_at and visibility, and the public ones alone (never unlisted, private or withheld)",
      _cols == ["skribl_id", "user_id", "title", "created_at", "visibility"]
      and _all == [(_I["ann-public-1"], "host:ann", "ann-public-1", "public"), (_I["bob-waves"], "host:bob", "bob-waves", "public"),
                   (_I["ann-public-2"], "host:ann", "ann-public-2", "public"), (_I["cy-public"], "other:cy", "cy-public", "public")],
      f"columns {_cols}; listed {[r[2] for r in _all]}")
check("...narrowed to the host's people by their ids' prefix (author_prefix), or to one author's (author)",
      [r[2] for r in _prefixed] == ["ann-public-1", "bob-waves", "ann-public-2"] and [r[2] for r in _bobs] == ["bob-waves"],
      f"prefixed {[r[2] for r in _prefixed]}; one author's {[r[2] for r in _bobs]}")
check("link_only, with an author, adds that author's link-only ones, for a page that is theirs alone (never private,"
      " withheld or anybody else's); without an author it is refused, so nobody's link-only skribls are listed to"
      " everybody",
      [(r[2], r[3]) for r in _anns] == [("ann-public-1", "public"), ("ann-link", "unlisted"), ("ann-public-2", "public")]
      and _sa_nobody.startswith("ValueError"), f"{[(r[2], r[3]) for r in _anns]}; without an author: {_sa_nobody}")
check("a host searches it by title, and reads it beside its own posts in one order: the shared ones no post of its own"
      " holds and its own posts, newest first, the skribl a post holds once",
      [r[2] for r in _found] == ["bob-waves"]
      and _merged == [_I["ann-public-2"], _I["bob-waves"], _I["ann-public-1"]],
      f"by title {[r[2] for r in _found]}; one order {[{v: k for k, v in _I.items()}.get(x, x) for x in _merged]}")
check("it reads only: nothing added, changed or deleted in the session, nothing written, and no payload ever selected",
      _sa_quiet and _sa_stmts and not any(x.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE")) for x in _sa_stmts)
      and not any("payload_json" in x for x in _sa_stmts),
      f"quiet {_sa_quiet}; {len(_sa_stmts)} statements; payload in {[x[:80] for x in _sa_stmts if 'payload_json' in x]}")
check("it is a documented name: shared_skribls in skribl.__all__, its docstring naming link_only and the host's own rows",
      "shared_skribls" in skribl.__all__ and "link_only" in (skribl.shared_skribls.__doc__ or "")
      and "SUBQUERY" in (skribl.shared_skribls.__doc__ or ""))

print("\nWHAT A DRAWING IS PAINTED ON — describe_posts reads two columns, the drawing only where one is NULL (ground, on_photo)")
# After v330 (the owner's "Yes to both, build them", Nov 14): a host's tile
# lays the box around a drawing in its own ground, and a drawing made on a
# photo keeps that photo at its sides. Skribl writes both as columns at
# post time (`ground`, `on_photo`), and describe_posts reads the columns; a
# post from before them (a NULL) is read from its drawing until `python -m
# skribl.backfill_ground` fills it in. Asked here as a host asks it: three
# skribls posted through a throwaway host's endpoint, their columns then set
# to say something the drawing does not, then to NULL, one at a time.
_PNG = ("data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR4nGNg+M8AAAMBAQAY3Y20"
        "AAAAAElFTkSuQmCC")
_gp_app, _gp_db = host_app("paint-host")
_gp = _gp_app.test_client()


def _painted_body(title, page, **top):
    return dict({"title": title, "visibility": "public",
                 "frames": [dict({"strokes": [], "strokeGroups": []}, **page)]}, **top)


_gpid = {k: (_gp.post("/api/skribls", json=b_).get_json() or {}).get("id") for k, b_ in (
    ("photo", _painted_body("on a photo", {"background": {"color": "#0d0f14"}, "photo": {"data": _PNG}})),
    ("plain", _painted_body("plain, on the Pad's dark", {"background": {"color": "#0D0F14"}})),
    ("snap", _painted_body("on the canvas its take began on", {"background": {"color": "#f6f2ea"}}, baseSnapshot=_PNG)))}
_GP_KEYS = ("photo", "plain", "snap")
with _gp_app.app_context():
    _s = _gp_db.session

    def _gp_cols():
        return {k: tuple(_s.execute(sa.text("SELECT ground, on_photo FROM skribl_posts WHERE public_id = :p"),
                                    {"p": _gpid[k]}).one()) for k in _GP_KEYS}

    def _gp_set(k, **cols):
        _s.execute(sa.text("UPDATE skribl_posts SET " + ", ".join(f"{c} = :{c}" for c in cols) + " WHERE public_id = :p"),
                   dict(cols, p=_gpid[k]))
        _s.commit()
        _s.expire_all()

    def _gp_told():
        d = skribl.describe_posts([_gpid[k] for k in _GP_KEYS])
        return {k: (d[_gpid[k]]["ground"], d[_gpid[k]]["on_photo"]) for k in _GP_KEYS if _gpid[k] in d}
    _gp_posted, _gp_first = _gp_cols(), _gp_told()
    # The columns say something the drawing does not.
    _gp_set("photo", ground="#123456", on_photo=False)
    _gp_set("plain", ground="", on_photo=True)
    _gp_set("snap", ground="#abcdef", on_photo=True)
    _gp_disagree = _gp_told()
    # NULL: posts from before the columns.
    for _k in _GP_KEYS:
        _gp_set(_k, ground=None, on_photo=None)
    _gp_null = _gp_told()
    # One NULL and the other kept: each column on its own.
    _gp_set("photo", ground=None, on_photo=False)
    _gp_set("plain", ground="#222222", on_photo=None)
    _gp_each = _gp_told()
    # A ROW WITH ITS COLUMNS NEVER READS ITS DRAWING: its payload made
    # unreadable (SQLite's json_extract raises on it), it is described from its
    # columns all the same; the same row with a column NULL, which has to read
    # it, cannot be described (the instrument, shown red on the tree).
    for _k in _GP_KEYS:
        _gp_set(_k, ground="#0d0f14", on_photo=True)
    _good_payload = _s.execute(sa.text("SELECT payload_json FROM skribl_posts WHERE public_id = :p"),
                               {"p": _gpid["photo"]}).scalar()
    _gp_set("photo", payload_json="not json {")
    try:
        _gp_unread = _gp_told()
    except Exception as exc:  # noqa: BLE001 -- a read of the drawing is this row's red
        _s.rollback()
        _gp_unread = f"{type(exc).__name__}: {str(exc).splitlines()[0][:100]}"
    _gp_set("photo", ground=None)
    try:
        _gp_must_read = repr(_gp_told())
    except Exception as exc:  # noqa: BLE001 -- the instrument's red: this one has to read the drawing
        _s.rollback()
        _gp_must_read = f"raised {type(exc).__name__}"
    _gp_set("photo", payload_json=_good_payload if isinstance(_good_payload, str) else json.dumps(_good_payload),
            ground="#0d0f14", on_photo=True)
    # A DRAWING FROM BEFORE JAN 1 says it is on a photo for the canvas its take began on (all three say so now): played, it is put right.
    _gp_plays = [_gp.get("/api/skribls/" + _gpid[k]).status_code for k in _GP_KEYS]
    _s.commit()
    _s.expire_all()
    _gp_played = {k: bool(v[1]) for k, v in _gp_cols().items()}
check("(setup) three skribls posted through a throwaway host's endpoint (on a photo, plain on the Pad's dark, and with"
      " the canvas its take began on, which is no photo), their columns written as posted, and described so",
      all(_gpid.values()) and _gp_posted == {"photo": ("#0d0f14", 1), "plain": ("#0d0f14", 0), "snap": ("#f6f2ea", 0)}
      and _gp_first == {"photo": ("#0d0f14", True), "plain": ("#0d0f14", False), "snap": ("#f6f2ea", False)},
      f"{_gpid}; columns {_gp_posted}; described {_gp_first}")
check("describe_posts answers from the columns: where a column says one thing and the drawing another, the column"
      " (\"\" no ground, None to a host; False and True as written)",
      _gp_disagree == {"photo": ("#123456", False), "plain": (None, True), "snap": ("#abcdef", True)},
      f"{_gp_disagree}")
check("...and where a column is NULL (a post from before them), from the drawing, as the player paints it: each"
      " column on its own (the ground from the drawing beside a picture kept, and the other way round)",
      _gp_null == {"photo": ("#0d0f14", True), "plain": ("#0d0f14", False), "snap": ("#f6f2ea", False)}
      and _gp_each == {"photo": ("#0d0f14", False), "plain": ("#222222", False), "snap": ("#f6f2ea", False)},
      f"NULL {_gp_null}; one NULL {_gp_each}")
check("...and a row with its columns never reads its drawing: its payload made unreadable, it is described from its"
      " columns all the same, where the same row with a column NULL cannot be (it has to read it)",
      _gp_unread == {"photo": ("#0d0f14", True), "plain": ("#0d0f14", True), "snap": ("#0d0f14", True)}
      and _gp_must_read.startswith("raised"),
      f"columns set: {_gp_unread}; a column NULL: {_gp_must_read}")
check("...and one that says it is on a photo and isn't, as the canvas a take began on had it say until Jan 1, is put right the"
      " next time it is played; one that is on a photo stays so",
      _gp_plays == [200, 200, 200] and _gp_played == {"photo": True, "plain": False, "snap": False}, f"{_gp_plays}; {_gp_played}")

print("\nWHAT TAKES UP THE ROOM — room_taken(): what each kind of thing Skribl keeps takes of the database (skribl/room.py)")
# The owner, Jan 1, of a page that said only how much the database holds: "How can I tell what takes up most of the room?"
from skribl.models import SkriblBase as _rm_base, SkriblPost as _rm_post  # noqa: E402
import skribl.room as _rm  # noqa: E402
with _gp_app.app_context():
    _s = _gp_db.session
    for _i, _song in enumerate((False, False, True)):
        _s.add(_rm_post(public_id=f"room{_i}", title="t", has_audio=_song, visibility="public",
                        payload_json={"frames": [{"strokes": [], "music": {"data": "x" * 400_000} if _song else None}]}))
    _s.commit()
    _rm_said = []

    def _rm_note(conn, cursor, statement, *rest):
        _rm_said.append(" ".join(statement.split()))
    sa.event.listen(_s.get_bind(), "before_cursor_execute", _rm_note)
    _rm_got = skribl.room_taken()
    sa.event.remove(_s.get_bind(), "before_cursor_execute", _rm_note)
    try:
        _rm_all = _s.execute(sa.text("SELECT sum(d.pgsize) FROM dbstat d JOIN sqlite_master m ON m.name = d.name WHERE m.tbl_name IN ("
                                     + ", ".join(f"'{t}'" for t in _rm_base.metadata.tables) + ")")).scalar()
    except Exception:  # noqa: BLE001 -- a SQLite built without it says nothing of its tables, and room_taken says so
        _s.rollback()
        _rm_all = None
    _rm_n = _s.query(_rm_post).filter(sa.func.coalesce(_rm_post.has_audio, sa.false()).is_(sa.false())).count()
    _rm_was = _rm._tables
    _rm._tables = lambda *a: 1 / 0
    _rm_cannot = skribl.room_taken()
    _rm._tables = lambda *a: {}
    _rm_cannot = [_rm_cannot, skribl.room_taken()]
    _rm._tables = _rm_was
_rm_by = {p["what"]: p for p in _rm_got}
check("it is a documented name, in INTEGRATION.md too: room_taken, by kind, naming no drawing and nobody",
      "room_taken" in skribl.__all__ and "`skribl.room_taken()`" in open(os.path.join(ROOT, "docs", "INTEGRATION.md"), encoding="utf-8").read() and "names no drawing and no person" in (_rm.__doc__ or ""))
check("every byte of Skribl's own tables is in one kind, the most of it first; a drawing with a song in it is apart from the rest,"
      " and counted", _rm_got == [] if _rm_all is None else
      sum(p["bytes"] for p in _rm_got) == _rm_all and [p["bytes"] for p in _rm_got] == sorted((p["bytes"] for p in _rm_got), reverse=True)
      and _rm_got[0]["what"] == "music" and _rm_by["music"]["count"] == 1 and _rm_by["music"]["bytes"] >= 400_000
      and _rm_by["drawings"]["count"] == _rm_n >= 2 and set(_rm_by) <= {"music", "drawings", "pictures", "drafts", "papers", "bloobs", "rest"},
      f"{_rm_got}; {_rm_all} in all")
check("...and no drawing is opened for it: the only look at one is at how long it is",
      bool(_rm_said) and all("payload_json" not in re.sub(r"(length|pg_column_size)\(skribl_posts\.payload_json\)", "", q) for q in _rm_said),
      " | ".join(_rm_said)[:400])
check("...and where the database can't say, it says nothing, and nothing breaks", _rm_cannot == [[], []], str(_rm_cannot))

print("\nA DRAWING A HOST BUILDS — line_of(): its line, as Skribl says a stored drawing's (line_of)")
# The Skribl site's two-hands draw-back (social/drawback.py) plays a drawing it
# builds from two (hers under his) and says that drawing's line, the scrubber's
# shape and its times, as Skribl would have stored it. Not a second definition:
# the very function that stores a drawing's line.
from skribl.validation import _payload_line as _stored_line  # noqa: E402
_lo_pts = [{"x": 10 + i, "y": 20 + (i % 7), "t": i * 40 + (900 if i == 30 else 0), "start": i in (0, 30)} for i in range(60)]
_lo = {"version": 2, "playbackMode": "replay", "pauseMode": "trim", "frames": [{"strokes": _lo_pts}]}
_lo_flip = {"version": 2, "playbackMode": "flip", "frames": [{"strokes": _lo_pts}, {"strokes": _lo_pts}]}
check("it is a documented name: line_of in skribl.__all__, its docstring naming describe_posts and a drawing a host"
      " builds itself",
      "line_of" in skribl.__all__ and "describe_posts" in (skribl.line_of.__doc__ or "")
      and "builds" in (skribl.line_of.__doc__ or ""))
check("line_of says what storing the drawing would have said (the drawn time, the replay's, the speed, the shape:"
      " a pause past the trim played as its cap, a step back in time as none), none for a Flip or for what is not a"
      " drawing",
      skribl.line_of(_lo) == _stored_line(_lo) and (skribl.line_of(_lo) or {}).get("play") == 57 * 40 + 250
      and (skribl.line_of(_lo) or {}).get("drawn") == 57 * 40 + 940
      and skribl.line_of(_lo_flip) is None and skribl.line_of(None) is None and skribl.line_of("x") is None,
      f"{skribl.line_of(_lo)}; flip {skribl.line_of(_lo_flip)}")

print("\nWHAT A GALLERY HOLDS — set_gallery_source(): a host's listing of many people's, never past what a link opens")
# The Skribl site's Gallery is its art posts, whose drawings Skribl holds
# unlisted; at the site's own address Skribl's Gallery holds the same
# (docs/SOCIAL-SITE.md section 86). The feed filter only narrows a listing of
# public drawings, so the host says what the listing holds instead.
_gs_app, _gs_db = host_app(31)
_gs_c = _gs_app.test_client()
_gs = {}
for _t, _v in (("gs-public", "public"), ("gs-unlisted", "unlisted"), ("gs-unlisted-2", "unlisted"),
               ("gs-private", "private")):
    _r = _gs_c.post("/api/skribls", json=body(_t, _v))
    _gs[_t] = (_r.get_json() or {}).get("id")
with _gs_app.app_context():
    # A held state, as a host's own create sets one (the site's drawn letters): written straight to the row.
    _gs_db.session.execute(sa.text("update skribl_posts set visibility = 'letter' where public_id = :p"),
                           {"p": _gs["gs-unlisted-2"]})
    _gs_db.session.commit()


def _gs_listing(app, path="/api/skribls?limit=100"):
    got = app.test_client().get(path).get_json() or {}
    return {i["id"] for i in got.get("items", [])}


_gs_named = [_gs["gs-unlisted"], _gs["gs-private"], _gs["gs-unlisted-2"]]
_gs_none = _gs_listing(_gs_app)
_gs_wide, _ = host_app(31, gallery_source=lambda viewer: SkriblPost.public_id.in_(_gs_named))
_gs_said_none, _ = host_app(31, gallery_source=lambda viewer: None)
_gs_narrow, _ = host_app(31, gallery_source=lambda viewer: SkriblPost.public_id.in_(_gs_named),
                         feed_filter=lambda q, viewer: q.filter(SkriblPost.public_id != _gs["gs-unlisted"]))
_gs_asked = []
_gs_author_app, _ = host_app(31, gallery_source=lambda viewer: _gs_asked.append(viewer) or SkriblPost.id < 0)
_gs_by_author = _gs_listing(_gs_author_app, "/api/skribls?limit=100&user_id=31")
check("unset, a listing of many people's holds the public drawings alone, as it always has",
      _gs["gs-public"] in _gs_none and not ({_gs["gs-unlisted"], _gs["gs-private"], _gs["gs-unlisted-2"]} & _gs_none),
      f"{sorted(_gs_none & set(_gs.values()))}")
check("a gallery source says what it holds instead: the unlisted drawing it names is listed, and the public one it"
      " does not name is not",
      _gs_listing(_gs_wide) == {_gs["gs-unlisted"]}, f"{sorted(_gs_listing(_gs_wide))}")
check("...never past what a link opens: a private drawing and a held state it names are not listed (the guard is"
      " Skribl's, whatever the predicate says)",
      not ({_gs["gs-private"], _gs["gs-unlisted-2"]} & _gs_listing(_gs_wide)),
      f"{sorted(_gs_listing(_gs_wide))}")
check("...None from it is Skribl's own rule, public alone",
      _gs_listing(_gs_said_none) == {i for i in _gs_none}, f"{sorted(_gs_listing(_gs_said_none) ^ _gs_none)}")
check("...the feed filter still narrows after it",
      _gs_listing(_gs_narrow) == set(), f"{sorted(_gs_listing(_gs_narrow))}")
check("...one author's listing is that author's, never the source's (it is not asked)",
      _gs["gs-unlisted"] in _gs_by_author and _gs["gs-private"] in _gs_by_author and _gs_asked == [],
      f"listed {len(_gs_by_author)}, asked {_gs_asked}")
check("...app-local: the app without it keeps its own listing beside one with it",
      _gs_listing(_gs_app) == _gs_none and _gs_listing(_gs_wide) == {_gs["gs-unlisted"]})
try:
    skribl.set_gallery_source("not callable", app=_gs_app)
    _gs_refused = False
except TypeError:
    _gs_refused = True
check("...a source that is not callable is refused, and it is a documented name (skribl.__all__; init_skribl's"
      " gallery_source=, which every app above was built with)",
      _gs_refused and "set_gallery_source" in skribl.__all__)

print("\nWHERE A HOST'S PEOPLE POST — set_post_target(): Skribl's own editor pages, posting on the host's site")
# The Skribl site's own app at blooby.app (docs/SOCIAL-SITE.md section 86):
# the Pad and Flip on their own pages there post on the site. Unset, or None,
# Skribl's own Post as it is, byte for byte; a wrong answer raises.
_pt_words = {k: "w " + k for k in ("art", "post", "line", "post_line", "button", "busy", "untitled", "signin_title",
                                   "signin_line", "signin_button", "signin_how", "signin_new", "keep")}
_pt_words["refused"] = {"limited": "slow down", "failed": "did not go"}
_UNSET_PT = object()
_pt_good = {"signed_in": True, "post_url": "/site/posts", "token": {"header": "X-Site-CSRF", "value": "tok"},
            "signin_url": "/site/signin?next=/skribl-pad", "add_url": "/site/?make=handed", "words": _pt_words}


def _pt_page(answer=_UNSET_PT, path="/skribl-pad"):
    """The page as sent, its nonce taken out (it differs per page); a page
    that raised says what, in the test host, where a wrong answer raises."""
    app, _ = host_app(41, **({} if answer is _UNSET_PT else {"post_target": lambda: answer}))
    app.testing = True
    try:
        r = app.test_client().get(path)
    except (ValueError, TypeError) as exc:   # a wrong answer raises, and that is the row
        return type(exc).__name__ + (" named" if str(exc).startswith("post target") else " unnamed"), str(exc)[:160]
    return r.status_code, _re.sub(r'nonce="[^"]*"', 'nonce="N"', r.get_data(as_text=True))


_pt_plain = _pt_page()[1]
_pt_none_st, _pt_none = _pt_page(None)
_pt_in_st, _pt_in = _pt_page(_pt_good)
_pt_out_st, _pt_out = _pt_page(dict(_pt_good, signed_in=False))
_pt_flip_st, _pt_flip = _pt_page(_pt_good, "/flip")
_pt_compose_st, _pt_compose = _pt_page(_pt_good, "/skribl-pad?compose=1")
check("unset, or answered None, the Pad is Skribl's own, byte for byte (no answer on the page, no sheet signed out)",
      _pt_none_st == 200 and _pt_none == _pt_plain and "skriblPostTarget" not in _pt_plain,
      f"{_pt_none_st}, same page: {_pt_none == _pt_plain}")
check("answered, the Pad and Flip carry it as data, never run, with its two scripts; the sheet wears the host's pill",
      _pt_in_st == 200 and _pt_flip_st == 200
      and all('<script type="application/json" id="skriblPostTarget">' in p and "lib/posttarget.js" in p
              and "lib/handoff.js" in p and 'id="postAs"' in p for p in (_pt_in, _pt_flip))
      and '"post_url": "/site/posts"' in _pt_in,
      f"{_pt_in_st} {_pt_flip_st}")
check("...signed out, its sheet is the sign-in, in the host's words, its address the host's",
      _pt_out_st == 200 and "is-signin" in _pt_out and "w signin_title" in _pt_out and "w keep" in _pt_out
      and 'href="/site/signin?next=/skribl-pad"' in _pt_out and "is-signin" not in _pt_in,
      f"{_pt_out_st}")
check("...never on a page in a host's composer: the target is not asked there",
      _pt_compose_st == 200 and "skriblPostTarget" not in _pt_compose)
_pt_words_in = [_pt_page(dict(_pt_good, bloob=v), p)[1] for v in (True, False) for p in ("/skribl-pad", "/flip")]
check("...a host whose posts take a drawing's own words says so, and only then does the sheet ask who they are for; the rest are told they stay",
      ['id="postItsBloob"' in p for p in _pt_words_in + [_pt_in, _pt_flip, _pt_plain]] == [True, True] + [False] * 5
      and ["Your Bloob stays with you" in p for p in _pt_words_in + [_pt_in, _pt_flip, _pt_plain]] == [False, False] + [True] * 5
      and _pt_words_in[2] == _pt_in,
      json.dumps(['id="postItsBloob"' in p for p in _pt_words_in]))
_pt_bad = {
    "an unknown key": dict(_pt_good, extra=1),
    "bloob not a bool": dict(_pt_good, bloob="yes"),
    "a key missing": {k: v for k, v in _pt_good.items() if k != "add_url"},
    "another site's address": dict(_pt_good, post_url="//elsewhere.example/posts"),
    "a full address": dict(_pt_good, signin_url="https://elsewhere.example/signin"),
    "a header Skribl cannot send": dict(_pt_good, token={"header": "X Bad", "value": "t"}),
    "words that are not strings": dict(_pt_good, words=dict(_pt_words, art=3)),
    "no failed word": dict(_pt_good, words=dict(_pt_words, refused={"limited": "x"})),
    "signed_in not a bool": dict(_pt_good, signed_in="yes"),
}
_pt_raised = {k: _pt_page(v)[0] for k, v in _pt_bad.items()}
check("a wrong answer raises on the first page that asks (an unknown or missing key, another site's or a full"
      " address, a header Skribl cannot send, words that are not strings, no word for a failure)",
      all(v in ("ValueError named", "TypeError named") for v in _pt_raised.values()), json.dumps(_pt_raised))
try:
    skribl.set_post_target("not callable", app=_gs_app)
    _pt_refused = False
except TypeError:
    _pt_refused = True
check("...a target that is not callable is refused, and it is a documented name (skribl.__all__, init_skribl's"
      " post_target=)", _pt_refused and "set_post_target" in skribl.__all__)

print("\nWHERE A PERSON'S STUDIO IS — set_studio(): the Pad's and Flip's ☰, on their own pages")
# The Skribl site's Studio (docs/SOCIAL-SITE.md section 112; the owner's
# "Yes", Dec 12: "The Pad's way in: the Library tile becomes Studio", then
# "Yes to you": in Safari at blooby.app too). Unset, or None, the Pad and
# Flip are Skribl's own, byte for byte; answered, the ☰'s Library tile is the
# person's Studio, in Skribl's own app too and over a brand's own place for
# a person's drawings; never asked in a host's composer; a wrong answer
# raises. Where the tile leads, signed in and out, is verify_studio's 12.
_ST_ASKED = []


def _st_host(answer, brand=None):
    """A brand host (as above) whose studio answers `answer`, noting each ask."""
    a = _brand_host(brand)

    def where():
        _ST_ASKED.append(_request.full_path)
        return answer

    skribl.set_studio(where, app=a)
    return a


def _st_page(app, route):
    """The page as sent, its nonce taken out, as _page above (whose name a later
    section takes for a response)."""
    r = app.test_client().get(route, base_url="http://brand.example")
    return r.status_code, _re.sub(r'nonce="[^"]*"', 'nonce="N"', r.get_data(as_text=True))


def _st_tile(html, lid):
    """The ☰'s Library tile as sent: the studio's, with the Pad's nib, or not."""
    return bool(_re.search(r'<a href="/site/studio" class="menu-tile" id="' + lid + r'" aria-label="Your Studio"'
                           r' data-studio-tile><svg class="nib-ic" [^>]*>.*?</svg><span>Studio</span></a>', html, _re.S))


_LIDS = {"/skribl-pad": "postedItem", "/flip": "miPosted"}
_st_none = _st_host(None)
_same_st = {r: _st_page(_st_none, r) == _plain_sent[r] for r, _, _ in _EDITORS}
check("unset, or answered None, the Pad and Flip are Skribl's own, byte for byte: the ☰'s Library tile as it was",
      all(_same_st.values()) and all('aria-label="Your Skribl Library"' in _plainp[r][1]
                                     and "data-studio-tile" not in _plainp[r][1] for r, _, _ in _EDITORS),
      json.dumps(_same_st))
_st_good = _st_host({"href": "/site/studio"})
_st_seen = {}
for _route, _mode, _sw in _EDITORS:
    _st, _h = _st_page(_st_good, _route)
    _st_seen[_mode] = {"sent": _st, "tile": _st_tile(_h, _LIDS[_route]),
                       "no library": 'aria-label="Your Skribl Library"' not in _h,
                       "in the app": _st_tile(_st_page(_st_good, _route + "?app=1")[1], _LIDS[_route])}
check("answered, the Pad's and Flip's ☰ has Studio where the Library was: the host's address, the Pad's nib,"
      " \"Your Studio\" aloud, each editor's id kept; in Skribl's own app (?app=1) too",
      all(v == {"sent": 200, "tile": True, "no library": True, "in the app": True} for v in _st_seen.values()),
      json.dumps(_st_seen))
_st_branded = _st_host({"href": "/site/studio"}, brand=_for_host(_PLACES))
_st_over = {_mode: {"tile": _st_tile(_h, _LIDS[_route]), "no host page": "<span>Your page</span>" not in _h,
                    "gallery kept": "Everyone’s art on Example" in _h}
            for _route, _mode, _sw in _EDITORS for _h in [_st_page(_st_branded, _route)[1]]}
check("...over a brand's own place for a person's drawings (brand.py `library`): the Studio, the brand's"
      " Gallery row kept", all(all(v.values()) for v in _st_over.values()), json.dumps(_st_over))
_ST_ASKED.clear()
_st_comp = {r: _st_page(_st_good, r + "?compose=1") for r, _, _ in _EDITORS}
check("...never asked on a page in a host's composer, where the menu has no Library tile",
      not _ST_ASKED and all(st == 200 and "data-studio-tile" not in h for st, h in _st_comp.values()),
      f"asked: {_ST_ASKED}")
_st_bad = {
    "not a mapping": "/site/studio",
    "an unknown key": {"href": "/site/studio", "label": "Studio"},
    "no address": {},
    "another site's address": {"href": "//elsewhere.example/studio"},
    "a full address": {"href": "https://elsewhere.example/studio"},
    "a quote in its address": {"href": '/site/studio" onclick="y'},
}
_st_raised = {}
for _k, _v in _st_bad.items():
    try:
        _st_host(_v).test_client().get("/skribl-pad", base_url="http://brand.example")
        _st_raised[_k] = "sent"
    except (ValueError, TypeError) as exc:
        _st_raised[_k] = type(exc).__name__ + (" named" if str(exc).startswith("studio") else " unnamed")
check("a wrong answer raises on the first page that asks, naming the studio (not a mapping, an unknown key, no"
      " address, another site's or a full address, a quote in it)",
      all(v in ("ValueError named", "TypeError named") for v in _st_raised.values()), json.dumps(_st_raised))
try:
    skribl.set_studio("not callable", app=_st_none)   # (_plain is a name a later section takes)
    _st_refused = False
except TypeError:
    _st_refused = True
check("...one that is not callable is refused, and it is a documented name (skribl.__all__)",
      _st_refused and "set_studio" in skribl.__all__)

print("\nWHERE SKRIBL MOVED — set_moved(): a browser on Skribl's own pages sent on to the same page at the new address")
# THE DEMO'S ADDRESS POINTS TO BLOOBY.APP (the owner's yes, Dec 13, to the Pad
# mock's table; skribl/moved.py). Answered, the top, the Pad, Flip, the
# Library and the Gallery send a browser on (302, the path and query kept);
# never Skribl's own app, a composer's page, a drawing's link page or the API.
# Unanswered, byte for byte as before.


def _mv_host(resolver):
    a = _brand_host()
    if resolver is not None:
        skribl.set_moved(resolver, app=a)
    return a


_MV = {"href": "https://new.example", "name": "new.example"}
_mv = _mv_host(_for_host(_MV, "old.example"))
_mv_sent = {}
for _p in ("/skribl-pad?draft=AAAA", "/flip", "/library", "/gallery"):
    _r = _mv.test_client().get(_p, base_url="http://old.example")
    _mv_sent[_p] = [_r.status_code, _r.headers.get("Location")]
_mv_kept = {}
for _p in ("/skribl-pad?app=1", "/skribl-pad?compose=1", "/s/AAAAAAAAAAA", "/api/skribls?limit=1"):
    _r = _mv.test_client().get(_p, base_url="http://old.example")
    _mv_kept[_p] = _r.status_code
_mv_cl = _mv.test_client()
_mv_cl.get("/skribl-pad?app=1", base_url="http://old.example")          # Skribl's own app: its visit's cookie
_mv_kept["the app's Flip, after"] = _mv_cl.get("/flip", base_url="http://old.example").status_code
_mv_new = _mv.test_client().get("/skribl-pad", base_url="http://new.example")
check("answered, Skribl's own pages there send a browser on to the same page at the new address, the path and query"
      " kept (302): the Pad, Flip, the Library and the Gallery",
      all(v == [302, "https://new.example" + p] for p, v in _mv_sent.items()), json.dumps(_mv_sent))
check("...never Skribl's own app (its start, and Flip after it in the same visit), a composer's page, a drawing's"
      " link page or the API, which answer there as ever; and an address it does not answer for is as it was",
      all(v != 302 for v in _mv_kept.values()) and _mv_kept["/skribl-pad?app=1"] == 200
      and _mv_kept["the app's Flip, after"] == 200 and _mv_new.status_code == 200,
      json.dumps({"kept": _mv_kept, "the new address": _mv_new.status_code}))
_mv_app = _mv_host(_for_host(dict(_MV, bring="/studio", line="Your work waits there."), "old.example"))
_mv_note = _strip(_mv_app.test_client().get("/skribl-pad?app=1", base_url="http://old.example"))
_mv_plain_note = _strip(_mv.test_client().get("/skribl-pad?app=1", base_url="http://old.example"))
check("in Skribl's own app there, the note says where Skribl lives now and the host's line, and offers Bring my drawings"
      " where the host says where they are received (`bring`); without it, Take me there",
      _mv_note[0] == 200 and 'Skribl lives at new.example now' in _mv_note[1] and 'Your work waits there.' in _mv_note[1]
      and 'data-bring="1"' in _mv_note[1] and '>Bring my drawings</button>' in _mv_note[1]
      and 'id="movingItem"' in _mv_note[1]
      and 'data-bring=""' in _mv_plain_note[1] and '>Take me there</button>' in _mv_plain_note[1],
      json.dumps({"with bring": _mv_note[0], "plain": _mv_plain_note[0]}))
check("unanswered, the Pad is byte for byte as with no seam at all",
      _strip(_mv_host(lambda: None).test_client().get("/skribl-pad", base_url="http://old.example"))
      == _strip(_brand_host().test_client().get("/skribl-pad", base_url="http://old.example")))
_mv_raised = {}
for _k, _v in (("not a mapping", "https://new.example"), ("an unknown key", dict(_MV, extra=1)),
               ("no name", {"href": "https://new.example"}), ("a path after the address", dict(_MV, href="https://new.example/pad")),
               ("no scheme", dict(_MV, href="new.example")), ("a name too long", dict(_MV, name="x" * 61)),
               ("a bring that is not a path", dict(_MV, bring="https://elsewhere.example/in")),
               ("a line too long", dict(_MV, line="x" * 141))):
    try:
        _mv_host(lambda v=_v: v).test_client().get("/skribl-pad", base_url="http://old.example")
        _mv_raised[_k] = "sent"
    except (ValueError, TypeError) as exc:
        _mv_raised[_k] = type(exc).__name__ + (" named" if str(exc).startswith("moved") else " unnamed")
check("a wrong answer raises on the first page that asks, naming it (not a mapping, an unknown key, no name, a path"
      " after the address, no scheme, a name too long, a bring that is not a path, a line too long)",
      all(v in ("ValueError named", "TypeError named") for v in _mv_raised.values()), json.dumps(_mv_raised))
# PACKING SPENDS A POST'S SLOT (moving.pack parks what it is handed, and anybody
# can say they are Skribl's own app: ?app=1): past the posting limit it is
# refused, and a packing refused for its contents gives its slot back.
_pk_app, _pk_db = host_app("packer")
skribl.set_moved(lambda: {"href": "https://new.example", "name": "new.example", "bring": "/studio"}, app=_pk_app)
_pk_app.config["SKRIBL_RATE_MAX_POSTS"] = 1
_pk_cl, _pk_ip = _pk_app.test_client(), {"REMOTE_ADDR": "10.77.0.9"}
_pk_draft = {"kind": "pad", "title": "Kept on the phone", "payload": _dpay(7)}
_pk = [_pk_cl.post("/api/moving?app=1", json={"posts": [], "drafts": []}, environ_base=_pk_ip).status_code,
       _pk_cl.post("/api/moving?app=1", json={"posts": [], "drafts": [_pk_draft]}, environ_base=_pk_ip).status_code,
       _pk_cl.post("/api/moving?app=1", json={"posts": [], "drafts": [_pk_draft]}, environ_base=_pk_ip).status_code,
       _pk_app.test_client().post("/api/moving", json={"posts": [], "drafts": [_pk_draft]},
                                  environ_base={"REMOTE_ADDR": "10.77.0.10"}).status_code]
check("packing in Skribl's own app there spends a post's slot: one with nothing that can come is refused and gives its"
      " slot back, the next packs, and past the posting limit it is refused; outside the app, there is nothing to pack for",
      _pk == [400, 200, 429, 404], json.dumps(_pk))
try:
    skribl.set_moved("not callable", app=_mv)
    _mv_refused = False
except TypeError:
    _mv_refused = True
check("...one that is not callable is refused, and it is a documented name (skribl.__all__)",
      _mv_refused and "set_moved" in skribl.__all__)

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
