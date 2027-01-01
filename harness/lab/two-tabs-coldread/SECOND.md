# The mends, read cold (Jan 1, 1:38 to 1:58 PM MST)

**My findings 1 to 4, 6 and 7 are closed, but the mend brought in one that is worse than what it mended: number 1 below. I would not put it up with that in it.**

17eefec2, against live (6b66355a) and 0cf7440f. PostgreSQL 16. All made to happen; nothing held open unless it says "held". Scripts: /tmp/claude-0/s/530479438032/scratchpad/coldread, logs in its `out2/`.

## WORSE THAN LIVE

1. **Juno's Delete and Zoe's Edit refuse each other.** (New with the mends.) Juno deletes her post, or sends it Back to her Studio, as Zoe changes the words of her post that quotes it, or Kit the words of his draw-back on it. A second's wait, then one of them gets "resting", and nothing of theirs is done.

   | Refused, of 24 | Zoe, words | Zoe, words and drawing | Kit, words |
   |---|---|---|---|
   | Delete | 13 | 11 | 15 |
   | Back to your Studio | 20 | 23 | 18 |

   With a 6 MB song in Juno's post and the edit pressed within a quarter second: Zoe refused 14 of 14. Live 0 of 144, and 0 of 14 with the song; 0cf7440f 0 of 72. An account going in a crowd with such an edit: refused 11 of 36 (live 0 of 48).
   Why, as I read it: "take" is FOR UPDATE from the start now (social/posts.py:2842, 2912). `post_edit` writes Zoe's row twice (2423, then 2426), and PostgreSQL checks a row's keys again on a second write in one transaction. So her second write asks for Juno's row, while Juno waits for hers. With the words and the time in one write, in a copy: 0 of 72. Any second write to a row that names a post meets the same thing. (editquote.py, editquote6.py, who.py)

2. **Somebody leaves as Kit deletes an old draw-back.** His draw-back is on something of hers that is gone already, and she had hearted it and commented on it. Refused 14 of 24: his Delete 10, her account 4. 0cf7440f 9 of 16, live 0 of 24. His Delete has his post and wants her heart and comment; she has those, and wants his post last, as her own row goes (social/accounts.py:567; `drawn_on_owner_id` is SET NULL, social/models.py:578). With the original still there it is the other way: live 4 of 6, now 0 of 7. Taking every post that names her first might close both (not tried). (goneorig.py, leavesweep.py)

3. **Your own key no longer takes your drawing down by the link you saved.** No account; the drawing was changed since with its key. First link and key: 404, 5 of 5, and that link still opens it. 0cf7440f deleted it (its own suite's row). Live says 204: the link dies, the changed drawing stays up. "Use a delete key" would say "That key does not open that Skribl — or it is already gone", and the Library "the key may not match": both drop the new words (skribl/static/lib/recoverykey.js:335, postedui.js:229, 768; read). Skribl's own pages only: Blooby's `/library` goes to the Studio. A key that fits the newest could be let on: `in_hand` asks that again anyway. (savedkey.py)

4. **Small: waits, and yeses that aren't.** Back to your Studio holds the post while the draft is made, so a heart, a repost or a bookmark waits 0.3 s with a 6 MB song (live 0.04). Then a repost, a bookmark and "stop hearing about it" say done, 6 of 6 each, and nothing was: the refusal is read as "already" (social/reposts.py:586, 600). (puton.py)

## TOLD "IT HAS CHANGED" WHERE IT SHOULD WORK

5. **Wrap it again, opened by the earlier id.** In a real browser the Pad loads the drawing as it is now; Save the wrap says "Open it again first", and opening it again says so again, 2 of 2. rewrap.js:23 and 84 save to the address's id, not the answer's. Drawn back on, the Pad shows the old drawing. Live says saved, and it isn't on the drawing. (wraptab.py, wraptab2.py)

## STILL OPEN (the same on live), held

6. **Not all of theirs goes along.** Three things name no row of the person's, so leaving doesn't wait for them: posting from Skribl's own Pad (`POST /api/skribls`; the drawing opens for anybody), bringing a drawing in with its key (the same, its key cleared: skribl/moving.py:148), and a draft (private). Each 2 of 2. (leftover2.py)
7. **A drawn answer to a comment being taken back**: told 200, then gone with it, and its drawing stays up in no place. 3 of 3. (leftover2.py)

## CLOSED

My 1: 0 of 90, held 0 of 4. 2: old door and old key refused 5 of 5, the drawing there. 3: no 503 in 211 goes. 4: 24 of 24 accounts gone. 6: the admin's card is the post, and nothing plays after. 7: post, drawn comment, claim and art fill all right.

## verify_atonce.py

Unbroken, 34 of 34, with 1, 2, 6 and 7 in the tree. Part 5 presses Delete beside Delete, never an edit of the post that hangs; its account has hearted nothing of anybody's, and no original is gone.

## LOOKED HARD, FOUND NOTHING

- 140 pairs of presses on two posts that hang together, 173 goes: only 1.
- Comments taken back beside a Delete: 0 of 96. Hearts, comments, quotes beside a save: nobody waits.
- An older drawing played between two changes: nobody refused (held, 8 of 8).
- A play beside a 3 MB save: 0.13 s (live 0.11). Nobody else's drawing was reachable.

## DID NOT LOOK AT

Letters, SQLite, the deploy's minute, media by address, several workers; no breaks made in the new rows.
