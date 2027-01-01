"""The Gallery of everyone (docs/SOCIAL-SITE.md section 16, step 3; the
owner's "Your picks are great" to the Gallery mock, Nov 13), and since the
owner's "I thought gallery was only skribls (pad or flip)?" (Nov 14, "Yes,
your picks") the Gallery of every skribl: every drawing and Flip the site's
people shared, in a post or not, two across on a phone and three on a desk,
each tile one link: a post's to its post, one shown outside a post to its
own page (/b/<id>).

    /explore            the Gallery: Following | Everyone on top (signed in:
                        Home's own pill; signed out, as Home, none), New and
                        Hot and a search under it, then the tiles, newest
                        first, and Load more.
    /explore/more       a page of it as its tiles (JSON {html, next}): the
                        next one (?before=, Load more), or the first of a new
                        pick (?show=, ?sort=, ?q=), with its People section
                        ({people}, finding people) for a new pick.
    /explore?q=..&who=people, /explore/more?q=..&who=people
                        SEE ALL (finding people, people.py): the people a
                        search finds, alone, twenty a page, Load more.

EVERY SKRIBL OF THE SITE'S PEOPLE. A post is words (maybe none) and one
drawing or Flip; a drawing shown outside a post (the Pad's own "Show in the
Skribls gallery", or anything shared before posts) is the same tile, opening
its own page. Never a face, a comment's drawing, or a drawing kept link-only
(none of them is shared in the gallery), nor one by somebody not on the site
(Skribl's own /gallery keeps those). TWO READS, ONE ORDER: the site's own
posts, on their indexes, and the drawings shown outside them, through
Skribl's shared_skribls() (a subquery of the shared ones, read beside the
site's own people, never a query of Skribl's tables), each a page long and in
the same order, merged here into one page; so New and Hot hold both kinds,
and Load more walks both by one cursor. Skribl is asked only what a tile
shows of a drawing (describe_posts, through posts.cards) and, under Hot, its
plays.

HIDDEN FROM THE GALLERY by its maker (the eye on their own Gallery tab, the
owner's "Yes, the eye in view", Nov 14): a post's drawing by the site's own
flag on the post (Post.gallery_hidden_at; the post stays on Home and in their
Posts), one shown outside a post by its Skribl visibility (public "In the
gallery", unlisted "Link only"). Out of the Gallery of everyone, the first
visit and their Gallery as anybody else sees it; in their own, faded, with
the crossed eye (tiles(..., eye=True)).

WHO IS IN IT, as Home's lists (posts.feed_page): nobody a block hides either
way and nobody muted, in both reads, so its pages stay whole; Following is
the people you follow and you, Everyone everybody. TAKEN DOWN IS OUT for
everybody, its maker too: a post or a person taken down, and a drawing
Skribl withholds or no longer has. The Gallery is the site's public wall;
its maker still sees it, with the note, on Home and on its own page.

NEW is newest first, by Home's own cursor (it names no internal id: a post's
address or a drawing's). HOT is plays in the last seven days, most first,
the newest first among equals, as Skribl's gallery's Hot
(skribl.recent_plays, a subquery joined to both reads); its cursor holds the
moment the first page was ranked at, so one scroll-through is one order.
SEARCH is a post's words, a drawing's title, and its maker's name and
@handle. AND IT FINDS PEOPLE (the map, part two, item 5; the owner's "All
yes" on the finding-people mock, Nov 15): with a search, a People section
comes first, up to three people whose name (any word of it) or @handle
starts with it, the people you follow first, then "See all" when there are
more (people.py); then the drawings, as before. Following | Everyone and
New | Hot change the drawings alone.

THROUGH SKRIBL'S SEAMS ONLY: shared_skribls, recent_plays and describe_posts
(documented names, verify_social section 8), the poster's own address, the
face player's macro. Reads only: nothing here writes (the eye's routes are
posts.py's).
"""
import base64
import itertools
import math
from datetime import datetime, timezone

import sqlalchemy as sa
from flask import jsonify, render_template, request, url_for

from .accounts import _rests
from .models import PERSON_PREFIX, Person, Post, as_utc
from .posts import UNTITLED
from .security import csrf_token, current_person, site

#: A page of tiles: twelve rows of two on a phone, eight of three on a desk.
PAGE = 24

#: The most a search may say, as Skribl's gallery's box (its maxlength).
Q_MAX = 80

SHOWS = ("following", "everyone")
SORTS = ("new", "hot", "moving")
#: ONE SLIDER OF FOUR (Draw-backs on Home, round two: the owner's "One slider of
#: four", Nov 29): Following | Everyone | Hot | Moving, the Gallery's who and
#: its order in one pill; signed out, Everyone | Hot | Moving. Following and
#: Everyone are newest first; Hot and Moving are everyone's.
PICKS = ("following", "everyone", "hot", "moving")


def pick_of(show, sort):
    """The one slider's choice for a (show, sort): Hot or Moving by the order,
    else who."""
    return sort if sort in ("hot", "moving") else show

#: How a Hot cursor starts: a New one (Home's) is a base64 word, with no dot.
_HOT = "h."


def wants(args, me):
    """(show, sort, q) as the address asks for them, made safe: Following
    only for somebody signed in, Everyone otherwise; New unless Hot or
    Moving, which are everyone's; the search's spaces tidied, at most Q_MAX
    characters."""
    show = args.get("show")
    show = show if (show in SHOWS and me is not None) else "everyone"
    sort = args.get("sort")
    sort = sort if sort in SORTS else "new"
    if sort != "new":
        show = "everyone"           # Hot and Moving are everyone's (the one slider)
    q = " ".join(str(args.get("q") or "").split())[:Q_MAX]
    return show, sort, q


