"""Skribl's three tables, and the session seam.

Decoupled from flask_sqlalchemy deliberately. These models used to be declared
on a module-level `db = SQLAlchemy()` that Skribl owned, which meant a host
application with its own `db` would have had TWO SQLAlchemy instances: two
MetaData objects, two sessions, and no shared transaction — so a Skribl post
could commit while the host's feed row rolled back.

They are now plain SQLAlchemy 2.0 declarative models on a base Skribl owns, and
the SESSION is injected. The host calls `bind_session(lambda: db.session)` with
its own session and gets one transaction across both sets of tables. Standalone,
app.py does exactly the same thing with the only SQLAlchemy instance in the tree.

`SkriblBase.metadata` is exported so a host can create or migrate these tables
with its own tooling (Alembic included) without importing Flask.
"""
import inspect
import json
import os
import weakref
from datetime import datetime, timezone
from urllib.parse import urlsplit

from flask import current_app

from .core import MAX_CAPTION_CHARS, MAX_REPORT_NOTE_CHARS, MAX_TITLE_CHARS
from sqlalchemy import (Boolean, CheckConstraint, Column, DateTime,
                        ForeignKey, ForeignKeyConstraint, Index, Integer, JSON,
                        LargeBinary, SmallInteger, String, Text, and_)
from sqlalchemy import event
from sqlalchemy.types import TypeDecorator
from sqlalchemy.orm import DeclarativeBase


class _QueryProperty:
    """`Model.query`, backed by the injected session.

    flask_sqlalchemy provides this and the codebase (and the harness) used it
    throughout. Keeping it means the query sites read the same as before while
    resolving through whatever session the host owns, instead of a SQLAlchemy
    instance Skribl controls. Plain `session().query(Model)` works identically
    and is what new code should prefer.
    """

    def __get__(self, obj, cls):
        return session().query(cls)


class SkriblBase(DeclarativeBase):
    """Declarative base for Skribl's tables only — never the host's."""

    query = _QueryProperty()


class RateEvent(SkriblBase):
    """Shared-store rate limiting, so quotas survive a deploy and are shared across
    workers. (Review #13)

    The in-memory limiter is per-process: N gunicorn workers meant N independent
    quotas, and a deploy reset them all. This table is the same limiter backed by
    the database the app already has — no Redis, no new infrastructure.

    The key is a SALTED HASH of the client identity, never the raw IP: rate
    limiting does not need to know who anyone is, and storing addresses in a
    posts database is a privacy cost with no operational benefit.

    Concurrency: reservation is insert-then-count, which is NOT a database
    constraint — no unique index or CHECK enforces "at most N active slots".
    What makes it correct on PostgreSQL is a TRANSACTION-SCOPED ADVISORY LOCK
    keyed on the client identity (`pg_advisory_xact_lock`, see
    ratelimit._rate_reserve_post): requests sharing an identity serialise, so
    the count each one runs is taken with no other reservation for that identity
    in flight, while unrelated posters never contend. It releases on commit or
    rollback, including if the process dies mid-request. On SQLite it is a no-op
    because writes are already serialised by the single-writer lock.

    Without it the failure was not over-admission but the opposite: twelve
    concurrent posts against a quota of two all inserted before any count ran,
    every request saw 12 > 2, every request withdrew, and ZERO were admitted.
    SQLite hid that completely. (Review round 7, #5)

    VERIFIED ON POSTGRESQL ACROSS PROCESSES since v211 — `verify_postgres.py`
    runs four real gunicorn WORKER PROCESSES against live PostgreSQL, releases
    twelve requests through a barrier against a quota of two, and asserts both
    no over-admission (exactly two post rows) and no under-admission (the quota
    was actually used), with worker PIDs compared before and after so a respawn
    cannot mask the result. It holds for THAT configuration only — one
    PostgreSQL version, default isolation, gunicorn's default worker model, one
    burst, no induced failures — and the suite prints that scope itself.

    This docstring used to end "Verified under SQLite and threads; NOT yet
    verified on PostgreSQL across processes", and used to deny that any advisory
    lock existed — both written before the fix above and never revisited. An
    outside reviewer of the v224 archive read them, took them at face value, and
    filed a MEDIUM finding asking for a test that already existed, against a
    mechanism described as weaker than it is. Stale prose does not just mislead
    a reader — it spends a reviewer's attention on work already done, and it
    understated a security-relevant guarantee. `verify_docs.py` now gates this
    claim against the assertion that proves it, and scans this file to do it.

    Crash window (CLOSED in v122): the slot is still written before the post row,
    but as state='pending'. Pending rows only count while they are younger than
    RATE_PENDING_TTL, so a process killed between the two commits costs the client
    that TTL rather than the full hour. A slot is promoted to 'committed' only
    after the post row is durable, which makes "only committed posts spend a slot"
    true beyond the short reservation window. (Review round 7, #6)

    Cost: with this backend every ATTEMPT is a database write, so a malformed
    request flood becomes a write flood. The table is capped by cleanup, not by
    admission. An edge limiter remains preferable for raw flood protection.
    (Review round 7, #7)
    """
    __tablename__ = "skribl_rate_events"

    id = Column(Integer, primary_key=True)
    bucket = Column(String(16), nullable=False)          # 'posts' | 'attempts'
    key_hash = Column(String(64), nullable=False)
    created_at = Column(DateTime(timezone=True), nullable=False,
                        default=lambda: datetime.now(timezone.utc))
    # 'pending' until the post row commits, then 'committed'. A pending row that
    # is never resolved — because the process was killed between the two commits —
    # stops counting after RATE_PENDING_TTL instead of holding a slot for the full
    # hour. That closes the crash window described below. (Review round 7, #6)
    state = Column(String(10), nullable=False, default="committed")

    # Two indexes for two different access patterns: per-key counting, and the
    # time-ordered cleanup sweep, which the composite index does not serve
    # because it does not lead with created_at. (Review round 7, #8)
    __table_args__ = (
        Index("ix_rate_bucket_key_time", "bucket", "key_hash", "created_at"),
        Index("ix_rate_created_at", "created_at"),
        # A third value would count as neither pending nor committed: it would
        # hold no quota slot and never be cleaned up as one.
        CheckConstraint("state IN ('pending', 'committed')", name="ck_rate_state"),
    )


# A host may add visibility states without a Skribl migration (see
# SkriblPost.visible_to). Unknown states fail CLOSED, so a host that means one
# of its own to be readable installs a policy saying so. Returning None defers
# to the built-in rules, which keeps the host's policy to just its own states.
_VISIBILITY_POLICY = None


_POLICY_UNSET = object()   # app-local sentinel: "no per-app choice made"


