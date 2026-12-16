"""FIRST STEPS: three short screens right after joining (the owner's "All
yes", Nov 29, to the first-steps mock's A; DECISIONS.md, "First steps").

The review of Nov 29 found the first minute the weak spot: someone who had
just joined landed on everyone's posts with no hello, an empty face and five
empty tabs. Now joining lands here, once, and each screen is one thing you
do, with a drawing in it:

    1. Hi <name>. Your face: the face sheet's own doors (_face.html, the
       first one big). Skipped by someone who has one already.
    2. Watch three artists. Three of the month's most drawn-back artists, a
       different three for each person who joins (three_artists), each
       drawing in its card one after another, with Follow.
    3. Say hi to Blooby. His card, a post by Blooby's own account (blooby),
       and Draw back: the site's own, so it plays his, then yours.

"Not now" (or Next) goes on from each; Back goes to the step before; the
last step, or a hello posted, ends on Home, which says "Welcome to Blooby."
once (posts.NOTES "welcome"). first.js glides from one to the next; without
it each step is its own address (?step=), so every way through works.

    /social/first      the steps (signed in; anybody else is sent to Home)

BLOOBY'S OWN ACCOUNT. The site makes it, with one post, his card (the Pad
drawing of the card How it works plays, kept as the site's own copy in
static/brand/blooby-card.json; the waving Flip has a loop, and Draw back
doesn't take a loop yet), the first
time a newcomer needs it, on any site Skribl runs as: it never depends on a
host. His handle is reserved (accounts.RESERVED), so nobody else can hold
it; he has no passkey, so nobody signs in as him. His face is the Home
Screen icon (the owner's rule: where the app shows him, he is the icon),
said by _post.html's face(). His card's draw-backs fill with everyone's
hellos.
"""
import json
import os
import random
from datetime import timedelta

import sqlalchemy as sa
from flask import redirect, request, url_for
from sqlalchemy.orm import aliased

from .accounts import _page, _rests
from .models import Person, Post, new_person_id, utcnow
from .security import current_person, site

#: Blooby's own handle (reserved, accounts.RESERVED), and his card's address:
#: internal names, which stay whatever he is called.
BLOOBY = "blooby"
BLOOBY_POST = "hiblooby"


def blooby_name():
    """THE MASCOT'S NAME AND BIO, made from the brand's mascot_name (the
    owner's naming brief, Dec 16; social/brand.py) as his account is made,
    once: an account already made keeps the name and bio it was given (what
    is in the database is never rewritten by a rename)."""
    from .brand import current
    name = current().mascot_name
    return name, f"Hi! I’m {name}. Draw back on my card to say hi."
BLOOBY_WORDS = "Hi! Draw back to say hi."
#: The drawing his card holds and its still, the site's own copies (social/static/brand/): the Pad drawing of the
#: card How it works plays (Skribl's help/demos/blooby-card.json), which can be drawn back on.
BRAND = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static", "brand")

#: How far back "this month" looks, how many artists are drawn from, and how many are shown.
MONTH = timedelta(days=30)
POOL = 9
SHOWN = 3


def is_blooby(who):
    """Whether a person row (or snapshot) is Blooby's own account."""
    return who is not None and (getattr(who, "handle_key", None) or str(getattr(who, "handle", "")).lower()) == BLOOBY


def _card_payload():
    """His card's drawing, and its still: the card the Pad paints when it
    posts (lib/postedcard.js), painted by the Pad itself from this drawing
    (harness/tools/make_blooby_card.py, social/static/brand/blooby-card.*),
    since nothing on the server paints one. Without it his card would rest
    blank wherever it isn't playing."""
    import base64
    with open(os.path.join(BRAND, "blooby-card.json"), encoding="utf-8") as fh:
        body = json.load(fh)
    payload = body.get("payload", body) if isinstance(body, dict) else None
    if not isinstance(payload, dict):
        return None
    for ext, kind in (("jpg", "jpeg"), ("png", "png"), ("webp", "webp")):
        still = os.path.join(BRAND, "blooby-card." + ext)
        if os.path.exists(still):
            with open(still, "rb") as fh:
                payload = dict(payload, thumbnail=f"data:image/{kind};base64," + base64.b64encode(fh.read()).decode("ascii"))
            break
    return payload


