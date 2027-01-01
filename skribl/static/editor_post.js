// Editor-only: the post composer
//
// Lifted VERBATIM out of app.js, which served the editor AND the public player:
// every visitor opening a shared link downloaded this code to run none of it.
// The code is unchanged — only its file moved — so the editor keeps one
// implementation and there is no second copy to drift.
//
// LOAD ORDER MATTERS. This is a classic script, not a module, and it reads
// globals that app.js declares (strokes, showToast, buildPreviewDataURL...). It must stay
// AFTER app.js in the template, and it is deliberately absent from
// skribl_player.html.
// ==================== POST COMPOSER ====================
// The client-side half of posting: a sheet to title/caption the Skribl, a
// preview, and a sending → success/error state machine. serializeSkribl()
// already produces the self-contained payload; sendSkribl() is the ONE seam
// where a real network call drops in later — nothing else here changes.
(function initPostComposer() {
  const titleInput = document.getElementById('postTitleInput');
  const captionInput = document.getElementById('postCaptionInput');
  const submitBtn = document.getElementById('postSubmitBtn');
  const publicInput = document.getElementById('postPublicInput');   // in compose mode only with the host's ?gallery=1
  const submitLabel = document.getElementById('postSubmitLabel');
  let lastPostUrl = null, lastPostTitle = '';
  // The device-only save this open sheet made when the server did not answer
  // (v315). If Try again then posts for real, this is the copy it replaces,
  // so the library does not end up holding the same drawing twice.
  let pendingLocalId = null;
  const status = document.getElementById('postStatus');
  const statusLabel = document.getElementById('postStatusLabel');
  // THE SHEET ITSELF IS SHARED WITH FLIP (lib/postsheet.js): opening and
  // closing it, the keyboard lift, its states, the sound mark, and the Watch /
  // Share / Copy link row. This file keeps what is the Pad's own: the payload,
  // the network call, the device-only save and the posted list.
  const ui = window.SkriblPostSheet.attach({
    compose: window.SKRIBL_MODE === 'compose',
    toast: showToast,
    submit: () => submit(),
    backup: () => openSaveBackup(),   // editor_menu.js: the ⋯ menu's Save as a file
    cancel: () => { if (sendSkribl._abort) sendSkribl._abort.abort(); },
    // Make another, on the posted card: the ⋯ menu's New Skribl, its Undo with
    // it (editor_menu.js clearAllWithUndo).
    another: () => {
      if (recording) { showToast('Tap Done to finish this take first'); return; }
      clearAllWithUndo();
      if (window.SkriblWrapPaper) window.SkriblWrapPaper.none();   // a new drawing, unwrapped
    },
    onOpen: () => {
      pendingLocalId = null; openChips(false); renderSpeed();
      if (bloob.alone() && !window.SkriblSides) bloob.ready().then(() => { if (ui.isOpen()) ui.repaint(); });
      baseDecoded().then((late) => { if (late && ui.isOpen()) ui.repaint(); });   // (baseDecoded, below)
      // A whole song is squeezed while its title is typed, once the sheet is
      // up (lib/postedaudio.js ready): Post then sends it at once.
      setTimeout(() => { if (audioEl && musicEnabled && !window.SKRIBL_TUNE) SkriblPostedAudio.ready(postedSong()); }, 600);
    },
    // WHERE A VIEWER STARTS, as the speed row's pill says it (renderSpeed),
    // for a host's line under a draw-back (the owner's 2A, lib/postsheet.js
    // lines): Auto, As drawn, Fit, or a rate.
    start: () => {
      if (!speedSeg) return null;
      const cur = authorSpeed || 'auto';
      if (typeof cur === 'number') return window.SkriblReplayLine ? SkriblReplayLine.label(cur) : null;
      const b = speedSeg.querySelector('button[data-speed="' + cur + '"]');
      return b ? b.textContent.trim() : null;
    },
    // ITS OWN WORDS, and who they are for (lib/postsheet.js, ITS BLOOB; _skribl_bloob_keep.html), and those that say what it shows.
    bloob: () => bloob,
    // ...which is said for its maker where they write none: its colours and its time (lib/describe.js hears).
    shows: () => {
      const k = liveTakes(), n = k.length;
      return { frames: [{ strokes, background: { color: bgColor }, photo: photoAttached() && photoEnabled }],
               drawn: window.SkriblReplayLine ? SkriblReplayLine.drawnMs(strokes) : 0,
               over: n ? k[n - 1].at + strokes.slice(k[n - 1].from).reduce((m, q) => Math.max(m, +q.t || 0), 0) - k[0].at : 0 };
    },
    // PLAYS, ONCE OR ON A LOOP (lib/postsheet.js syncPlays): app.js's
    // authorLoop, which serializeSkribl() posts as `playLoop`.
    plays: { get: () => authorLoop, set: (on) => { authorLoop = !!on; } },
    // Its words, its wrap and Plays are saved as they are chosen.
    changed: () => { if (typeof scheduleAutosave === 'function') scheduleAutosave(); },
    // Draw on it (Wrap, step 2; lib/drawpaper.js): the drawing, faint under
    // a wrapping paper's pen.
    under: () => serializeSkribl(),
    // Wrap it again: closing the sheet is the way back (lib/rewrap.js).
    rewrapClosed: () => { if (window.SkriblRewrap) SkriblRewrap.back(); },
    // Mirror the pad's shape so the snapshot shows whole (no crop), and match
    // the frame background to the canvas color so there are never odd bars.
    // (Words alone are their own picture, in the shape they are posted in; words in front of a drawing are laid on its, lib/postname.js, and it is
    // whole there: nothing wraps it.)
    preview: () => {
      const it = bloob.alone() ? wordsFlat() : buildPreviewCanvas(false, bloob.front() === 'bloob');
      return it ? { src: it.toDataURL('image/png'), bg: bgColor || '#0d0f14', ratio: it.width / it.height } : null;
    },
    // WRAP, A MOMENT (DECISIONS.md, "Wrap, mocked", answer 1): a step is one
    // line; line k shows the drawing as it stood when its k-th line ended, the
    // last the finished drawing. app.js keeps it as a count of points (wrapAt).
    // ONE LINE IS WRAPPED TOO (the owner's "Where", Dec 4, a one-line drawing
    // on the sheet with no Wrap row): wrapping paper asks for no lines to
    // choose between, so the row is there from the first line; with one, the
    // slider steps aside (lib/postsheet.js) and the words ask nothing.
    wrap: {
      kind: () => (wrapLineStarts().length >= 1 ? 'moment' : null),
      steps: () => wrapLineStarts().length,
      at: () => { const st = wrapLineStarts(), n = wrapPoints(); const k = n ? st.indexOf(n) : -1; return k > 0 ? k : st.length; },
      set: (k) => { const st = wrapLineStarts(); wrapAt = k >= st.length ? 0 : st[k]; },
      say: (k) => {
        const st = wrapLineStarts(), C = window.SkriblReplayLine, t0 = strokes[0].t || 0;
        if (k >= st.length) return 'The finished drawing.' + (st.length > 1 ? ' Drag to any moment, or step a line at a time.' : '');
        const at = (strokes[st[k] - 1].t || 0) - t0, all = (strokes[strokes.length - 1].t || 0) - t0;
        return C ? C.clock(at) + ' of ' + C.clock(all) + '. Play starts it from the first line.' : '';
      },
      // ...and in a few words, for a host's line under a draw-back (2A).
      line: (k) => {
        const st = wrapLineStarts(), C = window.SkriblReplayLine;
        if (k >= st.length) return 'the finished drawing';
        return !C ? null : 'the drawing at ' + C.clock((strokes[st[k] - 1].t || 0) - (strokes[0].t || 0));
      }
    }
  });
  // Where each line begins, in points: line k's end is the next one's start.
  function wrapLineStarts() {
    const out = [];
    for (let i = 0; i < strokes.length; i++) if (i === 0 || strokes[i].start) out.push(i);
    return out;
  }

  // ---- WHERE A VIEWER STARTS (the owner's pick D1) ----
  // Writes app.js's authorSpeed, which serializeSkribl() posts as `playSpeed`
  // and lib/replayline.js fromPost() turns into a start: Auto (as drawn under
  // a minute of drawing, Fit over it), As drawn, Fit, or a rate. The fourth
  // button is "Speed": it opens the seven rates, and once one is picked it
  // shows that rate (owner: the old fourth button, the speed the preview last
  // watched at, read as "1/4th?").
  const speedSeg = document.getElementById('postSpeedSeg');
  const speedHint = document.getElementById('postSpeedHint');
  const speedPick = document.getElementById('postSpeedPick');
  const speedChips = document.getElementById('postSpeedChips');
  const SPEED_HINTS = {
    auto: 'As drawn if it took under a minute, fit to about 30 seconds if longer.',
    drawn: 'In real time, with your pause setting.',
    fit: 'The whole drawing in about 30 seconds.',
  };
  function openChips(on) {
    if (!speedChips) return;
    speedChips.hidden = !on;
    speedPick.setAttribute('aria-expanded', String(on));
  }
  function renderSpeed() {
    if (!speedSeg) return;
    const cur = authorSpeed || 'auto';
    const rate = typeof cur === 'number' ? cur : null;
    if (speedPick) {
      speedPick.firstChild.textContent = rate == null ? 'Speed' : SkriblReplayLine.label(rate);
      speedPick.setAttribute('aria-label', rate == null ? 'Pick a speed' : 'Speed, ' + SkriblReplayLine.label(rate) + ', pick another');
    }
    speedSeg.querySelectorAll('button').forEach(b => b.classList.toggle('on',
      b === speedPick ? rate != null : b.dataset.speed === String(cur)));
    if (speedChips) speedChips.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String(+b.dataset.rate === rate)));
    // One that follows its music is in time with it at both of those (fromPost);
    // one that rests under a whole song starts as drawn, however long it took.
    const says = cur !== 'auto' && cur !== 'drawn' ? SPEED_HINTS[cur] : padFollowOn() ? 'In time with its music.' : padSongMs() ? 'As you drew it, while the whole song plays.' : SPEED_HINTS[cur];
    speedHint.textContent = (says || 'At ' + SkriblReplayLine.label(rate) + '.') + ' Anyone watching can change it.';
  }
  // EACH CHANGE THE ROW MAKES TO THE SHEET'S HEIGHT GLIDES (the owner, Dec 9:
  // "every choice changes the height and none of them are smooth"): the speeds
  // opening and closing, and the line under them taking another line, go from
  // the height they had to the one they have, frame by frame, as the sheet's
  // own do (lib/postsheet.js settle()).
  const glide = (parts, change) => (ui && ui.settle ? ui.settle(parts, change) : change());
  if (speedSeg) speedSeg.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b || b.hidden) return;
    // SPEED TAKES THE PILL (the owner's "All yes, go", Dec 9: "the selector
    // stays on fit but the speeds open up below... it's not a responsive
    // menu"). Tapped, the pill goes to Speed as the speeds open, and the line
    // under them says what is asked; closed without a pick, the pill and the
    // line go back to the choice as it is.
    if (b === speedPick) {
      glide([speedChips, speedHint], () => {
        const open = speedChips.hidden;
        openChips(open);
        if (!open) { renderSpeed(); return; }
        speedSeg.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === speedPick));
        speedHint.textContent = 'Pick a speed.';
      });
      return;
    }
    glide([speedChips, speedHint], () => {
      openChips(false);
      authorSpeed = b.dataset.speed;
      renderSpeed();
    });
    if (typeof scheduleAutosave === 'function') scheduleAutosave();
  });
  if (speedChips) speedChips.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    glide([speedChips, speedHint], () => {
      authorSpeed = +b.dataset.rate;
      openChips(false);
      renderSpeed();
    });
    if (typeof scheduleAutosave === 'function') scheduleAutosave();
    speedPick.focus();
  });

  // ---- THE NETWORK SEAM ----
  // The ONE place a post leaves the app. When Flask serves the page the editor
  // template sets window.SKRIBL_API_BASE ("/api/skribls"); we POST the authored
  // serializeSkribl() payload there and return the server's { id, url } — url is
  // a real /s/<id> path. If there's no API base, or the request fails for any
  // reason, we fall back to the localStorage stub so a post never hard-fails in
  // front of the user (a Render free-tier cold start can 502 on first hit; a
  // transient failure shouldn't lose the user's work). Fallback url is a
  // #skribl=<id> hash the in-page player opens on this device only.
  async function sendSkribl(payload) {
    const apiBase = (typeof window !== 'undefined' && window.SKRIBL_API_BASE) || null;

    if (apiBase) {
      // Serialize once so the size-check and the request send the exact same bytes.
      let body = JSON.stringify(payload);

      // IDEMPOTENCY. One key per POSTING ATTEMPT of one piece of work, held
      // until the server confirms success. If the response is lost in transit
      // (timeout, dropped connection, a proxy 502 issued after the commit),
      // the user's retry carries the SAME key and the server resolves it to
      // the SAME post instead of creating a duplicate and spending a second
      // rate-limit slot. Cleared only on a confirmed success, so a fresh post
      // after that gets a fresh key; the retry-after-failure path reuses it,
      // which is the entire point.
      // Key-per-BODY (v201 review, F4): the server now 409s a reused key
      // with a different body, so an edit between an ambiguous failure and
      // the retry mints a fresh key. An unchanged body keeps its key — that
      // is the retry the whole mechanism exists for.
      // "UNCHANGED" IS JUDGED WITH THE TIMESTAMPS TAKEN OUT (SK-AUD-001).
      // serializeSkribl() stamps draftId, createdAt and updatedAt at the
      // moment of serialising, so two submits of the same drawing were never
      // the same bytes, this branch minted a fresh key every time, and from
      // v200 until the audit's lost-response pin in verify_posted no Pad retry
      // had ever replayed — for an author with an account either. The server
      // reads none of the three (it stamps its own createdAt), so the retry
      // resends the FIRST attempt's exact bytes, which is what the server's
      // fingerprint (F4) requires of a replay and also the truer timestamp.
      const work = JSON.stringify(payload, (k, v) =>
        (k === 'draftId' || k === 'createdAt' || k === 'updatedAt') ? undefined : v);
      if (sendSkribl._idemWork !== work) {
        sendSkribl._idemKey = null;
        sendSkribl._idemTok = null;
        sendSkribl._idemWork = work;
        sendSkribl._idemBody = body;
      } else {
        body = sendSkribl._idemBody;
      }
      if (!sendSkribl._idemKey) {
        sendSkribl._idemKey = (typeof crypto !== 'undefined' && crypto.randomUUID)
          ? crypto.randomUUID()
          : 'k' + Date.now().toString(36) + Math.random().toString(36).slice(2, 12);
      }
      const baseHeaders = skriblPostHeaders();
      baseHeaders['Idempotency-Key'] = sendSkribl._idemKey;
      // THE TWO CLIENT CAPABILITIES (SK-AUD-001; lib/posted.js explains both).
      // The client id is what lets the server honour the key for an anonymous
      // author at all; the delete token, minted here and held for exactly as
      // long as the key, is what survives the response being lost — the
      // server's own would have been handed over once, in the answer that
      // never arrived. Both ride the retry, so a replayed post ends with this
      // browser holding the key that deletes it. Either is null without Web
      // Crypto (RE-AUD-001), and a null is not sent: the server then mints
      // the key, as it always did.
      if (window.SkriblPosted) {
        const cid = window.SkriblPosted.clientId();
        if (cid) baseHeaders['X-Skribl-Client'] = cid;
        if (!sendSkribl._idemTok) sendSkribl._idemTok = window.SkriblPosted.mintSecret();
        if (sendSkribl._idemTok) baseHeaders['X-Skribl-Delete-Token'] = sendSkribl._idemTok;
      }

      // Client-side size guard: the server caps the request body at
      // MAX_CONTENT_LENGTH (25 MB via a Render env var) and raises a 413 that the
      // composer would otherwise only discover after uploading the whole payload.
      // Measure the true UTF-8 byte length up front and reject instantly with the
      // same wording the server's 413 handler uses, so an oversized post fails
      // immediately instead of stalling on the way up. Keep MAX_POST_BYTES a little
      // under the server cap for HTTP/proxy overhead beyond the body; if the Render
      // env var changes, keep this roughly in step with it.
      const MAX_POST_BYTES = 24_000_000;
      const bodyBytes = (typeof Blob !== 'undefined') ? new Blob([body]).size : body.length;
      if (bodyBytes > MAX_POST_BYTES) {
        throw new Error('This ' + ((window.SKRIBL_WORDS || {}).piece || 'Skribl') + ' is too large to post. Try a smaller photo or a shorter audio loop.');
      }

      let res;
      // Compression is an OPTIMISATION and must never be load-bearing. This
      // used to call skriblPackBody() directly, which made posting depend on
      // lib/posted.js having loaded — so a stale cache, a partial deploy or a
      // blocked request turned "posts a bit slower" into "cannot post at all",
      // with `skriblPackBody is not defined` shown to the user. Feature-detect
      // it like every other optional capability here, and fall back to the
      // uncompressed body that worked before it existed.
      const packed = (typeof skriblPackBody === 'function')
        ? await skriblPackBody(body, baseHeaders)
        : { body: body, headers: baseHeaders };
      // Cancel (lib/postsheet.js, after a slow wait) aborts this request. The
      // key is kept: if the server did make the post, Try again finds it.
      sendSkribl._abort = (typeof AbortController === 'function') ? new AbortController() : null;
      try {
        res = await fetch(apiBase, {
          method: 'POST',
          headers: packed.headers,
          body: packed.body,
          signal: sendSkribl._abort ? sendSkribl._abort.signal : undefined
        });
      } catch (netErr) {
        if (netErr && netErr.name === 'AbortError') {
          throw new Error(SkriblPostSheet.failure('cancelled'));
        }
        // Network failure (offline / DNS / CORS) — temporary. Save locally so
        // the user's work isn't lost, but flag it so the UI won't claim "Posted".
        console.warn('sendSkribl: network error, saving locally —', netErr);
        return saveLocalFallback(payload, true, 'offline');
      }
      if (res.ok) {
        const data = await res.json().catch(() => null);
        // Server returns { id, url:"/s/<id>" } — a real, shared post. (A 200
        // with idempotentReplay:true is the same post found again after a
        // lost response; identical shape, treated identically.)
        if (data && data.id && data.url) {
          // THE KEY THE AUTHOR HOLDS. The server's, when the answer carried one
          // (a fresh create); the one this client minted, when it did not (a
          // replay after a lost response answers with the id alone, and the
          // token it was created under is the one we sent). Until SK-AUD-001
          // this object carried no token at all, so Pad's Your Skribls entries
          // never held their revocation key — the "Delete" and "Copy key"
          // affordances lib/postedui.js shows only where a key is held had been
          // absent from every Pad post since they were built. Flip's had them.
          const tok = data.deleteToken || sendSkribl._idemTok || null;
          sendSkribl._idemKey = null;   // confirmed: the next post is new work
          sendSkribl._idemTok = null;
          return { id: data.id, url: data.url, local: false, deleteToken: tok };
        }
        throw new Error(SkriblPostSheet.failure('odd'));
      }
      // Server errors ≥500 are temporary → local fallback (flagged). But a 4xx
      // means the post was REJECTED (bad/oversized payload, auth, etc.) — never
      // fake success; surface the real error so the user knows it wasn't shared.
      if (res.status >= 500) {
        console.warn('sendSkribl: server ' + res.status + ', saving locally');
        return saveLocalFallback(payload, true, 'server');
      }
      let reason = null;
      try { const e = await res.json(); if (e && e.error) reason = e.error; } catch (e) {}
      throw new Error(SkriblPostSheet.failure('refused', reason));
    }

    // No API base at all (pure standalone build) — local-only by design.
    return saveLocalFallback(payload);
  }

  // Persist to localStorage under an id; hand back a #skribl=<id> hash URL the
  // in-page player opens on THIS device only. `local:true` tells the composer to
  // say "Not posted" rather than "posted/shared". `retryable` is true when a
  // server exists and did not answer (offline, a 5xx) -- the composer then
  // offers Try again -- and false for a build with no server at all, where a
  // retry would only make a second copy on this device.
  async function saveLocalFallback(payload, retryable, why) {
    await new Promise((resolve) => setTimeout(resolve, 300));
    const id = 'local_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6);
    const post = {
      id,
      createdAt: new Date().toISOString(),
      title: payload.title,
      caption: payload.caption,
      hasAudio: !!((normalizeSkribl(payload).music) || {}).data,
      skribl: payload
    };
    try {
      localStorage.setItem('skribl_post_' + id, JSON.stringify(post));
    } catch (e) {
      throw new Error('Local storage full — could not save Skribl');
    }
    return { id, url: '#skribl=' + id, local: true, retryable: !!retryable, why: why || null };
  }

  // The photo as it lies on the paper, w by h, at `share` of its own opacity: for a picture of the drawing, and from under
  // its words (editor_bloob.js).
  function photoInto(octx, w, h, share) {
    if (!photoBgImg || photoBgImg.style.display === 'none' || !photoBgImg.src) return;
    octx.save();
    octx.globalAlpha = share * (photoOpacityVal_ != null ? photoOpacityVal_ : 1);
    const iw = photoBgImg.naturalWidth || w, ih = photoBgImg.naturalHeight || h;
    let r;
    if (photoFit === 'stretch') {
      r = { x: 0, y: 0, w: w, h: h };
    } else {
      let scale = photoFit === 'contain' ? Math.min(w/iw, h/ih) : Math.max(w/iw, h/ih);
      if (photoFit === 'cover') scale *= photoZoom;
      const dw = iw * scale, dh = ih * scale;
      const fx = photoFit === 'cover' ? photoOffsetX : 0.5;
      const fy = photoFit === 'cover' ? photoOffsetY : 0.5;
      r = { x: (w-dw)*fx, y: (h-dh)*fy, w: dw, h: dh };
    }
    // Softened in the drawing's own pixels, w / authoredW of this
    // picture's to one of them, with no rim (lib/photoblur.js).
    const PB = window.SkriblPhotoBlur;
    if (PB) PB.paint(octx, photoBgImg, r, photoBlur_, w / (authoredW || w), w, h);
    else octx.drawImage(photoBgImg, r.x, r.y, r.w, r.h);
    octx.restore();
  }
  window.skriblPhotoInto = photoInto;

  // Flatten bg + photo + drawing into a single opaque canvas at native size.
  // Kept local (a few lines duplicated from export) so the delicate export IIFE
  // stays untouched. Returns a <canvas>, or null on failure.
  function buildPreviewCanvas(own, whole) {
    /* THE FINISHED DRAWING, NOT THE CANVAS AS IT STANDS. A replay running or
       paused part-way has the canvas cleared and half redrawn, so a card made
       then was a picture of the replay so far: Bloom, posted while it replayed,
       rested in the Gallery as an empty square and drew itself when tapped
       (the owner, after v326). Ending the replay puts the whole drawing back
       (stopPlayback), and every caller here is someone posting, saving or
       attaching it, which ends the watching anyway. Flip draws its card page
       on its own canvas (flip.js), so it never had this. */
    if (typeof playing !== 'undefined' && playing && typeof stopPlayback === 'function') stopPlayback();
    try {
      // At the drawing's own size, however big the canvas has grown (app.js);
      // the wrap's moment when one is chosen (wrapAt), for everything but a
      // draw-back's own hand and the drafts' list (`whole`), which shows the
      // drawing as it is.
      const moment = !own && !whole && momentPixels();
      const src = moment || drawingPixels();
      const w = src.width, h = src.height;
      const out = document.createElement('canvas');
      out.width = w; out.height = h;
      const octx = out.getContext('2d');
      octx.fillStyle = bgColor || '#0d0f14';
      octx.fillRect(0, 0, w, h);
      grainInto(octx, 'under', w, h);   // its paper (the papers, A; app.js)
      /* A FACE'S PHOTO IS A GUIDE (after v330, editor_face.js): its card is
         the lines on the paper, never the photo traced. */
      if (!window.SKRIBL_FACE) photoInto(octx, w, h, 1);
      /* DRAWING BACK (lib/drawback.js): her drawing under his lines, as the
         site posts the two, so the picture a draw-back rests on is both.
         `own`: his lines alone on her paper, the picture a draw-back kept
         as two hands rests on once hers is not shown (the Skribl site's
         two hands: social/drawback.py). */
      if (!own && window.SkriblDrawBack && window.SkriblDrawBack.paintUnder) window.SkriblDrawBack.paintUnder(octx, w);
      // ITS WATER (lib/watercolor.js, editor_draw.js): under the ink, dried
      // out as the drawing rests, or as it stood at the wrap's moment.
      if (typeof padWaterPicture === 'function') padWaterPicture(octx, w, h, moment ? wrapPoints() : 0);
      octx.drawImage(src, 0, 0, w, h);
      grainInto(octx, 'over', w, h);
      // ITS WRAPPING PAPER (lib/wrappaper.js; Wrap, step 2) over all of it,
      // as see-through as the artist said: what shows before Play.
      if (!own && !whole && window.SkriblWrapPaper) window.SkriblWrapPaper.over(out);
      return out;
    } catch (e) {
      return null;
    }
  }

  /* THE WRAP'S MOMENT, PAINTED: the canvas cleared to its base and the lines
     up to the moment laid on it, copied at the drawing's own size, then the
     whole drawing laid back, in one go, so nothing between is ever shown.
     Only when the base can be laid at once (baseReadyNow): a base still
     decoding would make both lays late, and the picture is then the finished
     drawing, as before Wrap. */
  /* THE BASE, DECODED BEFORE A MOMENT IS ASKED FOR (the owner, Dec 12, of
     Add to your post: the slider moved and the picture stayed the finished
     drawing, until Add, Edit and Add again). A moment is painted on the
     drawing's base (momentPixels), which is a picture even on a new drawing:
     its first stroke keeps what was on the canvas as one (beginRecording).
     It can be laid only once it is decoded (baseReadyNow), and nothing
     decoded it until a replay, an Undo or the drawing laid in again did, so
     a moment fell back to the finished drawing, on the sheet and on the
     post's card alike. The sheet decodes it as it opens and asks for its
     picture again when it lands (onOpen, above); a post and a wrap saved
     again wait for it before their card is made. Answers whether it had to
     decode one. */
  function baseDecoded() {
    if (baseReadyNow()) return Promise.resolve(false);
    const src = preRecordSnapshot, img = new Image();
    return new Promise((resolve) => {
      img.onload = () => { if (!baseReadyNow()) _baseImgCache = { src, img }; resolve(true); };
      img.onerror = () => resolve(false);
      img.src = src;
    });
  }

  function momentPixels() {
    const n = wrapPoints();
    if (!n || !baseReadyNow()) return null;
    let laid = false;
    clearAndRestore(() => { paintStrokesStatic(strokes.slice(0, n)); laid = true; });
    let out = null;
    if (laid) {
      const px = drawingPixels();
      out = document.createElement('canvas');
      out.width = px.width; out.height = px.height;
      out.getContext('2d').drawImage(px, 0, 0);
    }
    clearAndRestore(() => paintStrokesStatic(strokes));
    return out;
  }

  // The wrapping paper a post carries: { json, picture, drawing, tune } or
  // null (`drawing`: the recording one of the artist's own papers draws
  // itself from, Before Play; `tune`: the gift's tune, step 4, its stretch
  // alone: never its name or the song it came from). Never on a face (its
  // picture is the face) or a draw-back's own hand.
  function wrapPaperOut() {
    const WP = window.SkriblWrapPaper;
    if (!WP || !WP.on() || window.SKRIBL_FACE) return null;
    const px = drawingPixels(), picture = WP.picture(px.width, px.height);
    const t = WP.tune ? WP.tune() : null;
    return picture ? { json: WP.json(), picture, drawing: WP.recording ? WP.recording() : null,
                       tune: t && typeof t.data === 'string' ? t.data : null } : null;
  }

  // Saved drafts' list picture (lib/savedrafts.js) is the same flattening.
  window.skriblPreviewCanvas = function () { return buildPreviewCanvas(false, true); };
  function buildPreviewDataURL() {
    const out = wordsFlat() || buildPreviewCanvas();
    return out ? out.toDataURL('image/png') : null;
  }
  /* WHAT A POST SENDS IS A PICTURE OF WHAT IS IN FRONT (FUTURE.md 6az). Where
     its words are, they are on its card, its small one and its sharp one, as
     they are read: so they are there, written, wherever a post rests, is
     quoted or its link unfurls, and nothing that shows a picture has to know
     what a Bloob is. Over a drawing they are as the sheet has them, what is
     left of it under them (lib/postname.js front); alone, or where no name
     stands on them, on their own paper (lib/bloobside.js picture). Null where
     the drawing is in front. */
  function wordsFlat() {
    if (bloob.front() !== 'bloob') return null;
    const w = drawingPixels().width;
    return ui.front(w) || (window.SkriblSides ? window.SkriblSides.picture(w) : null);
  }

  // The card itself is composited by lib/postedcard.js — editors only, beside
  // lib/postedaudio.js, because a host's feed never posts. It moved out of here
  // when Flip needed one too: this
  // function was Pad-only, so every Flip post fell back to the static branded
  // og-card on its unfurl, in a feed's in-post poster and on the profile's
  // tiles. See that module's header.
  //
  // What stays HERE is the flattening — ground, photo with its fit/opacity/blur,
  // then the strokes — because that is the part that genuinely differs between
  // a Pad recording and a Flip animation, and the photo state it reads is this
  // editor's. The encoding is not passed in any more: the module encodes both
  // ways and keeps the smaller, because the content-based rule this used to
  // supply a hint for turned out to be wrong by 16x.
  /* The card and its small one, { full, small } (lib/postedcard.js
     buildPair), or null: what a post carries as `thumbnail` and
     `thumbnailSmall`. And beside them its sharp one, `large`
     (lib/postedcard.js sharp; the owner, Dec 13: "The resolution on the
     feed images is poor"), from the same flat: `thumbnailLarge`, which the
     feed rests on. Not for a face: it is shown a few dozen pixels wide. */
  function buildShareCardPair() {
    var PC = window.SkriblPostedCard;
    if (!PC || !PC.buildPair) {
      var only = buildShareCardDataURL();
      return only ? { full: only, small: null } : null;
    }
    var flat = wordsFlat() || buildPreviewCanvas(), pair = PC.buildPair(flat);
    if (pair && PC.sharp && !window.SKRIBL_FACE) pair.large = PC.sharp(flat);
    return pair;
  }

  function buildShareCardDataURL() {
    var PC = window.SkriblPostedCard;
    if (!PC || !PC.build) return null;
    return PC.build(wordsFlat() || buildPreviewCanvas());
  }

  // The song as a post would carry it: its stretch, its restart, its own file.
  let songTooBig = false;
  function postedSong() {
    return { currentAudioBuffer, trimStart, trimEnd, loopCrossfadeMs, cut: loopCutOnSilence, file: audioEl && audioEl._draftData };
  }

  /* EVERYTHING A PAYLOAD NEEDS BEFORE IT LEAVES THE BROWSER, in one place.
   *
   * Split out of submit() so COMPOSE MODE can reuse it exactly. A skribl the
   * host's composer attaches and a skribl Pad posts itself must be the same
   * bytes: same serialisation, same share-card thumbnail, same mono audio bake.
   * Two code paths preparing "the payload, but for posting" is precisely the
   * shape that produced BUG B below — a post-time step that silently stopped
   * running on one of the paths and looked identical in the metadata.
   *
   * Returns the payload, or null if the media is not ready (it says why).
   */
  async function buildPostPayload() {
    // Mirror saveDraft(): don't serialize while photo/music bytes are still
    // being read into base64, or the posted Skribl could omit them.
    if (mediaBusy > 0) {
      showToast('Preparing media — try again in a moment', submitBtn);
      return null;
    }
    // v211 (v210 review F2): decode is part of readiness. mediaBusy tracks the
    // FileReader; decodeAudioData is a separate promise, and in the gap the
    // crop below saw currentAudioBuffer null and silently shipped the full
    // song. Await the retained decode — it is normally already settled — so
    // the crop can never be skipped for a buffer that is merely late.
    if (window._skriblDecodePending) { try { await window._skriblDecodePending; } catch (e) {} }
    const payload = serializeSkribl();
    // A FACE CARRIES NO PHOTO (after v330, the owner's yes on Trace a photo):
    // in face mode a photo is a guide to trace (editor_face.js), and only the
    // lines are kept. Left out of the frames and the legacy mirror alike, as
    // its card leaves it out (buildPreviewCanvas), so it never leaves the
    // browser; the site that keeps the face drops one sent anyway.
    if (window.SKRIBL_FACE) {
      payload.photo = null;
      (payload.frames || []).forEach(function (f) { if (f) f.photo = null; });
    }
    const gallery = !!(publicInput && publicInput.checked);
    payload.title = (titleInput.value || '').trim() || 'Untitled Skribl';
    // ADDED TO A POST, the caption is the gallery's: it travels with the tick
    // and not without it, whatever the folded box still holds.
    payload.caption = window.SKRIBL_MODE === 'compose' && !gallery ? '' : (captionInput.value || '').trim();
    // THE PUBLIC CHOICE (v304). Sent only when the author ticked it. In
    // compose mode the box is rendered only when the host asked for the choice
    // (?gallery=1, "Show in the Skribls gallery") and keeps what the payload
    // says; otherwise the HOST's composer sets visibility on the body it
    // posts. Unticked, the key is left out — the server's "unlisted" default
    // is the one statement of what an unmarked post is, and repeating it here
    // would be a second copy to drift.
    if (gallery) payload.visibility = 'public';
    // Per-Skribl share card for link unfurls. Post-only (kept out of
    // serializeSkribl so drafts stay lean); the server serves it at
    // /s/<id>/card.png and drops it from the player GET envelope. Best-effort —
    // a null card just falls back to the static branded image server-side.
    // Its small one beside it (the speed check, Nov 29), for the tiles: the
    // server serves it at /s/<id>/poster?w=s, and the card where there is
    // none.
    await baseDecoded();   // a moment's card is laid on the base (baseDecoded, above)
    await bloob.ready();   // ...and its words' on how they are written, where they are in front
    const cards = buildShareCardPair();
    if (cards && cards.full) payload.thumbnail = cards.full;
    if (cards && cards.full && cards.small) payload.thumbnailSmall = cards.small;
    // And its sharp one (buildShareCardPair), which the server keeps beside
    // the post, never in the drawing, for the feed at rest: /s/<id>/poster?w=l.
    if (cards && cards.full && cards.large) payload.thumbnailLarge = cards.large;
    // ITS WRAPPING PAPER (Wrap, step 2): how see-through in the wrap, and the
    // paper alone at the drawing's shape beside it (`wrapPaper`), which the
    // server keeps beside the post and never in the drawing; one that draws
    // itself (step 3), its recording beside it (`wrapPaperDrawing`); and the
    // gift's tune (step 4), its stretch beside it (`wrapPaperTune`).
    const paper = bloob.front() === 'bloob' ? null : wrapPaperOut();
    if (paper) { payload.wrap = Object.assign({}, payload.wrap || {}, { paper: paper.json }); payload.wrapPaper = paper.picture; }
    if (paper && paper.drawing) payload.wrapPaperDrawing = paper.drawing;
    if (paper && paper.tune) payload.wrapPaperTune = paper.tune;
    /* DRAWING BACK, the second picture: his lines alone on her paper, for a
       host that keeps a draw-back as two hands (the Skribl site, behind its
       owner's switch: social/drawback.py), whose post's own drawing is his
       strokes alone. A host that joins the two keeps `thumbnail` and lets
       this go. */
    if (window.SkriblDrawBack && window.SkriblDrawBack.state && window.SkriblDrawBack.state()) {
      const PC = window.SkriblPostedCard;
      const ownFlat = PC ? buildPreviewCanvas(true) : null;
      const ownCard = PC && PC.build ? PC.build(ownFlat) : null;
      if (ownCard) payload.thumbnailOwn = ownCard;
      const ownSharp = ownCard && PC.sharp ? PC.sharp(ownFlat) : null;      // (...and sharp, as the two together are)
      if (ownSharp) payload.thumbnailOwnLarge = ownSharp;
      /* ...and the TILE: his lines cut close (lib/postedcard.js tile), what a
         host's card shows among the newest answers to her drawing (the
         Skribl site's answers line, social/posts.py). Flip sends the same. */
      const ownTile = PC && PC.tile && ownFlat ? PC.tile(ownFlat) : null;
      if (ownTile) payload.thumbnailTile = ownTile;
    }
    // Crop music down to just the loop for posting. Post-only — drafts keep the
    // full sample so they can be re-trimmed. The trimmed clip IS the loop, so
    // trimStart/trimEnd become 0..loopLen. Falls back to the full sample if the
    // decoded buffer isn't ready or encoding fails, so a post never breaks here.
    // BUG B (v210): this guarded on payload.music, which serializeSkribl() has
    // not produced since the v2 frame migration — the media lives in
    // frames[0].music. The condition was therefore never true on a v2 Pad post,
    // the crop never ran, and every shared post carried the FULL song with the
    // authored trim rather than the baked loop. Proven by byte count, not by
    // trimEnd: an uncropped payload keeps the authored trim, so the metadata
    // looks identical either way. Located through the shared accessor so no
    // further consumer has to know where a frame keeps its media.
    let media = window.SkriblPayload.currentFrameMedia(payload);
    // A track switched off stays in a draft and stays out of a post, as on
    // Flip: what the author last heard is what a viewer hears. The accessor's
    // `music` is read once, so it is asked again after the change.
    if (media.music && media.music.enabled === false) {
      media.setMusic(null);
      media = window.SkriblPayload.currentFrameMedia(payload);
    }
    if (media.music && media.music.data && !currentAudioBuffer) {
      // Decode failed (not merely late — we awaited it). Post the full sample
      // rather than fail the post, but SAY SO: this is how the size regression
      // would hide again.
      console.warn('skribl: music not decoded at post time — posting the full sample');
    }
    if (media.music && media.music.data && currentAudioBuffer) {
      const PA = window.SkriblPostedAudio, song = postedSong();
      let cropped = null;
      try {
        // A whole song is squeezed first (lib/postedaudio.js; begun as the
        // sheet opened, so it is most often there already).
        await PA.ready(song);
        cropped = PA.posted(song);
      } catch (e) {
        // Keep the full-sample media rather than failing the post, but say so:
        // a silent fallback here is how the size regression would hide again.
        console.warn('skribl: loop crop failed, posting the full sample', e);
      }
      // Nothing here can make this one small, and it is too big as it is: submit() says so.
      if (!cropped && PA.isLong(song) && !PA.small(media.music.data)) { songTooBig = true; return null; }
      // The clip IS the loop now, so trims collapse to 0..len and the crossfade
      // is already folded into the samples. (Not made: the song as it is, with
      // its stretch said beside it.)
      const music = cropped ? { data: cropped.dataUrl, name: media.music.name, trimStart: 0, trimEnd: cropped.duration, crossfadeMs: 0 }
        : Object.assign({}, media.music);
      // A drawing that follows its music says where its lines go, and its
      // beat and its own marks as they fall in the clip, so an edit fits it
      // to the same ones; one under a whole song it does not follow, how long
      // the song is.
      const by = cropped ? trimStart : 0, follow = padFollowPosted(by, cropped ? cropped.duration : audioDuration);
      if (follow) music.follow = follow; else delete music.follow;
      if (cropped && follow && follow.at && musicTempo) music.tempo = Object.assign({}, musicTempo, { phase: musicTempo.phase - by });
      media.setMusic(music);
    }
    // ITS OWN WORDS (FUTURE.md 6az), where a post made here takes them: how they are written, who they are for, and whether they are in front.
    return bloob.into(payload);
  }

  /* A GIFT'S TUNE (Wrap, step 4; ?tune=1, the Add a tune layer,
     lib/drawpaper.js): "Use this tune" hands back the stretch of the song
     chosen in the music drawer, baked once as a post bakes its loop
     (lib/postedaudio.js: mono, at the song's own rate), without the loop's
     smooth restart or its cut on silence: a tune plays once, as the paper
     comes off, never round. With it, the song itself and where the stretch
     sits in it, so Change opens it again as it was. Nothing is posted, and
     nothing drawn here goes with it. */
  const TUNE_MAX = 4000000;   // skribl/wrapping.py MAX_TUNE_BYTES
  async function useTune() {
    if (mediaBusy > 0) { showToast('Preparing the song — try again in a moment', postBtn); return; }
    if (window._skriblDecodePending) { try { await window._skriblDecodePending; } catch (e) {} }
    if (!audioEl || !currentAudioBuffer) { showToast('Add a song first', postBtn); return; }
    let clip = null;
    try {
      clip = window.SkriblPostedAudio.buildPostedLoopWav({ currentAudioBuffer, trimStart, trimEnd,
                                                           loopCrossfadeMs: 0, cut: false });
    } catch (e) { clip = null; }
    if (!clip) { showToast('That song couldn’t be used. Try another.', postBtn); return; }
    if ((clip.dataUrl.length - clip.dataUrl.indexOf(',') - 1) * 3 / 4 > TUNE_MAX) {
      showToast('That’s too much song for a gift. Try a shorter stretch.', postBtn);
      return;
    }
    window.SkriblCompose.deliver({ tune: {
      data: clip.dataUrl, seconds: clip.duration, name: audioEl._fileName || '',
      song: audioEl._draftData || null, of: audioDuration, start: trimStart, end: trimEnd,
      tempo: musicTempo || null } }, null);
  }

  async function submit() {
    if (window.SKRIBL_TUNE) return useTune();
    if (window.SkriblRewrap) return saveRewrap();
    // TOO LONG FOR A POST, SAID BEFORE ANYTHING IS BUILT OR SENT (the Pad plan,
    // step 2). A drawing past the server's ceiling for a Pad frame
    // (lib/pointbudget.js mirrors it) used to upload every byte, about 11 MB
    // for two hours of drawing, and come back as "'frames[0].strokes' has too
    // many points". The counts are the payload's: captureCurrentFrame() copies
    // these two arrays. The server still decides; this only answers sooner.
    const B = window.SkriblPointBudget;
    if (B && !B.padFits(strokes.length, strokeGroups.length)) {
      if (!ui.isOpen()) ui.open();   // a paper is used without the sheet: it opens to say why
      ui.offerBackup(SkriblPostSheet.failure('long'));
      return;
    }
    ui.setState('sending');
    songTooBig = false;
    const payload = await buildPostPayload();
    if (!payload) {
      ui.setState('idle');
      if (songTooBig) { if (!ui.isOpen()) ui.open(); ui.refuse(SkriblPostSheet.failure('song')); }
      return;
    }
    // EDIT (lib/reedit.js, the Library's Edit): the drawing, built as a post
    // is, goes to the place it was posted, its link kept.
    if (window.SkriblReedit) return saveReedit(payload);
    // COMPOSE MODE HANDS THE PAYLOAD BACK AND PUBLISHES NOTHING. The host holds
    // it on their draft; the single POST happens when they post. Everything
    // above this line has already run, so what they attach is byte-for-byte
    // what Pad would have posted. See editor_compose.js.
    // The preview is built HERE because buildPreviewDataURL is local to this
    // file — a flat PNG of the finished drawing, so the host's composer can
    // show something the instant the overlay closes.
    // WHERE A HOST'S PEOPLE POST (lib/posttarget.js, a host's post_target on
    // Skribl's own page): its two ways answer for it, as a composer does.
    if (window.SkriblPostTarget && window.SkriblPostTarget.deliver(payload, buildPreviewDataURL())) return;
    if (window.SkriblCompose) {
      // ART (editor_compose.js, a host's offer): the host posts it and
      // answers, so the sheet stays as it is, Posting…, until it does.
      if (window.SkriblCompose.deliver(payload, buildPreviewDataURL())) return;
      // Put the sheet away and the button back to rest. The HOST closes its
      // overlay the moment it gets the payload, so nobody sees this — until
      // they press the pad icon again, which reopens the SAME iframe, and a
      // sheet left open is then sitting over the canvas they came back to
      // draw on. (Found exactly that way: the second edit could not draw.)
      ui.setState('idle');
      if (ui.isOpen()) ui.close();   // a paper is handed back without it (the Draw on it layer)
      return;
    }
    try {
      const res = await sendSkribl(payload);
      lastPostUrl = (res && res.url) || null;
      lastPostTitle = payload.title || '';   // what was posted, with the default applied; Share hands it on
      const localOnly = !!(res && res.local);
      // A LOCAL SAVE IS RECORDED TOO (SK-AUD-010), flagged so the tray shows it
      // as "on this device" with nothing to send. This used to record only a
      // real post, on the argument that a local save is not shareable — and an
      // unlisted 'skribl_post_*' blob is what lib/posted.js's orphan sweep
      // deletes under storage pressure, so "Saved on this device only" was
      // describing bytes the next full store would remove. The url stored is
      // the Pad's own path plus the hash, so the row opens from Flip's tray as
      // well as this one.
      if (localOnly && res && res.id && window.SkriblPosted) {
        window.SkriblPosted.add({
          id: res.id, kind: 'pad', pages: 1, local: true,
          url: location.pathname + location.search + res.url,
          title: (titleInput.value || '').trim(),
          caption: (captionInput.value || '').trim()
        });
        if (window._skriblPostedUI) window._skriblPostedUI.render();
      }
      if (!localOnly && pendingLocalId && window.SkriblPosted) {
        // Try again worked: the device-only copy from the first attempt is
        // superseded by the post, bytes and all.
        window.SkriblPosted.remove(pendingLocalId);
        pendingLocalId = null;
      }
      if (!localOnly && res && res.id && window.SkriblPosted) {
        const kept = window.SkriblPosted.add({
          id: res.id, url: res.url, kind: 'pad', pages: 1,
          title: (titleInput.value || '').trim(),
          caption: (captionInput.value || '').trim(),
          visibility: (publicInput && publicInput.checked && window.SKRIBL_MODE !== 'compose') ? 'public' : 'unlisted',
          // The create response carries the revocation capability exactly
          // once for an anonymous post. Stored here, and since v281 also
          // re-enterable through Your Skribls if the author kept a copy.
          tok: res.deleteToken || null,
          // The server's reading of the payload, not this client's guess.
          has_audio: typeof res.hasAudio === 'boolean' ? res.hasAudio : null
        });
        if (window._skriblPostedUI) window._skriblPostedUI.render();
        // THE RETURN VALUE IS CHECKED NOW. It was discarded until v280, so a
        // browser that could not write left the post live and its only
        // revocation key gone, with this same code path reporting success two
        // lines later. When the store cannot hold the key, the user is the
        // only remaining custodian and gets the chance to be one.
        if (kept && !kept.durable && kept.key && window.SkriblRecoveryKey) {
          window.SkriblRecoveryKey.present({ key: kept.key, url: res.url });
        }
      }
      // The title and caption are NOT cleared: they stay in their fields as
      // the record of what was just posted, and are still there for the next
      // post of the same drawing. Wiping them read as losing them.
      ui.setState('success');
      // A posted (or locally-saved) Skribl is finished, so drop the crash-recovery
      // autosave — otherwise returning to the editor (e.g. via "Make your own
      // Skribl") offers to restore the drawing you just posted. Recovery turns
      // back on by itself as soon as you start a new drawing (scheduleAutosave).
      if (window.SkriblOtherTab) window.SkriblOtherTab.done();   // another tab showing it need not keep it too
      if (typeof clearAutosave === 'function') clearAutosave();
      if (localOnly) {
        // Saved to this device only (no server, or a temporary server/network
        // failure). Be honest — this is NOT a shared post. v315 (SK312-008):
        // it said "Saved on this device only" under a button called Post, and
        // an outside audit pointed out that people scan outcomes rather than
        // read them. It now leads with what did NOT happen, is drawn as a
        // warning, and -- where a server exists -- keeps a way to finish the
        // job in the sheet: Try again posts the same drawing.
        // The shared words (lib/postsheet.js), with the Pad's own recovery in
        // them: a copy kept on this device. A build with no server says only
        // that, since there is nothing to try again.
        statusLabel.textContent = (res && res.why) ? SkriblPostSheet.failure(res.why, true)
          : 'Saved on this device. This page has no server to post to.';
        status.classList.add('error');
        showToast('Couldn\u2019t post \u2014 your drawing is still here', null);
        // A retry that still could not reach the server makes a new save; the
        // one it retried is dropped, so there is only ever one copy to find.
        if (pendingLocalId && res && pendingLocalId !== res.id && window.SkriblPosted) {
          window.SkriblPosted.remove(pendingLocalId);
          if (window._skriblPostedUI) window._skriblPostedUI.render();
        }
        pendingLocalId = null;
        if (res && res.retryable) {
          pendingLocalId = res.id;
          submitBtn.hidden = false;
          submitBtn.disabled = false;
          submitLabel.textContent = 'Try again';
        }
      }
      // A real post says so in the sheet's own Posted! band, whose card plays
      // what was sent (lib/postsheet.js); a toast peeked out above the sheet,
      // saying it twice.
      ui.result(lastPostUrl, lastPostTitle, { localOnly, payload,
                                              key: (!localOnly && res && res.deleteToken) || null });
    } catch (e) {
      ui.setState('error');
      if (e && e.message) statusLabel.textContent = e.message;
    }
  }

  // The Post button in the header opens the composer. In the Draw on it layer
  // it is "Use this paper" and hands the paper straight back: the editor's own
  // sheet shows it on the drawing the moment the layer goes, so this one
  // would only show it twice (the owner's A, Dec 3: one tap, not three).
  // Add a tune's "Use this tune" the same (useTune). Drawing back inside a
  // host's composer, Add hands the drawing straight back too (the owner's 2A,
  // Dec 11: lib/postsheet.js press).
  postBtn.addEventListener('click', (window.SKRIBL_PAPER || window.SKRIBL_TUNE) ? () => submit() : ui.press);

  /* WRAP IT AGAIN (lib/rewrap.js): the posted drawing laid on the Pad and the
     sheet opened wrap-only; Save sends the wrap and the pictures a post would
     carry (buildShareCardPair, the moment's when there is one). */
  async function saveRewrap() {
    ui.rewrapSaving(true);
    await baseDecoded();
    const n = wrapPoints(), paper = wrapPaperOut();
    const wrap = Object.assign({}, n ? { at: n } : {}, paper ? { paper: paper.json } : {});
    const why = await SkriblRewrap.save(Object.keys(wrap).length ? wrap : null, buildShareCardPair(), paper && paper.picture, paper && paper.drawing,
                                        paper && paper.tune);
    if (why) { ui.rewrapSaving(false, why); return; }
    ui.rewrapDone();
    showToast('Wrapped. That\u2019s what everyone sees now.');
    setTimeout(SkriblRewrap.back, 900);
  }
  /* EDIT (lib/reedit.js): the posted drawing laid on the Pad with every line,
     Undo reaching them (padUndoAfterLoad), the sheet a change (ui.edit).
     Saved, the toast says the link is the same, and the page goes back. */
  async function saveReedit(payload) {
    const why = await SkriblReedit.save(payload);
    if (why) { ui.setState('error'); ui.refuse(why); return; }
    ui.setState('idle');
    if (ui.isOpen()) ui.close();
    showToast('Saved. Its link is the same, and shows it as it is now.');
    setTimeout(SkriblReedit.back, 900);
  }
  if (window.SkriblReedit) {
    SkriblReedit.start({
      load: (d) => { loadSkribl(d, 'Your drawing, to change'); if (window.padUndoAfterLoad) window.padUndoAfterLoad(); },
      ready: (title, caption) => ui.edit({ title, caption }),
      toast: showToast });
  }
  if (window.SkriblRewrap) {
    // The sheet opens on the drawing whole: a long drawing is laid in slices
    // (padPaint), and its base may still be decoding, so it waits for the base
    // and lays the lines at once (paintStrokesStatic), which ends the slices.
    const opened = (title) => {
      if (!baseReadyNow()) { setTimeout(() => opened(title), 50); return; }
      clearAndRestore(() => paintStrokesStatic(strokes));
      ui.rewrap(title);
    };
    SkriblRewrap.start({ load: (d) => loadSkribl(d, 'Your post, to wrap again'), open: opened, toast: showToast });
  }
})();

