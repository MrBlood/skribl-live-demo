#!/usr/bin/env python3
"""Aggregate release evidence across every suite, on one frozen tree.

WHY THIS EXISTS. `harness/LAST-RUN.txt` records ONE invocation. A full
single-invocation run hangs, so suites are named in batches — which means the
last batch overwrites the record of every earlier one, and `stamp_docs.py`
stamps whichever invocation happened last. The archive could therefore say
"421 assertions, 8 suites, all green" while saying nothing at all about the
29 suites that were also run and also passed. An external review read that
statement exactly as written and concluded, correctly, that it was evidence
for the latest feature batch and not for the release.

WHAT IT GUARANTEES. The tree hash is computed BEFORE the first batch and
re-verified before every subsequent one, so a source edit between batches is
caught rather than averaged away. Every suite in harness/ must appear in
exactly one batch or the run fails: a suite cannot be quietly dropped by being
left out of the list. Skips are counted separately from passes, because a skip
is not coverage.

A RED RUNS ONCE MORE, ALONE, BEFORE IT COUNTS (again_alone(), the owner's rule
of Dec 7). A suite red in its batch, or silent, runs again alone on the same
frozen tree: green alone, it counts and is named red-then-green on the result
line, in RELEASE.md and in the docs' stanza; red again, the run fails, as one
red always did.

    python3 harness/release_run.py                 # every suite, default batches
    python3 harness/release_run.py --dry-run       # check batch coverage only

Writes harness/RELEASE.md — the one document other docs should point at for
volatile release facts, so they stop being hand-typed.
"""
import argparse
import datetime
import hashlib
import json
import os
import pathlib
import re
import subprocess
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
HARNESS = ROOT / "harness"

# Excluded from the tree hash for the same reason run_harness.sh excludes them:
# they are written AFTER a run, so including them means recording a result
# changes the tree whose hash was just recorded. Kept in step by verify_docs.
ATTESTATION = "harness/MP4-ATTESTATION.txt"
PG_ATTESTATION = "harness/POSTGRES-ATTESTATION.txt"

# What a reader tells you to run when the attestation is MISSING. Named
# constants rather than literals inside the two functions, so a check can
# assert they name their CI job without depending on whether an attestation
# happens to be present — the state-dependence that made the first version of
# that assertion go red the moment the first postgres attestation was carried in.
MP4_ADVICE = ("Run the 'mp4 (real Chrome)' CI job, or "
              "SKRIBL_BROWSER_CHANNEL=chrome ./harness/run_harness.sh "
              "verify_mp4.py on a machine with Google Chrome.")
PG_ADVICE = ("Run the 'postgres' CI job in .github/workflows/harness.yml, or "
             "DATABASE_URL=postgresql://... ./harness/run_harness.sh "
             "verify_postgres.py against a real cluster.")

GENERATED = {"harness/LAST-RUN.txt", "SHA256SUMS", "README.md",
             "harness/README.md", "docs/HANDOFF.md", "START-HERE.md",
             "harness/RELEASE.md",
             # Verify_postgres writes gunicorn logs beside itself; they
             # are run artefacts, not tree, and must not move the frozen hash
             # between batches (the F3 host log did exactly that once).
             "harness/.pg_gunicorn.log", "harness/.pg_f3_gunicorn.log",
             # And the drafts host's, added after v330 and on neither list
             # until the v331 seal's postgres attestation named another tree.
             "harness/.pg_drafts_gunicorn.log",
             # The MP4 attestation NAMES a tree hash, so including it in that
             # hash would be circular: writing the evidence would change the
             # thing the evidence is about, and the file could never match.
             # Same argument as RELEASE.md above, which states the hash it is
             # excluded from. run_harness.sh's _tree_files must exclude it too
             # or the banner and this file print different hashes for one tree
             # — the v221 defect, which is why both lists carry the same names.
             # SPELLED OUT rather than written as the ATTESTATION constant: the
             # parity check in verify_docs.py compares the two lists as LITERAL
             # strings, so a name that reaches this set through a variable is
             # invisible to it. Caught by that check on the first run.
             "harness/MP4-ATTESTATION.txt",
             # The postgres lane's attestation, for the same reason and on the
             # same terms. run_harness.sh's _drop_generated must carry this
             # name too, spelled the same way — the v221 defect was exactly
             # these two lists disagreeing by one entry.
             "harness/POSTGRES-ATTESTATION.txt"}

