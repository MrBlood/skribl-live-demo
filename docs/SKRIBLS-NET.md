# Mounting Skribl in skribls.net: what the real site needs

> **History since Dec 13** (the owner: "Yes, blooby.app only"): Blooby is the
> one home, and Skribl is its drawing engine, never mounted in another site
> (WORKING-AGREEMENTS.md, *Blooby is the one home*). Read this for why
> Skribl's seams are shaped as they are, not as a plan.

Written from a saved copy of a real skribls.net page (a profile, with its own
`style.css`, `app.js`, `composer.js`, `composer-core.js` and
`infinitescroll.js`), served locally with a real Skribl in-post player placed
in a post's media slot, and driven in a browser (v316). Checked again after
v322 against the source of the signed-in Home page and its `threadcompose.js`:
a Pad post and a Flip post, put in by Skribl's own macros and photographed in
every state of the player, dark and light, phone and desk. No server code was
available, so what follows about the server is inferred from the client and
says so.

## What the site is

* **Flask with Flask-WTF.** The page carries `<meta name="csrf-token">` and a
  `csrf_token` hidden input in every form, in the signed format Flask-WTF's
  `generate_csrf()` produces. `composer.js` names `app/utils/embeds.py`.
* **No strict Content-Security-Policy** in the page (inline `onsubmit=`
  handlers are used). If one is added later, Skribl's pages keep their own; see
  INTEGRATION.md, "Your site's security headers".
* **The composer is a server-side form, and on Home it writes threads.**
  `#thread-form` posts to `/compose/thread`: one or more parts, each a
  `seg_body` of up to 1,000 characters (`data-max`) with its own row of tools
  (up to four photos resized in the browser, a video, emoji, a GIF, a poll)
  whose fields are named `seg{i}_…` in the parts' order. Save draft submits the
  same form to `/drafts/thread`. It submits natively, so the Skribl rides in a
  hidden field and the site's view calls `skribl.create_post()` in the same
  commit as its own post row: the shape `examples/host_app/` demonstrates.
* **Posts** are `article.post[data-href]` in `main.feed`; a post's words and
  media sit in `.reveal-wrap`. Photos go in `.post-media`, which is a frame (a
  1px border, 16px corners, `overflow: hidden`); an uploaded video sits beside
  it in `.video-embed.video-upload`, which turns that frame off because the
  video brings its own. A Skribl goes in the way a video does (item 3).
* **Theme** is `data-theme` on `<html>`, and the site defines every token the
  in-post player reads (`--bg-elev`, `--border`, `--radius`, `--accent`,
  `--accent-2`) for dark and light. The player followed the light theme on
  the saved page with nothing added.
* **Media** is served from `media.skribls.net`, a separate origin.

## What was checked, and what it found

| Check | Result |
|---|---|
| Class names shared between the site's CSS and the player's | only `.on`, scoped on both sides: no clash |
| The player in a post, dark and light, desktop and phone | fits the post, follows the theme |
| The player inside `.post-media` (after v322) | **a frame inside a frame**, and the line under the drawing ran into the frame's edges (0px): placed like a video instead, item 3 |
| The line before anybody taps, without `line_info` (after v322) | **a dotted placeholder and only "watching at 1×"** until the drawing arrives: item 3 passes it |
| Tapping the player | **navigated to the post page**: fixed in `inlineplayer.js` (v316), pinned by `verify_inline` |
| Posts added by infinite scroll | **would not play**: the site must call `SkriblInline.mount()`, below |
| Flask-WTF `CSRFProtect` on site-wide | **every post refused**: recipe in INTEGRATION.md, pinned by `verify_integration` |
| The guide's minimal example | **lost every post**: fixed in the guide (v316) |

## What skribls.net has to change

1. **Mount Skribl** with the Flask-WTF recipe in INTEGRATION.md
   (`WTF_CSRF_HEADERS` gains `X-Skribl-CSRF`; Skribl is handed
   `generate_csrf`/`validate_csrf`), and commit per request in
   `after_request` if the site does not already.
2. **In `infinitescroll.js`**, after the new cards are inserted:

       if (window.SkriblInline) window.SkriblInline.mount(sentinel.parentNode);

   beside `skriblObserveVideos()`. Without it a Skribl on page two shows its
   poster and does nothing when tapped.