def who_wants(args, q, posts=False):
    """SEE ALL (finding people): "people" when the address asks for the people
    a search finds alone (?who=people) and there is a search; on Search
    (`posts`), "posts" for its posts of words alone (?who=posts: B13) and
    "bloobs" for what drawings say on their backs (?who=bloobs); else
    nothing, the Gallery."""
    who = args.get("who")
    return who if q and (who == "people" or (posts and who in ("posts", "bloobs"))) else ""


def _signin_here():
    """Sign in, coming back to this very page (Follow's sheet, signed out)."""
    qs = request.query_string.decode("utf-8", "replace")
    return url_for("social.signin", next=request.path + ("?" + qs if qs else ""))


def _holds(q, *words):
    """That a drawing's or a post's `words`, or its maker's name or @handle,
    hold `q`, whatever its capitals and its accents (Skribl's any_accent; the
    owner's "All yes", Dec 29: "let Search ignore accents")."""
    from skribl import any_accent
    said, handle = any_accent(q), any_accent(q[1:] if q.startswith("@") else q)
    return sa.or_(*(w.regexp_match(said) for w in words), Person.display_name.regexp_match(said), Person.handle.regexp_match(handle))


def _us(when):
    return int(as_utc(when).timestamp() * 1_000_000)


def _at(us):
    return datetime.fromtimestamp(int(us) / 1_000_000, tz=timezone.utc)


def _hot_cursor(n, entry, as_of):
    """Where a page of Hot ended: its plays, its time, which tile (a post's
    address or a drawing's, p or s first, as Home's cursor names a card), and
    the moment it was ranked at."""
    raw = f"{int(n)}|{_us(entry['at'])}|{entry['key']}|{_us(as_of)}"
    return _HOT + base64.urlsafe_b64encode(raw.encode()).rstrip(b"=").decode()


def _hot_uncursor(text):
    """(plays, time, tile, the moment ranked at), or None. A cursor from before
    the Gallery held drawings outside posts names a post's address alone (11
    letters): it is a post's."""
    try:
        body = text[len(_HOT):]
        raw = base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)).decode()
        n, us, key, of = raw.split("|")
        if not (key and len(key) <= 24):
            return None
        if not (len(key) == 12 and key[0] in "ps"):
            key = "p" + key
        return int(n), _at(us), key, _at(of)
    except (ValueError, TypeError, UnicodeDecodeError, OverflowError, OSError):
        return None


def _after(when_col, id_col, kind, at):
    """The rows of one read (`kind`, "p" or "s") that come after the tile a
    cursor names, newest first: older, or at that very moment and after it.
    Home's order: at one moment a drawing shown outside a post comes before
    the posts (p < s), so a post's cursor leaves out every drawing of its
    moment and a drawing's keeps every post of it."""
    when, key = at
    if kind != key[0]:
        return when_col <= when if kind < key[0] else when_col < when
    return sa.or_(when_col < when, sa.and_(when_col == when, id_col < key[1:]))


def _reads(viewer, show="everyone", q="", person=None, mine=False, art=True):
    """The two reads a page of the Gallery is made of, each before its order
    and its page: (posts, drawings, the drawings' columns). THE POSTS, the
    site's own, with their makers; THE DRAWINGS SHOWN OUTSIDE A POST, through
    Skribl's shared_skribls(), with their makers, the site's people: never a
    post's drawing (a post shows it), a face or a comment's drawing.

    Both alike: nobody a block hides either way, nobody `viewer` muted (a
    list of everybody's; one person's page is what they went to, and keeps
    them), nobody taken down; Following, the people `viewer` follows and
    theirs; a search, its words in the post's words or the drawing's title,
    or the maker's name or @handle. ONE PERSON'S (`person`, their Gallery
    tab): theirs alone. What is HIDDEN FROM THE GALLERY (a post's flag, a
    drawing kept link-only) is out, but for its maker on their own (`mine`),
    who sees it faded with the eye.

    THE GALLERY IS ART (the map, part three, step 3: the owner's "all yes,
    go", Dec 8; docs/SOCIAL-SITE.md section 85): with `art` (every Gallery:
    everyone's, a person's tab, the first visit's), the posts read is art
    posts alone; a post with words, a quote and a draw-back live on Home and
    in a person's Posts. The drawings shown outside a post are art waiting to
    be made so (art.py, at the next start), and stay. SEARCH is no Gallery
    (art=False): every drawing, as before."""
    from skribl import shared_skribls
    from .follows import followed_ids
    from .models import Comment
    from .mutes import muted_ids
    from .safety import hidden_ids
    hidden = hidden_ids(viewer) | (muted_ids(viewer) if person is None else frozenset())

    def theirs(sel, *words):
        sel = sel.where(Person.taken_down_at.is_(None))
        if hidden:
            sel = sel.where(Person.id.notin_(sorted(hidden)))
        if show == "following" and viewer is not None and person is None:
            sel = sel.where(sa.or_(Person.id.in_(followed_ids(viewer)), Person.id == viewer.id))
        if q:
            sel = sel.where(_holds(q, *words))
        return sel

    # A post's tile is its drawing: a quote of words alone has none (reposts).
    posts = (sa.select(Post, Person).join(Person, Post.person_id == Person.id)
             .where(Post.taken_down_at.is_(None), Post.skribl_id.isnot(None)))
    if not mine:
        posts = posts.where(Post.gallery_hidden_at.is_(None))
    if person is not None:
        posts = posts.where(Post.person_id == person.id)
    if art:
        posts = posts.where(Post.is_art.is_(True))
    # An art post's title too (Post.title, the site's copy: it has no words).
    posts = theirs(posts, Post.words, Post.title)

    shared = (shared_skribls(author=person.public_id, link_only=mine) if person is not None
              else shared_skribls(author_prefix=PERSON_PREFIX))
    # Skribl's stand-in for no title is no words to search.
    title = sa.case((shared.c.title == "Untitled Skribl", ""), else_=shared.c.title)
    drawings = (sa.select(shared.c.skribl_id, shared.c.created_at, shared.c.visibility, Person)
                .select_from(shared).join(Person, Person.public_id == shared.c.user_id)
                .where(~sa.exists().where(Post.skribl_id == shared.c.skribl_id),
                       ~sa.exists().where(Comment.skribl_id == shared.c.skribl_id),
                       sa.or_(Person.face_id.is_(None), Person.face_id != shared.c.skribl_id)))
    drawings = theirs(drawings, title)
    return posts, drawings, shared.c


