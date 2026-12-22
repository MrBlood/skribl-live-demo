"""Which suites one CI shard runs: `python3 harness/shard.py 2/7` prints them.

Main's full battery ran as one job of 90-odd minutes, so a red main took an
afternoon to show and a green one took the evening. The sqlite and postgres
jobs now run as seven shards each (six until Nov 20), side by side on standard
runners (free on a public repository), and each shard runs `run_harness.sh`
with the names this prints.

BALANCED BY MEASURED TIME. A first split weighed each suite by the waiting
written in its source; its four shards took 30, 15, 24 and 25 minutes, because
a sleep inside a loop runs many times and a page load is not a sleep at all.
So every suite that takes half a minute or more carries its seconds on CI
(87 of 167 on Oct 29), and every other suite counts as SMALL, their average.
The table from Oct 11 had drifted: one shard took 53 to 55 of its 60 minutes
while the others took 31 to 39, because the contrast census had grown to
1,406 s (sqlite) and 1,461 s (postgresql) against its 900, and 35 suites
counted as SMALL took 28 to 180 s.
Re-weighed from that run, the split puts each shard at 39 to 41 minutes.
Nov 16, the same again: shard 3 took 55 to 60 of its 60 minutes on every run
that week, and on postgresql after #939 it ran out (its suites 58.9 minutes,
the job 60.2), while the others took 44 to 54. Suites not in the table
counted as SMALL, most of them the site's: verify_socialposts takes 500 s,
verify_socialcomments and verify_socialprofile 330. Re-weighed from main's
last two runs (119 of 199 suites take half a minute or more), each shard's
suites add up to 51 to 52 minutes at their slowest, and a job's own steps
take one or two more.
Nov 20, SEVEN SHARDS, AND THE TABLE LEFT AS IT WAS: four more days of suites
had six shards' own suites at 48 to 56 minutes on the tree after #1006 (the
table says 52.6 each), which no re-weighing could bring under about 53, and
a runner that took 6 min 40 s to install Chromium was cut at the hour, one
suite 20 seconds from done. By the table seven come to 45 each. The table is
four days old and wants measuring again the next time a shard runs long.
Suites go slowest first to the shard with the least so far, and the split is
deterministic, so a re-run of a shard runs the same suites.

Dec 5, THE CONTRAST CENSUS IN TWO: verify_contrast.py took 1,670 s on sqlite
and ran past its 1,800 s budget on postgresql (main after #1216), so it reads
the light theme and verify_contrastdark.py the dark, each weighed at half the
whole (850 s; 1,694 s on postgresql on #1218's run), each to its own shard.
The same day, THE POSTS SUITE IN TWO: verify_socialposts.py took 862 s on
sqlite and ran past its 900 s on postgresql (main after #1220), so it runs
its sections 1 to 16 and verify_socialposts2.py the rest, weighed from one
run of the whole alone (953 s; 503 s to 16, 450 after, with section 34)
and scaled to CI's 862.

Dec 6, EIGHT SHARDS, AND THE TABLE RE-WEIGHED: sqlite 2/7 was cut at the
hour on main after #1235 (run 47667615355), its last suite, verify_wrappaper,
unfinished, and postgresql 2/7 took 58.5 of its 60 minutes. Wrap's suites had
never been measured and counted as SMALL (verify_wrappaper 322 s, verify_wrapopen
249), and verify_socialcomments had grown from 330 to 596. Re-weighed, seven
shards came to 53 to 55 minutes at their slowest, a job's own steps a minute
or two more: no room to grow. Eight come to 46 to 49.

Dec 20 (evening), NINE SHARDS, AND THE TABLE RE-WEIGHED: sqlite 4/8 was cut
at the hour on main after #1432 (run 50708439112) in verify_viewedges, every
suite before it green: its runner took 5 minutes to install Chromium (22
seconds on its neighbours) and its suites 54.5. Across main's last three
runs the eight shards took 43 to 58 minutes; the table had drifted again
(verify_socialart weighed 60 and took 311 s, verify_socialdrawback 410 and
530, the contrast census's dark half 850 and 961, and twenty-five suites of
30 s and more counted as SMALL). Re-weighed from those three runs (the
slowest of each suite's six readings, both databases), eight shards come to
54.5 minutes at their slowest, no room for a slow runner's install; nine
come to 48.5. Nine shards of two databases plus the mp4, Firefox and WebKit
jobs is 21 jobs, one more than a free account runs at once: the last to
start waits a minute or two for a smoke job to finish.

WHEN A SHARD RUNS LONG, re-measure: run_harness.sh ends every run with the
seconds each suite took (console only), so the last lines of each shard's log
are the new table. A new suite counts as SMALL until it is measured.

PINNED: verify_postgres.py is always in shard 1, where the postgres job's
migration check and attestation run, and every shard together runs every
suite on disk exactly once -- `--check N` asserts that, and that every
measured name is still a suite.
"""
import re
import sys
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
PINNED_FIRST = ("verify_postgres.py",)

