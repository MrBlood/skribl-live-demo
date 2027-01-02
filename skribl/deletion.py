"""Taking a Skribl back: deletion and revocation, for both callers.

    from skribl import delete_post, set_post_visibility, SkriblNotFound

    try:
        delete_post(public_id, author_id=current_user.id)
    except SkriblNotFound:
        abort(404)
    else:
        db.session.delete(my_feed_row)
        db.session.commit()

WHY THIS MODULE EXISTS. An external review of v277 put it plainly: the API
"supports creation and reading but no obvious delete, archive, revoke, or
visibility-update operation for an already published Skribl", and for a product
whose whole surface is sharing, that is the gap that matters. People share the
wrong drawing, publish something private, pick the wrong audience, delete the
host post the Skribl was attached to, or are asked to take something down.

THE FOUNDATION WAS ALREADY HERE AND WAS ALREADY TESTED. `SkriblPostMedia`
carries `ON DELETE CASCADE`, `storage.sweep_orphans()` collects the bytes, and
`verify_deletion_foundation.py` runs the whole sequence on PostgreSQL — post a
Skribl with a photo, delete the row, prove `/media/<key>` then REFUSES, prove
the sweeper names and removes the object. Its docstring says the host-controls
proposal "puts delete_skribl() first on the build order" and that the claim
"has never been executed". This module is that function; nothing underneath it
changed.

WHAT THIS IS NOT. It is not a second deletion path. There was no first one, and
there is exactly one here — the HTTP route calls these functions and adds
nothing but status codes. ("when it exists at all" stood here until v281 and
was a leftover of v278, when the routes were registered only for a host that
had wired an identity; they ship for every deployment now.) That direction is the same one
`creation.py` records, and for the same reason: two functions that both "delete
a post and clean up its associations" is how one of them quietly stops running.

DELETE AND REVOKE ARE DIFFERENT PRODUCTS, and both are offered because the
visibility column already says they are. `delete_post` removes the row: the
share URL 404s, the associations cascade, the bytes become sweepable.
`set_post_visibility` changes who may read it: an unlisted post revoked to
private is still the author's, still in their library, and no longer reachable
by the link they sent. Collapsing the two would force "I regret sharing this"
to mean "destroy it", which is not the same wish.

AUTHORISATION HAPPENS BEFORE ANY DESTRUCTIVE WORK, and it does not tell you
what it refused. A missing post and a post belonging to somebody else raise the
SAME `SkriblNotFound`, so the API cannot be walked to learn which public ids
exist or who owns them. That is why there is no `SkriblForbidden` here: a
distinct exception would be the disclosure, however carefully the route
translated it.

  author_id=None means "the caller has not authenticated anybody" and is
  REFUSED for a post that has an author, rather than treated as a superuser.
  A management command that genuinely must delete anything passes
  `require_author=False`, in code, once — the same shape as `csrf=False`.

  A post whose `user_id` IS NULL — the standalone app's own posts, which have
  no author because nothing signed in — cannot be claimed by merely
  authenticating: no user_id matches NULL, so no host user can delete another
  visitor's anonymous post. It IS deletable by whoever holds its capability
  (v279), and by an operator passing `require_author=False`.

  This paragraph said "can only be deleted with require_author=False" until
  v281, which was true when written and was falsified by the capability three
  releases earlier — in the header of the module whose own
  `_authorised_post()` lists the token as one of its three ways to say yes.

TRANSACTIONS ARE THE HOST'S, exactly as in `creation.py`. These functions
flush; they never commit and never roll back the outer transaction. The host's
own row and the Skribl go together or neither does.

THE BYTES ARE NOT DELETED HERE, deliberately. Media objects are content
addressed, so the photo in the post you are deleting may be the same object as
the photo in a post you are not; only a reference count taken across the whole
table can say, and that is `sweep_orphans()`'s job. It is also conservative by
design — `older_than_seconds`, plus the pending-claim protocol
`SkriblPendingMedia` documents — because deleting a live object is unrecoverable
and keeping a dead one costs storage. Deleting bytes inline here would throw all
of that away for the one caller least able to reason about it.

WHAT THIS GUARANTEES, AND THE ONE PLACE IT DOES NOT. Deleting a post removes
its association rows, and `/media/<key>` authorises through exactly those, so
the object stops being reachable THROUGH SKRIBL immediately.

That used to be written here as an unconditional promise, and an audit of v278
caught it contradicting `routes.py` twenty lines from where the exception is
documented: a deployment that sets `SKRIBL_PUBLIC_MEDIA_CACHE=1` lets a shared
cache hold public media, and a shared cache does not re-run `visible_to()`. So
for that deployment, and only that one, a deleted object can still be served
by a CDN or proxy that already has it.

The window is now bounded to `routes.PUBLIC_MEDIA_MAX_AGE` (five minutes) and
the `immutable` directive is gone, so the promise is late rather than false.
Closing it entirely needs a purge hook the deployment supplies; until one
exists, a deployment for which "deleted" must mean "gone this instant" should
leave the opt-in off, which is the default.

Two contradictory statements about the same behaviour is worse than either
being wrong alone, because each looks corroborated by the other — the same
shape as the two byte ratchets that disagreed about `audiosession.js`.
"""
import hashlib
import hmac

