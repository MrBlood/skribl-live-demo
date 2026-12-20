"""Your signed-in devices (N7: the owner's "Yes to all", Dec 20, to its mock,
https://claude.ai/artifact/3QdJJzaW5XG8qm8mGbiGAJ; FUTURE.md 6ay, 20).

    /signins/<id>/out   POST (a form, accounts.py beside Sign out): sign one
                        of your devices out; back to Settings with a note

ONE ROW A SIGN-IN (models.SignIn, social_signins), found by its mark: a keyed
hash of the sign-in cookie's random part (security.sign_mark), the one the
device's nudges carry. Every request a signed-in cookie makes reads it with
the person's own row, in one read (security.current_person):

  * an ENDED row is a sign-in signed out, here or from another device: the
    cookie is nobody's, and so is any copy of it;
  * NO ROW is a sign-in from before the list (or one whose row was lost): it
    is given one (keep_up), its day from the cookie's own signed time, which
    is the sign-in's (a sign-in's cookie is signed once, as it signs in);
  * a row last seen on an earlier day is moved on to today (keep_up).

Both writes are a request's first, ON A CONNECTION OF THEIR OWN that commits
at once, as the limits' are (security.over), and only while the request's
own session has not begun: on SQLite a write of the request's own would hold
the file to its end, and a limit writing later in the same request would
wait on it. A request that has begun leaves them to the next one (a day is
all a row keeps, and the next page is soon).

SETTINGS' SIGNING OUT LISTS THEM (the mock's A, its four answers yes): each
phone and computer you're signed in on, in Your passkeys' own rows, this one
first with no button of its own (the big one under the list says "Sign out
of this phone"), every other with a small Sign out that asks once. Named from
what the browser says of itself (describe: "iPhone · Safari"), no Rename;
two days each (signed in, last here), each in that device's own time where
its page said its offset as it signed in (the offset rides in its cookie,
never in a row); no place, no internet address, no time of day; and no note
in Activity when a new one signs in (later, for when strangers can join).

SIGNING OUT: here ends this row (end_here), so a copy of the cookie is
nobody's too; one device from another ends its row and takes its nudges
(accounts.signin_out); everywhere deletes a person's rows, their generation
moving on (end_all); deleting an account deletes them (drop_person_signins).
A row is listed for 30 days from the day it signed in, as its cookie lasts
(security.SIGNED_IN_FOR), and swept two days after (sweep), an ended one
too: by then no cookie of it can be read.
"""
from collections import namedtuple
from datetime import timedelta

import sqlalchemy as sa
import sqlalchemy.orm  # noqa: F401  (sa.orm.scoped_session)
from flask import request

from .models import PushSubscription, SignIn, as_utc, new_public_id, utcnow
from .security import SIGNED_IN_FOR, read_cookie, sign_mark, site, this_signin

#: This request's sign-in: its row's id and public id (None while its row is
#: still to be made), its kind, its mark, its offset from UTC (or None).
Here = namedtuple("Here", "id public_id kind mark zone")

KINDS = ("phone", "tablet", "computer")
#: How many days a sign-in is listed: as long as its cookie lasts.
LISTED_DAYS = SIGNED_IN_FOR // 86400
#: ...and swept this many days after that, when no cookie of it can be read.
SWEPT_AFTER = LISTED_DAYS + 2
HOME_SCREEN = "Home Screen app"

#: A browser's name from what it says of itself, first match wins: an app's
#: own browser before the browsers its words borrow (the Google app says
#: Safari too), Edge, Opera and Samsung's before Chrome, whose words they
#: carry, and everything before Safari, whose words nearly all carry.
BROWSERS = (
    (("Instagram",), "Instagram"),
    (("FBAN/", "FBAV/"), "Facebook"),
    (("GSA/",), "Google app"),
    (("EdgiOS/", "EdgA/", "Edg/"), "Edge"),
    (("OPiOS/", "OPR/"), "Opera"),
    (("SamsungBrowser/",), "Samsung Internet"),
    (("FxiOS/", "Firefox/"), "Firefox"),
    (("CriOS/", "Chrome/"), "Chrome"),
    (("Safari/",), "Safari"),
)


