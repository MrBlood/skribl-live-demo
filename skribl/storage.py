"""Where media actually lives.

v131 stores audio and images as base64 data URLs INSIDE `payload_json`. That is a
fine demo and a dead end for a platform:

  * A single post routinely runs to megabytes. A feed of fifty is a hundred
    megabytes of JSON, which is why the listing endpoint had to exclude payloads
    entirely rather than merely trim them.
  * Base64 costs 33% over the raw bytes, in the database, in every backup, and
    in every row that crosses the wire.
  * The database becomes a blob store, so it cannot be sized, cached, or served
    by a CDN like one.
  * It is why the Content-Security-Policy has to allow `connect-src data:`.

This module externalises those blobs behind a small interface, so the payload
carries a URL instead of a megabyte. Backends:

  inline  DEFAULT. Exactly v131 — the data URL stays in the payload and nothing
          is written anywhere. Chosen as the default deliberately: this is a
          storage change to a system holding real posts, and it must be opted
          into, not arrive by upgrade.
  local   Content-addressed files on disk, served by the blueprint. Right for a
          single-host deployment and for proving the path end to end.
  database  SONGS IN A TABLE OF THEIR OWN, in the database that is there
          (DatabaseStore): for a host with no folder that stays and no bucket to
          pay for. Each song once, put away in the same transaction as its
          drawing and gone with the last one it is in. What the Skribl site runs.
  s3      An S3-compatible bucket (S3Store, at the foot of this file). Objects
          are served through the app's own /media/<key>, NOT as bucket URLs, so
          the visibility check on that route still applies — see the note above
          the class. A deployment that already runs boto3 can still subclass
          MediaStore and pass its own store in; that hook has not moved.

Keys are the SHA-256 of the CONTENT, so identical media is stored once no matter
how many posts carry it — the same photo reposted by fifty people costs one
file — and a stored object's bytes never change, because a different byte is a
different key. Who may read them can change, so /media/<key> is cached briefly
or not at all (routes.py, PUBLIC_MEDIA_MAX_AGE).
"""
import base64
import contextlib
import datetime
import email.utils
import functools
import hashlib
import hmac
import os
import re
import threading
import time
import urllib.error
import urllib.request
import uuid
import weakref
import xml.etree.ElementTree as ET
from urllib.parse import quote, urlsplit

_DATA_URL_RE = re.compile(r"^data:([-\w.+]+/[-\w.+]+)?;base64,", re.IGNORECASE)

# Extension is cosmetic — content type is served from a sidecar, never sniffed
# from the name — but it makes the storage directory legible to a human.
_EXT = {
    "audio/wav": ".wav", "audio/x-wav": ".wav", "audio/wave": ".wav",
    "audio/vnd.wave": ".wav",
    "audio/mpeg": ".mp3", "audio/mp3": ".mp3", "audio/ogg": ".ogg",
    "audio/opus": ".opus",
    "audio/webm": ".weba",
    "audio/mp4": ".m4a", "audio/m4a": ".m4a", "audio/x-m4a": ".m4a",
    "audio/aac": ".aac",
    "audio/flac": ".flac", "audio/x-flac": ".flac",
    "image/png": ".png",
    "image/jpeg": ".jpg", "image/jpg": ".jpg",
    "image/webp": ".webp",
    "image/gif": ".gif",
    # PARITY WITH VALIDATION, pinned by verify_mimeparity.py. Every subtype in
    # validation's ALLOWED_* sets must map here: an accepted type absent from
    # this table fell through to ".bin" and was served back as
    # application/octet-stream — bytes the validator had proved were FLAC
    # arriving at the player as a type <audio> refuses to probe. Seven accepted
    # spellings (flac, x-flac, opus, m4a, x-m4a, vnd.wave, image/jpg) sat in
    # that gap. (Outside review, P1.)
}


#: The canonical type for each stored extension. Several MIME spellings map to
#: one extension (audio/wav, audio/x-wav and audio/wave are all .wav), so this
#: is deliberately not the inverse of _EXT: it names the ONE type each
#: extension is served as. Aliases therefore normalise, and the same bytes are
#: served identically whichever spelling the uploader happened to send.
_TYPE_FOR_EXT = {
    ".wav": "audio/wav", ".mp3": "audio/mpeg", ".ogg": "audio/ogg",
    ".opus": "audio/opus", ".flac": "audio/flac",
    ".weba": "audio/webm", ".m4a": "audio/mp4", ".aac": "audio/aac",
    ".png": "image/png", ".jpg": "image/jpeg", ".webp": "image/webp",
    ".gif": "image/gif",
}


def said_type(data_url):
    """What kind a data URL says it is ("audio/wav"), read EXACTLY as validation
    reads it: stripped, and the MIME lowercased (F4, put_data_url)."""
    header = data_url.strip().partition(",")[0]
    return (header[5:].split(";")[0] or "application/octet-stream").strip().lower()


_MEDIA_LABEL_RE = re.compile(
    r"^(?:frames\[(?P<frame>\d+)\]\.)?(?:(?P<slot>photo|music)\.data"
    r"|(?P<snap>baseSnapshot|thumbnailSmall|thumbnail))$")


def is_data_url(value):
    # .strip(): validation strips before validating, so a whitespace-padded
    # data URL is ACCEPTED there — and used to be missed HERE, leaving the
    # validated media inline in payload_json with no association row on an
    # externalizing deployment (v200 follow-up review, F4 / v199 F12). The two
    # parsers must accept the same strings or the "externalizing store removes
    # validated media from the DB" invariant quietly fails per-item.
    return isinstance(value, str) and bool(_DATA_URL_RE.match(value.strip()))


class MediaStore:
    """Interface. `externalise` is shared; backends implement two methods."""

    #: Set False by backends that leave the payload untouched.
    externalises = True
    #: Set True by one whose bytes are kept in the host's own transaction
    #: (DatabaseStore): they are there exactly when the post is, so there is
    #: nothing to reserve and nothing for a sweep to find.
    rides = False

    def takes(self, content_type):
        """Whether it keeps this kind ("audio/wav"). One it doesn't stays where
        it is, in its drawing."""
        return True

    def let_go(self, keys):
        """A post that held `keys` has let them go, in this transaction. Nothing to
        do where a sweep collects what nobody holds."""

    def put_bytes(self, raw, content_type, key):        # pragma: no cover
        raise NotImplementedError

    def url_for_key(self, key):                          # pragma: no cover
        raise NotImplementedError

    def iter_keys(self):                                 # pragma: no cover
        """Every key this backend holds. Needed to find orphans.

        Not implemented here on purpose: an object store answers it with a
        paginated LIST, and pretending a generic implementation exists would
        invite one that loads a bucket into memory.
        """
        raise NotImplementedError

    def delete_key(self, key):                           # pragma: no cover
        raise NotImplementedError

    def key_for(self, raw, content_type):
        return hashlib.sha256(raw).hexdigest() + _EXT.get(content_type, ".bin")

    def put_data_url(self, data_url):
        """Store the blob a data URL carries; return (url, key).

        Returns the KEY as well as the URL. It used to return only the URL, and
        externalise_payload() recovered the key with url.rsplit("/", 1)[-1] —
        which works for "/media/<key>.wav" and breaks for anything real. An S3
        presigned URL is "https://bucket/path/<key>.wav?X-Amz-Signature=...",
        so the recovered "key" carried the entire query string: a 149-character
        association for a 68-character object, too long for String(80) on
        PostgreSQL, and not equal to the key it is supposed to authorise.

        An authorisation identifier must never be derived from its presentation
        URL. The store knows the key; it returns it.

        The data URL has ALREADY been validated by validation.py — decoded,
        signature-checked, size-capped — before it reaches here. This does not
        re-validate, and must never be called on unvalidated input.
        """
        # Normalize EXACTLY as validation does — strip, lowercase the MIME —
        # before the _EXT lookup (F4). Validation accepts `  data:Audio/WAV `
        # as audio/wav; looking up the raw "Audio/WAV" here missed the table
        # and served the validated bytes back as .bin/octet-stream, undoing
        # the MIME-parity fix one request at a time. The mapping key stays the
        # ORIGINAL string (externalise replaces by equality on it).
        content_type = said_type(data_url)
        raw = base64.b64decode(data_url.strip().partition(",")[2], validate=False)
        key = self.key_for(raw, content_type)
        self.put_bytes(raw, content_type, key)
        return self.url_for_key(key), key

    def name_of(self, data_url):
        """The key put_data_url would give it, with nothing put anywhere."""
        return self.key_for(base64.b64decode(data_url.strip().partition(",")[2], validate=False), said_type(data_url))


class InlineStore(MediaStore):
    """v131: leave the data URL exactly where it is."""

    externalises = False

    def put_data_url(self, data_url):
        return data_url, None


