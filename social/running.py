"""RUNNING BLOOBY: the admins' one page (FUTURE.md 6ay, 19; the owner, Dec 20:
"should there be an admin dashboard for the sysops?", then "All yes, build
Running Blooby" to its mock, https://claude.ai/artifact/RJ8Fg68PNtc9YREJJ18FTW).

What needs you, how Blooby is, the room it has, totals only and the switches
in words, in Settings' own rows. For the site's admin alone: anybody else gets
the same 404 as a page that is not there, as Reports and Invites do. Settings
gives it one panel, in the place of Reports' and Invites' (the mock's B): it
says what needs you, and its page holds both.

IT READS WHAT IS KEPT, and keeps one thing more: how long each page took
(PACE, below), with nothing of who asked or from where. Nothing here watches
any one person.
"""
import os
import time
from collections import deque
from datetime import datetime, timedelta, timezone

import sqlalchemy as sa
from flask import g, request

from .accounts import _page, _rests, way_back_asks
from .models import Invite, Person, Post, utcnow
from .reports import _admin, open_count
from .security import csrf_token, site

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


def _count(sess, q):
    return int(sess.execute(q).scalar() or 0)


def stats():
    """Everything the page says, read once per visit."""
    sess = site().session()
    week = utcnow() - timedelta(days=7)
    from skribl import SKRIBL_VERSION   # a documented name (skribl.__all__)
    import social
    ready, why = social.ready()
    # DRAWINGS POSTED, from the site's own posts (a post that carries one):
    # the site goes through Skribl's seams alone and never reads its rows
    # (verify_seam), and no seam counts them all.
    drawings = _count(sess, sa.select(sa.func.count()).select_from(Post).where(Post.skribl_id.isnot(None)))
    joins = sa.select(sa.func.count()).select_from(Invite).where(Invite.kind == "join")
    return {
        "reports": open_count(),
        "asks": len(way_back_asks(sess)),
        "version": SKRIBL_VERSION,
        "since": datetime.fromtimestamp(STARTED, tz=timezone.utc),
        "tables_ok": ready, "tables_why": why,
        "pace": pace(),
        "db_bytes": _db_bytes(sess),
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

    @bp.get("/running")
    @_rests()
    def running():
        """How Blooby is running, for its admin."""
        me = _admin()
        return _page("running.html", here="running", me=me, token=csrf_token(), s=stats())

    return bp
