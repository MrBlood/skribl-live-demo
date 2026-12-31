"""Every sentence in "How it works" is tried, not just written.

WHY THIS EXISTS. The owner, after v317: "build a check so when we go to seal we
check if How it works is updated every time -- a thing where you have to try
what you're describing to make sure it works too." verify_help already checks
that the badges add up and that a handful of features are mentioned; nothing
held the sheet to the app as a whole, and the first pass of this suite found
two sentences that were not true -- the Pad's "Which tool am I using?" named
tools the Pad does not have, and a section cap had hidden most of Flip's tool
tips on a phone.

THREE GATES, all run at the seal (release_run BATCHES):

  1. EVERY TIP IS CLAIMED. Each help pill rendered on the Pad or Flip must
     appear in CLAIMS below, with at least one way of TRYING what it says.
     A new tip with no claim fails; a claim whose tip has gone fails too, so
     the map cannot drift into describing a sheet that no longer exists.

  2. EVERY CLAIM IS REAL. A claim is either
       "verify_x.py::words"  an existing check in that suite, found by reading
                             the suite's check(...) calls with the AST -- a
                             check that names the words, not a comment that
                             happens to. The seal runs every suite and fails
                             on any red, so a claimed check that exists IS a
                             passing demonstration of the tip at the seal.
       "probe:name"          a demonstration in THIS suite, run here, that
                             does what the tip describes through the page's
                             own controls and asserts the result.

  3. EVERY CONTROL IS DESCRIBED. Each row of the ⋯ menu and each tool button
     must be named somewhere in How it works, so a feature cannot ship
     without the sheet learning about it.

Adding a feature therefore means: write its tip, and name the check that
proves it -- or write a probe here. That is the rule the owner asked for.
"""
import ast
import os
import pathlib
import re
import sys

from assertions import make_check
import browsing
import waits  # noqa: E402

BASE = os.environ.get("SKRIBL_BASE", "http://127.0.0.1:5001")
HARNESS = pathlib.Path(__file__).resolve().parent
results = []
check = make_check(results)