class LocalDiskStore(MediaStore):
    """Content-addressed files under a directory, served by the blueprint.

    Content type is DERIVED from the key's extension (see _TYPE_FOR_EXT and
    the note in put_bytes) rather than stored beside the object. It used to
    be written to a `.type` sidecar rather than guessed from the
    extension when serving. Sniffing a stored file's type is how an uploaded
    image ends up served as text/html.
    """

    def __init__(self, root, url_builder):
        self.root = root
        self._url_builder = url_builder
        os.makedirs(self.root, exist_ok=True)

    def _paths(self, key):
        # Two-level fan-out: tens of thousands of files in one directory is slow
        # to list and unpleasant on some filesystems.
        sub = os.path.join(self.root, key[:2], key[2:4])
        return sub, os.path.join(sub, key), os.path.join(sub, key + ".type")

    def put_bytes(self, raw, content_type, key):
        sub, path, type_path = self._paths(key)
        if os.path.exists(path):
            # Content-addressed: the bytes are already identical, so there is
            # nothing to write — but the object's AGE is load-bearing, and
            # returning here used to leave it untouched.
            #
            # OUTSIDE REVIEW v223 #1, a data-loss race. sweep_orphans treats age
            # as the only thing separating "abandoned" from "not finished yet".
            # Reusing an object older than the grace period therefore handed the
            # sweeper a key that looks long dead while a post is actively
            # claiming it: the association row is still inside the caller's
            # uncommitted transaction, the sweeper's query cannot see it, and the
            # bytes are deleted a moment before the post commits. The post
            # succeeds and its media 404s forever.
            #
            # Touching it makes the reuse look exactly like a fresh write, which
            # is what it is as far as the grace period is concerned.
            #
            # v264, outside review H3: there is still an ordering the touch alone
            # does not close. Between the os.path.exists above and the os.utime
            # below, the sweeper can delete the object it listed as old. The
            # utime then raises FileNotFoundError, and the old code swallowed it
            # and returned as if the reuse succeeded — leaving the post pointing
            # at bytes that are gone. We HAVE the bytes (raw), so on that race we
            # fall through and rewrite them rather than return empty-handed.
            # This does not close the whole window (the sweeper can still delete
            # AFTER a successful utime; that residue is bounded by the grace
            # period and re-checked by stat_key on the sweeper side — see the
            # note there), but it removes the one sub-window a reuse can detect.
            try:
                os.utime(path, None)
                return
            except FileNotFoundError:
                pass          # deleted under us mid-reuse — rewrite below
            except OSError:
                return        # read-only or exotic fs; stat_key still re-checks
        os.makedirs(sub, exist_ok=True)
        # Write to a temp name and rename, so a crash mid-write cannot leave a
        # truncated file sitting at a key that claims to be complete.
        # Unique per writer. Every writer previously used the same "<key>.part",
        # so concurrent POSTs of the same object raced: one process renamed the
        # shared temp file out from under the others and they died in
        # os.replace() with FileNotFoundError. Measured at 17 failures in 20
        # simultaneous writes. Content addressing means the bytes are identical,
        # so the race was pure collateral damage — a 500 for a request that had
        # done nothing wrong.
        tmp = f"{path}.{os.getpid()}.{uuid.uuid4().hex}.part"
        try:
            with open(tmp, "wb") as fh:
                fh.write(raw)
            os.replace(tmp, path)
        except BaseException:
            # Best-effort unlink (v200 follow-up review, F9 / v199 F18):
            # iter_keys deliberately ignores .part files, so without this an
            # ordinary write/replace failure (disk full, permissions) left a
            # temp file that NOTHING would ever reclaim — invisible to the
            # sweep by design, growing with every failed request. A crash
            # between write and unlink can still strand one; that residue is a
            # maintenance concern (documented in INTEGRATION.md), not a
            # per-request leak.
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise
        # NO sidecar. The content type used to be written to `<key>.type` after
        # this rename, which made the object and its metadata two writes and
        # therefore not atomic together: a crash in between left the body
        # present without its type, permanently, because every later call
        # begins `if os.path.exists(path): return` and nothing ever repaired
        # it. read() then served application/octet-stream forever. Two writers
        # of identical bytes could also race over that second file.
        #
        # The type is now derived from the key's extension, which is not a
        # guess: key_for() builds the key from the VALIDATED content type, and
        # _KEY_RE rejects any key that is not a hex digest plus a known
        # extension before it can reach the filesystem. One file, one atomic
        # rename, nothing to repair.

    def url_for_key(self, key):
        return self._url_builder(key)

    def iter_keys(self):
        for sub, _dirs, files in os.walk(self.root):
            for name in files:
                if name.endswith(".part") or name.endswith(".type"):
                    continue        # a temp file mid-write, or an old sidecar
                # Yield only files sitting at THIS store's canonical sharded
                # path (root/ab/cd/abcd….ext). A file anywhere else under the
                # root — a co-tenant's tree, a stray README, a misplaced copy
                # — is not something this store wrote, and surfacing it by
                # basename made it look exactly like an orphan to
                # sweep_orphans. The sweep also refuses non-KEY_RE names
                # (see its NAMESPACE GUARD); this keeps the store's own
                # inventory honest rather than relying on that alone.
                full = os.path.join(sub, name)
                if full != self._paths(name)[1]:
                    continue
                yield name, os.path.getmtime(full)

    def stat_key(self, key):
        """Current mtime of one key, or None. The sweeper re-checks this
        immediately before deleting, so an object reused between being LISTED
        and being deleted is spared. Cheap: one stat."""
        try:
            return os.path.getmtime(self._paths(key)[1])
        except OSError:
            return None

    def delete_key(self, key):
        # The sweep counts a key as REMOVED unless delete_key raises (see
        # sweep_orphans' "removed now means removed"). Swallowing every OSError
        # here defeated that: a permission-denied or read-only-fs delete left
        # the body on disk while the sweep reported it reclaimed. (Outside
        # review of v263, M5.) So only 'already gone' is swallowed for the body,
        # which is a legitimate success; any other error propagates and the
        # sweep records it as a failure rather than a removal. The .type sidecar
        # is legacy and best-effort — its absence or refusal is never an error.
        _, path, type_path = self._paths(key)
        try:
            os.remove(path)
        except FileNotFoundError:
            pass                          # already gone — a real removal
        try:
            os.remove(type_path)
        except OSError:
            pass                          # legacy sidecar; never load-bearing

    def read(self, key):
        """-> (bytes, content_type), or None. Key is validated by the caller."""
        _, path, _type_path = self._paths(key)
        if not os.path.isfile(path):
            return None
        # Derived, not read from a second file. Any `.type` sidecar left by an
        # older build is simply ignored — no migration, and no object can be
        # left half-described by a crash.
        ext = os.path.splitext(key)[1].lower()
        content_type = _TYPE_FOR_EXT.get(ext, "application/octet-stream")
        with open(path, "rb") as fh:
            return fh.read(), content_type


#: A stored key is exactly a hex digest plus an extension THIS MODULE CAN
#: WRITE. Anything else is rejected before it can reach the filesystem — this is
#: the path-traversal guard, and it is an allowlist rather than a "../"
#: blocklist on purpose.
#:
#: OUTSIDE REVIEW v223 #2. This was `[a-z0-9]{2,4}`, which is not "a known
#: extension" however firmly the comment said so: it admits .html, .txt, .json,
#: .exe and several hundred other strings Skribl cannot emit. That matters
#: because sweep_orphans uses this as its OWNERSHIP guard before deleting — see
#: its NAMESPACE GUARD note — so in a shared root, or under an S3 prefix shorter
#: than a co-tenant's, a hex-named object of theirs with any short extension was
#: ours to delete. The existing co-tenant test passed throughout because both
#: objects it plants are rejected for other reasons (a slash, a non-hex stem);
#: neither varies the one field that decides this.
#:
#: Derived from _TYPE_FOR_EXT so the two cannot drift: an extension Skribl can
#: write is servable, and nothing else is.
KEY_RE = re.compile(r"^[0-9a-f]{64}\.(?:%s)$"
                    % "|".join(re.escape(e[1:]) for e in sorted(_TYPE_FOR_EXT)))


