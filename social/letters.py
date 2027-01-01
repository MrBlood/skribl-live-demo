"""DRAWN LETTERS (the owner's yes, Nov 26, A for all six; DECISIONS.md,
"Drawn letters, mocked" and "Drawn letters: the owner's yes"; FUTURE.md 4,
"messages as drawn letters"). A drawing for one other person, only ever
between the two of you.

    /letters                        Send one: {"to": a handle, "payload"},
                                    or write back: {"written_on": a letter,
                                    "payload"} (JSON)
    /letters/<id>/write-back        For the composer: the letter to lay
                                    under the pen ({payload, first, own}),
                                    as Draw back's way in hands one over
    /letters/<id>/open              The recipient's page started playing it
    /letters/<id>/take-back         The sender, until it is opened: it goes
    /letters/<id>/delete            Gone from your side; from both, it goes
    /letters                        Letters: Activity's own rows (the pages)
    /letters/more?before=           Load more's next page of them (JSON)
    /letters/write                  Write: the people you may write to
    /letters/@<handle>              The two of you
    /letters/@<handle>/more?before= Load more's next page of it (JSON)

WHO CAN WRITE (choice 1): two people who follow each other, and nobody
across a block (pair_ok). Neither may be taken down. Writing back is
writing, under the same rule.

WHAT A LETTER IS (choice 2): a drawing, the Pad's, words drawn in your own
hand with its Text. A Flip letter is next, on the list; no photos and no
music at first (choice 6), refused at Send with a kind word.

WRITTEN BACK ON (choice 5, Draw back's way; the owner's yes, Nov 26: "A
written-back letter replays theirs in three seconds first (Draw back's
way), then yours at your pace"). The server joins the two from the letter as
Skribl stores it (drawback.join), never from what a browser says it was:
theirs squeezed to OVERTURE_MS when longer, then yours. A letter is ONE
WHOLE DRAWING, as draw-backs were before two hands, so a sheet written back
on several times plays in order; the two of you show each sheet once.

READ BY ITS TWO ALONE. Its drawing is Skribl's with the site's own
visibility, "letter": the host installs readable() as its visibility policy
(app.py, beside the block rule) and holds the state (Skribl's held states:
no author can make a letter public, or a post a letter, through Skribl's own
routes). An admin reads one only once it is reported to them. Never listed:
Skribl's listings show public drawings (and an author's own public, unlisted
and private), the site's pages list post rows, and a letter is neither.

OPENED by a POST from the recipient's page as it starts playing, never on a
GET, so a prefetch opens nothing. TAKE BACK deletes the letter and its
drawing, until it is opened; nothing says when it was. DELETE hides it from
your side; once both have, it goes.

NOT IN ACTIVITY (the envelope has its own dot: dot()), and NOT CHAT: no
typing dots and no "seen".

EVERY LETTER IN REACH, A PAGE AT A TIME (an outside review's deeper pass,
Nov 29: BUG-012 and BUG-013; the owner, Dec 6: "measure, then fix"). The
pages ask the database what is shown to you (_shown: shown_to() as SQL), so
nothing deleted, taken down or across a block, and no letter inside a
written-back sheet, takes a place a letter shown could have had; Letters
shows ROWS sheets and the two of you SHEETS, each with Load more for the
rest, by a cursor of time and address (no internal id, posts.py's way). The
envelope's dot counts in the database and loads no letter. Measured first:
DECISIONS.md, "Letters, every letter in reach, a page at a time".
"""
import base64
import json
from datetime import datetime, timezone

import sqlalchemy as sa
from flask import jsonify, redirect, request, url_for

from .accounts import _json_error, _rests
from .models import PERSON_PREFIX, Letter, Person, as_utc, new_public_id, utcnow
from .security import current_person, origin_ok, over, site, token_ok

#: The visibility a letter's drawing has in Skribl: the site's own state.
LETTER = "letter"