# ---------------------------------------------------------------- the claims
# Each tip -> the checks that try it. Pills are matched exactly as rendered.
# Where one pill text names two tips ("Opacity": the stroke's and the photo's),
# the claims cover both.
CLAIMS = {
    # Drawing tools
    "Pen": ["probe:pen", "probe:pen_swoosh", "probe:pen_finger"],
    "Eraser": ["verify_pointerpad.py::the eraser ring follows the mouse DURING an erase",
               "verify_input.py::with the stabilizer ON, an eraser point lands where the pointer is"],
    "Shape": ["probe:shape",
              "verify_tools.py::a pentagon drawn from a drag 15% taller than wide comes out with its sides EQUAL"],
    "Text": ["verify_text.py::picking it chooses Shape and Text",
             "verify_text.py::Text's drawer comes straight up under the tools",
             "verify_text.py::dragging the box moves the words by the drag",
             "verify_text.py::once the words are dragged, the drawer steps aside",
             "verify_text.py::so the words reach the top of the drawing",
             "verify_text.py::let go, and the drawer comes back",
             "verify_text.py::is the words, Write it and Style under them",
             "verify_text.py::a tap on a tile opens its slider right under it",
             "verify_text.py::Write it closes the drawer and the words write themselves",
             "verify_text.py::one Undo takes the whole line back",
             "verify_text.py::with Mirror on, a pen line is mirrored and the words are written once",
             "verify_text.py::2× takes half as long and ¼× four times",
             "verify_text.py::a letter the hand has not drawn comes in Print",
             "verify_text.py::Edit your hand goes to Your hand",
             "verify_text.py::on a page that draws itself, they write themselves",
             "verify_text.py::Size is a slider: the letters' height is its share of the drawing",
             "verify_text.py::Thickness is a slider for the words alone",
             "verify_text.py::the take Write it began ends when the words are written out"],
    "Bloob": ["verify_padbloob.py::the pill in the Pad's own bar",
              "verify_padbloob.py::a word pressed: the card goes to it from where it stands",
              "verify_padbloob.py::pushed a third of the way by a finger",
              "verify_padbloob.py::the drawing stays under its words, pale",
              "verify_padbloob.py::typed and closed at once, both are there again",
              "verify_padbloob.py::each tool is the words' alone",
              "verify_padbloob.py::a file, a draft and this device's copy have the words",
              "verify_padbloob.py::the bar's Play is there on the words' side",
              "verify_padbloob.py::the Post sheet says the words stay",
              # Flip's: one for the whole of it, its pages as they were left.
              "verify_flipbloob.py::the pill in Flip's own bar",
              "verify_flipbloob.py::and the pages under it fade out exactly as the words come",
              "verify_flipbloob.py::the paper is the same size in the same place on both sides",
              "verify_flipbloob.py::a file and this device's copy have the words",
              "verify_flipbloob.py::on the words' side the bar's Play is there as soon as there is a word",
              "verify_flipbloob.py::the Post sheet says the words stay",
              "verify_bloobpost.py::How it works says what a post here does with them",
              "verify_bloobpost.py::is a press away, says what it means, and reads",
              "verify_bloobread.py::a post's paper has two tabs for whoever may read what is on its back, and for nobody else",
              "verify_bloobread.py::the words are in no page and in no drawing, for anybody"],
    "Brush style": ["probe:brush_style"],
    "Stroke layers": ["verify_tools.py::turning Stroke layers OFF makes a self-crossing stroke BEAD"],
    "Mirror": ["verify_tools.py::a vertical mirror doubles the points"],
    "Grid": ["probe:grid"],
    "Brush size": ["verify_pressure.py::full force equals the nominal brush size, never exceeds it",
                   "verify_tools.py::move the brush size through the slider's own input event"],
    "Pressure": ["verify_pointerpad.py::a pen stroke's width follows its pressure"],
    "Tween": ["verify_inbetween.py::an in-between can be built AGAINST a generated pose"],
    "Smear": ["verify_beading.py::the smear produced a see-through ghost to measure"],
    "Liquify": ["verify_liquify.py::a real liquify stroke DOES log one entry",
                "verify_smudgeblur.py::Liquify reaches its own size, whatever the brush",
                "verify_tray.py::the size row shows under the tools for Liquify, Smudge and Blur",
                "verify_tray.py::a tool never sized follows the brush"],
    "Reveal": ["verify_reveal.py::a rub along the page before's line brings it over",
               "verify_reveal.py::with Reveal held, it shows, faintly, with the onion skin still off",
               "verify_reveal.py::Reveal is as wide as the eraser: the eraser's 5x brings a wider stretch than its 2x",
               "verify_reveal.py::rubbing the same place again brings nothing twice",
               "verify_reveal.py::one Undo takes back the whole of the last rub, every line it brought",
               "verify_reveal.py::a rub across the erased stretch brings the line on either side of it, not the stretch",
               "verify_reveal.py::on page 1 a rub does nothing"],
    "Smudge": ["verify_smudgeblur.py::smudge displaces points that were under the brush",
               "verify_smudgeblur.py::smudge SMEARS as well as displacing",
               "verify_smudgeblur.py::Smudge wears the same ring",
               "verify_smudgeblur.py::Smudge reaches its own size, whatever the brush"],
    "Blur": ["verify_smudgeblur.py::BLUR ACTUALLY SOFTENS THE EDGE",
             "verify_smudgeblur.py::blurring a line again keeps its colour",
             "verify_smudgeblur.py::up to a limit, past which another blur changes nothing",
             "verify_smudgeblur.py::Blur shows how far it reaches",
             "verify_smudgeblur.py::Blur reaches its own size, whatever the brush",
             "verify_smudgeblur.py::while its size is dragged, the ring stands at its true size"],
    "Fill": ["verify_fill.py::a closed shape fills without crying wolf",
             "verify_fill.py::...and it stopped at the lines rather than flooding the page"],
    "Select": ["verify_beading.py::the repaint ran over a real selection", "probe:select"],
    "Stamps": ["verify_stamps.py::saving puts one stamp on the shelf",
               "verify_stamps.py::choosing Stamps opens the shelf"],
    "Color": ["verify_parity.py::a fresh editor starts on #7c5cff (Skribl purple)",
              "verify_parity.py::apply reports a preset as matched and a custom colour as not",
              "verify_parity.py::recent colours keep the same number on both"],
    "Eyedropper": ["verify_visual.py::the eyedropper actually sampled something",
                   "verify_parity.py::lifting the finger picks what the lens showed",
                   "verify_parity.py::a click on the drawing picks the colour under the lens",
                   "verify_parity.py::Cancel abandons: the pen keeps its colour"],
    # Watercolor's tip (the Pad's since Dec 16, Flip's since step 2): its own suites hold each claim.
    "Watercolor": ["verify_watercolor.py::the drawer: Watercolor the drawer's width under Ink",
                   "verify_watercolor.py::...picked: the tile says Watercolor",
                   "verify_watercolor.py::...and the colour row says Paint",
                   "verify_watercolor.py::the Pad keeps what was painted",
                   "verify_watercolor.py::posted: the link page at rest and the feed's player",
                   "verify_flipwater.py::Flip's drawer: Watercolor under Ink, picked from the Brush tile",
                   "verify_flipwater.py::a page stays as wet as it was left",
                   "verify_flipwater.py::Duplicate: the copy is the page as it is now",
                   "verify_flipwater.py::...each still page shows its paint, and the page that draws itself grows its paint as it draws",
                   # ...Let it dry and the drop (the canvas is alive, Dec 16)
                   "verify_letitdry.py::Let it dry is a moment of the take's",
                   "verify_letitdry.py::...it plays the drying as a time-lapse of about a second",
                   # ...and a replay keeps that second (W1, Dec 19)
                   "verify_letitdry.py::in the Pad's own replay of a painting at 1x, the pause after its Let it dry is a second",
                   "verify_letitdry.py::...full and breathing while the paint moves",
                   "verify_letitdry.py::...an outline while the paper is only damp",
                   "verify_letitdry.py::...and gone once it is dry",
                   "verify_letitdry.py::...a tap on it opens Flip's drawer on Let it dry",
                   "verify_letitdry.py::Flip: the drop beside Play says the page you are on is wet",
                   "verify_letitdry.py::...on a dry page, none beside Play; the page left wet keeps its drop on its tile"],
    "Brush, Size, Feel, Eraser": ["verify_drawtiles.py::opens its choices, and only its",
                                  "verify_drawtiles.py::the same tile closes it (said at once)",
                                  "verify_drawtiles.py::Marker is the brush, and the tile says so",
                                  "verify_drawtiles.py::Bold sets the size to 12, the editor's own readout follows, and so does the tile",
                                  "verify_drawtiles.py::the pictures are painted in the pen's colour and follow it"],
    "Recolor": ["verify_recolor.py::a tap where two lines cross recolours the one on top, and only it",
                "verify_recolor.py::a drag recolours the three lines it crosses and no other",
                "verify_recolor.py::one Undo, from the bar, takes the whole drag back",
                "verify_recolor.py::Color gives every selected line the pen's colour, and nothing else",
                "verify_recolorplay.py::a recoloured drawing fetches it once, and plays the old colour, the run, then the new colour"],
    "Background": ["probe:background"],
    "The fan of papers": ["verify_start.py::the fan stands between where Undo and Redo will be, on every screen",
                          "verify_start.py::pressed, the four come up over the bar on every screen",
                          "verify_start.py::the page turns to it: from exactly what was there",
                          "verify_start.py::the first line gives Undo and Redo their place"],
    "Which tool am I using?": ["probe:which_tool"],
    "Tips": ["verify_tips.py::with tips off, nothing is shown", "verify_tips.py::turning tips off on Flip stores it"],
    "Theme": ["verify_theme.py::choosing light stamps the attribute",
              "verify_theme.py::a drawing's ground is IDENTICAL in both themes",
              "verify_theme.py::theme starts on",
              "verify_theme.py::a blank canvas follows the theme to the dark canvas",
              "verify_theme.py::once there is a stroke, the theme never moves the ground"],
    "Canvas": ["verify_canvas.py::strokes survive every resize untouched"],
    "Opacity": ["verify_tools.py::opacity is carried in the stored COLOUR",
                "probe:photo_adjust"],
    "Smoothing": ["verify_parity.py::each smoothing level maps to the same stabilizer strength on both"],
    "Undo & New Skribl": ["verify_ux.py::New Skribl starts a new title, not the last one",
                          "verify_ux.py::...and the saved draft it was, so the next Save updates it",
                          "verify_ux.py::NEW SKRIBL: pages, photo and music all go, as on the Pad",
                          "verify_theme.py::New Skribl in the light theme starts on Paper",
                          "verify_theme.py::its Undo brings back the dark canvas the drawing was on",
                          "verify_takeback.py::a finger kept on Undo waits a little, then goes on, a line after a line",
                          "verify_takeback.py::a finger kept on Redo puts back all there is, and stops"],
    # Zoom & pan
    "Magnifier": ["probe:magnifier"],
    "Zoom in / out": ["probe:magnifier"],
    "Pinch": ["verify_pointerpad.py::two fingers on the canvas pinch-zoom the view"],
    "Pan (desktop)": ["verify_ux.py::Space+drag does NOT draw"],
    "Move the controls": ["probe:dock"],
    "Draw in full screen": ["verify_drawfull.py::pressed, the page itself goes full screen, the header and the dock still on it",
                            "verify_drawfull.py::pressed again, the page comes back out, and the button says so",
                            "verify_drawfull.py::a drawer opens where it opens out of full screen"],
    # Recording (Pad)
    "Auto-record": ["verify_ux.py::AUTO-RECORD: the first stroke starts the take",
                    "verify_ux.py::THE DOT BREATHES: while a take records",
                    "verify_ux.py::DONE STANDS OUT: while a take records"],
    "Two timers": ["probe:takes"],
    "Pauses": ["verify_tools.py::the Pauses seg writes through to the drawing's own setting"],
    "Canvas locks between takes": ["probe:takes"],
    "Keep drawing": ["verify_ux.py::F4 setup: Keep drawing started a take", "probe:takes"],
    # One pill text on both editors since #410, so its claims cover both.
    "Play & scrub": ["verify_scrub.py::a real replay shows the bar",
                     "verify_scrub.py::it is a rounded bar of the drawing's shape",
                     "verify_replayspeed.py::the bar shows the drawing's shape: ink where it was drawn, flat where the artist paused",
                     "verify_replayspeed.py::...and slid up off the bar, the same movement covers a quarter of that (fine scrub)",
                     "verify_replayspeed.py::a sideways drag across the drawing scratches it at the finger's speed",
                     "verify_replayspeed.py::held still on the drawing, it runs on fast",
                     "verify_replayspeed.py::a sideways drag across the drawing turns a Flip's pages at the finger's speed",
                     "verify_replayspeed.py::held still on the page, its pages run on fast",
                     "verify_tappause.py::Pad: a tap on the canvas pauses the replay where it is",
                     "verify_tappause.py::Pad: a second tap carries the replay on from where it paused",
                     "probe:flip_play",
                     "verify_tappause.py::Flip: a tap on the canvas pauses the flip on the page it is on",
                     "verify_tappause.py::Flip: a second tap carries the flip on from where it paused"],
    "Speed": ["verify_replayspeed.py::...saying how long it took to draw and how fast the preview runs",
              "verify_replayspeed.py::a speed picked mid-play carries on from the same place, then runs at it",
              "verify_replayspeed.py::Fit lands the whole replay in about 30 seconds and is never slower than as drawn",
              "verify_replayspeed.py::the Post sheet asks where viewers start: Auto (chosen), As drawn, Fit, and Speed (not the speed last previewed)",
              "verify_replayspeed.py::where a post starts: none -> as drawn; Auto -> as drawn under a minute of drawing, Fit over it"],
    "Repeat": ["verify_padrepeat.py::desk: Repeat sits in the pill beside Play, after the speed, painted, off to start, its words its tooltip",
               "verify_padrepeat.py::phone: Repeat sits at the end of the bar while it plays, 34 by 27, painted, off, 8px past the bar's end and centred on it, "
               "where the bar ended; the bar still a 44px grab, and none in the line",
               "verify_padrepeat.py::on: Play goes round, round after round, playing all the while, no frame held at a turn",
               "verify_padrepeat.py::...the music begins again from its loop's start with each round, and plays on every frame between",
               "verify_padrepeat.py::turned off mid-round, that round is its last: it ends, the music with it, and goes round no more",
               "verify_padrepeat.py::Stop stops it at once, the music with it, and leaves Repeat on for the next Play",
               "verify_padrepeat.py::a link page and a post's box keep their own loop button and have no Repeat of the Pad's; Flip has none"],
    # Frames (Flip)
    "Move artwork": ["verify_move.py::every point moved by the SAME offset"],
    "Pages": ["verify_pagespan.py::Undo restores every page of the deleted run"],
    "Onion skin": ["verify_flipmotion.py::sampling an ONION pixel does not pick the onion's colour",
                   "verify_pages.py::onion depth/tint live there and are reachable"],
    # Tune's cards send More here (lib/learncard.js); these two had no tip.
    "Motion guides": ["verify_flipmotion.py::nothing is drawn while the guides are off",
                      "verify_flipmotion.py::switching them on draws a path"],
    "Watching speed": ["verify_replayspeed.py::4x turns the pages about four times as fast",
                       "verify_replayspeed.py::...and a speed picked there is the one Play uses"],
    "fps": ["verify_gifenc.py::frame delay matches the chosen fps",
            "verify_flipbeat.py::with a beat Skribl heard, Beat shows beside 24",
            "verify_flipbeat.py::with a beat tapped (Skribl not listening), Beat shows too",
            "verify_flipbeat.py::Beat picks the round nearest the speed there was",
            "verify_flipbeat.py::a quarter, one and two bars each make a round of exactly that",
            "verify_flipbeat.py::a page added keeps the round",
            "verify_flipbeat.py::playing, every round starts on the song's beat as heard",
            "verify_flipbeat.py::Play from page 8 starts the song as far into its round",
            "verify_musicthree.py::with a waltz, Beat's rounds are 1 and 2 bars, and a round of 8 pages lasts exactly three beats"],
    "Draw-on": ["verify_hold.py::a Draw-on page reaches its last stroke before the page turns"],
    "Loop": ["verify_loopui.py::Loop on a span steps x2, x3, x4, 2 s, 4 s, 6 s, Forever, then off"],
    "Keep under": ["verify_loopui.py::Keep under makes this page the page under every page after it"],
    # Music
    "Add a track": ["verify_amber.py::Pad GREEN once a track is attached", "probe:media_tabs",
                    "verify_parity.py::{}: a file dropped anywhere on the card is taken, and the wrong kind is refused",
                    "verify_musicundo.py::the bin takes the song at once and says so, with an Undo",
                    "verify_musicundo.py::Undo brings the song back as it was, and says Song restored, with a Redo"],
    "The timeline": ["verify_musictimeline.py::the timeline is the drawer's one view",
                     "verify_musictimeline.py::the view frames the loop",
                     "verify_musicsnap.py::the drawing's own lane runs under the loop, with a dashed line each time the loop comes round under it",
                     "verify_musiclane.py::each stroke's mark is the ink it was drawn in",
                     "verify_musiclane.py::each page's slot shows its own picture",
                     "verify_musiclane.py::its number on a small badge in the corner where the page is its picture at the lane's height",
                     "verify_musiclane.py::the turns after the first are its pictures too, fainter"],
    "Loop ends": ["verify_music.py::a loop's edge dragged and let go off the timeline is saved",
                  "verify_musicundo.py::an end takes a press 30px either side of its line, on the wave and by its tab, and 16px below its tab",
                  "verify_musicundo.py::40px beside a tab, past an end's reach, a press lands on nothing",
                  "verify_musicundo.py::a drag moves that end as far as the finger, and only that end",
                  "verify_musicundo.py::where the two ends' reach meets, a press takes the nearer one",
                  "verify_musictimeline.py::an end follows the finger",
                  "verify_musictimeline.py::held near the edge, the view widens smoothly",
                  "verify_musicbeat.py::an end let go on the timeline settles on the nearest beat",
                  "verify_musicbeat.py::the start let go lands on the nearest beat, and the end follows so the loop is whole beats",
                  "verify_musicsnap.py::a start let go in the silence before the music lands where the music begins",
                  "verify_musicsnap.py::...let go up to half a beat into the music, where the music begins",
                  "verify_musictimeline.py::each end's grip sits at its foot: beside either line, over the song, nothing on top is the grip",
                  "verify_musictimeline.py::the tab, pressed below the song's edge, drags its end"],
    "Move the loop": ["probe:loop_move",
                      "verify_musicundo.py::the whole song's line takes a press on its own row, and not 6px above it",
                      "verify_musictimeline.py::a finger on the song slides it under the drawing",
                      "verify_musictimeline.py::a tap on the whole song's line moves the loop there",
                      "verify_musicbeat.py::the song slid under the drawing settles the loop's start on a beat, its length kept"],
    "The loop's Undo and Redo": ["verify_musicundo.py::the loop's Undo and Redo sit at the end of the one line, in the zoom's box",
                                 "verify_musicundo.py::is a step: Undo puts the loop back as it was, and Redo takes it again",
                                 "verify_musicundo.py::however far a drag goes, it is one step",
                                 "verify_musicundo.py::the zoom, the taller box, the magnet and Lock the length are not steps",
                                 "verify_musicundo.py::a step put back leaves the magnet and Lock the length as they are",
                                 "verify_musicundo.py::a new song starts a new history"],
    "Magnify the timeline": ["verify_musictimeline.py::magnify steps 1x to 512x and says the rung",
                             "verify_musictimeline.py::under 64 samples a point, the wave itself, which crosses the middle line",
                             "verify_musictimeline.py::the middle line sits at the wave's zero",
                             "verify_musictimeline.py::each rung frames the loop over that many, the start in the middle",
                             "verify_musictimeline.py::a tap on an end's handle makes it the end zoomed around",
                             "verify_musictimeline.py::the end's own - and + make it the end zoomed around",
                             "verify_musictimeline.py::zoomed in, held at either edge, the view slides along at the zoom",
                             "verify_musictempo.py::zoomed in, an end let go within an eighth of a beat of 8 stays exactly where it was let go",
                             "verify_musictempo.py::zoomed in, a start let go stays exactly where it was let go, and a beat falls on it",
                             "verify_musicsnap.py::zoomed in, a start let go where the music begins, far from a beat, stays there, and the beat stays on the drums",
                             "verify_musictimeline.py::the zoom stays when the drawer is put away and opened again, and a new song starts at 1x",
                             "verify_musictall.py::zoomed in deep, the quiet passage fills the box"],
    "Taller timeline": ["verify_musictall.py::the taller box sits after Magnify's - and +",
                        "verify_musictall.py::it is named for what it does and says whether the box is tall",
                        "verify_musictall.py::one tap and the box glides to twice as tall, and one more back",
                        "verify_musictall.py::...Hear the loop staying where the thumb is",
                        "verify_musictall.py::two fingers spread sideways zoom in a rung for each doubling of the distance between them",
                        "verify_musictall.py::...spread up and down, the box as tall as the fingers take it, three times at most",
                        "verify_musictall.py::on a desk Ctrl and the wheel zoom the timeline a rung a notch"],
    "Length, Beat, Restart, Exact times": ["verify_musicdoors.py::each door opens its own group, one at a time",
                                           "verify_musicdoors.py::each tile says what its door is set to",
                                           "verify_musicdoors.py::opening, swapping and closing the doors keeps the loop",
                                           "verify_musicdoors.py::the doors start shut every time"],
    "Skribl's pick": ["verify_musicdoors.py::a new song starts on Skribl's pick",
                      "verify_musicdoors.py::the one line says the length heard, bold, its beats once there is a tempo",
                      "verify_musicdoors.py::Skribl's mark is on the Length tile's picture while the loop is Skribl's pick",
                      "verify_musicdoors.py::Skribl's pick, tapped, puts it back, and the loop's Undo undoes that",
                      "verify_musicears.py::a new song with a steady beat starts on the bar where the drums come in",
                      "verify_musicears.py::it is 32 beats long by the song's own beats",
                      "verify_musicears.py::-second drawing gets 16 beats, the count nearest it",
                      "verify_musicears.py::the beat heard is the song's, on the loop's start, and marked heard",
                      "verify_musicears.py::the song shimmers and the Beat tile's dots dance, the magnet breathing, all on one clock",
                      "verify_musicears.py::the pick is today's, the first 20 seconds, and no beat is set",
                      "verify_musicthree.py::a new waltz starts on one of its bars, within 10ms, and is 24 beats long by its own beats",
                      "verify_musicears.py::a loop moved before Skribl has listened stays where it was put, and the beat it heard is set"],
    "Beats": ["verify_musicbeat.py::Beats shows in the Length door, under its three choices and over Lock, once there is a beat, with the counts the song and the 20s cap have room for, the loop's own lit",
              "verify_musicbeat.py::a loop that is not whole bars, 8.24 beats, has none lit",
              "verify_musicbeat.py::a count tapped on a loop of the person's own keeps the start and makes the loop that many beats",
              "verify_musicbeat.py::near the song's end the loop moves back by whole beats, only as far as it must",
              "verify_musicbeat.py::each tap is a step the loop's Undo takes back",
              "verify_musicears.py::from the pick's 32 beats, 8 is inside the loop, on a bar within 10ms",
              "verify_musicears.py::longer, 16 from that 8 is around it and keeps its start",
              "verify_musicears.py::a loop of the person's own, its start a beat past the bar, keeps its start",
              "verify_musicthree.py::the one line and the Length tile say 24 beats, and Beats offers 3 · 6 · 12 · 24 with 24 lit"],
    "The Restart view": ["verify_musictimeline.py::the Restart view shows the loop's last 0.6s beside its first 0.6s",
                         "verify_musictimeline.py::the dot pulls the smooth restart longer or shorter",
                         "verify_musicsnap.py::in the Restart view an end let go near a beat settles on it; far from one, it stays",
                         "verify_audio.py::a 0.01s move of the end is more than a pixel and a half there"],
    "Cut on silence": ["verify_musictimeline.py::Cut on silence is on for a new song",
                       "verify_musictimeline.py::the baked loop is cut where it joins without a click",
                       "verify_musictimeline.py::Cut on silence's words say how far both ends move"],
    "Hear the loop": ["verify_audiosession.py::Preview Loop puts signal on the audio graph",
                      "verify_music.py::Hear the loop loops the baked clip (the posted loop)",
                      "verify_musicbeat.py::Hear the loop plays the music alone, round and round, and Stop stops it",
                      "verify_musicbeat.py::an end moved while the loop plays is heard from its next time round"],
    "The click": ["verify_musicclick.py::the click is the end of Hear the loop's pill",
                  "verify_musicclick.py::the click is off at first, and there once there is a beat",
                  "verify_musicclick.py::with the click on, Hear the loop ticks on each beat of what plays",
                  "verify_musicclick.py::each tick goes straight to the speakers and nowhere else, so never into a post or a file",
                  "verify_musicclick.py::the click turned on while Hear the loop plays ticks from the very next beat",
                  "verify_musicclick.py::a tick already set ahead never sounds once the click goes off or Hear stops",
                  "verify_musicclick.py::an end moved while the click plays: from the next time round it ticks the new loop",
                  "verify_musicclick.py::each beat's dot lights as it is heard"],
    "Tap the beat": ["verify_musicbeat.py::Tap the beat's first tap starts the loop and is not a beat",
                     "verify_musicbeat.py::taps in time settle on the tempo, two seconds after the last, and the one line counts the beats",
                     "verify_musicsnap.py::the timeline puts a dot on every beat in view, bigger on each bar counted from the loop's start",
                     "verify_musicsnap.py::the magnet by the zoom is there from the first, out of reach and unlit until there is a tempo",
                     "verify_musicsnap.py::the tempo is saved with the song in the drafts, and comes back with it",
                     "verify_musicears.py::the beat line says it was heard",
                     "verify_musicears.py::is heard at 120, not at 60 on its snares",
                     "verify_musicears.py::decoded at 48 kHz, as phones and Windows decode",
                     "verify_musicears.py::after a reload the loop and the heard beat come back, still heard by Skribl",
                     "verify_musicthree.py::under the tap, Beats in a bar shows 3 lit, heard by Skribl",
                     "verify_musicdoors.py::the Beat tile where its beat came from where it has room"],
    "Snap to the beat": ["verify_musicsnap.py::the magnet by the zoom is there from the first, out of reach and unlit until there is a tempo, then lit to start",
                         "verify_musicbeat.py::the start let go lands on the nearest beat, and the end follows so the loop is whole beats",
                         "verify_musicbeat.py::an end let go on the timeline settles on the nearest beat",
                         "verify_musicthree.py::an end let go at 10.8 beats settles on 11, the nearest beat, as in four",
                         "verify_musicthree.py::zoomed in, an end let go within an eighth of a beat of 12 stays",
                         "verify_musicbeat.py::beats the song has no room for are passed over",
                         "verify_musicbeat.py::an end let go counts whole beats from the start wherever it is: a start off the beat is never moved",
                         "verify_musicsnap.py::Snap to the beat off, nothing settles",
                         "verify_musicsnap.py::a start let go in the silence before the music lands where the music begins, the beat kept and the loop whole beats",
                         "verify_musicsnap.py::...let go up to half a beat into the music, where the music begins",
                         "verify_musicsnap.py::past half a beat into the music, the nearest beat, as before",
                         "verify_musictempo.py::zoomed in, a start let go stays exactly where it was let go, and a beat falls on it",
                         "verify_musicsnap.py::zoomed in, a start let go where the music begins, far from a beat, stays there",
                         "verify_musictempo.py::then at 1x a start let go lands on the new beat",
                         "verify_musictempo.py::tapped again after that, the beat is the taps' own",
                         "verify_musictempo.py::zoomed in, an end let go within an eighth of a beat of 8 stays exactly where it was let go",
                         "verify_musictempo.py::with a smooth restart the beats are counted to where the loop comes round",
                         "verify_musictempo.py::a note says so, with Undo",
                         "verify_musictempo.py::the note's Undo puts the beat back as it was",
                         "verify_musictempo.py::zoomed in, an end let go further than an eighth of a beat from whole bars settles on the nearest beat",
                         "verify_musicsnap.py::a typed end never settles, nor a locked loop's",
                         "verify_musicsnap.py::Snap to the beat with it"],
    "Follow the music": ["verify_follow.py::on, the replay is as long as the music, and the drawer says so in its own words",
                         "verify_follow.py::...each starts on a beat, halfway to the next, or a quarter of the way",
                         "verify_follow.py::...and the hand is its own: inside a line every point keeps its place",
                         "verify_follow.py::the slider all the way back is the hand's own timing",
                         "verify_follow.py::a drawing long enough for more than one round says how many",
                         "verify_follow.py::a finger takes a line to a beat",
                         "verify_follow.py::+ moves it to the next half beat",
                         "verify_follow.py::Let go, it is where the beat has it again",
                         "verify_follow.py::a finger on a line of the finished drawing chooses it: that line as it is, the rest faint",
                         "verify_follow.py::its row says which it is and when, and nothing was drawn and nothing moved",
                         "verify_follow.py::the paper puts it down",
                         "verify_follow.py::a drag that lands near its block moves the line chosen",
                         "verify_follow.py::off again, the replay is the one it was, point for point",
                         "verify_follow.py::its link plays every point where the Pad did"],
    "Smooth restart": ["verify_loopcap.py::clip shortened by exactly the crossfade",
                       "verify_music.py::Smooth restart carries a playing Hear the loop over to the new join",
                       "verify_musicdoors.py::Smooth restart's switch turns the fold on at its last length, and off"],
    "As long as my drawing": ["probe:loop_window",
                       "verify_music.py::As long as my drawing sets the loop to the replay's length",
                       "verify_musicdoors.py::Fit counts the smooth restart: what is heard is as long as the drawing"],
    "As long as my flip": ["probe:loop_window",
                         "verify_music.py::As long as my flip counts each page at its own length"],
    "Whole song": ["verify_musicdoors.py::Whole song takes all of a short song and all of a long one, and says how long",
                   "verify_wholesong.py::one tap: the song from its top to its end, cut clean, and the drawing follows it for as long as it lasts",
                   "verify_wholesong.py::and its replay is drawn at the hand's own pace, then rests to the song's end with no dot on it",
                   "verify_wholesong.py::a short drawing under a whole song draws itself again: the row says four times, each from a bar",
                   "verify_wholesong.py::plus and minus change how many: five, then as many as leave it half as long as it was drawn; once is slowly, all the way through",
                   "verify_wholesong.py::past ten minutes it is the first ten",
                   "verify_wholesong.py::Flip has the same card: the whole song, its pages going round under it",
                   "verify_wholesong.py::posted by its own sheet: the song squeezed, where it starts and ends in itself, and where each line goes",
                   "verify_wholesong.py::a saved video is as long as the song, which plays once, both its channels, read where it is",
                   "verify_wholesong.py::where a song is added it says whose song it is, once"],
    "Your video": ["verify_videopage.py::Video opens its page, one deeper in the sheet, and makes nothing",
                   "verify_videopage.py::As drawn, Tall, Wide and Square: each frame its own shape at 1080 the short way, the drawing whole in the middle, its paper to every corner",
                   "verify_videopage.py::Size makes the drawing that much bigger about the middle, a drag moves it with the hand",
                   "verify_videopage.py::two fingers size it, twice as far apart twice the size",
                   "verify_videopage.py::a tap plays it with its song from the top, the picture where the song is",
                   "verify_videopage.py::turned on, it writes itself there and then",
                   "verify_videopage.py::whole for a while, then gone before the song is far in; and it is the words that are typed",
                   "verify_videopage.py::in every shape the file is 1080 the short way, with its song, as long as the page said",
                   "verify_videopage.py::Flip's Video opens the same page and makes nothing",
                   "verify_videopage.py::each page is there for its own time and in its own order, twice round"],
    "Hear the restart": ["verify_audio.py::no click at the seam",
                         "verify_music.py::Hear the restart plays the join, smooth restart and all"],
    "Play with my drawing": ["verify_musicdoors.py::Play with my drawing is the editor's own Play",
                             "verify_musicdoors.py::with nothing drawn, Play with my drawing waits"],
    "Play with my flip": ["verify_musicdoors.py::Play with my drawing is the editor's own Play",
                               "verify_musicdoors.py::with nothing drawn, Play with my drawing waits"],
    "Beats in a bar": ["verify_musicthree.py::every song in three is heard in three",
                       "verify_musicthree.py::every song in four is heard in four",
                       "verify_musicthree.py::under the tap, Beats in a bar shows 3 lit, heard by Skribl",
                       "verify_musicthree.py::a tap on 4 leaves the loop where it is, to the millisecond, and counts it in four",
                       "verify_musicthree.py::then it says set by you",
                       "verify_musicthree.py::with the bar set to four, Skribl's pick counts in four",
                       "verify_musicthree.py::3 again is Skribl's bar again",
                       "verify_musicthree.py::a tapped beat Skribl never heard reads 4 and says nothing",
                       "verify_musicthree.py::the timeline's dots are bigger on every third beat from the loop's start",
                       "verify_musicthree.py::'a bar' in Each press is three beats",
                       "verify_musicthree.py::the click's higher tick and the lit beat's bigger light fall on every third beat",
                       "verify_musicthree.py::the bar set to four, the four rounds are back",
                       "verify_musicthree.py::after a reload the waltz comes back in three",
                       "verify_musicthree.py::a bar set by you comes back set by you",
                       "verify_musicthree.py::the 4 and the 3 stay put under the finger"],
    "Start and end": ["verify_parity.py::a nudge moves the trim edge by the same amount on both",
                      "verify_musicdoors.py::a typed time moves its end, and a time that is not one puts it back",
                      "verify_musicdoors.py::untouched, - and + move 0.1s, or a bar once there is a tempo while Snap to the beat is on, and say which",
                      "verify_musicdoors.py::Each press picks the step and keeps it, a tempo or not",
                      "verify_musicdoors.py::Lock the length moves both ends together",
                      "verify_musicdoors.py::Exact times opens under the timeline: scrolled as far as the page goes, what it edits is still on the screen",
                      "verify_musicdoors.py::scrolled up past the header, it shows under the header, on the drawer to the pixel",
                      "verify_musicdoors.py::a tap on it takes the page back up to the timeline, the drawer still open, and it goes"],
    # Background image
    "Add a photo": ["verify_parity.py::loading a photo marks the tab on both", "probe:media_tabs",
                    "verify_parity.py::{}: a file dropped anywhere on the card is taken, and the wrong kind is refused",
                    "verify_parity.py::{}: the bin asks once, then removes -- by pointer and by keyboard"],
    "Fill / Fit / Stretch (image framing)": ["verify_parity.py::both surfaces place a {} photo identically"],
    "Reposition": ["verify_pointerpad.py::a mouse drags the photo in reposition mode"],
    "Zoom": ["probe:photo_adjust"],
    "Blur (the image)": ["probe:photo_adjust", "verify_inline.py::a photo authored BLURRED is soft"],
    "Reset": ["probe:photo_adjust"],
    # Save, export & sharing
    "Autosave": ["verify_pages.py::the restored draft reopens on the same page",
                 "verify_drafts.py::after restore, Post is live"],
    "Saved drafts": ["verify_clouddrafts.py::with storage hung, Save draft still saves",
                     "verify_ux.py::opening a backup file lets go of the saved draft",
                     "verify_clouddrafts.py::with work on the canvas, ONE tap puts the saved drawing on the canvas",
                     "verify_clouddrafts.py::after keeping what was on the canvas in Drafts: one more draft, holding that drawing",
                     "verify_clouddrafts.py::Flip: one tap opens the draft"],
    "Name": ["verify_ux.py::Undo brings the old title back with the drawing, on both editors",
             "verify_posttitle.py::a named drawing's title starts with its name"],
    "Backups": ["verify_ux.py::FORMAT: a replay .skribl loads in Pad"],
    "Export": ["verify_gifenc.py::Pad exports a valid GIF89a too", "verify_canvas.py::GIF exports at the new canvas size"],
    "Post": ["verify_sheetswipe.py::mid-send, neither a swipe nor the grabber closes the post sheet",
             "verify_createpost.py::the author stamp is the id the host passed",
             "verify_postmoment.py::the card shows the posted title, its whole caption in its words with two lines of it shown and a 'more'",
             "verify_postmoment.py::it puts the sheet away and starts a new drawing, offering Undo"],
    "Your Skribl Library": ["verify_library.py::it reaches Pad, Flip, Your Skribl Library and the gallery"],
    "Photo & music": ["verify_amber.py::the track itself is restored — bytes, not a re-add card"],
    "If media goes missing": ["verify_amber.py::the amber pill NAMES the way out, on a button that says Re-add"],
    "Report a problem": ["verify_library.py::which copies this page's details, and says it did",
                         "verify_amber.py::the report names the refused write and its reason"],
    "Menus & panels": ["verify_sheetswipe.py::tapping the grabber closes it",
                       "verify_sheetswipe.py::a swipe down follows the finger",
                       # a drawer stays open while you draw, fading while the pen is down (Dec 17)
                       "verify_drawerstays.py::with the draw drawer open, a line, a colour picked, a second line",
                       "verify_drawerstays.py::a colour from the drawer, Undo, and a page's tile each leave the drawer open",
                       "verify_drawerstays.py::while the pen is down the drawer and its tab fade to a tenth"],
}