def externalise_payload(payload, store, iter_media):
    """Replace every validated data URL in `payload` with a stored URL.

    Returns (payload, [stored_key, ...]). The payload is rebuilt rather than mutated in
    place, because it is a SQLAlchemy-tracked JSON column on the way in and
    mutating a nested dict there is how a stray flush writes something nobody
    asked for.
    """
    if not store.externalises:
        return payload, []

    mapping = {}
    keys = set()
    wanted = list(dict.fromkeys(value for value, _kind, _cap, _label in iter_media(payload) if is_data_url(value) and store.takes(said_type(value))))
    # IN THE ORDER OF THEIR NAMES where each is a row of this database, taken
    # until the post is there (`rides`): two people posting the same two songs,
    # one the other way round, would each have one and wait for the other's.
    if getattr(store, "rides", False) and len(wanted) > 1:
        wanted.sort(key=store.name_of)
    for value in wanted:
            url, key = store.put_data_url(value)
            mapping[value] = url
            if key:
                # A SET, not a list. Deduplication was by the ORIGINAL DATA-URL
                # STRING, so two spellings of identical bytes — audio/wav and
                # audio/x-wav are both accepted by validation — produced two
                # entries mapping to ONE content key. The caller then inserted
                # that key twice against a unique index, the IntegrityError was
                # mistaken for a public_id collision, and the request retried
                # five times before failing with "Could not allocate a unique
                # id" — a misleading 503 for a post whose id was never the
                # problem.
                keys.add(key)
    if not mapping:
        return payload, []

    # Rewrite ONLY the paths the media walker classified as media (v201
    # review, F5). The old walk replaced ANY string equal to a mapped data URL
    # anywhere in the document — but the API deliberately preserves unknown
    # keys for forward compatibility, so an extension field that happened to
    # hold the same string as photo.data was silently rewritten across the
    # validation/storage abstraction boundary: validation decides what is
    # media, storage must not overrule it by value coincidence. The walker's
    # labels have a fixed grammar (root or frames[i], then photo.data /
    # music.data / baseSnapshot), pinned by _MEDIA_LABEL_RE so a new media
    # slot added to _iter_media_items without a matching setter fails loudly
    # here instead of silently staying inline.
    # REBUILT, NEVER THE TRACKED ORIGINAL, AND ONLY WHERE IT CHANGES (the cold
    # read, Jan 1). All of it was copied, every point: two hundred thousand of
    # them took a post from 229 MB of a small server's 512 to 352, for a song.
    # The drawing and its list of pages are new, and each page and each slot
    # that has media in it; the lines are the very lists that were handed in.
    todo = [(value, label) for value, _kind, _cap, label in iter_media(payload) if isinstance(value, str) and value in mapping]
    payload, fresh = dict(payload), set()
    for value, label in todo:
        pm = _MEDIA_LABEL_RE.match(label)
        if pm is None:
            raise RuntimeError(
                f"externalise_payload has no setter for media label {label!r}"
                " — teach _MEDIA_LABEL_RE about the new slot.")
        container, page = payload, pm.group("frame")
        if page is not None:
            page = int(page)
            if "frames" not in fresh:
                fresh.add("frames")
                payload["frames"] = list(payload["frames"])
            if page not in fresh:
                fresh.add(page)
                payload["frames"][page] = dict(payload["frames"][page])
            container = payload["frames"][page]
        if pm.group("snap"):
            container[pm.group("snap")] = mapping[value]
            continue
        slot = pm.group("slot")
        if (page, slot) not in fresh:
            fresh.add((page, slot))
            container[slot] = dict(container[slot])
        container[slot]["data"] = mapping[value]

    # Return the KEYS the store reported — never parsed back out of a URL.
    return payload, sorted(keys)



# Module level, not inside the function: models does not import storage, so
# there is no cycle, and verify_seam.py's name resolution cannot see imports
# hidden inside a function body — which is exactly what it is there to catch.
from .models import SkriblPost, SkriblPostMedia, SkriblPendingMedia, SkriblSong, session as _session  # noqa: E402
from .mediameta import STRIPPED, strip_payload  # noqa: E402
from .validation import _iter_media_items  # noqa: E402
import sqlalchemy as _sa  # noqa: E402
from flask import current_app as _current_app, has_app_context as _has_app  # noqa: E402
from sqlalchemy.dialects import postgresql as _postgresql, sqlite as _sqlite  # noqa: E402
from sqlalchemy.orm import scoped_session as _scoped_session  # noqa: E402


_songs_ready = weakref.WeakKeyDictionary()


def songs_ready():
    """Whether the songs' table is there (the revision after v331's c3e7b1a94d52),
    cached per engine. Where it is not, every song stays in its drawing, as before."""
    engine = _session().get_bind()
    engine = getattr(engine, "engine", engine)
    try:
        hit = _songs_ready.get(engine)
        if hit is None:
            hit = _sa.inspect(_session().connection()).has_table(SkriblSong.__tablename__)      # (by the connection this has: a second is one a host may not have to give)
            if hit:
                _songs_ready[engine] = hit
    except Exception:    # noqa: BLE001 -- a database that can't say is one that has not
        return False
    return bool(hit)


class DatabaseStore(MediaStore):
    """SONGS IN A TABLE OF THEIR OWN, EACH OF THEM ONCE (skribl_songs; the
    owner's "Yes", Jan 1; FUTURE.md 6bq): for a host whose server has no folder
    that stays, and that would rather not pay for a bucket.

    IT IS THE SAME DATABASE, AND THAT IS WHAT IS DIFFERENT. The other two stores
    are written to before a post's transaction ends and are not part of it, which
    is why a post reserves what it is about to name (claim_media) and why a sweep
    has to find what no post holds. Here the song is put away in the transaction
    its drawing is (`rides`): both are there or neither is. And a song nobody
    holds any longer goes as soon as the transaction that let it go is in (let_go),
    so a host with no sweep keeps none, and what somebody takes back is taken back.

    `takes`   the kinds it keeps: sound, unless it is told otherwise. A photo
              stays in its drawing. () IS A SITE THAT READS AND PUTS NOTHING IN: what
              is there is served, carried along by an edit and let go, and a new song
              stays in its drawing. Run that first, for a while: then going back to
              it from the one that keeps them loses nobody's song."""

    rides = True
    #: How much of a song is asked of the database at once (read).
    PIECE = 1 << 19

    def __init__(self, url_builder, takes=("audio/",)):
        self._url_builder = url_builder
        self._kinds = tuple(takes)

    def takes(self, content_type):
        # (A kind it could not read back by its name, from before they were
        # checked, stays in its drawing: put here it was heard once, and never again.)
        return content_type.startswith(self._kinds) and content_type in _EXT and songs_ready()

    def put_bytes(self, raw, content_type, key):
        """One that is there already is only said to be wanted again, its bytes
        not sent a second time. Either way its row is this transaction's until it
        ends, which is how collect knows that somebody wants it."""
        s, now = _session(), datetime.datetime.now(datetime.timezone.utc)
        if s.execute(_sa.update(SkriblSong).where(SkriblSong.key == key).values(kept_at=now)
                     .execution_options(synchronize_session=False)).rowcount:
            return
        make = {"postgresql": _postgresql, "sqlite": _sqlite}[s.get_bind().dialect.name].insert(SkriblSong)
        s.execute(make.values(key=key, data=raw, size=len(raw), kept_at=now)
                  .on_conflict_do_update(index_elements=[SkriblSong.key], set_={"kept_at": now}))

    def url_for_key(self, key):
        return self._url_builder(key)

    def read(self, key):
        """-> (bytes, content_type), or None. Key is validated by the caller.

        HALF A MEGABYTE AT A TIME (PIECE). Asked for whole, PostgreSQL has a song of
        three megabytes in its hands five times over, 15 MB, and may go on holding that on
        every connection a site has (the seventh cold read, Jan 2: 72 MB more, on a server
        of 256); in pieces, two and a half. What a name stands for never changes, so they
        belong together; and where it goes between two of them, it is gone."""
        if not songs_ready():
            return None
        s, it, parts = _session(), SkriblSong.key == key, []
        size = s.execute(_sa.select(SkriblSong.size).where(it)).scalar_one_or_none()
        if size is None:
            return None
        for at in range(1, size + 1, self.PIECE):
            part = s.execute(_sa.select(_sa.func.substr(SkriblSong.data, at, self.PIECE, type_=_sa.LargeBinary)).where(it)).scalar_one_or_none()
            if part is None:
                return None
            parts.append(bytes(part))
        return b"".join(parts), _TYPE_FOR_EXT.get(os.path.splitext(key)[1].lower(), "application/octet-stream")

    def let_go(self, keys):
        """A post that held `keys` has let them go, in the host's transaction. Each that no
        post holds any longer goes AS SOON AS THAT IS IN (collect), in a moment of its own:
        nothing of it where the host goes back on it after all.

        NOT IN THE TRANSACTION ITSELF, which has a post's row and a drawing's in hand.
        Asked there, two people taking back the last two drawings with one song each saw
        the other's, and it stayed; made to wait for each other there, over two songs the
        one and the other way round, one of them was refused (the cold reads, Jan 1)."""
        s, keys = _session(), {k for k in keys or () if k}
        if not keys or not songs_ready():
            return
        s = s.registry() if isinstance(s, _scoped_session) else s      # (the session itself: what is said on it is said of its own transactions)
        if "skribl_let_go" not in s.info:
            _sa.event.listen(s, "after_commit", self._it_is_in)
            _sa.event.listen(s, "after_transaction_end", self._let_go_is_in)
        s.info.setdefault("skribl_let_go", set()).update(keys)

    def _it_is_in(self, s):
        if not s.in_nested_transaction():      # (a savepoint's is not yet the whole)
            s.info["skribl_gone"], s.info["skribl_let_go"] = s.info["skribl_let_go"], set()

    def _let_go_is_in(self, s, _ended):
        """ONCE THAT TRANSACTION HAS GIVEN ITS CONNECTION BACK, and not as it is committed: a
        moment of its own wants one of its own, and where a host has no more of them than it
        has threads, eight people each waited half a minute for another's (the cold read)."""
        keys = s.info.pop("skribl_gone", None)
        if not keys:
            return
        engine = s.get_bind()
        try:
            with getattr(engine, "engine", engine).begin() as its_own:
                self.collect(its_own, keys)
        except _sa.exc.SQLAlchemyError:      # (what was asked for is done, and is answered so: these go with the next)
            if _has_app():
                _current_app.logger.warning("skribl: %d song(s) nobody holds could not be let go; the next will take them", len(keys))

    def collect(self, on, keys=(), stale=3600, dry_run=False):
        """The songs that no post holds are gone, and their names: each of `keys`, and any
        that nobody has put away again for `stale` seconds, which is one whose own moment
        never came (the server stopped just then, or its post came to nothing). `on`: what
        to ask, a connection or a session whose transaction is this one's alone.

        ITS ROW IS TAKEN FIRST, AND THE QUESTION ASKED AGAIN SECOND, in a statement of its
        own: asked once, PostgreSQL would answer from before a post somebody else has just
        made, and delete the song under it. AND NOBODY IS WAITED FOR (SKIP LOCKED): a song
        whose row somebody has is one they are posting in this very moment."""
        unheld = ~_sa.exists().where(SkriblPostMedia.media_key == SkriblSong.key)
        old = SkriblSong.kept_at < datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=max(0, stale))
        q = _sa.select(SkriblSong.key).where(_sa.or_(SkriblSong.key.in_(sorted(keys)), old), unheld).order_by(SkriblSong.key)
        if dry_run:
            return on.execute(q).scalars().all()
        there = on.execute(q.with_for_update(skip_locked=True)).scalars().all()
        return sorted(on.execute(_sa.delete(SkriblSong).where(SkriblSong.key.in_(there), unheld).returning(SkriblSong.key)
                                 .execution_options(synchronize_session=False)).scalars().all()) if there else []

    def iter_keys(self):
        for key, at in _session().execute(_sa.select(SkriblSong.key, SkriblSong.kept_at)) if songs_ready() else ():
            yield key, _when(at)

    def stat_key(self, key):
        at = _session().execute(_sa.select(SkriblSong.kept_at).where(SkriblSong.key == key)).scalar_one_or_none() if songs_ready() else None
        return None if at is None else _when(at)

    def delete_key(self, key):
        if songs_ready():
            _session().execute(_sa.delete(SkriblSong).where(SkriblSong.key == key).execution_options(synchronize_session=False))