def blooby():
    """(person, post): Blooby's own account and his card, made the first time
    they are asked for, and found after that. Two newcomers at once make one
    of each: the handle and the card's address are each unique, and the one
    who loses reads the other's."""
    from skribl import SkriblRejected, SkriblUnavailable, create_post
    from .drawback import drawable
    from .people import write_words
    sess = site().session()
    who = sess.execute(sa.select(Person).where(Person.handle_key == BLOOBY)).scalar_one_or_none()
    if who is None:
        now = utcnow()
        name, bio = blooby_name()
        row = Person(public_id=new_person_id(), handle=BLOOBY, handle_key=BLOOBY, display_name=name,
                     user_handle=os.urandom(32), is_admin=False, session_gen=1, age_confirmed_at=now,
                     created_at=now, bio=bio)
        try:
            with sess.begin_nested():
                sess.add(row)
                sess.flush()
                write_words(row)
            who = row
        except sa.exc.IntegrityError:
            who = sess.execute(sa.select(Person).where(Person.handle_key == BLOOBY)).scalar_one_or_none()
        if who is None:
            return None, None
    card = sess.execute(sa.select(Post).where(Post.public_id == BLOOBY_POST)).scalar_one_or_none()
    if card is None:
        payload = _card_payload()
        if not isinstance(payload, dict):
            return who, None
        drawing = dict(payload)
        drawing["visibility"] = "unlisted"
        drawing["title"] = BLOOBY_WORDS
        try:
            made = create_post(drawing, author_id=who.public_id)
        except (SkriblRejected, SkriblUnavailable):
            return who, None
        row = Post(public_id=BLOOBY_POST, person_id=who.id, words=BLOOBY_WORDS, skribl_id=made.public_id,
                   undrawable=drawable(drawing))
        try:
            with sess.begin_nested():
                sess.add(row)
                sess.flush()
            card = row
        except sa.exc.IntegrityError:
            card = sess.execute(sa.select(Post).where(Post.public_id == BLOOBY_POST)).scalar_one_or_none()
    if card is not None and (card.taken_down_at is not None or not card.skribl_id):
        return who, None
    return who, card


