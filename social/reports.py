"""Your Reports (phase 1, piece 5; the owner's "all yes" on the Safety mock,
Nov 12): what people reported, for the site's admins, and their two answers.

    /reports             the open reports, a card per thing reported: a
                         child's safety first, blurred until opened; then the
                         newest. Admins only: anybody else gets the same 404
                         as a page that is not there (Invites' rule).
    /reports/down        Take it down: hidden for everybody at once, a copy
                         kept, its reports closed (a form).
    /reports/keep        Keep it: its reports closed, nothing hidden (a form).
    /reports/unsign      Take their signature off: the name of whoever a card is
                         about, as they signed it, and nothing else (a form).
    /reports/problem     Mark it done: a problem somebody told us about
                         (problems.py), which has its card here too (a form).

ONE QUEUE FROM TWO. The site's own reports (social_reports: somebody, a post,
a drawing shown outside a post, a comment) and Skribl's (what people reported on
Skribl's own pages: its Gallery's tiles, a drawing's link page),
read through Skribl's documented seams (list_reports, close_reports,
set_post_visibility: docs/INTEGRATION.md, "Your own reports page"). A post's
drawing reported on a Gallery tile of Skribl's is the post's card; anything else Skribl's
queue holds is a drawing's.

TAKING IT DOWN keeps everything. A person: their profile is nobody's to
everybody else, and all they made is hidden (they can still sign in, see
their own with the note, and delete their account). A post: hidden from
everybody but its author, its skribl withheld in Skribl. A drawing: withheld
in Skribl, its page and its comments with it. A comment (phase 2): hidden
from everybody but its author, and neither shown nor counted under its post
or its drawing. Its maker sees "Taken down: it
broke the rules" on it. Nothing is deleted, and every report on it is
closed, saying who answered and when.

A NAME THEY SIGNED (signature.py) is somebody's own lines, and stands on every
drawing of theirs that has words, so a card says it as it stands, with a way to
take it off alone: they are written in the Skribl hand again, a copy is kept,
and the card stays, its own question still to be answered.

A CHILD'S SAFETY: its card says what the law may ask (in the US, reporting
to NCMEC) and that the owner's lawyer sets that up; taking it down keeps the
copy the law may ask to be kept.
"""
import sqlalchemy as sa
from flask import abort, g, redirect, request, url_for

from . import blink
from .accounts import _page, _rests, profile_url
from .models import PERSON_PREFIX, Comment, Person, Post, Report, utcnow
from .safety import REASONS
from .security import csrf_token, current_person, origin_ok, site, token_ok

#: Each reason's words, whatever kind it was given for.
WORDS = {k: w for kind in REASONS.values() for k, w in kind}
WORDS.setdefault("other", "Something else")

#: The notes the page says once, on the way back (?note=).
NOTES = ("down", "kept", "gone", "unsigned", "unblinked", "done")


def _admin():
    """The signed-in admin, or the same 404 a missing page gives."""
    me = current_person()
    if me is None or not me.is_admin:
        g.social_hidden = True
        abort(404)
    return me


def open_count():
    """How many things wait in the queue, the site's and Skribl's, and the
    problems somebody has told us about (problems.py)."""
    from .problems import count
    try:
        return len(queue()) + count()
    except sa.exc.SQLAlchemyError:
        return 0