def installed_store():
    """The media store of the Skribl blueprint this app has registered, or None.

    Found by ATTRIBUTE, not by the name "skribl", because a host may register
    the blueprint under another name (`skribl/sweep.py` learned that already)."""
    app = _current_app._get_current_object()
    bp = app.blueprints.get("skribl") or next((b for b in app.blueprints.values() if hasattr(b, "skribl_media_store")), None)
    return getattr(bp, "skribl_media_store", None)


def drop_media(post_id):
    """What a post holds of its media, let go: the rows that say so, and, where a
    store keeps its bytes in this database, each song no other post has.

    THE ROWS ARE DELETED HERE AND NOT LEFT TO THE CASCADE: deletion.py _drop_row
    says why."""
    s = _session()
    store = installed_store() if _has_app() else None
    keys = (s.execute(_sa.select(SkriblPostMedia.media_key).where(SkriblPostMedia.post_id == post_id)).scalars().all()
            if getattr(store, "rides", False) else ())
    s.query(SkriblPostMedia).filter(SkriblPostMedia.post_id == post_id).delete(synchronize_session=False)
    if keys:
        store.let_go(keys)


def put_away(post):
    """A DRAWING FROM BEFORE SONGS WERE KEPT ONCE has its song moved where songs
    are (DatabaseStore): whether it was, just now. By put_songs_away, and nobody else.

    NOT BY WHOEVER PLAYS IT, which it was until the sixth cold read (Jan 2): a play has
    the drawing in hand already, and then had it twice, so two people at two long
    ones in the same moment stopped a small server; and with nobody near a button
    they wrote on a small disk until it was full. A play only plays.

    ITS ROW IS TAKEN AS IT IS READ, AND IT IS READ ONCE, BEFORE ANYTHING IS WRITTEN:
    somebody may be changing it in this very moment, or taking it back, and what was
    read before would be written over what they did; and two may be at this at once:
    the second finds it done. In a savepoint of its own, so that whatever goes wrong
    the drawing is where it was, and plays as it does: it is asked again next time.

    AND IT WAITS FOR NOBODY, or for a twentieth of a second: it is nobody's errand
    but ours, and whoever has the drawing or the song in hand is doing something of
    their own. So it is never one of two that each wait for the other (the cold
    read, Jan 1: somebody's save refused because of it). Its row is taken as a
    change's is, which a play being counted does not wait for.

    WHAT IS WRONG WITH ONE IS ITS OWN AFFAIR: a sound that can't be read, from
    before sounds were checked, stays in its drawing, to the letter."""
    store = installed_store() if _has_app() else None
    if not getattr(store, "rides", False) or not store.takes("audio/wav"):
        return False
    s = _session()
    try:
        with _waiting_for_nobody(s):
            s.refresh(post, ["payload_json"], with_for_update={"key_share": True})
            songs = _songs_inside(post.payload_json, store)
            if not songs:
                return False
            for v in songs:
                base64.b64decode(v.strip().partition(",")[2], validate=True)      # (what is no letter of it is an error here, where the store would leave it out: URL-safe ones were another song after it)
            had = set(s.execute(_sa.select(SkriblPostMedia.media_key).where(SkriblPostMedia.post_id == post.id)).scalars())
            # (As a post's is: one from before its recording's own details were taken
            # out is handed out without them, and its song would have been there with.)
            whole = post.payload_json if post.payload_json.get(STRIPPED) else dict(strip_payload(post.payload_json), **{STRIPPED: True})
            stored, keys = externalise_payload(whole, store, _iter_media_items)
            post.payload_json = stored
            s.add_all([SkriblPostMedia(post_id=post.id, media_key=k) for k in keys if k not in had])
            s.flush()
        return True
    except (_sa.exc.DBAPIError, _sa.exc.InvalidRequestError, ValueError, TypeError, KeyError):      # (the second: the drawing was taken back meanwhile, and there is no row to read)
        return False


@contextlib.contextmanager
def _waiting_for_nobody(s):
    """A savepoint of its own, in which a row somebody else has is waited for a twentieth of a second and no longer (PostgreSQL;
    SQLite has one writer, and its own patience). What the rest of the request would have waited is as it was."""
    patient = s.execute(_sa.text("SELECT current_setting('lock_timeout')")).scalar() if s.get_bind().dialect.name == "postgresql" else None
    try:
        with s.begin_nested():
            if patient is not None:
                s.execute(_sa.text("SELECT set_config('lock_timeout', '50ms', true)"))
            yield
    finally:
        if patient is not None and s.is_active:
            s.execute(_sa.text("SELECT set_config('lock_timeout', :was, true)"), {"was": patient})


def learned(post, values):
    """WHAT AN OLDER DRAWING DOES NOT SAY OF ITSELF YET ({column: value}: the
    colors it is drawn in, whether it is on a photo), written as it is played, once,
    now that the answer is made: whether it was.

    BY THE DATABASE, AND IN A SAVEPOINT OF ITS OWN. It had been set on the row that was
    read, and saved with the rest of the request: and where its maker took the drawing
    back in that very moment there was no such row any more, which to an ORM is an
    error, and whoever had pressed Play was told that something had gone wrong (the
    cold read, Jan 1: one Play in five, of those made in the same moment). Of a row
    that has gone nothing is written, and that is no error; and it waits for nobody."""
    s = _session()
    try:
        with _waiting_for_nobody(s):
            return bool(s.execute(_sa.update(SkriblPost).where(SkriblPost.id == post.id).values(**values).execution_options(synchronize_session=False)).rowcount)
    except _sa.exc.SQLAlchemyError:
        return False


def _songs_inside(payload, store):
    return [v for v, _k, _c, _l in _iter_media_items(payload) if is_data_url(v) and store.takes(said_type(v))] if isinstance(payload, dict) else []


def _with_one_inside():
    """The drawings that have their song in them, as the database can say it without opening one."""
    return (_sa.select(SkriblPost.id).where(SkriblPost.has_audio.is_(True),
                                            ~_sa.exists().where(SkriblPostMedia.post_id == SkriblPost.id, SkriblPostMedia.media_key == SkriblSong.key)))


def songs_inside():
    """A HOST'S SEAM: how many drawings still have their song inside them, from
    before songs were kept once (DatabaseStore); 0 where a store keeps none."""
    store = installed_store()
    if not getattr(store, "rides", False) or not store.takes("audio/wav"):
        return 0
    return _session().execute(_sa.select(_sa.func.count()).select_from(_with_one_inside().subquery())).scalar() or 0


#: How much PostgreSQL may have written in its own log since it last put everything away before whoever moves songs, or gives their room back, rests a while (wants_rest).
LOG = 160_000_000


def log_standing():
    """How much of its own log PostgreSQL has still to put away: all it has written since it last put everything where it goes (a checkpoint). It keeps
    every bit of that on its disk until the next one is done: five to ten minutes, as it comes, or half a gigabyte. (What its log takes there can be more:
    files it keeps to write in again.) 0 on SQLite, and where it may not be asked (anybody may, unless a database has been told otherwise: then
    nothing rests)."""
    s = _session()
    if s.get_bind().dialect.name != "postgresql":
        return 0
    try:
        with s.begin_nested():
            return int(s.execute(_sa.text("SELECT pg_current_wal_lsn() - redo_lsn FROM pg_control_checkpoint()")).scalar() or 0)
    except _sa.exc.DBAPIError:
        return 0


