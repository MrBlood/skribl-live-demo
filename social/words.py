"""ONE BOOK OF WORDS (the Bluesky diagnostic's plumbing; the owner's "yes,
quietly", Nov 28: "One shared set means nothing drifts, and translation
becomes possible later"). The site's words that are said in more than one
place, each written once here. A template says one as
``{{ site_words.network }}`` (an app-wide template global, so a macro
imported without its page's context has it too, as the first_name filter
is); a script reads it from the page, where a template wrote it (a feature's
hidden ``.words`` list, or an attribute), never from a copy of its own.

Nothing on screen changes: the pages render the same characters, from one
place. A word said once, in one place, stays where it is said.
"""

#: The site's shared words: key -> what it says.
SITE_WORDS = {
    # A request that never reached the site (no network, or it fell over).
    "network": "That didn’t reach us. Check your connection and try again.",
    # A request the site answered with a refusal it did not explain.
    "failed": "That didn’t go through. Try again?",
    # A report sent (posts, comments, people, letters).
    "reported": "Thanks. The people who run this site will look at it.",
    # Send pressed on a report with no reason picked.
    "pick": "Pick a reason first.",
    # A report, a letter or a reply on its way.
    "sending": "Sending…",
    # A link on the clipboard: Share… where there is no share sheet, and what a screen reader hears (with a full stop).
    "link_copied": "Link copied",
}

#: MAKE'S OWN WORDS, one feature's, not the site's shared book above: what
#: Make's Post says (the art pill's words, and why a post did not go), said
#: by Make's sheet (_compose.html, ``{{ make_words.limited }}``) and by
#: Skribl's own Post sheet at the site's address, which posts through Make
#: (compose.py skribl_post_target; step 4 of art posts, docs/SOCIAL-SITE.md
#: section 86). Written once here so the two cannot drift. Some of them are
#: also typed out by other features (a comment's "Posting…"); those are
#: theirs, as they were, which is why these are not in SITE_WORDS, whose
#: rule is that nothing on the site types its words out again.
MAKE_WORDS = {
    "posting": "Posting…",
    "art_as": "Post as art",
    "art_add": "Add to a post",
    "art_line": "It goes on Home and in the Gallery, on its own",
    "art_untitled": "Untitled",
    "title_long": "That title’s a little long: 80 characters at most.",
    "title_chars": "That title has a character we can’t show. Try another?",
    "no_drawing": "That drawing didn’t come through. Draw it again, or pick one you made.",
    "limited": "Lots of posts in a short while. Wait a little, then try again.",
    "stale": "This page went stale. Reload it, then post again.",
    "signed_out": "You’ve been signed out. Sign in again to post.",
    "too_big": "That drawing is too big to post. Try it without a photo or music?",
    "taken_down": "Your account was taken down, so nothing new can be shared from it.",
}


def _theirs(sk):
    """A TWO-HANDS DRAW-BACK, shown as the two together (`api`: the site plays it,
    posts.hands_states; `both`: a quote's small card, reposts.Quoted), has two
    people's colors in it, and says its own hands' times: so it is told only in
    its maker's words, where there are any. `sk`, with the rest left out."""
    return dict(sk, inks=None, wrap=None) if sk and (sk.get("api") or sk.get("both")) else sk


def heard_as(name, sk):
    """A tile's name, or a link's, with what it shows (Skribl's own heard_as)."""
    from skribl import heard_as as say
    return say(name, _theirs(sk))


def said_inks(sk):
    """The colors a small picture is drawn in, for a link that is named by what is
    in it: "black and pink"; "" for a wrapped one, whose paper is what is seen, and
    for one with its words in front."""
    from skribl import said_inks as say
    sk = _theirs(sk)
    return say(sk.get("inks")) if sk and sk.get("wrap") is None and not sk.get("front") else ""


def heard(name, sk, what=None, mine=False):
    """WHAT A DRAWING'S PLAYER IS CALLED, for somebody who can't see it (the
    owner's Yes to "Describe a drawing", Dec 30): {"told", "label"} for Skribl's
    skribl_inline: what it shows, its maker's few words or what it knows by
    itself, then what a press does ("Play Theo’s drawing, drawn in 32 seconds").
    An app-wide template global (__init__.py), so every place a drawing plays
    says it the one way. `name` is its maker's, `sk` Skribl's description of it
    or None, `what` a word for it that is not a drawing or a Flip, `mine` where
    it is said to its maker ("your letter")."""
    from skribl import heard as say, heard_words
    from .models import first_name
    sk = _theirs(sk)
    what = what or ("Flip" if sk and sk.get("kind") == "flip" else "drawing")
    said = say(sk, f"your {what}" if mine else f"{first_name(name)}’s {what}")
    # ITS WORDS IN FRONT (Skribl's describe_posts `front`): they are what is seen, so they are what is said; the drawing behind them is said once it is turned to.
    if sk and sk.get("front"):
        return dict(heard_words(sk, "your Bloob" if mine else f"{first_name(name)}’s Bloob"), behind=said)
    return said