#: What a letter's drawing is called in Skribl (it shows nowhere but to its two).
TITLE = "A letter"


# ---- who can write, who can read ----------------------------------------------

def pair_ok(me, who):
    """Whether `me` may write to `who`: two people, both here and neither
    taken down, who follow each other, with no block between them."""
    from .follows import is_following
    from .safety import between
    if me is None or who is None or me.id == who.id:
        return False
    # Read here: the request's own snapshot of `me` carries no takedown.
    if site().session().execute(sa.select(Person.id).where(Person.id.in_((me.id, who.id)),
                                                           Person.taken_down_at.isnot(None)).limit(1)).first():
        return False
    return not between(me, who) and is_following(me, who) and is_following(who, me)


def _mine(letter, me):
    """Whether `letter` is on `me`'s side: theirs to send or to have, and not
    deleted from it."""
    if me is None or letter is None:
        return False
    if letter.sender_id == me.id:
        return letter.sender_deleted_at is None
    if letter.recipient_id == me.id:
        return letter.recipient_deleted_at is None
    return False


def _other_id(letter, me):
    return letter.recipient_id if letter.sender_id == me.id else letter.sender_id


def shown_to(letter, me):
    """Whether `letter` is on `me`'s side and shown to them: not taken down
    (its sender still has it, saying so: taken_down), and no block between
    the two."""
    from .safety import blocked_ids
    if not _mine(letter, me):
        return False
    if letter.taken_down_at is not None and letter.sender_id != me.id:
        return False
    return _other_id(letter, me) not in blocked_ids(me)


def readable(post, viewer_id):
    """THE HOST'S VISIBILITY POLICY FOR A LETTER'S DRAWING (app.py installs
    it beside the block rule): None for every drawing that is not a letter's
    (Skribl's rules and the host's other policies decide); for one that is,
    True for either of its two, on their side and with no block between
    them, or for an admin once it is reported; False for everybody else. A
    drawing marked a letter that no letter names is nobody's."""
    if getattr(post, "visibility", None) != LETTER:
        return None
    vid = str(viewer_id or "")
    if not vid.startswith(PERSON_PREFIX):
        return False
    sess = site().session()
    me = sess.execute(sa.select(Person).where(Person.public_id == vid)).scalar_one_or_none()
    if me is None:
        return False
    rows = sess.execute(sa.select(Letter).where(Letter.skribl_id == post.public_id)).scalars().all()
    if any(shown_to(r, me) for r in rows):
        return True
    if me.is_admin and rows:
        from .models import Report
        ids = [r.public_id for r in rows]
        if sess.execute(sa.select(Report.id).where(Report.kind == "letter", Report.target.in_(ids))
                        .limit(1)).first() is not None:
            return True
    return False


def on(public_id, me):
    """The letter `public_id` as `me` may have it (shown_to), or None."""
    pid = str(public_id or "")
    if not (0 < len(pid) <= 24) or me is None:
        return None
    row = site().session().execute(sa.select(Letter).where(Letter.public_id == pid)).scalar_one_or_none()
    return row if row is not None and shown_to(row, me) else None


def enabled():
    """Whether the host taught Skribl the letter's state, held (app.py does,
    with its policy): without it no letter can be made, and none is offered.
    Held is among the values taught (set_visibility_values refuses else)."""
    from skribl import visibility_held
    return LETTER in visibility_held()


# ---- what the pages read ---------------------------------------------------------

def written_back_ids(ids):
    """Of the letters `ids`, those a letter was written back on: shown inside
    the one written on them, never on their own."""
    if not ids:
        return set()
    t = Letter.__table__
    return {r[0] for r in site().session().execute(
        sa.select(t.c.written_on_id).where(t.c.written_on_id.in_(sorted(ids))).distinct())}