def set_visibility_policy(fn, app=None):
    """Install `fn(post, viewer_id) -> True | False | None`, or None to clear.

    With `app`, the policy is APP-LOCAL — stored in app.extensions["skribl"],
    seen only by requests of that application — which is what a process
    mounting two Skribl apps needs: one host's 'draft' rules must not decide
    the other host's posts (outside review, P1: runtime seams app-local for
    both registration APIs; init_skribl(visibility_policy=...) routes here).
    Without `app`, this sets the process-wide default exactly as before, which
    every existing caller and the single-app deployment keep relying on. An
    app-local policy, including an explicit app-local None, shadows the
    module default.
    """
    global _VISIBILITY_POLICY
    if fn is not None and not callable(fn):
        raise TypeError("visibility policy must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["visibility_policy"] = fn
        return
    _VISIBILITY_POLICY = fn


#: Extra visibility states a host has taught this application about. The model
#: deliberately has no DB CHECK constraint so a host can add "draft",
#: "moderated" or "scheduled" without a Skribl migration — but until v224 the
#: CREATE API rejected anything outside VISIBILITIES, so the documented
#: extensibility only worked for rows the host wrote itself. Outside review #7
#: called that contradiction, correctly. This is the seam that resolves it.
_EXTRA_VISIBILITIES = ()


def set_visibility_values(values, app=None, *, held=()):
    """Widen the set of visibility strings POST /api/skribls will accept.

    Same app-local shape as set_visibility_policy: with `app`, only that
    application sees them. Skribl's own three are always accepted and cannot be
    removed — narrowing the built-ins would change what an existing payload
    means, which is not an extension.

    A host adding a state is also taking on what it MEANS: visible_to() decides
    reads through the visibility policy, and the built-in feed lists only
    "public". A custom state is invisible to the feed unless the host also
    installs a feed filter (see set_feed_filter).

    HELD STATES (`held`, a few of `values`): states only the host's own code
    sets. Skribl's HTTP create refuses them as it refuses a state nobody
    taught it, and an author can neither set a post into one nor out of one
    (set_post_visibility, PATCH /api/skribls/<id>), as with "withheld"; the
    host's in-process create_post and an operator (require_author=False)
    still can. For a state whose readers the host decides and an author must
    not widen: the site's drawn letters ("letter"), whose drawing a written-
    back letter shares with the other person, so its author making it public
    would publish somebody else's letter.
    """
    vals = tuple(str(v) for v in (values or ()))
    held = tuple(str(v) for v in (held or ()))
    if not set(held) <= set(vals):
        raise ValueError(f"held visibility values {sorted(set(held) - set(vals))} must be among the values given")
    for v in vals:
        # 16 because that is String(16) on SkriblPost.visibility. A longer
        # value would be accepted here and then truncated or rejected by the
        # database at INSERT — a configuration error surfacing as a 500 on
        # somebody's first post rather than at the line that made it.
        if not v or len(v) > 16:
            raise ValueError(
                f"visibility value {v!r} must be 1-16 characters — the column "
                "holding it is String(16)")
    if app is not None:
        app.extensions.setdefault("skribl", {})["visibility_values"] = vals
        app.extensions["skribl"]["visibility_held"] = held
        return
    global _EXTRA_VISIBILITIES, _HELD_VISIBILITIES
    _EXTRA_VISIBILITIES = vals
    _HELD_VISIBILITIES = held


#: The host's held states (set_visibility_values' `held`), process-wide.
_HELD_VISIBILITIES = ()


def visibility_held():
    """The visibility strings only the host's own code sets (`held`)."""
    held = _HELD_VISIBILITIES
    try:
        from flask import current_app
        local = current_app.extensions.get("skribl", {}).get("visibility_held", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            held = local
    except (ImportError, RuntimeError):
        pass
    return tuple(held or ())


def visibility_values():
    """Every visibility string this application accepts on create."""
    extra = _EXTRA_VISIBILITIES
    try:
        from flask import current_app
        local = current_app.extensions.get("skribl", {}).get(
            "visibility_values", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            extra = local
    except (ImportError, RuntimeError):
        pass
    return tuple(SkriblPost.VISIBILITIES) + tuple(extra or ())


#: A host-supplied SQL predicate for the FEED, applied inside the query.
_FEED_FILTER = None


def set_feed_filter(fn, app=None):
    """Install `fn(query, viewer_id) -> query` for GET /api/skribls.

    WHY THIS EXISTS AND WHY IT IS SQL. visible_to() — and through it the host's
    visibility policy — guards the payload endpoint, the player page, the share
    card and the media endpoint. It did NOT guard the feed, which filtered on
    the visibility COLUMN alone. A host policy that denies a viewer therefore
    still disclosed the post's existence, title, caption, author id, timestamp
    and public id through the listing (outside review #3).

    The fix cannot be "run the policy over the rows we fetched": the feed is
    keyset-paginated, so dropping rows after the fact returns short pages,
    makes `next_cursor` describe a row the viewer never saw, and turns "no
    results" into an ambiguity between "end of feed" and "everything on this
    page was denied". Authorization that pages correctly has to be part of the
    query. The host contributes a predicate; Skribl composes it.

    The callable receives the SQLAlchemy query with Skribl's own visibility
    filter already applied, and must return a query. Raising is not caught:
    a broken feed filter should fail loudly, not fall back to showing
    everything.

    WHICH LISTING IT IS (after v330, for a host's mute). A filter that names
    an `author` parameter, `fn(query, viewer_id, author=None)`, is also told
    the one author the listing is narrowed to: the author of a profile's
    listing (GET /api/skribls?user_id=, a Gallery section's `author`) or of
    list_public_posts(author=), and None for a listing of many people's (the
    gallery, a search, list_public_posts with `authors` or `author_prefix`).
    A host leaves somebody out of the second and not the first: what comes
    to the viewer goes quiet, and the page they went to stays (the Skribl
    site's mute). A filter written for two arguments is called as before
    (apply_feed_filter).
    """
    if fn is not None and not callable(fn):
        raise TypeError("feed filter must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["feed_filter"] = fn
        return
    global _FEED_FILTER
    _FEED_FILTER = fn


def feed_filter():
    try:
        from flask import current_app
        local = current_app.extensions.get("skribl", {}).get(
            "feed_filter", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            return local
    except (ImportError, RuntimeError):
        pass
    return _FEED_FILTER


def _names_author(fn):
    """Whether a feed filter names an `author` parameter (set_feed_filter,
    "WHICH LISTING IT IS"): by its signature, never by trying a call."""
    try:
        p = inspect.signature(fn).parameters.get("author")
    except (TypeError, ValueError):
        return False
    return p is not None and p.kind in (p.POSITIONAL_OR_KEYWORD, p.KEYWORD_ONLY)


def apply_feed_filter(query, viewer_id, author=None):
    """`query` through the host's feed filter, or as it is with none
    installed: `fn(query, viewer_id)`, and to a filter that names it, the
    listing's one author too (`author=`; None for a listing of many
    people's). Every listing asks through here, so each tells the filter the
    same thing."""
    fn = feed_filter()
    if fn is None:
        return query
    if _names_author(fn):
        return fn(query, viewer_id, author=author)
    return fn(query, viewer_id)


#: What a listing of many people's drawings holds, where a host says so
#: (set_gallery_source); None is Skribl's own rule, public alone.
_GALLERY_SOURCE = None

#: The only visibilities a host's gallery source may widen to: what anybody
#: holding a drawing's link can already see. Never "private", a state a host
#: holds (the site's drawn letters) or one Skribl withheld.
GALLERY_SOURCE_VISIBILITIES = ("public", "unlisted")


def set_gallery_source(fn, app=None):
    """Install `fn(viewer_id) -> a SQL predicate on SkriblPost, or None`, for
    the listing of many people's drawings (GET /api/skribls without a
    `user_id`: the Gallery, its search, a host's feed of everybody's).

    WHY. A host whose own pages decide what everybody is shown wants Skribl's
    Gallery at its address to hold the same drawings: the Skribl site's
    Gallery is its art posts, whose drawings Skribl holds "unlisted", shown by
    link (the site's map, part three, decision 9; docs/SOCIAL-SITE.md section
    86). The feed filter cannot say so: it narrows a listing that holds the
    public drawings alone. A gallery source says what the listing holds IN
    PLACE OF that rule.

    WHAT IT MAY HOLD. The host's predicate is always ANDed with the drawing
    being public or unlisted (GALLERY_SOURCE_VISIBILITIES): what anybody with
    its link can already open. A private drawing, a held state or a withheld
    one is never listed, whatever the predicate says. The feed filter and the
    visibility policy still apply after it, as to the listing without one, so
    a block or a mute still narrows it, viewer by viewer.

    None from `fn`, or no `fn`: Skribl's own rule, public alone. It is asked
    per request, so one application can list a host's drawings at one
    address and Skribl's own at another (the site: where it is at the top of
    its own domain; the demo's own name keeps Skribl's Gallery as it is).
    One author's listing (`user_id`) is never asked: it is that author's.
    App-local with `app`, as set_feed_filter."""
    if fn is not None and not callable(fn):
        raise TypeError("gallery source must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["gallery_source"] = fn
        return
    global _GALLERY_SOURCE
    _GALLERY_SOURCE = fn


def gallery_source():
    try:
        from flask import current_app
        local = current_app.extensions.get("skribl", {}).get(
            "gallery_source", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            return local
    except (ImportError, RuntimeError):
        pass
    return _GALLERY_SOURCE


def gallery_holds(viewer_id):
    """What a listing of many people's drawings holds, as a predicate on
    SkriblPost: the host's gallery source, guarded (public or unlisted), or
    Skribl's own rule (public)."""
    fn = gallery_source()
    pred = fn(viewer_id) if fn is not None else None
    if pred is None:
        return SkriblPost.visibility == "public"
    return and_(pred, SkriblPost.visibility.in_(GALLERY_SOURCE_VISIBILITIES))


#: A host-supplied author serialiser. Skribl knows a user_id and nothing else.
_AUTHOR_RESOLVER = None


def set_author_resolver(fn, app=None):
    """Install `fn(user_id) -> dict` to describe a post's author.

    The API used to return {"id": <real id>, "username": "demo-user"} for every
    post in every deployment (outside review #8) — a literal left from the demo,
    contradicting the real id beside it. Skribl has no user table and cannot
    invent a name, so the honest default is to return the id alone and let the
    host add what it knows.

    `id` IS NOT OVERRIDABLE. Whatever the resolver returns, the id in the
    response stays the user_id Skribl stored on the post. It is the value the
    host's own visibility policy is handed and the value it wrote; letting a
    display-name lookup silently change it would make the identifier in the
    response mean something different from the identifier the authorization
    decisions used. A host that wants to publish a different handle adds its
    own key for it.
    """
    if fn is not None and not callable(fn):
        raise TypeError("author resolver must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["author_resolver"] = fn
        return
    global _AUTHOR_RESOLVER
    _AUTHOR_RESOLVER = fn


class UserId(TypeDecorator):
    """Text, coerced at the database boundary in BOTH directions.

    WHY A TYPE AND NOT A HELPER AT EACH CALL SITE. The first attempt at this
    normalised in create_post, visible_to, the deletion check and the listing
    filter — every path Skribl controls. verify_privacy failed anyway, and the
    reason is the one that matters: a host can construct `SkriblPost(user_id=1)`
    directly, and the suites do. On SQLite, whose column types are advisory, the
    integer 1 then goes in and comes back OUT as the integer 1, so `visible_to(1)`
    compared 1 against the string "1" and the author could not read their own
    private post.

    A TypeDecorator has no such gap. `process_bind_param` normalises everything
    on the way in, whoever wrote it and however; `process_result_value`
    normalises on the way out, which also repairs rows that predate this change
    on a backend that stored them as integers. There is one conversion and it
    cannot be forgotten.

    None passes through untouched at both ends: it means "nobody is signed in",
    which is not an identity and must never become the string "None".
    """

    impl = String(255)
    cache_ok = True

    def process_bind_param(self, value, dialect):
        return None if value is None else str(value)

    def process_result_value(self, value, dialect):
        return None if value is None else str(value)


def normalise_user_id(value):
    """The one place a host's user id becomes Skribl's.

    Every comparison in this package is equality against `SkriblPost.user_id`,
    and that column is text — so an integer host passing 42 and a query string
    carrying "42" have to arrive at the same value or ownership silently stops
    matching. Normalising in ONE function rather than at each call site is the
    same reasoning `_authorised_post` uses for the lookup: two places that
    convert are two places that can drift.

    None stays None. It means "nobody is signed in", which is not an identity
    and must never become the string "None".
    """
    return None if value is None else str(value)


def author_dict(user_id):
    """{"id": ...} plus whatever the host's resolver adds."""
    fn = _AUTHOR_RESOLVER
    try:
        from flask import current_app
        local = current_app.extensions.get("skribl", {}).get(
            "author_resolver", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            fn = local
    except (ImportError, RuntimeError):
        pass
    out = {"id": user_id}
    if fn is not None:
        extra = fn(user_id)
        if isinstance(extra, dict):
            out.update(extra)
            out["id"] = user_id      # authoritative — see the docstring
    return out



#: A host-supplied link back to where a skribl was posted. Skribl knows a
#: public id and nothing of the host's posts.
_SOURCE_RESOLVER = None

#: Longer than any post address a host makes; a longer string is not one.
SOURCE_URL_MAX = 2048


def set_source_resolver(fn, app=None):
    """Install `fn(public_ids) -> {public_id: url}` to say where skribls were posted.

    THE OTHER HALF OF "ONE SKRIBL, TWO DOORS" (FUTURE 6ah). A skribl added to
    a post on the host's site is the host's to point back to: the host keeps
    the public id on its own post (examples/host_app's Post.skribl_id), so the
    host is the one that knows the post. Skribl has no table of the host's
    posts and does not invent one, the same answer as set_author_resolver's.
    The listing and GET /api/skribls/<id> then carry `"source": {"url": ...}`,
    and a page of skribls can say "From a post" and link to it; a skribl made
    in the app has none, and the key is left out.

    ONE CALL FOR A PAGE OF THEM, with every public id on it. A host's natural
    resolver is a SELECT on its own posts, and the authors' memo
    (routes._attach_authors) cannot help here: tiles share authors, but every
    tile is its own skribl, so a call per id would be a query per tile. With
    the page's ids at once it is one `WHERE skribl_id IN (...)`. Ids the host
    does not know are simply absent from what it returns.

    Return only what any viewer of the listing may follow: the listing is
    public. Only an http(s) URL or a path on the site is passed on, because
    whatever the resolver returns is put in front of every viewer as a link
    (sources_for).
    """
    if fn is not None and not callable(fn):
        raise TypeError("source resolver must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["source_resolver"] = fn
        return
    global _SOURCE_RESOLVER
    _SOURCE_RESOLVER = fn


def _safe_source_url(url):
    """The address as given if it is safe to put behind a link, else None.

    An absolute http(s) URL, or a path on the site. Not a scheme the browser
    would run (javascript:, data:), not protocol-relative (//host), and not a
    path a browser reads as protocol-relative: it turns a backslash into a
    slash in a web address, so /\\host is //host. No whitespace or control
    characters anywhere, which a URL never needs and a smuggled one does.
    """
    if not isinstance(url, str):
        return None
    u = url.strip()
    if not u or len(u) > SOURCE_URL_MAX or any(
            c == "\\" or c.isspace() or ord(c) < 32 or ord(c) == 127 for c in u):
        return None
    try:
        parts = urlsplit(u)
    except ValueError:
        return None
    absolute = parts.scheme.lower() in ("http", "https") and bool(parts.netloc)
    local = not parts.scheme and not parts.netloc and u.startswith("/") and not u.startswith("//")
    return u if (absolute or local) else None


def sources_for(public_ids):
    """{public_id: {"url": ...}} for those the host says were posted, safe ones only."""
    fn = _SOURCE_RESOLVER
    try:
        from flask import current_app
        local = current_app.extensions.get("skribl", {}).get(
            "source_resolver", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            fn = local
    except (ImportError, RuntimeError):
        pass
    ids = [i for i in dict.fromkeys(public_ids) if i]
    if fn is None or not ids:
        return {}
    got = fn(ids)
    if not isinstance(got, dict):
        return {}
    out = {}
    for pid in ids:
        url = _safe_source_url(got.get(pid))
        if url:
            out[pid] = {"url": url}
    return out


#: Whose name stands on a drawing that has words, on its own link page
#: (set_signature_resolver): the process-wide answer.
_SIGNATURE_RESOLVER = None


def set_signature_resolver(fn, app=None):
    """Install `fn(public_id) -> None | dict`: its maker's name, as it is
    written, for the corner of a drawing that has words on its back, asked by
    the page its link opens, for whoever may read them (docs/INTEGRATION.md,
    "Their maker's name, in place of the tabs"). On your own pages you hand the
    same to skribl_inline as `signed`, and need none of this. `fn(None)` is
    whoever is looking, as they would sign one they are making now: the Post
    sheet's picture has it.

    Skribl keeps an author's id and nothing of who they are, so a name is the
    host's, and so is whether there is one: None, or nothing set, and the page
    has the paper's two tabs. With `app`, for that application alone."""
    if fn is not None and not callable(fn):
        raise TypeError("signature resolver must be callable or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["signature_resolver"] = fn
        return
    global _SIGNATURE_RESOLVER
    _SIGNATURE_RESOLVER = fn


def _signature_resolver():
    try:
        local = current_app.extensions.get("skribl", {}).get("signature_resolver", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            return local
    except RuntimeError:          # no application here: the process-wide one
        pass
    return _SIGNATURE_RESOLVER


def names_given():
    """Whether the host gives names at all: what How it works says of a
    drawing's words turns on it (helppages.py)."""
    return _signature_resolver() is not None


def signed_for(public_id):
    """The host's answer for this drawing (set_signature_resolver), or None;
    of None, for one being made now."""
    fn = _signature_resolver()
    got = fn(public_id) if fn is not None else None
    return got if isinstance(got, dict) and got.get("d") else None


#: Where the Gallery's cards open, per request (set_card_url): the
#: process-wide answer, for an app with none of its own.
_CARD_URL = None

#: What a host's address for a card holds in place of the drawing's id.
CARD_ID = "__ID__"


def set_card_url(fn, app=None):
    """Install `fn() -> None | str`: where a card of the Gallery opens, asked
    in the request (docs/INTEGRATION.md, "Where a Gallery card opens").

    A HOST BORROWS SKRIBL; SKRIBL NEVER NEEDS A HOST. A drawing shown in a
    host's frame may have a page there (its post, its comments) that Skribl
    knows nothing of, so the host says, per request, with whatever the
    request carries (its own pages, say, and not Skribl's): an address with
    __ID__ where the drawing's public id goes, as an http(s) address or a
    path on the site. The Gallery section then opens it from anywhere on a
    card that is the card's own (its title, its words, its time, the space
    between them), from its ⋯ (Open, and the link Copy link and Share give),
    and its title is a link to it. Answering None, or with nothing set, is
    Skribl's own Gallery as it was: a card opens nothing but its drawing, and
    its ⋯ opens Skribl's player page in a new tab.

    With `app`, for that application alone; without, for every application
    in the process that has none of its own (one app per process only)."""
    if fn is not None and not callable(fn):
        raise TypeError("card url must be a callable answering an address, or None")
    if app is not None:
        app.extensions.setdefault("skribl", {})["card_url"] = fn
        return
    global _CARD_URL
    _CARD_URL = fn


def page_card_url():
    """This request's address for a card, checked; or None for Skribl's own.
    Called by the Gallery section's macro (as `skribl_card_url()`, the
    template global init_skribl adds), once a page.

    FAILS LOUDLY, as a brand does: an answer that is not a string, holds no
    __ID__, or is not an address Skribl can put behind a link (a script, a
    protocol-relative //, a backslash, a space) raises on the first page that
    asks, rather than leaving every card on it opening nothing or somewhere
    else. The host wrote it, so it is told."""
    fn = _CARD_URL
    try:
        local = current_app.extensions.get("skribl", {}).get("card_url", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            fn = local
    except RuntimeError:          # no application here: the process-wide one
        pass
    if fn is None:
        return None
    got = fn()
    if got is None or got == "":
        return None
    if not isinstance(got, str):
        raise TypeError(f"card url: answer None or an address, not {type(got).__name__}")
    if CARD_ID not in got:
        raise ValueError(f"card url: the address holds {CARD_ID} where the drawing's id goes. Got {got!r}.")
    if got != got.strip() or _safe_source_url(got) is None:
        raise ValueError("card url: an http(s) address or a path on this site, starting with '/', with no "
                         f"space or backslash in it. Got {got!r}.")
    return got


def _visibility_policy():
    try:
        from flask import current_app
        local = current_app.extensions.get("skribl", {})                            .get("visibility_policy", _POLICY_UNSET)
        if local is not _POLICY_UNSET:
            return local
    except (ImportError, RuntimeError):
        pass
    return _VISIBILITY_POLICY


class SkriblDraft(SkriblBase):
    """A draft saved to the author's ACCOUNT (v316, owner: "save skribl drafts,
    not on my machine as a file", so a drawing made today can be opened from a
    host's composer tomorrow and added to a post).

    NOT A POST. A draft is never public, never listed, has no share link and no
    player: it is read and written by its owner only, and routes answer 404 for
    anybody else's exactly as for one that does not exist. `payload_json` is the
    EDITOR's own draft serialisation (Pad's serializeSkribl, Flip's
    serializeFlip), the same object a .skribl backup file holds, so opening a
    draft is the path opening a backup already takes. Media stays inline: a
    draft is bounded by the same payload checks a post is, and by
    SKRIBL_MAX_DRAFTS per author.
    """
    __tablename__ = "skribl_drafts"

    id = Column(Integer, primary_key=True)
    public_id = Column(String(32), unique=True, nullable=False, index=True)
    user_id = Column(UserId, nullable=False, index=True)
    kind = Column(String(8), nullable=False)             # 'pad' | 'flip'
    title = Column(String(MAX_TITLE_CHARS), nullable=False)
    payload_json = Column(JSON, nullable=False)
    thumbnail = Column(Text, nullable=True)              # small data:image/jpeg
    # Its line, for a list that never reads the drawing (the Studio's, Dec 12):
    # {"drawn", "sittings", "over"}, as a post's line says them; NULL for a Flip
    # and for a draft saved before (drafts.py _draft_line).
    line_json = Column(Text, nullable=True)
    size_bytes = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)
    updated_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        Index("ix_skribl_drafts_user_updated", "user_id", "updated_at"),
    )


def _line_of(raw):
    """SkriblPost.line_json read back for the listing: the dict, or None.

    A row the column could not parse -- hand-edited, truncated -- reads as no
    summary rather than failing the whole page of the feed it sits in."""
    if not raw:
        return None
    try:
        v = json.loads(raw)
    except (TypeError, ValueError):
        return None
    return v if isinstance(v, dict) else None


class SkriblPost(SkriblBase):
    __tablename__ = "skribl_posts"

    id = Column(Integer, primary_key=True)
    public_id = Column(String(32), unique=True, nullable=False, index=True)
    # OPAQUE TEXT, NOT AN INTEGER, and the change was forced by the docs being
    # right while the schema was not. `current_user_id` is documented as
    # "a callable returning your user id" and the worked example passes the
    # host's native `current_user.id` straight through — but this column was
    # Integer, so a host using UUIDs, ULIDs, an OAuth subject, an LDAP DN or
    # any other textual identifier failed at flush, and the listing endpoint
    # coerced `?user_id=` with int() and 400'd before it ever queried. An audit
    # of v278 put it plainly: do not leave the API generic while the schema is
    # not.
    #
    # Text is the right side to settle on for an INTEGRATION LIBRARY. Skribl
    # never does arithmetic on this value, never sorts by it and never joins to
    # a users table it does not own — it only ever compares it for equality.
    # An integer host loses nothing: 42 stores as "42" and compares equal to
    # "42", because every boundary normalises with str() (see creation.py and
    # models.author_dict). A textual host gains the ability to integrate at all.
    #
    # 255 because that is long enough for a UUID (36), a ULID (26), a JWT
    # subject, or an email, and short enough to index on every backend without
    # a prefix length.
    user_id = Column(UserId, nullable=True)
    # Widths come from core so the API check, the editors' maxlength and the
    # column cannot drift apart again — see the note there.
    title = Column(String(MAX_TITLE_CHARS), nullable=False)
    caption = Column(String(MAX_CAPTION_CHARS), nullable=True)
    payload_json = Column(JSON, nullable=False)
    has_audio = Column(Boolean, default=False, nullable=False)
    # WHICH EDITOR MADE IT, and how many pages -- denormalised at post time from
    # the same payload has_audio comes from, for the same reason: the listing
    # defers payload_json deliberately (9.75 ms against 1.04 ms, measured), so a
    # tile cannot look. Without these the gallery showed neither pen nor book
    # and there was no way to tell a Flip from a replay .
    #
    # NULLABLE, and null means "written before this column existed and not yet
    # backfilled", not "unknown kind". The migration backfills every existing
    # row; a null that survives it renders as nothing rather than as a guess --
    # the same rule the row's own has_audio follows.
    kind = Column(String(8), nullable=True)
    pages = Column(Integer, nullable=True)
    # HOW BIG THE DRAWING IS, for the same reason and on the same terms (v309).
    # A tile shows the share CARD until somebody presses play, and the card
    # contains the drawing with its own ground around it -- so a 4:3 drawing
    # rendered a picture inside a plate inside a tile, with 110px of card
    # either side ("fix the share card bands"). The client can crop the
    # card back to the drawing, lib/sharecard.js drawingRect() being the
    # arithmetic, but only if it knows the drawing's shape.
    #
    # NULLABLE, and null is honest: `canvasSize` is optional in a payload and
    # a Skribl authored before Pad had a size picker has none at all. A null
    # renders as the band crop the tile used before this column, never as a
    # guessed 4:3 -- which would frame the picture wrongly rather than framing
    # it widely.
    canvas_w = Column(Integer, nullable=True)
    canvas_h = Column(Integer, nullable=True)
    # THE IN-POST LINE (v322), for the same reason and on the same terms: a
    # post in a feed says "Drawn in 15 sec · watching at 1×" under the drawing,
    # over a scrubber in the drawing's shape, before anybody presses play --
    # and the listing defers the payload. Compact JSON, written once at post
    # time by validation._payload_line, which says what each field is and
    # which player function it ports. ONE column for the line rather than one
    # per number, because a host passes it to the macro as one argument.
    #
    # NULLABLE, and null is honest: a Flip's line counts pages (`pages`, above),
    # and a post from before this column has none until skribl/backfill_line.py
    # reaches it. The line then says what it can without it.
    line_json = Column(Text, nullable=True)
    # WHAT THE DRAWING IS PAINTED ON (after v330, Nov 14), for the same reason
    # and on the same terms: a host's tile lays the box around a drawing in its
    # own ground, and a drawing made on a photo keeps that photo at its
    # sides (describe_posts). Both were read out of the payload by the database
    # on every page of a feed, and on PostgreSQL every path read re-parses the
    # whole drawing (measured: 80-260 ms a page for the ground's two reads,
    # 310-425 ms with the picture's). Written once at post time from the
    # payload by the player's own rules (validation._payload_ground and
    # _payload_on_photo).
    #
    # `ground` is "#rrggbb", or "" when the drawing has none a page could use.
    # `on_photo` is whether it is made on a photo (its first page's). One from
    # before Jan 1 may say so for the canvas a take began on: its next play
    # puts that right (routes.py).
    #
    # NULLABLE, and null means "not read yet": a post from before these columns
    # is read from its drawing by describe_posts until skribl/backfill_ground.py
    # reaches it. "" is an answer (no ground), and so is False.
    ground = Column(String(7), nullable=True)
    on_photo = Column(Boolean, nullable=True)
    # WHAT IT SHOWS, FOR SOMEBODY WHO CAN'T SEE IT (telling.py, the one place
    # that knows; the owner's Yes to "Describe a drawing", Dec 30). Heard with
    # the drawing wherever it is, and never shown.
    #
    # `told` is the few words its maker wrote, None where nobody has.
    # `inks` is what it knows by itself, the colors it is drawn in, the most of
    # it first: "black pink purple", "" for none. Written at post time for the
    # line's own reason (a feed never reads a drawing). Null means "not looked
    # yet": a post from before the column, which the next play of it fills in,
    # the drawing being in hand then (routes.py get_skribl); until it has, it
    # says how long it took and no colors.
    told = Column(Text, nullable=True)
    inks = Column(String(80), nullable=True)

    @property
    def line(self):
        """Everything the line under the post needs before its payload: line_json,
        whether it has sound, and a Flip's page count. The listing's `line`, and
        what a host passes the macro as `line_info`. Never None: a post with no
        line_json still knows whether it is silent and how many pages it has."""
        v = _line_of(self.line_json) or {}
        v["sound"] = bool(self.has_audio)
        if self.kind == "flip" and self.pages and int(self.pages) > 1:
            v["pages"] = int(self.pages)
        return v

    # PLAYS, COUNTED (v304). One per client per post per day -- the rows in
    # skribl_views are the record and this is their running total, kept on
    # the post so a listing can show it without a join. server_default so
    # the migration can add it NOT NULL to a populated table.
    views_total = Column(Integer, nullable=False, default=0, server_default="0")
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)

    # Visibility, for a host that renders feeds. Deliberately a small closed set
    # rather than a boolean, because "not in the feed" and "not reachable by link"
    # are different products: an unlisted Skribl is exactly how sharing works
    # today (anyone with the URL can watch it, but it is nobody's timeline), and
    # collapsing that into public/private would break existing share links.
    #   public   — listed in feeds, reachable by link
    #   unlisted — NOT listed, reachable by link. v131's effective behaviour.
    #   private  — listed to nobody, reachable only by its author
    # DEFAULT IS "unlisted", matching the create route and the v132 migration's
    # backfill. It said "public" — so a host constructing SkriblPost directly,
    # without going through the API, would silently publish to the feed. Three
    # places state this default and all three must agree.
    visibility = Column(String(16), default="unlisted", nullable=False)

    # A REVOCATION CAPABILITY FOR A POST NOBODY OWNS.
    #
    # v278 gave Skribl delete_post()/set_post_visibility(), authorised by
    # matching `user_id` against the host's signed-in user. An audit pointed out
    # that the DEPLOYED product cannot reach any of it: the standalone app
    # passes no `current_user_id`, so it has no author to match and no
    # destructive routes registered. Somebody who shares the wrong drawing on
    # skribl.live has no way to take it back. The API was built to the letter of
    # the request while the user's actual problem stayed open.
    #
    # Accounts would fix it and would also change what the product is. A
    # capability does not: on an anonymous create, mint a secret, hand it back
    # ONCE, and let whoever holds it revoke. That is the same shape as the
    # unlisted share URL the product already runs on — possession of a hard-to-
    # guess string is the authorisation — except that this one is never
    # published. It was also described here as never leaving the creator's
    # browser, which stopped being true in v280 and is now the opposite of the
    # design: the browser is a convenient copy, and the author is invited to
    # keep their own (Copy key) and hand it back (Use a recovery key), because
    # a credential only one machine can hold dies with that machine.
    #
    # ONLY THE HASH IS STORED. A database leak must not hand out the ability to
    # delete every anonymous post in it; sha256 of the raw token is enough to
    # verify a presented one and useless for producing it. Compared with
    # hmac.compare_digest, not `==`.
    #
    # IT COMPOSES WITH ACCOUNTS RATHER THAN COMPETING. _authorised_post answers
    # "may this caller act on this post"; ownership is one way to say yes and a
    # capability is a second. When a deployment later gains real users, new
    # posts carry a user_id and take the ownership path, while every anonymous
    # post already published keeps working because its token is still valid.
    # Choosing accounts INSTEAD would have left that back-catalogue permanently
    # unrevocable, which is the problem being fixed.
    #
    # NULL for posts that have an author: they are authorised by ownership and
    # a second, weaker credential would only widen the attack surface.
    delete_token_hash = Column(String(64), nullable=True)
    # A DRAWING CHANGED BY ITS AUTHOR (creation.replace_post; DECISIONS.md,
    # "Edit post, built": the owner's "all yes, build it", Dec 9, and the
    # Nov 25 answer, "an edit makes a new version, and a draw-back keeps the
    # version it answered"). The change is a NEW ROW, a new public id with
    # the new drawing, its pictures and its media; this one is the version
    # before it and names the newest here. So every picture of the new one
    # has an address no browser has kept (a poster kept for a minute, then
    # shown once more while it is asked again, would have shown the old
    # drawing after Save), and whatever named this one keeps naming exactly
    # what it named: a draw-back the drawing it answered.
    #
    # WHAT AN EARLIER VERSION IS: listed nowhere (every listing reads only
    # rows where this is NULL); its own link page sends people on to the
    # newest; its drawing and pictures are kept whole where its host asked
    # (keep_previous: something of the host's names it) and emptied
    # otherwise (`payload_json` {}, pictures, paper and media let go), and an
    # emptied one sends every request for it on to the newest. Its date,
    # plays and key went to the newest, which is the same drawing. Deleting
    # the newest deletes every earlier version; a visibility set on the
    # newest is set on them too. Always the NEWEST's id: a chain is flattened
    # as it grows, so nothing is ever more than one step from where it is.
    replaced_by = Column(String(32), nullable=True, index=True)

    __table_args__ = (
        # Feed reads are "this author's posts, newest first" and "the public
        # timeline, newest first". Both are covering-ish index scans with these;
        # without them a feed degrades to a full table scan the moment the table
        # is interesting, which is precisely when it must not.
        Index("ix_skribl_posts_user_created", "user_id", "created_at"),
        Index("ix_skribl_posts_visibility_created", "visibility", "created_at"),
    )

    #: Values `visibility` is allowed to take. Enforced in the API, not by a DB
    #: CHECK constraint, so a host can add its own states without a migration.
    VISIBILITIES = ("public", "unlisted", "private")

    #: The OPERATOR's state: hidden from everyone but a signed-in author
    #: (visible_to's "anything else" rule), and set only by an operator
    #: (set_post_visibility with require_author=False). Not in VISIBILITIES,
    #: so no post is created withheld and no author can choose it or leave it.
    #: (v321 preflight, PF-013: the takedown CLI answered a report with
    #: "private", and the author's own key set it back to public.)
    WITHHELD = "withheld"

    def visible_to(self, viewer_id):
        """Can `viewer_id` (may be None) read this post at all?

        THE RULE, in one place, because it was previously enforced in exactly one
        place — the feed listing — while GET /api/skribls/<id>, the player page
        and the share-card thumbnail all returned private posts to anybody with
        the id. "Private" was a listing filter pretending to be an access control.

          public    anyone
          unlisted  anyone WITH THE LINK — deliberately readable, just not listed
          private   the author only
          anything else — the AUTHOR ONLY

        That last line is the whole point of the rewrite. VISIBILITIES is
        enforced by the API rather than a database constraint precisely so a
        host application can add its own states without a Skribl migration, and
        the rule used to read "anything that is not private is readable". A host
        adding 'draft', 'moderated', 'blocked' or 'scheduled' would therefore
        have created posts that were hidden from the feed and readable by anyone
        holding the id — a listing filter pretending to be an access control,
        which is the exact mistake this method was written to end.

        An extensible VOCABULARY needs an extensible POLICY. A host that means
        one of its own states to be readable says so, by installing a policy:

            skribl.set_visibility_policy(lambda post, viewer_id: ...)

        Returning None from that policy falls through to the rules above, so a
        host only has to describe the states it added. Defaulting to refusal
        means a new state is invisible until someone decides otherwise, rather
        than public until someone notices.
        """
        policy = _visibility_policy()
        if policy is not None:
            decided = policy(self, viewer_id)
            if decided is not None:
                return bool(decided)
        if self.visibility in ("public", "unlisted"):
            return True
        # private, and every state this package does not define
        # BOTH SIDES NORMALISED, and the second one is not redundant. The
        # UserId type converts at the DATABASE boundary, which covers every
        # row that was stored or loaded — but an in-memory `SkriblPost(user_id=7)`
        # that was never flushed still holds the integer, and hosts and suites
        # build those. Comparing only the argument made an author unable to
        # read their own private post in exactly that case.
        return (viewer_id is not None
                and normalise_user_id(self.user_id)
                == normalise_user_id(viewer_id))

    def feed_dict(self):
        """Metadata only — NO payload.

        The payload is the whole point of a Skribl and the whole cost of one: it
        carries base64 audio and images and routinely runs to megabytes. A feed
        of fifty of those is a hundred megabytes of JSON, so the list endpoint
        must never include it. The player fetches the payload for the one Skribl
        it is actually going to play.
        """
        return {
            "id": self.public_id,
            "title": self.title,
            "caption": self.caption,
            "has_audio": bool(self.has_audio),
            # See the columns: null is "not backfilled", and the client renders
            # a null as nothing. `bool()` here would be the has_audio bug again.
            "kind": self.kind or None,
            "pages": int(self.pages) if self.pages else None,
            # BOTH OR NEITHER. One edge without the other frames nothing, and a
            # client that received a width alone would have to invent a height.
            "canvas_w": int(self.canvas_w) if (self.canvas_w and self.canvas_h) else None,
            "canvas_h": int(self.canvas_h) if (self.canvas_w and self.canvas_h) else None,
            # The in-post line's summary (the `line` property): what it lacks
            # renders as the line saying what it can, never a guessed "0 sec".
            "line": self.line,
            "views": int(self.views_total or 0),
            "user_id": self.user_id,
            "visibility": self.visibility,
            "created_at": (as_utc(self.created_at).isoformat()
                           if self.created_at else None),
        }



class SkriblIdempotency(SkriblBase):
    """One row per (author, idempotency key): the post a retry must resolve to.

    THE AMBIGUITY THIS CLOSES (outside review, P1). A POST whose response is
    lost in transit — timeout, dropped connection, proxy 502 after the commit —
    leaves the client unable to distinguish "never happened" from "happened and
    I missed the answer". Retrying then either duplicates the post or spends a
    second rate-limit slot on nothing. With an `Idempotency-Key` header, the
    retry finds this row and gets the SAME post back.

    Scoped to the AUTHOR, or for an anonymous caller to its X-Skribl-Client
    capability (routes.py, the idempotency key's hash), so one client's key can
    never resolve to (or block on) another's post; with neither, no key. Rows
    ride the SAME transaction as the post they name — the host owns the commit
    (docs/INTEGRATION.md), so either both are durable or neither is, which is
    exactly the property a retry needs. A concurrent duplicate loses on the
    unique index, rolls back to its savepoint, and reads the winner's row.
    """
    __tablename__ = "skribl_idempotency"

    id = Column(Integer, primary_key=True)
    key_hash = Column(String(64), unique=True, nullable=False, index=True)
    # sha256 of the raw request body (v201 review, F4): a key names an
    # author+REQUEST, not an author+whim. Without this, reusing a key with a
    # DIFFERENT body silently replayed the old post — the editor's edited
    # retry after an ambiguous failure got a 200 for the drawing it replaced.
    # Same key + same fingerprint replays; same key + different fingerprint is
    # a 409. NULL means a pre-v202 row: replayed unconditionally, as written.
    request_fingerprint = Column(String(64), nullable=True)
    post_id = Column(Integer,
                     ForeignKey("skribl_posts.id", ondelete="CASCADE"),
                     nullable=False, index=True)
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc),
                        nullable=False)


class SkriblPostMedia(SkriblBase):
    """Exact post -> media-object association.

    Authorisation for /media/<key> was previously a SUBSTRING SEARCH:
    CAST(payload_json AS TEXT) LIKE '%<key>%'. Three things were wrong with it.

    FORGEABLE. The API deliberately preserves unknown JSON fields, so anyone who
    learned a private object's key could paste that key into any field of their
    own public post; the media route then found an "accessible referencing post"
    and served the private object. Authorisation by string containment is not
    authorisation.

    SLOW. It was an unindexed full scan of every payload_json on every blob
    request — reintroducing exactly the hot table-wide read that moving media out
    of the database was meant to eliminate.

    WRONG AT SCALE. It was capped with .limit(25) and no ORDER BY, so a
    content-addressed object referenced by more than 25 posts could 404 for a
    legitimately authorised reader depending on which arbitrary rows came back.

    An exact association fixes all three at once: an indexed equality lookup that
    cannot be spoofed by putting a string somewhere in your own payload.
    """
    __tablename__ = "skribl_post_media"

    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, nullable=False, index=True)
    media_key = Column(String(80), nullable=False, index=True)

    __table_args__ = (
        # One row per (post, object). Content addressing means a post can
        # reference the same object from several slots; it needs one row.
        Index("ix_post_media_unique", "post_id", "media_key", unique=True),
        # Declared here as well as in the v180 migration, or the drift check
        # reports the migration as "ahead" of the models — and create_all()
        # would build a table without the constraint that authorisation
        # depends on. An association whose post is gone authorises nothing and
        # would make the orphan sweep treat its media as still referenced.
        ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                             name="fk_post_media_post", ondelete="CASCADE"),
    )


class SkriblPostPicture(SkriblBase):
    """A drawing's two pictures, kept beside it (the owner, Dec 1: "it takes
    a long time already for the front page to load because all the drawings
    take forever to load", then "Make good decisions and follow through").

    WHY A TABLE. Every tile, face, drawn comment and player at rest shows
    /s/<id>/poster, and a link unfurls with /s/<id>/card.png. Since the speed
    check (Nov 29) each read the picture out of the drawing's payload by its
    JSON path, which keeps the megabytes in the database but not out of the
    work: on PostgreSQL the payload is plain `json`, and every path read
    re-parses the whole drawing (v309's lesson). On the live site the
    biggest drawings' pictures came back in 0.73 to 0.85 s each, for
    pictures of 20 to 130 KB, and Home asks for 54 at once. Read from here,
    a picture is read alone.

    A COPY OF THE PAYLOAD'S TWO KEYS, AS THEY ARE: `card` is its `thumbnail`
    (the share card, 1200x630) and `small` its `thumbnailSmall` (600x315),
    each the data: URL the editor sent or, with an externalising store, the
    stored URL; NULL where the drawing has none. The payload keeps both, so
    every other reader of it is unchanged.

    WRITTEN AT POST TIME (creation.py), and for a drawing from before, the
    first time somebody who may see its picture asks for it (routes.py,
    _thumbnail_response). A row means "copied", whatever it holds, so a
    drawing with no picture is not read again either. No data work in the
    migration: v309's lesson, learned with two outages.

    It goes with its post: deletion.py deletes it explicitly, as it does the
    media rows and the reports (its note says why), and the ON DELETE
    CASCADE is the net.

    `large`, THE SHARP ONE (the owner, Dec 13, of a feed drawing at rest:
    "The resolution on the feed images is poor compared to what they actually
    look like. Can that be fixed?"): the drawing alone, what its card shows
    (the wrap's moment or paper included), up to 1600 pixels on its long side,
    which the player shows whole at rest (/s/<id>/poster?w=l). A card gives
    a square drawing 492 pixels; a phone shows it about 940. Sent by the
    editors at post time as `thumbnailLarge` and kept HERE ALONE, never in the
    payload (creation.py _take_sharp): a drawing from before has none, and is
    shown on its card as it was. Its own revision (after v331).
    """
    __tablename__ = "skribl_post_pictures"

    post_id = Column(Integer, primary_key=True, autoincrement=False)
    card = Column(Text, nullable=True)
    small = Column(Text, nullable=True)
    large = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                             name="fk_post_picture_post", ondelete="CASCADE"),
    )


class SkriblPostPaper(SkriblBase):
    """A drawing's wrapping paper, kept beside it (Wrap, step 2: DECISIONS.md,
    "Wrap, mocked", answer 2; skribl/papers.py).

    The paper the artist wrapped the drawing in, alone, stretched to the
    drawing's shape: what lies over it before Play. The drawing's `wrap`
    says how see-through it is (`wrap.paper.see`); the picture is here so
    neither the listing nor a play of the drawing ever carries it, and the
    link page asks for it alone (/s/<id>/paper). A data: URL, as the
    pictures' rows hold theirs.

    It goes with its post: deletion.py deletes it explicitly, and the ON
    DELETE CASCADE is the net. A drawing wrapped in no paper has no row.

    A PAPER THAT DRAWS ITSELF (Wrap, step 3: "Before Play", answer 6) keeps
    `ground`, the colour it was drawn on, which the link page shows at once
    and reads in the statement it already makes for the post; and, one of the
    artist's own, `drawing_json`, the recording it draws itself from
    (/s/<id>/paper.json). A ready-made one keeps no recording: its own is
    skribl/static/papers/<name>.json. A Still paper keeps neither.

    WHAT A CARD KNOWS OF IT AT REST (Wrap, step 3, on a card): `see`, how
    see-through it is (0 solid, to 100), and `ready`, the name of one of
    Skribl's own papers, both from the drawing's `wrap.paper` as stored. A
    card shows its drawing without fetching it, so describe_posts reads them
    here: a solid paper that draws itself draws itself on its ground there,
    and one the drawing shows through rests finished. NULL for a row from
    before them, which a card reads as resting finished.

    THE GIFT'S TUNE (Wrap, step 4: "Wrap, mocked", answers 9 and 10): `tune`,
    a data: URL as the picture is, the song the gift plays as its paper comes
    off. It belongs to this wrap, not to the paper, so the same paper can play
    different songs on different drawings. The players ask for it alone
    (/s/<id>/paper/tune) when the gift is opened. NULL for a paper that plays
    no tune.

    HOW IT COMES OFF (the Gallery's turned corner: the owner's "D is nice if
    it's peel", Dec 5): `comes_off`, "peel", "lift", "slide" or "unwrap", the
    drawing's `wrap.paper.off` as stored (Peel where it names none), so a tile
    turns its paper's corner back where it peels, without opening the
    drawing. Its revision fills every row from before.
    """
    __tablename__ = "skribl_post_papers"

    post_id = Column(Integer, primary_key=True, autoincrement=False)
    picture = Column(Text, nullable=False)
    ground = Column(String(7), nullable=True)
    drawing_json = Column(JSON, nullable=True)
    see = Column(SmallInteger, nullable=True)
    ready = Column(String(16), nullable=True)
    tune = Column(Text, nullable=True)
    comes_off = Column(String(8), nullable=True)
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                             name="fk_post_paper_post", ondelete="CASCADE"),
    )


class SkriblPostBloob(SkriblBase):
    """A drawing's own words, its Bloob, kept beside its post (FUTURE.md 6az;
    skribl/bloobs.py, the one place that knows what one is).

    BESIDE IT AND NEVER IN IT: `who` they are for is "all", or "me", just their
    maker (and anything that is not "all" is read so), and the drawing's payload
    is read in a dozen places that hand it on. `text` is the
    words as they were typed, a column of its own because they are words: to be
    read by whoever looks at a report, and one day found by a search. `doc_json`
    is the rest of it: how they are written, to be opened again, and how they
    were, for whoever watches them. `place` is where their maker's name stands
    on the drawing, where a host gives one (bloobs.py place_of): "1 1", or
    nothing said, is the bottom right. `front` is which side of the paper people
    meet first: the words' ("bloob", or "alone" where nothing is drawn behind
    them), or, nothing said, the drawing's. `comes` is by what way they came,
    as `doc_json` has it: for a page of cards, which never reads that (36 KB
    for a few lines, and up to 800). `lines` is how many they stand in, for a
    tile to say.

    It goes with its post: deletion.py deletes it explicitly, and the ON
    DELETE CASCADE is the net. A post with no words has no row, and a version
    that has been changed has none either: they are the newest's."""
    __tablename__ = "skribl_post_bloobs"

    post_id = Column(Integer, primary_key=True, autoincrement=False)
    text = Column(Text, nullable=False)
    doc_json = Column(JSON, nullable=False)
    who = Column(String(8), nullable=False)
    place = Column(String(16), nullable=True)
    front = Column(String(8), nullable=True)
    comes = Column(String(16), nullable=True)
    lines = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                             name="fk_post_bloob_post", ondelete="CASCADE"),
    )


class SkriblView(SkriblBase):
    """A counted play (v304): this client watched this post today.

    THE GALLERY LISTS HOT SKRIBLS, and "hot" has to mean something that
    cannot be gamed by holding refresh. A view is recorded when a payload is
    fetched to be played (GET /api/skribls/<id>, the one thing every player
    does), keyed by the rate limiter's salted hash of the client and the UTC
    day, and (post, client, day) is unique: a second fetch the same day is
    the same view. No address is stored, as with rate events and reports.
    Hot is the count of these in the last seven days; New is unchanged.
    """
    __tablename__ = "skribl_views"

    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, nullable=False, index=True)
    viewer_hash = Column(String(64), nullable=False)
    day = Column(String(10), nullable=False)          # UTC, YYYY-MM-DD
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        Index("ix_view_unique", "post_id", "viewer_hash", "day", unique=True),
        Index("ix_skribl_views_created", "created_at"),
        ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                             name="fk_view_post", ondelete="CASCADE"),
    )


