"""The site's own tables (docs/SOCIAL-SITE.md, phase 1, piece 2: sign-in).

THEIR OWN BASE AND THEIR OWN CHAIN. Every table here is named social_... and
sits on SocialBase, which the site owns, never on Skribl's base or a host's:
social/migrations is the chain that builds them, with a version table of its
own (social_alembic_version), so Skribl's chain and Skribl's tables are never
touched by it. A host that builds its schema with create_all() (the demo's
`flask init-db`, the harness) attaches these to its metadata with
attach_to_metadata(), as it does Skribl's.

THE SCALE RULES (docs/SOCIAL-SITE.md, section 3), as they apply here:

  * 64-bit ids from the first table, and none of them ever leaves the server:
    a person, a passkey and an invite each have a random public id for
    addresses and forms, so nothing tells the world how many there are.
  * A person's public id is what Skribl stores as the author of a drawing
    (its user_id), stable for ever: "site:" and 26 random letters and
    digits. The prefix keeps it from ever being equal to the demo's own
    identity (app.py refuses a demo identity that starts with it).
  * Every table is written with the indexes its queries use, named here so
    the migration and the models agree (verify_socialauth reads the drift).
  * Times are UTC. SQLite hands them back without a zone; as_utc() says
    what they are.
  * Deleting is real: a person goes with their passkeys and invites
    (accounts.delete_person), not with a flag.
  * An invite code is never stored, only its SHA-256: the link is shown once,
    to the person who made it.
"""
import base64
import secrets
from datetime import datetime, timezone

import sqlalchemy as sa
from sqlalchemy.orm import DeclarativeBase

__all__ = ["SocialBase", "Person", "PersonWord", "Passkey", "Invite", "Challenge", "RateEvent", "Post",
           "Comment", "Like", "Bookmark", "QuietPost", "TwoHands", "Letter", "Repost", "Mention", "Follow", "Mute", "Block", "Report", "PERSON_PREFIX",
           "WORD_MAX",
           "BIO_MAX",
           "BIO_LINES",
           "LINK_MAX",
           "WORDS_MAX", "REPORT_KINDS", "REPORT_STATES", "REPORT_NOTE_MAX", "HOME_FEEDS",
           "new_person_id", "new_public_id", "as_utc", "utcnow", "attach_to_metadata"]

#: What every person's public id starts with. A demo identity never does.
PERSON_PREFIX = "site:"

#: A bio's most characters, and its most lines (accounts.check_bio).
BIO_MAX = 160
BIO_LINES = 4

#: A person's one link, at most, as it is kept (accounts.check_link).
LINK_MAX = 200

#: A post's words, at most (posts.check_words): the owner's "all yes" (Nov 11).
WORDS_MAX = 500

#: What a report can be about (safety.py): somebody, a post, a drawing shown
#: outside a post, a comment (with comments, phase 2's first piece), and a
#: drawn letter (letters.py, Nov 26).
REPORT_KINDS = ("person", "post", "drawing", "comment", "letter")

#: Where a report stands: waiting, looked at and kept, or taken down.
REPORT_STATES = ("open", "kept", "taken_down")

#: A report's note, at most (Skribl's own report note is 300 too).
REPORT_NOTE_MAX = 300

#: An ask for a way back in (WayBackAsk): what helps an admin know it is them,
#: at most this long, as a report's note.
WAY_BACK_NOTE_MAX = 300

#: What Home can open on (follows; Home's pill): the people you follow and
#: you, everyone's posts, or MOVING, the posts drawn back on most this week
#: (Draw-backs on Home, the owner's "Moving", Nov 29: posts.moving_page).
HOME_FEEDS = ("following", "everyone", "moving")

#: A 64-bit integer key that SQLite will still number by itself: SQLite only
#: fills in an INTEGER PRIMARY KEY, so there it is INTEGER (64 bits wide on
#: SQLite anyway), and BIGINT everywhere else.
BigId = sa.BigInteger().with_variant(sa.Integer(), "sqlite")


class SocialBase(DeclarativeBase):
    """The site's declarative base. Its metadata holds the site's tables and
    nothing else, which is what social/migrations/env.py migrates."""


#: HOW LONG A DRAWN FACE MAY TAKE to draw itself for a visitor, in seconds, and
#: where everybody starts (Person.face_secs). Five at the most: "Real time could
#: be a long time. A few choices, but longest should be 4 or 5 seconds right?"
#: (the owner, Dec 21).
FACE_SECS = (2, 3, 5)
FACE_SECS_FIRST = 3


def face_secs(person):
    """How many seconds this person's face takes to draw itself: their pick, or
    where everybody starts."""
    kept = getattr(person, "face_secs", None)
    return kept if kept in FACE_SECS else FACE_SECS_FIRST


def first_name(name):
    """What the site calls a person in a sentence ("Ana’s comment", "Reply
    to Ana", "Drew back on Ana’s"): the first word of their name, or the
    whole name when that word is a title ending in a period, "Mr. Bloob" or
    "Dr. Ana Ruiz" (the owner's "All yes", Nov 19, after "Drew back on
    Mr.’s" and "More from Mr."). A name of one word is itself."""
    words = (name or "").split()
    if not words:
        return name or ""
    if len(words) > 1 and words[0].endswith("."):
        return " ".join(words)
    return words[0]


def utcnow():
    return datetime.now(timezone.utc)


def as_utc(when):
    """A stored time, as UTC. SQLite keeps no zone, so a naive one is UTC."""
    if when is None:
        return None
    return when.replace(tzinfo=timezone.utc) if when.tzinfo is None else when.astimezone(timezone.utc)


def new_public_id(nbytes=12):
    """A random id for an address or a form: url-safe, no padding."""
    return base64.urlsafe_b64encode(secrets.token_bytes(nbytes)).rstrip(b"=").decode()


def new_person_id():
    """site: and 26 lowercase letters and digits (128 random bits, base32)."""
    return PERSON_PREFIX + base64.b32encode(secrets.token_bytes(16)).rstrip(b"=").decode().lower()


class Person(SocialBase):
    """Somebody with an account. Their handle is unique however it is
    written (handle_key is its lowercase), their public id is what Skribl
    knows them by, and session_gen is the number every sign-in cookie carries:
    signing out everywhere adds one, and every cookie with the old number is
    then nobody's."""
    __tablename__ = "social_people"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(40), nullable=False)
    handle = sa.Column(sa.String(20), nullable=False)
    handle_key = sa.Column(sa.String(20), nullable=False)
    display_name = sa.Column(sa.String(40), nullable=False)
    #: The WebAuthn user handle: random bytes the person's passkeys carry, so
    #: a passkey names its account without naming the person.
    user_handle = sa.Column(sa.LargeBinary(32), nullable=False)
    is_admin = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    session_gen = sa.Column(sa.Integer(), nullable=False, default=1, server_default="1")
    #: When they ticked "I'm 13 or older" (the site's minimum age, section 8).
    age_confirmed_at = sa.Column(sa.DateTime(timezone=True), nullable=False)
    #: Which Terms they agreed to by joining (rules.TERMS_VERSION, the line on
    #: Join), and when they pressed Join. None for people who joined before
    #: Join said so (Nov 12): they were never asked.
    terms_version = sa.Column(sa.String(16), nullable=True)
    terms_agreed_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    #: A few lines about them, plain text (piece 3, profiles): at most
    #: BIO_MAX characters and BIO_LINES lines, no invisible or bidi
    #: characters (accounts.check_bio). None until they write one.
    bio = sa.Column(sa.String(BIO_MAX), nullable=True)
    #: THEIR ONE LINK (B08: the owner's "All yes", Dec 17, to its mock): their
    #: own website or shop, shown on its own line under the bio and opened in
    #: a new tab. Always an https:// web address with a plain name
    #: (accounts.check_link); None until they add one, and Edit profile's
    #: field cleared takes it away.
    link = sa.Column(sa.String(LINK_MAX), nullable=True)
    #: THEIR DRAWN FACE (piece 3): the public id of a skribl they drew in the
    #: Pad's face mode, posted UNLISTED through Skribl's create_post in the
    #: same request as this row's update, and its canvas size (the face
    #: player frames its still picture from it). None until they draw one; a
    #: new one replaces it, and the old skribl is deleted (delete_post).
    face_id = sa.Column(sa.String(32), nullable=True)
    face_w = sa.Column(sa.Integer(), nullable=True)
    face_h = sa.Column(sa.Integer(), nullable=True)
    #: HOW LONG IT TAKES TO DRAW ITSELF for whoever opens their profile, in
    #: seconds (Your face; the owner, Dec 21: "Also add choose how fast your
    #: profile pic draws", then "Your picks!"): one of FACE_SECS, kept with the
    #: person and not the drawing, so a new face keeps it. None is where
    #: everybody starts, FACE_SECS_FIRST (face_secs, below, reads it).
    face_secs = sa.Column(sa.Integer(), nullable=True)
    #: TAKEN DOWN by an admin (piece 5, Your Reports): when. Their profile is
    #: nobody's to everybody else and all they made is hidden; they can still
    #: sign in, see their own with the note, and delete their account. None
    #: until then; nothing is deleted by it.
    taken_down_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    #: WHEN THEY LAST LOOKED AT ACTIVITY (phase 2, notifications; the owner's
    #: "all yes", Nov 12): what came after it is new, and the bell has its
    #: dot. None until they first look: then everything is new.
    activity_seen_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    #: WHAT HOME OPENS ON (follows; the owner's "Yes to all", Nov 13): one of
    #: HOME_FEEDS, as they last picked on Home's pill, kept with the account so
    #: it holds on every device. None until they pick: then Following once
    #: they follow somebody, and Everyone before that (follows.home_shows).
    home_feed = sa.Column(sa.String(12), nullable=True)
    #: NEW POSTS START AS… (Settings; the owner's "all yes" to Talking,
    #: mocked, Nov 28): who can draw back on a new post of theirs, and who can
    #: quote it, as the composer starts it ("follow" or "nobody"; None is
    #: everyone, as every post started before).
    new_drawback_by = sa.Column(sa.String(8), nullable=True)
    new_quote_by = sa.Column(sa.String(8), nullable=True)
    #: ...and who can comment on it (B06: the owner's "Yes to all", Dec 18,
    #: to its mock), as the other two.
    new_comment_by = sa.Column(sa.String(8), nullable=True)
    #: MOVING ON YOUR PAGE (Settings; Draw-backs, round two: the owner's
    #: "default yes", Nov 30, to the mock): what somebody who picks Moving on
    #: their page sees first, "week" (the past seven days) or None (all time,
    #: the default). Whoever looks can switch (profiles.py).
    moving_over = sa.Column(sa.String(8), nullable=True)
    #: WATCHING (Settings; N4, the owner's "All yes, build it", Dec 19, to
    #: its mock): how drawings play for them, on every device. Where a
    #: drawing starts, "fit" or "drawn" (None: the artist's pick, as every
    #: drawing started before); sound, "on" (None: off until they tap the
    #: speaker); and "tap" when nothing plays until they tap (None: a
    #: drawing's own page, BloobToob and a new letter play as they open).
    #: The page says them on <html> (base.html); the players read them there.
    watch_start = sa.Column(sa.String(8), nullable=True)
    watch_sound = sa.Column(sa.String(8), nullable=True)
    watch_self = sa.Column(sa.String(8), nullable=True)
    #: ASKED TO SIGN THEIR NAME (the signature, Dec 28; signature.py): when.
    #: Once, as the first drawing with words of theirs is posted, whatever they
    #: answered; it is in Edit profile after that. None: never asked.
    sign_asked_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        sa.Index("ix_social_people_public_id", "public_id", unique=True),
        sa.Index("ix_social_people_handle_key", "handle_key", unique=True),
        sa.Index("ix_social_people_user_handle", "user_handle", unique=True),
    )