def _shown(me, blocked, L=Letter):
    """shown_to(), asked of the database, for `L` (Letter, or an alias of it
    for a letter held inside another): on `me`'s side (theirs to send or to
    have, not deleted from it), not taken down but to its sender, and nobody
    across a block (`blocked`: safety.blocked_ids). What the pages leave out
    is left out before a page is cut, so it never takes a place a letter
    shown could have had (BUG-012)."""
    cond = [sa.or_(sa.and_(L.sender_id == me.id, L.sender_deleted_at.is_(None)),
                   sa.and_(L.recipient_id == me.id, L.recipient_deleted_at.is_(None))),
            sa.or_(L.taken_down_at.is_(None), L.sender_id == me.id)]
    if blocked:
        other = sa.case((L.sender_id == me.id, L.recipient_id), else_=L.sender_id)
        cond.append(other.notin_(sorted(blocked)))
    return sa.and_(*cond)


def _sheet(me):
    """A SHEET: a letter shown to `me` that no letter shown to them was
    written back on (that one holds it, and shows it inside)."""
    from sqlalchemy.orm import aliased
    from .safety import blocked_ids
    blocked = blocked_ids(me)
    held = aliased(Letter)
    return sa.and_(_shown(me, blocked),
                   ~sa.exists().where(held.written_on_id == Letter.id, _shown(me, blocked, held)))


def _cursor(row):
    """Where a page ended: its last letter's time and address, naming no
    internal id (posts.py's cursor, for letters)."""
    raw = f"{int(as_utc(row.created_at).timestamp() * 1_000_000)}.{row.public_id}"
    return base64.urlsafe_b64encode(raw.encode()).rstrip(b"=").decode()


def _after(text):
    """What comes after a page that ended at `text` (_cursor), newest first:
    an older letter, or one at that very time after it by address. True with
    no cursor; None for one that is not ours (a bad request)."""
    if not text:
        return sa.true()
    try:
        raw = base64.urlsafe_b64decode(text + "=" * (-len(text) % 4)).decode()
        us, pid = raw.split(".", 1)
        at = datetime.fromtimestamp(int(us) / 1_000_000, tz=timezone.utc)
    except (ValueError, TypeError, UnicodeDecodeError, OverflowError, OSError):
        return None
    if not (0 < len(pid) <= 24):
        return None
    return sa.or_(Letter.created_at < at, sa.and_(Letter.created_at == at, Letter.public_id < pid))


def _page(where, limit, before):
    """A page of sheets, newest first, after `before`: (letters, the next
    page's cursor or None), or None for a cursor that is not ours. One more
    than the page is read, to know whether there is a next."""
    after = _after(before)
    if after is None:
        return None
    got = site().session().execute(
        sa.select(Letter).where(where, after)
        .order_by(Letter.created_at.desc(), Letter.public_id.desc()).limit(limit + 1)).scalars().all()
    page = got[:limit]
    return page, (_cursor(page[-1]) if len(got) > limit and page else None)


def between_us(me, who, before=None):
    """The sheets between `me` and `who` on `me`'s side, newest first, a
    page (SHEETS) at a time: (letters, next cursor or None), or None for a
    cursor that is not ours (BUG-013: it read every letter between them)."""
    if me is None or who is None or me.id == who.id:
        return [], None
    pair = sa.or_(sa.and_(Letter.sender_id == me.id, Letter.recipient_id == who.id),
                  sa.and_(Letter.sender_id == who.id, Letter.recipient_id == me.id))
    return _page(sa.and_(pair, _sheet(me)), SHEETS, before)


def _waiting(me):
    """Letters to `me` they have not opened, as shown_to() leaves them."""
    from .safety import blocked_ids
    return sa.and_(Letter.recipient_id == me.id, Letter.opened_at.is_(None),
                   Letter.recipient_deleted_at.is_(None), Letter.taken_down_at.is_(None),
                   _shown(me, blocked_ids(me)))


def unopened(me, limit=None):
    """Letters to `me` they have not opened, newest first: the newest
    `limit` of them, or all."""
    if me is None:
        return []
    q = sa.select(Letter).where(_waiting(me)).order_by(Letter.created_at.desc(), Letter.id.desc())
    if limit:
        q = q.limit(limit)
    return site().session().execute(q).scalars().all()


