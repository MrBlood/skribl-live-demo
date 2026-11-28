"""Quiet this post (the owner's "all yes" to Talking, mocked, Nov 28; from the
Bluesky diagnostic: Bluesky's Mute thread; docs/SOCIAL-SITE.md section 64).

    /p/<id>/quiet   POST {quiet}: you stop hearing about a post, or hear
                    about it again (JSON: {ok, quiet})

IN EVERY POST'S ⋯ ("Quiet this post", with a line under it saying what it
does; "Hear about this post again" once it is quiet), yours and anybody's you
can see. The sheet goes down and the site's toast says it, with Undo
(posts.js).

WHAT GOES QUIET (activity.listing and dot, and so the nudges, which are
Activity's own rows): the post's comments and replies, its draw-backs, its
likes, its reposts and quotes, and the mentions of you in its comments, or in
it. Nobody is muted, nobody is told, and the post itself is as it was:
on Home, its page, its counts. A post quieted is one person's row
(social_quiet_posts), unique per pair.

DELETING IS REAL AND SAID IN CODE: a post goes with its rows (drop_post_quiet,
from posts.drop_post), an account with its own (drop_person_quiet, from
accounts.delete_person); the ON DELETE CASCADEs are the net under that.
"""
import sqlalchemy as sa
from flask import jsonify, request

from .accounts import _json_error, _rests
from .models import Post, QuietPost
from .security import current_person, origin_ok, over, site, token_ok


def quiet_post_ids(me):
    """The ids of the posts `me` quieted (a set; empty for nobody)."""
    if me is None:
        return frozenset()
    return frozenset(site().session().execute(
        sa.select(QuietPost.post_id).where(QuietPost.person_id == me.id)).scalars().all())


def drop_post_quiet(post_id):
    """A post's quiet rows, whoever's (from posts.drop_post)."""
    site().session().execute(sa.delete(QuietPost).where(QuietPost.post_id == post_id)
                             .execution_options(synchronize_session=False))


def drop_person_quiet(person_id):
    """A person's quiet rows (from accounts.delete_person)."""
    site().session().execute(sa.delete(QuietPost).where(QuietPost.person_id == person_id)
                             .execution_options(synchronize_session=False))


def register(bp):
    """Add Quiet's route to the site's blueprint."""

    @bp.post("/p/<public_id>/quiet")
    @_rests(json_answer=True)
    def quiet_post(public_id):
        """You stop hearing about a post you can see, or hear about it again."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("quiet", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not isinstance(body.get("quiet"), bool):
            return _json_error("bad", 400)
        from .watch import seen_card
        card = seen_card(str(public_id)[:32], me)
        if card is None:
            return _json_error("gone", 404)
        sess = site().session()
        pid = card["post"].id
        row = sess.execute(sa.select(QuietPost).where(QuietPost.person_id == me.id, QuietPost.post_id == pid)).scalar_one_or_none()
        if body["quiet"] and row is None:
            try:
                with sess.begin_nested():
                    sess.add(QuietPost(person_id=me.id, post_id=pid))
                    sess.flush()
            except sa.exc.IntegrityError:
                pass                                  # quieted a moment ago, from another tap
        elif not body["quiet"] and row is not None:
            sess.delete(row)
        sess.flush()
        return jsonify({"ok": True, "quiet": body["quiet"]})
