/* A WAY BACK IN (the review's B02, A: the owner's "All yes", Dec 16): Sign
 * in's "Lost them all? Ask for a one-time link" raises a sheet (social.js's
 * SocialSheet) for a handle and, if they like, what helps an admin know it is
 * them. Send asks (/signin/ask) and the sheet says Asked, the same for any
 * handle, so no answer says who has one; an admin's Invites lists the ask.
 * Signing in is a script's anyway (a passkey is JavaScript's), so the button
 * is one too.
 *
 * ON A PHONE'S KEYBOARD the sheet rides above it, as a comment's does
 * (social.js's SocialKeyboard, --ask-kb; social.css, the ask's sheet).
 *
 * The words are the page's ([data-ask-words], each a data-ask-word: never a
 * data-word, which passkey.js reads wherever it is): this file says nothing of
 * its own.
 */
(function () {
  'use strict';
  var doc = document;
  var wrap = doc.getElementById('askSheet');
  var opener = doc.querySelector('[data-ask]');
  if (!wrap || !opener || !window.SocialSheet) return;
  var WORDS = {};
  Array.prototype.forEach.call(doc.querySelectorAll('[data-ask-words] [data-ask-word]'), function (w) {
    WORDS[w.getAttribute('data-ask-word')] = w.textContent;
  });
  var tokenMeta = doc.querySelector('meta[name="social-csrf"]');
  var token = tokenMeta ? tokenMeta.getAttribute('content') : '';
  var form = wrap.querySelector('[data-ask-form]');
  var title = wrap.querySelector('[data-ask-title]');
  var lede = wrap.querySelector('[data-ask-lede]');
  var box = wrap.querySelector('[data-ask-say]');
  var send = wrap.querySelector('[data-ask-send]');
  var done = wrap.querySelector('[data-ask-done]');
  var handle = doc.getElementById('askHandle');
  var note = doc.getElementById('askNote');
  var was = { title: title.textContent, lede: lede.textContent };
  var sheet = window.SocialSheet(wrap, {
    doorCloses: false, ownTouch: '.post-note', openers: [opener],
    first: function () { return done.hidden ? handle : done.querySelector('button'); }
  });
  var keyboard = window.SocialKeyboard
    ? window.SocialKeyboard(wrap, 'ask-kb', function () { return sheet.isOpen(); }) : null;

  function tell(text) {
    box.textContent = text || '';
    box.hidden = !text;
  }
  /* Asking (the fields, Cancel and Send) or asked (the words, and Done). */
  function asking(on) {
    Array.prototype.forEach.call(wrap.querySelectorAll('[data-ask-part]'), function (e) { e.hidden = !on; });
    done.hidden = on;
  }

  opener.addEventListener('click', function () {
    form.reset();
    title.textContent = was.title;
    lede.textContent = was.lede;
    asking(true);
    tell('');
    send.disabled = false;
    sheet.open(opener);
    if (keyboard) keyboard.watch();
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var h = (handle.value || '').trim();
    if (!h || h === '@') { tell(WORDS.handle); handle.focus(); return; }
    send.disabled = true;
    tell(WORDS.sending);
    fetch(wrap.getAttribute('data-ask-url'), {
      method: 'POST', credentials: 'same-origin',
      headers: { 'Content-Type': 'application/json', 'X-Social-CSRF': token },
      body: JSON.stringify({ handle: h, note: (note.value || '').trim() })
    }).then(function (r) {
      return r.json().catch(function () { return {}; }).then(function (j) {
        if (!j || typeof j !== 'object') j = {};
        j.status = r.status;
        return j;
      });
    }, function () { return { error: 'network' }; }).then(function (j) {
      send.disabled = false;
      if (j.asked) {
        title.textContent = WORDS.asked_title;
        lede.textContent = WORDS.asked;
        tell('');
        asking(false);
        done.querySelector('button').focus({ preventScroll: true });
        return;
      }
      tell(WORDS[j.error] || (j.status === 429 ? WORDS.limited : WORDS.failed));
      if (j.error === 'handle') handle.focus();
    });
  });
})();
