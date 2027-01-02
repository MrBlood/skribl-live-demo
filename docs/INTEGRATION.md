# Integrating Skribl into a Flask application

Skribl is a Flask **blueprint**. You give it a database session and, optionally,
a way to identify the current user. It does not own your app, your models, your
authentication or your templates.

Every claim on this page is exercised by `harness/verify_integration.py`, which
mounts Skribl into a throwaway host application — not into the demo — and holds
it to this contract. If the guide and the suite ever disagree, the suite is
right.

The planning record that used to live here was retired in the v263 cleanup; it lives in git history.

Mounting into skribls.net specifically: `docs/SKRIBLS-NET.md` records what the
real site's pages showed and the changes it needs.

---

## The smallest thing that works

**Getting it into your project.** Skribl is the `skribl/` directory: its
Python, templates, static files and migrations travel together, and nothing
else in this repository is needed at runtime. Copy that directory into your
project (or vendor it as a submodule) so `import skribl` resolves. It needs
Flask 3 and SQLAlchemy 2; the example below also uses Flask-SQLAlchemy, which
Skribl itself never imports. Alembic only if you run its migrations — see
"Database and migrations". `verify_integration.py` copies the directory alone
into an empty folder and runs this example there, so the claim is checked.

```python
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
import skribl
import skribl.models

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///site.db"
app.config["SECRET_KEY"] = "..."
db = SQLAlchemy(app)

# 1. Make Skribl's tables visible to YOUR metadata, so your db.create_all()
#    (or your Alembic autogenerate) sees them. Without this you get no tables
#    and NO ERROR — the first request just fails.
skribl.models.attach_to_metadata(db.metadata)

# 2. Mount it. `session` is required; everything else has a default.
skribl.init_skribl(app, session=lambda: db.session, url_prefix="/skribl")

# 3. Commit the request. Skribl flushes into YOUR transaction and never
#    commits it (see "Transaction ownership"). Without this, POST answers 201,
#    the editor says Posted!, and nothing is ever saved. after_request, not
#    teardown_request: a commit that fails must still be able to change the
#    response. Skip it on a 5xx; the rollback is the safety net for the rest.
@app.after_request
def commit_request(response):
    if response.status_code < 500:
        db.session.commit()
    return response

@app.teardown_request
def rollback_request(exc):
    db.session.rollback()

with app.app_context():
    db.create_all()
```

That is the whole integration. If your site already commits per request (most
do, one way or another), step 3 is the hook you have: it only has to run
before the response leaves. You now have:

    GET  /skribl/skribl-pad               the record-and-replay drawing editor
    GET  /skribl/flip                     the frame-by-frame animation editor
    GET  /skribl/s/<public_id>            the public player (404, same page, when the Skribl is not there)
    GET  /skribl/s/<public_id>/card.png   share-card image
    GET  /skribl/s/<public_id>/poster     the in-post poster (the drawing, or a blank); ?w=s, its small one; ?w=l, its sharp one
    POST /skribl/api/skribls              create
    GET  /skribl/api/skribls              feed listing (metadata only)
    GET  /skribl/api/skribls/<id>         one Skribl, with payload (and a counted play)
    DELETE /skribl/api/skribls/<id>       take it down: by its author, or with the revocation key
    PATCH  /skribl/api/skribls/<id>       change its visibility, on the same terms
    GET  /skribl/media/<key>              stored media, authorised per post
    GET  /skribl/feed                     PREVIEW of the in-post player — below
    GET  /skribl/library                  the profile's Skribls tab — below
    GET  /skribl/gallery                  the public gallery: every post whose author opted in; New / Hot tabs and search
    POST /skribl/api/skribls/<id>/report  report a post: one reason from a closed set, into an operator's queue
    GET  /skribl/api/drafts               the signed-in author's saved drafts (list, no payloads)
    POST /skribl/api/drafts               save a draft to the author's account
    GET|PUT|DELETE /skribl/api/drafts/<id>  one draft: open, overwrite, delete (its author only)
    PATCH /skribl/api/drafts/<id>           one draft renamed, {"title"}: the list's name and the
                                            name inside its drawing, the drawing as it was
    POST /skribl/api/moving               in Skribl's own app at an address Skribl moved from
                                            (set_moved with `bring`): its drawings' keys and its
                                            drafts, packed; {"href"} at the new address, with a token
    GET  /skribl/api/papers               the signed-in artist's wrapping papers (id and tile)
    POST /skribl/api/papers               keep a paper they drew with their account
    GET|DELETE /skribl/api/papers/<id>    one paper: its picture and drawing, or delete it (its owner only)

**`/library` is registered by the blueprint whether you want it or not**, like
`/feed`. It is the profile's Skribls tab: what you posted, searchable by title,
with a full transport — play, restart, scrub, loop, mute, full screen, copy
link — around one stage, and beside it the list, one row per post with its
poster and everything you can do to it: copy or share the link, switch it in
or out of the public gallery (`PATCH /api/skribls/<id>`), delete it, copy its
recovery key, filter by all / in the gallery / link only. This list was a
drawer inside both editors until v304 ("Your Skribls"); the editors' menu row
now links here. The stage is the
same in-post player driven through its exposed handle, so the profile cannot
disagree with the feed or with `/s/<id>` about how a drawing replays, and it
fetches ONE payload at a time. It reaches no database of its own, so leaving it
unlinked is enough if you do not want it. Until v275 it drew its own invented
tiles; `harness/verify_library.py` is what replaced the warning that used to be
here.

**Whose Skribls it shows.** When you supply `create_blueprint(current_user_id=
...)`, the page reads `GET /api/skribls?user_id=<that id>` — the listing's own
author filter, which shows an author **everything they own: public, unlisted
and private**. Unlisted stays out of every listing but the owner's own; that
is what unlisted means, and it changed in EXT-P1-12, where the filter had been
`("public", "private")`. Since unlisted is what a post gets when its author
does not tick "Show in the public gallery" — the default, so most posts — the
signed-in profile had been hiding nearly everything its owner had made, and
anyone who lost a link had no way back to their own work. Nothing widened for
anybody else: a different signed-in user, and an anonymous viewer, still see
only the public ones.

With no identity supplied (the standalone
app), it shows the list the browser kept of what it posted — the same record
the ••• menu's "Your Skribl Library" shows, unlisted posts included — and says on the
page that this is a browser's list, not an account. The two modes now answer
"what have I made" the same way, which they did not before. `/gallery` is the public
page; `/library` never was, and until the gallery existed the difference was
invisible because nothing posted from the editors was public.

`url_for("skribl.skribl_player", public_id=...)` builds links. Skribl builds its
own share URLs the same way, so they are correct under any prefix.

## Putting a Skribl inside your own posts

`/s/<id>` is a PAGE — the app shell, the full transport, ~150 KB of JavaScript.
That is right for a shared link and wrong for a feed of twenty posts. The
in-post player is the other shape:

```jinja
{% from 'skribl/_skribl_inline_player.html'
     import skribl_inline_assets, skribl_inline %}

{{ skribl_inline_assets() }}          {# once per page, in <head> #}
...
{{ skribl_inline(post.skribl_id) }}   {# once per post #}
```

`GET /skribl/feed` is that, live, over your own `GET /api/skribls`. It is a
demonstration, not a dependency: the two macros above are the product and they
work without it.

**Pass the drawing's size if you have it.** `skribl_inline` takes two optional
arguments, `canvas_w` and `canvas_h` — `post.canvas_w` and `post.canvas_h`, or
the two keys of the same name off the listing JSON:

```jinja
{{ skribl_inline(post.skribl_id, canvas_w=post.canvas_w, canvas_h=post.canvas_h) }}
```

With them, the post takes the drawing's own shape -- a 4:3 drawing has no bars
beside it, and a tall one is narrowed to fit a screen rather than barred -- and
the idle poster fills it. Without them it is cropped to the share card's full band, which for a
drawing that is not 16:9 leaves the card's own ground and its plate border
either side of the picture. They are optional because `canvasSize` is optional
in a payload and because upgrading the package must not silently change the
shape of a host's posters; both or neither, since one edge alone frames
nothing. A post written before v309 answers null for both and gets the band.

**And the line under it.** Every post shows the Pad's own line under the
drawing: a scrubber in the drawing's shape and "Drawn in 15 sec · watching at
1×" (a Flip: "12 pages · watching at 1×"), the speed in it a button, with mute
and loop beside the scrubber. It is always there, so a post is the same height
before and after the first tap. One more optional argument lets it say its
numbers before anybody presses play -- `line_info`, which is `post.line`, or
the `line` key of the listing:

```jinja
{{ skribl_inline(post.skribl_id, canvas_w=post.canvas_w, canvas_h=post.canvas_h,
                 line_info=post.line) }}
```

Without it the line says what it can until the drawing arrives. A surface
with a transport of its own passes `line=False` and keeps the 16:9 box with
mute and loop on it. The line's parts sit on layers of their own, not
wrapped in one: its buttons at `z-index` 1, the scrubber's bubble at 2 and
the speed's menu at 3. A bar of yours that posts scroll under, such as a
sticky header, wants 4 or more.

**A line that waits** (Nov 13: the Skribl site's calm card). Pass
`line_waits=True` and the line under the drawing takes no room and shows
nothing until the drawing is first played: at rest the play button says what
the line would ("drawn in 5 sec", "12 pages"), as a card with no line does, so
a feed of posts at rest is calmer and shorter. It needs `line_info`, which
holds those numbers. The first play opens the line, gliding from nothing to
its own height (what is under the post glides down with it), and it stays
open. Under Reduce Motion the room is there before anything in it is seen,
and the line only fades in. It is rendered with the post, so a waiting line
takes no room from the first paint. A Pad drawing and a Flip wait alike; with
`line=False` there is no line, so nothing waits. `verify_inline.py` reads it
opening frame by frame; `verify_seam.py` holds the source.

```jinja
{{ skribl_inline(post.skribl_id, canvas_w=post.canvas_w, canvas_h=post.canvas_h,
                 line_info=post.line, line_waits=True) }}
```

**A drawing of several hands** (Nov 19: the Skribl site's draw-backs). Some
hosts join drawings, so that one plays after another in one post, and may
replay the first one faster than it was drawn. The joined drawing's own
"drawn in" is then not how long it took. A host that knows each part's own
drawing time says so in the same `line_info`, with three more keys, all
optional:

```jinja
{{ skribl_inline(post.skribl_id, canvas_w=post.canvas_w, canvas_h=post.canvas_h,
                 line_info=dict(post.line, drawn=20000, parts=[15000, 5000],
                                people=2, by="Ana + Theo"),
                 line_waits=True) }}
```

`parts` is each hand's drawing time, in milliseconds, in the order they play,
and `drawn` their sum. The line then says "Drawn in 15 sec + 5 sec · watching
at 1×"; with more than three parts, the sum and `people` ("Drawn in 3 min by
5 people"). It never says "long pauses skipped" for such a drawing. `by` is
who they are, for the play button of a line that waits or a card with no
line: "Ana + Theo · 20 sec", and the time alone where the drawing is too
narrow for the names. It is your words, written as text, never as markup.
Without `parts` everything is as it was. What a hand is, and whose names
are said to whom, are the host's: Skribl never knows.

**A drawing a host builds and serves itself** (Nov 25: the Skribl site's
two-hands draw-backs, which keep each person's strokes in a drawing of
their own and lay one under the other as they play). Two more arguments,
both optional, and one function:

```jinja
{{ skribl_inline(post.skribl_id, canvas_w=post.canvas_w, canvas_h=post.canvas_h,
                 line_info=both_line, api=url_for('my.drawing_base'),
                 poster=url_for('my.picture', skribl_id=post.skribl_id)) }}
```

`api` is where the player asks for the drawing: it adds `/` and the id, as
it does to Skribl's own listing endpoint, and reads Skribl's envelope,
`{"skribl": <the drawing>}`. `poster` is the picture the box rests on, a card
like Skribl's own (`thumbnail`, 1200 by 630, the drawing in its middle); with
`poster_whole=True` it is the drawing alone, in its own shape, as sharp as you
have it (the editor sends one with every drawing, `thumbnailLarge`).
Leave them out and both are Skribl's. Nothing the player runs or downloads
changes: it is the same player, handed a drawing from somewhere else. Your
route answers for who may see what it serves (Skribl's `read_payload` reads
each drawing as the viewer may see it). A play is counted only by Skribl's
own route, so a drawing served from yours counts none.

`line_of(payload)` (exported) is the line Skribl would store for a drawing,
`{"drawn", "play", "speed", "shape"}`: the times and the scrubber's shape
`describe_posts` gives each stored drawing, for the one you built, to pass
as `line_info`. It reads nothing and stores nothing.

A drawing that follows its music (Follow the music, in the Pad's music drawer)
has `"intime": true` in its line too: it runs as long as its song, its lines
start on the beat, and the player says "in time with its music" where it says
the speed. Its song's `follow` (`{"at": [each line's start and end, in ms],
"ms": how long it runs}`, and how its artist set it) is part of the drawing's
own payload: hand the song on as it came and every player keeps it. One that
does not name each of the drawing's lines is ignored, so a drawing you build
from another's lines plays as it was drawn; leave `follow` out of its song.
A short drawing under a whole song may draw itself again: `at` then names every
line that many times over, in order, each time after the one before it
(ninety-nine at the most), and every player clears its ink as each begins.
`{"ms": …}` alone is a drawing under a whole song it does not follow: it is
drawn at its own pace, then rests until the song is over, and its line's `play`
is as long as the song. On a Flip it is how long its pages go round.

**A whole song** (Dec 22: up to ten minutes, where a loop is twenty seconds at
the most and a WAV). Its `data` is an MP4 of AAC, or of Opus from a browser that
makes no AAC, about a megabyte a minute; `trimStart` and `trimEnd` count from
the song's own beginning, which is a little way into the file. Skribl's players
find it there (`SkriblHold.songAt(buffer)`, by a mark laid before it that is
never heard), so a drawing that follows it is in time to the sample whatever a
browser's decoder put first. A player of your own that decodes `data` should ask
the same, or it plays the song half a second late. An MP3 or M4A small enough
may be there as the file it is instead, its stretch said by the same two times.

A stored Pad drawing made across days says so in its line too (Dec 12, the
Skribl site's Studio): `"sittings"`, how many, and `"over"`, in ms, from its
first take's start to its last one's end. The Pad keeps each take's start by
the clock (`"takes"`, `[{"at": ms since 1970, "from": its first point}]`) in
the drawing while it is a draft; posting counts them into those two numbers
and stores no times, so nobody reading a posted drawing learns when its
artist drew. The player says it after the time, "drawn in 4 hr 12 min, over
3 weeks", on its pill and in the line under it, from two days on.

A Flip keeps its sittings too (M4, Dec 19), by the same half hour: its takes
are stretches of work (`[{"at": ms since 1970, "end": ms}]`, a new one when
something Undo can take back is done half an hour and more after the last),
since a Flip draws on any page in any order and a take names no point; a
Flip begun before its takes were kept starts them with `{"at": 0, "end": 0}`,
that work one sitting more, its day unknown, as the Pad counts the points
before its first take. Its stored line has `"sittings"` and `"over"` and no
`"begins"` (its pages play
in their order, not the order they were drawn in), and its pill says them
after its pages, "3 pages, over 3 weeks", or its pages alone where the whole
does not fit. A Flip of one page posts as a replay and keeps its own.

And where each sitting after the first began (Dec 13, round four's A):
`"begins"`, a list of places in the replay, each in ms at 1x on the replay's
own clock (the one `"play"` is measured on), never a time of day. The
scrubber under the drawing breaks there like chapters, its own ground
stepping aside so the page shows through each break, and the link page says
"sitting 4 of 9" between its two clocks; the bubble says it while scrubbing.
A drawing of one sitting, or of 200 or more, has no `"begins"`.

**Full screen on a post** (Nov 16: the owner's "yes to A", full screen on the
Skribl site's posts). Pass `full=True` and the line ends in a full-screen
button, after loop, that opens the link page's own full screen around this
player: the drawing to the screen's edges, the band over it (the scrubber in
the drawing's shape and the words with every speed, the post's own line lent
to it; Restart, Play, Loop, Mute and Leave), the ×, and who drew it in the
corner. `full_meta` says who: `{"title": ..., "name": ..., "handle": ...}`,
the title the bold line, the name and the handle under it; and, if the host
has somewhere to go on to, `"next"`: a path on the host's own site that a
swipe up in the full screen (a quick one, mostly upward) or ↓ on a keyboard
goes to (the Skribl site's Watch, from this post). Anything but a path
(`/…`, never `//…`) is ignored. The drawing carries
on from where it was, playing or paused (one never played is played), and
leaving gives the post its line back and the focus back to the button. A
control of yours inside the box can ask it to leave: dispatch
`skribl:leavefull` from it, bubbling, and it closes as its × does (the Skribl
site's Draw back does, before it opens an editor over the page). On an
iPhone, which has no full screen for a part of a page, it is a stand-in pinned
over the page (`lib/immersive.js`), so, as the Gallery's (below), keep the
post out of an element with `transform`, `filter` or `contain`. Load it once
per page with `skribl_full_assets()`, after `skribl_inline_assets()`: it is
`fullband.css`, `fullbar.css` and `postfull.css`, and `lib/chromefade.js`,
`lib/fullbar.js`, `lib/immersive.js` and
`lib/postfull.js`, apart from the embed's ratchet. Two more files, `lib/ownink.js`
and `ownink.css` (what the full screen wears: everything round the drawing in
the drawing's own ink), are named on `lib/immersive.js`'s tag and asked for the
first time a drawing has the whole screen; where your page can't bring them, the
plain band is there within a second and works. A page that does not load
them shows no button. With `line=False` there is no line, so no button.
`verify_socialposts.py` 18 opens one and leaves it on the Skribl site.

```jinja
{{ skribl_full_assets() }}   {# once, in the head, after skribl_inline_assets() #}
{{ skribl_inline(post.skribl_id, canvas_w=post.canvas_w, canvas_h=post.canvas_h,
                 line_info=post.line, full=True,
                 full_meta={'title': post.words, 'name': name, 'handle': '@' ~ handle}) }}
```

**A tap on the line is the line's.** A click on the line stops at the line (a
post that is a link must not navigate on a scrub), so a control of yours near
it listens on itself, or on the document while capturing. A card that opens
its post from anywhere on it hears the line the same way: the words under the
drawing ("Drawn in 15 sec · watching at") take no taps of their own, so a tap
there lands on the line, and is the card's; the speed and its choices (a
`role="group"`), the scrubber, mute and loop keep theirs (the Skribl site's
Home does this: `social/static/posts.js`).

**Reading them on your server** (after v330). A host that keeps its own posts
stores a skribl's public id on each; `skribl.describe_posts(ids,
viewer_id=...)` hands back, by public id, the listing's own item for each
(`id`, `title`, `caption`, `kind`, `pages`, `canvas_w`, `canvas_h`, `line`,
`views`, `user_id`, `visibility`, `created_at`), its `ground`, its
`on_photo`, its `wrap`, its `comes_off`, its `sharp` and its `bloob`
(whether there are words on its back for this viewer, below; `name_at`,
where their maker's name stands on it; `front`, `says` and `lines`, whether they are
the side people meet first, how they begin, and how many lines they are; and `picture_ground`, what such a
picture stands on where it is not the drawing's `ground`), its `told` and its `inks` (what it
shows, for somebody who can't see it, below), so a page of
your feed reads its drawings' sizes, lines, plays, grounds, pictures and
papers in one query without importing Skribl's models:

```python
drawings = skribl.describe_posts([p.skribl_id for p in posts], viewer_id=me_id)
```
```jinja
{% set sk = drawings.get(post.skribl_id) %}
{{ skribl_inline(post.skribl_id, canvas_w=sk.canvas_w, canvas_h=sk.canvas_h,
                 line_info=sk.line, sharp=sk.sharp) if sk else skribl_inline(post.skribl_id) }}
```

**Its sharp one** (Dec 13; the owner, of a drawing at rest in the feed: "The
resolution on the feed images is poor compared to what they actually look
like. Can that be fixed?"). At rest a box showed the card, which gives a
square drawing 492 pixels where a phone shows it about 940. The editors now
post the drawing alone beside the card, from the same picture, up to 1600
pixels on its long side and never drawn up (`thumbnailLarge`,
`lib/postedcard.js` `sharp`: a WebP where the browser writes one, else a
JPEG). Skribl keeps it beside the post, never in the drawing
(`skribl_post_pictures.large`, its own revision, e41c9b7a2d58), checked as a
card is and with a photo's place taken off it; one that is not fit is
dropped and the drawing posted all the same. `sharp` is True for a drawing
that has one, and `skribl_inline(sharp=True)` rests the box on it whole
(`/s/<id>/poster?w=l`) in a box of the drawing's shape, never over your own
`poster`; leave it out and the box rests on the card's crop as before. A
drawing from before has none (there is nothing to make it from), and on a
site that has not run the revision nothing reads or writes the column.
Wrap it again replaces it with the card; a wrap saved without one leaves
none, and `?w=l` is then the blank, never the card, which laid whole shows
its margins. Same rules as the poster: kept and asked again where anybody
may see it, a private drawing's the blank. (`harness/verify_createpost.py`
17, `verify_previewcache.py` 7b, `verify_inline.py`, `verify_sharecard.py`.)

**Building on one** (Nov 19). `skribl.read_payload(id, viewer_id=...)` is
one drawing's payload, as the player is handed it (a copy, stripped as the
payload route strips one), or None for one that is not there or not this
viewer's to see. The Skribl site's Draw back lays an original under a new
drawing and posts the two as one with it. It counts no play.
`inline_media=True` hands its photo and music back as data (data URLs)
where your media store keeps them apart (`SKRIBL_MEDIA_BACKEND` local or
s3), read from the store by their keys, so you can post them again in a new
drawing: `create_post` takes media only as data, and the store keeps
content once, so posting the same file again costs no more room. The
picture of what a take began on (`baseSnapshot`), where there is one, is left
as it is.

`viewer_id` is the person looking, as you hand Skribl its current user id; the
rule is the one every read of a skribl follows (public and unlisted for
anyone, anything else for its author alone). A skribl deleted, withheld or
private to somebody else is simply absent, and its box still renders: the
player says the drawing is not here anymore. It flushes nothing and takes at
most 200 ids a call (`verify_createpost.py`, section 11).

**The ground a drawing is painted on** (Nov 14, for the Skribl site's tiles:
a tall drawing made on the Pad's dark canvas sat in a tile of cream paper,
cream bars at its sides). `ground` is that colour, as the player paints the
drawing's first page (`frames[0]`'s background, else the payload's own):
`"#0d0f14"`, a hex colour, lowercase, six digits (a three-digit one written
out), or `None` for anything else (none written, a name, a number, words
after a colour). Nothing but a colour ever comes through, so you can set it
as a value of your own CSS, the box around a drawing whose shape is not the
box's, with your own paper where it is `None`:

```jinja
<span class="tile-box"{% if sk.ground %} style="--plate-ground: {{ sk.ground }}"{% endif %}>
```
```css
.tile-box { background: var(--plate-ground, var(--your-paper)); }
```

And whether it is on a photo (after v330, the owner's "Yes to both, build
them", Nov 14): `on_photo` is `True` when it is made on one, its first page's
(a payload from before pages, its own), and `False` otherwise. Not the canvas a
take began on (`baseSnapshot`): every take kept that, blank or not, until Jan 1
(a new one only with something on it), and it was counted as a picture. (A post from before then that still says so
is put right when it is next played.) The Skribl
site shows a photo drawing's own picture at its sides with it: a second copy
of the poster's plate behind the plate, scaled to cover the box and blurred
(`social/templates/social/_gallery.html`, `plate_fill`). Only for a picture: on
a plain drawing the blur is a coloured haze, and its own ground is the better
box.

Both are columns, written once at post time by the player's own rules
(`create_post`, so the Pad, Flip and your own form alike), and read with the
rest of the item, the payload deferred as the listing's is: for a post made
since the columns no payload is read at all. A post from before them has
`NULL` there, and for it the database reads that one from the drawing, at its
paths in the JSON (SQLite's `json_extract`, PostgreSQL's `#>>`), in a branch
of a CASE only a `NULL` takes, in the same one query, until
`python -m skribl.backfill_ground` fills it in (Maintenance jobs, below). On
PostgreSQL the payload is plain `json`, and every path read re-parses the
whole drawing: measured on 24 drawings of 0.7 MB to 4.7 MB, the ground's two
reads cost 80-260 ms a page and the picture's four of then 310-425 ms more, which
is why they are columns. `verify_createpost.py` sections 11 and 13 hold the
colours it takes and refuses, the columns written at post time and the one
query; `verify_hostseams.py` ("What a drawing is painted on") that a column
answers where it disagrees with the drawing, that a `NULL` reads the drawing,
and that a row with its columns is described with its payload unreadable.

**A drawing wrapped in paper** (Dec 4, Wrap, step 3: "On a card, the tag
does what Play does today"). An artist can wrap a drawing in paper, which
lies over it until it is opened. `wrap` says so: `None` for no paper, `{}`
for one that rests as it is, and `{"ground": "#rrggbb", "see": n, "ready":
name}` for one that draws itself as it first comes into view: on that
colour, `see` how see-through it is (0 solid, to 100), `ready` the name of
one of Skribl's own papers (none for the artist's own). Hand it to the
player:

```jinja
{{ skribl_inline(post.skribl_id, canvas_w=sk.canvas_w, canvas_h=sk.canvas_h,
                 line_info=sk.line, wrap=sk.wrap) }}
```

