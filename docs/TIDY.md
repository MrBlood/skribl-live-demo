# Tidy, before a new session

The Pad keeps every point of a drawing with its time, so it can be watched
again exactly as it was made. A session deserves the same. What the owner
said, what was tried, what was measured and what was learned are only kept
if they are written down where the next session reads. The conversation and
the container both go. Tidying is that writing down, and leaving each place
true.

It is not a sweep, and it has no score. It means looking in the few places
where things get lost or go stale, putting each one right, and stopping
(WORKING-AGREEMENTS.md, *Decluttering has a stopping condition*). A history
doc is not mess if it says at its top that it is history. "Load-bearing" and
"reason unknown" are answers too. Done well it takes half an hour, and the
next session starts already knowing.

The owner asked for it on Dec 19, after a long day: "Clean as thoroughly as
possible ... Anticipate what might get lost and articulate it." This page
was written from that evening's tidy, and from what it found.

## What can be lost, and what keeps it

Each item says where the thing lives while the session runs, then the move
that keeps it.

1. **The owner's words.** They live in the chat: a yes, an idea, a "Probably",
   a question answered with a question. Keep them in DECISIONS.md, whole and
   dated in Mountain Time. An idea goes in FUTURE.md, kept on one line as
   typed so it can be quoted from that line. Words about the mission also go
   in MISSION.md, and its count goes up by one (WORKING-AGREEMENTS repeats the
   count).