def wants_rest(most=None):
    """WHETHER TO STOP A WHILE, SO AS NOT TO FILL A SMALL DISK (Jan 2, made to happen). What is moved in PostgreSQL goes into its log
    first, on the same disk, and so does every page it is taken from: some two and a half times what moves. All of it at once, on a site like
    Blooby's with every song its own and a disk of one gigabyte: "No space left on device", and the database stopped. So it is done a piece at a
    time, and PostgreSQL is left to let go of what it wrote before there is more. `most`: LOG, where nothing is said; no end to it, and nothing is asked."""
    most = LOG if most is None else most
    return most != float("inf") and log_standing() > most


_ONE = threading.Lock()


def in_turns(go):
    """ONE GO AT A TIME, whoever asked: with the button pressed in two tabs they take
    turns, and the database has never two long drawings in hand for it (in one
    process, which is what a small site has). Nothing of the caller's own is open as it
    waits: that may be the only connection there is."""
    @functools.wraps(go)
    def turn(*a, commit=None, **k):
        if commit is not None:
            commit()
        with _ONE:
            return go(*a, commit=commit, **k)
    return turn


def closes(s):
    """THE CONNECTION A DRAWING IS MOVED ON IS CLOSED WITH ITS TRANSACTION, and the next has
    one of its own (PostgreSQL). What the database took for a drawing it keeps for as
    long as that connection is open. A site leaves its own open, some five: from 22 MB
    they went to 119 as all the room was given back, and a small server (256 MB) was
    stopped, twelve times in twelve, with people on the site (the seventh cold read, Jan 2)."""
    if s.get_bind().dialect.name == "postgresql":
        s.connection().detach()


@in_turns
def put_songs_away(after=0, seconds=2.0, commit=None, log=None):
    """A HOST'S SEAM: the songs of older drawings moved where songs are kept,
    oldest drawing first from the one after `after`, one at the least and for about
    so long: {"moved": how many, "after": where to go on from, "left": how many there still
    are, "more": whether there is anything after that, "rests": below}. A page for whoever
    runs a site asks it again until there is no more.

    EACH IS BY ITSELF, AND KEPT BEFORE THE NEXT: `commit`, your session's own, is
    called after every one. Held until the last, two seconds of them had everybody
    who was posting one of those songs waiting. Without it one is moved, and that is
    all. One that can't be moved (put_away: it is in somebody's hands this moment, or
    its sound can't be read) stays as it is, plays as it did, and is in `left`.

    "rests": IT HAS STOPPED FOR THE DISK'S SAKE, with `log` bytes of the database's own
    log still to put away (wants_rest): none may have been moved this time. Ask again from
    `after` in a little while, and again, until it goes on: five to ten minutes, as PostgreSQL comes."""
    began, moved, more, rests = time.monotonic(), 0, False, False
    store = installed_store()
    if not getattr(store, "rides", False) or not store.takes("audio/wav"):
        return {"moved": 0, "after": after, "left": 0, "more": False, "rests": False}
    s = _session()
    for n, i in enumerate(s.execute(_with_one_inside().where(SkriblPost.id > after).order_by(SkriblPost.id)).scalars().all()):
        rests = wants_rest(log)
        if rests or n and (commit is None or time.monotonic() - began > seconds):
            more = True
            break
        if commit is not None:
            closes(s)
        post = s.get(SkriblPost, i, options=[_sa.orm.defer(SkriblPost.payload_json)])      # (read once, as its row is taken: of a long one, twice would be twice its room)
        moved += bool(post is not None and put_away(post))
        if commit is not None:
            commit()
        after = i
    return {"moved": moved, "after": after, "left": songs_inside(), "more": more, "rests": rests}


def _when(at):
    """A kept_at as a store's own clock says a time (SQLite hands it back with no zone)."""
    return (at if at.tzinfo else at.replace(tzinfo=datetime.timezone.utc)).timestamp()


class MediaClaimError(RuntimeError):
    """A media reservation was attempted and did not land.

    Distinct from "no reservation was needed": claim_media() returns 0 for the
    designed no-ops and raises this for everything else, so a caller can tell
    the two apart. It could not, before EXT-P0-1.
    """


# PER ENGINE, NOT PER PROCESS (EXT-P0-3). This was one module-global bool, set
# by whichever engine asked first and then returned to every other engine in
# the process — while the function took an `engine` argument and ignored it.
# Both directions are wrong and both are reachable: an unmigrated database
# answering first pins False, so a migrated one silently stops writing claims
# and loses the sweep-race guard entirely; a migrated one answering first pins
# True, so an unmigrated one attempts the insert this cache exists to prevent.
# A host serving two databases from one process (and the harness itself builds
# several engines in one interpreter) gets whichever it happened to ask with
# first. Keyed weakly so a disposed engine does not pin its entry.
_pending_media_ready = weakref.WeakKeyDictionary()


def pending_media_ready(engine):
    """Whether the skribl_pending_media table exists, cached PER ENGINE.

    The claim path (v266) writes and deletes rows in this table. On a database
    where the v203 migration has NOT been applied it does not exist, and on
    PostgreSQL a single missing-table error ABORTS THE WHOLE TRANSACTION until
    rollback — so an unguarded claim DELETE inside a post's transaction 500s the
    post at the next statement (observed in production). Gate every claim
    operation on this so it no-ops cleanly instead. Re-checked only on restart,
    which every deploy performs; a database that gains the table mid-process
    picks it up on the next deploy.
    """
    if engine is None:
        return False
    try:
        hit = _pending_media_ready.get(engine)
    except TypeError:                                    # unhashable/no weakref
        hit = None
    if hit is None:
        try:
            hit = _sa.inspect(engine).has_table("skribl_pending_media")
        except Exception:
            hit = False
        try:
            _pending_media_ready[engine] = hit
        except TypeError:
            pass
    return bool(hit)


def claim_media(engine, keys, ttl_seconds):
    """Write a short-TTL COMMITTED reservation for each key, closing the sweep
    race (H3). The claim must be visible to the orphan sweeper BEFORE the post's
    association commits — and the association commits in the HOST's transaction,
    which this must not touch — so the write goes on a FRESH connection that
    commits on its own, independent of the caller's transaction.

    Best-effort by design. On PostgreSQL (the concurrent-sweeper case this
    guards) a separate connection writes immediately under MVCC. On SQLite the
    host may hold the single writer; a bounded busy-timeout lets a brief hold
    clear, and past that this gives up rather than stalling the request — a
    single-file SQLite deployment is single-process and not running a sweeper
    against itself, and there the v264 age re-check still narrows the window.
    Returns the number of claims written (0 on give-up).

    A claim is never updated or deleted here: duplicates are harmless (the
    sweeper only asks 'is there an unexpired claim?') and expiry prunes them, so
    the write path stays a plain insert with no read-modify-write.

    RAISES MediaClaimError WHEN IT TRIED AND FAILED (EXT-P0-1), and this is the
    whole point of the function's contract. It used to end `except Exception:
    return 0`, which made "there was nothing to reserve" and "the reservation
    did not happen" the same answer — so creation.py's `try/except` around this
    call, written under a comment insisting THIS FAILS THE POST RATHER THAN
    DEGRADING, could never fire, and its return value was discarded. v278's
    audit removed an `except Exception: pass` from the caller; the swallow had
    simply moved one function down, and the defect it was meant to end was
    still live. Returning 0 now means only the DESIGNED no-ops below.

    The SQLite busy give-up raises too, rather than being tolerated silently.
    Docstring policy does not get to differ from the caller's: a post published
    against deleted media is permanent user-visible damage, an unreferenced
    object is collected by the next sweep, and the caller's 503 asks for a
    retry that is expected to succeed.
    """
    keys = [k for k in dict.fromkeys(keys or []) if k]
    # THE DESIGNED NO-OPS, and the only paths that may return 0. Nothing to
    # reserve, nowhere to reserve it, or a schema on which no sweeper consults
    # claims at all (the v203 migration is absent, so the v264 age re-check is
    # the only guard there ever was and this call cannot change that).
    if not keys or engine is None or not pending_media_ready(engine):
        return 0
    exp = (datetime.datetime.now(datetime.timezone.utc)
           + datetime.timedelta(seconds=max(1, int(ttl_seconds))))
    try:
        with engine.connect() as conn:
            if conn.dialect.name == "sqlite":
                try:
                    conn.exec_driver_sql("PRAGMA busy_timeout=2000")
                except Exception:
                    pass
            conn.execute(_sa.insert(SkriblPendingMedia.__table__),
                         [{"media_key": k, "expires_at": exp} for k in keys])
            conn.commit()
    except Exception as exc:
        raise MediaClaimError(
            f"could not reserve {len(keys)} media key(s): {exc}") from exc
    return len(keys)


