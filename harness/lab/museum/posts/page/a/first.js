/* The first signing, in the pictured phone: the Post sheet as it is (a picture of the real one), with the drawing and its name on it, and what follows. */
(function () {
  var d = document, O = window.PHONE || {}, dark = !!O.dark, W = 402, st = d.createElement('style');
  st.textContent = '.fp{position:fixed;inset:0;z-index:55;background:no-repeat 0 0/402px 812px;transition:transform .42s cubic-bezier(.3,.7,.2,1)}.fp.is-gone{transform:translateY(103%)}.fp img{position:absolute;left:41px;top:148px;width:320px;height:240px;border-radius:16px;object-fit:cover}.fp .nm{position:absolute;color:#5d3ce0}.fp .nm svg,.fly svg{display:block;width:100%;height:100%;overflow:visible;fill:none;stroke:currentColor;stroke-linecap:round;stroke-linejoin:round}.fp button{position:absolute;left:22px;top:709px;width:358px;height:47px;border:0;background:none;border-radius:16px;cursor:pointer}.fp button:active{background:rgba(255,255,255,.18)}.fly{position:fixed;z-index:80;color:#5d3ce0;transform-origin:0 0;pointer-events:none}.make.sign{z-index:70}';
  d.head.append(st);
  function start() {
    var name = d.querySelector('.skribl-name[data-mine]'), S = window.SocialSign, card = name && name.nextElementSibling; if (!name || !S || !name._two) return setTimeout(start, 60);
    var fp = d.createElement('div'); fp.className = 'fp'; fp.style.backgroundImage = 'url(' + (dark ? 'a/post-dark.webp' : 'a/post-light.webp') + ')';
    var im = d.createElement('img'); im.alt = 'Your drawing: a cloud with a face, raining'; im.src = card.querySelector('.skribl-inline-poster').src; fp.append(im);
    var nm = d.createElement('div'), sv = name.querySelector('svg').cloneNode(true), g = sv.querySelector('.edge'); if (g) g.remove(); nm.className = 'nm'; var cap = 14.6 / 73.44, w = name.getAttribute('data-wide') * cap, h = name.getAttribute('data-high') * cap; nm.style.cssText = 'width:' + w + 'px;height:' + h + 'px;left:' + (361 - 12 - w) + 'px;top:' + (388 - 9 - h) + 'px'; nm.append(sv); fp.append(nm);
    var b = d.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', 'Post as art'); fp.append(b); d.body.append(fp); if (cover) cover.remove();
    b.addEventListener('click', function () {
      S.ask('first').then(function (m) {
        O.tell({ asked: m ? 'signed' : 'later' });
        if (m) { name.style.opacity = 0; S.wear(Object.assign({ still: 1 }, m)); d.dispatchEvent(new CustomEvent('social:signed', { detail: m })); nm.remove(); }
        fp.classList.add('is-gone'); setTimeout(function () { fp.remove(); if (!m) O.tell({ done: 1 }); }, 460);
        if (!m) return;
        // The name goes down from where it was signed to its corner, as one thing, and the pen's stroke runs under it there.
        var f = d.createElement('div'), v = S.svg(m), all = v.querySelectorAll('path'), to = name.querySelector('svg').getBoundingClientRect(), under = all[all.length - 1], k = to.width / m.wide; f.className = 'fly'; f.append(v);
        var u = []; for (var i = all.length - 1; i >= 0 && u.length < m.under; i--) u.push(all[i]); u.forEach(function (p) { p.style.opacity = 0; });
        var s = m.from.width ? m.scale : 1, x0 = m.from.left + m.at[0], y0 = m.from.top + m.at[1];
        f.style.cssText = 'left:0;top:0;width:' + m.wide + 'px;height:' + m.high + 'px'; d.body.append(f);
        f.animate([{ transform: 'translate(' + x0 + 'px,' + y0 + 'px) scale(' + s + ')' }, { transform: 'translate(' + to.left + 'px,' + to.top + 'px) scale(' + k + ')' }], { duration: matchMedia('(prefers-reduced-motion: reduce)').matches ? 1 : 820, easing: 'cubic-bezier(.45,.05,.2,1)', fill: 'forwards' }).onfinish = function () {
          name.style.opacity = ''; f.remove(); var ps = [].slice.call(name.querySelectorAll('svg > path')).slice(-m.under), t = 0; ps.forEach(function (p) { var l = p.getTotalLength() + 1; p.style.strokeDasharray = l + ' ' + (l + 20); p.animate([{ strokeDashoffset: l + 8 }, { strokeDashoffset: 0 }], { duration: 70, delay: t, fill: 'backwards' }).onfinish = function () { p.style.strokeDasharray = ''; }; t += 70; }); O.tell({ done: 1 });
        };
      });
    });
  }
  // Nothing of Home is seen before the sheet is over it.
  var cover = d.createElement('div'); cover.style.cssText = 'position:fixed;inset:0;z-index:54;background:' + (dark ? '#17142a' : '#f3f0ff'); (d.body || d.documentElement).append(cover);
  if (d.readyState === 'complete') start(); else window.addEventListener('load', start);
})();
