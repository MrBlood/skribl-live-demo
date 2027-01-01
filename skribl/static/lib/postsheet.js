/* The Post sheet — shared by Pad and Flip (skribl/_skribl_post.html).

   THE OWNER, LOOKING AT BOTH: "shouldn't flip and pad look the same? flip is
   not as clean as pad". They were two dialogs. The Pad's was this sheet, which
   v293 had cleaned up -- the drawing as its preview, labelled fields, one Post
   button, a status line that says what happened, and Watch / Share / Copy link
   on one row. Flip's was an older centred card that had drifted on its own: no
   gap between its two fields, its title, link and buttons in the browser's
   Arial, a link field that cut the address off, and a button row that wrapped.

   One markup and this one module now, as the export chooser and the tool shelf
   already are. What stays with each editor is what genuinely differs: the
   payload, the network call and what a post leaves behind (the Pad's
   editor_post.js, Flip's shareSkribl). Both drive the sheet through the handle
   attach() returns: each binds its Add to the handle's press(), which opens
   the sheet, or, drawing back inside a host's composer, hands the drawing
   straight back (DRAWING BACK, NO SHEET, below; cfg.start says where a
   viewer starts, for the host's line about it).

   Everything below was editor_post.js's, moved rather than copied, comments and
   all, so the Pad behaves exactly as it did. */
