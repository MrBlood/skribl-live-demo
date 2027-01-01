"""Posts (phase 1, piece 4; docs/SOCIAL-SITE.md section 5, build order item
4): a person's words and a skribl, from the approved mocks and the owner's
"all yes" to piece 4's choices (Nov 11).

    /                   Home, signed in: the pill, Following | Everyone
                        (follows.py), and its posts, newest first; Make is
                        the way to post (compose.py, the owner's "All yes",
                        Nov 14: no box at the top). Signed out, Home is the
                        first visit.
    /posts              a post: the words and the drawing the Pad or Flip
                        handed back in compose mode, or ONE OF YOUR OLDER
                        DRAWINGS (the composer's Yours: {"skribl": its id}),
                        whose hearts and comments come with it (JSON).
    /home/more          the next page of the feed, for Load more, or the
                        first of Following or Everyone, for the pill (JSON).
    /p/<id>             a post's own page: its drawing plays by itself (sound
                        off, never under Reduce Motion; posts.js), the
                        draw-backs on it and its comments (comments.py).
    /p/<id>/delete      your own post, gone: its words and its drawing (JSON).
    /b/<skribl_id>      a drawing shown outside a post, on a page of its own:
                        a post's page without words, its comments and all
                        (bloob(): the one rule for the page and its comments).
                        Where every gallery card on the site opens: a post's
                        drawing goes on to its post, and one by somebody not
                        on the site to Skribl's own page for it.
    /b/<skribl_id>/delete  your own such drawing, gone, its comments with it.
    /p/<id>/gallery, /b/<skribl_id>/gallery
                        THE EYE on your own Gallery tab (the owner's "Yes, the
                        eye in view", Nov 14): your post's drawing, or your
                        drawing shown outside a post, in the Gallery or
                        hidden from it (JSON {"gallery": true|false}). A
                        post's by the site's own flag on it (the post stays
                        on Home and in your Posts); a drawing's by its
                        visibility in Skribl, public or link-only, through
                        set_post_visibility as its author.
    /hands/play/<view>/<skribl_id>, /hands/picture/<skribl_id>
                        DRAW BACK, TWO HANDS (docs/SOCIAL-SITE.md section
                        41): a two-hands draw-back's drawing as a view plays
                        it (both, hers, his: JSON, Skribl's envelope), and
                        the picture of both it rests on, only while her
                        drawing is shown to the viewer (hands_states).

ON HOME'S CARDS (the owner's yes, Nov 12): the words and the time each open
the card's own page; the face, the name and the @handle the person's; the
comments' icon is there even at none (_post.html, social.css "EASY TO OPEN").
Since MENTIONS (mentions.py; the owner's "All yes", Nov 15) the words are no
link of their own, since a link cannot hold the links to the people they
name: a tap on them opens the post as the card's ground does (posts.js), a
tap on an @handle in them opens that person's page, and the time is the
post's link.

A POST IS WORDS AND A SKRIBL. The skribl is posted through Skribl's
create_post (docs/INTEGRATION.md, "When your composer is a form") in the same
request, and so the same transaction, as the row that names it: kept together
or not at all. It is unlisted in Skribl (reachable by its link, listed
nowhere but here): the site's Gallery shows a post's drawing by the site's
own flag, and the composer no longer asks the editors for Skribl's gallery
tick (the walkthrough's mocks, choice 2, the owner's "all yes", Nov 19:
the tick fed Skribl's own gallery, which the site has no door to). The
route still keeps what a payload says, public with its caption, as the
posts made with the tick before that are. Its title is the post's first
words ("say the post's words once", the owner, Nov 10).

ONE DRAWING, ONE CONVERSATION (docs/SOCIAL-SITE.md section 17; the owner's
"Yes", Nov 14). A post can be one of your older drawings, one you shared
outside a post (the Pad's own share, or the eye's link-only one): the post's
row names that skribl, so nothing is made in Skribl, and in the same
transaction the drawing's hearts, comments and bookmarks move onto the post
(comments.move_drawing_comments, likes.move_drawing_likes,
bookmarks.move_drawing_bookmarks). Its own page,
/b/<id>, then sends people to the post (bloob_page, as it does for every
post's drawing), so nothing is lost and one drawing never has two
conversations. A drawing in a post is never posted again (that will be a
repost). One its maker hid from the Gallery (link-only) stays hidden there
as a post (gallery_hidden_at), as the eye said.

A feed reads its drawings' sizes, lines and plays through Skribl's
describe_posts (one query a page), for the person looking: a drawing deleted
or withheld since is simply absent, and its post still renders, the player
saying the drawing is not here anymore.

THROUGH SKRIBL'S SEAMS ONLY: create_post, delete_post, set_post_visibility,
describe_posts, read_payload, line_of and their exceptions (documented
names, verify_social section 8), the in-post player's macros (their `api`
and `poster` for a two-hands draw-back), the editors' addresses with their
documented compose flags.
Every state-changing request shows the site's token and Origin and is limited
per person (security.LIMITS) before it reads anything.
"""
import base64
import hashlib
import math
import re
import unicodedata
from datetime import datetime, timedelta, timezone

import sqlalchemy as sa
from flask import current_app, jsonify, redirect, render_template, request, url_for

from . import places
from .accounts import _hidden_in, _json_error, _page, _rests, profile_url
from .safety import between
from .models import PERSON_PREFIX, WORDS_MAX, Person, Post, as_utc, first_name, new_public_id, utcnow
from .security import csrf_token, current_person, origin_ok, over, public_origin, site, token_ok

# How a browser keeps a picture of the site's own that anybody may see (both
# hands, an answer's tile): the words Skribl keeps its posters by
# (skribl/routes.py, PICTURE_KEPT, which says why), repeated here because the
# site reaches Skribl through its documented seams only, and held to them by
# verify_previewcache. Shown at once from what the browser kept, asked again
# quietly; the 304 only after this viewer is asked about again.
PICTURE_KEPT = "private, max-age=60, stale-while-revalidate=604800"

#: The most a post may weigh on its way here: the editor's whole payload (a
#: Flip with its music included) and its share card. Skribl's own caps on
#: each part still apply in create_post; the app's MAX_CONTENT_LENGTH (25 MB)
#: stands above it. Every other request to the site stops at 64 KiB.
POST_MAX_BODY = 24 * 1024 * 1024

#: A page of the feed.
PAGE = 20

#: A post's title on Skribl's side (what /s/<id> unfurls with): its first
#: words, up to this many characters (Skribl's own cap is the same).
TITLE_MAX = 80

#: The notes Home says once, on the way back (?note=).
NOTES = ("deleted", "deleted_drawing", "blocked", "welcome")

#: A DRAWING THAT HAS JUST GONE UP says so to its own page (?note=posted), and
#: Blooby leaps out from behind it (leap.js). To its maker alone, and while it
#: is this new: the address with the note in it, kept or passed on, is a page
#: like any other.
JUST_POSTED = "posted"
JUST_POSTED_FOR = timedelta(minutes=10)
#: HE IS RARE (the owner, Dec 30: "things that we do a lot we don't want Blooby
#: showing up repeatedly.  He should be sparse, but well placed at unique
#: moments"): their first drawing, their first flip, the first time they draw
#: back, and the first of anything after this long away. Every other one goes
#: up by itself, and begins to draw itself at once.
AWAY_LONG = timedelta(days=30)
#: ...and one RELEASED FROM THE STUDIO comes up with a cloth over it, which he
#: pulls off (cloth.js): the cloth nearest its shape of the four there are.
JUST_RELEASED = "released"
CLOTHS = {"classic": 4 / 3, "wide": 16 / 9, "square": 1.0, "tall": 9 / 16}


#: A post's own key, as the composer makes it (post_new, PRESSED AGAIN).
_KEY_RE = re.compile(r"[A-Za-z0-9_-]{8,40}")


def check_words(raw):
    """A post's words as people will see them, or why not: plain text, at
    most WORDS_MAX characters, each line's spaces tidied and blank lines run
    together, nothing hidden or turned around (as a bio). Empty is allowed:
    a post can be a drawing alone. Anything but text is no words."""
    text = unicodedata.normalize("NFC", raw if isinstance(raw, str) else "")
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    lines = []
    for line in text.split("\n"):
        line = " ".join(line.split())
        if line or (lines and lines[-1]):
            lines.append(line)
    while lines and not lines[-1]:
        lines.pop()
    words = "\n".join(lines)
    if len(words) > WORDS_MAX:
        return None, "words_long"
    if _hidden_in(words):
        return None, "words_chars"
    return words, None


#: What an art post is called when its maker gave it no title (the owner's
#: "all yes, go", Dec 8: "posting as art asks for a title, Untitled if blank").
UNTITLED = "Untitled"


def check_title(raw):
    """AN ART POST'S TITLE (the map, part three; docs/SOCIAL-SITE.md section
    81), as people will see it, or why not: one line of plain text, its
    spaces tidied, at most TITLE_MAX characters, nothing hidden or turned
    around (as a post's words); left blank, UNTITLED. Anything but text is
    no title. It is its drawing's title in Skribl, so its player says it
    too: one drawing, one name, on both its faces."""
    text = unicodedata.normalize("NFC", raw if isinstance(raw, str) else "")
    title = " ".join(text.split())
    if len(title) > TITLE_MAX:
        return None, "title_long"
    if _hidden_in(title):
        return None, "title_chars"
    return title or UNTITLED, None


def art_title(sk):
    """What an art post's head says it is called: its drawing's title as
    Skribl keeps it, or UNTITLED where it has none (Skribl's own "Untitled
    Skribl", a drawing shown outside a post before art posts) or Skribl no
    longer describes it."""
    return _title_words((sk or {}).get("title")) or UNTITLED


def title_from(words):
    """The post's first words, as its skribl's title: the first line, cut at
    a space before TITLE_MAX with an ellipsis; "Untitled Skribl" for none."""
    first = (words or "").split("\n", 1)[0].strip()
    if not first:
        return "Untitled Skribl"
    if len(first) <= TITLE_MAX:
        return first
    cut = first[:TITLE_MAX - 1].rsplit(" ", 1)[0] or first[:TITLE_MAX - 1]
    return cut.rstrip() + "…"


def plays_text(n):
    """A play count as people say it: 1 play, 312 plays, 2.9k plays, 1.2M;
    None for none yet (a page says nothing, a card its own words)."""
    n = int(n or 0)
    if n <= 0:
        return None
    if n == 1:
        return "1 play"
    if n < 1000:
        return f"{n} plays"
    for div, unit in ((1_000_000, "M"), (1000, "k")):
        if n >= div:
            v = n / div
            s = f"{v:.1f}" if v < 10 else f"{v:.0f}"
            return f"{s.rstrip('0').rstrip('.') if '.' in s else s}{unit} plays"
    return f"{n} plays"


def newest_first(entry):
    """THE ORDER OF A PAGE MADE OF TWO READS (Home's posts and reposts, a
    person's, the Gallery's posts and drawings): newest first, and at one
    moment by KIND (a drawing shown outside a post, then the reposts, then the
    posts: s, r, p). The sort's key for `sorted(..., reverse=True)`.

    NOT BY ADDRESS: two cards of one kind at one moment stay in the order
    their read gave them, which is the database's (Python's sort keeps equal
    keys as they came). They were put in order again here, by address, and
    Python orders letters by their bytes (B before a) where a PostgreSQL made
    in a language's own order (CI's is en_US) keeps a dictionary's: a before
    B, a hyphen or an underscore not looked at first. The next page is asked
    of the database, with the last card's address: so at a tie across a
    page's end, where the two orders disagreed about the pair, one of the two
    was never shown. SQLite's order is the bytes' too, so no check saw it
    until the site's suites met PostgreSQL (Dec 23: main red after #1490,
    verify_socialreposts on the postgresql lane; the addresses are made at
    random, and the two orders disagree about one pair in five)."""
    return (entry["at"], entry["key"][0])


def _cursor(entry):
    """Where a page of the feed ended: its time and which card, in a form
    that names no internal id. A post's card is p<its address>, a repost's
    r<the original's address> at the repost's time (reposts.py: Home's
    Following and a person's Posts tab), a drawing shown outside a post
    s<its skribl's address> (a Home page opened before Home kept posts only
    can still hold one)."""
    at = as_utc(entry["at"])
    raw = f"{int(at.timestamp() * 1_000_000)}.{entry['key']}"
    return base64.urlsafe_b64encode(raw.encode()).rstrip(b"=").decode()


def _uncursor(text):
    """(time, card) from _cursor, or None. A cursor from before drawings came
    to Home names a post's address alone (11 letters): it is a post's."""
    try:
        raw = base64.urlsafe_b64decode((text or "") + "=" * (-len(text or "") % 4)).decode()
        us, key = raw.split(".", 1)
        if not (len(key) == 12 and key[0] in "prs"):
            key = "p" + key
        return datetime.fromtimestamp(int(us) / 1_000_000, tz=timezone.utc), key
    except (ValueError, TypeError, UnicodeDecodeError):
        return None


#: The most draw-backs a post's page shows in its strip (Draw back, step 2).
BACKS = 12
#: A page of SEE ALL's page of every draw-back on a post (the owner's C, Nov
#: 27): the Gallery's page, two rows of tiles to a phone's screen.
ALL_BACKS = 24


def _entry(post, who):
    return {"kind": "p", "at": as_utc(post.created_at), "key": "p" + post.public_id, "post": post, "who": who}


def _posts_before(at, limit, person=None, hidden=frozenset(), viewer=None, among=None):
    """A page of posts (and their authors) older than `at`, newest first:
    (rows, more). Every post at the very time of a drawing's card comes after
    it (p < s), so a drawing's cursor keeps them all: read as its time, the
    posts after it come next, none missed and none twice (a Home page opened
    before Home kept posts only may still ask with one). Nobody in `hidden` (a
    block either way, or taken down: safety.hidden_ids) is in it, nor a post
    taken down, but to its own author (`viewer`), who sees it with the note.
    `among` (follows: Home's Following), a subquery of people's ids: only
    theirs, and the viewer's own."""
    q = (sa.select(Post, Person).join(Person, Post.person_id == Person.id)
         .order_by(Post.created_at.desc(), Post.public_id.desc()).limit(limit + 1))
    if person is not None:
        q = q.where(Post.person_id == person.id)
    if among is not None:
        q = q.where(sa.or_(Post.person_id.in_(among), Post.person_id == (viewer.id if viewer is not None else -1)))
    if hidden:
        q = q.where(Post.person_id.notin_(sorted(hidden)))
    mine = viewer.id if viewer is not None else -1
    q = q.where(sa.or_(Post.taken_down_at.is_(None), Post.person_id == mine))
    if at is not None:
        # A drawing's cursor (s) or a repost's (r) sorts after every post's at
        # its very time, so the posts at that time come next (gallery._after).
        from .gallery import _after
        q = q.where(_after(Post.created_at, Post.public_id, "p", at))
    rows = site().session().execute(q).all()
    return rows[:limit], len(rows) > limit


def feed_page(before=None, limit=PAGE, viewer=None, among=None):
    """A page of Home's feed, newest first, after `before` (a cursor):
    (entries, next cursor or None).

    POSTS ONLY (the map's step 3; the owner's "Yes on everything", Nov 13:
    every share is a post, and Home shows posts): everyone's, or with
    `among` (follows: Home's Following) the people somebody follows and
    theirs, their ids as a subquery (follows.home_items). A drawing shown in
    the gallery outside a post (the Pad's own, or anything shared before
    posts) is on its own page (/b/<id>) and its maker's page, never on Home.
    A cursor from a Home page opened before may name one: it is read as its
    time (_posts_before).

    ONE PERSON'S is not read here any more: a post's page showed "More from"
    its author through this until Nov 20 (the Calm Post Page: the owner's
    "Bluesky looks simpler. Most because there aren't the more from images");
    their page's Posts tab is person_page's, below.

    MUTES (C, quiet everywhere): Home, Following and Everyone alike leave
    out the people the viewer muted, in the query, so its pages stay whole.

    REPOSTS (reposts.py; the owner's "All yes", Nov 14): Home's Following
    (`among`) holds the reposts of the people you follow and yours, merged
    newest first under the one cursor, each the original's card with who
    reposted it; never by somebody muted or of their post. Everyone holds
    posts only. THE SAME POST TWICE IN ONE PAGE SHOWS ONCE, the newest
    (reposts.once): the cursor is where the page ended before that."""
    from .mutes import muted_ids
    from .safety import hidden_ids
    at = _uncursor(before) if before else None
    hidden = hidden_ids(viewer) | muted_ids(viewer)
    posts, more = _posts_before(at, limit, None, hidden, viewer, among)
    out = [_entry(p, who) for p, who in posts]
    if among is not None and viewer is not None:
        from .reposts import reposts_before
        shared, more_r = reposts_before(at, limit, viewer, hidden, among=among)
        out = sorted(out + shared, key=newest_first, reverse=True)
        more = len(out) > limit or more or more_r
    page = out[:limit]
    from .reposts import once
    return once(page), (_cursor(page[-1]) if more and page else None)


#: MOVING's window (Draw-backs on Home: the owner's "Past 7 days", Nov 29).
MOVING_DAYS = 7
#: The most posts Moving shows: one page, so a ranked list never repeats or
#: skips a post at a page's seam when a draw-back lands between two pages.
MOVING_MAX = 60


def moving_counts(viewer=None, days=MOVING_DAYS):
    """MOVING'S COUNT, one for Home, the Gallery (gallery._read) and a
    person's page (person_moving_page): a subquery of (on, n, last), each
    post drawn back on in the past `days` with how many and when the newest
    came; `days` None is all time, a person's page's own default. A
    draw-back counts as drawbacks() counts one (nothing taken down, nobody
    taken down, nothing its maker hid from her post, nobody either side of a
    block with `viewer`), and only once it was made in the window: a drawing
    answered a lot last month is not this week's."""
    from datetime import timedelta
    from sqlalchemy.orm import aliased
    from .models import Block, utcnow
    answer, maker = aliased(Post), aliased(Person)
    counted = (sa.select(answer.drawn_on_id.label("on"), sa.func.count(answer.id).label("n"),
                         sa.func.max(answer.created_at).label("last"))
               .join(maker, maker.id == answer.person_id)
               .where(answer.drawn_on_id.isnot(None),
                      answer.taken_down_at.is_(None), maker.taken_down_at.is_(None), answer.drawn_on_hidden_at.is_(None)))
    if days is not None:
        counted = counted.where(answer.created_at >= utcnow() - timedelta(days=days))
    if viewer is not None:
        counted = counted.where(~sa.exists().where(sa.or_(
            sa.and_(Block.blocker_id == viewer.id, Block.blocked_id == answer.person_id),
            sa.and_(Block.blocker_id == answer.person_id, Block.blocked_id == viewer.id))))
    return counted.group_by(answer.drawn_on_id).subquery()