def dot(me):
    """The envelope's dot: how many letters wait unopened for `me`, counted
    in the database. It is asked on every page, and loads no letter (BUG-013:
    it read every one of them to count them)."""
    if me is None:
        return 0
    return site().session().execute(
        sa.select(sa.func.count()).select_from(Letter).where(_waiting(me))).scalar_one()


def dot_for_request():
    """"new" when a letter waits unopened for the person signed in, else None:
    the envelope's dot, asked once a request (a phone's top and a desk's rail
    are the same page). A dot that cannot be read is no dot."""
    from flask import g
    if "social_letters_dot" in g:
        return g.social_letters_dot
    got = None
    try:
        got = "new" if dot(current_person()) else None
    except sa.exc.SQLAlchemyError:
        site().say_once("letters-dot", "the site could not read the letters waiting for the envelope's dot; "
                                       "it shows none until it can. Are its tables up to date? "
                                       "python -m alembic -c social/alembic.ini upgrade head")
    g.social_letters_dot = got
    return got


def hand_at(original, joined):
    """Where the answer's hand starts in `joined` (drawback.join of
    `original` and an answer): the time of its first point, in the drawing's
    own milliseconds. None when the original had no points."""
    from .drawback import _frame0, _points
    n = len(_points(_frame0(original) or {}))
    pts = _points(_frame0(joined) or {})
    if not n or len(pts) <= n:
        return None
    t = pts[n].get("t")
    return int(t) if isinstance(t, (int, float)) and not isinstance(t, bool) else None


def friends(me):
    """The people `me` may write to (pair_ok), by name: those who follow each
    other with them, nobody hidden. For Write's list."""
    from .follows import _on
    from .models import Follow
    from .safety import hidden_ids
    if me is None:
        return []
    from sqlalchemy.orm import aliased
    a, b2 = aliased(Follow), aliased(Follow)
    q = (sa.select(Person).join(a, sa.and_(a.followed_id == Person.id, a.follower_id == me.id, a.ended_at.is_(None)))
         .join(b2, sa.and_(b2.follower_id == Person.id, b2.followed_id == me.id, b2.ended_at.is_(None)))
         .where(Person.taken_down_at.is_(None)).order_by(sa.func.lower(Person.display_name), Person.id))
    hid = hidden_ids(me)
    return [p for p in site().session().execute(q).scalars().all() if p.id not in hid]


#: A page of Letters' rows, the rest a Load more away.
ROWS = 100
#: A page of the two of you, the rest a Load more away: twenty sheets, as a
#: page of Home is twenty posts (posts.PAGE), each with its player.
SHEETS = 20


def _people_of(ids):
    if not ids:
        return {}
    return {p.id: p for p in site().session().execute(sa.select(Person).where(Person.id.in_(sorted(ids)))).scalars()}


def rows(me, skribl_blueprint="skribl", before=None):
    """LETTERS' ROWS (Activity's own, the mock's choice 3 and 4): the sheets
    on `me`'s side, newest first, each sheet once (a letter written back on
    is inside the one written on it), a page (ROWS) at a time: (rows, next
    cursor or None), or None for a cursor that is not ours. Each row: the
    letter, the other person, whether it is to me, `new` (to me and not
    opened: sealed, its dot), what it says, and its small picture (never a
    sealed one's: the envelope)."""
    from skribl import describe_posts
    from .activity import _pic
    if me is None:
        return [], None
    got = _page(sa.and_(sa.or_(Letter.sender_id == me.id, Letter.recipient_id == me.id), _sheet(me)), ROWS, before)
    if got is None:
        return None
    sheets, nxt = got
    people = _people_of({_other_id(r, me) for r in sheets})
    seen = describe_posts([r.skribl_id for r in sheets], viewer_id=me.public_id) if sheets else {}
    out = []
    for r in sheets:
        who = people.get(_other_id(r, me))
        if who is None:
            continue
        to_me = r.recipient_id == me.id
        new = to_me and r.opened_at is None
        out.append({"letter": r, "who": who, "to_me": to_me, "new": new, "back": r.written_on_id is not None,
                    "opened": r.opened_at is not None, "down": r.taken_down_at is not None,
                    "pic": None if new else _pic(r.skribl_id, seen.get(r.skribl_id), skribl_blueprint, inner=50),
                    "href": url_for("social.letters_with", handle=who.handle) + "#l-" + r.public_id})
    return out, nxt


