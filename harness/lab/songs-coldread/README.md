# Each song kept once: the cold read, whole (Jan 1, 10:04 to 10:46 AM)

(This is the first reading, Jan 1, 10:04 to 10:46 AM. SECOND.md: of its mends, 11:19 to 11:57. THIRD.md: 2:52 to 3:04 PM, of where "who still has this song?" is asked now: no way to lose one. Its scripts, songpool, songcrowd, unread, deploy2 and cost, run on `../two-tabs-coldread/kit.py`.)

A helper was given the two branches (`cal/each-song-once` at 7d69775d, the first step; `cal/songs-in` at c9bf8de4, the second), what the
change is for, and none of Cal's reasons for how it was made. What follows is its report as it sent it. Its lines are `songsin`'s (the
second step's tree), unless it says `songs/`. Its scripts are here: `lab.py` is what the others stand on (`TREE` names the tree, `DATABASE_URL`
a PostgreSQL; `os.chdir` and the default tree in it are this session's paths, so set them first).

Lines are songsin's. Scripts: /tmp/claude-0/s/642407649465/scratchpad/coldread. PostgreSQL 16, ordinary requests, nothing held open unless said.

## THE SECOND STEP BRINGS IN

1. **Saves, deletes and new posts are refused because somebody pressed play** (503; nothing lost, press again). MADE IT HAPPEN (editplay.py, plays.py, whole.py, acct.py). Deadlocks, three cycles:
- An edit takes the song, then the drawing (creation.py:827, 860). A play takes the drawing, then the song (routes.py:1987, storage.py:603). Older drawing, song unchanged, one play within 0.3 s of the save: 5 of 21 saves refused.
- The FOR UPDATEs (storage.py:580, 603) collide with the KEY SHARE lock a counted play takes (views.py:138-153). That hits every drawing, song or none, for good: 9 of 35 saves refused with three plays within 20 ms. Two first plays of one older drawing: both wait a second, one goes uncounted (4 of 37).
- The button holds songs across drawings for 2 s and more; bystanders posting the same song were cancelled.

Six people each changing only their own, others playing, the button pressed: 16 of 668 writes refused. Before the change 0 of 315; first step 0 of 184. An account deletion was refused whole 8 times in 16 (two drawings sharing a song, the older being played).

2. **One 200 KB save makes a drawing the server can't hand out without falling over.** Edit your own drawing and name its song's address (`/media/<sha256>.wav`) on 100 pages; 200 are allowed. `_carried_media` (creation.py:722) never counts slots, and `with_songs` (describing.py:324) fills each. One signed-out GET, 3 MB song: a 400 MB answer, memory 142 to 1290 MB. By `/p/<id>/edit`, or with no account by `PUT /api/skribls/<id>` where that is open. Refused before. MADE IT HAPPEN (bomb.py, bomb2.py).

3. **A recording's own details go out again.** `put_away` moves the song of a pre-v321 drawing unstripped (storage.py:607); `read_payload` strips first and puts the song back after (describing.py:301-307). After one play, anybody pressing Draw back (`/p/<id>/drawback`) is sent the MP3's tags; before it, not. MADE IT HAPPEN with a planted row (strip.py).

4. **One odd older song goes silent, or stops the button.** As I read it, only rows older than today's checks can be so. MADE IT HAPPEN with planted rows (odd.py, odd2.py, tabs3.py); all played before.
- Malformed base64: not a database error, so storage.py:612 misses it. The drawing is a 500 at every play, and the button's request rolls back: "It stopped with 0 songs moved" at every press, six sound ones unmoved.
- A kind outside `_EXT` (audio/3gpp): kept as `.bin` (storage.py:157), which KEY_RE refuses to read back (describing.py:356). Heard once, silent after.

5. **The room has one chance to be given back.** It is asked only when `left` is 0 (running.js:47), and the button exists only while songs are inside (running.html:112). If the table is busy for 3 s just then, one drawing can't be moved, or plays moved the last ones, nothing on the page can ever shrink the database. Busy: 57 MB kept, 40 of it empty, no button after a reload; somebody's Home hung 2.6 s meanwhile. MADE IT HAPPEN, a read held open (once.py, tabs3.py).

## IN THE FIRST STEP'S CODE, HARMFUL ONCE THE SECOND RUNS

6. **Songs nobody holds, kept for ever** (not audible; nothing sweeps).
- The deploy's minute: the second step plays an older drawing as the first deletes it. The first's `drop_media` takes no row lock (songs/skribl/storage.py:576), reads no keys, and leaves the song: 34 of 34 within 50 ms. The step that goes out first needs the mend. MADE IT HAPPEN (deploy.py).
- Two posts at once under one Idempotency-Key with different songs: the loser's 409 (routes.py:1288) is committed (app.py:623), song and all: 10 of 10. MADE IT HAPPEN (race_key.py).
- `skribl.sweep --delete`, which would collect them, deleted a song somebody was posting: the claim that guards it is skipped (creation.py:525, storage.py:554). MADE IT HAPPEN, the post held open (sweep.py).

7. **Going back past the first step**, once any song is in the table: the older version starts without a word, moved songs are silent, a save with the song is a 400, and one without it loses it. MADE IT HAPPEN (back.py).

8. `skribl.mediareport` calls these songs "stored outside this database" (mediareport.py:185). MADE IT HAPPEN.

## CHECKS (verify_songsonce.py)

9. Each tried or read:
- :320 ends `or not room`, and `room_taken()` answers [] on any error. It passed with the Room card broken and its first claim false. MADE IT HAPPEN.
- :8 promises "one taken down"; no row asks. I let anybody hear withheld songs: still green (part 13 not run). MADE IT HAPPEN.
- :151's refusal comes before anything is put; the late one (409) is unasked.
- :433's first player is a bare `put_away`, :438's edit has no song, and every client is 127.0.0.1, so finding 1 cannot show.
- :509's "stopped halfway" is the test's own fake answer.
- :183 and :399 are literal `True` on SQLite.

## LOOKED HARD, FOUND NOTHING

- Who may hear: `/media` answered as the drawing's own address did, for four people, over open, private, withheld, maker taken down, a letter's.
- Loss of ordinary songs: after both crowds every drawing had its maker's last song. Two tabs, and the button against a delete or an edit: right.
- Memory: a 12 MB song's first play +106 MB (was +76).

There before both: editing and deleting one drawing at once can deadlock.
