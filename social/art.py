"""THE THIRD DOOR GOES (the map, part three, step 2c; docs/SOCIAL-SITE.md
sections 81 and 83): every drawing shown outside a post that everybody can
see becomes an art post, its hearts, comments, bookmarks and quotes with it.
A drawing then has two faces, its player and its post, and its old page
(/b/<id>) goes on to its post (posts.bloob_page, as it always did for
a post's drawing).

WHICH: the Gallery's own drawings shown outside a post (gallery._reads): a
skribl one of the site's people shared, public in Skribl, in no post, never a
face or a comment's drawing (a drawn letter is in no listing). THOSE KEPT TO
THEIR LINK (the Pad's own share without its gallery tick, or one its maker
hid with the eye) are their maker's alone on the site, and stay so: nothing
here shows anybody what its maker kept to a link (Cal's reading, until the
owner says otherwise). One its maker's eye shows in the Gallery is waiting
like any other, and the next start makes it art.

HOW: as its maker would post it with the composer's Yours (posts._post_older),
with no words and marked art, in one transaction: the post's row naming that
skribl, AT THE MOMENT THE DRAWING WAS MADE (Home holds it where it always
stood, and nothing jumps to anybody's top), then the drawing's hearts,
comments, bookmarks and quotes moved onto it. Its maker's own defaults for
who may draw back and quote, as a new post of theirs. Nothing changes in
Skribl: its title (the art's), caption and visibility stay its own. A comment
from before stays, to read; an art post takes no new words (comments.On.quiet).

WHEN: `flask social art --write` (cli.py), a batch at a time, each committed,
so it can stop and start again; gunicorn.conf.py runs it once each start,
after the site's chain and the people's words. Without --write it only says
how many are waiting.

THROUGH SKRIBL'S SEAMS ONLY: shared_skribls and read_payload (documented
names, verify_social section 8).
"""
import sqlalchemy as sa

from .models import PERSON_PREFIX, Person, Post, as_utc, new_public_id


def waiting(limit=None):
    """THE DRAWINGS SHOWN OUTSIDE A POST THAT EVERYBODY CAN SEE, oldest first,
    as a query of (skribl id, when it was made, its maker, its title): Skribl's shared
    ones (public), joined to the site's people, in no post, never a comment's
    drawing or a face, as the Gallery reads them (gallery._reads)."""
    from skribl import shared_skribls
    from .models import Comment
    shared = shared_skribls(author_prefix=PERSON_PREFIX)
    q = (sa.select(shared.c.skribl_id, shared.c.created_at, Person, shared.c.title)
         .select_from(shared).join(Person, Person.public_id == shared.c.user_id)
         .where(~sa.exists().where(Post.skribl_id == shared.c.skribl_id),
                ~sa.exists().where(Comment.skribl_id == shared.c.skribl_id),
                sa.or_(Person.face_id.is_(None), Person.face_id != shared.c.skribl_id))
         .order_by(shared.c.created_at, shared.c.skribl_id))
    return q.limit(limit) if limit is not None else q


def adopt(sess, sid, who, made=None, title=None):
    """One drawing shown outside a post, `sid`, made by `who` at `made`, as an
    art post (HOW, above), under the drawing's lock (posts.drawing_lock), so a
    heart or a quote that meets it waits and then lands on the post; `title`
    is Skribl's (asked of Skribl when not given), kept on the post for Search
    as the art's own (posts.art_title: "Untitled" for none). The new post, or
    None when a post holds the drawing already (posted a moment ago), or it has gone. The
    caller commits."""
    from skribl import describe_posts, read_payload
    from .bookmarks import move_drawing_bookmarks
    from .comments import move_drawing_comments
    from .drawback import drawable
    from .likes import move_drawing_likes
    from .posts import art_title, drawing_lock
    from .reposts import move_drawing_quotes
    drawing_lock(sid)
    if sess.execute(sa.select(Post.id).where(Post.skribl_id == sid)).first() is not None:
        return None
    kept = read_payload(sid, viewer_id=who.public_id)
    if kept is None:      # (deleted while this waited for its lock: a post with no drawing in it)
        return None
    if title is None:
        title = (describe_posts([sid], viewer_id=who.public_id).get(sid) or {}).get("title")
    by = who.new_drawback_by
    row = Post(public_id=new_public_id(8), person_id=who.id, words="", skribl_id=sid, is_art=True,
               title=art_title({"title": title}),
               undrawable=drawable(kept),
               drawback_by=None if by in (None, "everyone") else by, quote_by=getattr(who, "new_quote_by", None),
               # Who can comment (B06) rides along unseen: an art post takes no words.
               comment_by=getattr(who, "new_comment_by", None),
               **({"created_at": as_utc(made)} if made is not None else {}))
    sess.add(row)
    sess.flush()
    move_drawing_comments(sid, row.id)
    move_drawing_likes(sid, row.id)
    move_drawing_bookmarks(sid, row.id)
    move_drawing_quotes(sid, row.id)
    sess.flush()
    return row


def count(sess):
    """How many are waiting."""
    return sess.execute(sa.select(sa.func.count()).select_from(waiting().subquery())).scalar() or 0


def untitled(limit=None):
    """ART POSTS FROM BEFORE THEIR TITLE WAS KEPT ON THEM (Post.title, Dec 8:
    Search could not find them by it), oldest first, with their makers."""
    q = (sa.select(Post, Person).join(Person, Person.id == Post.person_id)
         .where(Post.is_art.is_(True), Post.title.is_(None)).order_by(Post.id))
    return q.limit(limit) if limit is not None else q


def titles_waiting(sess):
    """How many art posts wait for their title."""
    return sess.execute(sa.select(sa.func.count()).select_from(untitled().subquery())).scalar() or 0


def fill(sess, batch=50, limit=None, write=False):
    """THE BACKFILL (WHEN, above): (how many became art posts, how many are
    still waiting, how many art posts were given their title for Search).
    Without `write`, nothing changes: (0, how many wait, 0). Each batch is
    committed, so what was done is kept if a later one fails. THE TITLES:
    an art post from before Post.title gets its drawing's, as Skribl
    describes it to its maker ("Untitled" for none, or for a drawing Skribl
    no longer has)."""
    if not write:
        return 0, count(sess), 0
    from skribl import describe_posts
    from .posts import art_title
    done = 0
    while limit is None or done < limit:
        n = batch if limit is None else min(batch, limit - done)
        rows = sess.execute(waiting(n)).all()
        for sid, made, who, title in rows:
            if adopt(sess, sid, who, made, title) is not None:
                done += 1
        sess.commit()
        if len(rows) < n:
            break
    titled = 0
    while True:
        rows = sess.execute(untitled(batch)).all()
        for post, who in rows:
            post.title = art_title(describe_posts([post.skribl_id], viewer_id=who.public_id).get(post.skribl_id))
            titled += 1
        sess.commit()
        if len(rows) < batch:
            break
    return done, count(sess), titled
