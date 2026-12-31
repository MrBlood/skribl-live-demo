"""A FACE THAT BLINKS (moving profile pictures: the owner's pick of three ways, DECISIONS.md, "Moving profile pictures"): what somebody drew once more,
right over their drawn face, their eyes closed. On their page the face draws itself, and then, now and then and under a finger, it is that for a moment
(Skribl's lib/faceblink.js, which says what each number is).

  * said_of(who)              what their page hands the face player, or None: nothing drawn, or drawn over a face they no longer have
  * check(said, wide, high)   one as a browser sends it, made what is kept, or None: nothing past it is trusted
  * keep, drop, put_down      the one writer of social_blinks (models.Blink)
  * shown(who)                the face as it is while it blinks, for whoever answers a report

KEPT BESIDE THE FACE, NEVER IN IT: the face is a skribl of its own, and what was drawn over it is a few lines of the person's. So a face is never posted
again for it, taking it off gives back the very face there was, and a page that shows a face still (every one but its own) never hears of it. It is of ONE
face: a new one starts with its eyes open.
"""
import json
import re

#: At most this many lines, points, and lines of the face that go for them; and as long as it may be, written down.
MOST_LINES, MOST_POINTS, MOST_GONE, LONGEST = 60, 3000, 4000, 60_000
_INK = re.compile(r"#[0-9a-f]{6}\Z")


def _points(flat):
    """[(x, y, w), ...] in the drawing's own pixels, of one line's numbers."""
    at, out = [0, 0, 0], []
    for i in range(0, len(flat), 3):
        at = [a + b for a, b in zip(at, flat[i:i + 3])]
        out.append((at[0] / 10, at[1] / 10, at[2] / 10))
    return out


def check(said, wide, high):
    """`said` as it is kept, one text for one drawing; None where it is not one, or not over a face `wide` by `high`."""
    whole = lambda v: isinstance(v, int) and not isinstance(v, bool) and abs(v) < 1_000_000  # noqa: E731
    if not isinstance(said, dict) or not wide or not high:
        return None
    lines, gone = said.get("lines"), said.get("gone", [])
    if not isinstance(lines, list) or not 1 <= len(lines) <= MOST_LINES or not isinstance(gone, list) or len(gone) > MOST_GONE:
        return None
    # (A line that goes is its number; one that is there and takes the colour round it, its number and that.)
    tint = lambda i: isinstance(i, list) and len(i) == 2 and whole(i[0]) and i[0] >= 0 and isinstance(i[1], str) and _INK.match(i[1])  # noqa: E731
    if not all(whole(i) and i >= 0 or tint(i) for i in gone):
        return None
    gone = {i if whole(i) else i[0]: i for i in gone}
    if not all(isinstance(r, list) and len(r) > 3 and len(r) % 3 == 1 and isinstance(r[0], str) and all(whole(v) for v in r[1:]) for r in lines):
        return None
    if sum(len(r) // 3 for r in lines) > MOST_POINTS:
        return None
    out = []
    for ink, *flat in lines:
        ink = ink.lower()
        if not _INK.match(ink) or not all(-0.3 * wide <= x <= 1.3 * wide and -0.3 * high <= y <= 1.3 * high and 0.5 <= w <= max(wide, high) / 2 for x, y, w in _points(flat)):
            return None
        out.append([ink, *flat])
    text = json.dumps({"lines": out, "gone": [gone[i] for i in sorted(gone)]}, separators=(",", ":"))
    return text if len(text) <= LONGEST else None


def said_of(who):
    """What their page hands the face player."""
    import sqlalchemy as sa
    from .models import Blink
    from .security import site
    if who is None or not who.face_id:
        return None
    from flask import g
    t, seen = Blink.__table__, g.setdefault("social_blinks", {})
    if (who.id, who.face_id) not in seen:      # (your own page asks twice: your face, and the sheet it is changed on)
        seen[who.id, who.face_id] = site().session().execute(
            sa.select(t.c.lines).where(t.c.person_id == who.id, t.c.face_id == who.face_id, t.c.taken_down_at.is_(None))
            .order_by(t.c.id.desc()).limit(1)).scalar_one_or_none()
    return seen[who.id, who.face_id]


def drop(person_id, down=False, sess=None):
    """Their eyes stay open; `down`, the ones an admin took off go too: they are leaving."""
    import sqlalchemy as sa
    from .models import Blink
    from .security import site
    q = sa.delete(Blink).where(Blink.person_id == person_id)
    (sess or site().session()).execute(q if down else q.where(Blink.taken_down_at.is_(None)))


def keep(person_id, face_id, kept):
    """`kept` (check's) is what the face `face_id` of theirs does now, and nothing else."""
    from .models import Blink
    from .security import site
    drop(person_id)
    site().session().add(Blink(person_id=person_id, face_id=face_id, lines=kept))
    site().session().flush()


def put_down(person_id):
    """An admin takes it off: kept, and shown to nobody."""
    import sqlalchemy as sa
    from .models import Blink, utcnow
    from .security import site
    site().session().execute(sa.update(Blink).where(Blink.person_id == person_id, Blink.taken_down_at.is_(None)).values(taken_down_at=utcnow()))


def shown(who):
    """{"box", "d": [[path, how wide a pen, ink], ...]}: what is drawn over their face, to be read by whoever answers a report, or None."""
    kept = said_of(who)
    if not kept:
        return None
    n = lambda v: f"{v:.1f}".removesuffix(".0")  # noqa: E731
    out = []
    for ink, *flat in json.loads(kept)["lines"]:
        p = _points(flat)
        out.append(["M" + " ".join(f"{n(x)} {n(y)}" for x, y, _ in (p if len(p) > 1 else p * 2)), n(sum(w for _, _, w in p) / len(p)), ink])
    return {"box": f"0 0 {who.face_w or 707} {who.face_h or 707}", "d": out}
