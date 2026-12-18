"""Following people (phase 2, follows; docs/SOCIAL-SITE.md "Built: follows"),
from the follow mock and the owner's "Yes to all" (Nov 13): B, yours alone;
and the counts, from the quick-patterns mock's A (the owner's "Yes on
everything", Nov 13, the map's step 5), which replaced B's "no counts, ever".

    /@<handle>/follow   POST {following}: follow them, or not (JSON: {ok,
                        following, counts}: counts is their page's counts as
                        it shows them to you, follow_counts' own markup); a
                        yes or a no, never "toggle", so a retry cannot flip
                        it twice
    /home/show          POST {show}: what Home opens on, "following" or
                        "everyone", kept for the account (JSON)
    /follows/more       GET ?list=followers|following&before=: the next page
                        of your own list ({html, next}); yours alone
    /home/new           GET ?show&since: what Home's `show` has above the
                        card it was opened with (`since`, home_top's token):
                        {n, words, faces, top, more}, and with &cards=1 their
                        cards too (html) (NEW DRAWINGS, the owner's "All yes"
                        to the mock, Nov 28)

COUNTS ON EVERY PROFILE (counts()): under the @handle, "3 followers · 2
following"; "New here" while nobody follows them yet, never "0 followers";
a following count only when it isn't zero. THE LISTS STAY YOURS ALONE: on
your own page the counts open them (Followers | Following, newest first,
with when; they took the place of "Followed by…"), and on anybody else's
the counts are words, not links: nobody but you is ever sent your lists,
not in the page and not in its source.

COUNTED BY THE VIEWER, as likes are: anybody hidden from you (a block
either way, or taken down: safety.hidden_ids) is in no count and no list,
and in nobody's Following. A mute changes no number (mutes.py): somebody
you muted who follows them is counted, as their like is.

WHO MAY FOLLOW: somebody signed in and not taken down, anybody else who is
there for them (not taken down, no block either way), never themselves; the
token and Origin first, then the limit (security.LIMITS, "follow"). A tap on
Following asks once ("Unfollow Theo?"); nobody is told either way.

FOLLOWING AGAIN DOESN'T TELL THEM TWICE: unfollowing keeps the row with the
time it ended (Follow.ended_at), so following again keeps the first time,
and Activity, which reads it, has nothing new to say. A BLOCK ENDS IT BOTH
WAYS AND FOR GOOD: the rows go (end_between, from safety.py's block), so
lifting the block brings nothing back, and the route refuses a follow while
it stands. DELETING AN ACCOUNT takes its follows both ways, in code
(drop_person_follows, from accounts.delete_person); the ON DELETE CASCADEs
are the net.

HOME'S FOLLOWING (home_items): the people you follow and you, newest first,
nothing ranked; then "You're caught up with the people you follow" and
Fresh from everyone (everybody else's, so nothing shows twice), so Home
never runs out. Somebody who follows nobody gets a kind card ("You're not
following anyone yet", Look around) and everyone's. One read of posts on
their indexes (the people you follow as a subquery, never a list sent per
card), as Everyone's page reads them: posts only, as all of Home (the map's
step 3; a drawing shown outside a post keeps its own page and its maker's).
Home opens on Following
once you follow somebody, on Everyone before that, and on your own pick
once you make one (Person.home_feed). THEIR REPOSTS TOO (reposts.py; the
owner's "All yes", Nov 14): the people you follow and you, posts and
reposts merged newest first, a repost the original's card with "Mira Lopez
reposted" at its top; the same post twice in a page once, the newest, and
Fresh from everyone leaves out a post the page already shows.
"""
import base64
from datetime import datetime, timezone

import sqlalchemy as sa
from flask import jsonify, render_template, request
from sqlalchemy.orm import aliased

from .accounts import _json_error, _rests
from .models import HOME_FEEDS, Follow, Person, as_utc, utcnow
from .safety import _person_by_handle, between, hidden_ids
from .security import current_person, origin_ok, over, site, token_ok

#: The most people a page of each list shows, newest first (the line's count
#: is exact); Load more brings the next page (people_page).
WHO_MAX = 200

#: Activity reads at most this many follows of you, newest first.
ACTIVITY_READ = 300


def _on():
    """A follow that stands (not ended)."""
    return Follow.ended_at.is_(None)