def queue():
    """The open reports, a card each: a child's safety first, then newest.
    Each card: kind, target, who (the person it is about, or None), what
    (the post or drawing, or None), reasons [(words, count)], count, notes
    [(who wrote it or None, the note)], reporters (names, or "somebody signed
    out" / "somebody through Skribl's own report"), child, latest; and of a post
    or a drawing, bloob: what the back of its paper says, or None (_bloob), and
    told: what its maker says it shows, for somebody who can't see it, or None."""
    from skribl import describe_posts, list_reports, read_bloob
    sess = site().session()
    cards = {}

    def card(kind, target):
        return cards.setdefault((kind, target), {"kind": kind, "target": target, "reasons": {}, "count": 0,
                                                 "notes": [], "reporters": [], "child": False, "latest": None})

    rows = sess.execute(sa.select(Report, Person).outerjoin(Person, Person.id == Report.reporter_id)
                        .where(Report.state == "open")
                        .order_by(Report.created_at.desc(), Report.id.desc())).all()
    for r, by in rows:
        c = card(r.kind, r.target)
        c["reasons"][r.reason] = c["reasons"].get(r.reason, 0) + 1
        c["count"] += 1
        name = by.display_name if by is not None else None
        c["reporters"].append(name or "somebody signed out")
        if r.note:
            c["notes"].append((name, r.note))
        c["child"] = c["child"] or r.reason == "child_safety"
        when = r.created_at
        c["latest"] = when if c["latest"] is None or when > c["latest"] else c["latest"]
    for grp in list_reports(limit=500):
        post = sess.execute(sa.select(Post).where(Post.skribl_id == grp["id"])).scalar_one_or_none()
        # A drawing answer reported on Skribl's own link page is its comment's.
        said_on = None if post is not None else sess.execute(
            sa.select(Comment).where(Comment.skribl_id == grp["id"])).scalar_one_or_none()
        c = (card("post", post.public_id) if post is not None else
             card("comment", said_on.public_id) if said_on is not None else card("drawing", grp["id"]))
        for reason, n in grp["reasons"].items():
            c["reasons"][reason] = c["reasons"].get(reason, 0) + n
        c["count"] += grp["count"]
        c["reporters"] += ["somebody through Skribl's own report"] * grp["count"]
        c["notes"] += [(None, n) for n in grp["notes"]]
        c["child"] = c["child"] or grp["child_safety"]
        from datetime import datetime
        when = datetime.fromisoformat(grp["latest"])
        if c["latest"] is not None and c["latest"].tzinfo is None:
            when = when.replace(tzinfo=None)
        c["latest"] = when if c["latest"] is None or when > c["latest"] else c["latest"]

    # What each card is about, as the admin will see it.
    out = []
    skribls = [c["target"] for c in cards.values() if c["kind"] == "drawing"]
    posts = {p.public_id: (p, who) for p, who in sess.execute(
        sa.select(Post, Person).join(Person, Person.id == Post.person_id)
        .where(Post.public_id.in_([c["target"] for c in cards.values() if c["kind"] == "post"]))).all()}
    skribls += [p.skribl_id for p, _ in posts.values() if p.skribl_id]
    said = {cm.public_id: (cm, who, post) for cm, who, post in sess.execute(
        sa.select(Comment, Person, Post).join(Person, Person.id == Comment.person_id)
        .outerjoin(Post, Post.id == Comment.post_id)
        .where(Comment.public_id.in_([c["target"] for c in cards.values() if c["kind"] == "comment"]))).all()}
    # WHERE A COMMENT SHOWS (the comment thread): a comment on its post's or
    # its drawing's page, a reply on the page of what it answers.
    from .comments import landing
    lands = landing([(cm, post.public_id if post is not None else None) for cm, _, post in said.values()])
    seen = describe_posts(skribls) if skribls else {}
    from .models import Letter
    letters = {r.public_id: r for r in sess.execute(sa.select(Letter).where(Letter.public_id.in_(
        [c["target"] for c in cards.values() if c["kind"] == "letter"]))).scalars()}
    people = {p.public_id: p for p in sess.execute(sa.select(Person).where(Person.public_id.in_(
        [c["target"] for c in cards.values() if c["kind"] == "person"]
        + [str((seen.get(t) or {}).get("user_id") or "") for t in skribls]))).scalars()}
    for c in cards.values():
        c["reasons"] = sorted(((WORDS.get(k, k), n) for k, n in c["reasons"].items()),
                              key=lambda x: (x[0] != WORDS["child_safety"], -x[1]))
        if c["kind"] == "person":
            c["who"] = people.get(c["target"])
            c["what"] = None
            c["url"] = profile_url(c["who"].handle) if c["who"] else None
        elif c["kind"] == "post":
            p, who = posts.get(c["target"], (None, None))
            c["who"], c["what"] = who, p
            # A quote of words alone (reposts) has no drawing: its words, and whose.
            c["poster"] = url_for(site_bp() + ".skribl_poster", public_id=p.skribl_id) if p and p.skribl_id else None
            c["url"] = url_for("social.post_page", public_id=p.public_id) if p else None
            c["bloob"] = _bloob(read_bloob, p.skribl_id if p else None)
            c["told"] = (seen.get(p.skribl_id) or {}).get("told") if p else None
        elif c["kind"] == "comment":
            # A COMMENT'S CARD (phase 2): its words, whose it is, and a link to
            # it on its page: its post's, or its drawing's.
            cm, who, on = said.get(c["target"], (None, None, None))
            c["who"], c["what"] = who, cm
            c["url"] = (None if cm is None or (on is None and not cm.drawing_id) else lands.get(cm.id))
            # A drawing answer's card shows its picture; words alone, whose face.
            c["poster"] = (url_for(site_bp() + ".skribl_poster", public_id=cm.skribl_id)
                           if cm is not None and cm.skribl_id else None)
        elif c["kind"] == "letter":
            # A DRAWN LETTER'S CARD: whose it is and its picture, readable by
            # an admin once reported (letters.readable); no page of its own.
            row = letters.get(c["target"])
            c["who"] = sess.get(Person, row.sender_id) if row is not None else None
            c["what"] = row
            c["poster"] = url_for(site_bp() + ".skribl_poster", public_id=row.skribl_id) if row is not None else None
            c["url"] = url_for(site_bp() + ".skribl_player", public_id=row.skribl_id) if row is not None else None
        else:
            sk = seen.get(c["target"]) or {}
            c["who"] = people.get(str(sk.get("user_id") or ""))
            c["what"] = sk or None
            c["poster"] = url_for(site_bp() + ".skribl_poster", public_id=c["target"])
            c["bloob"] = _bloob(read_bloob, c["target"])
            c["told"] = sk.get("told")
            c["url"] = (url_for("social.bloob_page", skribl_id=c["target"])
                        if str(sk.get("user_id") or "").startswith(PERSON_PREFIX) else
                        url_for(site_bp() + ".skribl_player", public_id=c["target"]))
        out.append(c)
    # THE NAME THEY SIGNED, each card's person's, read at once (signature.py): what a page draws of it, or None.
    from .signature import signed_marks
    signs = signed_marks([c["who"].id for c in out if c["who"] is not None])
    for c in out:
        c["signed"] = signs.get(c["who"].id) if c["who"] is not None else None
        # WHAT THEIR FACE DOES WHEN IT BLINKS (blink.py), on a card about the person: seen on their page a moment at a time, and here whole.
        c["blinks"] = blink.shown(c["who"]) if c["kind"] == "person" else None
    from .models import as_utc
    out.sort(key=lambda c: (not c["child"], -(as_utc(c["latest"]).timestamp() if c["latest"] else 0)))
    return out


