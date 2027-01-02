# harness/tools

**Not suites** — nothing here is named `verify_*.py`, so `run_harness.sh` does
not pick it up and it contributes no assertions. Two kinds of thing live here:
measurement utilities, and the pipeline that makes How it works' examples.

The measurement utilities need dependencies the suites deliberately do not
(`node`, `npm i acorn acorn-walk`), which is exactly why they are not in the
aggregate: a suite that cannot run everywhere becomes a skip, and a skip is not
coverage.

## How it works' examples

Every example in the panel is a real Skribl, made by driving the real editor
with pen input rather than by writing a file: what the panel replays is what
the editor recorded. All of these need the local server.

| file | what it does |
| ---- | ------------ |
| `handmotion.py` | how a hand moves a pen: timing, pressure, a power-law speed along curves |
| `artdraw.py` | `Stroke`s, and `draw()` performs them in the editor as CDP pen events |
| `artworks.py` | Pad's drawings (`ART`), each as its stroke order; traced ones read `art/*.json` |
| `flipworks.py` | Flip's loops, key poses first |
| `blooby.py` | Blooby, the mascot (built from Flip's waving loop), his trading card, the app's Home Screen icons (`blooby.py icon skribl/static`), and all of him in pieces for the places he turns up on the site (`blooby.py parts social/static`, which writes where each piece is into `him.js`) |
| `make_art.py`, `make_flip.py` | draw them and save `skribl/static/help/demos/<name>.json` (`make_flip.py blooby-card`: the trading card that waves -- the card kept under, Blooby's wave looped Forever) |
| `make_watercolor.py` | paints How it works' Watercolor example through the real Pad with a pen, from its plan (`art/watercolor-*.json`: each line's paints, brush, points, pressure and moment, and when the paper is dried), and saves `demos/watercolor.json`. The water keeps time with the hand, so it says how the time it took compares with the plan's and saves nothing past a tenth over |
| `art/night_song.py`, `art/night.py` | a whole song made of sums, and the drawing made for it, for the whole-song mock (FUTURE.md 6bf); nothing in the app uses them yet |
| `make_help_clips.py` | the screen clips, filmed from the real app in both themes |
| `review_art.py` | posts a drawing locally and renders it in the player, before anyone else sees it |

`verify_helpdemos.py` is the suite that holds the panel to these files.

`make_grow.py` uses the same pipeline for a mock rather than the panel:
Blooby growing from small to full screen on his star, waving, in the seven
takes put to the owner at v323 (FUTURE.md 6m), saved as `.skribl` files to a
folder you name. Nothing in the app uses it yet.

`make_flourish.py` writes `social/templates/social/_flourish.html`, the
owner's flourish under a word (a profile's chosen tab, the welcome's "draw
themselves"), read off their picture as a centre line and its tapered outline;
`--check` says whether the partial is what it would write (verify_social 4
asks it).

`make_hello.py` draws the first hello (lib/hello.js) the same way: the brand
mark, read from `_skribl_brand_mark.html`, written by the pen in its sweep of
colour, then its dot bouncing in, saved as the payload the app plays
(`skribl/static/brand/hello.json`).

`make_handwords.py` writes the empty canvas's words in the owner's hand
(lib/handwords.js: "Draw anything", "Draw page 1"; and "Write anything", for a
paper that opens on its words, kept on the server in `skribl/handwords.json`
so that nobody's first open carries it: `make_handwords.py server` writes that
one alone) with the real Text tool in
Skribl's style, and writes what the Pad recorded into that file's MARK block,
timed to about two seconds. It also trims How it works' snail to its strokes
for a post box's first look (`skribl/static/brand/hint-snail.json`), and draws
Flip's ball fresh through the real Flip (`flipworks.bounce_splat`, by
`make_flip.draw_flip`, which also sets a spec's page holds and Flip loop): the
bounce three times by its own loop, then the splat, to `hint-ball.json`.
`make_handwords.py ball` redraws the ball alone.

## The site's demo people

`demo_people.py` makes people on the site (/social) the way a person does,
for a demo the owner can look around in. Each comes in on a link from the
owner's Settings (an invite to join, or a sign-in link for someone already
there) with a passkey of their own from Chromium's virtual authenticator,
draws a face in the face sheet's Pad, and posts drawings performed in the
composer's Pad or Flip with this pipeline's pen (`artdraw.py`,
`artworks.py`, `flipworks.py`), so the editor makes each drawing's still
picture as it posts. A drawing posted straight to the API has none, and its
tile and player start on a blank canvas. Follows, likes, comments, reposts,
quotes, mentions and bookmarks then go through the site's own endpoints as
each person.

