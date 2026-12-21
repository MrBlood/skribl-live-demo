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

# Seconds on CI (Nov 16, runs 43910999317 on b350974 and 43931940697 on
# 8a2ecd7: the slowest of each suite's four, sqlite and postgresql in each),
# to the nearest ten.
# Dec 2, five re-measured from shard 7 of run 46946057631 (it ran out at the
# hour twice, its last suite unfinished): verify_drawerside and
# verify_socialdrawback had never been measured and counted as SMALL (260 and
# 410 s), and verify_a11y, verify_socialprofile and verify_text had grown.
# Dec 6, eighteen re-measured from main's runs 47665237997 and 47667615355
# (the slowest of each suite's four, as above): sqlite 2/7 ran out at the
# hour on the second, its suites 60.0 minutes by these, the others 49 to 56.
MEASURED = {
    "verify_a11y.py": 310, "verify_a11ypages.py": 170, "verify_amber.py": 240, "verify_ask.py": 30,
    "verify_audio.py": 50, "verify_audiosession.py": 100, "verify_audiostate.py": 80,
    "verify_bigcanvas.py": 130, "verify_book.py": 120, "verify_captions.py": 50,
    "verify_cardfade.py": 40, "verify_clouddrafts.py": 180, "verify_compose.py": 90,
    "verify_composer.py": 230, "verify_contrast.py": 850, "verify_contrastdark.py": 850,
    "verify_cssplit.py": 90,
    "verify_dots.py": 40, "verify_drafts.py": 180, "verify_drawerreveal.py": 340,
    "verify_drawfull.py": 60, "verify_drawtiles.py": 120, "verify_emptytake.py": 70,
    "verify_example.py": 40, "verify_exportui.py": 40, "verify_firstlook.py": 30,
    "verify_fix.py": 50, "verify_flipbeat.py": 170, "verify_flipedges.py": 50,
    "verify_flipmeta.py": 80, "verify_flipopen.py": 40, "verify_flipspeed.py": 60,
    "verify_fullfade.py": 180, "verify_fullsmart.py": 120, "verify_galib.py": 220,
    "verify_gallery.py": 170, "verify_hello.py": 140, "verify_help.py": 30,
    "verify_helpclaims.py": 100, "verify_helpdemos.py": 250, "verify_hold.py": 50,
    "verify_hostconfig.py": 50, "verify_identity.py": 200, "verify_inline.py": 200,
    "verify_jsstrip.py": 140, "verify_layout.py": 190, "verify_learncard.py": 360,
    "verify_letters.py": 100, "verify_library.py": 170, "verify_linkpage.py": 50,
    "verify_liquify.py": 30, "verify_menu.py": 130, "verify_motion.py": 30, "verify_move.py": 30,
    "verify_music.py": 150, "verify_musicbeat.py": 320, "verify_musicclick.py": 170,
    "verify_musicdoors.py": 460, "verify_musicears.py": 190, "verify_musiclane.py": 80,
    "verify_musicsnap.py": 290, "verify_musictall.py": 120, "verify_musictempo.py": 190,
    "verify_musicthree.py": 170, "verify_musictimeline.py": 510, "verify_musicundo.py": 250,
    "verify_offline.py": 30, "verify_onefull.py": 80, "verify_onepill.py": 300,
    "verify_padcanvas.py": 40, "verify_padedges.py": 50, "verify_padopen.py": 60,
    "verify_padrepeat.py": 190, "verify_pages.py": 40, "verify_parity.py": 490,
    "verify_pillfit.py": 40, "verify_player_isolation.py": 50, "verify_pointerpad.py": 40,
    "verify_posted.py": 150, "verify_postgres.py": 50, "verify_postmoment.py": 310,
    "verify_recolor.py": 110, "verify_recolorplay.py": 40, "verify_replayspeed.py": 240,
    "verify_reveal.py": 30, "verify_review.py": 70, "verify_sheetfit.py": 80, "verify_sheetswipe.py": 170,
    "verify_smudgeblur.py": 60, "verify_social.py": 100, "verify_socialactivity.py": 120,
    "verify_socialapp.py": 260, "verify_socialauth.py": 100, "verify_socialbookmarks.py": 100,
    "verify_socialcomments.py": 600, "verify_socialfollow.py": 220, "verify_sociallikes.py": 230,
    "verify_socialmentions.py": 100, "verify_socialmute.py": 200, "verify_socialposts.py": 460,
    "verify_socialposts2.py": 415,
    "verify_socialprofile.py": 390, "verify_socialpush.py": 100, "verify_socialreposts.py": 320,
    "verify_socialsafety.py": 110, "verify_socialletters.py": 60,
    "verify_socialsearch.py": 100, "verify_socialsettings.py": 210,
    "verify_socialwatching.py": 300, "verify_songoff.py": 50,
    "verify_soundfade.py": 50, "verify_stamps.py": 50, "verify_standin.py": 60,
    "verify_tappause.py": 100, "verify_text.py": 310, "verify_theme.py": 100, "verify_tips.py": 90,
    "verify_tools.py": 180, "verify_tray.py": 60, "verify_undofast.py": 140, "verify_ux.py": 460,
    "verify_videoexport.py": 80, "verify_viewedges.py": 30, "verify_visual.py": 50,
    "verify_watchfull.py": 100,
    "verify_drawerside.py": 260,
    "verify_socialdrawback.py": 410,
    # Dec 8, art posts (step 2a): about 33 s here, whole; CI runs slower, so 60.
    "verify_socialart.py": 60,
    # Dec 6, never measured until now (they counted as SMALL): Wrap's suites
    # and three of the site's.
    "verify_wrappaper.py": 320, "verify_wrapopen.py": 250, "verify_socialfirst.py": 90,
    "verify_socialinput.py": 50, "verify_wrap.py": 40, "verify_rewrap.py": 40,
    # Dec 9, Edit post: about 3 minutes here, whole (three people, the Pad and
    # Flip through the site, a store of its own); CI runs slower.
    "verify_editpost.py": 300,
    # Dec 12, the Studio: about 4 minutes here, whole (four people, a draft
    # opened in the Pad and in Flip, four screens read); CI runs slower.
    "verify_studio.py": 330,
    # Dec 10, the photo's blur in the drawing's own pixels: about a minute
    # here, whole (the Pad and Flip on three screens, a post, a feed, a link
    # page); CI runs slower.
    "verify_photoblur.py": 120,
    # Dec 18, a credit at the end (I28): about 2.5 minutes here, whole (a
    # server of its own, both editors' GIFs and videos made and read back,
    # four recorded as they play); CI runs slower.
    "verify_credit.py": 220,
    # Dec 18, the site locked: 42 seconds here, whole, beside two other
    # suites (a server of its own started twice, three passkeys, the splash
    # read until it rests on two screens); CI runs slower.
    "verify_lock.py": 90,
    # Dec 14, the papers: about 2 minutes here, whole (the Pad and Flip on a
    # phone, two posts, a link page and the feed); CI runs slower.
    "verify_papers.py": 200,
    # Dec 16, watercolor's second step: 73 seconds here, whole (Flip on a desk
    # and a phone, a post on the link page and in the feed, every file of
    # both editors); CI runs slower.
    "verify_flipwater.py": 150,
    # Dec 16, the canvas is alive: 104 seconds here, whole (the Pad on a phone
    # and a desk, a drying waited out, Flip at four widths); CI runs slower.
    "verify_letitdry.py": 200,
    # Dec 17, the drawer stays open while you draw: about 75 seconds here,
    # whole (both editors, desk and phone); CI runs slower.
    "verify_drawerstays.py": 150,
    # Dec 20, Plays (once or on a loop): about a minute here, whole (the Pad
    # on a phone and a desk, Flip, four players waited past their ends, two
    # link pages); CI runs slower.
    "verify_plays.py": 120,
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