#: THEIR NAME IN SMALL LETTERS (mentions: the list under an @, "anybody whose
#: name starts with it"): an index of an expression, so it sits outside the
#: class, where the column can be named. Since finding people (PersonWord,
#: below) it is read for an @ alone, the list's first rows by name.
sa.Index("ix_social_people_name_key", sa.func.lower(Person.display_name))

#: How long a way of finding somebody is kept (PersonWord.word_key): a name is
#: 40 characters at most, and folding it (people.fold) seldom makes it longer.
WORD_MAX = 64

#: A way of finding somebody, as people.fold makes it: in byte order on both
#: engines. SQLite compares text byte by byte (its BINARY collation), and on
#: PostgreSQL the column is in the "C" collation, so there too a search's
#: range (every key from what was typed to the next letter after it) holds
#: exactly the keys that start with it, never one more or one less, whatever
#: language the database itself sorts in.
WordKey = sa.String(WORD_MAX).with_variant(sa.String(WORD_MAX, collation="C"), "postgresql")


class PersonWord(SocialBase):
    """A way somebody is found (finding people: the map, part two, item 5;
    the owner's "All yes" on the finding-people mock, Nov 15): their name
    from each of its words on ("theo park", "park"), and their @handle
    ("theo_p"), each folded (people.fold: small letters, accents put aside,
    anything that is not a letter or a digit one space). A search, and the
    list under an @, read the keys that start with what was typed, on
    ix_social_people_words_key; so "pa" finds Theo Park by the start of his
    last name, and "ar" finds nobody by the middle of it.

    WRITTEN IN CODE WHENEVER A NAME IS SET (people.write_words): joining
    (accounts.py) and Edit profile (profiles.py), in the same transaction as
    the name, the old keys taken away first, so a name changed is found by its
    new words and never its old. Nothing else sets a name or a handle. The
    people who were here before this table are filled in code, never by a
    migration (people.fill: `flask social words`, which gunicorn.conf.py runs
    once each start, after the site's chain).

    DELETING IS REAL AND SAID IN CODE (accounts.delete_person); the ON DELETE
    CASCADE is the net under it."""
    __tablename__ = "social_people_words"

    id = sa.Column(BigId, primary_key=True)
    #: Whose way it is.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: The way, folded: a name from one of its words on, or the @handle.
    word_key = sa.Column(WordKey, nullable=False)

    __table_args__ = (
        #: A search: every key from what was typed on, in order, then who.
        sa.Index("ix_social_people_words_key", "word_key", "person_id"),
        #: A person's own: written again with their name, read through your
        #: follows (the people you follow first), and once a person a key.
        sa.Index("ix_social_people_words_person", "person_id", "word_key", unique=True),
    )


class Signature(SocialBase):
    """A NAME AS SOMEBODY SIGNED IT (the signature, Dec 28: DECISIONS.md, "The
    owner's answers"): the lines their finger drew, once, on a strip of paper.
    It stands in the corner of every drawing of theirs that has words
    (signature.py, which says what `lines` holds, and is its one reader and
    its one writer).

    THE NEWEST THAT NOBODY TOOK DOWN IS THEIRS: a drawing wears its maker's
    name as it is now, never as it was. The one before it stays beside it
    until the next, shown to nobody, so that it can be put back. One an admin
    took down (Your Reports) is kept, as anything taken down is, and shown to
    nobody: they are written in the Skribl hand again, and can sign another.

    DELETING IS REAL AND SAID IN CODE (accounts.delete_person); the ON DELETE
    CASCADE is the net under it."""
    __tablename__ = "social_signatures"

    id = sa.Column(BigId, primary_key=True)
    #: Whose it is.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: The lines as they were drawn, each point with where, how wide the pen was
    #: and when (signature.py says what each number is).
    lines = sa.Column(sa.Text(), nullable=False)
    made_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    #: TAKEN DOWN by an admin: when. None until then.
    taken_down_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        #: Somebody's, the newest last.
        sa.Index("ix_social_signatures_person", "person_id", "id"),
    )



class Blink(SocialBase):
    """WHAT SOMEBODY DREW ONCE MORE, RIGHT OVER THEIR FACE, their eyes closed
    (moving profile pictures, Dec 31): on their page the face is that for a
    moment, now and then and under a finger (blink.py, which says what `lines`
    holds, and is its one reader and its one writer).

    OVER ONE FACE: `face_id` is the one it was drawn on, and once they have
    another it is nobody's. One an admin took off (Your Reports) is kept, as
    anything taken down is, and shown to nobody.

    DELETING IS REAL AND SAID IN CODE (accounts.delete_person); the ON DELETE
    CASCADE is the net under it."""
    __tablename__ = "social_blinks"

    id = sa.Column(BigId, primary_key=True)
    #: Whose it is.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: The face it was drawn over (Person.face_id as it was then).
    face_id = sa.Column(sa.String(32), nullable=False)
    #: The lines, and which of the face's own are not there while they are.
    lines = sa.Column(sa.Text(), nullable=False)
    made_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    #: TAKEN OFF by an admin: when. None until then.
    taken_down_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        #: Somebody's, the newest last.
        sa.Index("ix_social_blinks_person", "person_id", "id"),
    )


class Passkey(SocialBase):
    """One passkey of one person. The credential id and public key are the
    authenticator's; sign_count is checked to rise on every sign-in where the
    authenticator keeps one; rp_id is the address it was made on (a passkey
    belongs to one address, so after a move to a domain it is made again)."""
    __tablename__ = "social_passkeys"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    credential_id = sa.Column(sa.LargeBinary(1024), nullable=False)
    public_key = sa.Column(sa.LargeBinary(), nullable=False)
    sign_count = sa.Column(sa.BigInteger(), nullable=False, default=0, server_default="0")
    transports = sa.Column(sa.String(120), nullable=True)
    rp_id = sa.Column(sa.String(253), nullable=False)
    nickname = sa.Column(sa.String(40), nullable=False)
    backed_up = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    last_used_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        sa.Index("ix_social_passkeys_credential_id", "credential_id", unique=True),
        sa.Index("ix_social_passkeys_public_id", "public_id", unique=True),
        sa.Index("ix_social_passkeys_person_id", "person_id"),
    )


class Invite(SocialBase):
    """A link that lets somebody in. 'join' makes an account (14 days);
    'recover' adds a passkey to for_person's account (an hour), the stand-in
    for an emailed sign-in link until there is email. Single use: used_at and
    used_by are set by an UPDATE that only succeeds while used_at is empty, so
    two people cannot both spend one. Only the code's SHA-256 is kept."""
    __tablename__ = "social_invites"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    code_hash = sa.Column(sa.String(64), nullable=False)
    kind = sa.Column(sa.String(16), nullable=False)
    for_person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=True)
    created_by_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL"), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    expires_at = sa.Column(sa.DateTime(timezone=True), nullable=False)
    used_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    used_by_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL"), nullable=True)

    __table_args__ = (
        sa.CheckConstraint("kind IN ('join', 'recover')", name="ck_social_invites_kind"),
        sa.Index("ix_social_invites_code_hash", "code_hash", unique=True),
        sa.Index("ix_social_invites_public_id", "public_id", unique=True),
        sa.Index("ix_social_invites_expires_at", "expires_at"),
        sa.Index("ix_social_invites_for_person_id", "for_person_id"),
        sa.Index("ix_social_invites_created_by_id", "created_by_id"),
        sa.Index("ix_social_invites_used_by_id", "used_by_id"),
    )