Its docstring has the usage. Rehearse on a local site first
(`practice_site.py`, below, does all of it; or by hand, `harness/bootstrap.sh`
and the links from `flask social invite` and `flask social recover
HANDLE`). The file it writes as it goes holds each person's
passkey and cookies, a key to their accounts, so it lives in a scratch
folder and never in the repository; without it, they come back in only on
new sign-in links. `--check` reads a site and changes nothing: every post
made shows its drawing's own picture, every face is set, and the old blank
drawings are gone.

`clockfilm.py` films a page of that Blooby a frame at a time by a clock of the
page's own (its timers, its frames, everything that moves), so a film of a new
thing is as smooth as a phone's however busy the box is, and lays films side by
side with a word over each. `wayfilm.py` films how a drawing's words come.

`practice_site.py` makes a LOCAL Blooby with those people in it, for looking
and for measuring (Dec 22): the app on a database of its own with what the
site's people need, an owner in on the first invite, Rook and Pip on the
owner's invites, then `demo_people.py`'s whole plan (faces, drawn posts, a
Flip, follows, likes, a thread, reposts, a quote, bookmarks). `practice_site.py
FOLDER [PORT]`, the folder a scratch one outside the repository (it holds
each person's passkey and cookies); `DEMO_FAST=1` for two drawn posts, a Flip
and no faces in three or four minutes, about twelve whole; run again it goes
on where it stopped; `--stop` stops its server; `--dressed` starts it as
blooby.app serves it (the Pad and Flip on their own pages in Blooby's own
dress: the way back, the Studio on the menu, posting on the site), which is
the one to walk as a person. Its docstring says how to
look as one of them (their cookies in a browser). A fresh local site is one
member on an empty Home and the live one is locked to its owner, so this is
how a session sees Blooby full. It found `demo_people.py` stale the evening it
was written: since Dec 8 the composer's Pad starts on "Post as art", and every
post the tool made was art called "Untitled"; it puts the pill on "Add to a
post" now. STILL STALE, AND SAID: its drawn answer under a comment stops on
today's site (a press in the comment's Pad times out), so the thread it makes
has words and no drawn comment; the run says so and goes on.

## Walking a practice Blooby

Three tools kept from the walk of Dec 24 (the owner: "Does it work?  Is it
beautiful?"), each run on `practice_site.py`'s folder with its site up, and
best `--dressed`, as blooby.app serves it; and a fourth from that night,
the owner's phone's own frame. None is a suite, and each writes outside the
repository.

`story_walk.py FOLDER` walks one small story on a phone and photographs
every step: a newcomer joins on an invite, types a line, is interrupted and
comes back, draws a hill through the real Pad, posts; a friend (Juno) draws
back a moon; the first artist comes back to Home, Activity and their own
post. Each step's picture, its seconds and anything the page complained of
go to `FOLDER/story-light` (`--scheme dark` for the other); `ids.json` there
names the post and `people.json` keeps the newcomer's cookies, so a mock of
that post has its scene. About a minute and a half. A second run with the
same handle signs in again rather than joining; `--handle` makes another
newcomer, and one more hill.

`tour.py FOLDER WHO` opens some forty-five addresses as one person (or as
`stranger`) and photographs each whole, at `--sizes` phone (402 by 874),
app (below), phone360, tablet, laptop or desk, and `--schemes` light, dark. For each it
says what broke: the page's own errors, every answer of 400 or more,
pictures that did not load, a page wider than its screen, controls under
30px. It is the white glove's camera (docs/THREE-DAYS.md, 6): run it as the
owner for the screens full, and as somebody new for them empty.

`ownphone.py` is THE OWNER'S PHONE AS THE HOME SCREEN APP FRAMES A PAGE,
for a mock, a look or the tour (`tour.py --sizes app`). A touch phone 402 by
874 is the iPhone 17's glass, not the page Blooby is given on it: from its
Home Screen icon the page is 402 by 812 under the status bar, the phone
keeps 34px at the foot for its home bar (so the bar stands 99px tall), and
the page scrolls in a frame, never the window. Kept from Dec 24, when a
page of pictures taken on the glass told the owner a drawing would stand
302 by 537 where their phone makes it 248 by 441, and they had said "All
yes" to the first. A module (`SCREEN`, `dress`, `frame`, `read`,
`home_bar`: its header says how) and a script: `ownphone.py URL OUT.png
[--dark] [--cookies FILE] [--wait SELECTOR] [--whole]` takes one picture
and prints what the page was given. It is Chromium told a size, an inset
and that it is the app: not an iPhone, and not Safari in a tab.