def is_following(me, who):
    """Whether `me` follows `who` now."""
    if me is None or who is None or me.id == who.id:
        return False
    return site().session().execute(
        sa.select(Follow.id).where(Follow.follower_id == me.id, Follow.followed_id == who.id, _on())).first() is not None


def followed_ids(me):
    """SQL: the ids of the people `me` follows now (a subquery, for Home's
    read of their posts)."""
    return sa.select(Follow.followed_id).where(Follow.follower_id == me.id, _on())


def circle(me):
    """The people `me` follows now that the pages show them (nobody hidden):
    [(id, public_id)]."""
    hid = sorted(hidden_ids(me))
    q = (sa.select(Person.id, Person.public_id).join(Follow, Follow.followed_id == Person.id)
         .where(Follow.follower_id == me.id, _on()))
    if hid:
        q = q.where(Person.id.notin_(hid))
    return [tuple(r) for r in site().session().execute(q).all()]


def _people(me, which, *cols):
    """`cols` of the rows of `which` ("followers": who follows `me`;
    "following": whom they follow) as SQL, the person on the other end
    joined when a column of theirs is asked; nobody hidden from `me`."""
    hid = sorted(hidden_ids(me))
    if which == "followers":
        mine, other = Follow.followed_id, Follow.follower_id
    else:
        mine, other = Follow.follower_id, Follow.followed_id
    q = sa.select(*cols).select_from(Follow)
    if any(c is Person for c in cols):
        q = q.join(Person, Person.id == other)
    q = q.where(mine == me.id, _on())
    if hid:
        q = q.where(other.notin_(hid))
    return q


def _cursor(follow, person):
    """Where a page of a list ended: the follow's moment and the person's
    address, naming no internal id (letters.py's cursor, for people)."""
    raw = f"{int(as_utc(follow.created_at).timestamp() * 1_000_000)}.{person.public_id}"
    return base64.urlsafe_b64encode(raw.encode()).rstrip(b"=").decode()


def _after(me, which, text):
    """What comes after a page of `me`'s `which` that ended at `text`
    (_cursor), newest first: an older follow, or one at that very moment
    below it in the list's own order. True with no cursor; None for one that
    is not ours (a bad request).

    THE ORDER IS THE INDEX'S (the moment, then the follow's own row), so a
    page is read straight off ix_social_follows_followed_created or
    _follower_created, never sorted again (verify_socialfollow 12). The cursor
    names the person, never a row: their row is found again here from their
    address. A follow keeps its row when it ends (one row a pair), so only a
    block can take it away between two pages; then the next page starts
    below that moment, which only somebody followed in the very same
    microsecond could miss."""
    if not text:
        return sa.true()
    try:
        raw = base64.urlsafe_b64decode(text + "=" * (-len(text) % 4)).decode()
        us, pid = raw.split(".", 1)
        at = datetime.fromtimestamp(int(us) / 1_000_000, tz=timezone.utc)
    except (ValueError, TypeError, UnicodeDecodeError, OverflowError, OSError):
        return None
    if not (0 < len(pid) <= 40):
        return None
    f, p = aliased(Follow), aliased(Person)
    mine, other = (f.followed_id, f.follower_id) if which == "followers" else (f.follower_id, f.followed_id)
    row = (sa.select(f.id).join(p, p.id == other).where(mine == me.id, p.public_id == pid)
           .limit(1).scalar_subquery())
    return sa.or_(Follow.created_at < at, sa.and_(Follow.created_at == at, Follow.id < row))


def people_page(me, which, before=None, limit=WHO_MAX):
    """Who follows `me` ("followers") or whom they follow ("following"),
    newest first, a page (WHO_MAX) at a time after `before`: ([(follow,
    person)], the next page's cursor or None), nobody hidden from them; None
    for a cursor that is not ours. THE WHOLE LIST IN REACH (the outside
    review's B04, Dec 17): the lists stopped at their newest 200 and the
    rest dropped off without a word, though the counts said them; now the
    first page is the same 200 and Load more brings the rest. One more than
    the page is read, to know whether there is a next."""
    after = _after(me, which, before)
    if after is None:
        return None
    got = site().session().execute(
        _people(me, which, Follow, Person).where(after)
        .order_by(Follow.created_at.desc(), Follow.id.desc()).limit(limit + 1)).all()
    page = got[:limit]
    return page, (_cursor(*page[-1]) if len(got) > limit and page else None)