def sheets(me, who, skribl_blueprint="skribl", before=None):
    """THE TWO OF YOU: the sheets between `me` and `who`, newest first, a
    page (SHEETS) at a time: (sheets, next cursor or None), or None for a
    cursor that is not ours. Each with what its page shows: its drawing as
    Skribl describes it to `me` (its shape and its line), the mark where the
    last hand starts, whose hands in the order they play, and what `me` may
    do with it."""
    from skribl import describe_posts
    from .models import first_name
    page = between_us(me, who, before)
    if page is None:
        return None
    got, nxt = page
    seen = describe_posts([r.skribl_id for r in got], viewer_id=me.public_id) if got else {}
    may = pair_ok(me, who)
    out = []
    for r in got:
        from .drawback import read_hands
        order = []
        for pid, _ms in read_hands(r.hands_json) or []:
            order.append("yours" if pid == me.id else (first_name(who.display_name) + "\u2019s"))
        to_me = r.recipient_id == me.id
        # "Theo’s, then yours": whose hands, in the order they play.
        said = ", then ".join(order)
        said = (said[:1].upper() + said[1:]) if len(order) > 1 else ""
        out.append({"letter": r, "to_me": to_me, "sk": seen.get(r.skribl_id), "new": to_me and r.opened_at is None,
                    "back": r.written_on_id is not None, "down": r.taken_down_at is not None,
                    "marks": [{"ms": r.hand_at_ms}] if r.hand_at_ms else None,
                    "hands": said,
                    "write_back": to_me and may and r.taken_down_at is None,
                    "take_back": not to_me and r.opened_at is None,
                    "report": to_me and r.taken_down_at is None})
    return out, nxt


# ---- going ------------------------------------------------------------------------

def _locked(row):
    """`row` read again, held until this request ends, or None once it is
    gone. ONE AT A TIME (an outside review's deeper pass, Nov 29): a take
    back read "not opened" and then deleted, so an open landing between the
    two went with the letter; two deletes at once each saw the other's mark
    unset, and a letter both had deleted stayed, with its drawing. What a
    take back or a delete decides on is the row as it is now, and another of
    them, or an open, waits for it (PostgreSQL's FOR UPDATE; SQLite writes one
    at a time, and leaves the words out). verify_letterrace makes each race
    happen."""
    return site().session().execute(
        sa.select(Letter).where(Letter.id == row.id).with_for_update()
        .execution_options(populate_existing=True)).scalar_one_or_none()


def _drop(row):
    """A letter and its drawing, gone (Skribl's delete_post, as the site:
    who may is the route's to say)."""
    from skribl import SkriblNotFound, delete_post
    sess = site().session()
    sid = row.skribl_id
    sess.execute(sa.update(Letter).where(Letter.written_on_id == row.id).values(written_on_id=None)
                 .execution_options(synchronize_session=False))
    sess.delete(row)
    sess.flush()
    # The drawing goes with its last letter (a drawing is one letter's).
    if sess.execute(sa.select(Letter.id).where(Letter.skribl_id == sid).limit(1)).first() is None:
        try:
            delete_post(sid, require_author=False)
        except SkriblNotFound:
            pass


