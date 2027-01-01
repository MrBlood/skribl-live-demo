"""A person who leaves: everything Skribl keeps for one author, taken away in
one go (delete_author), for a host whose person deletes their account.

    from skribl import author_skribls, delete_author

    in_no_post = ...   # author_skribls(user.id), less what your rows show
    ...                # the person says yes; your rows let go of theirs
    delete_author(user.id)
    db.session.delete(user)
    db.session.commit()            # all of it, or none of it

WHY IT IS HERE (Dec 16, the Skribl site's delete page, B: the owner's "All
yes", "Nothing of yours is left behind"). Until then a host could take a
person's drawings away one at a time (delete_post) and a draft once it had
become a post (drop_draft), and nothing took an author's all: the site's
delete page said their other drawings and drafts stayed. Skribl alone knows
everything it keeps for an author, so the one call that takes it is
Skribl's, and a table it keeps for authors later is taken here, in one place.

ITS OWN MODULE because it reaches the drafts, the posts and the kept papers
together, and those modules import one another (drafts, wrapping, deletion,
yourpapers): nothing of Skribl's imports this one, so it can import them all.

THE TRANSACTION IS THE HOST'S, as everywhere: it flushes and never commits,
so the host's own rows and these go together, or neither does. And it goes
through delete_post's own steps for each drawing, never a second way to
delete one (skribl/deletion.py, "WHAT THIS IS NOT"): its media rows, its
reports, its pictures and its paper go as they do for one taken back alone;
the bytes are the sweeper's. docs/INTEGRATION.md, "A person who leaves".
"""
from .deletion import _drop_row, delete_post
from .models import SkriblDraft, SkriblPaper, SkriblPost, normalise_user_id, session
from .yourpapers import your_papers_ready


def hold_author(author_id):
    """BEFORE THE FIRST OF MANY IS TAKEN BACK, ALL OF THEM ARE IN HAND: every skribl
    of this author's, its row taken until the host's transaction ends. Call it first
    where a person leaves and their drawings go one after another, through
    delete_post here and there and delete_author at the end (the Skribl site's
    accounts.delete_person); delete_author calls it itself.

    Taken as each was reached, a play of the second could have its row, and want the
    song the first had just let go, which this transaction still has: each waits for
    the other, and the whole of somebody's leaving is refused (the cold read, Jan 1:
    eight times in sixteen). Newest versions first and then the earlier ones, as a
    change takes them (deletion.take_newest). Answers how many it has."""
    if author_id is None:
        raise ValueError("hold_author takes one author's own: name the author")
    return len(session().query(SkriblPost.id).filter(SkriblPost.user_id == normalise_user_id(author_id))
               .order_by(SkriblPost.replaced_by.is_not(None), SkriblPost.id).with_for_update().all())


def delete_author(author_id):
    """EVERYTHING SKRIBL KEEPS FOR ONE AUTHOR, taken away in one go: every
    skribl they made, at every visibility, each through delete_post's own
    steps (its earlier versions, media rows, reports, pictures and paper go
    with it; the bytes are the sweeper's), every draft they saved, and every
    paper they drew and kept. By the id the host hands Skribl for the
    person; None is refused (ValueError): nobody's everything is not a thing
    to take. Call it after the host's own rows that hold a drawing of theirs
    have let go of it. Answers how many went: {"skribls", "drafts",
    "papers"}. Flushes; never commits: the host's rows and these go
    together, or neither does."""
    if author_id is None:
        raise ValueError("delete_author takes one author's own: name the author")
    owner = normalise_user_id(author_id)
    s = session()
    gone = {"skribls": 0, "drafts": 0, "papers": 0}
    hold_author(author_id)
    # The newest of each: delete_post takes the versions before it along.
    for (public_id,) in (s.query(SkriblPost.public_id)
                         .filter(SkriblPost.user_id == owner, SkriblPost.replaced_by.is_(None)).all()):
        delete_post(public_id, author_id=author_id)
        gone["skribls"] += 1
    # One still standing (a version whose newest went some other way) is
    # theirs all the same.
    for post in s.query(SkriblPost).filter(SkriblPost.user_id == owner).all():
        _drop_row(post)
    for draft in s.query(SkriblDraft).filter(SkriblDraft.user_id == owner).all():
        s.delete(draft)
        gone["drafts"] += 1
    if your_papers_ready():
        for paper in s.query(SkriblPaper).filter(SkriblPaper.user_id == owner).all():
            s.delete(paper)
            gone["papers"] += 1
    s.flush()
    return gone
