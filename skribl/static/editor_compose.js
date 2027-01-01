/* COMPOSE MODE: the Pad opened from a host's post composer.
 *
 * ===========================================================================
 * WHAT IT IS, AND THE ONE RULE THAT SHAPES EVERYTHING ELSE
 * ===========================================================================
 *
 * A host's composer has a row of attachment buttons — photo, video, GIF, poll —
 * and one of them is a Skribl. Pressing it opens this editor over their feed;
 * you draw; you press "Add to post"; the drawing goes back to their draft and
 * appears inline in the post they are still writing. Press it again and the
 * editor reopens with the drawing in it. Their Post button publishes the whole
 * thing.
 *
 * THE RULE: COMPOSE MODE PUBLISHES NOTHING. It hands back the PAYLOAD, not an
 * id. This is the difference between an attachment and a post, and it is not a
 * preference — the alternative does not work:
 *
 *   * POST /api/skribls is CREATE-ONLY. There is no update route (routes.py
 *     registers one POST and two GETs). So "publish on Add, republish on edit"
 *     means every edit ORPHANS the previous skribl, and each one has spent a
 *     slot of the author's posting quota (ratelimit.py) on a drawing nobody
 *     will ever see.
 *   * A draft that is abandoned — closed tab, changed mind, "actually I'll post
 *     this tomorrow" — would have left a published, shareable skribl behind
 *     with no post attached to it. There is no way for the host to withdraw it.
 *
 * Holding the payload costs the host memory on a draft they are already
 * holding, and buys exactly the semantics an image attachment has. The single
 * POST happens once, when they post.
 *
 * ===========================================================================
 * WHAT IS HANDED BACK IS WHAT PAD WOULD HAVE POSTED
 * ===========================================================================
 *
 * editor_post.js's buildPostPayload() runs first and in full: the share-card
 * thumbnail (which becomes /s/<id>/card.png, which is the in-post player's idle
 * poster) and the mono audio bake that halves a music-bearing row. Those are
 * post-time steps, and a composed skribl that skipped them would be a second,
 * quietly different kind of post — the exact defect that file's BUG B note
 * records, one path silently stopping while the metadata looked identical.
 * There is one builder and both endings call it.
 *
 * ===========================================================================
 * THE HANDSHAKE
 * ===========================================================================
 *
 * postMessage, both ways, even though the intended deployment is SAME-ORIGIN.
 * Skribl mounts into a Flask host as a blueprint (docs/INTEGRATION.md), so the
 * overlay is normally an iframe on the host's own origin and a direct call into
 * contentWindow would work. postMessage anyway, for two reasons: it is the same
 * code if the host ever runs Skribl on its own deployment, and it keeps the
 * boundary explicit rather than letting host and editor reach into each other's
 * globals. targetOrigin is the editor's own origin by default, so a mis-mounted
 * cross-origin embed fails loudly instead of leaking a drawing to whoever is
 * framing it.
 *
 *   editor -> host   skribl:compose:ready    {editor} the editor is up; send
 *                                            a payload now if this is a re-edit
 *   host   -> editor skribl:compose:load     {payload} put this back on canvas
 *   editor -> host   skribl:compose:done     {payload, preview, hasAudio, editor,
 *                                            lines}
 *
 * `editor` is 'pad' or 'flip' (v316). Composing, the Pad's ⋯ "Flip Mode" row
 * opens Flip in the same frame and Flip's "Skribl Pad" row comes back, so the
 * frame can hold either editor. A payload goes back only into the editor that
 * made it: a one-page Flip and a Pad drawing are both `playbackMode: 'replay'`,
 * so the payload cannot say which it is, and the message does.
 *   editor -> host   skribl:compose:cancel   closed without attaching
 *   host   -> editor skribl:compose:guide    {file} a face's photo to trace
 *   host   -> editor skribl:compose:underlay {payload, first, lines} draw back: a
 *                                            drawing faint under the pen
 *                                            (lib/drawback.js)
 *   host   -> editor skribl:compose:say      {button, lead, rest, aside}
 *                                            what the host is making (below)
 *   host   -> editor skribl:compose:help     open How it works (lib/ask.js):
 *                                            a host's own page explaining
 *                                            the host, sending people on to
 *                                            the editor's own help
 *   host   -> editor skribl:compose:art      {start, art, post, line, button,
 *                                            busy, untitled} post as art,
 *                                            offered (below); start 'art' or
 *                                            'post', anything else withdraws it
 *   editor -> host   skribl:compose:done     ...with {as: 'art', title} when
 *                                            the person chose art
 *   host   -> editor skribl:compose:refused  {words} the host could not post
 *                                            the art: the sheet says why
 *   host   -> editor skribl:compose:kept     the host kept the art without
 *                                            posting it (somebody signed out:
 *                                            it asks them to sign in): the
 *                                            sheet goes away, as it was
 *   host   -> editor skribl:compose:sheet    {on} open the Post sheet on the
 *                                            drawing laid in, at one of its rows
 *                                            (`on`: speed, wrap, paper, words;
 *                                            none, the first; a host's Edit
 *                                            post: Wrap it again, inside it;
 *                                            a Change under a draw-back, or
 *                                            of who its words are for)
 *   host   -> editor skribl:compose:side     {side} which side of the paper
 *                                            is up: 'bloob', its words', or
 *                                            'skribl', the drawing's
 *   host   -> editor skribl:compose:keep     {key, since} what this editor is
 *                                            for: what was drawn for it and
 *                                            never handed over is laid in
 *                                            (lib/composekeep.js), and from
 *                                            here it is kept as it is drawn
 *   editor -> host   skribl:compose:laid     it is in, or there was none: the
 *                                            editor can be shown
 *
 * `lines` on done is {start, before, paper}: where a viewer starts and what
 * shows before Play, each in a few words or null, and its wrapping paper ('',
 * none; its name; null, no Wrap row: lib/postsheet.js lines), for a
 * host that says them under a draw-back (the owner's 2A, Dec 11). A host
 * that does asks with underlay's `lines: true`, and drawing back for it the
 * drawing goes straight back without the Post sheet, on Add and on the
 * Pad's Done (DONE HANDS IT BACK, below): three taps, Draw back, Done, Post.
 * The host's own lines open the sheet, `sheet`, for what it asks. Without
 * `lines` (a letter written back, say) the sheet asks them, as ever.
 *
 * `art` with `only: true` (start 'art', with `head`, `title` and `top`) is a
 * host saving art where it is (its Edit post): no pill, the host's `head`
 * over its `line`, the title as it was posted, `button` on the sheet's
 * button and `top` on the header's, with a check. Done is `as: 'art'` as
 * ever, and the host saves it.
 *
 * `art` is a host that posts a drawing on its own, as art (the Skribl site's
 * art posts, round six's A, its owner's "all yes", Dec 8): the Post sheet
 * shows a pill in its head's place, art or the post being written, in the
 * host's words (lib/postsheet.js offerArt). Chosen, the payload goes back on
 * `done` as ever, marked as art with its title; COMPOSE MODE STILL PUBLISHES
 * NOTHING, the host posts it and opens it, or answers `refused` and the sheet
 * says why, Try again on its button. Never on a face, a paper, a tune or a
 * draw-back. Pad and Flip alike: this file and the sheet are both editors'.
 *
 * `guide` is a face's only (?face=1, after v330): a photo the host's page
 * picked, under the canvas as a guide to trace (editor_face.js). It is never
 * part of the face: what goes back on done is the lines alone. Anywhere else
 * the Pad ignores it.
 *
 * `say` names what the host is making (Nov 26, the Skribl site's drawn letters;
 * lib/composehost.js say): the word on the header's button and the post sheet's
 * (`button`, "Send"), a pill under the header (`lead` bold, then `rest`; while
 * drawing back, Draw back's own pill says them, lib/drawback.js words), and
 * what steps aside, dimmed and saying why when tapped, as Draw back's do
 * (`aside.media`: the picture and music drawer; `aside.editor`: the door to
 * the other editor). Pad and Flip: this file serves both.
 *
 * `preview` is a flat PNG of the finished drawing, so the host can show
 * something the instant the overlay closes without waiting on anything. The
 * real in-post player renders the payload itself (SkriblInline.attach).
 */
