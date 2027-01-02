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
Dec 23, KEPT WHILE IT IS MADE IN TWO: verify_keepdrawing.py gained section
12 (two tabs of one door, twenty-six rows) and ran past the 600 s every suite
has, on both lanes (main after #1485, every row it had read green). It runs
sections 1 to 11, weighed as before, and verify_keepdrawing2.py section 12,
weighed from its own run alone here (339 s). verify_keepsheet.py's five new
rows are weighed in from its own (300 s here against 205 before).
Dec 24, BLOOBY AS AN APP IN TWO: verify_socialapp.py (350 s) gained sections
21 to 23 (with no signal: Blooby's own page, an editor that does not come,
and a failure said where the person is looking), which start its server
twice more and wait six seconds for the thing they read. They run as
verify_socialapp2.py, weighed from its own run here (96 s beside a
battery, taken as 150 for CI).
The same day, DRAW BACK IN TWO: verify_socialdrawback.py (530 s of the 900
it is given) gained section 27 (a post's own page on a phone: a tall
drawing stands whole above the foot, the answers line on the foot), and its
budget's own note says its next section belongs in a suite of its own
(run_harness.sh). It runs as verify_socialdrawback2.py, weighed from its own
run alone here (66 s, taken as 130 for CI).
Dec 25, EACH DRAWING'S OWN BYTES IN TWO: verify_ownbytes.py gained the edges
its fix's cold read found (sections 10 to 16: thirty-seven rows, two and a
half minutes here, one of them half a minute of real time for a clock set
back). They run as verify_ownbytes2.py (153 s alone here, taken as 300 for
CI); the first file's nine sections are 74 s here, taken as 150. The same
day its second cold read's rows went in with them (section 17: twenty-three
more, a refusal ten seconds late and a store silent for a whole visit among
them): 332 s beside two others here. So it was split the same afternoon,
with the third read's rows (section 18): sections 17 on run as
verify_ownbytes3.py (taken as 420 for CI), and verify_ownbytes2.py is its
sections 10 to 16 again (300).

The same evening, ONE DRAWING IN TWO TABS IN TWO: verify_twotabs.py is the Pad
and the rule (236 s alone here), verify_twotabs2.py the same sections on Flip
(205 s).

The same day, EVERY BUTTON PRESSED: verify_outcomes.py, new, is 234 s here
beside two others. And verify_ux.py, near the 600 s
it is given there (514 s here beside two others, once the posted row's buttons
were asked what they say), gave that section to verify_postresult.py (48 s
here). All five had been taken as twice their time here until main's run on
#1548 said (51906631021, both databases): 227, 40, 218, 191 and 442 s, about
what they take here. A suite that waits more than it works keeps its time.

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

