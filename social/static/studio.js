/* THE STUDIO'S EASEL (studio.html; the owner's C, Dec 12): the piece last
 * saved, played by Skribl's own in-post player from its own drawing, as the
 * composer plays a draft (SkriblInline.attach: the same player, a payload with
 * no id). Its drawing comes from Skribl's own drafts address (yours alone,
 * signed in), once; until it is here the easel shows the piece's own small
 * picture (studio.html, .st-board::before), in the shape the player will give
 * it, so nothing moves when it plays. A drawing that cannot be read leaves the
 * picture, and Keep drawing is still there. */
(function () {
  'use strict';
  /* RELEASED'S LOAD MORE (the one Studio's shelf, the owner's "Yes", Dec 13):
   * everything you put out, newest first, a page at a time (studio.py
   * /studio/more): its tiles, each with its eye (eye.js listens on the whole
   * page, so a new one's eye works as it lands), put after the last. */
  var more = document.querySelector('[data-studio-more]');
  var wall = document.querySelector('[data-studio-released]');
  if (more && wall && window.fetch) {
    more.addEventListener('click', function () {
      var next = more.getAttribute('data-next');
      if (!next || more.disabled) return;
      more.disabled = true;
      fetch(more.getAttribute('data-studio-more') + '?before=' + encodeURIComponent(next),
            { credentials: 'same-origin', headers: { Accept: 'application/json' } })
        .then(function (r) { return r.ok ? r.json() : null; })
        .then(function (j) {
          more.disabled = false;
          if (!j) return;
          wall.insertAdjacentHTML('beforeend', j.html || '');
          if (j.next) more.setAttribute('data-next', j.next);
          else more.remove();
        })
        .catch(function () { more.disabled = false; });
    });
  }

  var easel = document.querySelector('[data-studio-easel]');
  var box = document.getElementById('studioEasel');
  var api = easel ? easel.getAttribute('data-draft-api') : null;
  if (!easel || !box || !api || !window.fetch) return;
  function play(d) {
    var payload = d && d.payload;
    if (typeof payload === 'string') {
      try { payload = JSON.parse(payload); } catch (e) { payload = null; }
    }
    if (!payload || typeof payload !== 'object' || !window.SkriblInline) return;
    /* WHAT IT SAYS ON ITS PILL, as a post's does ("drawn in 4 min"; a Flip,
     * its pages): the line a post's listing hands the player, worked out
     * here from the drawing by the replay line's own measure. */
    var frames = Array.isArray(payload.frames) ? payload.frames : [];
    var RL = window.SkriblReplayLine;
    var line = null;
    if (frames.length > 1) line = { pages: frames.length };
    else if (frames.length === 1 && RL && RL.drawnMs && Array.isArray(frames[0].strokes)) {
      var drawn = RL.drawnMs(frames[0].strokes);
      if (drawn > 0) line = { drawn: drawn };
    }
    /* OVER HOW LONG IT WAS MADE (the sittings, from the draft's own line,
     * which the server keeps: studio.py `told`): "drawn in 4 hr 12 min, over
     * 3 weeks", as a post's pill says it. */
    var told = null;
    try { told = JSON.parse(easel.getAttribute('data-told') || 'null'); } catch (e) { told = null; }
    if (line && line.drawn && told && told.over > 0) line.over = told.over;
    if (line) box.setAttribute('data-skribl-line', JSON.stringify(line));
    /* ITS OWN PAPER TO ITS EDGE: the drawing's ground, as a post's box takes
     * its from what Skribl says of it (social.js, --plate-ground). */
    var bg = frames[0] && frames[0].background && frames[0].background.color;
    if (typeof bg === 'string' && /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/i.test(bg)) box.parentNode.style.setProperty('--plate-ground', bg.toLowerCase());
    if (window.SkriblInline.attach(box, payload)) easel.classList.add('is-playing-ready');
  }
  fetch(api, { credentials: 'same-origin', headers: { Accept: 'application/json' } })
    .then(function (r) { return r.ok ? r.json() : null; })
    .then(play)
    .catch(function () {});
})();

/* THE PLAYER (the one Studio, the owner's "Yes" to the player, Dec 13: "I'm
 * worried about the player. If on a phone there's a lot of scrolling, on
 * desktop it sits next to the list. How can we make it more friendly on
 * phone?"). Each released piece's own player and words come from the site
 * (studio.py /studio/piece: the player its own page plays, with its line).
 *
 * ON A PHONE the piece grows out of the tile you tapped into a sheet of the
 * site's own paper and plays there, the finished picture held in its box until
 * the drawing has begun to draw itself, then faded away; swipe sideways and the
 * next on the shelf slides in and draws itself; swipe down, tap the grip, or
 * Escape, and it shrinks back into its own tile, the shelf brought to it first
 * if it has moved out of sight, so you never lose your place.
 *
 * ON A DESK (900px and over, with something on the easel) it plays on the
 * stage beside the shelf, where the easel stands, as the Library's player does;
 * its tile says "Playing now", the arrow keys step through the shelf, and
 * "Back to your work in progress" brings the easel back.
 *
 * Reduce Motion: nothing grows, slides or shrinks; it fades in where it lands
 * and out where it was. */
