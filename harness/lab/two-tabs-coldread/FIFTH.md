# Two places, read (Jan 1, 2:50 to 2:53 PM MST)

5ca54928, by reading; one thing made to happen, on PostgreSQL 16. **Nothing crosses in any of the three that doesn't on live too. Some people do wait who didn't on live, and only one of those waits could ever be noticed.**

1. **`hold_said`.**
   - *Crossing:* one, read only, and live has it. Two people who have commented on each other's posts leave in the same moment: each has already taken the comments on their own posts (social/accounts.py, `drop_post` before `hold_said` at 493) and wants the other's. Two accounts going in one instant; I'd leave it.
   - *Waiting:* made to happen (said.py). Somebody who had answered Zoe with a drawing in 60 conversations leaves, which takes 0.56 s. Ben, answering Zoe in any of those, waits 0.54 s (live 0.08). In a conversation they never spoke in: 0.07, as live. It is about 9 ms for each drawing of theirs, so some hundreds would be a few seconds, for the people in those conversations. Nobody is refused. It is the price of the order, and I'd keep it.

2. **An answer with `to="answer"`** (read, from PostgreSQL's own table of which locks go together).
   - Two answers at once: nobody waits. Beside a heart: nobody waits.
   - Beside a hide, or an admin's Take it down, of the comment answered or of the top one: they wait for each other; on live they don't.
   - Beside somebody taking back any comment in that conversation: the same; on live, only for the very comment answered.
   - Each wait is as long as the other's request: a moment, or as long as a drawn answer takes to be stored. No crossing: an answer takes the top one and then its own, as `retire` does, and a hide takes one row.

3. **`hold_hanging` before the draft**: no crossing. The post, what hangs on it, its drawing, then the drafts. Whoever quoted or drew back on it can't change theirs while the draft is made: about 0.3 s with a 6 MB song (by my earlier timings of that draft), where live waits only at the end. Putting `drop_post_hands` back in its old order is fine, since those rows are in hand by then.

Number 4 of my last report (an older drawing posted as its maker's account goes) is as it was: on paper, one person in two tabs.