class WayBackAsk(SocialBase):
    """AN ASK FOR A WAY BACK IN (the review's B02, A: the owner's "All yes",
    Dec 16): somebody who lost every passkey asked, from Sign in, for a
    one-time sign-in link, giving their handle and, if they like, something
    that helps an admin know it is them. Kept only for a handle somebody has
    (the asker is told the same either way), one open ask a person (another
    changes nothing). It goes when an admin makes their link or says Not
    now, when they are back in, with them, or after ASK_DAYS (accounts.py).
    An admin's Invites lists it; the link goes the way the admin already
    reaches them, never to anything written in an ask. No bell, no push."""
    __tablename__ = "social_way_back_asks"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    note = sa.Column(sa.String(WAY_BACK_NOTE_MAX), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        sa.Index("ix_social_way_back_asks_public_id", "public_id", unique=True),
        sa.Index("ix_social_way_back_asks_person_id", "person_id", unique=True),
        sa.Index("ix_social_way_back_asks_created_at", "created_at"),
    )


class Challenge(SocialBase):
    """A passkey ceremony in progress: the challenge the browser must sign,
    for one browser (sid_hash: the hash of its session id, so a challenge
    asked for in one browser cannot be answered from another), one purpose,
    for five minutes, and used once. `data` holds what the ceremony was asked
    with (a joining person's chosen handle and name, say)."""
    __tablename__ = "social_challenges"

    id = sa.Column(BigId, primary_key=True)
    sid_hash = sa.Column(sa.String(64), nullable=False)
    purpose = sa.Column(sa.String(16), nullable=False)
    challenge = sa.Column(sa.LargeBinary(64), nullable=False)
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=True)
    invite_id = sa.Column(BigId, sa.ForeignKey("social_invites.id", ondelete="CASCADE"), nullable=True)
    data = sa.Column(sa.Text(), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    expires_at = sa.Column(sa.DateTime(timezone=True), nullable=False)

    __table_args__ = (
        sa.Index("ix_social_challenges_sid_purpose", "sid_hash", "purpose", unique=True),
        sa.Index("ix_social_challenges_expires_at", "expires_at"),
    )


class RateEvent(SocialBase):
    """One counted try, for the site's limits (limits.py). The key is a keyed
    hash of who tried (an address, an invite, a person), never the thing."""
    __tablename__ = "social_rate_events"

    id = sa.Column(BigId, primary_key=True)
    bucket = sa.Column(sa.String(24), nullable=False)
    key_hash = sa.Column(sa.String(64), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        sa.Index("ix_social_rate_bucket_key_time", "bucket", "key_hash", "created_at"),
        sa.Index("ix_social_rate_created_at", "created_at"),
    )


#: A quote shows one thing small, at most: a post, a drawing or a comment
#: (the comment thread, step 3; migration 36a8b352b347 says the same).
QUOTES_ONE = ("(CASE WHEN quoted_post_id IS NULL THEN 0 ELSE 1 END + CASE WHEN quoted_drawing_id IS NULL THEN 0 ELSE 1 END"
              " + CASE WHEN quoted_comment_id IS NULL THEN 0 ELSE 1 END) <= 1")

#: An art post is a drawing and nothing else: no words of the post's own (its
#: title is its drawing's), no quote, no draw-back (migration ff00b5fb4ed9
#: says the same).
ART_ALONE = "NOT is_art OR (skribl_id IS NOT NULL AND words = '' AND NOT is_quote AND NOT is_drawback)"


class Post(SocialBase):
    """A post (piece 4): a person's words and a skribl. The skribl is Skribl's,
    posted through create_post in the same request as this row, which keeps
    only its public id; the words are the site's. Deleting a post deletes
    both, in one transaction (Skribl's delete_post); so does deleting the
    account. The feed reads newest first, and a person's own newest first
    (their page's Posts), each by an index of its own.

    A QUOTE POST (the map, part two, item 3; the owner's "All yes" on the
    reposts mock, Nov 14) is a post that shows another one small inside it:
    a post (quoted_post_id) or a drawing shown outside a post
    (quoted_drawing_id, the skribl's own public id), at most one of the two,
    and whose it is (quoted_owner_id: Activity's "Rook quoted your post", and
    deleting an account, never ask Skribl). Its words, its own drawing, or
    both: a quote of words alone has no skribl of its own (skribl_id is then
    None). A POST OF WORDS ALONE (the owner's "I like your pick", Nov 16, to A
    on the words-only mock) has none either, and no quote: its words are all
    it has. A post has at least one of the three: ck_social_posts_drawn_quoted_or_said.
    A QUOTE OUTLIVES WHAT IT QUOTES: is_quote is kept for good, while the
    links go when the original does (ON DELETE SET NULL, said in code first:
    reposts.py), so its small card can still say "This post is gone.", kindly.

    AN ART POST (the map, part three: the owner's "all yes, go", Dec 8;
    docs/SOCIAL-SITE.md section 81) is a drawing posted as art, on its own:
    no words of its own (its title is its drawing's, Skribl's, "Untitled"
    when its maker gave none), no quote, no draw-back (ck_social_posts_art_alone).
    Hearts, reposts, quotes and draw-backs, and no word replies
    (comments.On.quiet). is_art is kept for good.
    """
    __tablename__ = "social_posts"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: Plain text as typed, tidied (posts.check_words); may be empty.
    words = sa.Column(sa.String(WORDS_MAX), nullable=False, default="", server_default="")
    #: The post's drawing, Skribl's; None for a quote of words alone, and a post of words alone.
    skribl_id = sa.Column(sa.String(32), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    #: TAKEN DOWN by an admin (piece 5): when. Hidden from everybody but its
    #: author, who sees it with the note; its skribl withheld in Skribl. A
    #: copy is kept: nothing is deleted by it.
    taken_down_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    #: EDITED by its author (Edit post: the owner's "all yes, build it",
    #: Dec 9, to the Edit post mock; posts.post_edit): when its words, its
    #: title or its drawing last changed. "edited" by its time wherever the
    #: time shows. It keeps its place, by created_at, and nobody is told.
    #: None: as posted.
    edited_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    #: HIDDEN FROM THE GALLERY by its maker (the eye on their own Gallery tab,
    #: the owner's "Yes, the eye in view", Nov 14): when. Its drawing leaves
    #: the Gallery of everyone, the first visit and their Gallery as anybody
    #: else sees it; the post stays on Home, in their Posts and everywhere a
    #: post is. None: in the Gallery. The site's own: Skribl's visibility of
    #: the drawing is untouched (gallery.py).
    gallery_hidden_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    #: A QUOTE POST (above): whether it is one, for good, whatever became of
    #: what it quotes.
    is_quote = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    #: The post it quotes, while that post is there.
    quoted_post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="SET NULL",
                                                    name="fk_social_posts_quoted_post_id"), nullable=True)
    #: The drawing shown outside a post it quotes (its skribl's public id),
    #: while it is one: posted through the composer's Yours, it is the post's
    #: (quoted_post_id), as its hearts and comments are.
    quoted_drawing_id = sa.Column(sa.String(32), nullable=True)
    #: The comment or reply it quotes (the comment thread, step 3), while it
    #: is there. No foreign key (social_comments points at social_posts
    #: already, and a host's create_all sorts the two by them): every way a
    #: comment goes lets go of it in code (reposts.let_go_of_comments), as a
    #: quoted drawing's id is let go of.
    quoted_comment_id = sa.Column(BigId, nullable=True)
    #: Whose the post, the drawing or the comment it quotes is (its maker).
    quoted_owner_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL",
                                                     name="fk_social_posts_quoted_owner_id"), nullable=True)
    #: DRAW BACK (the owner's "All yes", Nov 19; DECISIONS.md, "Draw back,
    #: mocked"): the post whose drawing this one draws back on, while that
    #: post is there. Its drawing holds the original's strokes first and its
    #: own after (posts.post_new builds it), so it plays on as one when the
    #: original goes. is_drawback is kept for good, as is_quote is.
    is_drawback = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    drawn_on_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="SET NULL",
                                                 name="fk_social_posts_drawn_on_id"), nullable=True)
    #: Whose the original is (its maker): the credit, Activity's "Theo drew
    #: back on your drawing", and the nudge.
    drawn_on_owner_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL",
                                                       name="fk_social_posts_drawn_on_owner_id"), nullable=True)
    #: Why its drawing can't be drawn back on yet, read from the drawing as it
    #: was posted (drawback.drawable: "photo", "music", "pages", "recolors";
    #: for a Flip since Nov 25, "loop", "under", "beat"), so the row offers
    #: no pen where it can't be done. None: it can, or a post from before the
    #: column, whose pen stays and is answered when opened (and so is a
    #: Flip's "pages" from before Flips could be drawn back on, its "draw"
    #: from the morning a page that draws itself was refused, and
    #: "recolors" from before recolours could be drawn back on, Nov 25).
    undrawable = sa.Column(sa.String(12), nullable=True)
    #: HER SAY (the owner's "All yes to everything", Nov 20, to the Her say
    #: mock): HIDDEN FROM THE POST IT DRAWS BACK ON, by that post's maker
    #: (the eye on her own strip): when. It leaves her post's strip and its
    #: count, for everybody; it stays its maker's post everywhere else (their
    #: page, Home, its own page, still saying whose it draws back on), and
    #: nobody is told. Nothing is deleted. None: on her post.
    drawn_on_hidden_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    #: HER SAY, WHO CAN DRAW BACK ON IT (the owner's "All yes to everything",
    #: Nov 20, to the Her say mock): its maker's own choice, post by post,
    #: made in the composer or in her post's ⋯. None: everyone signed in
    #: (where every post starts, and every post from before the column);
    #: "follow": only the people its maker follows now; "nobody": nobody
    #: else. Its maker always can, and the draw-backs it has stay
    #: (posts.open_to is the one rule).
    drawback_by = sa.Column(sa.String(8), nullable=True)
    #: HER SAY, WHO CAN QUOTE IT (Talking, mocked; the owner's "all yes", Nov
    #: 28): as drawback_by, for a quote of it (posts.quote_open_to). None:
    #: everyone signed in.
    quote_by = sa.Column(sa.String(8), nullable=True)
    #: HER SAY, WHO CAN COMMENT ON IT (B06: the owner's "Yes to all", Dec 18,
    #: to its mock): as drawback_by, for a comment or a reply on it
    #: (posts.comment_open_to). None: everyone signed in. The comments it has
    #: stay.
    comment_by = sa.Column(sa.String(8), nullable=True)
    #: TAKEN OUT BY ITS ARTIST (Talking, mocked): on a QUOTE, when the maker of
    #: the post it quotes took their drawing out of it. The quote keeps its
    #: words, and shows a note where the drawing was. None: as it was.
    quote_detached_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    #: THE POST'S OWN KEY, MADE ON THE PHONE (the Bluesky diagnostic, Nov 28):
    #: the composer names each post before sending it, so a Post pressed again
    #: after an answer that never came back (the post made, the answer lost)
    #: finds the post it made instead of making a second. One person's keys
    #: are unique; none (older posts, a host's own) is never matched.
    client_key = sa.Column(sa.String(40), nullable=True)
    #: WHOSE HANDS, AND HOW LONG EACH DREW (the walkthrough's mocks, choice 6,
    #: the owner's "all yes", Nov 19). A draw-back's drawing is the
    #: original's strokes, squeezed to three seconds, and then its own, so
    #: its "drawn in" counted the quick replay of hers: 8 sec under a cat
    #: that took 15. JSON, [[person id, ms], ...] in the order they play: the
    #: original's hands first (its own list when it is a draw-back itself, a
    #: jam), this post's maker last. None: not a draw-back, or one from
    #: before the column, said from the two drawings' stored lines while the
    #: original is there (drawback.hands_from_lines).
    hands_json = sa.Column(sa.Text(), nullable=True)
    #: DRAW BACK, TWO HANDS (the owner's "all yes", Nov 25, to the Two Hands
    #: mock: its nine answers, A each, and its first step): this draw-back's
    #: drawing holds its maker's strokes ALONE, and the site lays the
    #: original's under them when it plays (drawback.py), never a copy of
    #: hers. Made so only while the owner's switch is on (drawback.two_hands);
    #: kept for good, as is_drawback is, so a post whose original has gone
    #: still knows to show its maker's strokes alone and say why.
    two_hands = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    #: The drawing it answered, as it was (Skribl's id for the original's
    #: drawing when it was drawn back on: the second answer, "a draw-back
    #: keeps the version it answered"). Let go of, in code, when the original
    #: goes (posts.drop_post). None on every other post.
    drawn_on_skribl_id = sa.Column(sa.String(32), nullable=True)
    #: AN ART POST (above): whether it is one, for good.
    is_art = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    #: AN ART POST'S TITLE, the site's copy of its drawing's own in Skribl, set
    #: with it (posts.post_new, art.adopt; art.fill for one from before the
    #: column), so Search finds it: an art post has no words, and the site
    #: cannot search Skribl's titles of drawings that are posts'. None on every
    #: other post. Its head still says the title as Skribl keeps it.
    title = sa.Column(sa.String(80), nullable=True)

    __table_args__ = (
        #: A drawing, a quote (whose words may be all it has), or words.
        sa.CheckConstraint("skribl_id IS NOT NULL OR is_quote OR words <> ''", name="ck_social_posts_drawn_quoted_or_said"),
        #: A quote shows one thing small: a post, a drawing or a comment.
        sa.CheckConstraint(QUOTES_ONE, name="ck_social_posts_quotes_one"),
        #: An art post is a drawing alone.
        sa.CheckConstraint(ART_ALONE, name="ck_social_posts_art_alone"),
        sa.Index("ix_social_posts_public_id", "public_id", unique=True),
        sa.Index("ix_social_posts_created", "created_at", "public_id"),
        sa.Index("ix_social_posts_person_created", "person_id", "created_at"),
        sa.Index("ix_social_posts_skribl_id", "skribl_id"),
        #: A post's quotes: its count, and its going (the links set to none).
        sa.Index("ix_social_posts_quoted_post_id", "quoted_post_id"),
        #: A drawing's quotes: its count, and its moving into a post.
        sa.Index("ix_social_posts_quoted_drawing_id", "quoted_drawing_id"),
        #: A comment's quotes: its count, and its going (step 3).
        sa.Index("ix_social_posts_quoted_comment_id", "quoted_comment_id"),
        #: A post pressed again finds the one its key made (post_new).
        sa.Index("ix_social_posts_person_client_key", "person_id", "client_key", unique=True),
        #: Quotes of what a person made, newest first: Activity, and deleting
        #: an account.
        sa.Index("ix_social_posts_quoted_owner_created", "quoted_owner_id", "created_at"),
        #: A post's draw-backs: its count, its strip, and its going.
        sa.Index("ix_social_posts_drawn_on_id", "drawn_on_id"),
        #: Draw-backs on what a person made, newest first: Activity.
        sa.Index("ix_social_posts_drawn_on_owner_created", "drawn_on_owner_id", "created_at"),
    )