2. **What a mock taught.** This lives in the scratchpad and in the private
   artifact. It covers the measures, the near-misses and why a pick changed
   before it was asked (BloobToob's two did). Keep these in the decision
   entry, with the artifact's link. The artifact stays; the numbers that
   moved the picks go in the entry's words.
3. **Work not yet merged.** It lives in uncommitted edits, a branch ahead of
   main, an open pull request, a worktree, a stash. Commit and push, open or
   merge the pull request, reset the session branch to main after each merge
   (force-with-lease), and remove worktrees. Never stash: see
   WORKING-AGREEMENTS, *NEVER `git checkout` OR `git stash`*.
4. **A run that has not reported.** This means main's run after the last
   merge, or a battery part way through. Read every job before calling main
   green. If it can't be read in time, the handoff says "not read" and makes
   reading it the next session's first job.
5. **Things still running.** These are servers you started, background
   loops, the hourly check-in, scratch worktrees. Stop what you started.
   Delete the check-in once the owner has been told. An older session's
   disabled scheduled task is not yours: leave it, and say it is there.
6. **The scratchpad.** It holds scripts that took real time: a mock's site
   builder, calibration breaks, a measuring script. It goes with the
   container. Anything worth keeping is written into the handoff's LEARNED as
   a recipe, with the few calls that matter. If it is a real tool, put it in
   `harness/tools/` with its line in `harness/tools/README.md`. Let the rest
   go.
7. **Questions open to the owner.** That is anything asked and not answered,
   or answered with a question. Keep it in the handoff, in plain words with
   its default, so the next session asks it again rather than guessing.
   WHOLE, EACH TIME: on Jan 1 four handoffs in a row had named five small
   questions "each with its default", and the defaults were only in the fifth.
8. **How a check was proven.** Which breaks turned which rows red lives in
   the session. Keep it in the decision entry: the breaks, one line each.
9. **What only a real phone can confirm.** Keep it in
   `docs/DEVICE-CHECKLIST.md`: a line for each new thing, written as an
   action and what should happen.
10. **Something said wrong.** Correct it where it was said, the same day. Say
    that it was corrected and why. A pull request's description can be
    edited after it merges.

## Where mess gathers

Ordered by how much the Dec 19 tidy found in each place.

1. **Prose that speaks in the present tense.** A list that a newer place has
   replaced keeps saying it is the list. START-HERE's "Known-open" still
   pointed at the seals' "Still open" after FUTURE.md 6ay became the order of
   work. Its live-demo section knew nothing of blooby.app or the lock.
   FUTURE.md's header sent readers to START-HERE for the order. A document
   about a world that ended (SKRIBLS-NET.md, after "blooby.app only") read
   like a plan. Check each doc that says what is current against the newest
   Handoff and 6ay. A doc of history says so in its first lines.
2. **Snapshots that look current.** A handoff kept in its own file
   (NEXT-SESSION.md, three weeks old). A generated table not made again
   (COLOR-TOKENS.md, Nov 28 to Dec 19). A number typed into prose: verify_docs
   refuses assertion counts, but byte budgets and targets drift the same way.
   Point to the live source, or regenerate it with its own tool.
3. **What a removed feature leaves behind.** Its stylesheet rules, the
   comments that describe it, the test rows that held it (the BloobToob
   chip's enamel row), the doc lines that name it. Search for the removed
   thing's names (classes, macros, words), and run the dead-class scan below.
4. **The record's own mistakes.** An entry that says something wrong because
   the evidence was misread. A shallow checkout makes every file look new in
   its oldest commit; on Dec 19 that read as "a file came back by mistake",
   and it had not. Before judging age from history, run `git rev-parse
   --is-shallow-repository`, then `git fetch --deepen=2000 origin main`.
   And a doc that is replaced takes its line numbers with it: replacing
   NEXT-SESSION.md broke two of MISSION.md's sources (it cites `file:line`)
   and a suite's comment, until each was pointed at the version it meant.
   And an entry is ADDED, so what a branch does to the old ones is nothing:
   `git diff --numstat origin/main...HEAD -- DECISIONS.md` takes out no line
   (Dec 28: a link put in for the word ADDRESS, over the whole file, had
   changed 27 old lines, and it was seen only at the merge).
5. **Outside the tree.** Branches on GitHub (merged ones are the owner's to
   delete, Y6: a session cannot, its connection refuses it, so it is never
   offered). Scheduled tasks. Temporary databases and suite folders in
   /tmp. `__pycache__`. The scratchpad. These are small, but they tell the
   next session that something might still be in flight.

What the Dec 19 tidy looked for and did not find: files nothing refers to
(every static file, template and tool is named somewhere; the 228 that are
not named are How it works' clips, found by pattern), and dead rules beyond
three. Those reviews stopped there.

## The procedure

About half an hour. In order.

1. **Main.** Read the newest run on main, every job, and name any red the
   way WORKING-AGREEMENTS says (a shard's `verify_x.py: FAIL` lines; a
   measuring suite runs once more alone).
2. **Nothing in flight.** `git status` is clean. The session branch equals
   main. `git worktree list` shows one. `git stash list` is empty. None of
   your pull requests is open. No server of yours is running
   (`pgrep -af "flask --app app run"`). Your check-in is deleted, after the
   owner is told.
3. **The owner's words.** Everything said this session that decides, asks or
   imagines is in DECISIONS.md or FUTURE.md, whole and dated. Words about the
   mission are in MISSION.md, with its count. Cite a `file:line` last, after
   every edit above it: FUTURE.md is edited anywhere, and an edit to an
   entry above the newest moves DECISIONS.md's lines too (on Dec 19 two
   citations made earlier that evening had moved, by four lines and by five).
4. **What is current, checked.** Do this once, in these places:
   - START-HERE.md's opening block, "Known-open" and "The live demo";
   - FUTURE.md's header, and 6ay's BUILT marks against what merged;
   - WORKING-AGREEMENTS.md's read order, and MISSION.md's quote count;
   - docs/NEXT-SESSION.md, which only points to the newest Handoff;
   - the names of anything removed this session, searched across the tree;
   - a doc replaced or removed: its name searched, with and without a line
     number, and each mention pointed at `git show <rev>:<path>`;
   - generated docs, made again: `docs/COLOR-TOKENS.md` with
     `harness/tools/coloraudit.py` (it needs a server of this tree; its
     docstring says how);
   - the dead-class scan: every class in `social/static/social.css`
     searched in the site's and Skribl's templates, scripts and Python
     (a short script; Dec 19's found three);
   - `harness/verify_docs.py`, green.
5. **Outside the tree.** Remove the session's temporary databases
   (`/tmp/skribl-fresh-*.db`) and suite folders, and `__pycache__`. Name
   what is left for the owner: branches, Render steps.
6. **The handoff.** Write a new "Handoff" entry at the bottom of
   DECISIONS.md, in the shape of the ones before it:
   - MERGED, with Mountain times;
   - MAIN, every job and when it was read;
   - OPEN: nothing, or each thing;
   - THE OWNER'S CALLS ON FILE: the next in the order, ideas on file, the
     owner's own steps, the device checklist;
   - THE NEXT SESSION'S FIRST JOB;
   - STALENESS, CHECKED;
   - LEARNED.
   It merges like any docs change, on a green smoke.
7. **The owner.** A few lines: it's done, main is green, how to begin ("Hi
   Cal, new session. Read the newest Handoff in DECISIONS.md and pick up from
   there."), and what is next. If this session opens the next one, it opens it
   AT MAX EFFORT and reads the level back (docs/NEXT-SESSION.md, "How to
   begin"): it is not handed down, and the owner had to ask every time.

## The dead-class scan

Every class `social/static/social.css` styles, searched as a whole word in
the site's and Skribl's templates, scripts and Python. Each one it prints is
a lead, not a verdict: read its rule and the comment above it, find what
used to draw it (`git log -S<class>`), then remove both or say why it stays.
A NAME PUT TOGETHER IN A TEMPLATE IS PRINTED TOO, and is not dead: `is-line`
is `is-{{ place }}` with Blooby's own line for the place (`_him.html`).

    python3 - <<'PY'
    import re, glob
    css = re.sub(r'/\*.*?\*/', '', open('social/static/social.css').read(), flags=re.S)
    names = set(re.findall(r'\.([a-zA-Z][\w-]*)', re.sub(r'url\([^)]*\)', '', css)))
    text = '\n'.join(open(f, encoding='utf-8', errors='replace').read() for pat in (
        'social/templates/social/*.html', 'social/static/*.js', 'social/*.py',
        'skribl/templates/skribl/*.html', 'skribl/static/*.js', 'skribl/static/lib/*.js',
        'skribl/*.py', 'app.py') for f in glob.glob(pat))
    print(sorted(n for n in names if not n[0].isdigit()
                 and not re.search(r'(?<![\w-])' + re.escape(n) + r'(?![\w-])', text)))
    PY

## How it should feel

Like a studio at the end of a good day. The drawing is on the easel, the
brushes are clean, and the note for tomorrow is under the jar. Nothing is
hidden, so nothing needs explaining. The next session should be able to
pick up the pen as easily as the last one put it down.
