"""Activity (phase 2, notifications; docs/SOCIAL-SITE.md "Built:
notifications"), from the notifications mock and the owner's "all yes" (Nov
12): A, a bell drawn in our pen at the top right of a phone's Home and
Explore (where Sign in sits before you sign in), and Activity in a desk's
rail after Explore; each with a dot when something is new.

    /activity     who followed you, liked your posts or said something on
                  them, who replied to you and who mentioned you: New, then
                  Earlier, a row each,
                  every row one link to its comment where it shows (a
                  comment on its post's or its drawing's page, a reply on
                  the page of what it answers: the comment thread,
                  comments.landing), or, for
                  likes, to "Liked by…" there; for a follow, to their page, or
                  for several to who follows you); opening it marks
                  everything seen.

WORKED OUT FROM THE COMMENTS, NOT KEPT. There is no table of notifications to
keep in step with them: the rows are the comments themselves, read by the
rules their own pages read, so a comment deleted, removed or taken down, or
somebody a block or a takedown hides, takes its row with it at once, and
nothing ever has to be swept or forgotten. Two things are kept: when each
person last looked (social_people.activity_seen_at), and whom a reply
answers (social_comments.to_person_id), which parent_id cannot say, since
every reply in a conversation hangs under the same top-level comment. A
reply under one hidden from you, at any depth, is hidden with it, as its
page has it (comments.chain_shown).

WHAT A ROW IS: a comment or a reply, not yours,
  * replying to you: "Theo replied to your comment", or, with a drawing,
    "Juno replied with a drawing";
  * else on what you own, a post or a drawing shown outside a post: "Mira
    said something on your post", or, with a drawing, "Juno commented with a
    drawing" (it said "drew something on your post" until Nov 19, which
    read like a draw-back's "drew back on your drawing").
Several since you last looked on one post (or answering you in one
conversation) are one row, the newest face in front and the newest words
under it, and the row opens the newest: "Mira and 2 others said something
on your post" ("Mira and Theo" for two). A drawing keeps a row of its own,
so its small picture shows. Earlier keeps a row for each, as it was said
(the mock's pictures). The page reads the newest READ comments.

LIKES TOO (likes; the likes mock, the owner's "all yes", Nov 13), read from
the likes the same way, never kept as rows of their own: "Mira liked your
post", and several since you last looked on one post (or drawing) one row,
"Mira and 4 others liked your post", the newest face in front wearing a
small heart. A like says no words, so Earlier keeps them one row a post as
well. A like row opens the post with "Liked by…" glowing (#liked: likes.js).
A LIKE ON YOUR COMMENT (the comment thread, step 2) is its own row, a
comment's likes grouped as a post's: "Mira liked your comment", "Mira and 2
others liked your comment", your comment's words under it, and the small
picture of its drawing, else of what it is on; it opens the comment where it
shows (comments.landing), glowing there, and goes with the comment, or when
its way up hides from you (comments.chain_shown).
LIKES NEVER LIGHT THE DOT: a like needs no answer, so it waits under New.

FOLLOWS TOO (follows; the follow mock, the owner's "Yes to all", Nov 13),
read from the follows that stand, never kept as rows of their own: "Mira
followed you", their face wearing a small Follow (the action's purple, a
white plus), and several since you last looked one row, the newest face in
front ("Mira and 2 others followed you"). One person opens their page;
several open who follows you (your own page, #followers). Under Earlier a
day's follows stay one row: those within a day of the newest of them (the
site keeps no time zone of yours, so a day is 24 hours, not a date).
Following again never tells you twice (the follow keeps its first time). A
follow they took back is not in it. FOLLOWS NEVER LIGHT THE DOT either: a
follow needs no answer.

REPOSTS AND QUOTES TOO (reposts; the reposts mock, the owner's "All yes",
Nov 14), read from the reposts and the quote posts, never kept as rows of
their own: "Mira reposted your post", their face wearing the small repost
arrows, several since you last looked on one post one row ("Mira and 2
others reposted your post"), Earlier one row a post, as likes; it opens the
post. "Rook quoted your post", a row each, their words under it in quotes,
the small picture the quote's own drawing, else yours; it opens the quote.
Undo repost takes its row with it, and a quote of something since gone (or
gone itself) is not in it. NEITHER LIGHTS THE DOT: nothing to answer. A
COMMENT OR A REPLY TOO (the comment thread, step 3; "A Comment Shared", the
owner's yes, Nov 17): "Ana reposted your comment", grouped as a post's, and
"Cyd quoted your comment", a row each, their words under it; the first opens
the comment where it shows (comments.landing), its words under it, the
second the quote; only while its way up shows to them (chain_shown), never
for a place or one taken down.

MENTIONS TOO (mentions; the mentions mock, the owner's "All yes", Nov 15),
read from the mentions, never kept as rows of their own: "Rook mentioned
you", a row each (each has its words), their words under it in quotes, the
small picture the comment's own drawing, else the post's (a quote of words
alone, what it quotes), their face wearing an @ in the follow badge's purple
disc; it opens the post, or the comment on its page (#c-<id>), glowing.
Read by the same rules as a comment's row (comments.seen's), on the
mentions' own index, (person_id, created_at); nobody muted. ONE ROW, NOT TWO:
a comment on what you own or answering you, which mentions you too, is that
comment's row; a quote of what you made, which mentions you too, is the
quote's row. MENTIONS LIGHT THE DOT, as a comment does: somebody spoke to
you.

A DRAW-BACK (draw back; the owner's "All yes", Nov 19) is a row each, "Ana
drew back on your drawing", and since the owner's A to the answered moment
(Dec 11) it plays in place: a play button over its small picture opens the
draw-back's own card under the row, Home's player, and plays it, hers and
then theirs; a second tap, or the row scrolled away, folds it again
(activity.js). The rest of the row opens the draw-back's page, as ever.

A CHAIN TOO (the owner's yes, Dec 11, to the answered moment's quiet row):
somebody drawing back on a draw-back further down a chain of yours, two or
more steps below a post of yours (_chains): "Kit drew back on the chain you
started" where your post is the drawing it began with, "...on the chain
you're in" where it is a draw-back of yours. The one drawn on has today's
row and nudge; everyone earlier hears it here, quietly. One row a chain
since you last looked ("Kit and 3 others drew back on the chain you
started", the newest in front), one row a chain before; it opens the
newest. Read by the same rules as every row, all the way down: nobody hidden
from you (a block either way, a takedown) or muted anywhere on the way,
nothing on the way taken down or hidden by the maker of what it answers,
nothing under a post you quieted. A CHAIN NEVER LIGHTS THE DOT, nor nudges.

NEVER IN IT: yourself; anybody hidden from you (a block either way, or
taken down: safety.hidden_ids); a comment taken down, or an answer under a
comment you are not shown; anything on a post or a drawing whose page you
cannot see (a block either way with its maker, it or its maker taken down,
a drawing deleted in the Library or no longer public). These are
comments.seen's rules, read for many comments at once: what a row links to
is on its page. A comment deleted or removed is not there to read.

NOR ANYBODY YOU MUTED (mutes; the owner's C, quiet everywhere): their
comments, answers, likes and follows leave it, and never light the dot. A
group they were in says the rest ("Juno and Mira liked your post"). Only
their own: an answer by somebody else under their comment, or on their post,
is a row as ever (the page shows it, theirs folded above it). Nothing is
deleted: unmute them and every row is back, as it is all read each time.

THE DOT (dot()): whether anything is said that is new since they last
looked (comments, answers and mentions, never likes or follows), by the
same rules, asked once a request by a page with the bar or the rail (the
phone's bell on Home and Explore, a desk's rail on every page): newest
first on the three indexes it reads, (owner_id, created_at) and
(to_person_id, created_at) of the comments, and (person_id, created_at) of
the mentions, a handful of rows at most, and Skribl asked only when every
new one is on a drawing (whether its page is still there).

SEEN IS OPENING IT: the page reads the list as it stands, then sets the
time it was opened; the rows that were new keep their dot while you are
there, and next time they sit under Earlier. A row's link is its comment on
its page (#c-<id>, a post's or a drawing's), where comments.js makes it
glow a moment and, a drawing answer, draw itself once.

THROUGH SKRIBL'S SEAMS ONLY: describe_posts (whether a drawing's page is
there for the viewer; each small picture's size), and the poster's address
by url_for, as a draw-back's tile takes its own.
"""
import math
from datetime import timedelta