`authz_probe.py FOLDER` is one person against another's things: a member
tries what only a thing's owner or an admin may do (about thirty doors),
then nobody signed in, then the owner's own browser with no token and with
the right token sent from another site. Then the database is read again,
and its last line is what matters: NOTHING CHANGED. It goes through any
door it finds open, so it refuses a site that is not this machine's. Ten
seconds; run it after any change to who may do what.

## Mocks

`mock_comments.py` shoots the comment thread the owner said yes to on Nov 17
(docs/SOCIAL-SITE.md section 18). It runs the site on a fresh database of its
own, posts a thread through the site's endpoints, and lays the mock's look
over the real post page, on a phone and a desk, light and dark. Its second
round (`MOCK_ROUND=drawings`) shot drawings in the thread, with real drawings
from `artworks.py` and the still pictures the editors make. Its third
(`MOCK_ROUND=world`, step 3) shoots a comment away from its thread: reposted
on Home, quoted and kept in Bookmarks, today's cards made over in the page;
`MOCK_ROUND=tree` shoots the thread folded to its comments, and
`MOCK_ROUND=count` the count by the talk cloud in place of "Read N replies",
and `MOCK_ROUND=nest` the tree opening in place under a tapped comment, two
deep, with its + for more.
Its docstring has the usage. Start the site's next mock from it rather than
from nothing.

`mock_dinge.py` shoots the last four No dinge spots (Nov 18): the Play pill on
the Pad and in Flip, full screen's ✕, the dark glass over a dark drawing (full
screen's bar and the Gallery card's), and Flip's scrub line. It serves the app
on a fresh database, draws through the real editors, posts two drawings with
card pictures, and lays each option over today's look as CSS, phone and desk,
light and dark. It reads every option's paint off the screen (its fill with its
contents hidden, what is under it, its mark) into `measure.json`. Start an
editor's next colour mock from it.

## Checks shown red

