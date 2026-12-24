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
    # The way out of an editor that has not come (social.js padOver, THE EDITOR
    # THAT DID NOT COME): the button under "Opening the Pad…" after a long wait.
    "back": "Back",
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
