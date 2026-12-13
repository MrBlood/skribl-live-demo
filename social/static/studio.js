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