def moving_page(viewer=None):
    """MOVING (Draw-backs on Home, the owner's 8 and "Moving", Nov 29; the
    mock: https://claude.ai/artifact/3KQuuptzLCGN3TmRo54JMn): the posts drawn
    back on most in the past MOVING_DAYS, most first, and nothing with none,
    by moving_counts(). What Home shows of the posts themselves is Home's
    (feed_page): nobody the viewer's hidden or muted, nothing taken down but
    to its own author; each post once, its card the original's (reposts are
    Following's). A tie goes to the newest draw-back, then the newer post. At
    most MOVING_MAX, one page: (entries, None)."""
    from .mutes import muted_ids
    from .safety import hidden_ids
    counted = moving_counts(viewer)
    q = (sa.select(Post, Person).join(counted, counted.c.on == Post.id).join(Person, Person.id == Post.person_id)
         .order_by(counted.c.n.desc(), counted.c.last.desc(), Post.created_at.desc(), Post.public_id.desc())
         .limit(MOVING_MAX))
    hidden = hidden_ids(viewer) | muted_ids(viewer)
    if hidden:
        q = q.where(Post.person_id.notin_(sorted(hidden)))
    mine = viewer.id if viewer is not None else -1
    q = q.where(sa.or_(Post.taken_down_at.is_(None), Post.person_id == mine))
    return [_entry(p, who) for p, who in site().session().execute(q).all()], None


def person_page(person, viewer, before=None, limit=PAGE, skip=None):
    """A page of one person's posts and reposts, newest first, for their
    profile's Posts tab (the map's step 4; reposts, the owner's "All yes",
    Nov 14): (entries, next cursor or None). Their drawings shown outside a
    post are their Gallery's. Home's own cursor and its rules for one
    person's: nobody a block hides either way, nothing taken down but to its
    own author, who sees it with the note (a repost of anything taken down,
    never); a mute leaves it as it is (their page is what the viewer went
    to). A repost is the original's card with "Mira Lopez reposted" ("You
    reposted" on your own); the same post twice in one page shows once.
    `skip`: their pinned post's id (pins.lead puts it first), never shown
    again further down, as itself or reposted."""
    from .reposts import once, reposts_before
    from .safety import hidden_ids
    at = _uncursor(before) if before else None
    if before and at is None:
        return [], None
    hidden = hidden_ids(viewer)
    rows, more = _posts_before(at, limit, person, hidden, viewer)
    shared, more_r = reposts_before(at, limit, viewer, hidden, person=person)
    out = sorted([_entry(p, who) for p, who in rows] + shared, key=newest_first, reverse=True)
    more = len(out) > limit or more or more_r
    if skip is not None:
        out = [e for e in out if not (e.get("kind") == "p" and "post" in e and e["post"].id == skip)]
    page = out[:limit]
    return once(page), (_cursor(page[-1]) if more and page else None)


#: MOVING ON A PERSON'S PAGE, what it counts over (Draw-backs, round two: the
#: owner's "default yes", Nov 30, to the mock): every draw-back, or the past
#: MOVING_DAYS as Home's. The page's owner picks which one shows first
#: (Person.moving_over, Settings); whoever looks can switch.
OVERS = ("all", "week")

#: WATCHING (Settings; N4, the owner's "All yes, build it", Dec 19): each row
#: and its choices, the first of each the default, kept as None
#: (Person.watch_start, watch_sound, watch_self; base.html says them on
#: <html> for the players).
WATCHING = {"start": ("artist", "fit", "drawn"), "sound": ("off", "on"), "self": ("open", "tap")}


def person_moving_page(person, viewer, over="all"):
    """MOVING ON A PERSON'S PAGE (the mock's B: https://claude.ai/artifact/
    AeyPnAV23UYyCeZ1vcZ3Gr): their own posts drawn back on most, all time or
    in the past MOVING_DAYS (`over`), most first, and nothing with none, by
    moving_counts(), so it counts as the number under each drawing does. The
    page's own rules for what it shows (person_page): nothing taken down but
    to its own author; a mute leaves it (their page is what the viewer went
    to). Their posts alone: a repost is somebody else's drawing, and the pin
    is New's, so neither leads here. A tie goes to the newest draw-back, then
    the newer post, as Home's. At most MOVING_MAX, one page: (entries, None)."""
    counted = moving_counts(viewer, days=MOVING_DAYS if over == "week" else None)
    q = (sa.select(Post, Person).join(counted, counted.c.on == Post.id).join(Person, Person.id == Post.person_id)
         .where(Post.person_id == person.id)
         .order_by(counted.c.n.desc(), counted.c.last.desc(), Post.created_at.desc(), Post.public_id.desc())
         .limit(MOVING_MAX))
    mine = viewer.id if viewer is not None else -1
    q = q.where(sa.or_(Post.taken_down_at.is_(None), Post.person_id == mine))
    return [_entry(p, who) for p, who in site().session().execute(q).all()], None


#: How many of a drawing's newest answers its answers line shows as tiles.
ANSWER_TILES = 3


def answers_of(posts, viewer, n_of):
    """THE ANSWERS LINE (Draw-backs on Home, the owner's 2, Nov 29; the mock:
    https://claude.ai/artifact/3KQuuptzLCGN3TmRo54JMn): for each of `posts`
    that has draw-backs (`n_of`, drawbacks()'s count), its newest
    ANSWER_TILES, read BY THE COUNT'S OWN RULES (nothing taken down, nobody
    taken down, nothing its maker hid from her post, nobody either side of a
    block with `viewer`), so the names and the number always agree; one read
    for the page. {post id: {"n", "tiles": [{"src", "tile"}], "words": the
    line's words (Markup), "label": what a screen reader hears}}. The words
    name two people (the owner's "Cyd, Mira and 46 others"): one, "Theo drew
    back"; two, "Cyd and Mira drew back"; three, all three; past that, the
    newest two "and 46 others". The viewer, where it is theirs, is "You"."""
    from markupsafe import Markup, escape
    from .models import AnswerTile, Block
    ids = [p.id for p in posts if getattr(p, "id", None) is not None and n_of.get(p.id)]
    if not ids:
        return {}
    rank = sa.func.row_number().over(partition_by=Post.drawn_on_id,
                                     order_by=(Post.created_at.desc(), Post.public_id.desc())).label("rank")
    inner = (sa.select(Post.id.label("id"), Post.drawn_on_id.label("on"), Post.public_id.label("pid"),
                       Person.id.label("who"), Person.display_name.label("name"), rank)
             .join(Person, Person.id == Post.person_id)
             .where(Post.drawn_on_id.in_(ids), Post.taken_down_at.is_(None), Person.taken_down_at.is_(None),
                    Post.drawn_on_hidden_at.is_(None)))
    if viewer is not None:
        inner = inner.where(~sa.exists().where(sa.or_(
            sa.and_(Block.blocker_id == viewer.id, Block.blocked_id == Post.person_id),
            sa.and_(Block.blocker_id == Post.person_id, Block.blocked_id == viewer.id))))
    sub = inner.subquery()
    q = (sa.select(sub.c.on, sub.c.pid, sub.c.who, sub.c.name,
                   sa.exists().where(AnswerTile.post_id == sub.c.id).label("tile"))
         .where(sub.c.rank <= ANSWER_TILES).order_by(sub.c.on, sub.c.rank))
    got = {}
    for on, pid, who, name, tile in site().session().execute(q).all():
        got.setdefault(on, []).append((pid, who, name, bool(tile)))
    out = {}
    for pid_on, rows in got.items():
        n = n_of.get(pid_on, 0)
        names = []
        for i, (_, who, name, _) in enumerate(rows):
            if viewer is not None and who == viewer.id:
                names.append("You" if i == 0 else "you")
            else:
                names.append(first_name(name))
        b = [Markup("<b>%s</b>") % escape(x) for x in names]
        named = min(len(b), 3 if n == 3 else 2)
        rest = n - named
        others = f"{rest} {'other' if rest == 1 else 'others'}"
        if named == 1 and rest <= 0:
            words, said = Markup("%s drew&nbsp;back") % b[0], f"{names[0]} drew back"
        elif named == 1:
            words, said = Markup("%s and %s drew&nbsp;back") % (b[0], others), f"{names[0]} and {others} drew back"
        elif named == 2 and rest <= 0:
            words, said = (Markup("%s and %s drew&nbsp;back") % (b[0], b[1]), f"{names[0]} and {names[1]} drew back")
        elif named == 3:
            words, said = (Markup("%s, %s and %s drew&nbsp;back") % (b[0], b[1], b[2]),
                           f"{names[0]}, {names[1]} and {names[2]} drew back")
        else:
            words, said = (Markup("%s, %s and %s drew&nbsp;back") % (b[0], b[1], others),
                           f"{names[0]}, {names[1]} and {others} drew back")
        said = said.replace(" ", " ")
        out[pid_on] = {
            "n": n, "words": words,
            "label": f"{n} {'draw-back' if n == 1 else 'draw-backs'}: {said}. See them all.",
            "tiles": [{"src": url_for("social.answer_tile", public_id=pid), "tile": tile} for pid, _, _, tile in rows]}
    return out


def backs_on(post, viewer, mine):
    """The draw-backs on `post` that `viewer` is shown, with who drew back,
    newest first, as a query (Draw back, step 2): nobody hidden from this
    viewer (safety.hidden_ids: a block either way, or taken down), nothing
    taken down, and one its maker hid from her post (drawn_on_hidden_at,
    Her say) on nobody's but hers (`mine`), where it stays so she can bring
    it back. A post's strip is its first BACKS; SEE ALL's page every one,
    ALL_BACKS at a time. The order is the feed's, so a page's cursor
    (_cursor of its last) reads the next where it ended."""
    from .safety import hidden_ids
    hid = sorted(hidden_ids(viewer))
    q = (sa.select(Post, Person).join(Person, Person.id == Post.person_id)
         .where(Post.drawn_on_id == post.id, Post.taken_down_at.is_(None))
         .order_by(Post.created_at.desc(), Post.public_id.desc()))
    if hid:
        q = q.where(Post.person_id.notin_(hid))
    if not mine:
        q = q.where(Post.drawn_on_hidden_at.is_(None))
    return q


def hidden_backs(post, viewer):
    """HER SAY's count on her own post's page: how many of the draw-backs on
    `post` its maker has hidden from it (drawn_on_hidden_at), counted as
    drawbacks() counts the ones everybody sees: nothing taken down, and
    nobody either side of a block with `viewer`."""
    from .models import Block
    if getattr(post, "id", None) is None:
        return 0
    q = (sa.select(sa.func.count(Post.id)).join(Person, Person.id == Post.person_id)
         .where(Post.drawn_on_id == post.id, Post.taken_down_at.is_(None), Person.taken_down_at.is_(None),
                Post.drawn_on_hidden_at.isnot(None)))
    if viewer is not None:
        q = q.where(~sa.exists().where(sa.or_(sa.and_(Block.blocker_id == viewer.id, Block.blocked_id == Post.person_id),
                                              sa.and_(Block.blocker_id == Post.person_id, Block.blocked_id == viewer.id))))
    return site().session().execute(q).scalar() or 0


def drawbacks(posts, viewer):
    """DRAW BACK, for a page of posts (`posts`, the site's rows): {"n": {post
    id: how many draw-backs it has}, "on": {a draw-back's id: {"url", "first",
    "who"} of the post it answers, or {"gone": True} once that post is not
    there for this viewer; with "own" when it is its maker's own, and "what"
    it is, "drawing" or "Bloob" (drawback.on_words)}}. Counted
    as the comments are counted: nothing
    taken down, and nobody either side of a block with the viewer. AND
    NOTHING ITS MAKER HID FROM HER POST (Her say, Nov 20: drawn_on_hidden_at),
    for anybody, her too: the count is what everyone sees."""
    from .drawback import on_words
    from .models import Block
    ids = [p.id for p in posts if getattr(p, "id", None) is not None]
    out = {"n": {}, "on": {}}
    if not ids:
        return out
    sess = site().session()
    q = (sa.select(Post.drawn_on_id, sa.func.count(Post.id))
         .join(Person, Person.id == Post.person_id)
         .where(Post.drawn_on_id.in_(ids), Post.taken_down_at.is_(None), Person.taken_down_at.is_(None),
                Post.drawn_on_hidden_at.is_(None)))
    if viewer is not None:
        q = q.where(~sa.exists().where(sa.or_(sa.and_(Block.blocker_id == viewer.id, Block.blocked_id == Post.person_id),
                                              sa.and_(Block.blocker_id == Post.person_id, Block.blocked_id == viewer.id))))
    out["n"] = dict(sess.execute(q.group_by(Post.drawn_on_id)).all())
    answers = [p for p in posts if getattr(p, "is_drawback", False)]
    on_ids = {p.drawn_on_id for p in answers if p.drawn_on_id is not None}
    rows = {}
    if on_ids:
        for orig, owner in sess.execute(sa.select(Post, Person).join(Person, Person.id == Post.person_id)
                                        .where(Post.id.in_(on_ids))).all():
            hidden = (orig.taken_down_at is not None or owner.taken_down_at is not None
                      or (viewer is not None and between(viewer, owner)))
            rows[orig.id] = None if hidden else {"url": url_for("social.post_page", public_id=orig.public_id),
                                                 "first": first_name(owner.display_name), "who": owner}
    for p in answers:
        got = rows.get(p.drawn_on_id) if p.drawn_on_id is not None else None
        # ON YOUR OWN DRAWING (the owner's "All yes", Nov 19, after "it shows
        # me responding to me"): "Drew back on their own drawing", one face.
        out["on"][p.id] = dict(got, own=got["who"].id == p.person_id) if got else {"gone": True}
        out["on"][p.id]["what"] = "Bloob" if on_words(p) else "drawing"
    return out


def started_with(post, viewer, most=64):
    """S, WHERE A DRAW-BACK'S FAMILY STARTED (the owner's "Yes on S", Nov 27,
    to the family mock, and its clearer line): on a draw-back's own page,
    when the one it answers is itself a draw-back, the family's first
    drawing, {"url", "first"}, for the line's end: "Drew back on Theo’s ·
    started with Mira’s" (whom they answered first, then where it began).
    Only when every drawing above the one it answers is one this viewer may
    see, by drawbacks()'s rule for that one (taken down, or a block either
    way, is not there): a family that runs through one they cannot see says
    nothing of where it started, and never names a later one as its start.
    None when the one it answers is the first drawing, or is not there."""
    sess = site().session()
    if getattr(post, "drawn_on_id", None) is None:
        return None
    at, first, steps = sess.get(Post, post.drawn_on_id), None, 0
    while at is not None and at.drawn_on_id is not None:
        if steps >= most:
            return None
        row = sess.execute(sa.select(Post, Person).join(Person, Person.id == Post.person_id)
                           .where(Post.id == at.drawn_on_id)).first()
        if row is None:
            return None
        orig, owner = row
        if (orig.taken_down_at is not None or owner.taken_down_at is not None
                or (viewer is not None and between(viewer, owner))):
            return None
        at, first, steps = orig, owner, steps + 1
    if at is None or first is None:
        return None
    return {"url": url_for("social.post_page", public_id=at.public_id), "first": first_name(first.display_name)}


def hands_states(posts, viewer, drawings=None):
    """DRAW BACK, TWO HANDS (drawback.py; the owner's "all yes", Nov 25), for
    a page of posts: what each two-hands draw-back among `posts` shows
    `viewer`, {its id: state}, one read of the originals and their makers
    and one describe of the drawings they answered for the page (`drawings`,
    the page's own describe_posts, is asked first):

      {"view": "both", "hers": her drawing's id, "first": her first name}
          her drawing is shown to them: the two together, and the three
          views on its own page;
      {"view": "removed", "first": her first name, or None}
          her drawing is gone (she deleted it, or it was taken down, or she
          or her account was): his strokes alone, "Ana’s drawing was
          removed" (the first answer); her name only while she is here, not
          taken down and no block stands between her and the viewer;
      {"view": "hidden"}
          a block stands between her and the viewer, either way: his strokes
          alone, "The original isn’t shown to you" (the third answer).

    Posts that are not two hands are not in it: a joined draw-back from
    before plays as it always has (the eighth answer)."""
    twos = [p for p in posts if getattr(p, "two_hands", False) and getattr(p, "id", None) is not None]
    if not twos:
        return {}
    from skribl import describe_posts
    sess = site().session()
    on_ids = {p.drawn_on_id for p in twos if p.drawn_on_id is not None}
    origs = ({o.id: (o, who) for o, who in sess.execute(sa.select(Post, Person).join(Person, Person.id == Post.person_id)
                                                        .where(Post.id.in_(on_ids))).all()} if on_ids else {})
    owner_ids = {p.drawn_on_owner_id for p in twos if p.drawn_on_owner_id is not None}
    owners = ({x.id: x for x in sess.execute(sa.select(Person).where(Person.id.in_(owner_ids))).scalars()}
              if owner_ids else {})
    lines = dict(drawings or {})
    ask = sorted({p.drawn_on_skribl_id for p in twos if p.drawn_on_skribl_id and p.drawn_on_skribl_id not in lines})
    if ask:
        lines.update(describe_posts(ask, viewer_id=viewer.public_id if viewer else None))
    out = {}
    for p in twos:
        owner = owners.get(p.drawn_on_owner_id)
        named = (owner is not None and owner.taken_down_at is None
                 and not (viewer is not None and between(viewer, owner)))
        first = first_name(owner.display_name) if named else None
        got = origs.get(p.drawn_on_id) if p.drawn_on_id is not None else None
        if got is None or not p.drawn_on_skribl_id:
            out[p.id] = {"view": "removed", "first": first}
            continue
        o, who = got
        if o.taken_down_at is not None or who.taken_down_at is not None:
            out[p.id] = {"view": "removed", "first": first}
        elif viewer is not None and between(viewer, who):
            out[p.id] = {"view": "hidden"}
        elif p.drawn_on_skribl_id not in lines:
            # Not described to them: deleted in Skribl, or withheld.
            out[p.id] = {"view": "removed", "first": first}
        else:
            out[p.id] = {"view": "both", "hers": p.drawn_on_skribl_id, "first": first_name(who.display_name),
                         "name": who.display_name, "handle": who.handle, "own": who.id == p.person_id,
                         # Her drawing's own line, for the view of hers alone,
                         # and whether it has its sharp picture to rest on.
                         "line": (lines.get(p.drawn_on_skribl_id) or {}).get("line"),
                         "sharp": bool((lines.get(p.drawn_on_skribl_id) or {}).get("sharp"))}
    return out


