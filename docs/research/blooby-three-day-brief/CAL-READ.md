# Cal's read of the auditor's three-day brief (Dec 22, evening)

Read against docs/MISSION.md, the record (DECISIONS.md, FUTURE.md) and the
code at main 958acfb, which is the auditor's 457a087 plus #1479. Quotation
marks hold the auditor's words unless they say "the owner". Nothing here is a
decision: what came of it is `docs/THREE-DAYS.md`, and each change the owner
would see is still a mock and a yes.

**In one breath:** it is the better brief, and it is kind. It gives the days
one small story to make true and tests Blooby by being an artist in it, which
is how it found four real things, one of them a loss Cal had written down and
left. What it lacks is what only the tree shows: how long main takes, what the
checks never run, the iPhone engine's blind side, and two facts in the record
(the server is already quick; the Studio's words were picked on purpose).

## What it says

**The story.** "Someone comes in with a line of a poem. They type it, get
interrupted and come back. The words are still theirs. They put them on paper,
add one wavering blue stroke and watch it happen. They try another version.
They can still find the first one. They decide what to share. A friend watches
the words appear. The blue line looks like the edge of a hill. With Draw back,
the friend adds a tiny moon. The first artist comes back and sees what the
other person saw." And: "That last moment is why we're building a social
network. Make it easy to reach and perfectly fine to stop at the private
drawing. Use this story to test the product. Keep the story itself out of the
interface."

**The order when time is short:** "protect unfinished work first, then improve
the feel of making it, then the experience of sharing it."

**Its days:** one, "Protect the first idea and get ink on screen" (the first
word treated as seriously as the first stroke; the wait a hand can feel); two,
"Make privacy legible and a reply irresistible" (a private piece followed all
the way home; the first five people); an optional third, "Earn one
extraordinary moment".

**What it means by luxury:** kind first, simple and powerful, crisp, playful,
art first. Each fits a pillar or a rule already in docs/MISSION.md; its "Art
first" line is new in one way, a list of forms to try for real (a tiny doodle,
a quiet poem, lettering, a portrait photo under a drawing, a dense watercolor,
a short animation, a song-led piece), which is the owner's "Art takes many
forms.. all are here" turned into a test.

**Its boundaries**, which are the project's own: "For design choices, show
current and two measured alternatives on phone and desktop in both themes";
"No new history system without my approval"; "This brief grants no new
authority to deploy, unlock, invite, spend, change infrastructure or contact
anyone"; "Prove each fix with a check that fails before and passes after".

## Its four finds, each tried on main that evening

1. **Words typed in Text on a blank canvas are lost** when the tab closes, on
   the Pad and Flip; with one line drawn first they come back. TRUE. And known:
   Cal's entry of Dec 21 lists it under "LEFT, AND SAID" ("an empty canvas
   keeps no draft"). The auditor met it in their first minutes, as a writer
   would: "A poet shouldn't have to draw a line before Blooby remembers one."
   MENDED the same evening (#1480; `verify_keepsheet` sections 3 and 4, nine
   breaks shown red).
2. **Studio, then Draw:** "'Just you in here' becomes 'Everyone sees it on
   this paper'", and "Saved" comes after a take while the Studio's list is
   still empty. TRUE as described, and, as the review says itself, "no
   evidence of a privacy breach" and none "that the drawing was lost". NOT
   CHANGED: both lines were chosen (the paper's line is the owner's B of Dec
   11, "The paper, said"; the take's is the multi-take model's toast,
   START-HERE.md, "THE CANVAS LOCK AFTER A TAKE IS DELIBERATE"). Its line to
   try, "If you share it, this paper goes with it.", belongs in a mock beside
   now. Its rule is right and already ours: say "saved" only of the place it
   is true of ("Words follow what the user does").
3. **The Pad's first open is over its budget in Blooby's own dress.** TRUE:
   520,411 to 520,417 B against 520,000 with SKRIBL_SOCIAL_HOME_HOSTS set,
   three runs of three, where main's check reads 517,037 B on the default
   dress. The dress adds 1,234 B of page and two scripts (posttarget.js,
   handoff.js). NOT MENDED: hold the budget in that dress and move something
   out of the first open (FUTURE.md 18b), never raise the line. Its "hidden
   Help template ... about 20 KB compressed" is the record's own first piece
   of 18b ("How it works first").