def backfill_media(store, session, iter_media, batch=100, after_id=0,
                   limit=None, dry_run=True):
    """Move media out of payloads that were written while the store was inline.

    Returns a dict: see the keys at the bottom of this function.

    WHY THIS EXISTS. Flipping the default only changes what NEW posts do.
    Everything already in the table keeps its base64 in `payload_json` forever,
    which is the row size the change was made to fix. A mixed table is correct
    and supported — `verify_storage.py` asserts inline posts keep working — but
    "supported" is not "reclaimed", and without this the saving applies only to
    posts nobody has made yet.

    WHY dry_run DEFAULTS TO TRUE, and what a dry run must NOT do. This rewrites
    rows holding real user media, so the caller says `dry_run=False`
    deliberately — the same rule `sweep_orphans` follows. Note that a dry run
    also must not call `put_data_url`: that writes bytes. It counts what WOULD
    move by walking the same media slots, so a rehearsal on a large table costs
    nothing but reads. A "dry run" that fills a disk is not one.

    IDEMPOTENT AND RESUMABLE, because it will be interrupted. It commits each
    post by itself (`batch` is how many it looks up at once) and reports the last
    id it finished, so a run that dies at post 40,000 resumes with `after_id=`
    instead of starting over.

    What makes resume safe is that THE PAYLOAD IS THE PROGRESS MARKER, and it
    moves in the same transaction as the association rows it justifies. One
    that dies rolls back both, so the post is found still inline next time and
    converted exactly once; one that committed leaves no data URL for
    `externalise_payload` to replace, so a second pass skips it. There is no
    separate bookkeeping to get out of step with the data.

    TWICE AT ONCE IS NO USE. Each takes a post's row as it reads it and finds what
    the other has done, so on PostgreSQL two come to the end together, having
    shared the work between them (the sixth cold read: 42 of 75 and 33); on a
    database with one writer, one of them is refused. Nothing is harmed. Run one.

    THE ORDERING HAZARD IS THE SAME ONE THE POST PATH HAS, and it is not fixed
    here. Objects are written to the store BEFORE the transaction recording
    their associations commits, so an interrupted batch can leave bytes nothing
    points at. That is exactly what `sweep_orphans` reconciles, and it is why
    that function has a grace period — do not run a sweep with a short
    `older_than_seconds` while a backfill is in flight, or it will delete media
    belonging to a batch that has not committed yet.

    DOES NOT TOUCH ANYTHING ELSE. No visibility, no timestamps, no ids. The only
    column written is `payload_json`, and the only rows added are associations.
    """
    if not store.externalises:
        # An inline store would report every post as convertible and convert
        # none of them, because externalise_payload returns the payload
        # untouched. Refuse rather than return a reassuring zero.
        raise ValueError(
            "backfill_media needs an externalising store; the configured one "
            f"({type(store).__name__}) leaves payloads alone. Set "
            "SKRIBL_MEDIA_BACKEND before running this.")

    scanned = converted = 0
    inline_bytes = 0
    keys_written = set()
    last_id = after_id

    while True:
        # `limit` caps posts SCANNED, exactly. It used to be checked only
        # after a whole batch committed, so limit=10 with batch=100 scanned —
        # and converted, and COMMITTED — up to 100 posts: a "careful first
        # run" flag that overshot by an order of magnitude on the run where
        # being careful mattered. The fetch itself now never asks for more
        # than the remaining allowance. (Outside review follow-up.)
        take = batch
        if limit is not None:
            take = min(batch, limit - scanned)
            if take <= 0:
                break
        ids = [i for (i,) in (session().query(SkriblPost.id)
                              .filter(SkriblPost.id > last_id)
                              .order_by(SkriblPost.id)
                              .limit(take).all())]
        if not ids:
            break

        for i in ids:
            scanned += 1
            last_id = i
            # ITS ROW IS TAKEN, AND READ THEN, ONE AT A TIME (the cold read,
            # Jan 1). A batch was read and then written, and what somebody had
            # saved of theirs in between was written over with what it was before.
            one = session().query(SkriblPost).filter(SkriblPost.id == i)
            post = (one if dry_run else one.populate_existing().with_for_update(key_share=True)).first()
            if post is None:
                continue
            payload = post.payload_json or {}

            pending = [v for v, _k, _c, _l in iter_media(payload)
                       if is_data_url(v) and store.takes(said_type(v))]
            if not pending:
                if not dry_run:
                    session().commit()      # (the row let go of)
                continue
            converted += 1
            # Size the SAVING from the data URLs themselves, before anything is
            # written, so the number is the same on a dry run and a real one.
            inline_bytes += sum(len(v) for v in set(pending))

            if dry_run:
                continue

            stored_payload, media_keys = externalise_payload(
                payload, store, iter_media)
            post.payload_json = stored_payload
            # Inserted unconditionally. The first version checked for an
            # existing association first, to survive "a previous batch wrote
            # rows and then died" — and that state cannot occur: the payload
            # rewrite and its association rows commit in ONE transaction, so a
            # batch that dies rolls back both and the post is found still
            # inline on resume. The check was therefore an unreachable branch
            # that no assertion could cover, which mutation testing showed by
            # deleting it and changing nothing.
            #
            # It also did not protect the one case that CAN produce a duplicate
            # — two backfills running at once — because a read-then-insert is
            # a race, not a guard. That case is unsupported and stated in the
            # docstring rather than half-defended here.
            for key in media_keys:
                keys_written.add(key)
                session().add(SkriblPostMedia(post_id=post.id, media_key=key))
            session().commit()

        if limit is not None and scanned >= limit:
            break

    return {
        "scanned": scanned,            # posts examined
        "converted": converted,        # posts that had (or have) inline media
        "inline_bytes": inline_bytes,  # base64 bytes that left, or would
        "keys": sorted(keys_written),  # objects written this run
        "last_id": last_id,            # resume with after_id=this
        "dry_run": dry_run,
    }


def sweep_orphans(store, session, older_than_seconds=86400, dry_run=True):
    """Delete stored objects that no post references. Returns the keys.

    A thin wrapper over sweep_orphans_report() kept at its original signature
    and return type, because every existing caller wants exactly the list.
    Anything running this as a scheduled job wants the counts instead — see
    sweep_orphans_report and the `python -m skribl.sweep` entry point.
    """
    return sweep_orphans_report(store, session, older_than_seconds, dry_run)["removed"]


