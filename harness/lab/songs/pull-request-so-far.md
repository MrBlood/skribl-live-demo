**For whoever runs Blooby:** one line more on Running Blooby's Room card, "Older songs: 75 drawings each hold a copy of their own", with a button, **Keep once**. It moves each older song where songs are kept once, a few at a time, saying how it goes; then it gives the room the copies took back to the disk; and then the line is gone. On a site like this one it takes about twenty minutes, nearly all of it resting. **Nobody is shut out while it works.** The big number goes up a little first and then down, by something like a hundred megabytes.

**For everybody else, nothing.** A drawing is handed out as it always was, its song in it. A new song is kept once from the moment this is in, and an older one the first time somebody plays it.

(The owner's "Yes", Jan 1: "Shall I make Blooby keep each song once, right after drawing back on a Bloob?" and, to the button, "Yes to both". The first half, somewhere to keep them, has been live since Jan 1, 3:52 PM: #1674.)

**How.** `SKRIBL_SONGS_ONCE` is on where nobody says anything (`app.py`). `skribl/storage.py`: `put_away` (as one is played, after the answer is made, its row taken and read again first, and never a wait), `put_songs_away` (the button's first part), `wants_rest`. `skribl/room.py`: `give_room_back` (each drawing written again as it is, by the database itself, a few at a time, with plain VACUUMs between), `room_taken()`'s `"to_give"`. `social/running.py` and `social/static/running.js`. Three seams for a host, in INTEGRATION.

**Never back past the first half (#1674) once a song is in the table.** An older version than that plays a moved song silent, and a change saved there loses it. The way back is `SKRIBL_SONGS_ONCE=0`, or #1674 or anything after it. INTEGRATION says so.

**Read cold, @@READINGS@@**, by a helper given the code and what it is for and none of the reasons. No reading found a way to lose, silence, double or leak a song or a drawing. What they did find is in DECISIONS.md, each mended and each with its row. The worst of it was found last: all at once, the button wrote some 600 MB into PostgreSQL's own log, on the same disk as the drawings, and on a disk of one gigabyte that stopped the database, six seconds after it was pressed. **It rests as it goes now**: the same site on the same disk, every song moved and the room given back in twenty minutes, and never with less than 358 MB free.

**Rehearsed.** @@REHEARSED@@

**Checks.** `verify_songsonce` @@SONGS@@ on PostgreSQL and @@SONGSLITE@@ on SQLite (parts 11 to 18 are new: 17 asks what the giving back decides, a thing at a time, of a database that says what it is told to). @@BREAKS@@ breaks, each red. `verify_atonce` @@ATONCE@@ (the button beside each of seven things somebody else may be doing to the same drawing). The whole battery on the branch: @@BATTERY@@

**Not tested here:** the real site's own database, and a real iPhone.

🩸 Built with help from Cal.

🤖 Generated with [Claude Code](https://claude.com/claude-code)

https://claude.ai/code/session_01J7dGLoZ49vCVuMgcYA5zUk