import sqlalchemy as sa
import sqlalchemy.orm  # noqa: F401  (sa.orm.aliased)
from flask import g, redirect, request, url_for

from .accounts import _page, _rests
from .models import PERSON_PREFIX, Comment, Like, Mention, Person, Post, Repost, as_utc, first_name, utcnow
from .quiet import quiet_post_ids
from .safety import hidden_ids
from .security import current_person, site

#: The most comments the page reads, newest first, before they are rows.
READ = 100

#: The most new ones the dot reads, looking for one it may show.
DOT_READ = 20

#: The most posts and drawings whose likes the page reads, newest first (one
#: row for those since they last looked, one for those before, a post).
LIKE_GROUPS = 60

#: Skribl's describe_posts answers this many ids a call, at most.
_DESCRIBE = 200

#: Under Earlier, the follows within this of the newest of them are one row
#: (follows: "a day's follows stay one row").
FOLLOW_DAY = timedelta(hours=24)

#: A CHAIN (_chains): how far below a post of yours a chain is followed.
CHAIN_DEPTH = 30

#: A DRAW-BACK PLAYS IN PLACE (the answered moment): the newest this many
#: draw-back rows carry their card; an older one opens its page, as before.
PLAY_IN_PLACE = 24

#: THE FIRST DRAW-BACK, HELD UP (_the_first): how tall the picture in his hands may be, in px, and how wide; a drawing of any shape is whole in that.
HELD = (196, 218)


# ---- what may be a row ---------------------------------------------------------

def _query(me, hidden, which, since=None, limit=READ, quiet=frozenset()):
    """The comments that may be `me`'s rows, newest first: `which` (on what
    they own, or answering them), not theirs, nobody hidden from them, none
    taken down, an answer only under a comment shown to them, on a post
    shown to them (theirs, or nobody hidden's and not taken down); after
    `since`, when given; nobody in `quiet` (the people they muted: only the
    comment's own author, since theirs is still shown, folded, and their
    page still opens). Whether a drawing's own page is there is Skribl's to
    say (_page_there). Rows: (comment, its author, the post's address, the
    post's skribl), the last two None for a comment on a drawing."""
    c, par = Comment, sa.orm.aliased(Comment)
    hid = sorted(hidden)
    q = (sa.select(c, Person, Post.public_id, Post.skribl_id)
         .join(Person, Person.id == c.person_id)
         .outerjoin(par, par.id == c.parent_id)
         .outerjoin(Post, Post.id == c.post_id)
         .where(which, c.person_id != me.id, c.taken_down_at.is_(None),
                # Hidden by the one it is on (Talking, mocked): theirs alone.
                sa.or_(c.owner_hidden_at.is_(None), c.owner_id == me.id)))
    if quiet:
        q = q.where(c.person_id.notin_(sorted(quiet)))
    # The comment an answer sits under, as its page shows it: not taken down
    # (but to its own author), nobody hidden's.
    under = sa.or_(par.taken_down_at.is_(None), par.person_id == me.id)
    # What it is on, as its page shows it: theirs, or not taken down and
    # nobody hidden's (a block either way, its maker taken down).
    there = sa.or_(c.post_id.is_(None), Post.taken_down_at.is_(None))
    if hid:
        q = q.where(c.person_id.notin_(hid))
        under = sa.and_(under, par.person_id.notin_(hid))
        there = sa.and_(there, c.owner_id.notin_(hid))
    q = q.where(sa.or_(c.parent_id.is_(None), under), sa.or_(c.owner_id == me.id, there))
    if since is not None:
        q = q.where(c.created_at > since)
    return q.order_by(c.created_at.desc(), c.id.desc()).limit(limit)


def _read(me, hidden, since=None, limit=READ, quiet=frozenset()):
    """Both kinds, newest first, each once (an answer to you on your own post
    is both): [(comment, author, post address, post skribl)]."""
    from .comments import chain_shown
    sess = site().session()
    got = {}
    for which in (Comment.owner_id == me.id, Comment.to_person_id == me.id):
        for row in sess.execute(_query(me, hidden, which, since, limit, quiet)).all():
            got.setdefault(row[0].id, tuple(row))
    # A REPLY UNDER ONE HIDDEN FROM THEM, at any depth, is hidden with it, as
    # its page has it (the comment thread: comments.chain_shown).
    shown = chain_shown([r[0] for r in got.values()], me)
    got = {k: r for k, r in got.items() if k in shown}
    return sorted(got.values(), key=lambda r: (as_utc(r[0].created_at), r[0].id), reverse=True)[:limit]


def _likes(me, hidden, since):
    """The likes on what `me` owns as Activity's rows would have them: not
    theirs, nobody hidden from them; one group a post (or a drawing) for
    those after `since` and one for those before (all new, never having
    looked), newest first, LIKE_GROUPS at most: [{"post_id", "drawing_id",
    "new", "n" (how many), "at" (the newest), "people" (the newest two,
    newest first), "post_public", "skribl_id" (the drawing it shows)}].
    Since and before are asked apart, so no grouping ever turns on a value
    the query is sent with."""
    hid = sorted(hidden)
    base = [Like.owner_id == me.id, Like.person_id != me.id]
    if hid:
        base.append(Like.person_id.notin_(hid))
    if since is None:
        parts = [(True, base)]
    else:
        parts = [(True, base + [Like.created_at > since]), (False, base + [Like.created_at <= since])]
    groups = []
    for new, conds in parts:
        groups += _like_groups(conds, new)
    groups = sorted((g for g in groups if g["people"]), key=lambda g: as_utc(g["at"]), reverse=True)[:LIKE_GROUPS]
    post_ids = sorted({g["post_id"] for g in groups if g["post_id"] is not None})
    if post_ids:
        found = {pid: (public_id, skribl_id) for pid, public_id, skribl_id in site().session().execute(
            sa.select(Post.id, Post.public_id, Post.skribl_id).where(Post.id.in_(post_ids))).all()}
        for g in groups:
            if g["post_id"] in found:
                g["post_public"], g["skribl_id"] = found[g["post_id"]]
    # ON A COMMENT (the comment thread, step 2): the comment, where it shows,
    # and its picture (its own drawing, else what it is on); only while its
    # way up shows to `me` (comments.chain_shown), as a reply to it would.
    comment_ids = sorted({g["comment_id"] for g in groups if g["comment_id"] is not None})
    if comment_ids:
        from .comments import chain_shown
        rows = {c.id: (c, pub, psk) for c, pub, psk in site().session().execute(
            sa.select(Comment, Post.public_id, Post.skribl_id).outerjoin(Post, Post.id == Comment.post_id)
            .where(Comment.id.in_(comment_ids), Comment.gone.is_(None))).all()}
        ok = chain_shown([r[0] for r in rows.values()], me)
        for g in groups:
            got = rows.get(g["comment_id"])
            if got is not None and got[0].id in ok and (got[0].drawing_id is not None or got[1] is not None):
                g["comment"], g["post_public"] = got[0], got[1]
                g["skribl_id"] = got[0].skribl_id or got[2] or got[0].drawing_id
    return [g for g in groups if (g["comment_id"] is None and (g["drawing_id"] is not None or g["post_public"] is not None))
            or g.get("comment") is not None]