# ⋯-menu rows and tool buttons that are named in the sheet by another word.
ALIASES = {"Flip Mode": "Flip", "Skribl Pad": "Pad", "Public gallery": "public gallery",
           "Open a draft…": "Open a draft", "Export…": "Export", "Open a backup…": "backup",
           "Save a backup": "backup", "Name this skribl": "Name this skribl",
           "artmove": "Artwork", "stamp": "Stamps", "More tools": None}


# ------------------------------------------------ gate 2: reading the suites
def check_names(suite):
    """Every check(...) name in a suite, f-strings with {} for their holes."""
    path = HARNESS / suite
    if not path.is_file():
        return None
    names = []
    for n in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "check" and n.args:
            a = n.args[0]
            if isinstance(a, ast.Constant) and isinstance(a.value, str):
                names.append(a.value)
            elif isinstance(a, ast.JoinedStr):
                names.append("".join(v.value if isinstance(v, ast.Constant) else "{}" for v in a.values))
    return names


print("\nCLAIMS — each one names a check that exists, or a probe below")
# A dict literal keeps the LAST of two equal keys and says nothing, so a pill
# claimed twice is a claim thrown away: #410 renamed Flip's "Flip it & scrub"
# to the Pad's "Play & scrub", and the Pad's seven claims for it went unread.
# Read off this file's source, because the dict itself has already lost them.
_keys = [k.value for n in ast.walk(ast.parse(pathlib.Path(__file__).read_text(encoding="utf-8")))
         if isinstance(n, ast.Assign) and any(getattr(t, "id", None) == "CLAIMS" for t in n.targets)
         for k in n.value.keys if isinstance(k, ast.Constant)]
