/* The skribl NAME drawer — a title for the drawing, shared by Pad and Flip.
 *
 * WHY THIS IS A LIB. Both editors serialize a `.skribl` and both offered no
 * name for it: the Pad defaulted every draft to "Untitled Skribl" and Flip
 * named its download by the DATE, so two saves the same day collided as
 * "…date.skribl" and "…date (1).skribl". The two surfaces diverged on the same
 * missing feature — exactly the class of bug this project keeps paying for — so
 * the fix is one module both include, not two copies.
 *
 * WHERE NAMING LIVES. It opens from the ⋯ overflow menu ("Name this skribl"),
 * which drops the title strip down from the header (same grid-rows animation as
 * the Tune drawer). An earlier build hung a persistent name tab off the header's
 * lower edge; on the canvas it read as obtrusive, so naming moved into the menu
 * where the app's other document actions already live. The menu row's sub-label
 * echoes the current name so you can see it without opening the drawer.
 *
 * WHAT IT EXPOSES.
 *
 *   window.SkriblName.get()          -> the typed title, or an auto-filled
 *                                        default (name + creation time) when
 *                                        blank, so a save is never nameless.
 *   window.SkriblName.set(title)     -> push a loaded draft's title back in.
 *   window.SkriblName.filename(t)    -> a filesystem-safe "<slug>.skribl" for
 *                                        the download (no spaces/·/: to trip up
 *                                        Windows or a shell).
 *   window.SkriblName.open(opts?)    -> drop the title drawer. opts.onConfirm is
 *                                        run when the drawer's button/Enter is
 *                                        pressed (Save draft routes its save
 *                                        through here, so a draft is named as it
 *                                        is saved); opts.label sets that button's
 *                                        text ("Done" for a plain rename).
 *
 * The default is computed ONCE, so the name is stable while you edit. The menu
 * row is editor-only; the player template has no #nameItem, so init() no-ops.
 */