# WHY A SUITE IS ALONE IN A BATCH — the whole decision, stated once.
#
# Batches exist because a bare run hangs. A suite SHARES a batch unless one of
# three things is true of it, and every solo batch below is tagged with which:
#
#   measures  It reads rendered geometry, canvas pixels or frame pacing. A
#             second Chromium in the same batch competes for the same CPU, and
#             a contention spike then reads as a moved pixel or a pacing
#             failure rather than as load. This is the common case, and it is
#             not theoretical: verify_hold flaked exactly this way in the v264
#             run, and its assertion carries a contention tolerance because of
#             it (see the note at that tolerance in verify_hold.py).
#   size      It will not finish inside one sandbox invocation. A batch that
#             never finishes never checkpoints, so a killed run restarts from
#             the top instead of resuming where it stopped.
#   store     It mutates state a neighbour can SEE — a media root, the shared
#             server's posts, a database. This is CORRECTNESS rather than
#             speed, and it is the only reason that names specific neighbours,
#             so those batches keep a note saying which and why. Nothing else
#             below needs one.
#
#   unrecorded  Marks a solo batch that meets none of the three. The suite
#             neither measures nor mutates, and sits alone only because that is
#             how this list grew. The tag records that no reason is on file —
#             NOT that merging it is safe, which nobody has measured.
#
# ADDING A SUITE MEANS ADDING A LINE HERE. The run refuses to start while any
# suite on disk is in no batch; that refusal has caught an unplaced suite three
# times, and it is the only thing that does.
BATCHES = [
    ["verify_ux.py"],                      # size
    ["verify_postresult.py"],              # its section on what is offered once a drawing is posted, on its own since Dec 25: the shared server
    ["verify_a11y.py"],                    # measures — keys against a playing scrubber
    ["verify_a11ypages.py"],               # measures — taps on a playing Flip and Pad, read as they settle
    ["verify_tools.py"],                   # size
    ["verify_move.py", "verify_pages.py"],
    ["verify_hold.py"],                    # measures — frame pacing
    ["verify_loop.py"],                    # measures — which page is painted, frame by frame
    ["verify_under.py"],                   # measures — the page underneath, frame by frame
    ["verify_loopui.py"],                  # unrecorded
    ["verify_review.py", "verify_help.py", "verify_tips.py"],
    ["verify_helpclaims.py"],              # measures — times a take, drags the zoom pill
    ["verify_helpdemos.py"],               # measures — the drawer's slide-in and the sheet following a pull
    ["verify_exportui.py", "verify_exopts.py", "verify_dots.py", "verify_fix.py"],
    ["verify_amber.py", "verify_posted.py", "verify_report.py", "verify_canvas.py"],
    ["verify_padcanvas.py", "verify_pressure.py", "verify_lib.py", "verify_docs.py",
     "verify_integration.py", "verify_scrub.py", "verify_runreport.py",
     "verify_bootstrap.py", "verify_draftrace.py", "verify_pagewide.py"],
    ["verify_player_isolation.py"],        # measures, size
    ["verify_inline.py"],                  # measures
    ["verify_compose.py"],                 # measures
    # store: server-side creation and server-side DELETION, the two host-facing
    # Python entry points. Each builds its own Flask apps over its own temporary
    # SQLite file, so neither counts somebody else's posts and neither can be
    # counted. They keep this batch to themselves for that reason, not for
    # isolation from each other. verify_mediameta (v321) is the same kind:
    # its own apps on its own temporary SQLite, driven with the test client.
    #
    # verify_deletion sits here rather than beside verify_deletion_foundation
    # despite the name: that suite sweeps orphans FOR REAL against a live media
    # root. This one never touches a store.
    ["verify_createpost.py", "verify_deletion.py", "verify_mediameta.py", "verify_blankpaper.py"],
    ["verify_example.py"],                 # measures — records a real drawing
    ["verify_standin.py"],                 # a real drawing through the stand-in at /host, on the demo's server
    ["verify_social.py"],                  # measures — the Make sheet read on every frame, the first visit's ink; posts to the shared server
    ["verify_socialauth.py"],              # measures — the sign-in screens' words and targets read from the paint; its own server and gunicorn
    ["verify_facepace.py"],                # measures — how long a face takes to draw, off the player's clock; its own server
    ["verify_blink.py"],                   # measures — a lid read on every frame by a held clock, eyes drawn with a finger; its own server
    ["verify_socialprofile.py"],           # measures — faces drawn through the real Pad, photographed drawing themselves; its own server
    ["verify_socialposts.py"],             # measures — posts drawn through the real Pad, a post's page read playing; its own server (first half)
    ["verify_socialposts2.py"],            # measures — the same file's second half, its sections from 17 on; its own server
    ["verify_composer.py"],                # measures — the composer's glide and swap read on every frame, drawings through the real Pad; its own server
    ["verify_keepsheet.py"],               # measures — papers and lines drawn through the real Pad and Flip, pages lost and a store made slow; its own server
    ["verify_keepdrawing.py"],             # measures — a drawing's rise read on every frame, drawings through the real Pad and Flip, pages lost and come back to; its own server
    ["verify_keepdrawing2.py"],            # measures — the same file's second half, two tabs of one door; its own server
    ["verify_keepdrawing3.py"],            # measures — the same file's third part, one drawing in two of them, the Pad; its own server
    ["verify_keepdrawing4.py"],            # measures — ...and on Flip; its own server
    ["verify_socialsafety.py"],            # measures — report and block's sheets read from the paint; its own server
    ["verify_socialcomments.py"],          # measures — comments read from the paint and on every frame; its own server
    ["verify_socialactivity.py"],          # measures — Activity's dot and a landed comment's glow read on every frame; its own server
    ["verify_sociallikes.py"],             # measures — the heart's draw and fade, the pill growing round it and a landing read on every frame; its own server
    ["verify_socialbookmarks.py"],         # measures — the toast and the ribbon read from the paint, the tab's list; its own server
    ["verify_socialreposts.py"],           # measures — the row and the line read from the paint, the count's glide on every frame; its own server
    ["verify_socialmentions.py"],          # measures — the mention read from the paint, the list's fade on every frame; its own server
    ["verify_socialapp.py"],               # measures — the steps' glide read on every frame, the rows and words read from the paint, the icon's pixels; its own server
    ["verify_socialapp2.py"],              # measures — the same file's sections 21 to 23: a wait of six seconds that is the thing read, its server started three times
    ["verify_pull.py"],                    # measures — the pull to refresh: the gap's and the page's glide read on every frame, the ring and the page's ground read off the paint; the shared server
    ["verify_socialsearch.py"],            # measures — the People rows read from the paint, a search's fade on every frame; its own server
    ["verify_socialfollow.py"],            # measures — the button's fade and draw and Home's pill read on every frame; its own server
    ["verify_socialsettings.py"],          # measures — the theme's cross-fade read off the screen on every frame, the first frames of the next page; its own server
    ["verify_socialwatching.py"],          # Watching (N4): the panel, the account, <html>, the start, sound and what plays by itself, read off the players; its own server
    ["verify_outcomes.py"],                # measures — what is painted within two seconds of a press, some eighty-five of them; its own server
    ["verify_socialmute.py"],              # measures — a card folding away, the line, the toast and Show read on every frame, words read from the paint; its own server
    ["verify_socialfirst.py"],             # measures — the steps' glide read on every frame, the drawings' turns, the hello and a face through the real Pad; its own server
    ["verify_socialpush.py"],              # measures — the card's glide read on every frame, the card and the switches read from the paint; its own server and a stand-in push service
    ["verify_socialdrawback.py"],          # measures — the faint original read off its own canvas's pixels; its own server
    ["verify_socialdrawback2.py"],         # measures — the same file's section 27: a post's page on a phone, the drawing's fit and the line on the foot read from the paint, a glide and a fade; its own server
    ["verify_socialart.py"],               # measures — the gold pill and the art head read from the paint, the taps by elementFromPoint; its own server
    ["verify_editpost.py"],                # Edit post: saving, versions, the menu, Make and the editors' Save through the site; its own server and a store of its own
    ["verify_studio.py"],                  # measures — the easel's shape read before and after its player, the tiles and arrow by elementFromPoint; its own server
    ["verify_tostudio.py"],                # measures — a save held on its way, the signal gone and back, New between them; its own server
    ["verify_tostudio2.py"],               # measures — Flip's half of the same
    ["verify_studio2.py"],                 # measures — the same file's second half, the pieces that keep themselves: a store that refuses, a photo still being read as the arrow is tapped; its own server
    ["verify_socialletters.py"],           # drawn letters' server: who writes, who reads, never listed, held; its own server
    ["verify_clouddrafts.py"],             # measures — real drawings in its own host app (v316)
    ["verify_flipspeed.py"],               # measures — pixels mid-stroke on Flip (v317)
    ["verify_sheetswipe.py"],              # touch — every sheet swipes away (v317)
    ["verify_audiosession.py"],            # measures — audio off an analyser tap
    ["verify_library.py"],                 # unrecorded
    ["verify_tappause.py"],                # measures — whether a preview stays still once tapped
    ["verify_fullfade.py"],                # measures — what is painted after a timed quiet spell, on three surfaces
    ["verify_cardfade.py"],                # measures — what is painted under the Gallery card's controls; posts to the shared server
    ["verify_onefull.py"],                 # measures — the Gallery's and Library's full screen against the link page's; posts to the shared server
    ["verify_replayspeed.py"],             # measures — progress over wall time at each speed; posts to the shared server
    ["verify_plays.py"],                   # measures — a drawing on a loop still playing past its end, read off its players; posts to the shared server
    ["verify_padrepeat.py"],               # measures — each round read on every frame, the music's starts; posts to the shared server
    ["verify_postmoment.py"],              # measures — the posted moment read on every frame; posts to the shared server
    ["verify_wrap.py"],                    # the Post sheet's Wrap row, the picture and the link page at rest; posts to the shared server
    ["verify_postchoices.py"],             # measures — the Post sheet's five buttons, what stands over them read on every frame; a site of its own (namesite)
    ["verify_sheetstill.py"],              # measures — the Post sheet's top, pills and Post read on every frame, its bars shown; posts to the shared server
    ["verify_rewrap.py"],                  # Wrap it again: the editors wrap-only, the server's refusals, the site's menu; posts to the shared server, and its own site
    ["verify_wrappaper.py"],               # Wrap, wrapping paper: the shelf, See-through, the post, the link page, wrapping again; posts to the shared server
    ["verify_wrapopen.py"],                # measures — the paper coming off read on every frame, Comes off, the Open tag; posts to the shared server
    ["verify_linkpage.py"],                # measures — the way back and the caption read from the paint; its own server, and posts to the shared one
    ["verify_firstlook.py"],               # measures — a long drawing's first look: the picture, the box, the frames with the CPU 4x slower; posts to the shared server
    ["verify_captions.py"],                # measures — the caption's glide read on every frame, its paint; posts to the shared server
    ["verify_letters.py"],                 # measures — the line writing itself read on every frame, the guides' paint; posts to the shared server
    ["verify_bloobyletters.py"],           # words written in time by the editors' own clock, on both
    ["verify_text.py"],                    # measures — words written over real time, the sheet's rise read on every frame
    ["verify_videoexport.py"],             # measures — records real WebM in Chromium and reads its tracks
    # A credit at the end (I28, the owner's "Yes to all", Dec 18): its own server, the site at home.
    ["verify_credit.py"],                  # measures — records real WebM in Chromium and reads its sound, fading
    # The site, locked (the owner's "All yes", Dec 18): its own server, restarted with the lock on.
    ["verify_lock.py"],                    # measures — the splash read until it rests, the line's ink off the paint; its own server
    # store: posts through both editors' sheets to the shared server (one
    # unticked, one ticked, per surface) and reads the listing back, so it
    # stays out of verify_deletion_foundation's batch.
    ["verify_gallery.py", "verify_tilereport.py"],   # v304: the public gallery, opt-in; Report on every tile
    # store: posts public fixtures, fetches payloads to count plays, and
    # plants old views straight into the shared database.
    ["verify_hot.py"],                     # v304: search, and Hot by counted plays
    ["verify_player_photo.py", "verify_sharecard.py"],
    ["verify_visual.py"],                  # measures
    ["verify_flipmotion.py"],              # measures
    ["verify_motion.py"],                  # measures — frames per transition, rAF
    ["verify_framecache.py"],              # measures
    ["verify_parity.py"],                  # measures
    ["verify_watchfull.py"],               # measures — what is painted after a timed quiet spell, in both editors
    ["verify_audio.py", "verify_seam.py", "verify_loopcap.py", "verify_audiostate.py"],
    ["verify_gifenc.py", "verify_muxer.py", "verify_mp4.py", "verify_flipmeta.py"],
    ["verify_feed.py", "verify_media.py", "verify_storage.py", "verify_privacy.py",
     # store: verify_deletion_foundation runs LAST here and brings its own
     # local-media server, on its own port with an isolated media root, because
     # it calls sweep_orphans with dry_run=False. Pointed at a shared root it
     # deletes other suites' media — observed doing exactly that. It must never
     # share a store with verify_media or verify_storage, which is also why it
     # cannot just take the ambient backend: verify_storage asserts the default
     # instance stores media INLINE.
     "verify_deletion_foundation.py"],
    ["verify_csp.py", "verify_csrf.py", "verify_race.py", "verify_prefix.py",
     "verify_delivery.py", "verify_surfaces.py",
     # own server on 5019, which it stops to go offline for real
     "verify_offline.py"],
    ["verify_version.py", "verify_migrations.py", "verify_postgres.py", "verify_health.py",
     "verify_letterrace.py",                 # the races on PostgreSQL where one is named (verify_draftrace's way)
     "verify_atonce.py",                     # the same, of a post: a site of its own, in process
     "verify_brand.py"],                     # the names from social/brand.py: the app in-process, both chains
    # store: externalised and backfill each boot TWO instances and post through
    # them, so they are kept out of verify_deletion_foundation's batch.
    ["verify_externalised.py", "verify_backfill.py", "verify_mediaauthz.py"],
    ["verify_cssplit.py"],                 # measures
    ["verify_keys.py", "verify_strokegroups.py", "verify_sheetfit.py",
     "verify_apiedges.py", "verify_txcontract.py", "verify_assetcache.py",
     "verify_mimeparity.py", "verify_socialinput.py", "verify_previewcache.py",
     "verify_letterpages.py",              # in process, on a temp SQLite file of its own
     "verify_peoplepages.py"],             # the same: the people lists' pages (B04)
    ["verify_jsstrip.py"],                 # unrecorded
    ["verify_firstopen.py"],               # measures — what a first open asks for by its boot mark, which a busy box moves
    ["verify_s3.py"],                      # unrecorded
    ["verify_layout.py"],                  # measures — geometry at eight widths
    ["verify_drafts.py"],                  # measures — multi-second settles
    ["verify_tween.py"],                   # measures
    ["verify_inbetween.py"],               # measures — geometry through the middle
    ["verify_liquify.py"],                 # measures
    ["verify_sharedrules.py", "verify_theme.py", "verify_boot.py",
     "verify_identity.py"],                # v303: the manifest, icons and theme-color
    ["verify_nametab.py"],                 # unrecorded
    ["verify_hello.py"],                   # measures — a hello that waits out its own wave
    ["verify_recolor.py"],                 # measures — the colour's run read on every frame, real touch drags
    ["verify_drawtiles.py"],               # measures — painted targets, the fold read on every frame
    ["verify_drawerreveal.py"],            # measures — the page read on every frame as each tile and door opens
    ["verify_drawerside.py"],              # measures — the drawing's slide read on every frame, drawers beside it
    ["verify_photoblur.py"],               # measures — the photo's soft edge read off the paint, every surface it shows on
    ["verify_papers.py"],                  # measures — the paper's grain read off the paint, every surface it shows on
    ["verify_penpaper.py"],                # measures — the pens on the papers read off the paint, every painter
    ["verify_watercolor.py"],              # measures — the water read off its own state, every painter, partway too
    ["verify_wateredge.py"],               # the edge of a wet place, on the engine alone; and never a start on clear water
    ["verify_flipwater.py"],               # measures — each Flip page's water read off its paint, every player and file
    ["verify_waterpaper.py"],              # measures — every ground a canvas is painted in, from the first frame, and its glide as the brush is picked
    ["verify_letitdry.py"],                # measures — the drop's breath and the drying's time-lapse, on the clock
    ["verify_waterahead.py"],              # measures — a painting's water on its helper, the brush held to its paint, every player
    ["verify_drawerstays.py"],             # measures — a drawer's fade read while the pen is down and as a tap ends
    ["verify_sidetabs.py"],                # measures — painted dots at the tabs' seam, their fade while the pen is down, every frame of a page's first second
    ["verify_recolorplay.py"],             # measures — every replay read on every frame, the exports decoded
    ["verify_menu.py"],                    # measures — painted targets, waits out each page and Undo
    ["verify_contrast.py"],                # measures — painted grounds, photographed with the words hidden (light)
    ["verify_contrastdark.py"],            # measures — the same, in dark (verify_contrast.py's other half)
    ["verify_learncard.py"],               # measures — real touch holds and mouse rests, timed
    ["verify_ask.py"],                     # measures — real touch, painted cards, timed steps
    ["verify_book.py"],                    # measures — real touch strokes, painted pages, canvas pixels
    ["verify_glide.py"],                   # measures — the nib's place on every animation frame
    ["verify_tray.py", "verify_select.py", "verify_pillfit.py",
     "verify_flipdraft.py", "verify_fuzz.py"],
    ["verify_onepill.py"],                 # measures — painted pixels and sub-pixel geometry
    ["verify_galib.py"],                   # measures — painted focus rings, glass, text on real pixels
    # store: posts four rejected payloads and one accepted one to the shared
    # server, so it stays out of verify_deletion_foundation's batch.
    ["verify_medialimits.py"],
    ["verify_sweepjob.py"],                # unrecorded
    ["verify_mediareport.py"],             # CLI subprocess, own temp database
    ["verify_pointerpad.py"],              # real CDP input on the Pad (SK312-002)
    # store: drives a CLI as a subprocess against its own temp database, so it
    # wants no neighbour's server or schema in the way.
    ["verify_takedown.py"],
    ["verify_hostseams.py"],               # unrecorded
    ["verify_hostconfig.py"],              # unrecorded
    ["verify_beading.py"],                 # measures — alpha profiles
    ["verify_pagespan.py"],                # unrecorded
    ["verify_sizeclass.py"],               # measures
    ["verify_compactops.py"],              # measures
    ["verify_fill.py"],                    # measures
    ["verify_waits.py"],                   # measures — how long settle holds a page
    ["verify_input.py"],                   # unrecorded
    ["verify_smudgeblur.py"],              # measures
    ["verify_reveal.py"],                  # measures — canvas pixels: the page before, faint while Reveal is held
    ["verify_stamps.py"],                  # measures
    ["verify_icons.py"],                   # measures — rasterised ink boxes
    # After v326: the whole-app review's edges and words, and one music editor.
    # All five reached main in no batch, so the v327 run would have refused to
    # start; release_run.py --dry-run said so before this line.
    ["verify_ownbytes.py"],                # measures -- two tabs of one browser, a sweep five seconds after a file is let go
    ["verify_ownbytes2.py"],               # measures -- the same file's sections 10 on: a tab that answers nothing for a while, a picture check held a second and a half, half a minute of real time for a clock set back
    ["verify_ownbytes3.py"],               # measures -- the same file's sections 17 on: a refusal ten seconds late, a store slowed by seconds, a tab's own tidying five seconds on
    ["verify_ownbytes4.py"],               # measures -- the same file's section 19: a store that refuses, or takes five seconds, and what is asked again by the clock
    ["verify_twotabs.py"],                 # measures -- two and three tabs of one browser, each answering the others inside a third of a second
    ["verify_twotabs2.py"],                # measures -- the same file on Flip
    ["verify_flipbytes.py"],               # measures -- a store that hangs, refuses and is slow, and what a sweep takes
    ["verify_bloob.py"],                   # measures -- canvas pixels: each letter of a field against its ink; a glide, and a keyboard stood in
    ["verify_padbloob.py"],                # measures -- a glide filmed by its frames' own clock, a take's clock held, a keyboard stood in
    ["verify_flipbloob.py"],               # measures -- the same on Flip: its glide held and filmed, its pages with it, a phone's keyboard stood in
    ["verify_postbloob.py"],               # in process, a database of its own
    ["verify_songsonce.py"],               # in process, a database of its own; two at once on PostgreSQL
    ["verify_bloobdoor.py"],               # measures -- a first frame against the last, dot for dot; words going to mist, read at every frame; files held back
    ["verify_sharpback.py"],               # measures -- a picture at rest laid on the end of its play; a page left still
    ["verify_bloobfront.py"],              # measures -- a paper turned over, read at every frame; ink counted as it is painted
    ["verify_bloobback.py"],               # measures -- words faint under a pen, painted; a pill that folds; an editor's frame waited for
    ["verify_bloobpaper.py"],              # measures -- a lower edge under a finger, and gliding as a line is written, read at every frame
    ["verify_bloobpost.py"],               # measures -- the site in a browser: a glide's own clock, painted ink, a keyboard stood in on the page over a frame
    ["verify_bloobread.py"],               # measures -- the same, where a post is watched: ink against what was typed, a tab's edge at three densities, a page held up
    ["verify_findbloob.py"],               # in process, a database of its own
    ["verify_socialbloobs.py"],            # measures -- the site in a browser: a lit word against its ink, in five styles
    ["verify_signed.py"],                  # measures -- the site in a browser: a flight's own clock, painted ink a frame at a time, a page held up
    ["verify_signing.py"],                 # in process, a database of its own
    ["verify_problem.py"],                 # in process, a database of its own
    ["verify_nameplace.py"],               # measures -- a name under a finger's touch, move by move, and what a tap after a flick is
    ["verify_quietline.py"],               # measures -- the site in a browser: a post's line opening, what is painted round it, a finger's room, the page's own scroll
    ["verify_ownink.py"],                  # measures -- the site in a browser: a line opening a frame at a time, what is painted round every word of a full screen
    ["verify_ways.py"],                    # measures -- the site in a browser: a flight's own clock, painted ink a frame at a time, on browsers at three scales
    ["verify_tide.py"],                    # measures -- the same: how far up a paper the water stands at each moment of a flight
    ["verify_still.py"],                   # measures -- the same: how far out the rings are at each moment of a flight
    ["verify_wind.py"],                    # measures -- the same: which way the threads go, and how far, between two moments of a flight
    ["verify_pen.py"],                     # measures -- the same: where a nib is at every frame of a flight, and how light it is
    ["verify_told.py"],                    # in process, a database of its own, and in a browser
    ["verify_bloobyhelp.py"],              # in process, a database of its own, and in a browser
    ["verify_leap.py"],                    # measures — his leap, frame by frame
    ["verify_cloth.py"],                   # measures — the cloth he pulls off, dot by dot and frame by frame
    ["verify_start.py"],                   # measures — a new paper's words going to mist and its page turning, frame by frame
    ["verify_flower.py"],                  # measures — its petals, as painted, and what each gives
    ["verify_awake.py"],                   # in process, a database of its own, and in a browser; it waits for real seconds
    ["verify_laidonce.py"],                # who has the page laid out, read off a trace; pills, frame by frame
    ["verify_takeback.py"],                # measures — a line going back and coming, every dot of every frame, and a finger's hold
    ["verify_him.py"],                     # measures — him at the end of Home, every time he is painted
    ["verify_latestore.py"],               # measures -- a store that refuses what a flip kept there, and each save after it
    ["verify_postwords.py"],               # measures -- two tabs of one browser, as verify_twotabs
    ["verify_padedges.py"],                # measures — canvas pixels: an export mid-replay, a draft's see-through strokes
    ["verify_flipedges.py", "verify_words.py"],
    ["verify_viewedges.py"],               # store — posts public fixtures to the shared server, which verify_gallery and verify_hot count
    ["verify_music.py"],                   # measures — a preview's playhead over time, on both editors
    ["verify_musicdoors.py"],              # measures — a door's tile read on every frame
    ["verify_musicbeat.py"],               # measures — taps timed on the page's clock, a loop's next time round
    # Out of verify_musicbeat at its 600 seconds (after #665): the marks, the
    # Restart view, Snap, where the music begins, kept with the song, the words.
    ["verify_musicsnap.py"],               # measures — a settle's glide on every frame, the dots on the pixels
    # Steps 4 and 5 of the whole-drawer mock, out of verify_musicbeat, which
    # went past run_harness.sh's ten minutes a suite on CI with the click.
    ["verify_musicclick.py"],              # measures — each tick on the loop's audio clock, each dot lit as its speakers play it
    ["verify_musictempo.py"],              # measures — the beat marks read on every frame, a reload's autosave
    # Step 6: the taller box, the wave filling it, pinch to zoom.
    ["verify_musictall.py"],               # measures — the box read on every frame, the wave's pixels on every frame
    # Step 7: the drawing in its lane (the Pad's inks, Flip's pictures).
    ["verify_musiclane.py"],               # measures — the lane's pixels, its height read on every frame of the box's glide
    # Step 8: songs in three, the ears hearing them and the drawer counting in them.
    ["verify_musicthree.py"],              # measures — the click's ticks on the audio clock, where the 4 and the 3 sit as the words change
    # Step 2 of the music plan: the timeline, the Restart view, Cut on silence.
    ["verify_musictimeline.py"],           # measures — the view read on every frame, a preview's playhead over time
    # Step 3: Skribl's ears, the pick on the beat heard.
    ["verify_musicears.py"],               # measures — the loop and the beat marks read on every frame, a reload's autosave
    # The loop's own Undo and Redo, the bin's Undo, the ends' reach.
    ["verify_follow.py"],                  # measures — a strip's blocks gliding read on every frame, a song and its drawing's clock side by side, a line held by touch
    ["verify_wholesong.py"],               # measures — a posted song's samples against its own, and when it ends, by what reaches the speakers
    ["verify_videopage.py"],               # measures — the video's page and its file, frame against frame, and the frame's glide
    ["verify_musicundo.py"],               # measures — a nudge 40ms into a settle's 200ms glide, the draft's store as it saves
    # A song's text and its bytes made and kept off the page (the owner: "do
    # the song speed for both editors"), and the page doing both without a worker.
    ["verify_songoff.py"],                 # measures — a worker's 20 s deadline read on the clock
    # The owner's desk test (Nov 6): a take undone to nothing ends, a blank
    # base is not ink; the canvas fit as if every drawer were shut.
    ["verify_emptytake.py"],               # measures — a fresh take's first point on the clock
    ["verify_drawerfit.py"],               # measures — the canvas's box before and after a fit
    # The owner's seven yeses (after v326): one name each, the Post title from
    # the name, New Skribl's way back on both editors.
    ["verify_names.py", "verify_posttitle.py", "verify_newundo.py"],
    # Undo on a long drawing or a busy Flip page, from a kept copy (polish list item 2).
    ["verify_undofast.py"],
    # The Pad opening a long drawing without a freeze (the posting mock's 2b).
    ["verify_padopen.py"],                 # measures — the frames and the long tasks while it opens, the CPU 4x slower
    # A line drawn before the editor's pen has come (FUTURE.md 6bo, 5).
    ["verify_earlypen.py"],                # measures — when each point of it was drawn, beside the moment the screen gave it
    # Flip opening a long Flip without a freeze (FUTURE.md 6y).
    ["verify_flipopen.py"],                # measures — the frames and the long tasks while the strip paints, the CPU 4x slower
    # After v328: the glowing dot on Flip's Draw on pages, everywhere (the owner's C).
    ["verify_flipnib.py"],                 # store — posts a public Flip and reads it in the feed
    # Match the beat (after v329, the owner: "all yes"): Flip's Beat speed.
    ["verify_flipbeat.py"],                # measures, store — each round's first page against the song's clock; posts a public Flip and reads it in the feed
    # A bigger canvas, sharp (after v329, the owner's B).
    ["verify_bigcanvas.py"],               # measures — the canvas read on every frame while its bitmap is made again; a window dragged through eight sizes
    # Draw in full screen, on a desk (after v329, the owner's A).
    ["verify_drawfull.py"],
    # No click where the sound starts or stops (after v329, the owner: "All yes").
    ["verify_soundfade.py"],               # measures, store — what reaches the speakers, sample by sample; posts a public Pad and plays it in the feed
]


