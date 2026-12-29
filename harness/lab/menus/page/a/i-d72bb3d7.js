
  window.SKRIBL_VENDOR = {
    gifenc: "a/ab3cd224/gifenc.min.js",
    mp4muxer: "a/1e167082/mp4-muxer.min.js",
    ears: "a/96c262bc/lib/musicears.js",
    videopage: "a/18fef45e/lib/videopage.js",
    video: "a/90975f30/editor_video.js",
    flipvideo: "a/ea056de7/flip_video.js",
    videorecord: "a/0207ed3d/lib/videorecord.js",
    owed: "a/adb822b2/editor_owed.js",
    tostudio: "a/38fe5b3a/lib/tostudio.js",
    textlook: "a/98725239/lib/textlook.js",
    helppages: "/static/skribl/help/pages/how-pad-bloob.js?v=bb069650",
    helpsearch: "a/2866cb08/lib/helpsearch.js",
    helplearn: "a/bcdd7a38/lib/helplearn.js",
    ask: "a/2ca575ad/lib/ask.js",
    drawalong: "a/2147c7f3/lib/drawalong.js",
    book: "a/add448d1/lib/book.js"
  };
  window._skriblVendorLoads = {};
  window.skriblLoadVendor = function (name) {
    var url = window.SKRIBL_VENDOR && window.SKRIBL_VENDOR[name];
    if (!url) return Promise.reject(new Error('unknown vendor library: ' + name));
    if (window._skriblVendorLoads[name]) return window._skriblVendorLoads[name];
    window._skriblVendorLoads[name] = new Promise(function (resolve, reject) {
      var s = document.createElement('script');
      s.src = url;
      s.onload = function () { resolve(true); };
      s.onerror = function () {
        window._skriblVendorLoads[name] = null;   // let a retry try again
        reject(new Error('failed to load ' + name));
      };
      document.head.appendChild(s);
    });
    return window._skriblVendorLoads[name];
  };
  var HELP = ['helppages', 'helpsearch', 'helplearn', 'ask', 'drawalong', 'book'];
  function fetched(name) {
    return fetch(window.SKRIBL_VENDOR[name], { credentials: 'same-origin' }).then(function (r) { return r.arrayBuffer(); }).catch(function () { /* lost: its script, asked for next, says so */ });
  }
  window.skriblLoadHelp = function () {
    if (window._skriblHelp) return window._skriblHelp;
    var here = HELP.map(fetched);
    window._skriblHelp = HELP.reduce(function (before, name, i) {
      return before.then(function () { return here[i]; }).then(function () { return window.skriblLoadVendor(name); });
    }, Promise.resolve()).then(function () {
      if (window.SkriblHelpSearch) window.SkriblHelpSearch.init();
      window.SkriblHelpReady = true;
      return true;
    }, function (e) { window._skriblHelp = null; throw e; });
    return window._skriblHelp;
  };
  document.addEventListener('click', function (e) {
    if (!e.target.closest || !e.target.closest('#helpRetry')) return;
    window.skriblLoadHelp().then(function () {
      if (!document.getElementById('helpDrawer').hidden) document.getElementById('helpClose').focus({ preventScroll: true });
    }, function () { /* still no signal: the lines stay */ });
  });
  window.addEventListener('load', function () {
    var idle = function (f) { if (window.requestIdleCallback) window.requestIdleCallback(f, { timeout: 4000 }); else setTimeout(f, 1200); };
    var moves = ['pointerdown', 'pointermove', 'keydown'], t;
    function come() { window.skriblLoadHelp().catch(function () { /* asked for again as it is needed */ }); }
    if (/[?&]help=1(&|$)/.test(location.search)) { come(); return; }
    function deaf() { clearTimeout(t); moves.forEach(function (e) { document.removeEventListener(e, still, true); }); }
    function still(e) {
      clearTimeout(t);
      if (e && e.type === 'pointerdown' && e.target.closest && e.target.closest('#menuBtn, #moreBtn')) { deaf(); setTimeout(come, 450); return; }
      t = setTimeout(function () { deaf(); idle(come); }, 2500);
    }
    idle(function () { if (!window._skriblHelp) HELP.forEach(fetched); });
    moves.forEach(function (e) { document.addEventListener(e, still, true); });
    still();
  });
