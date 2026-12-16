"""THE CARD ON EVERY ICON (round eight's B, the owner's "I'll say yes to all",
Dec 8; docs/SOCIAL-SITE.md section 87): Blooby's own cards for Skribl's card
on the button (lib/learncard.js), which the site's pages hand it as data
(base.html, #skriblLearnHost). Hold an icon on a phone, or rest on it two
seconds on a desk, and its card says its name and one kind sentence, its
example drawing itself where it has one, More (How it works) and Got it.

The words are the mock's table, written here once. Each card a selector (the
first that matches what was pressed wins, so the narrower come first), its
name, its sentence and, for Draw back, its example: How it works' own
draw-back (static/how/drawback.json), held in the page's watch as the
editors hold theirs (base.html, #helpWatch).

Skribl's module knows nothing of the site: these are the site's, as a host's.
"""

#: (selector, name, sentence, example) for every icon the mock's table names.
HELP_CARDS = [
    # Every post, and every comment.
    {"sel": ".db-pen", "name": "Draw back", "demo": "drawback",
     "line": "Answer it with a drawing. Theirs sits faint under your pen, and yours plays after it."},
    {"sel": ".lk-heart", "name": "Like", "line": "Tell them you liked it."},
    {"sel": ".rp-btn", "name": "Repost",
     "line": "Share it with the people who follow you, or quote it with words of your own."},
    {"sel": '.post-count[data-tip="Comment"]', "name": "Comment", "line": "Say something about it, in words."},
    {"sel": '[data-tip="Reply"]', "name": "Reply", "line": "Answer this comment."},
    {"sel": ".post-more, .cm-dots", "name": "More", "line": "Bookmark it, copy its link or share it, and more."},
    # A drawing's player.
    {"sel": ".skribl-inline-full", "name": "Full screen", "line": "Watch it big."},
    {"sel": ".skribl-inline-loop", "name": "Repeat", "line": "Play it again and again."},
    # Someone's page, and your Gallery tab.
    {"sel": ".fo-btn", "name": "Follow", "line": "Their posts come to your Home, under Following."},
    {"sel": ".icon-btn.boxed[data-share]", "name": "Share", "line": "Send someone their page."},
    # A person's ⋯ by its title (its tip, on a desk), never by its own mark:
    # this list is on every page, your own among them, and your own page holds
    # no word of it (verify_socialmute).
    {"sel": '.icon-btn.boxed[title="More"], .icon-btn.boxed[data-tip="More"]', "name": "More",
     "line": "Mute, report or block them."},
    # The eye by its tip, never by a name of its own: this list is on every
    # page, and a page of somebody else's holds no word of the eye, not even
    # here (verify_socialprofile). Only the owner's own tiles carry this tip.
    # ITS WORDS BY KIND (B00 A, the owner's "All yes", Dec 16): a post's
    # drawing, hidden, stays on Home and on its page, so its eye says so; a
    # drawing outside a post keeps its link alone. Told apart by the tile the
    # eye sits beside (gallery.html: a post's carries data-post, a drawing's
    # data-drawing), never by a mark of the eye's.
    {"sel": '.gal-tile[data-post] ~ [data-tip="In the Gallery"]', "name": "In the Gallery",
     "line": "Show it in the Gallery, or keep it out. Either way it stays on Home and on your page."},
    {"sel": '[data-tip="In the Gallery"]', "name": "In the Gallery",
     "line": "Show this drawing in the Gallery, or keep it to its link."},
    # Flows.
    {"sel": ".wt-back", "name": "Back", "line": "Where you were."},
    {"sel": '.wt-step[data-wt-step="1"]', "name": "Next", "line": "The next drawing."},
    {"sel": '.wt-step[data-wt-step="-1"]', "name": "Previous", "line": "The one before."},
    # The top of every page.
    {"sel": ".brand", "name": "Home", "line": "Back to Home."},
    {"sel": ".top-back", "name": "Back", "line": "Back to where you were."},
    {"sel": ".top-menu", "name": "Menu", "line": "How it works, Settings and more."},
    {"sel": ".top-letters, .tab-letters", "name": "Letters", "line": "Drawn letters, between the two of you."},
    {"sel": ".top-bell, .tab-activity", "name": "Activity",
     "line": "Who liked, answered or drew back on what you made."},
    # A phone's bar (on a desk, the rail's same places).
    {"sel": ".tab[data-tab-home]", "name": "Home", "line": "Posts from everyone or the people you follow."},
    {"sel": '.tab[href$="/explore"]', "name": "Gallery", "line": "Art, on a wall of its own."},
    {"sel": ".tab-make", "name": "Make", "line": "Draw, make a Flip, or write a post."},
    {"sel": ".tab-search", "name": "Search", "line": "Find people, posts and art."},
    {"sel": ".tab-me", "name": "You", "line": "Your page."},
]