def gallery_skribls():
    """THE GALLERY'S DRAWINGS, FOR SKRIBL'S OWN (the map, part three, decision
    9; docs/SOCIAL-SITE.md section 86): the Skribl ids of what everybody's
    Gallery holds, read by the Gallery's own read for nobody in particular
    (_reads: its art, and the drawings shown outside a post waiting to be
    made art; nobody taken down; nothing hidden from the Gallery), as one
    select. app.py hands it to Skribl at the site's own addresses
    (skribl.set_gallery_source); the viewer's blocks and mutes are Skribl's
    feed filter's (app.py), as on every listing of Skribl's."""
    posts, drawings, d = _reads(None)
    return sa.union(posts.with_only_columns(Post.skribl_id),
                    drawings.with_only_columns(d.skribl_id))


def _read(viewer, show="everyone", sort="new", q="", before=None, limit=PAGE, person=None, mine=False, art=True, said=None):
    """A page of the Gallery: (entries, next cursor or None), newest first or
    Hot, both reads a page long in the same order, merged into one. Each
    entry as posts.cards() reads one: a post's (kind "p"), or a drawing shown
    outside a post (kind "s", its skribl's id and visibility; cards() asks
    Skribl the rest). A cursor names its own order (a Hot one starts "h.");
    one that cannot be read ends the list rather than starting it again.
    `said`, newest first: only the drawings in Skribl's search_bloobs, each
    entry with its words and whether they are just its maker's (found_bloobs)."""
    from .posts import _cursor, _entry, _uncursor, newest_first
    posts, drawings, d = _reads(viewer, show, q, person, mine, art)
    if said is not None:
        posts = posts.join(said, said.c.skribl_id == Post.skribl_id).add_columns(said.c.text, said.c.just_me)
        drawings = drawings.join(said, said.c.skribl_id == d.skribl_id).add_columns(said.c.text, said.c.just_me)
    sess = site().session()

    def drawing(row, hot=None):
        sid, made, vis, who = row[:4]
        return {"kind": "s", "at": as_utc(made), "key": "s" + sid, "sk": {"id": sid, "visibility": vis},
                "who": who, "hot": hot}

    if sort == "moving":
        # MOVING (the one slider's fourth): the posts drawn back on most in the
        # past seven days, by Home's own count (posts.moving_counts), in the
        # Gallery's own reads: a drawing shown outside a post has nobody's
        # draw-backs. One page of at most sixty, as on Home: a ranked list
        # never repeats or skips at a seam.
        from .posts import MOVING_MAX, moving_counts
        if before:
            return [], None
        counted = moving_counts(viewer)
        rows = sess.execute(posts.join(counted, counted.c.on == Post.id)
                            .order_by(counted.c.n.desc(), counted.c.last.desc(), Post.created_at.desc(),
                                      Post.public_id.desc()).limit(MOVING_MAX)).all()
        return [_entry(p, who) for p, who in rows], None
    if (before or "").startswith(_HOT) or (not before and sort == "hot"):
        from skribl import recent_plays
        at = _hot_uncursor(before) if before else None
        if before and at is None:
            return [], None
        as_of = at[3] if at else datetime.now(timezone.utc)
        plays = recent_plays(as_of=as_of)
        hot = sa.func.coalesce(plays.c.plays, 0)
        posts = (posts.add_columns(hot.label("hot")).outerjoin(plays, plays.c.skribl_id == Post.skribl_id)
                 .order_by(hot.desc(), Post.created_at.desc(), Post.public_id.desc()))
        drawings = (drawings.add_columns(hot.label("hot")).outerjoin(plays, plays.c.skribl_id == d.skribl_id)
                    .order_by(hot.desc(), d.created_at.desc(), d.skribl_id.desc()))
        if at:
            n, when, key, _ = at
            posts = posts.where(sa.or_(hot < n, sa.and_(hot == n, _after(Post.created_at, Post.public_id, "p", (when, key)))))
            drawings = drawings.where(sa.or_(hot < n, sa.and_(hot == n, _after(d.created_at, d.skribl_id, "s", (when, key)))))
        both = ([dict(_entry(p, who), hot=int(n_)) for p, who, n_ in sess.execute(posts.limit(limit + 1)).all()]
                + [drawing(r, int(r[4])) for r in sess.execute(drawings.limit(limit + 1)).all()])
        both.sort(key=lambda e: (e["hot"],) + newest_first(e), reverse=True)
        page_ = both[:limit]
        return page_, (_hot_cursor(page_[-1]["hot"], page_[-1], as_of) if (len(both) > limit and page_) else None)
    at = _uncursor(before) if before else None
    if before and at is None:
        return [], None
    posts = posts.order_by(Post.created_at.desc(), Post.public_id.desc())
    drawings = drawings.order_by(d.created_at.desc(), d.skribl_id.desc())
    if at:
        posts = posts.where(_after(Post.created_at, Post.public_id, "p", at))
        drawings = drawings.where(_after(d.created_at, d.skribl_id, "s", at))
    both = ([dict(_entry(r[0], r[1]), **({"said": tuple(r[2:])} if said is not None else {}))
             for r in sess.execute(posts.limit(limit + 1)).all()]
            + [dict(drawing(r), **({"said": tuple(r[4:])} if said is not None else {}))
               for r in sess.execute(drawings.limit(limit + 1)).all()])
    both.sort(key=newest_first, reverse=True)
    page_ = both[:limit]
    return page_, (_cursor(page_[-1]) if (len(both) > limit and page_) else None)


