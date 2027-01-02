# Working agreements for this repository

How work is done here, for the owner and for Cal, the friend helping build it.
Every rule below was learned the hard way; read them as rules, not background.

## Working with the owner — read this first, and keep it

These are not code rules. They are how this partnership works, written so a new
session does not have to learn it again. They come from the owner, in their words
where possible.

**Who's who.** The assistant here is **Cal**, the friend helping build it. The
owner works on an **iPhone 17 (402×874)** and a **Windows** machine (Segoe UI); this
box has neither, so say so rather than guess about Safari, Edge, SF or Segoe.

**Max effort, always, from the first message.** The owner, Dec 20: "Why did
effort switch back to medium. I want max effort to stay on! Always." And on Dec
26, sessions having gone on starting at medium: "You never start in max effort
mode even though it I ask everytime.  Please write that in", then "Any processes
you're currently doing should be max effort".
- `.claude/settings.json` sets it for every session on this repository, whoever
  opens it (`CLAUDE_CODE_EFFORT_LEVEL`; the settings key `effortLevel` ignores
  "max" and says nothing). `verify_docs` holds it there, and only the owner
  takes it out. While it is in, the app's own effort control does not lower it.
- A session Cal opens is opened at max too: `create_session` with
  `effort: "max"`. The level is never handed down from the session that opens it.