def _like_groups(conds, new):
    """_likes()'s groups among the likes `conds` picks, `new` or not: one a
    post (or a drawing), newest first, each with its newest two people (a
    window over the same likes)."""
    L = Like
    sess = site().session()
    newest = sa.func.max(L.created_at)
    q = (sa.select(L.post_id, L.drawing_id, L.comment_id, sa.func.count(), newest).where(*conds)
         .group_by(L.post_id, L.drawing_id, L.comment_id).order_by(newest.desc()).limit(LIKE_GROUPS))
    groups = {}
    for post_id, drawing_id, comment_id, n, at in sess.execute(q).all():
        groups[(post_id, drawing_id, comment_id)] = {
            "post_id": post_id, "drawing_id": drawing_id, "comment_id": comment_id, "new": new, "n": int(n),
            "at": at, "people": [], "post_public": None, "skribl_id": drawing_id}
    if not groups:
        return []
    post_ids = sorted({k[0] for k in groups if k[0] is not None})
    drawing_ids = sorted({k[1] for k in groups if k[1] is not None})
    comment_ids = sorted({k[2] for k in groups if k[2] is not None})
    on = (([L.post_id.in_(post_ids)] if post_ids else []) + ([L.drawing_id.in_(drawing_ids)] if drawing_ids else [])
          + ([L.comment_id.in_(comment_ids)] if comment_ids else []))
    rank = sa.func.row_number().over(partition_by=(L.post_id, L.drawing_id, L.comment_id),
                                     order_by=(L.created_at.desc(), L.id.desc()))
    inner = (sa.select(L.post_id, L.drawing_id, L.comment_id, L.person_id, rank.label("rank"))
             .where(*conds, sa.or_(*on)).subquery())
    q = (sa.select(inner.c.post_id, inner.c.drawing_id, inner.c.comment_id, Person)
         .join(Person, Person.id == inner.c.person_id).where(inner.c.rank <= 2).order_by(inner.c.rank))
    for post_id, drawing_id, comment_id, person in sess.execute(q).all():
        g = groups.get((post_id, drawing_id, comment_id))
        if g is not None:
            g["people"].append(person)
    return list(groups.values())


def _reposts(me, hidden, since):
    """The reposts of what `me` made as Activity's rows would have them: not
    theirs, nobody hidden from them, never of a post taken down; one group a
    post for those after `since` and one for those before, newest first,
    LIKE_GROUPS at most, as _likes(): [{"post_id", "new", "n", "at",
    "people" (the newest two), "post_public", "skribl_id"}]."""
    hid = sorted(hidden)
    base = [Repost.owner_id == me.id, Repost.person_id != me.id, Post.taken_down_at.is_(None)]
    if hid:
        base.append(Repost.person_id.notin_(hid))
    parts = ([(True, base)] if since is None else
             [(True, base + [Repost.created_at > since]), (False, base + [Repost.created_at <= since])])
    sess = site().session()
    groups = []
    for new, conds in parts:
        newest = sa.func.max(Repost.created_at)
        q = (sa.select(Repost.post_id, Post.public_id, Post.skribl_id, sa.func.count(), newest)
             .join(Post, Post.id == Repost.post_id).where(*conds)
             .group_by(Repost.post_id, Post.public_id, Post.skribl_id).order_by(newest.desc()).limit(LIKE_GROUPS))
        found = {pid: {"post_id": pid, "new": new, "n": int(n), "at": at, "people": [], "post_public": public,
                       "skribl_id": sid} for pid, public, sid, n, at in sess.execute(q).all()}
        if not found:
            continue
        # Each group's newest two people: a window over the same reposts.
        rank = sa.func.row_number().over(partition_by=Repost.post_id,
                                         order_by=(Repost.created_at.desc(), Repost.id.desc()))
        inner = (sa.select(Repost.post_id, Repost.person_id, rank.label("rank")).join(Post, Post.id == Repost.post_id)
                 .where(*conds, Repost.post_id.in_(sorted(found))).subquery())
        for pid, person in sess.execute(sa.select(inner.c.post_id, Person).join(Person, Person.id == inner.c.person_id)
                                        .where(inner.c.rank <= 2).order_by(inner.c.rank)).all():
            found[pid]["people"].append(person)
        groups += list(found.values())
    return sorted((g for g in groups if g["people"]), key=lambda g: as_utc(g["at"]), reverse=True)[:LIKE_GROUPS]


def _comment_reposts(me, hidden, since):
    """The reposts of a comment or a reply `me` wrote (the comment thread,
    step 3), as _reposts() has a post's: one group a comment, since you last
    looked and before, newest first, LIKE_GROUPS at most: [{"comment_id",
    "new", "n", "at", "people" (the newest two)}]; never of one taken down,
    nor of a place (nobody's)."""
    hid = sorted(hidden)
    base = [Repost.owner_id == me.id, Repost.person_id != me.id, Repost.comment_id.isnot(None),
            Comment.taken_down_at.is_(None), Comment.gone.is_(None)]
    if hid:
        base.append(Repost.person_id.notin_(hid))
    parts = ([(True, base)] if since is None else
             [(True, base + [Repost.created_at > since]), (False, base + [Repost.created_at <= since])])
    sess = site().session()
    groups = []
    for new, conds in parts:
        newest = sa.func.max(Repost.created_at)
        q = (sa.select(Repost.comment_id, sa.func.count(), newest)
             .join(Comment, Comment.id == Repost.comment_id).where(*conds)
             .group_by(Repost.comment_id).order_by(newest.desc()).limit(LIKE_GROUPS))
        found = {cid: {"comment_id": cid, "new": new, "n": int(n), "at": at, "people": []}
                 for cid, n, at in sess.execute(q).all()}
        if not found:
            continue
        rank = sa.func.row_number().over(partition_by=Repost.comment_id,
                                         order_by=(Repost.created_at.desc(), Repost.id.desc()))
        inner = (sa.select(Repost.comment_id, Repost.person_id, rank.label("rank"))
                 .join(Comment, Comment.id == Repost.comment_id)
                 .where(*conds, Repost.comment_id.in_(sorted(found))).subquery())
        for cid, person in sess.execute(sa.select(inner.c.comment_id, Person).join(Person, Person.id == inner.c.person_id)
                                        .where(inner.c.rank <= 2).order_by(inner.c.rank)).all():
            found[cid]["people"].append(person)
        groups += list(found.values())
    return sorted((g for g in groups if g["people"]), key=lambda g: as_utc(g["at"]), reverse=True)[:LIKE_GROUPS]


