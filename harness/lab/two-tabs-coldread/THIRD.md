# The third look (Jan 1, 2:12 to 2:25 PM MST)

ec7ecb29, against 17eefec2 and live. PostgreSQL 16. Two people, one press each, nothing held open. Scripts beside this file, logs in `out3/`.

**One of the five mends is worse than live and than 17eefec2: number 1. It is one line to put right, tried in a copy. Number 2 is small: much better than 17eefec2, and about live's size. I found nothing else.**

## 1. A comment taken back, and the post it is on going, refuse each other. NEW

Kit takes back his comment on Juno's post as she deletes the post, or her account. A second's wait, then one of the two gets "resting" and nothing of theirs is done. Only where the comment carries something: bare ones are clean, which is why the scripts you ran were too.

| Refused, of 12 each | bare | a heart | a drawing | a name | a bookmark | a repost | a quote of it | an answer |
|---|---|---|---|---|---|---|---|---|
| the post's Delete | 0 | 2 | 8 | 2 | 10 | 6 | 8 | 0 |
| Juno's account | 0 | 5 | 9 | 6 | 4 | 6 | 5 | 0 |

Back to your Studio: 3 of 96. 17eefec2: 0 of 288. Live: 0 of 288.

Why: `retire` takes the comment's row first now (social/comments.py:710), then its drawing, names, hearts and the rest. `_drop` (662 to 677), which a post's Delete and an account use, still takes those first and the comment's row last. With `hold_comments(<the ids>, to="take")` as the first thing `_drop` does: 0 of 192. (carried.py)

## 2. Somebody who quoted a post and then drew back on it leaves, as Juno deletes that post

Refused 7 of 80 beside Delete, 0 of 80 beside Back to your Studio. Live: 0 and 2. 17eefec2: 13 and 11. `drop_post` takes the draw-backs and then the quotes (social/posts.py:2917, 2918); `delete_person` takes them all by age (social/accounts.py:481), and the quote is the older. With everything that hangs on the post taken in one go, oldest first, before those two lines: 0 of 160. (several2.py)

## Looked hard, found nothing

- **Conversations five deep**, four to six presses at once (taken back by their authors, removed by the post's maker, answered with drawings, hearted, kept, quoted, hidden): 115 goes. No answer was told it was up when it wasn't, and no drawing was left. Live, in 59 goes: 3 untrue answers and 3 drawings left. One 503 in the 115: hiding a comment as it is removed; live does that too. (thread.py)
- **The same with the post or an account going**: 37 goes, no drawing left (live 11 of 39). What was refused was number 1, or an answer to somebody who was leaving, as on live.
- **Three people with nine quotes and draw-backs on one post**, as it goes by Delete, Studio or Juno's account: six changing theirs at once, six taking theirs back, two more drawing back and one quoting. 72 goes, nobody refused (live 8). (several.py)
- **The key**: first link and key take all of it back, 5 of 5; once it is in an account, refused 5 of 5 on either id. (savedkey.py, again.py)
- **Wrap it again by the earlier address**, in a real browser: the wrap is on the drawing as it is now, drawn back on or not. Live: it isn't. (wraptab3.py)

A correction to my second report's number 5: that script pressed Save without moving the slider, so it showed where the save went, not that a wrap was missing. Asked properly here, the answer is the same.

## Did not look at

Letters; `reedit.js` in a browser (read only); SQLite; verify_atonce was not run. It should have a row for number 1: a comment that carries a heart and a drawing, taken back as its post goes.