The box then shows the paper with a small Open tag in its corner (a bow and
the word) where its Play was, and is called "Open …" where it was "Play …".
Where its Play would say how long the drawing took (a box with no line, or
one whose line waits: "drawn in 15 sec", a Flip's "12 pages"), the tag says
it after Open, quieter, the longest of it that fits beside a turned corner
(all, or the time alone), then Open alone (Dec 19, W7).
A tap anywhere on it takes the paper off the artist's way, and the drawing
begins a third of the way in; Reduce Motion fades it. Once open it stays
open on that page: a replay, a loop or a scrub plays the drawing alone.
A solid paper that draws itself draws itself in the box too, once, when
half of it comes into view (`lib/paperdraws.js`, on the player's own
engine); one the drawing shows through rests finished in a box, because
the drawing is not in the box to show through it until it plays (the link
page draws either). A paper that plays the gift's tune plays it in the box
too, from the tap that opens it, handing over to the drawing's own music
(`lib/gifttune.js`, fetched for such a box alone), and only where the
box's sound is on: a page whose sound starts off, as the Skribl site's feed
does, opens the gift without its tune. The song's bytes are asked for
before the tap, once the box is in view with its sound on (a phone's
connection would not bring them by the hand over from the tap), and once
a page; nothing of it plays before the tap. The page fetches `lib/wrapopen.js` and its sheet only
where a box is wrapped (the paper's own picture from `/s/<id>/paper`, its
recording from `/s/<id>/paper.json`, never in a listing), so a page with no
wrapped drawing pays nothing for it. A page that starts
drawings by itself should leave a wrapped one for its viewer to open: the
box wears `is-wrapped` until it is opened (the Skribl site's post page,
Flows, a fresh comment or letter and the first visit all do; a tap, Play
or full screen opens it). Leave `wrap` out and
the box is as it always was: the paper is in its picture, and simply goes
at Play. It is read from the paper's own row, in the same one query.

**How its paper comes off** (Dec 5). `comes_off` is `"peel"`, `"lift"`,
`"slide"` or `"unwrap"` for a drawing wrapped in paper (the artist's pick,
Peel until they choose), and `None` for one in no paper, or where the
revision that keeps it (6b5f7f94da7a) has not run. It is read from the
paper's own row too. The Skribl site's tiles turn a paper's bottom-right
corner back where it is `"peel"`, Peel's first moment
(`social/gallery.py` `peel_corner`): a tile is a picture, so it says how
the drawing opens without playing it.

**A paper that peels, pulled by a finger** (Dec 18, W5: the owner's "All
yes"). Hand the player `comes_off` and the drawing's `ground` too, both as
`describe_posts` gives them:

```jinja
{{ skribl_inline(post.skribl_id, canvas_w=sk.canvas_w, canvas_h=sk.canvas_h,
                 line_info=sk.line, wrap=sk.wrap, comes_off=sk.comes_off,
                 ground=sk.ground) }}
```

Where it is `"peel"` the box rests with the paper's bottom-right corner
turned back (a fifth of the drawing's shorter side, never past 64px), and
a finger or the mouse on that corner pulls it: the corner moves with the
finger, and what the paper uncovers is the drawing's ground, never the
drawing, so nothing plays while it is held. Let go past a third of the way
and the paper comes off from where it is and the drawing begins at once;
short of that it lies back down. A tap anywhere opens it as before. Only
the corner takes the finger (`touch-action: none` there), so a page that
scrolls still scrolls from anywhere else on the box. The box's
`data-skribl-wrap` says it (`"off": "peel"`, the ground as `"under"`).
Leave them out and the paper rests flat and a tap opens it, as before.

**What it costs and when.** `skribl_inline_assets()` pulls
`inlineplayer.css`, `inlineplayer.js`, and the shared rule modules
`lib/canvassizes.js`, `lib/holdtiming.js`, `lib/audiosession.js`,
`lib/photofit.js`, and for the line under a post `lib/replayline.js`,
`lib/scrubkeys.js` and `lib/seekcache.js` — under a
byte ratchet `harness/verify_inline.py` prints and holds (this sentence used to
quote the number and name `lib/sharecard.js`, which v281 dropped from the
macro; run the suite). Per post, idle, it costs ONE image: the poster at
`/s/<id>/poster`, a few tens of kilobytes, which your CDN can cache. `GET /api/skribls/<id>` is
issued on the first tap and never again for that post. Do not prefetch it: that
endpoint returns the whole payload, base64 audio included.

**The screen stays on while one plays.** A phone nobody touches goes dim in half a
minute, and a drawing is often longer. So once the page is idle the player fetches one
more small file (`lib/awake.js`), and at Play it asks the phone to keep its screen on
until the drawing ends, is paused or is scrolled out of sight. Nothing for you to do, unless
your page sends a `Permissions-Policy` of its own: leave `screen-wake-lock` out of
it, or say `screen-wake-lock=(self)`. In a browser with no such thing, or where
it is refused, a drawing plays as it always did. (`harness/verify_awake.py`.)

**Theme.** The box follows your page: every colour in `inlineplayer.css` is
`var(--token, fallback)` and the token names are the ones a feed already has —
`--bg-elev`, `--border`, `--radius`, `--accent`, `--accent-2`, and `--text-dim`
for the words a drawing that can't be shown says (below). Define them
under whatever stamps your theme (skribls.net uses `data-theme` on `<html>`)
and the player re-colours with the page; define nothing and it is dark. The
drawing itself never follows a theme — its ground is part of the drawing. If
you iframe `/s/<id>` instead, the frame cannot see your page's attribute, so
pass it: `/s/<id>?theme=light` (or `dark`); anything else leaves the player on
the viewer's own choice if one is stored, else their device's light or dark
setting.

**What a viewer gets.** Tap to play, tap to pause. The drawing redraws itself
with a nib at the pen. It plays at the speed its author chose for viewers (the
post's `playSpeed`: Auto, as drawn, Fit or a rate), as `/s/<id>` starts, and
the line under it scrubs and changes the speed (¼× to 16×, and Fit). With
`line=False` there is no scrubbing or speed in the post -- those live on
`/s/<id>` -- and a hairline along the bottom edge shows the progress instead.
Either way there are two buttons, beside the scrubber or on the drawing:

- **Mute**, **page-wide**, and sound starts off (muted): sound is environmental, so
  unmuting one post unmutes the feed for that session (`sessionStorage`).
- **Loop**, off to start (the owner, Nov 15) and **per post**: repeating is a
  property of the drawing in front of you, not a statement about the next one.
  Off, the replay plays once and rests on its last frame — and stops the music
  with it, in the same call, so a finished drawing can never be left with a
  loop playing under it. A Flip's forever stretch is its animation and plays on
  either way. ON TO START WHERE ITS ARTIST PICKED ON A LOOP (the Post sheet's
  Plays, Dec 20): a payload with `playLoop: true` starts with Loop pressed, on
  `/s/<id>` as in a post, and the viewer can still stop it. A host that calls
  the player's `setLoop()` itself (a card it plays once) keeps its word over
  the payload's. The server takes `playLoop` as `true` or not at all.

**A feed of your own people's drawings** (after v330: the Skribl site's Home
showed every drawing its people showed, made in its post box or not, until
the site made Home posts only; it read one person's for More from on a
post's page until Nov 20, when that went, and reads none now).
`skribl.list_public_posts(author=..., author_prefix=..., before=..., limit=...,
viewer_id=...)` hands back `(items, more)`: the public skribls a gallery would
list, newest first, as the listing's own items (the keys `describe_posts`
hands back but its `ground` and `on_photo`: ask `describe_posts` for the ones
you show, as the Skribl site does for a drawing shown outside a post), by one
author or
by a prefix your people's ids share (the site's are `site:...`), a page at a
time:

```python
items, more = skribl.list_public_posts(author_prefix="site:", limit=20, viewer_id=me_id)
last = items[-1]
older, more = skribl.list_public_posts(author_prefix="site:", limit=20, viewer_id=me_id,
                                       before=(datetime.fromisoformat(last["created_at"]), last["id"]))
```

`before` is a time and an id: the ones older, by time and then id, both
descending; an id of `""` leaves out everything at that very time. The rule
is the gallery's own (public only, your feed filter and visibility policy
applied), no payload is read, and a call returns at most 100
(`verify_createpost.py`, section 12). A drawing your people also posted
through your own posts is in it too; a host showing both shows it once.

**A feed of the people someone follows** (after v330: the Skribl site's
Following, until its Home kept posts only). `authors=[...]` names the authors whose drawings to list, by the
user ids you hand Skribl, as many as you like: past 500 Skribl asks in
pieces, one query a piece, and keeps the newest of all of them. An empty list
lists nothing. Everything else is as above, `before` and paging included:

```python
items, more = skribl.list_public_posts(authors=[me_id] + followed_ids, limit=20, viewer_id=me_id)
```

Your feed filter is asked here as on the gallery's listing, and a filter that
names `author` is told which listing this is: `author`'s own (the one author
it is narrowed to), or `None` for many people's (`authors`, `author_prefix`).
See "A filter can ask which listing it is", below.

