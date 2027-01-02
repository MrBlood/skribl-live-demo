# The songs' button, read cold a third time (Jan 1, 8:27 to 9:27 PM MST)

`cal/songs-in` at d09b98b2, by a helper given the code and what it is for, and not the reasoning. Its scripts are beside this (`pg.sh`, then `mk.py`; `two.py` makes the moved site; the breaks are `breaks.py`; `LIVE` in `rig.py` wants a worktree of main beside the branch's).

NOTHING LOSES, SILENCES, DOUBLES OR LEAKS A SONG, A DRAWING OR A CHANGE. Three things, and two rows.

## MENDED THE SAME NIGHT (on `cal/songs-in`): 1, 2 and 3 below, the two rows that went red by themselves, and every sentence under "Sentences that aren't so"; with their rows (`verify_songsonce` 14, 15 and 16) and nine breaks, each red. What is pinned of the list of breaks: `!j.waits &&`, asked only once, `goes = 0`, the first sweep's answer.

LEFT: the other breaks on that list, each wanting a row or a reason; and A FOURTH READING, of `git diff d09b98b2 origin/cal/songs-in -- skribl social`.

## What it found, and what Cal would do about each

1. **A button that never ends, and says what isn't so.** One drawing larger than the room under it (20.9 MB, 31 empty): its new copy goes to the end of the file again, hundreds of drawings are written again at every press, and it says "The database had it in use just now". Only a drawing of about 20 MB or more can do it; songs moved out, Blooby very likely has none. `forever.py`.
   *Mend:* `_spare` reads the largest drawing too (`max(pg_column_size)`), and `_near` is true where less is empty than that one takes: it has nowhere to go, so this is as near as it comes. `room_taken()`'s "empty" says how much of it could go back (`to_give`: 0 there, and on SQLite), and `social/running.py` `spare()` asks that, so the line doesn't stand for what can't be had.
2. **Each press with something open since before adds up to 16 MB, and leaves it** (the next press after it is let go gives it all back). `pressopen.py`, `creep2.py`.
   *Mend:* ask after a sweep whether what was let go of is still there dead: `pg_stat_get_dead_tuples(reltoastrelid)` of skribl_posts (the drawings' pieces; PostgreSQL 15 and later say it at once; commit first, since a transaction keeps the count it read). More than a megabyte of pieces (500) after two more tries half a second apart is `waits`. Asked after the sweep a first press begins with, so where songs have just been moved past somebody's open look nothing at all is written; and the first batch is a megabyte, not sixteen.
3. **A play takes more memory once songs have moved**: four at once of a drawing with an 11.5 MB song, 442 MB against 367. `mem512.py`, `mem.py`. It is `with_songs` (`skribl/storage.py`), the first half's, live and unused until now.
   *Look:* whether the song can be put back into what is sent without the whole being held twice. If not, say what it costs and leave it.

**Two rows of part 15 go red by themselves** with four or five suites on one PostgreSQL ("one in somebody's hands for a moment…", "the room the songs left is given back…"; 8 runs in 140, 0 in 27 alone): another suite's open transaction holds back what a sweep may take. The page asks up to three times and the rows once: let them ask as the page does.

## Breaks nothing noticed (23 tried, parts 14 and 15 on PostgreSQL)

Pin the first one first. `running.js` 53: `!j.waits &&` dropped (three times the growth of 2); asked only once, never again. 54: `goes = 0` dropped. 51: `wrote =` for `wrote +=`. `room.py` 164: `not done or` dropped; the growth test dropped halfway. 181: `_sweep()`'s answer ignored at the very end. 173-174: no sweep before coming back to those passed by. 178: no `sleep(.05)`; 175: one try for eight (with the last drawing held 0.3 s the tree ends at 7.4 MB and each of these at 17.4: `kept_out_mid.py`). `storage.py` 497: the answer never kept, so the database is asked every time. `room.py` 70: 8 s for 5 s (trivial). On PostgreSQL alone nobody sees `running.js` 58 always saying "and the room they left is given back".

## Sentences that aren't so

INTEGRATION 2983 and `room.py` 97-98, "with nobody waiting": whoever plays, changes or takes back THAT drawing waits while it is written (2.4 s for one of 10.6 MB on a slow database). INTEGRATION 2987, `"waits"`: also when a VACUUM or an index being made has the table. INTEGRATION 687: the kinds leave out `empty`. SOCIAL-SITE 7826: `spare` also wants a quarter of what the drawings take. `running.js` 57, "had it in use just now": see 1. `running.js` 33, "This page has been open too long": also what you are told if signed out in another tab. `running.js` 47, "N songs stayed where they were": true as the moving ended. `room.py` 109, a sweep "after each go": not once `waits` is true.

## What held

1,400 changes and 1,000 plays with everybody at a few drawings, the songs' button and the room asked for three at a time, main's version beside it: every play had its song, every drawing was as last saved, no orphans, no deadlocks. The whole button on a slow database with people posting: longest wait 1.8 s, nothing refused; 26 s to move, 69 to give back. Two tabs pressing at once. The web server and the database killed at a dozen moments: all of it read back, song for song.

NOT DONE by it: parts 1 to 13, and the whole suite on the merged head.