class Comment(SocialBase):
    """A comment on a post, or a reply to one (phase 2, comments; the
    owner's "all yes on both", Nov 12): a person's words and, since its
    second part, maybe a drawing. A REPLY KEEPS THE REPLY IT ANSWERS (the
    comment thread, step 1; the owner's yes, Nov 17): answers_id, at any
    depth, while parent_id is always the top-level comment its conversation
    hangs under, so a page reads a whole conversation by one index. A list
    shows the direct replies to what its page is about, each with the count
    by its talk cloud and its conversation followed down under it, ten deep
    (Bluesky's way: comments._chains); a tap on one opens its own page.
    The post's own page reads its comments newest first and each
    conversation oldest first, each by an index of its own.

    ON A POST, OR ON A DRAWING (the owner's yes, Nov 12: "Comments on every
    drawing, however it was made"): a comment belongs to a post (post_id),
    or to a drawing shown outside a post (drawing_id, the skribl's own
    public id: Skribl's, so the site has no row of its own for it). Exactly
    one of the two, which the database holds too (ck_social_comments_on_one).
    An answer is on what its comment is on. owner_id is whose that post or
    drawing is, kept on the comment either way, so deleting an account and
    a block never need to ask Skribl whose a drawing was.

    DELETING IS REAL AND SAID IN CODE (comments.retire, posts.drop_post,
    posts.bloob_delete, accounts.delete_person): a comment goes, keeping its
    place (gone, nobody's) while replies hang under it; a post or a drawing
    goes with its comments, an account with its comments (places, kindly,
    the same way) and every comment on what it owned.
    The ON DELETE CASCADEs below are the database's net under that, never
    the way: SQLite enforces them only where Skribl's pragma hook is on."""
    __tablename__ = "social_comments"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    #: The post it is on, or None for one on a drawing shown outside a post.
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=True)
    #: The drawing it is on (shown outside a post: /b/<it>), by its
    #: skribl's public id, or None for one on a post.
    drawing_id = sa.Column(sa.String(32), nullable=True)
    #: Whose the post or the drawing is: deleting their account takes every
    #: comment on what they owned, and a block either way with them closes it.
    owner_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE",
                                              name="fk_social_comments_owner_id"), nullable=False)
    #: Who wrote it; nobody for a place (gone, below).
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=True)
    #: A PLACE (the comment thread; the owner's yes, Nov 17, to "the place
    #: stays"): a comment or a reply deleted while replies hung under it keeps
    #: its row as a quiet place, so they stay where they are: "deleted" (by
    #: its author, or with their account) or "removed" (from their post or
    #: drawing, by its author). Its words, its drawing, its mentions and whose
    #: it was are gone (person_id none); a place with nothing left under it
    #: goes (comments.retire). None for a comment.
    gone = sa.Column(sa.String(8), nullable=True)
    #: The top-level comment a reply's conversation hangs under, at any depth;
    #: None for a comment. A page reads a conversation by it.
    parent_id = sa.Column(BigId, sa.ForeignKey("social_comments.id", ondelete="CASCADE"), nullable=True)
    #: THE REPLY IT ANSWERS (the comment thread, step 1; the owner's yes, Nov
    #: 17): the comment or the reply whose Reply was pressed, at any depth;
    #: None for a comment. A list shows one level of it, each with "Read N
    #: replies" to its own page (comments.py). It is empty for the replies from before it,
    #: which answer their comment (comments.answered): the first level, as then.
    answers_id = sa.Column(BigId, sa.ForeignKey("social_comments.id", ondelete="CASCADE",
                                                name="fk_social_comments_answers_id"), nullable=True)
    #: WHOM AN ANSWER ANSWERS (notifications): the author of the comment or the
    #: answer whose Answer was pressed. parent_id cannot say it: an answer to
    #: an answer sits under the same top-level comment, whoever wrote that.
    #: Activity's "replied to your comment" reads it. None for a comment; set to
    #: nothing, in code, when that person's account goes (ON DELETE SET NULL
    #: is the net).
    to_person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL",
                                                  name="fk_social_comments_to_person_id"), nullable=True)
    #: Plain text as typed, tidied (posts.check_words); may be empty when a
    #: drawing says it.
    words = sa.Column(sa.String(WORDS_MAX), nullable=False, default="", server_default="")
    #: A drawing answer (the second part): a skribl posted UNLISTED through
    #: create_post in the same request as this row, deleted with it
    #: (delete_post). None for words alone.
    skribl_id = sa.Column(sa.String(32), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    #: TAKEN DOWN by an admin (Your Reports): when. Hidden from everybody but
    #: its author, who sees it with the note; nothing is deleted by it.
    taken_down_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    #: HIDDEN BY THE ONE IT IS ON (Talking, mocked; the owner's "all yes",
    #: Nov 28: draw-backs' eye, for a comment): when the post's or the
    #: drawing's owner hid it. It leaves their post's list and its count for
    #: everybody but the two of them, with every reply under it; to its owner
    #: it is one quiet line ("A comment you hid. Show"), to its author it is
    #: as it was, and nobody is told. Nothing is deleted. None: shown.
    owner_hidden_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        #: On a post or on a drawing: exactly one.
        sa.CheckConstraint("(post_id IS NOT NULL AND drawing_id IS NULL) OR (post_id IS NULL AND drawing_id IS NOT NULL)",
                           name="ck_social_comments_on_one"),
        #: Somebody's, or a place.
        sa.CheckConstraint("person_id IS NOT NULL OR gone IS NOT NULL", name="ck_social_comments_someones"),
        sa.Index("ix_social_comments_public_id", "public_id", unique=True),
        sa.Index("ix_social_comments_post_created", "post_id", "created_at"),
        sa.Index("ix_social_comments_drawing_created", "drawing_id", "created_at"),
        sa.Index("ix_social_comments_parent_created", "parent_id", "created_at"),
        #: A reply's own replies, oldest first.
        sa.Index("ix_social_comments_answers_created", "answers_id", "created_at"),
        sa.Index("ix_social_comments_person_id", "person_id"),
        #: Whose it is, newest first: Activity's comments on what you own, and
        #: the bell's dot (since you last looked); deleting an account by it.
        sa.Index("ix_social_comments_owner_created", "owner_id", "created_at"),
        #: Replies to you, newest first: Activity's "replied to your comment".
        sa.Index("ix_social_comments_to_created", "to_person_id", "created_at"),
        sa.Index("ix_social_comments_skribl_id", "skribl_id"),
    )