#: A skip that some OTHER lane proves. Keyed by suite, valued by the CI job in
#: .github/workflows/harness.yml that runs it in an environment where it cannot
#: skip. Adding a suite here is a claim that the job exists and gates on it —
#: verify_docs.py checks the job name is really in the workflow.
SKIP_COVERAGE = {
    "verify_mp4.py": "mp4",
    "verify_postgres.py": "postgres",
}


def tree_files():
    out = subprocess.run(["find", ".", "-type", "f"], cwd=ROOT,
                         capture_output=True, text=True, check=True).stdout.split("\n")
    keep = []
    for line in out:
        if not line:
            continue
        rel = line[2:] if line.startswith("./") else line
        if rel.startswith(".git/") or rel.startswith("instance/"):
            continue
        if "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        if rel in GENERATED:
            continue
        keep.append(rel)
    return sorted(keep)


def mp4_attestation(frozen):
    """What the seal can honestly say about H.264, for THIS tree.

    verify_mp4.py SKIPS wherever the browser has no H.264 encoder, which was
    every Chromium the harness drove until build 1243 (Chrome 153, Playwright
    1.63, Oct 30). Where it runs, it reports with the rest, and neither the
    hold nor the release status waits on this file (external_coverage() reads
    skipped suites only); RELEASE.md's `mp4 (H.264)` line still prints it, as
    real Chrome's evidence beside the local run rather than instead of it. The CI job
    `mp4 (real Chrome)` exists to cover it and does — and an audit of v278
    pointed out that its result never reached the sealed archive, so the seal
    said "skipped 1" and nothing about whether the gap had been closed
    elsewhere. A reader could not tell "not covered" from "covered somewhere
    you cannot see".

    The attestation is that job's answer, written as a file it produces. THE
    TREE HASH IN IT MUST MATCH THE ONE THIS RUN FROZE — an attestation for a
    different tree is evidence about different code, and accepting one would be
    worse than having none, because the seal would then assert coverage it does
    not have.

    Returns a single line for RELEASE.md. It never raises and never blocks a
    release: whether an unverified MP4 path is shippable is a product decision,
    and the seal's job is to state the fact, not to make it.
    """
    return read_attestation(ATTESTATION, frozen, "channel", MP4_ADVICE)


