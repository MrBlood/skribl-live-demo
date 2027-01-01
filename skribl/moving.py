"""Bringing what Skribl's own app holds to where Skribl has moved
(docs/INTEGRATION.md, "Bringing an old app's drawings along"; first for the
Skribl site, the owner's yes, Dec 13: the old icon shows one note, once, and
"Bring my drawings" brings what it posted, made theirs, and its drafts into
their Studio at the new address).

Skribl's own app at an address it moved from (moved.py) holds two things the
new address has never seen: the drawings it posted, each with the key that
can take it down (lib/posted.js), and drafts kept on that phone alone
(lib/draftstore.js). Three steps carry them over:

    pack(posts, drafts)   in the old app (POST /api/moving): each drawing
                          whose key fits comes along, and only those; the
                          drafts are parked under a name of their own
                          (drafts.PARKED); a token for the new address
    read(token)           at the new address: what the token brings, as it
                          is now, for the host to ask about
    claim(token, user)    at the new address, for the person signed in: the
                          drawings become theirs, and the drafts move into
                          theirs, as many as fit

THE TOKEN is signed with the app's SECRET_KEY (both addresses are one app)
and lasts half an hour. It holds the drawings' ids, never their keys: a key
was checked when it was packed, and a drawing claimed has an owner instead
(SkriblPost.delete_token_hash: NULL for a post with an author). Claimed once,
there is nothing left to claim: a drawing with an owner stays theirs, and
the parked drafts have moved.

NO COMMIT HERE, as everywhere in this package: the host owns the
transaction. Skribl knows nothing of any host: nothing here is named for one.
"""
import secrets
from datetime import datetime, timedelta, timezone

from flask import current_app
from itsdangerous import BadSignature, URLSafeTimedSerializer

from .deletion import SkriblNotFound, _token_matches, take_newest
from .drafts import PARKED, DraftRejected, adopt_drafts, drop_parked, list_drafts, max_drafts, save_draft
from .models import SkriblPost, normalise_user_id, session

#: How long a token is good for, in seconds.
TOKEN_AGE = 30 * 60
#: The most drawings one packing looks at (lib/posted.js keeps at most 200
#: without keys, every one with a key; this many is plenty for one app).
MAX_POSTS = 500
#: Parked drafts nobody claimed go after this long.
PARK_DAYS = 2


class MovingRefused(ValueError):
    """What was handed over cannot be packed (not a list, nothing that fits)."""


def _signer():
    key = current_app.config.get("SECRET_KEY")
    if not key:
        raise MovingRefused("This server has no secret to sign with.")
    return URLSafeTimedSerializer(key, salt="skribl-moving")


def _load(token):
    """The token's contents, or None when it is not one or has run out."""
    if not isinstance(token, str) or not token or len(token) > 4096:
        return None
    try:
        got = _signer().loads(token, max_age=TOKEN_AGE)
    except (BadSignature, MovingRefused):
        return None
    if not (isinstance(got, dict) and isinstance(got.get("p"), list) and isinstance(got.get("k"), str)):
        return None
    return got


def pack(posts, drafts):
    """IN THE OLD APP: what it posted (`posts`: [{"id", "tok"}], each drawing
    coming along only when its key fits it and it has no owner yet) and its
    drafts (`drafts`: [{"kind", "title", "payload", "thumbnail"}], each checked
    as a draft is, parked until claimed; a draft that is not one is left
    behind). {"token", "posts": n, "drafts": n}, or MovingRefused when what was
    handed is not lists, or nothing in it can come."""
    if not isinstance(posts or [], list) or not isinstance(drafts or [], list):
        raise MovingRefused("What to bring is two lists: the drawings and the drafts.")
    s = session()
    ids = []
    for p in (posts or [])[:MAX_POSTS]:
        if not isinstance(p, dict) or not isinstance(p.get("id"), str):
            continue
        post = s.query(SkriblPost).filter(SkriblPost.public_id == p["id"]).first()
        if (post is not None and post.user_id is None and post.replaced_by is None
                and _token_matches(p.get("tok"), post.delete_token_hash) and post.public_id not in ids):
            ids.append(post.public_id)
    drop_parked(datetime.now(timezone.utc) - timedelta(days=PARK_DAYS))
    nonce = secrets.token_urlsafe(18)
    kept = 0
    for d in (drafts or [])[:max_drafts()]:
        if not isinstance(d, dict):
            continue
        try:
            save_draft(PARKED + nonce, d.get("payload"), kind=d.get("kind"), title=d.get("title"),
                       thumbnail=d.get("thumbnail"))
            kept += 1
        except DraftRejected:
            continue
    if not ids and not kept:
        raise MovingRefused("None of these can come along: no drawing's key fits, and no draft is one.")
    return {"token": _signer().dumps({"p": ids, "k": nonce}), "posts": len(ids), "drafts": kept}


def read(token):
    """AT THE NEW ADDRESS: what the token brings, as it is now, or None when it
    is not one or has run out: {"posts": [{"id", "title", "kind", "pages",
    "visibility", "canvas_w", "canvas_h"}] (those still without an owner),
    "drafts": [the drafts' summaries, as the drafts list gives them]}."""
    got = _load(token)
    if got is None:
        return None
    s = session()
    rows = (s.query(SkriblPost).filter(SkriblPost.public_id.in_(got["p"]), SkriblPost.user_id.is_(None))
            .all() if got["p"] else [])
    order = {pid: i for i, pid in enumerate(got["p"])}
    posts = [{"id": r.public_id, "title": r.title or "Untitled Skribl", "kind": r.kind or "pad",
              "pages": r.pages or 1, "visibility": r.visibility, "canvas_w": r.canvas_w, "canvas_h": r.canvas_h}
             for r in sorted(rows, key=lambda r: order.get(r.public_id, 0))]
    return {"posts": posts, "drafts": list_drafts(PARKED + got["k"])}


def claim(token, user_id):
    """AT THE NEW ADDRESS, for the person signed in (`user_id`, as the host's
    current_user_id gives it): the drawings become theirs (their owner, the key
    no longer needed), and the drafts move into theirs, as many as fit.
    {"posts": n, "drafts": n, "left": n}, or None when the token is not one or
    has run out."""
    got = _load(token)
    owner = normalise_user_id(user_id)
    if got is None or owner is None:
        return None
    s = session()
    rows = (s.query(SkriblPost).filter(SkriblPost.public_id.in_(got["p"]), SkriblPost.user_id.is_(None))
            .order_by(SkriblPost.id).all() if got["p"] else [])
    mine = 0
    for r in rows:
        try:
            r = take_newest(r)      # (as it is now: one changed in another tab this moment had come along as it was, and the changed one had not)
        except SkriblNotFound:
            continue
        if r.user_id is None:
            r.user_id, r.delete_token_hash, mine = owner, None, mine + 1
    s.flush()
    moved, left = adopt_drafts(PARKED + got["k"], owner)
    return {"posts": mine, "drafts": moved, "left": left}
