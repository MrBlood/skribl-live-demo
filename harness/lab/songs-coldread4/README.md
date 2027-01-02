# The songs' button, read cold a fourth time (Jan 1, 10:33 to 11:11 PM MST)

`cal/songs-in` at b47eabbc: what was mended after the third reading. Scripts beside this. NOTHING LOST, SILENCED, DOUBLED OR LEAKED. Two faults in the mend itself (`_stuck`, skribl/room.py), one older gap it doesn't close, two small ones. NOT MENDED: the next session's first work.

## (a) What can go wrong

A1. MADE TO HAPPEN, on Blooby's own settings: THE BUTTON STOPS AND SAYS "The database had it in use just now" WHEN NOBODY HAS. `_stuck` asks `pg_stat_get_dead_tuples`, and that is not only what VACUUM had to leave: every pooled connection hands in its own dead rows late (a second, or ten when idle), after VACUUM has set the count to 0. 8 threads, a pool of 5, a 175 MB table holding 67, people ONLY PLAYING: five people, 3 of 11 presses stopped halfway with 31 to 50 MB left; two people, 1 of 8; the version before (d09b98b2), 0 of 5. In all of them VACUUM itself had left 0 (`e16.py`). Nobody there at all and a pool of 10: 3 of 6 and 2 of 4 (`e3.py`); a pool of 5: 0 of 22. Same cause, slower: an idle session that has read a drawing, 72 s before and 144 now (`e13.py`).
  WITH VACUUM'S OWN NUMBER ("N are dead but not yet removable", VERBOSE): 0 of 5 stopped, and something really open was still found (2 written, then 0, 0). THAT IS THE MEND: `_sweep` runs VACUUM (VERBOSE, INDEX_CLEANUP ON) and reads the notice for the table of pieces off the connection, and nothing asks the statistics.
  The suite's rows ask again when they meet `waits`, so none of them can catch this: one has to count presses that stop with nobody there.
A2. MADE TO HAPPEN, hosts only: `_stuck` sweeps again (room.py 108) while the session still holds the connection it read the count on. A pool of 1, no overflow, something open since before: 30 s, then SQLAlchemy's TimeoutError, which `_sweep` doesn't catch, so a 500 (`e18.py`). Blooby's (5 + 10, 8 threads) is not reached. Goes with the count; or a commit() before it.
A3. MADE TO HAPPEN, far from Blooby's size: DRAWINGS UNDER 2 KB are kept in the row itself, and a row written again stays in its own page, so the end never comes free. 28,000 of 1.5 KB, three in four taken back: every press writes 21,000 times and gives back nothing, and the line stays for good (`e7.py`). `_stuck` doesn't see them either.
A4. MADE TO HAPPEN, small: a 23.5 MB drawing at the FRONT, 22 MB empty behind it: "nothing to give", where the ten small ones at the end, written by hand, gave 22.6 back (`e6.py front`). Between 20 MB and the largest drawing's size only.
A5. MEASURED: the whole button on a 297 MB database writes 458 MB to PostgreSQL's log in ten seconds (`e11.py`). No document says so.

## (b) Breaks nothing notices (49 made, 21 green in 14, 15, 16; `brk.py`)

room.py 92 `2 * most`, `most // 2` (part 15 only); 97 STUCK = 1; 105 asked 40 times; 107-109 no rest, not swept again, kept out as it sweeps again; 177, 191, 193 the first limit 2 MB or a tenth of one, kept at every asking, never let go of (4 MB is red); 192 kept out halfway, grown halfway, not told; 193 how near is not asked again; 210 `_stuck` dropped, kept out, grown, not told (GROWTH IS ALL THAT STOPS A3, and no row holds it). running.py 185 a half for a quarter. running.js 57 "as much room as it could give" with songs left behind: no row reads it. describing.py 363 one song that is gone stops the rest being put back (`break`).

## (c) Sentences that aren't so

room.py 101-102 (the count is what VACUUM left: see A1); 136 "something open ANYWHERE" (an id held in another database, nobody reading ours, holds nothing back); 141-142 and INTEGRATION 2993-2994 "after a megabyte, no more" (the first drawing is written whatever its size); 169 "nothing at all is written" (A3). running.py 180-181, room.py 90-91 and 231-232 "stands at the end", "nowhere to go but the end": where it stands is never asked (A4). INTEGRATION 2989 "two seconds, for one of ten megabytes": 2.7 to 2.9 on a tenth of a processor, 6.5 for one of 23.5. The page's "The database had it in use" (A1), and "as much as it could give just now ... try again later" (A3: it never will).

## (d) What held

Every drawing the same to the letter: 23 shapes of table, three presses each, none never done. The database killed 4 times, the web process 5. Something open since before, a backup's look, one that opens halfway: nothing written at later presses, and once let go of all of it comes back. Two at once; people posting, changing, deleting: nobody refused. A tenth of a processor with people playing: 6 of 6 finished. 12,000 odd payloads handed out the same as before (`e10.py`).

NOT DONE: PostgreSQL 14 or older; a real small disk; a browser beyond part 14; parts 1 to 13.