def describe(user_agent, here=None):
    """(kind, device, browser) for a sign-in: "phone", "iPhone", "Safari".
    Device or browser None when the browser's words do not say. `here` is
    what its page said as it signed in (passkey.js): an iPad that calls
    itself a Mac (Safari on an iPad asks for desk pages) says ipad, a Home
    Screen app says app. Without it (a sign-in from before the list), an
    iPhone's or iPad's page that names no browser at all is taken for the
    Home Screen app, whose pages name none."""
    ua = (user_agent or "")[:512]
    hint = here if isinstance(here, dict) else {}
    if "iPhone" in ua or "iPod" in ua:
        kind, device = "phone", "iPhone"
    elif "iPad" in ua or (hint.get("ipad") is True and "Macintosh" in ua):
        kind, device = "tablet", "iPad"
    elif "Android" in ua:
        kind, device = ("phone", "Android phone") if "Mobile" in ua else ("tablet", "Android tablet")
    elif "CrOS" in ua:
        kind, device = "computer", "Chromebook"
    elif "Windows" in ua:
        kind, device = "computer", "Windows computer"
    elif "Macintosh" in ua or "Mac OS X" in ua:
        kind, device = "computer", "Mac"
    elif "Linux" in ua:
        kind, device = "computer", "Linux computer"
    else:
        kind, device = "computer", None
    browser = None
    if hint.get("app") is True and kind != "computer":
        browser = HOME_SCREEN
    else:
        for needles, name in BROWSERS:
            if any(n in ua for n in needles):
                browser = name
                break
        else:
            if device in ("iPhone", "iPad") and "AppleWebKit" in ua and not hint:
                browser = HOME_SCREEN
    return kind, device, browser


def name_of(device, browser):
    """What a row is called: "iPhone · Safari"; "Windows computer" alone
    when its browser did not say; "Phone or computer" when nothing did."""
    return " · ".join(p for p in (device or "Phone or computer", browser) if p)


def the_device(device):
    """A device in a sentence: "the iPhone", or "that phone or computer"."""
    return ("the " + device) if device else "that phone or computer"


def day_in(when, zone):
    """The day `when` falls on where the device is (its offset from UTC, as
    getTimezoneOffset says it), or in UTC where it did not say."""
    when = as_utc(when)
    return (when - timedelta(minutes=zone)).date() if zone is not None else when.date()


def said_day(day, today):
    """A day as the list says it: today, yesterday, Dec 9 (Dec 9, 2025 in
    another year). A device's day ahead of the reader's (a device further
    east) is today."""
    if day >= today:
        return "today"
    if day == today - timedelta(days=1):
        return "yesterday"
    words = f"{day:%b} {day.day}"
    return words if day.year == today.year else f"{words}, {day.year}"


def _aside(write):
    """`write(conn)` on a connection of its own, committed at once, while the
    request's own session has not begun; else nothing (see the module's
    note). Its answer, or None: not now, or a row made at the same instant
    by another request of the same browser, or a database that could not."""
    s = site()
    sess = s.session()
    real = sess() if isinstance(sess, sa.orm.scoped_session) else sess
    if real.in_transaction():
        return None
    try:
        with s.engine().begin() as conn:
            return write(conn)
    except sa.exc.IntegrityError:
        return None
    except sa.exc.SQLAlchemyError:
        s.say_once("signins", "the site could not keep a sign-in's row (social_signins) up to date; "
                              "the person stays signed in, and it is tried again on their next page")
        return None


def begin(person_id, mark, here, zone):
    """A new sign-in's row, through the request's own session (the sign-in
    and its row are kept or lost together). Sweeps the long-dead first."""
    kind, device, browser = describe(request.user_agent.string, here)
    day = day_in(utcnow(), zone)
    sess = site().session()
    sweep(sess)
    row = SignIn(public_id=new_public_id(), person_id=person_id, mark=mark, kind=kind, device=device,
                 browser=browser, signed_in_on=day, seen_on=day, ended=False)
    sess.add(row)
    sess.flush()
    return Here(row.id, row.public_id, kind, mark, zone)


def keep_up(row, mark, zone, signed_at):
    """A signed-in request's sign-in (`row`: the person's row and its
    sign-in's, security.read_person_row), as Here: given a row if it has
    none, moved on to today if it was last seen on an earlier day."""
    t = SignIn.__table__
    today = day_in(utcnow(), zone)
    if row.si_id is None:
        kind, device, browser = describe(request.user_agent.string)
        pid = new_public_id()
        day = min(day_in(signed_at, zone), today) if signed_at is not None else today
        made = _aside(lambda conn: conn.execute(t.insert().values(
            public_id=pid, person_id=row.id, mark=mark, kind=kind, device=device, browser=browser,
            signed_in_on=day, seen_on=today, ended=False)).inserted_primary_key[0])
        return Here(made, pid if made is not None else None, kind, mark, zone)
    if row.si_seen_on is None or row.si_seen_on < today:
        _aside(lambda conn: conn.execute(t.update().where(t.c.id == row.si_id, t.c.seen_on < today)
                                         .values(seen_on=today)))
    return Here(row.si_id, row.si_public_id, row.si_kind if row.si_kind in KINDS else "computer", mark, zone)