import sqlalchemy as sa

from .models import (SkriblPost, SkriblReport, normalise_user_id,
                     session, visibility_held, visibility_values)
from .bloobs import drop_bloob
from .papers import drop_paper
from .pictures import drop_pictures
from .storage import drop_media


def hash_delete_token(token):
    """The stored form of a revocation capability.

    SHA-256 of the raw token, hex. Deliberately a plain digest and not a
    password hash: the token is 256 bits of `secrets.token_urlsafe(32)`, not a
    human-chosen secret, so there is no dictionary to slow an attacker down
    against and bcrypt/argon2 would buy nothing but latency on every delete.
    What matters is that the stored value cannot be turned back into a usable
    token, and a digest gives that.
    """
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _token_matches(token, stored_hash):
    """Constant-time comparison, and a hard no for a post with no capability.

    `stored_hash` is NULL for every post created before v279 and for every post
    that HAS an owner. Returning False for those is the whole point: an owned
    post is authorised by ownership, and letting an empty token match an empty
    hash would make every pre-v279 anonymous post deletable by anybody.
    """
    # A JSON body can carry any type here; only a string is a token (a number
    # or a list reached .encode() and answered 500 -- third review).
    if not isinstance(token, str) or not token or not stored_hash:
        return False
    return hmac.compare_digest(hash_delete_token(token), stored_hash)


class SkriblNotFound(LookupError):
    """No post the caller may act on.

    Raised BOTH for a post that does not exist and for one the caller does not
    own. The conflation is the point — see the module header. Routes should
    answer 404.
    """

    status = 404

    def __init__(self, message="No such Skribl."):
        super().__init__(message)
        self.message = message


class SkriblChanged(SkriblNotFound):
    """It has been changed since the caller had it: this id is an earlier version's
    (in_hand). Said only to whoever may change it, and its words are safe to show."""

    def __init__(self, message="This drawing has been changed since you opened it. Open it again first."):
        super().__init__(message)


class SkriblRefused(ValueError):
    """The operation is not one this post can be asked to perform.

    A visibility value outside the accepted set, in practice. Distinct from
    SkriblNotFound because it says nothing about whether a post exists: the
    caller's own argument was wrong, and it is wrong before any lookup.
    """

    status = 400

    def __init__(self, message):
        super().__init__(message)
        self.message = message