def hands_lines(ids):
    """The line both hands make (TwoHands.line_json), for the two-hands
    draw-backs `ids` shown both, and which of them have the sharp picture of
    both: ({post id: line}, {post ids}), one read that never touches a
    picture."""
    import json
    from .models import TwoHands
    if not ids:
        return {}, set()
    out, sharp = {}, set()
    for pid, raw, large in site().session().execute(sa.select(TwoHands.post_id, TwoHands.line_json, TwoHands.large.isnot(None))
                                                    .where(TwoHands.post_id.in_(sorted(ids)))).all():
        if large:
            sharp.add(pid)
        try:
            line = json.loads(raw) if raw else None
        except (TypeError, ValueError):
            line = None
        if isinstance(line, dict):
            out[pid] = line
    return out, sharp


def hands_rest(skribl_id, sharp):
    """What both hands rest on, for a drawing's `sk`: `poster`, the picture of
    both as a card, which every small picture frames (a quote, a tile, the
    answers); and `poster_sharp`, the same alone and sharp where it was kept
    (hands_picture ?w=l), for the player in a post, as every other drawing
    rests there (the owner, Dec 31, of a draw-back on Home: "First looks low
    res?"; it had rested on the card, drawn up to more than three times its
    size)."""
    return {"poster": url_for("social.hands_picture", skribl_id=skribl_id),
            "poster_sharp": url_for("social.hands_picture", skribl_id=skribl_id, w="l") if sharp else None}


#: HER SAY, WHO CAN DRAW BACK ON A POST: what its maker may choose, in the
#: pill's order. "everyone" is kept as nothing (Post.drawback_by).
WHO = ("everyone", "follow", "nobody")


def drawback_by(post):
    """Who can draw back on `post`, as its maker chose: "everyone" (where
    every post starts, and every post from before the choice), "follow" or
    "nobody"."""
    by = getattr(post, "drawback_by", None)
    return by if by in WHO else "everyone"


def quote_by(post):
    """Who can quote `post`, as its maker chose (Talking, mocked: the owner's
    "all yes", Nov 28): as drawback_by."""
    by = getattr(post, "quote_by", None)
    return by if by in WHO else "everyone"


def comment_by(post):
    """Who can comment on `post`, as its maker chose (B06: the owner's "Yes
    to all", Dec 18, to its mock): as drawback_by. A reply is a comment, so
    replies follow it too."""
    by = getattr(post, "comment_by", None)
    return by if by in WHO else "everyone"


def comment_open_to(posts, viewer):
    """HER SAY, WHO CAN COMMENT: the ids of those of `posts` whose maker lets
    `viewer` comment on them, by open_to's one rule (its maker always can)."""
    return open_to(posts, viewer, comment_by)


def quote_open_to(posts, viewer):
    """HER SAY, WHO CAN QUOTE: the ids of those of `posts` whose maker lets
    `viewer` quote them, by open_to's one rule (its maker always can)."""
    return open_to(posts, viewer, quote_by)


def open_to(posts, viewer, say=None):
    """HER SAY, WHO CAN DRAW BACK (the owner's "All yes to everything", Nov
    20, to the Her say mock): the ids of those of `posts` (the site's rows)
    whose maker lets `viewer` draw back on them. THE ONE RULE that the row's
    pen, the answer bar's Draw back, the composer's way in (post_drawback)
    and the post itself (_drawing_back) all read:

    - its maker always can, whatever it is set to (on "nobody" too: the
      mock's choice 6);
    - "everyone", where every post starts, is anybody signed in;
    - "follow" is whoever its maker follows NOW (unfollowed, the pen goes;
      what they drew back before stays), read once for the page;
    - "nobody" is nobody else.

    Whether its drawing CAN be drawn back on is another question
    (drawback.drawable), and so is whether the viewer may see the post at
    all (reposts.quotable): this is only her say."""
    out, ask = set(), {}
    for p in posts:
        pid = getattr(p, "id", None)
        if pid is None:
            continue
        by = (say or drawback_by)(p)
        if by == "everyone" or (viewer is not None and p.person_id == viewer.id):
            out.add(pid)
        elif by == "follow" and viewer is not None:
            ask.setdefault(p.person_id, []).append(pid)
    if ask:
        from .follows import followers_among
        for maker in followers_among(viewer, list(ask)):
            out.update(ask[maker])
    return out


def on_it(words):
    """Whether a pen has anything to be laid on in them (bloob_drawing's payload): a letter it can write, or their own picture."""
    return any(words["frames"][0][k] for k in ("strokes", "photo"))


def under_the_pen(post, me, side=None, answer=None):
    """WHAT SOMEBODY DRAWS BACK ON, AS A DRAWING: (drawing, which side it is). A
    paper has two sides, and it is the one they are LOOKING AT (`side`, as the
    page they pressed on says it: "bloob" its words, "skribl" its drawing; nothing
    said, the one in front). Words with nothing behind them are all there is,
    whatever was said. Its words come as the pen's own lines (Skribl's
    bloob_drawing), so nothing after this knows one from the other. (None, ...)
    for what this person may not see, or that is not there.

    WORDS THAT ARE JUST FOR THEIR MAKER are in no answer of anybody's: their
    maker, looking at them, is given the drawing they are on. So is somebody
    looking at words with not a letter a pen can write and no picture of them
    (on_it): there is a drawing there to answer, and not an empty paper.

    `answer`, what was drawn on it, as it is posted: then her song is data, to
    post again with the two; and HER WORDS ARE LAID ON THE PAPER IT WAS DRAWN ON.
    A Bloob's paper is as tall as its words, so a line more of hers, written while
    somebody drew on them, made it another shape than theirs, and what they had
    drawn could never be posted. Words taken back altogether are no longer there to
    answer, as a drawing that is gone is not."""
    from skribl import bloob_drawing, describe_posts, read_payload
    sid, who = post.skribl_id, me.public_id
    front = (describe_posts([sid], viewer_id=who).get(sid) or {}).get("front")
    if front == "alone" or (side if side in ("bloob", "skribl") else "bloob" if front else "skribl") == "bloob":
        got = bloob_drawing(sid, viewer_id=who, inline_media=answer is not None, on=(answer or {}).get("canvasSize"))
        if answer is not None or front == "alone" or (got and on_it(got)):
            return got, "bloob"
    return read_payload(sid, viewer_id=who, inline_media=answer is not None), "skribl"


def hands_said(posts, drawings, viewer):
    """WHAT A DRAW-BACK SAYS OF ITS HANDS (drawback.py; the walkthrough's
    mocks, choice 6, the owner's "all yes", Nov 19), for a page of posts:
    {a draw-back's id: {"parts": [ms, ...] in the order they play, "total":
    their sum, "people": how many people they are, "by": "Ana + Theo" for
    its play button, or None}}. Its line
    says the parts ("Drawn in 15 sec + 5 sec"), its play button who and the
    whole ("Ana + Theo · 20 sec").

    THE NAMES ARE SAID ONLY WHEN EVERY HAND CAN BE NAMED TO THIS VIEWER: each
    still here, not taken down, and no block either way; otherwise the play
    button says the time as any card does. One person's own two sittings
    (a draw-back on their own drawing) name nobody: the card says whose it is.

    FROM BEFORE THE HANDS WERE KEPT (hands_json empty), said from the two
    drawings' stored lines while the original is there and is one hand's
    (drawback.hands_from_lines; `drawings` is the page's describe_posts, the
    original's asked for when it is not on the page); otherwise nothing, and
    the card says what its drawing says, as before."""
    from .drawback import by_words, hands_from_lines, read_hands
    answers = [p for p in posts if getattr(p, "is_drawback", False) and getattr(p, "id", None) is not None]
    if not answers:
        return {}
    sess = site().session()
    got = {p.id: read_hands(getattr(p, "hands_json", None)) for p in answers}
    old = [p for p in answers if not got[p.id] and p.drawn_on_id is not None and p.drawn_on_owner_id is not None]
    if old:
        origs = {o.id: o for o in sess.execute(sa.select(Post).where(Post.id.in_({p.drawn_on_id for p in old}))).scalars()}
        lines = dict(drawings)
        ask = [o.skribl_id for o in origs.values() if o.skribl_id and not o.is_drawback and o.skribl_id not in lines]
        if ask:
            from skribl import describe_posts
            lines.update(describe_posts(ask, viewer_id=viewer.public_id if viewer else None))
        for p in old:
            o = origs.get(p.drawn_on_id)
            if o is None or o.is_drawback or o.taken_down_at is not None:
                continue
            got[p.id] = hands_from_lines((lines.get(o.skribl_id) or {}).get("line"), (lines.get(p.skribl_id) or {}).get("line"),
                                         p.drawn_on_owner_id, p.person_id)
    ids = {pid for h in got.values() if h for pid, _ in h if pid is not None}
    people = {x.id: x for x in sess.execute(sa.select(Person).where(Person.id.in_(ids))).scalars()} if ids else {}
    out = {}
    for p in answers:
        h = got.get(p.id)
        if not h or len(h) < 2:
            continue
        names, seen = [], set()
        for pid, _ in h:
            who = people.get(pid)
            if who is None or who.taken_down_at is not None or (viewer is not None and between(viewer, who)):
                names = None
                break
            if pid not in seen:
                seen.add(pid)
                names.append(first_name(who.display_name))
        # (Words drawn back on are a hand that says no time: a post keeps none.)
        out[p.id] = {"parts": [ms for _, ms in h if ms], "total": sum(ms for _, ms in h),
                     # How many people the hands are, for a line with too many
                     # parts to say one by one (one gone counts as one more).
                     "people": len({pid for pid, _ in h if pid is not None}) + sum(1 for pid, _ in h if pid is None),
                     "by": by_words(names) if names and len(names) > 1 else None}
    return out


#: The most characters of a picture a two-hands draw-back keeps beside it
#: (TwoHands.picture): Skribl's own cap on a drawing's card (MAX_CARD_BYTES,
#: 2,000,000 bytes) as base64 says it, and its prefix.
PICTURE_MAX = 2_700_000


def _picture(raw, sharp=False):
    """`raw` if it is a picture the site may keep and serve (a data: URL of a
    PNG or a JPEG, its base64 whole, within PICTURE_MAX), else None. Never
    anything a browser would run (an SVG). `sharp`, a WebP too: the sharp
    one is one where the browser writes them (Skribl's lib/postedcard.js)."""
    if not isinstance(raw, str) or len(raw) > PICTURE_MAX:
        return None
    head, _, data = raw.partition(",")
    if head not in ("data:image/png;base64", "data:image/jpeg;base64") + (("data:image/webp;base64",) if sharp else ()) or not data:
        return None
    try:
        base64.b64decode(data, validate=True)
    except (ValueError, TypeError):
        return None
    return raw


#: The most an answer's tile may be, as its data: URL (lib/postedcard.js
#: tile: 160x120, a few KB). One past it is not kept, and the answers line
#: shows that draw-back whole.
TILE_MAX = 96_000


def _tile_picture(raw):
    """A draw-back's tile the site may keep (AnswerTile): a picture as
    _picture() reads one, and small, within TILE_MAX; else None."""
    if not isinstance(raw, str) or len(raw) > TILE_MAX:
        return None
    return _picture(raw)


def hands_api(view):
    """Where the in-post player asks for a two-hands draw-back's drawing as
    `view` plays it (hands_drawing): the address it adds the drawing's id to
    (Skribl's skribl_inline `api`)."""
    return url_for("social.hands_drawing", view=view, skribl_id="_")[:-2]


def said_line(line, said):
    """A draw-back's line as its players are handed it (Skribl's line, with
    what hands_said found): "drawn" the hands' own times together, "parts"
    each of them, "by" who they are. None stays None: Skribl does not know
    the drawing's line."""
    if not line or not said:
        return line
    out = dict(line, drawn=said["total"], parts=said["parts"], people=said["people"])
    if said.get("by"):
        out["by"] = said["by"]
    return out