(function () {
  'use strict';
  var doc = document;
  var wall = doc.querySelector('[data-studio-released]');
  var base = wall && wall.getAttribute('data-studio-piece');
  if (!wall || !base || !window.fetch) return;
  var page = doc.querySelector('.st-page');
  var easel = doc.querySelector('[data-studio-easel]');
  var desk = window.matchMedia('(min-width: 900px)');
  var still = window.matchMedia('(prefers-reduced-motion: reduce)');
  var EASE = 'cubic-bezier(0.2, 0.8, 0.2, 1)';
  var WORDS = {};
  Array.prototype.forEach.call(doc.querySelectorAll('[data-studio-words] [data-word]'), function (w) {
    WORDS[w.getAttribute('data-word')] = w.textContent;
  });
  var cache = {};
  var layer = null, cur = null, busy = false, easelKids = null;

  function wait(ms) { return new Promise(function (r) { setTimeout(r, ms); }); }
  function frame() { return new Promise(function (r) { requestAnimationFrame(function () { r(); }); }); }
  function tiles() { return Array.prototype.slice.call(wall.querySelectorAll('a.st-out[data-piece]')); }
  function rectOf(el) { var r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; }
  function say(word, url) {
    var t = (WORDS[word] || '').replace('{url}', url || '');
    if (t && window.SocialToast) window.SocialToast.rise(t);
  }

  function fetchPiece(key) {
    if (cache[key]) return Promise.resolve(cache[key]);
    var k = key.split(':');
    return fetch(base.replace('__K__', k[0]).replace('__I__', encodeURIComponent(k[1])),
                 { credentials: 'same-origin', headers: { Accept: 'application/json' } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (j) { if (j && j.html) cache[key] = j; return j && j.html ? j : null; })
      .catch(function () { return null; });
  }
  function pieceEl(j) {
    var box = doc.createElement('div');
    box.innerHTML = j.html;
    return box.firstElementChild;
  }
  /* Its player put on its box at once (the line says how long it took from
   * the first paint), and played once the drawing has landed. */
  function mountIn(el) {
    if (!el.__player) el.__player = (window.SkriblInline && window.SkriblInline.mount(el) || [])[0] || null;
    return el.__player;
  }
  function playIn(el) {
    var p = mountIn(el);
    if (!p) return Promise.resolve(null);
    p.play();
    return new Promise(function (done) {
      var n = 0;
      (function check() {
        var s = p.state();
        if ((s.loaded && s.state === 'playing') || s.failed || ++n > 120) done(p); else setTimeout(check, 40);
      })();
    });
  }

  /* The tile's own picture: its plate, as the tile crops its card. */
  function plateOf(a) { return a.querySelector('.gal-plate'); }
  function groundOf(a) { var g = a.querySelector('.gal-pic'); return g ? getComputedStyle(g).getPropertyValue('--plate-ground') : ''; }
  function picture(a, cls) {
    var plate = plateOf(a), img = plate && plate.querySelector('img');
    var el = doc.createElement('div');
    el.className = cls;
    el.setAttribute('style', plate ? plate.getAttribute('style') || '' : '');
    var g = groundOf(a);
    if (g) el.style.setProperty('--plate-ground', g);
    if (img) el.innerHTML = '<img alt="" src="' + img.getAttribute('src') + '">';
    return el;
  }
  function flyer(a, from) {
    var f = picture(a, 'st-fly');
    f.style.width = from.w + 'px';
    f.style.height = from.h + 'px';
    f.style.transform = 'translate(' + from.x + 'px,' + from.y + 'px)';
    doc.body.appendChild(f);
    /* ITS START, WORKED OUT BEFORE IT IS TOLD WHERE TO GO: a picture just put on
     * the page has no style until the browser works one out, and one first worked
     * out with its end already set has nothing to glide from, so it lands in one
     * frame. The shrink did, on every phone, since it was built (Dec 13: filmed
     * frame by frame; verify_studio 14 reads its box on every frame, which works
     * the style out, so it never saw it). */
    f.getBoundingClientRect();
    return f;
  }
  function flyTo(f, from, to, ms) {
    f.style.transition = 'transform ' + ms + 'ms ' + EASE;
    f.style.transform = 'translate(' + to.x + 'px,' + to.y + 'px) scale(' + to.w / from.w + ',' + to.h / from.h + ')';
    return wait(ms + 20);
  }
  /* The finished drawing, held in the player's box until it has begun to draw
   * itself, then faded away: never a blink to blank paper, never the ▶ between. */
  function holdStill(panel, a) {
    var box = panel.querySelector('.skribl-inline');
    if (!box) return null;
    var c = picture(a, 'st-still');
    box.appendChild(c);
    return c;
  }
  function letGo(c) {
    if (!c) return Promise.resolve();
    return frame().then(frame).then(function () { c.style.opacity = '0'; return wait(420); }).then(function () { c.remove(); });
  }

  /* ---- ON A PHONE: the sheet ------------------------------------------- */
  function panelFor(j) {
    var panel = doc.createElement('div');
    panel.className = 'st-view-panel';
    panel.appendChild(pieceEl(j));
    return panel;
  }
  function open(a) {
    if (busy || layer) return;
    busy = true;
    fetchPiece(a.getAttribute('data-piece')).then(function (j) {
      if (!j) { busy = false; say('gone'); return; }
      cur = a;
      layer = doc.createElement('div');
      layer.className = 'st-view';
      layer.innerHTML = '<div class="st-view-scrim"></div><div class="st-view-sheet" role="dialog" aria-modal="true" tabindex="-1">' +
        '<div class="make-grip" aria-hidden="true"></div><div class="st-view-track"></div></div>';
      var sheet = layer.querySelector('.st-view-sheet');
      sheet.setAttribute('aria-label', j.title);
      var panel = panelFor(j);
      panel.classList.add('is-flying');
      layer.querySelector('.st-view-track').appendChild(panel);
      doc.body.appendChild(layer);
      doc.documentElement.style.overflow = 'hidden';   // the shelf stays put under the sheet
      mountIn(panel);
      var c = holdStill(panel, a);
      wire(sheet);
      var landed = function () {
        panel.classList.remove('is-flying');
        panel.classList.add('is-landed');
        busy = false;
        sheet.focus({ preventScroll: true });
        return playIn(panel).then(function () { return letGo(c); });
      };
      if (still.matches) {
        frame().then(function () { layer.classList.add('is-open'); return landed(); });
        return;
      }
      var box = panel.querySelector('.skribl-inline'), plate = plateOf(a);
      var to = rectOf(box), from = plate ? rectOf(plate) : to;
      var f = flyer(a, from);
      a.classList.add('is-lifted');
      frame().then(function () {
        layer.classList.add('is-open');
        return flyTo(f, from, to, 420);
      }).then(function () {
        var go = landed();
        frame().then(function () { f.remove(); });
        return go;
      });
    });
  }
  function go(dir, dx) {
    if (busy || !layer || !cur) return;
    var list = tiles(), i = list.indexOf(cur), next = list[i + dir];
    var track = layer.querySelector('.st-view-track'), old = track.querySelector('.st-view-panel');
    if (!next) { old.style.transition = 'transform 0.3s ' + EASE; old.style.transform = ''; return; }
    busy = true;
    fetchPiece(next.getAttribute('data-piece')).then(function (j) {
      if (!j) { busy = false; old.style.transform = ''; say('gone'); return; }
      if (window.SkriblInline) window.SkriblInline.stopAll();
      var w = track.clientWidth, panel = panelFor(j);
      panel.classList.add('is-landed');
      if (!still.matches) panel.style.transform = 'translateX(' + (dir * w + (dx || 0)) + 'px)';
      else panel.style.opacity = '0';
      track.appendChild(panel);
      mountIn(panel);
      var c = holdStill(panel, next);
      layer.querySelector('.st-view-sheet').setAttribute('aria-label', j.title);
      frame().then(function () {
        if (still.matches) {
          panel.style.transition = old.style.transition = 'opacity 0.2s ease';
          panel.style.opacity = '1';
          old.style.opacity = '0';
          return wait(220);
        }
        panel.style.transition = old.style.transition = 'transform 0.34s ' + EASE;
        old.style.transform = 'translateX(' + (-dir * w) + 'px)';
        panel.style.transform = 'translateX(0)';
        return wait(360);
      }).then(function () {
        old.remove();
        panel.style.transition = panel.style.transform = '';
        cur.classList.remove('is-lifted');
        cur = next;
        if (!still.matches) cur.classList.add('is-lifted');
        busy = false;
        return playIn(panel).then(function () { return letGo(c); });
      });
    });
  }
  function close() {
    if (busy || !layer) return;
    busy = true;
    if (window.SkriblInline) window.SkriblInline.stopAll();
    var a = cur, panel = layer.querySelector('.st-view-panel'), box = panel && panel.querySelector('.skribl-inline');
    var done = function () {
      a.classList.remove('is-lifted');
      layer.remove();
      layer = null;
      busy = false;
      a.focus({ preventScroll: true });
    };
    /* the shelf brought to its tile, under the sheet, when it has moved out of sight */
    doc.documentElement.style.overflow = '';
    var to = rectOf(plateOf(a) || a);
    if (to.y < 60 || to.y + to.h > window.innerHeight - 80) {
      window.scrollBy({ top: to.y - window.innerHeight * 0.35, behavior: 'instant' });
      to = rectOf(plateOf(a) || a);
    }
    layer.classList.remove('is-open');
    if (panel) panel.classList.remove('is-landed');
    if (still.matches || !box) { wait(300).then(done); return; }
    var from = rectOf(box), f = flyer(a, from);
    box.style.visibility = 'hidden';
    flyTo(f, from, to, 380).then(function () {
      done();
      return frame();
    }).then(function () { f.remove(); });
  }
  /* The sheet follows the finger: sideways toward the next piece, down to go.
   * A swipe is not a tap: the drawing pauses on a tap (its player's own click),
   * so the one click a mouse makes after a swipe is not passed on to it. */
  function wire(sheet) {
    var x0 = 0, y0 = 0, axis = null, down = false;
    var eat = function (e) { e.stopPropagation(); e.preventDefault(); };
    sheet.addEventListener('pointerdown', function (e) {
      if (e.target.closest('.skribl-inline-line, .st-acts, button, a')) return;
      down = true; axis = null; x0 = e.clientX; y0 = e.clientY;
    });
    sheet.addEventListener('pointermove', function (e) {
      if (!down || busy) return;
      var dx = e.clientX - x0, dy = e.clientY - y0, panel = layer && layer.querySelector('.st-view-panel');
      if (!axis && Math.sqrt(dx * dx + dy * dy) > 8) axis = Math.abs(dx) > Math.abs(dy) ? 'x' : 'y';
      if (!panel || !axis || still.matches) return;
      panel.style.transition = '';
      if (axis === 'x') panel.style.transform = 'translateX(' + dx + 'px)';
      else if (dy > 0) {
        panel.style.transform = 'translateY(' + dy + 'px) scale(' + Math.max(0.8, 1 - dy / 1400) + ')';
        layer.querySelector('.st-view-scrim').style.opacity = String(Math.max(0.3, 1 - dy / 500));
      }
    });
    sheet.addEventListener('pointerup', function (e) {
      if (!down) return;
      down = false;
      var dx = e.clientX - x0, dy = e.clientY - y0;
      if (axis) {
        sheet.addEventListener('click', eat, { capture: true, once: true });
        setTimeout(function () { sheet.removeEventListener('click', eat, { capture: true }); }, 400);
      }
      if (axis === 'x' && Math.abs(dx) > 60) return go(dx < 0 ? 1 : -1, dx);
      if (axis === 'y' && dy > 90) return close();
      var panel = layer && layer.querySelector('.st-view-panel');
      if (panel) { panel.style.transition = 'transform 0.3s ' + EASE; panel.style.transform = ''; }
      var scrim = layer && layer.querySelector('.st-view-scrim');
      if (scrim) scrim.style.opacity = '';
    });
    sheet.addEventListener('pointercancel', function () { down = false; });
    sheet.querySelector('.make-grip').addEventListener('click', close);
  }

  /* ---- ON A DESK: the stage beside the shelf ------------------------------ */
  function mark(a) {
    tiles().forEach(function (t) {
      var w = t.querySelector('.ga-who');
      t.classList.toggle('is-playing', t === a);
      if (!w) return;
      if (t === a) { if (w.getAttribute('data-was') === null) w.setAttribute('data-was', w.textContent); w.textContent = 'Playing now'; }
      else if (w.getAttribute('data-was') !== null) { w.textContent = w.getAttribute('data-was'); w.removeAttribute('data-was'); }
    });
  }
  function turn(fill) {
    easel.classList.add('is-turning');
    return wait(still.matches ? 200 : 190).then(function () {
      if (window.SkriblInline) window.SkriblInline.stopAll();
      /* What comes onto the stage has its style worked out inside fill (a piece's
       * player put on, the easel's own focus handed back), under the turn, so it
       * fades in: put there with nothing working it out, it popped in (Dec 13).
       * verify_studio 14 asks both ways, without helping them. */
      fill();
      return frame();
    }).then(function () { easel.classList.remove('is-turning'); });
  }
  function stage(a) {
    if (busy) return;
    busy = true;
    fetchPiece(a.getAttribute('data-piece')).then(function (j) {
      if (!j) { busy = false; say('gone'); return; }
      var el = pieceEl(j), tpl = doc.querySelector('template[data-studio-back]');
      if (tpl) {
        var back = tpl.content.firstElementChild.cloneNode(true);
        back.addEventListener('click', home);
        el.querySelector('.st-words').appendChild(back);
      }
      var c = null;
      return turn(function () {
        if (!easelKids) { easelKids = doc.createDocumentFragment(); while (easel.firstChild) easelKids.appendChild(easel.firstChild); }
        else easel.textContent = '';
        easel.appendChild(el);
        /* Its finished picture held in its box until it has begun to draw itself,
         * as on a phone (its player put on first, as there): never a blink to
         * blank paper, never the ▶ between. */
        mountIn(el);
        c = holdStill(el, a);
        easel.setAttribute('aria-label', j.title);
        cur = a;
        mark(a);
      }).then(function () {
        busy = false;
        return playIn(el).then(function () { return letGo(c); });
      });
    });
  }
  function home() {
    if (busy || !easelKids) return;
    busy = true;
    turn(function () {
      easel.textContent = '';
      easel.appendChild(easelKids);
      easelKids = null;
      easel.removeAttribute('aria-label');
      mark(null);
      var c = cur;
      cur = null;
      if (c) c.focus({ preventScroll: true });
    }).then(function () { busy = false; });
  }

  doc.addEventListener('click', function (e) {
    var copy = e.target.closest && e.target.closest('[data-studio-copy]');
    if (copy) {
      var url = copy.getAttribute('data-studio-copy');
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(url).then(function () { say('copied'); }, function () { say('copy_by_hand', url); });
      } else say('copy_by_hand', url);
      return;
    }
    var a = e.target.closest && e.target.closest('[data-studio-released] a.st-out[data-piece]');
    if (!a || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if (desk.matches && easel && page && page.classList.contains('has-easel')) stage(a); else open(a);
  });
  doc.addEventListener('keydown', function (e) {
    if (layer && e.key === 'Escape') { e.preventDefault(); close(); return; }
    if (layer && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')) { e.preventDefault(); go(e.key === 'ArrowRight' ? 1 : -1); return; }
    if (!layer && easelKids && cur && (e.key === 'ArrowRight' || e.key === 'ArrowLeft')
        && !(e.target.closest && e.target.closest('input, textarea, select, .skribl-inline-line'))) {
      var list = tiles(), next = list[list.indexOf(cur) + (e.key === 'ArrowRight' ? 1 : -1)];
      if (next) { e.preventDefault(); stage(next); }
    }
  });
})();

/* THE ⋯ MENUS (the one Studio's third answer, the owner's "Yes", Dec 13).
 * A PIECE IN PROGRESS, on the easel and each tile: Save as a .skribl file (the
 * file the editors' Save as a file makes: its drawing, with its name, as the
 * Library's Drafts made one without opening it), Rename (Skribl's own
 * /api/drafts/<id>, its drawing left as it was), and Delete, which asks once.
 * A RELEASED PIECE, from its player: the post's own Edit (a post's; the
 * site's composer, as on its page), Share…, Hide from your Gallery or Show in
 * your Gallery (its tile's own eye does the telling, with Undo), and the
 * post's own Delete, last, which asks once. The site's own sheet
 * (SocialSheet) and its toast. */
(function () {
  'use strict';
  var doc = document;
  var workWrap = doc.getElementById('studioWorkSheet');
  var nameWrap = doc.getElementById('studioNameSheet');
  var pieceWrap = doc.getElementById('studioPieceSheet');
  if (!workWrap || !window.SocialSheet || !window.fetch) return;
  var WORDS = {};
  Array.prototype.forEach.call(doc.querySelectorAll('[data-studio-words] [data-word]'), function (w) {
    WORDS[w.getAttribute('data-word')] = w.textContent;
  });
  var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
  var siteToken = tokenMeta ? tokenMeta.getAttribute('content') : '';
  function toast(word) { if (WORDS[word] && window.SocialToast) window.SocialToast.rise(WORDS[word]); }
  // A DRAWING WITH NO NAME (item 15, the owner's yes, Dec 13): "Untitled
  // drawing", or "Untitled flip", as the Pad and Flip say it here; Skribl
  // keeps "Untitled Skribl" as the title of one, and that is what is saved.
  function untitled(kind) { return kind === 'flip' ? 'Untitled flip' : 'Untitled drawing'; }
  function say(el, text) { if (!el) return; el.textContent = text || ''; el.hidden = !text; }

  var work = window.SocialSheet(workWrap, { first: function () { return workWrap.querySelector('[data-work-act]'); } });
  var named = window.SocialSheet(nameWrap, { first: function () { return nameWrap.querySelector('[data-name-field]'); } });
  var pieceSheet = pieceWrap ? window.SocialSheet(pieceWrap, { first: function () { return pieceWrap.querySelector('[data-piece-act]:not([hidden])'); } }) : null;
  var draftBase = workWrap.getAttribute('data-draft-base');
  var listUrl = workWrap.getAttribute('data-skribl-list');
  var cur = null, opener = null, armed = false;

  /* Skribl's own check for a write: the token its cookie carries, asked for once if this page has none yet. */
  function skriblToken() {
    var read = function () { return decodeURIComponent((doc.cookie.match(/(?:^|; )skribl_csrf=([^;]+)/) || [])[1] || ''); };
    var t = read();
    if (t) return Promise.resolve(t);
    return fetch(listUrl + '?limit=1', { credentials: 'same-origin' }).then(read, read);
  }
  function draftUrl(id) { return draftBase.replace('__ID__', encodeURIComponent(id)); }
  function disarm(wrap, sel) {
    armed = false;
    var w = wrap && wrap.querySelector(sel);
    if (w) w.textContent = 'Delete';
  }

  /* ---- a piece in progress ---------------------------------------------- */
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-work-menu]');
    if (!b) return;
    e.preventDefault();
    cur = { id: b.getAttribute('data-draft'), kind: b.getAttribute('data-kind'), title: b.getAttribute('data-title') || untitled(b.getAttribute('data-kind')) };
    opener = b;
    workWrap.querySelector('[data-work-title]').textContent = cur.title;
    disarm(workWrap, '[data-work-delete-words]');
    say(workWrap.querySelector('[data-work-say]'), '');
    work.open(b);
  });

  function saveFile() {
    return fetch(draftUrl(cur.id), { credentials: 'same-origin', headers: { Accept: 'application/json' } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (rec) {
        var data = rec && rec.payload;
        if (typeof data === 'string') { try { data = JSON.parse(data); } catch (x) { data = null; } }
        if (!data || typeof data !== 'object') throw new Error(WORDS.failed);
        if ((data.frames || []).some(function (f) { return f && f.gen; })) throw new Error(WORDS.flip_file);
        var title = data.title || rec.title || cur.title;
        var file = data.title ? data : Object.assign({}, data, { title: title });
        // A plain download, as the editors' own (iPhone Safari named a JSON blob "name.skribl.json").
        var blob = new Blob([JSON.stringify(file)], { type: 'application/octet-stream' });
        var a = doc.createElement('a');
        a.href = URL.createObjectURL(blob);
        a.download = (title.replace(/[\\/:*?"<>|]+/g, ' ').replace(/\s+/g, ' ').trim() || untitled(cur.kind)) + '.skribl';
        doc.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000);
      });
  }
  function everyTitle(id, title) {
    Array.prototype.forEach.call(doc.querySelectorAll('[data-draft="' + id + '"]'), function (el) {
      if (el.hasAttribute('data-work-menu')) { el.setAttribute('data-title', title); el.setAttribute('aria-label', 'More for ' + title); }
      var t = el.querySelector && el.querySelector('.gal-title');
      if (t) t.textContent = title;
    });
    var easel = doc.querySelector('[data-studio-easel]');
    var dots = easel && easel.querySelector('[data-work-menu][data-draft="' + id + '"]');
    if (dots) easel.querySelector('.st-ttl').textContent = title;
  }
  workWrap.addEventListener('click', function (e) {
    var a = e.target.closest('[data-work-act]');
    if (!a || !cur) return;
    var act = a.getAttribute('data-work-act'), box = workWrap.querySelector('[data-work-say]');
    if (act !== 'delete') disarm(workWrap, '[data-work-delete-words]');
    if (act === 'file') {
      saveFile().then(function () { work.close(true); toast('saved_file'); }, function (x) { say(box, x && x.message ? x.message : WORDS.failed); });
    } else if (act === 'rename') {
      work.close(true);
      var field = nameWrap.querySelector('[data-name-field]');
      field.value = cur.title;
      say(nameWrap.querySelector('[data-name-say]'), '');
      setTimeout(function () { named.open(opener); field.select(); }, 320);
    } else if (act === 'delete') {
      if (!armed) { armed = true; a.querySelector('[data-work-delete-words]').textContent = WORDS.again; return; }
      armed = false;
      a.disabled = true;
      skriblToken().then(function (t) {
        return fetch(draftUrl(cur.id), { method: 'DELETE', credentials: 'same-origin', headers: { 'X-Skribl-CSRF': t } });
      }).then(function (r) {
        a.disabled = false;
        disarm(workWrap, '[data-work-delete-words]');
        if (!r.ok) { say(box, WORDS.failed); return; }
        work.close(true);
        var easel = doc.querySelector('[data-studio-easel]');
        if (easel && easel.querySelector('[data-work-menu][data-draft="' + cur.id + '"]')) { location.reload(); return; }
        var cell = doc.querySelector('[data-work-cell="' + cur.id + '"]');
        if (cell) cell.remove();
        toast('deleted');
      }, function () { a.disabled = false; say(box, WORDS.failed); });
    }
  });
  nameWrap.querySelector('[data-name-form]').addEventListener('submit', function (e) {
    e.preventDefault();
    // No name, or the words for none, is kept as Skribl keeps one with no name.
    var field = nameWrap.querySelector('[data-name-field]'), title = field.value.trim();
    if (!title || title === untitled(cur.kind)) title = 'Untitled Skribl';
    var box = nameWrap.querySelector('[data-name-say]');
    skriblToken().then(function (t) {
      return fetch(draftUrl(cur.id), { method: 'PATCH', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-Skribl-CSRF': t }, body: JSON.stringify({ title: title }) });
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) { return { ok: r.ok, j: j }; });
    }).then(function (got) {
      if (!got.ok) { say(box, (got.j && got.j.error) || WORDS.failed); return; }
      var t = (got.j && got.j.title) || title;
      if (t === 'Untitled Skribl') t = untitled(cur.kind);
      cur.title = t;
      everyTitle(cur.id, t);
      named.close(true);
      toast('renamed');
    }, function () { say(box, WORDS.failed); });
  });

  /* ---- a released piece, from its player ---------------------------------- */
  if (!pieceWrap || !pieceSheet) return;
  var piece = null;
  doc.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-piece-menu]');
    if (!b) return;
    e.preventDefault();
    piece = { key: b.getAttribute('data-piece'), title: b.getAttribute('data-title'), share: b.getAttribute('data-share'),
              del: b.getAttribute('data-del'), edit: b.getAttribute('data-edit'), hidden: b.hasAttribute('data-hidden'), el: b };
    pieceWrap.querySelector('[data-piece-title]').textContent = piece.title;
    pieceWrap.querySelector('[data-piece-act="edit"]').hidden = !piece.edit;
    pieceWrap.querySelector('[data-piece-act="hide"]').hidden = piece.hidden;
    pieceWrap.querySelector('[data-piece-act="show"]').hidden = !piece.hidden;
    disarm(pieceWrap, '[data-piece-delete-words]');
    say(pieceWrap.querySelector('[data-piece-say]'), '');
    pieceSheet.open(b);
  });
  function tileOf(key) { return doc.querySelector('[data-studio-released] a.st-out[data-piece="' + key + '"]'); }
  function closeViewer() {
    var g = doc.querySelector('.st-view .make-grip');
    if (g) g.click();
  }
  pieceWrap.addEventListener('click', function (e) {
    var a = e.target.closest('[data-piece-act]');
    if (!a || !piece) return;
    var act = a.getAttribute('data-piece-act'), box = pieceWrap.querySelector('[data-piece-say]');
    if (act !== 'delete') disarm(pieceWrap, '[data-piece-delete-words]');
    if (act === 'share') {
      pieceSheet.close(true);
      if (navigator.share) navigator.share({ url: piece.share }).catch(function () {});
      else if (navigator.clipboard) navigator.clipboard.writeText(piece.share).then(function () { toast('copied'); });
    } else if (act === 'hide' || act === 'show') {
      var tile = tileOf(piece.key), cell = tile && tile.closest('[data-eye-cell]'), eye = cell && cell.querySelector('[data-eye]');
      pieceSheet.close(true);
      if (eye) eye.click();
      piece.hidden = act === 'hide';
      piece.el.toggleAttribute('data-hidden', piece.hidden);
      var line = piece.el.closest('.st-piece') && piece.el.closest('.st-piece').querySelector('.st-line');
      if (line) line.textContent = line.textContent.replace(/ · (in your Gallery|not in your Gallery)$/, piece.hidden ? ' · not in your Gallery' : ' · in your Gallery');
    } else if (act === 'edit' && piece.edit && window.SocialComposer && window.SocialComposer.edit) {
      fetch(piece.edit, { credentials: 'same-origin', headers: { Accept: 'application/json' } })
        .then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (j) {
          if (!j || !j.ok) { say(box, WORDS.failed); return; }
          pieceSheet.close(true);
          closeViewer();
          window.SocialComposer.edit(j, tileOf(piece.key) || piece.el);
        }, function () { say(box, WORDS.failed); });
    } else if (act === 'delete' && piece.del) {
      if (!armed) { armed = true; a.querySelector('[data-piece-delete-words]').textContent = WORDS.again; return; }
      armed = false;
      a.disabled = true;
      fetch(piece.del, { method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': siteToken }, body: '{}' })
        .then(function (r) { return r.json().catch(function () { return {}; }); })
        .then(function (j) {
          a.disabled = false;
          disarm(pieceWrap, '[data-piece-delete-words]');
          if (!j || !j.ok) { say(box, (j && j.error) || WORDS.failed); return; }
          pieceSheet.close(true);
          closeViewer();
          var tile = tileOf(piece.key), cell = tile && (tile.closest('.gal-cell') || tile);
          if (doc.querySelector('[data-studio-easel] [data-piece-menu]')) { location.reload(); return; }
          setTimeout(function () { if (cell) cell.remove(); toast('deleted'); }, 450);
        }, function () { a.disabled = false; say(box, WORDS.failed); });
    }
  });
})();