def _authorised_post(public_id, author_id, require_author, delete_token=None):
    """The post, or SkriblNotFound. The ONLY lookup either operation uses.

    Written once because "find it" and "check you may have it" must not be two
    steps that a later edit can reorder or half-apply. Every caller below gets
    a post it is already allowed to act on, or an exception.

    THREE WAYS TO SAY YES, checked in this order:

      1. `require_author=False` — the caller has declared, in code, that it is
         acting outside any user (a management command, a takedown script).
      2. A matching `delete_token` — the capability minted when an ANONYMOUS
         post was created. This is the standalone product's whole revocation
         story; see the note on SkriblPost.delete_token_hash.
      3. `author_id` equal to the post's `user_id` — ownership, which is the
         only path a host with real users needs.

    They compose deliberately. A deployment that later grows accounts keeps
    every anonymous post revocable through (2) while new owned posts take (3);
    replacing the capability with accounts instead would strand the whole
    anonymous back-catalogue.
    """
    # (Without the drawing itself, which is the whole weight of the row: most of what is
    # done to one never reads it, and the rest read it with the row in hand.)
    post = (session().query(SkriblPost)
            .options(sa.orm.defer(SkriblPost.payload_json))
            .filter(SkriblPost.public_id == public_id)
            .one_or_none())
    if post is None or (require_author and not _may(post, author_id, delete_token)):
        raise SkriblNotFound()
    return post


def _may(post, author_id, delete_token):
    """The second and the third of those ways, asked of `post` as it is."""
    # The capability first, because it is the one an anonymous caller can
    # possibly satisfy — and it is checked against the post's own hash, so it
    # cannot be used to reach a post it was not minted for.
    if _token_matches(delete_token, post.delete_token_hash):
        return True
    # NULL user_id is an anonymous post. Nobody owns it, so nobody may claim it
    # by merely authenticating — only the capability above or an explicit
    # require_author=False gets through.
    # Normalised, because an integer host passes 42 and the column holds "42".
    # Both sides — see the note in models.visible_to: an unflushed instance
    # still holds whatever the caller put in it.
    return (post.user_id is not None and author_id is not None
            and normalise_user_id(post.user_id) == normalise_user_id(author_id))


def in_hand(public_id, *, author_id=None, require_author=True, delete_token=None, leaving=False, whole=False):
    """A POSTED DRAWING THE CALLER MAY CHANGE, ITS ROW IN HAND AND AS IT IS NOW (hold_newest):
    what every change to one begins with. SkriblNotFound, SkriblChanged.

    ASKED, TAKEN, AND ASKED AGAIN: whose it is may have changed while its row was
    waited for (a drawing with a key that has just become somebody's account's).

    AN EARLIER VERSION IS NOBODY'S TO CHANGE (SkriblChanged). Its id comes from a page
    that has been open since before a change, and so does everything the caller knows:
    that it is in no post, what its picture looks like. Done to the drawing as it is, on
    that word, a Delete pressed on a drawing in no post took the one a post has by now
    (the cold read, Jan 1); done to the old version, as it was until then, it was
    answered as done, and the drawing stayed up.

    BUT ALL OF IT IS MEANT (`whole`: a delete, who may see it), whichever version is
    named, by an operator (`require_author=False`), and by whoever has ITS KEY: a browser
    that never heard the answer to its own change has the id from before it, and no other.
    The key has to be the drawing's as it is now: it is nobody's any more once the drawing
    is in an account (moving.claim)."""
    post = _authorised_post(public_id, author_id, require_author, delete_token)
    if require_author and post.replaced_by:
        if not (whole and _token_matches(delete_token, post.delete_token_hash)):
            raise SkriblChanged()
        author_id = None
    post = take_newest(post, leaving)
    if require_author and not _may(post, author_id, delete_token):
        raise SkriblNotFound()
    return post


