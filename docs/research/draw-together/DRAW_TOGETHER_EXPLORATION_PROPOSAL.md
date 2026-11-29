# Blooby — Draw Together
## A small creative-connection exploration for developer review

**Status:** Concept proposal only. No implementation requested or approved.  
**Purpose:** Explore whether people might enjoy getting to know one another by responding to drawings and making something together.  
**Scope:** The existing Blooby / Skribl community; **not** a dating launch, compatibility-scoring engine, random stranger chat, or real-time multiplayer editor.

---

## 1. The idea in one paragraph

Some connections begin with a conversation. On Blooby, they could begin with a drawing. Someone posts a small unfinished scene with an invitation to **Draw back**. Another person adds something unexpected. Both can watch their contributions come alive, acknowledge the exchange, and—if each wants to—draw together again. It might lead to a creative friendship, an ongoing collaboration, or simply a nice moment. **The drawing is the introduction; no one has to declare what kind of connection it is.**

### Working language

- **Draw Together** — umbrella name for the experience or collection of invitations; not necessarily a new navigation tab.
- **“Come draw with me”** — invitation copy on an eligible drawing.
- **Draw back** — remains the actual creative action, using Blooby's established term.
- **“Draw again?”** — possible future, mutually optional continuation prompt.

These are naming proposals, not decisions. Avoid suggesting live simultaneous collaboration unless that is deliberately built later. A short explanation such as *“Take turns adding to a drawing”* makes the asynchronous experience clear.

## 2. Why this could belong on Blooby

The distinctive activity is not swiping profiles or measuring romantic compatibility. It is **seeing how someone plays with an idea**. A drawing response can communicate humor, curiosity, imagination, and taste without assigning personality labels. Skribl's stroke-timed replay makes the contribution a process to watch, not only a final picture. Draw back already provides a recognizable way to respond.

The experience should remain optional and secondary to the main creative community. People should continue to post, browse, and Draw back without having those actions interpreted as a romantic advance. Avoid hearts, percentage-match scores, or dating-style “likes” as the principal language here.

## 3. Recommended first approach: discovery before pairing

There are two plausible routes:

**A. Discover an invitation in the community (recommended for the first experiment).** A person finds a drawing in Home, Gallery, or a small curated “Draw together” collection. They choose to Draw back. The original artist can see the response through normal activity and optionally respond in turn. This route makes use of existing drawing discovery and retains normal user choice.

**B. Be introduced to a stranger by Blooby (possible later).** Both people would explicitly opt in to introductions and set simple creative preferences. Blooby could surface one or a few invitations. This would require additional consent, eligibility rules, participant controls, rate limits, and moderation. It should not be the first implementation.

**Recommendation:** Start with **A**. It is easier to explain, less intrusive, and tests the underlying idea—whether drawing exchanges create enjoyable connections—before adding matching machinery. Do not create random private pairings or automatically send invitations to strangers in the first version.

## 4. A concrete first-user experience

**Scene:** A small drawing of a little house, with an empty sky.

1. **Discover.** A person sees the drawing in an existing feed or a modest curated area. A quiet line reads *“Come draw with me — what belongs in the sky?”* The ordinary **Draw back** action is visible only if the post is eligible and its owner's permissions allow it.
2. **Respond.** They enter the existing Draw back flow. The original appears underneath according to the current behavior, and the new participant contributes their own marks. Nothing unrelated overlays the canvas while they draw.
3. **Watch.** The answer is posted as a Draw back with correct artist credit. The original artist can watch the work unfold through the ordinary post and activity paths.
4. **Notice.** If the artist enjoys it, they may respond to that drawing, where existing rules permit. Nobody is obliged to reply. A single Draw back is a complete, successful interaction.
5. **Continue, if invited.** Only in a later experiment, consider a gentle *“Draw again?”* invitation that both people independently accept. It would lead to another ordinary drawing prompt or Draw back—not an automatic private conversation.