# Seconds on CI: Dec 23, from one run of the whole battery with the count
# switched on (51263905408, df9fbe7, both lanes): the slower of each suite's
# two readings, rounded up to ten seconds; every suite of 30 s or more.
# (Before: Nov 16, Dec 2, Dec 6 and Dec 20, in the history.)
MEASURED = {
    "verify_a11y.py": 340, "verify_a11ypages.py": 190, "verify_amber.py": 250, "verify_ask.py": 50,
    "verify_audio.py": 60, "verify_audiosession.py": 90, "verify_audiostate.py": 110,
    "verify_bigcanvas.py": 130, "verify_book.py": 140, "verify_boot.py": 30, "verify_brand.py": 50,
    "verify_canvas.py": 40, "verify_captions.py": 60, "verify_cardfade.py": 40, "verify_clouddrafts.py": 190,
    "verify_compose.py": 130, "verify_composer.py": 305, "verify_contrast.py": 910,
    "verify_contrastdark.py": 840, "verify_credit.py": 120, "verify_cssplit.py": 100, "verify_dots.py": 50,
    "verify_drafts.py": 235, "verify_drawerreveal.py": 360, "verify_drawerside.py": 280,
    "verify_drawerstays.py": 70, "verify_drawfull.py": 70, "verify_drawtiles.py": 120,
    "verify_editpost.py": 90, "verify_emptytake.py": 70, "verify_example.py": 40, "verify_exportui.py": 90,
    "verify_blink.py": 150, "verify_facepace.py": 50, "verify_firstlook.py": 40, "verify_fix.py": 60, "verify_flipbeat.py": 180,
    "verify_flipedges.py": 80, "verify_flipmeta.py": 90, "verify_flipopen.py": 50, "verify_flipspeed.py": 60,
    "verify_flipwater.py": 180, "verify_follow.py": 120, "verify_fullfade.py": 180,
    "verify_findbloob.py": 20, "verify_galib.py": 240, "verify_gallery.py": 180, "verify_hello.py": 160,
    "verify_help.py": 50, "verify_helpclaims.py": 110, "verify_helpdemos.py": 270, "verify_hold.py": 60,
    "verify_hostconfig.py": 60, "verify_identity.py": 230, "verify_inline.py": 210, "verify_jsstrip.py": 140,
    "verify_keepdrawing.py": 350, "verify_keepdrawing2.py": 390, "verify_keepdrawing3.py": 360, "verify_keepdrawing4.py": 350, "verify_keepsheet.py": 290, "verify_latestore.py": 120, "verify_flipbytes.py": 170, "verify_bloob.py": 60, "verify_sharpback.py": 110, "verify_bloobdoor.py": 190, "verify_bloobpaper.py": 200, "verify_bloobfront.py": 170, "verify_bloobback.py": 130, "verify_padbloob.py": 170, "verify_flipbloob.py": 210, "verify_layout.py": 190,
    "verify_learncard.py": 360, "verify_letitdry.py": 120, "verify_letters.py": 110, "verify_library.py": 170,
    "verify_linkpage.py": 70, "verify_liquify.py": 40, "verify_lock.py": 60, "verify_menu.py": 140,
    "verify_motion.py": 40, "verify_move.py": 40, "verify_music.py": 150, "verify_musicbeat.py": 330,
    "verify_musicclick.py": 170, "verify_musicdoors.py": 520, "verify_musicears.py": 200,
    "verify_musiclane.py": 80, "verify_musicsnap.py": 280, "verify_musictall.py": 130,
    "verify_musictempo.py": 190, "verify_musicthree.py": 170, "verify_musictimeline.py": 520,
    "verify_musicundo.py": 260, "verify_offline.py": 50, "verify_onefull.py": 80, "verify_onepill.py": 290,
    "verify_outcomes.py": 230,
    "verify_ownink.py": 200, "verify_quietline.py": 150, "verify_ownbytes.py": 150, "verify_ownbytes2.py": 300, "verify_ownbytes3.py": 420, "verify_ownbytes4.py": 170, "verify_earlypen.py": 260, "verify_padcanvas.py": 50, "verify_padedges.py": 175, "verify_padopen.py": 60, "verify_padrepeat.py": 210,
    "verify_pages.py": 50, "verify_papers.py": 90, "verify_parity.py": 510, "verify_penpaper.py": 70,
    "verify_photoblur.py": 95, "verify_pillfit.py": 40, "verify_player_isolation.py": 60,
    "verify_plays.py": 40, "verify_pointerpad.py": 50, "verify_posted.py": 160, "verify_postgres.py": 50,
    "verify_postmoment.py": 370, "verify_postresult.py": 40, "verify_postwords.py": 80, "verify_problem.py": 60, "verify_pull.py": 350, "verify_recolor.py": 100,
    "verify_recolorplay.py": 40,
    "verify_replayspeed.py": 240, "verify_review.py": 80, "verify_rewrap.py": 50, "verify_sheetfit.py": 90,
    "verify_postchoices.py": 100, "verify_sheetstill.py": 80, "verify_sheetswipe.py": 180, "verify_sidetabs.py": 260, "verify_signed.py": 310, "verify_signing.py": 110, "verify_ways.py": 330, "verify_tide.py": 190, "verify_still.py": 200, "verify_told.py": 130, "verify_atonce.py": 90, "verify_awake.py": 150, "verify_laidonce.py": 100, "verify_wind.py": 230, "verify_pen.py": 170, "verify_bloobyhelp.py": 90, "verify_leap.py": 150, "verify_cloth.py": 170, "verify_start.py": 330, "verify_takeback.py": 260, "verify_flower.py": 210, "verify_him.py": 200, "verify_smudgeblur.py": 60,
    "verify_social.py": 130, "verify_socialactivity.py": 150, "verify_socialapp.py": 350,
    "verify_socialapp2.py": 150,
    "verify_socialart.py": 290, "verify_socialauth.py": 150, "verify_socialbloobs.py": 110, "verify_socialbookmarks.py": 120,
    "verify_socialcomments.py": 640, "verify_socialdrawback.py": 550, "verify_socialdrawback2.py": 130,
    "verify_socialfirst.py": 100,
    "verify_socialfollow.py": 250, "verify_socialinput.py": 50, "verify_socialletters.py": 100,
    "verify_sociallikes.py": 270, "verify_socialmentions.py": 140, "verify_socialmute.py": 220,
    "verify_socialposts.py": 540, "verify_socialposts2.py": 510, "verify_socialprofile.py": 430,
    "verify_socialpush.py": 130, "verify_socialreposts.py": 360, "verify_socialsafety.py": 200,
    "verify_socialsearch.py": 130, "verify_socialsettings.py": 210, "verify_socialwatching.py": 60,
    "verify_songoff.py": 60, "verify_songsonce.py": 30, "verify_soundfade.py": 60, "verify_stamps.py": 50, "verify_standin.py": 70,
    "verify_studio.py": 250, "verify_studio2.py": 330, "verify_tostudio.py": 300, "verify_tostudio2.py": 260, "verify_tappause.py": 110, "verify_text.py": 320,
    "verify_bloobyletters.py": 210, "verify_theme.py": 180,
    "verify_tips.py": 90, "verify_tools.py": 210, "verify_tray.py": 70, "verify_twotabs.py": 220,
    "verify_twotabs2.py": 200, "verify_undofast.py": 140,
    "verify_ux.py": 450, "verify_videoexport.py": 110, "verify_videopage.py": 250, "verify_viewedges.py": 40,
    "verify_visual.py": 60, "verify_watchfull.py": 110, "verify_waterahead.py": 250,
    "verify_watercolor.py": 120, "verify_waterpaper.py": 100, "verify_wholesong.py": 140,
    "verify_wrap.py": 60, "verify_wrapopen.py": 280, "verify_wrappaper.py": 330,
}
SMALL = 11          # every other suite: the rest averaged 11 seconds

