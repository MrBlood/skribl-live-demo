/* Settings and Invites (social/templates/social/you.html, invites.html).
 *
 * THE LIST BESIDE A PLACE (places.py): a switch pressed in one changes what its
 * row on the list says, and on a desk the row is right there, so the answer to
 * the press carries the row's words (`line`) and they are written at once. On a
 * phone the list is another page, asked for again as somebody goes back to it.
 *
 * TIMES IN THE PERSON'S OWN ZONE (docs/SOCIAL-SITE.md, section 3, rule 13):
 * the server writes each time as a UTC stamp on a <time>, and its plain UTC
 * day for a page without scripts; this writes it again as the person's own
 * clock says it ("Nov 10", or "Nov 10, 4:31 PM" where the hour matters).
 *
 * COPY LINK: a new invite link is shown once, in a field; the button copies
 * it and says so for a moment ("Copied", the button's own data-copied), and
 * where the clipboard is not allowed the link is selected for copying by hand.
 *
 * THE THEME (Settings, after v330; the owner's "Yes to all", Nov 13): Pad's
 * switch, for Blooby, Pad and Flip. The choice is Skribl's own, read and set
 * only through SkriblTheme (lib/theme.js, on every page of the site, with its
 * head boot): this presses what is kept (System when nothing is), puts the
 * pill under it, and on a tap sets the choice INSIDE A VIEW TRANSITION, so
 * the page cross-fades from the theme it was in to the new one in the site's
 * 0.28s (social.css) while the pill slides there in Pad's 0.26s. Under Reduce
 * Motion the page still fades and the pill is put there. A browser without
 * view transitions changes at once.
 *
 * A TAP DURING THE FADE IS KEPT. While a view transition runs the browser
 * shows a picture of the page, and a tap lands on the page itself (<html>),
 * not on the switch: so a tap there is matched to the choice under it, and a
 * choice made while the page fades waits for that fade to end and then fades
 * again, so the page never jumps from half way.
 *
 * A CHOICE MADE ELSEWHERE (another tab, or the Pad over a page of the site):
 * SkriblTheme hears it and says so, and the switch moves to it.
 */
