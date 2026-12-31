/* The card on the button: help where the question is (owner, after v323:
 * "Can we combine them so we get the best, most helpful yet unobtrusive?",
 * then "All yes" to the button cards mock). Piece one of the help in four
 * layers (FUTURE.md 6p): the card, holding and resting, the name tags and
 * the first-time note. One module for the Pad and Flip.
 *
 * ONE CARD EVERYWHERE. A button's card is its name, one kind sentence, its
 * example drawing itself when it has one (the same real Skribl How it works
 * plays, through the same in-post player; a phone recording for Photo and
 * music and Post), More (How it works, searched for it) and Got it.
 *
 * HOW IT OPENS. On a touch screen, hold the button about half a second
 * (HOLD); a quick tap is still a tap, a finger that moves is a drag, and the
 * lift after the card opens does not also press the button. With a mouse,
 * rest on the button two seconds (REST) and move away to close: the
 * button's own tooltip (lib/tooltip.js) names it first, and the card grows
 * out of that pause, the tooltip stepping aside while it shows. Two, not
 * one (the owner, after v327: "when you hover over a tool and it shows the
 * help card, it should take longer to appear"): at a second it came while a
 * pointer was only passing on its way to use the button. "?" puts a
 * name tag on every button; a tag opens that button's card, from the
 * keyboard too. How it works' "Name every button" does the same.
 *
 * HOLDING KEEPS EVERY JOB IT ALREADY HAS (owner: "how will that affect
 * buttons you hold already like moving pages on flip?"). A Flip page (hold,
 * then drag to move it), the slider - and + (hold repeats) and the x1 badge
 * are TAG-ONLY: holding them does what it always did, and their card opens
 * from their name tag. The Pages card says how to move a page. UNDO AND REDO
 * GO ON WHILE THEY ARE HELD (Dec 31, lib/takeback.js), and are tag-only for as
 * long as there is something for a hold to do: grey, or where that file never
 * came, a hold opens their card as it did.
 *
 * THE FIRST-TIME NOTE says so once, ever, on a page of its own, and not on
 * the visit Skribl says hi (lib/hello.js, which takes its element away at
 * once when it will not come, on any screen) nor while a first-use hint is up
 * (lib/hints.js): one welcome at a time.
 *
 * AUTOMATION NEVER MEETS ANY OF THIS unless it asks (window.__skriblLearnForce,
 * set before the page loads), as with the hello: a card that opened when a
 * suite rested on a button would be in every measurement's way.
 * verify_learncard asks. SkriblLearnCard.open/close/tags/note are the API.
 */
