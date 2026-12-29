/* Two big menus, made small: one screen at a time, each phone a working page of a practice Blooby. */
(function () {
  'use strict';
  var d = document, R = d.documentElement, main = d.getElementById('main'), $ = function (i) { return d.getElementById(i); }, dark = false, at = 0, frames = {}, HEARD = window.HEARD = [];
  // (Light or dark as the phone is, until the moon at the top is touched.)
  dark = R.getAttribute('data-theme') ? R.getAttribute('data-theme') === 'dark' : matchMedia('(prefers-color-scheme: dark)').matches;
  try { var kept = localStorage.getItem('two-menus-dark'); if (kept) dark = kept === '1'; } catch (e) {}
  if (/[?&]dark=1/.test(location.search)) dark = true;
  var SCENES = [
    { id: 'the-settings', name: 'Settings', head: 'Settings',
      line: 'A real page on your phone, today’s beside two ways of making it small. Press anything in it.',
      ways: [
        { id: 'now', name: 'Today', src: 'set-now.html', say: 'Eleven cards in one long page: about <b>six screens</b> of your phone with notifications on. Signing out is at the far end.' },
        { id: 'a', name: 'A · A list', src: 'set-a.html', say: '<b>One screen.</b> Theme stays right there. Every other card is a row that says what it’s set to now. Touch one and it opens as a page of its own, about a screen long at most, and its arrow brings you back.' },
        { id: 'b', name: 'B · Opens there', src: 'set-b.html', say: 'The same list, and a row opens <b>right where it is</b>, one at a time. You never leave the page, but it grows long again while something is open.' }], first: 'a' },
    { id: 'the-post-sheet', name: 'The Post sheet', head: 'The Post sheet',
      line: 'Your own Pad, with a drawing that has words. Touch your name, slide it, pick the tide, drag the slider.',
      ways: [
        { id: 'now', name: 'Today', src: 'post-now.html', say: 'A drawing with words has more on this sheet than your phone can show: <b>nearly a third of it is out of sight</b>, under Post.' },
        { id: 'a', name: 'A · A line each', src: 'post-new.html', lines: 'a', say: '<b>All of it on one screen</b>, and the drawing is bigger. Each choice is a line that says what’s picked. Touch a line and it opens right there, one at a time.' },
        { id: 'b', name: 'B · Four buttons', src: 'post-new.html', lines: 'b', say: 'Four buttons under the drawing, and one place below them for whichever is picked. <b>Nothing moves</b> as you go between them, but your words’ own choices don’t quite fit.' }], first: 'a' },
    { id: 'on-your-computer', name: 'On your computer', head: 'On your computer',
      html: function (t) { return '<p>At your own window’s size. Settings keeps its list at the left, and what you open stands beside it. Touch a picture to make it larger.</p><h2>Settings, today</h2>' + pic('desk-set-now', t, 'Settings today on a computer') + '<h2>Settings, A</h2>' + pic('desk-set-a', t, 'Settings as a list, with Watching open beside it') + '<h2>The Post sheet, today</h2>' + pic('desk-post-now', t, 'The Post sheet today on a computer') + '<h2>The Post sheet, A</h2><p class="small">The drawing is more than twice the size it is today on your window.</p>' + pic('desk-post-a', t, 'The Post sheet with a line for each choice') + '<h2>…with “Its words” open</h2>' + pic('desk-post-a-words', t, 'The Post sheet with the words’ line open'); } },
    { id: 'my-pick', name: 'Taps, and my pick', head: 'Taps, and my pick',
      html: function () { return '<p>Nothing you can do today is taken away. What changes is where it is.</p><table><thead><tr><th>To…</th><th>Today</th><th>With A</th></tr></thead><tbody>' + [
        ['Change the theme', '1 tap', '1 tap'], ['Turn a notification off', '1 tap', '2 taps'], ['Pick who can draw back', 'Half a screen down, then 1 tap', '2 taps'], ['Change how drawings start', '1½ screens down, then 1 tap', '2 taps'], ['Sign out', 'Over 4 screens down, then 1 tap', '1 tap'], ['Post', '1 tap', '1 tap'], ['Pick evening or the tide', '1 tap', '2 taps'], ['Play it on a loop', 'Scroll to the end, then 1 tap', '2 taps']].map(function (r) { return '<tr><td>' + r.join('</td><td>') + '</td></tr>'; }).join('') + '</tbody></table>' +
        '<div class="pick"><h2>I’d pick A for both</h2><p>They work the same way, so there’s one thing to learn: <b>a line says what’s picked, touch it to change it.</b> The composer’s “Anyone can draw back · Change” already does this.</p><p>Two things are one tap further than today: turning a notification on or off, and picking how your words come. For the rest, a tap takes the place of a scroll.</p></div><h2>What else it touches</h2><p>Flip has the same Post sheet, so it gets the same lines. Nothing else in the Pad or Flip changes. The ⋯, Tune and the ☰ already fit your screen, so I left them alone.</p><p class="small">Against the four. Powerful: every control is still there. Playful: it’s the drawing that gets bigger. Simple: one thing to learn. Kind: nothing to hunt for. Does it help somebody become more themselves? A little: less menu, more drawing.</p><p class="small">The new words read at 7.5 to 1 or better on what’s behind them, light and dark; today’s are the same inks.</p>'; } }
  ];
  function pic(n, t, alt) { return '<div class="desk"><button type="button" class="shot" aria-label="' + alt + ', larger"><img src="img/' + n + '-' + (t ? 'dark' : 'light') + '.webp" width="' + (/set/.test(n) ? 1488 : 1116) + '" height="1116" alt="' + alt + '" decoding="async"></button></div>'; }
  main.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('.shot'); if (b) b.classList.toggle('big'); });
  function el(tag, cls, html) { var e = d.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function drop() { Object.keys(frames).forEach(function (k) { frames[k].f.remove(); }); frames = {}; }
  function fit() { var w = R.clientWidth; R.style.setProperty('--fit', w < 402 ? w / 402 : 1); }
  addEventListener('resize', fit); fit();

  function phone(s, box, word) {
    var ph = el('div', 'phone'), wait = el('p', 'wait', 'One moment…'), said = el('p', 'said'), t = 0; said.setAttribute('role', 'status'); ph.append(wait, said); box.append(ph);
    s.show = function (id) {
      var w = s.ways.filter(function (x) { return x.id === id; })[0], fr = frames[id]; s.on = id;
      [].forEach.call(s.seg.children, function (b) { b.setAttribute('aria-pressed', String(b.dataset.way === id)); });
      word.innerHTML = w.say; Object.keys(frames).forEach(function (k) { frames[k].f.style.display = k === id ? 'block' : 'none'; });
      if (!fr) {
        var f = d.createElement('iframe'); f.title = s.head + ', ' + w.name; f.name = JSON.stringify({ dark: dark ? 1 : 0, lines: w.lines || '' }); f.src = w.src; f.style.opacity = '0'; frames[id] = fr = { f: f, up: false, sheet: !!w.lines || w.src === 'post-now.html' };
        ph.insertBefore(f, said);
      }
      wait.hidden = fr.up;
    };
    s.say = function (words) { said.textContent = words; said.classList.add('up'); clearTimeout(t); t = setTimeout(function () { said.classList.remove('up'); }, 2200); };
    s.seen = function (win, m) { Object.keys(frames).forEach(function (k) { var x = frames[k]; if (x.f.contentWindow !== win) return; if (m.up && !x.sheet || m.sheet || m.error && !x.up) { x.up = true; x.f.style.opacity = '1'; if (s.on === k) wait.hidden = true; } }); };
  }
  function draw() {
    var s = SCENES[at]; drop(); main.textContent = ''; main.className = s.ways ? 'has-phone' : '';
    $('nth').textContent = s.name; $('prog').innerHTML = SCENES.map(function (x, i) { return '<i class="' + (i === at ? 'here' : '') + '"></i>'; }).join('');
    $('back').disabled = !at; $('next').disabled = at === SCENES.length - 1;
    var words = el('div', 'words', (at ? '<h1>' : '<h1>Two big menus, made small</h1><h2 style="margin-top:14px">') + (at ? s.head + '</h1>' : s.head + '</h2>') + (s.line ? '<p>' + s.line + '</p>' : '')), after = el('div', 'after');
    main.append(words);
    if (s.ways) {
      s.seg = el('div', 'seg'); s.seg.setAttribute('role', 'group'); s.seg.setAttribute('aria-label', 'Which way');
      s.ways.forEach(function (w) { var b = el('button'); b.type = 'button'; b.dataset.way = w.id; b.textContent = w.name; b.addEventListener('click', function () { s.show(w.id); }); s.seg.append(b); });
      words.append(s.seg); var word = el('p', 'small'); word.style.margin = '12px 0 0'; words.append(word); word.setAttribute('aria-live', 'polite');
      var box = el('div', 'lines'); main.append(box); phone(s, box, word); s.show(s.on || s.first);
    } else after.innerHTML = s.html(dark);
    if (at < SCENES.length - 1) { var f = el('div', 'foot'), n = el('button', 'next'); n.type = 'button'; n.textContent = 'Next: ' + SCENES[at + 1].name; n.addEventListener('click', function () { go(at + 1); }); f.append(n); after.append(f); }
    main.append(after);
  }
  function go(i) { at = Math.max(0, Math.min(SCENES.length - 1, i)); try { history.replaceState(null, '', '#' + SCENES[at].id); } catch (e) {} draw(); scrollTo(0, 0); }
  function light(k, from) {
    if (at !== undefined && window.DECK && !!k !== dark) try { localStorage.setItem('two-menus-dark', k ? '1' : '0'); } catch (e) {}
    dark = !!k; R.classList.toggle('dark', dark); $('light').setAttribute('aria-label', dark ? 'Light' : 'Dark');
    Object.keys(frames).forEach(function (i) { if (frames[i].f.contentWindow !== from) frames[i].f.contentWindow.postMessage({ dark: dark ? 1 : 0 }, '*'); });
    if (!SCENES[at].ways && from === undefined && main.children.length) { var y = scrollY; draw(); scrollTo(0, y); }
  }
  addEventListener('message', function (e) {
    var m = e.data, s = SCENES[at]; if (!m || typeof m !== 'object' || !m.from) return; HEARD.push(m);
    if (!s.ways) return; s.seen(e.source, m);
    if ('dark' in m) light(m.dark, e.source);
    if (m.link) s.say('“' + m.link + '” works as it does today. It leads out of this picture.');
  });
  $('back').addEventListener('click', function () { go(at - 1); }); $('next').addEventListener('click', function () { go(at + 1); }); $('light').addEventListener('click', function () { light(!dark); });
  var h = location.hash.slice(1), i = SCENES.map(function (s) { return s.id; }).indexOf(h); at = i > 0 ? i : 0; light(dark); draw();
  window.DECK = { go: go, light: light, scene: function () { return SCENES[at]; }, SCENES: SCENES };
})();