def drop_person_letters(person_id):
    """Every letter an account sent or received, and their drawings
    (accounts.delete_person): a letter is the two's, and one written back on
    holds both hands, so it goes with either."""
    sess = site().session()
    rows = sess.execute(sa.select(Letter).where(sa.or_(Letter.sender_id == person_id,
                                                       Letter.recipient_id == person_id))
                        .order_by(Letter.id.desc())).scalars().all()
    for row in rows:
        _drop(row)


# ---- the routes -------------------------------------------------------------------

def _refuse_media(payload):
    """Why `payload` can't be a letter yet, or None: a Flip ("pages", the Pad
    first), a photo or music (choice 6), or anything Draw back can't hold."""
    from .drawback import drawable, flip_pages
    if flip_pages(payload) is not None:
        return "pages"
    return drawable(payload, answer=True)


def register(bp, skribl_blueprint="skribl"):
    """Add the letters' routes to the site's blueprint."""

    @bp.post("/letters")
    @_rests(json_answer=True)
    def letter_send():
        """Send a letter ({"to": handle, "payload"}) or write back on one
        ({"written_on": its id, "payload"}). Lands on the two of you."""
        from skribl import SkriblRejected, SkriblUnavailable, create_post, read_payload
        from .drawback import all_points, hands, join, same_shape
        from .safety import _person_by_handle
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if not enabled():
            return _json_error("letters_off", 404)
        if over("letter", "person|" + me.public_id):
            return _json_error("limited", 429)
        from .comments import may_comment
        if not may_comment(me):
            return _json_error("taken_down", 403)
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return _json_error("no_drawing", 400)
        payload = body.get("payload")
        if not isinstance(payload, dict) or not all_points(payload):
            return _json_error("no_drawing", 400)
        why = _refuse_media(payload)
        if why:
            return _json_error("letter_unsupported", 400, why=why)
        sess = site().session()
        drawing = dict(payload)
        drawing.pop("thumbnailOwn", None)
        drawing.pop("thumbnailOwnLarge", None)
        drawing.pop("thumbnailTile", None)
        written_on = None
        hand_ms = None
        whose = None
        if body.get("written_on") is not None:
            written_on = on(body.get("written_on"), me)
            # Written back on by the one it came to, while it is theirs to have.
            if written_on is None or written_on.recipient_id != me.id or written_on.taken_down_at is not None:
                return _json_error("letter_gone", 404)
            who = sess.get(Person, written_on.sender_id)
            if body.get("to") is not None and (who is None or str(body.get("to")).lstrip("@").lower() != who.handle_key):
                return _json_error("bad", 400)
            if not pair_ok(me, who):
                return _json_error("not_friends", 403)
            original = read_payload(written_on.skribl_id, viewer_id=me.public_id, inline_media=True)
            if original is None:
                return _json_error("letter_gone", 404)
            if any(p.get("erase") for p in all_points(payload)):
                return _json_error("letter_unsupported", 400, why="erase")
            if not same_shape(original, payload):
                return _json_error("letter_shape", 400)
            whose = hands(original, payload, written_on.hands_json, who.id, me.id)
            joined = join(original, drawing)
            hand_ms = hand_at(original, joined)
            drawing = joined
        else:
            who = _person_by_handle(body.get("to"))
            if who is None or not pair_ok(me, who):
                # Nobody by that name, or nobody you may write to: said the same.
                return _json_error("not_friends", 403)
        drawing["visibility"] = LETTER
        drawing["title"] = TITLE
        drawing.pop("caption", None)
        try:
            made = create_post(drawing, author_id=me.public_id)
        except SkriblRejected as exc:
            return _json_error("rejected", exc.status if 400 <= exc.status < 500 else 400, message=exc.message)
        except SkriblUnavailable:
            return _json_error("busy", 503)
        row = Letter(public_id=new_public_id(8), sender_id=me.id, recipient_id=who.id, skribl_id=made.public_id,
                     written_on_id=written_on.id if written_on is not None else None, hand_at_ms=hand_ms,
                     hands_json=json.dumps(whose) if whose else None)
        sess.add(row)
        sess.flush()
        # A NUDGE, where their device has New letters on (push.py; the
        # owner's yes, Nov 26).
        from .push import note
        note(who.id, me.id, "letters")
        return jsonify({"ok": True, "letter": row.public_id,
                        "go": url_for("social.letters_with", handle=who.handle)})

    @bp.get("/letters/<public_id>/write-back")
    @_rests(json_answer=True)
    def letter_write_back(public_id):
        """For the composer: the letter to write back on ({payload, first,
        own}), as Draw back's way in hands a drawing over. The one it came
        to, while they may still write to its sender."""
        from skribl import read_payload
        from .models import first_name
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        row = on(public_id, me)
        if row is None or row.recipient_id != me.id or row.taken_down_at is not None:
            return _json_error("letter_gone", 404)
        who = site().session().get(Person, row.sender_id)
        if not pair_ok(me, who):
            return _json_error("not_friends", 403)
        original = read_payload(row.skribl_id, viewer_id=me.public_id)
        if original is None:
            return _json_error("letter_gone", 404)
        why = _refuse_media(original)
        if why:
            return _json_error("letter_unsupported", 400, why=why)
        resp = jsonify({"payload": original, "first": first_name(who.display_name), "own": False,
                        "to": who.handle})
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    def _acted(public_id):
        """The letter a POST acts on, for `me`: (me, row) or a refusal."""
        if not origin_ok() or not token_ok():
            return None, None, _json_error("stale", 403)
        me = current_person()
        if me is None:
            return None, None, _json_error("signed_out", 401)
        if over("letter-act", "person|" + me.public_id):
            return None, None, _json_error("limited", 429)
        row = on(public_id, me)
        if row is None:
            return None, None, _json_error("letter_gone", 404)
        return me, row, None

    @bp.post("/letters/<public_id>/open")
    @_rests(json_answer=True)
    def letter_open(public_id):
        """The recipient's page started playing it: opened, once. Nothing
        else says so (no "seen")."""
        me, row, refusal = _acted(public_id)
        if refusal is not None:
            return refusal
        if row.recipient_id == me.id and row.opened_at is None:
            # Opened in one statement, only if it still is unopened: a take
            # back that got there first leaves nothing to open, said as gone
            # (it was a write to a row taken back, which read as the site
            # resting), and a take back after waits for this one (_locked).
            sess = site().session()
            done = sess.execute(sa.update(Letter).where(Letter.id == row.id, Letter.opened_at.is_(None))
                                .values(opened_at=utcnow()).execution_options(synchronize_session=False))
            if done.rowcount == 0 and sess.execute(sa.select(Letter.id).where(Letter.id == row.id)).first() is None:
                return _json_error("letter_gone", 404)
        return jsonify({"ok": True})

    @bp.post("/letters/<public_id>/take-back")
    @_rests(json_answer=True)
    def letter_take_back(public_id):
        """Its sender takes it back, until it is opened: the letter and its
        drawing go. Opened already: "letter_opened", and it stays."""
        me, row, refusal = _acted(public_id)
        if refusal is not None:
            return refusal
        if row.sender_id != me.id:
            return _json_error("letter_gone", 404)
        row = _locked(row)
        if row is None:
            return _json_error("letter_gone", 404)
        if row.opened_at is not None:
            return _json_error("letter_opened", 409)
        _drop(row)
        return jsonify({"ok": True})

    @bp.post("/letters/<public_id>/delete")
    @_rests(json_answer=True)
    def letter_delete(public_id):
        """Gone from your side; once both have deleted it, it goes."""
        me, row, refusal = _acted(public_id)
        if refusal is not None:
            return refusal
        now = utcnow()
        mine = row.sender_id == me.id
        row = _locked(row)
        if row is None:              # taken back meanwhile: gone from your side too
            return jsonify({"ok": True})
        if mine:
            row.sender_deleted_at = now
        else:
            row.recipient_deleted_at = now
        if row.sender_deleted_at is not None and row.recipient_deleted_at is not None:
            _drop(row)
        site().session().flush()
        return jsonify({"ok": True})

    @bp.get("/letters")
    @_rests()
    def letters_page():
        """LETTERS: Activity's own rows, a new one sealed (the mock's choice 3
        and 4). Yours alone: nobody signed in goes to sign in."""
        from .accounts import _page
        from .security import csrf_token
        me = current_person()
        if me is None:
            return redirect(url_for("social.signin", next=url_for("social.letters_page")), 303)
        got, nxt = rows(me, skribl_blueprint)
        return _page("letters.html", here="letters", rows=got, next=nxt, can_write=bool(friends(me)),
                     token=csrf_token())

    @bp.get("/letters/more")
    @_rests(json_answer=True)
    def letters_more():
        """LOAD MORE, ON LETTERS: the rows after `before` ({html, next}), as
        Home's Load more answers (posts.feed_more)."""
        from flask import render_template
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        got = rows(me, skribl_blueprint, request.args.get("before") or None)
        if got is None:
            return _json_error("bad", 400)
        return jsonify({"html": render_template("social/_letter_rows.html", rows=got[0]), "next": got[1]})

    @bp.get("/letters/write")
    @_rests()
    def letters_write():
        """WRITE, FROM LETTERS: the people you may write to, a row each; a tap
        opens the Pad, to them."""
        from .accounts import _page
        from .security import csrf_token
        me = current_person()
        if me is None:
            return redirect(url_for("social.signin", next=url_for("social.letters_write")), 303)
        return _page("letters_write.html", here="letters", people=friends(me), token=csrf_token())

    @bp.get("/letters/@<handle>")
    @_rests()
    def letters_with(handle):
        """THE TWO OF YOU (the mock's choice 4 and 5): every sheet between you,
        newest first; a new one draws itself the first time (opened by the
        page's POST as it starts), then rests, Watch again any time. Write back
        and New letter where you may write; each sheet's ⋯ has Report, Block,
        and Take back or Delete. Nobody else's: anybody else, a block, or
        nobody by that name is the kind page for a wrong address."""
        from flask import abort
        from .accounts import _page
        from .safety import _person_by_handle, between
        from .security import csrf_token
        me = current_person()
        if me is None:
            return redirect(url_for("social.signin", next=url_for("social.letters_with", handle=handle)), 303)
        who = _person_by_handle(handle)
        if who is None or who.id == me.id or between(me, who) or (who.taken_down_at is not None):
            abort(404)
        got, nxt = sheets(me, who, skribl_blueprint)
        # BESIDE THE LIST, ON A DESK 1200px WIDE AND UP (W9, the owner's "Yes",
        # Dec 18): the list's head here; its rows asked by letters.js where it
        # shows, so this page's own read stays the two of you's.
        return _page("letters_with.html", here="letters", who=who, sheets=got, next=nxt, may=pair_ok(me, who),
                     can_write=bool(friends(me)), token=csrf_token())

    @bp.get("/letters/@<handle>/more")
    @_rests(json_answer=True)
    def letters_with_more(handle):
        """LOAD MORE, ON THE TWO OF YOU: the sheets after `before` ({html,
        next}); nobody else's, as the page itself."""
        from flask import render_template
        from .safety import _person_by_handle, between
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        who = _person_by_handle(handle)
        if who is None or who.id == me.id or between(me, who) or (who.taken_down_at is not None):
            return _json_error("gone", 404)
        got = sheets(me, who, skribl_blueprint, request.args.get("before") or None)
        if got is None:
            return _json_error("bad", 400)
        html = render_template("social/_letter_sheets.html", sheets=got[0], who=who, me=me, may=pair_ok(me, who),
                               acts=False, skribl_bp=skribl_blueprint)
        return jsonify({"html": html, "next": got[1]})

    return bp
