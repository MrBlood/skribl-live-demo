# Blooby · 29 ideas for discussion

These 29 proposals follow the release review. The first five retain the original brainstorming order. Potential and difficulty are subjective estimates. The other 24 are grouped by theme. None changes the priority of the 18 release and product tickets.

## Five to explore first

| Rank | Idea | Potential | Difficulty |
|---|---|---|---|
| 1 | Finish My Drawing | Extremely high | Medium |
| 2 | Drawing family trees | Extremely high | Medium to high |
| 3 | Daily Draw | Very high | Low to medium |
| 4 | Hand-drawn reactions | Very high | Medium |
| 5 | Draw Together | Extremely high | Very high |

## Why start with Finish My Drawing?

Three simple marks give someone an easy first move. The surprise comes from seeing how far apart the answers can be. Each finished piece gives another person a way into the activity.

**Start with three marks**  
An artist draws three purple lines in Pad, turns on “Finish my drawing” and chooses who can answer. The invitation previews exactly what other people will start with.

**Give everyone the same starting point**  
Each person gets a fresh copy. Keep the starter visible and protect it from accidental erasing. Let people draw before seeing other answers if they want a surprise.

**Make the reveal worth sharing**  
Show a credited gallery under the starter. Tap a dog, a mountain range or a dragon to replay it from the original three lines. Let each contributor share their own version with a link back.

**Let someone start the next round**  
Offer “Start your own” on a blank Pad. Reusing another person’s finished drawing needs separate permission. Consider animated Flip responses once compatibility is clear.

**How to test it**  
Try the invitation on a few eligible originals alongside ordinary Draw back. Compare the share receiving an answer from another artist within 24 hours and the number of distinct finishers per starter. Track abandoned starts, hides and reports. Keep this test separate from B11 so each change can be evaluated.

Ideas use I numbers. F numbers point to [the feature inventory](Feature-inventory.csv). B numbers identify related work in [the developer backlog](Developer-tickets.md). Those links flag overlaps and decisions. They do not add requirements to the existing tickets.

## Five ideas to try first

Start with an invitation to finish one drawing. Then explore how people find branches, return for prompts, react to a moment or share a live canvas.

### I01 · Finish My Drawing

Post three squiggles. One friend sees a dragon, another sees mountains, and a third sees a sleepy dog. Tap any result to watch it emerge from the same marks.

**First version**  
Let a creator invite finishes on one eligible Pad drawing. Give each person a fresh copy and collect credited replies below the starter.

**Question to explore**  
Do more distinct people finish a drawing when the invitation is explicit? Count starters with a first response within 24 hours, too.

**Design notes**  
Draw back already links answers to an original. Test the invitation and results gallery first. A starter can close to new entries while existing credited work keeps its agreed visibility. Later, explore compatible Flip starters and a “Start your own” action.

*Estimated difficulty · Medium*  
Inventory · F25 · Draw back  
Related tickets · B11

### I02 · Drawing family trees

Start with a lighthouse and follow two different futures. One artist adds a harbor, another adds a moon. Tap a branch to replay the changes in order.

**First version**  
Draw a navigable tree of existing, visible replies. Play one path at a time and offer a text list of the same branches.

**Question to explore**  
Can someone tell who added the moon and get back to the original without losing their place?

**Design notes**  
Family links and activity already exist. Check the host setting for separate hands. Those replies cannot currently accept another Draw back. Test a shallow tree first and never reveal a hidden ancestor through its thumbnail.

*Estimated difficulty · Medium to high*  
Inventory · F26 · Drawing families and chain replay  
Related tickets · B11

### I03 · Daily Draw

Today’s prompt is “A tiny door in an unexpected place.” One artist finds it in a tooth, another in a suitcase. Tomorrow brings a fresh gallery.

**First version**  
Run seven editor-chosen prompts. Offer one tap to start a blank Pad, let artists opt in when posting and keep past prompts browsable.

**Question to explore**  
How many first-time participants return for a different prompt? Ask whether seeing examples first helps or makes starting harder.

**Design notes**  
Use a prompt ID so an ordinary mention of a phrase does not enter a drawing. Keep time zones, late entries and visibility clear. A missed day carries no penalty.

*Estimated difficulty · Low to medium*  
Inventory · F40 · First response and daily prompts  
Related tickets · B10

### I04 · Hand-drawn reactions

When the cat in a replay finally opens its eyes, tap a little star you drew yourself. The maker sees your star at that exact moment.