#: SEARCH FINDS POSTS OF WORDS (B13): how many its Posts section shows
#: before See all (the owner's "Yes to all", Dec 18, to its mock: two, so a
#: row of drawings still starts on a phone's first screen).
POSTS_SECTION = 2


def found_posts(viewer, q, before=None, limit=None):
    """SEARCH FINDS POSTS OF WORDS (B13: the owner's "Yes to all", Dec 18, to
    its mock's A): the posts with no drawing of their own (words alone, a
    quote of words among them) whose words, or whose maker's name or @handle,
    hold `q`, newest first, as Home's entries (posts.cards reads them), a
    page at a time by Home's cursor: (entries, next cursor or None). A post
    with a drawing is a tile among Search's drawings, as ever. Every rule
    Home's has: nothing taken down, nobody taken down, nobody a block hides
    either way and nobody `viewer` muted. A page is Home's (posts.PAGE)."""
    from .mutes import muted_ids
    from .posts import PAGE as HOME_PAGE, _cursor, _entry, _uncursor
    from .safety import hidden_ids
    if not q:
        return [], None
    limit = limit or HOME_PAGE
    hidden = hidden_ids(viewer) | muted_ids(viewer)
    sel = (sa.select(Post, Person).join(Person, Post.person_id == Person.id)
           .where(Post.taken_down_at.is_(None), Post.skribl_id.is_(None), Person.taken_down_at.is_(None),
                  _holds(q, Post.words))
           .order_by(Post.created_at.desc(), Post.public_id.desc()).limit(limit + 1))
    if hidden:
        sel = sel.where(Person.id.notin_(sorted(hidden)))
    if before:
        at = _uncursor(before)
        if at is None:
            return [], None
        sel = sel.where(_after(Post.created_at, Post.public_id, "p", at))
    rows = site().session().execute(sel).all()
    entries = [_entry(p, who) for p, who in rows[:limit]]
    return entries, (_cursor(entries[-1]) if len(rows) > limit and entries else None)


#: SEARCH FINDS WHAT A BLOOB SAYS (FUTURE.md 6az, step 5): how many its Bloobs
#: section shows before See all.
BLOOBS_SECTION = 2


def found_bloobs(viewer, q, before=None, limit=None):
    """SEARCH FINDS WHAT A BLOOB SAYS (FUTURE.md 6az, step 5: the owner's idea
    of Dec 19, a drawing's own words on the back of its paper): the drawings
    whose words hold `q`, newest first, (entries, next cursor or None), a page
    at a time by Home's cursor, in a post or not, as Search's drawings are
    read (_read) and by every rule they have: nothing taken down, nothing its
    maker hid from the Gallery, nobody a block hides either way and nobody
    `viewer` muted.

    NEVER ONE THAT IS JUST FOR ITS MAKER, EXCEPT TO ITS MAKER: that is Skribl's
    to say (search_bloobs), and it is asked as the person looking.

    By what they SAY and nothing else: a name finds its person, and what they
    drew, as ever."""
    from skribl import search_bloobs
    from .posts import PAGE as HOME_PAGE
    said = search_bloobs(q, viewer_id=viewer.public_id if viewer else None, link_only=True)
    return _read(viewer, before=before, limit=limit or HOME_PAGE, art=False, said=said)


def bloob_rows(entries, viewer, q):
    """What a found Bloob's row shows (_people.html bloob_row): the line of it
    that says `q` (Skribl's bloob_line), and under it the drawing it is on the
    back of, as that drawing's tile names it; where the row goes, the post's
    page, which opens on those words (?bloob=<where they stand>,
    posts.letters_at); and what it is called to a screen reader. JUST ITS
    MAKER'S says so on the row, so nobody has to wonder who else is shown it."""
    from skribl import bloob_line
    words = {e["post"].skribl_id if e["kind"] == "p" else e["sk"]["id"]: e["said"] for e in entries}
    out = []
    for t in tiles(entries, viewer):
        text, just_me = words[t["sk"]["id"]]
        line = bloob_line(text, q)
        whole = " ".join((line["before"] + line["said"] + line["after"]).split())
        on = f"{t['title']}, art by {t['name']}" if t["art"] else f"{t['name']}\u2019s {'Flip' if (t['sk'].get('kind') == 'flip') else 'drawing'}"
        out.append(dict(t, line=line, just_me=bool(just_me), open="{}?bloob={}-{}".format(t["url"], *(line["at"] or (0, 0))),
                        label=f"\u201c{whole}\u201d, on the back of {on}" + (". Just for you" if just_me else "")))
    return out


def page(viewer, show="everyone", sort="new", q="", before=None, limit=PAGE, art=True):
    """A page of the Gallery of everyone for `viewer`: (entries, next cursor
    or None), both kinds in one order (_read); art alone (`art`), but for
    Search's."""
    return _read(viewer, show, sort, q, before, limit, art=art)


def person_page(person, viewer, before=None, limit=PAGE):
    """A page of ONE PERSON'S GALLERY (their profile's Gallery tab, the map's
    step 4): every drawing and Flip they have shared, in a post or not,
    newest first, (entries, next cursor or None), as the Gallery of everyone
    reads them (_read) with one person in it: nobody a block hides either
    way, a mute changing nothing (their page is what the viewer went to). A
    face, a comment's drawing and what is taken down are never in it. What
    they hid from the Gallery is in it only for them (their own page, where
    the eye is), and so are their drawings kept link-only."""
    from .posts import _uncursor
    if before and (len(before) > 200 or _uncursor(before) is None):
        # A cursor that cannot be read ends the list, never starts it again.
        return [], None
    mine = viewer is not None and viewer.id == person.id
    return _read(viewer, "everyone", "new", "", before, limit, person=person, mine=mine)


