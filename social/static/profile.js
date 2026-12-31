/* A person's profile (social/templates/social/profile.html), and Edit
 * profile (edit.html): phase 1, piece 3.
 *
 * DRAW YOUR FACE. The real Pad, over your profile, in its face mode
 * (?compose=1&face=1: it starts square and says it is your face), through
 * Skribl's own host-side lifecycle, lib/composehost.js (docs/INTEGRATION.md,
 * "Drawing one from your own composer"): the frame's address is set on the
 * first open and never in the page, a drawing reopened is the one it handed
 * back, and messages are checked by origin both ways. The Pad posts nothing:
 * "Use this face" hands the drawing back, and this sends it to the site
 * (/you/face, the site's token in X-Social-CSRF), which keeps it as your
 * face, and the page comes back with it drawing itself. A face that does not
 * save says why, kindly, and the drawing is still there to try again.
 *
 * KIND, NEVER JUMPY. The Pad glides up over the page and back down (a desk's
 * card rises a little as it fades in); under Reduce Motion it fades where it
 * sits (social.css). Nothing here sets a position on a timer: the stylesheet
 * moves it, and this says open or closed and hides it once it has gone.
 * While it is up, the page behind is inert and still, and closing gives
 * focus back to the button that opened it. The Pad brings its own ×.
 *
 * SHARE: the device's own share sheet where there is one, else the link
 * copied, and said; where the clipboard is refused, the link is said to copy
 * by hand. EDIT PROFILE: how much of a bio is left, as it is typed.
 *
 * YOUR FACE (after v330, the owner's "all yes" on mock A, Nov 11). Change my
 * face (Add your face before there is one, and the empty circle) raises one
 * sheet, Make's own (social.js, window.SocialSheet), with three doors: Draw a
 * new one, which puts the sheet away and opens the Pad above; Trace a photo;
 * and Use one you made, which leads on inside it, a step at a time:
 *
 *   TRACE A PHOTO (the owner's "all yes, build A", Nov 11): the device's own
 *   photo picker, then the Pad above with the photo faint under its canvas,
 *   a guide to trace (Skribl's composehost guide() and editor_face.js). Only
 *   the lines are kept: the Pad leaves the photo out of the face and its
 *   card, and the site drops one sent anyway (profiles.py).
 *
 *   PICK: your skribls from Skribl's own listing, yours alone (GET the
 *   listing with your user id: the link-only ones too), newest first, paged
 *   by its cursor; Pad drawings only (a face is one, and plays once), never
 *   the face you have; each tile the drawing cropped from its own card, as a
 *   Gallery tile is. Or Open a file..., a .skribl file you saved, read here.
 *
 *   PLACE: the drawing (fetched as any player fetches it, or the file's) in
 *   the in-post player's engine, under the circle. Drag it (a finger, the
 *   pointer, or the arrow keys); size it with the slider or a pinch. It
 *   starts on the drawing's middle square, the face a drawing has today.
 *
 *   USE THIS FACE: Skribl's lib/faceframe.js makes it a face of its own, a
 *   square drawing with the placed square filling it, and paints its card;
 *   it is kept exactly as a drawn face is (/you/face). The drawing it came
 *   from is never changed.
 *
 * What cannot be a face yet (a Flip, a drawing with a picture under it) is
 * said kindly where it was picked, and the picker stays.
 *
 * The words are the page's ([data-word]): this file says nothing of its own.
 */