#: A like is on a post, a drawing or a comment: exactly one (the comment
#: thread, step 2; migration 5beec18dc5fe says the same).
LIKE_ON_ONE = ("(CASE WHEN post_id IS NULL THEN 0 ELSE 1 END + CASE WHEN drawing_id IS NULL THEN 0 ELSE 1 END"
               " + CASE WHEN comment_id IS NULL THEN 0 ELSE 1 END) = 1")


class Like(SocialBase):
    """A like (phase 2, likes; the owner's D on the likes mock, Nov 13): one
    person liking a post, or a drawing shown outside a post, once; tapping the
    heart again unlikes, and the row goes. Shaped as a comment is: on a post
    (post_id) or a drawing (drawing_id, the skribl's own public id), or since
    the comment thread's step 2 a comment or a reply (comment_id: the owner's
    yes, Nov 17, "the same choices as a post"), exactly one
    (ck_social_likes_on_one), and owner_id is whose that post, drawing or
    comment is, kept on the row so a block, Activity and deleting an account
    never ask Skribl. A person likes a thing once: the three unique indexes
    (each kind's id is empty on the others, and empties never collide).

    EACH LIKE KEEPS ITS MOMENT: at_ms is where the drawing's replay was when
    the heart was tapped while it played, on the drawing's own clock (the
    in-post player's playhead seam), or nothing when it was not playing; such
    a like counts all the same.

    A like on a comment keeps no moment (its drawing's line has no dots).

    DELETING IS REAL AND SAID IN CODE (likes.py, from posts.drop_post,
    posts.bloob_delete, comments.retire and accounts.delete_person): a post,
    a drawing or a comment goes with its likes (a comment that keeps its
    place too: a place is nobody's, and nothing to like), an account with its
    own and every like on what it owned. The ON DELETE CASCADEs are the net
    under that, as for comments."""
    __tablename__ = "social_likes"

    id = sa.Column(BigId, primary_key=True)
    #: The post it is on, or None for one on a drawing shown outside a post.
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=True)
    #: The drawing it is on (shown outside a post), by its skribl's public id.
    drawing_id = sa.Column(sa.String(32), nullable=True)
    #: The comment or reply it is on (the comment thread, step 2), or None.
    comment_id = sa.Column(BigId, sa.ForeignKey("social_comments.id", ondelete="CASCADE",
                                                name="fk_social_likes_comment_id"), nullable=True)
    #: Whose the post, the drawing or the comment is (its maker).
    owner_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: Who liked it.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: Where the drawing was, in ms on its own replay clock, when the heart was
    #: tapped while it played; None when it was not playing.
    at_ms = sa.Column(sa.Integer(), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        #: On a post, on a drawing or on a comment: exactly one.
        sa.CheckConstraint(LIKE_ON_ONE, name="ck_social_likes_on_one"),
        #: Once a person, once a thing.
        sa.Index("ix_social_likes_person_post", "person_id", "post_id", unique=True),
        sa.Index("ix_social_likes_person_drawing", "person_id", "drawing_id", unique=True),
        sa.Index("ix_social_likes_person_comment", "person_id", "comment_id", unique=True),
        #: A thing's likes, newest first: its count, and who liked it.
        sa.Index("ix_social_likes_post_created", "post_id", "created_at"),
        sa.Index("ix_social_likes_drawing_created", "drawing_id", "created_at"),
        sa.Index("ix_social_likes_comment_created", "comment_id", "created_at"),
        #: Whose, newest first: Activity's likes on what you made.
        sa.Index("ix_social_likes_owner_created", "owner_id", "created_at"),
        #: Who liked, newest first: your profile's Likes tab (the map's step 4).
        sa.Index("ix_social_likes_person_created", "person_id", "created_at"),
    )


#: A bookmark keeps a post, a drawing or a comment: exactly one (the comment
#: thread, step 3; migration 36a8b352b347 says the same).
BOOKMARK_ON_ONE = ("(CASE WHEN post_id IS NULL THEN 0 ELSE 1 END + CASE WHEN drawing_id IS NULL THEN 0 ELSE 1 END"
                   " + CASE WHEN comment_id IS NULL THEN 0 ELSE 1 END) = 1")


class Bookmark(SocialBase):
    """A bookmark (the map, part two, item 2; the owner's "All yes" on the
    bookmarks mock, Nov 14): one person keeping a post, or a drawing shown
    outside a post, to come back to, once; "Remove bookmark" takes it away,
    and the row goes. Shaped as a like is: on a post (post_id) or a drawing
    (drawing_id, the skribl's own public id), exactly one
    (ck_social_bookmarks_on_one), and owner_id is whose that post or drawing
    is, kept on the row so a block and deleting an account never ask Skribl.
    A person keeps a thing once: the two unique indexes (an id is empty on
    the other kind, and empties never collide). Since the comment thread's
    step 3, a comment or a reply too (comment_id; the ⋯'s Bookmark on it),
    exactly one of the three.

    YOURS ALONE, AND NOBODY IS TOLD (bookmarks.py): your own page's
    Bookmarks tab reads them, newest first, by the person's own index; no
    page counts them, and Activity never reads them.

    DELETING IS REAL AND SAID IN CODE (bookmarks.py, from posts.drop_post,
    posts.bloob_delete and accounts.delete_person): a post or a drawing goes
    with its bookmarks, an account with its own and every bookmark on what it
    owned. The ON DELETE CASCADEs are the net under that, as for likes."""
    __tablename__ = "social_bookmarks"

    id = sa.Column(BigId, primary_key=True)
    #: The post it keeps, or None for one on a drawing shown outside a post.
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=True)
    #: The drawing it keeps (shown outside a post), by its skribl's public id.
    drawing_id = sa.Column(sa.String(32), nullable=True)
    #: The comment or reply it keeps (the comment thread, step 3), or None.
    comment_id = sa.Column(BigId, sa.ForeignKey("social_comments.id", ondelete="CASCADE",
                                                name="fk_social_bookmarks_comment_id"), nullable=True)
    #: Whose the post, the drawing or the comment is (its maker).
    owner_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: Who kept it.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        #: On a post, on a drawing or on a comment: exactly one.
        sa.CheckConstraint(BOOKMARK_ON_ONE, name="ck_social_bookmarks_on_one"),
        #: Once a person, once a thing.
        sa.Index("ix_social_bookmarks_person_post", "person_id", "post_id", unique=True),
        sa.Index("ix_social_bookmarks_person_drawing", "person_id", "drawing_id", unique=True),
        sa.Index("ix_social_bookmarks_person_comment", "person_id", "comment_id", unique=True),
        #: A comment's: its going (step 3).
        sa.Index("ix_social_bookmarks_comment_id", "comment_id"),
        #: Yours, newest first: your own page's Bookmarks tab.
        sa.Index("ix_social_bookmarks_person_created", "person_id", "created_at"),
        #: A thing's: deleting a post or a drawing, and a drawing's moving
        #: into a post, take its bookmarks by these.
        sa.Index("ix_social_bookmarks_post_id", "post_id"),
        sa.Index("ix_social_bookmarks_drawing_id", "drawing_id"),
        #: Whose: deleting an account takes every bookmark on what it owned.
        sa.Index("ix_social_bookmarks_owner_id", "owner_id"),
    )