def _quotes(me, hidden, limit=READ):
    """The quotes of what `me` made as Activity's rows would have them, newest
    first: not theirs, nobody hidden from them, none taken down, and only of
    what is still there (a quote of something since gone has let go of it):
    [(quote, its author, the original post's address and skribl, or the
    drawing's id)]. A comment's quotes too (the comment thread, step 3:
    quoted_comment_id; listing() reads the comments)."""
    orig = sa.orm.aliased(Post)
    q = (sa.select(Post, Person, orig.public_id, orig.skribl_id)
         .join(Person, Person.id == Post.person_id)
         .outerjoin(orig, orig.id == Post.quoted_post_id)
         .where(Post.quoted_owner_id == me.id, Post.person_id != me.id, Post.taken_down_at.is_(None),
                sa.or_(Post.quoted_post_id.isnot(None), Post.quoted_drawing_id.isnot(None),
                       Post.quoted_comment_id.isnot(None)))
         .order_by(Post.created_at.desc(), Post.id.desc()).limit(limit))
    hid = sorted(hidden)
    if hid:
        q = q.where(Post.person_id.notin_(hid))
    return site().session().execute(q).all()


def _drawbacks(me, hidden, since=None, limit=READ):
    """DRAW BACK (the owner's "All yes", Nov 19): the draw-backs on what `me`
    made, newest first, as Activity's rows would have them: not theirs,
    nobody hidden from them (blocks, takedowns and mutes, in `hidden`), none
    taken down, on a post of theirs still there; with `since`, only newer.
    [(draw-back, its author)]."""
    q = (sa.select(Post, Person).join(Person, Person.id == Post.person_id)
         .where(Post.drawn_on_owner_id == me.id, Post.person_id != me.id, Post.taken_down_at.is_(None),
                Post.drawn_on_id.isnot(None), Post.is_drawback.is_(True))
         .order_by(Post.created_at.desc(), Post.id.desc()).limit(limit))
    if since is not None:
        q = q.where(Post.created_at > since)
    hid = sorted(hidden)
    if hid:
        q = q.where(Post.person_id.notin_(hid))
    return site().session().execute(q).all()


def _the_first(me, fresh):
    """THE FIRST TIME SOMEBODY DRAWS BACK ON YOU (the owner's Yes, Dec 30, to
    "The first draw-back"), Blooby holds theirs up for you: the row it is, of
    the new ones, or None. The very first there ever was on anything of `me`'s,
    by somebody else: where that one is one you can no longer see (hidden,
    muted, taken down) or have hidden from your post, nobody else's is the
    first. Once, and never twice, because opening Activity is what makes it
    seen. Only one that has its sharp picture (every one since Dec 13): that
    is what he holds, the drawing whole, theirs over yours. Kept on the row:
    `held`, how big it is in his hands."""
    backs = {r["post"].id: r for r in fresh if r["kind"] == "drawback" and r.get("card")}
    if not backs:
        return None
    row = backs.get(site().session().execute(
        sa.select(Post.id).where(Post.drawn_on_owner_id == me.id, Post.person_id != me.id, Post.is_drawback.is_(True))
        .order_by(Post.created_at, Post.id).limit(1)).scalar())
    sk = row["card"]["sk"] if row and row["post"].drawn_on_hidden_at is None else {}
    w, h = int(sk.get("canvas_w") or 0), int(sk.get("canvas_h") or 0)
    if not sk.get("sharp") or sk.get("poster") or not (0 < w <= 8192 and 0 < h <= 8192):
        return None
    k = min(HELD[0] / w, HELD[1] / h)
    row["held"] = {"w": round(w * k), "h": round(h * k)}
    return row


def _chains(me, hidden, limit=READ):
    """A CHAIN (the answered moment; the owner's yes, Dec 11): the
    draw-backs below a post of `me`'s, none drawn on a post of theirs (one
    step down is the draw-back's own row, "Kit drew back on your drawing",
    so every one here is two or more below). Not theirs, nobody in `hidden` (blocks, takedowns and
    mutes) anywhere on the way down, nothing on the way taken down or hidden
    by the maker of what it answers (drawn_on_hidden_at). Newest first, each
    draw-back once, under the highest post of theirs it is below: [(draw-back,
    its author, that post of `me`'s, whether that post began the chain)]."""
    hid = sorted(hidden)
    C = sa.orm.aliased(Post)
    T = sa.orm.aliased(Post)
    down = (sa.select(Post.id.label("id"), Post.id.label("top"), sa.literal(0).label("depth"))
            .where(Post.person_id == me.id, Post.taken_down_at.is_(None))
            .cte("chain_down", recursive=True))
    step = (sa.select(C.id, down.c.top, down.c.depth + 1)
            .join(down, C.drawn_on_id == down.c.id)
            .where(C.is_drawback.is_(True), C.taken_down_at.is_(None), C.drawn_on_hidden_at.is_(None),
                   down.c.depth < CHAIN_DEPTH))
    if hid:
        step = step.where(C.person_id.notin_(hid))
    down = down.union_all(step)
    q = (sa.select(Post, Person, T, down.c.depth)
         .join(down, down.c.id == Post.id)
         .join(Person, Person.id == Post.person_id)
         .join(T, T.id == down.c.top)
         .where(Post.person_id != me.id, Post.drawn_on_owner_id != me.id)
         .order_by(Post.created_at.desc(), Post.id.desc()).limit(limit * 4))
    best = {}
    for p, who, top, depth in site().session().execute(q).all():
        if p.id not in best or depth > best[p.id][3]:
            best[p.id] = (p, who, top, depth)
    rows = sorted(best.values(), key=lambda r: (as_utc(r[0].created_at), r[0].id), reverse=True)[:limit]
    return [(p, who, top, not top.is_drawback) for p, who, top, _ in rows]


#: MILESTONES FOR THE ARTIST (Draw-backs on Home, round two: the owner's
#: "Milestones for the artist" at "5, 10, 25, 50, 100", Nov 29): the
#: celebrations on top of each draw-back's own row.
MILESTONES = (5, 10, 25, 50, 100)


def _milestones(me):
    """Each time a drawing of `me`'s reached a milestone, newest first:
    [(the drawing, the milestone, when)], when being the arrival of the
    draw-back that made it. Counted by the number's own rules
    (posts.drawbacks, `me` the one looking): nothing taken down, nobody
    taken down, nothing `me` hid from the drawing, nobody either side of a
    block with `me`; so "drawn back on 25 times" and the 25 under the drawing
    agree, and a milestone a later takedown undoes is undone here too. Only
    on a drawing of theirs still there."""
    from .models import Block
    n = sa.func.row_number().over(partition_by=Post.drawn_on_id, order_by=(Post.created_at, Post.id)).label("n")
    counted = (sa.select(Post.drawn_on_id.label("on_id"), Post.created_at.label("at"), n)
               .join(Person, Person.id == Post.person_id)
               .where(Post.drawn_on_owner_id == me.id, Post.drawn_on_id.isnot(None),
                      Post.taken_down_at.is_(None), Person.taken_down_at.is_(None), Post.drawn_on_hidden_at.is_(None),
                      ~sa.exists().where(sa.or_(sa.and_(Block.blocker_id == me.id, Block.blocked_id == Post.person_id),
                                                sa.and_(Block.blocker_id == Post.person_id, Block.blocked_id == me.id))))
               .subquery())
    q = (sa.select(Post, counted.c.n, counted.c.at).join(counted, counted.c.on_id == Post.id)
         .where(counted.c.n.in_(MILESTONES), Post.person_id == me.id, Post.taken_down_at.is_(None))
         .order_by(counted.c.at.desc()))
    return site().session().execute(q).all()


