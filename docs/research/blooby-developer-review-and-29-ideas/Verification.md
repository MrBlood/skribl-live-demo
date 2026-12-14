# Verification record

**Blooby social feature review · 14 December 2026**

The owner confirmed the public [MrBlood/skribl-live-demo repository](https://github.com/MrBlood/skribl-live-demo). The reviewed version was [main at 992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3](https://github.com/MrBlood/skribl-live-demo/tree/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3). All code links are pinned. The original ZIP could not be transferred into the review workspace, so byte-for-byte equivalence is unknown.

## What this review establishes

The assessment compares the product with common expectations on feed-based social services and considers which additions fit an artist community. It does not measure how often competitors offer each feature. Feature-inventory.csv groups related capabilities. The numbers of rows by status are not a completion score.

The review traced Flask routes, SQLAlchemy models, templates, browser scripts, tests and selected project notes. Actual implementation and local results take precedence over planning documents. Negative findings mean no corresponding end-to-end capability was found in this revision. An external service, private branch, deployment flag or manual process may change an operational conclusion. The source link for a gap identifies the closest related implementation.

Local work used Python 3.12, a fresh virtual environment, Playwright 1.63.0, Chromium build 1243, Flask 3.1.3, SQLAlchemy 2.1.10 and disposable SQLite databases. Test accounts were synthetic. No production data or live credentials were used. No repository files were changed.

This was a targeted product review. It did not include a full release run, a live site walkthrough, PostgreSQL or load testing, delivery to real push providers, real-device installation, an assistive technology audit, inspection of backup jobs, or evaluation of legal compliance. Read the user-facing policy drafts with the owner and counsel. The backlog is unapproved and relative sizing needs developer review.

## Additional checks on the running local app

Use disposable local data for these checks. They describe the observed baseline at the pinned revision. Some tickets deliberately propose changing the outcome. Social pages use the default local /social mount. The drawing API and Library use the site root. The fixture pattern comes from [verify_socialsearch.py](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialsearch.py#L116-L168) and the Studio draft API helper in [verify_studio.py](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_studio.py#L435-L445). The reviewer used the test harness setup and helpers in a scratch process, separately from the numbered test runs.

### V1 · Search and Gallery visibility · B00, B08, B13

1. In a fresh account, publish three items containing the same uncommon term. Use a text-only standard post, a standard post with a Pad drawing, and an Art post with the term in its title. Include a plain example.org URL in the text post.
2. In a signed-out client, compare card IDs in the Everyone feed response, Search for the term, and Gallery for the same term. Check the original post’s rendered link markup.
3. As author, hide the Art post from Gallery. Request all three surfaces again as a signed-out client, plus the public Posts tab and direct post page.

| Surface | Before hiding | After hiding |
|---|---|---|
| Everyone feed | All three | All three |
| Search | Standard drawing and Art | Standard drawing only |
| Gallery | Art only | None |
| Public profile Posts | Not sampled before | All three |
| Direct Art page | Not sampled before | Art post visible |

In a second local run with SKRIBL_SOCIAL_HOME_HOSTS=localhost, the same before and after results held. Showing the Art post again restored it to both Search and Gallery.

The URL appeared as text in the post. There was no corresponding external anchor in the returned HTML. The separate Open Graph preview of Blooby links is covered by socialart section 13. The Gallery observation concerns a social post. A standalone drawing uses the drawing visibility route, which can switch between public and unlisted. Unlisted can still permit access by link.

### V2 · Comments and Draw back · B06

On the same local dataset, the author tried an ordinary text comment on each type of drawing post. The standard post accepted it with HTTP 200. The Art post refused it with HTTP 403 and the error code art_quiet. The socialart harness also tests a drawn comment. A Draw back uses a different path. It creates a related post when the drawing is eligible and the creator allows it.

### V3 · Identity list limits · B04

1. In the temporary database create 205 synthetic people and an author with a standard drawing post. Add one active follow in each direction for every pair with the author. Give each person one like on the post. Timestamps can be equal to exercise the ID tie-breaker.
2. Load the author’s own profile and count the rows in the Followers and Following lists. Open the drawing post as the author and count the rows inside Liked by.
3. Compare with the totals. Confirm that the oldest and newest people have the expected positions. Repeat as a signed-out visitor to check that private lists are absent.

| List | Total | Rendered identities | Oldest present | Newest present |
|---|---:|---:|---|---|
| Followers | 205 | 200 | No | Yes |
| Following | 205 | 200 | No | Yes |
| Liked by | 205 | 200 | No | Yes |

The visitor did not receive the owner’s follow sheet or Liked by identities. The correct totals show that the underlying relationships still exist. This limit applies to the three identity lists. Search results, the Likes tab and the visible timeline marks use separate mechanisms. The replay marker code can group nearby moments on heavily liked work.

### V4 · Closing an account with saved work · B01

Use a different disposable account. Save one Pad draft through the account drafts API, then publish a separate Art post. Verify both IDs. Use the account deletion page, confirm the test handle and compare the records immediately after the request. Ask for the draft list with the former session.

| Object or request | Before | After |
|---|---|---|
| Matching social_people row | 1 | 0 |
| Matching social_posts row | 1 | 0 |
| Matching skribl_drafts row | 1 | 1 |
| Draft API | Creation returned 201 | Listing returned 401 |

The deletion page warns about saved drafts and other drawings, and directs people to the Library. A retained row is evidence of a data lifecycle question. It does not demonstrate public exposure, permanent retention or the fate of every possible storage object. Confirm deployed cleanup, support access and any preservation duties before handling existing data. The synthetic fixture contained no other creator’s artwork or private correspondence.

**Manual cleanup before closing.** In a separate browser session with `SKRIBL_SOCIAL_HOME_HOSTS=localhost`, save a draft and open the deletion screen. Follow “Open your Library.” The button led to Studio at `/social/studio`. The menu on the draft showed both Save as a .skribl file and Delete. After selecting Delete and confirming, the matching draft count was zero. Only the delete action was exercised. The product has a working manual cleanup route in this configuration. B01 concerns the decision about remaining work and how to make it clear before access ends.

The destination depends on [the host setting](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/app.py#L824-L844) and [Library routing](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/skribl/routes.py#L541-L553). Without the host setting, the button opened the standalone Library at `/library`. An initial check timed out waiting for the Drafts tab. In a fresh session, waiting for page loading to complete and then selecting Drafts showed the saved Pad draft and the account storage label. The separate Studio test above verified manual deletion.

### V5 · Lost access from the sign-in page · B02

Open `/social/signin` in a signed-out browser with the host set as above. Look for the lost-passkey instructions, then inspect the links visible on that screen. The page said “Lost them all? Ask us for a one-time link.” The only visible anchor led to Home at `/social/`. The automated recovery checks below exercise issuance and redemption. A reachable help route for someone without a working passkey remains an open need on this screen. No external support process was tested.

## Selected automated checks

Across 71 selected sections in 22 test scripts, **326 of 327 checks passed**. One reduced-motion animation check missed its threshold. A separate run of the affected section passed all 10 checks. This table keeps the original miss and excludes the isolated repeat and partial runs. It counts individual checks reported by each script, including some browser error checks. The five additional local scenarios above are separate. Draw back spans two rows because its sections ran separately.

| Harness | Sections | Passed | Sample coverage |
|---|---|---:|---|
| [socialauth](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialauth.py) | `1,2,6,7,10,19,16` | 33/33 | Invites, sign-up, recovery and closing an account |
| [socialart](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialart.py) | `1,4,8,13,6` | 29/29 | Art publishing, comments, Gallery, Search and outgoing previews |
| [socialsearch](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialsearch.py) | `4,5,11` | 11/11 | People matching and pagination |
| [socialletters](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialletters.py) | `1,2,3,6,8,10,12` | 20/20 | Mutual eligibility, private access, replies, take-back and reports |
| [socialfollow](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialfollow.py) | `4,5,8,16,14` | 32/33 | Counts, lists, list motion, Following and Moving |
| [socialactivity](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialactivity.py) | `5,13,12` | 7/7 | Seen state and quiet posts |
| [sociallikes](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_sociallikes.py) | `5,14,13` | 15/15 | Like time and replay marks |
| [socialprofile](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialprofile.py) | `6,22,10` | 14/14 | Editing and pinning |
| [socialsafety](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialsafety.py) | `11,12` | 8/8 | Moderation decisions on posts and people |
| [socialfirst](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialfirst.py) | `2,5,9` | 10/10 | Artist suggestions and Blooby’s onboarding card |
| [socialpush](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialpush.py) | `3,4,9` | 25/25 | Alert triggers and suppression using a local push service |
| [socialbookmarks](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialbookmarks.py) | `5,10` | 3/3 | Private saves and activity |
| [socialdrawback](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialdrawback.py) | `12` | 24/24 | Draw back permissions and controls |
| [socialdrawback](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialdrawback.py) | `19,10` | 8/8 | Draw back milestones and page errors |
| [socialcomments](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialcomments.py) | `15,52,19` | 18/18 | Drawn comments and author hiding |
| [socialreposts](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialreposts.py) | `22,23,12` | 10/10 | Quote permissions and defaults |
| [socialmentions](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialmentions.py) | `1,7,11` | 12/12 | Parsing and Activity |
| [socialposts](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialposts.py) | `1,26,8` | 3/3 | Composer entry and accessible play labels |
| [editpost](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_editpost.py) | `1` | 15/15 | Saving post changes |
| [socialmute](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialmute.py) | `8,15` | 4/4 | Effect on Activity |
| [studio](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_studio.py) | `1,10,9` | 11/11 | Owner access and releasing a work |
| [socialapp](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialapp.py) | `1,10` | 8/8 | Web manifest |
| [socialsettings](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialsettings.py) | `1,11` | 6/6 | Theme switch |

### Retries, exclusions and follow-up

- **Follower lists.** The first run reached section 8 and hit the reviewer's 190-second limit. With more time, the same selection completed with 32/33. During the transition between lists, one fade-out step measured 0.49 against a [maximum of 0.35](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/verify_socialfollow.py#L937-L955) in light mode with reduced motion. Other browser suites were running. The counts, privacy and feed checks passed. With the other suites finished, section 5 passed 10/10 in isolation. The cause remains unconfirmed. Recheck on a representative phone with reduced motion before changing the animation or the test.
- **Draw back.** A selection of 12, 19 and 10 reached section 19 before the reviewer's 360-second limit. All 24 printed checks in section 12 on reply permissions passed. The table excludes the interrupted run. Separate completed runs of 12 and of 19 plus 10 passed 24/24 and 8/8 respectively.
- **Push.** The first attempt lacked the full Chromium executable. After installation, all 25 checks in the same selection passed using the harness’s local stand-in push service. Real-device delivery remains unverified.

### How to repeat

Use a disposable checkout of the cited commit, without production credentials or data. The repository provides [test dependencies](https://github.com/MrBlood/skribl-live-demo/blob/992a7fe2a378c75f7cdcd7046c6f0e3e37921bf3/harness/requirements.txt) and the harness scripts. From the checkout root, these commands show a clean POSIX setup and two examples.

```sh
python3.12 -m venv .review-venv
. .review-venv/bin/activate
python -m pip install -r requirements.txt -r harness/requirements.txt
python -m playwright install chromium
export NO_PROXY=localhost,127.0.0.1
export no_proxy="$NO_PROXY"
SOCIALART_PART=1,4,8,13,6 python harness/verify_socialart.py
SOCIALFOLLOW_PART=5 python harness/verify_socialfollow.py
```

To run another row, uppercase its harness name and append `_PART` for the environment variable. Use the comma-separated section numbers exactly as shown. The script is `harness/verify_<name>.py`. Allow several minutes per suite. Run browser animation checks one at a time to reduce timing noise. The coverage suggestions in Developer-tickets.md include additional sections and future tests.

## Interpretation and safeguards for the proposed experiment

The proposed 24-hour measure is a hypothesis. There is no measured baseline or forecast in this package. For a pilot, predefine a new artist as a non-test member publishing their first eligible original within seven days of joining. Treat those seven days as a proposed cohort rule, separate from the 24-hour response window. Use one entry per artist. Define the first eligible original as publicly discoverable, compatible with Draw back, open to Everyone, outside the onboarding exercise, and neither a quote nor itself a reply.

At 24 hours count a success once when the original has received at least one direct Draw back from a different eligible member that remains visible to its author. Do not count self-replies, plain comments, staff/test activity, removed answers or responses further down the chain. Fix membership in the cohort at publication and report withdrawals separately, subject to deletion policy. Compare artists with a complete observation window only. If no artists qualify, report no data. Never label an automatic count as proof of a genuine human connection.

Current rows can change after moderation, hiding and account closure. A later query may not reconstruct the historical state at the cutoff. Agree on privacy-preserving aggregate measurement and limited retention before a pilot. Consider assigning eligible originals to a small treatment or holdout group by creator. Report sample sizes, the response fraction, absolute percentage-point difference, time to first reply, and reports, blocks and hides per exposure. No invented target or traffic assumption is needed. Do not publish artists’ response rankings.

## Implementation boundaries to preserve

- **Readership.** Keep author-only lists and private draft and Letter access intact. A Gallery flag and a permission to respond are distinct from who may view a post. Revalidate derivative art, thumbnails, push previews and shared links when an audience changes.
- **Drawing provenance.** SKRIBL_SOCIAL_TWO_HANDS controls how new Draw backs are stored. A separate-hand answer cannot currently receive another Draw back. Joined replies can have different behavior. Check the production setting before estimating work on chains.
- **Analytics.** A like can have no replay moment. The play counter uses one record per drawing, client key and UTC day. The public total cannot establish a count of people, repeat plays, watch duration or completion. Private bookmarks should remain private.
- **Operations.** External support channels, legal processes, production policies, background jobs and host configuration are outside the repository evidence. Verify them before assigning responsibility or opening enrollment.
- **Scope.** Standalone photo and video posting were excluded. Existing photo backgrounds, exported media, the Pad and Flip are separate features. Defer Stories, public leaderboards, paid verification, live streaming, ads, a marketplace, dating, engagement streaks and mandatory presence or read receipts unless a specific user problem justifies them.

## Brainstorming appendix

The 29 ideas in [Brainstorm.md](Brainstorm.md) are proposals for discussion. Their estimated difficulty and potential reflect product judgment. The verification record applies to existing behavior at the cited revision. No feature was implemented or retested for the brainstorming appendix.