def sweep(sess):
    """Rows whose cookie can no longer be read by anybody (signed in more
    than SWEPT_AFTER days ago), ended or not: a bounded batch, anybody's."""
    t = SignIn.__table__
    gone = sa.select(t.c.id).where(t.c.signed_in_on < utcnow().date() - timedelta(days=SWEPT_AFTER)).limit(500)
    sess.execute(t.delete().where(t.c.id.in_(gone.scalar_subquery())))


def listed(person):
    """Settings' rows: the person's sign-ins still signed in, this one first,
    then the most lately used. Each a dict: public_id, kind, name,
    the_device, browser, here, meta (the line under its name)."""
    here = this_signin()
    zone = here.zone if here is not None else None
    today = day_in(utcnow(), zone)
    rows = site().session().execute(
        sa.select(SignIn).where(SignIn.person_id == person.id, sa.not_(SignIn.ended),
                                SignIn.signed_in_on >= today - timedelta(days=LISTED_DAYS))
        .order_by(SignIn.seen_on.desc(), SignIn.signed_in_on.desc(), SignIn.id.desc())).scalars().all()
    out = []
    for r in rows:
        mine = here is not None and r.mark == here.mark
        kind = r.kind if r.kind in KINDS else "computer"
        signed = said_day(r.signed_in_on, today)
        if mine:
            meta = f"This {kind} · signed in {signed}"
        else:
            meta = f"Signed in {signed}"
            if r.seen_on > r.signed_in_on:
                meta += f" · last here {said_day(r.seen_on, today)}"
        out.append({"public_id": r.public_id, "kind": kind, "name": name_of(r.device, r.browser),
                    "the_device": the_device(r.device), "browser": r.browser, "here": mine, "meta": meta})
    out.sort(key=lambda d: not d["here"])
    return out


def here_kind():
    """What this device is, for "Sign out of this phone": its row's kind, or
    the browser's words where its row is still to be made."""
    here = this_signin()
    if here is not None and here.kind in KINDS:
        return here.kind
    return describe(request.user_agent.string)[0]


def end_here(person_id):
    """Signing out here: this sign-in's row ended, so a copy of its cookie
    is nobody's either. One from before the list with no row yet gets an
    ended one."""
    sid = (read_cookie() or {}).get("s")
    if not isinstance(sid, str):
        return
    mark = sign_mark(sid)
    sess = site().session()
    done = sess.execute(sa.update(SignIn).where(SignIn.person_id == person_id, SignIn.mark == mark)
                        .values(ended=True).execution_options(synchronize_session=False))
    if not done.rowcount:
        kind, device, browser = describe(request.user_agent.string)
        today = utcnow().date()
        try:
            with sess.begin_nested():
                sess.add(SignIn(public_id=new_public_id(), person_id=person_id, mark=mark, kind=kind,
                                device=device, browser=browser, signed_in_on=today, seen_on=today, ended=True))
                sess.flush()
        except sa.exc.IntegrityError:
            # Made at the same instant by another page of this browser's.
            sess.execute(sa.update(SignIn).where(SignIn.person_id == person_id, SignIn.mark == mark)
                         .values(ended=True).execution_options(synchronize_session=False))


def end_one(person_id, public_id):
    """One of the person's other devices signed out: its row ended, its
    nudges gone (they carry its mark). Nothing when it is not theirs, or
    already ended. Its row, or None."""
    sess = site().session()
    row = sess.execute(sa.select(SignIn).where(SignIn.public_id == str(public_id)[:24],
                                               SignIn.person_id == person_id)).scalar_one_or_none()
    if row is None:
        return None
    if not row.ended:
        row.ended = True
        sess.execute(sa.delete(PushSubscription).where(PushSubscription.person_id == person_id,
                                                       PushSubscription.browser == row.mark)
                     .execution_options(synchronize_session=False))
        sess.flush()
    return row


def end_all(person_id):
    """Sign out everywhere: every row of the person's goes (their generation
    moves on in the same request, so every cookie is nobody's anyway)."""
    drop_person_signins(person_id)


def drop_person_signins(person_id, sess=None):
    """A person's sign-ins (end_all; accounts.delete_person)."""
    (sess or site().session()).execute(sa.delete(SignIn).where(SignIn.person_id == person_id)
                                       .execution_options(synchronize_session=False))
