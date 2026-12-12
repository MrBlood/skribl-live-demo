/* The public gallery's own script: fetch the real listing, clone the real macro.
 *
 * This file is NOT the in-post player — inlineplayer.js is. What this does is
 * the job a host page does (feed.js is the recipe, and this is the same recipe
 * without a composer): get a page of public posts from GET /api/skribls, put a
 * skribl_inline() block in the DOM for each one, call SkriblInline.mount(), and
 * offer the next page through the listing's own keyset cursor.
 *
 * NOTHING HERE DECIDES WHAT IS PUBLIC. The author did, with one tick on the
 * post sheet (editor_post.js buildPostPayload, flip.js buildSharePayload), and
 * the server's visibility rules are the only filter. The listing is asked for
 * with a limit and a cursor and nothing else: no client-side filtering, no
 * fallback to invented tiles. An empty gallery renders as an empty gallery.
 */
(function () {
  'use strict';

  /* THE SECTION, NOT THE PAGE (after v330, the owner's B: "one gallery, two
     doors"). This file runs Skribl's own Gallery wherever it sits: /gallery,
     which is the section with Skribl's page around it, and a host's Skribls
     page, which holds the same section in its own frame
     (_skribl_gallery_section.html). So it finds its parts inside the
     section's root, and its settings on that root -- the listing, the
     player's address, the CSRF token -- where they used to be on <body>. One
     section to a page. */
  var root = document.querySelector('[data-skribl-gallery]');
  if (!root) return;
  function part(id) { return root.querySelector('#' + id); }
  var list = part('galleryList');
  var empty = part('galleryEmpty');
  var errEl = part('galleryError');
  var more = part('galleryMore');
  var tpl = part('skriblTileTpl');
  var api = root.getAttribute('data-skribl-api');
  /* ONE AUTHOR'S SKRIBLS (after v330, a profile: the macro's `author`). The
     listing's own author filter, narrowed to what everybody is shown, the
     author too (visibility=public), on every request this section makes, so
     New, Hot, search and Load more all stay inside it. Nothing is filtered
     here: the server's answer is the whole of it. */
  var author = root.getAttribute('data-skribl-author');
  var scope = author ? '&user_id=' + encodeURIComponent(author) + '&visibility=public' : '';
  /* WHERE A CARD OPENS, when the host says (data-skribl-open: its address
     for a card, __ID__ where the drawing's id goes; the macro writes it from
     skribl_card_url(), docs/INTEGRATION.md "Where a Gallery card opens").
     Then a card opens there from anywhere that is the card's own, its title
     is a link there, and its ⋯ opens and gives that address. Unsaid, a card
     opens nothing but its drawing, and its ⋯ opens the player's page in a
     new tab, as Skribl's own Gallery always has. Substituted, not assembled,
     as the poster's address is. */
  var opensTpl = root.getAttribute('data-skribl-open') || '';
  function opensFor(id) {
    return opensTpl ? new URL(opensTpl.split('__ID__').join(encodeURIComponent(id)), document.baseURI).href : null;
  }
  var PAGE = 24;
  var cursor = null;       /* the keyset cursor for the next page, or null */
  var loading = false;
  var sort = 'new';        /* new | hot -- the server's orders */
  var query = '';          /* the search box's words, sent as q */
  var noneEl = part('galleryNone');
  /* The heading's line under it is /gallery's page, not the section: a host's
     page has its own heading, or none. */
  var subEl = document.getElementById('gallerySub');
  /* WHICH REQUEST IS STILL WANTED. Bumped by every load; a response may only
     touch the page while its own number is still the current one. See load(). */
  var gen = 0;

  /* THE CARD'S SHAPE (the owner's pick C from the Gallery mock). One card to
     a row, as on a phone, the box takes its drawing's shape, as a post does,
     so a tall drawing is no longer a stripe between two dark bars. Two to a
     row the boxes stay 16:9, so a row's two drawings line up, and the ground
     beside a drawing is the card's own colour (this page's sheet, `.tile`).
     The player does the shaping, poster and all (inlineplayer.js me.shape);
     this only says when. The query is the grid's own, character for
     character, and verify_gallery holds the two together either side of it. */
  var oneCol = window.matchMedia && window.matchMedia('(max-width: 860px)');
  function shapeCards() {
    var on = !!(oneCol && oneCol.matches), boxes = list.querySelectorAll('[data-skribl-inline]');
    for (var i = 0; i < boxes.length; i++) {
      var p = boxes[i]._skriblInline;
      if (p && p.shape) p.shape(on);
    }
  }
  if (oneCol && oneCol.addEventListener) oneCol.addEventListener('change', shapeCards);

  /* THE CAPTION, UNDER THE DRAWING AT REST (the owner's yes on the posting
     mock: "two lines with more, and the ≡ button goes"). Two lines of it show
     on every card that has one, and a "more" opens the rest in place; "less"
     puts it back, gliding both ways. lib/capmore.js, which the link page and
     the Posted! card share, asks whether there is more of the words at the
     width they are set at, and asks again whenever a card changes width. */
  var capWatch = window.SkriblCapMore ? SkriblCapMore.watcher() : null;
  /* THE CARDS NEAR THE SCREEN KEEP TIME; THE REST WAIT. A stopped card's row
     still beats four times a second (lib/fullbar.js, IDLE_MS), so a grid of 24
     at rest woke the page 96 times a second for cards nobody could see: 1% of
     its time at this box's pace, 3% with the CPU 4x slower, and a phone that
     never rests. A card's row runs while the card is within a screen of view,
     and catches up as it comes back. */
  var footWatch = window.IntersectionObserver ? new IntersectionObserver(function (es) {
    for (var i = 0; i < es.length; i++) {
      var t = es[i].target;
      if (!t.isConnected) footWatch.unobserve(t);
      else if (t._skFoot) t._skFoot(es[i].isIntersecting);
    }
  }, { rootMargin: '100% 0px' }) : null;

  /* A LINK THE HOST SUPPLIED IS STILL SOMEBODY ELSE'S STRING. `author.url`
     comes from the host's resolver, which a host may well build from a
     database column, so it is not trusted to be a web address: an
     `href="javascript:..."` runs on click, and a tile is a thing people click.
     Only http and https, and only after the URL parser agrees -- a scheme
     check on the raw text is the substring search this tree keeps learning
     not to write. A relative path is allowed by resolving it against this
     document first, which is what makes a host's `/u/name` work.
     Anything else yields null and the name renders as plain text. */
  function safeHref(raw) {
    if (!raw || typeof raw !== 'string') return null;
    var u;
    try { u = new URL(raw, document.baseURI); } catch (e) { return null; }
    return (u.protocol === 'http:' || u.protocol === 'https:') ? u.href : null;
  }

  /* A DRAWN FACE (after v330: skribl/_skribl_face.html, docs/INTEGRATION.md
     "A face that draws itself"). The host's resolver may say an author's
     face is a skribl: {"id", "w", "h"}, its public id and canvas size. Still,
     it is that skribl's poster -- the share card, which CONTAINS the drawing
     -- placed so the drawing's middle square fills the circle, a few card
     pixels in from the plate's hairline. The rectangle is lib/sharecard.js
     drawingRect() (as inlineplayer.js fitPoster() retypes it, rounding and
     all), retyped here for the same reason: this page does not load the
     module that composes the card. The face macro does the same sums in the
     page's own markup; verify_socialprofile holds both to the module. Anything
     that is not a face answers null and the avatar is what it was. */
  var posterTpl = root.getAttribute('data-skribl-poster') || '';
  var FACE_IN = 3;
  function faceOf(f) {
    if (!f || !posterTpl || typeof f.id !== 'string' || !/^[A-Za-z0-9_-]{1,64}$/.test(f.id)) return null;
    var w = +f.w, h = +f.h;
    if (!(w > 0 && h > 0 && w <= 8192 && h <= 8192)) return null;
    var sc = Math.min(1092 / w, 492 / h), dw = Math.round(w * sc), dh = Math.round(h * sc);
    var x = Math.round((1200 - dw) / 2), y = Math.round((546 - dh) / 2), m = Math.min(dw, dh);
    var side = m - 2 * FACE_IN, sx = x + (dw - m) / 2 + FACE_IN, sy = y + (dh - m) / 2 + FACE_IN;
    if (!(side > 0)) return null;
    return { src: posterTpl.replace('__ID__', encodeURIComponent(f.id)),
             w: (120000 / side).toFixed(4) + '%', x: (-100 * sx / side).toFixed(4) + '%',
             y: (-100 * sy / side).toFixed(4) + '%' };
  }

  /* WHO MADE IT, under the title.

     SKRIBL HAS NO USER TABLE and this does not invent one. Everything here is
     what the host's resolver returned for the post's user_id
     (models.set_author_resolver, docs/INTEGRATION.md) -- display_name,
     username, avatar_url, url, verified -- and the field names are the ones
     skribls.net already renders in its own post head. No author, no block:
     an anonymous post has no name to print, and a placeholder would be a
     claim about who drew it.

     The avatar falls back to an initial on a tinted disc rather than to a
     broken image or a silhouette, which is what the host does for a user with
     no photo; `onerror` covers a URL that resolves and then 404s, because a
     cracked-image glyph in a grid of drawings reads as a broken page.

     AND AN UNNAMED POST SAYS SO OUT LOUD. A card with a hole where every
     neighbour has a face reads as BROKEN, not as anonymous. Naming the STATE
     -- "Anonymous" on a plain disc -- invents no person, and is the same move
     as a null canvas size falling back to the band crop rather than guessing
     4:3. Say unknown out loud; never guess.

     `isAnon` is what keeps that honest. It carries no handle, no link, no
     tick and no initial, so nothing on it can be mistaken for somebody's
     identity, and `.tanon` is what the suite asserts on. */
  /* THE UNATTRIBUTED CARD, given a shape instead of a gap. No handle, no
     link, no tick, no initial -- an initial would be a letter of a name that
     does not exist. A neutral disc and one word. */
  var ICON_MORE =
    '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
    '<circle cx="5" cy="12" r="1.9" fill="currentColor"/>' +
    '<circle cx="12" cy="12" r="1.9" fill="currentColor"/>' +
    '<circle cx="19" cy="12" r="1.9" fill="currentColor"/></svg>';

  /* U+1F7CD, SIX POINTED PINWHEEL STAR -- the skribls.net mark, not a
     generic sparkle.

     The geometry: outer vertices every 60 degrees, inner vertices offset from
     the midpoint by a SKEW of 16 degrees. That offset is the whole pinwheel --
     at zero it is a plain symmetric hexagram, and the lean is what makes each
     point read as turning rather than sitting. Inner radius 3.15 to the
     outer's 10.6; a hexagram's would be 6.1, which reads fat.

     Generated rather than hand-drawn: twelve vertices placed by eye are twelve
     chances to make an asymmetric shape asymmetric in the wrong place. */
  var ICON_STAR =
    '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false">' +
    '<path fill="currentColor" d="M12 1.4L14.27 9.81L21.18 6.7L15.03 12.87' +
    'L21.18 17.3L12.76 15.06L12 22.6L9.73 14.19L2.82 17.3L8.97 11.13L2.82 6.7' +
    'L11.24 8.94Z"/></svg>';

  function anonBlock() {
    var wrap = document.createElement('div');
    wrap.className = 'tauth tanon';
    var av = document.createElement('span');
    av.className = 'tavatar tavatar-anon';
    av.setAttribute('aria-hidden', 'true');
    /* THE SKRIBL STAR, drawn rather than typed. Almost no system font carries
       U+1F7CD, so a codepoint renders as a tofu box on most of the phones this
       page is read on -- the same class of mistake as the cracked-image glyph
       the avatar's onerror exists to avoid. Inline SVG renders identically
       everywhere and inherits currentColor. */
    av.innerHTML = ICON_STAR;
    var names = document.createElement('div');
    names.className = 'tnames';
    var line = document.createElement('div');
    line.className = 'tline';
    var dn = document.createElement('span');
    dn.className = 'tdn tdn-anon';
    dn.textContent = 'Anonymous';
    line.appendChild(dn);
    names.appendChild(line);
    wrap.appendChild(av);
    wrap.appendChild(names);
    return wrap;
  }

  function authorBlock(a) {
    var name = (a && (a.display_name || a.username)) || '';
    var isAnon = !name;
    if (isAnon) return anonBlock();
    var handle = a.username ? '@' + a.username : '';
    var wrap = document.createElement(safeHref(a.url) ? 'a' : 'div');
    wrap.className = 'tauth';
    if (wrap.tagName === 'A') {
      wrap.href = safeHref(a.url);
      /* The tile is not a link, so this one does not need to escape a click
         handler -- but the stage below IS interactive, and a bubbled click
         that both navigates and plays is neither. */
      wrap.addEventListener('click', function (e) { e.stopPropagation(); });
    }

    var av = document.createElement('span');
    av.className = 'tavatar';
    av.setAttribute('aria-hidden', 'true');
    var src = safeHref(a.avatar_url);
    var face = faceOf(a.face);
    if (face) {
      /* A DRAWN FACE, still: the face skribl's own poster, framed on its
         drawing (faceOf), in the avatar's circle. A drawing that cannot be
         had falls back to the initial, as a photo's does. */
      var fimg = document.createElement('img');
      fimg.className = 'tface';
      fimg.src = face.src;
      fimg.alt = '';
      fimg.loading = 'lazy';
      fimg.decoding = 'async';
      av.style.position = 'relative';
      var fs = fimg.style;
      fs.position = 'absolute';
      fs.maxWidth = 'none';
      fs.height = 'auto';
      fs.width = face.w;
      fs.left = face.x;
      fs.top = face.y;
      fimg.addEventListener('error', function () {
        fimg.remove();
        av.style.position = '';
        av.textContent = name.charAt(0).toUpperCase();
      });
      av.appendChild(fimg);
    } else if (src) {
      var img = document.createElement('img');
      img.src = src;
      img.alt = '';
      img.loading = 'lazy';
      img.decoding = 'async';
      img.addEventListener('error', function () {
        img.remove();
        av.textContent = name.charAt(0).toUpperCase();
      });
      av.appendChild(img);
    } else {
      av.textContent = name.charAt(0).toUpperCase();
    }
    wrap.appendChild(av);

    /* The names go in their own box so the TITLE can sit under them (direction
       B): avatar on the left, then name / handle / title stacked beside it,
       which is the post head skribls.net already renders. */
    var names = document.createElement('div');
    names.className = 'tnames';
    wrap.appendChild(names);
    var line = document.createElement('div');
    line.className = 'tline';
    names.appendChild(line);

    var dn = document.createElement('span');
    dn.className = 'tdn';
    dn.textContent = name;
    line.appendChild(dn);
    /* The tick is the HOST'S claim, not Skribl's -- Skribl has nothing to
       verify with. Titled so it says whose claim it is. */
    if (a.verified) {
      var vf = document.createElement('span');
      vf.className = 'tverified';
      vf.textContent = '\u2713';
      vf.title = 'Verified by the site this Skribl was posted from';
      line.appendChild(vf);
    }
    if (handle) {
      var un = document.createElement('span');
      un.className = 'tun';
      un.textContent = handle;
      line.appendChild(un);
    }
    return wrap;
  }

  function when(iso) {
    if (!iso) return '';
    var d = new Date(iso);
    if (isNaN(d)) return '';
    var mins = Math.round((Date.now() - d.getTime()) / 60000);
    if (mins < 1) return 'now';
    if (mins < 60) return mins + 'm';
    if (mins < 1440) return Math.round(mins / 60) + 'h';
    return Math.round(mins / 1440) + 'd';
  }

  /* The two marks a tile can carry, in the app's own shapes: lib/postedui.js
     draws the same nib and the same book on the profile's rows, and a Pad is
     marked with the nib and a Flip with the book everywhere in this product. Copied rather than shared
     because postedui.js is the profile's module and this page does not load
     it -- three lines of path data against a dependency on a module built for
     a different surface. */
  /* Flip's book, the one that opens Flip (skribl/_skribl_nib.html book(),
     the owner's "Yes, the nib with the words beside", Dec 12). */
  var ICON_FLIP =
    '<svg class="book-ic" viewBox="1.85 4.09 20.3 16.71" aria-hidden="true" focusable="false">' +
    '<path class="book-page" d="M 11.25 6.75 C 8.85 5.3 6.1 4.95 3 5.45 L 3 18.35 C 6.1 17.85 8.85 18.2 11.25 19.65 Z" fill="#fff" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/>' +
    '<path class="book-page" d="M 12.75 6.75 C 15.15 5.3 17.9 4.95 21 5.45 L 21 18.35 C 17.9 17.85 15.15 18.2 12.75 19.65 Z" fill="#fff" stroke="currentColor" stroke-width="1.1" stroke-linejoin="round"/>' +
    '<path class="book-trail" pathLength="1" d="M 5.6 15.2 C 6.9 9.4 10.9 8.4 14.1 12.4" fill="none" stroke="#7c5cff" stroke-width="1.5" stroke-linecap="round" stroke-dasharray="0.001 0.12" opacity=".75"/>' +
    '<circle class="book-ball" cx="16" cy="14.1" r="2.05" fill="#7c5cff"/>' +
    '</svg>';
  /* The Pad's nib, the one that opens the Pad (skribl/_skribl_nib.html nib(),
     the owner's "Yes", Dec 12, to the Pad's mark beside Flip's book). */
  var ICON_PAD =
    '<svg class="nib-ic" viewBox="-28.78 -11.21 39.99 23.85" aria-hidden="true" focusable="false">' +
    '<path class="nib-line" pathLength="1" d="M -27.18 10.18 C -20.18 7.18 -16.18 13.18 -10.18 10.18" fill="none" stroke="#7c5cff" stroke-width="2" stroke-linecap="round"/>' +
    '<g class="nib-pen"><path class="nib-body" d="M 2.19 -7.71 L 7.71 -2.19 L 3.18 4.31 C -0.57 7.07 -5.3 8.56 -10.18 10.18 C -8.56 5.3 -7.07 0.57 -4.31 -3.18 Z" fill="currentColor"/>' +
    '<path class="nib-collar" d="M 4.38 -10.61 L 10.61 -4.38 L 8.98 -2.76 L 2.76 -8.98 Z" fill="currentColor"/>' +
    '<path class="nib-dip" d="M -5.12 8.46 C -6.77 9.06 -8.47 9.61 -10.18 10.18 C -9.61 8.47 -9.06 6.77 -8.46 5.12 Z" fill="#7c5cff"/>' +
    '<path class="nib-slit" d="M -1.84 1.84 L -6.79 6.79" fill="none" stroke="#7c5cff" stroke-width="1.25"/>' +
    '<circle class="nib-hole" cx="-1.13" cy="1.13" r="1.75" fill="#7c5cff"/></g>' +
    '</svg>';

  /* The module is loaded by the page and started here; it suppresses itself
     on coarse pointers, so on a phone this call does nothing by design. On
     /gallery the section IS the page (data-skribl-page) and its tooltips cover
     the whole page, header and all, as they always have; on a host's page
     they keep to the section, so the host's own titles stay the host's. */
  if (window.SkriblTooltip) {
    window.SkriblTooltip.init(root.hasAttribute('data-skribl-page') ? undefined : root);
  }

  /* capToggles() WAS HERE AND IS NOT NEEDED ANY MORE. It measured, for every
     captioned card, whether a two-line clamp was actually cutting the text --
     because an expander that expands nothing is worse than no expander -- and
     re-ran on resize, since the same caption clips at 390 and does not at
     1280.

     None of that question exists now. The caption is CLOSED at rest and
     contributes no height, so the mark that opens it is warranted by the
     caption existing rather than by the clamp biting, which is a fact the
     listing already carries and no layout read can disagree with. One fewer
     forced layout per card per resize, and one fewer thing to be wrong.

     The measure is gone; what it was protecting is not. verify_gallery still
     asserts that a card with no caption draws no mark. */


  function tile(item) {
    var art = document.createElement('article');
    art.className = 'tile';
    art.setAttribute('data-id', item.id);

    /* THE POST-LIKE CARD. The head is the shape skribls.net renders in its
       own post head: who, then what. The title sits UNDER the name the way a
       post's body does. */
    var head = document.createElement('div');
    head.className = 'thead';
    /* EVERY CARD GETS A BLOCK, named or not -- authorBlock() answers for both
       and `.tanon` is how the suite tells them apart. The old shape here was a
       null check with a `.tsolo` fallback that drew the title alone, which is
       the gap this change is about. */
    var who = authorBlock(item.author);
    /* WITH THE HOST'S ADDRESS, THE TITLE IS ITS LINK: the card's real way
       in for a keyboard and a screen reader, since the card itself is not
       one big link (its drawing, its person and its ⋯ each do a thing of
       their own). Pressed and pulled it selects its words, as text does
       (draggable off), and then opens nothing (below). */
    var opens = opensFor(item.id);
    var tt = document.createElement(opens ? 'a' : 'div');
    tt.className = 'tt';
    if (opens) {
      tt.href = opens;
      tt.draggable = false;
      art.classList.add('opens');
      art.setAttribute('data-open', opens);
    }
    tt.textContent = item.title || 'Untitled Skribl';
    /* THE TITLE IS THE HEAD'S SECOND ROW, NOT THE NAME BLOCK'S SECOND LINE.
       Inside `.tnames` its width was whatever the fact run and the menu left,
       so the richer the post, the less of its own name you could read. The
       title is what the card is FOR, so its width is the card's; the facts
       take theirs from the name line, where the handle stands down at that
       width. The head is a grid for this: see the sheet. */
    head.appendChild(who);
    var tm = document.createElement('span');
    tm.className = 'tm';
    tm.textContent = when(item.created_at);
    /* THE TWO FACTS TRAVEL TOGETHER, and Report does not. They were three
       siblings of `.thead` separated by one gap, which is why the row read as
       "3d 2 plays Report" with nothing telling the eye where one ended. Age
       and plays are both things the post IS; Report is a thing you DO to it. */
    var meta = document.createElement('div');
    meta.className = 'tmeta';
    meta.appendChild(tm);
    /* PLAYS, as counted: the seven-day count under Hot, the total otherwise.
       Zero says nothing rather than "0 plays". */
    var n = sort === 'hot' ? (item.views_recent || 0) : (item.views || 0);
    if (n > 0) {
      var pl = document.createElement('span');
      pl.className = 'plays';
      // Under Hot the number is the week's, and says so: the same post read
      // 28 under New and 13 under Hot with one word for both (owner, v318).
      pl.textContent = n + (n === 1 ? ' play' : ' plays') + (sort === 'hot' ? ' this week' : '');
      meta.appendChild(pl);
    }
    head.appendChild(meta);
    /* THE OVERFLOW, ON EVERY TILE. Report is the rarest thing anybody does to
       a card and it had the loudest slot in the head, which is what made that
       head read as one run-on string. Behind the menu it is still one tap from
       every tile, and the head is down to who, what and when.

       ONE MENU, SHARED, like the report sheet it opens: twenty-four menus in
       the DOM is twenty-four sets of listeners for a thing only ever open
       once. */
    var rep = document.createElement('button');
    rep.type = 'button';
    /* NOT `tileMark`. It sat in the head beside the kind glyph and borrowed
       that class for its colour, and `.tile .tileMark` fixes width and height
       at 16 -- equal specificity, later in the sheet, so the control's own 34px
       lost and verify_layout's visible touch floor failed at 360, 390 and 430.
       
       Source order has now decided three things in this change that were meant
       to be decided by intent. The fix is not another selector: a control is
       not a mark, so it does not carry the mark's class. */
    rep.className = 'tileMore';
    rep.setAttribute('data-more', item.id);
    rep.setAttribute('aria-haspopup', 'menu');
    rep.setAttribute('aria-expanded', 'false');
    rep.setAttribute('aria-label', 'More for ' + (item.title || 'this Skribl'));
    rep.title = 'More';
    rep.innerHTML = ICON_MORE;
    rep.addEventListener('click', function (e) {
      e.stopPropagation();
      openMenu(item, rep);
    });
    /* A SIBLING OF THE FACT RUN, NOT A MEMBER OF IT. It was appended to
       `.tmeta` first and the suite caught it: age and plays are things the
       post IS, and this opens the things you can DO to it, so it sits outside
       the group with its own air -- the same place, and the same reasoning, as
       the Report word it replaces. Visually it is still the row's last item. */
    head.appendChild(rep);
    /* Last, so the DOM order is the reading order: who, then the facts, then
       what it is called. The grid places it across every column. */
    head.appendChild(tt);
    art.appendChild(head);



    /* The macro rendered the poster URL with the placeholder in it, so the
       real one is that same server-built path with the id substituted — no
       path is assembled here, which keeps this correct under a url_prefix. */
    /* FULL SCREEN, PER TILE -- the page where the drawings actually are needs
       what the profile stage and /s/<id> already have.

       THE WRAPPER IS FULLSCREENED, NOT THE PLAYER. This page's own comment
       says "Not one rule touches .skribl-inline: the component is the
       component", and a `:fullscreen` rule on it would be exactly that. The
       wrapper takes the display and the component sizes itself inside it,
       which is the same shape the profile's .stageCanvasWrap uses. */
    var stage = document.createElement('div');
    stage.className = 'tileStage';
    /* THE CONTROL IS UNCONDITIONAL. Gating it on `fullscreenEnabled` meant no
       way to enlarge a drawing on the one device where it is smallest, because
       iPhone Safari has fullscreen for <video> alone. lib/immersive.js takes
       the real API where there is one and pins the stage over the viewport
       where there is not, so there is always something for the button to do. */
    var imm = null;      /* set below, once, with its onChange in hand */
    var foot = null;     /* the card's transport row, built after the stage */
    if (window.SkriblImmersive) {
      /* THE CONTROL IS IN THE FOOTER AND NOWHERE ELSE. The head carried one too
         while it was the only place a tile had for a button; the card's
         transport row carries full screen now, and two of the same glyph eight
         pixels apart is one too many. One control per thing a person can do. */
      /* THE WAY OUT IS THE BAND'S (lib/fullbar.js): the link page's x, inside
         the thing that is full screen, where it has to be. Under the real API
         Escape and the system gesture work too; in the fallback the page is
         still the page, and nothing else leaves it. */
      /* WHAT A FULL SCREEN SHOWS. Idle, a tile shows the POSTER -- the share
         card, cropped to keep its wordmark band out of frame -- and the canvas
         sits at time zero underneath it, which for a replay is blank. That
         crop is right at tile size and wrong at screen size, where it simply
         cuts the picture off.
         So the card is hidden while the stage is up (the sheet does that) and
         the drawing takes its place: FULL SCREEN PLAYS IT, which is what that
         control means everywhere else.

         PLAY, not seek-to-the-end, and the measurement is why. A tile does not
         fetch its payload until somebody presses play -- a feed of fifty must
         not pull fifty payloads -- so `loaded` is false on a tile you have
         only looked at, and seeking a player with nothing in it paints
         nothing. Hiding the card would then have traded a cropped picture for
         a black screen. play() is the one call that loads AND shows, and it
         costs the embed nothing: this is the gallery's code driving the
         transport the profile's stage already drives.

         Reset on the way out so the tile goes back to being a tile. */
      /* THE BAR IS THE SAME OBJECT THE PROFILE'S STAGE USES (lib/fullbar.js).
         The two full screens diverged because each page built its own; neither
         builds one now. It lives INSIDE the wrapper because only the
         fullscreened subtree renders. */
      var bar = window.SkriblFullBar ? window.SkriblFullBar.attach(stage, {
        player: function () {
          var b = stage.querySelector('.skribl-inline');
          return (b && b._skriblInline) || null;
        },
        meta: function () {
          var a = item.author || {};
          return { title: item.title,
                   name: a.display_name || a.username || '',
                   handle: a.username ? '@' + a.username : '' };
        },
        onExit: function () { if (imm) imm.close(); }
      }) : null;

      var onFs = function (big) {
        var box = stage.querySelector('.skribl-inline');
        var pl = box && box._skriblInline;
        /* The bar follows the clock on a frame loop, so it runs only while it
           is on screen: a rAF per hidden bar per tile is a feed burning
           battery on nothing. */
        if (bar) bar.running(!!big);
        /* AND THE CARD'S ROW STOPS WHILE THE STAGE IS UP. Two bars over one
           drawing, one of them behind a pinned overlay, is two clocks read
           from the same player to paint one of them into a viewport nobody
           can see. The sync on the way back out is what repaints the footer's
           play glyph after full screen paused it. */
        if (foot) { foot.running(!big); foot.sync(); }
        /* BARE IS PERMANENT ON A CARD, so nothing here touches it. Toggling
           `is-bare` with full screen STRIPS the class build() added, and the
           component's own mute/loop cluster comes back on the stage under a
           footer that already has both -- one round trip and the tile keeps a
           second loop button for good. The footer is there from the first
           paint to the last, so the class is set once, in build(). */
        if (!box) return;
        /* THE PAGE SAYS WHEN, THE COMPONENT SAYS WHAT. `is-immersive` is the
           component's own state (inlineplayer.css): it hides the share card and
           lets the drawing scale to whatever contains it. Those rules used to
           live in this page's sheet, reaching into the player's internals —
           which is the copy verify_inline's gate exists to stop, and it caught
           it on main. */
        box.classList.toggle('is-immersive', !!big);
        if (!pl) return;
        if (big) { pl.play(); return; }
        // The player's own way back to being a post: idle, the card on top.
        // Paused at 0:00 left the card see-through over a blank canvas, the
        // drawing's ground and one dot (after v326, the viewing pages' review).
        pl.settle();
      };
      imm = window.SkriblImmersive.attach(stage, { onChange: onFs });
    }

    var frag = tpl.content.cloneNode(true);
    var box = frag.querySelector('[data-skribl-inline]');
    box.setAttribute('data-skribl-id', item.id);
    /* THE DRAWING'S SHAPE, so the component can frame the idle poster where the
       canvas will be rather than showing the share card's ground either side of
       it (v309). Null on a row written before the column, and the component
       then keeps the band crop -- so this is written only when the listing
       actually answered, never as a default. */
    if (item.canvas_w && item.canvas_h) {
      box.setAttribute('data-skribl-w', item.canvas_w);
      box.setAttribute('data-skribl-h', item.canvas_h);
    }
    /* What the card's play button says, "drawn in 15 sec" or "6 pages" (the
       player's `says`), from the listing as feed.js gives it to the line. A
       Flip's `line` is null (its line counts pages), so it gets its pages. */
    var said = item.line || (item.kind === 'flip' && item.pages > 1 ? { pages: item.pages } : null);
    /* AND WHETHER IT HAS SOUND, which a Flip's pages-only line left out: the
       bar's Mute steps aside on a silent drawing from the first paint
       (lib/fullbar.js), so the row does not change at the first tap. */
    if (typeof item.has_audio === 'boolean') {
      said = said || {};
      if (typeof said.sound !== 'boolean') said.sound = item.has_audio;
    }
    if (said) box.setAttribute('data-skribl-line', JSON.stringify(said));
    var poster = box.querySelector('.skribl-inline-poster');
    if (poster) {
      poster.setAttribute('src', poster.getAttribute('src').replace('__ID__', encodeURIComponent(item.id)));
      poster.setAttribute('alt', item.title || 'A Skribl');
    }
    /* WHAT IT IS, ON THE TILE. The listing carries `kind` and `pages` on the
       post; it still defers the payload.

       NOT OVER THE DRAWING. THE CANVAS CARRIES NOTHING BUT THE DRAWING, so
       these join the head's meta run, where the post's other facts already are
       -- kind leads it, sound closes it.

       What stays on the stage is the idle veil and its play triangle, which
       are not decoration: they are the affordance that says this moves, and a
       card without them reads as a black rectangle (v309, the same owner, the
       same page). Both are aria-hidden and the WORDS go in one visually
       hidden line -- a screen reader gets "Flip, 6 pages, with sound" as
       text, not two unlabelled glyphs.

       A NULL DRAWS NOTHING. `kind` is null on a row written before the
       column existed and not yet backfilled, and `has_audio` is null when
       nothing answered; a badge over either would be a guess printed as a
       fact, which is the bug this tree just fixed on the profile. */
    var marks = document.createElement('div');
    marks.className = 'tileMarks';
    marks.setAttribute('aria-hidden', 'true');
    if (item.kind === 'flip' || item.kind === 'pad') {
      marks.insertAdjacentHTML('beforeend',
        '<span class="tileMark tileKind">' + (item.kind === 'flip' ? ICON_FLIP : ICON_PAD) + '</span>');
    }
    /* NO SOUND BADGE. It announced a fact that announces itself one tap
       later, and it was the only coloured thing in a row that is otherwise
       quiet.

       The WORDS stay in the visually hidden line below. That line describes
       the post to a screen reader, not the badges, and "with sound" is worth
       knowing before you commit to playing something. */
    /* Appended to the head's fact run, not to the stage. `marks` is built
       above and placed here because the head is assembled before the stage
       exists; the meta element is the one that has been carrying age and
       plays since the run was grouped. */
    if (marks.firstChild) meta.insertBefore(marks, meta.firstChild);

    var says = [];
    if (item.kind === 'flip') says.push(item.pages > 1 ? item.pages + ' pages' : 'a flip');
    else if (item.kind === 'pad') says.push('a replay' + (item.line && item.line.drawn > 0 && window.SkriblReplayLine
      ? ', drawn in ' + window.SkriblReplayLine.words(item.line.drawn) : ''));
    if (item.has_audio === true) says.push('with sound');
    else if (item.has_audio === false) says.push('silent');
    if (says.length) {
      var sr = document.createElement('span');
      sr.className = 'tileSr';
      sr.textContent = says.join(', ');
      head.appendChild(sr);
    }

    stage.appendChild(frag);
    art.appendChild(stage);

    /* THE CAPTION CAME OFF THE ART. It was a scrim over the drawing because a
       poster-first card had nowhere else to put it; a post-like card has room
       for words. Nothing needs to sit on the picture. */
    /* UNDER THE DRAWING, TWO LINES AT REST, AND THE CARD IS AS TALL AS WHAT
       IT HOLDS. From v310 the caption was shut to nothing at rest, behind a
       mark in the head, so that every card would be the same height; the
       owner's call on the posting mock was the caption where people look,
       knowing that two cards side by side can then end at different heights.
       The grid is start-aligned, so neither card is stretched to the other's
       and no card has space under its drawing it did not ask for; the
       drawings stay level, since everything above them is the same.

       BELOW THE DRAWING, NOT ABOVE IT: opening it above would push the picture
       down the page under the reader's cursor. A card with nothing to say
       draws nothing here. Absence says it. */
    if (item.caption) {
      var tc = document.createElement('p');
      tc.className = 'tcap';
      tc.textContent = item.caption;
      art.appendChild(tc);
      var capMore = document.createElement('button');
      capMore.type = 'button';
      capMore.className = 'tcapMore';
      capMore.hidden = true;
      art.appendChild(capMore);
      if (window.SkriblCapMore) {
        SkriblCapMore.attach(tc, capMore);
        if (capWatch) capWatch.observe(tc);
        else requestAnimationFrame(function () { SkriblCapMore.sync(tc); });
      }
    }

    /* FROM A POST (after v330, the owner's B): the post on the host's site
       this drawing was posted in, when the site says (its source_resolver,
       through the listing's `source`), at the card's foot as the mock had it.
       A drawing made in the app is in no post, and Skribl on its own knows of
       no posts at all, so there the card says nothing more. The address is the
       site's string: safeHref, as an author's link is. */
    var from = item.source && safeHref(item.source.url);
    if (from) {
      var fa = document.createElement('a');
      fa.className = 'tfrom';
      fa.href = from;
      fa.textContent = 'From a post';
      art.appendChild(fa);
    }

    /* THE FOOTER IS THE FULL-SCREEN BAR AT CARD SIZE, from the same builder
       (lib/fullbar.js) with a different control list. A second transport
       written here would contradict the reason that module exists inside a day
       of it landing. */
    if (window.SkriblFullBar) {
      /* ATTACHED TO THE STAGE, NOT THE CARD. Overlaid on the artwork's bottom
         edge it costs the card no height -- the drawing grows by the row's
         worth. And because the element is always in the DOM and only ever
         changes opacity, nothing reflows when it appears and a screen reader
         can reach every control at any moment: a bar BUILT on first play
         cannot be announced before that play.

         SAME MODULE, SAME CONTROLS. What changed is when they are visible;
         building a second transport inside the byte-budgeted component would
         contradict the reason lib/fullbar.js exists. */
      foot = window.SkriblFullBar.attach(stage, {
        variant: 'skfull-card',
        controls: ['play', 'loop', 'mute', 'full'],
        player: function () {
          var b = stage.querySelector('.skribl-inline');
          return (b && b._skriblInline) || null;
        },
        onFull: function () { if (imm) imm.toggle(); },
        isFull: function () { return !!(imm && imm.isOn()); }
      });
      /* The component's own cluster and duration chip yield on the card for
         the same reason they do in full screen: the page took the transport
         over, and two of them on one drawing is the defect. */
      var box0 = stage.querySelector('.skribl-inline');
      if (box0) box0.classList.add('is-bare');
      if (footWatch) {
        /* Full screen has its own bar and stops this one (onFs). A card far
           from the screen still says what it holds (sound or none, from the
           listing) from its first sighting, which comes after the grid has
           mounted it; it only stops keeping time. */
        stage._skFoot = function (near) {
          if (imm && imm.isOn()) return;
          foot.sync();
          foot.running(near);
        };
        footWatch.observe(stage);
      } else foot.running(true);

      /* WHEN THE CONTROLS ARE THERE. At rest the card offers one thing to do,
         which is the honest count: at 0:00 there is nothing to scrub, nothing
         to mute (nothing is making a sound yet) and the loop has not come
         round. They are not withheld, they have nothing to act on.

         Hover and focus-within are CSS. Playing and the touch reveal are
         state, because a phone has no hover: a tap on the artwork that is not
         on a control summons them, and they recede after a quiet interval so
         the drawing gets the card back. Keyboard focus never starts that
         timer -- a bar that vanishes from under a tab key is a bar a keyboard
         cannot use. */
      /* True only when the element was reached the way a keyboard reaches it.
         Kept out of peek() so the fallback is stated once: an engine without
         `:focus-visible` throws from matches(), and answering true there
         keeps the pre-v311 behaviour for it rather than inventing a new one. */
      function keyboardFocus(el) {
        try { return el.matches(':focus-visible'); }
        catch (e) { return true; }
      }
      var hideT = null;
      function peek(sticky) {
        art.classList.add('ctl-on');
        clearTimeout(hideT);
        if (sticky) return;
        hideT = setTimeout(function () {
          /* The stage for the same reason the listeners above use it: focus
             parked on the caption's "more" is not somebody using the bar.

             AND `:focus-visible`, NOT `:focus`. Tapping the artwork to play
             FOCUSES the player element, so plain `:focus` is true on every
             tap: the timer fires, takes this branch, and returns WITHOUT
             RE-ARMING, leaving the bar up for the life of the card.

             `:focus-visible` is the platform's answer to "did a person
             navigate here, or just touch the screen": a pointer focus does not
             match it, a tab does. A browser that does not know the selector
             throws from matches(), and there the OLD behaviour is the safe one
             -- a bar that overstays beats one that vanishes under a tab key. */
          var a = document.activeElement;
          if (a && stage.contains(a) && keyboardFocus(a)) return;
          art.classList.remove('ctl-on');
        }, 2600);
      }
      /* THE STAGE, NOT THE CARD. On the card, the overflow button lives in the
         HEAD and the caption's "more" under the drawing -- and a button keeps
         focus after a click, so pressing either raised `focusin` on the card
         and summoned the transport with the STICKY peek, which arms no timer.
         Reading the description (through the head's old mark) turned the
         transport on, and closing it could not turn it off.

         Scoped to the stage, focus means what it should here: somebody has
         tabbed into the transport itself. */
      /* AFTER THE TAP, NOT UNDER IT, while the drawing is not playing. The
         bar rises across the drawing's foot, where the play pill sits (the
         owner's pick A after v324), so raised on the pointerdown it took the
         click meant for the pill: "I would have to push play to play. I
         thought that was a play button." The tap plays; the bar follows it. */
      var peekAfter = false;
      stage.addEventListener('pointerdown', function (e) {
        peekAfter = false;
        if (e.target.closest('.skfull')) return;
        var bx = stage.querySelector('.skribl-inline'), pl = bx && bx._skriblInline;
        if (pl && bx.contains(e.target) && pl.state().state !== 'playing') { peekAfter = true; return; }
        peek(false);
      });
      /* CAPTURE: the player stops its click from bubbling (a post inside a
         link must not navigate), so the stage hears it on the way down -- by
         then the click has its target, and the bar cannot take it. */
      stage.addEventListener('click', function () {
        if (peekAfter) { peekAfter = false; peek(false); }
      }, true);
      /* STICKY ONLY FOR A KEYBOARD, and this is the line that actually pinned
         the bar. A tap on the artwork moves focus INTO the stage (the player
         element carries tabindex="0"), so `focusin` fired on every tap and
         asked for the sticky peek -- which clears the timer the pointerdown
         just armed and arms nothing in its place. The bar was up for good,
         whatever the timer's own guard said.

         The distinction the sticky peek exists for is a keyboard one: a bar
         must not vanish from under a tab key. So ask which kind of focus this
         is, and let a finger have the ordinary fading peek. */
      stage.addEventListener('focusin', function (e) {
        /* A tap focuses the player on its way down: that is the tap above,
           and its bar comes after the click. */
        if (peekAfter && !keyboardFocus(e.target)) return;
        peek(keyboardFocus(e.target));
      });
      stage.addEventListener('focusout', function () {
        if (!stage.contains(document.activeElement)) peek(false);
      });
      /* MOVING THE POINTER IS THE ONLY THING THAT SUMMONS THE BAR WHILE A
         DRAWING PLAYS, which is what makes this a player rather than a grid
         tile. fullbar.css hands the playing case over to `.ctl-on` (its hover
         rule is scoped to `:not(.is-playing)`), so without this the bar could
         only be raised by a click, and a viewer who let it fade would have to
         press the picture -- which pauses it -- to get the controls back.

         A MOVE, NOT A POSITION. `:hover` is a state and has no clock; movement
         is an event and can re-arm one. Park the mouse and the 2.6s timer runs
         out and the drawing gets its card back; twitch it and the bar returns.
         That is what a video player does and what a still pointer should mean.

         THROTTLED, AND THIS IS NOT OPTIONAL. peek() writes a class and resets a
         timer, and pointermove fires per frame while a mouse is moving -- the
         churn the speed button was lost to, on the element the speed button is
         in. One call per 200ms is finer than any fade a person can perceive and
         coarse enough to cost nothing.

         ONLY WHILE PLAYING. At rest the card is a thumbnail and hover owns the
         reveal, so re-arming here would fight that selector and leave a stopped
         card's bar cycling on a timer nobody asked for.

         NO POLLING TICK, still: peek(false) CLEARS and re-arms, so anything
         calling it on a BEAT re-arms it forever and a stopped card's bar never
         recedes. Real movement is not a beat -- it stops when the person does,
         which is exactly the signal wanted here. */
      var moveT = 0;
      stage.addEventListener('pointermove', function (e) {
        if (!stage.classList.contains('is-playing')) return;
        if (e.pointerType === 'touch') return;
        var now = Date.now();
        if (now - moveT < 200) return;
        moveT = now;
        peek(false);
      });
      /* The fade is armed by the tap that raises the bar, by `focusout`, and by
         the pointer coming to rest above; it survives the replay ending because
         the timer is wall-clock rather than playback. The bar's own clock is
         fullbar.js's business. */
    }
    return art;
  }

  /* ANYWHERE ON A CARD OPENS IT, where the host has said where (opensTpl;
     a card then carries data-open). A tap or a click on a card's own ground
     -- its title, its words, its time and plays, the space between them --
     opens the card's address, as its title does. What does a thing of its
     own keeps it: the drawing and its row (the stage) play, scrub and go
     full screen; the author's link opens the person; ⋯ opens its menu;
     "more" opens the caption; any other link or control does its own. A
     press that moved is a drag, not a tap, and a click that ends a text
     selection opens nothing, a link's included. With Ctrl, ⌘ or Shift, or
     the middle button, it opens in a new tab, as a link would. */
  var OWN = 'a, button, input, textarea, select, label, summary, [role="button"], [role="slider"], [role="group"], [tabindex], .tileStage';
  var press = null;
  list.addEventListener('pointerdown', function (e) { press = { x: e.clientX, y: e.clientY }; }, true);
  /* A keyboard's click (Enter on a link) has no press behind it (detail 0). */
  function moved(e) {
    return e.detail > 0 && !!press && Math.abs(e.clientX - press.x) + Math.abs(e.clientY - press.y) > 6;
  }
  function selectedIn(card) {
    var s = window.getSelection ? window.getSelection() : null;
    return !!s && !s.isCollapsed && !!String(s).trim() && (card.contains(s.anchorNode) || card.contains(s.focusNode));
  }
  /* The card a tap on its own ground opened, or null. */
  function tapped(e) {
    var card = e.target && e.target.closest ? e.target.closest('.tile[data-open]') : null;
    if (!card || e.defaultPrevented) return null;
    var own = e.target.closest(OWN);
    if (own && card.contains(own)) return null;
    if (moved(e) || selectedIn(card)) return null;
    return card;
  }
  list.addEventListener('click', function (e) {
    var card = e.target && e.target.closest ? e.target.closest('.tile[data-open]') : null;
    if (!card) return;
    var a = e.target.closest('a');
    if (a && card.contains(a)) {
      /* A drag that selected words, ending on a link, is a selection. */
      if (moved(e) && selectedIn(card)) e.preventDefault();
      return;
    }
    if (e.button !== 0 || !tapped(e)) return;
    var url = card.getAttribute('data-open');
    if (e.ctrlKey || e.metaKey || e.shiftKey) window.open(url, '_blank', 'noopener');
    else window.location.assign(url);
  });
  list.addEventListener('auxclick', function (e) {
    if (e.button !== 1) return;
    var card = tapped(e);
    if (card) window.open(card.getAttribute('data-open'), '_blank', 'noopener');
  });

  /* One page of the listing. `reset` starts from the top with a clean grid —
     a retry after a response that failed mid-way must not double every row —
     and otherwise the page is appended after the cursor the last one gave. */
  function load(reset) {
    /* A RESET IS THE PERSON'S LATEST INTENT AND IS NEVER DROPPED.
     *
     * This was `if (loading) return`, which discarded it: tapping Hot, or
     * typing, while the first listing was still in flight set `sort`/`query`
     * and then threw the reload away, and nothing re-issued it when the old
     * request settled. The grid then rendered the OLD answer under a bar
     * saying Hot, or under a search term it had never sent -- routinely, on a
     * slow connection.
     *
     * So only PAGING is guarded here, against a double tap on Load more. A
     * reset always goes, and the generation below makes the superseded
     * response harmless. */
    if (loading && !reset) return;
    var myGen = ++gen;
    loading = true;
    errEl.hidden = true;
    empty.hidden = true;
    more.disabled = true;
    if (reset) {
      cursor = null;
      /* The captions being taken away stop being watched with them, and so
         do their cards. */
      if (capWatch) capWatch.disconnect();
      if (footWatch) footWatch.disconnect();
      while (list.firstChild) list.removeChild(list.firstChild);
    }
    var url = api + '?limit=' + PAGE + '&sort=' + sort + scope
            + (query ? '&q=' + encodeURIComponent(query) : '')
            + (cursor ? '&cursor=' + encodeURIComponent(cursor) : '');
    if (noneEl) noneEl.hidden = true;
    return fetch(url, { credentials: 'same-origin' })
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (body) {
        /* SUPERSEDED: a newer load has started, so this answer describes a
           sort or a search the person has already moved on from. Drop it
           without touching the grid, the cursor or the loading flag -- the
           newer request owns all three now. */
        if (myGen !== gen) return;
        var items = (body && body.items) || [];
        for (var i = 0; i < items.length; i++) list.appendChild(tile(items[i]));
        if (items.length) { window.SkriblInline.mount(list); shapeCards(); }
        cursor = (body && body.next_cursor) || null;
        more.hidden = !cursor;
        emptyStates();
      })
      .catch(function () {
        if (myGen !== gen) return;
        errEl.hidden = false;
        more.hidden = true;
      })
      .then(function () {
        /* The stale arm must not clear the flag either: the live request is
           still running and would be left thinking nothing is in flight. */
        if (myGen !== gen) return;
        loading = false;
        more.disabled = false;
      });
  }

  /* Two empty states: nothing in the gallery at all, and nothing that
     matches what was typed. */
  function emptyStates() {
    empty.hidden = list.children.length > 0 || !!query;
    if (noneEl) noneEl.hidden = list.children.length > 0 || !query;
  }

  /* ---- Back to a gallery kept in memory --------------------------------
     A DRAWING DELETED IN THE LIBRARY CAME BACK WITH THE GALLERY. Safari and
     Chrome can keep a whole page for Back (the back-forward cache) and
     restore it, tiles, scroll and all, without running a line of this file
     again; so Gallery, Library, Delete, Back showed the deleted drawing,
     looking playable until it was tapped. (The other half was the listing,
     which a Back load read from the browser's own copy until the server
     said no-store: routes.py, list_skribls.)

     So a restored page asks the listing again and takes off the tiles it no
     longer names. Nothing is added and nothing else is rebuilt, so the
     place in the grid is kept. An absence only means "gone" where the answer
     covers the tile: the whole list came back, or, newest first (an order
     that cannot reshuffle), the tile sits above one the answer does name.
     Hot reorders by plays, so there only the whole list can say. */
  window.addEventListener('pageshow', function (e) {
    if (!e.persisted || !list.children.length) return;
    var tiles = Array.prototype.slice.call(list.children);
    var myGen = gen;
    fetch(api + '?limit=' + Math.min(100, tiles.length + PAGE) + '&sort=' + sort + scope
          + (query ? '&q=' + encodeURIComponent(query) : ''), { credentials: 'same-origin' })
      .then(function (r) {
        if (!r.ok) throw new Error('HTTP ' + r.status);
        return r.json();
      })
      .then(function (body) {
        if (myGen !== gen) return;       /* a newer load owns the grid now */
        var named = {}, items = (body && body.items) || [];
        for (var i = 0; i < items.length; i++) named[items[i].id] = true;
        var judged = 0;                  /* tiles before this index can be judged */
        if (!(body && body.next_cursor)) judged = tiles.length;
        else if (sort === 'new') {
          for (var j = tiles.length - 1; j >= 0; j--) {
            if (named[tiles[j].getAttribute('data-id')]) { judged = j; break; }
          }
        }
        for (var k = 0; k < judged; k++) {
          if (!named[tiles[k].getAttribute('data-id')]) list.removeChild(tiles[k]);
        }
        emptyStates();
      })
      .catch(function () { /* the tiles stay; a tap on a gone one says so */ });
  });

  /* ---- the report sheet ------------------------------------------------
     A report is a row in the operator's queue (POST /api/skribls/<id>/report),
     never an action on the post, and the sheet's words say so. One sheet for
     the page, opened per tile; lib/modalfocus.js owns focus. 429 and any
     other refusal are said in the sheet, which stays open for another try. */
  var sheet = part('reportSheet');
  var form = part('reportForm');
  var note = part('reportNote');
  var status = part('reportStatus');
  var send = part('reportSend');
  var csrf = root.getAttribute('data-skribl-csrf');
  var reporting = null;       /* { id, button } while the sheet is open */

  function say(msg, bad) {
    status.textContent = msg || '';
    status.hidden = !msg;
    status.classList.toggle('error', !!bad);
  }

  /* ---- THE CARD MENU ------------------------------------------------------
     One element for the whole grid, built on first use and moved to whichever
     button asked for it.

     VIEWER ACTIONS ONLY, and the owner ones cannot be honoured here. This
     page does not know who you are: `data-skribl-me` is emitted by the LIBRARY
     template and not this one, so the card cannot tell your Skribl from
     anybody else's. And there is no Edit: `PATCH /api/skribls/<id>` accepts
     exactly one field, visibility, because a posted Skribl's payload is
     immutable by design.

     Both owner actions exist on /library, where the page does know whose
     profile it is. Wiring them here needs the gallery route to pass the
     signed-in id, which carries a real authorisation question. */
  var menuEl = null, menuFor = null, menuOpener = null;

  function closeMenu(refocus) {
    if (!menuEl || menuEl.hidden) return;
    menuEl.hidden = true;
    if (menuOpener) {
      menuOpener.setAttribute('aria-expanded', 'false');
      if (refocus) menuOpener.focus();
    }
    menuFor = null; menuOpener = null;
  }

  /* The menu's own glyphs, in the stroked 24-box every other icon on this page
     is drawn in. Same four the editor's sheet uses for the same four ideas:
     an arrow leaving a frame for Open, two linked rings for a link, a node
     graph for Share, a flag for Report. `.cmItem svg` caps them at 18px --
     the mistake the old caption mark made (a glyph with no size fills its
     box) is one rule away at all times. */
  var MENU_ICON = {
    open: '<path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>'
        + '<polyline points="15 3 21 3 21 9"/><line x1="10" y1="14" x2="21" y2="3"/>',
    link: '<path d="M10 13a5 5 0 0 0 7.54.54l3-3a5 5 0 0 0-7.07-7.07l-1.72 1.71"/>'
        + '<path d="M14 11a5 5 0 0 0-7.54-.54l-3 3a5 5 0 0 0 7.07 7.07l1.71-1.71"/>',
    share: '<circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/>'
        + '<circle cx="18" cy="19" r="3"/><line x1="8.6" y1="10.5" x2="15.4" y2="6.5"/>'
        + '<line x1="8.6" y1="13.5" x2="15.4" y2="17.5"/>',
    flag: '<path d="M4 15s1-1 4-1 5 2 8 2 4-1 4-1V4s-1 1-4 1-5-2-8-2-4 1-4 1z"/>'
        + '<line x1="4" y1="22" x2="4" y2="15"/>'
  };
  function menuGlyph(name) {
    return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor"'
      + ' stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"'
      + ' aria-hidden="true" focusable="false">' + MENU_ICON[name] + '</svg>';
  }

  /* THE GLYPH IS MARKUP AND THE LABEL IS NOT, which is the whole reason the
     words go in through `textContent` on a span of their own rather than into
     the same innerHTML as the icon. A title or a caption is somebody else's
     text; this menu's labels are ours today and the next item added here may
     not be. One habit, kept where it costs nothing. */
  function menuItem(label, onPick, hook, glyph) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'cmItem' + (hook ? ' ' + hook : '');
    b.setAttribute('role', 'menuitem');
    if (glyph) b.innerHTML = menuGlyph(glyph);
    var t = document.createElement('span');
    t.textContent = label;
    b.appendChild(t);
    b.addEventListener('click', function () { closeMenu(false); onPick(); });
    return b;
  }

  function buildMenu() {
    var m = document.createElement('div');
    m.className = 'cardMenu';
    m.setAttribute('role', 'menu');
    m.hidden = true;
    /* ARROW KEYS MOVE, ESCAPE LEAVES, and the focus goes back to the button
       that opened it -- a menu that dumps focus at the top of the document is
       a menu a keyboard cannot use twice. */
    m.addEventListener('keydown', function (e) {
      var items = [].slice.call(m.querySelectorAll('.cmItem'));
      var i = items.indexOf(document.activeElement);
      if (e.key === 'Escape') { e.preventDefault(); closeMenu(true); return; }
      if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
        e.preventDefault();
        var n = e.key === 'ArrowDown' ? i + 1 : i - 1;
        if (n < 0) n = items.length - 1;
        if (n >= items.length) n = 0;
        if (items[n]) items[n].focus();
      }
    });
    /* IN THE SECTION, NOT ON <body>: on a host's page the menu wears the
       section's own look (its sheet is scoped to the section's root), and on
       /gallery nothing between the two is positioned, so it sits where it
       always did. */
    root.appendChild(m);
    return m;
  }

  /* `sayOn`, NOT `say`. This file already had a module-level `say(msg, bad)`
     for the report sheet's status line, and a second `function say` in the same
     scope does not shadow it locally -- the later declaration hoists and wins
     for EVERY caller. So openReport's own `say('')` started calling this one
     with a button of '' and threw before it reached SkriblModal.open, and the
     only symptom was two a11y rows saying focus never entered the sheet.
     Nothing reported a redefinition; JavaScript does not consider it an error. */
  function sayOn(button, msg) {
    /* WHAT IT SAID BEFORE IS WHAT IT GOES BACK TO, read off the button here
       rather than passed in. Both callers passed the literal 'More', which is
       not this button's name: it is "More for <title>", so a screen reader can
       tell twenty-four of them apart. Every Copy link renamed one of them to
       plain "More" and left it that way. */
    if (!button._rest) {
      button._rest = { tip: button.getAttribute('data-tip') || button.title || '',
                       name: button.getAttribute('aria-label') || '' };
    }
    var rest = button._rest;
    button.title = msg;
    button.setAttribute('aria-label', msg);
    var live = part('galleryStatus');
    if (live) live.textContent = msg;
    clearTimeout(button._t);
    button._t = setTimeout(function () {
      button.title = rest.tip;
      if (rest.name) button.setAttribute('aria-label', rest.name);
    }, 1600);
  }

  function openMenu(item, button) {
    if (menuFor === item.id && menuEl && !menuEl.hidden) { closeMenu(true); return; }
    if (!menuEl) menuEl = buildMenu();
    menuEl.innerHTML = '';
    /* Substituted, not assembled -- the same move the poster makes, so a host
       running the blueprint under a url_prefix gets a correct link without
       this file knowing the route. */
    var tpl = root.getAttribute('data-skribl-player') || '';
    /* WITH THE HOST'S ADDRESS (opensTpl), Open goes there, in this tab as a
       tap on the card does, and it is the link Copy link and Share give: the
       drawing's page on the host's site. Without, the player's page, in a
       new tab, as always. */
    var opens = opensFor(item.id);
    var url = opens || location.origin + tpl.replace('__ID__', encodeURIComponent(item.id));

    menuEl.appendChild(menuItem('Open', function () {
      if (opens) window.location.assign(opens);
      else window.open(url, '_blank', 'noopener');
    }, '', 'open'));
    /* ONE COPY IMPLEMENTATION, AND IT ANSWERS WHETHER THE TEXT ARRIVED.
       lib/postedui.js owns it; a handler that reports success from both arms
       of a promise is PRESEAL-002, and it shipped once already. */
    menuEl.appendChild(menuItem('Copy link', function () {
      var copier = window.SkriblPostedUI && window.SkriblPostedUI.copyText;
      if (!copier) { sayOn(button, "Couldn't copy the link"); return; }
      copier(url).then(function (ok) {
        sayOn(button, ok ? 'Link copied' : "Couldn't copy the link");
      });
    }, '', 'link'));
    /* Share only where the platform has one. A "Share..." that silently does
       nothing is worse than an item that is not there. */
    if (navigator.share) {
      menuEl.appendChild(menuItem('Share\u2026', function () {
        navigator.share({ title: item.title || 'A Skribl', url: url })
          .catch(function () {});
      }, '', 'share'));
    }
    var hr = document.createElement('div');
    hr.className = 'cmDiv';
    menuEl.appendChild(hr);
    /* `cmReport` is a HOOK, not a style: verify_a11y's modal census drives the
       real path to the report sheet, and that path is now two clicks. A recipe
       that matched the word would break the day the word changes. */
    menuEl.appendChild(menuItem(
      button.getAttribute('data-reported') === '1' ? 'Reported' : 'Report',
      function () { openReport(item.id, button); }, 'cmReport danger', 'flag'));

    /* PLACED AGAINST THE VIEWPORT, not just below the button: a card in the
       last row would otherwise open a menu below the fold. */
    menuEl.hidden = false;
    var r = button.getBoundingClientRect();
    var mh = menuEl.offsetHeight, mw = menuEl.offsetWidth;
    var top = r.bottom + 6;
    if (top + mh > window.innerHeight - 8) top = Math.max(8, r.top - mh - 6);
    var left = Math.min(r.right - mw, window.innerWidth - mw - 8);
    /* Written against the page -- or, on a host's page that holds the section
       inside a box with a position of its own, against that box, whose edges
       are taken off so the menu still opens at its button. On /gallery nothing
       is positioned, so it is the page, as it always was. */
    var cb = menuEl.offsetParent, ox = window.scrollX, oy = window.scrollY;
    if (cb && cb !== document.documentElement
        && !(cb === document.body && getComputedStyle(cb).position === 'static')) {
      var cr = cb.getBoundingClientRect();
      ox = cb.scrollLeft - cr.left - cb.clientLeft;
      oy = cb.scrollTop - cr.top - cb.clientTop;
    }
    menuEl.style.top = (top + oy) + 'px';
    menuEl.style.left = (Math.max(8, left) + ox) + 'px';

    menuFor = item.id; menuOpener = button;
    button.setAttribute('aria-expanded', 'true');
    var first = menuEl.querySelector('.cmItem');
    if (first) first.focus();
  }

  document.addEventListener('click', function (e) {
    if (menuEl && !menuEl.hidden && !menuEl.contains(e.target)) closeMenu(false);
  });
  window.addEventListener('resize', function () { closeMenu(false); });
  /* A menu pinned to a button that has scrolled away points at nothing. */
  window.addEventListener('scroll', function () { closeMenu(false); }, true);

  function openReport(id, button) {
    reporting = { id: id, button: button };
    form.reset();
    /* Already reported from this page: the sheet opens as the record of
       that, with nothing to send. The button stays focusable (it is where
       focus returns on close — a disabled button cannot take it). */
    var done = button.getAttribute('data-reported') === '1';
    say(done ? 'You already reported this one. Thanks.' : '');
    send.disabled = done;
    if (window.SkriblSheetSwipe) window.SkriblSheetSwipe.cancelSlide(form);
    sheet.classList.remove('closing');
    sheet.hidden = false;
    if (window.SkriblSheetSwipe) window.SkriblSheetSwipe.slideIn(form);
    if (window.SkriblModal) window.SkriblModal.open(sheet, button);
  }

  /* ON A PHONE IT IS A BOTTOM SHEET (#19): the grab bar closes it, a swipe
     down closes it, and every close eases down with its dim -- the same
     lib/sheetswipe.js every other bottom sheet uses. On a desktop it is a
     centred card, which slideOut() recognises and simply hides. Focus is
     handed back first, so a keyboard close is not left waiting on a slide. */
  function closeReport() {
    if (sheet.hidden || sheet.classList.contains('closing')) return;
    if (window.SkriblModal) window.SkriblModal.close(sheet);
    reporting = null;
    var gone = function () { sheet.hidden = true; sheet.classList.remove('closing'); };
    sheet.classList.add('closing');
    if (window.SkriblSheetSwipe) window.SkriblSheetSwipe.slideOut(form, { done: gone });
    else gone();
  }
  if (window.SkriblSheetSwipe) {
    window.SkriblSheetSwipe.attach(form, { handle: form.querySelector('.pm-grab'), close: closeReport });
  }

  part('reportCancel').addEventListener('click', closeReport);
  sheet.addEventListener('click', function (e) { if (e.target === sheet) closeReport(); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && !sheet.hidden) { e.preventDefault(); closeReport(); }
  });

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    if (!reporting || send.disabled) return;
    var reason = (form.querySelector('input[name=reason]:checked') || {}).value;
    if (!reason) { say('Pick a reason.', true); return; }
    var target = reporting;
    var headers = { 'Content-Type': 'application/json' };
    if (csrf) headers['X-Skribl-CSRF'] = csrf;
    send.disabled = true;
    say('Sending…');
    /* The route is the listing's URL plus the id, exactly as the poster URL
       is built from the macro's: no path assembled from a literal, so a
       url_prefix is honoured. */
    fetch(api + '/' + encodeURIComponent(target.id) + '/report', {
      method: 'POST', headers: headers, credentials: 'same-origin',
      body: JSON.stringify({ reason: reason, note: note.value.trim() })
    }).then(function (r) {
      if (r.status === 429) throw new Error('Too many reports from here right now. Try again later.');
      if (!r.ok) return r.json().catch(function () { return {}; })
        .then(function (j) { throw new Error(j.error || ('Could not send (HTTP ' + r.status + ').')); });
      return r.json();
    }).then(function () {
      /* SAID ON THE TILE, WITHOUT EATING THE CONTROL. `target.button` is the
         tile's ••• , so writing a word into it replaces a 34px glyph with text
         that does not fit and labels a menu opener with the last thing done
         through it. The mark stays an ATTRIBUTE, and the record is said where
         the reader looks: the menu's flag reads Reported, and the sheet opens
         with nothing left to send. */
      target.button.setAttribute('data-reported', '1');
      say('Thanks. The people who run this site will look at it.');
      send.disabled = true;
    }).catch(function (err) {
      say(err.message || 'Could not send the report.', true);
      send.disabled = false;
    });
  });

  /* ---- New / Hot, and the search box --------------------------------- */
  var tabs = root.querySelectorAll('.tabs .tab[data-sort]');
  Array.prototype.forEach.call(tabs, function (tab) {
    tab.addEventListener('click', function () {
      var want = tab.getAttribute('data-sort') === 'hot' ? 'hot' : 'new';
      if (want === sort) return;
      sort = want;
      Array.prototype.forEach.call(tabs, function (t) {
        var on = t === tab;
        t.classList.toggle('active', on);
        t.setAttribute('aria-pressed', String(on));
      });
      if (subEl) subEl.textContent = sort === 'hot'
        ? 'Most played in the last seven days. Tap one to watch it come alive.'
        : 'Skribls people chose to show. Tap one to watch it come alive.';
      load(true);
    });
  });
  var find = part('galleryFind');
  var qEl = part('galleryQ');
  var qTimer = null;
  function search() {
    var words = (qEl.value || '').trim().slice(0, 80);
    if (words === query) return;
    query = words;
    load(true);
  }
  find.addEventListener('submit', function (e) { e.preventDefault(); clearTimeout(qTimer); search(); });
  qEl.addEventListener('input', function () { clearTimeout(qTimer); qTimer = setTimeout(search, 350); });

  part('galleryRetry').addEventListener('click', function () { load(true); });
  /* LOAD MORE ASKS FOR THE NEXT PAGE, so with no cursor there is none to ask
     for. load(false) without one sent no cursor, fetched page one again and
     appended it: the owner's "it just adds another copy" on the stand-in's own
     More (Nov 10), which this button would do too to a press that comes while
     it is hidden (a script's, a stale tap's). */
  more.addEventListener('click', function () { if (cursor) load(false); });
  /* WORDS ALREADY IN THE BOX COUNT. The box is in the page's own HTML and
   * this script is deferred, so on a slow phone a person can type before
   * anything here listens, and a browser that restores fields on Back puts
   * the last words there itself. The first listing asks for them, so the grid
   * never shows everything under a search it ignored (found by the v323
   * seal's second release run; verify_hot HOT 5c). */
  query = (qEl.value || '').trim().slice(0, 80);
  load(true);
})();

/* THE BOOT FLAG, and it must stay last (harness/browsing.py waits on it). */
window.__skriblBoot = Object.assign(window.__skriblBoot || {}, { gallery: true });
