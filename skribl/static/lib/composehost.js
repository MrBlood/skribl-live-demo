/* The pad button's lifecycle, for a HOST's composer.
 *
 *   var pad = SkriblComposeHost.create({
 *     editor: 'pad',     // or 'flip', whichever src is; the Pad when not said
 *     frame: document.getElementById('padFrame'),
 *     src:   document.body.getAttribute('data-skribl-compose'),
 *     onDone: function (payload, preview, hasAudio, lines) { ... },
 *     onCancel: function () { ... }
 *   });
 *   padButton.addEventListener('click', pad.open);
 *
 *   pad.guide(file);   // a face's only: open it with a photo to trace
 *   pad.openDraft(id); // one of the person's saved drafts, in the editor
 *   pad.underlay({payload, first, lines}); // draw back: a drawing faint under the pen
 *   pad.say({button, lead, rest, aside}); // what the host is making (below)
 *   pad.art({start, art, post, line, button, busy, untitled}); // post as art (below)
 *   pad.refuse(words);  // the art could not be posted: the editor's sheet says why
 *   pad.kept();         // the art was kept, not posted: the editor's sheet goes away
 *   pad.side('bloob');  // which side of the paper it comes up on: its words' (below)
 *   pad.keep(key);      // what it is about to be opened for, kept as it is drawn (below)
 *   pad.forget(key, editor); // posted, or taken out: it is kept no more
 *
 * KEPT WHILE IT IS DRAWN (Dec 21: a drawing being made over a page went when
 * that page did, by a reload or a nudge tapped on a phone, and nothing somebody
 * is making is lost). Name what the editor is for before you open it, keep('a
 * comment on 12'), in words only you read, and it keeps the drawing on this device
 * as it is drawn (lib/composekeep.js); opened for that again, on this page or
 * after it, it comes up as it was left. ONE DOOR'S DRAWING IS NEVER SHOWN AT
 * ANOTHER: a new key lets go of everything the handle held for the last one
 * (its payload, a drawing under the pen) and opens a fresh editor. So say keep()
 * first, then setPayload() or underlay(), then open(). Whoever is using the
 * page belongs in the key: two people who sign in on one browser must never see
 * each other's. Say forget() when the drawing is posted, sent or taken out; put
 * away with its × it stays. setPayload's third argument is when you were handed
 * what you give it (Date.now()), so that what was drawn after it, and never
 * handed over, comes back and what came before it does not. With no key nothing
 * is kept. The keeping is the editor's, in its own address's storage: on
 * another origin than yours forget() cannot reach it, and keep() does nothing.
 * (A line drawn there before the editor's own files have come, and the page then
 * gone, is kept for that key too: it is said on the frame, data-skribl-for.)
 *
 * DRAWING BACK IN THREE TAPS (the Skribl site's Draw back, Done, Post: its
 * owner's 2A, Dec 11). A host that says the Post sheet's choices under the
 * drawing itself asks for it with underlay's `lines: true`: the editor then
 * hands a draw-back straight back on Add and the Pad's Done, without its Post
 * sheet, and onDone's `lines` is {start, before, paper}, where a viewer starts
 * and what shows before Play in a few words (null for either the editor does
 * not ask), and its wrapping paper ('' with none on, its name with one, null
 * with no Wrap row: the site's own line, its owner's C, Dec 12), each line
 * the host's own button opening the sheet (the editor's
 * `skribl:compose:sheet`, `on: 'speed'` for where viewers start, `'wrap'` for
 * what shows before Play, `'paper'` for the paper's line, on its papers,
 * `'words'` for one that says who the drawing's words are for:
 * editor_compose.js). Without `lines` the sheet asks
 * them, as ever: a host that does not show them never loses them.
 *
 * POST AS ART (the Skribl site's art posts: round six's A, its owner's "all
 * yes", Dec 8). A host that posts a drawing on its own, as art, offers it with
 * art(o): the editor's Post sheet shows a pill in its head's place, art or the
 * post being written, in the host's words (`art`, `post`: "Post as art", "Add
 * to a post"; `line`, said under the pill when art is chosen; `button`, the
 * sheet's button for art; `busy`, its word while the host posts; `untitled`,
 * the title field's word for none), starting on `start` ('art' or 'post').
 * Sent on every `ready` until clear() or art(null). Chosen, the drawing comes
 * back as ever, with its title, to opts.onArt(payload, preview, title, editor) and
 * NOT to onDone: the overlay stays up, its sheet saying the host's `busy`,
 * while the host posts it. Posted, the host goes on (opens the art); refused,
 * it calls refuse(words) and the sheet says them, its button Try again; kept
 * without posting (the Skribl site's Make for somebody signed out, which
 * holds the drawing and asks them to sign in), it calls kept() and the sheet
 * goes away, its button as it was, before the host puts the editor away. A
 * host without onArt never offers it. Posting stays the host's (below).
 *
 * WHAT THE HOST IS MAKING, SAID IN THE EDITOR (Nov 26, the Skribl site's drawn
 * letters: "Words follow what the user does"). say(o) gives the editor the
 * word on its button and its sheet's (`button`: "Send" where Add would hand
 * the drawing to a post), a pill under its header (`lead` in bold, then
 * `rest`: "A letter to Ana · only the two of you see it"; while drawing back,
 * Draw back's own pill says them), and what steps aside, each with the words
 * a tap on it says (`aside`: {media: "...", flip: "..."}, the picture and
 * music drawer and the door to the other editor). Sent on every `ready`
 * until clear(), as underlay is; null says nothing.
 * A SAVED DRAFT, OPENED IN YOUR COMPOSER (Nov 14, the Skribl site's "Use one
 * you made"). openDraft(id) opens the editor at its own address with
 * ?draft=<id>, the editors' own hand-off (lib/savedrafts.js), so the draft
 * is on the canvas when it rises, and Add to post hands it back as any
 * drawing is handed back: through the one builder (editor_compose.js), its
 * card and its music cut to the loop included. A draft is the editor's own
 * object, never a post's payload, so a host cannot attach one without its
 * editor. Whatever the frame held goes: the draft is what is being added.
 * Give the handle of the editor that made it (a draft's `kind`, "pad" or
 * "flip"). Opened again afterwards, the frame is the one this handle loaded,
 * so rule 2 applies and what was added is pushed back in.
 *
 * A FACE'S PHOTO TO TRACE (after v330). In the Pad's face mode (?face=1),
 * guide(file) opens the editor and hands it a photo the host's page picked
 * (a File from an <input type=file>, which a click on the host's own page
 * has to open: the frame cannot open a picker for it). The photo sits under
 * the canvas as a guide, and what comes back on done is the lines alone
 * (editor_face.js). Sent once the editor says it is ready, or at once if it
 * already has.
 *
 * WHAT THIS OWNS, and why each of these is a rule rather than a preference.
 * Skribl's side of compose mode is two things: the editor at ?compose=1 and the
 * four postMessage types in editor_compose.js. The HOST's side is the sequence
 * below, and every host writes the same one — so it lives here once instead of
 * being retyped, correctly or otherwise, by everyone who mounts Skribl.
 *
 *   1. THE SRC IS SET ON FIRST OPEN, NEVER IN MARKUP. The Pad is a whole
 *      application with a stylesheet and thirty-odd scripts. A composer that
 *      puts src= in its HTML has charged every visitor for a drawing tool they
 *      never opened, on every page view of the feed.
 *   2. RE-OPENING AN ALREADY-LOADED EDITOR PUSHES THE PAYLOAD DIRECTLY.
 *      `skribl:compose:ready` fires once per load, so on the second press the
 *      iframe is still there and will not announce itself again. Be precise
 *      about what this buys, because the obvious claim — "otherwise the editor
 *      reopens empty" — is FALSE in the simple case and was written here before
 *      it was checked: the editor kept the author's drawing on its own canvas,
 *      so a host that answers only `ready` looks correct. What it is really
 *      doing is trusting the editor's retained state, which is a coincidence
 *      rather than a contract. This rule makes the editor show THE DRAFT'S
 *      payload every time, which is the difference the moment the two are not
 *      the same drawing — a host calling setPayload() to re-edit the Skribl on
 *      an already-saved post, into a frame still loaded from a previous
 *      compose. verify_compose.py counts the message rather than the ink,
 *      because the ink assertion stays green with this rule disabled.
 *   3. CLEARING RESETS THE FRAME TO about:blank. Otherwise "remove" leaves the
 *      editor loaded with the removed drawing, and the next pad press reopens
 *      exactly what was just thrown away.
 *   4. ORIGIN IS CHECKED IN AND TARGETED OUT, never '*'. Same-origin is the
 *      normal case — Skribl mounts as a blueprint — but a wildcard hands the
 *      author's drawing to whatever page is framing the editor, and the check
 *      on the way in is what stops another frame injecting one.
 *
 * WHAT THIS DOES NOT OWN: the overlay's appearance, the attachment preview, and
 * POSTING. Posting is the host's, and deliberately: a real host writes their own
 * row and stores the id on it, or calls skribl.create_post() server-side and
 * never posts from the browser at all. A module that posted for them would have
 * to guess which. See docs/INTEGRATION.md.
 *
 * A DRAWING'S OWN WORDS (`bloob: true`; FUTURE.md 6az): a host whose posts take
 * them (skribl/bloobs.py) says so here, and the editor's address asks for the
 * paper's back (&bloob=1), so it has its pill from the first frame (_skribl_side_pill.html). Never
 * drawing back: that is an answer on somebody else's paper, and holds none. The
 * words come back in the payload (`payload.bloob`), and go in again with it.
 * AND A DOOR THAT OPENS ON THE WORDS (the Skribl site's third, a Bloob beside
 * Draw and Flip: its owner's "Yes", Dec 31): say side('bloob') before open(),
 * and the same paper comes up with its words' side up, ready to write, from its
 * first frame (&side=bloob); side('skribl'), its drawing's, for the door that
 * draws. One paper either way, and the pill turns it over. An editor that is
 * up already turns to it (skribl:compose:side). Nothing said, it is as it was
 * left, as ever. Only for a host that says `bloob`.
 *
 * NO ROUTE LITERALS. `src` is passed in, because only the server knows where
 * the blueprint is mounted (verify_seam.py SECTION 1 enforces this).
 *
 * NOT LOADED BY THE IN-POST PLAYER. A page that only DISPLAYS Skribls never
 * composes one, so this is not in skribl_inline_assets() and does not count
 * against the embed ratchet — the same reader-is-not-the-writer split
 * lib/postedcard.js is on.
 */