def _bloob(read, skribl_id):
    """What the back of a reported drawing's paper says, whole, where everybody
    who sees it can read it (Skribl's read_bloob, asked as somebody signed
    out): words can hurt, and whoever answers a report reads them. None where
    there are none, and one just for its maker is as none: nobody else has
    seen it."""
    return ((read(skribl_id) or {}).get("text") if skribl_id else None) or None


def site_bp():
    return getattr(g, "social_skribl_bp", None) or "skribl"


def _withhold(skribl_id):
    """Skribl's operator state for a drawing: hidden from everybody but its
    signed-in author (set_post_visibility, as an operator). Gone already:
    nothing to hide."""
    from skribl import SkriblNotFound, set_post_visibility
    try:
        set_post_visibility(skribl_id, "withheld", require_author=False)
    except SkriblNotFound:
        pass


def answer(kind, target, me, down):
    """Take it down (down=True) or keep it: every open report on it closed,
    saying who and when; and when taken down, hidden as the module says.
    False if there is no such card."""
    from skribl import close_reports
    sess = site().session()
    now = utcnow()
    if kind == "person":
        who = sess.execute(sa.select(Person).where(Person.public_id == target)).scalar_one_or_none()
        if who is None:
            return False
        if down and who.taken_down_at is None:
            who.taken_down_at = now
    elif kind == "post":
        # (In hand first, so the drawing hidden is the one it has when it is hidden,
        # though its maker saves a change this moment: posts.hold_post.)
        from .posts import hold_post
        p = sess.execute(sa.select(Post).where(Post.public_id == target)).scalar_one_or_none()
        if p is None or hold_post(p.id) is None:
            return False
        if down:
            if p.taken_down_at is None:
                p.taken_down_at = now
            if p.skribl_id:
                _withhold(p.skribl_id)
        if p.skribl_id:
            # (A quote of words alone has no drawing to withhold, nor reports in Skribl.)
            close_reports(p.skribl_id)
    elif kind == "drawing":
        if down:
            _withhold(target)
        close_reports(target)
    elif kind == "letter":
        # A DRAWN LETTER (letters.py): gone from its recipient's side, its
        # drawing withheld (its sender still sees theirs, with the note).
        from .models import Letter
        row = sess.execute(sa.select(Letter).where(Letter.public_id == target)).scalar_one_or_none()
        if row is None:
            return False
        if down:
            if row.taken_down_at is None:
                row.taken_down_at = now
            _withhold(row.skribl_id)
    elif kind == "comment":
        from .comments import hold_comments
        cm = sess.execute(sa.select(Comment).where(Comment.public_id == target)).scalar_one_or_none()
        if cm is None or not hold_comments([cm.id], to="change"):
            return False
        if down and cm.taken_down_at is None:
            cm.taken_down_at = now
        if cm.skribl_id:
            # A drawing answer: withheld with its comment, and what was
            # reported of it on Skribl's own pages closed with it.
            if down:
                _withhold(cm.skribl_id)
            close_reports(cm.skribl_id)
    else:
        return False
    sess.execute(sa.update(Report).where(Report.kind == kind, Report.target == target, Report.state == "open")
                 .values(state="taken_down" if down else "kept", handled_at=now, handled_by_id=me.id))
    sess.flush()
    return True


