# Two tabs, one post: read cold, five times (Jan 1)

This page is the first reading. The mends of each were read by the same helper: SECOND.md (1:38 to 1:58 PM), THIRD.md (2:12 to 2:25), FOURTH.md (2:39 to 2:45, the order of everything, mostly by reading) and FIFTH.md (2:50 to 2:53). The second and the third each found one fault the mend before it had brought; the fifth found none. The scripts run on `kit.py`, with TREE naming the tree and DATABASE_URL a PostgreSQL (`../two-at-once` says how one is made): `TREE=~/skribl-live-demo DATABASE_URL=postgresql://postgres@127.0.0.1:5433/postgres python3 hung.py`. The likeliest to find the next one: hung.py (any two presses on two posts that hang together), thread.py (four at one conversation), several.py and several2.py (several people at one post), carried.py, place.py.

---

# Two tabs, one post: the cold read (Jan 1, 12:39 to 1:11 PM MST)

The change (0cf7440f) against live (6b66355a), PostgreSQL 16. All made to happen; nothing held open unless it says "held". Scripts: /tmp/claude-0/s/530479438032/scratchpad/coldread.

## NEW WITH THE CHANGE

1. **Two people's Deletes refuse each other.** Kit has drawn back on Juno's post (two hands). She deletes it, or sends it Back to her Studio, as he deletes his draw-back: a deadlock, a second's wait, and one gets a 503. Within 20 ms 22 of 40, within 60 ms 15 of 40, Studio 7 of 40, held 4 of 4. Live: 0 of 120, held 0 of 4. An account deleted as others press on its posts: refused 18 of 35 (live 0 of 26). His Delete now takes his post's row (social/posts.py:2899), then wants its `social_two_hands` row; hers takes those the other way round (2870, then 2876). With those two statements swapped in a copy: 0 of 120, and 0 of 23 accounts. (twohands.py, crowdleave.py)

2. **Checked on an earlier version, done to the newest: a post loses its drawing.** `take_newest` moves on after the checks (skribl/deletion.py:291, 378). No timing needed.
   - Juno has the page of a drawing in no post open. In another tab she posts it, then changes it. Delete in the first tab: `/b/<id>/delete` asks whether that id is in a post (posts.py:2794), then deletes the newest. It answers 200; the post stays up with its comments and no drawing. 5 of 5; live 0 of 5. The eye there (2769) changes the post's drawing too.
   - A drawing changed by its key, then brought into an account and posted: the old key, signed out, on its first id, deletes it (5 of 5; live 0 of 5) or makes it private. `claim` clears the key on the newest version only (skribl/moving.py:141).
   (olddoor.py, oldkey.py, again.py)

3. **Six switches say "resting" (503) when the post has just gone.** The eye, who can draw back, quote or comment, take my drawing out, hide a draw-back (posts.py:2526 to 2737) write the row without taking it, so they now wait for the Delete and find nothing. Juno hides Kit's draw-back as he deletes it: 28 of 40 (live 0). She takes her drawing out of Zoe's quote: 15 of 25 (live 0). Beside Back to your Studio: 11 of 28 (live 0). The true answer is "gone". (others.py, switches.py, switches2.py)

4. **Deleting an account is a 500** when one of its drawings in no post is being deleted in another tab. `take_newest` raises SkriblNotFound (deletion.py:270) and `delete_author` doesn't expect it (skribl/leaving.py:55). Nothing goes. Held 3 of 3 (live 0 of 3); through its page 7 of 32 (live 3 of 32). (leave1.py, leaveroute.py)

5. **Small waits.** Juno deleting her post waits for all of Zoe's 6 MB save to a post that quotes it: 0.23 s (live 0.05). A play beside a 3 MB save: 0.14 s (live 0.09). (switches2.py, playwait.py)

## STILL THERE (the same on live)

6. **"Kept whole is itself" leaves up what was taken down.** Kit draws back, Juno changes her drawing, a stranger reports it from a page open since before. The admin's card is the old version; Take it down says "down"; the changed drawing still plays for anybody, 5 of 5. (With no draw-back, the change mends this.) Delete by the earlier id: 200, the changed one is up, and the one Kit answered is gone, 5 of 5. deletion.py:249; verify_atonce.py:512 holds it as right. (admin2.py, again.py)

7. **Left behind, held:**
   - A new post as its maker's account goes: the drawing opens for anybody, its maker gone. 3 of 3.
   - A drawn comment as its post goes: its drawing stays up; its maker can still delete it. 3 of 3. (after.py)
   - A drawing changed by its key as it is brought into an account: "1 came along", and it isn't there. 4 of 8 (live 8 of 8). (claims.py)
   - The art fill at a start, beside Delete: a post with no drawing, 4 of 8 (live 8 of 8). `adopt` (social/art.py:74) lacks the look `_post_older` got. (misc.py)
   - Two faces at once: one left, 3 of 3. (misc.py)

## THE CHECKS

8. verify_atonce.py stayed 21 of 21 green with all of these broken at once in a copy: hearts, comments and quotes waiting for a whole save (docs/SOCIAL-SITE.md:9410 says they don't); draw-backs one at a time; `leaving`'s FOR UPDATE gone; Describe it holding the row for a slow phone; one viewer counted twice. No row has findings 1, 3 or 4.

## LOOKED HARD, FOUND NOTHING

- Save with Studio: the change was missed by the draft 0 of 26 (live 20 of 25). Save with Delete: strays 0 of 46 (live 16). Plays: total and Hot agree 44 of 44 (live 1 of 45).
- Three and five at once, 405 goes: no saved change lost, nothing taken down left up.
- Hearts, comments, quotes and pages wait for nobody beside a held save.
- The deploy's minute: 154 writes, none refused.
- One tab, 6 MB song, both databases: about as fast or faster, no more memory. SQLite's crowds: as live.

## DID NOT LOOK AT

A browser, or what a 503 says on screen; letters; media on S3; several gunicorn workers; verify_atonce unbroken (not run); other hosts.