class QuietPost(SocialBase):
    """QUIET THIS POST (the owner's "all yes" to Talking, mocked, Nov 28;
    Bluesky's Mute thread): one person no longer hearing about one post in
    Activity or as a nudge: its comments, replies, draw-backs, likes, reposts,
    quotes and the mentions in its comments (quiet.py). Nobody is muted and
    nobody is told; "Hear about this post again" takes the row away.

    DELETING IS REAL AND SAID IN CODE (quiet.py, from posts.drop_post and
    accounts.delete_person); the ON DELETE CASCADEs are the net under that."""
    __tablename__ = "social_quiet_posts"

    id = sa.Column(BigId, primary_key=True)
    #: Who no longer hears about it.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: The post.
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        #: Once a person, once a post; and a person's own, read by Activity.
        sa.Index("ix_social_quiet_posts_person_post", "person_id", "post_id", unique=True),
        #: A post going takes its rows by this.
        sa.Index("ix_social_quiet_posts_post_id", "post_id"),
    )


class Pin(SocialBase):
    """PIN THIS POST (the owner's idea, Nov 23; the Pin mock's A and A, the
    owner's "all yes", Nov 25): one post of your own kept first on your
    page's Posts tab, with a small "Pinned" line, for you and anyone who
    visits (pins.py). ONE AT A TIME: a person has one row (unique), and
    pinning another post moves it.

    DELETING IS REAL AND SAID IN CODE (pins.py, from posts.drop_post and
    accounts.delete_person): a post goes with its pin, an account with its
    own. The ON DELETE CASCADEs are the net under that, as for bookmarks."""
    __tablename__ = "social_pins"

    id = sa.Column(BigId, primary_key=True)
    #: Whose page it leads.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: The post pinned: always the person's own (pins.py refuses any other).
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        #: One a person.
        sa.Index("ix_social_pins_person_id", "person_id", unique=True),
        #: A post's: deleting it takes its pin by this.
        sa.Index("ix_social_pins_post_id", "post_id"),
    )


class TwoHands(SocialBase):
    """WHAT A TWO-HANDS DRAW-BACK KEEPS BESIDE ITS OWN DRAWING (Draw back,
    two hands; drawback.py), made when it is posted, from the two drawings
    then: the picture it rests on while hers is there (her drawing under his
    lines, as the Pad painted it: lib/drawback.js paintUnder; a share card
    like any drawing's), and the line both hands make together (Skribl's
    line_of the joined drawing: its scrubber's shape and its times). His own
    drawing's picture and line are his alone, so these are the site's,
    shown only to somebody her drawing is shown to (posts.hands_states),
    and they go, in code, when her drawing goes or his post does
    (posts.drop_post); the ON DELETE CASCADE is the net."""
    __tablename__ = "social_two_hands"

    #: The draw-back they belong to.
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), primary_key=True)
    #: A data: URL of an image (PNG or JPEG), as a drawing's thumbnail is.
    picture = sa.Column(sa.Text(), nullable=True)
    #: The same, sharp: the two drawings alone, up to 1600 pixels on the long
    #: side, as Skribl keeps one for any other drawing (skribl/pictures.py
    #: `large`). None on one posted before Jan 1, which rests on the card's.
    large = sa.Column(sa.Text(), nullable=True)
    #: JSON: the joined drawing's line, as Skribl describes a drawing's.
    line_json = sa.Column(sa.Text(), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)


class AnswerTile(SocialBase):
    """WHAT ONE PERSON ADDED, CUT CLOSE (Draw-backs on Home, the owner's 2
    and "What each person added", Nov 29): the small picture a draw-back's
    maker's editor made of their own lines as they posted it (Skribl's
    lib/postedcard.js tile: their ink on the drawing's paper, a 4:3 box
    round it, 160x120), which a card's answers line shows among the newest
    answers to the drawing (posts.answers_of; served at
    /p/<id>/tile). Kept whichever way the draw-back is kept (joined,
    or two hands); none from an editor before it, and the line shows the
    whole draw-back then. It goes, in code, with its post (posts.drop_post);
    the ON DELETE CASCADE is the net."""
    __tablename__ = "social_answer_tiles"

    #: The draw-back it belongs to.
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), primary_key=True)
    #: A data: URL of an image (PNG or JPEG), as a drawing's thumbnail is.
    picture = sa.Column(sa.Text(), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)


class Letter(SocialBase):
    """A DRAWN LETTER (the owner's yes, Nov 26, A for all six; DECISIONS.md,
    "Drawn letters, mocked"; letters.py): one person's drawing for one other
    person, only ever between the two of them. Its drawing is Skribl's, made
    with the site's own visibility "letter", which the host's policy lets
    its two read and nobody else (letters.readable), and which neither of
    them can change (Skribl's held states). Never a post: Home and the Posts
    tab list post rows, so a letter keeps a table of its own.

    WRITTEN BACK ON (choice 5, Draw back's way): written_on_id is the letter
    it answers, and its drawing holds that one's strokes first, squeezed to
    three seconds when longer, then its own at its own pace (drawback.join);
    hand_at_ms is where its own hand starts on the player's line. The two of
    you show each sheet once: a letter written back on is inside the one
    written on it.

    OPENED (opened_at) when the recipient's page starts playing it, by a POST
    from the page, never on a GET. The sender can take it back until then
    (the row and its drawing go); nothing says when it was opened. DELETED
    FROM ONE SIDE (sender_deleted_at, recipient_deleted_at): gone from that
    person's pages; once both have, the row and its drawing go. TAKEN DOWN by
    an admin (taken_down_at), its drawing withheld in Skribl.

    Deleting an account takes every letter it sent or received, and their
    drawings, in code (accounts.delete_person); the ON DELETE CASCADEs are
    the net under that."""
    __tablename__ = "social_letters"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    sender_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    recipient_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: Its drawing, Skribl's public id (visibility "letter").
    skribl_id = sa.Column(sa.String(32), nullable=False)
    #: The letter it was written back on, while that one is there.
    written_on_id = sa.Column(BigId, sa.ForeignKey("social_letters.id", ondelete="SET NULL",
                                                   name="fk_social_letters_written_on_id"), nullable=True)
    #: Where this hand starts in the drawing, in the drawing's own time (ms):
    #: the mark on the player's line. None on fresh paper.
    hand_at_ms = sa.Column(sa.Integer(), nullable=True)
    #: Whose hands and how long each drew, as a draw-back's (drawback.hands):
    #: JSON [[person id, ms], ...] in the order they play.
    hands_json = sa.Column(sa.Text(), nullable=True)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    opened_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    sender_deleted_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    recipient_deleted_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    taken_down_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        #: Nobody writes to themselves.
        sa.CheckConstraint("sender_id <> recipient_id", name="ck_social_letters_not_self"),
        sa.Index("ix_social_letters_public_id", "public_id", unique=True),
        #: Letters to a person, newest first: Letters, and the envelope's dot.
        sa.Index("ix_social_letters_recipient_created", "recipient_id", "created_at"),
        #: Letters from a person, newest first: Letters, and the two of you.
        sa.Index("ix_social_letters_sender_created", "sender_id", "created_at"),
        #: A drawing's letter: who may read it (the policy, asked per drawing).
        sa.Index("ix_social_letters_skribl_id", "skribl_id"),
        #: A letter's write-backs: the sheet shown once.
        sa.Index("ix_social_letters_written_on_id", "written_on_id"),
    )