_twice = sorted({k for k in _keys if _keys.count(k) > 1})
check("every pill is claimed once (a second claim replaces the first without a word)",
      _keys and not _twice, ", ".join(_twice) or f"{len(_keys)} pills, each once")
_cache = {}
_bad_refs = []
for pill, refs in CLAIMS.items():
    if not refs:
        _bad_refs.append(f"{pill}: no claim at all")
    for ref in refs:
        if ref.startswith("probe:"):
            continue
        suite, _, words = ref.partition("::")
        if suite not in _cache:
            _cache[suite] = check_names(suite)
        names = _cache[suite]
        if names is None:
            _bad_refs.append(f"{pill}: {suite} does not exist")
        elif not any(words in nm for nm in names):
            _bad_refs.append(f"{pill}: no check in {suite} says {words!r}")
check("every claimed check exists, by name, in the suite it names",
      not _bad_refs, "; ".join(_bad_refs[:6]))


# --------------------------------------------------------- gate 2: the probes
def fresh(b, path, **kw):
    ctx = b.new_context(viewport=kw.pop("viewport", {"width": 1280, "height": 900}), **kw)
    pg = ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    browsing.goto(pg, BASE, path)
    pg.evaluate("() => { localStorage.clear(); }")
    browsing.goto(pg, BASE, path)
    pg.wait_for_timeout(600)
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide(); }")
    return ctx, pg, errs