def loose_page(person, before=None, limit=PAGE):
    """YOUR DRAWINGS NOT IN A POST (the composer's Yours, its Drawings; the
    owner's "Yes", Nov 14, one drawing, one conversation): every drawing and
    Flip `person` shared outside a post, newest first, the ones kept
    link-only too (the page is theirs alone), as their Gallery tab reads them
    (_reads, mine): never a post's drawing, a face, a comment's drawing or
    one taken down. (entries, next cursor or None), Home's own cursor; one
    that cannot be read ends the list."""
    from .posts import _cursor, _uncursor
    if before and (len(before) > 200 or _uncursor(before) is None):
        return [], None
    _, drawings, d = _reads(person, person=person, mine=True)
    q = drawings.order_by(d.created_at.desc(), d.skribl_id.desc())
    if before:
        q = q.where(_after(d.created_at, d.skribl_id, "s", _uncursor(before)))
    rows = site().session().execute(q.limit(limit + 1)).all()
    page_ = [{"kind": "s", "at": as_utc(made), "key": "s" + sid, "sk": {"id": sid, "visibility": vis}, "who": who}
             for sid, made, vis, who in (r[:4] for r in rows[:limit])]
    return page_, (_cursor(page_[-1]) if len(rows) > limit and page_ else None)


def loose_count(person):
    """HOW MANY OF `person`'S DRAWINGS ARE IN NO POST, for the page that
    deletes their account (B: the owner's "All yes", Dec 16): every skribl
    they made, at every visibility (Skribl's author_skribls: the link-only
    and the private ones too, and any brought from the old app), but a
    post's, their face, a comment's or a letter's, which go with what holds
    them and are said there. What Skribl's delete_author takes once the rest
    has gone (accounts.delete_person)."""
    from skribl import author_skribls
    from .models import Comment, Letter
    mine = author_skribls(person.public_id)
    q = (sa.select(sa.func.count()).select_from(mine)
         .where(~sa.exists().where(Post.skribl_id == mine.c.skribl_id),
                ~sa.exists().where(Comment.skribl_id == mine.c.skribl_id),
                ~sa.exists().where(Letter.skribl_id == mine.c.skribl_id)))
    if person.face_id:
        q = q.where(mine.c.skribl_id != person.face_id)
    return site().session().execute(q).scalar() or 0


def duration_words(ms):
    """How long a drawing took, as the in-post player says it at rest
    (lib/replayline.js words(): its rounding, Math.round, is half up): "15
    sec", "4 min", "1 hr 5 min"."""
    ms = max(0, float(ms or 0))
    s, m = int(ms / 1000 + 0.5), int(ms / 60000 + 0.5)
    if s < 60:
        return f"{max(1, s)} sec"
    if m < 60:
        return f"{m} min"
    return f"{m // 60} hr" + (f" {m % 60} min" if m % 60 else "")


def says(sk):
    """What a tile's ▶ says, as the play button of the in-post player says it
    at rest (inlineplayer.js, the words of its .is-says pill) without "drawn
    in": a Flip its pages, a drawing how long it took; nothing for a drawing
    whose line Skribl does not know. A Bloob in front (Skribl's `front`) says how
    many lines it is, whatever is behind it: it is they that are seen (the
    owner's yes to its picture, Dec 31). (words, pages or None)."""
    if (sk or {}).get("front"):
        n = sk.get("lines") or 0
        return f"{n} {'line' if n == 1 else 'lines'}" if n else "", None
    line = (sk or {}).get("line") or {}
    pages = line.get("pages")
    if isinstance(pages, int) and pages > 1:
        return f"{pages} pages", pages
    drawn = line.get("drawn")
    if isinstance(drawn, (int, float)) and drawn > 0:
        return duration_words(drawn), None
    return "", None


# Each turned corner's own names for its shading and its clip (one page can
# show the same drawing twice; a name met twice is the first one's).
_peel_ids = itertools.count(1)


def _cut(R, c, u, d, near):
    # lib/wrapopen.js cut(): the part of polygon R on one side of a line,
    # where (p - c).u is past d (near False), or short of it (near True).
    out = []
    for i, a in enumerate(R):
        b = R[(i + 1) % len(R)]
        sa_ = (a[0] - c[0]) * u[0] + (a[1] - c[1]) * u[1] - d
        sb = (b[0] - c[0]) * u[0] + (b[1] - c[1]) * u[1] - d
        ia, ib = (sa_ < 0, sb < 0) if near else (sa_ >= 0, sb >= 0)
        if ia:
            out.append(a)
        if ia != ib:
            k = sa_ / (sa_ - sb)
            out.append((a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k))
    return out