**First version**  
Give people a tiny canvas and three reusable reaction slots. Let them leave one reaction on an eligible drawing and undo it.

**Question to explore**  
Do people reuse their own reactions? Can makers enjoy them without cluttering the replay or identifying private likers?

**Design notes**  
A timed heart already records a position. Keep heart totals independent and cap visual density. Allow the maker to hide or report a reaction. Use a static equivalent under reduced motion.

*Estimated difficulty · Medium*  
Inventory · F21 · Likes and replay moments  
Related tickets · B14

### I05 · Draw Together

Two friends share a canvas in real time. One sketches a city while the other fills the sky with improbable flying machines.

**First version**  
Invite one mutual friend into a private Pad. Give each artist their own color and undo history. Require both to approve a public replay.

**Question to explore**  
If a connection drops halfway through a line, do both artists see the same drawing after reconnecting?

**Design notes**  
Current Draw back is asynchronous. A live room needs ordered strokes, reconnect handling, a clear leave action and consent from both artists. Prototype with two participants and no spectators or voice.

*Estimated difficulty · Very high*  
Inventory · F27 · Live drawing together  
Related tickets · B09

## New ways to draw and play

Take turns, compete, share a wall or perform a duet. Each format gives a different answer to who holds the pen and who gets to see the result.

### I06 · Pass the Drawing

One friend draws the wheels, passes the page to someone else for a body, then a third adds a driver. Reveal the whole improbable vehicle in a single replay.

**First version**  
Try a three-person invitation chain. One person holds the pen at a time. Offer Pass, Skip and Finish early.

**Question to explore**  
What happens if the middle artist goes quiet? Count completed chains and ask whether the reveal felt worth the wait.

**Design notes**  
A relay needs a saved handoff, contributor credit and a rule for publication. Try a short closed chain before allowing strangers. Check how flat and separate-hand replies behave before using either as its storage model.

*Estimated difficulty · High*  
Inventory · F25 · Draw back  
Related tickets · B09

### I07 · Drawing battles

Two artists accept the same surprise prompt and a five-minute timer. The reveal puts the results side by side, then spectators vote for a favorite twist.

**First version**  
Start with friendly, opt-in pairs, a shared countdown and simultaneous reveal. Try a hidden vote or reactions that celebrate both artists.

**Question to explore**  
Would both artists choose a rematch? Compare participation with and without a visible winner.

**Design notes**  
Publish only with both artists’ consent. Include a relaxed timer option, a way to withdraw and no permanent win-loss record in the pilot. Test how the reveal handles one unfinished entry.

*Estimated difficulty · High*  
Inventory · F41 · Communities and challenges  
Related tickets · B17

### I08 · Community murals

Zoom out to see a whole underwater city. Zoom in to find the little tea shop you drew, then tap the next tile to meet the artist next door.

**First version**  
Start with a 5 by 5 grid. Reserve one tile per person, show neighboring edges and credit every tile in a shared overview.

**Question to explore**  
Can people coordinate the seams? If a tile is removed, does the rest of the mural still make sense?

**Design notes**  
A grid lets many people contribute without concurrent editing in one canvas. Release abandoned reservations. Give each tile its own report and removal action. Grow to hundreds of tiles only after testing navigation and moderation.

*Estimated difficulty · High*  
Inventory · F41 · Communities and challenges  
Related tickets · B03

### I09 · Drawing duets

A dancer on the left answers a drummer on the right. Scrub one timeline to watch them together, isolate a part, then swap to a layered replay.

**First version**  
On eligible two-hand drawings, add a side-by-side player with a shared playhead. Try one short Pad pair first.

**Question to explore**  
Should a shorter part pause at its last stroke or stretch to fit? Let artists compare both versions.

**Design notes**  
Some two-hand replies already offer Both and each hand alone. The new part is synchronized comparison. Only offer it where separate contributions survive and both may be shown. Preserve individual credits.

*Estimated difficulty · Medium to high*  
Inventory · F25 · Draw back  
Related tickets · B09

### I10 · Animated profile pictures

A tiny Flip of a blinking owl becomes an artist’s signature. It sits still in a busy feed and gives a quick wink when someone opens the profile.

**First version**  
Let artists choose a short Flip they own, crop a square and select a still frame. Play once on the profile with a replay button.

**Question to explore**  
Is the face recognizable at comment size and with all motion turned off?

