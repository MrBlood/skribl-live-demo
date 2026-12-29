"""SETTINGS, A LIST OF PLACES (FUTURE.md 6bn; the owner, Dec 29: "Some of the menus are huge, can they be more manageable?  Like menu with submenu
categories, so it more organized and things are more easily reachable."; A of "Two big menus, made small", their yes the same day; docs/SOCIAL-SITE.md
section 166).

    /you                    the list: Theme's switch where it always was, then a row for each place, which says what it is set to now
    /you/<place>            a place: a page of its own (accounts.you), its arrow back to the list. On a desk the list stays at its left

It was eleven cards in one page, six screens of the owner's phone with nudges on. Nothing that was there is gone: each card is in the place that has its
name, or goes straight to its own page (Running Blooby, Delete my account).

WHAT A ROW SAYS IS SAID HERE, and nowhere else. The page writes it (you.html), and the answer to a switch in a place carries it as `line`, so the list
that stands beside that place on a desk says the new one at once (you.js). Notifications' alone is the browser's to know (push.js; its words are the
row's own, in you.html): they are a device's, as the permission is.
"""

#: Each place's name, its address's last word the key; in the list's order.
PLACES = {
    "invite": "Invite a friend",
    "notifications": "Notifications",
    "watching": "Watching",
    "posts": "Your posts",
    "people": "Muted and blocked",
    "passkeys": "Passkeys",
    "signed-in": "Signed in",
}
#: The one that stands beside the list on a desk before any is opened.
FIRST = "watching"

_WHO = {"everyone": "everyone", "follow": "people you follow", "nobody": "nobody"}


def invite(left):
    return "You’ve given all three" if not left else f"You have {left} to give"


def watching(person):
    """How drawings play for them (Person.watch_start, watch_sound, watch_self)."""
    start = {"fit": "Fit", "drawn": "As drawn"}.get(person.watch_start, "Artist’s pick")
    sound = "sound on" if person.watch_sound == "on" else "quiet"
    return f"{start} · {sound} · {'when you tap' if person.watch_self == 'tap' else 'as they open'}"


def posts(person):
    """Who can answer a new post of theirs, one thing said where all three are the same."""
    d, c, q = (v if v in _WHO else "everyone" for v in (person.new_drawback_by, person.new_comment_by, person.new_quote_by))
    if d == c == q:
        return {"everyone": "Everyone can answer them", "follow": "Only people you follow can answer them",
                "nobody": "Nobody else can answer them"}[d]
    return f"Draw back: {_WHO[d]} · comment: {_WHO[c]} · quote: {_WHO[q]}"


def people(muted, blocked):
    said = [f"{n} {word}" for n, word in ((muted, "muted"), (blocked, "blocked")) if n]
    return " · ".join(said) or "Nobody"


def passkeys(n):
    return "You have one" if n == 1 else f"You have {n}"


def signed_in(devices, here_kind):
    """Where they are signed in (signins.listed), this device first: "iPhone and Windows computer"."""
    others = [d["name"].split(" · ")[0] for d in devices if not d["here"]]
    if not others:
        return f"On this {here_kind} only"
    here = next((d["name"].split(" · ")[0] for d in devices if d["here"]), f"This {here_kind}")
    if len(others) > 1:
        return f"{here} and {len(others)} others"
    return f"{here}, twice" if others[0] == here else f"{here} and {others[0]}"


def running(reports, asks):
    said = []
    if reports:
        said.append(f"{reports} report{'' if reports == 1 else 's'} open")
    if asks:
        said.append(f"{asks} asking for a way back in")
    return " · ".join(said) or "Nothing needs you"
