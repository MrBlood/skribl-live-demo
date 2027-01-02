/* THE IN-POST PLAYER. What a Skribl looks like inside somebody else's feed.
 *
 * WHY IT IS NOT THE PLAYER AT /s/<id>
 * -----------------------------------
 * That one is a PAGE: app.js plus eight shared modules, a full app shell, a
 * transport with scrub and loop and speed. Right for a shared link, where the
 * Skribl is the whole reason the tab is open; wrong for a feed, where twenty
 * posts are on screen and the one that is a Skribl has to behave like an image
 * that happens to move.
 *
 * So this is a SECOND IMPLEMENTATION of playback, and the editor and the
 * player disagreeing is uniquely expensive because nothing an author can see
 * reveals it. Three things keep them together, in descending order of strength:
 *
 *   1. THE RULES COME OUT OF lib/. Per-page holds through lib/holdtiming.js,
 *      the default canvas size through lib/canvassizes.js. Neither is retyped.
 *   2. WHAT IS RETYPED IS RETYPED VERBATIM AND SAYS SO. The gap cap and the
 *      timeline build are app.js's buildPlaybackTimeline(); the two drawing
 *      primitives are its drawDot/drawLine. Each carries a pointer to the
 *      original. They were deliberately NOT extracted: a lib module adds a
 *      fetched file to the player's critical path, which is the wrong price
 *      for thirty shared lines.
 *   3. harness/verify_inline.py ASSERTS THE ANSWERS MATCH. It posts one real
 *      drawing, plays it in the sealed player and here, and compares reported
 *      durations and rendered pixels at matched offsets. What is asserted is
 *      not shared code but that the two cannot disagree about the ANSWER.
 *
 * WHY THE PRODUCT REASONING IS HERE AND NOT IN inlineplayer.css
 * ------------------------------------------------------------
 * jsstrip.py removes these comments from the response; nothing does that for
 * CSS, so every word of that stylesheet is downloaded by every host on every
 * page that embeds a Skribl. The line is AUDIENCE, not length: a host reads
 * the stylesheet before overriding something, so tokens, geometry numbers and
 * defensive declarations stay there. Why the component behaves as it does
 * belongs here.
 *
 * WHAT MOVED HERE FROM THE STYLESHEET'S HEADER (v315), to pay for the title
 * line under the player without raising the embed ratchet: inlineplayer.css is
 * NOT styles.css and NOT player.css, and it is outside harness/tools/
 * cssgraph.py's graph entirely (that tool derives player.css from
 * styles.css). Its two poster literals, 128.0488% and -5.4878%, are 630/492
 * and 27/492 from lib/sharecard.js band(); they are the no-script fallback,
 * because this file reframes the poster onto the drawing itself wherever the
 * page knows the drawing's size, and verify_inline.py asserts both against
 * the real module.
 *
 * WHAT IT PLAYS
 * -------------
 * Pad replay documents, Flip documents (holds through lib/holdtiming.js), the
 * background colour, a photo or base-snapshot underlay, the posted audio loop,
 * and the wet/dry stroke compositor (makeCompositor below, app.js's
 * makeStrokeCompositor in miniature) so a stroke below 100% opacity is
 * composited once rather than stamped.
 *
 * THE PRODUCT RULES
 * -----------------
 * A POST GREW A WAY TO WATCH IT (v322, the owner: "bring Pad's watching
 * experience into the post ... it's critical"; "all yes"). This said, until
 * then, that a post gets two controls and no transport -- "a post that grows a
 * transport stops being a post". The owner decided the opposite, for the
 * reason Pad exists: the drawing is a performance, and watching it is the
 * point. So under the drawing, never on it, sits the Pad's own line --
 * lib/replayline.js, the module the Pad and /s/<id> use, so a post cannot
 * offer other speeds or say them differently:
 *
 *   THE SCRUBBER, in the drawing's shape (a Flip: one segment per page), and
 *   "Drawn in 15 sec · watching at 1×" (a Flip: "12 pages · watching at 1×"),
 *   the speed in it the button that opens the speeds.
 *   ALWAYS THERE, at rest too, so a post is the same height before and after
 *   the first tap and the feed under the thumb never jumps. The numbers and
 *   the shape at rest are the post's `line` (validation._payload_line), read
 *   from the listing, because NOTHING FETCHES UNTIL SOMEBODY ASKS (below).
 *   MUTE AND LOOP MOVED INTO IT, off the drawing, with the time badge and the
 *   progress hairline gone: the line says both. A tap on the drawing still
 *   pauses and carries on, with the play button showing while it is paused.
 *
 * The box takes the drawing's shape there too (the macro's canvas size), so a
 * 4:3 drawing has no bars beside it, and a tall drawing is narrowed to fit a
 * screen (70vh, at most 640px tall) rather than given bars. A surface with its
 * own transport leaves the line out (line=false: the gallery's cards) and
 * keeps the old 16:9 box with its mute and loop on it, as the Library's stage
 * does. A draft in a post box takes its drawing's shape too, kept shorter
 * (`is-preview`, below).
 *
 * THE STYLESHEET'S SIDE OF IT, said here with the rest of the reasoning, so
 * the sheet stays values a host can read before overriding one. The play
 * button is white with a 2px purple edge and no shadow -- the owner's v4,
 * the one that read on paper, on a dark canvas and on purple ink without
 * darkening anything -- in fixed colours, because it sits on the drawing,
 * not on the host's page. The line takes the host's text colour; its quiet
 * words are quiet by OPACITY (and take no taps: an opacity layer sits over
 * the speed's finger area otherwise; the whole words row takes none, so the
 * scrubber's and loop's reach is theirs where it meets the row, and only the
 * speed and its chips opt back in), never by a colour mixed from
 * currentColor, because Chrome left such a mix stale when a host switched
 * theme after load (the light page showed the dark page's words, white on
 * white). For the same reason the speed and lit loop take the page's text on
 * an accent tint rather than an accent mixed toward it: the tint carries the
 * colour, and the words read on any page, whichever theme it has switched
 * to. Every control in the line is 44px to a finger by an invisible
 * ::before/::after, and its speeds open upward over the scrubber, closing on
 * a pick. Their pill opens 8px at each rounded end, as the Pad's does
 * (styles.css, THE PILL'S ENDS), so its end speeds sit no nearer its edge
 * than two speeds sit to each other.
 *
 * LOOP IS ON BY DEFAULT, so the lit state is the RESTING state and the button
 * dims when switched OFF -- the opposite of mute, whose resting state is muted.
 * Each reads as "what is currently true", not "what this button does".
 *
 * ONE AT A TIME. Starting any Skribl settles every other one on the page. A
 * feed that can play two loops at once is a feed nobody scrolls twice.
 *
 * SOUND OFF BY DEFAULT, AND THE CHOICE IS THE VIEWER'S. Unmuting one post
 * unmutes all of them for the session -- sessionStorage, not localStorage: a
 * preference set in a feed should not follow someone into next week. Repeating
 * is the viewer's too but PER POST: sound is environmental, repeating is a
 * property of the drawing in front of you.
 *
 * WHEN A NON-LOOPING REPLAY ENDS, THE MUSIC ENDS WITH IT. The end of the
 * replay goes through pause(), which stops the audio in the same call, so a
 * finished drawing can never be left with a loop still playing under it.
 *
 * NOTHING FETCHES UNTIL SOMEBODY ASKS. The idle state is /s/<id>/card.png, one
 * cached image; GET /api/skribls/<id> is issued on the first play and never
 * again for that post. Load-bearing, not an optimisation: that endpoint returns
 * the WHOLE payload, base64 audio included, and a feed that prefetched twenty
 * of those would move tens of megabytes to render thumbnails.
 *
 * IT FOLLOWS THE HOST'S THEME, WITH ITS OWN VALUES AS FALLBACKS.
 * inlineplayer.css reads a custom property for every colour and supplies a
 * literal after the comma: `var(--bg-elev, #12151c)`. A host that defines those
 * tokens gets a player that changes with it, live, because custom properties
 * cascade from :root. The token NAMES are the ones a feed already has --
 * --bg-elev, --border, --radius, --accent, --accent-2 -- rather than
 * skribl-prefixed ones, because a prefix would mean mapping their palette onto
 * ours to get any benefit, and then nobody would. The failure this avoids is a
 * dark-only player in a light feed: a black rectangle among white cards reads
 * as broken rather than as styled.
 *
 * THE DRAWING ITSELF DOES NOT FOLLOW THE THEME. Its ground is the one the
 * author drew on and it is painted from the payload -- the artwork is content,
 * not chrome, and recolouring it would be editing somebody's picture.
 *
 * THE IDLE POSTER
 * ---------------
 * A tile shows /s/<id>/poster: the post's own share card, or a blank canvas
 * when it has none -- never the branded card, which cropped to a drawing's band
 * reads as a fragment of an advert. The card is 1200x630 and CONTAINS the
 * drawing, so there are two ways to show one in a 16:9 box and this player does
 * both:
 *
 *   NO SCRIPT, OR NO CANVAS SIZE -- the band crop, which is the stylesheet's
 *   two literals: the card scaled to 128.0488% of box height (630/492) and
 *   pulled up 5.4878% (27/492), putting the wordmark and padding outside the
 *   box. Vertically that is exact, because for any canvas not wider than
 *   2.22:1 -- every preset -- the drawing's height and y are identical in every
 *   card. Horizontally it cannot be: the drawing's width inside the card
 *   depends on its own aspect and nothing here knows it (canvasSize lives
 *   inside payload_json, and GET /api/skribls DEFERS that column deliberately).
 *   But the drawing is CENTRED, so a symmetric side crop removes only ground as
 *   long as the box is at least as wide as the widest canvas a drawing can
 *   have. That is 16:9 (lib/canvassizes.js), so the box is 16:9, and
 *   verify_inline.py asserts the box is never narrower than the widest preset
 *   -- adding a wider canvas size fails there rather than quietly cutting the
 *   edges off every wide drawing in the feed.
 *
 *   WITH THE DRAWING'S SIZE -- fitPoster(), below, which frames the card's
 *   drawingRect() exactly where the canvas will land and clips the rest away.
 *   The remaining ground was still the CARD's ground, with its plate border
 *   around the picture: a frame inside a frame on every tile. Idle and playing
 *   are one composition now.
 *
 * The crop is LITERALS in inlineplayer.css rather than a call into
 * lib/sharecard.js, so that module is not shipped to every feed page;
 * verify_inline.py injects it and compares band() and drawingRect() against
 * these literals, so the arithmetic is still held to the editors'.
 *
 * THE GENERIC FALLBACK CARD IS CROPPED THE SAME WAY, deliberately. A post with
 * no stored thumbnail has /s/<id>/card.png REDIRECT to the static branded
 * og-card, and telling the two apart in the browser costs a request: the
 * redirect is invisible to an <img> (currentSrc reports the URL requested, not
 * the one that answered) and both are 1200x630, so only a fetch that can read
 * response.redirected knows. One extra request per post, in a component whose
 * whole idle contract is "one cached image", to slightly improve a fallback
 * whose content is vertically centred anyway.
 *
 * THE CANVAS GETS ONE DEFINITE AXIS, NEVER TWO. Give it a CSS width AND height
 * and the box's max-width/max-height clamp each axis on its own, stretching
 * every drawing that is not 16:9 -- 216% on a 9:16 one. See adopt().
 *
 * THREE CLASSES A HOST PAGE MAY ADD
 * ---------------------------------
 * The page adds the class; the component owns what it means.
 *
 * `is-bare` -- THE HOST SUPPLIES THE TRANSPORT. The component's own cluster
 * (mute, repeat) and its duration chip are hidden, because the page has drawn
 * its own; two transports over one drawing is a defect, not a choice. The
 * gallery's card footer and both full-screen bars are lib/fullbar.js driving
 * this player's handle, so this is what they add.
 *
 * IT DOES NOT HIDE THE VEIL. The veil is the dark wash and the play triangle
 * over a drawing that has not started: it is not a control, it is the sentence
 * "this moves". A host taking the BUTTONS over has not taken over saying that,
 * and hiding it turns the gallery into two dozen black rectangles under two
 * dozen neat footers.
 *
 * `is-immersive` -- THIS IS THE WHOLE SCREEN NOW. The box loses its border and
 * radius and fills whatever contains it, the canvas is letterboxed inside with
 * object-fit, the share card goes (a crop that is right at tile size just cuts
 * the picture off at screen size) and the veil goes with it: at that size the
 * bar is unmissable and a wash over the whole picture is only dimmer art.
 *
 * `is-plain` -- THE PERSON LOOKING AT IT DREW IT. A draft in its author's
 * composer: the wash and the big Play go, because they hid which drawing was
 * attached, and the duration chip takes a play mark so "this moves" is still
 * said. skribl_inline_draft(plain=true) adds it (owner, mock P1).
 *
 * `is-preview` -- THE DRAWING IN A HOST'S POST BOX, before it is posted (the
 * owner's B, after the skribls.net mock). It was the 16:9 box, so a 4:3
 * drawing sat between bars 41px wide on a phone and a tall one was a strip
 * 100px wide. adopt() gives the box the drawing's shape, from the payload's
 * canvas size, as the post will have, each time a drawing is attached or
 * changed. A post's rule (is-shaped, up to 70vh) would let a tall drawing
 * fill the phone and push the composer's Post off the screen, so a preview
 * stops at min(45vh, 360px) tall (203 x 360 for a 9:16 drawing, where its
 * post is 318 x 565). And it starts at the left edge the words above it and
 * Edit drawing under it start at: centred, a narrow one sat 58px in from its
 * own buttons. skribl_inline_draft() adds it unless shaped=false, which keeps
 * the 16:9 box for a surface laid out around it: the Library's stage, the
 * Post sheet's card, the help cards, the hello.
 */
