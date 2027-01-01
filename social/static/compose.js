/* THE COMPOSER (docs/SOCIAL-SITE.md section 17, part two's first piece; the
 * owner's "Yes", Nov 14, to the mock beside Bluesky's new-post screen, B,
 * and to one drawing, one conversation). _compose.html is its markup and its
 * words, compose.py its server side.
 *
 * ONE MAKE, EVERYWHERE. The bar's Make on a phone, the rail's on a desk, and
 * anything else that says it makes something ([data-make]: Activity's "Make
 * a skribl") open the composer, Make's own sheet made tall (social.js's
 * SocialSheet: it glides, a desk's card rises a little as it fades in, Reduce
 * Motion fades it where it sits; a tap outside, Esc and a swipe down put it
 * away, as Cancel does; Tab stays in it). Home has no box of its own (the
 * owner, Nov 14: "Why not make as way to post?"): Make is the way to post.
 * Opened, the words' field has focus, so
 * a phone's keyboard comes up with it, and the sheet rides above the keyboard.
 * Cancel keeps what is in it for as long as the page is open: the next Make
 * shows it again.
 *
 * WHAT IS ATTACHED is one thing (a post is words and one drawing), each kind
 * saying what Post sends: a drawing Draw or Flip handed back, or a draft
 * added from its editor ({payload}); one of your older drawings, shared
 * outside a post ({skribl: its id}), whose hearts and comments come with it
 * (posts.post_new). A quote post will be a kind of its own here (part two,
 * item 3), opening this same sheet with the post attached. The drawing plays
 * as soon as it is attached (never under Reduce Motion), in Skribl's
 * in-post player, the same one the post will have, with Edit drawing (a
 * drawing made here; an older one is posted as it is) and Remove. With one
 * attached, a tool says so rather than adding a second.
 *
 * A QUOTE (reposts; the owner's "All yes", Nov 14): the repost sheet's Quote
 * opens this sheet through window.SocialComposer.quote, the post (or a
 * drawing shown outside a post, or since the comment thread's step 3 a
 * comment or a reply) small under the words, which say "Add your words, or
 * draw something…"; a drawing added sits between them. Words alone are
 * enough (the original brings its drawing), so POST wakes once there are
 * words or a drawing, and sends what it quotes ({quote: the post's
 * address}, {quote_drawing: the drawing's id}, or {quote_comment: the
 * comment's address}) with them. Make opens the sheet without the quote: a
 * quote is the Quote door's.
 *
 * POST is dim until there are words or a drawing (aria-disabled: still a
 * button, so a press says what is missing, as the editors' Add does in
 * compose mode). WORDS ALONE ARE A POST (the owner's "I like your pick",
 * Nov 16, to A on the words-only mock), as they are a comment.
 * It sends the words and the attachment to the site (/posts, the page's
 * token in X-Social-CSRF) and goes to the new post's page; nothing is posted
 * before. The characters left are said at the tools' end, 500 to start.
 *
 * YOURS, "Use one you made": the sheet's words fade out and the picker fades
 * in (and back), the sheet keeping its size, so nothing jumps; under Reduce
 * Motion the same fades, which move nothing. Its one pill (social.js's
 * SocialPill) shows your drafts or your drawings shared outside a post,
 * each list asked for the first time it is shown (/make/yours), Drawings a
 * page at a time with Load more. A draft opens in the editor that made it,
 * over the composer, with the draft on its canvas (composehost's openDraft:
 * a draft is the editor's own work, and only the editor builds what a post
 * carries); closing the editor is back in the picker, and Add to post brings
 * it back attached, the words in place under the editor as it goes. A
 * drawing is attached at once, as it is.
 *
 * A DRAFT'S TILE ON YOUR PROFILE (the owner's "All yes", Nov 19, to the walk
 * of Save and Drafts): the tile on your Drafts tab was a plain link to the
 * editor by itself, out of the site with no way back, its button "Post to
 * Skribl". A tap on it now opens the draft INSIDE A POST, as the picker's
 * own tile does (window.SocialComposer.draft, below): this sheet opens with
 * the editor over it, and until Add brings something the sheet is NOT
 * PAINTED, nor its scrim (.is-under, social.css): the editor is all that is
 * seen rising, on a phone and on a desk, where two cards fading in at once
 * showed this one through the editor's for a moment. Add brings the draft
 * back attached, the sheet there under the editor as it goes; put away
 * without Add (its ×, a tap beside a desk's card) the sheet goes with it,
 * still unseen, and you are back on your drafts, where you were. The tile
 * is still a link to the editor's own address: a new tab, or a page without
 * this script, opens it there.
 *
 * MENTIONS (the owner's "All yes", Nov 15): an @ typed in the words shows the
 * list of people under the line, mentions.js's, as in a comment's box.
 *
 * HER SAY, WHO CAN DRAW BACK (the owner's "All yes to everything", Nov 20, to
 * the Her say mock; _who.html has the words). Under a drawing that can be
 * drawn back on (drawableHere, the site's own rule read here), one quiet
 * line: "Anyone can draw back · Change". Change opens Settings' pill where
 * the line stood, growing into its room (a fade where it stands under Reduce
 * Motion); a tap on a choice is the choice, and Post sends it with the post
 * ({drawback_by}). Put away and opened again, the sheet shows the line
 * again, saying what was chosen. A drawing removed takes its choice with
 * it: the next one starts at Everyone.
 *
 * The words are the page's ([data-compose-said]): this file says nothing of
 * its own.
 */