(function () {
  'use strict';

  // Computed FRESH at save time (get/filename), not cached: two blank saves a
  // minute apart then get distinct names. It is deliberately NOT shown in the
  // resting menu row — a live timestamp there renders differently between two
  // frames and makes any pixel comparison of the editor flaky (verify_cssplit).
  // The row shows a static "Untitled"; the auto-name surfaces as the placeholder.
  function computeDefault() {
    try {
      var d = new Date();
      var day = d.toLocaleDateString(undefined, { month: 'short', day: 'numeric' });
      var tm = d.toLocaleTimeString(undefined, { hour: 'numeric', minute: '2-digit' });
      // The page's word for what you make (brand.py page_words): "Skribl"
      // on Skribl's own, "Drawing" ("Flip" in Flip) where a host names the app;
      // and words with nothing drawn behind them are a Bloob on either.
      var words = typeof bloob !== 'undefined' && bloob.alone && bloob.alone();
      return (words ? 'Bloob' : (window.SKRIBL_WORDS || {}).Piece || 'Skribl') + ' · ' + day + ' ' + tm;
    } catch (e) { return (window.SKRIBL_WORDS || {}).untitled || 'Untitled Skribl'; }
  }
  var sub = null;   // the menu row's sub-label (#nameItemSub)

  function inputEl() { return document.getElementById('skriblName'); }

  function syncLabel() {
    var el = inputEl();
    if (!el || !sub) return;
    var v = el.value.trim();
    // Static when blank — deterministic to render. The auto-name lives on save.
    sub.textContent = v || 'Untitled';
    sub.classList.toggle('empty', !v);
  }

  var API = {
    get: function () {
      var el = inputEl();
      var v = el && el.value ? el.value.trim() : '';
      return v || computeDefault();
    },
    set: function (t) {
      var el = inputEl();
      if (el && typeof t === 'string') { el.value = t; syncLabel(); }
    },
    /* A NEW SKRIBL IS A NEW TITLE (v317). The owner: "When you start a new
       skribl it should change title, not leave the last title." New Skribl
       cleared the drawing and kept its name, so the next save and every export
       carried the old one. reset() blanks the typed title -- get() then falls
       back to the fresh auto-name -- and the export sheet's own field, which
       remembers a typed name on purpose, and hands back what it cleared so the
       editors' Undo can put it back with the drawing -- BOTH of them, through
       restore(): handing back only the title lost a typed export name for good
       (v317 review). */
    reset: function () {
      var el = inputEl(), exp = document.getElementById('exportName');
      var prev = { title: el ? el.value : '',
                   exportName: exp ? exp.value : '', dirty: !!(exp && exp._skriblDirty) };
      if (el) { el.value = ''; syncLabel(); }
      if (exp) { exp.value = ''; exp._skriblDirty = false; }
      return prev;
    },
    restore: function (prev) {
      if (!prev) return;
      if (typeof prev === 'string') { API.set(prev); return; }
      API.set(prev.title || '');
      var exp = document.getElementById('exportName');
      if (exp) { exp.value = prev.exportName || ''; exp._skriblDirty = !!prev.dirty; }
    },
    filename: function (t, ext) {
      var base = String(t || API.get()).toLowerCase()
        .replace(/[^a-z0-9]+/g, '-')   // spaces, ·, :, everything non-alnum -> -
        .replace(/^-+|-+$/g, '')       // trim leading/trailing -
        .slice(0, 60);
      // 'skribl' both as the extension default and as the base fallback: an
      // untitled draft is skribl.skribl, which is odd-looking and correct.
      return (base || 'skribl') + '.' + (ext || 'skribl');
    },

    /* ---- THE EXPORT SHEET'S NAME FIELD -----------------------------------
     * Every media export used to be a hardcoded literal — skribl.gif,
     * skribl.png, skribl.mp4, skribl-flip.gif — so exporting the same drawing
     * twice produced "skribl.gif" and "skribl (1).gif" with nothing to tell
     * them apart, and titling the drawing changed none of it.
     *
     * The field is seeded from the title and edited independently: naming an
     * export is not renaming the drawing, so typing here never writes back.
     * `dirty` is what protects that edit — once the author has typed, reopening
     * the sheet stops overwriting them.
     */
    exportBase: function () {
      var el = document.getElementById('exportName');
      var typed = el && el.value ? el.value.trim() : '';
      return typed || API.get();
    },

    /* The one place an export filename is built, for both editors. `suffix` is
     * for Flip's single-frame PNG, which is the one export that names a part of
     * the piece rather than the piece: "lighthouse-frame-3.png". */
    exportName: function (ext, suffix) {
      return API.filename(API.exportBase() + (suffix || ''), ext);
    },

    /* Called by whichever editor is opening the sheet.
     *
     * SEEDS THE TYPED TITLE ONLY — NEVER THE AUTO-NAME. get() falls back to a
     * live timestamp, and writing that into a visible field puts a clock into
     * the export sheet. The note at the top of this file already says what that
     * costs: "a live timestamp there renders differently between two frames and
     * makes any pixel comparison of the editor flaky (verify_cssplit)". The
     * first version of this function did it anyway and made editor-export
     * intermittently red — the bbox moved by a pixel between runs, which is the
     * tell.
     *
     * So an unnamed drawing leaves the field EMPTY behind its static
     * placeholder, and exportName() still falls through to get() at export
     * time: the file is named skribl-sep-5-2-36-pm.gif exactly as before, and
     * nothing time-varying is ever rendered. */
    seedExport: function () {
      var el = document.getElementById('exportName');
      if (!el || el._skriblDirty) return;
      var typed = inputEl();
      el.value = (typed && typed.value) ? typed.value.trim() : '';
    },
    // IS THIS THE DATE NAME, not one a person chose? A drawing's file keeps its
    // date name as its title, and opening it puts that in the field as if it
    // were typed; the first Save asks for a name only while it is one of these
    // (lib/savedrafts.js). The shape of computeDefault() in any locale: "Skribl ·",
    // a date, and a time; or "Drawing ·", "Flip ·", where a host names the app
    // (and "Bloob ·", of words alone)
    // (page_words), so a drawing named on either keeps its date name a date name.
    isAuto: function (t) {
      return typeof t === 'string' && /^(Skribl|Drawing|Flip|Bloob) \u00b7 .+\d{1,2}[:.]\d{2}(\s?[AaPp]\.?\s?[Mm]\.?)?$/.test(t.trim());
    },
    // opts = { onConfirm?, label? }. onConfirm runs when the drawer is confirmed
    // (Save draft passes its save here so the file is named as it is saved);
    // label sets the confirm button's text, defaulting to "Done" for a rename.
    open: function (opts) { API._open(opts || {}); }
  };

  // Close whichever overflow menu is open, so the drawer isn't hidden behind it.
  // Pad's menu is driven by editor_menu.js (global closeMenu); Flip's #moreMenu
  // is a plain hidden panel toggled by flip.js.
  function closeAnyMenu() {
    if (typeof window.closeMenu === 'function') { try { window.closeMenu(true); } catch (e) {} }
    var more = document.getElementById('moreMenu');
    if (more && !more.hidden) {
      more.hidden = true;
      var mb = document.getElementById('moreBtn');
      if (mb) mb.setAttribute('aria-expanded', 'false');
    }
  }

  function init() {
    var item = document.getElementById('nameItem');
    var shell = document.getElementById('nameShell');
    var el = inputEl();
    var done = document.getElementById('nameDone');
    sub = document.getElementById('nameItemSub');
    if (!item || !shell || !el) return;   // no naming on this surface (player)

    var pending = null;   // a callback to run when the drawer is confirmed

    var focusTimer = null;
    function setOpen(open) {
      shell.classList.toggle('open', open);
      // HIDDEN MEANS UNREACHABLE (v292; outside review of v291, SK-AUD-004).
      // aria-hidden takes the drawer out of the accessibility tree and does
      // nothing to the tab order: closed, its input and Done were still Tab
      // stops. `inert` is the attribute that makes both true at once.
      shell.setAttribute('aria-hidden', String(!open));
      shell.inert = !open;
      clearTimeout(focusTimer);
      if (open) {
        // The date name it would have, as of now: written here and not as the page opens, where a browser's first word for
        // today cost a slow phone a twentieth of a second at every open, for a field nobody could see (FUTURE.md 18b).
        el.placeholder = computeDefault();
        // One drawer at a time: close Tune if it happens to be open.
        var ts = document.getElementById('tuneShell');
        if (ts && ts.classList.contains('open')) {
          ts.classList.remove('open'); ts.setAttribute('aria-hidden', 'true'); ts.inert = true;
          var tb = document.getElementById('tuneBtn');
          if (tb) { tb.classList.remove('open'); tb.setAttribute('aria-expanded', 'false'); }
        }
        // Held and cancelled on close, and it re-reads the state when it
        // fires: a dismissal inside 160ms used to have the input focused
        // AFTER the drawer had closed (SK-AUD-005).
        focusTimer = setTimeout(function () {
          focusTimer = null;
          if (!shell.classList.contains('open')) return;
          el.focus(); el.select();
        }, 160);
      }
    }
    API._setOpen = setOpen;

    // Open with an optional confirm callback + button label. Closes whatever
    // menu is open first, then drops the drawer.
    API._open = function (opts) {
      pending = typeof opts.onConfirm === 'function' ? opts.onConfirm : null;
      if (done) done.textContent = opts.label || 'Done';
      closeAnyMenu();
      setTimeout(function () { setOpen(true); }, 40);
    };

    // Confirm: run the pending action (e.g. the actual save), then close and
    // reset. get() already reflects the typed name, so the action sees it.
    function confirm() {
      var cb = pending;
      pending = null;
      if (done) done.textContent = 'Done';
      setOpen(false);
      if (cb) { try { cb(); } catch (e) {} }
    }
    // Cancel: close without running the pending action (Escape / click-away).
    function cancel() { pending = null; if (done) done.textContent = 'Done'; setOpen(false); }

    item.addEventListener('click', function (e) {
      e.preventDefault();
      e.stopPropagation();      // don't let the same click reach the outside-close
      API._open({});            // a plain rename: no callback, "Done" button
    });
    el.addEventListener('input', syncLabel);

    // The export field is a sibling of this drawer, not part of it: it lives in
    // the shared export sheet and is seeded from the title. Marking it dirty on
    // the first keystroke is what stops seedExport() overwriting a name the
    // author chose for this export.
    var exp = document.getElementById('exportName');
    if (exp) {
      exp.addEventListener('input', function () { exp._skriblDirty = true; });
    }
    el.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') { e.preventDefault(); confirm(); }
      else if (e.key === 'Escape') { cancel(); }
    });
    if (done) done.addEventListener('click', confirm);
    document.addEventListener('click', function (e) {
      if (shell.classList.contains('open') && !shell.contains(e.target)) cancel();
    });
    syncLabel();
  }

  API._setOpen = function () {};   // no-op until init wires the real one
  API._open = function () {};
  window.SkriblName = API;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