def people(me, which, limit=WHO_MAX):
    """Who follows `me` ("followers") or whom they follow ("following"),
    newest first: [(follow, person)], nobody hidden from them; the first
    page of people_page()."""
    return people_page(me, which, limit=limit)[0]


def how_many(me, which):
    """How many people the lists hold, counted as they show them."""
    return int(site().session().execute(_people(me, which, sa.func.count())).scalar() or 0)


def counts(viewer, who):
    """A profile's counts as `viewer` is shown them (None: signed out):
    {"followers": how many follow `who`, "following": how many they follow}.
    COUNTED BY THE VIEWER, as a like's count is: nobody hidden from the
    viewer (a block either way, or taken down: safety.hidden_ids) is
    counted; a mute changes no number. On your own page they are your lists'
    lengths (how_many). One read, both counts on the follows' own indexes."""
    hid = sorted(hidden_ids(viewer))

    def n(mine, other):
        q = sa.select(sa.func.count()).select_from(Follow).where(mine == who.id, _on())
        if hid:
            q = q.where(other.notin_(hid))
        return q.scalar_subquery()
    row = site().session().execute(sa.select(n(Follow.followed_id, Follow.follower_id),
                                             n(Follow.follower_id, Follow.followed_id))).one()
    return {"followers": int(row[0] or 0), "following": int(row[1] or 0)}


def for_owner(me, n):
    """What your own page shows of follows, and nobody else's: both lists,
    for the sheet its counts open (`n`, counts()'s for you), on the tab of
    the first count it shows, and which of your followers you follow back
    (each row wears the Follow button: the owner's "A", Nov 15). None for
    nobody signed in, and with nobody either way, when no count opens
    anything."""
    if me is None or not (n["followers"] or n["following"]):
        return None
    followers, more_followers = people_page(me, "followers")
    following, more_following = people_page(me, "following")
    return {"followers": followers, "following": following,
            "back": following_ids(me, [p.id for _f, p in followers]),
            "tab": "followers" if n["followers"] else "following",
            "next": {"followers": more_followers, "following": more_following}}


def following_ids(me, ids):
    """Which of `ids` `me` follows now: one read, on the follows' own index."""
    if me is None or not ids:
        return set()
    q = sa.select(Follow.followed_id).where(Follow.follower_id == me.id, Follow.followed_id.in_(list(ids)), _on())
    return {row[0] for row in site().session().execute(q).all()}


def followers_among(me, ids):
    """Which of `ids` follow `me` now: one read, on the follows' other index
    (Her say's "People I follow": whether a post's maker follows the viewer)."""
    if me is None or not ids:
        return set()
    q = sa.select(Follow.follower_id).where(Follow.followed_id == me.id, Follow.follower_id.in_(list(ids)), _on())
    return {row[0] for row in site().session().execute(q).all()}


def own_counts(me):
    """Your own page's counts, as it shows them (your lists' lengths): what a
    follow or an unfollow from your own sheet changes there."""
    return {"followers": how_many(me, "followers"), "following": how_many(me, "following")}


def of_me(me, hidden, limit=ACTIVITY_READ):
    """The follows of `me` as Activity has them: those that stand, newest
    first, nobody in `hidden`: [(follow, person)]."""
    q = (sa.select(Follow, Person).join(Person, Person.id == Follow.follower_id)
         .where(Follow.followed_id == me.id, _on()))
    hid = sorted(hidden)
    if hid:
        q = q.where(Follow.follower_id.notin_(hid))
    q = q.order_by(Follow.created_at.desc(), Follow.id.desc()).limit(limit)
    return site().session().execute(q).all()


# ---- ending and deleting ----------------------------------------------------------

def end_between(a_id, b_id):
    """A block's: every follow between two people, both ways, gone (so lifting
    the block brings none back)."""
    site().session().execute(sa.delete(Follow).where(sa.or_(
        sa.and_(Follow.follower_id == a_id, Follow.followed_id == b_id),
        sa.and_(Follow.follower_id == b_id, Follow.followed_id == a_id))).execution_options(synchronize_session=False))


