/* BLOOBY'S SERVICE WORKER, for nudges alone (push notifications; the
 * owner's "All yes" to Blooby's Nudges, Nov 18; social/push.py). Served from
 * the folder the site's own files are in, which is its scope. The site's
 * pages are not in it (they are at the top of the address since Dec 21, where
 * the scope is Skribl's own worker's), so it is no page's controller, and
 * nothing here may ask for a page as one: see A TAP.
 * It keeps nothing and fetches nothing: no page or file passes through it, so
 * the site loads exactly as it would without it.
 *
 * A NUDGE ARRIVES (push): the site sealed it for this device (push.py seal);
 * the browser has opened it, and it says {title, body, url, tag, icon,
 * badge}. It is shown at once, every time: a phone that is handed a nudge and
 * shows nothing stops being handed them (iOS says so). Its tag puts it in the
 * place of the last of the same kind on the same page, rather than stacking
 * three. The number on the icon is Activity's new count when the device
 * keeps that switch on (badge a number), and left as it is otherwise (null).
 *
 * A TAP (notificationclick) opens what it is about, the row's own link in
 * Activity: a window of the site already open goes there and comes forward,
 * else a new one opens (on an iPhone, the Home Screen app). A worker may move
 * only the pages it controls (WindowClient.navigate), and it controls none, so
 * it ASKS: every window of this address is asked whether it can go there, the
 * site's own pages say yes (push.js), and the first of them, in the browser's
 * order, is told to go and brought forward. The Pad and Flip say nothing, nor
 * does a page with one of them open over it, so a tap here never moves a
 * window with a drawing being drawn in it; and a window that says nothing
 * soon (asleep, or its page signed out) is passed over. Only the site's own
 * pages: anything else opens Home, by its old address, which goes on to it.
 *
 * The words a nudge says come from the site, Activity's own, so a nudge and
 * its row always match; nothing here says anything. */
'use strict';

self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (e) { e.waitUntil(self.clients.claim()); });

function here(url) {
  var home = self.registration.scope;
  try {
    var u = new URL(url || home, home);
    return u.origin === self.location.origin ? u.href : home;
  } catch (err) {
    return home;
  }
}

self.addEventListener('push', function (e) {
  var d = {};
  try { d = e.data ? e.data.json() : {}; } catch (err) { d = {}; }
  /* Every nudge the site sends names itself (push.py: its title, the product's
     name in it from social/brand.py); no copy of the name is kept here. */
  var shown = self.registration.showNotification(d.title || '', {
    body: d.body || '',
    icon: d.icon || undefined,
    tag: d.tag || undefined,
    data: { url: here(d.url) }
  });
  var jobs = [shown];
  var nav = self.navigator;
  if (typeof d.badge === 'number' && nav && nav.setAppBadge) {
    jobs.push((d.badge > 0 ? nav.setAppBadge(d.badge) : nav.clearAppBadge()).catch(function () {}));
  }
  e.waitUntil(Promise.all(jobs));
});

/* How long a window has to say it can go: its page answers at once if it is
   awake, and a browser lets a tap open a window for only a moment after it. */
var ANSWER = 300;

/* Can this window go there? Its page's own answer, or no. */
function can(client) {
  return new Promise(function (res) {
    var line = new MessageChannel();
    var late = setTimeout(function () { res(false); }, ANSWER);
    line.port1.onmessage = function () { clearTimeout(late); res(true); };
    try { client.postMessage({ nudge: 'can' }, [line.port2]); } catch (err) { clearTimeout(late); res(false); }
  });
}

self.addEventListener('notificationclick', function (e) {
  e.notification.close();
  var url = here(e.notification.data && e.notification.data.url);
  e.waitUntil(self.clients.matchAll({ type: 'window', includeUncontrolled: true }).then(function (list) {
    var i;
    for (i = 0; i < list.length; i++) {
      if (list[i].url === url && list[i].focus) return list[i].focus();
    }
    return Promise.all(list.map(can)).then(function (said) {
      var c = list[said.indexOf(true)];
      if (!c) return self.clients.openWindow(url);
      c.postMessage({ nudge: 'go', url: url });
      return c.focus ? c.focus() : undefined;
    });
  }));
});