def hold_newest(post, leaving=False, itself=False):
    """A DRAWING'S ROW TAKEN UNTIL THIS TRANSACTION ENDS: the id of the one taken, or
    None where the drawing has gone. It is `post`'s own; or, where somebody changed the
    drawing while this waited for it, its newest version's (creation.replace_post).

    TWO THINGS AT ONCE TO ONE DRAWING GO ONE AFTER THE OTHER (Jan 1; harness/
    verify_atonce.py makes each pair of them happen). A change makes a new row and
    empties the one before it, so whoever had looked the drawing up a moment sooner
    was holding what was about to be an old version: a delete took that away and left
    the changed drawing up, a link made private left the new one public, and a play
    was counted on a version nobody sees. Whatever writes to a posted drawing asks
    this first, and reads it after.

    `itself`: an earlier version that was one already is meant as one (a play of the one
    a draw-back answers, kept whole for it). Else it is the drawing that is meant, and so
    its newest (a report; an operator's). Whoever may only change their own asks in_hand.

    THE NEWEST VERSION'S ROW COMES BEFORE THE EARLIER ONES', everywhere. So one that was
    waited for and found changed is let go of again before the newest is asked for:
    somebody changing that one, or taking it back, wants this one next, and each
    would wait for the other. (And a drawing's row before its songs': storage.DatabaseStore.)

    `leaving`: the drawing is being taken back, so nothing may even be being written down
    about it (FOR UPDATE), and a song on its way out of it is waited for and seen, or it
    would be there with no drawing holding it. Else FOR NO KEY UPDATE, which a row that only names it does
    not have to wait for."""
    s, how = session(), {} if leaving else {"key_share": True}
    post_id, newer = post.id, post.replaced_by
    stays = bool(itself and newer)
    while True:
        if newer and not stays:
            post_id = s.execute(sa.select(SkriblPost.id).where(SkriblPost.public_id == newer)).scalar_one_or_none()
            if post_id is None:
                return None
        held = s.begin_nested()
        row = s.execute(sa.select(SkriblPost.replaced_by).where(SkriblPost.id == post_id).with_for_update(**how)).first()
        newer = row and row.replaced_by
        if row is None or stays or not newer:
            held.commit()
            return None if row is None else post_id
        held.rollback()


def take_newest(post, leaving=False):
    """`post` with its row in hand, and as it is now (hold_newest says why); or its
    newest version, where it has been changed. SkriblNotFound where it has gone."""
    s = session()
    held = hold_newest(post, leaving=leaving)
    if held is None:
        raise SkriblNotFound()
    if held != post.id:
        post = s.get(SkriblPost, held, options=[sa.orm.defer(SkriblPost.payload_json)])
    # All of it, for whoever copies it to a new version; and the drawing itself, which
    # is the whole weight of the row, when it is asked for.
    s.refresh(post, [a.key for a in sa.inspect(SkriblPost).column_attrs if a.key != "payload_json"])
    s.expire(post, ["payload_json"])
    return post


def delete_post(public_id, *, author_id=None, require_author=True,
                delete_token=None):
    """Delete a Skribl. Returns the deleted post's public_id.

    Flushes; does not commit. See the module header for the transaction
    contract, the authorisation rule, and why the media bytes are left to the
    sweeper.

    Raises SkriblNotFound if there is no such post OR the caller does not own
    it — the two are deliberately indistinguishable. (SkriblChanged, which is one
    too, where it is their account's and this id is an earlier version's: in_hand.)
    """
    post = in_hand(public_id, author_id=author_id, require_author=require_author, delete_token=delete_token, leaving=True, whole=True)
    # ITS EARLIER VERSIONS GO WITH IT (creation.replace_post; models.py,
    # SkriblPost.replaced_by): the same drawing, as it was before it was
    # changed. Each names the newest, so one indexed read finds them all.
    for earlier in (session().query(SkriblPost)
                    .filter(SkriblPost.replaced_by == post.public_id)
                    .order_by(SkriblPost.id).with_for_update().all()):
        _drop_row(earlier)
    _drop_row(post)
    return public_id