def _mentions(me, hidden, since=None, limit=READ, quiet=frozenset()):
    """The mentions of `me` that may be Activity's rows, newest first (on the
    mentions' own index, (person_id, created_at)): not by themselves, nobody
    hidden from them or muted by them; in a post, one there for everybody
    (not taken down; its author is who wrote it); in a comment or an answer,
    as its page shows it (comments.seen's rules, as _query reads them): not
    taken down, an answer only under a comment shown to them, on a post
    there for everybody or theirs; after `since`, when given. Whether a
    drawing's own page is there is Skribl's to say (_page_there). Rows:
    (mention, who wrote it, the post it is in or None, the comment it is in
    or None, that comment's post's address and skribl, the quoted post's
    skribl)."""
    m = Mention
    c, par = sa.orm.aliased(Comment), sa.orm.aliased(Comment)
    mp, cp, qp = sa.orm.aliased(Post), sa.orm.aliased(Post), sa.orm.aliased(Post)
    q = (sa.select(m, Person, mp, c, cp.public_id, cp.skribl_id, qp.skribl_id)
         .join(Person, Person.id == m.by_id)
         .outerjoin(mp, mp.id == m.post_id)
         .outerjoin(qp, qp.id == mp.quoted_post_id)
         .outerjoin(c, c.id == m.comment_id)
         .outerjoin(par, par.id == c.parent_id)
         .outerjoin(cp, cp.id == c.post_id)
         .where(m.person_id == me.id, m.by_id != me.id))
    hid = sorted(hidden)
    away = sorted(set(hidden) | set(quiet))
    if away:
        q = q.where(m.by_id.notin_(away))
    under = sa.or_(par.taken_down_at.is_(None), par.person_id == me.id)
    there = sa.or_(c.post_id.is_(None), cp.taken_down_at.is_(None))
    if hid:
        under = sa.and_(under, par.person_id.notin_(hid))
        there = sa.and_(there, c.owner_id.notin_(hid))
    # What it is in must be there (a mention outliving it is nobody's row).
    in_post = sa.and_(m.post_id.isnot(None), mp.id.isnot(None), mp.taken_down_at.is_(None))
    in_comment = sa.and_(m.comment_id.isnot(None), c.id.isnot(None), c.taken_down_at.is_(None),
                         sa.or_(c.owner_hidden_at.is_(None), c.owner_id == me.id),
                         sa.or_(c.parent_id.is_(None), under), sa.or_(c.owner_id == me.id, there))
    q = q.where(sa.or_(in_post, in_comment))
    if since is not None:
        q = q.where(m.created_at > since)
    rows = site().session().execute(q.order_by(m.created_at.desc(), m.id.desc()).limit(limit)).all()
    # In a reply under one hidden from them, at any depth: hidden with it.
    from .comments import chain_shown
    shown = chain_shown([r[3] for r in rows if r[3] is not None], me)
    return [r for r in rows if r[3] is None or r[3].id in shown]


def _follows(me, hidden, since, owner_url):
    """Activity's rows of who followed `me` (follows.of_me: those that stand,
    nobody hidden), newest first: since they last looked one row, all of
    them; before, a row for each day's (FOLLOW_DAY of the newest). One person
    opens their page; several open who follows you (`owner_url`, your own
    page, at #followers)."""
    from .accounts import profile_url
    from .follows import of_me
    rows, row = [], None
    for f, who in of_me(me, hidden):
        at = as_utc(f.created_at)
        new = since is None or at > since
        if row is None or row["new"] != new or (not new and as_utc(row["when"]) - at >= FOLLOW_DAY):
            row = {"kind": "follow", "new": new, "when": f.created_at, "words": None, "people": [], "names": [],
                   "pic": None}
            rows.append(row)
        row["people"].append(who)
        row["names"].append(first_name(who.display_name))
    for row in rows:
        row["n"] = len(row["people"])
        row["href"] = profile_url(row["people"][0].handle) if row["n"] == 1 else owner_url + "#followers"
    return rows


def _described(me, ids):
    """Skribl's description of each skribl in `ids` for `me` (describe_posts,
    a call for each 200): {id: item}, absent where it cannot be had."""
    from skribl import describe_posts
    ids = [i for i in dict.fromkeys(ids) if i]
    out = {}
    for k in range(0, len(ids), _DESCRIBE):
        out.update(describe_posts(ids[k:k + _DESCRIBE], viewer_id=me.public_id))
    return out


def _page_there(sk, me):
    """Whether a drawing shown outside a post has its page for `me`, from
    Skribl's description of it (posts.bloob's rule; who its maker is, and a
    block either way, the query has asked already): public, or taken down
    and theirs, by one of the site's people."""
    if not sk:
        return False
    author = str(sk.get("user_id") or "")
    vis = sk.get("visibility")
    return author.startswith(PERSON_PREFIX) and (vis == "public" or (vis == "withheld" and author == me.public_id))


def _drawings_shown(me, drawing_ids, sk):
    """Of `drawing_ids` (what comments are on), those whose page `me` may
    open: not a post's drawing (whose comments are its post's), and there
    (_page_there) by `sk`, Skribl's descriptions."""
    ids = sorted({d for d in drawing_ids if d})
    if not ids:
        return set()
    in_posts = set(site().session().execute(sa.select(Post.skribl_id).where(Post.skribl_id.in_(ids))).scalars())
    return {d for d in ids if d not in in_posts and _page_there(sk.get(d), me)}


# ---- the dot ---------------------------------------------------------------------

#: The rows that never light the dot (nothing to answer): a like, a like on a
#: comment (the comment thread, step 2), a follow, a repost and a quote (a
#: comment's too: step 3).
#: A MILESTONE among them: the draw-back that made it lights the dot, and it is
#: a celebration to find in Activity, never a second buzz.
#: A CHAIN (the answered moment) among them: the one drawn on is told; the
#: rest of the chain hears it here, quietly.
QUIET_KINDS = ("like", "like_comment", "follow", "repost", "repost_comment", "quote", "quote_comment", "milestone",
               "chain_started", "chain_in")

#: What each row says after who: Activity's rows and the nudges a phone shows
#: (push.py) alike, so a nudge and its row always match (the owner's "as
#: shown" to Blooby's Nudges, Nov 18).
SAYS = {"comment": "said something on your post", "answer": "replied to your comment",
        "answer_drawing": "replied with a drawing", "drawing": "commented with a drawing",
        "like": "liked your post", "like_comment": "liked your comment", "follow": "followed you",
        "repost": "reposted your post", "repost_comment": "reposted your comment",
        "quote": "quoted your post", "quote_comment": "quoted your comment", "mention": "mentioned you",
        "drawback": "drew back on your drawing", "drawback_bloob": "drew back on your Bloob",
        "chain_started": "drew back on the chain you started", "chain_in": "drew back on the chain you\u2019re in"}


