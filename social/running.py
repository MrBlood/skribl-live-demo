"""RUNNING BLOOBY: the admins' one page (FUTURE.md 6ay, 19; the owner, Dec 20:
"should there be an admin dashboard for the sysops?", then "All yes, build
Running Blooby" to its mock, https://claude.ai/artifact/RJ8Fg68PNtc9YREJJ18FTW).

What needs you, how Blooby is, the room it has, totals only and the switches
in words, in Settings' own rows. For the site's admin alone: anybody else gets
the same 404 as a page that is not there, as Reports and Invites do. Settings
gives it one panel, in the place of Reports' and Invites' (the mock's B): it
says what needs you, and its page holds both.

IT READS WHAT IS KEPT, and keeps two things more: how long each page took
the server (PACE, below) and how long a tap took a phone to show its page
(PHONE, below), each with nothing of who asked or from where. Nothing here
watches any one person.
"""
import os
import time
from collections import deque
from datetime import datetime, timedelta, timezone

import sqlalchemy as sa
from flask import g, jsonify, request

from .accounts import _json_error, _page, _rests, way_back_asks
from .models import Invite, Person, Post, utcnow
from .reports import _admin, open_count
from .security import csrf_token, current_person, origin_ok, site, token_ok

STARTED = time.time()   # this process's start: the version went live then

# PACE: HOW QUICKLY PAGES ANSWER (the mock's second answer, "yes, build the
# measuring": the owner's "It takes around 1 second no matter what button").
# Each page this process answers (a GET that answers a page of HTML) leaves
# when it was answered and how many milliseconds the server took, nothing
# else: no address, no person, no page's name. An hour is kept; the page
# reads the middle and the slowest. Each server process keeps its own, so on
# a host with several, the page says the one that answered it.
PACE = deque(maxlen=5000)
HOUR = 3600.0


def note_pace(ms, now=None):
    PACE.append((time.time() if now is None else now, float(ms)))