**What the user sees:** A drawing, one friendly sentence, the familiar Draw back affordance, artwork/author credit, and the existing viewing/replay experience. Not a separate complicated screen.

## 5. Three potential formats

### Format 1 — Open drawings (first to test)

A post is explicitly inviting responses: “Help finish this garden,” “What lives in this cloud?”, or “Draw a visitor for this planet.” It may receive several Draw backs. There is no exclusive pairing. This is the easiest format for a public community and can coexist with ordinary Draw back.

### Format 2 — Pass it back (later)

Two willing participants exchange several sequential Draw backs. Each turn is independently authored and attributed. The experience can end after any turn without penalty. If deeper Draw back chains are not yet supported in the latest code, postpone this format rather than invent a parallel drawing-storage model.

### Format 3 — Creative introductions (much later, only if wanted)

Participants deliberately opt in and choose broad, non-sensitive preferences such as *silly*, *stories*, *quiet scenes*, *Flip*, or *surprise me*. Blooby may suggest an available public drawing invitation. This is not compatibility science; no inferred personality, sensitive categories, or match percentages. Respect block and discovery restrictions, and provide a way to leave introductions entirely.

## 6. Suggested first visual treatment

This should feel native to Blooby, not like a dating product inserted into it.

**On a post or Gallery card:** Keep the live artwork-first card layout. If a particular drawing is an invitation, add at most one modest indicator or caption such as *“Come draw with me”*. Do not add bright relationship icons, compatibility scores, or a new block of metadata around every drawing.

**On the post page:** Use the ordinary drawing viewer and **Draw back** action. Under the drawing, an invitation might say *“I'd love to see what you add.”* Respect existing Draw back eligibility and permission states instead of displaying a broken call to action.

**Desktop:** Use the current post/replay layout, with enough room to show the original and any visible Draw backs without forcing an editor redesign. Do not introduce permanent studio sidebars or a new social rail.

**Phone:** Keep the existing single-column post flow and canvas-first editing. A short invitation must fit without creating a new full-screen step; no extra persistent buttons covering the drawing.

**Blooby mascot:** A very small, authentic hand-drawn Blooby may appear on an occasional curated invitation or empty state if desired. The mascot should not hover over the editor or function as a dating concierge.

## 7. What existing functionality may already cover

In the **older v330 repository reviewed for this proposal**, the social post model already contains:

- `is_drawback`, `drawn_on_id`, and `drawn_on_owner_id` for authored Draw back relationships;
- `drawback_by` for the post owner's choice of who may Draw back (everyone signed in, people the maker follows, or nobody else);
- `drawn_on_hidden_at` for hiding a particular response from the original post's Draw back strip without deleting its author's post;
- `hands_json` for attribution/timing; and
- existing post, activity, blocking, reporting, and moderation paths elsewhere in the social app.

That suggests a **content-first test** could work with existing posts and Draw backs, perhaps with a manually curated invitation or a limited Home feature, and potentially **no new database model**. Your developer should confirm all of this against the current code, since the archived repository is outdated.

If a scalable invitation state is later justified, the smallest likely addition would be optional post-level invitation metadata, rather than separate user-pair or chat records. Any new flag should be gated by ordinary eligibility, permission, moderation, and visibility rules.

### Technical boundaries to respect

- Reuse the existing Draw back post linkage and attribution. Avoid duplicating drawings in a new collaboration data model.
- Preserve Pad's timed stroke replay. Do not add instant flood Fill to Pad.
- Treat Flip page-for-page Draw back according to current approved rules; do not assume it works for all Flip modes or that new editable layers are required.
- Do not conflate this concept with traditional editable Pad/Flip layers or the planned independently authored contribution architecture.
- When an original is hidden, deleted, restricted, or taken down, honor the established display, privacy, and attribution behavior.
- Do not silently turn all eligible drawings into “invitations”: the copy should only appear where the author or a curator deliberately intends it.

## 8. Safety and consent are part of the product, even for a playful version

