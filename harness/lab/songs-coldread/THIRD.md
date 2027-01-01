# Each song kept once, the first half: a cold read (Jan 1, 2:52 to 3:04 PM MST)

8408fa2e, PostgreSQL 16, nothing held open. Scripts beside this file, logs in `outs/`; `s.sh first <script>` runs one.

**I found no way to lose a song, to play a drawing silent, or to hear one that isn't yours, as it runs or with songs in the table. One thing to mend, and not on Blooby: a host whose pool is no larger than its threads waits 30 seconds at a Delete.**

## 1. Where the pool is small, letting a song go takes 30 seconds

`_let_go_is_in` opens its own connection in `after_commit` (skribl/storage.py:550, 561), and SQLAlchemy gives the session's back only after that. So each request holds one and wants a second.

- **Blooby's pool** (5 and 10 over, eight threads): eight Deletes at once took 0.24 s each, longest 0.32. 48 goes, all answered, no song left.
- **As many connections as threads, none over**: eight at once took 30.2 s each, 8 of 8, and a song stayed, with only the log's line to say so. Live has no such connection.
- With the keys set down in `after_commit`, and the question asked in `after_transaction_end` of the outermost transaction, when the connection is back: 0.26 s, no song left, and verify_songsonce still 41 of 41. Tried in a copy. (songpool.py)

Only a drawing whose song is in the table does this, so nothing on this version as it runs.

## 2. What verify_songsonce stays green over

41 of 41 with all three of these broken at once:

- A failure as the songs are let go reaches the person: a Delete that is done answers 500. No row makes `collect`'s connection fail, or asks a small pool.
- An iPhone's own recording (.m4a) is handed out as an mp3, and .weba the same. Every song in the suite is a WAV.
- A drawing with its song at the top, not on a page, is handed over with an address and no sound in it (skribl/describing.py:353).

No row takes a drawing whose song is in the table Back to your Studio, either. I did, and it is right (below).

## Looked hard, found nothing

- **One song, four people, one moment.** The last drawing with it deleted, sent to the Studio or given another song, as others post it, draw back on it, change theirs to it and play it. 63 goes: every drawing and draft had its song, nobody was handed one without it, no song was left, no 503. (songcrowd.py)
- **The last two drawings with one song**, taken back together (35 goes), or one taken back and one changed (23): no song left. Six people changing their own, others playing: 32 drawings, all right; 208 writes, none refused. (lasttwo.py, whole.py)
- **A song that can't be read as its drawing goes Back to your Studio**: refused, the post and the song still there. (unread.py)
- **The deploy's minute**, with the real chain: this version before its migration (the switch off and on), the version before and live beside it after, and put back over the empty table. Each posts a song, plays it, changes it and deletes it; `/healthz` 200. With a song there, the downgrade refuses and the song stays. (deploy2.py)
- **As it runs**, a 6 MB song: play 62 ms (69 without this), save 278 (286), Delete 27 (28); the same memory; one or two reads more. (cost.py)
- **Read:** who may hear (the association is asked each time, before a 304 too), the order of two songs, savepoints, a host that rolls back, the kinds validation lets in (each has an extension that reads back). 300 Deletes leave no listener behind.

## Did not look at

SQLite; letters, comments and faces with a song; the sweep's command; S3 and local stores; the second half beside this one; a browser.