def pace(now=None):
    """(the middle, the slowest, how many) in seconds over the last hour, or None."""
    now = time.time() if now is None else now
    ms = sorted(m for t, m in list(PACE) if now - t <= HOUR)
    if not ms:
        return None
    return ms[len(ms) // 2] / 1000.0, ms[-1] / 1000.0, len(ms)


# THE PHONE'S OWN STOPWATCH (the owner's yes, in the three days' brief of Dec
# 22: "put the phone's own stopwatch beside it there (tap to painted, by page,
# totals only ...) and chase what the phone shows"). The server answers a
# page in under a tenth of a second (PACE) and a tap on the owner's phone
# still took "around 1 second no matter what button": the wait is on the way
# to the phone and on it, where only the phone can count. So a page that a
# finger's tap opened says, once it has been shown and the phone is idle
# (social.js, THE PHONE'S OWN STOPWATCH), how long that tap took, in three
# parts a person can chase:
#     lead    from the tap until the page was asked for (the page it left
#             gliding away first);
#     first   from the asking until the first of the page arrived (the trip
#             there and back, and the server's own share);
#     shown   from the asking until the page was painted (so the phone's own
#             work is shown - first).
# And what KIND of page it was (base.html's `here`: Home, a post), never
# which one. THE PAD AND FLIP ARE KINDS TOO, where they open over a page
# (social.js padOver): no page is opened, so the page that is left counts
# the tap, and `shown` is the moment the editor said it was ready, which
# is when a line can be drawn. Kept as PACE is: in this process, an hour, with nothing of who
# tapped or from where. A count is small, bounded and one of the kinds below,
# or it is not kept.
PHONE = deque(maxlen=5000)
#: The kinds Running Blooby names, in its own words (None: the full-screen
#: feed, whose name is the brand's to say). Any other kind is "other pages".
PAGES = {"home": "Home", "explore": "the Gallery", "post": "a post", "you": "a profile",
         "studio": "the Studio", "activity": "Activity", "watch": None, "letters": "Letters",
         "search": "Search", "settings": "Settings", "pad": "the Pad", "flip": "Flip"}
#: The kinds Running Blooby names in its row, at the most.
PAGES_SHOWN = 4
LEAD_MOST, SHOWN_MOST = 15000.0, 60000.0
#: No more counts than this in any minute, whoever sends them: a flood fills
#: nothing and writes nothing (the site's other limits are rows in a table;
#: a count a page view is not worth one).
PHONE_A_MINUTE = 600
_PHONE_TRIES = deque(maxlen=PHONE_A_MINUTE)


def note_phone(kind, lead, first, shown, now=None):
    """Keep one tap's count (milliseconds), or say False: not three numbers,
    out of their bounds, or the first byte after the paint."""
    now = time.time() if now is None else now
    try:
        lead, first, shown = float(lead), float(first), float(shown)
    except (TypeError, ValueError):
        return False
    if not all(v == v and v not in (float("inf"), float("-inf")) for v in (lead, first, shown)):
        return False
    if not (0 <= lead <= LEAD_MOST and 0 <= first <= shown and 0 < shown <= SHOWN_MOST):
        return False
    kind = kind if isinstance(kind, str) and kind in PAGES else "other"
    PHONE.append((now, kind, lead, first, shown))
    return True


def _mid(vals):
    vals = sorted(vals)
    return vals[len(vals) // 2]


def phone(now=None):
    """What phones said in the last hour, in seconds, or None: how many taps,
    the middle and the slowest from tap to painted, where the middle's time
    went (lead, trip, the phone's own), and the kinds of page tapped most,
    each with its own middle: four at the most, AND THE SLOWEST KIND ALWAYS
    AMONG THEM (the last of the four, where it would not have been): the
    row is there to be chased, and the Pad is tapped less than Home."""
    now = time.time() if now is None else now
    taps = [r for r in list(PHONE) if now - r[0] <= HOUR]
    if not taps:
        return None
    whole = [lead + shown for _, _, lead, _, shown in taps]
    by = {}
    for _, kind, lead, _, shown in taps:
        by.setdefault(kind, []).append(lead + shown)
    pages = sorted(by.items(), key=lambda kv: (-len(kv[1]), kv[0]))
    slowest = max(pages, key=lambda kv: (_mid(kv[1]), kv[0]))
    if slowest not in pages[:PAGES_SHOWN]:
        pages = pages[:PAGES_SHOWN - 1] + [slowest]
    pages = pages[:PAGES_SHOWN]
    return {"n": len(taps), "mid": _mid(whole) / 1000.0, "slow": max(whole) / 1000.0,
            "lead": _mid(r[2] for r in taps) / 1000.0, "trip": _mid(r[3] for r in taps) / 1000.0,
            "draw": _mid(r[4] - r[3] for r in taps) / 1000.0,
            "pages": [(kind, _mid(v) / 1000.0, len(v)) for kind, v in pages]}


def _lock_on():
    """The site's lock, as app.py's _site_lock decides it."""
    return bool(os.environ.get("SKRIBL_SOCIAL_HOME_HOSTS", "").strip()) and \
        os.environ.get("BLOOBY_LOCK", "1").strip() != "0"


def _two_hands():
    try:
        from .drawback import two_hands
        return bool(two_hands())
    except Exception:   # noqa: BLE001 -- a switch it cannot read is said as off
        return False


def _db_bytes(sess):
    """The database's size: PostgreSQL's own count, or the SQLite file's."""
    try:
        bind = sess.get_bind()
        if bind.dialect.name == "postgresql":
            return int(sess.execute(sa.text("select pg_database_size(current_database())")).scalar() or 0)
        path = bind.url.database
        return os.path.getsize(path) if path and os.path.exists(path) else None
    except Exception:   # noqa: BLE001 -- a size it cannot read is said as such
        sess.rollback()
        return None


#: WHAT TAKES UP THE ROOM, in the words of whoever runs the site (Jan 1; the owner, of a card that said only how much the database
#: holds: "How can I tell what takes up most of the room?"). Skribl says what its own things take (skribl.room_taken), and what is
#: left of the whole is people, their posts and what is said of them, and the database's own.
ROOM = {"drawings": "Other drawings and photos", "pictures": "Pictures for Home and the Gallery", "drafts": "Drafts in the Studio",
        "papers": "Wrapping papers", "bloobs": "Bloobs", "empty": "Empty, and kept for new drawings"}


#: Room that is worth giving back (skribl.give_room_back writes every drawing again): the songs left some hundreds of megabytes, a day's changes leave one or two.
SPARE = 20_000_000


def spare(taken):
    """How many bytes are nobody's any more and could go back to the disk (Skribl says which: none on SQLite, nor where the largest drawing
    takes more than all of it), where there are enough to be worth it: twenty megabytes, and a quarter of what the drawings themselves take
    (a table in use always has some); else 0."""
    of = {p["what"]: p for p in taken}
    give = of.get("empty", {}).get("to_give", 0)
    return give if give >= max(SPARE, of.get("drawings", {}).get("bytes", 0) // 4) else 0


def room(total, taken=None):
    """[(what, bytes, its share of the whole)], the most of it first and everything else last; [] where the database can't say. A
    part under a hundredth of it is in everything else: this answers what takes the most."""
    from skribl import room_taken   # a documented name (skribl.__all__)
    parts = [p for p in ((room_taken() if taken is None else taken) if total else []) if p["bytes"] * 100 >= total]
    words = dict(ROOM, music=next((f"{p['count']} {'drawing' if p['count'] == 1 else 'drawings'} with music" for p in parts if p["what"] == "music"), None))
    if not words["music"]:
        words["drawings"] = "Drawings and photos"
    out = [(words[p["what"]], p["bytes"], p["bytes"] / total) for p in parts if words.get(p["what"])]
    rest = total - sum(b for _w, b, _s in out) if out else 0
    return out + ([("Everything else", rest, rest / total)] if rest > 0 else [])


def _count(sess, q):
    return int(sess.execute(q).scalar() or 0)


def stats():
    """Everything the page says, read once per visit."""
    sess = site().session()
    week = utcnow() - timedelta(days=7)
    from skribl import SKRIBL_VERSION, room_taken, songs_inside   # documented names (skribl.__all__)
    import social
    ready, why = social.ready()
    # DRAWINGS POSTED, from the site's own posts (a post that carries one):
    # the site goes through Skribl's seams alone and never reads its rows
    # (verify_seam), and no seam counts them all.
    drawings = _count(sess, sa.select(sa.func.count()).select_from(Post).where(Post.skribl_id.isnot(None)))
    joins = sa.select(sa.func.count()).select_from(Invite).where(Invite.kind == "join")
    held = _db_bytes(sess)
    taken = room_taken() if held else []
    return {
        "reports": open_count(),
        "asks": len(way_back_asks(sess)),
        "version": SKRIBL_VERSION,
        "since": datetime.fromtimestamp(STARTED, tz=timezone.utc),
        "tables_ok": ready, "tables_why": why,
        "pace": pace(),
        "phone": phone(),
        "phone_names": PAGES,
        "db_bytes": held,
        "room": room(held or 0, taken),
        "songs": songs_inside(),
        "spare": spare(taken),
        "people": _count(sess, sa.select(sa.func.count()).select_from(Person)),
        "drawings": drawings,
        "posts_week": _count(sess, sa.select(sa.func.count()).select_from(Post).where(Post.created_at >= week)),
        "invites_made": _count(sess, joins),
        "invites_used": _count(sess, joins.where(Invite.used_at.isnot(None))),
        "lock": _lock_on(),
        "two_hands": _two_hands(),
    }


def register(bp):
    @bp.before_app_request
    def _pace_start():
        g.pace_t0 = time.perf_counter()

    @bp.after_app_request
    def _pace_end(resp):
        t0 = getattr(g, "pace_t0", None)
        if t0 is not None and request.method == "GET" and resp.mimetype == "text/html":
            note_pace((time.perf_counter() - t0) * 1000.0)
        return resp

    @bp.post("/pace")
    def pace_note():
        """A phone's count of one tap (social.js). It passes the site's guard
        as every change does (its Origin ours, this browser's token), is
        counted against a minute's room, and is kept only as a count."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        if (request.content_length or 0) > 512:
            return _json_error("bad", 400)
        now = time.time()
        if len(_PHONE_TRIES) == PHONE_A_MINUTE and now - _PHONE_TRIES[0] < 60.0:
            return _json_error("limited", 429)
        _PHONE_TRIES.append(now)
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not note_phone(body.get("page"), body.get("lead"), body.get("first"),
                                                         body.get("shown"), now):
            return _json_error("bad", 400)
        return "", 204

    @bp.get("/running")
    @_rests()
    def running():
        """How Blooby is running, for its admin."""
        me = _admin()
        return _page("running.html", here="running", me=me, token=csrf_token(), s=stats())

    @bp.post("/running/songs")
    @_rests(json_answer=True)
    def running_songs():
        """EACH SONG KEPT ONCE, for the drawings from before they were (the
        owner's "Yes", Jan 1; the Room card's own button, running.js): some of
        them, for a couple of seconds, from the one after `after`, and how many
        are left (skribl.put_songs_away), EACH KEPT BEFORE THE NEXT, so that nobody
        posting or changing a drawing meanwhile is made to wait for all of them. The
        page asks again until there is no more. THEN THE ROOM THEY LEFT IS GIVEN
        BACK, the same way ({"tidy": true, "before": ...}; skribl.give_room_back):
        a few drawings at a time, and nobody waits but whoever plays one in the
        moment it is written (and everybody for a tenth of a second, as what came free
        is cut off). "rests" in an answer: it has stopped for some minutes, so as
        not to fill the disk, and the page asks again until it goes on. The
        admin's alone, as the page is."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        if current_person() is None and g.get("social_unread"):      # (the database is away: whoever asks is not signed out for that, and the page says what is so)
            return _json_error("resting", 503)
        _admin()
        body = request.get_json(silent=True)
        whole = lambda v: isinstance(v, int) and not isinstance(v, bool) and 0 <= v < 2 ** 31      # noqa: E731
        if isinstance(body, dict) and body.get("tidy") is True:
            from skribl import give_room_back, room_taken   # documented names (skribl.__all__)
            before = body.get("before")
            if before is not None and not whole(before):
                return _json_error("bad", 400)
            if before is None and not spare(room_taken()):      # (pressed in two tabs, or given back meanwhile)
                return jsonify(ok=True, written=0, before=0, left=0, more=False, waits=False, rests=False, still=0)
            got = give_room_back(before=before, commit=site().session().commit)
            return jsonify(dict(got, ok=True, still=0 if got["more"] else spare(room_taken())))      # (`still`: what there is yet to give, once it is done)
        after = body.get("after") if isinstance(body, dict) else 0
        if not whole(after):
            return _json_error("bad", 400)
        from skribl import put_songs_away   # a documented name (skribl.__all__)
        return jsonify(dict(put_songs_away(after=after, commit=site().session().commit), ok=True))

    return bp