**A play you serve yourself** (Nov 25: Blooby's two-hands draw-back). Skribl
counts a play when its own route serves a drawing to a player (one play per
client per post per UTC day, the lifetime total moved by the database). A
drawing you compose and hand the player through its `api` seam never passes
that route, so its plays go uncounted unless you say so:
`skribl.count_play(public_id, viewer_id=None)`, inside your request, counts
a play of that post as Skribl's own fetch would, if `viewer_id` may see it
(as `read_payload` takes it), and returns True when the play was a new one.
You own the commit, as on every write here.

**What is played most, among your own posts** (Nov 14: the Skribl site's
Gallery of everyone, its Hot). The gallery ranks Hot by plays in the last
seven days, counted in Skribl's own table; your feed can rank your own posts
the same way without reading that table. `skribl.recent_plays(as_of=None)`
hands back a subquery, one row per skribl played in the last seven days up
to `as_of` (now, unsaid): `skribl_id`, its public id, and `plays`, how many,
counted as the gallery counts them (one play per client per post per UTC
day). Join it outer to your own posts on the column where you keep a skribl's
public id, read a missing count as 0, and order by it: your Hot is one query
on your own rows, with your own rules and your own cursor.

```python
plays = skribl.recent_plays(as_of=moment)
hot = sa.func.coalesce(plays.c.plays, 0)
rows = db.session.execute(sa.select(Post, hot.label("hot"))
                          .outerjoin(plays, plays.c.skribl_id == Post.skribl_id)
                          .order_by(hot.desc(), Post.created_at.desc()).limit(20)).all()
```

Hold one `as_of` for a whole scroll-through (put it in your cursor), as the
gallery's own Hot does, so a drawing that climbs while somebody scrolls is
neither shown twice nor skipped. It says nothing of who may see a drawing:
your rows' own rules decide what is shown, and a skribl you hold no row for
never comes into your list. It reads no payload, runs nothing until your
query does, and reading it counts no play (`verify_hostseams.py`, "What is
played most"; `verify_seam.py` holds the source).

**What takes up the room** (Jan 1; the owner of the Skribl site, of a page that
said only how much its database holds: "How can I tell what takes up most of the
room?"). `skribl.room_taken()` answers with what each kind of thing Skribl keeps
takes of the database, the most of it first: `[{"what": "music", "bytes": ...,
"count": 12}, {"what": "drawings", ...}, ...]`. The kinds are `music` (the drawings
that have music with them, and how many), `drawings` (the others, with their
photos), `pictures` (what a feed shows of a drawing), `drafts`, `papers` (wrapping
papers), `bloobs`, `empty` (what was a drawing's and is nobody's now, with `"to_give"`,
how much of it `give_room_back()` could give back: below) and `rest`. It is the database's own count of its tables, and of
how long each drawing is: no drawing is opened, and none is named. Yours are not
in it: take them from your database's whole. `[]` where a database can't say
(a SQLite built without `dbstat`). (`verify_hostseams.py`, `verify_postgres.py`.)

**Your people's drawings beside your own posts** (Nov 14: the Skribl site's
Gallery holds every drawing its people shared, in a post or not, in one
order; the owner: "I thought gallery was only skribls (pad or flip)?").
`skribl.shared_skribls(author=None, author_prefix=None, link_only=False)`
hands back a subquery of the skribls people shared, one row each:
`skribl_id` (its public id), `user_id`, `title`, `created_at` and
`visibility`. The public ones only: what an author put in the gallery, never
unlisted, private or withheld. Narrow it to your people by the prefix their
ids share (`author_prefix`, the site's are `site:`) or to one person
(`author`), join it to your own people, and read it beside your own posts:
the skribls a post of yours holds are in it too, so leave those out by your
own rows and your list shows each once, as the post. Anything else you
posted for your people (a profile picture, a reply's drawing) leaves out the
same way.

```python
shared = skribl.shared_skribls(author_prefix="site:")
drawings = (sa.select(shared.c.skribl_id, shared.c.created_at, Person)
            .join(Person, Person.public_id == shared.c.user_id)
            .where(~sa.exists().where(Post.skribl_id == shared.c.skribl_id))
            .order_by(shared.c.created_at.desc(), shared.c.skribl_id.desc()).limit(25))
```

Read a page of your posts and a page of these in the same order and merge
them by time, or `union_all` the two: either way one order, paged by your
own cursor, and your Hot is `recent_plays()` joined to both. `title` is
there to search by. `link_only=True`, with `author`, adds that author's
link-only (unlisted) ones, for a page that is theirs alone, where they
choose what is in the gallery, as Skribl's own listing shows an author
everything they own; without `author` it raises `ValueError`, so nobody's
link-only skribls are ever listed to everybody. Their visibility changes as
the Library's switch changes it: `set_post_visibility(id, "public" or
"unlisted", author_id=...)` (below, "Taking one back"). It says nothing of
who may see a drawing beyond that: your own rules (blocks, mutes, takedowns)
decide what is shown, and `describe_posts`, for the ones you show, applies
your visibility policy. No payload is read; it runs nothing until your query
does, on the posts' own indexes (`verify_hostseams.py`, "What people
shared"; `verify_seam.py` holds the source).

**A post's own page can start it** (after v330: on the Skribl site, opening a
post plays its drawing). `SkriblInline.mount(box)` returns the box's player,
the one already mounted if it has one, and `player.play()` starts it, at the
author's speed and with sound off until the viewer turns it on. Start it only
where the viewer opened that drawing on purpose (a feed stays still until
tapped), and never under Reduce Motion: that is yours to ask
(`matchMedia('(prefers-reduced-motion: reduce)')`).

**Where the playhead is** (after v330: the Skribl site keeps it with a like).
The same player answers `player.playhead()` with `{ ms, playing }`: `ms` is
where the replay is on the drawing's own clock, from 0 to its length, and the
same whether it is watched at ¼× or 16× (a moment in the drawing, never in the
viewer's time); `playing` is whether that clock is running now. A Pad drawing
and a Flip answer alike (a Flip's clock is its pages' time, one pass of its
loop). At rest, before anybody taps or before the drawing has come, it is
`{ ms: 0, playing: false }`; paused, `playing` is false and `ms` stays where it
stopped. It only reads: asking moves nothing, starts nothing and counts no
play. What a host does with the moment is the host's.

```js
const p = SkriblInline.mount(post.querySelector('.post-art'))[0];
const h = p && p.playhead();          // { ms: 6420, playing: true }
```

**Marks on the line** (after v330: the Skribl site's likes, each a dot
where it was given). Pass `marks=` a list of moments on the drawing's own
clock, the same `ms` that `player.playhead()` answers, each `{"ms": 6420,
"n": 1}` (`n`, how many that moment stands for, 1 if left out), and the
player draws a small dot (5px) over the scrubber for each, where its line
puts that moment: through the playhead's own mapping, so a replay whose long
pauses are squeezed lines up as its playhead does, and a Flip's pages each
take their share of the line, whatever their length. Dots that would overlap
on this line are one, at their middle, standing for them all: it carries
`data-n` 1, 2, or 3 for three or more, and is never bigger and never a
number; a wider line keeps apart what a narrow one joins. Colour them with
your tokens: `--mark`, and `--mark-2` and `--mark-3` for a dot standing for
two, or for three or more, each falling back to `--mark` and that to
`--accent`. They take no taps (the scrubber's reach is under them) and move
nothing on the line. A Pad drawing's are there from the line's first paint
(the listing's `line` says how long it plays); a Flip's wait for its pages,
which come with the drawing on the first tap, and fade in.

```jinja
{{ skribl_inline(post.skribl_id, canvas_w=post.canvas_w, canvas_h=post.canvas_h,
                 line_info=post.line, marks=[{"ms": 5000}, {"ms": 12000, "n": 2}]) }}
```

`player.marks(list)` changes them later (a dot that comes fades in, one that
goes fades out, one whose count changes keeps its place) and answers the
list it holds. As the playhead reaches a dot in normal play the player sends
a `skribl:mark` event from the dot, bubbling, its `detail` the dot's `{ ms, n }`
(the middle of the moments it stands for, and how many): once a pass, again
when a loop comes round, and never for a scrub, a seek, a jump, or a frame
that comes long after the last (a page put away and back). The dot is the
event's target, so where it is on the page is yours to read:

```js
document.addEventListener('skribl:mark', (e) => {
  const r = e.target.getBoundingClientRect();   // the dot
  cheer(r.left + r.width / 2, r.top + r.height / 2, e.detail.n);
});
```

When a replay that does not repeat comes to its end, the box sends
`skribl:ended`, bubbling, its `detail` `{ id }` (the Skribl site raises Draw
back then). A repeating one never ends, and sends none.

What a mark means, and what happens when one is reached, are yours: Skribl
never knows. With `line=False` there is no line, so no marks. A Pad drawing
and a Flip carry them alike. `verify_inline.py` draws, presses and plays
them; `verify_seam.py` holds the source.

One Skribl plays at a time, page-wide. Scrolling a playing post out of view
settles it. A drawing that can't be shown says so, in your page's colours and
type, where the drawing would be: one that has been deleted, or is no longer
this viewer's to see, says "This drawing isn’t here anymore." and asks for
nothing more; one that couldn't load (a dropped connection, a server error)
says "Couldn’t load this drawing. Tap to try again.", and a tap tries again.
The line under it steps away until there is a drawing to scrub. At rest, before
anybody taps, such a post shows your page's ground with Play on it, never a
black box: the blank that stands in for a poster it cannot show is
see-through.

**Posts you add after the page loads need one call.** The player mounts every
`skribl_inline` box once, when the page loads. A feed that appends posts later
(infinite scroll, "show new posts", a live update) has to mount the new ones:

```js
SkriblInline.mount(container);   // after inserting the new posts
```

It is safe to call again on the same boxes: one already mounted keeps its
player, so passing the whole feed or `document` is fine. Mount after the posts
are in the page, not while they sit in a detached fragment. On skribls.net that
is one line in `infinitescroll.js`, beside the site's own `skriblEnhance` and
`skriblObserveVideos` calls after `insertBefore`. Without it a Skribl on page
two looks right, from its server-rendered poster, and does nothing when tapped.

**Tapping the player never reaches your post's own link.** A feed that makes
the whole post clickable (skribls.net's `article[data-href]`) keeps working:
the player stops its own clicks, so a tap plays the drawing and stays on the
page. Links and buttons elsewhere in the post are untouched.

**Three things to know before you wire it up.**

*Your composer decides visibility, and the default is not public.* `POST
/api/skribls` defaults to `"visibility": "unlisted"` — reachable by link, listed
nowhere — because that is what a link-sharing product should default to. Skribl's
own post sheets (the Pad's and Flip's) send `"visibility": "public"` only when
the author ticks "Show in the public gallery", and omit the key otherwise, so a
post made without the tick never appears in `GET /api/skribls`. In compose mode
(`?compose=1`) the editors render no such control: your composer decides, and
if your feed is meant to list posts, it sends `"visibility": "public"`. A site
that keeps its own feed and wants the author to choose adds `&gallery=1`: the
sheet then shows "Show in the Skribls gallery", off, with a gallery caption
that opens under it once it is ticked, and the payload it hands back says
`"visibility": "public"` and carries that caption only when ticked. Keep what
it says: drop any other `visibility`, and leave the caption empty when the
author wrote none (`examples/host_app/app.py` `compose()` does both). Your
post's words make a good title; copied into the caption as well, a gallery
card says them twice.
`/gallery` is that listing rendered by Skribl itself, on the in-post player.
The listing takes `q` (a substring of title or caption, up to 80 characters)
and `sort=hot` (plays in the last seven days, most first; its `next_cursor`
is its own shape and cannot be handed to the New order). A play is counted
when a payload is fetched (`GET /api/skribls/<id>`), once per client hash
per post per UTC day, into `skribl_views`, with the running total on the
post as `views` in the listing; a host that does not commit on GET does not
count plays.

**Those rows are not kept for ever, and that is a contract you can rely on.** A
view row lives `SKRIBL_VIEW_RETENTION_DAYS` (default 10) and is then deleted;
the lifetime figure survives on the post as `views_total`, which is what the UI
shows. The purge never deletes inside the seven-day Hot window whatever you
configure, so a shorter retention gives you a shorter retention rather than a
ranking reading rows that are gone. It runs two ways: a bounded, best-effort
sweep on the request that writes a view, so a deployment that schedules nothing
still does not accumulate, and `purge_views()` for you to schedule — see
*Maintenance jobs*.

The gallery has Report on every tile: `POST /api/skribls/<id>/report` takes a reason from
`skribl.core.REPORT_REASONS` and an optional note, writes one row per
(post, reporter) into `skribl_reports`, and takes nothing down. The reasons
are spam, abuse, copyright, a child's safety (`child_safety`) and other. The queue is
read with `python -m skribl.takedown --reports`, a child's safety first; the same tool's `--visibility
withheld`, `--delete` and `--resolve` are the operator's three answers.
`withheld` is the operator's own state: hidden from everyone but a signed-in
author, and nobody but the tool can set or lift it. (Until v321 the answer was
`--visibility private`, which is a state the author owns, and an anonymous
author's key set it straight back to public.)

*The macros need names in your Jinja environment.* `init_skribl()` adds
`skribl_asset` as an app-wide template global — with `skribl_csrf` and
`skribl_report`, which the Gallery section below uses, the only names Skribl
puts in your environment — because the macros render on YOUR view, where
Skribl's blueprint context processor does not run. Each is added, never
overwritten: if you already define one, yours survives and the macros that
need it will not build. If you registered the blueprint under a name other
than `skribl`, pass it: `{{ skribl_inline(id, bp='drawings') }}`.

*The poster is the share card, cropped, and the crop is imperfect.*
`/s/<id>/card.png` is a 1200x630 Open Graph card — the drawing inside a bordered
box under a "Skribl Pad" wordmark — because that is what it was built for, and it
is the only per-post image the server has. Shown whole it reads as an advert
twenty times down a feed, so the idle post shows `/s/<id>/poster`, the same
image cropped back to the drawing. The two routes serve the same bytes and part
only when a post has no thumbnail (one your server created through the API,
say): the card falls back to the branded image, which is the right unfurl, and
the poster falls back to a blank canvas of the same size, because the branded
card cropped to the drawing's band is a fragment of a wordmark. The
vertical crop is exact; the horizontal one is a 16:9 window, which is the widest
canvas a drawing can have, so it can only ever remove the card's ground and never
the picture. A narrower drawing therefore still shows some of the card's frame
either side. A tight per-post crop is what `canvas_w` and `canvas_h` give the
macro (above): real columns on the post since v309, so the listing carries them
without opening `payload_json`. Without them the poster keeps this 16:9 window.

## Skribl's own Gallery on your page

A page of every public skribl, as Skribl's own `/gallery` shows it, inside
your site's frame: New and Hot, the search box, the cards (who drew it and
when, the ⋯ menu with Report, the title, the drawing, the caption with its
"more"), Load more, and on a card whose drawing was posted in one of your
posts, "From a post" linking back to it (your `source_resolver`, below). It is
the section `/gallery` is made of, not a copy of it: one partial, one script,
and a stylesheet generated from `/gallery`'s own.

```jinja
{% from 'skribl/_skribl_inline_player.html' import skribl_inline_assets %}
{% from 'skribl/_skribl_gallery_section.html'
     import skribl_gallery_assets, skribl_gallery_section %}

{{ skribl_inline_assets() }}       {# once per page, in <head>: the player #}
{{ skribl_gallery_assets() }}      {# once per page, in <head>, after it #}
...
{{ skribl_gallery_section() }}     {# where the gallery goes #}
```

**One to a page.** Its parts keep `/gallery`'s ids, and its stylesheet is
written to the section's own id, `#skriblGallery`.

**It keeps to itself.** Every rule in `gallerysection.css` is written under
`#skriblGallery`, so nothing in it can restyle your page. And the section
starts from nothing: your page's type and colours stop at its edge, your own
rules for `button`, `.btn`, `.tabs`, `h2` and the like cannot add to it (a
rule written with an id outweighs any written with classes and elements),
and a custom property of yours with a name the section reads is cut off at
its edge. Its scripts keep to it too: the styled tooltips, the labels and the
New / Hot pill touch only what is inside. Two things are about the page
itself, and only while Skribl says so on `<html>`: a drawing in full screen
holds the page still (`skribl-immersive`), and after a tap the section's focus
rings step back (`data-input`). What can still reach in: a rule of yours with
an id or `!important` in it, and the player box inside each card, which is the
in-post player as it is everywhere (above).

**Light and dark.** It follows `data-theme` on `<html>`, as Skribl's own
pages and skribls.net say it: `"light"` is light, and `"dark"` (as Skribl's
boot says it, "Skribl's theme on your pages", above) or any other value is
dark; on a page that sets no `data-theme`, it follows the device.

**Its layout is the Gallery's.** Two cards across on a screen wider than
860px, one on a narrower one, as on `/gallery`. Give the section the width you
want by where you put it; it fills its container.

**Report works from your page, with nothing passed from your view.** The
report sheet sends Skribl's CSRF token. `skribl_csrf()`, an app-wide template
global `init_skribl()` adds, puts it in the page; when your view rendered the
page (not Skribl's), `init_skribl`'s own `after_request` sets the cookie the
token pairs with on that same response. The reasons come from `skribl_report`,
the same way. A page that carries a token is somebody's: do not let a shared
cache keep it.

**Not inside a transformed box.** The report sheet and full screen are placed
against the screen. Put the section in your page's flow, not inside an element
with `transform`, `filter` or `contain`, which would become their frame. (A
card's ⋯ menu opens at its button inside a positioned box too.)

If you registered the blueprint under another name, pass it:
`{{ skribl_gallery_section(bp='drawings') }}`.

**Where its cards open** is yours to say, per request: a drawing's page on
your site (its post, its comments), opened from anywhere on the card, its
title a link to it, and its ⋯ → Open going there ("Where a Gallery card
opens (`card_url`)", below). Unsaid, a card opens nothing but its drawing,
and its ⋯ → Open opens Skribl's player page for it in a new tab.

**Say which way your people post.** When the gallery is empty it tells people
which tick puts a skribl there, in the words they will see. If they post from
your own composer (opened with `compose=1&gallery=1`), the default is right:
"Show in the Skribls gallery". If they post from Skribl's own Pad and Flip,
pass `door='app'`, and it names their Post sheet's "Show in the public
gallery" and the Library that can turn it on later:
`{{ skribl_gallery_section(door='app') }}`.

**One person's skribls** (after v330, for a profile): pass their user id, the
one you hand Skribl as `current_user_id`, and the section lists that author's
public skribls only, New and Hot and the search box working within them,
paging by the listing's own cursor:
`{{ skribl_gallery_section(author=person.user_id) }}`. It asks the listing for
`GET /api/skribls?user_id=<id>&visibility=public`. `visibility=public` narrows
an author's own listing, which shows its author everything they own (public,
unlisted and private: the Library's), to what anybody is shown, so a person
looking at their own page sees what their visitors see. It is the only value
the parameter takes (anything else is a 400), and it can only narrow. Say
`mine=True` beside it when the person looking IS that author (their own
page): an empty section then tells them what puts a skribl there, in their
door's words ("Your skribls show here when you tick ..."), and tells anybody
else only "No skribls here yet.".

**Who drew it** is what your author resolver says (below, "Identity and
authorisation, worked"), in the keys skribls.net's own post head uses:
`display_name`, `username` (shown as @username), `url` (the name is a link
there: the person's page on your site), `avatar_url` (a picture in the
circle; their initial without one), `verified`, and `face`, a drawn face
("A face that draws itself", below): `{"id": <a skribl's public id>, "w":
<its canvas_w>, "h": <its canvas_h>}`, shown still in the circle, as the face
player shows it. A face that cannot be had falls back to the initial, as a
photo does.

`examples/host_app/templates/skribls.html` is this and nothing else, in the
stand-in's frame. `verify_standin.py` holds it to `/gallery`: one drawing
posted to both is the same card, pixel for pixel, on a phone and a desk, dark
and light; the stand-in's own elements compute the same styles with the
section's files as without them; a report from it is taken; and "From a post"
leads to its post. `verify_seam.py` holds `gallerysection.css` to `/gallery`'s
sheets byte for byte.

## Skribl's signature on your page

The wordmark Skribl's own pages wear, "skribl" written in one stroke of the
app's own pen, is a partial a page can include, so a site that says Skribl
says it in the same hand:

```jinja
<a href="/" aria-label="Skribl, home">{% include 'skribl/_skribl_brand_mark.html' %}</a>
```

It is an inline SVG with the class `brand-mark`. Size it with a height in your
CSS (its width follows), and colour it on its gradient's two ends,
`.brand-grad-a` and `.brand-grad-b` (`stop-color`); one colour on both is one
ink. It is hidden from a screen reader, for a link or a heading that already
says the name; where the mark is the only place the name is written, name it:
`{% with brand_label='Skribl' %}...{% endwith %}`. Two on one page take two
sweeps, `{% with brand_sweep=66 %}`, so their gradients have two ids (a page
with one id twice is invalid, and the second mark would draw with the
first's). The Skribl site wears it this way, at the top of a phone's
page and at the top of a desk's rail (docs/SOCIAL-SITE.md), and
`verify_social.py` holds the site's templates to the partials this page
documents. The other way round, your mark on Skribl's own editors, is
`brand_resolver` ("Your brand on Skribl's editors", below).

## Draw and Flip's icons on your page

The Pad's own nib and Flip's book, for where your page offers the two
editors (the owner's "Yes, the nib with the words beside", Dec 12):

```jinja
{% from 'skribl/_skribl_nib.html' import nib, book, verse %}
<a href="/skribl-pad">{{ nib() }}<span>Draw</span></a>
<a href="/flip">{{ book() }}<span>Flip</span></a>
<a href="/skribl-pad?side=bloob">{{ verse() }}<span>Bloob</span></a>
```

`nib()` draws the fountain-pen nib the Pad's pen button paints
(`skribl/static/lib/penswoosh.js`), its tip dipped in Skribl purple, trailing
the line it has just drawn; `book()` an open book of paper pages with a
purple ball and its trail on them; `verse()` three lines of a hand, the last
in purple with the pen's dot at its end, for a door onto a paper that opens
ready to write ("A drawing's own words: its Bloob", below). Each is an inline SVG (`nib-ic`,
`book-ic`, `verse-ic`), wider than tall: give it a width in your CSS and its height
follows. The nib's body and the book's edge are `currentColor`, the ink of
the word beside them; the purple stays the Pad's. Each is hidden from a
screen reader, beside a word that says the same. To draw the nib in, draw
`.nib-line` (one unit long, `pathLength`) and ride `.nib-pen` along it, 17
units from its start: the site's `social.css` does it as Make's sheet rises.
The Skribl site shows them on Make's cards, the composer's and a
comment's Draw and Flip (docs/SOCIAL-SITE.md, section 106), and Skribl's own
editors in their switch; `verify_icons.py` (THE NIB) holds the drawing to the
pen button's own.

## Skribl's theme on your pages

Skribl keeps one light-or-dark choice for its pages: System, Dark or Light,
in `localStorage` under `skribl_theme_v1` at its own address, set by the
switch in the Pad's and Flip's menus. A page of yours at the same address can
wear that same choice, so a person picks once for your pages and Skribl's
alike (the Skribl site does: its Settings has the switch,
docs/SOCIAL-SITE.md). Two parts, both Skribl's own:

```jinja
<head>
  <meta name="theme-color" content="#fbfcfd" media="(prefers-color-scheme: light)" data-light="#fbfcfd" data-dark="#0b0d12">
  <meta name="theme-color" content="#0b0d12" media="(prefers-color-scheme: dark)" data-light="#fbfcfd" data-dark="#0b0d12">
  ...
  <link rel="stylesheet" href="/your.css">
  {% include 'skribl/_skribl_theme_boot.html' %}
  <script src="{{ skribl_asset('lib/theme.js') }}" defer></script>
</head>
```

**The boot** (`skribl/_skribl_theme_boot.html`) is a small inline script that
stamps the choice on `<html>` before the first paint, so a page never opens
in the wrong theme for a frame. It says the theme out loud: `data-theme` is
`"light"` or `"dark"` (System resolved there, from the device), never left
off. So your stylesheet can tell three things apart, and should: light, dark,
and NOTHING STAMPED, which means no script ran, so follow the device:

```css
:root { /* your light ramp */ }
:root[data-theme="dark"] { /* your dark ramp */ }
@media (prefers-color-scheme: dark) {
  :root:not([data-theme]) { /* the same dark ramp */ }
}
```

The boot is inline, so your policy must let it run: it carries
`nonce="{{ csp_nonce }}"`, so give your template a per-request nonce under
that name and put the same one in your `script-src` (the site does:
`social/__init__.py`, `site_csp`), or allow the script by its hash. Do not
reach for `'unsafe-inline'`.

**Put it after your stylesheets** if your pages ask for the cross-fade
between pages (`@view-transition`), as Skribl's pages and the site's do.
Chrome decides whether an arriving page fades when its parser reaches
`<body>`, from the stylesheets loaded by then, and a parser waits at an
inline script for the stylesheets above it. With the boot after the sheet
that asks, the request is always there in time. With the boot before it, a
first visit (an empty cache) can arrive with a cut instead of the fade, and
Chrome reports the dropped fade as an error on the page. Either way the
boot still runs before the first paint.

**`lib/theme.js`** keeps the page with the choice afterwards (the device
changing its mind while System is chosen, another tab choosing) and is the
one way to read or change it: `SkriblTheme.mode()` is the choice (`system`,
`dark` or `light`), `SkriblTheme.get()` what the page wears now,
`SkriblTheme.set(choice)` keeps a new choice and stamps it, and
`SkriblTheme.onChange(fn)` tells you when it changes under you. Never write
the key or the attribute yourself: the key, its values and the attribute are
a contract between the boot and this file. A switch of your own calls
`set()`; how the change looks is yours (the site's Settings cross-fades it
with `document.startViewTransition`).

**The browser's bar** follows too: every `theme-color` meta that carries both
grounds as `data-light` and `data-dark` is set to the chosen one, by the boot
and on every change, whichever the device's media picks. Two keyed by media,
as above, are the device's own until a script runs. A meta without both is
yours and is left alone.

Skribl's own pages only look for `data-theme="light"`; dark used to be the
attribute left off, and is said out loud since the site's Settings. Nothing in
the boot or the library knows your page: any host at Skribl's address gets
the same. `verify_theme.py` holds the boot on a host page (both metas, dark
said with every script blocked), and `verify_socialsettings.py` holds the
site's use of it, its policy included.

## Your viewer's own way of watching

A host that knows how its viewer likes to watch says so on its page's
`<html>`, and Skribl's in-post player (`inlineplayer.js`) reads it there each
time it makes a player (the Skribl site does, from its Settings'
Watching, docs/SOCIAL-SITE.md section 142):

```html
<html lang="en" data-watch-start="fit" data-watch-sound="on" data-watch-self="tap">
```

- **`data-watch-start`**, `fit` or `drawn`: every drawing starts there in
  place of the speed its artist picked (`playSpeed`, the Post sheet's
  "Viewers start at"); the viewer can still change it as it plays. A Flip
  keeps its own pace whatever is said: it has no Fit. Nothing said is the
  artist's pick, as before.
- **`data-watch-sound`**, `on`: players start with sound. A mute or an
  unmute in the tab (the player's own `skribl.inline.sound`, in
  `sessionStorage`) is the viewer's latest word and wins. Nothing said is
  off until the speaker is tapped, as before. On an iPhone the viewer's
  first tap on the page claims the audio session (`lib/audiosession.js`),
  since there is no unmute tap to claim it with.
- **`data-watch-self`**, `tap`: for your own scripts that start a drawing by
  itself. Skribl's faces (`lib/face.js`, `data-play="once"`) read it and
  rest finished, as under Reduce Motion; the player never starts itself, so
  it has nothing else to read.

Change an attribute while the page is open and the next player made reads
it. Say only what your viewer chose: a value Skribl does not know is nothing
said.

## Drawing one from your own composer

Your composer has a row of attachment buttons — photo, video, GIF, poll. One of
them is a Skribl. Pressing it opens the Pad over your feed; the author draws;
"Add to post" puts the drawing on the draft; pressing the button again reopens
the editor with it; your Post button publishes the lot.

**The rule: compose mode publishes nothing.** It hands your composer the
PAYLOAD, not an id. This is not a preference — the alternative is broken twice:
`POST /api/skribls` is create-only, so "publish on Add, republish on edit" makes
every edit orphan the previous skribl and spend another slot of the author's
posting quota; and an abandoned draft would leave a published, shareable skribl
behind that you have no way to withdraw. Hold the payload, exactly as you hold
an image attachment, and post once.

**The editor.** `GET /skribl-pad?compose=1` (with `&gallery=1` to let the
author choose the Skribls gallery, above, or `&face=1` for somebody's
picture: "A face that draws itself", below), in an iframe. An iframe even
though it is your own origin: the Pad is a whole application with its own
stylesheet and some seventy scripts, and putting that inline in your feed has the
two fight over every generic class name. Set the `src` when the button is
pressed, not in your markup — otherwise every visitor downloads a drawing tool
they never opened.

**Nothing in the editor's ⋯ menu leaves your composer without asking.**
Composing, the editor keeps no draft of its own (you hold the drawing once it
is added), so a link out of the frame would take the drawing on the canvas
with it. The menu therefore has no Library and no Public gallery inside a
post (on the editors' own pages it has both); the switch between Pad and
Flip stays, and asks first when there is anything on the canvas. Drafts and
`.skribl` files (Your drafts) are in the menu either way.

**You do not have to write the lifecycle.** `lib/composehost.js` is it —
load it on your composer page and wire your own buttons to the handle:

```html
<script src="{{ skribl_asset('lib/composehost.js') }}" defer></script>
```

```js
var pad = SkriblComposeHost.create({
  frame: document.getElementById('padFrame'),
  src:   document.body.getAttribute('data-skribl-compose'),   // from url_for
  onOpen:  function () { overlay.hidden = false; },
  onClose: function () { overlay.hidden = true; },
  onDone:  function (payload) { draft = payload; showAttachment(payload); }
});
padButton.addEventListener('click', pad.open);
removeButton.addEventListener('click', function () { draft = null; pad.clear(); });
```

It owns four things that are the same in every host and easy to get subtly
wrong: the editor's `src` is set on first open and never in your markup (or
every feed view downloads a drawing tool nobody opened); re-opening an
already-loaded editor pushes the draft's payload in, so the editor shows what
the DRAFT holds rather than whatever it kept from last time; `clear()` resets
the frame, so removing a Skribl does not leave the next pad press reopening it
(and the compose editor keeps no draft of its own, so the author's standalone
Pad draft neither appears in a post nor is overwritten by one);
and the origin is checked inbound and targeted outbound, never `'*'`.

**Keep what is being drawn** (Dec 21). What is on the canvas and not added yet
lives in the frame alone, so a reload, a link followed, or a phone putting your
page away takes it with it. Say what the editor is for before you open it, and
it is kept on the person's own device as it is drawn:

```js
pad.keep(me.id + '/reply-to-' + post.id);   // first: whose it is, and what for
pad.setPayload(draft, 'pad', draftAt);      // then what you hold for it, and when you were handed it
pad.open();
// ...posted, sent, or taken out:
pad.forget(me.id + '/reply-to-' + post.id);
```

Opened for the same thing again, on this page or a later one, the editor comes
up with the drawing as it was left: its lines with their timing, what was
undone, its photo and its song, how it is wrapped, and what was typed for it. The words are yours and nobody else reads them.
Three rules: **say `keep()` first**, since a new key lets go of what the handle
held for the last one (one thing's drawing is never shown at another); **put the
person in the key**, or two people who sign in on one browser meet each other's
drawings; and **`forget()` once it is posted**, or it is offered again. Put away
with its × it stays. Two tabs of your page opened for one key never write over
each other: the second tab's drawing waits beside the first, and the next time
the key is opened the editor offers it in a line of its own ("Another drawing is
waiting, from a different tab at 9:41 PM": Open it, or Keep for later). `forget()`
lets go of the drawing this page drew or was handed, and never of another tab's. `setPayload`'s third argument (a time, in milliseconds)
lets the newer win: what was drawn after you were handed your copy, and never
added, comes back over it. Nothing leaves the device; it is kept for a
fortnight, two dozen drawings at most (`lib/composekeep.js`, which only a
composing editor loads). An editor on another origin than your page keeps
nothing, and neither does one you name no key for: both work as they did. Name
the handle's editor (`create({ editor: 'flip', ... })`) when `src` is Flip's, so
a drawing on its way in is waited for in its own shape.

It does NOT post. Posting is yours — you write your own row and store the id on
it, or you skip the browser entirely and call `create_post()` server-side (see
below). A module that posted for you would have to guess which.

Use `pad.setPayload(existing)` before the first open to re-edit the Skribl on a
post that is already saved. For an animation, say so:
`pad.setPayload(existing, 'flip')`.

**A saved draft, from your own list.** `pad.openDraft(id)` opens the editor
with one of the person's saved drafts on its canvas (`list_drafts()`, under
"A person's drafts on your own page" below: call it on the handle of the
editor that made the draft, its `kind`). It is the editors' own `?draft=<id>`
hand-off, inside your frame: the draft comes from the account, and Add to
post hands it back as any drawing is handed back, through the one builder,
its card and its music cut to the loop included. That is why a draft is
attached through its editor and never posted from its stored object: a
draft is the editor's own serialisation, not what a post carries. Opened
again afterwards, the frame is the one the handle loaded, so the drawing
that was added is pushed back in (the second rule above). The Skribl site's
composer does this from its "Use one you made" (Nov 14).

**Say what you are making.** `pad.say({button, lead, rest, aside})` names it
in the editor, Pad or Flip, on every load until `clear()`: `button` is the
word on the header's button and its sheet's ("Send" where Add would hand the
drawing to a post); `lead` (bold) and `rest` are a pill under the header
("A letter to Ana · only the two of you see it"; while drawing back,
`underlay`'s own pill says them, and folds at the first stroke as ever; on
fresh paper, a pill lying over the drawing goes at the first stroke); and
`aside` sets parts aside, dimmed, each saying your words when tapped:
`{media: "...", editor: "..."}`, the picture and music drawer and the door
to the other editor. Nothing else changes: what comes back on done is a
payload as ever. The Skribl site's drawn letters use it (`docs/SOCIAL-SITE.md`
section 45).

**Offer to post the drawing on its own, as art.** A host that posts a drawing
by itself, with a title and no words (the Skribl site's art posts,
`docs/SOCIAL-SITE.md` section 84), offers it with `pad.art({start, art, post,
line, button, busy, untitled})`, on every load until `clear()` or
`pad.art(null)`, and passes `onArt(payload, preview, title)` to `create`. The
editor's Post sheet, Pad and Flip alike, then shows a pill where its head was:
your `art` and `post` words for the two ways ("Post as art", "Add to a
post"), starting on `start` (`'art'` or `'post'`), your `line` under it while
art is chosen, the title asked first (`untitled`, the field's word for none),
and your `button` with an artist's palette. Chosen, the drawing comes back
with its title to `onArt`, not `onDone`, and your overlay stays up, its sheet
saying `busy`, while you post it. Posted, go on (the Skribl site opens the
art's page); refused, call `pad.refuse(words)` and the sheet says them, with
Try again on its button, which hands the drawing back to `onArt` again; kept
without posting (the Skribl site holds the drawing for somebody signed out
and asks them to sign in), call `pad.kept()` and the sheet goes away as it
was, then `pad.close()`. The editor still publishes nothing. It is never offered on a face, a paper or a
tune, and an editor drawing back takes no offer. A host without `onArt`
never sees one.

**Drawing back, in three taps.** `pad.underlay({payload, first, own})` opens
a fresh editor with somebody's drawing faint under the pen (Draw back:
`lib/drawback.js`); what comes back on done is the new drawing alone, and
joining the two is yours (the Skribl site's `social/drawback.py`). Pass
`lines: true` as well and the editor hands the drawing straight back when
the Pad's Done or either editor's Add is pressed, without its Post sheet,
and `onDone`'s fourth argument says in a few words what that sheet would
have asked: `{start, before, paper}`, where a viewer starts ("Auto", "Fit", "2×";
null on Flip, which asks none) and what shows before Play ("the finished
drawing", "the drawing at 0:12", "page 3 of 8", "wrapping paper"). Say them
under the drawing, each a button that calls `pad.open()` and then posts
`skribl:compose:sheet` to the frame (the Skribl site's overlay `sheet` does
both), which opens the editor's own sheet on the drawing; Add to post hands
it back again with the lines as chosen. The same argument carries `paper`,
its wrapping paper: `''` with none on, the paper's own name with one ("Kraft
with string"; "the one you drew", "one of yours", "a photo"), and null where
the sheet has no Wrap row. Say it as a line of its own ("Wrapping paper:
none · Add"; with one on, its name and Change, and Before Play steps aside,
since the paper is what shows before Play), and post `skribl:compose:sheet`
with `on: 'paper'` from it: the sheet opens with its Wrap row on Wrapping
paper, the shelf in view (the Skribl site's comment box and Draw back: its
owner's "C for the wrapper", Dec 12; `docs/SOCIAL-SITE.md` section 107).
A post of the person's own that has words (`payload.bloob`) can say who they
are for in the same way (`for` is `"me"` where they are just for its maker), and
its button posts `on: 'words'`: the sheet opens at that choice, the keys on it.
Without `lines` the sheet asks them,
as ever: a host that does not show them never loses them. The Skribl site's
Draw back does this (the owner's 2A, Dec 11; `docs/SOCIAL-SITE.md` section
100).

**Any drawing, in three taps, and what it goes into.** A drawing that is not
drawn back can come straight back too: open the editor at
`/skribl-pad?compose=1&lines=1` (and `/flip?compose=1&lines=1`), and the Pad's
Done and either editor's Add hand it back without the Post sheet, `onDone`'s
fourth argument carrying the same `{start, before, paper}` to say under it, each line
opening the sheet as above. Add `&into=comment` where the drawing goes into a
comment rather than a post, and the sheet, when it is opened, says so ("Add to
your comment", "It goes in your comment, and plays there", its button "Add to
comment"). Neither applies to a face, a wrapping paper or a tune, which hand
back something else. The Skribl site's comment box does both (its owner's
yes, Dec 12; `docs/SOCIAL-SITE.md` section 105); its composer, where people
post their own, keeps the sheet.

**One button, both editors.** Your composer needs one Skribl button, not two.
The Pad opens; its ⋯ menu's "Flip Mode" row, while composing, opens Flip in
the same frame, in compose mode, and Flip's "Skribl Pad" row comes back.
Either one ends in "Add to post" and hands back a payload. Switching with
unadded work on the canvas asks first, unless you asked for it to be kept (KEEP
WHAT IS BEING DRAWN, below): then it waits in the editor it is in, and nothing
is asked.
The frame can therefore hold either editor, so the handshake names it (`ready`
and `done` carry `editor: 'pad' | 'flip'`) and `composehost.js` hands a drawing
back only to the editor that made it — a one-page animation and a Pad drawing
share a payload shape. Reopening shows whichever editor holds the drawing.

**The editor brings its own close.** In compose mode both editors lead their
header with a × beside the skribl wordmark; it sends `skribl:compose:cancel`
and `composehost.js` closes your overlay, keeping the frame, so the drawing is
still there on the next press. Do not float a close of your own over the
frame: on a phone it lands on the editor's ⋯ button. On a phone, give the
overlay the whole screen, as a phone composer does; the header needs the room.

**Your hand opens inside the editor's own frame.** In the Text drawer, "Make
yours" and "Edit your hand" open Your hand (the page where a person draws
their own letters) in a layer over the editor, in a frame of its own inside
the frame you hold (`lib/handover.js`). Your page and your frame do not
change, the drawing stays under it, and nothing is asked of you. Before
Nov 19 the frame you hold went to Your hand instead, and came back as the
editor by itself with the drawing gone. It is the one place Skribl frames one
of its own pages, so a framing header of yours that covers Skribl's pages has
to allow the same origin, as Skribl's own policy does (`frame-ancestors
'self'`); a header that already lets you frame the editor lets it frame this.
While it is up it is a dialog, and keeps the keyboard as one: Tab goes round
Your hand and never reaches the controls your page has each side of the
frame, Escape closes it, and no key pressed then reaches the editor under it.
Nothing is asked of you for that either.

**The handshake** underneath it, all `postMessage` — you need this only if
you are not using the module:

    editor -> host   skribl:compose:ready    up; send a payload if re-editing
    host   -> editor skribl:compose:load     {payload} put this back on canvas
    editor -> host   skribl:compose:done     {payload, preview, hasAudio,
                                             editor, lines}, and {as: 'art',
                                             title} when art was chosen
                                             where it was offered
    host   -> editor skribl:compose:underlay {payload, first, own, lines}
                                             draw back: a drawing faint under
                                             the pen; `lines`, handed back
                                             without the Post sheet
    host   -> editor skribl:compose:sheet    {on} open the Post sheet on the
                                             drawing laid in; on: 'paper',
                                             its Wrap row on Wrapping paper;
                                             'words', at who its words are for
    editor -> host   skribl:compose:cancel   closed without attaching
    host   -> editor skribl:compose:guide    {file} a face's photo to trace
    host   -> editor skribl:compose:help     open the editor's How it works
    host   -> editor skribl:compose:art      {start, art, post, line, button,
                                             busy, untitled} offer art; any
                                             other start takes it back
    host   -> editor skribl:compose:refused  {words} the art was not posted
    host   -> editor skribl:compose:kept     the art was kept, not posted:
                                             the sheet goes away as it was

`guide` is the face mode's alone ("A photo to trace", below); anywhere else
the Pad ignores it. `help` is the next paragraph's.

**Sending people to the editor's own How it works.** A page of yours that
explains your site can send people on to the Pad's and Flip's own help
(their ⋯ menu's "How it works": a question in your own words, examples to
watch, a little book), two ways. From a link, the editor's address with
`?help=1`: it opens once the page has loaded, and the flag leaves the
address, so a reload does not open it again.

```python
url_for("skribl.skribl_editor", help=1)   # or "skribl.skribl_flip"
```

From your composer, ask the editor you already hold, once it has said
`ready`, so the person stays inside your site and Add still brings a
drawing back:

```js
frame.contentWindow.postMessage({ type: 'skribl:compose:help' }, location.origin);
```

Asked while it is already open, it is left as it is. The Skribl site does
both: its own How it works page opens the editor inside a post for somebody
signed in, and links to the editor's address for a visitor.

Target your own origin, never `'*'`, and check `e.origin` on the way in — a
wildcard hands the author's drawing to whatever page is framing the editor. If
you run Skribl on a different origin from your feed, set
`window.SKRIBL_COMPOSE_ORIGIN` on the editor page to your feed's origin.

**Showing the draft.** `{{ skribl_inline_draft('draft') }}` renders the box and
`SkriblInline.attach(el, payload)` fills it — the real in-post player, on a
drawing that is not posted yet. Use it rather than the `preview` PNG for the
attachment itself: a composer that previews a thumbnail is previewing something
other than what it will publish. The `preview` is there for a chip or a list row
where a full player is too much.

Pass the id to the macro rather than wrapping it in a div of your own — `attach`
takes the player element itself. `skribl_inline_draft(id, controls=false)` drops
the mute/loop cluster for a page that has its own transport, and
`progress=false` hides the player's own progress hairline for a page that
draws its own scrub track — `/library` passes both. `line=True` gives the
draft a post's line under it instead (`line_waits`, `full` and `full_meta`
as `skribl_inline`'s): the scrubber, the speeds, mute, loop and full screen.
The player finds the line as the box's next sibling when `attach` runs; a
page that frames the box (the Skribl site's Studio, whose board clips its
drawing) moves the line out of the frame after `attach`. Its words come from
the box's `data-skribl-line`, set before `attach`, and a sitting is placed at
its `begins` over its `play`, a draft's line keeping both
(`list_drafts`' `line`).

The draft takes its drawing's shape, as the post will: each time `attach` or
`adopt` hands it a drawing, the box follows that drawing's canvas, so a 4:3 or
a tall drawing has no bars beside it. It stays at most `min(45vh, 360px)` tall,
so a tall drawing leaves your Post button on the screen, and it starts at the
left edge of whatever holds it, like the words above it. Nothing to add for
it. A page laid out around a 16:9 box passes `shaped=false` and keeps that box
(`/library` does).

**Posting.** One `POST /api/skribls` with the payload, plus whatever your post
needs: `title` (what `/s/<id>` unfurls with), `caption`, and
`"visibility": "public"` — the API defaults to `unlisted`, and a feed's composer
is exactly the caller that means otherwise. Store the returned `id` on your post
row and render it with `{{ skribl_inline(post.skribl_id) }}`, its size and its
line as above. The answer carries those three as well (`canvas_w`, `canvas_h`,
`line`: the listing's own values for the post), so a page that puts the new
post in without a reload, as `/feed` does, can give it its shape and its
numbers at once; with the id alone it sits in the 16:9 box until a reload.

`GET /feed` is all of the above, working, in
`skribl/static/feed.js` — that file is written to be read as the host-side
recipe. `harness/verify_compose.py` drives it end to end and counts the POSTs.

**What compose mode does NOT change:** the payload. `editor_post.js` has one
`buildPostPayload()` and both endings call it, so a skribl your composer
attaches is byte-for-byte what the Pad would have posted — same serialisation,
same share-card thumbnail, same mono audio bake.

**What it renders: all of it.** Pad replays, Flip documents with their per-page
holds, the background colour, a photo or base-snapshot underlay, the posted
audio loop — and, since the v277 review, the wet/dry stroke compositor. A
stroke below 100% opacity used to be drawn here as a row of translucent stamps,
so its overlaps stacked and the feed showed a scalloped, banded version of a
drawing that is smooth on `/s/<id>`.

**And it keeps the drawing's shape.** Without `canvas_w` and `canvas_h` the
box is 16:9, because that is the widest canvas a drawing can have, and
anything else letterboxes inside it; with them it takes the drawing's own
shape (above). Until v305 the drawing itself did not — the canvas carried a definite CSS width and height, so the
box's two maximums clamped each axis separately and a 9:16 drawing was drawn
216% too wide, in your feed as much as in Skribl's own. If you style the embed,
do not give `.skribl-inline-canvas` a width or a height: `auto` is what lets
the bitmap's own ratio drive the fit.

**And it frames a background photo the way the author framed it.** Until v306
the underlay was hard-coded to `cover`, so a photo composed with **Fit** was
letterboxed in the editor and on `/s/<id>` and cropped in your feed. It reads
`lib/photofit.js` now — the same module both editors and `/s/<id>` read — which
is why that file is one of the assets `skribl_inline_assets()` loads.

**And it fades and softens that photo the way the author did.** Opacity and
blur were the last gap: the editor and `/s/<id>` hang the photo in a real
`<img>` and let CSS do both, while a feed box has one canvas and did neither,
so a photo composed at 40% painted opaque in your feed and one composed soft
painted sharp. The one is `globalAlpha`; the other is `lib/photoblur.js`, which
the player fetches for a softened photo alone: so many of the drawing's own
pixels on any screen, with no rim at its edges, and by hand where a canvas has
no filter of its own, as in Safari on an iPhone.

There is no known fidelity gap now. `verify_inline.py` pins each closure with a
row that goes red without it — the compositor with a translucent fixture
rendered twice, the aspect at 9:16, 4:3 and 1:1, both fits of a photo sampled
across the canvas, a 40% photo measured against its composite over the
background, and a hard edge whose step collapses under an authored blur.

## Placing the Skribl inside the post's text

A post can be a paragraph, then the drawing, then more words. Skribl does not
decide where the drawing goes: `{{ skribl_inline(post.skribl_id) }}` renders
wherever your template calls it, and a page can hold as many as it likes. What
your side needs is somewhere to keep the position, and a render that honours it.
One Skribl per post is the shape this section describes.

**Keep the position when the drawing is attached.** When "Add to post" hands
your composer the payload, record where the author's cursor was. How depends on
your composer: a plain textarea can take a marker at the caret, a rich-text
editor can insert a Skribl node, and a form can store a character offset beside
the text. Your post body is the right place for it on your side.

The `/skribl/feed` demo does the simplest thing instead: it records no position,
and the drawing always follows the words, the way a photo does. It used to type
a `[skribl]` marker at the cursor, and on a phone that was the most confusing
thing in the composer: a bracketed word in your own sentence, one backspace from
gone. Its feed still splits a post that carries one, so posts written then keep
their layout. Choose a marker only if your authors really need words below the
drawing, and if you do, show the drawing where it sits rather than the marker.

**Render the text in two halves.** Split at the stored position: words before
it, then the player, then words after it.

```jinja
{% set parts = post.body.split('[skribl]', 1) %}
<p>{{ parts[0] }}</p>
{{ skribl_inline(post.skribl_id, canvas_w=post.canvas_w, canvas_h=post.canvas_h,
                 title=post.skribl_title) }}
{% if parts|length > 1 %}<p>{{ parts[1] }}</p>{% endif %}
```

A post with no marker (written before you added this, or one whose author
deleted it) splits into one part and keeps the old order: text, then drawing.
Escape each half as you already escape post text. The marker is a position,
never markup.

**The title line.** Pass `title=` and a line with the drawing's name and the
word Skribl renders under the player, the way a caption follows a photo. Leave
it out and nothing renders. That is the right choice if your layout already
prints the title, and it is what every template written before this does. Pass
the drawing's own name, not the opening words of the post: a title derived from
the post text prints those words twice.

## When your composer is a form, not a browser

Everything above assumes the browser posts the Skribl. If your composer is a
server-side **form** — the author types a caption, attaches things, and their
browser sends one `POST /compose` to your own view — then having your server
turn round and POST to its own JSON endpoint is the wrong shape. It costs a
second request, a second authentication and a second CSRF exchange, and, the
part that actually breaks, a **separate transaction**: a failure between the two
leaves you a Skribl nothing points at, or a post pointing at a Skribl that was
never stored.

Call the function instead. It is the same code the endpoint runs — the endpoint
calls it too:

```python
from skribl import create_post, SkriblRejected

@app.post("/compose")
@login_required
def compose():
    body = request.form.get("body", "")
    drawing = json.loads(request.form["skribl_payload"])   # the hidden field
    drawing["visibility"] = "public"                       # default is unlisted
    drawing["title"] = body[:80] or "Untitled Skribl"

    try:
        made = create_post(drawing, author_id=current_user.id)
    except SkriblRejected as exc:
        flash(exc.message)                 # the wording Skribl's own composer shows
        return redirect(url_for("compose_form"))

    db.session.add(Post(body=body, author_id=current_user.id,
                        skribl_id=made.public_id))
    db.session.commit()          # ONE commit. The Skribl and your row, together.
    return redirect(url_for("feed"))
```

**One transaction is the whole point.** `create_post` flushes and uses
savepoints; it never commits and never rolls back. Your `db.session.commit()`
makes the Skribl and your post row durable together, and your rollback takes
both. `harness/verify_createpost.py` asserts exactly that, in both directions.

**What you get back.** `made.public_id` is the string for
`{{ skribl_inline(post.skribl_id) }}`. `made.post` is the flushed `SkriblPost`,
so `made.post.id` is available if you would rather hold a foreign key, and its
`canvas_w`, `canvas_h` and `line` are the macro's `canvas_w`, `canvas_h` and
`line_info` (`examples/host_app` looks them up by public id for its feed). There is
no `url` on it: building one needs `url_for`, which outside a request needs a
configured `SERVER_NAME`, and this function should not require either — call
`url_for("skribl.skribl_player", public_id=made.public_id)` yourself when you
want one, which is also the only spelling that stays right under a `url_prefix`.

**What it raises.** `SkriblRejected` for anything the author can fix — bad
shape, an over-long title, an unknown visibility, media past a cap. `.message`
is the same string the JSON endpoint puts in its `error` field and is safe to
show; `.status` is the code the endpoint would answer with. `SkriblUnavailable`
means five id attempts collided and the caller should retry.
`SkriblIdempotencyRace` only appears if you passed an `idempotency` pair.

**THE RATE LIMITER IS NOT YOURS FOR FREE, and this is the one that will catch
you out.** Skribl's IP limiter counts *requests to Skribl's endpoint*. A call to
`create_post` is not one, so **nothing throttles this path but you**. It is not
an oversight and it cannot be switched on: `_client_ip()` reads the Flask
`request` and the reservation is settled in a Flask teardown, so the limiter
cannot run in a management command or a worker at all. If your compose view is
reachable by an authenticated user — it is — put your own limit on it, the same
way you already limit posting text.

**Anonymous authors.** `author_id` has no default. Pass `None` deliberately for
an anonymous post; do not leave it out and hope. There is no resolver here
because a function that guesses the author is how every visitor once became
user 1 and could read user 1's private posts.

## Saved drafts: keep a drawing on the account, open it in the composer

The Pad's and Flip's ⋯ menu carry **Save draft** and **Open a draft…**. With
`current_user_id` set and someone signed in, a draft goes to the author's
account (`skribl_drafts`, through `/api/drafts`), so it opens on any device they
sign in on, and inside your composer: press the Skribl button, ⋯ Open a draft,
pick it, Add to post. Signed out, or with no `current_user_id`, the same two
rows keep drafts in that browser only, and the menu says which.

* **A draft is not a post.** No link, no player, no listing, no visibility and
  no spent post quota; the Library lists it under Drafts, not with posts. Posting one does not delete it; the
  author does, from the list.
* **Its author only.** Anyone else, and a missing id, get the same 404 for
  read, overwrite and delete. Signed out is 401. Writes need the CSRF header
  your mount already supplies.
* **The bounds a post meets**, plus `SKRIBL_MAX_DRAFTS` per author (409 at the
  cap, with words that say to delete one; overwriting an existing draft still
  works there) and `SKRIBL_MAX_DRAFT_BYTES` for all of one author's drafts
  together (default 200 MB, also a 409). Draft writes spend the same attempts
  budget as posts, and a thumbnail must be a JPEG, PNG or WebP data URL whose
  bytes are one.
* **A Flip draft opened from the Pad** hands over to Flip in the same composer
  (`?draft=<id>` on Flip's own menu link, dropped from the address once read),
  so Add to post still lands in your form.
* **The Library lists them too** (v317): a Drafts tab beside Skribls, and
  `/library#drafts` opens on it. Open goes to the editor that made the draft;
  Delete asks first. An editor that already holds work when a draft arrives
  by link asks before replacing it.
* **No commit here either.** The routes flush; your `after_request` commits,
  as for everything else (Transaction ownership, below).

`harness/verify_clouddrafts.py` drives all of it in `examples/host_app`.

**A person's drafts on your own page** (Nov 14: the Skribl site's profile,
its Drafts tab). `skribl.list_drafts(author_id)` hands back the person's
saved drafts, newest saved first, the list the editors' Your drafts and the
Library show: each `{id, kind, title, thumbnail, sizeBytes, createdAt,
updatedAt, line}`, `kind` `"pad"` or `"flip"`, `thumbnail` the editor's own small
picture as a `data:` URL (a JPEG, PNG or WebP Skribl checked when it was
saved) or `None`, `line` what Skribl read of the drawing when it was saved,
`{"drawn"}` and, from the Pad's takes, `"sittings"` and `"over"` (each only
when known; `None` for a draft saved before Dec 12, until it is saved again);
a Flip's, from its own takes, `"sittings"`, `"over"` and `"pages"` (M4); and `"words": True` for one that is its words and nothing drawn (Jan 1), so that a list can call it what it is. No payload is read; it reads only, on your session, and
flushes and commits nothing. Pass the id your `current_user_id` hands Skribl
for that person, and show the list only on a page that is theirs alone: a
draft is its author's and nobody else's. Asked for nobody (`None`) it
refuses, as `GET /api/drafts` answers 401.

`skribl.max_drafts()` is how many drafts one person may keep
(`SKRIBL_MAX_DRAFTS`, 100 unless your site sets it), so that page can say,
near the limit, how many more fit (M4, Dec 19: the Skribl site's Studio says
"92 of 100 drafts" from ten short of it, and at the limit what makes room).
It reads the setting only. A save past it is refused (409) with words a
person can act on.

`skribl.drop_draft(author_id, draft_id)` lets one go once it has become a
post (Dec 12, the Skribl site's Studio: its Release posts a draft as art,
and the draft goes in the same transaction as the post, so the piece is in
one place, never both and never neither). It hands back `True` when the
draft was that person's and is gone, `False` when it was not there or was
somebody else's (nothing changes, nothing is raised: your post stands all
the same). It flushes and commits nothing.

`skribl.draft_from_post(public_id, author_id)` goes the other way (Dec 20,
the Skribl site's Back to your Studio): a drawing that person posted, made
a draft of theirs again, so you can let the post go and keep the drawing.
The draft is the drawing whole: its payload as `read_payload` reads it, with
its picture and its music as data, its title, the editor that made it, and
its own small picture where the post kept one. It is saved as any draft is,
so the drafts' limits hold. It hands back the new draft's id; raises
`SkriblNotFound` for a post that is not there or not that person's (one
answer for both), and `SkriblRejected` (`.message` safe to show, `.status`
409 when their drafts are full) when the drafts will not take it. It
flushes and commits nothing: let the post go (`delete_post`) in the same
transaction, so the piece is in one place, never both and never neither.

To open one in your composer, give its id to the compose handle of the
editor that made it, `pad.openDraft(d["id"])` ("A saved draft, from your
own list", above). To open one on its own page, link to the editor that made
it with `?draft=<id>`, the editors' own hand-off:

```python
url_for("skribl.skribl_flip" if d["kind"] == "flip" else "skribl.skribl_editor", draft=d["id"])
```

The editor opens it as its own Your drafts does: the id is dropped from the
address once read, a drawing already on the canvas is asked about in one
line before anything replaces it, and Save goes on updating that draft. It
needs the person signed in to Skribl (your `current_user_id`) on the
editor's page too. `verify_hostseams.py` ("A person's drafts") asks it as a
host does, and `verify_seam.py` holds the source.

## Taking one back: delete and revoke

An external review of v277 named this the largest product gap: Skribl could
create and read, and offered nothing for a Skribl already published. People
share the wrong drawing, publish something private, pick the wrong audience,
delete the host post a Skribl was attached to, or are asked to take something
down. Two operations, because those are two different wishes.

```python
from skribl import delete_post, set_post_visibility, SkriblNotFound

# Gone. The share URL 404s, the media associations go with it.
try:
    delete_post(public_id, author_id=current_user.id)
except SkriblNotFound:
    abort(404)
else:
    db.session.delete(my_feed_row)
    db.session.commit()          # both, or neither

# Still theirs, no longer reachable by the link they sent.
set_post_visibility(public_id, "private", author_id=current_user.id)
db.session.commit()
```

**`SkriblNotFound` means "no post you may act on", and it will not tell you
which.** A post that does not exist and a post belonging to somebody else raise
the same exception with the same message, on purpose: anything else is an
oracle for which public ids are real and who owns them. Answer 404 for both.
Do not translate one of them into a 403 — that puts the disclosure back.

**`SkriblRefused` means the change itself cannot be made**, and says so in its
`message`: a visibility outside the accepted set (checked before any lookup,
so it reveals nothing), or an author changing who may see a skribl the site
withheld (only an operator, `require_author=False`, sets or lifts
`"withheld"`). The Skribl site's eye on a person's own Gallery, which moves a
drawing between `"public"` and `"unlisted"` as its author, answers it as the
drawing having been taken down.

**`author_id=None` is refused, not privileged.** It means "nobody is signed
in", so identity alone authorises nothing. A management command that genuinely
must remove any post passes `require_author=False` — in code, once, the same
shape as `csrf=False`, and `python -m skribl.takedown` is that command.

**Posts whose `user_id` is NULL cannot be claimed by merely authenticating.**
No user_id matches NULL, so one host user cannot delete another visitor's
anonymous post. They ARE deletable by whoever holds the capability minted at
creation, which is the whole point of it.

> Until v281 this paragraph said an anonymous caller "may delete nothing" and
> that NULL-owner posts could *only* be removed with `require_author=False`.
> Both were true in v278 and were falsified by the v279 capability. The same
> wrong sentence was also sitting in `skribl/deletion.py`'s header.

**The transaction is yours, exactly as with `create_post`.** Both functions
flush and neither commits, so your feed row and the Skribl go together.

**The bytes are not deleted here, and that is deliberate.** Media objects are
content addressed, so the photo in the post you are deleting may be the same
object as the photo in one you are keeping; only a reference count across the
whole table can say. `sweep_orphans()` owns that, conservatively — see
*Maintenance jobs*. What deletion *does* guarantee immediately is that the
bytes stop being **reachable**: `/media/<key>` authorises through the
association rows, and those are gone with the post.

**HTTP: `DELETE` and `PATCH /api/skribls/<id>` are always registered, and what
makes that safe is the capability rather than their absence.** v278 gated them
on `current_user_id` being set, reasoning that a DELETE on an unauthenticated
API is a button erasing any Skribl anyone can name. True of an *unauthorised*
delete — and the gate's cost was that the standalone product could not revoke
anything at all, which an audit called the release's worst problem.

A caller must present something. An owner presents their identity; an anonymous
author presents the `deleteToken` from the create response, in the JSON body:

```
DELETE /api/skribls/<id>     {"deleteToken": "..."}
PATCH  /api/skribls/<id>     {"visibility": "private", "deleteToken": "..."}
```

Neither is optional. A stranger with only a public id gets 404, so does a wrong
token, and so does a token minted for a different post. `PATCH` takes
`visibility` and optionally `deleteToken`, nothing else.

**Three request headers a client may send on `POST /api/skribls`, all
optional.** `Idempotency-Key` makes a retry after a lost response resolve to
the post the first request created (a `200` with `idempotentReplay: true`
instead of a duplicate `201`), and is scoped so one client's key can never
resolve to another's post: by the author when your `current_user_id` supplies
one, otherwise by `X-Skribl-Client`, a random secret the browser mints once and
keeps (32–128 urlsafe-base64 characters; `lib/posted.js` does this for Skribl's
own editors). An anonymous request with a key and no client header gets no
replay namespace at all, deliberately — the alternative was two strangers
reusing a key and seeing each other's unlisted post. `X-Skribl-Delete-Token`
lets an anonymous client mint its own revocation key, in the same shape, so
that the key is held before the answer arrives rather than handed over exactly
once in an answer that may never arrive; the server stores its hash and
returns it as `deleteToken` like one it minted itself. A malformed value on
either header is ignored, not refused. Skribl's own editors mint both from
Web Crypto or not at all: without `getRandomValues` neither header is sent
and the server mints the key, so a client never downgrades a capability's
entropy to `Math.random` (RE-AUD-001). `create_post()` takes the same key as
`delete_token=`; it is ignored for an owned post, which is authorised by its
owner and gets no capability.

**IF YOU BUILD YOUR OWN DELETE UI, DO NOT TREAT 404 AS CONFIRMED DELETION.**
The ambiguity above is deliberate and it cuts both ways: the same 404 answers
"no such post" and "your token is wrong". A client that reads it as success
will report a deletion that did not happen and, if it also tidies up, throw
away the credential for a post that is still live. Skribl's own tray made
exactly that mistake until v281 and an audit caught it. Treat 404 as UNKNOWN,
keep the credential, and tell the person to check the link.

If your own views own the lifecycle, ignore the routes and call the Python
functions — you have already decided who is asking.

**If you would rather Skribls were never revocable, say so to your users.**
Permanent publication is a defensible product choice. Silently having no way
back is not.

`harness/verify_deletion.py` holds all of the above: that the two refusals are
indistinguishable, that a wrong token and a token minted for another post both
404, that the associations go even where SQLite's cascade does not fire, and
that the functions flush without committing. (Until v280 this sentence said the
suite proves "the routes do not exist without an identity" — v279's change made
that false and the v279 sweep read the paragraph above it and not this one.)
`harness/verify_deletion_foundation.py` covers the layer beneath — cascade,
media unreachability, orphan sweep — on PostgreSQL.

### A person who leaves: author_skribls and delete_author

**When one of your people deletes their account** (Dec 16: the Skribl site's
delete page, which takes their drafts and their drawings in no post with
them), two calls do Skribl's part. `skribl.author_skribls(author)` is every
skribl one author made, at every visibility (public, link-only, private, and
any your host holds), the newest version of each, as a subquery of
`skribl_id`, `created_at` and `visibility`, for a page that is theirs alone:
the confirm that says what goes before anything does. Leave out what your own
rows show elsewhere (a post's drawing, a face), as with `shared_skribls`. No
payload is read, and `None` is refused (`ValueError`).

`skribl.delete_author(author_id)` then takes all of it away: every skribl they
made, each through `delete_post`'s own steps (its earlier versions, media
rows, reports, pictures and paper; the bytes are the sweeper's), every draft
they saved, and every paper they drew and kept. It answers how many went,
`{"skribls", "drafts", "papers"}`, flushes and never commits, so your rows and
these go together, or neither does. `None` is refused (`ValueError`): nobody's
everything is not a thing to take. Call it last, once your own rows that hold a
drawing of theirs have let go of it each its own way, and once your row for the person
has gone: with a foreign key on it, whatever they were doing in another tab is in by
then, and what it made goes with the rest. The Skribl site's `accounts.delete_person`
does both.

```python
from skribl import author_skribls, delete_author

mine = author_skribls(user.id)
in_no_post = db.session.execute(
    sa.select(sa.func.count()).select_from(mine)
    .where(~sa.exists().where(MyPost.skribl_id == mine.c.skribl_id))).scalar()

# ...and once they have said yes:
for post in user.posts:
    db.session.delete(post)
delete_author(user.id)           # the posts' drawings too: every one is theirs
db.session.delete(user)
db.session.commit()              # all of it, or none of it
```

### Posts nobody can revoke, and the door that exists for them

**A post created before v279 has no capability, and no migration can give it
one.** The column is nullable, so every pre-existing row holds NULL, and
`_token_matches()` refuses NULL deliberately: an empty token matching an empty
hash would make the whole anonymous back-catalogue deletable by anybody.

There is no cryptographic repair. The server never held a secret proving which
browser created those rows. The tempting shortcut — treat possession of the
share URL as authority — is exactly backwards, because the URL is the thing the
author gave away; the recipients have it too.

So the answer is operational, and v280 ships it:

    python -m skribl.takedown --list-orphans          # how many, and which
    python -m skribl.takedown <public-id>             # dry run: what is it?
    python -m skribl.takedown <public-id> --delete
    python -m skribl.takedown <public-id> --visibility withheld

Dry by default, like `python -m skribl.sweep`. It refuses to guess: one public
id, no search, no wildcard, no `--all`. Exit 1 means no such post, exit 2 means
it could not run — distinct so a runbook can alert on them separately. The
media bytes are left to the sweeper, which is the only thing that can tell
whether another post shares them.

**Run the census before you upgrade**, so you know whether this affects anyone:

```sql
SELECT COUNT(*) FROM skribl_posts
WHERE user_id IS NULL AND delete_token_hash IS NULL;
```

Zero means the gap is theoretical for your deployment. Non-zero means those
authors cannot withdraw their own posts and you are their only route, so decide
who answers that mail before you need to.

**The same door is not only for legacy rows.** It covers a post-v279 author who
cleared their site data, a moderation decision, and a legal takedown. Those
needs are permanent; the legacy back-catalogue is the part that shrinks to
nothing over time.

`harness/verify_takedown.py` drives the CLI as a subprocess, so the exit codes
it asserts are the ones your runbook will see.

### Your user id can be any shape

`user_id` is **opaque text**, up to 255 characters. Skribl never does
arithmetic on it, never sorts by it and never joins to a users table it does
not own — it compares it for equality and nothing else.

Until v279 the column was `Integer` while this document said "your user id",
so a host using UUIDs, ULIDs, an OAuth `sub`, an LDAP DN or an email could not
integrate: creation failed at flush and `GET /api/skribls?user_id=` answered
400 before it queried. An audit put it as *do not leave the API generic while
the schema is not*, and it was right.

**Integer hosts need do nothing.** `42` is stored as `"42"` and matches when
you pass `42` back; every comparison normalises both sides. The only place the
difference is visible is raw SQL against the column.

**One API-visible consequence, called out rather than left to be discovered.**
`author.id` in `GET /api/skribls` and `GET /api/skribls/<id>` is now a JSON
**string**: `{"id": "7"}` where it used to be `{"id": 7}`. That is the honest
shape for an opaque identifier, but if your client compares `author.id` against
its own numeric user id, it has to compare as text.

**Upgrading a populated database** runs `b7d240ac91e3`. On PostgreSQL that is
`ALTER COLUMN ... TYPE varchar(255) USING user_id::varchar(255)` — a total cast,
no row at risk, `NULL` preserved. On SQLite the table is rebuilt through
`batch_alter_table`. The downgrade refuses if any id is non-numeric rather than
truncating it, because a post whose owner silently became `0` is a post anybody
can delete.

## Changing a posted drawing: replace_post

A person posts a drawing, then sees the stray line, or wants the moon the cat
was missing. `replace_post` takes the drawing as their editor hands it back
and makes it the drawing's **newest version** (the Skribl site's Edit post is
built on it: DECISIONS.md, "Edit post, built").

```python
from skribl import replace_post, SkriblNotFound, SkriblRefused, SkriblRejected

try:
    made = replace_post(row.skribl_id, payload, author_id=current_user.id,
                        keep_previous=something_of_mine_names(row.skribl_id))
except SkriblRejected as exc:      # the drawing itself: the same words create_post says
    return {"error": exc.message}, 400
except (SkriblNotFound, SkriblRefused):
    abort(404)
row.skribl_id = made.public_id     # your row, on the newest version
db.session.commit()                # both, or neither
```

**A new version is a new row, with an id of its own.** Every picture of it
therefore has an address no browser has kept: a poster kept for a minute, then
shown once more while it is asked again (`PICTURE_KEPT`), would otherwise show
the old drawing after Save. Its date, its plays (and the rows Hot reads), its
reports, who may see it and its anonymous key come with it: it is the same
drawing. The payload's own `visibility` is not read.

**The version before names the newest** (`skribl_posts.replaced_by`). It is
listed nowhere. Its link page sends people on to the newest, so a link somebody
was sent keeps working and shows the drawing as it is now. Whether it keeps its
drawing is yours to say: `keep_previous=True` where something of yours names it
(the Skribl site keeps the version a draw-back answered, and plays it under the
answer), else it is emptied and every request for it, its drawing and pictures
too, goes on to the newest. `delete_post` on the newest deletes every version, and
`set_post_visibility` on it sets them all.

**Asked for by an earlier version's id**, from a page that was open since before the
change, nothing is done to the drawing, whether that one was emptied or kept whole.
Whoever may change it is told so: `SkriblChanged`, which is a `SkriblNotFound` and whose
words are safe to show ("This drawing has been changed since you opened it. Open it again
first."); anybody else meets the plain `SkriblNotFound`, as for any drawing that is not
theirs. Their page is of the drawing as it was, and so is whatever you checked before you
called: that it is in no post of yours, say, which the drawing as it is now may be.
Three mean the drawing, whichever version they name, its newest and the earlier ones with
it: an operator's call (`require_author=False`), a report, and a delete or a
`set_post_visibility` with the drawing's own key, where it is still its key (a browser
that never heard the answer to its own change has only the id from before it). A play of
one kept whole is its own; fetched to be changed (`?for=edit`, `?for=wrap`), either kind
is answered with the newest, whose `id` is what the change is then saved to.

**Two things at once to one drawing go one after the other.** Whatever writes to a posted
drawing (a change, a delete, who may see it, its description, its wrap, a play being
counted, a report) takes the drawing's row first and reads it after, and does it to the
newest version (`deletion.hold_newest`). **Where a row of yours names the drawing, take
yours first, and read the id from it then**: between your reading of it and your call,
somebody's other tab may have saved a change, and the drawing has a new id. On the Skribl
site that is one `SELECT … FOR NO KEY UPDATE` in front of each of its buttons
(`social/posts.py` `hold_post`), and `harness/verify_atonce.py` presses every two of them
at once, on PostgreSQL. (SQLite has one writer, and needs none of it.)

**Media it already has come back by their address.** An editor that opened a
posted drawing (fetch it with `?for=edit`, which is not counted as a play)
holds its photo and its music by the address the store gave them and sends them
back so: nobody re-uploads a song to keep it. An address is taken only where it
is one of this drawing's own, so nobody attaches somebody else's media by
naming it; anything else in a media slot meets `create_post`'s checks.

Authorised as `delete_post` is (its author, the anonymous author's key, or
`require_author=False` once your own code has checked). Flushes; never commits.
A payload that does not say its title or its caption keeps the drawing's own.

**Over HTTP, Skribl's own pages use `PUT /api/skribls/<id>`** (the Library's
Edit, `lib/reedit.js`): `{"payload", "deleteToken"}`, answered `{"id": the
newest, "was", "url"}`. Only the drawing's own key authorises it, never its
signed-in author: a drawing made with an account has no key (`create_post`),
so none of your people's drawings is ever changed there, behind a post of
yours that holds it. Change those through your own route and `replace_post`,
so your post keeps up with it. A drawing your `source_resolver` names is
refused there with 409 first. `GET /api/skribls/<id>?for=edit` with the key in
`X-Skribl-Delete-Token` (sent even empty) answers `"changeHere"` (and
`"changeWhere": "post"` for one your posts hold), so the editor says so before
anybody draws.

## A drawing's own words: its Bloob

A drawing made in the Pad or in Flip can have words on the back of its paper
(a poem, a song, what it means to its maker): its **Bloob**. A post may carry
them, and its maker says who they are for: everybody who sees the drawing, or
**just its maker**.

The editor hands them back in the payload, `payload["bloob"]`:
`{"v": 1, "text", "look", "as", "for", "comes", "place"}`, `"for"` being `"all"` or `"me"`
(`skribl/bloobs.py` says what each part is). **They are taken only where you
say your posts take them:**

```python
made = create_post(drawing, author_id=current_user.id, bloob=True)
made.bloob      # "all" or "me" once they are kept with the post; None: they were not
```

**Ask for them, in one of two places.** In your own composer, `bloob: true`
where you make its editor (`SkriblComposeHost.create({ frame, src, bloob:
true, ... })`): the editor opens with the paper's two sides, its Post sheet
asks who the words are for, and they come back in the payload. A draw-back
never has them, whatever you say, and nor does a comment's, a letter's or a
face's editor, which you open without it. From Skribl's own pages,
`"bloob": True` in what your `post_target` answers (below). Say neither, and
an editor keeps them with the drawing on its maker's own device and tells them
so on the sheet.

**Open it on them**, where a door of yours begins with words and not with a
drawing: `pad.side('bloob')`, then `pad.open()`. The same paper comes up with
its words' side up, ready to write from its first frame, and whoever is writing
turns it over whenever they like. `pad.side('skribl')` is the drawing's side,
for the door beside it, so that two doors of yours open one paper, each on its
own side. It is said for the one opening after it; with nothing said the paper
is as it was left. Only where you say `bloob`. (At an editor's own address it is
`?side=bloob`, and `/skribl-pad/files` takes it too, below. The Skribl site's
Make: `harness/verify_bloobdoor.py`.)

Tell your composer what `made.bloob` says. Until it hears that they were kept
an editor goes on keeping them itself, and where you say nothing (`bloob` is
`False` unless you pass it) they are left out as if they had not been sent: so
a face, a letter or an avatar made of somebody's draft never carries words
they had written to themselves. `replace_post` takes the same argument, and a
change that says nothing of the words leaves the drawing the ones it has.

**They are kept beside the drawing, never in it** (`skribl_post_bloobs`), so
nothing that reads a drawing (`read_payload`, `describe_posts`, the replay)
can hand on words that are one person's. They have an address of their own,
`GET /s/<id>/bloob.json`, which asks who is asking: the words, where this
viewer may see the drawing and may have them; 404 with one answer for a
drawing that is not there, one with no words, and one whose words are just for
its maker. It is never kept by a cache.

`read_bloob(id, viewer_id=...)` is the same answer in your own code: a mapping
of the words, or None. Its maker is handed the `look` and the `for` too, so
your own "post it again" can hand an editor the whole of it. A drawing taken
back as a draft (`draft_from_post`) has them; one deleted, or its author's
account, takes them with it; and whoever answers a report reads the ones
everybody could (`list_reports`, below).

**Show them where the drawing is watched**: `skribl_inline(..., bloob=sk.bloob)`,
`describe_posts`' own word for it: `"all"`, `"me"` for a maker whose words are
just theirs, and None for everybody else, so nobody is told. The box gets the
paper's two tabs, Skribl and Bloob, standing on its edge in 26px of room that is
there from the first paint. Pressed, the words come from their own address and
the paper is turned over (`lib/twosides.js`): there whole on a card that waits for
a tap, and writing themselves where the drawing has been watched, played by the
same player with its own line under them ("Written in 16 sec"), and still words:
chosen, copied as they were typed, and read aloud. What that takes (three small
files and a sheet) is linked and fetched for such a box alone; a page of drawings
without words pays nothing. It wants the drawing's line (`line=True`), and a
drawing you build yourself (`api`) has none. A tall drawing's box is at least as
wide as its two tabs and a round corner each side (195px); where you give the
box a height it must keep, say `min-width: 0`, and its tabs are smaller instead.

#### Its words in front, or nothing but them

A post can hold a drawing, its words, or both, and either can be the side people
meet first. You ask for nothing and say nothing to have it: with `bloob: true` a
paper with words on it and nothing drawn is something to post (the editor's Post
or Add is there for it, and its sheet asks only what there is to ask), and where
there are both, a round button beside the sheet's picture turns the paper over.
It begins as the side that was begun first. Words just for their maker are never
in front of anybody.

`create_post` takes either, and `made.front` is `"bloob"` where the words are in
front of a drawing, `"alone"` where there is nothing drawn behind them, and None for
a drawing in front, as it always was (`skribl/bloobs.py` `front_of`: what is drawn
is looked at, not taken on trust). `describe_posts` says the same of a post that is
there (`front`), with the first 280 letters or so of the words, on one line
(`says`), for somebody who can't see them, and how many lines they stand in
(`lines`: what a gallery can say under one, "3 lines", where it says of a drawing
how long it took). Give the box its `front`:

```jinja
{% set say = heard_words(sk, post.author.first_name ~ "’s Bloob") if sk.front else heard(sk, post.author.first_name ~ "’s drawing") %}
{{ skribl_inline(post.skribl_id, ..., bloob=sk.bloob, signed=name if sk.front != 'alone' else none,
                 front=sk.front, label=say.label, told=say.told, behind=heard(sk, post.author.first_name ~ "’s drawing") if sk.front else none) }}
```

**It rests on a picture of its words, already written**, and nothing of them has to
be fetched for that: every picture such a post has (its card, the small one, the
sharp one) is of them, so your tiles, your quotes and a shared link show them with
nothing to do. (A box of another shape round one is filled with `picture_ground` or
`ground`, whichever there is first: in the evening it stands on a night sky, a CSS
gradient, and not on the day's paper.) Its button says "writes itself"; a tap writes them out, the first one
fetching them; and its maker's name goes to the drawing, the way its maker picked,
gone the other way. Alone, there is nothing to turn to, so give no name: none stands
there. `behind` is what the box is called once its drawing is up. A page that plays
a post by itself calls the player's own `play()`, as for any other, and it is the
words that play. (`harness/verify_bloobfront.py`.)

`skribl.heard_words(item, whose)` is `heard` for them: what they say, then "Play
Theo's Bloob". `heard_as`, `told_in` and `knows` know of `front`, and say the words
and nothing of the drawing behind them.

An editor shows them in its maker's letters once it has the files that write them.
Where those do not come, the words go out all the same, to be read in plain letters,
and their picture has them so.

**Skribl has to know who is asking** (`current_user_id`): words just for their
maker are read at Skribl's own address, and where it is told of nobody they
could never be read again. A host that does not tell it should not say `bloob`.

#### Drawing on somebody's words

Where your people draw on each other's drawings (the Skribl site's Draw back:
theirs faint under the pen, the answer playing both), they can draw on the words
as well. `skribl.bloob_drawing(id, viewer_id=...)` is a post's words **as a drawing**:
a payload of one page, on the words' own paper and in its color, every letter a
line of the pen's, its points what the page itself writes. Hand it on as you hand
on `read_payload`'s, and nothing after that knows it was words: lay it under a pen,
join it to what is drawn, play it, post it.

```python
words = skribl.bloob_drawing(post.skribl_id, viewer_id=me.id)      # None: none here for them
if words:
    words["reads"]      # how long they take to read, in ms: for a host that plays them first
```

It is what a card at rest shows: where they stand in front, and of words longer
than their paper the first of them, going to nothing at its foot. Words with a
letter no lettering has (an emoji, a line of Japanese) are their own picture, as
that page's `photo`, where they are in front of their drawing; on its back there is
none, and it is what of them a pen wrote, which may be nothing: look before you open
an editor on it. **Words just for their maker are None, for their maker too**, since
what is made of this is for others to see.

**As you take the answer, ask again and say what it was drawn on**
(`on=answer["canvasSize"]`, `inline_media=True` for its music as data, as
`read_payload`'s). A paper is as tall as its words, so words changed while somebody
drew on them are on another one; given theirs, they are laid on that.
(`harness/verify_bloobback.py`.)

#### Their maker's name, in place of the tabs

Give the box the name of whoever made it, `skribl_inline(..., bloob=sk.bloob,
signed=name)`, and that name stands on the drawing, in its corner, where the tabs
would have stood over it: nothing takes 26px, and nothing is there on a drawing
without words. Touched, the drawing's own lines become its words, and touched again
they go back (`lib/signedname.js`, `lib/inklift.js`); all else is as above. A
drawing that is playing has not been signed yet: the name is written as it ends, or
as it is paused.

`name` is lines, not letters, since only you know how somebody signs:

```python
{"d": [["M0 12l3 4", 7.7], ...],    # SVG paths, and how wide a pen drew each
 "box": "0 0 236 124",              # their viewBox: a capital is 73.44 tall in it
 "wide": 236, "high": 124,
 "say": "Juno",                     # for whoever hears the page
 "at": [0, 1]}                      # across and down, of the room it has on the
                                    # paper: this is the bottom left. None: the
                                    # bottom right, where a name is looked for
```

**Where it stands** is its maker's to say: on the Post sheet they slide their name
to wherever it should be, and until they do it stands at the bottom right, or, where
something is drawn or written there already, in the quietest corner
(`lib/postname.js`). It is kept with the words (their `place`), and
`describe_posts` tells a card of it (`name_at`), so give it back:
`signed=dict(name, at=sk.name_at)`. The page a link opens does so itself.
(`harness/verify_nameplace.py`.)

The page a drawing's link opens (`/s/<id>`) is Skribl's, and asks you for it:
`init_skribl(app, ..., signature_resolver=fn)`, or `skribl.set_signature_resolver(fn,
app=app)`, `fn(public_id)` answering the same or None. It is asked in the request,
for a drawing whose words this viewer may read, so you can answer by who is looking.
With nothing set, and for None, the page has the two tabs.

**How the words come** is their maker's to pick: out of the drawing's own ink, or
another way (`skribl/bloobs.py` COMES; so far `"evening"`, `lib/evening.js`: the sky
goes dark over the drawing and each word is written from its own star; `"tide"`,
`lib/tide.js`: the water comes in over the drawing, and goes out from the words;
`"still"`, `lib/still.js`: rings go out from the name, and leave the words;
`"wind"`, `lib/wind.js`: the wind takes the drawing, and lays it down as the words; and
`"pen"`, `lib/pen.js`: a pen comes down on the paper and writes them). It is the
words' `comes`, told to whoever may read them, and its file is fetched for a
drawing that has one and a paper that has a name. In the editors it is picked on the
Post sheet, whose picture has the name of whoever is posting in the tabs' place:
your `fn(None)`, asked as the editor's page is made, is that name
(`lib/postname.js`). (`harness/verify_ways.py`, `harness/verify_tide.py`,
`harness/verify_still.py`, `harness/verify_wind.py`, `harness/verify_pen.py`.)

A name that changes while its page is up (somebody signs it there): dispatch
`skribl:name` to its button (`[data-skribl-name]`), `detail` the same `name`, and it
is that one from then on, in its place and in the ink that place asks for.
(`harness/verify_signed.py`.)

`skribl:turned` comes from the box, bubbling, as it lands on its other side,
`detail.side` `"bloob"` or `"skribl"`; `player.up()` is the player of the side
that is up, for a page with a transport of its own (null where the words are
there only to read). What the words' own player says (`skribl:ended`) stays with
them: listen on the way in (`addEventListener(..., true)`) if you want it.
(`harness/verify_bloobread.py`.)

Words IN FRONT, once they have written themselves to their end, say so in a word
of their own: `skribl:written` from the box, bubbling, `detail.box` the box they
are in. Put there what you offer then (the site's Watch again and Draw back), in
their foot: it is free, .18 of their paper's width, and a long Bloob keeps it free
all the way up its paper. Where its maker's name stands there too (a
`[data-skribl-name]` in the box), leave it its corner. Words on a drawing's back end
and say nothing. (`harness/verify_bloobback.py`.)

### Finding what a Bloob says

Your search can look inside them. `skribl.search_bloobs(q, viewer_id=None,
link_only=False)` is a **subquery** you join to your own posts, so your search
stays one query on your own rows, by your own rules (your blocks, your
takedowns), paged by your own cursor: one row per drawing whose words hold
`q`, its public id as `skribl_id`, all its words as `text`, and `just_me`.

```python
said = skribl.search_bloobs("the moss", viewer_id=me.id, link_only=True)
rows = db.session.execute(sa.select(Post, said.c.text, said.c.just_me)
                          .join(said, said.c.skribl_id == Post.skribl_id)
                          .where(Post.hidden.is_(False))
                          .order_by(Post.created_at.desc()).limit(20)).all()
```

**Words that are just for their maker are found by their maker and by nobody
else**: hand it `viewer_id`, the person looking, and theirs are there with
`just_me` true, so your page can say nobody else is shown them; to anybody
else there is no row. Of the others, the public ones. `link_only=True` has the
link-only ones as well, and is for a join to posts of your own, where your rows
say who is shown a post; a drawing only its link opens belongs in no list, so
leave out one you hold no row for.

They are read as somebody remembers them: `q` anywhere, in any case, with its
accents or without, whatever commas, dashes and line ends stand between its
words, and its apostrophes and quotation marks put aside. (Every word of every
Bloob is read for it: a small site's search, with no index.)

**Your own columns, the same way.** `skribl.any_accent(q)` is the pattern that
finds `q` whatever the capitals and the accents, in what is looked for and in
what was written alike: cafe finds CAFÉ, and café finds Cafe.

```python
sa.select(Post).where(Post.words.regexp_match(skribl.any_accent(q)))
```

It spells out every letter's own forms and asks nothing of the database's
language, so it reads the same on SQLite, on PostgreSQL, and in Python's `re`;
a sign in `q` is that sign and never a pattern's. (`skribl/finding.py`.)

What is still in progress has words too: `skribl.search_drafts(q, author_id)`
is `{draft id: its words}` for the ones of that person's saved drafts that say
`q`, read by the same rule and inside the database, so no drawing crosses to
be looked through.

`skribl.bloob_line(text, q)` is the line to show for one: `{"before", "said",
"after"}`, which side by side are the line with what was found apart, to be
marked (they are words somebody typed: escape them), and `"at"`, `[start, end]`,
where that stands in the whole, counted as a browser counts. Hand it on, as
`"12-16"`, to the page that shows the drawing, and
`skribl_inline(..., bloob=sk.bloob, bloob_at="12-16")` opens it **on its
words**: the drawing is there first, and the paper turns over as they come,
whole, with those letters lit where their ink is until they are written out.
Do not start such a page's player yourself; `skribl:turned` from the drawing's
box (`detail.side`) says when somebody has turned back to the drawing.
(`harness/verify_findbloob.py`, `harness/verify_socialbloobs.py`.)

"Just for me" needs somebody signed in: with no `author_id` there is nobody to
show them to again, and `create_post` raises `SkriblRejected`, so whoever has
them goes on having them. Where the revision that adds the table has not run,
a post is made as ever and `made.bloob` is None. (`harness/verify_postbloob.py`.)

## What it shows, for somebody who can't see it

A drawing's maker can say what it shows, in a few words, for somebody who can't
see it; and one nobody has described still says what it knows: its colors, and
how long it took. Both are **heard and never seen** (`skribl/telling.py`), and
no computer guesses at a drawing. It comes with a post that takes a drawing's
own words, by the same `bloob=True`: the Post sheet has a line for it under
Words, and the payload brings it as `payload["told"]`, one string.

`create_post` keeps it (`skribl.MAX_TOLD` characters at most, 500, or
`SkriblRejected` with words for the person), and `made.post.told` is what was kept: have your answer say
`"told": true` where there is some, as it says `"bloob"`, or the editor goes on
keeping its copy. `replace_post` leaves a drawing the words it has unless the
change brings others (`""` takes them off). A drawing fetched to be changed
(`?for=edit`) brings them twice, `told` and `toldWas`, and the editors send both
back: the same, and the change never touched them, so what the drawing has by
then stands (it may have been described from your own page meanwhile).

`describe_posts` hands back `told` and `inks` with each drawing. **Say them
where it plays**, first, before what a press does:

```jinja
{% set say = heard(sk, post.author.first_name ~ "’s drawing") %}
{{ skribl_inline(post.skribl_id, ..., label=say.label, told=say.told) }}
```

where `heard` is `skribl.heard(item, whose)`, put in your templates by you. A
screen reader then hears "A cat sitting up very straight... Play Theo's
drawing, drawn in 32 seconds", or with nothing written "Theo's drawing, in
black, pink and purple, drawn in 32 seconds. Play". A link with a drawing in it
(a tile, a quote) is named by `skribl.heard_as("Our cat, art by Theo", item)`;
`skribl.told_in(item)` and `skribl.said_inks(item["inks"])` are its two halves alone.
**A wrapped drawing tells nothing until it is opened**, and all of these know
it; its player says it then. For a drawing of several hands the time is your
line's to say, and its player adds it. Skribl's own link page, and the picture a shared link shows, say it by
themselves.

**On a drawing that is posted already**, from a page of your own:

```python
from skribl import ToldRefused, describe_drawing

told = describe_drawing(public_id, words, author_id=current_user.id)   # "" takes it off
```

It is not a new version of the drawing: its link, its date and its pictures are
as they were. It raises `ToldRefused` (its `message` is for the person),
`SkriblNotFound` for one that is not theirs, and `SkriblRefused` for one that
was taken down; it flushes and never commits. Where the drawing is on the page,
`box.dispatchEvent(new CustomEvent('skribl:told', { detail: heard }))`, with
`skribl.heard`'s answer, has its player say the new words at once. Show it to
whoever answers your reports: nobody who can see a drawing has read it.
(`harness/verify_told.py`; the site's own is `social/posts.py` `_tell`.)

## Your own reports page: list_reports and close_reports

The Gallery puts Report on every tile, and a drawing's link page has one too;
each report is a row in `skribl_reports`, read by an operator with
`python -m skribl.takedown --reports`. A host with an admin page of its own can
read the same queue there, and answer it (after v330, for the Skribl site's
Reports page):

```python
from skribl import close_reports, list_reports, set_post_visibility

for group in list_reports(limit=100):     # a child's safety first, then the most reported
    group["id"], group["title"], group["user_id"], group["visibility"]
    group["count"], group["reasons"]      # {"spam": 2, "child_safety": 1}
    group["notes"], group["child_safety"], group["first"], group["latest"]
    group["words"]                        # what the back of its paper says, where everybody could read it, or None

close_reports(public_id)                  # looked at: its open reports closed, nothing taken down
set_post_visibility(public_id, "withheld", require_author=False)   # taken down, a copy kept
```

A group is one drawing's open reports. Nothing in the queue names a reporter
(Skribl keeps only a salted hash, one row per reporter per drawing), so a
note is just what somebody wrote. `withheld` is the operator's own state:
hidden from everybody but the drawing's signed-in author, and only an
operator lifts it. Both functions use Skribl's session inside your
transaction: they flush and never commit, as every seam here does. Who may
call them is yours to decide: Skribl has no notion of an admin.

## Report a problem: where it goes

The Pad's and Flip's menu has **Report a problem**. By itself Skribl has nobody
to send one to, so its sheet copies the details (the version, the browser, how
much is on the canvas, its last errors; never a drawing, its title or its sound)
for somebody to paste where they like. Say where yours go and it asks what
happened, and sends it:

```python
skribl.init_skribl(app, ..., problem_url="/problems")      # or skribl.set_problem_url("/problems", app=app)
```

A path on your site, or a function that answers one (or None) for the request it
is asked in. The sheet POSTs `{"words", "details", "place"}` there as JSON,
`place` `"pad"` or `"flip"`, and `details` exactly as the person was shown them.
Answer `{"ok": true}`, with `"named": true` where you know who it is from, or
`{"error": <a word>}`: `"nothing"` and `"limited"` are said in words of their
own, and anything else is "That didn't go", with what they wrote still there.
There is no token in it: ask for your own `Origin`, and take it from somebody
signed out too, a few a day (not getting in is a problem to have).

A GET of the same address is a page of your own for the same thing. Skribl's
other pages (a drawing's link) open it from their menu, `?from=<the page>`.
(`harness/verify_problem.py`; the Skribl site's is `social/problems.py`.)

## A face that draws itself: the face player, and the Pad's face mode

A person's picture can be a skribl they drew of themselves, still wherever a
small picture goes and drawing itself once where their own page opens (after
v330; the owner's "all yes": "everyone's picture is a skribl they draw of
themselves; it draws itself once, in about four seconds (at 4×), when
someone opens their profile, and sits still everywhere else"). The Skribl
site does this through the seams below (docs/SOCIAL-SITE.md),
and so can any host.

**Drawing one: the Pad's face mode.** Open the Pad in compose mode with
`face=1`, `GET /skribl-pad?compose=1&face=1`, through `lib/composehost.js` as
for a post ("Drawing one from your own composer", above). Five things differ
from a post's compose mode, all in the Pad's own markup:

- it starts on the square canvas, as a face is shown in a circle (a person
  can still pick another shape; the circle then shows its middle square);
- its words are a face's: the empty canvas says "Draw your face", the header's
  button and the sheet's say "Use this face" ("Use" where the header is
  narrow; "Keep it as your face" its title, and a press with nothing drawn
  says "Draw your face first"), the sheet is titled "Your face", its line says
  it draws itself once, the way you drew it, when someone opens your profile,
  and its × goes "back to your profile";
- the sheet asks nothing a face does not use: no title, no "Viewers start
  at" (the face player has its own speed), no gallery tick;
- there is no switch to Flip in its ⋯ menu: a face is a drawing that draws
  itself, the Pad's;
- a photo there is a guide to trace, never part of the face (below).

It still posts nothing: "Use this face" hands your page the payload, as "Add
to post" does, and your server keeps it. Flip has no face mode, and nothing
of Flip's changed.

**Keeping one.** Call `create_post(drawing, author_id=...)` with
`"visibility": "unlisted"` (a face is a picture, not a gallery post: reachable
by its own link, listed nowhere; set it, and the title, on the server rather
than trusting the body) in the same transaction as your row that names it, and
store `made.public_id` with the drawing's size, `made.post.canvas_w` and
`made.post.canvas_h`. A new face replaces the old one: `delete_post(old_id,
author_id=...)` in that same transaction; and when you delete an account,
delete its face the same way. Rate-limit the view yourself ("When your
composer is a form", above).

**Showing one.**

```jinja
{% from 'skribl/_skribl_face.html' import skribl_face_assets, skribl_face %}

{{ skribl_face_assets() }}     {# once per page, in <head> #}
...
{{ skribl_face(person.face_id, canvas_w=person.face_w, canvas_h=person.face_h) }}
{{ skribl_face(person.face_id, play='once', canvas_w=person.face_w,
               canvas_h=person.face_h, alt="Mira's face, drawn by Mira") }}
```

- **Still** (the default): the skribl's own poster, framed so the drawing's
  middle square fills the circle, from its size (lib/sharecard.js
  drawingRect()'s sums; a square without one). One cached image: no script,
  no fetch, no play counted. A span, so it can sit in a link or a button.
- **Once** (`play='once'`): it draws itself once, with the artist's own
  timing, pressure and colours, at `speed` (4×), or faster where that would
  take longer than `most` seconds (5), so a face drawn for an hour is still a
  hello. It starts from the empty circle, its drawing fades in on the first
  frame, and it rests finished. Under Reduce Motion it is the finished face
  from the first paint, and nothing is fetched. It borrows the in-post
  player's engine, so the page loads `skribl_inline_assets()` too (in either
  order), and it fetches the drawing itself (`GET /api/skribls/<id>`, a counted
  play). A drawing that cannot be had leaves the still picture in its place.
- `secs=3` draws it in exactly that many seconds, however long it took to draw,
  in place of `speed` and `most`: for a person who picks how long theirs takes.
  On the page where they pick, `SkriblFace.again(face, secs)` draws one already
  drawn there once more, in that time, with the drawing it has (nothing is
  fetched, no play counted); false where there is nothing to draw (a still face,
  Reduce Motion).
- `small=True` shows the poster's small one (`/s/<id>/poster?w=s`, below),
  for a face drawn at 80px or less: its middle square is 243px, three pixels
  a point for a circle of 81. Leave it out for a bigger face, or one your CSS
  may draw bigger.
- `size` is the circle's width in pixels; leave it out and your CSS sizes it
  with `--skribl-face-size` (40px unsaid). `--skribl-face-ground` is the circle
  before a drawing is in it (the Pad's paper unsaid). `alt` names the face for
  a screen reader; without it the face is decoration, for one beside a name
  that already says whose it is. `bp` as for the player.
- Faces put in the page later: `SkriblFace.mount(container)`, as
  `SkriblInline.mount()` is for posts.

It is a small piece of its own, not the in-post player with its controls
hidden: a face has no transport, no line, no play button, no sound and no
nib, so `face.css` and `lib/face.js` are its own, and the in-post player's
byte budget (`skribl_inline_assets()`, `verify_inline.py`) is untouched. The
player's macro gives it the engine's parts and none of its chrome
(`skribl_inline_draft(chrome=false)`: no veil, no time chip).

`harness/verify_socialprofile.py` holds all of it through the site: a face
drawn through the real Pad in its face mode and kept unlisted, drawing itself
once at about 4x (read from the paint) and finished at once under Reduce
Motion, still in the bar and on a Gallery card with no fetch, framed by
lib/sharecard.js's own sums, replaced, and deleted with an account.

### A face that blinks

What somebody draws once more, right over their face (their eyes, closed), for a moment now and then and under a finger, once the face has drawn itself:

```jinja
{{ skribl_face(person.face_id, play='once', canvas_w=person.face_w, canvas_h=person.face_h, blink=person.blink) }}
```

- **`blink`** is its text (JSON), kept by your site beside the face's id, never in the drawing: `{"lines": [["#1f1b2e", x, y, w, dx, dy, dw, ...], ...], "gone": [21, 22]}`.
  Each line is its ink and its points, tenths of the drawing's own pixels, each as far as it is from the one before, the pen's width with it; `gone` are the
  drawing's own lines, counted from nothing, that are not there meanwhile, or `[21, "#fbe1c0"]`, there and of that colour. Check it on your server: it is somebody's to send.
- **It costs a page without one nothing.** `lib/face.js` asks for `lib/faceblink.js` (named on its own tag by `skribl_face_assets()`) the first time a face has a blink. Not
  come, the face rests.
- **A finger** kept on the face shuts its eyes. Where something of yours lies over the face and would take the touch (a button), put `data-skribl-face-hold` on what holds both.
- **Never** under Reduce Motion, nor where your viewer's drawings start with a tap; and a still face takes no notice of it.
- **To make one**, on the page where a face is made (`skribl_face_maker_assets()` brings the file): `SkriblFaceFrame.under(payload, lines)`, `lines` as
  `[{ p: [{ x, y, w }] }]`, says which of the drawing's own lines a new one takes the place of; `SkriblFaceBlink.painted(box, payload, gone, lines, k, then)` hands back
  the drawing with those gone and these over it, painted by its own player's engine; `SkriblFaceBlink.said(lines, gone)` is what to keep, and `.read(text)` gives the
  lines back. The Skribl site's own is `social/static/blink.js`.

### A photo to trace

For someone who says "I can't draw myself" (after v330, the owner's "all
yes, build A"): a photo of them under the canvas as a faint guide, traced in
their own lines, which are all that is kept. The photo helps the hand and
goes no further, so a face is never a photo and still draws itself.

    var pad = SkriblComposeHost.create({ frame, src, onDone, ... });  // face=1
    photoInput.addEventListener('change', function () {
      pad.guide(photoInput.files[0]);   // opens the Pad with it to trace
    });

- **The picker is yours.** An `<input type="file">` on your page, opened by
  the person's own press (a frame cannot open a picker for your page).
  `accept="image/jpeg,image/png,image/gif,image/webp"`, the kinds the Pad's
  photo drawer takes; check the file is one of them and say so kindly if not.
- **`pad.guide(file)`** opens the editor if it is not open and hands it the
  file (`skribl:compose:guide`) once the editor is ready. The Pad puts it in
  its own photo drawer, exactly as a photo picked there, under the canvas.
- **In face mode any photo is a guide**, however it arrived (`editor_face.js`):
  it starts at 40% so the lines read over it from the first stroke, the
  drawer's Opacity, Blur and Fit stay the person's to set exactly, its row
  says "A guide to trace" and a line under it "Only your lines are kept. The
  photo is never posted.", and the empty canvas says "Trace your face" on a
  backing that reads over any photo.
- **"Use this face" hands back the lines alone**: the payload carries no photo
  in any frame, and its card (the face's still picture) is painted without it
  (`editor_post.js`), so the photo never leaves the browser. Drop a photo on
  your server all the same (`drawing["photo"] = None` and each frame's), as
  the Skribl site does: a body can say anything.

`harness/verify_socialprofile.py` section 12 holds it through the site: the
door and its picker, the guide at 40% with its words, the words read off the
paint over a photo's darkest middle in light and dark, the lines alone in what
the page sends and on its card, and a photo sent anyway dropped.

### A face from a drawing you already have

A person can make their face from a drawing they already have, placed in the
circle, instead of drawing a new one (after v330; the owner's "all yes" on
mock A: "Use one you made: pick a skribl, then place it in the circle"). The
drawing can be one of their skribls, fetched as any player fetches it
(`GET /api/skribls/<id>`, the envelope's `skribl`), or a `.skribl` file they
saved, read in the page. Skribl turns it and the square they placed into a
face of its own: a NEW square drawing, the placed square filling it, every
point moved and its size scaled, its timing untouched, with its own card. It
is posted the way a face drawn in the Pad's face mode is, so the face player
needs nothing new, and the drawing it came from is never touched.

    {% from 'skribl/_skribl_face.html' import skribl_face_maker_assets, skribl_face_maker %}

    {{ skribl_inline_assets() }}       in <head>, as for any player
    {{ skribl_face_maker_assets() }}   in <head>, on the page that makes a face
    {{ skribl_face_maker() }}          once, anywhere in <body>

`lib/faceframe.js` is `window.SkriblFaceFrame`:

- `start(w, h)`: the square a face starts on, the drawing's middle square,
  which is what a face shows today. `{x, y, side}` in the drawing's pixels.
- `fit(payload)`: the square whose circle holds ALL of the drawing's ink,
  each point's own size included, with a little room (its middle square when
  nothing is drawn), kept in range. The site starts a face just drawn in the
  Pad's face mode here, so a traced head and shoulders is never cut off by
  the circle before the person has seen it.
- `range(w, h)`: the sides a person may choose, from a quarter of the short
  side (four times in) to the drawing's diagonal (the whole drawing inside
  the circle, its background colour around it).
- `clamp(sq, w, h)`: that square with its side in range and its middle on
  the drawing.
- `check(payload)`: `null`, or why it cannot be a face yet: `'flip'`,
  `'photo'` (a picture under the drawing: not moved yet), `'empty'`,
  `'unreadable'`. Say it kindly; a host's words are its own. It answers at
  once, so a picture the drawing began on counts until `inspect()` has
  looked at it.
- `inspect(payload)`: a Promise of `check()`'s answer once any picture the
  drawing began on (its `baseSnapshot`) has been looked at. **Ask this one
  before placing a drawing.** Every drawing made in the Pad before Jan 1 carries
  the canvas its first take began on, and on a fresh Pad that is see-through: no
  picture, and nothing a face would lose. (Since then it is there only with
  something on it.) A base with any pixel painted, or
  one that cannot be read, is a picture (`'photo'`). `place()` takes a base
  only once `inspect()` has seen it blank, and leaves it out.
- `place(payload, sq, side)`: the new drawing, `side` CSS px square (707, as
  the Pad's face mode draws). Its music stays behind (a face makes no sound).
- `card(payload, box)`: a Promise of its share card, a data URL, painted by
  the in-post player's own engine in the box `skribl_face_maker()` puts off
  the screen and composed by `lib/postedcard.js`, as an editor composes one.
  Set it as the payload's `thumbnail` and post the payload as the face.
- `cards(payload, box)`: the same, with its small one: a Promise of
  `{ full, small }`. Set `full` as the payload's `thumbnail` and `small` (when
  it is there) as its `thumbnailSmall`, as the editors do.

Where the square is chosen is the host's: the site shows the drawing under a
circle, painted by the same engine in a `skribl_inline_draft(controls=false,
progress=false, shaped=false, chrome=false)` box, dragged with a finger, the
pointer or the arrow keys and sized with a slider or a pinch
(`social/static/profile.js`). `harness/verify_socialprofile.py` section 11
holds it: the square read back off the stage, the face's points against the
drawing's, moved and sized, and the drawing it came from byte for byte as it
was.

## Three things that will bite you if you skip them

**`attach_to_metadata` is not optional in practice.** Skribl's models sit on a
declarative base Skribl owns (`skribl.models.SkriblBase`), deliberately: sharing
your `db.Model` base would couple your migrations to Skribl's. The cost is that
your `db.create_all()` cannot see them until you attach. Skip it and you get an
empty database with no complaint. An Alembic host can instead migrate
`SkriblBase.metadata` separately and never call this.

**Pass a `url_prefix` unless you mean not to.** Without one, Skribl's pages land
at your root: `/skribl-pad`, `/flip`, `/s/<id>`.

**Skribl will not take your homepage.** `GET /` is registered only if you ask
for it with `index_route=True`. This used to be unconditional, and because Flask
resolves duplicate rules by registration order and the blueprint registers
first, mounting Skribl *silently replaced the host's front page*. The default is
now False. The demo asks for it only where Skribl stands alone
(`SKRIBL_SOCIAL=0`): its top is otherwise Blooby's Home, a host with a homepage
like any other, and the Pad there is `/skribl-pad`.

## Transaction ownership  <!-- signed off (v201): host-owned transactions, independent limiter accounting, promotion-forfeiture rule as written -->

**The contract: the HOST owns the request transaction.** You hand Skribl your
session; Skribl treats it as yours.

* **Skribl's routes flush; they never commit or roll back your session.** A
  successful `POST /api/skribls` returns with its rows *pending on your
  transaction*. They become durable when **you** commit — and that commit
  MUST happen **before the response is finalized**: `after_request`, or
  unit-of-work middleware that runs before response handoff. **Never in
  `teardown_request`** (v201 review, F1): teardown runs after the response has
  left, so a commit failure there can neither change the status the client
  already received nor be observed by Skribl's own teardown — which will
  already have discarded the quota reservation it would need to release. A
  teardown-time commit therefore yields the worst of both: a 201 the client
  believes, no durable post, and a spent rate-limit slot. This topology is
  OUT OF CONTRACT, and `verify_txcontract.py` demonstrates why. The standalone `app.py` shows the pattern: commit in `after_request`
  for sub-500 responses, rollback in `teardown_request` as the safety net. If
  your host commits nothing, Skribl's posts persist nothing — that is the
  contract working, not a bug.
* **Internal recovery uses savepoints.** Retrying a colliding `public_id`, or
  surviving a failed best-effort read on a render-always route, rolls back to a
  savepoint — never your transaction. Your pending work is untouched by
  anything Skribl does, including Skribl failing.
* **The db-backed rate limiter runs on its own sessions** (same engine, its own
  `sessionmaker`, app-local). Its accounting commits independently, because a
  failed request must still count against quota even when the host rolls the
  request back — that independence is flood protection, not an implementation
  detail. One consequence to know about: if your commit fails *after* the
  handler returned, Skribl's request teardown releases the reserved post slot
  so the client can retry.
* **Maintenance entrypoints are the exception, on purpose.** `backfill_media`
  and `sweep_orphans` take an explicit `session` argument and commit per batch
  — the payload-as-progress-marker resume design requires it. Hand them a
  **dedicated** session (e.g. from `sessionmaker(bind=engine)`), never a live
  request's.

Pinned by `verify_txcontract.py` (host-pending-row scenario, static commit
grep, standalone durability) and `verify_review.py` (limiter semantics).

## The seams

### Shared-cache opt-in (`public_media_cache`)

Everything served through an authorisation check — `/media/<key>`, the share
card — defaults to `Cache-Control: private, no-store`, with one exception.
A drawing's preview (`/s/<id>/poster`, `/s/<id>/card.png`) that anybody
signed out could see (`visible_to(None)`) is `private, max-age=60,
stale-while-revalidate=604800` with an ETag (`PICTURE_KEPT` in
`skribl/routes.py`): the browser shows what it kept for a minute without
asking, and after that shows it at once and asks again in the background,
for a week from its last answer (a browser that does not know
stale-while-revalidate asks first after the minute). The 304 is only
answered after `visible_to` has run again for that viewer, so after a block,
a post gone private, a takedown or a delete the same ETag gets the fallback,
never a 304, and the kept copy is replaced. The bytes a browser keeps are
bytes the whole world may have; a preview only some may see (the author's
own private drawing, a host's own state) stays `private, no-store`. What it
means for you: a browser that already showed a preview can show it again
where a page still shows it, for up to a minute after its drawing has gone
and then once more, until the quiet ask replaces it; a page your server
makes after the change does not show it, so in practice that is Back
restoring a page kept whole, which could always show it. It never shows one
that browser was not shown.

**The picture alone, kept beside the drawing.** A preview is read from
`skribl_post_pictures` (`skribl/pictures.py`): one row per drawing holding
its `thumbnail` and `thumbnailSmall` exactly as the stored payload holds them
(a data URL, or your externalising store's URL), written by `create_post` in
the post's own savepoint and deleted by `delete_post` before the post. The
payload keeps both, so nothing else that reads it changes. A drawing posted
before the table existed has no row: the first time somebody who may see it
asks for its preview, its two pictures are read out of the payload by their
JSON paths, in one statement, and kept, so there is no backfill to run. That
copy is a write on a GET, like a play's count: in a savepoint of its own,
best effort, never at the reader's cost, and durable only if your host
commits after GET requests (one that does not just copies again next time).
Where the table is not there at all (you took this code and have not run
the revision), nothing touches it and the preview is read from the payload
by its JSON path, as before.

**Its wrapping paper, kept beside it too.** A drawing the artist wrapped in
paper (Wrap, step 2) keeps the paper's picture in `skribl_post_papers`
(`skribl/papers.py`): one row per wrapped drawing, written by `create_post`
from the post's `wrapPaper` (taken out of the payload before anything
measures it, and checked as any image), changed by Wrap it again, deleted by
`delete_post`. The drawing's `wrap.paper` says how see-through it is. Its
cards already show the paper (the editors make them with it on), so a host
needs nothing for its tiles; `/s/<id>/paper` serves the paper alone to the
link page. Where the table is not there, a paper is not kept and the link
page shows the drawing at rest, as before.

A paper can draw itself before Play (Wrap, step 3: `wrap.paper.before` is
`"draws"`). Its row then keeps the colour it was drawn on (`ground`), which
the link page shows at once in place of the post's picture, so the paper is
never seen finished first, and, for one of the artist's own papers, its
recording (`drawing_json`, sent with the post as `wrapPaperDrawing`, or with
Wrap it again as `paperDrawing`, and checked as any drawing is), which
`/s/<id>/paper.json` serves to the link page. A ready-made paper's
recording is Skribl's own (`static/papers/<name>.json`). Where the revision
that adds the two columns has not run, a paper is kept and is still.

A paper can play the gift's tune as it comes off (Wrap, step 4:
`wrap.paper.tune` is `true`). The song rides the post as `wrapPaperTune`
(Wrap it again's `paperTune`), is checked as any song is (at most four
megabytes, and a WAV at most twenty seconds), loses its tags as a drawing's
music does, and is kept in the paper's row (`tune`), never in the drawing;
`/s/<id>/paper/tune` serves it alone, kept as the paper's picture is. The
server writes `tune` only when it keeps one, and `describe_posts` says
`"tune": true` for a box whose paper plays one. Where the revision that adds
the column has not run, a paper plays no tune.

**The artist's own papers.** A paper an artist draws (Draw on it, on the
Post sheet) and keeps with "Save to your papers" is theirs, on every
device: `skribl_papers` (`skribl/yourpapers.py`, `/api/papers`), its owner
only, as a draft is; signed out the editors keep it in the browser and join
it to the account at sign-in. A host needs nothing for it but the
`current_user_id` it already gives; `SKRIBL_MAX_PAPERS` (30) and
`SKRIBL_MAX_PAPER_BYTES` (60 MB) bound one person's. Where the table is not
there, the list is empty and a save is refused kindly.

**The small one.** The editors post the card at half its size beside it
(`thumbnailSmall`, 600x315, `lib/postedcard.js` `buildPair`): an image,
capped and externalised as the card is, and in no envelope.
`/s/<id>/poster?w=s` serves it, and the card for a drawing posted before
there was one, by the same rules as the poster. It is for what shows the
card at a few dozen pixels (a face, a drawn comment's still, an Activity
row); a tile, a feed card or a player shows the card, which has the pixels
for them. (`harness/verify_previewcache.py`.) Passing
`public_media_cache=True` (standalone: `SKRIBL_PUBLIC_MEDIA_CACHE=1`) lets
all-public objects be served `public, max-age=300` for CDN caching. Two things
the opt-in means, and you must accept BOTH:

1. **Revocation window, bounded at five minutes.** Visibility is revocable and
   shared caches don't re-check, so formerly-public bytes keep serving until
   they expire — and *deleted* bytes do too. The window used to be a year
   (`max-age=31536000, immutable`), on the reasoning that content-addressed
   bytes never change; that is true of the bytes and beside the point, because
   what a cache is being asked is who may read them. An audit of v278 called it
   incompatible with deletion, moderation and takedowns, and it was.

   `immutable` is gone entirely — it told caches not to revalidate even on a
   user reload, closing the last recovery path. The number now lives in one
   place, `skribl.routes.PUBLIC_MEDIA_MAX_AGE`.

   **If "deleted" must mean "gone this instant" for you, leave this off** —
   which is the default. Closing the window completely needs a CDN purge hook
   on your side, invoked when a post goes private or is deleted; Skribl does
   not have one, and raising the number instead of building one just makes the
   window longer.
2. **Incompatible with viewer-dependent DENIAL.** Public-cacheability is
   decided by `visible_to(None)` — "may an anonymous viewer see this?". A
   policy that allows anonymous viewing while denying a *specific* viewer
   (per-viewer blocks, moderation targeting one account) cannot be honoured by
   a shared cache: the blocked viewer's CDN node serves the same cached bytes
   as everyone's. If your policy makes viewer-specific denials, do not enable
   this opt-in.

### SQLite transaction mode (engine-wide, on purpose)

On SQLite engines, Skribl installs two per-engine listeners alongside the
foreign-key pragma: `isolation_level = None` on connect and an explicit
`BEGIN` on transaction begin. **This changes transaction behaviour for the
whole engine — every host table, every component sharing it — not just
Skribl's tables.** It is the canonical SQLAlchemy recipe, and it is not
optional decoration: without it, pysqlite's deferred BEGIN runs Skribl's
savepoints in autocommit and `RELEASE` silently commits — the transaction
ownership contract on this page would be fiction. If your host already
installs its own BEGIN-emitting recipe, the two coexist (a double-BEGIN in
the recognised shape is tolerated). An engine explicitly configured with
`isolation_level="AUTOCOMMIT"` is refused at startup with an error, because
the contract cannot hold there and silently overriding your choice would be
worse. `SKRIBL_SQLITE_FOREIGN_KEYS=0` disables the FK pragma only; the
transaction recipe is not separately disableable, because every documented
guarantee on this page depends on it.

### Failed posts and the rate limiter (`SKRIBL_RATE_BACKEND=db`)

**Contract: after the host POST fails, no worker counts that failed
reservation against an immediate retry.** Uniform across backends; the
mechanism differs because the failure mode does.

- **PostgreSQL** — the release is an ordinary delete in the limiter's own
  session; it does not collide with the host's transaction, so every worker
  sees it at once. This is **pinned live** in `verify_postgres.py`: two
  gunicorn workers on one database, a commit failure injected on worker A,
  an immediate retry on worker B accepted, two real successes filling a
  cap-2 bucket and a third limited. It is the recommended backend for any
  multi-worker or scale deployment, and the guarantee there is a tested
  contract, not an inference.
- **SQLite** — the release delete can be undeliverable at the instant it is
  attempted, because Flask runs blueprint teardowns before app teardowns and
  the host still holds SQLite's single writer. Skribl then records the
  release in two places: process memory (the immediate fast path) and a
  **sidecar journal** next to the database file (`<db>.rate-release.journal`,
  one appended line, no database lock needed). Any worker's next request
  reads the journal when counting and applies it when it next holds a
  writer, so the guarantee survives **another worker on the same file and a
  process restart** — both pinned in `verify_txcontract.py`, with a
  counterexample showing that deleting the journal reinstates the count.
  Deliberately *not* a second write to the same SQLite database: that would
  fail for the same reason the first did. SQLite remains appropriate for
  small, single-file deployments; it is not the recommended shape for scale,
  but it is correct.

### Songs in your own database, each once

A drawing's music is most of what it weighs, and by default it is inside it, so a
song under five drawings is there five times. `DatabaseStore` keeps the sound in a
table of Skribl's own (`skribl_songs`), a row a song, named by what is in it: for a
host with no folder that stays (a container) and no bucket.

```python
from flask import url_for
from skribl.storage import DatabaseStore
init_skribl(app, ..., media_store=DatabaseStore(lambda key: url_for("skribl.media", key=key)))
```

In the database a drawing then names its song. **Whoever is handed the drawing is
handed it as ever, with the sound in it** (Skribl's own addresses, `read_payload`,
`bloob_drawing`), so no player, no editor and nothing of yours has to know. (By
itself it is at `/media/<key>`, for whoever may see a drawing it is in. Putting it back
in costs a little memory for the moment it takes: eight plays in one instant of songs of
eleven megabytes have a server at 690 to 720 MB where it was 645; of three, as it was.) It differs
from a folder and a bucket in one more thing, and you gain by it: **the song is written in your transaction,
with its post.** Both are there or neither is, nothing has to be reserved, and a song
goes with the last drawing it is in: as soon as your transaction is in, in a moment of its
own (your session's `after_commit`), and never where you roll back. Nobody is waited for: a
song somebody else is posting just then is passed by, and if their post comes to
nothing it goes with the next one let go, an hour on (or with `skribl.sweep --delete`,
if you run it). Photos stay in their drawings;
`takes=("audio/", "image/")` would keep both.

**Skribl takes its rows in one order: a drawing first, its newest version before the
earlier ones, and then its songs, by their names.** If you hold a lock on a
`skribl_posts` row of your own accord, take it before you call anything of Skribl's.

**Going over to it, in two steps**, so that you can go back. Run it first with
`takes=()`: it puts nothing in the table, and reads, carries along and lets go of
what is there. Then with sound. Should you have to go back from the second to the
first (the standalone app's `SKRIBL_SONGS_ONCE=0`), every song posted meanwhile
still plays. **Never go back past it, to a Skribl that has no such table, once there
is a song in it**: a drawing whose song is there is silent in it, and a change saved
there loses the song.

**Drawings from before** keep their song in them, and play as they did, until you have
them moved: on a page for whoever runs your site, say. They look and sound the same after.
(One posted before v321 may still have in it what its files said of themselves, a photo's
place, a recording's name: that is taken out as its song is moved, as it is of anything
posted since.)

```python
skribl.songs_inside()                          # 41: drawings that still have theirs inside
skribl.put_songs_away(after=0, seconds=2.0, commit=db.session.commit)
                                               # {"moved": 12, "after": 88, "left": 29, "more": True, "rests": False}
                                               # ...and again from "after", until there is no "more"
skribl.give_room_back(before=None, seconds=2.0, commit=db.session.commit)
                                               # {"written": 9, "before": 412, "left": 296, "more": True, "waits": False, "rests": False}
                                               # ...and again from "before", until there is no "more"
```

What is posted while the room is given back can stand at the end and hold the rest. So when
there is no `"more"`, ask `room_taken()` what is still `"to_give"` (below), and where that is a good
deal, begin once more from `None`: three times at the most, as Blooby's page does.

**Both of them rest as they go, so as not to fill a small disk.** Whatever is moved in
PostgreSQL goes into its log first (the WAL), on the same disk, and so does every page
it is taken from: some two and a half times what moves. All at once, on a site of 360 MB with
every song its own and a disk of one gigabyte, that was "No space left on device", and the database
stopped. So where PostgreSQL has written 160 MB since it last put everything away (its
checkpoint) they stop, and say `"rests"`: ask again from the same place in ten seconds or so, and
again, until it goes on. With PostgreSQL as it comes that is five to ten minutes each time, and such a
site is done in twenty to thirty, nearly all of it resting; there is nothing to hold open meanwhile. Have free what the songs take, each once, and some three hundred megabytes more. `log=` is
that number in bytes: `log=float("inf")`, where you know that your disk has a gigabyte to spare,
and it never rests. (It asks `pg_control_checkpoint()`, which anybody may unless your database says
otherwise, and then it never rests either. If a replica or your backups are fed from that log, it is
what they will be sent.) On SQLite there is no such log.

Each is moved by itself and kept before the next (`commit`; without it one is moved
and that is all), so nobody saving a drawing meanwhile waits for them all. One that
can't be moved stays as it is, plays as it did and is in `left`: it is in somebody's
hands this moment (a twentieth of a second is waited, and no more), or its sound is one
from before sounds were checked and can't be read.

A database keeps the room it was given, so it is as large after as before, and larger
by the songs' own table: what the copies took is empty, and only drawings fill it
(`room_taken()` says how much it is, as `"empty"`, and how much of that can go back,
`"to_give"`: none where the largest drawing takes more than all of it, wherever that one
stands, and nothing of what is empty among the rows of tiny drawings, under two thousand
bytes, which others like them fill). `give_room_back()` gives it back to the disk, **a little at a time**: each drawing is written
again as it is, by the database itself and the newest first, into the first empty
room there is, and a plain `VACUUM` (`INDEX_CLEANUP ON`) cuts off the end that comes free.
Nobody waits but whoever plays, changes or takes back that one drawing in the moment it
is written (on a tenth of a processor, about a second for one of three megabytes and four for one of
ten; with its song gone from it hardly one is so large),
and everybody for the moment in which the end is cut off: a tenth of a second, on such a server.
It asks the same way the moving does, and a drawing is the same to the letter after it: it is
carried packed, as it is kept, by way of a temporary table, so the longest wants of the
database's memory what it takes on its disk, and eight megabytes. (`TEMPORARY` on the database is
everybody's unless you have taken it away.)

**Both do each drawing on a connection of its own, which is closed with it**, and go one at a time in
a process, whoever asked: what PostgreSQL has taken for one drawing it keeps for as long as that
connection is open, and a small server (256 MB) was stopped by what a pool of five had kept, with
people on the site. So let the database have one connection more than your pool. To move the song of a
very long drawing asks of it what a play of it and a save do: some 80 MB for 200,000 points.

Where
`"waits"` is true it has stopped: somebody has had a transaction open since before (a
backup), and until that is over nothing let go of is room; or a `VACUUM` of your own, or
an index being made, has the table. It finds the first out after a megabyte, or one drawing
where that is larger, and adds no more than that (sixteen, where one is opened as it
goes). Ask again another time. **It is for whoever owns the table**: where Skribl runs as a role
that may read and write its tables and does not own them, PostgreSQL will not sweep for it, and it
says `"waits"` at every asking and writes nothing; call it as the role that does. The `VACUUM` wants a connection to itself, so end your own
transaction first (with a pool of one, it is the one you have let go of). PostgreSQL
alone: what is empty in an SQLite file is anybody's. Never `VACUUM FULL` on
`skribl_posts` with people on your site: nobody can read a drawing while it runs, and
with too little room on the disk for a second copy and its log it can stop the whole
database. (`harness/verify_songsonce.py`.)

### LocalDiskStore temp files

Writes go to a unique `*.part` and rename into place; ordinary write failures
best-effort unlink their temp. A hard crash between write and unlink can still
strand one, and the orphan sweep ignores `*.part` by design — schedule an
occasional `find <media root> -name '*.part' -mtime +1 -delete` alongside your
sweep job.


All are arguments to `create_blueprint()` / `init_skribl()` unless noted.

| seam | default | what it is for |
|---|---|---|
| `session` | **required** | `lambda: db.session`. Pass `session=False` only for a test blueprint that never queries. |
| `url_prefix` | `None` | Mount point. |
| `static_url_path` | `/static/skribl` | Where Skribl's own JS/CSS is served. |
| `current_user_id` | anonymous (`None`) | Callable returning your user id, or None. **Any type** — integers, UUIDs, ULIDs, OAuth subjects and emails all work; Skribl stores the `str()` of it, up to 255 characters, and only ever compares it for equality. Decides post authorship and who a visibility policy is asked about. |
| `csrf` | `None` | Your CSRF triple, if you use one. |
| `media_store` | inline | An object storing media out of the payload: your database (`DatabaseStore`, above), a folder, a bucket. See `skribl/storage.py`. |
| `index_route` | `False` | Register `GET /`. Standalone sites only. |
| `player_target` | `_blank` | Where the three "watch it" paths send the viewer. See below. |
| `home_url` | `None` | Your site, for "Back to …" once a drawing has posted. See below. |
| `home_label` | the address's host | What that button calls your site ("skribls.net"). |
| `public_media_cache` | `False` | Let a CDN cache public media. See "Shared-cache opt-in" above, and read it before turning it on. |
| `brand_resolver` | `None` (Skribl's own) | `init_skribl()` only, or `skribl.set_brand_resolver(fn, app=app)`. Your mark, its name and a first-open hello of your own on the Pad and Flip, decided per request. See below. |
| `signature_resolver` | `None` (the two tabs) | `init_skribl()` only, or `skribl.set_signature_resolver(fn, app=app)`. Whose name stands on a drawing that has words, on the page its link opens. See "Their maker's name, in place of the tabs", above. |
| `card_url` | `None` (Skribl's own) | `init_skribl()` only, or `skribl.set_card_url(fn, app=app)`. Where a card of the Gallery section opens on your pages, an address with `__ID__`, decided per request. See below. |

### Where the player opens (`player_target`)

Three paths lead a poster to `/s/<id>`: Pad's watch button, Flip's, and the
link in the list of things this browser has posted. `player_target` decides
where all three open, and it defaults to `_blank`.

**The default is `_blank` for the same reason `index_route` defaults to
`False`.** Pad's watch button used to do `location.href = url`, which inside a
host application navigates THE HOST'S top-level document away from whatever
page Skribl was embedded in — a drawing widget unilaterally deciding the
surrounding app should stop being on screen.

Pass `player_target="_self"` if your app routes the player itself — an SPA that
renders `/s/<id>` inside its own shell, say. **Those are the only two values.**
A named target is rejected, because it would let one embed steal another's tab.

Nothing is required of a host that does not care: the default is the safe one.

### The way back to your site (`home_url`)

Once a drawing has posted, the Post sheet offers what to do next: Watch, Copy
link, Share, Make another, and, when you name it, **Back to** your site. Pass
`home_url` (an `https://` address, or a path on your site such as `/home`) and
`home_label` (what to call it; an address's host name if you leave it out, a
path needs one):

```python
init_skribl(app, session=lambda: db.session, ...,
            home_url="/home", home_label="skribls.net")
```

The link page (`/s/<id>`) carries the same way back: a small "‹ skribls.net"
at its top left, which opens your home in the whole tab (`target="_top"`),
so a page you frame goes home whole rather than inside the frame.

Unset, there is no such button, which is right for standalone Skribl. The
address is yours, given once here and never read from a request, so no link
can send a person anywhere you did not name; anything but an http(s) address
or a path, or one with a space or a backslash in it, is refused at startup.
The editors read it as `window.SKRIBL_HOME` (`{"url", "label"}`, or `null`).

### Your brand on Skribl's editors (`brand_resolver`)

The Pad and Flip wear Skribl's mark at the top, and the first time they open
they say hi: the mark writes itself with the real pen. Where you serve them at
an address of your own, they can wear your mark instead and say your hello.
You decide per request, with whatever the request carries:

```python
from flask import request, url_for

def our_brand():
    if request.host != "draw.example.com":
        return None                                  # Skribl's own, byte for byte
    return {"mark_template": "site/_mark.html",      # or "mark": your <svg> as markup
            "label": "Example",                      # "Example Pad", "Example Flip"
            "hello": url_for("static", filename="brand/hello.json"),
            "hello_key": "example.hello.v1"}

skribl.init_skribl(app, ..., brand_resolver=our_brand)
# or, after init_skribl: skribl.set_brand_resolver(our_brand, app=app)
```

It is called in the request, once for each editor page (the Pad, Flip, and
the Pad at `/` if you asked for that route) and once for How it works' pages,
which each asks for once it is up, on Skribl's Library and
Gallery, which your own places send on, and on a drawing's link page (below). Answer `None`, or nothing at
all, and the page is Skribl's own, byte for byte. Otherwise, a mapping of:

- **`mark`** or **`mark_template`**: your mark, as markup (trusted as your own
  HTML) or as the name of a template your app's loader finds, rendered in the
  request. It stands where Skribl's signature stands, so nothing else in the
  header moves. Draw it in Skribl's hand (`skribl/_skribl_brand_mark.html`: a box 30
  units tall, the baseline at 23.4, a pen 2.3 wide) and it is drawn at the
  signature's scale; the part of its `viewBox` past 30 units hangs below the
  line, as a y's tail does; and its slot is its own width. Nothing stands
  beside it, and nothing on the paper's edge (the mode's word, PAD or FLIP, was
  in a box of the accent purple beside the mark until Dec 23, and on a small tab
  on the paper until Jan 1): it is said aloud, in the mark's own name. ON THE PAD'S AND FLIP'S OWN PAGES YOUR MARK
  IS NOT IN THE BAR: since Dec 28 a pill stands in its place, Pad (or Flip) and
  Bloob, which turns the paper over to the drawing's own words
  (`_skribl_side_pill.html`), there and in a post whose host takes the words;
  the page's title, its one heading and its words still say your name. A
  drawing your composer opens for anything else has your mark. A box
  under 15 or over 60 units tall is a mark drawn at another scale, and is
  refused. It is pressed into the header as the signature is; its
  `currentColor` is Skribl's purple, and whatever your markup colours itself
  keeps its own colour. An `<svg>` drawn in paths (and groups) also stands
  under the drawing on the card a drawing posted from that page shows when
  shared (`lib/postedcard.js`), in place of Skribl's star and name: the hand at
  54px, the middle of its tall letters on the strip's middle line, your box
  centred across, `currentColor` there the purple that reads on the card's
  dark ground (#8f74ff) and your own colours your own. Drawn as paths, never
  as a picture of your SVG, so a card is never tainted and always saved. Any
  other markup (an `<img>`, a circle, text) leaves the card Skribl's. Your
  mark also says "made with" under a drawing's player, on its link page and
  under the Pad's (in place of Skribl's signature, at the signature's scale
  there, 15px to the hand's 30 units, in Skribl's purple), and the link page
  draws its paths in as it opens, as it draws Skribl's. So a page may carry
  your mark twice: give it no `id` of its own.
- **`label`**: what names it, 1 to 40 characters. The lockup and the page's
  heading read "Example Pad" and "Example Flip", and your hello is "Example's
  signature". The words that name the app the person is in say it too: the
  tab's title, Post's "to Example", the post sheet's line and button, How it
  works' title and its Home Screen and new-version lines, the menu's names for
  the two editors, and what a face's and a wrapping paper's canvas says ("Example records as you go").
  And since Dec 13 (the Skribl site's "Blooby on screen, Skribl in the code"),
  every other word that names the app too: the menu's version line ("Example
  Pad · v331"), the first colour ("Example purple"), the music's pick and its
  ear ("Example's pick", "heard by Example"), the little book ("This is
  Example Pad"); and what a person makes is a drawing, or in Flip a flip:
  "New drawing", "Post your drawing", "Export your flip", the name a new one
  gets ("Drawing · Dec 13 4:29 PM"), and "Untitled drawing" for one with no
  name. A drawing kept with no name keeps Skribl's "Untitled Skribl" as its
  title, which is data, and the page shows its own words for it
  (`skribl/brand.py` `page_words`, `shown_title`). A drawing's link page says
  the same: its tab and its preview name "Example Pad". The page's scripts
  read the same words as `window.SKRIBL_WORDS` (`_skribl_words_boot.html`,
  written only where your `label` names the app: elsewhere there is none,
  each script says Skribl's own words, and the page is byte for byte as it
  was), and a template asks `skribl_words(skribl_brand, is_flip)`. WHERE
  PEOPLE POST ON YOUR SITE (you gave a `gallery` of your own), How it works
  teaches that: Post puts it on your site by your `label` ("Put it on
  Example"), the two ways your Post sheet offers, and `gallery`'s own name,
  never a link to copy, a public gallery or a Library (Dec 30; `site` and
  `gallery` in the same words; `verify_bloobyhelp.py`). The `.skribl` file, the `/s/` links
  and the code keep Skribl's name. Required with any of the others.
- **`hello`** and **`hello_key`**, together: your first-open hello. `hello` is
  a Skribl payload, a Flip as Skribl's own hello is
  (`harness/tools/make_hello.py` draws Skribl's, and the demo's site's, through
  the real Flip editor), at a path on your site: Skribl's pages fetch from
  their own origin only. `hello_key` is the key a browser remembers it as seen
  by: letters, digits, `.`, `_` and `-`, up to 64, and not Skribl's own, so
  somebody who met Skribl's hello still meets yours once. Everything else about
  the hello is Skribl's: once only, a tap, a click or any key skips it, still
  and fading under Reduce Motion, never in a composer's frame.

Your own places, with or without a mark (places alone need no `label`):

- **`back`**: `True`, and the Pad's and Flip's own pages lead with a back
  arrow, in the place and at the size of the close they lead with in your
  composer, going back where the person came from with the browser's own
  Back. It is there only when the page before was your site's (not the same
  page) and there is a step back to take; opened fresh, from a link
  elsewhere, a new tab or a Home Screen icon, there is none, and the header
  is as it was. Decided in the page's head (`_skribl_back_boot.html`), so the
  header is laid out once; never in a composer, where the close is.
- **`library`**: `{"href", "label", "name"}`. The ☰'s Library tile goes to
  your own page for a person's drawings, its word `label` (1 to 24
  characters), its name aloud `name` (1 to 60), a person for its icon; and
  Skribl's Library (`/library`) sends people there (302).
- **`gallery`**: `{"href", "label", "sub"}`. The ☰'s Public gallery goes to
  your own Gallery, its words `label` (1 to 24) and its second line `sub` (1
  to 60); and Skribl's Gallery (`/gallery`) sends people there (302). A
  drawing's link page names its ⋯'s gallery the same way.
- **`home`**: `{"href", "label"}`. A drawing's link page leads with the way
  home to you, the pill `create_blueprint(home_url=...)` gives ("‹ Example",
  "Back to Example" aloud), for this request; `label` 1 to 24.
- **`make`**: `{"href", "label"}`. Its "Make your own Skribl" (and the same
  button where a drawing is not there) goes to your own place to make one and
  says `label` (1 to 40). A drawing this browser made still says "Back to
  Pad" and goes to the Pad.
- **`own_app`**: `True`, and your brand dresses Skribl's own app too (below)
  as it does a browser: the mark, name and hello, the ☰'s places, the
  Library and Gallery sending people on, a drawing's link page. Without it,
  Skribl's own app stays Skribl's.
- **`door`**: `{"href", "label", "sub", "icon"}`, with `own_app` (alone it
  is refused). In Skribl's own app, where a Home Screen icon's first screen
  has no way back, the ☰ has a row to you before Settings: your `icon` (a
  path on your site to a square picture, drawn 22px and rounded), `label` (1
  to 24) and `sub` (1 to 60). Never in a browser, which has its own Back.
- **`app`**: `{"manifest", "name", "icon"}`. Your own Home Screen app, so an
  icon added from the Pad or Flip at your address is yours: the page links
  your `manifest` (a path on your site) and your `icon` (a path, a square
  picture) in place of Skribl's, and the ☰'s Add to Home Screen, the Pad's
  one-time card and the steps say your `name` (1 to 24) with your icon. One
  icon, one sign-in.
- **`how`**: `{"href", "label"}`. Your own How it works. The Pad's and Flip's
  are then named for their tool ("How the Pad works", "How Flip works", in
  the ☰ and on the sheet, wherever your `label` names the app), and their
  first screen ends with a line to yours, a card like Everything, by section,
  saying `label` (1 to 40: "How Example works", say). End yours with a line
  back to them: the editors' own addresses with `?help=1` open them with
  their How it works showing.
- **`credit`**: `{"label", "icon"}`, with `"who"` for somebody signed in. A
  GIF or a video made on the Pad or Flip at your address ends with it (I28):
  the finished drawing holds as ever, then settles to 73% of itself, and one
  line comes in under it, your `icon` (a path on your site to a square
  picture) and "drawn on `label`" (1 to 40), with " · `who`" (1 to 40, one
  line: "@ana", say) when you give one; on the drawing's own paper, in an
  ink that reads there; the music fading out under it. 2.5 s longer than
  without. The Export sheet then has Ending, Credit or None, Credit first,
  with a line saying what the files will do. Never on a PNG. Without it there
  is no such row, and every file ends as it always has
  (`lib/exportcredit.js`). `"name"` beside `who` (1 to 40: "Ana") is the name
  they go by, which a video from the Pad offers to write at its start, in
  their hand, unless they type another (`lib/videopage.js`).

Each `href` is a path on your site. In Skribl's own app (below) none of this
counts unless you say `own_app`: its ☰, its Library and Gallery, and a
drawing's link page are Skribl's.

**Skribl's own app stays Skribl's, unless you say `own_app`.** Added to a Home Screen from the Pad,
Skribl is its own app (its manifest, its name and its icon), and it opens the
Pad with `?app=1`; the first page of that app's visit sets a cookie of
Skribl's own (`skribl_app`, read by the server alone, on Skribl's path, for
the visit) that keeps saying so. In that app the Pad and Flip on their own
pages are Skribl's own, mark, name and hello: your resolver is asked, and its
answer counts there only with `own_app`; a page of your composer
(`compose=1`) is yours there too, as ever.
On a phone a Home Screen app keeps its cookies apart from the browser and from
your own app, so this is Skribl's app alone. On a desk an installed app shares
the browser's cookies, so after it has been opened, your own pages' Pad in
that browser is Skribl's too until the browser closes.

To offer Skribl's own app from your pages, link to the Pad with
`?homescreen=1`: on an iPhone or an iPad in a browser tab it opens with
Skribl's own steps for adding it up (after its first-open hello, if that
comes), the address forgets the ask, and the Pad's one-time card about it is
put away; anywhere else it opens the Pad. The Skribl site had such a row,
"Skribl on your Home Screen", until Dec 13, when it chose its own icon only
(`app` above, at its address); `verify_identity.py` holds the Pad's side and
`verify_socialapp.py` (section 19) that the site's row is gone.

A wrong answer (an unknown key, a hello without its key, a key or an address
Skribl cannot write into the page safely, a mark drawn at another scale)
raises on the first page that asks, rather than showing half a brand; and a
resolver that raises is not caught, as a feed filter's is not.
`verify_hostseams.py` holds the seam, Skribl's own app among it
(`verify_identity.py` its manifest's start). The demo wires it for its own site
(`app.py`, `_site_brand`: at the addresses `SKRIBL_SOCIAL_HOME_HOSTS` names, the
site's wordmark `social/_blooby_mark.html` and its hello, the way back, and
its own places, the Studio and its Gallery; and since Dec 13 `own_app`, with
a door to the site, "Blooby", or "Sign in to Blooby"), and `verify_hello.py`
reads that in the browser, painted and played, and Skribl's own app at the
site's address the site's too; `verify_socialart.py` (section 11) the way
back and the places.

### Where a Gallery card opens (`card_url`)

Skribl's own Gallery on your page ("Skribl's own Gallery on your page",
above) shows drawings that may have a page on your site: the post one was
posted in, with its comments and its likes. Skribl knows nothing of those
pages, so you say where a card opens, per request, with whatever the request
carries (your own pages, and not Skribl's, say):

```python
from flask import request, url_for

def where_cards_open():
    if request.blueprint != "site":
        return None                                       # Skribl's own Gallery, as it is
    return url_for("site.drawing", skribl_id="__ID__")    # "/drawings/__ID__"

skribl.init_skribl(app, ..., card_url=where_cards_open)
# or, after init_skribl: skribl.set_card_url(where_cards_open, app=app)
```

It is called in the request, once for each page that holds the Gallery
section (`/gallery` too), and answers `None`, or an address with `__ID__`
where the drawing's public id goes: a path on your site, or an http(s)
address. With an address, on that page:

- **A tap or a click anywhere on a card's own ground opens it**: its title,
  its caption, its time and plays, the space between them. What does a thing
  of its own keeps it: the drawing plays (and its row scrubs and goes full
  screen), the author's name opens their page (your author resolver's
  `url`), ⋯ opens its menu, "more" opens the caption. A press that moved is a
  drag, not a tap, and a click that ends a text selection opens nothing. Ctrl,
  ⌘ or Shift, or the middle button, opens it in a new tab, as a link would.
- **The card's title is a link to it**, so a keyboard and a screen reader
  have a way in; the card itself is not one big link.
- **Its ⋯ → Open goes there**, in the same tab, and Copy link and Share…
  give that address.

Answer `None`, or install nothing, and the Gallery is Skribl's own as it
was: a card opens nothing but its drawing, and ⋯ → Open opens its player
page (`/s/<id>`) in a new tab. One address serves every card on the page,
so give one that answers for every drawing the section can show, those that
have no page of yours included: the Skribl site's `/b/<id>` goes on
to the post where the drawing is a post's, and to Skribl's own page for a
drawing made outside the site. A wrong answer (not a string, no `__ID__`, a
script, another site's `//`, a backslash or a space) raises on the first
page that asks, rather than leaving every card on it opening nothing.
`verify_seam.py` and `verify_hostseams.py` hold the seam, and
`verify_socialposts.py` (section 12) drives it on the Skribl site's first
visit and profiles.

### What your Gallery holds (`gallery_source`)

Skribl's listing of many people's drawings (`GET /api/skribls` without a
`user_id`: its own Gallery at `/gallery`, the Gallery's search, a feed of
everybody's) holds the public drawings alone. Where your own pages decide
what everybody is shown, and you want Skribl's Gallery at your address to
hold the same, say so, per request, as a predicate on `SkriblPost`:

```python
from flask import request
from sqlalchemy import select
from skribl.models import SkriblPost

def what_the_gallery_holds(viewer_id):
    if request.host != "drawings.example":
        return None                                        # Skribl's own: public alone
    return SkriblPost.public_id.in_(select(Shown.skribl_id))   # what your pages show everybody

skribl.init_skribl(app, ..., gallery_source=what_the_gallery_holds)
# or, after init_skribl: skribl.set_gallery_source(what_the_gallery_holds, app=app)
```

It is asked in the request, once for each listing of many people's, and
answers `None` (Skribl's own rule) or a predicate that says what the
listing holds **in place of** "public". Skribl ANDs it with the drawing
being public or unlisted, always: what anybody holding its link can already
open. A private drawing, a state you hold (`set_visibility_values(...,
held=)`) or one Skribl withheld is never listed, whatever the predicate
says. Your feed filter and your visibility policy still apply after it, as
to every listing, so a block or a mute still narrows it, viewer by viewer.
One author's listing (`user_id=`) is never asked: it is that author's.

The Skribl site answers it at the addresses where it is at the top of its
own domain (`SKRIBL_SOCIAL_HOME_HOSTS`, blooby.app) with what its own
Gallery holds (`social.gallery.gallery_skribls`: its art, and the drawings
waiting to be made art), and nothing elsewhere, so the demo's own name keeps
Skribl's Gallery as it is (`app.py`, `_site_gallery`). `verify_hostseams.py`
holds the seam (its guard among it); `verify_socialart.py` (section 9)
drives it on the site, at its own address and at the demo's name.

### Posting from Skribl's own pages (`post_target`)

The Pad and Flip on their own pages (`/skribl-pad`, `/flip`: the app
Skribl's own Home Screen icon opens) post to Skribl: a drawing of nobody's,
or of the person your `current_user_id` signs in, shown by its link. Where
your people post on your own site instead, say so, per request, and those
pages' Post goes there:

```python
from flask import request, url_for

def where_they_post():
    if request.host != "drawings.example":
        return None                                       # Skribl's own Post, as it is
    me = current_person()
    return {
        "signed_in": me is not None,
        "post_url": url_for("site.post_art"),             # a JSON POST, below
        "token": {"header": "X-Site-CSRF", "value": csrf_token() if me else ""},
        "signin_url": url_for("site.signin", next=request.path + "?post=1"),
        "add_url": url_for("site.compose", handed=1),     # takes the drawing (lib/handoff.js)
        "words": {...},                                   # your words, below
    }

skribl.init_skribl(app, ..., post_target=where_they_post)
# or, after init_skribl: skribl.set_post_target(where_they_post, app=app)
```

It is asked in the request, once for each plain editor page: never for one
opened in your composer (`compose=1`), Your hand, a face, a paper, a tune or
Wrap it again. It answers `None` (Skribl's own Post, byte for byte as it
was) or a mapping of exactly these (and `bloob`, if you like), which the
page carries as data and never runs:

- `signed_in`: whether the person is signed in to your site.
- `post_url`: a path on your site that takes art. The page sends a JSON
  POST of `{"art": true, "title", "payload", "key"}` with your `token`'s
  header and the browser's cookies, as your own page would. Answer
  `{"ok": true, "go": <a path>}` and it goes there; answer `{"error":
  <a word>}` and the sheet says your words for it and offers Try again,
  which sends the same `key`, so a post that did go through is not made
  twice. An editor opened to release one of the person's saved drafts
  (`?draft=<id>&release=1`: the Pad or Flip opens the draft, then its Post
  sheet) sends `"draft": <its id>` with the art too, so you can let the
  draft go in the same transaction as the post (`skribl.drop_draft`, "A
  person's drafts on your own page"): the Skribl site's Studio does.
- `token`: `{"header": <a header name>, "value": <its value>}`.
- `signin_url`: a path on your site that signs the person in. Bring them
  back to the editor with `?post=1`: the page takes it out of its address
  and opens the sheet again, over the drawing.
- `add_url`: a path on your site where a drawing is added to a post being
  written. The page puts the drawing in this browser, never through a
  server, and goes there; your page loads `lib/handoff.js` and takes it,
  once: `SkriblHandoff.take()` answers `{payload, preview}` (the drawing as
  your composer's Add hands one back, and its picture), or `null` when
  there is none or it is a day old.
- `bloob`: may be left out. `True` where your posts take a drawing's own
  words ("A drawing's own words: its Bloob", above): the sheet then asks who
  they are for and sends them in the payload, and your answer says
  `"bloob": "all"` or `"me"` once they are kept, or this page goes on
  keeping them; and `"told": true` once it has kept what the drawing shows, for
  somebody who can't see it ("What it shows", above).
- `words`: each a string of your own: `art` and `post` (the sheet's two
  ways), `line` and `post_line` (the line under each), `button`, `busy`
  and `untitled` (art's button, what it says while it goes, the title's
  hint); `signin_title`, `signin_line`, `signin_button`, `signin_how`,
  `signin_new` and `keep` (the sheet signed out); and `refused`, a mapping
  of your error words to what the sheet says, with `failed` for anything
  else.

**Signed out**, the Post sheet asks the person to sign in, in your words,
over the drawing's own picture, and nothing else of the sheet shows; going
to sign in writes the editor's own autosave first (the drawing is there when
they come back, kept by Skribl, never by you), and Keep drawing puts the
sheet away. **Signed in**, it offers your two ways, as your composer's Post
does ("Drawing one from your own composer", art): art goes to `post_url`
and, posted, opens where you answer, the editor's draft as after a post of
its own (a step back finds the Pad as it was left, as its own Post's Back to
Pad does); a post's drawing goes to `add_url`, and the editor keeps its own
copy, so nothing is lost if the post is never written. The editor still never writes to you: it
asks your own address with your own token. A wrong answer (a key it does not
know or one missing, an address that is not a path on your site, a header it
cannot send, words that are not strings, no `failed`) raises on the first
page that asks.

The Skribl site answers it at the addresses where it is at the top of its
own domain (`SKRIBL_SOCIAL_HOME_HOSTS`, blooby.app), with Make's own
address, words and token (`social.compose.skribl_post_target`), and nothing
elsewhere, so the demo's own name keeps Skribl's Post (`app.py`,
`_site_post_target`). `verify_hostseams.py` holds the seam;
`verify_socialart.py` (section 10) drives it on the site: signed out and in,
art and a post's drawing, the Pad and Flip, and the demo's name.

### Your Studio on Skribl's menu (`set_studio`)

The Pad's and Flip's ☰ has a Library tile: Skribl's own Library, or the
place your brand names for a person's drawings (`library`, above). Where
your people keep their work in a Studio of your own (their works in
progress, and what they have released), say where it is, per request, and
the tile goes there:

```python
from flask import request, url_for

def where_their_studio_is():
    if request.host != "drawings.example" or current_person() is None:
        return None                                       # the tile as it was
    return {"href": url_for("site.studio")}

skribl.set_studio(where_their_studio_is, app=app)
```

It is asked once for each of the Pad's and Flip's own pages, and once for the
How it works pages each asks for once it is up, in Skribl's
own app too (`?app=1`, where your brand counts only with `own_app`: a
Studio is the person's own work, not a look), and never on a page opened in
your composer,
or Your hand, where the menu has no Library tile. It answers `None` (the
tile as it was, byte for byte) or a mapping of exactly:

- `href`: a path on your site, the person's Studio.

Answered, the tile says "Studio", with the Pad's own nib for its icon,
"Your Studio" aloud, the ids each editor gives it kept; it stands over your
brand's `library` where both answer. A wrong answer (not a mapping, a key it
does not know, an address that is not a path on your site) raises on the
first page that asks, and one that is not callable is refused.

**And the Pad's "Saved" is the Studio's** (Dec 24). Where the seam answers
for somebody signed in (a host that supplies `current_user_id`, so their
drafts are their account's), the Pad keeps the drawing in their drafts each
time Done says "Saved": made the first time and written over after, the same
piece however often its page is left and come back to, never a copy
(`lib/savedrafts.js` `keepSelf`). So a Studio lists their drafts
(`list_drafts`), as the Skribl site's does, and a piece drawn from it is in
it. No name is asked for, and the menu's Save still asks one the first time.
With no signal the toast says the drawing is kept on the device, and it goes
by itself when the signal is back; a full Studio answers in the drafts' own
words. A page in your composer is never asked this seam, so a post's drawing
is never kept there. Flip has no Done, and keeps a piece when its Save is
pressed, as before.

The Skribl site answers it at the addresses where it is at the top of its
own domain (`SKRIBL_SOCIAL_HOME_HOSTS`, blooby.app), for a person signed in,
with their Studio (`social/studio.py`), and nothing elsewhere (`app.py`,
`_site_studio`). `verify_hostseams.py` holds the seam; `verify_studio.py`
(section 12) walks it on the site: signed in and out, in Skribl's own app
and in a browser, the Pad and Flip, and back to the Pad from the Studio.

### Where Skribl moved (`set_moved`)

If you served Skribl at one address and now serve it at another, say so per
request, and a browser on Skribl's own pages at the old address goes on to
the same page at the new one:

```python
def where_skribl_lives_now():
    if request.host != "old.example":
        return None                                       # Skribl as it is
    return {"href": "https://new.example", "name": "new.example"}

skribl.set_moved(where_skribl_lives_now, app=app)
```

It is asked on Skribl's own pages (the Pad, Flip, the Library, the Gallery,
and the top where Skribl has it) and answers `None` (byte for byte as
before) or a mapping of exactly:

- `href`: the new address, `https://` or `http://`, a host and a port if it
  has one, nothing after it;
- `name`: what it is called on a page, 1 to 60 characters;
- `bring` (optional): a path at the new address where Skribl's own app's
  drawings are received (below);
- `line` (optional): your own line under the note's title, 1 to 140
  characters.

Answered, those pages answer a browser with a 302 to the same path and query
at `href`. Never Skribl's own app (opened from Skribl's own Home Screen icon:
an installed app sent to another address would leave its own window), never
a page of your composer (`compose=1`), and never a drawing's link page or the
API: an old link keeps playing where it is. A wrong answer (not a mapping, a
key it does not know, an address with a path, no scheme, a name of the wrong
length) raises on the first page that asks, and one that is not callable is
refused.

The Skribl site answers it at the addresses `SKRIBL_SOCIAL_MOVED_HOSTS`
names (the demo's own onrender name, once blooby.app is the site's home),
with the first address `SKRIBL_SOCIAL_HOME_HOSTS` names (`app.py`,
`_site_moved`). A host with a homepage of its own (`index_route` false) says
for itself where that goes: the seam speaks for Skribl's pages alone, and the
top is the site's Home there, which `_site_moved` sends on too. `verify_hostseams.py` holds the seam; `verify_social.py`
(section 1) the site's answer.

#### Bringing an old app's drawings along

Skribl's own app at the old address is told instead of sent on: once, the
first time it opens there, a note rises over the editor, "Skribl lives at
`name` now", your `line` under it, and what it holds to bring (the drawings
it posted with their keys, and the drafts kept on that phone), with Bring my
drawings where you named `bring`, and Take me there where you did not; its
☰ has a row that opens the note again (`_skribl_moving.html`,
`lib/moving.js`). Bring my drawings sends them to `POST /api/moving`, which
keeps each drawing whose key fits it and has no owner yet, parks the drafts
under a name of their own (`skribl_drafts`, `drafts.PARKED`), and answers
`href + bring + "?bring=" + token`, which the app opens. The token is signed
with the app's `SECRET_KEY` and lasts half an hour; it holds the drawings'
ids, never their keys. Packing spends a post's slot of the posting limit
(anybody can say they are Skribl's own app), given back when nothing is
packed.

At the new address, your page at `bring` reads the token and asks, then
claims it for the person signed in there:

```python
coming = skribl.moving_read(token)        # None if not one, or run out
# {"posts": [{"id", "title", "kind", "pages", "visibility", "canvas_w",
#             "canvas_h"}], "drafts": [summaries]}: what is still to come
got = skribl.moving_claim(token, current_user_id)
# {"posts": n, "drafts": n, "left": n}, or None
```

Claimed, each drawing is theirs (its owner; its key no longer needed, since
an owned drawing is authorised by its owner) and the drafts move into
theirs, newest first, as many as their count and room allow (`left` says how
many stayed parked). A token claimed once has nothing left to claim. Parked
drafts nobody claims go after two days. Nothing is committed: your
transaction, as everywhere. The Skribl site receives them in its Studio
(`social/studio.py` `?bring=` and `POST /social/studio/bring`), keeping the
token through signing in in a cookie of the Studio's own;
`verify_studio.py` (section 16) walks it from the old app to the Studio.

### Skribl's tip and card on your own icons

The Pad and Flip name every button on a desk (`lib/tooltip.js`) and give it a
card when it is held on a phone or rested on for two seconds on a desk
(`lib/learncard.js`): its name, one kind sentence, its example drawing
itself, More and Got it. Your own pages can wear the same two, with your own
words, as the Skribl site does on every one of its icons:

```html
<link rel="stylesheet" href="{{ skribl_asset('tooltip.css') }}">
<link rel="stylesheet" href="{{ skribl_asset('learncard.css') }}">
<script src="{{ skribl_asset('lib/tooltip.js') }}" defer></script>
<script src="{{ skribl_asset('lib/learncard.js') }}" defer></script>
...
<button class="like" data-tip="Like" aria-label="Like">...</button>
...
<script type="application/json" id="skriblLearnHost">{"more": "/help", "cards": [
  {"sel": ".like", "name": "Like", "line": "Tell them you liked it."},
  {"sel": ".answer", "name": "Draw back", "line": "Answer it with a drawing.", "demo": "drawback"}]}</script>
<template id="helpWatch" data-player-css="{{ skribl_asset('inlineplayer.css') }}"
          data-player-js="{{ skribl_asset('inlineplayer.js') }}">
  <figure class="learn-card" data-demo="/static/drawback.json" data-demo-name="drawback">
    <div class="learn-stage">{{ skribl_inline_draft(controls=false, progress=false, shaped=false) }}</div>
  </figure>
</template>
```

and start the tip once the page has its scripts:
`SkriblTooltip.init()`. A page that keeps to one inline script may hold the
cards' data in a `<template id="skriblLearnHost">` instead of the script, as
the Skribl site does: the module reads either. An icon's tip is its `data-tip` (or a `title`, which
the module takes as on Skribl's own pages); never on a phone. The cards are
data on the page, never run: each a selector (the first that matches what was
pressed wins, so put the narrower first), a name, one sentence and, where it
has one, the name of its example in the `<template>`, a drawing that plays in
the card through the in-post player. `more` is the path of your own help,
which the card's More opens. Then those are the page's cards; the editors'
own drawer, name tags and first-time note are never asked for. Both sheets
speak the editors' tokens (`--menu-card`, `--text-primary`, `--accent-fill`
and the rest, named in each sheet's header): say them in your own colours,
as `social.css` does (SKRIBL'S TIP ON BLOOBY, SKRIBL'S CARD ON BLOOBY). The
switch is the editors' own: their Settings' Help cards turns your cards off
too, by the same key in the browser. `verify_socialapp.py` (sections 17 and
18) holds the Skribl site's.

### A pull to refresh for your Home Screen app (`lib/pullrefresh.js`)

A page opened from the Home Screen has no browser bar, so nothing reloads it.
The Pad and Flip have a pull of their own there, from their top bar, and your
pages can wear the same one, as the Skribl site does on every page. Put one
mark where the gap should open, above what comes down, and fetch the script
only when the page runs from the Home Screen (a browser's tab has its own
pull, and should never pay for this file):

```html
<main>
  <div class="pull-gap" data-pull="page" data-pull-from="header, main"
       data-pull-src="{{ skribl_asset('lib/pullrefresh.js') }}" hidden aria-hidden="true">
    <svg class="pull-ring" viewBox="0 0 24 24" aria-hidden="true" focusable="false">
      <circle class="pull-arc" cx="12" cy="12" r="9" transform="rotate(-90 12 12)"/></svg>
  </div>
  ...
```

The script looks for the mark your page sets before its first paint when it
runs from the Home Screen (`is-app` as a class on `<html>`, or the editors'
`data-skribl-app`), and stands down without one, and in a frame.
`data-pull="page"` makes the mark's height the pull (your page comes down
under it); `data-pull="app"` with `data-pull-moves` carries a whole page down
by `translate` instead, as the editors do. `data-pull-from` is where a pull
may begin; for a page, the bare page itself (a finger on `<body>`, under a
short page's last thing) is the page too, though no child of it that you did
not name is. It says how far on the mark (its height, and `--pull` from 0 to 1)
and which moment it is (`is-pulling`, `is-ready` at 64px, `is-busy` while the
page reloads, `is-back` while it glides shut, `is-still` under Reduce Motion,
when nothing moves), and on `<html>` `pull-on` while a pull lasts and, for a
page, `pull-top` while it rests at its top: the looks are your stylesheet's,
as `social.css` has them (THE PULL TO REFRESH). Far enough and let go, the
mark gets a `skribl:pull` event before anything reloads: cancel it and nothing
does. A sheet, a drawer or a drawing full screen never starts one, nor
anything under the finger that says it has a gesture of its own
(`touch-action`).

**As it catches, the ring says so** (Dec 24). At the moment the pull is far
enough (`is-ready`) the script gives the ring one tiny hop, up 5px, a hair
below and home in 380 ms, which is the Pad pen's own hop when it is ready;
and where the phone lets a page tick (`navigator.vibrate`: Android's Chrome
and Samsung's browser, once your page has had one tap; no iPhone) it asks for
one, 15 ms. Once a catch: again only when the pull has been eased back 12px
or more under it and brought down again. Under Reduce Motion there is no
hop, and the tick is still given. With `data-pull-ask` on the mark and no
signal, neither: that pull will not reload, so it has not caught. Your
stylesheet has nothing to do for it: the hop is the script's own, as the
ring's turning is.

**A page that cannot come back is not left for.** A Home Screen app has no
reload button: a reload that fails leaves the phone's own error page, and the
only way out of that is to close the app. Name an address that says your
site is there, on the mark, and the pull asks it first (a `HEAD`, nothing
cached), the ring turning meanwhile:

```html
  <div class="pull-gap" data-pull="page" ... data-pull-ask="/healthz" ...>
```

A 2xx within five seconds and the page reloads. No signal at all (then
nothing is asked), no answer, any other status or five seconds gone, and
nothing reloads: the page glides back and the mark gets `skribl:pull-no`, so
your page can say so in its own words (the Skribl site's toast says "That
didn't reach us. Check your connection and try again."). Without
`data-pull-ask` the pull reloads without asking, which is right only where
the page comes back from the phone's own copy, as the editors do.
`verify_pull.py` holds the Skribl site's and the editors'.

### The file work before the first visitor (`warm_assets`)

Skribl strips the comments out of its scripts and styles and compresses them,
once per file version, and keeps the result in each server process. A process
starts with none of it done, so its first visitor waits for all of it: about
3 s of server work for the Pad's files on a fast machine, 8.8 s on the live
demo's. `skribl.warm_assets(app, tick=None)` does it ahead of time. Call it in
each worker before the worker takes a request; with gunicorn, that is
`post_worker_init` in your `gunicorn.conf.py`:

```python
import skribl

def post_worker_init(worker):
    skribl.warm_assets(worker.wsgi, tick=worker.notify)
```

`tick=worker.notify` stops gunicorn taking a long warm-up for a hung worker.
It makes one GET through your app for each of Skribl's scripts, styles and
other compressible files, so your own request hooks run as they do for any
visitor's, and returns how many it asked for. If gunicorn loads a wrapper
around your Flask app (middleware), pass the Flask app itself; for anything
that is not a Flask app with Skribl mounted it does nothing and returns 0.
Skribl's own `gunicorn.conf.py` does this and logs the count and the time.

### The Pad's files, ahead of the Pad (`/skribl-pad/files`, `lib/bringpad.js`)

The first time somebody opens the Pad, and the first time after you update
Skribl, their browser fetches about half a megabyte of scripts and styles
before they can draw. If a page of yours comes before the Pad and has a quiet
moment, it can bring them then. `GET /skribl-pad/files` is the list: every
script and style the Pad's page asks for before it can be drawn on, in its
order, one address a line, as text; ask it with the flags you open the Pad
with. `lib/bringpad.js` is a worker's script that brings what is on it:

```js
fetch('/skribl-pad/files?compose=1').then(function (r) { return r.text(); }).then(function (list) {
  if (localStorage.getItem('pad files') === list) return;            // nothing has changed since
  var w = new Worker(BRINGPAD);                                       // skribl_asset('lib/bringpad.js')
  w.onmessage = function (e) { if (e.data === 'whole') localStorage.setItem('pad files', list); w.terminate(); };
  w.postMessage({ list: list, app: false });
  // and as the Pad opens: w.postMessage('stop'); it asks for the rest itself
});
```

Nothing of them runs until the Pad does. They come a dozen at a time, last in
the browser's queue and on a thread of their own, so your page moves as it did.
Every address carries its content's hash, so after an update only what changed
comes down. The list is never kept, and it hands out no CSRF token, so it can
be asked for behind any page of yours.

`app: true` IS FOR A HOME SCREEN APP, where Skribl's service worker stands
behind the Pad: the files go into that worker's own store, by its rules, and
your page first asks for the worker as the Pad would (`/sw.js`, with the first
of `bp.skribl_worker_scopes()` as its scope). It has to be there: on an iPhone
the browser's cache lends a file fetched for one page to no page that has a
worker of its own. The Skribl site does both, while its app's splash plays and,
in a tab, as a finger comes down on Make (`social/static/compose.js`,
`bringPad`), for people who are signed in and not where the browser says it is
saving data.

### Your own scripts and styles, sent the same way (`pack_static`)

If your site's files are written in comments as Skribl's are, they go out with
every word of them. `skribl.pack_static(app, bp)` gives a blueprint of yours
what Skribl's own files get: a year in the browser's cache under a `?v=` of
their content, their comments taken out and compressed once per version, and
`warm_assets` doing theirs with Skribl's. Call it before you register the
blueprint, and name the files by their content:

```python
from skribl import asset_url, pack_static

pack_static(app, bp)
app.register_blueprint(bp)
# in your templates' context: lambda name: asset_url(bp, name)
```

Your files alone: your pages leave as you made them. A file asked for without
its `?v=`, or with one that is not its content, is served as it is on disk, and
one the lexer cannot read is sent whole rather than guessed at. The Skribl site
does this: its stylesheet went from 90 KB on the wire to 29.

Plus one module-level seam:

```python
skribl.set_visibility_policy(lambda post, viewer_id: True | False | None)
```

Return `None` to defer to Skribl's built-in rules, so you only describe the
states you added. Built-in: `public` and `unlisted` are readable by anyone,
`private` by its author — and **any state Skribl does not define is author-only
until a policy says otherwise.** That default is deliberate: a new state should
be invisible until someone decides, not public until someone notices.

New posts default to `unlisted`. Nothing reaches a feed unless you send
`"visibility": "public"` explicitly.

## Identity and authorisation, worked

```python
skribl.init_skribl(app, session=lambda: db.session, url_prefix="/skribl",
                   current_user_id=lambda: getattr(current_user, "id", None))

# Example: hide anything from a user your site has blocked.
def policy(post, viewer_id):
    if post.user_id in blocked_authors_for(viewer_id):
        return False
    return None          # everything else: Skribl's rules

skribl.set_visibility_policy(policy, app=app)  # app-local; omit app= only in a single-app process
```

The policy is enforced on the payload endpoint and on the share card — the card
*is* the drawing, so serving it for a hidden post would leak the content itself,
not merely its existence.

**The feed does not call your policy — install a filter if it must.** The
listing filters on `visibility == 'public'` in SQL and stops there. Running your
Python predicate over the fetched rows would break the keyset pagination the
feed depends on: short pages, and a `next_cursor` describing a row the viewer
never saw. So authorization that pages correctly has to be part of the *query*,
and since v224 you can contribute one:

```python
from skribl.models import SkriblPost

def hide_blocked(query, viewer_id):
    return query.filter(SkriblPost.user_id.notin_(blocked_authors_for(viewer_id)))

skribl.init_skribl(app, ..., feed_filter=hide_blocked)   # or set_feed_filter(fn, app=app)
```

Your callable receives the query with Skribl's own visibility filter already
applied and returns a query. Raising is **not** caught — a broken feed filter
should fail loudly rather than fall back to listing everything.

**A filter can ask which listing it is** (after v330: the Skribl site's mute).
Name an `author` parameter and Skribl tells your filter the one author the
listing is narrowed to: the author of a profile's listing (`GET
/api/skribls?user_id=`, a Gallery section's `author`) or of
`list_public_posts(author=)`; and `None` for a listing of many people's (the
gallery, a search, `list_public_posts` with `authors` or `author_prefix`).
A host leaves somebody out of the second and keeps them on the first: what
comes to a viewer goes quiet, and the page they went to stays.

```python
def hide_from_feeds(query, viewer_id, author=None):
    hidden = blocked_authors_for(viewer_id)
    if author is None:                      # a listing of many people's
        hidden = hidden | muted_authors_for(viewer_id)
    return query.filter(SkriblPost.user_id.notin_(hidden)) if hidden else query
```

Skribl reads the parameter from the filter's signature, never by trying a
call; a filter written for two arguments is called as it always was.
`verify_hostseams.py` and `verify_createpost.py` hold both. Keep anything that
must hide a PAGE in the visibility policy, which a listing's author does not
change: a mute in a feed filter hides nothing anybody goes to on purpose.

Whether you need one depends on your policy. If it only restricts private and
unlisted posts, the feed already excludes those and there is nothing to do. If
it can deny a **public** post — a block list, a moderation queue — then without
a filter that post still appears as metadata (title, caption, author id,
timestamp; never payload or image). `verify_hostseams.py` pins both directions.

**Three smaller seams alongside it.**

```python
skribl.init_skribl(
    app, ...,
    # Extra visibility states. Skribl's three (public/unlisted/private) are
    # always accepted and cannot be removed; the column is String(16), so
    # values are 1-16 characters. A custom state is invisible to the built-in
    # feed unless your feed_filter includes it.
    visibility_values=("draft", "moderated"),
    # Skribl has no user table, so the author block is {"id": <user_id>} and
    # nothing else. Add what you know. The id is not overridable: it is the
    # value your own visibility policy is handed.
    author_resolver=lambda uid: {"username": name_of(uid)},
    # Skribl has no post table either: a skribl added to one of YOUR posts
    # knows nothing of it. Say where each was posted, for a page of skribls
    # to link back ("From a post"). Called once per page of the listing with
    # every public id on it; return {public_id: url} for those in a post.
    source_resolver=lambda ids: {p.skribl_id: url_for("post", post_id=p.id)
                                 for p in Post.query.filter(Post.skribl_id.in_(ids))},
)
```

**A state you hold.** Some states are yours alone to set: a host's own
code makes the drawing, and neither its author nor Skribl's own posting API
may move it into or out of one. Say which with `held`, a few of the values:

```python
skribl.models.set_visibility_values(("letter",), app, held=("letter",))
```

`POST /api/skribls` then refuses a held state as it refuses one nobody
taught it ("Unknown visibility."), and `set_post_visibility` as an author
(`PATCH /api/skribls/<id>`) refuses to set one or to leave one, as it does
"withheld"; your in-process `create_post` and an operator
(`require_author=False`) still can. `skribl.visibility_held()` says which
states this application holds. The Skribl site's drawn letters use it: a
letter written back on holds the other person's strokes, so its author
making it public would publish somebody else's letter
(`docs/SOCIAL-SITE.md`, "Drawn letters").

`source_resolver` puts `"source": {"url": ...}` on each listed skribl you
answered for, and on `GET /api/skribls/<id>`; a skribl made in the app has
none. Only an http(s) address or a path on your site is passed on, because
the listing is public and every viewer sees it as a link: anything else is
dropped, and so is an answer that is not a mapping. Return only posts any
viewer may open. `examples/host_app/app.py` has both resolvers, and its
`templates/skribls.html` is Skribl's own Gallery section ("Skribl's own
Gallery on your page", above), which shows each one's name and links its post
(`verify_example.py` and `verify_standin.py` drive it; `verify_hostseams.py`
pins the seam).

**CSRF is required once you pass `current_user_id`, and refusing is the point.**
Cookie authentication plus no CSRF verifier means any third-party page can post
as your logged-in user, so `create_blueprint`/`init_skribl` now **raises** for
that combination rather than logging a warning nobody reads. Pass
`csrf=skribl.security.double_submit_csrf(...)`, or `csrf=False` to declare that
your authentication is not cookie-based (a bearer token cannot be ridden, and
such a host is not wrong).

**`double_submit_csrf()`'s token is signed, and bound to the signed-in user**
(since v317). It is an HMAC under your `SECRET_KEY` over a nonce and the id
`current_user_id` returns, so a value planted by a sibling subdomain fails the
signature, and a genuine token minted for another user (or for a signed-out
page) fails the binding. It is bound to the user, not to the session: the same
user's token from another of their own sessions is accepted, which is harmless.
`init_skribl` installs the binding for you. A page loaded before sign-in holds
a token for "nobody", so its first write after signing in is refused until the
page reloads and picks up the new one: sign-in normally reloads anyway. With
no `SECRET_KEY` it falls back to plain double submit.

**If your site already runs Flask-WTF's `CSRFProtect`, hand Skribl that
instead.** Switched on site-wide, `CSRFProtect` checks every POST before
Skribl's view runs, and it only reads its own headers: Skribl's pages send
their token as `X-Skribl-CSRF`, so every post is refused with a 400 and the
editor cannot say why. Give Skribl Flask-WTF's token and validator, and let
Flask-WTF read Skribl's header:

```python
from flask import g
from flask_wtf.csrf import CSRFProtect, generate_csrf, validate_csrf
from wtforms.validators import ValidationError

app.config["WTF_CSRF_HEADERS"] = ["X-CSRFToken", "X-CSRF-Token", "X-Skribl-CSRF"]
CSRFProtect(app)

def skribl_csrf_prepare():
    g.skribl_csrf_token = generate_csrf()   # what Skribl's pages render and send

def skribl_csrf_validate(req):
    try:
        validate_csrf(req.headers.get("X-Skribl-CSRF"))
        return True
    except ValidationError:
        return False

skribl.init_skribl(app, session=lambda: db.session, url_prefix="/skribl",
                   csrf=(skribl_csrf_prepare, lambda response: response,
                         skribl_csrf_validate))
```

The token lives in Flask's session, as Flask-WTF keeps it, so there is no
cookie for Skribl to set (the middle element passes the response through).
`verify_integration.py` runs this block, lifted from this page, with
`CSRFProtect` on: a post carrying the page's token is created, one without it
is refused.

## Database and migrations

Skribl ships Alembic migrations for its own thirteen tables (`skribl_posts`,
`skribl_post_media`, `skribl_songs`, `skribl_post_pictures`, `skribl_post_papers`, `skribl_post_bloobs`, `skribl_rate_events`, `skribl_idempotency`,
`skribl_pending_media`, `skribl_reports`, `skribl_views`, `skribl_drafts`, `skribl_papers`). Two supported
approaches:

* **You own migrations.** Call `attach_to_metadata(db.metadata)` and let your
  Alembic autogenerate pick the tables up with everything else.
* **Skribl owns its migrations.** Run `alembic upgrade head` against
  `skribl/migrations` with `DATABASE_URL` set. The head is whatever
  `python -m alembic heads` prints there; a revision id typed into this
  sentence sat four migrations stale before it was removed.

Do not do both for the same tables.

## Your site's security headers

**Skribl's pages carry Skribl's Content-Security-Policy, even when your site
sets its own; your pages keep yours.** A site-wide policy such as Flask-
Talisman's default (`default-src 'self'`) cannot work on Skribl's pages: they
need a per-request nonce for their inline scripts, inline style attributes,
and `data:`/`blob:` for images, audio and fetches. Before v316 a host handler
that wrote the header unconditionally replaced Skribl's, and the editor could
not post at all. Now Skribl reasserts its own enforcing policy on responses
from its own endpoints, after every host handler, whichever order you
registered them in. It touches nothing else: your other headers, and every
page that is not Skribl's, stay exactly as your site sets them.

If you must own the header on Skribl's pages too, set `SKRIBL_CSP=off` and
write a policy that includes Skribl's nonce, which is `g.csp_nonce` for the
request. `SKRIBL_CSP=report-only` never overrides an enforcing policy of yours.

One more header to know: Talisman also sends `X-Frame-Options: SAMEORIGIN`,
which stops another origin framing the player. Skribl deliberately sends no
frame restriction on the player page (`SKRIBL_EMBED_ORIGINS` names who may
embed it), so if you embed `/s/<id>` from a different origin, exempt that
page from your framing header.

`verify_integration.py` pins the precedence with a host handler registered
before and after Skribl is mounted.

**Skribl registers a service worker when it runs as a Home Screen app,
scoped to what is Skribl's.** Opened from the Home Screen (standalone), the
Pad, Flip and the library register `/sw.js`, so
they open without a signal. In an ordinary browser tab nothing is registered. It answers only two kinds of request: a navigation to the Pad, Flip or
the library, which goes to the network first, every time, and is answered from
the last copy only when the network fails; and Skribl's content-hashed static
files. (One of those is not on disk: How it works' pages, `help/pages/` in the
static folder's addresses, are rendered in your brand's words. If a server of
yours hands out Skribl's static files itself, let that folder through to the
app.) Everything else, your pages included, passes through untouched, as if no
worker were there. Mounted under a prefix, the worker's scope is the prefix and
it never sees your pages. Mounted at your site's root beside a homepage of
yours, it is registered once for each of its own pages (`/skribl-pad`, `/flip`,
`/library`), so it never stands behind a page of yours, and a service worker of
your own may have the root. Only with `index_route=True`, where the root is
Skribl's, is its scope your whole origin. One registered for the whole origin
before (every root mount was, until Dec 21) takes itself away as it updates.
`verify_offline.py` pins what it answers, where it stands, and that a signal
always means a fresh page.

## Configuration

The `SKRIBL_*` environment variables cover ceilings (frames, points, canvas
edge, image bytes/dimensions/pixels, audio bytes and WAV duration), rate
limiting, CSP, CSRF, embed origins, trusted proxies and the media backend. Each
is defined with its default beside the code that reads it — `skribl/core.py`,
`skribl/validation.py`, `skribl/ratelimit.py`, `skribl/storage.py` — rather than
counted here, because a count typed in prose is a number that rots.

Two notes worth having in advance:

* `SKRIBL_VERSION` (`from skribl import SKRIBL_VERSION`) is the engine's
  release, the string the seal stamps ("v331"). Say it where you look after
  your site (Blooby's Running Blooby says "Blooby v331 is live"); the build a
  page was made from is `/build.json`, by content, which is what changes on a
  deploy between releases.
* `SKRIBL_MODE` is **not** a server switch. It is a client-side template flag
  distinguishing editor from player, and it gates nothing on the server.
* Every ceiling is **process-wide**. The per-author numbers are
  `SKRIBL_MAX_DRAFTS` (default 100; 25 until Dec 12), how many saved drafts one author keeps, and
  `SKRIBL_MAX_DRAFT_BYTES` (default 200 MB), how much they may hold together.
* The 20-second audio loop ceiling is enforced in the CLIENT only. Since v224
  the server also caps duration (`SKRIBL_MAX_AUDIO_SECONDS`, default 900) — but
  **for WAV only**, whose header states its byte rate outright. For every
  compressed container (mp3, aac, ogg, opus, flac, webm) duration is bounded by
  `SKRIBL_MAX_AUDIO_BYTES` alone, because deriving it needs a real decoder. A 12
  MB Opus file can be an hour long and is accepted by design. Treat the 20
  seconds as an interface affordance, not policy.
* Image *dimensions* are capped as well as bytes (`SKRIBL_MAX_IMAGE_EDGE`,
  `SKRIBL_MAX_IMAGE_PIXELS`), read from the container header without a decoder.
  This rejects a declared decompression bomb — a 66-byte PNG whose IHDR says
  30000x30000. An image whose header cannot be parsed is **accepted**: a file
  that will not parse does not decode either, and a 400 on every rarer corner of
  these formats costs more than it buys.
* Title and caption have ONE limit each (`skribl.core.MAX_TITLE_CHARS`,
  `MAX_CAPTION_CHARS`), which is also the column width and the rendered
  `maxlength`. Over it is a 400. Before v224 the server silently truncated,
  which returned 201 with the user's text quietly missing.

## Maintenance jobs

**Reclaiming orphaned media.** Media bytes are written *before* the transaction
recording their association commits, so a failed or abandoned post leaves
objects nothing points at. Content addressing means this never corrupts valid
data — an orphan is simply unreachable — but at scale it accumulates.

```bash
python -m skribl.sweep --app yourapp:create_app                 # rehearse
python -m skribl.sweep --app yourapp:create_app --json          # for metrics
python -m skribl.sweep --app yourapp:create_app --delete        # reclaim
```

`--app` takes `module:attribute` like `FLASK_APP` does; a callable attribute is
called as a factory. It reads the store *your app is using* rather than
rebuilding one from the environment, which could point at a different root.

Dry run is the default and `--delete` is spelled out in full, because the
failure mode of getting it wrong is gone user media. `--older-than` (default
86400) is the grace period, and it is the safety that matters most: an object
minutes old may belong to a post being created right now, so combining
`--delete` with a grace period under an hour additionally requires
`--i-know-the-grace-period-is-short`. Do not run a short sweep while a
`backfill_media` is in flight.

Exit codes, because a scheduled job is read by its status: **0** it ran
(including "found nothing", including a dry run), **1** it ran and at least one
delete failed, **2** it could not run at all. `--json` prints one object with
the removed keys and a count for every branch that *declined* to delete —
foreign namespace, inside grace, referenced, reused mid-sweep — so a run that
reclaims nothing tells you which. Call `storage.sweep_orphans_report()` directly
if you would rather schedule it in-process.

This is not a daemon and does not schedule itself; cadence is your cron's job.

**Filling in the ground and the picture on posts written before them** (after
v330). `describe_posts` reads two small columns, `ground` and `on_photo`,
which posts carry from the moment they are made; a post from before them has
`NULL` there, and `describe_posts` reads that one from its drawing on every
page that shows it, where on PostgreSQL every path read re-parses the whole
drawing. This fills them in, on the terms of the two commands below -- a dry
run by default, small batches committed as it goes (25 rows, as the line's,
since the database reads each payload whole to reach inside it), "rows where
`ground IS NULL` or `on_photo IS NULL`" as the queue, the same exit codes --
and only the colours and the first few characters of each picture cross the
wire. A column you wrote yourself is kept. Run it whenever you like, or not
at all: nothing breaks without it, and a tile looks as it did.

```bash
python -m skribl.backfill_ground --app yourapp:create_app           # rehearse
python -m skribl.backfill_ground --app yourapp:create_app --write   # fill them in
```

**Filling in the line on posts written before v322.** The line under a post
reads one small column, `line_json`, which posts carry from v322. Older Pad posts
have NULL, and their line says what it can until somebody plays them. This
fills it in, on exactly the terms of the canvas command below -- dry run by
default, small batches committed as it goes, "rows where `line_json IS NULL`"
as the queue, the same exit codes -- with a smaller default batch (25), because
what it reads is the first page's strokes:

```bash
python -m skribl.backfill_line --app yourapp:create_app           # rehearse
python -m skribl.backfill_line --app yourapp:create_app --write   # fill them in
```

**Filling in canvas sizes on posts written before v309.** A tile shows the
post's share card, and the card is 1200x630 with the drawing centred inside it.
Cropping the card back to just the drawing needs the drawing's size, which v309
added as two nullable columns. Posts created since then carry it; older ones
have NULL and fall back to the crop every tile used before that column existed
— a little wide, never wrong. This command fills them in.

```bash
python -m skribl.backfill_canvas --app yourapp:create_app           # rehearse
python -m skribl.backfill_canvas --app yourapp:create_app --write   # fill them in
```

`--app` takes `module:attribute` as above. Dry run is the default. `--batch`
(default 200) is rows per statement and `--limit` stops after that many rows.

**It is deliberately not part of the migration, and that is the interesting
part.** It was, and it took this project's own deployment down twice in an
afternoon — once on a cast the planner ran before the guard written above it,
once on the connection dying mid-statement because every JSON operator on a
`json` column re-parses the whole document and the statement used five of them
per row. Neither failure was noticed by a schema that was already correct: the
columns add in milliseconds, and the *data* work is what took the time and the
memory. If your deploy runs `alembic upgrade head` before starting the server,
anything expensive in a migration is an outage waiting for a big enough table.

So this reads one small object per row rather than the payload, commits each
batch as it goes, and is safe to interrupt — the work queue is "rows where
`canvas_w IS NULL`", so re-running it skips what is already done. Exit codes as
elsewhere: **0** it ran, **1** at least one batch failed and the rows before it
are committed, **2** it could not run at all. Run it whenever you like, or not
at all.

**Retaining view rows only as long as they are used.**

```python
from skribl import purge_views

purge_views(db.session)          # a bounded batch of rows past the window
db.session.commit()              # yours, as with every other write here
```

`skribl_views` exists so Hot can rank by plays in the last seven days. Rows
older than `SKRIBL_VIEW_RETENTION_DAYS` (default 10, floored at the Hot window)
serve nothing, so they go; `SKRIBL_VIEW_CLEANUP_BATCH` (default 500) bounds one
call. `purge_views` flushes and does not commit, like `create_post` and
`delete_post` — the transaction is yours. Schedule it if you want the table
trimmed predictably; the route that writes a view already calls it
opportunistically, so doing nothing is also defensible. The lifetime play count
is unaffected: it lives on the post as `views_total`.

## What stays yours

Authentication, roles, moderation decisions, notifications and the feed page
itself. Skribl has no user table and no concept of staff — it receives
`current_user_id` from you and exposes decisions rather than making them. An
admin UI inside the blueprint would need its own authentication beside the one
you already have, which is how a system ends up with two answers to "is this
person staff?" and an attacker using the weaker one.

What Skribl does hold is the **queue**: `POST /api/skribls/<id>/report` writes
a row a reader filed, and `python -m skribl.takedown --reports` lists them for
whoever runs the site. Acting on a report — hiding, deleting, answering — is
the operator's decision, made with that tool or your own; nothing in Skribl
acts on a report by itself. `lib/report.js` is something else: a JavaScript
**error** reporter for the maintainer, not abuse reporting.

## Checking your integration

```bash
python3 harness/verify_integration.py        # no browser, seconds
```

It builds a host app, mounts Skribl, and checks the homepage is not stolen,
prefixes namespace every route including generated share links, attached
metadata produces tables, `current_user_id` decides authorship, a visibility
policy is enforced and — importantly — that *clearing* it restores the defaults.
A policy that is never consulted passes every test that only checks the default,
so it is installed, proven to change the outcome, then removed and proven to
stop mattering.