def sweep_orphans_report(store, session, older_than_seconds=86400, dry_run=True):
    """The sweep, plus the numbers that make it operable. (Outside review, #6.)

    WHY THIS IS NEEDED. Media is written BEFORE the transaction that records
    the association commits. The association rows are transactional; the object
    store is not. A failed or abandoned commit therefore leaves bytes nothing
    points at. Content addressing means this never corrupts valid data — an
    orphan is simply unreachable — but at scale, failed jobs and abandoned
    posts accumulate storage indefinitely.

    WHY A GRACE PERIOD, and why it defaults to a day. An object written
    seconds ago may belong to a transaction that has not committed yet.
    Sweeping on the association table alone would delete the media of a post
    being created concurrently. Age is the only thing that distinguishes
    "orphan" from "not finished yet", so anything younger than
    `older_than_seconds` is left alone regardless.

    WHY dry_run DEFAULTS TO TRUE. This deletes user data. A maintenance job
    that removes things by default is one typo away from removing the wrong
    things; the caller says `dry_run=False` deliberately.

    NAMESPACE GUARD (outside review, P1). Only keys that are SKRIBL-SHAPED —
    KEY_RE: a 64-hex content digest plus a known extension, no slashes — are
    even candidates. A store view can see more than this deployment wrote: an
    S3 prefix shorter than a co-tenant's ("" beside "tenant-a/") lists the
    co-tenant's objects with their namespace still in the name, and a local
    root can contain someone's stray files. Every one of those is by
    definition unreferenced by OUR association table, so the old code's next
    step was to delete it. Anything that is not shaped like ours is not ours
    to reclaim, whatever it is.

    BOUNDED MEMORY. The reference check used to load every media_key in the
    table into one Python set — fine at a thousand posts, an OOM at the scale
    the sweep exists for. Candidates are now collected in chunks and checked
    with one IN() query per chunk: memory is O(chunk), queries are O(n/chunk),
    and the store side was already paginated.

    Do NOT try to make the object store and the database one distributed
    transaction. Objects are immutable, associations are authoritative, and a
    periodic sweep is the honest reconciliation.

    WHY THE COUNTS EXIST. Returning only the removed keys made the sweep
    unobservable in the one way that matters: a run that removes nothing is
    indistinguishable from a run that never saw anything, and a store view
    listing a co-tenant's namespace looked exactly like an empty bucket. Every
    branch that DECLINES to delete is now counted separately, so a deployment
    can tell "nothing to reclaim" from "the credentials see the wrong prefix"
    from "the grace period is swallowing everything" without adding logging to
    a library. Every value is JSON-serialisable so a job can ship the dict
    straight to whatever collects its metrics.

    A FAILED DELETE IS NO LONGER A FAILED SWEEP. `store.delete_key` used to run
    uncaught, so one object a bucket policy refuses aborted the whole run and
    left every later orphan in place — and the key was already in the returned
    list, which reported a deletion that did not happen. Failures are collected
    per key and the sweep continues; `removed` now means removed.
    """
    if getattr(store, "rides", False):
        # ITS OBJECTS ARE ROWS OF THE DATABASE THE POSTS ARE IN, AND THE STORE COLLECTS
        # THEM ITSELF. There is no window between an object and its post to be
        # old enough for: a song somebody is posting has its row taken, and is
        # passed by. (Asked for its age as another store's is, one was deleted under
        # the post that was putting it away again: the cold read, Jan 1.)
        began = time.time()
        listed = sum(1 for _ in store.iter_keys())
        went = store.collect(session, stale=older_than_seconds, dry_run=dry_run)
        if went and not dry_run:
            session.commit()      # (its rows are this session's: a sweep is a job of its own, and nobody else ends its transaction)
        return {"dry_run": bool(dry_run), "older_than_seconds": max(0, older_than_seconds), "removed": list(went), "removed_count": len(went),
                "delete_errors": [], "delete_error_count": 0, "claims_pruned": 0, "duration_seconds": round(time.time() - began, 3),
                "listed": listed, "skipped_foreign": 0, "skipped_young": 0, "skipped_referenced": listed - len(went), "skipped_reused": 0,
                "skipped_claimed": 0, "skipped_unverified": 0, "chunks": 0}
    started = time.time()
    cutoff = started - max(0, older_than_seconds)
    removed = []
    errors = []
    stats = {"listed": 0, "skipped_foreign": 0, "skipped_young": 0,
             "skipped_referenced": 0, "skipped_reused": 0, "skipped_claimed": 0,
             "skipped_unverified": 0,
             "chunks": 0}
    chunk = []

    def _now_utc():
        return datetime.datetime.now(datetime.timezone.utc)

    def _claimed(keys):
        """Keys carrying an UNEXPIRED pending-media claim — durable ownership a
        concurrent poster wrote before its association could commit (H3).

        Read on a FRESH connection, not the sweeper's own session. The claim is
        committed by the poster on a separate connection; the sweeper's session
        may hold a transaction whose snapshot predates it (SQLite is snapshot-
        isolated per transaction), so querying through the session could miss a
        claim that is already durably committed — the exact race this closes.
        A new connection reads the latest committed state on both backends. A
        store/session without the table (older schema) simply reports none.

        RAISES RATHER THAN REPORTING NONE WHEN THE QUERY ITSELF FAILS
        (EXT-P0-2). This ended `except Exception: return set()`, which gave one
        answer to two questions -- "there are no claims" and "I could not find
        out whether there are claims" -- on the one path in this file that
        DELETES. Uncertainty is not permission to delete: a dropped connection
        or a transaction error mid-sweep reported every key unclaimed and took
        the objects with it. The designed case is asked explicitly below and
        still reports none; everything else is the caller's to refuse, which
        flush_chunk does by skipping the chunk."""
        keys = list(keys)
        if not keys:
            return set()
        # THE DESIGNED CASE, asked instead of inferred from a swallowed error:
        # no table means no sweeper ever consulted claims on this schema, so
        # "none" is the true answer rather than a guess.
        if not pending_media_ready(session.get_bind()):
            return set()
        tbl = SkriblPendingMedia.__table__
        with session.get_bind().connect() as conn:
            rows = conn.execute(
                _sa.select(tbl.c.media_key).where(
                    tbl.c.media_key.in_(keys),
                    tbl.c.expires_at > _now_utc())).fetchall()
        return {r[0] for r in rows}

    def flush_chunk():
        if not chunk:
            return
        stats["chunks"] += 1
        referenced = {row[0] for row in
                      session.query(SkriblPostMedia.media_key)
                      .filter(SkriblPostMedia.media_key.in_(chunk)).all()}
        # FAIL CLOSED (EXT-P0-2): if the claim query cannot answer, nothing in
        # this chunk is deleted. Counted, so the outcome is visible in the
        # stats rather than looking like a quiet successful sweep -- an
        # operator watching `deleted` alone would otherwise see a healthy run.
        try:
            claimed = _claimed(chunk)
        except Exception:
            stats["skipped_unverified"] += len(chunk)
            chunk.clear()
            return
        for key in chunk:
            if key in referenced:
                stats["skipped_referenced"] += 1
                continue
            if key in claimed:
                stats["skipped_claimed"] += 1
                continue
            # RE-CHECK THE AGE, immediately before deleting. Listing and
            # deleting are separated by a reference query over up to 500 keys;
            # a post can reuse a listed object inside that window, and reuse now
            # refreshes the object's age (see put_bytes). Without this, the
            # touch only narrows the race rather than closing the ordering the
            # outside review described. A store that cannot answer says None and
            # gets the old behaviour.
            _stat = getattr(store, "stat_key", None)
            if _stat is not None:
                _now = _stat(key)
                if _now is not None and _now > cutoff:
                    stats["skipped_reused"] += 1
                    continue        # became young: a reuse is in flight
            # FINAL per-key claim re-check, immediately before deleting — the
            # analogue of the age re-check above, and the half that actually
            # closes H3. The batch `claimed` set was read up to 500 keys ago; a
            # poster can have committed a claim for THIS key in that window
            # (exactly the reviewer's ordering: sweeper lists old, poster claims
            # + reuses, sweeper reaches the delete). Re-reading the single key's
            # claim here catches that. Cheap: one indexed equality lookup.
            # FAIL CLOSED HERE TOO (EXT-P0-2). This is the LAST question asked
            # before an irreversible delete, so it is the last place that may
            # answer "no claim" when it means "I could not tell". Guarded
            # separately from the batch read above rather than relying on it:
            # the batch can succeed and this can fail (it is a different
            # statement on a different connection, up to 500 keys later), and
            # an unguarded raise here took the whole sweep down with it --
            # which the first draft of the fix hid, because skipping the chunk
            # earlier meant this line was never reached in the test.
            try:
                _is_claimed = _claimed((key,))
            except Exception:
                stats["skipped_unverified"] += 1
                continue
            if _is_claimed:
                stats["skipped_claimed"] += 1
                continue
            if dry_run:
                removed.append(key)
                continue
            try:
                store.delete_key(key)
            except Exception as exc:
                # Deliberately broad: the store is host-supplied and may raise
                # anything. The sweep's job is to reclaim what it can and report
                # what it could not, not to decide which backend errors are
                # fatal. No key material or credential is in the message.
                errors.append({"key": key, "error": f"{type(exc).__name__}: {exc}"})
                continue
            removed.append(key)
        chunk.clear()

    for key, mtime in store.iter_keys():
        stats["listed"] += 1
        if not KEY_RE.match(key or ""):
            stats["skipped_foreign"] += 1
            continue
        if mtime > cutoff:
            stats["skipped_young"] += 1
            continue
        chunk.append(key)
        if len(chunk) >= 500:
            flush_chunk()
    flush_chunk()
    # Prune expired claims (housekeeping). A claim only ever protects; an expired
    # one is dead weight, and pruning here keeps the table bounded without a
    # second job. Never touches the caller's transaction on failure. Skipped on
    # a dry run — a rehearsal reclaims nothing, real or reserved.
    pruned = 0
    if not dry_run:
        try:
            pruned = (session.query(SkriblPendingMedia)
                      .filter(SkriblPendingMedia.expires_at <= _now_utc())
                      .delete(synchronize_session=False))
            session.commit()
        except Exception:
            try:
                session.rollback()
            except Exception:
                pass
            pruned = 0
    report = {
        "dry_run": bool(dry_run),
        "older_than_seconds": max(0, older_than_seconds),
        "removed": removed,
        "removed_count": len(removed),
        "delete_errors": errors,
        "delete_error_count": len(errors),
        "claims_pruned": pruned,
        "duration_seconds": round(time.time() - started, 3),
    }
    report.update(stats)
    # Candidates are what survived BOTH cheap filters and reached the reference
    # query — derived rather than counted so it can never disagree with them.
    report["candidates"] = (stats["listed"] - stats["skipped_foreign"]
                            - stats["skipped_young"])
    return report