class SkriblReport(SkriblBase):
    """Somebody said a public Skribl should not be there (v304).

    THE GALLERY IS THE FIRST PLACE STRANGERS MEET EACH OTHER'S WORK, and the
    owner's direction for it was "opt-in, with Report on every tile". A
    report is a row: which post, one reason from a closed set, an optional
    note, when, and a salted hash of who -- the same hash the rate limiter
    keeps (ratelimit._rate_key), so no address is stored and the same reader
    reporting the same post twice is one row (ix_report_unique). It is a
    QUEUE for an operator, not an action: nothing here hides a post, and the
    one door that does is `python -m skribl.takedown`, which now lists this
    table with --reports and closes a post's rows with --resolve.

    state: 'open' until an operator resolves it; 'closed' after. Reports on a
    post that is deleted go with it: the FK cascades, and deletion.py also
    deletes them explicitly, as it does the media rows, for the connection
    that has no pragma (its note says why).
    """
    __tablename__ = "skribl_reports"

    id = Column(Integer, primary_key=True)
    post_id = Column(Integer, nullable=False, index=True)
    reason = Column(String(24), nullable=False)
    note = Column(String(MAX_REPORT_NOTE_CHARS), nullable=True)
    reporter_hash = Column(String(64), nullable=False)
    state = Column(String(16), default="open", nullable=False)
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        Index("ix_report_unique", "post_id", "reporter_hash", unique=True),
        Index("ix_skribl_reports_state_created", "state", "created_at"),
        ForeignKeyConstraint(["post_id"], ["skribl_posts.id"],
                             name="fk_report_post", ondelete="CASCADE"),
    )