def peel_corner(sk):
    """THE TURNED CORNER (the owner's "D is nice if it's peel", Dec 5, of the
    mocks of a wrapped drawing's tile at rest): where its paper comes off by
    peeling (Skribl's `comes_off`), the tile turns the paper's bottom-right
    corner back, Peel's own first moment, by lib/wrapopen.js peel()'s sums:
    the crease across the corner at Peel's angle, the paper's back turned
    over across it (warm white, its pattern faint and mirrored, light on the
    fold, a thin edge), and on what it uncovers a short, close shadow of the
    crease. What it uncovers is the drawing's ground, never the drawing. The
    fold's foot along the bottom edge is a fifth of the plate's shorter side
    (the mock's: 26px on a phone's tile, 47px on a desk's). Its numbers are
    in the plate's own pixels of the poster (_gallery.html plate_frame's
    sums), so it is one picture the size of the plate, whatever the tile's.
    None for a drawing whose paper comes off another way, or that has none,
    or whose tile shows a picture of the site's own (`poster`)."""
    if not sk or sk.get("comes_off") != "peel" or sk.get("poster"):
        return None
    w, h = int(sk.get("canvas_w") or 0), int(sk.get("canvas_h") or 0)
    if not (0 < w <= 8192 and 0 < h <= 8192):
        w, h = 1092, 492
    sc = min(1092 / w, 492 / h)
    dw, dh = math.floor(w * sc + 0.5), math.floor(h * sc + 0.5)
    if min(dw, dh) < 13:
        dw, dh = 1092, 492
    x, y = math.floor((1200 - dw) / 2 + 0.5) + 3, math.floor((546 - dh) / 2 + 0.5) + 3
    W, H = dw - 6, dh - 6
    # peel(): from the bottom right corner c, toward the top left (u), the
    # crease d along u; peelPart(): the part reached turns over across the
    # crease, a reflection stretched by k (0.78).
    L = math.sqrt(W * W + H * H * 0.6724)
    u, c, k = (-W / L, -H * 0.82 / L), (W, H), 0.78
    d = 0.2 * min(W, H) * W / L
    gone = _cut([(0, 0), (W, 0), (W, H), (0, H)], c, u, d, True)
    m = 1 + k
    a, b, e = 1 - m * u[0] * u[0], -m * u[0] * u[1], 1 - m * u[1] * u[1]
    q = m * (d + c[0] * u[0] + c[1] * u[1])
    tx, ty = q * u[0], q * u[1]
    flap = [(a * px + b * py + tx, b * px + e * py + ty) for px, py in gone]
    f0 = (c[0] + u[0] * d, c[1] + u[1] * d)

    def pts(P):
        return " ".join(f"{px:.2f},{py:.2f}" for px, py in P)

    def line(p0, p1):
        return {"x1": f"{p0[0]:.2f}", "y1": f"{p0[1]:.2f}", "x2": f"{p1[0]:.2f}", "y2": f"{p1[1]:.2f}"}
    return {"id": f"pk{next(_peel_ids)}", "view": f"0 0 {W} {H}", "gone": pts(gone), "flap": pts(flap),
            "matrix": " ".join(f"{v:.5f}" for v in (a, b, b, e, tx, ty)),
            # the crease's shadow on what it uncovers, a twentieth of the
            # height toward the corner; the light on the fold, across it
            "shade": line(f0, (f0[0] - u[0] * H * 0.05, f0[1] - u[1] * H * 0.05)),
            "light": line(f0, (f0[0] + u[0] * d * k, f0[1] + u[1] * d * k)),
            "x": -x, "y": -y, "w": W, "h": H}


def tiles(entries, viewer, eye=False):
    """What each tile shows: the post's drawing (Skribl's description, for its
    shape, its poster and its ground), what its ▶ says and its plays (the
    owner's B, Nov 30: social.js folds them under the time where the chip
    runs out of room; since the owner's L3, Dec 6, on the tile's own line
    under the name, not on the drawing), whether it is a draw-back (`back`:
    its line on the lilac foot with the db mark), its maker's face and
    name (as they wrote it, "Mr. Blood", never its first word: the owner's
    "Your picks", Nov 14; social.css cuts it with … only when it doesn't
    fit), its likes and comments (each only when there are some: the
    template's), its post's address and the words a screen reader hears for
    the link. A
    post whose drawing Skribl no longer describes to `viewer` (deleted or
    withheld since) or that is taken down has no tile: the drawing is the
    tile. A DRAWING SHOWN OUTSIDE A POST (kind "s", in the Gallery of
    everyone since Nov 14 as in one person's) is the same tile, opening its
    own page (/b/<id>), its words its title; `kind` says which, so the tile
    names a post only when it is one.

    THE EYE (`eye`: your own Gallery tab, nowhere else; the owner's "Yes,
    the eye in view", Nov 14): each tile also says whether it is hidden from
    the Gallery (a post's by its flag, a drawing shown outside a post by
    being link-only), where its eye sends the change, and what it is called
    to a screen reader; a hidden one's link says so too."""
    from .words import heard_as
    from .posts import cards
    out = []
    for c in (cards(entries, viewer, words=False) if entries else []):
        sk, who = c["sk"], c["who"]
        if not sk or c["down"]:
            continue
        name = who.display_name
        said, pages = says(sk)
        words = (c["post"].words or "").split("\n", 1)[0].strip()
        likes, comments = int(c["likes"]["n"] or 0), int(c["comments"] or 0)
        # THE PEN AND ITS COUNT (round two: the owner's "The pen and its count
        # by the name"): the number under the post's drawing, by its own rules.
        backs = int(c.get("drawbacks") or 0) if c["kind"] == "p" else 0
        # ITS PLAYS (the owner's B, Nov 30: "▸ 15 sec · 1.2k plays", on every
        # tab): the drawing's whole count, the number its own page and Home's
        # cards say (posts.plays_text), nothing at none. Hot orders by this
        # week's; the tile says the whole, as Moving's tiles say the pen's.
        plays = c.get("plays")
        # A DRAW-BACK'S TILE (the owner's L3, Dec 6, of the mocks of telling a
        # draw-back from a new drawing at a glance): its line wears the lilac
        # foot, Draw back's wave for its edge and the db mark where a new
        # drawing has its ▸ (_gallery.html). Every draw-back, whoever it may
        # name: the drawing it answers as Home's card says it (posts.drawbacks
        # `on`), named to a screen reader in Home's words, "on Kit's drawing",
        # "on their own drawing", or "on a drawing" once that one is gone or
        # behind a block.
        on = c.get("drawn_on") if c["kind"] == "p" else None
        if on is not None:
            whose = ("a" if on.get("gone") else "their own" if on.get("own") else f"{on.get('first')}\u2019s") + " " + on.get("what", "drawing")
            label = f"{name}: {words}, a draw-back on {whose}" if words else f"A draw-back by {name} on {whose}"
        else:
            label = f"{name}: {words}" if words else (f"A Bloob by {name}" if (sk or {}).get("front") else f"A Flip by {name}" if pages else f"A drawing by {name}")
        # ART (the map, part three: an art post, or a drawing shown outside a
        # post, art waiting to be made so): its tile says its title, then its
        # artist and how long it took ("Ana Ruiz · 15 sec"; round three's
        # wall, its b), and is named by them.
        art = bool(c.get("art")) or c["kind"] == "s"
        title = (c.get("title") or words or UNTITLED) if art else None
        if art:
            label = f"{title}, art by {name}"
        # ...and WHAT IT SHOWS, for somebody who can't see it (Skribl's
        # telling.py; the owner's Yes, Dec 30): its maker's few words, or the
        # colors it is drawn in, and how long it took.
        label = heard_as(label, sk)
        if sk.get("front") and said:      # (words in front: how many lines, as the tile says under them)
            label += (" " if label[-1] in ".!?\u2026" else ", ") + said
        # Art's tile shows the pen and its count alone (round three's b, and
        # round seven's a), so its link says that and no other count: a screen
        # reader hears what the tile shows.
        if plays and not art:
            label += ", " + plays
        if likes and not art:
            label += f", {likes} {'like' if likes == 1 else 'likes'}"
        if comments and not art:
            label += f", {comments} {'comment' if comments == 1 else 'comments'}"
        if backs:
            label += f", {backs} {'draw-back' if backs == 1 else 'draw-backs'}"
        tile = {"post": c["post"].public_id, "kind": c["kind"], "url": c["url"], "who": who, "name": name,
                "sk": sk, "says": said, "back": on is not None, "plays": plays, "likes": likes, "comments": comments,
                "backs": backs, "label": label, "art": art, "title": title,
                "peel": peel_corner(sk),
                # When it was put out: the Studio's Released says it (studio.py).
                "at": getattr(c["post"], "created_at", None)}
        if eye and c["mine"]:
            hidden = (getattr(c["post"], "gallery_hidden_at", None) is not None if c["kind"] == "p"
                      else sk.get("visibility") != "public")
            tile.update(hidden=hidden, shown_label=label, hidden_label=label + ", hidden from the Gallery",
                        what=title or words or ("A Bloob" if sk.get("front") else "A Flip" if pages else "A drawing"),
                        eye=(url_for("social.post_gallery", public_id=c["post"].public_id) if c["kind"] == "p"
                             else url_for("social.bloob_gallery", skribl_id=c["post"].skribl_id)))
            if hidden:
                tile["label"] = tile["hidden_label"]
        out.append(tile)
    return out