# --- S3 -----------------------------------------------------------------------
#
# WHY THIS IS NOT boto3. requirements.txt is hash-locked in constraints.txt for
# one cp312 environment, and adding a dependency the size of botocore to a
# deployment in order to issue four HTTP verbs is a bad trade — especially when
# the four are PUT, GET, DELETE and LIST against a single bucket. SigV4 is about
# sixty lines and is specified precisely; it is below. A deployment that already
# runs boto3 for other reasons can subclass MediaStore instead and pass its own
# store in — that hook has not moved.
#
# WHY OBJECTS ARE SERVED THROUGH THE APP, and this is the important part.
# The obvious S3 design hands the bucket URL out in the payload, and the
# docstring on `routes.media` used to say exactly that: "an S3-backed deployment
# hands out bucket URLs and never routes through here." That would route around
# the authorisation on that route — the one added because externalising media
# had made a PRIVATE Skribl's audio and images retrievable by anyone holding the
# URL. Re-introducing that with a different backend is the same bug wearing a
# different hat.
#
# So `url_for_key` returns the app's own /media/<key> URL, exactly as the local
# store does, and the route authorises against the post that owns the object
# before reading it. The cost is that bytes cross the app rather than going
# straight from the bucket. The answer to that is a CDN in front of /media/<key>
# — with the deployment's opt-in it is publicly cached for five minutes
# (PUBLIC_MEDIA_MAX_AGE) when every referencing post is public, and it is
# `private, no-store` otherwise, which is the distinction a bucket URL cannot
# make.
#
# PRESIGNED URLS ARE NOT AN ALTERNATIVE HERE. The URL is written into
# payload_json and lives as long as the post; a presigned URL expires. A post
# whose media 403s a week later is worse than one that costs a little egress.
class S3Store(MediaStore):
    """Content-addressed objects in an S3-compatible bucket.

    Path-style addressing (`<endpoint>/<bucket>/<key>`), because it is what
    MinIO, Ceph, R2 and every test double speak, and because a bucket name with
    a dot in it breaks virtual-host style TLS.
    """

    def __init__(self, bucket, url_builder, region="us-east-1", endpoint=None,
                 access_key=None, secret_key=None, session_token=None,
                 prefix="", timeout=15):
        if not bucket:
            raise RuntimeError("SKRIBL_S3_BUCKET is required for the s3 backend.")
        # This store signs with STATIC credentials only — _sign builds the
        # SigV4 Authorization from self.access_key/self.secret_key and has no
        # instance-role or metadata-service path. Missing keys used to sign with
        # Credential=None and an empty secret, so the process booted fine and
        # failed only on its FIRST storage operation, in production, on someone's
        # first post. Reject them at construction instead. (Outside review of
        # v264, L4.) A credential-less/anonymous S3 mode would need an explicit
        # opt-in and a signing path that does not exist here.
        if not access_key or not secret_key:
            raise RuntimeError(
                "The s3 backend requires AWS_ACCESS_KEY_ID and "
                "AWS_SECRET_ACCESS_KEY: it signs requests with static "
                "credentials and has no instance-role path. Set both, or use "
                "SKRIBL_MEDIA_BACKEND=local.")
        self.bucket = bucket
        self._url_builder = url_builder
        self.region = region or "us-east-1"
        self.endpoint = (endpoint or f"https://s3.{self.region}.amazonaws.com").rstrip("/")
        self.access_key = access_key
        self.secret_key = secret_key
        self.session_token = session_token
        # A prefix lets one bucket hold several deployments. Normalised here so
        # callers cannot produce "//" or a key that escapes it.
        self.prefix = (prefix or "").strip("/")
        if self.prefix:
            self.prefix += "/"
        self.timeout = timeout

    # -- signing ---------------------------------------------------------------
    def _sign(self, method, path, query, payload, headers=None):
        """Return headers carrying a SigV4 Authorization for this request.

        `path` is the already-encoded absolute path, `query` the canonical
        (sorted, encoded) query string or "".
        """
        host = urlsplit(self.endpoint).netloc
        now = datetime.datetime.now(datetime.timezone.utc)
        amzdate = now.strftime("%Y%m%dT%H%M%SZ")
        datestamp = now.strftime("%Y%m%d")
        payload_hash = hashlib.sha256(payload or b"").hexdigest()

        hdrs = dict(headers or {})
        hdrs["host"] = host
        hdrs["x-amz-content-sha256"] = payload_hash
        hdrs["x-amz-date"] = amzdate
        if self.session_token:
            hdrs["x-amz-security-token"] = self.session_token

        signed = sorted(k.lower() for k in hdrs)
        canonical_headers = "".join(f"{k}:{str(hdrs[k]).strip()}\n" for k in signed)
        signed_headers = ";".join(signed)
        canonical = "\n".join([method, path, query, canonical_headers,
                               signed_headers, payload_hash])
        scope = f"{datestamp}/{self.region}/s3/aws4_request"
        to_sign = "\n".join(["AWS4-HMAC-SHA256", amzdate, scope,
                             hashlib.sha256(canonical.encode()).hexdigest()])

        def _hmac(key, msg):
            return hmac.new(key, msg.encode(), hashlib.sha256).digest()

        k = _hmac(("AWS4" + (self.secret_key or "")).encode(), datestamp)
        k = _hmac(k, self.region)
        k = _hmac(k, "s3")
        k = _hmac(k, "aws4_request")
        signature = hmac.new(k, to_sign.encode(), hashlib.sha256).hexdigest()
        hdrs["Authorization"] = (
            f"AWS4-HMAC-SHA256 Credential={self.access_key}/{scope}, "
            f"SignedHeaders={signed_headers}, Signature={signature}")
        return hdrs

    def _request(self, method, path, query="", body=None, extra_headers=None):
        headers = self._sign(method, path, query, body or b"", extra_headers)
        url = self.endpoint + path + (("?" + query) if query else "")
        req = urllib.request.Request(url, data=body, method=method)
        for k, v in headers.items():
            req.add_header(k, v)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as r:
                return r.status, r.read(), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read() or b"", dict(e.headers or {})

    def _path(self, key):
        return "/" + quote(f"{self.bucket}/{self.prefix}{key}", safe="/~")

    # -- MediaStore ------------------------------------------------------------
    def put_bytes(self, raw, content_type, key):
        # Content-addressed: identical bytes are already there under the same
        # key. The HEAD used to turn a repost into no upload at all — and left
        # the object's LastModified untouched, which is the S3 half of OUTSIDE
        # REVIEW v223 #1: sweep_orphans reads age as "abandoned vs not finished
        # yet", so reusing an old orphan handed the sweeper bytes that look long
        # dead while a post was mid-commit on them. See LocalDiskStore.put_bytes.
        #
        # A SELF-COPY, not a re-upload. Both refresh LastModified; the copy
        # keeps the property this dedupe exists for — a repost costs no upload
        # — which verify_s3 asserts outright. The first draft of this fix
        # re-PUT the bytes and broke that assertion, which is the repo's rule
        # about not moving a ratchet to fit your own commit doing its job: the
        # answer was to make the fix testable rather than to relax the test, so
        # the S3 double now implements COPY.
        status, _body, _h = self._request("HEAD", self._path(key))
        if status == 200:
            status, body, _h = self._request(
                "PUT", self._path(key),
                extra_headers={"x-amz-copy-source": self._path(key),
                               "x-amz-metadata-directive": "REPLACE",
                               "content-type": content_type or "application/octet-stream"})
            if status in (200, 201):
                return
            # A backend without COPY must not silently skip the refresh, or the
            # race this fixes comes back invisibly. Fall through and re-upload.
        status, body, _h = self._request(
            "PUT", self._path(key), body=raw,
            extra_headers={"content-type": content_type or "application/octet-stream"})
        if status not in (200, 201):
            raise RuntimeError(f"S3 PUT {key} failed: {status} {body[:200]!r}")

    def url_for_key(self, key):
        # The app's own URL, NOT the bucket's. See the note above this class.
        return self._url_builder(key)

    def read(self, key):
        """-> (bytes, content_type), or None. Key is validated by the caller."""
        status, body, headers = self._request("GET", self._path(key))
        if status == 404:
            return None
        if status != 200:
            raise RuntimeError(f"S3 GET {key} failed: {status}")
        # DERIVED from the key's extension, exactly as the local store does, and
        # deliberately not the bucket's stored Content-Type: the key is built
        # from the VALIDATED type and KEY_RE has already constrained the
        # extension, whereas a bucket's metadata can be set by anything that
        # ever had write access. Serving an uploaded object as whatever it
        # claims to be is how an image becomes text/html.
        ext = os.path.splitext(key)[1].lower()
        return body, _TYPE_FOR_EXT.get(ext, "application/octet-stream")

    def iter_keys(self):
        """Paginated LIST. Yields (key, mtime) for sweep_orphans.

        Continuation-token paging rather than one call: a bucket is not a
        directory and the interface note on MediaStore.iter_keys exists to stop
        exactly the implementation that loads one into memory.
        """
        import datetime
        import xml.etree.ElementTree as ET

        token = None
        ns = "{http://s3.amazonaws.com/doc/2006-03-01/}"
        while True:
            parts = ["list-type=2", "max-keys=1000"]
            if self.prefix:
                parts.append("prefix=" + quote(self.prefix, safe=""))
            if token:
                parts.append("continuation-token=" + quote(token, safe=""))
            query = "&".join(sorted(parts))
            status, body, _h = self._request(
                "GET", "/" + quote(self.bucket, safe="/~"), query=query)
            if status != 200:
                raise RuntimeError(f"S3 LIST failed: {status} {body[:200]!r}")
            root = ET.fromstring(body)
            for c in root.findall(f"{ns}Contents"):
                name = (c.findtext(f"{ns}Key") or "")
                if self.prefix and name.startswith(self.prefix):
                    name = name[len(self.prefix):]
                if not name:
                    continue
                stamp = c.findtext(f"{ns}LastModified") or ""
                try:
                    mtime = datetime.datetime.fromisoformat(
                        stamp.replace("Z", "+00:00")).timestamp()
                except ValueError:
                    # Unparseable timestamp must read as NEW, not as ancient:
                    # sweep_orphans deletes anything older than the grace
                    # period, and 0 would make every such object collectable.
                    mtime = time.time()
                yield name, mtime
            if (root.findtext(f"{ns}IsTruncated") or "").lower() != "true":
                return
            token = root.findtext(f"{ns}NextContinuationToken")
            if not token:
                return

    def stat_key(self, key):
        """Current LastModified of one key as epoch seconds, or None.

        The sweeper re-checks this immediately before deleting, so an object
        reused between being LISTED and being deleted is spared. An
        unparseable or missing stamp reads as NOW for the same reason
        iter_keys does it: the safe direction is "too new to touch".
        """
        status, _body, headers = self._request("HEAD", self._path(key))
        if status != 200:
            return None
        stamp = ""
        for k, v in (headers or {}).items():
            if k.lower() == "last-modified":
                stamp = v
                break
        if not stamp:
            return time.time()
        try:
            return email.utils.parsedate_to_datetime(stamp).timestamp()
        except (TypeError, ValueError):
            return time.time()

    def delete_key(self, key):
        status, body, _h = self._request("DELETE", self._path(key))
        if status not in (200, 204, 404):
            raise RuntimeError(f"S3 DELETE {key} failed: {status} {body[:200]!r}")