class SkriblPendingMedia(SkriblBase):
    """A short-lived, COMMITTED claim on a media object during a post.

    THE RACE IT CLOSES (outside review of v263/v264/v265, H3). Media bytes are
    written to the store BEFORE the post's SkriblPostMedia association row, and
    that row commits inside the HOST's transaction — so between the orphan
    sweeper's reference check and its delete, a post can reuse an object the
    sweeper listed as long-dead, and the sweeper deletes it a moment before the
    association commits. No delete-time check can see an UNCOMMITTED association,
    so touch-and-re-check (v223/v264) narrows the window but cannot close it.

    A pending claim is the durable ownership the sweeper CAN see: the poster
    writes one — committed independently of the host transaction, so it is
    visible immediately — for every object it is about to reference, and the
    sweeper spares any object carrying an unexpired claim. The claim ages out by
    `expires_at` (a post completes in milliseconds; the TTL only bounds a poster
    that crashed between claiming and committing), so nothing has to delete it
    on the happy path and a rolled-back post's claim simply expires.

    No foreign key: a claim names an object, not a post, and outlives neither —
    it is transient reservation state, pruned by expiry, not post lifecycle.
    """
    __tablename__ = "skribl_pending_media"

    id = Column(Integer, primary_key=True)
    media_key = Column(String(80), nullable=False, index=True)
    expires_at = Column(DateTime(timezone=True), nullable=False, index=True)