(function () {
  'use strict';

  function attach(cfg) {
    var $ = function (id) { return document.getElementById(id); };
    var overlay = $('postOverlay');
    if (!overlay) return null;
    var sheet = $('postSheet');
    var titleInput = $('postTitleInput');
    var captionInput = $('postCaptionInput');
    var charCount = $('postCharCount');
    var previewImg = $('postPreviewImg');
    var previewFrame = $('postPreview');
    var submitBtn = $('postSubmitBtn');
    var publicInput = $('postPublicInput');   // in compose mode only with the host's ?gallery=1
    var submitLabel = $('postSubmitLabel');
    var postIcon = $('postSubmitIcon');
    var backupIcon = $('postBackupIcon');
    var backingUp = false;   // the button is Save as a file (offerBackup)
    var soundMark = $('postSound');
    var soundDot = $('postSoundDot');
    var soundText = $('postSoundText');
    var watchBtn = $('postWatchBtn');
    var shareBtn = $('postShareBtn');
    var copyBtn = $('postCopyBtn');
    var resultRow = $('postResult');
    var keyRow = $('postKeyRow');        // absent in compose mode and when signed in
    var keyBtn = $('postKeyBtn');
    var publicSub = $('postPublicSub');
    var lastKey = null;
    var status = $('postStatus');
    var statusLabel = $('postStatusLabel');
    var progressFill = $('postProgressFill');
    var body = $('postBody');
    var foot = $('postFoot');            // the band Post is on (POST STAYS ON THE SCREEN)
    var capAdd = $('postCaptionAdd');    // "Add a caption" (THE CAPTION FOLDS); absent in compose mode
    var capField = $('postCaptionField');
    var toast = cfg.toast || function () {};
    var lastPostUrl = null, lastPostTitle = '';
    // POSTED!, THE MOMENT (_skribl_post.html): the band, the card, and where
    // to go next. None of it is rendered in compose mode.
    var done = $('postDone');
    var next = $('postNext');
    var jumpImg = $('postJump');
    var cardMedia = $('postCardMedia');
    var cardPic = $('postCardPic');
    var cardTpl = $('postCardTpl'), cardBox = null;   // the player's box, put in on the first post
    var cardTitle = $('postCardTitle');
    var cardCaption = $('postCardCaption');
    var cardMore = $('postCardMore');
    var cardMeta = $('postCardMeta');
    var homeBtn = $('postHomeBtn');
    var homeLabel = $('postHomeLabel');
    var anotherBtn = $('postAnotherBtn');
    var closeBtn = $('postCloseBtn');
    var previewBg = null, previewRatio = 1.6;
    var closeTimer = null;
    var posting = false;
    /* A POST THAT NEVER ANSWERS (v321 preflight, PF-029). The sheet cannot be
       closed while it posts, so a request that hung left "Posting…" on screen
       with nothing to press for as long as it hung. After SLOW_MS the busy
       button becomes Cancel, in its own place, so nothing moves under the
       finger; the editor aborts its request and keeps its Idempotency-Key, so
       Try again finds a post the server may already have made. Not a timeout:
       24 MB on a slow line can honestly take a minute. */
    var SLOW_MS = cfg.slowMs || 20000;
    var slowTimer = null, slow = false;
    function clearSlow() { clearTimeout(slowTimer); slowTimer = null; slow = false; }

    /* THE REASON IS ON SCREEN. The status line is the sheet's last row, and on
       a desk window 820px tall it sat 10px under the sheet's bottom edge, not
       drawn: a post that failed showed "Try again" and no reason, unless you
       thought to scroll a sheet that did not look scrollable (measured for the
       v322 plan's decisions, both themes). So whenever the line shows or
       changes, the sheet scrolls just far enough to bring it in, with a little
       air under it. Watched rather than called from each state: both editors
       write the line themselves after setState(), and the Pad's device-only
       save never calls setState() at all. */
    function revealStatus() {
      if (!sheet || status.hidden || overlay.hidden) return;
      // On the band pinned to the sheet's foot it is on the screen already
      // (POST STAYS ON THE SCREEN): nothing to scroll.
      if (pinned()) return;
      // A reason is a card right above Try again (styles.css), so the button
      // under it comes into view too: the press that fixes it, not half of it.
      var last = status;
      if (status.classList.contains('error') && submitBtn.getClientRects().length
          && submitBtn.getBoundingClientRect().bottom > status.getBoundingClientRect().bottom) last = submitBtn;
      var room = Math.min(sheet.getBoundingClientRect().bottom, window.innerHeight) - 12;
      var over = last.getBoundingClientRect().bottom - room;
      if (over > 0) sheet.scrollTop += Math.ceil(over);
      // A layout where something other than the sheet scrolls: the browser's own way.
      if (last.getBoundingClientRect().bottom > window.innerHeight) last.scrollIntoView({ block: 'nearest' });
    }
    /* POST STAYS ON THE SCREEN (the owner's B, Dec 5; styles.css .post-foot):
     * the band keeps to the sheet's foot while the sheet scrolls, and while
     * anything is under it, one screen pixel of the paper's edge shows above
     * it (.is-under). What scrolls into view, a field taking the focus
     * included, stops above the band (scroll-padding), so nothing is shown
     * to you under it. Asked again as the sheet scrolls and as anything in
     * it or the band changes size. */
    function pinned() { return !!(foot && foot.getClientRects().length && getComputedStyle(foot).position === 'sticky'); }
    function footEdge() {
      if (!foot || !sheet || overlay.hidden) return;
      var pin = pinned();
      foot.classList.toggle('is-under', pin && sheet.scrollHeight - sheet.scrollTop - sheet.clientHeight > 1);
      sheet.style.scrollPaddingBottom = pin ? foot.offsetHeight + 'px' : '';
    }
    if (foot && sheet) {
      sheet.addEventListener('scroll', footEdge, { passive: true });
      if (typeof ResizeObserver === 'function') {
        var footSize = new ResizeObserver(footEdge);
        footSize.observe(sheet);
        footSize.observe(body);
        footSize.observe(foot);
      } else {
        addEventListener('resize', footEdge);
      }
    }

    if (status && typeof MutationObserver === 'function') {
      var revealFrame = 0;
      new MutationObserver(function () {
        cancelAnimationFrame(revealFrame);
        revealFrame = requestAnimationFrame(revealStatus);   // after the caller's words are laid out
      }).observe(status, { attributes: true, attributeFilter: ['hidden', 'class'],
                           childList: true, characterData: true, subtree: true });
    }

    function updateCharCount() {
      // The limit is whatever the field enforces (rendered from
      // skribl_limits.caption); a literal here drifted to 280 against 300.
      charCount.textContent = captionInput.value.length + ' / ' + captionInput.maxLength;
    }

    // states: 'idle' | 'sending' | 'success' | 'error'
    /* The button's resting label comes from the DOM, not from a literal here.
     * The template renders it ("Post to Skribl", or "Add to post" in compose
     * mode) and setState('idle') used to overwrite it with a hardcoded copy —
     * which was already a duplicate of the template's string and would have
     * silently relabelled the compose button back to publishing the first time
     * anything reset the sheet. Same reason the busy verb is chosen by mode:
     * compose is not posting, and must not say it is. */
    var IDLE_LABEL = (submitLabel.textContent || '').trim() || 'Post to ' + ((window.SKRIBL_WORDS || {}).app || 'Skribl');
    var BUSY_LABEL = cfg.compose ? 'Adding…' : 'Posting…';

    function setState(state) {
      clearSlow();
      if (state === 'idle') {
        posting = false;
        unpost();
        status.hidden = true;
        status.classList.remove('error', 'is-stopped');
        progressFill.style.width = '0%';
        if (resultRow) resultRow.hidden = true;
        if (watchBtn) watchBtn.hidden = true;
        if (shareBtn) shareBtn.hidden = true;
        if (copyBtn) copyBtn.hidden = true;
        if (keyRow) keyRow.hidden = true;
        lastKey = null;
        body.style.opacity = '';
        titleInput.disabled = false;
        captionInput.disabled = false;
        if (capAdd) capAdd.disabled = false;
        if (publicInput) publicInput.disabled = false;
        submitBtn.disabled = false;
        submitBtn.hidden = false;
        // A host's own word for it (editor_compose.js, skribl:compose:say:
        // "Send" for a letter), held on the label, wins over the template's.
        submitLabel.textContent = submitLabel.getAttribute('data-idle') || IDLE_LABEL;
        showBackup(false);
      } else if (state === 'sending') {
        posting = true;
        status.hidden = false;
        status.classList.remove('error', 'is-stopped');
        // Art posts (POST AS ART, below): the host posts it, so it says so.
        statusLabel.textContent = asArt ? artOffer.busy : editing ? 'Saving…' : BUSY_LABEL;
        progressFill.style.width = '35%';
        // The host's post is the host's to cancel: no Cancel for art.
        if (cfg.cancel && !asArt) slowTimer = setTimeout(function () {
          if (!posting) return;
          slow = true;
          statusLabel.textContent = 'Still posting \u2014 a slow connection can take a minute.';
          submitLabel.textContent = 'Cancel';
          submitBtn.disabled = false;
        }, SLOW_MS);
        body.style.opacity = '0.5';
        titleInput.disabled = true;
        captionInput.disabled = true;
        if (capAdd) capAdd.disabled = true;
        if (publicInput) publicInput.disabled = true;
        submitBtn.disabled = true;
        // The card plays the post in the in-post player: asked for now, so it
        // is here by the time the server answers.
        if (done && !still()) loadPlayer().catch(function () {});
      } else if (state === 'success') {
        posting = false;
        sent = { title: titleInput.value, caption: captionInput.value };   // the post's words now (words(), below)
        progressFill.style.width = '100%';
        statusLabel.textContent = 'Posted!';
        submitBtn.hidden = true;
        // The form stays on screen at full strength as the record of what was
        // posted; its fields stay disabled (set by 'sending') until the sheet
        // is opened again. It used to sit at the sending state's half opacity
        // with the title wiped (v293, from a phone).
        body.style.opacity = '';
      } else if (state === 'error') {
        posting = false;
        status.classList.add('error');
        // HIS OOPS BESIDE THE REASON (N5, styles.css), but for a post the
        // person stopped: nothing went wrong there, so the plain mark.
        status.classList.toggle('is-stopped', stopped);
        stopped = false;
        statusLabel.textContent = 'Couldn’t post — try again';
        progressFill.style.width = '100%';
        body.style.opacity = '';
        titleInput.disabled = false;
        captionInput.disabled = false;
        if (capAdd) capAdd.disabled = false;
        if (publicInput) publicInput.disabled = false;
        submitBtn.disabled = false;
        submitBtn.hidden = false;
        submitLabel.textContent = 'Try again';
      }
    }

    /* A REFUSAL BEFORE ANYTHING IS SENT, said where the post would have gone.
     * Flip's page and point budgets answer before the network does, and the
     * remedy is to change the drawing, not to press again -- so the status
     * line carries the sentence and the button keeps its own word. */
    function refuse(message) {
      status.hidden = false;
      status.classList.add('error');
      status.classList.remove('is-stopped');
      statusLabel.textContent = message;
      progressFill.style.width = '100%';
    }

    /* TOO LONG TO POST (the Pad plan, step 2; the owner's pick A). The reason
     * in plain words, said before anything is sent, and the button becomes the
     * one thing that helps: Save as a file, the ⋯ menu's own words and icon,
     * which makes a .skribl file. Pressing it puts the sheet away and opens the
     * editor's own backup (cfg.backup), the drawer the menu opens. Every open
     * starts at idle, which puts Post back. An editor with no backup to offer
     * gets the refusal alone. */
    function offerBackup(message) {
      refuse(message);
      if (cfg.backup) showBackup(true);
    }
    function showBackup(on) {
      backingUp = on;
      if (on) submitLabel.textContent = 'Save as a file';
      // SVG elements have no .hidden property; the attribute is what hides them.
      if (postIcon) postIcon.toggleAttribute('hidden', on);
      if (backupIcon) backupIcon.toggleAttribute('hidden', !on);
    }

    /* The row under the posted form: Watch, and for a real link Copy link,
     * and Share where the device has a share sheet. */
    function result(url, title, opts) {
      opts = opts || {};
      if (said) { said.hidden = true; said.textContent = ''; }   // (an earlier post's words)
      lastPostUrl = url || null;
      lastPostTitle = title || '';
      if (resultRow && lastPostUrl) resultRow.hidden = false;
      if (watchBtn && lastPostUrl) watchBtn.hidden = false;
      // Copy link, for a real link only: a local fallback (#skribl=…) opens
      // nowhere but here, so there is nothing to hand anyone.
      if (copyBtn && lastPostUrl && !opts.localOnly && lastPostUrl.charAt(0) !== '#') copyBtn.hidden = false;
      // Share, where the device has a share sheet (v292, SK-AUD-016); a local
      // fallback (#skribl=…) is not a link anyone else can open, so not then.
      if (shareBtn && lastPostUrl && !opts.localOnly && lastPostUrl.charAt(0) !== '#' && navigator.share) shareBtn.hidden = false;
      // The delete key, when the post came back with one (an anonymous post;
      // a signed-in author's account is their key, and the row is not rendered).
      lastKey = (!opts.localOnly && opts.key) || null;
      if (keyRow) keyRow.hidden = !lastKey;
      // A real post: the moment, and the status line, its job done, goes. A
      // save on this device only keeps its warning in the status line, and the
      // form stays, since Try again posts it.
      if (lastPostUrl && !opts.localOnly && lastPostUrl.charAt(0) !== '#') {
        status.hidden = true;
        posted(opts.payload || null);
      }
    }

    /* POSTED!, THE MOMENT (the owner's A from the Post sheet mock). The form
     * folds away and the sheet glides to its new height while the band, the
     * card, what to do with it and where to go next rise in, one after another
     * (styles.css). Blooby jumps once. The card is the post as people will see
     * it: on the drawing's own ground, the drawing drawing itself, in the
     * in-post player, from the payload the editor just sent (`payload`). The
     * Pad's plays once, in about three seconds, and rests on the finished
     * drawing; a Flip plays twice and rests on its first page. Reduce Motion:
     * nothing glides, rises or jumps, and the card is the picture. Decided
     * here, not by a media query: styles.css says why. */
    function posted(payload) {
      if (!done || !sheet) return;
      var title = (lastPostTitle || '').trim() || titleInput.placeholder || (window.SKRIBL_WORDS || {}).untitled || 'Untitled Skribl';
      var caption = (captionInput.value || '').trim();
      cardTitle.textContent = title;
      cardCaption.textContent = caption;
      cardCaption.hidden = !caption;
      // Two lines and a "more" (lib/capmore.js), shut again for each post:
      // the card is not shown yet, so toggle() changes it at once.
      if (cardMore && window.SkriblCapMore) {
        window.SkriblCapMore.attach(cardCaption, cardMore);
        if (cardCaption._open) window.SkriblCapMore.toggle(cardCaption);
      }
      cardMeta.textContent = publicInput && publicInput.checked ? 'In the public gallery' : 'Shared by its link only';
      if (cardMedia) {
        cardMedia.style.background = previewBg || '';
        cardMedia.style.setProperty('--shape', previewRatio.toFixed(4));
      }
      if (cardPic) { if (previewImg.src) cardPic.src = previewImg.src; else cardPic.removeAttribute('src'); }
      var home = window.SKRIBL_HOME || null;
      if (homeBtn) {
        homeBtn.hidden = !(home && home.url);
        if (home && home.url) homeLabel.textContent = 'Back to ' + home.label;
      }
      var had = document.activeElement, rise = !still();
      glide(function () {
        sheet.classList.add('is-posted');
        done.hidden = false;
        if (next) next.hidden = false;
        // Fitted before the parts are set low: their 10px would read as
        // the sheet running over.
        fitCard();
        if (rise) sheet.classList.add('is-rising');
      });
      if (rise) {
        // Laid out low and clear, then let go: each part comes up into place.
        void sheet.offsetHeight;
        requestAnimationFrame(function () { sheet.classList.remove('is-rising'); });
      }
      // The press that posted is gone with the form: focus goes to Watch, as
      // the next thing to do, so a keyboard is not left on nothing.
      if (!had || had === document.body || !had.getClientRects().length || had.closest('.post-body, #postSubmitBtn')) {
        if (watchBtn && !watchBtn.hidden) watchBtn.focus({ preventScroll: true });
      }
      jump();
      // The card starts on the drawing's own ground and the drawing draws
      // itself there, after the glide: the player's work on the page would
      // hold the height's frames. Its picture is the card when there is no
      // drawing to play, under Reduce Motion, or while a slow one starts.
      var plays = !!(payload && cardTpl && !still());
      if (cardMedia) cardMedia.classList.toggle('is-waiting', plays);
      if (plays) {
        cardTimer = setTimeout(function () { playCard(payload); }, 400);
        picTimer = setTimeout(showPic, 1500);
      }
    }
    function showPic() { if (cardMedia) cardMedia.classList.remove('is-waiting'); }

    /* THE DRAWING'S ROOM (styles.css .post-card-media): its own shape, up to
     * about half the screen, and no taller than the sheet has room for once
     * everything else in it is laid out, so Watch and the rest stay on the
     * screen; never under ROOM_MIN, where the sheet scrolls instead. Asked
     * with the caption at its two lines: an open caption scrolls the sheet,
     * it does not take the drawing's room. Again when the window changes. */
    var ROOM_MIN = 160;
    function fitCard() {
      if (!cardMedia || !sheet || !sheet.classList.contains('is-posted')) return;
      if (cardMore && window.SkriblCapMore) window.SkriblCapMore.sync(cardCaption);
      cardMedia.style.setProperty('--room', Math.round(innerHeight / 2) + 'px');
      var open = cardCaption._open && cardCaption._shut ? cardCaption.getBoundingClientRect().height - cardCaption._shut : 0;
      var over = sheet.scrollHeight - sheet.clientHeight - Math.max(0, open);
      if (over > 0) {
        var h = cardMedia.getBoundingClientRect().height;
        cardMedia.style.setProperty('--room', Math.max(ROOM_MIN, Math.floor(h - over)) + 'px');
      }
    }
    addEventListener('resize', function () { if (sheet && !sheet.classList.contains('is-gliding')) fitCard(); });

    function unpost() {
      clearTimeout(jumpTimer);
      clearTimeout(cardTimer);
      clearTimeout(picTimer);
      if (cardPlayer) { cardPlayer.settle(); cardPlayer = null; }
      if (cardBox) cardBox.classList.remove('is-on');
      if (!sheet) return;
      sheet.classList.remove('is-posted', 'is-rising', 'is-gliding');
      sheet.style.height = '';
      sheet.style.alignSelf = '';
      sheet.style.marginTop = '';
      if (done) done.hidden = true;
      if (next) next.hidden = true;
    }

    function still() {
      try { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; } catch (e) { return false; }
    }

    /* THE SHEET HOLDS STILL (the owner's "All yes, go", Dec 9, to the mock's
     * C: "B on a phone, A on a desk"; of this sheet: "every choice changes the
     * height and none of them are smooth"). Even gliding, a change of height
     * moved everything on the sheet with it, the pill being tapped too, as a
     * desk keeps the sheet centred and a phone stands it on the screen's foot.
     * ON A DESK ITS TOP HOLDS STILL: it opens centred, as it always has, then
     * keeps its top where it opened while it is up, so a choice grows or
     * shrinks it at its foot (each part gliding, settle()) and nothing above
     * the change moves. Centred, that is, on the tallest of its five rows
     * (lib/postchoices.js), so whichever is up has the window's room to grow
     * down into. ON A PHONE IT TAKES THE SCREEN'S ROOM (styles.css, THE
     * SHEET HOLDS STILL): one height, as an iPhone's own sheets do. Read again
     * when the window changes; let go as the sheet goes. */
    var DESK = window.matchMedia ? window.matchMedia('(min-width: 641px)') : null;
    function holdTop() {
      letGo();
      if (!sheet || overlay.hidden) return;
      var more = window.SkriblPostChoices ? window.SkriblPostChoices.more() : 0;
      // (Words alone: a phone's sheet is as tall as they ask with a title, whether one is asked now or not, so it holds as still.)
      if (sheet.classList.contains('is-words') && titleField) {
        var off = titleField.hidden, box = fieldsBox && fieldsBox.hidden;
        titleField.hidden = false; if (box) fieldsBox.hidden = false;
        sheet.style.setProperty('--post-tall', sheet.offsetHeight + 'px');
        titleField.hidden = off; if (box) fieldsBox.hidden = true;
      }
      if (!DESK || !DESK.matches) return;
      sheet.style.setProperty('--post-top', Math.max(12, sheet.offsetTop - more / 2) + 'px');   // where it stands centred: a transform is not a place
      sheet.classList.add('is-held');
    }
    function letGo() {
      if (!sheet) return;
      sheet.classList.remove('is-held');
      sheet.style.removeProperty('--post-top');
      sheet.style.removeProperty('--post-tall');
    }
    addEventListener('resize', function () {
      if (sheet && sheet.classList.contains('is-held') && !sheet.classList.contains('is-gliding')) holdTop();
    });

    /* THE GLIDE: from the height the sheet had to the one it has now, in one
     * movement (lib/sheetswipe.js's sheet keeps its own transform). Posted
     * stands centred on a desk, as it always has: a sheet that held its top
     * glides there from where it held, its top and its height together. */
    var glideTimer = 0;
    function glide(change) {
      var from = sheet.getBoundingClientRect().height;
      var top = sheet.classList.contains('is-held') ? sheet.offsetTop : null;
      // Let go before the change, so what is fitted in it (Posted's card,
      // fitCard) fits the room Posted has, not the room under the held top,
      // and stand where it stood until the glide takes it to the centre.
      // Fitted under the held top, Posted came out the form's own height,
      // nothing glided, and the top went to the centre in one frame.
      if (top != null) { sheet.style.alignSelf = 'flex-start'; sheet.style.marginTop = top + 'px'; letGo(); }
      change();
      var centre = null, unpin = function () { sheet.style.alignSelf = ''; sheet.style.marginTop = ''; };
      if (still() || overlay.hidden || !from) { if (top != null) unpin(); return; }
      var to = sheet.getBoundingClientRect().height;
      if (top != null) centre = Math.max(0, (overlay.clientHeight - to) / 2);
      if (Math.abs(to - from) < 1 && (centre == null || Math.abs(centre - top) < 1)) { if (top != null) unpin(); return; }
      sheet.style.height = from + 'px';
      void sheet.offsetHeight;
      sheet.classList.add('is-gliding');
      sheet.style.height = to + 'px';
      if (top != null) sheet.style.marginTop = centre + 'px';
      clearTimeout(glideTimer);
      glideTimer = setTimeout(function () {
        sheet.classList.remove('is-gliding');
        sheet.style.height = '';
        sheet.style.alignSelf = '';
        sheet.style.marginTop = '';
      }, 420);
    }

    /* BLOOBY JUMPS, his hands in the air: the seven poses of one jump
     * (brand/blooby-jump.webp, drawn by harness/tools/blooby.py jump, whose
     * jump_poses() holds these times), then he stays in the last, the cheer
     * badge's. Under Reduce Motion he is simply there, cheering. */
    var JUMP_MS = [200, 80, 100, 240, 80, 130];
    var jumpTimer = 0;
    function pose(k) { if (jumpImg) jumpImg.style.transform = 'translateX(' + (-k * 100 / 7) + '%)'; }
    function jump() {
      clearTimeout(jumpTimer);
      if (still()) { pose(6); return; }
      var k = 0;
      pose(0);
      (function step() {
        jumpTimer = setTimeout(function () { pose(++k); if (k < 6) step(); }, JUMP_MS[k]);
      })();
    }

    /* THE CARD'S PLAYER: the in-post player (inlineplayer.js), which the
     * editors do not load, asked for once a post starts going. holdtiming.js
     * it reads is already on both editors' pages. */
    var playerComing = null;
    function loadPlayer() {
      if (window.SkriblInline) return Promise.resolve();
      if (playerComing) return playerComing;
      function get(el, ready) {
        return new Promise(function (ok, fail) {
          el.onload = function () { if (ready()) ok(); else fail(); };
          el.onerror = fail;
          document.head.appendChild(el);
        });
      }
      var css = document.createElement('link');
      css.rel = 'stylesheet';
      css.href = done.getAttribute('data-player-css');
      var js = document.createElement('script');
      js.src = done.getAttribute('data-player-js');
      playerComing = Promise.all([get(css, function () { return true; }),
                                  get(js, function () { return !!window.SkriblInline; })]);
      playerComing.catch(function () { playerComing = null; });
      return playerComing;
    }

    var cardPlayer = null, cardTimer = 0, picTimer = 0;
    function playCard(payload) {
      loadPlayer().then(function () {
        if (!sheet.classList.contains('is-posted')) return;   // put away meanwhile
        if (!cardBox) {
          cardMedia.appendChild(cardTpl.content.cloneNode(true));
          cardBox = $('postCardPlayer');
        }
        cardBox.classList.add('is-immersive', 'is-bare');
        var p = window.SkriblInline.attach(cardBox, payload, { ambient: true });
        if (!p) { showPic(); return; }
        cardPlayer = p;
        var tries = 0;
        (function start() {
          if (cardPlayer !== p) return;
          var st = p.state();
          if (!st.loaded) { if (++tries < 200) cardTimer = setTimeout(start, 50); else showPic(); return; }
          if (st.kind === 'flip') {
            // Twice round, then its first page: the turn into the second
            // round is watched for on the player's own clock, and that round
            // is its last.
            p.setLoop(true);
            var was = 0;
            (function turn() {
              if (cardPlayer !== p) return;
              var s = p.state();
              if (s.state === 'playing' && s.elapsedMs + 1 < was) { p.setLoop(false); rest(); return; }
              was = s.elapsedMs;
              cardTimer = setTimeout(turn, 30);
            })();
          } else {
            p.setLoop(false);
            p.setRate(Math.max(1, st.totalMs / 3000));
          }
          p.seek(0);
          p.play();
          cardBox.classList.add('is-on');
          clearTimeout(picTimer);
        })();
        function rest() {
          if (cardPlayer !== p) return;
          if (p.state().state === 'playing') { cardTimer = setTimeout(rest, 200); return; }
          p.seek(0);
        }
      }, showPic);
    }

    /* THE SOUND MARKER MIRRORS THE TOOLBAR, IT DOES NOT RE-DECIDE.
     *
     * #musicTabDot is already the app's statement about the music track: hidden
     * when there is none, green when a loop is loaded, amber (.pending) when one
     * is REMEMBERED and its file is gone — the case where the author is about to
     * post silence believing otherwise, and the reason this marker exists at all.
     *
     * Reading that dot rather than inspecting the payload is deliberate. A second
     * opinion computed here could disagree with the toolbar, and then the same
     * mark would say two things on one screen. It is also the cheap answer:
     * serializing the drawing on every sheet open, to learn one boolean, would
     * copy the audio bytes for nothing.
     *
     * What it therefore does NOT claim: that the post-time mono bake succeeded.
     * The bake runs later, inside the editor's payload builder. This says what
     * the editor is holding, which is the question the author can still do
     * something about.
     */
    function syncSoundMark() {
      if (!soundMark) return;
      var dot = $('musicTabDot');
      var has = !!(dot && !dot.hidden);
      soundMark.hidden = !has;
      if (!has) return;
      var pending = dot.classList.contains('pending');
      if (soundDot) soundDot.classList.toggle('pending', pending);
      var msg = pending
        ? 'Your music file is missing — this will post without sound.'
        : 'This ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' has sound.';
      soundMark.setAttribute('title', msg);
      if (soundText) soundText.textContent = msg;
    }

    /* THE TITLE STARTS FROM THE DRAWING'S NAME (the owner's yes, Q3). Only a
     * name a person gave: the date name a blank drawing saves under
     * (lib/nametab.js isAuto) is not one. The box follows the name while what
     * is in it is still what this put there, so a rename, or a New Skribl,
     * carries through. Words typed in the box are the person's and stay; so
     * does a box they emptied, until the drawing's name changes. */
    var filled = null, typedUnder = null, typedIn = false;
    function fillTitle() {
      var N = window.SkriblName;
      if (!N) return;
      var named = N.get(), v = titleInput.value;
      if (typedUnder === named || (v.trim() && v !== filled)) return;
      var t = N.isAuto(named) ? '' : named;
      titleInput.value = filled = titleInput.maxLength > 0 ? t.slice(0, titleInput.maxLength) : t;
    }
    titleInput.addEventListener('input', function () {
      filled = null;
      typedUnder = window.SkriblName ? window.SkriblName.get() : null;
    });

    /* WHAT IS PUT ON THE SHEET IS KEPT WITH THE DRAWING (Dec 21): a reload,
     * or a phone putting the app away, brought the drawing back and took the
     * title and the caption typed for it (and, on the Pad, its wrap). Each
     * editor's own save carries them (words(), typed(), below) and is asked
     * for one as they change (cfg.changed). Words already posted are the
     * post's, and stay in their fields only (`sent`). */
    var sent = { title: '', caption: '' };
    function changed() { if (cfg.changed) cfg.changed(); }
    titleInput.addEventListener('input', changed);
    captionInput.addEventListener('input', changed);

    /* THE CAPTION SHOWS WHAT YOU WROTE, AND ITS CORNER IS YOURS (owner, after
     * v330: "maybe a way to expand box in lower right?"; of the mock's B3, "I
     * like your ideas"). Three lines and a scroll cut a five-line caption's top
     * line in half. The box now fits its words as they are written, easing to
     * each height (never a jump; at once under Reduce Motion), and the grip
     * drawn in its lower-right corner sets the height by hand: down for room,
     * up for less, never under the three lines it starts with. A drag is the
     * person's choice, so the box stops fitting itself until the sheet opens
     * again. A phone's text boxes have no resize corner of their own, so the
     * grip is ours (styles.css .post-grip: touch-action none, a 44px band). */
    var capGrip = $('postCaptionGrip'), capHand = false;
    var capStill = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
    // Every measure is taken with the ease off and the box put back before it
    // comes on again: on while a height was set to read another, the box eased
    // from that height (it dipped to its padding for a frame before growing).
    function capFloor() {
      // The box's own three rows: measured with no height set.
      var h = captionInput.style.height, tr = captionInput.style.transition;
      captionInput.style.transition = 'none';
      captionInput.style.height = '';
      var f = captionInput.offsetHeight;
      captionInput.style.height = h;
      void captionInput.offsetHeight;
      captionInput.style.transition = tr;
      return f;
    }
    function fitCaption(now) {
      if (capHand || !captionInput.offsetParent) return;
      var floor = capFloor(), was = captionInput.offsetHeight;
      captionInput.style.transition = 'none';
      captionInput.style.height = '0px';      // its words' own height, nothing kept from before
      var b = captionInput.offsetHeight - captionInput.clientHeight;
      var want = Math.max(floor, captionInput.scrollHeight + b);
      captionInput.style.height = was + 'px';
      void captionInput.offsetHeight;          // back where it was, nothing easing
      // Opening, and under Reduce Motion: already its size, no glide.
      if (now === true || capStill.matches) {
        captionInput.style.height = want + 'px';
        void captionInput.offsetHeight;
        captionInput.style.transition = '';
        if (want > was) capWriting();
        return;
      }
      captionInput.style.transition = '';
      captionInput.style.height = want + 'px';
      if (want > was) capWriting();
    }
    /* NOTHING YOU WRITE GOES UNDER POST'S BAND (the owner's B, Dec 5): the
     * sheet keeps the caption's foot above the band. Written at its end, the
     * box grows down (its ease) and the sheet moves with it on every frame
     * of the ease, so the line being written stays where you are looking;
     * the box's grip let go under the band, the sheet glides (the fold's
     * 260ms) until the grip is above it again, where a press takes it and
     * not Post. Only while the band is pinned, and only for writing
     * at the end: with the caret higher up, the browser keeps the caret in
     * view itself (above the band too: scroll-padding). */
    var capFollow = 0;
    function capOver() { return captionInput.getBoundingClientRect().bottom - foot.getBoundingClientRect().top; }
    function capWriting() {
      if (!sheet || !pinned() || document.activeElement !== captionInput
          || captionInput.selectionEnd !== captionInput.value.length) return;
      cancelAnimationFrame(capFollow);
      var until = performance.now() + 400;   // the ease (styles.css .post-textarea, 0.18s) and a margin
      (function step() {
        var over = capOver();
        if (over >= 1) sheet.scrollTop += Math.ceil(over);
        if (performance.now() < until) capFollow = requestAnimationFrame(step);
      })();
    }
    function capLetGo() {
      if (!sheet || !pinned()) return;
      var over = Math.ceil(capOver()), from = sheet.scrollTop, t0 = performance.now();
      if (over < 1) return;
      cancelAnimationFrame(capFollow);
      if (capStill.matches) { sheet.scrollTop = from + over; return; }
      (function step(now) {   // the fold's own 260ms, easing out
        var k = Math.max(0, Math.min(1, ((now || t0) - t0) / 260));
        sheet.scrollTop = from + over * (1 - Math.pow(1 - k, 3));
        if (k < 1) capFollow = requestAnimationFrame(step);
      })();
    }
    captionInput.addEventListener('input', fitCaption);
    window.addEventListener('resize', function () { if (!overlay.hidden) fitCaption(true); });
    if (capGrip) capGrip.addEventListener('pointerdown', function (e) {
      if (e.button > 0) return;
      e.preventDefault();
      var id = e.pointerId, y0 = e.clientY, h0 = captionInput.offsetHeight, floor = capFloor();
      var most = Math.max(floor, Math.round((window.visualViewport ? window.visualViewport.height : window.innerHeight) * 0.6));
      try { capGrip.setPointerCapture(id); } catch (err) {}
      captionInput.style.transition = 'none';
      function move(ev) {
        if (ev.pointerId !== id) return;
        capHand = true;
        captionInput.style.height = Math.max(floor, Math.min(most, h0 + ev.clientY - y0)) + 'px';
      }
      function up(ev) {
        if (ev.pointerId !== id) return;
        capGrip.removeEventListener('pointermove', move);
        capGrip.removeEventListener('pointerup', up);
        capGrip.removeEventListener('pointercancel', up);
        captionInput.style.transition = '';
        capLetGo();
      }
      capGrip.addEventListener('pointermove', move);
      capGrip.addEventListener('pointerup', up);
      capGrip.addEventListener('pointercancel', up);
    });
    // A drag is not a tap: the grip sits in the field's label, whose click
    // would put the caret in the box and, on a phone, bring up the keyboard.
    if (capGrip) capGrip.addEventListener('click', function (e) { e.preventDefault(); });

    /* PLAYS, ONCE OR ON A LOOP (the owner's "All yes", Dec 20; the row in
     * _skribl_post.html). The artist's pick, which the editor keeps with the
     * drawing (cfg.plays: get and set, and forever for a Flip whose pages
     * already loop forever: that one loops whatever the pick says, so there
     * the line says so and the switch steps aside). The line under it is the
     * editor's words for the choice, and its height glides as the line under
     * "Viewers start at" does (settle, below). */
    var playsRow = $('postPlays'), playsSeg = $('postPlaysSeg'), playsHint = $('postPlaysHint');
    function syncPlays() {
      if (!playsRow || !cfg.plays) return;
      var forever = !!(cfg.plays.forever && cfg.plays.forever()), on = !!cfg.plays.get();
      playsSeg.hidden = forever;
      playsSeg.querySelectorAll('button').forEach(function (b) {
        b.classList.toggle('on', (b.dataset.plays === 'loop') === on);
      });
      playsHint.textContent = playsHint.getAttribute(forever ? 'data-forever' : on ? 'data-loop' : 'data-once');
    }
    if (playsSeg) playsSeg.addEventListener('click', function (e) {
      var b = e.target.closest('button');
      if (!b || !cfg.plays || b.classList.contains('on')) return;
      settle([playsHint], function () { cfg.plays.set(b.dataset.plays === 'loop'); syncPlays(); });
      changed();
    });

    /* ITS BLOOB, ITS OWN WORDS (FUTURE.md 6az, step 3; the look the owner
     * agreed to, Dec 27). cfg.bloob() is the page's keeper of them
     * (_skribl_bloob_keep.html). Where the posts made here take them, the
     * sheet asks who they are for, "Goes with it" or "Just for me", and its
     * picture has the paper's own two tabs, so they are read over as they
     * will be. Where they do not, one line says that they stay. */
    var staysLine = $('postBloob'), wasLine = $('postBloobWas'), forRow = $('postItsBloob'), forSeg = $('postItsBloobSeg'), forHint = $('postItsBloobHint');
    function keeper() { return cfg.bloob ? cfg.bloob() : null; }
    function forSay(who) {
      forSeg.querySelectorAll('button').forEach(function (b) { b.classList.toggle('on', b.getAttribute('data-who') === who); });
      forHint.textContent = forHint.getAttribute('data-' + (who === 'all' && keeper().front() === 'bloob' ? 'front' : who));
    }
    /* WORDS ALONE ARE ASKED NOTHING OF A DRAWING (FUTURE.md 6az; the owner,
     * Dec 31: "a bloob should post without art behind it"): they are for
     * whoever sees the post, they are read and not described, and there is
     * nothing for them to come from, or to play. Their picture, a title and
     * Post are the whole sheet. */
    var ofDrawing = ['.post-speed', '.post-plays'].map(function (q) { return sheet.querySelector(q); });
    function syncBloob() {
      var B = keeper(), any = !!(B && B.kept()), alone = any && B.alone();
      if (staysLine) staysLine.hidden = !any;
      if (wasLine) wasLine.hidden = !alone || !B.mine();
      sheet.classList.toggle('is-words', alone);
      ofDrawing.forEach(function (r) { if (r) r.hidden = alone; });
      if (forRow) {
        forRow.hidden = !any || alone;
        if (any) forSay(B.who());
        if (any && window.SkriblSegSlider) window.SkriblSegSlider.track(forSeg);
      }
      sidesShow(any && !alone);
      // (Made while the title is typed, so Post sends them at once.)
      if (any && B.goes) setTimeout(function () { B.ready(); }, 600);
    }
    if (forSeg) forSeg.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-who]'), B = keeper();
      if (!b || !B || posting || b.classList.contains('on')) return;
      var was = B.front();
      settle([forHint], function () { B.choose(b.getAttribute('data-who')); forSay(B.who()); });
      if (named && B.front() !== was) named.again(); else if (named) named.said();      // (just for their maker, they are in front of nobody)
    });
    /* WHAT IT SHOWS, FOR SOMEBODY WHO CAN'T SEE IT (skribl/telling.py; the
     * owner's Yes to A of "Describe a drawing", Dec 30): in the same room, a
     * Bloob or none. The line says the first of the words, or what to write
     * there; under it, what is heard where nothing is written, which is worked
     * out off the drawing itself (cfg.shows; lib/describe.js, which comes as
     * the sheet opens). A press opens the one small place they are written in. */
    var tellRow = $('postTell'), tellBtn = $('postTellBtn'), tellHint = $('postTellHint'), hears = '', shown = null;
    function describer() {
      if (window.SkriblDescribe) return window.SkriblDescribe.ready().then(function () { return window.SkriblDescribe; });
      return (window.skriblLoadVendor ? window.skriblLoadVendor('describe') : Promise.reject(new Error('no loader'))).then(describer);
    }
    function syncTell() {
      var B = keeper(), t = tellRow && B && B.told ? B.told() : '';
      if (!tellRow) return;
      tellRow.hidden = !!(B && B.alone());
      tellBtn.textContent = t || tellBtn.getAttribute('data-empty');
      tellBtn.classList.toggle('is-empty', !t);
      // (With a Bloob's own row over it there is no room for a line more: the place itself says it.)
      tellHint.hidden = !!(B && B.kept());
      tellHint.textContent = !t && hears ? 'Left empty, they hear: \u201c' + hears + '\u201d' : tellHint.getAttribute('data-told');
    }
    function tellReady() {
      if (!tellRow || !cfg.shows) return;
      hears = '';
      describer().then(function (D) {
        var by = nameTpl && nameTpl.content.querySelector('[data-say]');
        if (by) hears = D.hears(Object.assign({ name: by.getAttribute('data-say') }, cfg.shows()));
        if (!overlay.hidden) syncTell();
      }).catch(function () { /* the line says what is always so; asked for again by a press */ });
    }
    function tellOpen(D) {
      D.open({ picture: shown && shown.src, ground: shown && shown.bg, ratio: shown && shown.ratio, text: keeper().told(), most: +tellBtn.getAttribute('data-most'), opener: tellBtn,
        wrote: function (words) { keeper().tell(words); }, done: function () { keeper().rests(); syncTell(); } });
    }
    if (tellBtn) tellBtn.addEventListener('click', function () {
      if (posting || !keeper()) return;
      if (window.SkriblDescribe && window.SkriblDescribe.isReady()) { tellOpen(window.SkriblDescribe); return; }
      tellBtn.setAttribute('aria-busy', 'true');
      describer().then(function (D) { if (!overlay.hidden) tellOpen(D); }, function () {
        tellHint.hidden = false;
        tellHint.textContent = 'That didn\u2019t reach us. Check your connection and try again.';
      }).then(function () { tellBtn.removeAttribute('aria-busy'); });
    });
    /* The picture's two sides: the tabs are the paper's own, its colour and its
     * edge, and the words are laid on it when they are asked for. It opens on
     * the drawing. */
    var tabsTpl = $('postTabsTpl'), two = null;
    // (OR ITS MAKER'S OWN NAME, where a host gives it: lib/postname.js, which comes with the first words there are to put it on.)
    var nameTpl = $('postNameTpl'), named = null, naming = null;
    function nameShow(on) {
      if (named) return named.show(on);
      if (!on || naming) return;
      naming = nameTpl.getAttribute('data-files').split(' ').reduce(function (then, src) {
        return then.then(function () { return new Promise(function (ok) { var s = document.createElement('script'); s.src = src; s.onload = s.onerror = ok; document.head.appendChild(s); }); });
      }, Promise.resolve()).then(function () {
        naming = null;
        if (!window.SkriblPostName || !window.SkriblSignedName) return;
        named = SkriblPostName.on({ frame: previewFrame, img: previewImg, name: nameTpl.content.firstElementChild.cloneNode(true), keep: keeper, page: cfg.under, field: $('postComes'),
          over: $('postOver'), turned: function () { settle([$('postRooms')], function () { syncWrap(); forSay(keeper().who()); }); wrapRepaint(); changed(); } });
        if (!overlay.hidden) syncBloob();
      });
    }
    function sidesShow(on) {
      if (nameTpl) return nameShow(on && previewFrame.style.display !== 'none');
      var T = window.SkriblPaperTabs;
      if (on && tabsTpl && !T && !naming) {      // (they come with the first words there are, as a name does)
        naming = document.createElement('script');
        naming.src = tabsTpl.getAttribute('data-files');
        naming.onload = function () { if (!overlay.hidden) syncBloob(); };
        naming.onerror = function () { naming.remove(); naming = null; };
        document.head.appendChild(naming);
      }
      if (!on || !tabsTpl || !T || previewFrame.style.display === 'none') {
        if (two) { sideNow(); two.tabs.hidden = true; }
        return;
      }
      if (!two) {
        previewFrame.parentNode.insertBefore(tabsTpl.content.cloneNode(true), previewFrame);
        two = { tabs: $('postTabs'), box: document.createElement('div'), up: 0, want: 0, going: false, on: null };
        two.box.className = 'post-words';
        two.box.hidden = true;
        previewFrame.appendChild(two.box);
        two.tabs.addEventListener('click', function (e) {
          var b = e.target.closest('.mode-side');
          if (b) sideTo(b.getAttribute('data-side') === 'bloob' ? 1 : 0);
        });
      }
      sideNow();
      two.tabs.hidden = false;
      T.cut(two.tabs);
      previewFrame.style.setProperty('--post-wide', two.tabs.offsetWidth + 24 + 'px');      // (a tall picture is as wide as they are: styles.css)
      var bg = /(\d+)\D+(\d+)\D+(\d+)/.exec(getComputedStyle(previewFrame).backgroundColor) || [0, 246, 242, 234];
      bg = [+bg[1], +bg[2], +bg[3]];
      two.ink = T.ink(bg);
      two.tabs.style.setProperty('--tab-fill', 'rgb(' + bg.join(', ') + ')');
      two.tabs.style.setProperty('--tab-ink', two.ink);
    }
    function sideNow() {
      two.want = 0;
      if (two.up) sideUp(0);
    }
    function sideUp(k) {
      two.up = k;
      window.SkriblPaperTabs.set(two.tabs, k);
      previewImg.style.visibility = k ? 'hidden' : '';
      two.box.hidden = !k;
      if (!k && two.on) { two.on.off(); two.on = null; }
    }
    /* THE WORDS ARE WHAT WILL GO: written as a post keeps them, by what a
     * watcher will have (lib/bloobwatch.js). Their files may not come, on a
     * weak signal: then they are here to read in plain letters, as they would
     * be there. */
    function sideWords() {
      var B = keeper(), W = window.SkriblBloobWatch, d = B && B.kept();
      two.box.hidden = false;
      if (W && d) two.on = W.on(two.box, { text: d.text, as: B.written() }, { ink: two.ink });
      else { two.box.textContent = d ? d.text : ''; two.box.style.color = two.ink; }
    }
    function sideTo(k) {
      two.want = k;
      if (two.going || two.up === k) return;
      two.going = true;
      var tab = two.tabs.querySelector('[data-side="bloob"]'), slow = setTimeout(function () { tab.setAttribute('aria-busy', 'true'); }, 200);
      (k ? keeper().ready() : Promise.resolve()).then(function () {
        clearTimeout(slow);
        tab.removeAttribute('aria-busy');
        if (two.want !== k || overlay.hidden) { two.going = false; if (two.want !== two.up && !overlay.hidden) sideTo(two.want); return; }
        if (k) sideWords();
        previewImg.style.visibility = '';
        window.SkriblPaperTabs.glide({ tabs: two.tabs, frame: previewFrame, sides: [previewImg, two.box], still: still() }, two.up, k, function () {
          two.going = false;
          sideUp(k);
          if (two.want !== k) sideTo(two.want);
        });
      });
    }

    function open() {
      setState('idle');
      if (cfg.onOpen) cfg.onOpen();
      syncSoundMark();
      syncPublicSub();
      syncPlays();
      unfoldGalleryCaption(false);
      // Ask before creating server state, not after — see lib/recoverykey.js.
      if (window.SkriblRecoveryKey) window.SkriblRecoveryKey.warnIfVolatile(sheet);
      // Field values persist across a close within the session, a post's too
      // (v293), so nothing clears them here; the title may follow the
      // drawing's name, never over words typed in the box (fillTitle).
      fillTitle();
      updateCharCount();
      foldCaption();
      syncWrap();
      // The editor's own picture of what is being posted: the Pad flattens its
      // canvas, Flip its poster page. Shaped like the drawing so it shows whole
      // (no crop), on the drawing's own ground so there are never odd bars.
      var preview = shown = cfg.preview ? cfg.preview() : null;
      // (`late`: words alone whose letters are still on their way are in plain ones until they come.)
      if (preview && preview.late) keeper().ready().then(function () { if (!overlay.hidden) wrapRepaint(); });
      previewBg = preview ? preview.bg || null : null;
      previewRatio = (preview && preview.ratio) || 1.6;
      if (jumpImg && !jumpImg.getAttribute('src')) jumpImg.src = jumpImg.getAttribute('data-src');
      if (preview && preview.src) {
        previewImg.src = preview.src;
        if (previewFrame) {
          shaped(preview.ratio);
          previewFrame.style.background = preview.bg || '#0d0f14';
          previewFrame.style.display = '';
        }
      } else if (previewFrame) {
        previewFrame.style.display = 'none';
      }
      clearTimeout(closeTimer);
      overlay.hidden = false;
      sheet.scrollTop = 0;      // (at its head, its picture first: it kept where the last look at it had been scrolled to)
      syncBloob();
      syncTell();
      tellReady();
      keepBar();
      capHand = false; captionInput.style.height = ''; fitCaption(true);   // the caption fits its words again
      footEdge();
      holdTop();
      requestAnimationFrame(function () {
        overlay.classList.add('open');
        applyKeyboardInset();
        footEdge();
        if (window.SkriblModal) window.SkriblModal.open(sheet || overlay, cfg.opener || null);
      });
    }

    /* THE SCROLLBAR HAS A ROOM OF ITS OWN (styles.css): how much room a bar
       takes here, out of the sheet's side room; none where bars float over
       the page. Read as the sheet opens: a page zoom changes a bar's width. */
    function keepBar() {
      var cs = getComputedStyle(sheet), side = parseFloat(cs.paddingLeft) || 0;
      var bar = sheet.offsetWidth - sheet.clientWidth - (parseFloat(cs.borderLeftWidth) || 0) - (parseFloat(cs.borderRightWidth) || 0);
      sheet.style.setProperty('--post-bar', Math.max(0, Math.min(side, bar)) + 'px');
    }

    function close() {
      if (rewrapping && cfg.rewrapClosed) { rewrapping = false; cfg.rewrapClosed(); }
      // WAS a conditional blur() on the two text fields, which exists to dismiss
      // the soft keyboard on a phone. Returning focus to the opener does that
      // too — focus leaves the input either way — and it also puts the user back
      // where they were instead of on <body>.
      if (window.SkriblModal) window.SkriblModal.close(sheet || overlay);
      overlay.classList.remove('open');
      clearTimeout(jumpTimer);
      clearTimeout(cardTimer);
      clearTimeout(picTimer);
      if (cardPlayer) cardPlayer.pause();
      if (sheet) sheet.style.maxHeight = '';
      overlay.style.top = ''; overlay.style.bottom = ''; overlay.style.height = '';
      closeTimer = setTimeout(function () { overlay.hidden = true; letGo(); }, 350);
    }

    // Over a phone's keyboard, not behind it (lib/sheetswipe.js, overKeys).
    function applyKeyboardInset() {
      var S = window.SkriblSheetSwipe;
      if (S && S.overKeys) S.overKeys(overlay, sheet);
    }

    captionInput.addEventListener('input', updateCharCount);
    if (cfg.submit) submitBtn.addEventListener('click', function () {
      if (posting) { if (slow && cfg.cancel) { submitBtn.disabled = true; cfg.cancel(); } return; }
      if (backingUp) { close(); cfg.backup(); return; }
      cfg.submit();
    });
    if (shareBtn) shareBtn.addEventListener('click', async function () {
      if (!lastPostUrl || !navigator.share) return;
      var abs = new URL(lastPostUrl, location.href).href;
      var title = lastPostTitle || 'My ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl');
      try { await navigator.share({ title: title, url: abs }); tell(''); }
      catch (e) { if (!e || e.name !== 'AbortError') tell('Sharing didn’t work. Here’s the link: ' + abs); }
    });
    /* WHAT A BUTTON HERE DID IS SAID HERE (the owner, Dec 25: "When you click copy link … it should say copied
     * somewhere. If you click a button it should tell you its outcome"). It was the editor's own note, which comes up
     * under this sheet: nobody saw it. The one that copied says "Copied" itself, for two seconds, as the site's own rows
     * do; what did not go is a line under the row, with the link in it to copy by hand. */
    var said = $('postSaid'), copiedT = 0, copiedBtn = null;
    function tell(words) {
      if (said && (said.textContent || words)) settle([said], function () { said.textContent = words; said.hidden = !words; });
    }
    function copied(btn) {
      function back() { if (copiedBtn) { copiedBtn.w.textContent = copiedBtn.name; copiedBtn.b.style.minWidth = ''; } copiedBtn = null; }
      clearTimeout(copiedT);
      back();
      var w = btn.querySelector('span') || btn;
      copiedBtn = { b: btn, w: w, name: w.textContent };
      btn.style.minWidth = btn.offsetWidth + 'px';      // (Copy delete key is as wide as its words)
      w.textContent = 'Copied';
      copiedT = setTimeout(back, 2000);
      tell('');
    }
    if (keyBtn) keyBtn.addEventListener('click', function () {
      if (!lastKey) return;
      var R = window.SkriblRecoveryKey;
      var done = R && R.copy ? R.copy(lastKey)
        : navigator.clipboard.writeText(lastKey).then(function () { return true; }, function () { return false; });
      done.then(function (ok) { if (ok) copied(keyBtn); else tell('Couldn’t copy. The Library has it under Copy key.'); });
    });
    // The gallery tick says what ticking it means, and for an anonymous
    // author that the key matters most once a post is public.
    function syncPublicSub() {
      if (publicInput && publicSub) publicSub.textContent = publicInput.checked ? publicSub.dataset.on : publicSub.dataset.off;
    }
    if (publicInput) publicInput.addEventListener('change', syncPublicSub);

    /* ADDED TO A POST, THE CAPTION IS THE GALLERY'S (the owner's pick A, FUTURE
     * 6ah). It opens under "Show in the Skribls gallery" once that is ticked
     * and folds away when it is not, and the sheet grows and shrinks with it
     * in a glide rather than a jump; straight there under Reduce Motion. What
     * was typed stays while it is folded, and travels only with the tick
     * (editor_post.js, flip.js). Only in compose mode with the host's gallery
     * choice: posting for itself, the caption is always there. */
    var galleryCaption = cfg.compose && publicInput ? $('postCaptionField') : null;
    // The stylesheet's --ease: a slow start and a slow end, so the sheet
    // begins to grow gently rather than leaping most of the way at once.
    var EASE = 'cubic-bezier(0.4, 0, 0.2, 1)';
    function unfoldGalleryCaption(glide) {
      var f = galleryCaption;
      if (!f) return;
      var want = publicInput.checked;
      // Where it is now, a glide turned back half way included, so the turn
      // starts from there rather than jumping to either end first.
      var cs = f.hidden ? null : getComputedStyle(f);
      var fromH = cs ? f.getBoundingClientRect().height : 0, fromO = cs ? +cs.opacity : 0;
      if (f.__fold) { f.__fold.cancel(); f.__fold = null; }
      var still = !glide || !f.animate || capStill.matches;
      if (want) {
        f.hidden = false;
        fitCaption(true);
        if (still) return;
        var h = f.offsetHeight;
        if (Math.abs(h - fromH) < 1) return;
        f.style.overflow = 'hidden';
        var a = f.animate([{ height: fromH + 'px', opacity: fromO, marginTop: (fromH ? 0 : -10) + 'px' },
                           { height: h + 'px', opacity: 1, marginTop: '0px' }],
                          { duration: 260, easing: EASE });
        f.__fold = a;
        a.onfinish = a.oncancel = function () { f.style.overflow = ''; if (f.__fold === a) f.__fold = null; };
      } else {
        if (f.hidden) return;
        if (still) { f.hidden = true; return; }
        f.style.overflow = 'hidden';
        var b = f.animate([{ height: fromH + 'px', opacity: fromO, marginTop: '0px' },
                           { height: '0px', opacity: 0, marginTop: '-10px' }],
                          { duration: 200, easing: EASE, fill: 'forwards' });
        f.__fold = b;
        b.oncancel = function () { f.style.overflow = ''; if (f.__fold === b) f.__fold = null; };
        b.onfinish = function () { f.hidden = true; b.cancel(); };
      }
    }
    if (galleryCaption) publicInput.addEventListener('change', function () { unfoldGalleryCaption(true); });

    /* THE CAPTION FOLDS (the owner's B, Dec 5, with Post pinned below it):
     * posting for itself, the caption is "Add a caption" (Add a tune's
     * shape) until it has words. Tapped, the field glides open where the
     * button was, the caret in it (in the tap, so a phone's keyboard comes
     * up), and the sheet brings the whole field into view above the band;
     * straight there under Reduce Motion. Each opening of the sheet folds it
     * again unless the caption has words, which stay as written either way.
     * Added to a post (compose mode) the caption is the gallery's: no fold. */
    function foldCaption() {
      if (!capAdd || !capField) return;
      var open = !!(captionInput.value || '').trim();
      if (capField.__fold) { capField.__fold.cancel(); capField.__fold = null; }
      capAdd.hidden = open;
      capField.hidden = !open;
    }
    function unfoldCaption() {
      var f = capField, still = !f.animate || capStill.matches;
      var fromH = capAdd.getBoundingClientRect().height;
      capAdd.hidden = true;
      f.hidden = false;
      fitCaption(true);
      captionInput.focus({ preventScroll: true });
      function show() { f.scrollIntoView({ block: 'nearest', behavior: still ? 'auto' : 'smooth' }); }
      if (still) { show(); return; }
      var h = f.offsetHeight;
      f.style.overflow = 'hidden';
      var a = f.animate([{ height: fromH + 'px', opacity: 0 }, { height: h + 'px', opacity: 1 }],
                        { duration: 260, easing: EASE });
      f.__fold = a;
      a.onfinish = function () { f.style.overflow = ''; if (f.__fold === a) f.__fold = null; show(); };
      a.oncancel = function () { f.style.overflow = ''; if (f.__fold === a) f.__fold = null; };
    }
    if (capAdd && capField) capAdd.addEventListener('click', unfoldCaption);

    if (copyBtn) copyBtn.addEventListener('click', async function () {
      if (!lastPostUrl) return;
      var abs = new URL(lastPostUrl, location.href).href;
      try { await navigator.clipboard.writeText(abs); copied(copyBtn); }
      catch (e) { tell('Here’s the link to copy: ' + abs); }
    });
    if (watchBtn) watchBtn.addEventListener('click', function () {
      if (!lastPostUrl) return;
      if (lastPostUrl.charAt(0) === '#') {
        // Local fallback: #skribl=<id> — boot the in-page player via the hash.
        // Always in place: there is no server URL to open in a tab.
        location.hash = lastPostUrl;
        location.reload();
      } else if ((window.SKRIBL_PLAYER_TARGET || '_blank') === '_self'
                 || document.documentElement.hasAttribute('data-skribl-app')) {
        // The host routes the player itself; navigate in place as it asked.
        // So does Skribl on the Home Screen (lib/homescreen.js marks it): a
        // new tab there leaves the app for Safari, with no way back to it.
        location.href = lastPostUrl;
      } else {
        // Default. This used to be location.href unconditionally, which inside a
        // host application navigates the HOST'S page away. Configured by
        // create_blueprint(player_target=...), and the posted list's anchors
        // take the same target.
        window.open(lastPostUrl, '_blank', 'noopener');
      }
    });

    if (closeBtn) closeBtn.addEventListener('click', close);
    // Make another: the sheet goes and the editor's New Skribl runs, with its
    // own Undo (lib/newundo.js). The post is safe: it is posted, and in the
    // Library.
    if (anotherBtn) anotherBtn.addEventListener('click', function () {
      close();
      if (cfg.another) cfg.another();
    });
    // Back to the site Skribl lives in, which named its home (SKRIBL_HOME,
    // create_blueprint(home_url=...)). Never a place a query string chose.
    if (homeBtn) homeBtn.addEventListener('click', function () {
      var home = window.SKRIBL_HOME;
      if (home && home.url) location.href = home.url;
    });

    // Recompute the keyboard lift when the viewport changes or a field is focused.
    if (window.visualViewport) {
      window.visualViewport.addEventListener('resize', applyKeyboardInset);
      window.visualViewport.addEventListener('scroll', applyKeyboardInset);
    }
    titleInput.addEventListener('focus', function () { setTimeout(applyKeyboardInset, 100); });
    captionInput.addEventListener('focus', function () { setTimeout(applyKeyboardInset, 100); });

    // Backdrop tap / Escape / handle tap all close — but never mid-send.
    // Judged by the path the press took, not by where its target is by now:
    // a button that rewrites its own words as it is pressed (the card's
    // more and less; lib/labels.js keeps a word in a span) has taken the
    // pressed node out of the page before the press bubbles up to here.
    overlay.addEventListener('click', function (e) {
      if (posting) return;
      var path = e.composedPath();
      for (var i = 0; i < path.length; i++) if (path[i].classList && path[i].classList.contains('menu-sheet')) return;
      close();
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !overlay.hidden && !posting) close();
    });
    /* WRAP, A MOMENT (DECISIONS.md, "Wrap, mocked", answer 1): what shows
       before Play. The editor says what a step is (cfg.wrap):
         kind()   'moment' (the Pad: how many of its lines, 1..steps()),
                  'page' (Flip: which page, 0..steps()-1), or null: no row
         steps(), at(), set(i), say(i): the count, the step it stands on,
                  choose one, and the words under the row
         tile(i, canvas): Flip paints page i's small picture into it
         line(i): the step in a few words, for a host's line under a
                  draw-back ("the drawing at 0:12", "page 3 of 8"; lines())
       and cfg.preview() already answers with the wrap, so the big picture is
       the wrap: changing the step only asks it again, one paint a frame. */
    var wrapRow = $('postWrap'), wrapScrub = $('postWrapScrub'), wrapRange = $('postWrapRange'),
        wrapBack = $('postWrapBack'), wrapOn = $('postWrapOn'), wrapPages = $('postWrapPages'),
        wrapHint = $('postWrapHint'), wrapFrame = 0,
        wrapMode = $('postWrapMode'), wrapPaper = $('postWrapPaper'), wrapSee = $('postWrapSee'),
        wrapSeeN = $('postWrapSeeN'), wrapOff = $('postWrapOff'), wrapBefore = $('postWrapBefore'),
        WP = window.SkriblWrapPaper,
        wrapPlus = $('postWrapPlus'), wrapFresh = $('postWrapFresh'), wrapNewGroup = $('postWrapNewGroup'),
        wrapMineGroup = $('postWrapMineGroup'), wrapMine = $('postWrapMine'), wrapActs = $('postWrapActs'),
        wrapDraw = $('postWrapDraw'), wrapSave = $('postWrapSave'), wrapDel = $('postWrapDel'),
        wrapTune = $('postWrapTune'), tuneAdd = $('postTuneAdd'), tuneCard = $('postTuneCard'),
        tuneName = $('postTuneName'), tuneMeta = $('postTuneMeta'), tuneChange = $('postTuneChange'),
        tuneX = $('postTuneX'),
        fadeRow = $('postWrapFadeRow'), fadeIn = $('postWrapFade'), fadeN = $('postWrapFadeN'),
        DP = window.SkriblDrawPaper;
    /* A SLIDER'S FILL FOLLOWS ITS THUMB (styles.css .slider: the track is
       the accent up to --slider-fill, and all of it where nothing says how
       far): See-through at 0% showed a full track. */
    function fill(r) {
      if (!r) return;
      var lo = +r.min || 0, hi = +r.max || 100;
      r.style.setProperty('--slider-fill', (hi > lo ? (+r.value - lo) / (hi - lo) * 100 : 0) + '%');
    }
    function wrapRepaint() {
      if (wrapFrame) return;
      wrapFrame = requestAnimationFrame(function () {
        wrapFrame = 0;
        var p = cfg.preview ? cfg.preview() : null;
        if (p && p.src) { previewImg.src = p.src; shaped(p.ratio); }
      });
    }
    function shaped(r) {
      previewFrame.style.aspectRatio = (r || 1.6).toFixed(4);
      // ...and its width: the drawing's shape at the height it may have
      // (styles.css, THE PICTURE KEEPS THE DRAWING'S SHAPE).
      previewFrame.style.setProperty('--post-ratio', (r || 1.6).toFixed(4));
    }
    function wrapChoose(i, quiet) {
      var W = cfg.wrap, k = W.kind(), n = W.steps();
      i = Math.max(k === 'page' ? 0 : 1, Math.min(k === 'page' ? n - 1 : n, i | 0));
      W.set(i);
      if (k === 'moment') {
        wrapRange.value = String(i);
        fill(wrapRange);
        wrapBack.disabled = i <= 1;
        wrapOn.disabled = i >= n;
      } else {
        Array.prototype.forEach.call(wrapPages.children, function (b, j) { b.setAttribute('aria-pressed', j === i ? 'true' : 'false'); });
      }
      if (!paperOn()) say(W.say(i));
      if (!quiet) wrapRepaint();   // opening asks for the picture itself, once
    }
    /* WRAPPING PAPER (Wrap, step 2; lib/wrappaper.js): "A moment | Wrapping
       paper". With paper, the moment (or page) stays as chosen under it and
       its controls step aside for the shelf and See-through; the picture
       above is the paper on the drawing. "A moment" takes the paper off. */
    function paperOn() { return !!(WP && wrapPaper && !wrapPaper.hidden); }
    /* ONE LINE, OR ONE PAGE, IS NOTHING TO MOVE THROUGH (the owner's "Where",
       Dec 4: a one-line drawing showed no Wrap row, so no wrapping paper). The
       row is there for its paper; the slider or the strip steps aside, the
       picture standing on the finished drawing (each editor's say() asks
       nothing then). */
    function wrapMany() { return cfg.wrap.steps() > 1; }
    function paperSay() {
      var st = WP.state();
      if (!st.name) return 'Pick a paper.';
      return st.label + '. ' + (st.see ? 'Your drawing shows through at ' + st.see + '%.' : 'Solid: nothing shows until Play.')
        + (st.before === 'draws' ? ' It draws itself in about 4 seconds as it comes into view.' : '')
        + (st.draws === false ? (st.photo ? ' A photo alone has no lines to draw, so it stays still.'
                                          : ' Only a picture of this paper was kept, so it can\u2019t draw itself.') : '')
        + (st.name === 'new' ? ' Save it to wrap other drawings with it.' : '');
    }
    /* THE ROW GLIDES (the owner, Dec 9, of this sheet: "every choice changes
       the height and none of them are smooth"). What a choice on the Wrap row
       shows or takes away (the papers, the slider, the line under it, Draw on
       it and Save) goes from the height it had to the one it has over the
       sheet's own glide, as art's title does (settle(), below); the sheet's
       opening is as it was (settle() changes at once while it is hidden). */
    function wrapParts() {
      return Array.prototype.filter.call(wrapRow.children, function (c) {
        return c !== wrapMode && !c.classList.contains('post-field-label');
      });
    }
    function paperShow() { settle(wrapParts(), paperShowNow); }
    function say(words) { settle([wrapHint], function () { wrapHint.textContent = words; }); }
    function paperShowNow() {
      var st = WP ? WP.state() : { name: null, see: 0 };
      var paper = !!st.name;
      if (wrapMode) Array.prototype.forEach.call(wrapMode.querySelectorAll('button'), function (b) {
        b.classList.toggle('on', (b.dataset.mode === 'paper') === paper);
      });
      wrapPaper.hidden = !paper;
      var k = cfg.wrap && cfg.wrap.kind ? cfg.wrap.kind() : null, many = k && wrapMany();
      wrapScrub.hidden = paper || k !== 'moment' || !many;
      wrapPages.hidden = paper || k !== 'page' || !many;
      shelfShow();
      Array.prototype.forEach.call(wrapPaper.querySelectorAll('.post-wrap-tile[data-paper]'), function (b) {
        b.setAttribute('aria-pressed', b.dataset.paper === st.name ? 'true' : 'false');
      });
      if (wrapActs) {
        wrapActs.hidden = !paper;
        wrapDraw.hidden = !canDraw();
        wrapSave.hidden = st.name !== 'new';
        if (wrapDel) wrapDel.hidden = !mineChosen(st);
      }
      wrapSee.value = String(st.see);
      fill(wrapSee);
      wrapSeeN.textContent = st.see + '%';
      if (wrapOff) Array.prototype.forEach.call(wrapOff.querySelectorAll('button'), function (b) {
        b.classList.toggle('on', b.dataset.off === (st.off || 'peel'));
      });
      // BEFORE PLAY: Draws itself only for a paper with a recording to draw
      // from (lib/wrappaper.js); one kept as a picture alone is still, and
      // the line under the row says why.
      if (wrapBefore) Array.prototype.forEach.call(wrapBefore.querySelectorAll('button'), function (b) {
        b.classList.toggle('on', b.dataset.before === (st.before || 'still'));
        if (b.dataset.before === 'draws') b.disabled = st.draws === false;
      });
      tuneShow(st);
      fadeShow(st);
      if (paper) wrapHint.textContent = paperSay();
      else if (k) wrapHint.textContent = cfg.wrap.say(cfg.wrap.at());
    }
    function paperPick(name) {
      (WP.pick || WP.choose)(name).then(function () { paperShow(); wrapRepaint(); });
      paperShow();
    }
    /* YOURS AND NEW (Wrap, step 2): New is + (Draw on it with nothing under
       the pen but the drawing) and a paper just drawn; Yours, the papers
       kept, newest first; Ready-made. Draw on it draws on the chosen paper
       (lib/drawpaper.js); Save to your papers keeps New with Yours. */
    function canDraw() { return !!(DP && DP.can() && cfg.under); }
    function shelfShow() {
      if (!wrapMine || !WP.list) return;
      var l = WP.list();
      wrapNewGroup.hidden = !canDraw() && !l.fresh;
      wrapPlus.hidden = !canDraw();
      wrapFresh.hidden = !l.fresh;
      if (l.fresh && wrapFresh.firstChild.getAttribute('src') !== l.fresh) wrapFresh.firstChild.src = l.fresh;
      var have = Array.prototype.map.call(wrapMine.children, function (b) { return b.dataset.paper; }).join(',');
      var want = l.mine.map(function (m) { return 'mine:' + m.id; }).join(',');
      if (have !== want) {
        wrapMine.textContent = '';
        l.mine.forEach(function (m, i) {
          var b = document.createElement('button'), im = document.createElement('img');
          b.type = 'button'; b.className = 'post-wrap-tile';
          b.dataset.paper = 'mine:' + m.id;
          b.setAttribute('aria-pressed', 'false');
          b.setAttribute('aria-label', 'Your paper ' + (i + 1));
          im.alt = ''; im.decoding = 'async'; im.src = m.thumb;
          b.appendChild(im);
          wrapMine.appendChild(b);
        });
      }
      wrapMineGroup.hidden = !l.mine.length;
    }
    /* DELETE, FOR ONE OF YOURS (the owner's A, Dec 3: "I like your
       choices"): beside Draw on it, and only while one of Yours is chosen (a
       new paper has Save instead; the ready-made ones are Skribl's). ASKED
       ONCE, ON ITSELF, as a draft's Delete is (lib/savedrafts.js): the first
       tap turns it red and the line above asks, the button keeping its word
       and its place; a tap anywhere else, focus leaving it, or 20 s puts it
       back. The second tap deletes the paper (signed in, from the account;
       signed out, from this browser) and the shelf goes back to Confetti,
       its first. A post made in it keeps its own copy of the paper. */
    function mineChosen(st) { return !!(st.name && st.name.indexOf('mine:') === 0); }
    var delArmed = false, delT = 0;
    function delOutside(e) { if (!wrapDel.contains(e.target)) delDisarm(); }
    function delDisarm() {
      if (!delArmed) return;
      delArmed = false;
      clearTimeout(delT);
      document.removeEventListener('pointerdown', delOutside, true);
      wrapDel.classList.remove('armed');
      wrapDel.setAttribute('aria-label', 'Delete this paper');
      if (paperOn()) say(paperSay());
    }
    function delPaper() {
      var st = WP.state();
      if (!mineChosen(st)) return;
      if (!delArmed) {
        delArmed = true;
        wrapDel.classList.add('armed');
        wrapDel.setAttribute('aria-label', 'Tap again to delete this paper');
        say('Tap Delete again to delete this paper.');   // a live region: said as shown
        delT = setTimeout(delDisarm, 20000);
        document.addEventListener('pointerdown', delOutside, true);
        return;
      }
      delDisarm();
      // Asked first: a disabled button drops the focus it holds.
      var had = document.activeElement === wrapDel;
      wrapDel.disabled = true;
      WP.remove(st.name.slice(5)).then(function (why) {
        wrapDel.disabled = false;
        if (why) {
          say(why);
          if (had) wrapDel.focus();
          return;
        }
        // Confetti is chosen at once (its name; its picture follows), so the
        // shelf is shown once, as it now is, and its words stay said.
        var back = (WP.pick || WP.choose)('confetti');
        paperShow();
        say('Deleted. Anything you posted in it keeps its paper.');
        back.then(function (ok) { if (!ok) paperShow(); wrapRepaint(); changed(); });
        var tile = wrapPaper.querySelector('.post-wrap-tile[data-paper="confetti"]');
        if (had && tile) tile.focus();
      });
    }
    function drawPaper(from) {
      if (!canDraw()) return;
      DP.open({ under: cfg.under(), from: from, done: function (r) {
        WP.fresh(r).then(function () { paperShow(); wrapRepaint(); changed(); });
      } });
    }
    /* GIFT MUSIC (Wrap, step 4; DECISIONS.md, "Wrap, mocked", answer 10):
       under Comes off, "Add a tune" opens the editors' own music drawer
       (lib/drawpaper.js tune: the Pad, in the layer Draw on it rises in);
       chosen, the line is the song, how much of it plays, Change and a
       cross. The tune belongs to the wrap, as See-through does
       (lib/wrappaper.js): a paper picked after it keeps it, and A moment
       takes it off with the paper. */
    function mss(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ':' + ('0' + s % 60).slice(-2); }
    function tuneShow(st) {
      if (!wrapTune) return;
      var t = st.tune, can = !!(DP && DP.canTune && DP.canTune());
      wrapTune.hidden = !st.name || !(t || can);
      tuneAdd.hidden = !!t || !can;
      tuneCard.hidden = !t;
      if (!t) return;
      tuneName.textContent = t.name || 'Your tune';
      // The stretch that plays, of the whole song; a whole song, its length.
      tuneMeta.textContent = t.of - t.seconds >= 0.5 ? mss(t.seconds) + ' of ' + mss(t.of) : mss(t.seconds);
      tuneChange.hidden = !can;
    }
    /* THE TUNE'S FADE (the owner's B, Dec 5; lib/wrappaper.js fade()): under
       the tune, in seconds to a tenth, 0 to 4, said as it is ("1.8s"). */
    function fadeSay(ms) { return (ms / 1000).toFixed(1); }
    function fadeShow(st) {
      if (!fadeRow) return;
      fadeRow.hidden = !st.tune;
      var v = fadeSay(typeof st.fade === 'number' ? st.fade : 1800);
      fadeIn.value = v;
      fill(fadeIn);
      fadeN.textContent = v + 's';
      fadeIn.setAttribute('aria-valuetext', v + ' seconds');
    }
    function tunePick(from) {
      if (!DP || !DP.tune) return;
      DP.tune({ from: from, done: function (t) {
        if (!WP.setTune(t)) return null;
        paperShow();
        changed();
        return tuneChange;   // where the focus lands as the layer goes (Add has gone)
      } });
    }
    function syncWrap() {
      if (!wrapRow) return;
      // (Words in front are what shows before Play: nothing wraps them yet.)
      var W = cfg.wrap, k = W && W.kind && !(keeper() && keeper().front() === 'bloob') ? W.kind() : null;
      wrapRow.hidden = !k;
      if (!k) return;
      var n = W.steps(), at = W.at();
      wrapScrub.hidden = k !== 'moment' || n < 2;
      wrapPages.hidden = k !== 'page' || n < 2;
      if (k === 'moment') {
        wrapRange.max = String(n);
        wrapRange.value = String(at);
      } else {
        // The strip is made again on each opening: pages come and go between.
        wrapPages.textContent = '';
        for (var i = 0; i < n; i++) {
          var b = document.createElement('button'), c = document.createElement('canvas');
          b.type = 'button'; b.className = 'post-wrap-page';
          b.setAttribute('aria-label', 'Page ' + (i + 1));
          b.dataset.page = String(i);
          b.appendChild(c);
          W.tile(i, c);
          wrapPages.appendChild(b);
        }
      }
      wrapChoose(at, true);
      if (wrapMode) { wrapMode.hidden = !WP; paperShow(); }
      if (WP && WP.shelf) WP.shelf().then(function () { paperShow(); });
      if (k === 'page' && wrapPages.children[at]) {
        var chosen = wrapPages.children[at];
        requestAnimationFrame(function () {
          wrapPages.scrollLeft = Math.max(0, chosen.offsetLeft - (wrapPages.clientWidth - chosen.offsetWidth) / 2);
        });
      }
    }
    if (wrapRow) {
      // Kept as it is chosen: heard here, once the row's own handlers have run.
      wrapRow.addEventListener('input', changed);
      wrapRow.addEventListener('click', changed);
      wrapRange.addEventListener('input', function () { wrapChoose(+wrapRange.value); });
      wrapBack.addEventListener('click', function () { wrapChoose(cfg.wrap.at() - 1); });
      wrapOn.addEventListener('click', function () { wrapChoose(cfg.wrap.at() + 1); });
      wrapPages.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('.post-wrap-page') : null;
        if (b) wrapChoose(+b.dataset.page);
      });
      if (wrapMode && WP) {
        wrapMode.addEventListener('click', function (e) {
          var b = e.target.closest ? e.target.closest('button') : null;
          if (!b) return;
          if (b.dataset.mode === 'paper') { if (!WP.state().name) paperPick('confetti'); }
          else { WP.none(); paperShow(); wrapRepaint(); }
        });
        wrapPaper.addEventListener('click', function (e) {
          var b = e.target.closest ? e.target.closest('.post-wrap-tile[data-paper]') : null;
          if (b) paperPick(b.dataset.paper);
        });
        if (wrapPlus) wrapPlus.addEventListener('click', function () { drawPaper(null); });
        if (wrapDraw) wrapDraw.addEventListener('click', function () { drawPaper(WP.drawing()); });
        if (wrapDel && WP.remove) {
          wrapDel.addEventListener('click', delPaper);
          wrapDel.addEventListener('focusout', delDisarm);
        }
        if (wrapSave) wrapSave.addEventListener('click', function () {
          wrapSave.disabled = true;
          WP.save().then(function (why) {
            wrapSave.disabled = false;
            paperShow();
            say(why || paperSay());
            changed();
          });
        });
        wrapSee.addEventListener('input', function () {
          WP.see(wrapSee.value);
          fill(wrapSee);
          wrapSeeN.textContent = WP.state().see + '%';
          say(paperSay());
          wrapRepaint();
        });
        // THE TUNE'S FADE: kept with the tune, played as the paper comes off.
        if (fadeIn && WP.fade) fadeIn.addEventListener('input', function () {
          WP.fade(Math.round(+fadeIn.value * 10) * 100);
          fadeShow(WP.state());
        });
        // HOW IT COMES OFF (Wrap, step 3): kept with the paper, played on Play.
        if (wrapOff && WP.off) wrapOff.addEventListener('click', function (e) {
          var b = e.target.closest ? e.target.closest('button[data-off]') : null;
          if (b) { WP.off(b.dataset.off); paperShow(); }
        });
        // BEFORE PLAY (Wrap, step 3): kept with the paper, played when the
        // link page first shows it.
        if (wrapBefore && WP.before) wrapBefore.addEventListener('click', function (e) {
          var b = e.target.closest ? e.target.closest('button[data-before]') : null;
          if (b && !b.disabled) { WP.before(b.dataset.before); paperShow(); }
        });
        // GIFT MUSIC (Wrap, step 4): Add a tune and Change open the music
        // drawer; the cross takes the tune off, the focus going to Add.
        if (tuneAdd && WP.setTune) {
          tuneAdd.addEventListener('click', function () { tunePick(null); });
          tuneChange.addEventListener('click', function () { tunePick(WP.tune()); });
          tuneX.addEventListener('click', function () {
            WP.setTune(null);
            paperShow();
            if (!tuneAdd.hidden) tuneAdd.focus();
          });
          // A posted wrap's tune comes after its paper (Wrap it again).
          if (WP.onTune) WP.onTune(function () { paperShow(); });
        }
      }
    }

    /* WRAP IT AGAIN, THE SHEET WRAP-ONLY (lib/rewrap.js; DECISIONS.md, "Wrap,
       mocked", answer 11): the picture, the Wrap row and "Save the wrap"; the
       title, caption, speed and gallery tick are not part of it (styles.css,
       .is-rewrap). Its own head says what it is for and that only the wrap
       changes; closing it is the editor's to answer (cfg.rewrapClosed): the
       way back. */
    var rewrapping = false;
    function rewrap(title) {
      rewrapping = true;
      if (sheet) sheet.classList.add('is-rewrap');
      // The head's words have a span of their own (_skribl_post.html, for
      // Post as art's pill); the sound mark beside them stays as it is.
      var headWords = sheet ? sheet.querySelector('.export-head .post-head-words') : null;
      if (headWords) headWords.textContent = 'Wrap it again';
      var sub = $('postSub');
      if (sub) sub.textContent = (title ? title + ' \u00b7 ' : '') + 'Only the wrap changes.';
      submitLabel.setAttribute('data-idle', 'Save the wrap');
      submitLabel.textContent = 'Save the wrap';
      open();
      // Not a post: no paper plane. An SVG is hidden by its attribute (showBackup).
      if (postIcon) postIcon.setAttribute('hidden', '');
    }
    /* EDIT, ON SKRIBL'S OWN PAGES (lib/reedit.js; the Edit post mock's fifth
       answer, the owner's "all yes, build it", Dec 9): the sheet is a change,
       not a post. Its head says what Save does and its line that the link
       stays the same; the title and the caption are as they were; no gallery
       tick (who may see it is the drawing's own); Save changes with a check
       where the plane flew, Saving… while it goes; and the header's button
       says Save, with the check. Pad and Flip: this sheet is both editors'. */
    var editing = false;
    function edit(o) {
      editing = true;
      o = o || {};
      if (sheet) sheet.classList.add('is-edit');
      if (headEl) headEl.textContent = 'Save your changes';
      var sub = $('postSub');
      if (sub) sub.textContent = 'Its link stays the same.';
      if (typeof o.title === 'string') titleInput.value = o.title;
      if (typeof o.caption === 'string' && captionInput) captionInput.value = o.caption;
      var tick = $('postPublicInput'), tickRow = tick && tick.closest ? tick.closest('.post-check') : null;
      if (tickRow) tickRow.hidden = true;
      submitLabel.setAttribute('data-idle', 'Save changes');
      if (!posting) submitLabel.textContent = 'Save changes';
      if (postIcon) postIcon.innerHTML = CHECK;
      var pb = document.getElementById('postBtn'), pl = pb && pb.querySelector('.btn-label'), pi = pb && pb.querySelector('svg');
      if (pl) pl.textContent = 'Save';
      if (pb) pb.title = 'Save your changes';
      if (pi) pi.outerHTML = '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6"'
        + ' stroke-linecap="round" stroke-linejoin="round">' + CHECK + '</svg>';
    }
    function rewrapSaving(on, why) {
      submitBtn.disabled = !!on;
      submitLabel.textContent = on ? 'Saving the wrap\u2026' : 'Save the wrap';
      if (why) refuse(why);
      else { status.hidden = true; status.classList.remove('error', 'is-stopped'); }
    }

    /* POST AS ART, WHERE A HOST OFFERS IT (editor_compose.js,
       skribl:compose:art; the Skribl site's art posts: round six's A, its
       owner's "all yes", Dec 8). A pill in the head's place
       (_skribl_post.html #postAs): the drawing posted on its own, as art, or
       added to the post being written, each in the host's words, with the
       host's line for each under it. Art asks the title first, at the top of
       the fields (the host's word for none in it, "Untitled"), and its button
       says the host's word with art's palette; Add to a post is the sheet as
       it was. The editor still publishes nothing: art goes back to the host
       with its title (skribl:compose:done, as "art"), and the host posts it
       and says how that went. Offered again, it starts where the host says;
       between offers it keeps the person's choice. */
    var asPill = $('postAs');
    var asArt = false, artOffer = null;
    var subLine = $('postSub');
    var titleField = titleInput && titleInput.closest ? titleInput.closest('.post-field') : null;
    var fieldsBox = sheet ? sheet.querySelector('.post-fields') : null;
    var asWas = null;   // the sheet before the first offer: its line, title hint, fields, idle word
    // Art's palette, Skribl's own copy of the Skribl site's mark (Skribl stands on its own).
    var PALETTE = '<path d="M12 3.2a8.8 8.8 0 1 0 0 17.6c1.5 0 2.1-.9 2.1-1.9 0-1.2-1.1-1.6-1.1-2.7 0-1 .8-1.6 1.9-1.6h2.4'
      + 'a3.9 3.9 0 0 0 3.9-3.9C21.2 6.6 17.2 3.2 12 3.2z"/><circle cx="7.6" cy="11.1" r="1.2"/>'
      + '<circle cx="9.9" cy="7.4" r="1.2"/><circle cx="14.2" cy="7.2" r="1.2"/>';
    var PLANE = postIcon ? postIcon.innerHTML : '';
    // SAVED WHERE IT IS (offerArt's `only`): a check where the plane flew.
    var CHECK = '<path d="M5 12.5l4.5 4.5L19 7.5"/>';
    var headEl = sheet ? sheet.querySelector('.export-head .post-head-words') : null, headWas = null;
    /* THE CHOICE GLIDES (the owner, Dec 8, switching between Post as art and
       Add to a post: the pill "has problems gliding"). Art's title came and
       went in one frame, the sheet 70px taller or shorter at once, and the
       pill with it: 70px on a phone, 35 on a desk, where the card stays
       centred. Now each part the choice changes the height of (the title,
       shown or folded away; the line under the pill, if its words take
       another line) goes from the height it had to the one it has over the
       sheet's own glide (#postSheet.is-gliding's 0.38s), so what is under it
       moves frame by frame; since Dec 9 the sheet holds still while it does
       (THE SHEET HOLDS STILL, above: the pill never moves). A part that
       comes or goes fades as it does and brings its gap, or takes it; turned
       back halfway, it turns from where it is. Under Reduce Motion, at once. */
    function tall(el) {
      // As laid out: a sheet still rising (desk's scale 0.97) is scaled back out.
      if (!el.getClientRects().length) return 0;
      var k = sheet.offsetWidth ? sheet.getBoundingClientRect().width / sheet.offsetWidth : 1;
      return el.getBoundingClientRect().height / (k || 1);
    }
    function settle(parts, change) {
      parts = parts.filter(Boolean);
      // A SHEET THAT HOLDS ITS TOP (a desk; holdTop) GLIDES ITS OWN HEIGHT, so
      // its foot keeps the sheet's own pace where the window stops it: the
      // papers grow 421px, and the foot, with 27px of window left, went all
      // of its way in the first frame. Turned back halfway, from where it is.
      var held = sheet.classList.contains('is-held');
      var s0 = held ? tall(sheet) : 0;
      if (sheet._settle) { var sa0 = sheet._settle; sheet._settle = null; sa0.cancel(); }
      var was = parts.map(function (el) {
        var a = el._settle, w = { h: tall(el), o: el.getClientRects().length ? +getComputedStyle(el).opacity : 0 };
        w.comes = !w.h || !!(a && a._fold);
        if (a) { el._settle = null; a.cancel(); }
        return w;
      });
      change();
      if (still() || overlay.hidden || !sheet.getClientRects().length) return;
      var s1 = held ? tall(sheet) : 0;   // where it ends: every part at its new height, before they start from the old
      parts.forEach(function (el, i) {
        var going = el.hidden, h0 = was[i].h, fold = was[i].comes || going;
        if (going) { if (!h0) return; el.hidden = false; }
        var full = tall(el), h1 = going ? 0 : full;
        if (!full || (Math.abs(h1 - h0) < 0.5 && !fold)) { el.hidden = going; return; }
        var k0 = { height: h0 + 'px' }, k1 = { height: h1 + 'px' };
        if (fold) {
          // Its gap goes with it: a margin the gap's own size, taken back as it grows.
          var p = el.parentElement, cs = p ? getComputedStyle(p) : null;
          var gap = cs && /flex|grid/.test(cs.display) ? parseFloat(cs.rowGap) || 0 : 0;
          var next = el.nextElementSibling, prev = el.previousElementSibling;
          while (next && !next.getClientRects().length) next = next.nextElementSibling;
          while (prev && !prev.getClientRects().length) prev = prev.previousElementSibling;
          var side = next ? 'marginBottom' : 'marginTop';
          if (!next && !prev) gap = 0;
          // ...and so do its own margins and padding (the speeds stand 6px
          // under their pill, inside 4px): folded away it keeps none of them.
          // ITS LINES STAY (a 1px line is never drawn thinner than a pixel, so
          // the speeds folded to their two lines, 2px, and those went at
          // once): they fade with it, and the margin takes back their room as
          // it folds, so it comes to nothing at its end, not to 2px.
          var own = getComputedStyle(el), px = function (k) { return parseFloat(own[k]) || 0; };
          var mt = px('marginTop'), mb = px('marginBottom'), lines = px('borderTopWidth') + px('borderBottomWidth');
          var pads = ['paddingTop', 'paddingBottom'].map(function (k) { return [k, px(k)]; });
          // Folded against the larger of where it stands and its new size: a
          // part going away is tidied inside first (the papers lose the tune's
          // row), so it measured 286px while it stood at 361, and its margins
          // set out from past whole, 2.1px in one frame.
          var ref = Math.max(full, h0);
          [[k0, h0], [k1, h1]].forEach(function (kh) {
            var f = kh[1] / ref;
            kh[0].marginTop = mt * f + 'px';
            kh[0].marginBottom = mb * f + 'px';
            kh[0][side] = (side === 'marginTop' ? mt : mb) * f - (gap + lines) * (1 - f) + 'px';
            pads.forEach(function (e) { kh[0][e[0]] = e[1] * f + 'px'; });
          });
          k0.opacity = was[i].o;
          k1.opacity = going ? 0 : 1;
        }
        el.style.overflow = 'hidden';
        el.style.boxSizing = 'border-box';
        var a = el.animate([k0, k1], { duration: 380, easing: 'cubic-bezier(0.2, 0.7, 0.2, 1)', fill: 'forwards' });
        a._fold = fold;
        el._settle = a;
        a.onfinish = function () {
          if (el._settle !== a) return;
          el._settle = null;
          el.hidden = going;
          a.cancel();
        };
        a.oncancel = function () { if (!el._settle) { el.style.overflow = ''; el.style.boxSizing = ''; } };
      });
      // While it glides, its body takes up what its parts leave (Post stays
      // on its foot) and nothing scrolls (styles.css, .is-settling).
      if (!held || Math.abs(s1 - s0) < 0.5) return;
      sheet.classList.add('is-settling');
      var sa = sheet.animate([{ height: s0 + 'px' }, { height: s1 + 'px' }],
                             { duration: 380, easing: 'cubic-bezier(0.2, 0.7, 0.2, 1)', fill: 'forwards' });
      sheet._settle = sa;
      sa.onfinish = function () { if (sheet._settle !== sa) return; sheet._settle = null; sa.cancel(); };
      sa.oncancel = function () { if (!sheet._settle) sheet.classList.remove('is-settling'); };
    }
    function asChoose(art) {
      asArt = !!(art && artOffer);
      Array.prototype.forEach.call(asPill.querySelectorAll('button'), function (b) {
        b.classList.toggle('on', (b.getAttribute('data-as') === 'art') === asArt);
      });
      // The fields' box when it comes or goes, the title inside it with it; else the title.
      var boxTo = asArt ? false : asWas.fields;
      settle([subLine, fieldsBox && fieldsBox.hidden !== boxTo ? fieldsBox : titleField], function () {
        if (subLine) subLine.textContent = asArt ? artOffer.line : (artOffer && artOffer.postLine) || asWas.line;
        if (titleField) titleField.hidden = !asArt;
        if (fieldsBox) fieldsBox.hidden = boxTo;
      });
      titleInput.placeholder = asArt ? artOffer.untitled : asWas.hint;
      var word = asArt ? artOffer.button : asWas.idle;
      submitLabel.setAttribute('data-idle', word);
      if (!posting) submitLabel.textContent = word;
      if (postIcon) postIcon.innerHTML = asArt ? (artOffer.only ? CHECK : PALETTE) : PLANE;
    }
    function offerArt(o) {
      if (!asPill) return false;
      if (!o || (o.start !== 'art' && o.start !== 'post')) {
        // Withdrawn: the sheet as it was.
        if (artOffer) asChoose(false);
        artOffer = null;
        asPill.hidden = true;
        sheet.classList.remove('has-as');
        if (headEl && headWas !== null) { headEl.textContent = headWas; headWas = null; }
        return false;
      }
      if (!asWas) {
        asWas = { line: subLine ? subLine.textContent : '', hint: titleInput.placeholder,
                  fields: fieldsBox ? fieldsBox.hidden : false,
                  idle: submitLabel.getAttribute('data-idle') || IDLE_LABEL };
        // The title is asked first, at the top of the fields.
        if (fieldsBox && titleField && fieldsBox.firstElementChild !== titleField) fieldsBox.insertBefore(titleField, fieldsBox.firstElementChild);
      }
      var fresh = !artOffer;
      // postLine: the line under Add to a post where it says something of its
      // own (a host's own pages hand the drawing to its composer); else the
      // sheet's line as it was.
      artOffer = { button: o.button || 'Post as art', line: o.line || '', busy: o.busy || 'Posting…',
                   untitled: o.untitled || 'Untitled', postLine: o.post_line || '', only: o.only === true };
      /* SAVED WHERE IT IS (a host's Edit post on art it posted): no choice to
         make, so no pill; the host's head says what Save does, its line says
         what stays, and the title is the one it was posted with. */
      if (artOffer.only) {
        asPill.hidden = true;
        sheet.classList.remove('has-as');
        if (headEl) {
          if (headWas === null) headWas = headEl.textContent;
          headEl.textContent = o.head || headWas;
        }
        // ...unless one was typed here and kept (typed, below).
        if (fresh && typeof o.title === 'string' && !typedIn) titleInput.value = o.title;
        if (fresh || !posting) asChoose(true);
        return true;
      }
      if (headEl && headWas !== null) { headEl.textContent = headWas; headWas = null; }
      var bs = asPill.querySelectorAll('button');
      if (o.art) { bs[0].textContent = o.art; bs[0].setAttribute('data-bold', o.art); }
      if (o.post) { bs[1].textContent = o.post; bs[1].setAttribute('data-bold', o.post); }
      asPill.hidden = false;
      sheet.classList.add('has-as');
      if (fresh || !posting) asChoose(o.start === 'art');
      if (window.SkriblSegSlider) window.SkriblSegSlider.track(asPill);
      return true;
    }
    if (asPill) asPill.addEventListener('click', function (e) {
      var b = e.target.closest ? e.target.closest('button[data-as]') : null;
      if (!b || posting || !artOffer) return;
      asChoose(b.getAttribute('data-as') === 'art');
    });

    // Tap the grabber or swipe the sheet down (lib/sheetswipe.js), not mid-send.
    if (sheet && window.SkriblSheetSwipe) {
      window.SkriblSheetSwipe.attach(sheet, { handle: sheet.querySelector('.menu-handle'),
        close: close, canClose: function () { return !posting; } });
    }

    /* DRAWING BACK, NO SHEET (the owner's 2A, Dec 11: "Draw back, Done,
     * Post", three taps). Inside a host's composer that asks for it (its
     * underlay's `lines`: editor_compose.js straight), an editor drawing back
     * on somebody's drawing (lib/drawback.js) hands it straight back to the
     * post when Add is pressed (and the Pad's Done: editor_compose.js), as
     * the Draw on it layer's paper goes back in one tap. The host shows
     * where viewers start and what shows before Play as lines under it, each
     * a Change that opens this sheet on the drawing (the host's `sheet`,
     * which opens it rather than pressing Add). Posts somebody makes keep the
     * sheet: Post as art, the gallery's tick and the rest are asked there;
     * and so does a host that asks nothing (a letter written back). */
    function straight() {
      return !!(cfg.compose && cfg.submit && window.SkriblCompose && window.SkriblCompose.straight
                && window.SkriblCompose.straight() && !window.SKRIBL_PAPER && !window.SKRIBL_TUNE && !artOffer);
    }
    /* What the editor's Add does: hands it back, or opens the sheet. */
    function press() {
      if (straight()) { cfg.submit(); return; }
      open();
    }
    /* WHAT IT SHOWS, IN LINES (2A): where a viewer starts, as the speed
     * row's pill says it (the editor's own `start`; null where it has no
     * speed row: Flip), and what shows before Play in a few words (the
     * editor's wrap `line`, or a wrapping paper; null with no Wrap row). Sent
     * with the drawing as it goes back (editor_compose.js deliver), for the
     * host's lines. AND ITS WRAPPING PAPER, A LINE OF ITS OWN (the owner's
     * C, Dec 12: "When I draw a comment ... wrapping paper default is not
     * there?", then "C for the wrapper"): `paper` is '' with none on, so a
     * host can say "Wrapping paper: none", the paper's own name with one
     * ("Kraft with string"; the one you drew, one of yours, a photo), and
     * null with no Wrap row. */
    function paperSaid(st) {
      if (!st || !st.name) return '';
      if (st.photo) return 'a photo';
      if (st.name === 'new') return 'the one you drew';
      if (st.name === 'yours' || st.name.indexOf('mine:') === 0) return 'one of yours';
      return st.label || 'a paper';
    }
    function lines() {
      var W = cfg.wrap, k = wrapRow && W && W.kind ? W.kind() : null;
      var st = WP && WP.state ? WP.state() : null;
      return {
        start: cfg.start ? cfg.start() || null : null,
        before: !k ? null : st && st.name ? 'wrapping paper' : W.line ? W.line(W.at()) || null : null,
        paper: !k || !WP ? null : paperSaid(st)
      };
    }
    /* ...AND OPENED ON THE PAPERS: a host's "Wrapping paper" line asks for
     * the sheet with the Wrap row on Wrapping paper and its shelf showing,
     * as a tap on it would (its button lit first: lib/postchoices.js at(), from
     * editor_compose.js, so the shelf is in view as it rises). Already on a paper, it stays on that paper. */
    function onPaper() {
      var b = wrapMode && wrapMode.querySelector('[data-mode="paper"]');
      if (b && !b.classList.contains('on') && !b.disabled && !(wrapRow && wrapRow.hidden)) b.click();
    }

    // ...or at who its words are for (a host's line for them, "Its words go with it · Change"): that row in sight, the keys on what is chosen.
    function onWords() {
      requestAnimationFrame(function () { requestAnimationFrame(function () {      // (after the sheet's own first focus)
        if (overlay.hidden || !forRow || forRow.hidden) return;
        forRow.scrollIntoView({ block: 'nearest' });
        var b = forSeg.querySelector('button.on');
        if (b) b.focus({ preventScroll: true });
      }); });
    }

    var handle = {
      open: open,
      press: press,
      straight: straight,
      lines: lines,
      onPaper: onPaper,
      onWords: onWords,
      close: close,
      setState: setState,
      refuse: refuse,
      offerBackup: offerBackup,
      result: result,
      // POST AS ART (above): the host's offer, and what is chosen: the title
      // when art is ({title}), null when the drawing goes to the post.
      offerArt: offerArt,
      art: function () { return asArt ? { title: (titleInput.value || '').trim() } : null; },
      isOpen: function () { return !overlay.hidden; },
      // What was typed here and not posted, for the editor's own save, and the
      // same laid back in (WHAT IS PUT ON THE SHEET, above). A title the
      // drawing's name put there is the name's, and the save has that.
      words: function () {
        var t = filled === null ? titleInput.value : '', c = captionInput.value, o = {};
        if (t.trim() && t !== sent.title) o.title = t;
        if (c.trim() && c !== sent.caption) o.caption = c;
        return o.title || o.caption ? o : null;
      },
      typed: function (o) {
        if (!o || typeof o !== 'object') return;
        if (typeof o.title === 'string') {
          titleInput.value = o.title;
          filled = null;
          typedIn = true;
          typedUnder = window.SkriblName ? window.SkriblName.get() : null;
        }
        if (typeof o.caption === 'string') { captionInput.value = o.caption; updateCharCount(); }
      },
      // NEW TAKES THEM, as it takes the words in Text's box (the owner's
      // iPhone, Nov 22: "If I start new, any text I typed stays in the box and
      // says this is a fresh one"), and its Undo brings them back (typed).
      forget: function () {
        var o = {};
        if (filled === null && titleInput.value) o.title = titleInput.value;
        if (captionInput.value) o.caption = captionInput.value;
        titleInput.value = captionInput.value = '';
        filled = typedUnder = null;
        typedIn = false;
        updateCharCount();
        return o.title || o.caption ? o : null;
      },
      rewrap: rewrap,
      rewrapSaving: rewrapSaving,
      edit: edit,
      rewrapDone: function () { rewrapping = false; },
      isPosting: function () { return posting; },
      // The words as they stand in front of their drawing, a canvas w px wide, or null (lib/postname.js).
      front: function (w) { return named ? named.front(w) : null; },
      laid: function () { return named ? named.laid() : naming && naming.then ? naming.then(function () { return named && named.laid(); }) : Promise.resolve(); },
      // The editor's picture asked for again, a frame later: the Pad's,
      // once the drawing's base it lays a moment on has decoded (its
      // baseDecoded, editor_post.js).
      repaint: wrapRepaint,
      // A change of the editor's own to the sheet's height (the Pad's speeds
      // and the line under them) glides as the sheet's own do (settle()).
      settle: settle,
      // The editor reads the words from the fields it posts, and touches the
      // status line for outcomes only it knows about (the Pad's device-only save).
      el: { overlay: overlay, sheet: sheet, titleInput: titleInput, captionInput: captionInput,
            publicInput: publicInput, submitBtn: submitBtn, submitLabel: submitLabel,
            status: status, statusLabel: statusLabel }
    };
    // The page's one sheet, for what speaks to it from outside an editor's
    // own post code (editor_compose.js: a host's offer of art, its answer).
    api.current = handle;
    return handle;
  }

  /* WHEN A POST FAILS, ONE SET OF WORDS FOR BOTH EDITORS (owner's pick;
     SK-AUD-010). Always the same first line, so nobody wonders whether their
     drawing is gone; then what happened; then what to do. Each editor says
     only WHAT happened -- the recoveries that differ (the Pad keeps a copy on
     the device when the server cannot be reached) differ in that last clause,
     not in the first line.
       failure('server')            5xx: the server had a problem
       failure('refused', reason)   4xx: the server's own reason, when it gave one
       failure('odd')               a 2xx that is not a post (a Wi-Fi sign-in page)
       failure('offline', kept)     no answer; kept: a copy was saved on this device
       failure('cancelled')         the person cancelled a slow post
       failure('pages', why)        Flip: more pages than a post holds, and how
                                    many to delete (found before sending)
       failure('song')              a whole song this browser cannot make small
                                    enough, and too big as it is
                                    (lib/postedaudio.js), found before sending
       failure('long', hint)        longer than a post can hold, found before
                                    anything was sent (the owner's pick A for
                                    the Pad plan, step 2); hint: what else the
                                    editor knows would help (Flip's generated
                                    pages), after the backup
     `noun` is what the editor makes: a drawing, unless it says otherwise.
     Flip's say animation (the owner's yes on the plain words: "Your
     animation is still here, saved on this device"). */
  /* A POST THE PERSON STOPPED: the words failure() gave last were "Not
     posted", which the card about to show (setState('error'), above) says
     with the plain mark, not his oops. Both editors ask for the words first. */
  var stopped = false;
  function failure(what, extra, noun) {
    stopped = what === 'cancelled';
    var it = 'Your ' + (noun || 'drawing') + ' is still here', first = 'Couldn\u2019t post. ' + it;
    if (what === 'cancelled') return 'Not posted. ' + it + '; Try again sends it.';
    if (what === 'offline') return first + (extra ? ', saved on this device' : '') + '. Try again when you\u2019re back online.';
    if (what === 'server') return first + (extra ? ', saved on this device' : '') + '. The server had a problem; try again in a moment.';
    if (what === 'odd') return first + '. The connection gave a strange answer (a Wi-Fi sign-in page?); try again.';
    if (what === 'pages') return first + '. ' + extra;
    if (what === 'song') return first + '. This browser can\u2019t make a song this long small enough to send. A shorter piece of it will go, or the song as an MP3 or M4A.';
    if (what === 'long') return first + '. It\u2019s longer than a post can hold, so save it as a file to keep a copy.' + (extra ? ' ' + extra : '');
    return first + '. ' + (extra || 'The server turned it down.');
  }

  var api = { attach: attach, failure: failure };
  if (typeof window !== 'undefined') window.SkriblPostSheet = api;
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
})();