(function () {
  'use strict';
  var doc = document;
  var wrap = doc.getElementById('composeSheet');
  if (!wrap || !window.SocialSheet) return;

  var WORDS = {};
  Array.prototype.forEach.call(doc.querySelectorAll('[data-compose-said] [data-word]'), function (w) {
    WORDS[w.getAttribute('data-word')] = w.textContent;
  });
  function say(key) { return WORDS['cmp_' + key] || ''; }
  function tell(box, text) {
    if (!box) return;
    box.textContent = text || '';
    box.hidden = !text;
  }
  var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
  var token = tokenMeta ? tokenMeta.getAttribute('content') : '';
  var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  function still() { return !!(reduced && reduced.matches); }
  function q(sel) { return wrap.querySelector(sel); }
  function all(sel, root) { return Array.prototype.slice.call((root || wrap).querySelectorAll(sel)); }

  var write = q('[data-compose-view="write"]'), pick = q('[data-compose-view="pick"]');
  var words = q('[data-compose-words]'), left = q('[data-compose-left]');
  var postBtn = q('[data-compose-post]'), sayBox = q('[data-compose-say]');
  var draftWrap = q('[data-compose-draft]'), draftBox = draftWrap.querySelector('.skribl-inline');
  var editBtn = q('[data-compose-edit]'), removeBtn = q('[data-compose-remove]');
  var tools = all('[data-compose-open]'), yoursBtn = q('[data-compose-yours]');
  var backBtn = q('[data-compose-back]'), pill = q('[data-compose-pill]');
  var moreBtn = q('[data-compose-more]'), pickSay = q('[data-compose-pick-say]');
  var lists = {};
  all('[data-compose-list]').forEach(function (l) { lists[l.getAttribute('data-compose-list')] = l; });
  /* THE LIMIT, COUNTED AS THE SERVER COUNTS (posts.check_words: NFC, each
     line's spaces tidied, blank lines run together, a character as a code
     point; the Bluesky diagnostic, Nov 28). A maxlength cut a long paste
     short without a word, and counted an emoji as two where the server
     counts one. Nothing is cut now: past the limit the count says how many
     over, and Post says it is a little long. */
  var LIMIT = +(words.getAttribute('data-limit')) || 500;
  function counted(v) {
    var t = String(v || '');
    if (t.normalize) t = t.normalize('NFC');
    var lines = [];
    t.replace(/\r\n?/g, '\n').split('\n').forEach(function (l) {
      l = l.split(/\s+/).filter(Boolean).join(' ');
      if (l || (lines.length && lines[lines.length - 1])) lines.push(l);
    });
    while (lines.length && !lines[lines.length - 1]) lines.pop();
    return Array.from(lines.join('\n')).length;
  }

  /* What is attached: { kind: 'payload', payload, over, door, made, at } (the
     editor over the page it came from, what that was opened for, which editor
     made it, when it was handed over: WHAT EACH EDITOR IS OPENED FOR, below)
     or { kind: 'skribl', id }. */
  var att = null;
  var quoted = null;    // what is quoted: { kind: 'p' (a post), 's' (a drawing) or 'c' (a comment), id }
  var back = null;      // DRAW BACK: what is drawn back on, { id, first, payload } (drawBack below)
  var quoteBox = q('[data-compose-quote]');
  var player = null;    // its player (SkriblInline)
  var sending = false;
  var view = 'write';
  var tiled = null;     // the editor a draft's tile ON THE PAGE opened with this sheet (draft, below)
  /* Where it starts: the person's own "New posts start as…" (Settings). */
  var WHO_START = wrap.getAttribute('data-who-start') || 'everyone';
  var who = WHO_START; // HER SAY: who can draw back on what is attached ('everyone', 'follow', 'nobody')
  var whoWrap = q('[data-compose-who]'), whoLine = q('[data-compose-who-line]'), whoCard = q('[data-compose-who-card]');
  var whoWords = q('[data-compose-who-words]');
  var whoSw = whoCard ? whoCard.querySelector('[data-who-switch]') : null;
  var whoSay = whoCard ? whoCard.querySelector('[data-who-say]') : null;
  var SW = window.SocialSwitch;

  /* A PHONE OPENS IT CALM (the owner, Nov 20, with two pictures of it on
     their iPhone: "Ours opens like 1st shot and should start like 2nd
     screenshot. That part looks great."). The words took focus as the sheet
     rose, so a phone raised its keyboard before anybody had chosen to type:
     the sheet at half its height, Home showing between its foot and the
     keys, and Draw, Flip and Yours squeezed against them. On a device whose
     keyboard is on its screen (a finger's: no hover, a coarse pointer),
     focus goes to the sheet itself, so a screen reader is in the dialog and
     hears its name, and the keyboard comes when the words are tapped. With
     a keyboard of its own (a desk, a laptop, a tablet with one attached) the
     words take focus as they did: you can type at once. */
  var fingers = window.matchMedia ? window.matchMedia('(hover: none) and (pointer: coarse)') : null;
  var paper = q('.make-sheet');
  function calm() { return !!(fingers && fingers.matches && paper); }

  var openers = all('[data-make]', doc);
  var sheet = window.SocialSheet(wrap, {
    openers: openers, doorCloses: false, ownTouch: '.cmp-scroll, .cmp-lists',
    first: function () { return view === 'pick' ? backBtn : (calm() ? paper : words); },
    onSettled: function () {
      /* EDITING, put away unsaved: the composer as it was before. */
      if (editing && !editing.art && !sending) stopEditing();
      /* Gone with a draft's editor, unseen to the end: seen again next time. */
      wrap.classList.remove('is-under');
      /* Put away, it opens on the words next time. */
      if (view !== 'write') show('write', true);
      tell(pickSay, '');
      lift();
      /* Who can draw back: the line again, saying what was chosen. */
      whoFold();
    }
  });

  /* ---- the words: they grow, and say how many are left ---------------------- */
  function grow() {
    words.style.height = 'auto';
    if (words.scrollHeight) words.style.height = words.scrollHeight + 'px';
    var n = LIMIT - counted(words.value), sr = left.parentNode && left.parentNode.querySelector('.sr');
    left.textContent = n >= 0 ? String(n) : say('over').replace('{n}', String(-n));
    if (sr) sr.hidden = n < 0;
  }
  words.addEventListener('input', function () { grow(); ready(); keep(); });
  /* MORE BELOW IS SAID BY THE SHEET'S OWN EDGE (the owner's yes, Dec 24: the
     Fade). Where the scroll still holds something under its foot, its last
     34px fade into the sheet (social.css, .cmp-scroll.is-more), by as much
     as is left to see: whole with 34px or more below, less over the last of
     the way down, gone at the end. So it comes clear as it is scrolled and
     never pops. Read again whenever the scroll or anything in it changes its
     size: a drawing attached or taken off, the rows under it, a line typed,
     the keyboard, the screen turned. */
  var scroller = q('.cmp-scroll');
  function more() {
    if (!scroller) return;
    var below = scroller.scrollHeight - scroller.clientHeight - scroller.scrollTop;
    var by = below > 1 ? Math.min(1, below / 34) : 0;
    scroller.classList.toggle('is-more', by > 0);
    if (by > 0) scroller.style.setProperty('--cmp-more', by.toFixed(2)); else scroller.style.removeProperty('--cmp-more');
  }
  if (scroller) {
    scroller.addEventListener('scroll', more, { passive: true });
    if (window.ResizeObserver) {
      var sized = new ResizeObserver(more);
      sized.observe(scroller);
      Array.prototype.forEach.call(scroller.children, function (c) { sized.observe(c); });
    }
  }
  /* CTRL+ENTER (⌘+Enter on a Mac) posts, as Post does (the Bluesky
     diagnostic, Nov 28): a keyboard need not go to the button. Enter alone
     is a new line, as ever. */
  words.addEventListener('keydown', function (e) {
    if (e.key !== 'Enter' || !(e.ctrlKey || e.metaKey) || e.isComposing) return;
    e.preventDefault();
    postBtn.click();
  });
  grow();

  /* ---- an @ typed: the list of people under the line (mentions.js) ------- */
  if (window.SocialMentions) window.SocialMentions(words, q('#composeMentions'));

  /* ---- a phone's keyboard: the sheet's foot rides above it ------------------
     social.js's SocialKeyboard reads it (--cmp-kb), and reads it again until
     it rests, as a comment's sheet does (comments.js). */
  var keyboard = window.SocialKeyboard(wrap, 'cmp-kb', function () { return sheet.isOpen(); });
  function lift() { keyboard.watch(); }

  /* ---- what is attached ----------------------------------------------------- */
  /* Ready to post: a drawing; or quoting, words or a drawing. */
  function can() {
    if (back) return !!att;
    return !!att || !!words.value.trim();
  }
  function ready() {
    postBtn.setAttribute('aria-disabled', can() ? 'false' : 'true');
  }
  function playIt() {
    if (player && player.play && !still()) player.play();
  }
  function attachPayload(payload, over, lines, at) {
    /* `lines`: where a viewer starts and what shows before Play, in the
       editor's words (WHAT IT SHOWS, below). */
    att = { kind: 'payload', payload: payload, over: over, lines: lines || null,
            door: over.what || 'post', made: over.pad.editor(), at: at == null ? Date.now() : at };
    /* A draft added from the picker: the words come back under the editor as
       it goes, unseen (it still covers the sheet in this frame). */
    if (view !== 'write') show('write', true);
    shown(true);
    editBtn.hidden = false;
    /* A draw-back plays as it will be posted: theirs, then yours (the site
       joins the two when it posts: drawback.py; joined() is its preview). */
    var shows = back && back.payload ? joined(back.payload, payload) : payload;
    player = window.SkriblInline ? window.SkriblInline.attach(draftBox, shows) : null;
    if (window.SocialGround) window.SocialGround(draftWrap, player);
    keep();
    if (restoring) return;    // put back unseen (KEPT, below): nothing plays, nothing takes focus
    playIt();
    editBtn.focus({ preventScroll: true });
  }
  function attachSkribl(id, payload) {
    att = { kind: 'skribl', id: id, shows: payload };
    shown(true);
    /* AN OLDER DRAWING IS POSTED AS IT IS, so its conversation can come with
       it: nothing to edit here. */
    editBtn.hidden = true;
    player = window.SkriblInline ? window.SkriblInline.attach(draftBox, payload) : null;
    if (window.SocialGround) window.SocialGround(draftWrap, player);
    keep();
    if (!restoring) playIt();
  }
  function shown(on) {
    draftWrap.hidden = !on;
    /* WITH A DRAWING ATTACHED THE WORDS START TWO LINES TALL (the owner's yes,
       Dec 24, "Three small looks is yes to all": Fit), so a draw-back's four
       quiet rows under the drawing are whole on the owner's phone; at three
       and a half the fourth was cut through its words. One row of its own
       and the sheet's floor for it (social.css, .cmp.has-drawing): it still
       grows with what is typed (grow). */
    wrap.classList.toggle('has-drawing', !!on);
    words.rows = on ? 1 : 3;
    grow();
    tell(sayBox, '');
    ready();
    whoFit();
    showsFit();
    itsFit();
  }
  /* `gone`: taken out by the person, so nothing of it is kept; else it waits
     where it was drawn, for whatever it was drawn for (kept as it is drawn). */
  function unattach(gone) {
    if (att && att.over) {
      if (gone) att.over.forget(att.door, att.made);
      att.over.pad.clear();
    }
    if (player && player.pause) player.pause();
    att = null;
    player = null;
    if (window.SocialGround) window.SocialGround(draftWrap, null);
    /* Its choice of who can draw back goes with it: the next starts open. */
    who = WHO_START;
    whoFold();
    shown(false);
    keep();
  }

  /* ---- who can draw back on it (the header; _who.html) ---------------------- */
  /* WHETHER A DRAWING CAN BE DRAWN BACK ON, as the site will say when it is
     posted (drawback.py drawable(), read here so the line shows only where
     it is true; verify_socialdrawback holds the two side by side): one page,
     played as a replay, no loop, nothing kept under it, no beat; or since
     Nov 25 a Flip, page for page, with none of those (a page that draws
     itself plays hers, then his). Recolours are no bar since Nov 25 (the
     owner's yes to the Recolor mock: the site keeps each hand's to its own
     lines). has() is the site's own "is there one": an empty list or an
     empty set of them is none (a list's keys are its places, so one line
     reads both). */
  function has(v) {
    if (v && typeof v === 'object') return Object.keys(v).length > 0;
    return !!v;
  }
  /* A FLIP'S PAGES (drawback.py flip_pages): more than one page, played as
     pages; null for anything else (a drawing of one page, a Pad's). */
  function pagesOf(p) {
    var fr = p && typeof p === 'object' && Array.isArray(p.frames) ? p.frames : null;
    if (!fr || fr.length < 2 || (p.playbackMode != null && p.playbackMode !== 'flip')) return null;
    for (var i = 0; i < fr.length; i++) if (!fr[i] || typeof fr[i] !== 'object' || Array.isArray(fr[i])) return null;
    return fr;
  }
  // Its words are in front (Skribl's skribl/bloobs.py front_of); and with nothing drawn behind them, what is here is they, and there is nothing to say of them.
  function wordsFront(p) { return !!(p && p.bloob && p.bloob.front === 'bloob'); }
  function wordsAlone(p) {
    return wordsFront(p) && !(p.frames || []).some(function (f) { return f && (f.strokes && f.strokes.length || f.photo || f.baseSnapshot); });
  }
  function drawableHere(p) {
    if (!p || typeof p !== 'object') return false;
    if (wordsFront(p)) return true;      // (its words are what is met, and what is answered: posts.py)
    if (p.loop != null || p.under != null || p.beat != null) return false;
    /* A Flip, page for page since Nov 25 (drawback.py): a page that draws
       itself too, playing hers then his. */
    if (pagesOf(p)) return true;
    if (!Array.isArray(p.frames) || p.frames.length !== 1) return false;
    var f = p.frames[0];
    if (!f || typeof f !== 'object' || Array.isArray(f)) return false;
    return p.playbackMode == null || p.playbackMode === 'replay';
  }
  /* The line is there while what is attached can be drawn back on. */
  function whoFit() {
    if (!whoWrap) return;
    /* Editing, who can draw back is the post's own (its ⋯'s card), never asked here. */
    var on = !editing && !!att && !!SW && drawableHere(att.kind === 'skribl' ? att.shows : att.payload);
    whoWrap.hidden = !on;
    if (whoWords) whoWords.textContent = whoWords.getAttribute('data-says-' + who) || '';
  }
  /* The pill folded back into its line (unseen: the sheet has gone, or the
     drawing has). */
  function whoFold() {
    if (!whoWrap) return;
    whoCard.hidden = true;
    whoLine.hidden = false;
    whoLine.setAttribute('aria-expanded', 'false');
    if (whoWords) whoWords.textContent = whoWords.getAttribute('data-says-' + who) || '';
  }
  /* CHANGE: the pill, where the line stood. It grows from the line's height
     into its own room and fades in as it goes, what is under it moving down
     with it; under Reduce Motion it fades in where it stands. Focus goes to
     the choice that is pressed, so a keyboard carries on from there (and a
     phone's keyboard, up for the words, goes down and gives it room).
     THE ORDER IS THE POINT: the pill is shown and takes focus BEFORE the line
     goes. A line hidden while it held focus (a click gives it focus), or a
     sheet a line shorter for a moment, makes the browser pull a scrolled
     sheet back, and the pill then stood 42px under where the line had been
     (seen on a desk, whose sheet scrolls sooner: verify_socialdrawback 12). */
  function whoOpen() {
    if (!whoWrap || !whoCard.hidden || sending) return;
    var from = whoLine.getBoundingClientRect().height;
    whoCard.hidden = false;
    SW.press(whoSw, who, true);
    SW.says(whoSay, who);
    var to = whoCard.getBoundingClientRect().height;
    var on = whoSw.querySelector('button[aria-pressed="true"]');
    if (on) on.focus({ preventScroll: true });
    whoLine.hidden = true;
    whoLine.setAttribute('aria-expanded', 'true');
    function seen() {
      whoCard.style.overflow = '';
      /* All of it in view, if the sheet's own scroll had cut it off. */
      var box = whoCard.closest('.cmp-scroll');
      if (!box) return;
      var c = whoCard.getBoundingClientRect(), b = box.getBoundingClientRect();
      if (c.bottom > b.bottom) box.scrollBy({ top: c.bottom - b.bottom + 8, behavior: still() ? 'auto' : 'smooth' });
    }
    if (!whoCard.animate) { seen(); return; }
    whoCard.style.overflow = 'hidden';
    var grow = whoCard.animate(still() ? [{ opacity: 0 }, { opacity: 1 }]
                                       : [{ height: from + 'px', opacity: 0 }, { height: to + 'px', opacity: 1 }],
                               { duration: still() ? 200 : 260, easing: 'cubic-bezier(0.2, 0.8, 0.2, 1)' });
    grow.onfinish = grow.oncancel = seen;
  }
  if (whoWrap && SW) {
    SW.watch(whoSw);
    whoLine.addEventListener('click', whoOpen);
    whoSw.addEventListener('click', function (e) {
      var c = e.target.closest('button[data-choice]');
      if (!c || sending) return;
      who = c.getAttribute('data-choice');
      keep();
      SW.press(whoSw, who, false);
      SW.says(whoSay, who);
    });
  }

  /* ---- WHAT IT SHOWS (the owner's 2A, Dec 11: "Draw back, Done, Post") ----- */
  /* A draw-back comes straight back from the editor, without its Post sheet
     (asked with the underlay's `lines`: Skribl's lib/postsheet.js press,
     three taps, Draw back, Done, Post), so
     the sheet's two choices are lines under it, as who can draw back is:
     where viewers start (the Pad's; a Flip has none) and what shows before
     Play, in the editor's own words (composehost's `lines`). Each is a
     button, its Change in the small violet words, and opens the editor's
     own Post sheet on the drawing (the overlay's `sheet`, as Wrap it again
     does): what is chosen there comes back with the drawing, and the line
     says it. Posts of your own keep the sheet, and have no lines. */
  var shows = q('[data-compose-shows]');
  var showStart = q('[data-compose-show="start"]'), showBefore = q('[data-compose-show="before"]');
  var showPaper = q('[data-compose-show="paper"]');
  function showsFit() {
    if (!shows) return;
    var L = !editing && back && att && att.kind === 'payload' && att.over ? att.lines : null;
    var paper = L && typeof L.paper === 'string' ? L.paper : null;
    showSay(showStart, L && L.start);
    showSay(showBefore, paper ? null : L && L.before);
    paperSay(showPaper, paper);
    shows.hidden = !(L && (L.start || L.before || paper !== null));
  }
  function showSay(btn, said) {
    if (!btn) return;
    btn.hidden = !said;
    var w = btn.querySelector('[data-compose-show-words]');
    if (w) w.textContent = said || '';
  }
  /* ITS WRAPPING PAPER, A LINE OF ITS OWN (the owner's "C for the wrapper",
     Dec 12), as in a comment (comments.js paperSay): '' is none, "Add"; a
     name is the paper on, "Change", and Before Play steps aside; null, no
     Wrap row, no line. It opens the sheet on its papers. */
  function paperSay(btn, paper) {
    if (!btn) return;
    btn.hidden = paper === null;
    var w = btn.querySelector('[data-compose-show-words]'), act = btn.querySelector('[data-compose-show-act]');
    if (w) w.textContent = paper || 'none';
    if (act) act.textContent = paper ? 'Change' : 'Add';
  }
  [showStart, showBefore, showPaper].forEach(function (btn) {
    if (btn) btn.addEventListener('click', function () {
      if (!att || !att.over || sending) return;
      att.over.art(null);
      intoIts(btn);
      att.over.sheet(btn, btn === showPaper ? 'paper' : btn === showStart ? 'speed' : 'wrap');
    });
  });

  /* ---- ITS OWN WORDS, AND WHO THEY ARE FOR (the owner's "Yes" to A, Dec 29) --- */
  /* A drawing that has words says so here too, new or in an edit: that they go
     with it, or are just for its maker, as they were left on the editor's own
     Post sheet. Change opens that sheet at the choice, and what is chosen comes
     back with the drawing. One posted before is posted as it is: nothing said. */
  var itsWrap = q('[data-compose-its]'), itsLine = q('[data-compose-its-line]'), itsWords = q('[data-compose-its-words]');
  function itsFit() {
    var says = editBtn.querySelector('[data-words]');
    if (says) says.textContent = says.getAttribute(att && wordsFront(att.payload) ? 'data-words' : 'data-drawing');      // (it opens on the side in front)
    draftWrap.classList.toggle('is-words', !!att && wordsFront(att.payload));
    if (wrapBtn) wrapBtn.hidden = !editing || !att || !att.over || wordsFront(att.payload);      // (an edit's alone; and nothing wraps words in front)
    if (!itsWrap) return;
    var b = att && att.kind === 'payload' && att.over && att.payload && att.payload.bloob, on = !!(b && b.text) && !wordsAlone(att.payload);
    itsWrap.hidden = !on;
    if (on) itsWords.textContent = itsWords.getAttribute(b.for === 'me' ? 'data-says-me' : wordsFront(att.payload) ? 'data-says-front' : 'data-says-all');
  }
  if (itsLine) itsLine.addEventListener('click', function () {
    if (!att || !att.over || sending) return;
    att.over.art(editing ? null : artOffer());
    intoIts(itsLine);
    att.over.sheet(itsLine, 'words');
  });

  editBtn.addEventListener('click', function () {
    if (att && att.over && !sending) { att.over.art(artOffer()); intoIts(editBtn); att.over.open(editBtn); }
  });
  removeBtn.addEventListener('click', function () {
    if (!att || sending) return;
    unattach(true);
    if (tools[0]) tools[0].focus({ preventScroll: true });
  });

  /* ---- WHAT EACH EDITOR IS OPENED FOR ----------------------------------------
     One editor over the page served everything in turn, and whatever it held
     went when it was opened for something else, or when the page did. Since
     Dec 21 each use has a name, and a drawing is kept as it is drawn under its
     own (social.js keep; Skribl's lib/composekeep.js), so it is there when that
     is opened again, on this page or the next: a post of your own ('post'), a
     draw-back on one post ('back:'), a saved draft ('draft:'), a posted drawing
     being edited ('edit:'), a copy ('again:'), one handed over from the Pad's
     own page ('handed'). Let go of once it is posted, saved or taken out. */
  function into(over, what) {
    over.what = what;
    over.keep(what);
  }
  /* WHAT IS ATTACHED, BACK IN ITS EDITOR: opened for what it was drawn for,
     where this page's editor still has it; else handed to it again, theirs
     under it for a draw-back. The caller opens it (open, or on its sheet). */
  function intoIts(btn) {
    var a = att;
    into(a.over, a.door);
    if (a.over.pad.payload() === a.payload) return;
    if (back && back.payload) a.over.underlay(theirs(), btn);
    a.over.pad.setPayload(a.payload, a.made, a.at);
  }
  /* Their drawing, for under the pen. */
  function theirs() { return { payload: back.payload, first: back.first, own: !!back.own, lines: true }; }

  /* ---- the tools: Draw and Flip, each its editor over the sheet -------------- */
  var overs = {};
  /* A BLOOB (the third door; the owner's "Yes, a third door in Make", Dec 31)
     IS THE PAD'S OWN PAPER, OPENED ON ITS WORDS' SIDE: the same editor, the
     same frame and the same piece, kept under the same name ('post'), so
     whatever is drawn and whatever is written there are two sides of one
     thing. Draw opens it on the drawing's side; a Bloob, on the words'. */
  tools.forEach(function (chip) {
    var kind = chip.getAttribute('data-compose-open'), side = kind === 'bloob' ? 'bloob' : kind === 'pad' ? 'skribl' : '';
    if (side === 'bloob') kind = 'pad';
    var over = overs[kind] || (window.SocialPadOverlay ? window.SocialPadOverlay(doc.getElementById(kind === 'flip' ? 'composeFlip' : 'composePad'), {
      editor: kind,
      openers: tools.filter(function (c) { var k = c.getAttribute('data-compose-open'); return k === kind || kind === 'pad' && k === 'bloob'; }), apart: true,
      onDone: function (payload, preview, hasAudio, lines) {
        /* EDITING: the drawing is changed (Save sends it). */
        if (editing) editing.changed = true;
        /* What a draft's tile opened this sheet to hold has come: seen now,
           under the editor as it goes. */
        tiled = null;
        wrap.classList.remove('is-under');
        attachPayload(payload, over, lines);
      },
      /* THE EDITOR DID NOT COME (social.js padOver): Make says why in its own
         line, which is in sight; the toast is under this sheet. Where this
         sheet went with the editor (a draft's tile on the page had opened the
         two together, onAway below), the toast says it, the sheet gone. */
      onLost: function (words) {
        if (sheet.isOpen()) tell(sayBox, words);
        else if (window.SocialToast) window.SocialToast.rise(words, { plain: true, wait: 300 });
      },
      /* Put away without Add. A draft's tile on the page opened this sheet
         only to hold what Add brings: with nothing brought, it goes too. */
      onAway: function () {
        /* EDITING ART, put away unsaved: everything as it was. */
        if (editing && editing.art && editing.over === over && !sending) { stopEditing(); return; }
        if (tiled !== over) return;
        tiled = null;
        sheet.close();
      },
      /* Art, chosen in the editor's own Post sheet (POST AS ART, below). */
      onArt: function (payload, preview, title, made) {
        if (editing && editing.art && editing.over === over) saveArt(payload, title, over);
        else postArt(payload, title, over, made);
      }
    }) : null);
    overs[kind] = over;
    chip.addEventListener('click', function () {
      if (!over || sending) return;
      if (att) { tell(sayBox, say('one_drawing')); return; }
      tell(sayBox, '');
      /* Drawing back, Draw opens the Pad with theirs under the pen again
         (Flip, a Flip's pages). */
      into(over, back ? backKey(back) : 'post');
      if (back && back.payload && kind === (back.kind || 'pad')) { over.art(null); over.underlay(theirs(), chip); return; }
      over.art(artOffer());
      over.open(chip, side);
    });
  });

  /* ---- POST AS ART (the map, part three, step 2b: round six's A, the owner's
     "all yes", Dec 8; docs/SOCIAL-SITE.md section 84) ------------------------- */
  /* Offered in the editor's own Post sheet (composehost art; lib/postsheet.js
     offerArt) wherever Draw or Flip opens for a post of the person's own:
     never drawing back or quoting. It starts on art when nothing is written
     here, and on Add to a post when something is, or when the drawing is in
     this post already: opened again to change a line or who its words are
     for, its button was "Post as art", and posted it there and then (Dec 29).
     The words are the site's. */
  function artOffer() {
    if (back || quoted || editing) return null;
    return { start: att || words.value.trim() ? 'post' : 'art', art: say('art_as'), post: say('art_add'), line: say('art_line'),
             button: say('art_as'), busy: say('posting'), untitled: say('art_untitled') };
  }
  /* ART, POSTED FROM THE EDITOR'S SHEET: on its own, under the sheet's title,
     with a key of its own kept until it is posted, so Try again after an
     answer that never came finds the art it made (posts.py, PRESSED AGAIN).
     Posted, its page opens (the first steps' own word where there is one, as
     Post's); what is written here is kept for a post of its own, and the
     drawing, if it was this post's, went with the art. Refused, the sheet
     says why, in this sheet's words, and Try again is on its button. */
  var artKey = '';
  function postArt(payload, title, over, made) {
    if (sending) return;
    if (signedOut) {
      /* Kept, not posted: in Make, the editor's sheet and the editor put
         away, and the ask over Make (SIGNED OUT, below). */
      if (!att) attachPayload(payload, over);
      if (over && over.kept) over.kept();
      if (over && over.close) over.close();
      askSignIn(null);
      return;
    }
    sending = true;
    if (!artKey) artKey = newKey();
    post(wrap.getAttribute('data-post-new'), { art: true, title: title, payload: payload, key: artKey }).then(function (j) {
      if (j.ok && j.go) {
        artKey = '';
        if (has(j, payload)) over.forget(over.what, made);
        if (att && att.over === over) att = null;
        keepNow(true);
        var then = doc.querySelector('[data-compose-then]');
        window.location.assign((then && then.getAttribute('data-compose-then')) || j.go);
        return;
      }
      sending = false;
      over.refuse(why(j));
    });
  }

  /* ITS OWN WORDS, its Bloob (Skribl's skribl/bloobs.py), and those that say what it shows (`told`; telling.py), ARE LET GO OF HERE ONLY ONCE THE ANSWER
     SAYS THE POST HAS THEM: without that, what this device keeps of the drawing stays, whole, and they are not lost to a post that could not take them. (What a change
     to a post never touched is the post's own, whatever it has by now.) */
  function has(j, payload) { return !payload || ((!payload.bloob || !!j.bloob) && (!payload.told || payload.told === payload.toldWas || !!j.told)); }

  /* ---- Post ----------------------------------------------------------------- */
  function post(url, body) {
    return fetch(url, { method: 'POST', credentials: 'same-origin',
                        headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
                        body: JSON.stringify(body) })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) {
          if (!j || typeof j !== 'object') j = {};
          j.status = r.status;
          return j;
        });
      }, function () { return { error: 'network' }; });
  }
  function why(j) {
    /* A draw-back that can't be joined yet because of something in YOUR
       drawing says what and how to fix it (Edit drawing, take it out). */
    if (j && j.error === 'drawback_unsupported' && j.on === 'yours' && say('drawback_' + j.why)) return say('drawback_' + j.why);
    if (j && j.error && say(j.error)) return say(j.error);
    if (j && j.status === 413) return say('too_big');
    if (j && j.status === 429) return say('limited');
    if (j && j.status === 403) return say('stale');
    if (j && j.status === 401) return say('signed_out');
    return say('failed');
  }
  postBtn.addEventListener('click', function () {
    if (sending) return;
    if (editing) { saveWords(); return; }
    if (!can()) { tell(sayBox, say(back ? 'drawback_empty' : quoted ? 'quote_empty' : 'empty')); return; }
    if (counted(words.value) > LIMIT) { tell(sayBox, say('words_long')); return; }
    if (signedOut) { askSignIn(postBtn); return; }
    sending = true;
    postBtn.setAttribute('aria-busy', 'true');
    tell(sayBox, say('posting'));
    /* THE KEYBOARD GOES DOWN AS POST IS PRESSED (Nov 21): a post that goes
       changes page, and an iPhone left to change page with its keyboard up
       can keep the foot of the screen for covered afterwards (social.js,
       THE BAR STAYS AT THE SCREEN'S FOOT). The sheet's foot follows the
       keyboard down while it posts; a post that does not go keeps its
       words, and a tap in them brings the keyboard back. */
    if (window.SocialViewport) window.SocialViewport.drop();
    /* ITS OWN KEY, made at the first press and kept with what is kept (KEPT,
       below), so a Post pressed again after an answer that never came back
       finds the post it made (posts.py, PRESSED AGAIN) instead of making a
       second. Posted, it goes with the rest. */
    if (!postKey) { postKey = newKey(); keepNow(true); }
    var body = { words: words.value, key: postKey };
    if (att && att.kind === 'skribl') body.skribl = att.id;
    else if (att) body.payload = att.payload;
    if (quoted) body[quoted.kind === 's' ? 'quote_drawing' : quoted.kind === 'c' ? 'quote_comment' : 'quote'] = quoted.id;
    if (back) { body.draw_back = back.id; if (back.side) body.draw_back_side = back.side; }
    /* Who can draw back on it, where the line is showing and it is not
       Everyone; since "New posts start as…", always: what is not said is
       the person's own default. */
    if (whoWrap && !whoWrap.hidden) body.drawback_by = who;
    post(wrap.getAttribute('data-post-new'), body).then(function (j) {
      /* Where a post goes next: the page's own word where it has one (the
         first steps' end, Home saying "Welcome to Blooby.": first.html's
         data-compose-then), else the post's own page. */
      var then = doc.querySelector('[data-compose-then]');
      if (j.ok && j.go) {
        if (has(j, body.payload)) {
          forget();
          if (att && att.over) att.over.forget(att.door, att.made);
          postKey = '';
        }
        /* POSTED, THE BOX IS EMPTY BEFORE THE PAGE IS LEFT (Dec 23, found by the
           row for a phone that can keep nothing): a browser keeps a field's
           words for Back, so a posted line stood in Make again on coming
           Back to this page, with a key of its own to be posted twice by. */
        restoring = true;
        try { words.value = ''; grow(); } finally { restoring = false; }
        window.location.assign((then && then.getAttribute('data-compose-then')) || j.go);
        return;
      }
      sending = false;
      postBtn.removeAttribute('aria-busy');
      tell(sayBox, why(j));
    });
  });

  /* ---- two views, one sheet: the words, and "Use one you made" -------------- */
  /* One fades out, then the other fades in where it stood (the sheet keeps
     its size); `now`, put there unseen (the sheet has gone). Focus follows. */
  var swapping = null;
  /* `focus`: what takes focus once the next view is in (else Back, going to
     the picker, or Yours, coming back from it). */
  function show(next, now, focus) {
    if (next === view && !swapping) return;
    var from = next === 'pick' ? write : pick, to = next === 'pick' ? pick : write;
    view = next;
    if (swapping) { swapping.cancel(); swapping = null; }
    function land(out) {
      from.hidden = true;
      /* The fade out held the view at nothing ('forwards'); hidden now, it
         lets go, or it would still hold it there the next time it shows. */
      if (out) out.cancel();
      to.hidden = false;
      if (next === 'pick' && window.SocialPill) window.SocialPill.place(pill, true);
      if (now) return;
      var f = focus || (next === 'pick' ? backBtn : yoursBtn);
      if (f) f.focus({ preventScroll: true });
      if (!to.animate) return;
      swapping = to.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease' });
      swapping.onfinish = function () { swapping = null; };
    }
    if (now || !from.animate || from.hidden) { land(null); return; }
    var out = swapping = from.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 140, easing: 'ease', fill: 'forwards' });
    out.onfinish = function () {
      swapping = null;
      land(out);
    };
  }

  /* ---- Yours: the picker ------------------------------------------------------ */
  var asked = {};       // each list: 'asking', or 'shown'
  var next = null;      // the next page of drawings, if there is one
  function tab() {
    var b = pill.querySelector('button[aria-pressed="true"]');
    return b ? b.getAttribute('data-pick') : 'drafts';
  }
  function ask(which, before) {
    if (!before && asked[which]) return;
    asked[which] = 'asking';
    tell(pickSay, '');
    if (before) moreBtn.disabled = true;
    var url = wrap.getAttribute('data-yours') + '?tab=' + encodeURIComponent(which)
      + (before ? '&before=' + encodeURIComponent(before) : '');
    fetch(url, { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
      .then(function (j) {
        var list = lists[which];
        if (before) {
          var grid = list.querySelector('[data-compose-grid]');
          var box = doc.createElement('div');
          box.innerHTML = j.html || '';
          Array.prototype.slice.call(box.children).forEach(function (t) { grid.appendChild(t); });
        } else {
          list.innerHTML = j.html || '';
          if (list.animate && !list.hidden) list.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 200, easing: 'ease' });
        }
        asked[which] = 'shown';
        if (which === 'drawings') next = j.next || null;
        moreBtn.disabled = false;
        moreBtn.hidden = !(tab() === 'drawings' && next);
      }, function () {
        if (!before) asked[which] = null;
        moreBtn.disabled = false;
        tell(pickSay, say('network'));
      });
  }
  function choose(which) {
    var b = pill.querySelector('button[data-pick="' + which + '"]');
    if (!b) return;
    if (window.SocialPill) window.SocialPill.choose(pill, b);
    Object.keys(lists).forEach(function (k) { lists[k].hidden = k !== which; });
    moreBtn.hidden = !(which === 'drawings' && next);
    tell(pickSay, '');
    ask(which);
  }
  /* Signed out there is no Yours (_compose.html): nothing of yours yet. */
  if (yoursBtn) yoursBtn.addEventListener('click', function () {
    if (sending) return;
    if (att) { tell(sayBox, say('one_drawing')); return; }
    tell(sayBox, '');
    show('pick');
    ask(tab());
  });
  backBtn.addEventListener('click', function () { show('write'); });
  pill.addEventListener('click', function (e) {
    var b = e.target.closest('button[data-pick]');
    if (b) choose(b.getAttribute('data-pick'));
  });
  moreBtn.addEventListener('click', function () { if (next) ask('drawings', next); });

  /* A tile picked: a draft opens in the editor that made it, over the sheet
     (the picker under it, so closing the editor is back to the picker; Add
     to post attaches it and the words come back: attachPayload); a drawing
     is fetched as every in-post player fetches a posted one (Skribl's
     address, the composer's data-skribl-api), attached as it is, and the
     words fade back in with it under them, Remove ready. */
  var fetching = false;
  pick.addEventListener('click', function (e) {
    var d = e.target.closest('[data-pick-draft]');
    if (d) {
      var over = overs[d.getAttribute('data-kind') === 'flip' ? 'flip' : 'pad'];
      if (!over || att || sending) return;
      tell(pickSay, '');
      into(over, 'draft:' + d.getAttribute('data-pick-draft'));
      over.openDraft(d.getAttribute('data-pick-draft'), d);
      return;
    }
    var t = e.target.closest('[data-pick-drawing]');
    if (!t || fetching || att || sending) return;
    var id = t.getAttribute('data-pick-drawing');
    fetching = true;
    tell(pickSay, say('opening'));
    fetch(wrap.getAttribute('data-skribl-api') + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
      .then(function (body) {
        fetching = false;
        tell(pickSay, '');
        attachSkribl(id, (body && (body.skribl || body.payload)) || body);
        show('write', false, removeBtn);
      }, function () {
        fetching = false;
        tell(pickSay, say('open_failed'));
      });
  });

  /* ---- a quote: the post small under the words ------------------------------- */
  function setQuote(next, html) {
    quoted = next;
    quoteBox.innerHTML = next ? html : '';
    quoteBox.hidden = !next;
    if (next && window.SocialWhen) window.SocialWhen(quoteBox);
    words.setAttribute('placeholder', say(next ? 'say_quote' : 'say'));
    tell(sayBox, '');
    ready();
    keep();
  }

  /* ---- draw back: theirs faint under your pen -------------------------------- */
  /* The preview of what the site will post (social/drawback.py join, which
     is the one that counts): theirs as it plays, squeezed to about three
     seconds, then yours at your pace, on their shape and paper. */
  /* (Words, as long as they take to read: drawback.py overture.) */
  var OVERTURE = 3000, READ_MS = 8000, CAPS = { keep: Infinity, trim: 250, tight: 50 };
  /* A Let it dry keeps up to a second of the pause after it, whatever the
     rule (W1; app.js LET_DRY_MS and drawback.py played, word for word). */
  var LET_DRY_MS = 1000;
  function letDry(q) { return !!(q && q.start && q.pen === 'water' && q.wc && q.wc.do === 'done'); }
  /* A FLIP'S, PAGE FOR PAGE (drawback.py _join_pages, the owner's "all
     yes", Nov 25): each of her pages with his on it, at her speed, on her
     paper and her shape; her picture and song on the first page. */
  function joinedPages(orig, mine, pages) {
    var mf = Array.isArray(mine.frames) ? mine.frames : [];
    var has = function (m) { return !!(m && m.data); };
    var frames = pages.map(function (of, i) {
      var m = mf[i] || {}, op = of.strokes || [], mp = m.strokes || [];
      var out = op.map(function (p) { return Object.assign({}, p); });
      var t = (out.length ? out[out.length - 1].t || 0 : 0) + CAPS.tight;
      mp.forEach(function (p, j) {
        if (j) { var g = (p.t || 0) - (mp[j - 1].t || 0); if (g > 0) t += g; }
        var c = Object.assign({}, p); c.t = Math.round(t); if (!j) c.start = true; out.push(c);
      });
      var f = { strokes: out, strokeGroups: (of.strokeGroups || []).concat(m.strokeGroups || []), background: of.background || null };
      if (of.hold != null) f.hold = of.hold;
      if (of.draw === true) f.draw = true;
      if (!i) {
        f.photo = has(of.photo) ? of.photo : has(orig.photo) ? orig.photo : null;
        f.music = has(of.music) ? of.music : has(orig.music) ? orig.music : null;
      }
      return f;
    });
    var out = Object.assign({}, mine, { playbackMode: 'flip', fps: orig.fps, canvasSize: orig.canvasSize, frames: frames });
    if (orig.subdiv != null) out.subdiv = orig.subdiv; else delete out.subdiv;
    return out;
  }
  function joined(orig, mine) {
    var pages = pagesOf(orig);
    if (pages) return joinedPages(orig, mine, pages);
    var of = (orig.frames && orig.frames[0]) || {}, mf = (mine.frames && mine.frames[0]) || {};
    var op = of.strokes || [], mp = mf.strokes || [];
    var cap = CAPS[orig.pauseMode] || CAPS.tight, at = 0, times = [];
    op.forEach(function (p, i) {
      if (i) { var g = (p.t || 0) - (op[i - 1].t || 0); if (g > 0) at += Math.min(g, letDry(op[i - 1]) ? Math.max(cap, LET_DRY_MS) : cap); }
      times.push(at);
    });
    var k = at > 0 ? Math.min(1, (orig.reads >= 0 ? Math.min(READ_MS, Math.max(OVERTURE, orig.reads)) : OVERTURE) / at) : 1, out = [];
    op.forEach(function (p, i) { var c = Object.assign({}, p); c.t = Math.round(times[i] * k); out.push(c); });
    var t = (out.length ? out[out.length - 1].t : 0) + CAPS.tight;
    mp.forEach(function (p, i) {
      if (i) { var g = (p.t || 0) - (mp[i - 1].t || 0); if (g > 0) t += g; }
      var c = Object.assign({}, p); c.t = Math.round(t); if (!i) c.start = true; out.push(c);
    });
    /* Her photo and her song, the author's (the owner's yes, Nov 19). */
    var has = function (m) { return !!(m && m.data); };
    return Object.assign({}, mine, { canvasSize: orig.canvasSize,
      frames: [Object.assign({}, mf, { strokes: out, strokeGroups: [], background: of.background || null,
                                       photo: has(of.photo) ? of.photo : has(orig.photo) ? orig.photo : null,
                                       music: has(of.music) ? of.music : has(orig.music) ? orig.music : null })] });
  }
  /* What is kept of a draw-back is kept by what it answers: a post, and of one with two sides the side (o.side, below). */
  function backKey(b) { return 'back:' + b.id + (b.side === 'bloob' ? ':bloob' : ''); }
  function drawingBack(next) {
    back = next;
    /* The editor that draws back on it: the Pad, or Flip for a Flip (page
       for page, the owner's "all yes", Nov 25), known once it has come. */
    tools.forEach(function (chip) { chip.hidden = !!next && chip.getAttribute('data-compose-open') !== (next.kind || 'pad'); });
    if (yoursBtn) yoursBtn.hidden = !!next;
    /* "Drawing back on Ana’s", at the sheet's top, over the words. */
    var line = q('[data-compose-backline]');
    if (line) {
      line.textContent = '';
      if (next && next.own) {
        /* On your own drawing (the owner, Nov 19: "it's Mr. Blood's drawing
           (mine) and a drawback on my own drawing"). */
        line.appendChild(doc.createTextNode(say('drawback_on') + ' '));
        var bo = doc.createElement('b');
        bo.textContent = say(next.payload && next.payload.reads >= 0 ? 'drawback_own_bloob' : 'drawback_own');
        line.appendChild(bo);
      } else if (next) {
        line.appendChild(doc.createTextNode(say('drawback_on') + ' '));
        var b = doc.createElement('b');
        b.textContent = next.first + '\u2019s';
        line.appendChild(b);
      }
      line.hidden = !next;
    }
    words.setAttribute('placeholder', say(next ? 'say_drawback' : quoted ? 'say_quote' : 'say'));
    /* The button says what it makes (the owner's "All yes", Nov 19, choice 3:
       Post says "Post draw-back"). */
    postBtn.textContent = say(next ? 'post_drawback' : 'post');
    showsFit();
    ready();
    keep();
  }
  /* drawBack({ id, first, side, from }): a post's address and its maker's first
     name, and of one with words which side of its paper they were looking at
     (posts.js, the row's pen). The sheet opens, then the Pad over it
     with their drawing under the pen, read from the site (/p/<id>/drawback:
     open to you as a like asks, and one that can be drawn back on). */
  var asking = false;
  function drawBack(o) {
    if (sending || asking || !o || !o.id) return;
    after = null;            // the last press is the one that counts (bring, below)
    var key = backKey({ id: o.id, side: o.side }), here = back && backKey(back) === key;
    if (!here) clearOut();
    if (view !== 'write') show('write', true);
    if (!here) drawingBack({ id: o.id, side: o.side || '', first: o.first || '', own: !!o.own, payload: null });
    sheet.open(o.from || null);
    lift();
    grow();
    /* ONE ALREADY DRAWN FOR THIS POST, put away before it was posted: the
       sheet, with it, as Make opens on what it holds. */
    if (here && att) return;
    asking = true;
    tell(sayBox, say('opening'));
    /* Theirs, and what was kept for it (its words, or the draw-back whole). */
    Promise.all([fetch(wrap.getAttribute('data-drawback-url').replace('__ID__', encodeURIComponent(o.id)) + (o.side ? '?side=' + o.side : ''), { credentials: 'same-origin' })
      .then(function (r) {
        return r.json().catch(function () { return {}; }).then(function (j) { j.status = r.status; return j; });
      }, function () { return { error: 'network' }; }), here ? null : K.get(key)])
      .then(function (got) {
        var j = got[0];
        asking = false;
        if (!back || backKey(back) !== key) return;
        /* Theirs did not come: what was made of it is here all the same. */
        if (!j || !j.payload) { putBack(got[1]); tell(sayBox, why(j)); return; }
        tell(sayBox, '');
        back.payload = j.payload;
        back.side = j.side || back.side;      // (as the site has it: words just for their maker are in no answer, and it is the drawing they are on)
        back.kind = pagesOf(j.payload) ? 'flip' : 'pad';
        if (j.first) back.first = j.first;
        if (j.own) back.own = true;
        drawingBack(back);
        if (backKey(back) === key) onto(got[1]); else K.get(backKey(back)).then(onto);      // (what was kept is that side's own)
      });
    function onto(kept) {
      if (!back || back.id !== o.id || !back.payload) return;
      putBack(kept);
      if (att) { playIt(); return; }
      var over = overs[back.kind];
      if (over) { into(over, backKey(back)); over.art(null); over.underlay(theirs(), o.from || null); }
    }
  }

  /* ---- a door on the page that opens an editor inside a post ------------------- */
  /* TWO DOORS, ONE WAY IN (editor, below): a draft's tile on your profile
     (draft: the draft on its canvas), and How it works' "The Pad" and "Flip"
     (the editor with its own How it works showing; how.js, the owner's "All
     yes", Nov 19). Each opens this sheet with the editor over it, the sheet
     not painted until Add brings something, so the editor is all that is
     seen and its × is back on the page that opened it.

     editor({ kind, id, help, from }): the editor ('pad' or 'flip'), a
     draft's id or `help`, and what was pressed. A post of your own, as
     Make's is: nothing quoted, nothing drawn back on. True when it took the
     press.

     WITH A DRAWING ATTACHED ALREADY (kept from before) the sheet opens on
     it, seen: a draft would be a second drawing, so the sheet says a post
     holds one; How it works is asked of the editor that holds the attached
     drawing (as Edit drawing opens it, its help showing), and of the other
     editor the sheet says a post holds one. */
  function editor(o) {
    if (sending || !o) return false;
    var over = overs[o.kind === 'flip' ? 'flip' : 'pad'];
    if (!over) return false;
    if (first(function () { editor(o); })) return true;
    if (quoted) setQuote(null);
    if (view !== 'write') show('write', true);
    tell(sayBox, '');
    var own = !!att && !o.id && att.over === over;
    tiled = att ? null : over;
    /* Under the editor, the sheet is not painted until Add (the header):
       set before it opens, so its words cannot take focus either (nothing
       unseen can), and a phone's keyboard does not come up under the
       editor. */
    wrap.classList.toggle('is-under', !!tiled);
    sheet.open(o.from || null);
    lift();
    grow();
    if (att && !own) { tell(sayBox, say('one_drawing')); return true; }
    if (own) intoIts(o.from || null); else into(over, o.id ? 'draft:' + o.id : 'post');
    over.art(artOffer());
    if (o.id) over.openDraft(o.id, o.from || null);
    else if (o.help) over.help(o.from || null);
    else over.open(o.from || null);
    return true;
  }
  function draft(o) { return !!(o && o.id) && editor(o); }
  /* The tile is a link (the editor's own address with ?draft=<id>): a plain
     tap or click is taken here; a new tab, a new window or a download is the
     link's own. */
  doc.addEventListener('click', function (e) {
    var a = e.target.closest ? e.target.closest('a.gal-tile.is-draft[data-draft]') : null;
    /* THE STUDIO'S OWN TILES GO TO THEIR EDITOR (round one: "each to its editor"). Since the Studio wears
       Blooby's bar (the owner's yes, Dec 13) this sheet is on its page too; a piece there is the artist's
       work in progress, never a post in the making, so its link is its own. */
    if (!a || a.closest('[data-studio-works]')) return;
    if (e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    if (draft({ id: a.getAttribute('data-draft'), kind: a.getAttribute('data-kind'), from: a })) e.preventDefault();
  });

  /* ---- opening it ----------------------------------------------------------- */
  openers.forEach(function (o) {
    o.addEventListener('click', function (e) {
      e.preventDefault();
      /* Make is a post of your own: no quote, nothing drawn back on (a
         draw-back put away waits for its own pen). */
      if (!sending && !first(unquote)) unquote();
      sheet.open(o);
      lift();
      grow();
    });
  });

  /* ---- post it: a drawing of yours shown outside a post ---------------------- */
  /* From its repost sheet (posts.js; the owner's A, Nov 24, "Four Small
     Picks" 3): this sheet opens at once with the words, and the drawing is
     fetched and attached as the picker's Drawings attach one (attachSkribl):
     posted as it is, a post of yours, its conversation with it. Something
     attached already stays, and the sheet says a post holds one drawing, as
     Yours does; a draw-back under way gives way, as it does to a quote. */
  function postOlder(o) {
    if (sending || !o || !o.id) return;
    if (first(function () { postOlder(o); })) return;
    if (view !== 'write') show('write', true);
    sheet.open(o.from || null);
    lift();
    grow();
    if (att) {
      if (!(att.kind === 'skribl' && att.id === o.id)) tell(sayBox, say('one_drawing'));
      return;
    }
    if (fetching) return;
    fetching = true;
    tell(sayBox, say('opening'));
    fetch(wrap.getAttribute('data-skribl-api') + '/' + encodeURIComponent(o.id), { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
      .then(function (body) {
        fetching = false;
        if (att || sending) return;
        attachSkribl(o.id, (body && (body.skribl || body.payload)) || body);
      }, function () {
        fetching = false;
        tell(sayBox, say('open_failed'));
      });
  }

  /* What a later step reads (verify_composer), and where a quote comes in
     (posts.js, the repost sheet's Quote): whether it is open, what is
     attached and what is quoted. quote({kind, id, html, from}): `kind` 'p'
     (a post), 's' (a drawing) or 'c' (a comment: the comment thread, step
     3), `html` it small (the site's /p/<id>/quoted, /b/..., /c/...), `from`
     what takes focus back. post({id, from}): a drawing of yours, attached
     (the repost sheet's Post it). */
  /* ---- KEPT: nothing is lost while you write ---------------------------------
     The Bluesky diagnostic's first fix (the owner's "yes", Nov 28). What the
     sheet holds (the words, the drawing Add brought or an older one, who can
     draw back, what is quoted, what is drawn back on) lived only in this
     page: a reload, a closed tab, or an iPhone putting the Home Screen app
     away in the background, and it was gone. It is kept on this device now,
     for this person (data-keep, their public id: two people who sign in on
     one browser never see each other's), in IndexedDB (a drawing with a
     photo or music is more than localStorage holds), each time it changes
     and as the page goes; the next page puts it back unseen, so the next
     Make opens on it, as Cancel always did within one page. Posted, it is
     forgotten; emptied (no words, no drawing, nothing quoted or drawn back
     on), it is forgotten. Kept for a fortnight. Where storage is refused (a
     private window), the sheet works as it did. */
  /* WHERE (since Dec 21; social.js SocialKept): each by what the sheet is for,
     Make's own post by itself and every draw-back by the post it answers, so
     drawing back on somebody never puts away what Make was holding, and Make
     never puts away a draw-back: each waits, whole, for its own door. */
  var K = window.SocialKept, keepTimer = 0, restoring = false, postKey = '', missed = false;
  function where() { return back ? backKey(back) : ''; }
  function newKey() {
    var a = new Uint8Array(16);
    try { window.crypto.getRandomValues(a); } catch (e) { for (var i = 0; i < a.length; i++) a[i] = Math.floor(Math.random() * 256); }
    return Array.prototype.map.call(a, function (x) { return ('0' + x.toString(16)).slice(-2); }).join('');
  }
  function snapshot() {
    var a = null;
    if (att && att.kind === 'payload') {
      a = { kind: 'payload', payload: att.payload, editor: att.made || (pagesOf(att.payload) ? 'flip' : 'pad'), lines: att.lines || null,
            door: att.door, at: att.at };
    } else if (att) a = { kind: 'skribl', id: att.id, shows: att.shows };
    var qd = quoted ? { kind: quoted.kind, id: quoted.id, html: quoteBox.innerHTML } : null;
    if (!words.value.trim() && !a && !qd) return null;
    return { v: 1, words: words.value, att: a, who: who, quoted: qd, key: postKey || '' };
  }
  function keepNow(evenSending) {
    clearTimeout(keepTimer);
    keepTimer = 0;
    if (editing) { keepEdit(); return; }
    /* Not while the shelf's own is still on its way (it would be put over).
       BUT WHAT WAS TYPED MEANWHILE IS KEPT ONCE IT HAS COME (`missed`, brought
       below): this wait was the only one those words had, and where the shelf
       answered with nothing, or not at all (an iPhone's store gone quiet: a
       second and a half), nothing asked again, so a line typed as the page
       opened and left alone was never written down (Dec 23, found by the row
       for a page its store never answered). */
    if (bringing) missed = true;
    if (restoring || asking || bringing || (sending && !evenSending)) return;
    var s = snapshot();
    if (!s) postKey = '';    // emptied: what comes next is a new post, with a key of its own
    if (s) K.put(where(), s); else K.drop(where());
  }
  function keep() {
    if (restoring) return;
    clearTimeout(keepTimer);
    keepTimer = setTimeout(keepNow, 400);
  }
  function forget() {
    clearTimeout(keepTimer);
    keepTimer = 0;
    K.drop(where());
  }
  /* As the page goes (a reload, another page, the app put away): at once. */
  window.addEventListener('pagehide', function () { if (keepTimer) keepNow(); });
  doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'hidden' && keepTimer) keepNow(); });
  /* What was kept, in the sheet again: never over a drawing or a quote there
     already, and words typed while it was on its way stay, under its own.
     EACH ONCE (social.js, SocialKept.once): what the box holds may be the
     kept words themselves, put back by the browser as it came Back to the
     page, and one line stood twice. */
  function putBack(s) {
    if (!s || s.v !== 1 || att || quoted) return;
    var typed = words.value.trim() ? words.value : '';
    restoring = true;
    try {
      if (s.quoted) setQuote({ kind: s.quoted.kind, id: s.quoted.id }, s.quoted.html || '');
      words.value = K.once(s.words, typed);
      postKey = s.key || '';
      grow();
      if (s.att && s.att.kind === 'payload') {
        var over = overs[s.att.editor] || overs.pad;
        into(over, s.att.door || 'post');
        if (!back) over.pad.setPayload(s.att.payload, s.att.editor, s.att.at || s.at);   // a draw-back's goes in with theirs (intoIts)
        attachPayload(s.att.payload, over, s.att.lines, s.att.at || s.at);
        att.made = s.att.editor;
      } else if (s.att && s.att.kind === 'skribl') attachSkribl(s.att.id, s.att.shows);
      if (s.who && whoSw) {
        who = s.who;
        whoFold();
      }
      ready();
    } finally { restoring = false; }
    if (typed) keep();
  }
  /* What the sheet holds, out of sight: written down first under what it is
     for, so it is there when that is opened again. */
  function clearOut() {
    if (keepTimer) keepNow();
    restoring = true;
    try {
      if (back) drawingBack(null);
      if (quoted) setQuote(null);
      if (att) unattach();
      words.value = '';
      postKey = '';
      grow();
    } finally { restoring = false; }
  }
  /* MAKE'S OWN POST ON ITS WAY FROM THE SHELF (`bringing`): nothing is written
     over it meanwhile, and a press that needs the sheet waits for it (`after`,
     the last one pressed), for as long as the shelf is given (SocialKept get).
     Come later than that, it goes in where nothing else is there yet. */
  var bringing = false, after = null;
  function bring() {
    bringing = true;
    K.get('', '', function (s) { if (!back && !editing) putBack(s); }).then(brought);
  }
  function brought(s) {
    var go = after;
    bringing = false;
    after = null;
    if (!back) putBack(s);
    if (missed) { missed = false; keep(); }      // typed while it was on its way (keepNow, above)
    if (go) go();
  }
  /* THE POST OF YOUR OWN, IN THE SHEET, FIRST: true when `go` has to wait for
     it (the sheet was drawing back on somebody, or it is still coming). */
  function first(go) {
    if (!back && !bringing) return false;
    after = go;
    if (back) clearOut();
    if (!bringing) bring();
    return true;
  }
  function unquote() { if (quoted) setQuote(null); }
  /* ---- SIGNED OUT (the cohesion review's third decision, the owner's "All
     yes" to its mock, Dec 9) -------------------------------------------------- */
  /* Make opens for somebody signed out as it does for a member, and what it
     holds is kept on this device under its own key (data-keep "~out"). Post,
     or Post as art in the Pad's own sheet, asks instead of posting: "Post
     your drawing?" (or "Post this?" where there are only words), "Sign in to
     post it. It stays right here while you do." (_compose.html). Sign in
     comes back to Home with ?make=kept: the member's Make takes what was
     kept signed out (when it holds nothing of the member's own, so nothing
     of theirs is put over), opens on it, and the address forgets the ask. */
  var signedOut = wrap.hasAttribute('data-out');
  var outWrap = doc.getElementById('composeOutSheet');
  var outSheet = outWrap && window.SocialSheet ? window.SocialSheet(outWrap, {
    doorCloses: false, first: function () { return outWrap.querySelector('[data-compose-signin]'); }
  }) : null;
  function askSignIn(from) {
    keepNow(true);
    if (!outSheet) return;
    var title = outWrap.querySelector('#composeOutTitle');
    if (title) title.textContent = outWrap.getAttribute(att ? wordsFront(att.payload) ? 'data-title-bloob' : 'data-title-drawing' : 'data-title-words') || title.textContent;
    outSheet.open(from || postBtn);
  }
  var kept = !signedOut && /(?:^|[?&])make=kept(?:&|$)/.test(window.location.search);
  if (kept) {
    try {
      var u = new URL(window.location.href);
      u.searchParams.delete('make');
      window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash);
    } catch (e) { /* the address keeps it: harmless */ }
  }
  function adopt(then) {
    bringing = true;
    K.get('').then(function (mine) {
      if (mine) { brought(mine); then(); return; }
      K.get('', '~out').then(function (o) {
        brought(o);
        if (o) {
          K.drop('', '~out');
          /* ...and what was drawn for it signed out: it is here now. */
          if (att && att.over) att.over.pad.forget('~out/' + att.door);
          keepNow();
        }
        then();
      });
    });
  }
  if (kept) adopt(function () { sheet.open(null); lift(); grow(); });
  else bring();

  /* ---- THE PAD'S FILES, HERE BEFORE THE PAD IS ASKED FOR -------------------- */
  /* THE OWNER'S IDEA (Dec 26: "Can it be loading that when splash is
     running?", and that evening "If it is a good idea, yes"). The Pad's first
     open, and the first after an update, waits on half a megabyte of files.
     So they come while the app's splash plays, once this page itself is here;
     and in a tab, which has none, as a finger comes down on Make. Skribl says
     which they are (data-files, skribl_pad_files) and brings them in a worker
     of its own (data-bring, lib/bringpad.js: a thread apart, so the splash
     and Make's sheet move as they did), to where the Pad will look: the
     browser's cache in a tab; in the app, the store of the worker that stands
     behind the Pad, asked for here as the Pad itself asks for it
     (lib/offline.js). WHAT CAME WHOLE IS NOTED (the list itself), so a later
     launch asks for the list alone, and an update brings only what it
     changed. NO MORE ONCE AN EDITOR IS OVER THE PAGE: it asks for the rest in
     its own order. Left for another page before they are all here, that page
     goes on with it. Not for somebody signed out, who may never draw; nor
     where the browser says it is saving data (an iPhone does not say). */
  var padAsked = false, GOING = 'blooby.pad.going';
  function going(on) { try { if (on) window.sessionStorage.setItem(GOING, '1'); else window.sessionStorage.removeItem(GOING); } catch (e) { /* this page alone, then */ } }
  function bringPad() {
    var pad = doc.getElementById('composePad'), nav = window.navigator, app = doc.documentElement.classList.contains('is-app') && !!nav.serviceWorker;
    function at(k) { return pad.getAttribute('data-' + k); }
    if (padAsked || signedOut || !window.Worker || !window.fetch || (nav.connection && nav.connection.saveData)) return;
    padAsked = true;
    if (app) nav.serviceWorker.register(at('sw'), { scope: at('scope') }).catch(function () { /* the Pad asks again */ });
    fetch(at('files'), { priority: 'low' }).then(function (r) { return r.ok ? r.text() : ''; }).then(function (list) {
      if (!/^\/\S+\?v=/.test(list) || window.localStorage.getItem('blooby.pad') === list) { going(false); return; }   // (or a page in its place)
      var w = new Worker(at('bring')), over = new MutationObserver(function () {
        if (doc.body.classList.contains('facepad-open')) w.postMessage('stop');
      });
      going(app);
      over.observe(doc.body, { attributes: true, attributeFilter: ['class'] });
      w.onmessage = function (e) {
        if (e.data === 'whole') { window.localStorage.setItem('blooby.pad', list); going(false); }
        over.disconnect();
        w.terminate();
      };
      w.postMessage({ list: list, app: app });
    }).catch(function () { /* the Pad asks for them itself, as ever */ });
  }
  openers.forEach(function (o) { o.addEventListener('pointerdown', bringPad); });
  var onTheWay = false;
  try { onTheWay = window.sessionStorage.getItem(GOING) === '1'; } catch (e) { /* none */ }
  if (onTheWay || doc.documentElement.classList.contains('is-splashing')) {
    if (doc.readyState === 'complete') bringPad(); else window.addEventListener('load', bringPad);
  }

  /* ---- Make, asked for by its address ------------------------------------- */
  /* MAKE YOUR OWN (the cohesion review's fifth decision, the owner's "All
     yes" to its mock, Dec 9): a drawing's link at the site's address says
     "Make your own" and comes here with ?make=open; Make opens, signed in or
     out, on whatever it holds, and the address forgets the ask, so a
     reload or a step back is Home. */
  if (/(?:^|[?&])make=open(?:&|$)/.test(window.location.search)) {
    try {
      var o = new URL(window.location.href);
      o.searchParams.delete('make');
      window.history.replaceState(window.history.state, '', o.pathname + o.search + o.hash);
    } catch (e) { /* the address keeps it: harmless */ }
    sheet.open(null);
    lift();
    grow();
  }

  /* ---- a drawing handed over from Skribl's own pages ------------------------ */
  /* ADD TO A POST, FROM SKRIBL'S OWN APP (step 4 of art posts, docs/
     SOCIAL-SITE.md section 86; lib/handoff.js): the Pad or Flip on its own
     page at the site's address put the drawing in this browser and came here
     with ?make=handed. It is taken once and attached as the editor's own Add
     attaches one, Make open for the words; Edit drawing puts it back in the
     editor it came from (composehost setPayload). A second look finds
     nothing: the address forgets it at once. */
  (function handed() {
    var q = new URLSearchParams(window.location.search);
    if (q.get('make') !== 'handed') return;
    q.delete('make');
    var rest = q.toString();
    try { window.history.replaceState(window.history.state, '', window.location.pathname + (rest ? '?' + rest : '') + window.location.hash); } catch (e) { /* stays */ }
    if (!window.SkriblHandoff) return;
    window.SkriblHandoff.take().then(function put(got) {
      if (!got || !got.payload || sending || first(function () { put(got); })) return;
      var kind = got.payload.playbackMode === 'flip' ? 'flip' : 'pad';
      var over = overs[kind];
      if (!over) return;
      unquote();
      into(over, 'handed');
      over.pad.setPayload(got.payload, kind, Date.now());
      sheet.open(null);
      lift();
      grow();
      attachPayload(got.payload, over);
    }, function () { /* nothing handed: Make as it is */ });
  })();

  /* ---- EDITING: Edit post ----------------------------------------------------
     The owner's "all yes, build it", Dec 9, to the Edit post mock (DECISIONS.md,
     "Edit post, built"). Your own post's ⋯, Edit post (posts.js), opens it
     where it was made, with what posts.post_edit_info answered:

       A POST WITH WORDS: this sheet, "Edit post" between Cancel and Save, its
       words, its drawing (Edit drawing opens it in the editor that made it,
       every line there; Wrap it again opens that editor on its own Post sheet;
       no Remove: a post keeps its drawing), nothing else to add. A draw-back's
       drawing shows and stays as it was drawn: its words change.
       ART: the editor itself (the Pad or Flip, over the page), its Post sheet
       saying it is saved where it is, its title, wrap and speed, and Save
       changes (composehost art, `only`).

     Saved, the post's own page opens, "edited" by its time. Put away unsaved,
     everything is as it was: what this sheet held for a post of your own (the
     words, a drawing, a quote, a draw-back) waits where it was kept (KEPT, which
     keeps nothing while editing), put back as the edit goes. */
  var editing = null, editTitle = q('[data-compose-editing]'), wrapBtn = q('[data-compose-wrap]');
  function editOver(kind) { return overs[kind === 'flip' ? 'flip' : 'pad'] || null; }
  function lineFor(n) { return say(n > 1 ? 'edit_line_backs' : n === 1 ? 'edit_line_back' : 'edit_line'); }
  function fetchDrawing(id) {
    return fetch(wrap.getAttribute('data-skribl-api') + '/' + encodeURIComponent(id) + '?for=edit', { credentials: 'same-origin' })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
      .then(function (body) { return (body && (body.skribl || body.payload)) || body; });
  }
  function editing_(on) {
    wrap.classList.toggle('is-editing', on);
    editTitle.hidden = !on;
    postBtn.textContent = say(on ? 'save' : (back ? 'post_drawback' : 'post'));
    removeBtn.hidden = on;
    tools.forEach(function (c) { c.hidden = on; });
    if (yoursBtn) yoursBtn.hidden = on;
    if (whoWrap && on) whoWrap.hidden = true;
    if (shows && on) shows.hidden = true;
  }
  /* What the sheet held, aside while editing (nothing of it is lost). */
  function stash() {
    var held = snapshot();
    clearOut();
    return held;
  }
  /* THE WORDS AS THEY ARE BEING CHANGED are kept while they differ from the
     post's own, for the next Edit post on it, should this page go; put away
     unsaved, or saved, they are not. (Its drawing being changed is its
     editor's to keep: into, 'edit:'.) */
  function keepEdit() {
    if (editing.art) return;
    if (words.value === (editing.info.words || '')) K.drop('edit:' + editing.info.save);
    else K.put('edit:' + editing.info.save, { words: words.value });
  }
  function stopEditing() {
    var was = editing;
    if (!was) return;
    editing = null;
    if (was.over) {
      was.over.art(null);
      was.over.forget(was.door);    // put away unsaved: nothing of the edit is kept
      was.over.pad.clear();
    }
    /* Art is edited in its editor alone: this sheet was never in it, and what
       it holds for a post of your own is as it was. */
    if (was.art) return;
    clearTimeout(keepTimer);
    keepTimer = 0;
    K.drop('edit:' + was.info.save);
    restoring = true;
    try {
      if (att) {
        if (player && player.pause) player.pause();
        att = null;
        player = null;
        if (window.SocialGround) window.SocialGround(draftWrap, null);
        shown(false);
      }
      words.value = '';
      editing_(false);
      tell(sayBox, '');
    } finally { restoring = false; }
    if (was.held) putBack(was.held);
    grow();
    ready();
  }
  function edit(info, from) {
    if (sending || editing || !info || !info.save) return;
    function go() { edit(info, from); }
    if (info.art) { if (bringing) after = go; else editArt(info, from); return; }
    if (first(go)) return;
    var held = stash();
    editing = { info: info, held: held, changed: false, art: false, over: null };
    if (view !== 'write') show('write', true);
    editing_(true);
    words.value = info.words || '';
    grow();
    ready();
    sheet.open(from || null);
    lift();
    var was = editing;
    K.get('edit:' + info.save).then(function (s) {
      if (editing !== was || !s || words.value !== (info.words || '')) return;
      words.value = s.words || '';
      grow();
      ready();
    });
    if (!info.skribl) return;
    editBtn.hidden = true;
    wrapBtn.hidden = true;
    tell(sayBox, say('opening'));
    fetchDrawing(info.skribl).then(function (payload) {
      if (editing !== was) return;
      tell(sayBox, '');
      if (info.drawback) {
        /* A draw-back's drawing shows as it was drawn; its words change. */
        restoring = true;
        try { attachSkribl(info.skribl, payload); } finally { restoring = false; }
        return;
      }
      var over = editOver(info.editor);
      if (!over) return;
      editing.over = over;
      editing.door = 'edit:' + info.skribl;
      into(over, editing.door);
      over.pad.setPayload(payload, info.editor === 'flip' ? 'flip' : 'pad');
      restoring = true;
      try { attachPayload(payload, over, null, 0); } finally { restoring = false; }
      removeBtn.hidden = true;
    }, function () { if (editing === was) tell(sayBox, say('open_failed')); });
  }
  wrapBtn.addEventListener('click', function () {
    if (!editing || !att || !att.over || sending) return;
    att.over.art(null);
    intoIts(wrapBtn);
    att.over.sheet(wrapBtn, 'wrap');
  });
  function saveWords() {
    var info = editing.info;
    if (counted(words.value) > LIMIT) { tell(sayBox, say('words_long')); return; }
    sending = true;
    postBtn.setAttribute('aria-busy', 'true');
    tell(sayBox, say('saving'));
    if (window.SocialViewport) window.SocialViewport.drop();
    var body = { words: words.value };
    if (editing.changed && att && att.kind === 'payload') body.payload = att.payload;
    post(info.save, body).then(function (j) {
      if (j.ok && j.go) {
        K.drop('edit:' + info.save);
        if (editing.over && has(j, body.payload)) editing.over.forget(editing.door);
        window.location.assign(j.go);
        return;
      }
      sending = false;
      postBtn.removeAttribute('aria-busy');
      tell(sayBox, why(j));
    });
  }
  /* ART: the editor itself, its sheet saying it is saved where it is. */
  function editArt(info, from) {
    var over = editOver(info.editor);
    if (!over || !info.skribl) return;
    /* What this sheet holds in the same editor stays attached here, and goes
       back into it when it is opened again (intoIts). */
    editing = { info: info, held: null, changed: false, art: true, over: over, door: 'edit:' + info.skribl };
    fetchDrawing(info.skribl).then(function (payload) {
      if (!editing || editing.over !== over) return;
      into(over, editing.door);
      over.pad.setPayload(payload, info.editor === 'flip' ? 'flip' : 'pad');
      over.art({ start: 'art', only: true, top: say('save'), head: say('edit_head'), line: lineFor(info.answered || 0),
                 button: say('edit_save'), busy: say('saving'), untitled: say('art_untitled'), title: info.title || '' });
      over.open(from || null);
    }, function () { editing = null; });
  }
  function saveArt(payload, title, over) {
    if (sending) return;
    sending = true;
    post(editing.info.save, { payload: payload, title: title }).then(function (j) {
      if (j.ok && j.go) { if (has(j, payload)) over.forget(editing.door); window.location.assign(j.go); return; }
      sending = false;
      over.refuse(why(j));
    });
  }

  /* ---- POST AGAIN -------------------------------------------------------------
     The Edit post mock's fourth answer (the owner's "all yes, build it", Dec 9;
     DECISIONS.md, "Edit post, part two"): your own drawing, from its repost
     sheet, as a COPY in a new post. The site hands it over whole
     (posts.post_again: its photo and its music as data, so it posts on any
     store), and it is attached as a drawing the editor brought is: Edit
     drawing opens it in the editor that made it, Remove takes it out, Post
     makes a new drawing and a new post, and the first post stays as it was.
     Something attached already stays, and the sheet says a post holds one
     drawing, as Post it does. */
  function pictureData(url) {
    if (!url) return Promise.resolve(null);
    return fetch(url, { credentials: 'same-origin' }).then(function (r) {
      var type = (r.headers.get('content-type') || '').split(';')[0];
      return r.ok && !r.redirected && /^image\/(png|jpeg|webp)$/.test(type) ? r.blob() : null;
    }).then(function (blob) {
      if (!blob) return null;
      return new Promise(function (done) {
        var fr = new FileReader();
        fr.onload = function () { done(typeof fr.result === 'string' ? fr.result : null); };
        fr.onerror = function () { done(null); };
        fr.readAsDataURL(blob);
      });
    }, function () { return null; });
  }
  function again(o) {
    if (sending || editing || !o || !o.url) return;
    if (first(function () { again(o); })) return;
    if (quoted) setQuote(null);
    if (view !== 'write') show('write', true);
    sheet.open(o.from || null);
    lift();
    grow();
    if (att) { tell(sayBox, say('one_drawing')); return; }
    if (fetching) return;
    fetching = true;
    tell(sayBox, say('opening'));
    fetch(o.url, { credentials: 'same-origin', headers: { 'Accept': 'application/json' } })
      .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
      .then(function (j) {
        fetching = false;
        if (att || sending || !j || !j.payload) { if (!att) tell(sayBox, say('open_failed')); return; }
        var kind = j.editor === 'flip' ? 'flip' : 'pad', over = editOver(kind);
        if (!over) return;
        /* Its card and small card, as the drawing's own pictures are: a copy
           posted as it is rests on them, as the first does. A picture the
           drawing does not have (the address sends on to the site's own)
           is left out, and the copy rests as such a drawing does. And its
           sharp one, where it has one (`large`), which the feed rests on. */
        return Promise.all([pictureData(j.card), pictureData(j.small), j.large ? pictureData(j.large) : null]).then(function (pics) {
          if (att || sending) return;
          if (pics[0]) j.payload.thumbnail = pics[0];
          if (pics[1]) j.payload.thumbnailSmall = pics[1];
          if (pics[0] && pics[2]) j.payload.thumbnailLarge = pics[2];
          tell(sayBox, '');
          into(over, 'again:' + o.url);
          over.pad.setPayload(j.payload, kind, Date.now());
          attachPayload(j.payload, over);
        });
      }, function () {
        fetching = false;
        tell(sayBox, say('open_failed'));
      });
  }

  window.SocialComposer = {
    edit: edit,
    again: again,
    open: function (from) { sheet.open(from || null); lift(); grow(); },
    draft: draft,
    editor: editor,
    drawBack: drawBack,
    drawingBack: function () { return back ? { id: back.id, first: back.first, own: !!back.own, ready: !!back.payload } : null; },
    quote: function (o) {
      if (sending || !o || !o.id) return;
      if (first(function () { window.SocialComposer.quote(o); })) return;
      if (view !== 'write') show('write', true);
      setQuote({ kind: o.kind === 's' || o.kind === 'c' ? o.kind : 'p', id: o.id }, o.html || '');
      sheet.open(o.from || null);
      lift();
      grow();
    },
    post: postOlder,
    isOpen: sheet.isOpen,
    attached: function () { return att ? { kind: att.kind, id: att.id || null } : null; },
    /* Who can draw back on what is attached (null: nothing that can be),
       and the rule that says whether one can (verify_socialdrawback reads
       it beside the site's own). */
    who: function () { return whoWrap && !whoWrap.hidden ? who : null; },
    drawable: drawableHere,
    quoted: function () { return quoted ? { kind: quoted.kind, id: quoted.id } : null; }
  };
})();