def sentence(row):
    """A row's sentence as its page says it, in words alone: "Mira said
    something on your post", "Mira and Theo ...", "Mira and 2 others ..."."""
    n, names = row["n"], row["names"]
    if row["kind"] == "milestone":
        return f"Your {row.get('what') or 'drawing'} has been drawn back on {n} times"
    who = names[0] + (f" and {names[1]}" if n == 2 else f" and {n - 1} others" if n > 2 else "")
    return f"{who} {says_of(row)}"


def says_of(row):
    """What a row says after who (SAYS): a draw-back, what it was on."""
    return SAYS["drawback_bloob" if row["kind"] == "drawback" and row.get("what") == "Bloob" else row["kind"]]


def dot(me):
    """Whether anything is new for `me` since they last looked: Activity's
    own rules, a handful of rows at most; Skribl is asked only when every new
    one is on a drawing."""
    from .mutes import muted_ids
    since = as_utc(me.activity_seen_at) if getattr(me, "activity_seen_at", None) else None
    hidden, quiet = hidden_ids(me), muted_ids(me)
    hush = quiet_post_ids(me)           # quiet.py: posts quieted say nothing
    rows = [r for r in _read(me, hidden, since, DOT_READ, quiet=quiet) if r[0].post_id not in hush]
    # MENTIONS light it as a comment does (mentions): on the mentions' own
    # index, by the same rules.
    named = [r for r in _mentions(me, hidden, since, DOT_READ, quiet=quiet)
             if not ((r[3] is not None and r[3].post_id in hush) or (r[2] is not None and r[2].id in hush))]
    if any(c.drawing_id is None for c, *_ in rows) or any(r[3] is None or r[3].drawing_id is None for r in named):
        return True
    # A DRAW-BACK lights it as a reply does (somebody talking to you, in a
    # drawing), nobody muted.
    if any(d.drawn_on_id not in hush for d, _ in _drawbacks(me, hidden | quiet, since, 1 + len(hush))):
        return True
    drawings = [c.drawing_id for c, *_ in rows] + [r[3].drawing_id for r in named]
    return bool(drawings) and bool(_drawings_shown(me, drawings, _described(me, drawings)))


def dot_for_request():
    """"new" when something is new for the person signed in, else None:
    asked once a request, however many places show it (a phone's bell and a
    desk's rail are the same page). Activity's own page says "going" itself,
    the dot fading as they look. A dot that cannot be read is no dot, said
    once in the log, never a page that fails."""
    if "social_activity_dot" in g:
        return g.social_activity_dot
    me = current_person()
    got = None
    if me is not None:
        try:
            got = "new" if dot(me) else None
        except sa.exc.SQLAlchemyError:
            site().say_once("activity-dot", "the site could not read what is new for Activity's dot; "
                                            "the bell shows none until it can. Are its tables up to date? "
                                            "python -m alembic -c social/alembic.ini upgrade head")
    g.social_activity_dot = got
    return got


# ---- the rows ----------------------------------------------------------------

def _kind(c, me):
    """What a comment says to `me`: answering them (with a drawing, or
    not), or on what they own (a drawing, or words)."""
    if c.to_person_id == me.id:
        return "answer_drawing" if c.skribl_id else "answer"
    return "drawing" if c.skribl_id else "comment"


def _key(kind, c):
    """Which row a new comment joins: words on one post (or one drawing) are
    one row; answers to you in one conversation (under one comment) are one
    row; a drawing is a row of its own."""
    if kind == "comment":
        return ("on", "p", c.post_id) if c.post_id is not None else ("on", "s", c.drawing_id)
    if kind == "answer":
        return ("to", c.parent_id)
    return ("one", c.id)


def _pic(sid, sk, skribl_blueprint, inner=50):
    """A drawing's small picture: its middle, square, cut from its poster (the
    share card) as a draw-back's tile and a face cut theirs (lib/sharecard.js
    drawingRect's sums and rounding: the card 1200 x 630, its drawing's area
    1092 x 492 above an 84px foot, the plate's hairline 3px in), the poster
    placed behind a box `inner` px across. None when Skribl does not describe
    it (deleted or withheld since): the box keeps the ground a drawing waits
    on."""
    if not sid or not sk:
        return None
    w, h = int(sk.get("canvas_w") or 0), int(sk.get("canvas_h") or 0)
    if not (0 < w <= 8192 and 0 < h <= 8192):
        w, h = 1092, 492
    sc = min(1092 / w, 492 / h)
    dw, dh = math.floor(w * sc + 0.5), math.floor(h * sc + 0.5)
    if min(dw, dh) < 13:
        dw, dh = 1092, 492
    x, y = math.floor((1200 - dw) / 2 + 0.5) + 3, math.floor((546 - dh) / 2 + 0.5) + 3
    cw, ch = dw - 6, dh - 6
    q = min(cw, ch)
    left = x + (cw - q) / 2
    top = min(max(y + 0.46 * ch - q / 2, y), y + ch - q)
    k = inner / q
    # THE SMALL ONE where it has the pixels (comments.still's rule): the
    # square at half the card's size, three pixels a point at `inner`.
    small = {"w": "s"} if q >= 6 * inner else {}
    return {"src": url_for(skribl_blueprint + ".skribl_poster", public_id=sid, **small),
            "size": f"{1200 * k:.2f}px auto", "at": f"{-left * k:.2f}px {-top * k:.2f}px"}