(function (global) {
  'use strict';

  var doc = global.document;

  /* Every mounted box, so one can settle the others. Module-level and not
   * per-mount: a host may call mount() again after inserting more posts, and
   * the new arrivals must still stop the ones already playing. */
  var players = [], each;      // (`each`: who is told of every player with a line: api.lines)

  /* ONE AudioContext for the whole page. Browsers cap them (Chrome at six per
   * frame) and a feed can mount fifty boxes; one per box would silently stop
   * producing sound partway down the page, which is exactly the kind of failure
   * that looks like "the audio is broken sometimes". Only one Skribl plays at a
   * time, so one context is also all that is ever needed. */
  var audioCtx = null;

  /* NO CLICK WHERE THE SOUND STARTS OR STOPS: Play, Stop and the sound
   * switch glide over 5ms instead of jumping in one sample. Word for word
   * lib/audioloop.js glide, fadeIn and fadeOut (its header says why where a
   * glide begins is worked out, not read, and why 30ms ahead and as far into
   * the clip), which this box does not load; verify_soundfade compares them. */
  var FADE_MS = 5, LEAD = 0.03;
  function at(p, t) {
    var g = p._glide;
    return !g ? p.value : t >= g.t1 ? g.v1 : t <= g.t0 ? g.v0 : g.v0 + (g.v1 - g.v0) * (t - g.t0) / (g.t1 - g.t0);
  }
  function glide(ctx, p, to, t) {
    if (t == null) t = ctx.currentTime + LEAD;
    var g = p._glide, end = t + FADE_MS / 1000, v = at(p, t);
    p.cancelScheduledValues(t);
    // One still under way is cut short at t, where it has got to: its ramp is
    // its end, so cancelling that would leave it flat until t, then a jump.
    if (g && t > g.t0 && t < g.t1) p.linearRampToValueAtTime(v, t); else p.setValueAtTime(v, t);
    p.linearRampToValueAtTime(to, end);
    p._glide = { v0: v, t0: t, v1: to, t1: end };
    return end;
  }
  function fadeIn(ctx, src, out, to) {
    var g = ctx.createGain();
    g.gain.value = 0; g.at = ctx.currentTime + LEAD;
    glide(ctx, g.gain, to == null ? 1 : to, g.at);
    src.connect(g); g.connect(out);
    return g;
  }
  function fadeOut(src, g, by) {
    var end = glide(src.context, g.gain, 0, by && by - FADE_MS / 1000);
    src.onended = function () { src.disconnect(); g.disconnect(); };
    try { src.stop(end); } catch (e) { src.onended(); }
  }

  var SOUND_KEY = 'skribl.inline.sound';

  /* THE VIEWER'S OWN WAY OF WATCHING, said on <html> by the host
   * (docs/INTEGRATION.md, "Your viewer's own way of watching"). */
  function hostWatch(k) {
    var d = global.document && global.document.documentElement;
    return d ? d.getAttribute('data-watch-' + k) : null;
  }
  function viewerStart(choice, isFlip) {
    if (isFlip) return choice;
    var w = hostWatch('start');
    return w === 'fit' ? 'fit' : w === 'drawn' ? 1 : choice;
  }

  function soundOn() {
    var kept = null;
    try { kept = global.sessionStorage.getItem(SOUND_KEY); }
    catch (e) {}                       // private mode, or a host that blocks it
    /* The tab's mute or unmute is the latest word; before one, the host's. */
    return kept === '1' || (kept !== '0' && hostWatch('sound') === 'on');
  }


  function setSoundOn(on) {
    try { global.sessionStorage.setItem(SOUND_KEY, on ? '1' : '0'); } catch (e) {}
    /* THE UNMUTE TAP IS THE GESTURE. On iOS the ringer switch silences Web
     * Audio but not an <audio> element, so a posted Skribl's music is inaudible
     * in a feed on a phone set to silent -- this player is Web Audio (see the
     * AudioContext below). Holding a silent <audio> session makes it audible.
     * Claimed only here, on an explicit unmute, never on load: see
     * lib/audiosession.js for why that distinction is the whole justification
     * for overriding the switch at all.
     *
     * THE FEED'S CONTRACT IS DELIBERATELY DIFFERENT FROM THE /s PLAYER'S. That
     * one holds the session only while it is AUDIBLY PLAYING and releases on
     * pause, the last frame and mute. The feed holds it for as long as SOUND IS
     * ENABLED, whether or not anything is playing: sound here is one
     * session-scoped preference shared by every post (SOUND_KEY, above) and
     * posts start and stop as you scroll, so tying the session to "is a post
     * playing" would drop and retake it on every card that scrolls past -- a
     * Control Center entry flickering down a feed -- and would need a
     * cross-player refcount to know when the LAST one stopped. Tying it to the
     * preference gives one claim on unmute and one release on mute, which is
     * the only pair of taps the viewer thinks of as sound on and off.
     *
     * The cost is bounded: with sound on and nothing playing, iOS shows Skribl
     * as playing media. Muting clears it. Tightening that is the refcount, not
     * a change of gesture. */
    if (global.SkriblAudioSession) {
      if (on) global.SkriblAudioSession.claim();
      else global.SkriblAudioSession.release();
    }
    for (var i = 0; i < players.length; i++) players[i].applySound();
  }

  /* SOUND ON FROM THE HOST has no unmute tap to claim with: the first tap
   * on the page does, once. A gesture, never on load. */
  if (global.addEventListener) {
    global.addEventListener('pointerdown', function first() {
      global.removeEventListener('pointerdown', first, true);
      if (global.SkriblAudioSession && hostWatch('sound') === 'on' && soundOn()) global.SkriblAudioSession.claim();
    }, true);
  }

  /* ---- payload reading ---------------------------------------------------
   * normalizeSkribl() in app.js does more than this (it mirrors the current
   * frame's media to the top level for the editor's benefit). A player only
   * needs the two questions below answered, so this reads the payload rather
   * than rewriting it. */

  function framesOf(payload) {
    if (payload && Array.isArray(payload.frames) && payload.frames.length) return payload.frames;
    /* Legacy Skribl: the drawing lives at the top level. Wrapping it in one
     * frame is what app.js does, and it means everything below has exactly one
     * shape to handle. */
    return [{
      strokes: (payload && payload.strokes) || [],
      background: (payload && payload.background) || null,
      photo: (payload && payload.photo) || null,
      baseSnapshot: (payload && payload.baseSnapshot) || null,
      music: (payload && payload.music) || null
    }];
  }

  function isFlip(payload, frames) {
    /* Same test as app.js: an explicit playbackMode wins, otherwise more than
     * one frame means flip. A one-page Flip document replays as a still, which
     * is what it is. */
    if (payload && payload.playbackMode) return payload.playbackMode === 'flip';
    return frames.length > 1;
  }

  function logicalSize(payload) {
    var cs = payload && payload.canvasSize;
    if (cs && cs.cssWidth > 0 && cs.cssHeight > 0) {
      return { w: cs.cssWidth, h: cs.cssHeight };
    }
    /* No canvasSize: a Skribl authored before Pad had a size picker. The full
     * player derives one from the viewport, which a feed box cannot do
     * meaningfully — so take the shared default rather than inventing a second
     * answer. Inline fallback for a page that somehow loads without the lib,
     * matching how every other consumer of lib/ reads it. */
    var CS = global.SkriblCanvasSizes;
    if (CS && CS.DEFAULT) return { w: CS.DEFAULT.w, h: CS.DEFAULT.h };
    return { w: 816, h: 612 };
  }

  /* PAUSE_CAPS and the timeline build are app.js's, verbatim (app.js
   * PAUSE_CAPS / buildPlaybackTimeline). A payload carries the pauseMode it was
   * authored under so it replays the way it was posted rather than the way this
   * browser happens to be set — the same reason loadSkribl() adopts it. */
  var PAUSE_CAPS = { keep: Infinity, trim: 250, tight: 50 };
  /* LET IT DRY KEEPS ITS SECOND (W1, the owner's "All yes", Dec 19; app.js
   * LET_DRY_MS, word for word): the pause after a Let it dry (a watercolour
   * 'done' moment the take goes on after) is kept up to a second whatever the
   * pause setting, so the paper dries in it (lib/watercolor.js track). */
  var LET_DRY_MS = 1000;
  function letDry(q) { return !!(q && q.start && q.pen === 'water' && q.wc && q.wc.do === 'done'); }

  /* THE RECOLOUR MODULE, ONLY FOR A POST THAT NEEDS IT. A line recoloured on
   * the Pad changes colour in the replay when it was changed
   * (lib/recolorplay.js); the macro names the module on this script's tag and
   * it is fetched once, the first time a post with recolours arrives, so a
   * page of posts without any pays nothing for it. Not there, or not
   * loading, the post plays in its finished colours, as it always did. */
  var CUR = doc && doc.currentScript, NAMED = CUR && CUR.dataset || {};
  var RECOLOR_SRC = NAMED.recolorplay;
  /* THE PAPER COMES OFF, ONLY FOR A WRAPPED BOX (Wrap, step 3; DECISIONS.md,
   * "Wrap, mocked", answer 7: "On a card, the tag does what Play does
   * today"). lib/wrapopen.js, named on this script's tag as the recolour
   * module is, is fetched once, the first time a box the macro wrapped
   * (data-skribl-wrap) is attached: it lays the paper's own picture over the
   * drawing and sets me.opening, which unwrap() calls once. Not there (or
   * not yet, at a quick tap), a wrapped box plays as any does: its picture
   * wears the paper, and it goes at Play. */
  var WRAP_SRC = NAMED.wrapopen;
  /* AND ITS TUNE (Wrap, step 4): lib/gifttune.js, named in the box's own
   * wrap (`gift`) by the macro for a paper that plays one, fetched once for
   * the page, the first time such a box is attached. */
  var giftLoad = null;
  /* THE PHOTO'S SOFTENING, ONLY FOR A POST WHOSE PHOTO IS SOFTENED: in the
   * drawing's own pixels with no rim at its edges (lib/photoblur.js, the
   * owner's "Yes on the blur", Dec 10), named on this script's tag as the
   * recolour module is, and fetched once, the first time such a post
   * arrives, so a page of posts without one pays nothing for it. */
  var BLUR_SRC = NAMED.photoblur;
  /* THE PAPER'S GRAIN, ONLY FOR A POST ON A PAPER (lib/grain.js, the papers,
   * A): named on this script's tag and fetched once, the same way. Not
   * there, a post on a paper plays on its plain colour, as it would have. */
  var GRAIN_SRC = NAMED.grain;
  /* WATERCOLOR'S WATER, ONLY FOR A POST THAT HAS SOME (lib/watercolor.js; the
   * owner's "All yes", Dec 16): named on this script's tag, fetched once. */
  var WATER_SRC = NAMED.watercolor;
  // What turns a paper over to its words (lib/twosides.js, and what it reads), fetched only for a box that has the two tabs; and what a maker's name in
  // their place reads besides (lib/signedname.js).
  var TWO_SRC = NAMED.two, NAME_SRC = NAMED.name;
  // What keeps the phone's screen on while one plays (lib/awake.js), here before anybody presses Play (mount).
  var AWAKE_SRC = NAMED.awake;
  function hasWater(st) {
    for (var k = 0; k < (st || []).length; k++) if ((k === 0 || st[k].start) && st[k].pen === 'water') return true;
    return false;
  }
  // A Flip's water is on any of its pages (watercolor, step 2).
  function anyWater(p) {
    var fs = framesOf(p || {});
    for (var k = 0; k < fs.length; k++) if (hasWater((fs[k] || {}).strokes)) return true;
    return false;
  }
  function grainOf(p, f) {
    var g = (f.background && f.background.grain) || ((p || {}).background || {}).grain;
    return typeof g === 'string' ? g : '';
  }
  /* What a post waits for before it is laid out, so its first frame is
   * already the one it plays in: the modules it needs, or nothing to wait
   * for (falsy), and the caller goes on at once. */
  function needs(p) {
    var f = framesOf(p || {})[0] || {},
        w = [!global.SkriblRecolorPlay && RECOLOR_SRC && Array.isArray(f.recolors) && f.recolors.length && need(RECOLOR_SRC),
             !global.SkriblPhotoBlur && BLUR_SRC && (f.photo || {}).blur > 0 && need(BLUR_SRC),
             !global.SkriblGrain && GRAIN_SRC && grainOf(p, f) && need(GRAIN_SRC),
             !global.SkriblWatercolor && WATER_SRC && anyWater(p) && need(WATER_SRC),
             !global.SkriblBloobWatch && TWO_SRC && wordsOf(p) && need(TWO_SRC.split(' ')[1])].filter(Boolean);
    return w.length > 1 ? Promise.all(w) : w[0];
  }
  /* A DRAWING NOT POSTED YET, WITH ITS WORDS IN FRONT (a host's composer:
   * FUTURE.md 6az), is played as it will be met: they write themselves. (A
   * posted one's never come with it: lib/twosides.js asks for them.) */
  function wordsOf(p) { var b = (p || {}).bloob; return b && b.front === 'bloob' && b.as; }
  function asMet(p) {
    var as = wordsOf(p), W = global.SkriblBloobWatch, f = framesOf(p || {})[0] || {};
    return as && W ? W.played(W.lay(W.front(as), .11), as.page, { background: f.background, music: f.music }) : p;
  }
  /* A module this player fetches for some posts alone (the recolours', the
   * paper's, its tune's, a softened photo's): once for the page, and on,
   * loaded or not; one that failed is asked for again the next time a post
   * needs it (the paper's and its tune's were not, until Dec 10). */
  var loads = {};
  function need(src) {
    return loads[src] || (loads[src] = new Promise(function (done) {
      var sc = doc.createElement('script');
      sc.src = src;
      sc.onload = done;
      sc.onerror = function () { loads[src] = null; done(); };
      doc.head.appendChild(sc);
    }));
  }

  function buildTimeline(strokes, pauseMode) {
    if (!strokes || !strokes.length) return [];
    var cap = Object.prototype.hasOwnProperty.call(PAUSE_CAPS, pauseMode)
      ? PAUSE_CAPS[pauseMode] : PAUSE_CAPS.tight;
    var playT = 0;
    var s0 = strokes[0], pen = s0.pen;
    var out = [{ x: s0.x, y: s0.y, color: s0.color, size: s0.size,
                 erase: s0.erase, start: s0.start, pen: pen, playT: 0, i: 0 }];
    for (var i = 1; i < strokes.length; i++) {
      var gap = strokes[i].t - strokes[i - 1].t;
      if (gap > 0) playT += Math.min(gap, letDry(strokes[i - 1]) ? Math.max(cap, LET_DRY_MS) : cap);
      var s = strokes[i];
      if (s.start) pen = s.pen;   // a line's pen, noted on its first point
      out.push({ x: s.x, y: s.y, color: s.color, size: s.size,
                 erase: s.erase, start: s.start, pen: pen, playT: playT, i: i });
    }
    /* Points that arrived in one bundle play one after another, not at once:
     * lib/holdtiming.js untie(), the rule the editors' replays share. */
    if (global.SkriblHold) global.SkriblHold.untie(out);
    return out;
  }

  /* ---- drawing -----------------------------------------------------------
   * app.js drawDot / drawLine, minus the mirror painting (an authoring
   * affordance — the reflections are committed as real points before a payload
   * is ever serialised, so a replay must NOT re-mirror them or it draws each
   * reflection twice). */

  /* THE PENS ON THE PAPERS (B; app.js penOn): a line's pen meets the paper
   * its player's canvas is on (ctx.__paper, set in adopt(): its grain and the
   * drawing's size; a feed has a paper per post). True when the pen painted
   * it (a Pencil), false when the caller paints the line (Ink lays its
   * feather first) or no paper changes it. */
  function penOn(c2, pen, color, size, x1, y1, x2, y2) {
    var pp = pen && c2 && c2.__paper;
    return !!(pp && global.SkriblGrain && global.SkriblGrain.pen(c2, pp.id, pp.w, pp.h, pen, color, size, x1, y1, x2, y2));
  }

  /* A PENCIL'S LINE ON A PAPER is laid once, solid, in a layer of its own,
   * and then meets the paper's tooth (lib/grain.js tooth, pencilRun; app.js
   * penTooth has the reasoning). toothOn: `c2` (drawing units, `dpr` pixels a
   * unit) through the tooth, or a copy of `src` in a scratch layer. */
  function penTooth(c2, pen) { return pen === 'pencil' && !!(c2 && c2.__paper) && !!global.SkriblGrain; }
  function toothOn(c2, dpr, pp, src) { return global.SkriblGrain.toothLayer(c2, dpr, pp.id, pp.w, pp.h, src); }

  function drawDot(ctx, x, y, color, size, erase, pen) {
    if (!erase && penOn(ctx, pen, color, size, x, y)) return;
    ctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
    ctx.beginPath();
    ctx.arc(x, y, size / 2, 0, Math.PI * 2);
    ctx.fillStyle = erase ? 'rgba(0,0,0,1)' : color;
    ctx.fill();
    ctx.globalCompositeOperation = 'source-over';
  }

  function drawLine(ctx, x1, y1, x2, y2, color, size, erase, pen) {
    if (!erase && penOn(ctx, pen, color, size, x1, y1, x2, y2)) return;
    ctx.globalCompositeOperation = erase ? 'destination-out' : 'source-over';
    ctx.beginPath();
    ctx.moveTo(x1, y1);
    ctx.lineTo(x2, y2);
    ctx.strokeStyle = erase ? 'rgba(0,0,0,1)' : color;
    ctx.lineWidth = size;
    ctx.lineCap = 'round';
    ctx.lineJoin = 'round';
    ctx.stroke();
    ctx.globalCompositeOperation = 'source-over';
  }

  /* ---- the wet/dry compositor -------------------------------------------
   * A stroke below 100% opacity is ONE translucent mark, not a row of
   * translucent stamps. Drawn the naive way, every stamp composites against
   * the last and the overlaps accumulate: the edges scallop and the interior
   * bands. This keeps the in-progress stroke on its own opaque WET layer and
   * bakes it down at the stroke's alpha when the stroke ends, so overlaps
   * inside one stroke do not stack.
   *
   * A CROSS-SURFACE COMPARISON CANNOT MEASURE THIS. Scoring this player
   * against /s/<id> on verify_inline.py's 96x96 grid reports a large
   * difference, but an OPAQUE control -- which the compositor cannot touch --
   * scores worse still: most of it is the two surfaces fitting the drawing to
   * different boxes, exactly as verify_inline's own note says they do. The
   * clean instrument is ONE surface with the feature absent, which is how the
   * suite pins it: same translucent fixture, compositor disabled at source.
   *
   * An all-opaque payload, which is most of them, allocates nothing:
   * makeCompositor returns null and the direct path is what it was.
   *
   * Ported from app.js makeStrokeCompositor rather than rewritten, and it
   * draws through this file's own drawDot/drawLine so the two implementations
   * cannot drift in how a mark is shaped -- only in where it is composited.
   */
  function parseStrokeAlpha(c) {
    if (typeof c !== 'string') return 1;
    var m = c.match(/^rgba\(\s*[\d.]+\s*,\s*[\d.]+\s*,\s*[\d.]+\s*,\s*([\d.]+)\s*\)$/i);
    return m ? Math.max(0, Math.min(1, parseFloat(m[1]))) : 1;
  }

  /* The alpha in any form, the 8-digit hex a Motion Smear writes included.
   * NOT parseStrokeAlpha: that one decides the wet layer, and teaching it this
   * hex would put every generated page on a per-stroke round trip. */
  function anyStrokeAlpha(c) {
    var h = typeof c === 'string' && /^#[0-9a-f]{6}([0-9a-f]{2})$/i.exec(c.trim());
    return h ? parseInt(h[1], 16) / 255 : parseStrokeAlpha(c);
  }

  function solidStrokeColor(c) {
    if (typeof c !== 'string') return c;
    var m = c.match(/^rgba\(\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*([\d.]+)\s*,\s*[\d.]+\s*\)$/i);
    return m ? 'rgb(' + m[1] + ', ' + m[2] + ', ' + m[3] + ')' : c;
  }

  /* Wraps a visible context. Returns null when the payload has no translucent
   * stroke and no eraser stroke, so an opaque drawing — which is most of them —
   * allocates nothing and takes the same path it always did.
   *
   * AN ERASER STROKE NEEDS A LAYER OF ITS OWN TOO. It is drawn
   * destination-out, and the background colour or photo is painted into the
   * same canvas, so on the direct path an erase cut through the background as
   * well and showed whatever was behind the player: the box's own dark ground
   * in a feed, the library, the gallery, an embed. A light drawing with an
   * eraser stroke replayed with black lines where the eraser went (the owner
   * saw it on How it works' Eraser card). The editor and /s/<id> keep the
   * background BEHIND the canvas, so an erase reveals it; here the background
   * is kept as a base layer under the ink, which is the same thing. */
  function makeCompositor(visCtx, visCanvas, strokes, ratio) {
    var any = !!strokes.water || !!strokes.turns;   // a drawing with water lays it between the ground and the ink; one drawn again fades its ink over its ground
    for (var i = 0; i < strokes.length && !any; i++) {
      if (strokes[i].erase || parseStrokeAlpha(strokes[i].color) < 1) {
        any = true;
        break;
      }
    }
    if (!any) return null;

    /* THE SCALE THE VISIBLE CONTEXT IS ALREADY USING, handed in by the
     * caller. This used to be derived as backing/clientWidth, which happened
     * to equal the device pixel ratio only while the canvas's CSS width was
     * pinned to the drawing's logical size. It is not any more -- the canvas
     * letterboxes at its intrinsic ratio (inlineplayer.css) -- so a derived
     * figure would be the display scale, not the transform's, and every
     * see-through stroke would composite at the wrong size. The offscreen
     * layers must match ctx.setTransform in adopt(), so they take the same
     * number rather than a second opinion about it. */
    var dpr = ratio || (visCanvas.width / (visCanvas.clientWidth || visCanvas.width)) || 1;
    var base = document.createElement('canvas');
    var dry = document.createElement('canvas');
    var wet = document.createElement('canvas');
    base.width = dry.width = wet.width = visCanvas.width;
    base.height = dry.height = wet.height = visCanvas.height;
    var dctx = dry.getContext('2d');
    var wctx = wet.getContext('2d');
    dctx.__paper = wctx.__paper = visCtx.__paper;
    /* The base is whatever is already painted -- background, photo underlay --
     * and the ink goes on a clear layer above it, so an erase reveals the
     * base rather than cutting through it. */
    base.getContext('2d').drawImage(visCanvas, 0, 0);
    dctx.setTransform(1, 0, 0, 1, 0, 0);
    dctx.scale(dpr, dpr);
    wctx.setTransform(1, 0, 0, 1, 0, 0);
    wctx.scale(dpr, dpr);
    var lgW = visCanvas.width / dpr, lgH = visCanvas.height / dpr;
    var wetActive = false, wetAlpha = 1, wetTooth = false;

    function bakeWet() {
      if (wetTooth) toothOn(wctx, dpr, visCtx.__paper);   // once, the line whole
      dctx.save();
      dctx.setTransform(1, 0, 0, 1, 0, 0);
      dctx.globalAlpha = wetAlpha;
      dctx.drawImage(wet, 0, 0);
      dctx.restore();
      wctx.clearRect(0, 0, lgW, lgH);
      wetActive = false;
      wetAlpha = 1;
      wetTooth = false;
    }

    return {
      dot: function (x, y, color, size, erase, pen) {
        if (wetActive) bakeWet();
        if (!erase && pen === 'ink') penOn(dctx, pen, color, size, x, y);   // its feather, under it
        var a = erase ? 1 : parseStrokeAlpha(color), t = !erase && penTooth(visCtx, pen);
        if (!erase && (a < 1 || t)) {
          wetActive = true;
          wetAlpha = a;
          wetTooth = t;
          wctx.clearRect(0, 0, lgW, lgH);
          drawDot(wctx, x, y, solidStrokeColor(color), size, false);
        } else {
          drawDot(dctx, x, y, color, size, erase);
        }
      },
      line: function (x1, y1, x2, y2, color, size, erase, pen) {
        if (!erase && pen === 'ink') penOn(dctx, pen, color, size, x1, y1, x2, y2);
        if (wetActive) {
          drawLine(wctx, x1, y1, x2, y2, solidStrokeColor(color), size, false);
        } else {
          drawLine(dctx, x1, y1, x2, y2, color, size, erase);
        }
      },
      /* Called once per frame. The wet layer is drawn ON TOP at its alpha
       * rather than baked, so a stroke still in progress reads correctly
       * without being committed early. */
      a: 1,   // how much of its ink and paint shows (lib/holdtiming.js ink())
      present: function () {
        visCtx.save();
        visCtx.setTransform(1, 0, 0, 1, 0, 0);
        visCtx.globalAlpha = 1;
        visCtx.clearRect(0, 0, visCanvas.width, visCanvas.height);
        visCtx.drawImage(base, 0, 0);
        visCtx.globalAlpha = this.a;
        // THE WATER (lib/watercolor.js), over the ground and the paper and
        // under the ink, as on the Pad and at /s/<id>.
        if (strokes.water) { visCtx.setTransform(ratio, 0, 0, ratio, 0, 0); strokes.water.draw(visCtx); visCtx.setTransform(1, 0, 0, 1, 0, 0); }
        visCtx.drawImage(dry, 0, 0);
        if (wetActive) {
          visCtx.globalAlpha = wetAlpha * this.a;
          visCtx.drawImage(wetTooth ? toothOn(null, dpr, visCtx.__paper, wet) : wet, 0, 0);
        }
        visCtx.restore();
      },
      finish: function () { if (wetActive) bakeWet(); },
      /* A Pencil's whole line on a paper (lib/grain.js pencilRun), in order. */
      penRun: function (seg) {
        if (wetActive) bakeWet();
        var pp = visCtx.__paper;
        return global.SkriblGrain.pencilRun(dctx, pp.id, pp.w, pp.h, seg);
      },
      /* The ink layer, for lib/seekcache.js to copy (after finish(), at a
       * stroke boundary, so nothing is half drawn), and seed() to start a
       * fresh compositor from such a copy. The photo stays the base. */
      dry: dry,
      seed: function (copy) {
        dctx.save();
        dctx.setTransform(1, 0, 0, 1, 0, 0);
        dctx.drawImage(copy, 0, 0);
        dctx.restore();
      },
    };
  }

  /* app.js replayTimelineToCanvas, verbatim: draw every point whose playT has
   * elapsed and return the index to resume from. The `i === 0` in the start
   * test matters — the first point of a payload may carry no `start` flag at
   * all, and without it the replay opens with a line from (0,0). */
  function replayTo(ctx, timeline, from, elapsed, comp, cache) {
    var i = from;
    /* `comp` is null for an all-opaque payload — then this is the direct path
     * it always was, with no allocation and no wrapper. `cache` is
     * lib/seekcache.js, which copies the ink at a stroke boundary on the way. */
    while (i < timeline.length && timeline[i].playT <= elapsed) {
      if (cache) cache.tap(i, comp && comp.finish);
      var p = timeline[i];
      if (p.rest) { if (p.fresh) timeline.wipe(comp); i++; continue; }   // the end of its music, or the bare paper it is drawn again on (lib/holdtiming.js lay)
      /* A recolour's moment (lib/recolorplay.js), not a point: the timeline's
       * `rc` paints the drawing again in its colours as of then. */
      if (p.rc) { if (timeline.rc) timeline.rc.on(p, comp); i++; continue; }
      if (p.pen === 'water' && timeline.water) { i++; continue; }   // the water's (waterTo)
      var prev = i > 0 ? timeline[i - 1] : null;
      var st = p.start || i === 0;
      if (comp) {
        if (st) comp.dot(p.x, p.y, p.color, p.size, p.erase, p.pen);
        else comp.line(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, p.pen);
      } else if (st) {
        drawDot(ctx, p.x, p.y, p.color, p.size, p.erase, p.pen);
      } else {
        drawLine(ctx, prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, p.pen);
      }
      i++;
    }
    // ITS WATER to where the replay stands, and after the last its drying
    // (lib/watercolor.js follow, finish: the code is the water's own).
    if (timeline.water) { global.SkriblWatercolor.follow(timeline, i, elapsed); if (i >= timeline.length) global.SkriblWatercolor.finish(timeline); }
    if (comp) { comp.a = timeline.turns ? global.SkriblHold.ink(timeline, elapsed) : 1; comp.present(); }
    return i;
  }

  /* Inline fallback for lib/strokelayers.js's uniformRun, as for every lib. */
  function uniformRun(seg, alphaFn) {
    var p = seg[0], a, i, q;
    if (seg.length < 2 || p.erase || !((a = alphaFn(p.color)) < 1)) return 0;
    for (i = 1; i < seg.length; i++) { q = seg[i];
      if (q.erase || q.color !== p.color || q.size !== p.size) return 0; }
    return a;
  }

  function paintStatic(ctx, strokes, canvas, ratio) {
    /* The idle poster and every non-replay repaint come through here, so the
     * compositor has to be on this path too — otherwise a post looks right
     * while playing and wrong the moment it settles. */
    var comp = canvas ? makeCompositor(ctx, canvas, strokes, ratio) : null;
    var fn = (typeof window !== 'undefined' && window.SkriblStrokeLayers
              && window.SkriblStrokeLayers.uniformRun)
      ? window.SkriblStrokeLayers.uniformRun : uniformRun;
    var i = 0, j, k, seg, p, prev, pen;
    while (i < strokes.length) {
      /* One run = a start flag to the next; `i === 0` as replayTo allows. */
      j = i + 1;
      while (j < strokes.length && !strokes[j].start) j++;
      seg = strokes.slice(i, j);
      p = seg[0];
      if (p.pen === 'water' && global.SkriblWatercolor) { i = j; continue; }   // the water's, never ink
      pen = ctx.__paper ? p.pen : null;   // a pen's line on a paper walks, with its pen
      /* A Pencil's line on a paper is laid whole, through the paper's tooth. */
      if (!p.erase && penTooth(ctx, pen) && (comp ? comp.penRun(seg)
          : global.SkriblGrain.pencilRun(ctx, ctx.__paper.id, ctx.__paper.w, ctx.__paper.h, seg))) {
        i = j;   // laid whole (a line whose colour changes along it walks, below)
        continue;
      }
      /* ONE PATH when the run can take it -- see lib/strokelayers.js. A smear's
       * ghosts are the case the compositor cannot reach, their alpha being hex. */
      if (!comp && !pen && fn(seg, anyStrokeAlpha)) {
        ctx.strokeStyle = p.color; ctx.lineWidth = p.size;
        ctx.lineCap = 'round'; ctx.lineJoin = 'round';
        ctx.beginPath(); ctx.moveTo(p.x, p.y);
        for (k = 1; k < seg.length; k++) ctx.lineTo(seg[k].x, seg[k].y);
        ctx.stroke();
      } else for (k = i; k < j; k++) {
        p = strokes[k];
        prev = strokes[k - 1];
        if (p.start || k === 0) {
          if (comp) comp.dot(p.x, p.y, p.color, p.size, p.erase, pen);
          else drawDot(ctx, p.x, p.y, p.color, p.size, p.erase, pen);
        } else if (comp) comp.line(prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, pen);
        else drawLine(ctx, prev.x, prev.y, p.x, p.y, p.color, p.size, p.erase, pen);
      }
      i = j;
    }
    if (comp) { comp.finish(); comp.present(); }
  }

  /* A post's stored shape (validation._payload_line): one base-36 digit per
   * column, 0 for none, the square root already taken -> 0..1 columns, which
   * the scrubber pools to its own width (lib/replayline.js `shape`). */
  function shapeOf(t) {
    if (typeof t !== 'string' || !/^[0-9a-z]+$/.test(t)) return null;
    return t.split('').map(function (c) { return parseInt(c, 36) / 35; });
  }

  function fmt(ms) {
    var s = Math.max(0, Math.round(ms / 1000));
    return Math.floor(s / 60) + ':' + ('0' + (s % 60)).slice(-2);
  }

  /* ---- the poster, framed where the canvas will be ------------------------ */

  /* THE CARD CONTAINS THE DRAWING, which is the whole problem this solves.
   *
   * A tile shows the share card until somebody presses play. The card is
   * 1200x630 with the drawing CONTAINED inside it -- so a 4:3 drawing sits in
   * a 656px-wide picture in the middle of a 1200px card, and the stylesheet's
   * band crop (which removes the brand strip and nothing else) leaves 110px of
   * card ground and the card's own plate border showing on each side: a
   * picture inside a frame inside a card, on every tile.
   *
   * THE POSTER NOW LANDS EXACTLY WHERE THE CANVAS WILL. Same rectangle, same
   * letterbox, so pressing play changes what moves and not where it is.
   *
   * IT NEEDS THE DRAWING'S SHAPE and cannot look it up -- the listing defers
   * `payload_json` on purpose, which is why `canvas_w`/`canvas_h` are columns
   * on the post. The page writes them onto the box as data-skribl-w/h;
   * WITHOUT them nothing here runs and the stylesheet's band crop stands,
   * which is what a row predating the column gets.
   *
   * THE ARITHMETIC IS lib/sharecard.js drawingRect(), inlined rather than
   * imported for the reason the macro's own note gives: a page that only
   * DISPLAYS Skribls is not charged for loading the module that COMPOSES the
   * card. verify_inline.py evaluates the real module against these literals,
   * so the copy cannot drift without a suite going red.
   */
  /* The card, in card pixels. AREA_W/AREA_H are CARD_W - PAD*2 and
   * CARD_H - PAD - FOOTER with PAD 54 and FOOTER 84; written out rather than
   * derived because every byte of this file is downloaded by every host. */
  var CARD_W = 1200, CARD_H = 630, AREA_W = 1092, AREA_H = 492, FOOT = 84;
  /* The box's own aspect, from .skribl-inline's `aspect-ratio: 16 / 9` -- the
   * widest canvas a drawing can have (lib/canvassizes.js). Every percentage
   * below resolves against the box, so this is the one shape they assume.
   * PLATE_R / PLATE_IN are lib/sharecard.js's PLATE_R and PLATE_LW. */
  var BOX_A = 16 / 9, PLATE_R = 18, PLATE_IN = 2;

  function fitPoster(img, w, h, boxA) {
    /* THE SHARP ONE (the macro's `sharp`; the owner, Dec 13: "The resolution
     * on the feed images is poor") is the drawing alone, up to 1600 pixels,
     * at its own shape, in a box of that shape: the stylesheet's .is-whole
     * lays it on the box (its rule carries no note: every byte of that file
     * ships), so there is nothing to frame, and the drawing's rectangle on
     * it, for tone() and the card's fade (readCard, in the card's units), is
     * all of it. */
    if(/whole/.test(img.className))return img._d=[0,0,CARD_W,CARD_W*h/w];
    /* Where the card put the drawing: drawingRect(), rounding included --
     * matching the card's own rounding is what makes one scale factor exact
     * on both axes below. */
    var sc = Math.min(AREA_W / w, AREA_H / h);
    var dw = Math.round(w * sc), dh = Math.round(h * sc);
    if (!(dw > 0 && dh > 0)) return;
    var dx = Math.round((CARD_W - dw) / 2), dy = Math.round((CARD_H - FOOT - dh) / 2);
    /* Where the CANVAS will be, in units of the box's HEIGHT. The component
     * letterboxes it, so whichever axis runs out first decides: cw is the
     * width, ch the height, and ch = cw / a covers both cases at once. */
    var A = boxA || BOX_A, a = dw / dh, cw = Math.min(a, A), ch = cw / a;
    /* One factor, card pixels -> box-height units, so the image scales
     * uniformly and the drawing's rect lands on the canvas's rect. */
    var k = cw / dw, st = img.style, i = PLATE_IN;
    function p(n, of) { return n / of * 100 + '%'; }
    st.width = p(CARD_W * k, A);
    st.height = p(CARD_H * k, 1);
    st.left = p((A - cw) / 2 - dx * k, A);
    st.top = p((1 - ch) / 2 - dy * k, 1);
    /* The stylesheet centres the band crop with a transform; this one is
     * positioned outright, so the transform has to go or it shifts twice. */
    st.transform = 'none';
    st.maxWidth = 'none';
    img._d = [dx, dy, dw, dh];       // where the drawing is, for tone()
    var bx = img.parentNode.style;   // the drawing's corner, for .is-says
    bx.setProperty('--sx', p((A - cw) / 2, A)); bx.setProperty('--sy', p((1 - ch) / 2, 1));
    /* The corner is a share of the IMAGE, which is the whole card, because
     * that is what inset()'s radius resolves against like its four edges. As
     * a share of the drawing it stretched by the card's width over the
     * drawing's: a tall one's came out 87 x 26 px for the card's 20 round. */
    st.clipPath = 'inset(' + p(dy + i, CARD_H) + ' ' + p(CARD_W - dx - dw + i, CARD_W)
      + ' ' + p(CARD_H - dy - dh + i, CARD_H) + ' ' + p(dx + i, CARD_W)
      + ' round ' + p(PLATE_R - i, CARD_W) + '/' + p(PLATE_R - i, CARD_H) + ')';
  }

  /* ---- one box ----------------------------------------------------------- */

  /* `far`: nobody can see it yet (mount), so what is only seen can wait. */
  function attach(el, far) {
    if (el._skriblInline) return el._skriblInline;

    var id = el.getAttribute('data-skribl-id');
    /* The listing endpoint, written in by the macro from url_for(). A host may
     * mount Skribl under any prefix, so the component never assembles a URL
     * from window.location or from a literal path -- it appends an id to what
     * the server said the endpoint is.
     *
     * NO DEFAULT. A fallback of '/api/skribls' sends every payload fetch on a
     * host mounted at /skribl to a path that does not exist, and quietly: the
     * box just shows its error panel. A box with no endpoint attribute cannot
     * fetch, so it says so (see load()). A DRAFT has no endpoint and needs
     * none: it is attached by payload and never loads. */
    var api = (el.getAttribute('data-skribl-api') || '').replace(/\/+$/, '');
    var canvas = el.querySelector('.skribl-inline-canvas');
    var poster = el.querySelector('.skribl-inline-poster');
    var prog = el.querySelector('.skribl-inline-prog');
    var nib = el.querySelector('.skribl-inline-nib');
    var durEl = el.querySelector('.skribl-inline-dur');
    var durText = el.querySelector('.skribl-inline-dur-text');
    var playEl = el.querySelector('.skribl-inline-play');
    /* THE LINE UNDER THE DRAWING (v322): the macro's next sibling, holding the
     * scrubber, the words and -- off the drawing now -- mute and loop. */
    var line = el._line || el.nextElementSibling;   // (a paper's words lie inside its box, and their line stands after the drawing's: lib/twosides.js)
    if (!line || !line.classList.contains('skribl-inline-line')) line = null;
    /* A LINE THAT WAITS (skribl_inline line_waits=...): no room and nothing
     * shown at rest, the play button saying what the line would, as a card
     * with no line does; the first play opens it (openLine) and it stays. */
    var waits = !!line && line.classList.contains('is-waiting');
    function q(sel) { return el.querySelector(sel) || (line && line.querySelector(sel)); }
    var muteBtn = q('.skribl-inline-mute');
    var loopBtn = q('.skribl-inline-loop');
    var errEl = el.querySelector('.skribl-inline-err');
    /* An id is NOT required — a draft's skribl is attached by payload and has
     * none (api.attach below). The canvas and the two chrome elements are, and
     * their absence means this is not the macro's markup. */
    if (!canvas || !prog || !nib) return null;

    var ctx = canvas.getContext('2d');
    /* WHAT "IDLE" LOOKS LIKE depends on whether there is a poster behind the
     * canvas. A posted skribl has one — the cropped share card — so the canvas
     * can sit at time zero underneath it. A DRAFT in a host's composer has no
     * poster (nothing is published, so there is no card), and time zero is a
     * blank rectangle: the composer showed an empty box where the drawing was
     * meant to be. Posterless, idle is the FINISHED drawing. */
    var hasPoster = !!poster;
    var payload = null, loading = false, failed = false, arriving = null, handed = null;
    var timeline, flipFrames, flipFps = 12, flipPlan;
    var totalMs = 0, size = null, under = null;
    /* NOT `under`, which is the background colour and photo (adopt). This is
       the PAGE underneath (lib/holdtiming.js underOf) and its one painting. */
    var underPage, underPageCv;
    /* The scale ctx.setTransform is set to in adopt(), so the compositor's
       offscreen layers can match it instead of inferring it from CSS. */
    var pixelRatio = 1;
    var rate = 1;                             // the viewer's speed; see frame()
    /* What the speed button says: 'fit' or a rate. `rate` is what it comes
     * to; `picked` is the viewer having chosen, which the drawing arriving
     * must not undo. */
    var choice = 1, picked = false, songPick = null;
    var RL = global.SkriblReplayLine, lineUI = null, scrubUI = null, bar = null, sayEl = null, lent = null;
    var info = null, wrote, pagesN = 0, shapeCols = null, drawnMs = null, follows = false, held = false, pendingF = null;
    /* UNDER A WHOLE SONG (its `follow`'s ms, lib/holdtiming.js lay): how long
     * the song is, on the replay's clock; 0 when the drawing's end is the
     * song's. A Pad's replay is as long, so the two end together; a Flip's
     * pages go round until the song is over (songDone). */
    var thru = 0;
    var gift = null, giftSrc = null, musicAt = 0, musicXf = 0, musicT = 0;   // the gift's tune (unwrap)
    var clockFn = null;   // replay ms -> the artist's, for the scrubber's bubble
    /* MARKS ON THE LINE, a host's (docs/INTEGRATION.md): its moments on the
     * drawing's own clock, [{ ms, n }]; the dots they make (`dots`: each its
     * place, its moment, how many it stands for and its element) in `layer`,
     * placed for a scrubber `markW` wide; and where the clock was in normal
     * play (`markAt`, from play() on) and when (`markWall`). */
    var marks = [], dots = [], layer, markW, markAt, markWall;
    var state = 'idle';                       // idle | playing | paused
    /* `lap`: the passes already played, so the song keeps its place across
     * them (it is lap + elapsed into its loop); zero when the drawing is put
     * somewhere rather than played there. */
    var elapsed = 0, t0 = 0, raf = null, drawn = 0, lap = 0;
    /* While the song plays, the drawing keeps its time, as heard
     * (lib/holdtiming.js songClock): an audio stall left every page after it
     * early, for good. Counted in lap + elapsed, as the song is. */
    var songClk = global.SkriblHold ? global.SkriblHold.songClock() : null, led = false;
    /* The page and progress this player last PAINTED, which is how
     * lib/holdtiming.js's displayAt() knows a drawing page has not yet been
     * shown whole. Unset, or null after adopt(), means nothing is owed a
     * finish. */
    var lastShown;
    /* Rebuilt on every full repaint; null for an all-opaque payload. */
    var comp = null;
    /* lib/seekcache.js for this document's replay: made on its first full
     * repaint, dropped when the document or its underlay changes. */
    var seekCache = null, drewFrom = 0;
    /* A far first jump racing there (lib/seekcache.js race(), the owner's
     * pick A): any repaint stops it. Play pressed meanwhile waits for it to
     * land (`queued`), and says it is playing, as it will be. */
    var racer = null, queued = false, warming = null;
    var buffer = null, srcNode = null, gainNode = null, decoding = false;
    var music = null;
    /* PER POST, unlike mute, and that asymmetry is deliberate. Sound is
     * environmental — someone in a quiet room wants it off for the whole feed,
     * so unmuting one post unmutes them all. Repeating is a property of THIS
     * drawing: a two-second loop you want to watch again is not a statement
     * about the next post. So this is per instance and not remembered. It
     * STARTS OFF (the owner, Nov 15: "don't automatically start with loop on.
     * Start with it off by default"): a replay plays once and rests on the
     * finished drawing, as the Pad's own Repeat starts off, and ⟲ repeats
     * this one drawing. A Flip's forever stretch is its animation and plays
     * on either way (frame(), below).
     * UNLESS ITS ARTIST PICKED ON A LOOP (the Post sheet's Plays, the owner's
     * "All yes", Dec 20): a payload with `playLoop: true` starts with ⟲
     * pressed (adopt), and the viewer can still stop it. Once anybody has
     * set it on this player (the viewer's ⟲, a page's own control, a host
     * that plays a card once), that stands over the payload's. */
    var looping = false, loopSet;

    var me = {
      el: el,
      settle: settle,
      applySound: applySound,
      /* Its water (lib/watercolor.js track), or null: read by verify_watercolor. */
      water: function () { return timeline ? timeline.water || null : null; },
      /* Read by verify_inline.py. A player that can only be checked by looking
       * at it is a player nothing can hold to a number. */
      /* (One that waits for a part of this player is on its way, as one that is fetched is: a Play asked for before then waits for it, and is never told that there is
       * nothing to play. The newest handed over is the one that stays.) */
      adopt: function (p) {
        var w = handed = needs(p);
        if (w) handed = w = w.then(function () { if (handed === w) { handed = null; adopt(asMet(p)); } return handed || payload; }); else adopt(asMet(p));
      },
      /* TRANSPORT, for a surface that is allowed one. A post is not — see
       * inlineplayer.css — but the profile's Skribls tab is a page ABOUT the
       * drawings, where scrubbing and restarting are the point. It drives this
       * player rather than being a third replay implementation; the buttons are
       * the host's, the clock is still this one. */
      play: play,
      pause: pause,
      open: function () { opens(1); },
      hush: giftOff,      // a finished drawing's gift tune, scrolled past (the observer, below)
      want: want,         // its tune's bytes, the box in view (the observer)
      toggle: function () { if (state === 'playing' || queued) pause(); else play(); },
      /* Repeating, for this drawing: off to start (the owner, Nov 15); the
       * post's own ⟲ turns it on, and so can a page that offers its own
       * control (a library stage, the full-screen band). */
      setLoop: function (on) { setLooping(on); },
      looping: function () { return looping; },
      /* Changing rate mid-play RE-ANCHORS the clock: `elapsed` is scaled time
       * already banked and `t0` is a wall-clock instant, so the new rate must
       * not be applied retroactively to the segment so far or the drawing
       * jumps. Bank at the old rate, then restart both clocks. */
      setRate: function (r) {
        r = +r;
        if (!(r > 0)) return rate;
        choice = r; picked = true;
        if (lineUI) lineUI.update();
        return applyRate(r);
      },
      rate: function () { return rate; },
      state: function () {
        /* segElapsed(), NOT `now() - t0`. The segment since the last anchor is
         * WALL time and `elapsed` is banked SCALED time, so adding the two raw
         * reports the replay running at 1x however fast it is really drawing.
         * Everything a viewer can see about the clock reads this field -- the
         * scrubber fill, the time readout, fullbar's end detection -- so at 2x
         * the drawing doubles and the bar crawls at half the true progress,
         * and the speed control looks DEAD. The render loop reads
         * `elapsed + segElapsed()`, which is why the drawing obeys the rate
         * even when nothing else does. A probe that reads THIS field instead
         * of the pixels agrees with the bug. */
        return { id: id, state: queued ? 'playing' : state, totalMs: totalMs, racing: !!racer,
                 elapsedMs: state === 'playing' ? elapsed + segElapsed() : elapsed,
                 kind: flipFrames ? 'flip' : 'replay', hasAudio: !!music,
                 muted: !soundOn(), loaded: !!payload, failed: !!failed,
                 /* lib/seekcache.js: the copies held, and the points drawn
                 * since the last full repaint, so the suite can see where a
                 * seek started. */
                 copies: seekCache ? seekCache.held().length : 0,
                 drawnLast: drawn - drewFrom,
                 stretch: seekCache ? seekCache.gap() : 0 };
      },
      /* Also for the suite: freeze the drawing at an exact offset so the two
       * players can be compared at the SAME point in the replay rather than at
       * whatever moment two rAF loops happen to land on. */
      seek: function (ms) {
        if (!payload) return false;
        pause();
        elapsed = Math.max(0, Math.min(ms, totalMs)); lap = 0;
        render(elapsed, true, true);
        return true;
      },
      /* The card image's reader, for the card's fade over the drawing's foot
       * (lib/fullbar.js), with the card's own frame that fade needs to find
       * the drawing on the image: its width, the plate's round and inset
       * (lib/sharecard.js). The fade's own arithmetic is the bar's, in a file
       * a host never loads; this is the part only the component knows. */
      read: readCard,
      card: [CARD_W, PLATE_R, PLATE_IN],
      /* ONE FULL SCREEN (the owner: "why can't the gallery player look like
       * the others? with the same scrubber and all?", then "All yes"). The
       * Gallery's and the Library's band (lib/fullbar.js) takes the line a
       * post wears under it, the scrubber that shows the drawing's shape and
       * the words with every speed, wired here to this player's own clock.
       * A POST'S OWN LINE IS LENT, NOT LOST (the owner's "yes to A", Nov 16:
       * full screen on a post, lib/postfull.js): while the band has it, the
       * line's scrubber and words are kept as they were, and unband() gives
       * them back, wired as before (wiring them again would lay a second
       * strip in the scrubber). Its marks stay on the post's line. */
      band: function (scrubEl, wordsEl) {
        if (!RL) return false;
        if (line && !lent) lent = [bar, sayEl, scrubUI, lineUI];
        wire(scrubEl, wordsEl);
        paintLine();
        return true;
      },
      unband: function () {
        if (lent) { bar = lent[0]; sayEl = lent[1]; scrubUI = lent[2]; lineUI = lent[3]; lent = null; lineUI.update(); paintLine(); }
      },
      /* Where the replay is and how long it runs: the artist's time for a
       * drawing, as "Drawn in" counts it, and the replay's for a Flip. The
       * clock under the band's scrubber, as on the link page. */
      clock: function () {
        var T = payload ? totalMs : info ? info.play || 0 : 0;
        return { at: clockFn ? clockFn(curMs()) : curMs(), dur: clockFn ? clockFn(T) : T };
      },
      /* WHERE THE PLAYHEAD IS, a host's to read (docs/INTEGRATION.md, "Where
       * the playhead is"): ms on the drawing's own replay clock, 0 to its
       * length, the same at whatever speed it is watched; and whether that
       * clock is running. It reads; it never moves anything. Any host's, for
       * any use: the Skribl site keeps it with a like. */
      playhead: function () { return { ms: Math.min(curMs(), totalMs), playing: state === 'playing' }; },
      /* MARKS ON THE LINE, a host's to give (docs/INTEGRATION.md, "Marks on
       * the line"): given a list of { ms, n }, they are those now; it answers
       * the list it holds. The dots are the line's (placeMarks), and so is
       * saying when the playhead reaches one (reach). */
      marks: function (list) { if (list) { marks = [].concat(list); markW = -1; paintLine(); } return marks.slice(); },
      /* The drawing's ground, which a full screen wears to its edges. */
      ground: function () { return under ? under.color : null; },
      /* FOR ITS LINES TO BE LIFTED OFF IT (lib/signedname.js): `load` brings the drawing and plays nothing, one at rest keeping its picture; `parts`,
       * what there is of it now, whoever asks putting it together. */
      load: function () { return (loading ? arriving : load()).then(function () { if (state === 'idle' && hasPoster) canvas.hidden = true; return payload; }); },
      /* ITS WORDS IN FRONT (lib/twosides.js): its picture was of them, and they are here; what is under them is the drawing, finished, and what its button
       * says is the drawing's again. `lost`: they did not come, and a tap asks for them again. */
      bare: function () { if (poster) poster.remove(); poster = null; hasPoster = canvas.hidden = false; renderIdle(); tell(); },
      lost: function (no) { if (no) fail('retry'); else if (failed === 'retry') unfail(); },
      parts: function () {
        var at = lastShown || 0;
        return { rest: state === 'idle', still: hasPoster && poster, ink: canvas, size: size, next: timeline && timeline[drawn], flip: flipFrames && at, pages: flipFrames, page: flipFrames ? flipFrames[at.index || 0] : payload && framesOf(payload)[0] };
      }
    };
    players.push(me);
    el._skriblInline = me;

    function now() { return global.performance ? performance.now() : Date.now(); }

    /* THE CLOCK AT A NEW SPEED -- setRate's, and the speed button's. */
    function applyRate(r) {
      if (state === 'playing') { elapsed += segElapsed(); t0 = now(); }
      rate = r;
      /* The drawing's speed is already changed by the line above; the audio
       * graph is a second, weaker thing. It is rebuilt on an AudioContext
       * the browser is allowed to take away, and a throw from in here used
       * to escape setRate with the new rate already applied -- so the caller
       * never got its return, never repainted, and the control reported a
       * speed the player was no longer running at. Silence is a degradation
       * and a lying label is a bug, which is the same order of preference
       * the decode path states a few hundred lines down. */
      if (state === 'playing') { try { startAudio(); } catch (e) {} }
      return rate;
    }

    function busy(on) {
      if (playEl) playEl.classList.toggle('is-busy', !!on);
    }

    /* A DRAWING THAT CAN'T BE SHOWN SAYS SO KINDLY (the owner's pick after
     * v322, from a mock on skribls.net's own Home page). It was a black box,
     * red words in the code face and a Play that did nothing. Now the box keeps
     * the page's ground and type (inlineplayer.css, .is-failed) and says one
     * of two things, because the API answers one of two ways. A 404 is final:
     * the drawing was deleted, or is no longer this viewer's to see, and the
     * API never says which (routes.py: 404, not 403) -- so it says the drawing
     * isn't here anymore and asks for nothing. Anything else (offline, a 500,
     * a dropped connection) is worth another try, and a tap tries. "Drawing",
     * not "Skribl": on skribls.net every post is a Skribl, and "couldn't load
     * this Skribl" reads as the whole post failing. */
    var label = el.getAttribute('aria-label'), told = el.getAttribute('data-skribl-told');
    /* WHAT IT SHOWS IS SAID FIRST, for somebody who can't see it (`told`: its
     * maker's few words, or what it knows by itself; skribl/telling.py), then
     * what a press does, playing or not. A wrapped box is sealed: it says so
     * only once its paper is off (unwrap). HOW LONG IT TOOK is the server's to
     * say with it, its words whole; the play button's own words say it (says,
     * below) where nothing is told, and for one of several hands. */
    var sealed = el.hasAttribute('data-skribl-wrap');
    if (told && !sealed) label = label.slice(told.length + 1);
    function name(on) {
      el.setAttribute('aria-label', (told && !sealed ? told + ' ' : '') + (on ? label.replace(/^Play/, 'Pause') : label) + (me.says && (!told || me.shared) ? ', ' + me.says[0] : ''));
    }
    /* ...and said again as its maker describes it, on the page that shows it (a host's: skribl.heard's two). */
    el.addEventListener('skribl:told', function (e) {
      told = e.detail.told;
      label = sealed ? e.detail.label.replace(/^Play/, 'Open') : e.detail.label;
      if (!failed) name(state === 'playing');
    });
    var FAIL_WORDS = { gone: ['This drawing isn’t here anymore.'],
                       retry: ['Couldn’t load this drawing.', 'Tap to try again.'],
                       unwired: ['This Skribl is not wired up.'] };
    function fail(kind) {
      failed = kind;
      busy(false);
      var words = FAIL_WORDS[kind];
      el.classList.add('is-failed');
      el.classList.toggle('is-retry', kind === 'retry');
      if (line) line.classList.add('is-failed');
      el.setAttribute('aria-label', words.join(' '));
      if (errEl) {
        errEl.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 20c2.5-.5 4-2 6-4.5"/>' +
          '<path d="M14.5 5.5l4 4L10 18l-4.5.5.5-4.5z"/><path d="M13 7l4 4"/></svg>';
        for (var i = 0; i < words.length; i++) {
          var s = document.createElement('span'); s.textContent = words[i]; errEl.appendChild(s);
        }
        errEl.hidden = false;
      }
    }

    function unfail() {
      failed = false;
      el.classList.remove('is-failed', 'is-retry');
      if (line) line.classList.remove('is-failed');
      name();
      if (errEl) { errEl.hidden = true; errEl.textContent = ''; }
    }

    function load() {
      if (handed) return handed;
      if (payload || loading || failed) return Promise.resolve(payload);
      if (!api) {
        /* Nothing to fetch from. The macro always writes the endpoint in, so
         * this is hand-built markup missing data-skribl-api — say so rather
         * than guess a path. */
        fail('unwired');
        return Promise.resolve(null);
      }
      loading = true;
      busy(true);
      return arriving = global.fetch(api + '/' + encodeURIComponent(id),
                          { credentials: 'same-origin' })
        .then(function (r) {
          if (!r.ok) { var e = new Error('HTTP ' + r.status); e.status = r.status; throw e; }
          return r.json();
        })
        .then(function (body) {
          /* The drawing lives under `skribl` in the GET envelope — the same
           * key app.js reads, and NOT `payload`, which is what the database
           * column is called and what this file assumed first: the box played
           * a zero-length nothing and reported totalMs 0. A host proxy that
           * hands back the drawing bare still works. */
          var p = (body && (body.skribl || body.payload)) || body, w = needs(p);
          return w ? w.then(function () { return p; }) : p;
        })
        .then(function (p) {
          adopt(p);
          loading = false;
          busy(false);
          return payload;
        })
        .catch(function (e) {
          loading = false;
          fail(e && (e.status === 404 || e.status === 410) ? 'gone' : 'retry');
          return null;
        });
    }

    function adopt(p) {
      payload = p || {};
      seekCache = null;
      var frames = framesOf(payload);
      size = logicalSize(payload);
      /* A COMPOSER'S PREVIEW TAKES THIS DRAWING'S SHAPE, each time one is
       * attached, a changed drawing's too (`is-preview`, in the header). */
      if (el.classList.contains('is-preview')) me.shape(1, size.w, size.h);

      /* At most 2 pixels a point: a feed holds many players and a third
       * pixel is half again the memory and paint for each. One player alone
       * on the screen may name its own (attach's dpr): the first hello sits
       * on whole screen pixels and draws a whole number of pixels to each,
       * so no engine shrinks it by an odd amount (lib/hello.js). SHOWN
       * BIGGER THAN IT WAS DRAWN (a post's own page on a wide desk), it is
       * painted that much bigger, for it is never shown larger than its own
       * pixels (below): 816 of them stood small in the middle of 963, where
       * its card had filled them. */
      var g = Math.max(1, Math.min(el.clientWidth / size.w, el.clientHeight / size.h));
      var dpr = me.dpr || Math.min((global.devicePixelRatio || 1) * g, Math.max(2, g));
      pixelRatio = dpr;
      canvas.width = Math.round(size.w * dpr);
      canvas.height = Math.round(size.h * dpr);
      /* NO CSS SIZE IS SET, AND THAT IS THE LETTERBOX. Setting
       * canvas.style.width/height to the drawing's logical size does NOT let
       * max-width/max-height preserve the aspect: a replaced element whose
       * width AND height are both definite has each axis clamped by its own
       * maximum, independently -- so a 9:16 drawing in the 16:9 box comes out
       * stretched 216%, and a 4:3 one by 33%, on the feed, on the profile
       * stage and in any host's embed. (/s/<id> is unaffected: app.js fits the
       * canvas itself.) With both auto, the bitmap's own dimensions are the
       * intrinsic ratio and the two maximums letterbox it.
       *
       * THE COMPOSITOR'S SCALE IS THE SECOND HALF OF THIS. Deriving the device
       * pixel ratio as backing/clientWidth is only the true ratio while a CSS
       * width is pinned; with max-width clamping, the offscreen layers run
       * ~1.94x out and every see-through stroke composites at about twice its
       * size -- inflation large enough to carry verify_inline's ink gate over
       * a floor calibrated on it. The ratio is passed in; see makeCompositor. */
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      canvas.hidden = false;

      var f0 = frames[0] || {};
      music = (f0.music && f0.music.data) ? f0.music : (payload.music || null);
      if (music && !music.data) music = null;
      mark('is-silent', !music && !giftSrc);
      drawnMs = clockFn = null; follows = false; thru = 0;

      /* The underlay: background colour, then a photo or base snapshot.
       *
       * THE AUTHORED FIT TRAVELS WITH THE PHOTO. Cover is the editor's
       * DEFAULT, not what the author chose once they touched the control: hard
       * -coding it letterboxes a Fit photo in the editor and on /s/<id> and
       * CROPS it here. And there is no second implementation to write --
       * lib/photofit.js has owned this geometry since Pad, Flip and the player
       * each had their own copy and one could not read what another wrote.
       *
       * OPACITY AND BLUR TRAVEL TOO. The editor and /s/<id> put the photo in a
       * real <img> behind the canvas and let CSS fade and soften it; a feed box
       * has one canvas and nothing else, so the same two choices are
       * globalAlpha and ctx.filter.
       *
       * THE BLUR RADIUS NEEDS NO CONVERSION, which is why it is one line.
       * ctx.filter works in user space and the context is scaled by the device
       * pixel ratio in adopt(), so `blur(12px)` here covers the same distance
       * across the drawing as `filter: blur(12px)` on the editor's img, on a 1x
       * screen and a 2x one alike. Writing the conversion by hand is what would
       * make it wrong. */
      under = { color: (f0.background && f0.background.color) || (payload.background || {}).color || null,
                image: null, fit: null, offX: 0.5, offY: 0.5, zoom: 1, op: 1, bl: 0 };
      /* ITS PAPER (the papers, A): the grain on its colour, painted with it
       * (clear), and the valleys' shadow in a canvas of its own over this
       * one, which lib/grain.js makes and lays out as this one is laid out. */
      under.grain = under.color ? grainOf(payload, f0) : '';
      if (global.SkriblGrain) global.SkriblGrain.lay(canvas, under.grain, size.w, size.h, under.color, { under: false, same: true });
      ctx.__paper = under.grain ? { id: under.grain, w: size.w, h: size.h } : null;   // its pens' paper (penOn)
      var ph = f0.photo || null;
      if (ph && ph.data) {
        /* Only a PHOTO carries a fit. A base snapshot is already the canvas's
         * own size and shape, so every mode agrees on it and the default
         * stands. */
        under.fit = ph.fit;
        var off = ph.offset || {};
        if (off.x != null) under.offX = off.x;
        if (off.y != null) under.offY = off.y;
        if (ph.zoom != null) under.zoom = ph.zoom;
        if (ph.opacity != null) under.op = ph.opacity;
        if (ph.blur != null) under.bl = ph.blur;
      }
      var src = (ph && ph.data) || f0.baseSnapshot || payload.baseSnapshot || null;
      if (src) {
        var img = new global.Image();
        /* THE REPAINT MUST NOT MOVE TIME. This used to be render(elapsed, true)
         * unconditionally, and `elapsed` is 0 while idle — so on a drawing with
         * a photo or a base snapshot, the underlay finishing its decode wiped
         * whatever was on screen and repainted the FIRST frame. On a posted
         * skribl the poster hides that; on a draft in a host's composer, where
         * idle is the finished drawing, it left an empty box where the drawing
         * had just been. Route through the same idle rule instead. */
        img.onload = function () {
          under.image = img;
          seekCache = null;   // its copies hold the canvas from before the photo
          if (state === 'idle') renderIdle(); else render(elapsed, true);
          if (me.onphoto) me.onphoto();   // whoever stands on it (a maker's name chooses its ink by what is under it: lib/signedname.js)
        };
        img.src = src;
      }

      /* EVERY DOCUMENT STARTS FROM NOTHING. The library's stage adopts one
       * Skribl after another into this same player, and render() picks its
       * painter by flipFrames: a Flip's frames, plan and page underneath, left
       * over from the last one, made a replay adopted after it play the
       * Flip's pages in the replay's box on the replay's clock (the owner:
       * Skater Girl's clock running under the Blooby card, cut off at her
       * canvas's edge). underPageCv is painted again at this backing store's
       * size, on first use. */
      if (warming) warming.stop();   // another drawing's paint, left
      flipFrames = flipPlan = underPage = underPageCv = lastShown = warming = null;
      if (isFlip(payload, frames)) {
        flipFrames = frames;
        flipFps = payload.fps || 12;
        /* PER-PAGE MILLISECONDS. A page carrying `draw` replays its own
         * strokes over their recorded timing and is exempt from fps, so a page
         * is no longer a whole number of fps slots. Without the lib this
         * degrades to one slot per page, which is what it did before per-page
         * holds existed — the fallback's job is to keep a page turning, not to
         * reproduce a feature. */
        /* THE PLAY ORDER (lib/holdtiming.js plan), looped stretch or not:
         * one path for every Flip, and totalMs is one pass of it. A loop the
         * lib does not accept is ignored. */
        var H = global.SkriblHold;
        flipPlan = (H && H.plan) ? H.plan(frames, flipFps, payload.loop) : null;
        totalMs = flipPlan ? flipPlan.cycle : Math.max(1, (frames.length / flipFps) * 1000);
        thru = music && music.follow && music.follow.ms || 0;
        /* A Flip has no author's speed (a post swapped in before it may have
         * set one); a viewer's pick stands, unless it was Fit, which a loop
         * has no whole to fit. */
        if (!picked || choice === 'fit') choice = 1;
        rate = choice;
        underPage = (H && H.underOf) ? H.underOf(payload.under, frames.length) : null;
        /* ITS PAINT, WORKED OUT AHEAD (lib/watercolor.js ahead): each page's
         * dried picture a frame's few ms at a time, the page underneath and
         * the pages in play order first, so no page waits on its first
         * showing; Play waits for the last of them (queued, as for a seek's
         * race). Never a local named `me`, which is this player: var hoists,
         * and one would be undefined all through adopt. */
        var WC = global.SkriblWatercolor;
        if (WC && WC.ahead) warming = WC.ahead(frames, (underPage ? [underPage.page] : []).concat(flipPlan ? flipPlan.slots : []), pageWo, function () {
          warming = underPageCv = null;   // the page underneath again, with its paint
          if (queued && !racer) { queued = false; play(); }
          else if (state !== 'playing') { if (state === 'idle') renderIdle(); else render(elapsed, true); }
        });
      } else {
        timeline = buildTimeline(f0.strokes || [], payload.pauseMode);
        /* A LINE RECOLOURED ON THE PAD changes colour when it was changed, as
         * on the Pad and at /s/<id> (lib/recolorplay.js): its moments go into
         * the timeline, and this canvas's player paints them. */
        var RCP = global.SkriblRecolorPlay, placed = RCP ? RCP.place(timeline, f0.strokes || [], f0.strokeGroups, f0.recolors) : timeline;
        if (placed !== timeline) {
          placed.rc = RCP.player({ canvas: canvas, unit: function () { return pixelRatio; }, repaint: recolorRepaint });
          timeline = placed;
        }
        /* FOLLOW THE MUSIC: its lines where its song's settings put them; or,
         * under a whole song it does not follow, a rest to the song's end. */
        var song = f0.music || payload.music;
        if (song && song.follow && global.SkriblHold) follows = !!global.SkriblHold.lay(timeline, song.follow).follows;
        totalMs = timeline.length ? timeline[timeline.length - 1].playT : 0;
        if (timeline.thru) thru = totalMs;
        timeline.wipe = function (c) { recolorRepaint([], c); };
        /* ITS WATER (lib/watercolor.js track), for a drawing that has some:
         * worked through as the replay goes, and dried out at its end; on a
         * helper thread where there is one (helper, X3), from here on: a post
         * fetches its drawing as it starts to play. */
        var WO = { w: Math.round(size.w), h: Math.round(size.h), paper: grainOf(payload, f0), rate: function () { return rate; },
                   ground: (f0.background && f0.background.color) || (payload.background || {}).color || '#ffffff' };
        timeline.water = global.SkriblWatercolor && global.SkriblWatercolor.has(f0.strokes || [])
          ? global.SkriblWatercolor.helper(f0.strokes, WO, timeline) || global.SkriblWatercolor.track(f0.strokes, WO) : null;
        /* WHERE A VIEWER STARTS: the author's pick, `playSpeed`. The same
         * rule as lib/replayline.js fromPost() -- 'fit' or 'auto' over a
         * minute of drawing (one as long as its song aside) lands the whole
         * replay in about 30 seconds and never slower than as drawn; a listed rate is that rate; anything
         * else, and every post from before it existed, plays as drawn --
         * written out here rather than loaded, to stay off a host's byte
         * budget. "A minute of drawing" is the artist's time: every positive
         * gap between points, uncapped. */
        var ps = payload.playSpeed, st = f0.strokes || [], dm = 0;
        for (var k = 1; k < st.length; k++) if (st[k].t > st[k - 1].t) dm += st[k].t - st[k - 1].t;
        drawnMs = dm;
        if (RL && timeline.length > 1) clockFn = RL.clockMap(timeline, st);
        /* A speed the viewer picked before the drawing arrived is theirs. */
        if (!picked) choice = viewerStart(ps === 'fit' || (ps === 'auto' && dm > 60000 && !thru) ? 'fit'
          : [0.25, 0.5, 1, 2, 4, 8, 16].indexOf(ps) >= 0 ? ps : 1, !!flipFrames);
        rate = choice === 'fit' ? Math.max(1, totalMs / 30000) : choice;
      }

      /* THE ARTIST'S PLAYS (above, `looping`): On a loop starts ⟲ pressed,
       * unless somebody has already said otherwise here. */
      if (!loopSet) looping = !!payload.playLoop, applyLoop();
      if (durText) durText.textContent = fmt(totalMs);
      if (durEl) durEl.hidden = false;
      if (lineUI) {
        lineUI.update();
        var fitB = sayEl.querySelector('[data-r="fit"]');
        if (fitB) fitB.hidden = !!flipFrames;
      }
      if (scrubUI) scrubUI.reset();
      /* The drawing says where its moments are now (a Flip's, for the first
       * time): the marks are placed again at the next paint. */
      markW = -1;
      renderIdle();
    }

    function renderIdle() {
      render(hasPoster ? 0 : totalMs, true);
      /* render() sets the hairline from the time it drew, and posterless idle
       * draws the END of the replay — which left a full-width progress bar on a
       * post that has not been played. Idle is not "finished". */
      prog.style.width = '0';
    }

    /* ---- rendering ------------------------------------------------------ */

    // A Flip's page's water is laid at the drawing's size, on its paper and ground.
    function pageWo() {
      return { w: Math.round(size.w), h: Math.round(size.h), paper: (under && under.grain) || '', ground: (under && under.color) || '#ffffff' };
    }
    function clear() {
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.restore();
      if (under && under.color) {
        ctx.fillStyle = under.color;
        ctx.fillRect(0, 0, size.w, size.h);
        if (under.grain && global.SkriblGrain) global.SkriblGrain.draw(ctx, under.grain, 'under', size.w, size.h, under.color);
      }
      if (under && under.image) {
        /* THE SAME GEOMETRY THE EDITORS AND THE EXPORT USE — one module, so a
         * photo cannot land in three places on three surfaces. The fallback is
         * the old centred cover, kept only for the case where the module did
         * not load: a drawing that renders slightly wrong beats a box that
         * renders nothing. */
        var iw = under.image.naturalWidth || size.w, ih = under.image.naturalHeight || size.h;
        var PF = global.SkriblPhotoFit;
        /* SAY SO RATHER THAN QUIETLY GUESS. The fallback below is the old
         * centred cover, and when the profile stage turned out not to load
         * this module the fallback rendered a cropped photo in silence -- a
         * fail-open guard written the same day three others were closed for
         * failing open. A host who omits the module now gets a warning naming
         * it; the templates in this tree are held to it by verify_library.py,
         * which reads the script tags rather than trusting this comment. */
        if (!PF && !global.__skriblPhotoFitWarned && global.console) {
          global.__skriblPhotoFitWarned = true;
          console.warn('skribl: lib/photofit.js is not loaded; a photo is centred and cropped, not fitted.');
        }
        /* Set around BOTH branches, so the fallback cannot quietly paint a
           photo at full strength while the module path fades it. Restored
           unconditionally: a filter or an alpha left on leaks into the ink
           drawn immediately after it, which is a far worse defect than the
           one this fixes. */
        ctx.globalAlpha = under.op;
        /* SOFTENED IN THE DRAWING'S OWN PIXELS, with no rim, by
         * lib/photoblur.js, which a post whose photo is softened waits for
         * (needs) before its first frame: the card's own drawing units, one
         * to a drawing pixel, whatever its size. The blur was this canvas's
         * pixels, so a card playing was softer or sharper than its picture at
         * rest. Without the module (a page that names none, or a fetch that
         * failed), as it was. */
        var PB = global.SkriblPhotoBlur;
        if (under.bl > 0 && !PB) ctx.filter = 'blur(' + under.bl + 'px)';
        if (PF) {
          var r = PF.rect(iw, ih, size.w, size.h,
                          { fit: under.fit, offX: under.offX,
                            offY: under.offY, zoom: under.zoom });
          if (PB) PB.paint(ctx, under.image, r, under.bl, 1, size.w, size.h);
          else ctx.drawImage(under.image, r.x, r.y, r.w, r.h);
        } else {
          var k = Math.max(size.w / iw, size.h / ih);
          var dw = iw * k, dh = ih * k;
          ctx.drawImage(under.image, (size.w - dw) / 2, (size.h - dh) / 2, dw, dh);
        }
        ctx.globalAlpha = 1;
        ctx.filter = 'none';
      }
    }

    /* What a copy is, and how one comes back: the compositor's ink layer when
     * there is one (the photo stays its base, which an eraser reveals), else
     * the whole canvas. */
    function seekSource() { return comp ? comp.dry : canvas; }
    function seekPut(copy) {
      clear();
      comp = makeCompositor(ctx, canvas, timeline, pixelRatio);
      if (comp) { comp.seed(copy); return; }
      ctx.save();
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(copy, 0, 0);
      ctx.restore();
    }
    /* The drawing as just `pts` on its ground, for a recolour's moment: into
     * the compositor's ink layer when there is one (the ground stays its
     * base, which an eraser reveals), else straight onto the canvas. */
    function recolorRepaint(pts, c) {
      if (!c) { clear(); paintStatic(ctx, pts, canvas, pixelRatio); return; }
      c.finish();
      var ink = doc.createElement('canvas');
      ink.width = canvas.width; ink.height = canvas.height;
      var ictx = ink.getContext('2d');
      ictx.__paper = ctx.__paper;
      ictx.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
      paintStatic(ictx, pts, ink, pixelRatio);
      var d = c.dry.getContext('2d');
      d.save(); d.setTransform(1, 0, 0, 1, 0, 0); d.clearRect(0, 0, c.dry.width, c.dry.height); d.restore();
      c.seed(ink);
      c.present();
    }
    /* Full repaint from zero. The incremental path below only appends, which is
     * what makes a replay cheap; anything that moves time backwards (seek,
     * loop, a resize) comes through here. */
    function render(at, full, jump) {
      if (!payload) return;
      if (racer) { racer.stop(); racer = null; }
      if (flipFrames) {
        var H = global.SkriblHold;
        /* THROUGH displayAt() WHEN PLAYING, because no instant of the live
         * clock supplies progress 1 while a drawing page is still current, and
         * that page must reach its complete recorded state before the clock
         * may leave it. `jump` is a SCRUB and only a scrub: someone dragging
         * the bar asked for that page and must get it, and passing no `last`
         * is how displayAt() is told there is nothing owed. A LOOP RESTART is
         * not a jump -- it is the clock coming round, and the page it leaves
         * is owed its last frame as any page turn is, which is why this cannot
         * key off `full`: the loop repaints fully too. See lib/holdtiming.js.
         *
         * THE END IS THE LAST PAGE, WHOLE. At exactly its length the clock
         * comes round to a Flip's first page (the plan wraps it), so a Flip
         * that played once and stopped, was taken to its end, or sat at rest
         * with no card showed its first page again: blank, where that page
         * draws itself. The editor's own replay ends on its last page whole
         * (app.js), and so does this. A forever loop has no end: its clock
         * stays inside its stretch. */
        var P = flipPlan, end = P && !P.forever && at >= totalMs ? P.slots.length - 1 : -1;
        var shown = end >= 0 ? { slot: end, index: P.slots[end], progress: 1 }
          : P ? H.displayAt(P, flipFrames, at, jump ? null : lastShown)
          : { index: Math.min(flipFrames.length - 1,
                              Math.floor(at / Math.max(1, totalMs) * flipFrames.length)),
              progress: 0 };
        lastShown = shown;
        var idx = shown.index;
        clear();
        /* THE PAGE UNDERNEATH: painted ONCE, offscreen, through the same
         * painter, then one drawImage a frame -- a card of thousands of points
         * is not repainted sixty times a second on a phone. It goes between
         * the photo and the page, so it is part of the base a page's eraser
         * reveals (makeCompositor), never ink it cuts. */
        if (underPage && idx >= underPage.from && idx <= underPage.to) {
          if (!underPageCv) {
            var fu = flipFrames[underPage.page];
            underPageCv = doc.createElement('canvas');
            underPageCv.width = canvas.width; underPageCv.height = canvas.height;
            var uctx = underPageCv.getContext('2d');
            uctx.__paper = ctx.__paper;
            uctx.setTransform(pixelRatio, 0, 0, pixelRatio, 0, 0);
            if (fu && fu.strokes && fu.strokes.length) {
              if (global.SkriblWatercolor) global.SkriblWatercolor.pageWater(uctx, fu.strokes, pageWo(), !!warming);
              paintStatic(uctx, fu.strokes, underPageCv, pixelRatio);
            }
          }
          ctx.save();
          ctx.setTransform(1, 0, 0, 1, 0, 0);
          ctx.drawImage(underPageCv, 0, 0);
          ctx.restore();
        }
        var fr = flipFrames[idx];
        var flipTip = null;
        if (fr && fr.strokes && fr.strokes.length) {
          /* A DRAWING PAGE REVEALS, and dueCount() owns how much — the same
           * answer the editor and the /s/ player get, from the same module, so
           * all three agree about what a viewer sees.
           *
           * BRANCH ON THE PAGE, NOT ON THE PROGRESS. displayAt() returns 0
           * for two different pages: a still one, which has no progress, and a
           * drawing one at the instant it starts. Testing `progress > 0` read
           * the first frame of every reveal as still and painted the FINISHED
           * picture, which then wiped and redrew from nothing — while the same
           * page revealed cleanly in the editor and in /s/. drawOf() is the
           * question actually being asked.
           *
           * DO NOT NAME A LOCAL `prog` IN HERE: that is the progress ELEMENT
           * of this closure (see below), and `var` is function-scoped, so a
           * local by that name shadows it for the whole of render() —
           * including the replay branch, which then threw on undefined.style
           * and was swallowed by the load path's catch as "Couldn't load this
           * Skribl". A flip-only edit broke every REPLAY post on the feed. */
          /* ITS PAINT (watercolor, step 2): a page's water under its ink, as
           * it rests, dried; a page that draws itself, its water following
           * the points shown (lib/watercolor.js pageWater, pageDraws). */
          var WC = global.SkriblWatercolor;
          if (H && H.drawOf(fr)) {
            var n = H.dueCount(fr, shown.progress);
            // at its last point it dries out, a frame at a time: at rest there, asked again
            if (WC && !WC.pageDraws(ctx, fr.strokes, n, pageWo(), !!warming) && state !== 'playing' && !pumping) { pumping = true; global.requestAnimationFrame(pumpPage); }
            if (n) paintStatic(ctx, fr.strokes.slice(0, n), canvas, pixelRatio);
            // and the dot rides it while it plays (the owner's C, after v328)
            if (state === 'playing' && n > 0 && n < fr.strokes.length) flipTip = fr.strokes[n - 1];
          } else {
            /* While its paint is worked out ahead (warming: the box shows
             * its picture, the canvas hidden), a page is not made here, at
             * once, in the tap; play waits, and the page is painted again. */
            if (WC) WC.pageWater(ctx, fr.strokes, pageWo(), !!warming);
            paintStatic(ctx, fr.strokes, canvas, pixelRatio);
          }
        }
        setNib(flipTip);
      } else {
        /* THE COMPOSITOR HAS TO OUTLIVE THE FRAME. The replay path is
         * incremental — it appends the points that have come due and leaves
         * the rest of the canvas alone, which is what makes it cheap — so a
         * compositor built per frame would re-seed its dry layer from the
         * visible canvas every time and bake the in-progress stroke on every
         * tick, which is the beading it exists to prevent. Built once per full
         * repaint, and `full` is exactly the set of things that move time
         * backwards: start, seek, loop, resize. */
        if (full) {
          /* FROM THE NEAREST COPY, NOT FROM ZERO (lib/seekcache.js, the v322
           * plan's step 3 for the editors and /s/<id>). A scrub may carry on
           * from where the canvas stands; anything else that repaints starts
           * from a copy at or before `at`, or from nothing as it always did. */
          var SC = global.SkriblSeekCache;
          // (Words shown whole take no copies: a song's paper is tall, and copying it seven times over was most of the wait for it. The first jump does.)
          if (SC && !seekCache && timeline.length && !(wrote && state === 'idle')) seekCache = SC.make(canvas, timeline, { source: seekSource, put: seekPut });
          var s = seekCache && seekCache.start(seekCache.indexAt(at), jump && drawn > 0 ? drawn : null, ctx);
          if (s) drawn = s.index;   // put() rebuilt the compositor if it restored a copy
          else { clear(); drawn = seekCache && timeline.turns ? global.SkriblHold.turnAt(timeline, seekCache.indexAt(at)) : 0; comp = makeCompositor(ctx, canvas, timeline, pixelRatio); }
          if (timeline.rc) timeline.rc.from(drawn);   // a recolour's run behind it carries on
          drewFrom = drawn;
          /* A FAR FIRST JUMP RACES THERE, a slice a frame, through the same
           * replayTo to the same points; the bar and the line say where it is
           * going at once (below). Only a jump: an idle poster, a resize or a
           * loop repaints at once, as it always did. */
          var to = jump && seekCache ? seekCache.indexAt(at) : 0;
          if (to && seekCache.far(drawn, to)) {
            racer = SC.race(drawn, to, function (i, j) {
              return (drawn = replayTo(ctx, timeline, i, j < to ? timeline[j - 1].playT : at, comp, seekCache));
            }, function () {}, landed);
          }
        }
        if (!racer) {
          drawn = replayTo(ctx, timeline, drawn, at, comp, seekCache);
          if (comp && drawn >= timeline.length) comp.finish();
          // At rest at its end, the water goes on drying a frame at a time.
          if (timeline.water && drawn >= timeline.length && !timeline.water.ended() && !pumping) { pumping = true; global.requestAnimationFrame(pumpWater); }
        }
        if (timeline.rc) timeline.rc.tick(at);
        setNib(state === 'playing' && drawn > 0 && drawn < timeline.length && !timeline[drawn].rest
               ? timeline[drawn - 1] : null);   // none while the finished drawing rests under its song
      }
      prog.style.width = (totalMs ? Math.min(1, at / totalMs) * 100 : 0) + '%';
      paintLine();
    }

    var pumping = false;
    // A Flip at rest on a page that drew itself: its paint goes on drying.
    function pumpPage() {
      pumping = false;
      if (!flipFrames || state === 'playing') return;
      if (state === 'idle') renderIdle(); else render(elapsed, true);
    }
    function pumpWater() {
      pumping = false;
      if (!timeline || !timeline.water || drawn < timeline.length || state === 'playing') return;
      timeline.water.end((global.performance ? global.performance.now() : Date.now()) + 8);
      if (comp) comp.present();
      if (!timeline.water.ended()) { pumping = true; global.requestAnimationFrame(pumpWater); }
    }

    function landed() {
      racer = null;
      if (queued) { queued = false; play(); }
    }
    /* What the box shows: playing, or paused. And its name says what a tap
     * does next: "Play this Skribl" while it played (after v326, the viewing
     * pages' review). */
    function look(on) {
      if (size) canvas.hidden = false;
      if (on) opens();
      el.classList.toggle('is-playing', on);
      el.classList.toggle('is-paused', !on);
      if (label && !failed) name(on);
    }

    /* THE WAITING LINE OPENS, once: the play button's words go (the line says
     * them now), and its room glides open from nothing to its own height,
     * measured, so the words may wrap in any font; then the height is the
     * line's own again. Under Reduce Motion only the fade is left
     * (inlineplayer.css), so the room is there before anything in it is
     * seen. */
    /* ...WORN FIRST, WHERE A PAGE HAS A LINE OF ITS OWN FOR IT (`dress`: lib/immersive.js, which
     * may have to wait for it a moment). */
    function opens(now) {
      if (waits) (me.dress || function (f) { f(); })(function () { if (waits) openLine(now); });
    }
    function openLine(now) {
      var s = line.style, c = line.classList, h;
      waits = false;
      if (says) { me.says = says = ''; playEl.removeChild(playEl.lastChild); mark('is-says', false); }
      if (now) { c.remove('is-waiting'); return; }      // (open already on the paper's other side, so the card is that tall: lib/twosides.js)
      /* Its own height, read with nothing holding it in before anything is
       * painted: not scrollHeight, which rounds and counts the tap areas that
       * reach past the line (a Flip's read 8px tall). It ends at the first of
       * the room or the fade, the fade alone under Reduce Motion. */
      s.height = 'auto'; h = line.getBoundingClientRect().height; s.height = '0px';
      c.add('is-opening'); c.remove('is-waiting'); void line.offsetWidth; s.height = h + 'px';
      line.addEventListener('transitionend', function end(e) {
        if (e.target == line && /^(height|opacity)$/.test(e.propertyName)) { line.removeEventListener('transitionend', end); s.height = ''; c.remove('is-opening'); }
      });
    }

    /* ---- the line ------------------------------------------------------- */

    function paintLine() {
      if (!scrubUI || waits && !lent) return;   // a line that waits is painted as it is first given its width (below, its observer)
      var f = frac();
      scrubUI.paint(f);
      if (global.SkriblScrub) global.SkriblScrub.sync(bar, f);
      /* The marks again when the scrubber's width or the marks changed (a
       * phone's line doubles what a desk's keeps apart). */
      if (!lent && marks.length + dots.length && bar.clientWidth !== markW) placeMarks();
    }

    /* MARKS ON THE LINE (docs/INTEGRATION.md, "Marks on the line"): a 5px dot
     * over the scrubber for each moment a host gives, WHERE THE LINE PUTS IT,
     * by the playhead's own mapping (where()), so a piece played with its
     * long pauses squeezed lines up as the playhead does. Dots that would
     * overlap are one, at their middle and their moments' middle, standing
     * for them all: data-n 1, 2, or 3 for three or more; never bigger, never a
     * number (the owner's "If it doubles someone it gets redder"). A dot keeps
     * its element while it stands for the same first moment, so a moment
     * added or taken away changes one dot (its colour glides); one that comes
     * fades in (inlineplayer.css, @starting-style) and one that goes fades
     * out. They take no taps (inlineplayer.css). */
    function placeMarks() {
      var W = markW = bar.clientWidth, g = [], was = {}, i, e;
      if (!layer) (layer = bar.appendChild(doc.createElement('span'))).className = 'skribl-inline-marks';
      dots.forEach(function (d) { was[d.k] = d.e; });
      marks.forEach(function (m) {
        var f = W && m && m.ms >= 0 ? where(m.ms) : null;
        if (f != null) g.push({ f: f, ms: +m.ms, n: +m.n || 1, k: +m.ms });
      });
      /* Left to right, each dot joins the one before when they would
       * overlap; the one they make is never further left than the first, so
       * it never comes back within reach of the dot before that. */
      g.sort(function (p, q) { return p.f - q.f; });
      dots = [];
      g.forEach(function (d) {
        var l = dots[dots.length - 1], n;
        if (l && (d.f - l.f) * W < 5) { n = l.n + d.n; l.f = (l.f * l.n + d.f * d.n) / n; l.ms = (l.ms * l.n + d.ms * d.n) / n; l.n = n; }
        else dots.push(d);
      });
      dots.forEach(function (d) {
        e = d.e = was[d.k] || layer.appendChild(doc.createElement('i'));
        delete was[d.k];
        e.style.left = d.f * 100 + '%';
        e.dataset.n = d.n > 2 ? 3 : d.n;
      });
      for (i in was) { e = was[i]; e.style.opacity = 0; setTimeout(e.remove.bind(e), 250); }
    }
    /* WHERE THE LINE PUTS A MOMENT, 0..1: once the drawing is here, the
     * playhead's own place for it (fracAt); before, a replay's moment over the
     * length the listing gave (its `line.play`, the same number). A Flip's
     * line has no such length (its pages say where its moments are, and they
     * come with the drawing), nor has a line the listing said nothing of:
     * null, and no dot until the drawing comes. */
    function where(ms) {
      return payload ? totalMs && fracAt(ms) : info && info.play > 0 ? Math.min(1, ms / info.play) : null;
    }
    /* THE PLAYHEAD REACHES A MARK, in normal play alone: each frame tells the
     * host of the dots it passed since the last, by a skribl:mark from the
     * dot (its ms and n), once a pass. A scrub, a seek or a jump never does:
     * play() starts the count where the clock is, and a frame that comes more
     * than a quarter of a second after the last (a page put away and back)
     * starts it again without telling. */
    function reach(t) {
      var w = now();
      if (w - markWall < 250) dots.forEach(function (d) {
        if (d.ms > markAt && d.ms <= t) d.e.dispatchEvent(new CustomEvent('skribl:mark', { bubbles: true, detail: { ms: d.ms, n: d.n } }));
      });
      markWall = w;
      markAt = Math.max(markAt, t);
    }

    function curMs() { return state === 'playing' ? elapsed + segElapsed() : elapsed; }

    /* WHERE THE REPLAY IS, 0..1, as the scrubber shows it. A replay is its
     * clock over its length. A FLIP IS ITS PAGES: one equal segment each, the
     * playhead moving through a page's segment as that page's time passes,
     * because a page is what a viewer aims at and a held page or a long
     * drawing page would otherwise squeeze the rest to slivers. A forever
     * loop's clock wraps inside its stretch (lib/holdtiming.js), so its
     * playhead circles those pages and never goes back to page 1. fracAt(t)
     * is the same for any moment on the clock: a mark's place (where()). */
    function frac() { return payload && totalMs ? fracAt(curMs()) : 0; }
    function fracAt(t) {
      if (!flipFrames || !flipPlan) return Math.max(0, Math.min(1, t / totalMs));
      var P = flipPlan, n = flipFrames.length;
      if (P.forever && t >= P.introMs) t = P.introMs + ((t - P.introMs) % P.stretchMs);
      else if (t >= P.cycle) return 1;
      var lo = 0, hi = P.slots.length - 1;
      while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (P.starts[mid] <= t) lo = mid; else hi = mid - 1; }
      var i = P.slots[lo] | 0;
      return Math.max(0, Math.min(1, (i + Math.min(1, (t - P.starts[lo]) / (P.ms[i] || 1))) / n));
    }

    /* ...and back: a place on the scrubber -> the clock. A Flip's page plays
     * from its first slot; a page a forever loop never reaches lands on the
     * last one that plays. */
    function msAt(f) {
      f = Math.max(0, Math.min(1, f));
      if (!flipFrames || !flipPlan) return f * totalMs;
      var P = flipPlan, n = flipFrames.length, pg = Math.min(n - 1, Math.floor(f * n));
      var s = P.slots.indexOf(pg), into = f * n - pg;
      if (s < 0) { for (s = P.slots.length - 1; s > 0 && P.slots[s] > pg; s--); into = 1; }
      return Math.min(P.starts[s] + into * (P.ms[P.slots[s]] || 0), Math.max(0, totalMs - 1));
    }

    /* A DRAG ON THE SCRUBBER: hold the replay, show each place asked for,
     * carry on from the last one if it was playing. The drawing may not be
     * here yet -- a viewer can grab the line of a post nobody has played --
     * so the first touch asks for it and the last place is shown when it
     * comes. A poster gives way to the canvas as soon as there is a place. */
    function scrubStart() {
      held = state === 'playing' || queued;
      if (held) pause();
      if (!payload) load().then(function (p) { if (p && pendingF != null) scrubTo(pendingF); });
    }
    function scrubTo(f) {
      if (!payload) { pendingF = f; return; }
      pendingF = null;
      unwrap(1);
      giftOff();
      if (state === 'playing') pause();
      if (state === 'idle') { state = 'paused'; el.classList.add('is-paused'); }
      elapsed = msAt(f); lap = 0;
      render(elapsed, true, true);
    }
    function scrubEnd() {
      if (held) { held = false; play(); }
    }

    /* A FLIP'S PAGES IN THE SCRUBBER, equal widths: a page is what a viewer
     * aims at, and a held page or a long drawing page would otherwise squeeze
     * the rest to slivers. Played pages are solid, the one on screen fills to
     * the playhead, the rest are faded like unplayed columns. Painted here,
     * through lib/replayline.js's `draw` hook, so the Pad and /s/<id> do not
     * carry it. A replay answers false and gets the module's columns. */
    function pageCount() { return flipFrames ? flipFrames.length : payload ? 0 : pagesN; }
    function drawPages(x, f, W, H, dpr) {
      var n = pageCount();
      if (!n) return false;
      var at = f * W, g = Math.min(3 * dpr, W / n * 0.25), sw = (W - g * (n - 1)) / n,
          h = Math.round(H * 0.44), y = (H - h) / 2, r = Math.min(3 * dpr, sw / 2, h / 2);
      function seg(sx, a) {
        x.globalAlpha = a;
        x.beginPath();
        if (x.roundRect) x.roundRect(sx, y, sw, h, r); else x.rect(sx, y, sw, h);
        x.fill();
      }
      for (var p = 0; p < n; p++) {
        var sx = p * (sw + g), fill = Math.max(0, Math.min(sw, at - sx));
        seg(sx, 0.36);
        if (fill > 0) { x.save(); x.beginPath(); x.rect(sx, 0, fill, H); x.clip(); seg(sx, 1); x.restore(); }
      }
    }

    function pick(c) {
      choice = c; picked = true;
      applyRate(c === 'fit' ? Math.max(1, (payload ? totalMs : info && info.play || 0) / 30000) : +c || 1);
    }

    /* The nib rides in the BOX's coordinate space while the point is in the
     * DRAWING's, and the canvas is letterboxed between them, so this maps
     * through the live rects rather than assuming they are the same box.
     * Getting it wrong puts the pen next to the line instead of on it.
     *
     * AND THE CANVAS ELEMENT IS NOT ALWAYS THE DRAWING. Two sizing models:
     *
     *   tile       width/height auto under max-width/max-height 100%, so the
     *              ELEMENT box is exactly the drawing and a rect is enough.
     *   immersive  width/height 100% with `object-fit: contain`, so the element
     *              box is the whole container and the bitmap is letterboxed
     *              INSIDE it. getBoundingClientRect() reports the container.
     *
     * Read the element box in immersive and the nib is mapped across the whole
     * screen while the line is drawn across the smaller contained box, so it
     * sits up and to the left of its own stroke. `object-fit` has to stay:
     * max-width only ever SHRINKS a canvas and full screen needs it to grow.
     * So derive the CONTENT box instead -- the same arithmetic `contain` does.
     * It reduces to the element box in tile mode (equal scales, zero offsets),
     * so one mapping serves both and a third sizing model cannot break it. */
    /* THE NIB IS A SIZE IN THE PEN. A fixed 8px of CSS is a boulder on an 84px
     * library thumb and a speck on a 1280px full screen; scaling it by the
     * drawing's scale alone makes a ball in full screen. A nib is the tip of a
     * pen, so its size is the PEN's size rendered: `p.size * s` is exactly how
     * wide the stroke it is drawing comes out on this screen, and a little over
     * that is a tip leading its own line. It answers to the scale (a thumb
     * renders the stroke small, so the bead is small) and to the pen, and it
     * cannot be out of proportion with the line it is making because it is
     * DEFINED against that line.
     *
     * THE CLAMP IS A GUARD, NOT A RANGE. A ceiling low enough to be a range
     * catches ordinary big pens -- a 22px pen renders 32px wide in full screen
     * -- and hands back a bead SMALLER than its own stroke, which is the rule
     * broken by the thing protecting it. A rule defined against the stroke does
     * not need protecting from big strokes. The floor is what earns its place:
     * a hairline on an 84px thumb renders under two pixels, and a two-pixel dot
     * is dirt on the screen. The ceiling is only so a pathological payload
     * cannot paint the whole card.
     *
     * Applied only when it MOVES: this runs on every frame of every replay and
     * the pen changes at a stroke boundary, not at a frame. */
    var nibAt = -1;
    function nibSize(w) {
      if (w === nibAt) return;
      nibAt = w;
      nib.style.setProperty('--nb', Math.max(4, Math.min(64, 1.4 * w)) + 'px');
    }

    function setNib(p) {
      var st = nib.style;
      if (!p) { st.opacity = '0'; return; }
      var cr = canvas.getBoundingClientRect(), br = el.getBoundingClientRect();
      if (!cr.width || !cr.height) { st.opacity = '0'; return; }
      var s = Math.min(cr.width / size.w, cr.height / size.h);
      nibSize((p.size || 8) * s);
      /* THE NIB TAKES THE INK IT IS LAYING DOWN. A white dot whatever colour
       * the pen is reads as a cursor hovering over the drawing rather than as
       * the pen making it, and the shared-link player has tinted its bead since
       * it was written (app.js's nibRGB).
       *
       * The colour goes in raw and the SHEET handles the awkward part: a stroke
       * may carry alpha, and a half-transparent bead over a dark canvas is
       * barely there. inlineplayer.css lays the ink over an opaque white base,
       * so a faint pen gives a pale nib rather than a ghost -- the same intent
       * as the other player's alpha strip, without a colour parser in a file a
       * host pays for by the byte.
       *
       * AND THE INK NEEDS SEPARATING FROM ITSELF. A tip the colour of the
       * stroke under it disappears into that stroke and reads as a slightly
       * thicker bit of line. A hard two-tone hairline separates them and looks
       * like a cursor doing it; a BLURRED halo of the same ink adds light over
       * the stroke instead of drawing a line across it, so the tip is the
       * brightest point on its own line and nothing foreign was introduced to
       * make it so.
       *
       * AND IT HAS TO BLOOM PAST THE STROKE TO DO ANY OF THAT. 6px of blur at
       * 55% on a 12px stroke of the same colour is invisible -- rendered and
       * looked at, not reasoned about. 8px of blur and 3px of spread at 90%
       * puts the glow's edge outside the line it is ending. Below that it is
       * not a glow, it is the stroke.
       *
       * Erasing keeps the neutral bead: there is no ink to take. */
      st.setProperty('--nib-c', (!p.erase && p.color) || '#fff');
      st.left = cr.left - br.left + (cr.width - size.w * s) / 2 + p.x * s + 'px';
      st.top = cr.top - br.top + (cr.height - size.h * s) / 2 + p.y * s + 'px';
      st.opacity = '1';
    }

    /* ---- audio ---------------------------------------------------------- */

    function ensureCtx() {
      if (audioCtx) return audioCtx;
      var AC = global.AudioContext || global.webkitAudioContext;
      if (!AC) return null;
      try { audioCtx = new AC(); } catch (e) { audioCtx = null; }
      return audioCtx;
    }

    function startAudio() {
      if (!music || !music.data) return;
      var ac = ensureCtx();
      if (!ac) return;
      if (ac.state === 'suspended' && ac.resume) ac.resume();
      if (!buffer) {
        if (decoding) return;
        decoding = true;
        global.fetch(music.data)
          .then(function (r) { return r.arrayBuffer(); })
          .then(function (ab) { return ac.decodeAudioData(ab); })
          .then(function (b) {
            decoding = false;
            buffer = b;
            if (state === 'playing') startAudio(); else if (state === 'idle') shed();
          })
          /* A Skribl whose audio will not decode still plays. Silence is a
           * degradation; a dead box is a bug. */
          .catch(function () { decoding = false; });
        return;
      }
      // Held for the gift's tune: it begins at the hand over (unwrap).
      if (musicAt && now() < musicAt) {
        if (!musicT) musicT = global.setTimeout(function () { musicT = 0; if (state === 'playing') startAudio(); }, musicAt - now());
        return;
      }
      stopAudio();
      /* loop = true on the buffer source, NOT <audio loop>: the posted clip IS
       * the loop (editor_post.js bakes the trim and folds the crossfade in at
       * post time), and a media element's loop leaves an audible gap at the
       * join that the whole seam assertion in verify_audio.py exists to keep
       * out. The clip is at its source rate and the context is at the device
       * rate, so decodeAudioData may resample — see the 22.05 kHz note in
       * lib/postedaudio.js for why that matters and why the clip is not
       * downsampled before it gets here. */
      srcNode = ac.createBufferSource();
      srcNode.buffer = buffer;
      srcNode.loop = true;
      /* THE SONG KEEPS UP BETWEEN HALF AND DOUBLE (lib/replayline.js
       * songRate, the Pad's rule): pitched with the drawing up to 2x, so a
       * take stays in step, and at its own speed past that, where a pitched
       * song "just sounds like a weird constant noise" (the owner, after the
       * desk test). One playback's rate; the stored clip is untouched. */
      var sr = RL ? RL.songRate(rate, songPick) : rate;
      try { srcNode.playbackRate.value = sr; } catch (e) {}
      gainNode = fadeIn(ac, srcNode, ac.destination, soundOn() ? 1 : 0);
      if (musicXf && global.SkriblGiftTune) { global.SkriblGiftTune.rise(gainNode, musicXf); musicXf = 0; }   // as the tune falls
      /* Where the drawing is, not the clip's top: after a pause, a new speed
       * or a song decoded after Play, the song carries on in step. At its own
       * speed it is where it would be had it played from the start at that
       * speed, as the Pad's is. */
      var D = buffer.duration;
      /* A WHOLE SONG, or a piece of one, is a stretch of its file, and one
       * kept small begins a little way in (lib/holdtiming.js songAt); a loop
       * is the whole of its clip. */
      var ts = music.trimStart || 0, L = music.trimEnd - ts, A = 0;
      if (L > 0 && D - L > 0.05) {
        srcNode.loopStart = A = ts + (global.SkriblHold ? global.SkriblHold.songAt(buffer) : 0);
        srcNode.loopEnd = A + (D = L);
      }
      var from = lap + elapsed + (state === 'playing' ? segElapsed() : 0);
      srcNode.start(gainNode.at, A + (D > 0 ? (from / rate * sr / 1000 + LEAD * sr) % D : 0));
      // The drawing keeps the song's time only while the two share a pace.
      if (songClk && sr === rate) songClk.began(ac, from, rate, gainNode.at - LEAD);
      led = sr === rate;
    }

    /* A WHOLE SONG IS LET GO WHEN ITS POST GOES BACK TO REST: decoded, three
     * and a half minutes are 80 MB, and a feed of them all held is a phone's
     * page gone. Played again, it is read again. */
    function shed() { if (buffer && buffer.duration > 45) buffer = null; }

    function stopAudio() {
      if (srcNode) fadeOut(srcNode, gainNode);
      srcNode = gainNode = null; led = false;
      if (songClk) songClk.ended();
    }

    /* A state class goes on the box AND the line, which holds the controls
     * the class styles now (v322). */
    function mark(c, on) {
      el.classList.toggle(c, on);
      if (line) line.classList.toggle(c, on);
    }

    function applyLoop() {
      mark('is-noloop', !looping);
      if (!loopBtn) return;
      loopBtn.setAttribute('aria-pressed', looping ? 'true' : 'false');
      loopBtn.setAttribute('aria-label', looping ? 'Stop repeating' : 'Repeat');
      loopBtn.title = looping ? 'Repeating' : 'Plays once';
    }

    function setLooping(on) {
      looping = !!on;
      loopSet = true;
      applyLoop();
      /* Turning it back ON while the replay is sitting finished starts it
       * again — otherwise the button appears to do nothing until the next tap,
       * which reads as broken. */
      if (looping && state !== 'playing' && elapsed >= totalMs && totalMs) {
        elapsed = lap = 0;
        play();
      }
    }

    function applySound() {
      var on = soundOn();
      mark('is-muted', !on);
      if (muteBtn) {
        muteBtn.setAttribute('aria-pressed', on ? 'false' : 'true');
        muteBtn.setAttribute('aria-label', on ? 'Mute' : 'Unmute');
        muteBtn.title = on ? 'Sound is on' : 'Sound is off';
      }
      if (gainNode) glide(gainNode.context, gainNode.gain, on ? 1 : 0);
      if (gift) gift.mute(!on);
    }

    /* ---- transport ------------------------------------------------------ */

    /* THE VIEWER'S SPEED, and only the CLOCK is scaled -- the stored `t` values
     * are the artifact and are never touched, so watching slowly cannot rewrite
     * the timing somebody drew. Everything downstream (the flip hold table, the
     * stroke timeline, the progress fraction) keeps working off the scaled
     * elapsed without knowing a rate exists, which is the same shape app.js
     * uses for the Pad's preview and for /s/.
     *
     * Per PLAYER, not per page: a feed scrolls past twenty of these and a rate
     * chosen on one is not a statement about the next. The speeds are in the
     * line under a post (lib/replayline.js), and in the band a host builds
     * from it (lib/fullbar.js). */
    function segElapsed() { return (now() - t0) * rate; }

    /* Whether a Flip's song ends in the pass that is ending: with no whole
     * song, every pass is the last. */
    function songDone() { return !thru || Math.floor((lap + totalMs * 1.01) / thru) > Math.floor((lap + totalMs * 0.01) / thru); }

    function frame() {
      var at = elapsed + segElapsed();
      if (songClk) { var t = songClk.at(lap + at) - lap; elapsed += t - at; at = t; }
      /* One that follows its music ends as the song comes round, and a whole
       * song ends where it ends: on its last beat, and not a moment into its
       * first. */
      var end = thru && Math.ceil((lap + at) / thru) * thru;
      if (end && led && !looping && !srcNode.over && end - lap - at < 500 * rate) fadeOut(srcNode, gainNode, songClk.when(end)), srcNode.over = 1;
      /* THE BRUSH WAITS FOR THE PAINT (lib/watercolor.js hold, X3), unless
       * the drawing's song keeps the clock. */
      if (!led && timeline && timeline.water) { var hw = global.SkriblWatercolor.hold(timeline, at, rate); if (hw < at) { t0 += (at - hw) / rate; at = hw; } }
      /* The marks this frame passed, up to the end of a pass; a pass that
       * comes round goes on from its start (its stretch's, for a forever
       * loop), as the playhead does. */
      reach(Math.min(at, totalMs));
      /* A FOREVER loop never ends and never starts over: past one pass the
       * clock wraps inside the stretch, whatever this post's loop switch says
       * (the stretch is meant to keep going for as long as it is on screen). */
      if (flipPlan && flipPlan.forever && at >= totalMs) {
        elapsed = flipPlan.introMs + ((at - flipPlan.introMs) % flipPlan.stretchMs);
        lap += at - elapsed;
        t0 = now();
        render(elapsed, false);
        markAt = flipPlan.introMs - 1e-9;
        reach(elapsed);
        raf = global.requestAnimationFrame(frame);
        return;
      }
      if (at >= totalMs) {
        /* Neither kind repeats unless asked to, since Nov 15 (the owner:
         * "Start with it off by default"): the replay rests on the finished
         * drawing (a Flip on its last page), and the post's ⟲ repeats it. */
        if (!looping && songDone()) {
          render(totalMs, false);
          /* WHEN THE DRAWING STOPS, THE MUSIC STOPS. pause() takes the audio
           * down with the replay — one call, so the two cannot come apart —
           * and that coupling is the whole point of routing the end of a
           * non-looping replay through it rather than just cancelling the rAF.
           * A loop still playing under a drawing that has finished is a post
           * that will not shut up, which is worse than one that never started.
           * The gift's tune is the wrap's and not the drawing's music: it plays
           * on to its own end (answer 9), quiet once scrolled past (hush).
           */
          var g = gift; gift = null;
          pause();
          gift = g;
          /* Settled at the END, not back at the start: someone who asked it not
           * to loop wants to look at the finished drawing. pause() computes
           * elapsed from the clock, so pin it after. */
          elapsed = totalMs;
          /* AND SAYS SO (Nov 19, for the Skribl site's Draw back, which rises
           * when a replay ends): `skribl:ended` from the box, bubbling, once a
           * replay that does not repeat comes to its end. */
          el.dispatchEvent(new CustomEvent('skribl:ended',{bubbles:true,detail:{id:id}}));
          return;
        }
        /* Again from what this frame came late by: from zero, each pass lost
         * up to a frame while the song played on, and a Flip slid off its song
         * by about 12ms a second. */
        elapsed = (at - totalMs) % totalMs;
        lap += at - elapsed;
        t0 = now();
        if (srcNode && srcNode.over) startAudio();   // asked to repeat after its song was told to end
        render(elapsed, true);
        markAt = -1;
        reach(elapsed);
        raf = global.requestAnimationFrame(frame);
        return;
      }
      render(at, false);
      raf = global.requestAnimationFrame(frame);
    }

    /* `me.off`: ITS WORDS ARE UP, or on their way there or back (lib/twosides.js):
     * a tap on the paper, a key, a full screen's Play or a drag starts nothing
     * under them. (Dec 31: it drew itself there, with its sound, and its maker's
     * name was gone until it was done.) */
    function play() {
      if (failed === 'retry') unfail();
      if (failed || me.off) return;
      /* THE SCREEN STAYS ON WHILE IT PLAYS, asked for in the tap itself, the
       * drawing here or not: an iPhone gives it to a tap (lib/awake.js, which
       * asks for whatever plays already if it comes later than this). Not for
       * an AMBIENT one (below), which nobody asked to watch. */
      if (!me.ambient && global.SkriblAwake) global.SkriblAwake(me);
      if (!payload || handed) {
        want();                           // its tune's bytes beside its drawing's
        load().then(function (p) { if (p) play(); });
        return;
      }
      if (state === 'playing') return;
      if (elapsed >= totalMs && totalMs) giftOff();   // Watch again: the drawing's music only
      /* A WRAPPED BOX OPENS FIRST: the paper starts to come off, the box
       * says it plays, and the drawing begins a third of the way in (the
       * lead unwrap() answers). A tap meanwhile begins it at once. */
      var l = unwrap();
      if (l) { look(true); global.setTimeout(play, l); return; }
      /* One post plays at a time. An AMBIENT player (How it works' silent
       * examples, attach(el, p, { ambient: true })) is outside that rule both
       * ways: it stops nothing when it starts, and a post starting does not
       * stop it, so a panel of examples can loop together. NOR IS THE OTHER
       * SIDE OF ITS OWN PAPER another post (`back`, lib/twosides.js): a drawing
       * turned over waits where it was. */
      if (!me.ambient) for (var i = 0; i < players.length; i++) if (players[i] !== me && players[i] !== me.back && !players[i].ambient) players[i].settle();
      /* Mid-race the drawing is not where it was pointed yet, and the first
       * frame would draw the rest of the way at once: the freeze the race is
       * there to avoid. The box says it plays now, the sound is unlocked now,
       * inside the tap, and landed() comes back here. */
      if (racer || warming) {
        queued = true;
        if (state === 'idle') state = 'paused';
        look(true);
        if (music) { var ac = ensureCtx(); if (ac && ac.resume) ac.resume(); }
        return;
      }
      if (elapsed >= totalMs) elapsed = lap = 0;
      /* Always a full repaint from zero when starting at zero — posterless, the
       * canvas is currently holding the FINISHED drawing (renderIdle), and the
       * incremental path only ever appends. */
      if (elapsed === 0) render(0, true);
      state = 'playing';
      look(true);
      /* The marks count from here: where a scrub, a seek or a pause left the
       * clock, nothing behind it; from the very start, a mark at 0 too. */
      markAt = elapsed || -1;
      markWall = t0 = now();
      raf = global.requestAnimationFrame(frame);
      startAudio();
    }

    /* THE PAPER COMES OFF, ONCE (a wrapped box: lib/wrapopen.js's
     * me.opening), the artist's way, or in a moment for a scrub (q), and
     * answers how long the drawing waits. The box is then open for good on
     * this page, as the link page is (answer 6, "once open, it stays open"):
     * its picture, which wears the paper, goes, so at rest it is the
     * finished drawing, as a box with no picture is, and Play is Play. */
    function unwrap(q) {
      var o = me.opening;
      if (!o) return 0;
      if (poster) poster.remove();
      me.opening = poster = null;
      hasPoster = false;
      el.classList.remove('is-wrapped');
      sealed = false;
      if (label) { label = label.replace(/^Open/, 'Play'); name(); }
      var l = o(q, payload.wrap);
      /* ITS TUNE (lib/gifttune.js), from the tap that opened it, the sound
       * on: the drawing's music waits for the hand over and rises as the
       * tune falls. The sound off, it is not asked for at all (want()). */
      if (!q && giftSrc && soundOn() && global.SkriblGiftTune) {
        gift = global.SkriblGiftTune.start({ ctx: ensureCtx(), src: giftSrc, on: true, music: !!music,
          ms: o.took || 0,   // how long the paper takes from here (lib/wrapopen.js; a pulled one, the rest of its way)
          fade: payload.wrap && payload.wrap.paper ? payload.wrap.paper.fade : null });
        if (gift && gift.at) { musicAt = gift.at; musicXf = gift.xf; }
      }
      return l;
    }

    function pause() {
      if (queued) { queued = false; look(false); }
      if (state !== 'playing') return;
      elapsed += segElapsed();
      if (raf) global.cancelAnimationFrame(raf);
      raf = null;
      state = 'paused';
      look(false);
      setNib(null);
      stopAudio();
      giftOff();
    }

    /* ITS TUNE'S BYTES BEFORE THE TAP, the sound on: asked for once the box
     * is in view (the observer, below), as its tap fetches its drawing, and
     * when its sound is switched on. Asked for in the tap that opened it, a
     * phone's connection brought them after the hand over, and the tune did
     * not play (lib/gifttune.js). The module asks once a page. */
    function want() {
      if (giftSrc && soundOn()) giftLoad.then(function () { if (global.SkriblGiftTune) global.SkriblGiftTune.ask(giftSrc); });
    }

    /* A pause, a scrub, a settle or Watch again: the tune is over, and the
     * drawing's music is its own again, held for nothing. */
    function giftOff() {
      if (gift) gift.stop();
      gift = null;
      musicAt = musicXf = 0;
      if (musicT) { global.clearTimeout(musicT); musicT = 0; }
    }

    /* Settle is not pause: a post the viewer scrolled past, or one displaced by
     * another, goes back to being a post — poster showing, progress at zero —
     * rather than sitting frozen mid-stroke behind a play button. */
    function settle() {
      giftOff();
      if (state === 'idle') return;
      pause();
      shed();
      state = 'idle';
      elapsed = lap = 0;
      el.classList.remove('is-paused');
      prog.style.width = '0';
      /* Back to rest, the card on top: the canvas at time zero is the blank
       * page (the owner's iPhone: "scrolled out of sight then come back and
       * blank screen"). look() brings it back on the next play. */
      if (hasPoster) canvas.hidden = true;
      if (timeline && timeline.water && timeline.water.sleep) timeline.water.sleep();
      if (payload) renderIdle();
    }

    el.addEventListener('click', function (e) {
      /* A tap on the player is the player's. skribls.net makes a whole post a
         link (article[data-href]) and exempts only a, button, video, audio and
         .video-embed; this box is a div, so the tap started playback and then
         navigated to the post page (v316, the real profile page). */
      e.stopPropagation();
      if (muteBtn && muteBtn.contains(e.target)) return;
      me.toggle();
    });

    el.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ' && e.key !== 'Spacebar') return;
      e.preventDefault();                 /* Space scrolls the feed otherwise */
      me.toggle();
    });

    if (muteBtn) {
      muteBtn.addEventListener('click', function (e) {
        e.stopPropagation();              /* not a play/pause tap */
        setSoundOn(!soundOn());
        want();
      });
    }

    if (loopBtn) {
      loopBtn.addEventListener('click', function (e) {
        e.stopPropagation();              /* not a play/pause tap */
        setLooping(!looping);
      });
    }

    /* THE DRAWING'S SHAPE, if the page knows it (v309). Absent -- an old row,
     * a payload with no canvasSize, a host that has not passed it through --
     * the box stays 16:9 and the stylesheet's band crop stands. A POST (the
     * box with a line) TAKES THAT SHAPE (v322): no bars beside the drawing,
     * and the poster's drawing fills it. The macro writes the same when it
     * is given the size; a page that clones it fills the size in after.
     * me.shape(on) switches later, framing the poster again (gallery.js);
     * me.shape(on, w, h) names the size first: a post box's preview, from
     * adopt(), which always has one (logicalSize). */
    var pw = +el.getAttribute('data-skribl-w');
    var ph = +el.getAttribute('data-skribl-h');
    me.shape = function (on, w, h) {
      if (w) { pw = w; ph = h; }
      var s = el.style, ok = pw > 0 && ph > 0;
      on = !!on && ok;
      s.aspectRatio = on ? pw + '/' + ph : '';
      s.setProperty('--skribl-ar', on ? (pw / ph).toFixed(5) : '');
      el.classList.toggle('is-shaped', on);
      if (poster && ok) fitPoster(poster, pw, ph, on ? pw / ph : 0);
    };
    /* A post whose card 404s (a store that lost the thumbnail, a host without
     * the card route) must not show a broken-image glyph in the feed. */
    if (poster) poster.addEventListener('error', function () { poster.hidden = true; });
    me.shape(line);

    /* THE LINE, built once its module is here. Before the drawing arrives it
     * says what the listing said (`line` and `pages`) and shows the stored
     * shape; after, it reads the drawing, and keeps the stored shape so the
     * bars under the thumb do not change at the first tap. */
    try { info = JSON.parse(el.getAttribute('data-skribl-line') || 'null'); } catch (e) { info = null; }
    if (!info || typeof info !== 'object') info = null;
    wrote = info && info.wrote;      // a drawing's own words, its Bloob (lib/twosides.js)
    /* A PAPER THAT PLAYS THE GIFT'S TUNE: its module now, the tune's own
     * bytes once the box is in view with the sound on (want()); and a sound
     * switch on its box, music of its own or none, since the tune is sound
     * (is-silent, below). */
    try {
      var gw = JSON.parse(el.getAttribute('data-skribl-wrap') || 'null');
      if (gw && gw.tune === true && gw.gift && gw.src) { giftSrc = gw.src + '/tune'; giftLoad = need(gw.gift); }
    } catch (e) {}
    /* No line under it (the Gallery's cards), or one that waits: the play
     * button says it, and so does its name, which the words in the pill are
     * not part of. */
    /* A HOST'S OWN NUMBERS FOR A DRAWING OF SEVERAL HANDS (the Skribl site's
     * draw-backs: the first hand's part plays squeezed there, so the drawing's
     * own "drawn in" is not how long it took). The line a host hands over may
     * carry `parts`, each hand's drawing time in the order they play, with
     * `drawn` their sum, `people` how many people they are, and `by`, who
     * they are. The line under it then says "Drawn in 15 sec + 5 sec" (past
     * three parts, the sum and how many people; of one alone, which answers
     * somebody's words, its own time) and the play button "Ana +
     * Theo · 20 sec". Without them, everything as it was. `by` is a host's
     * words: text, never markup. */
    var brief = RL && info && !(info.pages > 1) && info.drawn > 0 ? RL.words(info.drawn) : '';
    var ps = brief && Array.isArray(info.parts) ? info.parts : [];
    var hands = wrote ? brief : ps.length > 3 ? brief + (info.people > 1 ? ' by ' + info.people + ' people' : '') : ps[0] ? ps.map(RL.words).join(' + ') : '';
    var says = (!line || waits) && RL && info && playEl && (info.pages > 1 ? info.pages + ' pages' : brief ? (info.by ? info.by + ' \u00b7 ' : 'drawn in ') + brief : '');
    /* OVER 3 WEEKS (the Studio's sittings, Dec 12): made across days, it
     * says so after its time, and a Flip after its pages (M4, Dec 19), which
     * are what is said alone where they do not fit, as a Pad's time is
     * (a Flip has no `brief`). */
    var bare = brief || says;
    var made = says && !info.by && RL.madeOver ? RL.madeOver(info.over) : '';
    if (made) says += ', ' + made;
    // (Words in front say what a press does with them, until they are here: bare. Then it is the drawing's time, in the glass of its own ground, once the button is gone from over them.)
    var its = [says, bare], first = info && playEl && info.says;
    if (first) says = bare = first;
    function tell() {
      if (first) setTimeout(function () {
        if (says !== first) return;      // (its line has opened, and says it)
        says = its[0]; bare = its[1]; me.says = says && its;
        if (says) { fitSays(); tone(); } else { playEl.removeChild(playEl.lastChild); mark('is-says', false); }
      }, 240);
    }
    /* ...and a wrapped box's Open tag says them too (W7: lib/wrapopen.js
     * card()), or the time alone where they do not fit. */
    me.says = says && [says, bare];
    if (says) {
      playEl.appendChild(document.createElement('span')).textContent = says;
      mark('is-says', true);
      label = label || 'Play this Skribl';
      me.shared = !!(info.by || (info.parts && info.parts.length));      // (of several hands: the server leaves the time to its host's line)
      name();
      /* Fitted as its box is first laid out (an observer is told before that
       * frame is painted), all of a page's together: each fitted as it was
       * attached laid the whole page out again, once a player. */
      if (global.ResizeObserver) new global.ResizeObserver(fitSays).observe(playEl.parentNode); else fitSays();
      if (far) later(tone); else tone();
    }
    /* CENTRED ON THE DRAWING'S FOOT AND ALWAYS INSIDE IT (the owner's pick A
     * after v326): it sat in the lower-left corner, and on a drawing about its
     * own width it ran past the right edge, so it read as centred and the
     * drawing as shifted, and on a light page its words sat on the card. A
     * drawing too narrow for the words keeps the time, measured on the real
     * pill so it follows the fonts. */
    function fitSays() {
      if (!says) return;
      var sp = playEl.lastChild, w = playEl.parentNode.clientWidth - 24;
      if (w <= 0) return;
      if (sp.textContent !== says) sp.textContent = says;   // the same words written again are a layout again
      if (playEl.offsetWidth > w && bare) sp.textContent = bare;
    }
    /* THE PILL IS GLASS, dark or light by the drawing under it (the owner's
     * pick D after v324), read where it sits, the middle of the drawing's
     * foot, off the card already on screen. And its words read there (after
     * v326): the glass that matches, unless its words would fall under 4.5:1
     * on what is under them and the other glass reads better. A mid-green
     * drawing took the dark glass at 3.7:1. The samples are blocks about the
     * glass's own blur, which smooths a little less than they do, so the
     * line is 5 for the 4.5 (a skull's beard read 4.8 here and 4.1 on the
     * screen). A card that cannot be read (another origin's, say) keeps the
     * light glass. */
    function tone() {
      if (!poster && !first) return;
      if (poster && !poster.naturalWidth) { poster.addEventListener('load', function () { if (far) later(tone); else tone(); }, { once: true }); return; }
      var px = readCard(0.2, 0.78, 0.6, 0.22, 8, 4), L = 0, dk = 99, lt = 99, j, g;
      if (!px) return;   // tainted or unreadable: the light glass
      for (j = 0; j < px.length; j += 4) {
        L += 0.2126 * px[j] + 0.7152 * px[j + 1] + 0.0722 * px[j + 2];
        g = lum(px, j, 0.14); dk = Math.min(dk, 1.05 / (g + 0.05));   // white on the dark glass
        g = lum(px, j, 0.68); lt = Math.min(lt, (g + 0.05) / 0.1);    // #3a24a8 on the light glass
      }
      var dark = L / 32 < 115;
      if ((dark ? dk : lt) < 5 && (dark ? lt : dk) > (dark ? dk : lt)) dark = !dark;
      mark('is-says-dark', dark);
    }
    /* The luminance of a sample under glass of white at alpha a (WCAG). */
    function lum(px, j, a) {
      var s = 0, w = [0.2126, 0.7152, 0.0722];
      for (var i = 0; i < 3; i++) {
        var c = (px[j + i] * (1 - a) + 255 * a) / 255;
        s += w[i] * (c <= 0.04045 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4));
      }
      return s;
    }
    /* THE CARD, READ: a box of the drawing on the card image already on
     * screen (shares of the drawing's own rectangle) into a cw x ch sample on
     * white, as a see-through card shows; null when it cannot be read
     * (another origin's). The pill's glass reads here and so does the card's
     * fade (lib/fullbar.js), so the two read one drawing one way.
     * A CARD WITH NO PICTURE is null too (the owner's yes, Nov 12): the
     * stand-in for a drawing without one (poster-blank.svg) paints nothing,
     * and on white it read as a white drawing, so the card's fade turned to
     * light glass over the box's own ground, dark in full screen. Nothing
     * painted in the box is nothing to read: the fade keeps its scrim, and
     * the pill its light glass, as for a card that cannot be read.
     * READ TWICE, SAID SO (main red after #873): the canvas is read before
     * the white goes behind it and after, and Chrome warns of a canvas read
     * more than once that did not say it would be (willReadFrequently), on
     * the console every site page is checked against. A sample this small
     * is the CPU's anyway (lib/eyedropper.js asks the same). */
    function readCard(x, y, w, h, cw, ch) {
      var of = poster || first && canvas, w0 = of && (of.naturalWidth || of.width);      // (words in front were its picture: what is under them is on its canvas, over its ground)
      if (!w0) return null;
      try {
        var d = poster ? poster._d || [0, 0, CARD_W, CARD_H] : [0, 0, w0, of.height], k = poster ? w0 / CARD_W : 1, c = doc.createElement('canvas'), g, px, i;
        c.width = cw; c.height = ch;
        g = c.getContext('2d', { willReadFrequently: true });
        g.drawImage(of, (d[0] + d[2] * x) * k, (d[1] + d[3] * y) * k, d[2] * w * k, d[3] * h * k, 0, 0, cw, ch);
        for (px = g.getImageData(0, 0, cw, ch).data, i = 3; i < px.length && !px[i]; i += 4);
        if (i >= px.length && poster) return null;
        g.globalCompositeOperation = 'destination-over';
        g.fillStyle = !poster && under && under.color || '#fff'; g.fillRect(0, 0, cw, ch);
        return g.getImageData(0, 0, cw, ch).data;
      } catch (e) { return null; }
    }
    if (line && RL) {
      pagesN = info && info.pages > 1 ? info.pages | 0 : 0;
      shapeCols = info && shapeOf(info.shape);
      /* The listing knows whether there is sound, so mute holds its place
       * from the first paint and the row does not change at the first tap. */
      if (info && typeof info.sound === 'boolean') mark('is-silent', !info.sound && !giftSrc);
      if (info) { choice = viewerStart(RL.fromPost(info.speed, info.drawn, info.intime), pagesN > 1); rate = RL.rate(choice, info.play); }
      /* A host's marks, given with the post (skribl_inline marks=...), so
       * they are on the line from its first paint. */
      try { marks = [].concat(JSON.parse(el.getAttribute('data-skribl-marks')) || []); } catch (e) {}
      wire(line.querySelector('.skribl-inline-scrub'), line.querySelector('.skribl-inline-say'));
      /* A tap on the line is the line's: a host that makes the whole post a
       * link must not navigate on a scrub or a speed. */
      line.addEventListener('click', function (e) { e.stopPropagation(); });
      line.classList.add('is-on');
      paintLine();
    }

    /* THE SCRUBBER AND THE WORDS, on this player's clock: the line under a
     * post, or a host's band (me.band). At rest nothing else paints the
     * scrubber, so one laid out late (a host revealing the post, a font
     * arriving, full screen opening) paints when its size lands. */
    function wire(scrubEl, wordsEl) {
      bar = scrubEl;
      sayEl = wordsEl;
      if (bar) {
        scrubUI = RL.scrub(bar, {
          points: function () { return (!flipFrames && timeline) || []; },
          total: function () { return payload ? totalMs : info ? info.play : 0; },
          map: function () { return clockFn; },
          frac: frac, seek: scrubTo, start: scrubStart, end: scrubEnd,
          shape: function () { return shapeCols; },
          // THE SITTINGS, LIKE CHAPTERS (round four's A): where each one after the first began, over the replay.
          sittings: function () { var b = info && info.begins, T = info && info.play; return b && T ? b.map(function (v) { return v / T; }) : null; },
          draw: drawPages,
          tip: function (f) { var n = pageCount(); return n ? 'Page ' + Math.min(n, Math.floor(f * n) + 1) + ' of ' + n : ''; }
        });
        if (global.SkriblScrub) global.SkriblScrub.attach(bar, { seek: function (f) { scrubStart(); scrubTo(f); scrubEnd(); }, frac: frac });
        /* SCRATCH TO WATCH (the owner's "All yes", Dec 16): the drawing itself
         * is a record under the finger, as on the link page and the Pad's
         * preview (lib/replayline.js drag(), lib/tappause.js scratch()): a
         * sideways drag moves it at the finger's speed, a hold runs it on fast,
         * and the click either ends with is not a tap. The box keeps up and
         * down for the page's scroll and a pinch for its zoom, and a long press
         * opens no menu (inlineplayer.css: touch-action, touch-callout). */
        scrubUI.drag(el, function () { return !wrote && !me.off; });   // (words are pushed up and down, and chosen to be copied)
        if (global.ResizeObserver) new global.ResizeObserver(function () { paintLine(); }).observe(bar);
      }
      if (sayEl) {
        lineUI = RL.attach(sayEl, {
          choice: function () { return choice; },
          pick: pick,
          song: function () { return !!music; },
          songPick: function () { return songPick; },
          // Restarted as a new speed restarts it (applyRate, at the rate it has).
          pickSong: function (p) { songPick = p; applyRate(rate); },
          playMs: function () { return payload ? totalMs : info ? info.play : 0; },
          inTime: function () { return payload ? follows : !!(info && info.intime); },   // Follow the music
          /* Several hands (a host's `parts`, above): the line's own "Drawn in"
             steps aside (no number, so no "long pauses skipped" either) and
             the lead says each hand's time. */
          drawnMs: function () { return hands ? null : payload ? drawnMs : info ? info.drawn : null; },
          // Over how long it was made (the sittings, its line's `over`): a post keeps no takes to count it from.
          madeMs: function () { return hands || !info ? 0 : info.over; },
          lead: function () {
            var n = flipFrames ? flipFrames.length : payload ? 0 : pagesN;
            return n > 1 ? '<b>' + n + ' pages</b><span class="rl-m"> · </span>'
              : hands ? '<span class="rl-m">' + (wrote ? 'Written' : 'Drawn') + ' in </span><b>' + hands + '</b><span class="rl-m"> · </span>' : '';
          }
        });
        var fit0 = sayEl.querySelector('[data-r="fit"]');
        if (fit0) fit0.hidden = pagesN > 1 || !!flipFrames;
      }
    }

    /* A WRAPPED BOX (the macro's data-skribl-wrap): it opens at the first
     * Play or scrub (unwrap), and lib/wrapopen.js, once here, lays its paper
     * and takes it off the artist's way (above, WRAP_SRC). */
    var wr = el.getAttribute('data-skribl-wrap');
    if (wr) {
      me.opening = function () { return 0; };
      if (WRAP_SRC) need(WRAP_SRC).then(function () { if (global.SkriblWrapOpen) global.SkriblWrapOpen.card(el, me, wr); });
    }

    var two = el.previousElementSibling;
    var ways = !two ? null : two.matches('[data-skribl-two], [data-skribl-words]') ? TWO_SRC : two.hasAttribute('data-skribl-name') ? TWO_SRC + ' ' + NAME_SRC : null;
    if (ways) {
      var here = Promise.all(ways.split(' ').map(need)).then(function () { if (global.SkriblTwoSides) global.SkriblTwoSides.card(el, me, two, line); });
      /* WORDS IN FRONT: the drawing is never what a press plays, nor a page that plays by itself. Asked before there is anything to play them
       * with, they are waited for (`ours`: the drawing's own two, for when it is turned to). */
      if (two.matches('[data-front], [data-skribl-words]')) {
        me.off = 1; me.ours = { play: me.play, toggle: me.toggle };
        me.play = me.toggle = function () { var was = me.play; here.then(function () { if (me.play !== was) me.play(); }); };
      }
    }
    applySound();
    applyLoop();
    if ((me.line = line) && each) each(me);
    return me;
  }

  /* ---- mounting ---------------------------------------------------------- */

  /* Off-screen posts pause, and carry on when they come back. Without the
   * pause, scrolling away from a playing Skribl leaves it drawing and looping
   * into a viewport nobody is looking at — the battery cost of a feed
   * autoplaying forever, paid for nothing. It PAUSED rather than reset until
   * after v324: it was settled back to the start, and the owner scrolled a
   * drawing past and lost it ("It goes away even if it's playing and I scroll
   * it out of view"). A post another one stopped meanwhile stays stopped.
   * Guarded because IntersectionObserver is the one API here a very old
   * browser may lack, and its absence should cost a behaviour, not the
   * player. */
  var io = null;
  if (global.IntersectionObserver) {
    io = new global.IntersectionObserver(function (entries) {
      for (var i = 0; i < entries.length; i++) {
        var p = entries[i].target._skriblInline;
        if (!p) continue;
        if (!entries[i].isIntersecting) {
          if (p.state().state === 'playing') { p.pause(); p.away = 1; }
          else p.hush();
        } else {
          p.want();                       // a gift's tune: its bytes before the tap
          if (p.away) {
            p.away = 0;
            if (p.state().state === 'paused') p.play();
          }
        }
      }
    }, { threshold: 0.1 });
  }

  /* WHAT NOBODY CAN SEE YET WAITS ITS TURN (Dec 26). A page of many posts was
   * seen and then deaf to a finger while every player on it was finished to
   * the last detail in one go: Home, opened again on a slow phone, half a
   * second of it. Most of that was tone(): to choose a pill's glass a
   * drawing's whole picture is unpacked on the spot. So the players on the
   * screen, and a screen either side, are finished at once, as ever, and the
   * rest one at a time in the page's idle moments, before anybody scrolls to
   * them; a finger waits for one at most. */
  var due = [], idle = global.requestIdleCallback || function (f) { setTimeout(f, 60); };
  function later(f) { if (due.push(f) < 2) idle(turn, { timeout: 500 }); }
  function turn() { var f = due.shift(); if (due.length) idle(turn, { timeout: 500 }); f(); }

  function mount(root) {
    var scope = root || doc;
    /* Only boxes that name a post. A draft's box carries data-skribl-inline
     * too — api.attach put it there — but no id, and re-mounting it would give
     * it a second player object for the same element. attach() guards against
     * that with _skriblInline, but the selector is the honest place to say
     * mount() is for POSTED skribls. */
    var found = scope.querySelectorAll('[data-skribl-inline][data-skribl-id]');
    var out = [], H = global.innerHeight;
    // Where each stands, read together before anything is written.
    var far = [].map.call(found, function (e) { var r = e.getBoundingClientRect(); return r.top > 2 * H || r.bottom < -H; });
    for (var i = 0; i < found.length; i++) {
      var p = attach(found[i], far[i]);
      if (p) { out.push(p); if (io) io.observe(found[i]); }
    }
    if (AWAKE_SRC) idle(function () { need(AWAKE_SRC); });
    return out;
  }

  var api = {
    mount: mount,
    /* A DRAFT'S SKRIBL, which has no id because it is not posted yet.
     *
     * The host's composer holds a payload (editor_compose.js hands it back) and
     * has to show it inline while the author is still writing the post. Showing
     * a thumbnail there and the real player after posting means the composer is
     * previewing something other than what it will publish — the "preview is
     * not the product" failure this project keeps finding. So the same player
     * takes the payload directly: no id, no poster, no fetch, everything else
     * identical because it is the same code path from adopt() down.
     */
    attach: function (el, payload, opts) {
      el.setAttribute('data-skribl-inline', '');
      /* No id means load() can never run, which is the point: there is nothing
       * on the server to fetch. */
      el.removeAttribute('data-skribl-id');
      /* A draft has no card to show, so the poster element is removed rather
       * than hidden — attach() then knows this box is posterless and paints the
       * finished drawing as its idle state. */
      var poster = el.querySelector('.skribl-inline-poster');
      if (poster) poster.parentNode.removeChild(poster);
      var p = attach(el);
      if (p) { p.ambient = !!(opts && opts.ambient); p.dpr = (opts && opts.dpr) || 0; if (io) io.observe(el); p.adopt(payload); }
      return p;
    },
    stopAll: function () { for (var i = 0; i < players.length; i++) players[i].settle(); },
    /* THE REPLAY'S OWN PIECES, for a paper that draws itself on a card
     * (lib/paperdraws.js, which uses app.js's on the link page): never a
     * third renderer. */
    engine: { timeline: buildTimeline, comp: makeCompositor, replay: replayTo },
    soundOn: soundOn,
    setSoundOn: setSoundOn,
    /* EACH PLAYER WITH A LINE, those there are and those to come, told to `f` (lib/immersive.js). */
    lines: function (f) { each = f; players.forEach(function (p) { if (p.line) f(p); }); },
    /* verify_inline.py drives the page through this rather than through the
     * DOM, so an assertion names a state and not a class name. */
    players: function () { return players; },
    find: function (id) {
      if (!id) return null;      /* a draft has no id; do not match nulls */
      for (var i = 0; i < players.length; i++) {
        if (players[i].state().id === id) return players[i];
      }
      return null;
    }
  };
  global.SkriblInline = api;

  if (doc) {
    if (doc.readyState === 'loading') {
      doc.addEventListener('DOMContentLoaded', function () { mount(); });
    } else {
      mount();
    }
  }
})(typeof window !== 'undefined' ? window : this);
