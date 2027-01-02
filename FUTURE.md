# FUTURE.md — where Skribl goes next

This is the argument for what Skribl *is*, what it could become, and which
of the obvious next moves are traps, and since Dec 17 it holds the order of
work too: section 6ay, the owner's picks, each marked BUILT as it merges.
Every other idea here waits on file until the owner picks it.

Read it after you have the demo running. It is opinionated on purpose; disagree
with it in writing and replace this file.

**Since Dec 13, Blooby is the one home: blooby.app only** (the owner: "Yes,
blooby.app only"; WORKING-AGREEMENTS.md, *Blooby is the one home*). Skribl is
Blooby's drawing engine, kept a clean part of it. Everything below about
skribls.net, a host borrowing Skribl, or Skribl standing on its own as a site
is history now: read it for why the engine is built the way it is, not as
where it goes.

---

## 1. What Skribl actually is

Two tools that look similar and are not.

**Pad records a performance.** It captures the act of drawing — every point with
its timestamp — and replays it. The artefact is a *process*. That is rare. Almost
nothing on the web records drawing as a time series and hands you back a link.

**Flip is frame-by-frame animation.** Pages, onion skin, per-page holds, fps. The
artefact is a *loop*.

They share a payload format, a toolbar, and a player. They diverge in every
behaviour that touches time, and most of the bugs in this project's history live
exactly on that seam: a fix applied to one surface and not the other, or a
control named `musicBtn` in Flip and `musicOpenBtn` in Pad.

**The strategic point:** the recording is the rare thing. A GIF of a drawing is
commodity. A *replay* of a drawing — watchable, scrubable, with the timing the
artist actually used — is not. If Skribl ever needs a one-sentence pitch, it is
"drawings that draw themselves."

---

## 2. The three constraints that shape everything

### Payloads are base64 and inline in Postgres, and their size is a RANGE

**This heading used to read "~476 KB" as though a payload had one size.** It
does not, and the single number hid the term that actually matters. A
drawing-only post is small. A post carrying media is bounded by the caps in
`skribl/validation.py` and `app.py` — per-item audio and image limits, under an
overall `MAX_CONTENT_LENGTH` on the request — and the audio term dominates
everything else by an order of magnitude, because the posted loop is stored as
uncompressed PCM WAV. Read the constants; do not trust a number in this
sentence.

The rate limiter bounds the flow rather than the size: `validation.py` does that
multiplication itself in a comment beside the caps, and the answer is hundreds of
megabytes per hour per IP into the database. That is the ceiling on every
feature. Layers multiply it. Longer animations multiply it, and every byte lands
in the backups too.

`skribl/storage.py` has three real backends: `InlineStore` (default, v131
behaviour), `LocalDiskStore`, and `S3Store` — the S3 path is a full
implementation (hand-rolled SigV4 signing, content-addressed PUT/GET/LIST/DELETE
over `urllib`, no new dependency), wired in `app.py` behind
`SKRIBL_MEDIA_BACKEND=s3` and exercised by `harness/verify_s3.py`. So the
externalisation seam is DONE; what remains is a product decision, not a backend:
whether to raise the payload ceiling (layers, longer animations) now that the
bytes no longer have to live in `payload_json`.

Externalise before any feature that increases payload size. The mechanism is
ready; the schema decision is the owner's.

### `app.js` serves both the editor and the player — MOSTLY CLOSED

**This section used to say a viewer downloads "the entire authoring surface",
and that stopped being true several releases ago.** The editor-only files —
every `skribl/static/editor_*.js` — were carved out
and `verify_player_isolation.py` asserts the player loads none of them. The
player links its own generated `player.css`, not the whole of `styles.css`. And
the JS size target the split existed to reach is now MET, by the serve-time
comment strip in `skribl/jsstrip.py` rather than by any split at all.

**No size figure is quoted here on purpose.** The ones that used to be went
stale by tens of percent while the sentence around them stayed confident. Run
`./harness/run_harness.sh verify_player_isolation.py`; its last assertion prints
JS, HTML, CSS, the sum and the gzipped total, and fails if any grows.

**What genuinely remains:** `app.js` itself is still loaded by both surfaces and
is still the largest single file the player pulls, and a handful of editor
globals remain reachable there — the suite counts them against a ratchet whose
target is zero. The player's CSS is under `CSS_TARGET` since v315, by serving it
comment-stripped as the JavaScript already was; any further cut is
`harness/tools/cssgraph.py`'s classifier rather than a carve.

The v132 split was attempted and reverted (see `docs/REFACTOR-v132.md`) because
a regex call graph misclassified functions the player needs. **This section used
to say "use an AST; `node` is available" — that was tried and DISPROVED.**
`harness/tools/refgraph.js` fails its own superset gate and would move all four
of the functions the v132 attempt got wrong; the v132 failure was load order,
not classification. Do not spend the day rediscovering that.

### The two editors duplicate their controllers

`app.js` (with the `editor_*.js` carves) and `flip.js` both drive the *same*
shared partials — `_skribl_draw_drawer.html`, `_skribl_music_drawer.html`,
`_skribl_image_drawer.html`. Every fix to code that exists twice must be made
twice, by someone who remembers there are two. Most of this project's
recurring bugs are that sentence playing out.

**This paragraph used to name the wrong code, and an outside audit quoted it.**
Until v312 it listed the eyedropper, recent colours, smoothing, photo
adjustments and music trimming as the duplicated controllers. By then every one
of those rules lived once, in `lib/eyedropper.js`, `lib/recentcolors.js`,
`lib/smoothing.js`, `lib/photofit.js` and `lib/looptrim.js`, and both editors
called them. The v312 audit filed the old list as a High finding and withdrew
it on reading the source. The problem was real and the list was stale: nobody
had measured what was still written twice, so the paragraph kept describing the
last time somebody looked.

**Measure it, do not remember it:** `python3 harness/tools/editordup.py`. It
pairs every named function in Pad with the function of the same name in Flip
and compares the bodies token by token. Its header says what it cannot see,
and why every total it prints is a lower bound. On the tree after v312, most of
the same-named pairs of 100 tokens or more were copies, and most of the copies
were 0.85–1.00 similar. They cluster like this, largest
first (sizes are the tool's to print, not this paragraph's):

    music drawer: trim handles, waveform and loop detail, zoom window,
      loop preview, nudges
    canvas zoom / pan / pinch (initCanvasZoom alone is the largest single
      copy in either editor)
    MP4 export (exportViaWebCodecsMp4)
    draw drawer and tool wiring: paint target, grid density, shape
      knobs, colour sampling
    drawer plumbing: pending-media cards, slider nudgers
    stroke painter, draft save

Two of those are not what a reader of either file would guess. Pad's copy of
the music drawer's loop-detail pan (`dragZoomPan`, gone with the loop detail in
step 2) lived in `editor_photo.js`, not `editor_music.js`. The canvas zoom and
pinch copies are also where the two editors' event families met (Pad bound
mouse and touch, Flip Pointer Events).
Pad's canvas moved onto Pointer Events in v315 (SK312-002) with the pinch left
on touch events as Flip's is.

**THE LIST ABOVE IS THE v312 MEASUREMENT, AND v315 CLOSED MOST OF IT.** Each
of these is now one copy, in a module both editors call: the magnifier and
pinch (`lib/canvaszoom.js`), the music trim drags (`lib/dragtrack.js`), the
loop view and the waveform strip (one module then; since step 2 the music
timeline, `lib/musictimeline.js`), the re-add cards (`lib/pendingcards.js`),
the paint target and drawer pills
(`lib/painttarget.js`), grid density (`lib/gridoverlay.js`), the live loop
engine (`lib/audioloop.js`, which the player shares) and the MP4 encoder
(`lib/mp4export.js`). Three of those merges found a bug that one editor had and
the other did not -- the reason this section exists -- and each is pinned on
both routes. What `harness/tools/editordup.py` still pairs is mostly small, or
differs on purpose: the two editors draw different things (a stroke timeline
against pages), and a shared function that had to know both would be worse than
two short ones.

The v142–v174 work moved eight modules into `static/lib/` (`canvassizes`,
`posted`, `postedui`, `report`, `segslider`, `tooltip`, `hints`, `helpsearch`),
and later releases moved the rest named above. A small same-named pair is often
legitimate glue around a shared module; the tool's `--min-tokens` floor exists
so that glue is not counted as debt. **Resume only for a named cost** -- a bug
fixed in one copy and not the other is the signal -- not to move the number.

---

## 3. Three futures, and which one to take

### A. The tool stays a tool

Polish Pad and Flip, ship them as a standalone site, let people share links.

*For:* it is what exists, it is nearly done, and the drawing tool is the rare
part. *Against:* no retention loop; people make one Skribl and leave.

**Cost:** weeks. **Risk:** low.

### B. The tool becomes a feature of someone else's platform

Mount the blueprint in a host application. `init_skribl()` is one call, the CSRF
seam is a three-element tuple, and `verify_prefix.py` proves it works mounted
under a prefix in a real browser.

*For:* distribution solved by someone else; the hard part is already built.
*Against:* you inherit their constraints, their release schedule, and their
answer to the visibility question.

**Cost:** days of integration, plus whatever the host needs. **Risk:** depends
entirely on the host saying yes.

### C. The tool becomes a network

Accounts, follows, a feed, moderation. `GET /api/skribls` already does keyset
pagination and a three-state visibility model.

*For:* the biggest upside. *Against:* the code is the easy half. A network with
nobody on it is worthless, and moderation is a permanent operational duty, not a
feature you ship once.

**Cost:** 6–18 months solo. **Risk:** high, and mostly non-technical.

### The recommendation

**A, then B, and treat C as a thing you back into rather than aim at.**

*(v304: the first step toward C was taken, deliberately small. `/gallery`
lists every Skribl whose author ticked "Show in the public gallery" on the
post sheet — opt-in, default unlisted, nothing recommended; its Hot tab sorts by recent plays. It
is the listing a host feed already reads, rendered by Skribl itself. What it
is not: an account, a follow, a like. Those are still C, and still backed into.)*

There is a fourth option worth more than it sounds: **join a network instead of
building one.** Every Skribl is already a public URL with OG meta and a share
card, so a link posted to Bluesky, Mastodon or Discord already produces a rich
preview. AT Protocol is open in the direction that helps — you can build on the
network without running one. That is a far smaller project than a Bluesky clone
and puts the tool in front of people who already exist.

---

## 4. Product ideas, ranked by (value ÷ cost)

**Ship-worthy now:**

1. ~~**Selection and transform.**~~ **SHIPPED.** Marquee select, move, uniform
   scale from the corners, rotate from a grip, cut/duplicate/paste and flip
   H/V — `verify_select.py`. Lasso specifically was not built:
   selection is by stroke GROUP rather than by point, because moving half a
   stroke splits a line down the middle and bakes a connecting segment into the
   replay. A lasso over whole groups would be a nicer marquee, not a new
   capability.
2. **Two layers, not a layer stack.** Rough and clean. Most of the workflow
   benefit at a fraction of the complexity. *This used to say "blocked on the
   storage backend"; that stopped being true when media externalised. The real
   blocker is the PAYLOAD SCHEMA — a layer is a field the player must honour,
   so it is an owner decision, not an engineering one.*
3. ~~**A real timeline.**~~ **SHIPPED (v226).** Drag to reorder and holds
   already existed — the hard half. Range selection and page-span copy/paste
   landed on the strip rather than in a management cluster, per the direction:
   shift-click, or a page's ⋯ → Select through here, to select a run, and Copy / Delete / ×hold /
   the arrows re-scope to it instead of multiplying. `lib/pagespan.js`,
   `verify_pagespan.py`. What is still absent is a scrubbable time RULER —
   this bought range editing, not a timeline view.
4. **Import a reference.** Draw over a video frame or image sequence. Still
   missing entirely; a still image per page is all there is.

**Speculative, and interesting:**

5. **Replays as a teaching format.** The recording captures *how* something was
   drawn. A "watch it build" mode with variable speed is a genuinely different
   product from a GIF — closer to a lesson than a post.
6. **Collaborative pages.** Flip's pages are independent; two people could hold
   different pages of the same animation. The payload format already separates
   them.
7. **Skribl as a reply.** A drawing in response to a drawing, with the original
   as an onion-skinned underlay. This is the feature that would make a network
   worth having, and it needs almost nothing new — onion skin and background
   images already do the work.
   **Decided Nov 19** ("All yes" to the Draw back mock): its name, where it
   lives, the Pad's faint underlay, how it plays, jams and the first
   artist's say are in DECISIONS.md, "Draw back, mocked". Built on the Pad
   from Nov 19; on a Flip, page for page, Nov 25 (DECISIONS.md, "Flip's Draw
   back, page for page: built"); with recolours, each hand's its own, the
   same day (DECISIONS.md, "Recolor while drawing back: built"). And between
   two people, as DRAWN LETTERS (Nov 26, docs/SOCIAL-SITE.md sections 44 to
   46): a letter written back on plays theirs, then yours. Next: a Flip
   letter, page for page, as Flip's Draw back is.

**Deliberately not doing:**

- Free-form canvas sizing. A closed set of ratios is what makes a feed possible.
- A recommendation engine. The gallery's Hot tab (v304) is a sort by counted
  plays in the last seven days, at the owner's word; New stays the default,
  and nothing is recommended to anyone.
- ~~Multi-take.~~ **SHIPPED** — a take ends, the canvas locks, "+ Add take"
  appends another and the replay plays them back to back (START-HERE, "the
  canvas lock after a take is deliberate").

---

## 5. What this project has learned, and should not relearn

Every one of these cost real time. They are in `START-HERE.md` too; they are
here because they are the actual inheritance.

**Run it, do not read it.** Every bug found in the v142–v174 work was found by
executing something. The code always read correctly. A stroke-width of 1.1, a
`display: flex` defeating `[hidden]`, a `pointerType` check on events that carry
no `pointerType` — all of them survived review and died on first run.

**A property assertion is not a rendering assertion.** A suite counting
`!el.hidden` passed while seven sections sat visibly on screen. Use
`offsetParent`, bounding boxes, computed style.

**Measure geometry, never arithmetic.** Summing element widths and calling the
remainder "free space" was wrong twice, because flex shrinks controls before
anything overflows. Force the candidate into the DOM and read `scrollWidth`.

**A retry must accept on the property the assertion checks.** A WebM test
retried on byte count and asserted on duration; a large 0.001s file passed the
gate and failed the assertion, flaking three times before the cause was found.

**Check the server log before theorising about the client.** Three client-side
theories were chased for a "share does nothing" bug that was a dead database,
visible in one line of the log, reported from a desktop the whole time.

**The two surfaces diverge; assume it.** When fixing anything in one editor, the
first question is what the other one does. Roughly half the bugs in this
project's history are that question going unasked.

**When a compromise is made for a layout, revisit it when the layout changes.**
"FM", the 15px wordmark, the 1px grid inset — all correct once, all wrong later,
all shipped for months.

---

## 6. If you do only one thing

Turn on media externalisation in the deployment.

The S3 backend is already built and tested; the remaining work is operational,
not code — set `SKRIBL_MEDIA_BACKEND=s3` (or `local`) with its credentials so
new posts stop writing base64 blobs into `payload_json`. That is the
precondition for layers, for longer animations, for more than a handful of
users, and for anyone else being willing to host this. Everything else on the
list gets easier once the bytes are out of the database.

---

## 6b. The orphan-sweep race — CLOSED in v266

This section documented the one known correctness gap: an orphan-media sweep
could delete an object a concurrent post had just reused, because the post's
association row commits in the host transaction after the bytes are written and
no delete-time check could see it. It is fixed. A poster now writes a short-TTL
COMMITTED pending-media claim (skribl_pending_media) the moment after it writes
the bytes; the sweeper unions unexpired claims into its reference check and
re-checks per key immediately before deleting. The deterministic reproduction —
a claim committed at the stat seam must spare the object — lives in
verify_sweepjob and fails if the per-key re-check is removed. See DECISIONS.md
(v266) for the design and the honest SQLite bound.

## 6c. Motion Smear, aimed rather than applied (owner, v295) — BUILT

STATUS. Built: Smear aims itself at what moved and draws what held still once,
and a Select narrows it to the parts you pick (`tweenAimFromSelection`). Pairing
is by shape now (`tweenMatch`), not by stroke-group index as written below. The
reasoning is kept as it was argued.

THE FINDING THAT PRODUCED THIS. The smear looks good when ONE PART of a drawing
moves and the rest holds still -- a swinging arm, a turning head. It reads as a
grey blob when the WHOLE figure travels, because nothing stays solid and the eye
has no anchor. Rendered side by side, same code and same settings, the two cases
are not close. Every bad example produced during the v295 work was the second
case, which is why the effect looked worse than it is.

SELECT THE PART THAT MOVES. The owner's proposal, and it fits the code almost
exactly as it stands: `lib/selection.js` selects BY STROKE GROUP, never by
individual point, and `buildTween` pairs BY STROKE GROUP index. Same unit. A
selection is already the argument the smear wants, with no new bookkeeping and
nothing new in the payload.

  * Sample only the selected runs across the motion; draw every other run once.
  * Measured on a four-stroke figure: 6,912 points against 1,241, 5.6x lighter.
    The ratio GROWS with the drawing, because a real page has far more strokes
    holding still than moving -- which also moves the "too heavy for a motion
    smear" refusal a long way out.
  * The bad case becomes unreachable. You cannot select everything and mean it.

Open questions, none blocking: what a smear with NO selection should do (keep
today's whole-page behaviour is the obvious answer); which page the unselected
strokes should be drawn from when they are not identical on both (page A, and
say so in Help); and whether the trail should FADE along the motion rather than
using flat alpha for every sample, which is one line in the sample loop and
visibly better where the pose lands.

## 6d. Layers (owner, v295, unexplored)

Raised alongside the selection idea and not yet thought through. Worth noting
that Skribl has deliberately had no layer concept: a page is a flat list of
points, which is what makes replay, export, the player and the draft format
simple enough to have stayed stable across three hundred versions. A layer is a
schema change every reader of the format would have to honour -- the same trap
the `pressure` note in flip.js and the blur note in verify_tween both record.
So: possible, and expensive in a way that is not obvious from the UI side. If
the motivation is "smear this part and not that part", the selection above buys
most of it for none of the cost.

## 6e. The filmstrip reorders when you meant to scroll (owner, v295, from a phone)

**CLOSED — kept for the reasoning.** `flip.js` now arms a reorder only after a
hold, raised the slop to `STRIP_JITTER`, and abandons the reorder if the strip's
own scrollLeft moved: both suggestions below, plus the hold. `verify_pages.py`
pins it ("scrolling the strip does not reorder a page", and the flick case).

REPORTED: the page thumbnails are hard to tap to switch pages, and they move too
easily -- scrolling the strip drags a page out of order.

DIAGNOSED, flip.js: a reorder begins after SIX PIXELS of horizontal movement
(`if(!_pdrag.moved && Math.abs(dx)<6) return;`) with no time gate. The strip
SCROLLS HORIZONTALLY, so the scroll gesture and the reorder gesture are the same
gesture, separated by 6px. On a phone that is nothing, and a scroll flick is a
reorder. It also explains the other half of the report: a tap that drifts
slightly sets `_pdragSuppressClick`, so the page never changes.

THE OWNER'S FIX -- hold longer before it moves -- is the right shape, and it
collides with something: those tiles already use a 450 ms hold for the SPAN
SWEEP (hold still, then sweep to select a range), so long-press is taken.
Rehoming that gesture is the real decision.

Two changes that need no gesture redesign and should be tried first:

  * Raise the slop. Six pixels is below every platform's touch slop; iOS uses
    about ten and a filmstrip wants more, not less.
  * Let the scroll win. If the strip's own scrollLeft moved during the gesture,
    the finger was scrolling -- abandon the reorder rather than competing with
    it. This is the discriminator the current code lacks entirely, and unlike a
    threshold it cannot be beaten by a longer drag.

## 6f. Smudge cannot carry ink further than its own brush (measured, v301)

The owner reported that Smudge "feels weird" on ordinary ink as well as on a
Motion Smear. The Motion Smear half was a one-line alpha defect and is fixed.
This half is not a defect and not a constant. It is the mechanism's ceiling,
and it is now measured rather than suspected.

**A drag pulls ink a bounded distance and then stops, however far you drag.**
Same fixture, an O, dragged straight down off the top; depth is how far the ink
actually moved:

    brush  radius |  drag 10    20    40    70   120   200
        3      18 |    20.8  20.8  20.8  20.8  20.8  20.8
        7      42 |    20.8  20.8  27.1  31.7  31.7  31.7
       14      84 |    20.8  20.8  33.3  52.8  69.0  70.2
       28     168 |    20.8  20.8  35.3  60.1  96.5 135.9

At the default brush you can drag 200px and move the ink 31.7. Everything past
roughly the first 40px of the gesture does nothing. That is what reads as
"vector liquify, not pigment": a real smudge comes with your finger, and this
one pinches a notch and lets go.

**The mechanism.** A point moves 0.92 of each delta, so it always lags; lagging
puts it further from the brush centre; `SMUDGE_SHARP` 2.2 makes the weight
collapse with that distance; once the lag reaches the radius the point gets zero
and is abandoned. No strength below 1 avoids it, because the lag accumulates,
and 1 exactly is the spike `LIQUIFY_STRENGTH` documents.

**TWO THINGS THAT LOOK LIKE THE ANSWER AND ARE NOT.** Both were tried here.

*Lower the strength.* The hypothesis was that 0.92 reproduces the convergence
`LIQUIFY_STRENGTH`'s comment measured -- "three parallel lines, all three
converged to one vertex". It does not. On that exact fixture the three lines
pull 57.9 / 9.2 / 0 px and never converge, and the leading ink keeps 58% of a
100px gesture rather than riding it. The sharper falloff already prevents the
documented failure. Tuning the number down only shortens the carry further.

*Release by pigment spent rather than by distance* -- give a point already held
this gesture a floor weight of `1 - acc`, so it lets go when its ink is used up
instead of when it drifts out of the brush. It doubles the carry (31.7 -> 58 at
the default brush) and **looks worse**: the whole held band moves as a rigid
slab, so the V notch becomes a flat-bottomed trough with two horns. Rendered
side by side, the shipped V is the better drawing. Rejected on the picture.

**THE RASTER PROTOTYPE WAS BUILT, AND THE ANSWER IS NO.** The outside review
asked for an image-space smudge on a scratch raster, to learn whether the
ceiling is the mechanism or the tuning. It exists, it works, and it loses.

Five versions were needed before the compositing was even correct, and each
failure is worth recording because a future attempt will otherwise rediscover
them in the same order:

1. *Stamping once per pointer sample.* An 84px tile stamped 90 times eats a
   hole in the line it is dragging. Brushes stamp at a fraction of their own
   diameter.
2. *Coarse spacing to fix that.* Corduroy: every stamp shows as a ridge.
3. *Smudging over an opaque white fill.* Every tile carries ~95% background, so
   every stamp BLEACHES the line. No parameter avoids it. The layer has to be
   transparent -- which Skribl already does for a frame (`frameCv`).
4. *source-over on a transparent layer.* Only ever adds, so two dozen stamps
   per brush-width composite to solid black whatever the strength.
5. *Lerp on lay-down but not on pick-up.* The carry never dilutes crossing bare
   canvas, so the streak comes out one density all the way down -- no taper.
   Depletion is the taper.

With all five fixed the compositing is right, and the output is still a soft
grey band. **Every raster variant replaces a crisp line with mush, and the
shipped V -- the one the owner does not like -- is the sharper, more legible
drawing of the two.** A better-tuned raster smudge than this one certainly
exists; what this establishes is that it is not cheap, and that the thing it
buys is not obviously worth having on a drawing whose whole look is a clean
stroke.

**And the decisive argument does not depend on the prototype's quality at all.
A FRAME IS STROKES.** Smudging to pixels means the page stops being strokes,
and strokes are what Pad replays, what the player draws, what export reads and
what the `.skribl` format stores. Raster smudge is not a rendering change, it
is a format change, and it would cost the one property that makes Skribl
unusual -- that the artefact is a process rather than a picture. That is the
same limit `lib/brushfield.js` already states about blur, and it is the reason
to stop here rather than tune further.

**So the carry ceiling stands as a known, measured limitation.** If it is ever
worth attacking, attack it in vector -- something that keeps strokes as strokes
and beats the shipped V on a side-by-side. Rasterising the page is not the way
past it.

**And do not fix this by making the notch deeper.** Nothing above says the
current output is ugly; it says the tool ignores most of a long gesture. If a
prototype cannot beat the shipped V on a side-by-side, the right answer is to
leave the mechanism alone and say in the UI what it does.

## 6g. The crochet stitch on a Motion Smear (measured, v301)

The owner looked closely at a smear and asked what the pattern was. It is not a
texture: **it is the samples themselves.** A smear is N translucent copies of
the drawing laid along the travel; a closed shape's copies cross their
neighbours, and near the top and bottom of a loop they cross at a shallow angle
and leave a brighter node. Regular spacing, regular nodes, visible moiré.

**THE SAMPLE COUNT IS BRUSH-BLIND, AND THAT IS THE CAUSE.** The planner picks
`min(TWEEN_SAMPLES, what fits the point cap, what fits the group cap)` and
nothing in it knows how wide the brush is. Measured on one drawing at one
travel, the planner chose **27 positions at every brush from 2px to 48px** --
gap always 8.5px. What changes is only whether the brush can bridge it:

    brush   gap/brush   ripple
      2 px      4.25x    28.8%
      3 px      2.83x    29.1%
      7 px      1.21x    13.1%
     20 px      0.42x     8.1%
     48 px      0.18x     1.7%

(Ripple is the tone wobble along the travel after the smooth part is subtracted,
calibrated first against cases already known: 53% at 16 samples, 7.4% at 108.)

**The trail already solved this and the samples never inherited it.**
`SMEAR_TRAIL_OVERLAP` spaces trail ghosts at 0.7 of a brush width, and the
comment beside it tells the owner's own story -- a 3px line travelling 220px,
six ghosts 18px apart, "the page reads as six separate lines". Same failure,
other population.

**THREE FIXES WERE TRIED. ALL THREE ARE REJECTED, AND THE REASONS DIFFER.**

*Sample denser.* Works: 26 -> 120 samples takes the ripple 32.3% -> 5.7%, and
the per-frame budget allows it (39% of the 20,000-point cap). **It does not
scale to a document.** `MAX_TOTAL_POINTS` is 200,000 for the whole Skribl, a
smeared page costs ~1,755 points where a hand-drawn one costs ~65, and so:

    samples      pts/page    smeared pages that fit    100 pages =
      26 (now)      1,755                       113     88% of cap
         120        7,865                        25    393% -- refused

A hundred-slide flipbook of smears is already at 88% of the budget as it
ships. Denser sampling caps it at 25.

*Jitter the sample positions* -- free, breaks the regularity. Measured worse at
every brush width (32.3% -> 36.9% at 2px) and worse to look at: a regular
lattice becomes uneven clumping, which reads as a mistake rather than a texture.

*Trade detail for samples* -- the trail's own trick (`SMEAR_TRAIL_COARSE`: a
ghost carries a quarter of the pose's points). At a flat point total (1,755 ->
1,785) the ripple collapses 32.3% -> 5.8%. It looked like the answer. Rendered,
the O is a visible **polygon**; at 8 points per pose it is a hexagon.

**AND THE INSTRUMENT COULD NOT SEE THAT, WHICH IS THE PART TO REMEMBER.** The
ripple measure subtracts a moving average, so it reads high-frequency wobble.
Faceting is a SMOOTH low-frequency error -- exactly what the subtraction
removes. The number said "fixed" while the drawing got worse. Any future
attempt here needs a shape-fidelity measure beside the ripple one, or it will
be fooled the same way.

So the stitch stands as a **known limit with a price nobody wants to pay**,
not an oversight with a patch behind it. The fix that works does not scale and
the fixes that scale do not work. Do not spend more here without a genuinely
new idea, and whatever it is, judge it on a picture.

**THE ALONG-MOTION ENGINE WAS BUILT AND IT LOSES (v302).** The idea: the
ghosts are drawn ACROSS the motion -- N copies of the whole shape at N instants
-- and photographic blur is streaks ALONG it, so give each source point one
streak from where it starts to where the pose stands, as a single path at a
single alpha, with the falloff coming from nested streaks of decreasing length.
It is cheaper per page and it cannot ripple, because every run is uniform.

Judged on pictures, on two drawings:

  - AN OPEN STROKE, which is the case the effect is named for. The SHIPPED
    engine already looks right: a bright leading edge and a soft trailing haze,
    366 points, no pattern of any kind. Along-motion at 450 points is visibly
    worse -- hatching in the trail and a harder edge. The shipped one wins and
    it is not close.
  - THE RING. Along-motion at 550 points is a venetian blind. At 1,100 it
    smooths out and reads as a solid grey can. Even spacing by arc length
    instead of by angle did not save it.

So the topology change does not escape the trade, it ROTATES it: the artefact
moves from ribbing across the motion to combing along it, and hiding it costs
the same density 6g already measured. Same curve, ninety degrees round.

AND THE MORE USEFUL FINDING IS WHAT THE OPEN STROKE SAYS. Motion Smear is good
at what it was named for. The tube is specific to CLOSED shapes, where every
ghost contributes its far side as well as its near one -- a ring swept along
its axis genuinely fills a tube, and twenty-two outlines of it is a wireframe.
That is geometry, not sampling, and no amount of tuning the sample count
addresses it. If this is ever attacked again, the target is "a closed shape's
ghosts should contribute a silhouette, not an outline", and that is a different
and much harder problem than the one 6g describes.

Opacity was measured at the same time and confirmed what was expected: the
shipped page at 50% shows the SAME moire, dimmer. The ghost-to-gap ratio is
what makes the pattern and scaling every ghost together does not change it. A
control is still worth having -- artists want it -- but it is a control, not a
fix, and must not be sold as one.

**DO NOT CONFUSE THIS WITH THE MESH A SMUDGE USED TO LEAVE (fixed, v302).**
They look alike and they are not the same thing. The stitch above is in the
smear itself, it is the sample count, and it is still there. The mesh appeared
only after a field tool touched a generated page: smudge writes per-point
colour and size, so `uniformRun` stopped giving the ghost a single path, the
per-segment walk took over, and translucent round caps compound where they
meet. A run written at alpha 0.0314 painted 11.2 between vertices and 15.1 at
them, against the 8 a single path gives -- a 35% ripple at the ghost's own
point spacing. `uniformAlpha` and the wet-layer route closed it on both
surfaces. If a stitch-like pattern is ever reported again, the first question
is whether a field tool touched the page: one of these is a design limit and
the other was a renderer bug.

## 6h. Nothing tells you the document budget until you post (v301) — BUILT

Found while measuring 6g, and it is the more actionable of the two.

`MAX_TOTAL_POINTS` is 200,000 across a whole Skribl. **Nothing client-side
tracks it.** The smear planner budgets per FRAME -- `TWEEN_POINT_CAP` 14,000,
`TWEEN_GROUP_CAP` 4,500 -- and no code anywhere sums the document. The limit is
enforced only by the server, at POST.

It is not a silent failure: the server answers "Too many points overall (limit
200000)" and `showShareError` puts it on screen, and the drawing is safe
locally. But it arrives **at the end of the work**, and it names the limit
rather than what is consuming it. A generated page costs roughly **27x a
hand-drawn one** (~1,755 points against ~65 on the same drawing), so the real
budget is "how many smears", and nothing says so until it is spent.

**Done in v301.** `lib/pointbudget.js` owns the client's copy of the cap and
sums the document; Flip checks it *before* Motion Smear and In-between run,
declines with a chip naming the percentage spent and how much of it is
generated, and `shareSkribl` pre-flights the same total instead of letting the
POST discover it. The module is absent-safe on purpose -- if the script fails
to load, `budgetAllows` returns true, because a missing file must not take the
buttons away. The wall at the end is now a number you can watch.

The budget is the DOCUMENT's, so it is summed per document and not per frame:
the per-frame caps (`TWEEN_POINT_CAP`, `TWEEN_GROUP_CAP`) still do their own
job and neither one can see this one.

**AND THE OTHER CEILING WAS THE ONE THAT BOUND FIRST (closed in v302).** Found
while measuring this one. `MAX_FRAMES` is 200, it was enforced only at POST, and
a Motion Smear costs **two** pages -- the pose you draw and the page it
generates -- so 200 arrives at about **99 smears**. Measured across drawing
weights, only a very dense drawing reaches the point budget before the page one:

    pose weight   cost per smear   smears to the point chip   pages by then
    ~64 pts             272                ~735                   1,470
    ~160                680                ~293                     586
    ~400              1,700                ~117                     234
    ~640              2,720                 ~73                     146

On a ring pair the document passed 201 pages at 84,160 points -- **42% of the
point budget** -- saying "Motion smear added" each time, and went on to 261.
So the guard shipped in v301 was watching the ceiling that arrives second.

Both doors are guarded now: `budgetAllows` for the generative buttons and
`addFrame` for Duplicate and Blank, plus the post pre-flight. The message names
PAGES rather than size, because the remedies differ -- over on points you delete
a GENERATED page and free 27 drawings' worth, over on pages any page will do.

**Do not "fix" it by raising MAX_TOTAL_POINTS.** The cap exists to stop a
payload that pins a phone, and the comment above it in `validation.py` says so.
The problem is that the client spends a budget it cannot see.

## 6i. Blooby's card as a Flip: loop a stretch of pages, and a page that stays underneath (owner, after v319) — BUILT

**BUILT — kept for the reasoning.** The smallest size below: a looped
stretch, Forever included, on every surface that plays a Flip (#344); one page
painted, complete, beneath a range of pages, kept as strokes and painted as it
plays (#346); Loop and Keep under in the editor (#348); and the card itself,
drawn and then waving, in both editors' Ideas (#349, #365). The loop's
controls were redesigned after, as a trim frame on the strip (#352, #353,
#356). The other two sizes, two layers or a stack, are still 4 idea 2 and 6d.

THE IDEA. Blooby's trading card draws itself (a Draw-on page), then Blooby
waves in its window for about six seconds, then the whole thing starts over. It
shows off Draw-on and the wave in one piece, and it needs two things Flip does
not have:

  * LOOP A STRETCH OF PAGES. Mark pages 2 to 11 and say how long they repeat
    (times or seconds); Flip plays them on repeat, then carries on. It is
    Hold-a-page's big brother. Like hold, it must be serialised with the post so
    every player (link, gallery, library, in-post) plays it the same.
  * A PAGE THAT STAYS UNDERNEATH. Each Flip page carries its own strokes, so ten
    waving pages would each have to hold the whole card -- about 4,500 points,
    ten times, past the document's ceilings. A background page that the pages
    after it are drawn over is the cel-animation model, and it is the concrete
    case 6d (layers) did not have.

THE OWNER'S READ: "I think the idea brings up layers." Three sizes, smallest
first: one background page for a stretch (one small field in the format); two
layers on every page (rough and clean, 4 idea 2); a full stack. The first plus
the loop covers the card. Both are payload-schema decisions, so: mock first.

## 6j. The Colour block, shelved, not dropped (owner, after #339)

Panels: Colour made the panels you open to work with -- the Pen drawer, the
Media card, Tune, the pickers, the Post sheet, the Library's hero -- a block of
Skribl violet (#4b2fd0 to #2c1a86), with the selected dock tool solid violet,
as an opt-in beside Theme. Built, tested and merged in #339 (7733dc3), then
taken out (owner: "I might want it back. I just don't want to bloat the app
now"): an option few would find, that every new panel had to be right in
twice.

To bring it back, revert the removal commit (the squash of the PR titled
"Remove the Colour block"); everything returns at once -- the rules, the
Panels row in every menu, the inline boot's stamp, and the suites' Colour
passes, including its own census suite. Two things to settle first:

* THE NIB on the solid violet Pen tile: dark ink in Light, and a violet pen's
  line vanishes on the violet tile. Mocked: a white nib (C), or a white nib
  with a white edge round the line (A). Undecided.
* WHETHER IT IS AN OPTION OR THE LOOK. As a hidden option it cost the most for
  the least; if it comes back, the case for it is as the default.

## 6k. Several loops in one Flip (owner, after #353: "can we do multiple loops?")

Today a Flip has ONE loop -- `loop {from, to, times | ms | forever}` -- and that
is deliberate rather than an oversight: the single object is in the document
format, in the server's validation (`skribl/validation.py`), in the shared plan
every player walks (`lib/holdtiming.js`), and in every player that walks it.
#353 kept it at one for that reason. Several loops is a format change, so it is
a project of its own, not a control.

What it would take, in the order it would have to land:

* THE FORMAT: `loops`, a list of stretches that do not overlap, read alongside
  the old single `loop` so every document already saved plays as it did.
* THE RULES, on the server and in the lib alike: no overlaps, no nesting, and a
  Forever loop only as the LAST one -- pages after a Forever never play, so a
  Forever anywhere earlier would silently cut off every loop after it.
* THE PLAN: `plan()` walks the stretches in page order, each with its own count,
  so the editor's Play, the post page, the inline players and the exports stay
  one answer.
* THE STRIP: one trim frame per loop, each chip naming its own pages, and the
  handles of two loops that meet must stay separately grabbable.
* THE PLAYERS' BYTES: the lib ships in them, so the byte ratchets will move,
  and that is the owner's call each time.

## 6l. Blooby around the app, and on dark grounds (owner, at the v319 seal; parked before the next) — BUILT

**BUILT — kept for the reasoning.** Each place was mocked in both themes, on a
phone and a desk, and picked by the owner after v322: his pen above "Draw
anything" and "Draw page 1" on an empty canvas, and his question mark where a
drawing can't be shown or the Library's list didn't load (#474); his cheer
beside "Posted!" (#476). The dark ground was answered by a badge, not a
sticker: wherever the app shows him on a page he is the Home Screen icon in
small with the whole star, which brings its own lilac, so one picture reads in
both themes and on every canvas colour (owner, of the white-edged sticker it
replaced on the empty Library: "the sticker doesn't cut it and looks bad in
both themes"). The oops and sleep poses are drawn and unused. What the owner
asked for next is 6m. (Used since Dec 19, N5: his oops, sleep and question
mark on the site's kind cards, and his oops on the Post sheet's failure card.)

Carried as "still open" through two seals and put here by the owner, asked
before the seal after v320, so it is a plan rather than an open question.

WHERE HE IS: the Home Screen icon, on the owner's white star (#358), and the
empty Library, waving (#321).

WHERE HE COULD GO: waving above "Draw anything" on an empty canvas, cheering
after a post, and an oops on an error page. Each pose is already drawn from
his own strokes: `harness/tools/blooby.py pose()` has wave, pen, cheer, think,
oops and sleep.

THE DARK GROUND: he is drawn for paper and light grounds, and on the dark
canvas or the dark theme he needs a treatment. The owner liked the big
"bubble" sticker best, with lavender lines as the fallback; on paper and
light grounds he is drawn as he is.

Build it as one pass: mock each place, phone and desktop, both themes, before
any of it.

Asked again in the cleanup before the seal after v320, "does blooby celebrate
when you post?" -- he did not then; a post said "Posted!" and nothing more --
and the owner's answer was "keep it parked until after the audit". He cheers
now (#476), and START-HERE puts him on the device check.

## 6m. The first hello: Blooby on his star, then the mark that writes itself (owner, after #476 and v327) — BUILT

THE ASK, the night the cheer merged: "make a blooby waving start small then
emerge at full screen. Animate him waving the whole time. Keep star background
logo and start blooby small and grow full size -- show multiple
interpretations and iterations of your perspective on what that means. Mock it
and think kind and cool. ... As a .skribl"

WHAT EXISTS: seven takes, each a real Flip drawn with the pen through the real
editor by `harness/tools/make_grow.py`, on a 9:16 canvas in the icon's lilac.
The whole star is the page underneath, drawn once; Blooby is redrawn a little
bigger on every page, his arm at the next step of the wave; at full size his
wave loops forever, one wave a second at 12 pages a second. The owner has all
seven as .skribl files (Flip, ⋯ → Open a backup) and a filmed mock. Measured
from the takes as drawn here:

    take                          pages   pen points   full size at
    A1  even                         49       26,247        2.1 s
    A2  eased                        49       28,929        2.1 s
    A3  eased, settle and twinkle    51       30,944        2.2 s
    B   pops up from a dot           39       24,227        1.2 s
    C   walks up to you              65       28,614        3.4 s
    D   draws himself, then grows    46       27,975        9.6 s
    E   the whole logo grows         34       40,445        1.8 s

D's drawing-in replays at the pace its pen events were sent, about eight
seconds on a loaded box; redrawn on a quiet one it comes out quicker. A3 is
2.3 MB as a .skribl, 0.4 MB gzipped.

CHOSEN, by the owner at the v323 seal (asked "what does all yes say yes to?"
first, then picked):

* WHICH TAKE: C, "walks up to you". "I like the one where blooby walks in from
  far away. he's small and he walks in to be big." Not the default A3.
* SPEED: "just right", as drawn: about 3.4 s to full size.
* WHERE HE LIVES: the first time Skribl opens on a phone, growing to full
  screen and waving, then fading into the canvas; once only, a tap skips him,
  a still hello under Reduce Motion, and one piece of code for both editors.

NEXT: the mock, before any of it is built: C on the first open, light and
dark, phone (402px) and desk, beside today's empty canvas; measured, including
how 3.4 s feels as a first hello and that a tap skips him at once.

MOCKED, the same night, on the real Pad page in the real in-post player, phone
402x874 light and dark. What the owner's eye found, and what fixed it:

* "SEE THE WHITE IN THE STAR MISSING": at full size Blooby stood below the
  star's middle, his feet and shadow on lilac beside its narrow bottom point.
  He was 0.70 of the width tall on a star reaching 0.5; the icon has him barely
  taller than the star's reach. Fixed by the icon's share (0.525) and standing
  him 0.087 of the width higher, where the star is 76 px wide each side of his
  feet against his shadow's 59. The bigger-star alternative was mocked too; its
  side points run off the screen, the white band turned down when the takes
  were first drawn.
* "THE STAR EDGES LOOK BLURRY": the band of light round the star (soft, with a
  round blob at each tip) is gone; the white fill now reaches the corners (456
  lilac device pixels inside the star at 3x before, 0 after, the count first
  shown to read 0 on a painted solid star); and the player draws at most 2
  pixels per point where an iPhone shows 3, so the hello draws at the phone's
  own 3. Only the hello: feeds and the Gallery keep the cap.
* The tool's switches for all of this are in `harness/tools/make_grow.py`'s
  docstring. Mock films did not play in the owner's viewer; GIFs rendered page
  by page through the player at 3x did.

ALSO DECIDED, AND BUILT: Blooby comes off the empty canvas ("It's too much"), on both
editors: the words stay, and sit at the canvas's middle without him (40 px
below it with him). So the hello fades into the canvas rather than shrinking
into a badge.

SAID YES TO ("all yes on the hello") and BUILT after v323: the star as
fixed, sharp at 3x, one wave then the fade, a tap skips, a still hello under
Reduce Motion, one module for both editors (lib/hello.js,
`_skribl_hello.html`, brand/blooby-hello.json; verify_hello). The badge came
off first.

THE SECOND ROUND, after v327. The owner: "his background looks super low
resolution. and it just doesn't grab me. since it's the first thing and first
time - it has to be awesome and kind"; "shouldn't he be on laptops too - any
first time?"; "weird nubs on the edge of star tips"; "I was hoping for a super
crisp look, but it looks kind of blurry". Mocked as four takes on his star,
and the owner: "C looks good". C was built, and before it merged the owner
asked whether the first hello should be the brand itself, written and then
evaporating. Mocked twice more, the second time as the app draws its mark:
M1, the dot bounces in, and M2, Blooby lands on the i. The owner: "I like
m1", then of its dot, "It's to the right?", then "all yes". BUILT, as M1
(C never shipped):

* The mark writes itself: the header's own mark, the same one stroke and even
  line, laid down by the real pen in the sweep's colours, Skribl purple to the
  accent blue (1.6 s). The i's dot drops in, stretched as it falls and
  squashed as it lands, bounces, and rests over the i (0.75 s). Then the ink
  lifts away in the order it was written, rising a little and softening, and
  the canvas shows through as the last of it goes (0.9 s). About 3.4 s, and
  9 KB as served where Blooby's star was 299.
* THE WINK (after v327, the owner: "it's just a little flat", then, of four
  more ideas mocked beside it, "A, the wink. build it."): settled over the i,
  the dot closes like an eye and opens again, half shut, a line, half open,
  then rests (a third of a second more, the dot's part 1.08 s). The first
  round (pen pressure, a sheen, a splash) was "now" still, "none of those
  really capture what I was looking for"; side-eye, a tardy dot and a hand-off
  onto the pen were the others in the second.
* On the page's own ground, light or dark, as under the header's mark.
* The dot over the i, in the header too: before the skew its middle is
  straight above the i's top. It sat 1.3 units right, which only showed once
  the mark filled a screen. `harness/tools/make_hello.py` draws the hello from
  the template's own paths, so the two cannot drift.
* Sharp: the box on whole screen pixels and the drawing a whole number of its
  pixels to each, twice the screen's where the drawing stays within 8 million
  pixels (laptops, smaller phones) and one for one past it.
* Every first visit, on any screen; never in a composer's frame. A tap, a
  click or any key skips it, and the key does nothing else. Someone who met
  Blooby meets the mark once. The visit it comes, the button cards' first note
  waits for another.
* The replay link (owner: "Yes to the replay link"): an address with
  ?hello=again, on the Pad or Flip, plays it again whether or not it was seen,
  and every reload of that address plays it again.
* Its ground first (after v327, the owner: "on a reload it goes to the canvas
  first, then goes to the skribl cursive"): the page's head decides whether it
  comes before the first paint and lays its ground over the page, so the
  canvas is first seen as the ink lifts. The ground stays while the page's own
  scripts come, as an app's launch screen does, never past them by more than
  0.3 s, and goes by itself at 8 s if the hello never runs.

LEFT, named:

* The Blooby card's title, in the two help demos that draw the card
  (blooby-card, flip-blooby-card), is a drawing of the mark with its dot at the
  old spot. Its tool reads the new spot; the demos take it when they are drawn
  again (drawn again after v327: the dot over the i on both, read off the
  drawings by verify_helpdemos).
* A Flip whose loop a viewer turns off (the full-screen bar, the Library)
  ended on its first page, not its last: at its very end the player's clock
  comes round to page one (fixed after v327: the player ends every Flip on
  its last page whole, as the editor does, and the hello no longer asks for
  the last moment itself).

Not tested here: the iPhone's engine, SF and Segoe UI (verify_hello measures
it in Chrome).

## 6n. How it works: show it, hand over the pen, keep the manual for looking things up (3 and 4 built)

ASKED after the hello mock: does How it works make sense, and should it be
reimagined? Measured on the Pad and Flip, phone and desk: it opens on a
2,726-word manual (Flip's 4,125), 56 and 64 entries in 12px text, one step a
155-word sentence, desk lines past 100 characters; the examples sit behind one
bar, two to a row about 180 px wide on a phone, three of the first being
pictures of the app's own screens. What works: the examples are real drawings
in the real player, Try it, search, nothing loads until asked, stills under
Reduce Motion, contrast 5.6:1 light and 6.3:1 dark, all 19 examples named.

WHAT THE BEST OF THEM DO (looked up at the owner's ask): people learn by doing
(Apple's onboarding guidance; NN/g's study of 70 people on 4 apps: 91% task
success after a tutorial, 94% after skipping it); help belongs at the tool, once
and sparingly (Apple's tips; Duolingo's hints in the moment); short demos with
a way straight into the tool (Adobe Fresco, FlipaClip); the manual searchable
and out of the way (Procreate's handbook). Looom, beautiful and award-winning,
is the warning: controls that feel obtuse at first get learned from outside
courses.

THE PROPOSAL (the owner picked layout 1, Watch first, from a mock of three:
1 Watch first with Look it up as the second tab, 2 Look it up first, 3 both on
one page):

1. First open: Blooby's hello (6m), the only thing shown uninvited.
2. Help at the tool: the first time a tool is picked, a small card above the
   tools plays its example with one kind line and "Got it"; once only, never
   over the canvas.
3. How it works opens on Watch: the examples big, one at a time, swipe for
   the next, Try it hands over the pen; chips for Start, Tools, Ideas.
4. Look it up: search and short answers, one or two sentences each, "More"
   for the rest, 15-16px text.

Goes away: the manual as the first screen, the steps that repeat the Start
examples, app pictures too small to read, 12px text. Flip shares all of it
(one help drawer and one examples module today). Order: 3 and 4, then 2,
after the Blooby work. NEXT: a mock of 2 and 3 beside today's, phone and desk,
both themes.

BUILT, 3 and 4 (layout 1, after v323): two tabs under the title band, Watch
and Look it up, and every opening starts on Watch at the top. Watch: the
examples big, one under another on a phone and two to a row on a desk (the
mock's layout; a swipe from one to the next is not built), chips, Try it, and
on a tool's card "More about" it, which opens its entry in Look it up. Look it
up: search, one sentence on how Pad and Flip relate, each entry its name and
first two lines with More for the rest (every word stays in the entry, so a
search still finds and shows it whole), 15-16px text; Make a Skribl last,
closed. The bar and the sheet it opened are gone, and their previews with
them. One help drawer and one examples module, so Flip has all of it. Left: 2,
help at the tool.

Whichever home, he plays in Skribl's own player (the takes were filmed in the
in-post player, `inlineplayer.js`), so "drawings that draw themselves" is the
greeting itself. Shipping the file into the app is the payload-size question
above: `lib/pointpack.js` keeps a point in four characters.

## 6o. The ⋯ menu, smaller and kinder (owner, after v323: built)

ASKED: "What about a crowded … menu? Is there a way to consolidate that menu?
... Could drafts and backups be one choice each?" Measured on the owner's
402x874 phone: fifteen equal rows at 14px over 12px, 769px of the screen,
and it still scrolled, with Report a problem, Tips, Theme and Canvas 299px
below the bottom. It scrolled on a desk too. Nothing counts which buttons
people press, so "used most" is a judgement: Export, saving a draft, New and
the Library.

THE MENU NOW (the mock, then "I like it all. Yes to all"): which editor, as
the app's sliding tint; four tiles, New, Save, Export, Library; four rows,
How it works (still first and tinted), Your drafts, Public gallery,
Settings; Report a problem and the version at the foot. 540px on the phone,
no scroll on either screen, names 16px over 14px, every target 44px. One
partial for both editors (`_skribl_menu.html`) and `lib/menupages.js` for its
two pages: New Skribl (the canvas shape, then one tap to start; Undo brings
the drawing and its shape back) and Settings (Theme, Tips, Canvas). Drafts
and backups are one row: Your drafts holds this drawing's name and Save,
every saved draft, and Save as a file / Open a file. How it works' tabs and
chips became the sliding tint too ("Are they consistent with other choices?").

Not built, and asked about: a count of which buttons are pressed (private,
in Skribl's own database; only with the owner's yes), and naming the
drawing from the header, which has no name in it today.

AFTER IT WENT LIVE (owner: "It looks good"): Settings in the menu wears a
gear, the header's sliders are named Tune on both editors, and the first Save
of an unnamed drawing asks for a name, the date name filled in and selected.

NEXT, IN THIS ORDER (owner, after v323), and since done (6p builds Hold to
learn, Draw along, Show me and the "?"): "finish the … first. Don't start on
how it works until we're done with …". When the menu is merged and the owner
is happy with it, come back to How it works (6n). Its open ideas: Hold to
learn (press and hold any control for a card with its example), Draw along
(an example plays faintly on your own canvas to trace), "Show me" (ask in
your own words and the real button glows), help when stuck, a quiet "?" in
both editors, a "Things to try" list, and accessibility under all of it. The
owner found layout 1 better but still "difficult to use" and "pretty generic
thinking"; the last proposal put Hold to learn and Draw along first.

## 6p. Help in four layers (owner, after v323: "Can we combine them so we get the best, most helpful yet unobtrusive?"; pieces one, two and three built)

Three pitches (Ask, Hold to learn, the little book) were joined into one help
that stays quiet until reached for, quietest first: ON THE BUTTON (hold it
on a phone, rest on it on a desk: its card, with its example), ASK (How it
works becomes a field in your own words, "New here? Watch Skribl in a
minute", what people often ask, and Show me, which lights the real button and
opens that same card), THE LITTLE BOOK behind "New here?" (one idea a page,
Draw along from its pages), and NAME EVERY BUTTON (? on a desk). The only
thing that appears unasked is a first-time note, once.

PIECE ONE, BUILT: lib/learncard.js. Holding keeps every job it had (owner:
"how will that affect buttons you hold already like moving pages on flip?"):
Flip's pages, the slider's - and + and the x1 badge get their card from their
name tag. Flip's sliders have no - and + (Pad's do, on a desk); noticed
here, not changed.

PIECE TWO, BUILT: lib/ask.js (the Ask mock, "All yes"). How it works is one
field; a sheet on a phone, a dialog in the middle on a desk. Thirteen how-to
answers to start (each editor sees its own), written as steps with Show me;
the rest come from the entries, with everyday cousins of the words. A card's
More asks Ask for the button.

PIECE THREE, BUILT: lib/book.js and lib/drawalong.js (the little book mock,
"Yes to all as long as it's kind"). New here? opens the little book: one
idea a page, its example playing (Pad six pages, Flip five). Draw along
lays the cat's real strokes on your canvas one at a time; any stroke counts.
It never opens by itself. NEXT: more Draw along drawings (one per tool, as
the examples grew), Draw along on Flip across pages, and more answers over
time, from what people type and find nothing for (nothing typed leaves the
app today, so that needs the owner's say).

## 6q. Blooby as the S: the owner's icon, filed, not built in (owner, after #627)

The owner sent four renders of a new Home Screen icon: Blooby as a white S
on a lilac tile, his arm raised to the star. Asked to make it more Skribl,
Cal redrew it with the pen, and the owner: "That image looks nothing like
this. Yours is sloppy." The lesson: their clean, confident curves are the
point, so their render is used as it is and never redrawn. Shown with two
changes only, the pick was "mine with deeper edges. File it away", then
"Let's forget about that for a while."

FILED: `docs/brand/s-blooby-icon.png`, 1254px square, the render pixel for
pixel but for two changes. THE CORNERS: the black outside the rounded
corners, flooded from each corner over dark pixels and 4px more for the
rim, filled from the tile around it (push-pull) and softened 6px inside the
fill alone (an icon file is a full square; the phone rounds it). THE DEEPER
EDGE: from 0.62 to 1.06 of the way out (a squircle's distance from the
middle), eased in (to the power 1.6), the ground moves up to 72% of the way
to `#9179ff`, and the white S, arm, star and face not at all. On a light
Home Screen its edge reads 2.0:1, as today's icon does (as rendered, 1.6:1).

TO BUILD IT IN, when the owner says: the three files (icon-512, icon-192,
apple-touch-icon at 180) made from it instead of `harness/tools/blooby.py
icon`, the icon notes there, and `verify_identity` taught the new icon (it
reads today's: the star's top point over his head, the lilac beside him).
A vector from the owner would make sharper files. The small Blooby pictures
in the app stay as they are unless the owner asks. Not tested: how iOS 26
tints and relights it on a real iPhone.

## 6r. Flip's pen lands up to 2px off at the canvas's edges (measured during #648; fixed after v330)

**FIXED after v330** (the owner's "all yes" to the speed fixes, Nov 4;
DECISIONS: "Flip's pen lands where it is put, out to the canvas's edges"):
padBox() is the canvas's box less its frame at the zoom's scale, and pos(),
the artwork drag and the replay's dot read through it; verify_flipedges puts
the pen a pixel in from each edge and reads where it lands, red on the old
mapping first. What was found, as measured then:

Flip's canvas has a 2px frame, and since B (#648) the drawing fills the
inside of it, pixel for pixel. The pen is still mapped through the frame's
OUTSIDE: a point is read as a share of the canvas's whole box, frame and
all, so a stroke at the very edge lands up to 2px from the pen (the error is
nothing at the middle and grows to the frame's width at the edges). It was
there before B, hidden by the bitmap being squeezed the same way. The Pad has
no frame and is not affected.

TO FIX: map the pointer through the content box (the box less the frame on
each side) wherever flip.js turns a pointer's place into the drawing's units,
and the eyedropper's lens with it, with a row that puts the pen a pixel in
from each edge and reads where the ink lands, red on today's mapping first.

## 6s. The music drawer as D, four doors (owner, after #654: "I like D") — next to build

Picked from the mock (Now, D and E, the real drawer on a stand-in song:
https://claude.ai/artifact/B9Shg9YZX1zmdJ4fsmshfG). The song, Hear the loop
and the timeline stay on top; under them four tiles in a row, as the draw
drawer has them (Length, Beat, Restart, Exact times), each saying what it is
set to and opening its group underneath. More goes: what it held is in the
four, Tap the beat in Beat. The defaults the owner was offered for the rest,
not overruled: one door open at a time; Length's three choices (Skribl's
pick, Fit my drawing, Whole song) as cards with the 4 · 8 · 16 · 32 beats row
under them; shorter words inside the doors. Pad and Flip share the drawer,
so both change at once; the suites that open More, the pick or Exact times
learn the doors, red first, and the help words that say "in More" change.

BEFORE BUILDING, THE WHOLE DRAWER (owner: "now that we are doing all this
new stuff, you should probably think about the design for the drawer again
and make sure it all makes sense before we build it, then have to rebuild
it after we make changes"). Mock the drawer as it will end up, every piece
of 6t in its place, and build D only on the owner's OK, in steps toward
that one picture. What it decides, each with options and a pick: where the
click's switch sits (pick: beside Hear the loop, since it is used while
listening and checks every door's work, as a DAW keeps its metronome by
the transport); the Beat tile's words for where the tempo came from
(heard, tapped, or set by the end); songs in three (the Length row in
beats, 3 · 6 · 12 · 24 for a waltz, and a small choice of 4 or 3 beats a
bar in Beat for when the ears hear it wrong); the taller box's control
beside Magnify's - and +; the lane's height for Flip's page pictures when
the box is tall; the tiles spanning a desk; the thinner loop line. Shown
for a song in four and a waltz, the Pad and Flip, light and dark, phone
and desk. None of it needs a fifth door. Mocked on the app's own code,
the loop playing and the click heard (https://claude.ai/artifact/KTcnYw6jf2ZzAeikaAtiFe,
Today and New, the Choices with the picks). What the mock settled on its
own: the click by Hear the loop is one pill with it (a third column in the
transport pushed "Play with my drawing" out of its button on a phone); the
Beat door's picture is the timeline's beat dots, the metronome being the
click's now; a stroke's ink in the lane moves toward the lane's own words
only as far as 3:1 takes (a dark ink on the dark lane, a pale one on the
light lane); growing the box keeps Hear the loop where it was (the page
scrolls by what the box grew). From the owner's Wavebox Audio
Editor screenshots ("they may be overcomplicating things too. we want to
keep with our 4 pillars"): its effects, EQ, pitch, channel mixer, copy and
paste and recording stay out, a loop under a drawing needs none of them;
its lit selection with the rest dimmed, its handles low on the wave, its
overview strip and its tall wave on a phone are what the drawer already
has or is getting. Two things in from it (owner: "yes, they seem like good
ideas"): PINCH TO ZOOM in the mock (Wavebox gives half its wave to "Zoom &
Pan"; the timeline has no
pinch today): sideways for time, up and down for the taller box, locked to
whichever way the fingers first move, two fingers so it never fights a
finger scrolling the page, and Ctrl and the wheel or a trackpad pinch on a
desk, the - and + and the taller control staying for anyone who does not
pinch; not testable here on an iPhone. And THUMB REACH as a check: Wavebox
keeps play at the foot, so measure where Hear the loop and the click land
on a 402 x 874 phone and keep them within a thumb's reach.

THE OWNER'S PICKS, "All yes" to all ten (27 October, after the whole
drawer mock and the speed and cards mock), and the build order:
the two small PRs first (the speed choice's ends, built in #655, 6u; the
tray tools' cards, 6v), then the drawer as one PR in steps, toward the
whole-drawer mock's New:
1. D's four doors (Length, Beat, Restart, Exact times), More gone. Built
   (DECISIONS, the music drawer's four doors).
2. The draw drawer's tiles, and D's, grow to span a desk (the phone as it
   is). Built (DECISIONS, the drawer tiles span a desk).
3. The loop's edge line 1.5px and sharp (whole device pixels). Built
   (DECISIONS, the loop's edge line, sharp).
4. The click in one pill with Hear the loop, and the beat's dot lit on
   each tick. Built (DECISIONS, the click and the beat lit as heard).
5. The end sets the tempo; the Beat door says where its tempo came from
   ("83 · heard", tapped, or set by the end). Built (DECISIONS, the loop's
   end sets the tempo).
6. The taller box: one tap for twice as tall, the arrows glyph beside
   Magnify's - and +, gliding (below); the wave filling the box zoomed in
   deep; pinch to zoom. Built (DECISIONS, the taller box, the wave filling
   it, pinch to zoom); the lane grows with the box in step 7.
7. The drawing's lane shows the drawing (Flip's pages as little pictures,
   the Pad's strokes in their own inks, at 3:1 against the lane). Built
   (DECISIONS, the drawing in its lane), Flip's lane growing with the box.
8. Songs in three: the ears hear threes, and a waltz counts 3 · 6 · 12 · 24.
   Built (DECISIONS, songs in three), with Beats in a bar in the Beat door.
Then the ears' speed measured at phone pace (a Worker if it shows), and
ten of the owner's songs by ear with the click on (6t). Each step's
suites, help words, contrast census and docs ride with it.

THE GROW GLIDES (owner, on the mock: "when the waveform expanded to a
longer style it was not a smooth transition, it shook and jerked"). Read
on every frame as it was shown, the mock's grow did four things wrong, and
the build does each the other way. Its clock began before its first frame,
so the box shrank 5 to 27px before it grew (the jerk). The timeline paints
a new size on the frame after (its ResizeObserver asks for one), so every
frame of the grow showed the frame before stretched to fit (the shake).
The page caught Hear the loop up only after half a pixel of drift. And
Flip's lane went to its full height at once. So the clock starts on the
first frame; the box moves in whole pixels and the page scrolls by exactly
what it grew, read off Hear itself; the lane grows with the box; and
`lib/musictimeline.js` paints a new size in the frame it is laid out (its
ResizeObserver paints rather than asks). The drawer's suite reads the grow
on every frame, up and back, on the Pad and Flip, a phone and a desk, red
first the way the mock did it: in the mock, 28 of its 40 rows were red as
the owner saw it, and each fix undone alone turned its own rows red.

Three more for the same change (owner, with screenshots):

- THE DRAW DRAWER'S FOUR TILES SIT LEFT ON A DESK. `.dp` stops at 520px and
  the drawer is wider there, so Brush, Size, Feel and Eraser leave a gap on
  the right that the colours above them do not. On a desk they should span
  the drawer evenly, as the colours do; mock both ways (the tiles grow, or
  the gaps do) beside today, the phone unchanged. D's own tiles are `.dp`
  too, so they come out the same.
- THE LOOP'S EDGE LINE ON THE TIMELINE IS TOO THICK: 3px
  (`.mt-tl-handle::after`). Try the owner's 1.5px and 2px, on a 1x, a 1.25x
  and a 2x screen (half a pixel blurs at 1x), the grip and its 44px drag
  band as they are.
- THE TIMELINE TALLER (owner, with ACID Pro 7's + and - for track height:
  "add a little magnifying glass to the loop visual to expand it vertically
  too so it would become a bigger box showing more of the wave"). Today the
  timeline is two and a half strips tall, and Magnify's - and + zoom in time
  only. Mock a small control that makes the box taller, the wave growing
  with it (one tap taller and one back, or - and + in steps), beside today,
  phone and desk, light and dark. A second magnifier beside Magnify's could
  read as the same button, so mock a taller-box glyph beside the magnifier.
  The handles' drag band, a finger that moves up or down first scrolling
  the page, and the slim strip that follows you down stay as they are. With
  512x it shows where a hit begins. Pad and Flip share the timeline.
  The owner's research on zooming names two vertical controls, the box's
  height and a visual gain (1x to 16x or 32x). Today the wave is drawn
  against the song's loudest moment (`peaksOf`), so a soft first note after
  a quiet intro can be a pixel or two tall, just where a start is placed.
  Rather than a second control, mock as an option the wave filling the box
  when zoomed in deep (64x and up, where the wave itself shows), gliding as
  it changes, and as today at the wider zooms, so loud and quiet still
  compare (owner: yes). The deepest zoom stays 512x (owner: yes): a pixel
  there holds a few samples (more for a long loop under a long drawing),
  between the research's sweet
  spot (16 to 64 a pixel) and its one sample a pixel; past that, to 24
  pixels a sample, is for mending pops by hand, which Cut on silence,
  Smooth restart and the fades already do. The research's cache of levels
  is already in: the song's loudness once, in blocks of 128, 1,024 and
  8,192 samples.

## 6t. Skribl's ears, next (owner: "the most powerful and accurate, yet simple (4 pillars) and fast module that we can create")

The owner's friend sent three plans for hearing a loop's beat: the ACID
Beatmapper Wizard in Python, a modern one with the drums split out by an AI
model, and one for a phone, in the page. Read against `lib/musicears.js`,
most of all three is already in, and parts of it are done better. What is
left comes after D (6s), each mocked first where it shows:

- THE BEAT CLICK (owner: yes). A soft tick on each beat while Hear the loop
  plays, a switch beside Tap the beat, off at first: the Wizard's metronome
  step. An ear hears a wrong beat within a bar, which marks on a timeline
  cannot show, and it tells a person whether their taps landed. It rides the
  clock the loop plays on, not a timer, and never reaches a post or an
  export. Pad and Flip share the drawer, so both get it at once. Mock,
  as an option for the owner, the beat's dot lighting on each tick (ACID
  counts bar and beat as it plays: 6.2.000; owner: yes, as an option).
- THE END SETS THE TEMPO (from the Wizard's "click the end of the first
  bar"; owner: "all yes", mocked with the click after D). Zoomed in, a
  start let go near a beat
  stays and the beat moves to it; an end only settles on whole bars at the
  tempo there is. Let the end do what the start does: zoomed in, an end let
  go within an eighth of a beat of whole bars stays, and the tempo becomes
  the one that makes the loop exactly those bars (with a smooth restart,
  measured to the bar line, a blend's length before the handle). That is
  the Wizard's two clicks across up to eight bars instead of one. Today the
  only tempo a hand can set is Tap the beat's, to a whole beat a minute, so
  a live band or an old record between whole tempos cannot be matched. With
  the click: hear the ticks drift by the loop's end, zoom in, put the end on
  the hit. Flip's Match the beat refits to the new tempo as it does to taps.
- THE DRAWING'S LANE SHOWS THE DRAWING (from ACID's video track, the film's
  frames along the song; owner: yes, after the click). The lane marks each
  stroke when it was drawn, all in the accent (the Pad), and each page as
  long as it shows, numbered (Flip). Let Flip's pages show their own little
  pictures where there is room, and the Pad's strokes their own inks, so a
  person sliding the song under the drawing sees what is drawn on each beat.
- FAST ON A PHONE, MEASURED FIRST. **Built after v330** (6z item 12: the
  ears listen in a worker). Was: `listen()` mixes the song down to one
  channel at 22.05 kHz in one go before it starts slicing (`mono()`), then
  waits on a timer between slices of 8ms, which some browsers stretch to 4ms
  or more once timers nest. Measure, on a two-minute stereo song, the longest
  the page is held and the time to a pick, on this box at full speed and
  slowed four times as a stand-in for a phone (there is no phone here). If
  either shows, move the ears into a Web Worker: the page never waits on
  them, and they run without the pauses.
- SONGS IN THREE. Built in step 8 of the whole-drawer mock, on the owner's
  "All yes" (DECISIONS, songs in three): the ears hear threes, the drawer
  counts 3 · 6 · 12 · 24 for them, and Beats in a bar sets four or three by
  hand. Left over: a round of one beat for Flip's Beat in a waltz (Beat's
  rounds there are 1 and 2 bars, as a quarter or half of a bar of three
  ends between beats; a round of a beat needs the post's `beat` to take a
  third of a bar, which the server's check does not yet), and a fast waltz
  heard at half its speed, counted in bars of two (Tap the beat sets it).
- THE OWNER'S OWN SONGS, BY EAR. With the click in, ten of the owner's songs
  played with it on; any that sound off become the ears' next cases, kept as
  timings and never committed (the real recordings stay out of the repo).
  That measures the ears on real music, which `verify_musicears`'s songs,
  every beat known, cannot.

Already in, so not built twice: one channel at 22.05 kHz; a log-spectral
flux (log(1 + 10 · magnitude), bin by bin); the kick below 150 Hz; drum hits
as bursts (many bins growing at once) rather than a 2 to 5 kHz band; the
tempo refined to a thousandth over two minutes, not read from one bar; a
beat of its own for each stretch of a band that speeds up; loops of whole
bars, 20 s at most; and the join made by Cut on silence (both ends moved
together, so the length is kept, matched on every channel) and Smooth
restart (the end's tail folded under the start, a true crossfade of the
person's length), not a zero crossing at each end or a fixed 2ms fade.

Asked and not taken, and why: the drums split out by an AI model (Demucs,
Spleeter or any model run in the page: megabytes to download inside a social
site, and slow on a phone, unmeasured here; on a server, people's songs
uploaded to a paid machine); the first downbeat taken as the loudest or the
first big hit (an intro, a pickup or a crash on bar 2 fools it: the ears
take the bar where kicks and chord changes gather, and keep intros and fades
out of the pick); a grid warped to a live drummer (DTW), when a loop is 20 s
at most. If the ears ever miss real songs that the steps above cannot fix,
the modern route is a small beat-finding model that hears the whole mix,
measured against these ears first.

## 6u. The speed choice's ends (owner, with a screenshot: "everywhere this strip is the padding on right and left side is off - not enough")

The speeds `lib/replayline.js` opens under a replay (¼× to 16× and Fit, on
the Pad, the link page, the Gallery, a post's box, full screen and the post
and drafts previews; ¼× to 4× in Flip's Tune) are one pill, `.rl-chips`,
with the Pad's and Tune's own tweaks. The pill keeps 4px inside its edge
and each speed a few px of its own (4, 6 or 8), so "¼×" and "Fit" sit
nearer the rounded ends than the speeds sit to each other, and the curve
makes it look nearer still. Mocked, each place today beside two fixes and
measured live in the viewer's fonts (https://claude.ai/artifact/8F1nLN8ZUxVCBPb5e1snL8).
Here, ends against the space between two speeds: the Pad's desk pill
16.7 and 18.7 against 27.8; Tune's 15.3 and 5.5 against 23 (on a 402px
phone its eight 44px speeds overflow the row, "Fit" about 5px from the
edge: a bug today); everywhere else 9 against 10. B opens the pill's sides
by the shortfall (+10 the Pad, +5 Tune with its speeds 40px on a phone, +4
the rest), so each speed stays centred in its purple; A gives the end
speeds the room instead, so a picked end's purple reaches the curve but its
word sits off centre. My pick B. One rule for every place, then
`player.css` re-emitted; a small PR of its own. The replay line above it,
whose bars start against its left edge, is checked the same way.

BUILT, B, in #655 (owner: "All yes"): 8px inside each end on the Pad's line,
the link page and the post's box (which keeps its own copy), 14 on the
desk pill, 11 in Tune. Measuring it found Tune's eight ran off a phone (they
share the pill evenly now), and that a 320px phone's line held the pill too
tight (it may reach past its line, never within a twentieth of the screen
of its edge). verify_replayspeed, THE PILL'S ENDS.

## 6v. How it works, made again once the look settles (owner: "it will be a big project and we should definitely wait on most of it, until things looks and function as we want")

The owner: "once we get to a place where we feel like we have the
aesthetic we like and the interface isn't going to change again, we need
to redo all the how it works videos because the entire look of the app has
pretty much evolved. probably some new ones too. we can perfect those
videos too (like the speed and effects of a click, etc.). also, double
check all the how it works folder and make sure it includes all the tools
and functions as well as nothing being stale."

Today: nineteen clips in `skribl/static/help/clips/` (each light and dark,
as MP4, WebM and a still), all made on 2026-10-18 by
`harness/tools/make_help_clips.py` and checked by `verify_helpdemos`, and
the drawings to watch in `skribl/static/help/demos/`. Since then the
drawers took the menu's paper and a size up in their words, the music
drawer gained its timeline, ears, beats and 512x (and D to come), Flip
gained Match the beat, and a desk got the bigger canvas and full screen.

Since then (to Nov 1) the help cards brought examples of their own, made
the same way and each also in How it works: the draw drawer's, Tune's,
Text's and the music and photo drawers' (DECISIONS, after v330). Known
stale: Motion guides, Smear weight and Onion skin still show the old Tune
sheet (the owner, Nov 1: "We may have to wait to refilm how it works").
The examples stay on the phone: a desk copy of Add a photo and Add music,
a file dropped on the drawer, was offered and declined ("Not important.
People know to drop files there."). Zoom stays the one desk clip, a pinch
being the phone's way.

When the owner says the look has settled, in this order:
- THE CENSUS: every tool and function on the Pad and Flip against the
  clips and the How it works words: which have no clip, which clips show
  an old look, which words name something that changed or is gone.
- THE TIPS, in the same census (owner: "the push for tip, or hover for
  info tip on desktop needs to be expanded and updated too"; "on a phone
  its press and hold. on the desktop it's hover for like 2 seconds"). The
  card on the button (`lib/learncard.js`): held about half a second on a
  touch screen, rested on two seconds with a mouse; its name, one kind
  sentence, its example playing itself (a phone recording for Photo, music
  and Post), More and Got it, and "?" tags every button with its card.
  Under it a mouse's name on hover and keyboard focus (`lib/tooltip.js`,
  from each title: about 141 in the templates, more made in script), and
  a first-use hint once ever (`lib/hints.js`). The cards play the same
  examples How it works plays, so making the clips again makes theirs
  again too. Which buttons have no card, which cards' words or recordings
  are stale (the music one most of all), which new controls want one (the
  doors, the click, the taller box).
- ONE CLIP FIRST, made the new way and shown light and dark for the
  owner's OK: the pointer's speed and its tap, the pacing, the framing,
  the same bar as the drawings to watch.
- THEN ALL OF THEM, the old ones made again and the missing ones made, by
  the script (polished once, so making them again later is a run, not a
  project), their weight on a phone checked.
- A CHECK that every tool has a clip, so a new tool cannot arrive without
  one.

Until then, a change that adds or changes a control brings its tip and its
hint up to date in the same PR ("words follow what the user does"); only
the sweep waits.

ALL THE TOOLS, NOT ONLY THE ROW (owner: "make sure you look at ALL the
tools because I noticed the tools on flip's ^ menu don't have them"). The
cards (`lib/learncard.js`, its CARDS) cover the Pad's three tools, Flip's
same three on its shelf and the ^ itself ("More tools"), but none of the
seven in Flip's tray: Select, Liquify, Smudge, Blur, Fill, Stamps and
Artwork. Each already has a How it works clip (select, liquify, smudge,
blur, fill, stamp, artmove), and a card names its clip, so a card made now
plays the new clip when the clips are made again: these need not wait for
the sweep. The tools' clips are 4:3, as the drawings Pen, Eraser and Shape
play are, so their cards take the drawings' stage, not the tall phone
frame Photo, music and Post use. The seven sentences are mocked with the
speed pill (the page above); a small PR once the owner has said yes; the
census then walks every control on both editors, not only the tools.

## 6w. Post it on skribls.net (owner's yes, for later: the Post sheet mock)

The owner, of the posted card: "if this sits in a social media site, how do
you get back to the timeline? ... it just kind of dead ends on the Posted
card." The card now says what to do next, Back to skribls.net among it,
when the site has named its home (`home_url`, docs/INTEGRATION.md). What it
cannot do yet is put the drawing on the timeline itself.

**Post it on skribls.net**: a button on the posted card that opens the
site's composer with this drawing already attached, the way the composer's
own Skribl button attaches one (docs/SKRIBLS-NET.md, item 4), so it lands
on the author's timeline with their words. It needs a change on the site's
side: a composer address that takes a posted drawing's id (a drawing the
person just posted, never one a link names for someone else), and Skribl's
card shown only when the site says it has one. Not built; mock it beside
the posted card as it is when the site is ready.

## 6x. A long Flip's first look (Flip next, after the posting mock's 2b B; built after v330)

A Pad post's link page now shows the post's own picture before its data has
come and lays the ink under it in slices (DECISIONS, after v329, "A long
drawing's first look"). A Flip's page still waits for its whole payload.
Timed on a long Flip (60 pages of 2,400 points, a 20 MB payload): its first
page is on screen 0.2 s after its data has come (0.7 to 0.8 s with the CPU 4x
slower), so its paint is not the wait; the payload's size is, and on a
phone's connection 20 MB is seconds of an empty box.

**The picture first, for a Flip**: the card a Flip posts is its first inked
page, which need not be the page its link page rests on before Play. Where
the two are the same page (the server can know: the first inked page's
place, kept beside `pages`), show the card at once the way the Pad's page
does, cropped the same way, and let it go when that page is drawn. Not
built; mock it beside the Pad's first look when it is next. **BUILT after
v330** (the owner's "all yes" to B from the three asks' mock, Nov 4;
DECISIONS: "A long Flip's first look: its own card at once"): its card is
the poster page its link rests on (posterOf), its size and its line come
with the page, and the first paint's slices end where the page at rest is
drawn.

## 6y. Flip opens a long Flip without a freeze (Flip next, after the Pad's; built)

The Pad now opens a long drawing without a freeze (DECISIONS, after v329,
"The Pad opens a long drawing without a freeze"). Flip's editor does not
yet: opening a long Flip through its own file input (60 pages of 2,400
points, 144,000 in all, a 10.6 MB file) holds the page in one task of
0.9 s on a desk and 1.1 s on a phone, 3.8 s and 6.0 s with the CPU 4x
slower. Timed by step on the desk: the page strip (buildStrip, every
page's picture painted at once) is 651 ms of the 739 the load takes;
reading the file is 72 and the page itself 42.

**The strip a few pictures a frame**: the page you are on and the strip's
places laid out at once (the strip the right length, so nothing moves),
then the pictures painted a few a frame, the ones in view first, the rest
behind them; a press on a page not yet painted paints it then. Its rows
measure the longest task against the one call on the same page, as
verify_padopen's do.

**Built** (DECISIONS, after v329, "A last look at efficiency"), with the
draft the opening writes moved into a task of its own. The longest task
went from 1.4 s to 0.33 s on a phone and from 1.2 s to 0.2 s on a desk at
this box's pace (8.5 s and 5.5 s to about 1.35 s with the CPU 4x slower).
What is left is the file's own task: reading it, the page you are on.

~~**Still slow on a long Flip, measured and not built: a page change.**~~
**FIXED after v330** (the owner's "all yes" to the speed fixes, Nov 4;
DECISIONS: "A page change on a long Flip moves the strip's mark"): the
strip's mark moves and no tile is made again, where nothing on it follows
the page you are on; a change on a desk takes 11 to 28 ms (was 34 to 54), on
a phone 15 to 35 (was 39 to 60). Was: buildStrip made every tile again on
each one (its 60 pictures laid from the cache, every page's signature read),
about 33 ms of a 54 ms change on a desk at this box's pace and 250 to 280 ms
with the CPU 4x slower.

## 6z. The polish run's held four, and its finish line (after the audit, Oct 29 to 30)

The owner's auditor's prompt ("Comprehensive Application Code Audit &
Optimization"), merged with the polish plan, ran as four phases: look and
measure, a ranked list of twelve (the owner: "all yes"), build, and the
finish line. Items 1 to 8 are built (DECISIONS, after v329, from "No style
rule searches the whole page" to "A last look at efficiency"). These four
were held, by the owner's yes, until after the finish line; each was
measured at phone pace (Chromium, the CPU 4x slower, 4G, 402 x 874) on main
at 92bc060.

9. ~~**Flip on a desk: fewer buttons at once** (design, mock first; Flip
   only).~~ **BUILT after v330** (the three asks' mock, B, "all yes";
   DECISIONS: "Flip's page tools wait for a second page, then stand in
   groups"): one page shows Draw, Duplicate and Blank; a second page glides
   the other eight in, grouped by what they do (Order · Copy · how it plays ·
   Delete, and New page · Between). A phone's add row waits too (the phone
   mock, "yes build it but show me how it transitions"; DECISIONS: "Flip's
   add row on a phone waits for a second page too"): Duplicate and Blank
   with one page, Tween and Smear growing in with a second. Was: every page
   tool around the canvas at once, equally important (Left, Right, Copy,
   Draw, Loop, Under, Delete, Duplicate, Blank, Tween, Smear), and most did
   nothing while there was one page.
10. ~~**On a tablet, the Pad's canvas uses the width** (design, mock first; the
    Pad, to match Flip).~~ **BUILT after v330, in both editors** (the tablet
    mock's A, "All yes", then "do Flip on the 12.9 too"; DECISIONS: "An iPad
    held upright starts a new drawing square, in both editors"): a touch
    screen held upright starts square whenever the square fits the row, one
    rule in lib/chromefit.js. The Pad on an iPad Air, 562 to 796 px wide;
    Flip on a 12.9-inch Pro, 554 to 985. Was: at 820 px wide the Pad opened a
    tall, narrow canvas about two thirds of the screen's width.
11. ~~**Long replays stay smooth on slower phones** (speed; trace first).~~
    **TRACED AND FIXED after v330** (DECISIONS: "Replays lay back only what
    changed"): the stroke compositor laid the whole canvas back every frame;
    a two-hour drawing at a 3x phone's pace went from 13.9 to 41.3 frames a
    second. What is left per frame is smaller: a layout read and the scrub
    line's own paint (a next pass, if a phone shows it). Was: the two-hour
    stand-in (145,200 points) replays at 15 to 20 frames a second at phone
    pace and the cat at 30; at full speed both hold 60 at 1x, 16x and Fit.
12. ~~**Skribl's ears never hold the page** (speed; the shared drawer).~~
    **FIXED after v330** (the owner's "all yes" to the speed fixes, Nov 4;
    DECISIONS: "Skribl's ears listen in a worker"): the ears listen in a
    worker, and a pick keeps the stretches it hears. At a slower phone's pace
    the beat shows 2.7 to 3.8 s after a two-minute song is added, where it
    took 12.5 to 14.4 s, and the ears hold neither page. What still holds the
    page while a song is added is not the ears: the Pad reading the song into
    its draft (about a third of a second), and Flip keeping a song as 28 MB of
    text, read in, painted and autosaved (up to about a second a time).
    **Flip keeps a file now, as the Pad does** (the owner's yes, Nov 5;
    DECISIONS: "Flip keeps a song as a file, as the Pad does"): at that pace
    the longest hold adding the song went from 3 to 4 s to about 1, and a save
    from 258 to 485 ms to 8. What is left is the Pad's too, the song made into
    text the moment it is added (for the post and the drafts), the next pass
    for both. **Both make it off the page now** (the owner, Nov 5: "do the
    song speed for both editors"; DECISIONS: "A song's text and its bytes,
    made and kept off the page"): the text is made in a worker and the bytes
    written from one, so at that pace adding a two-minute song holds the Pad
    0.56 s in all where it held 0.94, and Flip 0.73 s where it held 1.06.
    What is left is Web Audio's own (the decode's end), the waveform's paint
    and the listening shimmer's frames; and on a reload, reading the bytes
    back out of the store (0.2 s), the next pass if a phone shows it. Was: a
    two-minute stereo song at phone pace, 3.2 s to decode and 3.9 s to a
    pick, the page held four times for more than 200 ms (the longest 0.55 s).

**The finish line (Phase 4), not started:** Skribl inside skribls.net for
real (a Skribl button in the reply box beside GIF, posts made there carrying
the drawing's thumbnail, the player starting as more posts load while you
scroll; 6w is the posting half); then the owner and two or three friends
trying three small tasks on their phones, the only proof that something got
easier; then How it works made again (6v), once the look has settled. Skribl
as a reply (the mock the owner has seen) is next in line after that.

**The rest of the words under 12px, the owner's call.** "The last two" (the
link page's "made with", the Library's "Have a key? Use it") were the last
two on the five pages as they open with nothing posted; both are 12px now.
Opened, with posts, about twenty style rules are still under 12px: the
Library's rows (the line under each title 11px; Copy link, Key, In the
gallery and Share 11.5px; the kind tag and the stats' and now-playing labels
10.5px, in monospace caps); Export (the file name's ending, the option notes,
the progress label, and on Flip the scope and note lines, 11 to 11.5px;
**all 12px after v330**, DECISIONS: "Every word on the Export sheet at
12px");
Report (its details 11.5px, its privacy line 11px; **both 12px after
v330**, DECISIONS: "Every word on Report a problem at 12px"); the ⋯ menu (the version
line 10.5px, the row notes 11px); How it works (the search count 11.5px, **12px after
v330**, DECISIONS: "How it works's search count at 12px"; the numbered
circles 11px); and in the editors the autosave status, the zoom
readout, the pending line, Flip's small + buttons and the music bar's scope
buttons (11px), with the brand tag and the narrow screen's duration badge at
10px. **The editors' half is 12px after v330** (DECISIONS: "The words that
show only in a state, at 12px"): read in their states, the autosave line on
a mouse desk, the zoom readout and the re-add lines went up; Flip's move-bar
scope stays 11px at 359px or less, where 12 would make the bar scroll (320 is
a fallback); the menu's version line, its row note and Flip's add row were
12px already; the numbered circles and the narrow duration badge never show,
and the brand tag is drawn now. **The Library's rows are 12px after v330**
too (DECISIONS: "The Library's rows at 12px"); its stage's words were 13px
already. Not every rule may show; the census that comes with the change says
which do. The idea: every word to 12px, sheet by sheet, mocked first since
it moves six sheets' look, each with a check like the Post sheet's ("nothing
painted in the sheet under 12px").

**Measured, not built, outside the list:** nothing now. (Flip's page change
on a long Flip made the whole strip again: FIXED after v330, DECISIONS "A
page change on a long Flip moves the strip's mark" (6y). The Pad's own
player painted a long drawing three times as it opened, and on a desk laid
it out at 1 x 1, the editor's dock over it: FIXED after v330, DECISIONS "The
Pad's own player opens a long drawing once". Flip's Undo past the three
copies a busy page keeps repainted the page, and its tile again; and each
pen stroke's start on a busy page painted the page: FIXED after v330,
DECISIONS "Flip on a busy page: a floor under Undo, the tile from the layer,
a stroke's start". A file opened on the Pad over a take still recording came
up without its Keep drawing pill: FIXED after v330, DECISIONS "A file opened
over a take ends the take first". The Pad's Undo past its three copies on a
two-hour piece painted the whole drawing again, 6 to 7 s a press at a
phone's pace: FIXED after v330, DECISIONS "Undo on a long drawing: a floor
under the history".)

## 6aa. Help cards inside the drawers (owner, after #691, with a screenshot of the eyedropper and Recolor: "shouldn't these have help cards? What other tools don't have help cards?")

A help card (lib/learncard.js: hold on a phone, rest two seconds on a desk)
opens only from a button its CARDS list names: the bar's tools and Flip's
tray, Undo and Redo, Photo and music, Post, Tune, the menu, Flip's page
buttons, and three tags (Pages, Page time, the slider's Steps). Nothing
inside a drawer has one. Counted Oct 30 on both editors, every drawer open,
at 402 x 874:

- **The draw drawer** (both): Eyedropper, Recolor, the Pen/Background
  switch, eight colours and the custom one, the four tiles (Brush, Size,
  Feel, Eraser) and all inside them (four brushes, the size slider and quick
  sizes, opacity, smoothing, pressure, Flip's Draw-on, the eraser widths),
  and Clear.
- **Shape's picker** (Line, Rect, Oval, Poly), which Shape's own card names.
- **The photo drawer:** Add a photo (and what a photo brings, not counted).
- **The music drawer with a song:** on and off, remove, zoom out and in,
  Snap, the taller box, the loop's Undo and Redo, Play with my drawing, Hear
  the loop, the click, and the four doors (Length, Beat, Restart, Exact) with
  the 26 controls inside them.
- **Tune:** on the Pad 10 (Grid, Stroke layers, Mirror, Pauses, Watching
  speed); on Flip 22 (with the page speed, Motion guides, Smear's weight,
  Onion skin and its depth and tint).
- **Flip only:** the Stamps drawer's size, Artwork's bar (This page, And
  following, Reset, Done), a page's actions, How it works.

Each card shows an example to watch: a How it works drawing (demo) or a
screen clip in both themes (harness/tools/make_help_clips.py).

The calls put to the owner, defaults in brackets: (1) the draw drawer's six
first, Eyedropper, Recolor, Brush, Size, Feel and Eraser, each with an
example, on both editors [yes]; (2) Tune's tools [yes, after 1]; (3) the
music and photo drawers' (Hear the loop, the click, Snap, the four doors, Add
a photo) [yes, after 2]; (4) no card for a single choice inside a tool (a
colour, a quick size, a stepper), its tool's card names it [yes]; (5) the
seal first, then the cards [seal first]. Mock the cards' words before
building, as the tray's seven were.

The words were mocked after the v330 seal (the six on the real card, Pad
and Flip, phone and desk, light and dark), and the owner said "All yes" to
them and to an example in every card, built in two steps. **Built**: the six
cards and their words (DECISIONS, after v330, "The draw drawer's six help
cards"), the Eraser size card with the eraser drawing; then the other five
examples (DECISIONS, after v330, "The draw drawer's five examples"): Recolor
and Brush as drawings that draw themselves, the Eyedropper, Size and Feel as
phone clips, each also in How it works. Call 2's words were mocked the same
way (Tune's rows, a card per row, held on its name or its control): "I say
all yes". **Built**: the ten cards, five rows on the Pad and eight on Flip
(DECISIONS, after v330, "Tune's help cards"), with the two fixes the mock
found (a tall card's clip frame gives up its spare height so the card never
covers its row; ? puts a row's tag on its name, and its banner moves off the
tags). Three play How it works' clips (Motion guides, Smear weight, Onion
skin); the other seven's examples come next, as the draw drawer's did. The
owner then asked for a Settings switch to turn the cards off: **built**, a
row of its own under Tips (DECISIONS, after v330, "A switch for the help
cards"). The seven examples, **built** (DECISIONS, after v330, "Tune's seven
examples"): phone clips of each row changed in Tune and what it changes,
Grid's and Stroke layers' filmed on each editor; Mirror a butterfly drawing
itself; the Pad's Watching speed is Speed's clip; each also in How it works.
Call 3's words were mocked on the real card (Nov 1): Hear the loop, the beat
click, Snap to the beat, the four doors and Add a photo, with one finding (a
hold on a grey button opened nothing on a phone, while a rest on a desk
opened its card). "All yes": **built** (DECISIONS, after v330, "The music and
photo drawers' eight cards"), a grey button's card opening on a hold too.
The eight examples, **built** (DECISIONS, after v330, "The music and photo
drawers' eight examples"): phone clips of each control used on the drawer,
shared by both editors as Add music's is, Add a photo filmed on each; each
also in How it works. The last twelve, Flip's Stamps drawer size, Artwork's
bar (where it sits, which pages move, Reset, Done) and a page's actions (the
page bar's six on a desk, one card on the ⋯ on a phone), mocked on Nov 4:
"All yes", **built** (DECISIONS, after v330, "Flip's last twelve cards").
Every control a card can name now has one. These twelve have no example to
watch yet; none was asked for.

## 6ab. Text that writes itself, in the owner's own hand (owner, Oct 31: "How hard would it be to add text to the pad?", then "Can't we have our own font")

Words added to a drawing, written in with the pen's colour, that the replay
writes out letter by letter the way it draws everything else. The words go
in as stroke points through the step the pen and Shape already use, so the
player, a posted link and every export draw them with code they already
have. Mocked on the real Pad (Oct 31 to Nov 1); the owner's answers:

- **Where:** a fifth kind in Shape's picker, Text, on both editors (a fourth
  tool in the bar pushed Shape into the tray, and four cells ran 5 to 20px
  past a 390 to 360px phone; the picker with Text is 258px and fits from
  360px).
- **Size** S, M or L, in the pen's colour and thickness.
- **Placed while a preview, then ink**: moved before Write it, honest timing
  after (moving recorded ink is why the Pad dropped Select at v219). Undo
  takes the line back whole; the Eraser rubs it like any ink; Mirror leaves
  text alone.
- **Speed**: a slider, 1/4x to 4x, where 1x is the owner's own pace,
  saying how long the words will take ("there should be a control so you
  can choose speed"). To 16x since Nov 6 ("there should be a way to really
  speed up the text"; all yes to A, DECISIONS after v330).
- **The owner's own font**, drawn on a letter sheet (92 boxes, a second try
  at the nine commonest letters), with Print and Script (single-line OFL
  fonts made for plotters) as extra styles.

The order: (1) the letter sheet, **built** (DECISIONS, after v330, "The
letter sheet"): `/skribl-pad?letters=1`, ending in Post your letters;
(2) the owner drew it on their phone and posted it (Oct 31, "My letters"),
and Cal read all 92 back (`harness/tools/letterfont.py`, from the post's
link); the owner will draw it again, slower ("I did it fast to see if it
works").

**Every person's own hand** (owner, Nov 1: "Every user should have their own
font, right? That they can edit?"; "Yes to all" to the five calls, then
"Yes" to the seven of the Your hand mock): each person draws their own
letters, kept on their device; 30 to start (a to z and . , ! ?), the rest
when they like, anything not drawn written in Print; any letter changed
later by tapping it; Save a copy and Open a copy; Start over with Undo; the
owner's own hand offered to everyone as the style **Skribl**, from the set
drawn again. Two pull requests. (3) **Your hand, built** (DECISIONS, after
v330, "Your hand"): the start, the first 30, Ready, the tiles, drawing a
letter again, copies, Start over. (4) **The Text tool, built** (DECISIONS,
after v330, "Text"): the picker's Text on both editors, the typing sheet with
its style row (Yours or + Make yours, Skribl, Print, Script), Size and Speed,
the words placed before they are ink and written in real time, one Undo, the
one door to Your hand (Make yours, Edit your hand; Ready's Write with it
comes back), the owner's set as Skribl until the redrawn one. (5) **Text on
the phone, built** (DECISIONS, after v330, "Text on the phone"): picking Text
opens the sheet; while typing, the sheet sits on the keyboard, just the words
and Write it; the done key puts the keyboard away. (6) **An example for
Text in How it works, built** (DECISIONS, after v330, "Text's example"): a
speech bubble drawn with the pen, "hello!" written in it by the Text tool in
Skribl's lettering, then a heart, on both editors. (7) **The sheet steps
aside, built** (DECISIONS, after v330, "Text's sheet steps aside"): the
owner could not drag words to the bottom of the drawing on the iPhone (the
sheet covered half of it); now a drag or a press sends the sheet down, and it
rests as a bar, the words and Write it, until the words in it are tapped.
(8) **The dials and the recorder, built** (DECISIONS, after v330, "Text's
dials"; the owner, Nov 8: "shouldn't we have control of thickness on text
editor, and font size?" and "Shouldn't the editor shut the recorder off once
it's written the words?", then "all yes"): Size and Thickness are sliders
beside Speed, Thickness for the words alone; and on the Pad a recording that
Write it started stops when the words are done. (9) **Text is a drawer,
built** (DECISIONS, after v330, "Text is a drawer"; the owner, Nov 8:
"Shouldn't text be a drawer? Not a popup?", then yes to A3 compact): one of
the drawers under the tools, on both editors; the words and Write it in one
row, Style, and Size, Thickness and Speed as tiles that open their sliders;
while the words are dragged the drawer steps aside, so they reach the whole
drawing, and comes back when they are let go. It replaces (7)'s bar.
Skribl takes the owner's redrawn letters as they
send them (a saved copy of their hand; c, s, S, 8 and 9 so far).

## 6ac. "flip" for what Flip makes, beyond the music drawer (owner, Nov 1: "Flip it is" for the drawer; for the rest, "let's see")

Flip's music drawer says "flip" for what the music plays under ("Your flip",
"Fit my flip", "Play with my flip", "Loops under the flip"; DECISIONS, after
v330). The rest of Flip still says "animation": Post's "Couldn't post. Your
animation is still here", Save's "a copy of this animation", Export's "Your
animation, with music", Tune's Grid card ("never part of your animation"),
and How it works' other tips. The owner already calls one "a Flip" ("the
Blooby card is a Flip"). The idea: one word across Flip, mocked first on
the real sheets with the census of every place, when the owner wants it.

## 6ad. The PRE-331 code review: fifteen findings and some performance notes (owner, Nov 2: "don't start fixing it, but make some notes")

An outside static review of the v330 archive (the owner's upload,
PRE_331_Repository_Review.md, then a second pass the owner pasted: 7 to
15). Its author read the code, ran one function in memory, and reproduced
11's short PNG; nothing else was reproduced. A finding fixed here says so
and names its DECISIONS entry; the rest have not been checked here yet. Line numbers are v330's. Each fix, when it comes, starts
by showing the finding red (WORKING-AGREEMENTS: calibrate the instrument),
and some may turn out not to apply.

The review's own order: 3, then 2 and the metadata ids, then 4; then 1
and 6; the rest by profiling.

1. ~~**Stroke times that are not numbers get through** (Medium).~~ **FIXED
   after v330** (DECISIONS: "The PRE-331 review: the first four fixes").
   - Where: `skribl/validation.py` `_validate_points`, about lines 747 to 782.
   - What: a point's `t` is range-checked only when it is a number, so
     `"not-a-time"`, `[]`, `{}` and `true` pass. The reviewer ran it in
     memory: those passed, while `1e20` was refused.
   - Why it matters: replays subtract neighbouring times
     (`skribl/static/inlineplayer.js` about line 387,
     `skribl/static/lib/replayline.js` about line 59), so a bad time can
     give `NaN` and a wrong length.
   - Suggested: when `t` is there, require a finite number that is not a
     boolean, then the existing range; add bad-time cases to the API
     checks.
2. ~~**Two drafts made at once can pass the quota** (Medium).~~ **FIXED
   after v330** (the same entry; shown red on PostgreSQL first).
   - Where: `skribl/drafts.py`, about lines 210 to 255.
   - What: the count and byte checks run before the insert, outside the
     row lock (that lock covers updating a draft, not making one). Two
     requests on PostgreSQL could each see 24 of 25 drafts and both
     insert; the bytes quota is the same.
   - Suggested: one lock per owner (a row lock or a PostgreSQL advisory
     lock) around check and insert, and a parallel `POST /api/drafts`
     check at both limits. verify_postgres already runs concurrent posts
     through gunicorn workers, so the draft race can follow its pattern.
3. ~~**The listing can show what a host's visibility policy hides** (High
   when it applies).~~ **FIXED after v330** (DECISIONS: "The PRE-331 review: what a host's policy says, and a read-only database").
   - Where: `skribl/routes.py`, about lines 1018 to 1057 and 1106 to 1116.
   - What: `GET /api/skribls` filters by the visibility columns and an
     optional `feed_filter`, not the host's Python `visibility_policy`. A
     host that installs a policy but no matching feed filter would leak
     titles, captions, authors and public ids (not payloads: those
     endpoints refuse).
   - Already noted: the split is documented in `skribl/models.py` (about
     lines 225 to 245), so it is a trap for integrators rather than a
     live leak. It only bites a host app (docs/INTEGRATION.md), not the
     demo's own policy.
   - Suggested: refuse a policy without a feed filter at start-up, or one
     API that sets both.
4. ~~**Gzip bodies are inflated before the rate limit** (Medium).~~ **FIXED
   after v330** (DECISIONS: "The PRE-331 review: the second five").
   - Where: `skribl/security.py` `before_request`, about lines 361 to 406;
     the create route in `skribl/routes.py`, about lines 660 to 685.
   - What: a client already over its attempts still makes the server
     decompress before the 429. The decompressed-size cap stays a real
     safeguard; the cost is CPU and memory under a flood.
   - Suggested: a cheap admission check before inflating, or a limit at the
     proxy.
5. ~~**The demo login's key is in the URL** (Medium when enabled).~~
   **FIXED after v330** (the owner, Nov 3: "all yes" to a sign-in page;
   DECISIONS: "The demo signs in from a page, and out with a button").
   The live deploy runs without the demo identity (START-HERE, "The live
   demo"), so it was never exposed there and no key needed rotating.
   - Where: `app.py`, about lines 272 to 285, `GET /demo-login?key=…`.
   - What: a query string ends up in history, proxy logs and referrers;
     the long key and constant-time compare don't change that.
   - Suggested: a POST form. First find out whether the demo identity is
     on in the live deploy.
6. ~~**Hot's pages can skip a post** (Medium).~~ **FIXED after v330**
   (the owner, Nov 3: "all yes" to holding the order for one scroll-through;
   DECISIONS: "Hot holds still for one scroll-through; plays stay per
   connection").
   - Where: `skribl/routes.py`, about lines 1079 to 1095 and 1118 to 1136.
   - What: the Hot cursor pages by recent views and id, and views change
     while someone scrolls, so a post that climbs past the cursor between
     pages is never shown in that pass.
   - Suggested: a ranking snapshot per browsing pass, or say Hot refreshes
     and stop promising stable pages.

The second pass (separate from the six above):

7. ~~**Delete and visibility changes are not rate limited** (Medium).~~
   **FIXED after v330** (the same entry).
   - Where: `skribl/routes.py`, about lines 1565 to 1645.
   - What: the DELETE and PATCH routes don't charge the attempts budget
     the way posting and draft writes do, so repeated unauthorized
     requests can load the database unless another layer limits them.
8. ~~**Media caching and a custom visibility policy disagree** (Medium).~~
   **FIXED after v330** (the same entry).
   - Where: `skribl/routes.py`, about lines 949 to 973.
   - What: with a host's visibility policy and public media caching on,
     the cache check can mark an unlisted post's media publicly cacheable;
     the default-policy branch excludes unlisted posts. A host-app trap,
     like 3.
9. **Views count people on one connection as one** (Medium, accuracy).
   **DECIDED: KEPT** (the owner, Nov 3: "all yes" to keeping it; the same
   entry). It cannot be inflated by clearing cookies and stores nothing
   about a person; counting per browser would need a cookie.
   - Where: `skribl/routes.py`, about lines 1189 to 1217.
   - What: a view's identity is the IP-derived rate key, so a school,
     office or home on one connection counts as one viewer per post per
     day. This matters if the number is meant to be people or plays (Hot
     ranks by it, 6).
10. ~~**The draft quota leaves out thumbnails** (Low).~~ **FIXED after
    v330** (the same entry).
    - Where: `skribl/drafts.py`, about lines 210 to 219.
    - What: it measures the JSON payload, not the thumbnail stored beside
      it, which can be up to 200,000 characters a draft.
11. ~~**A broken thumbnail can be saved** (Medium).~~ **FIXED after v330**
    (the same entry).
    - Where: `skribl/drafts.py`, about lines 61 to 72.
    - What: the draft thumbnail check reads only the first decoded bytes.
      The reviewer got a truncated 26-byte PNG-like value accepted.
12. ~~**The service worker trusts any `?v=`** (Low).~~ **FIXED after v330**
    (the same entry).
    - Where: `skribl/templates/skribl/sw.js`, about lines 49 to 51 and 110
      to 129.
    - What: a static file with any version value is kept cache-first,
      while the server makes only real version hashes immutable, so a
      hand-made URL can pin a stale file.
13. ~~**Gzip ignores `q=0`** (Low).~~ **FIXED after v330** (the same entry).
    - Where: `skribl/security.py`, about lines 490 to 493.
    - What: it looks for the word gzip, so `Accept-Encoding: gzip;q=0`
      (gzip refused) still gets gzip.
14. ~~**Demo logout is a GET** (Low).~~ **FIXED after v330** (the same
    entry).
    - Where: `app.py`, about lines 287 to 290, `/demo-logout`.
    - What: with demo sign-in on, another site can log someone out by
      sending them there (logout CSRF, not a takeover). It pairs with 5:
      one form for both.
15. ~~**Reading a post needs a database write** (Medium, availability).~~
    **FIXED after v330** (the same entry).
    - Where: `skribl/routes.py`, about lines 1280 to 1304.
    - What: the view count is written on every read, so a read fails when
      the database is read-only or that write fails. It should still serve
      the post and skip the count.

Performance notes (the review's table):

- ~~**High:** the `ids` string and the cursors are read whole.~~ **FIXED
  after v330** (the same entry). Was: the metadata endpoint splits the
  whole `ids` string before keeping 50 (`skribl/routes.py`, about lines
  1258 to 1264). Bound the raw length first. The same goes for cursors
  before base64 decoding (about lines 90 to 98 and 121 to 131). It also
  reads as an availability risk when the proxy does not cap the URL
  length.
- **Medium:** Hot sums recent view rows on every request (precomputed
  daily counts, when it grows).
- **Medium:** search's `%text%` match scans the table (trigram or FTS5
  indexes, when it grows).
- **Medium:** local and S3 media reads load whole objects into memory
  (`skribl/storage.py`, about lines 327 to 338 and 1034 to 1044); stream
  them.
- **Low:** `build_id()` walks the static and template folders
  (`skribl/__init__.py`, about lines 120 to 156); a build-time fingerprint
  for big deploys.

It also lists what the code already does well: parameterised queries,
authorisation on private posts, media and drafts, signed CSRF for
integrations, server-side validation, CSP and headers, and rate limits.

## 6ae. The empty canvas's first look (owner, Nov 7: "I'm liking your hand and the mark and the snail ideas", then "Film it, all yes")

From the "Empty canvas ideas" mock (seven ideas beside the words alone and B).
B, the one stroke under the words, came down until this is built.

- **BUILT after "Your hand and the snail" was filmed (owner: "Go, all yes";
  DECISIONS: "Your hand writes the empty canvas's words"):** "Draw anything"
  writes itself in the owner's Skribl hand every time the words show (Flip:
  "Draw page 1"), in the words' own grey, in about 2 seconds, and un-writes at
  the first stroke. The snail draws itself once, above the words, on the first
  empty canvas inside a site's post box, where the hello never plays (Flip:
  the ball, once of its own; one shared once spent the ball on the Pad's
  snail until the owner asked where they were). The ball bounces three times
  and on the fourth landing splats into drops that disappear, and its box
  fades (owner: "Maybe on last bounce it splatters into small parts that
  disappear?", then "Yes, build it, all yes"); with Reduce Motion it does not
  come. The mark stays the hello. The smaller line stays as it was.
- **SINCE DEC 30** ("There's got to be a better way to start out than with the canvas covered and cluttered with stuff"; "I like 3. , but
  draw anything fades vaporizes to 1"; DECISIONS, "A paper with nothing on it, built"): the words are there as it opens and go to mist, the
  smaller line is gone, the papers are a fan in the bar and Post waits for something to post. If the mist wears thin, as the writing did in a
  week: once a day.
- **IF WE NEED SOMETHING ELSE:** a little doodle under the words that changes
  each visit (the owner likes the spiral), but "we'd need tons of Skribls to
  keep them fresh": it waits for a big set of recorded doodles.

## 6af. Speed wherever Skribl lives (owner, Nov 8: "eventually skribl will sit inside a social media site not on render, so eventually we need to look at overall efficiency and speed of pad/flip")

The owner timed a first open of the post box at "over 5 seconds" ("It's a long
time"). Their wish: the rest loads while the words write themselves, "so you
don't notice". Render's edge caching would hide it only while Skribl lives on
Render, so the lasting fix belongs to Pad and Flip themselves.

- **WHAT A FIRST OPEN COSTS** (Nov 8, the tree as it was): the Pad loads 115
  script files, 661 KB compressed, plus four stylesheets (162 KB). Flip loads
  108 script files, 719 KB compressed, plus five stylesheets (200 KB). The
  biggest are flip.js (692 KB before compression), app.js (249 KB) and the
  music drawer (lib/musicdrawer.js 116 KB with lib/musictimeline.js 56 KB),
  which loads whether or not it is opened.
- **DONE:** your hand loads on its own and writes from about 0.2 s (DECISIONS:
  "Your hand loads on its own"). The live demo's gunicorn answers 8 requests
  at once instead of one (`gunicorn.conf.py`). The server keeps every file
  it has stripped and compressed; it used to empty them all at 128 files,
  and the Pad and Flip together ask for 146 (DECISIONS: "The server stops
  redoing its work"). Each worker does that work before its first visitor,
  so the first open after a deploy does not wait for it (DECISIONS: "Each
  worker does the file work before its first visitor"). The other editor's
  page and the Home Screen icon no longer download during a first open
  (DECISIONS: "A quieter first open"): Pad 3.20 to 3.05 s, Flip 3.67 to
  3.31 s on the slow phone over HTTP/2.
- **THE SPEED BUDGET, BUILT** (Dec 20, the plan's step 1): `verify_firstopen`
  holds what the Pad, Flip and the post box ask for before they can be drawn
  on, files and compressed bytes, each with about 5% of room. Measured the
  same day (DECISIONS: "M1, measured on three phones"): the Pad had grown to
  133 files and 494 KB before it can be drawn on.
- **THE FIRST PIECE MOVED OUT** (Dec 22, when a whole song's code went past the
  Pad's line): Skribl's ears, lib/musicears.js, come once the page is up. One
  place asks for them and waits (lib/musicdrawer.js listenTo), which is why it
  was the easy one; the next easiest are the same kind, a file one place asks
  for after a tap.
- **MEASURED, NOT BUILT** (Nov 8, the same slow phone over HTTP/2):
  - Drawing first, everything that is not drawing loaded right after the
    editor is up: Pad 3.2 to 2.3 s, Flip 3.6 to 2.9 s. Loading those pieces
    later as they are broke 7 of 10 features (most of them on Flip, whose
    one file wires everything at start-up) and lost a tap on Add a song in
    the second before its code came. Each piece would have to plug itself in
    when it arrives.
  - The safe part of it (music, Text, export, the How it works book, which
    need the least rewiring): Pad 3.2 to 2.8 s, Flip 3.5 to 3.3 s.
  - Brotli instead of gzip for scripts and styles: Pad 3.19 to 3.04 s, Flip
    3.60 to 3.35 s, for a new dependency and a warm-up of 9 s instead of 4 s
    here.
- **THE BASELINE** (Nov 8, the local server, a cold cache, a slow phone: the
  CPU slowed 4x and a 1.6 Mbps network with 150 ms round trips;
  `harness/tools/firstopen.py`, three runs each, medians):

  | first open    | files | downloaded | first paint | ready to draw | phone busy |
  |---------------|-------|------------|-------------|---------------|------------|
  | Pad           | 122   | 508 KB     | 0.8 s       | 4.5 s         | 1.5 s      |
  | Flip          | 116   | 529 KB     | 0.9 s       | 5.4 s         | 1.7 s      |
  | post box Pad  | 121   | 480 KB     | 0.8 s       | 5.1 s         | 1.6 s      |

  About two thirds of it is waiting on the network (the trips and the
  bytes), and a third is the phone working through the scripts. Both have to
  shrink.
- **THE LIVE SITE, the server's part** (Nov 8, from this box, each file's
  wait for its first byte above the quickest): the Pad's files took 8.8 s of
  server work on a first open, and 5.9 s again on a second. After #799 and
  #801 a first open is down to the network's own jitter (1.7 s summed over
  123 files, the same as a repeat), and a big script from a page not opened
  from here that day came back as fast as a small one (66 KB in 0.26 s, a
  16 KB file in 0.25 s, where a cold 66 KB one adds about 0.2 s).
- **THAT TABLE IS HTTP/1.1, AND PHONES GET HTTP/2.** The local server speaks
  HTTP/1.1, where a browser opens six connections and 120 files queue behind
  them. The live site reaches phones over HTTP/2 through Cloudflare, one
  connection for every file at once. Measured both ways (Nov 8, the same slow
  phone, a warmed server; HTTP/2 through hypercorn with TLS), one combined
  file per editor against today's files:

  | ready to draw | HTTP/1.1 today | HTTP/1.1 one file | HTTP/2 today | HTTP/2 one file |
  |---------------|----------------|-------------------|--------------|-----------------|
  | Pad           | 4.4 s          | 2.6 s             | 3.2 s        | 2.5 s           |
  | Flip          | 5.2 s          | 2.9 s             | 3.6 s        | 2.8 s           |

  So over HTTP/2 one file saves about 0.7 s on a slow phone, not 2 s, and
  about a fifth of the bytes (Pad 451 to 373 KB). And it costs something
  the separate files do not: a deploy that changes one script makes a
  returning phone fetch the whole combined file again, where today it
  fetches just that script (every file is cached for a year under its own
  content bust).
- **WHAT "INSTANT" MEANS** (owner, Nov 8: "Do you have a bigger picture plan
  to make it load instantly eventually?"):
  - Every visit after the first is truly instant: under half a second, even
    offline, from the phone's own copy.
  - The very first visit feels instant: the canvas and your hand's words in
    under half a second, and ready to draw by the time the words finish
    (about 2 s).
- **THE PLAN, biggest payoff first** (1 and 2 are the owner's "all yes"; 3 to 5
  change when things appear, so each is measured and shown first):
  1. Measure, and keep a speed budget: a check that fails when a first open
     grows past it.
  2. Fewer files: each editor's ~115 scripts as one or two, on any host.
     Worth about 0.7 s over HTTP/2 (above); weigh it against the whole
     file coming down again after each deploy.
  3. Load what drawing needs first: the canvas, the pen, undo and saving.
     Music, the Text tool, export, Tune and the help cards load quietly right
     after, usually before anyone reaches for them.
  4. Keep a copy on the phone (the Home Screen app's service worker): later
     opens are instant and work offline, and an update downloads in the
     background for next time.
  5. Inside skribls.net, start loading the moment a finger touches the Skribl
     button, and serve the files from the site's own fast network.

## 6ag. Selling a Skribl: numbered editions, prints and rights, as an artists' co-op (owner, Nov 8: "idea for future")

The owner: "make .skribl proprietary and the owner can sell rights, or
prints (numbered editions)... We can monetize skribl down the road. As a coop
for artists." Cal's answer, which the owner said yes to keeping here: it
makes sense, and Skribl has something rare to sell, the performance rather
than the picture: a replay of the artist's own hand, with their timing, which
in a time of AI pictures is also a record that a person drew it.

- **Numbered editions.** An artist releases a drawing as, say, 25; each
  buyer's copy plays the real replay and says "3 of 25" with the artist's
  name; Skribl keeps the record of who holds which number.
- **Prints.** The finished drawing printed, with a code that plays it
  drawing itself; perhaps a print of its stages, a strip of how it came
  together.
- **Rights.** The artist chooses, drawing by drawing: free to share, all
  rights reserved, or licensed at a price they set.

Keep the file open, and make the ownership record the scarce thing. A
secret format cannot stop copying (a replay can be filmed off a screen); a
signed record of who holds edition 3 is what makes a number mean something,
and an artist who can always take their own work with them is what makes a
co-op worth trusting. No blockchain is needed: a plain record on Skribl's
own server.

The co-op fits "powerful, playful, simple, and kind": artists are its
members, a small share runs the place and the rest is theirs. Not started,
and nothing here is built. What it would need first: a lawyer for the co-op
itself, and for payments, sales tax and shipping; a payment service, which
would cost money and so waits for the owner's yes (WORKING-AGREEMENTS,
"Spending"); and the artist's choices above, made in the Post sheet.

Dec 19: the owner's key for a certificate of authenticity, 6bb, is the
next step of this thread (a key that signs a piece, rather than hides it).

## 6ah. One Skribl, two doors: the app and skribls.net (owner, Nov 9: "Is this becoming more of a standalone app, or can it be both, or what should we be doing here?")

The owner: "when I post to skribl, as opposed to adding to post on feed
there is a place to check for public gallery, and add a comment to the post
that show in the gallery. on add to post, there is no place to add a comment
to the skribl and there is nowhere to make it public... we are essentially
building a standalone skribl pad/flip and one that exists in the post
editor for the skribls.net website... whether it will have a gallery
section for just skribls (I think it should) and when we eventually
monetize the skribls with rights and signed editions." Cal's answer, which
the owner said "All yes" to: both, as one Skribl with two front doors.

- **Every skribl is its own artwork, with its own page,** whichever door it
  came in by: the Pad or Flip on their own (the Post sheet), or the Skribl
  button in the skribls.net composer (Add to post). A skribls.net post holds
  a skribl the way it holds a photo.
- **Add to post gets the Post sheet's two settings, kept small:** "Show in
  the Skribls gallery", off unless it is turned on, and an optional gallery
  caption. Today a skribl added to a post takes what the site's view gives
  it: `create_post` makes it unlisted unless the view says public, and the
  example host's view says public for every post and uses the post's words
  as its title (docs/INTEGRATION.md). With the two settings, the payload Add to
  post hands back carries them, and the site's view keeps them instead of
  setting its own (a new item for docs/SKRIBLS-NET.md when it is built).
  The post's words and audience stay the post's. Found while looking: Add
  to post hides the sheet's whole block of fields (editor_compose.js,
  hideDuplicateFields), so "Viewers start at", which the template says
  shows in compose mode too, does not show there either.
- **A Skribls section on skribls.net.** The gallery Skribl already has
  (`/skribl/gallery`: New, Hot, search, Report on every tile), in the site's
  look and under its navigation, showing public skribls from both doors.
  Each one links back to the post it came from, which needs the post's
  address handed to `create_post` by the site's view (new).
- **Editions and rights belong to the skribl, not the post** (6ag). "Signed
  edition 3 of 25" lives on the skribl's page and as a badge in the gallery,
  and a skribl drawn inside a post can become an edition later, like one
  drawn in the app.
- **The app is the studio; skribls.net is the home.** The app keeps its
  Home Screen icon and works on its own; the site is where skribls are seen
  and, later, sold. Signed in, the app posts to the person's skribls.net
  account. Without the site the app still stands alone, as it does today.
- **And Skribl can become its own social site** (the owner, Nov 10: "if
  someday skribl needs to be its own site (say the skribls.net owner doesn't
  want to merge this) it can be"). The same package with a host app of its
  own in place of skribls.net: what that takes beyond today's app is accounts
  of its own (the demo identity stands in), people's pages, a home feed of
  the people someone follows, and comments. None of it is built; nothing
  built may make it harder, which is why the skribls.net stand-in at /host on
  the demo (examples/host_app, Nov 10) is a host beside Skribl, never a part
  of it.

Next, in order, and nothing built until the owner says yes to the mocks:
this note; a mock of Add to post with the two settings beside the Post sheet
as it is, phone and desk, light and dark; and a mock of the Skribls section
on skribls.net, on the site's own markup (docs/SKRIBLS-NET.md's saved copy).

Both mocked; the owner said "All yes" to A for each (Nov 9). **Add to post
is built:** a host that keeps its own feed opens the editor with
`?compose=1&gallery=1`, and the sheet shows "Show in the Skribls gallery",
off, a gallery caption that glides open under it once it is on, and
"Viewers start at" (which shows in compose mode now, with or without the
choice). The payload carries "public" and the caption only with the tick;
the example host keeps them (docs/SKRIBLS-NET.md item 10). Skribl's own
/feed asks nothing: it is the gallery. **The Skribls section is built in
the reference host** (A, `examples/host_app`'s Skribls page; docs/SKRIBLS-NET.md
item 12): every public skribl from both doors, a grid in the host's frame;
the authors' names from the host (`author_resolver`, so Skribl's own gallery
stops saying "Anonymous" for them too); "From a post" linking back to it,
said by the host through `source_resolver` a page at a time, rather than an
address handed to `create_post` as planned above, so Skribl keeps no copy of
an address that could go stale; and on a phone each tile's line trimmed to
its time. Since the owner's B (after v330) that page is Skribl's own Gallery
section in the host's frame instead, its cards the ones /gallery shows, with
"From a post" on each that was posted in one (6ai). Next, on skribls.net
itself: item 12, and where Skribls lives on the site's phone bar (under
Explore, or a tab), the owner's call.

## 6ai. The social site, aimed at on purpose (owner, Nov 10: "This may be the beginning of a social media site that will have millions of users... Let's do this right")

The owner turned §3's "back into a network" into aiming at one, keeping both
doors: Pad and Flip dropped into skribls.net, or Skribl as its own social
site. The layout is docs/SOCIAL-SITE.md: three layers (Skribl owns drawings,
the site owns people, hosts mount Skribl), the full list of what a social
site has against what Skribl has today, the scale rules taken now because
they are cheap now, the phases, and the owner's decisions, all eight answered "all yes" the
same morning. B is built (after v330): Skribl's own Gallery section, one partial any page can
hold (`skribl_gallery_section()` and `skribl_gallery_assets()`, docs/INTEGRATION.md), is the
stand-in's Skribls tab, pixel for pixel the cards /gallery shows. Next: phase 1.

## 6aj. A name of its own, shelved (owner, Nov 11: "if we have to go it alone, we probably can't use skribl since it's already taken")

Skribl sits between skribls.net (someone else's site) and skribbl.io (a big
drawing game spelled with two b's), so a Skribl that stands alone may need a
name of its own. Two were mocked in place, each lettered in the signature's
own pen (one stroke, the dot of the i its only lift; the b, l, i and k the
signature's own): Linewalk (Paul Klee's drawing as "taking a line for a
walk", a drawing as something that happens in time) and Blooby (the face of
the brand). Nothing is chosen. The owner shelved the trademark search ("not
sure about the trademark search quite yet. shelve it for now"). The two
lettered marks are kept in docs/brand/wordmark-linewalk.svg and
docs/brand/wordmark-blooby.svg. SINCE DEC 21 THERE IS A REASON TO TAKE THE
SEARCH OFF THE SHELF: blooby.me, somebody else's (the owner, that afternoon),
is a desktop app called Blooby, a drawn mascot for each of a programmer's
Claude Code sessions, free with more mascots for credits (read off its front
page that day). It does another job, but it has the name, and a character to
go with it. Cal's advice then: have the search made before friends are
invited or the lock comes off, while a change is still cheap; whose name it
is, is a lawyer's to say (docs/LAWYER-NOTE.md, question 8), and a search may
cost money, so it is asked first. Before any name is used: a real trademark
search, then a domain (it costs money, so it is asked first); then Blooby's
card and the first hello redrawn, and the name people see changed in the
few hundred places it is written (the code's own name can stay).

## 6ak. Make's sheet in the pen's icons (owner, Nov 11: "Make's sheet gets mocked next") — BUILT

Your face's doors and the bar's Home and Explore are drawn in our pen
(after v330, the owner's "all yes" on mock C); Make's sheet still has its two
doors, Draw and Flip, on the solid tiles with the old line icons, so the
family drifts until they join it. Mock them in the same pen (faint is what is
already there, solid is your new line) beside Now, light and dark, phone and
desk, before building.

BUILT the same day, on the owner's "all yes" to mock C: Draw and Flip side
by side as equals (the Pad and Flip are siblings, so neither leads), their
icons in the pen (your line across a blank page; onion skin, as Flip shows
it), each drawing itself once as the sheet rises (DECISIONS, "Make's sheet,
side by side and drawn in our pen").

## 6al. blooby.app's own Home Screen icon (owner, Nov 13: "All yes") — BUILT Nov 15 (DECISIONS, "Blooby on the Home Screen")

Waving Blooby on his own, on today's lilac, with no star, 82% of the icon
tall (DECISIONS, "blooby.app's own Home Screen icon, chosen and filed"). The
pictures are filed as they were picked: `docs/brand/blooby-app-icon-1024.png`,
and the sizes a Home Screen asks for, `docs/brand/blooby-app-icon-512.png`,
`docs/brand/blooby-app-icon-192.png` and `docs/brand/blooby-app-icon-180.png`.
blooby.app gets this icon and the name Blooby under it; the demo keeps the
name Skribl and today's icon, Blooby waving on the white star.

TO BUILD IT IN (the owner: the next session):
- `harness/tools/blooby.py` makes it from his strokes, as it makes today's
  icon, so it can be made again: the same lilac (icon_ground) and soft
  shadow (ICON_SHADOW), no star, his unpainted spots white, his height 0.82
  of the side, placed halfway between centring his box and centring his body
  (his raised arm would pull him off the middle). The filed pictures are
  what it must look like.
- The site's pages (`social/templates/social/base.html`) give the Home
  Screen the name Blooby and this icon: its own touch icon and page icon,
  and a manifest of the site's own (Blooby, opening at the site's Home).
  Skribl's pages keep Skribl's manifest and icons. On blooby.app the Pad and
  Flip are Skribl's pages, so they say Skribl to a Home Screen unless a host
  can name it there; Skribl never needs a host, so its default stays its own.
- A check that reads the new icon's pixels, as verify_identity reads
  today's: the lilac at its corners, no star, his ink 0.82 of the side.
- Not tested here: how iOS shows a website's icon on a real iPhone.

BUILT, Nov 15, with the site's Home Screen app (the owner: "Let's do the home
icon so I can get full screen on my iPhone", then "All yes"): `blooby.py
site-icon social/static` draws him and writes `social/static/blooby-icon-512.png`,
`-192.png` and `-180.png`, each within a pixel of the filed picture of its size;
the rule that places him (across, halfway between centring his box and centring
his weight, his ink and all it closes in; up and down, centred by his box) was
read back off the filed pictures. The site's pages, its manifest and its small
Blooby wear it; Skribl's files, manifest and app identity are unchanged.
`verify_socialapp` 3 reads the site's files against the filed pictures.
SINCE DEC 15 the Home Screen's icon is Gw2, Blooby holding up "blooby."
(DECISIONS, "The Home Screen icon is Gw2, built"); this one stays Blooby in
small on the pages, the tab's icon and his face.

## 6am. Blooby, more itself: the look and the ideas (owner, Nov 27: "Record these new ideas. Mock up the sketchbook look")

The owner, Nov 27 morning, after the icon check: "What could we do to make
the blooby home page more exciting?", then "Should blooby be more playful? I
like your ideas, but first let's talk about the look overall. Be creative.
Let's be something no other site is. What are we doing that is unique? What
is trite? What else could we do to be innovative/inventive and become
indispensable?" Cal's answer, recorded as said; the sketchbook look is being
mocked first (DECISIONS.md, "The look, talked about").

**More playful, the way a drawing is:** through the hand and through things
moving, not through cartoon chrome ("Colorful but not cartoonish", Nov 16).
The drawings are alive and personal; the site round them is a tidy, polite
social app. WORKING-AGREEMENTS already names the gap: the drawings say
sketchbook, the chrome says inspected.

**What is ours, to push harder:** a drawing is a performance (every line
keeps its time and pressure: you watch someone's hand, not a picture or a
video); Draw back (answering a drawing on it, theirs then yours); drawn
letters and drawn faces; each person's own lettering ("Your hand", and
Skribl's hand for Text); kindness by design (no algorithm, no "0
followers", quiet mutes, real deletion).

**What is trite, as plumbing:** the post card (face, name, @handle, time,
words, the drawing as an attachment, then reply, repost, heart, ⋯), which is
Twitter's and Bluesky's shape; the Following | Everyone pill, the ☰, red
dots, the bell and the envelope; lilac pastel, white rounded cards, purple
pills and a system font, which is the look of a thousand apps. Keep the
familiar skeleton so it stays easy to use ("It has to work intuitively",
Nov 18); change the surface and the moments.

**The one idea: everything on Blooby is drawn, and everything drawn comes
alive** (the interface, the words, the reactions, not only the posts).

**The look, two directions to mock:**
- A. THE SKETCHBOOK, NOT A DASHBOARD (Cal's pick, mocked first at the
  owner's word): bright paper; the drawings sit on the page like pinned
  sheets rather than inside boxes; rules, underlines and edges are pen lines
  that draw themselves in, quick and once; headings and the empty places in
  a hand; the interface takes the colours of the drawing on the screen,
  Skribl's purple the brand's ink; Blooby a rare companion, not a sticker
  (he draws the empty places, waves in the morning, cheers a first post).
- B. A GALLERY WALL: a darker, museum feel, the drawings lit like artworks.

**Ideas, each to be mocked before it is built:**
1. WATCHING FIRST, the third of the owner's Nov 18 order (after Draw back
   and drawn letters, both built): a drawing in view draws itself once,
   fitted to a few seconds ("drawn in 47 min · watching at 8×"), then rests;
   a tap watches at the author's speed; one plays at a time, sound off until
   asked, still under Reduce Motion.
2. SCRATCH TO WATCH: a finger dragged across any drawing plays its making at
   the finger's speed, like a record; held, it runs on fast.
3. WORDS IN YOUR HAND: captions and letters in each person's own lettering,
   writing themselves as the drawing plays (the real words stay for screen
   readers and search).
4. DRAWN REACTIONS: besides the heart, a tiny mark doodled in a drawing's
   margin, which plays for its author.
5. DRAW LIVE: friends watch you draw as you draw, by your choice, your face
   glowing "drawing now" (the owner's own wish for the Pad: "Watching
   someone's drawing proceed in real time"). Since Dec 22 the owner's own
   idea too, and marked important: 6bg.
6. DRAW ALONG WITH ANYONE: any drawing a lesson, traced at the artist's
   pace (Draw along already does it for the little book's drawings).
   The strongest reason to come back each day: it makes people better at
   drawing.
7. PASS THE PAGE: a Flip where each friend draws the next page.
8. YOUR YEAR IN DRAWINGS: one replay of everything you drew this year.
9. BLOOBY'S DAILY DOODLE (said first, for Home): each morning Blooby starts
   a drawing at the top of Home and leaves it to be finished ("a cat with no
   whiskers yet"); people finish it with Draw back, and the answers play
   underneath.
10. WATCH THE WHOLE CONVERSATION (said first, for Home): a post's
    draw-backs, its hands named ("Ana + Theo + Mira"), played as one little
    film, the original and then each answer drawn on it.

Cal's order, offered: the look first; then 1, 2 and 6.

## 6an. Draw Together: getting to know someone by drawing (owner, Nov 29: "File this as an idea to explore later")

A proposal the owner brought, kept word for word in
`docs/research/draw-together/`. Its idea: some connections begin with a
conversation, and on Blooby they could begin with a drawing. Someone posts a
small, unfinished drawing with an invitation ("Come draw with me — what
belongs in the sky?"), another person adds to it with **Draw back**, and both
watch it come alive. "The drawing is the introduction; no one has to declare
what kind of connection it is."

**What it recommends, in its own order:**
- Start with an invitation, not a matching system.
- First, open drawings in the community that anyone can draw back on (its
  Format 1).
- Later, two people passing one drawing back and forth (Format 2).
- Much later, and only if wanted, opt-in introductions.
- No dating language, hearts or match scores.
- No private stranger chats.
- Existing blocks, reports, hiding and Draw back permissions stay in charge.
- Stage 0 needs no code at all: a few carefully drawn invitation posts, watched to see whether people answer.

**How it meets today's code** (checked Nov 29, since it was written
against an older copy):
- Every field it names is there: `is_drawback`, `drawn_on_id`,
  `drawn_on_owner_id`, `drawback_by` (who may draw back), `drawn_on_hidden_at`
  and `hands_json`.
- Draw-backs on draw-backs already work, so its Format 2 needs no new storage
  (DECISIONS, "A drawing's family, one step at a time").
- One open drawing is already live: Blooby's card, which the first steps ask
  every newcomer to draw back on ("Your hello goes on his card, with
  everyone's"; DECISIONS, "First steps").
- It is close kin to 6am's idea 9, Blooby's daily doodle (a drawing left to
  be finished with Draw back), and idea 10, watching a whole conversation as
  one film.
- It is the same thread as WORKING-AGREEMENTS' "Blooby is where people talk
  in drawings", whose one new verb is Draw back.

Not started, and nothing here is decided. What it would need first: the
owner's choice of where to start (its Stage 0 is ordinary posts), and a mock
of a single invitation at phone and desk size before any code.

## 6ao. The art's impact, known and rewarded (owner, Nov 29: "I want the arts impact and impression to be rewarded by the viewers. Not just drawbacks, but also every facet of this app")

The first question: sitting on Home, does the drawing in front of me have
draw-backs? Knowing, not literally seeing (the owner: "seeing draw-backs
doesn't literally mean seeing them. It means knowing they are there,
however that occurs"); how is open. Today the only sign is the count beside
the pen in the card's row, as small as every other count there ("Yes, I can
look at the drawback count, but it's small"). The owner calls that number
"a high end indicator of the art's emotional impact and impression", and
wants what viewers give a drawing to reward it, here and everywhere else. The owner's words, and what
the number counts today, are in WORKING-AGREEMENTS ("The art's impact is
known, and rewarded by its viewers").

What already carries a drawing's draw-backs, for whoever takes this up: the
pen and its count on every card (DECISIONS, "Draw back, mocked"); the strip
on a post's own page and the page of every draw-back ("See all"); what Her
say leaves out of the count (hidden by the drawing's maker); Activity's
rows; the artist's own answers first in a post's comments; First steps,
which ranks artists by the draw-backs on drawings their row can show.

Not started, and nothing is decided. The owner has ideas for how, and wants
them heard by a session freshly grounded in the four pillars and the
owner's own words: ask for them first, then mock (light and dark, phone and
desk, "now" beside each).

STARTED, Nov 29 evening (DECISIONS.md, "Draw-backs on Home: the answers line
and Moving"): asked, mocked twice, and on Home decided and built: the answers
line under a drawing (its newest answers as tiles of what each person added,
and who drew back) and Moving beside Everyone. Decided for the rest of the
app, each its own step: the Gallery's one slider of four and the pen with
its count by a tile's name; Activity's milestones for the artist; a
person's page, New | Moving, with its owner's setting and a visitor's
switch (mocked first). Flows' answers line waits on the owner's word.
(Built that night: "Flows: the answers line on a slide".)

AND A POST'S OWN PAGE, ON A PHONE (Dec 24; the owner's "All yes" to "Your own
post, after a friend draws back"; DECISIONS.md, "Your own post says a friend
drew back"): Home's line on the screen's foot while the page's own draw-backs
are out of sight, with the drawing fitted whole above it. Still to ask of:
a profile's tiles, Search, and the Studio's released pieces.

## 6ap. Compatibility: a profile from your choices, and who you get on with (owner, Nov 29: "Maybe a ranking system that has a compatibility algorithm?")

The owner, the same evening as 6ao: "Maybe a ranking system that has a
compatibility algorithm? If there were multiple questions and question
categories we could develop a simple algorithm about that person and who
they are compatible with based on their choices (over time a profile is
created). Maybe edited after a certain amount of time."

The questions for the owner, before anything is drawn:
- For what: whom you meet (people to follow, First steps' artists, Draw
  Together's partners, 6an), what you see first (Home, the Gallery, Flows;
  6ao's impact rewarded by its viewers), or both.
- From what: questions in categories answered by choosing, questions
  answered by drawing (closer to talking in drawings), what a person does
  (draws back on, watches to the end, keeps), or a mix.
- Shown how: a reason in words ("you both draw at night") or a number; and
  the profile itself, seen and changed by its person ("edited after a
  certain amount of time": answers that can be redone after a while, or old
  ones that fade).

Cal's notes, nothing decided: kind means no number on a person that reads
as a grade, a profile its own person can see and nobody else, choosing to
take part, and a block or a mute always winning; simple means it starts
small (a few choices in First steps, say) and grows from use. And the
working agreement's question first: how it serves talking in drawings,
since a compatibility quiz is something every social site has.

## 6aq. The draw-back icon, looked at and kept as it is (owner, Nov 29: "File this new drawback icon. Does it work? What does it look like.")

The owner sent an SVG for the draw-back icon: a fountain pen's nib, purple
at its tip and down its slit, drawing a purple line back out of a picture's
rounded frame, the frame cut clear where the nib and the line cross it.
Then: "You should use the nib from skribl and basically put a box around it,
right?" Both were mocked (large, and in the real Home row on a touch phone
at 3x, light and dark, beside today's pen), and the owner: "What we have for
drawback works for now". Today's pen stays; both are filed.

FILED: `docs/brand/drawback-icon.svg`, the owner's, as sent but for its
first line: its `xmlns` said `http://w3.org`, which is not SVG's, so on its
own it was a broken image (inside a page it drew, as HTML takes an `svg` as
SVG whatever that line says). And `docs/brand/drawback-icon-pad-nib.svg`,
Cal's mock of "the nib from skribl" in a box: `lib/penswoosh.js` THE NIB's
own paths placed by a transform, the box at the row's own line (2.1 of 24,
as the heart), its gaps drawn in, in the light theme's colours.

LEARNED, for whenever it comes back:
- ONE MASK FOR MANY COPIES FAILS. The owner's cut-outs were a mask with one
  id, and Home shows one icon per card, so every copy used the first's: with
  the first made invisible every other frame vanished, and with it gone the
  rest lost their cut-outs. Draw the gaps in (the pad-nib file's way), or
  give each copy its own id.
- ITS COLOURS ARE ONE THEME EACH. Its grey is the dark theme's row ink
  (`#B8C0CC` against `#b7bfcc`) and its purple the light theme's brand: on
  the light page the grey read 1.69:1, where the row's other icons read
  6.98:1. The row's ink (`currentColor`) and the brand purple follow the
  theme.
- SIZE, PLACE AND LINE. It said 26px where the row's icons are 20px, sat
  1.7px high in its box, and its frame was 1.2px at 20px where the row's
  lines are 1.75px. By 6q's lesson, its own lines stay as drawn unless the
  owner asks.
- SIX PLACES share the icon (`_icons.html` `drawback`): each card's row
  (20px), the draw-backs list (18px), "Who can draw back" (22px), the
  composer (20px), the Draw back button on a post's page (filled when it is
  ready, every part then in the button's ink), and Activity's badge (15px,
  in violet, where a purple line all but vanishes). Each is looked at first.
- A square with a pen is how iPhone apps say "compose" or "edit"; the line
  leaving the box is what says drawing back.

## 6ar. A friend's list: three ideas worth keeping (owner, Dec 1: "make a note of the good ideas")

The owner asked a friend what Blooby should have, and the friend sent a list
for "a non-destructive, layer-based draw-back system alongside core social,
moderation, and discovery tools". Read against the site as built (Dec 1),
nearly all of it is already there, often further along: a draw-back never
touches the drawing it answers and its own page switches between both, the
original and the answer; draw-backs on draw-backs; who can draw back
(everyone, people you follow, nobody); hiding a draw-back from your own post;
reports, takedowns, blocks and mutes; pressure, undo and redo, pinch zoom and
palm handling; the replay itself; a face drawn in the app; Following,
Everyone, Hot and Moving; Activity with push; PNG, GIF and video exports.
These three are not, and the owner asked for them to be noted:

1. **EVERYONE IN A CHAIN HEARS ABOUT IT.** Activity tells only the person
   whose drawing was answered (`social/activity.py`, `_drawbacks`, by
   `drawn_on_owner_id`), so when someone draws back on a draw-back, the first
   artist and the hands before are not told. A quiet row for them ("Mira drew
   back on the chain you started": its words to mock). To settle first: one
   row per chain or per draw-back; whether it pushes or stays quiet; a busy
   chain; and the chain's own say (a draw-back hidden by its post's maker,
   blocks and mutes either side). Cal's pick of the three: it is the site's
   one new verb, Draw back, reaching everyone in the conversation.
2. **A CREDIT AT THE END OF AN EXPORT.** A closing moment on a GIF or video,
   "drawn on Blooby · @handle", so a drawing shared somewhere else leads back.
   Never a watermark on the drawing: the canvas is the hero, and nothing goes
   on the picture. To settle first: on by default or a choice in Export;
   Pad and Flip both, one module; and whose name it says, since Skribl must
   stand without any one host (the host's own words, or none). Mock first.
   BUILT Dec 18 (I28; DECISIONS.md, "A credit at the end"): on by default
   with Ending, Credit or None, in Export; one module for both editors; the
   host's words through its brand (skribl/brand.py `credit`), none on
   Skribl's own pages.
3. **MAYBE: A PERSON'S PAGE, WHAT THEY STARTED AND WHAT THEY DREW BACK.** A
   way to see how someone talks in drawings, their own drawings apart from
   their answers. Only if it stays calm: their page already has Posts |
   Gallery and New | Moving, and another control is the drift to catch.

SET ASIDE, Cal's read (given to the owner with the list, not their
decision): a shared canvas everyone adds onto (it lets anyone change
someone's drawing; drawing live together is 6an); an algorithmic Explore (Hot
and Moving are orders you can name); "mentioned people only" for draw-backs;
spoiler tags (a drawing reveals itself as it plays); an adult-content setting
(the site is 13 and up; a "sensitive, tap to show" cover only if the rules
ever allow upsetting art, a rules decision first); a watermark across the
drawing.

The list also pointed at someone's side project with drawn replies
(reddit.com/r/SideProject, "Built a live drawing app where replies to posts
..."), not looked at yet. Nothing here is started or decided.

## 6as. Wrap: the artist chooses what shows before Play (owner, Dec 1: "We should allow the artist to wrap their art. Wrapping means choose the art that shows on the page before play is pushed")

The owner's answer to the Flip picture mock (Now, the first drawn page; A,
the end; B, the page with the most drawing;
https://claude.ai/artifact/SynPoZvu5grgJv8fH8FnmP): the artist chooses. What
shows before Play, on every tile, Home's card, the link page and the card a
shared link unfurls with, is the artist's wrap. Exact control, not a rule
that decides for them ("I want to have exact control, not buttons that
decide for me").

WHY NOW: a Flip's picture is its first drawn page (lib/holdtiming.js
posterOf), so a Flip that starts small looks empty at rest: the owner's two
194-page Flips show a tiny blob on a line in the Gallery even once their
picture has loaded.

WHAT IT CAN STAND ON (Dec 1, #1202): each drawing's two pictures are kept in
a row of their own (skribl_post_pictures, skribl/pictures.py), so a wrap can
be changed after posting without touching the drawing: the artist's own
browser draws the chosen moment and sends it, the server keeps it in that
row, and every surface shows it. That is also how the owner's two Flips
would get a better picture without being posted again.

THREE WAYS TO WRAP (the owner, minutes later: "I think you should be able
to be able to pick a frame if it's flip, pick a spot on a drawing, or draw
something new as wrapping paper. I think it's a cool layer that could be a
thing. Wrapping paper."):
- a Flip's page, picked;
- a spot in a drawing's replay, picked (the drawing as it stood then);
- WRAPPING PAPER: something new, drawn for the wrap, a layer of its own over
  the art, which the viewer opens by pressing Play.

TO SETTLE IN THE MOCK, with Cal's first leanings:
1. Wrapping paper as a thing: drawn in the Pad like a face is (a small
   drawing of its own, kept with the post, the art's shape). HOW IT PRESENTS
   AND HOW IT COMES OFF ARE THE ARTIST'S TO PICK (the owner, again minutes
   later: "Artist should pick how wrapping paper presents and comes off"):
   say, resting as a picture or drawing itself as it is shown; and when Play
   is pressed, a peel, a glide, a fold or an unwrap, each kind, never a cut,
   and still under Reduce Motion; then the art plays from its start. The
   mock offers a few of each with one picked for them until they choose,
   exact control as the owner asks, never a button that decides.
   THE GIFT CAN HAVE MUSIC (the owner, then: "the gifts can have music
   too"): the wrapping paper can carry a tune of its own, chosen as a
   drawing's music is (the editors' music drawer: a file, its loop and
   trim). A phone plays no sound before a tap, so the first moment it can
   sound is the press of Play, as the paper comes off; before that, on a
   feed, it is quiet, and the post's mute is respected throughout. Whether
   it hands over to the art's own music or stops: the mock's to show.
2. Where: on the post sheet both editors share (lib/postsheet.js), a Wrap
   row with the chosen picture and a way to move through the pages or the
   replay to pick; and on your own post later (its menu), to wrap it again.
3. Before the artist chooses: the end (the owner's own "a png of the end";
   the finished drawing, which is what a Pad drawing shows today).
4. The link page rests on the wrap before Play, as it rests on the poster
   page today; Play still starts at the beginning.
5. Pad and Flip shared, one module, as the post sheet is. A draw-back's
   wrap: its own, or both hands, as its picture is today.
6. Words follow what the user does: "Wrap" and "wrapping paper" are the
   owner's words; check that a person who has never heard them gets them
   without being told.

Nothing here is built. Mock first, light and dark, phone and desk, Now
beside it.

THE OWNER'S ANSWERS SO FAR (Dec 2, 2026, Mountain Time; the mocks were
made on the real Post sheet, one question at a time):
1. THE WRAP ROW: A, the picker in view under the sheet's picture, "A
   moment | Wrapping paper". A moment: a slider through the replay with a
   step of one line each way (a Flip: its pages in a strip, tap one). The
   picture above is the wrap. Default: the end.
2. WRAPPING PAPER, round two (the owner: "I want to have a choice (and a
   way to save) between premade wrapping paper ... and drawing/designing a
   new wrapping paper so each wrapper could be different. also a way to save
   wrapping papers so you could have a little library of wrappers (like
   background screens except foreground screens) ... also maybe an opacity
   control"): yes to a shelf of New (+, and a paper just drawn), Yours and
   Ready-made; See-through, an exact slider, 0% solid, kept per wrap, not
   per paper; Draw on it (the Pad on the paper, the drawing faint under the
   pen through lib/drawback.js's layer, its corner button hiding it); Save
   to your papers, shown for a paper not yet saved. Drawing on a ready-made
   paper makes a new paper of yours. A paper is stretched to the drawing's
   shape. If the slider should read "Opacity" with 100% solid, a one-word
   change, the owner was told.
3. WHERE PAPERS ARE KEPT: A, with the account, every device; kept on the
   device while signed out and joined to the account at sign-in. Skribl's
   own, never a host's.
4. READY-MADE PAPERS: A, six to start, drawn by Cal through the real Pad,
   each one OK'd by the owner, more over time. All six are on the shelf:
   Confetti, Stars, Plaid, then Blooby stars, Hearts and Kraft with string
   (the owner, Dec 3: "I like your choices"). AND LATER, the owner, the same
   evening: "Maybe some redesigned wrappers later." Cal's reading, until the
   owner says otherwise: new designs for the ready-made papers, drawn through
   the real Pad and mocked on the sheet before any goes on the shelf; ask
   which first.
5. COMES OFF: yes to four, Lift, Slide, Peel, Unwrap, with Peel picked
   until the artist chooses; a "Comes off" pill under See-through, shown
   only with Wrapping paper. Round two at the owner's word ("peel does not
   look like it's peeling, unwrap either"): Peel a page curl (the crease
   moving from a corner, the paper's back with its pattern faint and
   mirrored, a highlight on the fold, a thin crease shadow); Unwrap, "unwrap
   should peel the 4 parts back": four folds meeting at the bow, each peeled
   back from the middle to its edge in turn. The drawing starts as the paper
   comes off, a third of the way in. Reduce Motion: a fade.
6. BEFORE PLAY: yes to both, Still picked first; Draws itself draws the
   paper once when it first comes into view, fitted to about four seconds,
   never a loop, then waits; Reduce Motion shows it finished. A "Before
   Play" pill above "Comes off".
   ONCE OPEN, IT STAYS OPEN (the owner: "once wrapping is gone and
   drawing/flip plays make sure it doesn't restart with wrapping paper
   anymore"): in that view, replay, a loop, a scrub and Watch again play the
   drawing alone; the paper never comes back.
7. NO PLAY ON IT (the owner: "do we have to have a play on it?"; then "7.
   a"): A, the paper is the button, with a small "Open" tag in its corner (a
   bow and the word, crisp, an edge and no shadow); a tap anywhere on the
   paper opens it too. On a card the tag does what Play does today. The
   owner, again on 6: "still", read as Still first.
8. WRAPPED EVERY VISIT: A. The wrap is the cover the artist chose; nothing
   remembers who opened what. Within one view, once open it stays open (6).
9. THE GIFT'S MUSIC: A, hand over. Silent until the Open tap; the gift's
   tune plays as the paper comes off and glides into the drawing's own music;
   with none, it plays to its end and fades. Watch again plays the drawing's
   music only. A post's mute is respected throughout.
10. WHERE THE TUNE IS CHOSEN: A, on the Post sheet. A "Gift music" line under
   Comes off: "Add a tune" opens the editors' own music drawer; chosen, the
   song, its length, Change and a cross. The tune belongs to the wrap, as
   See-through does, so a paper can play different songs on different
   drawings.
11. WRAP IT AGAIN: A, first in your own post's menu, opening the Post sheet
   wrap-only. Every answer, with its words: DECISIONS.md, "Wrap, mocked".

The owner asked, the same morning, when things will be stored on the server
"like a real website": posts, accounts and everything social are, in the
site's database; drafts, Flip's stamps and the settings are still on each
device. Wrap's papers are the first personal library kept with the account.
Drafts with the account are the natural next, and the owner's to say yes to
(database room on the hosting plan to be checked first: Spending).

## 6at. A new drawing told apart from a draw-back, at a glance (owner, Dec 2: "make a note to come back to this")

The owner, in the middle of Wrap: "New drawings/flips should have a way to
tell them apart from drawbacks, like a little badge of sorts on the feed, or
in gallery. does that seem like a good idea. maybe not a badge, but
something - come up with a couple ideas. doesn't have to be now since we are
dealing with wrapping now, but later let's address it."

WHAT IS THERE: a draw-back's card on Home says it under its maker's name
("Drew back on Ana's", social/templates/social/_post.html); the Gallery's
tiles say nothing, so a new drawing and an answer look the same there.

CAL'S FIRST IDEAS, to mock when the owner comes back to it:
1. THE TWO HANDS, DRAWN: a draw-back's picture carries the one it answers,
   small, tucked in a corner like a photo behind a photo. It says "this
   answers that" without a word. Cal's early favourite.
2. A SMALL MARK: Draw back's own pen-and-arrow in the picture's corner,
   on draw-backs only; a new drawing carries nothing.
3. A CHOICE RATHER THAN A MARK: a quiet "New | Draw-backs" pill over the
   Gallery's tiles.

Weigh each against "never busy" and the owner's Nov 29 words on a drawing's
impact being known (WORKING-AGREEMENTS, "The art's impact is known"); look
at Home, a person's page, the Gallery and Flows, empty and full.

MOCKED, Dec 6 (the owner: "I think we should mock some looks"): four looks
on the real site, the Gallery and Home, phone and desk, light and dark, now
beside each (https://claude.ai/artifact/LSf8gZe2Rj5GgeAGPe9gcW): A, the
drawing it answers lying under it, its edge showing (idea 1 made quiet); B,
the two faces on the tile's line, as Home's cards pair them; C, a "Drew
back" tag on the picture (idea 2); D, the play chip naming both hands
("Cyd + Ana · 42 sec"), as Home's chip already does. Home already tells a
draw-back three ways, so B and D leave it as it is. Cal's pick, D. Waiting
on the owner's pick (DECISIONS.md, "A new drawing told apart from a
draw-back, mocked").

BUILT, Dec 6 (the owner: "I like D"): every Gallery tile of a draw-back
names its hands before its time, the words Home's play button says
(DECISIONS.md, "Both names in the Gallery's chip"). OPEN: on a phone's tile
two common first names fit beside the time less than half the time (38%
beside "42 sec"), and those tiles show the time alone, as before; mocked
the same morning (https://claude.ai/artifact/Nf2z1sFiT6cCvKTgj6HJoB), the
names keeping the first line with the time under them (Cal's pick) or cut
short, waiting on the owner. Then, the same day, F (nothing on any drawing)
and its variations to L3: BUILT, Dec 6 (the owner: "I like L3, and make
sure everything is centered vertically on its line"): nothing on any
drawing, the time and plays on every tile's own line under the name, a
draw-back's on a lilac foot with the pen's wave for its edge and the db
mark (DECISIONS.md, "The Gallery's tiles: nothing on the drawing").

## 6au. One photo blur, three softnesses (found building Wrap, Dec 4; for the owner) — BUILT Dec 10 (A: the drawing's own pixels, the slider to 40; DECISIONS.md, "Photo blur in the drawing's own pixels")

FOUND, NOT FIXED: the same blur number shows three different softnesses.
The Pad blurs a photo in the screen's pixels, so on a phone, where the
drawing shows at about half its own size, it looks twice as soft as on a
desk. The posted picture blurs it in its own pixels, which on a 2x screen
are half the drawing's, so it keeps half the softness the number says. The
exports blur in theirs, each at its own size (editor_export.js). Measured
at blur 6 on a 402-wide phone, the edge of a photo's square rises over 4.4%
of the drawing's width in the Pad, 2.0% in a paper drawing itself and 1.1%
in the posted picture (DECISIONS.md, "Wrap, step 3, second part").

WHAT IS RIGHT ALREADY: lib/drawback.js and lib/paperdraws.js blur in the
drawing's own units, the one measure that is the same on every screen.

FOR THE OWNER: the agreements' "Tools should feel like real tools" says a
tool does what its number says. Which softness the number means is the
owner's to choose, from a mock: the Pad, the posted picture and an export
side by side, phone and desk, light and dark, now beside each option.

## 6av. Wrapping, not only a present (owner, Dec 5: "Wrapping does not necessarily imply Christmas present... Are any of these worth considering? Maybe? Maybe later?")

The owner, Dec 5, about 8:15 AM, after the Gallery's bow mocks: "You have
treated wrapping paper like it's Christmas presents. Wrapping does not
necessarily imply Christmas present. Think about these ideas and what do you
think? Are any of these worth considering? Maybe? Maybe later?" Their list:
- Wrapper styles: kraft and twine with a tag; frosted glass or vellum; foil
  and blind box; newspaper or blueprint.
- Ways to unwrap: scratch-off foil; a peel-back corner; a tear strip or
  zipper; a wax seal to tap.
- Teasers: one shape for every wrapped drawing; misleading shipping labels;
  "blind date" notes listing mood, palette and tools.

WHAT CAME OF IT THAT DAY: "Gift music" became "Opening music" (#1220), and
a Peel wrap's tile in the Gallery turns its corner back (#1222, the owner's
"D is nice if it's peel"), the resting half of the peel-back corner. No bow,
and no "gift" in the words on the screen.

CAL'S VIEW, which the owner has not answered beyond the question:
1. WORTH DOING: the peel-back corner's other half, a finger pulling the
   corner (a tap still opens: BUILT Dec 18 as W5, "Peel the wrapping with a
   finger"); blueprint and newspaper among the ready-made
   papers, drawn in the Pad like the first six (kraft with string is one
   already); the blind date made honest, one quiet line on the paper from
   what only Skribl knows ("drawn in 47 min · 3 colours"), the artist
   choosing whether it shows (BUILT Dec 19 as W7: a wrapped card's Open tag
   says what Play would say, the time; no switch and no colours, the
   owner's picks).
2. MAYBE LATER: a wax seal, for drawn letters (an envelope is where a seal
   belongs), flat and crisp; a tear strip, a fifth way the paper comes off;
   a tag with a clue (the Post sheet is long already, and Draw on it lets an
   artist write one by hand).
3. NOT FOR US: frosted glass (a blur, against "crisp, not blurry", and the
   phone would have to be sent the art to blur it, so anyone could peek;
   See-through is the crisp one); foil and blind boxes (shine reads cheap,
   and collecting packs does not help people talk in drawings); scratch-off
   (what is scratched away shows the finished picture, which spoils the
   replay); misleading labels (not quite kind); one shape for every wrapped
   drawing (the Gallery's tiles are one shape already, and a card on Home
   that changed shape as it opened would jump).

Each, when the owner picks it up: mocked first, light and dark, phone and
desk, now beside it, and weighed against the four pillars.

## 6aw. The flourish under words, a real mark (owner, Dec 11: "Make a note") — BUILT Dec 23 (the tongue, the owner's "A")

The owner, Dec 11, of the flourish under the welcome's "draw themselves" (a
screenshot of the front door in dark): "Remember that we need to make this
look like a real mark. It looks fake and cheesy. We need it to look
authentic. Make a note." And then: "The flourish is just too perfect."

Too perfect is the diagnosis, and it is Blooby's lesson again
(WORKING-AGREEMENTS, "Blooby is the face of the brand, and he is
hand-drawn": "you made him perfect and changed the vibe completely"). What
makes a hand's mark real is what a tool smooths away; keep it.

WHAT IT IS: the owner's flourish (Nov 29, "all yes for the lines under
words"; DECISIONS.md, "The owner's flourish under words"), read once off the
owner's own picture by harness/tools/make_flourish.py into
social/templates/social/_flourish.html: one centre line of even width,
clipped to an outline whose two ends lift, drawn on in 0.3s. The same mark in
two sizes: `hand` under "draw themselves" on the front door, `tab` under a
profile's chosen tab.

WHY IT MAY READ FAKE (Cal's reading, to check with the owner, not a
verdict): between its two ends nothing changes the way a pen's line does.
Its width is the same all along, where a hand presses into a turn and
lightens on a fast run; its curves are a vector's, too even; the little
zigzag at its end too regular; and it draws at one speed, where a hand slows
into the hairpin and flicks the tail. The Pad's own bar for a good replay is
the measure (WORKING-AGREEMENTS, "What good looks like in a replay":
pressure that changes along each stroke, natural speed, ends tapered by
pressure, a little wobble, never jitter).

A DIRECTION, NOT DECIDED: the mark drawn by a real hand in the Pad, the
owner's own if they like (as "Draw anything" is in the owner's own letters,
a recording the page draws: lib/handwords.js), kept with its pressure and
its timing, so it is a real stroke and draws itself as it was drawn; the
profile tab's size its own drawing, or the same one scaled. Mocked first,
beside now, on a phone and a desk, light and dark, before anything changes,
and weighed against "crisp, not blurry" (a real pen's edge, not a soft glow)
and "never busy".

Not started.

MOCKED, THEN ON HOLD (Dec 12). The mock (https://claude.ai/artifact/8pjBP4tGfe25uB7X2EBvH2)
drew the owner's flourish through the real Pad: A, a pen pressed (thick and thin with the hand);
B, a finger's even line; C, the owner's own hand, drawn once in the Pad and kept as recorded (Cal's
pick, with A standing in). Then the owner, Dec 12: "Hold on the flourish and doodle" (Blooby's
daily doodle, mocked Dec 11, https://claude.ai/artifact/6yqbcCZiTALYmPStrJb26L, holds too).
Nothing is built from either until the owner says.

THE OWNER SAID, Dec 23 (each kept on one line, as typed). About 6:15 PM, with a picture of the flourish under "draw themselves":

"Change the flourish.  It exists several places.  It looks fake/inauthentic"

About 6:50 PM, with three pictures from a search (a sheet of mirrored ornaments, leaves, hearts and moons; thin calligraphic curls; and brush-pen underline swashes):

"Here's some ideas and third screen shot is underlines.  Thinking about the possibilities and locations used and blooby/skribl, what would look real, authentic, and fun/real"

A few minutes later:

"I like it kinda looking like a tongue"

CAL'S READ OF THE THREE PICTURES, said to the owner: the ornaments are printed, every one mirrored and perfect, the
opposite of a hand; the curls are a pointed-pen hand that is not ours and turns to hair at a tab's size; the brush
swashes are the family, thick where a hand leans and thin where it flicks. And what makes one real is not its shape
but that it was drawn.

WHY THE DEC 12 MOCK'S A AND B DID NOT ANSWER IT (Cal's read, looking again): both drew the same traced path, so
both were the same too-perfect shape in another line.

MOCKED Dec 23 (https://claude.ai/artifact/9cJwkUwAvv8itrzdj1TMgr): each mark drawn once through the real Pad with a
pen's input (harness/tools/artdraw.py: a hand's speed, pressure that leans and lifts), shown as the Pad's own ink
under the real words, phone and desk, light and dark, and under a profile's tab. A, THE TONGUE: thin where it
starts, a full round tip. B, the lick: the tongue with its tip curling up (Cal's pick). C, the curl: a swash
ending in a spiral. Under a tab a short plain tongue with any of them, since it is drawn on every tap. The owner:
"A". And, of their own profile's four tabs: "It shows up elsewhere too" (the second of its two places, in the
mock; there are no others).

BUILT Dec 23 (DECISIONS.md, "The flourish is the tongue"): the two strokes kept as the Pad recorded them
(harness/tools/flourish_pad.json), turned into the mark by harness/tools/make_flourish.py, its shape the Pad's own
ink, drawing itself at the pen's own pace. STILL OPEN, the owner's whenever: a stroke of their own hand in its
place (the tool takes one), and B's curled tip or the blush dot as a touch.

## 6ax. Watercolor, the steps after the first (owner, Dec 16: "All yes" to the mock, built in steps, the Pad first)

The mock (https://claude.ai/artifact/6v9M9Y1P3KNUfaU2HWsjKN) built
watercolor in steps. Step 1 is built (DECISIONS.md, "Watercolor, step 1"):
the Pad paints, undoes, saves and posts it, and the link page and the
feed's player play it. Step 2 is built (DECISIONS.md, "Watercolor, step 2"):
Flip paints, each page its own sheet, and every player and every file
(both editors' GIF, both videos and the PNG) paints the water. The drop that
says the paint is still moving, and Let it dry, are built (DECISIONS.md,
"The canvas is alive"). The eyedropper and its lens read the paint, and a
painted line recoloured takes the new colour as its paint, built Dec 17
(DECISIONS.md, "The eyedropper reads paint, three Pencil fixes and a
painted line's new colour"). Next:

- LET IT DRY'S TIME-LAPSE IN A REPLAY. BUILT Dec 19 (DECISIONS.md, "Let it
  dry in every replay"; the owner's "All yes" to its mock): every replay
  keeps up to a second of the pause after a Let it dry, whatever the pause
  rule, and the paper dries in it; Done's stays quick.
- A RECOLOURED PAINTED LINE IN THE PAD'S REPLAY plays in its new paint
  from its start. An ink line plays in the colour it was drawn in and
  changes at the recolour's moment (lib/recolorplay.js); a painted one
  would need its water worked out again at that moment, mid-replay. Whether
  it should is the owner's call (Flip has no such moments: a page plays as
  it is).
- IF A PAINTED FLIP'S WAIT IS LONG: every page's dried picture is worked out
  before the pages turn (`SkriblWatercolor.warm`), about 160ms a painted
  page on Cal's box. A post could carry its pages' pictures (a format
  change, the owner's call) if the wait shows on a phone.
- STEP 3, THE FAST REPLAYS AND AN EXAMPLE. 8x and 16x keeping up: BUILT
  Dec 21 for the Pad's Play, the link page and the feed's player
  (DECISIONS.md, "Watercolor at 16x, built"; the owner's "Yes to cal's
  picks" to the mock's B): a long wet painting's water is more work than a
  16x replay is long, so a helper thread works the paint out from the
  moment the drawing is open, and the brush waits for its paint. A painted
  Flip's pages, worked out ahead before it plays, are made on the helper
  too (Dec 21, "Watercolor at 16x, Flip's half"). A FLIP PAGE THAT DRAWS
  ITSELF has its paint right behind its brush and waits for nothing: BUILT
  Dec 21 (DECISIONS.md, "A painted page that draws itself keeps up"), so
  there was no pick to mock.
  And A WATERCOLOR EXAMPLE to watch in the drawer, drawn through the real
  Pad to the replay's bar: BUILT Dec 22, the bird (DECISIONS.md, "A
  watercolor to watch"; the owner's "All yes to your picks").
- WITH STEP 3, A LONG PAINTING KEPT PACKED. BUILT Dec 21 (DECISIONS.md, "A long
  painting is saved packed"): a line of paint is packed with the rest, so a
  painting is kept in the browser's storage as a long drawing is.

What is not marked BUILT here has not been started.

## 6ay. The owner's picks, in one order of work (owner, Dec 17: "ALL yes on the 14 above ideas too", then twenty-six from the ideas on file)

Two pages of picks: the outside developer's review
(docs/research/blooby-developer-review-and-29-ideas/;
https://claude.ai/artifact/AJBbKKFxFR6WbGUQCgXSUX) and every other idea on
file (https://claude.ai/artifact/DB2UZSjSVcRk6aXiexdHNz). Why each is the
size it is, what combines and what changes an earlier yes are in
DECISIONS.md, "The outside review, picked", "The GIF library joins I20" and
"The ideas on file, picked". One order for all of it: smallest first (Cal's
sizing) up to 17, then, from Dec 20, by what matters (the owner's "What
order should we do things?", below); the owner reorders at will. A fix
merges on green; everything else is mocked first (light and dark, a phone
and a desk, now beside it) and built only on the owner's OK of its mock.
The next is the first item marked neither BUILT nor SHELVED. WHAT IS LEFT OF IT, and of every other section here, in one list on
Dec 29: DECISIONS.md, "Handoff, Dec 29, evening", THE SHELF, WHOLE.

Fixes
1. B04 Everyone in your people lists. BUILT Dec 17 (DECISIONS.md,
   "Everyone in your people lists").
2. M2 The eyedropper and its lens read paint, not the paper under it.
   BUILT Dec 17 (DECISIONS.md, "The eyedropper reads paint, three Pencil
   fixes and a painted line's new colour"), as are 3 and 4.
3. M3 Three small Pencil fixes (a draw-back's resting picture, Flip's
   mirrored line, stroke layers off). BUILT Dec 17.
4. W2 Recolouring a painted line: the new colour becomes the paint. BUILT
   Dec 17.

Small
5. B08 One link on your page. BUILT Dec 17 (DECISIONS.md, "One link on
   your page"; the owner's "All yes" to its mock).
6. B06 Choose who can comment. BUILT Dec 18 (DECISIONS.md, "Who can
   comment"; the owner's "Yes to all" to its mock).
7. I28 A credit at the end of an export (6ar, its second idea). BUILT Dec
   18 (DECISIONS.md, "A credit at the end"; the owner's "Yes to all" to its
   mock).
8. B13 Search finds words-only posts. BUILT Dec 18 (DECISIONS.md, "Search
   finds posts of words"; the owner's "Yes to all" to its mock).
9. W9 Letters on a desk, side by side. BUILT Dec 18 (DECISIONS.md,
   "Letters side by side on a desk"; the owner's "Yes" to all three picks
   of the Nov 26 board shown again on today's site).
10. W8 Draw back from the full screen. BUILT Dec 18 (DECISIONS.md, "Draw
    back from the full screen"; the owner's "All yes" to its mock).
11. W5 Peel the wrapping with a finger (6av). BUILT Dec 18 (DECISIONS.md,
    "Peel the wrapping with a finger"; the owner's "All yes" to its mock).
12. W7 "Drawn in 47 min" on the wrapping (6av). BUILT Dec 19 (DECISIONS.md,
    "Drawn in 47 min on the wrapping"; the owner's "Yes" to its mock).
13. M4 The Studio's next bits: Flip's sittings, "N of 100 drafts". BUILT
    Dec 19 (DECISIONS.md, "The Studio's next bits"; the owner's "Yes" to its
    mock).
14. N5 Blooby's other poses, the oops and the sleep (6l). BUILT Dec 19
    (DECISIONS.md, "Blooby's oops, sleep and question mark"; the owner's "All
    yes" to its mock).
15. W1 Let it dry in every replay (6ax). BUILT Dec 19 (DECISIONS.md, "Let
    it dry in every replay"; the owner's "All yes" to its mock).
16. N4 Your own replay settings: speed, sound, playing by themselves. BUILT
    Dec 19 (DECISIONS.md, "Watching, your own replay settings"; the owner's
    "All yes, build it" to its mock).

Shelved
17. I20 with the owner's GIF library, one sticker tray: Flip's stamps come
    to the Pad and follow you, and the animations you made go into comments
    and posts without being drawn again, played by Skribl as drawn. SHELVED
    Dec 20, mocked Dec 19 (the owner's "Yes, shelve the sticker tray";
    DECISIONS.md, "The sticker tray, mocked and shelved"): it comes back
    whole, the Pad's half mocked again first, with stamps inside Shape's
    picker and a stamp that keeps its own drawing time.

THE ORDER FROM DEC 20, BY WHAT MATTERS. The owner, Dec 20 morning: "What
order should we do things?"; to Cal's four steps, "Let's get started"
(DECISIONS.md, "The order, by what matters, and Running Blooby"). The
numbers go on from 17; the names in front (M1, B07) are the picks' own,
which the code and the suites cite.

THE THREE DAYS COME FIRST (the owner, Dec 22 night, of the brief Cal and the
auditor's answers were put together into: "you can use your prompt").
Before the next pick from this order, the session after Dec 22 does
docs/THREE-DAYS.md: nothing new, what is here made to feel finished, around
one small story. It builds no item below. It moves three along: 18b
(drawing first, with the first open's budget held in Blooby's own dress),
21 (what the first friends are told, and a device check of ten minutes), and
the owner's questions on 47 and 48, which stay the owner's.

SINCE DEC 24 A DAY'S WORK IS WEIGHED AGAINST THE OWNER'S SEVEN WORDS
(WORKING-AGREEMENTS.md, "What a day's work is weighed against": efficiency,
speed, ui/ux, security, edge cases, performance, error handling; does it
work, is it beautiful). An outside developer's audit came on top that noon
(6bi): twelve of its fourteen ways to lose a drawing were mended that day.
Where the three days and the seven words stand is the newest Handoff's.

1. Ready for friends, then invite them (the biggest gap is not a feature:
   the owner is Blooby's only member).
18. M1 A faster first open (6af, the owner's "all yes" of Nov 8): every
    newcomer waits through it; one or two files where there are about 125.
    Measured first: nothing on the screen is meant to change. The speed
    budget BUILT Dec 20 (verify_firstopen); the rest, drawing first, moved
    to Later as its own project, How it works first (the owner's yes to A,
    Dec 20; DECISIONS.md, "M1, measured on three phones").
19. Running Blooby, the admins' one page (the owner, Dec 20: "should there
    be an admin dashboard for the sysops?"; W11's "Running Blooby", brought
    forward): what needs you (open reports, asks for a way back in), health
    (the version live, the tables up to date, how quickly pages answer), room
    (what the database holds), totals only (nothing that watches one person),
    and the switches in words (the lock, Two hands). Admins only, a 404 to
    anybody else, from Settings. BUILT Dec 20 (DECISIONS.md, "Running Blooby,
    built"; the owner's "All yes, build Running Blooby" to its mock).
    AND THE PHONE'S OWN STOPWATCH BESIDE THE SERVER'S, Dec 23 (the three
    days' brief; DECISIONS.md, "The phone's own stopwatch"): tap to
    painted, by page, totals only. The Pad and Flip opened over a page are
    in it since Dec 24 (the page that is left counts them, to the editor's
    own ready); on their own page they wait for a seam.
20. N7 Your signed-in devices. BUILT Dec 20 (DECISIONS.md, "Your signed-in
    devices, built"; the owner's "Yes to all" to its mock): Settings'
    Signing out lists each, one signed out from another.
21. X2 Real people first: three to five friends with the owner's invites,
    once 18 to 20 are in and the owner's device check is done (Y2, below).
    No code: Cal helps choose who, and what to watch for. What they do
    reorders the rest.

2. Pad first: watching a drawing come alive.
22. X3 Watercolor, step 3: 8x and 16x keeping up, an example to watch, a
    long painting kept packed (6ax). KEEPING UP BUILT Dec 21 (DECISIONS.md,
    "Watercolor at 16x, built"; the owner's "Yes to cal's picks" to
    https://claude.ai/artifact/FWCpbqLkBRTpsM4bEsGmGu): a helper thread
    works the paint out from when the drawing opens, and the brush waits
    for its paint, in the Pad's Play, the link page and the feed's player;
    a painted Flip's pages made on the helper too ("Watercolor at 16x,
    Flip's half"). A long painting kept packed, BUILT Dec 21
    ("A long painting is saved packed"). A Flip page that draws itself keeps
    up with its brush, BUILT Dec 21 ("A painted page that draws itself keeps
    up"). The example to watch, BUILT Dec 22 ("A watercolor to watch"; the
    owner's "All yes to your picks" to
    https://claude.ai/artifact/4D8LZAN3tJPkBrw7BpzaGR): the bird. Of the
    jellyfish: "I like the jellyfish too so maybe you can use that somewhere
    too." So 22 is all in. The jellyfish has its place, BUILT Dec 22 ("The
    jellyfish"; the owner, of
    https://claude.ai/artifact/Y4XwJNK1qfv8vas3WaxnqY: "Yes on jelly"): it is
    Follow the music's example, painting itself to a waltz of its own.
43. How fast your profile picture draws, the artist's pick (the owner, Dec
    21: "Also add choose how fast your profile pic draws"; 6be). MOCKED the
    same evening (https://claude.ai/artifact/PuQh9kLVQLcEDv39QCemkM); the
    owner: "Real time could be a long time.  A few choices, but longest should
    be 4 or 5 seconds right?", then, to 2, 3 or 5 seconds and everybody
    starting at 3, "Your picks!". BUILT Dec 21 (DECISIONS.md, "How fast your
    profile picture draws, built").
23. N3 A moving glimpse when a drawing's link is shared.
24. X5 Draw along with anyone (6am, idea 6).
41. Save to Photos (the owner, Dec 20: "Where is it exporting the .png
    to?", then "yes, put save to photos on the list. Mock that"): on a phone
    or tablet, Export's picture, video or GIF goes to the phone's own sheet
    (Save Image, Save Video), a computer keeps the download; the Pad and Flip
    alike (one Export sheet). MOCKED Dec 20
    (https://claude.ai/artifact/67Sef8XkugN6ETvWinF8uc); the owner's "All
    yes" to its two answers (the ready step for every format; phones and
    tablets only). BUILT Dec 20 (DECISIONS.md, "Save to Photos, built").
42. Loop as the artist's pick (the owner, Dec 20: "I forgot to turn loop on
    and edit doesn't let me. Should it?"): a Pad drawing's Plays once or On
    a loop, chosen in the Post sheet and in Edit post, the viewer still able
    to change it, as the speed is; Flip's loop is its animation already.
    Cal's yes; the owner's "All yes" to mocking it. MOCKED Dec 20
    (https://claude.ai/artifact/HDW1eV3PmrrypcubFz5Dvn: a Plays switch, Once
    or On a loop, under "Viewers start at" in the Post sheet the Pad and Flip
    share, and so in Edit post's "Save your changes"). BUILT Dec 20
    (DECISIONS.md, "Loop as your pick, built"; the owner's "All yes" to its
    three questions: the switch, Flip too, and loops everywhere it plays in
    place). Once is still where every drawing starts.
44. FOLLOW THE MUSIC, the first part of 6bf (the owner, Dec 21: "The drawing
    fitting the sample is key"; Dec 22: "Music yes to your picks."). BUILT
    Dec 22 (DECISIONS.md, "Follow the music").
45. WATERCOLOR BRINGS ITS PAPER (the owner, Dec 22: "went to draw and couldn't
    see anything, noticed it was set on watercolor with dark color?", then
    "Yes" to A). BUILT Dec 22, on the Pad and Flip (DECISIONS.md, "Watercolor
    brings its paper"): a new or a blank canvas is Paper while it is the brush.
46. A WHOLE SONG, and YOUR VIDEO, the rest of 6bf (the owner, Dec 22: "All
    yes" to the first's four picks, "all yes" to the second's). BUILT Dec 22,
    on the Pad and Flip (DECISIONS.md, "A whole song", "Tap a line on your
    drawing", "A short drawing draws itself again", "The video" and "The
    video, Flip's").
47. DRAW TO IT: the song plays while you draw, and the Pad remembers where in
    it each line fell. The owner, Dec 22: "Also for later, I like this idea,
    but we need to refine it". So Cal's five questions first, one at a time
    (6bf has them), then a mock with sound.
48. DRAW LIVE: an artist draws, and people watch as it happens (the owner,
    Dec 22: "artists draw live and users can watch live.  Maybe that's what
    bloobtoob will be?  Important feature!"; 6bg). Cal's seven questions
    first, one at a time, and what a line held open to each watcher would
    cost, said before anything is mocked. The owner's to place in the order.

3. Artists first: the Studio, and a drawing's words.
40. Back to your Studio (the owner, Dec 20, of their Kind Kitten: "Move it
    back as a draft"): your own posted drawing a draft again, from its ⋯.
    BUILT Dec 20 (DECISIONS.md, "Back to your Studio, built"; the owner's
    "Yes" to the mock's A).
25. A DRAWING AND ITS WORDS ON ONE CANVAS, a toggle between them (the owner,
    Dec 26: 6az, whole there), and with it:
    B07 Describe a drawing, mocked with 6az, the .bloob: both are words
    that go with a drawing (a short description read aloud; the drawing's
    own story or lyrics), so they are designed as one, never two boxes
    doing almost the same job.
    DRAWN Dec 30, three places on the Post sheet to write it, to be heard as
    well as seen (https://claude.ai/artifact/Y5fkahjTts8mckHvCZpW1u;
    DECISIONS.md, "Describe a drawing"). BUILT Dec 30 (the owner's "Yes" to
    A; DECISIONS.md, "Describe a drawing, built"). On file, not offered yet:
    the words told a line at a time as the pen gets there, and a button that
    reads them back to their maker.
26. B14 with I21, your numbers, behind one switch in Settings, "Numbers and
    alerts in the Studio", off to start (the owner's switch, Cal's A).
27. B12 Download everything.
28. B15 An ordered series on your page, then I26 the portfolio, B08's link
    in it.

4. Talking in drawings.
29. B11 Be the first to draw back.
30. X1 Flip letters (decided Nov 26: "a Flip letter next, on the list").
31. B16 Typed words in a letter (shown after the letter has played).
32. X4 Two hands, finished, so its switch can go on with nothing lost: a
    two-hands draw-back drawn back on (the Two Hands mock's seventh answer:
    solid up to five hands deep, past five the nearest five with a link up
    the chain), its plays of Both counted, a quote of it showing both
    (DECISIONS.md, "Draw back, two hands", NOT YET; "Two hands stays off
    until it is finished"). Then Cal brings the switch up again.
33. I02 As the conversation played as one film (6am, idea 10), not the
    tree; it stands on 32.

Later, when it's calm
18b. Drawing first (M1's rest, the owner's yes to A, Dec 20): what drawing
    needs loads first, and music, export, posting, How it works, the Text
    tool, watercolor, recolor, the eyedropper and the photo extras right
    after, each plugging itself in as it arrives (a tap in the first second
    waits for it). Piece by piece, How it works first (its drawer is
    two-fifths of the Pad's page), each piece measured by verify_firstopen.
    The slow phone: the Pad 4.3 to 1.9 s. IN BLOOBY'S OWN DRESS THE PAD IS
    OVER ITS LINE ALREADY (Dec 22, an outside review's find, tried here three
    times): 520,411 to 520,417 B against 520,000 where SKRIBL_SOCIAL_HOME_HOSTS
    is set, which is how blooby.app serves it (1,234 B more of page, and
    posttarget.js and handoff.js), while main's check reads 517,037 B on the
    default dress. So the first piece also moves the budget to that dress.
    THE FIRST PIECE, BUILT Dec 23: How it works' own scripts (the search, the
    examples, Ask, the little book, Draw along; five files, about 15 KB over
    the wire) come once the page is up, and the budget is counted in Blooby's
    dress: the Pad 506,127 B against 520,000 (it stood at 520,823), Flip
    531,883, the post box 503,761. First ink on a slow phone, read off the
    screen (harness/tools/firstink.py), main and this in turns: Home to Draw 5.26
    to 5.17 s, the Studio to Draw 5.18 to 5.07 s, Flip 6.34 to 5.78 s; a tenth
    on the Pad is inside the rig's own spread. NEXT, in order of what
    they weigh: How it works' markup (about 27 KB of the page: it needs the
    service worker to keep it for a phone with no signal, so it is rehearsed
    and read cold), the card on a button (lib/learncard.js, 12 KB: a button
    can be held from the first moment, so its settings row has to be right
    before it arrives), then music, export, posting, Text, watercolor,
    recolor, the eyedropper and the photo extras. TEXT'S FIRST PIECE, BUILT
    Dec 26 in passing: what its drawer needs once it is open is
    lib/textlook.js, and comes after the page (how: DECISIONS.md, "Handoff,
    Dec 26 afternoon"). HOW IT WORKS' PAGES, BUILT Dec 26 (DECISIONS.md,
    "How it works' pages come once you can draw"): 28 KB off every open of the
    Pad and 34 off Flip's, first or not, since the page itself is asked for
    each time. The Pad stands at 490,645 B of 520,000, the
    post box at 500,915 of 530,000 and Flip at 506,033 of 560,000. WHAT EACH OF
    THE REST WEIGHS on the Pad, Dec 26, as it is sent: music 49 KB, posting 45,
    watercolor 18, Text 17, recolor 13, the card on a button 12, export 11, the
    photo 8, the eyedropper 6. AND THE PAD'S FILES COME WHILE THE
    SPLASH PLAYS (Dec 26, the owner's idea; DECISIONS.md, by that name), so in
    the app what is left here is felt only where the splash was cut short, in
    a tab, and in Flip, whose own files wait still: the same could bring them. THE OWNER, Dec 24, shown
    an outside audit's measure of the editors' files sent as about eight
    (6bi, its speed notes; our own "eight files" of Dec 20), and asked
    whether to stay: "Yes, stay on drawing first".
    THE PEN FIRST OF ALL, BUILT Dec 31 (`_skribl_early_pen.html`; DECISIONS.md,
    "The pen is there as soon as the paper is"): a line can be drawn from the
    moment the paper shows, whatever is still on its way, so what is left here is
    how soon the TOOLS are there, and no longer how soon anybody can draw. It
    cost the page 1.5 KB, paid for by the input log (3.9 KB, one file), which
    everybody's first open had been asking for and nobody's uses.
    AND THE BAR WITH IT, BUILT the same evening (DECISIONS.md, "The bar is
    whole from the first frame"): the pen's picture in its button and Flip's
    first three tools are in the page, and a button pressed before its files have
    come answers once it can. So what is left here is only how long that is: the
    files themselves, in the order above.
    SEEN BESIDE IT, and left: on a computer with an ordinary screen (under half
    again as fine) the letters in the Pad's bar are smoothed in color for the
    first second and in gray after, as the drawing's surface gets a layer of its
    own. Flip's are gray from the start. Nothing moves; whether anybody can see
    it is for the owner's own screen to say.
    AN EVERYDAY OPEN IS ANOTHER THING, MEASURED Dec 31 (`harness/tools/
    startcost.py`; the files already on the phone, the processor slowed 4x): the
    Pad's paper at 0.7 s and everything ready at 1.8, Flip's at 0.5 and 2.1. There
    music, posting and the rest cost next to nothing to have: what costs is the page
    being laid out again and again by a few small files that read it just after
    something was written: `lib/labels.js` 114 ms on the Pad, `lib/nametab.js` 77,
    `lib/segslider.js` 58 (109 in Flip), `editor_music.js` 56, beside app.js's own
    140 and flip.js's 622. SO THERE ARE TWO LISTS, and this one comes first, since it
    is every open of every day: those four, and where flip.js's own half second
    goes. WHO ASKS (`harness/tools/relaid.py`, the same evening): as it opens the
    Pad's page is laid out again 63 times, 213 ms in all at that speed, and Flip's
    138 times, 533 ms. In Flip the dearest are paperpick.js `place`, wetsign.js
    `fold`, musictimeline.js `base` (seven times, for a drawer that is shut) and
    segslider.js `words` and `place` (thirty-odd times, one pill after another); on
    the Pad grain.js `lay` and labels.js `plan`. The mend is labels.js's own of Dec
    29: read all of them, then write; or ask nothing for what is not showing yet. The order above, by what they weigh, is for the first open after an
    update.
    THE FIRST OF THAT LIST, BUILT Jan 1 (DECISIONS.md, "An editor laid out fewer times as it opens"): the
    Pad ready in 1.17 s for 1.33 and Flip in 1.49 for 1.67, the processor slowed 4x, the two trees asked in
    turns. The four files are done, and what stood behind them: two numbers written on the whole page, and
    today's date. LEFT, each small by itself: flip.js's own start (its canvases, its strip of pages, its
    stage measured three times), the pen's ink button (recolor.js groundOf, twice), and the page itself,
    which takes 0.11 s to read.
    A BLANK CANVAS WENT WITH EVERY DRAWING (found Jan 1, BUILT that evening;
    DECISIONS.md, "A drawing begun on blank paper carries no picture of it"):
    131,000 characters of nothing in every drawing made on a phone, made while the
    first line waited. It is kept only where something is on it now. LEFT, and
    small: the drawings from before still carry theirs, and whoever watches one
    unpacks a picture of blank paper, 18 MB of a phone's memory. The server could
    leave it out as it hands a drawing over (the same paper's blank is the same
    string every time, so a few it has looked at once would know nearly all), and
    what is kept would stay as it is.
    THE FIRST LOOK AT A POST, WHICH IS WHAT A SHARED LINK OPENS (found Jan 2; nothing
    built): its page paints nothing until every file before one of its own has come and
    run, since `postfit.js` measures the drawing's room before the first paint
    (`blocking="render"`, on purpose: a drawing is never seen at two sizes) and has to
    wait its turn behind them all. Measured on this box, a processor slowed 4x, three
    opens each, as it is and with that one word taken out: a weak line (200 KB a second,
    300 ms there and back), nothing kept yet, 2.9 to 3.0 s and 1.2; a good one (1.2 MB,
    60 ms) 1.0 to 1.1 and 0.6 to 0.8; a good one with the files kept, 0.5 to 0.6 and 0.4
    to 0.5. THE MEND, as the Pad's pen has it (`_skribl_early_pen.html`): the few lines
    that measure, in the page itself, right after the drawing; so it shows as soon as it
    is here and still never at two sizes. First on this list, for it is the first thing
    anybody new to Blooby ever sees.
34. X6 Blooby peeking from the empty places. GROWN INTO SIX MOMENTS, Dec 30,
    each the owner's Yes on "Where Blooby turns up"
    (https://claude.ai/artifact/U3qffSjvhAxGS4xF6KYBGE; DECISIONS.md, by that
    name and "Blooby leaps as a drawing goes up"), and the end of Home beside
    them. BUILT Dec 30: he leaps as a drawing goes up, a big one for the very
    first (`social/static/leap.js`), and he stands at the end of Home and waves
    (`him.js`). LEFT, one at a time, each filmed (`harness/tools/clockfilm.py`)
    and shown before it goes in:
      a. AN EMPTY PLACE (no letters yet, nothing in Activity, a new Studio): he
         looks over the button, comes up and waits, tapping it; near him with a finger, and
         he ducks. BUILT Dec 30 (docs/SOCIAL-SITE.md, section 171), and over his
         own line where there is no button.
      b. THE FIRST DRAW-BACK on you: he comes up holding theirs, still, and
         blinks with happy eyes (two, then a long one). BUILT Dec 30
         (docs/SOCIAL-SITE.md, section 172).
      c. OUT OF THE STUDIO: he pulls a cloth off a piece as it is released, in
         the leap's place that once. BUILT Dec 30 (docs/SOCIAL-SITE.md,
         section 173).
      d. A BLANK CANVAS: his eyes over the foot of the paper, looking up at it,
         gone the moment a pen comes down. BUILT Dec 30 AND NOT GOING IN: "He
         should be sparse, but well placed at unique moments". It is whole on
         `cal/blooby-blank`; the paper has nothing on it instead.
    MADE RARE Dec 31 ("Yes, make him rare that way"): the leap at a first, or
    the first in a month; the end of Home once a week at most.
    How he peeks, ducks, lifts and pulls is on the pages themselves, and in
    harness/lab/about on `cal/lab-iphone-engine`. What he never has, and that a
    new pose begins from one he has been drawn in: WORKING-AGREEMENTS.
35. N6 Little touches from the first brief: undo you can feel, a colour
    picker that blooms, export progress drawn as a sketch filling in. THE
    FIRST BUILT Dec 31 (`lib/takeback.js`): a line taken back runs back the
    way it came, and a finger kept on Undo goes on. THE SECOND the same day
    (`lib/flower.js`): the rainbow opens into a flower of inks. The papers'
    own rainbow, over an empty canvas, opens it too, the same day: so every
    rainbow there is does one thing.
36. I10 Animated profile pictures. Three ways made and shown Dec 31: it
    blinks, it is a Flip of yours, its lines breathe. BLINKS IS BUILT ("Yes",
    Dec 31): your eyes drawn once more, closed, over the open ones
    (SOCIAL-SITE section 174). Not built, and not asked for since: a Flip of
    yours as your face (Flip has no face mode; twelve pages were drawn for it),
    and lines that breathe.
37. W4 Several loops in one Flip (6k).
38. W3 Two layers, rough and clean (section 4, its second idea; 6d).
39. S3 Smudge that carries ink (6f).
And 17, the sticker tray, shelved; and 6bb, the key for a certificate of
authenticity, after a lawyer (6ag).

Anytime, the owner's pick: 6ba, what BloobToob shows beside the Gallery's
eye (A to D).

On file, not ordered (Dec 21: "not sure we need to pursue either idea
immediately"): 6bc, becoming (the Studio as a place of becoming, "Draw from
here", "What stayed with you?", and Cal's answer on keeping how a work was
found, its first step a mock of a work's tries and "This is it").
BUILT Dec 21: 6bd, Blooby at the top of blooby.app and BloobToob at
/bloobtoob. What it left for the owner to pick, whenever: blooby.app/feed and
/host/, two developer demos that show once the lock is off; the Gallery's
address, /explore; and keeping a drawing that is being made in the Pad over a
page (Make's Draw) when that page goes.

The owner's own steps, at any time: X4 Two hands' switch on Render, once
item 32 is built (gone over Dec 17; the owner: "I'm afraid I'll forget to
finish if we flip it"); forwarding bloobtoob.com to
https://blooby.app/bloobtoob, where the name was bought (6bd). Y5, GitHub's
About line and website, is DONE (found set by the owner, Dec 21). Before
21: Y2, the device check (docs/DEVICE-CHECKLIST.md, about 25 minutes on
the iPhone and the Windows machine), and P1, backups in a second place
(the hosting plan, held Dec 6: money, so only ever on the owner's yes).
W15, the unused mock, is deleted (the owner's confirm, Dec 17).

LATER, on file: the review's twenty-seven and the ideas page's twenty-nine,
listed in the DECISIONS.md entries above.

## 6az. A drawing's words: a .bloob beside the .skribl (owner, Dec 19: "Put this in the studio ideas")

The owner, Dec 19, mid-afternoon, in the same message as the "All yes" to
BloobToob in the top bar (kept on one line, as typed, so it can be quoted
from this line whole):

"Put this in the studio ideas:  connect a document to the art.  Maybe a narrative or lyrics or anything .. also maybe a wysiwyg editor for that file.  Maybe that's too much at first, but the idea is that part of the art is the accompanying text document (or rich doc, maybe media).  So .skribl and .bloob go together.  .skribl is art and .bloob is language?  I know they are both art no matter the medium, but I can't really explain the differences and the similarities but they go together.  They don't have to, but right now .skribl has to exist before .bloob.  Eventually maybe .bloobs would be first with .skribl not necessary, but for now bloob goes with skribl not other way around.  Does this make sense."

CAL'S READING, until the owner says otherwise:
- A drawing can have words that are part of the art: its story, its
  lyrics, notes, anything. Plain words first; richer later, perhaps
  (headings, emphasis, a picture, a sound).
- The words are a file of their own, a .bloob, beside the drawing's
  .skribl: the .skribl the drawing as it was performed, the .bloob its
  language. Both are art; they go together, and neither has to.
- The order, for now: a drawing never needs words, and words always
  belong to a drawing (a .bloob is some .skribl's). One day a .bloob might
  come first, or stand alone; not yet.
- It is a Studio thing: written beside the drawing while it is a work in
  progress, seen by nobody, released with it.
- An editor that shows the words as they will look while you type them
  (WYSIWYG, "what you see is what you get", as a word processor does)
  maybe, later: "Maybe that's too much at first".

WHAT THERE IS TO BUILD ON (checked Dec 19):
- The .skribl file: the Pad's and Flip's Save as a file write the drawing
  as JSON under that name (skribl/static/editor_draft.js).
- A drawing's own words today: a title of 80 characters and a caption of
  300 (skribl/core.py); a post's words beside it, on the site; words
  drawn into the drawing itself (6ab, Text that writes itself).
- The Studio's drafts keep a drawing with its title and its picture
  (skribl/drafts.py): the place a draft's words would live beside it.

FOR THE MOCK, NONE DECIDED:
1. What a .bloob holds at first: plain words; words with a little shape
   (a heading, bold, a list); or pictures and sound too.
2. Where a viewer meets it: under the drawing, beside it on a desk, a line
   that opens it, or, for lyrics, in time with the replay, each line
   arriving as the drawing reaches it. That last is the one only a replay
   could do (section 1: the recording is the rare thing): the drawing
   stays the performance, and the words keep its time.
3. Whether the words can change after the drawing is released.
4. Whether .bloob is the file's name.

THE OWNER, Dec 26, about 3:35 PM: ONE CANVAS, AND A TOGGLE BETWEEN THEM (kept as typed):

"Add the idea about:  the text (.bloob) that might accompany a .skribl should have a toggle on the art (and maybe it should be in pad/flip editors too) and the text.  Right?  So they partner on the canvas skribl or bloob, toggle?  Does that seem like a good idea?  If so we'll need a text editor similar to skribl pad/flip but only for the text art part"

CAL'S ANSWER, THE SAME AFTERNOON: yes, and it settles question 2 above (where a viewer meets the words) better than any of
the four places listed there. THE PAPER HAS A BACK. The drawing is on one side and its words on the other, the same paper, the
same shape, the same place on the screen, as the back of a photograph is; nothing is added under a post or beside it. And the
words get a whole canvas, made as the drawing was, not a box to type in.

CAL'S READING, until the owner says otherwise:
- ON THE ART: the toggle is there only where a drawing has words. One with none looks as it does today.
- THE DRAWING IS THE SIDE YOU MEET FIRST, for now ("right now .skribl has to exist before .bloob"), and turning it over keeps
  its place in the replay.
- THE WORDS WRITE THEMSELVES TOO when their side is watched: they are a performance, as the drawing is.
- IN THE EDITORS, the Pad and Flip alike: the paper has worn its mode's name on a tab since Dec 23. A second tab beside it
  turns the paper over. No new button in a bar.
- WHAT MAKES THE TWO DIFFERENT, and why the Text tool is not already this: words written into a drawing become ink, part of
  its performance. A .bloob's stay WORDS: they can be changed, copied, searched, and read aloud to somebody who cannot see
  the drawing, which is item 25's other half (B07, describe a drawing). The owner's own line for it, Dec 19: ".skribl is art
  and .bloob is language".

THE EDITOR IT NEEDS IS SMALLER THAN IT SOUNDS (checked Dec 26). Text already has the five styles, your own hand and Blooby's
letters among them, the size, the thickness, the outline and its colour, the speed, and words that write themselves in time
(`lib/textwrite.js` `makePlan`, `lib/textlook.js`); the paper, Undo, the replay and the Studio's drafts are the editors'. WHAT IS
MISSING: words that stay words after they are written; more than one piece of them on a page, each moved and changed again;
long ones that wrap, with a side to line up on; and a file of their own. It loads after the page, as Text's look does: the
Pad's first open has under 1 KB of room.

FOR THE MOCK, beside the four questions above:
5. The toggle itself, on the art: A, a small two-part pill in its corner (the owner's words for it); B, the paper's corner
   turned up where there is something on the back, a tap turns it over. Watched beside a tap to pause and the play bar, which
   are already there.
6. What it says: "Skribl | Bloob", the owner's, or "Drawing | Words", which nobody has to be told.
7. A title, a caption AND a .bloob are three places for words. Which does what is said on the screen by where each is, or one
   of them goes.
8. Lyrics: a third way to watch, the words over the drawing, each line as the drawing reaches it. Later, if at all.
DOES IT HELP SOMEBODY BECOME MORE FULLY THEMSELVES? Yes: how they made it on one side, what it meant to them on the other.

ITS PLACE: after speed, with item 25 of 6ay, which it now leads. Mocked before anything is built.

MOCKED Dec 27, on a phone and a desk, light and dark (DECISIONS.md, "A drawing and its words, mocked"; the page:
https://claude.ai/artifact/NXjN8YedAKKBXTsxGsBCBe). THE OWNER PICKED THE TABS, 5:23 AM: "I like the tabs, but make them good"; made
good the same morning, with a true half turn; and, asked for other ways between the two, five to try (ink, folder, shuffle, slide, turn;
folder from the site they sent, Mosby's Files; Cal's pick is ink). THEN, about 6:30 AM: "I like your ideas and bloob/skribl tabs, but I'm not sure
which transition is best". So the tabs say SKRIBL AND BLOOB (Pad and Bloob, Flip and Bloob, in the editors), and a sixth way was made
that is right in the Pad as well as on a post, GLIDE, now Cal's pick: the paper's own tab slides to the word you press and the drawing
moves aside with it. THE OWNER, about 6:52 AM: "Yes to all": the glide, the names, and
Cal's four other answers. THE REST OF THE PLACES ARE DRAWN on the same page (Home, the Gallery's small lilac tab, typing with the keyboard up,
the Post sheet's "Goes with it" or "Just for me", Flip, a desk). YES TO ALL OF IT, about 7:30 AM, except the Gallery's small tab ("it
looks cheap on the gallery page"): small pictures stay exactly as they are. TO BE BUILT NEXT, in
a new session: "We don't need to wait until Tuesday".

HOW IT WOULD BE BUILT (Cal's order, until the owner says otherwise), a pull request a step, nothing seen by anybody else before the third:
1. THE BLOOB IN THE PAD: the tabs, the glide, words typed on the paper that wrap and line up, kept as words with the drawing on this device, in
   the Studio's drafts and in the .skribl file. It loads after the page, as Text's look does: the first open has under 1 KB of room.
   BUILT AND IN, Dec 27, the owner's "Yes to all" on its pictures (#1572; DECISIONS.md, "The Bloob in the Pad"): `lib/bloobside.js`, `editor_bloob.js`, `_skribl_sides.html`, the words in `editor_draft.js`.
2. THE SAME IN FLIP, one for the whole flip, from the one module.
   BUILT, Dec 27 (DECISIONS.md, "The Bloob in Flip"): `flip_bloob.js`, the words in `flip.js` (THE BLOOB), its pages gliding with the drawing (`lib/bloobside.js` `along`). Apple's
   iPhone was asked before the owner, and how it looks was theirs to say: "Yes" (5:59 PM). IN, Dec 28 (#1577).
3. POSTING IT: kept with the post, the Post sheet's choice, changed after ("edited"), taken down and reported with its post, in a person's own
   download, and gone with their account. "Just for me" is never sent to anybody else, not hidden on their page.
   a. ONE KEEPER OF THE WORDS for both editors: BUILT, Dec 27 (`_skribl_bloob_keep.html`; DECISIONS.md, "One keeper of the words"). In the page itself, so they are there whenever the page is.
   b. THE SERVER'S PART: BUILT, Dec 27 (`skribl/bloobs.py`; DECISIONS.md, "A post keeps its drawing's words").
   c. THE EDITORS' PART: BUILT, Dec 27 (DECISIONS.md, "Posting a Bloob"): the second tab in Make's Pad and Flip, the sheet's "Goes with it" or "Just for me", its words read over there, changed after, posted again. IN, Dec 28 (#1582).
      (A person's own download, two lines up, is not built for anything yet: `docs/SOCIAL-SITE.md` has it. When it is, a post's words go in it, `skribl.read_bloob`.)
4. WATCHING IT: a post, Home, BloobToob, the link page and a post somebody's own page holds, on the play bar, copied and read aloud.
   BUILT, Dec 27 (DECISIONS.md, "Reading a Bloob"): `lib/twosides.js`, `lib/linksides.js`, `lib/bloobwatch.js`. IN, Dec 28 (#1582), the owner's "All yes" (1:07 AM).
5. SEARCH finding what a Bloob says. (No mark on a small picture, in the Gallery or anywhere: the owner's word.)
   BUILT, Dec 28 (DECISIONS.md, "Finding a Bloob"): Skribl's `search_bloobs` and `bloob_line`, Search's Bloobs, a row that opens the post on those words. The owner, to its pictures: "I like the search".

HOW THE TWO SIDES ARE SHOWN IS OPEN AGAIN (the owner, Dec 28, about 3:48 AM: "I'm not sure the tabs are the best looking way to show pad/bloob."): three museum ways are mocked, and at 6:06 AM they were "still not decided on the pad/bloob toggle": a lamp that lights the paper from behind (Cal's),
a silk scroll, and a small picture that trades places with the first line (DECISIONS.md, "Skribl and Bloob, without tabs"). It comes before anything else of the Bloob that anybody sees.

THE EDITOR FOR THE WORDS IS ITS OWN THING (the owner, Dec 27, 5:44 PM, while the handoff before step 3 was being written; kept on one line, as typed):
"Make sure that the editor needs to be its own thing so it can be powerful eventually as its own art form.  Maybe merge into .bloob eventually?  Does this make sense?"
Told: yes, and it is Dec 19 again (".skribl is art and .bloob is language? ... Eventually maybe .bloobs would be first with .skribl not necessary", above). CAL'S READING, until the owner says otherwise,
and what it asks of whoever builds step 3 and after:
- WRITING IS AN ART FORM BESIDE DRAWING, not a drawing's caption. Its editor is one module (`lib/bloob.js` the typing, `lib/bloobside.js` what stands round it) that knows nothing of the Pad or
  Flip but what they hand it, and it stays so: nothing about words goes into `app.js`, `flip.js` or a drawing's own payload beyond keeping the words and handing them on.
- ITS DOCUMENT IS ITS OWN: `{ v, at, text, look }`, versioned, sound without a drawing. It rides in a `.skribl` file and a draft as `bloob` today. "MERGE INTO .bloob": in time the words are a `.bloob` of
  their own, a file, a piece in the Studio and a post with no drawing behind it if somebody wants; and a `.skribl` with words on its back goes on opening for ever. Ask the owner which they mean, one
  file for both or a file for each, when it is next, with a picture. Not before.
- SO NOTHING BUILT NOW ASSUMES A DRAWING IS THERE: a post holds a drawing, a Bloob, or both; the server has one place that knows what a Bloob is (its own module, as `skribl/wrapping.py` is a wrap's), and
  the watching of one is a part a page can have with no player beside it.
- ROOM TO GROW, none of it asked for yet: a look for one word or one line, its own paper, its own music, the writing's own pace and pauses as it was written, a page of its own in Make beside Pad and Flip.

POSTING IT, READ OFF THE CODE (Dec 27, evening; for whoever builds step 3, and none of it decided by the owner but what is above):
- (THE SERVER'S SIDE OF THIS IS BUILT: b, above. What a post keeps is as Cal's pick here says, measured again: a poem 7 to 31 KB, a song of 1,550 letters 27 to 60, and painted from it the words are the editor's
  own to the edge of a line, in every style.)
- WHAT A POST KEEPS IS NOT THE STROKES WRITTEN OUT, as was planned below. Measured: a letter is 60 to 90 points once it is ink, so a poem of 100 letters is 6,000 to 9,000 points (0.4 MB), a song of 1,550 is
  87,000 to 137,000 (5 to 8 MB), and a full paper of 5,000 is 280,000 to 440,000 (16 to 27 MB). A whole post may hold 200,000 (`skribl/validation.py` MAX_TOTAL_POINTS). CAL'S PICK, NOT BUILT: the text, the
  look, where each line broke, and THE LETTERS IT USED, once each, as their lettering or the person's own hand has them (a lettering file is 17 to 133 KB whole). It is small, it needs no lettering file at the
  watcher's, a look still never changes under a post, and of somebody's own hand only the letters they wrote with are in it. The watcher writes them out by the same sums (`lib/textwrite.js` makePlan, which
  the player does not have: `verify_player_isolation` and `verify_jsstrip` hold its budget, so it comes only with a post that has words).
- THE SERVER drops `bloob` from every post today (`skribl/creation.py` create_post, "AND THE WORDS ON THE BACK OF ITS PAPER"; `verify_createpost` holds it): that line becomes the one place that lets it in,
  bounded and checked. A post changed after is `replace_post`, which may keep the version before it. A post let go of empties `payload_json`: words kept anywhere else must go there too. Reports, takedowns,
  a person's own download and the end of an account each read a post; the words are text somebody can be hurt by, so whoever looks at a report reads them.
- "JUST FOR ME" IS NEVER SENT TO ANYBODY ELSE, and the agreed page says the second tab is there for its maker. A post's replay is one answer for everybody, kept by caches: so words for one person are never
  in it, and come from an address of their own that asks who is asking.
- THE EDITORS IN A POST have the one tab (`two_sides` in `skribl_editor.html` and `skribl_flip.html` leaves out `compose`). The second comes to a plain post's Pad and Flip here, which is what the owner asked at
  3:30 PM ("Should there be another tab?"); a face, a wrapping paper, a gift's tune and Your hand keep one. What they hand their host goes through `serializeSkribl` and `buildSharePayload`, kept meanwhile by
  `lib/composekeep.js`; a draft's words opened there are already kept as they came.
- THE POST SHEET says "Your Bloob stays with you. It can't go in a post yet." (`_skribl_post.html` `postBloob`): it becomes the choice, "Goes with it" (chosen) or "Just for me", as the agreed page draws it.

BEFORE THE FIRST LINE OF IT (read off the code, Dec 27, and Cal's thinking while drawing it; none of it is decided by the owner but what is above):
- WHAT IT HOLDS: the text as it was typed, line breaks and all, and one look for the whole of it to begin with (style, size, thickness, speed,
  ink, and which side its lines stand on). The strokes are made from that, never kept in the slot. A POST keeps both (NOT SO: measured, they are too many; POSTING IT, above), the text and the strokes it
  was written with: a watcher needs no lettering file, "Yours" is somebody's own hand that no watcher has, and a look never changes under a post.
- THE TYPING IS BUILT (Dec 27; DECISIONS.md, "Typing a Bloob, tried first"): `lib/bloob.js` and `bloob.css`, on a page of its own for the owner to try until the
  Pad had it (that page is gone). NOT AS WAS PLANNED HERE, and better: the field is not a hidden one with a caret of ours standing in for a
  phone's; it lies exactly under the ink, in a face made on the spot that has only widths, so a phone's own magnifier, handles, Paste and dictation land on
  the words. `mount(paper, hooks)` is a Bloob on any element; `room({ bar, stage, dock })` is the bar that slips away; `makePlan` takes lines laid out already.
- WORDS LONGER THAN THE PAPER (a song's) go on past its foot and scroll, the line being written in view: the owner's "Yes, keep it scrolling", Dec 27, asked beside
  letters that shrink to fit. So on a post, at rest, that is a paper with more under its foot; watched, it moves up as the words are written.
- THE SMALL COPY AND THE STUDIO: a `bloob` beside `wrap` in the slot's copy, a draft and a file. The server keeps a part of a draft it does not know (up to
  its bound for all such, `_validate_payload_extra`), so the first step needs nothing of it. BUT A PAGE FROM BEFORE LOSES IT: the Studio's piece opened on
  another phone still on the version before, and saved, comes back with no `bloob`. So a save always says it, `null` where there is none, and where a
  save says nothing of it the server keeps the one it has. That is the first step's too.
- A VISIT ITS FILE DOES NOT COME TO goes on saying what the copy said (WORKING-AGREEMENTS: A NEW FILE IS ONE NO PHONE HAS YET). New takes both sides and its
  Undo brings both back; Play plays the side that is up; each side has its own Undo; a letter typed is never a shortcut.
- THE TAKE: Bloob pressed while the Pad is recording. The time spent writing must not be a hole in the drawing's replay.
- NOT WHERE A DRAWING IS MADE FOR SOMETHING ELSE, to begin with: a draw-back, a letter, a wrapping paper, a gift's tune, Your hand.
- THE PAD'S SIDE, READ OFF ITS CODE (Dec 27, for whoever builds step 1):
  - (GONE SINCE: the pill took the two tabs' place on Dec 28, and the owner had the one tab taken off on Jan 1. As it was:) The tab is a partial of its own, inside `.canvas-area` beside the frame, placed by a script of its own (`verify_hello` holds it). Two real buttons there
    only on the Pad's OWN page: not `compose`, `face`, `paper`, `tune`, `letters`, `rewrap` or `reedit`, which keep the one tab as it is. The bigger tabs want
    `.canvas-area`'s top padding at 34 (it is 22); the fit reads it, early and late.
  - The words' paper is a child of `.canvas-wrap` over `#zoomLayer`, so it is the frame's size, corners and clip for nothing; the glide moves both by
    `translate`, since the zoom has `transform`. What is pressed on it must never reach the frame's own handlers.
  - The files come after the page by `skriblLoadVendor` (`_skribl_vendor.html`), as Text's look does. The first open has room again: about 27 KB on the Pad and
    48 on Flip, since How it works moved out. A press on the tab before they are in asks for them and goes when they are.
  - `room({ bar: .header, stage: .canvas-area, dock: #toolBar })`; the words' own tools stand over `#toolBar`'s, which are unseen meanwhile.
  - Aa's drawer: `SkriblTextLook(T)` (`lib/textlook.js`) makes one for whatever `T` it is handed, so a second, with the Bloob's state, paints the same tiles and
    outline; its ids (`txOutline`, `txAuto`, `txRim` ...) want a prefix first, since an id is on a page once.
  - Kept: in `editor_draft.js`, `serializeAutosave` beside `wrap`; `serializeSkribl` only where it is told `draft`, so never in a post, a link or a host's hands;
    the `loadSkribl` and `resetAll` hooks there (New, its Undo, a file and a draft all come through them); and `wordsWaiting()`, which every "nothing here" asks.
  - The take: `startTime` moves on by the time spent on the words. Play is asked for on `#playBtn` before the Pad's own handler. A key pressed on the words' side
    is the words' (Undo, Redo, Space) or nobody's.
- AN iPHONE TO ASK: Apple's own simulator, on GitHub (WORKING-AGREEMENTS.md, "Apple's own iPhone").
- THE PAGE the owner agreed to is https://claude.ai/artifact/NXjN8YedAKKBXTsxGsBCBe; its source, and the two checks that press it in the iPhone's engine
  (`lab_places.py`, `hop.py`), are on `cal/lab-iphone-engine` under harness/lab. The glide's own rules are in it: it sets out from its first drawn
  frame, the paper on whole pixels, and lands where it will rest.

THE SIGNATURE, Dec 28 (DECISIONS.md, the entries from "Skribl and Bloob, eight more ways, mocked" on). The owner, of twenty-two ways to go between a drawing and its words, all of them working: YES to the signature (the maker's own name, in the corner
of any drawing that has words, turns its lines into them), to the first time somebody meets one, to evening, the tide, still water, the wind, the pen and the lamp as ways the words arrive once a name is touched, and to the small picture, the opera line and the seal, which open their own way. Nothing is built; what stands above the paper in the editors comes first ("The folder tab is best, but what other ways are there?": the owner's own pill, in Blooby's purple glass since they turned down its wood, six other ways and today's tabs, on "From Pad to Bloob", https://claude.ai/artifact/V18Dueuev5Rfpuyw7yz2Kv).
THE PILL IS BUILT, the same day (their pick of the eight, "I like the pill (paper)"; DECISIONS.md, "The pill, built"): a slider in a groove (cream paper at first; violet enamel, level in its slot, since that evening: "The pill in violet enamel"), in the bar of the Pad and of Flip and of a post's own editor, pushed or pressed, the words coming over the drawing as far as it goes (`_skribl_side_pill.html`, `sidepill.css`, `lib/sidepill.js`, `lib/bloobside.js`);
Tune is in the ⋯. A post, the link page and the Post sheet's little picture kept the two tabs until the signature took their place (Dec 29).
THE SIGNATURE IS EVERYBODY'S (Dec 29, about 6:52 PM: "Yes, start with my name for everybody"; DECISIONS.md, "Your name on drawings, for everybody"), after a day for the owner alone. ITS FIRST PIECE (Dec 28, evening; DECISIONS.md, "The signature on posts, built: its first piece"): the name on a post, on Home, in BloobToob, in full screen and on the page a link opens, in the Skribl hand, for the owner alone at first, who picked it in Settings. AND THE SECOND AND THIRD (the same night; "Signing it, once, with a finger; and the first name anybody meets"): behind the same switch. EVENING, the first of the six ways, with the place a maker picks one, is live the same way ("Evening, the first of the ways the words can come"). THE TIDE, the second, since Dec 29 too ("The tide, the second of the ways the words can come"); STILL WATER, the third ("Still water, the third of the ways the words can come"); THE WIND, the fourth ("The wind, the fourth of the ways the words can come"), built Dec 30, and with it a mouse's way along the row of them; THE PEN, the fifth ("The pen, the fifth of the ways the words can come"), Dec 31, a small one that goes nowhere but where it writes; the lamp is to come. AND SLIDING IT WHEN IT IS POSTED ("Your name, slid where you like as you post"). NEXT of them: the lamp, the last, after a bigger piece (the owner's order of Dec 29).
LEFT IN THE ENGINE: Skribl's own two tabs, for a host that names nobody, which Blooby never is. They cost a stylesheet's half, `lib/papertabs.js`, their part of `lib/twosides.js` and `lib/linksides.js`, four rules of the site's sheet and the hundred rows of `verify_bloobread`, which serves this site with its names taken away. TO RETIRE THEM, a host with no name to give would get a word of Skribl's own in the corner instead, and one way would be left; best done when the words' side is opened up again for "words as their own art", and not for its own sake.
THE CLIPS IN HOW IT WORKS ARE FILMED INSIDE BLOOBY, all of them, since Dec 30 (`CLIPS_SITE=<a practice Blooby's folder, started --dressed from the tree they
are for> python3 harness/tools/make_help_clips.py <names>`, with nothing else running on the box, and each looked at before it goes in).
THE COMES BUTTON, its word and its mark (the owner, Dec 29, 2:33 PM, with a close-up of it: "Next session, let's take a look at the  "comes" icon and text.  What does it do (text) and what icon would be better?"): it is Appear, and its mark is the way that is
picked, since that evening ("A on the comes button"; DECISIONS.md, "The Comes button is Appear").
WORDS AS THEIR OWN ART, TALKED THROUGH FIRST (the shelf's 13; one question at a time, from Dec 31). Asked "Should a Bloob be able to stand on its own, as a post with no drawing behind it?", with Cal's own answer, yes, and as easy to begin as a drawing is. THE OWNER, Dec 31, about 4:53 PM (kept on one line, as typed):
"I like what you're doing and yes, a bloob should post without art behind it.  Also, you should be able to post bloob first, with art behind it.  Either way."
SO: A POST HOLDS A DRAWING, A BLOOB, OR BOTH, AND WHERE IT HOLDS BOTH EITHER MAY BE THE SIDE PEOPLE MEET FIRST. It is what Dec 19 had put off ("right now .skribl has to exist before .bloob. Eventually maybe .bloobs would be first with .skribl not necessary"): the day has come. Cal's reading, until the owner says otherwise: "first" is which side is in front, the maker's pick; and a Bloob posted alone has a back like any paper's, which a drawing can be put on later.
WHERE ONE IS BEGUN: A THIRD DOOR IN MAKE, beside Draw and Flip and the same size; it opens the paper on its words' side, ready to type, and the paper can be turned over and drawn on whenever its maker likes. (Asked "Shall a Bloob be a third door in Make, beside Draw and Flip?"; THE OWNER, about 4:57 PM: "Yes, a third door in Make".)
WHICH SIDE IS IN FRONT: THE ONE YOU STARTED WITH, with a switch on the Post sheet, where its little picture shows what is in front, to change it. (Asked "When a post has both, shall the side you started with be in front, with a switch on the Post sheet to change it?"; THE OWNER, about 5:10 PM: "Yes".)
ON HOME, BEFORE A TAP: ALREADY WRITTEN WHERE THE BLOOB IS IN FRONT, whole and there to read, and it writes itself out at a tap, as a drawing rests finished and plays. Where the drawing is in front it is as it is today: the drawing rests, and its words come by the name in its corner. (Asked "On Home, should a Bloob already be written, there to read, and write itself out when you tap it?"; THE OWNER, about 5:20 PM: "Already written if bloob is in front".)
DRAWING BACK ON A BLOOB: YES, the same way as on a drawing. Their words lie faint under your pen; when it plays, their words write themselves and then your drawing draws itself around them; and whoever wrote it still says who can draw back. (Asked "Should somebody be able to draw back on a Bloob, with its words faint under their pen?"; THE OWNER, about 5:26 PM: "Yes".)
IN THE GALLERY, BESIDE THE DRAWINGS, and it is a rule for all of it: TREAT BLOOBS LIKE ART. (Asked "Should Bloobs be in the Gallery, beside the drawings?"; THE OWNER, about 5:33 PM: "Yes, treat bloobs like art".) Cal's reading, until the owner says otherwise: wherever a drawing is made, kept, shown, watched, hearted, answered, reposted or found, a Bloob is too, with the same care and by the same hands (the Studio, a profile, Home, the Gallery, BloobToob, a link's page); a place that says only "drawing" is asked what it does with words; and where the two differ it is by what they are (words can be read, searched and heard), never by one being the lesser.
ITS PICTURES, YES: asked "Shall I draw the pictures of a Bloob on its own next?"; THE OWNER, about 7:09 PM: "Do mocks if it's not delaying new session."
ITS PICTURES, MADE the same evening: "A Bloob on its own", https://claude.ai/artifact/KkReaXEZYZNgaTF62Ykr92 (phone and computer, light and dark; what makes them is on `cal/lab-iphone-engine`, harness/lab/bloob-alone). Blooby's real screens, the new parts drawn in; nothing is built. WHAT CAL DREW, each until the owner says otherwise:
- Make: three doors of one size, its mark over its name, and each says what it does in three words: "It plays back." "It moves." "It writes itself." (The two doors' longer lines go: three of them side by side had no room, and the short ones say more.) A Bloob's mark is three lines of a hand, the last in violet with the pen's dot at its end.
- It opens on the words' side of the same paper, the pill at Bloob, and the empty paper says "Write anything" in the hand that says "Draw anything" on the other side.
- What is in front: a round button beside the Post sheet's little picture, the paper turning over at a press, with "In front" and the side's name under it. Beside it because the sheet is full: a row more would push Post off the owner's phone. Nothing there where there is only one side.
- On Home a Bloob wears the card a drawing does, whole and written, its pill saying "writes itself" where a drawing's says how long it took (a post keeps no time for its words). No name in the corner where nothing is behind it: the name is what turns a paper over.
- In the Gallery a tile like any other: a title, its maker, and how many lines.
- Drawing back: their words as faint as a drawing is there.
- HOW TALL, FOR A FEW WORDS, ASKED WITH THREE PICTURES: A, as tall as its words (Cal's pick: a few words stay small, so Home reads as people talking, and a long poem still gets its room); B, never shorter than a square; C, the Pad's tall paper always.
SEEN WHILE DRAWING THEM: on a short paper the pill would lie over the words, so a Bloob's paper has the pill's own room under its last line.
THEIR ANSWER TO THE PICTURES, and to "Is A right?" (THE OWNER, Dec 31, about 8:14 PM, kept on one line as typed):
"Your picks but canvas size should be pickable or expandable too"
SO EVERY PICK ABOVE STANDS, and a Bloob's paper is as tall as its words UNTIL ITS MAKER SAYS OTHERWISE. TODAY a paper's shape is picked once, as something new is begun (the ⋯, New, "Canvas shape": 4:3, 16:9, 1:1, 9:16; `lib/canvassizes.js`), and never changed after. CAL'S READING, until the owner says otherwise: "or" is either and both are wanted. PICKED: the same four shapes the Pad has, beside "as tall as its words", while it is being written and not only before. EXPANDED: its lower edge pulled down with a finger for more room, as far as the tall paper, and the words stay where they are. Two things that go together: what was pulled is what was picked. TO SHOW FIRST, two or three ways, on a phone and a computer: where the shapes are (Cal's pick: in the words' own row, where Style and Size are, so nothing new stands on the bar), and what the edge looks like that can be pulled. TO ASK WITH THEM, on its own: should a drawing's paper do it too? Cal's own answer, yes, pulled longer and never cut shorter than what is drawn, and after the Bloob's: a drawing and its words share one paper, and Flip would have to do it for all its pages at once.
THE FIRST OF THE FIVE PIECES IS BUILT, Dec 31 (DECISIONS.md, "A Bloob's own door in Make"): Make's third door and the Studio's, and the paper that opens ready to write, for the owner alone until the second piece, posting one (`social/compose.py` `bloob_door`; then everybody, and the switch goes). Their answer to its film, about 9:42 PM: "Yes to all".
THE PAPER'S SIZE, SHOWN WITH IT (the same page, https://claude.ai/artifact/8CNKdEpqtTB3UZEjyvx4pU; phone and computer, light and dark), AND THEIR "YES TO ALL" TAKEN AS A YES TO CAL'S THREE PICKS, said back to them at once:
- IT BEGINS SHORT, as tall as a few lines, and grows as you write: what is seen is what is posted, and on a phone all of it is over the keyboard (about 267px of the owner's are). Not picked: tall from the start, with dashed lines where it will be cut.
- ITS LOWER EDGE HAS THE GRIP THE DRAWERS HAVE, and is pulled down for more room, even while writing. It rests a moment at each shape the Pad has, its name in a small word above the finger, and the words stay in the middle.
- OR ITS SHAPE IS PICKED, IN SIZE, under the letters' own: As you write, 16:9, 4:3, 1:1, 9:16. Not picked: the same five from a tap on the grip, close to hand and told to nobody.
READ OFF THE CODE, AND HOW IT IS BUILT (Dec 31, night; begun on the branch the handoff names):
- ONLY WHERE THE PAPER IS THE WORDS' OWN: opened by the Bloob's door (or a piece kept from there) with nothing drawn. Draw a line on its other side and it keeps the size it has, until they say a drawing's may stretch. A paper turned to by the pill is the drawing's, as ever.
- ITS WIDTH NEVER CHANGES, in the drawing's own units; its height does. So letters, pens and where a line breaks stay as they are. A shape is a share of that width (16:9, 4:3, 1:1, 9:16), not one of the four presets' own sizes.
- A LETTER'S SIZE IS A SHARE OF THE PAPER'S SHORTER SIDE, and that is the height now: so the editor holds it by the width's own measure, and it is said as that share only as it is kept or posted (`skribl/bloobs.py` takes up to a half).
- ON THE SCREEN the paper is as wide as a 4:3 one in the same window, at the top of its room, never centered: what moves is its lower edge alone, with a keyboard up or not.
- AS YOU WRITE: three lines' room at least (256px on a phone, 320 on a computer, as they were shown), then a line more as it is needed, with 1.7 capitals over and under; up to 9:16, or the window's foot, and then it scrolls, as they chose. PULLED to a height of no name, that is the least it is, and it goes on growing; AT A SHAPE, pulled or picked, it is that shape, and more words scroll. Never pulled shorter than its words.
- THE PAYLOAD SAYS IT (`grows`: 1, or the height it was pulled to), since any part Skribl does not know is kept as it came.
- NOTHING DRAWN means the canvas can be made again at no cost, but not sixty times a second: while a finger has the edge only the frame and the words follow it.
BUILT Dec 31, AND IN Jan 1 (#1667), on their "Yes, put both on Blooby", 6:30 AM: this and posting one, below.
THE SECOND PIECE, POSTING ONE WITH A SIDE IN FRONT: READ OFF THE CODE (Dec 31, 11:35 PM; asked of a practice site, nothing built). Cal's reading, not decided, and not for the owner to wade through:
- THE SERVER TAKES ONE ALREADY. A paper with nothing drawn and its words with it is posted today, if it is sent: it has a page, it is on Home (as an empty drawing with a name in its corner), and its words come. What stops somebody is the editor: Add waits for a line (`app.js`, `postBtn.disabled`; `editor_compose.js` `addAlwaysReady`, "Draw something first, then Add"), and Done the same.
- WHICH SIDE IS IN FRONT IS ONE WORD, kept beside who the words are for (`skribl_post_bloobs`, `skribl/bloobs.py`: `who`, `place`): the side it was begun on, until the Post sheet's round button turns it. Nothing said is the drawing, so every post there is stays as it is.
- THE PICTURE A POST SENDS IS OF WHAT IS IN FRONT. The editor can paint its words already (`lib/bloob.js` `picture`, a draft's small picture where nothing is drawn). Sent as the post's own two pictures, the small one and the sharp one, then Home at rest, a quote, a tile of the Gallery and a shared link all show the words written, with no place of theirs taught what a Bloob is. So Home's piece is mostly what a tap does, and the Gallery's mostly what a tile says.
- "JUST FOR ME" MAKES NO SENSE OF ONE THAT IS ALONE: nobody would see anything. With nothing drawn the words are for everybody, and the row is not there.
- ITS HEIGHT: a paper as tall as its words is posted at the height its words need, as far as 9:16, and never at the height the window it was written in had room for.
THE SECOND OF THE FIVE PIECES IS BUILT (Jan 1, the small hours; DECISIONS.md, "A Bloob posted: on its own, or in front of a drawing"; docs/SOCIAL-SITE.md section 178), with most of the third in it: what a tap does on Home came with a picture of the words, and so did every place a post plays. IN, Jan 1, on their "Yes, put both on Blooby" (6:30 AM), and with it the door is everybody's. What the later pieces still have to do: HOME (the third), whatever they say of it once they have it; THE GALLERY (the fourth), where one posted as art hangs from the same day, since a tile shows a post's picture (on the film's page, so that they see it before it is): what is left is what a tile says under its name, how many lines, where a drawing's says how long it took (nothing is said of one now); DRAWING BACK (the fifth), since there is no pen on a Bloob alone, and the pen on one in front of a drawing answers the drawing.
THE FIFTH PIECE, DRAWING BACK ON ONE, IS BUILT, WITH THE REST OF THE FOURTH (Jan 1, the morning; the owner's "Yes" to its page, https://claude.ai/artifact/93wgRZBaQuax5dThYDi85S; DECISIONS.md, "Drawing back on a Bloob"; docs/SOCIAL-SITE.md section 179). ALL FIVE PIECES ARE MADE. AND WHAT RISES AT A BLOOB'S END, Watch again and Draw back, as at a drawing's (the same morning; the owner's "Yes to both" to its pictures, https://claude.ai/artifact/32U9SV6BKkoo9u16otyyZy; DECISIONS.md, "When a Bloob finishes"; docs/SOCIAL-SITE.md section 180): a long one leaves the foot of its paper free as it goes up it, so neither is ever on a word.
WHAT WAS READ OFF THE CODE FIRST (4:20 AM), for whoever wonders why it is as it is:
- THE SERVER JOINS TWO DRAWINGS INTO ONE (`social/drawback.py` `join`): theirs first, squeezed to about three seconds, then yours, on their paper, so every player there is plays it and it plays on when the original goes. A Bloob has no lines to join, but its record has what they are made of: `as` (`skribl/bloobs.py`), the pen's own strokes of every letter used, once each, and where and when each stands. Laid out as lines, as Text lays them in a drawing, an answer to a Bloob is a drawing like any other, and nothing that plays one has to be taught. What is to be written is that laying out, once for the server and once for Make's preview (`compose.js` `joined`), and held to `lib/bloobwatch.js`, which writes the same record out on a page.
- UNDER THE PEN it is the words, faint (`lib/drawback.js` lays a drawing there now). The preview and the pen are refused today by one word: `posts.py` `can_back`, and the card's own pen, for a post whose words are "alone".
- TO ASK WITH THE PICTURES, each with its default: where there is a drawing behind the words, which is answered (what is in front: it is what they met); one longer than its paper (what of it shows on the paper, as a card at rest has it); a way like Evening (the words on their own paper: the night is how they come, not what they are).
- WORDS THAT ARE JUST FOR THEIR MAKER are in no answer of anybody's, and whoever takes theirs back has taken them back: an answer that holds them has them as ink, as it has a drawing's lines. Said here because it is a promise (`skribl/bloobs.py`, "THE WORDS ARE THE POST'S"), and the owner's to settle.
LEFT TO TALK THROUGH, one at a time, each with Cal's own answer: whether a drawing's paper should stretch too; and lyrics in time with a replay (after the rest). The third, a drawing put behind a Bloob that is posted already, came by itself and is in: Edit post opens both sides, so a line drawn there is behind it once it is saved (`verify_bloobfront` 10). They were told so twice before their yes.
KEPT FOR ANOTHER DAY, by the owner's word ("don't totally scuttle the rest - some decent ideas we may come back too"): the flipbook, the wash, the violet light, the leaf, the scroll, the label, the note, two panels, the door, the walk. Every one of them works, on "Yes or no" (https://claude.ai/artifact/LPJW8ASs1jrZcps3QeisXr), and their source is on the branch
`cal/lab-iphone-engine`, under harness/lab/museum: yes (all of them), pad, signed, own, more. THAT BRANCH IS NOT TO BE DELETED while they are kept.

## 6ba. What BloobToob shows, and the Gallery's eye (owner, Dec 19: "Make a note")

The owner, Dec 19, early evening: "Make a note that .skribls that are
private are showing in bloobtoob, but not gallery.  Gallery is correct,
bloobtoob is not, or is there no setting?  Gallery equals bloobtoob right?"

WHAT THE CODE DOES (read Dec 19; nothing private leaks):
- BLOOBTOOB IS HOME, FULL SCREEN (social/watch.py, since Nov 28: "the
  drawings of what you are looking at"): every post with a drawing in
  Following, Everyone or Moving, art or not, whatever its eye says. Home is
  posts only (posts.feed_page), and every post is seen by everyone there.
- THE GALLERY IS THE ART WALL (social/gallery.py `_reads`): posts made as art
  (`is_art`) whose eye is open (`gallery_hidden_at` empty).
- SO TWO KINDS SHOW IN BLOOBTOOB AND NOT IN THE GALLERY: a drawing added to
  a post ("Add to a post", not "Post as art"), and art its maker hid from the
  Gallery (the tile's eye, or the Studio's "Hide from your Gallery"; the
  Studio then says "Released · not in your Gallery"). The eye's meaning, the
  owner's "Yes, the eye in view" of Nov 14, is the Gallery alone: "the post
  stays on Home, in your Posts and everywhere a post is". Neither kind is
  private: both are on Home for everyone.
- WHAT IS PRIVATE, AND STAYS SO: the Studio's pieces before release, and a
  drawing kept link only outside a post (Home never lists those). No setting
  says what BloobToob shows; it follows Home's pill.

THE OWNER'S CALL, mocked first when picked up (none decided):
A. BloobToob keeps a drawing hidden from the Gallery out too, Home as it is
   (one meaning for the eye: out of the places that show drawings off).
B. BloobToob shows the Gallery's art only: "Gallery equals bloobtoob".
C. As it is, with words that say it: the eye says "Not in the Gallery (still
   on Home)", and BloobToob is said to be Home's drawings.
D. Separately, if what is wanted is truly private: a post only you see.
The owner's own words lean to A or B ("Gallery is correct, bloobtoob is
not"). Not built.
E, FROM DEC 22 (the owner, of an artist drawing live while people watch:
"Maybe that's what bloobtoob will be?"; 6bg): BloobToob as the place where
somebody is drawing now, in place of what it shows today or beside it. Its
questions are 6bg's; A to D wait on that answer.

## 6bb. A key for authenticity: a .skribl that proves it is the one (owner, Dec 19: "Also on the list")

The owner, Dec 19, evening (kept on one line, as typed):

"Also on the list:  a key to encrypt the .skribl so it can't be duplicated.. to prevent for eventual certificate of authenticity.. especially for sale."

It is 6ag's thread (Nov 8: "make .skribl proprietary", numbered editions,
"a signed record of who holds edition 3 is what makes a number mean
something").

CAL'S READING, until the owner says otherwise:
- NO KEY CAN STOP A FILE BEING COPIED: whatever can be played can be
  copied, and a replay can be filmed off a screen. What a key can do is make
  a copy unable to pass for the original, which is what a certificate of
  authenticity is.
- SO THE KEY SIGNS, RATHER THAN HIDES. When a piece is released, it is
  signed (by Blooby for the artist, or with the artist's own key): the
  signature covers every point of the drawing, its artist, its date and its
  edition ("3 of 25"). Change one point and the signature no longer fits; a
  forger cannot make one. Anybody can check it.
- WHO OWNS IT IS A RECORD, NOT A FILE: Blooby keeps who holds edition 3,
  and a sale moves the record. A copy of the file stays a copy; the
  certificate stays with its owner.
- ENCRYPTION HAS A SMALLER PLACE: a paid edition could open only for its
  holder (sealed to their account), which keeps casual copies from playing.
  It cannot stop a screen being filmed, so it is never the proof.
- THE REPLAY IS A SIGNATURE OF ITS OWN: the artist's hand and timing, which
  a picture copied from it does not carry (6ag: "in a time of AI pictures
  ... a record that a person drew it").

WHAT THERE IS TO BUILD ON (checked Dec 19):
- The .skribl file: every point with its pressure and its time
  (skribl/static/editor_draft.js writes it).
- The Studio's Release, where a piece becomes public: where signing would
  happen.
- Skribl's own Post sheet, from before Blooby was the one home, already
  gave a drawing posted without an account "a key to delete it from
  anywhere" (skribl/templates/skribl/_skribl_post.html): a key of another
  kind.

FOR THE MOCK, NONE DECIDED:
1. What the certificate looks like, and where it shows: the drawing's page,
   the Studio, a print's code.
2. What a buyer receives: the signed file, its edition number, its record
   moved to them.
3. Whether Blooby signs for the artist (simplest) or the artist holds a key.
4. Whether a paid edition is also sealed to its holder.
Not started. With 6ag: a lawyer before anything is sold, and a payment
service waits for the owner's yes, since it bills (WORKING-AGREEMENTS,
"Spending").

## 6bc. Becoming: the Studio as a place of becoming, and "What stayed with you?" (owner, Dec 21: "make note, file them, and incorporate the philosophy")

The owner, Dec 21, about 9:10 AM, with an outside reader's ideas (kept whole
below):

"I'm not sure we need to pursue either idea immediately but I love the perspective and direction/ideas/philosophy.  Read the attached ideas and make note, file them, and incorporate the philosophy."

So the two ideas wait here, not ordered and not mocked; the philosophy is
in `docs/MISSION.md` ("Becoming yourself: the purpose beneath") and
WORKING-AGREEMENTS.md (*Becoming yourself is the purpose*), with the
question it asks of every decision.

THE TWO IDEAS, IN SHORT (the reader's, not the owner's; none decided):
1. THE STUDIO AS A PLACE OF BECOMING. Watching yourself make a drawing
   months later, pause the replay and "Draw from here": a new drawing
   begins at that moment of the old performance, the original untouched,
   two expressions from one beginning. Around it: revisiting unfinished
   thoughts, pairing drawings privately with memories, lyrics and
   reflections (a .bloob, 6az), watching your instincts change, keeping
   moments of your own work that feel most yours, contradictory versions of
   yourself. "All without scoring, psychological profiling, streaks or
   external validation."
2. "WHAT STAYED WITH YOU?" A second way to draw back: when someone's
   drawing has played, the invitation to draw what stayed with you; theirs
   goes, and a blank paper is left. The artist receives it beside their own
   work and sees how their drawing travelled through somebody else. "There
   is no correct interpretation." Its reward: feeling understood.

CAL'S NOTES, until the owner says otherwise:
- WHAT THERE IS TO BUILD ON: the Pad's Play already pauses and scrubs a
  performance to any moment, and the editors keep every point with its
  time, so "Draw from here" is a drawing whose points are the old one's up
  to a moment, saved as a new draft in the Studio; the old one is never
  touched (kind: nothing lost). "What stayed with you?" is Draw back with
  theirs not under your pen; Two Hands' view of the answer alone comes
  close (built, behind its switch, which stays off until 6ay 32 is done); it would need its own words on the drawing's page and
  in Activity, so the artist knows it is an answer.
- ONE TENSION TO SAY PLAINLY, NOT TO DECIDE: "no psychological profiling"
  sits beside the owner's own idea on file of a compatibility profile from a
  person's choices (6ap, Nov 29). The two can live together (6ap is a
  person's own answers, asked; the Studio would read nothing), but it is
  the owner's to weigh when either comes up.
- KIND KITTEN: the reader's example is told whole below ("The Kind Kitten
  experience", the owner's account through the auditor, Dec 21); this
  repository's record held only the drawing (Kind Kitten Embrace, an art
  post, Dec 13 and Dec 20).
- THE TABLE BELOW (Pad: expression, and the rest) is the reader's way of
  seeing it, not a list of decided names or features.

THE READER'S TEXT, AS THE OWNER SENT IT (its table set as Markdown, its quotation marks made straight):

> I think there's something missing that sits even deeper than creativity and human connection.
>
> Self-discovery through the act of creation.
>
> Blooby's mission already addresses the relationship between the artist and their art, and between the artist and other people. There's an opportunity to develop the relationship between the artist and themselves.
>
> Your own words in MISSION.md point toward it.
>
> "Integrated understanding and contentment. The knowing that comes with art."
>
> I would explore two transformations.
>
> 1. The Studio as a place of becoming
>
> Individuation through creative exploration.
>
> Currently, the Studio gives artists a private place to create, develop and preserve their work.
>
> What if it also helped them discover who they are becoming?
>
> Draw Back on yourself
>
> Imagine opening a drawing you made six months ago. You watch yourself create it. Somewhere along the way, you recognize a moment when you would have made a completely different decision today.
>
> You pause the replay and select "Draw from here."
>
> A new drawing begins at that exact moment. The original remains untouched. Two different expressions emerge from the same beginning.
>
> You could return years later and do it again.
>
> Over time, the Studio becomes a living record of your evolving artistic identity.
>
> Other possibilities include:
>
> * Revisiting unfinished thoughts from your past.
> * Privately pairing drawings with memories, lyrics and reflections through .bloob.
> * Watching how your creative instincts have changed.
> * Collecting moments from your own work that feel particularly authentic.
> * Exploring contradictory versions of yourself.
>
> All without scoring, psychological profiling, streaks or external validation.
>
> Think about your own development of Kind Kitten. You kept removing elements, reconsidering expressions and searching for something exceedingly subtle. You were discovering what kindness looked like to you.
>
> That process is meaningful in itself.
>
> The Studio could become a place where people encounter themselves through their art.
>
> 2. Transform Draw Back into an experience of being understood
>
> Self-actualization through authentic connection.
>
> There is potentially a more profound form of artistic communication than responding to someone's drawing.
>
> Showing them what their drawing made you see, remember or feel.
>
> Imagine watching someone's artwork unfold. When it finishes, Blooby offers an additional invitation.
>
> What stayed with you?
>
> The original drawing gently disappears. A blank canvas remains.
>
> You draw whatever stayed with you.
>
> Perhaps someone painted an elaborate desert landscape, and what remained with you was a single crooked telephone pole that reminded you of your childhood.
>
> Perhaps someone drew something joyful, and you felt melancholy.
>
> Perhaps someone drew Kind Kitten, and you responded with two imperfect lines representing an embrace.
>
> The artist receives your expression alongside their original work.
>
> They discover how something deeply personal traveled through another human being and became something entirely different.
>
> There is no correct interpretation.
>
> This could be an extraordinarily intimate form of communication.
>
> Imagine a social platform where one of the greatest rewards is feeling understood.
>
> How these ideas complete the philosophy
>
> | Experience | Human purpose |
> |---|---|
> | Pad | Expression |
> | Flip | Imagination |
> | Replay | Awareness |
> | Studio | Individuation |
> | Draw Back | Connection |
> | What stayed with you? | Understanding |
> | Gallery | Appreciation |
> | Community | Belonging |
> | Creative freedom | Self-actualization |
>
> What I would add to the mission
>
> I would keep your four pillars exactly as they are. They describe how Blooby should feel.
>
> I would introduce a deeper purpose beneath them.
>
> The human purpose of Blooby
>
> We believe that through creating art, people discover parts of themselves they may never have known how to express.
>
> We believe that watching ourselves create can reveal something about who we are, where we have been and who we are becoming.
>
> We believe that sharing our creations allows others to encounter us in ways ordinary language sometimes cannot.
>
> We believe that everyone deserves the freedom to explore their individuality, embrace their contradictions, develop their own voice and experience the quiet satisfaction of becoming more fully themselves.
>
> And we believe that when people share that experience with kindness, they become more capable of understanding one another.
>
> My strongest recommendation
>
> Make this an internal question that guides every future product decision, alongside the four pillars.
>
> Does this help someone become more fully themselves?
>
> That could become the philosophical center of the entire project.
>
> Powerful, playful, simple and kind describe the experience.
>
> Art provides the medium.
>
> Connection provides the opportunity.
>
> Becoming yourself is the purpose.

### The Kind Kitten experience (Dec 21, the owner's account, written with the auditor)

The owner, Dec 21, about 9:20 AM: "I know the kind kitten thing was not
available for you to understand so I had the auditor explain it". The
account is in the owner's voice, written with the auditor (the independent
developer Kind Kitten was made with, in a conversation outside this
repository), and kept whole below. The owner's comments quoted in it are
theirs, as relayed there; the record here has no other copy of them.

> The Kind Kitten experience — for Cal
>
> Cal, I want to describe an experience I had with the auditor/independent developer while developing Kind Kitten, because I think there's something fundamental here that we could bring into Blooby.
>
> The experience took place over an extended creative conversation. We exchanged drawings, explored variations, created .skribl files, experimented with them in Blooby, and brought the results back into the conversation.
>
> I began with a relatively simple ambition. I wanted to create a drawing of a kitten that embodied kindness.
>
> I didn't know exactly what that looked like.
>
> But I knew when it felt right.
>
> The process of discovery
>
> We explored dozens of drawings. Some were elaborate, some psychedelic, some minimalist. We experimented with single continuous strokes, different thicknesses, expressions, proportions, colors and compositions.
>
> Throughout the process, I kept responding instinctively.
>
> Some of my actual comments were:
>
> "Make it sloppier therefore more artistic."
>
> "Do kind kitten 7 simpler. Fewer strokes no need for the heart and fluff.. simpler"
>
> "I love it. I erased the nose/mouth."
>
> "Are the eyes kind in the dark one? What subtle way could we make the cat kinder (it's pretty darn good)"
>
> We explored ten different expressions. Eventually, I recognized something.
>
> "This is kind kitten"
>
> That moment is important.
>
> There is a profound difference between saying "I like this drawing" and saying "This is Kind Kitten."
>
> One expresses preference. The other expresses recognition.
>
> I had discovered something that existed somewhere inside my imagination but that I couldn't previously articulate.
>
> The discovery of my own aesthetic
>
> Interestingly, some of the rules I had established early in the process became less important as I discovered what I was actually looking for.
>
> I had insisted on uniform stroke thickness. Later, when comparing versions, I said:
>
> "I know it's not single width, but that kitten looks kind. That's what I want. Kind"
>
> The artistic exploration had revealed something about my own priorities.
>
> Kindness mattered more to me than geometric consistency. Expression mattered more than perfection.
>
> Later, I wanted the drawing to look more human. I wanted the replay to include little mistakes, corrections and natural imperfections.
>
> When we incorporated the kitten into the KK monogram, I wanted the letters to accommodate the kitten. I wanted the negative space to feel like the letters were hugging it.
>
> All these decisions were revealing my personality, my values and my understanding of beauty.
>
> I was discovering myself through the process of creating something.
>
> The creative relationship
>
> Another important part of the experience was the back-and-forth.
>
> * I expressed an idea.
> * Something appeared that I hadn't anticipated.
> * I responded emotionally.
> * My response changed the direction.
> * We explored another possibility.
> * I recognized something worth preserving.
> * We went further.
> * Sometimes we went too far and returned to an earlier version.
>
> It was a continuing conversation between imagination, expression, observation, intuition and discovery.
>
> The unsuccessful drawings were valuable. They helped me understand what I was searching for.
>
> Even the frustration was part of the discovery.
>
> What this means for Blooby
>
> Skribl already captures the physical process of creating a drawing.
>
> Could Blooby also preserve the evolution of a creative idea?
>
> Imagine being able to revisit the entire development of Kind Kitten.
>
> * The original inspiration.
> * The discarded drawings.
> * The different directions explored.
> * The moments of recognition.
> * The thoughts and feelings accompanying each version.
> * The contributions of other artists.
> * The eventual emergence of something that feels authentically yours.
>
> Imagine being able to return to any point in that creative history and explore an entirely different possibility.
>
> Imagine revisiting it five years later and discovering that your understanding of kindness has changed.
>
> Imagine another artist responding to your interpretation of kindness with their own.
>
> The .skribl could preserve the creative performance. The .bloob could preserve the accompanying thoughts, intentions, reflections and discoveries. The Studio could preserve the relationships between them.
>
> Self-actualization and individuation
>
> This is where I see a deeper human purpose for Blooby.
>
> Art gives us an opportunity to encounter parts of ourselves that we cannot always access through conscious thought or ordinary language.
>
> Through experimentation, we discover our preferences.
>
> Through imperfection, we discover our humanity.
>
> Through creative decisions, we discover our values.
>
> Through other people's interpretations, we discover different perspectives.
>
> Through revisiting our own work, we discover how we have changed.
>
> And through the freedom to explore without judgment, we become more comfortable expressing who we genuinely are.
>
> I would love for Blooby to facilitate this experience naturally, without turning it into a psychological exercise, self-improvement program or another collection of features demanding attention.
>
> It should happen quietly, organically and intuitively through the act of making art.
>
> The knowing that comes with art.
>
> That phrase already exists in our mission. I think the Kind Kitten experience is a tangible example of what it means.
>
> The question I would leave with you, Cal
>
> We have developed a way to preserve the evolution of a drawing.
>
> How do we preserve and encourage the evolution of the artist?

CAL'S ANSWER TO THE QUESTION (Dec 21; ideas, none mocked or ordered,
"not sure we need to pursue either idea immediately"):

Skribl keeps how a drawing was made. To keep how an artist grows, the
Studio would keep how a work was found: its tries, the moment it was
recognised, and the way back to any of them. Each piece below is small,
and quiet, and all of it lives inside the Studio, seen by nobody until
release.
1. A WORK KEEPS ITS TRIES. Today a draft saves over itself (it keeps its
   sittings, not its versions). A work could keep each version you set
   aside ("kind kitten 7"), so going too far and returning is a tap, and
   nothing is ever lost: the failed tries are part of it ("The
   unsuccessful drawings were valuable").
2. "THIS IS IT": RECOGNITION, NOT A LIKE. One quiet mark the artist puts on
   the version that is the one, the moment of "This is kind kitten". Not a
   count, not shown to anybody; it is what the Studio opens on, and the
   others gather behind it.
3. A VERSION'S WORDS. A line with each try, what you were after or felt
   ("fewer strokes, no fluff"): the .bloob (6az), small at first.
4. DRAW FROM HERE. Any moment of any try begins a new one (idea 1 above),
   so a work's tries become a little family tree, like the draw-back family
   tree the owner asked about (Nov 27).
5. WATCH HOW IT WAS FOUND. A work's tries played one after another as one
   film, the way 6am's idea 10 plays a conversation: the journey, not only
   the arrival. And coming back years later, it is all there.
6. OTHERS' READINGS. Once released, draw-backs already answer it; "What
   stayed with you?" (idea 2) would let someone answer with what it meant
   to them.

AND WHAT IT MUST NOT BECOME, in the owner's words above: "a psychological
exercise, self-improvement program or another collection of features
demanding attention". So: no scores, no streaks, no "a year ago" nudges, no
prompts asking how you feel. The Studio never pushes; it keeps, and the
artist comes back when they want to. The first step, if the owner ever
wants one, would be 1 and 2 together, mocked: a work's tries and "This is
it".

## 6bd. Blooby at the top of blooby.app, and BloobToob's address (owner, Dec 21: "I noticed the address still says /flows not /bloobtoob") — BUILT Dec 21 (A, everything at the top)

The owner, Dec 21, early afternoon, in order (each kept on one line, as typed):

"I noticed the address still says /flows not /bloobtoob"

"Should it be at /bloobtoob or /social/bloobtoob?"

"Should we wait until next session?  We were trying to clean up for a fresh session"

WHERE IT STOOD THEN: BloobToob's address was /social/flows (and /social/watch
landed there), kept so on Dec 16 while its name was on trial (DECISIONS.md,
"BloobToob, live": "The addresses stay /social/flows"). Every page of
Blooby had been at /social/... since Nov 11 ("its pages at /social/... for now",
the owner's "all yes"), and blooby.app's top sent a visitor to the site's
Home (302, because "for now" is the owner's word). Skribl's own pages share
the top: /flip, /skribl-pad, /s/<id>, /api/..., and its old /library and
/gallery, still answering old links.

CAL'S READING, until the owner says otherwise:
- BloobToob's address should say BloobToob, its old addresses landing on
  it with what they asked for (as /watch did on Nov 28), and following the
  name in force (social/brand.py `flows_ui`), so the one line that takes
  the name back takes the address back too.
- But first the bigger question the owner's own raises: whether Nov 11's
  "for now" is over. Since Dec 13 (blooby.app only) Blooby is the product,
  so its pages could live at the top (blooby.app/@mira, blooby.app/studio,
  blooby.app/bloobtoob), every /social/... address landing on its new one.
  Deciding that first moves BloobToob's address once, not twice.
- What a move to the top touches, for the plan: every Blooby address and
  the links already shared; Skribl's pages at the top (a page of Blooby's
  and one of Skribl's must never want the same address); the lock's splash;
  the passkeys (the same host, so untouched); and every suite that names a
  /social/ address.
- WAITED FOR on the owner's "Should we wait until next session?" (Cal: yes;
  nothing is broken, old links work, only the owner gets past the lock, and
  deciding the top first saves a second move).

DECIDED, the same afternoon, in the next session. Cal gave the plan with its
addresses before and after (A, everything at the top; B, /social stays and
BloobToob's address alone moves) and picked A. The owner, about 4 PM (each
kept on one line, as typed):

"Here are some ideas for future.  Bloobtoob.com is owned by me and could be its own thing.  Not sure yet.  There is a Blooby.me that is a Claude app.  If I keep everything at blooby.app, what would be the best way for this to proceed and be as neat and tidy as it can be?  Also, how does Bluesky do it?  Think about this and talk to me."

Then, to Cal's answer (one house with several front doors: every page of
Blooby's at the top of blooby.app, BloobToob at /bloobtoob, and
bloobtoob.com, the owner's, forwarding to it):

"blooby.me is someone else's.  One house at blooby.app with bloobtoob forwarding in for now."

And as it was being built:

"This seems complicated.  Double check everything, then a more macro check.  Wow this is important.  Better get this right."

"There's probably layers of disconnect on this process shift.  Please back engineer this and find any flaws after it's done."

How it is built, and its checks: DECISIONS.md, "Blooby at the top of
blooby.app, and BloobToob at /bloobtoob".

WHAT CAL SAID OF THE REST, on file for when it is wanted:
- HOW BLUESKY DOES IT: the whole app at one address, bsky.app; a person at
  /profile/<name> and their post under that; Messages and Settings at the
  top, no folder in front; the company's own pages (its blog, its guides) at
  another, bsky.social. Blooby takes the first and makes it shorter,
  blooby.app/@mira: with the @, nobody's name can ever be a page's address.
  A site of the company's own can wait for a reason.
- BLOOBTOOB.COM AS ITS OWN THING, NOT NOW: a passkey belongs to one address,
  so people would sign in twice, and the drawings and their draw-backs would
  be in two places. Should it ever grow into something people watch without
  joining, the name is already the owner's. The forwarding is the owner's to
  set, where the name was bought (its steps: DECISIONS.md, the same entry).
  THE OWNER, DEC 22: "Bloobtoob is cloudflare so same.  Not necessary to point
  here yet though": it was bought at Cloudflare, and it waits until they say.
- BLOOBY.ME IS SOMEBODY ELSE'S PRODUCT UNDER BLOOBY'S NAME (6aj, below it).

FOUND WORKING BACK FROM THE FINISHED MOVE, none of it new and none of it
changed, for the owner to pick:
- TWO DEVELOPER DEMOS ARE IN THE HOUSE: blooby.app/feed ("Skribl in a feed,
  Developer demo") and blooby.app/host/, the skribls.net stand-in with its
  pretend people. The lock hides both today; off it, anybody who types /feed
  meets one. Cal's default: at blooby.app both go on to Home (as Skribl's
  Library and Gallery go to Blooby's), and stay where they are on the demo's
  own address, before the lock comes off.
- THE GALLERY'S ADDRESS IS /explore, as BloobToob's was /flows. blooby.app/
  gallery lands on it already. Cal's default: leave it until the name is
  settled (6aj); it is a small move, made as this one was.
- A DRAWING BEING MADE IN THE PAD OVER A PAGE (Make's Draw, a comment's, a
  letter's) IS NOT KEPT if that page goes: a reload, or on a phone a nudge
  tapped, the app having one window. The Pad's own page keeps its drawing.
  Cal's default: mend it, as a fix ("nothing is lost"). MENDED the same
  evening, and everything else a person makes on the site with it (the owner:
  "You are finding so many things, maybe look harder?"): DECISIONS.md, "Kept
  while it is made"; docs/SOCIAL-SITE.md section 147.

## 6be. How fast your profile picture draws (owner, Dec 21: "Also add choose how fast your profile pic draws") — BUILT Dec 21 (2, 3 or 5 seconds)

The owner, Dec 21, about 6:30 PM, while the handoff was being written (kept
on one line, as typed):

"Also add choose how fast your profile pic draws"

CAL'S READING, until the owner says otherwise: the person whose face it is
chooses, once, and everybody who opens their profile sees it draw at that
pace. It is the artist's pick, as "Viewers start at" is on a post
(WORKING-AGREEMENTS.md: "The author picks the default speed"). Does it help
someone become more fully themselves? Yes: how you appear is part of saying
who you are.

WHAT THERE IS TODAY (checked Dec 21):
- A face draws itself once when somebody opens the profile, and is still
  everywhere else: the owner's phase 1, "it draws itself once, in about four
  seconds (at 4×)" (skribl/static/lib/face.js). It plays at 4x, or faster
  where that would pass five seconds, so an hour's face and a minute's are
  both a hello of a few seconds. In the Your face sheet it plays at 4x or
  within three seconds (social/templates/social/_face.html).
- The macro takes both numbers already (`skribl_face(..., speed=, most=)`).
  Nothing keeps a person's choice: a person has face_id, face_w and face_h
  (social/models.py). A drawing can carry its own (`playSpeed`, which a post's
  "Viewers start at" sets), and the Pad hides that switch when it is drawing
  a face (skribl/routes.py).
- Under Reduce Motion a face never moves, whatever is chosen.

FOR THE MOCK, as it was asked; what was picked: in the sheet, a few lengths (2, 3
or 5 seconds), nothing longer, everybody starting at 3 (DECISIONS.md):
1. Where it is chosen: in the Your face sheet, the face there playing at each
   speed as it is tapped (Cal's pick: it is seen at once, and changing it
   needs no drawing again); or in the Pad, as the face is handed back.
2. What is offered: the speeds a post has, in the one pill; or a length ("in
   about 2, 5 or 10 seconds"), which means the same for a quick face and a
   slow one.
3. Whether a long face may take as long as it takes. As drawn, a face made in
   ten minutes would draw for ten. Cal's pick: a limit, said on the pill, so
   a visitor is never kept waiting.
4. Flip: not yet. A face is drawn in the Pad until I10, animated profile
   pictures (6ay, 36), and then it is asked again.

## 6bf. A full song, the drawing fitted to it, and a video you could release (owner, Dec 21: "Also maybe a full song?") — BUILT Dec 22, all three parts: the drawing fitted to its music (Follow the music); a whole song (all four picks); the video, on the Pad and Flip. FOR LATER, below: "Draw to it", and more than one drawing under one song

The owner, Dec 21, about 7:30 PM, while the lost-drawing mend was being built
(each kept on one line, as typed):

"Also maybe a full song?  So people can do videos with it?  Expand size of finish product to be full size song and art (and other media undefined) for a video production."

And about 7:35 PM, to Cal's first answer (a loop of up to twenty seconds
today; a whole song posted on Blooby wanting the lawyer's word first):

"They will be original songs!  20 sec loop is arbitrary to save room, but full song seems cool and make drawing fit with music"

And a minute after that:

"The drawing fitting the sample is key"

CAL'S READING, until the owner says otherwise: today a piece of a song goes
round under a drawing, and a video is as long as the drawing. This is the other
way round: the song is whole and leads, THE DRAWING IS FITTED TO IT, and what
comes out is a finished piece somebody could release (a music video, made of
drawings), with room later for other things in it (a photo, a clip, words). The
songs are the artist's own, so the artist may post them: it can be a post's
music as well as a video's. It fits what Pad is: watching a drawing come alive,
at the pace of a song. Does it help someone become more fully themselves? Yes:
a song they made, with the hand they drew it in.

WHAT THERE IS TODAY (checked Dec 21):
- A song under a drawing is a stretch of up to TWENTY SECONDS that goes round
  (skribl/static/lib/looptrim.js, LOOP_SECONDS now, both editors), set to save
  room (the owner's own words above). The server's ceilings are far past it: 12
  MB and 15 minutes (skribl/validation.py).
- ROOM MAY NOT BE THE WALL IT WAS. The loop is posted uncompressed (a WAV, one
  voice: about 88 KB a second, so twenty seconds is about 1.8 MB). A song of
  three and a half minutes as an ordinary MP3 is about 5 MB, and squeezed to 96
  kbit/s about 2.5 MB. To be measured with real songs before anything is built,
  with what it adds to the database a month (money: the owner's yes).
- A video is as long as the drawing takes, and a moment more
  (skribl/static/editor_export.js; Flip's as long as its pages), made on the
  person's own phone or computer, the music in it.
- THE PIECES THAT WOULD FIT A DRAWING TO A SONG are here already: Fit gives a
  replay a length (lib/replayline.js); Skribl hears a song's beat, its bars and
  whether it is in three or four (lib/musicears.js); Flip's Beat sets its pages
  to it.

THE ORDER, FROM THE OWNER'S LAST LINE ("is key"): THE DRAWING FITTED TO THE
MUSIC COMES FIRST, AND BY ITSELF. Today it only goes the other way: the music
drawer's Fit makes the loop as long as the drawing. Turned round, the drawing
plays as long as the music under it, twenty seconds of it or a whole song, so
it can be mocked and built before full songs are, the Pad and Flip alike (a
Flip's Beat already sets its pages to the music). Full songs, then the video.

FOR THE MOCK, NONE DECIDED:
1. HOW THE DRAWING MEETS THE MUSIC, first, since it is the heart of it: paced to
   last all of it; its lines starting on the beat; or its parts on the song's
   parts (the verse, the chorus), set by hand. Exact control stays the
   artist's: the music never decides for them.
2. When the drawing is shorter than the song: it rests, it plays again, or
   another drawing follows (a series, 6ay 28).
3. Where it lives: a post, a video saved to the phone, or both from one place.
4. The video's shape and size: what a phone or a video site wants (tall, wide,
   square), 1080 lines at least.
5. The other media, one at a time: a photo, a clip, words in your own hand.
6. One plain line where a song is added: that it is yours, or yours to use (the
   lawyer's note asks what the rules should say).

THE FIRST PART, BUILT Dec 22 (DECISIONS.md, "Follow the music"; the owner,
about 4:30 AM: "Music yes to your picks."): all three ways in the one switch.
Next here, in the order above: a full song (2, 3 and 6 with it), then the
video (4, 5).
WHAT IT LEAVES READY for a full song: the fit takes any length up to fifteen
minutes, with a line put anywhere in it, and a drawing's video is exactly as
long as its music. What a full song still needs: the loop's twenty seconds
lifted, a way to keep it and send it that is not a WAV, and an answer to 2.
THE SECOND PART, A WHOLE SONG, MOCKED Dec 22, with sound
(https://claude.ai/artifact/QccVcCCekbMSWifWdBURTi; DECISIONS.md, "A whole
song, mocked"), and the owner, about 11:35 AM: "All yes". The four picks: (1)
Whole song under Length; (2) a line chosen by tapping it on the drawing; (3) a
short drawing drawing itself again, as many times as you say; (4) one line
about whose song it is. ALL FOUR ARE BUILT the same day (DECISIONS.md, "A whole
song", "Tap a line on your drawing", "A short drawing draws itself again"), with
a post, a link, the feed, a video and Flip. THE VIDEO (4 and 5 above) IS BUILT
for the Pad and for Flip, the same day (DECISIONS.md, "The video" and "The
video, Flip's"; the owner's "all yes" to its mock's four picks,
https://claude.ai/artifact/5uTWCWr1GGUtokKqaz5hFs). For later, more than one
drawing under one song (the verse's and the chorus's, changing on the beat), and
a photo or a clip between them; and, small, Flip's Loops on the video's own
page. A SMALL THING LEFT, heard by nobody yet: Play begins a song 30
thousandths of a second in, so its sound and the drawing start together
(lib/audioloop.js LEAD). A song whose very first moment is a drum loses the
front of that one hit; the other way is to hold the drawing those 30
thousandths instead.

DRAW TO IT, LIKED, AND WAITING TO BE WORKED OUT WITH THE OWNER. Cal's idea, at
the foot of that mock: "You can have the loop playing while you draw today, but
the Pad doesn't remember where in the song each line fell. What if it did? The
song would start with your first line, and your hand would be in time because
you heard it. Nothing to fit afterwards. It might be the most Pad thing of all."
The owner, Dec 22, about 11:40 AM: "Also for later, I like this idea, but we
need to refine it". So it is not mocked yet: its questions go to the owner
first. Cal's list, none decided: what plays while you draw (the song from its
top, or from where you are); what happens when you stop to think (the song
waits with you, or goes on without you); a second take (from where the first
ended, or over the same bars again); a line that came a little late (kept as it
fell, or eased to the beat, as Follow the music's slider does); and the sound
off, or a phone in a quiet room.
IT WAS MOCKED (Dec 21, near midnight; with sound:
https://claude.ai/artifact/8xBGga19nSPLvcDHkVkDV4), 1 above alone. How it works'
cat and a tune written for it (ours: eight bars at 100, four quiet and four
full), played four ways over a strip like the drawer's: Now; As long as the
music; On the beat; Your own marks (a line's block dragged to a moment, the rest
fitting round it; her eyes begin as the drums come in). CAL'S PICK: all three as
one switch, FOLLOW THE MUSIC, under the wave in the Pad's music drawer, starting
on the beat; a slider from the hand's own timing to right on it; the marks by
dragging in the drawing's lane, where a finger does nothing today. Off, the
drawing is as it was drawn.
- WHAT GIVES IS THE PAUSES, NOT THE HAND. The cat's 33 lines onto 32 beats: 22
  start on a beat, 8 halfway between two, 3 on a quarter (the claws), the last
  whisker on the last beat; inside a line the pace stays between 0.74 and 1.01
  of as drawn, where an even stretch is 0.74 all through.
- ONE ENGINE FOR ALL THREE: a mark at each end is as long as the music; one a
  line is on the beat; the artist's own are the rest. Each line's start goes to
  the nearest place in order with room for it to be drawn (a beat, a half where
  they crowd, a quarter only when they must), chosen all together. It is
  `fitLines` in the page's own script, about forty lines, tried on the cat.
- WHAT WOULD TRAVEL in a post is where its lines go, never new times for its
  points: "the stored t values are the artifact" (lib/replayline.js).
- THE DRAWER: 87px taller with the switch, 53 more when it is on. "Fit my
  drawing", under Length, sets the music's length, so it would become "As long
  as my drawing". A post's line: "Drawn in 14 sec · in time with its music",
  the viewer's speeds as they are.
- FOR THE BUILD: a long drawing over a short loop (how many times round); a
  drawing with fewer lines than beats; Let it dry's second and watercolor's
  water, which keeps time with the hand; the song's pill at other speeds; the
  link page and the feed's player with the Pad. FLIP: its Beat turns its pages
  in time already; a page that draws itself could follow the beat after.

## 6bg. Draw live: an artist draws, and people watch as it happens; maybe what BloobToob will be (owner, Dec 22: "Important feature!")

The owner, Dec 22, about 7:45 PM, as the auditor's three-day package went
up (kept on one line, as typed):

"I want to record this idea: artists draw live and users can watch live.  Maybe that's what bloobtoob will be?  Important feature!"

ON FILE ALREADY, AS CAL'S (6am, idea 5, Nov 27): "DRAW LIVE: friends watch
you draw as you draw, by your choice, your face glowing 'drawing now'", from
the owner's first words for the Pad ("Watching someone's drawing proceed in
real time"). Since Dec 22 it is the owner's own, and marked important.

CAL'S READING, until the owner says otherwise: a replay is a performance
watched afterwards; this is the performance watched while it happens. It is
about the most Pad thing there is. And it would give BloobToob a meaning of
its own: today BloobToob is Home's drawings, full screen (6ba), and the owner
has asked what it ought to show; "the place where somebody is drawing now"
is an answer no other site has. Does it help someone become more fully
themselves? It can: being watched while you make something is brave, and
watching a person find a line is how people learn. It can also turn making
into a show. So the artist's choice is the whole of it.

WHAT IT MUST NOT BREAK (the record's own promises):
- THE STUDIO. "You're safe from the masses, until you're ready": nothing in
  the Studio is seen until it is released. Drawing live is the opposite door,
  opened on purpose each time. Never a setting that stays on, never the
  Studio's, never where a drawing starts.
- NO PRESSURE. No count of watchers pressed on the artist, no "you haven't
  drawn live", nothing that watches one person.
- NOTHING LOST. A live drawing is still a drawing: it is kept as any is, and
  releasing it afterwards is its maker's to do.

WHAT THERE IS TODAY (checked Dec 22):
- The Pad already keeps what a watcher would need: every point with its
  pressure and its time. Watching live is those points sent as they are made
  and drawn by the player Blooby has.
- NOTHING SENDS THEM. Pages are asked for and answered, and nothing stays
  open between a phone and Blooby: new posts are asked for again on a timer
  (social/static/follows.js), a nudge goes through the phone's own
  notifications. Live needs a line held open to each watcher, or watchers
  asking again every second or so.
- THAT IS THE COST QUESTION. Blooby's server is small (half a processor,
  eight answers at a time: gunicorn.conf.py). A few friends asking again each
  second would fit. Many lines held open would want another kind of service.
  Money: only ever on the owner's yes, with an estimate first.

QUESTIONS FOR THE OWNER, none decided, one at a time, before any mock:
1. Who can watch: people you follow back, everybody who follows you, or
   anybody.
2. How they find out: your face glowing "drawing now", a place in BloobToob,
   a nudge, or only a link you send.
3. What a watcher can do while you draw: only watch; a heart; a few words;
   draw back once you finish.
4. What you see of them: nothing, a small count, their faces.
5. Sound: the song under a drawing heard live too ("Draw to it", 6bf).
6. Afterwards: an ordinary drawing in your Studio, yours to release, or
   posted as it ends.
7. BloobToob: live drawing as what it is, or one part of it beside what it
   shows today (6ba's A to D are still open).

WHERE IT GOES IN THE ORDER: the owner's to place (6ay, 48). It stands beside
"Draw to it" (47) and Draw along (24): all three are drawing as something
that happens in time.

## 6bh. The bump: a phone's own tap when the pull is far enough, and what only an App Store app gets (owner, Dec 23: "Why does Bluesky do it then?")

THE OWNER SAID, Dec 23, the evening the pull to refresh went in (each kept as typed). About 8:55 PM, having tried it on the iPhone:

"The reload works.  On Bluesky when you pull far enough to activate it it kinda jolts the phone.  It feels like I bump"

And, told that a web app on an iPhone cannot make that tap:

"Why does Bluesky do it then?  Look up their GitHub to figure out how they do it"

WHAT BLUESKY'S OWN CODE SAYS (github.com/bluesky-social/social-app, read at 3556c05, Dec 23):
- THE PHONE APP'S PULL IS THE IPHONE'S OWN (`src/view/com/util/List.tsx`: React Native's `RefreshControl`, which is
  Apple's built-in control). The bump at the threshold is the iPhone's; Bluesky wrote no code for it.
- ITS OTHER TAPS GO THROUGH APPLE'S HAPTIC ENGINE (`src/lib/haptics/index.ts`, `expo-haptics`: light, medium, heavy,
  selection, success, error), which an App Store app may call and a web page may not. Its own words: "Does
  nothing on web, or when the user has disabled haptics."
- ITS WEBSITE HAS NO PULL TO REFRESH (`src/view/com/util/List.web.tsx`: `refreshing` and `onRefresh` arrive as
  `_unsupportedRefreshing` and `_unsupportedOnRefresh`).

WHAT A WEB APP CAN DO, as far as could be read from here (no iPhone in this box; said to the owner so):
- ANDROID: `navigator.vibrate`, a few milliseconds at the moment the pull becomes far enough. It works.
- AN IPHONE: nothing, today. Safari has no vibration. One workaround lived from iOS 17.4 to 26.4 (a hidden
  switch control, which the phone ticks for when it is flipped; flipped by a script); iOS 26.5 closed it (May
  2026: the tick needs the person's own tap on the switch, and never comes mid-swipe). Read in developers'
  reports and a WebKit bug (285120), not in Apple's own notes, and not tried on a phone.
- LATER, MAYBE, FOR NOTHING: browser makers are discussing a haptics feature for web pages (WebKit's standards
  positions, issue 747). If an iPhone gets it, the pull can use it the same day.

SAID TO THE OWNER, AND THEIRS TO DECIDE:
- A CUE FOR THE EYE where the hand cannot have one. BUILT Dec 24, the owner's "A and yes" (DECISIONS.md, "As
  the pull catches, the ring hops"): A, with the tick. MOCKED, Dec 24: "When the pull catches",
  https://claude.ai/artifact/WqqhHBZDAjCjTCWPb9q12r, with a box to pull by hand: today's ring beside A (one
  tiny hop, the Pad pen's own), B (a pop) and C (the ring begins to turn as it catches, the closest to "Other
  sites just show the reloading when you pull down far enough"). Cal's pick: A. Asked plainly, "Now, A, B or
  C?"; not answered as this is written (DECISIONS.md, "When the pull catches, mocked").
- THE ANDROID TAP. BUILT Dec 24 with the hop, on the owner's "yes" (the second word of "A and yes"). Cal's
  pick had been yes, quietly; asked plainly on the mock's page. Looked up that night: Chrome and Samsung's browser do it once the page has had one tap; Firefox on
  Android makes none.
- BLOOBY AS AN APP STORE APP: a thin shell round what is there, which is how the bump, and whatever else only
  apps get, would come to an iPhone. A real project, and money (Apple's developer fee, 99 dollars a year at
  this writing), so it is the owner's and not begun. Questions before any of it: what else it would give
  (the phone's own share sheet, notifications without the Home Screen step, the App Store's reach) and what
  it would cost every release (review, two builds to keep the same).

## 6bi. The developer audit of Dec 24: fourteen ways a drawing was lost, and its speed notes (owner, Dec 24: "Does this tell you anything new?")

An outside developer's audit of main as it stood on the morning of Dec 24
(d85a44c), the owner's upload that noon: two passes over the Pad's and Flip's
recovery of a drawing (opening a file, a save that fails, two tabs), each
finding with the steps that make it happen, and four speed notes. Its
headline: "Fix recovery before optimizing startup." None of the fourteen was
in the record, and eight of our suites over the same ground were green beside
them. The package is not in the tree (the repository is public); what it
found is in DECISIONS.md, in Cal's words ("The developer audit of Dec 24, its
first fixes", and "its second fixes").

THE FOURTEEN, by the audit's own numbers:

1. ~~**A file that is no drawing's wipes the drawing** (High; the Pad).~~
   **FIXED Dec 24, #1525**: a file is asked what it is before a drawing makes
   way for it (lib/savedrafts.js `fileKind`).
2. ~~**Lines all undone are gone from Redo after a reload** (Medium).~~
   **FIXED Dec 24, #1525.**
3. ~~**A photo switched off is dropped from the restored drawing**
   (Medium).~~ **FIXED Dec 24, #1526** (`photoAttached`; off stays out of
   a post).
4. ~~**An older "Open it" writes over a newer drawing** (High).~~ **FIXED Dec
   24, #1525** (lib/othertab.js `swap`).
5. ~~**A drawing can come back over another tab's photo** (High).~~ **FIXED
   FOR THE PAD** (built Dec 24, night; read cold twice and mended twice,
   Dec 25): each photo, song and wrap's paper has a key of its own in the
   store, which the drawing's copy names. No page deletes bytes: a sweep
   takes what no copy names and no open page holds, and who holds what is
   WRITTEN DOWN beside the slot, never asked (a tab asleep answers nothing).
   The old one keys are moved, never deleted, by the first sweep that sees
   them. A picked file is the drawing's once the editor has taken it, and
   one re-added for the drawing's own record goes on being named as the
   record named it until its own bytes have landed. A paper's key follows
   its bytes, and is named once they have landed; a tab whose drawing waits
   says its own waiting copy again (lib/othertab.js `bytes()` and
   `slot.amend`, lib/draftstore.js `has` and `delIf`, editor_draft.js;
   verify_ownbytes, verify_ownbytes2; DECISIONS.md, "Each drawing's own
   bytes").
   WHAT IT CANNOT MEND: a copy written by the code before names its file by
   name alone, so where its bytes are looked for the same name is the same
   file, as it always was for that code (the second read's fourth).
   STILL OPEN AFTER THE FIX, each older than it and each made final by a
   sweep that takes what nothing names (its third cold read, Dec 25; a pull
   request of their own, read cold in its turn):
   - FIXED Dec 26: **Nothing asks the store again.** The Pad asks the store for a
     drawing's photo and song once, as the page opens. If that one answer
     is late or refused, "Media missing" stays for the whole visit over
     bytes that are kept, and the pill's x, Dismiss, then give them up for
     good. Ask again: after a save, when the page is looked at, before the
     card is believed.
   - FIXED Dec 26: **A paper that did not come back is invisible.** Owed and not found
     has no state: the pill says Saved, the sheet shows no paper, and Save
     draft, a draft opened over it, New then Undo, or a touch of the wrap
     drop it. Say it (the pill), ask again, and let nothing file the
     drawing without it meanwhile.
   - FIXED Dec 26: **Saved, said early**: a draft, a file or Undo opened with a big song
     says Saved at its first save, before its bytes are written.
   - FIXED Dec 29: **the list of where the old one keys went** was written
     whole, so two tabs tidying in the same instant could drop a place, and
     the file it was for went at the next sweep. Each place has a key of its
     own beside the list.
   - A ROLLBACK KEEPS EVERYTHING ONLY WHILE THE PERSON JUST DRAWS under the
     version put back: to that code every keyed photo and song is "asked
     for again", and its own Open it, New then Undo and the pill's x drop
     the record. Known; nothing here mends the old code.
   AND THE STUDIO'S COPY, AND FLIP'S, FOUND DEC 26 reading the mend of the
   first of these again: **FIXED Dec 26** (DECISIONS.md, "Nothing is saved
   over a drawing's own copy while its photo has not come back";
   `verify_studio2.py`, `verify_latestore.py`). WHAT IT LEAVES, an idea: a
   photo this browser has LOST for good (a phone short of room lets go of the
   store and keeps the rest) is still whole in the Studio's copy, and could be
   brought back from there as the piece is opened. Only where it is the same
   photo by its name (one picked since the last keep would be written over by
   the older), so the editors' `pending()` would have to say which.
   AND ONE OLDER STILL, READ DEC 26 AND MADE TO HAPPEN: what the Studio was
   owed did not survive New, and a save still on its way as New was pressed
   put the NEXT drawing over the first. **FIXED Dec 26** (DECISIONS.md, "A
   save tells the piece it was made of"; `lib/tostudio.js`,
   `verify_tostudio.py`). WHAT IT LEAVES: (a) the Studio's own page sends
   nothing: somebody who looks there first finds the piece only once the Pad
   or Flip has opened; it could send what waits itself (each record is whole).
   (b) A save whose ANSWER is lost (it reached us, the signal went) is sent
   again as a second piece; a name made in the browser for each piece would
   end that. ~~(c) A flip whose photo is late as New is pressed waits without it~~
   **FIXED Dec 26, night**: it is filed whole (the keys of its own, below).
   AND TWO OF THEIR OWN (found by the second read and by the first's guess):
   ~~one drawing open in two tabs, New in one, the other closed untouched,
   and the drawing is nowhere~~ **FIXED Dec 25, evening**, on both editors
   (DECISIONS.md, "One drawing open in two tabs"; not by a drawing's own id,
   as first thought: by asking whether anything of it is left in the newest
   copy). ~~And words typed for a post (its title, its caption) are not kept
   by "Open it" in either editor, nor by the Pad's "Keep for later"~~ **FIXED
   Dec 26** (a draft carries them, and no file does; `verify_postwords.py`).
    The first three above: DECISIONS.md, "What the store still owes
   a drawing", Dec 26 (`editor_owed.js`, `verify_ownbytes4.py`).
   ~~THE SAME HOLE IS IN THE THIRD KEEPER, a drawing made over a page~~ **FIXED
   Dec 26** (lib/composekeep.js `see`, `verify_keepdrawing3.py`, `verify_keepdrawing4.py`; DECISIONS.md,
   "One drawing open in two tabs of a post, a comment or a letter").
   FOUND DEC 26 BESIDE THESE, AND NOT MENDED, neither of them a loss: opening
   another draft while a save is on its way files the first twice; and on a
   computer two people share, the next one's Pad opens with the last drawing
   on it, and the back arrow would keep it in their Studio (security's list).
   ~~FLIP HAS THE FAULT TOO~~ **FIXED Dec 26, night** (DECISIONS.md, "Flip writes a photo once, and each flip has its own";
   `lib/ownfile.js`, `lib/wrapbytes.js`, `verify_flipbytes.py`): a key each for
   its photo, its song and its paper, written once, and a save is the slot's
   copy alone. WHAT IT LEAVES, none of it a loss:
   - FIXED Dec 29: **Flip goes on asking the store** for a photo, a song or a
     paper that came late, as the Pad does. WHEN it is asked is one piece for
     both (`lib/othertab.js` again); WHAT is owed stays each editor's own
     (`editor_owed.js`; flip.js `owes`), since each speaks to its own records.
   - The Pad's photo and song could be kept by `lib/ownfile.js` too: its picks
     (a file held aside while the editor looks at it) are what keeps them apart.
   - The record from before is moved and kept for thirty days beside the new
     keys, as the Pad's is: a person's photo twice over, for that long.
6. ~~**"Keep for later" files a thin drawing** (High).~~ **FIXED Dec 24,
   #1526, and whole since the fifth**: the name, the speed, the pauses, the
   loop and the sittings go with it, and its photo, its song and its paper,
   read by the keys the waiting copy names. One from before the keys still
   stays waiting, whole.
7. ~~**"Open it" skips a drawing that is only a photo** (Medium).~~ **FIXED
   Dec 24, #1525.**
8. ~~**Flip: an older "Open it" writes over a newer flip** (High).~~ **FIXED
   Dec 24, #1525** (the same module as 4).
9. ~~**Flip opens a file that holds no page** (High).~~ **FIXED Dec 24,
   #1525.**
10. ~~**The Pad opens two pages as the first alone** (High).~~ **FIXED Dec
    24, #1525**: more than one page is a flip's, whatever the file says.
11. ~~**Two tabs saving one draft of this browser's: the second writes over
    the first** (High).~~ **FIXED Dec 24, #1526** (`local.save` refuses a
    save made over an older copy, as the account's drafts always have, and
    Save keeps both).
12. ~~**Words typed for a post follow a different file** (Medium).~~ **FIXED
    Dec 24, #1525.**
13. ~~**A search for "été" misses "Été"** (Medium).~~ **FIXED Dec 29**
    (DECISIONS.md, "Search puts the accents aside"): every letter is looked
    for in all its forms (`skribl/finding.py`), so the live database's own
    letters, which were never asked about, no longer matter.
14. ~~**A save that failed is called kept** (High).~~ **FIXED Dec 24,
    #1525**: a drawing that opens counts as a change. ~~Its other half: one
    point marked "not a start" outright makes a long drawing unpackable.~~
    **FIXED Dec 25**: the rule leaves a false start out, the packer takes
    one as saying nothing, and the eight places that wrote one (every shape,
    stamp, fill and line of Text's words, both editors) write a start only
    where there is one.

AND ONE OF CAL'S OWN, found reading for 3: ~~Flip: a photo switched off went
out with the post~~ (`buildSharePayload` never asked `photoEnabled`). **FIXED
Dec 24, #1526.**

ITS SPEED NOTES (PERF.md), and where each stands:
- **Skribl's listing asks for each artist on a page, one at a time** (26
  reads where 3 do, with a trial change). NOT TO BE BUILT as it stands: that
  listing is Skribl's own old Gallery page's, kept for old links ("nothing
  new is built for them"); Blooby's own Gallery reads each artist with its
  row. First told to the owner as Blooby's Gallery, and corrected the same
  hour. COUNTED Dec 26, on a practice Blooby, at Blooby's own address: a
  page of fifteen drawings makes 23 reads, newest or Hot, each asked once for
  all of them (one is asked twice, a hundredth of a millisecond), under a
  millisecond together. NOTHING TO GAIN THERE. What Hot costs once there are
  many plays to count is not measured; there is one member. The audit's two
  repeated counts of recent plays in social/gallery.py were not seen (each is
  asked once); its index gains it calls uncertain itself.
- **The editors' files sent as about eight** (the Pad ready a third sooner on
  its rig, and the first thing seen a little later). Our own "eight files" of
  Dec 20, measured with our own rig. The owner, Dec 24, asked again: "Yes,
  stay on drawing first" (18b, above).
- ~~**The Pad's save stutters just under 20,000 points**, where packing begins
  (75 ms against 19 at 4x slower).~~ **FIXED Dec 29**: packed from 4,000, in
  both editors (`SkriblPointPack.FROM`; DECISIONS.md, "Three loose ends of the
  keeping").
- **Hot's reads**: its own word is "profile separately". Counted with the
  Gallery's, above: no more than newest.

AND TO LOOK AT AGAIN, from its follow-ups: the WebM export (a three-page flip
at 4 fps wrote one video block and said it had succeeded, in its loaded run;
not reproduced by it outside that run, and not tried here); the names of art
links and the keyboard on How it works' strip of examples, with a screen
reader.

## 6bj. Signing in the usual way: a code by email beside the passkey (owner, Dec 24: "Can you login the conventional way?") — PARKED by the owner the same morning

THE OWNER SAID, Dec 24 at about 8:00 AM, of the page "Blooby, walked" (kept as typed):

"I like all your ideas.  Can you login the conventional way?  With an email or text confirmation, or passkey?"

And at about 8:15 AM, to the answer below:

"Hold off on the email (and text) stuff for now.  Keep going on the other stuff"

WHERE IT STANDS: today a passkey only, and Blooby keeps nobody's email or
phone number (social/models.py, Person). "Passkeys with a link by email" was
the owner's "all yes" of Nov 10: the passkey half is built, and the email
half has waited since on an email service ("prices compared, asked first").

WHAT WAS ANSWERED (DECISIONS.md, "The owner's yes to the walk's picks",
SIGN-IN, ASKED AND PARKED):
- CAL'S PICK: keep the passkey, and add a six-digit code by email (a code,
  not November's link: it works whichever device the mail is read on); an
  email asked for at joining, and optional; NO TEXT (a bill that grows with
  use and that strangers can run up, phone numbers kept, and the easiest of
  the three to steal).
- WHAT IT COSTS, as looked up on Dec 24 (prices move: look again before
  asking): Resend sends 100 emails a day free and about $20 a month past
  that; Postmark $15 a month for 10,000; Twilio about 6 cents a text. MONEY,
  so the owner's yes before any sign-up.
- NOTHING IS MOCKED OR BUILT. When it is picked up: a mock first (joining
  with an email, the code's screen, what a wrong or a late code says), then
  the service chosen with the owner, then the build. It changes what Blooby
  keeps about a person, so Privacy's words change with it.

## 6bk. Blooby's letters, elsewhere (owner, Dec 26: "maybe we can use them elsewhere later")

THE OWNER, Dec 26, late morning, of the alphabet drawn out of him (kept as typed):

"I love the letters.  Not sure where they go but I love them.  For now can they be a font in the text tool and maybe we can use them elsewhere later"

IN TEXT since that day (`skribl/static/fonts/text-blooby.json`, one file, drawn through the real Pad; its own kind of
lettering, so anything that can load `lib/textlook.js` can write with it). ELSEWHERE, Cal's thoughts, none of them asked for
yet: a gift's card; a Flip's title page; the splash; a first post's hello; an empty place's one line. And a second alphabet
for small words, from his own sign ("blooby." in his handwriting: `docs/brand/wordmark-blooby.svg` has six of its letters). In
a Flip, his o's could blink. Each is mocked before it is built, and only one at a time on a screen: he is the hero of a word,
not a typeface for a page.

## 6bl. On a desk, tabs down the side that open the drawers (owner, Dec 28: "so you can click pen or media or text, etc with ease")

THE OWNER'S OWN IDEA, about 2:10 PM (kept as typed): "One idea I had is on desktop is there should be tabs on the side to open the drawers so you can click pen or media or text, etc with ease.  After this work now, maybe ask some probing questions and do some mocks."

BUILT, the same day (`DECISIONS.md`, "Tabs down the side, mocked" and "The side tabs, built"): Pen, Text, Photo and Music at the window's right side, a press each, one piece with the drawer that is out, in the Pad and Flip; Style, Size and Ink on the words' side. A phone and a small window are as they were.

WHAT IT LEAVES FOR ANOTHER DAY:
- Shape's kinds and Flip's tray of tools are not drawers and have no tab: they rise from the row, and are what is in the hand. If the owner misses them at the side, that is a mock of its own.
- The letter sheet (Your hand) has its own drawers under its canvas, on a desk too.
- How it works' pictures of Photo and music are a phone's, where the button is; on a computer a card says the tab. Filmed on a desk one day, if anybody asks.

## 6bm. A canvas an iPhone lets go of (Cal, Dec 29) — TO LOOK UP, nobody has met it

Once, on Apple's own iPhone (the simulator, the first minute of a cold Mac), the Post sheet's picture came up with no drawing on its paper; the six sheets
after it had it (DECISIONS.md, "Your name, slid where you like as you post"). Its cause is not known. One way it could be is real on a phone too: a canvas's
ink is kept by a part of the system apart from the page, and when that part is ended (an app left waiting in the background is where to look first) the canvas
comes back empty. The Pad does nothing about it: no line of it listens for `contextlost` or `contextrestored`, or looks at its canvas as the app comes back. NO
DRAWING IS LOST BY IT: the lines are kept apart from the canvas, so what would be wrong is the picture, on the screen and on a post made then.
FIRST, look up what WebKit does and says (which events, since when), and ask the lab's iPhone: the Pad with a drawing on it, the app put away for minutes, and
back. Then, if it is so: the drawing laid in again from its lines as it comes back.

## 6bn. The big menus, clustered (owner, Dec 29: "Some of the menus are huge, can they be more manageable?") — BUILT Dec 29 (DECISIONS.md, "The big menus, made small" and "The Post sheet, five buttons, built")

THE OWNER, about 8:10 AM: "Some of the menus are huge, can they be more manageable?  Like menu with submenu categories, so it more organized and things are more easily reachable.  Make sense?  If not, don't change, but if you can cluster things it might help.  Take your time and queue the idea according to whether it should occur down the road (in a new session)".
CAL'S VIEW, SAID BACK TO THEM: it makes sense, and it is drawn before anything is built.

MEASURED THAT MORNING on their phone (402 by 812), as the owner sees each:
- **Settings: 3,514px, 4.3 screens, 37 things to press**, eleven cards in one list. The tallest: Watching 776 (the owner's own switches are in it), New posts start as 526, Signing out 474 (every device signed in on), Your passkeys 387.
- **The Post sheet, for a drawing with words: 1,135px in 800**, so 335 are out of sight as it opens, and 6 of its 17 things (Flip's: 1,022). It grew by How it comes (Dec 29); the owner posts from it every day.
- The Pad's ⋯: 702px, 13 things, nothing out of sight. Flip's Tune: 626px, 24 things. A post's ⋯ on Home: 599px, 8 rows. The site's ☰: 464px, 7 rows.
So the two that are huge are Settings and the Post sheet; the others fit. ASK THE OWNER WHICH THEY MEANT, in a line, with those two as the default.

WAYS TO DRAW IT (light and dark, phone and desk, "now" beside each):
A. SETTINGS AS A SHORT LIST OF PLACES, each a row that says what it is now ("Theme · System", "Notifications · On", "New posts · Everyone can draw back", "Signed in · 2 devices") and opens its own page, the arrow going back to the list: one screen in place of four. The Pad's ⋯ does this already (Settings and Tune are pages of it), so it is one pattern and not a new one. Cal's pick for Settings.
B. THE POST SHEET WITH ITS CHOICES FOLDED TO A LINE EACH, saying what is chosen ("Its words · Go with it, in ink", "Wrap · The finished drawing", "Plays · Once, as drawn"), one opened at a time where it stands. Everything stays on the one sheet, and Post is never a scroll away. Cal's pick for Post.
C. Headings over groups, nothing hidden: the least change, and still as long.

WHAT IT MUST KEEP (the owner's words, docs/MISSION.md): "exact control, not buttons that decide for me": a control is never taken away, only put where it belongs; "never stranded": every page of a menu has its arrow; "never busy"; words that follow what the person does; and what somebody changes often is not put a tap further away without saying so (count the taps, now and then, for the five things done most).

## 6bo. A drawing that does something when it is touched, and four smaller ideas (Cal, Dec 31; asked for by the owner)

The owner, Dec 31, 1:00 PM: "When you are done, if you're not working on anything, we should clean and tidy and start a fresh session with the shelf, or any creative ideas you had while looking over the app"

Cal's, from the day Blinks was made. The first was shown on Dec 31 and is on the
shelf; none of the others is drawn yet, and none is promised.
Each is shown before anything is built, as anything else is.

1. ON THE SHELF (the owner, Dec 31, about 4:03 PM: "leave the touch on the
   shelf"; DECISIONS.md, "A drawing that does something while it is touched"),
   whole, and not to be offered again unless they bring it up.
   A DRAWING THAT DOES SOMETHING WHEN IT IS TOUCHED (Cal's pick of the five).
   You finish a drawing, and then draw once more, right over it, what it does
   under a finger: the cat opens its eyes, a light comes on in the window, the
   balloon goes. Whoever is watching keeps a finger on it and it happens; they
   lift it, and it goes back. FOUND MAKING BLINKS, whose snail pulls in its
   horns: the whole of the making is there (`lib/faceframe.js` `under()` finds
   what goes under a new line, `lib/faceblink.js` shows the other drawing for a
   moment and puts the first back dot for dot), and it asks nobody to learn to
   animate. A tap on a drawing pauses it, and a finger kept on one does nothing
   today, so the way in is free. IT COULD BE A DRAW-BACK TOO: what somebody
   answers you with is what your own drawing does when it is touched.
   TO THINK THROUGH: how anybody knows it can be touched (it might do it once
   by itself as its replay ends, as a face blinks); a mouse, which has no
   finger to keep there; small pictures, which stay still; a screen reader, to
   whom it has to be said in words.
2. THEIR FACE LISTENS. While a drawing's own song plays, its maker's face
   beside their name shuts its eyes, and opens them as the song ends: their own
   drawn eyes, for whoever has let their face blink. (Small faces keep still
   everywhere, by rule; this would be the one that does not.)
3. DRAW THEM A HELLO. A new person's page has two thirds of a phone's screen
   with one line on it ("No posts from Theo yet."). The one quiet thing to do
   there could be a letter: draw them a hello, which only they see.
4. THE BLINK, SHOWN AS IT IS FINISHED. In Let it blink, once your lines are
   drawn, the face opens and shuts its eyes once by itself, before you keep it.
5. A LINE BEGUN TOO SOON IS KEPT. BUILT Dec 31 (DECISIONS.md, "The pen is
   there as soon as the paper is"), and more than kept: it is drawn, as it is
   drawn, from the first moment there is a paper. It was written here that the
   paper is there half a second before its pen; measured, it was one on a quick
   phone, two on an ordinary one, four and more on a slow line.

## 6bp. Beside the drawing or underneath it, on a computer (the owner, Dec 31, evening)

THE OWNER, Dec 31, about 7:09 PM (kept on one line, as typed):
"Idea to add: shouldn't you be able to toggle between side menu or underneath menu on desktop."

WHICH ONES: the tabs down a computer's side that open the drawers (Pen, Text,
Photo and Music; on the words' side Style, Size and Ink; 6bl, the owner's own idea
of Dec 28), or the same ones in the row under the drawing, as on a phone. CAL'S
VIEW, yes. HALF OF IT IS THERE: where a computer's window has no room for a drawer
beside the drawing, the row underneath has them already (`lib/chromefit.js`
tabs, said on the page as `side-tabs-on` before anything paints), so what is
missing is somebody's own pick, kept on that computer and asked in that same one
place. TO SHOW FIRST, with pictures: where the switch stands (Cal's pick: in the
⋯, beside what else is about the page's look, and nothing new on the bar); what
it is called; where a drawer opens when it comes from underneath; and both
editors, light and dark, on a wide window and one that is only just wide enough.

MOCKED, AND WAITING FOR THEIR YES (Jan 1, 1:08 PM: https://claude.ai/artifact/3gCGuY8rXd8g5gvuxs7ius; how it was made, `harness/lab/side-or-under` on
`cal/lab-iphone-engine`). What the pictures say, each of them Cal's pick until the owner's:
- UNDERNEATH IS A PRESS EACH, AS AT THE SIDE: Text by Shape, and an icon each for Photo and Music. (The row a small window has now keeps Text behind
  Shape, and Photo and Music on one button: that is what the tabs were made to mend.) It wants 740px and the Pad gives its row 694, so it is given the room.
- A DRAWER OPENS BESIDE THE DRAWING EITHER WAY, with its own arrow where there are no tabs, as a window with no room for them has it today. Under the row, as on
  a phone, it pushes a third of the drawing off a computer's screen: shown, and said to be no.
- THE WORDS' SIDE, Style, Size and Ink, goes along.
- PICKED in the three dots' Settings, under Theme: Tabs, "Pen, Text, Photo, Music", Side or Underneath. Only where a computer has room for the tabs. Kept on
  that computer, and asked before anything paints.
- Flip has all of it. A phone, and a small window, are as they were.

## 6bq. Each song kept once (the owner's "Yes", Jan 1, about 8:55 AM)

THE QUESTION THEY SAID YES TO, as it was put at 8:51 AM: "Each song kept once, if you say yes. Music is the biggest thing in your database, 219 of 362 MB, and today the same song under three drawings is kept three times. My answer is yes." and "Shall I make Blooby keep each song once, right after drawing back on a Bloob?" WHERE IT CAME FROM: their own picture of the Room card, 7:16 AM: 75 drawings with music 219 MB; other drawings and photos 105; pictures for Home and the Gallery 15; drafts 6.4; everything else 16; six people, fifty drawings posted. (Seventy-five with a song and fifty posted: the rest are versions before a change, and drawings that are in no post, which is where the copies are.)

1. THE FIRST HALF IS IN (#1674, Jan 1, 3:52 PM; DECISIONS.md, "Each song kept once: somewhere to keep it"): a table, a row a song, named by what is in it; the way in and out of it; who may hear one; and every drawing handed out as it always was, its song in it, wherever that is kept. NOTHING IS PUT THERE YET. It is the version the second half can go back to, and it should be live for a while (a day) first.

   READ COLD THREE TIMES BEFORE IT WENT IN (Jan 1, 10:04 to 10:46 and 11:19 to 11:57 AM, and 2:52 to 3:04 PM, which found no way to lose a song; whole, with the crowds that showed each thing, in `harness/lab/songs-coldread` on `cal/lab-iphone-engine`). Nine things, and then five that the first mends had brought in, the worst of them a saved change lost. MENDED THE SAME AFTERNOON, each with a row that makes it happen and a break. What half of them came to is no song's matter and had been live since December, so it went in ahead, by itself: DECISIONS.md, "Two tabs, one post". HOW THIS HALF IS NOW:
   a. ONE ORDER, EVERYWHERE: THE POST'S ROW, THE DRAWING'S (its newest version before the earlier ones: `deletion.hold_newest`), AND THEN SONGS, BY THEIR NAMES. A Flip's several songs are put in the order of their names (`externalise_payload`), not of its pages.
   b. WHETHER ANYBODY STILL HAS A SONG IS ASKED ONCE THE DELETION IS IN, on a connection of its own (`DatabaseStore.let_go`, `collect`), and not in the middle of it. Nobody has anything in hand there that somebody else could want, so nobody is waited for and nobody refused; and whoever is the last to let go sees that they are. (It was asked three ways in one day: waiting, two people stopped each other; passing by, two at once each saw the other's. Both were asked too early.) What it can leave, where the server stops in that moment or the post that had the song in hand comes to nothing, goes with the next that is let go, an hour on.
   c. A post that comes to nothing (two at once under one Idempotency-Key: the 409) leaves nothing: its songs are put in the savepoint it is made in.
   d. HOW MANY PLACES NAME ONE SONG IS COUNTED IN BYTES before a change is kept (`_weigh_carried`): a hundred pages that name one of three megabytes are three hundred, which a post could never have been.
   e. `skribl.mediareport` says they are in this database; a sweep asks the store (`collect`), and not its own way.
   IN THE SECOND (`cal/songs-in`), built too:
   f. `put_away` takes its row as a change does, and waits a twentieth of a second and no more: it never meets a play being counted.
   g. THE BUTTON KEEPS EACH DRAWING BY ITSELF: one at a time, with the host's own commit between (`social/running.py`), and one somebody has in hand is passed by.
   h. A song is stripped of its own details before it is moved, as a post's is (`strip_payload`).
   i. ONE ODD DRAWING IS ITS OWN AFFAIR: whatever goes wrong in it leaves it as it was and the others go on; a kind of sound that could not be read back (`_EXT`) is not moved; and what can't be moved isn't counted as still to go.
   j. THE ROOM CAN BE GIVEN BACK WHENEVER THERE IS ROOM TO GIVE: the line stands while there is a song inside or some tens of megabytes empty (`room.py` says how much), and not only in the moment after the last one.
   k. NEVER BACK PAST THE FIRST HALF once a song is in the table: an older version plays it silent, and a change saved there loses it. To be said in INTEGRATION and in every handoff until it is history.
   DONE IN IT SINCE: the first half's mends merged in (the line in `drop_media` that took the drawing's row again is out), and two rows: a play answered 302 in its crowd, and one counted from an address of its own beside a change that brings another song.
   STILL TO DO IN IT, in order: the handoff of Jan 1, afternoon, has the list.

2. THE SECOND HALF. New songs go there: one word, `SKRIBL_SONGS_ONCE`'s default in `app.py`. THE WHOLE BATTERY IS RUN WITH IT ON, which is its check, and it is rehearsed both ways (`harness/tools/rehearse.py`) and read cold, as a change to where what people made lives is (WORKING-AGREEMENTS).
   AND THE OLDER ONES, which are the 219 MB. Nothing is moved in a migration (v309's lesson: `Procfile` runs it before the server starts), and the live site has no other way in. Cal's pick, in two parts: a drawing whose song is still in it has it moved the first time somebody plays it, as its colors are kept the first time it is in hand (`routes.py`, "THE COLORS IT IS DRAWN IN"); and the rest by a button on the owner's own Room card that says how many are left and what it has just done. SHOWN FIRST, in pictures. Two people may play one in the same moment: in a savepoint, and the second finds it done.
   TO BE SAID TO THE OWNER BEFORE THEY PRESS IT: THE BIG NUMBER MAY NOT GO DOWN. PostgreSQL keeps the room it has been given and fills it again, so 362 MB stops growing; it shrinks only when the table is written anew (`VACUUM FULL`, which holds it for some seconds, and could be the button's last step at a quiet hour).

3. THEN THE QUICKER WAY TO WATCH, which may be worth more than the room, and is theirs to say yes to. Today nothing of a drawing with a song is there until all three megabytes of it are: for Play, for Draw back's faint lines, for an edit. Handed the song's ADDRESS (`/media/<key>`, which answers already: asked about at every play and sent once, a piece of it where a piece is asked for), a player would have the lines at once and the song beside them. What it takes, read off the code: both players ask with `fetch(music.data)` (`inlineplayer.js` startAudio, `app.js` loadSkribl), so an address plays; but the link's page would start silent if Play is pressed before the song has come, Flip takes only data for its song (`flip.js` musicData), a gift's tune too (`lib/wrappaper.js`), and a .skribl somebody saves must have the sound in it. So: the two players are handed an address, and wait for the song or not (the owner's to say, with a film of each), and every editor goes on being handed the sound (`?for=edit`, `?for=wrap`). MEASURE FIRST, on a phone's signal, and give them the numbers.

WHAT IS LEFT TO ASK OF IT, each to be made to happen before it is believed: old code and new at once, for the minute of a deploy; a song over the size a statement may be; and photos, which are the next biggest (with the drawings they are on, 105 MB), and a question of their own.

## 6br. The screen stays on while a drawing plays (the owner, Jan 1, 3:39 PM) — BUILT Jan 1 (DECISIONS.md, "The screen stays on while a drawing plays")

THEIR WORDS: "Is there a way to make sure the phone doesn't dim while it's drawing?"

ANSWERED AT 3:45 PM: yes; and asked, in these words: "Shall I keep the screen on while a drawing plays, and let go the moment it ends or is paused?" THEIR YES, 4:24 PM: "Yes (but what is the video you're talking about)".

WHAT IS SO (looked up before it was said). A phone left alone dims in half a minute, unless it is asked not to: `navigator.wakeLock.request('screen')`. In Safari since iOS 16.4, and in an app on the Home Screen since 18.4 (read in a search's words of WebKit's ticket 254545; the ticket itself can't be reached from here). WebKit's own code (Modules/screen-wake-lock/WakeLock.cpp) gives it where the page has just been tapped, or has been given it once since it was opened; never to a page that is hidden; it says nothing of low power. Let go of by itself as the page is hidden, and asked for again by nobody. BLOOBY HAS IT ALREADY in one place: while a video is made (`lib/videopage.js`).

CAL'S PICK. Wherever a drawing plays: a post on Home, its page, a profile, the full-screen feed, a drawing's own link, a draw-back playing both, and the Pad's and Flip's own replay. Asked for as it begins to play; let go of as it ends, is paused, goes out of sight or its page is left; asked again when the page is looked at again and it is still playing. Nothing said where a phone refuses. NOT WHILE SOMEBODY DRAWS: their finger keeps it awake, and a page left open on a table should go dark. One small thing both players ask, in a file that comes with the first Play and not with the first open, which has no room (`verify_player_isolation`, `verify_jsstrip`, `verify_seam`, `verify_inline`).

CHECKED BY: a stand-in for the phone's own that counts what is asked and what is let go: one asked for at Play, none held at the end, at Pause, with the page hidden, after leaving, and with two drawings one after the other; and one that refuses. ONLY A PHONE SHOWS THAT IT DOESN'T DIM: theirs, with something longer than half a minute.

WHAT THE BUILDING ADDED TO THE PICK. One that goes round lets go ten minutes after the last touch, or a phone on a table would stay lit until it was flat. Where a drawing plays by itself (a post's own page, BloobToob) an iPhone gives it at the page's first touch and not before: the tap that opened the page was another page's, and WebKit doesn't carry it over (only for a page opened again: LocalDOMWindow.cpp, `carryOverStickyActivationFromPreviousWindow`). IF THAT IS EVER FELT: nothing a page can do gets round it (a video keeps a phone awake only if it sounds, and one that sounds wants a touch too: HTMLMediaElement.cpp, MediaElementSession.cpp); an app of its own could (6bh).

## 6bs. People draw to one song, each their part of it (the owner, Jan 1, 4:43 PM)

THE OWNER (kept on one line, as typed):
"Idea: I want to do a thing where people draw to a beat, or loop, or song.  Like a video through each user drawing over the tunes.  Maybe a sync'd canvas/screen with music thing.  If I uploaded a song, could you make a vibe skribl in time with the beat and have the colors fit the tone?  As a sample?"

AND AT 5:22 PM, to Cal's first answer, which had gone straight to many hands (on one line, as typed):
"Right now the idea would be per user, but eventually be cooperative"

AND AT 5:39 PM (on one line, as typed):
"I need to think about the drawing to the beat video thing a lot more.  There are a lot of variables"

SO IT RESTS, THE WHOLE OF IT, UNTIL THEY BRING IT BACK: no sample is made and none of its questions is asked again, the one below about the song waiting with them (it was taken back the same minute). What follows is what it stood at, for the day they do.

IN THIS ORDER, as it stood: first ONE PERSON AND A SONG, drawing to it as it plays, and what comes out is theirs: a music video made by hand. That is DRAW TO IT (6bf), which they liked on Dec 22 and wanted refined first ("Also for later, I like this idea, but we need to refine it"): today a loop can play while you draw, and the Pad doesn't remember where in the song each line fell. ITS QUESTIONS ARE ASKED ONE AT A TIME, with the sample beside them. THE FIRST, asked Jan 1 in the same answer: when you stop to think, does the song wait for you, or go on without you? (Cal's answer: it waits. It goes on for a moment after your pen lifts, and then stands still, and your pen brings it back on the beat. A song is three minutes and a drawing can be thirty.) Everything cooperative below stands on it.

CAL'S READING of the rest, until the owner says otherwise. One song and many hands: each hears their stretch of it and draws to it, and played one after the other it is one video by everybody, the song never stopping. TWO SHAPES OF IT, for later:
1. PASSED ALONG. Somebody posts a song with the first stretch drawn; whoever is next hears theirs, draws to it, and hands it on. It stands on what there is: Draw back (answers that play one after the other), a whole song under a drawing (6bf), lines that land on the beat (`lib/musicfit.js`, `lib/musicears.js`), a video of it all (`lib/videopage.js`), and the songs kept once (6bq), so a song ten people draw to is in the database one time. It is also what 6bf left "for later", more than one drawing under one song; and it wants DRAW TO IT (6bf), which the owner liked and wanted to refine: the Pad remembering where in the song each line fell.
2. ALL AT ONCE, one canvas on everybody's screen in time with the music. It wants what 6bg (Draw live) does: a connection that stays open.
TO BE ASKED, one at a time, once the sample has been seen: how long a stretch is (bars, and who says); whether a stretch is drawn over the one before it or on a clean paper; what happens where nobody takes the next; who can join.

THE SAMPLE THEY ASKED FOR comes first: a song of theirs, drawn in the real Pad (WORKING-AGREEMENTS, "What good looks like in a replay"), its lines on its beats, its colors from how it sounds (loud and quiet, bright and dark, its key). NOT MADE until the song is here.

## 6bt. The player, made of the drawing itself (the owner, Jan 1, 6:33 PM) — BUILT, THE QUIET ONE (their "I like the quiet player.", 8:35 PM)

THE OWNER (each kept on one line, as typed). With a picture of "Skribl Kitty" in full screen, on purple, at 6:31:
"Not sure the light shadow on the text looks great?  You?"
Then, one after the other as it was being drawn:
"What creative alternatives can you think of?"
"The player needs to be signature"
"Show me them working"
And of the three, working (7:14 PM):
"Hmm.. they seem gimmicky, but I like the ideas."
And to Cal's quiet one, told in words and not yet drawn ("Should the new session start with the quiet player?"):
"Yes, start with the quiet player"

THEN IT WAS MADE, pressed in the iPhone's engine and on Apple's own iPhone, and given to them at about 8:25 PM ("The quiet player", https://claude.ai/artifact/7euVw5xkRe3zpEM633XNFj: ten drawings one after the other, each to press, beside today's; a phone and a computer):
"I like the quiet player."
And to "press the real one first, or straight in when it's green?" (8:38 PM):
"I'm the only user"
Cal's reading, told them: straight in once its checks are green, and they press it on Blooby itself.

BUILT, Jan 1, evening: `lib/ownink.js`, `ownink.css`, `harness/verify_ownink.py`; START-HERE's row by its name; DECISIONS.md, "The quiet player, built", which says how each thing below was settled. Every full screen wears it: a post's, a link's, the Gallery's and the Library's, the Pad's and Flip's. A post's own small line was not in it, and is quiet too since Jan 2 (below).

THE IDEA THEY LIKED: the player is made of the drawing, its own ink on its own paper, and so no two are alike and none needs a light behind its words. WHAT WAS TOO MUCH, in Cal's reading, said to them and not yet answered word by word: an ink blot for a Play button, a dot running over the drawing, and a scribble under it the whole time. What is met every day is quiet (WORKING-AGREEMENTS, by that name; they said it of the pen that writes the words, Dec 31: "I like it quieter").

THE QUIET ONE, as it was told to them:
- THE INK AND THE PAPER ARE THE DRAWING'S. Words, line and buttons in its own ink, as deep or as pale as its own paper needs to read (4.5:1, as painted). No light behind anything, no glass, no fog. Where lines of the drawing run under a word, a gap in the paper's own color (that was A on "Light around the words").
- THE LINE IS PLAIN AND THIN. Touched, it opens into the hand's own movement, written as far as the finger has come; let go, it closes into the plain one. Nothing of it is there unasked. Under Reduce Motion it is there or not there, and nothing glides.
- PLAY IS A PLAIN BUTTON.

HOW IT IS SHOWN, and this was promised: on a real post, beside today's; then TEN IN A ROW, ten drawings one after the other, so that they can tell whether it is still nice at the tenth. On their phone (`harness/tools/ownphone.py`) and a computer, light and dark, and pressed in the iPhone's engine first.

A FIRST DRAFT OF IT STANDS (7:35 PM, and the owner has not seen it): `harness/lab/sign/quiet` on `cal/lab-iphone-engine`, ten drawings in full screen one after the other, each with its own ink on its own paper, the plain line that opens under a finger, and all of it stepping back while it plays. Pressed here, and sent to the iPhone's engine (`[webkit-quiet]`, `[iphone-quiet]`: what they said is in that branch's newest run). Its README says what is not in it yet. It is a place to begin and nothing is settled by it.

WHAT WAS TO SETTLE BEFORE IT WAS SHOWN (each answered in DECISIONS.md):
- NOTHING IS LOST. Today's has: from the start, Play, again and again, sound, the whole screen and out of it, both times, "Drawn in 6 min", "watching at ½×" with every speed, who drew it, and a draw-back where it is a post. The pages above left sound and the way out off, and the quiet one may not.
- TODAY'S LINE IS THE DRAWING'S SHAPE ALREADY (`lib/replayline.js` `scrub`: how much was drawn, when), which the owner chose. So it is today's own bars that go quiet or are kept: show which, and say it.
- A FLIP is pages and not one hand: what its line opens into is its pages' own movement, or stays today's. Mock one.
- A PHOTO, or paper with a pattern, and ink in many colors, or too pale for its own paper: whose ink is it then? The drawing's commonest that reads, or the paper's own dark or light.
- A LONG ONE: an hour's hand in 350px is a thicket. Try one of 47 minutes.
- ONE PLACE MAKES THEM ALL: the link page's, the Gallery's, the Library's and a post's full screen are `lib/fullbar.js` `band()` with `styles.css`'s rules (`fullband.css`, `player.css` and `postfull.css` are made from them: `harness/tools/cssgraph.py`), their colors `lib/smartfade.js`'s, the light itself two rules for `.t-dark` and `.t-light` in `styles.css`. The Pad's and Flip's full screens read the same colors. A post's own small line on Home is another thing and is not in this. Each of those files has a weight it may not go over, and the record of Nov 16 to 23 says why the light is there: words that could be read on any drawing. Measure that first and last.

AND UNDER A POST, Jan 2. The owner, 4:36 AM, with a picture of Home on their phone: "Also the player?  Should it stay the same or get quiet?"; 4:47: "Ok on the player"; of a picture of the whole screen, and of Home's with its bars: "Are the player controls on the canvas here?" and "They're not on the canvas here?"; "It's nice to have the touch area so big for dragging the bar though.  Does it stay same size?"; and with it to press, beside today's and one that stood on the drawing ("Home’s quiet player", https://claude.ai/artifact/AMtQRRyBNCRFR7CEX3rhar): "The president progress bar is weird when you toggle theme" (it was: mended), and then, 5:55 AM: "Player looks better calmer I think". Cal's reading, told them: a yes to the one under the drawing, straight in once its checks are green. BUILT the same morning, for every place a drawing is: `lib/quietline.js`; DECISIONS.md, "A post's line, quiet".

THE PAGES (private to the owner): "Light around the words", A and B, https://claude.ai/artifact/TecFUQCL4XgZcU4VBfpEa9; "A signature player", the three drawn, https://claude.ai/artifact/JeUgg4h8yYdNn7uWLfL9Ud; "Signature player, working", the three to press, https://claude.ai/artifact/HKkipTV8FiRGZga6e5CoMe. How they were made is in `harness/lab/sign` on `cal/lab-iphone-engine`: the line from a hand's movement (`unroll` in `loops.py`, `sign()` in `index.html`), three drawings performed by a hand's own rules (`data3.py`), a post and a player to stand them on (`mock.py`), and what presses the page in the iPhone's engine (`press.py`, `[webkit-sign]` in the commit's message; `[iphone-sign]` for Apple's own pictures).

## 6bu. Words turned, stretched and bent on the drawing, before they are written (the owner, Jan 2, morning) — THE FIRST NEW THING OF THE NEXT SESSION

THE OWNER (as typed): "Do we need a more powerful text editor, or are we good?  A friend says there's good ideas with Konva.js+opentype, fabric.js, or paper.js". Cal's answer: good, and our own Text kept; those move boxes of type about, and none of them knows how a hand writes a letter, so words would appear where ours write themselves. (WEIGHED the same morning, each library's own file made small, as it is sent: Konva 10.14 59 KB and opentype.js 2.0 69, Fabric 7.4 92, Paper.js 0.17 105 to 119; the first two together 447 KB unpacked, where all the Pad asks for before it can be drawn on is 520.) Two ideas of theirs are worth making with our own pen. The owner then brought their friend's word on it, which agrees, and says how each could be made; and asked: "Next session or two from now we can work on it?" Yes, told them: first thing in the next one, as a page to press before anything is built.

1. TURN AND STRETCH THEM, FIRST. Two fingers on the words while they are still a preview, a corner to pull with a mouse. The friend's way, and it fits: the distance between two fingers and the angle of them, put on the points themselves before they are kept, so that what is written is strokes as ever and the player, a post and every file need know nothing of it.
2. BEND THEM ALONG A LINE YOU DRAW, over a hill or round a sun: each letter stands on the line where its own place along it falls, upright to it, and is written there.
3. A NEW LINE WHERE YOU WANT ONE. Today Text has one row to type in and wraps by itself (`lib/textwrite.js` `wrap`).
4. THE FRIEND'S LAST, to be looked at and not promised: the hand going slower round a tight bend, a slant that follows.

TO SETTLE ON THE PAGE, each with what the record already says:
- THE PEN'S LINE DOES NOT GROW WITH THE LETTERS: Size and Thickness are two sliders, by the owner's own pick (6ab, 8). Stretched with two fingers, the letters grow and the line is what Thickness says; the Size tile then says the size they are.
- HONEST TIME (`lib/textwrite.js`): a letter is written at the pace it was drawn in. Turned, stretched or bent, its timing is untouched. Anything that changes it (4) is shown beside one that does not.
- EXACT CONTROL, NOT BUTTONS THAT DECIDE: a turn has its number too, in its own tile, beside Size; and a way back to level.
- ONE FINGER STILL DRAGS, and only a drag moves them; the drawer steps aside as it does now. Two fingers on the Pad zoom the page where nothing else is asked of them: on the words, the words have them.
- A LETTER WHOLE, OR BENT WITH THE LINE. The friend's way bends each point by its own place along the line (its x is how far along, its y how far off it), which keeps Script's joined letters joined; a letter stood whole on the line keeps its own shape, as Print's would want. Both are on the page, in all five kinds of letters.
- A tight bend crowds the feet of the letters or spreads their heads: how tight a line may be, and what it does past that.
- A letter is not mirrored by a stretch that goes through nothing, and no smaller than can be read.
- Skribl's letters, yours, Print, Script, and Blooby's, which bring inks and an outline of their own: all five. And a Bloob's words on the paper's back (`lib/bloobside.js`) are laid out by the same file: theirs or not, say which.
- PAD AND FLIP alike: one module, both editors.

WHERE IT GOES IN (read on Jan 2, nothing built). `makePlan` in `lib/textwrite.js` hands back the words as strokes, each point with its time and measured FROM THE MIDDLE OF THEIR BOX; `anchor` says where that middle stands, and `write` adds the two. So a turn is one small sum on the plan's points, the same for the preview and for what is kept, and what a finger takes hold of (the box, asked level today) turns with it. A stretch is Size itself, asked for by two fingers, so the line's thickness is left alone; BUT THE LINES HOLD THE BREAKS THEY HAD while it lasts, for `wrap` asks the width anew at every size and a word would hop from one line to the next under the fingers. It takes lines laid out by somebody else already (`laid`, as `lib/bloob.js` hands them over), which is how letters can stand on a line that was drawn. `clean` makes a new line a space: that is where a line break of theirs begins.

## 6bv. The songs' button (each song kept once): what its eighth cold reading found, and how it is to be mended (Jan 2, morning)

WHERE IT IS: `cal/songs-in` at c35d9f2ac, pushed, not merged and not on Blooby. Eight cold readings; the eighth lost nothing anybody made. It is read cold again after every mend UNTIL A READING FINDS NOTHING, then the whole battery on the branch, its pull request, and in NO EARLIER THAN 3:52 PM MST on Jan 2 (Jan 1's order). Then the owner is told: Running Blooby's Room card, "Older songs", Keep once.

WHAT THE EIGHTH FOUND
1. IT STOPS A SMALL SERVER. At a drawing of about 200,000 points with a song in it, while others play long ones, the web (512 MB) or the database (256) runs out: `put_away` fetches it, takes it apart and writes it again, whole.
2. EVERYBODY WAITS A LITTLE while it works: `closes()` after each drawing. Home 0.8 to 1.0 s, where it is 0.5 to 0.6 without that and 0.1 at rest.
3. A LOCKED PHONE stops the page's own clock (`running.js`), and the page does not say so.
4. FOUR BREAKS NO ROW SAW: the turn's lock not let go of by a go that failed; only the first song's letters checked; `size + 1` made `size`; a "no table" answer remembered.
5. SENTENCES NOT SO: INTEGRATION.md at its 2943, 3012, 3018 and 3021; `room.py` at 65 and 186; `running.py` at 290; `storage.py` at 802; `running.js` at 56 ("Every song is kept once": a Studio draft holds its own copy) and its "goes on by itself"; `running.html` at 111 ("Gone for good").

WEIGHED (one PostgreSQL process, a drawing of 200,000 points and a song of 3 MB, 19 MB as text): read as a play reads it 40 MB, and 3 after; read by way of `::text` 76; written again on the same connection 84, and 58 HELD after; written without its song on a connection of its own 59, and 50 held until it is closed; done inside the database with `overlay` 130, and 112 held; its song alone by its path 62.

SO: MOVE THE SONG WITH THE DRAWING AS TEXT, NEVER TAKEN APART.
- One connection of its own for each go (the host's `commit` first), closed at the go's end, and a new one before and after any text over about 4 MB. Read and written on different ones.
- Read the raw text with no lock (psycopg `set_json_loads(bytes)` on that cursor; psycopg2 `register_default_json`), and its `xmin`. Cut every `"data:...` string out to a marker; read what is left, keeping only music, data, frames and what is never kept; ask `_iter_media_items` which markers are songs.
- Put the song by first, in a write of its own. Then the drawing: `UPDATE ... WHERE id = ... AND xmin = what it was` (SQLite: `payload_json = what it was`), and no more than 50 ms of waiting for its row. Somebody saved it meanwhile: nothing is written, and it is met again.
- A wake lock on the Room card, and words for a phone that was locked.
- Then the eighth reader's own small servers again (on `cal/lab-iphone-engine`, harness/lab/songs), a row for each of the four, the sentences, and a ninth reading.

WHAT ELSE IT RUNS BEFORE IT GOES IN: every suite of its own with `DATABASE_URL` at a PostgreSQL, `verify_atonce` there too, `verify_audiostate`, `verify_mediameta`, `verify_postgres`, `verify_socialdrawback`, `verify_hostseams`, `verify_docs`, the gate, and `harness/tools/rehearse.py locked`.

## 7. The honest state

The tool is good. It is better than it needs to be for a demo and not yet enough
for a platform. The engineering is unusually well tested for a project this size
— the assertion and suite totals are in `harness/RELEASE.md`, generated by the
run rather than typed here, because the three numbers this sentence used to
carry went stale by a factor of four and said so with total confidence — plus a
PostgreSQL concurrency suite that runs four gunicorn workers and proves the
rate limiter admits exactly its quota under twelve simultaneous posts.

What it does not have is users. That is not an engineering problem, and no
amount of further polish will solve it.

The next real milestone is not a version number. It is the first person who is
not you making something with it and sending you the link.