class SkriblSong(SkriblBase):
    """A SONG, KEPT ONCE, however many drawings it is in (the owner's "Yes",
    Jan 1, to "Shall I make Blooby keep each song once...?"; FUTURE.md 6bq).

    A drawing with music was three megabytes of song and a few hundred kilobytes
    of drawing in one row, and so was every draw-back on it, and every version of
    it before a change. Here the sound is its own row, and a drawing names it
    (skribl_post_media, and its address in the drawing: storage.py
    DatabaseStore).

    `key` is what its bytes are, sha-256, and its kind ("....wav"), so the same
    song is the same row and a row's bytes never change. `size`, how many, so that
    counting them reads none. `kept_at`, when somebody last put it away. No
    foreign key, for the reason skribl_pending_media has none: which drawings hold
    it is skribl_post_media's to say, and it goes with the last of them
    (DatabaseStore.let_go)."""
    __tablename__ = "skribl_songs"

    key = Column(String(80), primary_key=True)
    data = Column(LargeBinary, nullable=False)
    size = Column(Integer, nullable=False)
    kept_at = Column(DateTime(timezone=True), nullable=False)


# --- the session seam -------------------------------------------------------
# A callable, not a session: Flask-SQLAlchemy's `db.session` is a scoped session
# proxy that must be resolved inside an application context, so binding the
# object itself at import time would capture the wrong thing.
_session_factory = None