def canvas_sel(path):
    return "#canvas" if path != "/flip" else "#pad"


def drag(pg, sel, x0, y0, x1, y1, steps=10):
    box = pg.locator(sel).bounding_box()
    pg.mouse.move(box["x"] + x0, box["y"] + y0)
    pg.mouse.down()
    pg.mouse.move(box["x"] + x1, box["y"] + y1, steps=steps)
    pg.mouse.up()
    pg.wait_for_timeout(150)


# Both editors keep a stroke as a run of points, the first marked `start`.
COUNT = {"/skribl-pad": "() => strokes.length", "/flip": "() => frames[idx].strokes.length"}
POINTS = {"/skribl-pad": "(n) => strokes.slice(n).map(q => ({ x: q.x, y: q.y, start: !!q.start }))",
          "/flip": "(n) => frames[idx].strokes.slice(n).map(q => ({ x: q.x, y: q.y, start: !!q.start }))"}
TOOL = {"/skribl-pad": "() => tool", "/flip": "() => flipTool"}
SERIAL = {"/skribl-pad": "() => JSON.stringify(serializeSkribl())",
          "/flip": "() => JSON.stringify(serializeFlip({ recipes: true }))"}
SURFACES = (("Pad", "/skribl-pad"), ("Flip", "/flip"))


def probe_pen(b, nm, path):
    """Picking any colour switches you back to the Pen."""
    ctx, pg, errs = fresh(b, path)
    pg.evaluate("() => document.getElementById('eraserToolBtn').click()")
    before = pg.evaluate(TOOL[path])
    pg.evaluate("() => document.querySelector('#colorGroup .color-dot:not(.active)').click()")
    after = pg.evaluate(TOOL[path])
    ctx.close()
    return before == "eraser" and after == "pen" and not errs, f"eraser -> {before}, after a colour -> {after}"


def probe_shape(b, nm, path):
    """Shape draws a rectangle instead of a freehand stroke."""
    ctx, pg, errs = fresh(b, path)
    pg.evaluate("() => document.getElementById('shapeToolBtn').click()")
    pg.evaluate("() => { const r = document.querySelector('[data-shape=\"rect\"]'); r && r.click(); }")
    n0 = pg.evaluate(COUNT[path])
    # A diagonal drag: freehand, that is a line through the middle of its box.
    drag(pg, canvas_sel(path), 80, 80, 260, 200)
    pts = pg.evaluate(POINTS[path], n0)
    kind = pg.evaluate("() => shapeKind")
    ctx.close()
    if not pts:
        return False, f"kind={kind}, nothing was drawn"
    starts = sum(1 for q in pts if q.get("start"))
    xs, ys = [q["x"] for q in pts], [q["y"] for q in pts]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    # Every point of a rectangle lies on the edge of its own box; a freehand
    # diagonal puts nearly all of them inside it.
    inside = sum(1 for q in pts if min(q["x"] - x0, x1 - q["x"], q["y"] - y0, y1 - q["y"]) > 2)
    big = (x1 - x0) > 100 and (y1 - y0) > 60
    return kind == "rect" and starts == 1 and inside == 0 and big and not errs, \
        f"kind={kind}, one stroke={starts == 1}, {len(pts)} points, {inside} off the edge, box {x1 - x0:.0f}x{y1 - y0:.0f}"


def probe_brush_style(b, nm, path):
    """Marker is wider and see-through at one width; Pen is the plain line."""
    ctx, pg, errs = fresh(b, path)
    last = COUNT[path].replace(".length", "[" + COUNT[path].split("=> ")[1].replace(".length", ".length - 1") + "]")
    drag(pg, canvas_sel(path), 60, 60, 240, 60)
    pen = pg.evaluate(f"() => {{ const s = ({last.split('=> ')[1]}); return {{ w: s.width || s.size, c: s.color, b: s.brush || null }}; }}")
    pg.evaluate("() => document.querySelector('[data-brush=\"marker\"]').click()")
    drag(pg, canvas_sel(path), 60, 140, 240, 140)
    mk = pg.evaluate(f"() => {{ const s = ({last.split('=> ')[1]}); return {{ w: s.width || s.size, c: s.color, b: s.brush || null }}; }}")
    ctx.close()
    wider = (mk["w"] or 0) > (pen["w"] or 0)
    return wider and mk != pen and not errs, f"pen {pen}, marker {mk}"


def probe_grid(b, nm, path):
    """Grid overlays guides; they are never saved into the drawing."""
    ctx, pg, errs = fresh(b, path)
    grid_el = "#padGrid" if path != "/flip" else "#flipGrid"
    drag(pg, canvas_sel(path), 60, 60, 200, 120)
    s0 = pg.evaluate(SERIAL[path])
    pg.evaluate("() => document.getElementById('gridBtn').click()")
    pg.wait_for_timeout(200)
    shown = pg.evaluate(f"() => {{ const g = document.querySelector('{grid_el}'); const cs = g && getComputedStyle(g);"
                        " return !!g && cs.display !== 'none' && cs.visibility !== 'hidden' && parseFloat(cs.opacity) > 0; }")
    s1 = pg.evaluate(SERIAL[path])
    pg.evaluate("() => document.getElementById('gridBtn').click()")
    pg.wait_for_timeout(200)
    hidden = pg.evaluate(f"() => {{ const g = document.querySelector('{grid_el}'); const cs = g && getComputedStyle(g);"
                         " return !g || cs.display === 'none' || parseFloat(cs.opacity) === 0 || !g.classList.contains('on') && !g.classList.contains('show'); }")
    # serialize stamps a fresh draft id and time on every call; the drawing is the rest.
    strip = lambda s: re.sub(r'"(savedAt|createdAt|updatedAt|draftId|title)":"[^"]*"', "", s)
    ctx.close()
    return shown and hidden and strip(s0) == strip(s1) and not errs, \
        f"shown={shown} hidden again={hidden} saved drawing unchanged={strip(s0) == strip(s1)}"


def probe_background(b, nm, path):
    """Background sets the colour behind the drawing, and it is saved with it."""
    ctx, pg, errs = fresh(b, path)
    pg.evaluate("() => document.querySelector('[data-bg=\"#1a0a0a\"]').click()")
    pg.wait_for_timeout(150)
    got = pg.evaluate("() => bgColor")
    saved = "#1a0a0a" in pg.evaluate(SERIAL[path]).lower()
    ctx.close()
    return got.lower() == "#1a0a0a" and saved and not errs, f"bgColor={got}, in the saved drawing={saved}"


def probe_which_tool(b, nm, path):
    """The tool you hold is shown next to the pointer."""
    ctx, pg, errs = fresh(b, path)
    box = pg.locator(canvas_sel(path)).bounding_box()
    if path == "/flip":
        pg.evaluate("() => document.getElementById('smudgeToolBtn').click()")
        badge = ".flip-tool-badge"
    else:
        pg.evaluate("() => document.getElementById('shapeToolBtn').click()")
        badge = "#shapeCursor"
    pg.mouse.move(box["x"] + 120, box["y"] + 120)
    pg.mouse.move(box["x"] + 150, box["y"] + 140, steps=4)
    pg.wait_for_timeout(150)
    shown = pg.evaluate(f"() => {{ const e = document.querySelector('{badge}'); if (!e) return null;"
                        " const g = e.querySelector('svg');"
                        " return getComputedStyle(e).display !== 'none' && !!g && g.childElementCount > 0; }")
    ctx.close()
    return shown is True and not errs, f"{badge} shown with a glyph: {shown}"


def probe_select(b, nm, path):
    """Select: drag a box around part of the drawing to pick it up."""
    if path != "/flip":
        return True, "Flip only"
    ctx, pg, errs = fresh(b, path)
    drag(pg, "#pad", 100, 100, 180, 160)
    pg.evaluate("() => document.getElementById('selectToolBtn').click()")
    drag(pg, "#pad", 60, 60, 260, 220)
    picked = pg.evaluate("() => selSpans.length")
    ctx.close()
    return picked >= 1 and not errs, f"strokes picked up: {picked}"


def probe_magnifier(b, nm, path):
    """Magnifier shows the zoom pill; + zooms in; turning it off returns to 100%."""
    ctx, pg, errs = fresh(b, path)
    pg.evaluate("() => document.getElementById('magnifyBtn').click()")
    pg.wait_for_timeout(250)
    hud = pg.evaluate("() => { const h = document.getElementById('zoomHud'); return !!h && !h.hidden && getComputedStyle(h).display !== 'none'; }")
    val = "() => (document.querySelector('#zoomHud .zoom-val-input, #zoomHud [data-zoom-val], #zoomHud .zoom-val') || {}).value || (document.querySelector('#zoomHud .zoom-val') || {}).textContent || ''"
    z0 = pg.evaluate(val)
    pg.evaluate("() => document.getElementById('zoomInBtn').click()")
    pg.wait_for_timeout(250)
    z1 = pg.evaluate(val)
    pg.evaluate("() => document.getElementById('magnifyBtn').click()")
    pg.wait_for_timeout(250)
    z2 = pg.evaluate(val)
    num = lambda s: float(re.sub(r"[^0-9.]", "", str(s)) or 0)
    ctx.close()
    return hud and num(z1) > num(z0) and num(z2) in (0, 100) and not errs, f"pill={hud} zoom {z0!r} -> {z1!r} -> off {z2!r}"


