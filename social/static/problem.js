/* REPORT A PROBLEM's own page (problem.html; problems.py): what goes with the
 * words is worked out here, shown whole, and sent as it is shown; sent, it says
 * so where they pressed; not sent, the words stay and it says why. The Pad's and
 * Flip's sheet has a script of its own (skribl/static/lib/report.js), which knows
 * what is on a canvas. */
(function () {
  'use strict';
  var form = document.querySelector('[data-problem]');
  if (!form) return;
  var pre = form.querySelector('[data-problem-details]'), box = form.querySelector('[data-problem-with]'), say = form.querySelector('[data-problem-say]'),
      words = form.querySelector('textarea'), send = form.querySelector('[type="submit"]'), sent = document.querySelector('[data-problem-sent]');
  function details() {
    var v = window.visualViewport, app = navigator.standalone === true || matchMedia('(display-mode: standalone)').matches, from = form.getAttribute('data-came');
    return ['On the site' + (from ? ', from ' + from : ''),
      'Browser: ' + navigator.userAgent,
      'Screen: ' + innerWidth + 'x' + innerHeight + ' @ ' + (window.devicePixelRatio || 1) + 'x' + (v ? ', ' + Math.round(v.height) + ' of it seen' : '') + (app ? ', Home Screen app' : ', browser tab'),
      'Theme: ' + (document.documentElement.getAttribute('data-theme') || 'the system’s') + ', ' + (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'),
      'Connection: ' + (navigator.onLine === false ? 'none' : 'on')].join('\n');
  }
  pre.textContent = details(); box.hidden = false;
  if (/Mobi/.test(navigator.userAgent)) form.querySelector('[data-what]').textContent = 'Your phone';
  var SAYS = { nothing: 'Tell us what happened first.', long: 'That’s a little long: 1,000 letters at most.', limited: 'That’s a few today already. Try again tomorrow?',
    no: 'That didn’t go. Your words are still here; try again in a moment.' };
  function tell(why) { say.textContent = SAYS[why] || SAYS.no; say.hidden = false; }
  words.addEventListener('input', function () { say.hidden = true; });
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (send.disabled) return;
    if (!words.value.trim()) { tell('nothing'); words.focus(); return; }
    send.disabled = true; send.textContent = send.getAttribute('data-sending'); say.hidden = true;
    var stop = window.AbortController ? new AbortController() : null, late = setTimeout(function () { if (stop) stop.abort(); }, 20000);
    var done = function () { send.disabled = false; send.textContent = 'Send'; clearTimeout(late); };
    fetch(form.action, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json' }, signal: stop ? stop.signal : undefined, body: JSON.stringify({ words: words.value, details: pre.textContent, place: 'site' }) })
      .then(function (r) { return r.json().catch(function () { return {}; }); })
      .then(function (d) { done(); if (!d.ok) return tell(d.error); form.hidden = true; sent.hidden = false; sent.focus(); }, function () { done(); tell('no'); });
  });
})();