# Seconds on CI: Dec 20, the slowest of each suite's six readings in main's
# runs 50698232041 (8e4e96e), 50707572501 (d0bee31) and 50708439112
# (eb3af60), sqlite and postgresql each, rounded up to ten seconds; every
# suite of 30 s or more. (Before: Nov 16, Dec 2 and Dec 6, in the history.)
MEASURED = {
    "verify_a11y.py": 350, "verify_a11ypages.py": 190, "verify_amber.py": 250, "verify_ask.py": 50,
    "verify_audio.py": 60, "verify_audiosession.py": 100, "verify_audiostate.py": 90,
    "verify_bigcanvas.py": 130, "verify_book.py": 150, "verify_brand.py": 50,
    "verify_captions.py": 60, "verify_cardfade.py": 40, "verify_clouddrafts.py": 190,
    "verify_compose.py": 130, "verify_composer.py": 280, "verify_contrast.py": 850,
    "verify_contrastdark.py": 970, "verify_credit.py": 100, "verify_cssplit.py": 100,
    "verify_dots.py": 50, "verify_drafts.py": 190, "verify_drawerreveal.py": 360,
    "verify_drawerside.py": 290, "verify_drawerstays.py": 70, "verify_drawfull.py": 70,
    "verify_drawtiles.py": 120, "verify_editpost.py": 90, "verify_emptytake.py": 80,
    "verify_example.py": 40, "verify_exportui.py": 90, "verify_fill.py": 40,
    "verify_firstlook.py": 40, "verify_fix.py": 60, "verify_flipbeat.py": 180,
    "verify_flipedges.py": 60, "verify_flipmeta.py": 90, "verify_flipopen.py": 50,
    "verify_flipspeed.py": 60, "verify_flipwater.py": 160, "verify_waterpaper.py": 70, "verify_fullfade.py": 180,
    "verify_fullsmart.py": 120, "verify_galib.py": 250, "verify_gallery.py": 170,
    "verify_hello.py": 160, "verify_help.py": 50, "verify_helpclaims.py": 110,
    "verify_helpdemos.py": 260, "verify_hold.py": 60, "verify_hostconfig.py": 60,
    "verify_identity.py": 230, "verify_inline.py": 210, "verify_jsstrip.py": 150, "verify_keepdrawing.py": 360,
    "verify_keepsheet.py": 200,
    "verify_layout.py": 200, "verify_learncard.py": 360, "verify_letitdry.py": 140,
    "verify_letters.py": 110, "verify_library.py": 170, "verify_linkpage.py": 80,
    "verify_liquify.py": 40, "verify_lock.py": 60, "verify_menu.py": 150, "verify_motion.py": 40,
    "verify_move.py": 40, "verify_music.py": 150, "verify_musicbeat.py": 330,
    "verify_musicclick.py": 180, "verify_musicdoors.py": 480, "verify_musicears.py": 190,
    "verify_musiclane.py": 90, "verify_musicsnap.py": 290, "verify_musictall.py": 130,
    "verify_musictempo.py": 190, "verify_musicthree.py": 170, "verify_musictimeline.py": 520,
    "verify_musicundo.py": 260, "verify_follow.py": 90, "verify_offline.py": 40, "verify_onefull.py": 80,
    "verify_onepill.py": 310, "verify_padcanvas.py": 50, "verify_padedges.py": 50,
    "verify_padopen.py": 60, "verify_padrepeat.py": 210, "verify_pages.py": 50,
    "verify_papers.py": 90, "verify_parity.py": 510, "verify_penpaper.py": 80,
    "verify_photoblur.py": 60, "verify_pillfit.py": 40, "verify_player_isolation.py": 60,
    "verify_plays.py": 40, "verify_pointerpad.py": 50, "verify_posted.py": 160,
    "verify_postgres.py": 60, "verify_postmoment.py": 380, "verify_recolor.py": 110,
    "verify_recolorplay.py": 40, "verify_replayspeed.py": 250, "verify_review.py": 80,
    "verify_rewrap.py": 50, "verify_sheetfit.py": 90, "verify_sheetstill.py": 80,
    "verify_sheetswipe.py": 180, "verify_smudgeblur.py": 60, "verify_social.py": 130,
    "verify_socialactivity.py": 150, "verify_socialapp.py": 360, "verify_socialart.py": 320,
    "verify_socialauth.py": 150, "verify_socialbookmarks.py": 120, "verify_socialcomments.py": 640,
    "verify_socialdrawback.py": 530, "verify_socialfirst.py": 100, "verify_socialfollow.py": 270,
    "verify_socialinput.py": 50, "verify_socialletters.py": 90, "verify_sociallikes.py": 270,
    "verify_socialmentions.py": 130, "verify_socialmute.py": 230, "verify_socialposts.py": 530,
    "verify_socialposts2.py": 520, "verify_socialprofile.py": 420, "verify_socialpush.py": 110,
    "verify_socialreposts.py": 340, "verify_socialsafety.py": 130, "verify_socialsearch.py": 130,
    "verify_socialsettings.py": 210, "verify_socialwatching.py": 60, "verify_songoff.py": 60,
    "verify_soundfade.py": 60, "verify_stamps.py": 50, "verify_standin.py": 70,
    "verify_studio.py": 250, "verify_tappause.py": 110, "verify_text.py": 320,
    "verify_theme.py": 180, "verify_tips.py": 90, "verify_tools.py": 220, "verify_tray.py": 70,
    "verify_undofast.py": 150, "verify_ux.py": 470, "verify_videoexport.py": 90,
    "verify_viewedges.py": 40, "verify_visual.py": 50, "verify_watchfull.py": 110,
    "verify_watercolor.py": 120, "verify_wrap.py": 60, "verify_wrapopen.py": 280,
    "verify_wrappaper.py": 330,
}
SMALL = 11          # every other suite: the rest averaged 11 seconds


