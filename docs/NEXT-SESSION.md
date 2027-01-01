# Next session: where the handoff is

The handoff is the newest "Handoff" entry at the bottom of `DECISIONS.md`
(as of Dec 31, night: "Handoff, Dec 31, night"; "Handoff,
Dec 29, evening" has everything on the shelf in one list), and how to work is
`WORKING-AGREEMENTS.md`.
Read `docs/MISSION.md` first, then that entry, then `START-HERE.md`, as
WORKING-AGREEMENTS' read order says.

Handoffs have been entries in `DECISIONS.md` since Nov 16. This file held a
snapshot of its own too, last written Nov 27 (#1125:
`git show f57b98c0:docs/NEXT-SESSION.md`), and only went stale; since Dec 19
it points to the entry instead.

## How to begin

OPEN IT AT MAX EFFORT, ALWAYS (the owner, Dec 20 and again Dec 26;
WORKING-AGREEMENTS.md, "Max effort, always"): `create_session` with
`effort: "max"`, then `get_session` on the new one to read `effort_level`
back. The level is not handed down from the session that opens it. And the
note's first paragraph after "new session" is always the one about it.

CAL OPENS IT, once the handoff is on main, and gives the owner its link (the
owner, Dec 30: "Why aren't you just starting the new session?"). The app allows
eight in a row opened one by the other, and `get_session` says how many there
have been (`lineage`: the one of Dec 29's evening, which the owner opened
themselves, was 0; Dec 31's evening's was 7). THE NEXT IS THE EIGHTH, AND THEIRS
TO OPEN, on this repository, with the effort at max; the one they open is 0 again.

WHERE IT IS THEIRS TO OPEN THEY ARE GIVEN THE WHOLE MESSAGE, never a line that
points here (the owner, Dec 31, given one: "That's it for the starter msg.  Be
more comprehensive"): how to begin, where things stand, what comes first, what
they decided and where their words are, what comes after it in order, how they
like to work, and how it ends. Plain enough to read before pasting, since it is
theirs once they do.

What it says, whole. UNTIL THE OWNER PASTES IT, IT IS CAL'S WRITING in their
voice: their yeses are in the record, quoted and dated. (The ones before it are in
this file's history: `git log -p docs/NEXT-SESSION.md`.) For a later one, keep
its shape and take its list from the newest handoff:

    Hi Cal, new session. We're building Skribl, the drawing engine (the Pad, Flip and the player), and Blooby, where people talk in drawings (blooby.app). The repository is MrBlood/skribl-live-demo.

    HOW TO BEGIN
    1. Max effort, always. Check your own level first (get_session, and CLAUDE_EFFORT in your environment). If it isn't max, that's your first line to me.
    2. Run git fetch origin main. Your box opens with an older copy.
    3. Read docs/MISSION.md to the end of "Saying it back". Then read "Handoff, Dec 31, night" in DECISIONS.md, whole. WORKING-AGREEMENTS.md loads by itself and is how we work. In START-HERE.md read only the rows your change touches. Look up the rest as you need it.

    WHERE THINGS STAND (Dec 31, 8:30 PM Mountain time, so check again)
    - Live on Blooby: you can draw as soon as you see the paper, in the Pad, in Flip and over Blooby's own pages (#1657).
    - Written and waiting on GitHub's checks: #1658. It puts the pen in its button from the first moment, lets a button pressed too soon answer once it can, and keeps the row under the drawing from sliding as a computer opens it.
    - Main's run for #1657 (53072720417) had one red with nine jobs still going: verify_socialposts2, "THE ARTIST'S FADE on a card". The fade was right (612 ms for 600), but the recording had two holes in it. The same job was green in the three runs before.
    - Not sealed since v331, and that's fine.

    DO THESE FIRST
    1. Read main's newest run, every job. Show whether that red is the check's or real, then mend it. If it's real, it comes before everything else.
    2. Finish #1658. GitHub's whole run of it is 53079558456 (commit a9b5d503). When every job is green, put the counts in the pull request and merge it. Look at blooby.app from outside (harness/tools/outside.py origin/main), then tell me in a line. If something is red, mend it. Afterwards make docs/COLOR-TOKENS.md again; only its stamp should change.
    3. #@@N@@ holds this message and what I said about it. It's documents only, so merge it on green.

    THEN LISTEN
    Anything I say about drawing right away, the pen that writes words, Blinks, the papers' Flower, the undo or Blur, on my phone or my computer, comes before new work. Don't ask me for it.

    THE BIG ONE: A BLOOB AS ITS OWN ART
    We talked it through on Dec 31. My words are in FUTURE.md, section 6az.
    - A post can hold a drawing, a Bloob or both, and either can come first. A Bloob can be posted with nothing behind it.
    - Make gets a third door, the same size as Draw and Flip. It opens the same paper on its words' side, ready to write.
    - The side you started with is in front. A switch on the Post sheet changes it.
    - On Home, a Bloob in front is already written, and a tap writes it out. A drawing in front stays as it is today.
    - People can draw back on a Bloob. Its words are faint under the pen, and it plays the words and then the drawing. Its maker still chooses who can.
    - Bloobs are in the Gallery. Treat bloobs like art, everywhere.
    - I said yes to your picks in the pictures: https://claude.ai/artifact/KkReaXEZYZNgaTF62Ykr92. Those are "It plays back. It moves. It writes itself." on the doors, "Write anything" on the empty paper, a round button beside the Post sheet's little picture that turns the paper over, "writes itself" on Home, and a paper as tall as its words.
    - I also said "canvas size should be pickable or expandable too". You read that as picking one of the Pad's four shapes, or pulling the bottom edge down for more room, even while writing. Show me pictures of both before you build them.

    Build it in pieces, in the order somebody meets it, and show me each one before it goes on Blooby:
    1. Make's third door, and the paper that opens ready to write
    2. Posting one, with a side in front
    3. Home
    4. The Gallery
    5. Drawing back on one

    Still to talk through, one at a time, each with your own answer and why:
    - Should a drawing's paper stretch too?
    - Can a drawing be put behind a Bloob that's already posted?
    - Can words keep time with the drawing as it plays?

    THEN MY IDEA FOR THE COMPUTER (FUTURE.md, section 6bp)
    Let me choose where Pen, Text, Photo and Music are: down the side, or in the row under the drawing. My computer remembers what I picked. Pictures first.

    AFTER THAT, IN THIS ORDER
    1. A faster open every day. Four small files and half a second of flip.js make the page lay itself out again and again. FUTURE.md 18b names them, and harness/tools/startcost.py and relaid.py show them.
    2. The lamp, the last of the six ways a drawing's words can appear.
    3. What needs other people: finishing Two hands, everybody in a chain hearing when it's answered, and a moving glimpse when a link is shared.

    LEAVE THESE ALONE unless I bring them up: the pill, the drawing that does something when it's touched, the pen that goes on by itself, Blooby on a blank paper, and "Moves" and "Breathes".

    Five small questions wait in the handoff under "Asked of nobody yet". Ask them one at a time, in a quiet moment.

    HOW I LIKE TO WORK
    - Talk to me like a friend: warm, plain and short. Lead with the answer.
    - Ask one question at a time, with your own answer and why. Word it so my yes says what goes in and where.
    - Show me before you build: pictures or a film, with how it is now beside it, on a phone and a computer, in light and dark.
    - Say what an idea is for before you show how it looks. If the making shows you something better than you promised, make it, say so and show me.
    - Film it before you call it finished.
    - Fixes go in when their checks are green. Anything I'd see differently waits for my yes.
    - Nothing anybody makes is ever lost.
    - What I named next is what you start next. A piece that's finished and green goes in before you open another.
    - The first open has almost no room. Something new moves something else out first, and the limit is never raised.
    - Ask me before anything that could cost money.
    - No "still running" notes. If my usage runs out, come back and finish when it's back.
    - Don't start helpers unless I say so, except for a cold read when addresses or the way back change.
    - If a merge is refused, finish everything else, then make the merge the last thing you do that turn so the app can ask me. Don't look for a way around it.

    AT THE END
    Tell me the hour of the next session before I have to ask. Tidy up (docs/TIDY.md), write the handoff in DECISIONS.md and the next message in docs/NEXT-SESSION.md, then open the next session yourself at max effort. If it's mine to open, give me the whole message to paste, like this one.