(function (global) {
  'use strict';

  var doc = global.document;

  /* Where messages go. The host may declare an origin explicitly for a
   * cross-origin deployment; otherwise it is this page's own origin, which is
   * the same-origin blueprint case and is also the safe default — a wildcard
   * would post the drawing to whatever page happens to be framing us. */
  var HOST_ORIGIN = global.SKRIBL_COMPOSE_ORIGIN || global.location.origin;
  /* Which editor this is. Set by its template; the Pad is the default. */
  var EDITOR = global.SKRIBL_COMPOSE === 'flip' ? 'flip' : 'pad';

  function send(type, data) {
    var msg = { type: type };
    if (data) for (var k in data) if (Object.prototype.hasOwnProperty.call(data, k)) msg[k] = data[k];
    try {
      var target = global.parent && global.parent !== global ? global.parent : global.opener;
      if (target) target.postMessage(msg, HOST_ORIGIN);
    } catch (e) {
      /* No host listening (someone opened ?compose=1 directly). Not an error
       * worth breaking the editor over — the drawing surface still works. */
    }
  }

  /* WHAT THE SHEET ASKS HERE is the template's to say (_skribl_post.html),
   * from the first frame: no title, because the host's own composer already
   * has the words for this post and a second title field asks the same
   * question twice; "Viewers start at", which is part of the drawing; and,
   * when the host asked for it (?gallery=1), "Show in the Skribls gallery"
   * with the gallery caption that opens under it (lib/postsheet.js). It used
   * to hide the whole block from here, "Viewers start at" with it. The title
   * input is still in the page, hidden: buildPostPayload() reads it, gets the
   * "Untitled Skribl" default, and the host sets a real title from their
   * post's text when they publish, which is what /s/<id> unfurls with. */
  function hideDuplicateFields() {
    /* "Watch your Skribl" is a link to a post that does not exist yet. */
    var watch = doc.getElementById('postWatchBtn');
    if (watch) watch.hidden = true;
  }

  /* The page's Post sheet (lib/postsheet.js), for what the host says to it. */
  function sheet() { return global.SkriblPostSheet && global.SkriblPostSheet.current; }

  /* AN EDITOR PUT AWAY IN FULL SCREEN TAKES ITS FULL SCREEN WITH IT (the
   * owner, Dec 10: "see what happens if you go to full screen on draw and try
   * to post from the full screen. it seems like I remember that causing a
   * problem"). Draw in full screen (lib/drawfull.js) takes this page full
   * screen, and inside a host's composer that makes the host's frame its own
   * page's full screen. Handed back (Add) or put away (x), the host hid the
   * frame and the frame kept the full screen: the host's page stood in a
   * full-screen window with Esc its only way out, the button that says how
   * out gone with the frame. Art stays: the host posts it, a refusal comes
   * back to this sheet (still here, still full screen), and the host going
   * on to the post's page leaves full screen by itself. */
  function leaveFull() {
    var on = doc.fullscreenElement || doc.webkitFullscreenElement;
    var out = doc.exitFullscreen || doc.webkitExitFullscreen;
    if (!on || !out) return;
    try {
      var p = out.call(doc);
      if (p && p.catch) p.catch(function () { /* already out */ });
    } catch (e) { /* already out */ }
  }

  var api = {
    /* Called by editor_post.js's submit() once the payload is fully prepared.
     * Everything post-time has already happened by here. True when the
     * person chose art: the host posts it and answers, so the sheet stays as
     * it is (Posting…) rather than being put away. */
    deliver: function (payload, preview) {
      /* Kept as it stands while the host has it, until the host says it is
         finished with (lib/composekeep.js): a comment not yet posted can still
         lose its page. */
      if (global.SkriblKeep) global.SkriblKeep.handed();
      var media = global.SkriblPayload
        ? global.SkriblPayload.currentFrameMedia(payload)
        : (payload && payload.frames && payload.frames[0]) || null;
      var s = sheet(), art = s && s.art ? s.art() : null;
      var msg = {
        payload: payload,
        preview: preview || null,
        hasAudio: !!(media && media.music && media.music.data),
        editor: EDITOR,
        /* Where a viewer starts and what shows before Play, in a few words
           (the owner's 2A: lib/postsheet.js lines). */
        lines: s && s.lines ? s.lines() : null
      };
      if (art) { msg.as = 'art'; msg.title = art.title; }
      else leaveFull();
      send('skribl:compose:done', msg);
      return !!art;
    },
    /* The host closing the overlay itself does not need this; it is for a
     * Cancel inside the editor, so the host can drop a spinner or restore
     * focus without guessing. */
    cancel: function () { leaveFull(); send('skribl:compose:cancel'); },
    /* DRAWING BACK IN THREE TAPS (the owner's 2A): drawing back for a host
       that asked for it (the underlay's `lines`), the drawing goes straight
       back, without the Post sheet (lib/postsheet.js press, and the Pad's
       Done below). AND ANY DRAWING, for a host that asked it of the editor
       itself (?lines=1: the Skribl site's comment box, its owner's yes, Dec
       12, to three taps for a drawing in a comment; SKRIBL_LINES). */
    straight: function () {
      return !!global.SKRIBL_LINES || (linesAsked && !!(global.SkriblDrawBack && global.SkriblDrawBack.state()));
    }
  };
  var linesAsked = false;
  global.SkriblCompose = api;

  /* ---- what the host is making (skribl:compose:say) --------------------- */
  var aside = {};
  var ASIDE = { media: '#mediaOpenBtn, #sideTabs [data-drawer="photo"], #sideTabs [data-drawer="music"]', editor: '#flipBtn, #padBtn' };
  var sayPill = null;
  function tell(words, near) {
    if (typeof global.showToast === 'function') global.showToast(words, near || null);
    else if (typeof global.chip === 'function') global.chip(words);
  }
  /* What steps aside is held at the press, before the editor's own handler:
     dimmed (styles.css body.compose-aside-*), and a tap says why. */
  var guarding = false;
  function guardAside() {
    if (guarding) return;
    guarding = true;
    ['click', 'input', 'pointerdown'].forEach(function (type) {
      doc.addEventListener(type, function (e) {
        if (!e.target || !e.target.closest) return;
        for (var k in ASIDE) {
          if (!aside[k]) continue;
          var hit = e.target.closest(ASIDE[k]);
          if (!hit) continue;
          e.preventDefault();
          e.stopImmediatePropagation();
          if (type === 'click') tell(aside[k], hit);
          return;
        }
      }, true);
    });
  }
  function canvasEl() { return doc.getElementById('canvas') || doc.getElementById('pad'); }
  /* THE PILL ON FRESH PAPER: Draw along's pill, under the header, saying what
     this is and for whom. It stays while it is clear of the drawing; one that
     lies over the drawing fades away at the first stroke, so nothing sits on
     what is being drawn (the owner, Nov 23, of Draw back's pill). */
  function placePill() {
    if (!sayPill) return;
    var head = doc.querySelector('.header');
    var b = head ? head.getBoundingClientRect().bottom : 0;
    sayPill.style.top = Math.max(8, b + 8) + 'px';
  }
  function dropPill() {
    var p = sayPill;
    sayPill = null;
    global.removeEventListener('resize', placePill);
    if (!p) return;
    if (!p.animate) { p.remove(); return; }
    var a = p.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 180, easing: 'ease', fill: 'forwards' });
    a.onfinish = function () { p.remove(); };
  }
  function pillWords(el, lead, rest) {
    el.textContent = '';
    if (lead) {
      var b = doc.createElement('b');
      b.textContent = lead;
      el.appendChild(b);
    }
    if (rest) el.appendChild(doc.createTextNode(rest));
  }
  function showPill(lead, rest) {
    if (global.SkriblDrawBack && global.SkriblDrawBack.state && global.SkriblDrawBack.state()) {
      if (sayPill) dropPill();
      if (global.SkriblDrawBack.words) global.SkriblDrawBack.words(lead, rest);
      return;
    }
    if (!lead && !rest) { dropPill(); return; }
    if (!sayPill) {
      sayPill = doc.createElement('div');
      sayPill.className = 'da-pill cs-pill';
      sayPill.setAttribute('role', 'note');
      var w = doc.createElement('span');
      w.className = 'da-where cs-where';
      sayPill.appendChild(w);
      doc.body.appendChild(sayPill);
      global.addEventListener('resize', placePill);
      var down = null;
      var onDown = function (e) { down = (e.isPrimary && e.target === canvasEl()) ? { x: e.clientX, y: e.clientY, d: 0 } : null; };
      var onMove = function (e) { if (down && e.isPrimary) down.d = Math.max(down.d, Math.abs(e.clientX - down.x) + Math.abs(e.clientY - down.y)); };
      var onUp = function () {
        var was = down;
        down = null;
        if (!was || was.d <= 6 || !sayPill) return;
        var cv = canvasEl(), a = sayPill.getBoundingClientRect(), c = cv ? cv.getBoundingClientRect() : null;
        if (c && a.bottom > c.top && a.top < c.bottom && a.right > c.left && a.left < c.right) {
          doc.removeEventListener('pointerdown', onDown, true);
          doc.removeEventListener('pointermove', onMove, true);
          doc.removeEventListener('pointerup', onUp, true);
          dropPill();
        }
      };
      doc.addEventListener('pointerdown', onDown, true);
      doc.addEventListener('pointermove', onMove, true);
      doc.addEventListener('pointerup', onUp, true);
    }
    pillWords(sayPill.firstChild, lead, rest);
    sayPill.setAttribute('aria-label', (lead || '') + (rest || ''));
    placePill();
  }
  function onSay(d) {
    var word = typeof d.button === 'string' ? d.button.slice(0, 24) : '';
    if (word) {
      ['#postBtn .btn-label', '#postSubmitLabel'].forEach(function (sel) {
        var el = doc.querySelector(sel);
        if (el) el.textContent = word;
      });
      /* The sheet puts its idle word back each time it opens (lib/postsheet.js):
         this one, from now on. */
      var sub = doc.getElementById('postSubmitLabel');
      if (sub) sub.setAttribute('data-idle', word);
      var pb = doc.getElementById('postBtn');
      if (pb) pb.title = word;
    }
    aside = {};
    var a = d.aside && typeof d.aside === 'object' ? d.aside : {};
    for (var k in ASIDE) {
      if (typeof a[k] === 'string' && a[k]) aside[k] = a[k].slice(0, 160);
      doc.body.classList.toggle('compose-aside-' + k, !!aside[k]);
    }
    guardAside();
    showPill(typeof d.lead === 'string' ? d.lead.slice(0, 60) : '', typeof d.rest === 'string' ? d.rest.slice(0, 160) : '');
  }
  api.said = function () { return { aside: Object.keys(aside), pill: !!sayPill }; };

  /* POST AS ART, OFFERED (the header's `art`): never where a drawing is not a
     post's to make (a face, a paper, a tune) or answers somebody's (Draw
     back). The words are the host's, held to a pill's and a line's lengths. */
  function onArt(d) {
    var s = sheet();
    if (!s || !s.offerArt) return;
    if (global.SKRIBL_FACE || global.SKRIBL_PAPER || global.SKRIBL_TUNE
        || (global.SkriblDrawBack && global.SkriblDrawBack.state && global.SkriblDrawBack.state())) return;
    var w = function (v, n) { return typeof v === 'string' ? v.slice(0, n) : ''; };
    var offered = d.start === 'art' || d.start === 'post';
    /* ART THAT IS SAVED WHERE IT IS (`only`: a host's Edit post on art it
       posted): no pill, the host's head over its own line, the title as it
       is, its own word on the button; and on the header's button too
       (`top`, "Save"), with a check where the paper plane flew. */
    var only = offered && d.only === true && d.start === 'art';
    topWord(only ? w(d.top, 24) : '');
    s.offerArt(offered
      ? { start: d.start, art: w(d.art, 24), post: w(d.post, 24), line: w(d.line, 160), button: w(d.button, 24),
          busy: w(d.busy, 24), untitled: w(d.untitled, 24),
          only: only, head: only ? w(d.head, 60) : '', title: only ? w(d.title, 80) : '' }
      : null);
  }
  /* The header's button while art is saved where it is: the host's word and a
     check; put back as it was when the offer goes. */
  var CHECK = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" '
    + 'stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
  var topWas = null;
  function topWord(word) {
    var pb = doc.getElementById('postBtn');
    var label = pb && pb.querySelector('.btn-label');
    if (!pb || !label) return;
    var icon = pb.querySelector('svg');
    if (word) {
      if (!topWas) topWas = { label: label.innerHTML, title: pb.title, icon: icon ? icon.outerHTML : '' };
      label.textContent = word;
      pb.title = word;
      if (icon) icon.outerHTML = CHECK;
    } else if (topWas) {
      label.innerHTML = topWas.label;
      pb.title = topWas.title;
      var now = pb.querySelector('svg');
      if (now && topWas.icon) now.outerHTML = topWas.icon;
      topWas = null;
    }
  }
  /* WRAP IT AGAIN, INSIDE A HOST'S EDIT (skribl:compose:sheet), and A CHANGE
     UNDER A DRAW-BACK (the owner's 2A): the Post sheet opened on the drawing
     laid in just before. Opened itself, not by pressing Add: drawing back,
     Add hands the drawing straight back (lib/postsheet.js press). Asked
     again for a few frames while a drawing is still being laid in (Flip lays
     its pages in after its images), and on the Pad until its canvas holds
     the drawing again (app.js baseReadyNow): laid in, the canvas is cleared
     while its base decodes, and the sheet's picture is made from the
     canvas, so a sheet opened at once showed the paper without the lines
     (a draw-back's, her drawing alone: found walking the owner's 2A). */
  function onSheet(d) {
    var tries = 0, on = d && /^(paper|words|wrap|speed)$/.test(d.on) ? d.on : null;
    (function again() {
      var pb = doc.getElementById('postBtn'), s = sheet();
      var laid = typeof baseReadyNow !== 'function' || baseReadyNow();
      if (pb && !pb.disabled && s && laid) {
        if (!s.isOpen()) s.open();
        /* AT THE ROW IT WAS ASKED FOR: one of the sheet's five is up at a time (lib/postchoices.js). */
        if (on && global.SkriblPostChoices) global.SkriblPostChoices.at(on === 'paper' ? 'wrap' : on);
        /* ON ITS PAPERS (the owner's C, Dec 12): the host's "Wrapping
           paper" line, the Wrap row on Wrapping paper (lib/postsheet.js). */
        if (on === 'paper' && s.onPaper) s.onPaper();
        /* AT WHO ITS WORDS ARE FOR (Dec 29): a host's line for them. */
        if (on === 'words' && s.onWords) s.onWords();
        return;
      }
      if (++tries < 40) setTimeout(again, 75);
    })();
  }
  /* ...AND THE HOST COULD NOT POST IT: the sheet says why, in the host's
     words, and its button says Try again. */
  function onRefused(d) {
    var s = sheet();
    if (!s) return;
    s.setState('error');
    if (typeof d.words === 'string' && d.words) s.refuse(d.words.slice(0, 240));
  }
  /* KEPT, NOT POSTED (a host's Make for somebody signed out holds the art and
     asks them to sign in): the sheet goes away, its button as it was, as it
     does when a drawing is handed back. */
  function onKept() {
    var s = sheet();
    if (!s) return;
    s.setState('idle');
    if (s.isOpen && s.isOpen()) s.close();
  }

  global.addEventListener('message', function (e) {
    if (e.origin !== HOST_ORIGIN) return;
    var d = e.data;
    if (d && d.type === 'skribl:compose:say') { onSay(d); return; }
    if (d && d.type === 'skribl:compose:art') { onArt(d); return; }
    if (d && d.type === 'skribl:compose:refused') { onRefused(d); return; }
    if (d && d.type === 'skribl:compose:kept') { onKept(); return; }
    if (d && d.type === 'skribl:compose:sheet') { onSheet(d); return; }
    /* A face's photo to trace: face mode alone has the guide (editor_face.js
       is loaded only there), so anywhere else this does nothing. */
    if (d && d.type === 'skribl:compose:guide') {
      if (d.file && global.SkriblFaceGuide) global.SkriblFaceGuide.take(d.file);
      return;
    }
    /* DRAW BACK (lib/drawback.js): somebody's drawing faint under the pen,
       its shape and paper the canvas's. Sent before a re-edit's `load`, so
       the drawing comes back onto the original's shape. */
    if (d && d.type === 'skribl:compose:underlay') {
      /* `lines`: the host says the Post sheet's choices under the drawing
         itself, and a draw-back goes straight back (api.straight). */
      linesAsked = !!d.lines;
      if (d.payload && global.SkriblDrawBack) global.SkriblDrawBack.take({ payload: d.payload, first: d.first, own: !!d.own, paper: !!(d.paper && global.SKRIBL_PAPER) });
      arrived();
      return;
    }
    /* HOW IT WORKS, ASKED FOR BY THE HOST (the Skribl site's own How it
       works: its "The Pad" and "Flip" rows open the editor inside a post
       with its help showing). The editor's own drawer, opened as its menu's
       row opens it (lib/ask.js). */
    if (d && d.type === 'skribl:compose:help') {
      /* Ask comes once the page is up (_skribl_vendor.html, skriblLoadHelp):
         asked for now, and opened as it arrives. */
      var askIt = function () { if (typeof global.SkriblAskOpen === 'function') global.SkriblAskOpen(); };
      if (global.skriblLoadHelp && !global.SkriblHelpReady) global.skriblLoadHelp().then(askIt, askIt);
      else askIt();
      errand = true;   // closed as it is read, the editor goes back (below)
      return;
    }
    /* WHICH SIDE OF THE PAPER IS UP, asked of an editor that is here already
       (lib/composehost.js side; _skribl_bloob_keep.html answers). */
    if (d && d.type === 'skribl:compose:side') {
      if (global.skriblSideFor) global.skriblSideFor(d.side);
      return;
    }
    /* WHAT IT IS FOR, KEPT AS IT IS DRAWN (lib/composekeep.js). Said after a
       re-edit's `load`, so what was drawn since goes over it. */
    if (d && d.type === 'skribl:compose:keep') {
      var laid = function () { arrived(); send('skribl:compose:laid'); };
      if (global.SkriblKeep) global.SkriblKeep.start(d.key, +d.since || 0, laid);
      else laid();
      return;
    }
    if (!d || d.type !== 'skribl:compose:load' || !d.payload) return;
    /* OPENED AGAIN (`again`: the frame was never let go) AND DRAWN ON SINCE THE
       HOST LAST HAD IT: put away without Add, the lines drawn since are still
       here, and the host's copy is not laid over them. */
    if (d.again && global.SkriblKeep && global.SkriblKeep.ahead()) return;
    /* A TAKE HANDED BACK BY DONE (below) ends here, out of sight and without
       its "Saved" toast, before the drawing is laid in again (Edit drawing,
       or a Change under it): the Pad comes up as after any Done, Keep
       drawing on its canvas. */
    if (handedBack) {
      handedBack = false;
      if (typeof recording !== 'undefined' && recording && typeof endRecordingTake === 'function') endRecordingTake(true);
    }
    /* Re-editing. loadSkribl() is the same function the player and the
     * draft-restore path use, so a re-opened drawing is restored exactly as a
     * loaded draft is — including its pauseMode, which decides replay timing.
     * Flip supplies its own loader (window.SkriblComposeLoad). */
    if (typeof global.SkriblComposeLoad === 'function') global.SkriblComposeLoad(d.payload);
    else if (typeof loadSkribl === 'function') {
      /* SAYS NOTHING (the owner's pick, Dec 11): the host laying its drawing
         in again (Edit drawing, a Change under a draw-back) is not a draft
         being loaded, so the Pad does not say "Draft loaded". A file or a
         draft opened in the Pad still says so. Flip's loader says nothing. */
      loadSkribl(d.payload, false);
      /* ...and Undo reaches every line it came with (editor_draft.js
         padUndoAfterLoad). Flip's own load keeps each page's lines undoable. */
      if (typeof global.padUndoAfterLoad === 'function') global.padUndoAfterLoad();
    }
    if (global.SkriblKeep) global.SkriblKeep.settle();   // the host's drawing, not a change of the person's
    arrived();
  });
  /* The drawing the frame was said to be waiting for is in, or there was none:
     the empty canvas's words are its own again (lib/chromefit.js hold). */
  function arrived() { if (global.SkriblChromeFit && global.SkriblChromeFit.arrived) global.SkriblChromeFit.arrived(); }

  /* ADD IS NEVER GREYED OUT HERE (owner, mock A2). Standalone, a dimmed Post
   * from first paint says "this is where posting will happen". Opened from a
   * composer, the author arrived to add a drawing, the dimmed Add looked broken,
   * and a disabled button cannot say why. So in compose mode the editors keep
   * deciding WHEN there is something to add -- app.js and flip.js still write
   * postBtn.disabled exactly as before -- and this turns that into
   * data-waiting: the button looks ready, stays focusable, and a press says
   * what is missing, in the toast both editors already speak through (a
   * role=status region). Not aria-disabled: styles.css dims and deafens
   * anything carrying that, and a button that answers is not disabled.
   *
   * The property is shadowed ON THIS ONE ELEMENT, so every existing write and
   * read keeps its meaning; only the attribute that greys and deafens the
   * button is never set. The capture listener on the window runs before either
   * editor's own click handler. A host's face (?face=1, after v330) has its
   * own words on the button (data-waiting-words), as its Use says Use.
   * Where a post takes a drawing's own words, the button knows of them by now
   * (_skribl_bloob_keep.html: words alone are something to add), and is asked. */
  function addAlwaysReady() {
    var btn = doc.getElementById('postBtn');
    if (!btn) return;
    var words = btn.getAttribute('data-waiting-words');
    var native = Object.getOwnPropertyDescriptor(HTMLButtonElement.prototype, 'disabled');
    var waiting = native.get.call(btn), its = Object.getOwnPropertyDescriptor(btn, 'disabled')
      || { get: function () { return waiting; }, set: function (v) { waiting = !!v; } };
    function show() {
      native.set.call(btn, false);
      btn.toggleAttribute('data-waiting', its.get());
    }
    Object.defineProperty(btn, 'disabled', { configurable: true, get: its.get, set: function (v) { its.set(v); show(); } });
    show();
    /* A GIFT'S TUNE (?tune=1) waits for a song, not a line: nothing is drawn
       in that layer (editor_post.js useTune). A WRAPPING PAPER (?paper=1)
       waits for a line OR a photo: a picture alone is a paper, with no mark
       drawn on it (the owner's yes, Dec 6). The photo is the one the Pad
       paints and posts (editor_post.js buildPreviewCanvas reads the same). */
    function photoIn() {
      return typeof photoBgImg !== 'undefined' && !!photoBgImg
        && photoBgImg.style.display !== 'none' && !!photoBgImg.getAttribute('src');
    }
    function wait() {
      if (global.SKRIBL_TUNE) return !(typeof audioEl !== 'undefined' && audioEl);
      return its.get() && !(global.SKRIBL_PAPER && photoIn());
    }
    global.addEventListener('click', function (e) {
      if (!wait() || !e.target || !e.target.closest || e.target.closest('#postBtn') !== btn) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      // (Something is written, and what writes it is still on its way: pressed again by itself once it is here; and where it can't come, the page says so.)
      var early = doc.querySelector('.bl-early .bl-field');
      if (early && early.value.trim() && global.skriblSide) { global.skriblSide('bloob').then(function (ok) { if (ok && !btn.disabled) btn.click(); }); return; }
      var said = words || (doc.body.classList.contains('on-bloob') ? 'Write' : 'Draw') + ' something first, then Add';
      if (typeof global.showToast === 'function') global.showToast(said, btn);
      else if (typeof global.chip === 'function') global.chip(said);
    }, true);
  }

  /* ...AND CLOSED AS IT IS READ, THE EDITOR GOES BACK WHERE THE PERSON WAS
     (the owner, Nov 23: How it works opened from the site's own page closed
     into the Pad, not back to that page; WORKING-AGREEMENTS "Never stranded",
     DECISIONS "The way back"). Asked for by the host, How it works is the host
     page's errand: closed as a person closes what they have read (its ×, the
     dim around it, Escape), the editor goes as its own × sends it, back to
     the host's page. Closed by something it offers to try here (Ask's Show
     me, the little book's Draw along, a card's Try it), the person stays to
     try it, and the help is the editor's own from then on. Nothing can be
     drawn while it is open, so going loses nothing: the host keeps the frame. */
  var errand = false, readIt = false;
  function watchErrand() {
    var drawer = doc.getElementById('helpDrawer');
    if (!drawer || typeof MutationObserver === 'undefined') return;
    /* A press or a key that closes it as read: only once it has begun to close
       (a key Ask's own box takes, or a press that misses, is not one). */
    function read() {
      if (!errand || drawer.hidden) return;
      setTimeout(function () { if (drawer.classList.contains('closing')) readIt = true; }, 0);
    }
    doc.addEventListener('click', function (e) {
      if (e.target && e.target.closest && e.target.closest('#helpClose, #helpBackdrop')) read();
    }, true);
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape') read(); }, true);
    new MutationObserver(function () {
      if (!drawer.hidden || !errand) return;
      var back = readIt;
      errand = false; readIt = false;
      if (back) api.cancel();
    }).observe(drawer, { attributes: true, attributeFilter: ['hidden'] });
  }

  /* DONE HANDS IT BACK (the owner's 2A, Dec 11: "Draw back, Done, Post").
     The Pad's Done, while drawing back on somebody's drawing, hands it
     straight back to the post (lib/postsheet.js straight), as a paper goes
     back from its layer in one tap (app.js). Held at the press, before the
     Pad's own handler, so nothing of the Pad's changes under the finger
     while the editor goes: the take is left as it stands and ends out of
     sight, quietly, when the drawing is laid in again (`load`, above).
     Nothing drawn, Done does what it always does. Flip has no Done: its Add
     hands it back (flip.js openShareCompose). */
  var handedBack = false;
  function doneHandsBack() {
    if (!doc.getElementById('recordBtn') || typeof endRecordingTake !== 'function') return;
    doc.addEventListener('click', function (e) {
      if (!e.target || !e.target.closest || !e.target.closest('#recordBtn')) return;
      var s = sheet(), pb = doc.getElementById('postBtn');
      if (typeof recording === 'undefined' || !recording || !pb || !s || !s.straight || !s.straight()) return;
      if (global.SkriblCapture) global.SkriblCapture.commitActiveStroke();
      if (typeof strokes === 'undefined' || !strokes.length) return;
      e.preventDefault();
      e.stopImmediatePropagation();
      handedBack = true;
      pb.disabled = false;
      pb.click();
    }, true);
  }

  function ready() {
    hideDuplicateFields();
    addAlwaysReady();
    doneHandsBack();
    watchErrand();
    /* The header's × (compose mode only): back to the host's post. The host
     * closes its overlay on cancel and keeps the frame, so the drawing is
     * still there when the author presses the Skribl button again. */
    var close = doc.getElementById('composeCloseBtn');
    if (close) close.addEventListener('click', api.cancel);
    /* Announced AFTER the editor's own scripts have run, so a host that replies
     * immediately with a payload finds loadSkribl() defined. */
    send('skribl:compose:ready', { editor: EDITOR });
  }

  /* READY ONCE EVERY SCRIPT OF THE EDITOR'S OWN HAS RUN: at DOMContentLoaded,
     which comes after the last deferred script. This used to call ready() at
     once whenever the page was past 'loading', and a deferred script always
     is (the page is 'interactive' while its deferred scripts run): so ready
     was said as THIS script ran, with scripts still to come after it in the
     page (Draw back's lib/drawback.js, a face's editor_face.js, and
     editor_draft.js, which sets the paper). The host answers ready at once
     with what it holds (a drawing to lay under the pen, a photo to trace),
     and on a slow line that answer reached a Pad that could not take it yet
     and was dropped: the Pad opened on blank paper under "Drawing back on
     Ana’s" (main's red after #989; verify_socialdrawback 4, with those
     scripts held back). 'load' is the net for a page that has had its
     DOMContentLoaded already. */
  if (doc.readyState === 'complete') ready();
  else {
    var said = false;
    var once = function () { if (!said) { said = true; ready(); } };
    doc.addEventListener('DOMContentLoaded', once);
    global.addEventListener('load', once);
  }
})(typeof window !== 'undefined' ? window : this);