def _drop_row(post):
    """One row and everything kept beside it (delete_post's body)."""
    s = session()
    # THE ASSOCIATIONS ARE DELETED EXPLICITLY, NOT LEFT TO THE CASCADE, and the
    # reason is narrower than "SQLite ignores foreign keys" — which it does by
    # default, but which `enable_sqlite_foreign_keys()` already fixes for any
    # app mounted through `init_skribl`. Under that path the declared
    # ON DELETE CASCADE fires and this statement is redundant.
    #
    # It is NOT redundant on the two paths that miss the pragma hook:
    #
    #   * a host that calls create_blueprint() and register_blueprint()
    #     directly — documented as equivalent to init_skribl(), and equivalent
    #     in everything except this, because the hook is installed by
    #     init_skribl and attaches to the engine it was handed;
    #   * a deployment that sets SKRIBL_SQLITE_FOREIGN_KEYS=0, which the hook
    #     honours by design.
    #
    # On either, relying on the cascade leaves the association rows behind. They
    # authorise nothing — /media/<key> joins to the post — but they make
    # `sweep_orphans` count the media as still referenced, so the bytes are
    # never collected: a takedown that leaves the image on disk forever. That is
    # the exact leak enable_sqlite_foreign_keys() was written for, reachable
    # again through a door it does not cover.
    #
    # One indexed statement makes the outcome identical on every backend and on
    # every mounting path, which is worth more than being clever about which
    # configurations need it. verify_deletion.py section 3 runs it with the
    # pragma explicitly OFF.
    drop_media(post.id)
    # The reports on it go too (v304): the FK says CASCADE, and the note above
    # says why that is not relied on -- verify_deletion.py section 3 runs this
    # with the pragma OFF and pins a report row gone with its post.
    (s.query(SkriblReport)
     .filter(SkriblReport.post_id == post.id)
     .delete(synchronize_session=False))
    # Its pictures too (pictures.py), and its wrapping paper (papers.py): the
    # picture IS the drawing, and the paper the artist's own drawing, so a row
    # left behind is the drawing kept after "delete". The FK says CASCADE;
    # the note above says why that is not relied on. And its words (bloobs.py):
    # what somebody wrote is gone when they say it is.
    drop_pictures(post.id)
    drop_paper(post.id)
    drop_bloob(post.id)
    s.delete(post)
    s.flush()


def set_post_visibility(public_id, visibility, *, author_id=None,
                        require_author=True, delete_token=None):
    """Change who may read a Skribl. Returns the post's new visibility.

    `set_post_visibility(pid, "private", author_id=...)` is the REVOKE: the
    post survives, and the link the author already sent stops working for
    everyone but them. `visible_to()` is the single rule that enforces it, and
    it already guards the payload endpoint, the player page, the share card and
    the media route — so revocation takes effect everywhere at once rather than
    needing a new check per surface.

    WITHHELD IS THE OPERATOR'S (v321 preflight, PF-013). Only an operator
    (require_author=False) may set it or lift it. An author's key still
    deletes the post, which takes it down further; it cannot put it back up.

    Flushes; does not commit.
    """
    # Validated BEFORE the lookup, so a bad argument cannot be used to probe
    # which ids exist: it fails the same way whether or not the post is there.
    allowed = visibility_values()
    if not require_author:
        allowed = allowed + (SkriblPost.WITHHELD,)
    if visibility not in allowed:
        raise SkriblRefused(
            f"visibility must be one of {', '.join(sorted(allowed))}")

    post = in_hand(public_id, author_id=author_id, require_author=require_author, delete_token=delete_token, whole=True)
    # After authorisation, so only the author learns why: anyone else gets the
    # same 404 as for a post that is not there.
    if require_author and post.visibility == SkriblPost.WITHHELD:
        raise SkriblRefused(
            "This Skribl was withdrawn by the site, so who can see it "
            "can't be changed.")
    # A HOST'S HELD STATE (set_visibility_values' `held`) is the host's, as
    # withheld is the operator's: an author sets a post neither into one nor
    # out of one. Said as a state nobody taught Skribl is, before the lookup
    # has answered anything else.
    held = visibility_held()
    if require_author and (visibility in held or post.visibility in held):
        raise SkriblRefused("Who can see this Skribl is the site's to say, so it can't be changed here.")
    post.visibility = visibility
    # ITS EARLIER VERSIONS TOO (creation.replace_post): the same drawing, so
    # a revoked link is revoked for the version a draw-back keeps as well.
    (session().query(SkriblPost)
     .filter(SkriblPost.replaced_by == post.public_id)
     .update({SkriblPost.visibility: visibility}, synchronize_session=False))
    session().flush()
    return visibility