def drop_person_follows(person_id):
    """An account's follows, both ways (accounts.delete_person)."""
    site().session().execute(sa.delete(Follow).where(
        sa.or_(Follow.follower_id == person_id, Follow.followed_id == person_id)).execution_options(synchronize_session=False))


# ---- Home: Following and Everyone -------------------------------------------------

def home_shows(me):
    """What Home opens on for `me`: their own pick, once they have made one;
    else Following once they follow somebody, and Everyone before that."""
    picked = site().session().execute(sa.select(Person.home_feed).where(Person.id == me.id)).scalar()
    if picked in HOME_FEEDS:
        return picked
    return "following" if circle(me) else "everyone"


#: How a page of Following says where it ended: the people you follow and
#: you ("f."), then everybody else ("e."), each followed by Home's own cursor
#: (posts._cursor); "e." alone is everybody else's from the start. Home's
#: own cursors (Everyone's, and Following's for somebody who follows nobody,
#: which is everyone's) are never one of these: a base64 word has no dot.
_FOLLOWING, _REST = "f.", "e."

#: When the people you follow run out part-way down a page, at least this
#: many of everybody else's follow on it.
_REST_MIN = 5

#: How many pages of everybody else's a page reads, at most, looking for one
#: that is not all the people you follow.
_REST_TRIES = 4


def is_following_cursor(raw):
    return isinstance(raw, str) and raw[:2] in (_FOLLOWING, _REST)


def _rest(me, ids, before, limit):
    """Everybody else's (not `ids`: the people `me` follows, and them), newest
    first, as Everyone's pages have them: (entries, Everyone's cursor or None)."""
    from .posts import feed_page
    out, nxt = [], before
    for _ in range(_REST_TRIES):
        page, nxt = feed_page(nxt, limit=limit, viewer=me)
        out += [e for e in page if e["who"].id not in ids]
        if out or not nxt:
            break
    return out, nxt


def home_items(me, show, before=None):
    """A page of Home's `show` for `me`: (items, next cursor or None, show).
    Each item is a card's entry, or a marker: {"extra": "none"} (you follow
    nobody yet), {"extra": "caught"} (the people you follow end here) or
    {"extra": "fresh"} (everybody else's from here). A cursor of Following's
    own says which part it is in."""
    from .posts import PAGE, _cursor, feed_page
    if show == "moving":
        # MOVING (posts.moving_page): the posts drawn back on most this week,
        # one page, most first.
        from .posts import moving_page
        page, nxt = moving_page(me)
        return page, nxt, "moving"
    if show != "following" or me is None:
        page, nxt = feed_page(before, viewer=me)
        return page, nxt, "everyone"
    if before and not is_following_cursor(before):
        # Somebody who follows nobody: Following is everyone's, under the card.
        page, nxt = feed_page(before, viewer=me)
        return page, nxt, "following"
    them = circle(me)
    if not them:
        if before:
            # Following's own cursor, from before they stopped following
            # everybody: everyone's carries on from there, the card not again.
            page, nxt = feed_page(before[len(_FOLLOWING):] or None, viewer=me)
            return page, nxt, "following"
        page, nxt = feed_page(None, viewer=me)
        return [{"extra": "none"}, {"extra": "fresh"}] + page, nxt, "following"
    ids = {pid for pid, _ in them} | {me.id}
    if before and before.startswith(_REST):
        page, nxt = _rest(me, ids, before[len(_REST):] or None, PAGE)
        return page, (_REST + nxt if nxt else None), "following"
    page, nxt = feed_page(before[len(_FOLLOWING):] if before else None, viewer=me, among=followed_ids(me))
    if nxt:
        return page, _FOLLOWING + nxt, "following"
    rest, rnxt = _rest(me, ids, None, max(PAGE - len(page), _REST_MIN))
    # A post somebody you follow reposted is shown once, as their repost.
    shown = {e["post"].id for e in page if e.get("kind") == "p"}
    rest = [e for e in rest if not (e.get("kind") == "p" and e["post"].id in shown)]
    items = page + [{"extra": "caught"}]
    if rest or rnxt:
        items += [{"extra": "fresh"}] + rest
    return items, (_REST + rnxt if rnxt else None), "following"