3. **Render** `{{ skribl_inline_assets() }}` once in the base template's
   `<head>`, and for a post that has a drawing, the player with its size and
   its line, in `.reveal-wrap` where a video would go, NOT inside
   `.post-media`:

       <div class="skribl-embed">
         {{ skribl_inline(post.skribl_id, canvas_w=sk.canvas_w,
                          canvas_h=sk.canvas_h, line_info=sk.line) }}
       </div>

   with one rule in the site's stylesheet, the photo frame's own margin:
   `.skribl-embed { margin: 8px 0; }`. `post` is the site's post and `sk` is
   Skribl's own post for its `skribl_id` (a `SkriblPost`, by `public_id`; the
   listing JSON carries the same three keys). A drawing deleted since leaves
   `sk` empty: the box still renders, without its shape or numbers, and says so
   when tapped.
   * **Why not `.post-media`.** The player draws its own frame from the same
     tokens the photo frame uses (`--border`, `--radius`), so in there the
     drawing had two, and the line under it ran into the frame's edges: the
     loop button touched it, 0px. Beside it, the drawing is framed exactly like
     a photo and its line sits under it on the post, the way the site already
     treats a video.
   * **`line_info`** lets the line say "Drawn in 15 sec" (a Flip: "12 pages")
     and show the drawing's shape before anybody taps. Without it the line is a
     dotted placeholder and "watching at 1×" until the drawing arrives.
     INTEGRATION.md has carried it since v322; this list had not.