**Design notes**  
Keep the existing drawn face as a fallback. Limit file weight and motion, honor reduced motion and prevent flashing. Decide what the avatar becomes when its source disappears.

*Estimated difficulty · Medium*  
Inventory · F04 · Profile and avatar  
Related tickets · B07

## Places to collect and share

A passing thought, a recurring club and a private set of references need different audiences. Consider what someone expects to stay visible over time.

### I11 · Stories

Share a half-finished illustration with followers for a day. A few hours later add a second snapshot showing the fix that finally made it work.

**First version**  
Try a 24-hour strip of deliberately published snapshots. Show the audience and expiry time before sharing. Leave the source draft untouched.

**Question to explore**  
At hour 25, what remains in feeds, direct links, previews, reports and the artist’s own Studio?

**Design notes**  
A temporary post needs defined expiry and retention. Start with a clearly stated audience. A followers-only promise depends on readership controls. Explain that expiry cannot prevent screenshots.

*Estimated difficulty · High*  
Inventory · F30 · Private accounts and audience selection  
Related tickets · B09

### I12 · Artist clubs

A small comic club posts a new four-panel exercise every Friday. Members see each other’s experiments and trade advice in a shared feed.

**First version**  
Pilot one hosted club with public reading, a join button for contributors, a pinned prompt and a named moderator.

**Question to explore**  
Do people return to respond to another member’s work, or only to post their own?

**Design notes**  
Topic pages could test interest before adding roles. Define removal, reporting, membership visibility and moderator escalation. Private clubs would need stronger access rules.

*Estimated difficulty · High*  
Inventory · F41 · Communities and challenges  
Related tickets · B10 B03

### I13 · Drawing polls

An artist asks “Which door should the explorer open?” People pick between two illustrated doors, then the artist posts the winning scene.

**First version**  
Attach two to four choices to a standard post. Let one account cast one vote, show the closing time and link the next drawing to the result.

**Question to explore**  
Do voters return for the reveal? Should the running total stay hidden until the poll closes?

**Design notes**  
Start with labeled choices and one drawing of the options. Avoid publishing voter identities. Decide whether votes may change and how to handle an edit after the first vote.

*Estimated difficulty · Medium*  
Inventory · F17 · Scheduling, polls and multiple works  
Related tickets · B06

### I14 · Private sketchbooks

Save favorite examples of hands, cloud shapes and color palettes into different personal reference books. Search within one before starting to draw.

**First version**  
Add named folders to existing bookmarks. Make it easy to file a save, move it or keep it in several folders at once.

**Question to explore**  
Can someone find a reference again in under a minute without revealing what they saved?

**Design notes**  
Keep bookmarks private and store references to available works. A removed item must disappear from previews and search. Never notify an artist that someone filed their drawing under a particular name.

*Estimated difficulty · Medium*  
Inventory · F42 · Bookmarks, collections and history  
Related tickets · B09

### I15 · Collaborative sketchbooks

Two friends collect reference drawings for a comic. One arranges the city scenes, the other adds costumes and notes about the characters.

**First version**  
Invite one co-editor to a new shared book. Start with links to public pieces and a separate shared note on each piece.

**Question to explore**  
Can a contributor leave or lose access without affecting the original art or exposing personal bookmarks?

**Design notes**  
Create a fresh shared space so private folders stay private. Show exactly who can edit. Respect blocks, deleted contributions and changes to the visibility of every linked work.

*Estimated difficulty · High*  
Inventory · F42 · Bookmarks, collections and history  
Related tickets · B09 B15

## Reasons to come back

People might return for a favorite artist, a week-long event, a live session or a conversation. Let them choose which invitations they receive.

### I16 · Favorite artist notifications

Follow hundreds of artists but ring a bell for just three. Choose an immediate alert for one artist and a weekly roundup for the other two.

**First version**  
Add an optional bell beside Follow. Begin with one Activity entry per new original, then test push or a digest.

**Question to explore**  
How many people keep the bell on after a week? Which events make them switch it off?

**Design notes**  
Incoming follow alerts already exist. This subscription concerns work an artist publishes. Deduplicate edits and reposts, stop alerts after unfollow or block and check visibility before delivery.

*Estimated difficulty · Medium*  
Inventory · F44 · Web push and artist subscriptions  
Related tickets · B09

### I17 · Drawing challenges

A host launches “Seven imaginary plants in seven days.” Each artist can put their entries in a tiny exhibition and browse other interpretations.

