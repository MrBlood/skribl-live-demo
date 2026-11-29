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
}