def postgres_attestation(frozen):
    """What the seal can honestly say about PostgreSQL, for THIS tree.

    Same argument as mp4_attestation() above, one lane later and three outside
    reviews after it. verify_postgres.py skips wherever no cluster is reachable
    — which is the DESIGNED local configuration, since running one during a
    seal perturbs the browser timing suites (WORKING-AGREEMENTS.md records the measurement:
    verify_hold's worst frame deviation goes 1ms -> 32ms with the cluster up).
    The `postgres` CI job runs it in an environment this one lacks.

    Until this existed the seal could say only that the suite was skipped and
    CLAIMED by that job — the EXISTENCE of a job, not a result — so no local
    run could ever reach FULL RELEASE PASS however green the lane was. That was
    truthful and incomplete, and incomplete in a way that made the strongest
    label unreachable by construction rather than by evidence.

    The tree hash is load-bearing here exactly as it is for mp4: an attestation
    naming a different tree is evidence about different code, and is refused.
    """
    return read_attestation(PG_ATTESTATION, frozen, "engine", PG_ADVICE)


def read_attestation(path, frozen, where, advice):
    """One reader for every external lane's attestation.

    ONE function rather than one per lane, because the rule they enforce is the
    single thing that makes any of them evidence: the file must name the tree
    this run froze. A second copy of that comparison is a second place it could
    be written slightly differently, which is the duplication that produced
    every finding this release answered.

    Never raises and never blocks a release. Whether an unverified path is
    shippable is a product decision; the seal states the fact.
    """
    f = ROOT / path
    if not f.is_file():
        return f"NOT VERIFIED for this tree — no attestation. {advice}"
    fields = {}
    for line in f.read_text(encoding="utf-8").splitlines():
        if ":" in line:
            k, _, v = line.partition(":")
            fields[k.strip().lower()] = v.strip()
    got = fields.get("tree", "")
    if got != frozen:
        return (f"STALE — the attestation describes tree {got[:12] or '?'}, "
                f"this release is {frozen[:12]}. Evidence about different code.")
    if fields.get("result", "").upper() != "PASS":
        return f"FAILED on {fields.get(where, '?')} — {fields.get('result')}"
    return (f"verified on {fields.get(where, '?')}, "
            f"{fields.get('assertions', '?')} assertions, "
            f"{fields.get('generated', 'time unknown')}")


def hold_for_lanes(frozen, skipped, seconds, *, sleep=time.sleep, clock=time.monotonic,
                   say=print):
    """Wait, before the final render, until every external lane attests THIS tree.

    THE SEAL'S MARGIN IS ENGINEERED HERE, NOT LUCKY (V303-PROC-001; the final
    acquisition review of v303). The two lane attestations are written by CI
    on the runner and carried into harness/ by hand while the run is going;
    the v303 seal's last batch rendered two minutes after the PostgreSQL one
    landed, because the run had been paused at a --budget slice boundary and
    the last slice ran straight through. The record was sound -- the file was
    in the tree first -- but the margin was timing, not design.

    This is the design: called once, after the last batch and before the
    render reads the attestations, it re-reads them every 30 seconds until
    none is pending or `seconds` have passed, saying which lanes it is waiting
    for and where to put them. It never fabricates: an expired hold renders
    exactly what a run without one would -- LOCAL PASS with the lanes named as
    pending -- and says that the hold expired. Returns the lanes still pending.
    `seconds` of 0 is no hold, which is what a run nobody dispatched CI for
    wants. `sleep` and `clock` are parameters so verify_docs can drive this
    without waiting.
    """
    if not seconds:
        return external_coverage(frozen, skipped)[1]
    deadline = clock() + seconds
    while True:
        pending = external_coverage(frozen, skipped)[1]
        if not pending:
            say("every external lane attests this tree; rendering")
            return []
        if clock() >= deadline:
            say(f"HOLD EXPIRED after {seconds:.0f}s with lanes still pending: "
                + "; ".join(pending) + " -- rendering as pending, which the record says")
            return pending
        say("holding before the final render for: " + "; ".join(pending)
            + "\n  write each lane's attestation into harness/ from its CI job's own "
              "cat step (docs/SESSION-CONTEXT.md section 4); rechecking in 30 s")
        sleep(30)


def external_coverage(frozen, skipped):
    """Which mandatory EXTERNAL lanes have tree-bound evidence in hand.

    The local run proves what ran locally. Two kinds of coverage live outside it
    and they are NOT the same kind of thing, so they are never summed:

      ATTESTED — the lane writes a file naming the tree it describes, and
      read_attestation() refuses one for a different tree, so a local run can
      actually CHECK it. Both mandatory lanes do this now: `mp4` writes
      harness/MP4-ATTESTATION.txt and `postgres` writes
      harness/POSTGRES-ATTESTATION.txt.

      CLAIMED — SKIP_COVERAGE says some CI job runs a suite this environment
      skipped. Nothing a local run can read says that job was green on this
      tree. verify_docs.py checks the job EXISTS in the workflow; existence is
      not a result. NO MANDATORY LANE IS MERELY CLAIMED ANY MORE, and this
      branch stays because that is a fact about today's lanes, not a property
      of the design: the next skip added without an attestation lands here and
      says so, instead of being quietly counted as covered.

    Returns (attested, pending) as display strings. Anything in `pending` means
    the local record cannot speak for that lane.
    """
    attested, pending = [], []
    for name in skipped:
        lane = SKIP_COVERAGE.get(name)
        if lane is None:
            pending.append(f"`{name}` — NOT covered anywhere")
        elif name in LANE_READERS:
            line = LANE_READERS[name][0](frozen)
            (attested if line.startswith("verified") else pending).append(
                f"`{name}` — {line.split(',')[0]}")
        else:
            pending.append(f"`{name}` — claimed by the `{lane}` CI job, "
                           "no tree-bound attestation reaches this run")
    return attested, pending


#: Which reader answers for which skipped suite, and the file it reads. One
#: table, used by the coverage summary AND by the per-suite rows, so the two
#: cannot disagree about whether a lane is attested.
LANE_READERS = {"verify_mp4.py": (mp4_attestation, ATTESTATION),
                "verify_postgres.py": (postgres_attestation, PG_ATTESTATION)}


