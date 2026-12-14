# Blooby developer backlog

[Public code at 992a7fe](https://github.com/MrBlood/skribl-live-demo/tree/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3) · 14 December 2026

These are recommendations. The owner decides scope. Now starts with an explanation, a data decision and a support path. Before expansion is a recommended readiness review. Next improves existing flows. Experiment, Decision and Later have no delivery commitment.

S is a localized change. M spans UI and server logic. L requires multiple workflows, operational work or a data migration. XL changes how content access works across the site. Sizes are relative planning estimates, not delivery dates.

Harness sections below are suggested coverage. See [Verification.md](Verification.md) for what actually ran.

## Now

### B00 · Clarify who can still see a hidden post

UX + frontend · S

**Why**  
The Gallery control can be mistaken for an audience setting. The help text suggests keeping a drawing to its link.

**Proposal**  
For posts, say “Hidden from Gallery and Search. Still visible on Home, your profile and by link.” Use different language for an unlisted standalone drawing. Update the menu, help card and success message together.

**Acceptance criteria**  
Use a normal account and a signed-out viewer. Hiding a published Art post removes its public Gallery and Search entries, leaves its feed, profile post and direct page available, and shows the correct explanation. Undo restores the two entries. Check the standalone drawing path separately.

**Dependencies**  
Preserve current visibility rules. Confirm the wording fits mobile and screen readers.

**Suggested checks**  
socialprofile 19 and local check V1

[social/posts.py 2305–2352](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L2305-L2352) · [social/cards.py 39–46](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/cards.py#L39-L46) · [social/templates/social/_gallery.html 209–219](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/_gallery.html#L209-L219)

### B01 · Resolve saved work when an account closes

Backend + product · L

**Why**  
The warning already links to the Library. We deleted a draft manually in Studio before closure. In a separate test, closing an account with a draft left that draft behind and the old session lost access.

**Proposal**  
Inventory posts, independent drawings, saved drafts, Letters, derivative artwork and media references. Decide what must be removed, retained or made exportable. Show counts of work that would remain and link directly to the relevant items before final confirmation. Plan for existing orphaned work separately.

**Acceptance criteria**  
Seed one item of each supported kind plus a second artist’s work. Confirm the preview matches the chosen policy. Test the existing Library link and manual removal, then verify database and storage results, a retry after failure, revoked sessions and preservation of unrelated work and required holds. Check both new and legacy data.

**Dependencies**  
Owner and counsel decide retention, backups and holds first. Never sweep existing data without a reviewed plan and rollback procedure.

**Suggested checks**  
socialauth 10, socialletters 11 and local check V4

[social/accounts.py 325–422](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/accounts.py#L325-L422) · [social/templates/social/delete.html 28–40](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/delete.html#L28-L40) · [skribl/models.py 672–702](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/skribl/models.py#L672-L702) · [app.py 825–843](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/app.py#L825-L843) · [social/templates/social/delete.html 28–41](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/delete.html#L28-L41) · [social/posts.py 1938–1966](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L1938-L1966)

### B02 · Give someone who lost every passkey a way back

Support + identity · S then L

**Why**  
The sign-in screen says to ask for a link. Admin and CLI issuance exist. A visitor needs a reachable next step.

**Proposal**  
First link an accessible signed-out support page from sign-in. Explain adding a backup passkey in Settings. Separately evaluate pre-enrolled recovery codes or a verified recovery channel.

**Acceptance criteria**  
A signed-out visitor reaches a working help route from sign-in. Support can resolve a test case using the approved identity process. New recovery credentials expire or are single-use as appropriate. Used and revoked credentials fail. No private account state is disclosed to a requester.

**Dependencies**  
Name a staffed support channel. Prove ownership before restoring access. No requirement to introduce passwords or email.

**Suggested checks**  
socialauth 6–9, local check V5 and a signed-out mobile walkthrough

[social/templates/social/signin.html 34–49](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/signin.html#L34-L49) · [social/accounts.py 724–819](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/accounts.py#L724-L819) · [social/accounts.py 1107–1125](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/accounts.py#L1107-L1125) · [social/cli.py 60–78](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/cli.py#L60-L78)

## Before expansion

### B03 · Add review, appeal and restoration to moderation

Trust and safety + backend · L

**Why**  
The admin queue closes reports as kept or taken down. The reviewed site has no corresponding appeal or reversal workflow.

**Proposal**  
Add a decision reason, actor, timestamp, escalation path and an appeal reference. Allow an authorized reviewer to restore eligible content. Tell affected members what they can do next without identifying reporters.

**Acceptance criteria**  
Test a post, account and reported Letter. Confirm appeal access for a restricted member, restricted reviewer access, immutable decision history and suppression of private reporter details. Restoration respects new blocks, other removals and pending holds. Confirm an urgent report reaches a responsible person.

**Dependencies**  
Approve the policy, response owner and any copyright or child-safety escalation process. Keep the existing priority queue.

**Suggested checks**  
socialsafety 10–12 and socialletters 10

[social/mutes.py 85–128](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/mutes.py#L85-L128) · [social/safety.py 261–343](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/safety.py#L261-L343) · [social/reports.py 67–102](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/reports.py#L67-L102) · [social/reports.py 195–287](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/reports.py#L195-L287) · [social/models.py 60–60](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/models.py#L60-L60) · [social/models.py 1160–1210](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/models.py#L1160-L1210)

### B05 · Decide when to open registration

Product + operations · L

**Why**  
Invitation-only entry is intentional. Draft policy pages, age confirmation and administrator-assisted recovery are present.

**Proposal**  
Document a go or hold decision. Verify the public rules, privacy notices, age approach, staff coverage, contact channel, abuse reporting and retention. If approved, stage a small cohort behind an independently reversible setting.

**Acceptance criteria**  
Confirm invite links still work. In a test deployment, enable controlled entry, enforce the agreed limits and terms version, then pause new enrollment without interrupting existing members. Test support and moderation staffing with sample cases.

**Dependencies**  
B00–B03 need explicit disposition before wider access is recommended. No approval to open enrollment is implied.

**Suggested checks**  
socialauth 1–3 and 19, socialsafety 10–12

[social/accounts.py 64–70](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/accounts.py#L64-L70) · [social/accounts.py 589–715](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/accounts.py#L589-L715) · [social/templates/social/rules.html 27–40](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/rules.html#L27-L40) · [social/safety.py 59–82](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/safety.py#L59-L82) · [docs/LAWYER-NOTE.md 76–93](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/docs/LAWYER-NOTE.md#L76-L93)

### B12 · Define a private account download

Backend + privacy · L

**Why**  
Saving one .skribl file does not export an account.

**Proposal**  
Specify the export schema and exclusions. Offer a manifest with the user’s profile, own posts and comments, and permitted artwork or drafts. Treat private correspondence and other people’s contributions separately.

**Acceptance criteria**  
An account owner can export a small and a large fixture. Compare counts with the manifest, open a drawing and verify time-limited access. Exclude credentials, other members’ private data and confidential moderation records.

**Dependencies**  
Coordinate with B01. Agree on how long the download persists and who may request it.

**Suggested checks**  
New export tests plus studio 15 and socialauth 10

[social/templates/social/studio.html 346–362](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/studio.html#L346-L362) · [social/templates/social/you.html 206–267](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/you.html#L206-L267) · [social/accounts.py 1017–1068](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/accounts.py#L1017-L1068)

### B17 · Plan warnings and filtering across surfaces

Safety + frontend · L

**Why**  
Muting someone and silencing a thread do not provide subject-level filtering. Drawings may reveal material before a caption is read.

**Proposal**  
Decide what is prohibited and what is eligible for warnings. Prototype author labels, a reveal action and optional muted terms for eligible material.

**Acceptance criteria**  
Check first paint, stills, wrapped artwork, autoplay, Flows, shared cards, quotes, search and push. Test a keyword false positive and clearing filters. Reporting stays accessible without requiring playback.

**Dependencies**  
Confirm age and safety policy with the owner. Warnings do not replace prohibited-content enforcement.

**Suggested checks**  
socialmute 6–8, socialposts 27, socialart 13

[social/mutes.py 85–128](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/mutes.py#L85-L128) · [social/quiet.py 1–20](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/quiet.py#L1-L20) · [social/templates/social/you.html 277–321](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/you.html#L277-L321)

## Next

### B04 · Page all three private people lists

Backend + frontend · M

**Why**  
Totals can exceed the 200 visible identities in Followers, Following and Liked by.

**Proposal**  
Use an owner-only cursor for each list. Order by timestamp and a stable tie-breaker. Preserve existing visibility, count and follow-back rules. Reuse the pattern for paged Likes without exposing internal IDs.

**Acceptance criteria**  
With 0, 1, 200, 201 and 205 visible records, page to the end and compare distinct identities with the permitted set. Include equal timestamps, unfollowing during use, blocks, takedowns and another viewer. Verify keyboard focus and mobile scrolling.

**Dependencies**  
Preserve the distinction between people who liked a post and posts the current user liked. Do not make the lists public.

**Suggested checks**  
socialfollow 4–5, sociallikes 8 and local check V3

[social/follows.py 107–183](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/follows.py#L107-L183) · [social/templates/social/_follow.html 53–96](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/_follow.html#L53-L96) · [social/letters.py 83–96](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/letters.py#L83-L96) · [social/follows.py 70–75](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/follows.py#L70-L75) · [social/follows.py 125–167](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/follows.py#L125-L167) · [social/likes.py 172–179](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/likes.py#L172-L179) · [social/likes.py 216–224](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/likes.py#L216-L224)

### B06 · Let authors control ordinary comments

Social backend + design · M

**Why**  
Draw back and Quote already have controls. Standard posts lack a matching author-selected comment audience.

**Proposal**  
Reuse the established options Everyone, People I follow and Nobody for standard posts. Decide whether authors may reply to an existing thread after turning replies off. Preserve Art’s existing behavior.

**Acceptance criteria**  
Test a stranger, someone the author follows, a follower the author does not follow, a blocked member and the author. Verify typed and drawn comments, replies, stale open composers and server checks. Other controls remain independent.

**Dependencies**  
Set defaults for existing posts. “People I follow” and “my followers” have different membership.

**Suggested checks**  
socialcomments 6, 15 and 52, socialart 4

[social/posts.py 1435–1453](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L1435-L1453) · [social/comments.py 1112–1152](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/comments.py#L1112-L1152) · [social/posts.py 1027–1041](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L1027-L1041) · [social/comments.py 1253–1314](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/comments.py#L1253-L1314) · [social/templates/social/you.html 182–195](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/you.html#L182-L195)

### B07 · Let artists describe images and motion

Accessibility + composer · M

**Why**  
Existing player labels identify the artist and type of work. They rarely explain the scene or its movement.

**Proposal**  
Add an optional description in creation and edit flows. Keep it separate from titles, public conversation text and play control names. Give authors guidance for short animations.

**Acceptance criteria**  
Publish, edit and read a Pad and a Flip by keyboard and with a screen reader. Check the card, post page, Gallery and Flows. Empty descriptions fall back cleanly. Hidden or removed work exposes no description through a preview.

**Dependencies**  
Choose a length and decide how quote cards and drawings in comments should expose descriptions.

**Suggested checks**  
socialposts 26 plus a real assistive-technology check

[social/templates/social/_post.html 131–142](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/_post.html#L131-L142) · [social/templates/social/_compose.html 78–140](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/_compose.html#L78-L140) · [social/models.py 380–410](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/models.py#L380-L410)

### B08 · Give artists one portfolio link

Profiles + design · S

**Why**  
The profile has a text bio. A visitor has no dedicated path to the artist’s site.

**Proposal**  
Add one optional external HTTPS address with a readable destination in the public profile. Keep pasted links in posts and automatic previews as separate proposals.

**Acceptance criteria**  
Save a valid URL, update it, clear it, and reject malformed or unsupported input with an accessible explanation. Check long domains, keyboard use and signed-out rendering. Do not load third-party previews on page open.

**Dependencies**  
Decide how to handle off-site destinations and reports before enabling links for new members.

**Suggested checks**  
socialprofile 1 and 6

[social/templates/social/edit.html 1–6](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/edit.html#L1-L6) · [social/profiles.py 398–428](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/profiles.py#L398-L428) · [social/mentions.py 181–198](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/mentions.py#L181-L198) · [social/templates/social/post.html 76–87](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/post.html#L76-L87) · [social/templates/social/edit.html 28–49](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/edit.html#L28-L49) · [social/comments.py 1112–1152](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/comments.py#L1112-L1152)

## Experiment

### B10 · Test topic-led artist discovery

Discovery + design · M

**Why**  
Suggestions during onboarding and popularity rankings offer a starting point. Returning artists lack a persistent interest-based discovery path.

**Proposal**  
Pilot a few opt-in topics. Let people browse artwork and artists, follow or dismiss suggestions and reset preferences. Consider clickable hashtags after confirming demand.

**Acceptance criteria**  
Confirm old posts still render safely, mentions still work, hidden work stays out and muted or blocked artists are excluded where appropriate. Measure follows and meaningful replies per eligible visit alongside hides and reports.

**Dependencies**  
Keep Following and Everyone available. Avoid inferring sensitive interests. Agree on topic moderation.

**Suggested checks**  
socialfirst 2, socialsearch 4–5, socialmentions 1 and 7

[social/mentions.py 181–223](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/mentions.py#L181-L223) · [social/static/mentions.js 1–23](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/static/mentions.js#L1-L23) · [social/mentions.py 181–198](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/mentions.py#L181-L198) · [social/gallery.py 218–242](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/gallery.py#L218-L242) · [social/first.py 141–231](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/first.py#L141-L231) · [social/follows.py 266–310](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/follows.py#L266-L310) · [social/people.py 166–188](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/people.py#L166-L188) · [social/models.py 1056–1092](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/models.py#L1056-L1092) · [social/gallery.py 612–635](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/gallery.py#L612-L635)

### B11 · Pilot “Be the first to draw back”

Discovery + analytics · M

**Why**  
Moving highlights work already receiving answers. Newly published work may receive little exposure. The size of that problem is unknown.

**Proposal**  
Offer a dismissible row of recent, eligible public originals that have yet to receive an answer from another artist. Rotate creators. Use existing eligibility and visibility rules on display and again at submission.

**Acceptance criteria**  
Exclude your own work, onboarding, restricted or unavailable drawings, hidden or muted items, and ineligible drawing types. With concurrent replies, allow valid submissions and remove the candidate on refresh. Measure the 24-hour outcome and adverse signals defined in the assessment.

**Dependencies**  
Instrument a baseline first. Stop the trial if safety or concentration worsens. Respect creator opt-out and any future audience restrictions.

**Suggested checks**  
socialdrawback 12 and 19, socialfirst 2 and 5, socialfollow 16

[social/drawback.py 82–107](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/drawback.py#L82-L107) · [social/posts.py 1027–1035](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L1027-L1035) · [social/posts.py 1570–1629](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L1570-L1629) · [social/first.py 59–64](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/first.py#L59-L64) · [social/first.py 141–231](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/first.py#L141-L231) · [social/templates/social/first.html 61–91](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/first.html#L61-L91) · [social/posts.py 339–377](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L339-L377) · [social/first.py 141–177](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/first.py#L141-L177)

## Decision

### B09 · Choose a readership model

Product + architecture · XL

**Why**  
Public posts, private drafts, mutual Letters and Gallery visibility serve different purposes. Account privacy and audience selection would change the entire read model.

**Proposal**  
Agree on a simple first scope. One option is a private account with approved followers and removal. Specify older posts, pending requests, unfollows, past derivatives, notifications and shared links before building.

**Acceptance criteria**  
Write a viewer matrix for author, approved follower, pending, removed, blocked and signed-out viewers. Verify every read path including media, thumbnails, cards, caches, quotes, draw-backs, feeds, search, direct links and notifications. Recheck after permission changes.

**Dependencies**  
Explicit owner decision. Design drawing and post access together. Do not ship a UI-only privacy switch.

**Suggested checks**  
socialsafety 4–6, socialfollow 11, socialart 13 and new visibility tests

[social/templates/social/post.html 70–87](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/post.html#L70-L87) · [social/templates/social/_post.html 454–495](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/_post.html#L454-L495) · [social/reposts.py 552–611](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/reposts.py#L552-L611) · [social/posts.py 2227–2276](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L2227-L2276) · [social/models.py 115–179](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/models.py#L115-L179) · [social/posts.py 701–753](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L701-L753) · [social/templates/social/rules.html 47–51](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/rules.html#L47-L51) · [social/safety.py 303–346](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/safety.py#L303-L346) · [social/follows.py 155–184](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/follows.py#L155-L184)

### B13 · Decide whether Search should find text-only posts

Search + product · M

**Why**  
Text-only posts appear on Home, but the existing Search page is explicitly for people and drawings.

**Proposal**  
If broader search is wanted, add a Posts section distinct from drawing tiles. Define overlap, sort order, paging, hidden posts and comment inclusion. Otherwise preserve the current label and scope.

**Acceptance criteria**  
Repeat check V1. A visible text result opens the right conversation. No duplicate in the same section. Check text-only quotes, edits, deleted work, hidden art, blocked accounts and pagination. Gallery stays focused on Art.

**Dependencies**  
Keep comment search out of the first release unless specifically approved.

**Suggested checks**  
socialart 8, socialsearch 4–5 and local check V1

[social/gallery.py 183–248](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/gallery.py#L183-L248) · [social/gallery.py 635–659](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/gallery.py#L635-L659) · [social/people.py 246–283](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/people.py#L246-L283) · [social/templates/social/search.html 13–26](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/search.html#L13-L26)

### B16 · Test a short note with a drawn Letter

Letters + safety · M

**Why**  
Letters are a working private channel. Full chat, groups and message requests would substantially change it.

**Proposal**  
If research supports the need, offer optional typed words alongside the drawing between existing mutuals. Keep the drawing central and respect the current audience.

**Acceptance criteria**  
Test send, reply, take-back, delete and report. Confirm a blocked or unrelated viewer cannot access the note. Confirm what happens when mutual following ends and what a push preview displays.

**Dependencies**  
Separate approval for text-only conversations, strangers, presence, receipts, groups or voice.

**Suggested checks**  
socialletters 1–10 and socialpush 3–4

[social/letters.py 83–96](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/letters.py#L83-L96) · [social/letters.py 464–537](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/letters.py#L464-L537) · [social/letters.py 603–659](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/letters.py#L603-L659) · [social/templates/social/_letters.html 40–53](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/templates/social/_letters.html#L40-L53) · [social/models.py 874–924](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/models.py#L874-L924) · [social/letters.py 318–342](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/letters.py#L318-L342) · [social/letters.py 478–537](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/letters.py#L478-L537)

## Later

### B14 · Show a private artist summary

Studio + analytics · M

**Why**  
Plays, timed likes, replies and milestones exist. The current counters support a small set of well-defined measures.

**Proposal**  
Start with defined counts for plays, likes and qualifying Draw backs. Explain play counting. Limit the summary to the author. Add new telemetry only after a privacy and value review.

**Acceptance criteria**  
Reconcile the numbers to known test data. Cover repeated plays on one day, missing like times, hidden replies and deleted content. Confirm other people cannot see private identities or bookmark counts.

**Dependencies**  
No claim of unique humans, completion or watch time without validated events. Respect expectations around private bookmarks.

**Suggested checks**  
sociallikes 5 and 14, socialdrawback 19

[social/likes.py 22–57](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/likes.py#L22-L57) · [social/likes.py 106–159](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/likes.py#L106-L159) · [social/likes.py 216–224](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/likes.py#L216-L224) · [skribl/views.py 128–167](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/skribl/views.py#L128-L167) · [social/activity.py 478–500](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/activity.py#L478-L500)

### B15 · Curate a public sketchbook

Studio + profiles · M

**Why**  
A Gallery and a single pin already exist. Artists cannot organize a public series in a custom sequence.

**Proposal**  
Let the artist name and order a collection of released works. Link to the existing works so each keeps its original discussion.

**Acceptance criteria**  
Add and reorder three works. Remove one from the collection without deleting it. Withhold one from viewers and verify it disappears from every relevant view and preview. No draft is selectable.

**Dependencies**  
Decide how Gallery-hidden posts behave in public collections. Treat private bookmark folders separately.

**Suggested checks**  
studio 5 and 10, socialprofile 22

[social/pins.py 1–23](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/pins.py#L1-L23) · [social/profiles.py 194–220](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/profiles.py#L194-L220) · [social/studio.py 1–24](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/studio.py#L1-L24) · [social/profiles.py 82–97](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/profiles.py#L82-L97) · [skribl/drafts.py 299–319](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/skribl/drafts.py#L299-L319) · [social/models.py 380–420](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/models.py#L380-L420) · [social/posts.py 1435–1505](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/posts.py#L1435-L1505) · [social/profiles.py 194–232](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/profiles.py#L194-L232) · [social/pins.py 1–15](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/pins.py#L1-L15) · [social/studio.py 8–21](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/social/studio.py#L8-L21)

## Brainstorming appendix

The [29 brainstorming ideas](Brainstorm.md) follow the prioritized work in the report. Use [Brainstorm.csv](Brainstorm.csv) to capture your own priorities. For example, I26 expands the portfolio concept in B15. An idea can extend a ticket without becoming additional work in that ticket.
