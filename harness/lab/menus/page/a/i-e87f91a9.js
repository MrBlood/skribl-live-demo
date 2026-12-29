
window.SkriblBloobKeep = function (ed) {
  var GOES = true;
  var words = null, mine = false, comes = null, place = null, leans = null, up = false, due = 0, sent = true;
  var way = null, making = null;      
  function real(b) { return b && typeof b === 'object' && typeof b.text === 'string' && b.text.trim() ? b : null; }
  function said(b) { return JSON.stringify([b.text, b.look]); }
  function plus(b, more) { b = Object.assign({}, b, more); Object.keys(more).forEach(function (k) { if (more[k] === undefined) delete b[k]; }); return b; }
  function drafts() { return window.SkriblSavedDrafts; }
  function rests() {
    if (sent || (ed.busy && ed.busy()) || !drafts()) return;
    sent = true;
    drafts().keepSelf(true);
  }
  window.skriblSidesLate = function () { ed.say('Your Bloob didn\u2019t reach us. Check your connection and try again.'); };
  function changed(b) {
    words = b; ed.save();
    if (sent) { sent = false; if (drafts()) drafts().owe(); }
    if (!due) due = setTimeout(function () { due = 0; ed.soon(); }, 4000);
  }
  return {
    kept: function () { return words; },
    typed: function (b) { changed(b && (mine || comes || place) ? plus(b, { for: mine ? 'me' : undefined, comes: comes || undefined, place: place || undefined }) : b); },
    rests: rests,
    side: function (on) { up = on; if (!on) rests(); },
    laid: function (b, open) {
      words = real(b);
      mine = !!words && !!words.for && words.for !== 'all'; comes = words && words.comes || null; place = words && words.place || null; leans = null;
      way = words && words.as ? { of: said(words), as: words.as } : null;
      if (words && words.as) words = plus(words, { as: undefined });
      var to = words && open && ed.blank() ? 'bloob' : 'skribl';
      if (window.SkriblSides) { SkriblSides.put(words); SkriblSides.turn(to); } else if (window.skriblSide) skriblSide(to, true);
    },
    real: real,
    said: function (slot) { return !words ? {} : slot && up ? { bloob: words, side: 'bloob' } : { bloob: words }; },
    always: function (d) { if (!d.bloob) d.bloob = null; return d; },
    small: function () { return words && ed.blank() && window.SkriblSides ? SkriblSides.picture(640) : null; },
    again: function (left) {
      var q = location.search;
      if (words && window.skriblSide && (/[?&]draft=/.test(q) ? ed.blank() : left === 'bloob' && !/[?&](post|text)=/.test(q))) skriblSide('bloob', true);
    },
    goes: GOES,
    who: function () { return mine ? 'me' : 'all'; },
    choose: function (to) {
      mine = to === 'me';
      if (words) { changed(plus(words, { for: mine ? 'me' : undefined })); rests(); }
    },
    place: function () { return place; },
    put: function (at) { place = at; if (words) { changed(plus(words, { place: at || undefined })); rests(); } },
    lean: function (at) { leans = at; },
    comes: function () { return comes || 'ink'; },
    come: function (to) {
      comes = to === 'ink' ? null : to;
      if (words) { changed(plus(words, { comes: comes || undefined })); rests(); }
    },
    ready: function () {
      if (!GOES || !words) return Promise.resolve();
      if (making) return making;
      var b = words, late = new Promise(function (ok) { setTimeout(ok, 5000); });
      making = Promise.race([late, (window.SkriblSides ? Promise.resolve(SkriblSides) : skriblLoadSides()).then(function (S) { return S.writing(); })
        .then(function (as) { if (as) way = { of: said(b), as: as }; })])
        .catch(function (e) { console.error('[skribl] how the words are written could not be made: ' + (e && e.message)); })
        .then(function () { making = null; });
      return making;
    },
    written: function () { return words && way && way.of === said(words) ? way.as : null; },
    into: function (p) {
      if (GOES) p.bloob = words ? Object.assign({ v: 1, text: words.text, look: words.look, for: this.who() }, comes ? { comes: comes } : {}, place || leans ? { place: place || leans } : {}, this.written() ? { as: way.as } : {}) : null;
      return p;
    },
    stays: function () { return !!words && !GOES; }
  };
};