def skip_row_detail(name, detail, frozen):
    """The detail cell for a skipped suite's row in RELEASE.md's table.

    The row used to carry only the LOCAL reason -- "the psycopg driver is not
    installed" -- while the header, forty lines up, said the same suite was
    verified for this tree by its CI lane. An outside audit of v312 read the
    row, filed MP4 and PostgreSQL as release gaps, and withdrew both once it
    re-read the header. The header was right and the table made the misread
    easy, so the row now says which of the two it is, from the same reader.
    """
    lane = SKIP_COVERAGE.get(name)
    if lane is None:
        return f"skipped here, NOT covered anywhere — local reason: {detail}"
    if name not in LANE_READERS:
        return (f"skipped here, claimed by the `{lane}` CI job with no "
                f"tree-bound attestation — local reason: {detail}")
    reader, path = LANE_READERS[name]
    line = reader(frozen)
    if line.startswith("verified"):
        return (f"skipped here; externally attested for the tested tree: "
                f"{line} (`{path}`) — local reason: {detail}")
    return (f"skipped here, NOT attested for this tree: "
            f"{line.split(' — ')[0]} — local reason: {detail}")


class TreeMoved(Exception):
    """The tree changed under a run, between a batch and a suite's run alone:
    the run stops, as it does between batches."""


def suite_rows(out):
    """run_harness.sh's aggregate lines in `out`: [(name, kind, detail, said)].

    `kind` is "pass", "skip" or "FAIL"; `said` is the runner's own word.
    `(\\w+) — ` used to be the status pattern, which silently failed to
    match run_harness.sh's own skip line:
      verify_mp4.py: SKIPPED (0 assertions) — no H.264 profile supported
    The parenthetical breaks \\w+, so a DECLARED skip with a stated reason
    was recorded as "reported nothing" — turning the one thing the runner
    explained into the one thing the report could not.
    """
    got = []
    for m in re.finditer(r"^  (verify_\S+): (.+?) — (.*)$", out, re.M):
        name, said, detail = m.group(1), m.group(2).strip(), m.group(3).strip()
        if said.upper().startswith("SKIP"):
            kind = "skip"
        elif said == "ok" and re.match(r"(\d+)/(\d+) passed", detail):
            kind = "pass"
        else:
            kind = "FAIL"
        got.append((name, kind, detail, said))
    return got


def again_alone(batch_rows, silent, run_alone):
    """A SUITE RED IN ITS BATCH RUNS ONCE MORE, ALONE, BEFORE IT COUNTS.

    The owner, Dec 7, after the v331 seal had taken six starts and fifteen
    hours ("this is going to take 3 days"): "Yes, add the re-run-alone rule".
    One red anywhere used to end a run of six and a half hours, and three of
    those six starts ended on a check green alone straight after: a box's
    timing, not the tree (DECISIONS.md, v331). Each suite that is red in its
    batch, or reported nothing, runs again alone on the same frozen tree:

      green alone   the run carries on. The suite counts with its alone
                    run's assertions, as "red, then green alone": named on
                    the result line, in its own section of RELEASE.md and in
                    the docs' stanza, both runs' details and logs kept.
      red again     a failure, as it always was.
      nothing again it reported nothing, as it always was.

    A SECOND CHANCE, AND SAID SO. run_parallel.py re-runs a red alone to take
    the load of its neighbours away and never counts the green as ok; the
    suites that measure already run alone here, so for them this is a second
    chance and nothing else, which is why the record names every suite it
    saved. THE FIRST RED IS NEVER ERASED (the outside reviewer of v325,
    QA-001): the batch's diagnostics keep its failing lines and its log.

      batch_rows  [(name, kind, detail)] as the batch reported them
      silent      the batch's suites that reported nothing
      run_alone   name -> (rows, log): the suite run again alone, its rows as
                  suite_rows() reads them (said dropped), and where its whole
                  output was kept
    Returns (rows, again): the batch's rows with each suite's alone result in
    place of its red (a suite silent twice has none), and one record per
    suite run again: {"suite", "first", "alone", "log", "green"}.
    """
    rows, again = list(batch_rows), []
    for name in [r[0] for r in batch_rows if r[1] == "FAIL"] + list(silent):
        first = next((r[2] for r in batch_rows if r[0] == name), "reported nothing")
        got, log = run_alone(name)
        mine = next((r for r in got if r[0] == name), None)
        green = bool(mine) and mine[1] == "pass"
        again.append({"suite": name, "first": first,
                      "alone": mine[2] if mine else "reported nothing",
                      "log": log, "green": green})
        rows = [r for r in rows if r[0] != name]
        if mine:
            rows.append((name, "again" if green else "FAIL",
                         f"{mine[2]} alone; red in its batch: {first}"))
    return rows, again


def release_status(ok, pending, state):
    """The headline, which must never outrun the evidence under it.

    A bare `PASS` was read — correctly, by an outside review — as a claim about
    the whole release when the predicate behind it only ever covered the local
    suite ledger: a skip lands in `skipped`, never in `failed`, and the MP4
    attestation is rendered beside the result rather than gating it. That is a
    deliberate design (the seal states the fact, it does not make the shipping
    decision) and the defect was the WORD, not the gate. So the gate is
    unchanged and the label is split.

    AND IT TOOK THE SOURCE STATE LAST, having been written without it. `state`
    was not a parameter, so a run on a DIRTY tree printed

        release status   FULL RELEASE PASS
        source state     DIRTY, --allow-dirty used (...) — NOT A SEALABLE RUN

    two lines apart, in that order, with the strongest label on top. The line
    underneath was right and nobody reads the small print first. The same held
    for `unknown`: a run that could not establish what the tree was still
    claimed the full pass.

    `generated-only dirty` stays sealable, because that IS the process working
    — the mid-run attestation write that source_state() exists to distinguish.
    """
    if not ok:
        return "FAIL"
    # NOT SEALABLE outranks EXTERNAL COVERAGE PENDING: a lane can be attested
    # later, but nothing later makes an unrecorded tree reproducible.
    if state == "dirty":
        return "NOT SEALABLE — WORKING TREE DIRTY"
    if state == "unknown":
        return "NOT SEALABLE — WORKING TREE STATE UNKNOWN"
    if pending:
        return "LOCAL PASS — EXTERNAL COVERAGE PENDING"
    return "FULL RELEASE PASS"