def three_artists(me, now=None):
    """[(post, person)]: up to three artists for `me` to watch, each with the
    drawing of theirs most drawn back on this month. THE MONTH'S MOST DRAWN
    BACK (the owner's "All yes"): draw-backs made in the last 30 days, by
    whose drawing they answered (no one's on their own), the nine most; then,
    while fewer than nine, whoever drew most this month, then whoever drew
    last. A DIFFERENT THREE FOR EACH PERSON WHO JOINS, so it's never the same
    three for everyone: three of the nine, picked by `me`'s own id, so the
    same three come back on a reload. Never `me`, Blooby, anybody taken down
    or with a block either way, nor a drawing taken down or hidden from the
    Gallery."""
    from .safety import between
    sess = site().session()
    now = now or utcnow()
    since = now - MONTH
    # A drawing of their own: not taken down, not hidden from the Gallery, neither a draw-back nor a quote.
    alive = sa.and_(Post.taken_down_at.is_(None), Post.skribl_id.isnot(None), Post.gallery_hidden_at.is_(None),
                    Post.is_drawback.is_(False), Post.is_quote.is_(False))

    def fine(pid):
        who = sess.get(Person, pid)
        if who is None or who.id == me.id or who.taken_down_at is not None or is_blooby(who) or between(me, who):
            return None
        return who

    picked, seen = [], set()

    def take(pid, post):
        if pid in seen or post is None or len(picked) >= POOL:
            return
        who = fine(pid)
        if who is None:
            return
        seen.add(pid)
        picked.append((post, who))

    # The month's draw-backs, by whose drawing they answered, most first; each
    # artist's own drawing most drawn back on. ONE RULE FOR BOTH (an outside
    # review, Nov 29: the drawing's choice counted what the ranking did not):
    # a draw-back counts as the site counts one under a drawing
    # (posts.drawbacks: not taken down, its maker not taken down, not hidden
    # from the drawing by that drawing's maker), and never one on your own.
    # AND ON A DRAWING THAT CAN BE SHOWN (the same reviewer's deeper pass:
    # draw-backs on a drawing the row could never show raised its maker
    # anyway): the drawing it answered is one of theirs their row may show,
    # `alive`'s rule (not taken down, not hidden from the Gallery, neither a
    # draw-back nor a quote), for the ranking and the drawing alike.
    answered, maker = aliased(Post), aliased(Person)
    counted = sa.and_(Post.is_drawback.is_(True), Post.created_at >= since, Post.drawn_on_owner_id.isnot(None),
                      Post.drawn_on_owner_id != Post.person_id, Post.taken_down_at.is_(None),
                      Post.drawn_on_hidden_at.is_(None),
                      sa.exists().where(maker.id == Post.person_id, maker.taken_down_at.is_(None)))
    showable = sa.and_(answered.id == Post.drawn_on_id, answered.person_id == Post.drawn_on_owner_id,
                       answered.taken_down_at.is_(None), answered.skribl_id.isnot(None),
                       answered.gallery_hidden_at.is_(None), answered.is_drawback.is_(False),
                       answered.is_quote.is_(False))
    n = sa.func.count(Post.id).label("n")
    rows = sess.execute(
        sa.select(Post.drawn_on_owner_id, n).join(answered, showable).where(counted)
        .group_by(Post.drawn_on_owner_id).order_by(n.desc(), Post.drawn_on_owner_id).limit(POOL * 4)).all()
    for pid, _n in rows:
        if len(picked) >= POOL:
            break
        best = sess.execute(
            sa.select(answered).join(Post, showable)
            .where(counted, answered.person_id == pid)
            .group_by(answered.id).order_by(sa.func.count(Post.id).desc(), answered.created_at.desc()).limit(1)
        ).scalar_one_or_none()
        take(pid, best)
    # Fewer than nine: whoever drew most this month, then whoever drew last.
    for recent in (True, False):
        if len(picked) >= POOL:
            break
        q = sa.select(Post.person_id, sa.func.count(Post.id).label("k"), sa.func.max(Post.created_at).label("at")).where(alive)
        if recent:
            q = q.where(Post.created_at >= since)
        q = q.group_by(Post.person_id).order_by(sa.desc("k") if recent else sa.desc("at"), Post.person_id).limit(POOL * 4)
        for pid, _k, _at in sess.execute(q).all():
            if len(picked) >= POOL:
                break
            if pid in seen:
                continue
            last = sess.execute(sa.select(Post).where(Post.person_id == pid, alive)
                                .order_by(Post.created_at.desc()).limit(1)).scalar_one_or_none()
            take(pid, last)
    if len(picked) <= SHOWN:
        return picked
    chosen = sorted(random.Random(me.public_id).sample(range(len(picked)), SHOWN))
    return [picked[i] for i in chosen]


def register(bp, skribl_blueprint="skribl"):
    """Add the first steps' page to the site's blueprint."""

    @bp.get("/first")
    @_rests()
    def first():
        """The first steps (first.html): your face, three artists, Blooby."""
        from .follows import is_following
        from .posts import cards
        me = current_person()
        if me is None:
            return redirect(url_for("social.home"))
        artists = three_artists(me)
        art_cards = [c for c in cards(artists, me, words=False) if c and c.get("sk")] if artists else []
        following = {c["who"].id: is_following(me, c["who"]) for c in art_cards}
        _bw, card = blooby()
        his = None
        if card is not None:
            got = cards([(card, _bw)], me, words=False)
            his = got[0] if got and got[0] and got[0].get("sk") and got[0].get("drawable") else None
        steps = ([] if me.face_id else ["face"]) + (["artists"] if art_cards else []) + (["blooby"] if his else [])
        try:
            at = max(1, min(len(steps), int(request.args.get("step") or 1))) if steps else 1
        except ValueError:
            at = 1
        if not steps:
            return redirect(url_for("social.home", note="welcome"))
        return _page("first.html", here="first", steps=steps, at=at, artists=art_cards, following=following,
                     his=his, who=me,
                     face_compose=url_for(skribl_blueprint + ".skribl_editor", compose=1, face=1),
                     # A face kept goes on to the screen after it. Keeping it takes the face's own
                     # step away (it is asked for only while there is no face), so that screen is
                     # the new first, ?step=1 (an outside review, Nov 29: ?step=2 skipped the artists).
                     then=url_for("social.first", step=1) if len(steps) > 1 else url_for("social.home", note="welcome"),
                     end=url_for("social.home", note="welcome"))