(function (global) {
  'use strict';

  var PREFIX = 'skribl:compose:';

  function create(opts) {
    opts = opts || {};
    var frame = opts.frame, src = opts.src;
    if (!frame || !src) {
      // The src is the editor URL the SERVER rendered (url_for), because only
      // the server knows the mount prefix. Said here, where it is stripped
      // before serving, so every host page does not carry the sentence
      // (verify_inline, THE COMPOSE COST); docs/INTEGRATION.md says it too.
      throw new Error('SkriblComposeHost.create needs {frame, src}');
    }
    /* The host's own origin by default. A host serving Skribl from a different
       origin passes it, and must also set window.SKRIBL_COMPOSE_ORIGIN on the
       editor page so the two agree — the editor targets the host, not '*'. */
    var origin = opts.origin || global.location.origin;

    var payload = null,
    /* Which editor made the payload, and which one the frame is showing now.
       Composing, the frame can hold the Pad or Flip (the ⋯ menu switches), and
       a drawing goes back only into the editor that made it: a one-page Flip
       and a Pad drawing share a payload shape, so the payload cannot tell them
       apart. Hosts written before v316 never see a difference: the Pad is the
       default on both sides. */
      payloadEditor = 'pad', frameEditor = 'pad', loaded = false, open_ = false,
    /* A face's photo to trace, waiting for the editor to be ready. */
      guideFile = null,
    /* DRAW BACK: the drawing under the pen ({payload, first}), sent on every
       `ready` (before a re-edit's load, so the drawing comes back onto its
       shape) until clear(). */
      under = null,
    /* WHAT THE HOST IS MAKING ({button, lead, rest, aside}; say), sent on
       every `ready` until clear(). */
      words = null,
    /* POST AS ART, OFFERED ({start, art, post, line, button, busy, untitled};
       art), sent on every `ready` until clear() or art(null). */
      offer = null,
    /* The address this handle last gave the frame: `src`, or a draft's
       (openDraft). A frame holding either is this handle's own editor. */
      current = null,
    /* WHAT IT IS FOR (keep), and what the editor in the frame was opened for;
       when the payload was handed over; and the wait for what was kept (four
       and a half seconds at the most, then the editor is shown anyway). */
      door = '', inside = '', payloadAt = 0, wait = 0, NOTE = 'skribl_kept:',
    /* Which side of the paper is asked for (side), and what the editor in the
       frame was last told. */
      wanted = '', told = '';
    function noted(ed) {
      try { return door && JSON.parse(global.localStorage.getItem(NOTE + door + '/' + ed)); } catch (e) { return null; }
    }
    /* The shape of what is about to be laid in, said on the frame for the editor
       to start in, its empty words held back (lib/chromefit.js coming): the
       host's drawing, the one it will be drawn back on, else what was kept. */
    function coming() {
      var ed = opts.editor || 'pad', it = payload && payloadEditor === ed ? payload : under && under.payload, c = it && it.canvasSize, n = noted(ed);
      return c ? [c.cssWidth, c.cssHeight, (it.frames || []).length].join('x') : n ? n.shape : '';
    }
    /* The editor can be shown: at once, or once what was kept is on its canvas
       (said by the editor, or given up on). */
    function risen() {
      clearTimeout(wait);
      wait = 0;
      sendGuide();
      if (opts.onReady) opts.onReady();
    }

    function post(type, data) {
      var msg = { type: PREFIX + type };
      if (data) for (var k in data) if (data.hasOwnProperty(k)) msg[k] = data[k];
      /* A frame not ready to receive yet is not an error: `ready` is what
         tells us it is, and rule 2's direct push only runs when we already
         saw one. */
      try { frame.contentWindow.postMessage(msg, origin); } catch (e) { /* not yet */ }
    }

    function onMessage(e) {
      if (e.origin !== origin) return;
      if (frame.contentWindow && e.source !== frame.contentWindow) return;
      var d = e.data;
      if (!d || typeof d.type !== 'string' || d.type.indexOf(PREFIX) !== 0) return;
      var kind = d.type.slice(PREFIX.length);
      if (kind === 'ready') {
        loaded = true;
        frameEditor = d.editor || 'pad';
        if (under) post('underlay', under);
        if (words) post('say', words);
        if (offer) post('art', offer);
        turned();
        /* Re-editing: hand back what the draft is holding. A first open has no
           payload and sends nothing, which is what leaves the canvas blank. */
        var mine = payload && payloadEditor === frameEditor;
        if (mine) post('load', { payload: payload });
        if (door) {
          post('keep', { key: door, since: mine ? payloadAt : 0 });
          if (noted(frameEditor)) { clearTimeout(wait); wait = setTimeout(risen, 4500); return; }
        }
        risen();
      } else if (kind === 'laid') {
        if (wait) risen();
      } else if (kind === 'done') {
        /* ART, chosen where it was offered: the host's to post; the overlay
           stays up, its sheet saying so, until the host goes on or refuses. */
        if (d.as === 'art' && offer) { opts.onArt(d.payload, d.preview, d.title || '', frameEditor); return; }
        payload = d.payload;
        payloadEditor = d.editor || 'pad';
        payloadAt = Date.now();
        close();
        if (opts.onDone) opts.onDone(d.payload, d.preview, d.hasAudio, d.lines || null);
      } else if (kind === 'cancel') {
        close();
        if (opts.onCancel) opts.onCancel();
      }
    }

    global.addEventListener('message', onMessage);

    /* Up, and the host told (every way the editor comes up ends here). */
    function shown() {
      open_ = true;
      if (opts.onOpen) opts.onOpen();
    }
    function open() {
      if (!current || frame.getAttribute('src') !== current || inside !== door) {
        /* First open, reopened after a clear(), or opened for something else
           (keep). `ready` will arrive and rule 2 does not apply yet. */
        load(home());
      } else if (loaded && payload && payloadEditor === frameEditor) {
        /* RULE 2. Already loaded, so no second `ready` is coming; push the held
           drawing or the author reopens an empty canvas over their own work. */
        post('load', { payload: payload, again: true });
      }
      if (frame.getAttribute('src') === current) turned(true);
      shown();
    }
    /* The editor's address for what it is about to be opened for (A DRAWING'S OWN WORDS, the header). */
    function home() {
      told = opts.bloob && !under ? wanted : '';
      return opts.bloob && !under ? src + (src.indexOf('?') >= 0 ? '&' : '?') + 'bloob=1' + (told === 'bloob' ? '&side=bloob' : '') : src;
    }
    /* ...and one that is there already is turned to it: every time its door is pressed, since whoever
       drew there may have turned the paper since; and as it says it is ready, if another door was pressed
       while it was still coming. */
    function turned(again) {
      if (!loaded || !wanted || under || (!again && wanted === told)) return;
      told = wanted;
      post('side', { side: wanted });
    }
    /* A fresh editor in the frame, for what keep() last said (`loads` counts
       them: a host with a veil of its own over the frame asks, fresh). */
    var loads = 0;
    function load(at) {
      loads++;
      loaded = false;
      inside = door;
      /* ...and what it is for, for a line drawn before the editor's own files have come and the page then gone. */
      [['coming', coming()], ['for', door]].forEach(function (q) { var k = 'data-skribl-' + q[0]; if (q[1]) frame.setAttribute(k, q[1]); else frame.removeAttribute(k); });
      current = at;
      frame.setAttribute('src', at);
    }
    /* What it is about to be opened for (the header's KEPT WHILE IT IS DRAWN). */
    function keep(k) {
      k = k && origin === global.location.origin ? String(k) : '';
      if (k === door) return;
      door = k;
      payload = guideFile = under = null;
      payloadEditor = 'pad';
      payloadAt = 0;
    }
    /* Finished with (`ed`: what that editor made of it alone): its note goes,
       here and now, and the note is the word on whether anything is kept; the
       rest is swept by the next editor.
       THIS PAGE'S DRAWING, NEVER ANOTHER TAB'S (lib/composekeep.js, TWO TABS).
       An editor in the frame that was opened for it lets go of its own, where
       it keeps it (SkriblKeep.forget). With none (the drawing came back from
       the host's own shelf after a reload), the door's note goes as it always
       did unless it says it is somebody else's: signed by a page, and never
       handed to a host (`h`). And a word is left for the next editor opened
       for it (skribl_gone:), which lets go of what else was handed and waits. */
    function forget(k, ed) {
      (ed ? [ed] : ['pad', 'flip']).forEach(function (e) {
        var s = (k || door) + '/' + e, S, n;
        try { if (frame.contentWindow.SkriblKeep.forget(s)) return; } catch (x) { /* none here, or another origin's */ }
        try {
          S = global.localStorage;
          if ((n = JSON.parse(S.getItem(NOTE + s))) && (!n.by || n.h)) S.removeItem(NOTE + s);
          S.setItem('skribl_gone:' + s, Date.now());
        } catch (x) { /* nothing kept here */ }
      });
    }

    function sendGuide() {
      if (!guideFile || !loaded) return;
      post('guide', { file: guideFile });
      guideFile = null;
    }

    function guide(file) {
      guideFile = file || null;
      if (!open_) open();
      sendGuide();
    }

    /* DRAW BACK (lib/drawback.js): a fresh editor with `o.payload` faint under
       the pen. Whatever the frame held goes, as openDraft's does. */
    function underlay(o) {
      under = o && o.payload ? { payload: o.payload, first: o.first || '', own: !!o.own, paper: !!o.paper, lines: !!o.lines } : null;
      payload = guideFile = null;
      payloadEditor = frameEditor = 'pad';
      load(home());
      shown();
    }

    /* What the host is making (the header's WHAT THE HOST IS MAKING): kept
       for every `ready`, and said at once to an editor already up. */
    function say(o) {
      words = o ? { button: o.button || '', lead: o.lead || '', rest: o.rest || '', aside: o.aside || null } : null;
      if (loaded && words) post('say', words);
    }
    /* Post as art, offered (the header's POST AS ART): kept for every
       `ready`, and said at once to an editor already up; art(null) takes it
       back, from an editor already up too. */
    function art(o) {
      offer = o && opts.onArt ? o : null;
      if (loaded) post('art', offer || {});
    }

    function close() {
      if (!open_) return;
      open_ = false;
      if (opts.onClose) opts.onClose();
    }

    /* One of the person's saved drafts, on the canvas as the editor rises
       (the header's A SAVED DRAFT). Nothing is held for it until Add hands
       it back, and `ready` then pushes nothing over it. */
    function openDraft(id) {
      if (!id) return;
      payload = guideFile = null;
      var at = home();
      load(at + (at.indexOf('?') >= 0 ? '&' : '?') + 'draft=' + encodeURIComponent(String(id)));
      shown();
    }

    function clear() {
      payload = guideFile = under = words = offer = current = null;
      payloadEditor = frameEditor = 'pad';
      loaded = false;
      inside = '';
      /* RULE 3. Drop the editor as well as the payload, so the next open starts
         blank rather than reopening the drawing just removed. */
      frame.setAttribute('src', 'about:blank');
    }

    return {
      open: open,
      guide: guide,
      openDraft: openDraft,
      underlay: underlay,
      say: say,
      art: art,
      /* The art could not be posted: the editor's sheet says why. */
      refuse: function (w) { post('refused', { words: String(w || '') }); },
      /* The art was kept, not posted: the editor's sheet goes away. */
      kept: function () { post('kept', {}); },
      /* Which side of the paper it comes up on, said before open(). */
      side: function (to) { wanted = opts.bloob && (to === 'bloob' || to === 'skribl') ? to : ''; },
      close: close,
      clear: clear,
      keep: keep,
      forget: forget,
      fresh: function () { return loads; },
      isOpen: function () { return open_; },
      payload: function () { return payload; },
      /* Which editor made what it holds ('pad' or 'flip'), so a host that
         kept the drawing can hand it back to the same one (setPayload). */
      editor: function () { return payloadEditor; },
      /* Re-editing a Skribl already on a saved post: give the module the
         payload before the first open and `ready` will carry it in. */
      setPayload: function (p, editor, at) { payload = p || null; payloadEditor = editor || 'pad'; payloadAt = at || 0; },
      /* Gone for good: the editor let go and everything held dropped, as
         clear() drops it, and no message heard after. */
      destroy: function () {
        global.removeEventListener('message', onMessage);
        clear();
      }
    };
  }

  global.SkriblComposeHost = { create: create };
})(window);