def cards(entries, viewer, words=True, aligned=False):
    """What each card shows: the post (a drawing shown outside a post is a
    post whose words are its title), its author, and its drawing's size, line,
    plays, ground and whether it is on a picture as Skribl describes them for
    `viewer` (None where it cannot be had: deleted or withheld since, or a
    quote of words alone, which has none); how many comments; where it goes,
    and its Delete. A REPOST's card (reposts.py) is the original's, with who
    reposted it (`by`); a QUOTE's carries the original small (`quote`).
    `words`: whether the cards show their words, whose mentions are then
    read (mentions.links, one read for the page); a tile (the Gallery's, a
    draw-back's) shows none, and reads none. A COMMENT'S CARD (kind "c": a
    comment or a reply reposted, or kept in Bookmarks; the comment thread,
    step 3) is comments.world_cards's, in its place among them; one the
    viewer is not shown has no card, or with `aligned` (one for each entry:
    follows.home_cards puts its markers between them) None in its place."""
    from skribl import describe_posts
    from .comments import counts, world_cards
    from .likes import stats
    from .mutes import muted_ids
    from .reposts import Quoted, makers_of, stats as repost_stats
    from .signature import bring as bring_names, signature_of
    every = [e if isinstance(e, dict) else _entry(*e) for e in entries]
    # A COMMENT OR A REPLY OUT IN THE WORLD (the comment thread, step 3:
    # reposted, or kept in Bookmarks) is a card of its own, made by
    # comments.world_cards (the way to it, then it); one this viewer is not
    # shown makes none. The posts and drawings are read together below.
    said_c = iter(world_cards([e for e in every if e["kind"] == "c"], viewer))
    entries = [e for e in every if e["kind"] != "c"]
    # WHOM THIS VIEWER MUTED (mutes): their ⋯ says Unmute. Read once a request.
    muted = muted_ids(viewer)
    # WHAT THE QUOTES QUOTE (reposts): the originals in one read, their
    # drawings in the page's one describe_posts below.
    quoted = Quoted([e["post"] for e in entries if e["kind"] == "p"], viewer)
    # A drawing shown outside a post is asked too, in the same one read: the
    # listing it came from says no ground and no picture, and a tile lays
    # its box in them as a post's does (_gallery.html plate_ground and
    # plate_fill).
    drawings = describe_posts([e["post"].skribl_id if e["kind"] == "p" else e["sk"]["id"] for e in entries]
                              + quoted.skribls, viewer_id=viewer.public_id if viewer else None)
    makers = makers_of(drawings, quoted.drawing_ids)
    # PIN THIS POST (pins.py): which post of theirs this viewer pinned, read
    # once a page, for the ⋯'s words on their own cards.
    from .pins import pinned_id
    my_pin = pinned_id(viewer)
    # QUIET THIS POST (quiet.py): the posts this viewer quieted, for the ⋯'s
    # words on every card.
    from .quiet import quiet_post_ids
    hushed = quiet_post_ids(viewer)
    # WHO CAN QUOTE (Talking, mocked): which of these posts this viewer may
    # quote (Quote in the repost sheet shows only there).
    quote_ok = quote_open_to([e["post"] for e in entries if e["kind"] == "p"], viewer)
    # HOW MANY COMMENTS each card says (phase 2; a drawing's too, since every
    # drawing has comments): what its page will show this viewer, so a block
    # or a takedown is neither shown nor counted.
    said = counts(viewer, posts=[e["post"].id for e in entries if e["kind"] == "p"],
                  drawings=[e["sk"]["id"] for e in entries if e["kind"] == "s"])
    # HOW MANY LIKES, and whether one is this viewer's (likes, phase 2): every
    # card's at once, by the same rules (nobody hidden counted).
    liked = stats(viewer, posts=[e["post"].id for e in entries if e["kind"] == "p"],
                  drawings=[e["sk"]["id"] for e in entries if e["kind"] == "s"])
    # WHICH ARE THIS VIEWER'S BOOKMARKS (bookmarks): their ⋯ says Remove
    # bookmark. Theirs alone, and never how many: one read a kind.
    from .bookmarks import marked
    kept = marked(viewer, posts=[e["post"].id for e in entries if e["kind"] == "p"],
                  drawings=[e["sk"]["id"] for e in entries if e["kind"] == "s"])
    # HOW MANY REPOSTS AND QUOTES, and whether a repost is this viewer's
    # (reposts): every card's at once, counted by the same rules.
    shared = repost_stats(viewer, posts=[e["post"].id for e in entries if e["kind"] == "p"],
                          drawings=[e["sk"]["id"] for e in entries if e["kind"] == "s"])
    # WHOM THEIR WORDS MENTION (mentions): every card's in one read, so each
    # @handle that is somebody is a link to them (a drawing's title takes none).
    from .mentions import links
    named = links(posts=[e["post"].id for e in entries if e["kind"] == "p"]) if words else {}
    # DRAW BACK (drawback.py): how many draw-backs each post has, and on a
    # draw-back whose drawing it answers; one read each for the page.
    backs = drawbacks([e["post"] for e in entries if e["kind"] == "p"], viewer)
    # ...and THE ANSWERS LINE under each drawing that has any (answers_of):
    # the newest three by the count's own rules, and who.
    answered = answers_of([e["post"] for e in entries if e["kind"] == "p"], viewer, backs["n"])
    # ...and whose maker lets this viewer draw back (Her say: open_to).
    may = open_to([e["post"] for e in entries if e["kind"] == "p"], viewer)
    # ...and what each draw-back says of its hands (hands_said): its line's
    # "drawn in" is their own times, never the joined drawing's, in which
    # hers plays squeezed.
    whose = hands_said([e["post"] for e in entries if e["kind"] == "p"], drawings, viewer)
    # ...and, on a TWO-HANDS draw-back (drawback.py), whether her drawing is
    # shown to this viewer: both hands, with the picture and the line both
    # make, or his strokes alone and why (hands_states).
    hands = hands_states([e["post"] for e in entries if e["kind"] == "p"], viewer, drawings)
    both_lines, both_sharp = hands_lines([pid for pid, st in hands.items() if st["view"] == "both"])
    # THE NAMES of whoever made one that has words, in one read; a page with none of them asks for nothing.
    bring_names([e["who"].id for e in entries if (drawings.get(e["post"].skribl_id if e["kind"] == "p" else e["sk"]["id"]) or {}).get("bloob")])
    made = {}
    for e in entries:
        who = e["who"]
        if e["kind"] == "p":
            p = e["post"]
            sk = drawings.get(p.skribl_id)
            st = hands.get(p.id)
            if sk is not None and st is not None and st["view"] == "both":
                # TWO HANDS, BOTH SHOWN: the player plays the two together from
                # the site (hands_drawing), resting on the picture of both
                # (hands_picture), its line the two together's; and his own
                # line kept for the view of his alone (post.html).
                st = dict(st, his_line=sk.get("line"), apis={v: hands_api(v) for v in ("both", "hers", "his")})
                # ONE FROM BEFORE THE SHARP PICTURE WAS KEPT, on a page of its
                # maker's: that page makes it, once (hands_mend). Not one in a
                # wrapping paper: it rests on the wrap, which is not in its lines.
                if viewer is not None and viewer.id == who.id and p.id not in both_sharp and sk.get("wrap") is None:
                    st["mend"] = url_for("social.hands_mend", skribl_id=p.skribl_id)
                sk = dict(sk, line=both_lines.get(p.id) or sk.get("line"),
                          api=st["apis"]["both"], **hands_rest(p.skribl_id, p.id in both_sharp))
            if sk is not None and p.id in whose and (st is None or st["view"] == "both"):
                # Nobody is named once the drawing it answers is gone for this
                # viewer: its card says "Drew back on a drawing" then, and its
                # play button the time alone. (A TWO-HANDS one whose original
                # is not shown plays his strokes alone, and says his own line.)
                gone_ = (backs["on"].get(p.id) or {}).get("gone")
                sk = dict(sk, line=said_line(sk.get("line"), dict(whose[p.id], by=None) if gone_ else whose[p.id]))
            url = url_for("social.post_page", public_id=p.public_id)
            gone = url_for("social.post_delete", public_id=p.public_id)
        else:
            # A drawing shown outside a post: as Skribl describes it now (its
            # ground and whether it is on a picture too). The Gallery's read
            # names its id and visibility alone (gallery._read), so one Skribl
            # no longer describes is no card there; an item that came whole
            # (a listing's own) stays as read, its ground and picture not known.
            sid = e["sk"]["id"]
            got = drawings.get(sid)
            sk = (dict(e["sk"], **got) if got is not None
                  else dict(e["sk"], ground=None, on_photo=False) if "title" in e["sk"] else None)
            p = _Shown(public_id="b-" + sid, words=_title_words((sk or {}).get("title")), skribl_id=sid,
                       created_at=e["at"])
            url = url_for("social.bloob_page", skribl_id=sid)
            gone = url_for("social.bloob_delete", skribl_id=sid)
        # WORDS ON ITS BACK have its maker's name in the corner of it, and touched, its lines become them (signature.py).
        # (With nothing behind them there is nothing for it to turn to, and no name stands there.)
        if sk is not None and sk.get("bloob") and sk.get("front") != "alone":
            sig = signature_of(who)
            sk = dict(sk, signed=dict(sig, at=sk["name_at"]) if sig and sk.get("name_at") else sig)      # (where they slid it, as they posted)
        # TAKEN DOWN (piece 5): only its maker is ever shown it, with the note.
        down = (getattr(p, "taken_down_at", None) is not None or (sk or {}).get("visibility") == "withheld"
                or getattr(who, "taken_down_at", None) is not None)
        key = ("p", p.id) if e["kind"] == "p" else ("s", p.skribl_id)
        by = e.get("by")
        mine = viewer is not None and viewer.id == who.id
        # WHETHER ITS DRAWING CAN BE DRAWN BACK ON AT ALL (a drawing of one
        # page: drawback.drawable). A photo or music is no bar since the
        # owner's yes, Nov 19: a draw-back keeps the author's. What can't is
        # the post's `undrawable`, read when it was made; a post from before
        # that keeps its pen, answered when opened ("photo" and "music"
        # recorded before the yes bar nothing now). Recolours are no bar since
        # the owner's yes, Nov 25, to the Recolor mock (each hand's kept to
        # its own lines), so a post that said "recolors" has its pen too.
        # A FLIP, PAGE FOR PAGE since Nov 25 (drawback.py): a Flip posted
        # since says what the first step can't do ("loop", "under", "beat")
        # or nothing; one posted before said "pages" for every Flip, so it
        # keeps its pen too, answered when opened, as a post from before the
        # column always was. "draw" (a page that draws itself) was refused
        # for a morning and is drawn back on now (hers, then his): its pen too.
        und = getattr(p, "undrawable", None)
        kind = (sk or {}).get("kind")
        # AND A BLOOB, whatever is behind its words or is not (FUTURE.md 6az):
        # they are faint under the pen as a drawing is (under_the_pen).
        can_back = (e["kind"] == "p" and not down and sk is not None and not getattr(p, "two_hands", False)
                    and (sk.get("front") is not None or (kind == "pad" and und not in ("pages", "hands"))
                         or (kind == "flip" and und in (None, "pages", "draw", "recolors"))))
        # AN ART POST (the map, part three): its head says its title where a
        # post's says its maker's name, with the gold Art pill beside it and
        # the artist under it; its row has no comments' cloud (it takes no
        # words: comments.On.quiet).
        art = e["kind"] == "p" and bool(getattr(p, "is_art", False))
        made[id(e)] = {"post": p, "who": who, "sk": sk, "kind": e["kind"], "down": down,
                       "art": art, "title": art_title(sk) if art else None,
                       "plays": plays_text(sk["views"]) if sk else None,
                       "comments": said.get(key, 0),
                       "likes": liked.get(key, {"n": 0, "mine": False, "at": None, "marks": []}),
                       "like": (url_for("social.like_post", public_id=p.public_id) if e["kind"] == "p"
                                else url_for("social.like_drawing", skribl_id=p.skribl_id)),
                       "url": url, "delete": gone,
                       # BOOKMARK in its ⋯ where one can be kept (bookmarks.py:
                       # what is open to everybody, as a like): never on what is
                       # taken down, nor a drawing kept link-only, which its maker
                       # alone sees.
                       "markable": not down and (e["kind"] == "p" or (sk or {}).get("visibility") == "public"),
                       "marked": key in kept,
                       # REPOSTS AND QUOTES (reposts.py): how many and whether a
                       # repost is theirs; a post can be reposted and quoted, a
                       # drawing shown outside a post quoted alone, and neither
                       # once taken down or kept link-only (where one can be
                       # bookmarked, one can be quoted).
                       "reposts": shared.get(key, {"n": 0, "mine": False}),
                       "repost": url_for("social.repost_post", public_id=p.public_id) if e["kind"] == "p" else None,
                       "quoted_url": (url_for("social.quoted_post", public_id=p.public_id) if e["kind"] == "p"
                                      else url_for("social.quoted_drawing", skribl_id=p.skribl_id)),
                       # WHO REPOSTED IT, on a repost's card (Home's Following, a
                       # Posts tab): "Mira Lopez reposted", "You reposted".
                       "by": by, "by_me": by is not None and viewer is not None and by.id == viewer.id,
                       # PIN THIS POST (pins.py): the Posts tab's first card
                       # says "Pinned" (`pinned`); the ⋯ on your own post
                       # offers Pin or Unpin (`pin`: None, or whether it is
                       # the one), never on a drawing or what is taken down.
                       "pinned": bool(e.get("pinned")),
                       "pin": ((my_pin is not None and p.id == my_pin) if e["kind"] == "p" and mine and not down else None),
                       "quiet": e["kind"] == "p" and p.id in hushed,
                       # DESCRIBE IT (post_told): on her own drawing, where her
                       # few words for somebody who can't see it are sent. (Words
                       # on their own are heard as they are: nothing to describe.)
                       "tell": ((url_for("social.post_told", public_id=p.public_id) if e["kind"] == "p" else url_for("social.bloob_told", skribl_id=p.skribl_id))
                                if mine and sk is not None and sk.get("front") != "alone" and not down else None),
                       # WHO CAN QUOTE (Talking, mocked): on her own post, for
                       # the ⋯'s pill; and on a quote of a post of the
                       # viewer's, whether their drawing is in it ("in") or
                       # taken out ("out"), for "Take my drawing out".
                       "quote_by": quote_by(p) if e["kind"] == "p" and mine and not down else None,
                       # WHO CAN COMMENT (B06): on her own post that takes
                       # words, for the ⋯'s pill and her page's quiet line.
                       "comment_by": (comment_by(p) if e["kind"] == "p" and mine and not down
                                      and not getattr(p, "is_art", False) else None),
                       "quote_ok": e["kind"] != "p" or p.id in quote_ok,
                       "detachable": (("out" if p.quote_detached_at is not None else "in")
                                      if e["kind"] == "p" and viewer is not None and getattr(p, "quoted_post_id", None)
                                      and p.quoted_owner_id == viewer.id and p.person_id != viewer.id else None),
                       "quote": (quoted.card(p, drawings, makers) if getattr(p, "is_quote", False) else None),
                       # MENTIONS (mentions.py): {as typed, in small letters:
                       # their handle now}, which said() makes links of.
                       "mentions": named.get(("p", p.id), {}) if e["kind"] == "p" else {},
                       "profile": profile_url(who.handle),
                       "mine": mine,
                       "muted": who.id in muted,
                       # DRAW BACK: the pen in the row where it can be done
                       # (`can_back`, above) AND ITS MAKER LETS THIS VIEWER
                       # (Her say, Nov 20: open_to; no pen at all for
                       # somebody who can't, as on a Flip), how many there
                       # are, and on a draw-back the post it answers and
                       # whose that is.
                       "drawable": can_back and p.id in may,
                       # HER SAY: on your own post that can be drawn back on,
                       # who you let ("everyone", "follow", "nobody"): the
                       # pill in its ⋯ and the quiet line on its page read
                       # it. None on anybody else's, and where nothing can be
                       # drawn back on (a Flip, words alone).
                       "who_draws": drawback_by(p) if can_back and mine else None,
                       "drawbacks": backs["n"].get(p.id, 0) if e["kind"] == "p" else 0,
                       # THE ANSWERS LINE (answers_of): None where there are
                       # none, on a drawing shown outside a post, and on what
                       # is taken down. Signed out too: it says something of
                       # the drawing, and is no button. Flows' cards carry
                       # none yet (watch._drawn).
                       "answers": answered.get(p.id) if e["kind"] == "p" and not down else None,
                       "drawn_on": backs["on"].get(p.id) if e["kind"] == "p" else None,
                       # TWO HANDS (hands_states): None on every other post.
                       "hands": st if e["kind"] == "p" else None}
    out = []
    for e in every:
        card = next(said_c) if e["kind"] == "c" else made[id(e)]
        if card is not None or aligned:
            out.append(card)
    return out


def _title_words(title):
    """A drawing's title, the words its maker gave it in the Pad's sheet, as
    a card's words; none for Skribl's own stand-in for no title."""
    title = (title or "").strip()
    return "" if title in ("", "Untitled Skribl") else title


class _Shown:
    """A drawing shown outside a post, as a card reads a post: its address
    (b-<the skribl's>, so no post's can match it), its title for its words,
    its skribl, when."""
    __slots__ = ("public_id", "words", "skribl_id", "created_at")

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, v)


def bloob(skribl_id, viewer):
    """A drawing shown outside a post, as its own page shows it to `viewer`:
    (Skribl's description of it, its author's person row), or None. THE ONE
    RULE its page, its comments (comments.on_drawing) and their routes read:
    Skribl describes it to them (describe_posts: deleted, or withheld or
    private to somebody else, is absent, and so is whatever the host's
    visibility policy hides); it is public, or taken down (withheld) and
    theirs; its author is one of the site's people; no block stands between
    them either way; and its author is not taken down, unless it is them.
    HIDDEN FROM THE GALLERY by its maker (the eye on their own Gallery tab:
    link-only, unlisted, since Nov 14) it is its maker's alone, as their
    Gallery shows it to them: never a face or a comment's drawing, which are
    unlisted too and no page's. Whether it is a post's drawing (whose page is
    the post's) is the caller's to ask first."""
    from skribl import describe_posts
    sid = str(skribl_id or "")
    if not sid:
        return None
    sk = describe_posts([sid], viewer_id=viewer.public_id if viewer else None).get(sid)
    author = str((sk or {}).get("user_id") or "")
    theirs = viewer is not None and author == viewer.public_id
    # Its maker still sees one taken down (withheld), with the note, and one
    # they hid from the Gallery.
    vis = (sk or {}).get("visibility")
    shown = vis == "public" or (vis in ("withheld", "unlisted") and theirs)
    if not (sk and shown and author.startswith(PERSON_PREFIX)):
        return None
    sess = site().session()
    who = sess.execute(sa.select(Person).where(Person.public_id == author)).scalar_one_or_none()
    if who is None or between(viewer, who) or (who.taken_down_at is not None and (viewer is None or viewer.id != who.id)):
        return None
    if vis == "unlisted":
        from .models import Comment
        if who.face_id == sid or sess.execute(sa.select(Comment.id).where(Comment.skribl_id == sid).limit(1)).first():
            return None
    return sk, who


def shown_elsewhere(skribl_id, viewer, skribl_blueprint="skribl"):
    """Skribl's own page for a drawing a gallery shows `viewer` that is
    nobody's on the site (made in Skribl's own Pad, say: Skribl's own /gallery
    lists every public skribl, as the site's first visit did until Nov 14), or
    None. The site has no page for it, so its card opens
    the one it has. Public to them as Skribl describes it (the host's
    visibility policy applied), and its author not one of the site's people,
    whose drawings are bloob()'s alone."""
    from skribl import describe_posts
    sid = str(skribl_id or "")
    if not sid:
        return None
    sk = describe_posts([sid], viewer_id=viewer.public_id if viewer else None).get(sid)
    if not sk or sk.get("visibility") != "public" or str(sk.get("user_id") or "").startswith(PERSON_PREFIX):
        return None
    return url_for(skribl_blueprint + ".skribl_player", public_id=sid)


def drawing_home(skribl_id, viewer):
    """Where a drawing lives on the site for `viewer`: its post's page, where
    a post holds it and they may see the post (comments.on_post, the post's
    own page's rule); its own page, where it is shown outside a post and they
    may see it (bloob); else None. THE WAY BACK FROM A DRAWING'S LINK (the
    owner's "All yes" to the link mock, Dec 9: a drawing's link at the site's
    address leads back to its post, Home for a drawing in no post): app.py
    _site_brand asks it for Skribl's player page. Never Skribl's own page
    for a drawing nobody on the site made (shown_elsewhere): that is the
    link itself."""
    sid = str(skribl_id or "")
    if not sid:
        return None
    sess = site().session()
    post = sess.execute(sa.select(Post).where(Post.skribl_id == sid)).scalar_one_or_none()
    if post is not None:
        from .comments import on_post
        return url_for("social.post_page", public_id=post.public_id) if on_post(viewer, post_id=post.id) is not None else None
    return url_for("social.bloob_page", skribl_id=sid) if bloob(sid, viewer) is not None else None


@_rests()
def home_page(skribl_blueprint="skribl"):
    """Home for somebody signed in: the row that opens the composer (the
    composer itself, its editors' compose addresses with them, is on every
    page: _compose.html), and the first page of the feed. None for nobody
    signed in, whose Home is the first visit."""
    me = current_person()
    if me is None:
        return None
    # FOLLOWING OR EVERYONE (follows): their own pick, else Following once
    # they follow somebody, Everyone before that.
    from .follows import home_cards, home_items, home_shows, home_top
    items, nxt, show = home_items(me, home_shows(me))
    note = request.args.get("note")
    # NEW DRAWINGS (follows.home_new): where this page begins, to ask what
    # has come in above it.
    return _page("feed.html", here="home", cards=home_cards(items, me), next=nxt, show=show, token=csrf_token(),
                 note=note if note in NOTES else None, top=home_top(items))