(function () {
  'use strict';
  var doc = document;
  var day = null, dayYear = null, hour = null;
  try {
    day = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric' });
    dayYear = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', year: 'numeric' });
    hour = new Intl.DateTimeFormat(undefined, { month: 'short', day: 'numeric', hour: 'numeric', minute: '2-digit' });
  } catch (e) { /* the server's UTC day stays */ }
  if (day) {
    var thisYear = new Date().getFullYear();
    /* An ask for a way back in says how long ago, as the server said it
       (data-ago, Invites: B02): a day would read as no time at all. */
    Array.prototype.forEach.call(doc.querySelectorAll('time[datetime]:not([data-ago])'), function (t) {
      var d = new Date(t.getAttribute('datetime'));
      if (isNaN(d.getTime())) return;
      /* This year's days without the year, as people say them. */
      t.textContent = (t.hasAttribute('data-time') ? hour : d.getFullYear() === thisYear ? day : dayYear).format(d);
    });
  }

  Array.prototype.forEach.call(doc.querySelectorAll('[data-copy]'), function (btn) {
    var field = doc.getElementById(btn.getAttribute('data-copy'));
    if (!field) return;
    var label = btn.textContent, timer = 0;
    btn.addEventListener('click', function () {
      function done() {
        btn.textContent = btn.getAttribute('data-copied') || label;
        clearTimeout(timer);
        timer = setTimeout(function () { btn.textContent = label; }, 2000);
      }
      function byHand() { field.focus(); field.select(); }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(field.value).then(done, byHand);
      } else {
        byHand();
      }
    });
  });

  function row(place, j) {
    var e = doc.querySelector('[data-set-line="' + place + '"]');
    if (e && j && j.line) e.textContent = j.line;
  }
  /* ...and a page of Settings the browser brings back as it was left (its own
     copy, the back button's) is asked for again: its rows, and the switches
     beside them, may have changed since. Never over a name half typed. */
  window.addEventListener('pageshow', function (e) {
    if (!e.persisted || !doc.querySelector('.set')) return;
    if (!Array.prototype.some.call(doc.querySelectorAll('.set-page input[type="text"]'), function (i) { return i.value !== i.defaultValue; })) window.location.reload();
  });
  /* BESIDE THE LIST, THE KEYS GO ON INTO THE PLACE that was just opened, or
     come back to: the rail and the list stand before it, twenty-odd stops. */
  var opened = doc.querySelector('.set.is-in > .set-page');
  if (opened && window.matchMedia && window.matchMedia('(min-width: 1150px)').matches && doc.activeElement === doc.body
      && doc.referrer.indexOf(window.location.origin + '/') === 0) opened.focus({ preventScroll: true });

  /* NEW POSTS START AS… (Talking, mocked): the pills, who can draw back,
     who can comment (B06) and who can quote, each a tap and done; a failure
     puts the pill back and says why in the panel. */
  (function newPosts() {
    var panel = doc.querySelector('[data-new-posts]'), SW = window.SocialSwitch;
    if (!panel || !SW) return;
    var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
    var sayEl = panel.querySelector('[data-np-say]');
    Array.prototype.forEach.call(panel.querySelectorAll('[data-np]'), function (blk) {
      var which = blk.getAttribute('data-np');
      var sw = blk.querySelector('[data-who-switch], [data-quote-switch], [data-comment-switch]'),
          says = blk.querySelector('[data-who-say], [data-quote-say], [data-comment-say]');
      var on = panel.getAttribute('data-np-' + which) || 'everyone';
      SW.watch(sw);
      SW.press(sw, on, true);
      SW.says(says, on);
      sw.addEventListener('click', function (e) {
        var c = e.target.closest('[data-choice]');
        if (!c) return;
        var want = c.getAttribute('data-choice'), was = on;
        if (want === was) return;
        on = want;
        SW.press(sw, want, false);
        SW.says(says, want);
        sayEl.hidden = true;
        fetch(panel.getAttribute('data-new-posts'), { method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tokenMeta ? tokenMeta.getAttribute('content') : '' },
          body: JSON.stringify({ which: which, by: want }) })
          .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
          .then(function (j) { panel.setAttribute('data-np-' + which, want); row('posts', j); }, function () {
            on = was;
            SW.press(sw, was, false);
            SW.says(says, was);
            /* The site's own words (words.py), written by the page. */
            sayEl.textContent = sayEl.getAttribute('data-network') || '';
            sayEl.hidden = false;
          });
      });
    });
  })();

  /* MOVING ON YOUR PAGE (Draw-backs, round two: the owner's "default yes",
     Nov 30): the one pill, All time | This week, a tap and done, as New
     posts start as; its line follows the choice. A failure puts the pill
     back and says why in the panel. */
  (function movingOver() {
    var panel = doc.querySelector('[data-moving-over]'), SW = window.SocialSwitch;
    if (!panel || !SW) return;
    var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
    var sw = panel.querySelector('[data-mv-switch]'), says = panel.querySelector('[data-mv-say]');
    var failEl = panel.querySelector('[data-mv-fail]');
    var on = panel.getAttribute('data-mv-over') || 'all';
    SW.watch(sw);
    SW.press(sw, on, true);
    SW.says(says, on);
    sw.addEventListener('click', function (e) {
      var c = e.target.closest('[data-choice]');
      if (!c) return;
      var want = c.getAttribute('data-choice'), was = on;
      if (want === was) return;
      on = want;
      SW.press(sw, want, false);
      SW.says(says, want);
      failEl.hidden = true;
      fetch(panel.getAttribute('data-moving-over'), { method: 'POST', credentials: 'same-origin',
        headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tokenMeta ? tokenMeta.getAttribute('content') : '' },
        body: JSON.stringify({ over: want }) })
        .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
        .then(function () { panel.setAttribute('data-mv-over', want); }, function () {
          on = was;
          SW.press(sw, was, false);
          SW.says(says, was);
          /* The site's own words (words.py), written by the page. */
          failEl.textContent = failEl.getAttribute('data-network') || '';
          failEl.hidden = false;
        });
    });
  })();

  /* WATCHING (N4, your own replay settings: the owner's "All yes, build
     it", Dec 19): three rows, each the pill and its line, as Moving on your
     page. A tap is the change; it is kept with the account and the page's
     <html> says it at once, so the players on the next page read it (and
     this one too: base.html's data-watch-*). A refusal puts the pill back
     and says why in the panel. */
  (function watching() {
    var panel = doc.querySelector('[data-watching]'), SW = window.SocialSwitch;
    if (!panel || !SW) return;
    var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
    var failEl = panel.querySelector('[data-wt-fail]');
    var FIRST = { start: 'artist', sound: 'off', self: 'open', signed: 'tabs' };
    Array.prototype.forEach.call(panel.querySelectorAll('[data-wt-switch]'), function (sw) {
      var which = sw.getAttribute('data-wt-switch');
      var says = sw.parentNode.querySelector('[data-wt-say]');
      var pressed = sw.querySelector('button[aria-pressed="true"]');
      var on = pressed ? pressed.getAttribute('data-choice') : FIRST[which];
      SW.watch(sw);
      SW.press(sw, on, true);
      SW.says(says, on);
      function say(to) {
        if (to === FIRST[which]) doc.documentElement.removeAttribute('data-watch-' + which);
        else doc.documentElement.setAttribute('data-watch-' + which, to);
      }
      sw.addEventListener('click', function (e) {
        var c = e.target.closest('[data-choice]');
        if (!c) return;
        var want = c.getAttribute('data-choice'), was = on;
        if (want === was) return;
        on = want;
        SW.press(sw, want, false);
        SW.says(says, want);
        say(want);
        failEl.hidden = true;
        fetch(panel.getAttribute('data-watching'), { method: 'POST', credentials: 'same-origin',
          headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': tokenMeta ? tokenMeta.getAttribute('content') : '' },
          body: JSON.stringify({ which: which, to: want }) })
          .then(function (r) { return r.ok ? r.json() : Promise.reject(new Error(String(r.status))); })
          .then(function (j) { row('watching', j); }, function () {
            on = was;
            SW.press(sw, was, false);
            SW.says(says, was);
            say(was);
            /* The site's own words (words.py), written by the page. */
            failEl.textContent = failEl.getAttribute('data-network') || '';
            failEl.hidden = false;
          });
      });
    });
  })();

  var T = window.SkriblTheme, sw = doc.querySelector('[data-theme-switch]');
  if (!T || !sw) return;
  var pill = sw.querySelector('.theme-pill');
  var opts = Array.prototype.slice.call(sw.querySelectorAll('button[data-choice]'));
  var fading = null, waiting = null;

  /* The pill under the pressed choice, from the rendered boxes to the
     hundredth of a pixel (as the site's other pill is placed, follows.js).
     The first time it fades in where it belongs; after that it slides. */
  function place(first) {
    var on = sw.querySelector('button[aria-pressed="true"]');
    var g = sw.getBoundingClientRect(), b = on ? on.getBoundingClientRect() : null;
    if (!pill || !b || !b.width || !g.width) { sw.removeAttribute('data-pill'); return; }
    var x = Math.round((b.left - g.left - sw.clientLeft - (parseFloat(getComputedStyle(pill).left) || 0)) * 100) / 100;
    if (first) pill.style.transition = 'opacity 0.18s ease';
    pill.style.transform = 'translateX(' + x + 'px)';
    pill.style.width = (Math.round(b.width * 100) / 100) + 'px';
    if (first) {
      sw.setAttribute('data-pill', '');
      void pill.offsetWidth;
      pill.style.transition = '';
    }
  }
  function show(choice, first) {
    opts.forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-choice') === choice ? 'true' : 'false'); });
    place(first);
  }
  function choose(choice) {
    if (fading) { waiting = choice; return; }
    if (choice === T.mode()) return;
    var go = function () { T.set(choice); show(T.mode(), false); };
    if (!doc.startViewTransition) { go(); return; }
    var vt = doc.startViewTransition(go);
    fading = vt;
    var done = function () {
      fading = null;
      var next = waiting;
      waiting = null;
      if (next) choose(next);
    };
    vt.finished.then(done, done);
  }

  show(T.mode(), true);
  /* (Not on the screen as the page came, a place had it: its tint goes in as the window is widened.) */
  if (window.ResizeObserver) new ResizeObserver(function () { if (!sw.hasAttribute('data-pill') && sw.getBoundingClientRect().width) place(true); }).observe(sw);
  T.onChange(function () { if (!fading) show(T.mode(), false); });
  sw.addEventListener('click', function (e) {
    var b = e.target.closest ? e.target.closest('button[data-choice]') : null;
    if (b) choose(b.getAttribute('data-choice'));
  });
  doc.addEventListener('click', function (e) {
    if (!fading || e.target !== doc.documentElement) return;
    for (var i = 0; i < opts.length; i++) {
      var r = opts[i].getBoundingClientRect();
      if (e.clientX >= r.left && e.clientX < r.right && e.clientY >= r.top && e.clientY < r.bottom) {
        choose(opts[i].getAttribute('data-choice'));
        return;
      }
    }
  });
  /* Brought back whole by the back button (social.js puts the page in the
     theme chosen meanwhile): the switch says that choice. */
  window.addEventListener('pageshow', function (e) { if (e.persisted) show(T.mode(), true); });
})();
