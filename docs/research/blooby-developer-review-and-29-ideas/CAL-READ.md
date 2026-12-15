# Cal's read of the review: what fits, what doesn't, and why (Dec 14 evening)

The owner, Dec 14 evening: "Read the outside developer's review ... Tell me
which of its backlog items and 29 ideas fit Blooby and the mission, which
don't, and why. Options only, no changes yet." Nothing here is decided or
built; each item is the owner's to pick. Read against docs/MISSION.md, the
record (DECISIONS.md, FUTURE.md) and the code at a3d43d7, which is the
reviewer's 992a7fe plus documents and one harness fix.

**In one breath:** the review is careful and honest, and its best ideas are
already ours: nine of the 29 are ideas on file since Nov 27 to Dec 1, two of
them the owner's own. Its real finds are small ones that fit "kind" and
"never stranded": a person who lost every passkey has nowhere to ask, the
Gallery eye's words promise something a post doesn't do, and a few lists and
pages say less than they should. What doesn't fit is mostly what every
social site has and talking in drawings doesn't need.

## Checked against the code

- **B02, true.** Sign-in says "Lost them all? Ask us for a one-time link."
  and nothing on the page lets anybody ask (`social/templates/social/signin.html`).
  The links exist (an admin makes them in Settings); the way to ask does not.
- **B00, true.** The eye's help line says "Show this drawing in the Gallery,
  or keep it to its link." (`social/cards.py`). True of a drawing outside a
  post; a post the eye hides stays on Home, on your page and at its link.
- **B01, true, and said honestly.** The delete page says your other skribls
  and saved drafts "stay where they are: deleting your account doesn't take
  them down yet" (`social/templates/social/delete.html`). After the account
  goes, nobody can reach them. Its button says "Open your Library"; at
  blooby.app it opens the Studio, where drafts live since Dec 12 and 13.
- **B04, true.** Followers, Following and Liked by show 200 people
  (`social/follows.py` `WHO_MAX`); past that the oldest are left out, silently.
- **B16:** a letter is drawn in the Pad, whose Text already writes words as ink.

## The backlog, B00 to B17

**Fit, small, and kind (each would be shown before it changes anything on screen):**
- **B02, a way back for a lost passkey.** Never stranded. Smallest version: an
  "Ask for a link" sheet on sign-in (your handle and a line) into the admin's
  queue, as reports go, answered with the one-time link that already exists.
  No email, no passwords. Cal's first pick.
- **B00, the eye's words by kind.** Words follow what the user does: a post's
  line says it stays on your page and Home; a drawing's keeps "its link".
- **B01, what happens to drafts when an account goes.** Two parts: the
  button's words (it goes to the Studio now), and a decision only the owner
  can make: take the drafts and drawings with the account, or keep the
  page's "delete them first". Pairs with B12.
- **B04, Load more in the three people lists.** A list that silently drops
  people is a bug; harmless at today's size.

**Fit, worth a mock:**
- **B07, a description for a drawing** (what it shows and how it moves), for
  people who can't see it. Kind, and the site already holds every page to
  WAVE's rules. Folded away until wanted, so Make stays calm.
