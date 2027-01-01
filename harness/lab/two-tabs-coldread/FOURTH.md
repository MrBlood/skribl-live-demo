# The last look (Jan 1, 2:39 to 2:45 PM MST)

4e5072e8, by reading, and two made to happen. PostgreSQL 16, nothing held open. Scripts beside this file, logs in `out4/`.

**The order holds for posts, comments and drawings nearly everywhere. Two places still cross and are worse than live; both came clean in a copy with one line each. Two more cross only on paper.**

## Made to happen

1. **The last answer under an empty place.** Somebody's comment is a place already, and Zoe's answer is the only thing under it. She takes hers back as Ben answers it: a second's wait, and Ben gets "resting". Refused 14 of 40; 24 of 40 where hers has a drawing. Live: 13 and 2, with no wait (the comment he was answering had gone).
   An answer takes the top one and then the one it answers (social/comments.py:1218). Zoe's takes hers for good (724), and then the empty place above it goes (773), which Ben's request holds.
   With `hold_comments(asked, to="answer")` at 1218, which waits at the top one: 0 of 80. Two answers at once should still not wait for each other (not timed).

2. **An answer to somebody who is leaving.** They took their own comment back earlier, and had hearted Zoe's answer to it. They delete their account as she takes the answer back. Refused 20 of 40: Zoe 15, the account 5. Live 0 of 40.
   The account takes its hearts (social/accounts.py:498), and at the very end the answers written to them (550). `retire` takes the answer first and then its hearts.
   With those answers taken, and let go of, straight after `drop_person_comments`: 0 of 40.

   (Both: place.py)

## Crossed on paper, not made to happen

3. **A post and your own quote of it, both sent Back to your Studio**, in two tabs. Each has its own post. The first makes its draft, which takes your drafts' lock (social/posts.py:2228, skribl/drafts.py:436), and then wants the quote's row (2934). The second has the quote's row and wants the drafts' lock. Not on live. One person, two tabs: unlikely.
4. **An older drawing posted, or made art as a server starts, as its maker's account goes.** That moves the comments and then the quotes (posts.py:1945, 1949; art.py:89, 92). The account takes the quotes first (accounts.py:482). Not on live. The same one person.

And two that live has as well, untouched by this: letters (an account takes them youngest first, letters.py:457; one deleted takes itself and then the younger one that answers it, 438), and a new face saved as the account goes (profiles.py:486, 491, against accounts.py:485, 575).

## Waits

- **An account going holds up everybody who quoted or drew back on it, from its first moment to its last.** With 40 posts, each drawn back on, it takes 0.73 s. Somebody changing their draw-back meanwhile waits 0.63 s (live 0.03). About 18 ms a post, so a few hundred posts would be several seconds, for those people alone. It is the price of finding 2 in my second report; I'd keep it.
- A comment taken out of a conversation of 150: 0.07 s, as live. Answering or hearting another meanwhile: 0.07 and 0.05, as live.
- A post quoted 60 times, deleted: 0.08 s (live 0.05). Changing one of the quotes meanwhile: 0.08 (live 0.05). (longwait.py)

## Read, and in order

A post's Delete; Back to the Studio apart from 3; a loose drawing's Delete; a comment taken back, hidden or taken down; a new post that quotes or draws back; an edit of a quote; Describe it, Take it down and the six switches.