def bind_session(factory):
    """Give Skribl the host's session factory. Call once, at init."""
    global _session_factory
    if not callable(factory):
        raise RuntimeError("bind_session() needs a callable returning a Session.")
    _session_factory = factory


NO_SESSION = object()   # app-local marker: "this app declared session=False"


def session():
    """Resolve the session for the CURRENT application, not the last one bound.

    This used to return `_session_factory()` — one module-level global that every
    init_skribl() overwrote. Creating app B therefore redirected app A's routes
    at B's database: fine for one Skribl per process (production, the standalone
    app), broken for app factories, multi-tenant WSGI, and any test that builds
    more than one instance. It bit verify_privacy.py, which is how it surfaced.

    The factory now lives in app.extensions["skribl"], so each application
    resolves its own. The module global remains only as a fallback for code
    running outside an application context.
    """
    factory = None
    try:
        factory = current_app.extensions.get("skribl", {}).get("session")
    except (ImportError, RuntimeError):
        # No application context — fall through to the process-wide binding.
        pass
    if factory is NO_SESSION:
        # session=False FAILS CLOSED (v201 review, F6). The app declared "this
        # blueprint never queries"; a query reaching here anyway used to fall
        # through to the process-global binding — i.e. to whichever OTHER
        # Skribl app bound its session last. A database-less blueprint must
        # never borrow someone else's database; it must say this, loudly.
        raise RuntimeError(
            "This Skribl blueprint was created with session=False (no "
            "database), but a database query was attempted. Pass a real "
            "session factory if this blueprint should query.")
    if factory is None:
        if _session_factory is None:
            raise RuntimeError(
                "Skribl has no database session. The host must call "
                "skribl.init_skribl(session=lambda: db.session) before serving.")
        factory = _session_factory
    sess = factory()
    # Normally False: init_skribl() resolves the bind eagerly and this is one
    # boolean read per request. It is only True for hosts whose engine did not
    # exist at mount time.
    if _FK_RESOLVE_LATE:
        _fk_install_late(sess)
    return sess