class Repost(SocialBase):
    """A repost (the map, part two, item 3; the owner's "All yes" on the
    reposts mock, Nov 14): one person showing a post (somebody's, or their
    own) to the people who follow them, once; "Undo repost" takes it away,
    and the row goes. ONE DRAWING, ONE CONVERSATION: a repost is no post of
    its own. It shows the original, on Home's Following for the people who
    follow the reposter and on the reposter's Posts tab, with "Mira Lopez
    reposted" at the top of the original's own card, its hearts and comments
    the original's (reposts.py). A drawing shown outside a post is reposted
    by nobody (only its maker posts it); it can be quoted.

    owner_id is whose the post is (its author), kept on the row so a block,
    Activity ("Mira reposted your post") and deleting an account never ask
    anything else. A person reposts a post once (the unique pair).

    A COMMENT TOO (the comment thread, step 3; the owner's yes, Nov 17, to
    "A Comment Shared": A, the way to it above): comment_id instead of
    post_id, exactly one of the two (ck_social_reposts_on_one); its card on
    Home and the reposter's Posts tab is the comment's, the way to it above
    it; owner_id the comment's author. Once a person a comment.

    DELETING IS REAL AND SAID IN CODE (reposts.py, from posts.drop_post and
    accounts.delete_person): a post goes with its reposts, an account with
    its own and every repost of what it owned. The ON DELETE CASCADEs are
    the net under that, as for likes."""
    __tablename__ = "social_reposts"

    id = sa.Column(BigId, primary_key=True)
    #: Who reposted it.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: The post reposted (the original), or None for a comment's.
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=True)
    #: The comment or reply reposted (the comment thread, step 3), or None.
    comment_id = sa.Column(BigId, sa.ForeignKey("social_comments.id", ondelete="CASCADE",
                                                name="fk_social_reposts_comment_id"), nullable=True)
    #: Whose the post is (its author).
    owner_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        #: Of a post or of a comment: exactly one.
        sa.CheckConstraint("(post_id IS NULL) <> (comment_id IS NULL)", name="ck_social_reposts_on_one"),
        #: Once a person, once a post; once a person, once a comment.
        sa.Index("ix_social_reposts_person_post", "person_id", "post_id", unique=True),
        sa.Index("ix_social_reposts_person_comment", "person_id", "comment_id", unique=True),
        #: A comment's: its count, and its going.
        sa.Index("ix_social_reposts_comment_id", "comment_id"),
        #: A person's, newest first: their Posts tab, and Home's Following.
        sa.Index("ix_social_reposts_person_created", "person_id", "created_at"),
        #: A post's: its count, and its going.
        sa.Index("ix_social_reposts_post_id", "post_id"),
        #: Whose, newest first: Activity's reposts of what you made.
        sa.Index("ix_social_reposts_owner_created", "owner_id", "created_at"),
    )


class Mention(SocialBase):
    """A mention (the map, part two, item 4; the owner's "All yes" on the
    mentions mock, Nov 15): an @handle in a post's words, or in a comment's
    or an answer's, that is somebody. Written in the same transaction as the
    post or the comment (mentions.py), the first ten people named in it
    (mentions.MOST), and never changed after: posts and comments can't be
    edited.

    WHO, AND AS TYPED: person_id is who was mentioned, `typed` the handle as
    it was typed (without the @). The words keep their own spelling, and the
    link goes to the person by their id, so a handle that changes later
    never breaks an old mention: "@as-typed" still opens their page.

    ON A POST OR ON A COMMENT, exactly one (ck_social_mentions_on_one). by_id
    is who wrote it; owner_id whose the post is, or what the comment is on (a
    post or a drawing shown outside a post), kept on the row as a comment
    keeps it, so deleting an account never asks anything else.

    TOLD IN ACTIVITY, worked out at read time (activity.py), never kept as a
    row of its own: "Rook mentioned you". Once a person a post, and once a
    person a comment (the two unique indexes).

    DELETING IS REAL AND SAID IN CODE (mentions.py, from posts.drop_post,
    comments' every delete and accounts.delete_person): a post or a comment
    goes with its mentions, an account with the mentions of it and every
    mention it wrote. The ON DELETE CASCADEs are the net under that."""
    __tablename__ = "social_mentions"

    id = sa.Column(BigId, primary_key=True)
    #: Who was mentioned.
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: Who wrote the words.
    by_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: The post whose words mention them, or None for a comment's.
    post_id = sa.Column(BigId, sa.ForeignKey("social_posts.id", ondelete="CASCADE"), nullable=True)
    #: The comment (or answer) whose words mention them, or None for a post's.
    comment_id = sa.Column(BigId, sa.ForeignKey("social_comments.id", ondelete="CASCADE"), nullable=True)
    #: Whose the post is, or what the comment is on (its maker).
    owner_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: The handle as it was typed, without the @.
    typed = sa.Column(sa.String(20), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        #: In a post or in a comment: exactly one.
        sa.CheckConstraint("(post_id IS NOT NULL AND comment_id IS NULL) OR (post_id IS NULL AND comment_id IS NOT NULL)",
                           name="ck_social_mentions_on_one"),
        #: Once a person, once a post or a comment.
        sa.Index("ix_social_mentions_person_post", "person_id", "post_id", unique=True),
        sa.Index("ix_social_mentions_person_comment", "person_id", "comment_id", unique=True),
        #: Theirs, newest first: Activity's "mentioned you", and the bell's dot.
        sa.Index("ix_social_mentions_person_created", "person_id", "created_at"),
        #: A post's and a comment's: the links in their words (one read a
        #: page), and their going.
        sa.Index("ix_social_mentions_post_id", "post_id"),
        sa.Index("ix_social_mentions_comment_id", "comment_id"),
        #: Who wrote them, and whose: deleting an account.
        sa.Index("ix_social_mentions_by_id", "by_id"),
        sa.Index("ix_social_mentions_owner_id", "owner_id"),
    )


class Follow(SocialBase):
    """One person following another (phase 2, follows; the owner's "Yes to
    all" on the follow mock, B, Nov 13): their new drawings show first on the
    follower's Home. Who follows whom is only ever the person's own to see
    (follows.py).

    ONE ROW A PAIR, FOR AS LONG AS THEY BOTH STAY (unique on the pair), and
    nobody follows themselves (ck_social_follows_not_self). created_at is when
    the follower FIRST followed. Unfollowing sets ended_at and keeps the row,
    so that following again (ended_at back to nothing, created_at kept) never
    tells them twice: Activity reads created_at. Every read of who follows
    whom takes ended_at IS NULL.

    A BLOCK ENDS IT BOTH WAYS, and for good: the rows go (safety.py), so
    lifting the block brings nothing back. Deleting an account takes its rows
    both ways, in code (accounts.delete_person); the ON DELETE CASCADEs are
    the net under that.

    Indexed both ways, newest first: whom a person follows (their Following
    list, and Home's Following, through the pair), and who follows a person
    (their Followers list, the counts on their page, and Activity's
    "followed you", since you last looked and before)."""
    __tablename__ = "social_follows"

    id = sa.Column(BigId, primary_key=True)
    #: Who follows.
    follower_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: Whom.
    followed_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: When they first followed (kept through an unfollow and a follow again).
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    #: When they unfollowed; None while they follow.
    ended_at = sa.Column(sa.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        #: Nobody follows themselves.
        sa.CheckConstraint("follower_id <> followed_id", name="ck_social_follows_not_self"),
        #: One row a pair.
        sa.Index("ix_social_follows_pair", "follower_id", "followed_id", unique=True),
        #: Whom a person follows, newest first.
        sa.Index("ix_social_follows_follower_created", "follower_id", "created_at"),
        #: Who follows a person, newest first.
        sa.Index("ix_social_follows_followed_created", "followed_id", "created_at"),
    )


class Mute(SocialBase):
    """One person muting another (phase 2, mutes; the owner's "Yes to all" on
    the mute mock, C, quiet everywhere, Nov 13): what the muted person makes
    stops reaching the one who muted them (their posts and drawings leave
    Home and Explore, their comments fold to a line with Show, their likes,
    comments and follows leave Activity), while their page and their posts
    stay open to them (mutes.py). ONE WAY AND QUIET: nothing changes for the
    person muted, and they are never told; who muted whom is only ever the
    muter's to see (Settings, Muted).

    One row a pair (unique), and nobody mutes themselves
    (ck_social_mutes_not_self). Unmuting deletes the row: nothing about a
    mute is kept once it is lifted, and nothing it quieted was ever deleted
    (Activity and the comments are read each time), so all of it comes back.
    It never touches a follow, either way (the owner's rule 3), and a block
    leaves it standing: lift the block and they are still muted, as it was.

    Indexed by whose and when, newest first (Settings' list), by the pair
    (the once-a-request read of whom a person muted, and one row a pair), and
    by whom (deleting an account, both ways, and the cascade's own net).
    Deleting an account takes its rows both ways, in code (accounts.
    delete_person); the ON DELETE CASCADEs are the net under that."""
    __tablename__ = "social_mutes"

    id = sa.Column(BigId, primary_key=True)
    #: Who muted.
    muter_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: Whom.
    muted_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    #: When.
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        #: Nobody mutes themselves.
        sa.CheckConstraint("muter_id <> muted_id", name="ck_social_mutes_not_self"),
        #: One row a pair; whom a person muted, read once a request.
        sa.Index("ix_social_mutes_pair", "muter_id", "muted_id", unique=True),
        #: Whom a person muted, newest first (Settings).
        sa.Index("ix_social_mutes_muter_created", "muter_id", "created_at"),
        #: Who muted a person (deleting an account, both ways).
        sa.Index("ix_social_mutes_muted_id", "muted_id"),
    )


class Block(SocialBase):
    """One person blocking another (Safety, piece 5; the owner's "all yes",
    Nov 12): both ways, and quietly. While a row stands neither sees the
    other's posts, drawings or profile, and the blocked person is never told.
    Only the blocker lifts it (Unblock, in Settings). It goes with either
    account (ON DELETE CASCADE)."""
    __tablename__ = "social_blocks"

    id = sa.Column(BigId, primary_key=True)
    blocker_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    blocked_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        sa.Index("ix_social_blocks_pair", "blocker_id", "blocked_id", unique=True),
        sa.Index("ix_social_blocks_blocked_id", "blocked_id"),
    )


