"""Accounts on the site: invite-only, passkeys alone (phase 1, piece 2).

The owner's answers for this piece ("all yes", Nov 10): built on the demo's
own address for invited people now (their passkeys are made again after the
move to a domain, so no host is written anywhere); passkeys alone, no email
yet; invite-only until a lawyer has read the terms.

    /join#<code>                     an invite: a name, a handle, "I'm 13 or
                                     older", a passkey, and signed in
    /signin                          "Sign in with a passkey": the passkey
                                     says whose it is, nothing typed
    /signout, /signout/everywhere    this browser; every browser
    /signins/<id>/out                one of your other devices, from
                                     Settings' list of them (N7, signins.py)
    /you                             name and handle, the passkeys (add,
                                     rename, remove, never the last), sign
                                     out, delete the account
    /invites                         admins only, a 404 to anyone else: make
                                     a join link (once, 14 days), a recovery
                                     link for a named person (once, an hour),
                                     the unused ones, revoke
    /recover#<code>                  a recovery link: adds a passkey to the
                                     person it was made for, and signs in

A LINK'S CODE IS AFTER THE #, which a browser keeps to itself: the page reads
it and sends it in the body of a POST (check, options, verify), so no access
log, proxy log or Referer ever holds it. Only its SHA-256 is stored.

THE FIRST PERSON. SKRIBL_SOCIAL_FIRST_INVITE is a code that works as a join
link only while the site has no people, compared in constant time, and the
person it makes is an admin. Spent, it is a used invite row with that code's
hash, so two people racing for it cannot both win. `flask social invite`
prints a join link from a shell (cli.py).

EVERY STATE-CHANGING REQUEST passes security.guard() (its Origin is ours and
it carries this browser's token) and then its limit, before it reads anything
(security.over: on SQLite a read held open would keep the limit's own commit
waiting). The passkey ceremonies are JSON, with the token in a header, and a
challenge bound to this browser and used once. Nothing here commits: the host
commits the request (app.py), and an answer of 500 or more is rolled back.

A SITE WHOSE TABLES CANNOT BE READ RESTS: its pages say so kindly (503), and
nobody is signed in, while the Pad, Flip and the rest of the demo go on.
"""
import functools
import hashlib
import hmac
import json
import re
import secrets
import unicodedata
from datetime import datetime, timedelta

import sqlalchemy as sa
from flask import (abort, current_app, g, jsonify, redirect, render_template, request,
                   url_for)
from werkzeug.routing import BuildError

from . import passkeys, places
from .models import (BIO_LINES, BIO_MAX, LINK_MAX, WAY_BACK_NOTE_MAX, Challenge, Invite, Passkey, Person, Post,
                     WayBackAsk, as_utc, new_person_id, new_public_id, utcnow)
from .security import (client_subject, csrf_token, current_person, guard, origin_ok, over,
                       public_origin, sign_in, sign_out, site, token_ok)

JOIN_FOR = timedelta(days=14)
RECOVER_FOR = timedelta(hours=1)
#: How long an ask for a way back in waits on an admin's Invites (B02), as an
#: invite link does: older, it is deleted as the list is read.
ASK_FOR = timedelta(days=14)
#: How many invites each member has to give (the owner's A, "Three", Dec 11;
#: DECISIONS.md, "Bringing a friend"): a link waiting, or one somebody joined
#: with, holds one; a link that ran out unused, or was taken back, gives it
#: back. The site's owner makes as many as they like from Invites, and "Help
#: someone back in" stays theirs alone.
MEMBER_INVITES = 3

HANDLE_RE = re.compile(r"[A-Za-z][A-Za-z0-9_]{2,19}")
#: Handles kept for the site itself, or that would read as if they were.
RESERVED = frozenset("""
    admin administrator api app blooby edit explore help home invite invites join
    me mod moderator moderators new null official root security settings signin
    signout signup site skribl skribls social staff static support system team you
    """.split())
#: Bidi controls and other invisible formatting: a name may not hide in them.
#: The joiner inside emoji sequences (U+200D) stays allowed.
_ALLOWED_FORMAT = {"‍"}


def _hash_code(code):
    return hashlib.sha256(("invite|" + code).encode()).hexdigest()


# ---- the words come from the templates; these are their keys --------------

def _json_error(key, status, **extra):
    return jsonify({"error": key, **extra}), status


def _page(name, status=200, **ctx):
    resp = current_app.response_class(render_template("social/" + name, **ctx), status=status,
                                      mimetype="text/html")
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _resting(json_answer):
    """The site's tables cannot be read: say so once in the log, kindly on
    the page, and roll back whatever the request had started."""
    try:
        site().session().rollback()
    except Exception:            # noqa: BLE001 -- resting already; nothing more to undo
        pass
    site().say_once("resting", "the site's tables could not be read or written, so sign-in "
                               "rests (503) until they can. Are they built? python -m alembic "
                               "-c social/alembic.ini upgrade head")
    if json_answer:
        return _json_error("resting", 503)
    return _page("resting.html", 503, here="resting", hide_nav=True)


def _rests(json_answer=False):
    def wrap(view):
        @functools.wraps(view)
        def inner(*a, **kw):
            try:
                return view(*a, **kw)
            except sa.exc.SQLAlchemyError:
                current_app.logger.debug("site view %s failed on the database", view.__name__,
                                         exc_info=True)
                return _resting(json_answer)
        return inner
    return wrap


def _refused_page():
    """A form that did not come from the site's own page in this browser
    (or a page that went stale): never blamed on the person."""
    return _page("stale.html", 403, here="stale", hide_nav=True)


def _limited_page():
    return _page("limited.html", 429, here="limited", hide_nav=True)


def _safe_next(raw):
    """Where to go after signing in: a path on this site, or Home."""
    if (isinstance(raw, str) and raw.startswith("/") and not raw.startswith("//")
            and "\\" not in raw and len(raw) <= 300 and not any(c in raw for c in "\r\n\t")):
        return raw
    return url_for("social.home")


# ---- what a person types ----------------------------------------------------

def check_handle(raw):
    h = (raw if isinstance(raw, str) else "").strip()
    if h.startswith("@"):
        h = h[1:]
    if not HANDLE_RE.fullmatch(h):
        return None, "handle_shape"
    if h.lower() in RESERVED:
        return None, "handle_reserved"
    return h, None


def check_name(raw, limit=40):
    """A name as people will see it, or why not. Anything but text is no name
    (a body can say anything; it is answered, never a 500)."""
    n = " ".join(unicodedata.normalize("NFC", raw if isinstance(raw, str) else "").split())
    if not n:
        return None, "name_empty"
    if len(n) > limit:
        return None, "name_long"
    if _hidden_in(n):
        return None, "name_chars"
    return n, None


def _hidden_in(text):
    """Whether `text` holds a character nobody can see or that turns the text
    around (controls, bidi and other invisible formatting, unassigned or
    private code points). A line break is a bio's own, and is allowed there."""
    for ch in text:
        if ch == "\n":
            continue
        cat = unicodedata.category(ch)
        if cat in ("Cc", "Co", "Cs", "Cn") or (cat == "Cf" and ch not in _ALLOWED_FORMAT):
            return True
    return False


