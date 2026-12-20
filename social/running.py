"""RUNNING BLOOBY: the admins' one page (FUTURE.md 6ay, 19; the owner, Dec 20:
"should there be an admin dashboard for the sysops?", and "Yes, move on").

What needs you, how Blooby is, the room it has, totals only and the switches
in words. For the site's admin alone: anybody else gets the same 404 as a page
that is not there, as Reports and Invites do. It reads what is kept, and keeps
nothing new but how long pages take (PACE, below): nothing here watches any
one person.

MOCK, NOT MERGED: built to be shown, on the owner's yes to A; nothing of it
ships until the owner says yes to its mock.
"""
import os
import time
from datetime import datetime, timedelta, timezone

import sqlalchemy as sa
from flask import g, request

from .accounts import _page, _rests, way_back_asks
from .models import Invite, Person, Post, utcnow
from .reports import _admin, open_count
from .security import csrf_token, site

STARTED = time.time()   # this process's start: the version went live then


def _lock_on():
    """The site's lock, as app.py's _site_lock decides it."""
    return bool(os.environ.get("SKRIBL_SOCIAL_HOME_HOSTS", "").strip()) and \
        os.environ.get("BLOOBY_LOCK", "1").strip() != "0"


def _db_bytes(sess):
    """The database's size: PostgreSQL's own count, or the SQLite file's."""
    try:
        bind = sess.get_bind()
        if bind.dialect.name == "postgresql":
            return int(sess.execute(sa.text("select pg_database_size(current_database())")).scalar() or 0)
        path = bind.url.database
        return os.path.getsize(path) if path and os.path.exists(path) else None
    except Exception:   # noqa: BLE001 -- a size it cannot read is said as such
        return None


def register(bp):
    @bp.get("/running")
    @_rests()
    def running():
        """How Blooby is running, for its admin."""
        me = _admin()
        sess = site().session()
        week = utcnow() - timedelta(days=7)
        from skribl.core import SKRIBL_VERSION
        import social
        ready, why = social.ready()
        drawings = 0
        try:
            drawings = int(sess.execute(sa.text("select count(*) from skribl_posts")).scalar() or 0)
        except Exception:   # noqa: BLE001
            sess.rollback()
        stats = {
            "reports": open_count(),
            "asks": len(way_back_asks(sess)),
            "version": SKRIBL_VERSION,
            "since": datetime.fromtimestamp(STARTED, tz=timezone.utc),
            "tables_ok": ready, "tables_why": why,
            "db_bytes": _db_bytes(sess),
            "people": sess.execute(sa.select(sa.func.count()).select_from(Person)).scalar() or 0,
            "drawings": drawings,
            "posts_week": sess.execute(sa.select(sa.func.count()).select_from(Post)
                                       .where(Post.created_at >= week)).scalar() or 0,
            "invites_made": sess.execute(sa.select(sa.func.count()).select_from(Invite)
                                         .where(Invite.kind == "join")).scalar() or 0,
            "invites_used": sess.execute(sa.select(sa.func.count()).select_from(Invite)
                                         .where(Invite.kind == "join", Invite.used_at.isnot(None))).scalar() or 0,
            "lock": _lock_on(),
            "two_hands": _two_hands(),
        }
        return _page("running.html", here="running", me=me, token=csrf_token(), s=stats,
                     mock_empty=request.args.get("mock") == "empty")

    return bp


def _two_hands():
    try:
        from .drawback import two_hands
        return bool(two_hands())
    except Exception:   # noqa: BLE001
        return False