/* WHAT SKRIBL'S OLD APP SENT ALONG (the bring sheet, studio.html; skribl/moving.py;
 * the owner's yes, Dec 13: the old icon's "Bring my drawings"). Asked once, as
 * the Studio opens with it: the address forgets the token at once, so a reload
 * asks nothing. Bring them into my Studio claims them (POST /studio/bring);
 * the sheet then says where they are and the one step left; Done, or closing
 * it after, shows them in the Studio (the page again). A token that ran out
 * says so where the button is, kindly. */
(function () {
  'use strict';
  var doc = document;
  var wrap = doc.getElementById('studioBringSheet');
  if (!wrap || !window.SocialSheet || !window.fetch) return;
  var W = wrap.dataset;
  var sheet = window.SocialSheet(wrap, { first: function () {
    return wrap.querySelector('[data-bring-go]') || wrap.querySelector('.btn[data-make-close]'); } });
  var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
  var siteToken = tokenMeta ? tokenMeta.getAttribute('content') : '';
  var go = wrap.querySelector('[data-bring-go]');
  var say = wrap.querySelector('[data-bring-say]');
  var claimed = false;
  function fill(t, n) { return String(t).replace('{n}', n); }
  try {
    var u = new URL(window.location.href);
    if (u.searchParams.has('bring')) {
      u.searchParams.delete('bring');
      window.history.replaceState(window.history.state, '', u.pathname + u.search + u.hash);
    }
  } catch (e) { /* an old browser keeps the address */ }

  if (go) go.addEventListener('click', function () {
    var was = go.textContent;
    go.disabled = true;
    go.textContent = W.wordBusy;
    say.hidden = true;
    fetch(W.bringUrl, { method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': siteToken },
      body: JSON.stringify({ token: W.token }) })
      .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) { return [r, j]; }); })
      .then(function (rj) {
        var r = rj[0], j = rj[1];
        if (r.status === 410) throw new Error('gone');
        if (!r.ok || !j.ok) throw new Error('no');
        claimed = true;
        var a = j.posts ? (j.posts === 1 ? W.donePostsOne : fill(W.donePosts, j.posts)) : '';
        var b = j.drafts ? (j.drafts === 1 ? W.doneDraftsOne : fill(W.doneDrafts, j.drafts)) : '';
        var words = a && b ? a + '; ' + b + '.' : a ? a + '.' : b ? b.charAt(0).toUpperCase() + b.slice(1) + '.' : '';
        if (j.left) words += (words ? ' ' : '') + fill(W.doneLeft, j.left);
        wrap.querySelector('[data-bring-done-words]').textContent = words;
        wrap.querySelector('[data-bring-ask]').hidden = true;
        var done = wrap.querySelector('[data-bring-done]');
        done.hidden = false;
        var t = done.querySelector('[data-bring-done-title]');
        if (t) t.focus();
      })
      .catch(function (e) {
        go.disabled = false;
        go.textContent = was;
        say.textContent = e && e.message === 'gone' ? W.wordGone : W.wordFailed;
        say.hidden = false;
      });
  });
  var finish = wrap.querySelector('[data-bring-finish]');
  if (finish) finish.addEventListener('click', function () { window.location.reload(); });
  wrap.addEventListener('click', function (e) {
    if (claimed && e.target.closest('[data-make-close]')) window.setTimeout(function () { window.location.reload(); }, 320);
  });
  window.setTimeout(function () { sheet.open(null); }, 300);
})();