# Engines that already carry the pragma listener. A WeakSet so a host that
# builds and discards engines (tests, app factories) is not leaked into.
_FK_ENGINES = weakref.WeakSet()
# Set only when the engine could not be resolved at init time. The lazy path in
# session() is a fallback, not the normal route, and this keeps it to one
# boolean check per session resolution when it is not needed.
_FK_RESOLVE_LATE = False


def _fk_opted_out():
    return os.environ.get("SKRIBL_SQLITE_FOREIGN_KEYS", "1") == "0"


def _install_sqlite_fk(bind):
    """Attach the pragma listener to ONE engine. Idempotent per engine."""
    engine = getattr(bind, "engine", bind)
    if engine is None or engine in _FK_ENGINES:
        return False
    if getattr(getattr(engine, "dialect", None), "name", None) != "sqlite":
        _FK_ENGINES.add(engine)          # nothing to install; remember we looked
        return False                     # PostgreSQL and friends: nothing to do
    # v208 (v207 review F1): SQLAlchemy 2.x does NOT surface the configured
    # mode on `dialect.isolation_level` — that stays None for a real
    # `create_engine(..., isolation_level="AUTOCOMMIT")`. The configured
    # on-connect mode lives on `dialect._on_connect_isolation_level`. The old
    # single check therefore never fired against the exact configuration it
    # was written to refuse: the guard was dead code. Check both locations.
    _iso = (getattr(engine.dialect, "_on_connect_isolation_level", None)
            or getattr(engine.dialect, "isolation_level", None) or "")
    if str(_iso).upper() == "AUTOCOMMIT":
        # The host EXPLICITLY chose driver-level autocommit (v202 review, F3).
        # Installing the explicit-BEGIN recipe would contradict that choice —
        # and Skribl's savepoint contract cannot hold without real
        # transactions — so refuse loudly instead of silently doing either.
        # NOT recorded in _FK_ENGINES (v209 review F3). It used to be added
        # before this check, so a refused engine was marked "installed": if the
        # host caught the RuntimeError and rebuilt the same engine object
        # without AUTOCOMMIT, or two Skribl apps shared one engine, the second
        # attempt returned False silently and no listener was ever attached —
        # a SQLite engine running Skribl with neither the FK pragma nor the
        # explicit-BEGIN recipe, which is precisely the state the guard exists
        # to prevent. Registration is the LAST step now, after the listener is
        # actually attached.
        raise RuntimeError(
            "Skribl cannot run on a SQLite engine configured with "
            "isolation_level='AUTOCOMMIT': its transaction contract needs "
            "real transactions (see docs/INTEGRATION.md, 'SQLite transaction "
            "mode').")

    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, connection_record):
        # REAL TRANSACTIONS, or the savepoint contract is fiction. pysqlite's
        # legacy transaction handling defers its BEGIN until the first DML —
        # so a request whose first statement is our SAVEPOINT (a bare POST:
        # begin_nested before any other SQL) ran that SAVEPOINT in autocommit
        # mode, and RELEASE made the rows durable with NO commit ever issued.
        # Found by verify_txcontract's teardown-commit counterexample: an
        # engine "commit" listener counted zero while the row sat committed.
        # This is the canonical SQLAlchemy recipe: take transaction control
        # away from the driver and emit BEGIN ourselves. Installed beside the
        # FK pragma because it is the same class of per-engine SQLite truth.
        dbapi_connection.isolation_level = None
        cur = dbapi_connection.cursor()
        # (An engine created with isolation_level="AUTOCOMMIT" is detected
        # BEFORE these listeners install — see the guard in
        # _install_sqlite_fk — because emitting BEGINs against a deliberately
        # autocommit engine would contradict the host's explicit choice.)
        try:
            cur.execute("PRAGMA foreign_keys=ON")
        finally:
            cur.close()

    @event.listens_for(engine, "begin")
    def _real_begin(conn):
        try:
            conn.exec_driver_sql("BEGIN")
        except Exception as e:
            # DELIBERATE COEXISTENCE (v202 review, F3): a host that installed
            # its own BEGIN-emitting recipe before Skribl would double-BEGIN
            # here. "cannot start a transaction within a transaction" in that
            # one shape means the host already began — which is the outcome
            # this listener wants — so it is tolerated. Anything else is a
            # real error and raises.
            if "within a transaction" not in str(e).lower():
                raise

    # v211 (v210 review F4): registered ONLY here, after BOTH listeners are
    # attached. Before, the add sat between the AUTOCOMMIT check and the
    # listener registrations; if either registration raised, the engine was
    # left recorded as installed and every later attempt returned False —
    # a SQLite engine running with neither pragma nor BEGIN recipe, silently.
    # The v209 fix moved the add past the refusal; this moves it past the
    # whole installation, which is what the comment claimed all along.
    _FK_ENGINES.add(engine)
    return True


