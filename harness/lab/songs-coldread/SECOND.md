# The second look, at the mends (Jan 1, 11:19 to 11:57 AM)

The same reader, given the mends of both halves (`cal/each-song-once` at 9f6a89bf, `cal/songs-in` at 930cf8e1) and its own crowds to run again. Its report as it
sent it; old numbers in brackets; "live" is f9ad7ba5. I MADE EACH HAPPEN, nothing held, unless marked read.

## NEW, WORST FIRST

1. **FIRST HALF: a saved change is destroyed.** The maker saves a change and, while it saves, presses Back to your Studio in another tab. That reads the old version into the draft without taking the row (social/posts.py:2224, drafts.py:615), then deletes. The delete waits for the save; `take_newest` (deletion.py:220, 260) follows to the version just saved and deletes it too. Both answer 200; the change is in no draft and no drawing. 20 of 53 within 50 ms; with a 3 MB song, pressed during the save, 25 of 27. Live lost none: it refused the save or left a stray drawing. Second half: 11 of 30. (studio.py, studio2.py)

2. **SECOND HALF: finding 1 is not gone.** Its `drop_media` still takes the row FOR UPDATE (songsin storage.py:606); the first half's doesn't. The save holds the row, a play being counted has its KEY SHARE and waits for the save, and this line waits for the play. Saves refused, no song anywhere, three plays: 8 of 17 [9 of 35]. Older drawing, one play: 2 of 22 [5 of 21]. Crowd: 5 of 302 [16 of 668]. Without that line, in my copy: 0 of 464. (editplay.py, whole.py)

3. **SECOND HALF: the last two go together and the song stays.** Two people take back the last two drawings with one song at once. `let_go` now asks who holds it before taking its row (storage.py:562; first half 558), and each sees the other's. 11 of 52; before the mend 0 of 49. It goes only when a drawing with a song is let go over an hour later. (lasttwo.py, lasttwo2.py)

4. **The crowd row (verify_songsonce.py:734) can't stay green.** Red in all four runs: three by 2 above, one by a play answered 302. With 2 mended, red three times in three by 302 alone, the right answer for a drawing just changed. And 464's "played" is `moves()`, which counts nothing, so no fixed row has a counted play beside a save.

5. **FIRST HALF, half mended: taken back and still there.** Save and Delete from two tabs: the delete reads the post, the save commits, and the old id is now "an earlier version, asked for as one" (deletion.py:242). Both answer 200, the post is gone, the changed drawing stays, and a stranger with its link opens it. 13 of 128; live 20 of 108. (editdel.py, leftover.py)

6. **FIRST HALF, small: a play beside a save waits for all of it**, though deletion.py:234 says not: counting updates the row (views.py:152). Median 0.11 s, live 0.05. That play is then lost to Hot: 43 of 47, live 15 of 47. (playwait.py, counted.py)

There before: a change refused with 400 keeps its new words (halfsaved.py).

## THE DEPLOY'S MINUTES (mixed.py)

- Live beside the first half: 634 writes, none refused, every drawing right from either.
- First beside second, also the way back: 2 of 367 refused (2 above), every drawing right.

## ORDINARY USE, FIRST HALF, NO SONG IN THE TABLE

Crowd: 0 of 315 refused. Each person in two tabs: 5 of 812, live 5 of 911. Nothing new but 1, 5 and 6.

## THE MENDS, NOTHING FOUND

Who was authorised (read). `lock_timeout`: put back in all six outcomes. The broad except: two million spoilt files, nothing escaped; it logs nothing (read). Five tries: one song, no leftovers. Weight: 24 MB handed out at most. `hold_author`: 14 accounts deleted under a crowd, none refused. Committing between songs: posts wait 0.1 s [2 s].

## THE NINE

1. First half gone; second half NOT (2 above). Two plays at once gone: 0 of 57 [4 of 37]. Account deletion gone: 0 of 38 [8 of 16].
2. Gone: refused, 400.
3. Gone.
4. Gone: odd ones play on, sound ones moved.
5. Gone: Home waits 0.1 s [2.6].
6. Gone: 0 of 22 [34 of 34]; 0 of 10 [10 of 10]; the sweep spares it. See 3 above.
7. As before, by design; now written down.
8. Gone.
9. Mended; see 4 above.