def home_top(items):
    """The token of the first card `items` hold (posts._cursor: its time and
    which card), or None: where Home's page begins, for /home/new to count
    what has come in above it. Markers are not cards."""
    from .posts import _cursor
    first = next((i for i in items if "extra" not in i), None)
    return _cursor(first) if first is not None else None


#: Faces the pill shows at most (the mock: "up to three").
NEW_FACES = 3


def home_by(entry):
    """Who put a card on Home: a repost's reposter, else its author."""
    return entry.get("by") or entry.get("who")


def home_drawn(entry):
    """Whether a card of Home's is a drawing: a post's, or a reposted
    comment's, with a skribl of its own (a quote of words alone has none)."""
    thing = entry.get("post") if entry.get("kind") == "p" else entry.get("comment")
    return thing is not None and bool(thing.skribl_id)


def home_new(me, show, since):
    """NEW DRAWINGS (the owner's "All yes", Nov 28, to the mock): the cards
    Home's `show` holds above `since` (a token of home_top's), newest first,
    and whether there may be more than a page of them: (entries, more).
    ABOVE IS THE TOP OF THE FEED, nothing else: on Following, the part of
    the people you follow (and you), never everybody else's under it, which
    a new post of theirs joins down there, where Home would put it; on
    Everyone, everyone's. By home_items, so a block, a mute, a takedown and
    the one-card-a-post rule are Home's own.
    NEVER YOUR OWN: a post or a repost of yours is not news to you (a
    minute after your own repost the pill would have said "1 new drawing",
    with no face), and it does not come in: what the pill counts is what
    the tap brings."""
    from .posts import _uncursor
    # MOVING is an order, not a stream: nothing comes in above its top.
    if show == "moving":
        return [], False
    # A Home that opened with no card at all has no token: all of it is new.
    at = _uncursor(since) if since else None
    if since and at is None:
        return [], False
    items, nxt, _ = home_items(me, show)
    lead, cut = [], False
    for i in items:
        if "extra" in i:
            if lead:
                cut = True           # the people you follow end here, on this page: all of them are in it
                break
            continue                 # Following before you follow anybody: its card first, everyone's under it
        lead.append(i)
    new, ended = [], True
    for e in lead:
        if at is not None and (as_utc(e["at"]), e["key"]) <= at:
            ended = False
            break
        by = home_by(e)
        if by is not None and by.id == me.id:
            continue
        new.append(e)
    # The page ran out above `since`, and goes on: there may be more than a page.
    return new, bool(new) and ended and not cut and bool(nxt)


def home_cards(items, me):
    """`items` with each entry made a card (posts.cards: one read of each
    kind for all of them), the markers as they are. An entry the viewer is
    shown no card for (a comment reposted whose way runs through somebody
    hidden from them: the comment thread, step 3) leaves no gap."""
    from .posts import cards
    entries = [i for i in items if "extra" not in i]
    made = iter(cards(entries, me, aligned=True)) if entries else iter(())
    out = []
    for i in items:
        card = i if "extra" in i else next(made)
        if card is not None:
            out.append(card)
    return out


# ---- the routes ---------------------------------------------------------------------