def listing(me, skribl_blueprint="skribl"):
    """(new rows, earlier rows) for `me`, newest first, as Activity shows
    them. Each row: {"kind" ("like" for likes, "follow" for follows), "new",
    "when" (the newest comment's, like's or follow's), "words" (that
    comment's), "people" (newest first, each once; a like row's newest two),
    "names" (their first names), "n" (how many people), "href", "pic"}."""
    from .drawback import on_words
    from .mutes import muted_ids
    since = as_utc(me.activity_seen_at) if getattr(me, "activity_seen_at", None) else None
    hidden = hidden_ids(me)
    # NOBODY YOU MUTED (mutes): their comments, answers, likes and follows.
    quiet = muted_ids(me)
    items = _read(me, hidden, quiet=quiet)
    liked = _likes(me, hidden | quiet, since)
    # REPOSTS AND QUOTES (reposts): nobody muted either, as likes.
    shared = _reposts(me, hidden | quiet, since)
    quoted = _quotes(me, hidden | quiet)
    # A COMMENT OR A REPLY OF THEIRS REPOSTED OR QUOTED (the comment thread,
    # step 3): the comments, where they show and their pictures, only while
    # their way up shows to `me` (chain_shown), as a reply to them would.
    shared_c = _comment_reposts(me, hidden | quiet, since)
    cids = sorted({g["comment_id"] for g in shared_c} | {q.quoted_comment_id for q, *_ in quoted if q.quoted_comment_id})
    said_c = {}
    if cids:
        from .comments import chain_shown
        got = {c.id: (c, pub, psk) for c, pub, psk in site().session().execute(
            sa.select(Comment, Post.public_id, Post.skribl_id).outerjoin(Post, Post.id == Comment.post_id)
            .where(Comment.id.in_(cids), Comment.gone.is_(None))).all()}
        ok = chain_shown([r[0] for r in got.values()], me)
        said_c = {cid: r for cid, r in got.items() if cid in ok and (r[0].drawing_id is not None or r[1] is not None)}
    # MENTIONS (mentions): nobody muted either, as comments.
    named = _mentions(me, hidden, quiet=quiet)
    # DRAW-BACKS: nobody muted either; their own drawing is the picture.
    drawn = _drawbacks(me, hidden | quiet)
    # MILESTONES: by the number's own rules, mutes or not (a number is everybody's).
    miles = _milestones(me)
    # A CHAIN (the answered moment): nobody muted either, anywhere on the way.
    chained = _chains(me, hidden | quiet)
    # QUIET THIS POST (quiet.py; the owner's "all yes" to Talking, mocked): a
    # post you quieted says nothing here, nor as a nudge (they are these
    # rows): its comments and replies, draw-backs, likes, reposts, quotes,
    # and the mentions of you in it or its comments.
    hush = quiet_post_ids(me)
    if hush:
        items = [r for r in items if r[0].post_id not in hush]
        liked = [g for g in liked if g.get("post_id") not in hush
                 and not (g.get("comment") is not None and g["comment"].post_id in hush)]
        shared = [g for g in shared if g.get("post_id") not in hush]
        quoted = [q for q in quoted if q[0].quoted_post_id not in hush]
        named = [r for r in named if not ((r[3] is not None and r[3].post_id in hush) or (r[2] is not None and r[2].id in hush))]
        drawn = [d for d in drawn if d[0].drawn_on_id not in hush]
        miles = [m for m in miles if m[0].id not in hush]
        chained = [c for c in chained if c[2].id not in hush]
    drawings = ([r[0].drawing_id for r in items if r[0].drawing_id] + [g["drawing_id"] for g in liked if g["drawing_id"]]
                + [g["comment"].drawing_id for g in liked if g.get("comment") is not None and g["comment"].drawing_id]
                + [q.quoted_drawing_id for q, *_ in quoted if q.quoted_drawing_id]
                + [r[0].drawing_id for r in said_c.values() if r[0].drawing_id]
                + [r[3].drawing_id for r in named if r[3] is not None and r[3].drawing_id])
    pics = {r[0].id: (r[0].skribl_id or r[3] or r[0].drawing_id) for r in items}
    # A quote's small picture: its own drawing, else what it quotes (a
    # comment's own drawing, else what that is on).
    def cpic(cid):
        c, _pub, psk = said_c.get(cid, (None, None, None))
        return (c.skribl_id or psk or c.drawing_id) if c is not None else None
    qpics = {q.id: (q.skribl_id or osid or q.quoted_drawing_id or cpic(q.quoted_comment_id)) for q, _, _, osid in quoted}
    rpics = {g["comment_id"]: cpic(g["comment_id"]) for g in shared_c}
    # A mention's: the comment's own drawing, else what it is on; a post's own,
    # else what it quotes.
    mpics = {r[0].id: ((r[3].skribl_id or r[5] or r[3].drawing_id) if r[3] is not None
                       else (r[2].skribl_id or r[6] or r[2].quoted_drawing_id)) for r in named}
    sk = _described(me, drawings + list(pics.values()) + [g["skribl_id"] for g in liked]
                    + [g["skribl_id"] for g in shared] + list(qpics.values()) + list(mpics.values())
                    + list(rpics.values()) + [d.skribl_id for d, _ in drawn if d.skribl_id]
                    + [m.skribl_id for m, _, _ in miles if m.skribl_id]
                    + [p.skribl_id for p, *_ in chained if p.skribl_id])
    shown = _drawings_shown(me, drawings, sk)

    def page(post_public, drawing_id):
        return (url_for("social.post_page", public_id=post_public) if post_public is not None
                else url_for("social.bloob_page", skribl_id=drawing_id))
    # WHERE A COMMENT SHOWS (the comment thread): a comment on its post's or
    # its drawing's page, a reply on the page of what it answers.
    from .comments import landing
    lands = landing([(r[0], r[2]) for r in items] + [(r[3], r[4]) for r in named if r[3] is not None]
                    + [(g["comment"], g["post_public"]) for g in liked if g.get("comment") is not None]
                    + [(r[0], r[1]) for r in said_c.values()])

    sections = ([], [])
    groups = {}
    # The quotes that are rows already, for a mention in one to say nothing
    # twice (mentions).
    rowed = {}
    for c, who, post_public, _ in items:
        if c.drawing_id is not None and c.drawing_id not in shown:
            continue
        new = since is None or as_utc(c.created_at) > since
        at = 0 if new else 1
        kind = _kind(c, me)
        # GROUPED SINCE YOU LAST LOOKED: Earlier is a row for each, as it was said.
        key = _key(kind, c) if new else ("one", c.id)
        row = groups.get(key)
        if row is None:
            row = {"kind": kind, "new": new, "when": c.created_at, "words": c.words, "people": [], "names": [],
                   "href": lands.get(c.id) or page(post_public, c.drawing_id) + "#c-" + c.public_id,
                   "pic": _pic(pics[c.id], sk.get(pics[c.id]), skribl_blueprint)}
            groups[key] = row
            sections[at].append(row)
        if all(p.id != who.id for p in row["people"]):
            row["people"].append(who)
            row["names"].append(first_name(who.display_name))
    for row in groups.values():
        row["n"] = len(row["people"])
    # LIKES: a row a post, since you last looked and before; they open "Liked by…".
    # ON A COMMENT (the comment thread, step 2): a row a comment, "liked your
    # comment", its words under it, opening it where it shows (landing()).
    for g in liked:
        c = g.get("comment")
        if c is not None:
            if c.drawing_id is not None and c.drawing_id not in shown:
                continue
            href, words, kind = lands.get(c.id), c.words or None, "like_comment"
            if href is None:
                continue
        else:
            if g["drawing_id"] is not None and g["drawing_id"] not in shown:
                continue
            href, words, kind = page(g["post_public"], g["drawing_id"]) + "#liked", None, "like"
        sections[0 if g["new"] else 1].append({
            "kind": kind, "new": g["new"], "when": g["at"], "words": words, "people": g["people"],
            "names": [first_name(p.display_name) for p in g["people"]], "n": g["n"],
            "href": href, "pic": _pic(g["skribl_id"], sk.get(g["skribl_id"]), skribl_blueprint)})
    # REPOSTS: a row a post, since you last looked and before, as likes; they open the post.
    for g in shared:
        sections[0 if g["new"] else 1].append({
            "kind": "repost", "new": g["new"], "when": g["at"], "words": None, "people": g["people"],
            "names": [first_name(p.display_name) for p in g["people"]], "n": g["n"],
            "href": url_for("social.post_page", public_id=g["post_public"]),
            "pic": _pic(g["skribl_id"], sk.get(g["skribl_id"]), skribl_blueprint)})
    # A COMMENT'S REPOSTS (step 3): a row a comment, as a post's, its words
    # under it, opening it where it shows.
    for g in shared_c:
        c = said_c.get(g["comment_id"], (None,))[0]
        if c is None or (c.drawing_id is not None and c.drawing_id not in shown) or lands.get(c.id) is None:
            continue
        sections[0 if g["new"] else 1].append({
            "kind": "repost_comment", "new": g["new"], "when": g["at"], "words": c.words or None,
            "people": g["people"], "names": [first_name(p.display_name) for p in g["people"]], "n": g["n"],
            "href": lands[c.id], "pic": _pic(rpics[c.id], sk.get(rpics[c.id]), skribl_blueprint)})
    # QUOTES: a row each, their words under it; they open the quote.
    for q, who, opublic, _ in quoted:
        if q.quoted_drawing_id is not None and q.quoted_drawing_id not in shown:
            continue
        if q.quoted_comment_id is not None:
            # A comment's (step 3): while it shows to them.
            c = said_c.get(q.quoted_comment_id, (None,))[0]
            if c is None or (c.drawing_id is not None and c.drawing_id not in shown):
                continue
        new = since is None or as_utc(q.created_at) > since
        row = rowed[q.id] = {
            "kind": "quote_comment" if q.quoted_comment_id is not None else "quote", "new": new,
            "when": q.created_at, "words": q.words or None, "people": [who],
            "names": [first_name(who.display_name)], "n": 1,
            "href": url_for("social.post_page", public_id=q.public_id),
            "pic": _pic(qpics[q.id], sk.get(qpics[q.id]), skribl_blueprint)}
        sections[0 if new else 1].append(row)
    # MENTIONS: a row each (each has its words), "Rook mentioned you", their
    # words under it; to the post, or to the comment on its page. ONE ROW,
    # NOT TWO: a comment on what you own or answering you is a comment's row
    # already, by the same rules, and says it; a quote of what you made that
    # is a row says it too (and lights the dot, as the mention in it does).
    for m, who, mpost, mc, cpublic, _, _ in named:
        if mc is not None:
            if me.id in (mc.owner_id, mc.to_person_id) or (mc.drawing_id is not None and mc.drawing_id not in shown):
                continue
            href = lands.get(mc.id) or page(cpublic, mc.drawing_id) + "#c-" + mc.public_id
            words = mc.words
        else:
            if mpost.id in rowed:
                rowed[mpost.id]["mentioned"] = True
                continue
            href = url_for("social.post_page", public_id=mpost.public_id)
            words = mpost.words
        new = since is None or as_utc(m.created_at) > since
        sections[0 if new else 1].append({
            "kind": "mention", "new": new, "when": m.created_at, "words": words or None, "people": [who],
            "names": [first_name(who.display_name)], "n": 1, "href": href,
            "pic": _pic(mpics[m.id], sk.get(mpics[m.id]), skribl_blueprint)})
    # DRAW-BACKS: a row each, "Theo drew back on your drawing" ("on your
    # Bloob", where it answers words), their words under it; they open the draw-back, which plays yours and then theirs.
    for d, who in drawn:
        new = since is None or as_utc(d.created_at) > since
        sections[0 if new else 1].append({
            "kind": "drawback", "new": new, "when": d.created_at, "words": d.words or None, "people": [who],
            "names": [first_name(who.display_name)], "n": 1,
            "href": url_for("social.post_page", public_id=d.public_id),
            "pic": _pic(d.skribl_id, sk.get(d.skribl_id), skribl_blueprint) if d.skribl_id else None,
            "post": d, "what": "Bloob" if on_words(d) else "drawing"})
    # A CHAIN: since you last looked one row a chain (the post of yours at its
    # top), "Kit and 3 others drew back on the chain you started", the newest
    # in front; before, one row a chain as well. It opens the newest.
    chains = {}
    for p, who, top, started in chained:
        new = since is None or as_utc(p.created_at) > since
        row = chains.get((new, top.id))
        if row is None:
            row = chains[(new, top.id)] = {
                "kind": "chain_started" if started else "chain_in", "new": new, "when": p.created_at,
                "words": p.words or None, "people": [], "names": [], "n": 0,
                "href": url_for("social.post_page", public_id=p.public_id),
                "pic": _pic(p.skribl_id, sk.get(p.skribl_id), skribl_blueprint) if p.skribl_id else None}
        if all(x.id != who.id for x in row["people"]):
            row["people"].append(who)
            row["names"].append(first_name(who.display_name))
            row["n"] += 1
    for row in chains.values():
        sections[0 if row["new"] else 1].append(row)
    # MILESTONES: "Your drawing has been drawn back on 25 times", its words and
    # its picture; it opens the drawing's page of every draw-back. New as the
    # draw-back that made it is new.
    for m, at_n, at in miles:
        new = since is None or as_utc(at) > since
        sections[0 if new else 1].append({
            "kind": "milestone", "new": new, "when": at, "words": m.words or None, "people": [], "names": [],
            "n": at_n, "what": "Bloob" if (sk.get(m.skribl_id) or {}).get("front") else "drawing", "href": url_for("social.post_backs", public_id=m.public_id),
            "pic": _pic(m.skribl_id, sk.get(m.skribl_id), skribl_blueprint) if m.skribl_id else None})
    # FOLLOWS: since you last looked one row, before a row a day; they open
    # their page, or several, who follows you.
    from .accounts import profile_url
    for row in _follows(me, hidden | quiet, since, profile_url(me.handle)):
        sections[0 if row["new"] else 1].append(row)
    for rows in sections:
        rows.sort(key=lambda r: as_utc(r["when"]), reverse=True)
    return sections