**First version**  
Run a week-long themed event with a brief, a deadline, an opt-in gallery and a closing showcase. Allow late starters to join.

**Question to explore**  
Do participants finish a second entry and comment on someone else’s? Ask which part of the challenge kept them going.

**Design notes**  
Daily Draw offers a single shared prompt. A challenge can span several steps and have its own host, participation rules and finish. Plan review of the showcase and let artists withdraw.

*Estimated difficulty · Medium*  
Inventory · F41 · Communities and challenges  
Related tickets · B10

### I18 · Live drawing broadcasts

Watch an illustrator build a scene stroke by stroke. Drop in halfway through, catch up on the sketch and rejoin the live drawing.

**First version**  
Try one invited artist and a small read-only audience. Offer pause, end broadcast and an explicit choice to publish the recording.

**Question to explore**  
Can a late viewer catch up comfortably? Can an artist stop sharing immediately if something private appears?

**Design notes**  
Stream only the selected canvas. Keep drafts and other windows off the broadcast. Start without open chat. Plan audience controls, reporting, latency and replay consent before widening the audience.

*Estimated difficulty · Very high*  
Inventory · F27 · Live drawing together  
Related tickets · B09 B03

### I19 · Group messaging

Three collaborators trade drawings in a private thread, reply to a specific sketch and share a post when they need another reference.

**First version**  
Pilot a small drawn group Letter with explicit invitations, visible membership and a way to mute, report or leave.

**Question to explore**  
What history can a new member read? What happens when two people in the same group block one another?

**Design notes**  
Letters currently connect two mutual follows. Specify group membership and access on every message, including push previews. Decide how take-back works after one recipient has opened a drawing.

*Estimated difficulty · High*  
Inventory · F32 · Drawn Letters  
Related tickets · B16 B09

### I20 · Drawing stickers

Turn your doodle of a surprised potato into a sticker. Drop it into a comment or Letter as often as you like without drawing it again.

**First version**  
Save a small crop of your own drawing to a private sticker tray. Place one in a drawn comment and preview it before sending.

**Question to explore**  
Can someone describe, hide or report the sticker as easily as an ordinary drawing?

**Design notes**  
A reaction attaches to a moment. A sticker becomes part of the message. Start with the creator’s own art, add a text description and decide whether deleting a sticker also changes old messages.

*Estimated difficulty · Medium*  
Inventory · F22 · Reactions, emoji and GIFs  
Related tickets · B07 B16

## What artists can learn

From a single moment on a replay to a full year of drawings, these tools help artists reflect. Give artists control over the story their numbers tell.

### I21 · Artist dashboards

Open Studio to see which drawings started conversations this month, which attracted Draw backs and which people kept sharing.

**First version**  
Show the creator a private list of published works with clearly defined counts for plays, likes and direct drawing replies. Begin with current totals.

**Question to explore**  
Can an artist explain what each number counts and name one useful thing they learned?

**Design notes**  
Plays count once per drawing, client key and UTC day. They do not measure unique people or time watched. A monthly trend or share report needs verified event coverage. Keep saver identities private.

*Estimated difficulty · Medium*  
Inventory · F51 · Private insights  
Related tickets · B14

### I22 · Replay heatmaps

An artist notices a cluster of hearts just as a scribble becomes a face. Tap the peak to replay the reveal and compare it with the quiet beginning.

**First version**  
Group recorded like moments into short sections on the creator’s replay timeline. Show untimed likes separately and offer a text list of peaks.

**Question to explore**  
Can artists distinguish a burst of reactions from a point where viewers stopped watching?

**Design notes**  
Existing replay dots supply a starting point. A heatmap shows reaction timing only. When samples are sparse, keep the dots. Avoid identifying people through very small time buckets.

*Estimated difficulty · Medium*  
Inventory · F21 · Likes and replay moments  
Related tickets · B14

### I23 · Personal drawing history

Put last winter’s drawing of your kitchen beside this week’s version. Scrub both replays, write a private reflection and try the subject again.

**First version**  
Build a private date view of accessible works in Studio. Let artists choose two drawings and open a comparison or a new blank Pad.

**Question to explore**  
Would a reminder to revisit an old drawing lead to another session? Which dates feel useful to the artist?

**Design notes**  
Use known creation and publication dates accurately. An old draft’s last edit may be the only reliable date. Let people exclude work and keep reflections private by default.

*Estimated difficulty · Medium*  
Inventory · F13 · Studio and drafts  
Related tickets · B14

