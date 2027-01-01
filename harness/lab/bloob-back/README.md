How "Drawing back on a Bloob" was filmed and broken (Jan 1; https://claude.ai/artifact/93wgRZBaQuax5dThYDi85S).

A practice site first (`harness/tools/practice_site.py DIR 5002 --dressed`), and a copy of it for each tree served (`mine.sh FOLDER PORT [TREE]`). Its `STATE.json` and
`site.json` are the keys to its practice accounts, so that folder is never in the repository.

- `seed.py`, `answer.py`: the Bloobs and the answer the pictures are of. `kit.py`: a phone and a computer, signed in as somebody of the practice site.
- `film.py phone light|dark`: the real app, the finger drawn on. `stills.py`, `homes.py`, `press.py`: what lies under the pen on each, and how each waits on Home.
- `page.html`: the page the owner was shown. `pagelook.py`: the page itself, at a phone's text size.
- `hold.py`, `recs.py`: real records written out by the server and by the page, held together (now verify_bloobback 1).
- `breaks_list.py` writes the forty-five breaks, `breaks.py <worker> <of>` makes each in a tree of its own and says which rows went red. `hand.py`: the two that would take all of a
  machine's memory, asked under a cap (`ulimit -v`).
- `shapes.py pad|flip`: the shape and the size a one-sided paper starts in at 48 windows, two trees side by side (the folder tab's piece).
- `songs.py`: how often one song is kept, and how much of it is sent with a drawing (for the question of keeping each once).
- `endpics.py now|then`, `page-end.html`: WHEN A BLOOB FINISHES (https://claude.ai/artifact/32U9SV6BKkoo9u16otyyZy); its code is the branch `cal/bloob-end`.

EACH SONG KEPT ONCE (FUTURE.md 6bq; the branches `cal/each-song-once` and `cal/songs-in`).
- `wayback.py TREE1 TREE2`: the first step, the second started in its place, back to the first, and on again, on one database: every drawing's song still there? Run it on both kinds
  (`DATABASE_URL`) before the second goes in.
- `giveback.py TREE`: thirty older drawings with five songs moved, and the room given back: how long, and how large before and after.
- `songs_seed.py FOLDER TREE HOW_MANY`: older drawings with their songs inside them, on a practice site; `roompics.py` takes the Room card's pictures (`page-songs.html`:
  https://claude.ai/artifact/ChgQRmYF8idPs8fVdHvgq2).
- `songs_pg.json`, `in.json`: the breaks of its two steps, for `breaks.py <worker> <of> verify_songsonce.py SONGSONCE_ONLY <list>` (`REPO`: the tree they are made from; a PostgreSQL in `DATABASE_URL`).

LOOKING AT PHONES (Jan 1, noon; each has this session's paths in it, so set them first).
- `pages_wide.py TREE`: every page of the site on a phone, one post with six draw-backs: is any wider than the phone? `strip.py TREE`: one to five draw-backs, and how wide the post's page gets.
- `narrow.py`: a drawing's end and a Bloob's on phones 375, 360 and 320 across. `endfilm.py`: the last second of a Bloob, frame by frame.
- `early.py BASE`: the rainbow pressed while its drawer is still rising, on four phones: how large is the flower?