# ---- the page ------------------------------------------------------------------

def register(bp, skribl_blueprint="skribl"):
    """Add Activity's page to the site's blueprint."""

    @bp.get("/activity")
    @_rests()
    def activity():
        """Activity: who followed you, liked your posts or said something on them, who answered and who mentioned you."""
        me = current_person()
        if me is None:
            return redirect(url_for("social.signin", next=request.path), 303)
        # SEEN IS OPENING IT. The time is taken before the list is read, so a
        # comment made meanwhile is still new next time.
        now = utcnow()
        fresh, earlier = listing(me, skribl_blueprint)
        # A DRAW-BACK PLAYS IN PLACE (the answered moment, the owner's A):
        # the newest draw-back rows carry their own card, Home's, read as
        # Home reads it (posts.cards), its player under the row when asked.
        from .posts import _entry, cards
        backs = [r for r in fresh + earlier if r["kind"] == "drawback" and r.get("post") is not None][:PLAY_IN_PLACE]
        if backs:
            for r, c in zip(backs, cards([_entry(r["post"], r["people"][0]) for r in backs], me, words=False, aligned=True)):
                if c and c.get("sk"):
                    r["card"] = c
        first = _the_first(me, fresh)
        sess = site().session()
        sess.execute(sa.update(Person).where(Person.id == me.id).values(activity_seen_at=now))
        sess.flush()
        # The rail's dot (a desk) fades as they look, where there was one: a
        # like (a comment's too), a follow, a repost or a quote never lit it.
        g.social_activity_dot = ("going" if any(r["kind"] not in QUIET_KINDS
                                                 or r.get("mentioned") for r in fresh) else None)
        return _page("activity.html", here="activity", fresh=[r for r in fresh if r is not first], earlier=earlier, first=first, says_of=says_of)

    return bp