def weight(name):
    return MEASURED.get(name, SMALL)


def shards(n):
    suites = sorted(p.name for p in HARNESS.glob("verify_*.py"))
    out = [[] for _ in range(n)]
    load = [0] * n
    for s in suites:
        if s in PINNED_FIRST:
            out[0].append(s)
            load[0] += weight(s)
    rest = sorted((s for s in suites if s not in PINNED_FIRST), key=lambda s: (-weight(s), s))
    for s in rest:
        i = min(range(n), key=lambda k: (load[k], k))
        out[i].append(s)
        load[i] += weight(s)
    return [sorted(o) for o in out]


def main(argv):
    if len(argv) == 3 and argv[1] == "--check":
        n = int(argv[2])
        got = [s for part in shards(n) for s in part]
        disk = sorted(p.name for p in HARNESS.glob("verify_*.py"))
        gone = sorted(set(MEASURED) - set(disk))
        ok = sorted(got) == disk and len(got) == len(set(got)) and not gone
        print(f"{n} shards cover {len(got)} of {len(disk)} suites, each once: {ok}"
              + (f"; measured but no longer on disk: {', '.join(gone)}" if gone else ""))
        return 0 if ok else 1
    m = re.fullmatch(r"(\d+)/(\d+)", argv[1] if len(argv) > 1 else "")
    if not m or not 1 <= int(m.group(1)) <= int(m.group(2)):
        print("usage: shard.py I/N   (or --check N)", file=sys.stderr)
        return 2
    i, n = int(m.group(1)), int(m.group(2))
    print(" ".join(shards(n)[i - 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