def check_bio(raw):
    """A few lines about a person (piece 3), as people will see them, or why
    not: plain text, at most BIO_MAX characters on at most BIO_LINES lines,
    each line's spaces tidied and blank lines run together, nothing hidden or
    turned around (as a name). Empty is allowed: no bio. Links are not made
    into links (not yet): a bio is shown as the words typed. Anything but text
    is no bio, answered, never a 500."""
    text = unicodedata.normalize("NFC", raw if isinstance(raw, str) else "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = []
    for line in text.split("\n"):
        line = " ".join(line.split())
        if line or (lines and lines[-1]):
            lines.append(line)
    while lines and not lines[-1]:
        lines.pop()
    bio = "\n".join(lines)
    if not bio:
        return None, None
    if len(bio) > BIO_MAX:
        return None, "bio_long"
    if len(lines) > BIO_LINES:
        return None, "bio_lines"
    if _hidden_in(bio):
        return None, "bio_chars"
    return bio, None


# A web address's own characters (RFC 3986: unreserved, reserved and the
# percent sign); anything else is encoded or refused (check_link).
_URL_OK = re.compile(r"^[A-Za-z0-9\-._~:/?#\[\]@!$&'()*+,;=%]*$")
_HOST_LABEL = re.compile(r"^(?!-)[a-z0-9-]{1,63}(?<!-)$")


def check_link(raw):
    """A person's one link (B08: the owner's "All yes", Dec 17), as it is
    kept, or why not. Empty is allowed: no link. What is kept is always an
    https:// web address with a plain name: anaink.com is kept as
    https://anaink.com, and an http:// address as https://. Refused, kindly:
    anything that is not a web address (javascript:, mailto:, tel:, data:
    and every other kind), a name that is not a name (no dot, an IP address,
    letters outside a-z), a name with a password or a port before or after
    it (https://good.example@elsewhere.example says one place and opens
    another), spaces and hidden characters, and more than LINK_MAX. A letter
    outside ASCII after the name is encoded, as a browser would. Anything but
    text is no link, answered, never a 500."""
    from urllib.parse import quote, urlsplit
    text = unicodedata.normalize("NFC", raw if isinstance(raw, str) else "").strip()
    if not text:
        return None, None
    if len(text) > LINK_MAX:
        return None, "link_long"
    if _hidden_in(text) or any(ch.isspace() for ch in text):
        return None, "link_bad"
    if "://" in text:
        scheme, _, rest = text.partition("://")
        if scheme.lower() not in ("http", "https"):
            return None, "link_web"
    else:
        # "javascript:alert(1)", "mailto:me@x.example": a word and a colon
        # first, with no dot in the word, is another kind of address.
        head = re.split(r"[/?#]", text, maxsplit=1)[0]
        if ":" in head and "." not in head.split(":", 1)[0]:
            return None, "link_web"
        rest = text
    try:
        parts = urlsplit("https://" + rest)
        port = parts.port
    except ValueError:
        return None, "link_bad"
    host = parts.hostname or ""
    labels = host.split(".")
    if (port is not None or parts.username is not None or parts.password is not None
            or parts.netloc.lower() != host or len(labels) < 2
            or not all(_HOST_LABEL.match(x) for x in labels)
            or not (labels[-1].isalpha() and len(labels[-1]) >= 2 or labels[-1].startswith("xn--"))):
        return None, "link_bad"
    after = parts.path or ""
    if parts.query:
        after += "?" + parts.query
    if parts.fragment:
        after += "#" + parts.fragment
    after = quote(after, safe="-._~:/?#[]@!$&'()*+,;=%")
    link = "https://" + host + (after if after not in ("", "/") else "")
    if not _URL_OK.match(link):
        return None, "link_bad"
    if len(link) > LINK_MAX:
        return None, "link_long"
    return link, None


def link_shown(link):
    """A kept link as the page says it: its name and the rest, without the
    https:// in front (anaink.com/shop). As kept, never decoded: an encoded
    character is shown encoded, so nothing hidden can be smuggled into the
    words a person reads."""
    if not isinstance(link, str):
        return ""
    return link[len("https://"):] if link.startswith("https://") else link


def _body():
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else {}


def _rp_or_error():
    try:
        return passkeys.rp(), None
    except passkeys.NoName:
        return None, _json_error("no_name", 400)
    except passkeys.Elsewhere:
        return None, _json_error("elsewhere", 400)


# ---- invites ----------------------------------------------------------------

def make_invite(sess, kind, *, created_by_id=None, for_person_id=None):
    """A new link's code (shown once) and its row (which keeps only a hash)."""
    code = secrets.token_urlsafe(16)
    now = utcnow()
    inv = Invite(public_id=new_public_id(), code_hash=_hash_code(code), kind=kind,
                 for_person_id=for_person_id, created_by_id=created_by_id, created_at=now,
                 expires_at=now + (JOIN_FOR if kind == "join" else RECOVER_FOR))
    sess.add(inv)
    sess.flush()
    return code, inv


# ---- a way back in (B02) ----------------------------------------------------

def way_back_asks(sess):
    """THE ASKS FOR A WAY BACK IN waiting (the review's B02, A: the owner's
    "All yes", Dec 16), each with its person, newest first: what an admin's
    Invites lists and Settings counts. One older than ASK_FOR is deleted as
    they are read, as a link nobody used is."""
    sess.execute(sa.delete(WayBackAsk).where(WayBackAsk.created_at <= utcnow() - ASK_FOR)
                 .execution_options(synchronize_session=False))
    return sess.execute(sa.select(WayBackAsk, Person).join(Person, Person.id == WayBackAsk.person_id)
                        .order_by(WayBackAsk.created_at.desc(), WayBackAsk.id.desc()).limit(100)).all()


def back_in(sess, person_id):
    """Somebody back in (by a passkey, or by their one-time link): an ask of
    theirs for a way back in has nothing left to ask, and goes."""
    sess.execute(sa.delete(WayBackAsk).where(WayBackAsk.person_id == person_id)
                 .execution_options(synchronize_session=False))


def _find_invite(sess, code, kind):
    if not code or len(code) > 200:
        return None
    inv = sess.execute(sa.select(Invite).where(Invite.code_hash == _hash_code(code))).scalar_one_or_none()
    if inv is None or inv.kind != kind or inv.used_at is not None or as_utc(inv.expires_at) <= utcnow():
        return None
    # A MEMBER WHO IS TAKEN DOWN LOSES THEIRS (the owner's A): their links stop
    # working, and work again if the takedown is undone.
    if kind == "join" and inv.created_by_id is not None:
        by = sess.get(Person, inv.created_by_id)
        if by is not None and by.taken_down_at is not None:
            return None
    return inv


def member_invites(sess, person):
    """A member's invites, for Settings' Invite a friend (the owner's A):
    how many are left to give, their links still waiting (newest first), and
    who joined with one [(person, when)], newest first, nobody taken down and
    nobody across a block. None for the site's owner, who has Invites."""
    if person is None or person.is_admin:
        return None
    now = utcnow()
    mine = sess.execute(sa.select(Invite).where(Invite.kind == "join", Invite.created_by_id == person.id,
                                                sa.or_(Invite.used_at.is_not(None), Invite.expires_at > now))
                        .order_by(Invite.created_at.desc(), Invite.id.desc())).scalars().all()
    from .safety import between
    joined = []
    for inv in sorted((i for i in mine if i.used_at is not None), key=lambda i: as_utc(i.used_at), reverse=True):
        who = sess.get(Person, inv.used_by_id) if inv.used_by_id else None
        if who is not None and who.taken_down_at is None and not between(person, who):
            joined.append((who, inv.used_at))
    return {"left": max(0, MEMBER_INVITES - len(mine)), "held": len(mine),
            "waiting": [i for i in mine if i.used_at is None], "joined": joined}


def _is_first_invite(sess, code):
    """The bootstrap code, while the site has nobody: compared in constant
    time, and only once the code is long enough to mean something."""
    first = site().first_invite
    if not first or not code:
        return False
    same = hmac.compare_digest(hashlib.sha256(code.encode()).digest(),
                               hashlib.sha256(first.encode()).digest())
    if not same:
        return False
    return sess.execute(sa.select(Person.id).limit(1)).first() is None


def _claim(sess, inv, person_id):
    """Spend an invite: only while it is unused and in date. Two people
    finishing one link at once: one gets it, the other is told it is gone."""
    now = utcnow()
    done = sess.execute(sa.update(Invite)
                        .where(Invite.id == inv.id, Invite.used_at.is_(None), Invite.expires_at > now)
                        .values(used_at=now, used_by_id=person_id)
                        .execution_options(synchronize_session=False))
    return done.rowcount == 1


def link_for(code, kind):
    """The whole link, on the address this request came to, the code after
    the # (which a browser never sends to a server: no log sees it)."""
    return public_origin() + url_for("social.join" if kind == "join" else "social.recover") + "#" + code


def drop_face(public_id, face_id):
    """Delete a face skribl the site posted for `public_id`, through Skribl's
    documented seam (delete_post, docs/INTEGRATION.md "Taking one back"), as
    its author: in the request's transaction, which commits with the row
    that stops naming it. One already gone (deleted in the Library, say) is
    gone: nothing to do."""
    if not face_id:
        return False
    from skribl import SkriblNotFound, delete_post
    try:
        delete_post(face_id, author_id=public_id)
    except SkriblNotFound:
        return False
    return True


def _what_goes(person):
    """What the page that deletes `person`'s account counts before anything
    goes: their passkeys, the invite links they made that nobody used, their
    posts, their drafts in the Studio and their drawings in no post (B: the
    owner's "All yes", Dec 16; gallery.loose_count); and whether they have
    signed their name (signature.py)."""
    from skribl import list_drafts
    from .gallery import loose_count
    from .signature import signed_as
    sess = site().session()
    return {
        "n_keys": sess.execute(sa.select(sa.func.count()).select_from(Passkey)
                               .where(Passkey.person_id == person.id)).scalar(),
        "n_links": sess.execute(sa.select(sa.func.count()).select_from(Invite)
                                .where(Invite.created_by_id == person.id, Invite.used_at.is_(None))).scalar(),
        "n_posts": sess.execute(sa.select(sa.func.count()).select_from(Post)
                                .where(Post.person_id == person.id)).scalar(),
        "n_drafts": len(list_drafts(person.public_id)),
        "n_loose": loose_count(person),
        "signed": signed_as(person.id) is not None,
    }


def delete_person(sess, person_id):
    """REAL DELETION (docs/SOCIAL-SITE.md, section 3, rule 9): the person,
    their passkeys, the invites they made, the recovery links made for them,
    the invite they came in by, ceremonies in progress, their bio with their
    row, their drawn face (the skribl the site posted for it, through
    Skribl's delete_post), their posts, the words and the drawings both
    (piece 4: the site posted those too), with every comment on them, every
    comment on the drawings they showed outside a post (whose pages go with
    them), their own comments, each with somebody else's replies under it
    keeping its place, nobody's, so those stay (comments.retire: said here,
    never left to a cascade), and their blocks, both ways (piece 5); a
    report that names them stays, naming nobody, and an answer to them by
    somebody who stays answers nobody (notifications); their likes, and every
    like on what they owned (likes); their bookmarks, and every bookmark on
    what they owned (bookmarks); their reposts, and every repost of what they
    owned, the quotes of what they owned letting go of it, each saying it is
    gone (reposts); their pin, which is only ever on a post of theirs, with
    that post (drop_post); every mention of them and every one they wrote,
    the words that named them staying, plain (mentions); their follows, both
    ways (follows); their mutes, both ways (mutes); the ways they were found
    (finding people); every letter they sent or received, with its drawing
    (letters); the devices nudged for them (push); their sign-ins
    (signins: N7); their name as they signed it (signature); what they drew over
    their face for it to blink (blink); and last, once nothing
    of the site's holds a drawing of theirs, everything Skribl keeps for
    them: their drawings in no post (at every visibility), their drafts in
    the Studio and the papers they kept (Skribl's delete_author: B, the
    owner's "All yes", Dec 16; the confirm page counts them and offers a
    copy first). Flushes; the request commits."""
    row = sess.execute(sa.select(Person.public_id, Person.face_id).where(Person.id == person_id)).first()
    # EVERY POST THAT NAMES THEM IN HAND FIRST: theirs, and the quotes of theirs, or of what was said on theirs,
    # and the draw-backs on theirs, by people who stay. Theirs going writes to those, and the going of their own
    # row does, at the very end. Somebody taking one of them back this moment has it, and wants the heart this
    # person once gave it.
    from .models import Comment
    from .posts import hold_posts
    hold_posts(sa.or_(Post.person_id == person_id, Post.quoted_owner_id == person_id, Post.drawn_on_owner_id == person_id,
                      Post.quoted_comment_id.in_(sa.select(Comment.id).where(Comment.owner_id == person_id))))
    if row is not None:
        drop_face(row.public_id, row.face_id)
        from .posts import drop_post
        for post in sess.execute(sa.select(Post).where(Post.person_id == person_id)).scalars().all():
            drop_post(row.public_id, post)
    # Every comment on what they owned (their drawings' too: owner_id, so
    # nothing asks Skribl whose a drawing was); what they said on other
    # people's posts and drawings, a place kept where replies hang under it.
    from .comments import drop_owner_comments, drop_person_comments, hold_said
    hold_said(person_id)
    drop_owner_comments(person_id)
    drop_person_comments(person_id)
    # Their likes, and every like on what they owned (likes: said here too).
    from .likes import drop_owner_likes, drop_person_likes
    drop_owner_likes(person_id)
    drop_person_likes(person_id)
    # Their bookmarks, and every bookmark on what they owned (bookmarks: said
    # here too, never left to the cascade).
    from .bookmarks import drop_owner_bookmarks, drop_person_bookmarks
    drop_owner_bookmarks(person_id)
    drop_person_bookmarks(person_id)
    # Their reposts, every repost of what they owned, and the quotes of what
    # they owned letting go of it (reposts: said here too, never left to the
    # cascade or the SET NULL).
    from .reposts import drop_person_reposts
    drop_person_reposts(person_id)
    # Every mention of them, every one they wrote, and every one on what they
    # owned (mentions: said here too, never left to the cascade). The words
    # that named them stay, plain.
    from .mentions import drop_person_mentions
    drop_person_mentions(person_id)
    # Their follows, both ways: whom they followed and who followed them
    # (follows: said here too, never left to the cascade).
    from .follows import drop_person_follows
    drop_person_follows(person_id)
    from .quiet import drop_person_quiet
    drop_person_quiet(person_id)
    # Their mutes, both ways: whom they muted and who muted them (mutes: said
    # here too, never left to the cascade).
    from .mutes import drop_person_mutes
    drop_person_mutes(person_id)
    # The ways they were found (finding people: said here too, never left to
    # the cascade).
    from .people import drop_person_words
    drop_person_words(person_id)
    # Every letter they sent or received, and the drawings (letters: a
    # letter is the two's, and one written back on holds both hands).
    from .letters import drop_person_letters
    drop_person_letters(person_id)
    # Their devices that were nudged (push: said here too, never left to the
    # cascade).
    from .push import drop_person_pushes
    drop_person_pushes(person_id, sess)
    # Their sign-ins (signins.py, N7: said here too, never left to the
    # cascade).
    from .signins import drop_person_signins
    drop_person_signins(person_id, sess)
    # Their name as they signed it, and any an admin took down (signature:
    # said here too, never left to the cascade).
    from .signature import drop as drop_signature
    drop_signature(person_id, down=True, sess=sess)
    # What they drew over their face for it to blink (blink: said here too).
    from .blink import drop as drop_blink
    drop_blink(person_id, down=True, sess=sess)
    # Answers to them, by people who stay, stay too, answering nobody now
    # (notifications: Activity's "replied to your comment" reads whom).
    from .models import Comment
    sess.execute(sa.update(Comment).where(Comment.to_person_id == person_id).values(to_person_id=None))
    sess.execute(sa.delete(Challenge).where(Challenge.person_id == person_id))
    invites = sa.select(Invite.id).where(sa.or_(Invite.created_by_id == person_id,
                                               Invite.for_person_id == person_id,
                                               Invite.used_by_id == person_id))
    ids = [r[0] for r in sess.execute(invites)]
    if ids:
        sess.execute(sa.delete(Challenge).where(Challenge.invite_id.in_(ids)))
        sess.execute(sa.delete(Invite).where(Invite.id.in_(ids)))
    sess.execute(sa.delete(Passkey).where(Passkey.person_id == person_id))
    # What they told us had gone wrong goes with them, and the ones they had
    # seen to, where they were an admin, stay seen to (problems: said here too,
    # never left to the cascade).
    from .models import Problem
    sess.execute(sa.delete(Problem).where(Problem.person_id == person_id))
    sess.execute(sa.update(Problem).where(Problem.done_by_id == person_id).values(done_by_id=None))
    # An ask of theirs for a way back in (B02) goes too: said here, never
    # left to the cascade.
    sess.execute(sa.delete(WayBackAsk).where(WayBackAsk.person_id == person_id))
    # Their blocks go, both ways (piece 5). The reports that name them stay,
    # as a record, naming nobody: whose it was, who sent it, who handled it.
    from .models import Block, Report
    sess.execute(sa.delete(Block).where(sa.or_(Block.blocker_id == person_id, Block.blocked_id == person_id)))
    for col in (Report.about_id, Report.reporter_id, Report.handled_by_id):
        sess.execute(sa.update(Report).where(col == person_id).values({col.key: None}))
    sess.execute(sa.delete(Person).where(Person.id == person_id))
    # Last, everything Skribl keeps for them (B): their drawings in no post,
    # their drafts and their kept papers, through its one seam for it. AFTER THEIR
    # OWN ROW, which waits for whatever names them that is being written this moment
    # (a post, or a comment, from another tab), and after which nothing can: its
    # drawing is here by now to go with the rest, and was left up until Jan 1.
    if row is not None:
        from skribl import delete_author
        delete_author(row.public_id)
    sess.flush()


def describe_author(user_id):
    """For Skribl's author resolver: a site person's name and handle, the
    address of their profile (`url`, which Skribl's Gallery card links their
    name to), and their drawn face when they have one (`face`, which the card
    shows in the avatar's circle: docs/INTEGRATION.md), or None for any id
    that is not one of the site's people. Read as the signed-in person is
    (security.read_aside: beside the request's own work, never deadlocking
    SQLite), and never a failure that reaches Skribl's page."""
    from .models import PERSON_PREFIX
    if not isinstance(user_id, str) or not user_id.startswith(PERSON_PREFIX):
        return None
    if "social" not in current_app.extensions:
        return None
    t = Person.__table__
    from .security import read_aside
    try:
        rows = read_aside(sa.select(t.c.handle, t.c.display_name, t.c.face_id, t.c.face_w, t.c.face_h)
                          .where(t.c.public_id == user_id))
        row = rows[0] if rows else None
    except sa.exc.SQLAlchemyError:
        site().say_once("unread-authors", "the site could not read its people for a drawing's "
                                          "author: those drawings show no name until it can")
        return None
    if row is None:
        return None
    out = {"username": row.handle, "display_name": row.display_name}
    url = profile_url(row.handle)
    if url:
        out["url"] = url
    if row.face_id:
        out["face"] = {"id": row.face_id, "w": row.face_w or 1, "h": row.face_h or 1}
    return out


def profile_url(handle):
    """A person's profile (/@<handle>, in the site's folder where a host gave
    it one): a path, which the Gallery resolves against the page it is on. None where no
    address can be built (no request: a shell), so a name is still said."""
    try:
        return url_for("social.profile", handle=handle)
    except (RuntimeError, BuildError):
        return None


# ---- the routes ---------------------------------------------------------------

def register(bp):
    """Add the account pages to the site's blueprint."""

    def me_or_signin():
        person = current_person()
        if person is None:
            return None, redirect(url_for("social.signin", next=request.path), 303)
        return person, None

    # -- sign in ----------------------------------------------------------------

    @bp.get("/signin")
    def signin():
        """Sign in: "Sign in with a passkey", nothing typed (discoverable)."""
        person = current_person()
        nxt = _safe_next(request.args.get("next"))
        if person is not None:
            return redirect(nxt, 303)
        note = {"1": "out", "all": "out_all"}.get(request.args.get("out", ""))
        return _page("signin.html", here="signin", hide_nav=True, note=note, next_url=nxt,
                     token=csrf_token())

    @bp.post("/signin/options")
    @_rests(json_answer=True)
    def signin_options():
        """The challenge a passkey signs to sign in (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        if over("signin", client_subject()):
            return _json_error("limited", 429)
        where, err = _rp_or_error()
        if err:
            return err
        challenge = passkeys.begin("signin")
        return jsonify({"options": passkeys.authentication_options(challenge, rp_id=where[0])})

    @bp.post("/signin/verify")
    @_rests(json_answer=True)
    def signin_verify():
        """The passkey's answer: checked, then signed in (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        where, err = _rp_or_error()
        if err:
            return err
        row = passkeys.take("signin")
        if row is None:
            return _json_error("expired", 400)
        sess = site().session()
        try:
            parsed = passkeys.read_assertion(_body().get("credential"))
            key = sess.execute(sa.select(Passkey).where(Passkey.credential_id == parsed.raw_id)
                               ).scalar_one_or_none()
            if key is None or key.rp_id != where[0]:
                return _json_error("unknown", 400)
            person = sess.get(Person, key.person_id)
            if person is None or (parsed.response.user_handle is not None
                                  and not hmac.compare_digest(parsed.response.user_handle,
                                                              person.user_handle)):
                return _json_error("unknown", 400)
            ok = passkeys.verify_assertion(parsed, row.challenge, rp_id=where[0], origin=where[1],
                                           public_key=key.public_key, sign_count=int(key.sign_count))
        except passkeys.Refused as no:
            return _json_error(no.key, 400)
        key.sign_count = ok.new_sign_count
        key.backed_up = bool(ok.credential_backed_up)
        key.last_used_at = utcnow()
        sign_in(person, _body().get("here"))
        back_in(sess, person.id)
        return jsonify({"ok": True, "go": _safe_next(_body().get("next"))})

    @bp.post("/signin/ask")
    @_rests(json_answer=True)
    def signin_ask():
        """A WAY BACK IN (the review's B02, A: the owner's "All yes", Dec 16):
        somebody who lost every passkey asks for a one-time sign-in link,
        giving their handle and, if they like, what helps an admin know it is
        them. The same answer for any handle, so no page says who has one:
        {"asked": true}. Kept for a handle somebody has, once (an open ask of
        theirs stays as it was), for an admin's Invites; no bell, no push.
        Three an hour from one address."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        if over("way-back", client_subject()):
            return _json_error("limited", 429)
        body = _body()
        handle, err = check_handle(body.get("handle"))
        if err == "handle_shape":
            return _json_error("handle", 400)
        note = body.get("note")
        note = " ".join(note.split())[:WAY_BACK_NOTE_MAX] if isinstance(note, str) else ""
        if handle is not None:
            sess = site().session()
            who = sess.execute(sa.select(Person.id).where(Person.handle_key == handle.lower())).scalar_one_or_none()
            if who is not None and sess.execute(sa.select(WayBackAsk.id).where(WayBackAsk.person_id == who)).first() is None:
                try:
                    with sess.begin_nested():
                        sess.add(WayBackAsk(public_id=new_public_id(), person_id=who, note=note or None,
                                            created_at=utcnow()))
                        sess.flush()
                except sa.exc.IntegrityError:
                    pass                      # asked at the same instant: one is kept
        return jsonify({"asked": True})

    @bp.post("/signout")
    def signout():
        """Sign out of this browser."""
        if not origin_ok() or not token_ok():
            return _refused_page()
        # This browser's nudges go with its sign-in (push.py), and its row
        # ends (signins.py: N7), so a copy of its cookie is nobody's too.
        person = current_person()
        if person is not None:
            from .push import drop_browser_pushes
            from .signins import end_here
            drop_browser_pushes(person.id)
            end_here(person.id)
        sign_out()
        return redirect(url_for("social.signin", out="1"), 303)

    @bp.post("/signins/<public_id>/out")
    @_rests()
    def signin_out(public_id):
        """SIGN ONE DEVICE OUT (N7, your signed-in devices: the owner's "Yes
        to all", Dec 20, to its mock): from Settings' Signed in, a row's
        Sign out, asked once. Its row ends, so its cookie is nobody's from
        its next page, and its nudges go. This device's own row signs out
        here, as Sign out does. Back to Settings, which says so."""
        if not origin_ok() or not token_ok():
            return _refused_page()
        person, away = me_or_signin()
        if away:
            return away
        from .security import this_signin
        from .signins import end_one
        here = this_signin()
        if here is not None and _is_here(public_id, here):
            return signout()
        end_one(person.id, public_id)
        return redirect(url_for("social.you", place="signed-in", note="signed_out"), 303)

    def _is_here(public_id, here):
        """Whether a row's public id is this sign-in's own."""
        return here.public_id is not None and hmac.compare_digest(str(public_id)[:24].encode(),
                                                                  here.public_id.encode())

    @bp.post("/signout/everywhere")
    @_rests()
    def signout_everywhere():
        """Sign out of every browser: the person's generation goes up one, and
        every cookie that carries the old one is nobody's."""
        if not origin_ok() or not token_ok():
            return _refused_page()
        person = current_person()
        if person is None:
            return redirect(url_for("social.signin"), 303)
        sess = site().session()
        sess.execute(sa.update(Person).where(Person.id == person.id)
                     .values(session_gen=Person.session_gen + 1)
                     .execution_options(synchronize_session=False))
        # And every device's nudges (push.py): each was made by a sign-in
        # that has just ended; and every sign-in's row (signins.py: N7).
        from .push import drop_person_pushes
        from .signins import end_all
        drop_person_pushes(person.id)
        end_all(person.id)
        sign_out()
        return redirect(url_for("social.signin", out="all"), 303)

    # -- join ---------------------------------------------------------------------
    #
    # THE CODE NEVER TRAVELS IN AN ADDRESS THE SERVER SEES. A link is
    # /join#<code>: a browser keeps what follows the # to itself, so
    # the code is in no access log, proxy log or Referer on the way. The page
    # reads it and posts it (check, then options and verify), in the body.

    def _code():
        code = _body().get("code")
        return code if isinstance(code, str) and 0 < len(code) <= 200 else ""

    @bp.get("/join")
    def join():
        """An invite link's page: its script checks the code (after the #)."""
        return _page("join.html", here="join", hide_nav=True, token=csrf_token())

    @bp.post("/join/check")
    @_rests(json_answer=True)
    def join_check():
        """Whether an invite's code still lets somebody in (JSON): one answer,
        404, for used, run out, revoked and never made alike."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        code = _code()
        if over("link-look", client_subject()) or over("invite-use", "code|" + _hash_code(code)):
            return _json_error("limited", 429)
        sess = site().session()
        first = _is_first_invite(sess, code)
        inv = None if first else _find_invite(sess, code, "join")
        if not first and inv is None:
            return _json_error("gone", 404)
        # WHO SENT IT (the owner's A): "Theo Lane invited you", over the welcome.
        by = sess.get(Person, inv.created_by_id) if inv is not None and inv.created_by_id else None
        return jsonify({"ok": True, "first": first, "by": by.display_name if by is not None else None})

    @bp.post("/join/options")
    @_rests(json_answer=True)
    def join_options():
        """Check the name, handle and age, then the challenge for a new
        passkey (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        code = _code()
        if over("join", client_subject()) or over("invite-use", "code|" + _hash_code(code)):
            return _json_error("limited", 429)
        where, err = _rp_or_error()
        if err:
            return err
        sess = site().session()
        first = _is_first_invite(sess, code)
        inv = None if first else _find_invite(sess, code, "join")
        if not first and inv is None:
            return _json_error("gone", 410)
        body = _body()
        name, name_err = check_name(body.get("name"))
        handle, handle_err = check_handle(body.get("handle"))
        errors = {k: v for k, v in (("name", name_err), ("handle", handle_err)) if v}
        if body.get("age13") is not True:
            errors["age13"] = "age"
        if not errors and sess.execute(sa.select(Person.id).where(Person.handle_key == handle.lower())).first():
            errors["handle"] = "handle_taken"
        if errors:
            return _json_error("fields", 400, fields=errors)
        user_handle = secrets.token_bytes(32)
        from .rules import TERMS_VERSION   # rules.py builds its pages with this module's helpers
        challenge = passkeys.begin("join", invite_id=inv.id if inv else None,
                                   data={"handle": handle, "name": name, "first": first,
                                         "age_at": utcnow().isoformat(),
                                         # The Terms the page said they agree to by joining, and when.
                                         "terms": TERMS_VERSION, "terms_at": utcnow().isoformat(),
                                         "user_handle": user_handle.hex()})
        return jsonify({"options": passkeys.registration_options(
            challenge, rp_id=where[0], user_handle=user_handle, handle=handle, display_name=name)})

    @bp.post("/join/verify")
    @_rests(json_answer=True)
    def join_verify():
        """The new passkey: checked, the person made, the invite spent, and
        signed in (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        code = _code()
        where, err = _rp_or_error()
        if err:
            return err
        row = passkeys.take("join")
        if row is None:
            return _json_error("expired", 400)
        sess = site().session()
        data = json.loads(row.data or "{}")
        first = bool(data.get("first"))
        if first:
            if not _is_first_invite(sess, code):
                return _json_error("gone", 410)
        else:
            inv = sess.get(Invite, row.invite_id) if row.invite_id else None
            if inv is None or inv.code_hash != _hash_code(code) or _find_invite(sess, code, "join") is None:
                return _json_error("gone", 410)
        credential = _body().get("credential")
        try:
            made = passkeys.verify_registration(credential, row.challenge, rp_id=where[0], origin=where[1])
        except passkeys.Refused as no:
            return _json_error(no.key, 400)
        person = Person(public_id=new_person_id(), handle=data["handle"], handle_key=data["handle"].lower(),
                        display_name=data["name"], user_handle=bytes.fromhex(data["user_handle"]),
                        is_admin=first, session_gen=1,
                        age_confirmed_at=datetime.fromisoformat(data["age_at"]),
                        terms_version=data.get("terms"),
                        terms_agreed_at=datetime.fromisoformat(data["terms_at"]) if data.get("terms_at") else None,
                        created_at=utcnow())
        try:
            with sess.begin_nested():
                sess.add(person)
                sess.flush()
                # The ways they are found (finding people), with the name.
                from .people import write_words
                write_words(person)
                if first:
                    # The first invite, spent: a used row with its hash, which
                    # a second person racing for it cannot also write.
                    now = utcnow()
                    sess.add(Invite(public_id=new_public_id(), code_hash=_hash_code(code), kind="join",
                                    created_at=now, expires_at=now, used_at=now, used_by_id=person.id))
                    sess.flush()
                elif not _claim(sess, inv, person.id):
                    raise _Gone()
                sess.add(Passkey(public_id=new_public_id(), person_id=person.id,
                                 credential_id=made.credential_id, public_key=made.credential_public_key,
                                 sign_count=made.sign_count, transports=passkeys.transports_of(credential),
                                 rp_id=where[0], backed_up=bool(made.credential_backed_up),
                                 nickname=passkeys.default_nickname(request.user_agent.string, ()),
                                 created_at=utcnow(), last_used_at=utcnow()))
                sess.flush()
        except sa.exc.IntegrityError:
            taken = sess.execute(sa.select(Person.id).where(Person.handle_key == data["handle"].lower())).first()
            return (_json_error("fields", 409, fields={"handle": "handle_taken"}) if taken
                    else _json_error("gone", 410))
        except _Gone:
            return _json_error("gone", 410)
        sign_in(person, _body().get("here"))
        # FIRST STEPS (the owner's "All yes", Nov 29): your face, three
        # artists, Blooby's card, then Home (first.py).
        return jsonify({"ok": True, "go": url_for("social.first")})

    # -- recovery: a link that adds a passkey to a named person's account --------

    @bp.get("/recover")
    def recover():
        """A recovery link's page: its script checks the code (after the #),
        then adds a passkey to the account the link was made for."""
        return _page("recover.html", here="recover", hide_nav=True, token=csrf_token())

    @bp.post("/recover/check")
    @_rests(json_answer=True)
    def recover_check():
        """Whose account a recovery link's code is for, while it works (JSON);
        404 alike for every link that does not."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        code = _code()
        if over("link-look", client_subject()) or over("invite-use", "code|" + _hash_code(code)):
            return _json_error("limited", 429)
        sess = site().session()
        inv = _find_invite(sess, code, "recover")
        person = sess.get(Person, inv.for_person_id) if inv and inv.for_person_id else None
        if person is None:
            return _json_error("gone", 404)
        return jsonify({"ok": True, "handle": person.handle})

    @bp.post("/recover/options")
    @_rests(json_answer=True)
    def recover_options():
        """The challenge for a new passkey on the link's account (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        code = _code()
        if over("recover", client_subject()) or over("invite-use", "code|" + _hash_code(code)):
            return _json_error("limited", 429)
        where, err = _rp_or_error()
        if err:
            return err
        sess = site().session()
        inv = _find_invite(sess, code, "recover")
        person = sess.get(Person, inv.for_person_id) if inv and inv.for_person_id else None
        if person is None:
            return _json_error("gone", 410)
        have = [k.credential_id for k in sess.execute(
            sa.select(Passkey).where(Passkey.person_id == person.id)).scalars()]
        challenge = passkeys.begin("recover", person_id=person.id, invite_id=inv.id)
        return jsonify({"options": passkeys.registration_options(
            challenge, rp_id=where[0], user_handle=person.user_handle, handle=person.handle,
            display_name=person.display_name, exclude=have)})

    @bp.post("/recover/verify")
    @_rests(json_answer=True)
    def recover_verify():
        """The new passkey: checked, added to the link's account, the link
        spent, and signed in (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        code = _code()
        where, err = _rp_or_error()
        if err:
            return err
        row = passkeys.take("recover")
        if row is None:
            return _json_error("expired", 400)
        sess = site().session()
        inv = sess.get(Invite, row.invite_id) if row.invite_id else None
        if (inv is None or inv.code_hash != _hash_code(code) or inv.for_person_id != row.person_id
                or _find_invite(sess, code, "recover") is None):
            return _json_error("gone", 410)
        person = sess.get(Person, row.person_id)
        if person is None:
            return _json_error("gone", 410)
        credential = _body().get("credential")
        try:
            made = passkeys.verify_registration(credential, row.challenge, rp_id=where[0], origin=where[1])
        except passkeys.Refused as no:
            return _json_error(no.key, 400)
        names = [k.nickname for k in sess.execute(sa.select(Passkey).where(Passkey.person_id == person.id)).scalars()]
        try:
            with sess.begin_nested():
                if not _claim(sess, inv, person.id):
                    raise _Gone()
                sess.add(Passkey(public_id=new_public_id(), person_id=person.id,
                                 credential_id=made.credential_id, public_key=made.credential_public_key,
                                 sign_count=made.sign_count, transports=passkeys.transports_of(credential),
                                 rp_id=where[0], backed_up=bool(made.credential_backed_up),
                                 nickname=passkeys.default_nickname(request.user_agent.string, names),
                                 created_at=utcnow(), last_used_at=utcnow()))
                sess.flush()
        except (_Gone, sa.exc.IntegrityError):
            return _json_error("gone", 410)
        sign_in(person, _body().get("here"))
        back_in(sess, person.id)
        return jsonify({"ok": True, "go": url_for("social.you", place="passkeys")})      # (the new one, and the lost one to remove)

    # -- you ----------------------------------------------------------------------

    @bp.get("/you")
    @bp.get("/you/<any(invite, notifications, watching, posts, people, passkeys, 'signed-in'):place>")
    @_rests()
    def you(place=None, made=None):
        """Settings (places.py): the theme (Skribl's one choice, set in the page
        by you.js) and a list of its places, each a page of its own that the
        list says something of; a member's invites (`made`: the link just made,
        shown this once)."""
        person, away = me_or_signin()
        if away:
            return away
        sess = site().session()
        keys = sess.execute(sa.select(Passkey).where(Passkey.person_id == person.id)
                            .order_by(Passkey.created_at, Passkey.id)).scalars().all()
        note = request.args.get("note")
        from .mutes import muted_people
        from .reports import open_count
        from .safety import blocked_people
        from .signins import here_kind, listed
        # MOVING ON YOUR PAGE (Settings): what somebody who picks Moving on
        # your page sees first, "all" until you pick (posts.OVERS).
        own = sess.get(Person, person.id)
        moving_over = own.moving_over if own is not None and own.moving_over == "week" else "all"
        invite = member_invites(sess, person)
        if place == "invite" and invite is None:
            return redirect(url_for("social.invites"), 303)      # (whoever runs the site has a page of them)
        muted, blocked, devices = muted_people(person), blocked_people(person), listed(person)
        reports = open_count() if person.is_admin else 0
        asks = len(way_back_asks(sess)) if person.is_admin else 0
        lines = {"watching": places.watching(own or person), "posts": places.posts(own or person),
                 "people": places.people(len(muted), len(blocked)), "passkeys": places.passkeys(len(keys)),
                 "signed-in": places.signed_in(devices, here_kind()), "running": places.running(reports, asks),
                 "invite": places.invite(invite["left"]) if invite else ""}
        return _page("you.html", here="settings", me=person, keys=keys, token=csrf_token(),
                     place=place, at=place or places.FIRST, places=places.PLACES, lines=lines,
                     moving_over=moving_over, muted=muted, blocked=blocked,
                     invite=invite, made=made, devices=devices, here_kind=here_kind(),
                     note=note if note in ("added", "renamed", "removed", "last", "name",
                                           "unmuted", "unblocked", "limited", "taken_back",
                                           "no_invites", "twice", "signed_out", "prove") else None)

    # -- invite a friend (the owner's A, three each, Dec 11) --------------------
    #
    # A member's own invites, from Settings: the same link as the owner's
    # (once, 14 days), the join page naming who sent it, three to give. The
    # owner sees every one on Invites and can take back any not yet used.

    @bp.post("/you/invite")
    @_rests()
    def you_invite():
        """Make one of your invite links: shown once, in Settings."""
        person, away = me_or_signin()
        if away:
            return away
        if not origin_ok() or not token_ok():
            return _refused_page()
        # The try is counted before anything is read through the session
        # (security.over: on SQLite a read held open keeps its commit waiting).
        if over("invite-make", "person|" + person.public_id):
            return redirect(url_for("social.you", place="invite", note="limited"), 303)
        from .comments import may_comment
        if person.is_admin or not may_comment(person):
            return redirect(url_for("social.you", place="invite"), 303)
        sess = site().session()
        have = member_invites(sess, person)
        if have is None or have["held"] >= MEMBER_INVITES:
            return redirect(url_for("social.you", place="invite", note="no_invites"), 303)
        # THE READS END BEFORE THE WRITE BEGINS (security.over's "one statement
        # a transaction"): a transaction that read and then writes can wait on
        # another doing the same, and SQLite fails one of the two at once, a
        # double tap's second answered with the resting page.
        sess.commit()
        # WRITTEN FIRST, THEN COUNTED (security.over's rule, no lock of either
        # database's): the link is kept, then every link of theirs is counted,
        # so two made at the very same instant are never both let past three;
        # past it, this one is taken back out. At the edge both may be, and
        # the page says so plainly (`twice`).
        code, inv = make_invite(sess, "join", created_by_id=person.id)
        made_id = inv.id
        sess.commit()
        held = member_invites(sess, person)["held"]
        # AND THE COUNT'S READ ENDS BEFORE THE TAKING BACK (main after #1431,
        # Dec 20): two made at the same instant that both count past three
        # both take theirs back, and a take-back in the count's own
        # transaction waited on the other's, so SQLite failed one at once,
        # the resting page. Each now on its own, as security.over has it.
        sess.commit()
        if held > MEMBER_INVITES:
            sess.execute(sa.delete(Invite).where(Invite.id == made_id))
            sess.commit()
            return redirect(url_for("social.you", place="invite", note="twice"), 303)
        return you(place="invite", made=link_for(code, "join"))

    @bp.post("/you/invite/<invite_id>/back")
    @_rests()
    def you_invite_back(invite_id):
        """Take back one of your links nobody has used: it stops working, its
        row goes, and the invite is yours to give again."""
        person, away = me_or_signin()
        if away:
            return away
        if not origin_ok() or not token_ok():
            return _refused_page()
        sess = site().session()
        inv = sess.execute(sa.select(Invite).where(Invite.public_id == invite_id, Invite.kind == "join",
                                                   Invite.created_by_id == person.id,
                                                   Invite.used_at.is_(None))).scalar_one_or_none()
        if inv is not None:
            sess.execute(sa.delete(Challenge).where(Challenge.invite_id == inv.id))
            sess.delete(inv)
            sess.flush()
        return redirect(url_for("social.you", place="invite", note="taken_back"), 303)

    # -- it is you, shown once more (passkeys.proved: the security pass of Dec 24, S1) --

    @bp.post("/you/prove/options")
    @_rests(json_answer=True)
    def prove_options():
        """Before a door that gives or takes the account (a passkey added or
        removed, the account deleted, an admin's sign-in link): {"proved":
        true} where this browser showed a passkey of yours a moment ago, else
        the challenge one of YOUR passkeys signs (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        person = current_person()
        if person is None:
            return _json_error("signed_out", 401)
        if passkeys.proved(person):
            return jsonify({"proved": True})
        if over("prove", "person|" + person.public_id):
            return _json_error("limited", 429)
        where, err = _rp_or_error()
        if err:
            return err
        mine = [k.credential_id for k in site().session().execute(
            sa.select(Passkey).where(Passkey.person_id == person.id, Passkey.rp_id == where[0])).scalars()]
        challenge = passkeys.begin("prove", person_id=person.id)
        return jsonify({"options": passkeys.authentication_options(challenge, rp_id=where[0], allow=mine)})

    @bp.post("/you/prove/verify")
    @_rests(json_answer=True)
    def prove_verify():
        """The passkey's answer: checked as a sign-in's is, and one of the
        signed-in person's own; then noted for this browser (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        person = current_person()
        if person is None:
            return _json_error("signed_out", 401)
        where, err = _rp_or_error()
        if err:
            return err
        row = passkeys.take("prove")
        if row is None or row.person_id != person.id:
            return _json_error("expired", 400)
        sess = site().session()
        try:
            parsed = passkeys.read_assertion(_body().get("credential"))
            key = sess.execute(sa.select(Passkey).where(Passkey.credential_id == parsed.raw_id)
                               ).scalar_one_or_none()
            # Somebody else's passkey says nothing of this person, however good it is.
            if key is None or key.rp_id != where[0] or key.person_id != person.id:
                return _json_error("unknown", 400)
            ok = passkeys.verify_assertion(parsed, row.challenge, rp_id=where[0], origin=where[1],
                                           public_key=key.public_key, sign_count=int(key.sign_count))
        except passkeys.Refused as no:
            return _json_error(no.key, 400)
        key.sign_count = ok.new_sign_count
        key.backed_up = bool(ok.credential_backed_up)
        key.last_used_at = utcnow()
        passkeys.prove(person.id)
        return jsonify({"ok": True})

    @bp.post("/you/passkeys/options")
    @_rests(json_answer=True)
    def passkey_add_options():
        """The challenge for another passkey on your account (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        person = current_person()
        if person is None:
            return _json_error("signed_out", 401)
        if not passkeys.proved(person):
            return _json_error("prove", 403)
        if over("passkey-add", "person|" + person.public_id):
            return _json_error("limited", 429)
        where, err = _rp_or_error()
        if err:
            return err
        sess = site().session()
        me = sess.get(Person, person.id)
        have = [k.credential_id for k in sess.execute(
            sa.select(Passkey).where(Passkey.person_id == person.id)).scalars()]
        challenge = passkeys.begin("add", person_id=person.id)
        return jsonify({"options": passkeys.registration_options(
            challenge, rp_id=where[0], user_handle=me.user_handle, handle=me.handle,
            display_name=me.display_name, exclude=have)})

    @bp.post("/you/passkeys/verify")
    @_rests(json_answer=True)
    def passkey_add_verify():
        """The new passkey: checked and added to your account (JSON)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        person = current_person()
        if person is None:
            return _json_error("signed_out", 401)
        if not passkeys.proved(person):
            return _json_error("prove", 403)
        where, err = _rp_or_error()
        if err:
            return err
        row = passkeys.take("add")
        if row is None or row.person_id != person.id:
            return _json_error("expired", 400)
        credential = _body().get("credential")
        try:
            made = passkeys.verify_registration(credential, row.challenge, rp_id=where[0], origin=where[1])
        except passkeys.Refused as no:
            return _json_error(no.key, 400)
        sess = site().session()
        names = [k.nickname for k in sess.execute(sa.select(Passkey).where(Passkey.person_id == person.id)).scalars()]
        try:
            with sess.begin_nested():
                sess.add(Passkey(public_id=new_public_id(), person_id=person.id,
                                 credential_id=made.credential_id, public_key=made.credential_public_key,
                                 sign_count=made.sign_count, transports=passkeys.transports_of(credential),
                                 rp_id=where[0], backed_up=bool(made.credential_backed_up),
                                 nickname=passkeys.default_nickname(request.user_agent.string, names),
                                 created_at=utcnow()))
                sess.flush()
        except sa.exc.IntegrityError:
            return _json_error("already", 409)
        return jsonify({"ok": True, "go": url_for("social.you", place="passkeys", note="added")})

    def _my_key(person, key_id):
        sess = site().session()
        key = sess.execute(sa.select(Passkey).where(Passkey.public_id == key_id,
                                                    Passkey.person_id == person.id)).scalar_one_or_none()
        if key is None:
            abort(404)
        return sess, key

    @bp.post("/you/passkeys/<key_id>/rename")
    @_rests()
    def passkey_rename(key_id):
        """Give one of your passkeys a name you will know it by."""
        if not origin_ok() or not token_ok():
            return _refused_page()
        person, away = me_or_signin()
        if away:
            return away
        sess, key = _my_key(person, key_id)
        name, err = check_name(request.form.get("nickname"))
        if err:
            return redirect(url_for("social.you", place="passkeys", note="name"), 303)
        key.nickname = name
        return redirect(url_for("social.you", place="passkeys", note="renamed"), 303)

    @bp.post("/you/passkeys/<key_id>/remove")
    @_rests()
    def passkey_remove(key_id):
        """Remove one of your passkeys, never the last: an account with none
        could not be signed in to."""
        if not origin_ok() or not token_ok():
            return _refused_page()
        person, away = me_or_signin()
        if away:
            return away
        sess, key = _my_key(person, key_id)
        # The person's row locked first (PostgreSQL; SQLite has one writer
        # anyway), so two removals at once cannot each see the other's key
        # and leave the account with none.
        sess.execute(sa.select(Person.id).where(Person.id == person.id).with_for_update())
        count = sess.execute(sa.select(sa.func.count()).select_from(Passkey)
                             .where(Passkey.person_id == person.id)).scalar()
        if count <= 1:
            return redirect(url_for("social.you", place="passkeys", note="last"), 303)
        # One that would go: its person's passkey shown a moment ago, first
        # (passkeys.proved). Another's key and the last one answer as they did.
        if not passkeys.proved(person):
            return redirect(url_for("social.you", place="passkeys", note="prove"), 303)
        sess.delete(key)
        sess.flush()
        return redirect(url_for("social.you", place="passkeys", note="removed"), 303)

    @bp.get("/you/delete")
    @_rests()
    def delete_account():
        """Delete your account: what goes and what stays, said first."""
        person, away = me_or_signin()
        if away:
            return away
        return _page("delete.html", here="settings", me=person, token=csrf_token(), wrong=False,
                     **_what_goes(person))

    @bp.post("/you/delete")
    @_rests()
    def delete_account_now():
        """Delete it, for real, once the handle is typed to say so."""
        if not origin_ok() or not token_ok():
            return _refused_page()
        person, away = me_or_signin()
        if away:
            return away
        typed = (request.form.get("confirm") or "").strip()
        if typed.startswith("@"):
            typed = typed[1:]
        if not hmac.compare_digest(typed.lower().encode(), person.handle.lower().encode()):
            return _page("delete.html", 400, here="settings", me=person, token=csrf_token(), wrong=True,
                         **_what_goes(person))
        if not passkeys.proved(person):
            return _page("delete.html", 403, here="settings", me=person, token=csrf_token(), wrong=False,
                         prove=True, **_what_goes(person))
        delete_person(site().session(), person.id)
        sign_out()
        return _page("deleted.html", here="deleted", hide_nav=True)

    # -- invites: admins only -------------------------------------------------------

    def _admin():
        """The signed-in admin, or the same 404 any missing page gives: the
        same words and the same headers (the site's own are held back from
        it), so the page cannot be told from one that is not there."""
        person = current_person()
        if person is None or not person.is_admin:
            g.social_hidden = True
            abort(404)
        return person

    def _invites_page(person, status=200, made=None, made_kind=None, made_for=None, unknown=None, prove=False):
        sess = site().session()
        now = utcnow()
        # Links nobody used before they ran out are deleted as the list is read.
        sess.execute(sa.delete(Invite).where(Invite.used_at.is_(None), Invite.expires_at <= now)
                     .execution_options(synchronize_session=False))
        # Whose each is too: a member's own (the owner's A) say "from @them".
        by = sa.orm.aliased(Person)
        rows = sess.execute(sa.select(Invite, Person.handle, by.handle)
                            .outerjoin(Person, Person.id == Invite.for_person_id)
                            .outerjoin(by, by.id == Invite.created_by_id)
                            .where(Invite.used_at.is_(None))
                            .order_by(Invite.created_at.desc(), Invite.id.desc()).limit(100)).all()
        # Asking for a way back in (B02), newest first, each with when it came.
        from .profiles import saved_ago
        asks = [(ask, who, saved_ago(ask.created_at, now)) for ask, who in way_back_asks(sess)]
        return _page("invites.html", status, here="invites", me=person, waiting=rows, made=made,
                     made_kind=made_kind, made_for=made_for, unknown=unknown, asks=asks, prove=prove,
                     token=csrf_token())

    @bp.get("/invites")
    @_rests()
    def invites():
        """Invites (admins only): make a link, see the unused ones, revoke."""
        person = _admin()
        return _invites_page(person)

    @bp.post("/invites")
    @_rests()
    def invites_make():
        """Make a join link: works once, for 14 days."""
        person = _admin()
        if not origin_ok() or not token_ok():
            return _refused_page()
        if over("invite-make", "person|" + person.public_id):
            return _limited_page()
        code, _inv = make_invite(site().session(), "join", created_by_id=person.id)
        return _invites_page(person, made=link_for(code, "join"), made_kind="join")

    @bp.post("/invites/recover")
    @_rests()
    def invites_recover():
        """Make a recovery link for a named person: works once, for an hour,
        and adds a passkey to their account."""
        person = _admin()
        if not origin_ok() or not token_ok():
            return _refused_page()
        # A sign-in link adds a passkey to somebody's account: the same door (passkeys.proved).
        if not passkeys.proved(person):
            return _invites_page(person, status=403, prove=True)
        if over("invite-make", "person|" + person.public_id):
            return _limited_page()
        handle, err = check_handle(request.form.get("handle"))
        sess = site().session()
        who = None if err else sess.execute(sa.select(Person).where(Person.handle_key == handle.lower())
                                            ).scalar_one_or_none()
        if who is None:
            shown = (request.form.get("handle") or "").strip().lstrip("@")[:20]
            return _invites_page(person, status=404, unknown=shown or "?")
        code, _inv = make_invite(sess, "recover", created_by_id=person.id, for_person_id=who.id)
        return _invites_page(person, made=link_for(code, "recover"), made_kind="recover", made_for=who.handle)

    def _ask(ask_id):
        """An ask for a way back in by its public id, with its person, or None."""
        if not isinstance(ask_id, str) or len(ask_id) > 24:
            return None
        return site().session().execute(sa.select(WayBackAsk, Person).join(Person, Person.id == WayBackAsk.person_id)
                                        .where(WayBackAsk.public_id == ask_id)).first()

    @bp.post("/invites/asks/<ask_id>/link")
    @_rests()
    def invites_ask_link(ask_id):
        """Make the sign-in link somebody asked for (B02): shown once, as Help
        someone back in shows it, for the admin to send the way they already
        reach them; the ask goes. One already answered by another admin is
        gone: back to Invites."""
        person = _admin()
        if not origin_ok() or not token_ok():
            return _refused_page()
        if not passkeys.proved(person):
            return _invites_page(person, status=403, prove=True)
        if over("invite-make", "person|" + person.public_id):
            return _limited_page()
        got = _ask(ask_id)
        if got is None:
            return redirect(url_for("social.invites"), 303)
        ask, who = got
        sess = site().session()
        sess.delete(ask)
        code, _inv = make_invite(sess, "recover", created_by_id=person.id, for_person_id=who.id)
        return _invites_page(person, made=link_for(code, "recover"), made_kind="recover", made_for=who.handle)

    @bp.post("/invites/asks/<ask_id>/not-now")
    @_rests()
    def invites_ask_later(ask_id):
        """Not now (B02): the ask goes; nothing is made, and nobody is told."""
        person = _admin()
        if not origin_ok() or not token_ok():
            return _refused_page()
        got = _ask(ask_id)
        if got is not None:
            sess = site().session()
            sess.delete(got[0])
            sess.flush()
        return redirect(url_for("social.invites"), 303)

    @bp.post("/invites/<invite_id>/revoke")
    @_rests()
    def invites_revoke(invite_id):
        """Revoke an unused link: it stops working, and its row goes."""
        person = _admin()
        if not origin_ok() or not token_ok():
            return _refused_page()
        sess = site().session()
        inv = sess.execute(sa.select(Invite).where(Invite.public_id == invite_id,
                                                   Invite.used_at.is_(None))).scalar_one_or_none()
        if inv is not None:
            sess.execute(sa.delete(Challenge).where(Challenge.invite_id == inv.id))
            sess.delete(inv)
            sess.flush()
        return redirect(url_for("social.invites"), 303)

    return bp


class _Gone(Exception):
    """The invite was spent by somebody else a moment ago."""