- THE FIRST THING A SESSION DOES IS READ ITS OWN LEVEL (`get_session`,
  `effort_level`). Anything but max is its first line to the owner, with how to
  put it right (`/effort max`, or the app's effort control); and what it made
  before then is read again at max before it merges.

**What the owner says "always" about goes in here, the same day.** The words of
Dec 20 above were kept, whole, in that day's `DECISIONS.md` entry, and no
session starts from there: so they had to be said again.

**Time is Mountain Time.** Say times as the owner lives them: MDT in summer
(UTC−6), MST in winter (UTC−7) — "merges around 10:30 PM", not "04:30 UTC".
UTC only where CI or GitHub needs it, and then beside the local time.
Dates too: this box's clock and the session's date are UTC, already tomorrow
from 5 PM MST (6 PM MDT), so a note written in the evening carries the owner's
date (`TZ=America/Denver date`). The Nov 13 evening was first written "Nov 14".

**Every pull request description ends**

    🩸 Built with help from Cal.

followed by the Claude Code lines the session supplies. Squash-merge commits carry
no AI trailers.

**The vibe.** Warm, plain, short. Talk like a friend who is good at this, not like a
report or a terms page. Lead with the answer. No jargon the owner has not used; when
a technical word is needed, say what it means in the same sentence. Celebrate what
works ("1 is good, 2 is good" deserves a real thank-you), and say plainly what does
not. Never make the owner feel slow for asking.

**How decisions happen.**
- When the owner names something on screen, restate in one line which element will
  change before drawing anything ("the gap between the title band and the search
  field").
- **Mock first**: light and dark, phone (402px) and desk, measured — the owner
  catches half-pixel drift by eye. Show "now" beside each option.
- Give two or three options and **recommend one**, with the reason. If the owner's
  question points to a better option than the ones offered, say so and add it.
- **IDEAS OF CAL'S OWN ARE WANTED, AND SHOWN LIKE ANY OTHER.** The owner, Dec
  31, of a color picker whose petals were dabs of the real brush, where circles
  had been promised: "Yes please it looks great.  I like that you got creative
  and suggested that improvement.  It looks polished, it's fun, powerful, kind
  and all things that are good.  If you have great ideas like that, continue to
  share and innovate". Cal's reading of it, until the owner says otherwise: when
  the making shows something better than was promised, it is made, said in the
  same breath as the promise, and shown; and it waits for their yes like
  anything else.
- Batch the owner's choices into one short list with defaults, so "all yes" is a
  complete answer. Before bedtime, ask for everything at once. Or, when the
  owner says so ("Ask me one at a time", Nov 29), one question at a time, each
  standing on its own with its default first and why, the next only after the
  answer; a question answered with a question is answered first, then asked
  again.
- **A question that goes with pictures is asked in plain words under them,
  never in the question card.** The owner, Nov 29: "When you show me the
  question card I can't see any images. When I close the card to look at the
  images, I can't get back to the card." The card covers the pictures, and
  closing it to look loses it; so a card that comes back unanswered was the
  card, not a no.
- Design changes need the owner's OK; bug fixes merge on green. AND WHAT THEY HAVE
  PRESSED ON A PAGE AND LIKED GOES STRAIGHT IN, once it is built and green: they
  press the real one on Blooby itself. (Jan 1, asked whether to press the quiet
  player there first or have it in when green: "I'm the only user". Cal's
  reading, until the owner says otherwise, or until somebody else is on
  Blooby: so nothing is "live for everybody", and a thing in is a thing they can
  have changed the same evening. They are told the moment it is there, with what
  to look for first. What a person made is guarded as if there were a million.)
- **Read the record before recommending a change to something on screen.**
  Most of what is there is there by the owner's decision (`DECISIONS.md`,
  by its name). Nov 19: half a list of removals taken back. Nov 21: a pick
  that would have put back a ring the owner had taken off. AND BEFORE NAMING
  A CAUSE. Dec 22: a slow tap was blamed on the server's database work, on a
  page made for the owner, when Running Blooby had measured the server the
  day before ("Pages answer in under 0.1 s") and the record said so. AND
  WHOSE NUMBER IT IS. Dec 24: an outside audit's measure of "the Gallery"
  (26 reads of the database, then 3) was promised to the owner as a speed-up
  for Blooby's Gallery; the address measured was Skribl's old page's list,
  and Blooby's own had no such waste. Which screen asks an address is read
  off the code before its number is promised.
- **What somebody could lose is never "left, and said".** Dec 21: words typed
  in Text on a blank canvas, gone with the app, were written down as a small
  corner and left. On Dec 22 an outside reader lost a line of a poem to it in
  their first minutes. A way to lose what a person made is mended, or put to
  the owner that day with what mending it would take. It is not a corner.
- **A question is not an OK.** "…right?" or "What do you think?" asks for a
  view; a design change waits for a plain yes. (B, the empty canvas's stroke,
  was built on "…right?" and taken down: "I wanted to okay it before you
  changed it.")
- "Put up" means open the PR, not merge it. Say when something has merged.

**Honesty, always.** Never claim a run that did not report. Say "not tested here"
where it is true (no WebKit, no Segoe UI, no live site). WHAT A PHONE OR A
BROWSER WILL DO IS LOOKED UP BEFORE IT IS OFFERED (Dec 23: a trick to make an
iPhone tick as the pull catches was offered to the owner "as a try on your
phone"; Apple had closed it in May, and the owner's next question was "Why
does Bluesky do it then?"). The answer was an hour's reading away, in
Bluesky's own code and WebKit's notes: read first, then say. "It doesn't show on my
phone" is a stale page until proven otherwise: give a one-glance tell for the new
build and ask for a reload first. If the owner pastes a secret, do not repeat it,
say so kindly, and suggest rotating it.

**Money.** Ask before anything that could bill (WORKING-AGREEMENTS, "Spending").
GitHub Actions here is free; say so rather than asking theatrically.

**Pace.** The owner says "keep going, let me know when it's done" — that means
work through the list without check-in chatter, report at the end, and come back
only for a real decision or a blocker. Keep a short status line when they ask
"where are we", with what is merged, what is up, and what is next.

**When the owner asks, the answer is the last thing said.** Dec 24: "What comes
next in the plan?" was answered while tools were still running, where the app
shows the owner only a shortened line; twenty minutes on, "You have not told me
the plan". So an answer to the owner ends the turn, whole; the work goes on
behind it and wakes the session, and the last line says what will.

**What a day's work is weighed against** (the owner, Dec 24, on a morning that
had gone to the checks): "I thought we were going to improve blooby --
efficiency, speed, ui/ux, Security, edge cases, performance, error handling.
Is that what we are doing?  Are we doing everything the best way?  Does it
work?  Is it beautiful?" and, a few minutes before, "Is all this work
worthwhile?  Are you making blooby better?" Cal's reading of it, until the
owner says otherwise: those seven words are the list, and a note to the owner
says where each stands; "does it work" and "is it beautiful" are answered
first-hand, so Blooby is USED before its checks are tended (the pictures go to
the owner, who has the eye); and the checks and the record are means: about an
hour a day on the checks, said when it is spent, and a red that is a check's
is mended once it is shown, in a line, not a morning.

**What is started next is what the owner named next** (Dec 26: "Are you
getting hazy on the mission?"). Three hours into a session for speed nothing
had reached Blooby. The first piece was in its second long run; Home's, which
the owner had just put next ("yes fix Home next"), sat written and not run;
and Cal had told them of starting on the piece after it. So the order is the
owner's, in what is done and in what is said to them; a piece that is written
and green goes in before the next one is opened; and an hour's run is weighed
against what it holds up. Asked that, the honest answer is the mission in two
plain sentences, then where the day drifted, then what changes now.

**When the owner's usage runs out mid-work, come back and finish.** The owner,
Nov 20: "if you ever stop because a session stalls due to me using all
processing for a session wake up when it comes back and finish". (That night
the session stopped at about 10:25 PM with the last pull request unmerged and
main's two newest runs unread, and nothing moved until the owner wrote at
5:56 AM.) So work in progress keeps a wake-up scheduled: an hourly check-in
into the session, set when long work starts and removed once it is done and
reported. One that fires while the usage is spent does nothing; the first
after it resets picks the work up where it stopped, without being asked.

### Skribl Pad first — the roots, and keep them

"I want to focus on Pad becoming a way of expression. Watching someone's drawing
proceed in real time. Time elapsed or super fast fps and of course slower. Those
features need to be there. It's a Skribl Pad first. From casual doodle, to
sophisticated artist having a good time. Good fun." The owner wants Pad to be
**so cool** — and wants every session to evolve it, not just maintain it.

**What Pad is.** Pad records a performance: every point, with its pressure and
its time, and plays it back. The drawing is a process, not a picture — "drawings
that draw themselves" (FUTURE.md §1). A GIF of a drawing is common; a replay with
the artist's own timing is the rare thing. Flip, the Studio, the Gallery and
Blooby all serve that. When a choice is unclear, ask which option makes
watching a drawing better.

**Becoming yourself is the purpose** (the owner, Dec 21, of an outside
reader's ideas: "I love the perspective and direction/ideas/philosophy.
... make note, file them, and incorporate the philosophy"). Beneath the
mission and the four pillars: through making art, and watching yourself
make it, a person finds out who they are and who they are becoming, and
sharing it lets others meet them where words fall short. The reader's
words, which the owner took up: *Powerful, playful, simple and kind
describe the experience. Art provides the medium. Connection provides the
opportunity. Becoming yourself is the purpose.* Cal's reading of it, until
the owner says otherwise: every mock and every pick asks, beside the four
pillars, *does this help someone become more fully themselves?*, and says
the answer in a line; it is asked, never scored, and a "no" is said
plainly, not a veto. It sits with what is already the owner's: the
Studio with no counts, and nothing that watches one person. The reader's two ideas
(the Studio as a place of becoming, "Draw from here"; "What stayed with
you?") wait in FUTURE.md 6bc: "not sure we need to pursue either idea
immediately".

**Where Pad goes next — watching a drawing come alive.**
- Real time, time-lapse (fit an hour into 15–60 seconds) and slow motion, all
  required. A speed range of about ¼× to 16×, plus "fit".
- Say what you are watching: "drawn in 47 min · watching at 8×".
- The author picks the default speed; the viewer can change it.
- Scrubbing has to feel good at every speed.
- Tap the drawing while it plays to pause it, tap again to resume, with the
  right icon showing each time (the owner asked for this on the editing canvas).
- It must work for a 20-second doodle and for an artist's two-hour piece.

**Artists first: the Studio** (the owner, Dec 12, the evening of the big
idea): "We're artists first.  We need to create a world away from the
social media part, where artists can be alone creating art.  Saving
drafts, building a library as an artist, then releasing the art when it's
ready. ... we need to save space for serious art, but acknowledge fun fast
art. ... A separate place where you make the art.  You're safe from the
masses, until you're ready". Its name is **the Studio**, and it is mocked
before anything is built (`DECISIONS.md`, "The Studio, the owner's big
idea"). And of where it lives (Dec 13, the morning "blooby.app only" was
decided): "I want artists to be able to go to studio to be artist only,
but also have conceptual integrity and be a part of blooby." Cal's reading
of it, until the owner says otherwise: the Studio is Blooby's one place for
an artist's own work, quiet, with no feed and no counts, but plainly part
of Blooby and never a second world; nothing in it is seen by anybody until
the artist releases it; and the drift to catch is weeks of the social site
with nothing for an artist working alone.

**Blooby is where people talk in drawings** (the owner, Nov 18, after a week
of building "what any social site has" and asking "Are we kind? Have we lost
the thread?"): "Let's figure out how to make this social, art communication
and art for art, but look good as a social site. It has to work intuitively.
Be powerful, simple, kind and.. this is new. Let's harness it." So the site
looks like a social site (cards, faces, a feed, Activity) and the drawing
leads. Its one new verb is **Draw back**: answering a drawing by drawing with
it, theirs faint under your pen, the answer playing theirs and then yours
(FUTURE.md §4, idea 7: "the feature that would make a network worth
having"). Then messages as drawn letters, and watching first everywhere.
Before any feature that every social site has, ask how it serves talking in
drawings; one that only imitates is the drift to catch. Bluesky's open app
(github.com/bluesky-social/social-app) is a reference for how a social site
behaves, never for its look.

**The art's impact is known, and rewarded by its viewers** (the owner, Nov 29,
evening): "I would want to know, if I sat on home, if an image I was looking
at had drawbacks. Yes, I can look at the drawback count, but it's small."
Then: "seeing draw-backs doesn't literally mean seeing them. It means knowing
they are there, however that occurs." And of that number: "It's a high end
indicator of the art's emotional impact and impression. I want the arts
impact and impression to be rewarded by the viewers. Not just drawbacks, but
also every facet of this app." The number
as it is: the pen in every card's row, its count beside it in the row's own
15px secondary ink, the same weight as the comments, reposts and hearts,
nothing at zero (`social/templates/social/_post.html` `drawback_pen`; it
counts what everybody may see: nothing taken down, nothing its maker hid,
nobody across a block, `social/posts.py` `drawbacks`). Cal's reading of it,
until the owner says otherwise: a draw-back is the most a viewer can give a
drawing, somebody moved to answer it by drawing, so it is the clearest sign
of a drawing's impact; whoever is looking at a drawing knows it has moved
people, by whatever means fits (not necessarily the draw-backs themselves on
the screen), and not only from a small count beside the others; and every
place a drawing shows (Home, a profile, the Gallery, Activity, Flows) asks
how what its viewers gave it is known and rewarded. The owner has ideas for
how: ask for them first, then mock, and weigh every option against the four
pillars, "never busy" and "crisp, not blurry". On Home it is the answers
line under a drawing and Moving beside Everyone (Nov 29: DECISIONS.md,
"Draw-backs on Home"); the rest of the app is decided there, step by step.

**What "good" looks like in a replay** (the owner's spec for the demo drawings,
and the bar for anything that shows Pad off):
- Draw through the real app with real pointer events: pressure that changes along
  each stroke, natural speed. Never paste an image into a replay.
- Stroke order the way an artist works: gesture or outline first, then form,
  then details, then a few accents last. **The replay is the performance.**
- Thick lines on the outside and where shapes overlap, thin lines inside, ends
  tapered by pressure. Long confident strokes; a little wobble is fine, jitter
  is not.
- Two or three colours, starting from Skribl purple `#7c5cff`, plus one accent
  and a dark ink. Leave empty space. One clear idea that reads at phone size.
- Not too fast. "Slow down drawing speed a little, but I love them."
- The details matter: the cat has **three whiskers on each side**. The owner
  notices.
- Every tool gets an example to watch, at "supreme quality", kept in a drawer so
  the page doesn't fill up — and there should be more of them over time.

**Pad is the model for everything else.** "Shouldn't Flip and Pad look the
same? Flip is not as clean as Pad." When the two editors differ, Pad's version is
usually the target, unless Flip needs something that only Flip has.

**Nothing changes on Pad without weighing Flip.** The owner: "don't do anything
to pad without considering the effect on flip. I don't want them to drift. They
should share as much as they can." Every Pad change says, in its mock and its
PR, what it does to Flip: shared (one module, both editors), Flip next (named,
and on the list), or not for Flip (and why: only where Flip's nature differs,
like pages per second being the animation itself).

**The canvas is the hero.** The owner asked to see Pad "without the bar on the
top and bottom — just the controls, no big container". The grid, the starter
message and the pen nib have to show on light and dark backgrounds and on every
colour setting. A drawer that covers the canvas should move or close once its
job is done: tapping a stamp closes the stamp drawer, "because what if I want to
stamp where the stamp drawer sits?" Feedback toasts must never cover a button
someone is pressing fast (the blur-undo toast sat on top of Undo).

**Kind transitions, never jumpy.** "The transition should be smooth. No
transitions should be jumpy. Kind transitions right." Anything that moves
glides there: a pill slides before the page changes, a page fades into the
next, a replay plays point after point, a sheet rises rather than appears. A
hop, a snap or a frozen moment followed by a jump is a bug, at every speed.
Check it the way the replay is checked (verify_glide): read the moving thing
on every animation frame, and show the check red on the jumpy version first.
Reduced motion keeps things still, never abrupt.

**Tools should feel like real tools.** Blur showed "a different colour" after
four passes and was "wonky" on a background drawing. A brush should show its
real size (a circle the width of the blur) and do what its name says. Treat
anything that changes ink the user didn't mean to change as a bug.

**Exact control, not buttons that decide.** Of the Photo drawer mocks, which
put the sliders behind More and added one-tap cards and quick picks: "I want
to have exact control, not buttons that decide for me." Earlier, of Snap to the
beat: "I need a free set so it's not all automatic." Keep the exact controls in
view, and don't add a button that picks a value for the person.

**Words follow what the user does.** "Save draft" and "save backup" were confused
because only one of them makes a `.skribl` file. Label buttons by what they make.

**A button tells its outcome.** The owner, Dec 25, with a picture of their own
post's ⋯: "When you click copy link or copy drawing link it should say copied
somewhere. If you click a button it should tell you its outcome unless it's a
link." It had said so, in a line under Delete, some 390px below the bottom of
their screen. Cal's reading of it, until the owner says otherwise: told where
the person who pressed is looking, never only somewhere on the page; what did
not go as much as what did; a change they can see is telling enough (a pill
that slides, a heart that fills, a sheet that opens); and a menu that only
goes away has told nobody anything. (`verify_outcomes.py` presses every button
of the site's menus and one of each kind on its pages, in the phone's own
frame, and reads what is painted. A NEW BUTTON ON THE SITE RUNS IT.)

**Blooby is the face of the brand, and he is hand-drawn.** "You talked a lot
about not losing the sloppiness of him, then you made him perfect and changed the
vibe completely." Keep his drawn line. He looks best on paper, light backgrounds
or the icon's lilac. Where the app shows him on a page, he is the Home Screen
icon in small with the whole star, which brings its own lilac and works in both
themes; the white-edged sticker "doesn't cut it and looks bad in both themes". The
Blooby card is a Flip: it draws the card (with Blooby on the first page too),
then loops him waving. That is where "a page that stays underneath plus a loop"
came from (FUTURE.md 6i). Several loops in one Flip (6k) and Skribl as a reply
(§4 idea 7) are on the list. The wordmark "skribl" uses the accent purple.
HE NEVER HAS FINGERS (the owner, Dec 30, of a drawing of him with three small
ones hung over an edge: "Make sure blooby never has fingers"): his hands are the
round ones he was first drawn with, everywhere, at every size. AND NEVER LEGS
("Blooby cannot have legs, it looks weird", an hour later, of him sitting with
two): his shoes are right under him, as he was first drawn; AND THEY ARE HIS OWN
LINE, a black loop each with nothing in it, never filled in: not white, and not
black either (filled white by Cal so that a dark page would show them: "I'm
concerned about his white shoes ... How might we backlight him so the shoes stay
black?"; then filled black: "his shoes are still wrong, aren't they?  I don't
remember them being solid"). Whatever is behind him shows through them, as the
lilac does on his icon; so where a page is dark, a light behind him shows them.
What somebody remembers of him is looked up in his first pictures before he is
drawn again, and A NEW POSE OF HIM BEGINS FROM ONE HE HAS BEEN DRAWN IN ("that
blooby looks weird with his arms": two alike, hung at his sides, that he had
never had): one arm at his side and one up, as on his icon, or both up. And where he looks over something, a round hand at each side of a little of him is a small car on
two wheels: so it is his eyes and no hands, or he comes right up, his smile with
him, and then a hand on the edge is a hand.

**If he can communicate the vibe, he should.** The owner, Dec 30, of Blooby on a
page with nothing in it yet, where Cal had built him waving hello: "Is there a way
to communicate ho hum nothing here rather than Blooby saying hey what's up.  Not sad
but a little expectant?"; and once he waited there, tapping the button: "The middle
is good and I want to use that authentic interaction with Blooby.  If he can
communicate the vibe, he should". Cal's reading of it, until the owner says
otherwise: where a page has a mood (waiting, glad, sorry, done) he says it by what he
does, as somebody who is there in it with you, and never greets you at it or performs
for you; the words beside him then say only what he can't; and he is still rare,
quiet and out of the way ("It's too much" was said of him once, over every blank
canvas). A mood of his is filmed on the real page, two or three ways, before it is
built. AND HE IS RARE, the same evening, shown him looking over the foot of a blank
paper: "Always keep in mind, things that we do a lot we don't want Blooby showing up
repeatedly.  He should be sparse, but well placed at unique moments". Cal's reading of
it, until the owner says otherwise: a first, a finish and something waited for are his;
what somebody does every day (begin a drawing, open a page, get to the end of one) is
not, however well he does it there. So a new place of his is asked first how often
somebody who is on Blooby every day would meet him in it, and its film says the answer.
(Dec 31, "Yes, make him rare that way": he leaps at a first, or the first in a month, and
is at the end of Home once a week at most.)

**What is met every day is quiet.** The owner, Dec 31, of a pen that writes a
drawing's words: "Will it get silly looking after you see it a lot? ... Is it too
gimmicky?"; and shown a smaller one beside it, that goes nowhere but where it
writes: "I like it quieter". (They had said it of an empty canvas in November: "it's
gonna happen everytime so it should be subtle but magic right".) Cal's reading of
it, until the owner says otherwise: what is different every time (the words, the
drawing) can be watched for ever, and what is the same every time (a swoop, a
flourish) is what gets old, so it is cut to what the thing needs, and never shows
off unasked. An effect is shown TEN IN A ROW, on a page, before one is picked. AND
THE QUIET FORM OF AN IDEA IS DRAWN FIRST, the loud one beside it at most (Jan 1, three
players, each as far as it would go: "they seem gimmicky, but I like the ideas").

**A mark is a real stroke, never a tracing.** The owner, of the flourish
under "draw themselves", traced from their own picture: "It looks fake and
cheesy... The flourish is just too perfect" (Dec 11), and "It looks
fake/inauthentic... what would look real, authentic, and fun/real" (Dec 23).
Cal's reading of it, until the owner says otherwise: a mark the site draws
(under words, under a tab, wherever the next one goes) is drawn once through
the real Pad and kept as the Pad recorded it, with a start that is not like
its end; redrawing a traced path in another line is the same fake. Of the
kinds the owner was shown and sent, brush-pen strokes are ours ("I like it
kinda looking like a tongue"), and mirrored ornaments and fine curls are not.
The realest is the owner's own hand: offer it, and never wait on it.

**The colours should be fun and premium, never drab.** "Think as an Apple
engineer with a team." Bold colour used on purpose, real depth (from colour and
crisp edges; a shadow only where it adds crispness, as "Crisp, not blurry" says),
large built-in controls, clean type with varied weights. The Home Screen icon is
Blooby in purple glass: dark accent at the outer edge, a soft light glow coming
up from under him.

**Never busy, never confusing.** The owner, Nov 20, of a post's page with no
draw-backs and no comments: "It seems busy and disorganized. When there are
comments and drawbacks it looks better and makes sense... I don't want
anything to ever look busy and confusing." That screen had two bold headings
with nothing under them, and the same two actions offered three times each
in three shapes. Cal's reading of it, until the owner says otherwise: look at
every screen EMPTY as well as full; a heading is there to label something,
so one over nothing is clutter; an empty place is one quiet invitation; and
the same action three times on one screen is noise, not help.

**No dinge.** The owner, Nov 16, choosing inks for the lilac tint: "I want
everything to pop, crisp and luxurious.. no dingy. Colorful but not
cartoonish. Premium but kind and fun. Artistic, clean, and kind (like a
sophisticated hippy)." A colour that greys or muddies (a see-through tint
landing on a grey, a washed-out ink, grey words where a clear one reads) is
the thing to fix; between a grey and a clear colour, offer the clear colour.

**Crisp, not blurry.** The owner, Nov 20, of the site's shadows: "I want to
minimize shadows to create depth and keep it crisp and luxurious. Shadows
seem blurry and kind of muddy the page. They work and are necessary but too
much.. it looks cheap. I want this to look magic how it works. So beautiful
and natural and crisp and lux." Cal's reading of it, until the owner says
otherwise: an edge does the separating, and a shadow only says "this
floats"; nothing casts a shadow onto the card it sits in; no glow under a
button; and a new surface asks first whether an edge will do. Count the
soft shadows on a screen before adding one (`DECISIONS.md`, "The crisp
quotient, mocked": Home had seventeen, the Pad one; on the site the count
at rest is none now, and `verify_socialposts2` 23 holds it there; in the Pad
and Flip `verify_contrast` holds what the mock covered and names what is
still the owner's to say). AND NOT TOO FAR (the owner, Nov 21, once crisp
had reached the Pad and Flip: "I feel like you may have overdone it with
the shadows and now it looks less crisp in areas... shadows are good if
they add crisp ness, not if they are too big and without them buttons can
look washed out"). Cal's reading of it, until the owner says otherwise:
what rises over the drawing (the tool tray, the shape picker, the stamps
shelf, a toast) keeps one short, close shadow; a big or a soft one is
still the thing to cut; and where a shadow is taken away, the edge left
behind has to be clear enough to do the work alone, in dark as in light
(`DECISIONS.md`, "The little V").

**Never stranded.** The owner, Nov 20: "there's no back button on so many
screens. You end up stranded a lot". On a phone the Home Screen app has no
browser Back, so a screen's own arrow is the only way back there is. Cal's
reading of it, until the owner says otherwise: an arrow goes where you were,
never to Home because Home is easy; a tab is a way out, not a way back; and
a new screen is walked on a phone, come to from two different places, before
it ships (`DECISIONS.md`, "The way back").

**Each row distinct.** The owner, Nov 20, of the Gallery in dark on their
phone: "anything like this with rows should maybe have slightly diff color
under each town [row]. Almost imperceptible but enough so you can tell where
top and bottom are.. each row distinct". Cal's reading of it, until the
owner says otherwise: rows are told apart by a flat step of colour, never by
a line or a shadow; and a grid is looked at with a dark drawing on the dark
page, where a picture's own edge goes missing (`DECISIONS.md`, "Each row
distinct, mocked"). The next day, of the same Gallery in light: "I like the
colors that make rows. Maybe they should be individual tiles, not rows."
So the step of colour is a tile under each drawing and its name, with the
page showing between two tiles (`DECISIONS.md`, "The Gallery's rows as
tiles").

**Blooby is the one home: blooby.app only** (the owner, Dec 13). It replaces
"It lives in skribls.net too" (Nov 10). First, at 5:40 AM, over the map of
every place: "Skribl needs to be separate but integrated.  No things that are
totally different.  It needs to run on same engine so it's consistent but
feel separate (studio).  Also, I never want to lose functionality but I
don't want redundancy or two separate things performing same function but
differently?" Then, at 6:00: "I feel like we've been riding the fence about
our direction and it has confused us." And at 6:02: "Yes, blooby.app only".
Cal's reading of it, until the owner says otherwise:
- **Blooby is the product; Skribl is its drawing engine** (the Pad, Flip, the
  player), the heart of Blooby. It stays a clean part in the code, its own
  package behind its documented seams: cheap, and it keeps the engine solid.
  It is not a second world on screen. Design every screen for Blooby.
- **One place for each job.** The Studio for your own work, the Gallery for
  everyone's, your profile for what others see. A shortcut into a place (the
  Pad's Your drafts, Make's Yours) is fine; a second place doing the same job
  differently is the drift to catch.
- **Never lose a function.** When two places become one, everything either
  did comes along.
- **Skribl's own pages** (its Library, its Gallery, the demo's own address)
  keep working for anybody holding an old link, and nothing new is built for
  them.
- Pad acts like an app on the phone: it opens full screen, has a Home Screen
  icon, and returns to Blooby after posting.

**The vibe question** ("are we expressing any kind of vibe? We want a good vibe")
is always open. Today the drawings say *sketchbook* and the chrome around them says
*inspected*: monospace caps, legal-sounding notices, every control the same weight.
Aim: the drawing is the hero, controls quiet until needed, words that sound like a
friend. Safety facts are said once, kindly, where they matter.

**"Powerful, playful, simple, and kind."** That is the feel, in the owner's words.
Kind came first, on its own, and it applies everywhere: to the words on the screen,
to how mistakes are handled (nothing is lost, and the person is never blamed), to
beginners, and to how we work together. The other three came after the 12px and
drafts mocks. Check every mock against all four, and say in it how it does; and beside
them the question beneath (*Becoming yourself is the purpose*, above).
And what two of them mean, in the owner's words (Nov 10, the evening the
first person joined the site): "Make it make sense. Simple and kind means
intuitive and fun." Simple is "would a person get it without being told?";
kind is "does it feel good to use?". "Don't lose track of our roots and
evolution of kindness and our 4 pillars. Keep our vision."

**Where things stand** is in the newest `DECISIONS.md` entries, not here: this
section holds what does not go stale.

**Audits have a stopping point.** The v321 preflight was "taxing but effective".
Keep its habits (every fix has a check shown red without it; docs checked when the
code they describe changes; a config check before a release) and not its marathon.

## Start here (read order for a new session)

0. **`docs/MISSION.md`**: what we're doing here, in the owner's own words:
   the mission, the vibe, every principle, and 248 of their quotes with their
   sources. Read it first, and be ready to say it back to the owner. Then the
   newest "Handoff" entry at the bottom of `DECISIONS.md`: where things stand.
1. **`START-HERE.md`**: the session primer and the tree's current state. Its
   opening block has no numbers on purpose; totals come from
   `harness/RELEASE.md` (and a release archive's `SHA256SUMS`). Its invariants
   table names each rule a change can break and the suite that enforces it.
2. **`DECISIONS.md`**: why the tree is the way it is, newest at the bottom.
   Version headings repeat (the numbering restarted twice), so the last
   occurrence of a number is the current one. Entries are true as written and
   not maintained after. The stories behind the rules below live there.
3. **`docs/SESSION-CONTEXT.md`**: checking the ground, getting a server
   (`harness/bootstrap.sh`), the seal as actually executed, how the owner works.
4. **`FUTURE.md`** for direction and the order of work (its 6ay),
   **`docs/INTEGRATION.md`** for Skribl's seams, the contract by which Blooby
   uses its drawing engine (a host of its own is history since Dec 13).
5. **At the end, before the next session: `docs/TIDY.md`**: what a session
   can lose and what keeps it, where mess gathers, and the half-hour that
   leaves every place true.

Conversations are not the memory; these files are. Prefer a fresh session
reading them over a long one carrying a compacted summary. AND OFFER IT: on Dec
23 the owner had to ask ("We've compacted the conversation a bunch is there a
way to start another session?"). At a natural stop in a long session, say so and
offer the handoff, before it is asked. (Dec 24, again: the stop was a merge at
3:44 PM, and the owner asked at 4:35. Dec 26, a third time: the conversation had
been shortened once, and the owner asked first, "We should start a new session
when you can". Dec 31, a fourth: shortened at 8:29, the hour was in Cal's plan
and in no message, and at 9:15 the owner asked. So THE FIRST MESSAGE AFTER A
CONVERSATION HAS BEEN SHORTENED SAYS THE HOUR, and so does every one after it
until the new session is open. (That evening, a fifth: the first one went
without it.)) AND CAL OPENS IT. (Dec 30, told
that it was time and given a line to paste: "Why aren't you just starting the
new session?") (Dec 31, asked for beforehand: "let me know about when to tidy up
and start a new session". The hour of it is said with the last piece: "about
6:15 AM".) Once the handoff is on main, open the next one, at max effort, read
its level back, and give the owner its link; what waited on their yes is
finished where the yes was given. WHERE THE APP LEAVES IT TO THE OWNER TO
OPEN (the eighth in a row), they are given the whole message to paste, never a
line that points at a file: Dec 31, "That's it for the starter msg.  Be more
comprehensive" (docs/NEXT-SESSION.md).

## How work ships here

Implement → run the AFFECTED suites → commit with an explicit file list (never
`git add -A`) → push → PR → squash-merge. Quote the suite counts in the PR:
that local run is what justifies CI's PR-side trim.

- **Run the affected suites side by side:** `python3 harness/run_parallel.py
  -j 3 verify_parity.py verify_tools.py` gives each its own fresh server and
  re-runs ALONE any red suite that measures (release_run.py's tag) before
  believing it. A red beside others that goes green alone is INTERMITTENT, not
  ok (exit 3, both logs kept): quote both counts in the PR and say whether the
  red was load or a defect. (That second try is on the server it began with: a
  mend in a template or in Python wants a run of its own.) `./harness/run_harness.sh [suites]` is the serial runner and,
  with the seal, the record. A run reporting `skipped N` is not the run you
  think it is.
- **Name the affected suites one by one** (the ones that exercise the files the
  diff touches) and say in the PR the full battery was not run. The full
  battery is for a seal and for changes that rewire many suites; main's CI runs
  it after every merge. Grepping suites for common words is the full battery
  by another name.
- **Open the PR as soon as the new check is green** and let slower suites run
  alongside CI; update the description before merging. One PR per screen, not
  per fix.
- **A CHANGE TO WHAT AN EDITOR SHOWS EVERYBODY IS RUN WHOLE BEFORE IT MERGES**,
  on its own branch, by GitHub: `gh api -X POST
  repos/MrBlood/skribl-live-demo/actions/workflows/harness.yml/dispatches -f
  ref=<branch>`. Nothing is billed for it, and it runs while the owner looks at
  the pictures. (#1572 was run on the suites it seemed to need, and three
  faults of it were on Blooby for two hours; #1577 was run first, and its were
  found before anybody met one. Cal's rule, until the owner says otherwise.)
- **THE BREAKS FIRST, THEN THE LONG RUN, AND THE BOX QUIET WHILE IT RUNS.** A
  long run (the affected suites, three at a time) is started once the code
  has stopped moving, in a clean worktree of its own; every look, probe or
  first run beside it can turn a row that times something red. The breaks
  come before it: on Dec 24 each set of them changed the code or a row (a
  flag nothing needed, a row that stopped a file too early, a race, a row
  that never pressed the real button), and after the long run each would
  have cost it again. While it runs, write: the record, the pull request,
  the next change's rows on paper.
- After ANY change to `skribl/static/styles.css`, re-emit the player's CSS:
  `python3 harness/tools/cssgraph.py --emit harness/tools/css_live.json
  skribl/static/player.css`. If that changes `player.css`, run
  `verify_player_isolation` and `verify_jsstrip` with the affected suites: the
  player's CSS has a byte budget, and every Reduce Motion block ships to it.
- **A SUITE THAT BOOTS A SERVER OF ITS OWN ASKS `harness/owndb.py` FOR ITS
  DATABASE**, and never names a sqlite file for it: thirty-three suites, most
  of them the site's, did, so main's postgresql lane ran them on sqlite a second time, and until
  Dec 23 nothing checked what signed-in people do on PostgreSQL. A suite's own
  SQL is written so both engines take it (`true` and `false`, a value no
  longer than its column): run it once with `DATABASE_URL` at a PostgreSQL
  before it merges (harness/README.md, "A suite that boots a server of its
  own"). AND WHAT A DATABASE HAS PUT IN ORDER IS NOT PUT IN ORDER
  AGAIN IN PYTHON BY ITS WORDS: CI's PostgreSQL is made en_US, where the
  order of letters is a dictionary's (a before B); Python's and SQLite's are
  the bytes' (B before a); and this box's own PostgreSQL is the bytes' too,
  until its template is made en_US (harness/README.md says how). (Main red
  after #1490, the postgresql lane, one pair of addresses in five: Load more
  lost one of two cards at a tie across a page's end.) AND A SUITE LISTED AS THE SAME ON BOTH (`harness/shard.py`,
  `SAME_ON_BOTH`) THAT BEGINS TO POST OR READ A TABLE COMES OFF THE LIST: the
  sqlite lane goes red and names it.
- **A NEW TABLE RUNS `verify_socialauth`**: its empty-file chain row names
  every one of the site's tables, so a migration that adds one is red there
  until the table is named. (Main red after #1190: `social_answer_tiles`.)
- **WHAT EVERY PAGE OF THE SITE CARRIES RUNS EVERY SITE SUITE**: a change to
  `social/templates/social/base.html`, `social/static/social.css` or anything
  every page loads runs every `verify_social*.py`, not the ones its screens
  suggest: some hold the whole site to one rule (your own page names no
  person's ⋯; one dark media query). (Main red after #1260, the tips and
  cards.)
- **WHAT THE EDITORS WRITE AS A PAGE GOES RUNS `verify_linkpage`**: Back to
  Pad brings back the drawing the Pad wrote as it left, so that write is
  load-bearing. (Main red after #1254.)
- **AN ICON IN A SHEET'S ROW RUNS `verify_icons`**: it reads every sheet's
  rows off the site's templates and holds each icon to a sheet's one height
  (a `fit` drawing where a smaller one exists). (Main red after #1265.) A NEW
  ONE'S NAME IS LOOKED FOR FIRST: two macros of one name, and the later is
  drawn in both places, with nothing said (Dec 30: Make's line for a drawing's
  own words).
- **WHAT A LIBRARY ROW OFFERS, OR THE LIBRARY'S WORDS, RUNS `verify_galib`
  AND `verify_names`** beside `verify_library` and `verify_posted`: they read
  the row's ⋯ and the page's subtitle word for word. (Main red after #1266.)
- **A ROW IN A POST'S ⋯ RUNS `verify_editpost`** beside `verify_socialposts`,
  `verify_socialmute` and `verify_socialsafety`, which list the menu word for
  word: it opens your own post's ⋯ on a phone and reads how the sheet holds
  it. (Main red after #1273.) AND `verify_outcomes`, `verify_socialbookmarks`
  AND `verify_socialprofile`: a row more pushes down what is under it, and what
  "Who can draw back" says of a choice had gone under the screen's edge.
- **A DOOR ON YOUR FACE'S SHEET, OR A WORD ON A PROFILE'S FACE BOX, RUNS
  `verify_socialprofile`, `verify_previewcache` AND `verify_blink`**: the first
  lists the doors word for word and by size, the second finds the face in the
  page's own code. (Dec 31, both red here before the merge.)
- **WHAT A DRAWING IS CALLED TO A SCREEN READER** (its player's name, a
  tile's: `skribl/telling.py`, `social/words.py`) RUNS `verify_told`,
  `verify_socialposts`, `verify_socialposts2`, `verify_socialdrawback`,
  `verify_socialart`, `verify_socialletters`, `verify_socialcomments` and
  `verify_bloobread`, which quote it; `browsing.called`, `press` and `bare`
  read one, so a row says what it is about and not the whole name.
- **A SUITE THAT READS HOW IT WORKS WAITS FOR IT BY NAME** (`waits.help_in`):
  its pages are not in the Pad's or Flip's page any more, they come once the
  hand is still, as the ⋯ opens, or when they are asked for. BUT A ROW ABOUT
  WHAT BRINGS THEM ASKS FOR NOTHING, and keeps the hand moving: the wait asks
  for them itself. A change to when or how they come runs the twenty-six suites
  that touch it (`grep -lE "helpWatch|helpDrawer|askAnswer|bookRoot|SkriblHelp"
  harness/verify_*.py` finds most). (#1560: seven of them read it an hour too
  soon, and the wait put in an eighth hid that the site's own "How the Pad
  works" had stopped opening it at once.)
- **WHAT THE PLAYER LOADS RUNS `verify_player_isolation` AND `verify_jsstrip`
  TOGETHER**: they hold the same script budget, each in its own copy, and the
  first also weighs the link page's HTML. A budget raised in one is raised in
  both. (Main red after #1321.) AND `verify_seam`, which counts the lines of
  app.js the link page reaches, and `verify_inline`, which holds what a post's
  own player costs a host: four ceilings, each raised with its reason. (#1463's
  quick check, red on the third.) AND A CHANGE TO `inlineplayer.js` ITSELF RUNS
  `verify_plays`, forty seconds: it has a page with no time line under its
  player, as Flip's own card has. (Jan 1: a line said "in fewer letters", and
  nine of GitHub's jobs red.)
- **WHATEVER TAKES A DRAWING'S ROW, OR LETS GO OF WHAT IT HOLDS, IS ASKED WITH TWO
  PEOPLE, OR TWO TABS, IN THE SAME MOMENT**, on a database with two writers:
  save, delete, Back to your Studio, play and the admin's buttons, each beside
  each of the others, from addresses of their own. And what a cold read had
  mended is read cold again before it goes in, UNTIL A READING FINDS NOTHING.
  (Jan 1, each song kept once: green, its breaks red, and a saved change could
  be lost; it never went in. That afternoon, two tabs on one post: five readings,
  and each of the first three found a fault the mend before had brought.) What
  takes more than one row takes them in the one order SOCIAL-SITE 181 says, and
  all the breaks are made once more at the end.
  `verify_atonce` makes every two of them happen: A NEW BUTTON THAT DOES ANYTHING
  TO A POSTED DRAWING GOES IN ITS LIST, and the suite is run with `DATABASE_URL` at
  a PostgreSQL. (Asked of every pair, and not of the one the fault was found in,
  it found eight more that were live.)
- **A ROW THAT SLIDES SIDEWAYS IS `position: relative`**, and a page is asked how
  wide it is with that row FULL: what stands over a tile, and the words only
  heard, are otherwise held by the page and stretch it past the phone. (Live
  until Jan 1: a post with four draw-backs, its bars under the screen.)
- **WHAT SKRIBL'S OLD GALLERY PAGE STYLES, A HOST'S PAGE WEARS: A CHANGE THERE
  RUNS `verify_standin` AND `verify_seam`.** The first `<style>` of
  `skribl_gallery.html`, and the sheets it links, are made into
  `gallerysection.css`, the one sheet a host's own page loads for Skribl's
  Gallery section; so a rule there for `html` or `body` is a rule for the
  host's page. What is the page's alone goes in its second `<style>`. And the
  made sheet is made again after the edit, not before it. (Main red after
  #1494, both lanes: the turned phone's line for `html`, put in the first
  block, reached a host's page; and the sheet had been made again before
  that line went in, so `verify_seam` was red here first and was mended
  without the question it was asking.)
- **WHAT STANDS ON THE PAPER'S EDGE, OR CHANGES THE PAPER'S SIZE, RUNS WHAT ELSE
  OPENS THERE**: `verify_replayspeed`, `verify_drawerside`, `verify_musicdoors`,
  `verify_visual`, `verify_tips`, `verify_hello`, `verify_layout`, `verify_a11y`,
  `verify_identity`, `verify_bigcanvas`, `verify_padcanvas`, `verify_padedges`
  and `verify_drawfull`, on both editors. And it is
  looked at with everything that opens from the bar open, a hint too: some hide
  from a browser that is automated. (Main red after #1572, seven shards: the
  two tabs lay over a desk's watching speeds, live for two hours.) AND THE
  SHAPE A NEW DRAWING STARTS IN IS READ BESIDE THE LIVE ONE'S, on phones,
  tablets and desks: 26px more to stand in had tipped it at nine windows of
  forty-eight, nearly always into one that shows smaller, and no suite said so.
- **WHAT TAKES THE MARK'S PLACE IN THE BAR RUNS `verify_socialart`**: a post's
  link picture reads the host's mark off the editor's page (`lib/postedcard.js`
  `hostMark`), and with the pill there it signed itself "Skribl Pad".
- **A NEW CONTROL IN A DRAWER OR A BAR RUNS `verify_helpclaims`**: it reads the
  name of every one of them and asks that How it works describes it. (#1463,
  caught here with three.)
- **A SUITE THAT OPENS A DRAWER ASKS WHICH WAY IN THIS WINDOW HAS**
  (`browsing.way_in`, or `browsing.pad_drawer`, which presses it): on a desk a
  tab down the side, elsewhere the button in the row. A change to either, or to
  where a drawer stands, runs `verify_sidetabs`, `verify_drawerside`,
  `verify_drawerstays`, `verify_learncard` and `verify_drawfull`. (Dec 28:
  twenty suites waited half a minute each for a button a desk no longer has.)
- **WHAT THE EDITORS' PAGE HOLDS RUNS THE SUITES THAT READ THE PAGE**, and not
  only the ones about the new thing: `verify_a11ypages` (every icon hidden or
  named), `verify_theme` (every colour a token), `verify_dots`, `verify_amber`,
  `verify_drafts` and `verify_composer`, on both editors. And a new element is
  not the first of its kind on the page without a thought: a second canvas above
  the pad was "the canvas" to three suites. (Main red after #1476, eight shards.)
- **A PRESS ASKS NOTHING OF A FILE THAT MAY STILL BE ON ITS WAY.** The Pad can be
  drawn on while its later files come, one behind the other: a call from an early
  one into a later one says `window.name &&` first. (#1474: the first line lost;
  `verify_padopen` holds a file back and draws.)
- **WHAT IS LAID OVER A CONTROL TAKES ITS REFUSALS WITH IT**: the control's id
  and its class are looked for in every script, and what each asks of it is
  asked of the new thing too. (The Flower, Dec 31, before anybody met it: a
  button of its own over the rainbow walked around "The background is
  theirs.", and a draw-back's paper opened a flower that changed nothing.
  `verify_socialdrawback` 16.) AND A THING THAT CAN BE OPENED IS CLOSED BY
  ESCAPE FROM EACH WAY IN: opened with a mouse, the keys are nowhere, and a
  listener of its own hears nothing. AND WHOEVER
  MEASURED WHAT WAS THERE MEASURES WHAT IS NOW: its class and its id are looked
  for in every script, the host's too. (The quiet player, Jan 1, before anybody
  met it: a signed name, its words with it, was under the marks, and Draw back
  stood on the drawing, since two other files read where the old line was.)
- **WHAT MAKES A VIDEO RUNS EVERY SUITE THAT MAKES ONE**: `grep -l
  "exportVideo\|SkriblMp4\|MAKE_VIDEO" harness/*.py`, and read the scripts of the
  lanes that run only after a merge (`firefox_smoke.py`, `webkit_smoke.py`):
  they press the same buttons. (#1476: three that main would have found, found
  by looking.)
- **THE MERGE GATE'S OWN LIST RUNS HERE BEFORE THE PUSH**: `harness/gate.sh`, a
  minute and a half side by side. A red gate is a wait for nothing. (#1476, red
  on `verify_hostseams`: a new word on the credit's row.)
- **A SUITE THAT GAINS ROWS IS TIMED AGAINST ITS TEN MINUTES ON CI.**
  `run_harness.sh` stops a suite at 600 s (a few have a line of their own
  there); `run_parallel.py` stops none, and since Dec 23 names any that took
  over four fifths of its limit ("NEAR CI'S LIMIT"). Time it alone, then split
  it (a second file through runpy, as verify_socialposts2.py) before the push.
  (Main red after #1485: verify_keepdrawing, twenty-six rows more, eleven
  minutes here, cut off at ten there with every row it had read green.)
- **A FILE MOVED OUT OF THE FIRST OPEN HAS EVERY USE OF WHAT IT GIVES READ, THE
  GUARDED ONES FIRST.** A call that says `window.X && window.X.f()` throws
  nothing when X has not come, and does nothing: the guard keeps the error
  away, and the behaviour with it. So what another file asks of it either
  moves to a file that is there, or waits for it by name
  (`skriblLoadHelp().then`). And the suites of every file that asks
  something of it are run, not only the ones about its own screen: the
  suite that went red names neither the file nor what it gives. (Main red
  after #1488, both lanes: a draw-back asked lib/drawalong.js, which comes
  later now, to keep its notes off its pill; verify_socialdrawback.) AND
  WHICH PAGES LOAD A FILE IS READ OFF THE TEMPLATE, NOT REMEMBERED: the
  first mend moved the code into a file "both editors load", which only a
  composer does, and verify_book caught it before the push.
- **A FILE A CHECK HOLDS BACK IS HELD BY A SWITCH**, and let go by turning it:
  a file may be asked for twice, and one let go once holds the second asking for
  good. (Main red after #1575, `verify_padopen`; `verify_learncard` the same
  afternoon.)
- **A NEW FILE IS ONE NO PHONE HAS YET, AND ON A WEAK SIGNAL IT MAY NOT COME**, at
  the first open after an update, which is the only one that counts. So a file
  the editors' keeping leans on is held back in a check (`page.route`), the page
  drawn on, closed, and opened whole: nothing drawn is lost, and nothing kept is
  lost to the visit. Code MOVED into a file of its own is a new file. (#1565's
  cold read: moving a hundred lines had made the Pad's whole saving stop, with
  nothing said, where that one file did not come. `verify_flipbytes` 10 and 11.)
  AND WHAT TAKES A BUTTON'S PLACE ASKS WHETHER ITS OWN FILES CAME, and gives the
  place back where they did not. (The side tabs, Dec 28, read cold: four tabs
  that did nothing, and Photo and music nowhere. `verify_sidetabs` 12. Dec 30,
  the fan of papers in Undo's place: this rule was here, two days old, nobody
  asked it, and there was no Undo. THE RULES THAT NAME WHAT A CHANGE TOUCHES
  ARE READ AGAIN BEFORE ITS LONG RUN, each asked of it. `verify_start` 2.)
- **A CHANGE TO TEXT'S DRAWER RUNS `verify_text` AND `verify_bloobyletters`**, whichever style it is for: the first
  names the styles, the kept settings and every button's size, the second his letters, both outlines and the file that
  comes after the page. (Dec 26: each caught what the other did not.)
- **A NAME IN THE SITE'S WORDS RUNS `verify_brand`**: the product's, the
  mascot's or the full-screen feed's, in a template, the site's Python or its
  scripts, even as a fallback nobody should ever see. Each is said from
  `social/brand.py` (`brand`, and `flows_ui` for the feed), and the suite
  reads every file for one typed out. (Main red after #1425: a sheet's
  fallback for the feed's name.)
- **WHERE SKRIBL'S TOKEN COMES FROM RUNS EVERY SUITE THAT SENDS IT**: a
  change to what sets or reads the `skribl_csrf` cookie (skribl/security.py's
  hooks) runs each suite that sends `X-Skribl-CSRF` (grep for it), not the
  ones the change suggests: a client may have taken its token from wherever
  it happened to be set. (Main red after #1435: verify_editpost's client had
  taken the token a Skribl file set in passing.) AND IT IS LOOKED AT ON A
  PERSON'S FIRST PAGE AFTER SIGNING IN, in a browser with its pictures
  loading: the token from before is not theirs, so every answer that may set
  one sets a new one, and the browser keeps the last. (Main red after #1442
  and #1446, #1435's too: each picture's token replaced the one the page had
  read, and its post was refused; a person made with no face.)
- **A WAY BACK IS PRESSED UNTIL YOU ARE OUT OF IT**, from each way in, after a form
  and from a nudge. (Dec 29: Settings' arrow went round and round between two
  pages, with every suite and the whole battery green: each row had pressed it
  once. A cold read found it.)
- **THE POST SHEET HAS A ROW UP AT A TIME, AND DOORS TO ITS ROWS ELSEWHERE**: a
  check puts one up first (`browsing.post_row`); a change to the sheet runs
  `verify_postchoices`, and `verify_socialcomments` 54 and `verify_socialdrawback`
  25, which open it from a host's "Change". And a phone in a check has its home
  bar (`harness/tools/ownphone.py`): 34px decided whether a row fitted.
- **WHAT CHANGES FOR EVERY MEMBER RUNS `verify_socialapp` AND `verify_socialapp2`**:
  they read the list of files a member's Pad asks for ahead of time, and which of
  the site's pages fit a phone whole. (#1617, the names: both red on GitHub's
  whole run and neither among the eighteen suites it seemed to need.)
- **WHERE A POST SENDS ITS MAKER (`go`) RUNS `verify_signing`** beside the Pad's
  and the composer's own suites: it reads the address whole. (Dec 30, the note
  that lets Blooby leap, red here before the push.) AND A CLIP OF HOW IT WORKS
  FILMED AGAIN RUNS `verify_book`: it can come out another shape, and the page
  keeps each one's.
- **A NEW ADDRESS RUNS `verify_social`** (SOCIAL_PART=1 is enough): the site
  and Skribl share the top of blooby.app since Dec 21, and where two rules
  want one address the second is there and never seen, with nothing said. The
  check asks every address whose page comes back. In the harness, "/" is
  Blooby's Home; the Pad is asked for at its own address, /skribl-pad.
- **NOTHING ON THE SITE'S PAGES MAY LEAN ON ITS SERVICE WORKER BEING THEIRS**
  (`serviceWorker.ready`, `controller`, a worker's `navigate()`): its folder
  is /social/, the pages are at the top, and the worker there is Skribl's.
- **A CHANGE TO WHERE THINGS LIVE IS REHEARSED, AND READ COLD** (an address, a
  cookie's path, a service worker, the manifest): `harness/tools/rehearse.py`
  runs the version before it with somebody signed in and pages open, starts
  this tree in its place, and puts the old one back; and a reader is given the
  code and what it is for, never the reasoning. (Dec 21, the move to the top:
  the suites were green and the cold read still found three faults.) AND IT
  IS NOT CALLED FIXED, TO THE OWNER OR IN A PULL REQUEST, UNTIL BOTH ARE DONE,
  where what lives is what a person made as much as an address: where a
  drawing's photo is kept is such a change. (Dec 25: the two-tabs fix,
  thirty-six rows, forty-two breaks and eighty suites green, and rehearsed,
  was told to the owner as "Fixed for the Pad"; its cold read found seven
  faults, two of them ways to lose a wrapping paper.)
- **A RED IN ANOTHER ENGINE IS A FAULT UNTIL IT IS SHOWN NOT TO BE.** Called the
  check's, it is not mended until the mended check has been asked again IN THAT
  ENGINE, and the change waits for its answer. (Dec 29: sliding a name was red in
  the iPhone's engine, put down to a sheet read while it rose; the check was made
  to wait, the change went in, and the same numbers came back red. It was a real
  fault, on every computer, and this box's browser had been a phone in that row.)
- **APPLE'S OWN iPHONE, FOR WHAT ONLY AN iPHONE CAN SAY** (Dec 27): its
  keyboard, its magnifier, a chosen word's handles, a page under the
  keyboard. GitHub's standard Macs run Apple's iPhone 17 simulator, and cost
  a public repository nothing (GitHub's own billing page: "The use of standard
  GitHub-hosted runners is free: In public repositories"; a "large" or
  "xlarge" Mac bills, so never one). On `cal/lab-iphone-engine`,
  harness/lab/iphone: a page in harness/lab/type, what a finger does in
  `Typing.swift`, `[iphone]` in the commit's message; about ten minutes later
  the job's log has what was said and the pictures (`read.py` puts them back
  together). Its first day it found four faults nothing here could show. It is
  slow (a key a second) and has no finger, no dictation and no owner's eye.
  AND A LAB JOB'S "SUCCESS" IS ITS LAST COMMAND'S: its count is read in its log.
  AND A "NOT TESTED HERE: AN iPHONE" IN THE RECORD THAT IT CAN ANSWER IS ASKED OF
  IT WHEN IT IS MET. (Dec 31: a photo's Blur had done nothing on an iPhone for
  three weeks, under those very words.)
- **WHAT ONE PAGE KEEPS FOR ANOTHER IS ASKED OF THE iPHONE'S ENGINE, IN THE
  APP, WITH ITS WORKERS THERE, before a word of it is said to the owner.**
  WebKit keeps three sets of copies (for a page with a service worker behind
  it, for one with none, by a worker itself) and lends none to another; Chrome
  lends them all. The splash idea was measured at three seconds saved, in
  Chrome, its workers blocked by the rig, and would have given an iPhone's app
  the download and nothing else; CI's walk (`webkit_smoke.py`) said so. Where
  this box has no engine, a side branch with one small workflow of its own asks
  it in five minutes, for nothing, and is never merged.
- **A CHECK ASKS FOR A PAGE AT THE ADDRESS PEOPLE USE.** Ninety suites had asked
  "/" for the Pad six weeks after it stopped being the Pad's at blooby.app.
- All work goes on the branch the session names; it is reused across PRs.

**A TEXT CONTROL UNDER 16px MAKES iOS MAGNIFY THE PAGE.** Every `input`,
`textarea` and `select` that takes text is at least 16px, on any new surface or
sheet (`verify_a11y` A11Y 11b reads the computed size on all five pages,
including fields built on demand). And never `maximum-scale=1` or
`user-scalable=no`: that takes pinch-zoom from everybody (A11Y 11).

**Gates that bite, in `verify_docs.py`:** every `lib/*.js` is named in some
`.md` (START-HERE's module index); no document names a repo file that is not
there; no doc hand-types a tree hash or an assertion count outside the
generated `<!-- HARNESS-COUNTS -->` stanza. Point at the generated record.

## Calibrate the instrument before believing it

**Run every new check against one case you know is BAD and one you know is
GOOD. If it cannot tell them apart, the instrument is wrong, not the tree.** A
green check is not evidence until it has been shown to go red. (v281/v282 made
as many broken instruments as real defects: a route gate keyed by path alone,
a packaging check that never opened `alembic.ini`, an ink measure that read a
blank page as full, imports that parsed but did not import.)

- **A MUTATION TO A TEMPLATE IS INVISIBLE UNTIL THE SERVER IS BOUNCED**: Flask
  runs with `--no-reload` and caches compiled templates. Restart it and confirm
  with `curl` before believing either colour. Static `.js`/`.css` need no bounce.
- **AND A RECT IS NOT A PAINT.** Ask visibility of what is painted
  (`document.elementFromPoint` inside it), never of coordinates: a clipped
  element keeps its rect and loses its pixels.
- **A SCREEN'S SCALE IS ASKED OF A BROWSER THAT IS ITSELF AT IT**
  (`--force-device-scale-factor=1.25`, and no viewport of its own), never of
  one told to imitate it (`device_scale_factor`), which rounds as no screen
  does: on Dec 28 an imitated 125% showed a drawer soft that is crisp on a
  real one. AND A SIZE IN THIRDS OF A PX IS ONE A BROWSER ROUNDS, up and to the
  left: what has to be even is whole dots (css `round()` by `--edge`). AND AN SVG
  AND A CANVAS LAID OVER IT ARE HALF A PX APART IN THE iPHONE'S ENGINE wherever
  they stand at a half: one is drawn at its true half, the other on a whole one
  (Dec 30, a line of writing that moved as it began to go). What must not move is
  one element from beginning to end.
- **TWO THINGS ARE CALLED THE SAME ONCE EACH HAS BEEN OPENED AS IT IS MET**, and
  the one screen laid on the other at several moments; never with one's own
  numbers handed to both. (Dec 30, "Is the mist the exact same as in artifact?":
  Cal had said so, and its violet was up to 7 parts in 255 off.)
- **Mutate per COMPONENT, not once per change.** One revert can go red for one
  part while another part's assertion pins nothing. **When two surfaces share a
  fix, they may need DIFFERENT assertions**: pin the one that can fail the
  user's scenario with that scenario, and the one that cannot with the
  property the fix governs. (v212: Flip's `reveal()` repainted both canvases,
  so Flip could not fail the scenario and its copy of the assertion pinned
  nothing.)
- **For calibration, run only the part that matters**: a trimmed copy of the
  suite (fixture plus the section) shows red/green in seconds; run the whole
  suite once at the end.
- **Do not edit mechanically where prose and code interleave.** Comments are
  prose and need reading; scripted passes over the stylesheets damaged them
  three times.
- **For a change that touches many suites, the sample IS the full run.** Commit
  before running it, so the work survives being wrong.
- **A CHECK FOR ABSENCE MUST MATCH THE MECHANISM, NOT THE WORD**: the tag, the
  token, the parsed structure, never the sentence around it. And do not write
  an example of a machine-read literal in prose the machine reads. AND A SHORT
  WORD IS NEVER LOOKED FOR IN A PAGE'S CODE AS BARE LETTERS: a page carries
  random keys (a token, a push key, each post's id), and three letters sit
  inside one by chance about one page in 900. Ask for it where a person could
  read it, between things that are not a key's characters. (Main red after
  #1499, one row of verify_sociallikes: "Xia", and nothing of hers shown.)
- **A POPULATION THAT SPANS ROUTES CARRIES THE ROUTE IN ITS IDENTITY**: key a
  cross-page census by `(route, id)`; same markup is not same behaviour.
- **A ROW ABOUT WORDS FITTING IS READ IN CI'S FACE BEFORE IT MERGES.** CI's
  Linux has no Inter: it draws the site in DejaVu Sans, wider than any face
  here, and 600 as bold. A row that says "this sample fits" is a fact about
  a font; say the rule (its own width against the room it has) and pin the
  room. To read a page as CI does, a copy with the stylesheet's font set to
  "DejaVu Sans". (Main red after #1036: a name whole in Inter by 8px, cut
  in DejaVu Sans by 3; it had fitted there by one.) THE EDITORS ARE NOT:
  their font list ends in plain sans-serif, which Chromium takes as Arial,
  so CI draws Pad and Flip in Liberation Sans. A fontconfig that leaves
  Inter out reads both as CI does, no copy needed (FONTCONFIG_FILE; check
  with CDP's platform fonts). (Main red after #1047.)
- **An assertion that can only pass while the work is OUTSTANDING is a TODO in
  a test's clothes.** Invert it to guard the achievement.
- **A CHECK OF MOTION MUST NOT HELP THE MOTION.** Reading a moving thing's box
  on every frame works its style out, and a glide that would never start (a
  new element told its end before it was ever styled) starts under test. Ask,
  two frames after the move begins, whether it is under way
  (`getAnimations()`), in a page that does not read it every frame; and film
  it when in doubt, a recording reads nothing. (Dec 13: the Studio's shrink
  had landed in one frame since it was built, under a check that read it
  every frame and started from its own first sample.)
- **A STEP OF A GLIDE IS TIMED BY THE FRAME'S OWN CLOCK**: what
  requestAnimationFrame hands over, or `document.timeline.currentTime`; never
  `performance.now()`, which says when the check's turn came. (Main red after
  #1458, one row: a turn held up behind other work made two frames' ordinary
  travel "152px in a 13ms frame".) AND A STEP IS JUDGED FOR A FRAME OF
  ORDINARY LENGTH: a read that comes after a frame three frames long is
  three frames' travel, not a jump. (Main red after #1512, a row older than
  this rule: verify_socialapp's steps, "208.9 of 439.3px" in one read on a
  runner that held the page up for a twentieth of a second.)
  AND WHERE A GLIDE SETS OUT IS A FRAME'S OWN TIME TOO: the frame a glide
  begins in is often the one read latest, its task having just run. (Main red
  after #1515 and #1517, rows older than the rule: verify_sheetstill's glides
  and verify_socialposts' fade, which had 0.1 to spare.) It was in
  verify_socialfollow's pill until Dec 24 (main red after #1526, a fade's step
  of 0.65: made to happen with one frame held up before its read, then
  mended), and in verify_sociallikes' rising heart until Dec 28 (main red after
  #1583: a page held up is put on the browser from outside the suite, at a
  glide's start, middle and end). The same clock is still in three of
  verify_socialdrawback's recorders (FRAMES21, GLIDE22, and the card that
  grows): mend each when it is red, by that recipe. (Dec 29, twice more: verify_wholesong
  and verify_sheetstill. THE RECIPE IS ONE LINE: hold the page up for longer than the
  glide lasts, and see that the row stays green while a real hop is red. AND WHAT A
  CHECK TURNS DOWN IN A PAGE TO MAKE A POINT, IT TURNS BACK UP: verify_problem made
  twenty seconds a fifth of one, and the real request after it had no more.)
- **A CHECK WAITS FOR THE THING, NEVER FOR A PAUSE OF ITS OWN CHOOSING**, when
  the thing is another program's to bring: a list filled as its answers come,
  a drawing an editor hands back. A pause is a guess, and a busy runner
  outlasts it. (Main red twice on Dec 24, both in lanes that run only after a
  merge: the Firefox smoke read the Library's list 0.9 s in; the iPhone
  engine's walk looked for a handed-back drawing 0.9 s after Done, and then
  waited half a minute for a button a draw-back does not show.)
  AND A PAGE GIVEN A NEW SIZE IS WAITED FOR BY NAME (`waits.sized`): the call
  comes back before the page has it, and in a phone's page the browser moves
  the page as the size comes, so a scroll made before it is undone. (Main red
  after #1515: verify_sheetswipe's door, "522px in a 17ms frame".) AND A GUESS
  AT A RED IS MADE TO HAPPEN BEFORE ITS MEND: the suite untouched, one thing
  done to the browser it drives (`harness/tools/unwell.py`: the line, the
  processor, the fades, a page that keeps stopping, one at a time). AND A STAND-IN FOR WHAT IS THERE FROM
  THE START (a wide face) IS PUT IN FROM THE START, and a task timed by the clock
  on the wall is asked up to three times, one good one being enough: a machine
  that looks away makes it longer, never shorter. (Main red after #1620, both.)
- **NEVER `git checkout` OR `git stash` A FILE THAT HOLDS UNCOMMITTED WORK.**
  Read an old version with `git show <rev>:<path> > /tmp/copy`; fix forward.

## Contrast and consistency: every change, every sheet

The owner, after v323: "I think we are drifting. We need to check contrasts
and consistency on all our changes, and future changes."

- **A CHANGE TO A SHEET, A COLOUR OR A TOKEN RUNS `verify_contrast` AND
  `verify_contrastdark`** (light and dark, one half each since Dec 5): every
  word on every sheet (the menu and its pages, Your drafts, Export, Report,
  Post, How it works, Tune), Pad and Flip, light and dark, phone and desk,
  read against what is painted behind it; then each surface the same on Pad
  and Flip, and every sheet the menu opens one paper.
- **A MOCK QUOTES ITS CONTRAST** beside "now", on the ground it proposes, and
  says what it does to every other surface of the same kind, not only the one
  the owner pointed at.
- **THE OWNER'S RULES FOR MEASURING COLOUR** (their specification for the
  audit of Nov 21, in its words): "Never infer WCAG compliance from OKLCH L
  values alone"; contrast is said as a pair, ink on ground, as painted;
  "Do not use Delta E as an accessibility metric"; "Never evaluate a
  translucent token in isolation." That audit, and what waits from it, is
  `docs/COLOR-AUDIT.md`. Every token in both themes is
  `docs/COLOR-TOKENS.md`: make it again (`harness/tools/coloraudit.py`)
  rather than trust an old one.
- **SAME ROLE, SAME TOKEN.** A sheet the menu opens wears `--menu-paper`; a
  card `--menu-card` with `--menu-card-line`; a choice the one pill; an action
  `--accent-fill`; small violet words `--accent-ink`; secondary words the
  sheet's ink. A new value for a role that has one is drift unless the owner
  chose it.

## Checking buttons: the centring tool, when something looks off

The owner: "The centering script/harness should be used whenever checking
buttons in the future," then "make the centring check take a couple minutes
at most. I can visually tell when things look off if need be," and at v322:
"It really hasn't found too many actual problems." So
**`harness/check_centring.py` is optional**: run it when something looks off,
with a server up: about two minutes, the two editors and the link player on a
phone in dark and a desk in light. `CENTRING_FULL=1` is the full sweep (every
page, six screens, three faces, about 17 minutes), for rewriting the list. It is `check_*`: not in a bare run
or a seal. `harness/centring_baseline.json` only shrinks: a new finding fails;
a fixed one comes off with `CENTRING_WRITE_BASELINE=1`, and the full sweep
fails until it does. Its measurements are in this box's fonts, so a fix is
font-independent (a drawn mark, `text-box` trimming), never a nudge tuned to
Liberation Sans.

## Mistakes from the dock and readout round: do not repeat them

- **A CHANGE TO THE HEADER OR THE DOCK RUNS `verify_pointerpad`**, with
  `verify_ux`, `verify_layout`, `verify_sizeclass`, `verify_a11y` and `verify_a11ypages` (anything
  touching what `body.stroking` does too).
- **DO NOT TUNE AN OPTICAL NUDGE TO THIS CONTAINER'S FONTS.** The owner renders
  Segoe UI (Windows) and SF (iPhone); this box has neither. Align with
  `text-box: trim-both cap alphabetic` and assert in more than one face.
  Segoe UI has no 500.
- **"IT DOESN'T SHOW ON MY PHONE" IS A STALE PAGE UNTIL PROVEN OTHERWISE.**
  Give a one-glance tell for the new build and ask for a reload. No WebKit
  here, so an iPhone engine bug cannot be reproduced; say so.
- **NEVER CITE A RUN THAT DID NOT REPORT.** Killed, interrupted or still
  running is "not run".
- **A SHARD'S LOG CARRIES A STAGED FAILURE.** `verify_runreport` prints its
  own example of an intermittent suite (verify_videoexport, "beside others,
  green alone") in the very words of a real one. Read a shard's failures off
  its `verify_x.py: FAIL` lines, never off every "WHAT FAILED" block. (Dec
  6: two shards' reds were blamed on it; they were a check of Cal's that
  had not been read in CI's face.)
- **RESTATE THE TARGET BEFORE MOCKING OPTIONS**, in one line naming the element.
- **A MOCK MUST MEASURE WHAT THE OWNER SAW**: ink centres and computed weights,
  both themes, phone and desk, before and after.
- **A PHONE IN A MOCK IS A TOUCH PHONE** (`is_mobile`, `has_touch`). A mouse
  page at phone width keeps the desk's 22px media-card margins, so each
  drawer button is 10px narrower than on a phone: the Play mock (after v330)
  said the words on the owner's phone ran 2.4px past their button, where a
  touch phone had 8px to spare.
- **AND THE OWNER'S PHONE IN A MOCK IS THE PAGE THE APP IS GIVEN, NOT THE
  GLASS** (`harness/tools/ownphone.py`): 402 by 812 under the status bar,
  the home bar's 34px kept at the foot, the page scrolling in a frame.
  Dec 24: "Your own post, after a friend draws back" was pictured at 402 by
  874 and said a drawing would stand 302 by 537, "12% smaller"; on the
  owner's phone it stands 248 by 441, 22% smaller, and the owner had said
  "All yes" to the first. The record had the frame, measured off the
  owner's own pictures a month before ("The moving bottom bar"). A mock of
  a screen with anything on its foot is taken in that frame; the build is
  looked at in it before the yes is read back; and a yes on sizes that were
  wrong is asked again, the mistake said first and nothing merged. ITS KEYBOARD IS
  403px OF THAT 812, never 336: the keys, and the bar the phone lays over them (Dec
  30, a yes on a small sheet over a keyboard drawn without it; `ownphone.KEYS`).

- **A MOCK THAT CAN BE PRESSED IS PRESSED IN THE iPHONE'S ENGINE BEFORE THE OWNER
  SEES IT**, and what holds a word is sized by that word, never by a guess at
  its letters. (Dec 27: "It's not ready. Words don't fit in the tabs": an
  iPhone's letters are a fifth wider than this box's; and the far side of a
  turning paper showed through, mirrored, on the owner's phone and nowhere
  here.) This box has no WebKit; GitHub has. Push the page and a script to
  `cal/lab-iphone-engine`, whose one workflow runs it there, and the pictures
  come back in the log: about two minutes. AND WHAT WILL LIVE IN TWO PLACES IS
  TRIED IN BOTH BEFORE ONE WAY IS PICKED: the same tabs stand on a post, where
  a drawing is watched, and in the Pad, where it is being made. Cal had picked a
  way on the post alone; in the Pad it looked like losing the
  drawing, in one look.
- **THE PICTURES CAL LOOKS AT ARE ON THE OWNER'S SCREEN TOO**, as they are made.
  (Dec 28: "It rides high in dark" was said of one, before the page had it, and
  was right by two thirds of a px.) So none is made that would mislead somebody
  who sees only it: not one that is out of date, and what it shows is said
  beside it. AND A THING IN A SLOT IS MEASURED BY WHAT CAN BE SEEN OF THE SLOT,
  in light and in dark: it was in the middle of one whose upper edge was black
  on a nearly black bar.
- **THE OWNER'S PHONE SETS A PAGE'S WORDS A QUARTER LARGER, AND PUSHES THEM DOWN
  WITH IT** (an artifact, in the app; read off their own picture, Dec 28: 13px
  drawn, 16 seen, and 4px low, since a line-height in px grows too). So a phone
  pictured in a page holds its words to their own size
  (`-webkit-text-size-adjust: 100% !important` on it and on all in it; the
  page's own words may grow), and a mock IS LOOKED AT WITH THE PAGE'S TEXT AT
  124% BEFORE IT IS SENT: Chromium as a touch phone does it
  (`document.body.style.webkitTextSizeAdjust = '124%'`). AND NOTHING WITH WORDS
  IN IT IS SIZED BY `zoom`: an iPhone that has been told a text size leaves the
  words out of it, and only an iPhone says so (`[iphone-look]` in the commit's
  message, on `cal/lab-iphone-engine`: Apple's own, its pictures back in seven
  minutes, for nothing). A whole day's mocks had been judged so ("The words you used look a little big"; very likely "Words
  don't fit in the tabs" too, the day before), and nothing here had shown it.
- **A PICTURE THE OWNER SENDS IS READ FOR WHAT MAKES IT GOOD, NOT COPIED FOR WHAT
  IT IS MADE OF.** (Dec 28: a walnut slider in a groove, sent for its detail;
  Cal gave Blooby a walnut one: "to copy the wood? That seems weird".) Say in a
  line what is taken from it (its light, its shape, how it moves), and make that
  of something that is already Blooby's.

## Decluttering has a stopping condition

Clean up only when a targeted review finds a specific duplicated, stale,
contradictory or costly thing. **"Load-bearing" and "reason unknown" are valid
outcomes, not invitations to keep searching.** No percentages, clutter scores
or recurring scans. Time is a cost: a check or habit that slows every change
for nothing is a target.

## Sealing a release

**SEAL ONLY WHEN THERE IS A REASON.** The owner, after v329 took half a day:
"we don't need to seal so frequently." A seal is about six and a half hours
of this box running alone (216 suites at v331; three hours at v329). Seal for
an outside audit, for a release someone is handed,
or when the owner asks; not at the end of a session, and not because changes
have piled up. Between seals, every merge is covered by main's full run after
it (sixteen shards on sqlite and ten on PostgreSQL, the MP4, Firefox and WebKit lanes). A
handoff says "not sealed since vNNN" and that is fine.

Before a seal, `release_run.py --dry-run` (with the venv first on PATH) asks
in about a minute what would sink it: a python3 without Flask or a Chromium
that launches, a server, browser or suite already running, port 5001 taken,
a face CI never draws. The real run asks the same and refuses with exit 2.
It also says what the run's pages draw in (it leaves Inter out itself,
`harness/ci-fonts.conf`: this box's image prefers Inter, which CI has not)
and names each suite CI times above 80% of its budget: raise that budget
once, or split the suite, before the run.

**A RED RUNS ONCE MORE, ALONE, AND IS NAMED.** The owner, Dec 7, after the
v331 seal's six starts in fifteen hours: "Yes, add the re-run-alone rule". A
suite red in its batch runs again alone on the same frozen tree: green alone,
the seal carries on and the record names it red-then-green (RELEASE.md's
result line, the docs' stanza); red again, the seal fails. The PR quotes both
counts for each and says whether the red was the box or a defect.

Bump `SKRIBL_VERSION` in `skribl/core.py`, add the `DECISIONS.md` entry,
update the version lines in `README.md` and `ARCHIVE-README.md` (pinned by
`verify_docs`), then `harness/release_run.py` (it checkpoints and resumes on
the same frozen tree). On PASS, `harness/stamp_docs.py`, then commit, and check
with `stamp_docs.py --check` rather than re-running a suite.
`docs/SESSION-CONTEXT.md` §4 has the sequence end to end.

- **Do not edit a tracked file once a run has frozen its tree hash**; restart
  the run instead.
- **RESTORE `LAST-RUN.txt` ONLY WHEN THE RUN SHOULD NOT BE PUBLISHED** (a
  calibration, one-suite or red run). After a full green run, commit it with
  the stanzas; its counts cannot be reconstructed without another full run.
  (`stamp_docs.py` refuses a record that did not walk every suite, so a
  calibration run cannot reach the docs; the restore habit is still good.)
- **Do not run `run_harness.sh` AFTER the release run**: every invocation
  rewrites `LAST-RUN.txt`. Drive a source-only suite directly instead.
- **DO NOT RUN POSTGRESQL IN THIS CONTAINER DURING A SEAL.** Skipping
  `verify_postgres.py` locally is the designed configuration (CI's postgres
  job runs it); with the cluster up, `verify_hold`'s frame pacing went from
  1ms to 32ms and failed.
- **THE MP4 AND POSTGRES ATTESTATIONS HAVE TO BE PULLED INTO THE TREE, NOT
  MERELY DISPATCHED.** Dispatch `harness.yml` on the branch with the exact
  tree, write each job's attestation into `harness/MP4-ATTESTATION.txt` /
  `harness/POSTGRES-ATTESTATION.txt` before the run's final render (they are
  generated files and do not move the tree hash), and confirm
  `release_run.mp4_attestation(frozen)` says `verified`. If the artifact store
  is refused (403), transcribe from the job's own `cat` step; a bad
  transcription reports STALE and fails closed. Getting this wrong costs a
  full re-run.

## Spending: ask before incurring costs (owner's standing rule)

Never take an action that could create or increase a bill on any of the
owner's accounts (GitHub, Render, anything else) without an explicit yes:
larger or self-hosted runners, new or upgraded services or plans, a sign-up to
anything with a paid tier, or anything whose cost scales with use. When in
doubt, treat it as billing and ask, with a plain estimate.

**GITHUB ACTIONS DOES NOT BILL THIS REPOSITORY**: it is public and every job
runs on `ubuntu-latest`, a standard runner, so runs, dispatches, artifacts and
caches cost nothing. Runner SIZE and self-hosting are what would bill. Check
both facts before repeating either claim (the repo's visibility; `grep -n
runs-on .github/workflows/*.yml`), and do not ask permission theatrically for
something that cannot cost money.

## CI: turnaround, not money

Pull requests run the smoke job: the boot suite plus every suite that needs
neither a browser nor the shared server, in about a minute. The full harness
runs on pushes to main and on manual dispatch. Add a suite to the PR gate only
if it needs neither a browser nor a server; a gate that cries wolf gets
ignored. The trim is about wall-clock, not cost. Still ask before widening
triggers: how much CI noise a pull request makes is the owner's call.