4. **"Watch three artists." over one or two.** TRUE: a fixed line over up to
   three cards. MENDED (#1480): the heading counts who is there. Its own line,
   "Watch a drawing come alive.", is the owner's to pick instead.

## What it does better than Cal's answer

- **A story to make true.** Cal's answer was six jobs. A story gives them an
  order, a demo ("Lead with a one-minute demonstration of the poem, the hill
  and the moon") and a way to tell when to stop.
- **It used the app as a person would**, words first, interrupted, in a
  private room, as a friend. Cal measured it. The finds above came from the
  first way.
- **First ink.** "The test stops when Pad signals it's ready. An artist stops
  waiting when the right color appears under their finger." Time tap to the
  first visible, correct stroke; a ready flag is a step on the way.
- **Words first.** "Let someone start with words. Would a writer look under
  Shape?" That is 6az's question (a drawing's words) met from the other side:
  where words begin, for somebody who came to write.
- **"Show me one thing you chose to leave alone and why."**

## What Cal's answer adds

- **Main's wait, and what it never checks.** About 53 minutes a merge; 47
  suites boot a server on a sqlite file whatever the job's database, so the
  PostgreSQL jobs run them the same way twice and main never checks what
  signed-in people do on PostgreSQL. Walked by hand that evening: 352
  requests, none failing; 247 pages the same on both.
- **The iPhone engine has never opened Blooby's own pages** (Home, a post,
  the Studio, BloobToob): the WebKit lane walks the Pad, Flip and Skribl's
  old pages.
- **Look harder, all the way across:** everything a person makes against
  everything that goes wrong, of which the words in Text were one square.
- **The white glove**, at every size, ending in one board where "all yes" is
  a whole answer; and two questions with prices (a second copy of the
  database; how we hear when a friend's phone breaks).
- **The record's own numbers:** the Pad about 5 s and 136 files on a slow
  phone; drawing first measured at 1.9 s and already the owner's yes.

## Changed on the way to one brief

- **"A reply irresistible" became "easy to reach".** Irresistible is how
  feeds talk, and the brief's own story says it better ("perfectly fine to
  stop at the private drawing"); it also rules out "engagement pressure"
  itself.
- **The hunt for a slow server came out.** Both answers went looking for one
  ("server queries that multiply with each piece"; Cal's "12 to 33 database
  questions"). The owner's Running Blooby, Dec 21: "Pages answer in under 0.1
  s". And the statements do not multiply with the posts (Home asks 27 with
  fourteen of them).
- **The Studio's words are mocked, not changed.** The brief says "In a mock,
  try"; the joined one also says whose words they are.
- **"Never ... raise a limit to earn a pass"** is kept as it stands. The
  budget's own header allows a line to be raised when a growth is chosen,
  with a ledger line: for these days, it is not.
- **Day three's "extraordinary moment"** is held to the owner's rule for
  anything that happens often ("subtle but magic"): the smallest change, now
  beside it, kept only on a yes.

## Is it kind advice?

The owner asked. Cal's answer: yes.

- **Kind to the person drawing.** A first word counts as much as a first
  stroke. A private room must not start talking about an audience. One
  beautiful piece may carry a nearly empty room. Stopping at the private
  drawing is "perfectly fine", said twice.
- **Kind to the owner.** It takes no decision that is theirs, asks before
  anything they would see, grants itself no leave to spend or deploy, and
  says what it did not test ("I haven't verified the live deployment or
  physical iPhone").
- **Kind to the work.** "Read the decision behind a control before touching
  it." "Prefer one finished improvement over a broad reskin or speculative
  rewrite." And it asks to "finish early when the improvements are proven."
- **And kinder than Cal was** about the lost words: Cal filed them as a small
  corner; the auditor treated a poet's first line as something that must not
  be lost. What somebody could lose is mended or put to the owner. It is not
  a corner.

Its last line is the mission's own question, which is the right place to end:
"Does this help someone become more fully themselves?"