### I24 · Year in review

Turn a year of drawings into a little illustrated book. Choose an early sketch, a favorite collaboration and the piece that surprised you most.

**First version**  
Offer a private draft recap with a few editable cards. Let the artist remove or replace each item before exporting a still or sharing.

**Question to explore**  
Can each artist make the recap feel personal even with a handful of drawings and few likes?

**Design notes**  
Use only reliable counts and works the member can still access. Do not resurface private Letters or withdrawn art. Recheck public sharing and contributor credit when the recap leaves Studio.

*Estimated difficulty · Medium to high*  
Inventory · F51 · Private insights  
Related tickets · B14 B15

### I25 · Critique mode

Ask “Does the pose read as a jump?” Viewers can respond with a note or a drawn suggestion. The artist closes the request when they have enough feedback.

**First version**  
Add a specific feedback request to an eligible standard post. Offer a few prompts for composition, motion or color and keep the existing moderation tools.

**Question to explore**  
Did the artist find a reply useful? Could they end the request without losing feedback already received?

**Design notes**  
Art posts currently refuse ordinary comments. Start on conversation posts and preserve author controls. Make critique opt-in and avoid a public score for the person giving feedback.

*Estimated difficulty · Medium*  
Inventory · F53 · Feedback and commissions  
Related tickets · B06

## Showing and supporting work

A portfolio, a signature and a way to say thank you can help artists share work on their own terms. Test interest before taking payments.

### I26 · Artist portfolios

Arrange a public collection of client work, a comic in reading order and a shelf of favorite Flips. Choose which project a visitor sees first.

**First version**  
Start with one named, ordered series of released works, an introductory note, a cover and a profile link. Leave each discussion on its original post.

**Question to explore**  
Can a visitor read a comic in order and reach the artist’s site without searching the feed?

**Design notes**  
Extend the existing Art gallery and single pin. This overlaps with B15. Keep drafts out, choose rules for Gallery-hidden works and check covers whenever permissions change.

*Estimated difficulty · Medium*  
Inventory · F50 · Portfolio and sketchbooks  
Related tickets · B15 B08

### I27 · Commissions

An artist opens two pet portrait slots, shows examples and explains the expected timeframe. Visitors can see when the slots fill up.

**First version**  
Test an availability badge, a short description and a portfolio link. Keep the first trial informational while deciding who can accept requests.

**Question to explore**  
Does the badge lead to suitable inquiries without creating pressure, spam or unwanted contact?

**Design notes**  
Before accepting orders, define age eligibility, contact rules, scope, pricing, creative rights, cancellation and disputes. Avoid turning private Letters into an unsolicited sales inbox.

*Estimated difficulty · Low for a badge, high for orders*  
Inventory · F53 · Feedback and commissions  
Related tickets · B08 B03

### I28 · Custom watermarks and signatures

Draw a signature once, place it in a corner and preview how it will look on an exported picture or animation.

**First version**  
Let artists position a saved signature on one still export, adjust opacity and turn it off. Keep the underlying drawing and replay intact.

**Question to explore**  
Does the signature remain legible after cropping? How should a duet credit both contributors?

**Design notes**  
The existing branded share card serves a different purpose. Start with personal originals. Agree on placement and attribution for collaborative art before adding signatures to shared exports.

*Estimated difficulty · Medium*  
Inventory · F52 · Credits and licensing  
Related tickets · B15

### I29 · Creator tipping

After a helpful drawing lesson, a viewer sends the artist a small thank-you. The artist sees a private receipt and can turn tips off.

**First version**  
Begin with a clearly labeled, money-free prototype for eligible adults. Show the proposed fee and net amount. Ask whether a personal thank-you would work just as well.

**Question to explore**  
Would artists opt in, and do viewers understand what they are paying for without expecting a commission?

**Design notes**  
Before any real funds move, choose a provider and define age and region eligibility, payouts, fraud response, taxes, refunds and chargebacks. Keep tips private and out of feed rankings.

*Estimated difficulty · Very high*  
Inventory · F53 · Feedback and commissions  
Related tickets · B03 B05

## For the next conversation

Choose one idea that could make someone draw today and one that could bring them back next week. Sketch the first screen, name the smallest test and decide what would make you drop the idea.

Use [the idea worksheet](Brainstorm.csv) for your priorities and notes. You can also pick ideas in [the interactive report](START-HERE.html#ideas) and copy a shortlist.