def source_state():
    """('clean' | 'generated-only dirty' | 'dirty', [paths]) for the working tree.

    "Dirty" means two opposite things here and a bare -dirty suffix reported
    them identically — the v282 seal recorded `0d88605-dirty` and an outside
    audit could not tell which it was.

      GENERATED files are written into the tree BY the release itself.
      harness/MP4-ATTESTATION.txt is dropped in DURING the run so RELEASE.md can
      report the H.264 result on the tree it describes, and RELEASE.md and
      LAST-RUN.txt are written at the end. Dirt there is the process working.

      Everything else is source no commit records, which is the reproducibility
      hole the audit was actually pointing at.

    The audit's original wording — "require a clean working tree" — would have
    forbidden the mid-run attestation write that v282's own process fix requires,
    so the rule is narrowed to the second case and the first is enumerated rather
    than trusted.
    """
    # RETRIED, AND THE REASON KEPT. A single failed `git diff` used to degrade
    # silently to "unknown", which RELEASE.md then printed as the specific
    # claim "not a git checkout" — a statement that was FALSE in sealed
    # evidence the one time it fired. The tree was a checkout; git simply did
    # not answer, most likely because another git process held the index lock
    # (this runs at the start of every slice, and a seal is easy to poll
    # alongside). A transient lock must not turn into an assertion about the
    # repository, so it retries once and then says what actually happened.
    # NOT A CHECKOUT IS SAID AS ONE. Outside a repository `git diff HEAD` does
    # not fail cleanly: it falls back to comparing two paths, prints its usage,
    # and the last line of that usage became the reason. The v328 auditor ran
    # the source zip (no .git, by design) and read `unknown ['    --output
    # <file>       output to a specific file']` (AUD-001). The state was right,
    # never clean; the reason was noise. So git is asked first where the
    # checkout is: no repository, or a repository whose top is not ROOT (an
    # archive unpacked inside somebody else's clone, whose files git would
    # list against the wrong tree), is named as that.
    try:
        top = subprocess.run(["git", "-C", str(ROOT), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=30)
    except Exception as exc:
        return "unknown", [f"git could not be run: {type(exc).__name__}"]
    if top.returncode != 0 and "not a git repository" in (top.stderr or ""):
        return "unknown", ["not a git checkout (an unpacked archive has no .git)"]
    if top.returncode == 0 and pathlib.Path(top.stdout.strip()).resolve() != pathlib.Path(ROOT).resolve():
        return "unknown", [f"not its own checkout: inside {top.stdout.strip()}"]

    why = "git did not answer"
    for attempt in (0, 1):
        try:
            out = subprocess.run(["git", "-C", str(ROOT), "diff", "--name-only", "HEAD"],
                                 capture_output=True, text=True, timeout=30)
        except Exception as exc:
            why = f"git could not be run: {type(exc).__name__}"
        else:
            if out.returncode == 0:
                break
            err = (out.stderr or "").strip().splitlines()
            why = err[-1] if err else f"git exited {out.returncode}"
        if attempt == 0:
            time.sleep(2)
    else:
        return "unknown", [why]
    dirty = sorted(p for p in out.stdout.split("\n") if p.strip())

    # A FILE CAN BE IN THE FROZEN HASH AND IN NO COMMIT, and this said `clean`
    # about a tree like that. The two halves disagreed about what "the tree"
    # means: tree_hash() walks tree_files(), which is `find . -type f` minus a
    # few prefixes, so it hashes whatever is ON DISK — while this asked `git
    # diff --name-only HEAD`, which reports only files git already TRACKS.
    # An untracked file therefore entered the hash without ever reaching this
    # list, and the sealed record claimed a clean tree whose hash cannot be
    # reproduced from the commit it names. That is the whole point of the hash.
    #
    # DERIVED FROM tree_files() RATHER THAN RESTATED, so the two cannot drift.
    # The rule is one sentence: every file in the hash is either tracked and
    # accounted for above, or in GENERATED (which tree_files() already drops).
    # Anything else is source no commit records, which is exactly what the
    # "dirty" half of this function was written to name.
    ls = subprocess.run(["git", "-C", str(ROOT), "ls-files"],
                        capture_output=True, text=True, timeout=30)
    if ls.returncode != 0:
        err = (ls.stderr or "").strip().splitlines()
        return "unknown", [err[-1] if err else f"git ls-files exited {ls.returncode}"]
    tracked = {p for p in ls.stdout.split("\n") if p.strip()}
    untracked = sorted(f for f in tree_files() if f not in tracked)

    if not dirty and not untracked:
        return "clean", []
    source = [p for p in dirty if p not in GENERATED] + untracked
    return ("dirty", sorted(set(source))) if source else ("generated-only dirty", dirty)


def tree_hash():
    inner = "".join(
        f"{hashlib.sha256((ROOT / f).read_bytes()).hexdigest()}  {f}\n"
        for f in tree_files())
    return hashlib.sha256(inner.encode()).hexdigest()


def preflight(env=None):
    """What would sink a three-hour run in its first minute, asked first.

    The v329 seal's first start used the system python3, which has no Flask:
    every batch failed in seconds and the run had to start over. Each batch is
    run_harness.sh, which runs `python3` from PATH, so this asks THAT python3
    for Flask and a Chromium that launches. It also asks that nothing else is
    running a server or a browser here, since a neighbour is the load the
    timing suites read as a slow frame (WORKING-AGREEMENTS, "Sealing a
    release"), and that run_harness.sh's port is free. Returns the problems,
    each one line; none means go.
    """
    env = env or os.environ
    problems = []
    probe = ("import flask\n"
             "from playwright.sync_api import sync_playwright\n"
             "p = sync_playwright().start(); b = p.chromium.launch(); b.close(); p.stop()\n")
    try:
        r = subprocess.run(["python3", "-c", probe], cwd=ROOT, env=env,
                           capture_output=True, text=True, timeout=90)
        if r.returncode != 0:
            last = (r.stderr or r.stdout).strip().splitlines()[-1:] or ["no output"]
            problems.append(f"the python3 on PATH cannot import Flask or launch Chromium: {last[0][:200]} "
                            f"(put the venv first: PATH=/tmp/skribl-venv/bin:$PATH)")
    except (OSError, subprocess.TimeoutExpired) as exc:
        problems.append(f"the python3 on PATH did not answer: {exc}")
    # By what each process IS (its command name, or the script python runs),
    # never by words anywhere in its arguments: a shell whose command line
    # merely names this file is this run's own parent. This run's ancestors and
    # finished processes (state Z, the probe's own browser being reaped) are
    # not neighbours.
    try:
        ps = subprocess.run(["ps", "-eo", "pid=,ppid=,stat=,comm=,args="],
                            capture_output=True, text=True).stdout
    except OSError:
        ps = ""
    procs = {}
    for line in ps.splitlines():
        f = line.split(None, 4)
        if len(f) >= 4 and f[0].isdigit():
            procs[int(f[0])] = (int(f[1]), f[2], f[3], f[4] if len(f) > 4 else "")
    mine, pid = set(), os.getpid()
    while pid in procs and pid not in mine:
        mine.add(pid)
        pid = procs[pid][0]
    for pid, (_, stat, comm, args) in sorted(procs.items()):
        if pid in mine or stat.startswith("Z"):
            continue
        argv = args.split()
        script = next((a for a in argv[1:] if not a.startswith("-")), "") if comm.startswith("python") else ""
        what = None
        exe = pathlib.Path(argv[0]).name if argv else ""
        if exe in ("chrome", "headless_shell", "headless_shell.real", "firefox", "MiniBrowser") or comm.startswith(("chrome", "headless_shell")):
            what = "a browser"
        elif comm == "postgres":
            what = "PostgreSQL"
        elif comm.startswith("python") and "flask" in argv[1:4] and "run" in argv:
            what = "a Flask server"
        elif comm == "run_harness.sh" or "run_harness.sh" in argv[:2] or (argv[:1] == ["bash"] and argv[1:2] and argv[1].endswith("run_harness.sh")):
            what = "run_harness.sh"
        elif script.endswith(("run_parallel.py", "release_run.py")) or script.endswith(".py") and pathlib.Path(script).name.startswith("verify_"):
            what = pathlib.Path(script).name
        if what:
            problems.append(f"{what} is already running here (pid {pid}): {args[:100]}")
    import socket
    with socket.socket() as sock:
        if sock.connect_ex(("127.0.0.1", 5001)) == 0:
            problems.append("port 5001, run_harness.sh's, is already answering")
    return problems


def ci_faces(env=None, match=None):
    """The face this run's browsers draw in: CI's, where the box prefers Inter.

    THE V331 SEAL'S FOURTH START STOPPED ON THIS BOX'S FONT, NOT THE TREE. Its
    image prefers Inter (/etc/fonts/conf.d/56-prefer-inter.conf sends
    system-ui, sans-serif, SF Pro and Segoe UI to it); GitHub's ubuntu-latest
    has none, and every row about words fitting is pinned in CI's faces
    (WORKING-AGREEMENTS, "A row about words fitting"). Two such rows were red
    in Inter and green in CI's face, and the next starts ran with
    FONTCONFIG_FILE set by hand. Now harness/ci-fonts.conf is the harness's
    own: run_harness.sh uses it on such a box unless FONTCONFIG_FILE is set,
    and this sets it the same way for the whole run, says in RELEASE.md what
    sans-serif draws in, and refuses a run that would still draw in Inter.

      env    the environment the batches get (os.environ), changed in place
      match  family -> the family fontconfig gives for it under `env`
    Returns (line, problem): the record's words, and the refusal, or None.
    """
    env = os.environ if env is None else env
    if match is None:
        def match(family):
            try:
                r = subprocess.run(["fc-match", "-f", "%{family}", family], env=dict(env),
                                   capture_output=True, text=True, timeout=30)
            except (OSError, subprocess.TimeoutExpired):
                return ""
            return r.stdout.strip() if r.returncode == 0 else ""
    if not env.get("FONTCONFIG_FILE") and match("sans-serif").startswith("Inter"):
        env["FONTCONFIG_FILE"] = str(HARNESS / "ci-fonts.conf")
    face = match("sans-serif")
    line = (f"sans-serif draws in {face or 'a face fontconfig did not name'}"
            + (f" (FONTCONFIG_FILE {env['FONTCONFIG_FILE']})" if env.get("FONTCONFIG_FILE") else ""))
    problem = (f"sans-serif still draws in {face} (FONTCONFIG_FILE "
               f"{env.get('FONTCONFIG_FILE') or 'unset'}), and CI has no Inter: "
               f"leave Inter out (harness/ci-fonts.conf)" if face.startswith("Inter") else None)
    return line, problem


def budgets(text=None):
    """run_harness.sh's time for each suite: (default seconds, {suite: seconds})."""
    sh = (HARNESS / "run_harness.sh").read_text(encoding="utf-8") if text is None else text
    default = int(re.search(r"^\s*budget=(\d+)\s*$", sh, re.M).group(1))
    over = {s: int(b) for s, b in re.findall(r'\[ "\$suite" = "(verify_\S+\.py)" \] && budget=(\d+)', sh)}
    return default, over


def near_budget(share=0.8, measured=None, text=None):
    """The suites CI times above `share` of their budget: [(suite, seconds, budget)].

    THE V331 SEAL'S FIFTH START ENDED ON ONE. verify_socialcomments, weighed
    600 s on CI (596 measured), was cut off at run_harness.sh's 600 in its
    last section, every row it had read green, hours into the run; nothing had
    said so before it. harness/shard.py's MEASURED is CI's own timing of every
    suite, re-weighed from main's runs. This box runs some a little slower
    (verify_parity 490 s there, 513 s here), so 80% there is about 85% here.
    The dry run names each, slowest share first, to raise its budget once or
    split it before a seal (WORKING-AGREEMENTS, "Sealing a release").
    """
    if measured is None:
        import shard
        measured = shard.MEASURED
    default, over = budgets(text)
    tight = [(s, secs, over.get(s, default)) for s, secs in measured.items()
             if secs > share * over.get(s, default)]
    return sorted(tight, key=lambda t: t[1] / t[2], reverse=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    # RESUME. A full aggregate runs every suite, and takes longer than some
    # execution environments — including the sandbox this is usually run in —
    # allow a single invocation; nor do they let a background process survive
    # between invocations, so the run is killed part-way and no evidence is
    # produced at all. The tempting workaround is to run batches by hand and add
    # the numbers up, which is precisely the hand-typed total this whole file
    # exists to abolish.
    #
    # Instead the run checkpoints after every batch and can be re-invoked until
    # it completes. The guarantees are unchanged, and the tree-hash one is
    # actually STRONGER: the frozen hash is stored in the checkpoint and
    # re-verified on every resume, so an edit made BETWEEN invocations aborts
    # the run exactly as an edit between batches does.
    #
    # The state file lives outside the tree by default. Putting it inside would
    # mean a file written during the run changing the hash of the tree the run
    # is about to describe — the defect GENERATED exists to prevent.
    ap.add_argument("--state", default="/tmp/skribl-release-state.json",
                    help="checkpoint path (outside the tree by design)")
    ap.add_argument("--budget", type=float, default=0.0,
                    help="seconds of wall clock before checkpointing and exiting "
                         "with 75 (incomplete); 0 means run to completion")
    ap.add_argument("--restart", action="store_true",
                    help="discard any existing checkpoint and start over")
    # A CHECKPOINT RUN DURING DEVELOPMENT IS LEGITIMATELY DIRTY; a final seal is
    # not. Both use this script, so the refusal has an escape rather than a
    # workflow that has to be abandoned — and RELEASE.md records which was used,
    # so "development run" cannot be mistaken for a seal after the fact.
    ap.add_argument("--hold-lanes", type=float, default=0.0,
                    help="seconds to hold before the final render until every "
                         "external lane attests this tree (0 = no hold); the "
                         "seal's engineered margin, see hold_for_lanes()")
    ap.add_argument("--allow-dirty", action="store_true",
                    help="proceed with uncommitted source changes (development "
                         "runs only; RELEASE.md records that it was used)")
    args = ap.parse_args()

    on_disk = sorted(p.name for p in HARNESS.glob("verify_*.py"))
    listed = [s for b in BATCHES for s in b]
    missing = [s for s in on_disk if s not in listed]
    unknown = [s for s in listed if s not in on_disk]
    dupes = sorted({s for s in listed if listed.count(s) > 1})
    if missing or unknown or dupes:
        print("BATCH COVERAGE IS WRONG — a release cannot proceed:")
        if missing:
            print("  in harness/ but in no batch :", ", ".join(missing))
        if unknown:
            print("  batched but not on disk     :", ", ".join(unknown))
        if dupes:
            print("  listed more than once       :", ", ".join(dupes))
        return 1
    print(f"batch coverage: all {len(on_disk)} suites appear exactly once")
    problems = preflight()
    faces, faces_problem = ci_faces()
    if faces_problem:
        problems.append(faces_problem)
    if problems:
        print("PREFLIGHT REFUSED — fix these before a run of hours begins:")
        for p_ in problems:
            print(f"  {p_}")
        return 2
    print("preflight      : python3 has Flask and a Chromium; nothing else running")
    print(f"faces          : {faces}")
    tight = near_budget()
    print("near budget    : " + ("; ".join(f"{s} {secs} s of its {b} on CI ({secs * 100 // b}%)"
                                           for s, secs, b in tight)
                                 if tight else "no suite above 80% of its budget on CI"))
    if args.dry_run:
        return 0

    state, paths = source_state()
    if state == "dirty" and not args.allow_dirty:
        print("REFUSED: the working tree has uncommitted changes outside the")
        print("generated-evidence set, so the hash this run is about to freeze")
        print("would describe source that no commit records:")
        for f in paths:
            print(f"    {f}")
        print("\nCommit them, or pass --allow-dirty for a development run "
              "(which says so in RELEASE.md).")
        return 1
    if state == "generated-only dirty":
        print("source state   : generated-only dirty — " + ", ".join(paths))
    elif state == "dirty":
        print("source state   : DIRTY, --allow-dirty given — " + ", ".join(paths))

    frozen = tree_hash()
    state_path = pathlib.Path(args.state)
    rows, skipped, total, failed = [], [], 0, []
    diagnostics = []
    again = []   # every suite run once more alone (again_alone), with its batch
    done = 0

    if args.restart and state_path.exists():
        state_path.unlink()
        print("checkpoint discarded (--restart)")

    if state_path.exists():
        # `saved`, NOT `state`. This used to reuse the name `state`, which 120
        # lines earlier held the WORKING-TREE state that RELEASE.md reports —
        # so a resumed run rendered its source-state line from a dict, matched
        # none of "clean"/"generated-only dirty"/"dirty", and fell through to
        # the unknown branch while `paths` still held the real file list. The
        # record then read `source state unknown (README.md)`: a false line,
        # naming a file as if it were a reason.
        #
        # It can only happen on a RESUME, so an uninterrupted run never showed
        # it and it sat here undetected until this release had to seal in
        # budgeted slices. Every slice after the first is a resume.
        saved = json.loads(state_path.read_text())
        if saved.get("frozen") != frozen:
            # Refuse rather than silently starting over: a resumed run that
            # quietly restarts on a different tree would report batches from
            # two trees under one hash, which is the exact claim this file
            # exists to make impossible.
            print(f"ABORT: the tree changed since the checkpoint was written "
                  f"({tree_hash()[:12]} != {saved['frozen'][:12]}).\n"
                  f"       Release evidence must describe ONE tree. Re-run with "
                  f"--restart to begin a fresh run on the current tree.")
            return 1
        if saved.get("batches") != [list(b) for b in BATCHES]:
            print("ABORT: the batch layout changed since the checkpoint was "
                  "written. Re-run with --restart.")
            return 1
        rows = [tuple(r) for r in saved["rows"]]
        skipped = saved["skipped"]
        total = saved["total"]
        failed = saved["failed"]
        diagnostics = saved["diagnostics"]
        again = saved.get("again", [])   # a checkpoint from before the rule has none
        done = saved["done"]
        print(f"resuming: {done}/{len(BATCHES)} batches already recorded "
              f"on tree {frozen[:12]}")

    print(f"frozen tree    : {frozen}\n")
    started = time.monotonic()

    def save(done_count):
        state_path.write_text(json.dumps({
            "frozen": frozen,
            "batches": [list(b) for b in BATCHES],
            "rows": [list(r) for r in rows],
            "skipped": skipped, "total": total, "failed": failed,
            "diagnostics": diagnostics, "again": again, "done": done_count,
        }))

    def tail(text, lines=25, chars=2500):
        # Bounded on purpose: a full Chromium batch log is thousands of lines,
        # and an unbounded dump in a release document is not a diagnostic, it is
        # a place diagnostics go to hide. The end is where the failure is.
        t = "\n".join(text.strip().splitlines()[-lines:])
        return t[-chars:] if len(t) > chars else t

    # EVERY BATCH'S FULL OUTPUT IS KEPT, beside the checkpoint and outside the
    # tree (v315). The record used to carry only a 25-line tail, which for a
    # failed suite is run_harness.sh's aggregate stanza -- the suite's NAME,
    # never the assertion that failed -- and the log itself was discarded. Each
    # seal failure this cycle then needed a re-run just to learn which check
    # broke. The failing lines now go into the record; the rest is on disk.
    log_dir = pathlib.Path(str(state_path) + ".logs")
    try:
        log_dir.mkdir(parents=True, exist_ok=True)
    except OSError:
        log_dir = None

    def failing_lines(text, limit=20):
        hits = [ln.strip()[:300] for ln in text.splitlines()
                if re.match(r"^\s*\[FAIL\]", ln)]
        return hits[:limit] + ([f"... and {len(hits) - limit} more"] if len(hits) > limit else [])

    for n, batch in enumerate(BATCHES, 1):
        if n <= done:
            continue
        if args.budget and time.monotonic() - started > args.budget:
            save(n - 1)
            print(f"\nBUDGET REACHED — checkpointed after batch {n - 1}/"
                  f"{len(BATCHES)}. Re-invoke to continue; the frozen tree is "
                  f"re-verified on resume.")
            return 75
        now = tree_hash()
        if now != frozen:
            print(f"ABORT: the tree changed before batch {n} ({now[:12]} != "
                  f"{frozen[:12]}). Release evidence must describe ONE tree.")
            return 1
        print(f"--- batch {n}/{len(BATCHES)}: {' '.join(batch)}")
        r = subprocess.run([str(HARNESS / "run_harness.sh")] + batch,
                           cwd=ROOT, capture_output=True, text=True)
        out = r.stdout
        log_path = None
        if log_dir is not None:
            try:
                log_path = log_dir / f"batch-{n:03d}.log"
                log_path.write_text(out + ("\n--- stderr ---\n" + r.stderr if r.stderr else ""))
            except OSError:
                log_path = None
        # What the batch said, suite by suite (suite_rows() has the story of
        # its pattern). Counted only after a red has had its run alone.
        batch_rows = []
        for name, kind, detail, said in suite_rows(out):
            batch_rows.append((name, kind, detail))
            print(f"    {name:26} {said:6} {detail}")
        reported_here = {r[0] for r in batch_rows}

        # A batch that dies before run_harness.sh emits its aggregate stanza
        # produces no rows at all, and the report would then say only that
        # these suites "reported nothing" — true, and useless. The exit code
        # and the tail of the child's output are what distinguish a missing
        # dependency from a hung browser from a genuine assertion failure.
        silent = [s for s in batch if s not in reported_here]
        fails = failing_lines(out)
        if r.returncode != 0 or silent or fails:
            diagnostics.append({
                "batch": n, "suites": batch, "silent": silent,
                "returncode": r.returncode,
                "fails": fails, "log": str(log_path) if log_path else None,
                "stdout": tail(out), "stderr": tail(r.stderr),
            })
            print(f"    !! batch {n} exited {r.returncode}"
                  + (f"; no output from: {', '.join(silent)}" if silent else ""))
            if r.stderr.strip():
                print("    !! stderr tail: "
                      + r.stderr.strip().splitlines()[-1][:160])

        # A RED RUNS ONCE MORE, ALONE (again_alone(), the owner's rule of
        # Dec 7), on the tree this run froze: checked again before each.
        def run_alone(name, n=n):
            now_ = tree_hash()
            if now_ != frozen:
                raise TreeMoved(f"ABORT: the tree changed before {name} ran again "
                                f"alone ({now_[:12]} != {frozen[:12]}). Release "
                                f"evidence must describe ONE tree.")
            print(f"    again, alone: {name}")
            a = subprocess.run([str(HARNESS / "run_harness.sh"), name],
                               cwd=ROOT, capture_output=True, text=True)
            a_log = None
            if log_dir is not None:
                try:
                    a_log = log_dir / f"batch-{n:03d}-alone-{name[:-3]}.log"
                    a_log.write_text(a.stdout + ("\n--- stderr ---\n" + a.stderr
                                                 if a.stderr else ""))
                except OSError:
                    a_log = None
            got = suite_rows(a.stdout)
            for nm, _kind, detail, said in got:
                print(f"    {nm:26} {said:6} {detail}  (alone)")
            a_fails = failing_lines(a.stdout)
            if a.returncode != 0 or not got or a_fails:
                diagnostics.append({
                    "batch": f"{n}, {name} alone", "suites": [name],
                    "silent": [] if got else [name], "returncode": a.returncode,
                    "fails": a_fails, "log": str(a_log) if a_log else None,
                    "stdout": tail(a.stdout), "stderr": tail(a.stderr),
                })
            return ([(nm, kind, detail) for nm, kind, detail, _ in got],
                    str(a_log) if a_log else None)

        try:
            batch_rows, here = again_alone(batch_rows, silent, run_alone)
        except TreeMoved as moved:
            print(moved)
            return 1
        for rec in here:
            again.append(dict(rec, batch=n))
            print(f"    !! {rec['suite']}: red in its batch, "
                  + ("GREEN alone, so it counts, named as red-then-green"
                     if rec["green"] else "red again alone"))
        for name, kind, detail in batch_rows:
            if kind == "skip":
                skipped.append(name)
            elif kind in ("pass", "again"):
                total += int(re.match(r"(\d+)/(\d+) passed", detail).group(1))
            else:
                failed.append(name)
            rows.append((name, kind, detail))
        save(n)

    seen = {r[0] for r in rows}
    never = [s for s in on_disk if s not in seen]
    ok = not failed and not never
    # The suites the rule saved: red in their batch, green alone. Said on the
    # result line itself, so a PASS is never read without them.
    saved_alone = [a["suite"] for a in again if a["green"]]
    # The hold, if asked for: the attestations are read for the record only
    # after it returns, so what the record says is what was in the tree.
    hold_for_lanes(frozen, skipped, args.hold_lanes)
    _attested, _pending = external_coverage(frozen, skipped)

    lines = [
        "# Release evidence", "",
        "Generated by `harness/release_run.py`. Every fact here is computed, "
        "not typed — see the note at the top of that file for why.", "",
        f"    release status   {release_status(ok, _pending, state)}",
        f"    local result     {'PASS' if ok else 'FAIL'}"
        + (f", {len(saved_alone)} of its suites red in their batch and green "
           f"alone ({', '.join(saved_alone)})" if saved_alone else "")
        + "   (every suite that ran here, on this tree)",
        f"    re-run alone     " + (
            "; ".join(f"{a['suite']} {'green' if a['green'] else 'red again'} "
                      f"alone (batch {a['batch']})" for a in again)
            if again else "none: no suite was red in its batch"),
        f"    tested tree hash {frozen}",
        f"    source state     " + (
            "clean"
            if state == "clean" else
            f"{state} ({', '.join(paths)})"
            if state == "generated-only dirty" else
            f"DIRTY, --allow-dirty used ({', '.join(paths)}) — "
            f"NOT A SEALABLE RUN"
            if state == "dirty" else
            f"unknown ({paths[0] if paths else 'git did not answer'})"),
        f"    SKRIBL_VERSION   " + re.search(
            r'SKRIBL_VERSION\s*=\s*"([^"]+)"',
            (ROOT / "skribl" / "core.py").read_text()).group(1),
        f"    python           {sys.version.split()[0]}",
        f"    faces            {faces}",
        f"    suites on disk   {len(on_disk)}",
        f"    suites reported  {len(seen)}",
        f"    assertions       {total}",
        f"    skipped          {len(skipped)}" +
        (f"  ({', '.join(skipped)})" if skipped else ""),
        f"    mp4 (H.264)      {mp4_attestation(frozen)}",
        f"    postgresql       {postgres_attestation(frozen)}",
        f"    external lanes   {len(_attested)} attested, {len(_pending)} pending",
        f"    generated        {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%dT%H:%M:%SZ}",
        "",
        "A skip is not coverage. Suites that skip are listed above by name so "
        "that an absence of failures is never read as an absence of gaps.", "",
        "THE HEADLINE IS SPLIT IN TWO BECAUSE THE PREDICATE ONLY EVER COVERED "
        "HALF OF IT. `local result` is computed from the suites that ran here: "
        "a skip lands in the skipped list, never in the failed one, and the MP4 "
        "attestation is stated beside the result rather than gating it — "
        "deliberately, because whether an unverified path is shippable is a "
        "product decision and the seal's job is to state the fact. So a single "
        "`PASS` could sit above a STALE attestation and a postgres lane nobody "
        "had run. `release status` is FULL RELEASE PASS only when the local run "
        "is green AND every external lane below has tree-bound evidence in "
        "hand; otherwise it says LOCAL PASS — EXTERNAL COVERAGE PENDING and "
        "names what is missing. The gate did not change. The word did. "
        "(Outside review of v285, P1-M-01.)", "",
        "THREE HASHES IN THIS PROJECT ARE NOT THE SAME HASH, and calling all of "
        "them \"the tree hash\" is how they get confused. The TESTED TREE HASH "
        "above is the one this run froze and the suites ran against; it "
        "deliberately EXCLUDES the docs that carry "
        "generated counts (README.md, START-HERE.md, docs/HANDOFF.md, "
        "harness/README.md), this file, harness/LAST-RUN.txt and SHA256SUMS: "
        "each is written AFTER the run, so a hash covering them would describe "
        "a tree that no longer exists once they are stamped. Their final bytes "
        "are covered instead by `SHA256SUMS`, which is regenerated last, and "
        "`verify_docs.py` fails if any stamped count disagrees with this run. "
        "(Outside review of v263, M6.)", "",
    ]
    # Where a skip IS covered, say where — generated from the table below, not
    # typed into prose. The v224 outside review filed the MP4 skip as a finding
    # and recommended a CI lane with real H.264, which .github/workflows has run
    # since v103 and which FAILS if the suite merely skips. The lane shipped
    # inside the reviewed archive; nothing in the evidence pointed at it, so a
    # reader of this file had no way to know the gap was already closed. An
    # uncovered skip still says so, loudly.
    for name in skipped:
        lane = SKIP_COVERAGE.get(name)
        lines += [f"  * `{name}` — " + (
            f"covered by the `{lane}` CI job in .github/workflows/harness.yml, "
            "which installs the environment this one lacks and fails if the "
            "suite skips there too."
            if lane else
            "NOT covered anywhere. This is a real gap in the release.")]
    if _pending:
        lines += ["**External lanes this record cannot speak for:**"]
        lines += [f"  * {d}" for d in _pending]
        lines += [""]
    if _attested:
        lines += ["**External lanes attested for THIS tree:**"]
        lines += [f"  * {d}" for d in _attested]
        lines += [""]
    if skipped:
        lines += [""]
    if again:
        lines += ["**Run again alone** (again_alone(), the owner's rule of Dec 7): "
                  "each suite below was red in its batch, or reported nothing, "
                  "and ran once more alone on this tree. Green alone, it counts "
                  "with that run's assertions; its first red is kept, here and "
                  "in the batch diagnostics at the end."]
        lines += [f"  * `{a['suite']}`, batch {a['batch']}: "
                  + ("green alone" if a["green"] else "RED AGAIN alone")
                  + f". Alone: {a['alone']}. In its batch: {a['first']}."
                  + (f" Its run alone: `{a['log']}` (outside the tree; this "
                     f"machine only)." if a.get("log") else "")
                  for a in again]
        lines += [""]
    lines += [
        "| suite | result | detail |", "| --- | --- | --- |",
    ]
    lines += [f"| `{n}` | {'red, then green alone' if s == 'again' else s} | "
              f"{skip_row_detail(n, d, frozen) if s == 'skip' else d} |"
              for n, s, d in sorted(rows)]
    if never:
        lines += ["", "**Suites that reported nothing:** " +
                  ", ".join(f"`{s}`" for s in never)]
    if diagnostics:
        lines += ["", "## Batch diagnostics", "",
                  "Exit codes and bounded output tails for every batch that "
                  "failed or went silent. A suite that reported nothing is not "
                  "evidence of anything until you can see why."]
        for d in diagnostics:
            lines += ["", f"### Batch {d['batch']} — exit {d['returncode']}", "",
                      f"Suites: {', '.join('`' + s + '`' for s in d['suites'])}"]
            if d["silent"]:
                lines.append("No output from: "
                             + ", ".join(f"`{s}`" for s in d["silent"]))
            # .get(): a checkpoint written before v315 has neither key.
            if d.get("fails"):
                lines += ["", "Failing assertions:", "", "```", *d["fails"], "```"]
            if d.get("log"):
                lines += ["", f"Full output: `{d['log']}` (outside the tree; "
                              f"this machine only)"]
            if d["stderr"]:
                lines += ["", "stderr (tail):", "", "```", d["stderr"], "```"]
            if d["stdout"]:
                lines += ["", "stdout (tail):", "", "```", d["stdout"], "```"]
    (HARNESS / "RELEASE.md").write_text("\n".join(lines) + "\n")

    # LAST-RUN.txt is written by run_harness.sh, which this drives ONE BATCH AT
    # A TIME — so the record left behind described only the final batch, and
    # stamp_docs.py (invoked by the runner at the end of that batch) stamped the
    # docs from it. A completed 42-suite release therefore published README.md
    # saying "78 assertions across 2 suites" beside a RELEASE.md saying 1693
    # across 42. Both were machine-generated and they contradicted each other,
    # which is the exact defect the generated-not-typed rule exists to prevent —
    # it just moved from typed prose into a second generator.
    #
    # The whole run is the run. Rewrite the record to describe every batch, then
    # re-stamp from it so the docs agree with RELEASE.md.
    # The whole run is the run. Keep the RUN CONTEXT block the runner itself
    # wrote — every environment fact in it (Chromium build, SQLAlchemy version,
    # DATABASE_URL class) is machine-generated and would be invented if this
    # rewrote the header — and replace only the AGGREGATE with one covering
    # every batch. stamp_docs.py then reads the widened record.
    _lr = HARNESS / "LAST-RUN.txt"
    _prev = _lr.read_text(encoding="utf-8") if _lr.is_file() else ""
    _marker = "================ AGGREGATE"
    _header = _prev.split(_marker)[0] if _marker in _prev else ""
    _header = re.sub(r"^(Tree SHA-256\s+:\s*)\S+$", r"\g<1>" + frozen, _header,
                     flags=re.M)
    # A suite the rule saved is ok, with its alone run's count and its red
    # beside it on the same line; the line after the problems names them all,
    # and stamp_docs.py carries that line into the docs' stanza.
    summary_lines = [f"  {n}: " + ("SKIPPED (0 assertions) — " + d
                                   if s == "skip" else
                                   ("ok — " if s in ("pass", "again") else "FAIL — ") + d)
                     for n, s, d in sorted(rows)]
    _lr.write_text(_header + "\n".join([
        "================ AGGREGATE (machine-generated) ================",
        f"# whole release run: {len(BATCHES)} batches recorded as one run",
        f"suites requested : {len(on_disk)}",
        *summary_lines,
        f"assertions passed: {total}   (skipped suites contribute 0)",
        f"suites skipped   : {len(skipped)}",
        f"suites with problems: {len(failed) + len(never)}",
        f"suites red, then green alone: {len(saved_alone)}"
        + (f" ({', '.join(saved_alone)})" if saved_alone else ""),
        "",
    ]))
    # The final stamp is part of the release, not an afterthought: if it fails,
    # the docs keep the PREVIOUS run's counts while RELEASE.md carries this
    # one's, and nothing said so. (Outside review of v263, M7.) Surface it.
    _stamp = subprocess.run([sys.executable, str(HARNESS / "stamp_docs.py")],
                            cwd=str(ROOT), capture_output=True, text=True)
    if _stamp.returncode != 0:
        sys.exit("stamp_docs.py failed after the run — the docs were NOT "
                 "updated and the release is not sealed:\n"
                 + (_stamp.stderr or _stamp.stdout).strip())

    # The run is complete, so the checkpoint has served its purpose. Leaving it
    # behind would make the NEXT release silently resume a finished run and
    # report its batches again — a stale-state failure of exactly the kind that
    # has already cost this project a debugging cycle.
    if state_path.exists():
        state_path.unlink()

    print(f"\n{'PASS' if ok else 'FAIL'} — {total} assertions, "
          f"{len(seen)}/{len(on_disk)} suites reported, {len(skipped)} skipped"
          + (f", {len(saved_alone)} red in their batch and green alone: "
             f"{', '.join(saved_alone)}" if saved_alone else ""))
    print(f"wrote {(HARNESS / 'RELEASE.md').relative_to(ROOT)}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