def probe_dock(b, nm, path):
    """Dragging the pill's grip puts the zoom controls anywhere on the screen,
    off the drawing too, and they are there again after a reload (owner:
    "draggable anywhere on screen"; the magnifier mock, "All yes")."""
    ctx, pg, errs = fresh(b, path)
    pg.evaluate("() => document.getElementById('magnifyBtn').click()")
    pg.wait_for_timeout(300)
    hud0 = pg.locator("#zoomHud").bounding_box()
    grip = pg.locator("#zoomGrip").bounding_box()
    pg.mouse.move(grip["x"] + grip["width"] / 2, grip["y"] + grip["height"] / 2)
    pg.mouse.down()
    # To the screen's left edge, which is off the page on every editor here.
    pg.mouse.move(8 + grip["width"] / 2, 200, steps=12)
    pg.mouse.up()
    pg.wait_for_timeout(400)
    WHERE = """() => { const h = document.getElementById('zoomHud').getBoundingClientRect(),
        w = document.querySelector('.canvas-wrap, .flip-wrap').getBoundingClientRect(),
        g = document.getElementById('zoomGrip').getBoundingClientRect(), at = document.elementFromPoint(g.left + g.width / 2, g.top + g.height / 2);
      return { x: Math.round(h.left), y: Math.round(h.top), off: h.right <= w.left + 1, painted: !!at && document.getElementById('zoomHud').contains(at) }; }"""
    hud1 = pg.evaluate(WHERE)
    pg.reload()
    pg.wait_for_timeout(800)
    pg.evaluate("() => { window.SkriblHints && SkriblHints.hide(); document.getElementById('magnifyBtn').click(); }")
    pg.wait_for_timeout(300)
    hud2 = pg.evaluate(WHERE)
    ctx.close()
    ok = hud1["off"] and hud1["painted"] and abs(hud1["y"] - (200 - grip["height"] / 2)) <= 2 and hud2["x"] == hud1["x"] and hud2["y"] == hud1["y"]
    return ok and not errs, f"pill {round(hud0['x'])},{round(hud0['y'])} -> {hud1} -> after a reload {hud2}"