# THE SAME RUN ON BOTH DATABASES (Dec 23). These suites put no statement to the
# shared server's database (they draw in the editors, read the source, or boot
# a host of their own on a file) and name no database for themselves
# (names_a_database), so their run in CI's postgresql lane was their sqlite
# run again: 119 of 243 suites, 7,490 rows and about two and a third hours of
# the lane's seven and a half. They run once now, in the sqlite lane.
# MEASURED, NOT GUESSED: run 51263905408 printed every suite's count
# (harness/sqlcount.py, run_harness.sh's table) on both lanes, and the two
# lanes agreed on every one. KEPT TRUE BY TWO CHECKS: verify_docs holds that a
# listed suite names no database; the sqlite lane asks every run whether a
# listed suite still puts nothing there (--same-check) and goes red, naming
# it, when one does. A NEW SUITE IS NOT LISTED, so it runs on both until its
# count says it is the same.
SAME_ON_BOTH = frozenset((
    "verify_amber.py", "verify_ask.py", "verify_assetcache.py", "verify_backfill.py", "verify_bigcanvas.py",
    "verify_book.py", "verify_boot.py", "verify_bootstrap.py", "verify_brand.py", "verify_canvas.py",
    "verify_clouddrafts.py", "verify_compactops.py", "verify_createpost.py", "verify_csrf.py",
    "verify_cssplit.py", "verify_deletion.py", "verify_deletion_foundation.py", "verify_delivery.py",
    "verify_dots.py", "verify_drawerfit.py", "verify_drawerreveal.py", "verify_drawerside.py",
    "verify_drawerstays.py", "verify_drawfull.py", "verify_drawtiles.py", "verify_emptytake.py",
    "verify_example.py", "verify_exopts.py", "verify_exportui.py", "verify_externalised.py", "verify_fill.py",
    "verify_fix.py", "verify_flipbytes.py", "verify_flipdraft.py", "verify_flipedges.py",
    "verify_flipmotion.py", "verify_flipopen.py", "verify_flipspeed.py", "verify_gifenc.py",
    "verify_health.py", "verify_hello.py", "verify_help.py", "verify_helpclaims.py", "verify_hostseams.py",
    "verify_inbetween.py", "verify_input.py", "verify_integration.py", "verify_keys.py",
    "verify_learncard.py", "verify_letitdry.py", "verify_lib.py",
    "verify_loopcap.py", "verify_loopui.py", "verify_mediaauthz.py", "verify_mediameta.py",
    "verify_mediareport.py", "verify_migrations.py", "verify_mimeparity.py", "verify_motion.py",
    "verify_move.py", "verify_mp4.py", "verify_music.py", "verify_musicbeat.py", "verify_musicclick.py",
    "verify_musicdoors.py", "verify_musicears.py", "verify_musiclane.py", "verify_musicsnap.py",
    "verify_musictall.py", "verify_musictempo.py", "verify_musicthree.py", "verify_musicundo.py",
    "verify_muxer.py", "verify_names.py", "verify_nametab.py", "verify_newundo.py", "verify_offline.py",
    "verify_earlypen.py", "verify_padcanvas.py", "verify_padopen.py", "verify_pages.py", "verify_pagespan.py",
    "verify_pagewide.py", "verify_parity.py", "verify_pillfit.py",
    "verify_pointerpad.py", "verify_posttitle.py", "verify_prefix.py", "verify_pressure.py", "verify_race.py",
    "verify_report.py", "verify_reveal.py", "verify_runreport.py", "verify_s3.py", "verify_scrub.py",
    "verify_seam.py", "verify_select.py", "verify_sheetfit.py", "verify_sidetabs.py", "verify_sizeclass.py", "verify_smudgeblur.py",
    "verify_songoff.py", "verify_stamps.py",
    "verify_strokegroups.py", "verify_surfaces.py", "verify_sweepjob.py", "verify_takedown.py",
    "verify_text.py", "verify_bloob.py", "verify_bloobyletters.py", "verify_tips.py", "verify_tools.py", "verify_tray.py", "verify_txcontract.py",
    "verify_undofast.py", "verify_version.py", "verify_videoexport.py", "verify_videopage.py",
    "verify_waits.py", "verify_watchfull.py", "verify_wateredge.py", "verify_words.py",
))