`pressglass.py` presses every button of the Pad or of Flip on that phone's
page and compares the screen before and after: a press that changes nothing on
it told nobody anything (the owner, Dec 25: "If you click a button it should
tell you its outcome unless it's a link"). What a press reveals is pressed too.
Its first walk, 201 presses, found the Post sheet's Copy link silent in both
editors. The site's own buttons are a suite, `verify_outcomes.py`.

`ghrun.py` reads a run on GitHub (a run's number, or a branch for its newest):
how many jobs are green, and for each red one the suites that failed and their
rows, `--wait` until it is over. `outside.py` asks blooby.app for every script
and style of a tree (`origin/main`, say) and says how many it serves are that
tree's own: what tells that a merge is live. It reads only what anybody can.

`breaks.py` runs a new check against each part broken on its own server
(WORKING-AGREEMENTS.md, "Calibrate the instrument before believing it"): a
JSON file names the suite, the variable that runs part of it, and the breaks,
each a file with its exact old text and the new; each break gets a worktree of
HEAD with its one change, this tree's copy of the suite, a server of its own
on a fresh database, and the suite run in that copy. An unbroken control runs
beside them, three at a time. Its docstring has the format. X3's breaks of
verify_waterahead were run this way (DECISIONS.md, "Watercolor at 16x,
built").

`unwell.py` runs a suite, untouched, with one thing done to the browser it
drives (a slow line, a slow processor, slow fades, a page that keeps stopping,
a page that keeps rewiring its sound, a tab that hears of another's save a
moment late), and says what was being waited for where a wait runs out: how a red that came
once on GitHub's machines is made to happen here before it is mended, and the
mended check asked the same (WORKING-AGREEMENTS.md, "A GUESS AT A RED").

## Measurement

`cssgraph.py` emits `player.css` (run it after any `styles.css` change — the
command is in WORKING-AGREEMENTS.md), `editordup.py` measures what Pad and Flip
still duplicate, and `mainwatch.py` reads main's battery for the CI job that
opens an issue on red. `firstopen.py` times a first open of each editor at a
slow phone's speed (files, bytes, first paint, ready to draw, the phone's busy
time; FUTURE.md 6af), or a mid or quick one (`PROFILE`). `startcost.py` is
every open after that one, the files already on the phone: how long each of them
runs as an editor opens, the dearest first; and `relaid.py` says which function
makes the page lay itself out again meanwhile, and how often. `firstink.py` times
what a hand feels and `firstopen.py` cannot see: from the tap to the first ink
that shows under an impatient finger, read off Chrome's own film of the screen
with nothing asked of the page (Home to Draw, the Studio to Draw, Flip, a draft
coming back whole, a post's picture; docs/THREE-DAYS.md, "The wait a hand can
feel"). It needs a site with people on it and their cookies in a STATE.json,
as its docstring says. `firstline.py` is the finer one, for two trees a tenth
of a second apart: a finger that goes down the moment the editor is ready, how
long until its line shows, and what the page was busy with. The rest are below.

`h2front.py` puts HTTP/2, as phones reach Blooby, in front of a local server,
and can load an editor's deferred scripts in one file, two, eight, or eight
with drawing first (its `MODE`; DECISIONS.md, "M1, measured on three
phones"): `firstopen.py` reads through it. It joins scripts with
`joinscripts.js`, which keeps each file behaving as its own script (scripts
glued as they are break: a later file's function hoisted where an earlier
file's typeof guard finds it). A measuring rig for FUTURE.md 18b; nothing
ships joined. Its docstring says how to run it (hypercorn and httpx in a
venv of its own, node with acorn and magic-string, a certificate of its own).

`coloraudit.py` makes `docs/COLOR-TOKENS.md`: every colour token of the site
and of the editors as a browser resolves it, light and dark, as HEX or sRGB
and as OKLCH, with which properties read it; each see-through token laid over
the grounds it can land on; one colour under several names; the site's copies
of the editors' colours, exact or drifted; and what each stylesheet says
(colours written into rules, mixes, gradients, shadows and the soft ones, the
blocks for forced colours and more contrast). The owner's colour audit of
Nov 21 asked for the table (`docs/COLOR-AUDIT.md`). It needs a running copy
and a browser, and refuses a copy that is not serving this tree's
stylesheets. The table says which sheets it read, by content stamp (the
first eight of each file's SHA-256, the `?v=` its link carries), and
`coloraudit.py --check docs/COLOR-TOKENS.md` says in a second, with no
browser, whether either has changed since; made again on the same sheets it
is the same file. (It first named each sheet's last commit, which a pull
request that changes a sheet and re-makes the table in one commit cannot
know.) Contrast in it is WCAG's sum on sRGB; OKLCH and
Delta E OK are for comparing colours and never say whether words can be
read.

`rehearse.py` rehearses a deploy: the version before this one running through
gunicorn, somebody signed in with pages open and nudges on, this tree started
in its place on the same address and database, then the version before put
back, and forward again. It asks what a suite cannot: whether the pages a
browser still holds from the last version, its service workers and its
cookies carry on, and whether the last version can be put back over what this
one did. `rehearse.py locked` is the same with the site's lock on. About three
minutes, for a change to where things live or to what a browser keeps
(WORKING-AGREEMENTS.md, *A change to where things live is rehearsed, and read
cold*). Made for Blooby's move to the top of blooby.app (Dec 21).

`iconends.py` reads every icon drawing in the tree from the source (the
site's icons through their macros, every inline `<svg>` in the templates and
scripts, Flip's bare `<path>` strings) and says where a line's round end
pokes out of the line it ends on, and by how much in the icon's own units
(the owner's "little nub" on Make's pencil, Nov 27: its band ran 0.21 past
its edge). It needs no browser and no server; `verify_icons` THE ENDS holds
the tree to none at 0.06 units or more, and drives the instrument on known
drawings first. It also reads each site icon's ink (its box, its middle, its
lines) and every icon a sheet's rows draw, off the templates, for
`verify_icons` THE BLOOBY SET (the set's rule is at the top of
`social/templates/social/_icons.html`).

## refgraph.js

An AST reference graph over `skribl/static/app.js`, built with acorn. Covers
`FunctionDeclaration` at any depth, attributes every identifier in a load
position to its innermost enclosing declaration, propagates references outward,
and computes player reachability from the `READ-ONLY PLAYER` section marker.

    npm i acorn acorn-walk
    node harness/tools/refgraph.js skribl/static/app.js

Reports, in bytes: player-reachable, editor-only, and the editor-only subset
pinned by top-level statements (which cannot move while the wiring names them).

**This is a measurement, NOT a safe-to-move list.** It carries the same caveat
as the regex graph in `verify_seam.py`, and it earned it: this tool classifies
all four functions that the reverted v132 split moved wrongly as editor-only,
and it fails the superset gate that `docs/REFACTOR-v132.md` originally proposed
as its own acceptance test. Read that section before acting on any output here.

## corpus/

Twenty-seven pairs of pages — translation, rotation, scale, a blink, a limb, a
tap, an erased hole, three identical circles, a page held x4 — rendered through
both **Tween** and **Smear**, at two sampling densities each.

    python3 -m flask --app app run --port 5001 --no-reload   # one shell
    python3 harness/tools/corpus/render.py                   # another: writes corpus/corpus-out/

One PNG per case, plus `results.json` with the geometry behind every verdict.
Exits non-zero if any case FAILs.

**It is an oracle, not a photo album, and that distinction is v300's.** From
v295 it rendered the same shapes every release and a human compared this
release's pictures to last release's. That answers "did it change?" and never
"is it right?" — an outside review of v299 said so, and it was correct. Each
case now states what it expects and the sheet carries the verdict.

The expectations are **computed from the poses** rather than written into the
case, because both rows draw the same geometry at different densities: a number
typed into a case could only be true of one of them, and the second row exists
precisely to tell a correct hand-sampled render from a broken one.

Calibrated by mutation — each of these is a defect that actually shipped here,
and what it reddens is the whole argument for the case existing:

| the tree, broken back to                        | cases that go red  |
| ----------------------------------------------- | ------------------ |
| `ibFit` testing one extent, not both (pre-v299)  | `23b` alone        |
| `carveForInsert` taking one slot (pre-v299)      | `24` alone         |
| the in-between not carrying erasers (pre-v300)   | `18` alone         |
| `tweenResample` walking by index, not arc length | `22`, `25`         |
| `ibApply` dropping its centroid lerp             | fourteen of them   |

Three of those defects are seen by exactly one case each. A corpus of this size
is worth its weight only while that stays true — a case nothing can redden is a
picture, and this file is where it gets removed rather than kept for tidiness.

**What the corpus reports rather than gates:** `08` and `09` are a matched
pair, and they disagree on purpose. An in-between is built by walking THIS
page's strokes, so an object that disappears lingers through the middle pose
and an object that appears is not there until the end. Both are defensible for
a single pose with no opacity to fade through; the pair is here so that
changing one moves the other.

## Text's lettering

`make_textfonts.py` makes `skribl/static/fonts/text-*.json`, the lines Text
(`lib/textwrite.js`) writes words with: Print and Script from two single-line
plotter fonts in the `hersheytext` npm package (EMS Readability and EMS
Allure, SIL Open Font License, `skribl/static/fonts/OFL.txt`), and Skribl from
a hand read back by `letterfont.py` (the owner's set), each point keeping the
time it was drawn at. Cap heights, y up from the baseline, delta-coded; its
docstring has the format. `verify_text.py` holds the files to it.

Skribl is the owner's posted set with c, s, S, 8 and 9 from the copy of
their hand they saved after drawing those again (DECISIONS, "Skribl's c, s,
S, 8 and 9"): the copy read by `letterfont.py`, those five put in the posted
set's letters, and `make_textfonts.py` run on the result, so every other
letter is the file it was.

BLOOBY'S LETTERS (Dec 26) are `make_blooby_letters.py`'s: `text-blooby.json`,
letters drawn the way he is (his marker, his ink, his pink; every o is him),
each line then drawn through the real Pad by `artdraw.py` and kept as the Pad
recorded it. Its docstring has the format and what it needs; `--sheet` makes a
picture of every letter, which is how a change to one is looked at. They are
ours to use anywhere, not only in Text. `verify_bloobyletters.py`.

## Your hand's reader

`letterfont.py` reads a hand posted from Your hand (`/skribl-pad?letters=1`,
whose Post your letters posts the letters drawn so far as one Skribl) back
into letters: each as strokes of x, y, width and time in cap heights, a
letter not yet drawn as none, from a `/s/<id>` link or a saved payload, or
from a copy saved with Your hand's Save a copy, which needs no layout read
back (`from_copy`). It repeats `editor_letters.js`'s layout rule, and
`verify_letters.py` posts a set and reads it back with this file, so the two
cannot part company quietly.
