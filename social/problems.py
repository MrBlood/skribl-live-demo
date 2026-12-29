"""REPORT A PROBLEM, AND IT ARRIVES (the owner, Dec 29: "When I hit report a
problem, then copy info, where do I report the problem?", and of what they had
met, "Just that dead end"). It copied what the page says of itself and said to
send it, and never where: there was nowhere.

    GET  /problems         a page to say it on, for anywhere that is not the
                           Pad (?from=<the page they were on>); Settings links
                           to it, the page somebody joins on, and the menu of
                           Skribl's own pages (a drawing's link)
    POST /problems         {words, details, place}: told. The Pad's and Flip's
                           sheet sends here (skribl's set_problem_url), so
                           nobody leaves a drawing to say that something is
                           wrong with it
    POST /reports/problem  an admin marks one done (a form)

WHAT GOES IS WHAT IS SHOWN: their words, and what the page says of itself (the
browser, the screen, how much is on the canvas, its last errors), each to be
read whole before it is sent. Never a drawing, its title or its sound, which
the sheet's own script leaves out (skribl/static/lib/report.js).

SIGNED OUT TOO, since not getting in is a problem to have: with no name, so
nobody can be answered, and the page says so. A few a day each (LIMITS).

NO TOKEN IS ASKED FOR, and the Origin is: what it writes is a line in a queue
that only admins read, and a page a phone has kept for no signal has an old
token, on the one day somebody needs this most.

WHERE IT LANDS: the admins' Reports page (reports.py), with who told it, so
they can be written to (a letter), and Mark it done. Running Blooby counts it
with what needs somebody. Done, it is kept a month, then taken away (sweep).
"""
import unicodedata
from datetime import timedelta

import sqlalchemy as sa
from flask import jsonify, redirect, request, url_for

from .accounts import _json_error, _page, _rests
from .models import Person, Problem, new_public_id, utcnow
from .security import client_subject, csrf_token, current_person, origin_ok, over, site, token_ok

#: The most somebody types, and the most a page says of itself: a dozen lines,
#: its five last errors, and what the keyboard did to Text.
WORDS_MAX, DETAILS_MAX = 1000, 6000

#: Where they were, as the admins read it.
PLACES = {"pad": "in the Pad", "flip": "in Flip", "site": "on the site"}

#: How long one that is done is kept.
KEPT = timedelta(days=30)


def _plain(text, most):
    """Text as somebody typed it or a page said it: lines kept, whatever nobody can see taken out, cut to `most`."""
    if not isinstance(text, str):
        return ""
    kept = "".join(c for c in text.replace("\r\n", "\n") if c in "\n\t" or unicodedata.category(c)[0] != "C" or c == "\u200d")
    return kept.strip()[:most]


def tell(me, body):
    """One told: the row, or why not."""
    words = _plain(body.get("words"), WORDS_MAX + 1)
    if not words:
        return None, "nothing"
    if len(words) > WORDS_MAX:
        return None, "long"
    place = body.get("place")
    row = Problem(public_id=new_public_id(), person_id=me.id if me is not None else None,
                  place=place if place in PLACES else "site", words=words, details=_plain(body.get("details"), DETAILS_MAX))
    site().session().add(row)
    return row, None


def open_ones():
    """The ones still open, newest first: [(the row, who told it or None)]."""
    return [tuple(r) for r in site().session().execute(
        sa.select(Problem, Person).outerjoin(Person, Person.id == Problem.person_id)
        .where(Problem.done_at.is_(None)).order_by(Problem.created_at.desc(), Problem.id.desc()).limit(200)).all()]


def count():
    """How many are open."""
    return site().session().execute(sa.select(sa.func.count()).select_from(Problem).where(Problem.done_at.is_(None))).scalar_one()


def done(public_id, me):
    """Marked done by an admin. False where there is no such one open."""
    now = utcnow()
    got = site().session().execute(sa.update(Problem).where(Problem.public_id == str(public_id or ""), Problem.done_at.is_(None))
                                   .values(done_at=now, done_by_id=me.id))
    # (And what was done a month ago goes: it is read by nobody.)
    site().session().execute(sa.delete(Problem).where(Problem.done_at < now - KEPT))
    return bool(got.rowcount)


def register(bp, skribl_blueprint="skribl"):
    """Add Report a problem to the site's blueprint."""

    @bp.get("/problems")
    @_rests()
    def problems():
        """Say what went wrong, from a page that has no sheet for it."""
        came = request.args.get("from") or ""
        return _page("problem.html", here="problem", me=current_person(), sent=request.args.get("sent") == "1",
                     came=came if came.startswith("/") and not came.startswith("//") and len(came) <= 200 else "")

    @bp.post("/problems")
    @_rests(json_answer=True)
    def problem_new():
        """Told: {words, details, place}. (A form where the page's own
        script did not come: its words alone, and back to the page.)"""
        form = not request.is_json
        back = lambda **q: redirect(url_for("social.problems", **q), 303)  # noqa: E731
        if not origin_ok():
            return back() if form else _json_error("stale", 403)
        me = current_person()
        if over("problem", ("person|" + me.public_id) if me is not None else ("addr|" + client_subject())):
            return back() if form else _json_error("limited", 429)
        body = {"words": request.form.get("words")} if form else request.get_json(silent=True)
        row, why = tell(me, body) if isinstance(body, dict) else (None, "nothing")
        if row is None:
            return back() if form else _json_error(why, 400)
        return back(sent=1) if form else (jsonify({"ok": True, "named": me is not None}), 202)

    @bp.post("/reports/problem")
    @_rests()
    def problem_done():
        """An admin has seen to it."""
        from .reports import _admin
        me = _admin()
        if not origin_ok() or not token_ok():
            return _page("stale.html", 403, here="stale", hide_nav=True)
        return redirect(url_for("social.reports", note="done" if done(request.form.get("which"), me) else "gone"), 303)

    return bp