def enable_sqlite_foreign_keys(app=None):
    """Make SQLite honour the foreign keys this package declares.

    SQLite defaults `PRAGMA foreign_keys` to OFF, PER CONNECTION. The constraint
    added by revision c7e1a5f04b93 — `skribl_post_media.post_id -> skribl_posts.id`
    ON DELETE CASCADE — is therefore written into the schema and then ignored, so
    on SQLite deleting a post left its association rows behind. Measured before
    this was added: one row survived, `sweep_orphans` consequently read the media
    as still referenced, and the bytes were never reclaimed. That is exactly the
    leak the constraint exists to close, still open on the one engine nobody had
    run the assertion against — PostgreSQL enforces it natively, and that is
    where the suite had always been run.

    Access was NOT exposed by this: `/media/<key>` authorises through an EXISTS
    join to the post, so a deleted post's media is refused (404) whether or not
    the orphan row survives. It is a data-integrity and storage leak.

    SCOPE. This attaches to the ENGINE Skribl was given, not to SQLAlchemy's
    `Engine` class. The earlier version listened on the class, so mounting this
    blueprint turned on foreign-key enforcement for every SQLite connection
    anywhere in the host's process — an unrelated analytics database, a cache, a
    test fixture. A drop-in component should not reach past its own seam to do
    that, and the blast radius is now the one engine Skribl's session is bound
    to. Where that engine IS the host's engine (the normal integration, since
    Skribl deliberately shares the host's session so the two sets of tables
    commit in one transaction) the host's SQLite tables are still covered: the
    pragma is a property of the connection and cannot be narrowed further than
    the engine. That remains a real behaviour change for a SQLite host whose own
    data violates a constraint it declared, and `SKRIBL_SQLITE_FOREIGN_KEYS=0`
    opts out — the constraint then reverts to being declared and unenforced.

    Nothing happens on PostgreSQL, which enforces foreign keys regardless.

    `app` is optional: pass it and the engine is resolved once, at init, before
    the pool has opened anything. Without it — or if resolution fails, e.g. a
    host that configures its database after mounting — installation falls back
    to the first session() resolution.
    """
    global _FK_RESOLVE_LATE
    if _fk_opted_out():
        return False
    if app is not None:
        try:
            with app.app_context():
                factory = (app.extensions.get("skribl", {}).get("session")
                           or _session_factory)
                if factory is not None:
                    return _install_sqlite_fk(factory().get_bind())
        except Exception:
            # A host that has not configured its database yet is not an error
            # here; it just means the engine is not knowable until first use.
            pass
    _FK_RESOLVE_LATE = True
    return False


def _fk_install_late(sess):
    """Fallback path: attach on first use when init could not resolve a bind."""
    if _fk_opted_out():
        return
    try:
        _install_sqlite_fk(sess.get_bind())
    except Exception:
        pass


def as_utc(dt):
    """A timezone-AWARE UTC datetime for a stored created_at, or None.

    The columns are DateTime(timezone=True) as of v200, but two kinds of naive
    value still reach Python: every row written before the migration, and
    everything SQLite returns (its DATETIME affinity has no zone to give back
    — the review's roundtrip proof: tzinfo=None on reload). Every stored value
    IS UTC — the defaults have always been datetime.now(timezone.utc) — so
    naive-means-UTC is a fact of this schema, not a guess. Serialising a naive
    value directly rendered "2026-08-14T12:00:00": a timestamp javascript's
    Date() parses as LOCAL time, shifting every post's age by the viewer's
    offset.
    """
    if dt is None:
        return None
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def create_all(engine):
    """Create Skribl's tables only. Leaves every host table alone."""
    SkriblBase.metadata.create_all(engine)


def attach_to_metadata(metadata):
    """Copy Skribl's table definitions into the host's MetaData.

    Optional, and only for hosts that want a single `db.create_all()` to cover
    Skribl's tables alongside their own. The DDL is identical either way; this
    just makes Skribl's tables visible to the host's metadata-driven tooling.
    Hosts running Alembic should skip this and point their migrations at
    `SkriblBase.metadata` instead, so the two schemas stay independently
    versioned.
    """
    for name, table in SkriblBase.metadata.tables.items():
        if name not in metadata.tables:
            table.to_metadata(metadata)


class SkriblPaper(SkriblBase):
    """A wrapping paper the artist drew and kept: Yours, on the Post sheet's
    shelf (Wrap, step 2; DECISIONS.md, "Wrap, mocked", answers 2 and 3;
    skribl/yourpapers.py).

    KEPT WITH THE ACCOUNT, every device (answer 3: "Skribl's own, never a
    host's"); signed out, the editors keep it on the device and join it to
    the account at sign-in. Read and written by its owner only, as a draft
    is: anybody else's is the same 404 as one that is not there.

    `picture` is the paper as drawn, a data: URL, stretched to each drawing it
    wraps; `thumbnail` the shelf's small tile; `drawing` the paper's own
    recording (the Pad's serializeSkribl), so Draw on it can go on drawing it.
    """
    __tablename__ = "skribl_papers"

    id = Column(Integer, primary_key=True)
    public_id = Column(String(32), unique=True, nullable=False, index=True)
    user_id = Column(UserId, nullable=False, index=True)
    picture = Column(Text, nullable=False)
    thumbnail = Column(Text, nullable=False)
    drawing_json = Column(JSON, nullable=True)
    size_bytes = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True),
                        default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        Index("ix_skribl_papers_user_created", "user_id", "created_at"),
    )