def register(bp, skribl_blueprint="skribl"):
    """Add the posts' routes to the site's blueprint."""

    @bp.get("/p/<public_id>/drawback")
    @_rests(json_answer=True)
    def post_drawback(public_id):
        """DRAW BACK, for the composer: the drawing to lay under the pen, or the
        words as one (under_the_pen; ?side= the side they are looking at, and
        `side` the one it is), ({payload, first, side}), open to the person signed in as a like asks
        (reposts.quotable), one its maker lets them draw back on (Her say:
        open_to) and one that can be drawn back on (drawback.drawable);
        "drawback_gone", "drawback_closed" or "drawback_unsupported"
        otherwise. Only what Skribl would serve this viewer (read_payload)."""
        from .drawback import drawable
        from .reposts import quotable
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        on = quotable(me, "p", public_id) if 0 < len(public_id) <= 32 else None
        original, side = (under_the_pen(on.post, me, request.args.get("side"))
                          if on is not None and on.post is not None and on.post.skribl_id else (None, None))
        if original is None:
            return _json_error("drawback_gone", 404)
        # HER SAY: closed to them since the page they pressed was made (the
        # pen is not on a page made now). Said kindly, and not why.
        if on.post.id not in open_to([on.post], me):
            return _json_error("drawback_closed", 403)
        # TWO HANDS, THE FIRST STEP: one original and one answer (the
        # seventh answer), so a two-hands draw-back is not drawn back on yet.
        why = "hands" if getattr(on.post, "two_hands", False) else "words" if side == "bloob" and not on_it(original) else drawable(original)
        if why:
            return _json_error("drawback_unsupported", 400, why=why)
        resp = jsonify({"payload": original, "first": first_name(on.owner.display_name), "own": on.owner.id == me.id, "side": side})
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    def _hands_open(skribl_id, me):
        """A two-hands draw-back by its drawing's id, as `me` may see it
        (comments.on_post's rule, as its page's), with what it shows them
        (hands_states): (post, state), or None."""
        from .comments import on_post
        sid = str(skribl_id or "")
        if not (0 < len(sid) <= 32):
            return None
        row = site().session().execute(sa.select(Post).where(Post.skribl_id == sid, Post.two_hands.is_(True))
                                       .limit(1)).scalar_one_or_none()
        if row is None:
            return None
        if on_post(me, public_id=row.public_id) is None:
            return None
        return row, hands_states([row], me)[row.id]

    @bp.get("/hands/play/<view>/<skribl_id>")
    @_rests(json_answer=True)
    def hands_drawing(view, skribl_id):
        """DRAW BACK, TWO HANDS (drawback.py): a two-hands draw-back's
        drawing as `view` plays it, for the in-post player (its `api`, in
        Skribl's envelope: {"skribl": ...}): "both", hers then his; "hers";
        "his". Only while her drawing is shown to the viewer: otherwise the
        page plays his own drawing from Skribl, and this is as gone as a
        drawing never made. Each read as the viewer may see it
        (read_payload); nothing of hers is ever kept in his. Both and his
        alone count a play of his drawing, as Skribl's own route would
        (skribl.count_play)."""
        from skribl import count_play, read_payload
        from .drawback import VIEWS, view as as_viewed
        me = current_person()
        got = _hands_open(skribl_id, me) if view in VIEWS else None
        if got is None or got[1]["view"] != "both":
            return _json_error("gone", 404)
        row = got[0]
        who = me.public_id if me else None
        hers, mine = read_payload(row.drawn_on_skribl_id, viewer_id=who), read_payload(row.skribl_id, viewer_id=who)
        out = as_viewed(hers, mine, view) if hers is not None and mine is not None else None
        if out is None:
            return _json_error("gone", 404)
        # A PLAY OF HIS DRAWING, counted as Skribl's own player's fetch is
        # (once a viewer a day): Both, which a card plays, and his alone.
        # Hers alone counts nothing toward hers, as a draw-back's play never
        # did; it is her drawing as he answered it, on his post.
        # (`rest`: nobody is playing it; its maker's page is making its picture, hands_mend.)
        if view in ("both", "his") and request.args.get("rest") != "1":
            count_play(row.skribl_id, viewer_id=who)
        resp = jsonify({"skribl": out})
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.get("/hands/picture/<skribl_id>")
    @_rests()
    def hands_picture(skribl_id):
        """The picture a two-hands draw-back rests on while her drawing is
        shown to the viewer: both hands (TwoHands.picture; ?w=l, the sharp
        one, TwoHands.large, as Skribl's poster takes it). Not shown to
        them, or none kept (an older Pad sent none), his own drawing's
        picture, as Skribl serves it."""
        from .models import TwoHands
        me = current_person()
        got = _hands_open(skribl_id, me)
        pic, sharp = None, request.args.get("w") == "l"
        if got is not None and got[1]["view"] == "both":
            pic = site().session().execute(sa.select(TwoHands.large if sharp else TwoHands.picture).where(TwoHands.post_id == got[0].id)).scalar()
        if not _picture(pic, sharp):
            return redirect(url_for(skribl_blueprint + ".skribl_poster", public_id=str(skribl_id or "_")[:32], w="l" if sharp else None))
        head, _, data = pic.partition(",")
        resp = current_app.response_class(base64.b64decode(data), mimetype=head[5:].split(";")[0])
        # KEPT, SHOWN AT ONCE AND ASKED AGAIN QUIETLY, WHERE ANYBODY MAY SEE
        # IT, as Skribl's poster (PICTURE_KEPT, above; the speed check, Nov
        # 29, and Dec 1): both hands as anybody signed out is shown them,
        # with an ETag, the 304 only ever answered here after _hands_open has
        # run again for this viewer. Both hands as only some are shown them
        # stay `private, no-store`.
        anybody = me is None
        if not anybody:
            out = _hands_open(skribl_id, None)
            anybody = out is not None and out[1]["view"] == "both"
        if not anybody:
            resp.headers["Cache-Control"] = "private, no-store"
            return resp
        resp.headers["Cache-Control"] = PICTURE_KEPT
        resp.add_etag()
        return resp.make_conditional(request)

    @bp.post("/hands/picture/<skribl_id>")
    @_rests(json_answer=True)
    def hands_mend(skribl_id):
        """THE SHARP PICTURE OF BOTH HANDS, FOR A DRAW-BACK POSTED BEFORE ONE
        WAS KEPT: {"large"}, a data: URL, made from its own lines by a page of
        whoever posted it (bothsharp.js), who could have sent any picture with
        it then. Once: one that is there is never written over. Theirs alone,
        and only while hers is shown to them."""
        from .models import TwoHands
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("mend", me.public_id):
            return _json_error("slow", 429)
        got = _hands_open(skribl_id, me)
        if got is None or got[0].person_id != me.id or got[1]["view"] != "both":
            return _json_error("gone", 404)
        body = request.get_json(silent=True)
        large = _picture(body.get("large") if isinstance(body, dict) else None, sharp=True)
        if large is None:
            return _json_error("no_picture", 400)
        kept = site().session().execute(sa.update(TwoHands).where(TwoHands.post_id == got[0].id, TwoHands.large.is_(None)).values(large=large)).rowcount
        return jsonify({"ok": True, "kept": bool(kept)})

    def _tile_shown(found, viewer):
        """Whether a draw-back's tile is shown to `viewer`: as its post is
        (post_page's rule: nobody either side of a block, nothing taken down
        but to its own maker)."""
        if found is None:
            return False
        post, who = found
        mine = viewer is not None and who.id == viewer.id
        if between(viewer, who):
            return False
        return mine or (post.taken_down_at is None and who.taken_down_at is None)

    @bp.get("/p/<public_id>/tile")
    @_rests()
    def answer_tile(public_id):
        """WHAT ONE PERSON ADDED, CUT CLOSE (AnswerTile; Draw-backs on Home,
        the owner's 2): a draw-back's tile, for the answers line on a card.
        Shown as its post is (_tile_shown); none kept (a draw-back made in an
        editor from before), its own drawing's small card, by the poster's
        own rules. A post that is not shown is not found."""
        from .models import AnswerTile
        found = site().session().execute(sa.select(Post, Person).join(Person, Post.person_id == Person.id)
                                         .where(Post.public_id == str(public_id or "")[:40])).first()
        me = current_person()
        if not _tile_shown(found, me) or not found[0].is_drawback:
            return _page("post_gone.html", 404, here="post")
        post = found[0]
        pic = site().session().execute(sa.select(AnswerTile.picture).where(AnswerTile.post_id == post.id)).scalar()
        if not _picture(pic):
            return redirect(url_for(skribl_blueprint + ".skribl_poster", public_id=post.skribl_id or "_", w="s"))
        head, _, data = pic.partition(",")
        resp = current_app.response_class(base64.b64decode(data), mimetype=head[5:].split(";")[0])
        # KEPT, SHOWN AT ONCE AND ASKED AGAIN QUIETLY, WHERE ANYBODY MAY SEE
        # IT, as Skribl's poster and the picture of both hands (PICTURE_KEPT,
        # above): a tile anybody signed out is shown is kept with an ETag,
        # the 304 only ever answered here after _tile_shown has run again for
        # this viewer; one only some are shown stays `private, no-store`.
        if not _tile_shown(found, None):
            resp.headers["Cache-Control"] = "private, no-store"
            return resp
        resp.headers["Cache-Control"] = PICTURE_KEPT
        resp.add_etag()
        return resp.make_conditional(request)

    @bp.post("/posts")
    @_rests(json_answer=True)
    def post_new():
        """A post: the words, and the drawing the editor handed back, or
        the words alone. The skribl and the row land in one transaction, or
        neither does. A QUOTE
        (reposts.py; the composer's Quote) names what it quotes, {"quote": a
        post's address}, {"quote_drawing": a drawing's id} or (the comment
        thread, step 3) {"quote_comment": a comment's address}, open to them
        as a like asks; its words, its own drawing, or both."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("post", "person|" + me.public_id):
            return _json_error("limited", 429)
        if site().session().execute(sa.select(Person.taken_down_at).where(Person.id == me.id)).scalar() is not None:
            # Taken down (piece 5): nothing new is shared from the account.
            return _json_error("taken_down", 403)
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            return _json_error("no_drawing", 400)
        # PRESSED AGAIN (the Bluesky diagnostic, Nov 28): the composer's own
        # key for this post, {"key"}. A post it made already (its answer lost
        # on the way back) is answered as made, and nothing is made twice.
        key = body.get("key")
        if key is not None:
            if not (isinstance(key, str) and _KEY_RE.fullmatch(key)):
                return _json_error("bad", 400)
            made_by_key = site().session().execute(
                sa.select(Post.public_id, Post.skribl_id).where(Post.person_id == me.id, Post.client_key == key)).first()
            if made_by_key is not None:
                from skribl import describe_posts, read_bloob
                sid = made_by_key[1]
                words = read_bloob(sid, viewer_id=me.public_id) if sid else None
                told = (describe_posts([sid], viewer_id=me.public_id).get(sid) or {}).get("told") if sid else None
                return jsonify({"ok": True, "post": made_by_key[0], "again": True, **({"bloob": words["for"]} if words else {}), **({"told": True} if told else {}),
                                "go": url_for("social.post_page", public_id=made_by_key[0], **({"note": JUST_POSTED} if sid else {}))})
        words, problem = check_words(body.get("words"))
        if problem:
            return _json_error(problem, 400)
        quoting, refusal = _quoting(me, body)
        if refusal is not None:
            return refusal
        # AN ART POST (the map, part three: the owner's "all yes, go", Dec 8;
        # docs/SOCIAL-SITE.md section 81): {"art": true, "title"}, a new
        # drawing alone, posted as art under its title (UNTITLED when blank).
        # Never beside words, a quote, a draw-back or an older drawing: an
        # art post is the drawing and nothing else (ck_social_posts_art_alone).
        art = body.get("art")
        title = None
        if art is not None:
            if art is not True:
                return _json_error("bad", 400)
            if words or quoting is not None or body.get("draw_back") is not None or body.get("skribl") is not None:
                return _json_error("art_alone", 400)
            title, problem = check_title(body.get("title"))
            if problem:
                return _json_error(problem, 400)
        # HER SAY, WHO CAN DRAW BACK ON IT (the composer's quiet line and its
        # pill): {"drawback_by": "follow" or "nobody"}; nothing, or
        # "everyone", leaves it open. Anything else is refused, never read
        # as open: she asked for something.
        by = body.get("drawback_by")
        if by is not None and by not in WHO:
            return _json_error("bad", 400)
        # NEW POSTS START AS… (Settings; Talking, mocked): what the composer
        # did not say is the person's own default.
        if "drawback_by" not in body:
            by = me.new_drawback_by
        by = None if by == "everyone" else by
        if body.get("draw_back") is not None:
            # DRAW BACK (drawback.py): the answer's strokes, joined here to
            # the original's (or, two hands, kept alone and pointing to it),
            # never beside a quote or an older drawing.
            if quoting is not None or body.get("skribl") is not None:
                return _json_error("one_drawing", 400)
            joined, refusal = _drawing_back(me, body.get("draw_back"), body.get("payload"), body.get("draw_back_side"))
            if refusal is not None:
                return refusal
            body = dict(body, payload=joined["payload"])
            quoting = joined["columns"]
            both = joined.get("both")
            tile = joined.get("tile")
        else:
            both = tile = None
        if body.get("skribl") is not None:
            # ONE OF YOUR OLDER DRAWINGS (the composer's Yours, Drawings),
            # never beside a new one: a post holds one drawing.
            if body.get("payload") is not None:
                return _json_error("one_drawing", 400)
            return _post_older(me, words, body.get("skribl"), quoting, by, key)
        payload = body.get("payload")
        if payload is None and (quoting is not None or words):
            # WORDS ALONE: a quote of words alone (the original brings its
            # drawing; with no words it would be a repost, which the sheet's
            # Repost makes), or a post of words alone (the owner's "I like
            # your pick", Nov 16, to A on the words-only mock: a person can
            # post without a drawing or a Flip, as a comment can).
            if not words:
                return _json_error("quote_empty", 400)
            row = Post(public_id=new_public_id(8), person_id=me.id, words=words, skribl_id=None, client_key=key,
                       quote_by=getattr(me, "new_quote_by", None), comment_by=getattr(me, "new_comment_by", None), **(quoting or {}))
            sess = site().session()
            sess.add(row)
            sess.flush()
            mentioned(row)
            return jsonify({"ok": True, "post": row.public_id,
                            "go": url_for("social.post_page", public_id=row.public_id)})
        if payload is None:
            # Nothing at all: no words, no drawing, nothing quoted.
            return _json_error("empty", 400)
        if not isinstance(payload, dict):
            return _json_error("no_drawing", 400)
        from skribl import SkriblRejected, SkriblUnavailable, create_post
        drawing = dict(payload)
        # WHAT THE PAYLOAD SAYS, AND NOTHING ELSE: public only if it says so
        # (the editor's "Show in the Skribls gallery", which this site's
        # composer no longer asks for: the header), its caption only with it;
        # the title is the post's own first words (set here, not trusted).
        gallery = drawing.get("visibility") == "public"
        drawing["visibility"] = "public" if gallery else "unlisted"
        # An art post's title is the one its maker gave it (check_title).
        drawing["title"] = title if art else title_from(words)
        caption = str(drawing.get("caption") or "").strip() if gallery else ""
        if caption:
            drawing["caption"] = caption
        else:
            drawing.pop("caption", None)
        # The Pad's picture of a draw-back's own lines (two hands) and its
        # tile (the answers line) are the site's to use (_drawing_back),
        # never a drawing's to keep.
        drawing.pop("thumbnailOwn", None)
        drawing.pop("thumbnailOwnLarge", None)
        drawing.pop("thumbnailTile", None)
        # WHETHER IT CAN BE DRAWN BACK ON (drawback.drawable), read from the
        # drawing as it is sent, before Skribl stores its media apart. A
        # two-hands draw-back is not, yet (the seventh answer: "hands").
        from .drawback import drawable
        undrawable = "hands" if (quoting or {}).get("two_hands") else drawable(drawing)
        # ITS OWN WORDS, its Bloob (FUTURE.md 6az; Skribl's, skribl/bloobs.py):
        # a post's drawing takes them, for everybody or just for its maker. (A
        # draw-back has none, to begin with: its drawing is two people's, made
        # of their lines and nothing else, drawback.join.)
        try:
            made = create_post(drawing, author_id=me.public_id, bloob=True)
        except SkriblRejected as exc:
            return _json_error("rejected", exc.status if 400 <= exc.status < 500 else 400,
                               message=exc.message)
        except SkriblUnavailable:
            return _json_error("busy", 503)
        row = Post(public_id=new_public_id(8), person_id=me.id, words=words or "", client_key=key,
                   skribl_id=made.public_id, undrawable=undrawable, drawback_by=by, is_art=bool(art), title=title,
                   quote_by=getattr(me, "new_quote_by", None), comment_by=getattr(me, "new_comment_by", None), **(quoting or {}))
        sess = site().session()
        sess.add(row)
        sess.flush()
        if both is not None:
            # TWO HANDS: the picture of both and the line of both, beside it.
            import json
            from .models import TwoHands
            sess.add(TwoHands(post_id=row.id, picture=both.get("picture"), large=both.get("large"),
                              line_json=json.dumps(both["line"]) if both.get("line") else None))
            sess.flush()
        if tile is not None:
            # THE ANSWERS LINE'S TILE (AnswerTile): what he added, cut close.
            from .models import AnswerTile
            sess.add(AnswerTile(post_id=row.id, picture=tile))
            sess.flush()
        # RELEASED FROM THE STUDIO (the owner's "All yes" to round two, Dec 12):
        # art posted from a draft the Studio's Release opened names that draft
        # ({"draft": its id}), and it goes in this same transaction, so the
        # piece moves from Working on to Released, never both and never
        # neither. Only the poster's own draft, and only for art; one already
        # gone, or never theirs, changes nothing (skribl.drop_draft).
        # AND NEVER WITH WORDS THE POST HAS NOT: said to be on its back and
        # not kept (`made.bloob`), they are in the draft alone, so it stays.
        released, up = body.get("draft") if art and (made.bloob or not drawing.get("bloob")) else None, JUST_POSTED
        if isinstance(released, str) and 0 < len(released) <= 32:
            from skribl import drop_draft
            if drop_draft(me.public_id, released):
                up = JUST_RELEASED
        mentioned(row)
        # (`bloob`: who its words are for, once they are kept, so the editor that has them knows it may stop keeping them; `told`, the same of the
        # few that say what it shows, for somebody who can't see it.)
        # THEIR FIRST WITH WORDS: its page asks them to sign it (sign.js), once. The post is up either way, and nothing waits on their name.
        from .signature import asks
        sign = {"_anchor": "sign"} if made.bloob == "all" and made.front != "alone" and asks(me) else {}
        return jsonify({"ok": True, "post": row.public_id, **({"bloob": made.bloob} if made.bloob else {}), **({"told": True} if made.post.told else {}),
                        "go": url_for("social.post_page", public_id=row.public_id, note=up, **sign)})

    def _drawing_back(me, oid, payload, side=None):
        """A draw-back's drawing and columns ({"payload", "columns"}), or a
        refusal: the post `oid` names, open to `me` as a like asks
        (reposts.quotable) and one its maker lets them draw back on (Her
        say: open_to, asked again here, so a draw-back begun while it was
        open and posted after it closed is not posted), its drawing one
        they may see and one that can be drawn back on, and `payload` the
        strokes drawn on its shape."""
        import json
        from .drawback import all_points, drawable, hands, join, own, same_pages, same_shape, two_hands
        from .reposts import quotable
        if not isinstance(oid, str) or not (0 < len(oid) <= 32):
            return None, _json_error("drawback_gone", 404)
        on = quotable(me, "p", oid)
        # (Its row in hand, so the drawing this answers is not emptied by a change to it
        # before this is posted: post_edit keeps the one a draw-back names.)
        if on is None or on.post is None or hold_post(on.post.id, to="answer") is None or not on.post.skribl_id:
            return None, _json_error("drawback_gone", 404)
        if on.post.id not in open_to([on.post], me):
            return None, _json_error("drawback_closed", 403)
        # Her photo and song as data, to post again with the two (the
        # author's background and music: the owner's yes, Nov 19).
        if not isinstance(payload, dict):
            return None, _json_error("no_drawing", 400)
        original, side = under_the_pen(on.post, me, side, payload)
        words = side == "bloob"
        if original is None:
            return None, _json_error("drawback_gone", 404)
        # Something drawn, on any page (a Flip's answer may leave pages empty).
        if not all_points(payload):
            return None, _json_error("no_drawing", 400)
        # Whose drawing it is that can't be joined yet, so the composer can
        # say how to fix it (a picture of yours can come out; hers can't).
        # A two-hands draw-back is not drawn back on yet (the seventh answer).
        why = "hands" if getattr(on.post, "two_hands", False) else drawable(original)
        if why:
            return None, _json_error("drawback_unsupported", 400, why=why, on="theirs")
        why = drawable(payload, answer=True)
        if why:
            return None, _json_error("drawback_unsupported", 400, why=why, on="yours")
        # YOU ADD, NEVER ERASE (the owner's "All yes", Nov 19): a draw-back
        # replays as one drawing, so an eraser in his would erase hers too.
        # The Pad turns the eraser off while drawing back; this holds the line.
        if any(p.get("erase") for p in all_points(payload)):
            return None, _json_error("drawback_unsupported", 400, why="erase", on="yours")
        # ON HER SHAPE, AND PAGE FOR PAGE: one page of his for each of hers
        # (a Flip's, answer 1; the Pad's one). Said as the shape is: Open
        # Draw back again.
        if not same_shape(original, payload) or not same_pages(original, payload):
            return None, _json_error("drawback_shape", 400)
        # WHOSE HANDS, AND HOW LONG EACH DREW (drawback.hands; the walkthrough's
        # mocks, choice 6): read from the two drawings before the join squeezes
        # hers, so the line can say "Drawn in 15 sec + 5 sec".
        # (Words say no time: a post keeps none of when they were written.)
        whose = hands(original, payload, [[on.owner.id, 0]] if words else getattr(on.post, "hands_json", None), on.owner.id, me.id)
        columns = {"is_drawback": True, "drawn_on_id": on.post.id, "drawn_on_owner_id": on.owner.id,
                   "hands_json": json.dumps(whose)}
        joined = join(original, payload)
        # WHAT HE ADDED, CUT CLOSE (the answers line's tile: AnswerTile), kept
        # whichever way the draw-back is.
        tile = _tile_picture(payload.get("thumbnailTile"))
        if words or not two_hands():
            return {"payload": joined, "columns": columns, "tile": tile}, None
        # TWO HANDS (the owner's switch is on: drawback.two_hands): his
        # strokes alone, on her paper, resting on a picture of his lines
        # alone (the Pad's `thumbnailOwn`; none from an older Pad, and his
        # drawing then rests on its blank paper until it plays); the drawing
        # it answered, as it was; and beside it the picture of both (the
        # Pad's own `thumbnail`, her drawing under his lines) and the line
        # the two make together, the site's, shown while hers is.
        from skribl import line_of
        mine = own(original, payload)
        pic = _picture(payload.get("thumbnailOwn"))
        if pic:
            mine["thumbnail"] = pic
            # ...and his lines alone, sharp (Skribl's to check and to keep),
            # for where hers is not shown, and for the view of his alone.
            if isinstance(payload.get("thumbnailOwnLarge"), str):
                mine["thumbnailLarge"] = payload["thumbnailOwnLarge"]
        columns.update(two_hands=True, drawn_on_skribl_id=on.post.skribl_id)
        return {"payload": mine, "columns": columns, "tile": tile,
                "both": {"picture": _picture(payload.get("thumbnail")), "large": _picture(payload.get("thumbnailLarge"), sharp=True), "line": line_of(joined)}}, None

    def mentioned(row):
        """MENTIONS (mentions.py): the people its words name, written beside
        the post in the same transaction, once its row is flushed (its id and
        its time are the mentions' too)."""
        from .mentions import write_post
        write_post(row)
        site().session().flush()
        # A QUOTE'S NUDGE, where its maker's device has Reposts and quotes on
        # (push.py), or Mentions where it names them too.
        if row.quoted_owner_id is not None:
            from .push import note
            note(row.quoted_owner_id, row.person_id, "reposts")
        # A DRAW-BACK'S NUDGE, under Replies: it answers them, in a drawing.
        if getattr(row, "drawn_on_owner_id", None) is not None:
            from .push import note
            note(row.drawn_on_owner_id, row.person_id, "replies")

    def _quoting(me, body):
        """What a post quotes, as its row's columns, or None for a post that
        quotes nothing: (columns or None, refusal or None). A post (by its
        address), a drawing shown outside a post (by its id, under the
        drawing's lock, so a quote never lands as it moves into a post), or
        since the comment thread's step 3 a comment or a reply (by its
        address: reposts.comment_open), open to them (reposts.quotable: no
        block either way, not taken down, a drawing public); one at most."""
        from .reposts import comment_open, quotable
        post_id, drawing_id, comment_id = body.get("quote"), body.get("quote_drawing"), body.get("quote_comment")
        if post_id is None and drawing_id is None and comment_id is None:
            return None, None
        if sum(x is not None for x in (post_id, drawing_id, comment_id)) > 1:
            return None, _json_error("one_quote", 400)
        if comment_id is not None:
            # A COMMENT OR A REPLY (the comment thread, step 3; the owner's yes
            # to quoting one): one they may see, no place, nothing taken down.
            got = comment_open(me, comment_id) if isinstance(comment_id, str) and 0 < len(comment_id) <= 32 else None
            if got is None:
                return None, _json_error("quote_gone", 404)
            return {"is_quote": True, "quoted_comment_id": got["c"].id, "quoted_owner_id": got["c"].person_id}, None
        oid = post_id if post_id is not None else drawing_id
        if not isinstance(oid, str) or not (0 < len(oid) <= 32):
            return None, _json_error("quote_gone", 404)
        if drawing_id is not None:
            drawing_lock(oid)
        on = quotable(me, "p" if post_id is not None else "s", oid)
        if on is None or (on.post is not None and hold_post(on.post.id, to="on") is None):
            # Gone, taken down, kept link-only, or a block either way: as gone
            # as one never made, saying nothing of which.
            return None, _json_error("quote_gone", 404)
        if on.post is not None and on.post.id not in quote_open_to([on.post], me):
            # HER SAY, WHO CAN QUOTE (Talking, mocked): closed to them. Said
            # kindly, and not why.
            return None, _json_error("quote_closed", 403)
        return {"is_quote": True, "quoted_post_id": on.post.id if on.post is not None else None,
                "quoted_drawing_id": on.drawing if on.post is None else None,
                "quoted_owner_id": on.owner.id}, None

    def _post_older(me, words, skribl_id, quoting=None, by=None, key=None):
        """ONE DRAWING, ONE CONVERSATION: one of `me`'s older drawings as a
        post (the header's rule). The drawing is theirs, shared (public or
        link-only), never a post's, a face or a comment's; taken down
        (withheld) it is nobody's to post. In one transaction: the post's row,
        naming that skribl, and the drawing's hearts, comments and bookmarks
        moved onto it. Nothing is made in Skribl and nothing about the drawing changes
        there: its title, caption and visibility stay its own."""
        from skribl import describe_posts
        from .bookmarks import move_drawing_bookmarks
        from .comments import move_drawing_comments
        from .likes import move_drawing_likes
        from .models import Comment
        from .reposts import move_drawing_quotes
        sid = skribl_id if isinstance(skribl_id, str) else ""
        if not (0 < len(sid) <= 32):
            return _json_error("drawing_gone", 404)
        sk = describe_posts([sid], viewer_id=me.public_id).get(sid)
        sess = site().session()
        if (not sk or str(sk.get("user_id") or "") != me.public_id
                or sk.get("visibility") not in ("public", "unlisted")
                or sess.execute(sa.select(Comment.id).where(Comment.skribl_id == sid).limit(1)).first() is not None
                or sess.execute(sa.select(Person.id).where(Person.id == me.id, Person.face_id == sid)).first()
                is not None):
            # Somebody else's, gone, withheld, a face or a comment's drawing:
            # as gone as one never made, saying nothing of which.
            return _json_error("drawing_gone", 404)
        drawing_lock(sid)
        if sess.execute(sa.select(Post.id).where(Post.skribl_id == sid)).first() is not None:
            # In a post already (posted a moment ago, another tab): sharing
            # it again will be a repost, a step of its own.
            return _json_error("drawing_posted", 409)
        if quoting is not None and quoting.get("quoted_drawing_id") == sid:
            # A post can't quote its own drawing.
            return _json_error("quote_gone", 404)
        # Whether it can be drawn back on (drawback.drawable), read from the
        # drawing as Skribl keeps it.
        from skribl import read_payload
        from .drawback import drawable
        kept = read_payload(sid, viewer_id=me.public_id)
        if kept is None:
            # Deleted in another tab while this one waited for it (bloob_delete).
            return _json_error("drawing_gone", 404)
        row = Post(public_id=new_public_id(8), person_id=me.id, words=words or "", skribl_id=sid, client_key=key,
                   # Hidden from the Gallery by its maker (link-only): the
                   # post's drawing stays out of it, as the eye said.
                   gallery_hidden_at=None if sk.get("visibility") == "public" else utcnow(),
                   undrawable=drawable(kept), drawback_by=by,
                   quote_by=getattr(me, "new_quote_by", None), comment_by=getattr(me, "new_comment_by", None), **(quoting or {}))
        sess.add(row)
        sess.flush()
        move_drawing_comments(sid, row.id)
        move_drawing_likes(sid, row.id)
        move_drawing_bookmarks(sid, row.id)
        # ...and its quotes quote the post (reposts: one drawing, one conversation).
        move_drawing_quotes(sid, row.id)
        mentioned(row)
        sess.flush()
        return jsonify({"ok": True, "post": row.public_id,
                        "go": url_for("social.post_page", public_id=row.public_id, note=JUST_POSTED)})

    @bp.get("/home/more")          # /feed until Dec 21: at the top that is Skribl's own page (addresses.RENAMED)
    @_rests(json_answer=True)
    def feed_more():
        """The next page of the feed, as its cards (Load more), or the first
        page of Following or Everyone (?show=, Home's pill; follows):
        {html, next, show}. A cursor says which it continues."""
        from .follows import home_cards, home_items, home_top, is_following_cursor
        me = current_person()
        before = request.args.get("before") or None
        show = request.args.get("show")
        if before:
            show = "following" if is_following_cursor(before) else "everyone"
        from .models import HOME_FEEDS
        items, nxt, show = home_items(me, show if show in HOME_FEEDS else "everyone", before)
        html = render_template("social/_post_cards.html", cards=home_cards(items, me), me=me)
        # A first page (the pill's swap) says where it begins, as Home does
        # (follows.home_new); a page further down does not move the top.
        return jsonify({"html": html, "next": nxt, "show": show, **({} if before else {"top": home_top(items)})})

    @bp.get("/p/<public_id>")
    @_rests()
    def post_page(public_id):
        """A post on a page of its own: it plays by itself (posts.js)."""
        got = _seen_post(public_id)
        if got is None:
            # A block, either way, or a takedown makes it as gone as a deleted
            # one, to all but its author.
            return _page("post_gone.html", 404, here="post")
        return _post_page(*got)

    @bp.get("/b/<skribl_id>")
    @_rests()
    def bloob_page(skribl_id):
        """A drawing one of the site's people showed in the gallery outside a
        post, on a page of its own: a post's page without words, its comments
        and all. EVERY CARD OPENS HERE (the owner's "I thought on card?", Nov
        13): Skribl's Gallery cards open /b/<id> where a page of the site
        holds them (app.py, skribl.set_card_url; the first visit's did until
        Nov 14, none does now), and so does a profile's Gallery tile for a
        drawing shown outside a post (the map's step 4), so one address
        serves every drawing a gallery can show. A post's drawing goes to its post, for
        anybody who may see the post (comments.on_post, the post's own page's
        rule), and is as gone as the post to anybody else, without naming it;
        a drawing by somebody not on the site that the gallery shows them
        (public, made in Skribl's own Pad, say) goes to Skribl's own page for
        it, since the site has none; anything else is a kind 404."""
        sess = site().session()
        me = current_person()
        post = sess.execute(sa.select(Post).where(Post.skribl_id == skribl_id)).scalar_one_or_none()
        if post is not None:
            from .comments import on_post
            if on_post(me, post_id=post.id) is None:
                return _page("post_gone.html", 404, here="post")
            return redirect(url_for("social.post_page", public_id=post.public_id))
        got = bloob(skribl_id, me)
        if got is None:
            elsewhere = shown_elsewhere(skribl_id, me, skribl_blueprint)
            if elsewhere:
                return redirect(elsewhere)
            return _page("post_gone.html", 404, here="post")
        sk, who = got
        entry = {"kind": "s", "at": as_utc(datetime.fromisoformat(sk["created_at"])), "key": "s" + sk["id"],
                 "sk": sk, "who": who}
        return _post_page(cards([entry], me)[0], me)

    def letters_at():
        """OPENED ON ITS WORDS (?bloob=12-16: a row of Search's Bloobs,
        gallery.bloob_rows): which of the letters of the drawing's own words
        were found, for its player to turn the paper over to and light
        (skribl_inline's `bloob_at`). None for a page opened as any other, and
        for anything that is not two numbers."""
        said = request.args.get("bloob") or ""
        return said if re.fullmatch(r"[0-9]{1,5}-[0-9]{1,5}", said) else None

    def leaps(card, me):
        """HE LEAPS AS IT GOES UP (the owner's Yes, Dec 30; leap.js): None, or
        whether this drawing is the maker's very first of their own (a
        draw-back is half somebody else's, and a newcomer's hello to Blooby
        is one). Only for its maker, sent here by posting it, while it is new;
        AND ONLY WHEN IT IS A MOMENT (AWAY_LONG says which).
        OUT OF THE STUDIO he pulls a cloth off it instead (cloth.js): `cloth`,
        which one: a piece let go of is its own moment. Somebody's very first
        is the big leap wherever it is from: that is once, ever."""
        row, note = card["post"], request.args.get("note")
        if (not card["mine"] or not row.skribl_id or note not in (JUST_POSTED, JUST_RELEASED)
                or utcnow() - as_utc(row.created_at) > JUST_POSTED_FOR):
            return None
        sess, sk = site().session(), card["sk"] or {}
        before = sa.select(Post.skribl_id, Post.created_at).where(Post.person_id == me.id, Post.skribl_id.isnot(None), Post.id != row.id)

        def any_before(*more):
            return sess.execute(before.where(*more).limit(1)).first() is not None

        back = row.drawn_on_id is not None
        first = not back and not any_before(Post.drawn_on_id.is_(None))
        shape = (sk.get("canvas_w") or 0) / (sk.get("canvas_h") or 1)
        if note == JUST_RELEASED and not first and shape:
            return {"first": False, "cloth": min(CLOTHS, key=lambda c: abs(math.log(shape / CLOTHS[c])))}
        last = sess.execute(before.order_by(Post.created_at.desc()).limit(1)).first()
        if (first or (back and not any_before(Post.drawn_on_id.isnot(None)))
                or (last and as_utc(row.created_at) - as_utc(last.created_at) >= AWAY_LONG)
                or (not back and sk.get("kind") == "flip" and not flipped_before(before))):
            return {"first": first, "cloth": None}
        return None

    def flipped_before(before):
        """Whether any of these is a flip: Skribl's to say, so it is asked, of the newest sixty (once, as a flip goes up)."""
        from skribl import describe_posts
        ids = [r.skribl_id for r in site().session().execute(before.where(Post.drawn_on_id.is_(None)).order_by(Post.created_at.desc()).limit(60))]
        return any(d.get("kind") == "flip" for d in describe_posts(ids).values())

    def _post_page(card, me):
        """A post's page, or a drawing's: the draw-backs on it and its
        comments (a post's, or since the owner's yes on Nov 12, a drawing's:
        whatever is opened has them). NO "MORE FROM" its author (the Calm
        Post Page, the owner's "All yes to everything", Nov 20): their face
        and name open their page."""
        from . import comments
        on = (comments.On(card["who"], post=card["post"]) if card["kind"] == "p" else
              comments.On(card["who"], drawing=card["post"].skribl_id, sk=card["sk"]))
        cm = comments.section(on, me, skribl_blueprint)
        # WHO LIKED IT is the maker's alone (likes): the line and the sheet's
        # rows; nothing of likes on what is taken down.
        from .likes import for_maker
        from .signature import asks, standing
        lk = for_maker(on, me) if not card["down"] else None
        # DRAW-BACKS ON IT (Draw back, step 2): newest first, a strip of their
        # drawings under the row, each opening its own page; nobody hidden
        # from this viewer, nothing taken down. HER SAY (Nov 20): one its
        # maker hid from her post (drawn_on_hidden_at) is on nobody's strip
        # but her own, where it stays, faded, with its eye, so she can bring
        # it back. `shown` is how many everyone sees, `hidden` hers alone.
        backs, shown, hidden, every = [], 0, 0, None
        if card["kind"] == "p":
            got = site().session().execute(backs_on(card["post"], me, card["mine"]).limit(BACKS + 1)).all()
            # SEE ALL (the owner's C, Nov 27, to the Every draw-back mock): past
            # the strip's twelve, "See all" on its label's line opens the page
            # of every one (post_backs). Twelve or fewer, nothing changes.
            if len(got) > BACKS:
                every = url_for("social.post_backs", public_id=card["post"].public_id)
            backs = [c for c in cards([_entry(pp, who) for pp, who in got[:BACKS]], me, words=False) if c and c["sk"]]
            # THE LABEL SAYS HOW MANY THERE ARE, NOT HOW MANY THE STRIP HOLDS (a
            # bug, the owner's "Yes", Nov 27): the strip is the newest BACKS,
            # and its label counted those, so fourteen read "12 draw-backs"
            # here while the post's pen said 14 (and the eye's answer, n, the
            # true count, once she tapped one). Both now as the pen counts:
            # drawbacks() for what everybody sees, hidden_backs() for hers.
            shown = drawbacks([card["post"]], me)["n"].get(card["post"].id, 0)
            hidden = hidden_backs(card["post"], me) if card["mine"] else 0
        # The page's token for everybody: Report is anybody's (piece 5).
        # S, WHERE ITS FAMILY STARTED (the owner's "Yes on S", Nov 27): on a
        # draw-back's own page its line ends with the family's first drawing
        # (started_with), while the one it answers is there.
        on = card.get("drawn_on")
        start = started_with(card["post"], me) if card["kind"] == "p" and on and not on.get("gone") else None
        # A POST'S LINK, SHARED (the owner's "All yes" to the link mock, Dec 9):
        # its preview card, the drawing's picture as Skribl's own card for it
        # (the one a drawing's link unfurls with), or Blooby's own for words
        # alone; post.html writes it with the title or the words and who made it.
        sid = card["post"].skribl_id
        share_pic = public_origin() + (url_for(skribl_blueprint + ".skribl_card", public_id=sid) if sid
                                       else url_for("social.static", filename="blooby-icon-512.png"))
        return _page("post.html", here="post", card=card, backs=backs, backs_shown=shown, backs_hidden=hidden,
                     backs_every=every, start=start, share_url=public_origin() + card["url"], token=csrf_token(), cm=cm,
                     lk=lk, signin_here=url_for("social.signin", next=card["url"]), share_pic=share_pic,
                     bloob_at=letters_at(), leap=leaps(card, me) if card["kind"] == "p" else None, sign=standing(me) if card["mine"] and (card["sk"] or {}).get("signed") and asks(me) else None)

    def _seen_post(public_id):
        """(its card, me) for a post this viewer may see, or None: as gone to
        anybody a block either way hides it from, and once it or its maker is
        taken down, to all but its maker (post_page's rule)."""
        found = site().session().execute(sa.select(Post, Person).join(Person, Post.person_id == Person.id)
                                         .where(Post.public_id == public_id)).first()
        me = current_person()
        mine = found is not None and me is not None and found[1].id == me.id
        if (found is None or between(me, found[1])
                or (not mine and (found[0].taken_down_at is not None or found[1].taken_down_at is not None))):
            return None
        return cards([found], me)[0], me

    def _backs_page(card, me, at):
        """A page of SEE ALL's tiles, after the cursor `at` (None: the
        first), and the cursor of the next, or None at the last."""
        q = backs_on(card["post"], me, card["mine"])
        if at is not None:
            from .gallery import _after
            q = q.where(_after(Post.created_at, Post.public_id, "p", at))
        got = site().session().execute(q.limit(ALL_BACKS + 1)).all()
        rows = [_entry(pp, who) for pp, who in got[:ALL_BACKS]]
        tiles = [c for c in cards(rows, me, words=False) if c and c["sk"]]
        return tiles, (_cursor(rows[-1]) if len(got) > ALL_BACKS and rows else None)

    @bp.get("/p/<public_id>/draw-backs")
    @_rests()
    def post_backs(public_id):
        """SEE ALL, THE PAGE OF EVERY DRAW-BACK ON A POST (the owner's C, Nov
        27, to the Every draw-back mock): what "See all" by the strip's label
        opens past its twelve. Every draw-back this viewer is shown on it
        (backs_on: the strip's rules, her hidden ones hers alone, faded, with
        their eyes), newest first, two across on a phone and four on a desk,
        each its drawing and who drew back, opening its own page; ALL_BACKS
        at a time, then Load more. Its arrow goes back to the post. As gone
        as the post to anybody it is gone to."""
        got = _seen_post(public_id)
        if got is None:
            return _page("post_gone.html", 404, here="post")
        card, me = got
        tiles, nxt = _backs_page(card, me, None) if card["kind"] == "p" else ([], None)
        shown = drawbacks([card["post"]], me)["n"].get(card["post"].id, 0)
        hidden = hidden_backs(card["post"], me) if card["mine"] else 0
        return _page("drawbacks.html", here="post", card=card, backs=tiles, backs_next=nxt, backs_shown=shown,
                     backs_hidden=hidden, token=csrf_token())

    @bp.get("/p/<public_id>/draw-backs/more")
    @_rests(json_answer=True)
    def post_backs_more(public_id):
        """SEE ALL's Load more: the next page of its tiles, {html, next}."""
        got = _seen_post(public_id)
        if got is None:
            return _json_error("gone", 404)
        at = _uncursor(request.args.get("before") or "")
        if at is None:
            return _json_error("bad", 400)
        card, me = got
        tiles, nxt = _backs_page(card, me, at)
        html = render_template("social/_back_tiles.html", backs=tiles, mine=card["mine"], me=me)
        return jsonify({"html": html, "next": nxt})

    @bp.post("/p/<public_id>/delete")
    @_rests(json_answer=True)
    def post_delete(public_id):
        """Your own post, gone: its words and its drawing, in one transaction."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        sess = site().session()
        row = sess.execute(sa.select(Post).where(Post.public_id == public_id)).scalar_one_or_none()
        if row is None or row.person_id != me.id or not drop_post(me.public_id, row):
            return _json_error("gone", 404)
        sess.flush()
        return jsonify({"ok": True, "go": url_for("social.home", note="deleted")})

    @bp.post("/p/<public_id>/studio")
    @_rests(json_answer=True)
    def post_to_studio(public_id):
        """BACK TO YOUR STUDIO (the owner, Dec 20, of their Kind Kitten: "Move
        it back as a draft", then "Yes" to the mock's A): your own post's
        drawing a draft in your Studio again, and the post gone as Delete
        takes it, its hearts and comments with it, in one transaction
        (skribl.draft_from_post, then drop_post): the piece in one place,
        never both and never neither. Where Post again is offered (the card's
        data-again): a post of yours with a drawing, never a draw-back's (it
        holds somebody else's lines too), never one taken down. A Studio with
        no room says so in the drafts' own words, and the post stays. Off to
        the Studio, where it waits on the easel."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        # The limit first, before anything is read (post_edit's order).
        if over("post", "person|" + me.public_id):
            return _json_error("limited", 429)
        got, refusal = _editable(public_id, me, to="change")
        if refusal is not None:
            return refusal
        me, row = got
        if not row.skribl_id or row.is_drawback:
            return _json_error("gone", 404)
        from skribl import SkriblNotFound, SkriblRejected, draft_from_post
        hold_hanging(row.id)      # (before their drafts are in hand: a quote of it may be theirs too, and going back from another tab)
        try:
            draft_from_post(row.skribl_id, me.public_id)
        except SkriblNotFound:
            return _json_error("drawing_gone", 404)
        except SkriblRejected as no:
            return _json_error("rejected", getattr(no, "status", 400), message=no.message)
        drop_post(me.public_id, row)
        site().session().flush()
        return jsonify({"ok": True, "go": url_for("social.studio")})

    # ---- EDIT POST --------------------------------------------------------------
    # The owner's "all yes, build it", Dec 9, to the Edit post mock (DECISIONS.md,
    # "Edit post, built"; docs/SOCIAL-SITE.md, "Edit post"), on two answers of
    # theirs that waited for it: Nov 14, yes to editing a post's words, shown
    # "edited"; Nov 25, "an edit makes a new version, and a draw-back keeps the
    # version it answered". The first line of your own post's ⋯, where Wrap it
    # again was (it moved inside: beside Edit drawing in Make, on the Pad's own
    # sheet). Saved, the post keeps its place (created_at), its link, hearts,
    # comments, reposts and bookmarks, and says "edited" by its time; nobody is
    # told, but somebody its words newly name (mentions.rewrite_post).

    def _editable(public_id, me=None, to=None):
        """(me, your own post that can be edited) or (None, refusal): the
        guards every change has, a post of your own, not taken down, and an
        account not taken down. Somebody else's is as gone as one never
        made. (`to`: for whoever is about to do something to it, its row in
        hand: hold_post.)"""
        me = me or current_person()
        if me is None:
            return None, _json_error("signed_out", 401)
        sess = site().session()
        row = sess.execute(sa.select(Post).where(Post.public_id == public_id)).scalar_one_or_none()
        if row is None or row.person_id != me.id or (to and hold_post(row.id, to) is None):
            return None, _json_error("gone", 404)
        if row.taken_down_at is not None or sess.execute(
                sa.select(Person.taken_down_at).where(Person.id == me.id)).scalar() is not None:
            return None, _json_error("taken_down", 403)
        return (me, row), None

    @bp.get("/p/<public_id>/edit")
    @_rests(json_answer=True)
    def post_edit_info(public_id):
        """What Edit post opens with (posts.js): the words as typed, an art
        post's title, its drawing's id and the editor that made it, whether
        it answers somebody (a draw-back's drawing is drawn over theirs, so
        its words alone change here), and how many draw-backs answer it (the
        sheet says they keep the drawing they answered). Yours alone."""
        got, refusal = _editable(public_id)
        if refusal is not None:
            return refusal
        me, row = got
        kind = None
        if row.skribl_id:
            from skribl import describe_posts
            sk = describe_posts([row.skribl_id], viewer_id=me.public_id).get(row.skribl_id) or {}
            kind = "flip" if sk.get("kind") == "flip" else "pad"
        answered = site().session().execute(
            sa.select(sa.func.count(Post.id)).where(Post.drawn_on_id == row.id, Post.taken_down_at.is_(None))).scalar()
        resp = jsonify({"ok": True, "post": row.public_id, "words": row.words or "", "art": bool(row.is_art),
                        "title": row.title or "", "skribl": row.skribl_id, "editor": kind,
                        "drawback": bool(row.is_drawback), "quote": bool(row.is_quote), "answered": int(answered or 0),
                        "save": url_for("social.post_edit", public_id=row.public_id),
                        "go": url_for("social.post_page", public_id=row.public_id)})
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.get("/p/<public_id>/again")
    @_rests(json_answer=True)
    def post_again(public_id):
        """POST AGAIN (the Edit post mock's fourth answer, the owner's "all
        yes, build it", Dec 9; DECISIONS.md, "Edit post, part two"): your own
        post's drawing, whole, for a copy of it in a new post (compose.js
        again): its photo and its music as data, so the copy posts on any
        store, and the editor that made it. Never a draw-back's (it holds
        somebody else's lines too), never one taken down; yours alone. Read,
        never counted as a play."""
        got, refusal = _editable(public_id)
        if refusal is not None:
            return refusal
        me, row = got
        if not row.skribl_id or row.is_drawback:
            return _json_error("gone", 404)
        from skribl import describe_posts, read_bloob, read_payload
        payload = read_payload(row.skribl_id, viewer_id=me.public_id, inline_media=True)
        if payload is None:
            return _json_error("drawing_gone", 404)
        # ...and its own words, whoever they were for: they are its maker's, who is the one asking.
        words = read_bloob(row.skribl_id, viewer_id=me.public_id)
        if words:
            payload["bloob"] = words
        sk = describe_posts([row.skribl_id], viewer_id=me.public_id).get(row.skribl_id) or {}
        # ...and those that say what it shows, for somebody who can't see it.
        if sk.get("told"):
            payload["told"] = sk["told"]
        # ITS PICTURES, where it has them: a drawing read whole keeps no card
        # (read_payload leaves it out), and a copy posted straight from Make
        # would rest on a blank. The page reads them at these addresses.
        # Its sharp one too, where it has one (describe_posts' `sharp`).
        resp = jsonify({"ok": True, "payload": payload, "editor": "flip" if sk.get("kind") == "flip" else "pad",
                        "card": url_for(skribl_blueprint + ".skribl_card", public_id=row.skribl_id),
                        "small": url_for(skribl_blueprint + ".skribl_poster", public_id=row.skribl_id, w="s"),
                        "large": (url_for(skribl_blueprint + ".skribl_poster", public_id=row.skribl_id, w="l")
                                  if sk.get("sharp") else None)})
        resp.headers["Cache-Control"] = "private, no-store"
        return resp

    @bp.post("/p/<public_id>/edit")
    @_rests(json_answer=True)
    def post_edit(public_id):
        """Your own post, changed: {"words"} (a post with words), {"title"}
        (an art post), {"payload"} (its drawing, as the editor handed it
        back; never a draw-back's), any of them. The post and its drawing's
        newest version land in one transaction, or neither does."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        # The limit first, before anything is read (post_new's order: it is
        # kept on a connection of its own, which a read held open would lock).
        if over("post", "person|" + me.public_id):
            return _json_error("limited", 429)
        # ...and all of the request, before the post's row is taken: a slow phone's three
        # megabytes would hold it, and whoever wants it next, for as long as they take.
        body = request.get_json(silent=True)
        got, refusal = _editable(public_id, me, to="change")
        if refusal is not None:
            return refusal
        me, row = got
        if not isinstance(body, dict):
            return _json_error("bad", 400)
        sess = site().session()
        changed = False
        title, words = row.title, row.words or ""
        if row.is_art:
            # AN ART POST is its drawing and its title, never words.
            if body.get("words"):
                return _json_error("art_alone", 400)
            if "title" in body:
                title, problem = check_title(body.get("title"))
                if problem:
                    return _json_error(problem, 400)
        elif "words" in body:
            words, problem = check_words(body.get("words"))
            if problem:
                return _json_error(problem, 400)
            # Something stays: words or a drawing (a quote of words alone
            # keeps its words: with none it would be a repost).
            if not words and not row.skribl_id:
                return _json_error("quote_empty" if row.is_quote else "empty", 400)
            words = words or ""
        payload, kept_words = body.get("payload"), None
        if payload is not None:
            if not isinstance(payload, dict) or not row.skribl_id:
                return _json_error("no_drawing", 400)
            if row.is_drawback:
                # Drawn over somebody else's: its drawing is not this edit's.
                return _json_error("drawback_drawing", 400)
            from skribl import SkriblNotFound, SkriblRefused, SkriblRejected, SkriblUnavailable, replace_post
            from .drawback import drawable
            drawing = dict(payload)
            drawing["title"] = (title or UNTITLED) if row.is_art else title_from(words)
            drawing.pop("caption", None)
            drawing.pop("thumbnailOwn", None)
            drawing.pop("thumbnailOwnLarge", None)
            drawing.pop("thumbnailTile", None)
            # A DRAW-BACK KEEPS THE DRAWING IT ANSWERED (the Nov 25 answer):
            # where one names this version, it is kept whole beside the new.
            keep = sess.execute(sa.select(Post.id).where(Post.drawn_on_skribl_id == row.skribl_id).limit(1)).first()
            try:
                made = replace_post(row.skribl_id, drawing, author_id=me.public_id, keep_previous=keep is not None,
                                    bloob=True)
            except SkriblRejected as exc:
                return _json_error("rejected", exc.status if 400 <= exc.status < 500 else 400, message=exc.message)
            except SkriblUnavailable:
                return _json_error("busy", 503)
            except (SkriblNotFound, SkriblRefused):
                return _json_error("drawing_gone", 404)
            row.skribl_id = made.public_id
            row.undrawable = drawable(drawing)
            kept_words = made.bloob
            changed = True
        elif row.is_art and title != row.title:
            # An art post's title is its drawing's, kept in Skribl: it
            # changes with the drawing, from the editor's own sheet.
            return _json_error("no_drawing", 400)
        if row.is_art and title != row.title:
            row.title = title
            changed = True
        # ALL OF A CHANGE, OR NONE OF IT: its words once its drawing is in, which is the
        # part that can be refused (a song that can't be read). Written first, they stayed
        # on the post while its maker was told that nothing had been saved.
        if words != (row.words or ""):
            row.words = words
            changed = True
            from .mentions import rewrite_post
            sess.flush()
            rewrite_post(row)
        if changed:
            row.edited_at = utcnow()
        sess.flush()
        return jsonify({"ok": True, "post": row.public_id, "edited": changed, **({"bloob": kept_words} if kept_words else {}),
                        **({"told": True} if payload is not None and made.post.told else {}),
                        "go": url_for("social.post_page", public_id=row.public_id)})

    def _tell(skribl_id, me, row=None):
        """DESCRIBE IT: a posted drawing's few words, from its maker, for
        somebody who can't see it ({"told": "..."}, "" to take them off), put on
        it by Skribl (describe_drawing). The answer has them as they are kept,
        and what its player is called now, as its card has it (`row`, its post:
        a draw-back's says its own hands' times). The post is not marked
        edited: nothing anybody sees has changed."""
        body = request.get_json(silent=True)
        said = body.get("told") if isinstance(body, dict) else None
        if not isinstance(said, str):
            return _json_error("bad", 400)
        from skribl import SkriblNotFound, SkriblRefused, ToldRefused, describe_drawing, describe_posts
        from .words import heard
        try:
            told = describe_drawing(skribl_id, said, author_id=me.public_id)
        except ToldRefused as exc:
            return _json_error("rejected", 400, message=exc.message)
        except SkriblNotFound:
            return _json_error("gone", 404)
        except SkriblRefused:
            return _json_error("taken_down", 403)
        site().session().flush()
        sk = ((cards([_entry(row, me)], me, words=False)[0] or {}).get("sk") if row is not None
              else describe_posts([skribl_id], viewer_id=me.public_id).get(skribl_id))
        return jsonify({"ok": True, "told": told or "", "skribl": skribl_id, "heard": heard(me.display_name, sk)})

    @bp.post("/p/<public_id>/told")
    @_rests(json_answer=True)
    def post_told(public_id):
        """Describe it, on the drawing in your own post (_tell)."""
        me, refusal = _teller()
        if refusal is not None:
            return refusal
        request.get_json(silent=True)      # (here before the post's row is taken, as post_edit's is)
        got, refusal = _editable(public_id, me, to="change")
        if refusal is not None:
            return refusal
        if not got[1].skribl_id:
            return _json_error("no_drawing", 400)
        return _tell(got[1].skribl_id, me, got[1])

    @bp.post("/b/<skribl_id>/told")
    @_rests(json_answer=True)
    def bloob_told(skribl_id):
        """...and on one of yours shown outside a post. A drawing in one is
        that post's to describe, at its own address; a comment's, a letter's and a
        face take no words (nothing would show whoever answers a report that they
        are there); somebody else's is as gone as one never made."""
        me, refusal = _teller()
        if refusal is not None:
            return refusal
        if _held(skribl_id):
            return _json_error("gone", 404)
        return _tell(skribl_id, me)

    def _held(skribl_id):
        """Whether a drawing is something else's: a post's, a comment's, a
        letter's, or a face; never one shown on its own."""
        from .models import Comment, Letter
        sess = site().session()
        return any(sess.execute(sa.select(m.id).where(m.skribl_id == skribl_id).limit(1)).first() is not None for m in (Post, Comment, Letter)) \
            or sess.execute(sa.select(Person.id).where(Person.face_id == skribl_id).limit(1)).first() is not None

    def _teller():
        """(me, None), or (None, refusal): the guards every change has."""
        if not origin_ok() or not token_ok():
            return None, _json_error("stale", 403)
        me = current_person()
        if me is None:
            return None, _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return None, _json_error("limited", 429)
        return me, None

    def _eye_asked(key="gallery"):
        """(me, in the Gallery or not), or the refusal: the eye's guards, as
        every change's (the token and Origin, signed in, the limit), and a
        body that says {"gallery": true} or false (`key`: a draw-back's eye
        on her strip says {"shown": ...})."""
        if not origin_ok() or not token_ok():
            return None, None, _json_error("stale", 403)
        me = current_person()
        if me is None:
            return None, None, _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return None, None, _json_error("limited", 429)
        body = request.get_json(silent=True)
        want = body.get(key) if isinstance(body, dict) else None
        if not isinstance(want, bool):
            return None, None, _json_error("bad", 400)
        return me, want, None

    @bp.post("/p/<public_id>/drawback-by")
    @_rests(json_answer=True)
    def post_drawback_by(public_id):
        """HER SAY, WHO CAN DRAW BACK ON HER POST (the owner's "All yes to
        everything", Nov 20, to the Her say mock): the pill in her own
        post's ⋯, {"by": "everyone", "follow" or "nobody"}. Hers alone to
        set (anybody else's, or none, is as gone as one never made), on a
        post with a drawing. Nothing else changes: the draw-backs it has
        stay where they are, and nobody is told. The eye's guards (the
        token and Origin, signed in, its limit: a person's own switches)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        want = body.get("by") if isinstance(body, dict) else None
        if not isinstance(want, str) or want not in WHO:
            return _json_error("bad", 400)
        sess = site().session()
        row = sess.execute(sa.select(Post).where(Post.public_id == public_id)).scalar_one_or_none()
        if row is None or row.person_id != me.id or hold_post(row.id) is None or not row.skribl_id or row.taken_down_at is not None:
            return _json_error("gone", 404)
        row.drawback_by = None if want == "everyone" else want
        sess.flush()
        return jsonify({"ok": True, "by": want})

    @bp.post("/you/new-posts")
    @_rests(json_answer=True)
    def new_posts():
        """NEW POSTS START AS… (Settings; Talking, mocked): {"which":
        "drawback", "quote" or "comment" (B06), "by": "everyone", "follow" or
        "nobody"}, kept with the account; the composer starts a new post as
        it says."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        which = body.get("which") if isinstance(body, dict) else None
        want = body.get("by") if isinstance(body, dict) else None
        if which not in ("drawback", "quote", "comment") or not isinstance(want, str) or want not in WHO:
            return _json_error("bad", 400)
        sess = site().session()
        row = sess.execute(sa.select(Person).where(Person.id == me.id)).scalar_one()
        setattr(row, {"drawback": "new_drawback_by", "quote": "new_quote_by", "comment": "new_comment_by"}[which],
                None if want == "everyone" else want)
        sess.flush()
        return jsonify({"ok": True, "which": which, "by": want, "line": places.posts(row)})

    @bp.post("/you/moving-over")
    @_rests(json_answer=True)
    def moving_over():
        """MOVING ON YOUR PAGE (Settings; Draw-backs, round two: the owner's
        "default yes", Nov 30, to the mock): {"over": "all" or "week"}, what
        somebody who picks Moving on your page sees first, kept with the
        account (Person.moving_over; profiles.sorted_as reads it)."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        want = body.get("over") if isinstance(body, dict) else None
        if not isinstance(want, str) or want not in OVERS:
            return _json_error("bad", 400)
        sess = site().session()
        row = sess.execute(sa.select(Person).where(Person.id == me.id)).scalar_one()
        row.moving_over = None if want == "all" else want
        sess.flush()
        return jsonify({"ok": True, "over": want})

    @bp.post("/you/watching")
    @_rests(json_answer=True)
    def watching():
        """WATCHING (Settings; N4, the owner's "All yes, build it", Dec 19, to
        its mock): {"which": "start", "sound" or "self", "to": one of its
        choices (WATCHING)}, how drawings play for this person on every
        device, kept with the account; the first choice of each is kept as
        None, as everybody started."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        which = body.get("which") if isinstance(body, dict) else None
        want = body.get("to") if isinstance(body, dict) else None
        if not isinstance(which, str) or which not in WATCHING or not isinstance(want, str) \
                or want not in WATCHING[which]:
            return _json_error("bad", 400)
        sess = site().session()
        row = sess.execute(sa.select(Person).where(Person.id == me.id)).scalar_one()
        setattr(row, "watch_" + which, None if want == WATCHING[which][0] else want)
        sess.flush()
        return jsonify({"ok": True, "which": which, "to": want, "line": places.watching(row)})

    @bp.post("/p/<public_id>/quote-by")
    @_rests(json_answer=True)
    def post_quote_by(public_id):
        """HER SAY, WHO CAN QUOTE HER POST (Talking, mocked; the owner's "all
        yes", Nov 28): the pill in her own post's ⋯, {"by": "everyone",
        "follow" or "nobody"}, as who can draw back's. The quotes it has stay;
        nobody is told."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        want = body.get("by") if isinstance(body, dict) else None
        if not isinstance(want, str) or want not in WHO:
            return _json_error("bad", 400)
        sess = site().session()
        row = sess.execute(sa.select(Post).where(Post.public_id == public_id)).scalar_one_or_none()
        if row is None or row.person_id != me.id or hold_post(row.id) is None or row.taken_down_at is not None:
            return _json_error("gone", 404)
        row.quote_by = None if want == "everyone" else want
        sess.flush()
        return jsonify({"ok": True, "by": want})

    @bp.post("/p/<public_id>/comment-by")
    @_rests(json_answer=True)
    def post_comment_by(public_id):
        """HER SAY, WHO CAN COMMENT ON HER POST (B06: the owner's "Yes to
        all", Dec 18, to its mock): the pill in her own post's ⋯, {"by":
        "everyone", "follow" or "nobody"}, as who can quote's. The comments it
        has stay; nobody is told. Never on an art post: it takes no words."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        want = body.get("by") if isinstance(body, dict) else None
        if not isinstance(want, str) or want not in WHO:
            return _json_error("bad", 400)
        sess = site().session()
        row = sess.execute(sa.select(Post).where(Post.public_id == public_id)).scalar_one_or_none()
        if (row is None or row.person_id != me.id or hold_post(row.id) is None or row.taken_down_at is not None
                or getattr(row, "is_art", False)):
            return _json_error("gone", 404)
        row.comment_by = None if want == "everyone" else want
        sess.flush()
        return jsonify({"ok": True, "by": want})

    @bp.post("/p/<public_id>/detach")
    @_rests(json_answer=True)
    def post_detach(public_id):
        """TAKE MY DRAWING OUT (Talking, mocked): on a quote of a post of
        yours, {"out": true} takes your post out of it (the quote keeps its
        words and shows a note where your drawing was), {"out": false} puts it
        back. Yours alone: the quote's maker is not told."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        if over("gallery", "person|" + me.public_id):
            return _json_error("limited", 429)
        body = request.get_json(silent=True)
        out = body.get("out") if isinstance(body, dict) else None
        if not isinstance(out, bool):
            return _json_error("bad", 400)
        sess = site().session()
        row = sess.execute(sa.select(Post).where(Post.public_id == public_id)).scalar_one_or_none()
        # (Whether it is theirs to say, before its row is taken and after: what it quotes may be going this moment.)
        ours = lambda: row.quoted_post_id is not None and row.quoted_owner_id == me.id and row.person_id != me.id      # noqa: E731
        if row is None or not ours() or hold_post(row.id) is None or not ours():
            return _json_error("gone", 404)
        row.quote_detached_at = (row.quote_detached_at or utcnow()) if out else None
        sess.flush()
        return jsonify({"ok": True, "out": out})

    @bp.post("/p/<public_id>/shown")
    @_rests(json_answer=True)
    def drawback_shown(public_id):
        """HER SAY, THE EYE ON HER OWN STRIP (the owner's "All yes to
        everything", Nov 20, to the Her say mock): a draw-back shown on the
        post it draws back on, or hidden from it ({"shown": false}), by that
        post's maker alone. The site's own flag on the draw-back
        (drawn_on_hidden_at): it leaves her post's strip and its count, for
        everybody, and nothing else of it changes (its maker's page, Home,
        its own page, its credit). Nobody is told. One taken down is
        nobody's to change; one whose original is gone has no post to be
        on. Answers how many her post shows now."""
        me, want, refusal = _eye_asked("shown")
        if refusal is not None:
            return refusal
        sess = site().session()
        row = sess.execute(sa.select(Post).where(Post.public_id == public_id)).scalar_one_or_none()
        ours = lambda: row.is_drawback and row.drawn_on_id is not None and row.drawn_on_owner_id == me.id and row.taken_down_at is None      # noqa: E731
        if row is None or not ours() or hold_post(row.id) is None or not ours():
            return _json_error("gone", 404)
        row.drawn_on_hidden_at = None if want else (row.drawn_on_hidden_at or utcnow())
        sess.flush()
        orig = sess.get(Post, row.drawn_on_id)
        n = drawbacks([orig], me)["n"].get(orig.id, 0) if orig is not None else 0
        return jsonify({"ok": True, "shown": want, "n": n})

    @bp.post("/p/<public_id>/gallery")
    @_rests(json_answer=True)
    def post_gallery(public_id):
        """THE EYE on your own post's tile (your own Gallery tab; the owner's
        "Yes, the eye in view", Nov 14): its drawing in the Gallery, or hidden
        from it ({"gallery": false}). The site's own flag on the post
        (gallery_hidden_at): the post stays on Home, in your Posts and
        everywhere a post is, and its drawing's visibility in Skribl is as
        you posted it. Yours alone; one taken down is nobody's to change."""
        me, want, refusal = _eye_asked()
        if refusal is not None:
            return refusal
        sess = site().session()
        row = sess.execute(sa.select(Post).where(Post.public_id == public_id)).scalar_one_or_none()
        if row is None or row.person_id != me.id or hold_post(row.id) is None or row.taken_down_at is not None:
            return _json_error("gone", 404)
        row.gallery_hidden_at = None if want else (row.gallery_hidden_at or utcnow())
        sess.flush()
        return jsonify({"ok": True, "gallery": want})

    @bp.post("/b/<skribl_id>/gallery")
    @_rests(json_answer=True)
    def bloob_gallery(skribl_id):
        """THE EYE on your own drawing shown outside a post: its Skribl
        visibility, public ("In the gallery") or unlisted ("Link only"),
        through Skribl's set_post_visibility as its author, as the Library's
        own switch changes it. Never a post's drawing (its post's eye says),
        a face, a comment's or a letter's drawing; somebody else's is SkriblNotFound, and
        one Skribl withheld can't be changed by its author."""
        me, want, refusal = _eye_asked()
        if refusal is not None:
            return refusal
        from skribl import SkriblNotFound, SkriblRefused, set_post_visibility
        sess = site().session()
        if _held(skribl_id):
            return _json_error("gone", 404)
        try:
            set_post_visibility(skribl_id, "public" if want else "unlisted", author_id=me.public_id)
        except SkriblNotFound:
            return _json_error("gone", 404)
        except SkriblRefused:
            return _json_error("taken_down", 403)
        sess.flush()
        return jsonify({"ok": True, "gallery": want})

    @bp.post("/b/<skribl_id>/delete")
    @_rests(json_answer=True)
    def bloob_delete(skribl_id):
        """Your own drawing, shown outside a post, gone (Skribl's delete_post,
        as its author), and its comments with it. A post's drawing goes with
        its post, never alone."""
        if not origin_ok() or not token_ok():
            return _json_error("stale", 403)
        me = current_person()
        if me is None:
            return _json_error("signed_out", 401)
        from skribl import SkriblNotFound, delete_post
        sess = site().session()
        drawing_lock(skribl_id)      # (it may be being posted this moment: _post_older)
        if sess.execute(sa.select(Post.id).where(Post.skribl_id == skribl_id)).first() is not None:
            return _json_error("gone", 404)
        # In the order everybody takes them (drop_post): the posts that quote it, or what was said
        # on it; what was said on it; and then the drawing.
        from .comments import hold_comments
        from .models import Comment
        said = sa.select(Comment.id).where(Comment.drawing_id == skribl_id)
        hold_posts(sa.or_(Post.quoted_drawing_id == skribl_id, Post.quoted_comment_id.in_(said)))
        hold_comments(sess.execute(said).scalars().all(), to="take")
        try:
            # Somebody else's is SkriblNotFound too, on purpose (docs/INTEGRATION.md).
            delete_post(skribl_id, author_id=me.public_id)
        except SkriblNotFound:
            return _json_error("gone", 404)
        # ITS COMMENTS, LIKES AND BOOKMARKS GO WITH IT, in code (phase 2,
        # bookmarks): only once delete_post has said it was theirs, since a
        # refused delete still commits.
        from .bookmarks import drop_drawing_bookmarks
        from .comments import drop_drawing_comments
        from .likes import drop_drawing_likes
        from .reposts import drop_drawing_quotes
        drop_drawing_comments(skribl_id)
        drop_drawing_likes(skribl_id)
        drop_drawing_bookmarks(skribl_id)
        # ...and its quotes let go of it, each saying it is gone (reposts).
        drop_drawing_quotes(skribl_id)
        sess.flush()
        return jsonify({"ok": True, "go": url_for("social.home", note="deleted_drawing")})


def drawing_lock(skribl_id):
    """ONE POST A DRAWING, AND ITS CONVERSATION WHOLE (the composer's Yours).
    On PostgreSQL, a transaction-scoped advisory lock keyed on the drawing,
    held until the request commits, taken by every write about a drawing
    shown outside a post: posting it (post_new), and a like or a comment on
    it (likes.set_like, comments.new_comment). Two posts of one drawing at
    once go one after the other, and the second finds it in a post; a like
    or a comment that meets the post waits for it, then finds the drawing a
    post's (gone), or lands first and moves with the rest. Skribl's drafts
    take theirs the same way (skribl/drafts.py). On SQLite the file's one
    writer never lets two such writes both go: the second waits, or is
    refused and changes nothing."""
    s = site().session()
    if s.get_bind().dialect.name != "postgresql":
        return
    n = int.from_bytes(hashlib.sha256(("social-drawing:" + str(skribl_id)).encode()).digest()[:8], "big",
                       signed=True)
    s.execute(sa.text("SELECT pg_advisory_xact_lock(:n)"), {"n": n})


#: What somebody is about to do with a post, and how much of its row that takes: PostgreSQL's own four,
#: the least that will do (hold_post).
_HOLDS = {"change": {"key_share": True},                 # change it, or what it has
          "take": {},                                    # take it away: what is being put on it this moment is waited for, and goes too (only once nothing hangs on it: drop_post)
          "answer": {"read": True},                      # draw back on it: it stays as it is till that is posted, and any number may at once
          "on": {"read": True, "key_share": True}}       # put something on it: it is there till that is, changed or not


def hold_post(post_id, to="change"):
    """A POST'S OWN ROW, IN HAND UNTIL THIS REQUEST ENDS, and read again as it is now;
    None where it has gone. `to`: what for (_HOLDS).

    TWO TABS, ONE POST (Jan 1; harness/verify_atonce.py makes each two of them happen):
    a change, Delete, Back to your Studio, Describe it, an admin's Take it down and every
    small switch on a post read it first, and then did something to it. A change
    saved in the moment between gave it another one. So the draft was the drawing as it
    had been, and the change was nowhere; or the post went, and the changed drawing
    stayed up with nothing holding it. Whoever takes this first is done before the next
    one looks.

    THE POST'S ROW BEFORE ITS DRAWING'S (skribl.replace_post and the rest take that), and
    before anything that hangs on it or is kept beside it, so nobody has one and waits for
    the other: docs/SOCIAL-SITE.md, 181, has the whole order. A heart, a comment, a quote
    or a repost waits for no change, and a change for none of them; whoever takes the post
    away waits for them, and they for that. SQLite writes one at a time, and leaves all of
    it out."""
    return site().session().execute(
        sa.select(Post).where(Post.id == post_id).with_for_update(**_HOLDS[to])
        .execution_options(populate_existing=True)).scalar_one_or_none()


def hold_posts(where):
    """EVERY POST `where` NAMES, in hand to be changed (hold_post), THE OLDEST FIRST, as
    everybody takes more than one: what hangs on a post is younger than it, and so is
    what hangs on that, so nobody has the younger and waits for the older. And before any
    comment's row (comments.hold_comments)."""
    site().session().execute(sa.select(Post.id).where(where).order_by(Post.id).with_for_update(**_HOLDS["change"])).all()


def hold_hanging(post_id):
    """What hangs on a post, in hand in one go: the draw-backs on it, and the quotes of it and
    of what was said on it (drop_post)."""
    from .models import Comment
    hold_posts(sa.or_(Post.quoted_post_id == post_id, Post.drawn_on_id == post_id,
                      Post.quoted_comment_id.in_(sa.select(Comment.id).where(Comment.post_id == post_id))))


def drop_post_hands(post_id):
    """DRAW BACK, in code (posts.drop_post): what a two-hands draw-back keeps
    beside it goes with it; and the draw-backs on this post let go of it,
    each keeping its own drawing, a two-hands one losing the picture and the
    line of both and the drawing it answered, so it shows its maker's
    strokes alone and says hers was removed (the first answer). The ON
    DELETE CASCADE and SET NULL are the net under that. Flushes nothing."""
    from .models import AnswerTile, TwoHands
    sess = site().session()
    answers = [pid for (pid,) in sess.execute(sa.select(Post.id).where(Post.drawn_on_id == post_id)).all()]
    sess.execute(sa.delete(TwoHands).where(TwoHands.post_id.in_(answers + [post_id]))
                 .execution_options(synchronize_session=False))
    # Its own tile (the answers line's), if it is a draw-back; the draw-backs
    # on it keep theirs, which are their makers' lines.
    sess.execute(sa.delete(AnswerTile).where(AnswerTile.post_id == post_id).execution_options(synchronize_session=False))
    if answers:
        sess.execute(sa.update(Post).where(Post.id.in_(answers)).values(drawn_on_id=None, drawn_on_skribl_id=None)
                     .execution_options(synchronize_session=False))


def drop_post(author_public_id, row):
    """A post's comments and answers, its likes, its bookmarks, its reposts,
    its mentions and its pin, what a two-hands draw-back keeps beside it,
    its draw-backs letting go of it (drop_post_hands), and its quotes
    letting go of it (phase 2, bookmarks, reposts and mentions, said here
    and not left to a cascade), its drawing (Skribl's delete_post, as its
    author; a quote of words alone has none) and its row. A drawing already
    gone is no reason to keep the words. Flushes nothing: the caller does,
    with whatever else goes in the same transaction. ITS ROW FIRST (hold_post), so
    the drawing that goes is the one it has by then, and a comment that is being
    written on it this moment goes too, with what it drew. False where it has gone
    already."""
    from skribl import SkriblNotFound, delete_post
    from .bookmarks import drop_post_bookmarks
    from .comments import drop_post_comments
    from .likes import drop_post_likes
    from .mentions import drop_post_mentions
    from .pins import drop_post_pin
    from .quiet import drop_post_quiet
    from .reposts import drop_post_reposts
    if hold_post(row.id) is None:
        return False
    # WHAT HANGS ON IT LETS GO FIRST, and only then is nobody let near it: somebody saving one of
    # those has that one's row and may still ask for this one (PostgreSQL does, of a row written
    # twice in one go: whether what it names is there).
    hold_hanging(row.id)
    drop_post_hands(row.id)
    drop_post_reposts(row.id)
    hold_post(row.id, to="take")
    drop_post_comments(row.id)
    drop_post_likes(row.id)
    drop_post_bookmarks(row.id)
    drop_post_mentions(row.id)
    drop_post_pin(row.id)
    drop_post_quiet(row.id)
    if row.skribl_id:
        try:
            delete_post(row.skribl_id, author_id=author_public_id)
        except SkriblNotFound:
            pass
    site().session().delete(row)
    return True