(function () {
  'use strict';
  var HOLD = 500, MOVE = 10, REST = 2000, GRACE = 250;
  var NOTE_KEY = 'skribl.learncard.note.v1';
  // THE SWITCH (owner, after Tune's cards: "there should be a toggle to shut
  // off help cards in settings"; the mock's A, "Yes"): Settings' Help cards
  // row, one key for both editors. Off, a hold or a rest opens nothing and a
  // tap is just a tap; the first-time note stays away. ? and How it works'
  // Name every button still name every button and open its card, because
  // then you asked. Where How it works says to hold a button, it says where
  // the switch is instead.
  var OFF_KEY = 'skribl.learncard.off.v1';
  function cardsOn() { try { return localStorage.getItem(OFF_KEY) !== '1'; } catch (e) { return true; } }
  var force = window.__skriblLearnForce === true;
  var live = force || !navigator.webdriver;
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var touchFirst = window.matchMedia && window.matchMedia('(hover: none)').matches;
  var FLIP = !!document.getElementById('strip');   // a Flip plays its pages; a Pad drawing draws itself

  /* WHAT POSTING IS, said once for all that teach it: the Post button's card (below), Ask's answer (lib/ask.js) and the little book's last page (lib/book.js). On
     a host where people post, it goes on the host, by its name (brand.py page_words `site`); inside what somebody is writing there, into that; a face, a paper or a
     tune is kept as one, as its button's title says; and anywhere else (no `line` here) it is a link, in each one's own words. `word` is the button's own, as it
     is when it is asked for: a host's composer names it. */
  function posting() {
    var b = document.getElementById('postBtn'), l = b && b.querySelector('.btn-label'), site = (window.SKRIBL_WORDS || {}).site, it = FLIP ? 'plays' : 'draws itself';
    var word = window.SKRIBL_COMPOSE && l ? (l.innerText || l.textContent).replace(/[<>&]/g, '').trim() : 'Post';
    return !window.SKRIBL_COMPOSE ? (site ? { word: word, title: 'Post it on ' + site, line: 'Put it on ' + site + ', where it ' + it + ' for everybody.', act: 'Say where it goes, then post',
        then: ['<b>Post as art</b> is your ' + (FLIP ? 'flip' : 'drawing') + ' by itself. <b>Add to a post</b> is for writing something with it.', 'Tap the big button. Its page opens, and it ' + it + ' there.'] } : { word: word })
      : b && b.hasAttribute('data-waiting-words') ? { word: word, title: b.title, line: b.title + '.', act: 'Keeps it', then: [] }
      : { word: word, title: 'Put it in what you\u2019re writing', line: 'Put it in what you\u2019re writing, where it ' + it + '.', act: 'See what goes with it, then add it',
          then: ['Tap the big button. It goes into what you\u2019re writing, and ' + it + ' there.'] };
  }

  // name, sentence, example (demo: a real Skribl from How it works; clip: a
  // phone recording), the How it works search that More opens, and tagOnly
  // where holding already does something. DO is what each gesture does, one
  // row each under the sentence (owner: Pen "opens a drawer but it's not
  // mentioned what a fast tap does"; the tap rows mock, "All yes"): every
  // button that opens something says so, read off what its tap really does.
  //
  // FLIP'S TRAY HOLDS EVERY TOOL (owner: "the tools on flip's ^ menu don't
  // have them"), so each tool's card opens from its place in the tray as well
  // as from the bar (the eight past Shape take a place in the bar once used).
  // In the tray a tap only picks the tool, so a row about the bar's own button
  // ("Tap again") is left out there: trayDo is the rows the tray's copy shows.
  // The Pad has no tray; its three tools all fit the bar.
  var CARDS = [
    { sel: '#penToolBtn, .tool-tray-btn[data-tool="pen"]', name: 'Pen', tag: 'Pen', demo: 'pen',
      line: 'Press harder for a thicker line.',
      do: [['Tap again', 'Colour, brush and size'], ['Drag sideways', 'Size, without opening anything']], trayDo: [] },
    { sel: '#eraserToolBtn, .tool-tray-btn[data-tool="eraser"]', name: 'Eraser', tag: 'Eraser', demo: 'eraser',
      line: 'Rubs out what you drew, and the replay shows it rubbing out.',
      do: [['Tap again', 'Eraser size']], trayDo: [] },
    { sel: '#shapeToolBtn, .tool-tray-btn[data-tool="shape"]', name: 'Shape', tag: 'Shape', demo: 'shape', more: 'Shape',
      line: 'Straight lines, rectangles, ovals, polygons, and words that write themselves.',
      do: [['Tap', 'Pick line, box, oval, polygon or text']] },
    // The tray's own eight (Flip), each with its How it works clip.
    { sel: '#revealToolBtn, .tool-tray-btn[data-tool="reveal"]', name: 'Reveal', tag: 'Reveal', clip: 'reveal',
      line: 'Rub the page before back onto this one, just where you rub.',
      do: [['Rub', 'Its lines come back as yours'], ['Size', 'The eraser’s, in the Draw menu']] },
    { sel: '#selectToolBtn, .tool-tray-btn[data-tool="select"]', name: 'Select', tag: 'Select', clip: 'select',
      line: 'Pick up part of a page to move it, flip it, copy it, or keep it as a stamp.',
      do: [['Drag', 'A box round what you want'], ['Drag inside', 'Move it']] },
    { sel: '#liquifyToolBtn, .tool-tray-btn[data-tool="liquify"]', name: 'Liquify', tag: 'Liquify', clip: 'liquify',
      line: 'Bend the lines you’ve drawn, like pushing wet ink.',
      do: [['Hold and pull', 'The lines in the ring follow your finger']] },
    { sel: '#smudgeToolBtn, .tool-tray-btn[data-tool="smudge"]', name: 'Smudge', tag: 'Smudge', clip: 'smudge',
      line: 'Smear your colours together where you drag, like a finger in wet paint.',
      do: [['Drag', 'Soften an edge or blend two colours']] },
    { sel: '#blurToolBtn, .tool-tray-btn[data-tool="blur"]', name: 'Blur', tag: 'Blur', clip: 'blur',
      line: 'Soften your lines without moving them.',
      do: [['Brush over', 'Softer each time, up to a point']] },
    { sel: '#fillToolBtn, .tool-tray-btn[data-tool="fill"]', name: 'Fill', tag: 'Fill', clip: 'fill',
      line: 'Fill a closed shape with your colour.',
      do: [['Tap inside', 'Fills out to the lines'], ['Spilled?', 'Undo puts it back']] },
    { sel: '#stampToolBtn, .tool-tray-btn[data-tool="stamp"]', name: 'Stamps', tag: 'Stamps', clip: 'stamp',
      line: 'Your saved bits of drawing, to place again anywhere.',
      do: [['Tap', 'Opens your stamps'], ['To save one', 'Select it, then press the stamp button']] },
    { sel: '#artmoveToolBtn, .tool-tray-btn[data-tool="artmove"]', name: 'Artwork', tag: 'Artwork', clip: 'artmove',
      line: 'Move this page’s whole drawing without redrawing it.',
      do: [['Tap', 'This page, or it and every page after'], ['Drag', 'Slide the drawing to a new spot'],
           ['Tip', 'Onion skin shows the page before']] },
    { sel: '#toolMoreBtn', name: 'More tools', tag: 'More tools', more: 'Fill',
      line: 'Fill, blur, smudge, select, stamp and more, for this page.',
      do: [['Tap', 'Every tool, in a tray']] },
    { sel: '#paperBtn', name: 'Paper', tag: 'Paper', more: 'Background',
      line: 'The paper you draw on. It stays with your ' + (FLIP ? 'flip' : 'drawing') + '.',
      do: [['Tap', 'Dark, Paper, White, or any colour'], ['Then', 'Draw, and Undo is here']] },
    // A HOLD ON EITHER GOES ON UNDOING (the owner's "Yes", Dec 31; lib/takeback.js), while there is anything to: "goes". Grey, it opens its card.
    { sel: '#undoBtn, #undo', name: 'Undo', tag: 'Undo', goes: 1, line: 'Takes back your last stroke. Redo puts it back.', do: [['Tap', 'One line'], ['Hold', 'It keeps going']] },
    { sel: '#redoBtn, #redo', name: 'Redo', tag: 'Redo', goes: 1, more: 'Undo', line: 'Puts back what Undo took away.', do: [['Tap', 'One line'], ['Hold', 'It keeps going']] },
    { sel: '#mediaOpenBtn', name: 'Photo and music', tag: 'Photo and music', clip: 'photo', more: 'Music',
      line: 'A photo under your drawing, or a song that loops while it plays.',
      do: [['Tap', 'Opens Photo and Music']] },
    // THE TABS DOWN A COMPUTER'S SIDE (lib/sidetabs.js), a card each, and its name tag, at the tabs' left and never over the next one (place, tags).
    { sel: '#sideTabs [data-drawer="draw"]', name: 'Pen', tag: 'Pen', demo: 'pen', more: 'Pen',
      line: 'Everything about your line, beside your drawing.',
      do: [['Click', 'Colour, brush and size'], ['Again', 'Puts them away']] },
    { sel: '#sideTabs [data-drawer="text"]', name: 'Text', tag: 'Text', more: 'Text',
      line: 'Words that write themselves in your drawing.',
      do: [['Click', 'Type them, then place them'], ['Again', 'Puts it away']] },
    { sel: '#sideTabs [data-drawer="photo"]', name: 'Photo', tag: 'Photo', clip: FLIP ? 'photo-flip' : 'photo', more: 'photo',
      line: 'A picture behind ' + (FLIP ? 'every page' : 'your drawing') + ', to trace or to draw over.',
      do: [['Click', 'Choose one, fit it, fade it'], ['Again', 'Puts it away']] },
    { sel: '#sideTabs [data-drawer="music"]', name: 'Music', tag: 'Music', clip: 'music', more: 'Music',
      line: 'A song that loops while your ' + (FLIP ? 'flip' : 'drawing') + ' plays.',
      do: [['Click', 'Choose one, pick its loop'], ['Again', 'Puts it away']] },
    { sel: '#postBtn', get name() { return posting().word; }, get tag() { return posting().word; }, more: 'Post', clip: 'post',
      line: posting().line || (FLIP ? 'Get a link anyone can open to watch it play.' : 'Get a link anyone can open to watch your drawing draw itself.'),
      do: [['Tap', posting().act || 'A title and caption, then post']] },
    { sel: '#menuBtn, #moreBtn', name: 'Menu', tag: 'Menu', more: 'Export',
      line: 'New, Save, Export, Tune, your drafts, and help.',
      do: [['Tap', 'Opens the menu']] },
    { sel: '#addcopy', name: 'Duplicate', tag: 'Duplicate', demo: 'flip-wave',
      line: 'A new page that starts as a copy of this one. Nudge it and redraw: that’s animation.' },
    { sel: '#addblank', name: 'Blank', tag: 'Blank', more: 'Duplicate', line: 'A new empty page after this one.' },
    { sel: '#addinbetween', name: 'Tween', tag: 'Tween', line: 'Draws one page halfway between this page and the next.' },
    { sel: '#addtween', name: 'Smear', tag: 'Smear', line: 'Shows the movement between two drawings, like a long exposure.' },
    // FLIP'S LAST TWELVE (FUTURE.md 6aa; the words mock on the real card,
    // "All yes"): the Stamps drawer's Size, Artwork's bar (where it sits,
    // which pages move, Reset, Done) and a page's actions. On a desk those
    // are the page bar's: Left and Right (one card), Copy, Draw, Loop, Under
    // and Delete. On a phone the page bar lives in each page's ⋯, and one
    // card for the ⋯ names what is inside it (the owner's yes to one card,
    // not one per row). THE ⋯ COMES AHEAD OF PAGES: it sits inside its
    // page's tile, and Pages, tag-only, would answer first and open nothing.
    // SIZE OPENS FROM ITS WORD AND ITS VALUE, never the slider: a hold on a
    // slider moves it (the mock's held Size went from 100% to 90%), so the
    // slider just slides. A hold presses nothing, as on every button: no
    // page moves, copies, loops or goes, Artwork's bar keeps its pages, its
    // numbers and its mode. Each More finds its entry in How it works: "Add
    // pages" is the step that moves, copies and selects pages (Pages' own
    // "Reorder" found nothing there).
    { sel: '#strip .pageops', name: 'Page actions', tag: 'Page actions', more: 'Add pages',
      line: 'Everything you can do to this page, in one list.',
      do: [['Tap', 'Move, Copy, Draw on, Loop, Keep under or Delete']] },
    { sel: '#pbLeft, #pbRight', name: 'Move page', tag: 'Move', more: 'Add pages',
      line: 'Moves this page one place earlier or later in your flip.',
      do: [['Left', 'One place earlier'], ['Right', 'One place later']] },
    { sel: '#pbCopy', name: 'Copy page', tag: 'Copy', more: 'Add pages',
      line: 'Copies this page. A dashed + then waits in the strip, after the page you’re on.',
      do: [['Tap', 'Copy it'], ['Then', 'Tap the dashed + to paste']] },
    { sel: '#pbDraw', name: 'Draw on', tag: 'Draw', more: 'Draw-on',
      line: 'This page draws itself, stroke by stroke, the way you drew it.',
      do: [['On', 'It draws itself in, with a pencil mark in the strip'], ['Off', 'It shows all at once']] },
    { sel: '#pbLoop', name: 'Loop this page', tag: 'Loop', more: 'Loop this page',
      line: 'Plays this page more than once before your flip moves on.',
      do: [['Tap', '×2, ×3, ×4, then 2 s, 4 s, 6 s, Forever'], ['Again', 'Off after Forever']] },
    { sel: '#pbUnder', name: 'Keep under', tag: 'Under', more: 'Keep under',
      line: 'This page stays under the pages after it, like a background you draw once.',
      do: [['On', 'It shows under the pages that follow'], ['Off', 'Just its own page']] },
    { sel: '#pbDel', name: 'Delete page', tag: 'Delete', more: 'delete a page',
      line: 'Takes this page out of your flip. Undo brings it back.',
      do: [['Tap', 'Delete it']] },
    { sel: '#mbOffset', name: 'Where it sits', tag: 'Position', more: 'Move artwork',
      line: 'How far the drawing has moved: across, then down.',
      do: [['Tap', 'Type an exact spot, like 40, -12']] },
    { sel: '#mbScope', name: 'Which pages move', tag: 'Which pages', more: 'And following',
      line: 'Just this page, or this page and every page after it, together.',
      do: [['This page', 'Only the one you’re on'], ['And following', 'This one and all after it']] },
    { sel: '#mbReset', name: 'Reset', tag: 'Reset', more: 'Move artwork',
      line: 'Puts the drawing back where it was before you moved it.',
      do: [['Tap', 'Back to 0, 0']] },
    // Esc is Artwork's Cancel: the drawing goes back and the bar goes
    // (flip.js cancelMove). "Let go of the move" read like lifting a finger.
    { sel: '#mbDone', name: 'Done', tag: 'Done', more: 'Move artwork',
      line: 'Keeps the move. Undo can still take it back.',
      do: [['Tap', 'Keep it, and the bar goes']],
      deskDo: [['Click', 'Keep it, and the bar goes'], ['Esc', 'Put it back, and the bar goes']] },
    { sel: '#stampSizeRow label, #stampScaleOut', name: 'Stamp size', tag: 'Size', more: 'Stamps',
      line: 'How big the next stamp lands. Its lines scale too, so a small stamp still looks drawn.',
      do: [['Slide', 'From a quarter size to double'], ['Then', 'Tap the page to place it']] },
    { sel: '#strip .frame', name: 'Pages', tag: 'Pages', tagOnly: true, more: 'Add pages',
      line: 'Every page of your Flip, in order.',
      do: [['Tap', 'Open that page'], ['Hold, then drag', 'Move it']] },
    { sel: '.holdbadge', name: 'How long a page stays', tag: 'Page time', tagOnly: true, more: 'Hold',
      line: 'How long this page stays on screen.',
      do: [['Tap', '×2, ×3, ×4 as long']] },
    { sel: '.slider-nudge-btn', name: 'Slider steps', tag: 'Steps', tagOnly: true, more: 'Size',
      line: 'Fine steps for the slider beside them.',
      do: [['Tap', 'One step'], ['Hold', 'Keep going']] },
    // THE DRAW DRAWER'S SIX (owner, after #691: "shouldn't these have help
    // cards?"; the words mock, "All yes"; FUTURE.md 6aa): the two colour
    // tools and the four tiles. A single choice inside a tile has no card;
    // its tile's card names it. Holding a tile opens its card, not its
    // choices: the lift is swallowed, as on every button. Recolor's replay
    // is the Pad's (lib/recolorplay.js); Flip plays pages, so its card stops
    // at the change. The tile is "Eraser", its card "Eraser size": the words
    // the Eraser's own card sends you here with, and not the tool's name.
    { sel: '#eyedropperBtn', name: 'Eyedropper', tag: 'Eyedropper', clip: 'eyedropper',
      line: 'Take a colour from your drawing to draw with.',
      do: [['Tap', 'A lens lands on your drawing'], ['Drag', 'Move the lens onto a colour'], ['Let go', 'Your pen takes that colour']] },
    { sel: '#recolorBtn', name: 'Recolor', tag: 'Recolor', demo: 'recolor',
      line: FLIP ? 'Give lines you’ve drawn your pen’s colour.' : 'Give lines you’ve drawn your pen’s colour. The replay shows them change.',
      do: [['Tap a line', 'It takes your pen’s colour'], ['Hold', 'A lens, to aim at a thin line'], ['Drag across', 'Every line you cross'], ['Done', 'Back to the pen']],
      deskDo: [['Point', 'The line under it lights up'], ['Click', 'That line takes your pen’s colour'], ['Drag across', 'Every line you cross'], ['Done', 'Back to the pen']] },
    { sel: '#drawTiles .dp-tile[data-dp="brush"]', name: 'Brush', tag: 'Brush', demo: 'brushes', more: 'Brush style',
      line: 'The kind of line you draw, from a clean pen to soft air.',
      do: [['Tap', 'Pen, Marker, Pencil, Air, Ink or Watercolor']] },
    { sel: '#drawTiles .dp-tile[data-dp="size"]', name: 'Size', tag: 'Size', clip: 'size', more: 'Brush size',
      line: 'How thick your line is, and how strong its colour.',
      do: [['Tap', 'Size and opacity'], ['Quicker', 'Drag sideways on Pen']] },
    { sel: '#drawTiles .dp-tile[data-dp="feel"]', name: 'Feel', tag: 'Feel', clip: 'feel',
      line: 'Steadier lines, and lines that widen as you press with a stylus.',
      do: [['Tap', FLIP ? 'Smoothing, pressure, Draw-on' : 'Smoothing and pressure']] },
    { sel: '#drawTiles .dp-tile[data-dp="eraser"]', name: 'Eraser size', tag: 'Eraser size', demo: 'eraser', more: 'Eraser',
      line: 'How wide the eraser rubs. It grows and shrinks with your pen.',
      do: [['Tap', '2×, 3× or 5× the pen']] },
    // THE MUSIC AND PHOTO DRAWERS' EIGHT (FUTURE.md 6aa, call 3; the words
    // mock on the real card): Hear the loop, the beat click (the metronome
    // at the end of its pill), Snap to the beat (the magnet), the four
    // doors, and Add a photo. A hold on a door opens its card, not the door;
    // on Hear the loop it plays nothing; on Add a photo it opens no picker.
    // EACH PLAYS ITS EXAMPLE (the owner's yes to the mock's fourth call): a
    // phone clip of that one control used, on the drawer with a song whose
    // beat Skribl heard, also in How it works; Flip's Add a photo is filmed
    // on Flip, behind every page.
    { sel: '#previewLoopBtn', name: 'Hear the loop', tag: 'Hear the loop', clip: 'hear', more: 'Hear the loop',
      line: 'Just the music, round and round, the way it loops under your ' + (FLIP ? 'flip.' : 'drawing.'),
      do: [['Tap', 'Play it, or stop'], ['Move an end', 'Heard next time round']] },
    { sel: '#musicClickBtn', name: 'Beat click', tag: 'Beat click', clip: 'click', more: 'click',
      line: 'A soft tick on each beat while Hear the loop plays. It’s never in your post.',
      do: [['Tap', 'On or off'], ['Grey', 'Waiting for a beat']] },
    { sel: '#musicSnap', name: 'Snap to the beat', tag: 'Snap', clip: 'snap', more: 'Snap to the beat',
      line: 'Lines the loop’s ends up with the beat, so it comes round in time.',
      do: [['On', 'A dragged end lands on a beat'], ['Off', 'Ends stay where you let go']] },
    { sel: '#musicDoors .dp-tile[data-dp="length"]', name: 'Length', tag: 'Length', clip: 'length', more: 'loop length',
      line: 'How long the loop is. ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' starts with a part that loops well.',
      do: [['Tap', ((window.SKRIBL_WORDS || {}).app || 'Skribl') + '’s pick, As long as my ' + (FLIP ? 'flip' : 'drawing') + ' or Whole song'], ['Beats', 'How many, like 8 or 16'],
           ['Lock', 'One end moves the other']] },
    { sel: '#musicDoors .dp-tile[data-dp="beat"]', name: 'Beat', tag: 'Beat', clip: 'beat', more: 'Tap the beat',
      line: 'The song’s beat. ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl') + ' listens for it, or you tap along.',
      do: [['Tap', 'Tap the beat, and beats in a bar'], ['Then', 'Snap and the click follow it']] },
    { sel: '#musicDoors .dp-tile[data-dp="restart"]', name: 'Restart', tag: 'Restart', clip: 'restart', more: 'restart',
      line: 'How the loop’s end joins its start, so you don’t hear the seam.',
      do: [['Smooth restart', 'A fade across the join'], ['Cut on silence', 'A cut where it’s quiet'], ['Hear the restart', 'Just the join']] },
    { sel: '#musicDoors .dp-tile[data-dp="exact"]', name: 'Exact times', tag: 'Exact times', clip: 'exact', more: 'exact',
      line: 'The loop’s start and end in seconds, typed or stepped.',
      do: [['Type', 'A time, like 2.125'], ['− and +', 'A step: 0.01s, 0.1s or a bar']] },
    { sel: '#photoAddBtn', name: 'Add a photo', tag: 'Add a photo', clip: FLIP ? 'photo-flip' : 'photo', more: 'photo',
      line: 'A picture behind ' + (FLIP ? 'every page' : 'your drawing') + ', to trace or to draw over.',
      do: [['Tap', 'Choose a photo'], ['Then', 'Fit it, fade it or soften it']],
      deskDo: [['Click', 'Choose a photo'], ['Drop', 'Or drag one in here'], ['Then', 'Fit it, fade it or soften it']] },
    // TUNE'S ROWS (owner, of the words mock: "all yes"; FUTURE.md 6aa, call
    // 2): a card per row, held anywhere on it, its name or its control (a
    // switch, a choice). The hold opens the card and presses nothing, as on
    // every button; a quick tap is still the control's. A single choice has
    // no card of its own; its row's card names it (call 4). Each row is
    // named in words already, so ? puts its tag on that name (tagAt). The ids
    // are the editors' own: the Pad's Pauses and Watching speed, Flip's
    // Speed, Watching speed, Motion guides, Smear weight and Onion skin;
    // Grid, Stroke layers and Mirror are on both. EVERY ROW HAS ITS EXAMPLE
    // (the owner: "1 2 and 3", the first Tune's seven): a phone clip of the
    // row changed in Tune and what it changes, Grid's and Stroke layers' filmed
    // on each editor, whose Tune differs; Mirror a butterfly whose right side
    // draws itself; the Pad's Watching speed is Speed's clip, the same setting
    // under the replay. Each is also in How it works.
    { sel: '#tuneFpsRow', name: 'Speed', tag: 'Speed', tagAt: '.tune-name', clip: 'fps', more: 'pages per second',
      line: 'How many pages play each second, here and in your post.',
      do: [['6', 'Slow and steady'], ['12', 'The usual'], ['24', 'Smooth, with more pages'], ['Beat', 'With a song, keeps its beat']] },
    { sel: '#tuneWatchRow', name: 'Watching speed', tag: 'Watching speed', tagAt: '.tune-name', clip: 'watch',
      line: 'How fast your preview plays. It doesn’t change your post.',
      do: [['Tap', '¼× to 4×'], ['1×', 'Just as your post plays']] },
    { sel: '#tuneGridRow', name: 'Grid', tag: 'Grid', tagAt: '.tune-name', clip: FLIP ? 'grid-flip' : 'grid-pad', more: 'Grid',
      line: 'Lines to help you place things. They’re never part of your ' + (FLIP ? 'animation.' : 'drawing.'),
      do: [['Tap', 'The grid on or off'], ['Then', 'Coarse, Medium or Fine']] },
    { sel: '#tuneLayersRow', name: 'Stroke layers', tag: 'Stroke layers', tagAt: '.tune-name', clip: FLIP ? 'layers-flip' : 'layers-pad',
      more: 'Stroke layers',
      line: 'See-through ink with no dark spots where a line crosses itself.',
      do: [['On', 'Crossings stay even'], ['Off', 'Crossings build up darker']] },
    { sel: '#tuneMirrorRow', name: 'Mirror', tag: 'Mirror', tagAt: '.tune-name', demo: 'mirror', more: 'Mirror',
      line: 'Draw on one side and its mirror image draws itself.',
      do: [['Tap', 'Left-right, top-bottom or both'], ['Off', 'Back to one line']] },
    { sel: '#tunePauseRow', name: 'Pauses', tag: 'Pauses', tagAt: '.tune-name', clip: 'pauses', more: 'Pauses',
      line: 'How the replay treats the moments you stopped to think.',
      do: [['Keep', 'Every pause, as it was'], ['Trim', 'Long ones cut to ¼ second'], ['Tight', 'Squeezed right down']] },
    { sel: '#tuneSpeedRow', name: 'Watching speed', tag: 'Watching speed', tagAt: '.tune-name', clip: 'speed', more: 'Speed',
      line: 'How fast Play shows your drawing. It doesn’t change your post.',
      do: [['Tap', '¼× to 16×, or Fit'], ['Fit', 'All of it in about 30 seconds']] },
    { sel: '#tuneArcRow', name: 'Motion guides', tag: 'Motion guides', tagAt: '.tune-name', clip: 'guides',
      line: 'The path your drawing travels from page to page. Closer dots mean slower.',
      do: [['Tap', 'Guides on or off']] },
    { sel: '#tuneSmearRow', name: 'Smear weight', tag: 'Smear weight', tagAt: '.tune-name', clip: 'smear',
      line: 'How strong your next Smear is. Smears you’ve made keep theirs.',
      do: [['Light', 'Faint, behind the drawing'], ['Normal', 'The usual'], ['Strong', 'Longer and denser']] },
    { sel: '#tuneOnionRow', name: 'Onion skin', tag: 'Onion skin', tagAt: '.tune-name', clip: 'onion', more: 'Onion skin',
      line: 'The pages before this one, faintly, to line up the next drawing.',
      do: [['Tap', 'Onion skin on or off'], ['1, 2, 3', 'How many pages show'], ['Tint', 'Colours them by how far back']] }
  ];

  /* A HOST'S OWN CARDS (the Skribl site's tips and cards, round eight's B,
     the owner's "I'll say yes to all", Dec 8: docs/SOCIAL-SITE.md section 87).
     A page that is not an editor may hand the module its own list, as data
     on the page (#skriblLearnHost, a JSON script or a template of it, never
     run): each card a selector, a name,
     one kind sentence and, where it has one, the name of its example in the
     page's own watch (#helpWatch, built as the editors' is, or a <template>
     of it); and the address
     of its own help, which More opens. Then those are the page's cards, held
     and rested on as the editors' are, and nothing of the editors' drawer,
     name tags or first-time note is asked for. The switch is the same one,
     by the same key: the editors' Settings row turns a host's cards off too. */
  var HOST = null;
  (function () {
    var el = document.getElementById('skriblLearnHost');
    if (!el) return;
    // A <script type="application/json">, or a <template> whose text is the
    // same (a page that keeps to one inline script, as the Skribl site does).
    var got = null;
    try { got = JSON.parse(el.content ? el.content.textContent : el.textContent); } catch (e) { return; }
    if (!got || !Array.isArray(got.cards)) return;
    var mine = got.cards.filter(function (c) {
      return c && typeof c.sel === 'string' && c.sel && typeof c.name === 'string' && typeof c.line === 'string';
    }).map(function (c) {
      return { sel: c.sel, name: c.name, tag: c.name, line: c.line, demo: typeof c.demo === 'string' ? c.demo : null };
    });
    if (!mine.length) return;
    HOST = { more: typeof got.more === 'string' && got.more.charAt(0) === '/' && got.more.charAt(1) !== '/' ? got.more : null };
    CARDS = mine;
  }());

  function shown(el) {
    if (!el || !el.getClientRects().length || el.closest('[hidden], [inert]') || getComputedStyle(el).visibility === 'hidden') return false;      // (Post, with nothing to post yet; Undo, with the paper in its place)
    var r = el.getBoundingClientRect();
    if (r.bottom <= 0 || r.top >= innerHeight || r.right <= 0 || r.left >= innerWidth) return false;
    var at = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    // A disabled button (Undo with nothing to undo) takes no pointer, so the
    // point lands on what holds it; it is still there to be named.
    return !!at && (at === el || el.contains(at) || at.closest('.lc-card, .lc-tag') !== null
                    || (el.disabled && at.contains(el)));
  }
  function specFor(el) {
    for (var i = 0; i < CARDS.length; i++) {
      var hit = el.closest && el.closest(CARDS[i].sel);
      if (hit) return { spec: CARDS[i], el: hit };
    }
    return null;
  }

  // ---- the example ----------------------------------------------------------
  // THE WATCH, the examples' markup: the editors' How it works section, or a
  // host's <template> of the same (the Skribl site's, base.html), whose
  // players stay out of the page until a card plays one. Its attributes are
  // the element's; its examples are its content. Looked for as a card is
  // shown, never as the page loads: the editors' comes once the page is up
  // (_skribl_vendor.html, skriblLoadHelp). A card held in the moment before it
  // has says its words without a picture, and the next one has it.
  var watchEl = null, watch = null;
  /* A button held or rested on: the editors' examples asked for now, if they
     are not in the page yet (they come once the hand has been still), so its
     card has its picture when it opens. A tap is over before this. */
  function askWatch() {
    if (!HOST && window.skriblLoadHelp && !window.SkriblHelpReady) window.skriblLoadHelp().catch(function () { /* its words alone, then */ });
  }
  function findWatch() {
    if (!watch) {
      watchEl = document.getElementById('helpWatch');
      watch = watchEl && watchEl.content ? watchEl.content : watchEl;
    }
    return watch;
  }
  var ready = null, payloads = {};
  function loadPlayer() {
    if (ready) return ready;
    ready = new Promise(function (done) {
      if (window.SkriblInline || !watch) { done(); return; }
      var css = document.createElement('link');
      css.rel = 'stylesheet'; css.href = watchEl.getAttribute('data-player-css');
      document.head.appendChild(css);
      var js = document.createElement('script');
      js.src = watchEl.getAttribute('data-player-js');
      js.onload = js.onerror = function () { done(); };
      document.head.appendChild(js);
    });
    return ready;
  }
  var h264 = (function () {
    try { return !!document.createElement('video').canPlayType('video/mp4; codecs="avc1.640028"'); } catch (e) { return true; }
  }());
  function picture(spec, box) {
    if (!findWatch()) return null;
    var light = document.documentElement.getAttribute('data-theme') === 'light';
    if (spec.clip) {
      var src = watch.querySelector('.learn-clip[data-clip-name="' + spec.clip + '"]');
      if (!src) return null;
      // The clip's own shape, so the outline hugs the whole screen it filmed:
      // a phone's tall screen stands in the middle of its frame, and a tool's
      // 4:3 (the tray's) fills the card's width, as a drawing's example does.
      var ratio = src.getAttribute('data-ratio') || '', wh = ratio.split('/');
      var wide = wh.length === 2 && +wh[0] >= +wh[1];
      var frame = document.createElement('div'); frame.className = wide ? 'lc-stage lc-clip' : 'lc-phone';
      var v = document.createElement('video');
      v.muted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true');
      if (ratio) v.style.aspectRatio = ratio;
      v.poster = src.getAttribute(light ? 'data-poster-light' : 'data-poster-dark');
      if (!reduce) { v.src = src.getAttribute('data-clip-' + (light ? 'light' : 'dark') + (h264 ? '' : '-webm')); v.autoplay = true; }
      frame.appendChild(v); box.appendChild(frame);
      return { stop: function () { v.pause(); v.removeAttribute('src'); } };
    }
    if (!spec.demo) return null;
    var card = watch.querySelector('.learn-card[data-demo-name="' + spec.demo + '"]');
    if (!card) return null;
    var stage = document.createElement('div'); stage.className = 'lc-stage';
    stage.innerHTML = card._learnPristine || card.querySelector('.learn-stage').innerHTML;
    box.appendChild(stage);
    var state = { p: null, gone: false };
    var url = card.getAttribute('data-demo');
    loadPlayer().then(function () {
      if (payloads[url]) return payloads[url];
      payloads[url] = fetch(url).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; });
      return payloads[url];
    }).then(function (payload) {
      if (state.gone || !payload || !window.SkriblInline) return;
      var p = window.SkriblInline.attach(stage.querySelector('.skribl-inline'), payload, { ambient: true });
      if (!p) return;
      /* THE CARD WEARS THE DRAWING'S GROUND (the edges, part three's
         leftover): under its transparent border, the pixel inside the line
         was the card's own colour, a rim between the line and the drawing.
         A phone's card wears its frame's tint for the same reason. */
      var g = p.ground && p.ground();
      if (g) box.style.setProperty('--pic-ground', g);
      p.setLoop(true); state.p = p;
      if (!reduce) p.play();
    });
    return { stop: function () { state.gone = true; if (state.p) state.p.pause(); } };
  }

  // ---- the card -------------------------------------------------------------
  var cardEl = null, current = null, leaveTimer = null;
  function more(spec) {
    close(false);
    // A host's More is its own help page (How it works, on the Skribl site).
    if (HOST) { if (HOST.more) window.location.assign(HOST.more); return; }
    if (typeof window.openHelpDrawer !== 'function') return;
    // More is Ask (lib/ask.js), asked about this button: once How it works' own
    // scripts are in (they come once the page is up: _skribl_vendor.html), so
    // the question is typed to something that is listening.
    function ask() {
      window.openHelpDrawer();
      var q = document.getElementById('helpSearch');
      setTimeout(function () {
        if (q) { q.value = spec.more || spec.name; q.dispatchEvent(new Event('input', { bubbles: true })); }
      }, 60);
    }
    if (window.skriblLoadHelp && !window.SkriblHelpReady) window.skriblLoadHelp().then(ask, ask);
    else ask();
  }
  // A TAP ON A CARD IS THE CARD'S OWN: it never reaches the page as a tap
  // away from the drawer, the tray or the picker it opened over. Got it shut
  // Flip's tray under it, so the next tool's card was a tap further away, and
  // a Show me step's Next shut the tray its last step had opened.
  function keep(card) {
    ['pointerdown', 'click'].forEach(function (t) { card.addEventListener(t, function (e) { e.stopPropagation(); }); });
  }
  // A CARD NEVER COVERS WHAT IT EXPLAINS (Tune's rows, after v330). Where it
  // fits on neither side of its button (an example's card over a row in the
  // middle of Tune), its picture gives up height: a phone's frame its spare
  // room first (about 90px), then the recording, or the drawing, grows
  // smaller, whole and at its own shape, down to PIC_MIN; with less room
  // than that the card goes without its picture, words and all still clear.
  // Every Tune row has an example (the owner: "1 2 and 3"), and a drawing's
  // card, which could not shrink, sat over Flip's Mirror row: the finger
  // lifting there pressed the card's More.
  var PIC_MIN = 120;
  function shrinkPic(pic, need) {
    // Whole pixels, rounded down: a card shrunk to a fraction over the room
    // (the Pad's Watching speed, 0.4px) went above, over its own row.
    var box = pic.firstChild, tall = box.offsetHeight, want = Math.floor(tall - need);
    if (box.classList.contains('lc-phone')) {
      var v = box.querySelector('video'), vh = v ? v.offsetHeight : 182;
      if (want >= vh + 16 || (v && want >= PIC_MIN)) {
        box.style.height = want + 'px';
        // The recording is content-box inside its line (2px): its width at
        // its own ratio for the height that is left.
        if (want < vh + 16) v.style.width = Math.floor((want - 18) * v.clientWidth / v.clientHeight) + 'px';
        return cardEl.offsetHeight;
      }
    } else if (want >= PIC_MIN) {
      box.style.width = Math.floor(want * box.offsetWidth / tall) + 'px';
      box.style.margin = '0 auto';
      return cardEl.offsetHeight;
    }
    if (current && current.ex) current.ex.stop();
    pic.remove();
    return cardEl.offsetHeight;
  }
  // Where it is to be seen, whatever the page keeps at its sides for a scrollbar (a desk's 10px each: a fixed left of 0 is the window's 10, so a card and a
  // tag stood that much right of their button, the arrow past its middle).
  function at(box, left, top) {
    box.style.left = left + 'px'; box.style.top = top + 'px';
    var off = Math.round(box.getBoundingClientRect().left - left);
    if (off) box.style.left = (left - off) + 'px';
  }
  function place(el) {
    var b = el.getBoundingClientRect();
    var w = cardEl.offsetWidth, h = cardEl.offsetHeight;
    // A TAB DOWN THE SIDE has its card at its left: over or under it, the card lay on the next tab, and a mouse on its way there was on the card, which stays.
    var tabs = el.closest('.side-tabs');
    if (tabs) {
      var top = Math.max(8, Math.min(innerHeight - h - 8, b.top + b.height / 2 - 34));
      cardEl.classList.add('lc-beside');
      at(cardEl, Math.max(12, tabs.getBoundingClientRect().left - w - 14), top);
      cardEl.style.setProperty('--lc-ay', Math.max(18, Math.min(h - 18, b.top + b.height / 2 - top)) + 'px');
      return;
    }
    var room = Math.max(b.top - 22, innerHeight - b.bottom - 22);
    var pic = cardEl.querySelector('.lc-pic');
    if (h > room && pic && pic.firstChild) h = shrinkPic(pic, h - room);
    var above = b.top - h - 14 >= 8 || b.bottom + h + 14 > innerHeight - 8;
    var left = Math.max(12, Math.min(innerWidth - w - 12, b.left + b.width / 2 - w / 2));
    at(cardEl, left, Math.max(8, above ? b.top - h - 14 : b.bottom + 14));
    cardEl.classList.toggle('lc-below', !above);
    cardEl.style.setProperty('--lc-ax', Math.max(18, Math.min(w - 18, b.left + b.width / 2 - left)) + 'px');
  }
  function open(target, how) {
    var hit = typeof target === 'string' ? specFor(document.querySelector(target) || document.body) : specFor(target);
    if (!hit) return false;
    close(false);
    var spec = hit.spec, el = hit.el;
    var desk = how === 'rest';
    cardEl = document.createElement('div');
    cardEl.className = 'lc-card';
    keep(cardEl);
    cardEl.setAttribute('role', 'dialog');
    cardEl.setAttribute('aria-labelledby', 'lcTitle');
    var pic = document.createElement('div'); pic.className = 'lc-pic';
    var body = document.createElement('div'); body.className = 'lc-body';
    body.innerHTML = '<p class="lc-t" id="lcTitle"></p><p class="lc-line"></p><div class="lc-foot">'
      + '<button type="button" class="lc-more">More</button>'
      + (desk ? '<span class="lc-hint">Move away to close</span>' : '<button type="button" class="lc-ok">Got it</button>')
      + '</div>';
    body.querySelector('.lc-t').textContent = spec.name;
    body.querySelector('.lc-line').textContent = spec.line;
    var rows = spec.trayDo && el.classList.contains('tool-tray-btn') ? spec.trayDo : spec.do;
    // A card whose button works one way under a finger and another under a
    // mouse says the mouse's way on a desk (Recolor: hold to aim, or point).
    if (!touchFirst && spec.deskDo && rows === spec.do) rows = spec.deskDo;
    if (rows && rows.length) {
      var dl = document.createElement('dl');
      dl.className = 'lc-do';
      rows.forEach(function (d) {
        var row = document.createElement('div');
        var dt = document.createElement('dt'); dt.textContent = d[0];
        var dd = document.createElement('dd'); dd.textContent = d[1];
        row.appendChild(dt); row.appendChild(dd); dl.appendChild(row);
      });
      body.querySelector('.lc-line').after(dl);
    }
    cardEl.appendChild(pic); cardEl.appendChild(body);
    document.body.appendChild(cardEl);
    var ex = picture(spec, pic);
    if (!ex) pic.remove();
    current = { spec: spec, el: el, how: how, ex: ex };
    el.classList.add('lc-target');
    document.body.classList.add('lc-open');
    place(el);
    body.querySelector('.lc-more').addEventListener('click', function () { more(spec); });
    var ok = body.querySelector('.lc-ok');
    if (ok) ok.addEventListener('click', function () { close(true); });
    if (desk) {
      cardEl.addEventListener('pointerenter', function () { clearTimeout(leaveTimer); });
      cardEl.addEventListener('pointerleave', leaveSoon);
    } else if (ok) {
      ok.focus({ preventScroll: true });
    }
    return true;
  }
  function close(refocus) {
    clearTimeout(leaveTimer);
    cancelRest();
    if (!cardEl) return;
    if (current && current.ex) current.ex.stop();
    if (current) current.el.classList.remove('lc-target');
    var back = current && refocus && current.how !== 'rest' ? current.el : null;
    cardEl.remove(); cardEl = null; current = null;
    if (!tagLayer) document.body.classList.remove('lc-open');
    if (back && shown(back)) back.focus({ preventScroll: true });
  }
  function leaveSoon() {
    clearTimeout(leaveTimer);
    leaveTimer = setTimeout(function () { if (current && current.how === 'rest') close(false); }, GRACE);
  }

  // ---- Show me: an answer's steps, each on its real button (lib/ask.js) -------
  // The same card, with the answer's name over it, a dot for each step, Back
  // to Ask and Next. Tapping the lit button goes on by itself. A step whose
  // button is not on the screen (yet: a drawer still opening) is waited for a
  // moment, then said in words above the dock, with no arrow.
  function steps(list, opts) {
    var i = 0;
    function render(tries) {
      var st = list[i];
      var el = st.sel ? Array.prototype.find.call(document.querySelectorAll(st.sel), shown) : null;
      if (st.sel && !el && (tries || 0) < 8) { setTimeout(function () { render((tries || 0) + 1); }, 150); return; }
      close(false);
      var last = i === list.length - 1;
      cardEl = document.createElement('div');
      cardEl.className = 'lc-card lc-step' + (el ? '' : ' lc-free');
      keep(cardEl);
      cardEl.setAttribute('role', 'dialog');
      cardEl.setAttribute('aria-labelledby', 'lcTitle');
      cardEl.innerHTML = '<div class="lc-body"><div class="lc-kick"><span class="lc-k"></span><span class="lc-dots" aria-hidden="true">'
        + list.map(function (x, k) { return '<i' + (k === i ? ' class="on"' : '') + '></i>'; }).join('') + '</span></div>'
        + '<p class="lc-t" id="lcTitle"></p><p class="lc-line"></p><div class="lc-foot">'
        + '<button type="button" class="lc-more">Back to Ask</button><button type="button" class="lc-ok"></button></div></div>';
      cardEl.querySelector('.lc-k').textContent = opts.title + ' \u00b7 ' + (i + 1) + ' of ' + list.length;
      cardEl.querySelector('.lc-t').textContent = st.name;
      cardEl.querySelector('.lc-line').innerHTML = st.html;   // the answers' own words (lib/ask.js), not anyone's input
      cardEl.querySelector('.lc-ok').textContent = last ? 'Done' : 'Next';
      document.body.appendChild(cardEl);
      current = { spec: { name: st.name }, el: el || document.body, how: 'step', ex: null };
      document.body.classList.add('lc-open');
      if (el) { el.classList.add('lc-target'); place(el); }
      else {
        var dock = document.getElementById('penToolBtn'), b = dock ? dock.getBoundingClientRect() : { top: innerHeight - 80 };
        cardEl.style.left = Math.max(12, (innerWidth - cardEl.offsetWidth) / 2) + 'px';
        cardEl.style.top = Math.max(8, b.top - cardEl.offsetHeight - 16) + 'px';
      }
      var go = function () { if (last) close(false); else { i++; render(0); } };
      cardEl.querySelector('.lc-ok').addEventListener('click', go);
      cardEl.querySelector('.lc-more').addEventListener('click', function () { close(false); if (opts.back) opts.back(); });
      if (el) el.addEventListener('click', function () {
        setTimeout(function () { if (current && current.how === 'step' && current.el === el) go(); }, 350);
      }, { once: true });
      cardEl.querySelector('.lc-ok').focus({ preventScroll: true });
    }
    render(0);
  }

  // ---- holding (touch) -----------------------------------------------------
  // HOLDING SELECTS NOTHING (the owner, on the iPhone, of Tune's rows: a held
  // row selected its words, with Copy and Look Up beside the card). Everything
  // a card names is marked (data-lc-hold), and so are the tag-only ones, whose
  // hold keeps an old job (a Flip page lifting); styles.css takes selection,
  // the system's callout and the magnifier from what is marked. Marked from
  // the cards' own list, so a card cannot come without it: a list of ids kept
  // by hand in styles.css had the bar's buttons and not the rows, the drawer's
  // tiles or the pages that came later. Marked when the page is whole, and as
  // anything is added (a Flip page), so it is marked before its first touch.
  var HOLDS = CARDS.map(function (c) { return c.sel; }).join(', ');
  function markIn(root) {
    if (!root || root.nodeType !== 1) return;
    if (root.matches(HOLDS) && !root.hasAttribute('data-lc-hold')) root.setAttribute('data-lc-hold', '');
    var els = root.querySelectorAll(HOLDS);
    for (var i = 0; i < els.length; i++) if (!els[i].hasAttribute('data-lc-hold')) els[i].setAttribute('data-lc-hold', '');
  }
  function markAll() { markIn(document.documentElement); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', markAll);
  else markAll();
  if (typeof MutationObserver !== 'undefined') {
    new MutationObserver(function (records) {
      for (var i = 0; i < records.length; i++) {
        var added = records[i].addedNodes;
        for (var j = 0; j < added.length; j++) if (added[j].nodeType === 1) markIn(added[j]);
      }
    }).observe(document.documentElement, { childList: true, subtree: true });
  }
  var hold = null, swallowUntil = 0;
  // (Undo and Redo, grey, take no pointer, and it lands on the bar they are in: they are found by where it came down.)
  function greyAt(e) {
    var b = Array.prototype.filter.call(document.querySelectorAll('.undo-btn:disabled, #undo:disabled, #redo:disabled'), function (n) {
      var r = n.getBoundingClientRect();
      return e.clientX >= r.left && e.clientX <= r.right && e.clientY >= r.top && e.clientY <= r.bottom && shown(n);
    })[0];
    return b ? specFor(b) : null;
  }
  document.addEventListener('pointerdown', function (e) {
    if (!live) return;
    if (cardEl && !cardEl.contains(e.target) && !(current && current.el.contains(e.target))) close(false);
    if (e.pointerType === 'mouse') { cancelRest(); return; }
    var hit = specFor(e.target) || greyAt(e);
    // A GREY BUTTON'S CARD OPENS TOO (call 3's mock: Snap and the beat click
    // are grey until there is a beat, and a grey button is where someone asks
    // why; a desk's rest already opened it, a phone's hold did not).
    if (!hit || hit.spec.tagOnly || !cardsOn() || hit.spec.goes && window.SkriblTakeBack && !hit.el.disabled) return;
    var x = e.clientX, y = e.clientY, id = e.pointerId;
    if (hold) dropHold();
    hold = { id: id, x: x, y: y, a: setTimeout(askWatch, 150), t: setTimeout(function () {
      hold = null;
      if (open(hit.el, 'hold')) swallowUntil = Date.now() + 1500;
    }, HOLD) };
  }, true);
  function dropHold() { clearTimeout(hold.t); clearTimeout(hold.a); hold = null; }
  document.addEventListener('pointermove', function (e) {
    if (hold && e.pointerId === hold.id && Math.hypot(e.clientX - hold.x, e.clientY - hold.y) > MOVE) dropHold();
  }, true);
  function endHold(e) {
    if (hold && e.pointerId === hold.id) dropHold();
  }
  document.addEventListener('pointerup', endHold, true);
  document.addEventListener('pointercancel', endHold, true);
  // The lift after a card opened is not a press: its click is swallowed once.
  document.addEventListener('click', function (e) {
    if (swallowUntil && Date.now() < swallowUntil && current && current.el.contains(e.target)) {
      e.preventDefault(); e.stopImmediatePropagation(); swallowUntil = 0;
    }
  }, true);
  // No system callout or context menu on a button that holds a card. A
  // host's cards sit on links too (the Skribl site's mark, its bar, Letters):
  // a mouse's own menu there (Open in a new tab) is the mouse's, so on a
  // host's page only a finger's long press is kept from it. The editors'
  // buttons are as they were.
  var lastPointer = '';
  document.addEventListener('pointerdown', function (e) { lastPointer = e.pointerType; }, true);
  document.addEventListener('contextmenu', function (e) {
    var hit = live && cardsOn() && specFor(e.target);
    if (!hit || hit.spec.tagOnly) return;
    if (HOST && lastPointer === 'mouse') return;
    e.preventDefault();
  }, true);

  // ---- resting (mouse) -------------------------------------------------------
  var rest = null;
  function cancelRest() {
    if (!rest) return;
    clearTimeout(rest.t);
    clearTimeout(rest.a);
    rest = null;
  }
  document.addEventListener('pointerover', function (e) {
    if (!live || e.pointerType !== 'mouse' || document.body.classList.contains('stroking') || !cardsOn()) return;
    var hit = specFor(e.target);
    if (!hit) return;
    if (current && current.el === hit.el) { clearTimeout(leaveTimer); return; }
    if (rest && rest.el === hit.el) return;
    cancelRest();
    rest = { el: hit.el, a: setTimeout(askWatch, 600), t: setTimeout(function () { if (rest && rest.el === hit.el) open(hit.el, 'rest'); }, REST) };
  }, true);
  document.addEventListener('pointerout', function (e) {
    if (!rest && !(current && current.how === 'rest')) return;
    var from = specFor(e.target), to = e.relatedTarget;
    if (rest && from && from.el === rest.el && !(to && rest.el.contains(to))) cancelRest();
    if (current && current.how === 'rest' && from && from.el === current.el && !(to && (current.el.contains(to) || (cardEl && cardEl.contains(to))))) leaveSoon();
  }, true);

  // ---- the name tags ---------------------------------------------------------
  var tagLayer = null;
  function tags(on) {
    if (on === undefined) on = !tagLayer;
    if (tagLayer) { tagLayer.remove(); tagLayer = null; }
    if (!on) { if (!cardEl) document.body.classList.remove('lc-open'); return false; }
    askWatch();
    close(false);
    tagLayer = document.createElement('div');
    tagLayer.className = 'lc-tags';
    var placed = [];
    CARDS.forEach(function (spec) {
      var el = Array.prototype.find.call(document.querySelectorAll(spec.sel), shown);
      if (!el) return;
      var t = document.createElement('button');
      t.type = 'button'; t.className = 'lc-tag'; t.textContent = spec.tag;
      t.setAttribute('aria-label', 'What is ' + spec.name + '?');
      t.addEventListener('click', function () { tags(false); open(el, 'tag'); });
      tagLayer.appendChild(t);
      placed.push({ t: t, el: el, spec: spec });
    });
    var banner = document.createElement('div');
    banner.className = 'lc-banner';
    banner.innerHTML = '<div><p class="lc-t"></p><p class="lc-line"></p></div><button type="button" class="lc-ok">Done</button>';
    banner.querySelector('.lc-t').textContent = 'Tap a name to learn it';
    banner.querySelector('.lc-line').textContent = touchFirst ? 'Or hold any button, any time.' : 'Or rest on any button. ? shows the names.';
    banner.querySelector('.lc-ok').addEventListener('click', function () { tags(false); });
    tagLayer.appendChild(banner);
    document.body.appendChild(tagLayer);
    document.body.classList.add('lc-open');
    // Each tag above its button (below, for the header's), then nudged up a
    // row while it overlaps one already placed.
    // A row already named in words (Tune's) has its tag over that name, the
    // word lit, its foot on the name's so the line under it shows: placed
    // above a row the width of the sheet, each tag sat in the row before.
    var rects = [];
    placed.forEach(function (p) {
      var name = p.spec.tagAt && p.el.querySelector(p.spec.tagAt);
      if (name) {
        var n = name.getBoundingClientRect(), tw = p.t.offsetWidth, th = p.t.offsetHeight;
        var nl = Math.max(6, Math.min(innerWidth - tw - 6, n.left - 10)), nt = n.bottom + 1 - th;
        at(p.t, nl, nt);
        rects.push({ l: nl, r: nl + tw, t: nt, b: nt + th });
        return;
      }
      var b = p.el.getBoundingClientRect(), w = p.t.offsetWidth, h = p.t.offsetHeight;
      var tabs = p.el.closest('.side-tabs');
      if (tabs) {
        var tl = tabs.getBoundingClientRect().left - w - 8, tt = Math.round(b.top + (b.height - h) / 2);
        at(p.t, tl, tt); rects.push({ l: tl, r: tl + w, t: tt, b: tt + h });
        return;
      }
      var below = b.top < innerHeight / 3;
      var left = Math.max(6, Math.min(innerWidth - w - 6, b.left + b.width / 2 - w / 2));
      var top = below ? b.bottom + 6 : b.top - h - 6;
      for (var k = 0; k < 6; k++) {
        var hitR = rects.some(function (r) { return left < r.r + 4 && left + w + 4 > r.l && top < r.b + 3 && top + h + 3 > r.t; });
        if (!hitR) break;
        top += below ? h + 4 : -(h + 4);
      }
      at(p.t, left, top);
      rects.push({ l: left, r: left + w, t: top, b: top + h });
    });
    // THE BANNER GOES WHERE NO TAG IS: under the header's tags as a rule, and
    // at the foot of the screen when a sheet at the top (Tune) has tags
    // there; it stays up top if the foot is busier still.
    var hits = function () {
      var r = banner.getBoundingClientRect();
      return rects.filter(function (q) { return q.l < r.right && q.r > r.left && q.t < r.bottom && q.b > r.top; }).length;
    };
    var atTop = hits();
    if (atTop) {
      banner.style.top = 'auto'; banner.style.bottom = 'calc(20px + env(safe-area-inset-bottom, 0px))';
      if (hits() > atTop) { banner.style.top = ''; banner.style.bottom = ''; }
    }
    var first = tagLayer.querySelector('.lc-tag');
    if (first && !touchFirst) first.focus({ preventScroll: true });
    return true;
  }

  // ---- the first-time note -------------------------------------------------
  function note(forceShow) {
    try { if (!forceShow && localStorage.getItem(NOTE_KEY) === '1') return false; } catch (e) { return false; }
    if (!forceShow && !cardsOn()) return false;
    var dock = document.getElementById('penToolBtn');
    if (!dock) return false;
    var n = document.createElement('div');
    n.className = 'lc-note'; n.setAttribute('role', 'status');
    n.innerHTML = '<span class="lc-note-ic" aria-hidden="true"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M20.6 13.4l-7.2 7.2a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="8" cy="8" r="1.5"/></svg></span><p class="lc-line"></p><button type="button" class="lc-ok">Got it</button>';
    // And once, where the little book is (lib/book.js), which never opens
    // by itself (owner: "as long as it's kind").
    n.querySelector('.lc-line').textContent = (touchFirst ? 'Hold any button to see what it does.'
      : 'Rest on any button to see what it does. Press ? to name them all.')
      + ' New here? There\u2019s a little book in ' + ((window.SKRIBL_WORDS || {}).how || 'How it works') + '.';
    var done = function () { try { localStorage.setItem(NOTE_KEY, '1'); } catch (e) {} n.remove(); };
    n.querySelector('.lc-ok').addEventListener('click', done);
    document.body.appendChild(n);
    var b = dock.getBoundingClientRect();
    n.style.top = Math.max(8, b.top - n.offsetHeight - 12) + 'px';
    return true;
  }

  // ---- keys, and getting out of the way --------------------------------------
  document.addEventListener('keydown', function (e) {
    if (!live) return;
    if (e.key === 'Escape') {
      if (cardEl) { close(true); e.stopPropagation(); }
      else if (tagLayer) { tags(false); e.stopPropagation(); }
      return;
    }
    if (e.key !== '?' || e.ctrlKey || e.metaKey || e.altKey) return;
    // The name tags are the editors' (their ? and How it works' Name every
    // button); a host's page keeps its keys.
    if (HOST) return;
    var t = e.target;
    if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    var drawer = document.getElementById('helpDrawer');
    if (document.querySelector('[aria-modal="true"]:not([hidden])') && drawer && !drawer.hidden) return;
    e.preventDefault();
    tags();
  }, true);
  // A drawer that opens beside the drawing says resize itself (lib/drawers.js), and the press that opened it may be a Show me step's own: its next step comes.
  window.addEventListener('resize', function (e) {
    if (!e.isTrusted && current && current.how === 'step') return;
    close(false); if (tagLayer) tags(false);
  });

  // IT WIRES ITSELF: How it works' Name every button and the first-time note
  // are hooked up once the page is parsed. Nothing on the page reads
  // window.SkriblLearnCard; it is there for the suites that ask
  // (verify_learncard, verify_contrast), as harness/verify_surfaces records.
  function setCardsOn(on) {
    try { localStorage.setItem(OFF_KEY, on ? '0' : '1'); } catch (e) {}
    if (!on) { close(false); cancelRest(); }
    syncSwitch();
  }
  function syncSwitch() {
    var on = cardsOn();
    var seg = document.getElementById('cardSeg');
    if (seg) Array.prototype.forEach.call(seg.querySelectorAll('button'), function (b) {
      b.classList.toggle('on', (b.getAttribute('data-cards') === 'on') === on);
    });
    var gesture = document.getElementById('cardSegSub');
    if (gesture) gesture.textContent = touchFirst ? 'Hold a button' : 'Rest on a button';
    var sub = document.querySelector('#learnNames .learn-names-sub');
    if (sub) sub.textContent = !on ? 'Help cards are off, in Settings'
      : touchFirst ? 'Or hold any button to learn it' : 'Or rest on any button, or press ?';
    var ask = document.getElementById('helpAskButtons');
    if (ask) ask.textContent = on ? 'Or ask the buttons themselves: hold one, or rest your pointer on it.'
      : 'Or turn on Help cards, in Settings, and ask the buttons themselves.';
  }
  window.addEventListener('storage', function (e) { if (e.key === OFF_KEY) syncSwitch(); });
  document.addEventListener('skribl:help', syncSwitch);   // How it works' pages have come (helppages.py), and say it too

  document.addEventListener('DOMContentLoaded', function () {
    var cseg = document.getElementById('cardSeg');
    if (cseg) cseg.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (b) setCardsOn(b.getAttribute('data-cards') === 'on');
    });
    syncSwitch();
    // Heard on the page, not on the button: How it works' pages, which hold it,
    // come after this.
    document.addEventListener('click', function (e) {
      if (!e.target.closest || !e.target.closest('#learnNames')) return;
      if (typeof window.closeHelpDrawer === 'function') window.closeHelpDrawer();
      setTimeout(function () { tags(true); }, 420);
    });

    if (live && !HOST && window.top === window && !/[?&]compose=1\b/.test(location.search)) {
      var helloComing = !!document.getElementById('skriblHello');
      // One welcome at a time: while a first-use hint (lib/hints.js) is up,
      // the note waits for it to go; if it is still up after a while, the note
      // comes on another visit.
      var tries = 0;
      var later = function () {
        var hint = Array.prototype.some.call(document.querySelectorAll('.skribl-hint'), function (h) {
          return !h.hidden && h.getClientRects().length && getComputedStyle(h).visibility !== 'hidden';
        });
        if (!hint) { note(false); return; }
        if (++tries < 20) setTimeout(later, 1500);
      };
      if (!helloComing) setTimeout(later, 1500);
    }
  });

  window.SkriblLearnCard = {
    open: function (t) { return open(t, 'tag'); }, close: function () { close(false); },
    steps: steps, picture: picture, posting: posting,
    tags: tags, note: note, cards: CARDS, holds: HOLDS, host: !!HOST,
    isOpen: function () { return !!cardEl; },
    on: cardsOn, setOn: setCardsOn
  };
}());