def weight(name):
    return MEASURED.get(name, SMALL)


def names_a_database(source):
    """Whether a suite's source names a database for itself: one of its own
    through harness/owndb.py, PostgreSQL's driver or an address of one, the
    seal's SKRIBL_PG_DSN, or the job's DATABASE_URL read out of the
    environment (setting it for a server of its own is not reading it). Such
    a suite is never the same run on both (SAME_ON_BOTH), whatever it puts to
    the shared server. The word PostgreSQL in a comment names nothing."""
    return bool(re.search(
        r"\bowndb\b|\bpsycopg\b|SKRIBL_PG_DSN|[\"']postgres(?:ql)?(?:\+\w+)?://"
        r"|environ\.get\(\s*[\"']DATABASE_URL|environ\[\s*[\"']DATABASE_URL[\"']\s*\](?!\s*=[^=])", source))


def suite_source(name):
    """A suite's source, and with it the source of any suite whose file it
    runs (verify_socialposts2.py is verify_socialposts.py's second half, run
    through runpy): what the file it runs names, it names."""
    text = (HARNESS / name).read_text()
    for other in re.findall(r"with_name\(\s*[\"'](verify_\w+\.py)[\"']\s*\)", text):
        if other != name and (HARNESS / other).exists():
            text += "\n" + (HARNESS / other).read_text()
    return text


