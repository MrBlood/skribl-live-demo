# Real-device checklist

What the suites cannot prove. They run headless Chromium on Linux: no iOS
Safari, no Apple Pencil, no VoiceOver, no silent switch, no Dynamic Type. Every
line below is a thing that has broken on a real phone before, or would, with
the suites green. About thirty minutes on an iPhone; do it before a release
the owner will show people, and after anything touching input, audio, zoom or
text size.

Open the live site in **Safari** (not an in-app browser) unless a line says
otherwise. For each line: do it, and it is right if what follows the arrow
happens. Anything else is a bug; `•••` → **Report a problem** takes a line
about it and sends it, with the details, to your Reports.

## Ten minutes, first: what only a hand and an ear can tell (Dec 24)

The owner's brief for the three days: "cut my device check to ten minutes of
taps that only a hand and an ear can do, and say plainly what that engine
cannot tell us." These twelve are that. Everything under this section is the
long list, for when one of these goes wrong or a release is shown to people.

In the Blooby app, opened from its Home Screen icon, signed in.

- [ ] **It opens.** Swipe Blooby away, open it again → the splash, then Home,
      sharp at the top and with its bar at the very foot of the screen.
- [ ] **The pull.** On Home, pull down far and let go → the ring turns and
      the page reloads, once and smoothly. (Seen, Dec 23: "The reload
      works.") Pull a little and let go → it glides shut.
- [ ] **A line of a poem.** The pencil, type a line, then swipe Blooby away
      and open it again → the pencil still holds your line.
- [ ] **Typing.** While typing it, the page does not zoom in, and when the
      keyboard goes the bar is back at the foot of the screen.
- [ ] **A hill.** The pencil → Draw → one long line with a finger → it
      follows the finger with no gaps, and the page under it does not move.
      Two fingers pinch → it zooms and leaves no mark.
- [ ] **Done, Add to post, Post** → your post's page, and the drawing draws
      itself there.
- [ ] **A moon.** On somebody's drawing, the pen → theirs is faint under
      your finger → a small line → Done → Post → it plays theirs, then yours.
- [ ] **Turned.** Turn the phone sideways and back, on Home and in the Pad →
      each comes back as it was, and every button still answers. If one does
      not: a screenshot, and which screen (this is the lock-up of Dec 23).
- [ ] **By ear.** A post with a song, sound on → you hear it. Flip the
      ringer switch to silent and play it again → note whether you still
      hear it (nobody has said yet).
- [ ] **A video out.** In the Pad, ⋯ → Export → Video → on "Your video",
      Make the video → Save to Photos → in Photos it plays, with its song.
- [ ] **The stopwatch.** Tap round for a minute (Home, the Gallery, a post,
      your profile), then Settings → Running Blooby → read out the line
      under "Where that time goes".
- [ ] **The look.** Anything soft, grey, cramped or jumpy on the way: a
      screenshot. You catch what no check does.

**What the iPhone engine on GitHub has told us, and what it cannot.** After
every merge, WebKit (the engine Safari is built on, in its Linux build, on an
iPhone 15's screen) walks this same story on Blooby's own pages: a line typed
in Make and kept over a reload; posted, and not in Make again on Back; a line
drawn in the Pad over the page, posted, and its player showing ink; a friend's
draw-back, and the first artist finding it; the Studio, the full-screen feed,
Settings, the Gallery, Activity, a profile's tabs; the pull to refresh's own
code, with a finger played by events of a finger's shape; and the phone's
own stopwatch, which that engine counts (WebKit 26.6 says when it first
painted: 84 ms on its first run) (`harness/webkit_smoke.py`). So a script error, a missing feature or a
refused request in that engine is found there, not on your phone. IT CANNOT
TELL US: a finger on glass (how a line follows it, a palm, a pinch); the Home
Screen app itself (its frame, the clock's strip, Liquid Glass at the top,
the bar at the foot, what a swipe away keeps); how the pull feels, or whether
the page stretches under it; the keyboard and the zoom it can cause; the
ringer switch and anything you hear; Save to Photos; a passkey and Face ID;
the phone turned; San Francisco's own shapes; and what the phone does to an
app it has put away. Those twelve taps are for exactly that.

## First time: the hello

The hello plays once per browser, on the first visit. Add `?hello=again` to
the address to see it again; every reload of that address replays it.

- [ ] Signed in (the site is locked to everybody else), open
      `https://blooby.app/skribl-pad?hello=again` → blooby writes itself in
      one stroke, the blush dot falls, splats a little and becomes the period,
      then the ink lifts away left to right into the canvas. Sharp edges, not
      soft; about three and a half seconds.
- [ ] Reload it and watch the very first moment → the hello's ground is there
      from the start; the canvas does not flash up first.
- [ ] Reload, and while it plays tap where the `•••` menu sits, top right →
      the hello goes and the menu stays shut.
- [ ] The same with `/flip?hello=again` → the same hello, then Flip.
- [ ] Settings → Accessibility → Motion → Reduce Motion on, reload → the mark
      shows still, dot at rest, and simply fades. (Turn it off again after.)
- [ ] Open the Pad from the Home Screen icon for the first time → note
      whether the hello plays (the Home Screen app keeps its own storage, so
      it may meet it as a first visit).

## Drawing (Pad)

- [ ] Draw a long stroke fast → the line follows the finger with no gaps or
      lag, and the page does not scroll.
- [ ] Two fingers on the canvas, pinch → the drawing zooms, and no stroke is
      left behind from the fingers landing.
- [ ] With an Apple Pencil (iPad): press lightly, then hard → the line gets
      wider. With a finger → the width does not change.
- [ ] Draw (recording starts by itself), tap Done, press Play → the drawing
      replays as drawn, the scrub bar moves, and it stops at the end.
- [ ] While it replays, tap the speed in "watching at 1×" under the drawing →
      a row of speeds opens above it; tap 4× → the row closes and the drawing
      carries on from where it was, four times as fast.
- [ ] Drag the bar under the drawing → a bubble shows the time; keep the finger
      down and slide it up → the same movement moves the drawing more slowly.
      Drag sideways across the drawing itself → it scrubs too; a tap still
      pauses.
- [ ] On a shared link (`/s/<id>`), tap the drawing while it plays → it pauses
      with a play mark in the middle; tap again → it carries on.
- [ ] Tap the zoom % and type a number → the page does NOT zoom in (a text
      field under 16px makes iOS magnify the whole page).

## Recolor (Pad, then Flip)

- [ ] Draw three lines in three colours, open the draw drawer → the
      eyedropper and Recolor sit side by side at the end of the Pen |
      Background row, and the nine colours below have clear room between
      them (nothing touching at the phone's width).
- [ ] Pick a new colour, tap Recolor → the drawer closes and the bottom bar
      reads "Tap a line to recolor" with the pen's colour, Undo and Done;
      nothing else on the page moves.
- [ ] Tap a line → the new colour runs along it from your finger, both ways
      at once. Drag across the other two → both change. Put two fingers down
      to pinch → nothing is recoloured.
- [ ] Undo in the bar → the last tap or drag goes back. Tap the colour in the
      bar → the drawer opens; pick a colour → it closes and you are still in
      Recolor. Done → back to the pen.
- [ ] Press Play → each recoloured line first draws in its old colour; at the
      moment you recoloured it the new colour runs along it, and the replay
      carries on. The bar under the drawing has a dot of the new colour where
      each change happens (a colour that would not show against the bar has a
      ring round it).
- [ ] Post it and open its link, in light and in dark → the same replay and
      the same dots.
- [ ] In Flip, draw a line on a page, Recolor it, Undo, Recolor again, Done →
      it behaves as on the Pad (Flip has no replay of the change, and no dots).

## Sound

- [ ] Add music, draw, tap Done, play back with the ring/silent switch ON (silent) →
      the drawing plays; note whether sound plays. Then switch silent OFF and
      play → sound plays.
- [ ] Play a post with sound in the feed, then tap a second one → the first
      stops, only the second is heard.

## Posting and drafts

- [ ] Draw something, close the tab, reopen the Pad → "Draft restored" and the
      drawing is back.
- [ ] Turn on Airplane Mode, post → "Couldn't post. Your drawing is still here,
      saved on this device. Try again when you're back online." with a Try again. Airplane Mode off, Try again → it posts and the device copy
      is gone.
- [ ] Two Safari tabs of the Pad: draw in one, then in the other, close both,
      open the Pad again → the newest drawing opens and "Another drawing is
      waiting, from a different tab at …" offers the other. Open it → the page
      reloads into it, says "The drawing you had open is in Drafts" and asks
      nothing more; Keep for later → it shows under Drafts in the Library.
- [ ] Library → Drafts on the phone: a draft's ⋯ → Open in Pad (or Flip),
      Save a .skribl file, and Delete, last, which asks once. Save a .skribl
      file → Files has a .skribl that the Pad's Open a file… opens. A Flip
      draft with in-between pages says to open it in Flip and save it there.
- [ ] In a **Private** tab, draw and post → it works; nothing throws, even
      though storage is refused there.
- [ ] Feed demo: write a line, attach a Skribl, write another line, Post →
      all the words, then the drawing (the drawing goes after the words, as a
      photo does).

## Exporting

- [ ] From the Pad, export a recoloured drawing as a GIF and open the file
      it gives you → a glowing dot rides the line as it draws, sits on the tap in
      the new colour while a colour runs, and is gone from the finished
      drawing.
- [ ] Export the same drawing as a video, once with music added → note
      whether the phone made an MP4 or a WebM, whether it plays on the phone,
      and whether the music is in it. The glowing dot rides it as in the GIF.

## Reading and hearing it (accessibility)

- [ ] Settings → Accessibility → Display & Text Size → Larger Text, near the
      top → headers, menus and the player controls still fit; no text is cut
      off or overlapping.
- [ ] Turn on VoiceOver. On a shared link (`/s/<id>`), swipe through → every
      control is read with a name (Play, Restart, Loop, Mute, Full screen),
      not "button".
- [ ] VoiceOver in the `•••` menu on the Library → it is announced as a menu or
      dialog, swiping stays inside it, and closing returns you to `•••`.
- [ ] Pinch-zoom the page itself on the Gallery → it zooms (the site must
      never block pinch-zoom).

## Look

- [ ] Settings → Display → Light, then Dark → Pad, Flip, Library and Gallery
      follow it when the menu's Theme is System.
- [ ] On the Gallery, tap a pale drawing, then a dark one → the controls are
      white glass on the pale one and dark glass on the dark one, with no grey
      band across the drawing and its bottom corners still round. A drawing
      with no sound has no Mute button at all, and nothing moves when it starts.
- [ ] THE QUIET PLAYER (Jan 1). Any drawing on the whole screen, from a post, the
      Gallery, a shared link, the Pad or Flip → everything round it is in the
      drawing's own ink, flat on its own paper: no violet button, no glass, no
      haze. Another drawing, another ink; on a photo, the photo's own light.
      Every word reads, also where a line of the drawing runs under it.
- [ ] ...put a finger on its line and slide → the line opens under the finger
      into the movement of the hand that drew it, the time rides over the
      finger, all the rest steps aside; lift → a plain line again, and
      everything back. It should feel like one thing opening, never a jump.
- [ ] ...tap the speed → every speed, in the words' own place; tap one → shut.
      Loop has a dot under it while it is on. The × at the top is the way out,
      and sound is beside it on a drawing that has some.
- [ ] ...a signed drawing, to its end → the name stands over the line; touch it
      → everything makes room while the words come, and is back in an ink that
      reads on them (an evening one: in the night's light).
- [ ] Turn the phone sideways on the Pad and on a shared link → nothing is cut
      off, and the drawing is not stretched.
- [ ] Flip with a dozen pages, a loop and a hold of ×2 → every word on the page
      strip reads in SF and nothing sits on anything else, even on page 10 and
      on; the page you are on has one ⋯ in its top corner, and its menu's
      Delete removes the page (Undo brings it back).
- [ ] Add to Home Screen, open it from there → it opens without Safari's bars,
      with the right icon and name.
- [ ] In the Library, play a Flip with Loop off → it ends on its last page,
      whole, not on a blank first page.
- [ ] How it works → Trading card (a Pad example) and A card that waves (a
      Flip one) → the skribl title's dot sits straight over the i, as in the
      header.

## BloobToob, the wrapping and the editors' tops (Dec 18 to 19)

Signed in. Safari, then the Home Screen app: the app keeps its own storage,
so its first time is its own.

- [ ] On Home, the TV beside the ☰ at the top left → tap it: BloobToob opens
      on what Home shows, "bloobtoob." in Blooby's hand after the back arrow,
      and the chip at the top right saying which ("Everyone ⌄", say).
- [ ] The first time the TV shows, a tip under it: "BloobToob lives here now:
      drawings, one after another." → touch the pill under it: the pill
      switches and the tip goes. Reload → no tip.
- [ ] In BloobToob, tap the chip → Following, Everyone and Moving under it,
      the one playing ticked; tap the drawing → they close, it keeps playing
      and nothing opens; tap the chip, then Moving → Moving plays and the chip
      says Moving.
- [ ] A drawing wrapped in paper that peels, on Home: its corner rests turned
      back → pull it with a finger: the paper follows; let go past a third →
      it comes off and the drawing starts; let go short → it lies back down.
- [ ] The Pad's top, then Flip's: PAD (FLIP) in a purple box beside blooby.,
      its letters in the box's middle (SF here; the suites measure other
      faces) → anything off-centre is a bug; send a picture.

## Watching, your own replay settings (Dec 19)

Signed in, in the Home Screen app. Settings → Watching.

- [ ] Sound → On. Open a drawing with music → as it starts, it plays with
      sound after your first tap on the page, the ringer switch on silent
      too. Tap its speaker → quiet, and the next drawing starts quiet too
      until the app is closed.
- [ ] Playing by themselves → When I tap. Open BloobToob → the drawing waits
      at its start with its play button; tap it → it plays.
- [ ] With Reduce Motion on (Settings → Accessibility → Motion) and Watching
      back on As they open → BloobToob waits for a tap too.

## The light Pad's first frame, and Running Blooby (Dec 20)

Signed in, in the Home Screen app, in the light theme.

- [ ] Swipe the app away and open it again, then the pencil → Pad → after
      "Opening the Pad…" the canvas comes up on clean Paper, "Draw
      anything" readable: no black, no dark edges, nothing fading in
      (#1417, #1418; this box has no Safari to see it).
- [ ] Settings → Running Blooby says what needs you (or "Nothing needs
      you."); See how Blooby is running → the page, with a way back to
      Settings at the top. The lock reads on; "Pages answer in about …"
      shows a figure after a few taps around the site.

## The phone's own stopwatch (Dec 23)

Signed in as the owner, in the Home Screen app.

- [ ] Tap around for a minute: Home, the Gallery, a post, your profile, the
      Studio. Then Settings → Running Blooby → under "Pages answer in…",
      "On a phone, a tap shows its page in about … s", the kinds of page you
      tapped with a time each, and under it "Where that time goes". Tell Cal
      the three numbers of the last line: they say whether the wait is the
      app gliding away, the trip, or the phone drawing the page.
- [ ] If it says "No taps timed in the last hour" after tapping around, tell
      Cal: then this iPhone does not say when it painted, and the count
      needs another way.
- [ ] THE PAD AND FLIP (Dec 24). From Home: the pencil, Draw, wait until the
      Pad is up, then its × to put it away. The same with Flip. Then
      Running Blooby → the line under "On a phone, a tap shows its page…"
      names "the Pad" and "Flip" with a time each: from your tap until you
      could draw. Tell Cal both numbers. (Open the Pad a second time from
      the same page and it is there at once: that one is not counted.)

## The canvas's edge (Dec 21)

- [ ] In the Pad, pick a bright background of your own → its corners are as
      bright as its middle, with one thin line round it and a hair of shadow
      under its bottom edge. The same in Flip, and on the drawing's own page.
- [ ] Put a photo behind the drawing and zoom in → it stays inside the
      canvas's round corners, in the Pad and in Flip (the frame's old mask,
      which held it there in an old Safari, is gone).

## Signed-in devices, Back to your Studio, Save to Photos and Plays (Dec 20, afternoon and evening)

Signed in, in the Home Screen app, with Blooby signed in on the Windows
computer too.

- [ ] Settings → Signing out lists this iPhone first ("This iPhone", no
      button) and the Windows computer under it with the day it signed in.
      Tap the computer's Sign out → "Sign out of the Windows computer?" →
      Sign out there → it leaves the list, and the computer's next page
      asks for the passkey (#1424).
- [ ] Your own posted drawing → `⋯` → Back to your Studio → the sheet names
      it and says what goes → Move it back → the Studio, the drawing there as
      a draft; it is gone from Home and your page (#1425, #1428).
- [ ] In the Pad, `⋯` → Export → PNG → the sheet says "Your picture is
      ready" with its picture → Save to Photos → the phone's own sheet →
      Save Image → it is in Photos. The same for a video (Save Video) and a
      GIF; close the phone's sheet without choosing → the Export sheet still
      waits; Flip the same (#1427).
- [ ] Post a short drawing with Plays → On a loop (under "Viewers start
      at") → on Home it draws itself again and again, its ∞ lit; tap the ∞
      → it stops at its end. Edit post on a drawing that plays once → Plays
      → On a loop → Save your changes → it loops on Home. In BloobToob it
      keeps playing until you swipe on. A Flip the same, from its first page
      (#1431).

## Follow the music (Dec 22)

In the Home Screen app, sound on, a song of your own if you have one.

- [ ] In the Pad, draw something for a quarter of a minute, then the music
      drawer, add a song → under the wave, Follow the music. Turn it on → the
      lines in the strip glide to fit the song, and the line under it says your
      drawing lasts as long.
- [ ] Play with my drawing → lines start on the beat, and the last one is done
      as the music comes round. Listen for the drawing being early or late: it
      should feel exactly on it. (A phone's own sound can run a little late;
      say so if it does.)
- [ ] Rest a finger on a line's block in the strip → its picture shows above
      your finger. Drag it to a beat → it goes with you, lands on the beat, and
      stands on a stem. − and + under it move it a little. Let go → it is
      back with the rest.
- [ ] Slide a finger down over the strip → the page scrolls, and no line moves.
- [ ] Post it, open its link → it plays in time, and says so: "in time with its
      music".

## A whole song (Dec 22)

In the Home Screen app, with a song of your own of two or three minutes, and
the silent switch ON for the first step.

- [ ] In the Pad, with a drawing finished, the music drawer, add the song →
      Length → Whole song → the strip is all of it, and it says how long. Play
      with my drawing → you hear it with the phone on silent, and the drawing
      lasts to its last second.
- [ ] Scroll up to your drawing and tap a line on it → that line stays bright
      and the rest goes faint, and its place is ringed in the strip. The page
      does not jump. Slide your finger to another line → it takes the light.
      Tap the bare paper → everything is back.
- [ ] Choose a line again, then drag its ring in the strip, or press − and + →
      it moves. Play → it comes at the moment you gave it.
- [ ] Turn Follow the music off → Play → it is drawn at your pace, then rests
      while the song plays on.
- [ ] A short doodle under the same song → "Draws itself" and how many times.
      − and + change it. Play → it draws itself, rests, fades, and starts again
      on the beat; nothing hops.
- [ ] Post one of them (Only people with the link is fine) → how long did the
      sheet take to be ready? Open its link → the song starts at once, drawing
      and song stay together to the end, and it stops there.
- [ ] Watch it in the feed, scroll away and back → the song stops, and starts
      again when you play it.
- [ ] ⋯, Export, Video → it is as long as the song, with the song in it. Play it
      from Photos.
- [ ] In Flip, a song, Length → Whole song → its pages go round until it ends.

## Your video (Dec 22)

The same drawing and song as above, in the Pad on the iPhone.

- [ ] ⋯, Export, Video. A page opens, "Your video", with the finished drawing and a
      play button. Nothing is being made yet.
- [ ] Tap the picture. It plays with its song. With the phone's silent switch ON it
      is heard all the same.
- [ ] While it plays, tap Tall, Wide, Square, As drawn. The frame glides each time and
      the song goes on.
- [ ] Tall, then two fingers on the picture, apart: the drawing grows. One finger moves
      it. The sheet stays put (a drag down on the picture must not close it).
- [ ] Turn on Its name at the start. The song's name and yours write themselves under
      the drawing. Type another word: it is that word that is written.
- [ ] Make the video, and leave the phone alone while it works: the screen stays on. The
      bar fills where the button was. How long does it take? Then
      Save to Photos, and play it there full screen: sharp, its song in time, its name,
      the credit under the drawing at the end.
- [ ] Once more, and tap the cross half way: it stops, and nothing is saved.

- [ ] On the computer, the same → the file is 1440 by 1080 as drawn (right-click it,
      Properties, Details).
- [ ] In Flip, a few pages and a song, ⋯, Export, Video → the same page, its pages
      turning in the frame with the song. Make the video → it is sharp, and as long
      as Loops said.

## The jellyfish (Dec 22)

- [ ] In the Pad, ⋯, How it works, along the examples to Follow the music, after
      Recolor → a jellyfish paints itself, with no sound. Tap it → it fills the
      screen and you hear its waltz, its lines starting on the beat. Close it →
      the sound stops.

## A watercolor to watch (Dec 22)

- [ ] In the Pad, ⋯, How it works, along the examples to Watercolor, after
      Brush → a bird paints itself: a wash, then color blooming in it while
      it is wet, the wing, the branch, and the lines last. Tap it → it fills
      the screen and starts over. The same in Flip.

## Watercolor at 16x (Dec 21)

In the Home Screen app. Safari's helper threads are not tested here (no
WebKit on Cal's box).

- [ ] In the Pad, paint for a minute with Watercolor: Wet paper, a few wide
      wet sweeps across the sheet, Let it dry, more on top. Play at 16x →
      the paint stays with the brush, never an empty sheet with the bar
      running on; in the wet parts the bar slows instead. Stop part way,
      Play again → it starts clean from the first stroke (#1440).
- [ ] Open a long painting's link → its paint is there as the post's
      picture fades, never bare paper, and goes on filling in (#1442).
- [ ] In Flip, paint a page on Wet paper for half a minute, turn on Draw on and
      play it → the paint is right behind the brush the whole way, and the
      pages go on at their own pace. The same on its link.
- [ ] Post it at 16x → open its link → look at it until its paint has
      filled in and a few seconds more, then Play → it plays closer to 16x
      than with Play pressed at once, and ends on
      the drawing as posted. On Home, play it, then play another post → the
      painting goes back to rest (#1440).
- [ ] In Flip, paint five or six pages with Watercolor (Wet paper on each,
      a few wide sweeps), post it, open its link and press Play at once →
      the page stays easy to scroll while it gets ready, then the pages
      turn, each with its paint (#1441).
- [ ] If a painting's replay ever stops and never ends, or its paint shows
      ahead of or behind the brush: say which page and which speed, and
      whether a song plays with it.

## Posting right after signing in (Dec 21)

In the Home Screen app, on the phone's own network (not Wi-Fi) if you can:
a slow network is where this went wrong.

- [ ] Sign out, sign in again, and as soon as Home shows, tap Make → Draw,
      draw a line and post it → it posts. Before the fix a post made this
      soon could be refused ("Request could not be verified. Please reload
      the page and try again.") until the Pad was opened again, because
      each drawing's picture on Home handed out a token of its own as it
      loaded (#1447).
- [ ] If a post or a draft save is ever refused right after signing in:
      say how soon after signing in it was, and whether opening the Pad
      again let it through.

## Blooby at the top of its address (Dec 21)

Every page lost the /social in front of it. Nothing else on a screen should
have changed; anything that has is a bug.

- [ ] Open the Blooby you already had on the Home Screen → Home, still signed
      in, full screen, with no browser bar. Tap through to your page, the
      Studio, BloobToob and a post, and back by the arrows → each arrow goes
      where you were.
- [ ] In Safari, sign in at `blooby.app/signin` (while the lock is on, anybody
      not signed in meets only the splash, at every other address), then open
      an address from before, `blooby.app/social/studio` → your Studio, and the
      address says `blooby.app/studio`.
- [ ] Settings → Send me a test nudge, then lock the phone → it arrives as it
      did before, and nothing asked you to turn nudges on again. Tap it →
      Blooby opens on Settings.
- [ ] The same with Blooby open on Home when it arrives, and with the Pad open
      in the middle of a drawing → tapping it never loses the drawing.
- [ ] On Windows, with Blooby open in a tab, tap a nudge → that tab goes there
      and comes to the front (for the first day after the change it may open a
      new tab instead, until the browser has fetched the new worker).
- [ ] Not signed in (a private window), `blooby.app`, `blooby.app/studio` and
      `blooby.app/social/studio` → the splash and "Coming soon.", all three.

## Nothing you are making is lost (Dec 21)

Signed in, in the Home Screen app.

- [ ] Make → Draw, draw a few lines, then swipe the app away without pressing
      Done. Open Blooby → Make → Draw → your lines are there, Undo takes the
      last one out, and Play draws them as you did.
- [ ] The same in a comment's Draw, a draw-back (theirs still faint under your
      pen) and a letter. Each opens on its own, never on another's.
- [ ] Type a comment without posting it, swipe the app away, open the post
      again → the words are in the box when you open it.
- [ ] With the Pad open in the middle of a drawing, tap a nudge → wherever it
      takes you, the drawing is there when you come back to it.
- [ ] Post one → Make → Draw is empty again.
- [ ] In the Pad's own page: draw, Post, Wrapping paper → + and draw a paper →
      swipe the app away before Use this paper. Open the Pad → Post → Wrapping
      paper → + → the paper is there, your drawing faint under it.
- [ ] Choose a wrapping paper, swipe the app away, open the Pad → Post → it is
      still wrapped. The same with words typed in Text's box.
- [ ] THE WORDS FIRST (Dec 22): Make → Draw, draw nothing. Shape → Text, type
      a line, and before Write it swipe the app away. Open Blooby → Make →
      Draw → Shape → Text → your line is in the box. The same in Flip, and in
      the Pad's own page (there it also says "Draft restored", on the paper
      you had picked).

## How fast your profile picture draws (Dec 21)

- [ ] Your page → the pen on your face → Draws in → tap 2, 3 and 5 seconds → the
      face above draws again at each. Pick one, close it, open your page again →
      it draws at that pace, and on the Windows computer too.

## A face that blinks (Dec 31)

- [ ] Your page → tap your face → Let it blink → draw a closed eye right over each open one → each open eye goes as you lift your finger.
      Undo gives it back.
- [ ] Let it blink → your page comes back: your face draws itself, and a moment later it blinks.
- [ ] Put a finger on somebody's face that blinks, and keep it there → its eyes stay shut, no menu of the phone's opens and no words are chosen. Lift → they open.
- [ ] Start a scroll with your finger on the face → the page scrolls, and the face opens its eyes.
- [ ] Your face → It blinks → Stop it blinking → it says so, and your face keeps its eyes open.
- [ ] Your face → Edit this face, add a line, Use this face → it still blinks, over the same eyes.
- [ ] Home, a post, Activity: the small faces are still.
- [ ] On the Windows computer: bring the mouse to a face that blinks → it blinks at you once; press and hold → its eyes stay shut.

## Watercolor brings its paper (Dec 22)

Your phone in dark mode. The tell for the new build: with Watercolor picked, the
pen button at the bottom is in your paint's colour, not violet.

- [ ] The Pad with nothing on it: tap the pen button, Brush, Watercolor → the canvas
      turns to Paper, gently. Pick Pen → it goes back to dark. Pick Watercolor again.
- [ ] Swipe the app away and open the Pad → it opens on Paper at once, never dark
      first, and what you paint shows. The same in Flip.
- [ ] Draw one line with the Pen on the dark canvas, then pick Watercolor → the canvas
      stays dark: a drawing is never moved.

## The tab on the paper, the phone turned, and words that stay (Dec 23)

Your phone, the Home Screen app, signed in. Since Dec 28 the small tab is only
where the Pad draws for something else (a comment, your face, a wrapping
paper); on the Pad and Flip themselves the pill has its place (its own
section, at the end).

- [ ] Draw a comment, light and dark: the word PAD is on a small tab that sits
      on the paper's top edge with no gap and no overlap, and is easy to read.
      (Its size is yours to come back to: "we will come back to it another
      time".) A "Saved" toast that lies on the tab's place has it fade out of
      the way.
- [ ] Turn the phone sideways on the Pad, then back → every word is the size
      it was, and nothing is cut. The same on Flip and on a shared link. If it
      "messes up", a screenshot before you close the app tells us most.
- [ ] Make: type a line and swipe Back at once (before a second has passed).
      Open Make → the line is there, once.
- [ ] Make: type a line, Cancel, tap any post, Back, open Make → the line is
      there once, not twice.
- [ ] Airplane mode on. On the Pad, `•••` → Save → "That didn't reach us.
      Check your connection and try again." Airplane mode off, Save again →
      "Saved to your drafts" (or "Draft updated"), and it is in the Studio
      once. The same on Flip.
- [ ] IF IT LOCKS UP (no button answers): before closing the app, note which
      screen it is and take a screenshot. Then close and open it: does that
      always cure it? And once, in Safari, open
      blooby.app/skribl-pad?inputlog, use it until it sticks, tap Copy log
      and paste it to Cal: its first lines say where the phone takes its
      screen to be.

## Pull to refresh (Dec 23)

Open Blooby from its Home Screen icon for these. None of it could be tried
on an iPhone here.

- [ ] On Home, at the top, draw a finger down the page → the page comes down
      under the top bar and a small purple ring draws itself in the gap. The
      top bar and the bottom bar stay where they are.
- [ ] Keep going until the ring stops growing (it ends three quarters of the
      way round, an open ring), and let go → it turns, and the page
      reloads. Does the page come down ONCE (smoothly, with your finger), or
      does it look like two things moving at once? Two at once means the
      iPhone is stretching the page as well: tell Cal.
- [ ] THE HOP (Dec 24, your "A and yes"). Pull down slowly and watch the
      ring: at the moment it finishes drawing it gives one tiny hop, up and
      home. Keep your finger down, ease the page a good way back up, and
      pull down again → it hops again. Is the hop enough to know it caught
      without looking for it? Too little, too much? Tell Cal. The same on
      the Pad's and Flip's top bar.
- [ ] With Reduce Motion on (the iPhone's Settings → Accessibility →
      Motion) → no hop.
- [ ] ON AN ANDROID PHONE, when a friend has one (none here, so it has
      never been felt): the same pull gives one short tick as it catches,
      once the page has been tapped at least once. An iPhone gives none,
      ever: it lets a web app make no tick.
- [ ] Pull a little and let go, or pull and push back up → it glides shut and
      nothing reloads.
- [ ] In Airplane Mode, pull far and let go → it glides shut, nothing
      reloads, and a line says "That didn't reach us. Check your connection
      and try again." You are still on the page you were on.
- [ ] Scroll to the bottom of Home and pull up past the end → does it still
      give a little, as it did? (It should: only the top changed.)
- [ ] Scroll down a little, then pull down → the page scrolls back up, as
      always; no ring until you are at the very top and pull again.
- [ ] Open the ☰, and drag down on its sheet → the sheet goes down; no ring.
- [ ] In the Pad (Make → Draw, or the Studio's Draw): put a finger on the top
      bar, between the buttons or on one, and draw it down → the whole Pad
      comes down as one piece, the ring above it. Far enough and let go: it
      reloads, and your drawing is back ("Draft restored").
- [ ] In the Pad, draw a line straight down the paper, from near its top → it
      is a line. Nothing reloads.
- [ ] The same two in Flip.
- [ ] After a pull that was let go short on the Pad's top bar: is the button
      that was under your finger left alone (nothing opened)?
- [ ] With airplane mode on, pull Home far and let go → nothing reloads, and
      a note says "That didn't reach us. Check your connection and try
      again."
- [ ] IF IT EVER LOCKS UP AGAIN: try the pull before closing the app. Does it
      bring the page back? That is what it is for.

## Saved means saved in the Studio (Dec 24)

- [ ] The Studio, Draw, one line, Done ("Saved…"), then the ‹ arrow → the
      piece is in the Studio, named by its date ("Drawing · Dec 24 9:05 AM").
- [ ] Open it from the Studio, add a line, Done, back → still ONE piece, with
      both lines.
- [ ] With the Pad open from the Studio: airplane mode on, a line, Done →
      "Kept on this device. Your Studio gets it when you’re back online."
      Airplane mode off, open the Pad again → the piece reaches the Studio
      by itself.
- [ ] The Gallery, for somebody with no art → "No art here yet. Post a
      drawing as art, and it shows up here."

## It is you, asked once more (Dec 24)

In Settings, more than five minutes after signing in (any day after the day
you signed in will do).

- [ ] Add a passkey → your phone asks for Face ID first ("sign in"), and
      then offers to make the new passkey. If the second prompt never
      comes and the line under the button says "No passkey was picked",
      tap Add a passkey once more: does it go straight to the new one?
- [ ] With two passkeys: Remove on one → Face ID first, then "That passkey
      is removed."
- [ ] The same Remove, and put the Face ID prompt away (Cancel) → a line
      under the button, "No passkey was picked. Try again when you’re
      ready.", and the passkey still there.
- [ ] On Invites, Help someone back in → Face ID first, then the link.
- [ ] The same three on Windows (Windows Hello).

## No signal, in the Home Screen app (Dec 24)

Open Blooby from its Home Screen icon, signed in, and look at Home once with
a signal first (that is when the app takes the page it shows with none).

- [ ] Airplane mode on, then tap the Gallery at the foot → Blooby asleep,
      "No signal", "What you made is safe. Try again when you’re back.", and
      a purple Try again. Not the phone's grey page.
- [ ] Airplane mode off, tap Try again → the Gallery.
- [ ] Airplane mode on, swipe the app away and open it from its icon → the
      same page, not a blank or grey one.
- [ ] With a signal, is anything slower or different? It should not be: say
      so if a page hangs, and I turn it off with one setting on Render
      (BLOOBY_NO_SIGNAL=0).
- [ ] The Pad and Flip with airplane mode on still open as before.
- [ ] Airplane mode on, tap the pencil (Make), type a word, tap Draw → the
      sheet slides away again and Make says, under your word, "That didn’t
      reach us. Check your connection and try again."; your word is still
      there. Not
      "Opening the Pad…" for ever. (If it stays on "Opening the Pad…", wait
      six seconds: a Back button should come under those words. Tell me
      which of the two you saw: an iPhone decides that, and I could not try
      one here.)
- [ ] Airplane mode on, halfway down Home, tap a heart → a note rises above
      the bar: "That didn’t reach us. Check your connection and try again."
      The heart is not filled.

## Opening a file, and what comes back (Dec 24)

- [ ] The Pad with a drawing on it: ⋯, Your drafts, Open a file, and pick a
      photo, or any file that is not a drawing → "That file isn't a valid
      draft", and YOUR DRAWING IS STILL THERE. (It was wiped.)
- [ ] The same with a flip saved as a file → "That’s a flip — open it in
      Flip", and the drawing still there.
- [ ] The Pad: three lines, Undo three times, swipe the app away, open it →
      the canvas is empty, and Redo brings the three back.
- [ ] On a computer, the Pad in two tabs, a drawing in each; close both and
      open the Pad → it asks about the one that waits. Open it → that
      drawing comes back, and the other is not lost: the Pad asks about it
      the next time.

## A photo switched off, and what waits from another tab (Dec 24)

- [ ] The Pad: add a photo, draw a line, switch the photo off, swipe the app
      away and open it → the photo's row says Hidden, and its switch brings
      the photo back. (It said "Add a photo", and the photo was gone.)
- [ ] The same, then ⋯, Your drafts, Save as a file, New, Open a file, that
      file → the photo is there, still off.
- [ ] Flip: add a photo, switch it off, post → the post plays without the
      photo. (It played with it.)
- [ ] On a computer, the Pad in two tabs, a drawing with a photo in the first
      and a line in the second; close both, open the Pad, Keep for later →
      "Couldn’t keep it — it stays waiting", and Open it still brings it back
      with its photo. (Without a photo: it goes to Drafts with its name and
      its speed.)
## Three small looks (Dec 24)

- [ ] Signed in: the Studio, Draw → under the papers, "This paper stays with
      your drawing"; above them, "Blooby records as you go — Done keeps it in
      your Studio". Nothing cut, nothing on two lines that was on one.
- [ ] The pencil, Draw (a post's Pad) → the lines as they were: "Everyone
      sees it on this paper", "post it and it replays".
- [ ] Draw back on a drawing made on a phone, Done → in Make, all four quiet
      rows under the drawing are whole. (The fourth was cut through its
      words.)
- [ ] In Make with a drawing, type until the rows go under the foot → the
      sheet's last bit fades into it; scroll, and it comes clear without a
      pop.
- [ ] The Studio, Draw, a line, then the ‹ arrow WITHOUT Done → back in the
      Studio, the piece is there.
- [ ] The Studio, Flip, a line, the ‹ arrow → the flip is in the Studio.
- [ ] On a slow signal, does the arrow feel stuck? It may wait up to two
      seconds for the piece to be kept. Say if it does.

## Your own post, after a friend draws back (Dec 24)

In the Blooby app. You need a drawing of yours made on the phone (a tall
one) that somebody has drawn back on; and one nobody has.

- [ ] Open the one nobody has answered → the whole drawing is on the first
      screen, its foot clear of the "Say something…" bar, and when it has
      drawn itself Watch again is whole on it. (It ran under the bar.)
- [ ] As that page opens, watch the drawing → it is one size from the first
      moment. It never opens big and then shrinks.
- [ ] Open the one somebody drew back on → just over the "Say something…"
      bar, a line with a little tile and "Juno drew back" (your friend's
      name). The whole drawing is above it; nothing lies on the drawing.
- [ ] Scroll down slowly → as "1 draw-back" comes up, the line fades away;
      scroll back up, it fades in again. Never both at once.
- [ ] Tap the line → the page glides down to the draw-backs.
- [ ] A post of yours with three or four lines of words over a tall
      drawing → the drawing is a little smaller than under one line, never
      tiny, and its foot slips a little under the line. It does not jump
      back to full size.
- [ ] Turn the phone sideways → the page is as it always was there. Turn it
      back → the drawing is whole above the line again.
- [ ] In Safari (not the app), the same post: scroll so Safari's own bars
      hide and show → the drawing does not change size as they do.
- [ ] Is the drawing too small this way? Say so: its size is one number
      (how much room the line and the bars are given).

## One drawing open in two tabs (Dec 25)

In Safari, on the Pad or on Flip (the Blooby app has one window, so this is
the browser's).

- [ ] Draw something. Open the Pad again in a second tab → your drawing is
      there too. In the second tab: New, and draw something else. Close both
      tabs, the first one last. Open the Pad → the newest is there, and a line
      says another drawing is waiting. "Open it" → YOUR FIRST DRAWING, every
      line. (It was gone, with nothing said.)
- [ ] The same, but leave the first tab alone in the background for ten
      minutes before you press New in the second → the same answer.
- [ ] Draw something, open it in a second tab, draw a little more there and
      close both → your drawing with the last lines, and NOTHING IS ASKED.
- [ ] Draw something and Post it. In a second tab open the Pad and draw
      something else. Close both, open the Pad → nothing is asked about the
      one you posted.

## A button tells you what it did (Dec 25)

In the Blooby app on your phone.

- [ ] Home → ⋯ on a post of yours with a drawing → "Copy link" → the row
      itself says "Copied" in violet, the menu stays, and two seconds on it
      says "Copy link" again. The same with "Copy drawing link". Paste each
      into a note: two different links, and each opens.
- [ ] A comment's ⋯ → "Copy link" → the same.
- [ ] Your Studio → tap a piece you released → "Copy link" → the button says
      "Copied", and nothing beside it moves. Its ⋯ → "Hide from your Gallery" → it says
      so over the player, with Undo.
- [ ] In the Pad, post a drawing. On the "Posted!" sheet, "Copy link" → the
      button itself says "Copied" for two seconds. The same from Flip.
- [ ] Airplane mode on, ⋯ on your post, "Nobody" under Who can draw back → the
      pill goes back, and the reason is at the foot of the menu, in view,
      without scrolling.

## A photo that is the drawing's own (Dec 25)

On the Pad, in Safari (two tabs) or the Blooby app (one).

- [ ] Draw on a photo, close Blooby, open the Pad again → your drawing is
      there over the same photo, and nothing asks for it again.
- [ ] With a photo under your drawing, tap the photo's button and pick
      something that is not a picture (a PDF, a song) → the Pad says to
      choose an image, and YOUR PHOTO IS STILL THERE. Close Blooby and open
      the Pad again → still there. (It came back with no photo.)
- [ ] Two Safari tabs on the Pad. Draw on one photo in the first, on another
      photo in the second. Close both, open the Pad → the newest is there
      over its own photo, and a line asks about the other. "Open it" → the
      other drawing, over ITS OWN photo. (It came back over the wrong one,
      or with none.)
- [ ] The same, and "Keep for later" → it goes to Drafts; open it from
      there → its photo is with it.
- [ ] With a photo under your drawing, tap the photo's button and pick
      another photo; while it is still coming, swipe Blooby away. Open the
      Pad → one photo or the other, whole. Never "Media missing".
- [ ] Draw, Post, Wrapping paper → + and draw a paper → Use this paper. Move
      See-through a few times. Swipe Blooby away, open the Pad → Post → it is
      still wrapped in YOUR paper, as see-through as you left it.
- [ ] Leave the Pad open in one Safari tab with a photo under your drawing.
      In a second tab open the Pad and take the photo off there (the bin,
      twice). Go back to the first tab: the photo is still there. Draw a
      line, close both tabs, open the Pad → the first tab's drawing is over
      its photo. (It came back with "Media missing".)
- [ ] In the Studio, a piece with a photo under it: open it, touch nothing,
      tap the back arrow at once → the piece in the Studio still shows its
      photo. The same with a flip that has one.
- [ ] Airplane mode on, with the Pad already open: draw, Done ("Kept on this
      device. Your Studio gets it when you're back online."), then New and
      draw another, Done. Airplane mode off → both are in the Studio, one each.
- [ ] A drawing with a whole song: Done, then New at once, draw another, Done
      → both are in the Studio.

## Blooby's letters, and an outline on your words (Dec 26)

- [ ] Pad → Shape → Text → type "hello Blooby" → Style → Blooby: the words are
      in his letters on the drawing, and each o is a different him.
- [ ] Tap Outline → a color: his ink changes as you tap. The rainbow dot: the
      iPhone's own color sheet opens, the words follow your finger in it, and
      closing it leaves the drawer as it was.
- [ ] Size well up, a tile open: the words stand under the top bar, never
      behind it. Drag them from there: they stay under your finger while the
      drawer steps aside and the drawing comes back.
- [ ] Style → Print → Thickness → a color under Outline color: a second slider
      unfolds and nothing jumps. None: it folds away and the page glides.
- [ ] Write it: each word goes down in the outline's color and then in yours;
      played back, the same.
- [ ] Light mode, the pen's colors: tap black → it has a ring round it.
- [ ] All of it in Flip.

## How it works once you can draw, and Home as it opens (Dec 26)

- [ ] The one-glance tell for the new build: open the Pad with airplane mode
      on, having opened it once before with a signal and drawn for a moment →
      `•••` → How it works is there whole, its words and its little book (the
      examples' own drawings need the signal, and say so).
- [ ] With a signal: open the Pad and draw at once. The first line is there
      under your finger; then `•••` → How it works rises with its words in it,
      no blank sheet and no jump. The same in Flip.
- [ ] Hold a button for a moment → its card, and More on it opens its page.
- [ ] Signed out, on the site's How it works → "How the Pad works" → the Pad
      opens with How it works rising by itself, with no wait.

## Blooby on the Home Screen

Open Blooby from its Home Screen icon for these.

- [ ] As it opens, watch Blooby jump and land: his feet come down in the middle of
      the pool of light, his shadow round them (they stopped a little above it
      until Dec 22). To see it again: `blooby.app/?splash=again` in Safari.
- [ ] On Home, tap Make, tap the words, type a line, press Post → the
      keyboard goes down as Post is pressed; on the post's page the bottom
      bar is at the screen's foot. Go Home and scroll down and back up →
      the bar never leaves the foot of the screen.
- [ ] On a post, tap the talk cloud, type a comment and post it, go back to
      Home and scroll → the same.
- [ ] If the bar ever rides the page (an iPhone's own fault after its
      keyboard: `DECISIONS.md`, "The moving bottom bar"): take one picture
      scrolled down and one scrolled back up, and say what was done just
      before. Then, before closing the app, open a drawing to edit (or
      Make → Draw), `•••` → **Report a problem**, a word about it, Send:
      its Viewport line says what the phone takes its screen for. Swiping the app away and opening it again puts the
      bar right.

## The Pad's files, while the splash plays (Dec 26)

What only the phone can say: this box and GitHub have the iPhone's engine,
not an iPhone (`DECISIONS.md`, "The Pad's files come while the splash plays").

- [ ] The day something new has gone live: swipe the app away, open it, let
      the splash play to its end, tap Make → Draw at once → the Pad is there
      about as quickly as it is any other time, not after a long "Opening
      the Pad…". The splash moves as it always has.
- [ ] Then airplane mode, and open the Studio → Draw → the Pad still opens.

## The Bloob in the Pad (Dec 27; what Apple's simulator could not say)

In the Blooby app: Make, Draw. The pill is at the top left, Pad and Bloob.

- [ ] Tap **Bloob**: the card slides over to it and your words come over the
      drawing, which stays under them, pale. Tap **Pad**: it is there as you
      left it. Tap Pad and draw at once: your first line is whole.
- [ ] Tap the paper: the tools come up WITH the keyboard and sit on the keys,
      in one movement, nothing jumping. The bar and the pill stay.
- [ ] Type at your own speed: no letter comes late, and the caret is always
      right after the last one.
- [ ] Hold a finger on a word and slide it: the magnifier shows your letters,
      and the caret goes where the finger does.
- [ ] Two taps on a word: it is chosen, with its two handles; Copy, then hold
      somewhere else and Paste.
- [ ] The microphone on the keyboard: say a sentence. The words come in as
      ink, and the caret after them.
- [ ] A song's worth of lines: the paper goes on past its foot, and the line
      you are on stays in view.
- [ ] **Aa** while you type: the keyboard goes and the styles come up in its
      place, in one movement. Size and the drop: the tools stay where they are.
- [ ] The ✓ over the keys: everything comes back to where it was.
- [ ] Write a line, swipe the app away, open it, Make, Draw: your words are
      there, and that is the side that comes up.
- [ ] Back to the Studio, open the piece again: your words are behind it. One
      with only words, nothing drawn, opens on them.
- [ ] Finish a drawing with **Done** and tap **Bloob** at once, while "Saved."
      is still up: the message is clear of the pill, and Bloob turns the paper.
- [ ] While you type, tap **Pad** once: the keyboard goes and your drawing is
      there.

## The Bloob in Flip (Dec 27; what Apple's simulator could not say)

In the Blooby app: Make, Flip. The pill says Flip and Bloob.

- [ ] Tap **Bloob**: the words come as the Pad's do, over the page you are on,
      and your pages under it fade away. Tap **Flip**: the page you were on is
      there, in the same place, its pages under it.
- [ ] Hold a finger on a page to move it, or press Play, then tap **Bloob**: it
      stops, and nothing about your pages has changed when you come back.
- [ ] Tap the paper and write: the keyboard, the ✓ and the tools as in the Pad.
- [ ] Write a line, swipe the app away, open it, Make, Flip: your words are
      there, and that is the side that comes up.
- [ ] Post the flip: the sheet says your words stay with you. They are still
      behind it after.

## Posting a Bloob, and reading one (Dec 28; what Apple's simulator could not say)

In the Blooby app, signed in.

- [ ] The pencil, **Draw**: the pill is beside the ✕, Pad and Bloob. Draw,
      Done, tap **Bloob**, write four or five lines at your own speed: the
      line you are on stays in sight the whole time, nothing slides away.
- [ ] **Add** (or Post as art): under the title, "Bloob its words", Goes with
      it or Just for me. Touch your name on the little picture: your words, as
      they will be read. Tap **Just for me**, then Post as art.
- [ ] On the post, touch your name: your lines become your words. Tap the paper,
      they write themselves; again, they hold. Touch the name: the drawing goes on
      from where it was, not from its start.
- [ ] From another account, or signed out: that post has no name on it at all.
- [ ] The same with "Goes with it": anybody has the name, in Skribl's hand until
      its maker has signed. On Home a touch of it does the same.
- [ ] Hold a finger on one of the words: that word lights up, by itself, with
      Copy under it. A tap beside it lets go.
- [ ] A song longer than its paper: push it up with a finger; the page stays.
- [ ] Full screen: wait until the controls fade, then touch the name once: it
      turns at that first touch.
- [ ] Send yourself the post's link and open it in Safari: the name is there, and
      Play writes the words. A Flip there: hold it with Pause, Play again, and
      it goes on from the page it was on.
- [ ] The ⋯ on your post, Edit drawing: your words are behind it. Change one,
      save, and the post has the new one.

## Finding a Bloob (Dec 28; the suite has run in the iPhone's engine, not on a phone)

In the Blooby app, signed in, with a post of your own that has words.

- [ ] Search, and type a line of it as you remember it, no commas: under
      "Bloobs" there is a row with your line, the words you typed lit.
- [ ] A word with an apostrophe (don't), typed on the phone's own keyboard,
      and once without it: found both times.
- [ ] Tap the row: the post opens on the drawing, the paper goes over to the
      words by itself, and the light is on the letters, not beside them.
- [ ] Turn back to the drawing: it plays, from its start.
- [ ] Words that are "Just for me": you find them, with "Just for you" and a
      lock. From another account, the same search finds nothing.

## The pill, in the Pad and Flip (Dec 28; Apple's simulator has it right, a finger has not tried it)

In the Blooby app: Make, Draw. THE TELL for the new build: at the top left, where
"blooby." was, a violet slider in a groove, **Pad** and **Bloob**, and nothing
standing on the paper. (A cream one is the build before.)

- [ ] Push the slider with your thumb, slowly: your words come over the drawing as
      far as you push, and go back as you push back. Let go early: nothing has
      happened. Let go past the middle, or flick it: it goes.
- [ ] Tap the word it is on: it moves a little, the way it goes, and comes back.
- [ ] Push it while you write: the keyboard stays until the slider has gone over.
- [ ] Pull the page down to reload, starting on the pill: it reloads, and the
      slider has not moved.
- [ ] Draw a line: the pill gives its place to the timer and Done, fading, and
      is there again once you tap Done.
- [ ] `•••` → **Tune**: the menu goes and Tune drops from the bar, as it did.
      **Done** puts it away. The same in Flip.
- [ ] Dark, then light: the slider lies in the very middle of its slot, the same
      gap above it as below, and level; the slot's edge shows all the way round;
      and both words are easy to read.
- [ ] Flip, a new one: the paper is square, as it was, and stands clear of the
      bar. (On a phone with more room than yours a new flip may open tall now:
      the shape that shows largest is picked, and the paper has more room.)

## The side tabs, on your computer (Dec 28; no Windows here, and nobody's own hand has been on them)

In a wide window, Make, Draw. THE TELL for the new build: **Pen**, **Text**,
**Photo** and **Music** down the right side, and no picture-and-music button in
the row under the drawing.

- [ ] Press each: its drawer comes out beside the drawing, joined to the tabs
      with nothing between them. Press the same one again: it goes.
- [ ] Throw the mouse at the right edge of the window beside a tab, and press:
      that is the tab too.
- [ ] Draw with a drawer out: it stays, and the tabs fade while the pen is down.
- [ ] The words on them are as big and as dark as Pen, Eraser and Shape at the
      bottom, and none is cut off (Windows' own letters are not in this box).
- [ ] `•••` → **Tune**, then a tab: the tabs have not moved, and the drawer
      stands beside Tune.
- [ ] Turn to **Bloob**: Style, Size and Ink are there. Turn back: the four are.
- [ ] Make the window narrow: the tabs go and the button is in the row again.
      Make it wide: they are back.
- [ ] Flip, the same, with its pages under the drawing.

## Settings as a list, and the Post sheet's five buttons (Dec 29)

- [ ] **The list.** Your page → the gear → Settings is one short list; each row
      says what it is set to. Tap Watching → it opens on a page of its own; its
      arrow comes back to the list, and the list's arrow to your page.
- [ ] **After a change.** Settings → Passkeys → Rename one → Save name → it says
      "Renamed." The arrow, once → the list; the arrow again → your page. Never
      back into Passkeys.
- [ ] **Notifications' row.** With them on, it names what you are told ("Replies,
      mentions and letters"). Send me a test nudge, lock the phone, tap the nudge
      → Notifications opens; its arrow is the list.
- [ ] **The five buttons.** The Pad, a drawing with words → Post → Words, Appear,
      Wrap, Speed, Plays under the drawing. Tap each → the row under them changes,
      nothing over them moves, and its last line stands clear of the Post button.
- [ ] **Appear's mark.** Appear → Evening → the button wears a moon; Tide → a wave;
      Ink → a line of the pen, one fading into the next. "Words appear when your
      name is touched" is one line over the pictures.
- [ ] **By voice.** VoiceOver on: swipe through the five → each says its name, what
      is picked, "tab", and which is selected.
- [ ] **A Change.** Draw back on somebody's drawing → Done → "Viewers start at ·
      Change" → the sheet opens with Speed lit.

## Describe a drawing (Dec 30; Apple's simulator has the place and its keyboard right, a finger and a voice have not tried it)

- [ ] **On the Post sheet.** The Pad, a drawing → Post → **Words** says "None yet",
      with a line under it: "As you'd tell a friend on the phone". Tap it → the
      whole drawing, the box under it with the caret in it, and Done, all of it
      over the keys and the phone's own bar. Write → Done → the button says
      "Described".
- [ ] **On one that is posted.** Your own post → ⋯ → **Describe it**, right under Edit
      post → the same place. Done → "Saved. It's read aloud to somebody who can't
      see it."
- [ ] **By voice.** VoiceOver on (Settings → Accessibility, or three presses of the
      side button if it is set) → touch the drawing on its page → your words, then
      "Play" and whose it is. One you have not described says its colours and how
      long it took.
- [ ] **Watercolor.** One painted in Watercolor alone, posted, not described → by
      voice it says the paints' colours.
- [ ] **Put away in the middle.** ⋯ → Describe it, half a sentence, and the app
      swiped away. Open it there again → the half is in the box, and the line says
      "Where you left off. It's not saved yet."
- [ ] **Dictation.** The keyboard's microphone in the box: the words come in, and
      Done keeps them.
- [ ] **Who can draw back**, in your own ⋯: press a choice at the foot of the screen →
      the line under it comes up into sight.

## How it works shows Blooby (Dec 30)

- [ ] The Pad's ⋯, "How the Pad works": the Post card says "Put it on Blooby", and its clip ends on a post's own page, the drawing drawing itself.
- [ ] How Blooby works, "The Pad": the same page, over a post; its answer to "post" says to tap Add, and the button at the top says Add.
- [ ] Any clip, as it plays: the menu it opens is the one you have (Studio, "Everyone's art on Blooby").

## Blooby leaps as a drawing goes up (Dec 30)

- [ ] Somebody's very first drawing, first flip, first draw-back, or the first thing they post after a month away (since Dec 31; every other post goes up without him): Blooby leaps out from behind the top of it, his arms up, and it draws itself as he drops back. Reload: he isn't there.
- [ ] Any other post of yours: it goes up and draws itself at once, no Blooby.
- [ ] The same in the dark: a soft light comes up first, behind where he'll be, and you can see all of him in it, his shoes too.
- [ ] In the Home Screen app: he isn't cut off at the top of the screen.

## Blooby at the end of Home (Dec 30)

- [ ] Home, on Following, down to the end of the people you follow: he's standing on his purple line, and he waves. Come back to it later the same day: a small tick instead (since Dec 31 he's there once a week at most).
- [ ] The same in the dark: a round soft light behind him, and you can see all of his outline, the top of his head and his shoes too.
- [ ] Scroll past him and back: nothing jumps.

## Blooby in an empty place (Dec 30)

- [ ] Somebody new (or you, on a second account): Activity with nothing in it → he looks over "Make a drawing", comes up with his hands on it, and taps it, three times; looks aside, blinks once, looks up, sighs, and taps again.
- [ ] Put a finger down near him → he ducks; a moment later he looks over it again. Touch the button through his hand → the button's own page.
- [ ] A new Studio: a purple line is drawn under Draw and Flip, and he looks over that.
- [ ] The same in the dark: a round soft light comes up behind him, and goes as he goes.

## The first time somebody draws back on you (Dec 30)

- [ ] On an account nobody has drawn back on: somebody draws back on a drawing of yours → Activity has a card at its top; Blooby comes up holding theirs, and his eyes smile twice, then for longer.
- [ ] Touch it anywhere → their draw-back's own page. Back to Activity → it's a row like the others, and he isn't there.
- [ ] The same in the dark: you can see all of his outline and both his hands, and "Your first one" is easy to read.

## Out of the Studio (Dec 30)

- [ ] Studio → a piece in progress → Release → Post as art: its page comes up with a lilac cloth over the drawing; Blooby looks over it, and pulls it off; a moment later it draws itself. Reload: no cloth.
- [ ] Again with another, and touch the cloth before he pulls → it's off at once.
- [ ] The same in the dark: a soft light behind him, and none of the drawing seen before he pulls.
- [ ] Draw something and post it from the Pad, not from the Studio → no cloth.

## A paper with nothing on it (Dec 30)

- [ ] Open the Pad → "Draw anything" in the middle; a second or so later it goes to mist, turning violet, and the paper has nothing on it. The same in Flip with "Draw page 1", and in the dark.
- [ ] Open it again and draw right over the words, at once → your line is whole, from where you put your finger down, and the words are gone.
- [ ] Press the little fan of papers → Dark, Paper, White and Color come up over the bar. Pick one → the page turns to it. Pick again and start drawing while it turns → your line is there.
- [ ] As you draw → Undo and Redo are where the fan was. Undo back to nothing → an empty paper, no words; the papers are in Undo's place and Redo beside them, and Redo brings your line back.
- [ ] A new paper has no Post button; draw and press Done → Post is there, violet.
- [ ] Phone settings → Reduce Motion on: the words are there, then they aren't, and the paper changes without turning.

## The wind (Dec 30)

- [ ] A drawing with words, on the Post sheet: Appear → slide the row along → The wind. Its small picture blows once as you press it.
- [ ] Post it, wait for your name, and touch it: the drawing leans with the wind, lets go, streams across, and settles as the words. Touch it again: it all goes back the other way.
- [ ] The same with a photo behind it: the photo comes off in strands of its own colours.
- [ ] In full screen: it blows across the whole glass, and there is no line where the paper's edge was.
- [ ] On the Windows machine: the row has a round arrow at whichever end there is more of it, and the wheel moves it along.

## The Flower (Dec 31)

- [ ] Pen → press the rainbow → it opens into a flower where the drawer's things were, More and Done beside it, nothing cut off at the foot.
- [ ] Touch a petal → the pen in the bar turns that color, with a drop of it over your finger. Slide → it goes through everything between.
- [ ] Slide the stroke beside it down, then up → the whole flower goes darker, then lighter, and your ink goes to black and to white.
- [ ] More → your phone's own colors open. Pick one → the flower's middle is that color.
- [ ] Draw while it is open → it steps back as you draw and is there after. Done → the drawer is as it was, and Recent has the one color.
- [ ] Background → its rainbow → the paper changes as you slide. The Bloob side → the ink drop → the rainbow: the words do.
- [ ] A new drawing: the fan of papers in the bar → Color → the little tray grows into the flower, and the whole paper turns as you slide. Done → the tray is gone and the paper stays. Draw a line on it.
- [ ] The same, and Done with nothing picked → the papers are there as they were.
- [ ] The same with the phone on its side → a smaller flower, and the paper seen beside it.
- [ ] On the Windows machine: the same with a mouse; a petal swells a little under it.

## A photo's Blur on an iPhone (Dec 31)

- [ ] Picture and music → a photo, and slide Blur up → the photo softens as you slide, on the paper, with no dark edge round it. (Until now it did nothing on an iPhone.)
- [ ] The same in Flip.
- [ ] Post it: soft on its card, soft as it plays, and as soft as you left it.
- [ ] Draw back on somebody's drawing that has a soft photo → theirs is soft under your pen.

## An undo you can feel (Dec 31)

- [ ] Draw a few lines and press Undo → the last one runs back along itself to where your finger first touched, and the arrow turns a little. Redo → it's drawn again.
- [ ] Press Undo five times, quickly → five lines go, and nothing waits.
- [ ] Keep your finger on Undo → line after line goes, a little quicker as it goes on; lift, and it stops. The same on Redo.
- [ ] Undo, and start a new line at once → your line is whole, from where you put your finger down.
- [ ] Over a photo, on a grained paper, and with Watercolor: only the line goes. Nothing near it moves, even by a hair.
- [ ] The same in Flip, and with the Mirror on: one press takes both halves.
- [ ] Keep a finger on Redo while it is grey → its little card opens.
- [ ] Phone settings → Reduce Motion on: the line is there, then it isn't; holding still goes on.

## The pen (Dec 31)

- [ ] A drawing with words, on the Post sheet: Appear → slide the row to its end → Pen. It writes them on the picture as you press it.
- [ ] Post it, wait for your name, and touch it: the drawing steps back, and a small pen writes the words where they are. Touch it again: they go, all at once, and the drawing is there.
- [ ] Touch the name while it is still writing: what it had written goes, and the drawing is there. Nothing writes itself backwards.
- [ ] Watch a drawing to its end: the pen is seen for a second where the words would begin, and is gone.
- [ ] In full screen, in BloobToob, and on the page a link opens.
- [ ] While any words are still coming (Evening is the slowest), tap the drawing itself: nothing starts under them. On an iPhone the sound would have told you.

## The pen is there as soon as the paper is (Dec 31)

- [ ] Right after an update, open the Pad and start drawing the moment you see the paper, before the pen shows in its button → your line is under your finger, whole, and still there when everything else has come. Done, then Play → it draws itself as you drew it.
- [ ] The same in Flip, and from Make's Draw.
- [ ] On a weak signal: keep drawing while the top of the page is still empty → all of it is kept, and the clock has counted from your first line.
- [ ] Put the app away before the pen has come, and open the Pad again → what you drew is on the paper.
- [ ] Two fingers on the paper just as it opens → no dot and no line is left behind.
- [ ] Draw back on somebody, on a weak signal → the paper is their shape from the start, and nothing jumps as their drawing comes.
- [ ] The pen is in its button from the first moment, and nothing in the bar changes as the rest comes. In Flip, the third one is the little arrow from the start.
- [ ] Right after an update, press the papers, the ⋯ or Photo and music the moment you see them → the button stays pressed, and what it opens is up as soon as it can be. Press one and then draw → your line, and nothing opens over it.

## A Bloob's own door (Dec 31)

- [ ] Make: three doors in a row, each its mark over its name: Draw, Flip, Bloob. A Bloob's mark writes its three lines as the sheet rises.
- [ ] Press Bloob → the paper comes up with the pill at Bloob, saying "Write anything". A moment later the words go to mist and a small caret stays at the left, where the writing begins. No keyboard until you touch the paper.
- [ ] Touch the paper and type → the caret is where the small one stood, and nothing jumps as the keyboard rises.
- [ ] Right after an update, press Bloob and type the moment you can → every letter is there, in ink, and still there after × and Bloob again.
- [ ] Write something, ×, then press Draw → your words are still up (there is no drawing yet). Turn to Pad, draw a line, ×, Draw → the drawing. ×, Bloob → the words.
- [ ] Make → Yours → a saved drawing, right after the Bloob's door → it opens on its drawing.
- [ ] New, on the words' side → "Write anything" again.
- [ ] The Studio has the same three.
- [ ] The paper is as tall as a few lines. Write a fifth line, and a sixth → its lower edge comes down for each, and nothing else moves. All of it is over the keyboard until it is longer than that.
- [ ] Put a finger on the grip at its lower edge and pull → the keyboard goes, the edge is under your finger, and it rests at 4:3, 1:1 and 9:16 with the name over your finger. Let go → the words are in its middle, or a little over it where that leaves the paper a foot.
- [ ] Undo → the height it was. Push the edge up → it stops at your words.
- [ ] Keep writing with the keys up, eight lines or ten → the line you're on is always over the tools, and the paper goes on under them.
- [ ] Size → Letters, and under it Paper: As you write, 16:9, 4:3, 1:1, 9:16. Each of them, and back.
- [ ] ×, and Bloob again → the same height.
- [ ] Turn to Pad and draw a line, and back → the same paper, and no grip any more.

## A Bloob posted (Jan 1)

- [ ] Write three lines and press Add → the sheet is short: the words in their picture, Title, Post as art. Nothing about speed, or who can read it.
- [ ] Post it → its page writes it out. Home: it's there already written, with "writes itself" under it and not on a word. Tap it → it writes itself from the first letter.
- [ ] Write again, turn to Pad and draw under it, Add → the picture has the words, the drawing faint behind them, your name in the corner, and a round button beside it: In front, Bloob.
- [ ] Press the round button → the paper turns over, like a card in your hand, and the drawing is in front. Nothing is seen back to front on the way. Press it again.
- [ ] Appear, with the words in front → "Your drawing appears". Pick Evening → the picture is a night sky.
- [ ] Post that → Home has the words under a night sky. Tap your name → it gets light, and the drawing is there. Tap your name again → back. In dark, the night runs to the paper's own edge: no white line round it.
- [ ] Draw first this time, then write on the other side → the drawing is in front, as before. Put the Bloob in front with the round button.
- [ ] "Just for me" → the round button goes, and the drawing is in front.
- [ ] A long one, twenty lines → on Home it fades out at its foot. Tap it → it goes up the paper as it is written, all of it.
- [ ] Your own ⋯, Edit post, on each → it opens on the words. Change a line, Save.
- [ ] Repost, Post again, on each → Make says Edit Bloob, and the little one writes itself.
- [ ] The Gallery → each one you posted as art hangs among the drawings, with its title and your name. The Evening one is night to its very edge. Tap one → it opens and writes itself.
- [ ] The Gallery, on a tall plain drawing posted before today: play it, go back and reload → its own paper at its sides, no haze.
- [ ] The Studio: write one and close the app → it's there as its words, called Bloob, and its button says Keep writing. Release it from there.
- [ ] Send yourself the link of one → the picture in the message is the words, and the page has them written. Play writes them out.
- [ ] Flip: write on its Bloob with no page drawn → Post is there.
- [ ] Signed out, Make a drawing → Bloob. Write, Add to a post, Post → "Post your Bloob?". Sign in → it's there.

## Drawing back on a Bloob (Jan 1)

- [ ] Home, a Bloob that's only words: there is a pen under it now. Press it → the Pad opens with the words faint, where the card had them, and the top says whose they are.
- [ ] Draw a line right over a letter, Undo → the letter is as it was. Draw again, Done → the little one writes the words out, about as fast as you read them, and then your line.
- [ ] Post → its page plays the same, and its button has both names. Home: it rests with the words dark and your line.
- [ ] One with words and a drawing: press the pen with the drawing up → the drawing is under it. ×. Touch the name, then the pen → the words are. Each keeps what you began on it.
- [ ] A long one → you see the start of it, fading at the foot; the line at the top folds away by itself after a moment, and its round button is at the bottom left, not on a word.
- [ ] One in the evening → day paper, the words on it, and any ink shows.
- [ ] The Gallery: under a Bloob, your name and "3 lines". Under a drawing, how long it took, as before.
- [ ] Have somebody draw back on yours → Activity says "drew back on your Bloob", and so does the nudge on your phone.

## When a Bloob finishes (Jan 1)

- [ ] Home, a short one: Play it to its end → Watch again and Draw back come up under its words, not on them. Watch again: they go, and it writes itself out.
- [ ] A long one: its last line ends above the two. Push it back up with a finger: they go, and no word has a button on it. Down again: they're back.
- [ ] One with a name on it: Draw back at the left, the name where it was; the name still turns it over.
- [ ] Its own page: Watch again on it, and Draw back in the bar lights up.

## The screen stays on while a drawing plays (Jan 1)

Something longer than your Auto-Lock (Settings → Display & Brightness), which is 30 seconds at the least. A slow speed makes a short drawing long.

- [ ] Home: Play a long one, put the phone down and don't touch it → it stays bright to the end. Then, left alone, it goes dark as it always did.
- [ ] Pause one halfway and leave it → it goes dark as it always did.
- [ ] A post's own page, where it plays by itself: touch the page once (anywhere), then leave it → bright to the end. (Untouched, an iPhone doesn't let us.)
- [ ] BloobToob, the same: once you've tapped there, each one you go to.
- [ ] The Pad and Flip: Play, hands off → bright. Draw, then leave it → dark, as ever.
- [ ] One on a loop, left on a table → bright for ten minutes, then dark.

## A draw-back rests sharp (Dec 31)

- [ ] Home: a draw-back at rest is as crisp as it is after you play it.
- [ ] One of yours from before, the first time you come to it: soft for a second or two, then crisp. Come back: crisp from the start.
- [ ] Draw back on somebody, Done, Post → crisp on Home at once.

## A post's line, quiet (Jan 2)

- [ ] Home: play a drawing → one thin line in its own ink, a small row under it, and nothing on the drawing.
- [ ] Push the feed along with your thumb, and let it set down on a line → the feed goes, and the drawing doesn't move.
- [ ] Put a finger on the line and pull sideways → it opens into the movement of the hand that drew it, and the time is over your finger.
- [ ] At the end → the line goes, "Drawn in 24 sec" stays, and nothing under it jumps as you go for the heart.
- [ ] Change light to dark and back with a line on the screen → it is in an ink that reads, both ways.
- [ ] The first drawing you play after an update, on a weak signal → the line comes a moment late, or the old one is there; either way the drawing plays at once.