def register(bp):
    """Add the follows' routes to the site's blueprint."""

    @bp.post("/@<handle>/follow")
    @_rests(json_answer=True)
    def follow(handle):
        """Follow somebody, or stop: {following: true or false}."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("follow", "person|" + me.public_id):
            return _json_error("limited", 429)
        from .comments import may_comment
        if not may_comment(me):
            # Taken down (Your Reports): nothing new from the account.
            return _json_error("taken_down", 403)
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not isinstance(body.get("following"), bool):
            return _json_error("bad", 400)
        who = _person_by_handle(handle)
        if who is None or who.id == me.id or who.taken_down_at is not None or between(me, who):
            # Nobody by that name, yourself, taken down, or a block either way.
            return _json_error("gone", 404)
        sess = site().session()
        pair = sa.and_(Follow.follower_id == me.id, Follow.followed_id == who.id)
        if body["following"]:
            row = sess.execute(sa.select(Follow).where(pair)).scalar_one_or_none()
            if row is None:
                try:
                    with sess.begin_nested():
                        sess.add(Follow(follower_id=me.id, followed_id=who.id))
                        sess.flush()
                except sa.exc.IntegrityError:
                    pass            # followed a moment ago, from another tap: one row
                # A NUDGE, where their device has New followers on (push.py):
                # the first time only, as Activity says it.
                from .push import note
                note(who.id, me.id, "follows")
            elif row.ended_at is not None:
                # Following again: the first time stays, so they aren't told twice.
                row.ended_at = None
        else:
            sess.execute(sa.update(Follow).where(pair, _on()).values(ended_at=utcnow())
                         .execution_options(synchronize_session=False))
        sess.flush()
        # THE COUNTS FOLLOW THE TAP: their page's counts as it shows them to
        # you, in its own markup (follows.js puts them in while unseen); and
        # yours, for a tap on your own page (a row of your follows sheet),
        # where the counts on the page are your own.
        return jsonify({"ok": True, "following": is_following(me, who),
                        "counts": render_template("social/_follow_counts.html", n=counts(me, who), mine=False),
                        "mine": own_counts(me)})

    @bp.get("/home/new")
    @_rests(json_answer=True)
    def home_new_route():
        """NEW DRAWINGS (the owner's "All yes", Nov 28, to the mock): {n,
        words ("drawings", or "posts" when one of them is words alone),
        faces (who drew them, or reposted them, up to three, newest first,
        the face's own markup), top (the newest one's token, for the next
        ask), more (more than a page: Home afresh)}; with cards=1 also html
        (their cards, as Load more's). Asked once a minute while Home is in
        front, on coming back to it, and by Home tapped at the top; the
        cards only by the tap that brings them in (follows.js).
        LIGHT BY ITSELF (main red after #1159): the ask every minute reads
        Home's page and nothing more. It renders no card and writes no row
        (no rate limit: it is a read, as Load more is), since every Home
        left open asks it: on main's run, each person's own page in the
        suites, idle on Home, building cards and writing a try a minute,
        made the server slow enough to fail other people's requests."""
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        show = request.args.get("show")
        since = request.args.get("since") or ""
        cards = request.args.get("cards") == "1"
        new, more = home_new(me, show if show in HOME_FEEDS else home_shows(me), since)
        if not new:
            resp = jsonify({"n": 0, "words": "drawings", "faces": [], "top": since, "more": False,
                            **({"html": ""} if cards else {})})
        else:
            faces, seen = [], set()
            for e in new:
                who = home_by(e)
                if who is None or who.id in seen:
                    continue
                seen.add(who.id)
                faces.append(who)
                if len(faces) == NEW_FACES:
                    break
            drawings = all(home_drawn(e) for e in new)
            out = {"n": len(new), "words": "drawings" if drawings else "posts",
                   "faces": [render_template("social/_home_new_face.html", who=w, me=me).strip() for w in faces],
                   "top": home_top(new), "more": more}
            if cards and not more:
                out["html"] = render_template("social/_post_cards.html", cards=home_cards(new, me), me=me)
            resp = jsonify(out)
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.post("/home/show")
    @_rests(json_answer=True)
    def home_show():
        """What Home opens on, as picked on its pill: {show}."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("home-pick", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        show = body.get("show") if isinstance(body, dict) else None
        if show not in HOME_FEEDS:
            return _json_error("bad", 400)
        site().session().execute(sa.update(Person).where(Person.id == me.id).values(home_feed=show))
        site().session().flush()
        return jsonify({"ok": True, "show": show})

    @bp.get("/follows/more")
    @_rests(json_answer=True)
    def follows_more():
        """LOAD MORE, IN YOUR FOLLOWS SHEET (the outside review's B04): the
        next page of your own Followers or Following after `before` ({html,
        next}), as Letters' Load more answers. Yours alone: it reads only the
        signed-in person's lists, so nobody is ever sent anybody else's."""
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        which = request.args.get("list")
        if which not in ("followers", "following"):
            return _json_error("bad", 400)
        got = people_page(me, which, request.args.get("before") or None)
        if got is None:
            return _json_error("bad", 400)
        rows, nxt = got
        back = following_ids(me, [p.id for _f, p in rows]) if which == "followers" else set()
        resp = jsonify({"html": render_template("social/_follow_rows.html", rows=rows, which=which, back=back),
                        "next": nxt})
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    return bp
