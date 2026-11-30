"""FLOWS: drawings full screen, one after another, each drawing itself (the
owner's "all yes", Nov 28, to the Watch mock's B; DECISIONS.md, "Watch").
CALLED FLOWS (the owner, Nov 28: "Let's call the watch, reel, shorts thing
we're doing.. call it flows I think that sounds cool"): every word a person
reads and its address say Flows; this module and its names keep the word it
was built under (watch.py, watch.js, watch.html, .wt-*, body.watching).
Watch is still the drawing's own (Watch again, the Pad's Watch).

From the Bluesky diagnostic: Bluesky's full-screen video feed, remade for
replays. A page of its own, `/social/flows`, showing the posts of Home's
Following or Everyone (?show=, else the viewer's own pick, follows.home_shows)
that have a drawing, each as its post's own card (posts.cards, _post.html
post_card), so the heart, the comments, Draw back, the ⋯ and every sheet are
the ones the site already has. watch.js lays each card over the whole screen,
plays the one in view and moves on only when it is swiped. ?start=<post>
opens on that post, Home's after it (a post's full screen carries on into
Flows by a swipe up: lib/postfull.js, the post's `next`).

    /social/flows          the page (signed in; anybody else is sent to Home)
    /social/flows/more     the next page, {html, next}: its cards, drawings only
    /social/watch          its address before Nov 28: Flows, its ?show and
                           ?start kept (a link from before still lands)

Nothing is stored and nothing is new in the database: it reads Home's own
pages (follows.home_items), and a page that holds no drawing is skipped over,
at most a few pages at a time, so the list never comes back empty while more
is there.
"""
from flask import jsonify, redirect, render_template, request, url_for

from .accounts import _page, _rests
from .models import HOME_FEEDS
from .security import current_person

#: How many of Home's pages one ask may read looking for drawings.
_PAGES = 4


def _drawn(cards):
    """The cards Watch shows: a post's, with a drawing, not taken down."""
    # THE ANSWERS LINE (Draw-backs on Home, posts.answers_of) is on a slide
    # too (the owner's "Yes, as shown" to the round-two mock, Nov 29): under
    # the words, the drawing giving up its height (social.css, WATCH).
    return [c for c in cards if not c.get("extra") and c.get("kind") != "c"
            and c.get("post") is not None and c["post"].skribl_id and not c.get("down")]


def watch_items(me, show, before=None, start=None):
    """(cards, next cursor or None, show): Home's `show` for `me` from
    `before`, its drawn posts made cards, reading on past pages with none.
    `start`: a post's public id, which comes first (seen_card's rule), and
    is not shown again after it."""
    from .follows import home_cards, home_items
    got, nxt, shown = [], before, show
    for _ in range(_PAGES):
        items, nxt, shown = home_items(me, show, nxt)
        got += _drawn(home_cards(items, me))
        if got or not nxt:
            break
    if start:
        one = seen_card(start, me)
        first = _drawn([one]) if one else []
        if first:
            got = first + [c for c in got if c["post"].public_id != start]
    return got, nxt, shown


def seen_card(public_id, me):
    """A post's card for `me`, or None, by its own page's rule (posts
    _seen_post): hidden by a block either way, and once it or its maker is
    taken down, from all but its maker."""
    import sqlalchemy as sa
    from .models import Person, Post
    from .posts import cards
    from .safety import between
    from .security import site
    if not public_id or len(public_id) > 32:
        return None
    found = site().session().execute(sa.select(Post, Person).join(Person, Post.person_id == Person.id)
                                     .where(Post.public_id == public_id)).first()
    mine = found is not None and me is not None and found[1].id == me.id
    if (found is None or between(me, found[1])
            or (not mine and (found[0].taken_down_at is not None or found[1].taken_down_at is not None))):
        return None
    return cards([found], me)[0]


def register(bp):
    """Add Flows' routes to the site's blueprint."""

    @bp.get("/flows")
    @_rests()
    def watch():
        """Flows: the posts of Home's Following or Everyone with a drawing,
        one at a time over the whole screen (watch.js)."""
        from .follows import home_shows
        me = current_person()
        if me is None:
            return redirect(url_for("social.home"))
        show = request.args.get("show")
        if show not in HOME_FEEDS:
            show = home_shows(me)
        start = (request.args.get("start") or "")[:32] or None
        cards, nxt, show = watch_items(me, show, None, start)
        # NOT hide_nav: that would take Make (the composer) with it, and Draw
        # back needs it. The bar and the top step aside by CSS (body.watching).
        return _page("watch.html", here="watch", cards=cards, next=nxt, show=show)

    @bp.get("/watch")
    def watch_was():
        """Flows' address before it was called Flows (Nov 28): a link from
        then lands there, with what it asked for."""
        keep = {k: request.args[k] for k in ("show", "start") if request.args.get(k)}
        return redirect(url_for("social.watch", **keep))

    @bp.get("/watch/more")          # a page opened before the name, still asking
    @bp.get("/flows/more")          # first, so url_for says this one
    @_rests(json_answer=True)
    def watch_more():
        """The next of Flows' drawings, {html, next}, from Home's cursor."""
        from .follows import is_following_cursor
        me = current_person()
        if me is None:
            return jsonify({"html": "", "next": None})
        before = request.args.get("before") or None
        show = "following" if before and is_following_cursor(before) else request.args.get("show")
        if show not in HOME_FEEDS:
            show = "everyone"
        cards, nxt, _shown = watch_items(me, show, before)
        html = render_template("social/_watch_cards.html", cards=cards, me=me)
        return jsonify({"html": html, "next": nxt})