def register(bp, skribl_blueprint="skribl"):
    """Add Your Reports to the site's blueprint."""

    @bp.before_request
    def _which_skribl():
        g.social_skribl_bp = skribl_blueprint

    @bp.get("/reports")
    @_rests()
    def reports():
        """The open reports, for an admin."""
        from .problems import PLACES, open_ones
        me = _admin()
        note = request.args.get("note")
        return _page("reports.html", here="reports", me=me, cards=queue(), problems=open_ones(), places=PLACES, token=csrf_token(),
                     note=note if note in NOTES else None)

    def _answer(down):
        me = _admin()
        if not origin_ok() or not token_ok():
            return _page("stale.html", 403, here="stale", hide_nav=True)
        ok = answer(request.form.get("kind") or "", request.form.get("target") or "", me, down)
        return redirect(url_for("social.reports", note=("down" if down else "kept") if ok else "gone"), 303)

    @bp.post("/reports/down")
    @_rests()
    def reports_down():
        """Take it down: hidden for everybody at once, a copy kept."""
        return _answer(True)

    @bp.post("/reports/unsign")
    @_rests()
    def reports_unsign():
        """Take their signature off: kept, shown to nobody, and nothing else of theirs touched."""
        from .signature import put_down
        _admin()
        if not origin_ok() or not token_ok():
            return _page("stale.html", 403, here="stale", hide_nav=True)
        who = site().session().execute(sa.select(Person.id).where(Person.public_id == (request.form.get("who") or ""))).scalar_one_or_none()
        if who is not None:
            put_down(who)
        return redirect(url_for("social.reports", note="unsigned" if who is not None else "gone"), 303)

    @bp.post("/reports/unblink")
    @_rests()
    def reports_unblink():
        """Take off what they drew over their face for it to blink: kept, shown to nobody, and nothing else of theirs touched."""
        _admin()
        if not origin_ok() or not token_ok():
            return _page("stale.html", 403, here="stale", hide_nav=True)
        who = site().session().execute(sa.select(Person.id).where(Person.public_id == (request.form.get("who") or ""))).scalar_one_or_none()
        if who is not None:
            blink.put_down(who)
        return redirect(url_for("social.reports", note="unblinked" if who is not None else "gone"), 303)

    @bp.post("/reports/keep")
    @_rests()
    def reports_keep():
        """Keep it: its reports closed, nothing hidden."""
        return _answer(False)

    return bp