- **B15 with I26, an ordered series on your page**: released pieces in your
  order, each keeping its own conversation. Artists first ("art they've
  created over days, weeks, months"): Studio, release, then a series.
- **B08, one link on a profile** to an artist's own site. Artists first; fine
  while it's invite-only.
- **B06, who can comment** (Everyone, People I follow, Nobody) on ordinary
  posts, as Draw back and quotes already have: one thing works the same
  everywhere.
- **B11, "Be the first to draw back"**: drawings nobody has answered yet. It
  serves Draw back and a new artist's first drawing; where it lives needs
  care (Home was decided Nov 29: the answers line and Moving). Without the
  review's measuring and holdout groups: ask people for no more than we need.

**Later, before the site opens to everyone:**
- **B03, appeal and restore after a takedown** (kind: a mistake can be undone).
- **B05, when to open sign-up**: the owner's call; invite-only is deliberate.
- **B12, download my account** (every drawing as a .skribl, with a list):
  nothing is lost. Large; pairs with B01.
- **B17, warnings and filters**: set aside on Dec 1 (FUTURE.md 6ar) until the
  rules say whether upsetting art is allowed at all; the site is 13 and up.

**Don't fit, or not now:**
- **B09, private accounts**: changes every read path (XL). The Studio already
  keeps work safe until it's released.
- **B10, topics and hashtags**: every social site has them; it isn't talking
  in drawings. Blooby's version is a drawn prompt (the doodle, on hold).
- **B13, Search finding words-only posts**: Search is for people and drawings
  on purpose.
- **B14, a numbers summary in the Studio**: the Studio is quiet, "no feed and
  no counts". The art's impact has its own path (FUTURE.md 6ao: Activity's
  milestones, the Gallery's pen and count).
- **B16, typed words in a letter**: drawn letters are the distinctive thing,
  and Text already writes words in a letter as ink.

## The 29 ideas, I01 to I29

**Already ours, on file:**
- **I01 Finish My Drawing and I03 Daily Draw** are Blooby's daily doodle
  (FUTURE.md 6am, idea 9; mocked Dec 11) and the owner's Draw Together
  (6an, Nov 29, its Format 1). The doodle is on hold by the owner's word
  ("Hold on the flourish and doodle", Dec 12); noted, not asked about.
- **I02 family trees**: the owner chose S, one step at a time, Nov 27 and 28,
  over a tree (T). The new piece worth keeping is 6am's idea 10, a whole
  conversation played as one little film: watching first.
- **I04 hand-drawn reactions** are 6am's idea 4. They fit if they live in the
  margin or the line under the drawing, never on it: the canvas is the hero.
- **I05 Draw Together, live, and I18 live broadcasts** are 6am's idea 5, Draw
  live: the oldest wish ("Watching someone's drawing proceed in real time").
  Very hard, and live servers may cost money on Render: asked first.
- **I06 Pass the Drawing** is 6am's idea 7, a Flip where each friend draws a page.
- **I24 Year in review** is 6am's idea 8, your year in drawings.
- **I09 duets** stand on Two Hands (built Nov 25, behind a switch, off by
  default); a shared playhead is the new part.
- **I10 animated faces**: faces already draw themselves once on a profile; a
  looping one has to stay subtle, since it shows everywhere.
- **I20 stickers**: the Pad has stamps; one made from your own drawing, for a
  comment or a letter, is the new part. Playful.
- **I28 signatures**: the record (6ar, Dec 1) said no watermark on the
  drawing and yes to a credit at the end of an export, "drawn on Blooby ·
  @handle". That version fits.

**New, and they fit:**
- **I23 your drawings over time** (last winter's kitchen beside this week's),
  in the Studio, private: artists first.
- **I22 where the hearts landed in a replay**, for the artist alone: the art's
  impact known, and watching.
- **I14 folders for bookmarks**, an artist's private reference books.

**Maybe later:**
- **I25 critique**: artists asking for help; art posts take no words (the
  owner's choice), so ordinary posts only.
- **I13 drawn polls, I17 week-long challenges** (after the doodle), **I08 murals**
  (moderation first), **I16 a bell for a favourite artist** (never busy).
- **I27 commissions and I29 tips**: the co-op dream ("monetize skribl down the
  road. As a coop for artists"); money, law and a provider first, and the
  owner's yes before anything that bills.

**Don't fit:**
- **I07 drawing battles**: winners, votes and records aren't kind.
- **I11 Stories**: every social site's; the Studio and Release cover showing
  work in progress, and the reviewer defers them too.
- **I12 clubs, I15 shared sketchbooks, I19 group letters**: every social
  site's, heavy on roles and moderation; not now.
- **I21 dashboards**: the Studio has no counts (B14).

## Cal's picks, if the owner wants a short list

Fixes now, each shown first: B02, B00, B01's words. Mocks next, for what they
do for talking in drawings and artists first: B07, B15 with I26, and I28 as
the export's credit. Kept as they are: the doodle (on hold) and the paper and
pen work already under way.