#: The first visit's tiles (Home signed out): the Gallery's newest six.
FRESH = 6


@_rests()
def first_visit():
    """HOME FOR NOBODY SIGNED IN, the first visit (the owner's B, Nov 14): the
    welcome, Blooby drawing his card, as it was; under "Fresh from everyone"
    the six newest tiles of the Gallery of everyone, as /explore shows them
    signed out (every skribl the site's people shared, a drawing shown
    outside a post among them since Nov 14; never a face, a comment's drawing,
    one kept link-only or hidden from the Gallery, or one by nobody on the
    site), then "See the whole Gallery ›". Twice the six are asked, so a
    drawing withheld since (no tile) leaves no gap.

    WHEN THE SITE'S POSTS CANNOT BE READ (its chain failed, the database is
    away) the welcome still stands, without Fresh from everyone (None): it is
    the front page a failed chain never takes down (verify_socialauth 14),
    and saying "nothing here yet" would not be true. The Gallery itself rests,
    as every page of posts does."""
    try:
        entries, _ = page(None, "everyone", "new", "", limit=FRESH * 2)
        fresh = tiles(entries, None)[:FRESH]
    except sa.exc.SQLAlchemyError:
        try:
            site().session().rollback()
        except Exception:            # noqa: BLE001 -- nothing more to undo
            pass
        site().say_once("first-visit", "the site's posts could not be read, so the first visit shows its "
                                       "welcome without Fresh from everyone until they can")
        fresh = None
    return render_template("social/home.html", here="home", fresh=fresh)


@_rests()
def explore_page():
    """The Gallery, its first page for what the address asks (wants()); with
    a search, its People section first (finding people, people.find). See
    all (who_wants()) is the people alone, their first page."""
    from .people import PAGE, SECTION, find
    me = current_person()
    show, sort, q = wants(request.args, me)
    who = who_wants(request.args, q)
    # The page's token, signed in, for the ☰'s Sign out (_menu.html), a form
    # as Settings' is, and for Follow.
    common = dict(here="explore", q=q, who=who, more_url=url_for("social.explore_more"),
                  token=csrf_token() if me is not None else None, signin_here=_signin_here())
    if who:
        people, nxt = find(me, q, PAGE)
        return render_template("social/explore.html", tiles=[], next=nxt, show="everyone", sort="new",
                               pick="everyone", people=people, people_more=False, **common)
    entries, nxt = page(me, show, sort, q)
    people, more = find(me, q, SECTION) if q else ([], None)
    return render_template("social/explore.html", tiles=tiles(entries, me), next=nxt, show=show, sort=sort,
                           pick=pick_of(show, sort), people=people, people_more=more is not None, **common)