def lane(name):
    """The suites one of CI's two battery lanes runs: "sqlite", every suite on
    disk; "postgresql", every suite but those that are the same run on both."""
    suites = sorted(p.name for p in HARNESS.glob("verify_*.py"))
    if name == "postgresql":
        return [s for s in suites if s not in SAME_ON_BOTH]
    return suites


def shards(n, lane_name="sqlite"):
    suites = lane(lane_name)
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


def check(n, m):
    """Both lanes whole: sqlite's N shards run every suite on disk once;
    postgresql's M run every suite once but those that are the same run on
    both; and that list names only suites that are on disk and name no
    database for themselves. (Whether a listed suite still puts nothing to
    the shared server is asked of a run: --same-check.)"""
    disk = sorted(p.name for p in HARNESS.glob("verify_*.py"))
    said = []
    got = [s for part in shards(n) for s in part]
    ok = sorted(got) == disk and len(got) == len(set(got))
    said.append(f"sqlite: {n} shards cover {len(got)} of {len(disk)} suites, each once: {ok}")
    pg = [s for part in shards(m, "postgresql") for s in part]
    want = [s for s in disk if s not in SAME_ON_BOTH]
    ok_pg = sorted(pg) == want and len(pg) == len(set(pg)) and all(shards(m, "postgresql"))
    ok = ok and ok_pg
    said.append(f"postgresql: {m} shards cover {len(pg)} of the {len(want)} suites that can tell a database, each once:"
                f" {ok_pg}")
    gone = sorted(set(MEASURED) - set(disk))
    lost = sorted(set(SAME_ON_BOTH) - set(disk))
    names = sorted(s for s in SAME_ON_BOTH if s in disk and names_a_database(suite_source(s)))
    if gone:
        said.append("measured but no longer on disk: " + ", ".join(gone))
    if lost:
        said.append("listed as the same on both, and not on disk: " + ", ".join(lost))
    if names:
        said.append("listed as the same on both, and names a database for itself: " + ", ".join(names))
    return ok and not gone and not lost and not names, said


def same_check(table):
    """A run's own table (run_harness.sh: a suite, its seconds, the
    statements it put to the shared server's database): the suites listed as
    the same on both that put something there in this run. Each is a suite
    to take off the list."""
    return same_check_rows(Path(table).read_text().splitlines(), SAME_ON_BOTH)


def same_check_rows(lines, listed):
    """--same-check's reading of a table's lines, against a list."""
    told = []
    for line in lines:
        bits = line.split()
        if len(bits) >= 3 and bits[0] in listed and bits[2].isdigit() and int(bits[2]) > 0:
            told.append((bits[0], int(bits[2])))
    return told


def main(argv):
    if len(argv) >= 3 and argv[1] == "--check":
        n = int(argv[2])
        m = int(argv[3]) if len(argv) > 3 else n
        ok, said = check(n, m)
        print("; ".join(said))
        return 0 if ok else 1
    if len(argv) == 3 and argv[1] == "--same-check":
        told = same_check(argv[2])
        for name, count in told:
            print(f"{name} is listed as the same run on both databases (harness/shard.py SAME_ON_BOTH) and put"
                  f" {count} statement(s) to this run's: take it off the list, and it runs on PostgreSQL again")
        if not told:
            print("every suite listed as the same on both put nothing to this run's database")
        return 1 if told else 0
    lane_name = "sqlite"
    if len(argv) == 3 and argv[1] in ("sqlite", "postgresql"):
        lane_name, argv = argv[1], [argv[0], argv[2]]
    m = re.fullmatch(r"(\d+)/(\d+)", argv[1] if len(argv) == 2 else "")
    if not m or not 1 <= int(m.group(1)) <= int(m.group(2)):
        print("usage: shard.py [sqlite|postgresql] I/N   (or --check N M, or --same-check TABLE)", file=sys.stderr)
        return 2
    i, n = int(m.group(1)), int(m.group(2))
    print(" ".join(shards(n, lane_name)[i - 1]))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
