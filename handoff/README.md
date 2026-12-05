# Handoff kit, Dec 5 (never for main)

This folder lives only on the backup branch `claude/new-session-xgaf7l-handoff`.
The owner OK'd that branch on Dec 5 at 5:08 AM Mountain Time ("Yes"), so a new
session could pick up Wrap where the last one stopped.

Read this after `docs/MISSION.md` and the last entry of `DECISIONS.md` on this
branch ("Handoff, Dec 5 morning"). The entry says what to do and in what order.
This folder holds what that entry hands over: the pull request texts, the
squash message, the films and the scripts that made them.

Nothing in `handoff/` goes into a pull request. When the branch is deleted
(once Wrap step 4 has merged, and the owner's yes covered that), the folder
goes with it.

## The first message, for the owner to paste into a new session

    You're Cal, picking up where the last session left off. Its handoff is on GitHub, not on main:
    1. git fetch origin claude/new-session-xgaf7l-handoff
    2. Read docs/MISSION.md, then the last entry of DECISIONS.md on that branch ("Handoff, Dec 5"), then handoff/README.md there. Main's newest handoff (Dec 1) is out of date.
    3. Tell me in a few plain sentences where things stand, then ask me the one question that's waiting.
    You may push to claude/new-session-xgaf7l (PR #1216's branch) to record my answer there before it merges, and delete claude/new-session-xgaf7l-handoff once Wrap step 4 has merged.

## The commits, in full

| what | commit |
|---|---|
| #1216's head (branch `claude/new-session-xgaf7l`), 3a | `e8944d7506a9b35c3fd3fe25a840ab48c2bad0c0` |
| 3b's tip (eleven commits after #1216's head) | `9fac6183168cf4ad097731508cdeb0d90c9b3933` |
| 3c's tip (six more) | `37720df834cd1965ddafe7cd6b08631f67190d1a` |
| step 4's tip (two more) | `01d1a7d1f4092882e72940af423782f7dd5d9f9c` |
| FUTURE.md 6au, the blur (goes with 3b) | `2c55f11e682a7e67561721df0677982e083c1f79` |
| the handoff entry in DECISIONS.md (goes with step 4) | `f89d5fa1e7a82000d4c27ec6550145347b29db95` |
| this folder | the commit after the handoff entry |

```
git fetch origin claude/new-session-xgaf7l-handoff
git branch handoff FETCH_HEAD
git branch wrap-3b 9fac6183
git branch wrap-3c 37720df8
git branch wrap-4  01d1a7d1
git archive handoff handoff | tar -x -C "$SCRATCHPAD"   # the kit, out of the tree
```

The cherry-picks for each pull request are in the entry:

- 3b: `e8944d75..9fac6183`, then `2c55f11e`.
- 3c: `9fac6183..37720df8`.
- Step 4: `37720df8..01d1a7d1`, then `f89d5fa1`.

On the old box, #1216's tree was squashed onto main with a stand-in for the
owner's line, and every one of those was then picked in that order. None of
them conflicted. Each tree then differed from its original tip only by the
owner's line and 6au.

## pr/

- `1216-squash.md`: the squash commit message for #1216. Title it "Wrap,
  step 3 (first part): the paper comes off (#1216)". It has no AI trailers,
  and none are added.
- `3b.md`, `3c.md`, `4.md`: each pull request's description, as written on
  Dec 4. Each ends at "🩸 Built with help from Cal."; add the Claude Code
  lines your own session supplies.
  - 3c's counts were taken before 3b gained its last three commits. Run 3c's
    battery again on the rebased tree and update the table if a count moved.
  - Titles: "Wrap, step 3 (second part): Before Play, Still or Draws itself";
    "Wrap, step 3 (third part): a card opens the same way"; "Wrap, step 4:
    the gift's music".

## films/

All were filmed at a phone's size (402 x 874, at 2x) on the real pages of this
box's build. A question goes in plain words UNDER its film, never in a question
card: the owner can't see pictures while the card is open.

| file | length or size | what it shows | shown to the owner? | send it |
|---|---|---|---|---|
| `3a-wrap-comes-off.mp4` | 29.4 s, silent | the paper coming off on the link page: Peel, Lift, Slide, Unwrap, then dark, then Reduce Motion | yes, Dec 4 7:46 AM, with #1216's question | again only if asked |
| `1216-full-screen-before-after.png` | 1728 x 1878 | full screen from a Home card, the iPhone's way, before and after (#1216's fix) | yes, Dec 4 9:58 AM | again only if asked |
| `3b-before-play.mp4` | 48.0 s, silent | the real Post sheet's Before Play, then the link page: a ready-made paper and one of the artist's own drawing themselves, one opened while it draws, Reduce Motion, and full screen | no | with 3b's pull request and its one question |
| `3b-full-screen-before-now.png` | 1728 x 1938 | full screen before 3b (the paper stretched to the screen) and now (on the drawing's own box) | no | with the film above |
| `3b-contact.png` | 1256 x 2682 | 3b's film as frames, for a look without playing | no | not needed |
| `3c-card-opens.mp4` | 29.5 s, silent | Home at a phone's size: a wrapped card with its Open tag, a tap taking the paper off, and a paper that draws itself on its card, light then dark | no | with 3c's pull request, only after 3b's question is answered |
| `3c-strip-*.png` | | 3c's three clips as frames | no | not needed |
| `4-1-sheet.mp4` | 7.6 s, silent | the Post sheet's Gift music line: Add a tune, the drawer, the tune chosen | no | with step 4's pull request |
| `4-2-open.mp4` | 11.4 s, with sound | the gift opened on the link page: the tune as the paper comes off, handing over to the drawing's music | no | with the one above; tell the owner to turn the sound on |
| `4-contact-*.png` | | step 4's two clips as frames | no | not needed |

The 3c film was made again on Dec 4. The first one used WebP papers, which the
server never serves, so its paper vanished instead of lifting. This one's
papers are JPEG, as the editors post them, and its frames were checked one by
one.

## scripts/

What made the 3b, 3c and 4 films. They are a starting point, not a tool. They
name the old box's paths (`/tmp/claude-0/...`, `/home/user/skribl-live-demo`)
and its servers' ports, so read each one before running it.

- `film3b.py` films 3b's clips with the browser's own screencast, at 2x.
  `compose3b.py OUTDIR` titles the clips and joins them.
- `film3c_section.py` is the section that made the corrected 3c film, with
  JPEG papers. Its own header says how it was run. It is pasted into a
  temporary copy of `harness/verify_socialposts.py`, just before part 8, and
  run with `SOCIALPOSTS_PART=film` against a server on 3c's tree. It never
  goes into the suite itself.
- `film4.py` films step 4 on a touch phone, with a made-up gift tune
  ("Music box.wav") and a made-up song for the drawing ("Soft chords.wav").
  Song names are private in real use; these two are the script's own.

## Checksums (sha256)

```
32b0d7528f35152a6f931085b92f08d57c2845befb57c1e9ab105fc0e240e1bf  films/1216-full-screen-before-after.png
5432e216385643f6a27725e55def958ecc2cd447e359989fb495cfd6502aa13d  films/3a-wrap-comes-off.mp4
dbf3e48c67efc84ef24b07ff1835f01c9eaf1301713428b0582f16b9fe447298  films/3b-before-play.mp4
9fe8cae4ef2d746a547d050f3594c28a609cb7382a701de858ae1d81d6cbffdc  films/3b-contact.png
317316df3e610c65006d530deb825480dc97fe9d263b15afcd7e3841794488b3  films/3b-full-screen-before-now.png
b9298afe6a2faaa12effd138d4adece70918b03cd504add041e102a7e58db1b6  films/3c-card-opens.mp4
0002c6895f82cd715ca4ae555149d2d711dde5b6149968bb4eed933f1c810050  films/3c-strip-1-card.png
3b5df1abc790daa55ebd4a0489e44d24660e5320a7cdaae03ffafc84dee726d5  films/3c-strip-2-draws.png
a884260576d73ab1e6bf3abff667af96b022ccba4db9c7e39245ab97902c5d22  films/3c-strip-3-dark.png
517e5daa69db05e3e4b37410a5c52d2c46a5e4b8dcca0539aea4798340c778b0  films/4-1-sheet.mp4
4aa318bd1097f65a1de22b0ad136185cc42fcee2c55bfa7391af246887c45ea4  films/4-2-open.mp4
6834dabda282dd3e44bba02b9c1b67c9d1146766d80d4e66b410b9844a9c5a00  films/4-contact-open.png
c6116efcddaf3591da820551ec307c2850bdcb40f6e46a8e04f05231830bf2c3  films/4-contact-sheet.png
374f47d09c9afb69569d6e87d516978eeff6faead5e594fdc2f3a2ae3ce6b4ba  pr/1216-squash.md
d756e7566a8fb855d97476e88c1153f5dd6da4463887810ef7111bed8656dc7c  pr/3b.md
ee65c2fb755cf370a1e7243582e5c0531daee64cb8840305ff8d45107bd39fa9  pr/3c.md
c62b9a41780c22d934256f267447c940d46d4cf51f4c125a45c21d02732260a1  pr/4.md
28f96f4c733eaf9a85ec32e9dbe8dc46c91c2d6b800c4cf6d80c3cd96d4987c9  scripts/compose3b.py
e057c7667dd0cd735816f06f44c7b549f17875937f3ee9ba26ef15fa90d0b051  scripts/film3b.py
cb7ecad33c1d1e001019dc8641bbe4afbbef60788f908b8d5ecf73a59f1d9311  scripts/film3c_section.py
5fdff1b179d9c8da7c29b5e284704b3be0878c5fd07e28134de825f71261a229  scripts/film4.py
```

`cd handoff && sha256sum -c` with the block above in a file checks them.