class Report(SocialBase):
    """One report of something on the site (Safety, piece 5): somebody, a post,
    a drawing shown outside a post, or a comment, with a reason from a closed
    set (safety.REASONS) and a note if they wrote one. A row in the admins'
    queue, never an action by itself: nothing is hidden until an admin takes
    it down. Who reported it (reporter_id) is for the admins' eyes only;
    reporter_key is a keyed hash of the reporter (a person, or for somebody
    signed out their address), so one reporter makes one row for one thing.
    A report outlives the thing it is about: whose it was (about_id) is set
    to nothing when their account goes, and the report stays a record."""
    __tablename__ = "social_reports"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    kind = sa.Column(sa.String(12), nullable=False)
    #: What is reported, by its own public id: a person's (site:...), a
    #: post's, a drawing's (Skribl's), a comment's.
    target = sa.Column(sa.String(40), nullable=False)
    #: Whose it is: the person reported, or the one who made the thing.
    about_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL"), nullable=True)
    reason = sa.Column(sa.String(16), nullable=False)
    note = sa.Column(sa.String(REPORT_NOTE_MAX), nullable=True)
    reporter_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL"), nullable=True)
    reporter_key = sa.Column(sa.String(64), nullable=False)
    state = sa.Column(sa.String(12), nullable=False, default="open", server_default="open")
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    handled_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    handled_by_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL"), nullable=True)

    __table_args__ = (
        sa.CheckConstraint("kind IN ('person', 'post', 'drawing', 'comment', 'letter')", name="ck_social_reports_kind"),
        sa.CheckConstraint("state IN ('open', 'kept', 'taken_down')", name="ck_social_reports_state"),
        sa.Index("ix_social_reports_public_id", "public_id", unique=True),
        sa.Index("ix_social_reports_once", "kind", "target", "reporter_key", unique=True),
        sa.Index("ix_social_reports_state_created", "state", "created_at"),
        sa.Index("ix_social_reports_about_id", "about_id"),
        sa.Index("ix_social_reports_reporter_id", "reporter_id"),
        sa.Index("ix_social_reports_handled_by_id", "handled_by_id"),
    )


class Problem(SocialBase):
    """Something that went wrong, told by whoever met it (Report a problem;
    problems.py): what they typed, and what their page said of itself, which is
    never a drawing, its title or its sound. For the admins' eyes only, on their
    Reports page, until one of them marks it done.

    `person_id` is who told it, so it can be answered; None for somebody signed
    out. It is theirs: it goes when their account does."""
    __tablename__ = "social_problems"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=True)
    #: Where they were (problems.PLACES).
    place = sa.Column(sa.String(16), nullable=False)
    words = sa.Column(sa.Text, nullable=False)
    details = sa.Column(sa.Text, nullable=False)
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    done_at = sa.Column(sa.DateTime(timezone=True), nullable=True)
    done_by_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="SET NULL"), nullable=True)

    __table_args__ = (
        sa.Index("ix_social_problems_public_id", "public_id", unique=True),
        sa.Index("ix_social_problems_open", "done_at", "created_at"),
        sa.Index("ix_social_problems_person_id", "person_id"),
        sa.Index("ix_social_problems_done_by_id", "done_by_id"),
    )


#: What a device may be nudged for (push.py), each its own row in Settings,
#: and what a new one starts with: the dot's rule (the owner's "All yes" to
#: Blooby's Nudges, Nov 18): what needs an answer buzzes, the rest waits in
#: Activity; the number on the icon on.
#: A new letter (letters.py; the owner's yes, Nov 26: "A push for a new
#: letter, with its own switch in Settings, on by default") is its own kind.
PUSH_KINDS = ("replies", "mentions", "likes", "follows", "reposts", "letters", "badge")
PUSH_DEFAULTS = {"replies": True, "mentions": True, "likes": False, "follows": False, "reposts": False,
                 "letters": True, "badge": True}


class PushSubscription(SocialBase):
    """A device that may be nudged (push notifications; the owner's "All yes"
    to Blooby's Nudges, Nov 18): one browser's, or one Home Screen app's,
    push subscription, as the browser hands it over when the person turns
    nudges on. The endpoint is the push service's address for that device
    (Apple's, Google's, Mozilla's or Microsoft's; push.py sends nothing
    anywhere else), p256dh and auth the keys a nudge is sealed with for it.

    EACH DEVICE KEEPS ITS OWN CHOICES: the permission belongs to the device,
    so the switches do too, a column a kind (PUSH_KINDS), starting at
    PUSH_DEFAULTS.

    IT LIVES WITH THE SIGN-IN THAT MADE IT: gen is the person's session_gen
    then (Sign out everywhere moves it on, and a device of an older one is
    never nudged), and browser a hash of that browser's sign-in, so signing
    out there takes its nudges with it (accounts.signout). An endpoint is one
    device's, so it is once in the table: a second account signing in on the
    same device takes it over.

    DELETING IS SAID IN CODE (push.drop_person_pushes, from
    accounts.delete_person); the ON DELETE CASCADE is the net under it. A
    device the push service says is gone (404 or 410) is deleted when a nudge
    finds it so."""
    __tablename__ = "social_push_subscriptions"

    id = sa.Column(BigId, primary_key=True)
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    endpoint = sa.Column(sa.String(1024), nullable=False)
    p256dh = sa.Column(sa.String(128), nullable=False)
    auth = sa.Column(sa.String(64), nullable=False)
    gen = sa.Column(sa.Integer(), nullable=False)
    browser = sa.Column(sa.String(64), nullable=False)
    replies = sa.Column(sa.Boolean(), nullable=False, default=True, server_default=sa.true())
    mentions = sa.Column(sa.Boolean(), nullable=False, default=True, server_default=sa.true())
    likes = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    follows = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    reposts = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())
    letters = sa.Column(sa.Boolean(), nullable=False, default=True, server_default=sa.true())
    badge = sa.Column(sa.Boolean(), nullable=False, default=True, server_default=sa.true())
    created_at = sa.Column(sa.DateTime(timezone=True), nullable=False, default=utcnow)
    #: The time of the newest Activity row a nudge has told this device about:
    #: a row no newer is never told again (push._tell), so something that
    #: makes no row of its own (a muted person's comment) cannot buzz an older
    #: one a second time.
    told_up_to = sa.Column(sa.DateTime(timezone=True), nullable=True)

    __table_args__ = (
        #: One device, once.
        sa.Index("ix_social_push_subscriptions_endpoint", "endpoint", unique=True),
        #: A person's devices: a nudge's, signing out's, deleting an account's.
        sa.Index("ix_social_push_subscriptions_person_id", "person_id"),
    )


class SignIn(SocialBase):
    """One sign-in, on one phone or computer (N7, your signed-in devices: the
    owner's "Yes to all", Dec 20, to its mock): what Settings' Signed in
    lists, and what lets a person sign one of them out from another.

    WHAT IT KEEPS, AND ALL IT KEEPS (the mock's third answer): the kind of
    device (phone, tablet or computer), what it is ("iPhone", "Windows
    computer") and its browser ("Safari", "Edge", "Home Screen app"), named
    from what the browser says of itself as it signs in (signins.describe;
    the browser's own words are never kept), and two days: the day it signed
    in and the last day it was used, each in the device's own time where it
    told us its offset from UTC as it signed in (that offset rides in its own
    cookie, never here). Never a place, an internet address or a time of day.

    IT IS THE SIGN-IN'S, BY ITS MARK: a keyed hash of the cookie's own random
    part (security.sign_mark), the same one the device's nudges carry, so
    signing a device out takes its nudges too. Every request a signed-in
    cookie makes is checked against it (security.current_person): a row
    ENDED is a sign-in signed out (here, or from another device), and its
    cookie is nobody's, a copy of it too. A cookie with no row is a sign-in
    from before the list (or one whose row was lost): it is given one, its
    day from the cookie's own signed time.

    IT GOES WITH ITS COOKIE: a sign-in lasts 30 days (security.SIGNED_IN_FOR),
    so a row is listed for 30 days from the day it signed in, and deleted
    two days after that (signins.sweep), an ended one too, when its cookie
    cannot be read by anybody. Sign out everywhere deletes a person's rows
    (their generation moved on, so every cookie is nobody's anyway); deleting
    an account deletes them in code (signins.drop_person_signins), and the ON
    DELETE CASCADE is the net under it."""
    __tablename__ = "social_signins"

    id = sa.Column(BigId, primary_key=True)
    public_id = sa.Column(sa.String(24), nullable=False)
    person_id = sa.Column(BigId, sa.ForeignKey("social_people.id", ondelete="CASCADE"), nullable=False)
    mark = sa.Column(sa.String(64), nullable=False)
    kind = sa.Column(sa.String(8), nullable=False)
    device = sa.Column(sa.String(24), nullable=True)
    browser = sa.Column(sa.String(24), nullable=True)
    signed_in_on = sa.Column(sa.Date(), nullable=False)
    seen_on = sa.Column(sa.Date(), nullable=False)
    ended = sa.Column(sa.Boolean(), nullable=False, default=False, server_default=sa.false())

    __table_args__ = (
        #: A sign-in's own id, for the form that signs it out.
        sa.Index("ix_social_signins_public_id", "public_id", unique=True),
        #: One row a sign-in: every request finds its own by it.
        sa.Index("ix_social_signins_mark", "mark", unique=True),
        #: A person's sign-ins: Settings' list, Sign out everywhere, deleting.
        sa.Index("ix_social_signins_person_id", "person_id"),
    )


def attach_to_metadata(metadata):
    """Put the site's tables on a host's metadata, so its create_all() makes
    them too (the demo's `flask init-db` and the harness's fresh databases).
    A host that migrates runs social/migrations instead; not both."""
    for table in SocialBase.metadata.tables.values():
        if table.name not in metadata.tables:
            table.to_metadata(metadata)