(function () {
  'use strict';
  var doc = document;
  var meta = doc.querySelector('meta[name="social-csrf"]');
  var token = meta ? meta.getAttribute('content') : '';
  var words = {};
  /* Every word on the page, then this page's own over them: a profile holds
     the cards' words too (posts.js's, a tab's), some by the same names
     ("failed", "stale"), and each file says its own. */
  ['[data-word]', '[data-profile-words] [data-word]'].forEach(function (sel) {
    Array.prototype.forEach.call(doc.querySelectorAll(sel), function (w) {
      words[w.getAttribute('data-word')] = w.textContent;
    });
  });
  function say(key, vars) {
    var s = words[key] || words.failed || '';
    Object.keys(vars || {}).forEach(function (k) { s = s.split('{' + k + '}').join(vars[k]); });
    return s;
  }
  var box = doc.querySelector('[data-say]');
  function show(text) {
    if (!box) return;
    box.textContent = text || '';
    box.hidden = !text;
  }

  /* ---- share ---------------------------------------------------------- */
  var page = doc.querySelector('[data-profile]');
  var shareBtn = doc.querySelector('[data-share]');
  if (page && shareBtn) {
    shareBtn.addEventListener('click', function () {
      var url = page.getAttribute('data-share-url');
      var title = page.getAttribute('data-share-title');
      if (navigator.share) {
        navigator.share({ title: title, url: url }).catch(function () { /* closed: nothing to say */ });
        return;
      }
      function byHand() { show(say('copy_by_hand', { url: url })); }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { show(say('copied')); }, byHand);
      } else {
        byHand();
      }
    });
  }

  /* ---- edit profile: the bio's count ------------------------------------ */
  var bio = doc.getElementById('editBio');
  var count = doc.querySelector('[data-bio-count]');
  if (bio && count) {
    var limit = +bio.getAttribute('maxlength') || 160;
    var counted = function () { count.textContent = Math.max(0, limit - bio.value.length) + ' left.'; };
    bio.addEventListener('input', counted);
    counted();
  }
  /* WHAT IS BEING TYPED THERE IS KEPT on this device (social.js SocialKept):
     the page gone before Save (a nudge tapped, a reload), it is in the fields
     again, as long as the profile is still the one it was typed over. Cancel
     puts it away. */
  var form = doc.querySelector('form[data-edit-profile]');
  if (form && window.SocialKept) keepProfile(form, window.SocialKept, counted);
  function keepProfile(form, K, after) {
    var names = ['name', 'bio', 'link'].filter(function (n) { return form.elements[n]; }), timer = 0;
    function typed() { return names.map(function (n) { return form.elements[n].value; }).join('\u0000'); }
    var was = typed();
    function now() {
      clearTimeout(timer);
      timer = 0;
      if (typed() === was) { K.drop('profile'); return; }
      var v = {};
      names.forEach(function (n) { v[n] = form.elements[n].value; });
      K.put('profile', { over: was, typed: v });
    }
    K.get('profile').then(function (s) {
      if (!s || s.over !== was || typed() !== was) return;
      names.forEach(function (n) { if (typeof s.typed[n] === 'string') form.elements[n].value = s.typed[n]; });
      if (after) after();
    });
    form.addEventListener('input', function () { clearTimeout(timer); timer = setTimeout(now, 400); });
    window.addEventListener('pagehide', function () { if (timer) now(); });
    doc.addEventListener('visibilitychange', function () { if (doc.visibilityState === 'hidden' && timer) now(); });
    form.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('a.btn')) { clearTimeout(timer); timer = 0; K.drop('profile'); }
    });
  }

  /* ---- draw your face ---------------------------------------------------- */
  var padApi = drawYourFace();
  yourFace(padApi);

  function drawYourFace() {
  var wrap = doc.getElementById('facePad');
  if (!wrap || !window.SocialPadOverlay) return null;
  var openers = doc.querySelectorAll('[data-face-open]');
  var saving = false;
  /* What the Pad hands back goes to the circle first (yourFace's place
     step: whenDrawn); kept at once only where nothing listens. */
  var drawn = null;
  /* The photo being traced, so the circle's Back puts it under the drawing
     again (it is never kept: editor_post.js leaves it out of what comes
     back). A new drawing or the face you have opens without it. */
  var guided = null;
  /* KEPT AS IT IS DRAWN (since Dec 21; social.js keep): a new face, or
     the one you have being changed, each its own, there again should the page
     go before it is used. */
  var being = 'face';
  function into(what) { being = what; over.keep(what); }
  /* The Pad over the page: social.js's SocialPadOverlay, as a post's is. */
  var over = window.SocialPadOverlay(wrap, { openers: openers,
    onDone: function (payload) { if (drawn) drawn(payload); else keep(payload); } });
  if (!over) return null;
  Array.prototype.forEach.call(openers, function (b) {
    b.addEventListener('click', function (e) {
      e.preventDefault();
      if (saving) return;
      show('');
      guided = null;
      into('face');
      /* Focus comes back to the button the person pressed, or, from Your
         face's door (the sheet is gone by then), to the button that raised
         the sheet. */
      over.open(b.closest('#faceSheet') || b.tagName !== 'BUTTON' ? doc.querySelector('button[data-face-sheet]') : b);
    });
  });

  function why(j) {
    if (!j) return say('failed');
    if (j.error === 'rejected' && j.message) return j.message;
    if (j.status === 413) return say('too_big');
    if (j.status === 429) return say('limited');
    if (j.status === 403) return say('stale');
    if (j.status === 401) return say('signed_out');
    if (j.error === 'network') return say('network');
    return say('failed');
  }

  function busy(on) {
    saving = on;
    Array.prototype.forEach.call(doc.querySelectorAll('button[data-face-open], button[data-face-trace], button[data-face-edit], button[data-face-sheet], button[data-face-use]'), function (b) {
      b.disabled = on; b.setAttribute('aria-busy', on ? 'true' : 'false');
    });
  }

  /* Keep `payload` as the face, saying how it goes in `tell` (the profile's
     own line, or the sheet's while it is up). `other`: made of a drawing you
     had, so a face still being drawn in the Pad waits there as it was. */
  function keep(payload, tell, other, blink) {
    var said = tell || show;
    busy(true);
    said(say('saving'));
    fetch(wrap.getAttribute('data-save'), {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
      body: JSON.stringify(blink ? { payload: payload, blink: blink } : { payload: payload })
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!j || typeof j !== 'object') j = {};
        j.status = r.status;
        return j;
      });
    }, function () { return { error: 'network' }; }).then(function (j) {
      /* Where a face kept goes next: the page's own word (the first steps'
         next step, _face.html face_overlays' `then`), else the site's
         answer, your profile saying so. */
      if (j.ok && j.go) { if (!other) over.forget(being); window.location.assign(wrap.getAttribute('data-then') || j.go); return; }
      busy(false);
      said(why(j));
    });
  }

  /* A PHOTO TO TRACE (Your face's Trace a photo): the Pad over the page, the
     photo under its canvas as a guide (Skribl's composehost guide(), its
     editor_face.js); what comes back on Use this face is the lines alone,
     kept as any drawn face is. Focus comes back to the button that raised
     the sheet. */
  function trace(file) {
    if (saving || !file) return;
    show('');
    guided = file;
    into('face');
    over.guide(file, doc.querySelector('button[data-face-sheet]'));
  }

  /* EDIT THIS FACE: the face you have, back in the Pad, to add to, undo or
     erase (composehost hands it over as it hands back any drawing). */
  function edit(payload) {
    if (saving || !payload) return;
    show('');
    guided = null;
    into('face-edit:' + ((doc.getElementById('faceSheet') || wrap).getAttribute('data-face') || ''));
    over.pad.setPayload(payload);
    over.open(doc.querySelector('button[data-face-sheet]'));
  }
  /* THE CIRCLE'S BACK: the Pad again, the drawing it handed back still in it
     (composehost reloads it), and a traced photo under it again. */
  function reopen() {
    var back = doc.querySelector('button[data-face-sheet]');
    if (guided) over.guide(guided, back); else over.open(back);
  }

  return { keep: keep, busy: busy, trace: trace, edit: edit, reopen: reopen,
           edits: function () { return being.indexOf('face-edit') === 0; },
           whenDrawn: function (fn) { drawn = fn; }, isSaving: function () { return saving; } };
  }


  /* ---- your face: two doors, a skribl you made, placed --------------------- */
  function yourFace(padApi) {
    var wrap = doc.getElementById('faceSheet');
    if (!wrap || !window.SocialSheet) return;
    var F = window.SkriblFaceFrame;
    var sheet = wrap.querySelector('.make-sheet');
    var openers = doc.querySelectorAll('[data-face-sheet]');
    var steps = Array.prototype.slice.call(wrap.querySelectorAll('.face-step'));
    var grid = wrap.querySelector('[data-face-grid]');
    var none = wrap.querySelector('[data-face-none]');
    var more = wrap.querySelector('[data-face-more]');
    var input = wrap.querySelector('[data-face-input]');
    var stage = wrap.querySelector('[data-face-stage]');
    var art = wrap.querySelector('[data-face-art]');
    var artBox = art ? art.querySelector('.skribl-inline') : null;
    var slider = wrap.querySelector('[data-face-size]');
    var maker = doc.querySelector('[data-skribl-face-maker] .skribl-inline');
    var listUrl = wrap.getAttribute('data-list') || '';
    var api = (wrap.getAttribute('data-skribl') || '').replace(/\/+$/, '');
    var posterTpl = wrap.getAttribute('data-poster') || '';
    var me = wrap.getAttribute('data-me') || '';
    var current = wrap.getAttribute('data-face') || '';
    var reduced = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
    /* A face's square, as the Pad's face mode draws one. */
    var SIDE = 707;
    /* The circle is 88% of the stage (social.css, .face-ring). */
    var RING = 0.88;
    var cursor = null, listed = false, loading = false;
    var drawing = null, sq = null, W = 0, H = 0, startSide = 0;
    /* Where the drawing in the circle came from: 'pad' (just drawn, traced or
       edited) or 'pick' (one you made, or a file). */
    var source = null;

    var ctl = window.SocialSheet(wrap, {
      openers: openers,
      doorCloses: false,
      ownTouch: '.face-scroll, .face-stage, .blink-stage, .face-size',
      first: function () { return firstIn(currentStep()); },
      onOpen: function () { drawLead(); if (pillThere) pillThere(); },
      onSettled: function () { go('doors', true); }
    });

    /* YOUR FACE FIRST (the owner's "all yes" on mock C): the face you have
       leads the doors, and draws itself again each time the sheet rises, a
       fresh copy of the template's (lib/face.js's once, the profile's own
       player); under Reduce Motion, and when the sheet opens on another
       step, the still stays. */
    var pillThere = null;         // the pill's tint, put where its choice is once the sheet has a size (below)
    var leadMe = wrap.querySelector('[data-face-lead]');
    var leadOnce = wrap.querySelector('template[data-face-once]');
    function drawLead() {
      if (!leadMe || !leadOnce || !window.SkriblFace) return;
      if (currentStep() !== stepEl('doors')) return;
      if (window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;
      leadMe.textContent = '';
      leadMe.appendChild(leadOnce.content.cloneNode(true));
      window.SkriblFace.mount(leadMe);
    }

    /* HOW LONG IT TAKES TO DRAW (the owner, Dec 21: "Also add choose how fast
       your profile pic draws"). A tap is the change, as Settings' Watching: the
       pill moves, the line says it, and the face above draws again at that pace
       with the drawing it already has (SkriblFace.again). Kept with the account;
       one that did not reach it goes back, and says why. */
    (function pace() {
      var row = wrap.querySelector('[data-face-pace]'), SW = window.SocialSwitch;
      if (!row || !SW) return;
      var sw = row.querySelector('[data-pace-switch]'), says = row.querySelector('[data-pace-say]');
      var pressed = sw.querySelector('button[aria-pressed="true"]'), on = pressed ? pressed.getAttribute('data-choice') : '';
      var kept = on, last = 0;
      function to(want) {
        on = want;
        SW.press(sw, want, false);
        SW.says(says, want);
        var once = leadOnce && leadOnce.content.querySelector('[data-skribl-face]');
        if (once) once.setAttribute('data-skribl-secs', want);
        var face = leadMe && leadMe.querySelector('[data-skribl-face]');
        if (!(window.SkriblFace && window.SkriblFace.again && face && window.SkriblFace.again(face, want))) drawLead();
      }
      SW.watch(sw);
      pillThere = function () { SW.press(sw, on, true); };
      sw.addEventListener('click', function (e) {
        var b = e.target.closest ? e.target.closest('button[data-choice]') : null;
        if (!b) return;
        var want = b.getAttribute('data-choice'), mine = ++last;
        sayIn('doors', '');
        to(want);                                  // the one lit, tapped again, draws it again
        if (want === kept) return;
        fetch(row.getAttribute('data-face-pace'), {
          method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
          body: JSON.stringify({ secs: +want })
        }).then(function (r) { return r.ok ? '' : 'pace_failed'; }, function () { return 'network'; }).then(function (bad) {
          if (!bad) { kept = want; return; }
          if (mine !== last) return;               // another was picked since: its answer is the one
          to(kept);
          sayIn('doors', say(bad));
        });
      });
    })();

    function stepEl(name) { return wrap.querySelector('.face-step[data-step="' + name + '"]'); }
    function currentStep() { return steps.filter(function (s) { return !s.hidden; })[0] || steps[0]; }
    function firstIn(step) {
      return step ? step.querySelector('.face-tile, .make-door, [data-face-stage], button:not([disabled])') : null;
    }
    function sayIn(name, text) {
      /* A door outside this sheet (the first steps' doors, first.html) is
         pressed with the sheet down: what it says goes on the page, under
         the door, in the page's own line. */
      if (name === 'doors' && !ctl.isOpen()) { show(text || ''); return; }
      var step = stepEl(name), box = step && step.querySelector('[data-face-say]');
      if (!box || (box.textContent === (text || '') && box.hidden === !text)) return;
      regrow(function () {
        box.textContent = text || '';
        box.hidden = !text;
      });
    }

    /* NOTHING ON THIS SHEET JUMPS. Whatever changes its height (a step, the
       list arriving, a line said) glides it from the height it had to the one
       it now needs, from wherever a glide already under way has reached;
       under Reduce Motion the height is simply the new one. */
    var glideOff = null;
    function glideHeight(h0, h1) {
      if (glideOff) glideOff();
      sheet.style.height = h0 + 'px';
      void sheet.offsetHeight;
      sheet.classList.add('is-resizing');
      sheet.style.height = h1 + 'px';
      var timer = 0;
      function off() { sheet.removeEventListener('transitionend', done); clearTimeout(timer); glideOff = null; }
      function done(e) {
        if (e && (e.target !== sheet || e.propertyName !== 'height')) return;
        off();
        sheet.classList.remove('is-resizing');
        sheet.style.height = '';
      }
      glideOff = off;
      timer = setTimeout(done, 420);
      sheet.addEventListener('transitionend', done);
    }
    function regrow(change) {
      var live = ctl.isOpen() && !wrap.hidden && !(reduced && reduced.matches);
      var h0 = live ? sheet.getBoundingClientRect().height : 0;
      change();
      if (!live) return;
      var held = sheet.style.height;
      sheet.style.height = '';
      var h1 = sheet.offsetHeight;
      sheet.style.height = held;
      if (Math.abs(h1 - h0) > 1) glideHeight(h0, h1);
    }

    /* ONE SHEET, A STEP AT A TIME: the new step fades in as the sheet glides
       to its height, and focus goes to its first control. `quiet`: the sheet
       is closed, so nothing is shown. */
    function go(name, quiet) {
      var next = stepEl(name), cur = currentStep();
      if (!next) return;
      if (next !== cur) {
        var swap = function () {
          steps.forEach(function (s) { s.hidden = s !== next; s.classList.remove('is-in'); });
          ['pick', 'place', 'blink'].forEach(function (n) {
            var box = stepEl(n) && stepEl(n).querySelector('[data-face-say]');
            if (box) { box.textContent = ''; box.hidden = true; }
          });
        };
        if (!quiet && ctl.isOpen()) { regrow(swap); next.classList.add('is-in'); } else swap();
      }
      if (!quiet && ctl.isOpen()) {
        var first = firstIn(next);
        if (first) first.focus({ preventScroll: true });
      }
      if (name === 'place') fit();
    }
    /* The picker waits a moment for the list, so its step arrives at its own
       height; a slow list glides the sheet again when it comes. */
    function openPicker() {
      if (listed || !listUrl) { go('pick'); return; }
      var went = false;
      var timer = setTimeout(function () { if (!went) { went = true; go('pick'); } }, 350);
      list(false, function () { clearTimeout(timer); if (!went) { went = true; go('pick'); } });
    }

    Array.prototype.forEach.call(openers, function (b) {
      b.addEventListener('click', function (e) {
        e.preventDefault();
        if (padApi && padApi.isSaving()) return;
        go('doors', true);
        ctl.open(b.tagName === 'BUTTON' ? b : doc.querySelector('button[data-face-sheet]'));
      });
    });
    wrap.addEventListener('click', function (e) {
      var to = e.target.closest('[data-face-go]');
      if (!to) return;
      var name = to.getAttribute('data-face-go');
      /* From the circle, Back goes where the drawing came from: the Pad, the
         drawing still in it, or the picker. */
      if (name === 'pick' && source === 'pad' && padApi) { ctl.close(true); padApi.reopen(); return; }
      if (name === 'pick') openPicker(); else go(name);
    });
    /* USE ONE YOU MADE from a door outside this sheet (the first steps',
       first.html): the sheet rises on its picker, the list coming as it
       comes; closed, it is the doors again (onSettled). */
    doc.addEventListener('click', function (e) {
      var to = e.target.closest ? e.target.closest('[data-face-go="pick"]') : null;
      if (!to || wrap.contains(to)) return;
      e.preventDefault();
      if (padApi && padApi.isSaving()) return;
      go('pick', true);
      ctl.open(to);
      if (!listed) list(false, function () {});
    });

    /* JUST DRAWN, TRACED OR EDITED (the owner, Nov 11: "there should be a way
       to adjust the size so it fits in the circle"): what the Pad hands back
       comes to the circle, starting with all of its ink inside it
       (lib/faceframe.js fit), to drag and size before Use this face. What
       the circle cannot take yet is kept as it was drawn. */
    if (padApi && padApi.whenDrawn) padApi.whenDrawn(function (payload) {
      if (!F || !F.inspect) { padApi.keep(payload); return; }
      F.inspect(payload).then(function (why) {
        if (why) { padApi.keep(payload); return; }
        source = 'pad';
        place(payload, 'fit');
        ctl.open(doc.querySelector('button[data-face-sheet]') || doc.querySelector('button[data-face-open]'));
        fit();   // laid out again now the stage has its size: closed, it had none
      });
    });

    /* EDIT THIS FACE: the face you have, fetched as its player fetches it,
       back in the Pad, to add to, undo or erase. */
    var editDoor = wrap.querySelector('[data-face-edit]');
    if (editDoor && padApi && current && api) {
      editDoor.addEventListener('click', function () {
        if (padApi.isSaving()) return;
        sayIn('doors', say('opening'));
        fetch(api + '/' + encodeURIComponent(current), { credentials: 'same-origin' })
          .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
          .then(function (body) {
            sayIn('doors', '');
            ctl.close(true);
            padApi.edit((body && (body.skribl || body.payload)) || body);
          })
          .catch(function () { sayIn('doors', say('open_failed')); });
      });
    }
    /* Draw a new one: this sheet goes FIRST (the capture runs before the
       door's own handler), so the page it hands back is the page the Pad
       then makes inert; the Pad opens above, and takes focus. */
    wrap.addEventListener('click', function (e) {
      if (e.target.closest('[data-face-open]')) ctl.close(true);
    }, true);

    /* TRACE A PHOTO: the press opens the device's own photo picker (only a
       press on this page can); a photo picked puts the sheet away and opens
       the Pad above with it to trace. Picking nothing leaves the sheet as it
       was; a file that is not a photo is said, and the sheet stays. */
    var photo = wrap.querySelector('[data-face-photo]');
    /* Its door here, and the same door on a page of its own (the first
       steps', outside this sheet): one picker, one way on. */
    var traceDoors = doc.querySelectorAll('[data-face-trace]');
    if (traceDoors.length && photo && padApi) {
      Array.prototype.forEach.call(traceDoors, function (traceDoor) {
        traceDoor.addEventListener('click', function () {
          if (padApi.isSaving()) return;
          sayIn('doors', '');
          photo.value = '';
          photo.click();
        });
      });
      photo.addEventListener('change', function () {
        var f = photo.files && photo.files[0];
        photo.value = '';
        if (!f) return;
        if (!/^image\/(jpeg|png|gif|webp)$/.test(f.type || '')) { sayIn('doors', say('not_photo')); return; }
        ctl.close(true);
        padApi.trace(f);
      });
    }

    /* ---- pick -------------------------------------------------------------- */
    /* A drawing, contained in its tile: the drawing's own rectangle cut from
       its card (lib/sharecard.js drawingRect, 3 card pixels in from the
       plate's hairline, as a face's frame is), as shares of a 4:3 tile. */
    function tileFrame(w, h) {
      var SC = window.SkriblShareCard;
      if (!SC || !SC.drawingRect || !(w > 0 && h > 0)) return null;
      var r = SC.drawingRect(w, h), x = r.x + 3, y = r.y + 3, rw = r.w - 6, rh = r.h - 6;
      if (!(rw > 0 && rh > 0)) return null;
      var A = 4 / 3, a = rw / rh, box;
      if (a >= A) box = { w: 100, h: 100 * A / a, l: 0 };
      else box = { w: 100 * a / A, h: 100, l: 0 };
      box.l = (100 - box.w) / 2;
      box.t = (100 - box.h) / 2;
      return { box: box, img: { w: 1200 / rw * 100, l: -x / rw * 100, t: -y / rh * 100 } };
    }
    function pct(n) { return n.toFixed(4) + '%'; }
    function tile(it) {
      var b = doc.createElement('button');
      b.type = 'button';
      b.className = 'face-tile';
      var pic = doc.createElement('span');
      pic.className = 'face-pic';
      var fr = tileFrame(+it.canvas_w, +it.canvas_h);
      if (fr && posterTpl && /^[A-Za-z0-9_-]{1,64}$/.test(it.id || '')) {
        var inner = doc.createElement('span');
        inner.className = 'face-pic-in';
        inner.style.left = pct(fr.box.l); inner.style.top = pct(fr.box.t);
        inner.style.width = pct(fr.box.w); inner.style.height = pct(fr.box.h);
        var img = doc.createElement('img');
        img.alt = '';
        img.loading = 'lazy';
        img.decoding = 'async';
        img.src = posterTpl.replace('__ID__', encodeURIComponent(it.id));
        img.style.width = pct(fr.img.w); img.style.left = pct(fr.img.l); img.style.top = pct(fr.img.t);
        inner.appendChild(img);
        pic.appendChild(inner);
      }
      var name = doc.createElement('b');
      name.textContent = it.title || (it.kind === 'flip' ? 'Untitled flip' : 'Untitled drawing');
      b.appendChild(pic);
      b.appendChild(name);
      b.addEventListener('click', function () { pickPosted(it.id); });
      return b;
    }
    /* Yours, from Skribl's own listing: with your own user id it lists the
       link-only ones too. A face is a Pad drawing, and never the one you have. */
    function list(append, done) {
      if (loading || !listUrl || !me) { if (done) done(); return; }
      loading = true;
      fetch(listUrl + '?limit=24&user_id=' + encodeURIComponent(me) + (append && cursor ? '&cursor=' + encodeURIComponent(cursor) : ''),
            { credentials: 'same-origin' })
        .then(function (r) { if (!r.ok) throw new Error('HTTP ' + r.status); return r.json(); })
        .then(function (body) {
          loading = false;
          listed = true;
          regrow(function () {
            if (!append) grid.textContent = '';
            ((body && body.items) || []).forEach(function (it) {
              if (!it || (it.kind && it.kind !== 'pad') || it.id === current) return;
              grid.appendChild(tile(it));
            });
            cursor = (body && body.next_cursor) || null;
            more.hidden = !cursor;
            none.hidden = grid.children.length > 0 || !!cursor;
          });
          if (done) done();
        }, function () {
          loading = false;
          if (done) done();
          sayIn('pick', say('list_failed'));
        });
    }
    more.addEventListener('click', function () { list(true); });

    /* inspect(), not check(): a drawing made in the Pad carries the blank its
       first take began on, and only a look at it tells that from a picture
       (lib/faceframe.js). Only the latest pick is answered. */
    var asked = 0;
    function ready(p, where) {
      if (!F) { sayIn(where, say('unreadable')); return; }
      var mine = ++asked;
      F.inspect(p).then(function (why) {
        if (mine !== asked) return;
        if (why) { sayIn(where, say(why)); return; }
        sayIn(where, '');
        source = 'pick';
        place(p);
      });
    }
    function pickPosted(id) {
      if (!api) return;
      sayIn('pick', say('opening'));
      fetch(api + '/' + encodeURIComponent(id), { credentials: 'same-origin' })
        .then(function (r) {
          if (r.status === 404) throw new Error('gone');
          if (!r.ok) throw new Error('HTTP ' + r.status);
          return r.json();
        })
        .then(function (body) { ready((body && (body.skribl || body.payload)) || body, 'pick'); })
        .catch(function (e) { sayIn('pick', say(e && e.message === 'gone' ? 'gone' : 'open_failed')); });
    }
    wrap.querySelector('[data-face-file]').addEventListener('click', function () { input.click(); });
    input.addEventListener('change', function () {
      var file = input.files && input.files[0];
      input.value = '';
      if (!file) return;
      var reader = new FileReader();
      reader.onload = function () {
        var p;
        try { p = JSON.parse(reader.result); } catch (e) { sayIn('pick', say('unreadable')); return; }
        ready(p, 'pick');
      };
      reader.onerror = function () { sayIn('pick', say('unreadable')); };
      reader.readAsText(file);
    });

    /* ---- place ------------------------------------------------------------- */
    /* THE DRAWING UNDER THE CIRCLE, painted whole by the in-post player's
       engine. `sq` is the square of the drawing the circle shows, in the
       drawing's own pixels; it starts on the middle square (the face a
       drawing has today) and lib/faceframe.js keeps it in range. */
    function place(p, how) {
      drawing = p;
      W = +p.canvasSize.cssWidth;
      H = +p.canvasSize.cssHeight;
      sq = (how === 'fit' && F.fit && F.fit(p)) || F.start(W, H);
      startSide = sq.side;
      go('place');
      if (artBox && window.SkriblInline) {
        var player = window.SkriblInline.attach(artBox, p, { ambient: true });
        var waited = 0;
        (function whole() {
          if (!player) return;
          var s = player.state();
          if (!s.loaded) { if (++waited < 240) window.requestAnimationFrame(whole); return; }
          player.seek(s.totalMs);
        })();
      }
      fit();
    }
    function fit() {
      if (!sq || !stage || !art) return;
      var S = stage.clientWidth;
      if (!S) return;
      var D = S * RING, m = (S - D) / 2, k = D / sq.side;
      art.style.left = (m - sq.x * k) + 'px';
      art.style.top = (m - sq.y * k) + 'px';
      art.style.width = (W * k) + 'px';
      art.style.height = (H * k) + 'px';
      if (slider) {
        var r = F.range(W, H), lo = Math.log(r.max), hi = Math.log(r.min);
        slider.value = String(Math.round(1000 * (Math.log(sq.side) - lo) / (hi - lo)));
        slider.setAttribute('aria-valuetext', Math.round(100 * startSide / sq.side) + '%');
      }
    }
    function moveBy(dx, dy) {
      var k = (stage.clientWidth * RING) / sq.side;
      sq = F.clamp({ x: sq.x - dx / k, y: sq.y - dy / k, side: sq.side }, W, H);
      fit();
    }
    function sizeTo(side) {
      var cx = sq.x + sq.side / 2, cy = sq.y + sq.side / 2;
      sq = F.clamp({ x: cx - side / 2, y: cy - side / 2, side: side }, W, H);
      fit();
    }
    if (slider) slider.addEventListener('input', function () {
      if (!sq) return;
      var r = F.range(W, H), lo = Math.log(r.max), hi = Math.log(r.min);
      sizeTo(Math.exp(lo + (hi - lo) * (+slider.value / 1000)));
    });
    /* A finger or the pointer drags it; two fingers size it, as a pinch does. */
    var held = {};
    function heldIds() { return Object.keys(held); }
    stage.addEventListener('pointerdown', function (e) {
      if (!sq) return;
      e.preventDefault();
      try { stage.setPointerCapture(e.pointerId); } catch (err) { /* not capturable */ }
      held[e.pointerId] = { x: e.clientX, y: e.clientY };
      stage.classList.add('is-moving');
    });
    stage.addEventListener('pointermove', function (e) {
      var p = held[e.pointerId];
      if (!p || !sq) return;
      var ids = heldIds();
      if (ids.length >= 2) {
        var other = held[ids[0] === String(e.pointerId) ? ids[1] : ids[0]];
        var d0 = Math.hypot(p.x - other.x, p.y - other.y), d1 = Math.hypot(e.clientX - other.x, e.clientY - other.y);
        if (d0 > 0 && d1 > 0) sizeTo(sq.side * d0 / d1);
      } else {
        moveBy(e.clientX - p.x, e.clientY - p.y);
      }
      p.x = e.clientX;
      p.y = e.clientY;
    });
    function letGo(e) {
      delete held[e.pointerId];
      if (!heldIds().length) stage.classList.remove('is-moving');
    }
    stage.addEventListener('pointerup', letGo);
    stage.addEventListener('pointercancel', letGo);
    /* The keyboard: the arrow keys move it (a bigger step with Shift); + and -
       size it, as the slider does. */
    stage.addEventListener('keydown', function (e) {
      if (!sq) return;
      var step = e.shiftKey ? 32 : 8, dx = 0, dy = 0;
      if (e.key === 'ArrowLeft') dx = -step;
      else if (e.key === 'ArrowRight') dx = step;
      else if (e.key === 'ArrowUp') dy = -step;
      else if (e.key === 'ArrowDown') dy = step;
      else if (e.key === '+' || e.key === '=') { e.preventDefault(); sizeTo(sq.side / 1.1); return; }
      else if (e.key === '-' || e.key === '_') { e.preventDefault(); sizeTo(sq.side * 1.1); return; }
      else return;
      e.preventDefault();
      moveBy(dx, dy);
    });
    window.addEventListener('resize', fit);

    /* THE EYES DRAWN CLOSED OVER IT (blink.js) come along with a face that was
       only added to: moved as it was, and what is under them found again. */
    function eyes(made) {
      var door = wrap.querySelector('[data-face-blink]'), B = window.SkriblFaceBlink, was = door && B && B.read(door.getAttribute('data-kept'));
      if (!was || source !== 'pad' || !padApi.edits() || !F.under) return null;
      var k = SIDE / sq.side;
      was.lines.forEach(function (l) { l.p.forEach(function (p) { p.x = (p.x - sq.x) * k; p.y = (p.y - sq.y) * k; p.w *= k; }); });
      var tint = {};
      was.gone.forEach(function (i) { if (i.length) tint[i[0]] = i; });      // (one that took the colour round it still does)
      return B.said(was.lines, F.under(made, was.lines).map(function (i) { return tint[i] || i; }));
    }

    wrap._faceSheet = { go: go, say: sayIn, word: say, regrow: regrow, isOpen: ctl.isOpen, isSaving: function () { return !!padApi && padApi.isSaving(); }, token: token };

    /* ---- use this face ----------------------------------------------------- */
    wrap.querySelector('[data-face-use]').addEventListener('click', function () {
      if (!drawing || !sq || !F) return;
      if (!padApi || !maker) { sayIn('place', say('failed')); return; }
      if (padApi.isSaving()) return;
      var made;
      try { made = F.place(drawing, sq, SIDE); } catch (err) { sayIn('place', say(err && err.message === 'photo' ? 'photo' : 'failed')); return; }
      padApi.busy(true);
      sayIn('place', say('making'));
      (F.cards ? F.cards(made, maker) : F.card(made, maker).then(function (url) { return { full: url, small: null }; }))
      .then(function (pics) {
        made.thumbnail = pics.full;
        // Its small one (the speed check, Nov 29): a face is shown at a few
        // dozen pixels, from /s/<id>/poster?w=s.
        if (pics.small) made.thumbnailSmall = pics.small;
        padApi.keep(made, function (text) { sayIn('place', text); }, source === 'pick', eyes(made));
      }, function () {
        padApi.busy(false);
        sayIn('place', say('failed'));
      });
    });
  }
})();