def slow_drag(pg, sel, x0, y0, x1, y1, ms):
    """A drag that takes `ms` of real time, so the drawing has a length."""
    box = pg.locator(sel).bounding_box()
    pg.mouse.move(box["x"] + x0, box["y"] + y0)
    pg.mouse.down()
    n = max(4, ms // 40)
    for i in range(1, n + 1):
        pg.mouse.move(box["x"] + x0 + (x1 - x0) * i / n, box["y"] + y0 + (y1 - y0) * i / n)
        pg.wait_for_timeout(40)
    pg.mouse.up()
    pg.wait_for_timeout(150)


def probe_takes(b, nm, path):
    """Pad: the badge counts drawing time not pauses; a stopped take locks; Keep drawing adds one."""
    if path == "/flip":
        return True, "Pad only"
    ctx, pg, errs = fresh(b, path)
    import time as _t
    t0 = _t.time()
    slow_drag(pg, "#canvas", 60, 60, 260, 90, 1300)
    pg.wait_for_timeout(2500)                      # a pause: on the clock, not in the replay
    slow_drag(pg, "#canvas", 60, 140, 260, 170, 1300)
    wall = _t.time() - t0
    pg.evaluate("() => document.getElementById('recordBtn').click()")
    pg.wait_for_timeout(300)
    badge = pg.evaluate("() => document.getElementById('durationBadge').textContent")
    shown = pg.evaluate("() => !document.getElementById('durationBadge').hidden")
    play_s = pg.evaluate("() => getPlaybackDuration()") / 1000
    n0 = pg.evaluate(COUNT[path])
    drag(pg, "#canvas", 60, 220, 220, 250)
    n1 = pg.evaluate(COUNT[path])
    locked = pg.evaluate("() => document.querySelector('.canvas-wrap').classList.contains('locked')"
                         " && !document.getElementById('addTakePill').hidden")
    pg.evaluate("() => document.getElementById('addTakePill').click()")
    pg.wait_for_timeout(200)
    drag(pg, "#canvas", 60, 300, 220, 330)
    n2 = pg.evaluate(COUNT[path])
    ctx.close()
    m = re.fullmatch(r"(\d+):(\d\d)", badge.strip())
    badge_s = int(m.group(1)) * 60 + int(m.group(2)) if m else -1
    ok = (shown and 2.0 <= play_s < wall - 2.0 and badge_s == int(play_s)
          and locked and n1 == n0 and n2 > n1 and not errs)
    return ok, (f"badge {badge!r} for {play_s:.1f}s of drawing vs {wall:.1f}s on the clock; "
                f"locked={locked}; strokes after Stop {n0} -> {n1}, after Keep drawing {n2}")


def probe_flip_play(b, nm, path):
    """Play plays the pages in a loop; the scrub bar reaches any page."""
    if path != "/flip":
        return True, "Flip only"
    ctx, pg, errs = fresh(b, path)
    for i in range(3):
        drag(pg, "#pad", 60 + 40 * i, 60, 120 + 40 * i, 140)
        pg.click("#addblank")
        pg.wait_for_timeout(150)
    seen = set()
    pg.evaluate("() => document.getElementById('play').click()")
    for _ in range(15):
        pg.wait_for_timeout(80)
        seen.add(pg.evaluate("() => (typeof playIdx !== 'undefined' ? playIdx : idx)"))
    playing = pg.evaluate("() => playing")
    # The scrub bar: press at its left end and drag to its right end.
    box = pg.locator("#flipProgress").bounding_box()
    at = []
    if box and box["width"] > 20:
        y = box["y"] + box["height"] / 2
        pg.mouse.move(box["x"] + 2, y)
        pg.mouse.down()
        at.append(pg.evaluate("() => idx"))
        pg.mouse.move(box["x"] + box["width"] - 2, y, steps=10)
        at.append(pg.evaluate("() => idx"))
        pg.mouse.up()
    n = pg.evaluate("() => frames.length")
    pg.evaluate("() => { if (playing) document.getElementById('play').click(); }")
    ctx.close()
    scrubbed = at == [0, n - 1]
    return playing and len(seen) >= 3 and scrubbed and not errs, \
        f"playing={playing}, pages seen while playing {sorted(seen)}, scrub first/last {at} of {n}"


def _with_photo(pg, path):
    import base64
    png = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")
    inp = "#photoInput" if path != "/flip" else "#imageInput"
    pg.set_input_files(inp, {"name": "probe.png", "mimeType": "image/png", "buffer": png})
    pg.wait_for_timeout(1500)


def probe_photo_adjust(b, nm, path):
    """Zoom scales the photo, Opacity fades it, Blur softens it, Reset puts all three back."""
    ctx, pg, errs = fresh(b, path)
    _with_photo(pg, path)
    set_ = """([id, v]) => { const e = document.getElementById(id); if (!e) return false;
        e.value = v; e.dispatchEvent(new Event('input', { bubbles: true })); e.dispatchEvent(new Event('change', { bubbles: true })); return true; }"""
    pg.evaluate("() => { const b = document.querySelector('.photo-fit-btn[data-fit=\"cover\"], [data-fit=\"cover\"]'); b && b.click(); }")
    for idv in (("photoZoom", "200"), ("photoOpacity", "40"), ("photoBlur", "6")):
        pg.evaluate(set_, list(idv))
    pg.wait_for_timeout(250)
    READ = {"/skribl-pad": "() => ({ zoom: photoZoom, opacity: photoOpacityVal_, blur: photoBlur_ })",
            "/flip": "() => ({ zoom: photoZoom, opacity: photoOpacity, blur: photoBlur })"}[path]
    mid = pg.evaluate(READ)
    pg.evaluate("() => document.getElementById('resetPhotoBtn').click()")
    pg.wait_for_timeout(250)
    after = pg.evaluate(READ)
    ctx.close()
    changed = mid["zoom"] > 1.5 and mid["opacity"] < 0.6 and mid["blur"] > 0
    reset = after["zoom"] == 1 and after["opacity"] == 1 and after["blur"] == 0
    return changed and reset and not errs, f"set {mid}, after Reset {after}"


def _with_music(pg, path, seconds=8):
    import io, math, struct, wave
    buf = io.BytesIO()
    with wave.open(buf, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(8000)
        w.writeframes(b"".join(struct.pack("<h", int(8000 * math.sin(i / 9))) for i in range(8000 * seconds)))
    pg.set_input_files("#musicInput", {"name": "probe.wav", "mimeType": "audio/wav", "buffer": buf.getvalue()})
    pg.wait_for_function("() => typeof audioDuration !== 'undefined' && audioDuration > 0", timeout=20000)
    pg.wait_for_timeout(300)


DRAWING_S = {"/skribl-pad": "() => getPlaybackDuration() / 1000", "/flip": "() => frames.length / fps"}


def probe_loop_window(b, nm, path):
    """As long as my drawing makes what is heard exactly as long as the drawing plays."""
    ctx, pg, errs = fresh(b, path)
    if path == "/flip":
        for i in range(11):
            drag(pg, "#pad", 60 + 10 * i, 60, 120 + 10 * i, 140)
            pg.click("#addblank")
    else:
        slow_drag(pg, "#canvas", 60, 60, 300, 200, 2600)
        pg.evaluate("() => document.getElementById('recordBtn').click()")
    _with_music(pg, path)
    want = pg.evaluate(DRAWING_S[path])
    floor = pg.evaluate("() => window.SkriblLoopTrim.MIN_LOOP_SECONDS")
    pg.evaluate("() => { trimStart = 0; trimEnd = audioDuration; updateTrimUI(); }")
    pg.evaluate("() => document.getElementById('matchDrawingBtn').click()")
    pg.wait_for_timeout(300)
    got = pg.evaluate("() => ({ s: trimStart, e: trimEnd, xf: loopCrossfadeMs })")
    ctx.close()
    # What is heard: the smooth restart folds its length off the selection
    # (lib/audioloop.js caps the fold at half of it).
    length = (got["e"] - got["s"]) - min(got["xf"] / 1000, (got["e"] - got["s"]) / 2)
    # Above the loop's floor and under the track, so "matches" is not a clamp.
    ok = floor + 0.2 < want < 7.0 and abs(length - want) < 0.06 and not errs
    return ok, f"heard {length:.2f}s (smooth restart {got['xf']}ms) for a drawing that plays {want:.2f}s (the loop's floor is {floor}s)"


def probe_loop_move(b, nm, path):
    """Dragging the song under the drawing slides the loop without resizing it."""
    ctx, pg, errs = fresh(b, path)
    _with_music(pg, path)
    browsing.pad_drawer(pg, "music", settle=0)      # Media, then Music (both editors)
    pg.wait_for_timeout(800)
    pg.evaluate("() => { trimStart = 2; trimEnd = 5; updateTrimUI(); }")
    pg.wait_for_timeout(400)
    # The song's lane, half way across: inside the loop, clear of its two
    # handles (9% and 87% of the way across, the view's framing).
    box = pg.locator("#musicTlStage").bounding_box()
    before = pg.evaluate("() => ({ s: trimStart, e: trimEnd })")
    x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] * 0.65
    pg.mouse.move(x, y)
    pg.mouse.down()
    pg.mouse.move(x - 60, y, steps=8)              # the song goes left, so the loop takes in later music
    pg.mouse.up()
    pg.wait_for_timeout(200)
    after = pg.evaluate("() => ({ s: trimStart, e: trimEnd })")
    ctx.close()
    slid = after["s"] > before["s"] + 0.2
    same = abs((after["e"] - after["s"]) - (before["e"] - before["s"])) < 0.02
    return slid and same and not errs, f"loop {before['s']:.2f}-{before['e']:.2f} -> {after['s']:.2f}-{after['e']:.2f}"


def probe_pen_swoosh(b, nm, path):
    """The Pen button shows your ink; tap it again for its options; drag it sideways for size."""
    ctx, pg, errs = fresh(b, path, viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
    ink = """(hexc) => { const c = document.getElementById('penSwoosh'); if (!c || !c.width) return -1;
        const d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
        const t = [1, 3, 5].map(i => parseInt(hexc.substr(i, 2), 16)); let n = 0;
        for (let i = 0; i < d.length; i += 4)
          if (Math.abs(d[i] - t[0]) < 40 && Math.abs(d[i + 1] - t[1]) < 40 && Math.abs(d[i + 2] - t[2]) < 40) n++;
        return n; }"""
    cur = browsing._PAD_CUR                      # either editor's drawer controller
    pink0 = pg.evaluate(ink, "#ff48b0")
    pg.click("#penToolBtn"); pg.wait_for_timeout(350)
    opened = pg.evaluate(cur)
    pg.click('#colorGroup .color-dot[data-color="#ff48b0"]'); pg.wait_for_timeout(250)
    pink1 = pg.evaluate(ink, "#ff48b0")
    # Flip closes the drawer on a pick (its long-standing behaviour); the Pad
    # keeps it open, and the pen tapped again closes it.
    if pg.evaluate(cur) == "draw":
        pg.click("#penToolBtn"); pg.wait_for_timeout(350)
    closed = pg.evaluate(cur)
    bb = pg.locator("#penToolBtn").bounding_box(); x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
    s0 = pg.evaluate("() => size")
    pg.mouse.move(x, y); pg.mouse.down(); pg.mouse.move(x + 60, y, steps=10); pg.mouse.up(); pg.wait_for_timeout(300)
    s1, after = pg.evaluate("() => size"), pg.evaluate(cur)
    ctx.close()
    ok = pink0 == 0 and pink1 > 20 and opened == "draw" and closed is None and s1 == s0 + 10 and after is None and not errs
    return ok, (f"pink in the swoosh {pink0} -> {pink1} px; pen again opened {opened!r}, again {closed!r}; "
                f"drag +60px: size {s0} -> {s1}, drawer {after!r}")


def probe_pen_finger(b, nm, path):
    """A finger's sideways drag on Pen moves the size as far as a mouse's."""
    # pen_swoosh drags with a mouse, which a browser never pans. A finger's drag
    # is the browser's to pan unless the button says otherwise: Chrome took it
    # after about four moves and sent pointercancel, so +60px moved the size 3
    # where a mouse moves it 10, on both editors.
    ctx, pg, errs = fresh(b, path, viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
    bb = pg.locator("#penToolBtn").bounding_box(); x, y = bb["x"] + bb["width"] / 2, bb["y"] + bb["height"] / 2
    pg.evaluate("""() => { window.__pe = {}; ['pointermove', 'pointerup', 'pointercancel'].forEach(t =>
        window.addEventListener(t, () => { window.__pe[t] = (window.__pe[t] || 0) + 1; }, true)); }""")
    cdp = ctx.new_cdp_session(pg)
    touch = lambda t, px=None: cdp.send("Input.dispatchTouchEvent", {"type": t, "touchPoints": [] if px is None else [{"x": px, "y": y, "id": 1}]})
    s0 = pg.evaluate("() => size")
    touch("touchStart", x); pg.wait_for_timeout(40)
    for k in range(1, 21):
        touch("touchMove", x + 60 * k / 20); pg.wait_for_timeout(16)
    touch("touchEnd"); pg.wait_for_timeout(300)
    s1, pe, after = pg.evaluate("() => size"), pg.evaluate("() => window.__pe"), pg.evaluate(browsing._PAD_CUR)
    ctx.close()
    ok = s1 == s0 + 10 and not pe.get("pointercancel") and after is None and not errs
    return ok, f"finger +60px: size {s0} -> {s1}; pointer events {pe}; drawer {after!r}"


def probe_media_tabs(b, nm, path):
    """Media opens Photo or Music behind the drawing; the tabs switch; Media again closes."""
    ctx, pg, errs = fresh(b, path, viewport={"width": 402, "height": 874}, has_touch=True, is_mobile=True)
    cur = browsing._PAD_CUR
    vis = "(id) => { const e = document.getElementById(id); return !!e && e.offsetParent !== null; }"
    pg.click("#mediaOpenBtn"); pg.wait_for_timeout(350)
    a = (pg.evaluate(cur), pg.evaluate(vis, "photoUploadBtn"))
    pg.click("#mediaTabMusic"); pg.wait_for_timeout(350)
    m = (pg.evaluate(cur), pg.evaluate(vis, "musicUploadBtn"),
         pg.evaluate("() => document.getElementById('mediaTabMusic').getAttribute('aria-selected')"))
    pg.click("#mediaOpenBtn"); pg.wait_for_timeout(350)
    c = (pg.evaluate(cur), pg.evaluate(vis, "mediaTabs"))
    ctx.close()
    ok = a == ("photo", True) and m == ("music", True, "true") and c == (None, False) and not errs
    return ok, f"Media -> {a}; Music tab -> {m}; Media again -> {c}"


PROBES = {"pen": probe_pen, "pen_swoosh": probe_pen_swoosh, "pen_finger": probe_pen_finger, "media_tabs": probe_media_tabs, "shape": probe_shape, "brush_style": probe_brush_style, "grid": probe_grid,
          "background": probe_background, "which_tool": probe_which_tool, "select": probe_select,
          "magnifier": probe_magnifier, "dock": probe_dock, "takes": probe_takes,
          "flip_play": probe_flip_play, "photo_adjust": probe_photo_adjust, "loop_window": probe_loop_window,
          "loop_move": probe_loop_move}

_named = {r[6:] for refs in CLAIMS.values() for r in refs if r.startswith("probe:")}
check("every probe a claim names is written", _named <= set(PROBES), str(sorted(_named - set(PROBES))))

from playwright.sync_api import sync_playwright   # noqa: E402

# Every control the ⋯ menu holds: its rows, and since the tiles (after v323)
# the tiles, the editor switch, New Skribl's Start and the foot's link.
MENU = """() => [...document.querySelectorAll(':is(#menuSheet, #moreMenu) :is(.menu-item, .menu-tile, .menu-editor, .menu-start, .menu-foot-link)')]
    .map(b => { const t = b.querySelector('.menu-item-text');
                const n = t ? [...t.childNodes].filter(c => c.nodeType === 3).map(c => c.textContent).join('') : b.textContent;
                return n.replace(/\\s+/g, ' ').trim(); })
    .filter(Boolean)"""
TOOLS = "() => [...document.querySelectorAll('[data-tool]')].map(b => b.getAttribute('data-tool'))"
# Flip's page-bar buttons, by the words ON them: the sheet said "＋ Page" for a
# button that had read "Duplicate" for many releases.
PAGE_BAR = "() => [...document.querySelectorAll('.addbtn')].map(b => b.textContent.replace(/\\s+/g, ' ').trim())"
HELP_TEXT = "() => document.getElementById('helpDrawer').textContent.replace(/\\s+/g, ' ')"

# GATE 3b: EVERY CONTROL IN THE DRAWERS AND BARS IS DESCRIBED (the owner,
# before the v329 seal: "are you sure that the how it works is all up to date
# with all the tools and functions in pad and flip?"). Gate 3 reads tools and
# ⋯ rows only, so Flip's selection bar (Flip, Duplicate, Cut, Paste), the move
# bar's typed offset, the Pad's GIF background and the music's Step size were
# in no tip while it was green. This reads every named control on the page
# (button, input, select, switch, tab) outside the sheets that explain
# themselves, and asks the sheet for its name, as the control says it, or for
# the phrase CONTROL_ALIASES gives it. An alias is checked like a name (it must
# be in the sheet) and one no control uses fails, so the table cannot rot.
# Named exceptions, each for a reason: a pen colour or a background swatch
# (the Color and Background tips describe the swatches, not each hue: read
# from lib/palette.js and #bgGroup, not typed), an option of a group the sheet
# describes (Coarse in a described Grid density), and GENERIC's words.
SHEETS = ("#helpDrawer, #menuSheet, #moreMenu, #exportSheet, #postSheet, #reportSheet, #leaveSheet, "
          "#homeScreenSteps, #homeScreenBanner, #bookRoot, #askSheet, #playerMenu, #cloudDraftsSheet, template")
CONTROLS = """(sheets) => { const out = [], seen = new Set();
  for (const el of document.querySelectorAll('button, input:not([type=hidden]):not([type=file]), select, [role=button], [role=switch], [role=tab]')) {
    if (el.closest(sheets)) continue;
    const vis = (el.textContent || '').replace(/\\s+/g, ' ').trim();
    const name = (el.getAttribute('aria-label') || vis || el.getAttribute('title') || '').replace(/\\s+/g, ' ').trim();
    if (!name || seen.has(name)) continue; seen.add(name);
    const grp = el.closest('[role=group], [role=radiogroup], [role=tablist], .seg');
    let g = grp && grp !== el ? (grp.getAttribute('aria-label') || '') : '';
    const lb = grp && grp.getAttribute('aria-labelledby');
    if (!g && lb) g = ((document.getElementById(lb.split(' ')[0]) || {}).textContent || '').trim();
    out.push({ name, vis, group: g, swatch: !!el.closest('#colorGroup .color-dot:not(.color-custom), #bgGroup .bg-swatch:not(.bg-custom)')
               || (window.SkriblPalette && SkriblPalette.PEN.some(c => c.name === name)) });
  }
  return out; }"""
# A control named in the sheet by other words: its name -> the sheet's phrase.
CONTROL_ALIASES = {
    # Watercolor's paper buttons (the Pad's and Flip's): each named by what the tip says it does
    "Wet paper Soak it first": "wet paper soaks the paper first", "Dry paper Set what’s there": "dry paper sets what's there",
    "Wetness Show the wet": "wetness shows where it's still wet",
    # ...Let it dry beside them, and the drop that opens the drawer on it (lib/wetsign.js)
    "Let it dry Rims and all": "let it dry dries it all now",
    # the header and the dock
    "Post to Skribl": "tap post to give it a title", "More options": "the ⋯ menu",
    "Name your skribl": "the name goes with its drafts", "Watching speed, 1×": "tap the speed in it",
    "Watching speed": "the speeds sit where", "Undo last stroke": "the undo button",
    "Redo last stroke": "redo puts it back", "Toggle magnify controls": "toggles the zoom pill",
    "Close the drawer (drag up for more)": "a tap on the grey bar at its top",
    "Close Text": "a tap on the grey bar at its top",   # Text's drawer's grabber (lib/textwrite.js)
    "Close the drawer": "the tab on a drawer's edge puts it away",   # the tab beside the drawing on a desk (lib/drawers.js)
    # the draw drawer
    "Pick a color from the canvas": "pick any color already on the canvas",
    "Recolor lines": "tap recolor beside the eyedropper", "Custom drawing color": "the rainbow one to mix your own",
    "Custom canvas background": "the rainbow one for your own",
    "Any color for the paper": "white, or any color",      # the fan of papers, before there is a line (lib/paperpick.js)
    "Stroke opacity": "lowers how solid each new stroke is",
    # the four tiles (lib/drawtiles.js): each tile is named by its value, so by its group
    "Brush, size, feel and eraser": "the four tiles under the colors",
    # the Pad's six (Watercolor its own, Dec 16) and Flip's five share their first four
    "Brush": "pen, marker, pencil, air", "Stroke smoothing": "evens out shaky lines",
    "Stylus pressure": "varies the line width as you press", "Eraser width": "is how wide it rubs out",
    "Quick sizes": "four quick sizes",
    "Number of sides": "poly offers sides", "Corner rounding": "offers rounding",
    "Draw-on replay": "makes a page draw itself",
    # Tune
    "Grid overlay": "overlays alignment guides", "Mirror drawing": "reflects what you draw",
    "Tint onion pages": "tints them by distance",
    # the zoom pill
    "Zoom out": "use + / −", "Fit to screen": "fit returns to 100%",
    # Flip's bars and strip
    "Move offset in canvas units. Activate to type exact coordinates.": "type them as x, y",
    "Offset as x, y": "type them as x, y", "Which pages to move": "and following",
    "Hold page 1, shown 1 time": "to hold it longer", "Delete page 1": "to delete a page",
    "Pick something with Select": "pick part of your drawing with select",
    "Stamp size, as a percentage": "size scales the stroke widths",
    # the music drawer
    "Add music A song you made, or one you’re allowed to use MP3, WAV, M4A or OGG": "add a track",
    "Toggle music on or off": "turns the music off without removing it",
    "Remove the track": "removes the track",
    # the loop's own pair, at the end of the one line under the timeline
    "Undo a change to the loop": "takes back the last change to the loop",
    "Redo a change to the loop": "and redo takes it again",
    # - and + say how far a press goes (0.1s; a bar once there is a tempo, which this page has not)
    "Start of loop, 0.1s earlier": "move each with − and +", "Start of loop, 0.1s later": "move each with − and +",
    "End of loop, 0.1s earlier": "move each with − and +", "End of loop, 0.1s later": "move each with − and +",
    "Smooth restart length": "it makes the loop shorter by its length",
    # named with what they say before there is a drawing
    "As long as my drawing once you've drawn": "makes what you hear as long as your",
    "As long as my flip once you've drawn": "makes what you hear as long as your",
    # the photo drawer
    "Add a photo JPG, PNG, GIF or WebP · or drop one here": "add a photo",
    "Toggle image on or off": "hides the photo without removing it", "Remove the photo": "removes the photo",
    "Reposition image": "drag to move the image", "Scale the photo without moving your drawing": "scale the image up",
    "Fade the photo back so your lines read clearly": "fade the image back",
    "Soften the photo so it does not compete with the drawing": "soften the image",
    "Reset adjustments": "returns the adjustments",
}
# Words that name a kind of control, not a function: a − and + beside a
# slider, a ✕ that puts a note away.
GENERIC = {"Decrease", "Increase", "Dismiss",
           "How it works"}   # Flip's own button for this sheet: the one control it need not describe
PILLS = "() => [...document.querySelectorAll('#helpDrawer .help-pill')].map(p => p.textContent.trim())"

alias_used = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    rendered = set()
    for nm, path in SURFACES:
        ctx, pg, errs = fresh(b, path)
        waits.help_in(pg)
        pills = pg.evaluate(PILLS)
        rendered |= set(pills)
        missing = sorted({x for x in pills if x not in CLAIMS})
        check(f"{nm}: every tip in How it works is claimed by a check that tries it",
              len(pills) >= 40 and not missing, f"unclaimed: {missing}")
        # gate 3: every control is described
        text = pg.evaluate(HELP_TEXT).lower()
        # The row that opens this sheet is the one row it need not describe.
        menu = [m for m in pg.evaluate(MENU) if "How it works" not in m and m != "i"]
        tools = pg.evaluate(TOOLS) + pg.evaluate(PAGE_BAR)
        undescribed = []
        for label in menu + tools:
            word = ALIASES.get(label, label)
            if word is None:
                continue
            if word.lower() not in text:
                undescribed.append(label)
        check(f"{nm}: every ⋯ menu row and every tool is named in How it works",
              len(menu) >= 8 and len(tools) >= 3 and not undescribed, f"not described: {undescribed}")
        # gate 3b: every named control in the drawers and bars
        ctrls = pg.evaluate(CONTROLS, SHEETS)
        flat = " ".join(text.replace("\u2019", "'").split())
        def said(phrase):
            return " ".join(phrase.lower().replace("\u2019", "'").split()) in flat
        loose, used = [], set()
        for c in ctrls:
            if c["swatch"] or c["name"] in GENERIC or said(c["name"]) or (len(c["vis"]) > 2 and said(c["vis"])):
                continue
            if c["name"] in CONTROL_ALIASES:
                used.add(c["name"])
                if said(CONTROL_ALIASES[c["name"]]):
                    continue
            if c["group"] and (said(c["group"]) or (c["group"] in CONTROL_ALIASES and said(CONTROL_ALIASES[c["group"]]))):
                used.add(c["group"])
                continue
            loose.append(c["name"])
        alias_used[nm] = used
        check(f"{nm}: every named control in the drawers and bars is described in How it works",
              len(ctrls) >= 60 and not loose, f"{len(loose)} of {len(ctrls)} not described: {loose}")
        if path == "/flip":
            # ...and the other direction, for the tip that names buttons by their
            # words: every button the Pages tip names is a button on the page.
            named = pg.evaluate("""() => { const t = [...document.querySelectorAll('#helpDrawer .help-tip')]
                .find(x => x.querySelector('.help-pill').textContent.trim() === 'Pages');
                return t ? [...t.querySelectorAll('.help-desc strong')].map(s => s.textContent.trim()) : null; }""")
            bar = pg.evaluate(PAGE_BAR)
            # A name the add row lacks is still a real button when one on the
            # page is called by it (the page bar's Delete, Undo); a glyph is
            # the strip's own (the arrows, a tile's x, a phone tile's ⋯).
            real = pg.evaluate("""(names) => names.filter(w => [...document.querySelectorAll('button')].some(b =>
                ((b.getAttribute('aria-label') || b.textContent || '').trim().toLowerCase()).startsWith(w.toLowerCase())))""",
                [w for w in (named or []) if w not in bar])
            ghosts = [w for w in (named or []) if w not in bar and w not in real and w not in ("←", "→", "✕", "⋯")]
            check("Flip: every page button the Pages tip names is a button on the page",
                  named and not ghosts, f"named {named}, the page bar has {bar}")
        # THE QUICK START'S WAY INTO THE DRAW MENU IS THE ONE THAT WORKS. Flip's
        # step 1 sent people to "the color dot" for a release after the toolbar
        # redesign took that dot away (outside audit V319-007): the steps are
        # not pills, so gate 1 never read them. Any step that sends someone to
        # the Draw menu must send them through the Pen, which probe:pen_swoosh
        # below proves on both editors opens it.
        steps = pg.evaluate("""() => [...document.querySelectorAll('#helpDrawer .help-step .help-desc')]
            .filter(d => /Draw\\s+menu/i.test(d.textContent))
            .map(d => ({ text: d.textContent.replace(/\\s+/g, ' ').trim().slice(0, 80),
                         pen: [...d.querySelectorAll('strong')].some(s => /^Tap Pen again$/i.test(s.textContent.trim())) }))""")
        wrong = [x["text"] for x in steps if not x["pen"]]
        if steps:
            check(f"{nm}: a quick-start step that points at the Draw menu says to tap Pen again",
                  not wrong, f"points elsewhere: {wrong}")
        ctx.close()
    stale = sorted(k for k in CLAIMS if k not in rendered)
    check("no claim describes a tip that is no longer there", not stale, str(stale))

    print("\nPROBES — each one does what its tip says, through the page's own controls")
    for name, fn in PROBES.items():
        for nm, path in SURFACES:
            try:
                ok, detail = fn(b, nm, path)
            except Exception as e:      # a probe that cannot run has not shown anything
                ok, detail = False, f"{type(e).__name__}: {str(e)[:160]}"
            check(f"{nm}: probe:{name} — {fn.__doc__.strip().splitlines()[0]}", ok, detail)
    stale = sorted(k for k in CONTROL_ALIASES if not any(k in u for u in alias_used.values()))
    check("every alias for a control is still used by a control on Pad or Flip",
          bool(alias_used) and not stale, f"stale: {stale}")
    b.close()

bad = [r for r in results if not r[0]]
print(f"\n{'=' * 62}\n{len(results) - len(bad)}/{len(results)} passed"
      + ("" if not bad else "  FAILURES: " + ", ".join(r[1] for r in bad)))
sys.exit(1 if bad else 0)