@_rests()
def search_page():
    """SEARCH, ITS OWN PAGE (the owner's "Yes to all", Nov 22, to round two of
    the "Blooby and Search" mock: the magnifier in a phone's bar between Make
    and You, and on a desk's rail under the Gallery). The box on top. With a
    search, what the Gallery's box finds: People first (up to three, See
    all), then the drawings of everyone, newest first; the Gallery's pills
    are the Gallery's, so it has none. Before a search, nothing from here:
    the page holds the person's recent searches (search.js, kept on their
    phone alone) or one quiet line. Its See all is its own (?who=people), so
    the bar stays lit on Search.

    POSTS TOO (B13: the owner's "Yes to all", Dec 18, to its mock's A):
    between People and the drawings, the posts of words alone it finds
    (found_posts), two of Home's own cards, then See all, its own page
    (?who=posts), every one newest first with Load more.

    AND WHAT A BLOOB SAYS (FUTURE.md 6az, step 5): after the posts, right over
    the drawings, two rows of them (found_bloobs), then See all, its own page
    (?who=bloobs)."""
    from .people import PAGE, SECTION, find
    from .posts import cards
    me = current_person()
    _, _, q = wants(request.args, me)
    who = who_wants(request.args, q, posts=True)
    common = dict(here="search", q=q, who=who, more_url=url_for("social.search_more"),
                  token=csrf_token() if me is not None else None, signin_here=_signin_here(),
                  posts=[], posts_more=False, bloobs=[], bloobs_more=False)
    if who == "bloobs":
        said, nxt = found_bloobs(me, q)
        return render_template("social/search.html", tiles=[], next=nxt, people=[], people_more=False,
                               **dict(common, bloobs=bloob_rows(said, me, q)))
    if who == "posts":
        found, nxt = found_posts(me, q)
        return render_template("social/search.html", tiles=[], next=nxt, people=[], people_more=False,
                               **dict(common, posts=cards(found, me)))
    if who:
        people, nxt = find(me, q, PAGE)
        return render_template("social/search.html", tiles=[], next=nxt, people=people, people_more=False, **common)
    if not q:
        return render_template("social/search.html", tiles=[], next=None, people=[], people_more=False, **common)
    entries, nxt = page(me, "everyone", "new", q, art=False)
    people, more = find(me, q, SECTION)
    found, found_next = found_posts(me, q, limit=POSTS_SECTION)
    said, said_next = found_bloobs(me, q, limit=BLOOBS_SECTION)
    return render_template("social/search.html", tiles=tiles(entries, me), next=nxt, people=people,
                           people_more=more is not None,
                           **dict(common, posts=cards(found, me), posts_more=found_next is not None,
                                  bloobs=bloob_rows(said, me, q), bloobs_more=said_next is not None))


def _more(at):
    """A page of the Gallery's (at "social.explore") or of Search's ("social.search")
    as its tiles: {html, next, show, sort, q}, and for a new pick's first page
    its People section too ({people}: finding people, whatever the pills
    say; its See all to `at`'s own page). See all's (?who=people): a page of
    the people alone, as their rows ({html, next, q, who}). Search has no
    pills: everyone's drawings, newest first, whatever the address says; and
    no search there is nothing at all (the page shows its recent searches).
    Search's first page brings its Posts too, with its People (B13), and its
    Bloobs; and its See all of posts (?who=posts), a page of Home's own cards,
    of Bloobs (?who=bloobs), a page of their rows."""
    from .people import PAGE, SECTION, find
    from .posts import cards
    me = current_person()
    show, sort, q = wants(request.args, me)
    if at == "social.search":
        show, sort = "everyone", "new"
    before = request.args.get("before") or None
    who = who_wants(request.args, q, posts=at == "social.search")
    if who == "posts":
        if before and len(before) > 200:
            before = "?"
        found, nxt = found_posts(me, q, before)
        html = render_template("social/_post_cards.html", cards=cards(found, me), me=me)
        return jsonify({"html": html, "next": nxt, "q": q, "who": "posts"})
    if who == "bloobs":
        said, nxt = found_bloobs(me, q, before)
        html = render_template("social/_bloob_rows.html", rows=bloob_rows(said, me, q))
        return jsonify({"html": html, "next": nxt, "q": q, "who": "bloobs"})
    if who:
        people, nxt = find(me, q, PAGE, before)
        html = render_template("social/_people_rows.html", people=people)
        return jsonify({"html": html, "next": nxt, "q": q, "who": "people"})
    if at == "social.search" and not q:
        return jsonify({"html": "", "next": None, "show": show, "sort": sort, "q": q, "people": ""})
    if before and len(before) > 200:
        before = "?"
    entries, nxt = page(me, show, sort, q, before, art=at != "social.search")
    shown = tiles(entries, me)
    html = render_template("social/_gallery_tiles.html", tiles=shown)
    out = {"html": html, "next": nxt, "show": show, "sort": sort, "q": q}
    if not before:
        people, more = find(me, q, SECTION) if q else ([], None)
        found, found_next = found_posts(me, q, limit=POSTS_SECTION) if at == "social.search" else ([], None)
        said, said_next = found_bloobs(me, q, limit=BLOOBS_SECTION) if at == "social.search" else ([], None)
        out["people"] = render_template("social/_people_box.html", people=people, people_more=more is not None,
                                        q=q, at=at, posts=cards(found, me) if found else [],
                                        posts_more=found_next is not None, bloobs=bloob_rows(said, me, q),
                                        bloobs_more=said_next is not None, any_tiles=bool(shown))
    return jsonify(out)


def register(bp):
    """Add the Gallery's page of tiles, and Search, to the site's blueprint
    (the Gallery's page itself is social/__init__.py's explore, which holds
    without accounts; Search is the site's alone, as the people it finds)."""

    @bp.get("/explore/more")
    @_rests(json_answer=True)
    def explore_more():
        return _more("social.explore")

    @bp.get("/search")
    def search():
        return search_page()

    @bp.get("/search/more")
    @_rests(json_answer=True)
    def search_more():
        return _more("social.search")

    return bp