4. **Composer**: ONE Skribl button in each part's row of tools, beside GIF,
   that opens the Pad in compose mode (Flip is one ⋯ tap away inside it, v316)
   and fills a hidden field in that part; the overlay is full-screen on a phone
   and floats no close of its own (the editor's header has one). Three things
   in `threadcompose.js` and behind it then have to know about the drawing:
   * `refresh()` renames every part's fields to `seg{i}_…` in the parts'
     order, so the drawing's field joins them as `seg{i}_skribl`, or
     reordering a thread hands the drawing to the wrong part.
   * The same `refresh()` decides whether Post is enabled: a part whose only
     content is a drawing has to count, or a post that is only a drawing keeps
     Post disabled.
   * The view behind `/compose/thread` calls `skribl.create_post()` for each
     part that carries one.

   The drawing's preview in the part, `skribl_inline_draft()` filled by
   `SkriblInline.attach()`, takes the drawing's shape by itself and stays
   short enough to keep Post on the screen (the owner's B, after the post box
   mock): nothing to add for it.

   The first time someone opens it on a device, once the Pad's empty canvas
   has written its words, the snail draws itself faintly above them (Flip,
   the first time it is opened there: a ball, once of its own, that bounces
   three times, splats and is gone) and goes at the first stroke: the editor
   decides that in
   compose mode and fetches the drawing only then (lib/handwords.js), so
   nothing to add for that either.

   Leave the part's words alone: the drawing follows them the way a photo does
   (as Skribl's own demo feed has since v321), so there is no `[skribl]`
   marker to keep out of the 1,000 characters.

5. **Author it.** The view that publishes calls
   `skribl.create_post(payload, author_id=<the signed-in user's id>)`, and the
   blueprint is mounted with `current_user_id`. That id is what puts the post
   in the author's `/library` on every device they sign in on; a post created
   without it is anonymous and appears in nobody's Library.
6. **Drafts must carry the drawing.** "Add to post" publishes nothing: the
   drawing lives in the open page until Post, so an abandoned post leaves no
   Skribl, no Library entry and no spent quota behind. The flip side is that a
   tab closed before Post loses it, and the compose editor keeps no draft of
   its own on purpose. Save draft submits the whole form to `/drafts/thread`,
   so a part's `seg{i}_skribl` travels with it; the view behind it has to keep
   that field, and reopening the draft has to hand it back
   (`pad.setPayload(payload, editor)`) before the Skribl button is pressed.
   The composer's own copy in `localStorage` keeps the parts' words only, as
   it does for photos.
7. **Saved drafts come with the mount** (v316). Signed in, the Pad's and
   Flip's ⋯ Save draft keeps a drawing on the author's account, and ⋯ Open a
   draft… inside the composer puts it back on the canvas, ready to Add to post.
   Nothing to build for it beyond item 1 (the `current_user_id` and CSRF it
   already needs) and the migration that creates `skribl_drafts`. This is
   separate from item 6: a saved Skribl draft outlives any one post; the
   composer's draft of a POST still has to carry its own hidden field.

8. **Name the way home.** Mount with `home_url` set to the timeline and
   `home_label="skribls.net"` (INTEGRATION.md, "The way back to your site"):
   once a drawing has posted, the Post sheet then offers "Back to
   skribls.net" beside Make another. Without it the card has no way back
   but closing it (the owner: "if this sits in a social media site, how do
   you get back to the timeline?").

9. **Join the two light/dark switches.** The site keeps its choice in
   `localStorage` as `skribl-theme` (its toggle, and the script in its
   `<head>`); Skribl keeps its own as `skribl_theme_v1` (`lib/theme.js`:
   light, dark or system). Mounted on the same origin they sit side by side
   and never meet. While nobody has picked, both follow the phone; but someone
   who picks dark on the site while their phone is light gets the Pad and Flip
   in light, inside a dark site. The simple join: the site's toggle writes
   Skribl's key too, beside its own (`localStorage.setItem('skribl_theme_v1',
   next)`), and every Skribl page follows, Flip included when a Flip draft is
   opened from the Pad's list inside the composer. Passing `?theme=` on the
   composer's `src` covers the Pad only: that hand-over to Flip drops it, and
   Flip comes up in the phone's own setting. (Seen in the mock of Skribl
   inside skribls.net, Nov 2026; the owner asked for it on this list.)
   Since the Skribl site's Settings there is a documented seam for the whole
   join: the site's pages include Skribl's head boot and `lib/theme.js`, and
   its toggle calls `SkriblTheme.set()` (INTEGRATION.md, "Skribl's theme on
   your pages"); the boot says `data-theme="light"` or `"dark"`, as this
   site's own CSS already reads it.

10. **Let the author choose the Skribls gallery** (the owner's pick A, Nov
    2026, FUTURE 6ah). Open the Pad with `?compose=1&gallery=1` (Flip keeps
    it on the ⋯ switch). The sheet then shows "Show in the Skribls gallery",
    off, and once it is ticked a gallery caption opens under it; "Viewers
    start at" is there either way. The payload handed back says
    `"visibility": "public"` and carries the caption only when it is ticked.
    The view behind `/compose/thread` keeps what it says: it drops any other
    `visibility`, so an unticked drawing is in the post only (reachable by its
    link, listed nowhere), and takes the part's words for an empty caption.
    `examples/host_app/app.py` `compose()` is that view, and
    `harness/verify_example.py` posts one each way.

11. **Do Skribl's file work when the server starts.** Skribl strips and
    compresses its own scripts and styles once in each server process, and
    the first person to open the composer after a deploy waits for all of it
    (8.8 s of server work for the Pad's files on the live demo). Where the
    site runs gunicorn, its `post_worker_init` calls
    `skribl.warm_assets(worker.wsgi, tick=worker.notify)`; the site's server
    code was not seen, so this is said as an if (INTEGRATION.md, "The file
    work before the first visitor").

12. **A Skribls section** (FUTURE 6ah; the owner's B, after v330: "one
    gallery, two doors"): Skribl's own Gallery, every public skribl from both
    doors, in the site's own frame. Three parts, all worked in
    `examples/host_app`:
    - **Names.** Mount with `author_resolver` returning what the post head
      already shows (`display_name`, `username`, `avatar_url`, `url`,
      `verified`). Without it Skribl's own gallery calls the site's people
      "Anonymous".
    - **The way back to the post.** Mount with `source_resolver`: it gets
      the public ids on a page of the listing at once and returns
      `{public_id: post URL}`: one `WHERE skribl_id IN (...)` on the site's
      own posts, by the public id each keeps (`post.skribl_id`, item 3).
      Return only posts any viewer may open. A card whose drawing is in a
      post says "From a post" and links to it; a skribl drawn in the app has
      no post, and its card says nothing more.
    - **The page.** Under the site's navigation (where it sits on the phone
      bar, under Explore or a tab of its own, is the owner's call, later),
      two macros and nothing else: `{{ skribl_gallery_assets() }}` once in
      `<head>` after `skribl_inline_assets()` (item 3), and
      `{{ skribl_gallery_section() }}` where the gallery goes, both from
      `skribl/_skribl_gallery_section.html` (INTEGRATION.md, "Skribl's own
      Gallery on your page"). That is `/gallery`'s own section: New, Hot and
      search, the cards with the ⋯ menu and Report, the caption with its
      "more", Load more. Its sheet is written to the section's own id, so the
      site's rules and its look stay out of it and it stays out of theirs;
      it follows the site's `data-theme` on `<html>`. Report works from the
      site's page as it is: `init_skribl` gives the page its token and sets
      the cookie it pairs with. One card across on a phone, two on a desk,
      as on `/gallery`. `templates/skribls.html` is exactly this.

The player needs nothing from `media.skribls.net`: its poster and payload come
from Skribl's own routes under the site's prefix.