The first experiment should stay a **creative, public or ordinarily visible Draw back interaction**, not a private stranger-matching or dating feature.

- **No romantic assumption.** Drawing with someone is not consent to romance or personal contact. Do not label participants as matches or imply attraction from engagement.
- **No forced pairing.** People decide whether to Draw back. Receiving a response does not create an obligation to continue.
- **Existing controls remain authoritative.** Apply the current block/report, moderation, visibility, and Draw back-permission rules to discovery and response listings.
- **No unsolicited private conversations.** Avoid introducing direct messaging, location sharing, contact details, or real-time stranger rooms as part of the first version.
- **Age-appropriate design.** General creative prompts may be appropriate for the broader community with normal safeguards. Any future specifically romantic/dating experience requires separate adults-only enrollment, meaningful age safeguards, consent, and privacy/moderation design; it should never be inferred from ordinary Blooby use.
- **Prevent invitation spam.** If invitation highlighting expands, use a manual or limited pilot, abuse reporting, and clear controls to stop being featured.

## 9. A modest experiment, not a new product launch

### Stage 0 — Validate the experience without new infrastructure

Explore a few carefully drawn invitation examples, perhaps as normal posts curated for a small group of testers. Observe whether people understand the invitation and want to Draw back. Existing Draw back permissions determine who can respond. This stage may require no product code at all.

### Stage 1 — Small discovery surface, only if Stage 0 feels worthwhile

Consider a quiet **“Draw together”** collection or a single curated card on Home, instead of a new bottom-navigation item. Posts remain normal posts; selecting one opens its normal post and Draw back flow. A weekly “Draw back on Blooby” invitation could be an especially coherent starting seed, since it uses Blooby's existing creative vocabulary.

### Stage 2 — Optional continuation, only if users ask for it

If people enjoy sustained exchanges, explore a mutually opted-in **“Draw again?”** path or a way to find invitations from people they've drawn with before. This should use existing follow, activity, and Draw back mechanisms where possible. Validate deeper reply-chain behavior and consent before making it a recurring system.

### Stage 3 — Optional introductions, only with clear evidence and separate decisions

Only if the earlier stages show a real need, investigate an opt-in introduction feature. Avoid building recommendations or private messaging until the owner has explicitly decided on its purpose, audience, and safety framework.

## 10. How to judge whether it's useful

The measure isn't whether people spend more time swiping. More relevant questions are:

- Do testers understand **“Come draw with me”** without an explanation?
- Do they use Draw back on an invitation, and does it feel easy?
- Can they identify who made each contribution and watch the result?
- Do any exchanges continue voluntarily without prompting or pressure?
- Are block, reporting, hidden-post, and permission controls respected in every entry point?
- Does the new invitation treatment leave the normal Gallery and drawing experience as clean as before?

If a pilot gets little interest or creates confusion, it should be easy to remove without affecting ordinary posts or Draw back.

## 11. Suggested developer review questions

Before any implementation, it may be useful for the developer to advise on:

1. What parts can already be demonstrated using ordinary posts and Draw backs in the latest build?
2. Which modes of Pad and Flip are currently eligible for Draw back, and which should invitation cards exclude?
3. Is a curated Home/Gallery collection genuinely small in scope, or would it create more surface area than expected?
4. What moderation, blocking, hidden-response, and age-related edge cases would need checking for a wider invitation rollout?
5. Would a **single example mock** at real phone and desktop sizes help the owner evaluate the idea before any code is considered?

---

## Closing recommendation

**Start with an invitation, not a matching system.** Let one drawing say *“Come draw with me.”* Let the familiar **Draw back** experience do the work. See whether a second person responds, and whether the first wants to continue. If it creates a genuine sense of connection, there is room to develop the experience carefully later.

The intention is to offer a small, distinctive possibility for Blooby—not to redirect the current roadmap or add new requirements. **This document is for discussion and mock-first consideration only.**
