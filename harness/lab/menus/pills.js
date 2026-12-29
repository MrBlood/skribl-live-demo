/* In the picture: Notifications' switches, which push.js moves on a phone that has said yes. */
(function () {
  'use strict';
  var SW = window.SocialSwitch; if (!SW) return;
  [].forEach.call(document.querySelectorAll('[data-push-kind]'), function (sw) {
    var on = (sw.querySelector('[aria-pressed="true"]') || sw.querySelector('button')).getAttribute('data-choice');
    SW.watch(sw); SW.press(sw, on, true);
    sw.addEventListener('click', function (e) { var c = e.target.closest('[data-choice]'); if (c) SW.press(sw, c.getAttribute('data-choice'), false); });
  });
})();
